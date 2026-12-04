-- HR database schema. Loaded into `hr` (with seed data) and into `hr_test`
-- (empty, for the test suite). No CREATE DATABASE and no USE: the caller picks
-- the database.

CREATE TABLE locations (
  location_id INT NOT NULL,
  city        VARCHAR(60) NOT NULL,
  country     CHAR(2) NOT NULL,
  PRIMARY KEY (location_id)
);

CREATE TABLE departments (
  department_id   INT NOT NULL,
  department_name VARCHAR(60) NOT NULL,
  location_id     INT NOT NULL,
  PRIMARY KEY (department_id),
  UNIQUE KEY uq_departments_name (department_name),
  CONSTRAINT fk_departments_location FOREIGN KEY (location_id) REFERENCES locations (location_id)
);

CREATE TABLE job_titles (
  job_title_id INT NOT NULL,
  title        VARCHAR(60) NOT NULL,
  pay_band     CHAR(1) NOT NULL,
  PRIMARY KEY (job_title_id),
  CONSTRAINT ck_job_titles_band CHECK (pay_band IN ('A', 'B', 'C', 'D', 'E'))
);

CREATE TABLE employees (
  employee_id      INT NOT NULL,
  first_name       VARCHAR(40) NOT NULL,
  last_name        VARCHAR(40) NOT NULL,
  email            VARCHAR(120) NOT NULL,
  hire_date        DATE NOT NULL,
  termination_date DATE NULL,
  employment_type  VARCHAR(10) NOT NULL,
  department_id    INT NULL,
  job_title_id     INT NOT NULL,
  manager_id       INT NULL,
  PRIMARY KEY (employee_id),
  UNIQUE KEY uq_employees_email (email),
  CONSTRAINT ck_employees_type CHECK (employment_type IN ('FULL_TIME', 'PART_TIME', 'CONTRACT')),
  CONSTRAINT fk_employees_department FOREIGN KEY (department_id) REFERENCES departments (department_id),
  CONSTRAINT fk_employees_job_title FOREIGN KEY (job_title_id) REFERENCES job_titles (job_title_id),
  CONSTRAINT fk_employees_manager FOREIGN KEY (manager_id) REFERENCES employees (employee_id)
);

CREATE TABLE salary_history (
  salary_history_id INT NOT NULL,
  employee_id       INT NOT NULL,
  effective_date    DATE NOT NULL,
  annual_salary     DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (salary_history_id),
  UNIQUE KEY uq_salary_history_employee_date (employee_id, effective_date),
  CONSTRAINT fk_salary_history_employee FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
);

CREATE TABLE pay_runs (
  pay_run_id   INT NOT NULL,
  pay_date     DATE NOT NULL,
  period_start DATE NOT NULL,
  period_end   DATE NOT NULL,
  PRIMARY KEY (pay_run_id),
  UNIQUE KEY uq_pay_runs_pay_date (pay_date)
);

CREATE TABLE pay_items (
  pay_item_id INT NOT NULL,
  pay_run_id  INT NOT NULL,
  employee_id INT NOT NULL,
  item_type   VARCHAR(10) NOT NULL,
  amount      DECIMAL(10,2) NOT NULL,
  PRIMARY KEY (pay_item_id),
  CONSTRAINT ck_pay_items_type CHECK (item_type IN ('BASE', 'OVERTIME', 'BONUS', 'DEDUCTION')),
  CONSTRAINT ck_pay_items_amount CHECK (amount >= 0),
  CONSTRAINT fk_pay_items_pay_run FOREIGN KEY (pay_run_id) REFERENCES pay_runs (pay_run_id),
  CONSTRAINT fk_pay_items_employee FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
);

CREATE TABLE leave_requests (
  leave_request_id INT NOT NULL,
  employee_id      INT NOT NULL,
  leave_type       VARCHAR(10) NOT NULL,
  start_date       DATE NOT NULL,
  end_date         DATE NOT NULL,
  days             INT NOT NULL,
  status           VARCHAR(10) NOT NULL,
  PRIMARY KEY (leave_request_id),
  CONSTRAINT ck_leave_requests_type CHECK (leave_type IN ('VACATION', 'SICK', 'UNPAID')),
  CONSTRAINT ck_leave_requests_status CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
  CONSTRAINT fk_leave_requests_employee FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
);
