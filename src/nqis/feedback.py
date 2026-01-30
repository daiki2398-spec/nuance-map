from typing import List
import json
from nqis.db import db
from datetime import datetime

class FeedbackManager:
    def __init__(self):
        pass

    def record_feedback(self, draft_id: int, status: str, tags: List[str]):
        """
        Record user feedback (approve/reject) and reason tags.
        Status: 'approved', 'rejected'
        Tags: ['boring', 'too_abstract', 'fake_news', etc.]
        """
        conn = db._get_conn()
        cursor = conn.cursor()
        
        try:
            tags_json = json.dumps(tags)
            cursor.execute('''
                UPDATE drafts 
                SET status = ?, feedback_tags = ?
                WHERE id = ?
            ''', (status, tags_json, draft_id))
            conn.commit()
            print(f"Feedback recorded for Draft {draft_id}: {status}")
            
            # Future: Adjust weights based on tags
            # e.g. if 'boring' -> increase 'conflict' weight?
            
        except Exception as e:
            print(f"Error recording feedback: {e}")
        finally:
            conn.close()

    def get_pending_drafts(self):
        conn = db._get_conn()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drafts WHERE status = 'pending'")
        rows = cursor.fetchall()
        conn.close()
        return rows

feedback_manager = FeedbackManager()
