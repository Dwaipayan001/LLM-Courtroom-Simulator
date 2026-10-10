# Backend API

Use Python 3.11, 3.12, or 3.13. Install the backend and development dependencies, then copy
`.env.example` to `.env` and add the provider credentials:

```bash
pip install -e ".[dev]"
```

Run the backend from the `backend` directory:

```bash
uvicorn courtroom.main:app --reload
```

Interactive OpenAPI documentation is available at `http://localhost:8000/docs`.

## Proceeding lifecycle

1. `POST /api/v1/cases` creates a pending case.
2. Connect to `GET /api/v1/cases/{case_id}/events` for live SSE events.
3. `POST /api/v1/cases/{case_id}/proceedings` starts the background proceeding.
4. `GET /api/v1/cases/{case_id}` returns the durable case snapshot.
5. The transcript and verdict also have dedicated read endpoints.
6. `POST /api/v1/cases/{case_id}/cancel` cancels an active proceeding.

The event stream emits typed JSON payloads for round starts, completed role outputs, the verdict,
and terminal case status. SQLite stores the canonical case record. The in-process event broker is
appropriate for the current single-worker development deployment; a multi-worker deployment should
replace it with Redis or another shared event bus without changing the HTTP contract.

## Current scope

The configured PDF is the admitted legal source for every case. Document upload and TTS are not in
this phase. The vector index is built lazily on the first legal-search tool call, so the API can
start and serve health/OpenAPI endpoints before model credentials are used.
