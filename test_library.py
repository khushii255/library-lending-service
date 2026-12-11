
import pytest
from datetime import date, timedelta

from models import Book, Copy
from store import BookRepository, LoanRepository
from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)

def create_library():

    book_repository = BookRepository()
    loan_repository = LoanRepository()

    book = Book(
        title="Java Programming",
        author="James Gosling",
        isbn="12345"
    )

    copy = Copy(
        copy_id="C101",
        book=book
    )

    book_repository.add(book)
    book_repository.add_copy(copy)

    service = LibraryService(
        book_repository,
        loan_repository
    )

    return service, book, copy

def test_successful_checkout():

    service, book, copy = create_library()

    loan = service.checkout("12345", "Rahul")

    assert loan.borrower_name == "Rahul"
    assert loan.copy == copy
    assert loan.due_date == date.today() + timedelta(days=14)
    assert copy.is_available == False
    assert loan.returned == False

def test_checkout_when_no_copy_available():

    service, book, copy = create_library()

    service.checkout("12345", "Rahul")

    with pytest.raises(NoCopyAvailableError):
        service.checkout("12345", "Priya")

def test_successful_return():

    service, book, copy = create_library()

    loan = service.checkout("12345", "Rahul")

    returned_loan = service.return_copy(loan.loan_id)

    assert returned_loan.returned == True
    assert copy.is_available == True

def test_return_already_returned_loan():

    service, book, copy = create_library()

    loan = service.checkout("12345", "Rahul")

    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        service.return_copy(loan.loan_id)

def test_return_invalid_loan():

    service, book, copy = create_library()

    with pytest.raises(LoanNotFoundError):
        service.return_copy("INVALID123")
