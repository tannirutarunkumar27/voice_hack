"""
Generate the MaalCheck pitch deck as a PDF (submission deliverable).

Covers the brief's required sections — problem, users, what it depends on,
launch plan — plus how-it-works, honest positioning and the ask.

Run:  python deck/build_deck.py
Out:  deck/MaalCheck_pitch.pdf
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent / "MaalCheck_pitch.pdf"
ROOT = Path(__file__).resolve().parent.parent


def facts() -> dict:
    """Numbers printed on the deck come from running the project, never from memory."""
    import importlib.util, json, os, re, subprocess, sys, tempfile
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
    return {"tests": int(m.group(1)), "lines": out["lines"], "silent": out["silent_errors"],
            "bound": f"{out['silent_error_rate_upper_95'] * 100:.1f}%"}


FACTS = facts()

W, H = 960, 540  # 16:9 points
BG = HexColor("#0f1115")
CARD = HexColor("#171a21")
FG = HexColor("#e8ebf0")
MUTED = HexColor("#9aa3b2")
ACCENT = HexColor("#3b82f6")
OK = HexColor("#22c55e")
WARN = HexColor("#f59e0b")
BAD = HexColor("#ef4444")

MX = 64  # left margin


def _bg(c: canvas.Canvas) -> None:
    c.setFillColor(BG)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(ACCENT)
    c.rect(0, 0, 10, H, fill=1, stroke=0)  # accent spine


def _footer(c: canvas.Canvas, n: int) -> None:
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9)
    c.drawString(MX, 24, "MaalCheck · India Runs on Voice · Livelihoods & small business")
    c.drawRightString(W - 40, 24, str(n))


def _title_slide(c: canvas.Canvas) -> None:
    _bg(c)
    c.setFillColor(FG)
    c.setFont("Helvetica-Bold", 56)
    c.drawString(MX, H - 190, "MaalCheck")
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(MX, H - 230, "Bolkar maal check karein — speak what arrived")
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 16)
    lines = [
        "A keyless voice check for goods arriving at a kirana store, a small",
        "distributor or a builder's dock. The shopkeeper says what arrived; the app",
        "questions only what's doubtful, and leaves a record both sides can check.",
        "Theme: Livelihoods and small business.",
    ]
    y = H - 280
    for ln in lines:
        c.drawString(MX, y, ln)
        y -= 24
    c.setFillColor(OK)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(MX, 70, f"No API keys · browser speech · FastAPI + SQLite · {FACTS['tests']} tests passing")
    _footer(c, 1)


def _slide(c: canvas.Canvas, n: int, kicker: str, title: str,
           bullets: list[tuple[str, str]], note: str = "") -> None:
    """bullets: list of (color_name, text). color_name in fg/ok/warn/bad/muted."""
    _bg(c)
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(MX, H - 70, kicker.upper())
    c.setFillColor(FG)
    c.setFont("Helvetica-Bold", 30)
    c.drawString(MX, H - 108, title)
    c.setStrokeColor(CARD)
    c.setLineWidth(2)
    c.line(MX, H - 124, W - 48, H - 124)

    cmap = {"fg": FG, "ok": OK, "warn": WARN, "bad": BAD, "muted": MUTED, "accent": ACCENT}
    y = H - 168
    for color, text in bullets:
        c.setFillColor(cmap.get(color, FG))
        c.setFont("Helvetica-Bold", 15)
        c.drawString(MX, y, "›")
        c.setFillColor(FG if color == "fg" else cmap.get(color, FG))
        c.setFont("Helvetica", 15)
        # simple wrap
        for sub in _wrap(text, 92):
            c.drawString(MX + 22, y, sub)
            y -= 22
        y -= 8

    if note:
        c.setFillColor(MUTED)
        c.setFont("Helvetica-Oblique", 12)
        for sub in _wrap(note, 110):
            c.drawString(MX, 56, sub)
    _footer(c, n)


def _wrap(text: str, width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build() -> None:
    c = canvas.Canvas(str(OUT), pagesize=(W, H))

    _title_slide(c)
    c.showPage()

    _slide(c, 2, "The problem", "Counted by hand, typed in later",
        [
            ("fg", "A distributor's delivery arrives at a kirana store, a small factory or a builder's gate. Cartons and bags are counted by hand while unloading."),
            ("fg", "The count is written on the bill or typed into a register or Tally later, from memory or a scrap of paper."),
            ("bad", "Shortages and damage get missed — or noticed too late to raise a valid objection."),
            ("muted", "To confirm in the pilot: how storekeepers actually receive goods today."),
        ],
        note="Honest note: this is a real, narrow pain — not a novel or unsolved one. The edge is how we handle it, below.")
    c.showPage()

    _slide(c, 3, "Users & who pays", "One busy user, a clear buyer",
        [
            ("fg", "User: the shopkeeper or storekeeper receiving stock: busy hands, phone in pocket, speaks Hindi or Hinglish. About 9 in 10 Indians do not speak English (Census 2011: 10.6% do, as cited on the hackathon page)."),
            ("fg", "Payer: the kirana owner, or a small distributor, manufacturer or builder who needs the record and the claim."),
            ("accent", "Voice fits because the task is done while unloading — typing a form there is the friction."),
        ],
        note="Fits the brief: something people do today by typing/tapping/filling forms, made to work by voice.")
    c.showPage()

    _slide(c, 4, "How it works", "Question only the doubtful or costly",
        [
            ("fg", "Speak a line: 'tel das carton, do phate hue.' (or 'cement pachaas bori, do phati hui.')"),
            ("fg", "The app matches it to the delivery challan's open lines and decides:"),
            ("ok", "Clean, cheap, matching line -> saved silently, no interruption."),
            ("warn", "Doubtful or costly -> one question: which item? among or extra? short? costly line?"),
            ("fg", "Finish -> receipt note, problem list, unsent objection draft, payment due date, and a tamper-evident record."),
        ],
        note="Count is blind: the challan quantity stays hidden until counted. Quantities are kept separate, so a part shipment is never a false shortage. Logic is deterministic code, no LLM.")
    c.showPage()

    _slide(c, 5, "Why it stands up", "Discipline, measured — not novelty",
        [
            ("muted", "Voice receiving already exists: Honeywell/Lucas in warehouses, ArgusAI in a hackathon. We say so."),
            ("ok", "Our edge: count blind, compare to the challan, ask only when unsure or expensive, and never let a draft push the payment date later."),
            ("ok", f"Measured on {FACTS['lines']} typed, synthetic lines: {FACTS['silent']} wrong values saved without a question (95% upper bound {FACTS['bound']}). Real speech is not measured yet."),
            ("fg", "The MSMED due date shows only for eligible MSME suppliers, and a one-tap objection never buys the buyer time."),
        ],
        note="Savings are presented as break-even + measured time vs typing, not an unproven rupee headline.")
    c.showPage()

    _slide(c, 6, "What it depends on", "Keyless by design",
        [
            ("fg", "Browser Web Speech API for speech-to-text. On Chrome for Android it needs the internet; typed entry and an offline queue cover the gaps."),
            ("fg", "FastAPI + SQLite in one Docker image. Our own parser, matcher and ask-engine. No paid API keys."),
            ("warn", "Known limits: browser STT varies by device; confidence is unreliable; phrase biasing unsupported on Android Chrome."),
            ("warn", "Distributors to kirana stores are usually traders, so the MSMED payment panel says 'not determined'. The objection draft is commercial, not statutory; a prototype can't verify Udyam."),
        ],
        note="Meets the brief's rule: public code that starts without any secret keys.")
    c.showPage()

    _slide(c, 7, "Launch plan", "Prove it on one real dock",
        [
            ("fg", "Pilot: 2-3 kirana stores or storekeepers, and one distributor. Time voice vs typing on the same receipts; record real utterances."),
            ("fg", "Report three numbers: wrong values saved without a question, questions per receipt, seconds to a verified save."),
            ("accent", "Break-even framing: target higher-volume docks where saved minutes clear the software cost."),
            ("fg", "Then: export to Tally/accounting (file first), supplier catalogue import, offline recogniser as a stretch."),
        ],
        note="Reversible until two facts are in: a storekeeper's real routine, and the pilot's timing result.")
    c.showPage()

    _slide(c, 8, "The ask", "Speak what arrived",
        [
            ("ok", "A storekeeper without a warehouse system speaks what arrived; the app questions only what's doubtful and leaves a record both sides can check."),
            ("fg", f"Built during the hackathon with an AI coding assistant (Claude Code), directed by its owner. Keyless. {FACTS['tests']} tests."),
            ("accent", "github.com/tannirutarunkumar27/voice_hack"),
        ],
        note="Thank you.")
    c.showPage()

    c.save()
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
