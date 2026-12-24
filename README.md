# AI Business Email Agent

A modular **FastAPI** backend and **AI Agent** framework for business email management, automated email intelligence, local semantic search, and verified multi-step agent execution.

## Features

- **Email Management API** (`app/api/routes/email.py`, `app/services/email_service.py`)
  - Send simulated outbound emails, list all/unread emails, search by keyword, filter by recipient/date, mark read/unread, and delete emails.
- **Email Intelligence Engine** (`app/services/email_intelligence.py`, `app/intelligence/`)
  - Detects intent, category, priority/urgency, sentiment, response requirements, summaries, key points, action items, and extracted entities (amounts, dates, email addresses, URLs).
  - Supports rule-based analysis out of the box with optional LLM analysis via `aisuite`.
- **Semantic Email Search** (`app/services/semantic_search.py`, `app/api/routes/semantic_search.py`)
  - Generates 384-dimensional embeddings locally using `fastembed` (`BAAI/bge-small-en-v1.5`) and persists vectors in `data/vector_store/` for cosine-similarity search.
- **Modular Agent Core** (`app/agent/`)
  - `brain.py` (`AgentBrain`): Multi-step tool-calling reasoning loop.
  - `tool_registry.py` (`ToolRegistry`): Tool registration and JSON schema definitions.
  - `planner.py` (`AgentPlanner`): Dependency-aware task planning and status tracking.
  - `reliability.py` & `reliable_email.py`: Execute → verify → recover execution cycle.
  - `approval.py` (`ApprovalEngine`): Human-in-the-loop approval gate for sensitive actions.
  - `memory.py` (`BusinessMemory`): Persistent SQLite key-value business memory.
  - `state.py` (`AgentStateManager`): Persistent SQLite run-state tracking with pause/resume support.
  - `evaluator.py` (`AgentEvaluator`): Weighted execution scoring.

## Tech Stack

- **Backend**: Python 3.13, FastAPI, Uvicorn, Pydantic v2
- **Database**: SQLite + SQLAlchemy 2.0
- **AI & Search**: `aisuite`, `fastembed` (`BAAI/bge-small-en-v1.5`), NumPy

## Project Structure

```text
├── .env.example
├── requirements.txt
├── app/
│   ├── main.py
│   ├── core/config.py
│   ├── db/
│   │   ├── base.py
│   │   └── session.py
│   ├── models/entities.py
│   ├── schemas/
│   │   ├── email.py
│   │   ├── intelligence.py
│   │   └── semantic_search.py
│   ├── services/
│   │   ├── email_service.py
│   │   ├── email_intelligence.py
│   │   └── semantic_search.py
│   ├── api/routes/
│   │   ├── email.py
│   │   ├── intelligence.py
│   │   └── semantic_search.py
│   ├── intelligence/
│   │   ├── schemas.py
│   │   └── classifier.py
│   └── agent/
│       ├── brain.py
│       ├── tool_registry.py
│       ├── planner.py
│       ├── reliability.py
│       ├── reliable_email.py
│       ├── approval.py
│       ├── memory.py
│       ├── state.py
│       └── evaluator.py
└── tests/
```

## Quickstart

1. **Clone the repository**
   ```powershell
   git clone https://github.com/Blessedvictor/ai-business-email-agent.git
   cd ai-business-email-agent
   ```

2. **Create a virtual environment & install dependencies**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```powershell
   Copy-Item .env.example .env
   ```

4. **Run the API server**
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```
   Open **http://127.0.0.1:8000/docs** for interactive Swagger UI documentation.

## Running Module Tests

```powershell
$env:PYTHONPATH="."
.\.venv\Scripts\python.exe tests\test_reliability.py
.\.venv\Scripts\python.exe tests\test_reliable_email.py
.\.venv\Scripts\python.exe tests\test_memory.py
.\.venv\Scripts\python.exe tests\test_evaluator.py
.\.venv\Scripts\python.exe tests\test_tool_registry.py
.\.venv\Scripts\python.exe tests\test_brain.py
.\.venv\Scripts\python.exe tests\test_planner.py
.\.venv\Scripts\python.exe tests\test_approval.py
.\.venv\Scripts\python.exe tests\test_state.py
```
