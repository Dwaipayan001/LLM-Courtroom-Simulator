from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from courtroom.api.dependencies import get_proceeding_service
from courtroom.domain.models import CaseEvent, CaseStatus
from courtroom.services.proceedings import ProceedingService

router = APIRouter(prefix="/cases", tags=["events"])
Service = Annotated[ProceedingService, Depends(get_proceeding_service)]


def _encode_sse(event: CaseEvent) -> str:
    return f"id: {event.id}\nevent: {event.type}\ndata: {event.model_dump_json()}\n\n"


@router.get("/{case_id}/events", response_class=StreamingResponse)
async def stream_events(case_id: UUID, service: Service) -> StreamingResponse:
    case = await service.get_case(case_id)

    async def event_stream():
        if case.status in {CaseStatus.COMPLETED, CaseStatus.FAILED, CaseStatus.CANCELLED}:
            yield _encode_sse(
                CaseEvent(
                    case_id=case_id,
                    type="stream.closed",
                    data={"case": case.model_dump(mode="json")},
                )
            )
            return

        async for event in service.events.subscribe(case_id):
            yield _encode_sse(event)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
