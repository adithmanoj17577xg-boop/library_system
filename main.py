"""Menu-driven command-line interface for the Library Management System.

Run with:  python main.py
"""

import os

from book import Book
from exceptions import LibraryError
from library import Library
from member import Member

# The data folder sits next to this file, wherever Python is started from.
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

MENU = """
========== LIBRARY MENU ==========
 1. List all books
 2. Search books
 3. Add a book
 4. Register a member
 5. List all members
 6. Borrow a book
 7. Return a book
 8. Show a member's loans
 9. Show overdue loans
 0. Save and exit
=================================="""


def ask_text(prompt):
    """Ask until the user types something that is not empty."""
    while True:
        answer = input(prompt).strip()
        if answer:
            return answer
        print("This field cannot be empty.")


def ask_int(prompt, minimum, maximum):
    """Ask until the user types a whole number in the allowed range."""
    while True:
        answer = input(prompt).strip()
        try:
            number = int(answer)
        except ValueError:
            print("Please enter a whole number.")
            continue
        if minimum <= number <= maximum:
            return number
        print(f"Please enter a number between {minimum} and {maximum}.")


def print_list(items, empty_message):
    """Print each item on its own line, or a message if there are none."""
    if not items:
        print(empty_message)
    for item in items:
        print(item)


def add_book(library):
    """Collect book details from the user and add the book."""
    isbn = ask_text("ISBN: ")
    title = ask_text("Title: ")
    author = ask_text("Author: ")
    year = ask_int("Year: ", 1000, 2100)
    library.add_book(Book(isbn, title, author, year))
    print(f"Added '{title}'.")


def register_member(library):
    """Collect member details from the user and register the member."""
    member_id = ask_text("Member ID: ")
    name = ask_text("Name: ")
    email = ask_text("E-mail: ")
    library.register_member(Member(member_id, name, email))
    print(f"Registered {name}.")


def borrow_book(library):
    """Lend a book to a member."""
    isbn = ask_text("ISBN of the book: ")
    member_id = ask_text("Member ID: ")
    loan = library.borrow_book(isbn, member_id)
    print(f"Done. Please return it by {loan.due_date}.")


def return_book(library):
    """Take a book back and show any fine."""
    isbn = ask_text("ISBN of the book: ")
    member_id = ask_text("Member ID: ")
    fine = library.return_book(isbn, member_id)
    if fine > 0:
        print(f"Book returned late. Fine due: EUR {fine:.2f}")
    else:
        print("Book returned on time. Thank you!")


def run_menu(library):
    """Show the menu again and again until the user chooses 0."""
    while True:
        print(MENU)
        choice = ask_int("Choose an option: ", 0, 9)

        # Every LibraryError (book not found, limit reached, ...) is
        # caught here, shown to the user, and the menu simply continues.
        try:
            if choice == 1:
                print_list(list(library.books.values()), "No books yet.")
            elif choice == 2:
                keyword = ask_text("Search for (title or author): ")
                print_list(library.search_books(keyword), "No matches.")
            elif choice == 3:
                add_book(library)
            elif choice == 4:
                register_member(library)
            elif choice == 5:
                print_list(list(library.members.values()), "No members.")
            elif choice == 6:
                borrow_book(library)
            elif choice == 7:
                return_book(library)
            elif choice == 8:
                member_id = ask_text("Member ID: ")
                print_list(library.get_member_loans(member_id),
                           "This member has no loans.")
            elif choice == 9:
                print_list(library.get_overdue_loans(),
                           "No overdue loans.")
            elif choice == 0:
                return
        except LibraryError as error:
            print(f"Error: {error}")


def main():
    """Load the data, run the menu, and always save before quitting."""
    library = Library(DATA_DIR)
    library.load_data()
    print(f"Loaded {len(library.books)} books and "
          f"{len(library.members)} members.")

    # Ctrl+C raises KeyboardInterrupt, and closing the input raises
    # EOFError. Catching both means the data is still saved.
    try:
        run_menu(library)
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped early.")

    library.save_data()
    print("Data saved. Goodbye!")


if __name__ == "__main__":
    main()
