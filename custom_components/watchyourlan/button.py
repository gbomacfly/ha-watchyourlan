"""A button to scan the network now."""

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import WatchYourLanError
from .const import DOMAIN
from .coordinator import WatchYourLanConfigEntry, WatchYourLanCoordinator
from .entity import WatchYourLanEntity

PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WatchYourLanConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the button."""
    async_add_entities([WatchYourLanScanButton(entry.runtime_data)])


class WatchYourLanScanButton(WatchYourLanEntity, ButtonEntity):
    """Starts a scan."""

    def __init__(self, coordinator: WatchYourLanCoordinator) -> None:
        """Initialize the button."""
        super().__init__(coordinator, "scan")

    async def async_press(self) -> None:
        """Start a scan. The result comes with one of the next updates."""
        try:
            await self.coordinator.client.scan()
        except WatchYourLanError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="scan_failed",
                translation_placeholders={"error": str(err)},
            ) from err
