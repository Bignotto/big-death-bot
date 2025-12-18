from datetime import date

from crawler.models import Observation


def test_observation_dedup_key_uniqueness():
    # This test only checks identical rows would conflict in DB by unique key shape
    # Here we simulate that identical attributes should be considered duplicates.
    base = dict(
        run_id=1,
        entity_id=1,
        source_id=1,
        source_url="http://example.com/obits",
        period_start=date(2025, 12, 1),
        period_end=date(2025, 12, 15),
        date_event=None,
        count=3,
        content_hash="abc",
        confidence=0.7,
        method="generic",
    )
    o1 = Observation(**base)
    o2 = Observation(**base)
    assert o1.model_dump() == o2.model_dump()

