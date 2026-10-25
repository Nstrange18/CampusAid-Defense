import os
import re
import cloudinary
import cloudinary.uploader
import cloudinary.utils
from fastapi import UploadFile
from fastapi.responses import JSONResponse
from .local_storage import storage_backend


DEFAULT_CLOUDINARY_FOLDER_PREFIX = "CampusAid"
MAX_CLOUDINARY_FOLDER_PREFIX_LENGTH = 120
_CLOUDINARY_FOLDER_SEGMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


def cloudinary_folder_prefix() -> str:
    """Return the validated namespace for new uploads only."""
    configured = os.getenv("CLOUDINARY_FOLDER_PREFIX")
    prefix = DEFAULT_CLOUDINARY_FOLDER_PREFIX if configured is None else configured
    segments = prefix.split("/")
    if (
        not prefix
        or prefix != prefix.strip()
        or len(prefix) > MAX_CLOUDINARY_FOLDER_PREFIX_LENGTH
        or prefix.startswith("/")
        or prefix.endswith("/")
        or "\\" in prefix
        or any(
            not segment
            or not _CLOUDINARY_FOLDER_SEGMENT.fullmatch(segment)
            or re.match(r"^v\d", segment, re.IGNORECASE)
            for segment in segments
        )
    ):
        raise RuntimeError(
            "CLOUDINARY_FOLDER_PREFIX must contain safe slash-separated folder names"
        )
    return prefix


def cloudinary_upload_folder(folder: str | None) -> str:
    """Keep the integration's existing Cloudinary folder parameter behavior."""
    prefix = cloudinary_folder_prefix()
    if not folder:
        return prefix
    if (
        folder != folder.strip()
        or "/" in folder
        or "\\" in folder
        or not _CLOUDINARY_FOLDER_SEGMENT.fullmatch(folder)
        or re.match(r"^v\d", folder, re.IGNORECASE)
    ):
        raise RuntimeError("Cloudinary upload folder must be a safe folder name")
    return f"{prefix}/{folder}"


class PrivateAccessResponse(JSONResponse):
    """Never cache an authenticated response containing a temporary bearer URL."""
    def __init__(self, content, status_code=200, headers=None, media_type=None, background=None):
        super().__init__(content=content, status_code=status_code, headers=headers,
                         media_type=media_type, background=background)
        self.headers["Cache-Control"] = "no-store, private"
        self.headers["Pragma"] = "no-cache"

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True
)

def upload_to_cloudinary(file: UploadFile, folder: str = "campusaid") -> str:
    if storage_backend()=="local":
        from fastapi import HTTPException
        raise HTTPException(503,"Public Cloudinary uploads are disabled in local-storage mode")
    cloudinary_folder = cloudinary_upload_folder(folder)
    result = cloudinary.uploader.upload(
        file.file,
        folder=cloudinary_folder,
        resource_type="auto"
    )
    return result.get("secure_url")


def upload_private_document(file: UploadFile, folder: str) -> dict:
    """Upload sensitive evidence as an authenticated asset, not a public URL."""
    if storage_backend()=="local":
        from .local_storage import upload
        return upload(file)
    cloudinary_folder = cloudinary_upload_folder(folder)
    result = cloudinary.uploader.upload(
        file.file,
        folder=cloudinary_folder,
        resource_type="auto",
        type="authenticated",
        use_filename=False,
        unique_filename=True,
    )
    return {
        "storage_key": result["public_id"],
        "storage_resource_type": result.get("resource_type", "raw"),
        "storage_format": result.get("format"),
        "storage_version": result.get("version"),
    }


def create_private_download_url_from_fields(
    storage_key: str,
    storage_format: str | None,
    storage_resource_type: str | None,
    expires_in_seconds: int = 300,
) -> tuple[str, int]:
    """Generate a short-lived URL for an authenticated Cloudinary asset."""
    import time

    if storage_backend()=="local":
        if storage_resource_type!="local":
            from fastapi import HTTPException
            raise HTTPException(503,"This historical file belongs to another storage provider; no automatic fallback is permitted")
        from .local_storage import download_ticket
        return download_ticket(storage_key,expires_in_seconds)
    if storage_resource_type=="local":
        from fastapi import HTTPException
        raise HTTPException(503,"Local evidence cannot be opened using Cloudinary")

    expires_at = int(time.time()) + expires_in_seconds
    url = cloudinary.utils.private_download_url(
        storage_key,
        storage_format or "",
        resource_type=storage_resource_type or "raw",
        type="authenticated",
        expires_at=expires_at,
        attachment=False,
    )
    return url, expires_at


def create_private_download_url(document, expires_in_seconds: int = 300) -> tuple[str, int]:
    """Generate a short-lived URL for a verification document model."""
    return create_private_download_url_from_fields(
        document.storage_key,
        document.storage_format,
        document.storage_resource_type,
        expires_in_seconds,
    )
