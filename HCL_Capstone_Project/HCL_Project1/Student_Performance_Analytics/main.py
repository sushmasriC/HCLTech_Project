# Student Performance Analytics System
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

SUBJECTS = ['maths', 'python', 'dbms', 'os', 'english']
COLUMNS = ['roll_no', 'name', 'department'] + SUBJECTS
PASS_MARK = 40


class Student:
    def __init__(self, roll_no, name, department, marks):
        self.roll_no = roll_no.strip().upper()
        self.name = name.strip()
        self.department = department.strip().upper()
        if not all([self.roll_no, self.name, self.department]):
            raise ValueError('Roll number, name and department are required')
        if len(marks) != len(SUBJECTS):
            raise ValueError('Enter marks for all five subjects')
        self.marks = [check_mark(m) for m in marks]


def check_mark(value):
    try:
        mark = float(value)
    except (ValueError, TypeError):
        raise ValueError('Marks must be numeric') from None
    if not 0 <= mark <= 100:
        raise ValueError('Marks must be between 0 and 100')
    return mark


def get_grade(average, lowest):
    if lowest < PASS_MARK:
        return 'F'
    for limit, grade in [(90, 'O'), (80, 'A+'), (70, 'A'), (60, 'B+'), (50, 'B')]:
        if average >= limit:
            return grade
    return 'C'


def connect(db_name='students.db'):
    conn = sqlite3.connect(db_name)
    conn.execute('''CREATE TABLE IF NOT EXISTS students (
        roll_no TEXT PRIMARY KEY, name TEXT, department TEXT,
        maths REAL, python REAL, dbms REAL, os REAL, english REAL)''')
    return conn


def insert_student(conn, s):
    try:
        with conn:
            conn.execute('INSERT INTO students VALUES (?,?,?,?,?,?,?,?)',
                         [s.roll_no, s.name, s.department] + s.marks)
    except sqlite3.IntegrityError:
        raise ValueError('Roll number already exists') from None


def update_student(conn, s):
    with conn:
        cur = conn.execute('''UPDATE students SET name=?, department=?, maths=?,
            python=?, dbms=?, os=?, english=? WHERE roll_no=?''',
            [s.name, s.department] + s.marks + [s.roll_no])
        if cur.rowcount == 0:
            raise ValueError('Student not found')


def get_results(conn, roll_no=None):
    query = 'SELECT * FROM students'
    params = ()
    if roll_no is not None:
        query += ' WHERE roll_no=?'
        params = (roll_no.strip().upper(),)
    df = pd.read_sql_query(query + ' ORDER BY roll_no', conn, params=params)
    df['total'] = df[SUBJECTS].sum(axis=1)
    df['average'] = df[SUBJECTS].mean(axis=1).round(2)
    lowest = df[SUBJECTS].min(axis=1)
    df['grade'] = [get_grade(a, m) for a, m in zip(df['average'], lowest)]
    df['result'] = ['PASS' if m >= PASS_MARK else 'FAIL' for m in lowest]
    return df


def load_csv(conn, file_name):
    try:
        data = pd.read_csv(file_name, dtype=str, keep_default_na=False)
    except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError) as e:
        print('Cannot read CSV:', e)
        return 0
    if not set(COLUMNS).issubset(data.columns):
        print('CSV must contain:', ', '.join(COLUMNS))
        return 0
    count = 0
    for i, row in enumerate(data[COLUMNS].itertuples(index=False, name=None), 2):
        try:
            insert_student(conn, Student(*row[:3], row[3:]))
            count += 1
        except ValueError as e:
            print(f'Row {i} skipped: {e}')
    return count


def make_report(df):
    if df.empty:
        return 'No student records found.'
    passed = df['result'].eq('PASS')
    marks = df[SUBJECTS]
    summary = pd.DataFrame({'Average': marks.mean(), 'Highest': marks.max(),
                            'Pass %': marks.ge(PASS_MARK).mean() * 100})
    cols = ['roll_no', 'name', 'department', 'total', 'average', 'grade', 'result']
    weak = df.loc[~passed | df['average'].lt(50), ['roll_no', 'name', 'average', 'result']]
    return '\n'.join([
        'STUDENT PERFORMANCE SUMMARY', f'Total students: {len(df)}',
        f'Passed: {passed.sum()}', f'Pass percentage: {passed.mean():.2%}',
        f'Class average: {df["average"].mean():.2f}',
        '\nSubject-wise performance', summary.round(2).to_string(),
        '\nStudent results', df[cols].to_string(index=False),
        '\nStudents who may need academic support',
        weak.to_string(index=False) if not weak.empty else 'None'])


def draw_charts(df, show=True):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    grades = df['grade'].value_counts().reindex(['O', 'A+', 'A', 'B+', 'B', 'C', 'F'], fill_value=0)
    grades.plot.bar(ax=axes[0], title='Grade Distribution', rot=0)
    axes[0].set_ylabel('Students')
    df[SUBJECTS].mean().plot.bar(ax=axes[1], title='Subject Averages', rot=0, ylim=(0, 100))
    fig.tight_layout()
    fig.savefig('performance_chart.png')
    if show:
        plt.show()
    plt.close(fig)


def input_student():
    roll_no, name, department = [input(label + ': ') for label in ['Roll number', 'Name', 'Department']]
    return Student(roll_no, name, department, [input(s + ' marks: ') for s in SUBJECTS])


def main():
    conn = connect()
    try:
        while True:
            print('\n===== Student Performance System =====\n'
                  '1. Add student\n2. Update student\n3. Search student\n'
                  '4. Display all students\n5. Load students from CSV\n'
                  '6. Performance report\n7. Show charts\n8. Exit')
            choice = input('Enter choice: ').strip()
            try:
                if choice in ('1', '2'):
                    action = insert_student if choice == '1' else update_student
                    action(conn, input_student())
                    print('Student added' if choice == '1' else 'Student updated')
                elif choice == '5':
                    print(load_csv(conn, input('CSV file name: ').strip()), 'students loaded')
                elif choice in ('3', '4', '6', '7'):
                    df = get_results(conn, input('Roll number: ') if choice == '3' else None)
                    if df.empty:
                        print('Student not found' if choice == '3' else 'No records found')
                    elif choice in ('3', '4'):
                        print(df.to_string(index=False))
                    elif choice == '6':
                        report = make_report(df)
                        print(report)
                        with open('report.txt', 'w', encoding='utf-8') as f:
                            f.write(report + '\n')
                        print('Saved to report.txt')
                    else:
                        draw_charts(df)
                        print('Saved to performance_chart.png')
                elif choice == '8':
                    break
                else:
                    print('Invalid choice')
            except (ValueError, sqlite3.Error, OSError) as e:
                print('Error:', e)
    finally:
        conn.close()


if __name__ == '__main__':
    main()
