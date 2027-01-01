"""Shared pieces for the profile artwork. Standard library only.

GitHub shows README images without web fonts, so text is drawn as outlines
taken from data/glyphs.json. Every SVG carries a <title> and <desc>.
"""
import cmath
import json
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = Path(__file__).resolve().parent / "data"
GLYPHS = json.loads((DATA / "glyphs.json").read_text(encoding="utf-8"))["styles"]
ICONS = json.loads((DATA / "icons.json").read_text(encoding="utf-8"))["icons"]

BLACK, NAVY, EDGE = "#04050A", "#0B1030", "#262C55"
PURPLE, CYAN = "#8B5CF6", "#67D5E8"
INK, MUTED = "#ECEAFB", "#A3A7C7"


def measure(text, size, style="body", track=0):
    font = GLYPHS[style]
    return sum(font["glyphs"][c][0] + track for c in text) * size / font["upm"]


def wrap(text, size, width, style="body"):
    lines = [""]
    for word in text.split():
        trial = f"{lines[-1]} {word}".strip()
        if measure(trial, size, style) <= width:
            lines[-1] = trial
        else:
            lines.append(word)
    return lines


class Canvas:
    def __init__(self, width, height, title, desc):
        self.w, self.h, self.title, self.desc = width, height, title, desc
        self.defs, self.body, self.css, self.used = [], [], "", {}

    def add(self, markup):
        self.body.append(markup)

    def text(self, x, y, text, size, style="body", fill=INK, track=0, anchor="start"):
        if anchor == "end":
            x -= measure(text, size, style, track)
        font, scale = GLYPHS[style], size / GLYPHS[style]["upm"]
        uses, pen = [], 0
        for char in text:
            advance, outline = font["glyphs"][char]
            if outline:
                gid = f"{style[0]}{ord(char)}"
                self.used[gid] = outline
                uses.append(f'<use href="#{gid}" x="{pen}"/>')
            pen += advance + track
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) '
                 f'scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')

    def paragraph(self, x, y, text, size, width, leading, fill=MUTED):
        for i, line in enumerate(wrap(text, size, width)):
            self.text(x, y + i * leading, line, size, fill=fill)

    def icon(self, x, y, size, name, fill=INK):
        body = (f'<path d="{ICONS[name]}"/>' if name in ICONS else DRAWN[name])
        self.add(f'<g fill="{fill}" color="{fill}" transform="translate({x:.1f} {y:.1f}) '
                 f'scale({size / 24:.4f})">{body}</g>')

    def panel(self, radius=14):
        self.defs.append(f'<linearGradient id="bg" x1="0" y1="1" x2="1" y2="0">'
                         f'<stop offset=".35" stop-color="{BLACK}"/>'
                         f'<stop offset="1" stop-color="{NAVY}"/></linearGradient>')
        self.add(f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" '
                 f'rx="{radius}" fill="url(#bg)" stroke="{EDGE}"/>')

    def save(self, name):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        style = f"<style>{self.css}</style>" if self.css else ""
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
               f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
               f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
               f'{style}<defs>{"".join(self.defs)}{glyphs}</defs>{"".join(self.body)}</svg>\n')
        path = ASSETS / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8", newline="\n")


# Simple marks for tools that have no Simple Icons entry.
_LINE = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
DRAWN = {
    "powershell": f'<path {_LINE} d="M4 5l8 7-8 7M13 19h7"/>',
    "nmap": f'<g {_LINE}><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.5"/></g>',
    "iptables": f'<path {_LINE} d="M3 5h18v14H3zM3 12h18M9 5v7M15 12v7"/>',
    "windows": '<path d="M3 3h8.4v8.4H3zM12.6 3H21v8.4h-8.4zM3 12.6h8.4V21H3zM12.6 12.6H21V21h-8.4z"/>',
    "directory": f'<path {_LINE} d="M12 8v4M5 16v-4h14v4M9.5 3h5v5h-5zM2.5 16h5v5h-5zM16.5 16h5v5h-5z"/>',
    "chart": f'<path {_LINE} d="M3 3v18h18M7 15l4-5 4 3 5-7"/>',
    "window": f'<path {_LINE} d="M3 4h18v16H3zM3 9h18"/>',
    "helmet": f'<path {_LINE} d="M3 18h18M5 18v-3a7 7 0 0114 0v3M10 8V5h4v3"/>',
}


# Riemann zeta on the critical line, by Borwein's alternating series.
_N = 60
_D, _acc = [], 0
for _i in range(_N + 1):
    _acc += _N * math.factorial(_N + _i - 1) * 4 ** _i / (math.factorial(_N - _i) * math.factorial(2 * _i))
    _D.append(_acc)


def zeta(t):
    s = 0.5 + 1j * t
    total = sum((-1) ** k * (_D[k] - _D[_N]) * cmath.exp(-s * math.log(k + 1)) for k in range(_N))
    return -total / (_D[_N] * (1 - 2 ** (1 - s)))


def hardy_z(t):
    """Real-valued Z(t): same size as zeta(1/2 + it), crossing zero where zeta does."""
    theta = t / 2 * math.log(t / (2 * math.pi)) - t / 2 - math.pi / 8 + 1 / (48 * t)
    return (cmath.exp(1j * theta) * zeta(t)).real


def polyline(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
