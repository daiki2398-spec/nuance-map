import os
import time
from pinecone import Pinecone, ServerlessSpec
from .utils import load_env

# Load keys
load_env()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "nuance-map-v1"
DIMENSION = 768 # Gemini text-embedding-004

def init_pinecone():
    if not PINECONE_API_KEY:
        raise ValueError("PINECONE_API_KEY not found.")
    
    pc = Pinecone(api_key=PINECONE_API_KEY)
    
    # Check if index exists
    existing_indexes = [i.name for i in pc.list_indexes()]
    
    if INDEX_NAME not in existing_indexes:
        print(f"Index '{INDEX_NAME}' not found. Creating...")
        pc.create_index(
            name=INDEX_NAME,
            dimension=DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        print(f"Index '{INDEX_NAME}' creation initiated. Waiting for readiness...")
        while not pc.describe_index(INDEX_NAME).status['ready']:
            time.sleep(1)
        print("Index is ready!")
    else:
        print(f"Index '{INDEX_NAME}' already exists.")

if __name__ == "__main__":
    try:
        init_pinecone()
    except Exception as e:
        print(f"Failed to initialize Pinecone: {e}")
