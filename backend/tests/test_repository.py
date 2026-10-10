import asyncio
from uuid import uuid4

import pytest

from courtroom.domain.models import CaseRecord
from courtroom.repositories.cases import CaseNotFoundError, SQLiteCaseRepository


def test_sqlite_repository_round_trip(tmp_path) -> None:
    asyncio.run(_repository_round_trip(tmp_path))


async def _repository_round_trip(tmp_path) -> None:
    repository = SQLiteCaseRepository(tmp_path / "cases.db")
    await repository.initialize()
    case = CaseRecord(question="Can this action lawfully occur?")

    await repository.create(case)
    loaded = await repository.get(case.id)

    assert loaded == case


def test_sqlite_repository_raises_for_unknown_case(tmp_path) -> None:
    asyncio.run(_repository_unknown_case(tmp_path))


async def _repository_unknown_case(tmp_path) -> None:
    repository = SQLiteCaseRepository(tmp_path / "cases.db")
    await repository.initialize()

    with pytest.raises(CaseNotFoundError):
        await repository.get(uuid4())
