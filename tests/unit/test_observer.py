"""tests/unit/test_observer.py — тести патерну Observer."""
import pytest
from src.services.observer import (
    EventBus, LibraryEvent, EventType,
    EmailNotificationObserver, AuditLogObserver, OverdueAlertObserver,
)


class TestEventBus:
    def setup_method(self):
        self.bus = EventBus()
        self.obs = AuditLogObserver()

    def test_subscribe_adds_observer(self):
        self.bus.subscribe(self.obs)
        assert self.bus.observer_count() == 1

    def test_subscribe_same_observer_twice_no_duplicate(self):
        self.bus.subscribe(self.obs)
        self.bus.subscribe(self.obs)
        assert self.bus.observer_count() == 1

    def test_unsubscribe_removes_observer(self):
        self.bus.subscribe(self.obs)
        self.bus.unsubscribe(self.obs)
        assert self.bus.observer_count() == 0

    def test_unsubscribe_not_subscribed_no_error(self):
        self.bus.unsubscribe(self.obs)  # should not raise

    def test_notify_calls_observer(self):
        self.bus.subscribe(self.obs)
        event = LibraryEvent(EventType.BOOK_BORROWED, {"book_id": "B1"})
        self.bus.notify(event)
        assert len(self.obs.get_log()) == 1

    def test_notify_multiple_observers(self):
        obs2 = AuditLogObserver()
        self.bus.subscribe(self.obs)
        self.bus.subscribe(obs2)
        self.bus.notify(LibraryEvent(EventType.BOOK_RETURNED, {}))
        assert len(self.obs.get_log()) == 1
        assert len(obs2.get_log()) == 1

    def test_event_log_stores_events(self):
        self.bus.notify(LibraryEvent(EventType.USER_BLOCKED, {}))
        assert len(self.bus.get_event_log()) == 1

    def test_clear_log(self):
        self.bus.notify(LibraryEvent(EventType.FINE_ADDED, {}))
        self.bus.clear_log()
        assert len(self.bus.get_event_log()) == 0

    def test_no_observers_notify_no_error(self):
        self.bus.notify(LibraryEvent(EventType.BOOK_AVAILABLE, {}))


class TestEmailNotificationObserver:
    def setup_method(self):
        self.obs = EmailNotificationObserver()

    def test_name_not_empty(self):
        assert len(self.obs.name()) > 0

    def test_update_stores_notification(self):
        event = LibraryEvent(EventType.BOOK_BORROWED, {"user_id": "U1"})
        self.obs.update(event)
        assert len(self.obs.get_sent()) == 1

    def test_clear_removes_notifications(self):
        self.obs.update(LibraryEvent(EventType.BOOK_RETURNED, {}))
        self.obs.clear()
        assert len(self.obs.get_sent()) == 0

    def test_notification_contains_type(self):
        event = LibraryEvent(EventType.FINE_PAID, {"amount": 10})
        self.obs.update(event)
        sent = self.obs.get_sent()[0]
        assert sent["type"] == EventType.FINE_PAID.value


class TestAuditLogObserver:
    def setup_method(self):
        self.obs = AuditLogObserver()

    def test_name_not_empty(self):
        assert len(self.obs.name()) > 0

    def test_update_stores_event(self):
        event = LibraryEvent(EventType.USER_UNBLOCKED, {"user_id": "U1"})
        self.obs.update(event)
        assert len(self.obs.get_log()) == 1

    def test_get_by_type_filters(self):
        self.obs.update(LibraryEvent(EventType.BOOK_BORROWED, {}))
        self.obs.update(LibraryEvent(EventType.BOOK_RETURNED, {}))
        borrowed = self.obs.get_by_type(EventType.BOOK_BORROWED)
        assert len(borrowed) == 1

    def test_clear_removes_log(self):
        self.obs.update(LibraryEvent(EventType.BOOK_BORROWED, {}))
        self.obs.clear()
        assert len(self.obs.get_log()) == 0


class TestOverdueAlertObserver:
    def setup_method(self):
        self.obs = OverdueAlertObserver()

    def test_name_not_empty(self):
        assert len(self.obs.name()) > 0

    def test_update_on_overdue_event_stores_alert(self):
        event = LibraryEvent(EventType.LOAN_OVERDUE,
                             {"loan_id": "L1", "user_id": "U1", "days_overdue": 3})
        self.obs.update(event)
        assert len(self.obs.get_alerts()) == 1

    def test_update_on_non_overdue_event_ignored(self):
        self.obs.update(LibraryEvent(EventType.BOOK_BORROWED, {}))
        assert len(self.obs.get_alerts()) == 0

    def test_clear_removes_alerts(self):
        self.obs.update(LibraryEvent(EventType.LOAN_OVERDUE,
                                     {"loan_id": "L1", "user_id": "U1"}))
        self.obs.clear()
        assert len(self.obs.get_alerts()) == 0

    def test_alert_contains_loan_id(self):
        self.obs.update(LibraryEvent(EventType.LOAN_OVERDUE,
                                     {"loan_id": "L99", "user_id": "U1"}))
        assert self.obs.get_alerts()[0]["loan_id"] == "L99"


class TestLibraryEvent:
    def test_timestamp_auto_set(self):
        e = LibraryEvent(EventType.BOOK_AVAILABLE, {})
        assert e.timestamp is not None

    def test_payload_stored(self):
        e = LibraryEvent(EventType.FINE_ADDED, {"amount": 5.0})
        assert e.payload["amount"] == 5.0
