"""Regularly gets the data from WatchYourLAN."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Host, WatchYourLanClient, WatchYourLanError
from .const import CONF_DEVICES, DEVICES_KNOWN, DOMAIN, LOGGER, SCAN_INTERVAL

type WatchYourLanConfigEntry = ConfigEntry[WatchYourLanCoordinator]


@dataclass(frozen=True, slots=True)
class WatchYourLanData:
    """What WatchYourLAN reported in the last update."""

    version: str
    hosts: dict[str, Host]  # by MAC address
    new: tuple[Host, ...]  # found since the update before


class WatchYourLanCoordinator(DataUpdateCoordinator[WatchYourLanData]):
    """Gets the data for all entities in one request."""

    config_entry: WatchYourLanConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: WatchYourLanConfigEntry,
        client: WatchYourLanClient,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.client = client

    @property
    def wanted(self) -> dict[str, Host]:
        """Return the devices that should be in Home Assistant, by MAC address."""
        only_known = self.config_entry.options.get(CONF_DEVICES) == DEVICES_KNOWN
        return {
            mac: host
            for mac, host in self.data.hosts.items()
            if host.known or not only_known
        }

    async def _async_update_data(self) -> WatchYourLanData:
        try:
            version = await self.client.version()
            hosts = {host.mac: host for host in await self.client.hosts()}
        except WatchYourLanError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key="update_failed",
                translation_placeholders={"error": str(err)},
            ) from err

        new: tuple[Host, ...] = ()
        # An empty list before means that WatchYourLAN was just set up
        if self.data and self.data.hosts:
            new = tuple(
                host for mac, host in hosts.items() if mac not in self.data.hosts
            )

        return WatchYourLanData(version=version, hosts=hosts, new=new)
