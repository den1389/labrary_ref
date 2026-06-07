"""tests/unit/test_helpers.py — тести утиліт."""
import pytest
from src.utils.helpers import generate_id, validate_email, validate_isbn


class TestGenerateId:
    def test_returns_string(self):
        assert isinstance(generate_id(), str)

    def test_with_prefix(self):
        uid = generate_id("B")
        assert uid.startswith("B")

    def test_unique_ids(self):
        ids = {generate_id() for _ in range(100)}
        assert len(ids) == 100

    def test_without_prefix(self):
        uid = generate_id()
        assert len(uid) == 12

    def test_with_prefix_longer(self):
        uid = generate_id("BOOK")
        assert uid.startswith("BOOK")


class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("user@example.com") is True

    def test_no_at_invalid(self):
        assert validate_email("userexample.com") is False

    def test_no_dot_invalid(self):
        assert validate_email("user@examplecom") is False

    def test_valid_edu_email(self):
        assert validate_email("student@lnu.edu.ua") is True

    def test_empty_string_invalid(self):
        assert validate_email("") is False


class TestValidateIsbn:
    def test_valid_isbn13(self):
        assert validate_isbn("9781234567890") is True

    def test_valid_isbn10(self):
        assert validate_isbn("1234567890") is True

    def test_isbn_with_dashes(self):
        assert validate_isbn("978-1-23456-789-0") is True

    def test_too_short_invalid(self):
        assert validate_isbn("123") is False

    def test_too_long_invalid(self):
        assert validate_isbn("12345678901234") is False


"""tests/unit/test_reservation.py — тести моделі Reservation."""


from src.models.reservation import Reservation, ReservationStatus, ReservationPriority
from datetime import datetime, timedelta


def make_res(**kwargs):
    defaults = dict(reservation_id="R001", book_id="B001",
                    user_id="U001", priority=ReservationPriority.NORMAL)
    defaults.update(kwargs)
    return Reservation(**defaults)


class TestReservationCreation:
    def test_default_status_pending(self):
        r = make_res()
        assert r.status == ReservationStatus.PENDING

    def test_expires_at_auto_set(self):
        r = make_res()
        assert r.expires_at is not None

    def test_is_pending_true(self):
        r = make_res()
        assert r.is_pending() is True

    def test_priority_stored(self):
        r = make_res(priority=ReservationPriority.URGENT)
        assert r.priority == ReservationPriority.URGENT

    def test_priority_value_urgent_highest(self):
        r = make_res(priority=ReservationPriority.URGENT)
        assert r.priority_value() == 3


class TestReservationMarkReady:
    def test_mark_ready_changes_status(self):
        r = make_res()
        r.mark_ready()
        assert r.status == ReservationStatus.READY

    def test_mark_ready_sets_notified_at(self):
        r = make_res()
        r.mark_ready()
        assert r.notified_at is not None

    def test_mark_ready_non_pending_raises(self):
        r = make_res()
        r.mark_ready()
        with pytest.raises(ValueError):
            r.mark_ready()

    def test_is_ready_true(self):
        r = make_res()
        r.mark_ready()
        assert r.is_ready() is True


class TestReservationFulfil:
    def test_fulfil_ready_reservation(self):
        r = make_res()
        r.mark_ready()
        r.fulfil()
        assert r.status == ReservationStatus.FULFILLED

    def test_fulfil_pending_raises(self):
        r = make_res()
        with pytest.raises(ValueError):
            r.fulfil()


class TestReservationCancel:
    def test_cancel_pending(self):
        r = make_res()
        r.cancel()
        assert r.status == ReservationStatus.CANCELLED

    def test_cancel_already_cancelled_raises(self):
        r = make_res()
        r.cancel()
        with pytest.raises(ValueError):
            r.cancel()

    def test_cancel_fulfilled_raises(self):
        r = make_res()
        r.mark_ready()
        r.fulfil()
        with pytest.raises(ValueError):
            r.cancel()


class TestReservationExpire:
    def test_expire_pending_reservation(self):
        r = make_res()
        r.expire()
        assert r.status == ReservationStatus.EXPIRED

    def test_is_expired_after_expiry_date(self):
        r = make_res()
        r.expires_at = datetime.utcnow() - timedelta(days=1)
        assert r.is_expired() is True

    def test_is_expired_false_for_future(self):
        r = make_res()
        assert r.is_expired() is False


class TestReservationToDict:
    def test_to_dict_keys(self):
        r = make_res()
        d = r.to_dict()
        for k in ("reservation_id", "book_id", "user_id", "priority", "status"):
            assert k in d

    def test_to_dict_status_string(self):
        r = make_res()
        assert r.to_dict()["status"] == "pending"
