"""tests/unit/test_user.py — модульні тести моделі User."""
import pytest
from src.models.user import User, UserRole, UserStatus


def make_user(**kwargs):
    defaults = dict(user_id="U001", name="Ivan Franko",
                    email="ivan@lnu.edu.ua", role=UserRole.READER)
    defaults.update(kwargs)
    return User(**defaults)


class TestUserCreation:
    def test_default_status_active(self):
        u = make_user()
        assert u.status == UserStatus.ACTIVE

    def test_default_fines_zero(self):
        u = make_user()
        assert u.total_fines == 0.0

    def test_is_active_true(self):
        u = make_user()
        assert u.is_active() is True

    def test_is_blocked_false(self):
        u = make_user()
        assert u.is_blocked() is False

    def test_is_librarian_false_for_reader(self):
        u = make_user(role=UserRole.READER)
        assert u.is_librarian() is False

    def test_is_librarian_true_for_librarian(self):
        u = make_user(role=UserRole.LIBRARIAN)
        assert u.is_librarian() is True

    def test_fields_stored_correctly(self):
        u = make_user()
        assert u.user_id == "U001"
        assert u.name == "Ivan Franko"
        assert u.email == "ivan@lnu.edu.ua"


class TestUserBlock:
    def test_block_changes_status(self):
        u = make_user()
        u.block("Test reason")
        assert u.status == UserStatus.BLOCKED

    def test_block_sets_blocked_at(self):
        u = make_user()
        u.block("reason")
        assert u.blocked_at is not None

    def test_block_sets_reason(self):
        u = make_user()
        u.block("overdue")
        assert u.block_reason == "overdue"

    def test_block_is_blocked_returns_true(self):
        u = make_user()
        u.block("reason")
        assert u.is_blocked() is True

    def test_block_is_active_returns_false(self):
        u = make_user()
        u.block("reason")
        assert u.is_active() is False


class TestUserUnblock:
    def test_unblock_changes_status_to_active(self):
        u = make_user()
        u.block("reason")
        u.unblock()
        assert u.status == UserStatus.ACTIVE

    def test_unblock_clears_reason(self):
        u = make_user()
        u.block("reason")
        u.unblock()
        assert u.block_reason is None

    def test_unblock_clears_blocked_at(self):
        u = make_user()
        u.block("reason")
        u.unblock()
        assert u.blocked_at is None


class TestUserFines:
    def test_add_fine_increases_total(self):
        u = make_user()
        u.add_fine(10.0)
        assert u.total_fines == 10.0

    def test_add_multiple_fines(self):
        u = make_user()
        u.add_fine(10.0)
        u.add_fine(5.0)
        assert u.total_fines == 15.0

    def test_add_fine_negative_raises(self):
        u = make_user()
        with pytest.raises(ValueError):
            u.add_fine(-1.0)

    def test_add_fine_exceeds_threshold_blocks_user(self):
        u = make_user()
        u.add_fine(50.0)
        assert u.is_blocked()

    def test_add_fine_exactly_threshold_blocks(self):
        u = make_user()
        u.add_fine(50.0)
        assert u.is_blocked()

    def test_add_fine_below_threshold_does_not_block(self):
        u = make_user()
        u.add_fine(49.99)
        assert not u.is_blocked()

    def test_pay_fine_decreases_total(self):
        u = make_user()
        u.add_fine(20.0)
        u.pay_fine(10.0)
        assert u.total_fines == 10.0

    def test_pay_fine_zero_raises(self):
        u = make_user()
        u.add_fine(10.0)
        with pytest.raises(ValueError):
            u.pay_fine(0.0)

    def test_pay_fine_negative_raises(self):
        u = make_user()
        u.add_fine(10.0)
        with pytest.raises(ValueError):
            u.pay_fine(-5.0)

    def test_pay_fine_exceeds_total_raises(self):
        u = make_user()
        u.add_fine(10.0)
        with pytest.raises(ValueError):
            u.pay_fine(20.0)

    def test_pay_full_fine_unblocks_user(self):
        u = make_user()
        u.add_fine(60.0)
        assert u.is_blocked()
        u.pay_fine(60.0)
        assert not u.is_blocked()

    def test_pay_partial_fine_still_blocked_if_above_threshold(self):
        u = make_user()
        u.add_fine(60.0)
        u.pay_fine(5.0)
        assert u.is_blocked()


class TestUserToDict:
    def test_to_dict_contains_required_keys(self):
        u = make_user()
        d = u.to_dict()
        for key in ("user_id", "name", "email", "role", "status", "total_fines"):
            assert key in d

    def test_to_dict_role_is_string(self):
        u = make_user()
        assert u.to_dict()["role"] == "reader"

    def test_to_dict_status_is_string(self):
        u = make_user()
        assert u.to_dict()["status"] == "active"

    def test_to_dict_blocked_user(self):
        u = make_user()
        u.block("reason")
        assert u.to_dict()["status"] == "blocked"
