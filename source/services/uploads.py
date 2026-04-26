from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status


IMAGE_SUFFIX_BY_CONTENT_TYPE = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}


async def save_image_upload(
    file: UploadFile,
    *,
    directory: Path,
    public_storage_url: str,
    public_path: str,
    allowed_types: tuple[str, ...],
    max_size_bytes: int,
    filename_stem: str | None = None,
) -> str:
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported image file type")

    body = await file.read()
    if len(body) > max_size_bytes:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Image file is too large")

    suffix = IMAGE_SUFFIX_BY_CONTENT_TYPE.get(file.content_type) or Path(file.filename or "").suffix.lower() or ".webp"
    filename = f"{filename_stem or uuid4()}{suffix}"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / filename).write_bytes(body)

    base_url = public_storage_url.rstrip("/")
    normalized_public_path = public_path.strip("/")
    return f"{base_url}/{normalized_public_path}/{filename}"
