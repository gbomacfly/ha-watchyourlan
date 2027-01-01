"""Tests for the setup in the user interface."""

import aiohttp
import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_URL, CONF_VERIFY_SSL
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.watchyourlan.api import normalize_url
from custom_components.watchyourlan.const import (
    CONF_DEVICES,
    DEVICES_ALL,
    DEVICES_KNOWN,
    DOMAIN,
)

from .conftest import URL, host


def form(url: str) -> dict:
    """Return what the user enters."""
    return {CONF_URL: url, CONF_VERIFY_SSL: True, CONF_DEVICES: DEVICES_KNOWN}


@pytest.mark.parametrize(
    ("text", "url"),
    [
        ("192.0.2.1:8840", "http://192.0.2.1:8840"),
        (" http://wyl.example.com:8840/ ", "http://wyl.example.com:8840"),
        ("https://example.com/wyl/?a=b#c", "https://example.com/wyl"),
        ("http://[2001:db8::1]:8840", "http://[2001:db8::1]:8840"),
    ],
)
def test_normalize_url(text: str, url: str) -> None:
    """Addresses are accepted as people type them."""
    assert normalize_url(text) == url


@pytest.mark.parametrize("text", ["", "ftp://example.com", "http://", "http://a:port"])
def test_normalize_url_invalid(text: str) -> None:
    """Nonsense is refused."""
    with pytest.raises(ValueError):
        normalize_url(text)


async def test_setup(hass: HomeAssistant, serve) -> None:
    """A server can be added once."""
    serve(host(1))
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], form("wyl.example.com:8840/")
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {CONF_URL: URL, CONF_VERIFY_SSL: True}
    assert result["options"] == {CONF_DEVICES: DEVICES_KNOWN}

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}, data=form(URL)
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        ({"exc": aiohttp.ClientConnectionError()}, "cannot_connect"),
        ({"exc": TimeoutError()}, "cannot_connect"),
        ({"status": 502}, "cannot_connect"),
        ({"status": 403}, "access_refused"),
        ({"status": 401}, "access_refused"),
        ({"status": 404}, "not_watchyourlan"),
        ({"text": "<html>"}, "not_watchyourlan"),
        ({"json": {"a": 1}}, "not_watchyourlan"),
    ],
)
async def test_errors(hass: HomeAssistant, serve, answer: dict, error: str) -> None:
    """Errors are explained, and it works after they are solved."""
    serve(**answer)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}, data=form(URL)
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    serve()
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], form(URL)
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def test_reconfigure(hass: HomeAssistant, serve, entry) -> None:
    """The address can be changed without losing the options."""
    serve(host(1))
    result = await entry.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_URL: "nonsense://", CONF_VERIFY_SSL: True}
    )
    assert result["errors"] == {CONF_URL: "invalid_url"}
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_URL: URL, CONF_VERIFY_SSL: False}
    )
    await hass.async_block_till_done()
    assert result["reason"] == "reconfigure_successful"
    assert entry.data == {CONF_URL: URL, CONF_VERIFY_SSL: False}
    assert entry.options == {CONF_DEVICES: DEVICES_ALL}
