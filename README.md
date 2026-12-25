

# Library Lending Service

A Python-based Library Lending Service built in three development phases, covering core library operations, REST API development, SQLite persistence, LRU caching, and concurrency safety.

## About the Project

Library Lending Service manages books, physical copies, and borrowing operations.

It allows users to:
- Store book information and manage multiple copies.
- Checkout available books and return borrowed books.
- Track loan due dates.
- Handle unavailable books and invalid loans.
- Search books using relevance-based ranking.
- Persist library data using SQLite.
- Cache repeated search queries using an LRU cache.
- Prevent multiple users from checking out the same copy concurrently.

## Technologies Used

- Python
- Dataclasses
- FastAPI
- SQLite
- SQL
- Uvicorn
- Pytest
- HTTPX
- Collections OrderedDict
- ThreadPoolExecutor
- In-memory repositories

## Project Structure

```text
library-lending-service/
│
├── models.py
├── store.py
├── database.py
├── sqlite_store.py
├── library_service.py
├── lru_cache.py
├── main.py
├── seed_data.py
│
├── test_library.py
├── test_api.py
├── test_sqlite_store.py
├── test_sqlite_integration.py
├── test_lru_cache.py
├── test_search_cache.py
├── test_concurrency.py
│
├── requirements.txt
└── README.md
```

## Features

### Week 1: Core Domain Model and In-Memory Service

1. Book, Copy, and Loan models using Python dataclasses.
2. In-memory repositories using dictionaries.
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
   - 404 – Resource not found.
8. 21 sample books for search functionality.
9. API testing using FastAPI TestClient.

### Week 3: Persistence, Caching and Concurrency Safety

1. SQLite database integration.
2. Database tables for books, copies, and loans.
3. SQLite-backed book and loan repositories.
4. Environment-based storage configuration.
5. LRU cache implemented using `collections.OrderedDict`.
6. Search result caching using normalized queries.
7. Cache hit and miss tracking.
8. Cache invalidation after successful checkout and return.
9. Concurrency-safe checkout using SQLite `BEGIN IMMEDIATE` transactions.
10. Conditional database updates to prevent duplicate checkout of the same copy.
11. SQLite integration testing using temporary database files.
12. Cache statistics endpoint.

## SQLite Database Design

The application uses three tables:

| Table | Purpose |
|---|---|
| books | Stores book details |
| copies | Stores physical copies and availability |
| loans | Stores borrower and loan information |

Foreign key relationships maintain data consistency between books, copies, and loans.

## Storage Configuration

The application supports two storage modes.

### In-memory storage

Default configuration:

```cmd
set LIBRARY_STORAGE=memory
```

### SQLite storage

```cmd
set LIBRARY_STORAGE=sqlite
```

Set a custom SQLite database path:

```cmd
set LIBRARY_DB_PATH=app_library.db
```

The application creates the required database tables automatically.

The same LibraryService works with both repository implementations.

## LRU Search Cache

The project uses Python's `collections.OrderedDict` to implement an LRU cache.

Features:
- Maximum cache size of 100 entries.
- Search queries are normalized before caching.
- Frequently accessed entries are moved to the most recently used position.
- Least recently used entries are removed when the cache reaches capacity.
- Cache is cleared after successful checkout and return.
- Cache hit and miss statistics are available through `/stats`.

## Concurrency Safety

SQLite checkout operations use `BEGIN IMMEDIATE` to acquire a write lock before updating copy availability.

The application also uses a conditional SQL update:

```sql
UPDATE copies
SET is_available = 0
WHERE copy_id = ? AND is_available = 1;
```

If another request has already checked out the copy, the update affects zero rows and the checkout fails.

This prevents two users from successfully borrowing the same physical copy.

## Search Ranking Logic

The search feature calculates scores based on:

- +10 points for an exact title match.
- +5 points when the title contains the search query.
- +3 points when the author contains the search query.

Search results are sorted in descending order, and the API returns the top 10 matching results.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message and storage mode |
| POST | `/checkout` | Checkout a book |
| POST | `/return/{loan_id}` | Return a borrowed book |
| GET | `/books` | Retrieve all books |
| GET | `/loans/{loan_id}` | Retrieve loan details |
| GET | `/books/search?q=python` | Search books |
| GET | `/stats` | View cache statistics |

## Example API Requests

### Checkout a Book

POST `/checkout`

```json
{
  "isbn": "ISBN001",
  "borrower_name": "Rahul"
}
```

### Search Books

GET `/books/search?q=Python`

### Get All Books

GET `/books`

### Return a Book

POST `/return/{loan_id}`

### Cache Statistics

GET `/stats`

Example response:

```json
{
  "storage": "sqlite",
  "cache": {
    "hits": 1,
    "misses": 1,
    "size": 1
  }
}
```

## Installation

Clone the repository:

```bash
git clone https://github.com/khushii255/library-lending-service.git
cd library-lending-service
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

For in-memory storage:

```bash
python -m uvicorn main:app --reload
```

For SQLite storage on Windows CMD:

```cmd
set LIBRARY_STORAGE=sqlite
set LIBRARY_DB_PATH=app_library.db
python -m uvicorn main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

## Run Tests

Execute the complete test suite:

```bash
python -m pytest -v
```

### Test Results

Latest test execution:

**20 tests passed.**

Coverage includes:
- Library service unit tests.
- REST API tests.
- SQLite repository tests.
- SQLite integration tests.
- LRU cache tests.
- Repeated search cache tests.
- Concurrent checkout safety tests.

## Author

Khushi Trivedi

GitHub: https://github.com/khushii255/library-lending-service
