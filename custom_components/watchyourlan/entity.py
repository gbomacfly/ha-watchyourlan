"""Bases for the entities of WatchYourLAN itself and of the devices it found."""

from collections.abc import Callable, Iterable

from homeassistant.const import CONF_URL, EntityCategory
from homeassistant.core import callback
from homeassistant.helpers.device_registry import (
    CONNECTION_NETWORK_MAC,
    DeviceEntryType,
    DeviceInfo,
)
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from yarl import URL

from .api import Host
from .const import DOMAIN
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator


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


def host_device_info(host: Host) -> DeviceInfo:
    """Return the device. Its MAC address connects it with other integrations."""
    return DeviceInfo(
        connections={(CONNECTION_NETWORK_MAC, host.mac)},
        name=host.label,
        manufacturer=host.vendor or None,
    )


class WatchYourLanHostEntity(CoordinatorEntity[WatchYourLanCoordinator]):
    """Something WatchYourLAN knows about a device it found."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: WatchYourLanCoordinator,
        host: Host,
        description: EntityDescription,
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._host = host
        self._attr_translation_key = f"host_{description.key}"
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{host.mac}_{description.key}"
        )
        self._attr_device_info = host_device_info(host)

    @callback
    def _handle_coordinator_update(self) -> None:
        host = self.coordinator.data.hosts.get(self._host.mac)
        if host is None:  # the device tracker removes the device
            return
        self._host = host
        super()._handle_coordinator_update()


@callback
def add_host_entities[D: EntityDescription](
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    entity: Callable[[WatchYourLanCoordinator, Host, D], WatchYourLanHostEntity],
    descriptions: Iterable[D],
    exists: Callable[[D, Host], bool] = lambda description, host: True,
) -> None:
    """Add the entities of all devices, now and whenever something new shows up."""
    coordinator = entry.runtime_data
    added: set[tuple[str, str]] = set()

    @callback
    def update() -> None:
        if not coordinator.last_update_success:
            return
        wanted = coordinator.wanted
        # Those that are gone are removed together with their device
        added.intersection_update({key for key in added if key[0] in wanted})
        new = [
            (host, description)
            for host in wanted.values()
            for description in descriptions
            if (host.mac, description.key) not in added and exists(description, host)
        ]
        if new:
            added.update((host.mac, description.key) for host, description in new)
            async_add_entities(
                entity(coordinator, host, description) for host, description in new
            )

    entry.async_on_unload(coordinator.async_add_listener(update))
    update()
