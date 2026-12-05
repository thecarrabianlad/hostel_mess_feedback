"""
Hostel Mess Feedback Analyzer
Course: Computational Thinking and Programming (2026CSAE100)

A menu-driven Python application that:
- validates and stores meal feedback in feedback.csv
- calculates dish averages and rankings
- identifies dishes with average ratings below 3.0
- counts predefined complaint keywords
- generates a weekly summary for the latest seven calendar days

Run: python hostel_mess_feedback_analyzer.py
The CSV file is created automatically in the same folder when needed.
"""

import csv
import re
from collections import defaultdict, Counter
from datetime import date, datetime, timedelta
from pathlib import Path

DATA_FILE = Path(__file__).with_name("feedback.csv")
FIELDS = ["date", "meal", "dish", "rating", "comment"]
COMPLAINT_KEYWORDS = ("cold", "oily", "stale")


def validate_date(value):
    """Return a date object for YYYY-MM-DD input; raise ValueError otherwise."""
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Enter a valid date in YYYY-MM-DD format.") from exc


def validate_rating(value):
    """Accept only whole-number ratings from 1 through 5."""
    try:
        rating = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Rating must be a whole number from 1 to 5.") from exc
    if not 1 <= rating <= 5:
        raise ValueError("Rating must be a whole number from 1 to 5.")
    return rating


def ensure_data_file():
    """Create the CSV with a header if it does not exist."""
    if not DATA_FILE.exists():
        with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()


def load_feedback():
    """Read all validly structured feedback rows from the CSV."""
    ensure_data_file()
    with DATA_FILE.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save_feedback(record):
    """Append one validated feedback record."""
    ensure_data_file()
    with DATA_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writerow(record)


def add_feedback():
    """Collect, validate and save a feedback entry."""
    try:
        entry_date = validate_date(input("Date (YYYY-MM-DD): "))
        meal = input("Meal (Breakfast/Lunch/Dinner): ").strip()
        dish = input("Dish name: ").strip()
        rating = validate_rating(input("Rating (1-5): "))
        comment = input("Comment (optional): ").strip()

        if not meal or not dish:
            raise ValueError("Meal and dish cannot be blank.")

        record = {
            "date": entry_date.isoformat(),
            "meal": meal,
            "dish": dish,
            "rating": rating,
            "comment": comment,
        }
        save_feedback(record)
        print("Feedback saved successfully.")
    except ValueError as error:
        print(f"Invalid input: {error}")
    except OSError as error:
        print(f"Could not save feedback: {error}")


def dish_statistics(records=None):
    """Return {dish: (average, count)} with case-insensitive dish grouping."""
    if records is None:
        records = load_feedback()
    totals = defaultdict(int)
    counts = defaultdict(int)
    display_names = {}

    for row in records:
        dish = row.get("dish", "").strip()
        if not dish:
            continue
        key = dish.casefold()
        try:
            rating = validate_rating(row.get("rating", ""))
        except ValueError:
            continue
        totals[key] += rating
        counts[key] += 1
        display_names.setdefault(key, dish)

    result = {}
    for key, total in totals.items():
        result[display_names[key]] = (total / counts[key], counts[key])
    return result


def show_dish_average():
    requested = input("Enter dish name: ").strip().casefold()
    stats = dish_statistics()
    for dish, (average, count) in stats.items():
        if dish.casefold() == requested:
            print(f"Average rating for {dish}: {average:.2f} ({count} ratings)")
            return
    print("No ratings found for the requested dish.")


def show_rankings():
    stats = dish_statistics()
    if not stats:
        print("No feedback available yet.")
        return
    print("\nDISH RANKINGS")
    for position, (dish, (average, count)) in enumerate(
        sorted(stats.items(), key=lambda item: item[1][0], reverse=True), start=1
    ):
        print(f"{position}. {dish}: {average:.2f}/5 ({count} ratings)")
    low = [(dish, avg) for dish, (avg, _) in stats.items() if avg < 3.0]
    print("\nLOW-RATED DISHES (average below 3.0)")
    if low:
        for dish, avg in sorted(low, key=lambda item: item[1]):
            print(f"- {dish}: {avg:.2f}/5")
    else:
        print("None")


def count_complaint_words(comments):
    """Count whole-word occurrences of predefined terms after normalisation."""
    counts = Counter({word: 0 for word in COMPLAINT_KEYWORDS})
    for comment in comments:
        normalised = comment.lower()
        words = re.findall(r"[a-z]+", normalised)
        counts.update(word for word in words if word in COMPLAINT_KEYWORDS)
    return counts


def weekly_records(records=None, today=None):
    """Return records dated today or within the previous six calendar days."""
    if records is None:
        records = load_feedback()
    if today is None:
        today = date.today()
    start_date = today - timedelta(days=6)
    selected = []
    for row in records:
        try:
            row_date = validate_date(row.get("date", ""))
        except ValueError:
            continue
        if start_date <= row_date <= today:
            selected.append(row)
    return selected


def generate_weekly_summary():
    records = weekly_records()
    print("\nWEEKLY MESS FEEDBACK SUMMARY")
    print(f"Period: {(date.today() - timedelta(days=6)).isoformat()} to {date.today().isoformat()}")
    print(f"Total feedback entries: {len(records)}")

    if not records:
        print("No feedback recorded during this period.")
        return

    ratings = []
    comments = []
    for row in records:
        try:
            ratings.append(validate_rating(row.get("rating", "")))
        except ValueError:
            continue
        comments.append(row.get("comment", ""))

    if ratings:
        print(f"Overall average rating: {sum(ratings) / len(ratings):.2f}/5")

    stats = dish_statistics(records)
    print("\nDish averages:")
    for dish, (average, count) in sorted(stats.items(), key=lambda item: item[1][0], reverse=True):
        marker = " [LOW RATING]" if average < 3.0 else ""
        print(f"- {dish}: {average:.2f}/5 ({count} ratings){marker}")

    complaint_counts = count_complaint_words(comments)
    print("\nComplaint keyword counts:")
    for keyword in COMPLAINT_KEYWORDS:
        print(f"- {keyword}: {complaint_counts[keyword]}")


def main():
    ensure_data_file()
    while True:
        print("\nHOSTEL MESS FEEDBACK ANALYZER")
        print("1. Add feedback")
        print("2. Dish average")
        print("3. Rank dishes and show low-rated dishes")
        print("4. Generate weekly summary")
        print("5. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_feedback()
        elif choice == "2":
            show_dish_average()
        elif choice == "3":
            show_rankings()
        elif choice == "4":
            generate_weekly_summary()
        elif choice == "5":
            print("Exiting. Thank you.")
            break
        else:
            print("Invalid menu choice. Select an option from 1 to 5.")


if __name__ == "__main__":
    main()
