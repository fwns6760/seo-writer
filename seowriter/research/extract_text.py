from __future__ import annotations

import re
import urllib.request

from .extract_headings import extract_headings

_SCRIPT_STYLE_RE = re.compile(r"<(script|style)[^>]*>.*?</\\1>", re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]+>")


def fetch_html(url: str, timeout_sec: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout_sec) as res:
        return res.read().decode("utf-8", errors="ignore")


def extract_text_from_html(html: str, max_chars: int = 120000) -> str:
    text = _SCRIPT_STYLE_RE.sub(" ", html)
    text = _TAG_RE.sub(" ", text)
    text = " ".join(text.split())
    return text[:max_chars]


def fetch_page_summary(url: str, max_chars: int = 120000, timeout_sec: int = 15) -> dict:
    try:
        html = fetch_html(url, timeout_sec=timeout_sec)
    except Exception:
        return {
            "url": url,
            "headings": [],
            "text_chars": 0,
        }
    text = extract_text_from_html(html, max_chars=max_chars)
    return {
        "url": url,
        "headings": extract_headings(html),
        "text_chars": len(text),
    }
