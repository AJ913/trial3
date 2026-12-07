
import csv
import re
from pathlib import Path
from collections import Counter, defaultdict
from sklearn.model_selection import StratifiedGroupKFold

# Find the project root
ROOT = Path(__file__).resolve().parent.parent

# File locations
TRAIN_FILE = ROOT / "data" / "raw" / "banking77_train.csv"
MAP_FILE = ROOT / "client" / "intent_to_queue.csv"


def normalize_text(text):
    """
    Normalise text before comparing messages.
    """
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_training_data():
    with open(TRAIN_FILE, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_intent_map():
    with open(MAP_FILE, newline="", encoding="utf-8") as file:
        return {
            row["intent"]: row["queue"]
            for row in csv.DictReader(file)
        }


def audit_data():
    rows = load_training_data()
    intent_map = load_intent_map()

    print("TOTAL TRAINING MESSAGES:", len(rows))

    # Count messages per intent
    intent_counts = Counter(
        row["category"] for row in rows
    )

    print("\nNUMBER OF INTENTS:", len(intent_counts))
    print("\nSMALLEST FIVE INTENTS:")

    for intent, count in intent_counts.most_common()[:-6:-1]:
        print(intent, count)

    print("\nLARGEST FIVE INTENTS:")

    for intent, count in intent_counts.most_common(5):
        print(intent, count)

    # Count messages per queue using the official map
    queue_counts = Counter()

    for row in rows:
        intent = row["category"]
        queue = intent_map.get(intent)

        if queue is None:
            raise ValueError(f"Missing intent mapping: {intent}")

        queue_counts[queue] += 1

    print("\nMESSAGES PER QUEUE:")

    for queue, count in queue_counts.most_common():
        print(queue, count)

    # Group messages by normalised text
    text_groups = defaultdict(list)

    for row in rows:
        text = normalize_text(row["text"])
        text_groups[text].append(row["category"])

    # Find repeated messages
    repeated_groups = {
        text: intents
        for text, intents in text_groups.items()
        if len(intents) > 1
    }

    # Find repeated messages with conflicting intents
    conflicting_groups = {
        text: intents
        for text, intents in repeated_groups.items()
        if len(set(intents)) > 1
    }

    repeated_rows = sum(
        len(intents) for intents in repeated_groups.values()
    )

    print("\nDUPLICATE AUDIT")
    print("Unique normalised messages:", len(text_groups))
    print("Repeated message groups:", len(repeated_groups))
    print("Rows belonging to repeated groups:", repeated_rows)
    print("Conflicting-intent groups:", len(conflicting_groups))

    print("\nEXAMPLES OF CONFLICTS:")

    for text, intents in list(conflicting_groups.items())[:5]:
        print("\nMessage:", text)
        print("Intents:", intents)


def inspect_conflicts():
    rows = load_training_data()

    groups = defaultdict(list)

    for index, row in enumerate(rows):
        normalised = normalize_text(row["text"])

        groups[normalised].append({
            "row_number": index + 2,
            "original_text": row["text"],
            "intent": row["category"]
        })

    print("\n========== CONFLICTING RECORDS ==========")

    found_conflict = False

    for text, records in groups.items():
        intents = {
            record["intent"] for record in records
        }

        if len(records) > 1 and len(intents) > 1:
            found_conflict = True

            print("\nNormalised message:", text)

            for record in records:
                print("CSV row:", record["row_number"])
                print("Original text:", record["original_text"])
                print("Intent:", record["intent"])
                print("------------------------------")

    if not found_conflict:
        print("No conflicting records found.")


# -----------------------------------------
# FIXED TRAIN / VALIDATION SPLIT
# -----------------------------------------

RANDOM_SEED = 42
N_SPLITS = 5


def build_split():

    print("\n========== BUILDING DATA SPLIT ==========")

    # Load original Banking77 training data
    rows = load_training_data()

    # Load official intent-to-queue mapping
    intent_map = load_intent_map()

    texts = []
    intents = []
    queues = []
    groups = []

    # Prepare messages, labels and duplicate groups
    for row in rows:

        text = row["text"]
        intent = row["category"]

        if intent not in intent_map:
            raise ValueError(
                f"Missing intent mapping: {intent}"
            )

        queue = intent_map[intent]

        texts.append(text)
        intents.append(intent)
        queues.append(queue)

        # Identical normalised text gets the same group
        groups.append(normalize_text(text))

    # Stratified group-based five-fold split
    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_SEED
    )

    # Use the first fold as validation
    train_indices, val_indices = next(
        splitter.split(
            texts,
            intents,
            groups=groups
        )
    )

    # Prepare output folders
    split_dir = ROOT / "data" / "splits"
    split_dir.mkdir(parents=True, exist_ok=True)

    train_path = split_dir / "train.csv"
    val_path = split_dir / "val.csv"

    # Write training CSV
    with open(
        train_path, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(["id", "text", "queue"])

        for index in train_indices:
            writer.writerow([
                f"B77-{index + 1:05d}",
                texts[index],
                queues[index]
            ])

    # Write Banking77 validation rows
    validation_rows = []

    for index in val_indices:
        validation_rows.append([
            f"B77-{index + 1:05d}",
            texts[index],
            queues[index]
        ])

    # Add all 100 official OOS validation examples
    oos_path = ROOT / "data" / "oos_val.csv"

    with open(
        oos_path, newline="", encoding="utf-8"
    ) as file:

        oos_rows = csv.DictReader(file)

        for number, row in enumerate(oos_rows, start=1):
            validation_rows.append([
                f"OOSV-{number:04d}",
                row["text"],
                row["queue"]
            ])

    # Write complete validation CSV
    with open(
        val_path, "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(["id", "text", "queue"])
        writer.writerows(validation_rows)

    # Display split information
    print("Random seed:", RANDOM_SEED)
    print("Stratification: intent")
    print("Grouping: normalised message text")
    print("Training rows:", len(train_indices))
    print(
        "Banking77 validation rows:",
        len(val_indices)
    )
    print("OOS validation rows: 100")
    print("Total validation rows:", len(validation_rows))

    print("\nFiles created:")
    print(train_path)
    print(val_path)


if __name__ == "__main__":
    audit_data()
    inspect_conflicts()
    build_split()




