from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(tags=["Health"], prefix="/healthcheck")


@router.get("/", summary="Healthcheck")
async def healthz() -> JSONResponse:
    return JSONResponse(content={"status": "healthy"})
