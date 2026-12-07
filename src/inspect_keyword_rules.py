
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

RULES_FILE = ROOT / "client" / "keyword_rules.csv"

with open(
    RULES_FILE,
    newline="",
    encoding="utf-8"
) as file:

    reader = csv.DictReader(file)

    print("========== KEYWORD RULES ==========")

    # Display column names
    print("\nCOLUMNS:")
    print(reader.fieldnames)

    # Display first 15 rules
    print("\nFIRST 15 RULES:")

    for number, row in enumerate(reader, start=1):
        print(f"\nRule {number}:")
        for column, value in row.items():
            print(f"{column}: {value}")

        if number == 15:
            break
