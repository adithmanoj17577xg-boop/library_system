"""Automated tests for the Library Management System.

Run from the project folder with:  python -m unittest discover tests
"""

import os
import tempfile
import unittest
from datetime import date, timedelta

from book import Book
from exceptions import (
    BookNotAvailableError,
    BookNotFoundError,
    BorrowLimitError,
    DuplicateRecordError,
    LibraryError,
)
from library import Library
from loan import Loan
from member import Member


class TestBook(unittest.TestCase):
    """Tests for the Book class."""

    def test_borrow_and_return(self):
        book = Book("111", "Test Book", "Some Author", 2020)
        book.mark_borrowed()
        self.assertFalse(book.is_available)
        book.mark_returned()
        self.assertTrue(book.is_available)

    def test_search_is_case_insensitive(self):
        book = Book("111", "Python Basics", "Ada Lovelace", 2020)
        self.assertTrue(book.matches("python"))
        self.assertTrue(book.matches("LOVELACE"))
        self.assertFalse(book.matches("java"))

    def test_csv_round_trip(self):
        book = Book("111", "Test Book", "Some Author", 2020, False)
        copy = Book.from_csv_row(book.to_csv_row())
        self.assertEqual(copy.to_csv_row(), book.to_csv_row())


class TestMember(unittest.TestCase):
    """Tests for the Member class."""

    def test_borrow_limit(self):
        member = Member("M1", "Test User", "t@example.com", max_books=1)
        member.add_book("111")
        self.assertFalse(member.can_borrow())
        with self.assertRaises(BorrowLimitError):
            member.add_book("222")

    def test_remove_book(self):
        member = Member("M1", "Test User", "t@example.com")
        member.add_book("111")
        member.remove_book("111")
        self.assertEqual(member.borrowed_isbns, [])


class TestLoan(unittest.TestCase):
    """Tests for the Loan class."""

    def test_default_due_date_is_14_days(self):
        loan = Loan(1, "111", "M1", borrow_date=date(2026, 1, 1))
        self.assertEqual(loan.due_date, date(2026, 1, 15))

    def test_fine_for_late_return(self):
        loan = Loan(1, "111", "M1", borrow_date=date(2026, 1, 1))
        fine = loan.close(return_date=date(2026, 1, 19))  # 4 days late
        self.assertEqual(fine, 2.0)

    def test_no_fine_when_on_time(self):
        loan = Loan(1, "111", "M1", borrow_date=date(2026, 1, 1))
        self.assertEqual(loan.close(return_date=date(2026, 1, 10)), 0)

    def test_is_overdue(self):
        start = date.today() - timedelta(days=30)
        loan = Loan(1, "111", "M1", borrow_date=start)
        self.assertTrue(loan.is_overdue())
        loan.close()
        self.assertFalse(loan.is_overdue())


class TestLibrary(unittest.TestCase):
    """Tests for the Library class, including saving and loading."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.library = Library(self.temp_dir.name)
        self.library.add_book(Book("111", "Book One", "Author A", 2000))
        self.library.add_book(Book("222", "Book Two", "Author B", 2010))
        self.library.register_member(Member("M1", "Ann", "a@example.com"))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_borrow_and_return(self):
        self.library.borrow_book("111", "M1")
        self.assertFalse(self.library.find_book("111").is_available)
        fine = self.library.return_book("111", "M1")
        self.assertEqual(fine, 0)
        self.assertTrue(self.library.find_book("111").is_available)

    def test_cannot_borrow_book_that_is_out(self):
        self.library.register_member(Member("M2", "Ben", "b@example.com"))
        self.library.borrow_book("111", "M1")
        with self.assertRaises(BookNotAvailableError):
            self.library.borrow_book("111", "M2")

    def test_unknown_book(self):
        with self.assertRaises(BookNotFoundError):
            self.library.borrow_book("999", "M1")

    def test_duplicate_isbn(self):
        with self.assertRaises(DuplicateRecordError):
            self.library.add_book(Book("111", "Copy", "Someone", 2001))

    def test_return_book_not_borrowed(self):
        with self.assertRaises(LibraryError):
            self.library.return_book("222", "M1")

    def test_failed_borrow_changes_nothing(self):
        self.library.register_member(
            Member("M2", "Ben", "b@example.com", max_books=0)
        )
        with self.assertRaises(BorrowLimitError):
            self.library.borrow_book("111", "M2")
        self.assertTrue(self.library.find_book("111").is_available)
        self.assertEqual(self.library.loans, [])

    def test_save_and_load(self):
        self.library.borrow_book("111", "M1")
        self.library.save_data()

        reloaded = Library(self.temp_dir.name)
        reloaded.load_data()
        self.assertEqual(len(reloaded.books), 2)
        self.assertFalse(reloaded.find_book("111").is_available)
        self.assertIn("111", reloaded.find_member("M1").borrowed_isbns)
        self.assertEqual(len(reloaded.loans), 1)

    def test_bad_csv_row_is_skipped(self):
        path = os.path.join(self.temp_dir.name, "books.csv")
        with open(path, "w", encoding="utf-8") as file:
            file.write("isbn,title,author,year,is_available\n")
            file.write("333,Good Book,Someone,1999,True\n")
            file.write("444,Bad Book,Someone,not-a-year,True\n")
        reloaded = Library(self.temp_dir.name)
        reloaded.load_data()
        self.assertIn("333", reloaded.books)
        self.assertNotIn("444", reloaded.books)


if __name__ == "__main__":
    unittest.main()
