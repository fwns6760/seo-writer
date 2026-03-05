from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import load_config
from .generate.image_prompts import generate_image_prompts
from .generate.writer import ArticleWriter
from .io import read_input_text, read_suggest_lines, write_text
from .research import collect_research
from .validate.allowlist import filter_allowed_urls, read_allowlist
from .validate.checklist import evaluate_checklist, load_checklist, render_failures


def run_new(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    suggests = read_suggest_lines(args.suggest)
    allowlist = read_allowlist(cfg.allowlist.domains_file)

    research = collect_research(
        keyword=args.kw,
        top_n=cfg.serp.top_n,
        fetch_top_pages=cfg.crawl.fetch_top_pages,
        max_chars=cfg.crawl.max_chars_per_page,
        timeout_sec=cfg.serp.timeout_sec,
    )

    writer = ArticleWriter(allowed_domains=allowlist)
    article = writer.generate(
        keyword=args.kw,
        suggests=suggests,
        research=research,
        rewrite_source=None,
    )
    return _validate_and_save(article=article, research=research, cfg=cfg, out_path=args.out, writer=writer)


def run_rewrite(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    suggests = read_suggest_lines(args.suggest)
    rewrite_source = read_input_text(args.input)
    allowlist = read_allowlist(cfg.allowlist.domains_file)

    research = collect_research(
        keyword=args.kw,
        top_n=cfg.serp.top_n,
        fetch_top_pages=cfg.crawl.fetch_top_pages,
        max_chars=cfg.crawl.max_chars_per_page,
        timeout_sec=cfg.serp.timeout_sec,
    )

    writer = ArticleWriter(allowed_domains=allowlist)
    article = writer.generate(
        keyword=args.kw,
        suggests=suggests,
        research=research,
        rewrite_source=rewrite_source,
    )
    return _validate_and_save(article=article, research=research, cfg=cfg, out_path=args.out, writer=writer)


def run_image(args: argparse.Namespace) -> int:
    _ = load_config(args.config)
    suggests = read_suggest_lines(args.suggest)
    out = generate_image_prompts(keyword=args.kw, suggests=suggests)
    write_text(args.out, out)
    return 0


def run_check(args: argparse.Namespace) -> int:
    text = Path(args.file).read_text(encoding="utf-8")
    checklist = load_checklist(args.checklist)
    report = evaluate_checklist(text, checklist)

    print(f"PASS: {report['passed']}")
    if report["errors"] or report["warnings"]:
        print(render_failures(report))
    return 0 if report["passed"] else 1


def _validate_and_save(article: str, research: dict, cfg, out_path: str, writer: ArticleWriter) -> int:
    checklist = load_checklist(cfg.check.checklist_path)
    allowlist = read_allowlist(cfg.allowlist.domains_file)
    allowed_urls = filter_allowed_urls(research.get("top_urls", []), allowlist)

    current = article
    report = evaluate_checklist(current, checklist)
    for _ in range(cfg.check.max_revision_attempts):
        if report["passed"]:
            break
        failures = render_failures(report)
        current = writer.revise(previous_text=current, failures=failures, allowed_urls=allowed_urls)
        report = evaluate_checklist(current, checklist)

    if not report["passed"]:
        print("quality gate failed")
        print(render_failures(report))
        return 1

    write_text(out_path, current)
    if cfg.output.save_research:
        write_text(out_path + ".research.json", json.dumps(research, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="seowriter")
    parser.add_argument("--config", default="seowriter.yaml")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new")
    p_new.add_argument("--kw", required=True)
    p_new.add_argument("--suggest", required=True)
    p_new.add_argument("--out", required=True)
    p_new.set_defaults(func=run_new)

    p_rewrite = sub.add_parser("rewrite")
    p_rewrite.add_argument("--kw", required=True)
    p_rewrite.add_argument("--suggest", required=True)
    p_rewrite.add_argument("--in", dest="input", required=True)
    p_rewrite.add_argument("--out", required=True)
    p_rewrite.set_defaults(func=run_rewrite)

    p_image = sub.add_parser("image")
    p_image.add_argument("--kw", required=True)
    p_image.add_argument("--suggest", required=True)
    p_image.add_argument("--out", required=True)
    p_image.set_defaults(func=run_image)

    p_check = sub.add_parser("check")
    p_check.add_argument("--file", required=True)
    p_check.add_argument("--checklist", required=True)
    p_check.set_defaults(func=run_check)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
