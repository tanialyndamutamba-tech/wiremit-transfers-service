-- Sample data (fictional people only). Dates are relative to now so the
-- queries in queries.sql always have something to show. Times are UTC.

INSERT INTO customers (full_name, email) VALUES
    ('Tendai Moyo',     'tendai.moyo@example.com'),
    ('Rudo Chikwanha',  'rudo.chikwanha@example.com'),
    ('Farai Ncube',     'farai.ncube@example.com'),
    ('Chipo Dube',      'chipo.dube@example.com');   -- never sends a transfer

INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Grace Moyo',          '+263771000001'),
    (1, 'Tafara Moyo',         '+263771000002'),
    (2, 'Blessing Chikwanha',  '+263771000003'),
    (3, 'Nokuthula Ncube',     '+263771000004'),
    (2, 'Simba Phiri',         '+263771000005');

-- Amounts in cents. fee = 3% of amount, minimum 200; total = amount + fee
INSERT INTO transfers (customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at) VALUES
    (1, 1,  10000,  300,  10300, 'PAID',      datetime('now', 'start of month', '-3 days')),
    (1, 1,   5000,  200,   5200, 'PAID',      datetime('now', '-3 days')),
    (1, 2,  25000,  750,  25750, 'PENDING',   datetime('now', '-3 hours')),
    (1, 2,   1000,  200,   1200, 'CANCELLED', datetime('now', '-1 day')),
    (2, 3,  50000, 1500,  51500, 'PAID',      datetime('now', '-2 days')),
    (2, 5,   6667,  200,   6867, 'PENDING',   datetime('now', '-30 minutes')),
    (2, 3, 100000, 3000, 103000, 'FAILED',    datetime('now', '-5 days')),
    (3, 4,  20000,  600,  20600, 'PENDING',   datetime('now', '-26 hours')),
    (3, 4,   7500,  225,   7725, 'PAID',      datetime('now', 'start of month', '-10 days')),
    (3, 4,   2000,  200,   2200, 'PAID',      datetime('now', '-4 hours'));
