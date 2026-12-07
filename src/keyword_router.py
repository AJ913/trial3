
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_FILE = ROOT / "client" / "keyword_rules.csv"


def load_rules():
    """Load the client's keyword rules in priority order."""

    rules = []

    with open(
        RULES_FILE,
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            rules.append({
                "order": int(row["order"]),
                "queue": row["queue"],
                "pattern": re.compile(
                    row["pattern"],
                    flags=re.IGNORECASE
                )
            })

    # Lower order number means higher priority
    rules.sort(key=lambda rule: rule["order"])

    return rules


def predict(message, rules=None):
    """
    Return the first matching queue.
    If no rule matches, return HUMAN.
    """

    if not isinstance(message, str) or not message.strip():
        return "HUMAN"

    if rules is None:
        rules = load_rules()

    for rule in rules:

        if rule["pattern"].search(message):
            return rule["queue"]

    return "HUMAN"


if __name__ == "__main__":

    rules = load_rules()

    test_messages = [
        "Someone stole my card",
        "I cannot withdraw cash from ATM",
        "What is my top-up limit?",
        "My transfer is failing",
        "Why was I charged a fee?",
        "I need to update my address",
        "How do I unblock my PIN?",
        "Hello, how are you?",
        "",
        "I think someone stole my card and I cannot use it"
    ]

    

    print("========== KEYWORD ROUTER TEST ==========")

    for message in test_messages:
        prediction = predict(message, rules)

        print("\nMessage:", repr(message))
        print("Predicted queue:", prediction)
