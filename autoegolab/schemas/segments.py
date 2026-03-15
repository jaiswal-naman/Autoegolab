from pydantic import BaseModel
from typing import List
from schemas.perception import PerceptionFrame
from schemas.actions import HandSide

class SkillSegment(BaseModel):
    segment_id: int
    start_frame: int
    end_frame: int
    duration_frames: int
    frames: List[PerceptionFrame]
    objects_contacted: List[str]
    dominant_hand: HandSide
    mean_motion_score: float
