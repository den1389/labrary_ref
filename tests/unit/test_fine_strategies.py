"""tests/unit/test_fine_strategies.py — тести патерну Strategy."""
import pytest
from src.services.fine_strategy import (
    FlatDailyFineStrategy, ProgressiveFineStrategy,
    PercentageOfValueFineStrategy, WeekendExemptFineStrategy,
    LostBookFineStrategy,
)


class TestFlatDailyFineStrategy:
    def setup_method(self):
        self.s = FlatDailyFineStrategy(daily_rate=1.0)

    def test_zero_days_returns_zero(self):
        assert self.s.calculate(0) == 0.0

    def test_negative_days_returns_zero(self):
        assert self.s.calculate(-5) == 0.0

    def test_one_day_equals_rate(self):
        assert self.s.calculate(1) == 1.0

    def test_seven_days(self):
        assert self.s.calculate(7) == 7.0

    def test_custom_rate(self):
        s = FlatDailyFineStrategy(daily_rate=2.5)
        assert s.calculate(4) == 10.0

    def test_negative_rate_raises(self):
        with pytest.raises(ValueError):
            FlatDailyFineStrategy(daily_rate=-1.0)

    def test_name_contains_rate(self):
        assert "1.0" in self.s.name()

    def test_book_value_ignored(self):
        assert self.s.calculate(5, book_value=100.0) == 5.0

    def test_large_overdue(self):
        assert self.s.calculate(100) == 100.0


class TestProgressiveFineStrategy:
    def setup_method(self):
        self.s = ProgressiveFineStrategy(base_rate=1.0, multiplier=2.0, threshold_days=7)

    def test_zero_days_returns_zero(self):
        assert self.s.calculate(0) == 0.0

    def test_below_threshold(self):
        assert self.s.calculate(3) == 3.0

    def test_at_threshold(self):
        assert self.s.calculate(7) == 7.0

    def test_above_threshold_uses_multiplier(self):
        # 7 days base + 3 days * 2.0 = 7 + 6 = 13
        assert self.s.calculate(10) == 13.0

    def test_negative_rate_raises(self):
        with pytest.raises(ValueError):
            ProgressiveFineStrategy(base_rate=-1.0)

    def test_multiplier_below_one_raises(self):
        with pytest.raises(ValueError):
            ProgressiveFineStrategy(multiplier=0.5)

    def test_name_not_empty(self):
        assert len(self.s.name()) > 0

    def test_negative_days_returns_zero(self):
        assert self.s.calculate(-1) == 0.0


class TestPercentageOfValueFineStrategy:
    def setup_method(self):
        self.s = PercentageOfValueFineStrategy(daily_percentage=1.0, max_percentage=50.0)

    def test_zero_days_returns_zero(self):
        assert self.s.calculate(0, book_value=100.0) == 0.0

    def test_zero_book_value_returns_zero(self):
        assert self.s.calculate(5, book_value=0.0) == 0.0

    def test_correct_percentage(self):
        # 1% per day * 5 days = 5% of 100 = 5.0
        assert self.s.calculate(5, book_value=100.0) == 5.0

    def test_max_percentage_cap(self):
        # 1% * 100 days = 100% > max 50% → 50% of 100 = 50.0
        assert self.s.calculate(100, book_value=100.0) == 50.0

    def test_invalid_percentage_raises(self):
        with pytest.raises(ValueError):
            PercentageOfValueFineStrategy(daily_percentage=0.0)

    def test_invalid_percentage_over_100_raises(self):
        with pytest.raises(ValueError):
            PercentageOfValueFineStrategy(daily_percentage=101.0)

    def test_name_not_empty(self):
        assert len(self.s.name()) > 0


class TestWeekendExemptFineStrategy:
    def setup_method(self):
        self.s = WeekendExemptFineStrategy(daily_rate=2.0)

    def test_zero_days_returns_zero(self):
        assert self.s.calculate(0) == 0.0

    def test_negative_days_returns_zero(self):
        assert self.s.calculate(-1) == 0.0

    def test_five_days_no_weekend(self):
        # 5 working days = 5 * 2.0 = 10.0
        assert self.s.calculate(5) == 10.0

    def test_seven_days_includes_weekend(self):
        # 1 full week = 5 working * 2.0 = 10.0
        assert self.s.calculate(7) == 10.0

    def test_ten_days(self):
        # 7 days (5 working) + 3 more working = 8 working * 2.0 = 16.0
        assert self.s.calculate(10) == 16.0

    def test_name_contains_rate(self):
        assert "2.0" in self.s.name()


class TestLostBookFineStrategy:
    def setup_method(self):
        self.s = LostBookFineStrategy(processing_fee=10.0)

    def test_returns_book_value_plus_fee(self):
        assert self.s.calculate(0, book_value=50.0) == 60.0

    def test_zero_book_value(self):
        assert self.s.calculate(0, book_value=0.0) == 10.0

    def test_days_overdue_ignored(self):
        r1 = self.s.calculate(1, book_value=50.0)
        r2 = self.s.calculate(100, book_value=50.0)
        assert r1 == r2

    def test_name_contains_fee(self):
        assert "10.0" in self.s.name()
