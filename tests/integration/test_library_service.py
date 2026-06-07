"""tests/integration/test_library_service.py — інтеграційні тести LibraryService."""
import pytest
from src.services.library_service import LibraryService
from src.services.fine_strategy import (
    FlatDailyFineStrategy, ProgressiveFineStrategy,
    PercentageOfValueFineStrategy, LostBookFineStrategy,
)
from src.services.observer import EventBus, AuditLogObserver, EventType
from src.models import UserRole, ReservationPriority, BookStatus


@pytest.fixture
def svc():
    return LibraryService()


@pytest.fixture
def svc_with_audit():
    bus = EventBus()
    audit = AuditLogObserver()
    bus.subscribe(audit)
    s = LibraryService(event_bus=bus)
    return s, audit


def add_book(svc, title="Kobzar", isbn="9781111111111"):
    return svc.add_book(title, "Shevchenko", isbn, 1840, "Poetry")


def register_reader(svc, name="Ivan", email=None):
    email = email or f"{name.lower()}@test.com"
    return svc.register_user(name, email, UserRole.READER)


def register_librarian(svc):
    return svc.register_user("Lib", "lib@test.com", UserRole.LIBRARIAN)


class TestBookManagement:
    def test_add_book(self, svc):
        b = add_book(svc)
        assert b.book_id is not None
        assert b.title == "Kobzar"

    def test_add_duplicate_isbn_raises(self, svc):
        add_book(svc)
        with pytest.raises(ValueError):
            add_book(svc)

    def test_get_book_not_found_raises(self, svc):
        with pytest.raises(ValueError):
            svc.get_book("NONE")

    def test_get_all_books(self, svc):
        add_book(svc, "B1", "9780000000001")
        add_book(svc, "B2", "9780000000002")
        assert len(svc.get_all_books()) == 2

    def test_get_available_books(self, svc):
        book = add_book(svc)
        reader = register_reader(svc)
        svc.borrow_book(reader.user_id, book.book_id)
        assert len(svc.get_available_books()) == 0

    def test_remove_available_book(self, svc):
        b = add_book(svc)
        assert svc.remove_book(b.book_id) is True

    def test_remove_borrowed_book_raises(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        svc.borrow_book(r.user_id, b.book_id)
        with pytest.raises(ValueError):
            svc.remove_book(b.book_id)

    def test_search_by_author(self, svc):
        add_book(svc)
        results = svc.search_books_by_author("Shevchenko")
        assert len(results) == 1


class TestUserManagement:
    def test_register_user(self, svc):
        u = register_reader(svc)
        assert u.user_id is not None

    def test_register_duplicate_email_raises(self, svc):
        register_reader(svc, email="dup@test.com")
        with pytest.raises(ValueError):
            svc.register_user("Another", "dup@test.com")

    def test_get_user_not_found_raises(self, svc):
        with pytest.raises(ValueError):
            svc.get_user("NONE")

    def test_block_user(self, svc):
        u = register_reader(svc)
        svc.block_user(u.user_id, "manual")
        assert svc.get_user(u.user_id).is_blocked()

    def test_unblock_user(self, svc):
        u = register_reader(svc)
        svc.block_user(u.user_id, "reason")
        svc.unblock_user(u.user_id)
        assert svc.get_user(u.user_id).is_active()

    def test_unblock_non_blocked_raises(self, svc):
        u = register_reader(svc)
        with pytest.raises(ValueError):
            svc.unblock_user(u.user_id)


class TestBorrowBook:
    def test_borrow_available_book(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        assert loan.loan_id is not None
        assert svc.get_book(b.book_id).status == BookStatus.BORROWED

    def test_borrow_unavailable_book_raises(self, svc):
        b = add_book(svc)
        r1 = register_reader(svc, "R1", "r1@t.com")
        r2 = register_reader(svc, "R2", "r2@t.com")
        svc.borrow_book(r1.user_id, b.book_id)
        with pytest.raises(ValueError):
            svc.borrow_book(r2.user_id, b.book_id)

    def test_blocked_user_cannot_borrow(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        svc.block_user(r.user_id, "manual")
        with pytest.raises(PermissionError):
            svc.borrow_book(r.user_id, b.book_id)

    def test_user_max_loans_exceeded_raises(self, svc):
        reader = register_reader(svc)
        for i in range(5):
            b = add_book(svc, f"B{i}", f"978000000000{i}")
            svc.borrow_book(reader.user_id, b.book_id)
        extra = add_book(svc, "Extra", "9780000000099")
        with pytest.raises(ValueError, match="maximum"):
            svc.borrow_book(reader.user_id, extra.book_id)

    def test_borrow_nonexistent_user_raises(self, svc):
        b = add_book(svc)
        with pytest.raises(ValueError):
            svc.borrow_book("NONE", b.book_id)

    def test_borrow_nonexistent_book_raises(self, svc):
        r = register_reader(svc)
        with pytest.raises(ValueError):
            svc.borrow_book(r.user_id, "NONE")

    def test_borrow_emits_event(self, svc_with_audit):
        svc, audit = svc_with_audit
        b = add_book(svc)
        r = register_reader(svc)
        svc.borrow_book(r.user_id, b.book_id)
        events = audit.get_by_type(EventType.BOOK_BORROWED)
        assert len(events) == 1


class TestReturnBook:
    def test_return_on_time_no_fine(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        returned_loan, fine = svc.return_book(loan.loan_id)
        assert fine is None
        assert svc.get_book(b.book_id).is_available()

    def test_return_overdue_creates_fine(self, svc):
        from datetime import timedelta
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date = loan.due_date - timedelta(days=20)
        from src.storage.in_memory import InMemoryLoanRepository
        svc._loans.update(loan)
        _, fine = svc.return_book(loan.loan_id)
        assert fine is not None
        assert fine.amount > 0

    def test_return_nonexistent_loan_raises(self, svc):
        with pytest.raises(ValueError):
            svc.return_book("NONE")

    def test_return_already_returned_raises(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        svc.return_book(loan.loan_id)
        with pytest.raises(ValueError):
            svc.return_book(loan.loan_id)

    def test_return_notifies_next_reservation(self, svc):
        b = add_book(svc)
        r1 = register_reader(svc, "R1", "r1@t.com")
        r2 = register_reader(svc, "R2", "r2@t.com")
        loan = svc.borrow_book(r1.user_id, b.book_id)
        svc.reserve_book(r2.user_id, b.book_id)
        svc.return_book(loan.loan_id)
        queue = svc.get_reservation_queue(b.book_id)
        assert len(queue) == 0


class TestReservation:
    def test_reserve_book(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        svc.borrow_book(r.user_id, b.book_id)
        r2 = register_reader(svc, "R2", "r2@t.com")
        res = svc.reserve_book(r2.user_id, b.book_id)
        assert res.reservation_id is not None

    def test_blocked_user_cannot_reserve(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        svc.block_user(r.user_id)
        with pytest.raises(PermissionError):
            svc.reserve_book(r.user_id, b.book_id)

    def test_duplicate_reservation_raises(self, svc):
        b = add_book(svc)
        r1 = register_reader(svc, "R1", "r1@t.com")
        r2 = register_reader(svc, "R2", "r2@t.com")
        svc.borrow_book(r1.user_id, b.book_id)
        svc.reserve_book(r2.user_id, b.book_id)
        with pytest.raises(ValueError):
            svc.reserve_book(r2.user_id, b.book_id)

    def test_cancel_reservation(self, svc):
        b = add_book(svc)
        r1 = register_reader(svc, "R1", "r1@t.com")
        r2 = register_reader(svc, "R2", "r2@t.com")
        svc.borrow_book(r1.user_id, b.book_id)
        res = svc.reserve_book(r2.user_id, b.book_id)
        svc.cancel_reservation(res.reservation_id)
        assert len(svc.get_reservation_queue(b.book_id)) == 0

    def test_reservation_priority_queue_order(self, svc):
        b = add_book(svc)
        r1 = register_reader(svc, "R1", "r1@t.com")
        r2 = register_reader(svc, "R2", "r2@t.com")
        r3 = register_reader(svc, "R3", "r3@t.com")
        svc.borrow_book(r1.user_id, b.book_id)
        svc.reserve_book(r2.user_id, b.book_id, ReservationPriority.NORMAL)
        svc.reserve_book(r3.user_id, b.book_id, ReservationPriority.URGENT)
        queue = svc.get_reservation_queue(b.book_id)
        assert queue[0].user_id == r3.user_id


class TestFineManagement:
    def test_pay_fine(self, svc):
        from datetime import timedelta
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date -= timedelta(days=20)
        svc._loans.update(loan)
        _, fine = svc.return_book(loan.loan_id)
        svc.pay_fine(fine.fine_id)
        paid = svc._fines.get_by_id(fine.fine_id)
        assert not paid.is_pending()

    def test_waive_fine_by_librarian(self, svc):
        from datetime import timedelta
        b = add_book(svc)
        r = register_reader(svc)
        lib = register_librarian(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date -= timedelta(days=20)
        svc._loans.update(loan)
        _, fine = svc.return_book(loan.loan_id)
        svc.waive_fine(fine.fine_id, lib.user_id)
        waived = svc._fines.get_by_id(fine.fine_id)
        assert not waived.is_pending()

    def test_waive_fine_by_reader_raises(self, svc):
        from datetime import timedelta
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date -= timedelta(days=20)
        svc._loans.update(loan)
        _, fine = svc.return_book(loan.loan_id)
        with pytest.raises(PermissionError):
            svc.waive_fine(fine.fine_id, r.user_id)

    def test_pay_nonexistent_fine_raises(self, svc):
        with pytest.raises(ValueError):
            svc.pay_fine("NONE")

    def test_get_user_fines(self, svc):
        from datetime import timedelta
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date -= timedelta(days=20)
        svc._loans.update(loan)
        svc.return_book(loan.loan_id)
        fines = svc.get_user_fines(r.user_id)
        assert len(fines) == 1


class TestFineStrategies:
    def test_progressive_strategy_applied(self):
        from datetime import timedelta, datetime
        strategy = ProgressiveFineStrategy(base_rate=1.0, multiplier=2.0, threshold_days=7)
        svc = LibraryService(fine_strategy=strategy)
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date = datetime.utcnow() - timedelta(days=10)
        svc._loans.update(loan)
        days = loan.days_overdue()
        _, fine = svc.return_book(loan.loan_id)
        assert fine is not None
        assert fine.amount == strategy.calculate(days)

    def test_set_strategy_changes_calculation(self):
        from datetime import timedelta, datetime
        svc = LibraryService(fine_strategy=FlatDailyFineStrategy(daily_rate=5.0))
        b = add_book(svc)
        r = register_reader(svc)
        loan = svc.borrow_book(r.user_id, b.book_id)
        loan.due_date = datetime.utcnow() - timedelta(days=3)
        svc._loans.update(loan)
        _, fine = svc.return_book(loan.loan_id)
        assert fine is not None
        assert fine.amount > 0


class TestStats:
    def test_stats_structure(self, svc):
        stats = svc.get_stats()
        for k in ("total_books", "available_books", "total_users",
                  "active_loans", "overdue_loans", "total_fines"):
            assert k in stats

    def test_stats_after_borrow(self, svc):
        b = add_book(svc)
        r = register_reader(svc)
        svc.borrow_book(r.user_id, b.book_id)
        stats = svc.get_stats()
        assert stats["active_loans"] == 1
        assert stats["available_books"] == 0
