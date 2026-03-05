from __future__ import annotations

from .prompts import build_image_prompts


def generate_image_prompts(keyword: str, suggests: list[str]) -> str:
    return build_image_prompts(keyword=keyword, suggests=suggests)
