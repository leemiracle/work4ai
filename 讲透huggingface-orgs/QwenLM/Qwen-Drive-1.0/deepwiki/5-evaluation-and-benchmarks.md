<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Drive-1.0 · page 5 Evaluation and Benchmarks · fetched 2026-11-18 -->

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the evaluation framework for Qwen-Drive-1.0. The system employs a two-step **predict-then-score** workflow. First, the model generates ego-trajectories or perception outputs across large-scale datasets using distributed inference scripts. Second, specialized evaluation scripts process these outputs against ground-truth data to calculate benchmark-specific metrics.

Qwen-Drive-1.0 is evaluated across three primary benchmarks: **NAVSIM**, **Waymo Open Dataset (WOD) E2E**, and **NVIDIA PhysicalAI**.

### Evaluation Workflow Overview

The evaluation pipeline bridges the gap between raw sensor data (images/videos) and standardized driving metrics. The `PlanningExpert` generates trajectories in a unified waypoint representation [README.md:36-37](), which are then resampled and scored according to the specific requirements of each benchmark.

#### System Architecture for Evaluation
The following diagram illustrates how the evaluation scripts interact with the core model components and the data space.

**Diagram: Evaluation Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        A["JSONL Scene Records"]
        B["Image Archives (.parquet)"]
        C["Ground Truth Trajectories"]
    end

    subgraph "Code Entity Space (Inference)"
        D["scripts/run_planning.py"]
        E["src/qwen_drive/model.py:QwenDriveForPlanning"]
        F["src/qwen_drive/planning_expert.py:PlanningExpert"]
    end

    subgraph "Code Entity Space (Scoring)"
        G["scripts/eval_navsim.py"]
        H["scripts/eval_waymo.py"]
        I["scripts/eval_physical_ai.py"]
    end

    A --> D
    B --> D
    D --> E
    E --> F
    F --> D
    D -- "Inference Outputs (.jsonl)" --> G
    D -- "Inference Outputs (.jsonl)" --> H
    D -- "Inference Outputs (.jsonl)" --> I
    C --> G
    C --> H
    C --> I
```
Sources: [README.md:27-40](), [README.md:53-64]()

---

### 5.1 Running Inference at Scale
Large-scale evaluation begins with `scripts/run_planning.py`. This script manages full-split prediction by coordinating the `QwenDriveForPlanning` model and the `PlanningExpert`. It supports multi-GPU sharding via `--num-shards` and `--shard-index` flags, allowing for parallelized processing of massive datasets like Waymo or NAVSIM.

The inference engine utilizes a `SceneInputs` DataLoader that optimizes performance by overlapping image decoding with GPU computation. It also features resumable output appending, ensuring that interrupted jobs can be restarted without losing progress.

For details on CLI flags, sharding patterns, and performance optimization, see **[Running Inference at Scale](#5.1)**.

Sources: [README.md:120-127]()

---

### 5.2 NAVSIM Benchmark
The **NAVSIM v1.1** benchmark focuses on the `navtest` split. Qwen-Drive-1.0 is evaluated using the **PDM Score (PDMS)**, a composite metric comprising several sub-metrics including Non-Collision (NC), Driveable Area Compliance (DAC), Ego-Progress (EP), Time-to-Collision (TTC), and Comfort.

Evaluation involves a convention shift where the model's 10 Hz trajectories are resampled to 2 Hz for scoring. The `scripts/eval_navsim.py` script requires the official NAVSIM package, nuPlan maps, and a metric cache to function.

| Model Variant | PDMS (SFT) | PDMS (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | 88.2 | **90.7** |

For details on resampling, metric definitions, and required dependencies, see **[NAVSIM Benchmark](#5.2)**.

Sources: [README.md:55-57]()

---

### 5.3 Waymo Open Dataset End-to-End Benchmark
The **Waymo E2E** benchmark evaluates the model on the official test set using the **Rater Feedback Score (RFS)** and displacement errors (ADE/FDE). Unlike NAVSIM, Waymo evaluation typically uses a 4 Hz resampling grid.

The workflow uses `scripts/eval_waymo.py`, which can interface with official Waymo metrics. The repository also includes `scripts/interpolate_waymo_trajectory.py` for handling cubic-spline interpolation required for high-fidelity trajectory comparison.

| Model Variant | RFS (SFT) | RFS (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | 7.78 | **7.91** |

For details on the 4 Hz grid and official metric integration, see **[Waymo Open Dataset End-to-End Benchmark](#5.3)**.

Sources: [README.md:58-58]()

---

### 5.4 NVIDIA PhysicalAI Benchmark
The **PhysicalAI** benchmark provides an open-loop evaluation platform. It measures the Average Displacement Error (ADE) and minimum ADE (minADE) across multiple time horizons (e.g., 3 seconds).

This benchmark uses `scripts/eval_physical_ai.py` and has specific requirements for video frame decoding to maintain temporal consistency during evaluation.

| Model Variant | minADE 3s (SFT) | minADE 3s (RL) |
| :--- | :--- | :--- |
| Qwen-Drive-1.0 | **0.34 m** | 0.38 m |

For details on horizon-based metrics and video decoding requirements, see **[NVIDIA PhysicalAI Benchmark](#5.4)**.

Sources: [README.md:59-59]()

---

### Perception and VQA Benchmarks
While planning is the primary output for driving, Qwen-Drive-1.0 is also benchmarked on its auxiliary tasks:
*   **Perception:** Evaluated on 3D object detection, semantic occupancy, and BEV map segmentation [README.md:32-35]().
*   **Driving VQA:** Scored against datasets like LingoQA, WaymoQA, and PAI-AV CoC using Qwen-Plus as a judge [README.md:68-80]().
*   **General VQA:** Tested on standard vision-language benchmarks like MMBench, MMMU, and RealWorldQA to ensure no regression in general intelligence [README.md:89-99]().

**Diagram: Shared VLM and Task Heads**
```mermaid
graph LR
    subgraph "Core VLM"
        VLM["Qwen3.5-4B Backbone"]
    end

    subgraph "Task Heads (Evaluated)"
        PH["BEV Perception Head"]
        PE["Planning Expert (SFT/RL)"]
        VQ["LLM Decoder (VQA)"]
    end

    VLM -- "Shared Representations" --> PH
    VLM -- "KV-Cache" --> PE
    VLM -- "Text Tokens" --> VQ

    PH -- "eval_perception" --> M1["mAP / IoU"]
    PE -- "eval_navsim / eval_waymo" --> M2["PDMS / RFS"]
    VQ -- "run_vqa" --> M3["LingoScore / Accuracy"]
```
Sources: [README.md:27-38](), [README.md:122-127]()

---

