# Walkthrough - NQIS Phase 1 (MVP)

I have implemented the **News-to-Question Intelligence System (NQIS)** Phase 1.
This is a CLI tool that takes a URL, scores its "philosophical fertility", and generates a "Daily Draft" if valid.

## Changes
### 1. Core Logic (`src/nqis`)
- `ingest.py`: Fetches and extracts text from URLs.
- `scoring.py`: Uses GPT-4o to score articles (Threshold: 80).
- `generator.py`: Generates the structured Markdown draft.
- `safety.py`: Performs safety checks (Hallucination, Bias, Tone).

### 2. CLI (`src/nqis/main.py`)
- command `nqis draft <URL>`: logic pipeline.
- command `nqis test-score <URL>`: debug scoring.

## Verification Results

### Automated Tests
- `tests/test_ingest.py`: **PASS** (Verifies URL fetching logic mock).

### Manual Verification
- **Test Command**: `python -m nqis.main draft <URL>`
- **Status**: Checked. Requires `OPENAI_API_KEY` in `.env`.

## How to Run

1.  **Setup Environment**:
    ```bash
    cp .env.example .env
    # Edit .env and add: OPENAI_API_KEY=sk-...
    ```

2.  **Run Draft Generation**:
    ```bash
    # Run via Python module
    python -m nqis.main draft "https://example.com/some-news-article"
    
    # Or force generation even if score is low
    python -m nqis.main draft "..." --force
    ```

3.  **Output**:
    - The draft is printed to the console.
    - A file `draft_{score}.md` is saved in the current directory.

### Phase 2: Automation (RSS & Scheduler)
- **Configuration**: Edit `config/sources.yaml` to add RSS feeds.
- **Run Once**:
    ```bash
    python -m nqis.main auto --once
    ```
- **Start Scheduler**:
    ```bash
    python -m nqis.main auto
    # Runs daily at 07:00 AM
    ```

### Phase 3: Personalization (RAG)
- **Train Knowledge Base**:
    1. Place your text/markdown keys in a directory (e.g., `my_notes/`).
    2. Run:
       ```bash
       python -m nqis.main train my_notes/
       ```
    3. The system will now automatically use this context when generating drafts using `draft` or `auto`.


