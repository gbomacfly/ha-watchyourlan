"""Whether a device is marked as known in WatchYourLAN."""

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import WatchYourLanConfigEntry
from .entity import WatchYourLanHostEntity, add_host_entities

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add a binary sensor for each device."""
    add_host_entities(
        entry,
        async_add_entities,
        WatchYourLanKnown,
        (BinarySensorEntityDescription(key="known"),),
    )


class WatchYourLanKnown(WatchYourLanHostEntity, BinarySensorEntity):
    """Whether a device is known."""

    @property
    def is_on(self) -> bool:
        """Return whether the device is known."""
        return self._host.known
