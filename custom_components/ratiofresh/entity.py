"""Gemeinsame Basis der Entitäten."""

from __future__ import annotations

from collections.abc import Callable, Iterable

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity, EntityDescription
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import RatiofreshCoordinator
from .parser import Param


def async_add_for_firmware(
    coordinator: RatiofreshCoordinator,
    async_add_entities: AddConfigEntryEntitiesCallback,
    factory: Callable[[RatiofreshCoordinator, EntityDescription], Entity],
    descriptions: Iterable[EntityDescription],
) -> None:
    """Legt gemeinsame Entitäten sofort an, die übrigen sobald ihre Firmware erkannt ist."""
    pending: dict[str | None, list[EntityDescription]] = {}
    for description in descriptions:
        pending.setdefault(getattr(description, "firmware", None), []).append(description)

    @callback
    def add(firmware: str | None) -> None:
        if found := pending.pop(firmware, None):
            async_add_entities(factory(coordinator, item) for item in found)

    @callback
    def updated() -> None:
        if coordinator.firmware:
            add(coordinator.firmware)

    add(None)
    updated()
    coordinator.config_entry.async_on_unload(coordinator.async_add_listener(updated))


class RatiofreshEntity(CoordinatorEntity[RatiofreshCoordinator]):
    """Entität der Frischwasserstation."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: RatiofreshCoordinator, description: EntityDescription
    ) -> None:
        """Initialisiert die Entität."""
        super().__init__(coordinator)
        self.entity_description = description
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            manufacturer="Wagner & Co",
            model="RATIOfresh 250",
            name="RATIOfresh 250",
            sw_version=coordinator.version,
        )

    @property
    def available(self) -> bool:
        """Verfügbar, sobald eine aktuelle Datenzeile der passenden Firmware vorliegt."""
        firmware = getattr(self.entity_description, "firmware", None)
        return (
            super().available
            and self.coordinator.data is not None
            and firmware in (None, self.coordinator.firmware)
        )


class RatiofreshParamEntity(RatiofreshEntity):
    """Entität zu einem Einstellwert der neuen Firmware."""

    @property
    def available(self) -> bool:
        """Verfügbar, wenn der Regler diesen Wert kennt."""
        return super().available and self._param is not None

    @property
    def _param(self) -> Param | None:
        return self.coordinator.params.get(self.entity_description.param)
