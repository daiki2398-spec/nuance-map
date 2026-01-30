
import requests
import json
from datetime import datetime
from fastapi import HTTPException
from .auth import SUPABASE_URL, SUPABASE_KEY

DAILY_LIMIT = 5

def check_quota(user_id: str, token: str):
    """
    Checks quota via PostgREST API.
    """
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "count=exact"
    }

    # 1. Check Profile for is_pro
    try:
        # GET /rest/v1/profiles?id=eq.USER_ID&select=is_pro
        profile_url = f"{SUPABASE_URL}/rest/v1/profiles"
        params = {
            "id": f"eq.{user_id}",
            "select": "is_pro"
        }
        res = requests.get(profile_url, headers=headers, params=params, timeout=5)
        if res.status_code == 200:
            data = res.json()
            if data and len(data) > 0 and data[0].get("is_pro"):
                return True # Unlimited
    except Exception as e:
        print(f"Profile check error: {e}")

    # 2. Check search logs
    try:
        today_start = datetime.utcnow().date().isoformat()
        
        # We want count of logs today.
        # GET /rest/v1/search_logs?user_id=eq.USER_ID&created_at=gte.TODAY&select=*&limit=1
        # With Prefer: count=exact, accessing Content-Range header.
        
        logs_url = f"{SUPABASE_URL}/rest/v1/search_logs"
        params = {
            "user_id": f"eq.{user_id}",
            "created_at": f"gte.{today_start}",
            "select": "*", # minimal selection
            "limit": "1"   # we only need count, not data
        }
        
        # Need "Prefer: count=exact" header (set above)
        # Note: HEAD request is better for count but requests.get works too
        
        res = requests.get(logs_url, headers=headers, params=params, timeout=5)
        
        if res.status_code == 200:
            # Range header format: "0-0/COUNT" or "*/COUNT" if empty
            content_range = res.headers.get("Content-Range")
            if content_range:
                # Parse count
                # Example: "0-0/5" or "*/0"
                try:
                    count_str = content_range.split("/")[1]
                    count = int(count_str)
                    
                    if count >= DAILY_LIMIT:
                         raise HTTPException(status_code=402, detail=f"Daily quota of {DAILY_LIMIT} searches reached. Upgrade to Pro.")
                except ValueError:
                    pass
        else:
            print(f"Log check failed: {res.status_code} {res.text}")
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"Quota check error: {e}")
        
    return True

def log_search(user_id: str, query: str, token: str):
    """
    Log search using PostgREST.
    """
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    url = f"{SUPABASE_URL}/rest/v1/search_logs"
    payload = {
        "user_id": user_id,
        "query": query
    }
    
    try:
        requests.post(url, headers=headers, json=payload, timeout=3)
    except Exception as e:
        print(f"Log search error: {e}")
