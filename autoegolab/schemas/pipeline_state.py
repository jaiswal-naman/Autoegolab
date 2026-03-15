from typing import TypedDict, List, Dict, Any
from typing_extensions import Annotated
import operator

from schemas.frames import RawFrame, CleanFrame
from schemas.perception import PerceptionFrame
from schemas.segments import SkillSegment
from schemas.actions import ActionRecord
from schemas.task_graph import TaskGraph

class PipelineState(TypedDict):
    video_path: str
    raw_frames: List[RawFrame]
    clean_frames: List[CleanFrame]
    perception_frames: List[PerceptionFrame]
    segments: List[SkillSegment]
    action_sequence: List[ActionRecord]
    task_graph: TaskGraph
    final_record: Dict[str, Any]
    errors: Annotated[List[str], operator.add]
    quality_score: float
    segment_count: int
    processing_time_sec: float
