from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypeVar

from deepagents.backends import FilesystemBackend
from deepagents.middleware.permissions import FilesystemPermission
from langchain.agents.structured_output import ToolStrategy
from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import BaseModel

ResponseT = TypeVar("ResponseT", bound=BaseModel)

READ_ONLY_ROLE_PERMISSIONS = [
    FilesystemPermission(operations=["write"], paths=["/**"], mode="deny"),
]


def role_backend(role_directory: Path) -> FilesystemBackend:
    return FilesystemBackend(root_dir=role_directory, virtual_mode=True)


def structured_strategy(schema: type[ResponseT]) -> ToolStrategy[ResponseT]:
    return ToolStrategy(schema=schema, handle_errors=True)


def extract_structured_response(result: dict[str, Any], schema: type[ResponseT]) -> ResponseT:
    response = result.get("structured_response")
    if response is None:
        raise ValueError("DeepAgent completed without a structured response")
    return response if isinstance(response, schema) else schema.model_validate(response)


def render_record(value: BaseModel | list[BaseModel] | dict[str, Any]) -> str:
    if isinstance(value, BaseModel):
        payload = value.model_dump(mode="json")
    elif isinstance(value, list):
        payload = [item.model_dump(mode="json") for item in value]
    else:
        payload = value
    return json.dumps(payload, indent=2, ensure_ascii=False)


def model_supports_tools(model: BaseChatModel) -> BaseChatModel:
    """Type-level marker documenting the contract Deep Agents requires."""
    return model
