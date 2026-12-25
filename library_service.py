

from datetime import date, timedelta
from uuid import uuid4

from models import Loan
from lru_cache import LRUCache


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

        # Initialize LRU search cache
        self.search_cache = LRUCache(max_size=100)

    def checkout(self, isbn, borrower_name):

        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError("Book not found")

        copies = self.book_repository.get_copies(isbn)

        available_copy = None

        for copy in copies:
            if copy.is_available:
                available_copy = copy
                break

        if available_copy is None:
            raise NoCopyAvailableError(
                "No copies available for this book"
            )

        available_copy.is_available = False

        loan = Loan(
            loan_id=str(uuid4()),
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        self.loan_repository.add(loan)

        # Invalidate cache after checkout
        self.search_cache.clear()

        return loan

    def return_copy(self, loan_id):

        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError("Loan not found")

        if loan.returned:
            raise LoanAlreadyReturnedError(
                "This book has already been returned"
            )

        loan.returned = True
        loan.copy.is_available = True

        # Persist changes for SQLite
        if hasattr(self.loan_repository, "update"):
            self.loan_repository.update(loan)

        # Invalidate cache after return
        self.search_cache.clear()

        return loan

    def search_books(self, query):

        query = query.strip().lower()

        if not query:
            return []

        # Check whether results are already cached
        cached_results = self.search_cache.get(query)

        if cached_results is not None:
            return cached_results

        results = []

        books = self.book_repository.list()

        for book in books:
            title = book.title.lower()
            author = book.author.lower()

            score = 0

            # Exact title match
            if title == query:
                score += 10

            # Partial title match
            elif query in title:
                score += 5

            # Author match
            if query in author:
                score += 3

            if score > 0:
                results.append({
                    "book": book,
                    "score": score
                })

        # Sort by highest relevance
        results = sorted(
            results,
            key=lambda item: item["score"],
            reverse=True
        )

        results = results[:10]

        # Store results in LRU cache
        self.search_cache.put(query, results)

        return results


