from pathlib import Path

from seowriter.io import read_suggest_lines


def test_read_suggest_lines_dedup_and_strip(tmp_path: Path):
    p = tmp_path / "suggest.txt"
    p.write_text("A\n\n A \nB\n", encoding="utf-8")
    assert read_suggest_lines(str(p)) == ["A", "B"]
