# LLM Courtroom Simulator

The repository is split into three explicit applications:

```text
.
├── backend/    DeepAgents + LangGraph + FastAPI application
├── frontend/   React + TypeScript + Vite application
└── legacy/     Archived Streamlit/static LangGraph implementation
```

The active product is `backend/` plus `frontend/`. The `legacy/` directory is retained only as a
reference for the original prototype.

## Backend

```bash
cd backend
pip install -e ".[dev]"
copy .env.example .env
uvicorn courtroom.main:app --reload
```

The API runs at `http://localhost:8000`; OpenAPI documentation is available at
`http://localhost:8000/docs`.

See [backend/README.md](backend/README.md) and
[backend/docs/architecture.md](backend/docs/architecture.md) for details.

## Frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite development server runs at `http://localhost:5173` and proxies API traffic to the backend.

See [frontend/README.md](frontend/README.md) for frontend configuration.

## Legacy prototype

The previous Streamlit and static LangGraph implementation, its documents, icons, and generated
audio are isolated under `legacy/`. It is not imported by either active application.
