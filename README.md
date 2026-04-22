# Real-time Telecom Data Pipeline
> MyAIS Simulation — Portfolio Project | Mid Software Developer → Data Engineer

---

## 1. Problem Statement

ระบบ telecom อย่าง MyAIS มี user events หลายล้าน events ต่อวัน ไม่ว่าจะเป็น login, payment, หรือ package renewal การที่จะเข้าใจ behavior ของ user, ตรวจจับ error spike, หรือดู revenue real-time ต้องมี data pipeline ที่รองรับทั้ง batch และ streaming ได้

Project นี้จำลองระบบดังกล่าวตั้งแต่ event generation → ingestion → processing → visualization โดยใช้ production-grade tools และ patterns ที่ใช้จริงในองค์กร

---

## 2. Architecture

```
Event Generator → Kafka → Stream Processor → PostgreSQL → Dashboard
     (Python)              (Faust/Flink)      (TimeSeries)  (Grafana)
```

**Phase ปัจจุบัน (Phase 1 — Batch Pipeline):**
```
Event Generator (Python) → PostgreSQL → SQL Reports
```

---

## 3. Design Decisions

### ทำไมถึงเลือก PostgreSQL (ไม่ใช่ MongoDB)?
- Event data มี schema ชัดเจน (event_type, status, amount) → relational ดีกว่า document store
- ต้องการ aggregation query ที่ซับซ้อน (GROUP BY hour, FILTER) → SQL มีประสิทธิภาพกว่า
- Phase ถัดไปจะใช้ TimescaleDB extension บน PostgreSQL สำหรับ time-series data โดยไม่ต้องเปลี่ยน stack

### ทำไม simulate retry logic?
- Production system จริงไม่มี clean data — มี partial fail, retry, และ duplicate
- `attempt_number` field ช่วยให้วิเคราะห์ได้ว่า event ไหน success หลังจาก retry กี่ครั้ง
- เป็นข้อมูลที่ใช้ detect ปัญหา upstream service ได้จริง

### ทำไม simulate rush hour pattern?
- Random uniform distribution ไม่สมจริง — user behavior มี peak ชัดเจน (8-9am, 12-1pm, 6-8pm)
- Hour weights ที่ใช้สะท้อน traffic pattern จริงของ mobile app ในไทย
- ทำให้ SQL report มีความหมายมากขึ้น เช่น error rate ในช่วง peak vs off-peak

### ทำไมใช้ `execute_values` แทน `executemany`?
- `executemany` ส่ง INSERT ทีละ row → N round trips กับ DB
- `execute_values` รวม rows เป็น single SQL statement → เร็วกว่า ~10x สำหรับ bulk insert
- ใช้ `page_size=1000` เพื่อ balance ระหว่าง memory usage และ throughput

---

## 4. How to Run

### Prerequisites
- Docker Desktop
- Python 3.10+

### Setup

```bash
# 1. Clone และติดตั้ง dependencies
git clone <repo-url>
cd telecom-pipeline
pip install psycopg2-binary faker

# 2. Start PostgreSQL
docker-compose up -d

# 3. Generate และ load 50,000 events
python -m loader.batch_loader

# 4. Run SQL reports
psql -h localhost -U pipeline -d telecom -f sql/reports.sql
```

ทุกอย่างรันได้ใน 4 คำสั่ง — ไม่มี configuration พิเศษ

---

## 5. Performance Numbers

> วัดจาก local machine (Windows, Docker Desktop, PostgreSQL 15)

| Metric | ค่าที่วัดได้ |
|---|---|
| Dataset size | 50,000 events / 30 วัน |
| Bulk insert time | < 1 วินาที (execute_values, page_size=1000) |
| Daily Active Users | ~1,400 users/วัน (จาก pool 5,000 คน = 28% DAR) |
| Revenue per day | ~185,000 บาท/วัน |
| Avg transaction value | ~431 บาท/transaction |
| Error rate (hourly) | 2.94% – 7.79% (avg ~5% ตาม simulation logic) |
| SQL query time | < 100ms สำหรับทุก aggregation query |

**Error rate breakdown:**
- 5% failed ตั้งแต่ attempt แรก (simulate network/service error)
- 3% success หลัง retry 2–3 ครั้ง (simulate transient error)
- 92% success ใน attempt แรก

---

## 6. Scaling Approach

**ถ้า data volume เพิ่ม 10x (500k events/วัน):**
- เพิ่ม PostgreSQL index บน `(created_at, event_type)` composite → query เร็วขึ้นโดยไม่ต้องเปลี่ยน schema
- Partition table by month (`PARTITION BY RANGE`) → query เฉพาะ partition ที่เกี่ยวข้อง

**ถ้า real-time required (Phase 2+):**
- แทน batch generator ด้วย Kafka producer → consumer persist เข้า DB แบบ streaming
- ใช้ Kafka partition key = `user_id` เพื่อให้ events ของ user เดียวกันเข้า partition เดียว → ordering guarantee

**ถ้า query load สูง:**
- Materialized view สำหรับ hourly aggregation → refresh ทุก 5 นาทีแทนคำนวณ real-time
- Read replica สำหรับ dashboard query แยกจาก write path

---

## 7. Project Structure

```
telecom-pipeline/
├── docker-compose.yml       # PostgreSQL setup
├── generator/
│   └── event_generator.py   # Realistic event simulation (rush hour, retry logic)
├── loader/
│   └── batch_loader.py      # Bulk insert via execute_values
├── sql/
│   ├── schema.sql           # Table + index definitions
│   └── reports.sql          # DAU, revenue, error rate queries
└── README.md
```

---

## 8. Roadmap

| Phase | Status | Description |
|---|---|---|
| Phase 1 — Batch Pipeline | ✅ Done | Event generator + PostgreSQL + SQL reports |
| Phase 2 — Kafka Integration | 🔄 Next | Streaming ingestion, consumer group strategy |
| Phase 3 — Stream Processing | ⏳ Planned | Windowing, exactly-once, late data handling |
| Phase 4 — Visualization | ⏳ Planned | Grafana dashboard, anomaly detection, alerts |

---

*Stack: Python · PostgreSQL · Docker · (Next: Kafka · Faust · Grafana · Prometheus)*
