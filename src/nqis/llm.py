
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

_model = None

def get_model():
    global _model
    if _model:
        return _model
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in environment variables. Please set it in .env")
    genai.configure(api_key=GOOGLE_API_KEY)
    _model = genai.GenerativeModel('models/gemini-flash-latest')
    return _model

# For embeddings, we'll use 'models/text-embedding-004'
EMBEDDING_MODEL = 'models/text-embedding-004'

def get_embedding(text: str) -> list[float]:
    """
    Get embedding for a single text using Gemini API.
    """
    if not GOOGLE_API_KEY:
        # Return mock or raise
        print("Warning: GOOGLE_API_KEY missing. Returning random embedding for testing.")
        import numpy as np
        return np.random.rand(768).tolist()

    genai.configure(api_key=GOOGLE_API_KEY)
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=text,
        task_type="clustering", # suitable for deduplication/similarity
    )
    return result['embedding']

class GeminiEmbeddings:
    """LangChain compatible embeddings wrapper for Google Gemini"""
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # Batching might be needed for large lists, but keeping simple for now
        # genai.embed_content supports batch but let's loop or use batch if easy.
        # "content" argument can be a list.
        # However, task_type "clustering" or "retrieval_document" might vary.
        # treating valid list.
        results = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=texts,
            task_type="retrieval_document"
        )
        # response['embedding'] is list of list if input is list
        return results['embedding']

    def embed_query(self, text: str) -> list[float]:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']
