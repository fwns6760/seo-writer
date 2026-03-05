from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class RuleResult:
    id: str
    severity: str
    passed: bool
    reason: str


def load_checklist(path: str) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if "rules" not in data:
        data["rules"] = []
    return data


def evaluate_checklist(text: str, checklist: dict[str, Any]) -> dict[str, Any]:
    results: list[RuleResult] = []
    for rule in checklist.get("rules", []):
        rtype = rule.get("type")
        rid = rule.get("id", "unknown")
        sev = rule.get("severity", "error")

        if rtype == "regex_require":
            pat = re.compile(rule["pattern"], re.MULTILINE)
            passed = bool(pat.search(text))
            reason = "required pattern found" if passed else "required pattern not found"
        elif rtype == "regex_forbid":
            pat = re.compile(rule["pattern"], re.MULTILINE)
            passed = not bool(pat.search(text))
            reason = "forbidden pattern not found" if passed else "forbidden pattern found"
        elif rtype == "length":
            min_chars = int(rule.get("min_chars", 0))
            max_chars = rule.get("max_chars")
            n = len(text)
            passed = n >= min_chars and (max_chars is None or n <= int(max_chars))
            reason = f"length={n}"
        elif rtype == "llm_judge":
            prompt = rule.get("prompt", "")
            passed, judge_reason = _llm_yes_no(prompt=prompt, text=text)
            reason = judge_reason
        else:
            passed = False
            reason = f"unsupported rule type: {rtype}"

        results.append(RuleResult(id=rid, severity=sev, passed=passed, reason=reason))

    errors = [r for r in results if not r.passed and r.severity == "error"]
    warns = [r for r in results if not r.passed and r.severity != "error"]
    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "warnings": warns,
        "results": results,
    }


def render_failures(report: dict[str, Any]) -> str:
    lines: list[str] = []
    for r in report["errors"] + report["warnings"]:
        lines.append(f"- [{r.severity}] {r.id}: {r.reason}")
    return "\n".join(lines)


def _llm_yes_no(prompt: str, text: str) -> tuple[bool, str]:
    key = os.getenv("OPENAI_API_KEY")
    if key:
        try:
            from openai import OpenAI

            client = OpenAI(api_key=key)
            model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
            resp = client.responses.create(
                model=model,
                input=[
                    {"role": "system", "content": "Return only Yes or No."},
                    {
                        "role": "user",
                        "content": f"{prompt}\n\n---\n{text[:5000]}\n---",
                    },
                ],
                max_output_tokens=8,
            )
            out = (resp.output_text or "").strip().lower()
            if out.startswith("yes"):
                return True, f"llm_judge={out}"
            if out.startswith("no"):
                return False, f"llm_judge={out}"
        except Exception:
            pass

    ratio = _desumasu_ratio(text)
    return ratio >= 0.7, f"fallback_desumasu_ratio={ratio:.2f}"


def _desumasu_ratio(text: str) -> float:
    body = text.split("出典URL", 1)[0]
    sents = re.split(r"[。\n]", body)
    sents = [s.strip() for s in sents if s.strip()]
    if not sents:
        return 0.0
    hits = 0
    for s in sents:
        if s.endswith(("です", "ます", "でした", "ません", "でしょう", "ください")):
            hits += 1
    return hits / len(sents)
