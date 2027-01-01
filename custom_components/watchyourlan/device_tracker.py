"""One device tracker for each device in the network."""

from __future__ import annotations

from typing import Any

from homeassistant.components.device_tracker import ScannerEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Host
from .const import CONF_DEVICES, DEVICES_KNOWN
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a tracker for each device, now and whenever a new one shows up."""
    coordinator = entry.runtime_data
    only_known = entry.options.get(CONF_DEVICES) == DEVICES_KNOWN
    registry = dr.async_get(hass)
    added: set[str] = set()

    @callback
    def update() -> None:
        if not coordinator.last_update_success:
            return
        wanted = {
            mac
            for mac, host in coordinator.data.hosts.items()
            if host.known or not only_known
        }

        # Deleted in WatchYourLAN, or no longer known. Also those from before a restart.
        for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
            macs = {
                value
                for kind, value in device.connections
                if kind == dr.CONNECTION_NETWORK_MAC
            }
            if macs and not macs & wanted:
                registry.async_remove_device(device.id)
        added.intersection_update(wanted)

        if new := wanted - added:
            added.update(new)
            async_add_entities(
                WatchYourLanTracker(coordinator, mac) for mac in sorted(new)
            )

    entry.async_on_unload(coordinator.async_add_listener(update))
    update()


class WatchYourLanTracker(CoordinatorEntity[WatchYourLanCoordinator], ScannerEntity):
    """A device in the network."""

    _attr_has_entity_name = True
    _attr_name = None  # named like the device
    _attr_translation_key = "host"

    def __init__(self, coordinator: WatchYourLanCoordinator, mac: str) -> None:
        """Initialize the tracker."""
        super().__init__(coordinator)
        host = coordinator.data.hosts[mac]
        self._attr_mac_address = mac
        self._set_host(host)

    @property
    def unique_id(self) -> str:
        """Return an ID that also differs between two WatchYourLAN servers."""
        return f"{self.coordinator.config_entry.entry_id}_{self.mac_address}"

    @property
    def entity_registry_enabled_default(self) -> bool:
        """Show all devices. Which ones are wanted can be chosen in the options."""
        return True

    # Before Home Assistant 2026.12, setting _attr_device_info had no effect
    @property
    def device_info(self) -> DeviceInfo:
        """Return the device. Its MAC address connects it with other integrations."""
        return DeviceInfo(
            connections={(dr.CONNECTION_NETWORK_MAC, self._host.mac)},
            name=self._host.label,
            manufacturer=self._host.vendor or None,
        )

    def _set_host(self, host: Host) -> None:
        self._host = host
        self._attr_ip_address = host.ip or None
        self._attr_hostname = host.hostname or host.name or None

    @callback
    def _handle_coordinator_update(self) -> None:
        host = self.coordinator.data.hosts.get(self._host.mac)
        if host is None:  # it is being removed
            return
        if self.device_entry and (host.label, host.vendor) != (
            self._host.label,
            self._host.vendor,
        ):
            dr.async_get(self.hass).async_update_device(
                self.device_entry.id,
                name=host.label,
                manufacturer=host.vendor or None,
            )
        self._set_host(host)
        super()._handle_coordinator_update()

    @property
    def is_connected(self) -> bool:
        """Return whether the device answered in the last scan."""
        return self._host.online

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return what else WatchYourLAN knows about the device."""
        attributes: dict[str, Any] = {
            "vendor": self._host.vendor,
            "interface": self._host.interface,
            "known": self._host.known,
            "tags": list(self._host.tags),
        }
        # It changes with every scan while the device is online, which would only fill
        # the database of Home Assistant
        if not self._host.online:
            attributes["last_seen"] = self._host.last_seen
        return attributes
