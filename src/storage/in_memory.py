"""storage/in_memory.py — in-memory реалізації репозиторіїв."""
from typing import Dict, List, Optional
from src.models import Book, User, Loan, Reservation, Fine, LoanStatus, ReservationStatus
from src.storage.interfaces import (
    IBookRepository, IUserRepository, ILoanRepository,
    IReservationRepository, IFineRepository,
)


class InMemoryBookRepository(IBookRepository):
    def __init__(self):
        self._store: Dict[str, Book] = {}

    def add(self, book: Book) -> Book:
        if book.book_id in self._store:
            raise ValueError(f"Book {book.book_id} already exists")
        self._store[book.book_id] = book
        return book

    def get_by_id(self, book_id: str) -> Optional[Book]:
        return self._store.get(book_id)

    def get_all(self) -> List[Book]:
        return list(self._store.values())

    def update(self, book: Book) -> Book:
        if book.book_id not in self._store:
            raise ValueError(f"Book {book.book_id} not found")
        self._store[book.book_id] = book
        return book

    def delete(self, book_id: str) -> bool:
        if book_id not in self._store:
            return False
        del self._store[book_id]
        return True

    def find_by_isbn(self, isbn: str) -> Optional[Book]:
        return next((b for b in self._store.values() if b.isbn == isbn), None)

    def find_by_author(self, author: str) -> List[Book]:
        return [b for b in self._store.values()
                if author.lower() in b.author.lower()]

    def find_available(self) -> List[Book]:
        from src.models import BookStatus
        return [b for b in self._store.values() if b.is_available()]

    def find_by_title(self, title: str) -> List[Book]:
        return [b for b in self._store.values()
                if title.lower() in b.title.lower()]

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()


class InMemoryUserRepository(IUserRepository):
    def __init__(self):
        self._store: Dict[str, User] = {}

    def add(self, user: User) -> User:
        if user.user_id in self._store:
            raise ValueError(f"User {user.user_id} already exists")
        self._store[user.user_id] = user
        return user

    def get_by_id(self, user_id: str) -> Optional[User]:
        return self._store.get(user_id)

    def get_all(self) -> List[User]:
        return list(self._store.values())

    def update(self, user: User) -> User:
        if user.user_id not in self._store:
            raise ValueError(f"User {user.user_id} not found")
        self._store[user.user_id] = user
        return user

    def delete(self, user_id: str) -> bool:
        if user_id not in self._store:
            return False
        del self._store[user_id]
        return True

    def find_by_email(self, email: str) -> Optional[User]:
        return next((u for u in self._store.values() if u.email == email), None)

    def find_blocked(self) -> List[User]:
        from src.models import UserStatus
        return [u for u in self._store.values() if u.is_blocked()]

    def find_with_fines(self) -> List[User]:
        return [u for u in self._store.values() if u.total_fines > 0]

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()


class InMemoryLoanRepository(ILoanRepository):
    def __init__(self):
        self._store: Dict[str, Loan] = {}

    def add(self, loan: Loan) -> Loan:
        if loan.loan_id in self._store:
            raise ValueError(f"Loan {loan.loan_id} already exists")
        self._store[loan.loan_id] = loan
        return loan

    def get_by_id(self, loan_id: str) -> Optional[Loan]:
        return self._store.get(loan_id)

    def get_all(self) -> List[Loan]:
        return list(self._store.values())

    def update(self, loan: Loan) -> Loan:
        if loan.loan_id not in self._store:
            raise ValueError(f"Loan {loan.loan_id} not found")
        self._store[loan.loan_id] = loan
        return loan

    def find_by_user(self, user_id: str) -> List[Loan]:
        return [l for l in self._store.values() if l.user_id == user_id]

    def find_by_book(self, book_id: str) -> List[Loan]:
        return [l for l in self._store.values() if l.book_id == book_id]

    def find_active_by_user(self, user_id: str) -> List[Loan]:
        return [l for l in self._store.values()
                if l.user_id == user_id and l.is_active()]

    def find_overdue(self) -> List[Loan]:
        return [l for l in self._store.values() if l.is_overdue()]

    def find_active_by_book(self, book_id: str) -> Optional[Loan]:
        return next((l for l in self._store.values()
                     if l.book_id == book_id and l.is_active()), None)

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()


class InMemoryReservationRepository(IReservationRepository):
    def __init__(self):
        self._store: Dict[str, Reservation] = {}

    def add(self, reservation: Reservation) -> Reservation:
        if reservation.reservation_id in self._store:
            raise ValueError(f"Reservation {reservation.reservation_id} already exists")
        self._store[reservation.reservation_id] = reservation
        return reservation

    def get_by_id(self, reservation_id: str) -> Optional[Reservation]:
        return self._store.get(reservation_id)

    def get_all(self) -> List[Reservation]:
        return list(self._store.values())

    def update(self, reservation: Reservation) -> Reservation:
        if reservation.reservation_id not in self._store:
            raise ValueError(f"Reservation {reservation.reservation_id} not found")
        self._store[reservation.reservation_id] = reservation
        return reservation

    def find_by_book(self, book_id: str) -> List[Reservation]:
        return [r for r in self._store.values() if r.book_id == book_id]

    def find_by_user(self, user_id: str) -> List[Reservation]:
        return [r for r in self._store.values() if r.user_id == user_id]

    def find_pending_by_book(self, book_id: str) -> List[Reservation]:
        return sorted(
            [r for r in self._store.values()
             if r.book_id == book_id and r.is_pending()],
            key=lambda r: (-r.priority_value(), r.created_at)
        )

    def find_active_by_user_and_book(self, user_id: str, book_id: str) -> Optional[Reservation]:
        return next((r for r in self._store.values()
                     if r.user_id == user_id and r.book_id == book_id
                     and r.status in (ReservationStatus.PENDING, ReservationStatus.READY)), None)

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()


class InMemoryFineRepository(IFineRepository):
    def __init__(self):
        self._store: Dict[str, Fine] = {}

    def add(self, fine: Fine) -> Fine:
        if fine.fine_id in self._store:
            raise ValueError(f"Fine {fine.fine_id} already exists")
        self._store[fine.fine_id] = fine
        return fine

    def get_by_id(self, fine_id: str) -> Optional[Fine]:
        return self._store.get(fine_id)

    def get_all(self) -> List[Fine]:
        return list(self._store.values())

    def update(self, fine: Fine) -> Fine:
        if fine.fine_id not in self._store:
            raise ValueError(f"Fine {fine.fine_id} not found")
        self._store[fine.fine_id] = fine
        return fine

    def find_by_user(self, user_id: str) -> List[Fine]:
        return [f for f in self._store.values() if f.user_id == user_id]

    def find_pending_by_user(self, user_id: str) -> List[Fine]:
        from src.models import FineStatus
        return [f for f in self._store.values()
                if f.user_id == user_id and f.is_pending()]

    def find_by_loan(self, loan_id: str) -> List[Fine]:
        return [f for f in self._store.values() if f.loan_id == loan_id]

    def total_pending_by_user(self, user_id: str) -> float:
        return sum(f.amount for f in self.find_pending_by_user(user_id))

    def count(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()
