
import pytest
from fastapi.testclient import TestClient

from main import app, book_repository, loan_repository
from seed_data import seed_books

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_library():
    book_repository.books.clear()
    book_repository.copies.clear()
    loan_repository.loans.clear()

    seed_books(book_repository)


def test_checkout_success():
    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Rahul"
        }
    )

    assert response.status_code == 200
    assert response.json()["borrower_name"] == "Rahul"


def test_checkout_no_copy_available():
    client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Rahul"
        }
    )

    response = client.post(
        "/checkout",
        json={
            "isbn": "ISBN001",
            "borrower_name": "Priya"
        }
    )

    assert response.status_code == 409


def test_unknown_loan():
    response = client.get("/loans/INVALID123")

    assert response.status_code == 404
    assert response.json()["detail"] == "Loan not found"


def test_search_ranking():
    response = client.get("/books/search?q=Python")

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 1
    assert results[0]["title"] == "Python"
    assert results[0]["score"] == 10

    for result in results[1:]:
        assert result["score"] <= results[0]["score"]


def test_common_word_search():
    response = client.get("/books/search?q=Python")

    assert response.status_code == 200

    results = response.json()

    assert len(results) >= 3
    assert results[0]["title"] == "Python"
