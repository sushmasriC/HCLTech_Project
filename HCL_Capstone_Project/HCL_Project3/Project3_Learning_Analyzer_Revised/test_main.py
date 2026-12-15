import json
import tempfile
import unittest
from pathlib import Path
import main

COURSES = [{"course_id": "C1", "title": "Python", "category": "Programming"}]
LEARNERS = [{"learner_id": "L1", "name": "A", "email": "a@example.com"},
            {"learner_id": "L2", "name": "B", "email": "b@example.com"}]


def enrol(learner, progress, course="C1", rating=None):
    return {"learner_id": learner, "course_id": course, "progress": progress, "rating": rating}


class TestAnalyzer(unittest.TestCase):
    def clean(self, rows):
        return main.clean_enrolments(rows, COURSES, LEARNERS)

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "bad.json"
            p.write_text("{ wrong", encoding="utf-8")
            with self.assertRaises(ValueError):
                main.load_data(p)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                main.load_data(Path(folder) / "missing.json")

    def test_missing_lists(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "bad.json"
            p.write_text(json.dumps({"courses": []}), encoding="utf-8")
            with self.assertRaises(ValueError):
                main.load_data(p)

    def test_missing_course_id(self):
        self.assertEqual(self.clean([enrol("L1", 50, "")]), [])

    def test_duplicate_enrolment(self):
        self.assertEqual(len(self.clean([enrol("L1", 50), enrol("L1", 50)])), 1)

    def test_progress_out_of_range(self):
        for value in (-1, 101, None, "bad", float("nan"), True):
            with self.subTest(value=value):
                self.assertEqual(self.clean([enrol("L1", value)]), [])

    def test_empty_dataset(self):
        courses, learners, rows = main.clean_data(dict(courses=[], learners=[], enrolments=[]))
        summary = main.course_summary(courses, rows)
        self.assertEqual(main.make_report(learners, rows, summary), "No valid enrolment data to report")

    def test_invalid_email(self):
        bad = [{"learner_id": "L3", "name": "C", "email": "c.example.com"}]
        self.assertEqual(main.clean_records(bad, "learner"), [])

    def test_invalid_rating(self):
        self.assertIsNone(self.clean([enrol("L1", 50, rating=9)])[0]["rating"])

    def test_completion_rate(self):
        summary = main.course_summary(COURSES, self.clean([enrol("L1", 100), enrol("L2", 40)]))
        self.assertEqual(summary.iloc[0]["completion_rate"], 50)
        self.assertEqual(summary.iloc[0]["average_progress"], 70)

    def test_filter(self):
        self.assertEqual(main.filter_courses(COURSES, " programming "), COURSES)
        self.assertEqual(main.filter_courses(COURSES, "Data"), [])

    def test_malformed_records(self):
        self.assertEqual(main.clean_records([None, {}, *COURSES, *COURSES], "course"), COURSES)
        self.assertEqual(self.clean([None, enrol("unknown", 50)]), [])

    def test_sample_data(self):
        c, l, e = main.clean_data(main.load_data(Path(__file__).with_name("data.json")))
        self.assertEqual((len(c), len(l), len(e)), (4, 8, 15))
        summary = main.course_summary(c, e)
        self.assertEqual(summary.iloc[0]["title"], "Python Basics")
        self.assertIn("46.67%", main.make_report(l, e, summary))


if __name__ == "__main__":
    unittest.main()
