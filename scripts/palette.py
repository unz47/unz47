"""Header colors for each GitHub theme, taken from Frost UI (unz47/design-system).

Shared by build.py (the clockwork and type) and render_backdrop.py (the shader).
"""

HEADER = {
    "dark": {
        "plate": "#12141f",   # bg.surface
        "ink": "#eef2f7",     # text.primary
        "muted": "#9ca6bc",   # text.secondary
        "mark": "#9bdcf0",    # accent (dial, faint outlines)
        # front wheels: frost ice; back wheels: steel
        "front": ["#e8fcff", "#9bdcf0", "#5294ad", "#397186"],
        "back": ["#9ca6bc", "#5c6478", "#2c3244"],
        # shader: line colors and edge darkening
        "line_a": "#85c9e5", "line_b": "#877590", "vignette": 0.35,
    },
    "light": {
        "plate": "#eef2f7",   # bg.base
        "ink": "#0a0c14",     # text.primary
        "muted": "#5c6478",   # text.muted
        "mark": "#397186",    # accent
        "front": ["#85c9e5", "#5294ad", "#397186", "#2c3244"],
        "back": ["#b8becf", "#9ca6bc", "#5c6478"],
        "line_a": "#397186", "line_b": "#6b4c7a", "vignette": 0.0,
    },
}
