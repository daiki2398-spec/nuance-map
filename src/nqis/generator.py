from datetime import datetime
from nqis.llm import get_model

def generate_draft(text: str, metadata: dict = None, context: str = "") -> str:
    """
    Generates the 'Daily Draft Pack' in strict Markdown format.
    """
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    source_title = metadata.get("title", "Unknown Source") if metadata else "Unknown Source"
    
    system_prompt = f"""
    You are the "Daily Draft Generator" for a philosophical news service.
    Your task is to analyze the news and generate a "Daily Draft Pack" (Markdown).
    
    # CRITICAL RULES (Strict Enforcement):
    - NO FABRICATION: Do not invent facts. If unsure, state "Needs verification".
    - NO FAKE QUOTES: Do not attribute words to philosophers unless they are in the text.
    - NO GOSSIP/ATTACKS: Focus on structural/philosophical issues, not people.
    - LANGUAGE: Japanese (Translate thoughts to Japanese).
    
    # OUTPUT TEMPLATE (Must follow exactly):
    
    # [Date] {source_title} - Philosophical Inquiry
    
    ## (A) 今日の素材 (Today's Material)
    * **Summary:** (200-350 characters) Objective summary of the event. Zero fabrication.
    * **Source Note:** Media Name + Publisher (Internal URL).
    
    ## (B) 問い (The Question)
    * **Main Question:** (1 item) A sharp, short philosophical question (Why/What/How).
    * **Sub Questions:** (3 items) Breakdown questions highlighting the conflict.
    
    ## (C) 暗黙の前提 (Hidden Assumptions)
    * **Assumptions:** (2-4 items) Beliefs or norms taken for granted in the event.
    
    ## (D) 論点の骨格 (Structure of Argument)
    * **Axes of Conflict:** Organize opposing values on 2 axes (e.g., Liberty vs. Security).
    * **Stakeholders Table:**
      | Stakeholder | Gain | Loss |
      | :--- | :--- | :--- |
      | Entity 1 | ... | ... |
    
    ## (E) 調べるべきこと (Required Investigation)
    * **Missing Facts:** (3 points) Additional facts needed to discuss this question properly.
    * **Traps:** (2 points) Where readers might easily misunderstand or be misled.
    
    ## (F) 明日の自分に効く一文 (Insight for Tomorrow)
    * **Insight:** (80-120 characters) A pragmatic tip for the next day. No "Philosopher's Authority".
    
    ---
    End of Draft
    """
    
    prompt = f"""
    {system_prompt}
    
    # METADATA:
    Title: {metadata.get('title', 'Unknown')}
    Source: {metadata.get('source', 'Unknown')}
    URL: {metadata.get('url', 'Unknown')}
    
    # INPUT TEXT:
    {text[:10000]}
    
    # OUTPUT (Markdown):
    """
    
    try:
        response = get_model().generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating draft (LLM): {str(e)}"
