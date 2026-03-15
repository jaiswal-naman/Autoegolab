import ray
import time
import os
import json
from schemas.pipeline_state import PipelineState
from schemas.task_graph import TaskGraph, TaskCategory

@ray.remote(num_cpus=0.5, num_gpus=0.0)
def process_task_graph_remote(action_sequence, video_path):
    # Gemini 3.1 Pro with Deep Think mode
    # For MVP we provide a deterministic mocked response mapping

    # Building context from actions
    skills_context = "\\n".join(
        [f"Skill {a.segment_id}: {a.verb} {a.noun} (confidence: {a.confidence})" for a in action_sequence]
    )

    # Simulating LLM response based on context
    task_name = "assembly"
    display_name = "Assemble widget"

    return TaskGraph(
        task=task_name,
        category=TaskCategory.assembly,
        display_name=display_name,
        steps=[f"Step {a.segment_id}: {a.verb} {a.noun}" for a in action_sequence],
        objects=list(set([a.noun for a in action_sequence])),
        skill_dependencies={"assemble": [a.skill_name for a in action_sequence]},
        preconditions=["materials present", "tools ready"],
        postconditions=["assembly complete"],
        estimated_duration_sec=120,
        complexity_score=0.75,
        vla_instruction="First, approach the widget. Then perform the listed skills in sequence."
    )

def task_graph_node(state: PipelineState) -> PipelineState:
    print("Running task_graph_node")
    start_time = time.time()

    if len(state["action_sequence"]) > 0:
        task_graph = ray.get(
            process_task_graph_remote.remote(state["action_sequence"], state["video_path"])
        )
    else:
        task_graph = TaskGraph(
            task="unknown",
            category=TaskCategory.other,
            display_name="Unknown task",
            steps=[],
            objects=[],
            skill_dependencies={},
            preconditions=[],
            postconditions=[],
            estimated_duration_sec=0,
            complexity_score=0.0,
            vla_instruction=""
        )

    state["task_graph"] = task_graph
    state["processing_time_sec"] += time.time() - start_time
    return state
