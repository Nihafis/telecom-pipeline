-- sql/schema.sql
CREATE TABLE events (
    id              SERIAL PRIMARY KEY,
    event_id        UUID NOT NULL,
    user_id         VARCHAR(20) NOT NULL,
    event_type      VARCHAR(30) NOT NULL,   -- login, package_renewal, payment
    status          VARCHAR(10) NOT NULL,   -- success, failed, retry
    amount          NUMERIC(10,2),          -- NULL ถ้าไม่ใช่ payment
    attempt_number  INT DEFAULT 1,          -- retry logic
    created_at      TIMESTAMP NOT NULL,
    phone_number    VARCHAR(30) NOT NULL
);

CREATE INDEX idx_events_created_at ON events(created_at);
CREATE INDEX idx_events_user_id ON events(user_id);
CREATE INDEX idx_events_type ON events(event_type);