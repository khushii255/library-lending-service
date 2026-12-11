
# Library Lending Service

## About the Project

Library Lending Service is a beginner-friendly Python project
that manages books, physical copies, and borrowing operations.

It allows users to:
- Store book information.
- Manage multiple copies of books.
- Checkout available books.
- Return borrowed books.
- Track loan due dates.
- Handle errors when books are unavailable or loans are invalid.

## Technologies Used

- Python
- Dataclasses
- Pytest
- In-memory storage using dictionaries

## Project Structure

library-lending-service/
- models.py
- store.py
- library_service.py
- test_library.py
- requirements.txt
- README.md

## Features

1. Book and Copy management.
2. In-memory repositories.
3. Book checkout with a 14-day due date.
4. Book return functionality.
5. Custom exception handling.
6. Unit testing using Pytest.

## Installation

Install the required package:

    python -m pip install -r requirements.txt

## Run Tests

Execute:

    python -m pytest -v

## Author

Khushi Trivedi
