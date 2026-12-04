"""Exit 0 when MySQL answers a query, 1 when it does not, 2 when the driver is missing.

    python tools/db_ready.py            one attempt
    python tools/db_ready.py --wait 90  keep trying for up to 90 seconds

Used by the check scripts and the grader, so "the database is down" is always
reported as exactly that and never as a failed work item.
"""
import os
import sys
import time

try:
    import pymysql
except ImportError:
    print("The MySQL driver is not installed. Run: pip install -r requirements.txt")
    sys.exit(2)

HOST = os.environ.get("DB_HOST", "127.0.0.1")
PORT = int(os.environ.get("DB_PORT", "3306"))


def answers():
    try:
        connection = pymysql.connect(host=HOST, port=PORT, user="root", password="practice-only",
                                     connect_timeout=5)
    except pymysql.err.MySQLError as error:
        return str(error.args[-1])
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    finally:
        connection.close()
    return None


def main(argv):
    wait = int(argv[2]) if len(argv) == 3 and argv[1] == "--wait" else 0
    deadline = time.monotonic() + wait
    while True:
        problem = answers()
        if problem is None:
            print(f"MySQL is answering at {HOST}:{PORT}.")
            return 0
        if time.monotonic() >= deadline:
            print(f"MySQL is not answering at {HOST}:{PORT}: {problem}")
            return 1
        time.sleep(2)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
