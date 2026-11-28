# MaalCheck — 3-minute demo script (for the YouTube submission)

Goal: show the product working, show the discipline (question only the doubtful),
and be honest about limits. Keep it under 3:00. Record in a real room with some
background noise if you can.

## Setup before recording
- Run locally: `docker run -p 8000:8000 maalcheck` (or `uvicorn app.main:app`).
- Open `http://localhost:8000` in **Chrome** (Android phone or desktop).
- If deploying the live link, **wake it first** (free tier sleeps).
- Have the mic working; do one practice run of each spoken line.

## What changed since this script was first written
- The challan quantity is hidden until a line is counted (blind count). Mention it: it is why the count is real.
- After "among the 98" the app asks one more thing (the challan lists 98 but 100 were ordered: part shipment or supplier short?). Answer "Part shipment".
- Tap a counted line to correct it with the keypad. Do this once on camera: a real repair is more convincing than a perfect run.
- Finishing with an item uncounted asks first. Leave paint uncounted on purpose to show it become a shortage.
- Switch to Hindi in Settings for five seconds.
- Show **Numbers**: questions per receipt, and "clean lines later corrected".

## Shot list

**0:00–0:20 — The problem (talking head or voiceover over the dock)**
> "At a small factory's receiving gate, the storekeeper counts bags by hand while
> unloading, then types it into the register later. Shortages and damage get
> missed, or noticed too late to object. MaalCheck lets him just speak it."

**0:20–0:35 — Open the delivery**
- Show the deliveries list. Tap **CH-2026-0481 — Shakti Cement & Steel**.
- Say on camera: "One purchase order, one challan. Watch what it asks and what it
  doesn't."

**0:35–1:15 — The doubtful line (the key moment)**
- Hold the mic button, say: **"cement 98 bag, do phate hue."**
- The card appears: *"2 bag damaged — are these AMONG the 98, or EXTRA?"*
- Narrate: "It didn't guess. Two damaged bags change the accepted quantity and a
  possible claim, so it asks — once." Tap **"among the 98."**
- Point out the row: counted 98, damaged 2, **accepted 96**, marked *asked*.

**1:15–1:40 — The clean line (contrast)**
- Hold the mic, say: **"steel 40 piece."**
- It saves **with no question**. Narrate: "This one matches and isn't costly, so it
  just saves. That restraint is the whole point — it only interrupts when it should."

**1:40–2:15 — The record**
- Tap **Finish**. Show the receipt note, the discrepancy list (damage + part
  shipment — *not* a false shortage), and the **working due date**.
- Narrate: "A record both sides can check: what was ordered, shipped, counted,
  damaged and accepted — plus an unsent objection draft the storekeeper can send."

**2:15–2:35 — The legal guardrail (honesty beat)**
- Go back, open **CH-2026-0512 — Metro Wholesale Traders**, finish quickly.
- Show **"MSMED due date: not determined — wholesale traders are excluded."**
- Narrate: "It only shows a payment date for eligible MSME suppliers, and a draft
  never pushes that date later. No false legal promises."

**2:35–3:00 — Honest close**
- Voiceover over the measurement output (`python scripts/measure.py`):
> "Voice receiving isn't new — enterprise tools and ArgusAI do versions of it. Our
> edge is the discipline, and we measure it: on our test set, zero wrong values
> saved without a question. No API keys — speech runs in the browser. Built solo
> in three days."

## Lines to have ready as backup (if the room is loud or a word mishears)
- Typed box: `cement 98 bag, do phate hue`
- Typed box: `steel 40 piece`
- Keep one deliberate misheard take in — then show the tap/keypad repair. A real
  failure handled well is more convincing than a flawless scripted run.

## Do / don't
- DO show one correction (tap or keypad) so judges see the repair path.
- DO name the limits out loud (browser STT varies; MSMED panel is informational).
- DON'T claim it's rival-free or quote unproven rupee savings.
- DON'T read the expected number before counting on camera — count, then let it
  compare.
