import json
import numpy as np
from typing import List, Dict
from datetime import datetime
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity

from nqis.llm import get_embedding
from nqis.db import db
from nqis.settings import settings

OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent / "output"

def deduplicate_articles(articles: List[Dict], threshold: float = 0.85) -> List[Dict]:
    """
    Deduplicates articles based on semantic similarity of their titles (and potentially body).
    """
    if not articles:
        return []

    print(f"Deduplicating {len(articles)} articles...")
    
    # get embeddings
    vectors = []
    valid_articles = []
    
    for a in articles:
        try:
            # Combined text for better deduplication
            text_to_embed = f"{a['title']} {a['raw_summary']}"
            vec = get_embedding(text_to_embed)
            vectors.append(vec)
            valid_articles.append(a)
        except Exception as e:
            print(f"Failed to embed {a['url']}: {e}")
    
    if not vectors:
        return []

    vector_matrix = np.array(vectors)
    similarity_matrix = cosine_similarity(vector_matrix)
    
    unique_indices = []
    visited = set()
    
    for i in range(len(valid_articles)):
        if i in visited:
            continue
        
        unique_indices.append(i)
        visited.add(i)
        
        for j in range(i + 1, len(valid_articles)):
            if j in visited:
                continue
            
            if similarity_matrix[i][j] > threshold:
                visited.add(j)
                print(f"Duplicate found: '{valid_articles[j]['title']}' matches '{valid_articles[i]['title']}'")

    unique_articles = [valid_articles[i] for i in unique_indices]
    print(f"Retained {len(unique_articles)} unique articles.")
    return unique_articles

def run_deduplication():
    # 1. Get recent articles (e.g. last 24h, but for MVP just all from DB limit 50)
    # in real usage we filter by date.
    articles = db.get_all_articles(limit=50)
    
    if not articles:
        print("No articles in DB to deduplicate.")
        return

    # 2. Deduplicate
    unique_candidates = deduplicate_articles(articles)
    
    # 3. Export to candidates.json (temporary location or daily folder)
    today = datetime.now().strftime("%Y-%m-%d")
    out_path = OUTPUT_DIR / today
    out_path.mkdir(parents=True, exist_ok=True)
    
    candidate_file = out_path / "candidates.json"
    
    with open(candidate_file, "w", encoding="utf-8") as f:
        json.dump(unique_candidates, f, ensure_ascii=False, indent=2)
        
    print(f"Saved {len(unique_candidates)} candidates to {candidate_file}")

if __name__ == "__main__":
    run_deduplication()
