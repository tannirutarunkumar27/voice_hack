# Confirmation strategies and error repair for voice-first, hands-busy, noisy-environment users

> Source-quality note for the report writer: NO full page was successfully read in this session. WebFetch failed with DNS/allowlist errors on www.cs.columbia.edu, preview.aclanthology.org, patents.google.com and www.zebra.com, so I stopped fetching (per the tool's instruction) and worked only from WebSearch result summaries. Every finding below is therefore "search-snippet level": the search tool's own paraphrase/short quotes of the page, not text I read in full. Direct quotes are as they appeared in those summaries. Numbers should be re-verified against the primary PDFs before being quoted in a final report. Vendor figures are marketing claims.

## 1. Warehouse voice-picking / receiving practice: check digits, read-back, confirmation phrases, "say again"

### Takeaway
Industry practice (Vocollect/Honeywell, Lucas Jennifer) relies on a spoken check digit/check string read from the physical location (a "blind" proof of presence, not a read-back of a system-supplied value), followed by the worker speaking the quantity back. Accuracy claims (99.9-99.99%) are vendor-reported with no methodology. I found no vendor documentation of "say again"/reject-handling or of what Voxware does.

### Cited Findings
- Standard Vocollect-style loop: at a location the worker speaks a check digit printed on the shelf/bin (a random digit that proves they are at the right place without scanning); the system then announces the quantity and the worker speaks the count back. (search-snippet summary of several trade pages) — [MMH London Drugs case](https://www.mmh.com/article/london_drugs_cures_its_picking), [Zebra voice picking FAQ](https://www.zebra.com/gb/en/resource-library/faq/what-is-voice-picking.html) (Zebra page not fetchable; snippet only)
- A London Drugs manager is quoted that the check digit tied to each pick location "ensures that the picker is at the correct pick location." (snippet) — [MMH](https://www.mmh.com/article/london_drugs_cures_its_picking)
- Cycle counting uses the same pattern: a Vocollect executive describes a worker confirming location by reading a check digit, then being asked to count the product and give the number back by voice (i.e. the count is not shown to the worker beforehand). (snippet) — [MMH, voice stands tall in the warehouse](https://www.mmh.com/article/voice_stands_tall_in_the_warehouse/Inventory)
- Honeywell's own page gives an example exchange in which the system announces a quantity to pick and the worker confirms by speaking the number back, using a belt-worn computer and headset. (snippet) — [Honeywell, 15 reasons](https://www.honeywell.com/us/en/news/featured-stories/2021/05/15-reasons-why-your-supply-chain-needs-voice-picking-solutions)
- Vocollect patent on location check digits exists (US8868519B2, "generating and updating location check digits"); full text not read (host blocked). — [Google Patents](https://patents.google.com/patent/US8868519B2)
- Lucas Systems (Jennifer): at Awana pickers verbally confirm items and quantities by speaking a three-digit check string printed on the item location as they place items in the tote; Lucas says 99% of DCs using Jennifer use spoken check strings; Lucas introduced "variable check string validation" in 2008 and claims 99.99% accuracy "with variable check strings, quantity validations, countdowns and Jennifer's assistance." (snippet; vendor claims) — [Lucas Jennifer Voice](https://www.lucasware.com/jennifer-voice/), [BizTech 2009](https://biztechmagazine.com/article/2009/08/straight-talk)
- Reported outcomes (all vendor/customer claims, no method): a food distributor from 1 error per 1,000 cases to under 1 per 10,000; Lucas says DCs already at 99.9% can cut errors by 25%+; a grocery distributor at 1 error per 14,000 cases (93% reduction); another MMH story headlined 99.995% accuracy. (snippets) — [Lucas search results above](https://www.lucasware.com/jennifer-voice/), [MMH 99.995%](https://www.mmh.com/article/voice_accuracy_reaches_99.995_following_voice_implementation/Vocollect_by_Honeywell)
- Noise: Honeywell SRX2 headset "SoundSense" uses three microphones plus software for a claimed 50% reduction in ambient noise (trade-publication quote). A Vocollect patent family states voice systems must distinguish intended speech from background sounds, with public-address announcements a specific problem because they are human speech the headset mic can pick up. (snippets) — [MMH](https://www.mmh.com/article/voice_accuracy_reaches_99.995_following_voice_implementation/Vocollect_by_Honeywell), [Justia US12400678](https://patents.justia.com/patent/12400678)
- Voxware: only a CEO quote that its recognizer needs no per-user pretraining was found; nothing on its check-digit or quantity-confirmation design. (snippet) — [MHL News "Speaking up"](https://mhlnews.com/technology-automation/article/22039097/speaking-up)

### Inferences
- The industry's core error-prevention device is not "read back what the system heard" but a challenge-response where the worker must produce a value that only physical presence reveals (check digit) and a quantity that is spoken by the worker; this is structurally a blind entry. That is the pattern to copy for goods receiving (worker states the counted quantity before seeing the expected/ASN quantity).
- Variable (changing) check strings and countdown/quantity validation (Lucas) suggest vendors treat habituated, rote responses as a risk, consistent with the reflex-yes concern in section 4. This is an inference; I did not find the vendor's stated rationale.

### Gaps
- No vendor manual/white paper text was read. Specific "say again"/"repeat"/"ready"/reject-handling behaviour for Vocollect, Zebra, Lucas, Voxware: not found.
- No independent (non-vendor) measurement of wrong-quantity rates with vs without check digits or quantity validation.
- Voxware error-prevention documentation: not found.

## 2. Academic evidence: implicit vs explicit confirmation, confidence-thresholded confirmation, cost of over-confirming

### Takeaway
Classic dialogue literature supports explicit confirmation for task success and error awareness but at a cost in dialogue length; mixing implicit/explicit based on ASR confidence gave shorter dialogues and slightly better success (Sturm et al. 1999). Users prefer few confirmation turns when there are no errors and explicit confirmation when errors occur (Sagawa et al. 2004). I found no study directly measuring "reflex yes" fatigue from over-confirmation in spoken systems.

### Cited Findings
- Sturm et al. (Eurospeech 1999), Dutch ARISE train-timetable system: a mixture of implicit and explicit confirmation of items, chosen by confidence measures, "results in shorter dialogues and in slightly higher dialogue success rates." (snippet) — [ISCA Eurospeech 1999](https://www.isca-archive.org/eurospeech_1999/sturm99_eurospeech.html)
- Litman and Pan (TOOT): explicit confirmation helps task success by making users more aware of ASR misrecognitions and easier to correct them; system initiative plus explicit confirmation typically increases total dialogue length and is the most cumbersome. (snippet of related-work summary; original not read) — [Litman/Pan via ar5iv](https://ar5iv.labs.arxiv.org/html/cs/9903008)
- Sagawa et al. (Interspeech 2004, CAMMIA system) compared explicit, final and implicit confirmation: users preferred a final confirmation with fewer confirmation turns when there was no error, and explicit confirmation when an error occurred. (snippet) — [ISCA Interspeech 2004](https://www.isca-archive.org/interspeech_2004/sagawa04_interspeech.html)
- Komatani and Kawahara (ICSLP 2000): "Generating effective confirmation and guidance using two-level confidence measures"; word-level confidence as posterior probability over 10-best ASR output controls whether and what to confirm; semantic-category confidence supports guidance when word confidence is unreliable; tested on a hotel-query task. (metadata/abstract only) — [Crossref record](https://api.crossref.org/works/10.21437%2FICSLP.2000-352), [IPSJ record](https://ipsj.ixsq.nii.ac.jp/records/57541)
- Misu, Kawahara, Komatani (Interspeech 2004): two-measure confirmation strategy for spoken document retrieval reported more efficient than a single conventional confidence measure. (snippet) — [ISCA Interspeech 2004 Misu](https://www.isca-archive.org/interspeech_2004/misu04_interspeech.html)
- Bohus and Rudnicky: 2005 Interspeech paper optimizes the confidence rejection threshold, weighing false rejections against misunderstandings; 2005 HLT/EMNLP paper frames robust error handling as error detection + a set of recovery strategies + a mechanism to engage them; Bohus's 2007 CMU thesis (CMU-CS-07-124) covers misunderstanding vs non-understanding recovery and efficiency. (snippet) — [Interspeech 2005-820](https://doi.org/10.21437/Interspeech.2005-820), [ACL H05-1029](https://preview.aclanthology.org/fix_video/H05-1029.pdf), [CMU thesis](https://www.csd.cmu.edu/sites/default/files/phd-thesis/CMU-CS-07-124.pdf)
- Skantze (2003) "Exploring Human Error Handling Strategies: Implications for Spoken Dialogue Systems": Wizard-of-Oz style study where human operators with a recogniser in the loop spoke freely; he distinguishes how strategies are experienced by users from how efficient they are, and the two need not correlate. KTH-hosted summary: signalling non-understanding was linked to lower perceived task success while a different strategy improved understanding of later utterances. (snippet only; details unverified) — [Skantze 2003 PDF](https://www.cs.columbia.edu/~julia/papers/skantz03.pdf), [KTH feedback paper](https://www.speech.kth.se/~jocke/publications/icslp2000/feedback_final.htm)
- A 2026 SIGDIAL paper (Furuta, Takeda, Komatani) cites Skantze (2007) as showing ASR confidence helps grounding decisions. (snippet) — [SIGDIAL 2026 1.4](https://aclanthology.org/2026.sigdial-1.4/)
- Lecture-note level: explicit confirmation always costs an extra turn; implicit confirmation costs little when recognition is right and elicits a user correction only when wrong. (secondary slide deck) — [Brandeis CS115 slides](https://www.cs.brandeis.edu/~cs115/CS115_slides/HandlingErrorsInDialogue.pdf)

### Inferences
- A defensible design is confidence-gated: skip or implicitly confirm high-confidence, low-risk fields; explicitly confirm low-confidence or high-consequence ones (quantity, unit, item ID). Quantity digits in noise are high-consequence, so thresholds should be set with asymmetric costs (Bohus and Rudnicky frame exactly this misunderstanding vs rejection trade-off).
- Metrics suggested by this literature: dialogue turns/time per line received, task success (final quantity correct), per-turn confidence, confirmation rate, correction rate after confirmation, and user preference.

### Gaps
- No controlled study found on user fatigue or "reflex yes" from over-confirmation in spoken systems specifically; the Sagawa preference finding is the closest.
- Bohus thesis and Skantze paper numeric results not read; fetches blocked.
- Implicit-confirmation hazards (users failing to notice a wrong implicit echo) not sourced here.

## 3. Repair modality: re-speaking vs keypad/tap vs typing; spiral errors; noise

### Takeaway
Classic evidence says re-speaking after an error is a poor repair channel (hyperarticulation/Lombard-style change raises further failures, producing spirals) and that multimodal correction beats respeaking; for rural Indian low-literate users, dialed (touch-tone) input beat speech and recognition errors were costly. All evidence is pre-2015 and I did not find direct noise-versus-modality experiments in warehouses.

### Cited Findings
- Spiral errors / hyperarticulation (Oviatt, Levow): hyperarticulate speech appears to be both a reaction to recognition failure and a potential cause of further failure, "a cycle of recognition failure"; during voice correction users lengthen segments and pauses and use more final falling contours. (snippet) — [Levow, Predicting hyperarticulate speech](https://faculty.washington.edu/levow/papers/Speech_Communication_98/speechjournal.pdf), [Oviatt/Levow LS98](https://faculty.washington.edu/levow/papers/LS98.pdf)
- A dictation-correction study found instructing users to avoid hyperarticulation reduced the behaviour but did not improve recognition (snippet; methods unconfirmed). — [ResearchGate: Speech and speech recognition during dictation corrections](https://www.researchgate.net/publication/221490023_Speech_and_speech_recognition_during_dictation_corrections)
- Suhm et al., Multimodal Error Correction for Speech User Interfaces (TOCHI): unimodal repair by respeaking is less accurate than multimodal repair, and multimodal correction is faster than respeaking; skilled-typist keyboard/mouse correction was still faster than speech+pen multimodal correction. Respeaking is attributed partly to the Lombard-type change in how people speak after being misunderstood. (snippet; Suhm is the primary source, a patent summary frames it more strongly) — [Suhm TOCHI](https://www.cs.cmu.edu/~cpof/papers/suhm_tochi.pdf)
- Related: interactive recovery from recognition errors in speech UIs (KIT) — listed, not read. — [KIT ISL PDF](https://isl.iar.kit.edu/downloads/InteractiveRecoveryFromSpeechRecognitionErrorsInSpeechUserInterfaces.pdf)
- Patel et al. CHI 2009 (Gujarat farmers, 45 participants, between-subjects, most with under eighth-grade education): share of tasks rated difficult was 49% for speech vs 30% for touch-tone (p<0.05); recognition accuracy 94%; completion fell from 67% to 42% when 1+ recognition errors occurred (snippet noted the slide wording is ambiguous). A 2010 follow-up (Avaaj Otalo) reports users preferred numeric input over speech. (snippet) — [Patel CHI 2009](https://hci.stanford.edu/publications/2009/chi2009_patel.pdf), [talk slides](https://hci.stanford.edu/publications/2009/chi_talk_patel.pdf), [Avaaj Otalo 2010](https://collablab.northwestern.edu/CollabolabDistro/nucmc/PatelEtAl-AvaajOtalo-VoiceForumForSmallFarmers-2010.pdf)
- Noise: Lombard effect (speakers change effort in noise) is the same mechanism discussed for post-error respeaking. (snippet, search-engine synthesis, not a single cited experiment)

### Inferences
- For hands-busy users, a tap/keypad fallback after one failed re-speak (cap retries at 1-2) avoids spirals; a numeric-entry or tap-to-pick-from-N-best repair avoids the acoustic channel entirely. Hands-busy constraint may limit taps, so a single large target or headset button is a practical analogue; not evidenced here.
- Repair should not ask for the same utterance verbatim; offer N-best/alternative choices, or switch channel. (Extrapolation from Suhm/Oviatt.)
- Metrics: re-prompt count per field, spiral rate (3+ consecutive failures), channel-switch rate, time-to-correct.

### Gaps
- No modern (post-2015) studies on repair modality with neural ASR; no warehouse-specific noise-by-modality experiment found.
- Suhm and Oviatt/Levow numbers not extracted (full text not read).
- No evidence found on tap vs typing for gloved/hands-busy users.

## 4. "Reflex yes" and automation bias when a prompt shows the expected value; blind (double-blind) counting

### Takeaway
There is solid general evidence of automation bias and acceptance of displayed values (including users accepting misparsed values in a conversational interface), and practitioner and GAO guidance recommending blind counts. I found no rigorous experiment comparing blind vs informed counts in receiving, and no study of reflex-yes in voice confirmation specifically.

### Cited Findings
- Cardiff study, "Automation bias with a conversational interface: user confirmation of misparsed information": participants could accept or reject the agent's interpretation; misparses occurred when the agent misinterpreted and the user erroneously accepted; authors suspected automation bias/complacency because the interpretation was generally correct (92%). (snippet) — [ORCA Cardiff](https://orca.cardiff.ac.uk/id/eprint/99164/)
- Parasuraman and Manzey review: in one study 80% of participants followed a false recommendation due to insufficient verification, and participants tended to report system values that would be expected if the aid were correct. (snippet) — [Complacency and Bias in Human Use of Automation](https://depositonce.tu-berlin.de/bitstreams/cafd2873-814b-4c59-bab1-addd42e249d2/download)
- Warnings about possible errors can mitigate acceptance in some studies, but one review states this has not been clearly shown to protect decision quality; in a pathology study almost no physicians revised decisions when AI confirmed their incorrect diagnosis (two-thirds of errors). (snippets) — [Springer 2026](https://link.springer.com/article/10.1186/s41235-026-00726-w), [arXiv 2411.01007](https://arxiv.org/pdf/2411.01007), [Frontiers 2023](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2023.1118723/full)
- Automation bias and verification complexity: systematic review exists (not read). — [ResearchGate](https://www.researchgate.net/publication/306067212_Automation_bias_and_verification_complexity_A_systematic_review)
- Blind counting: GAO executive guide GAO-02-447G lists "Perform Blind Counts" among key factors for accurate inventory records. (snippet) — [GAO-02-447G](https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-02-447G/html/GAOREPORTS-GAO-02-447G.htm)
- Practitioner/vendor claims: showing the expected number anchors counters toward it; blind receiving removes the anchor; blanket blind receiving can raise time and cost, so sampling a percentage of cartons/pallets is suggested; "99.9%" and "95-99% vs 67-85%" figures lack methodology and are unverified. (snippet, vendor/blog) — [Racklify](https://racklify.com/encyclopedia/blind-receiving-versus-standard-receiving-pros-cons-and-when-to-use-each/), [PackageX](https://packagex.io/blog/what-is-blind-receiving), [Uphance](https://uphance.com/blog/blind-inventory-counting/)
- Related, on confirmation frequency in agentic tasks: arXiv 2510.05307 "When Should Users Check? Modeling Confirmation Frequency" (listed, not read). — [arXiv](https://arxiv.org/html/2510.05307v4)

### Inferences
- If the prompt displays or speaks the expected value ("Confirm 24?"), a yes/no answer is the cheapest reply and plausibly inherits the anchoring found in automation-bias studies; asking for the value first (blind) and comparing in software is the safer default for quantity. This is an inference from analogous domains, not a tested voice-receiving result.
- Where a read-back confirmation is used, measure the "yes" rate and the error-catch rate (injected wrong values) to detect reflex yes; consider occasional deliberate seeded errors as a vigilance check and variable phrasing (cf. Lucas variable check strings).

### Gaps
- No controlled receiving/inventory experiment comparing blind and informed counts; no data on reflex-yes rates in voice confirmation; no evidence on optimal blind-sampling rates.
- GAO text not read in full.

## 5. Indian languages, low-literacy and multilingual users

### Takeaway
Evidence is sparse and dated for this setting: low-literate Indian users had more recognition rejections and found speech harder than keypad input, and ASR accuracy for Indian languages was reported low (roughly 50% for Hindi/Tamil in one old paper). Nothing found specific to warehouse numbers or code-mixed quantity entry.

### Cited Findings
- Patel et al. 2009: see section 3 (speech harder than touch-tone for mostly semi-literate Gujarati farmers; completion 42% vs 67% with errors; authors conclude less-educated users may have more difficulty recovering). (snippet) — [Patel CHI 2009](https://hci.stanford.edu/publications/2009/chi2009_patel.pdf)
- VideoKheti (CHI 2013): Hindi speech interface; lower-literacy users encountered more rejections than valid detections; higher-literacy users did well. (snippet) — [VideoKheti](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/Cuendet-CHI2013-VideoKheti-Final.pdf)
- Yammiyavar and Gangopadhyay (ICoRD 2009) give about 50% recognition accuracy for Hindi and Tamil and recommend tolerance for spoken variation. (snippet, second-hand; old figure) — [Designing a speech based mobile interface for the low literate](https://www.academia.edu/732229/Designing_a_speech_based_mobile_interface_for_the_low_literate)
- Medhi et al. cross-country study (India, Kenya, Philippines, South Africa) found text interfaces unusable for first-time low-literacy users. (snippet) — [Designing mobile interfaces for novice and low-literacy users](https://www.researchgate.net/publication/234829313_Designing_mobile_interfaces_for_novice_and_low-literacy_users), [ToCHI Medhi](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/ToCHI2711_Medhi.pdf)
- Recent Indian school chatbot study: nearly all students hit ASR errors, mostly on proper nouns and Hindi loanwords; Hindi/Hinglish handled inconsistently (school English-practice context, weakly comparable). (snippet) — [arXiv 2601.19304](https://arxiv.org/pdf/2601.19304)
- FormBharo (arXiv 2608.06027): voice form-filling agent for rural Maharashtra, closest to the use case; error results not seen. — [arXiv](https://arxiv.org/pdf/2608.06027)

### Inferences
- Numbers and units spoken in code-mixed form (Hindi/English number words) are a plausible weak point; design should accept several number-word forms and allow a numeric tap fallback. Not directly evidenced.
- Because less-literate users struggle more to recover from errors, fewer but better-targeted confirmations, an alternative non-spoken repair channel, and low retry caps are favoured.

### Gaps
- No modern, warehouse- or logistics-specific data on Indian-language ASR accuracy for digits/quantities; the 50% figure is old and second-hand.
- Patel recovery-design details and VideoKheti numbers not read; FormBharo findings not seen.
- No evidence on multilingual code-switching in digit entry.
