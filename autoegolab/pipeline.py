from langgraph.graph import StateGraph, END
from schemas.pipeline_state import PipelineState
from agents import (
    video_node, quality_node, perception_node,
    segmentation_node, action_node, task_graph_node,
    dataset_builder_node
)
import ray

def fail_node(state: PipelineState) -> PipelineState:
    print(f"Pipeline failed: {state.get('errors', [])}")
    return state

def should_continue_quality(state: PipelineState):
    if state["quality_score"] < 0.05:
        return "fail"
    return "continue"

def should_continue_segment(state: PipelineState):
    if state["segment_count"] == 0:
        return "fail"
    return "continue"

def build_graph():
    graph_builder = StateGraph(PipelineState)

    graph_builder.add_node("video_node", video_node)
    graph_builder.add_node("quality_node", quality_node)
    graph_builder.add_node("fail_node", fail_node)
    graph_builder.add_node("perception_node", perception_node)
    graph_builder.add_node("segmentation_node", segmentation_node)
    graph_builder.add_node("action_node", action_node)
    graph_builder.add_node("task_graph_node", task_graph_node)
    graph_builder.add_node("dataset_builder_node", dataset_builder_node)

    graph_builder.set_entry_point("video_node")
    graph_builder.add_edge("video_node", "quality_node")

    graph_builder.add_conditional_edges(
        "quality_node",
        should_continue_quality,
        {
            "fail": "fail_node",
            "continue": "perception_node"
        }
    )

    graph_builder.add_edge("perception_node", "segmentation_node")

    graph_builder.add_conditional_edges(
        "segmentation_node",
        should_continue_segment,
        {
            "fail": "fail_node",
            "continue": "action_node"
        }
    )

    graph_builder.add_edge("action_node", "task_graph_node")
    graph_builder.add_edge("task_graph_node", "dataset_builder_node")
    graph_builder.add_edge("dataset_builder_node", END)
    graph_builder.add_edge("fail_node", END)

    return graph_builder.compile()

def run_pipeline(video_path: str):
    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True)

    initial_state = {
        "video_path": video_path,
        "raw_frames": [],
        "clean_frames": [],
        "perception_frames": [],
        "segments": [],
        "action_sequence": [],
        "task_graph": None,
        "final_record": {},
        "errors": [],
        "quality_score": 1.0,
        "segment_count": 0,
        "processing_time_sec": 0.0
    }

    graph = build_graph()

    print(f"Starting pipeline for {video_path}")
    final_state = graph.invoke(initial_state)
    print(f"Pipeline finished in {final_state.get('processing_time_sec', 0):.2f}s")

    return final_state
