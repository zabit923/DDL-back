from fastapi import APIRouter

from source.config.settings import settings
from source.api.api_v1.views.admin import router as admin_router
from source.api.api_v1.views.auth import router as auth_router
from source.api.api_v1.views.healthz import router as health_router
from source.api.api_v1.views.home import router as home_router
from source.api.api_v1.views.news import router as news_router
from source.api.api_v1.views.notifications import router as notifications_router
from source.api.api_v1.views.profile import router as profile_router
from source.api.api_v1.views.teams import router as teams_router
from source.api.api_v1.views.tournaments import router as tournaments_router
from source.api.api_v1.views.users import router as users_router
from source.api.api_v1.websockets.notifications import router as notifications_ws_router

public_router = APIRouter(prefix=settings.api.v1.prefix)
public_router.include_router(router=health_router)
public_router.include_router(router=admin_router)
public_router.include_router(router=auth_router)
public_router.include_router(router=home_router)
public_router.include_router(router=news_router)
public_router.include_router(router=tournaments_router)
public_router.include_router(router=profile_router)
public_router.include_router(router=users_router)
public_router.include_router(router=teams_router)
public_router.include_router(router=notifications_router)
public_router.include_router(router=notifications_ws_router)
