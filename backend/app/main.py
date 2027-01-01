import tempfile
from app.schemas import AnalysisResult, AnalysisSummary
from app.db import save_analysis, get_analysis
from fastapi import FastAPI, UploadFile, Form, HTTPException

from app.cv.pipeline import analyze_videos

app = FastAPI(title="Dancesync API")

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

        with open(ref_path, "wb") as rf:
            rf.write(ref.file.read())
        with open(prac_path, "wb") as pf:
            pf.write(practice.file.read())

        try:
            res = analyze_videos(
                ref_path,
                prac_path, "models/pose_landmarker_full.task", ref_end, prac_end, mirror_ref,
                ref_start, prac_start)
            analysis_id = save_analysis(res, ref_end, ref_start, prac_start)
            return {**res, "id": analysis_id}
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error))

@app.get("/analyses/{analysis_id}", response_model=AnalysisSummary)
def read_analysis(analysis_id: int):
    analysis = get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis