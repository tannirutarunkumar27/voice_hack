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


# extra crate colours for the shop-type scenes (kept apart so no crate-*.svg is written for them)
EXTRA = {
    "chili": ("#E8503A", "#C62828", "#8E1B1B", "#5A0F0F"),
    "turmeric": ("#FFD24A", "#F2B705", "#B88400", "#6E4F00"),
    "leaf": ("#6CCB7C", "#2E9E55", "#1D6F3C", "#0F4222"),
    "indigo": ("#6F86E8", "#3F57C4", "#2A3C8E", "#16215A"),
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
    top, left, right, line = PALETTE.get(colour) or EXTRA[colour]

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



# =====================================================================================
# Shop-type scenes. The same three layers as the dock (far mask, mid mask, near colour),
# painted for the shop: a kirana (awnings, shelves, sacks and tins) and a hardware and
# plumbing shop (pegboard tools, pipe ends, pipes and fittings).
# =====================================================================================
def f(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ---- kirana: far layer, a row of shopfronts with scalloped awnings (mask) -------------------
k = ['<rect x="0" y="200" width="730" height="20"/>']
for x in (10, 250, 490):
    k.append(f'<rect x="{x}" y="112" width="220" height="90" fill-opacity=".78"/>')
    k.append(f'<rect x="{x+24}" y="74" width="172" height="30" rx="3"/>')
    k.append(f'<rect x="{x+36}" y="84" width="148" height="10" rx="2" fill-opacity=".3"/>')
    arcs = "".join(" a14.5 14.5 0 0 1 -29 0" for _ in range(8))
    k.append(f'<path d="M{x-8} 108 H{x+228} V122{arcs} Z"/>')
    for i in range(6):                                    # strings of packets hanging in the doorway
        px = x + 110 + i * 17
        k.append(f'<rect x="{px}" y="124" width="1.5" height="12"/><rect x="{px-5}" y="136" width="11" height="15" rx="1.5"/>')
    k.append(f'<rect x="{x+20}" y="150" width="72" height="52" fill-opacity=".3"/>')
    k.append(f'<rect x="{x+20}" y="150" width="72" height="3"/><rect x="{x+54}" y="150" width="3" height="52" fill-opacity=".6"/>')
write("kirana-far.svg", svg(730, 220, '<g fill="#000">' + "".join(k) + "</g>"))

# ---- kirana: mid layer, shelves of jars, packets and sacks (mask) -----------------------------
m = []
for ux in range(0, 600, 300):
    m.append(f'<rect x="{ux+2}" y="14" width="6" height="186" fill-opacity=".55"/><rect x="{ux+292}" y="14" width="6" height="186" fill-opacity=".55"/>')
    for sy in (72, 128, 190):
        m.append(f'<rect x="{ux+2}" y="{sy}" width="296" height="6" fill-opacity=".7"/>')
    for i in range(5):                                    # top shelf: jars with lids
        jx = ux + 18 + i * 54
        m.append(f'<rect x="{jx}" y="36" width="36" height="36" rx="7"/><rect x="{jx-2}" y="31" width="40" height="7" rx="2"/>')
    for i in range(7):                                    # middle shelf: upright packets
        pxx = ux + 16 + i * 39
        hh = 38 + (i * 7) % 15
        m.append(f'<rect x="{pxx}" y="{128-hh}" width="30" height="{hh}" rx="2" fill-opacity=".92"/><rect x="{pxx+4}" y="{128-hh+8}" width="22" height="8" fill-opacity=".35"/>')
    for i in range(3):                                    # bottom: sacks
        sx = ux + 20 + i * 90
        m.append(f'<path d="M{sx} 190 L{sx+6} 150 Q{sx+34} 140 {sx+62} 150 L{sx+68} 190 Z"/><rect x="{sx+24}" y="144" width="20" height="8" rx="3" fill-opacity=".4"/>')
write("kirana-mid.svg", svg(600, 200, '<g fill="#000">' + "".join(m) + "</g>"))

# ---- kirana: near layer, sacks, tins and cartons in full colour --------------------------------
defs = ('<defs>'
        '<linearGradient id="j" x1="0" x2="1"><stop offset="0" stop-color="#E4C08A"/><stop offset=".55" stop-color="#C99A5B"/><stop offset="1" stop-color="#9A6F36"/></linearGradient>'
        '<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#FFE98A"/><stop offset=".5" stop-color="#F2B705"/><stop offset="1" stop-color="#B88400"/></linearGradient>'
        '</defs>')


def sack(x, y, w, h, label):
    return (f'<path d="M{f(x)} {f(y+h*.14)} Q{f(x+w*.5)} {f(y-h*.08)} {f(x+w)} {f(y+h*.14)} L{f(x+w*.96)} {f(y+h)} '
            f'Q{f(x+w*.5)} {f(y+h*1.04)} {f(x+w*.04)} {f(y+h)} Z" fill="url(#j)" stroke="#6E4A1C" stroke-width="2"/>'
            f'<path d="M{f(x+w*.26)} {f(y+h*.09)} q{f(w*.24)} {f(-h*.12)} {f(w*.48)} 0" fill="none" stroke="#6E4A1C" stroke-width="3" stroke-linecap="round"/>'
            f'<rect x="{f(x+w*.2)}" y="{f(y+h*.38)}" width="{f(w*.6)}" height="{f(h*.34)}" rx="3" fill="{label}"/>'
            f'<rect x="{f(x+w*.28)}" y="{f(y+h*.47)}" width="{f(w*.44)}" height="{f(h*.05)}" fill="#fff" opacity=".85"/>'
            f'<rect x="{f(x+w*.28)}" y="{f(y+h*.57)}" width="{f(w*.3)}" height="{f(h*.05)}" fill="#fff" opacity=".6"/>')


def tin(x, y, w, h):
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="4" fill="url(#t)" stroke="#7A5500" stroke-width="2"/>'
            f'<ellipse cx="{f(x+w/2)}" cy="{f(y)}" rx="{f(w/2)}" ry="{f(w*.16)}" fill="#FFE27A" stroke="#7A5500" stroke-width="2"/>'
            f'<rect x="{f(x)}" y="{f(y+h*.34)}" width="{f(w)}" height="{f(h*.3)}" fill="#C62828"/>'
            f'<rect x="{f(x+w*.2)}" y="{f(y+h*.44)}" width="{f(w*.6)}" height="{f(h*.06)}" fill="#fff" opacity=".85"/>')


kn = [defs]
for x, y, w, h, c in ((20, 96, 112, 108, "#C62828"), (118, 112, 96, 92, "#1F8F4D"), (590, 100, 108, 104, "#2A3C8E"), (690, 118, 92, 86, "#C62828")):
    kn.append(sack(x, y, w, h, c))
kn.append(tin(250, 96, 52, 104)); kn.append(tin(306, 120, 46, 82))
for x, y, s_, c in ((392, 136, 1.15, "chili"), (392, 66, 1.15, "turmeric"), (470, 140, 1.0, "indigo"), (820, 132, 1.2, "leaf"), (820, 60, 1.2, "chili")):
    kn.append(crate(x, y, s_, c))
kn.append('<rect x="0" y="196" width="900" height="14" fill="#2b1a0c" opacity=".35"/>')
write("kirana-near.svg", svg(900, 210, "".join(kn)))


# ---- hardware: far layer, a pegboard wall with tools (mask) ----------------------------------------
hw = ['<defs><pattern id="d" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="1.9"/></pattern></defs>',
      '<rect x="0" y="26" width="1200" height="176" fill-opacity=".24"/><rect x="0" y="26" width="1200" height="176" fill="url(#d)" fill-opacity=".55"/>',
      '<rect x="0" y="200" width="1200" height="20"/>']
WRENCH = 'M-16 -6 a16 16 0 1 1 32 0 a16 16 0 1 1 -32 0 Z M-6 -22 h12 v14 h-12 Z'
for x, kind in ((70, "wrench"), (190, "hammer"), (300, "pliers"), (420, "wrench"), (545, "saw"), (690, "hammer"), (800, "pliers"), (910, "wrench"), (1030, "saw"), (1135, "hammer")):
    if kind == "wrench":
        hw.append(f'<g transform="translate({x} 56)"><path d="{WRENCH}" fill-rule="evenodd"/><rect x="-5" y="8" width="10" height="112" rx="5"/></g>')
    elif kind == "hammer":
        hw.append(f'<g transform="translate({x} 50)"><rect x="-24" y="0" width="48" height="18" rx="3"/><rect x="-4.5" y="16" width="9" height="104" rx="3"/></g>')
    elif kind == "pliers":
        hw.append(f'<g transform="translate({x} 52)"><polygon points="-14,0 -4,0 4,70 -2,70"/><polygon points="14,0 4,0 -4,70 2,70"/>'
                  f'<rect x="-14" y="68" width="8" height="52" rx="3" transform="rotate(8 -10 68)"/><rect x="6" y="68" width="8" height="52" rx="3" transform="rotate(-8 10 68)"/></g>')
    else:
        teeth = " l-5 8 l-5 -8" * 8
        hw.append(f'<g transform="translate({x} 46)"><path d="M-40 0 H40 V22{teeth} Z"/>'
                  f'<rect x="-6" y="-4" width="12" height="78" rx="4"/></g>')
write("hardware-far.svg", svg(1200, 220, '<g fill="#000">' + "".join(hw) + "</g>"))

# ---- hardware: mid layer, pipe ends in stacks (mask) -----------------------------------------------------
pm = ['<rect x="0" y="196" width="800" height="4"/>']
for x0, r, rows in ((40, 17, 5), (310, 21, 4), (580, 15, 6)):
    for row in range(rows):
        n = rows - row
        for i in range(n):
            cx = x0 + i * 2 * r + row * r
            cy = 188 - r - row * (r * 1.74)
            pm.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r-2}" fill="none" stroke="#000" stroke-width="5"/>'
                      f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r*.4)}" fill-opacity=".35"/>')
write("hardware-mid.svg", svg(800, 200, '<g fill="#000">' + "".join(pm) + "</g>"))

# ---- hardware: near layer, pipes and fittings in 3D (full colour) ------------------------------------------
gr = []
for name, a, b, c in (("w", "#FFFFFF", "#DDE3EA", "#9AA6B4"), ("b", "#7FB5EA", "#3B82C4", "#1C4F85"),
                      ("g", "#C8D0D9", "#8B96A3", "#58636F"), ("o", "#FFB77A", "#F0883A", "#B65A14"),
                      ("c", "#F6C08A", "#D98A45", "#8F5420"), ("y", "#FFE99A", "#E8C34A", "#A98414")):
    gr.append(f'<linearGradient id="{name}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>')
hn = ['<defs>' + "".join(gr) + '</defs>']


def pipe(x, y, w, h, g, band=None):
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{f(h*.18)}" fill="url(#{g})" stroke="#1d2a38" stroke-opacity=".35" stroke-width="1.5"/>'
           f'<rect x="{x+6}" y="{f(y+h*.14)}" width="{w-12}" height="{f(h*.1)}" rx="2" fill="#fff" opacity=".5"/>'
           f'<ellipse cx="{x+w}" cy="{f(y+h/2)}" rx="{f(h*.2)}" ry="{f(h/2)}" fill="url(#{g})" stroke="#1d2a38" stroke-opacity=".35" stroke-width="1.5"/>'
           f'<ellipse cx="{x+w+1}" cy="{f(y+h/2)}" rx="{f(h*.09)}" ry="{f(h*.3)}" fill="#0f1a24" opacity=".8"/>')
    if band:
        out += f'<rect x="{x+int(w*.16)}" y="{y}" width="12" height="{h}" fill="{band}" opacity=".9"/>'
    return out


stack = [(30, 160, 260, 30, "w", "#2A6FB8"), (30, 128, 260, 30, "b", None), (50, 96, 240, 30, "g", None),
         (330, 168, 220, 26, "o", None), (330, 140, 220, 26, "w", "#C62828")]
for sx, sy, sw, sh, g, band in stack:
    hn.append(pipe(sx, sy, sw, sh, g, band))
# fittings: a copper elbow, a tee and a brass valve with a red wheel
hn.append('<path d="M600 190 V120 Q600 96 624 96 H690 V130 H640 V190 Z" fill="url(#c)" stroke="#6E3E14" stroke-width="2"/>'
          '<rect x="590" y="186" width="60" height="10" rx="2" fill="url(#c)" stroke="#6E3E14" stroke-width="2"/>'
          '<rect x="688" y="90" width="12" height="46" rx="2" fill="url(#c)" stroke="#6E3E14" stroke-width="2"/>')
hn.append('<rect x="730" y="132" width="120" height="34" rx="6" fill="url(#c)" stroke="#6E3E14" stroke-width="2"/>'
          '<rect x="768" y="164" width="44" height="30" rx="4" fill="url(#c)" stroke="#6E3E14" stroke-width="2"/>')
hn.append('<rect x="752" y="96" width="62" height="40" rx="6" fill="url(#y)" stroke="#7a5f08" stroke-width="2"/>'
          '<rect x="776" y="74" width="14" height="26" fill="#7a5f08"/>'
          '<ellipse cx="783" cy="72" rx="34" ry="9" fill="#D8442B" stroke="#7E2113" stroke-width="2"/>'
          '<ellipse cx="783" cy="69" rx="26" ry="5" fill="#F27A63" opacity=".7"/>')
hn.append('<rect x="0" y="196" width="900" height="14" fill="#0f1a24" opacity=".35"/>')
write("hardware-near.svg", svg(900, 210, "".join(hn)))
