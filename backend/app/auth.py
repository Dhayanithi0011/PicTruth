from typing import Optional

from fastapi import Header, HTTPException

from app.db import supabase


def _user_id_from_header(authorization: Optional[str]) -> Optional[str]:
    """Verify a Supabase access token and return the user's id, or None."""
    if not authorization or not authorization.lower().startswith("bearer "):
        return None

    token = authorization.split(" ", 1)[1].strip()
    if not token:
        return None

    try:
        response = supabase.auth.get_user(token)
    except Exception:
        return None

    user = getattr(response, "user", None)
    return user.id if user else None


def optional_user_id(authorization: Optional[str] = Header(None)) -> Optional[str]:
    """Anonymous scans are allowed; signed-in scans are saved to history."""
    return _user_id_from_header(authorization)


def required_user_id(authorization: Optional[str] = Header(None)) -> str:
    user_id = _user_id_from_header(authorization)
    if not user_id:
        raise HTTPException(status_code=401, detail="Sign in required")
    return user_id
