from pydantic import BaseModel

class Scores(BaseModel):
    overall: float
    arms: float
    legs: float
    core: float
    grade: str

class Note(BaseModel):
    second: int
    joint: float
    error: float
    message: str

class AnalysisResult(BaseModel):
    scores: Scores
    feedback: list[Note] = []