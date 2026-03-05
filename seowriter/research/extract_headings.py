from __future__ import annotations

import re


_HEADING_RE = re.compile(r"<h([1-3])[^>]*>(.*?)</h\\1>", re.IGNORECASE | re.DOTALL)
_TAG_RE = re.compile(r"<[^>]+>")


def extract_headings(html: str) -> list[str]:
    headings: list[str] = []
    seen: set[str] = set()
    for _, raw in _HEADING_RE.findall(html):
        text = _TAG_RE.sub("", raw)
        text = " ".join(text.split()).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        headings.append(text)
    return headings
