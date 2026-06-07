"""models/user.py — модель користувача бібліотеки."""
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional


class UserRole(Enum):
    READER = "reader"
    LIBRARIAN = "librarian"


class UserStatus(Enum):
    ACTIVE = "active"
    BLOCKED = "blocked"
    SUSPENDED = "suspended"


@dataclass
class User:
    user_id: str
    name: str
    email: str
    role: UserRole = UserRole.READER
    status: UserStatus = UserStatus.ACTIVE
    total_fines: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    blocked_at: Optional[datetime] = None
    block_reason: Optional[str] = None

    FINE_BLOCK_THRESHOLD: float = 50.0
    MAX_ACTIVE_LOANS: int = 5

    def is_active(self) -> bool:
        return self.status == UserStatus.ACTIVE

    def is_blocked(self) -> bool:
        return self.status == UserStatus.BLOCKED

    def is_librarian(self) -> bool:
        return self.role == UserRole.LIBRARIAN

    def block(self, reason: str = "Fine threshold exceeded") -> None:
        self.status = UserStatus.BLOCKED
        self.blocked_at = datetime.utcnow()
        self.block_reason = reason

    def unblock(self) -> None:
        self.status = UserStatus.ACTIVE
        self.blocked_at = None
        self.block_reason = None

    def add_fine(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("Fine amount cannot be negative")
        self.total_fines += amount
        if self.total_fines >= self.FINE_BLOCK_THRESHOLD:
            self.block(f"Fines exceeded threshold: {self.total_fines:.2f}")

    def pay_fine(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        if amount > self.total_fines:
            raise ValueError(f"Payment {amount} exceeds total fines {self.total_fines}")
        self.total_fines -= amount
        if self.is_blocked() and self.total_fines < self.FINE_BLOCK_THRESHOLD:
            self.unblock()

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role.value,
            "status": self.status.value,
            "total_fines": self.total_fines,
        }
