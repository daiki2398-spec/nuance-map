
from nqis.deduplicator import deduplicate_articles
from nqis.feed_manager import ArticleMetadata
from nqis.feed_manager import fetch_feeds

def test_deduplication(monkeypatch):
    # Mock Embeddings to avoid API cost and network
    class MockEmbeddings:
        def __init__(self, model): pass
        def embed_documents(self, texts):
            # Return orthogonal vectors for different texts to test clustering properly
            return [[1.0 if "Apple" in t else 0.0, 1.0 if "different" in t else 0.0] + [0.0]*1534 for t in texts]

    monkeypatch.setattr("nqis.deduplicator.OpenAIEmbeddings", MockEmbeddings)
    
    # Mock numpy because we might not have it installed in the test env context if mock is simple?
    # Actually we depend on it. But let's assume it works.
    
    articles = [
        ArticleMetadata(title="Apple releases new iPhone", url="u1", source_name="s1", category="c1"),
        ArticleMetadata(title="Apple releases new iPhone", url="u2", source_name="s2", category="c1"), # Duplicate
        ArticleMetadata(title="Something completely different", url="u3", source_name="s3", category="c2")
    ]
    
    # In our fake embedding, hash("Apple...") will be same, so cosine sim will be 1.0
    unique = deduplicate_articles(articles)
    
    # Should keep 2 (one iPhone, one different)
    # Note: Our fake embedding is a single vector direction per text. 
    # [v1, v1, v1...] . [v1, v1, v1...] = |v1|^2
    # It should work for identical strings.
    
    assert len(unique) == 2
    assert unique[0].title == "Apple releases new iPhone"
    assert unique[1].title == "Something completely different"

def test_feed_fetching_mock(monkeypatch):
    class MockEntry(dict):
        def __getattr__(self, name):
            if name in self: return self[name]
            raise AttributeError(name)

    class MockFeed:
        entries = [
             MockEntry({'title': 'Test Title', 'link': 'http://link', 'published': '2023-01-01', 'summary': 'Summary'})
        ]
    
    def mock_parse(url):
        return MockFeed()
        
    monkeypatch.setattr("feedparser.parse", mock_parse)
    
    # Mock os.path.exists to pass
    monkeypatch.setattr("os.path.exists", lambda x: True)
    # Mock load_sources
    monkeypatch.setattr("nqis.feed_manager.load_sources", lambda x: [{'name': 'Test', 'url': 'u', 'category': 'c'}])
    
    articles = fetch_feeds("dummy_path")
    assert len(articles) == 1
    assert articles[0].title == "Test Title"
