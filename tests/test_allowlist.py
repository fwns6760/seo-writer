from seowriter.validate.allowlist import filter_allowed_urls, is_allowed_url


def test_is_allowed_url_basic():
    allow = {"npb.jp", "mlb.com"}
    assert is_allowed_url("https://www.npb.jp/news", allow)
    assert is_allowed_url("https://mlb.com/teams", allow)
    assert not is_allowed_url("https://example.com/x", allow)


def test_filter_allowed_urls_dedup():
    allow = {"npb.jp"}
    urls = [
        "https://www.npb.jp/a",
        "https://www.npb.jp/a",
        "https://x.com/no",
    ]
    assert filter_allowed_urls(urls, allow) == ["https://www.npb.jp/a"]
