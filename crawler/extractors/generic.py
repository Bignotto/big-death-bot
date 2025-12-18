from __future__ import annotations

import re
from datetime import date, datetime
from typing import Optional

from bs4 import BeautifulSoup

from .base import ExtractResult, SourceAdapter


DATE_PATTERNS = [
    r"\b(\d{1,2})/(\d{1,2})/(\d{2,4})\b",
    r"\b(\d{4})-(\d{2})-(\d{2})\b",
]

OBITUARY_KEYWORDS = [
    "obituário",
    "obituario",
    "obituary",
    "falecimento",
    "falecimentos",
    "nota de falecimento",
    "necrologia",
]


class GenericExtractor(SourceAdapter):
    domains: set[str] = set()  # matches any

    def extract(self, url: str, html: bytes, period_start: date, period_end: date) -> ExtractResult:
        soup = BeautifulSoup(html, "lxml")
        # Remove scripts/styles
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = soup.get_text(" ", strip=True).lower()

        is_obit = any(k in text for k in OBITUARY_KEYWORDS)

        # Count list items/cards as heuristic
        list_items = soup.find_all(["li", "article", "div"], class_=re.compile(r"(obit|fale|obitu)"))
        count_candidates = len(list_items)

        # Fallback: count repeated date patterns within period
        date_hits = 0
        for pat in DATE_PATTERNS:
            for m in re.finditer(pat, text):
                d = self._parse_date(m)
                if d and (period_start <= d <= period_end):
                    date_hits += 1

        # Final count heuristic
        count = max(count_candidates, date_hits)

        confidence = 0.3
        if is_obit and count > 0:
            confidence = 0.6
        if is_obit and count >= 5:
            confidence = 0.7

        # Rough coverage estimation (use min/max dates found)
        coverage_start: Optional[date] = None
        coverage_end: Optional[date] = None
        dates_found: list[date] = []
        for pat in DATE_PATTERNS:
            for m in re.finditer(pat, text):
                d = self._parse_date(m)
                if d:
                    dates_found.append(d)
        if dates_found:
            coverage_start = min(dates_found)
            coverage_end = max(dates_found)

        return ExtractResult(
            is_obituary=is_obit,
            count_in_period=count,
            date_coverage_start=coverage_start,
            date_coverage_end=coverage_end,
            confidence=confidence,
            method="generic",
        )

    @staticmethod
    def _parse_date(m: re.Match) -> Optional[date]:
        try:
            if len(m.groups()) == 3 and "/" in m.group(0):
                d, mth, y = m.groups()
                y = int(y)
                if y < 100:
                    y += 2000
                return date(int(y), int(mth), int(d))
            if len(m.groups()) == 3 and "-" in m.group(0):
                y, mth, d = map(int, m.groups())
                return date(y, mth, d)
        except Exception:
            return None
        return None

