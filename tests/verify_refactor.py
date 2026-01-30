
import os
import sys

# Ensure src is in python path
sys.path.append(os.path.join(os.getcwd(), 'src'))

# Manually mock ArticleMetadata for deduplicator
class ArticleMetadata:
    def __init__(self, title):
        self.title = title

def test_imports():
    try:
        from nqis.llm import model
        print("✅ Import nqis.llm successful")
    except ImportError as e:
        print(f"❌ Import nqis.llm failed: {e}")

def test_scoring():
    from nqis.scoring import evaluate_fertility
    text = "A new policy was introduced today regarding city park usage. Some residents argue it restricts freedom, while the council says it ensures safety."
    print("\n--- Testing Scoring ---")
    try:
        result = evaluate_fertility(text)
        print(f"Result keys: {result.keys()}")
        if 'total_score' in result:
            print("✅ Scoring successful")
        else:
            print(f"❌ Scoring failed: {result}")
    except Exception as e:
        print(f"❌ Scoring exception: {e}")

def test_generator():
    from nqis.generator import generate_draft
    text = "The city council voted 5-54 to ban e-scooters on sidewalks."
    print("\n--- Testing Generator ---")
    try:
        draft = generate_draft(text)
        if "#" in draft:
            print("✅ Generator successful (Markdown content detected)")
        else:
            print(f"❌ Generator output unexpected: {draft[:50]}")
    except Exception as e:
        print(f"❌ Generator exception: {e}")

def test_safety():
    from nqis.safety import check_safety
    draft = "The city council banned e-scooters."
    original = "The city council voted to ban e-scooters."
    print("\n--- Testing Safety ---")
    try:
        result = check_safety(draft, original)
        print(f"Result: {result}")
        if 'is_safe' in result:
            print("✅ Safety check successful")
        else:
            print("❌ Safety check failed structure")
    except Exception as e:
        print(f"❌ Safety check exception: {e}")

def test_deduplicator():
    from nqis.deduplicator import deduplicate_articles
    articles = [
        ArticleMetadata("City bans e-scooters"),
        ArticleMetadata("E-scooters banned by city"), # Should be duplicate
        ArticleMetadata("New library opens next week") # Unique
    ]
    print("\n--- Testing Deduplicator ---")
    try:
        unique = deduplicate_articles(articles)
        print(f"Input: {len(articles)} -> Output: {len(unique)}")
        if len(unique) < len(articles):
            print("✅ Deduplication successful")
        else:
            print("⚠️ Deduplication might be failing (or threshold too high/model difference)")
    except Exception as e:
        print(f"❌ Deduplicator exception: {e}")

def test_embeddings_wrapper():
    from nqis.llm import GeminiEmbeddings
    print("\n--- Testing GeminiEmbeddings (LangChain Wrapper) ---")
    try:
        embeddings = GeminiEmbeddings()
        docs = ["Hello world", "Another document"]
        vectors = embeddings.embed_documents(docs)
        print(f"Docs Vectors: {len(vectors)}x{len(vectors[0])}")
        
        query_vec = embeddings.embed_query("Search query")
        print(f"Query Vector: {len(query_vec)}")
        
        if len(vectors) == 2 and len(query_vec) > 0:
            print("✅ GeminiEmbeddings successful")
        else:
            print("❌ GeminiEmbeddings output unexpected")
    except Exception as e:
        print(f"❌ GeminiEmbeddings exception: {e}")

if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("⚠️ GOOGLE_API_KEY not found. Please set it in .env or environment.")
        # Try to load from .env file just in case
        from dotenv import load_dotenv
        load_dotenv()
        
    if os.getenv("GOOGLE_API_KEY"):
        test_imports()
        test_scoring()
        test_generator()
        test_safety()
        test_deduplicator()
        test_embeddings_wrapper()
    else:
        print("❌ Cannot run tests without API Key.")
