import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List

OUTPUT_BASE = Path(__file__).resolve().parent.parent.parent / "output"

def get_daily_dir() -> Path:
    today = datetime.now().strftime("%Y-%m-%d")
    path = OUTPUT_BASE / today
    path.mkdir(parents=True, exist_ok=True)
    return path

def export_draft(draft_content: str, article: Dict, score_result: Dict, filename: str = "draft.md"):
    directory = get_daily_dir()
    
    # 1. Save Draft Markdown
    draft_path = directory / filename
    with open(draft_path, "w", encoding="utf-8") as f:
        f.write(draft_content)
        
    # 2. Save Meta JSON
    meta_path = directory / "meta.json"
    meta_data = {
        "article_url": article.get("url"),
        "source": article.get("source_name"),
        "published_date": article.get("published_date"),
        "score_data": score_result,
        "generated_at": datetime.now().isoformat(),
        "draft_file": filename
    }
    
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta_data, f, ensure_ascii=False, indent=2)

    print(f"Exported to {directory}")

def export_candidates(candidates: List[Dict], filename: str = "candidates.json"):
    directory = get_daily_dir()
    path = directory / filename
    
    # Minimize data for json
    export_list = []
    for c in candidates:
        export_list.append({
            "title": c.get("title"),
            "url": c.get("url"),
            "score": c.get("total_score", 0), # If scored
            "source": c.get("source_name")
        })
        
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export_list, f, ensure_ascii=False, indent=2)
    print(f"Exported candidates to {path}")
