from enum import Enum
from typing import List, Dict
from pydantic import BaseModel

class TaskCategory(str, Enum):
    assembly = "assembly"
    inspection = "inspection"
    maintenance = "maintenance"
    installation = "installation"
    disassembly = "disassembly"
    calibration = "calibration"
    other = "other"

class TaskGraph(BaseModel):
    task: str
    category: TaskCategory
    display_name: str
    steps: List[str]
    objects: List[str]
    skill_dependencies: Dict[str, List[str]]
    preconditions: List[str]
    postconditions: List[str]
    estimated_duration_sec: int
    complexity_score: float
    vla_instruction: str
