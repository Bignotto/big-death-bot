from crawler.llm.validate import validate_llm_json


def test_validate_llm_json_schema():
    payload = {
        "is_obituary": True,
        "count_in_period": 12,
        "date_coverage": {"start": "2025-12-01", "end": "2025-12-15"},
        "confidence": 0.78,
        "notes": "ok",
    }
    res = validate_llm_json(payload)
    assert res.count_in_period == 12

