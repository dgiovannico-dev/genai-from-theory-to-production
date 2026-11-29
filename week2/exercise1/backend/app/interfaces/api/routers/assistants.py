from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.application.use_cases.manage_assistants import ManageAssistantsUseCase
from app.domain.errors import (
    AssistantNotFoundError,
    AssistantValidationError,
)
from app.interfaces.api.dependencies import get_manage_assistants
from app.interfaces.api.schemas import AssistantCreateIn

router = APIRouter(prefix="/assistants", tags=["assistants"])


@router.get("")
def list_assistants(
    use_case: ManageAssistantsUseCase = Depends(get_manage_assistants),
) -> list[dict[str, Any]]:
    return [a.to_dict() for a in use_case.list_assistants()]


@router.post("")
def create_assistant(
    body: AssistantCreateIn,
    use_case: ManageAssistantsUseCase = Depends(get_manage_assistants),
) -> dict[str, Any]:
    try:
        assistant = use_case.create(
            name=body.name,
            system_prompt=body.system_prompt,
            prompt_template=body.prompt_template,
        )
    except AssistantValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return assistant.to_dict()


@router.get("/{assistant_id}")
def get_assistant(
    assistant_id: str,
    use_case: ManageAssistantsUseCase = Depends(get_manage_assistants),
) -> dict[str, Any]:
    try:
        return use_case.get(assistant_id).to_dict()
    except AssistantNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{assistant_id}/document")
async def upload_document(
    assistant_id: str,
    file: UploadFile = File(...),
    use_case: ManageAssistantsUseCase = Depends(get_manage_assistants),
) -> dict[str, Any]:
    raw = await file.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="document must be UTF-8 plain text",
        ) from exc

    try:
        assistant = use_case.upload_document(
            assistant_id,
            filename=file.filename or "document.txt",
            text=text,
        )
    except AssistantNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AssistantValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return assistant.to_dict()
