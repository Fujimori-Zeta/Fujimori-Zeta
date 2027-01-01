"""Draw the banner, dividers, tech panel and project cards.

Run: python scripts/build_assets.py
"""
import math

from design import BLACK, CYAN, EDGE, INK, MUTED, NAVY, PURPLE, Canvas, hardy_z, measure, polyline, zeta


def banner(name, w, h, origin, unit, draw_text):
    c = Canvas(w, h, "Zeta / Nyx: security research and systems engineering",
               "The name ZETA beside a plot of the Riemann zeta function on its critical line. "
               "A point of light slowly follows the curve.")
    c.defs.append(
        f'<radialGradient id="sky" cx="{origin[0] / w + .06:.3f}" cy="{origin[1] / h:.3f}" r=".75">'
        f'<stop offset="0" stop-color="#171447"/><stop offset=".45" stop-color="{NAVY}"/>'
        f'<stop offset="1" stop-color="{BLACK}"/></radialGradient>'
        f'<clipPath id="frame"><rect width="{w}" height="{h}" rx="16"/></clipPath>')
    points = [(origin[0] + z.real * unit, origin[1] - z.imag * unit)
              for z in (zeta(i * 50 / 1500) for i in range(1501))]
    c.defs.append(f'<path id="curve" pathLength="1000" d="{polyline(points)}"/>')
    c.css = (".c{fill:none;stroke-linejoin:round;stroke-linecap:round}"
             ".m{animation:m 48s linear infinite}"
             "@keyframes m{from{stroke-dashoffset:0}to{stroke-dashoffset:-1000}}"
             "@media (prefers-reduced-motion:reduce){.m{animation:none;stroke-dashoffset:-640}}")
    x, y = origin
    c.add(f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#sky)"/>'
          f'<path d="M0 {y}H{w}M{x} 0V{h}" stroke="{EDGE}" opacity=".7"/>'
          f'<use href="#curve" class="c" stroke="{PURPLE}" stroke-width="7" opacity=".13"/>'
          f'<use href="#curve" class="c" stroke="{PURPLE}" stroke-width="1.6" opacity=".9"/>'
          f'<use href="#curve" class="c m" stroke="{CYAN}" stroke-width="2.4" stroke-dasharray="16 984"/>'
          f'<circle cx="{x}" cy="{y}" r="4" fill="{BLACK}" stroke="{INK}" stroke-width="1.5"/></g>')
    draw_text(c)
    c.save(name)


def wide_text(c):
    c.text(66, 236, "ZETA", 132, "display", track=20)
    c.text(74, 292, "Security research and systems engineering", 25, "body")
    c.text(74, 388, "Also known as Nyx", 18, fill=MUTED)
    c.text(74, 414, "Curve: the Riemann zeta function on its critical line", 15, fill=MUTED)


def narrow_text(c):
    c.text(33, 408, "ZETA", 128, "display", track=20)
    c.text(38, 462, "Security research and", 29)
    c.text(38, 500, "systems engineering", 29)
    c.text(38, 556, "Also known as Nyx", 22, fill=MUTED)


def dividers():
    for name, start in (("divider-1.svg", 14), ("divider-2.svg", 114), ("divider-3.svg", 214)):
        c = Canvas(1280, 64, "Section divider", "A slice of the Riemann zeta function.")
        values = [hardy_z(start + i * 46 / 900) for i in range(901)]
        peak = max(map(abs, values))
        points = [(i * 1280 / 900, 32 - v / peak * 27 * math.sin(math.pi * i / 900)) for i, v in enumerate(values)]
        c.defs.append(f'<linearGradient id="f" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1280" y2="0">'
                      f'<stop offset="0" stop-color="{PURPLE}" stop-opacity="0"/>'
                      f'<stop offset=".5" stop-color="{PURPLE}"/>'
                      f'<stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient>')
        c.add(f'<path d="{polyline(points)}" fill="none" stroke="url(#f)" stroke-width="2" stroke-linejoin="round"/>')
        c.save(f"section-dividers/{name}")


ARSENAL = [
    ("Languages", [("python", "Python"), ("rust", "Rust"), ("c", "C"), ("cplusplus", "C++"), ("gnubash", "Bash"),
                   ("go", "Go"), ("solidity", "Solidity"), ("javascript", "JavaScript"), ("openjdk", "Java"),
                   ("powershell", "PowerShell"), ("html5", "HTML5")]),
    ("Security", [("burpsuite", "Burp Suite"), ("metasploit", "Metasploit"), ("nmap", "Nmap"),
                  ("wireshark", "Wireshark"), ("torproject", "Tor"), ("iptables", "iptables")]),
    ("Frameworks", [("tensorflow", "TensorFlow"), ("pandas", "Pandas"), ("chart", "Matplotlib"),
                    ("window", "PyQt"), ("helmet", "Hardhat")]),
    ("Platforms", [("linux", "Linux"), ("windows", "Windows"), ("directory", "Active Directory"),
                   ("ethereum", "Ethereum"), ("git", "Git"), ("github", "GitHub")]),
]


def arsenal(name, width, left, stacked):
    size, icon, gap, row = 15, 18, 26, 36
    rows, y = [], 30
    for label, items in ARSENAL:
        top = y
        if stacked:
            y += 34
        x = left
        for key, text in items:
            span = icon + 9 + measure(text, size)
            if x > left and x + span > width - 24:
                x, y = left, y + row
            rows.append((x, y, key, text))
            x += span + gap
        rows.append((28, top, None, label))
        y += row + 22
    height = y - 12
    c = Canvas(width, height, "Technical arsenal",
               ". ".join(f"{label}: {', '.join(t for _, t in items)}" for label, items in ARSENAL) + ".")
    c.panel()
    for x, y, key, text in rows:
        if key:
            c.icon(x, y, icon, key, "#B79CFF")
            c.text(x + icon + 9, y + 14, text, size)
        else:
            c.text(x, y + 14, text, 15, "title", MUTED)
    c.save(name)


# Each card has a small drawing of what the project does, 104 by 56 units.
def line(d, color=PURPLE, width=1.8, extra=""):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def dot(x, y, r=4, color=PURPLE):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


MERKLE = (line("M52 6L26 28M52 6L78 28M26 28L12 50M26 28L40 50M78 28L64 50") + line("M78 28L92 50", CYAN)
          + dot(52, 6, 5) + "".join(dot(x, 28) for x in (26, 78)) + "".join(dot(x, 50) for x in (12, 40, 64))
          + dot(92, 50, 4, CYAN))
FAN_CURVE = line("M4 2V52H102", EDGE) + line("M6 46H28L46 38L64 20L80 8H100") + dot(64, 20, 4, CYAN)
PACKETS = "".join(f'<rect x="{4 + i * 12}" y="{52 - h}" width="8" height="{h}" rx="2" fill="{CYAN if h > 40 else PURPLE}"/>'
                  for i, h in enumerate((12, 16, 11, 46, 14, 44, 12, 15)))
CHECKS = "".join(line(f"M30 {y}H{x}", EDGE, 5) + line(f"M4 {y}l5 5 9-10", col)
                 for y, x, col in ((8, 98, PURPLE), (28, 82, PURPLE), (48, 92, CYAN)))
CIRCUIT = line("M8 44L36 14L66 42L96 12") + dot(8, 44, 5) + dot(36, 14, 5) + dot(66, 42, 5) + dot(96, 12, 5, CYAN)
FRAGMENTS = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="10" rx="2" fill="{col}"/>' for x, y, w, col in (
    (4, 4, 30, PURPLE), (40, 4, 14, EDGE), (60, 4, 40, EDGE), (4, 23, 14, EDGE), (24, 23, 38, CYAN),
    (68, 23, 32, EDGE), (4, 42, 44, EDGE), (54, 42, 20, PURPLE), (80, 42, 20, EDGE)))

CARDS = [
    ("journalist-verification", "Journalist verification", MERKLE,
     "Prove a journalist is credible without revealing who they are. Contract prototype built; the "
     "zero-knowledge layer is at the design stage.", "Solidity, Hardhat, zk-SNARK design"),
    ("forcanitro", "ForcaNitro", FAN_CURVE,
     "Fan control for the Acer Nitro AN515-58. Custom curves, temperature targets, and a watchdog that "
     "hands the fans back if the app crashes.", "Python, PyQt6, embedded controller"),
    ("covert-channel-lab", "Covert Channel Detection Lab", PACKETS,
     "Models how hidden data looks in DNS, ICMP, HTTP headers and file metadata, then measures how often "
     "detection rules catch it. Fully offline.", "Python, detection engineering"),
    ("aegis", "Aegis", CHECKS,
     "Command-line website check covering SSL certificates, HTTP security headers and common signs of "
     "phishing, with plain explanations.", "Python, web security"),
    ("privnet", "PrivNet", CIRCUIT,
     "Routes a Linux machine's traffic and DNS through Tor and rotates circuits on a timer. A Python 3 "
     "port of toriptables2.", "Python, Tor, iptables"),
    ("ctf-challenges", "CTF challenge design", FRAGMENTS,
     "Reverse engineering and OSINT challenges written for Chakravyuh, including WandaVision, Triskelion "
     "Breach and easyyyyyPWD.", "Reverse engineering, OSINT"),
]


def cards():
    for slug, title, art, text, tech in CARDS:
        c = Canvas(400, 220, title, f"{text} Built with: {tech}.")
        c.panel()
        c.add(f'<g transform="translate(24 24)">{art}</g>')
        c.text(24, 116, title, 19, "title")
        c.paragraph(24, 141, text, 13.5, 354, 19)
        c.text(24, 203, tech, 12.5, fill="#B79CFF")
        c.save(f"project-cards/{slug}.svg")


if __name__ == "__main__":
    banner("banner.svg", 1280, 460, (872, 226), 104, wide_text)
    banner("banner-mobile.svg", 720, 600, (350, 162), 58, narrow_text)
    dividers()
    arsenal("arsenal.svg", 840, 156, False)
    arsenal("arsenal-mobile.svg", 400, 28, True)
    cards()
