# Refactor Task: Switch to Google Gemini API

We will replace the OpenAI implementation with Google Gemini API (`google-generativeai`) to reduce costs and improve speed.

## User Review Required
> [!WARNING]
> This refactor involves removing strict dependencies on `openai` and `langchain-openai`. The application logic for scoring, generation, safety checks, and deduplication will be rewritten to use the `google-generativeai` SDK directly.
> I will assume `gemini-1.5-flash` is the desired model for all text generation tasks due to the user recommendation.
> For embeddings (deduplication), I will use `models/text-embedding-004` (or latest available in the SDK).

## Proposed Changes

### Dependencies and Config
#### [MODIFY] [requirements.txt](file:///c:/Users/daiki/.gemini/antigravity/requirements.txt)
- Remove `openai`, `langchain-openai`, `langchain`, `langchain-community` (if not used elsewhere, but checking imports, mainly used for LLM interaction. `langchain` core might be kept if we want to keep using prompt templates, but the request suggests using raw `model.generate_content`, so we can probably drop it or just leave it unused).
- Add `google-generativeai`.

#### [MODIFY] [.env.example](file:///c:/Users/daiki/.gemini/antigravity/.env.example)
- Replace `OPENAI_API_KEY` with `GOOGLE_API_KEY`.

### Core
#### [NEW] [src/nqis/llm.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/llm.py)
- Create a central module to configure `google.generativeai` with the API key.
- Initialize and export `model` (Gemini 1.5 Flash).
- Export an embedding function if needed.

### Services (NQIS)
#### [MODIFY] [src/nqis/scoring.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/scoring.py)
- Import `model` from `nqis.llm`.
- Rewrite `evaluate_fertility` to use `model.generate_content`.
- Use JSONSchema or response schema feature of Gemini to ensure valid JSON output for `FertilityScore`.

#### [MODIFY] [src/nqis/generator.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/generator.py)
- Import `model` from `nqis.llm`.
- Rewrite `generate_draft` to use `model.generate_content`.
- Adjust prompt to be a simple f-string or string construction.

#### [MODIFY] [src/nqis/safety.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/safety.py)
- Import `model` from `nqis.llm`.
- Rewrite `check_safety` to use `model.generate_content` with structured output for `SafetyResult`.

#### [MODIFY] [src/nqis/deduplicator.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/deduplicator.py)
- Rewrite `deduplicate_articles` to use `google.generativeai.embed_content`.
- Replace `OpenAIEmbeddings`.

## Verification Plan

### Automated Tests
- I will run `pytest` if existing tests cover these files.
- If no tests exist, I will create a script `tests/verify_refactor.py` (or similar) to manually invoke each modified function with sample data and print the results.

### Manual Verification
1.  **Environment Setup**: User needs to set `GOOGLE_API_KEY` in `.env`.
2.  **Scoring Check**: Run a script to call `evaluate_fertility("Sample text...")` and assert it returns a dict with expected keys.
3.  **Generator Check**: Call `generate_draft("Sample text...")` and check if Markdown is returned.
4.  **Safety Check**: Call `check_safety("draft", "original")` and check output.
5.  **Deduplication Check**: Call `deduplicate_articles([list of mock articles])` and check if it runs without error.
