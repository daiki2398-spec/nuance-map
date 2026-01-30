# NQIS: News-to-Question Intelligence System (Ver 2.0)
## "Tomorrow's Judgment" Generator

### 1. Purpose & Philosophy
**Objective**: Transform daily news into a "Daily Draft Pack" for note. The goal is not to report news, but to extract "Questions (Aporia)" and provide "Hints for Tomorrow's Judgment".
**Core Value**: define a "Question" that digs into the core of the issue, enabling the reader to think, judge, and act better the next day.
**Role**: The system acts as a "Philosophical Research Assistant" that prepares the raw material (Draft Pack) for the human writer to finalize.

### 2. Domain Design
**Principle**: Focus on "High Public Interest" & "Conflict of Values". Avoid "Gossip" and "Entertainment".

#### 2.1 Target Domains (Recommended Set)
*   **Politics/Policy**: Legislation, government actions, international relations.
*   **Economy/Inequality/Tax/Social Security**: Wealth distribution, fiscal policy, safety nets.
*   **Labor**: Wages, work styles, AI displacement, unions.
*   **Education**: Evaluation systems, entrance exams, learning gaps, ethics.
*   **Technology**: AI, surveillance, platforms, information control.
*   **Justice/Security**: Regulation vs Liberty, privacy, crime.
*   **Medical/Bioethics**: Pandemics, end-of-life care, reproductive rights.
*   **Media/Speech**: Cancel culture, fake news, censorship, algorithms.

#### 2.2 Explicit Exclusions (Blocklist)
*   **Gossip/Private Scandals**: Unverified rumors, defamation risks, personal affairs.
*   **Pure Entertainment**: Celebrity news, sports (unless systemic), product reviews.
*   **Unverified Information**: Stories without a clear primary source or credible backing.

### 3. Output Product: "Daily Draft Pack"
**Format**: Fixed Markdown Template.
**Target Length**: 1,200 - 2,000 characters (system output).

#### Section A: Today's Material (News Summary)
*   **Target**: 1 item (max 2).
*   **Summary**: 200-350 characters. Zero fabrication.
*   **Source Note**: Media Name + Publisher (Internal URL).

#### Section B: The Question (Core)
*   **Main Question**: 1 sharp, short philosophical question.
*   **Sub Questions**: 3 breakdown questions highlighting the conflict.

#### Section C: Hidden Assumptions
*   **Content**: 2-4 assumptions that are generally taken for granted but underlie the issue.
    *   *Example*: "Surveillance is acceptable if it ensures safety."

#### Section D: Structure of Argument (Conflict & Trade-offs)
*   **Axes**: Organize opposing values on 2 axes (e.g., Liberty vs. Security, Fairness vs. Efficiency).
*   **Stakeholders**: A simple table of who gains and who loses.

#### Section E: Required Investigation
*   **Missing Facts**: 3 additional facts needed to discuss this question properly.
*   **Traps**: 2 points where readers might easily misunderstand or be misled.

#### Section F: One Line for Tomorrow (Practical Insight)
*   **Content**: A pragmatic tip for the next day.
    *   "What to doubt when seeing similar news tomorrow."
    *   "How to set the criteria for judgment."
*   **Constraint**: No reliance on "Philosopher's Authority". Must be actionable.

### 4. System Pipeline
#### 4.1 Ingest (Collection)
*   **Sources**: RSS/Official Announcements/Credible Media Headlines.
*   **Deduplication**: Clustering identical stories to avoid redundancy.

#### 4.2 Filter (Safety & Quality)
*   **Exclusion**: Block sources/keywords defined in 2.2.
*   **Flagging**: Drop items marked as "Unverified" or "Gossip".

#### 4.3 Scoring: Problem-Fertility Score (0-100)
**Selection Logic**: Only items with high scores are passed to generation.
**Criteria**:
1.  **Value Conflict**: Does it involve a clash (Freedom vs Safety, Individual vs Community)?
2.  **Institutional Implication**: Does it suggest changes to laws, systems, or operations?
3.  **Power Asymmetry**: Is there an imbalance (State vs Individual, Corp vs Worker)?
4.  **Uncertainty**: Is there information scarcity or unpredictability causing split judgments?
5.  **Daily Relevance**: Does it affect the reader's daily behavior or decision-making?

#### 4.4 Generation (Drafting)
*   **Process**:
    1.  Summarize Facts (Strict adherence to source).
    2.  Generate Questions (Main + Subs).
    3.  Structure Arguments (Axes + Stakeholders).
    4.  Suggest Deep Dives (Investigation points).
    5.  Conclude with Insight.
*   **Safety Check**:
    *   No fabrication.
    *   Clear separation of fact and inference.

#### 4.5 Final Gate (Quality Check)
*   **Checks**:
    *   Are assertions groundless?
    *   Are there inflammatory words or ad hominem attacks?
    *   Is it politically biased to "win" for one side? (Goal is "Question", not "Agitation").

### 5. Engagement Features (Niche Retention)
*   **Fixed Corner**: e.g., "The Truth Behind Today's 'Obviousness'".
*   **Reader Participation**: "What would you research to answer this?"
*   **Continuity**: Linking to past questions (e.g., "Last week: Surveillance" -> "This week: Consent").

### 6. MVP Scope (Phase 1)
*   **Ingest**: Multi-source collection.
*   **Process**: Deduplication + Scoring (Top 3).
*   **Output**: Present Top 3 -> User Selects 1 -> Generate Daily Draft Pack.
*   **Delivery**: Markdown file (or PDF/Doc).

### 7. Workflow
1.  **System**: Sends Draft Pack.
2.  **User**: Decides "Accept" or "Reject".
    *   *Reject*: Provide one-line reason (e.g., "Question too abstract").
3.  **System**: Learns from feedback (updates rules or weights).
4.  **User**: Posts to note (after optional manual edits).
