# Reducing wrong-and-unflagged numeric values in speech-entered data (Hindi/Hinglish goods-receiving app)

**Evidence-quality warning for the report writer.** WebFetch was blocked for every host tried (aclanthology.org, developer.mozilla.org, arxiv.org, huggingface.co, www.govinfo.gov; curl through the proxy also returned 403 for arxiv.org and en.wikipedia.org). So **no fact below is a page-read fact**. Every cited finding comes from WebSearch result summaries (search-snippet level), which can be garbled or out of context. Items labelled "Inference" or "Own knowledge" are mine and uncited. Network allowlist needs those hosts if the full papers should be read.

**Ranking of techniques by expected benefit for a small keyless web app (my judgement, based on the evidence below):**
1. Plausibility and sanity rules against the closed expected set (cheap, no ASR dependence, catches 10x/100x and teens/tens slips when the value is outside the plausible set). Benefit depends on how far apart expected values are.
2. Show-and-confirm of the heard number in large digits plus Hindi words, with an explicit tap, forced for "risky" cases (low confidence, value not in expected set, confusable pair). Cheap; evidence on confirmation styles is solid in spirit but not quantified for noise.
3. N-best (maxAlternatives) rescoring against the expected set with a flag when the top hypothesis and an expected-set candidate disagree. Free. Cannot fix cases where the right answer is absent from the N-best.
4. Blind (hidden expected value) first entry, then reveal on mismatch. Counters anchoring; costs one extra step only on mismatch.
5. Phrase biasing (Web Speech `phrases`): experimental, apparently on-device only, uncertain Hindi support; low expected benefit for a keyless app today.
6. TTS read-back: works only if a hi-IN voice exists; unreliable in noise; best as an optional extra.
7. Double entry / two-person counts: strongest measured error reduction in data-entry literature, but about +30% time and needs two people.

---

## 1. Using the expected value as a prior: N-best rescoring, constrained decoding, phrase biasing, and anchoring risk

### Takeaway
Contextual biasing gives large relative gains on listed entities (roughly 18–54% relative on entity/biased-word error in papers) but small overall WER change, and gains shrink as the list grows or contains distractors. Rescoring cannot rescue a case where the correct hypothesis is absent from the N-best. Chrome's Web Speech `phrases` biasing is experimental and appears to require on-device recognition. Showing the expected value risks anchoring and confirmation bias, which argues for blind-first entry.

### Cited Findings
- Keyword biasing + n-gram LM: entity recognition improved by up to 32% relative and overall WER by up to 12% relative (search snippet, Idiap paper) — [arXiv 2409.13514](https://arxiv.org/html/2409.13514v2)
- Prompt biasing for end-to-end ASR: entity WER cut 30.7% relative on a small context list and 18.0% relative on a large list versus shallow fusion; overall WER essentially unchanged (0.04% absolute worse with no context) (search snippet) — [arXiv 2506.06252](https://arxiv.org/pdf/2506.06252)
- Guided attention for Contextual Adapter: biased-word error rate down up to 54% relative with no distractors; with 2,000 distractors the reduction dropped to 20.0% on test-other (search snippet) — [arXiv 2401.08835](https://arxiv.org/pdf/2401.08835)
- Locality-enhanced biasing: about 33.8% relative WER reduction on LibriSpeech dev-clean, 35.6% on rare words, but only about 13.3% on an apps-and-contacts set (search snippet) — [arXiv 2401.13146](https://arxiv.org/pdf/2401.13146)
- LLM-based correction: up to 30% relative WER reduction on named entities (MIT OpenCourseWare data) (search snippet) — [arXiv 2506.10779](https://arxiv.org/html/2506.10779v1)
- None of the above are numeric-entity or Hindi studies; I found no paper measuring digit/quantity accuracy with expected-value biasing (search snippet summary of my query) — [arXiv 2409.09554 and related results](https://www.arxiv.org/pdf/2409.09554)
- Constraining an LLM correction model to the ASR N-best reduced average CER 6–10% relative (Cantonese; not digits); lattice constraints up to 15.5% relative (search snippet) — [CantoASR arXiv 2511.04139](https://arxiv.org/pdf/2511.04139)
- Rescoring gives minimal benefit when the correct transcription is not in the top-n hypotheses (search snippet) — [ProGRes arXiv 2409.00217](https://arxiv.org/pdf/2409.00217)
- N-best lists encode only a small subset of possible decodings, motivating lattice-based decoding (search snippet) — [N-best T5 arXiv 2303.00456](https://arxiv.org/pdf/2303.00456)
- Digit grammar narrowing (start with a grammar for expected digit count, narrow as digits are recognized) is described in a voice-dialing patent; it describes a method, not measured accuracy — [US 8,055,502](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/8055502)
- Web Speech API contextual biasing: `SpeechRecognitionPhrase(phrase, boost)`, boost default 1.0, SyntaxError if boost <0.0 or >10.0; `phrases` is an ObservableArray on `SpeechRecognition`; MDN marks `phrases` and `boost` experimental (search snippet) — [MDN SpeechRecognition.phrases](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/phrases)
- Chromium web-platform test indicates phrases on a recognizer without on-device processing raise `phrases-not-supported`; with `processLocally = true` they are accepted (search snippet; seen only in a test file, not prose docs) — [WPT SpeechRecognition-phrases-manual](https://chromium.googlesource.com/external/w3c/web-platform-tests.git/+/HEAD/speech-api/SpeechRecognition-phrases-manual.https.html)
- Chrome intent-to-ship thread is dated July 2025; a Google/Mozilla slide deck updated Nov 2025 still lists biasing as in progress (search snippet; current shipping status unconfirmed) — [blink-dev Intent to Ship](https://groups.google.com/a/chromium.org/g/blink-dev/c/FAoeEf5hcTg)
- The older `SpeechGrammar` API is deprecated and in Chrome never affected recognition because the backend did not support it (search snippet) — [MDN Web Speech API](https://developer.mozilla.org/Web/API/Web_Speech_API)
- `maxAlternatives` sets how many alternatives per result (default 1); `confidence` is 0–1; Firefox's confidence reportedly always returns 1; Chrome sends audio to a server-based engine (search snippet) — [MDN maxAlternatives](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/maxAlternatives), [MDN confidence](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognitionAlternative/confidence)
- Anchoring: arbitrary anchors affect estimates even when clearly uninformative; mitigation advice is to record an estimate before exposure and mask the data; "consider the opposite" was the most reliable debiasing strategy, though many mitigation attempts were weak (search snippet; general psychology sources, not receiving-specific) — [Wikipedia Anchoring effect](https://wikipedia.com/wiki/Anchoring_bias), [LibreTexts 9.03](https://socialsci.libretexts.org/Bookshelves/Psychology/Cognitive_Psychology/Cognitive_Psychology_(Andrade_and_Walker)/09%3A_Decision_Making/9.03%3A_Anchoring)
- A warehouse-software vendor says blind counting reduces error by removing confirmation bias; its "up to 99.9% accuracy" figures are unsourced marketing — [Unisco blind counting](https://www.unisco.com/warehousing/blind-counting)

### Inferences
- With a closed set of a handful of expected quantities, the practical equivalent of constrained decoding is post-hoc: request `maxAlternatives` (e.g., 5), normalise each hypothesis (Devanagari digits, ASCII digits, Hindi number words, English number words) to an integer, then pick the highest-ranked hypothesis that lands in the expected set. This is "N-best rescoring with a closed-set prior" and needs no server.
- Danger: a prior-driven snap converts every misrecognition into a plausible-looking value. That is exactly a wrong-and-unflagged error. Safer: use the prior only to flag or re-rank, and require explicit confirmation when the snap changes the top hypothesis, or when the heard value is in the expected set only via a lower-ranked alternative.
- Papers' large relative gains are on entity subsets in English; for 2–3-digit numbers the mechanism differs (the ASR often already outputs the right digits or a clean wrong number). Do not expect 30%+ relative reductions on numbers without measuring.
- Anchoring is a real risk if the expected value is visible while the user speaks (the user may say the expected number rather than the number counted, or accept a snapped value). Blind-first entry then reveal on mismatch is the standard remedy; evidence for its size in receiving is not available (see Gaps).
- Chrome Web Speech biasing: since a server-based engine is used by default and `phrases` seems restricted to on-device recognition, assume it is unavailable or Hindi-unsupported for a keyless web app until tested on target devices.

### Gaps
- No page-read verification of any paper; all numbers are snippet-level.
- No study found measuring digit/quantity error with expected-value biasing, constrained or n-best rescoring in Hindi.
- Current Chrome shipping status, which locales support `phrases` on-device, and whether on-device Hindi packs exist were not confirmed.
- No quantified evidence found that showing an expected value to a receiver increases confirmation errors in goods receiving specifically (only general anchoring literature and a vendor claim).

---

## 2. Error-detection checks: check digits, plausibility bounds, sanity rules, confusable Hindi number pairs

### Takeaway
Voice-picking check digits verify a location/item, not a quantity, and are weakened by memorisation. No published confusion matrix for Hindi teen/tens pairs was found; the 15/50, 16/60, 17/70, 18/80, 19/90, 7/60, 9/90 pairs in the brief are plausible but unsupported by sources I could read. Plausibility bounds and sanity rules are a standard, cheap control, but I found no source quantifying their effect on speech entry.

### Cited Findings
- Voice-picking check digit: picker speaks a two-digit (or short word) code printed at the location; the system alerts immediately on mismatch (search snippet, vendor FAQ) — [Zebra: what is voice picking](https://www.zebra.com/gb/en/resource-library/faq/what-is-voice-picking.html)
- Industry picking error rate 1–3% (10–30 per 1,000) on paper/generic; vendor claim for well-deployed voice is about 1 per 1,000 picks (99.9%); London Drugs case: paper about 1 in 300 picks, voice 99.97% order accuracy (search snippet, trade press/vendor, whole-process figures, not check-digit-isolated) — [MMH: Voice stands tall](https://www.mmh.com/article/voice_stands_tall_in_the_warehouse/Voice), [MMH: London Drugs](https://www.mmh.com/article/london_drugs_cures_its_picking)
- Memorising check digits happens "surprisingly quickly," undermining the check (search snippet) — [MMH](https://www.mmh.com/article/london_drugs_cures_its_picking)
- Vocollect patent: check-digit memorisation through task repetition is a known problem; random assignment can give adjacent slots identical digits, raising wrong-pick probability; remedy is to generate check data against neighbouring locations to avoid duplicates (search snippet, patent) — [US 8,868,519](https://patents.google.com/patent/US8868519B2)
- Another Vocollect patent describes requiring the worker to read back a confirmation code at each pick location (search snippet) — [US 9,727,841](https://patents.google.com/patent/US9727841)
- Hindi connected-number ASR (Hindi/Tamil, HCNR dataset): all existing models showed significant degradation on connected numbers; mitigation with spectral gating/subtraction/diarization gave roughly 1% WER improvement for Hindi (about 2% Tamil), the snippet itself flags the text as garbled/unverified (search snippet) — [Mishra et al., DravidianLangTech 2023](https://aclanthology.org/2023.dravidianlangtech-1.15/)
- Number-format errors (digits vs words) account for about 14–31% of wrong words depending on system in a 2026 streaming-dictation failure taxonomy (search snippet; not Hindi-specific) — [arXiv 2611.16919](https://arxiv.org/pdf/2611.16919)
- Whisper transcribes spoken Hindi numbers as words rather than digits, so digit-based logic needs a normaliser; a Retell AI forum thread reports Hindi number recognition failures (e.g., छह "six") (search snippet, community posts, weak) — [DEV Community post](https://dev.to/tushar9802/whisper-transcribes-spoken-hindi-numbers-as-words-not-digits-so-i-made-a-library-to-convert-them-3m95), [Retell AI forum](https://community.retellai.com/t/problem-with-stt/2713)
- Romanisation: साठ (60) is transliterated "saath", सात (7) as "saat", सत्तर (70) with a geminate "tt" (search snippet, language-learning sites) — [HindiPod101](https://www.hindipod101.com/blog/2019/10/24/hindi-numbers/)

### Inferences
- Check digits do not transfer directly: a check digit verifies identity of a place or item through a short code; quantities have no redundancy. The analogue is to redundantly capture quantity (e.g., "say the number, then say it again / tap to confirm") or to use a challan-derived check value, which the app would have to design.
- Rules that are cheap and plausible: (a) value must be an integer in [0, max-plausible]; (b) flag if value is not in the closed expected set; (c) flag if value/expected ratio is about 10 or 100 or 0.1 (missing/extra digit or "sau/hazaar" slips); (d) flag if |value - expected| equals a known confusable-pair difference; (e) flag any value whose confusable partner is in the expected set (e.g., heard 60 when 6 or 16 expected). I found no source measuring these for speech input; they are inference.
- Own knowledge (uncited): unlike English teens/ties (thirteen/thirty), Hindi 11–99 are individually lexicalised, so the likely confusions are fewer-syllable lookalikes (e.g., सत्रह/सत्तर, अठारह/अस्सी, पंद्रह/पचास, सात/साठ/साथ). Also "साथ" (with) and "सात" (seven) are common-word homophone risks and appear in Hinglish speech around goods counts ("saath me"). This is unverified; the user's list should be treated as hypotheses to test in the evaluation.
- Hinglish adds another layer: speakers may say English numbers ("fifteen"/"fifty") for the same quantity, and English teen/ty pairs are the best-documented confusion class in English ASR/human perception. I did not find a Hindi-specific source.

### Gaps
- No confusion matrix or substitution table for Hindi numbers 1–99 in any source reached; the Mishra et al. paper is the likely place but the full text was blocked.
- The Interspeech 2026 paper "Dissecting ASR Failures in Low Resource South Asian Languages" lists numerals as a failure category; only a table excerpt was visible, details unconfirmed — [PDF](https://aghaaliraza.com/publications/2026--Interspeech--Dissecting_ASR_Failures_in_Low-Resource_South_Asian_Languages.pdf)
- No evidence on how other vendors handle teens-versus-tens errors besides generic read-back; no published threshold/ratio rules with measured effect.

---

## 3. Read-back confirmation: spoken (TTS) versus shown; noise; hi-IN synthesis availability

### Takeaway
General dialog-systems evidence favours explicit confirmation when errors occur and implicit when confidence is high; confidence-routed confirmation is a documented design. TTS is harder to understand in noise and slowing speech helps error detection. hi-IN browser TTS availability is not confirmed and is device- and network-dependent, so visual large-digit confirmation should be the primary read-back.

### Cited Findings
- Interspeech 2004 comparison: final confirmation with fewer turns preferred when there are no errors; explicit confirmation preferred when an error occurs (search snippet) — [ISCA Archive sagawa04](https://www.isca-archive.org/interspeech_2004/sagawa04_interspeech.html)
- Implicit confirmation repeats key information so the caller can object; explicit confirmation slows progress more but may save time overall when the interpretation was wrong; patents route by confidence (high confidence implicit, medium explicit, low explicit/reprompt) (search snippet, patents) — [US 7,246,062](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7246062), [US 7,493,257](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7493257)
- 2024/25 eyes-free error-detection study: understanding TTS can be even harder in noisy environments; an audio-cue condition cut the time to listen and decide whether a result was an error by 11%; earlier work cited reports better error detection at 200 or 100 wpm than at 300 wpm (search snippet) — [arXiv 2410.20564](https://arxiv.org/html/2410.20564v3)
- Chrome desktop ships a limited set of 19 high-quality voices across 15 languages that need online access; Android voices cover 50+ languages; Hindi not named among desktop voices (search snippet) — [Readium: SpeechSynthesis in browsers and OSes](https://readium.org/speech/docs/WebSpeech.html)
- Voice list can depend on network access for server-fetched voices; on mobile speech cannot start without a user gesture; the `boundary` event reportedly does not work in Chrome for Android (search snippet) — [Valley of Code](https://thevalleyofcode.com/lesson/ui-apis/speech-synthesis/), [W3C public-speech-api 2021](https://lists.w3.org/Archives/Public/public-speech-api/2021Jun/0000.html)
- A promotional tutorial says Chrome supports hi-IN; weak evidence (search snippet) — [DEV Community](https://dev.to/yug1496/how-to-convert-hindi-text-to-speech-for-free-in-2026-4h8l)

### Inferences
- In loud receiving areas, spoken read-back competes with the same noise that corrupted recognition; visual confirmation (large digits plus Hindi word, e.g., "60 — साठ") is more reliable and silent. TTS is a secondary channel, and must degrade gracefully when `getVoices()` has no `hi*` voice (check after `onvoiceschanged`).
- Confidence routing (implicit when confident and in expected set; explicit tap when the value is unexpected or confusable) fits a keyless app and is supported by the dialog literature, although no study measured it for numeric goods-receiving.
- Speaking the number in the other form (Hindi word for a digit shown) provides a useful redundancy: a confusable pair differs in words even where digits look alike.

### Gaps
- No measured effect of read-back in noise for numbers; no noise-level-specific data.
- Whether Chrome Android/desktop provides hi-IN `speechSynthesis` voices was not confirmed; needs on-device `getVoices()` testing.
- Full text of the eyes-free study (participants, noise SNR, per-condition miss rates) was not readable.

---

## 4. Double entry / two-person counts / blind counts: measured error reduction and time cost

### Takeaway
The best quantified evidence is from data-entry research: double entry yields about 8–29 times lower error than single entry, visual checking is barely better than single entry, and double entry costs about 31% more time than visual checking. For inventory/receiving, I found only practice guidance (GAO) and vendor claims, with no controlled measured effect of blind or double counts.

### Cited Findings
- Barchard and Pace: after training, participants entering 30 data sheets with double entry made far fewer errors than with visual checking; visual checking was not significantly better than single entry; 2008 poster reports visual checking produced 28 times more errors than double entry (search snippet; abstract figure garbled so verify before quoting) — [Barchard CHB 2011 abstract](https://online210.psych.wisc.edu/wp-content/uploads/PSY-210_Unit_Materials/PSY-210_Unit05_Materials/Barchard_abstract_CHB_2011.pdf), [APA 2008 poster](https://img.faculty.unlv.edu/lab/conference-presentations/Conference%20Posters%205/Better%20Data%20Entry%20APA%202008.pdf)
- Time cost in one study: double entry took 31% longer than visual checking; visual checking took 26% longer than single entry (search snippet, conference poster) — [Barchard poster](https://img.faculty.unlv.edu/lab/conference-presentations/conference%20posters/APS%202009%20Data%20Entry%20Poster%2010.pdf)
- Double entry can ensure 8–29 times lower error rates than single entry (other studies, as cited by a Research Square paper); a radiotherapy trial found 0.15% error after single entry (0.025% for critical variables) and concluded a second entry was not worth the cost (search snippet) — [Research Square rs-10878982](https://www.researchsquare.com/article/rs-10878982)
- GAO best-practices guide (seven private-sector companies) names blind counts as a key practice, and notes causes of record/physical discrepancy include omitted items, incorrect counts, cut-off errors, poor reconciliation (search snippet, summary; I did not see the text of the guide) — [GAO-02-447G](https://www.gao.gov/assets/660/651157.txt)
- Retail inventory-record inaccuracy research shows no consensus on metrics; a 2025 grocery study (Rekik and Oliva) found audits that corrected inaccuracies were followed by about 11% higher store sales over two months (search snippet; not about blind/double counts) — [arXiv 2506.05357](https://web3.arxiv.org/pdf/2506.05357)
- Wild, *Improving Inventory Record Accuracy* (2004) is the standard book-length treatment (not read) — [Elsevier](https://shop.elsevier.com/books/improving-inventory-record-accuracy/wild/978-0-7506-5900-0)

### Inferences
- For a one-person receiving app, "double entry" maps to asking for the quantity twice by different channels (say, then tap/type) or re-saying only when mismatched (conditional double entry), which captures most of the double-entry benefit at much less than +31% time.
- The radiotherapy counter-example shows benefit depends on baseline error rate; if speech entry plus checks already gives, say, below 1% wrong-unflagged, a full second entry is probably not worth it.
- Blind counting is justified mainly by anchoring theory plus GAO practice, not by a measured effect I could read.

### Gaps
- No measured error reduction for blind versus non-blind counts, or for two-person versus one-person counts in receiving, found.
- Time cost for blind/two-person counts in warehouses not found.
- Barchard & Pace journal paper numbers not verified (garbled extraction).

---

## 5. Evaluation methodology: small-sample wrong-and-unflagged rate, speakers, noise, public Hindi datasets and licences

### Takeaway
With few samples use exact (Clopper-Pearson) or Wilson intervals; with zero observed failures the rule of three (3/n) is a decent upper bound, within a few points of exact even at n of 20 to 30. Public Hindi sets (IndicVoices, Svarah, Kathbath/Vistaar, Common Voice) are mostly CC BY 4.0 but are general speech, so number-specific test sets will need to be recorded or synthesised.

### Cited Findings
- Rule of three: if 0 events occur in n independent trials, the upper 95% bound is about 3/n; exact one-sided bound is 1 − 0.05^(1/n); Hanley: at n=20 the rule gives 15% vs exact 14%; rule of thumb valid for n≥30 (some say ≥100) (search snippet) — [Wikipedia Rule of three](https://en.wikipedia.org/wiki/Rule_of_three_(statistics)), [UW slides](https://faculty.washington.edu/fscholz/DATAFILES/ConfBoundsSlides.pdf), [BMJ ADC Hanley](https://adc.bmj.com/lookup/ijlink/YTozOntzOjQ6InBhdGgiO3M6MTQ6Ii9sb29rdXAvaWpsaW5rIjtzOjU6InF1ZXJ5IjthOjQ6e3M6ODoibGlua1R5cGUiO3M6NDoiRlVMTCI7czoxMToiam91cm5hbENvZGUiO3M6MzoiYm1qIjtzOjU6InJlc2lkIjtzOjEyOiIzMTEvNzAwNS82MTkiO3M6NDoiYXRvbSI7czoyNzoiL2FyY2hkaXNjaGlsZC83Ni81LzQ0OS5hdG9tIjt9czo4OiJmcmFnbWVudCI7czowOiIiO30=)
- Other confidence levels change the numerator (about 4.61 for 99%) (search snippet) — [Wikipedia Rule of three](https://en.wikipedia.org/wiki/Rule_of_three_(statistics))
- IndicVoices: CC BY 4.0 on the Hugging Face card, access needs agreement to share contact information; original paper reports 7,348 hours from 16,237 speakers (a later AIKosh listing shows 23.7K hours and 51K speakers, so check the release) (search snippet) — [HF IndicVoices](https://huggingface.co/datasets/ai4bharat/IndicVoices), [arXiv 2403.01926](https://arxiv.org/html/2403.01926v1), [AIKosh](https://aikosh.indiaai.gov.in/home/datasets/details/indicvoices.html)
- Svarah (Indian-accented English): CC BY 4.0, gated access (search snippet) — [HF Svarah](https://huggingface.co/datasets/ai4bharat/Svarah). Note: English, not Hindi; relevant only for Hinglish English numerals.
- IndicVoices-R: CC BY 4.0 (search snippet) — [AI4Bharat](https://ai4bharat.iitm.ac.in/indicvoices_r)
- Vistaar: benchmark aggregating Kathbath, FLEURS, CommonVoice, IndicTTS, MUCS, GramVaani across 12 languages, 59 WER values; training data over 10,700 hours; IndicWhisper best on 39 of 59 benchmarks, average 4.1 WER reduction (search snippet) — [AI4Bharat Vistaar GitHub](https://github.com/AI4Bharat/vistaar), [ISCA Interspeech 2023](https://www.isca-archive.org/interspeech_2023/bhogale23_interspeech.pdf)
- A third-party repackaging of Vistaar-derived Hindi eval splits (CommonVoice, Kathbath): 10,000 utterances, about 15.5 hours, 16 kHz mono (search snippet) — [RinggAI ASR-Benchmarking-Dataset](https://huggingface.co/datasets/RinggAI/ASR-Benchmarking-Dataset/blob/main/README.md)
- One Indian-government listing shows Common Voice Hindi as CC BY-SA 4.0, which conflicts with Mozilla's usual CC0 for Common Voice; verify at Mozilla (search snippet) — [AIKosh Common Voice Hindi](https://aikosh.indiaai.gov.in/home/datasets/details/hindi_asr_benchmark_dataset_for_speech_recognition_commonvoice_hindi.html)
- HCNR (Hindi/Tamil connected number recognition dataset) exists for number-specific benchmarking; licence/access not seen (search snippet) — [Mishra et al. 2023](https://aclanthology.org/2023.dravidianlangtech-1.15/)

### Inferences (own knowledge unless noted)
- Rule of three vs exact zero-failure upper 95% bound, computed here: n=10: 30.0% vs 25.9%; n=20: 15.0% vs 13.9%; n=30: 10.0% vs 9.5%; n=50: 6.0% vs 5.8%; n=100: 3.0% vs 3.0%; n=300: 1.0% vs 1.0%. So to claim a wrong-and-unflagged rate under 1% with 95% confidence you need about 300 consecutive clean trials; under 3%, about 100.
- Wilson interval is preferred over Wald for small n and rates near 0 or 1; Clopper-Pearson is conservative (guaranteed at least nominal coverage). When k>0, use Wilson or Clopper-Pearson, not k/n ± normal.
- The trials are not independent if the same speaker says many numbers; cluster by speaker (report per-speaker rates, or use a cluster bootstrap/Wilson on effective n). Aim for many distinct speakers (e.g., 10+, mixed gender/age/accent/phone) with fewer utterances each, rather than few speakers with many; number of speakers needed was not found in any source.
- Define the headline metric as wrong-and-unflagged = accepted value ≠ truth with no flag/confirmation prompt, per attempt. Report flagged-rate (friction) alongside it. Evaluate on the closed expected values and also on off-set values (true quantity not equal to challan quantity), since the prior-snap failure only shows there.
- Noise simulation: mix recorded warehouse/street noise at several SNRs (e.g., 20, 10, 5, 0 dB) and apply reverberation or phone-speaker/mic playback; MUSAN-style noise corpora are the common choice. I did not find a source in this session for a recommended SNR set; treat as unsourced practice.
- Number-specific test set: since public sets rarely contain targeted numbers, record own utterances of every value in the app's set plus all confusable counterparts, or synthesise with hi-IN TTS for smoke tests only (not valid for accuracy claims). Mining Kathbath/IndicVoices transcripts for utterances containing numerals is possible but yields few examples per number.

### Gaps
- Licence for Kathbath not found; Vistaar code licence not seen; Common Voice Hindi hours/speaker counts and licence not confirmed from Mozilla pages (blocked). FLEURS is CC BY 4.0 per my own knowledge, unverified here.
- No source on recommended number of speakers or SNR grid for small-scale evaluations; no source for Wilson formula text (own knowledge).
- Whether any of these datasets contain enough isolated number utterances to be useful was not verified.

---

## 6. Hindi number ASR error studies: dominant error types

### Takeaway
I found no study that gives a confusion breakdown for Hindi numbers. What exists: connected-number recognition is hard for existing Hindi models, number-format/normalisation errors are a major share of ASR errors in general, and Hindi numbers frequently come back as words instead of digits. Teens/tens and saat/saath confusions are plausible hypotheses but unsupported by sources here.

### Cited Findings
- Hindi/Tamil connected number recognition: existing models degrade significantly on connected numbers; noise-reduction mitigation helped about 1% WER (Hindi) (search snippet, garbled) — [Mishra et al. 2023](https://aclanthology.org/2023.dravidianlangtech-1.15/)
- In a 2026 failure taxonomy of streaming dictation ASR, a "Number" error class (digits vs words mismatch) was about 14–31% of wrong words depending on system (search snippet; English dictation, not Hindi) — [arXiv 2611.16919](https://arxiv.org/pdf/2611.16919)
- Indic ASR can output numbers as words, Arabic numerals, or Devanagari numerals, all valid, so standard WER penalises equivalent forms (search snippet, vendor blog, not peer-reviewed) — [Voice of India blog](https://voiceofindiablogs.ai.joshtalks.com/)
- Whisper outputs Hindi numbers as words, not digits; a developer built a spoken-Hindi-number to digits normaliser and notes adjacent numbers are never summed (search snippet, blog) — [DEV Community](https://dev.to/tushar9802/whisper-transcribes-spoken-hindi-numbers-as-words-not-digits-so-i-made-a-library-to-convert-them-3m95)
- 2026 Interspeech paper lists numerals as a failure category with architecture-dependent failure modes (table excerpt only; unconfirmed) — [Interspeech 2026 PDF](https://aghaaliraza.com/publications/2026--Interspeech--Dissecting_ASR_Failures_in_Low-Resource_South_Asian_Languages.pdf)
- No source found for saath/saat or homophone-with-common-words error rates.

### Inferences
- A significant share of "wrong" numeric outputs in a Hindi pipeline are likely normalisation failures (word vs digit vs Devanagari digit, "do sau pachaas" compositionals, "dedh"/"dhai" = 1.5/2.5, "sava/paune" fractions), rather than acoustic confusions. Unit-test the normaliser exhaustively on 0–999 in all forms; this is likely higher yield than acoustic work. (Inference/own knowledge: "dedh", "dhai", "sawa", "paune" are common quantity idioms in Indian trade speech.)
- Hinglish code-switching ("fifty", "sixteen", "do dozen", "ek carton") adds forms to normalise.
- Common-word homophones (साथ "with" vs सात/साठ; "एक" as "a/one"; "छह/छः") are likely sources of drops or inserted digits; test them.

### Gaps
- No peer-reviewed confusion analysis of Hindi numerals found; no frequency data for teens vs tens or saat/saath. Needs the full Mishra et al. paper (aclanthology.org blocked) or own experiment with a confusion matrix over 0–99.
- The brief's pair list (15/50, 16/60, 17/70, 18/80, 19/90, 7/60, 9/90) is not corroborated by any source I could read; treat as test hypotheses.

---

## Blocked hosts and limits (for the report writer)
- WebFetch DNS/proxy failures: aclanthology.org, developer.mozilla.org, arxiv.org, huggingface.co, www.govinfo.gov. curl via the proxy: 403 CONNECT for arxiv.org and en.wikipedia.org. Hence no page-read facts; all cited items are search-result summaries. Allowing those hosts would let the key papers (Mishra et al. 2023 HCNR; Barchard & Pace 2011; GAO-02-447G; MDN `phrases`; dataset cards) be read in full.
- Search tool returns summaries only; numbers quoted above should be re-verified in the primary source before appearing in a final report.
