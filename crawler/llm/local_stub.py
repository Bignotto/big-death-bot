from __future__ import annotations

from datetime import date

from ..models import LLMResult
from .base import LLMClient


class LocalStubLLM(LLMClient):
    def extract_count(self, text: str, period_start: date, period_end: date) -> LLMResult:
        # Very conservative stub: never claims obituary, zero count
        return LLMResult(
            is_obituary=False,
            count_in_period=0,
            date_coverage={"start": None, "end": None},
            confidence=0.0,
            notes="stub"
        )

