import gradio as gr
import json
from pipeline import run_pipeline
from skill_library import SkillLibrary
from coverage_analyzer import CoverageAnalyzer

# Globals for UI singletons
skill_lib = SkillLibrary()
cov_analyzer = CoverageAnalyzer()

def process_video_tab(video_file, use_local_model):
    import os
    os.environ["USE_LOCAL_MODEL"] = str(use_local_model).lower()

    if not video_file:
        return "Please upload a video file.", None

    try:
        # Pass the filepath directly
        final_state = run_pipeline(video_file.name)
        record = final_state.get("final_record", {})

        task_info = f"Detected Task: {record.get('autoegolab_native', {}).get('task_graph', {}).get('task', 'Unknown')}"
        steps = record.get("autoegolab_native", {}).get("task_graph", {}).get("steps", [])
        steps_info = "Steps:\\n" + "\\n".join(steps)

        objects = record.get("autoegolab_native", {}).get("task_graph", {}).get("objects", [])
        objects_info = f"Objects: {', '.join(objects)}"

        summary = f"{task_info}\\n\\n{steps_info}\\n\\n{objects_info}"
        vla_json = json.dumps(record, indent=2)

        return summary, vla_json
    except Exception as e:
        return f"Error: {str(e)}", None

def search_skills_tab(query):
    results = skill_lib.search_skills(query)
    if not results:
        return "No skills found."

    output = ""
    for r in results:
        output += f"Skill: {r['skill_name']} | Task: {r['task']} | Conf: {r['confidence']:.2f}\\n"
    return output

def refresh_coverage_tab():
    report = cov_analyzer.get_coverage_report()
    return json.dumps(report, indent=2)

with gr.Blocks(title="AutoEgoLab v2.0") as demo:
    gr.Markdown("# AutoEgoLab v2.0\\nAutonomous Egocentric Robotics Data Pipeline")

    with gr.Tabs():
        with gr.TabItem("Process Video"):
            with gr.Row():
                with gr.Column():
                    video_input = gr.File(label="Upload .mp4 Video", file_types=[".mp4"])
                    local_model_checkbox = gr.Checkbox(label="Use Local Model (EgoVLM-3B)", value=True)
                    process_btn = gr.Button("Process Video")
                with gr.Column():
                    process_summary = gr.Textbox(label="Processing Summary", lines=8)
                    vla_output = gr.JSON(label="VLA JSON Record")

            process_btn.click(
                fn=process_video_tab,
                inputs=[video_input, local_model_checkbox],
                outputs=[process_summary, vla_output]
            )

        with gr.TabItem("Search Skills"):
            search_query = gr.Textbox(label="Natural Language Query", placeholder="e.g. tighten bolt")
            search_btn = gr.Button("Search LanceDB")
            search_results = gr.Textbox(label="Results", lines=10)

            search_btn.click(
                fn=search_skills_tab,
                inputs=[search_query],
                outputs=[search_results]
            )

        with gr.TabItem("Coverage Report"):
            refresh_btn = gr.Button("Refresh Coverage")
            coverage_output = gr.JSON(label="Dataset Coverage across Categories")

            refresh_btn.click(
                fn=refresh_coverage_tab,
                inputs=[],
                outputs=[coverage_output]
            )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
