"""models/book.py — модель книги."""
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional


class BookStatus(Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"
    RESERVED = "reserved"
    LOST = "lost"


@dataclass
class Book:
    book_id: str
    title: str
    author: str
    isbn: str
    year: int
    genre: str
    status: BookStatus = BookStatus.AVAILABLE
    created_at: datetime = field(default_factory=datetime.utcnow)

    def is_available(self) -> bool:
        return self.status == BookStatus.AVAILABLE

    def borrow(self) -> None:
        if not self.is_available():
            raise ValueError(f"Book '{self.title}' is not available (status={self.status.value})")
        self.status = BookStatus.BORROWED

    def returning(self) -> None:
        self.status = BookStatus.AVAILABLE

    def reserve(self) -> None:
        if self.status not in (BookStatus.AVAILABLE, BookStatus.BORROWED):
            raise ValueError(f"Cannot reserve book with status={self.status.value}")
        self.status = BookStatus.RESERVED

    def mark_lost(self) -> None:
        self.status = BookStatus.LOST

    def to_dict(self) -> dict:
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "year": self.year,
            "genre": self.genre,
            "status": self.status.value,
        }
