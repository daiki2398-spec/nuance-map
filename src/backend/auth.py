
import os
import requests
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from types import SimpleNamespace
from .utils import load_env

load_env()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing Supabase credentials")

security = HTTPBearer()

def verify_user(credentials: HTTPAuthorizationCredentials = Security(security)):
    """
    Verifies the JWT token with Supabase Auth API directly.
    Returns the user object (as a SimpleNamespace for dot access) if valid.
    """
    token = credentials.credentials
    url = f"{SUPABASE_URL}/auth/v1/user"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token}"
    }
    
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        
        if resp.status_code != 200:
            print(f"Auth check failed: {resp.status_code} {resp.text}")
            raise HTTPException(status_code=401, detail="Invalid authentication token")
            
        user_data = resp.json()
        # The endpoint returns the user object directly (id, email, etc.)
        # Convert to namespace for user.id access
        return SimpleNamespace(**user_data)
        
    except requests.RequestException as e:
        print(f"Auth network error: {e}")
        raise HTTPException(status_code=401, detail="Authentication failed")

def get_supabase_client(token: str = None):
    """
    Returns a simple wrapper to make requests to Supabase.
    Since we removed the supabase-py client, this returns a lightweight object 
    that mimics the interface we need (table().update().eq().execute()), 
    OR we rewrite the caller to use our new request style.
    
    Rewriting the caller is cleaner.
    But for minimal churn, let's create a dummy builder or just fix payment.py 
    to use direct requests too.
    
    Actually, let's just implement a simple helper class here.
    """
    return SupabaseWrapper(token)

class SupabaseWrapper:
    def __init__(self, token):
        self.token = token
        
    def table(self, table_name):
        return QueryBuilder(table_name, self.token)

class QueryBuilder:
    def __init__(self, table, token):
        self.table = table
        self.token = token
        self.params = {}
        self.payload = {}
        
    def update(self, data):
        self.payload = data
        return self
        
    def eq(self, column, value):
        self.params[column] = f"eq.{value}"
        return self
    
    def execute(self):
        url = f"{SUPABASE_URL}/rest/v1/{self.table}"
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {self.token}" if self.token else f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }
        # PATCH for update
        requests.patch(url, headers=headers, params=self.params, json=self.payload)
