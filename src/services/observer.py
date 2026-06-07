"""services/observer.py — патерн Observer для сповіщень."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class EventType(Enum):
    BOOK_AVAILABLE = "book_available"
    BOOK_BORROWED = "book_borrowed"
    BOOK_RETURNED = "book_returned"
    LOAN_OVERDUE = "loan_overdue"
    FINE_ADDED = "fine_added"
    FINE_PAID = "fine_paid"
    USER_BLOCKED = "user_blocked"
    USER_UNBLOCKED = "user_unblocked"
    RESERVATION_READY = "reservation_ready"
    RESERVATION_EXPIRED = "reservation_expired"


@dataclass
class LibraryEvent:
    event_type: EventType
    payload: Dict[str, Any]
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class ILibraryObserver(ABC):
    """Абстрактний спостерігач."""

    @abstractmethod
    def update(self, event: LibraryEvent) -> None:
        ...

    @abstractmethod
    def name(self) -> str:
        ...


class ILibrarySubject(ABC):
    """Абстрактний суб'єкт (видавець подій)."""

    @abstractmethod
    def subscribe(self, observer: ILibraryObserver) -> None: ...

    @abstractmethod
    def unsubscribe(self, observer: ILibraryObserver) -> None: ...

    @abstractmethod
    def notify(self, event: LibraryEvent) -> None: ...


class EventBus(ILibrarySubject):
    """Центральна шина подій — реалізація Observer."""

    def __init__(self):
        self._observers: List[ILibraryObserver] = []
        self._event_log: List[LibraryEvent] = []

    def subscribe(self, observer: ILibraryObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: ILibraryObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: LibraryEvent) -> None:
        self._event_log.append(event)
        for observer in self._observers:
            observer.update(event)

    def get_event_log(self) -> List[LibraryEvent]:
        return list(self._event_log)

    def clear_log(self) -> None:
        self._event_log.clear()

    def observer_count(self) -> int:
        return len(self._observers)


class EmailNotificationObserver(ILibraryObserver):
    """Спостерігач для email-сповіщень (симуляція)."""

    def __init__(self):
        self._sent: List[Dict] = []

    def update(self, event: LibraryEvent) -> None:
        notification = {
            "type": event.event_type.value,
            "payload": event.payload,
            "sent_at": event.timestamp,
        }
        self._sent.append(notification)

    def name(self) -> str:
        return "EmailNotificationObserver"

    def get_sent(self) -> List[Dict]:
        return list(self._sent)

    def clear(self) -> None:
        self._sent.clear()


class AuditLogObserver(ILibraryObserver):
    """Спостерігач для аудиторського логу всіх подій."""

    def __init__(self):
        self._log: List[LibraryEvent] = []

    def update(self, event: LibraryEvent) -> None:
        self._log.append(event)

    def name(self) -> str:
        return "AuditLogObserver"

    def get_log(self) -> List[LibraryEvent]:
        return list(self._log)

    def get_by_type(self, event_type: EventType) -> List[LibraryEvent]:
        return [e for e in self._log if e.event_type == event_type]

    def clear(self) -> None:
        self._log.clear()


class OverdueAlertObserver(ILibraryObserver):
    """Спостерігач для сповіщень про прострочення."""

    def __init__(self):
        self._alerts: List[Dict] = []

    def update(self, event: LibraryEvent) -> None:
        if event.event_type == EventType.LOAN_OVERDUE:
            self._alerts.append({
                "loan_id": event.payload.get("loan_id"),
                "user_id": event.payload.get("user_id"),
                "days_overdue": event.payload.get("days_overdue", 0),
                "alerted_at": event.timestamp,
            })

    def name(self) -> str:
        return "OverdueAlertObserver"

    def get_alerts(self) -> List[Dict]:
        return list(self._alerts)

    def clear(self) -> None:
        self._alerts.clear()
