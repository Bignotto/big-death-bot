from __future__ import annotations

from typing import Any, Dict

from ..models import LLMResult


def validate_llm_json(payload: Dict[str, Any]) -> LLMResult:
    """Validate LLM JSON strictly using Pydantic model."""
    return LLMResult.model_validate(payload)

