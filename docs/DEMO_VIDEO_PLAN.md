# Demo video plan: your own voice, live in the app (3:00 limit)

No synthetic voice anywhere. The voice in the video is yours, and the app listens to it live. The centrepiece is the **ten-second round**: tap **Say the delivery: 10 seconds**, say each item and its count with a short pause between items, and the app listens, saves clean lines and asks about doubtful ones.

## Before you record (10 minutes)

1. **Where:** a laptop or phone with **Chrome**, on `http://localhost:8000` (run `docker compose up --build`) or an `https` link. Voice does not work on plain `http` over a network address. Chrome's speech recogniser sends audio to Google, so you need the internet.
2. **Recorder with microphone on:**
   - Laptop: Windows `Win+G` (Game Bar, tick the mic), macOS `Cmd+Shift+5` then Options, Microphone, or OBS.
   - Android: the built-in screen recorder with the microphone on. iPhone: Control Centre, long-press record, tap Microphone.
3. **Fresh data:** restart the server (or `docker compose down -v && docker compose up --build`) so delivery CH-2026-0533 is uncounted.
4. **Quiet room, mic close.** A little real noise is fine; do not hide it.
5. Do one full practice. Rehearse each round: items you will say, then pause 1 second between items.

## Test first: can your phone record and listen at once? (2 minutes)

Android lets only one app use the microphone at a time (developer.android.com, "sharing audio input"). A screen recorder with the mic on and Chrome's speech recognition may fight over it. Test: start the screen recorder with the mic on, open the app, tap Hold or tap to speak, say "atta bees bori", stop, and play the recording back.

- **Both work** (the line was recognised and your voice is on the recording): record the whole demo in one take.
- **One fails:** record the screen silently while you speak to the app, then record your narration separately in the phone's voice recorder. Clap once, then say "3, 2, 1", at the start so the two can be lined up. Say in the description that the narration was recorded separately.
- **On a laptop** (Chrome, with Windows Game Bar `Win+Alt+R`, OBS or macOS `Cmd+Shift+5`) mic sharing usually works, but test it the same way.

Hand-over: try the chat upload first. Drive, YouTube, WeTransfer and Telegram links may not be reachable from the assistant's container. A GitHub release asset (up to 2 GiB) works; the browser upload limit is 25 MiB.

Description line for YouTube: "Recorded live in Chrome. Voice is the presenter's own." (Change it to match what you actually did.) Full research: `reports/Human voice demo video options.md`.

## Run of show (about 2:40 of recording; the cards add 8 seconds)

| Time | Do | Say (your own words, close to this) |
|---|---|---|
| 0:00 | Home list on screen | "A distributor's truck reaches a kirana store. Someone counts cartons by hand and writes on the bill. Shortages and damaged cartons get noticed late. MaalCheck lets the shopkeeper just say what arrived." |
| 0:25 | Open **CH-2026-0533, Sharma Distributors**. The screen turns green | "The screen repaints for the kind of shop. The challan quantities are hidden until I count, so it is a real count." |
| 0:40 | Tap **Say the delivery: 10 seconds**. Watch the countdown bar | *Round 1, spoken to the app:* **"atta bees bori"** (pause) **"sabun chhe dabbe"** (pause) **"tel das carton, do phate hue"** |
| 0:55 | Lines appear. The oil question opens: among the 10 or extra | "Two lines were clean and saved with no interruption. The torn cartons change what is accepted and claimable, so it asks. I tap *Among*." |
| 1:20 | Tap the round button again | *Round 2:* **"biscuit das carton"** |
| 1:35 | The part-shipment question opens | "The order said twelve, the challan lists ten. It will not call that a shortage by itself. I tap *Supplier is short*." |
| 1:55 | Show one repair (tap atta, keypad) *or* keep a misheard take | "A mistake: I fix it on the keypad. The correction is kept in the record." |
| 2:10 | **Finish**. Stamp, problem list, type a reason, objection draft, "not determined" payment date | "A draft objection is prepared, never sent. Sharma is a wholesale trader, so the delayed-payment law does not apply and the app says so." |
| 2:30 | Verify page with the check code | "The supplier checks this code on a public page with no login." |
| 2:40 | Stop | Stop recording. |

If the engine mishears, **leave it in** and show the repair. Say plainly that browser speech varies by phone and accent.

## The generated version (AI voices, labelled)

`python video/make_video.py` builds `video/build/MaalCheck_demo.mp4` from `video/narration.json`: a synthetic narrator and a synthetic Hindi shopkeeper voice, recorded against the real app. The recorder presses the real **Say the delivery: 10 seconds** button and the real **Hold or tap to speak** button. A headless browser has no microphone and Chrome's speech engine needs Google's servers, so a scripted stand-in plays the speech engine, revealing each phrase while its audio plays. The video says this on screen and in the narration. It shows the app's real behaviour after the transcript, not real speech recognition. If you submit it, keep that disclosure in.

## Your own voice on the scripted screen recording (about 10 minutes)

If you do not want to screen-record yourself, read the script once and the recorder is paced to your voice.

1. `python video/voice_script.py` writes `video/VOICE_SCRIPT.md`: 29 numbered lines, English narration and the Hindi shopkeeper lines.
2. Record ONE take of yourself reading them in order, with a clear 2-second pause after each line (phone voice recorder; quiet room; mic 10 to 25 cm away). If you slip, start the take again.
3. `python video/split_voice.py my_reading.m4a` cuts it into `video/voice/<id>.wav`. It uses Earshot (`pip install earshot`, https://github.com/pykeio/earshot), a voice activity detector, to find where you speak. It stops with a message if the number of pieces is not 29.
4. `python video/make_video.py --human` records the real app paced to your clips and mixes them. The badge and narration then say "recorded human voice, scripted stand-in for the speech engine".

This is still not real recognition of your voice: the speech engine in the recording is the labelled stand-in. For real Chrome recognition, record live (see the test at the top).

## Finish the video (your own recording)

```bash
python video/finish_video.py my_recording.mp4
```

That adds a 3-second title card and a 5-second end card (the measured numbers and the repo link), levels the sound and refuses anything over 3:00 or without an audio track. It never adds speech. Output: `video/build/MaalCheck_demo_live.mp4`. Add `--note "Recorded on a Redmi Note 12, Chrome"` for a line under the title.

Trim your raw recording first if it is longer than 2:50.

## What you may and may not say

- The round listens for ten seconds and takes what it hears. Say that it works phrase by phrase: pause between items.
- Quote only reproducible numbers: 74 typed lines, 0 saved wrong without a question, 95% upper bound 4.9% (`python scripts/measure.py`). Say those are typed test lines, not speech. If you collect real sessions (`/api/export/utterances.json`), quote them separately.
- Never claim savings, novelty, or "powered by Wispr". Say it was built with an AI coding assistant.

## Upload

YouTube, **Unlisted or Public**, title "MaalCheck: voice receiving check for kirana stores (India Runs on Voice)". Check it plays in a private window and is at most 3:00, then paste the link in the submission with the repo and the PDF deck.
