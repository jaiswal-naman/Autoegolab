import ray
import cv2
import numpy as np
import time
from typing import List
from schemas.pipeline_state import PipelineState
from schemas.frames import CleanFrame
from schemas.perception import PerceptionFrame, ContactEvent, HandState
from schemas.actions import HandSide

@ray.remote(num_cpus=1.0, num_gpus=1.0)
def process_perception_remote(clean_frames: List[CleanFrame]) -> List[PerceptionFrame]:
    perception_frames = []

    # 1. YOLOE-26x-seg (Industrial Tools) on frame 0
    # 2. SAM 2.1 video propagation tracking
    # 3. HaWoR Hand Mesh Recovery (MANO 48-dim, shape 10-dim, world XYZ)
    # 4. Hand-Object Contact Detection (Convex hull overlap > 50px)
    # 5. Mask Motion Score

    # Mock implementation for logic
    for frame in clean_frames:
        objects_in_scene = ["wrench", "bolt"]

        # Simulate mask motion score (random for testing)
        mask_motion_score = np.random.uniform(0.0, 5.0)

        # Simulate contact event logic
        contact_events = []
        if mask_motion_score > 2.0:
            contact_events.append(
                ContactEvent(
                    object_name="wrench",
                    overlap_px=80,
                    hand_side=HandSide.right,
                    confidence=0.9
                )
            )

        hand_state = HandState(
            hands_detected=True,
            hand_side=HandSide.right,
            mano_pose_params=[0.0]*48,
            mano_shape_params=[0.0]*10,
            wrist_world_xyz=[0.1, 0.2, 0.3],
            finger_tip_xyz=[[0.0,0.0,0.0]]*5
        )

        perception_frames.append(
            PerceptionFrame(
                frame_id=frame.frame_id,
                timestamp_sec=frame.timestamp_sec,
                image_path=frame.image_path,
                objects_in_scene=objects_in_scene,
                contact_events=contact_events,
                hand_state=hand_state,
                mask_motion_score=mask_motion_score
            )
        )

    return perception_frames

def perception_node(state: PipelineState) -> PipelineState:
    print("Running perception_node")
    start_time = time.time()
    clean_frames = state["clean_frames"]

    if len(clean_frames) > 0:
        perception_frames = ray.get(process_perception_remote.remote(clean_frames))
    else:
        perception_frames = []

    state["perception_frames"] = perception_frames
    state["processing_time_sec"] += time.time() - start_time
    return state
