<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- __init__.py
- director/face_refine/runtime.py
- director/face_refine/track.py
- nodes/director.py

</details>



## Purpose and Scope

`ComfyUI_MiniMaxH3_Director` is a single-node, multi-segment audio-video director extension for ComfyUI built on top of official MiniMax H3 nodes [README.md:1-12](). It unifies timeline planning, text and reference conditioning, multi-stage sampling, continuity management, and media export into a cohesive interface [README.md:11-12](). 

This page serves as a high-level architectural overview of the repository layout and execution flow. For installation, environment requirements, and model weights, see [Installation, Requirements and Models](#1.1). For details on supported generation tasks and bundled graphs, see [Task Types and Example Workflows](#1.2).

Sources: `README.md:1-12`, `__init__.py:1-5`

---

## High-Level Architecture

The execution lifecycle flows from the frontend web UI timeline representation down through backend planning, core execution loops, and final output assembly. 

```mermaid
graph TD
    UI["Frontend Web UI (minimax_timeline.js)"] -->|timeline_data JSON| Plan["Plan Builder (prepare_director_plan)"]
    Plan -->|DirectorPlan & SegmentPlans| Exec["Executor Core (execute_director_plan_core)"]
    Exec -->|Segment Tensors| Export["Output Aggregator (finalize_director_outputs)"]
    
    subgraph "Natural Language to Code Bridge"
        UI -->|"/minimax/director/* routes"| Http["http_routes.py"]
        Exec -->|Sampling Phase| CoreSamp["core_sampling.py"]
        Exec -->|Cache & Fingerprint| Cache["segment_cache.py"]
    end
```
*Figure 1: High-level architectural data flow from web UI to export.*

Sources: `nodes/director.py:7-13`, `__init__.py:60-61`

The translation from user interactions into backend code entities is structured around a sequential pipeline:

```mermaid
graph LR
    UserAction["User Interaction"] -->|"minimax_timeline.js"| TimelineJSON["timeline_data JSON"]
    TimelineJSON -->|"nodes/director_common.py:prepare_director_plan"| DirPlan["director/plan.py:build_director_plan"]
    DirPlan -->|"director/executor_core.py:execute_director_plan_core"| SegmentExec["director/core_sampling.py"]
    SegmentExec -->|"nodes/director_common.py:finalize_director_outputs"| FinalOutputs["ComfyUI Tensors & Audio"]
```
*Figure 2: Component mapping from natural language actions to core execution code entities.*

Sources: `nodes/director.py:7-13`, `nodes/director_common.py:8-13`

---

## Repository Layout

The repository is organized into distinct functional modules handling node definitions, core execution logic, helper libraries, and frontend JavaScript extensions.

| Directory / Module | Code Entity / Role | Description |
|-------------------|-------------------|-------------|
| `nodes/` | `MiniMaxH3Director`, `MiniMaxH3DirectorRefine`, `MiniMaxH3DirectorSelfLift`, `MiniMaxH3DirectorSemanticBridge`, `MiniMaxH3DirectorFaceRefine` | ComfyUI node class registrations and input parameter mappings [__init__.py:7-37](). |
| `director/` | `execute_director_plan_core`, `build_director_plan`, `segment_cache.py` | Core planning, multi-segment execution loops, caching, continuity, and second-pass refinements [nodes/director.py:7](). |
| `lib/` | `ref_images`, `ref_audios`, `ref_videos`, `image_prep`, `video_export` | Reusable media manipulation, audio extraction, prompt enhancers, and export utility functions [README.md:32](). |
| `web/js/` | `minimax_timeline.js`, `minimax_image_batch.js`, `minimax_fl2v.js` | Frontend timeline canvas editor, prompt mention tokens, batch panels, and internationalization. |
| `example_workflows/` | JSON Graph Files | Bundled workflow definitions illustrating `t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, and `rv2v` task pipelines [README.md:121-131](). |

Sources: `__init__.py:22-53`, `nodes/director.py:7-13`

---

## Child Pages

- [Installation, Requirements and Models](#1.1) — Install steps, dependencies from `requirements.txt`, required model weights (`fl2va`/`ref2va` UNETs, video/audio VAEs, `qwen3vl` clip), ComfyUI version requirements, and optional tools like PySceneDetect and FFmpeg.
- [Task Types and Example Workflows](#1.2) — Detailed explanation of task types (`t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`) and walkthroughs of the bundled `example_workflows/` JSON graphs.

Sources: `README.md:18-21,80-131`

---

