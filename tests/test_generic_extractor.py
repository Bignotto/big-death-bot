from datetime import date

from crawler.extractors.generic import GenericExtractor


def test_generic_extractor_basic_count():
    html = b"""
    <html><body>
    <h1>Obituário municipal</h1>
    <ul>
      <li>Joao - 2025-12-02</li>
      <li>Maria - 2025-12-03</li>
      <li>Jose - 2025-12-05</li>
    </ul>
    </body></html>
    """
    ext = GenericExtractor()
    res = ext.extract("http://example.com/obits", html, date(2025, 12, 1), date(2025, 12, 15))
    assert res.is_obituary is True
    assert res.count_in_period >= 3
    assert res.confidence >= 0.6

