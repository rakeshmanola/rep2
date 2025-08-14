MERGE INTO table2 AS target
USING (
    SELECT
        %s AS id, %s AS name, %s AS contact, %s AS email, %s AS city,
        %s AS country, %s AS plan, %s AS device, %s AS monthly_used_gb,
        %s AS monthly_bill_usd, %s AS last_payment_date, %s AS support_issue,
        %s AS is_active, %s AS date, %s AS last_updated
) AS source
ON target.id = source.id
WHEN MATCHED THEN UPDATE SET
    name = source.name,
    contact = source.contact,
    email = source.email,
    city = source.city,
    country = source.country,
    plan = source.plan,
    device = source.device,
    monthly_used_gb = source.monthly_used_gb,
    monthly_bill_usd = source.monthly_bill_usd,
    last_payment_date = source.last_payment_date,
    support_issue = source.support_issue,
    is_active = source.is_active,
    date = source.date,
    last_updated = source.last_updated
WHEN NOT MATCHED THEN INSERT (
    id, name, contact, email, city, country, plan, device,
    monthly_used_gb, monthly_bill_usd, last_payment_date,
    support_issue, is_active, date, last_updated
) VALUES (
    source.id, source.name, source.contact, source.email, source.city,
    source.country, source.plan, source.device, source.monthly_used_gb,
    source.monthly_bill_usd, source.last_payment_date, source.support_issue,
    source.is_active, source.date, source.last_updated
);
