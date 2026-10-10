from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from courtroom.agents.models import create_role_models
from courtroom.api.errors import install_error_handlers
from courtroom.api.routes import cases, events, health
from courtroom.core.config import get_settings
from courtroom.repositories.cases import SQLiteCaseRepository
from courtroom.services.events import CaseEventBroker
from courtroom.services.proceedings import ProceedingService
from courtroom.services.retrieval import LegalResearchService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    repository = SQLiteCaseRepository(settings.database_path)
    await repository.initialize()
    service = ProceedingService(
        repository=repository,
        events=CaseEventBroker(),
        models_factory=lambda: create_role_models(settings),
        research=LegalResearchService(settings.legal_document),
    )
    app.state.proceedings = service
    yield
    await service.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        description="DeepAgent-powered multi-role courtroom proceedings.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_error_handlers(app)
    app.include_router(health.router)
    app.include_router(cases.router, prefix=settings.api_prefix)
    app.include_router(events.router, prefix=settings.api_prefix)
    return app


app = create_app()
