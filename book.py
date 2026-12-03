"""Book module: defines the Book class."""


class Book:
    """A single book in the library catalogue.

    Attributes:
        isbn (str): Unique identifier of the book.
        title (str): Title of the book.
        author (str): Author's name.
        year (int): Year of publication.
        is_available (bool): True if the book is on the shelf.
    """

    def __init__(self, isbn, title, author, year, is_available=True):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.year = year
        self.is_available = is_available

    def mark_borrowed(self):
        """Mark the book as borrowed."""
        self.is_available = False

    def mark_returned(self):
        """Mark the book as back on the shelf."""
        self.is_available = True

    def matches(self, keyword):
        """Return True if the keyword appears in the title or author.

        The search ignores upper and lower case.
        """
        keyword = keyword.lower()
        return keyword in self.title.lower() or keyword in self.author.lower()

    def to_csv_row(self):
        """Return the book as a list of strings for writing to CSV."""
        return [
            self.isbn,
            self.title,
            self.author,
            str(self.year),
            str(self.is_available),
        ]

    @classmethod
    def from_csv_row(cls, row):
        """Create a Book from a CSV row (the opposite of to_csv_row)."""
        isbn, title, author, year, is_available = row
        return cls(isbn, title, author, int(year), is_available == "True")

    def __str__(self):
        if self.is_available:
            status = "Available"
        else:
            status = "Borrowed"
        return (
            f"{self.isbn} | {self.title} | {self.author} | "
            f"{self.year} | {status}"
        )
