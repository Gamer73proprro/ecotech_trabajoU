CREATE TABLE IF NOT EXISTS role (
    id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS permissions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    permission_name VARCHAR(255) NOT NULL
);

CREATE TABLE  IF NOT EXISTS role_permissions (
    role_id INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (role_id, permission_id),

    FOREIGN KEY (role_id) REFERENCES role(id),
    FOREIGN KEY (permission_id) REFERENCES permissions(id)
);

CREATE TABLE IF NOT EXISTS Person (
    id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(255) NOT NULL,
    last_name VARCHAR(255) NOT NULL,
);

CREATE TABLE IF NOT EXISTS employee(
    id INT PRIMARY KEY AUTO_INCREMENT,
    person_id INT NOT NULL,
    employee_email VARCHAR(255) NOT NULL,
    hire_date DATE NOT NULL,
    job_title VARCHAR(255) NOT NULL,
    salary_currency_encrypted VARCHAR(255) NOT NULL,
    salary_encrypted VARCHAR(255) NOT NULL,

    FOREIGN KEY (person_id) REFERENCES Person(id)
);

CREATE TABLE IF NOT EXISTS manager (
    id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT NOT NULL,

    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE IF NOT EXISTS department (
    id INT PRIMARY KEY AUTO_INCREMENT,
    department_name VARCHAR(255) NOT NULL,
    manager_id INT NOT NULL,
    FOREIGN KEY (manager_id) REFERENCES manager(id)
);

CREATE TABLE IF NOT EXISTS department_employees (
    department_id INT NOT NULL,
    employee_id INT NOT NULL,
    PRIMARY KEY (department_id, employee_id),

    FOREIGN KEY (department_id) REFERENCES department(id),
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE IF NOT EXISTS project (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_name VARCHAR(255) NOT NULL,
    description_of_project TEXT NOT NULL,
    start_project_date DATE NOT NULL,
    end_project_date DATE NOT NULL,

    FOREIGN KEY (department_id) REFERENCES department(id)
);

CREATE TABLE IF NOT EXISTS project_departments(
    project_id INT NOT NULL,
    department_id INT NOT NULL,
    PRIMARY KEY (project_id, department_id),

    FOREIGN KEY (project_id) REFERENCES project(id),
    FOREIGN KEY (department_id) REFERENCES department(id)
);

CREATE TABLE IF NOT EXISTS project_time_entry (
    id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT NOT NULL,
    project_id INT NOT NULL,
    work_date DATE NOT NULL,
    minutes_worked SMALLINT UNSIGNED NOT NULL,
    description VARCHAR(500),

    CONSTRAINT chk_minutes_worked CHECK (minutes_worked > 0),
    FOREIGN KEY (employee_id) REFERENCES employee(id),
    FOREIGN KEY (project_id) REFERENCES project(id),

    INDEX idx_time_entry_employee_date (employee_id, work_date),
    INDEX idx_time_entry_project_date (project_id, work_date)
);

CREATE TABLE IF NOT EXISTS user (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_name VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    employee_id INT NOT NULL,
    account_enabled BOOLEAN NOT NULL DEFAULT TRUE,

    FOREIGN KEY (role_id) REFERENCES role(id)
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);
