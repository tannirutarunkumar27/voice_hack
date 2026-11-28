# MaalCheck — बोलकर माल चेक करें

**Speak what arrived. We question only what's doubtful, and leave a record both sides can check.**

A keyless, phone-friendly voice check for a receiving dock. A storekeeper opens
an expected delivery and *speaks* what arrived in Hindi/Hinglish
("cement pachaas bori, do phati hui"). MaalCheck matches the speech to the
delivery challan and purchase order, **questions only the doubtful or costly
line**, and produces a receipt note, a shortage/damage list, an unsent
objection draft, and a working payment due date (shown only for eligible MSME
suppliers).

- **Theme:** Livelihoods and small business.
- **The problem (to confirm with storekeepers):** goods are counted by hand while
  unloading and typed in later, so shortages and damage are missed or reported
  too late to act on.
- **User / payer:** the storekeeper uses it; a small manufacturer, distributor or
  builder pays for the record.

## Honest positioning

This is **not** a rival-free idea. Voice receiving exists in enterprise products
(Honeywell, Lucas) and in at least one hackathon prototype (ArgusAI). Savings are
**unproven estimates** — pitch break-even and *measured* results, not a headline.
What is defensible is the **discipline**: count blind, compare to the challan,
ask only when uncertain or expensive, and **never let a draft push the payment
date later**.

## Run it

No secret keys. Speech recognition runs in the browser (Web Speech API).

```bash
docker build -t maalcheck .
docker run -p 8000:8000 maalcheck
```

Then open `http://localhost:8000` (use Chrome on Android/desktop for voice; a
typed fallback works everywhere).

Local dev without Docker:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## How it works

```
spoken line
   -> parse_utterance   (Hindi/Hinglish numbers, unit, damage, correction)
   -> match_utterance   (to the OPEN lines of this challan; near-twins -> ask)
   -> decide            (save silently, OR raise one question)
   -> receipt + discrepancy list + objection draft + due date
```

The decision logic is server-side and deterministic (no LLM in the path), so it
is inspectable and testable. The browser only captures speech and renders cards.

### The ask-engine (`app/decide.py`)

A line is **saved silently** only when it is clean, cheap and matching. It raises
exactly one question when any of these hold:

| Trigger | Question |
|---|---|
| No / ambiguous item match | which item? (tap choices) |
| Quantity unreadable | enter the count (keypad) |
| Damage present, among-vs-extra unknown | are the damaged units among the count, or extra? |
| Counted ≠ challan quantity | confirm the shortage/excess |
| Challan < ordered | part shipment (not a shortage)? |
| Line value above the high-value bar | confirm this costly line |

### Quantities are kept separate

`ordered` (PO) · `challan` · `counted` · `damaged` · `accepted` are distinct, so a
**part shipment is never mistaken for a shortage**. `accepted = counted − damaged`.

### MSMED due date (`app/legal.py`) — narrow and gated

A due date is shown **only** for a protected MSME: micro/small, not a trader, with
a Udyam number and a registration date on file. Anything missing →
**"not determined"** (a keyless prototype cannot verify Udyam). The working due
date is the **earliest** applicable limit, and an invariant guarantees it can only
ever move *earlier* — drafting an objection never pushes it out. Objection drafts
are built only from recorded discrepancies, require a stated reason, stay unsent,
and never mention "days gained."

## Measurement (the honesty differentiator)

```bash
python scripts/measure.py
```

Replays labelled utterances (`seed/utterances.json`) through the real pipeline and
reports **silent errors** (wrong value saved without a question — target 0),
**questions per line**, and **missed questions**. The seed figures are on *typed*
transcripts; record real audio and feed the ASR output through the same harness
before quoting a number in the deck.

## Tests

```bash
pytest
```

Covers number parsing, utterance splitting, item matching, the ask-engine, the
MSMED due-date invariant (date only moves earlier; part-shipment ≠ shortage), the
objection discipline, and an end-to-end API flow.

## Demo script

1. Open delivery **CH-2026-0481** (Shakti Cement & Steel — small manufacturer).
2. Say **"cement 98 bag, do phate hue"** → MaalCheck asks the useful question:
   are the 2 damaged bags *among* the 98 or *extra*?
3. Say **"steel 40 piece"** → clean line, saves with no interruption.
4. Finish → receipt note, discrepancy list, unsent objection draft, working due date.
5. Open delivery **CH-2026-0512** (Metro Wholesale Traders) → MSMED dates are
   **withheld** with the reason (wholesale traders are excluded).

## What this depends on (for the pitch deck)

Browser Web Speech API (vendor STT, network), a modern browser, and seeded
order/challan data. No paid API keys. Known limits: browser STT varies by device;
`confidence` is unreliable; phrase biasing is unsupported on Android Chrome; the
MSMED panel is informational scaffolding, not legal advice.

## Not in scope (cut to protect the timeline)

Tally/SAP integration (export a file instead), Udyam/GST *validation*, e-way bill
features, an offline/second recogniser (Vosk is a post-hackathon stretch goal),
languages beyond Hindi/Hinglish/English, and user accounts.
