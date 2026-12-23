
PRAGMA foreign_keys = ON;

-- 1. Employee information
CREATE TABLE IF NOT EXISTS employees (
    employee_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    designation TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

-- 2. Employee leave balances
CREATE TABLE IF NOT EXISTS leave_balances (
    employee_id TEXT PRIMARY KEY,
    casual_leaves INTEGER NOT NULL DEFAULT 0,
    sick_leaves INTEGER NOT NULL DEFAULT 0,

    FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id)
        ON DELETE CASCADE,

    CHECK (casual_leaves >= 0),
    CHECK (sick_leaves >= 0)
);

-- 3. Leave applications
CREATE TABLE IF NOT EXISTS leave_requests (
    request_id TEXT PRIMARY KEY,
    employee_id TEXT NOT NULL,
    leave_type TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    total_days INTEGER NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',

    FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id),

    CHECK (leave_type IN ('casual', 'sick')),
    CHECK (total_days > 0),
    CHECK (status IN ('Pending', 'Approved', 'Rejected', 'Cancelled'))
);

-- 4. HR policies
CREATE TABLE IF NOT EXISTS hr_policies (
    policy_id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_type TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    rules TEXT NOT NULL
);
