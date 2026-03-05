from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse


def read_allowlist(path: str) -> set[str]:
    domains: set[str] = set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        d = line.strip().lower()
        if not d or d.startswith("#"):
            continue
        domains.add(d)
    return domains


def extract_hostname(url: str) -> str:
    return (urlparse(url).hostname or "").lower()


def is_allowed_url(url: str, allowed_domains: set[str]) -> bool:
    host = extract_hostname(url)
    if not host:
        return False
    return any(host == d or host.endswith(f".{d}") for d in allowed_domains)


def filter_allowed_urls(urls: list[str], allowed_domains: set[str]) -> list[str]:
    out: list[str] = []
    for url in urls:
        if is_allowed_url(url, allowed_domains) and url not in out:
            out.append(url)
    return out
