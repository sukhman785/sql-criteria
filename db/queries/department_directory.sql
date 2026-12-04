-- Department directory: every department, alphabetically.
SELECT
  d.department_id,
  d.department_name
FROM departments AS d
ORDER BY
  d.department_name;
