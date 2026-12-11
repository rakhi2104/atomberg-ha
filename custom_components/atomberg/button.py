"""Button platform for Atomberg integration."""

from logging import getLogger

from homeassistant.components.button import ButtonEntity
from homeassistant.components.light import ATTR_BRIGHTNESS
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_CONTROL_METHOD, DOMAIN, ENTRIES, MANUFACTURER, ControlMethod
from .coordinator import AtombergDataUpdateCoordinator
from .device import ATTR_LED, AtombergDevice
from .entity import AtombergEntity
from .ir_button import async_setup_entry as ir_async_setup_entry
from .led_levels import LED_LEVEL_BRIGHTNESS, LedLevel

_LOGGER = getLogger(__name__)

LED_LEVEL_ICONS = {
    LedLevel.OFF: "mdi:lightbulb-off-outline",
    LedLevel.MEDIUM: "mdi:brightness-5",
    LedLevel.HIGH: "mdi:brightness-7",
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Atomberg button entities from a config entry."""
    if entry.data.get(CONF_CONTROL_METHOD) == ControlMethod.IR:
        await ir_async_setup_entry(hass, entry, async_add_entities)
        return

    coordinator: AtombergDataUpdateCoordinator = hass.data[DOMAIN][ENTRIES][
        entry.entry_id
    ]
    devices = [
        device for device in coordinator.devices if device.supports_discrete_led_levels
    ]
    async_add_entities(
        LedLevelButton(coordinator, device, level)
        for device in devices
        for level in LedLevel
    )
    _remove_legacy_led_level_selects(hass, devices)


def _remove_legacy_led_level_selects(
    hass: HomeAssistant, devices: list[AtombergDevice]
) -> None:
    """Remove dropdown entities replaced by the three accessible buttons."""
    registry = er.async_get(hass)
    for device in devices:
        unique_id = f"{MANUFACTURER}.{device.id}_led_level_{Platform.SELECT}"
        entity_id = registry.async_get_entity_id(Platform.SELECT, DOMAIN, unique_id)
        if entity_id:
            registry.async_remove(entity_id)


class LedLevelButton(AtombergEntity, ButtonEntity):
    """Set a Renesa Elite moonbeam LED to one discrete level."""

    def __init__(
        self,
        coordinator: AtombergDataUpdateCoordinator,
        device: AtombergDevice,
        level: LedLevel,
    ) -> None:
        """Initialize the LED level button."""
        super().__init__(coordinator, device, _LOGGER)

        self._level = level
        suffix = f"led_{level.name.lower()}"
        self._attr_unique_id = self._get_unique_id(Platform.BUTTON, suffix=suffix)
        self._attr_name = f"{self._device.name} LED {level.value}"
        self._attr_icon = LED_LEVEL_ICONS[level]

    async def async_press(self) -> None:
        """Set the moonbeam LED to this button's level."""
        if self._level is LedLevel.OFF:
            await self._device.async_send_light_command({ATTR_LED: False})
            return

        await self._device.async_send_light_command(
            {
                ATTR_LED: True,
                ATTR_BRIGHTNESS: LED_LEVEL_BRIGHTNESS[self._level],
            }
        )
