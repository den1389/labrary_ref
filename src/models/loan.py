"""models/loan.py — модель позики книги."""
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from typing import Optional


class LoanStatus(Enum):
    ACTIVE = "active"
    RETURNED = "returned"
    OVERDUE = "overdue"
    LOST = "lost"


@dataclass
class Loan:
    loan_id: str
    book_id: str
    user_id: str
    due_date: datetime
    status: LoanStatus = LoanStatus.ACTIVE
    borrowed_at: datetime = field(default_factory=datetime.utcnow)
    returned_at: Optional[datetime] = None
    fine_amount: float = 0.0

    DEFAULT_LOAN_DAYS: int = 14

    @classmethod
    def create(cls, loan_id: str, book_id: str, user_id: str,
               loan_days: int = 14) -> "Loan":
        due = datetime.utcnow() + timedelta(days=loan_days)
        return cls(loan_id=loan_id, book_id=book_id,
                   user_id=user_id, due_date=due)

    def is_active(self) -> bool:
        return self.status == LoanStatus.ACTIVE

    def is_overdue(self) -> bool:
        return self.is_active() and datetime.utcnow() > self.due_date

    def days_overdue(self) -> int:
        if not self.is_overdue():
            return 0
        delta = datetime.utcnow() - self.due_date
        return delta.days

    def days_remaining(self) -> int:
        if not self.is_active():
            return 0
        delta = self.due_date - datetime.utcnow()
        return max(0, delta.days)

    def return_book(self) -> None:
        if self.status != LoanStatus.ACTIVE:
            raise ValueError(f"Cannot return loan with status={self.status.value}")
        self.returned_at = datetime.utcnow()
        self.status = LoanStatus.RETURNED

    def mark_overdue(self) -> None:
        if self.is_active() and self.is_overdue():
            self.status = LoanStatus.OVERDUE

    def mark_lost(self) -> None:
        self.status = LoanStatus.LOST

    def to_dict(self) -> dict:
        return {
            "loan_id": self.loan_id,
            "book_id": self.book_id,
            "user_id": self.user_id,
            "status": self.status.value,
            "borrowed_at": self.borrowed_at.isoformat(),
            "due_date": self.due_date.isoformat(),
            "returned_at": self.returned_at.isoformat() if self.returned_at else None,
            "fine_amount": self.fine_amount,
        }
