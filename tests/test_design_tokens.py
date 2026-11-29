"""The design system is checked, not just described: contrast in both themes,
tokens instead of literals, and nothing that would break a strict CSP."""

import re
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parent.parent / "web"
CSS = (WEB / "style.css").read_text(encoding="utf-8")


def _vars(block: str) -> dict:
    return dict(re.findall(r"(--[a-z0-9-]+):\s*([^;]+);", block))


ROOT = re.search(r":root \{(.*?)\n\}", CSS, re.S).group(1)
DARK = re.search(r"prefers-color-scheme: dark\) \{\s*:root \{(.*?)\n  \}", CSS, re.S).group(1)
LIGHT_TOKENS = _vars(ROOT)
DARK_TOKENS = {**LIGHT_TOKENS, **_vars(DARK)}

# Shop types override the atmosphere. Each (trade, theme) is checked against the same pairs.
TRADES = ("kirana", "hardware")
TRADE_LIGHT = {t: re.search(r'\nbody\[data-trade="%s"\] \{(.*?)\n\}' % t, CSS, re.S).group(1) for t in TRADES}
TRADE_DARK = {t: re.search(r'\n  body\[data-trade="%s"\] \{(.*?)\n  \}' % t, CSS, re.S).group(1) for t in TRADES}   # indented: inside the dark media query
THEMES = [("light", LIGHT_TOKENS), ("dark", DARK_TOKENS)]
for _t in TRADES:
    THEMES.append((f"{_t}/light", {**LIGHT_TOKENS, **_vars(TRADE_LIGHT[_t])}))
    THEMES.append((f"{_t}/dark", {**DARK_TOKENS, **_vars(TRADE_LIGHT[_t]), **_vars(TRADE_DARK[_t])}))


def _lum(hex_):
    h = hex_.strip().lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4  # noqa: E731
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _ratio(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# (what it is, foreground token, background token, minimum ratio)
PAIRS = [
    # paper surfaces: where all reading happens
    ("body text on slip", "ink", "slip", 4.5), ("text on yellow sheet", "ink", "yellow", 4.5),
    ("text on pink row", "ink", "pink", 4.5),
    ("muted on slip", "muted", "slip", 4.5), ("muted on pink", "muted", "pink", 4.5),
    ("muted on yellow", "muted", "yellow", 4.5),
    ("blue on slip", "blue", "slip", 4.5), ("blue on pink", "blue", "pink", 4.5),
    ("blue on yellow", "blue", "yellow", 4.5), ("violet on slip", "violet", "slip", 4.5),
    ("error text on slip", "danger", "slip", 4.5), ("error text on yellow", "danger", "yellow", 4.5),
    ("error text on pink", "danger", "pink", 4.5),
    ("asked mark on slip", "warn-ink", "slip", 4.5), ("asked mark on pink", "warn-ink", "pink", 4.5),
    ("toast text", "dock", "ink", 4.5),
    # the scene: only atmosphere, but its text tokens must stay readable if ever used
    ("scene text, top of sky", "scene-ink", "sky-top", 4.5), ("scene text, middle", "scene-ink", "sky-mid", 4.5),
    ("scene text, horizon", "scene-ink", "sky-low", 4.5),
    ("scene muted, top", "scene-muted", "sky-top", 4.5), ("scene muted, middle", "scene-muted", "sky-mid", 4.5),
    ("scene muted, horizon", "scene-muted", "sky-low", 4.5),
    ("scene link, top", "scene-link", "sky-top", 4.5), ("scene link, middle", "scene-link", "sky-mid", 4.5),
    ("scene link, horizon", "scene-link", "sky-low", 4.5),
    # bar and boards (painted signs): where text sits when it is not on paper
    ("bar text", "on-bar", "bar", 4.5), ("bar link", "bar-link", "bar", 4.5),
    ("board text", "on-board", "board", 4.5), ("board accent (wordmark)", "board-accent", "board", 4.5),
    ("focus ring on bar", "focus-on-dark", "bar", 3.0), ("focus ring on board", "focus-on-dark", "board", 3.0),
    # buttons
    ("peacock button label", "on-action", "action", 4.5),
    ("quiet button on slip", "action-text", "slip", 4.5), ("quiet button on yellow", "action-text", "yellow", 4.5),
    ("quiet button on pink", "action-text", "pink", 4.5),
    ("peacock button edge vs slip", "action-edge", "slip", 3.0),
    ("peacock button vs yellow sheet", "action", "yellow", 3.0),
    ("hero (speak) label", "on-hero", "hero", 4.5), ("hero button vs bar", "hero", "bar", 3.0),
    ("hero button on board", "hero", "board", 3.0),
    ("listening label", "on-accent", "live", 4.5), ("listening button rim vs bar", "on-bar", "bar", 3.0),
    ("finish-ready label", "on-accent", "violet", 4.5), ("finish-ready edge vs bar", "on-bar", "bar", 3.0),
    ("plate text", "on-plate", "plate", 4.5),
    # field and focus on paper
    ("input border vs slip", "field-edge", "slip", 3.0),
    ("focus ring vs slip", "focus", "slip", 3.0), ("focus ring vs yellow", "focus", "yellow", 3.0),
    ("focus ring vs pink", "focus", "pink", 3.0),
]


@pytest.mark.parametrize("theme,tokens", THEMES)
@pytest.mark.parametrize("name,fg,bg,need", PAIRS)
def test_contrast(theme, tokens, name, fg, bg, need):
    r = _ratio(tokens[f"--{fg}"], tokens[f"--{bg}"])
    assert r >= need, f"{theme}: {name} is {r:.2f}:1, needs {need}:1"


def _outside_tokens() -> str:
    """The stylesheet minus the token blocks and the print rules."""
    css = CSS.replace(ROOT, "").replace(DARK, "")
    for t in TRADES:
        css = css.replace(TRADE_LIGHT[t], "").replace(TRADE_DARK[t], "")
    return re.sub(r"@media print \{.*?\n\}\n", "", css, flags=re.S)


def test_no_hex_colours_outside_the_tokens():
    assert re.findall(r"#[0-9a-fA-F]{3,8}\b", _outside_tokens()) == []


def test_no_literal_type_sizes_or_layers_outside_the_tokens():
    body = _outside_tokens()
    assert re.findall(r"font-size:\s*[0-9.]+(?:rem|px)", body) == []
    assert re.findall(r"z-index:\s*[0-9]+", body) == []


# set by scene.js at run time, not in the stylesheet
RUNTIME_VARS = {"--sy", "--px", "--rx", "--ry"}


def test_every_variable_used_is_defined():
    """A var(--x) must be a root token, a component-scoped variable declared
    somewhere in the stylesheet (e.g. --edge on a key), or one scene.js sets."""
    used = set(re.findall(r"var\((--[a-z0-9-]+)", CSS))
    declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", CSS))
    assert used <= declared | RUNTIME_VARS, used - declared - RUNTIME_VARS


def test_dark_theme_only_overrides_known_tokens():
    assert set(_vars(DARK)) <= set(LIGHT_TOKENS)


def test_no_inline_styles_so_a_strict_csp_can_stay_on():
    for f in ("app.js", "lib.js", "speech.js", "verify.js"):
        path = WEB / f
        if path.exists():
            assert not re.search(r"""style\s*:\s*["']""", path.read_text(encoding="utf-8")), f
    for f in WEB.glob("*.html"):
        text = f.read_text(encoding="utf-8")
        assert " style=" not in text and "<style" not in text, f.name
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", text), f"inline script in {f.name}"


# ---- the art: every file referenced exists, stays small, and is cached for offline use ----
IMG = WEB / "img"
BUDGET = 12_000          # bytes per image on a low-end phone (the crate cluster is the largest)


def test_every_image_the_css_uses_exists():
    for ref in set(re.findall(r"url\((/img/[a-z0-9.-]+)\)", CSS)):
        assert (WEB / ref.lstrip("/")).exists(), ref


def test_images_are_small_enough_for_a_low_end_phone():
    sizes = {f.name: f.stat().st_size for f in IMG.glob("*.svg")}
    assert sizes, "no art found"
    assert {n: b for n, b in sizes.items() if b > BUDGET} == {}


def _theme_images(block: str) -> set[str]:
    return set(re.findall(r"url\(/img/([a-z0-9.-]+)\)", block))


def test_one_screen_loads_little_art_in_every_theme():
    """A phone only ever fetches the images of the theme on screen (plus paper grain),
    so the budget is per theme. The default also loads the home hero (truck, crates)."""
    base = _theme_images(ROOT)
    hero = {"truck.svg", "crate-marigold.svg", "crate-peacock.svg", "crate-vermilion.svg"}
    loads = {"default": base | hero | {"grain.svg"}}
    for t in TRADES:
        loads[t] = (base - {"skyline.svg", "containers.svg", "crates.svg"}) | _theme_images(TRADE_LIGHT[t]) | {"grain.svg"}
    for name, files in loads.items():
        total = sum((IMG / f).stat().st_size for f in files)
        assert total < 25_000, (name, total, sorted(files))


def test_art_is_cached_for_offline_use():
    sw = (WEB / "sw.js").read_text(encoding="utf-8")
    for f in IMG.glob("*.svg"):
        assert f"/img/{f.name}" in sw, f"{f.name} missing from the service worker shell"


def test_art_needs_no_network_and_no_scripts():
    for f in IMG.glob("*.svg"):
        text = f.read_text(encoding="utf-8")
        assert "http://" not in text.replace("http://www.w3.org/2000/svg", "") and "https://" not in text, f.name
        assert "<script" not in text and "onload" not in text, f.name


def test_motion_stops_when_the_person_asks():
    assert "prefers-reduced-motion: reduce" in CSS
    js = (WEB / "scene.js").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in js and "saveData" in js
