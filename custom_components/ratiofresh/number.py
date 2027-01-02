"""Einstellwerte der neuen Firmware."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
)
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RatiofreshConfigEntry
from .entity import RatiofreshParamEntity, async_add_for_firmware
from .parser import FIRMWARE_NEW

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshNumberDescription(NumberEntityDescription):
    """Beschreibt einen Einstellwert. Die Grenzen meldet der Regler."""

    param: str
    firmware: str = FIRMWARE_NEW
    entity_category: EntityCategory = EntityCategory.CONFIG
    native_step: float = 1


def _temperature(key: str, param: str) -> RatiofreshNumberDescription:
    return RatiofreshNumberDescription(
        key=key,
        translation_key=key,
        param=param,
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
    )


NUMBERS = (
    _temperature("hot_water_target", "ww"),
    _temperature("standby_target", "sby"),
    _temperature("circulation_flow_target", "zvl"),
    _temperature("circulation_return_max", "rlmax"),
    RatiofreshNumberDescription(
        key="pump_overrun",
        translation_key="pump_overrun",
        param="p1n",
        device_class=NumberDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Entitäten an, sobald die neue Firmware erkannt ist."""
    async_add_for_firmware(
        entry.runtime_data, async_add_entities, RatiofreshNumber, NUMBERS
    )


class RatiofreshNumber(RatiofreshParamEntity, NumberEntity):
    """Ein Einstellwert."""

    entity_description: RatiofreshNumberDescription

    @property
    def native_value(self) -> float | None:
        """Aktueller Wert."""
        return self._param.value if self._param else None

    @property
    def native_min_value(self) -> float:
        """Untergrenze laut Regler."""
        return self._param.minimum if self._param else 0

    @property
    def native_max_value(self) -> float:
        """Obergrenze laut Regler."""
        return self._param.maximum if self._param else 100

    async def async_set_native_value(self, value: float) -> None:
        """Schreibt den Wert in den Regler."""
        await self.coordinator.async_set_param(self.entity_description.param, int(value))
