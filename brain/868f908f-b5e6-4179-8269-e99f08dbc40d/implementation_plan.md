# Implementation Plan - NQIS Web Interface

## Goal
Transform the CLI-based NQIS into a modern, easy-to-access Web Application.
Enable the user to:
1.  Visually browse "Problem-Fertility" candidates.
2.  Generate drafts with a single click.
3.  Review, Copy, or Reject drafts in a beautiful reader interface.

## User Review Required
- **Tech Stack**: FastAPI (Python) + Vite React (TS) + TailwindCSS.
- **Port**: Backend on 8000, Frontend on 5173 (standard).

## Proposed Changes

### Backend (`src/nqis/transport`)
#### [NEW] [src/nqis/api.py](file:///c:/Users/daiki/.gemini/antigravity/src/nqis/api.py)
- **POST /collect**: Trigger news collection.
- **GET /candidates**: Return top candidates from DB.
- **POST /generate/{article_url}**: Generate draft for specific article.
- **GET /drafts**: List generated drafts.
- **GET /drafts/{id}**: Get draft content.
- **POST /feedback**: Record user feedback.

### Frontend (`web/`)
#### [NEW] [web/](file:///c:/Users/daiki/.gemini/antigravity/web/)
Initialize a new Vite project.
- **Design System**:
    - **Font**: Inter / Noto Sans JP.
    - **Colors**: Deep Slate (Background), Off-White (Text), Accent Gold/Amber (for "Questions").
    - **Components**:
        - `CandidateCard`: Shows score, title, and "Generate" button.
        - `DraftViewer`: Markdown renderer for the "Daily Draft Pack".
        - `ActionDock`: Floating action bar for Accept/Reject.

## Verification Plan
### Automated Tests
- Test API endpoints using `TestClient` (FastAPI).

### Manual Verification
1.  Run Backend: `python -m nqis.api`
2.  Run Frontend: `npm run dev` in `web/`
3.  Open Browser: Confirm UI loads, data appears, and generation works.
