from fastapi import APIRouter, Depends

from app.application.use_cases.get_health import GetHealthUseCase
from app.interfaces.api.dependencies import get_health

router = APIRouter(tags=["health"])


@router.get("/health")
def health(use_case: GetHealthUseCase = Depends(get_health)) -> dict[str, str]:
    return use_case.execute().to_dict()
