from datetime import date

from crawler.llm.local_stub import LocalStubLLM
from crawler.models import LLMResult


def test_llm_stub_schema():
    llm = LocalStubLLM()
    out = llm.extract_count("text", date(2025, 12, 1), date(2025, 12, 15))
    assert isinstance(out, LLMResult)
    assert out.confidence == 0.0
    assert out.count_in_period == 0

