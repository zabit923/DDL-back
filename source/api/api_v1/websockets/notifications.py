from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from source.db.db_helper import db_helper
from source.db.models.user import User
from source.services.auth.tokens import decode_access_token

router = APIRouter(tags=["Notifications"])


@router.websocket("/ws/notifications")
async def notifications_ws(websocket: WebSocket) -> None:
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401)
        return

    try:
        user_id = decode_access_token(token)
    except ValueError:
        await websocket.close(code=4401)
        return

    async with db_helper.session_factory() as session:
        user = await session.scalar(select(User).where(User.id == user_id))
        if not user or not user.telegram_confirmed:
            await websocket.close(code=4401)
            return

    await websocket.accept()
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        return
