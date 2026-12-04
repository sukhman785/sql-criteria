"""Shared test helpers: load fixture rows, run a report file, compare the result."""
from datetime import date
from decimal import Decimal


class ReportDatabase:
    """Handed to tests as the `db` fixture."""

    def __init__(self, admin, reader, queries_dir):
        self._admin = admin
        self._reader = reader
        self._queries_dir = queries_dir

    def insert(self, table, rows):
        """Insert a list of dicts into `table`. Every dict must have the same keys."""
        if not rows:
            return
        columns = list(rows[0])
        placeholders = ", ".join(["%s"] * len(columns))
        sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
        with self._admin.cursor() as cursor:
            cursor.executemany(sql, [[row[column] for column in columns] for row in rows])

    def run(self, report):
        """Run db/queries/<report>.sql as a read-only user.

        Returns (column_names, rows). The file must hold exactly one SELECT.
        """
        # utf-8-sig: some Windows editors save a byte-order mark, which MySQL
        # would otherwise report as a syntax error at line 1.
        sql = (self._queries_dir / f"{report}.sql").read_text(encoding="utf-8-sig")
        with self._reader.cursor() as cursor:
            cursor.execute(sql)
            columns = [column[0] for column in cursor.description]
            rows = [tuple(row) for row in cursor.fetchall()]
        return columns, rows


def _sort_key(row):
    # None cannot be ordered against other values: sort it first, the rest by text.
    return tuple((value is not None, str(value)) for value in row)


def assert_report(result, columns, rows, ordered):
    """Compare a report's (column_names, rows) with what the story specifies.

    ordered=True compares row order too; use it only where the story gives one.
    Numbers compare by value, so Decimal('7.00') equals 7.
    """
    actual_columns, actual_rows = result
    assert actual_columns == columns, "column names or their order differ"
    expected_rows = [tuple(row) for row in rows]
    if not ordered:
        actual_rows = sorted(actual_rows, key=_sort_key)
        expected_rows = sorted(expected_rows, key=_sort_key)
    assert actual_rows == expected_rows


def day(text):
    """A DATE value for fixtures and expectations: day('2026-03-31')."""
    return date.fromisoformat(text)


def money(text):
    """A DECIMAL(10,2) value for fixtures and expectations: money('1250.00')."""
    return Decimal(text)


def reference_data(db):
    """The lookup rows nearly every test needs: two offices, three departments
    (Facilities has nobody in it), three job titles."""
    db.insert("locations", [
        {"location_id": 1, "city": "Austin", "country": "US"},
        {"location_id": 2, "city": "Toronto", "country": "CA"},
    ])
    db.insert("departments", [
        {"department_id": 10, "department_name": "Engineering", "location_id": 1},
        {"department_id": 20, "department_name": "Finance", "location_id": 2},
        {"department_id": 30, "department_name": "Facilities", "location_id": 1},
    ])
    db.insert("job_titles", [
        {"job_title_id": 1, "title": "Director", "pay_band": "E"},
        {"job_title_id": 2, "title": "Engineer", "pay_band": "C"},
        {"job_title_id": 3, "title": "Analyst", "pay_band": "B"},
    ])


def employee(employee_id, first_name, last_name, hire_date, **overrides):
    """One employees row with sensible defaults; override any column by name."""
    row = {
        "employee_id": employee_id,
        "first_name": first_name,
        "last_name": last_name,
        "email": f"{first_name}.{last_name}.{employee_id}@example.test".lower(),
        "hire_date": day(hire_date),
        "termination_date": None,
        "employment_type": "FULL_TIME",
        "department_id": 10,
        "job_title_id": 2,
        "manager_id": None,
    }
    for column, value in overrides.items():
        if column not in row:
            raise KeyError(f"employees has no column {column!r}")
        row[column] = day(value) if column.endswith("_date") and isinstance(value, str) else value
    return row
