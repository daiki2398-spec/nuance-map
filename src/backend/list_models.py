import google.generativeai as genai
import os
from .utils import load_env

load_env()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

print("Available Models:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
