"""services/library_service.py — головний сервіс бібліотеки."""
from typing import List, Optional, Tuple
from datetime import datetime

from src.models import (
    Book, BookStatus, User, UserRole, UserStatus,
    Loan, LoanStatus, Reservation, ReservationStatus,
    ReservationPriority, Fine, FineStatus, FineReason,
)
from src.storage.in_memory import (
    InMemoryBookRepository, InMemoryUserRepository,
    InMemoryLoanRepository, InMemoryReservationRepository,
    InMemoryFineRepository,
)
from src.storage.interfaces import (
    IBookRepository, IUserRepository, ILoanRepository,
    IReservationRepository, IFineRepository,
)
from src.services.fine_strategy import FineCalculationStrategy, FlatDailyFineStrategy
from src.services.observer import EventBus, LibraryEvent, EventType
from src.utils.helpers import generate_id


class LibraryService:
    """Головний сервіс бібліотеки — оркеструє всі операції."""

    def __init__(
        self,
        book_repo: IBookRepository = None,
        user_repo: IUserRepository = None,
        loan_repo: ILoanRepository = None,
        reservation_repo: IReservationRepository = None,
        fine_repo: IFineRepository = None,
        fine_strategy: FineCalculationStrategy = None,
        event_bus: EventBus = None,
    ):
        self._books = book_repo or InMemoryBookRepository()
        self._users = user_repo or InMemoryUserRepository()
        self._loans = loan_repo or InMemoryLoanRepository()
        self._reservations = reservation_repo or InMemoryReservationRepository()
        self._fines = fine_repo or InMemoryFineRepository()
        self._fine_strategy = fine_strategy or FlatDailyFineStrategy(daily_rate=1.0)
        self._bus = event_bus or EventBus()

    # ── Налаштування ────────────────────────────────────────────────────────

    def set_fine_strategy(self, strategy: FineCalculationStrategy) -> None:
        self._fine_strategy = strategy

    def get_event_bus(self) -> EventBus:
        return self._bus

    # ── Книги ────────────────────────────────────────────────────────────────

    def add_book(self, title: str, author: str, isbn: str,
                 year: int, genre: str) -> Book:
        existing = self._books.find_by_isbn(isbn)
        if existing:
            raise ValueError(f"Book with ISBN {isbn} already exists")
        book = Book(
            book_id=generate_id("B"),
            title=title, author=author,
            isbn=isbn, year=year, genre=genre,
        )
        return self._books.add(book)

    def get_book(self, book_id: str) -> Book:
        book = self._books.get_by_id(book_id)
        if not book:
            raise ValueError(f"Book {book_id} not found")
        return book

    def get_all_books(self) -> List[Book]:
        return self._books.get_all()

    def get_available_books(self) -> List[Book]:
        return self._books.find_available()

    def search_books_by_author(self, author: str) -> List[Book]:
        return self._books.find_by_author(author)

    def remove_book(self, book_id: str) -> bool:
        book = self.get_book(book_id)
        if not book.is_available():
            raise ValueError(f"Cannot remove book with status={book.status.value}")
        return self._books.delete(book_id)

    # ── Користувачі ──────────────────────────────────────────────────────────

    def register_user(self, name: str, email: str,
                      role: UserRole = UserRole.READER) -> User:
        if self._users.find_by_email(email):
            raise ValueError(f"User with email {email} already exists")
        user = User(user_id=generate_id("U"), name=name, email=email, role=role)
        return self._users.add(user)

    def get_user(self, user_id: str) -> User:
        user = self._users.get_by_id(user_id)
        if not user:
            raise ValueError(f"User {user_id} not found")
        return user

    def get_all_users(self) -> List[User]:
        return self._users.get_all()

    def block_user(self, user_id: str, reason: str = "Manual block") -> User:
        user = self.get_user(user_id)
        user.block(reason)
        self._users.update(user)
        self._bus.notify(LibraryEvent(
            EventType.USER_BLOCKED,
            {"user_id": user_id, "reason": reason}
        ))
        return user

    def unblock_user(self, user_id: str) -> User:
        user = self.get_user(user_id)
        if not user.is_blocked():
            raise ValueError(f"User {user_id} is not blocked")
        user.unblock()
        self._users.update(user)
        self._bus.notify(LibraryEvent(EventType.USER_UNBLOCKED, {"user_id": user_id}))
        return user

    # ── Видача книг ───────────────────────────────────────────────────────────

    def borrow_book(self, user_id: str, book_id: str,
                    loan_days: int = 14) -> Loan:
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if user.is_blocked():
            raise PermissionError(f"User {user_id} is blocked: {user.block_reason}")

        active_loans = self._loans.find_active_by_user(user_id)
        if len(active_loans) >= user.MAX_ACTIVE_LOANS:
            raise ValueError(f"User {user_id} has reached maximum active loans ({user.MAX_ACTIVE_LOANS})")

        if not book.is_available():
            raise ValueError(f"Book {book_id} is not available (status={book.status.value})")

        book.borrow()
        self._books.update(book)

        loan = Loan.create(
            loan_id=generate_id("L"),
            book_id=book_id,
            user_id=user_id,
            loan_days=loan_days,
        )
        self._loans.add(loan)

        self._bus.notify(LibraryEvent(
            EventType.BOOK_BORROWED,
            {"book_id": book_id, "user_id": user_id, "loan_id": loan.loan_id}
        ))
        return loan

    def return_book(self, loan_id: str) -> Tuple[Loan, Optional[Fine]]:
        loan = self._loans.get_by_id(loan_id)
        if not loan:
            raise ValueError(f"Loan {loan_id} not found")
        if not loan.is_active():
            raise ValueError(f"Loan {loan_id} is not active (status={loan.status.value})")

        book = self.get_book(loan.book_id)
        user = self.get_user(loan.user_id)

        fine = None
        if loan.is_overdue():
            days = loan.days_overdue()
            amount = self._fine_strategy.calculate(days)
            if amount > 0:
                fine = Fine(
                    fine_id=generate_id("F"),
                    user_id=loan.user_id,
                    loan_id=loan_id,
                    amount=amount,
                    reason=FineReason.OVERDUE,
                )
                self._fines.add(fine)
                loan.fine_amount = amount
                user.add_fine(amount)
                self._users.update(user)
                self._bus.notify(LibraryEvent(
                    EventType.FINE_ADDED,
                    {"user_id": loan.user_id, "amount": amount, "reason": "overdue"}
                ))

        loan.return_book()
        self._loans.update(loan)
        book.returning()

        # Перевіряємо чи є резервування
        pending = self._reservations.find_pending_by_book(book.book_id)
        if pending:
            next_res = pending[0]
            next_res.mark_ready()
            self._reservations.update(next_res)
            self._bus.notify(LibraryEvent(
                EventType.RESERVATION_READY,
                {"reservation_id": next_res.reservation_id,
                 "user_id": next_res.user_id, "book_id": book.book_id}
            ))
        else:
            self._books.update(book)
            self._bus.notify(LibraryEvent(
                EventType.BOOK_RETURNED,
                {"book_id": book.book_id, "loan_id": loan_id}
            ))

        return loan, fine

    # ── Резервування ─────────────────────────────────────────────────────────

    def reserve_book(self, user_id: str, book_id: str,
                     priority: ReservationPriority = ReservationPriority.NORMAL) -> Reservation:
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if user.is_blocked():
            raise PermissionError(f"User {user_id} is blocked")

        existing = self._reservations.find_active_by_user_and_book(user_id, book_id)
        if existing:
            raise ValueError(f"User {user_id} already has active reservation for book {book_id}")

        reservation = Reservation(
            reservation_id=generate_id("R"),
            book_id=book_id,
            user_id=user_id,
            priority=priority,
        )
        self._reservations.add(reservation)
        return reservation

    def cancel_reservation(self, reservation_id: str) -> Reservation:
        res = self._reservations.get_by_id(reservation_id)
        if not res:
            raise ValueError(f"Reservation {reservation_id} not found")
        res.cancel()
        self._reservations.update(res)
        return res

    def get_reservation_queue(self, book_id: str) -> List[Reservation]:
        return self._reservations.find_pending_by_book(book_id)

    # ── Штрафи ───────────────────────────────────────────────────────────────

    def pay_fine(self, fine_id: str) -> Fine:
        fine = self._fines.get_by_id(fine_id)
        if not fine:
            raise ValueError(f"Fine {fine_id} not found")
        fine.pay()
        self._fines.update(fine)
        user = self.get_user(fine.user_id)
        user.pay_fine(fine.amount)
        self._users.update(user)
        self._bus.notify(LibraryEvent(
            EventType.FINE_PAID,
            {"fine_id": fine_id, "user_id": fine.user_id, "amount": fine.amount}
        ))
        return fine

    def waive_fine(self, fine_id: str, librarian_id: str) -> Fine:
        librarian = self.get_user(librarian_id)
        if not librarian.is_librarian():
            raise PermissionError(f"User {librarian_id} is not a librarian")
        fine = self._fines.get_by_id(fine_id)
        if not fine:
            raise ValueError(f"Fine {fine_id} not found")
        fine.waive(librarian_id)
        self._fines.update(fine)
        user = self.get_user(fine.user_id)
        user.pay_fine(fine.amount)
        self._users.update(user)
        return fine

    def get_user_fines(self, user_id: str) -> List[Fine]:
        return self._fines.find_by_user(user_id)

    # ── Звіти ────────────────────────────────────────────────────────────────

    def get_overdue_loans(self) -> List[Loan]:
        return self._loans.find_overdue()

    def get_user_active_loans(self, user_id: str) -> List[Loan]:
        return self._loans.find_active_by_user(user_id)

    def get_stats(self) -> dict:
        all_books = self._books.get_all()
        all_loans = self._loans.get_all()
        return {
            "total_books": len(all_books),
            "available_books": len([b for b in all_books if b.is_available()]),
            "total_users": len(self._users.get_all()),
            "active_loans": len([l for l in all_loans if l.is_active()]),
            "overdue_loans": len(self._loans.find_overdue()),
            "total_fines": sum(f.amount for f in self._fines.get_all() if f.is_pending()),
        }
