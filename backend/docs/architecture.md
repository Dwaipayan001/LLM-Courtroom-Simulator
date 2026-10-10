# Backend architecture

From the `backend` directory:

```text
courtroom/
├── agents/
│   ├── prosecutor/
│   │   ├── agent.py
│   │   ├── prompt.py
│   │   ├── tools.py
│   │   └── skills/build-prosecution/SKILL.md
│   ├── defence/
│   │   ├── agent.py
│   │   ├── prompt.py
│   │   ├── tools.py
│   │   └── skills/build-defence/SKILL.md
│   ├── cross_examiner/
│   │   ├── agent.py
│   │   ├── prompt.py
│   │   ├── tools.py
│   │   └── skills/test-arguments/SKILL.md
│   ├── judge/
│   │   ├── agent.py
│   │   ├── prompt.py
│   │   ├── tools.py
│   │   └── skills/decide-case/SKILL.md
│   ├── common.py
│   ├── models.py
│   ├── suite.py
│   └── toolkit.py
├── api/
│   ├── routes/
│   ├── dependencies.py
│   └── errors.py
├── core/config.py
├── domain/
│   ├── models.py
│   └── state.py
├── orchestration/graph.py
├── repositories/cases.py
├── services/
│   ├── events.py
│   ├── proceedings.py
│   └── retrieval.py
└── main.py
```

Each role is a separately compiled DeepAgent. It has a role-scoped, read-only filesystem backend,
its own progressively loaded skill, a dedicated prompt, role-named tools, and a typed response
schema. A case-local record view prevents proceedings from leaking state between concurrent cases.

The outer LangGraph owns procedure rather than legal reasoning. It schedules each role, advances
rounds, transfers only official record material, invokes the judge after the final round, and emits
typed lifecycle events.

FastAPI owns transport. `ProceedingService` bridges the API to the graph, persists snapshots in
SQLite, tracks running tasks, handles cancellation, and publishes events to SSE subscribers. The
repository and event broker are behind narrow interfaces so PostgreSQL and Redis can replace the
single-process development adapters later without changing agent code or HTTP contracts.
