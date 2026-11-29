# MaalCheck: 3-minute demo script (for the YouTube submission)

The official Small business track card gives *"voice bookkeeping for shopkeepers"* and *"digital tools for India's kirana stores"* as its example. Goods arriving at a kirana from a distributor is exactly this product's job, so the demo leads with the kirana delivery.

Goal: show the product working by voice, show the discipline (it asks only what is doubtful), and be honest about limits. Under 3:00. Record in a real room with some noise if you can, on a phone in Chrome.

## Setup before recording
- `docker compose up --build`, then open `http://localhost:8000` in **Chrome** (Android phone or desktop). Voice needs `localhost` or `https`.
- If you use the live link, **wake it first** (a free host sleeps) and check it plays in a private window.
- Do one full practice run. Then restart the server (or open a fresh database) so the delivery is uncounted when you record.
- If your browser cannot listen, the typed box opens by itself and offers **sample lines**: tap them and say so on camera. Do not pass typed input off as speech.

## Shot list

**0:00 to 0:20: the problem**
> "A distributor's delivery arrives at a kirana store. Someone counts the cartons by
> hand, writes on the bill, and shortages and damaged cartons are noticed late, if
> at all. MaalCheck lets the shopkeeper just say what arrived."

**0:20 to 0:30: open the delivery**
- Tap **CH-2026-0533, Sharma Distributors** (it is first in the list).
- Say: "The challan quantity is hidden until I count. That way the number is a real count, not a nod to the paper."

**0:30 to 1:00: clean lines, no interruption (the ten-second round)**
- Tap **Say the delivery: 10 seconds**, then say **"atta bees bori"**, pause, **"sabun chhe dabbe"**, pause. Both save with no question. (Holding the mic for one line still works.)
- Say: "Matching, ordinary lines just save. It only interrupts when it should."

**1:00 to 1:40: the doubtful line**
- In the same round, or a new one: **"tel das carton, do phate hue."**
- The question appears with the heard number large and its Hindi word: *"2 damaged. Among the 10 counted, or extra?"* Tap **Among**.
- Say: "It did not guess. Two damaged cartons change what is accepted and what can be claimed."

**1:40 to 2:05: a short delivery**
- Hold the mic: **"biscuit das carton."**
- It asks: ordered 12, the challan lists 10, *part shipment or supplier short?* Tap **Supplier is short**.
- Tap the **atta** row, fix the count with the keypad once. A real repair is more convincing than a flawless run.

**2:05 to 2:40: the record**
- Tap **Finish**. The stamp lands. Show the problem list (damage, short supply), then write a reason for the objection draft: *"2 cartons of biscuits short of the 12 ordered"*. Say: "Drafted, never sent. A person sends it."
- Tap **Share** to show the WhatsApp text with the check code. Say: "The supplier can paste that code at the verify page, with no login, and see that the record exists and has not changed."
- Point at **"Payment date: not determined"**: "Distributors are traders, so the delayed-payment law does not apply. The app says so instead of showing a date."

**2:40 to 3:00: honest close**
> "Voice receiving is not new: warehouse systems and other prototypes do versions of it.
> Ours is keyless, in Hindi, English and Hinglish, and built around when to ask. On our own
> typed test lines it saved nothing wrong without a question (the exact numbers are in the
> README). It has not yet been measured on real speech from many people, and I will say so."

Quote the numbers printed by `python scripts/measure.py` and the README. If you collected real phone sessions (`/api/export/utterances.json`), quote those too, separately.

## Backup lines (loud room, or a word is misheard)
- `atta bees bori`, `sabun chhe dabbe`, `tel das carton do phate hue`, `biscuit das carton`
- Keep one honest misheard take in and show the keypad repair.

## Say how it was built
The README says it was built with an AI coding assistant. If you dictated any of it with Wispr Flow, say that too, in your own words. Flow is a dictation layer: do not describe the product as "powered by Wispr".

## Do and don't
- DO show one correction (tap or keypad) and one question.
- DO name the limits out loud (browser speech varies by phone and needs the internet on Chrome for Android; the date panel is information, not legal advice).
- DON'T claim it is new, or quote rupee savings: nothing here measured savings.
- DON'T read the expected number before counting.
