"""Number of devices in the network, and what is known about each of them."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .api import Host
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator
from .entity import WatchYourLanEntity, WatchYourLanHostEntity, add_host_entities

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


def last_seen(host: Host) -> datetime | None:
    """Return when the device last answered. WatchYourLAN sends its local time."""
    time = dt_util.parse_datetime(host.last_seen)
    return time and time.replace(tzinfo=dt_util.get_default_time_zone())


@dataclass(frozen=True, kw_only=True)
class WatchYourLanHostSensorDescription(SensorEntityDescription):
    """Describes what a sensor shows about a device."""

    value: Callable[[Host], str | datetime | None]
    exists: Callable[[Host], bool] = lambda host: True


HOST_SENSORS = (
    WatchYourLanHostSensorDescription(key="ip", value=lambda host: host.ip or None),
    WatchYourLanHostSensorDescription(
        key="interface", value=lambda host: host.interface or None
    ),
    WatchYourLanHostSensorDescription(
        key="last_seen", device_class=SensorDeviceClass.TIMESTAMP, value=last_seen
    ),
    WatchYourLanHostSensorDescription(
        key="ports",
        # A state can't be longer
        value=lambda host: ", ".join(map(str, host.ports or ()))[:255] or "-",
        exists=lambda host: host.ports is not None,
    ),
)

# A device that is online is seen in every scan. Writing each of them would only fill
# the database of Home Assistant.
LAST_SEEN_INTERVAL = timedelta(minutes=15)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensors."""
    async_add_entities(
        WatchYourLanSensor(entry.runtime_data, description) for description in SENSORS
    )
    add_host_entities(
        entry,
        async_add_entities,
        WatchYourLanHostSensor,
        HOST_SENSORS,
        lambda description, host: description.exists(host),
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


class WatchYourLanHostSensor(WatchYourLanHostEntity, SensorEntity):
    """Shows something about a device."""

    entity_description: WatchYourLanHostSensorDescription
    _shown: str | datetime | None = None

    @property
    def native_value(self) -> str | datetime | None:
        """Return the value."""
        value = self.entity_description.value(self._host)
        if (
            isinstance(value, datetime)
            and isinstance(self._shown, datetime)
            and self._host.online
            and timedelta(0) <= value - self._shown < LAST_SEEN_INTERVAL
        ):
            return self._shown
        self._shown = value
        return value
