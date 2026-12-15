[![Backend CI](https://github.com/frfringle/Dancesync/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/frfringle/Dancesync/actions/workflows/backend-ci.yml)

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

### 🚧 Planned Features

- **YouTube Importer:** Paste a YouTube link to import a reference video (via `yt-dlp`) instead of uploading a file. *Local/personal use only; it is not part of the public deployed app because of YouTube's Terms of Service.*
- **Custom Start Points:** Choose where the choreography starts in the reference video and where it starts in your practice video (with an optional end point), so only the matching sections are compared.
- **Audio Auto-Sync:** Lines up the two videos automatically by cross-correlating their music (onset-strength envelopes), with a confidence score and manual ±nudge controls when the audio doesn't match.
- **Single-Dancer Tracking:** For group choreography, pick which dancer to follow; the tracker locks onto that person across frames (tracking-by-detection), so the skeleton never jumps between dancers.
- **Project Overlay:** Projects the reference pose onto your own body in the practice video as a "ghost" skeleton, showing where you should be compared with where you are, with joints colored by error.

---

## 🗺️ Roadmap

- **Step 0: Setup** 
  - Run backend locally: create venv, install reqs, run uvicorn, run pytest
  - Copy .env.example to .env and set a password
  - setup local docker compose via `docker compose up -d`
  - connect via `docker compose exec db psql ...`
- **Step 1: Upload** 
  - TBD
  - Start/end point selection for the reference and practice videos
  - YouTube importer (local only)
  - Audio auto-sync of the start points
- **Step 2: Pose Extraction** 
  - TBD
  - Single-dancer tracking for multi-person references
- **Step 3: Normalization** 
  - TBD
- **Step 4: Alignment** 
  - TBD
- **Step 5: Scoring** 
  - TBD
  - Project overlay (reference ghost skeleton projected onto the practice video)
- **Step 6: Database** 
  - TBD
- **Step 7: AWS Deploy** 
  - TBD
