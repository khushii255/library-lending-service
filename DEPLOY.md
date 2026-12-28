
# ShelfSpace - Deployment Guide

## 1. Project Overview

ShelfSpace is a Library Lending Service built using Python, FastAPI, and SQLite.

It supports:
- Book management
- Book search with ranking
- Book checkout and returns
- Bulk book import with ISBN deduplication
- SQLite persistence
- LRU search caching
- Request logging
- Health monitoring

## 2. Requirements

- Python 3.14
- pip
- Git

## 3. Installation

Clone the repository:

```bash
git clone https://github.com/khushii255/library-lending-service.git
cd library-lending-service
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 4. Environment Variables

| Variable | Description | Default |
|---|---|---|
| LIBRARY_STORAGE | Storage backend: memory or sqlite | memory |
| LIBRARY_DB_PATH | SQLite database file path | library.db |

For SQLite storage:

Windows CMD:

```cmd
set LIBRARY_STORAGE=sqlite
set LIBRARY_DB_PATH=library.db
```

## 5. Database Initialization

When SQLite storage is enabled, the application calls `create_tables()` during startup.

This automatically creates the required books, copies, and loans tables if they do not already exist.

No separate migration command is currently required.

## 6. Run the Application

Development:

```bash
python -m uvicorn main:app --reload
```

Production:

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## 7. Run Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The tests cover:
- API functionality
- Checkout and returns
- Search ranking
- SQLite persistence
- Concurrent checkout protection
- LRU caching
- Bulk import and duplicate ISBN handling

## 8. Continuous Integration

GitHub Actions automatically runs the test suite on:
- Every push to the main branch
- Every pull request targeting main

The CI workflow installs dependencies and executes pytest.

Workflow location:

`.github/workflows/ci.yml`

## 9. Bulk Book Import

Endpoint:

`POST /books/import`

Accepts a JSON list containing title, author, and ISBN.

The endpoint uses a set of ISBNs to avoid duplicate entries and returns the number of added books and skipped duplicates.

## 10. Health Monitoring

Endpoint:

`GET /health`

Returns application health, storage type, database connectivity status, and search cache size.
