"""Loan module: defines the Loan class that links a book to a member."""

from datetime import date, timedelta


class Loan:
    """One borrowing of one book by one member.

    The loan stores IDs (not whole objects) so it can be saved to a CSV
    file as plain text.

    Attributes:
        loan_id (int): Unique number of the loan.
        isbn (str): ISBN of the borrowed book.
        member_id (str): ID of the member who borrowed it.
        borrow_date (date): Day the book was taken out.
        due_date (date): Day the book must be returned by.
        return_date (date or None): Day it came back, None if still out.
    """

    LOAN_PERIOD_DAYS = 14
    FINE_PER_DAY = 0.50  # euros

    def __init__(self, loan_id, isbn, member_id, borrow_date=None,
                 due_date=None, return_date=None):
        if borrow_date is None:
            borrow_date = date.today()
        if due_date is None:
            due_date = borrow_date + timedelta(days=self.LOAN_PERIOD_DAYS)
        self.loan_id = loan_id
        self.isbn = isbn
        self.member_id = member_id
        self.borrow_date = borrow_date
        self.due_date = due_date
        self.return_date = return_date

    def is_returned(self):
        """Return True if the book has been brought back."""
        return self.return_date is not None

    def days_overdue(self):
        """Return how many days late the loan is (0 if not late).

        For a returned loan the return date is used instead of today, so
        the fine stays fixed after the book comes back.
        """
        if self.is_returned():
            end = self.return_date
        else:
            end = date.today()
        late = (end - self.due_date).days
        return max(late, 0)

    def is_overdue(self):
        """Return True if the book is still out and past its due date."""
        return not self.is_returned() and self.days_overdue() > 0

    def calculate_fine(self):
        """Return the late fee in euros for this loan."""
        return self.days_overdue() * self.FINE_PER_DAY

    def close(self, return_date=None):
        """Mark the loan as returned and return the fine owed."""
        if return_date is None:
            return_date = date.today()
        self.return_date = return_date
        return self.calculate_fine()

    def to_csv_row(self):
        """Return the loan as a list of strings for writing to CSV."""
        if self.is_returned():
            returned = self.return_date.isoformat()
        else:
            returned = ""
        return [
            str(self.loan_id),
            self.isbn,
            self.member_id,
            self.borrow_date.isoformat(),
            self.due_date.isoformat(),
            returned,
        ]

    @classmethod
    def from_csv_row(cls, row):
        """Create a Loan from a CSV row (the opposite of to_csv_row)."""
        loan_id, isbn, member_id, borrowed, due, returned = row
        if returned:
            return_date = date.fromisoformat(returned)
        else:
            return_date = None
        return cls(
            int(loan_id),
            isbn,
            member_id,
            date.fromisoformat(borrowed),
            date.fromisoformat(due),
            return_date,
        )

    def __str__(self):
        if self.is_returned():
            status = f"returned {self.return_date}"
        elif self.is_overdue():
            status = (
                f"OVERDUE {self.days_overdue()} days, "
                f"fine EUR {self.calculate_fine():.2f}"
            )
        else:
            status = "on loan"
        return (
            f"Loan {self.loan_id} | {self.isbn} | {self.member_id} | "
            f"due {self.due_date} | {status}"
        )
