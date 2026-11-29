# Recording, cleaning and captioning a human Hindi/English narration for a short demo video

Research date: 2026-11-29. Environment: Claude Code cloud container (4 CPU, 15 GB RAM, ffmpeg 6.1.1 with libass 0.17.1 + HarfBuzz + arnndn). Network: PyPI, raw.githubusercontent.com and GitHub *release downloads* reachable; huggingface.co, openaipublic.azureedge.net, ffmpeg.org, support.google.com, youtube.com, shure.com, netflix, techsmith blocked (WebFetch/curl fail) so several "official page" claims come only from web-search result summaries and are flagged as such.

Evidence labels used below: "search summary" = taken from a WebSearch result summary, page itself not fetched; "container test" = I ran it in this session (no URL exists, treat as my own observation).

---

## 1. Recording clear Hindi/English narration on a phone or laptop (15-minute method)

### Takeaway
The biggest wins are (a) a quiet small soft room, (b) a mic 10-25 cm from the mouth, (c) AGC off / steady distance, (d) recording in short sections and (e) a 10-second test recording played back on headphones. Wired earphones with an inline mic held near the mouth are a legitimate, cheap upgrade over a phone mic across a desk, but the evidence is mostly anecdotal and phone-model dependent, so test both and compare.

### Cited Findings
- Mic distance: Film Threat says stay about 6-10 inches (15-25 cm) from the mic; closer causes proximity effect (boomy bass) — [Film Threat via search summary](https://filmthreat.com/features/how-to-record-voiceover-at-home-indie-filmmakers-acoustic-guide/)
- B&H says experiment between "half a fist and two fists" from the mic while monitoring on headphones — [B&H Explora](https://www.bhphotovideo.com/explora/pro-audio/tips-and-solutions/5-tips-and-tricks-for-voice-over-production-at-home) (search summary)
- Sweetwater: put the pop filter 4-6 inches from the mic so it acts as a visual distance cue (for a phone: use a fist-width from mouth as the cue) — [Sweetwater inSync](https://www.sweetwater.com/insync/11-tips-better-voice-recording/) (search summary)
- Room: deaden reflections with blankets, carpet, heavy drapes; recording in a closet with blankets over the doors and aiming into clothes is a standard DIY trick; a pillow/duvet behind the mic helps — [Shure: six keys to better audio](https://www.shure.com/en-EU/insights/six-keys-to-better-audio-for-home-recording-and-podcasting) (search summary). Film Threat notes moving blankets work at low cost but stacked blankets in corners do little for bass — [Film Threat](https://filmthreat.com/features/how-to-record-voiceover-at-home-indie-filmmakers-acoustic-guide/) (search summary)
- Record somewhere as quiet as possible; check household noise; keep position steady because distance changes alter levels that are hard to fix later; turn Automatic Gain Control (AGC) off and set gain manually where the app allows — [Shure](https://www.shure.com/en-EU/insights/six-keys-to-better-audio-for-home-recording-and-podcasting) (search summary)
- Phone mic: fine close up in a quiet room; gets worse as distance grows (quieter voice, more echo/background). One blog claims a ~6 dB loss per inch of distance from capsule, flagged by the search summary as a blog claim without a clear test — [Elgato: record better audio on your phone](https://www.elgato.com/explorer/products/wave/how-to-record-better-audio-on-your-phone/) (search summary)
- Wired earbuds: hold the inline mic close to the mouth; a personal blog suggests 15-25 cm, mic edge pointing at you; its claim that wired earbuds beat AirPods while walking is self-reported/anecdotal — search summary of [Elgato](https://www.elgato.com/explorer/products/wave/how-to-record-better-audio-on-your-phone/) and a personal blog (not independently verified)
- Which mic is used depends on phone and app: Xiaomi says on iPhone the earbud mic is used for audio recording and the phone mic for video; Android brands differ. Their test: record with earbuds from 3-5 m away; if sound is still clear, the earbud mic was used — [Xiaomi support KA-235494](https://www.mi.com/my/support/faq/details/KA-235494) (search summary)
- Keep fingers and tripod clamps away from mic openings — [Elgato](https://www.elgato.com/explorer/products/wave/how-to-record-better-audio-on-your-phone/) (search summary)
- Bluetooth/AirPods-style wireless earbuds are generally not recommended for recording: one source lists a wired microphone as better for stationary setups — same Elgato page (search summary); I found no solid measured comparison.
- Pacing: TechSmith lists four elements of good narration — clear audio, steady pacing, natural tone, clear pronunciation; pausing is part of pacing; nerves cause rushing, over-deliberate pacing sounds stilted — [TechSmith voice-over guide](https://www.techsmith.com/blog/how-to-do-voice-over-like-a-pro-the-complete-guide-2/) (search summary)
- Script handling: mark emphasis/pauses on the script and do a few cold reads; read at several speeds and mark the natural one; split the script into short sections, record each and play back; if you stumble, pause, back up a line and continue; add short fades/crossfades at joins to avoid clicks — [TechSmith](https://www.techsmith.com/blog/how-to-do-voice-over-like-a-pro-the-complete-guide-2/) (search summary)
- Noise level for a live voice-input demo: I found no authoritative threshold. The audio-engineering sources above all say "as quiet as possible"; none give a dB figure for "fine". 

### Inferences
- Practical 15-minute recipe for a non-expert (synthesised from the sources above, not a single source):
  1. Pick the smallest room with soft stuff (bedroom with bed/curtains/wardrobe; sit in front of clothes or put a duvet/pillows behind and beside the mic). Avoid bathrooms, kitchens, bare-wall study rooms. Switch off fan/AC/fridge-adjacent noise for the take; close windows; phone on airplane/DND.
  2. Mic: wired earphone mic held ~10-15 cm from the mouth, slightly below/off-axis from the lips (reduces plosives), OR phone mic ~15-20 cm; do not talk straight into the bottom mic hole at 2 cm. Record a 10 s test ("Bhaiya, do kilo aata... two kilos of flour please"), play on headphones: listen for hiss, room echo, "p/b" pops, clipping (distorted loud syllables). Re-record if any.
  3. Laptop: use external wired headset mic if available; otherwise built-in mic with the laptop pushed to ~20 cm and typed keys avoided (record narration separately from screen capture, do not type while talking).
  4. Record 3-4 short sections (not one take), leaving ~1 s of silence at start/end of each — that silence gives you room tone for noise profiling and easy cuts.
  5. Read slower than conversation, in the "shopkeeper/customer" voice the app expects; stress key nouns; breathe at commas.
- For the app's *live voice input* segment, do it honestly: a little ambient noise (fan, distant street) is realistic and fine as long as the speech is clearly above it by ear; steady low-level noise is far less harmful than echo or intermittent loud sounds. This is my judgement; no cited threshold exists. A defensible rule of thumb: if you can understand every word on phone speaker at normal volume, the demo is fair. Say in the narration/caption that the room is noisy rather than hiding it.
- Keep the app-voice-input audio and the narration on separate tracks if possible (narrate over the silent screen recording afterwards; let the real live-voice moments play from the screen recording's own audio, ducked).

### Gaps
- No peer-reviewed or manufacturer test comparing wired-earphone mic vs phone bottom mic quality in Indian-language speech; only anecdotes.
- Official Shure/TechSmith/B&H pages could not be fetched (hosts blocked); quotes are from search summaries and should be re-checked.
- No Hindi/Hinglish-specific delivery guidance from audio-engineering sources was found (see section 5 for reasoning).

---

## 2. Cleaning up recorded speech with ffmpeg and neural denoisers

### Takeaway
A light chain — highpass ~80-100 Hz, optionally one gentle denoiser (RNNoise via `arnndn` is the best built-in option, with `mix` to keep it subtle), then two-pass `loudnorm` to about -16 LUFS — is realistic and works in this container. Heavy denoising on a speech recording that is already reasonably clean makes voices watery/robotic; fix the room instead and denoise less.

### Cited Findings
- `arnndn`: "Reduce noise from speech using Recurrent Neural Networks"; requires a `model` file; `mix` runs -1 to 1 (default 1), and negative values keep the removed noise so you can hear what was taken out (set -1 to audition) — [FFmpeg filters.texi (arnndn)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- RNNoise model files for arnndn are downloadable from GregorR's repo; the README maps models by expected signal vs noise (e.g. beguiling-drafter = "Recording" noise / "Voice" signal; somnolent-hogwash = recording noise / speech; "orig" = general noise / speech) and says names are not meaningful — [GregorR/rnnoise-models README](https://raw.githubusercontent.com/GregorR/rnnoise-models/master/README.md). Direct file URL that downloaded OK from the container (HTTP 200, ~300 KB): `https://raw.githubusercontent.com/GregorR/rnnoise-models/master/beguiling-drafter-2018-08-30/bd.rnnn` (container test)
- `afftdn`: FFT denoiser; `noise_reduction` (nr) 0.01-97 dB, default 12; `noise_floor` (nf) -80 to -20 dB, default -50; noise types white/vinyl/shellac/custom — [FFmpeg filters.texi (afftdn)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- `anlmdn`: non-local-means broadband noise reducer; `strength` default 0.00001 (range 0.00001-10000), `patch` 1-100 ms default 2, `research` 2-300 ms default 6; output modes i/o/n (pass input / filtered / only noise) — [FFmpeg filters.texi (anlmdn)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- `loudnorm`: EBU R128; defaults I=-24 LUFS, LRA=7, TP=-2; supports single-pass and two-pass (pass measured_I/LRA/TP/thresh and `linear=true`); `print_format=json` prints measurements; dynamic mode upsamples to 192 kHz so set output rate with `-ar`/`aresample`; `dual_mono=true` for mono files meant for stereo playback — [FFmpeg filters.texi (loudnorm)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- DeepFilterNet: PyPI `deepfilternet` 0.5.6 is only a ~113 KB wheel (no model weights inside) — [PyPI JSON](https://pypi.org/pypi/deepfilternet/json). Model archive `DeepFilterNet3.zip` (~8 MB) downloaded OK from `https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip`, and a prebuilt Linux `deep-filter` binary (~36 MB) from the GitHub release `v0.5.6` (HTTP 200) (container test; not executed)
- `noisereduce` 3.0.3 (spectral gating, no model download) and `pyrnnoise` 0.4.6 (~13 MB wheels incl. native lib) are on PyPI — [noisereduce](https://pypi.org/pypi/noisereduce/json), [pyrnnoise](https://pypi.org/pypi/pyrnnoise/json)
- Container test: chain `highpass=f=80,arnndn=m=bd.rnnn,loudnorm=I=-16:TP=-1.5:LRA=11` ran successfully on a synthetic tone+pink-noise file; `afftdn=nr=12:nf=-40,anlmdn=s=0.0001` ran at ~11x real time. Two-pass loudnorm measure with `print_format=json` worked. (Synthetic audio only: I had no real speech, so I cannot comment on perceived quality.)

### Inferences
- Recommended order and values (conservative):
  `ffmpeg -i raw.wav -af "highpass=f=90,arnndn=m=bd.rnnn:mix=0.7,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 1 clean.wav` — then listen. If it sounds watery, lower `mix` (0.5) or drop denoising. Use `mix=-1` once to hear what is being removed; if it contains consonants/breath of the voice, it is too aggressive.
- Do not stack afftdn + anlmdn + arnndn; pick one. `afftdn=nr=8:nf=-45` is the gentler non-neural choice for steady fan hiss. `anlmdn` is slow-ish and often unnecessary for speech.
- Two-pass loudnorm is better for a single narration clip (consistent, no pumping): run pass 1 with `print_format=json`, then pass 2 with the measured values and `linear=true`. -16 LUFS integrated, TP -1.5 dB is a common online-video target (convention; I did not verify against a primary YouTube/judging-platform spec here).
- DeepFilterNet gives noticeably more natural results than RNNoise for noisy rooms in general reputation, but I did not run it; for a quiet-room narration the extra install effort is probably not worth it. It is reachable from the container only via GitHub raw/release routes (not Hugging Face).
- "Realistic": denoisers can reduce steady hiss/hum/fan; they cannot remove echo/reverb or other voices well; they cannot fix clipping. Fix those at recording time.

### Gaps
- No listening test on real Hindi/English speech was possible (no recorded speech in the container). Perceived-quality claims are not verified.
- ffmpeg.org docs were unreachable; I used the FFmpeg source tree's filters.texi on raw.githubusercontent.com (same content as the official docs, but matched to master, not necessarily the container's 6.1.1).
- DeepFilterNet/`deep-filter` was not executed; licence and CLI flags not checked.

---

## 3. Captioning real speech (YouTube, Whisper family, VideoDB) and burning subtitles in

### Takeaway
Best offline-capable path from this container: transcribe on the user's own machine (or via YouTube) because Whisper weights on Hugging Face are blocked here; if it must run in the container, the only verified weight source is GitHub-hosted sherpa-onnx Whisper packages. For a 3-minute demo the most reliable approach is: auto-transcribe, then hand-correct a short SRT (the script is known), and burn it in with ffmpeg's `subtitles` filter using Noto Sans Devanagari for Hindi lines.

### Cited Findings
**YouTube auto-captions**
- YouTube's help page lists Hindi among auto-caption languages (list: Arabic, Dutch, English, French, German, Hebrew, Hindi, Indonesian, Italian, Japanese, Korean, Portuguese, Russian, Spanish, Turkish, Ukrainian, Vietnamese); a differing version of the page exists, so verify the current list — [YouTube Help: automatic captioning](https://support.google.com/youtube/answer/6373554) (search summary)
- YouTube says to always review and edit auto-captions; editing is done in YouTube Studio > Subtitles > language > edit text/timing > Publish; download via Subtitles > Options > "Download subtitles" — [YouTube Help](https://support.google.com/youtube/answer/6373554) and [edit/remove captions](https://support.google.com/youtube/answer/2734705) (search summary); I did not confirm .srt is the default download format.
- A YouTube-transcript connector available in this session (Video_Transcriber) "transcribes the speech of public YouTube videos from their audio, so it also works for videos without captions"; up to 10 minutes per call — connector instructions in this session (no public URL). Whether an *unlisted* video works was not tested.

**Whisper family: model sizes and speed**
- openai/whisper multilingual models: tiny 39M (~1 GB VRAM, ~10x), base 74M (~1 GB, ~7x), small 244M (~2 GB, ~4x), medium 769M (~5 GB, ~2x), large 1550M (~10 GB, 1x), turbo 809M (~6 GB, ~8x). The README gives no Hindi WER and no download host; `.en` models are English-only; turbo is not trained for translation — [openai/whisper](https://github.com/openai/whisper)
- faster-whisper README benchmark, small model on CPU (i7-12700K, 8 threads, beam 5) for **13 minutes** of audio: openai/whisper fp32 6m58s; whisper.cpp fp32 2m05s; faster-whisper fp32 2m37s, int8 1m42s; batched (batch_size=8) fp32 1m06s, int8 51s. Large-v2 on GPU: faster-whisper fp16 1m03s — [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- faster-whisper `pip install faster-whisper` (1.2.1 on PyPI, container test); named sizes auto-download CTranslate2 models **from the Hugging Face Hub**; a local converted model directory can be loaded instead — [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- whisper.cpp: models hosted at `huggingface.co/ggerganov/whisper.cpp`; disk/memory: tiny 75 MiB/~273 MB, base 142 MiB/~388 MB, small 466 MiB/~852 MB, medium 1.5 GiB/~2.1 GB, large 2.9 GiB/~3.9 GB; input must be 16-bit 16 kHz WAV (`ffmpeg -i in -ar 16000 -ac 1 -c:a pcm_s16le out.wav`); `-ml` sets segment length; its README does not mention `-osrt` or a language flag (check `-h`) — [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp)
- Container reachability test: huggingface.co and openaipublic.azureedge.net returned CONNECT 403; hf-mirror.com, modelscope.cn, alphacephei.com (Vosk) did not connect. GitHub *release download* URLs work: `https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-<size>.tar.bz2` returned HTTP 200 with sizes: tiny 116 MB, base 207 MB, small 639 MB, turbo 564 MB, large-v3 1.07 GB, medium 1.93 GB (container test, `curl -I`). The `sherpa-onnx` Python wheel is on PyPI (container test). I did **not** run any of these, so Hindi quality, timestamp/SRT output and speed through sherpa-onnx are unverified. api.github.com and github.com HTML pages are refused in this session.
- PyPI `pywhispercpp` 1.5.1 downloads fine, but model files it fetches live on Hugging Face (blocked) — [PyPI](https://pypi.org/project/pywhispercpp/) (container test for the wheel; the HF dependency is from whisper.cpp README above)

**Hindi / Hinglish accuracy**
- No clean independent Whisper-large-v3 Hindi WER figure found. Reported numbers range widely (~27% to ~39% WER depending on dataset/normalisation): ElevenLabs' marketing page lists Whisper Large v3 at 33.3% on Hindi FLEURS (vendor, treat with caution) — [ElevenLabs](https://elevenlabs.io/speech-to-text/hindi); the BuzzASR card reports Whisper-large-v3 zero-shot Hindi CER of 9.28% (FLEURS) and 12.52% (Common Voice) — [BuzzASR on HF](https://huggingface.co/BuzzASR/hindi); an Emilia2 paper cites a leaderboard where IndicConformer-600M scores 13.2% vs 26.8% for Whisper-large-v3 on Vaani — [arXiv 2611.13614](https://arxiv.org/pdf/2611.13614). Collabora shows Hindi WER depends heavily on normalisation — [Collabora blog](https://www.collabora.com/news-and-blog/news-and-events/breaking-language-barriers-fine-tuning-whisper-for-hindi.html)
- Stock Whisper outputs Hindi in Devanagari; Hinglish fine-tunes exist that output Roman script (Oriserve Hindi2Hinglish, whisper-tiny-hinglish) or mixed script (Trelis whisper-hinglish-preview: Hindi in Devanagari, English words in Roman) — all on Hugging Face, i.e. blocked from the container — [Trelis write-up](https://trelis.substack.com/p/whisper-hinglish), [Oriserve model](https://huggingface.co/oriserve/whisper-hindi2hinglish-prime) (search summary)
- Whether a Devanagari or Roman `initial_prompt` reliably steers Whisper's script was not confirmed by any source found — (search summary)

**VideoDB connector (tools exist in this session; I did not call them, to avoid uploading anything)**
- `upload_media`: takes a **public URL** (direct file link or YouTube); set `media_type` for audio/image; returns `{status: processing, output_url}` to poll every ~30 s — VideoDB tool schema in this session.
- `generate_transcript`: takes `media_id` (m- video or a- audio) and optional `language_code` (e.g. `hi`, `en`; auto-detected if omitted); `force` to redo — tool schema.
- `add_subtitles`: burns subtitles from the transcript; **requires an existing spoken-word index**; styling is ASS-style (`font_name` default Arial, `font_size` 8-72 default 18, outline, colours as `&HAABBGGRR`, alignment, margins); returns a new stream/player URL, not a local mp4 — tool schema.
- Server notes: jobs are async; `insufficient_credit` is possible and a console billing link is provided; no limits on duration/size are stated in the schemas — VideoDB server instructions in this session.

**Burning subtitles with ffmpeg (container tests)**
- FFmpeg `subtitles` filter uses libass; options include `filename`, `fontsdir`, `force_style` (ASS `KEY=VALUE`), `original_size`, `charenc`; the docs note the `shaping=complex` engine "required for correct rendering of complex scripts such as … Devanagari" and needs HarfBuzz — [filters.texi (subtitles)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- In this container ffmpeg 6.1.1 reported `Shaper: FriBidi (SIMPLE) HarfBuzz-ng 8.3.0 (COMPLEX)` and libass 0.17.1; the `shaping` option itself is **not** accepted by this ffmpeg build ("Option not found"), so don't pass it. Container test.
- No Devanagari font is installed in the container (only Noto Color Emoji). Noto Sans Devanagari variable TTF (~640 KB) downloaded OK from `https://raw.githubusercontent.com/google/fonts/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf` (container test). A path under notofonts/devanagari I guessed returned 404.
- Working command (rendered Hindi + Roman + English cues on a 1280x720 test video; output ~10 s mp4): `ffmpeg -i in.mp4 -vf "subtitles=cap.srt:fontsdir=fonts:force_style='FontName=Noto Sans Devanagari,FontSize=28,Outline=2,MarginV=40'" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy out.mp4` (container test). `drawtext` with `fontfile=` also rendered Devanagari; use for one-off titles, not for timed subtitles.

### Inferences
- Because the script is known (the narrator reads it), correcting an auto-generated SRT, or even hand-writing the SRT timings from the script, beats chasing ASR accuracy for Hinglish. Treat ASR only as a timing/first-draft tool.
- Option ranking for a non-expert with limited time: (1) upload unlisted video to YouTube, use Hindi/English auto-captions, edit in Studio, download SRT, burn in with ffmpeg; (2) run faster-whisper `small` or `medium` locally on their laptop (`pip install faster-whisper`, then `WhisperModel("small", compute_type="int8")` and `language="hi"` for the Hindi parts / `language=None` or "en" for English); (3) VideoDB if a public URL for the media is available and they accept an external stream result; (4) container-only sherpa-onnx Whisper from GitHub releases — most work, unverified.
- Speed for a 3-minute clip, derived from the published 13-minute figure (3/13 of it): small int8 about 25 s and small fp32 about 35-40 s on an 8-thread desktop i7; roughly double on this container's 4 cores (~1 min) (inference; not measured). Larger models: Whisper's relative speeds (small ~4x, medium ~2x, large 1x, on GPU per README) suggest medium roughly 2x and large roughly 4x the time of small, i.e. several minutes for 3 minutes of audio on CPU (rough inference; no CPU benchmark found). Model size recommendation: `small` is the minimum for Hindi; `medium` or large-v3-turbo-class if the machine allows; tiny/base are poor for Hindi (general reputation, no source verified).
- Bilingual output: transcribe Hindi parts with `language="hi"` (Devanagari out) and keep an English SRT separately; do not force one language over a mixed clip, since Whisper tends to pick one language per 30 s window. Provide two caption lines in the video only if they fit (see section 4 for length).
- Subtitle layout guideline from Netflix: max 2 lines; most Latin-script guides use 42 chars/line; reading speed limits are per language (e.g. 17 cps Slovak adult, 22 cps Telugu); minimum duration 5/6 s — [Netflix Timed Text Style Guides](https://backlothelp.netflix.com/hc/en-us/articles/215758617) (search summary; I did not find the English or Hindi cps value). Safe demo rule: <=42 chars per line, <=2 lines, each cue >=1.5 s, ~15 chars/s.
- Visual check I could not fully do: in my Devanagari test frame the i-matra in "किलो" looked possibly mis-ordered to my reading of the image, although the codepoints were correct and both libass (HarfBuzz COMPLEX) and drawtext agreed. A human should eyeball a burned-in frame; if wrong, render captions as images/with a different build.

### Gaps
- Could not read YouTube Help, ffmpeg.org, Netflix or Whisper HF model pages directly (blocked); YouTube's exact export formats and current Hindi support are from search summaries.
- No measured CPU timings and no real Hindi/Hinglish transcription were run here (no Hindi audio, no model weights reachable except via unrun sherpa-onnx packages).
- VideoDB: no official docs reachable (docs.videodb.io blocked); limits (duration, file size, credit cost, Devanagari font availability on its renderer — default font Arial does not contain Devanagari glyphs) are unknown. I did not test it.
- Whether a Roman/Devanagari `initial_prompt` controls script, and accuracy on Hinglish with stock multilingual Whisper, are not source-confirmed.

---

## 4. Syncing separately recorded narration to a silent screen recording; staying under 3:00

### Takeaway
Record the narration while watching the silent screen video (play it on another device or in a window), with a clap/beep at the start of both tracks as an anchor; then align in ffmpeg using `adelay` (offset) and, only if there is measurable drift, `atempo` (tiny value like 1.003). Hard-cap the output with `-t 179`.

### Cited Findings
- `atempo` accepts tempo in [0.5, 100.0]; values above 2 skip samples, daisy-chain instances if that matters — [FFmpeg filters.texi (atempo)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi)
- `adelay` delays audio channels (milliseconds, per-channel list; `all=1` applies one value to all channels) — [FFmpeg filters.texi (adelay)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/doc/filters.texi) (section exists; I confirmed `all=1` by running it)
- Container test, verified end-to-end on synthetic media: `ffmpeg -i screen.mp4 -i narr.wav -filter_complex "[1:a]adelay=1200:all=1,atempo=1.005,aresample=48000[a];[0:v]subtitles=cap.srt:fontsdir=fonts:force_style='FontName=Noto Sans Devanagari,FontSize=28,Outline=2,MarginV=40'[v]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -t 179 -movflags +faststart final.mp4` produced a valid mp4. Note: atempo changes length, so output was 10.15 s for a 9 s clip delayed 1.2 s then slowed by 0.5%: it works, with the cap `-t 179` enforcing the 3:00 limit.
- Container test: `ffmpeg -itsoffset 1.2 -i cap.srt shifted.srt` shifts all SRT times by +1.2 s (useful if the audio is delayed but captions were timed to raw audio).
- TechSmith: record in short sections and verify; use crossfades between stitched takes — [TechSmith](https://www.techsmith.com/blog/how-to-do-voice-over-like-a-pro-the-complete-guide-2/) (search summary)
- I found no creator article in my searches that specifically describes the clap-sync method (search returned nothing on it).

### Inferences
- Simplest low-skill method: (1) Narrate in separate chunks per screen scene (e.g. 6-8 chunks of 10-25 s), so each chunk is aligned independently with its own `adelay` and drift never accumulates; (2) concatenate by placing each chunk at the scene start time with `adelay=<ms>:all=1` and `amix`/`concat`; (3) preview and nudge.
- Single long narration: drift between a phone recorder and a screen recorder is typically a fraction of a percent; over 180 s, 0.1% = 0.18 s. Measure by locating the same on-screen/audible moment (e.g. a tap sound or a spoken cue) at start and end; compute ratio = (end_audio_time - start_audio_time) / (end_video_time - start_video_time) and apply `atempo=ratio`. (Standard arithmetic, not a cited source.)
- Anchor options in order of ease: a loud clap or finger-snap in front of the mic plus the on-screen tap/click; or play a beep from the screen recording in the narrator's room. Look at the waveform (e.g. `ffmpeg -i narr.wav -af astats` or Audacity) to find the clap time.
- Under 3:00: script about 2:30 of speech at a calm pace (~120-140 spoken words/min in English; Hindi syllable density makes Hindi lines longer than the English translation, so budget more time for Hindi lines — my estimate, no source), leave ~15-20 s for on-screen moments with no speech. Verify with `ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4` and enforce with `-t 179`.

### Gaps
- No cited creator/audio-engineering source on clap/slate sync; the method above is standard practice but not sourced here.
- No source for words-per-minute for Hindi narration.

---

## 5. Narration language: Hindi, Hinglish or English?

### Takeaway
Recommendation: English narration for the explanatory voice-over with English captions burned in, and real Hindi/Hinglish for the shopkeeper/customer lines (the product's actual voice input), each with an English subtitle (and optionally a Devanagari or Roman line). This keeps international judges oriented, shows the Hindi capability honestly, and avoids translation mistakes in the pitch. This is reasoned advice, not a sourced finding.

### Cited Findings
- Hinglish has no standard spelling, so the same word can appear in several Roman spellings and ASR output consistency varies by model — search summary of Hinglish Whisper model cards, e.g. [Oriserve Hindi2Hinglish](https://huggingface.co/oriserve/whisper-hindi2hinglish-prime) and [Trelis](https://trelis.substack.com/p/whisper-hinglish)
- Stock Whisper Hindi accuracy is mid-range (reported WER ~27-39% by various sources, normalisation-dependent; see section 3), so an auto-captioned Hindi line needs human correction — see section 3 sources.
- Netflix publishes a dedicated Hindi timed-text style guide, which implies Devanagari subtitle conventions exist for Hindi — [Netflix Hindi Timed Text Style Guide](https://backlothelp.netflix.com/hc/en-us/articles/115003196707) (title seen in search results only; content not read)

### Inferences
- Why English for the narrator: international judges, subtitles are redundant noise if the narrator and caption are in the same language but they still help in noisy rooms/muted playback; English narration is the lowest-risk for comprehension and for any auto-transcription step.
- Why Hindi/Hinglish for the shopkeeper lines: it is the product's reason for existing (voice input for Hindi-speaking shopkeepers); showing real speech beats a translated demo, and Indian judges will immediately hear authenticity. Keep each such line short (<=6-8 s) and always subtitle it with an English translation, optionally above it a Devanagari line if it fits (<=42 chars each, 2 lines max).
- If the presenter is more fluent in Hinglish than formal English, record the explanatory narration in natural Hinglish but caption it in clean English; avoid forcing a stiff English read since stilted delivery hurts more than accent does. Pick one narrator language and stay consistent for the explanatory parts.
- Captions: burn in English captions for all narration; for Hindi speech show Devanagari or Roman transliteration plus English. Roman Hinglish subtitles are easy to read for Indian audiences but non-standard spelling looks sloppy; Devanagari plus English translation is cleaner.

### Gaps
- No source on judging-panel preferences for hackathons in India; this recommendation is judgement.
- Hindi timed-text style guide content (cps, line length) was not read.
