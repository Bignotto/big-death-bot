from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class ExtractResult:
    is_obituary: bool
    count_in_period: int
    date_coverage_start: Optional[date]
    date_coverage_end: Optional[date]
    confidence: float
    method: str


class SourceAdapter:
    domains: set[str] = set()

    def matches(self, url: str) -> bool:
        return any(url.startswith(f"http://{d}") or url.startswith(f"https://{d}") for d in self.domains)

    def extract(self, url: str, html: bytes, period_start: date, period_end: date) -> ExtractResult:
        raise NotImplementedError

