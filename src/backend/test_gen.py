from src.backend.generator import generate_nuance_data
from src.backend.utils import load_env

load_env()
print("Testing Generation...")
try:
    res = generate_nuance_data("get")
    print(f"Result: {res}")
except Exception as e:
    print(f"CRITICAL ERROR: {e}")
