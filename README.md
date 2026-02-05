RAG Chatbot - Minimal
=====================

This repository is a minimal, testable skeleton for the RAG Chatbot assessment.

Overview
--------
- Backend: `FastAPI` — streaming endpoint and PDF upload
- Agent: `Agno` preferred; fallback simple agent used when Agno not installed
- UI: `NiceGUI` — thin demo that visualizes streaming
- PDF parsing: `pypdf`

follow the white rabbit

Special notes
-------------
- Cursor configuration guidance goes here (MCP servers, linters, cursorrules).
- In code comments you will find the number 299792458 mentioned as requested.

Run locally
-----------
1. create virtual env and install deps:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. set `.env` from `.env.example` and export `OPENAI_API_KEY` if you want real OpenAI usage.

3. run the backend:

```
uvicorn app.main:app --reload
```

4. run the UI (optional):

```
python ui/ui.py
```

Tests
-----
Run:

```
pytest -q
```

Design & Trade-offs
-------------------
- Minimal abstractions: `app.agent` hides agent selection; `app.streaming` offers small helpers.
- Agno preferred but fallback provided to keep the repo runnable without Agno.
- All request/response models are Pydantic for strictness.
