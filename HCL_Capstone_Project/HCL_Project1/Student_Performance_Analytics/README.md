# Student Performance Analytics System

## Student Details

- **Name:** Chanda Sushmasri
- **Roll Number:** 23211A6628
- **Project:** HCL Placement Training – Capstone Project 1

## Project Description

The Student Performance Analytics System is a Python-based, menu-driven application designed to manage student academic records and analyze their performance.

The system allows users to add, update, search and display student records, calculate academic results, generate performance reports and visualize subject-wise performance. It also identifies students who require additional academic support based on their marks and overall performance.

## Key Features

- Student record management
- Marks validation and exception handling
- CSV data import
- Persistent data storage using SQLite
- Automatic total, average and grade calculation
- Overall pass percentage calculation
- Subject-wise performance analysis
- Identification of students requiring academic support
- Performance reports and graphical visualization
- Automated unit testing

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Object-Oriented Programming | Student record management |
| SQLite | Database storage |
| Pandas | Data processing and analysis |
| Matplotlib | Data visualization |
| CSV | Input dataset |
| unittest | Software testing |

## Project Structure

```text
Student_Performance_Analytics/
├── main.py
├── test_main.py
├── students.csv
├── students.db
├── requirements.txt
├── README.md
├── report.txt
├── performance_chart.png
├── test_results.txt
└── screenshots/
```

## Steps to Execute the Project

### Step 1: Install Python

Ensure Python 3 is installed on your system.

### Step 2: Open the Project Folder

Open the project folder in Visual Studio Code or navigate to it using the terminal.

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python main.py
```

### Step 5: Select an Operation

The application provides the following menu options:

1. Add Student
2. Update Student
3. Search Student
4. Display All Students
5. Import CSV Data
6. Generate Performance Report
7. Generate Performance Charts
8. Exit

The included database contains ten sample student records for demonstration.

## Performance Evaluation Criteria

- Marks must be between 0 and 100.
- Students must score at least 40 marks in every subject to pass.
- Total marks and average are calculated automatically.
- Grades are assigned based on average marks and pass status.
- Students with failed subjects or an average below 50 are identified for academic support.

## Testing

The application includes automated unit tests to verify functionality, input validation and error handling.

Execute the following command to run the tests:

```bash
python -m unittest -v
```

The test cases cover duplicate records, invalid marks, blank names, failed subjects, empty datasets, record updates and performance calculations.

## Sample Results

| Parameter | Result |
|---|---:|
| Total Students | 10 |
| Passed Students | 8 |
| Failed Students | 2 |
| Pass Percentage | 80% |
| Class Average | 66.78 |
| Students Requiring Academic Support | 3 |
| Unit Tests Passed | 9/9 |

## Project Outputs

- Student academic records
- Overall performance summary
- Subject-wise performance report
- Grade distribution chart
- Subject-wise average marks chart
- Automated test results

## Conclusion

The Student Performance Analytics System demonstrates the practical application of Python programming, object-oriented programming, database management, data analysis, visualization and software testing. It provides a simple and effective solution for managing academic records and evaluating student performance.
