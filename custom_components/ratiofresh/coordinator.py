"""Verteilt die empfangenen Datenzeilen an die Entitäten."""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
import time

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PORT
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CONF_BAUDRATE, DOMAIN, MIN_STALE_SECONDS
from .parser import Reading
from .reader import RatiofreshReader

_LOGGER = logging.getLogger(__name__)

type RatiofreshConfigEntry = ConfigEntry[RatiofreshCoordinator]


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
        self._last_received = time.monotonic()
        self._interval = 0.0
        self._unsub_watchdog: CALLBACK_TYPE | None = None
        self._active = False
        self._reader = RatiofreshReader(
            entry.data[CONF_PORT],
            entry.data[CONF_BAUDRATE],
            lambda reading: self._from_thread(self._handle_reading, reading),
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
    def _handle_reading(self, reading: Reading) -> None:
        if not self._active:
            return
        now = time.monotonic()
        if self.last_update_success:
            self._interval = now - self._last_received
        self._last_received = now
        self.clock_deviation = _clock_deviation(reading, dt_util.now())
        self.async_set_updated_data(reading)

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


def _clock_deviation(reading: Reading, now: datetime) -> int:
    """Abweichung der Regleruhr in Minuten, positiv = geht vor."""
    controller = reading.clock.hour * 3600 + reading.clock.minute * 60 + reading.clock.second
    local = now.hour * 3600 + now.minute * 60 + now.second
    seconds = (controller - local + 43200) % 86400 - 43200
    return round(seconds / 60)
