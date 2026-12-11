"""Discrete LED level helpers for Atomberg fans."""

from enum import StrEnum

LED_BRIGHTNESS_MEDIUM = 10
LED_BRIGHTNESS_HIGH = 100
LED_BRIGHTNESS_MIDPOINT = (
    LED_BRIGHTNESS_MEDIUM + LED_BRIGHTNESS_HIGH
) // 2

DISCRETE_LED_LEVEL_MODELS = frozenset({"renesa_elite"})
DISCRETE_LED_LEVEL_SERIES = frozenset({"S2"})


class LedLevel(StrEnum):
    """Supported Renesa Elite moonbeam LED levels."""

    OFF = "OFF"
    MEDIUM = "Medium"
    HIGH = "High"


LED_LEVEL_BRIGHTNESS = {
    LedLevel.MEDIUM: LED_BRIGHTNESS_MEDIUM,
    LedLevel.HIGH: LED_BRIGHTNESS_HIGH,
}


def _normalize_model(model: str | None) -> str:
    """Normalize an Atomberg model name for capability matching."""
    return (model or "").strip().lower().replace("-", "_").replace(" ", "_")


def supports_discrete_led_levels(series: str | None, model: str | None) -> bool:
    """Return whether a fan exposes the Renesa Elite two-stage moonbeam LED."""
    return (
        (series or "").upper() in DISCRETE_LED_LEVEL_SERIES
        or _normalize_model(model) in DISCRETE_LED_LEVEL_MODELS
    )


def quantize_discrete_led_brightness(brightness: int) -> int:
    """Map an arbitrary 1..100 brightness to the fan's Medium or High stage."""
    if brightness < 1 or brightness > 100:
        raise ValueError("Brightness must be in the range 1..100")
    return (
        LED_BRIGHTNESS_MEDIUM
        if brightness < LED_BRIGHTNESS_MIDPOINT
        else LED_BRIGHTNESS_HIGH
    )


def led_level_from_state(is_on: bool, brightness: int | None) -> LedLevel:
    """Map a fan state payload to an OFF, Medium, or High level."""
    if not is_on:
        return LedLevel.OFF
    if brightness is None:
        return LedLevel.HIGH
    return (
        LedLevel.MEDIUM
        if brightness < LED_BRIGHTNESS_MIDPOINT
        else LedLevel.HIGH
    )
