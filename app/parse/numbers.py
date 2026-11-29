"""
Hindi / Hinglish / English spoken-number parser.

A real grammar, not a first-token lookup:

  * 0-99 are single irregular words in Hindi (table below, Devanagari + Roman
    spelling variants), so they are looked up, not composed.
  * sau / hazar / lakh / crore are scales: "do sau pachas" = 250,
    "ek hazar paanch sau" = 1500.
  * Fraction words: dedh (1.5), dhai (2.5), sava (+1/4), sadhe (+1/2),
    paune (-1/4): "dedh sau" = 150, "sadhe teen sau" = 350, "paune do sau" = 175.
  * English words and bare digits (ASCII or Devanagari) are accepted too.

The one rule that matters on a dock: NEVER GUESS. Anything we cannot read as a
whole number (a bare "dedh", "sava do" = 2.25, a number too large) comes back
with value=None so the caller asks and the storekeeper types it.

Spelling variants are matched on a "skeleton" (lower-case, doubled letters
collapsed, aa/ee/oo folded), so chaaval/chawal-style variants hit the same row.
Devanagari is matched after removing nukta/chandrabindu differences.

Source for the 0-99 forms: num2words lang_HI.py and the indic-punct Hindi ITN
tables (see research_notes/). Roman spellings are our own compilation and
should be validated against real speech logs.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Optional, Tuple

MAX_VALUE = 10_000_000

# --- data: value | Devanagari variants | Roman variants --------------------
_TABLE = """
0 | शून्य | shunya zero
1 | एक | ek one
2 | दो | do two
3 | तीन | teen three
4 | चार | char chaar four
5 | पाँच पांच | paanch panch five
6 | छः छह छे | chhah chhe chah six
7 | सात | saat sat seven
8 | आठ | aath ath eight
9 | नौ | nau nine
10 | दस | das dus ten
11 | ग्यारह | gyarah eleven
12 | बारह | barah twelve
13 | तेरह | terah thirteen
14 | चौदह | chaudah fourteen
15 | पंद्रह पन्द्रह | pandrah pandra fifteen
16 | सोलह | solah sixteen
17 | सत्रह | satrah seventeen
18 | अट्ठारह अठारह आट्ठारह | atharah athaarah eighteen
19 | उन्नीस उन्निस | unnis unnees nineteen
20 | बीस | bees bis
21 | इक्कीस इकीस | ikkis ikkees ikis
22 | बाईस | baais bais baees
23 | तेईस तेइस | teis
24 | चौबीस | chaubis chaubees
25 | पच्चीस | pachchis pachis pachees pacchis
26 | छब्बीस | chhabbis chhabbees
27 | सत्ताईस | sattais sattaees
28 | अट्ठाईस | atthais atthaees
29 | उनतीस | untees unatis untis
30 | तीस | tees tis
31 | इकत्तीस इकतीस | ikattis iktis ikatis
32 | बत्तीस बतीस | battis
33 | तैंतीस तेंतीस | taintis tentis
34 | चौंतीस | chauntis
35 | पैंतीस | paintis
36 | छत्तीस छतीस | chhattis
37 | सैंतीस | saintis
38 | अड़तीस | adtis artis
39 | उनतालीस | untalis unchalis
40 | चालीस | chalis chaalis
41 | इकतालीस एकतालीस | iktalis ikatalis
42 | बयालीस बायलीस | bayalis bayalees
43 | तैंतालीस तैतालीस | taintalis tentalis
44 | चौवालीस चवालीस | chauvalis chaualis
45 | पैंतालीस | paintalis
46 | छियालीस छयालिस | chhiyalis
47 | सैंतालीस | saintalis
48 | अड़तालीस | adtalis artalis
49 | उनचास | unchas
50 | पचास | pachas pachaas pachhas
51 | इक्यावन इक्यबन | ikyavan ikyawan
52 | बावन | bavan baavan
53 | तिरेपन तिरपन | tirpan tirepan
54 | चौवन | chauvan chauwan
55 | पचपन | pachpan
56 | छप्पन | chhappan
57 | सत्तावन सतावन | sattavan
58 | अट्ठावन अठावन | atthavan
59 | उनसठ | unsath
60 | साठ | saath sath
61 | इकसठ | iksath
62 | बासठ | baasath basath
63 | तिरसठ | tirsath
64 | चौंसठ | chaunsath chausath
65 | पैंसठ | painsath
66 | छियासठ | chhiyasath
67 | सड़सठ | sadsath sarsath
68 | अड़सठ | adsath arsath
69 | उनहत्तर उनहतर | unhattar
70 | सत्तर | sattar
71 | इकहत्तर इकहतर | ikhattar
72 | बहत्तर बहतर | bahattar
73 | तिहत्तर तिहतर | tihattar
74 | चौहत्तर चौहतर | chauhattar
75 | पचहत्तर पचहतर | pachhattar pachattar
76 | छिहत्तर छिहतर | chhihattar
77 | सतहत्तर सतहतर | satahattar
78 | अठहत्तर अठहतर | athahattar
79 | उनासी उन्नासी | unyasi unasi
80 | अस्सी | assi
81 | इक्यासी | ikyasi
82 | बयासी | bayasi
83 | तिरासी | tirasi
84 | चौरासी | chaurasi
85 | पचासी | pachasi
86 | छियासी | chhiyasi
87 | सतासी | sattasi satasi
88 | अट्ठासी | atthasi
89 | नवासी | navasi nawasi
90 | नब्बे | nabbe
91 | इक्यानवे | ikyanve
92 | बानवे | banve
93 | तिरानवे | tiranve
94 | चौरानवे | chauranve
95 | पचानवे | pachanve
96 | छियानवे | chhiyanve
97 | सत्तानवे सतानवे | sattanve
98 | अट्ठानवे | atthanve
99 | निन्यानवे | ninyanve ninnanve
"""

# English tens: they compose with a following 1-9 ("twenty five").
_EN_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
            "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_EN_UNITS = {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine"}

# Scales: word -> multiplier.
_SCALES_ROMAN = {"sau": 100, "hundred": 100, "hazar": 1000, "hazaar": 1000,
                 "hajar": 1000, "hajaar": 1000, "thousand": 1000,
                 "lakh": 100_000, "lac": 100_000, "laakh": 100_000,
                 "crore": 10_000_000, "karod": 10_000_000}
_SCALES_DEV = {"सौ": 100, "हज़ार": 1000, "हजार": 1000, "लाख": 100_000,
               "करोड़": 10_000_000, "करोड": 10_000_000}

# Fraction words.
#   group-like (stand-alone value, may be followed by a scale): dedh, dhai, aadha, pauna
#   prefix (adds to the following group): sava +1/4, sadhe +1/2, paune -1/4
_GROUP_FRAC_ROMAN = {"dedh": Fraction(3, 2), "dedah": Fraction(3, 2),
                     "dhai": Fraction(5, 2), "dhaai": Fraction(5, 2),
                     "adhai": Fraction(5, 2),
                     "aadha": Fraction(1, 2), "adha": Fraction(1, 2),
                     "pauna": Fraction(3, 4)}
_GROUP_FRAC_DEV = {"डेढ़": Fraction(3, 2), "डेढ": Fraction(3, 2),
                   "ढाई": Fraction(5, 2), "आधा": Fraction(1, 2),
                   "पौना": Fraction(3, 4)}
_PREFIX_FRAC_ROMAN = {"sava": Fraction(1, 4), "sawa": Fraction(1, 4),
                      "sadhe": Fraction(1, 2), "saadhe": Fraction(1, 2),
                      "paune": Fraction(-1, 4), "pone": Fraction(-1, 4)}
_PREFIX_FRAC_DEV = {"सवा": Fraction(1, 4), "साढ़े": Fraction(1, 2),
                    "साढे": Fraction(1, 2), "पौने": Fraction(-1, 4)}

# Ordinary words that look like numbers but must never be read as one.
_NEVER_NUMBERS = {"tin", "so", "no", "to", "the", "a", "an", "and", "or", "che"}


def _skeleton(s: str) -> str:
    """Fold Roman spelling variants onto one key."""
    s = re.sub(r"[^a-z]", "", s.lower())
    for a, b in (("aa", "a"), ("ee", "i"), ("ii", "i"), ("oo", "u"), ("uu", "u"), ("w", "v")):
        s = s.replace(a, b)
    return re.sub(r"(.)\1+", r"\1", s)


def _dev_norm(s: str) -> str:
    """Fold Devanagari variants: drop nukta/ZWJ/ZWNJ, chandrabindu -> anusvara."""
    s = unicodedata.normalize("NFD", s)
    s = s.replace("़", "").replace("‍", "").replace("‌", "")
    s = s.replace("ँ", "ं")
    return unicodedata.normalize("NFC", s)


_ROMAN_WORDS: dict[str, int] = {}
_DEV_WORDS: dict[str, int] = {}
for _line in _TABLE.strip().splitlines():
    _n, _dev, _rom = (p.strip() for p in _line.split("|"))
    _val = int(_n)
    for _w in _dev.split():
        _DEV_WORDS.setdefault(_dev_norm(_w), _val)
    for _w in _rom.split():
        _ROMAN_WORDS.setdefault(_skeleton(_w), _val)
# teens / English words are part of the table above.

_ROMAN_SCALES = {_skeleton(k): v for k, v in _SCALES_ROMAN.items()}
_DEV_SCALES = {_dev_norm(k): v for k, v in _SCALES_DEV.items()}
_ROMAN_GFRAC = {_skeleton(k): v for k, v in _GROUP_FRAC_ROMAN.items()}
_DEV_GFRAC = {_dev_norm(k): v for k, v in _GROUP_FRAC_DEV.items()}
_ROMAN_PFRAC = {_skeleton(k): v for k, v in _PREFIX_FRAC_ROMAN.items()}
_DEV_PFRAC = {_dev_norm(k): v for k, v in _PREFIX_FRAC_DEV.items()}
_ROMAN_EN_TENS = {_skeleton(k): v for k, v in _EN_TENS.items()}
_ROMAN_EN_UNITS = {_skeleton(k) for k in _EN_UNITS}

_DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_TOKEN_RE = re.compile(
    r"[0-9०-९]+(?:,[0-9०-९]{2,3})*(?:\.[0-9]+)?"
    r"|[A-Za-z]+|[ऀ-ॣॱ-ॿ]+"      # not the danda or double danda (U+0964, U+0965) or digits
)


# --- tokens ----------------------------------------------------------------
@dataclass
class _Tok:
    text: str
    start: int
    end: int
    kind: str = "other"          # num | word | ent | scale | gfrac | pfrac | other
    value: Fraction = Fraction(0)
    english_unit: bool = False   # one..nine: may follow an English tens word


def _classify(text: str) -> tuple[str, Fraction, bool]:
    t = text.translate(_DEV_DIGITS)
    if t[0].isdigit():
        try:
            return "num", Fraction(t.replace(",", "")), False
        except (ValueError, ZeroDivisionError):
            return "other", Fraction(0), False
    if re.match(r"[A-Za-z]", t):
        low = t.lower()
        if low in _NEVER_NUMBERS:
            return "other", Fraction(0), False
        sk = _skeleton(low)
        if sk in _ROMAN_SCALES:
            return "scale", Fraction(_ROMAN_SCALES[sk]), False
        if sk in _ROMAN_PFRAC:
            return "pfrac", _ROMAN_PFRAC[sk], False
        if sk in _ROMAN_GFRAC:
            return "gfrac", _ROMAN_GFRAC[sk], False
        if sk in _ROMAN_EN_TENS:
            return "ent", Fraction(_ROMAN_EN_TENS[sk]), False
        if sk in _ROMAN_WORDS:
            return "word", Fraction(_ROMAN_WORDS[sk]), sk in _ROMAN_EN_UNITS
        return "other", Fraction(0), False
    d = _dev_norm(t)
    if d in _DEV_SCALES:
        return "scale", Fraction(_DEV_SCALES[d]), False
    if d in _DEV_PFRAC:
        return "pfrac", _DEV_PFRAC[d], False
    if d in _DEV_GFRAC:
        return "gfrac", _DEV_GFRAC[d], False
    if d in _DEV_WORDS:
        return "word", Fraction(_DEV_WORDS[d]), False
    return "other", Fraction(0), False


def tokenize(text: str) -> list[_Tok]:
    toks = []
    for m in _TOKEN_RE.finditer(text or ""):
        kind, val, eng = _classify(m.group())
        toks.append(_Tok(m.group(), m.start(), m.end(), kind, val, eng))
    return toks


# --- grammar ---------------------------------------------------------------
@dataclass
class NumberRun:
    """One maximal number phrase in an utterance."""
    value: Optional[int]                 # None => not a readable whole number
    start: int                           # char span in the original text
    end: int
    t0: int                              # token index range [t0, t1)
    t1: int
    text: str = ""
    reason: str = ""                     # why value is None
    words: int = 1                       # tokens in the phrase
    # When a phrase ends in a bare 0-99 group after a scale ("sau do"), it could
    # be one number (102) or a count followed by a second number (100, 2).
    alt_split: Optional[Tuple[int, int]] = None


def _parse_group(toks: list[_Tok], i: int) -> Optional[Tuple[Fraction, int]]:
    """A 'group' is the number that a scale may multiply, or a bare 0-99."""
    n = len(toks)
    if i >= n:
        return None
    t = toks[i]
    if t.kind in ("num", "word"):
        return t.value, i + 1
    if t.kind == "ent":
        if i + 1 < n and toks[i + 1].kind == "word" and toks[i + 1].english_unit \
                and 1 <= toks[i + 1].value <= 9:
            return t.value + toks[i + 1].value, i + 2
        return t.value, i + 1
    if t.kind == "gfrac":
        return t.value, i + 1
    if t.kind == "pfrac":
        if i + 1 < n:
            nxt = toks[i + 1]
            if nxt.kind == "scale":
                return 1 + t.value, i + 1            # "sava sau" = 1.25 x 100
            if nxt.kind in ("num", "word", "ent"):
                inner = _parse_group(toks, i + 1)
                if inner is not None:
                    return inner[0] + t.value, inner[1]
        return None
    return None


@dataclass
class _Term:
    value: Fraction
    scale: Optional[Fraction]    # None for a bare group
    end: int                     # next token index


def _parse_term(toks: list[_Tok], i: int) -> Optional[_Term]:
    n = len(toks)
    if i >= n:
        return None
    g = _parse_group(toks, i)
    if g is None:
        if toks[i].kind == "scale":                 # "sau" alone = 100
            return _Term(toks[i].value, toks[i].value, i + 1)
        return None
    value, j = g
    if j < n and toks[j].kind == "scale":
        return _Term(value * toks[j].value, toks[j].value, j + 1)
    return _Term(value, None, j)


def find_numbers(text: str) -> list[NumberRun]:
    """Every number phrase in `text`, in order."""
    toks = tokenize(text)
    runs: list[NumberRun] = []
    i = 0
    n = len(toks)
    while i < n:
        first = _parse_term(toks, i)
        if first is None:
            i += 1
            continue
        terms = [first]
        j = first.end
        while j < n:
            nxt = _parse_term(toks, j)
            if nxt is None:
                break
            prev = terms[-1]
            if nxt.scale is None:                      # bare group
                if prev.scale is None or prev.value < 0:
                    break
                # a second bare group never continues a number
                if len(terms) >= 2 and terms[-1].scale is None:
                    break
                if nxt.value >= prev.scale:
                    break
            else:                                       # scaled term
                if prev.scale is None or nxt.scale >= prev.scale:
                    break
            terms.append(nxt)
            j = nxt.end
        total = sum((t.value for t in terms), Fraction(0))
        reason = ""
        value: Optional[int] = None
        if total.denominator != 1:
            reason = "non_integer"
        elif total < 0 or total > MAX_VALUE:
            reason = "out_of_range"
        else:
            value = int(total)
        alt = None
        if value is not None and len(terms) >= 2 and terms[-1].scale is None:
            tail = terms[-1].value
            head = sum((t.value for t in terms[:-1]), Fraction(0))
            if tail.denominator == 1 and head.denominator == 1:
                alt = (int(head), int(tail))
        runs.append(NumberRun(
            value=value, start=toks[i].start, end=toks[j - 1].end,
            t0=i, t1=j, text=text[toks[i].start:toks[j - 1].end],
            reason=reason, words=j - i, alt_split=alt))
        i = j
    return runs


# --- public convenience API ------------------------------------------------
@dataclass
class ParsedNumber:
    value: Optional[int]
    confidence: float
    span: Optional[Tuple[int, int]]
    reason: str = ""


def parse_number(text: str) -> ParsedNumber:
    """The first number phrase in `text`.

    value=None means "could not read a whole number": the caller must ask or
    take typed input. confidence: 1.0 digits, 0.9 one word, 0.85 several words.
    """
    runs = find_numbers(text)
    if not runs:
        return ParsedNumber(None, 0.0, None, "no_number")
    r = runs[0]
    if r.value is None:
        return ParsedNumber(None, 0.0, (r.start, r.end), r.reason)
    toks = tokenize(r.text)
    if len(toks) == 1 and toks[0].kind == "num":
        conf = 1.0
    elif r.words == 1:
        conf = 0.9
    else:
        conf = 0.85
    return ParsedNumber(r.value, conf, (r.start, r.end))


# --- numbers back to Hindi words (for "did you hear 98?" confirmations) ------------
# Showing the heard number as large digits AND as a word lets a person check it
# with eyes and ear at once. The words are the same table the parser reads, so
# parse_number(to_hindi_words(n)) == n is tested for every n up to 99,999.
_DEV_PRIMARY: dict[int, str] = {}
for _line in _TABLE.strip().splitlines():
    _n, _dev, _rom = (p.strip() for p in _line.split("|"))
    _DEV_PRIMARY.setdefault(int(_n), _dev.split()[0])
_DEV_PRIMARY[6] = "छह"          # the table lists the visarga spelling first


def to_hindi_words(n: Optional[int]) -> str:
    """Devanagari words for 0 <= n < 100,000; '' when out of range."""
    if n is None or n < 0 or n >= 100_000:
        return ""
    if n < 100:
        return _DEV_PRIMARY[n]
    if n < 1000:
        h, rem = divmod(n, 100)
        out = ("सौ" if h == 1 else _DEV_PRIMARY[h] + " सौ") if rem == 0 else \
              (("एक सौ" if h == 1 else _DEV_PRIMARY[h] + " सौ") + " " + _DEV_PRIMARY[rem])
        return out
    th, rem = divmod(n, 1000)
    head = _DEV_PRIMARY[th] + " हज़ार"
    return head if rem == 0 else head + " " + to_hindi_words(rem)
