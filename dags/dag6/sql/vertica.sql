SELECT
    id, name, contact, email, city, country, plan, device,
    monthly_used_gb, monthly_bill_usd, last_payment_date,
    support_issue, is_active, date, last_updated
FROM table2
WHERE last_updated > '%s';
