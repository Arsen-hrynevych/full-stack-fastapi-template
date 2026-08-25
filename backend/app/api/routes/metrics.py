from typing import Any

from fastapi import APIRouter, Depends
from sqlmodel import func, select

from app.api.deps import SessionDep, require_permission
from app.core.authorization import Permission
from app.models import Item, MetricsPublic, User

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get(
    "/",
    dependencies=[Depends(require_permission(Permission.metrics_read))],
    response_model=MetricsPublic,
)
def read_metrics(session: SessionDep) -> Any:
    user_count = session.exec(select(func.count()).select_from(User)).one()
    item_count = session.exec(select(func.count()).select_from(Item)).one()
    return MetricsPublic(user_count=user_count, item_count=item_count)
