# Demo video plan (3:00 limit)

Two versions of the same video:

1. **`video/build/MaalCheck_demo.mp4`**: made by `python video/make_video.py`. A scripted screen recording of the real app with a synthetic narration voice. Upload this if you are short on time.
2. **Your own voice on a phone** (better for judges, and the only way to show real speech). Follow the shot list below and `docs/DEMO.md`.

## What the video must do

The submission asks for a demo of at most 3 minutes. The judging criteria are only visible on the logged-in dashboard, so check them before you record. The plan assumes the usual four: does it solve a real problem, does it work, is it usable, is it honest about its limits.

| Time | Scene | What is on screen | Message |
|---|---|---|---|
| 0:00 to 0:22 | Problem | Home list | A kirana counts a distributor's cartons by hand; shortages and damage are found late. |
| 0:22 to 0:42 | Open the delivery | Screen repaints green (kirana) | The look follows the shop. Challan quantities are hidden until you count. |
| 0:42 to 1:05 | Clean lines | Atta and soap lines save | Matching lines never interrupt. Say plainly that lines are typed here (no microphone). |
| 1:05 to 1:30 | Doubtful line | Oil, two torn: question sheet, big number with Hindi word | It asks one short question only when money or a claim depends on it. |
| 1:30 to 1:50 | Short delivery | Biscuits: ordered 12, challan 10 | It will not call a part shipment a shortage by itself. |
| 1:50 to 2:05 | Correction | Keypad recount | Repairs are kept in the record. |
| 2:05 to 2:30 | The record | Stamp, problem list, objection draft (not sent), "not determined" payment date | A person sends the draft; the app does not invent a legal date for a trader. |
| 2:30 to 2:42 | Verify | Public verify page | The supplier checks the code with no login. |
| 2:42 to 2:50 | Other shop | Hardware delivery, navy and copper | Same app, another shop. |
| 2:50 to 3:00 | Honest close | Numbers card, repo link | Not new; measured on typed lines only; AI-assisted; code is public. |

## Rules (what keeps it honest)

- Say that the lines are typed if they are. Never present typed lines as speech. If you record on a phone, say that Chrome's speech recogniser sends audio to Google and needs the internet.
- Quote only numbers the repo can reproduce: 74 typed lines, 0 saved wrong without a question, 95% upper bound 4.9% (`python scripts/measure.py`).
- No rupee savings, no "first of its kind", no "powered by Wispr".
- Say it was built with an AI coding assistant.

## If you record your own voice (recommended)

1. Use a phone in Chrome, `https` or `localhost`. Do one practice run, then restart the server so the delivery is uncounted.
2. Screen-record the phone (Android: built-in recorder; iPhone: Control Centre) and speak the lines live: `atta bees bori`, `sabun chhe dabbe`, `tel das carton do phate hue`, `biscuit das carton`.
3. Keep one honest misheard take and show the keypad repair.
4. Narrate with the clips in `video/narration.json` as your script (about 2:25 of speech).
5. Optional: to put your voice on the scripted screen recording instead, record each clip to `video/build/<id>.wav` and run `python video/make_video.py --no-synth`.

## Upload

1. YouTube: upload as **Unlisted or Public**, title "MaalCheck: voice receiving check for kirana stores (India Runs on Voice)".
2. Check it plays in a private window and is at most 3:00.
3. Paste the link in the submission form, along with the public GitHub repo and the PDF deck.
