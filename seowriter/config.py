from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SiteConfig:
    name: str = "sports-site"
    tone: str = "desumasu"


@dataclass
class SerpConfig:
    provider: str = "google_playwright"
    locale: str = "ja-JP"
    region: str = "JP"
    device: str = "mobile"
    top_n: int = 10
    timeout_sec: int = 25


@dataclass
class CrawlConfig:
    fetch_top_pages: int = 5
    max_chars_per_page: int = 120000


@dataclass
class AllowlistConfig:
    domains_file: str = "./allowlist_domains.txt"


@dataclass
class CheckConfig:
    checklist_path: str = "./checklist.yaml"
    max_revision_attempts: int = 2


@dataclass
class OutputConfig:
    format: str = "plain"
    include_citations: bool = True
    save_research: bool = False


@dataclass
class ImagesConfig:
    enabled: bool = True
    outputs: list[str] = field(default_factory=lambda: ["hero_prompt", "diagram_prompt"])


@dataclass
class AppConfig:
    site: SiteConfig = field(default_factory=SiteConfig)
    serp: SerpConfig = field(default_factory=SerpConfig)
    crawl: CrawlConfig = field(default_factory=CrawlConfig)
    allowlist: AllowlistConfig = field(default_factory=AllowlistConfig)
    check: CheckConfig = field(default_factory=CheckConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    images: ImagesConfig = field(default_factory=ImagesConfig)


DEFAULT_CONFIG_PATH = "seowriter.yaml"


def _merge_dataclass(instance: Any, src: dict[str, Any]) -> Any:
    for key, value in src.items():
        if not hasattr(instance, key):
            continue
        current = getattr(instance, key)
        if hasattr(current, "__dataclass_fields__") and isinstance(value, dict):
            _merge_dataclass(current, value)
        else:
            setattr(instance, key, value)
    return instance


def load_config(path: str | Path | None = None) -> AppConfig:
    cfg = AppConfig()
    cfg_path = Path(path or DEFAULT_CONFIG_PATH)
    if not cfg_path.exists():
        return cfg
    with cfg_path.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return _merge_dataclass(cfg, raw)
