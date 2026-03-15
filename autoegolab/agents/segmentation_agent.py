import ray
import time
from typing import List
from schemas.pipeline_state import PipelineState
from schemas.perception import PerceptionFrame
from schemas.segments import SkillSegment
from schemas.actions import HandSide

@ray.remote(num_cpus=0.5, num_gpus=0.25)
def process_segmentation_remote(perception_frames: List[PerceptionFrame]) -> List[SkillSegment]:
    segments = []

    # Dual-signal trigger logic
    # Start new segment when `active` becomes True
    # Allow up to 8 inactive frames before closing segment

    active_segment_frames = []
    inactive_count = 0
    segment_id_counter = 1

    def finalize_segment(frames, segment_id):
        # Must be > 10 frames
        if len(frames) < 10:
            return None

        objects_contacted = set()
        dominant_hand = HandSide.unknown
        motion_sum = 0

        for f in frames:
            for ce in f.contact_events:
                objects_contacted.add(ce.object_name)
                dominant_hand = ce.hand_side # simplistic majority could be done here
            motion_sum += f.mask_motion_score

        return SkillSegment(
            segment_id=segment_id,
            start_frame=frames[0].frame_id,
            end_frame=frames[-1].frame_id,
            duration_frames=len(frames),
            frames=frames,
            objects_contacted=list(objects_contacted),
            dominant_hand=dominant_hand,
            mean_motion_score=motion_sum / len(frames)
        )

    for frame in perception_frames:
        has_contact = len(frame.contact_events) > 0
        mask_motion = frame.mask_motion_score > 2.0

        active = has_contact or mask_motion

        if active:
            active_segment_frames.append(frame)
            inactive_count = 0
        else:
            if len(active_segment_frames) > 0:
                inactive_count += 1
                if inactive_count <= 8:
                    active_segment_frames.append(frame)
                else:
                    seg = finalize_segment(active_segment_frames, segment_id_counter)
                    if seg:
                        segments.append(seg)
                        segment_id_counter += 1
                    active_segment_frames = []
                    inactive_count = 0

    # Handle remainder
    if len(active_segment_frames) > 0:
        seg = finalize_segment(active_segment_frames, segment_id_counter)
        if seg:
            segments.append(seg)

    return segments

def segmentation_node(state: PipelineState) -> PipelineState:
    print("Running segmentation_node")
    start_time = time.time()
    perception_frames = state["perception_frames"]

    if len(perception_frames) > 0:
        segments = ray.get(process_segmentation_remote.remote(perception_frames))
    else:
        segments = []

    state["segments"] = segments
    state["segment_count"] = len(segments)

    if len(segments) == 0:
        state["errors"].append("segment_count == 0")

    state["processing_time_sec"] += time.time() - start_time
    return state
