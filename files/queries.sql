-- (a) PENDING transfers older than 1 hour, with customer and recipient names
SELECT t.id,
       c.full_name AS customer,
       r.full_name AS recipient,
       t.amount_cents / 100.0 AS amount,
       t.created_at
FROM transfers t
JOIN customers  c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < datetime('now', '-1 hour')
ORDER BY t.created_at;

-- (b) Total amount and total fees per customer for this month, highest first.
-- Assumption: FAILED and CANCELLED transfers are excluded because no money
-- was taken or kept. Remove the status filter to count everything.
SELECT c.id,
       c.full_name AS customer,
       SUM(t.amount_cents) / 100.0 AS total_amount,
       SUM(t.fee_cents)    / 100.0 AS total_fees
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.created_at >= datetime('now', 'start of month')
  AND t.created_at <  datetime('now', 'start of month', '+1 month')
  AND t.status IN ('PENDING', 'PAID')
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC;

-- (c) Customers who have never sent a transfer
SELECT c.id, c.full_name, c.email
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM transfers t WHERE t.customer_id = c.id
);
