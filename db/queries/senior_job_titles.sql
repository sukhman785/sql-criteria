-- Job titles in the two senior pay bands (D and E).
SELECT
  jt.title,
  jt.pay_band
FROM job_titles AS jt
WHERE jt.pay_band IN ('D', 'E')
ORDER BY
  jt.pay_band DESC,
  jt.title,
  jt.job_title_id;
