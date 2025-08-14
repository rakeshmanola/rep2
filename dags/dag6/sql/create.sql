CREATE TABLE IF NOT EXISTS table2 (
    id VARCHAR(255),
    name VARCHAR(255),
    contact VARCHAR(255),
    email VARCHAR(255),
    city VARCHAR(255),
    country VARCHAR(255),
    plan VARCHAR(255),
    device VARCHAR(255),
    monthly_used_gb INT,
    monthly_bill_usd INT,
    last_payment_date DATE,
    support_issue VARCHAR(255),
    is_active VARCHAR(10),
    date DATE,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_id UNIQUE (id)
);
