"""Look at the seed data in `hr`. Not graded.

    python tools/run_report.py <report>   run db/queries/<report>.sql
    python tools/run_report.py --shell    type SQL, end each statement with ;

Connects as a read-only user, so nothing you run here can change the data.
Connection settings come from DB_HOST / DB_PORT.
"""
import os
import sys
from pathlib import Path

import pymysql

QUERIES = Path(__file__).resolve().parent.parent / "db" / "queries"


def connect():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user="hr_reader", password="practice-only", database="hr", connect_timeout=10,
    )


def run(connection, sql):
    """Execute one statement and print its result as a table. Returns 0 or 1."""
    with connection.cursor() as cursor:
        try:
            cursor.execute(sql)
        except pymysql.err.MySQLError as error:
            print(f"MySQL error {error.args[0]}: {error.args[-1]}")
            return 1
        if cursor.description is None:
            print("(no result set)")
            return 0
        columns = [column[0] for column in cursor.description]
        rows = [["NULL" if value is None else str(value) for value in row] for row in cursor.fetchall()]
    widths = [max([len(column)] + [len(row[i]) for row in rows]) for i, column in enumerate(columns)]
    print("  ".join(column.ljust(width) for column, width in zip(columns, widths)))
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(value.ljust(width) for value, width in zip(row, widths)))
    print(f"({len(rows)} row{'' if len(rows) == 1 else 's'})")
    return 0


def shell(connection):
    print("hr database, read-only. End each statement with ;  -  quit or Ctrl-D to leave.")
    pending = []
    while True:
        try:
            line = input("sql> " if not pending else "  -> ")
        except EOFError:
            print()
            return 0
        if not pending and line.strip().lower() in ("quit", "exit", "\\q"):
            return 0
        pending.append(line)
        if line.rstrip().endswith(";"):
            run(connection, "\n".join(pending))
            pending = []


def main(argv):
    if len(argv) != 2:
        names = ", ".join(sorted(path.stem for path in QUERIES.glob("*.sql")))
        print(f"usage: python tools/run_report.py <report>   |   --shell\nreports: {names}")
        return 2
    path = QUERIES / f"{argv[1].removesuffix('.sql')}.sql"
    if argv[1] != "--shell" and not path.is_file():
        print(f"No such report: {path}")
        return 2
    try:
        connection = connect()
    except pymysql.err.OperationalError as error:
        print(f"Cannot reach the hr database ({error.args[-1]}). See README.md, 'Running the checks'.")
        return 3
    if argv[1] == "--shell":
        return shell(connection)
    return run(connection, path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
