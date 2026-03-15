from pydantic import BaseModel
from typing import Optional, List
from schemas.actions import HandSide

class ContactEvent(BaseModel):
    object_name: str
    overlap_px: int
    hand_side: HandSide
    confidence: float

class HandState(BaseModel):
    hands_detected: bool
    hand_side: HandSide
    mano_pose_params: Optional[List[float]] = None
    mano_shape_params: Optional[List[float]] = None
    wrist_world_xyz: Optional[List[float]] = None
    finger_tip_xyz: Optional[List[List[float]]] = None

class PerceptionFrame(BaseModel):
    frame_id: int
    timestamp_sec: float
    image_path: str
    objects_in_scene: List[str]
    contact_events: List[ContactEvent]
    hand_state: HandState
    mask_motion_score: float
