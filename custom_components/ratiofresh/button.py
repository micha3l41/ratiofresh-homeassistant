"""Taster der neuen Firmware."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RatiofreshConfigEntry
from .entity import RatiofreshEntity, async_add_for_firmware
from .parser import FIRMWARE_NEW

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshButtonDescription(ButtonEntityDescription):
    """Beschreibt einen Taster."""

    firmware: str = FIRMWARE_NEW


BUTTONS = (
    RatiofreshButtonDescription(
        key="sync_clock",
        translation_key="sync_clock",
        entity_category=EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Entitäten an, sobald die neue Firmware erkannt ist."""
    async_add_for_firmware(
        entry.runtime_data, async_add_entities, RatiofreshButton, BUTTONS
    )


class RatiofreshButton(RatiofreshEntity, ButtonEntity):
    """Stellt die Regleruhr."""

    entity_description: RatiofreshButtonDescription

    async def async_press(self) -> None:
        """Übernimmt die Zeit von Home Assistant."""
        await self.coordinator.async_sync_clock()
