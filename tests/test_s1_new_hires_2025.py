"""S1 - New hires of 2025. Contract: docs/user-stories.md."""
import pytest

from helpers import assert_report, day, employee, reference_data

pytestmark = pytest.mark.S1

COLUMNS = ["employee_id", "first_name", "last_name", "hire_date", "employment_type"]


def test_lists_only_employees_hired_in_2025(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2024-12-31"),
        employee(2, "Ben", "Silva", "2025-01-01"),
        employee(3, "Cara", "Nguyen", "2025-12-31"),
        employee(4, "Dev", "Patel", "2026-01-01"),
    ])

    assert_report(
        db.run("new_hires_2025"),
        columns=COLUMNS,
        rows=[
            (2, "Ben", "Silva", day("2025-01-01"), "FULL_TIME"),
            (3, "Cara", "Nguyen", day("2025-12-31"), "FULL_TIME"),
        ],
        ordered=False,
    )


def test_includes_part_time_and_excludes_contractors(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2025-03-03", employment_type="PART_TIME"),
        employee(2, "Ben", "Silva", "2025-03-04", employment_type="CONTRACT"),
        employee(3, "Cara", "Nguyen", "2025-03-05", employment_type="FULL_TIME"),
        # A part-timer who joined the year before.
        employee(4, "Dev", "Patel", "2024-11-04", employment_type="PART_TIME"),
    ])

    assert_report(
        db.run("new_hires_2025"),
        columns=COLUMNS,
        rows=[
            (1, "Ada", "Okafor", day("2025-03-03"), "PART_TIME"),
            (3, "Cara", "Nguyen", day("2025-03-05"), "FULL_TIME"),
        ],
        ordered=False,
    )


def test_includes_a_2025_hire_who_has_since_left(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2025-06-02", termination_date="2025-11-14"),
    ])

    assert_report(
        db.run("new_hires_2025"),
        columns=COLUMNS,
        rows=[(1, "Ada", "Okafor", day("2025-06-02"), "FULL_TIME")],
        ordered=False,
    )


def test_ordered_by_hire_date_then_last_name_then_employee_id(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Young", "2025-09-01"),
        employee(2, "Ben", "Abbott", "2025-09-01"),
        employee(3, "Cara", "Young", "2025-09-01"),
        employee(4, "Dev", "Zhou", "2025-02-10"),
    ])

    assert_report(
        db.run("new_hires_2025"),
        columns=COLUMNS,
        rows=[
            (4, "Dev", "Zhou", day("2025-02-10"), "FULL_TIME"),
            (2, "Ben", "Abbott", day("2025-09-01"), "FULL_TIME"),
            (1, "Ada", "Young", day("2025-09-01"), "FULL_TIME"),
            (3, "Cara", "Young", day("2025-09-01"), "FULL_TIME"),
        ],
        ordered=True,
    )


def test_no_2025_hires_gives_an_empty_report_with_the_right_columns(db):
    reference_data(db)
    db.insert("employees", [employee(1, "Ada", "Okafor", "2023-05-15")])

    assert_report(db.run("new_hires_2025"), columns=COLUMNS, rows=[], ordered=True)
