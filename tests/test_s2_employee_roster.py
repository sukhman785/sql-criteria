"""S2 - Employee roster. Contract: docs/user-stories.md."""
import pytest

from helpers import assert_report, employee, reference_data

pytestmark = pytest.mark.S2

COLUMNS = ["employee_id", "employee_name", "job_title", "department_name", "manager_name"]


def test_shows_job_title_department_and_manager(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01", job_title_id=1),
        employee(2, "Ben", "Silva", "2022-08-15", manager_id=1),
    ])

    assert_report(
        db.run("employee_roster"),
        columns=COLUMNS,
        rows=[
            (1, "Ada Okafor", "Director", "Engineering", None),
            (2, "Ben Silva", "Engineer", "Engineering", "Ada Okafor"),
        ],
        ordered=True,
    )


def test_employee_with_no_department_is_listed_with_a_null_department(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01", job_title_id=1),
        employee(2, "Ben", "Silva", "2025-10-06", department_id=None, job_title_id=3, manager_id=1),
    ])

    assert_report(
        db.run("employee_roster"),
        columns=COLUMNS,
        rows=[
            (1, "Ada Okafor", "Director", "Engineering", None),
            (2, "Ben Silva", "Analyst", None, "Ada Okafor"),
        ],
        ordered=True,
    )


def test_manager_in_another_department_is_named(db):
    reference_data(db)
    db.insert("employees", [
        employee(7, "Cara", "Nguyen", "2018-01-08", department_id=20, job_title_id=1),
        employee(3, "Dev", "Patel", "2023-02-20", department_id=10, manager_id=7),
    ])

    assert_report(
        db.run("employee_roster"),
        columns=COLUMNS,
        rows=[
            (3, "Dev Patel", "Engineer", "Engineering", "Cara Nguyen"),
            (7, "Cara Nguyen", "Director", "Finance", None),
        ],
        ordered=True,
    )


def test_lists_former_employees_and_contractors_too(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01", job_title_id=1),
        employee(2, "Ben", "Silva", "2021-03-01", termination_date="2024-06-28", manager_id=1),
        employee(3, "Cara", "Nguyen", "2025-07-07", employment_type="CONTRACT", manager_id=1),
    ])

    assert_report(
        db.run("employee_roster"),
        columns=COLUMNS,
        rows=[
            (1, "Ada Okafor", "Director", "Engineering", None),
            (2, "Ben Silva", "Engineer", "Engineering", "Ada Okafor"),
            (3, "Cara Nguyen", "Engineer", "Engineering", "Ada Okafor"),
        ],
        ordered=True,
    )


def test_one_row_per_employee_however_many_people_they_manage(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01", job_title_id=1),
        employee(2, "Ben", "Silva", "2022-08-15", manager_id=1),
        employee(3, "Cara", "Nguyen", "2022-09-12", manager_id=1),
        employee(4, "Dev", "Patel", "2024-01-22", manager_id=2),
    ])

    assert_report(
        db.run("employee_roster"),
        columns=COLUMNS,
        rows=[
            (1, "Ada Okafor", "Director", "Engineering", None),
            (2, "Ben Silva", "Engineer", "Engineering", "Ada Okafor"),
            (3, "Cara Nguyen", "Engineer", "Engineering", "Ada Okafor"),
            (4, "Dev Patel", "Engineer", "Engineering", "Ben Silva"),
        ],
        ordered=True,
    )
