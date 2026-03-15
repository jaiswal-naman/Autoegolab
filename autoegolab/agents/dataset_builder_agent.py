import ray
import uuid
import json
import time
import os
import random
from datetime import datetime
from schemas.pipeline_state import PipelineState
from db.postgres_client import PostgresClient
from db.lance_client import LanceDBClient
from db.minio_client import MinioClient

@ray.remote(num_cpus=0.5, num_gpus=0.0)
def process_dataset_remote(video_path, action_sequence, task_graph, quality_score, segment_count):
    record_id = str(uuid.uuid4())

    # AutoEgoLab native format
    native_record = {
        "id": record_id,
        "source_video": video_path,
        "pipeline_version": "2.0",
        "quality_score": quality_score,
        "task_graph": task_graph.dict(),
        "actions": [a.dict() for a in action_sequence]
    }

    # RLDS-compatible format
    rlds_record = {
        "language_instruction": task_graph.vla_instruction,
        "action_labels": [a.skill_name for a in action_sequence],
        "episode_metadata": {
            "complexity": task_graph.complexity_score,
            "category": task_graph.category.value
        }
    }

    final_record = {
        "autoegolab_native": native_record,
        "rlds": rlds_record
    }

    os.makedirs("output", exist_ok=True)
    output_path = f"output/{record_id}.json"
    with open(output_path, "w") as f:
        json.dump(final_record, f, indent=2)

    # Postgres Metadata
    pg = PostgresClient()
    pg.insert_episode({
        "id": record_id,
        "source_video": video_path,
        "pipeline_version": "2.0",
        "task": task_graph.task,
        "category": task_graph.category.value,
        "display_name": task_graph.display_name,
        "complexity_score": task_graph.complexity_score,
        "quality_score": quality_score,
        "segment_count": segment_count,
        "duration_sec": task_graph.estimated_duration_sec,
        "vla_instruction": task_graph.vla_instruction,
        "output_path": output_path,
        "status": "complete"
    })

    # LanceDB Upsert
    lancedb = LanceDBClient()
    skills_data = []
    for a in action_sequence:
        skills_data.append({
            "id": f"{record_id}_{a.segment_id}",
            "skill_name": a.skill_name,
            "verb": a.verb,
            "noun": a.noun,
            "task": task_graph.task,
            "category": task_graph.category.value,
            "source_video": video_path,
            "confidence": float(a.confidence),
            "text_embedding": [random.random() for _ in range(384)],
            "video_embedding": [random.random() for _ in range(1024)],
            "thumbnail_bytes": b"dummy_thumbnail_data"
        })
    if skills_data:
        lancedb.upsert_skills(skills_data)

    # S3 / Minio Archive
    minio = MinioClient()
    minio.upload_file(output_path, f"{record_id}.json")

    return final_record

def dataset_builder_node(state: PipelineState) -> PipelineState:
    print("Running dataset_builder_node")
    start_time = time.time()

    final_record = ray.get(
        process_dataset_remote.remote(
            state["video_path"],
            state["action_sequence"],
            state["task_graph"],
            state["quality_score"],
            state["segment_count"]
        )
    )

    state["final_record"] = final_record
    state["processing_time_sec"] += time.time() - start_time
    return state
