import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import main


class TestStudent(unittest.TestCase):
    def setUp(self):
        self.conn = main.connect(':memory:')
        self.student = main.Student('cs1', 'Arun', 'cse', [80] * 5)

    def tearDown(self):
        self.conn.close()

    def test_duplicate_roll_number(self):
        main.insert_student(self.conn, self.student)
        with self.assertRaises(ValueError):
            main.insert_student(self.conn, self.student)

    def test_blank_name(self):
        with self.assertRaises(ValueError):
            main.Student('cs2', ' ', 'cse', [50] * 5)

    def test_invalid_marks(self):
        for bad in [-1, 101, 'abc', '', None, 'nan']:
            with self.subTest(mark=bad), self.assertRaises(ValueError):
                main.check_mark(bad)

    def test_failed_subject(self):
        main.insert_student(self.conn, main.Student('cs3', 'Ravi', 'cse', [90]*4 + [30]))
        row = main.get_results(self.conn).iloc[0]
        self.assertEqual((row['result'], row['grade']), ('FAIL', 'F'))

    def test_total_and_average(self):
        main.insert_student(self.conn, self.student)
        row = main.get_results(self.conn).iloc[0]
        self.assertEqual((row['total'], row['average'], row['grade']), (400, 80, 'A+'))

    def test_empty_input_file(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'empty.csv'
            path.touch()
            self.assertEqual(main.load_csv(self.conn, path), 0)

    def test_update_and_search(self):
        main.insert_student(self.conn, self.student)
        main.update_student(self.conn, main.Student('cs1', 'Arun', 'cse', [90]*5))
        self.assertEqual(main.get_results(self.conn, 'cs1').iloc[0]['average'], 90)
        self.assertTrue(main.get_results(self.conn, 'unknown').empty)

    def test_empty_report(self):
        self.assertEqual(main.make_report(main.get_results(self.conn)), 'No student records found.')

    def test_sample_csv_and_report(self):
        self.assertEqual(main.load_csv(self.conn, Path(__file__).with_name('students.csv')), 10)
        self.assertIn('Pass percentage: 80.00%', main.make_report(main.get_results(self.conn)))


if __name__ == '__main__':
    unittest.main()
