[![Backend CI](https://github.com/frfringle/Dancesync/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/frfringle/Dancesync/actions/workflows/backend-ci.yml)

# Dancesync 🎵

**Automated Dance Performance Analysis & Coaching via Computer Vision**

Problem: I suck at dancing, but what am I doing wrong? I watch my own recordings of my dances, but visually, I can't tell what separates me from the choreo I want to imitate.

Dancesync is a full-stack web application that evaluates dance execution by comparing a user's practice video against a professional reference performance. Using skeletal pose estimation, biomechanical vector normalization, and temporal sequence alignment, Dancesync calculates an overall accuracy percentage, assigns a letter grade (**S, A, B, C, D**), and pinpoints timestamped joint-level adjustments.

<p align="center">
  <img src="docs/demo.gif" width="320" alt="A practice video with the tracked skeleton drawn on top. The arm that needs fixing lights up orange, with a caption that says what to change.">
</p>

<p align="center"><em>The joint to fix lights up, with what to change.</em></p>

## 🔍 How it works

You give it two videos: a reference to use as a guide, and your own practice.

1. **Extract the joints.** MediaPipe finds 33 body points, like shoulders, elbows and knees, in every frame of both videos.
2. **Normalize them.** Everybody is built differently and stands at a different distance from the camera. So each point is measured relative to the body: centered on the hips, in torso lengths instead of pixels.
3. **Measure the angles.** Each key joint is the middle point of an angle made with its two neighbors. The elbow's angle, for example, comes from the shoulder, elbow and wrist. That describes the pose itself, not where you are on the screen.
4. **Line up the timing.** If you hit the right pose half a second late, comparing frame 100 to frame 100 would mark it wrong. Dynamic Time Warping gives every pair of frames a cost, which is how different their angles are, then finds the cheapest way to match up the two dances.
5. **Score it.** The closer each joint angle is to the reference, the more points it earns, down to zero at 60° off. Arms and legs are also scored on which way each limb points. Arms, legs and core each get a percent, and their average becomes the overall score and letter grade.
6. **Pick the notes.** For each second, the app finds the joint that is furthest off. It skips anything under 30°, then shows up to five of the biggest mistakes.

## ✨ Features

- **Compare two videos:** score a practice video against a reference video, from the web page, the command line or the API.
- **Works at different distances and body sizes:** landmarks are centered on the hips and scaled by torso length before they are compared.
- **Handles timing differences:** Dynamic Time Warping (DTW), written in NumPy, matches up the two dances even when one is ahead or behind.
- **Grade and breakdown:** an overall score, a letter grade, and separate scores for arms, legs and core.

  | Grade | S | A | B | C | D |
  |---|---|---|---|---|---|
  | Score | 95+ | 85–94 | 75–84 | 65–74 | under 65 |

- **Timestamped notes:** up to five of the biggest mistakes, such as `0:04 Bend your left knee less (43° off)`. On the web page, selecting one jumps both videos to that moment.
- **Skeleton video:** draws your skeleton on your video. When there's a note, it lights up the joint to fix and says what to change, such as `Bend your left elbow less`.
- **Side-by-side video:** the reference next to your skeleton video, with your video's sound.
- **Trimming:** choose where the dance starts and stops in each video, so walking into place doesn't count.
- **Mirroring:** flips the reference left to right, for when you learned the dance as a mirror image.
- **Saved analyses:** every analysis run through the web page or API is stored in PostgreSQL with its scores and notes.
- **Private video storage:** uploaded videos can be kept in a private Amazon S3 bucket. This is optional.

## 🛠️ Tech stack

- **Computer vision:** MediaPipe Pose Landmarker, OpenCV, NumPy
- **Frontend:** React, Vite, Tailwind CSS
- **Backend:** Python 3.12, FastAPI, Pydantic
- **Database:** PostgreSQL 17 in Docker, plain SQL with psycopg
- **Storage:** Amazon S3 with boto3
- **Testing:** pytest, GitHub Actions

## 🚀 Setup

You need **Python 3.12**, **Node.js 22.12+**, **Docker** and **ffmpeg** (used to add sound to the side-by-side video).

**1. Get the code and create your settings file.** Run everything in steps 1–3 from the main folder.

```bash
git clone https://github.com/frfringle/Dancesync.git
cd Dancesync
cp .env.example .env
```

To use your own database password, change it in both `POSTGRES_PASSWORD` and `DATABASE_URL` before the next step.

**2. Start the database and create the tables.** Run the last three commands only once.

```bash
docker compose up -d --wait
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U dancesync -d dancesync < db/schema.sql
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U dancesync -d dancesync < db/migrations/001_scores_and_notes.sql
docker compose exec -T db psql -U dancesync -d dancesync -c "INSERT INTO users (email, display_name) VALUES ('demo@example.com', 'Demo');"
```

The last command adds a demo user. There are no accounts yet, so every analysis is saved under user 1.

**3. Download the pose model.**

```bash
bash backend/scripts/download_model.sh
```

**4. Install the Python packages.**

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**5. Install the web page's packages.** Run this from the main folder.

```bash
cd frontend
npm install
```

**6. Optional: keep uploaded videos in Amazon S3.** Without this, videos are deleted once they've been analyzed.

Create a private S3 bucket and sign in with the AWS CLI (`aws login --profile your-aws-profile`). Then add both settings to `.env` and restart the API:

```bash
S3_BUCKET=your-bucket-name
AWS_PROFILE=your-aws-profile
```

## 💃 Usage

### Web page

This needs two terminals, with the database running. In the first, start the API from `backend/`:

```bash
.venv/bin/uvicorn app.main:app --reload --env-file ../.env
```

In the second, start the page from `frontend/`:

```bash
npm run dev
```

Then open http://localhost:5173, choose two videos and select **Analyze**. Selecting a note jumps both videos to that moment.

### Command line

Run this from `backend/`. It doesn't need the database.

```bash
mkdir -p data
.venv/bin/python -m scripts.analyze path/to/reference.mp4 path/to/practice.mp4 \
  --overlay data/overlay.mp4 --side-by-side data/side.mp4
```

| Option | What it does |
|---|---|
| `--ref-start`, `--prac-start` | Start each video at this many seconds |
| `--ref-end`, `--prac-end` | Stop each video at this many seconds |
| `--mirror` | Flip the reference left to right |
| `--overlay` | Where to save the skeleton video |
| `--side-by-side` | Where to save the side-by-side video (needs `--overlay`) |

Uploads through the page or the API can be up to 5 minutes and 500 MB each. Set both videos to start at the same point in the dance. For the best tracking, film one dancer in good light, with the whole body in frame and the camera at hip height.

### API

With the API running, open http://127.0.0.1:8000/docs to try it in the browser.

| Endpoint | What it does |
|---|---|
| `GET /health` | Check that the server is running |
| `POST /analyses` | Upload two videos, get back scores, notes and an `id` |
| `GET /analyses/{analysis_id}` | Read a saved analysis |

## ✅ Tests

From `backend/`:

```bash
.venv/bin/python -m pytest
```

The tests don't need the database or the pose model.

## ⚠️ Known limitations

- **The score range is narrow.** In one test, a professional dancing the same choreography scored 82, while standing frozen in one pose scored 68–70.
- **Timing isn't scored yet.** DTW lines the dances up first, so dancing early or late barely changes the score.
- **Camera position matters.** Angles are measured in 2D, so a low or tilted camera changes them.
- **Dark or blurry video loses limbs.** Dark clothes on a dark background are the hardest to track.
- **One dancer per video.** There is no way to choose who to follow.

## 🚧 Planned

- **Better scoring:** score timing and movement, and rely less on joints the tracker can't see clearly.
- **Skeleton and side-by-side videos on the web page:** for now they're command line only.
- **History page:** see your past analyses.
- **AWS deployment:** with videos going from the browser straight to Amazon S3. See the [planned architecture](docs/architecture.md).
- **Background processing:** return right away and analyze the videos afterwards.
- **Audio auto-sync:** line the two videos up by their music.
- **Single-dancer tracking:** pick one dancer to follow in a group video.
- **Ghost overlay:** draw the reference pose on top of your own body.
- **YouTube importer:** local and personal use only, because of YouTube's Terms of Service.
