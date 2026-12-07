
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


train = load_csv(ROOT / "data/splits/train.csv")
frozen = load_csv(ROOT / "data/frozen_test.csv")

# Group training records by normalised text
train_groups = defaultdict(list)

for row in train:
    train_groups[normalize_text(row["text"])].append(row)

# Find overlaps with frozen test
print("========== FROZEN TEST OVERLAP ==========")

overlap_count = 0

for test_row in frozen:
    text = normalize_text(test_row["text"])

    if text in train_groups:
        for train_row in train_groups[text]:
            overlap_count += 1

            print("\nTraining ID:", train_row["id"])
            print("Training text:", train_row["text"])
            print("Training queue:", train_row["queue"])

            print("Frozen ID:", test_row["id"])
            print("Frozen text:", test_row["text"])
            print("Frozen queue:", test_row["queue"])
            print("Frozen source:", test_row["source"])

            print("----------------------------------")

print("\nTotal matching record pairs:", overlap_count)
