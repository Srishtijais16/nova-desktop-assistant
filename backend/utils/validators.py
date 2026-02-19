"""
Input validation utilities
"""
import re
from typing import Optional


def validate_groq_api_key(key: str) -> bool:
    """Validate Groq API key format"""
    if not key or len(key) < 20:
        return False
    return key.startswith("gsk_")


def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """Validate URL format"""
    pattern = r'^https?://'
    return bool(re.match(pattern, url))


def sanitize_path(path: str) -> str:
    """Sanitize file path to prevent directory traversal"""
    # Remove any ../ or ..\\ patterns
    sanitized = re.sub(r'\.\.[/\\]', '', path)
    return sanitized


def validate_query_length(query: str, max_length: int = 1000) -> bool:
    """Validate query length"""
    return 0 < len(query) <= max_length
