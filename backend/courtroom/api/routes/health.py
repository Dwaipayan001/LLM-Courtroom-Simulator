from fastapi import APIRouter

from courtroom.core.config import get_settings

router = APIRouter(tags=["system"])


@router.get("/health", summary="Service liveness")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/models", summary="Active courtroom models")
async def active_models() -> dict[str, str]:
    settings = get_settings()
    return {
        "prosecutor": settings.prosecutor_model,
        "defence": settings.defence_model,
        "cross_examiner": settings.cross_model,
        "judge": settings.judge_model,
    }
