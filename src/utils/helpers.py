"""utils/helpers.py — допоміжні утиліти."""
import uuid
from datetime import datetime


def generate_id(prefix: str = "") -> str:
    uid = str(uuid.uuid4()).replace("-", "")[:12]
    return f"{prefix}{uid}" if prefix else uid


def now() -> datetime:
    return datetime.utcnow()


def format_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def validate_email(email: str) -> bool:
    return "@" in email and "." in email.split("@")[-1]


def validate_isbn(isbn: str) -> bool:
    clean = isbn.replace("-", "").replace(" ", "")
    return len(clean) in (10, 13) and clean[:-1].isdigit()
