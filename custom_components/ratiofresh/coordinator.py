"""Verteilt die empfangenen Zeilen an die Entitäten und sendet Befehle."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta
import logging
import time

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PORT
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BAUDRATE,
    CONF_FIRMWARE,
    DOMAIN,
    FIRMWARE_AUTO,
    MIN_STALE_SECONDS,
    PARAM_REFRESH_SECONDS,
    REPLY_TIMEOUT,
)
from .parser import FIRMWARE_NEW, Message, Param, Reading, Reply, Version
from .reader import RatiofreshReader

_LOGGER = logging.getLogger(__name__)

type RatiofreshConfigEntry = ConfigEntry[RatiofreshCoordinator]


# Fehlertexte der Firmware -> Übersetzungsschlüssel
_REPLY_ERRORS = {
    "bereich": "out_of_range",
    "gesperrt": "locked",
    "kalibrierung": "not_calibrated",
}
# Befehl kam gestört an und darf wiederholt werden
_TRANSMISSION_ERRORS = {"pruefsumme", "zu lang", "unbekannt"}


class RatiofreshCoordinator(DataUpdateCoordinator[Reading | None]):
    """Empfängt Datenzeilen (Push) und erkennt, wenn keine mehr kommen."""

    config_entry: RatiofreshConfigEntry

    def __init__(self, hass: HomeAssistant, entry: RatiofreshConfigEntry) -> None:
        """Initialisiert den Koordinator."""
        super().__init__(
            hass, _LOGGER, config_entry=entry, name=DOMAIN, always_update=False
        )
        self.last_update_success = False
        self.clock_deviation: int | None = None
        self.firmware: str | None = None  # erkannte Firmware
        self.version: str | None = None
        self.params: dict[str, Param] = {}
        self._params_requested = 0.0
        self._command_lock = asyncio.Lock()
        self._reply: asyncio.Future[Reply] | None = None
        self._last_received = time.monotonic()
        self._interval = 0.0
        self._unsub_watchdog: CALLBACK_TYPE | None = None
        self._active = False
        self._reader = RatiofreshReader(
            entry.data[CONF_PORT],
            entry.data[CONF_BAUDRATE],
            entry.data.get(CONF_FIRMWARE, FIRMWARE_AUTO),
            lambda message: self._from_thread(self._handle_message, message),
            lambda err: self._from_thread(self._handle_error, err),
        )

    def _from_thread(self, target, argument) -> None:
        """Übergibt aus dem Lesethread an die Ereignisschleife."""
        try:
            self.hass.loop.call_soon_threadsafe(target, argument)
        except RuntimeError:  # Schleife beim Beenden bereits geschlossen
            _LOGGER.debug("Datenzeile beim Beenden verworfen")

    @callback
    def async_start(self) -> None:
        """Startet Empfang und Überwachung."""
        self._active = True
        self._unsub_watchdog = async_track_time_interval(
            self.hass, self._check_stale, timedelta(seconds=10)
        )
        self._reader.start()

    async def async_stop(self) -> None:
        """Beendet den Empfang und gibt den Anschluss frei."""
        self._active = False
        if self._unsub_watchdog:
            self._unsub_watchdog()
            self._unsub_watchdog = None
        await self.hass.async_add_executor_job(self._reader.stop)

    @callback
    def _handle_message(self, message: Message) -> None:
        if not self._active:
            return
        if isinstance(message, Reading):
            self._handle_reading(message)
        elif self.firmware != FIRMWARE_NEW:
            return  # Rest vor der ersten Statuszeile
        elif isinstance(message, Param):
            if self.params.get(message.key) != message:
                self.params[message.key] = message
                self.async_update_listeners()
        elif isinstance(message, Reply):
            if self._reply and not self._reply.done():
                self._reply.set_result(message)
        elif isinstance(message, Version):
            self._set_version(message.version)

    @callback
    def _handle_reading(self, reading: Reading) -> None:
        now = time.monotonic()
        if self.last_update_success:
            self._interval = now - self._last_received
        self._last_received = now
        if reading.firmware != self.firmware:
            self._firmware_changed(reading.firmware)
        if (
            self.firmware == FIRMWARE_NEW
            and now - self._params_requested > PARAM_REFRESH_SECONDS
        ):
            self._params_requested = now
            self._reader.send("?")
            self._reader.send("GET ALL")
        self.clock_deviation = _clock_deviation(reading, dt_util.now())
        self.async_set_updated_data(reading)

    @callback
    def _firmware_changed(self, firmware: str) -> None:
        """Erste Zeile oder PIC getauscht: alles vom vorigen Regler vergessen."""
        if self.firmware:
            _LOGGER.info("Firmware gewechselt: %s -> %s", self.firmware, firmware)
        self._reader.discard()
        self.firmware = firmware
        self.params = {}
        self._params_requested = time.monotonic() - PARAM_REFRESH_SECONDS - 1
        self._set_version(None)

    @callback
    def _set_version(self, version: str | None) -> None:
        self.version = version
        registry = dr.async_get(self.hass)
        for device in dr.async_entries_for_config_entry(
            registry, self.config_entry.entry_id
        ):
            registry.async_update_device(device.id, sw_version=version)

    async def async_set_param(self, key: str, value: int, *, force: bool = False) -> None:
        """Schreibt einen Wert der neuen Firmware und wartet auf die Bestätigung."""
        async with self._command_lock:
            if self.firmware != FIRMWARE_NEW or not self.last_update_success:
                raise _error("not_available")
            param = self.params.get(key)
            # Spart Schreibzyklen im EEPROM des PIC.
            if param and param.value == value and not force:
                return
            for attempt in (1, 2):
                reply = await self._async_command(f"SET {key} {value}")
                if reply.error not in _TRANSMISSION_ERRORS:
                    break
                _LOGGER.debug("Befehl gestört (%s), Versuch %s", reply.error, attempt)
            if reply.error:
                raise _error(_REPLY_ERRORS.get(reply.error, "rejected"))
            if param:
                self.params[key] = replace(param, value=value)
                self.async_update_listeners()

    async def _async_command(self, command: str) -> Reply:
        self._reply = self.hass.loop.create_future()
        try:
            self._reader.send(command)
            async with asyncio.timeout(REPLY_TIMEOUT):
                return await self._reply
        except TimeoutError as err:
            self._reader.discard()
            raise _error("no_reply") from err
        finally:
            self._reply = None

    async def async_sync_clock(self) -> None:
        """Stellt Wochentag und Uhrzeit des Reglers (neue Firmware)."""
        # Der Regler setzt die Sekunden auf 0, daher auf die nächste volle Minute runden.
        now = dt_util.now() + timedelta(seconds=30)
        await self.async_set_param("day", now.isoweekday(), force=True)
        await self.async_set_param("time", now.hour * 60 + now.minute, force=True)

    @callback
    def _handle_error(self, err: Exception) -> None:
        if self._active:
            self.async_set_update_error(UpdateFailed(f"Serielle Schnittstelle: {err}"))

    @callback
    def _check_stale(self, _now: datetime) -> None:
        limit = max(MIN_STALE_SECONDS, 4 * self._interval)
        if self.last_update_success and time.monotonic() - self._last_received > limit:
            self.async_set_update_error(
                UpdateFailed(f"Seit über {limit:.0f} s keine gültige Datenzeile")
            )


def _error(key: str) -> HomeAssistantError:
    return HomeAssistantError(translation_domain=DOMAIN, translation_key=key)


def _clock_deviation(reading: Reading, now: datetime) -> int | None:
    """Abweichung der Regleruhr in Minuten, positiv = geht vor."""
    if reading.clock is None:
        return None
    if reading.firmware == FIRMWARE_NEW:  # meldet keine Sekunden
        now = now.replace(second=0)
    controller = reading.clock.hour * 3600 + reading.clock.minute * 60 + reading.clock.second
    local = now.hour * 3600 + now.minute * 60 + now.second
    seconds = (controller - local + 43200) % 86400 - 43200
    return round(seconds / 60)
