"""Tests for Atomberg discrete LED levels."""

import importlib.util
import unittest
from pathlib import Path

MODULE_PATH = (
    Path(__file__).parents[1]
    / "custom_components"
    / "atomberg"
    / "led_levels.py"
)
SPEC = importlib.util.spec_from_file_location("atomberg_led_levels", MODULE_PATH)
assert SPEC and SPEC.loader
led_levels = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(led_levels)


class DiscreteLedLevelTests(unittest.TestCase):
    """Validate Renesa Elite LED capability and stage mapping."""

    def test_exposes_requested_select_options_and_commands(self) -> None:
        """Expose the requested labels with the two fan brightness commands."""
        assert [level.value for level in led_levels.LedLevel] == [
            "OFF",
            "Medium",
            "High",
        ]
        assert led_levels.LED_LEVEL_BRIGHTNESS == {
            led_levels.LedLevel.MEDIUM: 10,
            led_levels.LedLevel.HIGH: 100,
        }

    def test_detects_renesa_elite_by_model_or_series(self) -> None:
        """Detect discrete LED support from either model or device series."""
        assert led_levels.supports_discrete_led_levels("S1", "renesa_elite")
        assert led_levels.supports_discrete_led_levels("S2", None)
        assert not led_levels.supports_discrete_led_levels("I1", "aris")

    def test_quantizes_brightness_to_medium_or_high(self) -> None:
        """Snap arbitrary brightness values to the two hardware stages."""
        assert led_levels.quantize_discrete_led_brightness(1) == 10
        assert led_levels.quantize_discrete_led_brightness(54) == 10
        assert led_levels.quantize_discrete_led_brightness(55) == 100
        assert led_levels.quantize_discrete_led_brightness(100) == 100

    def test_rejects_out_of_range_brightness(self) -> None:
        """Reject values outside the Atomberg 1..100 brightness range."""
        for value in (0, 101):
            try:
                led_levels.quantize_discrete_led_brightness(value)
            except ValueError:
                continue
            msg = f"Expected ValueError for brightness {value}"
            raise AssertionError(msg)

    def test_maps_device_state_to_three_levels(self) -> None:
        """Map device LED state to the three select options."""
        assert (
            led_levels.led_level_from_state(False, 100)
            == led_levels.LedLevel.OFF
        )
        assert (
            led_levels.led_level_from_state(True, 10)
            == led_levels.LedLevel.MEDIUM
        )
        assert (
            led_levels.led_level_from_state(True, 100)
            == led_levels.LedLevel.HIGH
        )
        assert (
            led_levels.led_level_from_state(True, None)
            == led_levels.LedLevel.HIGH
        )


if __name__ == "__main__":
    unittest.main()
