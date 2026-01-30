import json
import math
import sys
import os

# Add parent directory to path to import models if needed, though we use json here directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data', 'synonyms.json')

def load_data():
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def calculate_distance(target_vector, item_vector):
    # Euclidean distance
    dist = 0
    dist += (target_vector['formality'] - item_vector['formality']) ** 2
    dist += (target_vector['softness'] - item_vector['softness']) ** 2
    dist += (target_vector['temperature'] - item_vector['temperature']) ** 2
    return math.sqrt(dist)

def find_closest_words(target_vector, data, n=3):
    scored_items = []
    for item in data:
        dist = calculate_distance(target_vector, item['nuance_vector'])
        scored_items.append((dist, item))
    
    # Sort by distance (ascending)
    scored_items.sort(key=lambda x: x[0])
    return scored_items[:n]

if __name__ == "__main__":
    data = load_data()
    
    # Test Cases
    test_vectors = [
        {"formality": 2, "softness": 5, "temperature": 5}, # Should match "Get"
        {"formality": 9, "softness": 2, "temperature": 2}, # Should match "Procure"
        {"formality": 3, "softness": 1, "temperature": 8}, # Should match "Snatch"
    ]

    print(f"Loaded {len(data)} items.")
    print("-" * 30)

    for tv in test_vectors:
        print(f"Target Vector: {tv}")
        results = find_closest_words(tv, data)
        for i, (dist, item) in enumerate(results):
            print(f"  {i+1}. {item['word']} (Dist: {dist:.2f}) - {item['core_image']}")
        print("-" * 30)
