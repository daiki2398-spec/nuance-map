from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn
from contextlib import asynccontextmanager

from nqis.db import db
from nqis.feed_manager import collect_news
from nqis.deduplicator import deduplicate_articles
from nqis.scoring import evaluate_fertility
from nqis.generator import generate_draft
from nqis.exporter import export_draft, export_candidates
from nqis.settings import settings

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NQIS API", description="News-to-Question Intelligence System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Article(BaseModel):
    url: str
    title: str
    source_name: str
    published_date: str
    total_score: Optional[int] = 0
    score_data: Optional[Dict] = None

class DraftRequest(BaseModel):
    article_url: str

@app.post("/collect")
async def trigger_collect(background_tasks: BackgroundTasks):
    """Trigger news collection in background."""
    background_tasks.add_task(collect_news)
    return {"status": "Collection started in background"}

@app.get("/candidates", response_model=List[Article])
def get_candidates(limit: int = 10):
    """Get top scored candidates."""
    # Logic similar to main.py process() but simpler for API
    # 1. Get articles from DB
    articles = db.get_all_articles(limit=50) 
    
    # 2. In a real app, we should persist scores in DB. 
    # For MVP, we might re-score or check if scores exist in DB.
    # Current DB schema has 'candidates' table but populate logic was in main.py export.
    # Let's adjust DB to fetch from 'candidates' table or score on demand?
    # Better: List all 'articles' and let user trigger 'score' or just show recent.
    
    # For this stage, let's just return articles sorted by date.
    # FUTURE: Implement persisted scores properly.
    return articles[:limit]

@app.post("/process/score")
def trigger_scoring():
    """Trigger scoring pipeline (Dedupe -> Score)."""
    # This might take time, so simple MVP logic:
    articles = db.get_all_articles(limit=10)
    unique_articles = deduplicate_articles(articles)
    
    scored = []
    for art in unique_articles[:3]: # Limit for API safety
         score_data = evaluate_fertility(art.get("body", "")[:5000])
         art["score_data"] = score_data
         art["total_score"] = score_data.get("total_score", 0)
         scored.append(art)
         
    return scored

@app.post("/generate")
def generate_draft_endpoint(request: DraftRequest):
    """Generate draft for a specific article."""
    articles = db.get_all_articles(limit=100)
    target = next((a for a in articles if a["url"] == request.article_url), None)
    
    if not target:
        raise HTTPException(status_code=404, detail="Article not found")
        
    metadata = {
        "title": target["title"], 
        "source": target["source_name"],
        "url": target["url"]
    }
    
    draft_content = generate_draft(target["body"], metadata)
    
    # Check Safety (Optional for now, or include in response)
    
    return {
        "article_title": target["title"],
        "draft_content": draft_content
    }

if __name__ == "__main__":
    uvicorn.run("nqis.api:app", host="0.0.0.0", port=8000, reload=True)
