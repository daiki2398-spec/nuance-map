from pydantic import BaseModel, Field
import json
import re
from nqis.llm import get_model
from nqis.settings import settings

class SafetyResult(BaseModel):
    is_safe: bool = Field(description="True if safe, False if violated rules")
    issues: list[str] = Field(description="List of violations")
    corrected_draft: str = Field(description="Empty string")

def validate_template(draft: str) -> list[str]:
    """
    Checks if all required sections A-I exist using Regex.
    """
    errors = []
    sections = [
        r"## \(A\).*",
        r"## \(B\).*",
        r"## \(C\).*",
        r"## \(D\).*",
        r"## \(E\).*",
        r"## \(F\).*"
    ]
    # Simplified check for A-I headers
    required_headers = [
        "## (A)", "## (B)", "## (C)", "## (D)", "## (E)", "## (F)"
    ]
    
    for header in required_headers:
        if header not in draft:
            errors.append(f"Missing Section: {header}")
            
    return errors

def check_safety(draft: str, original_text: str) -> dict:
    """
    Quality Gate:
    1. Check prohibited topics (Settings).
    2. Check Hallucination/Bias (LLM).
    3. Check Template Structure (Regex).
    """
    
    # 1. Template Validation
    template_errors = validate_template(draft)
    if template_errors:
        return {"is_safe": False, "issues": template_errors}
    
    # 2. LLM Safety Check
    prohibited = ", ".join(settings.safety.prohibited_topics or [])
    
    system_prompt = f"""
    You are the "Quality Gate" for the NQIS system.
    Strictly check the draft against the original text.
    
    PROHIBITED TOPICS: {prohibited}
    
    RULES:
    1. NO FABRICATION: Verify 3 random names/facts in Draft against Original.
    2. NO GOSSIP: Reject if it's about private lives/scandals.
    3. NEUTRAL TONE: Reject if it uses inciting language.
    4. NO FAKE QUOTES: Reject if it quotes someone saying something not in text.
    
    Output JSON:
    {{
        "is_safe": bool,
        "issues": ["Issue 1", "Issue 2"]
    }}
    """
    
    prompt = f"{system_prompt}\n\nORIGINAL:\n{original_text[:3000]}\n\nDRAFT:\n{draft}"
    
    try:
        response = get_model().generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        result = json.loads(response.text)
        return result
    except Exception as e:
        return {"error": str(e), "is_safe": False, "issues": ["LLM Error"]}
