"""Storage module: small helper functions for reading and writing CSV.

Keeping file handling here means the Library class never has to deal
with opening files directly, and the CSV logic lives in one place.
"""

import csv
import os


def read_rows(path):
    """Read a CSV file and return its data rows (without the header).

    Returns an empty list if the file does not exist yet, so the program
    can start with no data instead of crashing.
    """
    try:
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.reader(file)
            next(reader, None)  # skip the header row
            return [row for row in reader if row]  # ignore blank lines
    except FileNotFoundError:
        print(f"Note: '{path}' not found, starting with no records.")
        return []


def write_rows(path, header, rows):
    """Write a header and a list of rows to a CSV file.

    The folder is created first if it does not exist.
    """
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)
