"""Library module: the Library class that manages books, members, loans."""

import os

import storage
from book import Book
from exceptions import (
    BookNotAvailableError,
    BookNotFoundError,
    DuplicateRecordError,
    LibraryError,
    MemberNotFoundError,
)
from loan import Loan
from member import Member

BOOK_HEADER = ["isbn", "title", "author", "year", "is_available"]
MEMBER_HEADER = ["member_id", "name", "email", "max_books"]
LOAN_HEADER = [
    "loan_id", "isbn", "member_id", "borrow_date", "due_date", "return_date"
]


class Library:
    """Central class that holds all records and applies the rules.

    Attributes:
        data_dir (str): Folder where the CSV files are kept.
        books (dict): Maps ISBN -> Book.
        members (dict): Maps member ID -> Member.
        loans (list): Every Loan ever made, returned or not.
    """

    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.books = {}
        self.members = {}
        self.loans = []

    # ----- books -------------------------------------------------------

    def add_book(self, book):
        """Add a new book to the catalogue.

        Raises:
            DuplicateRecordError: If a book with this ISBN already exists.
        """
        if book.isbn in self.books:
            raise DuplicateRecordError(f"ISBN {book.isbn} already exists.")
        self.books[book.isbn] = book

    def find_book(self, isbn):
        """Return the book with this ISBN.

        Raises:
            BookNotFoundError: If no such book exists.
        """
        if isbn not in self.books:
            raise BookNotFoundError(f"No book with ISBN {isbn}.")
        return self.books[isbn]

    def search_books(self, keyword):
        """Return all books whose title or author contains the keyword."""
        return [book for book in self.books.values() if book.matches(keyword)]

    # ----- members -----------------------------------------------------

    def register_member(self, member):
        """Add a new member.

        Raises:
            DuplicateRecordError: If the member ID is already taken.
        """
        if member.member_id in self.members:
            raise DuplicateRecordError(
                f"Member ID {member.member_id} already exists."
            )
        self.members[member.member_id] = member

    def find_member(self, member_id):
        """Return the member with this ID.

        Raises:
            MemberNotFoundError: If no such member exists.
        """
        if member_id not in self.members:
            raise MemberNotFoundError(f"No member with ID {member_id}.")
        return self.members[member_id]

    # ----- loans -------------------------------------------------------

    def borrow_book(self, isbn, member_id):
        """Lend a book to a member and return the new Loan.

        All checks run before anything changes, so a failed borrow leaves
        the data untouched.
        """
        book = self.find_book(isbn)
        member = self.find_member(member_id)
        if not book.is_available:
            raise BookNotAvailableError(f"'{book.title}' is already out.")
        member.add_book(isbn)  # raises BorrowLimitError if at the limit
        book.mark_borrowed()
        loan = Loan(self._next_loan_id(), isbn, member_id)
        self.loans.append(loan)
        return loan

    def return_book(self, isbn, member_id):
        """Take a book back from a member and return the fine owed."""
        book = self.find_book(isbn)
        member = self.find_member(member_id)
        loan = self._find_active_loan(isbn, member_id)
        if loan is None:
            raise LibraryError(
                f"{member.name} does not have '{book.title}' on loan."
            )
        fine = loan.close()
        member.remove_book(isbn)
        book.mark_returned()
        return fine

    def get_member_loans(self, member_id):
        """Return all loans (past and current) for one member."""
        self.find_member(member_id)  # raises if the member is unknown
        return [loan for loan in self.loans if loan.member_id == member_id]

    def get_overdue_loans(self):
        """Return every loan that is still out and past its due date."""
        return [loan for loan in self.loans if loan.is_overdue()]

    def _find_active_loan(self, isbn, member_id):
        """Return the open loan for this book and member, or None."""
        for loan in self.loans:
            if (loan.isbn == isbn and loan.member_id == member_id
                    and not loan.is_returned()):
                return loan
        return None

    def _next_loan_id(self):
        """Return the next free loan number."""
        if not self.loans:
            return 1
        return max(loan.loan_id for loan in self.loans) + 1

    # ----- saving and loading ------------------------------------------

    def _path(self, filename):
        """Return the full path of a data file."""
        return os.path.join(self.data_dir, filename)

    def load_data(self):
        """Load books, members and loans from the CSV files.

        Rows that cannot be read (wrong number of columns, bad number or
        date) are skipped with a warning instead of stopping the program.
        """
        for row in storage.read_rows(self._path("books.csv")):
            try:
                self.add_book(Book.from_csv_row(row))
            except (ValueError, LibraryError) as error:
                print(f"Skipping a bad row in books.csv: {error}")

        for row in storage.read_rows(self._path("members.csv")):
            try:
                self.register_member(Member.from_csv_row(row))
            except (ValueError, LibraryError) as error:
                print(f"Skipping a bad row in members.csv: {error}")

        for row in storage.read_rows(self._path("loans.csv")):
            try:
                self.loans.append(Loan.from_csv_row(row))
            except ValueError as error:
                print(f"Skipping a bad row in loans.csv: {error}")

        # Rebuild each member's list of borrowed books from open loans.
        for loan in self.loans:
            if not loan.is_returned() and loan.member_id in self.members:
                self.members[loan.member_id].borrowed_isbns.append(loan.isbn)

    def save_data(self):
        """Write all books, members and loans back to the CSV files."""
        storage.write_rows(
            self._path("books.csv"),
            BOOK_HEADER,
            [book.to_csv_row() for book in self.books.values()],
        )
        storage.write_rows(
            self._path("members.csv"),
            MEMBER_HEADER,
            [member.to_csv_row() for member in self.members.values()],
        )
        storage.write_rows(
            self._path("loans.csv"),
            LOAN_HEADER,
            [loan.to_csv_row() for loan in self.loans],
        )
