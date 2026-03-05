from seowriter.validate.checklist import evaluate_checklist


def test_checklist_regex_and_length_pass():
    checklist = {
        "rules": [
            {"id": "has", "type": "regex_require", "pattern": "出典URL", "severity": "error"},
            {"id": "forbid", "type": "regex_forbid", "pattern": "forbidden", "severity": "error"},
            {"id": "len", "type": "length", "min_chars": 5, "severity": "warn"},
        ]
    }
    text = "本文です。\n\n出典URL\nhttps://www.npb.jp/"
    report = evaluate_checklist(text, checklist)
    assert report["passed"] is True


def test_checklist_regex_require_fail():
    checklist = {
        "rules": [
            {"id": "has", "type": "regex_require", "pattern": "出典URL", "severity": "error"}
        ]
    }
    report = evaluate_checklist("本文のみ", checklist)
    assert report["passed"] is False
    assert report["errors"][0].id == "has"
