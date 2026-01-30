
from bs4 import BeautifulSoup

def test_fetch_article_mock(monkeypatch):
    def mock_get(*args, **kwargs):
        class MockResponse:
            content = b"<html><body><p>Test paragraph with enough content for the system to process.</p><p>Second paragraph ensures length requirements are met.</p></body></html>"
            def raise_for_status(self): pass
        return MockResponse()

    monkeypatch.setattr("requests.get", mock_get)
    from nqis.ingest import fetch_article
    content = fetch_article("http://test.com")
    assert "Test paragraph" in content
