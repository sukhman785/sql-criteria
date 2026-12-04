#!/usr/bin/env bash
# Runs the same per-category checks the grader runs.
set -uo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root" || exit 1
export TZ=UTC
manifest="$root/scenario.json"

if [ ! -f "$manifest" ]; then
  echo "scenario.json not found at ${manifest} — cannot tell which work items to check."
  exit 1
fi

# scenario.json is the same file the grader reads. Parsed with sed rather than jq
# because jq is not installed everywhere this runs; CI keeps the file in the
# one-key-per-line shape this depends on.
categories=$(sed -n 's/.*"category"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$manifest")

if [ -z "$categories" ]; then
  echo "No work items found in ${manifest}. Expected \"category\" entries — is the file valid JSON?"
  exit 1
fi

declare -A results
overall=0

echo "Building..."
if ! python -m compileall -q tests tools; then
  echo "BUILD FAILED — fix the syntax errors before running the checks."
  echo "(If imports are missing, run: pip install -r requirements.txt)"
  exit 1
fi

# The reports run against a real MySQL. In a Codespace it is already running.
# On a local clone this starts it in Docker the first time and reuses it after.
db_container="hr-reports-db"
db_image="mysql:8.4"
echo "Checking the database..."
python tools/db_ready.py > /dev/null 2>&1
db_state=$?
if [ "$db_state" -eq 2 ]; then
  echo "DEPENDENCIES MISSING — run: pip install -r requirements.txt"
  exit 1
fi
# Right after a Codespace resumes, MySQL can take a few seconds to answer.
if [ "$db_state" -ne 0 ] && [ "${CODESPACES:-}" = "true" ] && ! command -v docker > /dev/null 2>&1; then
  echo "The database is not answering yet — waiting up to 30 seconds for it to start..."
  python tools/db_ready.py --wait 30 > /dev/null 2>&1
  db_state=$?
fi
if [ "$db_state" -ne 0 ]; then
  if ! command -v docker > /dev/null 2>&1; then
    echo "DATABASE NOT RUNNING — nothing is answering at ${DB_HOST:-127.0.0.1}:${DB_PORT:-3306}."
    if [ "${CODESPACES:-}" = "true" ]; then
      echo "In a Codespace the database starts with the container. Rebuild it: Command Palette > Codespaces: Rebuild Container."
    else
      echo "Docker is not installed. Open this repository in a Codespace, or install Docker and Python 3.11 and run this again."
    fi
    exit 1
  fi
  if [ -n "$(docker ps -aq -f "name=^${db_container}$")" ]; then
    echo "Starting the existing ${db_container} container..."
    docker start "$db_container" > /dev/null
    started=$?
  else
    echo "Starting MySQL in Docker as ${db_container} (first run downloads the image)..."
    # pwd -W gives Git Bash a Windows path Docker can mount; elsewhere plain pwd.
    host_root="$(pwd -W 2> /dev/null || pwd)"
    MSYS_NO_PATHCONV=1 docker run -d --name "$db_container" \
      -e MYSQL_ROOT_PASSWORD=practice-only -e MYSQL_DATABASE=hr -e TZ=UTC \
      -p "127.0.0.1:${DB_PORT:-3306}:3306" \
      -v "${host_root}/db/schema.sql:/docker-entrypoint-initdb.d/01-schema.sql:ro" \
      -v "${host_root}/db/seed.sql:/docker-entrypoint-initdb.d/02-seed.sql:ro" \
      -v "${host_root}/.devcontainer/init-reader.sql:/docker-entrypoint-initdb.d/03-reader.sql:ro" \
      "$db_image" > /dev/null
    started=$?
  fi
  if [ "$started" -ne 0 ] || ! python tools/db_ready.py --wait 120; then
    echo "DATABASE NOT RUNNING — the ${db_container} container did not come up. Try: docker logs ${db_container}"
    echo "If something else is already using port ${DB_PORT:-3306}, pick a free one: remove the container (docker rm -f ${db_container}), set DB_PORT, and run this again."
    exit 1
  fi
fi

for category in $categories; do
  echo ""
  echo "=== ${category} ==="
  rm -rf reports
  if python -m pytest -m "${category}" --junitxml="reports/${category}.xml" < /dev/null; then
    suite_passed=1
  else
    suite_passed=0
  fi

  # An unmatched marker exits 5 (not a failure), so the exit code alone cannot be
  # trusted in either direction. executed = tests - skipped from the report is
  # what tells "all passed" from "none ran" from "some dodged": any skipped test
  # zeroes the category, same as the grader.
  report="reports/${category}.xml"
  tests=""
  skipped=""
  if [ -e "$report" ]; then
    tests=$(sed -n 's/.*<testsuite [^>]*tests="\([0-9]*\)".*/\1/p' "$report" | head -1)
    skipped=$(sed -n 's/.*<testsuite [^>]*skipped="\([0-9]*\)".*/\1/p' "$report" | head -1)
  fi
  executed=$(( ${tests:-0} - ${skipped:-0} ))

  if [ "$executed" -le 0 ]; then
    results[$category]="NO TESTS"
    overall=1
  elif [ "${skipped:-0}" -gt 0 ]; then
    results[$category]="SKIPPED"
    overall=1
  elif [ "$suite_passed" -eq 1 ]; then
    results[$category]="PASS"
  else
    results[$category]="FAIL"
    overall=1
  fi
done

# A database that died part-way would otherwise read as failed work items.
if ! python tools/db_ready.py > /dev/null 2>&1; then
  echo ""
  echo "DATABASE STOPPED during the run — the results above are not meaningful. Run this again."
  exit 1
fi

echo ""
echo "================ SUMMARY ================"
for category in $categories; do
  printf '%-12s %s\n' "$category" "${results[$category]}"
done
echo "========================================"

exit $overall
