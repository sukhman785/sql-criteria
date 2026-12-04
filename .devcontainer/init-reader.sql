-- The account you explore the seed data with. It can read `hr` and nothing else.
CREATE USER 'hr_reader'@'%' IDENTIFIED BY 'practice-only';
GRANT SELECT ON hr.* TO 'hr_reader'@'%';
