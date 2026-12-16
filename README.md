
# Library Lending Service

## About the Project

Library Lending Service is a beginner-friendly Python project that manages books, physical copies, and borrowing operations.

It allows users to:
- Store book information.
- Manage multiple copies of books.
- Checkout available books.
- Return borrowed books.
- Track loan due dates.
- Handle errors when books are unavailable or loans are invalid.
- Search books using relevance-based ranking.
- Access library operations through REST API endpoints.

## Technologies Used

- Python
- Dataclasses
- FastAPI
- Uvicorn
- Pytest
- HTTPX
- In-memory storage using dictionaries

## Project Structure

```text
library-lending-service/
- models.py
- store.py
- library_service.py
- test_library.py
- main.py
- seed_data.py
- test_api.py
- requirements.txt
- README.md
```

## Features

### Week 1: Core Domain Model and In-Memory Service

1. Book and Copy management.
2. In-memory repositories.
3. Book checkout with a 14-day due date.
4. Book return functionality.
5. Custom exception handling.
6. Unit testing using Pytest.

### Week 2: Search, Ranking and REST API

1. REST API using FastAPI.
2. Checkout and return endpoints.
3. API to retrieve all books and individual loan details.
4. Search books by title and author.
5. Relevance-based search ranking.
6. Case-insensitive string matching.
7. HTTP error handling:
   - 409 – No copies available.
   - 404 – Loan not found.
8. 21 sample books for testing search functionality.
9. API testing using FastAPI TestClient.

## Search Ranking Logic

The search feature calculates scores based on:

- +10 points for an exact title match.
- +5 points when the title contains the search query.
- +3 points when the author contains the search query.

Search results are sorted in descending order using Python's `sorted()` function with a custom key.

The API returns the top 10 matching results.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/checkout` | Checkout a book |
| POST | `/return/{loan_id}` | Return a borrowed book |
| GET | `/books` | Get all books |
| GET | `/loans/{loan_id}` | Get loan details |
| GET | `/books/search?q=python` | Search books |

## Example API Requests

### 1. Checkout a Book

POST `/checkout`

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Rahul"
}
```

### 2. Search Books

GET `/books/search?q=Python`

### 3. Get All Books

GET `/books`

### 4. Return a Book

POST `/return/{loan_id}`

## Installation

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

Start the FastAPI server:

```bash
python -m uvicorn main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## Run Tests

Execute all unit and API tests:

```bash
python -m pytest -v
```

### Test Results

- Week 1 unit tests: 5 passed.
- Week 2 API tests: 5 passed.
- Total: 10 tests passed.

## Author

Khushi Trivedi