# Dancesync 🎵

**Automated Dance Performance Analysis & Coaching via Computer Vision**

Problem: I suck at dancing, but what am I doing wrong? I watch my own recordings of my dances, but visually, I can't tell what separates me from the choreo I want to imitate.

Dancesync is a full-stack web application that evaluates dance execution by comparing a user's practice video against a professional reference performance. Using skeletal pose estimation, biomechanical vector normalization, and temporal sequence alignment, Dancesync calculates an overall accuracy percentage, assigns a letter grade (**S, A, B, C, D**), and pinpoints timestamped joint-level adjustments.

---

## ✨ Key Features

- **Reference vs. Practice Comparison:** Upload a professional reference dance clip alongside a personal practice video for side-by-side skeletal review.
- **Scale- & Position-Invariant Pose Analysis:** Extracts 33 3D skeletal landmarks per frame and normalizes joint coordinates relative to the dancer's mid-hip origin and torso length—eliminating camera distance and body-proportion bias.
- **Temporal Alignment (DTW):** Uses Dynamic Time Warping to align movements even when the user dances slightly ahead of or behind the reference tempo.
- **Actionable Grading & Breakdown:**
  - **Letter Grade System:** `S` (95%+), `A` (85–94%), `B` (75–84%), `C` (65–74%), `D` (<65%)
  - **Limb-Group Sub-Scores:** Separate accuracy metrics for upper body (arms/shoulders), lower body (legs/hips), and core alignment.
  - **Timestamped Coaching Cues:** Flags high-deviation frames with specific joint angle corrections (e.g., *"0:14 — Raise right elbow ~20° higher"*).
- **Cloud-Native Media Pipeline:** Direct browser-to-S3 video uploads via presigned URLs and relational analytics storage in PostgreSQL.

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

---

## 🗺️ Roadmap

- **Step 1: Upload** 
  - TBD
- **Step 2: Pose Extraction** 
  - TBD
- **Step 3: Normalization** 
  - TBD
- **Step 4: Alignment** 
  - TBD
- **Step 5: Scoring** 
  - TBD
- **Step 6: Database** 
  - TBD
- **Step 7: AWS Deploy** 
  - TBD