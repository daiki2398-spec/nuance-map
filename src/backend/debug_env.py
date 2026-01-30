import os
import sys
from .utils import load_env
from pinecone import Pinecone

def check():
    print("--- Starting Debug Check ---")
    load_env()
    
    g_key = os.getenv("GOOGLE_API_KEY")
    p_key = os.getenv("PINECONE_API_KEY")
    
    print(f"GOOGLE_API_KEY: '{g_key[:5]}...' (Len: {len(g_key) if g_key else 0})")
    print(f"PINECONE_API_KEY: '{p_key[:5]}...' (Len: {len(p_key) if p_key else 0})")
    
    if not p_key:
        print("FAIL: Pinecone Key missing.")
        return

    try:
        print("Attempting Pinecone Init...")
        pc = Pinecone(api_key=p_key)
        indexes = pc.list_indexes()
        print(f"SUCCESS: Connected to Pinecone. Indexes: {[i.name for i in indexes]}")
    except Exception as e:
        print(f"FAIL: Pinecone Error: {e}")

if __name__ == "__main__":
    check()
