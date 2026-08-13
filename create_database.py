import sqlite3
import random
from faker import Faker

fake = Faker()

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()


# Delete old tables
cursor.execute("DROP TABLE IF EXISTS Visits")
cursor.execute("DROP TABLE IF EXISTS Patients")
cursor.execute("DROP TABLE IF EXISTS Employees")
cursor.execute("DROP TABLE IF EXISTS Services")


# -------------------------
# PATIENTS
# -------------------------

cursor.execute("""
CREATE TABLE Patients (
    PatientID INTEGER PRIMARY KEY,
    PatientName TEXT,
    Gender TEXT,
    DateOfBirth TEXT,
    City TEXT,
    State TEXT
)
""")


# -------------------------
# EMPLOYEES
# -------------------------

cursor.execute("""
CREATE TABLE Employees (
    EmployeeID INTEGER PRIMARY KEY,
    EmployeeName TEXT,
    Department TEXT,
    JobTitle TEXT
)
""")


# -------------------------
# SERVICES
# -------------------------

cursor.execute("""
CREATE TABLE Services (
    ServiceID INTEGER PRIMARY KEY,
    ServiceName TEXT,
    Category TEXT
)
""")


# -------------------------
# VISITS
# -------------------------

cursor.execute("""
CREATE TABLE Visits (
    VisitID INTEGER PRIMARY KEY,
    PatientID INTEGER,
    EmployeeID INTEGER,
    ServiceID INTEGER,
    VisitDate TEXT,
    DurationMinutes INTEGER,
    AppointmentStatus TEXT,
    Billable TEXT,
    FOREIGN KEY (PatientID) REFERENCES Patients(PatientID),
    FOREIGN KEY (EmployeeID) REFERENCES Employees(EmployeeID),
    FOREIGN KEY (ServiceID) REFERENCES Services(ServiceID)
)
""")


# -------------------------
# CREATE PATIENTS
# -------------------------

for patient_id in range(1, 301):

    cursor.execute("""
        INSERT INTO Patients
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        patient_id,
        fake.name(),
        random.choice(["Male", "Female"]),
        fake.date_of_birth(
            minimum_age=18,
            maximum_age=85
        ).strftime("%Y-%m-%d"),
        fake.city(),
        fake.state_abbr()
    ))


# -------------------------
# CREATE EMPLOYEES
# -------------------------

departments = [
    "Behavioral Health",
    "Mental Health",
    "Substance Abuse",
    "Case Management"
]

job_titles = [
    "Therapist",
    "Counselor",
    "Case Manager",
    "Social Worker"
]

for employee_id in range(1, 26):

    cursor.execute("""
        INSERT INTO Employees
        VALUES (?, ?, ?, ?)
    """, (
        employee_id,
        fake.name(),
        random.choice(departments),
        random.choice(job_titles)
    ))


# -------------------------
# CREATE SERVICES
# -------------------------

services = [
    (1, "Individual Therapy", "Therapy"),
    (2, "Group Therapy", "Therapy"),
    (3, "Case Management", "Support"),
    (4, "Substance Abuse Counseling", "Counseling"),
    (5, "Mental Health Assessment", "Assessment"),
    (6, "Crisis Intervention", "Emergency"),
    (7, "Family Therapy", "Therapy"),
    (8, "Behavioral Assessment", "Assessment")
]

cursor.executemany("""
    INSERT INTO Services
    VALUES (?, ?, ?)
""", services)


# -------------------------
# CREATE VISITS
# -------------------------

statuses = [
    "Completed",
    "Completed",
    "Completed",
    "Completed",
    "No Show",
    "Cancelled"
]

durations = [
    30,
    45,
    60,
    90,
    120
]

for visit_id in range(1, 2001):

    status = random.choice(statuses)

    billable = "Yes" if status == "Completed" else "No"

    cursor.execute("""
        INSERT INTO Visits
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        visit_id,
        random.randint(1, 300),
        random.randint(1, 25),
        random.randint(1, 8),
        fake.date_between(
            start_date="-2y",
            end_date="today"
        ).strftime("%Y-%m-%d"),
        random.choice(durations),
        status,
        billable
    ))


conn.commit()
conn.close()

print("Healthcare database created successfully!")
print("300 patients")
print("25 employees")
print("8 services")
print("2,000 visits")