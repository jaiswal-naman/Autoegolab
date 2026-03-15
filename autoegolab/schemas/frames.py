from pydantic import BaseModel

class QualityMetrics(BaseModel):
    blur_score: float
    brightness: float
    overexposed_ratio: float
    passes: bool

class RawFrame(BaseModel):
    frame_id: int
    timestamp_sec: float
    image_path: str
    source_video: str

class CleanFrame(BaseModel):
    frame_id: int
    timestamp_sec: float
    image_path: str
    quality: QualityMetrics
