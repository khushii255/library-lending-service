
from models import Book
from library_service import LibraryService


class CountingBookRepository:

    def __init__(self):
        self.list_calls = 0

    def list(self):
        self.list_calls += 1

        return [
            Book("Java Programming", "James Gosling", "JAVA001"),
            Book("Python Basics", "John Smith", "PYTHON001")
        ]


class DummyLoanRepository:
    pass


def test_repeated_search_uses_cache():

    books = CountingBookRepository()
    loans = DummyLoanRepository()

    service = LibraryService(books, loans)

    # First search: repository should be called
    first_result = service.search_books("java")

    # Second search: should use cached result
    second_result = service.search_books("java")

    assert first_result == second_result

    # Repository should only be called once
    assert books.list_calls == 1

    # Check cache statistics
    stats = service.search_cache.stats()

    assert stats["hits"] == 1
    assert stats["misses"] == 1
