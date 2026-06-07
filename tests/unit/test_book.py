"""tests/unit/test_book.py — модульні тести моделі Book."""
import pytest
from src.models.book import Book, BookStatus


def make_book(**kwargs):
    defaults = dict(book_id="B001", title="Kobzar", author="Shevchenko",
                    isbn="9781234567890", year=1840, genre="Poetry")
    defaults.update(kwargs)
    return Book(**defaults)


class TestBookCreation:
    def test_default_status_is_available(self):
        b = make_book()
        assert b.status == BookStatus.AVAILABLE

    def test_is_available_true_for_available(self):
        b = make_book()
        assert b.is_available() is True

    def test_is_available_false_for_borrowed(self):
        b = make_book(status=BookStatus.BORROWED)
        assert b.is_available() is False

    def test_is_available_false_for_reserved(self):
        b = make_book(status=BookStatus.RESERVED)
        assert b.is_available() is False

    def test_is_available_false_for_lost(self):
        b = make_book(status=BookStatus.LOST)
        assert b.is_available() is False

    def test_fields_stored_correctly(self):
        b = make_book()
        assert b.book_id == "B001"
        assert b.title == "Kobzar"
        assert b.author == "Shevchenko"
        assert b.isbn == "9781234567890"
        assert b.year == 1840
        assert b.genre == "Poetry"


class TestBookBorrow:
    def test_borrow_available_book_changes_status(self):
        b = make_book()
        b.borrow()
        assert b.status == BookStatus.BORROWED

    def test_borrow_already_borrowed_raises(self):
        b = make_book(status=BookStatus.BORROWED)
        with pytest.raises(ValueError, match="not available"):
            b.borrow()

    def test_borrow_reserved_raises(self):
        b = make_book(status=BookStatus.RESERVED)
        with pytest.raises(ValueError):
            b.borrow()

    def test_borrow_lost_raises(self):
        b = make_book(status=BookStatus.LOST)
        with pytest.raises(ValueError):
            b.borrow()

    def test_borrow_makes_not_available(self):
        b = make_book()
        b.borrow()
        assert not b.is_available()


class TestBookReturn:
    def test_returning_borrowed_sets_available(self):
        b = make_book(status=BookStatus.BORROWED)
        b.returning()
        assert b.status == BookStatus.AVAILABLE

    def test_returning_sets_is_available_true(self):
        b = make_book(status=BookStatus.BORROWED)
        b.returning()
        assert b.is_available()

    def test_returning_reserved_sets_available(self):
        b = make_book(status=BookStatus.RESERVED)
        b.returning()
        assert b.status == BookStatus.AVAILABLE


class TestBookReserve:
    def test_reserve_available_changes_status(self):
        b = make_book()
        b.reserve()
        assert b.status == BookStatus.RESERVED

    def test_reserve_borrowed_book_changes_status(self):
        b = make_book(status=BookStatus.BORROWED)
        b.reserve()
        assert b.status == BookStatus.RESERVED

    def test_reserve_lost_book_raises(self):
        b = make_book(status=BookStatus.LOST)
        with pytest.raises(ValueError):
            b.reserve()

    def test_reserve_already_reserved_raises(self):
        b = make_book(status=BookStatus.RESERVED)
        with pytest.raises(ValueError):
            b.reserve()


class TestBookMarkLost:
    def test_mark_lost_changes_status(self):
        b = make_book()
        b.mark_lost()
        assert b.status == BookStatus.LOST

    def test_mark_lost_from_borrowed(self):
        b = make_book(status=BookStatus.BORROWED)
        b.mark_lost()
        assert b.status == BookStatus.LOST


class TestBookToDict:
    def test_to_dict_contains_all_keys(self):
        b = make_book()
        d = b.to_dict()
        assert "book_id" in d
        assert "title" in d
        assert "author" in d
        assert "isbn" in d
        assert "year" in d
        assert "genre" in d
        assert "status" in d

    def test_to_dict_status_is_string(self):
        b = make_book()
        assert b.to_dict()["status"] == "available"

    def test_to_dict_borrowed_status(self):
        b = make_book(status=BookStatus.BORROWED)
        assert b.to_dict()["status"] == "borrowed"

    def test_to_dict_values_match(self):
        b = make_book()
        d = b.to_dict()
        assert d["book_id"] == "B001"
        assert d["title"] == "Kobzar"
        assert d["year"] == 1840


class TestBookBorrowReturnCycle:
    def test_full_borrow_return_cycle(self):
        b = make_book()
        assert b.is_available()
        b.borrow()
        assert not b.is_available()
        b.returning()
        assert b.is_available()

    def test_multiple_borrow_return_cycles(self):
        b = make_book()
        for _ in range(3):
            b.borrow()
            b.returning()
        assert b.is_available()
