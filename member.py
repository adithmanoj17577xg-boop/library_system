"""Member module: defines the Member class."""

from exceptions import BorrowLimitError


class Member:
    """A registered library member.

    Attributes:
        member_id (str): Unique identifier of the member.
        name (str): Full name.
        email (str): Contact e-mail address.
        max_books (int): How many books the member may hold at once.
        borrowed_isbns (list): ISBNs of the books the member holds now.
    """

    def __init__(self, member_id, name, email, max_books=3):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.max_books = max_books
        # Not stored in members.csv: rebuilt from the open loans when the
        # program starts, so the two files can never disagree.
        self.borrowed_isbns = []

    def can_borrow(self):
        """Return True if the member is below their borrowing limit."""
        return len(self.borrowed_isbns) < self.max_books

    def add_book(self, isbn):
        """Record that the member has borrowed the book with this ISBN.

        Raises:
            BorrowLimitError: If the member already holds max_books books.
        """
        if not self.can_borrow():
            raise BorrowLimitError(
                f"{self.name} has reached the limit of "
                f"{self.max_books} books."
            )
        self.borrowed_isbns.append(isbn)

    def remove_book(self, isbn):
        """Remove a returned book from the member's list."""
        if isbn in self.borrowed_isbns:
            self.borrowed_isbns.remove(isbn)

    def to_csv_row(self):
        """Return the member as a list of strings for writing to CSV."""
        return [self.member_id, self.name, self.email, str(self.max_books)]

    @classmethod
    def from_csv_row(cls, row):
        """Create a Member from a CSV row (the opposite of to_csv_row)."""
        member_id, name, email, max_books = row
        return cls(member_id, name, email, int(max_books))

    def __str__(self):
        return (
            f"{self.member_id} | {self.name} | {self.email} | "
            f"{len(self.borrowed_isbns)}/{self.max_books} books"
        )
