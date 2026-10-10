# The Bench frontend

React + TypeScript frontend for the LLM Courtroom Simulator.

## Run locally

Start the FastAPI backend in one terminal:

```bash
cd backend
pip install -e ".[dev]"
uvicorn courtroom.main:app --reload
```

Then, in another terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite serves the app at `http://localhost:5173` and proxies API requests to
`http://localhost:8000`. For a different backend origin, copy `.env.example`
to `.env` and update `VITE_API_URL`.
