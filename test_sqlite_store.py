
from datetime import date, timedelta

from database import create_tables
from sqlite_store import SqliteBookRepository, SqliteLoanRepository
from models import Book, Copy, Loan


def test_sqlite_book_repository(tmp_path):
    db_path = str(tmp_path / "test_books.db")

    create_tables(db_path)

    books = SqliteBookRepository(db_path)

    book = Book("Test Book", "Test Author", "TEST001")
    books.add(book)

    saved_book = books.get("TEST001")

    assert saved_book is not None
    assert saved_book.title == "Test Book"

    copy = Copy("TEST-COPY-001", book, True)
    books.add_copy(copy)

    copies = books.get_copies("TEST001")

    assert len(copies) == 1
    assert copies[0].is_available is True


def test_sqlite_loan_repository(tmp_path):
    db_path = str(tmp_path / "test_loans.db")

    create_tables(db_path)

    books = SqliteBookRepository(db_path)
    loans = SqliteLoanRepository(db_path)

    book = Book("Loan Test Book", "Test Author", "TEST002")
    books.add(book)

    copy = Copy("TEST-COPY-002", book, True)
    books.add_copy(copy)

    loan = Loan(
        "TEST-LOAN-001",
        copy,
        "Khushi",
        date.today() + timedelta(days=14)
    )

    loans.add(loan)

    saved_loan = loans.get("TEST-LOAN-001")

    assert saved_loan is not None
    assert saved_loan.borrower_name == "Khushi"
    assert saved_loan.copy.copy_id == "TEST-COPY-002"
