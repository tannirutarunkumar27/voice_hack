"""The accuracy claim is a gate, not a sentence: any silent error, missed or needless
question in the bundled set fails the build, and the README must quote the real numbers."""

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    import os
    os.environ["MAALCHECK_DB"] = str(tmp_path_factory.mktemp("m") / "measure.db")
    spec = importlib.util.spec_from_file_location("measure_gate", ROOT / "scripts" / "measure.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import json
    data = json.loads((ROOT / "seed" / "utterances.json").read_text(encoding="utf-8"))
    return mod.run(data, None)


def test_no_wrong_value_is_ever_saved_without_a_question(result):
    silent = [r for r in result["rows"] if r["verdict"] == "SILENT ERROR"]
    assert silent == [], silent


def test_every_line_that_should_be_asked_is_asked_and_none_needlessly(result):
    assert result["missed_asks"] == 0 and result["needless_asks"] == 0


def test_the_noisy_dock_lines_are_part_of_the_set(result):
    import json
    data = json.loads((ROOT / "seed" / "utterances.json").read_text(encoding="utf-8"))
    noisy = [u for u in data["utterances"] if u.get("noise")]
    assert len(noisy) >= 10
    assert {u["speaker"] for u in data["utterances"]} >= {"A", "B", "C", "D", "E"}


def test_readme_quotes_the_numbers_the_harness_produces(result):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    n, q, clean = result["lines"], result["questions"], result["saved_silently"]
    bound = f"{result['silent_error_rate_upper_95'] * 100:.1f}%"
    assert f"bundled {n} labelled lines: **0 silent errors**" in readme
    assert f"{q} lines questioned, {clean} saved clean" in readme
    assert f"**{bound}**" in readme, f"README should quote the {bound} upper bound"
    assert f"zero errors in {n} tries" in readme
    assert f"seed/      demo deliveries and {n} labelled test lines" in readme
