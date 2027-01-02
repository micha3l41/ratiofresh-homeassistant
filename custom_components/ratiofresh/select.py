"""Auswahl der neuen Firmware."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RatiofreshConfigEntry
from .entity import RatiofreshParamEntity, async_add_for_firmware
from .parser import FIRMWARE_NEW

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshSelectDescription(SelectEntityDescription):
    """Beschreibt eine Auswahl. Die Position in options ist der Wert im Regler."""

    param: str
    firmware: str = FIRMWARE_NEW
    entity_category: EntityCategory = EntityCategory.CONFIG


SELECTS = (
    RatiofreshSelectDescription(
        key="circulation_mode",
        translation_key="circulation_mode",
        param="cmode",
        options=["permanent", "schedule"],
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Entitäten an, sobald die neue Firmware erkannt ist."""
    async_add_for_firmware(
        entry.runtime_data, async_add_entities, RatiofreshSelect, SELECTS
    )


class RatiofreshSelect(RatiofreshParamEntity, SelectEntity):
    """Eine Auswahl."""

    entity_description: RatiofreshSelectDescription

    @property
    def current_option(self) -> str | None:
        """Aktuelle Auswahl."""
        return self.options[self._param.value] if self._param else None

    async def async_select_option(self, option: str) -> None:
        """Schreibt die Auswahl in den Regler."""
        await self.coordinator.async_set_param(
            self.entity_description.param, self.options.index(option)
        )
