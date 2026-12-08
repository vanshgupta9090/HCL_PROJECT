import csv
from collections import Counter
from datetime import datetime

INPUT_FILE = "expenses_raw.csv"
OUTPUT_FILE = "expenses_cleaned.csv"

def categorize(description):
    text = description.lower()

    rules = {
        "Food": ["swiggy", "restaurant", "food delivery", "coffee", "big bazaar", "grocery"],
        "Transport": ["metro", "bus", "petrol", "cab"],
        "Utilities": ["electricity", "water bill", "internet"],
        "Shopping": ["amazon", "online shopping", "clothing", "book purchase", "notebook"],
        "Health": ["pharmacy", "medicine"],
        "Entertainment": ["movie"],
        "Fitness": ["gym"]
    }

    for category, keywords in rules.items():
        if any(word in text for word in keywords):
            return category

    return "Uncategorised"

def main():
    cleaned_rows = []

    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            row["expense_date"] = datetime.strptime(
                row["expense_date"], "%Y-%m-%d"
            ).date().isoformat()

            row["amount"] = round(float(row["amount"]), 2)
            row["category"] = categorize(row["description"])
            cleaned_rows.append(row)

    fieldnames = [
        "expense_id", "expense_date", "description", "amount",
        "transaction_type", "payment_method", "category"
    ]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    uncategorised = sum(
        1 for row in cleaned_rows if row["category"] == "Uncategorised"
    )

    print("Cleaning completed successfully.")
    print("Total transactions:", len(cleaned_rows))
    print("Uncategorised transactions:", uncategorised)
    print("Output file:", OUTPUT_FILE)

if __name__ == "__main__":
    main()
