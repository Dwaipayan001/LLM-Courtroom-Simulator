from __future__ import annotations

import asyncio
import sqlite3
from pathlib import Path
from typing import Protocol
from uuid import UUID

from courtroom.domain.models import CaseRecord, utc_now


class CaseNotFoundError(LookupError):
    pass


class CaseRepository(Protocol):
    async def initialize(self) -> None: ...

    async def create(self, case: CaseRecord) -> CaseRecord: ...

    async def get(self, case_id: UUID) -> CaseRecord: ...

    async def save(self, case: CaseRecord) -> CaseRecord: ...


class SQLiteCaseRepository:
    """Small durable repository suitable for a single API process."""

    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        self._lock = asyncio.Lock()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path)
        connection.row_factory = sqlite3.Row
        return connection

    async def initialize(self) -> None:
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        async with self._lock:
            await asyncio.to_thread(self._initialize_sync)

    def _initialize_sync(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS cases (
                    id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    async def create(self, case: CaseRecord) -> CaseRecord:
        async with self._lock:
            await asyncio.to_thread(self._create_sync, case)
        return case

    def _create_sync(self, case: CaseRecord) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO cases (id, payload, updated_at) VALUES (?, ?, ?)",
                (str(case.id), case.model_dump_json(), case.updated_at.isoformat()),
            )

    async def get(self, case_id: UUID) -> CaseRecord:
        async with self._lock:
            payload = await asyncio.to_thread(self._get_sync, case_id)
        if payload is None:
            raise CaseNotFoundError(str(case_id))
        return CaseRecord.model_validate_json(payload)

    def _get_sync(self, case_id: UUID) -> str | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload FROM cases WHERE id = ?", (str(case_id),)
            ).fetchone()
        return None if row is None else str(row["payload"])

    async def save(self, case: CaseRecord) -> CaseRecord:
        case.updated_at = utc_now()
        async with self._lock:
            changed = await asyncio.to_thread(self._save_sync, case)
        if not changed:
            raise CaseNotFoundError(str(case.id))
        return case

    def _save_sync(self, case: CaseRecord) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE cases SET payload = ?, updated_at = ? WHERE id = ?",
                (case.model_dump_json(), case.updated_at.isoformat(), str(case.id)),
            )
            return cursor.rowcount > 0
