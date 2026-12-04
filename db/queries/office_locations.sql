-- Office locations, for the facilities directory.
SELECT
  l.location_id,
  l.city,
  l.country
FROM locations AS l
ORDER BY
  l.country,
  l.city,
  l.location_id;
