"""Colors for every README image, taken from Frost UI's dark theme (unz47/design-system).

GitHub picks <picture> sources by the OS color scheme, not by the GitHub theme the viewer
chose, so theme-switched images can land on the wrong page color. Every image is instead
its own dark Frost card, which reads the same on GitHub's light and dark pages.

Shared by build.py and render_backdrop.py (the shader).
"""

FROST = {
    "plate": "#12141f",   # bg.surface: every card
    "edge": "#1e2230",    # border.subtle: the card's outline
    "ink": "#eef2f7",     # text.primary
    "muted": "#9ca6bc",   # text.secondary
    "line": "#2c3244",    # border.default: table rules
    "mark": "#9bdcf0",    # accent: dial, faint outlines
    # front wheels: frost ice; back wheels: steel
    "front": ["#e8fcff", "#9bdcf0", "#5294ad", "#397186"],
    "back": ["#9ca6bc", "#5c6478", "#2c3244"],
    # shader: line colors and edge darkening
    "line_a": "#85c9e5", "line_b": "#877590", "vignette": 0.35,
}

RADIUS = 12  # radius.surface
