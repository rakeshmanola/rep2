INSERT INTO table1 (
    customer_id,
    name,
    phone_number,
    email,
    city,
    country,
    plan,
    device,
    monthly_usage_gb,
    monthly_bill_usd,
    last_payment_date,
    support_issue,
    is_active,
    date,
    last_updated
) VALUES (
    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
);
