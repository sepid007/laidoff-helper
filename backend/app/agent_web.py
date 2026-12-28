from __future__ import annotations

import ipaddress
import json
import re
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser

MAX_PAGE_BYTES = 2 * 1024 * 1024
USER_AGENT = "LaidOffHelper/1.0 (personal job research; local app)"
CACHE_DAYS = 7
BLOCKED_STATUSES = {401, 403, 407, 429, 999}
SIGN_IN_PATH_RE = re.compile(
    r"(?i)(?:^|/)(?:log-?in|sign-?in|authwall|checkpoint|sso|auth)(?:/|$|[._-])"
)
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
TAG_RE = re.compile(r"<[^>]+>")


class FetchError(RuntimeError):
    pass


class SearchUnavailable(RuntimeError):
    pass


@dataclass
class Fetched:
    status: int
    final_url: str
    content_type: str
    body: bytes


@dataclass
class Page:
    url: str
    ok: bool
    skip_reason: str | None = None
    final_url: str | None = None
    title: str = ""
    text: str = ""
    published: str | None = None
    postings: list[dict] = field(default_factory=list)


@dataclass
class SearchResult:
    title: str
    url: str
    description: str = ""
    published: str | None = None


Searcher = Callable[[str, str, float], list[SearchResult]]
Reader = Callable[[str, float, bool], Page]

_searcher: Searcher | None = None
_reader: Reader | None = None
_provider_name = "tavily"
_provider_loaded = False


def set_searcher(searcher: Searcher | None) -> None:
    global _searcher
    _searcher = searcher


def set_reader(reader: Reader | None) -> None:
    global _reader
    _reader = reader


def load_search_provider() -> None:
    global _provider_name, _provider_loaded
    from backend.app import db, search_provider

    saved = None
    try:
        if db.db_path().exists():
            saved = db.get_app_setting("search_provider")
    except Exception:
        saved = None
    if saved in search_provider.PROVIDERS:
        _provider_name = saved
    else:
        _provider_name = search_provider.DEFAULT_PROVIDER
    _provider_loaded = True


def current_search_provider() -> str:
    if not _provider_loaded:
        load_search_provider()
    return _provider_name


def set_search_provider(name: str) -> str:
    global _provider_name, _provider_loaded
    from backend.app import db, search_provider

    if name not in search_provider.PROVIDERS:
        raise ValueError("Choose a search provider from the list.")
    db.save_app_setting("search_provider", name)
    _provider_name = name
    _provider_loaded = True
    return _provider_name


def search_configured() -> bool:
    if _searcher is not None:
        return True
    from backend.app import search_provider

    try:
        return search_provider.provider_for(current_search_provider()).configured()
    except SearchUnavailable:
        return False


def validate_link(link: str) -> str:
    value = (link or "").strip()
    parsed = urllib.parse.urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Use a link that starts with http:// or https://")
    host = parsed.hostname.lower()
    if host == "localhost" or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("That link points to this computer or a private network")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return value
    if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
        raise ValueError("That link points to this computer or a private network")
    return value


class _NoRedirectLoops(urllib.request.HTTPRedirectHandler):
    max_redirections = 5


def _fetch(url: str, timeout: float, headers: dict | None = None) -> Fetched:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.8", **(headers or {})},
    )
    opener = urllib.request.build_opener(_NoRedirectLoops())
    try:
        with opener.open(request, timeout=max(1.0, timeout)) as response:
            body = response.read(MAX_PAGE_BYTES + 1)
            return Fetched(
                response.status,
                response.geturl(),
                response.headers.get("Content-Type", ""),
                body,
            )
    except urllib.error.HTTPError as exc:
        return Fetched(exc.code, exc.geturl() or url, exc.headers.get("Content-Type", "") if exc.headers else "", b"")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise FetchError("The page could not be reached") from exc


def _decode(fetched: Fetched) -> str:
    charset = "utf-8"
    match = re.search(r"charset=([\w-]+)", fetched.content_type or "", re.I)
    if match:
        charset = match.group(1)
    try:
        return fetched.body[:MAX_PAGE_BYTES].decode(charset, errors="replace")
    except LookupError:
        return fetched.body[:MAX_PAGE_BYTES].decode("utf-8", errors="replace")


def _robots_allows(url: str, timeout: float) -> bool:
    parsed = urllib.parse.urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    try:
        fetched = _fetch(robots_url, timeout)
    except FetchError:
        return True
    if fetched.status in {401, 403}:
        return False
    if fetched.status >= 400:
        return True
    parser = urllib.robotparser.RobotFileParser()
    parser.parse(_decode(fetched).splitlines())
    return parser.can_fetch(USER_AGENT, url)


class _PageParser(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "form", "noscript", "svg", "template", "iframe"}
    BLOCK = {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "ul", "ol"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.title = ""
        self.meta_dates: list[str] = []
        self.json_ld: list[str] = []
        self.has_password = False
        self._skip_depth = 0
        self._in_title = False
        self._in_json_ld = False
        self._json_buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): (value or "") for key, value in attrs}
        if tag == "input" and values.get("type", "").lower() == "password":
            self.has_password = True
        if tag == "meta":
            name = (values.get("property") or values.get("name") or values.get("itemprop") or "").lower()
            if name in {"article:published_time", "datepublished", "date", "publish-date", "pubdate"}:
                self.meta_dates.append(values.get("content", ""))
            return
        if tag == "script" and values.get("type", "").lower() == "application/ld+json":
            self._in_json_ld = True
            self._json_buffer = []
            return
        if tag == "title":
            self._in_title = True
        if tag in self.SKIP:
            self._skip_depth += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_json_ld:
            self._in_json_ld = False
            self.json_ld.append("".join(self._json_buffer))
            return
        if tag == "title":
            self._in_title = False
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_json_ld:
            self._json_buffer.append(data)
            return
        if self._in_title:
            self.title += data
            return
        if not self._skip_depth:
            self.parts.append(data)


def _json_ld_objects(blocks: list[str]) -> list[dict]:
    found: list[dict] = []

    def walk(value: object) -> None:
        if isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            found.append(value)
            if "@graph" in value:
                walk(value["@graph"])

    for block in blocks:
        try:
            walk(json.loads(block.strip()))
        except (json.JSONDecodeError, ValueError):
            continue
    return found


def _types(item: dict) -> set[str]:
    value = item.get("@type")
    if isinstance(value, list):
        return {str(entry) for entry in value}
    return {str(value)} if value else set()


def _clean_text(text: str) -> str:
    lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in text.split("\n")]
    joined = "\n".join(line for line in lines if line)
    return joined[:MAX_PAGE_BYTES]


def parse_html(html: str) -> tuple[str, str, str | None, list[dict], bool]:
    parser = _PageParser()
    parser.feed(html)
    parser.close()
    objects = _json_ld_objects(parser.json_ld)
    postings = [item for item in objects if "JobPosting" in _types(item)]
    published = None
    for value in parser.meta_dates + [str(item.get("datePublished", "")) for item in objects]:
        match = DATE_RE.search(value or "")
        if match:
            published = match.group(1)
            break
    text = _clean_text("".join(parser.parts))
    return text, parser.title.strip(), published, postings, parser.has_password


def _real_read(url: str, timeout: float, check_robots: bool) -> Page:
    try:
        validate_link(url)
    except ValueError as exc:
        return Page(url=url, ok=False, skip_reason=str(exc))
    if check_robots and not _robots_allows(url, timeout):
        return Page(url=url, ok=False, skip_reason="The site's robots.txt does not allow reading this page")
    try:
        fetched = _fetch(url, timeout)
    except FetchError as exc:
        return Page(url=url, ok=False, skip_reason=str(exc))
    if fetched.status in BLOCKED_STATUSES:
        return Page(
            url=url,
            ok=False,
            final_url=fetched.final_url,
            skip_reason=f"Needs a sign-in or blocked readers (HTTP {fetched.status})",
        )
    if fetched.status >= 400:
        return Page(url=url, ok=False, final_url=fetched.final_url, skip_reason=f"The page answered HTTP {fetched.status}")
    final_path = urllib.parse.urlparse(fetched.final_url or url).path
    if SIGN_IN_PATH_RE.search(final_path):
        return Page(url=url, ok=False, final_url=fetched.final_url, skip_reason="Redirected to a sign-in page")
    content_type = (fetched.content_type or "").lower()
    if content_type and "html" not in content_type and "text/plain" not in content_type:
        return Page(url=url, ok=False, final_url=fetched.final_url, skip_reason="Not a readable web page")
    raw = _decode(fetched)
    if "html" in content_type or raw.lstrip().startswith("<"):
        text, title, published, postings, has_password = parse_html(raw)
    else:
        text, title, published, postings, has_password = _clean_text(raw), "", None, [], False
    if has_password and len(text) < 1500:
        return Page(url=url, ok=False, final_url=fetched.final_url, skip_reason="Looks like a sign-in page")
    return Page(
        url=url,
        ok=True,
        final_url=fetched.final_url,
        title=title,
        text=text,
        published=published,
        postings=postings,
    )


def read_page(url: str, timeout: float = 15, check_robots: bool = False) -> Page:
    if _reader is not None:
        return _reader(url, timeout, check_robots)
    return _real_read(url, timeout, check_robots)


def _cache_key(query: str) -> str:
    return " ".join((query or "").split()).casefold()


def _results_from_cache(raw: str) -> list[SearchResult]:
    data = json.loads(raw)
    results = []
    for entry in data if isinstance(data, list) else []:
        if not isinstance(entry, dict) or not entry.get("url"):
            continue
        results.append(
            SearchResult(
                title=str(entry.get("title") or ""),
                url=str(entry["url"]),
                description=str(entry.get("description") or ""),
                published=entry.get("published") if isinstance(entry.get("published"), str) else None,
            )
        )
    return results


def _cached_results(provider: str, query: str, kind: str) -> list[SearchResult] | None:
    from backend.app import db

    try:
        row = db.get_search_cache(provider, _cache_key(query), kind)
    except Exception:
        return None
    if row is None:
        return None
    try:
        saved = datetime.fromisoformat(str(row["saved_at"]))
    except ValueError:
        return None
    if saved.tzinfo is None:
        saved = saved.replace(tzinfo=timezone.utc)
    if datetime.now(timezone.utc) - saved > timedelta(days=CACHE_DAYS):
        return None
    try:
        return _results_from_cache(str(row["results_json"]))
    except (json.JSONDecodeError, TypeError, ValueError):
        return None


def _store_cache(provider: str, query: str, kind: str, results: list[SearchResult]) -> None:
    from backend.app import db

    payload = [
        {
            "title": item.title,
            "url": item.url,
            "description": item.description,
            "published": item.published,
        }
        for item in results
    ]
    try:
        db.save_search_cache(
            provider,
            _cache_key(query),
            kind,
            json.dumps(payload),
            datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        )
    except Exception:
        return


def search_call(query: str, kind: str = "web", timeout: float = 10):
    from backend.app import search_provider

    if _searcher is not None:
        return search_provider.SearchCall(results=_searcher(query, kind, timeout), credits=0)
    provider = search_provider.provider_for(current_search_provider())
    if not provider.configured():
        raise SearchUnavailable(search_provider.RESEARCH_UNAVAILABLE)
    cached = _cached_results(provider.name, query, kind)
    if cached is not None:
        return search_provider.SearchCall(results=cached, credits=0, cached=True)
    outcome = provider.search(query, kind, timeout)
    _store_cache(provider.name, query, kind, outcome.results)
    return outcome


def search(query: str, kind: str = "web", timeout: float = 10) -> list[SearchResult]:
    return search_call(query, kind, timeout).results
