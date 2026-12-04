"""Database fixtures for the report tests.

Every test gets an empty copy of the schema (`hr_test`), inserts the handful of
rows it needs, and runs one report file against them. Nothing here reads the
seed data in `hr`, so the seed is yours to explore and cannot affect a result.

Connection settings come from DB_HOST / DB_PORT (defaults 127.0.0.1:3306).
"""
import os
from pathlib import Path

import pymysql
import pytest

from helpers import ReportDatabase

ROOT = Path(__file__).resolve().parent.parent
HOST = os.environ.get("DB_HOST", "127.0.0.1")
PORT = int(os.environ.get("DB_PORT", "3306"))
ADMIN_USER = "root"
PASSWORD = "practice-only"
TEST_DATABASE = "hr_test"
REPORT_USER = "report_runner"


def _statements(sql_text):
    """Split the schema file into statements. It has no semicolons inside string
    literals or comments, which is all this relies on."""
    lines = [line for line in sql_text.splitlines() if not line.lstrip().startswith("--")]
    return [part.strip() for part in "\n".join(lines).split(";") if part.strip()]


@pytest.fixture(scope="session")
def _test_schema():
    try:
        admin = pymysql.connect(host=HOST, port=PORT, user=ADMIN_USER, password=PASSWORD,
                                autocommit=True, connect_timeout=10)
    except pymysql.err.OperationalError as error:
        pytest.exit(
            f"Cannot reach MySQL at {HOST}:{PORT} ({error.args[-1]}). "
            "Start the database first - see README.md, 'Running the checks'.",
            returncode=3,
        )
    with admin.cursor() as cursor:
        cursor.execute(f"DROP DATABASE IF EXISTS {TEST_DATABASE}")
        cursor.execute(f"CREATE DATABASE {TEST_DATABASE}")
        cursor.execute(f"USE {TEST_DATABASE}")
        for statement in _statements((ROOT / "db" / "schema.sql").read_text(encoding="utf-8")):
            cursor.execute(statement)
        cursor.execute(f"CREATE USER IF NOT EXISTS '{REPORT_USER}'@'%' IDENTIFIED BY '{PASSWORD}'")
        cursor.execute(f"GRANT SELECT ON {TEST_DATABASE}.* TO '{REPORT_USER}'@'%'")
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]
    yield admin, tables
    admin.close()


@pytest.fixture
def db(_test_schema):
    """An empty hr_test database: `db.insert(table, rows)`, then `db.run(report)`."""
    admin, tables = _test_schema
    with admin.cursor() as cursor:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        for table in tables:
            cursor.execute(f"TRUNCATE TABLE {table}")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    # A report that runs away is stopped after 10 seconds instead of hanging the run.
    reader = pymysql.connect(host=HOST, port=PORT, user=REPORT_USER, password=PASSWORD,
                             database=TEST_DATABASE, autocommit=True, connect_timeout=10,
                             init_command="SET SESSION MAX_EXECUTION_TIME = 10000")
    yield ReportDatabase(admin, reader, ROOT / "db" / "queries")
    reader.close()
