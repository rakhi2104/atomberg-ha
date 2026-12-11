"""Support for select entities of Atomberg integration."""

from logging import getLogger

from homeassistant.components.light import ATTR_BRIGHTNESS
from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, ENTRIES
from .coordinator import AtombergDataUpdateCoordinator
from .device import ATTR_LED, ATTR_TIMER_HOURS, TIMER_MAPPING, AtombergDevice
from .entity import AtombergEntity, platform_async_setup_entry
from .led_levels import LED_LEVEL_BRIGHTNESS, LedLevel, led_level_from_state

_LOGGER = getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Automatically setup the select entities from the devices list."""
    await platform_async_setup_entry(
        hass,
        entry,
        async_add_entities,
        SetTimerSelect,
    )
    coordinator: AtombergDataUpdateCoordinator = hass.data[DOMAIN][ENTRIES][entry.entry_id]
    async_add_entities(
        LedLevelSelect(coordinator=coordinator, device=device)
        for device in coordinator.devices
        if device.supports_discrete_led_levels
    )


class SetTimerSelect(AtombergEntity, SelectEntity):
    """Set timer select entity."""

    def __init__(
        self, coordinator: AtombergDataUpdateCoordinator, device: AtombergDevice
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator, device, _LOGGER)

        self._attr_unique_id = self._get_unique_id(Platform.SELECT, suffix="set_timer")
        self._attr_name = self._device.name + " set timer"
        self._attr_icon = "mdi:av-timer"
        self._attr_entity_category = EntityCategory.CONFIG

    @property
    def options(self) -> list[str]:
        """Get the available options."""
        return [_t[1] for _t in TIMER_MAPPING]

    @property
    def current_option(self) -> str:
        """Get the current option."""
        return next(
            filter(
                lambda _t: _t[0] == self.device_state[ATTR_TIMER_HOURS],
                TIMER_MAPPING,
            )
        )[1]

    async def async_select_option(self, option: str) -> None:
        """When selected an option."""
        await self._device.async_set_timer(self.options.index(option))


class LedLevelSelect(AtombergEntity, SelectEntity):
    """Select the Renesa Elite moonbeam LED level."""

    def __init__(
        self, coordinator: AtombergDataUpdateCoordinator, device: AtombergDevice
    ) -> None:
        """Initialize the entity."""
        super().__init__(coordinator, device, _LOGGER)

        self._attr_unique_id = self._get_unique_id(Platform.SELECT, suffix="led_level")
        self._attr_name = self._device.name + " LED level"
        self._attr_icon = "mdi:brightness-6"
        self._attr_options = [level.value for level in LedLevel]

    @property
    def current_option(self) -> str:
        """Return the current OFF, Medium, or High level."""
        return led_level_from_state(
            self.device_state.get(ATTR_LED, False),
            self.device_state.get(ATTR_BRIGHTNESS),
        ).value

    async def async_select_option(self, option: str) -> None:
        """Set the moonbeam LED to OFF, Medium, or High."""
        level = LedLevel(option)
        if level is LedLevel.OFF:
            await self._device.async_send_light_command({ATTR_LED: False})
            return

        await self._device.async_send_light_command(
            {
                ATTR_LED: True,
                ATTR_BRIGHTNESS: LED_LEVEL_BRIGHTNESS[level],
            }
        )
