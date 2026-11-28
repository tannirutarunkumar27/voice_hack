"""
Measurement harness — replay labelled utterances through the real pipeline
(parse -> match -> decide) and report the metrics that make the pitch honest:

  * silent errors: lines SAVED without a question whose parsed item/count does
    NOT match the ground truth. This is the metric that matters most — a wrong
    value accepted with no question is the worst failure.
  * questions per line: how often we interrupt the storekeeper.
  * missed questions: lines that SHOULD have been asked but were saved.

Run:  python scripts/measure.py
Note: numbers here reflect TYPED transcripts, not ASR. Record real audio and
feed the ASR output through this same harness before quoting a figure.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import db
from app.decide import decide
from app.match import ChallanLine, match_utterance
from app.parse.utterance import parse_utterance

SEED = Path(__file__).resolve().parent.parent / "seed" / "utterances.json"


def challan_lines(challan_id: int) -> list[ChallanLine]:
    data = db.get_challan(challan_id)
    return [
        ChallanLine(line_id=l["id"], item=l["item"], ordered_qty=l["ordered_qty"],
                    challan_qty=l["challan_qty"], unit=l["unit"],
                    unit_price=l["unit_price"], received=False)
        for l in data["lines"]
    ]


def main() -> None:
    db.init_db()
    spec = json.loads(SEED.read_text())
    lines = challan_lines(spec["challan_id"])

    total = 0
    asked = 0
    silent_errors = 0
    missed_questions = 0
    rows = []

    for u in spec["utterances"]:
        total += 1
        parsed = parse_utterance(u["transcript"])
        mr = match_utterance(parsed, lines)
        d = decide(parsed, mr)

        if d.needs_question:
            asked += 1
            verdict = "asked"
        else:
            # saved silently — check it against ground truth
            got_item = d.saved.item
            got_count = d.saved.counted_qty
            wrong = (u["expect_item"] is not None and got_item != u["expect_item"]) \
                or (u["expect_counted"] is not None and got_count != u["expect_counted"])
            if wrong:
                silent_errors += 1
                verdict = "SILENT ERROR"
            elif u["should_ask"]:
                missed_questions += 1
                verdict = "missed question"
            else:
                verdict = "saved ok"
        rows.append((u["transcript"], verdict))

    print("\n== MaalCheck measurement (typed transcripts) ==\n")
    for t, v in rows:
        mark = {"asked": "?", "saved ok": "+", "SILENT ERROR": "X",
                "missed question": "!"}.get(v, " ")
        print(f"  [{mark}] {v:16} | {t}")

    print("\n-- summary --")
    print(f"  lines                : {total}")
    print(f"  questions raised     : {asked}  ({asked/total:.0%} of lines)")
    print(f"  silent errors        : {silent_errors}   <-- target 0")
    print(f"  missed questions     : {missed_questions}")
    print("\n  NB: typed input, not ASR. Feed real speech-to-text through this "
          "harness before quoting a number.\n")


if __name__ == "__main__":
    main()
