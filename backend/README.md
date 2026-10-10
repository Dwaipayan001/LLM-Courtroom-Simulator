# Courtroom backend

FastAPI backend for the DeepAgents version of the LLM Courtroom Simulator.

Each legal role is an independent DeepAgent with its own prompt, tools, skills, and structured
response contract. A top-level LangGraph controls courtroom procedure, while SQLite stores case
state and server-sent events expose live progress to the React frontend.

## Run locally

Use Python 3.11, 3.12, or 3.13:

```bash
pip install -e ".[dev]"
copy .env.example .env
uvicorn courtroom.main:app --reload
```

Open `http://localhost:8000/docs` for the interactive API documentation.

## Important directories

```text
courtroom/    Application package
documents/    Legal source documents used by retrieval
tests/        Backend tests
docs/         Architecture and API notes
data/         Runtime SQLite data; ignored by Git
```

See [docs/architecture.md](docs/architecture.md) for the internal package layout and
[docs/backend-api.md](docs/backend-api.md) for the endpoint lifecycle.

