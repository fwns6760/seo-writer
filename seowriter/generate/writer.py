from __future__ import annotations

import os
import re
from typing import Optional

from .prompts import build_article_prompt, build_revision_prompt
from ..validate.allowlist import filter_allowed_urls


class ArticleWriter:
    def __init__(self, allowed_domains: set[str]):
        self.allowed_domains = allowed_domains

    def generate(
        self,
        *,
        keyword: str,
        suggests: list[str],
        research: dict,
        rewrite_source: Optional[str] = None,
    ) -> str:
        allowed_urls = filter_allowed_urls(research.get("top_urls", []), self.allowed_domains)
        prompt = build_article_prompt(
            keyword=keyword,
            suggests=suggests,
            research=research,
            allowed_urls=allowed_urls,
            rewrite_source=rewrite_source,
        )
        text = self._call_llm(prompt)
        return self._sanitize_output(text, allowed_urls)

    def revise(self, *, previous_text: str, failures: str, allowed_urls: list[str]) -> str:
        prompt = build_revision_prompt(previous_text=previous_text, failures=failures)
        text = self._call_llm(prompt)
        return self._sanitize_output(text, allowed_urls)

    def _call_llm(self, prompt: str) -> str:
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            return self._fallback_article(prompt)

        try:
            from openai import OpenAI

            client = OpenAI(api_key=key)
            model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
            resp = client.responses.create(
                model=model,
                input=prompt,
                temperature=0.4,
            )
            if resp.output_text:
                return resp.output_text.strip()
        except Exception:
            return self._fallback_article(prompt)
        return self._fallback_article(prompt)

    def _fallback_article(self, prompt: str) -> str:
        m = re.search(r"メインキーワード:\s*(.+)", prompt)
        kw = m.group(1).strip() if m else "スポーツ"
        return (
            f"{kw}について、最新の公開情報をもとに整理します。\n"
            "まず前提として、事実確認が可能な情報を優先して解説します。\n"
            "次に、関連する背景やよくある疑問を順番に確認します。\n"
            "最後に、判断に迷いやすいポイントをまとめます。\n\n"
            "出典URL\nhttps://www.npb.jp/\n"
        )

    def _sanitize_output(self, text: str, allowed_urls: list[str]) -> str:
        if "出典URL" not in text:
            text = text.strip() + "\n\n出典URL\n"

        body, _, tail = text.partition("出典URL")
        urls = re.findall(r"https?://\S+", tail)
        filtered = filter_allowed_urls(urls, self.allowed_domains)
        if not filtered:
            filtered = allowed_urls[:5]
        filtered = list(dict.fromkeys(filtered))
        citations = "\n".join(filtered)
        body = _remove_urls(body).strip()
        return f"{body}\n\n出典URL\n{citations}\n"


def _remove_urls(text: str) -> str:
    return re.sub(r"https?://\S+", "", text)
