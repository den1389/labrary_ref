"""tests/unit/test_fine.py — тести моделі Fine."""
import pytest
from src.models.fine import Fine, FineStatus, FineReason


def make_fine(**kwargs):
    defaults = dict(fine_id="F001", user_id="U001", loan_id="L001",
                    amount=10.0, reason=FineReason.OVERDUE)
    defaults.update(kwargs)
    return Fine(**defaults)


class TestFineCreation:
    def test_default_status_pending(self):
        f = make_fine()
        assert f.status == FineStatus.PENDING

    def test_is_pending_true(self):
        f = make_fine()
        assert f.is_pending() is True

    def test_negative_amount_raises(self):
        with pytest.raises(ValueError):
            make_fine(amount=-1.0)

    def test_zero_amount_allowed(self):
        f = make_fine(amount=0.0)
        assert f.amount == 0.0

    def test_fields_stored(self):
        f = make_fine()
        assert f.fine_id == "F001"
        assert f.amount == 10.0
        assert f.reason == FineReason.OVERDUE


class TestFinePay:
    def test_pay_pending_fine(self):
        f = make_fine()
        f.pay()
        assert f.status == FineStatus.PAID

    def test_paid_at_set(self):
        f = make_fine()
        f.pay()
        assert f.paid_at is not None

    def test_pay_already_paid_raises(self):
        f = make_fine()
        f.pay()
        with pytest.raises(ValueError):
            f.pay()

    def test_is_pending_false_after_pay(self):
        f = make_fine()
        f.pay()
        assert not f.is_pending()


class TestFineWaive:
    def test_waive_sets_status(self):
        f = make_fine()
        f.waive("LIB001")
        assert f.status == FineStatus.WAIVED

    def test_waive_sets_waived_by(self):
        f = make_fine()
        f.waive("LIB001")
        assert f.waived_by == "LIB001"

    def test_waive_paid_raises(self):
        f = make_fine()
        f.pay()
        with pytest.raises(ValueError):
            f.waive("LIB001")

    def test_waive_already_waived_raises(self):
        f = make_fine()
        f.waive("LIB001")
        with pytest.raises(ValueError):
            f.waive("LIB001")


class TestFineToDict:
    def test_to_dict_keys(self):
        f = make_fine()
        d = f.to_dict()
        for k in ("fine_id", "user_id", "loan_id", "amount", "reason", "status"):
            assert k in d

    def test_to_dict_reason_string(self):
        f = make_fine()
        assert f.to_dict()["reason"] == "overdue"
