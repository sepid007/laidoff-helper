import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from backend.app import agent_web, db, search_provider
from backend.app.agent_web import Fetched
from backend.app.db import init_db

ROBOTS_OPEN = Fetched(200, "https://example.com/robots.txt", "text/plain", b"User-agent: *\nAllow: /\n")
ROBOTS_CLOSED = Fetched(200, "https://example.com/robots.txt", "text/plain", b"User-agent: *\nDisallow: /\n")

POSTING_HTML = """
<html><head><title>Data Analyst - Northwind</title>
<meta property="article:published_time" content="2026-11-02T10:00:00Z">
<script type="application/ld+json">
{"@context": "https://schema.org", "@type": "JobPosting", "title": "Data Analyst",
 "hiringOrganization": {"@type": "Organization", "name": "Northwind"},
 "datePosted": "2026-11-01", "identifier": {"value": "NW-42"},
 "employmentType": "FULL_TIME",
 "jobLocation": {"address": {"streetAddress": "1 Market St", "addressLocality": "San Francisco",
   "addressRegion": "CA", "postalCode": "94105"}},
 "description": "<p>Analyze sales data.</p>"}
</script>
<script>var tracking = "ignore me";</script>
<style>.x{color:red}</style>
</head>
<body><nav>Home Jobs</nav><header>Site header</header>
<h1>Data Analyst</h1><p>Analyze sales data with SQL.</p>
<form><input name="q"></form>
<footer>Footer text</footer></body></html>
"""


@pytest.fixture()
def pages(monkeypatch: pytest.MonkeyPatch) -> dict:
    served: dict[str, Fetched] = {}
    calls: list[dict] = []

    def fake_fetch(url: str, timeout: float, headers: dict | None = None) -> Fetched:
        calls.append({"url": url, "timeout": timeout, "headers": headers or {}})
        if url in served:
            return served[url]
        if url.endswith("/robots.txt"):
            return ROBOTS_OPEN
        raise agent_web.FetchError("Not reachable")

    monkeypatch.setattr(agent_web, "_fetch", fake_fetch)
    return {"served": served, "calls": calls}


@pytest.mark.parametrize(
    "link",
    [
        "ftp://example.com/job",
        "file:///etc/passwd",
        "http://localhost:8000/api",
        "http://127.0.0.1/job",
        "http://10.0.0.5/job",
        "http://192.168.1.2/job",
        "http://[::1]/job",
        "not a link",
    ],
)
def test_rejects_links_that_are_not_public_web_pages(link: str) -> None:
    with pytest.raises(ValueError):
        agent_web.validate_link(link)


def test_accepts_public_links() -> None:
    assert agent_web.validate_link(" https://jobs.example.com/123 ") == "https://jobs.example.com/123"


def test_read_page_turns_html_into_text_and_reads_posting(pages: dict) -> None:
    pages["served"]["https://example.com/job"] = Fetched(
        200, "https://example.com/job", "text/html", POSTING_HTML.encode()
    )
    page = agent_web.read_page("https://example.com/job", timeout=5)
    assert page.ok
    assert page.title == "Data Analyst - Northwind"
    assert "Analyze sales data with SQL." in page.text
    for hidden in ("ignore me", "color:red", "Home Jobs", "Site header", "Footer text"):
        assert hidden not in page.text
    assert page.published == "2026-11-02"
    assert page.postings[0]["title"] == "Data Analyst"
    assert page.postings[0]["hiringOrganization"]["name"] == "Northwind"


def test_read_page_uses_json_ld_date_published(pages: dict) -> None:
    html = (
        '<html><head><script type="application/ld+json">'
        '{"@graph": [{"@type": "NewsArticle", "datePublished": "2026-10-05T08:00:00"}]}'
        "</script></head><body><p>News body</p></body></html>"
    )
    pages["served"]["https://news.example.com/a"] = Fetched(
        200, "https://news.example.com/a", "text/html; charset=utf-8", html.encode()
    )
    page = agent_web.read_page("https://news.example.com/a", timeout=5)
    assert page.published == "2026-10-05"


@pytest.mark.parametrize("status", [401, 403, 429, 999])
def test_read_page_skips_blocked_answers(pages: dict, status: int) -> None:
    pages["served"]["https://example.com/p"] = Fetched(status, "https://example.com/p", "text/html", b"")
    page = agent_web.read_page("https://example.com/p", timeout=5)
    assert not page.ok
    assert str(status) in page.skip_reason


@pytest.mark.parametrize("path", ["login", "signin", "authwall", "checkpoint/challenge"])
def test_read_page_skips_sign_in_redirects(pages: dict, path: str) -> None:
    pages["served"]["https://example.com/p"] = Fetched(
        200, f"https://example.com/{path}?next=/p", "text/html", b"<p>Please continue</p>"
    )
    page = agent_web.read_page("https://example.com/p", timeout=5)
    assert not page.ok
    assert "sign-in" in page.skip_reason


def test_read_page_skips_password_pages_with_little_text(pages: dict) -> None:
    html = b'<form><input type="email"><input type="password"></form><p>Welcome back</p>'
    pages["served"]["https://example.com/p"] = Fetched(200, "https://example.com/p", "text/html", html)
    page = agent_web.read_page("https://example.com/p", timeout=5)
    assert not page.ok
    assert "sign-in" in page.skip_reason


def test_read_page_skips_files_that_are_not_pages(pages: dict) -> None:
    pages["served"]["https://example.com/f"] = Fetched(
        200, "https://example.com/f", "application/zip", b"PK"
    )
    page = agent_web.read_page("https://example.com/f", timeout=5)
    assert not page.ok


def test_read_page_respects_robots_only_when_asked(pages: dict) -> None:
    pages["served"]["https://example.com/robots.txt"] = ROBOTS_CLOSED
    pages["served"]["https://example.com/p"] = Fetched(
        200, "https://example.com/p", "text/html", b"<p>Readable text</p>"
    )
    blocked = agent_web.read_page("https://example.com/p", timeout=5, check_robots=True)
    assert not blocked.ok
    assert "robots.txt" in blocked.skip_reason
    allowed = agent_web.read_page("https://example.com/p", timeout=5)
    assert allowed.ok


def test_read_page_caps_size(pages: dict) -> None:
    body = b"<p>" + b"a" * (agent_web.MAX_PAGE_BYTES + 5000) + b"</p>"
    pages["served"]["https://example.com/big"] = Fetched(200, "https://example.com/big", "text/html", body)
    page = agent_web.read_page("https://example.com/big", timeout=5)
    assert len(page.text) <= agent_web.MAX_PAGE_BYTES


def test_read_page_reports_unreachable(pages: dict) -> None:
    page = agent_web.read_page("https://nowhere.example.com/", timeout=5)
    assert not page.ok
    assert page.skip_reason


@pytest.fixture()
def search_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LAIDOFF_DATA_DIR", str(tmp_path / "data"))
    init_db()
    agent_web.load_search_provider()


def _tavily_body(**overrides: object) -> dict:
    body = {
        "results": [
            {
                "title": "Northwind - About",
                "url": "https://northwind.example.com/about",
                "content": "Northwind makes <strong>maps</strong>.",
                "published_date": "Tue, 01 Sep 2026 00:00:00 GMT",
            }
        ],
        "usage": {"credits": 1},
    }
    body.update(overrides)
    return body


def test_tavily_web_search_uses_basic_depth(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    calls: list[dict] = []

    def fake_post(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        calls.append({"url": url, "payload": payload, "timeout": timeout, "headers": headers})
        return 200, json.dumps(_tavily_body()).encode()

    monkeypatch.setattr(search_provider, "_post_json", fake_post)
    call = agent_web.search_call("Northwind company overview", "web", timeout=7)
    sent = calls[0]
    assert sent["url"] == "https://api.tavily.com/search"
    assert sent["payload"]["query"] == "Northwind company overview"
    assert sent["payload"]["search_depth"] == "basic"
    assert sent["payload"]["topic"] == "general"
    assert sent["payload"]["auto_parameters"] is False
    assert sent["payload"]["include_raw_content"] is False
    assert sent["payload"]["include_usage"] is True
    assert sent["headers"]["Authorization"] == "Bearer test-key"
    assert sent["timeout"] == 7
    assert call.credits == 1
    assert call.cached is False
    assert call.results[0].url == "https://northwind.example.com/about"
    assert call.results[0].description == "Northwind makes maps."
    assert call.results[0].published == "2026-09-01"


def test_tavily_news_search_uses_past_year(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    calls: list[dict] = []

    def fake_post(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        calls.append(payload)
        return 200, json.dumps(
            {
                "results": [
                    {
                        "title": "Layoffs",
                        "url": "https://news.example.com/l",
                        "content": "Cuts",
                        "published_date": "2026-08-01",
                    }
                ],
                "usage": {"credits": 1},
            }
        ).encode()

    monkeypatch.setattr(search_provider, "_post_json", fake_post)
    results = agent_web.search("Northwind layoffs", "news", timeout=5)
    assert calls[0]["topic"] == "news"
    assert calls[0]["time_range"] == "year"
    assert calls[0]["search_depth"] == "basic"
    assert results[0].published == "2026-08-01"


def test_search_cache_avoids_a_second_paid_request(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    calls = {"count": 0}

    def fake_post(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        calls["count"] += 1
        return 200, json.dumps(_tavily_body()).encode()

    monkeypatch.setattr(search_provider, "_post_json", fake_post)
    first = agent_web.search_call("Northwind company overview", "web", timeout=5)
    second = agent_web.search_call("Northwind company overview", "web", timeout=5)
    assert calls["count"] == 1
    assert first.credits == 1
    assert second.cached is True
    assert second.credits == 0
    assert second.results[0].url == first.results[0].url


def test_search_cache_expires_after_seven_days(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    calls = {"count": 0}

    def fake_post(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        calls["count"] += 1
        return 200, json.dumps(_tavily_body()).encode()

    monkeypatch.setattr(search_provider, "_post_json", fake_post)
    agent_web.search("Northwind company overview", "web", timeout=5)
    old = (datetime.now(timezone.utc) - timedelta(days=8)).replace(microsecond=0).isoformat()
    with db.connect() as connection:
        connection.execute("UPDATE search_cache SET saved_at = ?", (old,))
    agent_web.search("Northwind company overview", "web", timeout=5)
    assert calls["count"] == 2


def test_missing_key_and_used_credits_are_unavailable(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    assert not agent_web.search_configured()
    with pytest.raises(agent_web.SearchUnavailable, match="Web research is unavailable"):
        agent_web.search("anything", "web", timeout=5)

    monkeypatch.setenv("TAVILY_API_KEY", "test-key")

    def exhausted(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        return 432, b'{"detail":{"error":"usage limit"}}'

    monkeypatch.setattr(search_provider, "_post_json", exhausted)
    with pytest.raises(agent_web.SearchUnavailable, match="Web research is unavailable"):
        agent_web.search("Northwind company overview", "web", timeout=5)


def test_search_errors_do_not_include_the_key(search_data: None, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAVILY_API_KEY", "secret-search-key")

    def boom(url: str, payload: dict, timeout: float, headers: dict) -> tuple[int, bytes]:
        raise RuntimeError("Web search failed")

    monkeypatch.setattr(search_provider, "_post_json", boom)
    with pytest.raises(RuntimeError) as caught:
        agent_web.search("Northwind company overview", "web", timeout=5)
    assert "secret-search-key" not in str(caught.value)


def test_searcher_seam_replaces_the_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)
    seen = []
    agent_web.set_searcher(lambda query, kind, timeout: seen.append((query, kind)) or [])
    try:
        assert agent_web.search_configured()
        assert agent_web.search("q", "news", timeout=5) == []
    finally:
        agent_web.set_searcher(None)
    assert seen == [("q", "news")]
