from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from typing import Protocol

from backend.app.agent_web import SearchResult, SearchUnavailable, TAG_RE

TAVILY_URL = "https://api.tavily.com/search"
RESEARCH_UNAVAILABLE = "Web research is unavailable"
NO_KEY = f"{RESEARCH_UNAVAILABLE}. Add TAVILY_API_KEY to .env and restart Dorood."
DEFAULT_PROVIDER = "tavily"
PROVIDERS = (DEFAULT_PROVIDER,)
USER_AGENT = "LaidOffHelper/1.0 (personal job research; local app)"


@dataclass
class SearchCall:
    results: list[SearchResult]
    credits: int = 0
    cached: bool = False


class SearchProvider(Protocol):
    name: str

    def configured(self) -> bool: ...

    def search(self, query: str, kind: str, timeout: float) -> SearchCall: ...


def _published(value: object) -> str | None:
    text = str(value or "").strip()
    if not text:
        return None
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    try:
        return parsedate_to_datetime(text).date().isoformat()
    except (TypeError, ValueError, IndexError, OverflowError):
        return None


def _credits(payload: dict) -> int:
    usage = payload.get("usage")
    if isinstance(usage, dict) and isinstance(usage.get("credits"), int):
        return max(0, usage["credits"])
    return 1


def _post_json(url: str, payload: dict, timeout: float, headers: dict[str, str]) -> tuple[int, bytes]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/json", **headers},
    )
    try:
        with urllib.request.urlopen(request, timeout=max(1.0, timeout)) as response:
            return response.status, response.read(2 * 1024 * 1024)
    except urllib.error.HTTPError as exc:
        body = exc.read(2 * 1024 * 1024) if exc.fp else b""
        return exc.code, body
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise RuntimeError("Web search failed") from exc


class TavilyProvider:
    name = "tavily"

    def configured(self) -> bool:
        return bool(os.environ.get("TAVILY_API_KEY", "").strip())

    def search(self, query: str, kind: str, timeout: float) -> SearchCall:
        key = os.environ.get("TAVILY_API_KEY", "").strip()
        if not key:
            raise SearchUnavailable(NO_KEY)
        payload: dict[str, object] = {
            "query": query,
            "search_depth": "basic",
            "topic": "news" if kind == "news" else "general",
            "max_results": 10,
            "include_answer": False,
            "include_raw_content": False,
            "include_images": False,
            "include_published_date": True,
            "include_usage": True,
            "auto_parameters": False,
        }
        if kind == "news":
            payload["time_range"] = "year"
        status, body = _post_json(
            TAVILY_URL,
            payload,
            timeout,
            {"Accept": "application/json", "Authorization": f"Bearer {key}"},
        )
        if status == 432:
            raise SearchUnavailable(RESEARCH_UNAVAILABLE)
        if status != 200:
            raise RuntimeError("Web search failed")
        try:
            data = json.loads(body.decode("utf-8", errors="replace"))
        except json.JSONDecodeError as exc:
            raise RuntimeError("Web search failed") from exc
        if not isinstance(data, dict):
            raise RuntimeError("Web search failed")
        results = []
        for entry in data.get("results") or []:
            if not isinstance(entry, dict):
                continue
            link = str(entry.get("url") or "").strip()
            if not link:
                continue
            results.append(
                SearchResult(
                    title=TAG_RE.sub("", str(entry.get("title") or "")).strip(),
                    url=link,
                    description=TAG_RE.sub("", str(entry.get("content") or "")).strip(),
                    published=_published(entry.get("published_date")),
                )
            )
        return SearchCall(results=results, credits=_credits(data))


def provider_for(name: str) -> SearchProvider:
    if name == "tavily":
        return TavilyProvider()
    raise SearchUnavailable(RESEARCH_UNAVAILABLE)
