from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import httpx

from .logging import get_logger
from .robots import RobotsCache
from .utils import RateLimiter


logger = get_logger("http")


@dataclass
class FetchResult:
    url: str
    status_code: int
    content: bytes | None
    final_url: str
    etag: Optional[str]
    last_modified: Optional[str]
    from_cache: bool


class HttpClient:
    def __init__(self, user_agent: str, requests_per_minute: int):
        self.limiter = RateLimiter(requests_per_minute)
        self.session = httpx.Client(timeout=15, follow_redirects=True, headers={"User-Agent": user_agent})
        self.robots = RobotsCache(user_agent)
        # simple in-memory cache for ETag/Last-Modified per URL during a run
        self.cache_headers: Dict[str, Tuple[Optional[str], Optional[str]]] = {}

    def close(self):
        try:
            self.session.close()
        except Exception:
            pass

    def fetch(self, url: str) -> FetchResult:
        # robots.txt check
        if not self.robots.allowed(url):
            logger.info("robots_disallow", url=url)
            return FetchResult(url, 999, None, url, None, None, False)

        self.limiter.acquire()

        headers = {}
        etag, last_mod = self.cache_headers.get(url, (None, None))
        if etag:
            headers["If-None-Match"] = etag
        if last_mod:
            headers["If-Modified-Since"] = last_mod

        try:
            resp = self.session.get(url, headers=headers)
        except httpx.HTTPError as e:
            logger.warning("http_error", url=url, error=str(e))
            return FetchResult(url, 0, None, url, None, None, False)

        if resp.status_code == 304:
            logger.info("http_not_modified", url=url)
            return FetchResult(url, 304, None, str(resp.url), etag, last_mod, True)

        # Block if page signals login/paywall in a simple way
        text_sample = (resp.text or "")[:1000].lower()
        blocked_markers = ["captcha", "paywall", "sign in", "login", "blocker"]
        if any(m in text_sample for m in blocked_markers):
            logger.info("blocked_page_detected", url=str(resp.url))
            return FetchResult(url, 451, None, str(resp.url), None, None, False)

        etag = resp.headers.get("ETag")
        last_mod = resp.headers.get("Last-Modified")
        self.cache_headers[url] = (etag, last_mod)

        return FetchResult(url, resp.status_code, resp.content, str(resp.url), etag, last_mod, False)

