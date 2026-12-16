
from models import Book, Copy


def seed_books(book_repository):
    books = [
        Book("The Great Gatsby", "F. Scott Fitzgerald", "ISBN001"),
        Book("The Great Gatsby", "F. Scott Fitzgerald", "ISBN002"),
        Book("The Great Adventure", "John Smith", "ISBN003"),
        Book("The Great Railway Bazaar", "Paul Theroux", "ISBN004"),
        Book("Python Programming", "John Zelle", "ISBN005"),
        Book("Learning Python", "Mark Lutz", "ISBN006"),
        Book("Python Crash Course", "Eric Matthes", "ISBN007"),
        Book("Java Programming", "James Gosling", "ISBN008"),
        Book("Effective Java", "Joshua Bloch", "ISBN009"),
        Book("Java: The Complete Reference", "Herbert Schildt", "ISBN010"),
        Book("Clean Code", "Robert C. Martin", "ISBN011"),
        Book("Clean Architecture", "Robert C. Martin", "ISBN012"),
        Book("The Art of Programming", "Donald Knuth", "ISBN013"),
        Book("The Art of Computer Programming", "Donald Knuth", "ISBN014"),
        Book("Data Structures and Algorithms", "Mark Allen Weiss", "ISBN015"),
        Book("Introduction to Algorithms", "Thomas Cormen", "ISBN016"),
        Book("The Pragmatic Programmer", "Andrew Hunt", "ISBN017"),
        Book("Web Development with Python", "John Smith", "ISBN018"),
        Book("The Complete Guide to Java", "John Smith", "ISBN019"),
        Book("Database System Concepts", "Abraham Silberschatz", "ISBN020"),
        Book("Python", "Guido van Rossum", "ISBN021")
    ]

    for book in books:
        book_repository.add(book)

        copy = Copy(
            copy_id="COPY-" + book.isbn,
            book=book,
            is_available=True
        )

        book_repository.add_copy(copy)
