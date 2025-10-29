import time
import uuid
from typing import Dict
import jwt
from fastapi import HTTPException, Header, status
from .config import settings

SESSIONS: Dict[str, Dict] = {}


def create_session_record(session_id: str):
    SESSIONS.setdefault(session_id, {
        "created": time.time(),
        "last_seen": time.time(),
    })


def create_token(session_id: str, expires_seconds: int = 60 * 60 * 12) -> str:
    payload = {"sid": session_id, "exp": time.time() + expires_seconds}
    return jwt.encode(payload, settings.APP_SECRET, algorithm=settings.JWT_ALGO)


def decode_token(token: str) -> Dict:
    try:
        return jwt.decode(token, settings.APP_SECRET, algorithms=[settings.JWT_ALGO])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


async def get_session_from_header(authorization: str = Header(None)) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth scheme")
    token = authorization.split(" ", 1)[1]
    payload = decode_token(token)
    sid = payload.get("sid")
    if not sid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")
    create_session_record(sid)
    SESSIONS[sid]["last_seen"] = time.time()
    return sid


def create_guest_token() -> Dict:
    sid = str(uuid.uuid4())
    create_session_record(sid)
    token = create_token(sid)
    return {"token": token, "session_id": sid}
