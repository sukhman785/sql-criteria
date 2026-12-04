# Rubric

Applied by a reviewer reading your diff against `baseline`. The grader scores what
tests can see; this covers what they cannot. Five items, equal weight.

- **R1 — The work is in the report.** Each change is in the report file its story or
  bug names. The schema, the sample data and the shipped tests are untouched.
- **R2 — The output contract is explicit.** Columns are named one by one, never
  `SELECT *`; every report has an `ORDER BY` that fully decides the row order.
- **R3 — Missing values are handled on purpose.** Where a column can have no value, or
  a related row may not exist, the query shows that you decided what should happen —
  it does not just happen to pass.
- **R4 — You added a case of your own.** At least one new test case the shipped suite
  does not cover. A case is a handful of rows and the result you expect: copy an
  existing test, change the rows, change the expectation.
- **R5 — The diff reads like the codebase.** The shipped reports' layout, keyword case
  and aliasing; no commented-out attempts; no unrelated reformatting.
