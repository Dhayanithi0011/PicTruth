import math

from app.db import supabase

TABLE = "history"
MAX_HISTORY_ROWS = 200


def clean_probability(value) -> float:
    """Return a finite probability clamped to [0, 1], rounded to 4 places."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(num):
        return 0.0
    return round(min(max(num, 0.0), 1.0), 4)


def save_history(user_id, file_name, scan_type, ai_prob, real_prob, result):
    """Insert one scan record. Raises on failure so callers can report it."""
    entry = {
        "user_id": user_id,
        "file_name": file_name,
        "scan_type": scan_type,
        "ai_probability": clean_probability(ai_prob),
        "real_probability": clean_probability(real_prob),
        "result": result,
    }
    response = supabase.table(TABLE).insert(entry).execute()
    return response.data[0] if response.data else None


def get_user_history(user_id: str):
    response = (
        supabase.table(TABLE)
        .select("id, file_name, scan_type, ai_probability, real_probability, result, created_at")
        .eq("user_id", user_id)
        .order("created_at", desc=True)
        .limit(MAX_HISTORY_ROWS)
        .execute()
    )
    return response.data or []


def delete_history(item_id: str, user_id: str) -> bool:
    """Delete only if the row belongs to user_id. Returns True when a row was removed."""
    response = (
        supabase.table(TABLE)
        .delete()
        .eq("id", item_id)
        .eq("user_id", user_id)
        .execute()
    )
    return bool(response.data)
