"""Number of devices in the network."""

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import Host
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator
from .entity import WatchYourLanEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class WatchYourLanSensorDescription(SensorEntityDescription):
    """Describes which devices a sensor counts."""

    counts: Callable[[Host], bool]


SENSORS = (
    WatchYourLanSensorDescription(key="devices", counts=lambda host: True),
    WatchYourLanSensorDescription(key="online", counts=lambda host: host.online),
    WatchYourLanSensorDescription(key="offline", counts=lambda host: not host.online),
    WatchYourLanSensorDescription(key="known", counts=lambda host: host.known),
    WatchYourLanSensorDescription(key="unknown", counts=lambda host: not host.known),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    async_add_entities(
        WatchYourLanSensor(entry.runtime_data, description) for description in SENSORS
    )


class WatchYourLanSensor(WatchYourLanEntity, SensorEntity):
    """Counts devices."""

    entity_description: WatchYourLanSensorDescription
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        coordinator: WatchYourLanCoordinator,
        description: WatchYourLanSensorDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> int:
        """Return the number of devices."""
        hosts = self.coordinator.data.hosts.values()
        return sum(self.entity_description.counts(host) for host in hosts)
