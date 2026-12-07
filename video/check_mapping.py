
import csv

mapping_file = "client/intent_to_queue.csv"

target_intents = [
    "pending_top_up",
    "top_up_reverted"
]

with open(mapping_file, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        if row["intent"] in target_intents:
            print(
                "Intent:", row["intent"],
                "| Queue:", row["queue"]
            )
