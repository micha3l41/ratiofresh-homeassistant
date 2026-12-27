"""Gemeinsame Basis der Entitäten."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import RatiofreshCoordinator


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
        )

    @property
    def available(self) -> bool:
        """Verfügbar, sobald eine aktuelle Datenzeile vorliegt."""
        return super().available and self.coordinator.data is not None
