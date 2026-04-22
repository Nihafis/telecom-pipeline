-- sql/reports.sql

-- 1. Daily Active Users (DAU)
SELECT
    DATE(created_at) AS date,
    COUNT(DISTINCT user_id) AS dau
FROM events
GROUP BY DATE(created_at)
ORDER BY date DESC;

-- 2. Total transactions per day (payment only)
SELECT
    DATE(created_at) AS date,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_revenue,
    AVG(amount) AS avg_amount
FROM events
WHERE event_type = 'payment' AND status = 'success'
GROUP BY DATE(created_at)
ORDER BY date DESC;

-- 3. Error rate per hour (สำคัญ — นี่คือ metric จริงที่ ops ดู)
SELECT
    DATE_TRUNC('hour', created_at) AS hour,
    COUNT(*) AS total_events,
    COUNT(*) FILTER (WHERE status = 'failed') AS failed_events,
    ROUND(
        COUNT(*) FILTER (WHERE status = 'failed') * 100.0 / COUNT(*), 2
    ) AS error_rate_pct
FROM events
GROUP BY DATE_TRUNC('hour', created_at)
ORDER BY hour DESC
LIMIT 48;