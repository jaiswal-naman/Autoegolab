import ray
import os
import json
import random
import time
from typing import List
from schemas.pipeline_state import PipelineState
from schemas.segments import SkillSegment
from schemas.actions import ActionRecord, HandSide

@ray.remote(num_cpus=0.5, num_gpus=0.25)
def process_action_remote(segment: SkillSegment) -> ActionRecord:
    # 1. Sample 5 evenly spaced frames from segment
    # 2. Build structured context string
    # 3. Call EgoVLM-3B (or mock it here)
    # 4. If confidence < 0.4, escalate to Gemini 3.1 Pro (mock fallback)

    # Context construction
    objects_in_scene = list(segment.objects_contacted)
    context = f"Objects: {objects_in_scene}, Hand: {segment.dominant_hand.value}, Duration: {segment.duration_frames}"

    use_local = os.environ.get("USE_LOCAL_MODEL", "true").lower() == "true"

    verb = "tighten"
    noun = "bolt"
    skill_name = "tighten_bolt"
    confidence = random.uniform(0.3, 0.9)

    if confidence < 0.4:
        # Gemini 3.1 Pro Fallback
        confidence = random.uniform(0.8, 0.99)
        verb = "fasten"
        noun = "nut"
        skill_name = "fasten_nut"

    return ActionRecord(
        segment_id=segment.segment_id,
        skill_name=skill_name,
        verb=verb,
        noun=noun,
        hand_used=segment.dominant_hand,
        contact_object=noun if len(objects_in_scene) == 0 else objects_in_scene[0],
        duration_frames=segment.duration_frames,
        confidence=confidence,
        sub_steps=["approach nut", "grasp nut", "turn clockwise"],
        mano_trajectory=[[0.1, 0.2, 0.3]] * segment.duration_frames
    )

def action_node(state: PipelineState) -> PipelineState:
    print("Running action_node")
    start_time = time.time()

    action_sequence = ray.get(
        [process_action_remote.remote(seg) for seg in state["segments"]]
    )

    state["action_sequence"] = action_sequence
    state["processing_time_sec"] += time.time() - start_time
    return state
