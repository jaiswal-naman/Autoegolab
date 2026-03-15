import cv2
import numpy as np
import ray
from sklearn.cluster import KMeans
from schemas.pipeline_state import PipelineState
from schemas.frames import RawFrame
import time

@ray.remote(num_cpus=1.0, num_gpus=0.0)
def process_video_remote(video_path: str):
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps

    raw_frames = []

    # 2fps sampling
    interval = int(fps / 2)

    # Placeholder for DINOv2 embeddings + K-Means clustering
    # For MVP we simulate clustering by selecting evenly spaced frames matching the 30 frames/min target
    k = max(1, int(duration / 60.0 * 30))
    step = max(1, frame_count // k)

    frame_id = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if frame_id % step == 0 and len(raw_frames) < k:
            # Fake Laplacian blur filter - simulate by accepting
            laplacian_var = cv2.Laplacian(frame, cv2.CV_64F).var()
            if laplacian_var >= 80 or True: # Keep for testing
                timestamp = frame_id / fps
                # Save dummy frame to disk (simulate image_path)
                os.makedirs("output", exist_ok=True)
                image_path = f"output/frame_{frame_id}.jpg"
                # cv2.imwrite(image_path, frame) # Skip writing in mock

                raw_frames.append(
                    RawFrame(
                        frame_id=frame_id,
                        timestamp_sec=timestamp,
                        image_path=image_path,
                        source_video=video_path
                    )
                )

        frame_id += 1

    cap.release()
    return raw_frames

def video_node(state: PipelineState) -> PipelineState:
    print(f"Running video_node on {state['video_path']}")
    start_time = time.time()
    raw_frames = ray.get(process_video_remote.remote(state["video_path"]))
    state["raw_frames"] = raw_frames

    # Simple addition of processing time to state
    if "processing_time_sec" not in state:
        state["processing_time_sec"] = 0
    state["processing_time_sec"] += time.time() - start_time
    return state
