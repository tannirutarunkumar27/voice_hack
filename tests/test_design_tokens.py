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
    ("body text on slip", "ink", "slip", 4.5), ("body text on page", "ink", "dock", 4.5),
    ("text on yellow sheet", "ink", "yellow", 4.5), ("text on pink row", "ink", "pink", 4.5),
    ("muted on slip", "muted", "slip", 4.5), ("muted on page", "muted", "dock", 4.5),
    ("muted on pink", "muted", "pink", 4.5), ("muted on yellow", "muted", "yellow", 4.5),
    ("blue on slip", "blue", "slip", 4.5), ("blue on page", "blue", "dock", 4.5),
    ("blue on pink", "blue", "pink", 4.5), ("blue on yellow", "blue", "yellow", 4.5),
    ("violet on slip", "violet", "slip", 4.5), ("violet on page", "violet", "dock", 4.5),
    ("error text on slip", "danger", "slip", 4.5), ("error text on page", "danger", "dock", 4.5),
    ("error text on yellow", "danger", "yellow", 4.5), ("error text on pink", "danger", "pink", 4.5),
    ("asked mark on slip", "warn-ink", "slip", 4.5), ("asked mark on pink", "warn-ink", "pink", 4.5),
    ("label on blue button", "on-accent", "blue", 4.5), ("label on red (listening)", "on-accent", "pink-edge", 4.5),
    ("label on violet (finish)", "on-accent", "violet", 4.5),
    ("toast text", "dock", "ink", 4.5),
    ("input border vs slip", "field-edge", "slip", 3.0), ("input border vs page", "field-edge", "dock", 3.0),
    ("focus ring vs page", "focus", "dock", 3.0), ("focus ring vs slip", "focus", "slip", 3.0),
]


@pytest.mark.parametrize("theme,tokens", [("light", LIGHT_TOKENS), ("dark", DARK_TOKENS)])
@pytest.mark.parametrize("name,fg,bg,need", PAIRS)
def test_contrast(theme, tokens, name, fg, bg, need):
    r = _ratio(tokens[f"--{fg}"], tokens[f"--{bg}"])
    assert r >= need, f"{theme}: {name} is {r:.2f}:1, needs {need}:1"


def _outside_tokens() -> str:
    """The stylesheet minus the token blocks and the print rules."""
    css = CSS.replace(ROOT, "").replace(DARK, "")
    return re.sub(r"@media print \{.*?\n\}\n", "", css, flags=re.S)


def test_no_hex_colours_outside_the_tokens():
    assert re.findall(r"#[0-9a-fA-F]{3,8}\b", _outside_tokens()) == []


def test_no_literal_type_sizes_or_layers_outside_the_tokens():
    body = _outside_tokens()
    assert re.findall(r"font-size:\s*[0-9.]+(?:rem|px)", body) == []
    assert re.findall(r"z-index:\s*[0-9]+", body) == []


def test_every_variable_used_is_defined():
    used = set(re.findall(r"var\((--[a-z0-9-]+)", CSS))
    assert used <= set(DARK_TOKENS), used - set(DARK_TOKENS)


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
