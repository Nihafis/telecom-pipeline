# loader/batch_loader.py
import psycopg2
import psycopg2.extras
from generator.event_generator import generate_dataset

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'dbname': 'telecom',
    'user': 'pipeline',
    'password': 'pipeline123'
}

def load_events(events: list[dict]):
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    # executemany ช้า — ใช้ execute_values แทน (bulk insert)
    psycopg2.extras.execute_values(
        cur,
        """
        INSERT INTO events
            (event_id, user_id, event_type, status, amount, attempt_number, created_at, phone_number)
        VALUES %s
        """,
        [(
            e['event_id'], e['user_id'], e['event_type'], e['status'],
            e['amount'], e['attempt_number'], e['created_at'], e['phone_number']
        ) for e in events],
        page_size=1000   # insert ทีละ 1000 rows
    )

    conn.commit()
    cur.close()
    conn.close()
    print(f"Loaded {len(events)} events successfully")


if __name__ == "__main__":
    events = generate_dataset(50000)
    load_events(events)