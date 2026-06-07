"""services/fine_strategy.py — патерн Strategy для алгоритмів нарахування штрафів."""
from abc import ABC, abstractmethod
from typing import Optional


class FineCalculationStrategy(ABC):
    """Абстрактна стратегія розрахунку штрафу."""

    @abstractmethod
    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        """Розраховує суму штрафу."""
        ...

    @abstractmethod
    def name(self) -> str:
        """Назва стратегії."""
        ...


class FlatDailyFineStrategy(FineCalculationStrategy):
    """Фіксований штраф за кожен день прострочення."""

    def __init__(self, daily_rate: float = 1.0):
        if daily_rate < 0:
            raise ValueError("Daily rate cannot be negative")
        self._daily_rate = daily_rate

    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        if days_overdue <= 0:
            return 0.0
        return round(days_overdue * self._daily_rate, 2)

    def name(self) -> str:
        return f"FlatDaily(rate={self._daily_rate})"


class ProgressiveFineStrategy(FineCalculationStrategy):
    """Прогресивний штраф — ставка зростає зі збільшенням прострочення."""

    def __init__(self, base_rate: float = 1.0, multiplier: float = 1.5,
                 threshold_days: int = 7):
        if base_rate < 0:
            raise ValueError("Base rate cannot be negative")
        if multiplier < 1.0:
            raise ValueError("Multiplier must be >= 1.0")
        self._base_rate = base_rate
        self._multiplier = multiplier
        self._threshold = threshold_days

    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        if days_overdue <= 0:
            return 0.0
        if days_overdue <= self._threshold:
            total = days_overdue * self._base_rate
        else:
            base = self._threshold * self._base_rate
            extra = (days_overdue - self._threshold) * self._base_rate * self._multiplier
            total = base + extra
        return round(total, 2)

    def name(self) -> str:
        return f"Progressive(base={self._base_rate}, x{self._multiplier}, t={self._threshold})"


class PercentageOfValueFineStrategy(FineCalculationStrategy):
    """Штраф як відсоток від вартості книги за кожен день."""

    def __init__(self, daily_percentage: float = 0.5, max_percentage: float = 100.0):
        if not 0 < daily_percentage <= 100:
            raise ValueError("daily_percentage must be between 0 and 100")
        self._daily_pct = daily_percentage
        self._max_pct = max_percentage

    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        if days_overdue <= 0 or book_value <= 0:
            return 0.0
        pct = min(days_overdue * self._daily_pct, self._max_pct)
        return round(book_value * pct / 100, 2)

    def name(self) -> str:
        return f"Percentage(daily={self._daily_pct}%, max={self._max_pct}%)"


class WeekendExemptFineStrategy(FineCalculationStrategy):
    """Штраф не нараховується у вихідні дні."""

    def __init__(self, daily_rate: float = 2.0):
        self._daily_rate = daily_rate

    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        if days_overdue <= 0:
            return 0.0
        full_weeks = days_overdue // 7
        remaining = days_overdue % 7
        # У кожному тижні 5 робочих днів
        working_days = full_weeks * 5 + min(remaining, 5)
        return round(working_days * self._daily_rate, 2)

    def name(self) -> str:
        return f"WeekendExempt(rate={self._daily_rate})"


class LostBookFineStrategy(FineCalculationStrategy):
    """Штраф за загублену книгу — повна вартість + фіксований збір."""

    def __init__(self, processing_fee: float = 10.0):
        self._fee = processing_fee

    def calculate(self, days_overdue: int, book_value: float = 0.0) -> float:
        return round(book_value + self._fee, 2)

    def name(self) -> str:
        return f"LostBook(fee={self._fee})"
