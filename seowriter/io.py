from __future__ import annotations

from pathlib import Path


def read_suggest_lines(path: str) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    seen: set[str] = set()
    result: list[str] = []
    for line in lines:
        clean = line.strip()
        if not clean or clean in seen:
            continue
        seen.add(clean)
        result.append(clean)
    return result


def read_input_text(input_path: str) -> str:
    if input_path == "-":
        import sys

        return sys.stdin.read()
    return Path(input_path).read_text(encoding="utf-8")


def write_text(path: str, content: str) -> None:
    Path(path).write_text(content, encoding="utf-8")
