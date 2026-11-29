# MaalCheck

**Speak what arrived. We ask only what is doubtful, and keep a record both sides can check.**

A voice receiving check for goods arriving at a small business: a **kirana store taking stock from a distributor**, a small factory, a builder's store. The shopkeeper or storekeeper opens a delivery and speaks each line in Hindi, Hinglish or English: *"tel das carton, do phate hue"*. MaalCheck matches it to the challan, saves clean lines without interrupting, and asks one short question only when something is doubtful or costly. At the end it produces a receipt note, a list of problems, an unsent objection draft, and a payment due date (only where the supplier is eligible).

The screen **changes with the shop**: a kirana delivery gets a green awning-and-shelves look, a hardware or plumbing delivery a navy-and-copper pipes-and-tools look, and everything else the default dock. The type is set per delivery (or guessed from the items).

There are two ways to speak: hold the mic for one line, or tap **Say the delivery: 10 seconds** and say several items with short pauses; the app keeps listening for ten seconds, saving or questioning each phrase.

Theme: **Livelihoods and small business**, whose own example on the hackathon page is voice tools for shopkeepers and kirana stores. No API keys, no accounts, starts with one command.

## What this is not

- **Not new.** Voice goods-receipt exists in warehouse products and in at least one other hackathon project (ArgusAI). The claim here is narrower: a phone-based, keyless check for a dock with no warehouse system, built around *when to ask*.
- **Not proven to save money.** The savings are unmeasured. Nobody has yet timed it against typing on real receipts.
- **Not tested on real speech yet.** Every accuracy number below comes from typed, synthetic transcripts. See [Measurement](#measurement).

## How this was built

Written with **Claude Code**, an AI coding assistant, which wrote most of the code, tests and documents under the project owner's direction, during the hackathon. The decisions (what to build, what to claim, what to cut) were reviewed by the owner. Where the hackathon asks for proof of tooling, see `docs/SUBMISSION_CHECKLIST.md`.

Research that shaped the design is in `reports/`: what Indian receiving docks need, how to recognise Hindi numbers without keys, how voice apps confirm and repair, and what the hackathon requires (with what could not be verified).

## Run it

```bash
docker compose up --build        # http://localhost:8000 · no keys, no .env file, seeded demo data
```

Or, without compose:

```bash
docker build -t maalcheck . && docker run -p 8000:8000 maalcheck
```

Open `http://localhost:8000` in **Chrome** (Android or desktop) for voice. A typed box works in any browser.

Without Docker:

```bash
pip install -r requirements.txt
uvicorn app.main:app
```

**Protect a public deployment.** Set `MAALCHECK_PIN=1234` (any PIN) and every API call needs a login. Left unset, there is no login, which is right for a laptop and wrong for the internet. The audit log's "who" is a name the user types; it is advisory, not an identity.

Voice needs a secure page: `https://`, or `http://localhost`. Over plain `http://192.168…` the browser blocks the microphone; use the typed box or an HTTPS tunnel.

## What it does

**At the dock**
- Tap or hold to speak. All of the speech engine's alternative transcripts go to the server, which parses each and asks if they disagree about a number.
- **Blind count:** the challan quantity stays hidden until a line is counted, so the number heard is a real count, not a nod to the paper. Setting to turn it off.
- Questions appear as a sheet with big answers and a keypad. Answers chain: a corrected count is checked against the challan again.
- Tap any counted line to correct it. Nothing is overwritten: the old value is kept and the change is logged.
- Finishing with items never counted asks, then records them as **not delivered** (a shortage) rather than leaving them out.
- Works on a bad connection: lines spoken offline wait on the phone and send later. Every line carries an id, so a retry can never save it twice.
- When a question is about a number, the heard number is shown large with its Hindi word (*98, अट्ठानवे*), so it can be checked by eye and ear.
- Hindi and English interface. A sunrise dock by day and a night dock after dark, painted in Indian truck-art colours (marigold, vermilion, peacock): the challan number sits on a yellow commercial number plate, keys stand on a visible edge and sink when pressed, and slips lift and tilt. All of it stops for people who ask for reduced motion, and the heavy layers drop out under data saver.

**What it asks** (`app/decide.py`)

| Question | When |
|---|---|
| Which item? | No match, or two items sound alike, or the item is not on this challan |
| Already counted | That line was counted; offers a correction |
| Which reading? | The words can be read two ways (*"sau do phate"*: 102, or 100 with 2 damaged) or the engine's alternatives disagree |
| How many? | The count was not clear |
| Unit | You said kilo, the challan counts in bags |
| How many damaged? | A damage word with no count (never saved as zero) |
| Among or extra? | Damage and count given, nothing says whether the damaged ones are included |
| Is that right? | Counted differs from the challan |
| Part shipment, or supplier short? | The challan lists less than was ordered |
| Confirm | The line is above a high-value limit |

A clean, matching, ordinary line saves with no question.

**The record**
- Receipt note (`GRN-00001`), problems, readable item names.
- **Audit log:** every change is an event, each holding the hash of the one before, and SQLite refuses edits and deletes to it. The counted quantities are sealed into the finalize event, so changing them later shows as *"This record has been altered"*. This is tamper-**evident**, not tamper-proof: someone who controls the database file could rebuild the chain.
- **Check code, for the other side.** Finishing a receipt gives it a code (the hash of its sealing event). It never changes afterwards, goes out with the WhatsApp note, and the supplier can paste it at `/verify.html` (no login) to see that a sealed record exists and is unchanged. It reveals no quantities or names. Because the supplier holds a code the database owner cannot quietly re-issue, this is what closes the "owner rebuilds the chain" gap, as long as the code is kept.
- Share on WhatsApp, download CSV (formula-safe), print.
- **Objection draft:** only from recorded problems, needs a reason, never sent by the app.
- **Payment due date:** only for an eligible supplier (micro or small, not a trader, with a Udyam number and registration date); otherwise "not determined" with the reason. The date can only move earlier. It is information, not legal advice, and it cannot verify Udyam.

**Set-up**
- Create suppliers and deliveries in the app, or import a CSV (all rows validated first; one bad row rejects the file).
- Items have aliases. When a person says which item a new word means, the app remembers it. One wrong tap would stick, so **Settings** lists the learned words with a remove button.

## How the parsing works

No language model and no keys: rules you can read and test.

- `app/parse/numbers.py`: a number grammar for Hindi, Hinglish and English. The 0 to 99 words are looked up (they are irregular), hundreds, thousands, lakh and crore are composed, and *dedh, dhai, sava, sadhe, paune* are handled (*"sadhe teen sau"* = 350). Spelling variants and Devanagari are matched. Anything that is not a whole number (a bare *"dedh"*) or looks like an ordinary word (*"so"*, *"no"*, *"tin"*) is **not read**, so the app asks.
- `app/parse/utterance.py`: finds the item, quantity, unit and damage **by position**, because speech engines emit no commas. The damage count is the number nearest the damage word.
- `app/match.py`: matches against the open lines of *this* challan only, which keeps the answer set tiny.

## Measurement

```bash
python scripts/measure.py                 # all speakers
python scripts/measure.py --test C,D      # only held-out speakers
python scripts/measure.py --file mine.json
```

On the bundled 74 labelled lines: **0 silent errors** (a wrong item, count or damage value saved without a question), **0 missed questions**, 45 lines questioned, 29 saved clean. The 95% upper bound on the silent-error rate is **4.9%**: zero errors in 74 tries only bounds the true rate, it does not prove zero. A test (`tests/test_measure_gate.py`) fails the build on any silent error, and checks that this paragraph matches the harness.

**Those 74 lines are typed and synthetic, and deliberately full of traps.** 14 of them simulate a noisy dock (numbers misheard as their lookalikes, split words, spelling variants, stray words). The share saved clean is a property of that test set, not of real receipts. A claim about speech needs real recordings from several speakers, some in noise, run through the same script.

**Collecting real data is built in.** Every spoken line is logged with the engine's alternatives and the speech language (`hi-IN` or `en-IN`). After a session on a phone:

```bash
curl http://localhost:8000/api/export/utterances.json > field.json
python scripts/measure.py --file field.json
```

The truth for each line is what a person finally confirmed; a line saved clean and later corrected counts as a **silent error**. The report splits `hi-IN` from `en-IN`, which is the comparison the research could not settle. (If `MAALCHECK_PIN` is set, add `-b` with the session cookie or run it on the server.) The app also keeps live counters (the **Numbers** screen): questions per receipt, and *clean lines later corrected*, the closest real signal of a wrong value saved without a question.

## Tests

```bash
pip install -r requirements-dev.txt
pytest                                   # the full suite: parser (all 100,000 numbers round-trip), asks, API, audit, auth, imports, design tokens, contrast and art budgets
```

Browser test (drives the real app in Chromium, including offline and Hindi; needs Playwright for node):

```bash
MAALCHECK_DB=/tmp/smoke.db uvicorn app.main:app --port 8020 &
BASE=http://127.0.0.1:8020 node scripts/ui_smoke.js
```

A headless browser has no microphone, so the test types lines. Voice itself has not been tested on a real phone. The page is served with a strict Content-Security-Policy (no inline script or style), so the browser test also fails on any policy violation.

## Known limits

- **Voice needs the internet on Chrome for Android.** Chrome's recogniser is server-based. On-device recognition is reported to be desktop-only; whether it works for Hindi on Android is unconfirmed. The offline queue keeps *typed and already-heard* lines safe; it does not make speech work offline.
- **Real-speech accuracy is unknown**, including how Chrome writes Hindi numbers. Two rounds of research found **no documentation or verbatim sample** of Chrome's `hi-IN` or `en-IN` number output, so the parser accepts every plausible form (ASCII and Devanagari digits, Devanagari words, Roman words, English words). The field log above is how to find out.
- **Recognition hints are not used.** Chrome's `phrases` biasing appears to need on-device recognition and has only been shown for `en-US`; the old grammar API does nothing. Silent errors are caught *around* the recogniser instead: blind count, all alternatives, and questions.
- **No Tally XML.** Its Receipt Note layout could not be verified without a sample from a real Tally. The CSV uses plain column names to map once.
- Hindi numbers 0 to 99 and the scale words are covered; regional variants are not.
- Free hosting sleeps when idle and loses the database on restart (see `render.yaml`).
- **Spoken text is stored.** The audit log keeps what the engine heard (text, not audio) so real speech can be scored. Delete the database to remove it.
- The PIN lockout counts attempts per client address; behind a single proxy that is shared, so five wrong PINs lock everyone out for a minute. There are no per-person accounts.
- The payment-date panel covers the Act's basic 15 and 45 day rules only.

## Repository

```
app/       FastAPI: parse/ (numbers, utterance, aliases), match, decide, service, db, audit, auth, legal, exports
web/       the interface: plain HTML, CSS and JavaScript, no build step, no network fonts
seed/      demo deliveries and 74 labelled test lines
scripts/   measure.py (accuracy), ui_smoke.js (browser test)
tests/     pytest
deck/      pitch deck (python deck/build_deck.py)
docs/      DESIGN.md (the idea), DESIGN_SYSTEM.md (tokens, components, audit), SPRINT_PLAN.md,
           DEMO.md (3 minute script), RESEARCH_SYNTHESIS.md, REVIEW_ROUND2.md
reports/ research_notes/   two research rounds: dock needs and number grammar; voice repair and Chrome numbers
```

## Demo (3 minutes)

See `docs/DEMO.md`. In short: open **CH-2026-0533**, a distributor's delivery to a kirana. Say *"atta bees bori"* and *"sabun chhe dabbe"* (both save without a question), *"tel das carton, do phate hue"* (the useful question, with the heard number shown large and in Hindi words), and *"biscuit das carton"* (the challan lists 10 against 12 ordered: part shipment, or short?). Finish for the stamp, the problem list, an unsent objection draft and the check code the supplier can verify, and note that the payment date is withheld because a wholesale distributor is a trader. **CH-2026-0481** (cement and steel) shows the same flow on a builder's dock.

No microphone, or a loud room? The typed box opens by itself and offers tap-to-send sample lines built from the delivery. They are typed, and the demo should say so.
