"""Setup in the user interface."""

from __future__ import annotations

from typing import Any, override

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_URL, CONF_VERIFY_SSL
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
)

from .api import (
    WatchYourLanAccessError,
    WatchYourLanClient,
    WatchYourLanError,
    WatchYourLanResponseError,
    normalize_url,
)
from .const import CONF_DEVICES, DEVICES_ALL, DEVICES_KNOWN, DOMAIN

DEVICES_SELECTOR = SelectSelector(
    SelectSelectorConfig(
        options=[DEVICES_ALL, DEVICES_KNOWN], translation_key=CONF_DEVICES
    )
)
CONNECTION = {
    vol.Required(CONF_URL): str,
    vol.Required(CONF_VERIFY_SSL, default=True): bool,
}
OPTIONS = {vol.Required(CONF_DEVICES, default=DEVICES_ALL): DEVICES_SELECTOR}


class WatchYourLanConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for the address of WatchYourLAN."""

    VERSION = 1

    @staticmethod
    @callback
    @override
    def async_get_options_flow(config_entry: ConfigEntry) -> WatchYourLanOptionsFlow:
        """Return the options flow."""
        return WatchYourLanOptionsFlow()

    async def _check(self, user_input: dict[str, Any]) -> dict[str, str]:
        """Clean up the address and try it. Returns the errors to show."""
        try:
            user_input[CONF_URL] = normalize_url(user_input[CONF_URL])
        except ValueError:
            return {CONF_URL: "invalid_url"}

        client = WatchYourLanClient(
            async_get_clientsession(self.hass, verify_ssl=user_input[CONF_VERIFY_SSL]),
            user_input[CONF_URL],
        )
        try:
            await client.version()
            await client.hosts()
        except WatchYourLanAccessError:
            return {"base": "access_refused"}
        except WatchYourLanResponseError:
            return {"base": "not_watchyourlan"}
        except WatchYourLanError:
            return {"base": "cannot_connect"}
        return {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Add a WatchYourLAN server."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._check(user_input)
            if not errors:
                self._async_abort_entries_match({CONF_URL: user_input[CONF_URL]})
                devices = user_input.pop(CONF_DEVICES)
                return self.async_create_entry(
                    title="WatchYourLAN",
                    data=user_input,
                    options={CONF_DEVICES: devices},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(CONNECTION | OPTIONS), user_input
            ),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Change the address."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = await self._check(user_input)
            if not errors:
                if user_input[CONF_URL] != entry.data[CONF_URL]:
                    self._async_abort_entries_match({CONF_URL: user_input[CONF_URL]})
                return self.async_update_reload_and_abort(entry, data=user_input)

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(CONNECTION), user_input or entry.data
            ),
            errors=errors,
        )


class WatchYourLanOptionsFlow(OptionsFlowWithReload):
    """Asks which devices become entities."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(OPTIONS), self.config_entry.options
            ),
        )
