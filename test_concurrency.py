

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock

from database import create_tables, get_connection
from models import Book, Copy
from sqlite_store import SqliteBookRepository, SqliteLoanRepository
from library_service import LibraryService, NoCopyAvailableError


class BarrierBookRepository(SqliteBookRepository):

    def __init__(self, db_path, barrier):
        super().__init__(db_path)
        self.barrier = barrier
        self.call_count = 0
        self.lock = Lock()

    def get_copies(self, isbn):
        copies = super().get_copies(isbn)

        with self.lock:
            self.call_count += 1
            current_call = self.call_count

        # Synchronize only the first two checkout requests
        if current_call <= 2:
            self.barrier.wait(timeout=10)

        return copies


def test_two_users_cannot_checkout_same_copy(tmp_path):

    db_path = str(tmp_path / "concurrency_test.db")

    create_tables(db_path)

    barrier = Barrier(2)

    books = BarrierBookRepository(db_path, barrier)
    loans = SqliteLoanRepository(db_path)

    book = Book(
        "Java Programming",
        "James Gosling",
        "JAVA001"
    )

    books.add(book)

    books.add_copy(
        Copy("COPY001", book, True)
    )

    service = LibraryService(books, loans)

    def checkout_for_user(name):
        try:
            service.checkout("JAVA001", name)
            return "success"

        except NoCopyAvailableError:
            return "failed"

    # Run two checkout requests simultaneously
    with ThreadPoolExecutor(max_workers=2) as executor:

        results = list(
            executor.map(
                checkout_for_user,
                ["User 1", "User 2"]
            )
        )

    # Exactly one checkout must succeed
    assert results.count("success") == 1
    assert results.count("failed") == 1

    # Only one loan should be stored
    saved_loans = loans.list()

    assert len(saved_loans) == 1

    # Verify copy availability directly from SQLite
    connection = get_connection(db_path)

    try:
        copy_status = connection.execute(
            """
            SELECT is_available
            FROM copies
            WHERE copy_id = ?
            """,
            ("COPY001",)
        ).fetchone()

        assert copy_status["is_available"] == 0

        loan_count = connection.execute(
            "SELECT COUNT(*) FROM loans"
        ).fetchone()[0]

        assert loan_count == 1

    finally:
        connection.close()

