
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from seed_data import seed_books
from store import BookRepository, LoanRepository
from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    BookNotFoundError
)

app = FastAPI(title="ShelfSpace Library API")

# Create repositories
book_repository = BookRepository()
loan_repository = LoanRepository()

# Create library service
library_service = LibraryService(book_repository, loan_repository)

# Add sample books to the library
seed_books(book_repository)

# Request model for checkout
class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


@app.get("/")
def home():
    return {"message": "Welcome to ShelfSpace Library API"}


@app.post("/checkout")
def checkout(request: CheckoutRequest):
    try:
        loan = library_service.checkout(
            request.isbn,
            request.borrower_name
        )
        return {
            "loan_id": loan.loan_id,
            "book": loan.copy.book.title,
            "borrower_name": loan.borrower_name,
            "due_date": str(loan.due_date),
            "returned": loan.returned
        }
    except NoCopyAvailableError as error:
        raise HTTPException(status_code=409, detail=str(error))
    except BookNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.post("/return/{loan_id}")
def return_book(loan_id: str):
    try:
        loan = library_service.return_copy(loan_id)
        return {
            "message": "Book returned successfully",
            "loan_id": loan.loan_id
        }
    except LoanNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/books")
def get_books():
    return [
        {
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn
        }
        for book in book_repository.list()
    ]

@app.get("/books/search")
def search_books(q: str):
    results = library_service.search_books(q)

    return [
        {
            "title": item["book"].title,
            "author": item["book"].author,
            "isbn": item["book"].isbn,
            "score": item["score"]
        }
        for item in results
    ]


@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    loan = loan_repository.get(loan_id)

    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    return {
        "loan_id": loan.loan_id,
        "book": loan.copy.book.title,
        "borrower_name": loan.borrower_name,
        "due_date": str(loan.due_date),
        "returned": loan.returned
    }
