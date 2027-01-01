"""An event for each new device in the network."""

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator
from .entity import WatchYourLanEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the event."""
    async_add_entities([WatchYourLanNewDevice(entry.runtime_data)])


class WatchYourLanNewDevice(WatchYourLanEntity, EventEntity):
    """Triggers when WatchYourLAN finds a device for the first time."""

    _attr_event_types = ["new_device"]

    def __init__(self, coordinator: WatchYourLanCoordinator) -> None:
        """Initialize the event."""
        super().__init__(coordinator, "new_device")

    @callback
    def _handle_coordinator_update(self) -> None:
        for host in self.coordinator.data.new if self.available else ():
            self._trigger_event(
                "new_device",
                {
                    "name": host.label,
                    "ip": host.ip,
                    "mac": host.mac,
                    "vendor": host.vendor,
                    "interface": host.interface,
                    "url": f"{self._web_url}/host/{host.id}",
                },
            )
            self.async_write_ha_state()
        super()._handle_coordinator_update()
