from fastapi import FastAPI

app = FastAPI(title="Dancesync API")

@app.get("/health")
async def health():
    return {"status": "ok"}