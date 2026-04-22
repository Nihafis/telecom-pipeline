import uuid
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('th_TH')

EVENT_TYPES = ['login', 'package_renewal', 'payment']

# realistic weights — login เยอะสุด, renewal น้อยสุด
EVENT_WEIGHTS = [0.60, 0.15, 0.25]

# simulate rush hour: 8-9am, 12-1pm, 6-8pm มี traffic สูง
def get_realistic_timestamp(base_date: datetime) -> datetime:
    hour_weights = {
        0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 2,
        6: 3, 7: 5, 8: 9, 9: 8,   # morning rush
        10: 6, 11: 7, 12: 9, 13: 8,  # lunch
        14: 6, 15: 6, 16: 7, 17: 8,
        18: 9, 19: 9, 20: 7,       # evening rush
        21: 5, 22: 3, 23: 2
    }
    hour = random.choices(
        list(hour_weights.keys()),
        weights=list(hour_weights.values())
    )[0]
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return base_date.replace(hour=hour, minute=minute, second=second)

def generate_event(user_id: str, phone: str, base_date: datetime) -> dict:
    event_type = random.choices(EVENT_TYPES, weights=EVENT_WEIGHTS)[0]

    # simulate partial fail: 5% failed, 3% retry
    rand = random.random()
    if rand < 0.05:
        status = 'failed'
        attempt = 1
    elif rand < 0.08:
        status = 'success'
        attempt = random.randint(2, 3)   # สำเร็จแต่ต้อง retry ก่อน
    else:
        status = 'success'
        attempt = 1

    amount = None
    if event_type == 'payment':
        amount = round(random.choice([99, 199, 299, 599, 999]) * random.uniform(0.9, 1.1), 2)
    elif event_type == 'package_renewal':
        amount = round(random.choice([199, 399, 599]), 2)

    return {
        'event_id': str(uuid.uuid4()),
        'user_id': user_id,
        'event_type': event_type,
        'status': status,
        'amount': amount,
        'attempt_number': attempt,
        'created_at': get_realistic_timestamp(base_date),
        'phone_number': phone
    }
    
def generate_dataset(n_events: int = 50000, n_days: int = 30) -> list[dict]:
    # สร้าง user pool ก่อน — realistic: ~5k users active ใน 30 วัน
    phone = f"0{random.choice([6,8,9])}{random.randint(10000000, 99999999)}"
    users = [
        (f"USR{str(i).zfill(6)}", phone)
        for i in range(5000)
    ]

    events = []
    base = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    for _ in range(n_events):
        user_id, phone = random.choice(users)
        day_offset = random.randint(0, n_days - 1)
        base_date = base - timedelta(days=day_offset)
        events.append(generate_event(user_id, phone, base_date))

    return events


if __name__ == "__main__":
    print("Generating 50,000 events...")
    data = generate_dataset(50000)
    print(f"Done: {len(data)} events")
    print(f"Sample: {data[0]}")
