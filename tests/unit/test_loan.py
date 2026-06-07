"""tests/unit/test_loan.py — модульні тести моделі Loan."""
import pytest
from datetime import datetime, timedelta
from src.models.loan import Loan, LoanStatus


def make_loan(days_offset=14, **kwargs):
    defaults = dict(
        loan_id="L001", book_id="B001", user_id="U001",
        due_date=datetime.utcnow() + timedelta(days=days_offset),
    )
    defaults.update(kwargs)
    return Loan(**defaults)


def overdue_loan():
    return make_loan(days_offset=-3)


class TestLoanCreation:
    def test_default_status_active(self):
        loan = make_loan()
        assert loan.status == LoanStatus.ACTIVE

    def test_create_classmethod(self):
        loan = Loan.create("L001", "B001", "U001", loan_days=14)
        assert loan.loan_id == "L001"
        assert loan.status == LoanStatus.ACTIVE

    def test_is_active_true(self):
        loan = make_loan()
        assert loan.is_active() is True

    def test_fields_stored(self):
        loan = make_loan()
        assert loan.book_id == "B001"
        assert loan.user_id == "U001"

    def test_fine_amount_default_zero(self):
        loan = make_loan()
        assert loan.fine_amount == 0.0


class TestLoanOverdue:
    def test_not_overdue_for_future_due(self):
        loan = make_loan(days_offset=5)
        assert loan.is_overdue() is False

    def test_is_overdue_for_past_due(self):
        loan = overdue_loan()
        assert loan.is_overdue() is True

    def test_days_overdue_positive_for_late(self):
        loan = overdue_loan()
        assert loan.days_overdue() >= 2

    def test_days_overdue_zero_for_on_time(self):
        loan = make_loan(days_offset=5)
        assert loan.days_overdue() == 0

    def test_days_remaining_positive_for_active(self):
        loan = make_loan(days_offset=5)
        assert loan.days_remaining() > 0

    def test_days_remaining_zero_for_overdue(self):
        loan = overdue_loan()
        assert loan.days_remaining() == 0


class TestLoanReturn:
    def test_return_active_loan(self):
        loan = make_loan()
        loan.return_book()
        assert loan.status == LoanStatus.RETURNED

    def test_returned_at_set_on_return(self):
        loan = make_loan()
        loan.return_book()
        assert loan.returned_at is not None

    def test_return_non_active_raises(self):
        loan = make_loan()
        loan.return_book()
        with pytest.raises(ValueError):
            loan.return_book()

    def test_is_active_false_after_return(self):
        loan = make_loan()
        loan.return_book()
        assert not loan.is_active()


class TestLoanMarkOverdue:
    def test_mark_overdue_changes_status(self):
        loan = overdue_loan()
        loan.mark_overdue()
        assert loan.status == LoanStatus.OVERDUE

    def test_mark_overdue_not_triggered_for_future(self):
        loan = make_loan(days_offset=5)
        loan.mark_overdue()
        assert loan.status == LoanStatus.ACTIVE


class TestLoanMarkLost:
    def test_mark_lost_changes_status(self):
        loan = make_loan()
        loan.mark_lost()
        assert loan.status == LoanStatus.LOST


class TestLoanToDict:
    def test_to_dict_keys(self):
        loan = make_loan()
        d = loan.to_dict()
        for k in ("loan_id", "book_id", "user_id", "status", "fine_amount"):
            assert k in d

    def test_to_dict_status_string(self):
        loan = make_loan()
        assert loan.to_dict()["status"] == "active"
