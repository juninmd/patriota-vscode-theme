import json
import os

import pytest

from scripts.build_light import build_theme
from scripts.validate_theme import calculate_contrast_ratio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEMES = ["themes/patriota-color-theme.json", "themes/patriota-light-color-theme.json"]
# Workbench text/background pairs that must stay readable (WCAG AA, >= 4.5:1).
PAIRS = [
    ("button.foreground", "button.background"),
    ("button.foreground", "button.hoverBackground"),
    ("button.foreground", "welcomePage.buttonBackground"),
    ("button.foreground", "welcomePage.buttonHoverBackground"),
    ("extensionButton.prominentForeground", "extensionButton.prominentBackground"),
    ("extensionButton.prominentForeground", "extensionButton.prominentHoverBackground"),
    ("gitDecoration.deletedResourceForeground", "sideBar.background"),
    ("gitDecoration.conflictingResourceForeground", "sideBar.background"),
    ("gitDecoration.stageDeletedResourceForeground", "sideBar.background"),
    ("gitDecoration.modifiedResourceForeground", "sideBar.background"),
    ("editorWarning.foreground", "editor.background"),
]


@pytest.mark.parametrize("path", THEMES)
@pytest.mark.parametrize("fg_key,bg_key", PAIRS)
def test_workbench_pairs_are_readable(path, fg_key, bg_key):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        colors = json.load(f)["colors"]
    if fg_key not in colors or bg_key not in colors:
        pytest.skip(f"{fg_key} or {bg_key} not set")
    ratio = calculate_contrast_ratio(colors[fg_key], colors[bg_key])
    assert ratio >= 4.5, f"{fg_key} {colors[fg_key]} on {bg_key} {colors[bg_key]}: {ratio:.2f}:1"


def test_light_theme_matches_generator():
    with open(os.path.join(ROOT, THEMES[1]), encoding="utf-8") as f:
        committed = json.load(f)
    assert committed == build_theme()
