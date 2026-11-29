"""
Generate the MaalCheck pitch deck as a PDF (a submission deliverable).

Six pages in the hackathon's template: graph paper, poster lettering, a big
"PAGE n/6". The four required sections are all here: the problem and its user
(1), evidence (2), cost (3), the solution (4, 5), what it depends on and the
launch plan (6).

Numbers come from running the project (tests, the accuracy harness), never from
memory. Time and money savings are NOT invented: page 5 prints a measured time
per line only if deck/real_numbers.json exists, and otherwise says "not timed yet".

    python deck/build_deck.py
    -> deck/MaalCheck_pitch.pdf

deck/real_numbers.json (optional, after you time voice against typing):
    {"typing_s_per_line": 14, "voice_s_per_line": 6, "lines": 40, "speakers": 3,
     "real_silent_errors": 0, "real_lines": 120}
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "MaalCheck_pitch.pdf"
TOTAL = 6

pdfmetrics.registerFont(TTFont("Inter-Black", str(HERE / "fonts" / "Inter-Black.ttf")))
pdfmetrics.registerFont(TTFont("Inter-Bold", str(HERE / "fonts" / "Inter-Bold.ttf")))


def facts() -> dict:
    """Numbers printed on the deck come from running the project."""
    import importlib.util, os, re, subprocess, sys, tempfile
    run = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
    m = re.search(r"(\d+) passed", run.stdout)
    if run.returncode != 0 or not m:
        raise SystemExit("Tests are not all passing, so the deck will not print a test count:\n" + run.stdout[-600:])
    os.environ["MAALCHECK_DB"] = os.path.join(tempfile.mkdtemp(), "deck.db")
    spec = importlib.util.spec_from_file_location("measure_for_deck", ROOT / "scripts" / "measure.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    data = json.loads((ROOT / "seed" / "utterances.json").read_text(encoding="utf-8"))
    out = mod.run(data, None)
    real = {}
    path = HERE / "real_numbers.json"
    if path.exists():
        real = json.loads(path.read_text(encoding="utf-8"))
    return {"tests": int(m.group(1)), "lines": out["lines"], "silent": out["silent_errors"],
            "bound": f"{out['silent_error_rate_upper_95'] * 100:.1f}%", "clean": out["saved_silently"],
            "asked": out["questions"], "real": real}


FACTS = facts()

W, H = 960, 540                       # 16:9 points
PAPER = HexColor("#ECECEC")
GRID = HexColor("#BDBDBD")
INK = HexColor("#1B1B1B")
SOFT = HexColor("#5A5A5A")
HS = 46                               # horizontal scale of the poster lettering, in percent
RIGHT = W - 56


# ---- drawing helpers ---------------------------------------------------------------
def paper(c: canvas.Canvas) -> None:
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setStrokeColor(GRID)
    c.setLineWidth(0.4)
    c.setStrokeAlpha(0.55)
    step = 18
    for x in range(0, W + 1, step):
        c.line(x, 0, x, H)
    for y in range(0, H + 1, step):
        c.line(0, y, W, y)
    c.setStrokeAlpha(1)
    # soft light in the middle, like the template's vignette
    c.setFillColor(HexColor("#FFFFFF"))
    for r, a in ((330, 0.10), (260, 0.10), (190, 0.10)):
        c.setFillAlpha(a)
        c.ellipse(W / 2 - r * 1.3, H / 2 - r * 0.8, W / 2 + r * 1.3, H / 2 + r * 0.8, fill=1, stroke=0)
    c.setFillAlpha(1)


def poster(c, text: str, x: float, y: float, size: float, align: str = "left", hs: float = HS) -> float:
    """Poster lettering: Inter Black squeezed to hs percent, with a thin stroke so it
    prints heavy like letterpress. Returns the drawn width."""
    width = pdfmetrics.stringWidth(text, "Inter-Black", size) * hs / 100
    x0 = x - width if align == "right" else x
    t = c.beginText(x0, y)
    t.setFont("Inter-Black", size)
    t.setHorizScale(hs)
    t.setTextRenderMode(2)
    c.setFillColor(INK)
    c.setStrokeColor(INK)
    c.setLineWidth(size * 0.006)
    t.textOut(text)
    t.setHorizScale(100)          # these are part of the PDF text state and would leak into body text
    t.setTextRenderMode(0)
    c.drawText(t)
    return width


def fit_size(text: str, max_w: float, size: float, hs: float = HS) -> float:
    w = pdfmetrics.stringWidth(text, "Inter-Black", size) * hs / 100
    return size if w <= max_w else size * max_w / w


CAP = 0.727                           # Inter cap height as a share of the font size


def title(c, lines: list[tuple[str, float]], max_w: float = 600) -> None:
    """Right-aligned title block from the top, like the template. Lines: (text, size)."""
    y_top = H - 46
    for text, size in lines:
        size = fit_size(text, max_w, size)
        baseline = y_top - size * CAP
        poster(c, text, RIGHT, baseline, size, "right")
        y_top = baseline - size * 0.14


def page_number(c, n: int) -> None:
    poster(c, "PAGE", 56, 214, 40)
    poster(c, f"{n}/{TOTAL}", 50, 40, 225)


def bullets(c, items: list[str], top: float, size: float = 17, gap: float = 16, width: float = 600,
            soft: set[int] | None = None) -> float:
    """Right-aligned "- text" lines, each item wrapped, like the template's body text."""
    y = top
    for i, text in enumerate(items):
        c.setFillColor(SOFT if soft and i in soft else INK)
        c.setFont("Inter-Bold", size)
        for line in simpleSplit("- " + text, "Inter-Bold", size, width):
            c.drawRightString(RIGHT, y, line)
            y -= size * 1.32
        y -= gap
    return y


def footnote(c, text: str, y: float = 26) -> None:
    c.setFillColor(SOFT)
    c.setFont("Inter-Bold", 9.5)
    for k, line in enumerate(simpleSplit(text, "Inter-Bold", 9.5, 700)):
        c.drawRightString(RIGHT, y - k * 12, line)


def browser_icon(c, x: float, y: float, w: float = 190, h: float = 140) -> None:
    c.setFillColor(HexColor("#262626"))
    c.roundRect(x, y, w, h, 14, fill=1, stroke=0)
    for i, col in enumerate(("#E5483D", "#F5C62B", "#3BC14A")):
        c.setFillColor(HexColor(col))
        c.circle(x + 18 + i * 17, y + h - 16, 5, fill=1, stroke=0)
    c.setFillColor(HexColor("#D2D2D2"))
    c.roundRect(x + 12, y + 12, w * 0.69, h - 44, 6, fill=1, stroke=0)
    c.roundRect(x + w * 0.77, y + h - 94, w * 0.2, 58, 6, fill=1, stroke=0)


# ---- the six pages -------------------------------------------------------------------
def page1(c):
    title(c, [("PROBLEM", 230)])
    page_number(c, 1)
    bullets(c, [
        "Stock arrives at a kirana store, a hardware shop or a builder's gate. Someone counts it by hand, writes it on the bill, and types it in later.",
        "Shortages and damaged goods get missed, or are found after the supplier has gone and a clean objection is no longer possible.",
        "The user: the shopkeeper or storekeeper at the counter or gate. Busy hands, a phone in the pocket, Hindi or Hinglish before English.",
    ], top=H - 330)


def page2(c):
    title(c, [("EVIDENCE", 205)])
    page_number(c, 2)
    real = FACTS["real"]
    own = (f"Our test: {FACTS['lines']} typed, synthetic lines, {FACTS['silent']} wrong values saved without a question "
           f"(95% upper bound {FACTS['bound']}). No shopkeeper interviewed yet.")
    if real.get("real_lines"):
        own += f" Real speech: {real.get('real_silent_errors', '?')} in {real['real_lines']} lines."
    bullets(c, [
        "About 13 million kirana stores (industry estimates: 12 to 20 million).",
        "About 9 in 10 Indians do not speak English (Census 2011: 10.6% do, per the hackathon page), so typed English forms leave most people out.",
        "The trade reports the same receiving pains: short shipments, substitutions, weak proof of damage.",
        own,
    ], top=H - 304, size=15, gap=10, soft={3})
    footnote(c, "Industry figures are estimates from search summaries, not verified here. Sources and limits: reports/ in the repository.")


def page3(c):
    title(c, [("COST OF", 78), ("THE PROBLEM", 205)], max_w=620)
    page_number(c, 3)
    bullets(c, [
        "Money: a shortage or damaged carton that was not recorded at the door is hard to claim later. Some transport and insurance claim windows are only days.",
        "Time: every count is done twice, at the door and again at the desk.",
        "Trust: a dispute with the supplier has no record both sides can check.",
        "We have not measured the size of the first two, so we do not print a rupee figure. The pilot measures them.",
    ], top=H - 322, size=16, gap=12, soft={3})


def page4(c):
    title(c, [("THE SOLUTION", 230)])
    page_number(c, 4)
    bullets(c, [
        "Say what arrived, in Hindi, Hinglish or English: \"atta bees bori, tel das carton, do phate hue\". Hold to speak a line, or tap once and say the whole delivery in ten seconds.",
        "Matching lines save at once. It asks ONE short question only when something is doubtful: a different count, damaged-among-or-extra, a short challan.",
        "It ends in a receipt note, a problem list, an unsent objection draft and a check code the supplier can verify.",
        "No keys, no accounts. It runs in a browser, accepts typed lines, and the screen follows the shop: kirana, hardware, building.",
    ], top=H - 312, size=14.5, gap=8)


def page5(c):
    browser_icon(c, 56, H - 46 - 150)
    title(c, [("THE SOLUTION", 150)], max_w=600)
    page_number(c, 5)
    real = FACTS["real"]
    typing = f"Typing one line: {real['typing_s_per_line']:.0f} s" if real.get("typing_s_per_line") else "Typing one line: not timed yet"
    voice = f"Speaking one: {real['voice_s_per_line']:.0f} s" if real.get("voice_s_per_line") else "Speaking one: not timed yet"
    if real.get("lines") and real.get("speakers"):
        voice += f" ({real['lines']} lines, {real['speakers']} speakers)"
    # two columns and a divider, as in the template
    c.setStrokeColor(INK)
    c.setLineWidth(1.2)
    c.line(700, 62, 700, 246)
    c.setFillColor(INK)
    c.setFont("Inter-Bold", 28)
    c.drawCentredString(520, 262, "Before")
    c.drawCentredString(808, 262, "After")
    for col_x, col_w, items in (
        (372, 296, ["Count at the door, write it on the bill", "Type it in later, from memory", "Find the shortage after the supplier has left", typing]),
        (718, 186, ["Say it once, at the door", "Asked only what is doubtful", "Note and objection draft in the same minute", voice]),
    ):
        y = 228
        c.setFont("Inter-Bold", 13.5)
        for j, t in enumerate(items):
            c.setFillColor(SOFT if t.endswith("not timed yet") or "not timed yet" in t else INK)
            for line in simpleSplit("- " + t, "Inter-Bold", 13.5, col_w):
                c.drawString(col_x, y, line)
                y -= 17
            y -= 7
    footnote(c, f"We do not quote time or money savings we have not measured. Accuracy: {FACTS['silent']} silent errors in {FACTS['lines']} typed test lines, not real speech.", y=24)


def page6(c):
    title(c, [("WHAT IT DEPENDS ON", 60), ("& LAUNCH PLAN", 150)], max_w=620)
    page_number(c, 6)
    bullets(c, [
        "Depends on: Chrome's speech recognition (it sends audio to Google, so it needs the internet). No AI model runs in the product: parsing and the ask rules are our own code. FastAPI and SQLite in one Docker image, no paid keys.",
        "If speech stops or costs money: the typed box and sample lines keep working, and an offline recogniser is the next step. Not yet tested on real phones. A wholesale distributor is a trader, so no payment-date law applies. Not legal advice.",
        "Launch: 2 or 3 kirana or hardware shops and one distributor. Time voice against typing, record real speech, report wrong-and-unflagged values.",
        "Then: accounting-ready export, supplier catalogue import, an offline recogniser.",
    ], top=H - 300, size=14.5, gap=9)
    footnote(c, f"github.com/tannirutarunkumar27/voice_hack | {FACTS['tests']} automated tests | Built during the hackathon with an AI coding assistant (Claude Code), directed by its owner.", y=26)


def build() -> None:
    c = canvas.Canvas(str(OUT), pagesize=(W, H))
    c.setTitle("MaalCheck: speak what arrived")
    c.setAuthor("MaalCheck")
    c.setSubject("India Runs on Voice: Livelihoods and small business")
    for page in (page1, page2, page3, page4, page5, page6):
        paper(c)
        page(c)
        c.showPage()
    c.save()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
