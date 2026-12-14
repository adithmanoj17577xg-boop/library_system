# Library Management System

A command-line Python program for a small library. Staff can manage the
book catalogue and members, lend and take back books, and track overdue
loans and late fees. All data is saved to CSV files, so it is kept
between runs.

Built for module B100 *Introduction to Computer Programming with Python*,
Gisma University of Applied Sciences.

**Module:** Introduction to Computer Programming with Python – Gisma University of Applied Sciences
**Author:** Adith Manoj (Student ID:GH1050168)


## Requirements

- Python 3.8 or newer
- No external packages; the program only uses the standard library
  (`csv`, `os`, `datetime`, `unittest`)

## Installation

```bash
git clone https://github.com/adithmanoj17577xg-boop/library_system.git
cd library_system
```

## How to run

```bash
python main.py
```

On macOS/Linux you may need `python3 main.py`.

To run the automated tests (from the project folder):

```bash
python -m unittest discover tests
```

## Example usage

```
Loaded 8 books and 3 members.

========== LIBRARY MENU ==========
 1. List all books
 2. Search books
 ...
 0. Save and exit
==================================
Choose an option: 5
M001 | Anna Schmidt | anna.schmidt@example.com | 0/3 books
M002 | Lukas Weber | lukas.weber@example.com | 1/3 books
M003 | Sara Khan | sara.khan@example.com | 1/2 books

Choose an option: 6
ISBN of the book: 9780141439518
Member ID: M003
Done. Please return it by 2026-12-09.

Choose an option: 6
ISBN of the book: 9780132350884
Member ID: M003
Error: Sara Khan has reached the limit of 2 books.

Choose an option: 9
Loan 2 | 9780451524935 | M002 | due 2026-11-03 | OVERDUE 22 days, fine EUR 11.00

Choose an option: abc
Please enter a whole number.

Choose an option: 0
Data saved. Goodbye!
```

If you press Ctrl+C instead of choosing 0, the program prints
`Program stopped early.` and still saves your data before it closes.

## Key features

- List, search (by title or author) and add books
- Register and list members
- Borrow books with a 14-day loan period and a per-member limit
- Return books with an automatic late fee (EUR 0.50 per day)
- Show a member's loan history and all overdue loans
- Data loaded from and saved to CSV files
- Data is saved on exit, even if the program is stopped with Ctrl+C
- Invalid input and rule violations are reported without crashing
- Corrupted CSV rows are skipped with a warning

## How the code is organised

Each class lives in its own file, and only `main.py` talks to the user:

- `main.py` shows the menu and asks for input. It calls methods on a
  `Library` object.
- `Library` (in `library.py`) keeps all books, members and loans and
  checks the rules, for example that a book is on the shelf and that the
  member is below their limit.
- `Book`, `Member` and `Loan` each hold the data for one record and know
  how to turn themselves into a CSV row and back.
- `storage.py` is the only place that opens files.
- When something goes wrong on purpose (unknown ISBN, limit reached, ...)
  the code raises an exception from `exceptions.py`. `main.py` catches
  it, prints the message, and shows the menu again.

Which books each member is holding is not saved in `members.csv`. It is
worked out from the open loans in `loans.csv` every time the program
starts, so the two files cannot disagree.

## Files

| File | Purpose |
|------|---------|
| `main.py` | Menu-driven user interface (entry point) |
| `library.py` | `Library` class: manages all records and applies the rules |
| `book.py` | `Book` class |
| `member.py` | `Member` class |
| `loan.py` | `Loan` class: due dates, overdue checks, fines |
| `storage.py` | Helper functions for reading and writing CSV files |
| `exceptions.py` | Custom exception classes |
| `data/books.csv` | Sample book catalogue |
| `data/members.csv` | Sample members |
| `data/loans.csv` | Sample loan history |
| `tests/test_library.py` | Automated unit tests (17 tests) |
| `.gitignore` | Files Git should not track (cache files, editor settings, PDFs and slides) |
