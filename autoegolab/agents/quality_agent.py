import ray
import cv2
import json
import os
import time
from schemas.pipeline_state import PipelineState
from schemas.frames import CleanFrame, QualityMetrics

@ray.remote(num_cpus=0.5, num_gpus=0.0)
def process_quality_remote(raw_frames, video_path):
    clean_frames = []

    # Look for intrinsics.json
    intrinsics_path = os.path.join(os.path.dirname(video_path), "intrinsics.json")
    has_intrinsics = os.path.exists(intrinsics_path)

    for raw in raw_frames:
        # Simulate processing logic:
        # Read image
        # If has_intrinsics: cv2.undistort()
        # Compute stats (Laplacian, HSV brightness mean, overexposed)

        # Mock metrics for testing
        blur_score = 90.0
        brightness = 50.0
        overexposed_ratio = 0.05

        passes = blur_score > 80 and brightness > 35 and overexposed_ratio < 0.15

        if passes:
            clean_frames.append(
                CleanFrame(
                    frame_id=raw.frame_id,
                    timestamp_sec=raw.timestamp_sec,
                    image_path=raw.image_path,
                    quality=QualityMetrics(
                        blur_score=blur_score,
                        brightness=brightness,
                        overexposed_ratio=overexposed_ratio,
                        passes=passes
                    )
                )
            )

    quality_score = len(clean_frames) / max(1, len(raw_frames))
    return clean_frames, quality_score

def quality_node(state: PipelineState) -> PipelineState:
    print("Running quality_node")
    start_time = time.time()
    clean_frames, quality_score = ray.get(
        process_quality_remote.remote(state["raw_frames"], state["video_path"])
    )

    state["clean_frames"] = clean_frames
    state["quality_score"] = quality_score

    if quality_score < 0.05:
        state["errors"].append("Quality score too low: " + str(quality_score))

    state["processing_time_sec"] += time.time() - start_time
    return state
