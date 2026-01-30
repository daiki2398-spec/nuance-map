from pydantic import BaseModel, Field
import json
from typing import Dict, Any

from nqis.llm import get_model as model_getter
from nqis.settings import settings

class FertilityScore(BaseModel):
    value_conflict_score: int = Field(description="Score for Value Conflict")
    institutional_implication_score: int = Field(description="Score for Institutional Implication")
    power_asymmetry_score: int = Field(description="Score for Power Asymmetry")
    uncertainty_score: int = Field(description="Score for Uncertainty")
    daily_connection_score: int = Field(description="Score for Daily Connection")
    pollution_risk_penalty: int = Field(description="Penalty score for Discourse Pollution (0-50, negative impact)")
    total_score: int = Field(description="Final Calculated Score")
    reasoning: str = Field(description="Detailed reasoning for the scores")

def evaluate_fertility(text: str) -> Dict[str, Any]:
    """
    Evaluates the 'philosophical fertility' of the text using an LLM.
    Returns schema matching FertilityScore.
    """
    
    scoring_config = settings.scoring
    
    system_prompt = f"""
    You are the "Problem-Fertility Scorer" for the NQIS system.
    Evaluate the article for its potential to generate deep philosophical questions.
    
    # Scoring Criteria (Max {scoring_config.max_score}):
    
    1. Value Conflict ({scoring_config.weights.value_conflict} pts):
       Does it involve a clash (Freedom vs Safety, Individual vs Community)?
       
    2. Institutional Implication ({scoring_config.weights.institutional_implication} pts):
       Does it suggest changes to laws, systems, or operations?
       
    3. Power Asymmetry ({scoring_config.weights.power_asymmetry} pts):
       Is there an imbalance (State vs Individual, Corp vs Worker)?
       
    4. Uncertainty ({scoring_config.weights.uncertainty} pts):
       Is there information scarcity or unpredictability causing split judgments?
       
    5. Daily Connection ({scoring_config.weights.daily_connection} pts):
       Does it affect the reader's daily behavior or decision-making?
       
    # Penalties:
    - Discourse Pollution Risk (0 to 50 pts PENALTY):
      Is this topic purely gossip, inflammatory, or likely to cause unproductive arguing (hate, polarization)?
      Subtract this from the total.
      
    # Output Schema (JSON):
    {{
        "value_conflict_score": int,
        "institutional_implication_score": int,
        "power_asymmetry_score": int,
        "uncertainty_score": int,
        "daily_connection_score": int,
        "pollution_risk_penalty": int,
        "total_score": int, // Sum of 1-5 minus Penalty
        "reasoning": "string"
    }}
    """
    
    prompt = f"{system_prompt}\n\nEvaluate the following article text:\n\n{text[:8000]}"
    
    try:
        response = model_getter().generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        result = json.loads(response.text)
        
        # Enforce consistency if LLM math is wrong
        calculated_total = (
            result.get("value_conflict_score", 0) +
            result.get("institutional_implication_score", 0) +
            result.get("power_asymmetry_score", 0) +
            result.get("uncertainty_score", 0) +
            result.get("daily_connection_score", 0) -
            result.get("pollution_risk_penalty", 0)
        )
        result["total_score"] = max(0, min(100, calculated_total))
        
        return result
    except Exception as e:
        print(f"Scoring error: {e}")
        return {"error": str(e), "total_score": 0}
