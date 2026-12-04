"""B1 - Headcount at Q1 close. Symptoms: docs/bug-reports.md."""
import pytest

from helpers import assert_report, day, employee, reference_data

pytestmark = pytest.mark.B1

COLUMNS = ["employee_id", "first_name", "last_name", "hire_date"]


def test_current_employee_with_no_termination_date_is_counted(db):
    reference_data(db)
    db.insert("employees", [employee(1, "Ada", "Okafor", "2019-04-01")])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[(1, "Ada", "Okafor", day("2019-04-01"))],
        ordered=True,
    )


def test_employee_leaving_after_quarter_end_is_still_counted(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2022-08-15", termination_date="2026-04-17"),
    ])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[
            (1, "Ada", "Okafor", day("2019-04-01")),
            (2, "Ben", "Silva", day("2022-08-15")),
        ],
        ordered=True,
    )


def test_employee_who_left_before_quarter_end_is_not_counted(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2021-03-01", termination_date="2025-12-19"),
    ])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[(1, "Ada", "Okafor", day("2019-04-01"))],
        ordered=True,
    )


def test_termination_date_on_quarter_end_means_already_gone(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2019-04-01"),
        employee(2, "Ben", "Silva", "2021-03-01", termination_date="2026-03-31"),
    ])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[(1, "Ada", "Okafor", day("2019-04-01"))],
        ordered=True,
    )


def test_hire_after_quarter_end_is_not_counted_and_hire_on_the_day_is(db):
    reference_data(db)
    db.insert("employees", [
        employee(1, "Ada", "Okafor", "2026-03-31"),
        employee(2, "Ben", "Silva", "2026-04-01"),
        # A fixed-term starter with an end date already set.
        employee(3, "Cara", "Nguyen", "2026-04-01", termination_date="2026-09-30"),
    ])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[(1, "Ada", "Okafor", day("2026-03-31"))],
        ordered=True,
    )


def test_ordered_by_employee_id(db):
    reference_data(db)
    db.insert("employees", [
        employee(9, "Ada", "Okafor", "2019-04-01"),
        employee(4, "Ben", "Silva", "2022-08-15"),
        employee(6, "Cara", "Nguyen", "2020-11-02"),
    ])

    assert_report(
        db.run("headcount_as_of_q1"),
        columns=COLUMNS,
        rows=[
            (4, "Ben", "Silva", day("2022-08-15")),
            (6, "Cara", "Nguyen", day("2020-11-02")),
            (9, "Ada", "Okafor", day("2019-04-01")),
        ],
        ordered=True,
    )
