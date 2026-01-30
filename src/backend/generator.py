import google.generativeai as genai
import os
import json
import json_repair
from typing import List, Dict
from .utils import load_env

load_env()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Use stable flash
MODEL_NAME = "gemini-flash-latest" 

generation_config = {
  "temperature": 0.7,
  "top_p": 0.95,
  "top_k": 64,
  "max_output_tokens": 8192,
  "response_mime_type": "application/json",
}

def generate_nuance_data(word: str) -> List[Dict]:
    """
    Generates a list of synonym items (including the word itself) for the given word.
    Returns a list of dicts matching the Nuance Map Schema.
    """
    
    prompt = f"""
    You are an expert linguist and translator for Japanese English learners.
    Target Word: "{word}"
    
    Task:
    1. Identify the synonym group this word belongs to (e.g., if word is "get", group is "obtain"; if "see", group is "see").
    2. Select the top 3-5 most important synonyms in this group (including the target word).
    3. Generate a structured JSON list where each item represents a word, tailored for a Nuance Map application.
    
    Requirements:
    - Explanations must be in **Japanese**.
    - "core_image" should be short (10-15 chars).
    - "explanation" should focus on the *difference* and *nuance*.
    - "nuance_vector" has 3 axes (1-10): formality, softness, temperature.
    - "colors": Assign a unique hex color to each word based on its image (e.g., cold=blue, hot=red, hard=grey).
    
    Schema per item:
    {{
        "id": "word_verb",
        "word": "Word",
        "kana": "Katakana",
        "pos": "verb",
        "core_image": "Japanese Core Image",
        "etymology": "Brief Etymology",
        "explanation": "Detailed Japanese Nuance Explanation",
        "tags": ["tag1", "tag2"],
        "collocations": ["col1", "col2"],
        "nuance_vector": {{ "formality": 1-10, "softness": 1-10, "temperature": 1-10 }},
        "example_sentence": "English example.",
        "hex_color": "#RRGGBB",
        "synonym_group_id": "group_name"
    }}
    
    Output NOTING BUT JSON.
    """
    
    try:
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            generation_config=generation_config
        )
        
        response = model.generate_content(prompt)
        # Use json_repair to strict parse
        data = json_repair.loads(response.text)
        
        # Ensure it's a list
        if isinstance(data, dict):
             # Sometimes it wraps in {"items": [...]} or just returns key-value?
             if "items" in data:
                 return data["items"]
             # Or if it returned a single object?
             return [data]
        return data

    except Exception as e:
        print(f"Generation failed: {e}")
        return []
