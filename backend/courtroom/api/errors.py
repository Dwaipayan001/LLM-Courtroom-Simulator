from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from courtroom.repositories.cases import CaseNotFoundError
from courtroom.services.proceedings import CaseConflictError


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CaseNotFoundError)
    async def case_not_found(_: Request, exc: CaseNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": f"Case {exc} was not found"})

    @app.exception_handler(CaseConflictError)
    async def case_conflict(_: Request, exc: CaseConflictError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})
