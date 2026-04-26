from source.schemas.pydantic.base import BaseSchema


class ErrorResponse(BaseSchema):
    detail: str
    code: str | None = None
    field: str | None = None


class PaginatedResponse[T](BaseSchema):
    items: list[T]
    total: int
    limit: int
    offset: int
