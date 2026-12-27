<div align="center">

# 🏛️ Library FaceID Attendance Management System

**Hệ thống Điểm danh Thư viện bằng FaceID (InsightFace + FAISS), Chống giả mạo khuôn mặt (CDCN++ ONNX) & Streaming Real-time (Redis Streams + Django Channels)**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-FaceID_Core-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Django](https://img.shields.io/badge/Django-5.2.5-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![ONNX](https://img.shields.io/badge/Anti--Spoofing-CDCN++_ONNX-005CED?style=for-the-badge&logo=onnx&logoColor=white)](https://onnxruntime.ai/)
[![Redis](https://img.shields.io/badge/Redis-Streams_%2B_Channels-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)

<p>
  <strong>🌐 Ngôn ngữ / Language:</strong>
  <strong>Tiếng Việt</strong> | <a href="./README.en.md">English</a>
</p>

</div>

---

## 📖 Giới thiệu

Hệ thống quản lý điểm danh thời gian tại **thư viện** sử dụng kiến trúc hiện đại tách biệt giữa dịch vụ AI nhận diện khuôn mặt (**FastAPI + InsightFace + FAISS + chống giả mạo PAD CDCN++**) và cổng quản lý nghiệp vụ thời gian thực (**Django 5.2.5 + Redis Streams + WebSocket Channels**).

### Kiến trúc luồng xử lý

```mermaid
flowchart LR
    C[Camera / Client] -->|POST /recognize/<br/>Upload ảnh| F[FastAPI FaceID Core<br/>face_identification_core]
    F --> L[Liveness / PAD Check<br/>cdcn_pp.onnx ≥ 0.6]
    L -->|Live| I[InsightFace buffalo_l<br/>Embedding Extraction]
    I --> V[FAISS Vector Index<br/>face.index + face_ids.pkl]
    V -->|Match student_code| R[(Redis Stream<br/>attendance_events)]
    R --> W[Django stream_worker<br/>& AttendanceRecord DB]
    W -->|Channels WebSocket| U[Dashboard /ws/attendance/]
```

---

## ✨ Điểm nổi bật kỹ thuật

- **Chống giả mạo khuôn mặt (Presentation Attack Detection — `PAD_core.py`):** Chạy mô hình **`cdcn_pp.onnx`** bằng ONNX Runtime trên CPU (`256×256`, tính giá trị trung bình depth map):
  - Đăng ký khuôn mặt (`/face-register/`): yêu cầu `liveness_score ≥ 0.4` (từ chối HTTP `403` nếu nghi ngờ giả mạo).
  - Nhận diện điểm danh (`/recognize/`): yêu cầu `liveness_score ≥ 0.6` (trả `is_live: 0` nếu nghi ngờ ảnh/màn hình giả).
- **Nhận diện nhanh bằng Vector Search:** Dùng **`InsightFace (buffalo_l)`** trích xuất embedding và tìm kiếm tương đồng bằng **FAISS (`faiss-cpu`)** lưu tại `face_index/face.index` & `face_index/face_ids.pkl`.
- **Event-driven với Redis Streams:** Khi nhận diện thành công, FastAPI đẩy sự kiện `{student_code, timestamp, confidence, liveness_score, is_live}` vào stream `attendance_events`; worker phía Django (`manage.py stream_worker`) tiêu thụ và cập nhật check-in/check-out.
- **Quản lý nghiệp vụ điểm danh (`attendance/models.py`):**
  - `Semester` — Quản lý học kỳ.
  - `AttendanceRule` — Quy định khung giờ hợp lệ (vd: `07:00 → 17:00`), tự động cắt khoảng thời gian check-in/check-out nằm trong khung giờ.
  - `AttendanceRecord` — Lưu check-in/check-out và tính `duration_minutes`.
  - `SuspiciousAttendance` — Ghi nhận bất thường (check-in không check-out).
  - `AttendanceSummary` — Tổng kết số giờ tích lũy theo học kỳ.

---

## 🔌 API & Routes

### FastAPI AI Service (`face_identification_core/api.py`)
| Phương thức | Endpoint | Mô tả |
| :-: | --- | --- |
| `GET` | `/` | Health check dịch vụ nhận diện & chống giả mạo |
| `POST` | `/face-register/` | Form `name` + file ảnh → kiểm tra Liveness (`≥ 0.4`), trích xuất embedding & cập nhật FAISS index |
| `POST` | `/recognize/` | File ảnh → kiểm tra Liveness (`≥ 0.6`), tìm danh tính qua FAISS & đẩy sự kiện vào Redis Stream `attendance_events` |

### Django Management Portal (`attendance_management_sys/`)
| Giao thức | Đường dẫn | Mô tả |
| :-: | --- | --- |
| `HTTP` | `/` | Danh sách sinh viên |
| `HTTP` | `/attendance/` | Bảng theo dõi điểm danh thời gian thực |
| `HTTP` | `/admin/` | Trang quản trị Django Admin |
| `WebSocket` | `/ws/attendance/` | Đẩy sự kiện điểm danh trực tiếp lên trình duyệt (`AttendanceConsumer`) |

---

## 📁 Cấu trúc thư mục

```text
library_faceID_attendance_management_sys/
├── face_identification_core/
│   ├── api.py                   # FastAPI service (/face-register/, /recognize/)
│   ├── PAD_core.py              # LivenessDetector sử dụng cdcn_pp.onnx
│   ├── utils.py                 # FAISS index & InsightFace embedding helpers
│   ├── cdcn_pp.onnx             # Trọng số mô hình chống giả mạo CDCN++
│   ├── face_index/              # face.index & face_ids.pkl
│   ├── command.txt
│   └── requirements.txt
├── attendance_management_sys/
│   ├── attendance/              # Models, consumers, routing, views, management command stream_worker
│   ├── users/                   # Quản lý người dùng/sinh viên
│   ├── templates/attendance/    # Giao diện HTML
│   ├── requirements.txt
│   └── manage.py
└── mobile_application/          # Placeholder cho ứng dụng di động (đang phát triển)
```

---

## 🚀 Hướng dẫn cài đặt & chạy Local

### 1. Yêu cầu
- **Redis Server** đang chạy tại `localhost:6379`.
- Python 3.10+.

### 2. Chạy dịch vụ nhận diện AI (`face_identification_core`)

```bash
cd face_identification_core
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
uvicorn api:app --host 0.0.0.0 --port 8000
```

### 3. Chạy Web quản lý & Stream Worker (`attendance_management_sys`)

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

## 🔭 Trạng thái & Hướng phát triển
- Thư mục `mobile_application/` hiện chưa có mã nguồn (chỉ mới là placeholder).
- Sửa `default=Semester.objects.first()` trong `AttendanceRule` sang callable/nullable để tránh lỗi query lúc khởi tạo migration mới.
- Có thể thêm Docker Compose để đóng gói đồng bộ Redis + FastAPI + Django + stream worker.

---

<div align="center">
  Made with ❤️ by <strong>Phạm Văn Minh</strong>
</div>
