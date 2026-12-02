import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_NAME = Path(__file__).resolve().with_name("booktrack.db")
ALLOWED_STATUSES = ("To Read", "Reading", "Finished")


@contextmanager
def connect_db():
    """Manage database transactions and close the connection."""
    connection = sqlite3.connect(DATABASE_NAME)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_table():
    """Create the books table if it does not already exist."""
    with connect_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)


def add_book():
    print("\n--- Add a Book ---")
    title = input("Book title: ").strip()
    author = input("Author: ").strip()
    genre = input("Genre: ").strip()

    if not title or not author or not genre:
        print("Title, author, and genre cannot be empty.")
        return

    status = input("Reading status (To Read / Reading / Finished): ").strip().title()

    if status not in ALLOWED_STATUSES:
        print("Invalid status. The book was not added.")
        print("Choose: To Read, Reading, or Finished.")
        return

    with connect_db() as connection:
        connection.execute(
            "INSERT INTO books (title, author, genre, status) VALUES (?, ?, ?, ?)",
            (title, author, genre, status)
        )

    print("Book added successfully.")


def view_books():
    print("\n--- Your Books ---")
    with connect_db() as connection:
        books = connection.execute(
            "SELECT id, title, author, genre, status FROM books ORDER BY id"
        ).fetchall()

    if not books:
        print("No books found. Add your first book!")
        return

    print("-" * 78)
    print(f"{'ID':<5}{'TITLE':<23}{'AUTHOR':<20}{'GENRE':<15}{'STATUS'}")
    print("-" * 78)

    for book in books:
        book_id, title, author, genre, status = book
        print(f"{book_id:<5}{title[:21]:<23}{author[:18]:<20}{genre[:13]:<15}{status}")

    print("-" * 78)


def update_book():
    print("\n--- Update a Book ---")
    try:
        book_id = int(input("Enter the ID of the book to update: "))
        if book_id <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    with connect_db() as connection:
        book = connection.execute(
            "SELECT id, title, author, genre, status FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if book is None:
            print("Book not found.")
            return

        print("Press Enter to keep the current value.")
        title = input(f"Title [{book[1]}]: ").strip() or book[1]
        author = input(f"Author [{book[2]}]: ").strip() or book[2]
        genre = input(f"Genre [{book[3]}]: ").strip() or book[3]
        status = input(f"Status [{book[4]}] (To Read / Reading / Finished): ").strip()
        status = status.title() if status else book[4]

        if status not in ALLOWED_STATUSES:
            print("Invalid status. No changes were saved.")
            return

        connection.execute(
            """UPDATE books
               SET title = ?, author = ?, genre = ?, status = ?
               WHERE id = ?""",
            (title, author, genre, status, book_id)
        )

    print("Book updated successfully.")


def delete_book():
    print("\n--- Delete a Book ---")
    try:
        book_id = int(input("Enter the ID of the book to delete: "))
        if book_id <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    with connect_db() as connection:
        cursor = connection.execute(
            "DELETE FROM books WHERE id = ?",
            (book_id,)
        )

    if cursor.rowcount == 0:
        print("Book not found.")
    else:
        print("Book deleted successfully.")


def show_menu():
    print("\n========== BOOKTRACK ==========")
    print("1. Add a book")
    print("2. View all books")
    print("3. Update a book")
    print("4. Delete a book")
    print("5. Exit")
    print("===============================")


def main():
    create_table()
    print("Welcome to BookTrack!")

    actions = {
        "1": add_book,
        "2": view_books,
        "3": update_book,
        "4": delete_book,
    }

    while True:
        show_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "5":
            print("Thank you for using BookTrack. Goodbye!")
            break

        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Please select a number from 1 to 5.")
            continue

        try:
            action()
        except sqlite3.Error as error:
            print(f"Database error: {error}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
    except sqlite3.Error as error:
        print(f"Database error: {error}")
        raise SystemExit(1) from error
