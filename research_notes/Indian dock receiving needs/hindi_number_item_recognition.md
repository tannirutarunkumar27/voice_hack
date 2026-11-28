# Rule-based recognition of Hindi/Hinglish spoken numbers, units and item names (keyless, offline)

Scope note: several reference hosts (Wikipedia, MDN, arxiv.org, aclanthology.org, cdn.amazon.science, alphacephei.com) were unreachable from this session (DNS blocked), so some papers are cited only via search-result summaries and are flagged as such. PyPI, GitHub (via WebFetch) and raw.githubusercontent.com were reachable, so library metadata and the actual Hindi number data files were inspected directly. "Own run" = experiment executed in this session; it is evidence, but on small n.

---

## 1. Hindi number-word system: complete 0-99 list, hundreds/thousands/lakh, and fractional words

### Takeaway
Hindi 11-99 are lexically irregular (no productive tens+units rule), so a parser needs a 100-entry lookup table plus a small grammar for sau/hazar/lakh/crore and the fraction words (sava, dedh, dhai, sadhe, paune). The Devanagari table below comes from the num2words Hindi module and cross-checks against the indic-punct ITN data; the Roman/Hinglish spellings are my own compilation, machine-checked against the Devanagari (96/100 auto-matched; the other 4 are an artefact of my checker's handling of the flap consonant ड़, not wrong spellings).

### Cited Findings
- num2words has a Hindi converter (`lang_HI.py`, class `Num2Word_HI`) with a 100-entry word list for 0-99, scale words, and merge rules; its comments record alternative spellings (e.g. सत्तानवे/सतानवे, उनासी/उन्नासी, छः/छह, पाँच/पांच). Scale words in that file: सौ (100), हज़ार (10^3), लाख (10^5), करोड़ (10^7), अरब (10^9), ख़रब (10^11); decimal point दशमलव, minus माइनस. — [num2words lang_HI.py](https://raw.githubusercontent.com/savoirfairelinux/num2words/master/num2words/lang_HI.py)
- That file is on GitHub master, but the PyPI release num2words 0.5.14 (2024-12-17) that I installed does NOT contain `lang_HI.py` (own run: `NotImplementedError` for `lang='hi'`; module listing has no HI). PyPI metadata: LGPL. — [num2words on PyPI](https://pypi.org/pypi/num2words/json); [repo README lists `hi`](https://github.com/savoirfairelinux/num2words)
- The indic-punct project (Hindi ITN via WFST grammars, MIT licence) ships Hindi number data as TSV (`hi/data/numbers/hindi_tens.tsv`, `teen.tsv`, `digit.tsv`, `ties.tsv`, `thousands.tsv`, `magnitudes.tsv`). Its Hindi spellings differ in places from num2words (e.g. 33 तेंतीस vs तैंतीस, 41 एकतालीस vs इकतालीस, 42 बायलीस vs बयालीस, 51 इक्यबन vs इक्यावन, 19 उन्निस vs उन्नीस, 18 आट्ठारह vs अट्ठारह), showing that real data contains spelling variants a matcher must tolerate. Grep of its Hindi data found no entries for सवा/डेढ़/ढाई/साढ़े/पौने (fraction words are not covered by that ITN data). — [indic-punct repo (MIT)](https://github.com/Open-Speech-EkStep/indic-punct); [indic-punct sdist on PyPI](https://pypi.org/pypi/indic-punct/json) (own inspection of v2.1.4 files)
- Fraction words: dedh (डेढ़) = 1.5 and dhai (ढाई) = 2.5 are fixed words; sava (सवा) = +1/4 (1.25 = sava ek); sadhe (साढ़े) = +1/2 and is used with 3 or more (sadhe teen = 3.5); paune (पौने) = minus 1/4 ("paune 4" = 3.75 / time 3:45). Spellings vary (sava/sawa, paune/pone). Usage is mostly spoken/market Hindi. — [A Door Into Hindi lesson 14](https://taj.oasis.unc.edu/Hindi.Less.14/grammar04.html); [Adha, Dedh, Sawa (Awal English)](https://www.awalenglish.com/adha-dedh-sawa-fraction-words-in-english/); [Fractional numerals (tplsites)](https://tplsites.s3.amazonaws.com/resources/HINin-ENGus/grammar/Fractional_Numerals.htm)

### Data table A: 0-100 (Devanagari from num2words `lang_HI.py` primary forms; Roman = my compilation, variants comma-separated; use all variants as aliases)

| n | Devanagari | Roman / Hinglish |
|---|---|---|
| 0 | शून्य | shunya, zero |
| 1 | एक | ek |
| 2 | दो | do |
| 3 | तीन | teen, tin |
| 4 | चार | char |
| 5 | पाँच | paanch, panch |
| 6 | छः (छह) | chhah, chhe, chah |
| 7 | सात | saat, sat |
| 8 | आठ | aath, ath |
| 9 | नौ | nau |
| 10 | दस | das |
| 11 | ग्यारह | gyarah, igyarah |
| 12 | बारह | barah |
| 13 | तेरह | terah |
| 14 | चौदह | chaudah |
| 15 | पंद्रह | pandrah |
| 16 | सोलह | solah |
| 17 | सत्रह | satrah |
| 18 | अट्ठारह (अठारह) | atharah, athaarah |
| 19 | उन्नीस | unnis, unnees |
| 20 | बीस | bees |
| 21 | इक्कीस | ikkis, ikkees |
| 22 | बाईस | baais, bais, baees |
| 23 | तेईस | teis, teees |
| 24 | चौबीस | chaubis, chaubees |
| 25 | पच्चीस | pachchis, pachis, pachees |
| 26 | छब्बीस | chhabbis, chhabbees |
| 27 | सत्ताईस | sattais, sattaees |
| 28 | अट्ठाईस | atthais, atthaees |
| 29 | उनतीस | untees, unatis, untis |
| 30 | तीस | tees, tis |
| 31 | इकत्तीस | ikattis, iktis |
| 32 | बत्तीस | battis |
| 33 | तैंतीस | taintis, tentis |
| 34 | चौंतीस | chauntis |
| 35 | पैंतीस | paintis |
| 36 | छत्तीस | chhattis |
| 37 | सैंतीस | saintis |
| 38 | अड़तीस | adtis, artis |
| 39 | उनतालीस | untalis, unchalis |
| 40 | चालीस | chalis |
| 41 | इकतालीस | iktalis, ikatalis |
| 42 | बयालीस | bayalis, bayalees |
| 43 | तैंतालीस | taintalis, tentalis |
| 44 | चौवालीस | chauvalis, chaualis |
| 45 | पैंतालीस | paintalis |
| 46 | छियालीस | chhiyalis |
| 47 | सैंतालीस | saintalis |
| 48 | अड़तालीस | adtalis, artalis |
| 49 | उनचास | unchas |
| 50 | पचास | pachas |
| 51 | इक्यावन | ikyavan, ikyawan |
| 52 | बावन | bavan, baavan |
| 53 | तिरेपन (तिरपन) | tirpan, tirepan |
| 54 | चौवन | chauvan, chauwan |
| 55 | पचपन | pachpan |
| 56 | छप्पन | chhappan |
| 57 | सत्तावन | sattavan |
| 58 | अट्ठावन | atthavan |
| 59 | उनसठ | unsath |
| 60 | साठ | saath |
| 61 | इकसठ | iksath |
| 62 | बासठ | baasath, basath |
| 63 | तिरसठ | tirsath |
| 64 | चौंसठ | chaunsath |
| 65 | पैंसठ | painsath |
| 66 | छियासठ | chhiyasath |
| 67 | सड़सठ | sadsath, sarsath |
| 68 | अड़सठ | adsath, arsath |
| 69 | उनहत्तर | unhattar |
| 70 | सत्तर | sattar |
| 71 | इकहत्तर | ikhattar |
| 72 | बहत्तर | bahattar |
| 73 | तिहत्तर | tihattar |
| 74 | चौहत्तर | chauhattar |
| 75 | पचहत्तर | pachhattar, pachattar |
| 76 | छिहत्तर | chhihattar |
| 77 | सतहत्तर | satahattar |
| 78 | अठहत्तर | athahattar |
| 79 | उनासी (उन्नासी) | unyasi, unasi |
| 80 | अस्सी | assi |
| 81 | इक्यासी | ikyasi |
| 82 | बयासी | bayasi |
| 83 | तिरासी | tirasi |
| 84 | चौरासी | chaurasi |
| 85 | पचासी | pachasi |
| 86 | छियासी | chhiyasi |
| 87 | सतासी | sattasi, satasi |
| 88 | अट्ठासी | atthasi |
| 89 | नवासी | navasi, nawasi |
| 90 | नब्बे | nabbe |
| 91 | इक्यानवे | ikyanve |
| 92 | बानवे | banve |
| 93 | तिरानवे | tiranve |
| 94 | चौरानवे | chauranve |
| 95 | पचानवे | pachanve |
| 96 | छियानवे | chhiyanve |
| 97 | सत्तानवे (सतानवे) | sattanve |
| 98 | अट्ठानवे | atthanve |
| 99 | निन्यानवे | ninyanve, ninnanve |
| 100 | सौ | sau |

Extra Devanagari variants seen in sources (add as aliases): छह, पांच, अठारह, उन्निस, आट्ठारह, इकीस, तेइस, बतीस, इकतीस, छतीस, तेंतीस, एकतालीस, बायलीस, चवालीस, छयालिस, तैतालीस, इक्यबन, तिरपन, अठावन, सतावन, उनहतर, इकहतर, बहतर, तिहतर, चौहतर, पचहतर, छिहतर, सतहतर, अठहतर, उन्नासी. (From the `# alternative` comments in num2words and the indic-punct TSVs.)

### Data table B: scale and fraction words (Roman = my compilation; semantics per sources above)

| Word (Roman) | Devanagari | Value / rule |
|---|---|---|
| sau, so (ASR) | सौ | x100; "do sau" = 200; "ek sau pachas" = 150; leading "ek" optional ("sau rupaye") |
| hazar, hazaar, hajar | हज़ार | x1,000 |
| lakh, lac | लाख | x100,000 |
| crore, karod | करोड़ | x10,000,000 |
| dedh | डेढ़ | 1.5 standalone; "dedh sau" = 150; "dedh hazar" = 1500 (multiplies the scale word, not the 100) |
| dhai, dhaai, adhai | ढाई | 2.5 standalone; "dhai sau" = 250; "dhai hazar" = 2500 |
| sava | सवा | +0.25: "sava ek" = 1.25; "sava sau" = 125; "sava do" = 2.25; "sava lakh" = 125,000 |
| sadhe | साढ़े | +0.5, normally with a number >= 3: "sadhe teen" = 3.5; "sadhe teen sau" = 350; "sadhe char hazar" = 4500 |
| paune | पौने | -0.25: "paune do" = 1.75; "paune char" = 3.75; "paune do sau" = 175; "paune sau" = 75 |
| aadha, adha | आधा | 0.5 ("aadha kilo") |
| pauna | पौना | 0.75 ("pauna kilo") |
| paav / pav | पाव | quarter-seer (0.25 kg in market usage) -- my knowledge, not sourced |

### Inferences
- Parser algorithm (standard Indian-system positional grammar, my design): tokenise -> map each token via table A/B (after Devanagari digit conversion and spelling canonicalisation) -> evaluate: `value = sum(group_value * scale)` for scales crore > lakh > hazar > sau, where each group is a 0-99 lookup or fraction phrase. Fraction rule: `sava/sadhe/paune X` applies to the unit directly after: if followed by a scale word (sau/hazar/lakh) then `(X ± fraction) * scale`; "sadhe teen sau" = 3.5*100 = 350. Standalone dedh/dhai = 1.5/2.5 times a following scale or unit ("dedh kilo" = 1.5 kg).
- Ambiguity to flag: "sava sau" (125) vs "sava" + "sau rupaye" is rare, but "do sau pachas" (250) vs "do, sau, pachas" lists need a stop rule: after a scale word, a following 0-99 token continues the number unless a unit/item word intervenes.
- Confusable pairs (teen/ty style, my inference from the table): 15 pandrah / 50 pachas, 16 solah / 60 saath, 17 satrah / 70 sattar, 18 atharah / 80 assi, 19 unnis / 90 nabbe, 7 saat / 60 saath, 9 nau / 90 nabbe. Tens-vs-teens and saat/saath errors are the most dangerous for a dock; treat numbers >= 15 as "confirm if low confidence".
- English number words must also be parsed (Hinglish speakers say "fifty kilo"); word2number (MIT, English only, last release 2017-06-02 per [PyPI](https://pypi.org/pypi/word2number/json)) is stale and does not cover Hindi, so write a small own English table (the grammar is the same).
- Because num2words 0.5.14 lacks Hindi, do not depend on pip for the Hindi list; copy the table above into the app.

### Gaps
- No single authoritative Roman-spelling list was reachable (Wikipedia and Wiktionary blocked); the Roman column is my compilation, only machine-checked for consonant-skeleton consistency with the Devanagari, not against a published Roman source. Validate it against real ASR/typing logs.
- Regional/rural variants (e.g. Bhojpuri/Haryanvi number words) not researched.
- "paav", "pauna", "aadha" semantics not sourced.

---

## 2. How speech recognisers (Chrome Web Speech hi-IN / en-IN) render Hindi numbers

### Takeaway
I found no published or documented description of Chrome hi-IN number rendering; the script (digits vs Devanagari words vs Roman words) must be treated as unknown and mixed, and the app should normalise all of them. What is documented: Chrome's recognition is server-based by default, with an opt-in on-device mode in newer Chrome, and code-switching ASR research reports that English words may appear in native or Latin script.

### Cited Findings
- By default, speech recognition in Chrome uses a server-based engine: audio is sent to a web service, so it does not work offline. `SpeechRecognition.processLocally = true` (default false, experimental) opts into on-device recognition, which needs a one-time language-pack download per language. — [MDN processLocally](https://developer.mozilla.org/docs/Web/API/SpeechRecognition/processLocally); [Chrome intent to ship: on-device Web Speech](https://groups.google.com/a/chromium.org/g/blink-dev/c/VNOok2dbmHM)
- A Chrome AI forum post says on-device recognition is supported from Chrome 139; `SpeechRecognition.available()` / `install()` check and trigger the language pack; a Chromium developer reply says on-device Web Speech was disabled on ChromeOS because the implementation was incomplete. Caniuse lists Edge 139+; Firefox unsupported. — [Chrome AI dev preview thread](https://groups.google.com/a/chromium.org/g/chrome-ai-dev-preview-discuss/c/Rlyc2uAsFCY); [caniuse processLocally](https://caniuse.com/mdn-api_speechrecognition_processlocally)
- Chrome, Edge and Safari expose the API as `webkitSpeechRecognition`; results have `transcript` and `confidence` per alternative, interim and final results exist. — [Using the Web Speech API (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API) (via search summary; page not fetched)
- Multilingual/code-switching ASR challenge paper (Hindi-English, Bengali-English): per its search-result summary, ASR predictions of English words may be in the native script or the Latin script. Not specific to numbers. — [arXiv 2104.00235](https://arxiv.org/pdf/2104.00235) (summary only; not fetched)
- Spoken-form to written-form conversion (inverse text normalisation, ITN) for Indic ASR output is done in practice with hand-written WFST grammars (indic-punct covers 11 Indic languages incl. Hindi; Vakyansh uses the same for numbers). This indicates raw ASR output often contains spoken-form number words that must be converted. — [indic-punct arXiv 2203.16825](https://arxiv.org/abs/2203.16825); [Vakyansh arXiv 2203.16512](https://arxiv.org/pdf/2203.16512) (search summaries)
- A search for papers on Hindi numerals in code-switched ASR found none specific to the topic; a data-driven ITN paper notes Hindi compound numerals are not space-separated like English ones (per search summary). — [arXiv 2207.09674](https://arxiv.org/pdf/2207.09674.pdf)

### Inferences
- Normaliser design (robust to all plausible forms): (1) map Devanagari digits ०-९ to ASCII; (2) unicode-normalise (NFC; handle nukta variants ड़ vs ड + ़, and chandrabindu/anusvara variants पाँच/पांच); (3) transliterate Devanagari word tokens to a Roman canonical key, or alternatively map both scripts to the canonical key; (4) split fused tokens ("दोसौ", "dosau", "doSau") by longest-match against table A/B; (5) accept already-numeric tokens, and glued forms like "50kg"/"50किलो".
- Likely mixed outputs (my expectation, unverified): digits for numbers it recognises as quantities ("50"), Devanagari words for Hindi-sounding words ("पचास"), Latin for English loanwords ("kilo", "rice"). The en-IN engine will likely output English-spelled approximations of Hindi words ("pachas" -> "Pachas"/"pass", "do" -> "do", "sau" -> "so") -- a hi-IN vs en-IN A/B test is needed.
- High-risk homophones in en-IN output: do/due, sau/so/saw, saat/sat/sought, teen/ten/teen, nau/now/no, char/chair/char, das/dus/does, ek/Eck, chhe/she/shay. Add these as alias entries for the number table when the language is en-IN, with context rules (only accept if adjacent to unit/item word).
- Cannot rely on `confidence` alone: Chrome reports confidence per alternative but its calibration for Hindi is undocumented; use it only as a weak extra signal and read `maxAlternatives` (e.g. 5) to run the number parser on every alternative and prefer the alternative that parses.

### Gaps
- No documentation or paper found on exact hi-IN/en-IN number rendering in Chrome; needs a logging experiment (see section 5).
- Could not fetch the MDN, Chrome developer blog, and the W3C/WICG spec pages (blocked), so details like `maxAlternatives` and confidence semantics are from search summaries.
- No source found for on-device hi-IN language-pack availability or accuracy.

---

## 3. Matching mis-transcribed item names to a small closed vocabulary

### Takeaway
For a closed vocabulary of short names, the reliable approach is: canonicalise spelling (collapse vowel length, w/v, ph/f, doubled letters, chh/ch, final h) -> exact alias lookup -> normalised edit distance with a top-1 score threshold AND a top-1/top-2 margin -> otherwise ask. Plain Soundex/Jaro-Winkler on raw strings are unreliable on 3-5 letter names. Indic-specific Soundex variants exist but are validated on names, not item words.

### Cited Findings
- IndicSOUNDEX (Amazon Alexa AI, DiPersio) covers nine Indic languages plus English and encodes sounds by distinctive articulatory features rather than American Soundex's coarse letter groups; the NLP4ConvAI 2020 paper uses it to normalise ASR inconsistencies and code-switching in an NLU model, alongside ISO-15919 as an alternate representation. — [IndicSOUNDEX paper PDF](https://cdn.amazon.science/86/4e/ebc49f01492d89307dbb45d0faf2/indicsoundex-algorithm-for-text-matching.pdf); [ACL Anthology copy](https://preview.aclanthology.org/moar-dois/2020.nlp4convai-1.1.pdf) (search summary only; I could not open either PDF, and the equivalence of the two is the summariser's inference)
- Other Indic Soundex variants: SoundexHindi (Hindi written in English, SSRN 2020); Chaware and Rao (2011) rule-based Hindi/Marathi phonetic matching reported better than Soundex and Q-gram; Shah (IJCSEA 2014) adaptation for Hindi/Gujarati names. — [SSRN](https://papers.ssrn.com/author=3579322); [CSEIJ paper](https://www.airccse.org/journal/cseij/papers/0811cseij02.pdf); [IJCSEA 2014](https://airccse.org/journal/ijcsea/papers/4314ijcsea03.pdf)
- PyPI `indic-soundex` 0.1.0 (2026-01-16, MIT, pure stdlib, single file, Python >=3.8): handles aspirates (bh, dh, kh...), ksh/gy, w->v, q->k, f->ph, vowel merges (aa->a, ee->i, oo->u, ai->e, au->o); codes like Krishna and Krushna -> K625; targeted at personal names; v0.1.0 is one release from a single author. — [PyPI](https://pypi.org/pypi/indic-soundex/json)
- Own run (n=14 probe pairs, item-like words vs vocab of 15 entries, rapidfuzz 3.14.6 + jellyfish 1.3.0): 
  - Jaro-Winkler on raw strings gave correct top-1 in most cases but with scores 0.67-0.94, and wrong or weak on shakkar->sugar (0.68), rais->rice (0.67), tail->tel (0.75, correct but low).
  - Collision risk on short names: JW(tel, til)=0.80, JW(tel, tea)=0.82, JW(dal, dahi)=0.78, whereas true misspellings score similar: JW(dall, dal)=0.94, JW(aata, atta)=0.85. Raw JW thresholds cannot separate these cleanly for 3-letter words.
  - After canonicalisation (aa->a, ee->i, oo->u, w->v, ph->f, sh->s, ch->c, collapse repeated letters) normalised Levenshtein similarity returned 1.0 for aata->atta, chaaval->chawal, dall/daal->dal, tell->tel, suji->sooji, chini->cheeni; this is the strongest single step.
  - Classic Soundex (jellyfish) failed on vowel-spelling variation: chaaval=C140 vs chawal=C400 (mismatch), but matched dall/dal, tail/tel (T400=T400). Metaphone: tail/tel both TL, dal/dall both TL, but chaaval -> XFL vs chawal -> XWL (mismatch); metaphone is English-oriented and conflates dal/tal/tel.
  Reproduce with the code in Inferences. — own run
- Library facts: rapidfuzz MIT, Python >=3.11, 3.14.6 released 2026-08-30 on PyPI, supports ratio/WRatio/partial_ratio/token ratios, JaroWinkler and Levenshtein distance modules; jellyfish 1.3.0 (2026-10-16, MIT, Python >=3.11) offers soundex, metaphone, nysiis, match_rating_codex plus Levenshtein/Jaro; the repo page does not say phonetic functions are English-only (they are designed for English names -- inference). — [rapidfuzz GitHub](https://github.com/rapidfuzz/RapidFuzz); [rapidfuzz PyPI](https://pypi.org/pypi/rapidfuzz/json); [jellyfish GitHub](https://github.com/jamesturk/jellyfish); [jellyfish PyPI](https://pypi.org/pypi/jellyfish/json)
- indic-transliteration: MIT, PyPI 2.3.83 (2026-11-26, actively released); schemes include Devanagari, ITRANS, Harvard-Kyoto, Velthuis, IAST, OPTITRANS, etc.; API `transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)`. Own run: it does NOT delete the inherent schwa: "चावल" -> `cAvala`, "पचास" -> `pachAsa`, "दो सौ पचास किलो आटा" -> `do sau pachAsa kilo ATA`; and long vowels come out as capitals, so you must post-process (lowercase, long-vowel collapse, schwa-deletion rule) before comparing to Hinglish spellings. — [GitHub](https://github.com/indic-transliteration/indic_transliteration); [PyPI](https://pypi.org/pypi/indic-transliteration/json)
- aksharamukha 2.3 (2024-10-14), GNU AGPL-3.0 on PyPI -- the copyleft network licence may be unsuitable for a proprietary app. — [PyPI](https://pypi.org/pypi/aksharamukha/json)
- indic-nlp-library 0.92 (2023-05-15, MIT) is another Indic text tool; pyphonetics 0.5.3 (2020, MIT) and abydos 0.5.0 (2020, GPLv3+) are stale. — [PyPI indic-nlp-library](https://pypi.org/pypi/indic-nlp-library/json); [pyphonetics](https://pypi.org/pypi/pyphonetics/json); [abydos](https://pypi.org/pypi/abydos/json)

### Inferences
- Recommended pipeline (own design, thresholds provisional because based on n=14 own probes):
  1. Script unify: Devanagari token -> ITRANS via indic-transliteration; then canonicalise.
  2. Canonical key: lowercase; `aa->a, ee/ii->i, oo/uu->u, ai/ei->e?`(only if alias table shows need), `w->v, ph->f, chh->c, ch->c, sh/shh->s, kh->k`, collapse doubled letters, strip trailing 'a'/'h' (schwa), map ITRANS capitals (A, I, U, T, D, N) to lowercase equivalents.
  3. Exact hit on canonical alias table (include Devanagari spellings, Roman variants, English names: atta/aata/आटा/flour; chawal/चावल/rice; cheeni/चीनी/shakkar/sugar; tel/तेल/oil; namak/नमक/salt; dal/दाल/lentil; etc.) -> accept.
  4. Else compute normalised Levenshtein (rapidfuzz `Levenshtein.normalized_similarity`) against all canonical aliases; accept only if top >= 0.85 AND top - second_best (distinct items) >= 0.15 AND (for canonical names <= 4 chars) edit distance <= 1; otherwise "ask" with the top 2-3 candidates.
  5. Use phonetic codes only as a tie-breaker/candidate generator (e.g. jellyfish metaphone equality adds +0.05), never as sole accept evidence; use character-bigram similarity (rapidfuzz `fuzz.ratio` on bigrams or Jaccard) as a second opinion for longer names (>= 6 chars).
- Why asking matters: with a ~15-50 item closed set, short names (dal, tel, til, dahi, tea) lie within 1 edit of each other; a wrong accept is worse than a prompt. Treat candidates within 1 edit of each other as a "confusable group" in the vocabulary and always ask (or require the exact alias) for that group; compute these groups automatically at build time (all pairs with normalised similarity >= 0.7).
- Prefer rapidfuzz (MIT, active, fast, pure wheels) + own transliteration step; use indic-soundex only if you need names; avoid aksharamukha (AGPL) unless licence is acceptable; jellyfish only as an auxiliary.
- Accent/lexical items to include as aliases beyond spelling: Hindi vs English synonyms (cheeni/sugar/shakkar, chawal/rice, tel/oil, namak/salt, doodh/milk), and unit words (see Data table C).

### Data table C: units and container words likely in dock speech (my compilation, unsourced; verify with the real vocabulary)

| Unit | Roman / aliases | Devanagari |
|---|---|---|
| kilogram | kilo, kg, kilogram, kele? (ASR) | किलो, किलोग्राम |
| gram | gram, gm, garam (ASR) | ग्राम |
| quintal | quintal, kwintal | क्विंटल |
| litre | litre, liter, ltr | लीटर |
| piece | piece, pcs, nag, number | पीस, नग |
| packet | packet, pkt, pyaket | पैकेट |
| carton / box | carton, box, peti | कार्टन, बॉक्स, पेटी |
| sack / bag | bori, bora, bag, thaila | बोरी, बोरा, बैग, थैला |
| tin / can | tin, dabba, canister | टिन, डब्बा |
| dozen | dozen, darjan | दर्जन |
| bundle | bundle, gaddi, bandal | गड्डी, बंडल |
| drum | drum, dram | ड्रम |

### Gaps
- Could not open the IndicSOUNDEX PDF: exact code design, length, and its measured accuracy figures are not captured; claims come from search summaries.
- No published evaluation of Soundex/Metaphone/Jaro-Winkler on short Hinglish item names; my probe (n=14) is too small for threshold calibration.
- Thresholds above (0.85 / 0.15 margin) are starting points, not validated.
- No vocabulary of the real dock items provided to me.

---

## 4. Offline Python libraries (licence, maintenance) and speech-to-text options

### Takeaway
A complete keyless stack is feasible with MIT-licensed rapidfuzz and indic-transliteration plus a hand-copied Hindi number table; num2words' Hindi module is on GitHub master only and LGPL; Vosk gives offline Hindi ASR (Apache-2.0) as a fallback to Chrome's server-based recognition, but its model details could not be verified here.

### Cited Findings
| Library | Version / date (PyPI) | Licence | Offline? | Relevance / status | Source |
|---|---|---|---|---|---|
| rapidfuzz | 3.14.6, 2026-08-30 | MIT | yes, Python >=3.11 | edit distance, Jaro-Winkler, token/partial ratios; active (960 commits; maintenance-sponsor appeal on README) | [GitHub](https://github.com/rapidfuzz/RapidFuzz), [PyPI](https://pypi.org/pypi/rapidfuzz/json) |
| jellyfish | 1.3.0, 2026-10-16 | MIT | yes | soundex, metaphone, nysiis, MRA; English-oriented | [GitHub](https://github.com/jamesturk/jellyfish), [PyPI](https://pypi.org/pypi/jellyfish/json) |
| indic-transliteration | 2.3.83, 2026-11-26 | MIT | yes | Devanagari<->ITRANS/HK/IAST; no schwa deletion (own run) | [GitHub](https://github.com/indic-transliteration/indic_transliteration), [PyPI](https://pypi.org/pypi/indic-transliteration/json) |
| aksharamukha | 2.3, 2024-10-14 | AGPL-3.0 | yes | script conversion; copyleft | [PyPI](https://pypi.org/pypi/aksharamukha/json) |
| indic-soundex | 0.1.0, 2026-01-16 | MIT | yes, stdlib only | name-oriented phonetic code; single release | [PyPI](https://pypi.org/pypi/indic-soundex/json) |
| num2words | 0.5.14, 2024-12-17 (release lacks `hi`; `lang_HI.py` on master) | LGPL | yes | number -> words only (Hindi included on master); not words -> number | [PyPI](https://pypi.org/pypi/num2words/json), [lang_HI.py](https://raw.githubusercontent.com/savoirfairelinux/num2words/master/num2words/lang_HI.py) |
| word2number | 1.1, 2017-06-02 | MIT | yes | English only; stale | [PyPI](https://pypi.org/pypi/word2number/json) |
| indic-punct | 2.1.4 (PyPI); repo 133 commits | MIT | yes (NeMo WFST dependency; heavy) | Hindi ITN data TSVs reusable as word lists; grammar needs pynini/NeMo | [GitHub](https://github.com/Open-Speech-EkStep/indic-punct), [PyPI](https://pypi.org/pypi/indic-punct/json) |
| vosk (Python) | 0.3.45, 2022-12-14 on PyPI | Apache-2.0 (classifier; repo says Apache-2.0) | yes, offline Kaldi toolkit; Hindi and Indian English listed | models ~50 MB small class; "reconfigurable vocabulary" mentioned but not documented on the repo page | [GitHub](https://github.com/alphacep/vosk-api), [PyPI](https://pypi.org/pypi/vosk/json) |
| indic-nlp-library | 0.92, 2023-05-15 | MIT | yes | general Indic text tools | [PyPI](https://pypi.org/pypi/indic-nlp-library/json) |

- indic-transliteration repo includes an `indic_transliteration_unmaintained` folder and a docs link flagged "might be broken", but PyPI shows a release on 2026-11-26. — [GitHub](https://github.com/indic-transliteration/indic_transliteration)

### Inferences
- Vosk model names/sizes (from my memory, unverified here): a small Hindi model of ~40-50 MB and a large one of ~1.5 GB, both Apache-2.0; the Vosk "grammar" feature (restricting recognition to a word list) is an established Kaldi/Vosk capability that would suit a closed vocabulary but was not verifiable here. Verify at alphacephei.com/vosk/models before relying on it. PyPI's vosk release is from 2022 (the GitHub project may be newer).
- If the browser app must be keyless AND offline, Chrome `processLocally` (Chrome 139+, language pack download) is the browser-native route; otherwise audio goes to Google's service by default (keyless but online). Both are keyless; only on-device is private/offline.
- For a pure JS/browser app, the Python libs are references: port the table + canonicalisation + Levenshtein (about 30 lines) rather than depend on Python at runtime.

### Gaps
- Could not verify Vosk Hindi model sizes/WER or the grammar-restriction API (alphacephei.com blocked; GitHub vosk page lacks detail).
- No data on Whisper/other offline models (outside the asked list; not researched).
- Real maintenance status of jellyfish/rapidfuzz beyond PyPI release dates not checked.

---

## 5. Evaluation methodology: number of utterances/speakers and the wrong-and-unflagged rate with a confidence interval

### Takeaway
The headline metric should be the "wrong and unflagged" (silent error) rate = (system accepted a result without prompting AND result was incorrect) / all utterances; with zero observed errors you need about 300 utterances to claim an upper bound of ~1%, and ~1000 for ~0.3% (95%). Report the Wilson interval (not Wald), and resample by speaker.

### Cited Findings
- Own computation (Wilson 95% interval formula, z=1.96; script run in this session) for errors k out of n utterances:

| k errors | n | point | Wilson 95% CI | rule-of-three upper (3/n) |
|---|---|---|---|---|
| 0 | 100 | 0.0% | 0.00%-3.70% | 3.00% |
| 0 | 300 | 0.0% | 0.00%-1.26% | 1.00% |
| 0 | 500 | 0.0% | 0.00%-0.76% | 0.60% |
| 0 | 1000 | 0.0% | 0.00%-0.38% | 0.30% |
| 0 | 3000 | 0.0% | 0.00%-0.13% | 0.10% |
| 1 | 300 | 0.33% | 0.06%-1.86% | |
| 3 | 300 | 1.00% | 0.34%-2.90% | |
| 5 | 300 | 1.67% | 0.71%-3.84% | |
| 10 | 500 | 2.00% | 1.09%-3.64% | |

(These are my calculations; the formulas are standard statistics, not drawn from a fetched source.)

### Inferences
- Test-set design (my recommendation): n >= 300-500 scored utterances per recogniser configuration (hi-IN, en-IN) for the headline silent-error claim; >= 8-10 speakers (mixed gender, region/accents, quiet and noisy dock conditions), each reading a balanced script, because errors cluster by speaker; with few speakers, report the interval by cluster (speaker-level) bootstrap, and note Wilson assumes independent utterances (it understates uncertainty under clustering).
- Stratify the script: (a) all 0-99 once each (100) + hundreds/thousands/lakh and fraction phrases (dedh/dhai/sava/sadhe/paune) (about 60); (b) every vocabulary item in Hindi, Hinglish and English names (3 spellings each); (c) full sentences "teen bori chawal, paanch peti tel" with multiple items; (d) hard confusables (15/50, 16/60, 17/70, 18/80, 19/90, 7/60, 9/90); (e) noise, speech from a distance, and fast speech.
- Report separately: exact-correct and accepted, correct but asked (unneeded prompt rate), wrong and asked (good: caught), wrong and unflagged (the key risk), and not-understood. Also report per-class silent error (numbers vs items vs units) because averaging hides a weak class.
- Use the "flag" threshold as the lever: sweep it on a dev split (about 30%) and fix on a held-out test split; never tune on the final test data.
- Log harness for the Chrome/hi-IN question: record raw `event.results[i][j].transcript`, `confidence`, `lang`, `maxAlternatives` alternatives and timestamp for each utterance, plus operator-verified ground truth, so the script mix (digits/Devanagari/Roman) can be tabulated from real data. Also run each utterance under hi-IN and en-IN for a paired comparison (McNemar test on discordant pairs).

### Gaps
- No published benchmark found for Hindi/Hinglish dock-like utterances; the sample sizes above come from standard binomial statistics, not from field evidence.
- Speaker-clustering design effect for this task is unknown; a pilot with 3-4 speakers could estimate intra-class correlation.
