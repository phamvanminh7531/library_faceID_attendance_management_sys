<div align="center">

# 🏛️ Library FaceID Attendance Management System

**Event-Driven Library Attendance System with InsightFace, FAISS Vector Search, CDCN++ ONNX Anti-Spoofing & Django Channels**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-FaceID_Core-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Django](https://img.shields.io/badge/Django-5.2.5-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![ONNX](https://img.shields.io/badge/Anti--Spoofing-CDCN++_ONNX-005CED?style=for-the-badge&logo=onnx&logoColor=white)](https://onnxruntime.ai/)
[![Redis](https://img.shields.io/badge/Redis-Streams_%2B_Channels-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)

<p>
  <strong>🌐 Language / Ngôn ngữ:</strong>
  <a href="./README.md">Tiếng Việt</a> | <strong>English</strong>
</p>

</div>

---

## 📖 Overview

A modern, decoupled **library attendance tracking system** combining a **FastAPI AI microservice** (`InsightFace` + `FAISS` + `CDCN++` ONNX liveness detection) with a **Django 5.2.5 + Redis Streams + WebSocket Channels** management dashboard.

### Event-Driven Architecture

```mermaid
flowchart LR
    C[Camera / Client] -->|POST /recognize/<br/>Image upload| F[FastAPI FaceID Core<br/>face_identification_core]
    F --> L[Liveness / PAD Check<br/>cdcn_pp.onnx ≥ 0.6]
    L -->|Live| I[InsightFace buffalo_l<br/>Embedding Extraction]
    I --> V[FAISS Vector Index<br/>face.index + face_ids.pkl]
    V -->|Match student_code| R[(Redis Stream<br/>attendance_events)]
    R --> W[Django stream_worker<br/>& AttendanceRecord DB]
    W -->|Channels WebSocket| U[Dashboard /ws/attendance/]
```

---

## ✨ Key Technical Features

- **Anti-Spoofing / Presentation Attack Detection (`PAD_core.py`):** Runs **`cdcn_pp.onnx`** via ONNX Runtime (`256×256`, mean depth map score):
  - Registration (`/face-register/`): requires `liveness_score ≥ 0.4` (`HTTP 403` on spoof attempt).
  - Recognition (`/recognize/`): requires `liveness_score ≥ 0.6` (returns `is_live: 0` if likely spoofed).
- **Fast Vector Similarity Search:** Extracts facial embeddings with **`InsightFace (buffalo_l)`** and searches a persistent **FAISS (`faiss-cpu`)** index (`face_index/face.index` & `face_index/face_ids.pkl`).
- **Decoupled Redis Streams:** Publishes `{student_code, timestamp, confidence, liveness_score, is_live}` to `attendance_events`; Django's `stream_worker` command consumes events to record check-ins/check-outs.
- **Rich Attendance Domain Models (`attendance/models.py`):**
  - `Semester` — Academic semester windows.
  - `AttendanceRule` — Valid daily attendance hours (e.g. `07:00 → 17:00`).
  - `AttendanceRecord` — Check-in/check-out records with bounded `duration_minutes`.
  - `SuspiciousAttendance` — Flags anomalies (e.g. missing check-outs).
  - `AttendanceSummary` — Cumulative hours per student per semester.

---

## 🔌 API & Routes

### FastAPI AI Service (`face_identification_core/api.py`)
| Method | Endpoint | Description |
| :-: | --- | --- |
| `GET` | `/` | Health check endpoint |
| `POST` | `/face-register/` | Form `name` + image upload → liveness check (`≥ 0.4`), embedding extraction & FAISS update |
| `POST` | `/recognize/` | Image upload → liveness check (`≥ 0.6`), FAISS lookup & publish to Redis Stream `attendance_events` |

### Django Management Portal (`attendance_management_sys/`)
| Protocol | Path | Description |
| :-: | --- | --- |
| `HTTP` | `/` | Student list page |
| `HTTP` | `/attendance/` | Live attendance monitor |
| `HTTP` | `/admin/` | Django Admin panel |
| `WebSocket` | `/ws/attendance/` | Live WebSocket feed (`AttendanceConsumer`) |

---

## 📁 Project Structure

```text
library_faceID_attendance_management_sys/
├── face_identification_core/
│   ├── api.py                   # FastAPI service (/face-register/, /recognize/)
│   ├── PAD_core.py              # LivenessDetector using cdcn_pp.onnx
│   ├── utils.py                 # FAISS index & InsightFace embedding helpers
│   ├── cdcn_pp.onnx             # CDCN++ anti-spoofing ONNX weights
│   ├── face_index/              # face.index & face_ids.pkl
│   ├── command.txt
│   └── requirements.txt
├── attendance_management_sys/
│   ├── attendance/              # Models, consumers, routing, views, stream_worker command
│   ├── users/                   # User/student models
│   ├── templates/attendance/    # HTML dashboard templates
│   ├── requirements.txt
│   └── manage.py
└── mobile_application/          # Placeholder for future mobile app
```

---

## 🚀 Local Setup

### 1. Prerequisites
- **Redis Server** running on `localhost:6379`.
- Python 3.10+.

### 2. Run the AI Recognition Service (`face_identification_core`)

```bash
cd face_identification_core
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
uvicorn api:app --host 0.0.0.0 --port 8000
```

### 3. Run the Django Portal & Stream Worker (`attendance_management_sys`)

```bash
cd attendance_management_sys
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
python manage.py migrate

# Terminal 1: Web & WebSocket server
python manage.py runserver 0.0.0.0:8080

# Terminal 2: Redis Stream worker
python manage.py stream_worker
```

---

## 🔭 Status & Roadmap
- `mobile_application/` is currently a placeholder directory with no source code yet.
- Consider replacing `default=Semester.objects.first()` in `AttendanceRule` with a safe default/nullable field before running fresh migrations.
- Adding a `docker-compose.yml` for Redis + FastAPI + Django + stream worker will streamline deployment.

---

<div align="center">
  Made with ❤️ by <strong>Pham Van Minh</strong>
</div>
