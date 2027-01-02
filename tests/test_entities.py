"""Tests for the entities."""

import aiohttp
import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.watchyourlan.const import CONF_DEVICES, DEVICES_KNOWN
from custom_components.watchyourlan.diagnostics import (
    async_get_config_entry_diagnostics,
)

from .conftest import URL, host


async def setup(hass: HomeAssistant, entry) -> None:
    """Start the integration."""
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED


async def update(hass: HomeAssistant, entry) -> None:
    """Get new data."""
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


def trackers(hass: HomeAssistant) -> set[str]:
    """Return the names of all devices that are entities."""
    return {state.name for state in hass.states.async_all("device_tracker")}


async def test_tracker(hass: HomeAssistant, serve, entry) -> None:
    """A device has its state and everything WatchYourLAN knows about it."""
    serve(host(1, Name="Printer", Known=1, Tags=["Office"]), host(2, Name="", Now=0))
    await setup(hass, entry)

    printer = hass.states.get("device_tracker.printer")
    assert printer.state == "home"
    assert printer.attributes["ip"] == "192.0.2.1"
    assert printer.attributes["mac"] == "00:00:5e:00:53:01"
    assert printer.attributes["vendor"] == "Example"
    assert printer.attributes["interface"] == "eth0"
    assert printer.attributes["known"] is True
    assert printer.attributes["tags"] == ["Office"]
    assert "last_seen" not in printer.attributes

    unnamed = hass.states.get("device_tracker.192_0_2_2")
    assert unnamed.state == "not_home"
    assert unnamed.attributes["last_seen"] == "2027-01-01 12:00:00"

    serve(host(1, Name="Laser printer", Now=0), host(2))
    await update(hass, entry)
    printer = hass.states.get("device_tracker.printer")
    assert printer.state == "not_home"
    assert printer.name == "Laser printer"


async def test_device(hass: HomeAssistant, serve, entry) -> None:
    """Each device of the network is a device in Home Assistant."""
    serve(host(1), host(2, Hw="(Unknown: locally administered)"))
    await setup(hass, entry)
    registry = dr.async_get(hass)
    first, second = (
        next(
            device
            for device in dr.async_entries_for_config_entry(registry, entry.entry_id)
            if ("mac", f"00:00:5e:00:53:0{number}") in device.connections
        )
        for number in (1, 2)
    )
    assert (first.name, first.manufacturer) == ("device 1", "Example")
    assert (second.name, second.manufacturer) == ("device 2", None)


async def test_host_sensors(hass: HomeAssistant, serve, entry) -> None:
    """Each device shows what WatchYourLAN knows about it."""
    await hass.config.async_set_time_zone("Europe/Berlin")
    scan = {
        "ScannedAt": "2027-01-01 11:00:00",
        "Ports": [{"Port": 443}, {"Port": 22}],
    }
    serve(host(1, Known=1, PortScan=scan), host(2))
    await setup(hass, entry)

    def value(name: str) -> str | None:
        state = hass.states.get(name)
        return state and state.state

    assert value("sensor.device_1_ip_address") == "192.0.2.1"
    assert value("sensor.device_1_interface") == "eth0"
    assert value("sensor.device_1_last_seen") == "2027-01-01T11:00:00+00:00"
    assert value("sensor.device_1_open_ports") == "22, 443"
    assert value("binary_sensor.device_1_known") == "on"
    assert value("binary_sensor.device_2_known") == "off"
    assert value("sensor.device_2_open_ports") is None

    # Online, the time only changes from time to time, and a port scan can come later
    nothing = scan | {"Ports": None}
    serve(
        host(1, Date="2027-01-01 12:02:00"), host(2, IP="192.0.2.9", PortScan=nothing)
    )
    await update(hass, entry)
    assert value("sensor.device_1_last_seen") == "2027-01-01T11:00:00+00:00"
    assert value("binary_sensor.device_1_known") == "off"
    assert value("sensor.device_2_ip_address") == "192.0.2.9"
    assert value("sensor.device_2_open_ports") == "-"

    serve(
        host(1, Date="2027-01-01 12:16:00"), host(2, Date="2027-01-01 12:04:00", Now=0)
    )
    await update(hass, entry)
    assert value("sensor.device_1_last_seen") == "2027-01-01T11:16:00+00:00"
    assert value("sensor.device_2_last_seen") == "2027-01-01T11:04:00+00:00"

    serve(host(1))
    await update(hass, entry)
    assert value("sensor.device_2_ip_address") is None
    serve(host(1), host(2))
    await update(hass, entry)
    assert value("sensor.device_2_ip_address") == "192.0.2.2"


async def test_hostname(hass: HomeAssistant, serve, entry) -> None:
    """The dot at the end of a full name from the DNS is left out."""
    serve(host(1, Name="", DNS="printer.lan."))
    await setup(hass, entry)
    assert trackers(hass) == {"printer.lan"}


async def test_stored_name_with_dot(hass: HomeAssistant, serve, entry) -> None:
    """A name that WatchYourLAN stored with the dot loses it, also afterwards."""
    registry = dr.async_get(hass)
    entry.add_to_hass(hass)
    device = registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        connections={(dr.CONNECTION_NETWORK_MAC, host(1)["Mac"].lower())},
        name="printer.lan.",
    )
    serve(host(1, Name="printer.lan.", DNS=""))
    await setup(hass, entry)
    assert trackers(hass) == {"printer.lan"}
    assert registry.async_get(device.id).name == "printer.lan"


async def test_sensors(hass: HomeAssistant, serve, entry) -> None:
    """The sensors count devices."""
    serve(host(1, Known=1), host(2), host(3, Now=0))
    await setup(hass, entry)
    for name, value in {
        "devices": "3",
        "online": "2",
        "offline": "1",
        "known": "1",
        "unknown": "2",
    }.items():
        assert hass.states.get(f"sensor.watchyourlan_{name}").state == value


async def test_devices_come_and_go(hass: HomeAssistant, serve, entry) -> None:
    """Entities follow the device list."""
    serve(host(1), host(2))
    await setup(hass, entry)
    serve(host(2), host(3))
    await update(hass, entry)
    assert trackers(hass) == {"device 2", "device 3"}
    serve(host(1), host(2))
    await update(hass, entry)
    assert trackers(hass) == {"device 1", "device 2"}

    # Also if it happens while Home Assistant is not running
    await hass.config_entries.async_unload(entry.entry_id)
    serve(host(2))
    await setup(hass, entry)
    assert trackers(hass) == {"device 2"}
    registry = er.async_get(hass)
    entities = er.async_entries_for_config_entry(registry, entry.entry_id)
    assert sum(entity.domain == "device_tracker" for entity in entities) == 1


async def test_only_known(hass: HomeAssistant, serve, entry) -> None:
    """With the option, only known devices become entities. All are counted."""
    serve(host(1, Known=1), host(2))
    await setup(hass, entry)
    assert trackers(hass) == {"device 1", "device 2"}

    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_DEVICES: DEVICES_KNOWN}
    )
    await hass.async_block_till_done()
    assert trackers(hass) == {"device 1"}
    assert hass.states.get("sensor.watchyourlan_devices").state == "2"

    serve(host(1), host(2, Known=1))
    await update(hass, entry)
    assert trackers(hass) == {"device 2"}


async def test_new_device(hass: HomeAssistant, serve, entry) -> None:
    """New devices trigger an event, but not those found before or after an error."""
    event = "event.watchyourlan_new_device"
    serve(host(1))
    await setup(hass, entry)
    assert hass.states.get(event).state == "unknown"

    serve(host(1), host(2, Name="Phone"))
    await update(hass, entry)
    state = hass.states.get(event)
    assert state.attributes["event_type"] == "new_device"
    assert state.attributes["name"] == "Phone"
    assert state.attributes["ip"] == "192.0.2.2"
    assert state.attributes["url"] == f"{URL}/host/2"

    serve(exc=aiohttp.ClientConnectionError())
    await update(hass, entry)
    assert hass.states.get(event).state == "unavailable"
    serve(host(1), host(2, Name="Phone"))
    await update(hass, entry)
    assert hass.states.get(event).state == state.state


async def test_several_new_devices(hass: HomeAssistant, serve, entry) -> None:
    """Each new device has its own event."""
    serve(host(1))
    await setup(hass, entry)
    names = []
    event = "event.watchyourlan_new_device"
    async_track_state_change_event(
        hass,
        event,
        callback(
            lambda event: names.append(event.data["new_state"].attributes["name"])
        ),
    )
    serve(host(1), host(2), host(3))
    await update(hass, entry)
    assert names == ["device 2", "device 3"]


async def test_first_scan_is_not_new(hass: HomeAssistant, serve, entry) -> None:
    """A fresh WatchYourLAN does not report the whole network."""
    serve()
    await setup(hass, entry)
    serve(host(1), host(2))
    await update(hass, entry)
    assert hass.states.get("event.watchyourlan_new_device").state == "unknown"


async def test_offline(hass: HomeAssistant, serve, entry) -> None:
    """Entities stay, but are unavailable while WatchYourLAN does not answer."""
    serve(host(1))
    await setup(hass, entry)
    serve(exc=aiohttp.ClientConnectionError())
    await update(hass, entry)
    assert hass.states.get("device_tracker.device_1").state == "unavailable"
    assert hass.states.get("sensor.watchyourlan_online").state == "unavailable"
    serve(host(1))
    await update(hass, entry)
    assert hass.states.get("device_tracker.device_1").state == "home"


async def test_retry(hass: HomeAssistant, serve, entry) -> None:
    """Home Assistant tries again if WatchYourLAN is not running yet."""
    serve(exc=aiohttp.ClientConnectionError())
    await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_scan(
    hass: HomeAssistant, serve, entry, aioclient_mock: AiohttpClientMocker
) -> None:
    """The button starts a scan."""
    serve(host(1))
    await setup(hass, entry)
    press = ("button", "press", {"entity_id": "button.watchyourlan_scan_now"}, True)
    await hass.services.async_call(*press)
    assert str(aioclient_mock.mock_calls[-1][1]) == f"{URL}/api/rescan"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{URL}/api/rescan", status=500)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(*press)


async def test_diagnostics(hass: HomeAssistant, serve, entry) -> None:
    """Diagnostics contain nothing private."""
    serve(host(1, Name="Printer"))
    await setup(hass, entry)
    text = str(await async_get_config_entry_diagnostics(hass, entry))
    assert "2.27.0" in text
    for private in ("Printer", "192.0.2.1", "00:00:5e", "wyl.example.com"):
        assert private not in text
