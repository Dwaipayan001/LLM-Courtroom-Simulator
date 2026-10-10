from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from courtroom.api.dependencies import get_proceeding_service
from courtroom.domain.models import CaseCreate, CaseRecord, Verdict
from courtroom.services.proceedings import CaseConflictError, ProceedingService

router = APIRouter(prefix="/cases", tags=["cases"])
Service = Annotated[ProceedingService, Depends(get_proceeding_service)]


@router.post("", response_model=CaseRecord, status_code=status.HTTP_201_CREATED)
async def create_case(request: CaseCreate, service: Service) -> CaseRecord:
    return await service.create_case(request)


@router.get("/{case_id}", response_model=CaseRecord)
async def get_case(case_id: UUID, service: Service) -> CaseRecord:
    return await service.get_case(case_id)


@router.post(
    "/{case_id}/proceedings",
    response_model=CaseRecord,
    status_code=status.HTTP_202_ACCEPTED,
)
async def start_proceedings(case_id: UUID, service: Service) -> CaseRecord:
    return await service.start(case_id)


@router.post("/{case_id}/cancel", response_model=CaseRecord)
async def cancel_proceedings(case_id: UUID, service: Service) -> CaseRecord:
    return await service.cancel(case_id)


@router.get("/{case_id}/transcript")
async def get_transcript(case_id: UUID, service: Service) -> dict[str, object]:
    case = await service.get_case(case_id)
    return {
        "case_id": case.id,
        "question": case.question,
        "status": case.status,
        "rounds": case.rounds,
    }


@router.get("/{case_id}/verdict", response_model=Verdict)
async def get_verdict(case_id: UUID, service: Service) -> Verdict:
    case = await service.get_case(case_id)
    if case.verdict is None:
        raise CaseConflictError(f"Case {case_id} does not have a verdict yet")
    return case.verdict
