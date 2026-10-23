"""Private local evidence, authenticated on every download; no public mount."""
import os
from pathlib import Path
import re
import time
import uuid
from fastapi import HTTPException
from jose import jwt, JWTError


def storage_backend():
    provider=os.getenv("STORAGE_BACKEND", "cloudinary")
    if provider not in {"local","cloudinary"}:
        raise RuntimeError("STORAGE_BACKEND must be explicitly local or cloudinary")
    if os.getenv("ENVIRONMENT")=="production" and provider!="cloudinary":
        raise RuntimeError("Production requires authenticated Cloudinary storage")
    return provider


def root():
    value=os.getenv("LOCAL_STORAGE_ROOT")
    if not value:
        raise HTTPException(503,"Private local storage directory is not configured")
    path=Path(value).resolve()
    public=Path(__file__).resolve().parents[1]/"frontend"
    if path==public or public in path.parents:
        raise HTTPException(503,"Private storage cannot be inside the frontend")
    if not path.is_dir():
        raise HTTPException(503,"Private local storage directory is unavailable")
    return path


def path_for(key):
    if not re.fullmatch(r"local/[0-9a-f]{32}\.(pdf|png|jpg|jpeg)",key):
        raise HTTPException(404,"Private file not found")
    base=root()
    path=(base/key.split("/",1)[1]).resolve()
    if path.parent!=base:
        raise HTTPException(404,"Private file not found")
    return path


def upload(file):
    from .utils import validate_upload_file
    validate_upload_file(file)
    key="local/"+uuid.uuid4().hex+Path(file.filename).suffix.lower()
    path=path_for(key)
    try:
        with path.open("xb") as output:
            output.write(file.file.read(5*1024*1024+1))
        if os.name!="nt":
            path.chmod(0o600)
    except OSError:
        raise HTTPException(503,"Private evidence could not be saved. Retry the upload against the existing record.") from None
    finally:
        file.file.seek(0)
    return {"storage_key":key,"storage_resource_type":"local","storage_format":path.suffix[1:],"storage_version":1}


def download_ticket(key,expires_in_seconds):
    from .auth import SECRET_KEY, ALGORITHM
    path_for(key)
    expires=int(time.time())+min(max(expires_in_seconds,1),300)
    token=jwt.encode({"scope":"private-local-file","key":key,"exp":expires},SECRET_KEY,algorithm=ALGORITHM)
    return "/private-files/"+token,expires


def ticket_key(token):
    from .auth import SECRET_KEY, ALGORITHM
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        if payload.get("scope")!="private-local-file":
            raise ValueError()
        key=payload["key"]
        path_for(key)
        return key
    except (JWTError,ValueError,KeyError,TypeError):
        raise HTTPException(404,"Private file link is invalid or expired") from None
