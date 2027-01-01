## 🏗️ System Architecture (planned)

This is the target design. Today the React frontend, the FastAPI backend and a local PostgreSQL database exist, and videos are uploaded straight to the backend. Amazon S3 and Amazon RDS are not set up yet.

```mermaid
flowchart LR
    React["<b>React Frontend</b><br/>(Vite + Tailwind)"]
    FastAPI["<b>FastAPI Backend</b><br/>(OpenCV · MediaPipe · NumPy)"]
    S3[("<b>Amazon S3</b><br/>Videos & Landmark JSON")]
    RDS[("<b>Amazon RDS</b><br/>PostgreSQL")]

    React -- "1. Request presigned URL" --> FastAPI
    React -- "2. Direct MP4 upload" --> S3
    FastAPI <-- "3. Fetch MP4 & save landmarks" --> S3
    FastAPI -- "4. Return grades & cues" --> React
    FastAPI -- "5. Persist session metrics" --> RDS
```