"""tests/unit/test_repositories.py — тести In-Memory репозиторіїв."""
import pytest
from src.models import Book, BookStatus, User, UserRole, Loan, Reservation, Fine, FineReason
from src.storage.in_memory import (
    InMemoryBookRepository, InMemoryUserRepository,
    InMemoryLoanRepository, InMemoryReservationRepository,
    InMemoryFineRepository,
)
from datetime import datetime, timedelta


def make_book(bid="B001"):
    return Book(book_id=bid, title="Title", author="Author",
                isbn=f"978{bid}", year=2020, genre="Fiction")


def make_user(uid="U001"):
    return User(user_id=uid, name="Name", email=f"{uid}@test.com")


def make_loan(lid="L001", uid="U001", bid="B001", days=14):
    return Loan(loan_id=lid, book_id=bid, user_id=uid,
                due_date=datetime.utcnow() + timedelta(days=days))


def make_reservation(rid="R001", uid="U001", bid="B001"):
    from src.models import ReservationPriority
    return Reservation(reservation_id=rid, book_id=bid, user_id=uid)


def make_fine(fid="F001", uid="U001", lid="L001"):
    return Fine(fine_id=fid, user_id=uid, loan_id=lid,
                amount=10.0, reason=FineReason.OVERDUE)


class TestInMemoryBookRepository:
    def setup_method(self):
        self.repo = InMemoryBookRepository()

    def test_add_and_get(self):
        b = make_book()
        self.repo.add(b)
        assert self.repo.get_by_id("B001") is b

    def test_add_duplicate_raises(self):
        self.repo.add(make_book("B001"))
        with pytest.raises(ValueError):
            self.repo.add(make_book("B001"))

    def test_get_nonexistent_returns_none(self):
        assert self.repo.get_by_id("NONE") is None

    def test_get_all_returns_list(self):
        self.repo.add(make_book("B001"))
        self.repo.add(make_book("B002"))
        assert len(self.repo.get_all()) == 2

    def test_update_book(self):
        b = make_book()
        self.repo.add(b)
        b.title = "Updated"
        self.repo.update(b)
        assert self.repo.get_by_id("B001").title == "Updated"

    def test_update_nonexistent_raises(self):
        with pytest.raises(ValueError):
            self.repo.update(make_book("NONE"))

    def test_delete_existing(self):
        self.repo.add(make_book())
        assert self.repo.delete("B001") is True
        assert self.repo.get_by_id("B001") is None

    def test_delete_nonexistent_returns_false(self):
        assert self.repo.delete("NONE") is False

    def test_find_by_isbn(self):
        b = make_book()
        self.repo.add(b)
        found = self.repo.find_by_isbn(b.isbn)
        assert found is b

    def test_find_available(self):
        b1 = make_book("B001")
        b2 = make_book("B002")
        b2.status = BookStatus.BORROWED
        self.repo.add(b1); self.repo.add(b2)
        avail = self.repo.find_available()
        assert len(avail) == 1

    def test_find_by_author(self):
        b = make_book()
        self.repo.add(b)
        found = self.repo.find_by_author("Author")
        assert b in found

    def test_count(self):
        self.repo.add(make_book("B001"))
        self.repo.add(make_book("B002"))
        assert self.repo.count() == 2

    def test_clear(self):
        self.repo.add(make_book())
        self.repo.clear()
        assert self.repo.count() == 0


class TestInMemoryUserRepository:
    def setup_method(self):
        self.repo = InMemoryUserRepository()

    def test_add_and_get(self):
        u = make_user()
        self.repo.add(u)
        assert self.repo.get_by_id("U001") is u

    def test_add_duplicate_raises(self):
        self.repo.add(make_user())
        with pytest.raises(ValueError):
            self.repo.add(make_user())

    def test_find_by_email(self):
        u = make_user()
        self.repo.add(u)
        found = self.repo.find_by_email(u.email)
        assert found is u

    def test_find_by_email_not_found(self):
        assert self.repo.find_by_email("no@no.com") is None

    def test_delete_existing(self):
        self.repo.add(make_user())
        assert self.repo.delete("U001") is True

    def test_delete_nonexistent_returns_false(self):
        assert self.repo.delete("NONE") is False

    def test_get_all(self):
        self.repo.add(make_user("U001"))
        self.repo.add(make_user("U002"))
        assert len(self.repo.get_all()) == 2

    def test_update_user(self):
        u = make_user()
        self.repo.add(u)
        u.name = "Changed"
        self.repo.update(u)
        assert self.repo.get_by_id("U001").name == "Changed"

    def test_clear(self):
        self.repo.add(make_user())
        self.repo.clear()
        assert self.repo.count() == 0


class TestInMemoryLoanRepository:
    def setup_method(self):
        self.repo = InMemoryLoanRepository()

    def test_add_and_get(self):
        loan = make_loan()
        self.repo.add(loan)
        assert self.repo.get_by_id("L001") is loan

    def test_find_by_user(self):
        self.repo.add(make_loan("L001", "U001"))
        self.repo.add(make_loan("L002", "U002"))
        assert len(self.repo.find_by_user("U001")) == 1

    def test_find_active_by_user(self):
        loan = make_loan()
        self.repo.add(loan)
        assert len(self.repo.find_active_by_user("U001")) == 1

    def test_find_overdue(self):
        overdue = make_loan("L001", days=-5)
        active = make_loan("L002", days=10)
        self.repo.add(overdue); self.repo.add(active)
        assert len(self.repo.find_overdue()) == 1

    def test_find_by_book(self):
        self.repo.add(make_loan("L001", bid="B001"))
        self.repo.add(make_loan("L002", bid="B002"))
        assert len(self.repo.find_by_book("B001")) == 1

    def test_clear(self):
        self.repo.add(make_loan())
        self.repo.clear()
        assert self.repo.count() == 0


class TestInMemoryReservationRepository:
    def setup_method(self):
        self.repo = InMemoryReservationRepository()

    def test_add_and_get(self):
        r = make_reservation()
        self.repo.add(r)
        assert self.repo.get_by_id("R001") is r

    def test_find_pending_by_book(self):
        r = make_reservation()
        self.repo.add(r)
        pending = self.repo.find_pending_by_book("B001")
        assert len(pending) == 1

    def test_find_by_user(self):
        self.repo.add(make_reservation("R001", "U001"))
        self.repo.add(make_reservation("R002", "U002"))
        assert len(self.repo.find_by_user("U001")) == 1

    def test_pending_sorted_by_priority(self):
        from src.models import ReservationPriority
        r_normal = Reservation("R1", "B001", "U001", ReservationPriority.NORMAL)
        r_urgent = Reservation("R2", "B001", "U002", ReservationPriority.URGENT)
        self.repo.add(r_normal)
        self.repo.add(r_urgent)
        pending = self.repo.find_pending_by_book("B001")
        assert pending[0].priority == ReservationPriority.URGENT

    def test_clear(self):
        self.repo.add(make_reservation())
        self.repo.clear()
        assert self.repo.count() == 0


class TestInMemoryFineRepository:
    def setup_method(self):
        self.repo = InMemoryFineRepository()

    def test_add_and_get(self):
        f = make_fine()
        self.repo.add(f)
        assert self.repo.get_by_id("F001") is f

    def test_find_pending_by_user(self):
        f = make_fine()
        self.repo.add(f)
        pending = self.repo.find_pending_by_user("U001")
        assert len(pending) == 1

    def test_total_pending_by_user(self):
        self.repo.add(Fine("F1", "U001", "L1", 10.0, FineReason.OVERDUE))
        self.repo.add(Fine("F2", "U001", "L2", 15.0, FineReason.OVERDUE))
        assert self.repo.total_pending_by_user("U001") == 25.0

    def test_clear(self):
        self.repo.add(make_fine())
        self.repo.clear()
        assert self.repo.count() == 0
