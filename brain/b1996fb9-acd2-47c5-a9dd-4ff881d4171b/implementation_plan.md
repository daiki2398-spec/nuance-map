# Implementation Plan - NQIS Phase 3 (Personalization)

## Goal Description
Personalize the "Daily Draft" by learning from the writer's past articles (or "seeds of thought").
The system will use **RAG (Retrieval-Augmented Generation)** to fetch relevant past ideas and inject them into the generation process, ensuring consistency with the user's philosophy.

## User Review Required
> [!IMPORTANT]
> **Dependencies**: Adding `faiss-cpu` (or `chromadb`) and `langchain-community` (already present) for vector storage.
> **Data**: Needs a directory (e.g., `data/philosophy`) containing the user's past text/markdown files to learn from.

## Proposed Changes

### Configuration
#### [MODIFY] [pyproject.toml](file:///c:/Users/daiki/.gemini/antigravity/pyproject.toml)
- Add `faiss-cpu`.

### Source Code (`src/nqis`)
#### [NEW] [knowledge_base.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/knowledge_base.py)
- `train_knowledge_base(directory: str)`:
    - Loads text files.
    - Chunks text.
    - Creates/Updates a local Vector Store (FAISS index saved to disk).
- `retrieve_context(query: str, k: int=3) -> str`:
    - Searches the Vector Store for relevant excerpts.

#### [MODIFY] [generator.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/generator.py)
- **Update** `generate_draft`:
    - Accept `context` (retrieved string).
    - **Modify Prompt**: "Refer to the user's past philosophy: {context}. Ensure the new draft aligns with or evolves these thoughts."

#### [MODIFY] [main.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/main.py)
- **New Command**: `train <DIR>`: To ingest user documents.
- **Update Command**: `draft`/`auto`: Automatically retrieve context if the knowledge base exists.

## Verification Plan

### Automated Tests
- Test RAG retrieval (add a unique string to knowledge base, ensure it's retrieved for a relevant query).

### Manual Verification
- Create a dummy "philosophy.txt" with a specific unique opinion (e.g., "Technology is the new theology").
- Run `nqis train data/`.
- Run `nqis draft` on a tech article.
- Verify the output references "Technology is the new theology".
