
import csv
import sys
from pathlib import Path

# Make src modules importable
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from keyword_router import load_rules, predict


VAL_FILE = ROOT / "data" / "splits" / "val.csv"

PRED_FILE = (
    ROOT / "results" / "val" / "keyword.csv"
)


def generate_predictions():

    # Load validation messages
    with open(
        VAL_FILE,
        newline="",
        encoding="utf-8"
    ) as file:

        validation_rows = list(csv.DictReader(file))

    # Load keyword rules once
    rules = load_rules()

    predictions = []

    # Predict the queue for every validation message
    for row in validation_rows:

        message_id = row["id"]
        message_text = row["text"]

        predicted_queue = predict(
            message_text,
            rules
        )

        predictions.append({
            "id": message_id,
            "queue": predicted_queue
        })

    # Create output directory
    PRED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Save predictions
    with open(
        PRED_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=["id", "queue"]
        )

        writer.writeheader()
        writer.writerows(predictions)

    print("KEYWORD PREDICTIONS GENERATED")
    print("Validation messages:", len(validation_rows))
    print("Predictions created:", len(predictions))
    print("Output file:", PRED_FILE)


if __name__ == "__main__":
    generate_predictions()
