from __future__ import annotations

from datetime import date
from typing import Optional

from ..models import LLMResult


class LLMClient:
    def extract_count(self, text: str, period_start: date, period_end: date) -> LLMResult:
        raise NotImplementedError

