"""
Measurement harness: replay labelled utterances through the real pipeline
(parse -> match -> decide) and report the numbers the pitch depends on.

  silent errors  lines SAVED without a question whose item, count or damage does
                 not match the ground truth. The metric that matters most.
  missed asks    lines a disciplined app should have questioned but saved.
  needless asks  lines that were clean yet interrupted the storekeeper (friction).
  question rate  share of lines that raised a question.

The silent-error rate is reported with a 95% Wilson upper bound, because zero
errors in n trials only bounds the true rate (about 3/n), it does not prove zero.
Speakers can be held out: tune on some, report on the rest.

    python scripts/measure.py                    # all speakers
    python scripts/measure.py --test B,C         # report only held-out speakers
    python scripts/measure.py --file my.json     # your recorded utterances
    curl localhost:8000/api/export/utterances.json > field.json
    python scripts/measure.py --file field.json  # real sessions, hi-IN vs en-IN
    python scripts/measure.py --json             # machine-readable

NB: the bundled file is TYPED and synthetic. Only real recordings (several
speakers, some in noise, with the engine's alternatives) support a claim about
speech.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import db, service                                  # noqa: E402
from app.decide import decide                                 # noqa: E402
from app.match import ChallanLine, match_utterance                         # noqa: E402
from app.parse.utterance import parse_utterance               # noqa: E402

DEFAULT = ROOT / "seed" / "utterances.json"


def wilson_upper(errors: int, n: int, z: float = 1.96) -> float:
    if n == 0:
        return float("nan")
    p = errors / n
    denom = 1 + z * z / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre + half) / denom


def _lines_from_spec(raw: list[dict]) -> list[ChallanLine]:
    return [ChallanLine(line_id=l["line_id"], item=l["item"], ordered_qty=l["ordered_qty"],
                        challan_qty=l["challan_qty"], unit=l["unit"],
                        unit_price=l.get("unit_price") or 0.0, received=False,
                        label=l.get("label") or l["item"]) for l in raw]


def run(spec: dict, test_speakers: set[str] | None) -> dict:
    """Replay a spec. The bundled file names a seeded challan (needs the database,
    which main() points at a throwaway file); a field log carries its own."""
    embedded = {k: _lines_from_spec(v) for k, v in spec.get("challans", {}).items()}
    amap = dict(spec.get("aliases", {}))
    lines = None
    seeded: dict[int, list[ChallanLine]] = {}      # challans read from the seeded database
    if "challan_id" in spec:
        db.init_db(force_seed=True)
        with db.read() as conn:
            lines = service.challan_lines(conn, spec["challan_id"], receipt_id=0)
            amap = {**db.alias_map(conn), **amap}
            for cid in {u["challan_id"] for u in spec["utterances"] if "challan_id" in u}:
                seeded[cid] = service.challan_lines(conn, cid, receipt_id=0)

    rows = []
    for u in spec["utterances"]:
        if test_speakers and u.get("speaker") not in test_speakers:
            continue
        line_set = (seeded.get(u["challan_id"]) if "challan_id" in u
                    else embedded.get(u.get("challan")) if u.get("challan") else lines)
        if line_set is None:
            continue
        alts = u.get("alternatives", [])
        texts = alts if alts and alts[0] == u["transcript"] else [u["transcript"]] + alts
        parsed = parse_utterance(u["transcript"], texts)
        mr = match_utterance(parsed, line_set, amap)
        d = decide(parsed, mr)

        if d.needs_question:
            verdict = "asked"
            if not u["should_ask"]:
                verdict = "needless ask"
        else:
            s = d.saved
            wrong = (
                (u["expect_item"] is not None and s.item != u["expect_item"])
                or (u["expect_counted"] is not None and s.counted_qty != u["expect_counted"])
                or (u["expect_damaged"] is not None and s.damaged_qty != u["expect_damaged"])
            )
            if wrong:
                verdict = "SILENT ERROR"
            elif u["should_ask"]:
                verdict = "missed ask"
            else:
                verdict = "saved ok"
        rows.append({"speaker": u.get("speaker"), "speech_lang": u.get("speech_lang"),
                     "transcript": u["transcript"], "verdict": verdict,
                     "question": d.question.kind if d.needs_question else None})
    return summarise(rows)


def summarise(rows: list[dict]) -> dict:
    n = len(rows)
    count = lambda v: sum(1 for r in rows if r["verdict"] == v)       # noqa: E731
    saved = count("saved ok") + count("SILENT ERROR") + count("missed ask")
    asked = count("asked") + count("needless ask")
    silent = count("SILENT ERROR")
    return {
        "lines": n, "saved_silently": saved, "questions": asked,
        "question_rate": round(asked / n, 3) if n else None,
        "silent_errors": silent, "missed_asks": count("missed ask"),
        "needless_asks": count("needless ask"),
        "silent_error_rate_upper_95": round(wilson_upper(silent, n), 4),
        "speakers": sorted({r["speaker"] for r in rows if r["speaker"]}),
        "rows": rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--file", default=str(DEFAULT))
    ap.add_argument("--test", default="", help="comma-separated speakers to report (held out)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    spec = json.loads(Path(args.file).read_text(encoding="utf-8"))
    held = {s.strip() for s in args.test.split(",") if s.strip()} or None
    if "challan_id" in spec:                   # never touch a real database while measuring
        os.environ["MAALCHECK_DB"] = os.path.join(tempfile.mkdtemp(), "measure.db")
    out = run(spec, held)

    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return

    marks = {"asked": "?", "saved ok": "+", "SILENT ERROR": "X", "missed ask": "!",
             "needless ask": "~"}
    print("\n== MaalCheck measurement ==")
    print("   speakers:", ", ".join(out["speakers"]) or "-",
          "(held out)" if held else "(all)")
    for r in out["rows"]:
        q = f" [{r['question']}]" if r["question"] else ""
        print(f"  [{marks[r['verdict']]}] {r['verdict']:13}| {r['transcript']}{q}")
    print("\n-- summary --")
    print(f"  lines                  : {out['lines']}")
    print(f"  saved without a question: {out['saved_silently']}")
    print(f"  questions raised       : {out['questions']}  ({out['question_rate']:.0%} of lines)")
    print(f"  SILENT ERRORS          : {out['silent_errors']}   <- target 0")
    print(f"    95% upper bound on the silent-error rate: {out['silent_error_rate_upper_95']:.1%}")
    print(f"  missed questions       : {out['missed_asks']}")
    print(f"  needless questions     : {out['needless_asks']}  (friction)")
    langs = sorted({r["speech_lang"] for r in out["rows"] if r.get("speech_lang")})
    for lang in langs:                         # hi-IN against en-IN, from a field log
        sub = summarise([r for r in out["rows"] if r.get("speech_lang") == lang])
        print(f"  [{lang}] lines {sub['lines']}, questions {sub['questions']}, silent errors "
              f"{sub['silent_errors']} (95% upper bound {sub['silent_error_rate_upper_95']:.1%})")
    if "challan_id" in spec:
        print("\n  NB: typed, synthetic transcripts. Not evidence about real speech.\n")
    else:
        print("\n  Field log: truth is what a person finally confirmed. A line saved clean and")
        print("  corrected later counts as a silent error.\n")


if __name__ == "__main__":
    main()
