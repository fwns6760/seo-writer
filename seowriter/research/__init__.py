from __future__ import annotations

from .extract_text import fetch_page_summary
from .serp_google_playwright import fetch_serp_google


def collect_research(keyword: str, top_n: int, fetch_top_pages: int, max_chars: int, timeout_sec: int) -> dict:
    serp = fetch_serp_google(keyword=keyword, top_n=top_n, timeout_sec=timeout_sec)
    pages = [
        fetch_page_summary(url, max_chars=max_chars, timeout_sec=timeout_sec)
        for url in serp.get("top_urls", [])[:fetch_top_pages]
    ]
    all_headings: list[str] = []
    for page in pages:
        all_headings.extend(page.get("headings", []))

    char_counts = [p.get("text_chars", 0) for p in pages if p.get("text_chars", 0) > 0]
    if char_counts:
        char_range = f"{min(char_counts)}〜{max(char_counts)}文字"
    else:
        char_range = "不明"

    return {
        "top_urls": serp.get("top_urls", []),
        "paa": serp.get("paa", []),
        "related_searches": serp.get("related_searches", []),
        "competitor_headings": _dedupe(all_headings)[:80],
        "char_range": char_range,
        "pages": pages,
    }


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for v in values:
        if v in seen:
            continue
        seen.add(v)
        result.append(v)
    return result
