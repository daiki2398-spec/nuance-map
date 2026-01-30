import yaml
from pathlib import Path
from pydantic import BaseModel
from typing import List, Dict, Optional

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = BASE_DIR / "config" / "settings.yaml"

class SourceConfig(BaseModel):
    name: str
    url: str
    category: str
    enabled: bool = True

class CategoryConfig(BaseModel):
    name: str
    description: str

class ScoringWeights(BaseModel):
    value_conflict: int
    institutional_implication: int
    power_asymmetry: int
    uncertainty: int
    daily_connection: int

class ScoringConfig(BaseModel):
    max_score: int
    weights: ScoringWeights
    penalties: Dict[str, int]

class SafetyConfig(BaseModel):
    prohibited_topics: List[str]

class Settings(BaseModel):
    project_name: str
    sources: List[SourceConfig]
    categories: List[CategoryConfig]
    scoring: ScoringConfig
    safety: SafetyConfig

def load_settings(path: Path = CONFIG_PATH) -> Settings:
    if not path.exists():
        raise FileNotFoundError(f"Config file not found at {path}")
    
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    
    return Settings(**data)

# Global settings instance
try:
    settings = load_settings()
except Exception as e:
    print(f"Warning: Failed to load settings: {e}")
    settings = None
