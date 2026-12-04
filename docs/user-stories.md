# User stories

Story tests are already written (`tests/`). A story earns its points when its whole
category passes. The tests define the output exactly: column names in order, the rows,
and the row order. How you write the query is your call.

Each story's report file exists already and runs — it just returns nothing useful yet.

## S1 — New hires of 2025 (25 points)

HR is preparing the annual onboarding review and wants everyone who joined as
permanent staff during 2025.

Write the report in `db/queries/new_hires_2025.sql`.

**Acceptance criteria**

- One row per employee whose `hire_date` falls in calendar year 2025 and who is
  permanent staff (see `docs/domain.md`).
- People who joined in 2025 and have since left are still new hires of 2025.
- Output columns, in this order: `employee_id`, `first_name`, `last_name`,
  `hire_date`, `employment_type`.
- Ordered by `hire_date` (earliest first), then `last_name`, then `employee_id`.

## S2 — Employee roster (25 points)

The people team wants one list of everybody on file — current and former, permanent
and contract — with where they sit and who they report to.

Write the report in `db/queries/employee_roster.sql`.

**Acceptance criteria**

- Exactly one row per row in `employees`. Nobody is left out, and nobody appears twice.
- Output columns, in this order:
  - `employee_id`
  - `employee_name` — first name, a space, last name
  - `job_title` — the title's name
  - `department_name` — NULL for someone not assigned to a department
  - `manager_name` — the manager's first name, a space, last name; NULL for someone
    with no manager
- Ordered by `employee_id`.
