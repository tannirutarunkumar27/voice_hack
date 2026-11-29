# Can Chrome's Web Speech API (webkitSpeechRecognition) be driven by a pre-recorded audio file, and would that be genuine recognition?

Research date: 2026-11-29. Method caveat: the research container's egress proxy blocked most documentation hosts for direct fetch (developer.mozilla.org, chromium.googlesource.com, groups.google.com, stackoverflow mirrors, learn.microsoft.com, dkarlovi.github.io, maddevs.io all failed to resolve). Most "Cited Findings" below therefore rest on WebSearch result summaries (which quote the underlying pages) rather than full-page reads. Items marked EMPIRICAL are things I ran myself in the container. Anything from my own background knowledge is labelled as such and kept out of Cited Findings.

## 1. Which backend does Chrome's webkitSpeechRecognition use; network / API key / permission requirements; error codes; Playwright/Chromium support

### Takeaway
Desktop Chrome's SpeechRecognition streams the mic audio to a Google cloud speech web service (needs network, user mic permission, and for non-Google-branded Chromium builds a Google API key with speech quota). Chrome has since added an optional on-device mode (processLocally + language packs) but the default is still server-based. Open-source Chromium, Electron and automation builds frequently throw `network` errors because they have no Google API keys.

### Cited Findings
- A Chromium developer said that on desktop Chrome the Speech API implementation (at least the client part) is fully baked into Chrome and hits the Google Speech web service directly; custom/bundled Chromium builds therefore need their own key — [Chromium-dev thread: WebkitSpeechRecognition throws 'network' error in Electron app](https://groups.google.com/a/chromium.org/g/chromium-dev/c/RBZXqc0Zvmc) (as summarised by search results; page itself not fetchable here).
- Another Chromium-discuss reply: Chromium in general does not expose Google API keys; the Electron reporter got it working in 2016 only after supplying their own key via env vars such as GOOGLE_API_KEY, and Chromium's API-keys guidance says it is NOT possible to get additional quota for Chrome's Speech API — [Chromium-dev: Speech Recognition API Key](https://groups.google.com/a/chromium.org/g/chromium-dev/c/5PrGai_wOZU); [Chromium-discuss: Speech Recognition/Voice Typing in chromium](https://groups.google.com/a/chromium.org/g/chromium-discuss/c/HYwQR_423uk).
- A Chromium developer noted webkitSpeechRecognition makes a network request to remote servers including an API key after recording the user's voice, so a `network` error can mean the backend is unreachable, not that the page is wrong — [Chromium-dev thread (Electron)](https://groups.google.com/a/chromium.org/g/chromium-dev/c/RBZXqc0Zvmc).
- Developers calling the speech-api v2 endpoint with their own key have reported 403 "Your client does not have permission"; one thread attributes it to enabling the wrong Google API (old Speech API vs Cloud Speech) — [Chromium-dev: speech-api "Your client does not have permission" issue](https://groups.google.com/a/chromium.org/g/chromium-dev/c/pdDDdYH2Hg4).
- Google's Cobalt codebase (a Chromium-adjacent embedder) states that to use the v1 speech-api you must provide an API key with v1 speech-api quota, and maps network status to its own error type — [Cobalt google_speech_service.cc](https://cobalt.googlesource.com/cobalt/+/HEAD/cobalt/speech/google_speech_service.cc).
- Microsoft Edge (also Chromium) has had repeated field reports of the Web Speech API breaking (e.g. "not working in Edge v147", "stopped working starting with v134"), i.e. dependence on a vendor backend makes it fragile — [Edge Insider: Web Speech API not working in Edge v147](https://techcommunity.microsoft.com/discussions/edgeinsiderdiscussions/web-speech-api-not-working-in-edge-v-147/4514880); [Edge Insider: stopped working from v134](https://techcommunity.microsoft.com/discussions/EdgeInsiderDiscussions/web-speech-api-stopped-working-on-edge-starting-with-v-134/4391156).
- On-device mode: MDN documents `SpeechRecognition.processLocally`, static `SpeechRecognition.available({langs, processLocally})` (with a "downloadable"/"downloading" state) and static `SpeechRecognition.install({langs})`; start() with processLocally=true and a missing pack fails with a `language-not-supported` error — [MDN available()](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/available_static); [MDN install()](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/install_static); [MDN processLocally](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/processLocally).
- A Chromium developer said each on-device language pack is ~60 MB on Windows/Mac/Linux and one instance is shared; after install() the "SODA <lang> Models" component appears at chrome://components (SODA = on-device speech engine) — [chrome-ai-dev-preview-discuss: on-device speech recognition with the Web Speech API](https://groups.google.com/a/chromium.org/g/chrome-ai-dev-preview-discuss/c/Rlyc2uAsFCY); [blink-dev Intent to Ship: On-device Web Speech API](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM/m/TQpe9shjCgAJ); [W3C TAG review #1038](https://tag-github-bot.w3.org/gh/w3ctag/design-reviews/1038).
- Spec error enumeration (WICG Speech API): `no-speech`, `aborted`, `audio-capture`, `network`, `not-allowed`, `service-not-allowed`, `language-not-supported`, `phrases-not-supported` — [WICG Speech API spec](https://wicg.github.io/speech-api) (listed in search results; text not fetched).
- EMPIRICAL (this container, Google Chrome for Testing 158.0.8127.36 at /usr/bin/google-chrome, `--headless=new --no-sandbox`, page served over http://127.0.0.1): `window.SpeechRecognition || window.webkitSpeechRecognition` exists; with default flags `start()` produced `error: not-allowed` immediately (no mic permission/no prompt in headless) then `end`. The network egress to www.google.com/speech-api/ is blocked by the container proxy (HTTP 403 from agent proxy), so `network` could not be reached in the test.
- Playwright-specific: I found no authoritative source stating whether Playwright's bundled Chromium supports SpeechRecognition. Search turned up only the general "network error without API keys" pattern (Electron/Chromium) — see first bullets. A Playwright-focused write-up exists ("Testing speech recognition with Playwright", https://dkarlovi.github.io/testing-speech-recognition) but I could not fetch it, so I cannot say what it concludes.

### Inferences
- Playwright/Puppeteer "Chromium" (open-source builds, and Chrome for Testing) are the same class as bare Chromium/Electron: expect `network` (or `service-not-allowed`) rather than results, unless the build carries Google API keys. Branded Google Chrome (`channel: 'chrome'` in Playwright) is the build most likely to reach the service. This is an inference from the Electron/Chromium reports, not a documented Playwright statement.
- If the demo machine is a normal consumer laptop with real Google Chrome, network + mic permission are the only prerequisites; no developer key is needed.
- A demo must tolerate transient `network`/vendor-side failures (Edge threads show this class of breakage); have a fallback.

### Gaps
- No primary-source documentation (Chromium docs/bug tracker) fetched for the current default backend endpoint in Chrome 158; the "Google speech web service" claim rests on Chromium-dev posts of mixed age (2014-2016 for the key discussions). Whether the endpoint/protocol changed by late 2026 is unverified.
- Exact conditions that yield `service-not-allowed` vs `network` vs `not-allowed` in Chrome were not confirmed from Chromium source (source host blocked).
- Whether Playwright's bundled Chromium (as opposed to Chrome for Testing / Chrome stable) can reach the service was not verified.
- Chrome version in which on-device Web Speech shipped was not confirmed (search snippets did not state it).

## 2. --use-fake-device-for-media-stream and --use-file-for-fake-audio-capture: do they feed SpeechRecognition?

### Takeaway
The flags reliably feed `getUserMedia`, but there is direct evidence (a Stack Overflow report plus my own container test) that webkitSpeechRecognition does NOT consume the fake device: it uses its own audio-capture path and either grabs the real mic or fails with `audio-capture`. Do not plan the demo around these flags for SpeechRecognition.

### Cited Findings
- A 2014 Chromium patch added `--use-file-for-fake-audio-capture`, analogous to `--use-file-for-fake-video-capture`, to play a file on the fake device instead of the default beep — [Chromium Code Reviews 734993002](https://codereview.chromium.org/734993002).
- Usage guides: the flag is combined with `--use-fake-device-for-media-stream` and `--use-fake-ui-for-media-stream`; the file loops by default, and `%noloop` appended to the path plays it once; a Stack Overflow answer states it will not work with a URL, must be a local file — [Mad Devs: Testing web apps with speech and image recognition](https://maddevs.io/writeups/testing-web-apps-with-speech-and-image-recognition/); [QA Wolf web audio injection](https://docs.qawolf.com/qawolf/web-audio-injection); [SO: pass audio from file to chrome using selenium](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/48825633/pass-audio-from-file-to-chrome-using-selenium). (Snippets only; the WAV-format/sample-rate requirements were not confirmed from a fetched page.)
- A Stack Overflow question reports that with webkitSpeechRecognition the browser "doesn't use the fake audio device but instead the actual microphone"; no accepted answer resolving it was found; another thread says a virtual mic worked but was hacky — [SO: running html5 webkitspeechrecognition api programmatically](https://kaweah.freedombox.rocks/kiwix/content/stackoverflow.com_en_all_2023-11/questions/28245980/running-html5-webkitspeechrecognition-api-programmatically); [SO: webkit speech recognition on audio file](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/29709910/webkit-speech-recognition-on-audio-file).
- The Web Speech spec/Chromium work added an `audioTrack` (MediaStreamTrack) input: a 2014 Chromium review added `webkitSpeechRecognition.audioTrack` (null = default implementation using the browser's audio input device), and WPT has a manual test "SpeechRecognition-mediaStreamTrack-manual.https.html" — [Chromium Code Reviews 448163003](https://codereview.chromium.org/448163003); [WPT SpeechRecognition-mediaStreamTrack manual test](https://chromium.googlesource.com/external/w3c/web-platform-tests/+/refs/heads/DOMParser-interface/speech-api/SpeechRecognition-mediaStreamTrack-manual.https.html). Microsoft's Edge docs describe a speech option to use an audio/video file or MediaStreamTrack as source — [Edge speech recognition API docs](https://learn.microsoft.com/en-us/microsoft-edge/web-platform/speech-recognition-api) (Edge-specific; not fetched).
- Chromium ships a `FakeSpeechRecognizer` (chrome/browser/speech/fake_speech_recognizer.{h,cc}) — a test double that bypasses the real recogniser, i.e. Chromium's own tests do not exercise real recognition with files — [fake_speech_recognizer.h](https://chromium.googlesource.com/chromium/src.git/+/main/chrome/browser/speech/fake_speech_recognizer.h).
- EMPIRICAL (this container, Chrome for Testing 158, `--headless=new`, no audio hardware/PulseAudio present; also repeated with `--headless=old`): with `--use-fake-device-for-media-stream --use-fake-ui-for-media-stream` (with and without `--use-file-for-fake-audio-capture=<16 kHz mono WAV>`), `navigator.mediaDevices.getUserMedia({audio:true})` SUCCEEDED (track label "Fake Default Audio Input") but, in the same page, `webkitSpeechRecognition.start()` fired `start` then immediately `error: audio-capture` then `end`, never reaching `audiostart`. So SpeechRecognition did not use the fake device. Caveat: the box has no real audio input, so `audio-capture` may be "no input device found"; on a laptop with a real mic the SO report suggests it would instead record from the real mic. Either way the file was not used.

### Inferences
- Both observations agree: fake-media-stream flags are scoped to MediaStream capture; Chrome's SpeechRecognition runs its own capture in the browser process. Therefore the flags are only useful if the demo page uses getUserMedia plus its own recogniser (e.g. a WASM Whisper), not Chrome's Web Speech.
- Puppeteer/Playwright "speech tests" that work on `--use-file-for-fake-audio-capture` are most likely testing getUserMedia consumers or stubbing SpeechRecognition (mock `window.webkitSpeechRecognition`), not driving the real engine. I did not find any confirmed report of the real Chrome engine transcribing a file via these flags.

### Gaps
- Could not fetch the dkarlovi Playwright article or Mad Devs write-up, so I cannot confirm whether either shows a working real-engine test.
- WAV requirements (sample rate, channels, bit depth) for the flag are not confirmed from a primary source; my test used 16 kHz mono 16-bit PCM and it was accepted by getUserMedia (no evidence of the audio content flowing was captured).
- Behaviour on a machine with a real mic plus the flags (does SR silently use the real mic?) was not tested.

## 3. Desktop alternatives: virtual audio cable / loopback; virtual mic compatibility; echo and volume

### Takeaway
Routing playback into a virtual input device is the only route that demonstrably drives Chrome's real Web Speech engine, because the OS presents the cable as a normal microphone. Make that cable the system/Chrome default input.

### Cited Findings
- A Stack Overflow thread on webkitSpeechRecognition notes that a virtual mic worked where the fake-audio flag did not, though described as hacky for automation — [SO: running html5 webkitspeechrecognition api programmatically](https://kaweah.freedombox.rocks/kiwix/content/stackoverflow.com_en_all_2023-11/questions/28245980/running-html5-webkitspeechrecognition-api-programmatically).
- Virtual Audio Cable creates virtual (non-hardware) audio devices; you route a file player's output to the cable and the consuming app reads the cable as its input — [Virtual Audio Cable (Wikipedia)](https://en.wikipedia.org/wiki/Virtual_Audio_Cable); [VAC "place and role"](https://vac.muzychenko.net/en/articles/place_and_role/).
- A forum user reported Windows "Stereo Mix" does not do for feeding a file into a virtual recording device; they used foobar2000 + virtual audio cable instead — [Tom's Guide thread](https://forums.tomsguide.com/threads/does-a-program-like-this-exist.309687/).
- Sauce Labs offers a commercial "audio injection (speech-to-text)" feature for mobile testing, evidence that audio injection into real apps is the standard industry approach — [Sauce Labs audio injection](https://docs.saucelabs.com/mobile-apps/features/audio-injection/).
- A Chrome extension "Audio Cable" claims to create a selectable virtual mic mixing real mic and clips; no evidence it works with webkitSpeechRecognition — [Chrome Web Store: Audio Cable](https://chromewebstore.google.com/detail/audio-cable/fmcjiehgcbkccmllmbcdjiadnggfhhap).

### Inferences (my own background knowledge, not sourced; verify before relying)
- Windows: VB-Audio Virtual Cable ("CABLE Input" is the playback target, "CABLE Output" the recording device). Set CABLE Output as default recording device (and in chrome://settings/content/microphone), play the WAV with any player to "CABLE Input". macOS: BlackHole (2ch) as virtual mic; Loopback (paid) for routing. Linux: `pactl load-module module-null-sink sink_name=vmic` then play with `paplay --device=vmic file.wav` and record from `vmic.monitor` (set as default source or select in Chrome); PipeWire supports the same via pipewire-pulse.
- Chrome's Web Speech path takes the system default input device (there is no device picker in the SR API), so the cable must be the default input — consistent with the unconfirmed point in the search summary that Chrome may ignore a non-default device.
- Digital loopback avoids room echo and noise, which should give better recognition than speakers-to-mic. Keep level moderate (no clipping; roughly -12 to -6 dBFS peak) and disable the mic's AGC/noise suppression artefacts if the OS applies them.
- Pitfall: Chrome SR stops on silence (`no-speech` after ~ several seconds without speech); start playback right after `onstart`/`onaudiostart` and put no long leading silence in the file.

### Gaps
- No source found that explicitly confirms "Chrome SpeechRecognition works with VB-Cable/BlackHole/PulseAudio null sink"; the support is the single SO remark plus general OS behaviour. Test before the demo.
- Echo/volume specifics are unsourced engineering judgement.

## 4. Practical: laptop speakers into the laptop mic vs. virtual cable

### Takeaway
Speaker-to-mic acoustic playback in a quiet room will generally still drive real recognition (the mic hears real speech), and it is visually honest on camera, but it is lower fidelity than a cable and sensitive to level and AEC; a virtual cable is cleaner. No source benchmarks this.

### Cited Findings
- I found no source that measures recognition accuracy for acoustically replayed audio versus direct line-in/virtual cable for Chrome's Web Speech API. The only related sourced points are that the fake-device flags do not reach SR (section 2) and that a virtual mic worked in one SO report (section 3).

### Inferences (background knowledge, unverified)
- Laptop mics often apply acoustic echo cancellation / noise suppression in the OS driver or Chrome's getUserMedia-style processing; speaker playback can be partly suppressed if something is also using the speakers (a call, a screen recording playing system audio). Use a separate player, moderate volume, mic 20-30 cm from the speaker, quiet room, and check the input level meter before recording.
- Acoustic replay is arguably the most transparent method on screen (the viewer hears the recording and sees the transcript appear), at the price of added noise/room colouration and possibly the video's own audio capturing both playback and mic.

### Gaps
- No empirical accuracy numbers; needs a rehearsal with the actual voice file and laptop.

## 5. Languages: hi-IN, en-IN, Hinglish and Hindi numbers; Devanagari vs Roman; continuous mode on Android Chrome

### Takeaway
SR takes exactly one BCP-47 `lang` (no auto-detect, no true code-switching); hi-IN returns Devanagari, en-IN returns Roman. Hinglish and spoken Hindi numbers are the risky cases and I found no published Web Speech accuracy figures. Android Chrome has a documented duplicate-result quirk in continuous mode.

### Cited Findings
- The Web Speech API supports 100+ languages but does not auto-detect; you must set `recognition.lang` yourself — [DEV Community: Building a browser-based voice-to-text app with the Web Speech API](https://dev.to/digitalwareshub/building-a-browser-based-voice-to-text-app-with-the-web-speech-api-2ni4) (secondary source).
- For Google's Cloud STT (not the browser API), setting Hindi gives Devanagari output and may handle English segments poorly; Google's historical advice for code-switching is to list both hi-IN and en-IN; Hindi words appear in Devanagari, Roman or mixed script depending on user and platform, which is the core Hinglish problem — [Deepgram: Hinglish voice AI speech recognition](https://deepgram.com/blog/hinglish-voice-ai-speech-recognition); [Convert Audio to Text: Hindi transcription code switching](https://convertaudiototext.com/blog/hindi-transcription-code-switching). (Vendor material about other engines; does not measure Chrome's Web Speech.)
- A HackerNoon write-up on testing Android's on-device recognition with Hindi-English code-switching exists but reports no accuracy numbers in the search summary — [HackerNoon](https://hackernoon.com/testing-androids-on-device-speech-recognition-with-hindi-english-code-switching).
- Android Chrome duplicate-phrase issue: on Android each phrase can come back twice (final result delivered twice); one commenter found interim results flagged `isFinal` on Android with confidence 0, and filtering zero-confidence results removes the duplicates — [SO: speech recognition api duplicated phrases on android](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/35112561/speech-recognition-api-duplicated-phrases-on-android).
- On Android Chrome `continuous` did not behave as on desktop in react-speech-recognition; maintainers' workaround is auto-restart in `onend`; related reports describe restart loops in `onend` going into endless loops and `isFinal` not returned when continuous=true on some Chrome builds — [react-speech-recognition issue: does not work in Chrome for mobile](https://lightrun.com/answers/jamesbrill-react-speech-recognition-react-speech-recognition-does-not-work-in-chrome-for-mobile); [W3C public-speech-api mailing list 2018Feb](https://lists.w3.org/Archives/Public/public-speech-api/2018Feb/0001.html); [wicg/speech-api issue 91](https://github.com/wicg/speech-api/issues/91).
- I found no source measuring Web Speech accuracy on Hindi numbers, Hinglish, hi-IN or en-IN; a vendor (Reverie) merely asserts numbers matter — [Reverie](https://reverieinc.com/?p=1287721).

### Inferences
- Pick one language per take: hi-IN for Devanagari-script Hindi (numbers may arrive as Devanagari words or as digits, unpredictable), en-IN if the speaker mostly speaks English with Indian accent; en-IN will transliterate Hindi words phonetically in Roman and may misrecognise them. Because the engine is server-side and non-deterministic, run the exact recording several times and show the take that was real, not edited.
- For a demo on Android Chrome, dedupe on (transcript, resultIndex) and/or ignore confidence 0 items; prefer `continuous=false` with restart.

### Gaps
- No quantitative accuracy for Hindi numbers/Hinglish on Chrome Web Speech; must be measured empirically.
- Whether the Android duplicate bug persists in Chrome of late 2026 is unverified (sources are older; SO question is ~2016).

## 6. Honesty / disclosure

### Takeaway
Yes: if the audio is genuinely a human voice and the transcript comes from Chrome's real recogniser, the recognition result is genuine recognition of that voice. What would be dishonest is presenting it as live speech, or mocking the recogniser. The disclosure should say "pre-recorded audio played into a real microphone/virtual mic".

### Cited Findings
- Industry precedent for playing recordings into real recognisers for testing: Sauce Labs' audio injection feature feeds a pre-recorded file into a real app's speech-to-text — [Sauce Labs audio injection](https://docs.saucelabs.com/mobile-apps/features/audio-injection/); QA Wolf's web audio injection documents the same for browser tests — [QA Wolf](https://docs.qawolf.com/qawolf/web-audio-injection).
- Chromium's own `FakeSpeechRecognizer` is a test double, i.e. a recogniser that does not recognise — [fake_speech_recognizer.h](https://chromium.googlesource.com/chromium/src.git/+/main/chrome/browser/speech/fake_speech_recognizer.h) — the thing to avoid in a demo that claims real recognition.

### Inferences
- Genuine: real speech audio -> real OS mic path -> real Google/Chrome recogniser -> transcript. The recognition is real; the "liveness" is not. Disclose "recorded voice, played back; recogniser live".
- Pitfalls: (a) stubbing `window.webkitSpeechRecognition` or injecting transcript strings (not recognition); (b) using flags that bypass SR then showing a transcript produced elsewhere; (c) editing/cherry-picking a take without saying so (results vary run to run); (d) implying a particular live speaker said it at that moment; (e) claiming on-device privacy when Chrome sends audio to Google by default (cloud unless processLocally is used); (f) the recording must be of a consenting real human, and a synthetic/TTS voice must not be passed off as a human recording (consent and disclosure for cloned voices is a separate matter, outside this scope).

### Gaps
- No authoritative guidance (e.g., platform or advertising rules) on disclosure wording was researched; this is reasoning, not sourced.

## 7. Alternative real recognisers offline in the container (Whisper, Vosk, Hindi) and feasibility of model downloads

### Takeaway
In this research container (same proxy rules presumably apply to the caller's), PyPI works, and GitHub *release assets* download fine, but Hugging Face, alphacephei.com (Vosk models), and openaipublic (Whisper .pt) are blocked, and github.com repo pages/API are blocked unless the repo is attached with add_repo. The one verified route to a Hindi-capable real recogniser is multilingual Whisper (tiny/base/small/medium) packaged as sherpa-onnx tarballs on GitHub releases + `sherpa-onnx` from PyPI.

### Cited Findings (all EMPIRICAL, run from the container on 2026-11-29 via curl range requests; no external source needed but URLs given)
- Reachable: `https://pypi.org/pypi/<pkg>/json` (200) for sherpa-onnx (2.0.3, 74 files), faster-whisper, openai-whisper, pywhispercpp (1.5.1, manylinux wheels ~4.7 MB, bundles whisper.cpp engine, not models), vosk (0.3.45, manylinux x86_64 wheel 7.2 MB; wheels contain the lib only), ctranslate2, onnxruntime, SpeechRecognition, pocketsphinx. `https://raw.githubusercontent.com/...` (206) and `https://registry.npmjs.org/...` (206) also work.
- GitHub release assets download (HTTP 302 -> release-assets.githubusercontent.com, then 206): e.g. `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-tiny.tar.bz2` = 116,204,861 bytes; `...-whisper-base.tar.bz2` = 207,557,382; `...-whisper-small.tar.bz2` = 639,387,718; `...-whisper-medium.tar.bz2` = 1,931,372,882. Also `https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-linux-x86_64-0.3.45.zip` (library only) resolved. These are multilingual Whisper exports (the non-".en" names), so they cover Hindi; I did not run transcription (no Hindi test audio available and I did not install the package).
- Blocked: huggingface.co (faster-whisper/Systran model.bin) and hf-mirror.com (no connection), alphacephei.com (`vosk-model-small-hi-0.22.zip` etc.), openaipublic.azureedge.net (openai-whisper's .pt checkpoints), developer.chrome.com, MDN, StackOverflow, chromium.googlesource.com. `github.com/ggml-org/whisper.cpp` repo page returned 403 "GitHub access to this repository is not enabled for this session" (needs add_repo); a guessed whisper.cpp release asset URL returned 404 (wrong guess; unverified whether whisper.cpp publishes model binaries as releases, I believe its models live on Hugging Face).
- `www.google.com/speech-api/v2/recognize` (the classic Chrome speech endpoint) is blocked by the proxy (403), so Chrome's real recogniser cannot work from this container at all, regardless of flags. accounts.google.com returns 302 (reachable) but that is unrelated to speech.
- No PyPI package found bundling a Vosk Hindi model (`vosk-hindi` 404; `whisper-tiny` 404); `faster-whisper-models` 404. Vosk's models are distributed from alphacephei.com (blocked here); faster-whisper pulls from Hugging Face (blocked).
- Local tooling: ffmpeg and Google Chrome for Testing 158 present in the container; node 22; Python 3.13; no playwright/puppeteer, no PulseAudio/espeak.

### Inferences
- Recommended offline path if Google is unreachable: `pip install sherpa-onnx` (or, for convenience, sherpa-onnx's Python Whisper recogniser) + download `sherpa-onnx-whisper-small.tar.bz2` (640 MB; base at 208 MB is a lighter option, tiny is likely too weak for Hindi) from GitHub releases; set language `hi`/`en` (task "transcribe"). Hindi quality: Whisper small/medium Hindi is usable but below large models; Hinglish output script is unpredictable (use language hint and consider forcing task=transcribe). I have no measured WER figure in this research.
- This gives genuine speech-to-text on the recorded voice, but it is Whisper, not Chrome's engine - the demo must label it so.
- Chrome's on-device recogniser (SODA language packs) would also avoid the cloud, but packs download from Google component servers (redirector.gvt1.com was blocked by the proxy during my runs), so it is probably not installable in this container.

### Gaps
- Did not install/run sherpa-onnx or transcribe anything, so end-to-end feasibility and Hindi quality are unverified.
- Did not check whether other GitHub-release-hosted Hindi models exist (e.g. AI4Bharat IndicWhisper repo page 403'd; Vosk Hindi model only seen on alphacephei.com per my background knowledge, unverified here).
- Whether the caller's container has identical egress rules to mine is unknown.
