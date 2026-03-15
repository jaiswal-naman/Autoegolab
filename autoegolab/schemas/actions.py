from enum import Enum
from typing import List, Optional
from pydantic import BaseModel

class HandSide(str, Enum):
    left = "left"
    right = "right"
    bimanual = "bimanual"
    unknown = "unknown"

class ActionRecord(BaseModel):
    segment_id: int
    skill_name: str
    verb: str
    noun: str
    hand_used: HandSide
    contact_object: str
    duration_frames: int
    confidence: float
    sub_steps: List[str]
    mano_trajectory: Optional[List[List[float]]] = None
