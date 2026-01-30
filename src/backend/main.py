from fastapi import FastAPI, HTTPException, Security, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
import os
import uuid
from typing import List, Optional
from pinecone import Pinecone

from .utils import load_env
from .encoder import encode_query, encode_text
from .generator import generate_nuance_data
from .auth import verify_user, security
from .quota import check_quota, log_search
from .payment import router as payment_router

load_env()

app = FastAPI()

app.include_router(payment_router)

# Allow CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Init Pinecone
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("nuance-map-v1")

class SearchResponse(BaseModel):
    items: List[dict]
    source: str # "db" or "genai"

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/search")
def search(
    q: str,
    user = Depends(verify_user),
    token: HTTPAuthorizationCredentials = Security(security)
):
    if not q:
        raise HTTPException(status_code=400, detail="Query empty")
    
    # Check Quota
    check_quota(user.id, token.credentials)
    
    # Log Search (Should be async or background task ideally, but sync for now)
    log_search(user.id, q, token.credentials)
    
    print(f"Searching for: {q} (User: {user.email})")
    
    # 1. Encode Query
    q_vec = encode_query(q)
    if not q_vec:
        raise HTTPException(status_code=500, detail="Encoding failed")

    # 2. Vector Search (Check if word exists)
    # matching strategy: finding the word itself or very close synonym
    results = index.query(
        vector=q_vec,
        top_k=1,
        include_metadata=True
    )
    
    hit = None
    if results.matches:
        top_match = results.matches[0]
        # Heuristic threshold for "Existence"
        # Gemini embeddings are normalized, dot product is cosine similarity.
        # Exact match is usually 1.0 (or close to it).
        # Let's say > 0.85 means found.
        if top_match.score > 0.85:
            hit = top_match

    if hit:
        # 3. DB Hit: Fetch Group
        group_id = hit.metadata.get("synonym_group_id")
        if group_id:
            print(f"Found in DB. Group: {group_id}")
            # Fetch entire group
            # Pinecone doesn't support "Fetch by filter" directly just "Query by filter".
            # We use a dummy vector (all zeros? or just reuse query) + filter.
            # But query vector is close to 'group', so it should work.
            # Or retrieve top_k=50 with filter.
            
            group_results = index.query(
                vector=q_vec, 
                top_k=50,
                filter={"synonym_group_id": group_id},
                include_metadata=True
            )
            
            items = [m.metadata for m in group_results.matches]
            # Metadata in Pinecone is flat dict? JSON storage depends on client usage.
            # Our generator returns dicts. Pinecone metadata supports string/number/bool/list of strings.
            # Complex objects (like collocations list) might need JSON stringifying if Pinecone SDK complains.
            # But the Python client handles dicts usually fine *if* structure is simple.
            # Let's rely on validation.
            
            # Since we will store metadata as-is, we return it.
            # We might need to un-stringify lists if we stored them as JSON strings.
            return {"source": "db", "items": items}

    # 4. Miss: Generate
    print(f"Not found in DB (Max score: {results.matches[0].score if results.matches else 0}). Generating...")
    generated_items = generate_nuance_data(q)
    
    if not generated_items:
         raise HTTPException(status_code=404, detail="Could not generate data")

    # 5. Upsert to DB (Async in production, Sync here for simplicity)
    vectors_to_upsert = []
    
    # Generate a unique group ID if not provided (generator usually does, but let's Ensure)
    # The generator prompt asks for it.
    
    for item in generated_items:
        # Encode content (Core logic: Embed the WORD itself)
        # We search by "Word" basically.
        v = encode_text(item["word"])
        if not v:
            continue
            
        # Clean metadata (Pinecone restrictions)
        # Lists must be list of strings.
        meta = item.copy()
        
        # Ensure ID
        if "id" not in meta:
             meta["id"] = f"{item['word']}_{uuid.uuid4().hex[:6]}"
        
        # Flatten nuance_vector for storage if needed, or keeping it as is?
        # Pinecone metadata doesn't support nested dicts well.
        # Better to store complex fields as JSON strings.
        import json
        meta["nuance_vector"] = json.dumps(item["nuance_vector"]) # stringify
        # tags/collocations are lists of strings, that's fine.
        
        vectors_to_upsert.append({
            "id": meta["id"],
            "values": v,
            "metadata": meta
        })

    if vectors_to_upsert:
        try:
            index.upsert(vectors=vectors_to_upsert)
            print(f"Upserted {len(vectors_to_upsert)} items.")
        except Exception as e:
            print(f"Upsert error: {e}")

    # Return the raw items (not the stringified metadata versions)
    return {"source": "genai", "items": generated_items}
