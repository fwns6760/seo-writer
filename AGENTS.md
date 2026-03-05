──────────────────────── 要件定義 v1.0（確定版） ──────────────────────── 目的（最優先KPI） 検索流入を増やす（スポーツ系・1サイト固定） 対象ユーザー 自分のみ 記事生成の範囲 新規とリライト半々 完成物は「本文まで」 文章は「ですます調」 出力は「そのままコピペできる本文」＋「出典URL一覧」 入力 必須：キーワード、サジェスト（複数） リライト時：既存記事本文を stdin またはファイルで投入 自動収集（無料・スクレイピング寄り） SERP上位URL（Top10想定） PAA 関連検索 サジェスト 見出し抽出（競合上位ページから） 文字数感（競合上位のボリューム推定） 主要メディアの根拠リンク候補（ただし許可ドメインのみ採用） 外部リンク（厳格） 許可は「ドメインホワイトリスト」のみ 本文中に入れる出典URLも、末尾の出典URL一覧も、ホワイトリスト外は一切出さない 品質ゲート 既存チェックリスト（テキスト/YAML）で合格が必須 不合格なら自動修正（リトライ）して合格させる（上限回数は実装で固定） アプリ形態 CLIのみ 保存 最終生成物のみ保存（＝本文＋出典URL一覧が入った1ファイル） 中間成果物（SERP JSON等）はデフォルト保存しない 画像 アイキャッチ用／図解用を対象にする（最低限は「画像生成用プロンプト」を出力） ※画像ファイルまで生成するかは実装で“任意フラグ”にしても破綻しない構造にしておく（デフォルトはプロンプト出力だけ） ──────────────────────── CLI仕様（コマンド設計） ──────────────────────── コマンド名：seowriter 新規記事 seowriter new --kw "<キーワード>" --suggest "<サジェストを改行区切りのファイル>" --out "<出力ファイル>" リライト seowriter rewrite --kw "<キーワード>" --suggest "<サジェストファイル>" --in "<既存本文ファイル>" --out "<出力ファイル>" stdin対応も必須（例：cat old.txt | seowriter rewrite ... --in -） 画像プロンプト seowriter image --kw "<キーワード>" --suggest "<サジェストファイル>" --out "<プロンプト出力ファイル>" 出力は「アイキャッチ用1本＋図解用1本」を最低セット 設定・チェック seowriter check --file "<生成本文ファイル>" --checklist "<チェックリストファイル>"（合否とNG理由を標準出力） 出力フォーマット（本文ファイルの末尾） 本文のあとに空行を入れて「出典URL」セクションを付ける（URLはホワイトリスト内のみ）。 例： （本文） （空行） 出典URL https://example.com/ ... https://example.com/ ... ──────────────────────── 設定ファイル仕様（例：seowriter.yaml） ──────────────────────── コードブロックは、そのまま雛形として使えます。 site: name: "sports-site" tone: "desumasu" # 固定 input: suggest_format: "lines" # 1行1サジェスト serp: provider: "google_playwright" # まずはこれ。失敗時fallback可能な設計にする locale: "ja-JP" region: "JP" device: "mobile" top_n: 10 timeout_sec: 25 crawl: fetch_top_pages: 5 # 競合分析対象（見出し抽出・文字数感） max_chars_per_page: 120000 # 取りすぎ防止 allowlist: domains_file: "./allowlist_domains.txt" check: checklist_path: "./checklist.yaml" max_revision_attempts: 2 output: format: "plain" # plain（H2/H3を文章内で表現）/ optionalで "markdown" などを後付け可能 include_citations: true save_research: false # デフォルトは保存しない images: enabled: true outputs: - "hero_prompt" - "diagram_prompt" 許可ドメイン（allowlist_domains.txt）の例 npb.jp mlb.com japan-baseball.jp the-ans.jp hochi.news nikkan-gendai.com nikkansports.com sanspo.com sponichi.co.jp daily.co.jp ──────────────────────── チェックリスト仕様（YAMLスキーマ例） ──────────────────────── 既存のチェックリストを使う前提なので、アプリ側は「読み込んで判定できる」ことが重要です。最小スキーマの例です。 version: 1 rules: - id: "tone_desumasu" type: "llm_judge" prompt: "文章が全体的に『です・ます調』で統一されているか判定し、Yes/Noで返す。" severity: "error" - id: "no_out_of_allowlist_urls" type: "regex_forbid" pattern: "https?://(?!.*(npb\\.jp|mlb\\.com|japan-baseball\\.jp|hochi\\.news|nikkansports\\.com|sanspo\\.com|sponichi\\.co\\.jp|daily\\.co\\.jp))" severity: "error" - id: "has_citations_section" type: "regex_require" pattern: "出典URL\\s*\\nhttps?://" severity: "error" - id: "min_length" type: "length" min_chars: 2800 severity: "warn" 実装上は、type を増やしてもよいですが、まずは上の4種（llm_judge / regex_forbid / regex_require / length）だけでも運用できます。 ──────────────────────── 処理フロー（パイプライン） ──────────────────────── A. research（内部処理、原則保存しない） サジェスト整形（重複除去） SERP取得（Top10 URL） PAA取得 関連検索取得 SERPのURLから「許可ドメインに一致するURL」を抽出し、根拠候補リスト化 競合上位ページ（例：Top5）を取得して 6-1) 見出し抽出 6-2) 文字数感推定（本文抽出→文字数） B. generate（Codexで本文生成） 7) research結果（サジェスト/PAA/見出し/文字数感/根拠候補）を材料に、本文を生成 ・語尾：ですます固定 ・出典URLは「許可ドメインの候補」からのみ採用 ・末尾に「出典URL」リストを出す C. validate（チェックリストゲート） 8) チェックリスト判定 9) 不合格なら、NG理由を渡して修正生成（最大2回） 10) 合格した最終本文のみ保存 D. image（Codexで画像用プロンプト生成） 11) アイキャッチ用プロンプト1本 12) 図解用プロンプト1本（例：年表/関係図/比較表のどれかを“図にする”前提の指示） ──────────────────────── 最小ディレクトリ構成（Python想定） ──────────────────────── seo-writer/ seowriter/ cli.py config.py research/ serp_google_playwright.py serp_fallback_ddg.py extract_headings.py extract_text.py generate/ prompts.py writer.py image_prompts.py validate/ checklist.py seowriter.yaml checklist.yaml allowlist_domains.txt pyproject.toml README.md ──────────────────────── Codex投入用：AGENTS.md（コピペ） ──────────────────────── このままリポジトリ直下に置いて Codex に実装させる前提の指示文です。 目的 - スポーツ系SEO記事を生成するCLIツール seowriter を作る。 - 入力：キーワード＋サジェスト（必須）。リライトは既存本文をstdin/ファイルで入力。 - 出力：コピペできる本文（日本語・ですます調）＋末尾に出典URL一覧。 - 出典URLはドメインホワイトリスト（allowlist_domains.txt）に一致するものだけ。ホワイトリスト外は一切出さない。 - 品質ゲート：checklist.yaml を読み込み、合格するまで自動修正。最大2回リトライ。 必須コマンド 1) seowriter new --kw "<kw>" --suggest "<file>" --out "<file>" 2) seowriter rewrite --kw "<kw>" --suggest "<file>" --in "<file or ->" --out "<file>" 3) seowriter image --kw "<kw>" --suggest "<file>" --out "<file>" 4) seowriter check --file "<article>" --checklist "<checklist>" 必須仕様 - SERP取得は「無料・スクレイピング寄り」。まず Playwright で google 検索結果を取得して Top10 URL / PAA / 関連検索 を抽出する。 - 競合上位ページ（Top5）は本文抽出して「見出し一覧」と「文字数感」を推定する。 - 生成は OpenAI のAPI（Python SDK）を使用。モデル名は環境変数 OPENAI_MODEL を利用し、固定しない。 - 生成プロンプトには以下を必ず含める： - ですます調 - ホワイトリスト外URL禁止 - 末尾に出典URLセクションを必ず作る - 入力サジェストとPAAを自然に回収する（不自然な羅列は避ける） - 競合見出しを参考に、論点漏れを減らす - 保存は最終成果物のみ（research結果はデフォルト保存しない）。ただしデバッグ用に --save-research フラグは用意してもよい。 チェックリスト実装 - checklist.yaml の rules を読み込んで評価できるようにする。 - 最低限サポートする rule type は以下： - regex_require - regex_forbid - length - llm_judge（LLMにYes/No判定させる） - 不合格の場合、NG理由（どのルールで落ちたか）を修正プロンプトに渡して再生成。 成果物 - 実行例を README.md に載せる - pytestで最低限のユニットテスト（チェックリスト、allowlist検証、suggest読み込み）を用意 この状態で、あなた側でやることは「allowlist_domains.txt と checklist.yaml を実データに差し替える」だけで運用に入れます。 要件定義をCODEXにかくので。AGENTS.mdファイルにかきこんでください。 Thought for 1m 7s AGENTS.md をダウンロード 中身もそのまま貼ります。 # AGENTS.md — seowriter（スポーツSEO記事生成CLI）要件定義 v1.0 このドキュメントは、Codex に実装を依頼するための「仕様＋受け入れ条件＋タスク分割」を1枚にまとめたものです。 対象は CLI ツール seowriter。自分1人で使う前提、1サイト固定、スポーツ系SEO記事の「本文」を生成します。 --- ## 0. 目的（最優先） - スポーツ系SEO記事を **1日1本** ペースで作るため、以下を自動化する - SERP上位URL / PAA / 関連検索 / サジェストの取得（無料・スクレイピング寄り） - 競合上位ページの見出し抽出と文字数感の推定 - 上記を材料に、**日本語・ですます調**の本文を生成 - 既存のチェックリストで合格するまで自動修正（最大2回） - 出典URLは **ドメインAllowlistのみ** 採用し、末尾に一覧として出力 --- ## 1. スコープ（やる / やらない） ### やる（必須） - CLIのみ（Web UIなし） - 新規記事とリライト（半々運用） - 入力：キーワード＋サジェスト（必須） - リライト入力：既存本文を **stdin かファイル** で投入 - research（SERP/PAA/関連検索/見出し抽出/文字数感） - generate（本文生成） - validate（チェックリスト判定→NGなら修正再生成） - output（本文＋末尾に「出典URL」一覧） - 画像：**アイキャッチ用**と**図解用**の「画像生成プロンプト」を出力する（画像ファイル生成は任意フラグ） ### やらない（v1.0では不要） - 中間成果物の常時保存（デフォルトは保存しない） - 内部リンク自動挿入（今回は対象外） - 記事の進捗管理、順位計測、GA/GSC連携（対象外） - 複数サイト切替（1サイト固定） --- ## 2. 入出力仕様 ### 入力 - 必須： - --kw：メインキーワード（例：\"山本由伸 実家 金持ち\"） - --suggest：サジェストの行リスト（1行1サジェストのテキストファイル） - リライトのみ： - --in：既存本文（ファイルパス or - で stdin） ### 出力（記事ファイル） - 形式：プレーンテキスト（Markdown/HTMLタグは出さない） - 本文：日本語・ですます調 - 末尾に以下を必ず追加する（空行区切りでOK） 出典URL https://... https://... - 本文中のURLは「出さない」運用でも良い（推奨：本文は媒体名のみ触れ、URLは末尾に集約） - ただし、末尾のURLは **Allowlist外を一切出さない**（厳格） --- ## 3. 外部リンク制約（Allowlist） - allowlist_domains.txt に列挙したドメインのみ、出典URLとして採用可能 - Allowlist外のURLは - 本文中に出さない - 末尾の出典URLにも出さない - research段階で見つけても「候補」扱いせず破棄 --- ## 4. チェックリスト（品質ゲート） - 既存チェックリストを利用（YAML/テキストを渡す） - v1.0 でツール側が最低限サポートするルールタイプ： - regex_require - regex_forbid - length - llm_judge（LLMに Yes/No 判定させる） - **合格が必須ゲート** - 不合格の場合は、落ちたルール一覧（理由）を「修正指示」として生成プロンプトに渡し、再生成 - 最大 max_revision_attempts=2 回までリトライ - 2回失敗したら終了コードを非0で返し、NG理由を標準出力に出す --- ## 5. 取得データ（research） ### 必須（無料・スクレイピング寄り） - Google検索のSERPから取得 - Top10 URL - PAA（People Also Ask） - 関連検索 - 可能ならサジェスト（SERPに出る範囲、または別取得） - 競合ページ（Top5想定）から取得 - 見出し抽出（h1/h2/h3相当） - 文字数感（本文抽出→文字数） ### 実装方針（推奨） - SERP取得：PlaywrightでGoogle検索結果ページを開き、DOMから抽出 - ページ本文抽出：trafilatura / readability-lxml / newspaper3k のいずれか（依存関係が軽いものを優先） - 見出し抽出：HTMLから hタグを抽出して整形（重複除去） ### 実行時の制御 - タイムアウト、リトライ、待機（簡易でよい） - 取得失敗時は「欠損あり」で生成へ進んでよい（ただし出典URLはAllowlist内のみ） --- ## 6. 生成（Codex/OpenAI API） - 生成は OpenAI API を利用（Python SDK） - モデル名は固定しない：環境変数 OPENAI_MODEL を参照 - APIキー：OPENAI_API_KEY ### 生成に渡す材料 - kw - suggest（入力の行リスト） - PAA / 関連検索 - 競合見出し一覧（Top5） - 競合の文字数感（レンジ） - Allowlist内で拾えた「根拠候補URL」（媒体名/URL） ### 生成の必須制約（プロンプトで拘束） - ですます調 - 不自然な羅列の禁止（サジェストの詰め込み禁止、自然文で回収） - 末尾に「出典URL」一覧を必ず作る（Allowlist内のみ） - 本文中にURLを出さない（出典は媒体名で言及、URLは末尾） - 競合見出しを参考に「論点漏れを減らす」 - 事実断定は「根拠候補URLがある範囲」でのみ（根拠がない要素は断定しない） --- ## 7. 画像（アイキャッチ／図解） - seowriter image は、以下2本のプロンプトを出力する - hero_prompt：アイキャッチ用 - diagram_prompt：図解用（年表/関係図/比較表のいずれか、記事内容に合うものを選ぶ） - v1.0のデフォルトは「プロンプト出力のみ」 - 任意で --render フラグを用意して、画像ファイル生成まで行える拡張余地を残す（ただし必須ではない） --- ## 8. CLI（必須コマンド） コマンド名：seowriter 1) 新規記事 - seowriter new --kw "<kw>" --suggest "<file>" --out "<file>" 2) リライト（stdin対応必須） - seowriter rewrite --kw "<kw>" --suggest "<file>" --in "<file or ->" --out "<file>" - 例：cat old.txt | seowriter rewrite --kw "..." --suggest s.txt --in - --out out.txt 3) 画像プロンプト - seowriter image --kw "<kw>" --suggest "<file>" --out "<file>" 4) チェック単体 - seowriter check --file "<article>" --checklist "<checklist.yaml>" 共通オプション（あると嬉しい） - --config seowriter.yaml - --save-research（デフォルト false） - --debug（ログ増やす） --- ## 9. 設定ファイル（seowriter.yaml） - 例（スキーマはこれに合わせる）
yaml
site:
  name: "sports-site"
  tone: "desumasu"

serp:
  provider: "google_playwright"
  locale: "ja-JP"
  region: "JP"
  device: "mobile"
  top_n: 10
  timeout_sec: 25

crawl:
  fetch_top_pages: 5
  max_chars_per_page: 120000

allowlist:
  domains_file: "./allowlist_domains.txt"

check:
  checklist_path: "./checklist.yaml"
  max_revision_attempts: 2

output:
  format: "plain"
  include_citations: true
  save_research: false

images:
  enabled: true
  outputs: ["hero_prompt", "diagram_prompt"]
10. 最小ディレクトリ構成（Python想定）
seo-writer/
  seowriter/
    __init__.py
    cli.py
    config.py
    research/
      serp_google_playwright.py
      extract_text.py
      extract_headings.py
    generate/
      prompts.py
      writer.py
      image_prompts.py
    validate/
      checklist.py
      allowlist.py
  seowriter.yaml
  checklist.yaml
  allowlist_domains.txt
  pyproject.toml
  README.md
  tests/
    test_allowlist.py
    test_checklist.py
    test_suggest.py
11. 受け入れ条件（Acceptance Criteria）
動作

new / rewrite / image / check が動く

rewrite は stdin 入力が動く（--in -）

生成記事の末尾に「出典URL」一覧が必ず付く

出典URLは Allowlistドメインのみ（外部URL混入ゼロ）

チェックリスト不合格時に、最大2回まで自動修正する

2回失敗したら非0終了し、落ちたルールを出力する

テスト

allowlist判定（許可/不許可）のユニットテスト

checklist判定のユニットテスト（regex_require/forbid/length）

suggestファイルの読み込み（重複除去・空行除去）のテスト

12. 実装タスク（Codex向け）

CLI骨組み（Typer推奨、Clickでも可）

設定読み込み（YAML）

allowlist実装（ドメイン抽出＋許可判定）

checklist実装（type別評価、結果集約）

research実装（PlaywrightでSERP抽出：Top10/PAA/関連検索）

fetch & parse 実装（Top5ページ取得→見出し抽出→文字数推定）

generate実装（OpenAI SDK、環境変数モデル、プロンプト整備）

validate→修正ループ実装（最大2回）

imageプロンプト生成実装（hero/diagram）

README（インストール・実行例・設定例）

pytest（最低限）

13. 実行例（READMEに載せる）

新規

seowriter new --kw "山本由伸 実家 金持ち" --suggest suggest.txt --out out.txt

リライト

cat old.txt | seowriter rewrite --kw "山本由伸 実家 金持ち" --suggest suggest.txt --in - --out out.txt

画像

seowriter image --kw "山本由伸 実家 金持ち" --suggest suggest.txt --out image_prompts.txt

チェック

seowriter check --file out.txt --checklist checklist.yaml

14. 環境変数

OPENAI_API_KEY（必須）

OPENAI_MODEL（任意：未指定なら実装側のデフォルト）

 ​:contentReference[oaicite:0]{index=0}​　CATでAGENT.
