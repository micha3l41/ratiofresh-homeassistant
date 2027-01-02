"""Binärsensoren der RATIOfresh 250."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import RatiofreshConfigEntry
from .entity import RatiofreshEntity, async_add_for_firmware
from .parser import FIRMWARE_NEW, Reading

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshBinaryDescription(BinarySensorEntityDescription):
    """Beschreibt einen Binärsensor."""

    value_fn: Callable[[Reading], bool | None]
    firmware: str | None = None


BINARY_SENSORS = (
    RatiofreshBinaryDescription(
        key="tapping",
        translation_key="tapping",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda reading: reading.flow > 0,
    ),
    RatiofreshBinaryDescription(
        key="pump_hot_water_running",
        translation_key="pump_hot_water_running",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda reading: reading.pump_hot_water > 0,
    ),
    RatiofreshBinaryDescription(
        key="pump_circulation_running",
        translation_key="pump_circulation_running",
        device_class=BinarySensorDeviceClass.RUNNING,
        value_fn=lambda reading: reading.pump_circulation > 0,
    ),
    RatiofreshBinaryDescription(
        key="fault",
        translation_key="fault",
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        firmware=FIRMWARE_NEW,
        value_fn=lambda reading: reading.fault != "none",
    ),
    RatiofreshBinaryDescription(
        key="relay_k41",
        translation_key="relay_k41",
        entity_category=EntityCategory.DIAGNOSTIC,
        firmware=FIRMWARE_NEW,
        value_fn=lambda reading: reading.relay,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Binärsensoren an."""
    async_add_for_firmware(
        entry.runtime_data, async_add_entities, RatiofreshBinarySensor, BINARY_SENSORS
    )


class RatiofreshBinarySensor(RatiofreshEntity, BinarySensorEntity):
    """Ein Zustand aus der Datenzeile."""

    entity_description: RatiofreshBinaryDescription

    @property
    def is_on(self) -> bool | None:
        """Aktueller Zustand."""
        if self.coordinator.data is None:
            return None
        return self.entity_description.value_fn(self.coordinator.data)
