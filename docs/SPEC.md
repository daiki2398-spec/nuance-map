# NQIS: News-to-Question Intelligence System (Ver 1.0)
## "Philosophical Daily Draft" Generator

### 1. Product Philosophy
**Mission**: Transform "Information Consumption" into "Thought Production".
**Value**:
- Writer: Prevents writer's block, saves research time, provides high-quality philosophical questions.
- Reader: Multi-perspective views, breaking binary thinking, practical philosophical application.
**Stance**: Meta-perspective, structural analysis, presenting aporia (dilemmas). Not news reporting or gossip.

### 2. Domain & Source Architecture
**Target Domains**: Politics, Economy, Labor, Education, Technology, Justice, Bioethics, Media/Culture.
**Blocklist**: Private scandals, unverified rumors, hate speech, simple product news.

### 3. Core Logic (Pipeline)
1.  **Ingest & Cluster**: RSS/API -> Vector Clustering (Deduplication).
2.  **Problem-Fertility Score**: LLM Scoring (Conflict, Structure, Uncertainty, Relevance, Reliability). Threshold: 80/100.
3.  **Draft Generation**: Distill facts -> Identify Aporia -> Draft in Markdown.
4.  **Safety Gate**: Hallucination, Bias, Tone checks.

### 4. Output Format
Markdown ready for 'note'.
Sections:
- A. Facts
- B. Core Question (and sub-questions)
- C. Hidden Assumptions
- D. Structure of Conflict
- E. Deep Dive
- F. Actionable Insight

### 5. Feedback Loop
User Actions: Accept (trains positive), Edit (trains diff), Reject (trains negative via tags: Too Niche/Shallow/Error/Boring).

### 6. Roadmap (Implementation)
- **Phase 1: Minimum Loop (2 Weeks)**
    - Manual URL Input -> Draft Output.
    - Goal: Tune Prompts & Scoring.
- **Phase 2: Automation (1 Month)**
    - RSS/API Auto-ingest, Scheduling, Filtering.
- **Phase 3: Personalization (3 Months+)**
    - RAG with past articles.

### 7. Tech Stack Recommendations
- LLM: GPT-4o / Claude 3.5 Sonnet
- Orchestration: LangChain / Haystack
- Search: Tavily / Bing
- DB: Pinecone / Weaviate
