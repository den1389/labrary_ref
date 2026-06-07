"""conftest.py — глобальні fixtures для pytest."""
import pytest
from src.services.library_service import LibraryService
from src.services.observer import EventBus, AuditLogObserver
from src.models import UserRole


@pytest.fixture
def library():
    """Чистий екземпляр LibraryService для кожного тесту."""
    return LibraryService()


@pytest.fixture
def library_with_audit():
    """LibraryService з підключеним AuditLogObserver."""
    bus = EventBus()
    audit = AuditLogObserver()
    bus.subscribe(audit)
    svc = LibraryService(event_bus=bus)
    return svc, audit


@pytest.fixture
def sample_book(library):
    return library.add_book("Kobzar", "Shevchenko", "9781234567890", 1840, "Poetry")


@pytest.fixture
def sample_reader(library):
    return library.register_user("Ivan Franko", "ivan@lnu.edu.ua", UserRole.READER)


@pytest.fixture
def sample_librarian(library):
    return library.register_user("Librarian", "lib@lnu.edu.ua", UserRole.LIBRARIAN)
