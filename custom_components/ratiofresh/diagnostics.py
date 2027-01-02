"""Diagnosedaten zum Herunterladen."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import RatiofreshConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: RatiofreshConfigEntry
) -> dict[str, Any]:
    """Liefert die letzte Datenzeile roh und dekodiert."""
    coordinator = entry.runtime_data
    reading = asdict(coordinator.data) if coordinator.data else None
    if reading and reading["clock"]:
        reading["clock"] = reading["clock"].isoformat()
    return {
        "config": dict(entry.data),
        "firmware": coordinator.firmware,
        "version": coordinator.version,
        "params": {key: param.value for key, param in coordinator.params.items()},
        "receiving": coordinator.last_update_success,
        "last_error": str(coordinator.last_exception or ""),
        "clock_deviation_minutes": coordinator.clock_deviation,
        "reading": reading,
    }
