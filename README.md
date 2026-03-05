# seowriter

スポーツ系SEO記事を生成するCLIツールです。`new` / `rewrite` / `image` / `check` を提供します。

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

OpenAI利用時は環境変数を設定します。

```bash
export OPENAI_API_KEY="..."
export OPENAI_MODEL="gpt-4.1-mini"  # 任意
```

## 実行例

新規:

```bash
seowriter new --kw "山本由伸 実家 金持ち" --suggest suggest.txt --out out.txt
```

リライト:

```bash
cat old.txt | seowriter rewrite --kw "山本由伸 実家 金持ち" --suggest suggest.txt --in - --out out.txt
```

画像プロンプト:

```bash
seowriter image --kw "山本由伸 実家 金持ち" --suggest suggest.txt --out image_prompts.txt
```

チェック:

```bash
seowriter check --file out.txt --checklist checklist.yaml
```

## 仕様メモ

- 末尾に `出典URL` セクションを必ず付与します。
- 出典URLは `allowlist_domains.txt` のドメインに一致するURLのみ採用します。
- 品質チェックは `checklist.yaml` のルールを評価し、`new` / `rewrite` では不合格時に最大2回自動修正を試みます。
- `--config` で `seowriter.yaml` を差し替え可能です。

## テスト

```bash
pytest -q
```
