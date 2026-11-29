"""Print (and save as VOICE_SCRIPT.md) the lines to read, in order, for your own voice."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
n = json.load(open(HERE / "narration.json", encoding="utf-8"))
lines = ["# Read these lines in your own voice", "",
         "Record ONE take. Read the lines in order, with a clear 2-second pause after each. Lines marked **shopkeeper** are the Hindi lines said by the shopkeeper: say them like you are telling the shop's items to the app, clearly, at normal speed. If you slip, stop and start the whole take again; it takes about five minutes.", ""]
for i, c in enumerate(n, 1):
    who = "shopkeeper (Hindi)" if c["voice"] == "shop" else "narration (English)"
    lines.append(f"{i}. **{who}**: {c.get('text_human') or c['text']}")
(HERE / "VOICE_SCRIPT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
