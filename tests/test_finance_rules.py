import json
from pathlib import Path

from copycheck import Rules, check_copy

ROOT = Path(__file__).resolve().parent.parent
RULES = Rules(ROOT / "rules")


def test_samples_get_the_expected_verdict():
    samples = json.loads((ROOT / "examples" / "sample-strings.json").read_text())["strings"]
    for s in samples:
        report = check_copy(s["copy"], RULES, surface=s["surface"])
        assert report["verdict"] == s["expect"], (s, report["findings"])


def test_claims_need_sign_off():
    report = check_copy("Refunds are instant.", RULES)
    assert any(f["rule"] == "claim:instant" for f in report["findings"])


def test_audience_rule_is_returned():
    report = check_copy("Approve bill", RULES, surface="primary_button", audience="cfo")
    assert report["audience_rule"]["id"] == "cfo"


def test_every_glossary_entry_is_complete():
    for entry in RULES.glossary:
        for key in ("preferred", "meaning", "do_not_confuse_with", "rule"):
            assert entry.get(key), (entry, key)
