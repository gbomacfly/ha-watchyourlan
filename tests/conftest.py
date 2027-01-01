"""Shared test fixtures."""

from collections.abc import Callable
from typing import Any

import pytest
from homeassistant.const import CONF_URL, CONF_VERIFY_SSL
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.test_util.aiohttp import AiohttpClientMocker

from custom_components.watchyourlan.const import CONF_DEVICES, DEVICES_ALL, DOMAIN

URL = "http://wyl.example.com:8840"


def host(number: int, **changes: Any) -> dict[str, Any]:
    """Return a device as the API sends it."""
    return {
        "ID": number,
        "Name": f"device {number}",
        "DNS": "",
        "Iface": "eth0",
        "IP": f"192.0.2.{number}",
        "Mac": f"00:00:5E:00:53:{number:02X}",
        "Hw": "Example",
        "Date": "2027-01-01 12:00:00",
        "Known": 0,
        "Now": 1,
        "Tags": None,
        "PortScan": {"ScannedAt": "", "Ports": None},
        "Addresses": [f"192.0.2.{number}"],
    } | changes


@pytest.fixture(autouse=True)
def _enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Load this integration in all tests."""


@pytest.fixture
def serve(aioclient_mock: AiohttpClientMocker) -> Callable[..., None]:
    """Let a pretended WatchYourLAN answer with these devices."""

    def serve(*hosts: dict[str, Any], **answer: Any) -> None:
        aioclient_mock.clear_requests()
        if answer:
            aioclient_mock.get(f"{URL}/api/version", **answer)
            return
        aioclient_mock.get(f"{URL}/api/version", json="2.27.0")
        aioclient_mock.get(f"{URL}/api/all", json=list(hosts))
        aioclient_mock.get(f"{URL}/api/rescan", json="OK")

    return serve


@pytest.fixture
def entry(hass: HomeAssistant) -> MockConfigEntry:
    """Return a configured server."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="WatchYourLAN",
        data={CONF_URL: URL, CONF_VERIFY_SSL: True},
        options={CONF_DEVICES: DEVICES_ALL},
    )
    entry.add_to_hass(hass)
    return entry
