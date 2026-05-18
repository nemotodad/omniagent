"""Helper utilities"""
import hashlib
import json
import re
import time
from typing import Any, Dict, List, Optional


def generate_id(prefix: str = "", length: int = 8) -> str:
    import uuid
    raw = str(uuid.uuid4()).replace("-", "")
    return f"{prefix}{raw[:length]}" if prefix else raw[:length]


def truncate(text: str, max_len: int = 200) -> str:
    return text[:max_len] + "..." if len(text) > max_len else text


def hash_content(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()[:16]


def safe_json(data: Any) -> str:
    try:
        return json.dumps(data, default=str, ensure_ascii=False)
    except Exception:
        return str(data)


def parse_tokens(text: str) -> int:
    return len(text.split()) * 1.3


def format_duration(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{int(seconds)//60}m {int(seconds)%60}s"
    else:
        return f"{seconds/3600:.0f}h {(seconds%3600)/60:.0f}m"


def format_tokens(count: int) -> str:
    if count < 1000:
        return str(count)
    elif count < 1000000:
        return f"{count/1000:.1f}K"
    else:
        return f"{count/1000000:.2f}M"


def format_cost(amount: float) -> str:
    if amount < 0.01:
        return f"${amount:.6f}"
    elif amount < 1:
        return f"${amount:.4f}"
    else:
        return f"${amount:.2f}"
