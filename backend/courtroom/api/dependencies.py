from fastapi import Request

from courtroom.services.proceedings import ProceedingService


def get_proceeding_service(request: Request) -> ProceedingService:
    return request.app.state.proceedings
