"""Sensoren der RATIOfresh 250."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfTemperature,
    UnitOfTime,
    UnitOfVolumeFlowRate,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from .coordinator import RatiofreshConfigEntry, RatiofreshCoordinator
from .entity import RatiofreshEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RatiofreshSensorDescription(SensorEntityDescription):
    """Beschreibt einen Sensor."""

    value_fn: Callable[[RatiofreshCoordinator], StateType]


def _temperature(key: str, value_fn, **kwargs) -> RatiofreshSensorDescription:
    return RatiofreshSensorDescription(
        key=key,
        translation_key=key,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        suggested_display_precision=1,
        value_fn=value_fn,
        **kwargs,
    )


SENSORS: tuple[RatiofreshSensorDescription, ...] = (
    _temperature("setpoint", lambda c: c.data.setpoint),
    _temperature("hot_water", lambda c: c.data.hot_water),
    _temperature("circulation", lambda c: c.data.circulation),
    _temperature("buffer", lambda c: c.data.buffer),
    _temperature("primary_flow", lambda c: c.data.primary_flow),
    RatiofreshSensorDescription(
        key="flow",
        translation_key="flow",
        device_class=SensorDeviceClass.VOLUME_FLOW_RATE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfVolumeFlowRate.LITERS_PER_MINUTE,
        suggested_display_precision=1,
        value_fn=lambda c: c.data.flow,
    ),
    RatiofreshSensorDescription(
        key="window",
        translation_key="window",
        value_fn=lambda c: c.data.window,
    ),
    RatiofreshSensorDescription(
        key="pump_hot_water",
        translation_key="pump_hot_water",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda c: c.data.pump_hot_water,
    ),
    RatiofreshSensorDescription(
        key="pump_circulation",
        translation_key="pump_circulation",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda c: c.data.pump_circulation,
    ),
    *(
        RatiofreshSensorDescription(
            key=f"adaptation_{index + 1}",
            translation_key="adaptation",
            translation_placeholders={"window": f"{index + 1:02d}"},
            entity_category=EntityCategory.DIAGNOSTIC,
            value_fn=lambda c, index=index: c.data.adaptation[index],
        )
        for index in range(10)
    ),
    RatiofreshSensorDescription(
        key="clock_deviation",
        translation_key="clock_deviation",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda c: c.clock_deviation,
    ),
    # Nicht belegte Fühlereingänge, daher ab Werk deaktiviert.
    *(
        _temperature(
            f"extra_temp_{field}",
            lambda c, index=index: c.data.extra_temps[index],
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
        )
        for index, field in enumerate((8, 9, 10))
    ),
    # Bedeutung ungeklärt, als Text zum Mitschreiben. Ebenfalls deaktiviert.
    *(
        RatiofreshSensorDescription(
            key=f"field_{field}",
            translation_key="unknown_field",
            translation_placeholders={"field": str(field)},
            entity_category=EntityCategory.DIAGNOSTIC,
            entity_registry_enabled_default=False,
            value_fn=lambda c, index=index: c.data.unknown[index],
        )
        for index, field in enumerate((25, 26, 27, 28))
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RatiofreshConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Legt die Sensoren an."""
    async_add_entities(
        RatiofreshSensor(entry.runtime_data, description) for description in SENSORS
    )


class RatiofreshSensor(RatiofreshEntity, SensorEntity):
    """Ein Wert aus der Datenzeile."""

    entity_description: RatiofreshSensorDescription

    @property
    def native_value(self) -> StateType:
        """Aktueller Wert. None bei fehlendem oder defektem Fühler."""
        return self.entity_description.value_fn(self.coordinator)
