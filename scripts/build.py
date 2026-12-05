#!/usr/bin/env python3
"""Build the SVG images shown in the profile README.

GitHub renders README images through <img>, so each SVG is standalone: animation is
CSS inside it and the one display font is embedded. Every image is a dark Frost UI card
(see palette.py for why there is no light/dark pair): the header is a clockwork over a
still frame of a shader (header.frag, baked by render_backdrop.py), and the rest are
plain type.

Run:  python3 scripts/build.py   (writes assets/*.svg)
"""

import base64
from html import escape
from pathlib import Path

from gears import TAU, Gear, circle, polar, teeth, train
from logos import LOGOS
from palette import FROST, RADIUS

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

# Bodoni Moda (OFL, see fonts/OFL.txt), pinned to opsz 48 / wght 600 and cut to basic Latin.
FONT = base64.b64encode((HERE / "fonts" / "bodoni-moda-subset.woff2").read_bytes()).decode()
FONT_CSS = ("@font-face{font-family:'Bodoni Moda Subset';font-weight:600;"
            f"src:url(data:font/woff2;base64,{FONT}) format('woff2')}}")

DISPLAY = "'Bodoni Moda Subset','Bodoni 72',Didot,serif"
SANS = ("-apple-system,BlinkMacSystemFont,'Segoe UI','Hiragino Sans','Yu Gothic UI',"
        "'Noto Sans JP',Helvetica,Arial,sans-serif")
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif"

# The plain sections, drawn on a card of the same plate as the header.
THEME = {"page": FROST["plate"], "ink": FROST["ink"], "muted": FROST["muted"], "line": FROST["line"]}
PAD = 18  # extra room above and below a section's content inside its card

BASE_CSS = """
.spin{animation:spin 1s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

def metal(c) -> str:
    """The two gradients the wheels are cut from: `front` and `back`."""
    def grad(name, stops):
        return (f'<linearGradient id="{name}" x1="0" y1="0" x2="1" y2="1">'
                + "".join(f'<stop offset="{k / (len(stops) - 1):.2f}" stop-color="{s}"/>'
                          for k, s in enumerate(stops)) + "</linearGradient>")
    return f"<defs>{grad('front', c['front'])}{grad('back', c['back'])}</defs>"


X0 = 40  # every section's text starts on the same left edge as the header's


def svg(name: str, w: int, h: int, title: str, body: str, css: str = "") -> None:
    font = FONT_CSS if "Bodoni Moda Subset" in body else ""
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">\n'
           f"<title>{escape(title)}</title>\n<style>{font}{css}{BASE_CSS}</style>\n{body}\n</svg>\n")
    (ASSETS / name).write_text(doc)


def t(x, y, s, fill, size=13, family=SANS, **attrs) -> str:
    """A <text>. Keyword args become attributes (underscores turn into dashes)."""
    extra = "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items())
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
            f'font-family="{family}"{extra}>{escape(s)}</text>')


def text_width(s: str, size: float) -> float:
    """Rough advance width of proportional sans text; errs wide so runs never collide."""
    em = {**dict.fromkeys("iljIf.,:;'|!/()[] ", .32), **dict.fromkeys("mwMW", .86)}
    return size * sum(em.get(c, .68 if c.isupper() or c.isdigit() else .56) for c in s)


def title(y, s, theme) -> str:
    return t(X0, y, s, theme["ink"], 30, DISPLAY, font_weight="600")


def rule(y, theme, x1=X0, x2=760) -> str:
    return f'<line x1="{x1}" y1="{y + .5}" x2="{x2}" y2="{y + .5}" stroke="{theme["line"]}"/>'


def spin(g: Gear, inner: str) -> str:
    """`inner` turning about the gear's centre at the gear's speed."""
    rev = ";animation-direction:reverse" if g.speed < 0 else ""
    return (f'<g class="spin" style="transform-origin:{g.x:.2f}px {g.y:.2f}px;'
            f'animation-duration:{1 / abs(g.speed):.3f}s{rev}">{inner}</g>')


def wheel(g: Gear, m, plate, *, spokes=5, twist=.45, hub=None, metal="front") -> str:
    """A clock wheel: toothed rim, curved spokes, an inner ring, and a slotted screw at the hub."""
    x, y, r = g.x, g.y, m * g.z / 2
    rim_in = r - 1.25 * m - max(2.5, 1.5 * m)
    hub = hub if hub is not None else max(5.0, r * .18)
    fill = f"url(#{metal})"
    mid = (hub + rim_in) / 2
    arms = "".join(f"M{polar(x, y, hub - .5, a)}Q{polar(x, y, mid, a + twist * .6)} "
                   f"{polar(x, y, rim_in + .5, a + twist)}"
                   for a in (g.rot + k * TAU / spokes for k in range(spokes)))
    slot = f"M{polar(x, y, hub * .7, g.rot + .4)}L{polar(x, y, hub * .7, g.rot + .4 + TAU / 2)}"
    return spin(g, f'<path d="{teeth(x, y, g.z, m, g.rot)}{circle(x, y, rim_in)}" fill="{fill}" '
                   f'fill-rule="evenodd"/>'
                   f'<path d="{arms}" fill="none" stroke="{fill}" stroke-width="{max(1.4, m * .7):.1f}" '
                   f'stroke-linecap="round"/>'
                   f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{hub + (rim_in - hub) * .62:.2f}" fill="none" '
                   f'stroke="{fill}" stroke-width="{max(.8, m * .35):.1f}"/>'
                   f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{hub:.2f}" fill="{fill}"/>'
                   f'<path d="{slot}" stroke="{plate}" stroke-width="{max(1.2, hub * .22):.1f}" '
                   f'stroke-linecap="round"/>')


def outline(x, y, z, m, mark, rot=0.0) -> str:
    """A faint, still outline of a gear far behind the others."""
    r = m * z / 2
    arms = "".join(f"M{polar(x, y, r * .2, a)}L{polar(x, y, r * .62, a)}" for a in (k * TAU / 6 for k in range(6)))
    d = teeth(x, y, z, m, rot) + circle(x, y, r * .62) + circle(x, y, r * .2) + arms
    return f'<path d="{d}" fill="none" stroke="{mark}" stroke-opacity=".12"/>'


def dial(cx, cy, r, mark) -> str:
    """A still ring of Roman numerals behind the wheel."""
    numerals = "XII I II III IV V VI VII VIII IX X XI".split()
    marks = "".join(t(cx, cy - r + 4, n, mark, 10, SERIF, text_anchor="middle", fill_opacity=".3",
                      transform=f"rotate({k * 30} {cx} {cy})") for k, n in enumerate(numerals))
    ticks = "".join(f"M{polar(cx, cy, r + 8, k * TAU / 60)}L{polar(cx, cy, r + (13 if k % 5 == 0 else 10), k * TAU / 60)}"
                    for k in range(60))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r + 8}" fill="none" stroke="{mark}" stroke-opacity=".18"/>'
            f'<path d="{ticks}" stroke="{mark}" stroke-opacity=".24"/>' + marks)


# --- header: a clockwork over a shader -------------------

INTRO = [
    "Mostly TypeScript: Angular, Ionic and NestJS on AWS.",
    "Outside work: Rust, mobile apps, shaders, Kaggle.",
]


def header(c=FROST) -> None:
    w, h, m = 800, 260, 2.6
    cx, cy = 575, 140
    g = train((cx, cy), 50, m, 1 / 14, [
        (0, 18, -40),     # 1 front, driven by the drum
        (1, 44, "axle"),  # 2 back, on the same shaft
        (2, 30, 25),      # 3
        (3, 36, 95),      # 4
        (2, 24, -95),     # 5
        (0, 16, 205),     # 6 front, left of the drum
        (4, 14, 150),     # 7
    ])
    back = (outline(790, 30, 60, 3, c['mark'], .05) + outline(430, 292, 56, 3, c['mark'], .1)
            + outline(700, 268, 40, 3, c['mark'], .2) + dial(cx, cy, 118, c['mark']))
    behind = "".join(wheel(g[i], m, c["plate"], metal="back", spokes=s) for i, s in ((2, 6), (3, 5), (4, 5), (5, 4), (7, 3)))
    rim_in = m * 50 / 2 - 1.25 * m - 3.9
    arms = "".join(f"M{polar(cx, cy, 7, a)}L{polar(cx, cy, rim_in + .5, a)}" for a in (k * TAU / 10 for k in range(10)))
    drum = spin(g[0], f'<path d="{teeth(cx, cy, 50, m)}{circle(cx, cy, rim_in)}" fill="url(#front)" '
                      f'fill-rule="evenodd"/><path d="{arms}" stroke="url(#back)" stroke-width="1.6"/>')
    front = drum + wheel(g[1], m, c["plate"], spokes=4) + wheel(g[6], m, c["plate"], spokes=4)
    clockwork = back + behind + front
    words = (t(X0, 100, "s@i", c["ink"], 64, DISPLAY, font_weight="600")
             + t(X0 + 2, 132, "Full-stack engineer, Tokyo", c["muted"], 14)
             + "".join(t(X0 + 2, 178 + i * 24, line, c["ink"], 15) for i, line in enumerate(INTRO)))
    backdrop = base64.b64encode((HERE / "backdrop.webp").read_bytes()).decode()
    body = (metal(c) + f'<defs><clipPath id="plate"><rect width="{w}" height="{h}" rx="{RADIUS}"/></clipPath></defs>'
            f'<rect width="{w}" height="{h}" rx="{RADIUS}" fill="{c['plate']}"/>'
            f'<image href="data:image/webp;base64,{backdrop}" width="{w}" height="{h}" '
            f'clip-path="url(#plate)" preserveAspectRatio="none"/>'
            f'<g clip-path="url(#plate)">{clockwork}</g>' + words
            + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{RADIUS}" fill="none" '
              f'stroke="{c["edge"]}"/>')
    svg("header.svg", w, h, "s@i — full-stack engineer in Tokyo. " + " ".join(INTRO), body)


# --- the plain sections -------------------------------------------------------

NOW = [
    ("Desk Buddy", "A tray pet that levels up with your CPU", "Rust, Tauri"),
    ("shaders-art", "A museum of fragment shaders", "GLSL, TypeScript"),
    ("RSNA Knee MRI", "Kaggle, weakly-supervised multi-label", "Python"),
]

CERTS = [
    ("AWS Certified Solutions Architect – Professional", "Amazon Web Services"),
    ("JDLA Deep Learning for ENGINEER (E資格)", "Japan Deep Learning Association"),
    ("Applied Information Technology Engineer (応用情報)", "IPA"),
]

# What I actually reach for, in one row. (logo slug or None, name)
STACK = [("typescript", "TypeScript"), ("angular", "Angular"), ("ionic", "Ionic"), ("nestjs", "NestJS"),
         (None, "AWS"), ("rust", "Rust"), ("python", "Python"), (None, "GLSL")]


GLYPHS = {"AWS": "#ff9900", "GLSL": "#5586a4", "p5.js": "#ed225d", "Kaggle": "#20beff"}


def logo(slug, x, y, size, fill) -> str:
    """A Simple Icons logo, one flat color, with its top-left corner at (x, y)."""
    return (f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" '
            f'd="{LOGOS[slug][1]}" fill="{fill}"/>')


def table(rows, y, theme, row_h=40) -> tuple[str, float]:
    """Rows of name / note / detail divided by hairlines; returns (markup, y below)."""
    out = [rule(y, theme)]
    for name, note, detail in rows:
        base = y + row_h / 2 + 5
        out.append(t(X0, base, name, theme["ink"], 15, font_weight="600")
                   + (t(232, base, note, theme["muted"], 14) if note else "")
                   + t(760, base, detail, theme["muted"], 13, text_anchor="end")
                   + rule(y + row_h, theme))
        y += row_h
    return "".join(out), y


def now(theme) -> tuple[str, int, str]:
    rows, end = table(NOW, 58, theme)
    return title(40, "Now", theme) + rows, int(end + 8), "Now: " + "; ".join(f"{n} — {s} ({d})" for n, s, d in NOW)


def certifications(theme) -> tuple[str, int, str]:
    rows, end = table([(c, "", issuer) for c, issuer in CERTS], 58, theme)
    return (title(40, "Certifications", theme) + rows, int(end + 8),
            "Certifications: " + "; ".join(c for c, _ in CERTS))


def luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return sum(k * (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
               for k, c in zip((.2126, .7152, .0722), (r, g, b)))


def readable(brand: str, theme) -> str:
    """The brand color, unless it nearly vanishes on this theme's page; then the text color."""
    a, b = luminance(brand), luminance(theme["page"])
    return brand if (max(a, b) + .05) / (min(a, b) + .05) >= 2 else theme["ink"]


def stack(theme) -> tuple[str, int, str]:
    pitch, size, y = 76, 26, 92
    out = [title(40, "Stack", theme)]
    for i, (slug, name) in enumerate(STACK):
        cx = X0 + pitch / 2 + i * pitch
        if slug in LOGOS:
            out.append(logo(slug, cx - size / 2, y - size / 2, size, readable(LOGOS[slug][0], theme)))
        else:
            color = readable(GLYPHS.get(name, theme["ink"]), theme)
            out.append(t(cx, y + 5, name, color, 14, MONO, font_weight="bold", text_anchor="middle"))
        out.append(t(cx, y + 32, name, theme["muted"], 11, text_anchor="middle"))
    return "".join(out), y + 46, "Stack: " + ", ".join(n for _, n in STACK)


def kaggle(theme) -> tuple[str, int, str]:
    return (t(X0, 22, "Kaggle", theme["ink"], 14, font_weight="600")
            + t(X0 + 58, 22, "sigmatango ↗", theme["muted"], 14), 32, "Kaggle: sigmatango")


def card(w, h, inner) -> str:
    """A section's content on a Frost card, moved down by PAD."""
    return (f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{RADIUS}" fill="{FROST["plate"]}" '
            f'stroke="{FROST["edge"]}"/><g transform="translate(0 {PAD})">{inner}</g>')


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    header()
    for name, section in (("now", now), ("stack", stack), ("certifications", certifications), ("kaggle", kaggle)):
        body, h, alt = section(THEME)
        h += 2 * PAD
        svg(f"{name}.svg", 800, h, alt, card(800, h, body))


if __name__ == "__main__":
    main()
