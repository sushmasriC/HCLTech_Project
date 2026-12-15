import json
import logging
import re
import pandas as pd

KEYS = ("courses", "learners", "enrolments")
EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"


def load_data(filename):
    try:
        with open(filename, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        logging.error("Cannot read input: %s", e)
        raise ValueError("Cannot read JSON file") from e
    if not isinstance(data, dict) or not all(isinstance(data.get(k), list) for k in KEYS):
        logging.error("Missing required lists")
        raise ValueError("JSON must contain courses, learners and enrolments lists")
    return data


def text(record, key):
    value = record.get(key)
    return value.strip() if isinstance(value, str) else ""


def clean_records(records, kind):
    result = {}
    for i, record in enumerate(records, 1):
        if not isinstance(record, dict):
            logging.warning("%s row %d: not an object", kind, i)
            continue
        key = kind + "_id"
        identifier = text(record, key).upper()
        if not identifier or identifier in result:
            logging.warning("%s row %d: missing or duplicate ID", kind, i)
            continue
        if kind == "course":
            title = text(record, "title")
            if not title:
                logging.warning("Course row %d: missing title", i)
                continue
            row = {key: identifier, "title": title,
                   "category": text(record, "category").title() or "Unknown"}
        else:
            email = text(record, "email").lower()
            if not re.fullmatch(EMAIL, email):
                logging.warning("Learner row %d: invalid email", i)
                continue
            row = {key: identifier, "name": text(record, "name") or "Unknown", "email": email}
        result[identifier] = row
    return list(result.values())


def clean_enrolments(records, courses, learners):
    course_ids = set(map(lambda c: c["course_id"], courses))
    learner_ids = set(map(lambda l: l["learner_id"], learners))
    result, seen = [], set()
    for i, record in enumerate(records, 1):
        if not isinstance(record, dict):
            logging.warning("Enrolment row %d: not an object", i)
            continue
        course = text(record, "course_id").upper()
        learner = text(record, "learner_id").upper()
        pair = (learner, course)
        if course not in course_ids or learner not in learner_ids or pair in seen:
            logging.warning("Enrolment row %d: unknown ID or duplicate", i)
            continue
        try:
            progress = float(record.get("progress"))
            if isinstance(record.get("progress"), bool) or not 0 <= progress <= 100:
                raise ValueError
        except (TypeError, ValueError, OverflowError):
            logging.warning("Enrolment row %d: invalid progress", i)
            continue
        rating = record.get("rating")
        if rating is not None and (isinstance(rating, bool) or rating not in (1, 2, 3, 4, 5)):
            logging.warning("Enrolment row %d: invalid rating ignored", i)
            rating = None
        result.append({"learner_id": learner, "course_id": course,
                       "progress": progress, "rating": rating})
        seen.add(pair)
    return result


def clean_data(data):
    courses = clean_records(data["courses"], "course")
    learners = clean_records(data["learners"], "learner")
    return courses, learners, clean_enrolments(data["enrolments"], courses, learners)


def course_summary(courses, enrolments):
    columns = ["rank", "course_id", "title", "category", "enrolments", "completed",
               "average_progress", "average_rating", "completion_rate"]
    if not enrolments:
        return pd.DataFrame(columns=columns)
    df = pd.DataFrame(enrolments)
    df["completed"] = df["progress"] == 100
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    stats = df.groupby("course_id", as_index=False).agg(
        enrolments=("learner_id", "count"), completed=("completed", "sum"),
        average_progress=("progress", "mean"), average_rating=("rating", "mean"))
    summary = pd.DataFrame(courses).merge(stats, on="course_id", how="left")
    counts = ["enrolments", "completed"]
    summary[counts] = summary[counts].fillna(0).astype(int)
    summary["completion_rate"] = (100 * summary["completed"] / summary["enrolments"]).fillna(0)
    summary = summary.sort_values(["enrolments", "completion_rate", "course_id"],
                                  ascending=[False, False, True])
    summary.insert(0, "rank", range(1, len(summary) + 1))
    return summary[columns].round(2)


def filter_courses(courses, category):
    return list(filter(lambda c: c["category"].lower() == category.strip().lower(), courses))


def make_report(learners, enrolments, summary):
    if summary.empty:
        return "No valid enrolment data to report"
    completed = sum(e["progress"] == 100 for e in enrolments)
    cols = ["rank", "title", "enrolments", "completed", "completion_rate",
            "average_progress", "average_rating"]
    return (f"COURSE ANALYTICS REPORT\n{'-' * 40}\n"
            f"Courses           : {len(summary)}\nLearners          : {len(learners)}\n"
            f"Enrolments        : {len(enrolments)}\n"
            f"Completion rate   : {completed / len(enrolments) * 100:.2f}%\n\n"
            "Course ranking (by enrolments)\n" + summary[cols].to_string(index=False, na_rep="-"))


def main():
    logging.basicConfig(filename="errors.log", filemode="w", format="%(levelname)s: %(message)s")
    filename = input("JSON file name (press Enter for data.json): ").strip() or "data.json"
    try:
        courses, learners, enrolments = clean_data(load_data(filename))
        summary = course_summary(courses, enrolments)
        report = make_report(learners, enrolments, summary)
        with open("cleaned_data.json", "w", encoding="utf-8") as f:
            json.dump(dict(zip(KEYS, (courses, learners, enrolments))), f, indent=2)
        summary.to_csv("course_summary.csv", index=False)
        with open("report.txt", "w", encoding="utf-8") as f:
            f.write(report + "\n")
    except (ValueError, OSError) as e:
        logging.error("Processing failed: %s", e)
        print("Error:", e)
        return
    print(report)
    print("\nSaved cleaned_data.json, course_summary.csv and report.txt; see errors.log for warnings.")
    while True:
        category = input("\nFilter by category (press Enter to exit): ").strip()
        if not category:
            break
        matches = filter_courses(courses, category)
        for c in matches:
            print(c["course_id"], "-", c["title"])
        if not matches:
            print("No courses found")


if __name__ == "__main__":
    main()
