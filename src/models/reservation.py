"""models/reservation.py — модель резервування книги."""
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from typing import Optional


class ReservationStatus(Enum):
    PENDING = "pending"
    READY = "ready"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class ReservationPriority(Enum):
    NORMAL = 1
    HIGH = 2
    URGENT = 3


@dataclass
class Reservation:
    reservation_id: str
    book_id: str
    user_id: str
    priority: ReservationPriority = ReservationPriority.NORMAL
    status: ReservationStatus = ReservationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    expires_at: Optional[datetime] = None
    notified_at: Optional[datetime] = None

    EXPIRY_DAYS: int = 3

    def __post_init__(self):
        if self.expires_at is None:
            self.expires_at = self.created_at + timedelta(days=self.EXPIRY_DAYS)

    def is_pending(self) -> bool:
        return self.status == ReservationStatus.PENDING

    def is_ready(self) -> bool:
        return self.status == ReservationStatus.READY

    def is_expired(self) -> bool:
        return (self.expires_at is not None and
                datetime.utcnow() > self.expires_at and
                self.status not in (ReservationStatus.FULFILLED,
                                    ReservationStatus.CANCELLED))

    def mark_ready(self) -> None:
        if self.status != ReservationStatus.PENDING:
            raise ValueError(f"Cannot mark ready: status={self.status.value}")
        self.status = ReservationStatus.READY
        self.notified_at = datetime.utcnow()

    def fulfil(self) -> None:
        if self.status != ReservationStatus.READY:
            raise ValueError(f"Cannot fulfil: status={self.status.value}")
        self.status = ReservationStatus.FULFILLED

    def cancel(self) -> None:
        if self.status in (ReservationStatus.FULFILLED, ReservationStatus.CANCELLED):
            raise ValueError(f"Cannot cancel: status={self.status.value}")
        self.status = ReservationStatus.CANCELLED

    def expire(self) -> None:
        if self.status not in (ReservationStatus.PENDING, ReservationStatus.READY):
            raise ValueError(f"Cannot expire: status={self.status.value}")
        self.status = ReservationStatus.EXPIRED

    def priority_value(self) -> int:
        return self.priority.value

    def to_dict(self) -> dict:
        return {
            "reservation_id": self.reservation_id,
            "book_id": self.book_id,
            "user_id": self.user_id,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
        }
