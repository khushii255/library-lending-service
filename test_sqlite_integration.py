
import pytest

from database import create_tables, get_connection
from models import Book, Copy
from sqlite_store import SqliteBookRepository, SqliteLoanRepository
from library_service import LibraryService, NoCopyAvailableError


def test_sold_out_with_real_sqlite_database(tmp_path):

    db_path = str(tmp_path / "integration_test.db")

    # Create a real SQLite database
    create_tables(db_path)

    books = SqliteBookRepository(db_path)
    loans = SqliteLoanRepository(db_path)

    service = LibraryService(books, loans)

    # Add a book and its only available copy
    book = Book(
        "Java Programming",
        "James Gosling",
        "JAVA100"
    )

    books.add(book)

    books.add_copy(
        Copy("COPY100", book, True)
    )

    # First checkout should succeed
    first_loan = service.checkout(
        "JAVA100",
        "Khushi"
    )

    assert first_loan is not None

    # Second checkout should fail because the only copy is borrowed
    with pytest.raises(NoCopyAvailableError):
        service.checkout("JAVA100", "Another User")

    # Verify the loan was actually saved in SQLite
    saved_loans = loans.list()

    assert len(saved_loans) == 1

    # Verify the copy is unavailable in the database
    connection = get_connection(db_path)

    try:
        copy_status = connection.execute(
            """
            SELECT is_available
            FROM copies
            WHERE copy_id = ?
            """,
            ("COPY100",)
        ).fetchone()

        assert copy_status["is_available"] == 0

    finally:
        connection.close()
