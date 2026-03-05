from __future__ import annotations

import re
import urllib.parse
import urllib.request


def fetch_serp_ddg(keyword: str, top_n: int = 10, timeout_sec: int = 15) -> dict:
    try:
        query = urllib.parse.urlencode({"q": keyword, "kl": "jp-jp"})
        url = f"https://duckduckgo.com/html/?{query}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout_sec) as res:
            html = res.read().decode("utf-8", errors="ignore")
    except Exception:
        return {
            "top_urls": [],
            "paa": [],
            "related_searches": [],
        }

    links = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"', html)
    cleaned: list[str] = []
    for href in links:
        if href.startswith("http") and href not in cleaned:
            cleaned.append(href)
        if len(cleaned) >= top_n:
            break

    return {
        "top_urls": cleaned,
        "paa": [],
        "related_searches": [],
    }
