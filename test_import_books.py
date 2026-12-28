
from fastapi.testclient import TestClient

from main import app, book_repository

client = TestClient(app)


def test_import_500_books_with_duplicates():

    # Generate 600 books with 100 duplicate ISBNs.
    books = []

    for i in range(500):
        books.append({
            "title": f"Book {i}",
            "author": f"Author {i}",
            "isbn": f"ISBN-{i}"
        })

    # Add 100 duplicate ISBNs.
    for i in range(100):
        books.append({
            "title": f"Duplicate Book {i}",
            "author": f"Duplicate Author {i}",
            "isbn": f"ISBN-{i}"
        })

    response = client.post("/books/import", json=books)

    assert response.status_code == 200

    data = response.json()

    assert data["added"] == 500
    assert data["skipped_duplicates"] == 100


def test_import_skips_existing_isbn():

    response = client.post(
        "/books/import",
        json=[
            {
                "title": "Existing Book",
                "author": "Test Author",
                "isbn": "ISBN-0"
            }
        ]
    )

    assert response.status_code == 200
    assert response.json()["added"] == 0
    assert response.json()["skipped_duplicates"] == 1
