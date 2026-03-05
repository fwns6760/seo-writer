from __future__ import annotations


def build_article_prompt(
    *,
    keyword: str,
    suggests: list[str],
    research: dict,
    allowed_urls: list[str],
    rewrite_source: str | None,
) -> str:
    rewrite_block = ""
    if rewrite_source:
        rewrite_block = f"\n既存記事本文（要改善）:\n{rewrite_source[:8000]}\n"

    return f"""あなたはスポーツSEO記事の編集者です。次の条件を厳守して、日本語で本文を作成してください。

【必須条件】
- 文体は必ず「です・ます調」
- 不自然なキーワード羅列は禁止
- 本文中にURLは書かない
- 記事末尾に必ず以下形式で出力する

出典URL
https://...
https://...

- 出典URLは次の候補からのみ選ぶ（ホワイトリスト外URLは絶対に出さない）
{chr(10).join(allowed_urls) if allowed_urls else '（候補なし。必ず空欄にせず、許可候補が不足時は候補内で重複なしで構成）'}

【入力】
- メインキーワード: {keyword}
- サジェスト: {', '.join(suggests)}
- PAA: {', '.join(research.get('paa', []))}
- 関連検索: {', '.join(research.get('related_searches', []))}
- 競合見出し参考: {', '.join(research.get('competitor_headings', [])[:25])}
- 競合文字数感: {research.get('char_range', '不明')}
{rewrite_block}

【出力方針】
- 論点漏れを減らして、読者の疑問を順に解決する構成にする
- 根拠が弱い箇所は断定を避ける
- 本文の最後に空行を入れて「出典URL」セクションを付ける
"""


def build_revision_prompt(*, previous_text: str, failures: str) -> str:
    return f"""以下の記事は品質チェックで不合格です。NG理由をすべて解消して全文を修正してください。

NG理由:
{failures}

制約:
- ですます調に統一
- 本文中にURLを書かない
- 末尾に「出典URL」セクションを残す

不合格記事:
{previous_text[:12000]}
"""


def build_image_prompts(keyword: str, suggests: list[str]) -> str:
    base = ", ".join(suggests[:8])
    hero = (
        f"hero_prompt\n"
        f"スポーツ記事のアイキャッチ画像。テーマ: {keyword}。"
        f"臨場感のあるスタジアム背景、明るい自然光、16:9、文字入れなし。"
        f"関連要素: {base}。フォトリアルでニュースメディア向け。"
    )
    diagram = (
        f"diagram_prompt\n"
        f"{keyword} を説明する図解。比較表または時系列を1枚で表現。"
        f"見出し・ラベルは日本語、可読性重視、白背景、配色は3色以内。"
        f"要素候補: {base}。"
    )
    return f"{hero}\n\n{diagram}\n"
