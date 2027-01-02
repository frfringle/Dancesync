import logging
import tempfile
from app.schemas import AnalysisResult, AnalysisSummary
from app.db import save_analysis, get_analysis
from app.storage import S3_ERRORS, delete_video, store_video
from app.uploads import save_upload
from fastapi import FastAPI, UploadFile, Form, HTTPException

from app.cv.pipeline import analyze_videos

app = FastAPI(title="Dancesync API")
logger = logging.getLogger("uvicorn.error")

def save_with_videos(result, videos, *times):
    """Store both videos, then save the analysis. If anything fails, take the stored videos back out."""
    keys = []
    try:
        for path, content_type in videos:
            keys.append(store_video(path, content_type))
        return save_analysis(result, *times, *keys)
    except Exception:
        for key in keys:
            try:
                delete_video(key)
            except S3_ERRORS:
                logger.exception("could not delete %s", key)
        raise

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/analyses", response_model=AnalysisResult)
def create_analysis(
    ref: UploadFile,
    practice: UploadFile,
    ref_end: float | None = Form(None, gt=0),
    prac_end: float | None = Form(None, gt=0),
    mirror_ref: bool = Form(False),
    ref_start: float | None = Form(None, ge=0),
    prac_start: float | None = Form(None, ge=0),
):
    with tempfile.TemporaryDirectory() as tmp:
        ref_path = f"{tmp}/ref"
        prac_path = f"{tmp}/prac"

        save_upload(ref, ref_path)
        save_upload(practice, prac_path)

        try:
            res = analyze_videos(
                ref_path,
                prac_path, "models/pose_landmarker_full.task", ref_end, prac_end, mirror_ref,
                ref_start, prac_start)
            videos = [(ref_path, ref.content_type), (prac_path, practice.content_type)]
            analysis_id = save_with_videos(res, videos, ref_end, ref_start, prac_start)
            return {**res, "id": analysis_id}
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error))
        except S3_ERRORS:
            logger.exception("S3 upload failed")
            raise HTTPException(status_code=502, detail="could not store the videos")

@app.get("/analyses/{analysis_id}", response_model=AnalysisSummary)
def read_analysis(analysis_id: int):
    analysis = get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis