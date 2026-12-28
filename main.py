

import os
import logging
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from models import Book
from seed_data import seed_books
from store import BookRepository, LoanRepository
from sqlite_store import SqliteBookRepository, SqliteLoanRepository
from database import create_tables, get_connection

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    BookNotFoundError
)


# Configure application logging.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("shelfspace")


app = FastAPI(title="ShelfSpace Library API")


# Request logging middleware.
@app.middleware("http")
async def request_logging_middleware(request, call_next):

    start_time = time.perf_counter()

    response = await call_next(request)

    duration = time.perf_counter() - start_time

    logger.info(
        "request_completed",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_seconds": round(duration, 4)
        }
    )

    return response


# Select storage using an environment variable.
STORAGE_TYPE = os.getenv("LIBRARY_STORAGE", "memory").lower()

if STORAGE_TYPE == "sqlite":

    # Create SQLite tables before using the repositories.
    create_tables()

    book_repository = SqliteBookRepository()
    loan_repository = SqliteLoanRepository()

else:

    # Use in-memory repositories for tests and development.
    book_repository = BookRepository()
    loan_repository = LoanRepository()


# Create library service.
library_service = LibraryService(
    book_repository,
    loan_repository
)


# Seed sample books only when the database is empty.
if not book_repository.list():
    seed_books(book_repository)


# Request models.
class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


class BookImportRequest(BaseModel):
    title: str
    author: str
    isbn: str


@app.get("/")
def home():
    return {
        "message": "Welcome to ShelfSpace Library API",
        "storage": STORAGE_TYPE
    }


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


@app.post("/books/import")
def import_books(books: list[BookImportRequest]):

    # Load existing ISBNs into a set.
    seen_isbns = {
        book.isbn for book in book_repository.list()
    }

    added = 0
    skipped_duplicates = 0

    for item in books:

        isbn = item.isbn.strip()

        # Skip existing ISBNs and duplicates in this batch.
        if isbn in seen_isbns:
            skipped_duplicates += 1
            continue

        book = Book(
            title=item.title,
            author=item.author,
            isbn=isbn
        )

        book_repository.add(book)

        # Remember ISBN for future duplicate checks.
        seen_isbns.add(isbn)
        added += 1

    # Clear cached searches after importing books.
    library_service.search_cache.clear()

    return {
        "added": added,
        "skipped_duplicates": skipped_duplicates
    }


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
        raise HTTPException(
            status_code=404,
            detail="Loan not found"
        )

    return {
        "loan_id": loan.loan_id,
        "book": loan.copy.book.title,
        "borrower_name": loan.borrower_name,
        "due_date": str(loan.due_date),
        "returned": loan.returned
    }


@app.get("/stats")
def get_stats():
    return {
        "storage": STORAGE_TYPE,
        "cache": library_service.search_cache.stats()
    }

@app.get("/health")
def health_check():

    try:
        if STORAGE_TYPE == "sqlite":
            connection = get_connection()

            try:
                connection.execute("SELECT 1").fetchone()
            finally:
                connection.close()

        else:
            # Check that the in-memory repository is accessible.
            book_repository.list()

        cache_stats = library_service.search_cache.stats()

        return {
            "status": "healthy",
            "database": "connected",
            "storage": STORAGE_TYPE,
            "cache_size": cache_stats["size"]
        }

    except Exception:
        logger.exception("health_check_failed")

        raise HTTPException(
            status_code=503,
            detail="Service is unhealthy"
        )

