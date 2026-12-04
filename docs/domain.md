# Domain

The HR database of a mid-sized employer with offices in three countries. Everything
here is frozen at the close of fiscal Q1 2026: **2026-03-31** is "today" for every
report, and reports that need a date state it as a literal.

## Tables

| Table | One row per | Notes |
| --- | --- | --- |
| `locations` | office | `city`, `country` (two-letter code) |
| `departments` | department | belongs to one location; a department can have nobody in it |
| `job_titles` | job title | `pay_band` runs `A` (most junior) to `E` (most senior) |
| `employees` | person who works or has worked here | see below |
| `salary_history` | change of annual salary | a new row each time a salary changes; `effective_date` is the first day it applies |
| `pay_runs` | pay period | identified by its `pay_date` |
| `pay_items` | line on a pay slip | `item_type` is `BASE`, `OVERTIME`, `BONUS` or `DEDUCTION` |
| `leave_requests` | request for time off | `status` is `PENDING`, `APPROVED` or `REJECTED` |

`db/schema.sql` is the full definition. `db/seed.sql` is sample data to explore.

## Employees

- `hire_date` is the person's first day as an employee.
- `termination_date` is the **first day the person is no longer an employee**. It has
  no value until a leaving date is known. A leaving date can be in the future: someone
  who has given notice has one, and is still an employee until that day arrives.
- `employment_type` is `FULL_TIME`, `PART_TIME` or `CONTRACT`. Full-time and part-time
  staff are *permanent staff*; contractors are not.
- `department_id` has no value for people not assigned to a department.
- `manager_id` is the `employee_id` of the person's manager. The person at the top of
  the company has none.

## Money

Every amount is a positive decimal with two places. *Gross pay* is base + overtime +
bonus; deductions are never part of gross.

## Ground rules for reports

- One report per file in `db/queries/`, and exactly one `SELECT` statement per file.
- Reports only read. They run as a database user that cannot change anything.
- Refer to tables by name alone (`employees`, not `hr.employees`). Reports must run
  against whichever database they are pointed at.
- No clock functions. A report that depends on "today" would give a different answer
  tomorrow; use the date the story gives you.
- Leave `db/schema.sql` and `db/seed.sql` as they are.
