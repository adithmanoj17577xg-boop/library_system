"""Custom exceptions used by the Library Management System.

Every error the library can raise on purpose inherits from LibraryError,
so the menu in main.py can catch all of them with a single except block.
"""


class LibraryError(Exception):
    """Base class for all library-specific errors."""


class BookNotFoundError(LibraryError):
    """Raised when no book exists with the given ISBN."""


class MemberNotFoundError(LibraryError):
    """Raised when no member exists with the given member ID."""


class BookNotAvailableError(LibraryError):
    """Raised when a book cannot be borrowed because it is already out."""


class BorrowLimitError(LibraryError):
    """Raised when a member has reached their maximum number of loans."""


class DuplicateRecordError(LibraryError):
    """Raised when adding a book or member whose ID already exists."""
