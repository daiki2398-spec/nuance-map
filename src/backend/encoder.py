import google.generativeai as genai
import os
from .utils import load_env

load_env()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

MODEL_NAME = "models/text-embedding-004"

def encode_text(text: str):
    """
    Generates embedding for a single string.
    Returns a list of floats (dimension 768).
    """
    try:
        result = genai.embed_content(
            model=MODEL_NAME,
            content=text,
            task_type="retrieval_document", # or retrieval_query depending on usage
            title="NuanceMap" # Optional, sometimes helps
        )
        return result['embedding']
    except Exception as e:
        print(f"Embedding failed: {e}")
        return []

def encode_query(text: str):
    """
    Generates embedding for a query.
    """
    try:
        result = genai.embed_content(
            model=MODEL_NAME,
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']
    except Exception as e:
        print(f"Query embedding failed: {e}")
        return []
