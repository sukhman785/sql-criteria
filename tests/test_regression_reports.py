"""Reports that already work. They must keep working."""
import pytest

from helpers import assert_report, reference_data

pytestmark = pytest.mark.Regression


def test_office_locations_sorted_by_country_then_city(db):
    reference_data(db)
    db.insert("locations", [{"location_id": 3, "city": "Calgary", "country": "CA"}])

    assert_report(
        db.run("office_locations"),
        columns=["location_id", "city", "country"],
        rows=[(3, "Calgary", "CA"), (2, "Toronto", "CA"), (1, "Austin", "US")],
        ordered=True,
    )


def test_office_locations_with_no_offices_is_empty(db):
    assert_report(
        db.run("office_locations"),
        columns=["location_id", "city", "country"],
        rows=[],
        ordered=True,
    )


def test_department_directory_is_alphabetical(db):
    reference_data(db)

    assert_report(
        db.run("department_directory"),
        columns=["department_id", "department_name"],
        rows=[(10, "Engineering"), (30, "Facilities"), (20, "Finance")],
        ordered=True,
    )


def test_department_directory_lists_a_department_with_nobody_in_it(db):
    db.insert("locations", [{"location_id": 1, "city": "Austin", "country": "US"}])
    db.insert("departments", [{"department_id": 30, "department_name": "Facilities", "location_id": 1}])

    assert_report(
        db.run("department_directory"),
        columns=["department_id", "department_name"],
        rows=[(30, "Facilities")],
        ordered=True,
    )


def test_senior_job_titles_keeps_only_bands_d_and_e(db):
    db.insert("job_titles", [
        {"job_title_id": 1, "title": "Director", "pay_band": "E"},
        {"job_title_id": 2, "title": "Engineer", "pay_band": "C"},
        {"job_title_id": 4, "title": "Staff Engineer", "pay_band": "D"},
        {"job_title_id": 5, "title": "Controller", "pay_band": "D"},
    ])

    assert_report(
        db.run("senior_job_titles"),
        columns=["title", "pay_band"],
        rows=[("Director", "E"), ("Controller", "D"), ("Staff Engineer", "D")],
        ordered=True,
    )


def test_senior_job_titles_with_no_senior_bands_is_empty(db):
    db.insert("job_titles", [{"job_title_id": 3, "title": "Analyst", "pay_band": "B"}])

    assert_report(
        db.run("senior_job_titles"),
        columns=["title", "pay_band"],
        rows=[],
        ordered=True,
    )
