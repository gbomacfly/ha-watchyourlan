"""Diagnostics to attach to a bug report, without data about the network."""

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import WatchYourLanConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: WatchYourLanConfigEntry
) -> dict[str, Any]:
    """Return diagnostics. No addresses and names, they are private."""
    coordinator = entry.runtime_data
    hosts = coordinator.data.hosts.values()
    return {
        "options": dict(entry.options),
        "version": coordinator.data.version,
        "last_update_success": coordinator.last_update_success,
        "devices": len(hosts),
        "online": sum(host.online for host in hosts),
        "known": sum(host.known for host in hosts),
    }
