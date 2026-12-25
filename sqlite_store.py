

from database import get_connection
from models import Book, Copy, Loan
from datetime import date


class SqliteBookRepository:

    def __init__(self, db_path=None):
        self.db_path = db_path

    def add(self, book):
        connection = get_connection(self.db_path)
        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO books (isbn, title, author)
                VALUES (?, ?, ?)
                """,
                (book.isbn, book.title, book.author)
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, isbn):
        connection = get_connection(self.db_path)
        try:
            row = connection.execute(
                "SELECT * FROM books WHERE isbn = ?",
                (isbn,)
            ).fetchone()

            if row is None:
                return None

            return Book(row["title"], row["author"], row["isbn"])
        finally:
            connection.close()

    def list(self):
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                "SELECT * FROM books"
            ).fetchall()

            return [
                Book(row["title"], row["author"], row["isbn"])
                for row in rows
            ]
        finally:
            connection.close()

    def add_copy(self, copy):
        connection = get_connection(self.db_path)
        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO copies
                (copy_id, isbn, is_available)
                VALUES (?, ?, ?)
                """,
                (
                    copy.copy_id,
                    copy.book.isbn,
                    int(copy.is_available)
                )
            )
            connection.commit()
        finally:
            connection.close()

    def get_copies(self, isbn):
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                "SELECT * FROM copies WHERE isbn = ?",
                (isbn,)
            ).fetchall()

            book = self.get(isbn)

            return [
                Copy(
                    row["copy_id"],
                    book,
                    bool(row["is_available"])
                )
                for row in rows
            ]
        finally:
            connection.close()


class SqliteLoanRepository:

    def __init__(self, db_path=None):
        self.db_path = db_path

    def add(self, loan):
        # Import here to reuse the service's existing exception.
        from library_service import NoCopyAvailableError

        connection = get_connection(self.db_path)

        try:
            # Acquire the database write lock before checking availability.
            connection.execute("BEGIN IMMEDIATE")

            cursor = connection.execute(
                """
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ? AND is_available = 1
                """,
                (loan.copy.copy_id,)
            )

            if cursor.rowcount == 0:
                raise NoCopyAvailableError(
                    "No copies available for this book"
                )

            connection.execute(
                """
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    loan.loan_id,
                    loan.copy.copy_id,
                    loan.borrower_name,
                    str(loan.due_date),
                    int(loan.returned)
                )
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def get(self, loan_id):
        connection = get_connection(self.db_path)
        try:
            row = connection.execute(
                "SELECT * FROM loans WHERE loan_id = ?",
                (loan_id,)
            ).fetchone()

            if row is None:
                return None

            copy_row = connection.execute(
                "SELECT * FROM copies WHERE copy_id = ?",
                (row["copy_id"],)
            ).fetchone()

            book_row = connection.execute(
                "SELECT * FROM books WHERE isbn = ?",
                (copy_row["isbn"],)
            ).fetchone()

            book = Book(
                book_row["title"],
                book_row["author"],
                book_row["isbn"]
            )

            copy = Copy(
                copy_row["copy_id"],
                book,
                bool(copy_row["is_available"])
            )

            return Loan(
                row["loan_id"],
                copy,
                row["borrower_name"],
                date.fromisoformat(row["due_date"]),
                bool(row["returned"])
            )
        finally:
            connection.close()

    def update(self, loan):
        connection = get_connection(self.db_path)

        try:
            connection.execute("BEGIN IMMEDIATE")

            connection.execute(
                """
                UPDATE loans
                SET returned = ?
                WHERE loan_id = ?
                """,
                (int(loan.returned), loan.loan_id)
            )

            connection.execute(
                """
                UPDATE copies
                SET is_available = ?
                WHERE copy_id = ?
                """,
                (int(loan.copy.is_available), loan.copy.copy_id)
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def list(self):
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                "SELECT loan_id FROM loans"
            ).fetchall()

            return [
                self.get(row["loan_id"])
                for row in rows
            ]
        finally:
            connection.close()
