

import os
import sqlite3

DATABASE_NAME = os.getenv("LIBRARY_DB_PATH", "library.db")


def get_connection(db_path=None):
    database_path = db_path or DATABASE_NAME

    connection = sqlite3.connect(
        database_path,
        timeout=10,
        check_same_thread=False
    )
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables(db_path=None):
    connection = get_connection(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS books (
                isbn TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                author TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS copies (
                copy_id TEXT PRIMARY KEY,
                isbn TEXT NOT NULL,
                is_available INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (isbn) REFERENCES books(isbn)
            );

            CREATE TABLE IF NOT EXISTS loans (
                loan_id TEXT PRIMARY KEY,
                copy_id TEXT NOT NULL,
                borrower_name TEXT NOT NULL,
                due_date TEXT NOT NULL,
                returned INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
            );
        """)
        connection.commit()
    finally:
        connection.close()
