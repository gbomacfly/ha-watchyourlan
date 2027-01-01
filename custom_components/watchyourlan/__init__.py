"""WatchYourLAN in Home Assistant: the devices in your network as entities."""

from homeassistant.const import CONF_URL, CONF_VERIFY_SSL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import WatchYourLanClient
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.DEVICE_TRACKER,
    Platform.EVENT,
    Platform.SENSOR,
]


async def async_setup_entry(
    hass: HomeAssistant, entry: WatchYourLanConfigEntry
) -> bool:
    """Set up a WatchYourLAN server."""
    session = async_get_clientsession(hass, verify_ssl=entry.data[CONF_VERIFY_SSL])
    coordinator = WatchYourLanCoordinator(
        hass, entry, WatchYourLanClient(session, entry.data[CONF_URL])
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: WatchYourLanConfigEntry
) -> bool:
    """Unload a WatchYourLAN server."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
