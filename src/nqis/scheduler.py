
import schedule
import time
import os
from datetime import datetime
from nqis.feed_manager import fetch_feeds
from nqis.deduplicator import deduplicate_articles
from nqis.scoring import evaluate_fertility
from nqis.generator import generate_draft
from nqis.safety import check_safety

def run_daily_loop(config_path: str = "config/sources.yaml", once: bool = False):
    """
    Main automation loop.
    1. Fetch
    2. Deduplicate
    3. Score
    4. Generate
    5. Save
    """
    print(f"[{datetime.now()}] Starting automated cycle...")

    # 1. Fetch
    articles = fetch_feeds(config_path)
    print(f"[{datetime.now()}] Fetched {len(articles)} articles.")
    
    # 2. Deduplicate
    unique_articles = deduplicate_articles(articles)
    
    # 3. Score & Filter
    candidates = []
    print(f"[{datetime.now()}] Scoring {len(unique_articles)} unique articles...")
    
    for article in unique_articles:
        # Optimization: Check if summary exists, else use title. Real app would fetch content here.
        # For this phase, if we don't have full content, we might skip or fetch.
        # Let's strictly fetch content for high-potential headlines if we were advanced.
        # But for now, we'll try to use the ingest module to fetch the full text if possible,
        # or just score the summary if that's all we have to save tokens (but requirements say "Ingest").
        
        # Let's fetch full text for scoring to be accurate as per Phase 1 logic
        from nqis.ingest import fetch_article
        full_text = fetch_article(article.url)
        
        if full_text.startswith("Error"):
             print(f"Skipping {article.title}: {full_text[:50]}")
             continue

        score_result = evaluate_fertility(full_text)
        
        if score_result.get("total_score", 0) >= 80:
            candidates.append((article, full_text, score_result))
            print(f"  [PASS] {article.title} (Score: {score_result['total_score']})")
        else:
             print(f"  [FAIL] {article.title} (Score: {score_result.get('total_score', 0)})")

    # 4. Generate Drafts
    print(f"[{datetime.now()}] Generating drafts for {len(candidates)} candidates...")
    
    generated_count = 0
    for article, text, score in candidates:
        metadata = {"title": article.title, "media": article.source_name}
        draft = generate_draft(text, metadata)
        
        # 5. Safety
        safety = check_safety(draft, text)
        if safety.get("is_safe"):
            filename = f"draft_{datetime.now().strftime('%Y%m%d')}_{generated_count}.md"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(draft)
            print(f"  Saved: {filename}")
            generated_count += 1
        else:
            print(f"  [UNSAFE] {article.title} - {safety.get('issues')}")

    print(f"[{datetime.now()}] Cycle complete. Generated {generated_count} drafts.")

    if once:
        return

def start_scheduler():
    """
    Starts the scheduler to run daily.
    """
    print("Scheduler started. Running daily at 07:00 AM.")
    # Schedule for 07:00 AM
    schedule.every().day.at("07:00").do(run_daily_loop)
    
    # Also run once immediately for user feedback? No, let's wait for schedule or use --once.
    
    while True:
        schedule.run_pending()
        time.sleep(60)
