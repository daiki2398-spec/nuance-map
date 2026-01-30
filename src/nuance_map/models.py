from typing import List, Optional
from pydantic import BaseModel, Field

class NuanceVector(BaseModel):
    formality: int = Field(..., ge=1, le=10, description="1: Slang/Casual, 10: Academic/Formal")
    softness: int = Field(..., ge=1, le=10, description="1: Hard/Aggressive, 10: Soft/Gentle")
    temperature: int = Field(..., ge=1, le=10, description="1: Cold/Analytical, 10: Hot/Emotional")

class SynonymItem(BaseModel):
    id: str
    word: str
    pos: str
    core_image: str
    etymology: str
    nuance_difference: str
    nuance_vector: NuanceVector
    contexts: List[str]
    collocations: List[str]
    negative_contexts: List[str]
    example_sentence: str
    hex_color: str
    synonym_group_id: str

class SynonymCollection(BaseModel):
    items: List[SynonymItem]
