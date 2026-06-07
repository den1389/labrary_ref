"""models/fine.py — модель штрафу."""
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional


class FineStatus(Enum):
    PENDING = "pending"
    PAID = "paid"
    WAIVED = "waived"


class FineReason(Enum):
    OVERDUE = "overdue"
    LOST_BOOK = "lost_book"
    DAMAGED_BOOK = "damaged_book"


@dataclass
class Fine:
    fine_id: str
    user_id: str
    loan_id: str
    amount: float
    reason: FineReason
    status: FineStatus = FineStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    paid_at: Optional[datetime] = None
    waived_by: Optional[str] = None

    def __post_init__(self):
        if self.amount < 0:
            raise ValueError("Fine amount cannot be negative")

    def is_pending(self) -> bool:
        return self.status == FineStatus.PENDING

    def pay(self) -> None:
        if self.status != FineStatus.PENDING:
            raise ValueError(f"Cannot pay fine with status={self.status.value}")
        self.status = FineStatus.PAID
        self.paid_at = datetime.utcnow()

    def waive(self, librarian_id: str) -> None:
        if self.status != FineStatus.PENDING:
            raise ValueError(f"Cannot waive fine with status={self.status.value}")
        self.status = FineStatus.WAIVED
        self.waived_by = librarian_id

    def to_dict(self) -> dict:
        return {
            "fine_id": self.fine_id,
            "user_id": self.user_id,
            "loan_id": self.loan_id,
            "amount": self.amount,
            "reason": self.reason.value,
            "status": self.status.value,
        }
