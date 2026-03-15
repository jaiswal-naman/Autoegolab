import pytest
import os
import sys

# Add autoegolab directory to sys.path so we can import from agents/
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from schemas.pipeline_state import PipelineState

# Create a mock video to test agents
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

def test_video_agent(mock_video):
    from agents.video_agent import video_node
    import ray
    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True)

    state: PipelineState = {
        "video_path": mock_video,
        "raw_frames": [],
        "errors": []
    }

    new_state = video_node(state)
    assert len(new_state["raw_frames"]) > 0
    assert new_state["raw_frames"][0].source_video == mock_video
