import feedparser
import time
from typing import List
from datetime import datetime
from dateutil import parser as date_parser

from nqis.settings import settings
from nqis.db import db
from nqis.ingest import fetch_article

def normalize_date(date_str: str) -> str:
    try:
        dt = date_parser.parse(date_str)
        return dt.isoformat()
    except:
        return datetime.now().isoformat()

def collect_news():
    """
    Main collector function:
    1. Iterate sources
    2. Parse Feed
    3. Check exist (URL)
    4. Fetch content
    5. Save to DB
    """
    if not settings:
        print("Settings not loaded.")
        return

    total_added = 0
    print(f"Starting collection from {len(settings.sources)} sources...")

    for source in settings.sources:
        if not source.enabled:
            continue
        
        print(f"Polling {source.name}...")
        try:
            feed = feedparser.parse(source.url)
            for entry in feed.entries:
                url = entry.link
                if db.article_exists(url):
                    continue
                
                # Fetch full body
                print(f"  > New: {entry.title[:30]}...")
                body_text = fetch_article(url)
                
                # Normalize
                article_data = {
                    "url": url,
                    "title": entry.title,
                    "body": body_text if not body_text.startswith("Error") else entry.get('summary', ''),
                    "published_date": normalize_date(entry.get('published', '')),
                    "source_name": source.name,
                    "category": source.category,
                    "summary": entry.get('summary', '')
                }
                
                db.save_article(article_data)
                total_added += 1
                time.sleep(1) # Be polite
                
        except Exception as e:
            print(f"Error collecting from {source.name}: {e}")

    print(f"Collection complete. Added {total_added} new articles.")

if __name__ == "__main__":
    collect_news()
