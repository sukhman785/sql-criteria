# Bug reports

Bug tests are already written and failing (`tests/`). A bug earns its points when its
category passes. The report describes what users see — finding the cause is part of
the work.

## B1 — Headcount at Q1 close is nearly empty (20 points)

Filed by: HR operations

Report: `db/queries/headcount_as_of_q1.sql`

The quarter-close headcount report is supposed to list everyone who was an employee
on 2026-03-31. We have roughly two dozen people on staff. The report lists two.

Looking at who it does list: both are people who have handed in their notice and are
leaving later this year. Nobody else appears — not the chief executive, not anyone who
joined this quarter.

**Expected**

- Everyone who was an employee on 2026-03-31 is listed: hired on or before that day,
  and not yet gone on that day (see `termination_date` in `docs/domain.md`).
- People who left before that day, or whose first day of no longer being an employee
  *is* that day, are not listed.
- People hired after that day are not listed.
- The columns and their order do not change; rows stay ordered by `employee_id`.
