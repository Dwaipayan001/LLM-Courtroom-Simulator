from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]


def _csv(value: str) -> tuple[str, ...]:
    return tuple(item.strip() for item in value.split(",") if item.strip())


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str
    api_prefix: str
    database_path: Path
    legal_document: Path
    cors_origins: tuple[str, ...]
    prosecutor_model: str
    defence_model: str
    cross_model: str
    judge_model: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv(ROOT_DIR / ".env")
    database_value = os.getenv("COURTROOM_DATABASE_PATH", "data/courtroom.db")
    document_value = os.getenv("COURTROOM_LEGAL_DOCUMENT", "documents/trump_court_doc.pdf")

    database_path = Path(database_value)
    legal_document = Path(document_value)
    if not database_path.is_absolute():
        database_path = ROOT_DIR / database_path
    if not legal_document.is_absolute():
        legal_document = ROOT_DIR / legal_document

    return Settings(
        app_name="LLM Courtroom Simulator API",
        api_prefix="/api/v1",
        database_path=database_path,
        legal_document=legal_document,
        cors_origins=_csv(
            os.getenv(
                "COURTROOM_CORS_ORIGINS",
                "http://localhost:5173,http://localhost:3000",
            )
        ),
        prosecutor_model=os.getenv("COURTROOM_PROSECUTOR_MODEL", "gpt-4.1"),
        defence_model=os.getenv("COURTROOM_DEFENCE_MODEL", "gpt-5.6-luna"),
        cross_model=os.getenv("COURTROOM_CROSS_MODEL", "gpt-5.4-mini"),
        judge_model=os.getenv("COURTROOM_JUDGE_MODEL", "gpt-5.1"),
    )
