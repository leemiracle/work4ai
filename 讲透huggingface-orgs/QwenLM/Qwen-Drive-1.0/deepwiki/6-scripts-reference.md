<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 6 Scripts Reference · fetched 2026-11-18 -->

# Scripts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/demo/frames.parquet](data/demo/frames.parquet)
- [data/demo/perception/4d0d1ccbb1035a90/calib.npz](data/demo/perception/4d0d1ccbb1035a90/calib.npz)

</details>



The `scripts/` directory contains the primary entry points for interacting with the Qwen-Drive-1.0 model. These scripts handle everything from interactive single-scene demos and large-scale batch inference to benchmark-specific evaluation and data preprocessing.

This page serves as a high-level map of the available tooling. For detailed argument tables and specific usage patterns, refer to the child pages linked in each section.

### Bridge: Natural Language to Code Entities

The following diagram maps the functional requirements of the autonomous driving pipeline to the specific scripts and classes implemented in the codebase.

**Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Tasks"
        Task_VQA["Visual Question Answering"]
        Task_Plan["Motion Planning"]
        Task_Perc["3D Perception"]
        Task_Eval["Benchmarking"]
    end

    subgraph "Code Entity Space (scripts/)"
        demo_py["demo.py"]
        run_vqa_py["run_vqa.py"]
        run_planning_py["run_planning.py"]
        run_perc_py["run_perception.py"]
        eval_navsim_py["eval_navsim.py"]
        eval_waymo_py["eval_waymo.py"]
    end

    subgraph "Core Classes (src/)"
        QwenPlanning["QwenDriveForPlanning"]
        QwenPerc["QwenDrivePerception"]
        Scene["DrivingScene"]
    end

    Task_VQA --> run_vqa_py
    Task_Plan --> run_planning_py
    Task_Perc --> run_perc_py
    Task_Eval --> eval_navsim_py
    Task_Eval --> eval_waymo_py
    
    demo_py -.-> QwenPlanning
    run_planning_py --> QwenPlanning
    run_perc_py --> QwenPerc
    run_vqa_py --> QwenPlanning
    
    QwenPlanning --> Scene
```
**Sources:** [README.md:25-40](), [README.md:122-127]()

---

### Planning and VQA Scripts
These scripts utilize the `QwenDriveForPlanning` model to generate ego-trajectories or answer natural language questions about driving scenes.

*   `scripts/demo.py`: An interactive script for running inference on the provided demo data (Waymo E2E validation scenes). It demonstrates the `REASONING_PLANNING` mode, where the model first outputs thoughts before generating waypoints.
*   `scripts/run_planning.py`: The high-throughput script for batch inference. It supports multi-GPU sharding via `--num-shards` and `--shard-index` and is the primary tool for generating predictions for benchmarks like NAVSIM and Waymo.
*   `scripts/run_vqa.py`: A specialized script for driving-related visual question answering, utilizing the VLM's LLM decoder.

For details on CLI arguments, inference modes, and image source options, see **[Planning and VQA Scripts](#6.1)**.

**Sources:** [README.md:53-64](), [README.md:129-131]()

---

### Perception Scripts
These scripts interface with the `QwenDrivePerception` module to perform 3D scene understanding.

*   `scripts/run_perception.py`: Runs the BEV perception head on surround-camera frames. It outputs `.npz` files containing 3D bounding boxes, semantic occupancy grids, and map segmentation rasters.
*   `scripts/visualize_perception.py`: A utility to render the output of the perception head into human-readable images, including a camera-ring montage and BEV projections.

For details on frame directory layouts and the perception output format, see **[Perception Scripts](#6.2)**.

**Sources:** [README.md:32-35](), [README.md:126-126]()

---

### Evaluation and Utility Scripts
The repository includes specific scripts to calculate metrics for major driving benchmarks and utilities for data preparation.

| Script | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `eval_navsim.py` | Calculates PDM scores (NC, DAC, EP, etc.) for NAVSIM v1.1. | `navsim` package, nuPlan maps |
| `eval_waymo.py` | Calculates ADE/FDE and RFS for Waymo E2E. | Waymo Open Dataset metrics |
| `eval_physical_ai.py` | Evaluates open-loop performance on the NVIDIA PhysicalAI benchmark. | Standalone metrics |
| `pack_images.py` | Shards and packs raw images into Parquet `ImageArchive` format. | `pyarrow` |
| `interpolate_waymo_trajectory.py` | Resamples Waymo trajectories to the standard 10Hz grid using cubic splines. | `scipy` |

**Execution Flow**
```mermaid
graph LR
    subgraph "Data Prep"
        pack["pack_images.py"]
        interp["interpolate_waymo_trajectory.py"]
    end

    subgraph "Inference"
        plan["run_planning.py"]
    end

    subgraph "Scoring"
        nav["eval_navsim.py"]
        way["eval_waymo.py"]
        pai["eval_physical_ai.py"]
    end

    pack --> plan
    interp --> plan
    plan -- ".jsonl results" --> nav
    plan -- ".jsonl results" --> way
    plan -- ".jsonl results" --> pai
```

**Sources:** [README.md:53-64](), [data/demo/frames.parquet:1-1]()

---

