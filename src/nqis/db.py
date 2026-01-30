import sqlite3
import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from nqis.settings import settings

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "nqis.db"

class Database:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = self._get_conn()
        cursor = conn.cursor()
        
        # Articles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                url TEXT PRIMARY KEY,
                title TEXT,
                body TEXT,
                published_date TEXT,
                source_name TEXT,
                category TEXT,
                raw_summary TEXT,
                created_at TEXT
            )
        ''')
        
        # Candidates table (Top 3 daily)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                article_url TEXT,
                score_data TEXT, -- JSON
                rank INTEGER,
                FOREIGN KEY(article_url) REFERENCES articles(url)
            )
        ''')
        
        # Drafts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS drafts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                article_url TEXT,
                content TEXT,
                metadata TEXT, -- JSON
                status TEXT DEFAULT 'pending', -- pending, approved, rejected
                feedback_tags TEXT, -- JSON array
                FOREIGN KEY(article_url) REFERENCES articles(url)
            )
        ''')
        
        conn.commit()
        conn.close()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    def save_article(self, article: Dict) -> bool:
        """
        Saves an article. Returns True if new, False if updated/exists.
        """
        conn = self._get_conn()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO articles 
                (url, title, body, published_date, source_name, category, raw_summary, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                article['url'],
                article['title'],
                article['body'],
                article['published_date'],
                article['source_name'],
                article['category'],
                article.get('summary', ''),
                datetime.now().isoformat()
            ))
            rows = cursor.rowcount
            conn.commit()
            return rows > 0
        finally:
            conn.close()

    def article_exists(self, url: str) -> bool:
        conn = self._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM articles WHERE url = ?", (url,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def get_all_articles(self, limit: int = 100) -> List[Dict]:
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM articles ORDER BY created_at DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

# Global DB instance
db = Database()
