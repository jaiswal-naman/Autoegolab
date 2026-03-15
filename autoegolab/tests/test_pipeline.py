import pytest
import os
import sys
import json

# Add autoegolab directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pipeline import run_pipeline

@pytest.fixture
def mock_video():
    import cv2
    import numpy as np

    video_path = "tests/sample_video.mp4"
    if not os.path.exists(video_path):
        os.makedirs("tests", exist_ok=True)
        # Generate 1 second of fake 30fps video
        out = cv2.VideoWriter(video_path, cv2.VideoWriter_fourcc(*'mp4v'), 30, (640, 480))
        for _ in range(30):
            frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            out.write(frame)
        out.release()
    return video_path

def test_full_pipeline(mock_video):
    # This acts as an integration test to ensure LangGraph states don't fail schema validation
    import ray
    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True)

    final_state = run_pipeline(mock_video)

    assert "final_record" in final_state
    record = final_state["final_record"]
    assert "autoegolab_native" in record
    assert "rlds" in record
    assert record["autoegolab_native"]["source_video"] == mock_video
