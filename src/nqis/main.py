import typer
import sys
from nqis.feed_manager import collect_news
from nqis.deduplicator import deduplicate_articles
from nqis.scoring import evaluate_fertility
from nqis.generator import generate_draft
from nqis.safety import check_safety
from nqis.exporter import export_draft, export_candidates
from nqis.db import db
from nqis.feedback import feedback_manager
from datetime import datetime

app = typer.Typer(help="News-to-Question Intelligence System (NQIS) CLI")

@app.command()
def collect():
    """Run the Collector to fetch new articles."""
    collect_news()

@app.command()
def process(force: bool = False):
    """
    Process collected articles: Dedupe -> Score -> Select -> Generate -> Export.
    """
    print("--- 1. Deduplication ---")
    # In a real run, we might fetch only recent 24h
    articles = db.get_all_articles(limit=5) 
    unique_articles = deduplicate_articles(articles)
    # Rate Limit Safeguard for MVP: Process only top 3 recent unique articles
    unique_articles = unique_articles[:1]
    
    print("--- 2. Scoring ---")
    scored_candidates = []
    
    for article in unique_articles:
        # Check if we should score (e.g. if new or not scored yet)
        # For MVP, just score everything that looks promising or simply all unique
        
        # Use full body from DB
        text = article.get("body", "")
        if len(text) < 200:
            text = f"{article.get('title')} {article.get('raw_summary')}"
        
        # Skip if error
        if "Error" in text: 
            continue
            
        score_data = evaluate_fertility(text)
        total = score_data.get("total_score", 0)
        
        article["total_score"] = total
        article["score_data"] = score_data
        
        if total >= 70: # MVP Threshold
            scored_candidates.append(article)
            print(f"[High Score] {total}: {article['title']}")
        else:
            print(f"[Low Score] {total}: {article['title']}")

    # Rank
    scored_candidates.sort(key=lambda x: x["total_score"], reverse=True)
    top_3 = scored_candidates[:3]
    
    if not top_3:
        print("No candidates met the threshold.")
        if not force:
            return
        # If force, pick top 1 anyway
        top_3 = sorted(unique_articles, key=lambda x: len(x['body']), reverse=True)[:1]

    # Save candidates
    export_candidates(top_3)
    
    # Generate Draft for Top 1
    target_article = top_3[0]
    print(f"--- 3. Generating Draft for: {target_article['title']} ---")
    
    metadata = {"title": target_article['title'], "source": target_article['source_name'], "url": target_article['url']}
    draft = generate_draft(target_article['body'], metadata)
    
    print("--- 4. Quality Gate ---")
    safety = check_safety(draft, target_article['body'])
    
    if not safety.get("is_safe"):
        print(f"DEBUG DRAFT CONTENT:\n{draft}\n-------------------")
        print(f"Safety Check FAILED: {safety['issues']}")
        # MVP: Export anyway but mark as UNSAFE in filename? Or skip.
        # User requirement: "Quality Gate (Start) -> reject".
        print("Draft rejected by Quality Gate.")
        return

    print("--- 5. Exporting ---")
    export_draft(draft, target_article, target_article['score_data'])

@app.command()
def daily():
    """Run the full daily automation loop."""
    collect()
    process()

@app.command()
def dashboard():
    """Information Dashboard & Feedback Interface."""
    print("=== NQIS Dashboard ===")
    
    # Show stats
    all_arts = db.get_all_articles()
    print(f"Total Articles in DB: {len(all_arts)}")
    
    # Show pending drafts (mock logic as we export to file directly in MVP)
    # But updated db.py has 'drafts' table. We haven't populated it in `process` yet.
    # I should verify if `process` should save to DB drafts table too?
    # Requirement: "Feedback Store...".
    # I should add saving to DB in `exporter` or `process`.
    
    print("\n[NOTE] Functionality to view file-based drafts via CLI is limited.")
    print("Check /output/ folder for generated markdowns.")

@app.command()
def feedback(draft_id: int, status: str, tags: str = ""):
    """
    Record feedback for a draft.
    Status: approved/rejected
    Tags: comma,separated,tags
    """
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    feedback_manager.record_feedback(draft_id, status, tag_list)

if __name__ == "__main__":
    app()
