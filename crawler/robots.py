from __future__ import annotations

import urllib.robotparser
from urllib.parse import urlparse

from .logging import get_logger

logger = get_logger("robots")


class RobotsCache:
    def __init__(self, user_agent: str):
        self.user_agent = user_agent
        self._cache: dict[str, urllib.robotparser.RobotFileParser] = {}

    def allowed(self, url: str) -> bool:
        parsed = urlparse(url)
        base = f"{parsed.scheme}://{parsed.netloc}"
        rp = self._cache.get(base)
        if not rp:
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(base + "/robots.txt")
            try:
                rp.read()
            except Exception as e:
                logger.warning("robots_fetch_failed", url=base + "/robots.txt", error=str(e))
            self._cache[base] = rp
        return rp.can_fetch(self.user_agent, url)

