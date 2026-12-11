
from datetime import date, timedelta
from uuid import uuid4

from models import Loan

class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


class BookNotFoundError(Exception):
    pass

class LibraryService:

    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn, borrower_name):

        # Find the book
        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError("Book not found")

        # Find all copies of this book
        copies = self.book_repository.get_copies(isbn)

        # Find an available copy
        available_copy = None

        for copy in copies:
            if copy.is_available:
                available_copy = copy
                break

        # If no copy is available
        if available_copy is None:
            raise NoCopyAvailableError(
                "No copies available for this book"
            )

        # Mark the copy as unavailable
        available_copy.is_available = False

        # Create a loan
        loan = Loan(
            loan_id=str(uuid4()),
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        # Save the loan
        self.loan_repository.add(loan)

        return loan

    def return_copy(self, loan_id):

        # Find the loan
        loan = self.loan_repository.get(loan_id)

        # Check whether the loan exists
        if loan is None:
            raise LoanNotFoundError("Loan not found")

        # Check whether it was already returned
        if loan.returned:
            raise LoanAlreadyReturnedError(
                "This book has already been returned"
            )

        # Mark loan as returned
        loan.returned = True

        # Make the copy available again
        loan.copy.is_available = True

        return loan
