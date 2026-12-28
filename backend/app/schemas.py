from datetime import datetime

from pydantic import BaseModel

class Scores(BaseModel):
    overall: float
    arms: float
    legs: float
    core: float
    grade: str

class Note(BaseModel):
    second: int
    joint: str
    error: float
    message: str

class AnalysisResult(BaseModel):
    scores: Scores
    feedback: list[Note]
    id: int

class AnalysisSummary(BaseModel):
    id: int
    status: str
    overall_score: float | None
    grade: str | None
    created_at: datetime