"""Base for the entities of WatchYourLAN itself."""

from homeassistant.const import CONF_URL
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from yarl import URL

from .const import DOMAIN
from .coordinator import WatchYourLanCoordinator


class WatchYourLanEntity(CoordinatorEntity[WatchYourLanCoordinator]):
    """An entity that belongs to WatchYourLAN, not to one of the devices it found."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: WatchYourLanCoordinator, key: str) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        # Without the login data that an address can contain
        self._web_url = str(URL(entry.data[CONF_URL]).with_user(None)).rstrip("/")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="WatchYourLAN",
            manufacturer="gbomacfly",
            sw_version=coordinator.data.version,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=self._web_url,
        )
