"""Schalter der neuen Firmware."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RatiofreshConfigEntry
from .entity import RatiofreshParamEntity, async_add_for_firmware
from .parser import FIRMWARE_NEW

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshSwitchDescription(SwitchEntityDescription):
    """Beschreibt einen Schalter."""

    param: str
    firmware: str = FIRMWARE_NEW
    entity_category: EntityCategory = EntityCategory.CONFIG


SWITCHES = (
    RatiofreshSwitchDescription(key="automatic", translation_key="automatic", param="mode"),
    RatiofreshSwitchDescription(
        key="circulation_enabled", translation_key="circulation_enabled", param="p2m"
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Entitäten an, sobald die neue Firmware erkannt ist."""
    async_add_for_firmware(
        entry.runtime_data, async_add_entities, RatiofreshSwitch, SWITCHES
    )


class RatiofreshSwitch(RatiofreshParamEntity, SwitchEntity):
    """Ein Ein/Aus-Wert."""

    entity_description: RatiofreshSwitchDescription

    @property
    def is_on(self) -> bool | None:
        """Aktueller Zustand."""
        return bool(self._param.value) if self._param else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Einschalten."""
        await self.coordinator.async_set_param(self.entity_description.param, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Ausschalten."""
        await self.coordinator.async_set_param(self.entity_description.param, 0)
