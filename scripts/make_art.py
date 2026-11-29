"""
Generate the background art in web/img/ (SVG, no downloads, no fonts needed).

    python scripts/make_art.py

The look is Indian goods-transport truck art: marigold, vermilion and peacock,
on an isometric dock. Two kinds of file:

  * mask silhouettes (skyline.svg, containers.svg): single colour. CSS paints
    them with theme tokens through `mask-image`, so one file serves the sunrise
    and night themes.
  * full-colour art (crates.svg, crate-*.svg, truck.svg, grain.svg).

Every file stays small (a few KB) because the target is a low-end phone.
"""

from __future__ import annotations

import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# marigold, vermilion, peacock, parrot: (top face, left face, right face, slat line)
PALETTE = {
    "marigold": ("#FFC83D", "#F29E0B", "#C47A00", "#8A5400"),
    "vermilion": ("#F26B4F", "#D6361F", "#A82612", "#6E1608"),
    "peacock": ("#3FB0C4", "#1F8FA3", "#13687A", "#0A4150"),
    "parrot": ("#7DD17F", "#3FA55B", "#2A7A42", "#164A26"),
}


def svg(w: int, h: int, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">{body}</svg>\n')


def write(name: str, text: str) -> None:
    (OUT / name).write_text(text, encoding="utf-8")
    print(f"{name:22} {len(text):6} bytes")


# ---- an isometric crate on a 64 x 72 grid ---------------------------------------
def crate(x: float, y: float, s: float, colour: str) -> str:
    """Three faces with slats. (x, y) is the top-left of the 64x72 box."""
    top, left, right, line = PALETTE[colour]

    def p(points):
        return " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in points)

    parts = [
        f'<polygon points="{p([(32,0),(64,16),(32,32),(0,16)])}" fill="{top}"/>',
        f'<polygon points="{p([(0,16),(32,32),(32,72),(0,56)])}" fill="{left}"/>',
        f'<polygon points="{p([(32,32),(64,16),(64,56),(32,72)])}" fill="{right}"/>',
    ]
    # slats: two on each side face, one cross on top
    for t in (0.33, 0.66):
        parts.append(f'<polyline points="{p([(0,16+40*t),(32,32+40*t)])}" fill="none" stroke="{line}" stroke-width="{1.4*s:.2f}" opacity=".55"/>')
        parts.append(f'<polyline points="{p([(32,32+40*t),(64,16+40*t)])}" fill="none" stroke="{line}" stroke-width="{1.4*s:.2f}" opacity=".55"/>')
    parts.append(f'<polyline points="{p([(16,8),(48,24)])}" fill="none" stroke="{line}" stroke-width="{1.4*s:.2f}" opacity=".4"/>')
    parts.append(f'<polyline points="{p([(0,16),(32,32),(64,16)])}" fill="none" stroke="#fff" stroke-width="{1.2*s:.2f}" opacity=".35"/>')
    return "".join(parts)


for name in PALETTE:
    if name != "parrot":
        write(f"crate-{name}.svg", svg(64, 72, crate(0, 0, 1, name)))


# ---- near layer: a cluster of crates along the bottom edge ----------------------------
random.seed(7)
body = []
W, H = 900, 210
cluster = [  # (x, ground-y of the crate top-left, scale, colour), drawn back to front
    (60, 96, 1.2, "peacock"), (126, 120, 1.2, "marigold"), (60, 56, 1.2, "vermilion"),
    (330, 120, 1.5, "vermilion"), (330, 62, 1.5, "peacock"), (428, 134, 1.2, "parrot"),
    (600, 112, 1.3, "marigold"), (670, 130, 1.3, "peacock"), (600, 60, 1.3, "parrot"),
    (790, 138, 1.1, "vermilion"),
]
for x, y, s, c in cluster:
    body.append(crate(x, y, s, c))
body.append(f'<rect x="0" y="{H-14}" width="{W}" height="14" fill="#1f2a30" opacity=".35"/>')
write("crates.svg", svg(W, H, "".join(body)))


# ---- far layer: skyline silhouette (a mask: only the shape matters) ---------------------
sk = []
sk.append('<rect x="0" y="190" width="1200" height="30"/>')
sk.append('<polygon points="20,190 20,150 60,125 60,150 100,125 100,150 140,125 140,150 180,125 180,150 220,125 220,150 260,150 260,190"/>')
sk.append('<rect x="320" y="40" width="12" height="150"/><rect x="266" y="40" width="210" height="8"/>'
          '<rect x="266" y="48" width="4" height="26"/><rect x="440" y="48" width="2" height="74"/>'
          '<polygon points="326,48 270,48 326,92"/><polygon points="326,48 470,48 326,100" opacity=".9"/>')
sk.append('<rect x="560" y="112" width="64" height="30" rx="5"/><polygon points="556,112 592,92 628,112"/>'
          '<rect x="568" y="142" width="4" height="48"/><rect x="612" y="142" width="4" height="48"/><rect x="588" y="142" width="4" height="48"/>')
sk.append('<path d="M680 190 V140 Q680 124 700 124 H920 Q940 124 940 140 V190 Z"/>')
sk.append('<rect x="982" y="62" width="10" height="128"/><rect x="930" y="62" width="176" height="7"/>'
          '<rect x="1076" y="69" width="2" height="60"/><polygon points="987,69 934,69 987,104"/>')
sk.append('<rect x="1140" y="92" width="22" height="98"/><rect x="1136" y="86" width="30" height="8"/>')
write("skyline.svg", svg(1200, 220, '<g fill="#000">' + "".join(sk) + "</g>"))


# ---- mid layer: stacked shipping containers (mask) --------------------------------------
stacks = [(30, 3), (190, 2), (350, 4), (510, 1), (670, 3), (830, 2), (990, 4)]
ct = ['<defs><pattern id="r" width="10" height="10" patternUnits="userSpaceOnUse">'
      '<rect width="10" height="10" fill="#000"/><rect width="2.5" height="10" fill="#000" fill-opacity=".72"/></pattern></defs>']
for x, n in stacks:
    for i in range(n):
        y = 200 - 44 * (i + 1) - 2 * i
        ct.append(f'<rect x="{x}" y="{y}" width="148" height="42" fill="url(#r)"/>')
ct.append('<rect x="0" y="198" width="1200" height="2" fill="#000"/>')
write("containers.svg", svg(1200, 200, "".join(ct)))


# ---- the hero truck, painted the way Indian trucks are ---------------------------------------
t = []
t.append('<ellipse cx="180" cy="176" rx="170" ry="9" fill="#000" opacity=".22"/>')
# cargo box
t.append('<rect x="18" y="22" width="222" height="112" rx="5" fill="#F6A700" stroke="#C4381F" stroke-width="6"/>')
t.append('<rect x="18" y="22" width="222" height="16" fill="#1F8FA3"/>')
for i, x in enumerate(range(34, 226, 46)):          # painted arches
    t.append(f'<path d="M{x} 100 V76 Q{x+16} 54 {x+32} 76 V100 Z" fill="#1F8FA3" stroke="#0A4150" stroke-width="2"/>')
    t.append(f'<path d="M{x+7} 100 V80 Q{x+16} 66 {x+25} 80 V100 Z" fill="#FFC83D"/>')
t.append('<text x="129" y="62" text-anchor="middle" font-family="Impact, Arial Black, sans-serif" '
         'font-weight="900" font-size="24" letter-spacing="2" fill="#C4381F" stroke="#7a1d0e" stroke-width=".6">MAAL CHECK</text>')
t.append('<text x="129" y="124" text-anchor="middle" font-family="Arial, sans-serif" font-weight="800" '
         'font-size="11" letter-spacing="2" fill="#0A4150">HORN OK PLEASE</text>')
# tassels along the bottom edge
for i, x in enumerate(range(22, 238, 12)):
    c = "#C4381F" if i % 2 else "#1F8FA3"
    t.append(f'<polygon points="{x},134 {x+10},134 {x+5},146" fill="{c}"/>')
# cab
t.append('<path d="M244 56 H300 L336 94 V134 H244 Z" fill="#C4381F" stroke="#7a1d0e" stroke-width="3"/>')
t.append('<path d="M254 64 H296 L322 92 H254 Z" fill="#CFEAF0" stroke="#0A4150" stroke-width="2"/>')
t.append('<rect x="244" y="56" width="56" height="8" fill="#F6A700"/>')
t.append('<circle cx="334" cy="116" r="5" fill="#FFE27A" stroke="#7a1d0e" stroke-width="1.5"/>')
# chassis and wheels
t.append('<rect x="18" y="134" width="318" height="12" fill="#2b2b2b"/>')
for cx in (78, 138, 284):
    t.append(f'<circle cx="{cx}" cy="152" r="23" fill="#1d1d1d"/><circle cx="{cx}" cy="152" r="10" fill="#F6A700"/>'
             f'<circle cx="{cx}" cy="152" r="4" fill="#7a1d0e"/>')
write("truck.svg", svg(360, 180, "".join(t)))


# ---- paper grain for slips ------------------------------------------------------------------------
write("grain.svg", svg(120, 120,
      '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
      '<feColorMatrix type="saturate" values="0"/></filter><rect width="120" height="120" filter="url(#n)" opacity=".5"/>'))
