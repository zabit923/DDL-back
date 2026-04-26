from uuid import UUID

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, Response, status

from source.api.dependency.auth.verify import get_confirmed_user
from source.api.interactors.notifications import NotificationInteractor
from source.api.queries.notifications.get import GetNotificationsQuery
from source.db.models.user import User
from source.schemas.pydantic.notifications import NotificationDTO, UnreadCountDTO

router = APIRouter(tags=["Notifications"], prefix="/notifications", route_class=DishkaRoute)


@router.get("", response_model=list[NotificationDTO])
async def list_notifications(
    query: FromDishka[GetNotificationsQuery],
    limit: int = 50,
    offset: int = 0,
    lang: str | None = None,
    user: User = Depends(get_confirmed_user),
) -> list[NotificationDTO]:
    return await query.list_notifications(user=user, limit=limit, offset=offset)


@router.get("/unread-count", response_model=UnreadCountDTO)
async def unread_count(
    query: FromDishka[GetNotificationsQuery],
    user: User = Depends(get_confirmed_user),
) -> UnreadCountDTO:
    return await query.unread_count(user)


@router.post("/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
async def mark_read(
    notification_id: UUID,
    response: Response,
    interactor: FromDishka[NotificationInteractor],
    user: User = Depends(get_confirmed_user),
) -> Response:
    await interactor.mark_read(notification_id=notification_id, user=user)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
