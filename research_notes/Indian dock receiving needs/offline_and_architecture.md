# Offline-first and low-connectivity architecture for a browser voice app (FastAPI, budget Android, Indian godowns)

> Verification status (read first). Research date 2026-11-28. In this session WebFetch could not reach any host (developer.mozilla.org, caniuse.com, groups.google.com, learn.microsoft.com all returned DNS failure), so no primary page was read in full. Every "Cited Finding" below comes from WebSearch result summaries that name the linked page. Treat these as "seen in a search summary of the cited page", not "read the page myself". Version numbers from caniuse summaries were internally inconsistent across snapshots and are flagged. Nothing was tested on a real device. Items I could not source are in Inferences (my engineering judgement) or Gaps. To close the biggest gaps, the cheapest action is a 10-minute on-device test: call `SpeechRecognition.available({langs:['hi-IN'], processLocally:true})` on the target phones, and toggle airplane mode mid-session.

## Q1. Web Speech API SpeechRecognition: server vs on-device, hi-IN / en-IN, browser matrix

### Takeaway
On Chrome, `SpeechRecognition` is server-based by default (audio goes to a web service), so it fails offline. Chrome's on-device mode (`processLocally`, `available()`, `install()`, ~60 MB language packs) shipped in Chrome 139 but sources say it is desktop-only (Windows, Mac, Linux); Android is reported as unsupported and Hindi on-device in Chrome Android is unconfirmed. Plan as if Chrome Android voice needs connectivity.

### Cited Findings
- MDN: on some browsers such as Chrome, speech recognition on a web page uses a server-based engine; audio is sent to a web service, so it will not work offline. — [MDN: Using the Web Speech API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API) (via search summary)
- A 2013 Chromium "Intent to Implement" says Chrome for Android uses Android's platform speech recognition capabilities (the post describes it as working online and offline). This is historical design intent and not a statement of current behaviour. — [Intent to Implement: Web Speech Recognition API on Android](https://groups.google.com/a/chromium.org/g/blink-dev/c/VkyIJ3ymAZI)
- Chromium "Intent to Ship: On-device Web Speech API" (Jan 2025): lets sites check whether on-device recognition is available for a language, prompt install, and choose on-device vs cloud, so that neither audio nor transcript goes to a third-party service. — [Intent to Ship: On-device Web Speech API](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM)
- Chrome 139 (blog dated 5 Aug 2025) lists on-device speech recognition for the Web Speech API as a highlight. — [New in Chrome 139](https://developer.chrome.com/blog/new-in-chrome-139)
- A later Intent to Ship thread states on-device Web Speech is only supported on Mac, Windows and Linux, and a 2026 thread notes Android and ChromeOS currently do not support on-device Web Speech. A Chrome engineer said in Aug 2025 that on-device Web Speech was disabled on ChromeOS because the implementation was incomplete. These are search-summary readings of thread text, dates not independently confirmed. — [Intent to Ship: Web Speech API: On-Device Recognition Quality](https://groups.google.com/a/chromium.org/g/blink-dev/c/P8P-x7AnC6I); [Intent to Ship: On-device Web Speech API](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM)
- On Windows/Mac/Linux there is one instance of each on-device language pack, roughly 60 MB each (developer comment in the Intent to Ship thread). — [Intent to Ship: On-device Web Speech API](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM/m/TQpe9shjCgAJ)
- API shape: `SpeechRecognition.available({langs, processLocally})` reports availability (states include available, downloadable, downloading, unavailable); `SpeechRecognition.install({langs, processLocally})` installs packs; if the pack is not installed, `start()` with `processLocally = true` fails with a `language-not-supported` error. Recommended flow: `available()` then `install()` if needed. — [MDN: SpeechRecognition.available()](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/available_static); [MDN: install()](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/install_static); [MDN: processLocally](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/processLocally)
- Chromium TAG design review: sites need explicit user permission to install packs when the language differs from the user's preferred language or the user is not on Ethernet/Wi-Fi. Chrome and Firefox are proposed to support one pack per language. — [W3C TAG review #1038](https://tag-github-bot.w3.org/gh/w3ctag/design-reviews/1038)
- Developer report: on a Mac, `install()` made "SODA en-US Models" appear in `chrome://components`, yet a later `start()` still threw `language-not-supported` for one user (anecdotal). — [Chromium discussion thread](https://groups.google.com/a/chromium.org/g/chrome-ai-dev-preview-discuss/c/Rlyc2uAsFCY)
- caniuse's `processLocally` entry lists Chrome for Android as not supported, and lists Samsung Internet as not supported (snapshot may be outdated). — [caniuse: SpeechRecognition processLocally](https://caniuse.com/mdn-api_speechrecognition_processlocally)
- caniuse support matrix (search summary; snapshots disagree, so verify live): Safari desktop 14.1+ and iOS Safari 14.5+ "partial"; desktop Firefox "disabled by default"; Firefox for Android not supported; Samsung Internet "partial" or "supported" depending on which caniuse page/snapshot (4 to 28/29). — [caniuse: Speech Recognition API](https://caniuse.com/speech-recognition); [caniuse web-speech](https://caniuse.com/web-speech); [caniuse constructor entry](https://caniuse.com/mdn-api_speechrecognition_speechrecognition)
- Microsoft Edge documents the same `available()` / `install()` pattern with `processLocally`. Separately, a Microsoft community thread (April 2026) reports Edge 147 SpeechRecognition failing with repeated "network" errors in several countries, with requests reaching Microsoft's speech servers; a forum comment claims Google injects the server URL/auth into Chrome builds. This is a forum claim, not official. — [Edge docs](https://learn.microsoft.com/en-us/microsoft-edge/web-platform/speech-recognition-api); [Edge 147 thread](https://techcommunity.microsoft.com/discussions/edgeinsiderdiscussions/web-speech-api-not-working-in-edge-v-147/4514880)
- Native Android (not the Web Speech path) has `SpeechRecognizer.createOnDeviceSpeechRecognizer()` (API 31+) and lists Hindi (India); a hackernoon test covers Hindi-English code-switching on-device. Not reachable from a web page. — [Hackernoon: Android on-device speech, Hindi-English](https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching)
- Browser-side non-Web-Speech fallback options: whisper.cpp WASM runs models up to "small"; Transformers.js Whisper tiny/base/small downloads are roughly 120 to 590 MB per one comparison table; cannot stream (record, then transcribe); a 29.5 MB Hindi/English/Hinglish model "Shruti" exists (55M params, not Whisper). No budget-Android latency data found. — [whisper.cpp wasm](https://github.com/fraxy-v/whisper.cpp/blob/master/examples/whisper.wasm); [offlinetts comparison](https://offlinetts.com/blog/browser-speech-recognition-whisper-comparison/); [Shruti model card](https://huggingface.co/udgamlabs/shruti)

### Inferences
- Architecture decision: treat Chrome Android voice capture as online-only (cloud-backed, Google service) and design every voice-entered line so it can also be entered by typing/tap when the network is bad. Do not promise offline voice on Android Chrome unless the phone test shows `available()` returns "available" or "downloadable" for hi-IN.
- Because audio leaves the device on the default path, supplier/quantity speech is sent to a third party; worth a one-line privacy note for the prototype.
- If true offline voice is a hard requirement, the realistic route is a bundled in-browser model (Whisper tiny/base class or a compact Hindi model) run in a Web Worker with push-to-talk record-then-transcribe, accepting a 30 MB to several hundred MB download and unknown speed on budget phones. A server-side ASR endpoint in FastAPI (record audio blob, upload when online) is the other option and fits the outbox pattern in Q3.
- Support matrix for decisions: Chrome Android = primary target; Samsung Internet = likely works via the Chromium engine for the server path but on-device is unsupported; Firefox = do not rely on it; iOS Safari = partial, with known interim-results quirks (see Q5).

### Gaps
- Could not confirm whether `SpeechRecognition.available()` / `install()` exist at all in current Chrome Android (as of late 2026) or whether hi-IN / en-IN packs are offered. No primary page read (MDN, Chrome Platform Status, caniuse all unreachable by fetch). Needs a real-device test.
- Whether Chrome Android still uses the Android platform recognizer versus a Google cloud endpoint, and whether Android's offline Hindi pack (downloaded via Google app / system settings) is ever used by the Web Speech API: not found.
- Current (late 2026) caniuse numbers: snapshots in the search summary disagreed; not reconciled.
- Whether Chrome's "contextual biasing" (Intent to Ship: Web Speech API contextual biasing, `phrases`) works on Android for boosting supplier/item names: a thread exists but its platform scope was not read. — [Intent to Ship: contextual biasing](https://groups.google.com/a/chromium.org/g/blink-dev/c/FAoeEf5hcTg)

## Q2. Network drop mid-session: behaviour and fallback patterns

### Takeaway
Server-backed recognition ends with an `error` event (commonly `network`) when connectivity fails, and Chrome's `network` error is also reported spuriously, so the app must treat `error`/`end` as normal events, keep any captured text, and offer typed or tap entry immediately. No source gave an authoritative description of the exact Android drop behaviour.

### Cited Findings
- Developers report Chrome sometimes raises `network` errors when it should raise `no-speech`, and that `onend` can be dropped; they recommend checking `event.error` explicitly and treating `no-speech` as non-critical. Reports are mostly older and from desktop. — [Chromium-html5 thread: Status of Speech Recognition API](https://groups.google.com/a/chromium.org/d/msg/chromium-html5/Rh2a-PW90lU/EJkYomTnp8kJ)
- A common workaround for early stop is calling `recognition.start()` inside `onend`, which can cause repeated start beeps; a reference notes the alternative of re-calling `start()` per result instead of `continuous = true`. — [Stack Overflow mirror: webkitspeechrecognition on android chrome](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/42134899/webkitspeechrecognition-on-android-chrome); [MDN-derived continuous reference](https://reference.codeproject.com/dom/SpeechRecognition/continuous)
- Chrome on Android duplicated phrases (interim results marked final with confidence 0); the suggested filter is to ignore results whose first alternative has confidence 0. Source is a 2016 Stack Overflow thread, so may be stale. — [Stack Overflow mirror: duplicated phrases on android](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/35112561/speech-recognition-api-duplicated-phrases-on-android)
- Offline outbox principle: persist the entry to IndexedDB before attempting any network call, so an offline or interrupted POST is already durable; retry with capped exponential backoff (one source suggests 30 s cap); classify 4xx/validation failures as permanent and do not retry them. — [OpenReplay: offline form submission with background sync](https://blog.openreplay.com/offline-form-submission-background-sync/); [TanStack offline transactions](https://tanstack.com/db/latest/docs/guides/offline-transactions)

### Inferences
- Recommended fallback ladder (my design, unsourced): (1) voice; on `error` in {network, service-not-allowed, language-not-supported, audio-capture} or repeated `end` with no result, auto-switch the entry row to a typed field with the mic button marked "offline"; (2) a numeric tap keypad / +/- steppers for quantity and a searchable pick-list of today's expected suppliers/items for names; (3) save as an outbox record regardless of how it was entered, with an `entry_method` field (voice / typed / keypad) and, if voice, the raw transcript retained for audit.
- Always show the interim transcript and require a tap to confirm each line (confirm-before-commit), so a lost connection mid-utterance cannot silently write partial data.
- Use `navigator.onLine` / `online` events only as hints (they report link presence, not reachability to the FastAPI server); detect real connectivity with a lightweight health fetch with a short timeout.

### Gaps
- No authoritative source found on exactly which error code Chrome Android emits when the network drops mid-utterance, or whether partial interim text is delivered before the error. Needs an airplane-mode test on target phones.
- Stack Overflow evidence is 2016 to 2018 era; current Chrome Android behaviour unconfirmed.

## Q3. PWA offline strategy: service worker, IndexedDB queue, background sync, idempotent sync to FastAPI/SQLite

### Takeaway
Precache the app shell with a service worker, write every receipt line to an IndexedDB outbox with a client-generated UUID before any network call, and sync with an Idempotency-Key and server-side unique constraint. Background Sync is Chromium-only (fine for Android Chrome) but must be backed by an in-page retry loop because Safari/Firefox lack it and Chrome may delay it.

### Cited Findings
- Workbox: precache the app shell and its required assets at service worker install; pair with network-first-falling-back-to-cache for markup/API; `workbox-strategies` offers cache-first and stale-while-revalidate; an offline fallback recipe exists. — [web.dev: Workbox](https://web.dev/learn/pwa/workbox); [Chrome docs: app shell model](https://developer.chrome.com/docs/workbox/app-shell-model); [MDN: PWA caching guide](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Caching)
- Background Sync (one-off): caniuse lists Chrome from 49 and Chrome for Android supported (the "147" in the summary is probably the latest-version column, not the introduction version); Safari/iOS Safari and Firefox (desktop and Android) unsupported. — [caniuse: Background Sync API](https://caniuse.com/background-sync); [Chrome: Introducing Background Sync](https://developer.chrome.com/blog/background-sync)
- Periodic Background Sync: Chrome/Edge 80 desktop per web.dev; Firefox and Safari unsupported; caniuse Android version numbers differed between pages (150 vs 156), so unreliable. web.dev advises feature-detecting via `permissions.query` and falling back to updating on page load. — [web.dev: Periodic background sync](https://web.dev/articles/web-apps/periodic-background-sync); [caniuse: Periodic background sync](https://caniuse.com/wf-periodic-background-sync)
- Replay pattern: service worker `sync` handler that throws on failure so the browser retries; an IndexedDB queue plus `online` listener is the baseline because Background Sync is Chromium-only. — [OpenReplay](https://blog.openreplay.com/offline-form-submission-background-sync/)
- Idempotency: one stable key per operation reused on every retry (a fresh key per retry produced duplicates in one write-up); unique index on the key client-side outbox and server-side; server must treat repeated Idempotency-Key as one mutation; permanent failures (validation, conflict, 4xx) are removed from the retry queue, with a dead-letter state. — [DEV: offline queue replay and idempotency](https://dev.to/crisiscoresystems/offline-queue-replay-and-idempotency-in-offline-first-pwas-3hpg); [DEV: hidden problems of offline-first sync](https://dev.to/salazarismo/the-hidden-problems-of-offline-first-sync-idempotency-retry-storms-and-dead-letters-1no8); [TanStack](https://tanstack.com/db/latest/docs/guides/offline-transactions); [React Native SQLite queue write-up](https://dev.to/sathish_daggula/react-native-offline-queue-with-sqlite-expo-4bio)
- Storage durability: browsers may evict IndexedDB/Cache under storage pressure (least-recently-used origin first); `navigator.storage.persist()` protects it in Chromium, which grants without prompting based on heuristics such as PWA installation; users can still clear manually; Chrome says automatic clearing is rare. Storage Buckets with `persisted` available since Chromium 122. — [web.dev: Persistent storage](https://web.dev/articles/persistent-storage); [Chrome: Storage buckets](https://developer.chrome.com/blog/storage-buckets)

### Inferences
- Suggested sync contract (unsourced, standard design): client creates `line_id` (UUIDv4/UUIDv7) and `batch_id` per receipt; POST `/receipts/{receipt_id}/lines` with `Idempotency-Key = line_id`; FastAPI does `INSERT ... ON CONFLICT(line_id) DO NOTHING` and returns the stored row with 200/201 either way, so retries are safe. Server assigns its own `received_at`; client sends `captured_at` (device clock, often wrong on budget phones, so record both and never use device time for ordering).
- Conflict handling for a prototype: lines are append-only events; edits and voids are new events referencing the original `line_id` (see Q7), so there is nothing to merge. Last-writer-wins only on non-critical header fields, with the version number returned so the client can show "changed by someone else".
- Background Sync on Android Chrome is a nice-to-have. Implement: (a) immediate flush on enqueue if online, (b) flush on `online`, on `visibilitychange` to visible and on a timer while the app is open, (c) register `sync` tag when available. Do not depend on it for correctness; show a visible "N lines unsynced" badge so staff do not close the app thinking data is saved.
- Request `navigator.storage.persist()` after install and keep the outbox small; also export-to-file/WhatsApp-share of unsynced lines is a cheap last-resort escape hatch (unsourced idea).
- SQLite on the server: run WAL mode with a single-writer pattern and short transactions; sync bursts after a dead zone may arrive concurrently (unsourced, standard practice; SQLite docs not fetched).

### Gaps
- No primary web.dev/MDN page read directly; caniuse Android version numbers inconsistent.
- Whether Chrome throttles or defers Background Sync on low-RAM/Data Saver/battery-saver budget phones was not found.
- No source checked for iOS Safari PWA storage eviction limits (7-day rule); out of scope for Android target but relevant if iPhones are used.

## Q4. HTTPS requirement for getUserMedia / SpeechRecognition; LAN demos and hosting

### Takeaway
getUserMedia is restricted to secure contexts; `http://localhost` counts as secure but a LAN IP over plain HTTP does not, so a phone hitting `http://192.168.x.x:8000` will not get the mic. Service workers also need a secure context. Use real HTTPS (tunnel or a trusted hosting cert) for phone demos.

### Cited Findings
- Chrome restricts getUserMedia (and enumerateDevices) to secure origins; plain HTTP on a LAN address is blocked while `http://localhost` is treated as secure. — [Chromium: Deprecating Powerful Features on Insecure Origins](https://chromium.org/Home/chromium-security/deprecating-powerful-features-on-insecure-origins); [WebRTC PSA: Chrome M74 secure origins](https://groups.google.com/g/discuss-webrtc/c/QUdwwa-83K8); [webrtcHacks](https://webrtchacks.com/chrome-secure-origin-https/)
- Dev workaround: `chrome://flags` "Insecure origins treated as secure" or `--unsafely-treat-insecure-origin-as-secure="http://host:port"` (include port; older reports say it needs a fresh `--user-data-dir`, and that it broke for some setups after Chrome 63). Current status not verified. — [Chromium security-dev: unsupported flag](https://groups.google.com/a/chromium.org/g/security-dev/c/LlwAeKmvHr4); [SEPIA docs: treat local IP as secure](https://github.com/SEPIA-Framework/sepia-docs/wiki/Set-up-web-browser-to-treat-your-local-IP-as-secure-origin)
- A secure page cannot open an insecure `ws://` socket; use `wss://` behind the same TLS terminator. — [Janus group thread](https://groups.google.com/g/meetecho-janus/c/nie4qnRpXWQ/m/_IQ0udyAAQAJ)

### Inferences
- I did not find a source stating SpeechRecognition itself requires HTTPS, but Chrome prompts for mic permission and the mic path needs a secure context, so assume the same constraint applies; on HTTPS the permission persists, whereas on HTTP Chrome re-asks every time (unsourced recollection).
- LAN demo options, ranked: (1) a public HTTPS tunnel (Cloudflare Tunnel, ngrok) to the laptop; (2) `adb reverse tcp:8000 tcp:8000` so the phone sees `http://localhost:8000` (secure origin; needs USB debugging; my knowledge, not sourced here); (3) local CA such as mkcert installed on each phone (clunky on Android); (4) per-device Chrome flag (desktop-oriented, fragile).
- Deployment: any host with automatic TLS (Caddy/Let's Encrypt, Render, Fly, Railway, a VPS behind Caddy) is fine. Service workers and PWA install also require HTTPS, so the offline stack and the mic stack share the same requirement. Also set `Secure` on the session cookie.
- True offline LAN-only godown deployment (server on a local box, no internet) would need a trusted local cert, a significant operational burden. And Chrome's server-based speech needs internet anyway, so a LAN-only server does not give offline voice.

### Gaps
- Official MDN/secure-contexts and Chrome docs pages not read; evidence is Chromium security posts and community threads (some 2017 era).
- Current behaviour of `--unsafely-treat-insecure-origin-as-secure` on Android Chrome (via `chrome://flags`) not verified.

## Q5. Noisy environments: push-to-talk vs continuous, mic placement, interim results, maxAlternatives

### Takeaway
No authoritative source quantifies this; the sourced evidence mostly shows that continuous mode is flaky and interim handling differs by browser. Push-to-talk with confirm-before-commit is the defensible default; maxAlternatives usefulness is unverified for Chrome.

### Cited Findings
- Continuous mode in Chrome returns a growing results list and is hard to handle correctly; a blog recommends a helper to normalise Chrome and Safari behaviour. — [Taming the Web Speech API](https://webreflection.medium.com/taming-the-web-speech-api-ef64f5a245e1)
- Early stop and restart-in-`onend` workaround, and the pattern of restarting `start()` per result instead of `continuous = true`. — [Stack Overflow mirror](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/42134899/webkitspeechrecognition-on-android-chrome); [MDN-derived reference](https://reference.codeproject.com/dom/SpeechRecognition/continuous)
- iOS Safari: interim results behaviour is unclear/different in WebKit, plus reported Web Speech bugs on iOS 15 era. — [Apple Developer Forums: interimResults in Safari iOS](https://developer.apple.com/forums/thread/775699); [Apple Developer Forums: iOS 15.1 bugs](https://developer.apple.com/forums/thread/694847)
- Chrome contextual biasing and unspoken-punctuation features have Intents to Ship (relevant to boosting supplier/item terms), platform scope not read. — [contextual biasing intent](https://groups.google.com/a/chromium.org/g/blink-dev/c/FAoeEf5hcTg)

### Inferences (engineering judgement, unsourced)
- Push-to-talk (hold or tap-start/tap-stop, one utterance per line, `continuous=false`, `interimResults=true`) fits noisy docks better than always-on listening: it avoids picking up forklift or co-worker speech, bounds the audio sent, avoids the continuous-mode result-list quirks, and maps to one outbox line per utterance.
- Use a fixed utterance grammar ("item, quantity, unit") and parse locally; show parsed fields in editable chips; require explicit confirm. Numbers and units in Hindi/English mix are the highest error risk, so keep a tap keypad adjacent.
- Interim results: display greyed for feedback only, never write them to the outbox; commit only on `isFinal` after user confirmation; ignore Android results with confidence 0.
- `maxAlternatives`: set to 3 to 5 and re-rank against the known supplier/item list (fuzzy match); but Chrome often returns one alternative or low-variance alternatives, so this may add little. Test rather than assume.
- Mic placement: a wired or Bluetooth headset/lapel mic near the mouth materially beats the phone's bottom mic at arm's length in noise (general audio practice, not sourced here); recommend wired headset with in-line button as push-to-talk where possible; browser `getUserMedia` constraints `noiseSuppression`/`echoCancellation` may help but note Web Speech API does not let you choose the audio track (it uses the default mic).
- Language tag: for Indian-accented English use `en-IN`; for Hinglish use `hi-IN` and expect English words to be transcribed in Devanagari or Latin inconsistently, so normalise on the server.

### Gaps
- No source found on measured word error rates for hi-IN or en-IN under 70+ dB ambient noise, or on `maxAlternatives` behaviour in Chrome Android.
- No source on whether Chrome Android honours `maxAlternatives` > 1 for hi-IN.
- Whether Web Speech takes the Bluetooth headset mic automatically on Android Chrome was not verified.

## Q6. Audit and tamper-evidence patterns in SQLite

### Takeaway
Cheap and sufficient for a prototype: an append-only `events` table protected by BEFORE UPDATE/DELETE triggers using `RAISE(ABORT)`, with each row carrying `prev_hash` and `row_hash` (SHA-256 over prev hash plus canonical payload), and a periodic verify job. Tamper-evident rather than tamper-proof: anyone with file access can rewrite the chain unless the head hash is stored outside the DB.

### Cited Findings
- SQLite triggers: `RAISE(ROLLBACK|ABORT|FAIL, msg)` inside a trigger performs the specified conflict handling and terminates the current statement. — [SQLite: CREATE TRIGGER](https://sqlite.org/lang_createtrigger.html)
- Standard append-only pattern: BEFORE UPDATE and BEFORE DELETE triggers each doing `SELECT RAISE(ABORT, ...)`, with application code also avoiding UPDATE/DELETE. — [DEV: event-sourced audit log in PHP and SQLite](https://dev.to/ahmet_gedik778845/building-an-event-sourced-video-moderation-audit-log-in-php-and-sqlite-1e39)
- Open-source example combines deny-update-delete triggers with a per-stream hash chain where row hash covers previous hash, id, sequence number, payload and timestamp, and verification reports the first broken sequence number. — [atomr-persistence-sql worm.rs](https://docs.rs/crate/atomr-persistence-sql/0.10.1/source/src/worm.rs)
- Limits: triggers can be dropped and the DB file edited directly; hash chaining makes tampering visible; storing chain heads periodically (ideally outside the database) speeds verification and strengthens detection. — [AppMaster: tamper-evident audit trails](https://appmaster.io/blog/tamper-evident-audit-trails-postgresql)

### Inferences
- Schema sketch: `events(seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT UNIQUE, entity_id, type, payload_json, actor, device_id, captured_at, received_at, prev_hash, row_hash)`. Compute the hash in Python inside one `BEGIN IMMEDIATE` transaction that reads the last `row_hash`, so concurrent syncs cannot fork the chain. Canonicalise JSON (sorted keys, no whitespace) before hashing.
- Edits and deletes as events (`line_corrected`, `line_voided`) with a reason and actor; the "current state" tables are a projection that can be rebuilt from the log, which also gives a verification check.
- Retain raw voice transcript and `entry_method` in the event payload; this is the key audit trail for disputed quantities.
- Cheap external anchoring: email/WhatsApp or print the daily head hash, or write it to a second file/host. Adds real tamper evidence for little cost.
- Unsourced SQLite specifics to verify: `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=FULL` for the audit DB, and that `AUTOINCREMENT` prevents id reuse.

### Gaps
- Did not find an official SQLite page on hash chaining (none likely exists); design details are from third-party sources.
- Did not verify SQLite WAL/synchronous guidance against sqlite.org in this session.

## Q7. Minimal security basics: PIN/session cookie auth, rate limiting, input validation

### Takeaway
A prototype can use a per-user PIN exchanged for a signed, server-side session cookie, with per-IP and per-user attempt limits and Pydantic validation on every payload. Sources found cover rate-limiting libraries only; cookie flags and PIN lockout design below are my recommendations and need checking against FastAPI/Starlette/OWASP docs.

### Cited Findings
- slowapi wraps the `limits` library for Starlette/FastAPI; endpoints must take a `request` argument or limits are silently not applied; over-limit calls get HTTP 429. — [slowapi docs](https://slowapi.readthedocs.io/); [slowapi GitHub](https://github.com/laurentS/slowapi)
- In-memory rate-limit counters are not shared across workers and reset on restart; Redis storage is the usual remedy. — [DEV: How to rate limit FastAPI in 2026](https://dev.to/zlynv/how-to-rate-limit-fastapi-in-2026-1kbl)
- Example login defaults seen: 5 login attempts per minute (fastapi-fullauth); per-IP limiting alone does not stop per-account guessing or distributed attempts. — [fastapi-fullauth rate limiting](https://mdfarhankc.github.io/fastapi-fullauth/security/rate-limiting/); [DEV: How to rate limit FastAPI in 2026](https://dev.to/zlynv/how-to-rate-limit-fastapi-in-2026-1kbl)

### Inferences (unsourced)
- Auth: a 6-digit numeric PIN has only 10^6 combinations, so pair it with a per-user lockout (for example 5 failures then 15 min lock, stored in SQLite so it survives restarts and works across workers) plus per-IP slowapi limits; hash PINs with scrypt/argon2/bcrypt (Python `hashlib.scrypt` needs no third-party key). Add a long random per-device/user salt.
- Session: on success issue a random 32-byte token (`secrets.token_urlsafe`), store its hash in a `sessions` table with expiry, set cookie `HttpOnly; Secure; SameSite=Lax` (or Strict), long idle expiry suited to shift work (e.g. 12 h), plus a manual revoke. Because offline sync may happen hours later, make the sync endpoint tolerate expired sessions by re-prompting for PIN without losing the outbox.
- CSRF: with SameSite cookies and JSON-only endpoints requiring `Content-Type: application/json`, risk is low; add an `X-Requested-With`/custom header check cheaply.
- Validation: Pydantic models with strict types, max lengths, enums for units, `Field(gt=0, le=...)` bounds on quantities, reject unknown fields (`extra="forbid"`), parameterised SQL only, escape on render (`textContent`, not `innerHTML`) because voice transcripts are untrusted text.
- Supplier data: serve only over HTTPS, no sensitive data in service-worker caches of API responses (cache the shell, not `/api` GETs, or clear caches on logout), per-role access, log access events in the audit chain.

### Gaps
- No source consulted for OWASP/Starlette cookie hardening or Pydantic validation details (the search returned none). The above rests on general practice.
- No source on PIN-specific lockout policy norms.
- Did not research legal/data-protection obligations (e.g. India's DPDP Act) for supplier data; out of scope.
