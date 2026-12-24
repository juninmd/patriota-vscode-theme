"""Contrast of what VS Code really paints, including the colors it falls back to when a key is not set."""
import json
import os

import pytest

from scripts.validate_theme import calculate_contrast_ratio, hex_to_rgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ["themes/patriota-color-theme.json", "themes/patriota-light-color-theme.json"]
# Defaults registered by VS Code in suggestWidget.ts and in the theme color registry.
FALLBACK = {
    "editorSuggestWidget.background": "editorWidget.background",
    "editorSuggestWidget.selectedBackground": "quickInputList.focusBackground",
    "editorSuggestWidget.selectedForeground": "quickInputList.focusForeground",
    "editorSuggestWidget.focusHighlightForeground": "list.focusHighlightForeground",
}
SUGGEST_ROW = ("editorSuggestWidget.background", "editorSuggestWidget.selectedBackground")
# (text, layers painted from bottom to top)
PAIRS = [
    ("editorSuggestWidget.selectedForeground", SUGGEST_ROW),
    ("editorSuggestWidget.focusHighlightForeground", SUGGEST_ROW),
    ("statusBarItem.errorForeground", ("statusBarItem.errorBackground",)),
    ("errorForeground", ("sideBar.background",)),
    ("list.errorForeground", ("sideBar.background",)),
]


def resolve(colors, key):
    return colors.get(key) or colors.get(FALLBACK.get(key))


def flatten(layers):
    """Composites translucent layers and returns the opaque color the user sees."""
    red = green = blue = 0
    for color in layers:
        alpha = int(color[7:9], 16) / 255 if len(color) == 9 else 1
        top = hex_to_rgb(color[:7])
        red, green, blue = (t * alpha + b * (1 - alpha) for t, b in zip(top, (red, green, blue)))
    return "#{:02x}{:02x}{:02x}".format(round(red), round(green), round(blue))


@pytest.mark.parametrize("path", THEMES)
@pytest.mark.parametrize("text_key,layer_keys", PAIRS)
def test_painted_text_is_readable(path, text_key, layer_keys):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        colors = json.load(f)["colors"]
    text, layers = resolve(colors, text_key), [resolve(colors, k) for k in layer_keys]
    if not text or not all(layers):
        pytest.skip(f"{text_key} uses the VS Code default colors")
    background = flatten(layers)
    ratio = calculate_contrast_ratio(text, background)
    assert ratio >= 4.5, f"{text_key} {text} on {background}: {ratio:.2f}:1"


@pytest.mark.parametrize("path", THEMES)
@pytest.mark.parametrize("kind", ["info", "warning", "error"])
def test_validation_message_sets_its_own_text_color(path, kind):
    """Without the key, the message inherits the page text color, which ignores the box color."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        colors = json.load(f)["colors"]
    background = colors.get(f"inputValidation.{kind}Background")
    if not background:
        pytest.skip("uses the VS Code default colors")
    text = colors.get(f"inputValidation.{kind}Foreground")
    assert text, f"inputValidation.{kind}Foreground is not set"
    assert calculate_contrast_ratio(text, background) >= 4.5
