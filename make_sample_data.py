"""Writes the synthetic CSV files. All suppliers and GSTINs are made up."""
import csv
from decimal import Decimal
from pathlib import Path

from itcguard.matching import COLUMNS, gstin_check_char


def gstin(state, pan):
    first = f"{state}{pan}1Z"
    return first + gstin_check_char(first)


A = (gstin("29", "AAAPA1111A"), "Sample Steel Traders")
B = (gstin("29", "BBBPB2222B"), "Demo Office Supplies")
C = (gstin("27", "CCCPC3333C"), "Example Logistics")
D = (gstin("07", "DDDPD4444D"), "Test Electricals")


def row(s, number, day, taxable, inter=False):
    gst = Decimal(taxable) * Decimal("0.18")
    igst, half = (gst, Decimal(0)) if inter else (Decimal(0), gst / 2)
    return [*s, number, day, f"{Decimal(taxable):.2f}", f"{igst:.2f}", f"{half:.2f}", f"{half:.2f}"]


books = [
    row(A, "INV/001/26-27", "02-11-2026", 10000),
    row(A, "INV/002/26-27", "05-11-2026", 25000),
    row(A, "INV/003/26-27", "09-11-2026", 5000),
    row(B, "DOS-101", "03-11-2026", 4000),
    row(B, "DOS-102", "07-11-2026", 8000),
    row(B, "DOS-103", "12-11-2026", 1500),
    row(B, "DOS-103", "12-11-2026", 1500),
    row(C, "EL/55", "04-11-2026", 20000, inter=True),
    row(C, "EL/56", "15-11-2026", 12000, inter=True),
    row(C, "EL/57", "18-11-2026", 7000, inter=True),
    row(D, "TE-9001", "20-11-2026", 3000, inter=True),
    row(D, "TE-9002", "22-11-2026", 6500, inter=True),
]
portal = [
    row(A, "INV-1", "02-11-2026", 10000),
    row(A, "INV-2", "05-11-2026", 2500),
    row(B, "DOS-101", "03-11-2026", 4000),
    row(B, "DOS-102", "07-11-2026", 8000, inter=True),
    row(B, "DOS-103", "12-11-2026", 1500),
    row(C, "EL/55", "04-11-2026", 20000, inter=True),
    row(C, "EL/0056", "15-11-2026", 12000, inter=True),
    row(C, "EXL-700", "18-11-2026", 7000, inter=True),
    row(D, "TE-9001", "20-11-2026", 3000, inter=True),
    row(D, "TE-9050", "28-11-2026", 9000, inter=True),
]

if __name__ == "__main__":
    folder = Path(__file__).parent / "sample_data"
    folder.mkdir(exist_ok=True)
    for name, rows in (("purchase_register.csv", books), ("gstr2b.csv", portal)):
        with open(folder / name, "w", newline="") as f:
            csv.writer(f).writerows([COLUMNS, *rows])
