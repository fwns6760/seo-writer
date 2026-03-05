from __future__ import annotations

from typing import Any

from .serp_fallback_ddg import fetch_serp_ddg


def fetch_serp_google(keyword: str, top_n: int = 10, timeout_sec: int = 25) -> dict[str, Any]:
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return fetch_serp_ddg(keyword=keyword, top_n=top_n, timeout_sec=min(timeout_sec, 15))

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(
                locale="ja-JP",
                user_agent="Mozilla/5.0 (Linux; Android 12) AppleWebKit/537.36 Chrome/123 Safari/537.36",
            )
            page.goto(f"https://www.google.com/search?q={keyword}", timeout=timeout_sec * 1000)
            page.wait_for_timeout(1200)

            hrefs = page.eval_on_selector_all(
                "a[href]",
                "els => els.map(e => e.href)",
            )
            top_urls: list[str] = []
            for href in hrefs:
                if not isinstance(href, str):
                    continue
                if not href.startswith("http"):
                    continue
                if "google.com" in href or "webcache" in href:
                    continue
                if href in top_urls:
                    continue
                top_urls.append(href)
                if len(top_urls) >= top_n:
                    break

            paa = page.eval_on_selector_all(
                '[role="heading"]',
                "els => els.map(e => (e.textContent||'').trim()).filter(Boolean)",
            )
            related = page.eval_on_selector_all(
                "a",
                "els => els.map(e => (e.textContent||'').trim()).filter(t => t.length > 8)",
            )
            browser.close()

        return {
            "top_urls": top_urls,
            "paa": _dedupe(paa)[:10],
            "related_searches": _dedupe(related)[-10:],
        }
    except Exception:
        return fetch_serp_ddg(keyword=keyword, top_n=top_n, timeout_sec=min(timeout_sec, 15))


def _dedupe(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for v in values:
        clean = v.strip()
        if not clean or clean in seen:
            continue
        seen.add(clean)
        result.append(clean)
    return result
