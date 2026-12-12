---

## 🏗️ System Architecture

```text
┌────────────────────┐       1. Request Presigned URL       ┌─────────────────────────┐
│                    │ ───────────────────────────────────► │                         │
│   React Frontend   │                                      │   FastAPI Backend       │
│  (Vite + Tailwind) │ ◄─────────────────────────────────── │   (Python + OpenCV +    │
│                    │       4. JSON Grades & Feedback      │    MediaPipe + SciPy)   │
└─────────┬──────────┘                                      └──────┬────────────┬─────┘
          │                                                        │            │
          │ 2. Direct MP4 Upload                                   │ 3. Fetch   │ 5. Persist
          ▼                                                        ▼            ▼
┌────────────────────┐                                      ┌─────────────────────────┐
│     Amazon S3      │ ◄────────────────────────────────────┤   Amazon RDS            │
│  (Video & Landmark │                                      │   (PostgreSQL Database) │
│   JSON Storage)    │                                      └─────────────────────────┘
└────────────────────┘

```