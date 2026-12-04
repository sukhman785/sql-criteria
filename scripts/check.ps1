# Runs the same per-category checks the grader runs.
$ErrorActionPreference = 'Continue'

$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
$env:TZ = 'UTC'
$manifest = Join-Path $root 'scenario.json'

if (-not (Test-Path $manifest)) {
    Write-Host "scenario.json not found at $manifest - cannot tell which work items to check."
    exit 1
}

# scenario.json is the same file the grader reads.
$categories = (Get-Content $manifest -Raw | ConvertFrom-Json).categories.category

if (-not $categories) {
    Write-Host "No work items found in $manifest. Expected 'category' entries - is the file valid JSON?"
    exit 1
}

Write-Host 'Building...'
python -m compileall -q tests tools
if ($LASTEXITCODE -ne 0) {
    Write-Host 'BUILD FAILED - fix the syntax errors before running the checks.'
    Write-Host '(If imports are missing, run: pip install -r requirements.txt)'
    exit 1
}

# The reports run against a real MySQL. In a Codespace it is already running.
# On a local clone this starts it in Docker the first time and reuses it after.
$dbContainer = 'hr-reports-db'
$dbImage = 'mysql:8.4'
$dbHost = if ($env:DB_HOST) { $env:DB_HOST } else { '127.0.0.1' }
$dbPort = if ($env:DB_PORT) { $env:DB_PORT } else { '3306' }
Write-Host 'Checking the database...'
python tools/db_ready.py | Out-Null
if ($LASTEXITCODE -eq 2) {
    Write-Host 'DEPENDENCIES MISSING - run: pip install -r requirements.txt'
    exit 1
}
# Right after a Codespace resumes, MySQL can take a few seconds to answer.
if ($LASTEXITCODE -ne 0 -and $env:CODESPACES -eq 'true' -and -not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host 'The database is not answering yet - waiting up to 30 seconds for it to start...'
    python tools/db_ready.py --wait 30 | Out-Null
}
if ($LASTEXITCODE -ne 0) {
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        Write-Host "DATABASE NOT RUNNING - nothing is answering at ${dbHost}:${dbPort}."
        if ($env:CODESPACES -eq 'true') {
            Write-Host 'In a Codespace the database starts with the container. Rebuild it: Command Palette > Codespaces: Rebuild Container.'
        }
        else {
            Write-Host 'Docker is not installed. Open this repository in a Codespace, or install Docker and Python 3.11 and run this again.'
        }
        exit 1
    }
    if (docker ps -aq -f "name=^$dbContainer$") {
        Write-Host "Starting the existing $dbContainer container..."
        docker start $dbContainer | Out-Null
        $started = ($LASTEXITCODE -eq 0)
    }
    else {
        Write-Host "Starting MySQL in Docker as $dbContainer (first run downloads the image)..."
        docker run -d --name $dbContainer `
            -e MYSQL_ROOT_PASSWORD=practice-only -e MYSQL_DATABASE=hr -e TZ=UTC `
            -p "127.0.0.1:${dbPort}:3306" `
            -v "$root/db/schema.sql:/docker-entrypoint-initdb.d/01-schema.sql:ro" `
            -v "$root/db/seed.sql:/docker-entrypoint-initdb.d/02-seed.sql:ro" `
            -v "$root/.devcontainer/init-reader.sql:/docker-entrypoint-initdb.d/03-reader.sql:ro" `
            $dbImage | Out-Null
        $started = ($LASTEXITCODE -eq 0)
    }
    if ($started) { python tools/db_ready.py --wait 120 }
    if (-not $started -or $LASTEXITCODE -ne 0) {
        Write-Host "DATABASE NOT RUNNING - the $dbContainer container did not come up. Try: docker logs $dbContainer"
        Write-Host "If something else is already using port $dbPort, pick a free one: remove the container (docker rm -f $dbContainer), set DB_PORT, and run this again."
        exit 1
    }
}

$results = [ordered]@{}
$overall = 0

foreach ($category in $categories) {
    Write-Host ''
    Write-Host "=== $category ==="
    if (Test-Path (Join-Path $root 'reports')) {
        Remove-Item -Recurse -Force (Join-Path $root 'reports')
    }
    python -m pytest -m $category --junitxml="reports/$category.xml"
    $suitePassed = ($LASTEXITCODE -eq 0)

    # An unmatched marker exits 5 (not a failure), so the exit code alone cannot
    # be trusted in either direction. executed = tests - skipped from the report
    # is what tells "all passed" from "none ran" from "some dodged": any skipped
    # test zeroes the category, same as the grader.
    $report = Join-Path $root "reports/$category.xml"
    $tests = 0
    $skipped = 0
    if (Test-Path $report) {
        $suite = ([xml](Get-Content $report -Raw)).SelectSingleNode('//testsuite')
        if ($suite) {
            $tests = [int]$suite.tests
            $skipped = [int]$suite.skipped
        }
    }
    $executed = $tests - $skipped

    if ($executed -le 0) {
        $results[$category] = 'NO TESTS'
        $overall = 1
    }
    elseif ($skipped -gt 0) {
        $results[$category] = 'SKIPPED'
        $overall = 1
    }
    elseif ($suitePassed) {
        $results[$category] = 'PASS'
    }
    else {
        $results[$category] = 'FAIL'
        $overall = 1
    }
}

# A database that died part-way would otherwise read as failed work items.
python tools/db_ready.py | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host ''
    Write-Host 'DATABASE STOPPED during the run - the results above are not meaningful. Run this again.'
    exit 1
}

Write-Host ''
Write-Host '================ SUMMARY ================'
foreach ($category in $categories) {
    '{0,-12} {1}' -f $category, $results[$category] | Write-Host
}
Write-Host '========================================'

exit $overall
}
finally {
    Pop-Location
}
