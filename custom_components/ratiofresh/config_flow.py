"""Einrichtung über die Oberfläche."""

from __future__ import annotations

import logging
import os
from typing import Any

from serial.tools import list_ports
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PORT
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    BAUDRATES,
    CONF_BAUDRATE,
    CONF_FIRMWARE,
    DEFAULT_BAUDRATE,
    DOMAIN,
    FIRMWARE_AUTO,
    PROBE_TIMEOUT,
)
from .parser import FIRMWARE_NEW, FIRMWARE_ORIGINAL
from .reader import probe

_LOGGER = logging.getLogger(__name__)

_BY_ID = "/dev/serial/by-id"


def _list_ports() -> list[SelectOptionDict]:
    """Anschlüsse auflisten, bevorzugt mit dem dauerhaften by-id-Pfad."""
    stable = {}
    if os.path.isdir(_BY_ID):
        for name in os.listdir(_BY_ID):
            path = os.path.join(_BY_ID, name)
            stable[os.path.realpath(path)] = path
    return [
        SelectOptionDict(
            value=stable.get(port.device, port.device),
            label=f"{port.device} – {port.description}",
        )
        for port in sorted(list_ports.comports())
    ]


class RatiofreshConfigFlow(ConfigFlow, domain=DOMAIN):
    """Fragt den Anschluss ab und prüft, ob Datenzeilen ankommen."""

    VERSION = 1

    async def _async_validate(self, data: dict[str, Any]) -> str | None:
        """Liefert einen Fehlerschlüssel oder None."""
        try:
            reading = await self.hass.async_add_executor_job(
                probe,
                data[CONF_PORT],
                data[CONF_BAUDRATE],
                PROBE_TIMEOUT,
                data[CONF_FIRMWARE],
            )
        except (OSError, TypeError, ValueError) as err:
            _LOGGER.debug("Anschluss nicht nutzbar: %s", err)
            return "cannot_connect"
        return None if reading else "no_data"

    async def _async_form(
        self, step_id: str, defaults: dict[str, Any], errors: dict[str, str]
    ) -> ConfigFlowResult:
        ports = await self.hass.async_add_executor_job(_list_ports)
        schema = vol.Schema(
            {
                vol.Required(CONF_PORT): SelectSelector(
                    SelectSelectorConfig(
                        options=ports, custom_value=True, mode=SelectSelectorMode.DROPDOWN
                    )
                ),
                vol.Required(CONF_BAUDRATE): SelectSelector(
                    SelectSelectorConfig(
                        options=[str(rate) for rate in BAUDRATES],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(CONF_FIRMWARE): SelectSelector(
                    SelectSelectorConfig(
                        options=[FIRMWARE_AUTO, FIRMWARE_ORIGINAL, FIRMWARE_NEW],
                        mode=SelectSelectorMode.DROPDOWN,
                        translation_key=CONF_FIRMWARE,
                    )
                ),
            }
        )
        suggested = {
            CONF_BAUDRATE: str(defaults.get(CONF_BAUDRATE, DEFAULT_BAUDRATE)),
            CONF_FIRMWARE: defaults.get(CONF_FIRMWARE, FIRMWARE_AUTO),
        }
        if CONF_PORT in defaults:
            suggested[CONF_PORT] = defaults[CONF_PORT]
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Erste Einrichtung."""
        errors: dict[str, str] = {}
        if user_input is not None:
            data = _normalize(user_input)
            self._async_abort_entries_match({CONF_PORT: data[CONF_PORT]})
            if error := await self._async_validate(data):
                errors["base"] = error
            else:
                return self.async_create_entry(title="RATIOfresh 250", data=data)
        return await self._async_form("user", user_input or {}, errors)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Anschluss oder Baudrate nachträglich ändern."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            data = _normalize(user_input)
            for other in self._async_current_entries():
                if (
                    other.entry_id != entry.entry_id
                    and other.data[CONF_PORT] == data[CONF_PORT]
                ):
                    return self.async_abort(reason="already_configured")
            # Der laufende Eintrag belegt den Anschluss, für die Prüfung kurz freigeben.
            await self.hass.config_entries.async_unload(entry.entry_id)
            if error := await self._async_validate(data):
                errors["base"] = error
                await self.hass.config_entries.async_setup(entry.entry_id)
            else:
                return self.async_update_reload_and_abort(entry, data=data)
        return await self._async_form("reconfigure", user_input or dict(entry.data), errors)


def _normalize(user_input: dict[str, Any]) -> dict[str, Any]:
    return {
        CONF_PORT: user_input[CONF_PORT].strip(),
        CONF_BAUDRATE: int(user_input[CONF_BAUDRATE]),
        CONF_FIRMWARE: user_input[CONF_FIRMWARE],
    }
