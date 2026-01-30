import os
from pathlib import Path
from dotenv import load_dotenv

def load_env():
    # Find the .env file in the project root (2 levels up from src/backend)
    # Adjust path logic as needed depending on where this is called
    # Assuming this file is in src/backend/utils.py
    # src/backend/utils.py -> src/backend -> src -> root
    
    current_dir = Path(__file__).resolve().parent
    project_root = current_dir.parent.parent
    env_path = project_root / '.env'
    
    if env_path.exists():
        load_dotenv(env_path)
        print(f"Loaded .env from {env_path}")
    else:
        print(f"Warning: .env not found at {env_path}")

    # Validate keys
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY is missing.")
    if not os.getenv("PINECONE_API_KEY"):
        print("Error: PINECONE_API_KEY is missing.")
