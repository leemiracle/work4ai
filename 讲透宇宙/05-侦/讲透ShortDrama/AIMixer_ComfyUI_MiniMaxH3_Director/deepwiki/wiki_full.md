# Page: Overview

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

# Page: Installation, Requirements and Models

# Installation, Requirements and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- README_EN.md
- director/segment_mp4_export.py
- pyproject.toml
- requirements.txt

</details>



## Purpose and Scope

This document details the environment requirements, dependency stack, model weight inventory, and installation procedures for the `ComfyUI_MiniMaxH3_Director` extension. It ensures the host ComfyUI environment is properly provisioned with the correct core dependencies, optional media tools, model variants (`fl2va`/`ref2va` UNETs, VAEs, Qwen3-VL CLIP), and directory hierarchies required by the multi-segment audio-video director pipeline.

Sources: `README.md` [README.md:1-136](), `pyproject.toml` [pyproject.toml:1-25](), `requirements.txt` [requirements.txt:1-17]()

---

## ComfyUI Environment and Version Requirements

The extension relies directly on official ComfyUI MiniMax H3 upstream nodes and execution primitives. Consequently, the host environment must meet specific version constraints:

- **ComfyUI Version**: Requires ComfyUI `v0.30.0` or higher, which integrates the official MiniMax H3 nodes (`MiniMaxH3ImageToVideo`, `MiniMaxH3ReferenceToVideo`, `MiniMaxH3SigmaShift`) [README.md:81]().
- **Python Runtime**: Requires Python `>= 3.10` as specified in project configuration [pyproject.toml:6]().
- **CLIP Loader Requirement**: The underlying ComfyUI CLIP loader node must be configured with `type = "minimax"` corresponding to Qwen3-VL tokenization [README.md:46]().
- **UNET Selection**: 
  - `t2v`, `i2v`, and `fl2v` task modes require the **fl2va** UNET variant [README.md:47]().
  - `r2v`, `v2v`, and `rv2v` task modes require the **ref2va** UNET variant [README.md:47]().

Sources: `README.md` [README.md:36-48](), `pyproject.toml` [pyproject.toml:6]()

---

## Dependency Architecture and Python Packages

The extension defines its Python dependencies in `requirements.txt` and `pyproject.toml`. These packages handle source video decoding, audio extraction, smart shot detection, and face refinement.

```mermaid
graph TD
    sub5[""PythonEnvironment""] --> pkg1[""opencv-python-headless""]
    sub5 --> pkg2[""imageio-ffmpeg""]
    sub5 --> pkg3[""scenedetect""]
    sub5 --> pkg4[""ultralytics""]
    sub5 --> pkg5[""nvidia-vfx (Optional)""]

    pkg1 -->|"UsedBy"| mod1[""v2v source decode / timeline loading""]
    pkg2 -->|"UsedBy"| mod2[""lib/video_export.py & audio_export.py""]
    pkg3 -->|"UsedBy"| mod3[""lib/shot_detect.py""]
    pkg4 -->|"UsedBy"| mod4[""director/face_refine/""]
    pkg5 -->|"UsedBy"| mod5[""Refine upscale_method=nvidia_rtx_vsr""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1.1: Dependency mapping from python packages to internal extension subsystems.*

Sources: `requirements.txt` [requirements.txt:1-17](), `pyproject.toml` [pyproject.toml:13-15]()

### Detailed Package Breakdown

| Package | Minimum Version | Subsystem / Role | Code Reference / Usage |
|---|---|---|---|
| `opencv-python-headless` | `>=4.8` | Video decoding | Used for source-video loading in `v2v`/`rv2v` task modes [requirements.txt:1-2]() |
| `imageio-ffmpeg` | `>=0.4` | Audio/Video IO | Used for source-audio extraction and incremental segment MP4 export (`lib/video_export.py`, `director/audio_export.py`) [requirements.txt:4-5]() |
| `scenedetect` | `>=0.6.4,<0.8` | Smart Shot Split | Optional dependency for automated shot boundary detection in the timeline editor (`lib/shot_detect.py`) [requirements.txt:7-8]() |
| `ultralytics` | `>=8.0` | Face Refine | Required when utilizing `director/face_refine/` for bounding box detection and tracking (`face_yolov8m.pt`) [requirements.txt:14-17]() |
| `nvidia-vfx` | Optional | RTX VSR Upscaling | Installed via extra index (`pip install nvidia-vfx --extra-index-url https://pypi.nvidia.com`) for hardware-accelerated RTX VSR upscaling in Refine [requirements.txt:10-12]() |

Sources: `requirements.txt` [requirements.txt:1-17](), `README.md` [README.md:83-84]()

---

## Model Weights and Directory Structure

To execute workflows within `ComfyUI_MiniMaxH3_Director`, specific model weights must be placed in the standard ComfyUI `models/` directory structure.

```mermaid
graph TD
    Root[""ComfyUI/models/""] --> Diff[""diffusion_models/""]
    Root --> ClipDir[""text_encoders/""]
    Root --> VaeDir[""vae/""]
    Root --> Sem[""semantic_bridge/""]
    Root --> Face[""ultralytics/bbox/""]

    Diff --> u1[""minimax_h3_fl2va_pruned_int8_convrot.safetensors""]
    Diff --> u2[""minimax_h3_ref2va_pruned_int8_convrot.safetensors""]
    ClipDir --> c1[""qwen3vl clip weights""]
    VaeDir --> v1[""video_vae & audio_vae weights""]
    Sem --> s1[""Semantic Bridge adapter weights (Optional)""]
    Face --> f1[""face_yolov8m.pt (Optional for FaceRefine)""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1.2: Directory mapping of model weights within ComfyUI's model repository.*

### Inventory of Required and Optional Models

| Category | Model Name / Filename Pattern | Target Directory | Purpose |
|---|---|---|---|
| **UNET (FL2VA)** | `minimax_h3_fl2va_pruned_int8_convrot.safetensors` | `models/diffusion_models/` | Core diffusion model for `t2v`, `i2v`, and `fl2v` modes [README.md:132-136]() |
| **UNET (REF2VA)** | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | `models/diffusion_models/` | Core diffusion model for `r2v`, `v2v`, and `rv2v` reference modes |
| **CLIP** | Qwen3-VL CLIP weights | `models/text_encoders/` | Text encoding and prompt parsing (`type = "minimax"`) |
| **Video/Audio VAE** | Official MiniMax H3 VAE weights | `models/vae/` | Latent decoding for video frames and native stereo audio |
| **Semantic Bridge** | Student MLP adapter weights | `models/semantic_bridge/` | Optional conditioning token rewrite adapter (original / BUNNY) [README.md:26]() |
| **Face Refine YOLO** | `face_yolov8m.pt` (or equivalent) | `models/ultralytics/bbox/` | Bounding box detection for `director/face_refine/` tracking [requirements.txt:15-16]() |

Sources: `README.md` [README.md:36-48, 132-136](), `requirements.txt` [requirements.txt:14-17]()

---

## Installation Procedures

Users can install the extension either manually via Git or via ComfyUI Manager.

### Method 1: Manual Installation (Standard)
Navigate to your ComfyUI custom nodes directory, clone the repository, and install the requirements:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/AIMixer/ComfyUI_MiniMaxH3_Director.git
pip install -r ComfyUI_MiniMaxH3_Director/requirements.txt
```
Restart ComfyUI after installation completes [README.md:88-97]().

### Method 2: ComfyUI Manager Installation
1. Open **ComfyUI Manager** inside the ComfyUI web interface [README.md:99-105]().
2. Select **Install via Git URL** [README.md:101-102]().
3. Enter `https://github.com/AIMixer/ComfyUI_MiniMaxH3_Director.git` and click Install [README.md:103]().
4. Restart ComfyUI [README.md:104]().

Sources: `README.md` [README.md:86-105]()

---

# Page: Task Types and Example Workflows

# Task Types and Example Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example_workflows/README.md
- example_workflows/minimax_h3_director_external_groups_i2v.json
- example_workflows/minimax_h3_director_external_groups_r2v.json
- example_workflows/minimax_h3_director_fl2v.json
- example_workflows/minimax_h3_director_r2v.json
- example_workflows/minimax_h3_director_rv2v.json
- example_workflows/minimax_h3_director_t2v.json
- example_workflows/minimax_h3_director_v2v.json
- lib/task_modes.py

</details>



This page details the supported task types (`t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`) and walks through the bundled JSON example workflows in `example_workflows/`. It covers UNET architecture selection (`fl2va` vs. `ref2va`), model dependencies, default generation parameters, and graph wiring.

---

## 1. Core Task Types and Inference Logic

The plugin defines six primary task modes in `[lib/task_modes.py:9-16]()`, which govern conditioning assembly, UNET weight routing, and reference injection during plan execution.

### Task Type Definitions

*   **`t2v` (Text-to-AV):** Generates audio-video directly from text prompts without keyframes or reference assets. Uses the `fl2va` UNET `[example_workflows/README.md:7]`.
*   **`i2v` (Image-to-AV):** Conditions generation on an initial keyframe image (`first_frame`), using the `fl2va` UNET.
*   **`fl2v` (First + Last Keyframe AV):** Constrains the segment between starting and ending keyframes, using the `fl2va` UNET `[example_workflows/README.md:8]`.
*   **`r2v` (Reference-to-AV):** Injects subject images (1–9) and optional audio/video references into the prompt context via the `ref2va` UNET `[example_workflows/README.md:9]`.
*   **`v2v` (Video Edit):** Treats a source timeline clip as a `<Video 1>` reference, processed through the `ref2va` UNET `[example_workflows/README.md:10]`.
*   **`rv2v` (Video Edit with Reference Images):** Combines source video editing (`<Video 1>`) alongside secondary reference pictures (`<Picture N>`), using the `ref2va` UNET `[example_workflows/README.md:11]`.

### Task Type Summary Table

| Task Key | Description | Required UNET | Code Entity (`lib/task_modes.py`) |
| :--- | :--- | :--- | :--- |
| `t2v` | Text-to-AV (no keyframes) | `minimax_h3_fl2va_*` | `MiniMaxH3Task.T2V` `[lib/task_modes.py:10]()` |
| `i2v` | Image-to-AV (first keyframe) | `minimax_h3_fl2va_*` | `MiniMaxH3Task.I2V` `[lib/task_modes.py:11]()` |
| `fl2v` | First + Last keyframe AV | `minimax_h3_fl2va_*` | `MiniMaxH3Task.FL2V` `[lib/task_modes.py:12]()` |
| `r2v` | Reference-to-AV (subject refs) | `minimax_h3_ref2va_*` | `MiniMaxH3Task.R2V` `[lib/task_modes.py:13]()` |
| `v2v` | Video Edit (source clip) | `minimax_h3_ref2va_*` | `MiniMaxH3Task.V2V` `[lib/task_modes.py:14]()` |
| `rv2v` | Video Edit + Reference Images | `minimax_h3_ref2va_*` | `MiniMaxH3Task.RV2V` `[lib/task_modes.py:15]()` |

### Natural Language to Code Mapping: Task Inference

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Text[""Text Prompt Only""] --> T2V_Desc[""Text-to-AV Task""]
        NL_Ref[""Reference Images / Videos""] --> R2V_Desc[""Reference-to-AV Task""]
    end

    subgraph "CodeEntitySpace"
        T2V_Desc --> InferFunc[""infer_task(ref_image_count, ref_video_count)""]
        R2V_Desc --> InferFunc
        InferFunc --> EnumT2V[""MiniMaxH3Task.T2V""]
        InferFunc --> EnumR2V[""MiniMaxH3Task.R2V""]
        EnumT2V --> TaskSummaryClass[""TaskSummary(mode=T2V, ...)""]
        EnumR2V --> TaskSummaryClass
    end
```

Sources: `[lib/task_modes.py:1-50]`, `[example_workflows/README.md:5-14]()`

---

## 2. Bundled Example Workflows Walkthrough

The repository includes pre-built JSON graphs under `example_workflows/` designed to be loaded directly into ComfyUI `[example_workflows/README.md:1-3]`.

### Model Dependency Matrix

All workflows rely on the official MiniMax H3 model suite, mapped to specific ComfyUI loaders:
*   **UNET (`diffusion_models/`):** 
    *   `minimax_h3_fl2va_pruned_int8_convrot.safetensors` for `t2v`, `i2v`, `fl2v` `[example_workflows/README.md:20]`
    *   `minimax_h3_ref2va_pruned_int8_convrot.safetensors` for `r2v`, `v2v`, `rv2v` `[example_workflows/README.md:21]`
*   **CLIP (`text_encoders/`):** `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` (requires `type` set strictly to `minimax`) `[example_workflows/README.md:22, 26]`
*   **VAEs (`vae/`):** 
    *   `minimax_h3_video_vae_fp16.safetensors` `[example_workflows/README.md:23]`
    *   `minimax_h3_audio_vae_fp32.safetensors` `[example_workflows/README.md:24]`

### Standard Generation Defaults
*   **Canvas Resolution:** 0.4MP 16:9 (`864×480`), 5 seconds / 124 frames @ 24 fps (`17k+5` grid) `[example_workflows/README.md:30]`
*   **Sampler Settings:** 25 steps, `res_multistep` + `simple`, CFG `1.0` `[example_workflows/README.md:31]`
*   **Sigma Shifts:** Video `12` / Audio `3` `[example_workflows/README.md:32]`

### Workflow Graphs Breakdown

1.  **`minimax_h3_director_t2v.json`**: Basic text-to-video pipeline using `fl2va`. Directly queueable `[example_workflows/README.md:7]`.
2.  **`minimax_h3_director_fl2v.json`**: First/last keyframe workflow. Requires adding shot groups in the timeline and uploading boundary frames `[example_workflows/README.md:8]`.
3.  **`minimax_h3_director_r2v.json`**: Reference-to-video workflow using `ref2va`. Accepts up to 9 reference images, 3 audio files, and 3 video clips `[example_workflows/README.md:9]`.
4.  **`minimax_h3_director_v2v.json`**: Video editing workflow. Source video is segmented inside the director panel `[example_workflows/README.md:10]`.
5.  **`minimax_h3_director_rv2v.json`**: Hybrid video edit combining source video with reference pictures (`<Picture N>`) `[example_workflows/README.md:11]`.
6.  **External Group Workflows (`_external_groups_i2v.json` / `_external_groups_r2v.json`)**:
    *   Wired via `MiniMaxH3DirectorGroupImageToVideo` / `MiniMaxH3DirectorGroupReferenceToVideo` nodes feeding into `MiniMaxH3DirectorGroupsCombine` `[example_workflows/minimax_h3_director_external_groups_i2v.json:115]`, `[example_workflows/minimax_h3_director_external_groups_r2v.json:145]`.
    *   Duration and asset parameters are inherited from upstream node wiring rather than internal UI timeline widgets.
7.  **Refine Second-Pass Workflow (`minimax_h3_director_二采_加速.json`)**:
    *   Integrates `MiniMaxH3DirectorRefine` connected to Director's `refine` port `[example_workflows/README.md:14]`.
    *   Outputs dual streams: `images` (refined final result) and `images_pre_refine` (first-pass baseline for visual comparison) `[example_workflows/README.md:14, 38]`.

### Workflow Execution and Data Flow

```mermaid
graph TD
    subgraph "ModelLoaders"
        UNET[""UNETLoader (fl2va / ref2va)""] --> Patch[""PathchSageAttentionKJ""]
        CLIP[""CLIPLoader (type=minimax)""] --> DirectorNode
        VideoVAE[""VAELoader (Video)""] --> DirectorNode
        AudioVAE[""VAELoader (Audio)""] --> DirectorNode
        Patch --> DirectorNode
    end

    subgraph "ExternalInputs"
        LoadImg[""LoadImage / LoadVideo""] --> GroupNodes[""MiniMaxH3DirectorGroupImageToVideo""]
        GroupNodes --> Combine[""MiniMaxH3DirectorGroupsCombine""]
        Combine --> DirectorNode
    end

    subgraph "ExecutionCore"
        DirectorNode[""MiniMaxH3Director (Timeline UI)""] --> Refine[""MiniMaxH3DirectorRefine (Optional)""]
        Refine --> CreateVid[""CreateVideo""]
        DirectorNode --> CreateVid
        CreateVid --> SaveVid[""SaveVideo & PreviewAny""]
    end
```

Sources: `[example_workflows/README.md:1-50]`, `[example_workflows/minimax_h3_director_external_groups_i2v.json:1-120]`, `[example_workflows/minimax_h3_director_external_groups_r2v.json:1-150]`

---

# Page: ComfyUI Node Layer

# ComfyUI Node Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- __init__.py
- director/face_refine/runtime.py
- director/face_refine/track.py
- nodes/__init__.py
- nodes/director.py

</details>



The ComfyUI Node Layer exposes the extension's functional components to the ComfyUI graph engine. It registers the primary timeline director node alongside modular auxiliary nodes (packer nodes, group nodes, and conditioning modifiers) that encapsulate configuration payloads for execution. These nodes bridge the frontend timeline interface and external graph inputs with the core planning and sampling execution engine.

For details, see the child pages:
- [MiniMaxH3Director Node](#2.1)
- [Shared Node Helpers (director_common)](#2.2)
- [Extension Packer Nodes](#2.3)

---

## Node Registration and Composition Overview

The extension registers all custom node classes and their display names within `__init__.py` [`__init__.py:22-51`](). The central orchestrator is the `MiniMaxH3Director` class [`nodes/director.py:47-48`](), which accepts foundational model inputs (`MODEL`, `VAE`, `CLIP`) [`nodes/director.py:54-69`](), timeline configuration parameters via shared helpers [`nodes/director.py:70`][], and optional auxiliary nodes through its optional input slots (`i2v_groups`, `r2v_groups`, `semantic_bridge`, `selflift`, `refine`, `face_refine`) [`nodes/director.py:72-142`]().

```mermaid
graph TD
    sub:UI["Frontend Timeline & Widgets"] --> node:Director["MiniMaxH3Director"]
    sub:Models["Model Loaders (UNET, VAE, CLIP)"] --> node:Director
    sub:Packs["Auxiliary Packer Nodes"] -->|MMX_DIR_*| node:Director
    
    node:Director -->|execute()| core:Executor["execute_director_plan_core"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2.1: High-level composition of the `MiniMaxH3Director` node and auxiliary inputs.*

**Sources:** `__init__.py:22-51`, `nodes/director.py:47-142`

---

## 2.1 MiniMaxH3Director Node

The `MiniMaxH3Director` class defines the main execution entry point for multi-segment video and audio generation. It implements standard ComfyUI node lifecycle methods including `INPUT_TYPES`, which aggregates required timeline specifications, global prompts, model loaders, and optional auxiliary wiring slots. 

For full technical specifications on its `INPUT_TYPES`, `VALIDATE_INPUTS`, `IS_CHANGED`, and `execute()` lifecycle, see [MiniMaxH3Director Node](#2.1).

**Sources:** `nodes/director.py:47-163`

---

## 2.2 Shared Node Helpers (`director_common`)

The director node delegates common parameter definitions, input validations, performance tuning arguments, and default JSON timeline generation to shared helper routines housed in the director common module. These helpers standardize inputs across both the main director and alternative timeline nodes, handling execution interruption states (`ExecutionBlocker`) and final output formatting.

For implementation details on `timeline_required_inputs`, performance inputs, default timeline schemas, and plan preparation, see [Shared Node Helpers (director_common)](#2.2).

**Sources:** `nodes/director.py:8-13`

---

## 2.3 Extension Packer Nodes

Modifications and second-pass operations are decoupled from the primary director node through specialized packer nodes. These include `MiniMaxH3DirectorSelfLift`, `MiniMaxH3DirectorSemanticBridge`, `MiniMaxH3DirectorRefine`, `MiniMaxH3DirectorFaceRefine`, and external group builders (`MiniMaxH3DirectorGroupImageToVideo`, `MiniMaxH3DirectorGroupReferenceToVideo`, `MiniMaxH3DirectorGroupsCombine`) [`__init__.py:12-20`][]. Each node packages parameters into a standardized dictionary payload (`pack`) that is unpacked during segment execution.

```mermaid
graph TD
    sub:Bridge["MiniMaxH3DirectorSemanticBridge"] -->|MMX_DIR_SEMANTIC_BRIDGE| node:Dir[MiniMaxH3Director]
    sub:Lift["MiniMaxH3DirectorSelfLift"] -->|MMX_DIR_SELFLIFT| node:Dir
    sub:Refine["MiniMaxH3DirectorRefine"] -->|MMX_DIR_REFINE| node:Dir
    sub:Face["MiniMaxH3DirectorFaceRefine"] -->|MMX_DIR_FACE_REFINE| node:Dir
    sub:Groups["MiniMaxH3DirectorGroupsCombine"] -->|MMX_DIR_GROUP| node:Dir

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2.2: Mapping of natural language auxiliary node concepts to Python class entities.*

For detailed descriptions of pack payloads, widget configurations, and wiring logic, see [Extension Packer Nodes](#2.3).

**Sources:** `__init__.py:12-20`, `nodes/director.py:93-142`

---

# Page: MiniMaxH3Director Node

# MiniMaxH3Director Node

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- nodes/director.py

</details>



## Purpose and Scope

The `MiniMaxH3Director` node (`[nodes/director.py:47-48]()`) serves as the primary orchestration hub for the ComfyUI_MiniMaxH3_Director extension. It exposes the timeline UI canvas data, model weights (`model`, `video_vae`, `audio_vae`, `clip`), task configuration parameters, and optional modifier nodes (`semantic_bridge`, `selflift`, `refine`, `face_refine`, and external group inputs) to the core execution engine. 

This page details the input schema (`INPUT_TYPES`), caching behavior (`IS_CHANGED`), validation hooks (`VALIDATE_INPUTS`), execution lifecycle (`execute()`), and output finalization mechanisms.

Sources: `[nodes/director.py:47-48]()`

---

## Node Input Schema (`INPUT_TYPES`)

The node defines a comprehensive set of required and optional inputs via its class method `INPUT_TYPES()` (`[nodes/director.py:50-52]()`). 

### Required Inputs
* **`model`**: MiniMax H3 UNET (`MODEL`) (`[nodes/director.py:54-57]()`).
* **`video_vae`**: MiniMax H3 video VAE (`VAE`) (`[nodes/director.py:58-61]()`).
* **`audio_vae`**: MiniMax H3 audio VAE (`VAE`) (`[nodes/director.py:62-65]()`), mandatory for `r2v`, `v2v`, and `rv2v` task types.
* **`clip`**: Qwen3VL CLIP loader (`CLIP`) (`[nodes/director.py:66-69]()`).
* **`task_type`**: Selected generation mode (e.g., `t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`) provided by `director_timeline_required_inputs()` (`[nodes/director.py:20-23]`).
* **`global_prompt`**: Default user prompt string (`STRING`) initialized with cinematic defaults (`[nodes/director.py:25-31]()`).
* **`total_frames`**: Total frame count at 24 fps, snapped to the MiniMax 17k+5 grid (`INT`) (`[nodes/director.py:33-37]()`).

### Optional Inputs
* **`i2v_groups` / `r2v_groups`**: External group wiring (`MMX_DIR_GROUP`) that bypasses UI timeline cards when connected (`[nodes/director.py:73-92]()`).
* **`semantic_bridge`**: Student-MLP token rewrite adapter (`MMX_DIR_SEMANTIC_BRIDGE`) (`[nodes/director.py:93-103]()`).
* **`selflift`**: Progressive 3D lift sampling container (`MMX_DIR_SELFLIFT`) (`[nodes/director.py:104-116]()`).
* **`refine`**: Second-pass refinement and upscale configuration (`MMX_DIR_REFINE`) (`[nodes/director.py:117-129]()`).
* **`face_refine`**: Post-processing face tracking, crop-sampling, and seam-fade stitching (`MMX_DIR_FACE_REFINE`) (`[nodes/director.py:130-142]()`).
* **`steps`, `sampler`, `scheduler`**: Standard sampling hyper-parameters (`[nodes/director.py:144-163]()`).

Sources: `[nodes/director.py:20-163]()`

---

## Execution Lifecycle and Data Flow

When executed by the ComfyUI backend, `MiniMaxH3Director` coordinates plan creation and delegates execution to downstream modules.

```mermaid
graph TD
    UI["ComfyUI Timeline Widget JSON"] --> Prep["prepare_director_plan"]
    Prep --> Plan["DirectorPlan Object"]
    Plan --> Core["execute_director_plan_core"]
    Core --> Final["finalize_director_outputs"]
    Final --> Out["ComfyUI Output Tensors"]

    sub-graph Code_Entities
        Prep -.-> C1["nodes/director_common.py"]
        Core -.-> C2["director/executor_core.py"]
        Final -.-> C3["nodes/director_common.py"]
    end
```
Sources: `[nodes/director.py:7-13]`, `[nodes/director.py:47-163]()`

---

## Lifecycle Methods and Plan Integration

The execution pipeline relies on helper functions imported from `director_common` and `executor_core`:

1. **Plan Preparation (`prepare_director_plan`)**: Translates raw widget data (such as `timeline_data` strings containing segment definitions, edits, and keyframe mappings) into a structured `DirectorPlan` instance.
2. **Core Execution (`execute_director_plan_core`)**: Iterates through each `SegmentPlan`, handles reference assets, performs conditional encoding, executes sampling steps, manages VRAM releases, and coordinates progressive caching.
3. **Output Finalization (`finalize_director_outputs`)**: Packages generated video frames, pre-refine intermediate tensors, face-refine outputs, and audio streams into the expected return dictionary structure.

Sources: `[nodes/director.py:7-13]()`

---

# Page: Shared Node Helpers (director_common)

# Shared Node Helpers (director_common)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- nodes/director_common.py

</details>



## Purpose and Scope

The `nodes/director_common.py` module encapsulates shared configuration builders, input declarations, and execution orchestration helpers utilized across ComfyUI MiniMax H3 Director nodes [nodes/director_common.py:1-28](). It standardizes timeline initialization parameters, performance optimization flags, VRAM management toggles, default timeline JSON schemas, and execution blocker handling.

Sources: `nodes/director_common.py:1-28`

---

## Timeline and Performance Input Definitions

Director nodes rely on standardized input factories to declare ComfyUI widget schemas. The function `timeline_required_inputs()` returns a dictionary containing global prompt settings, task types, sampling configurations (CFG, seed, frame rate), canvas resolutions (`width`, `height`, `ref_max_size`), total frames, and the raw `timeline_data` JSON string [nodes/director_common.py:29-77]().

Performance-tuning widgets are supplied by `director_perf_inputs()`. These include options for mid-execution VRAM cleanup (`clear_vram_between_segments`, `clear_vram_before_refine`, `clear_vram_before_face_refine`), pixel frame caching codecs (`cache_frames_codec` supporting `raw` and `ffv1`), auxiliary output toggles (`export_source_images`, `export_pre_face_refine`), and scoped cache directories via `cache_name` [nodes/director_common.py:80-164]().

```mermaid
graph TD
  A["MiniMaxH3DirectorNode"] --> B["timeline_required_inputs"]
  A --> C["director_perf_inputs"]
  B --> D["task_type"]
  B --> E["timeline_data"]
  C --> F["clear_vram_between_segments"]
  C --> G["cache_frames_codec"]
  C --> H["cache_name"]
```
*Diagram 1: Input schema composition mapping Director nodes to `timeline_required_inputs` and `director_perf_inputs` helpers.*

Sources: `nodes/director_common.py:29-164`

---

## Default Timeline JSON Generation

To bootstrap empty or uninitialized director UI widgets, `default_timeline_json()` constructs a version 4 timeline payload [nodes/director_common.py:167-202](). It serializes structural metadata including frame counts, frame rates, aspect dimensions, output configurations (`audioMode`, `exportMode`), and empty collections for video clips and video frame tracking [nodes/director_common.py:167-202]().

```mermaid
graph LR
  A["default_timeline_json"] --> B["Version4Payload"]
  B --> C["EditModeGlobal"]
  B --> D["OutputConfig"]
  B --> E["VideoClipsEmpty"]
```
*Diagram 2: Data structure hierarchy created by `default_timeline_json`.*

Sources: `nodes/director_common.py:167-202`

---

## Plan Preparation, ExecutionBlocker, and Output Finalization

During execution, `director_common` interfaces between the raw ComfyUI graph inputs and the internal planning engine [nodes/director_common.py:1-28](). 

1. **Plan Preparation**: Timeline JSON strings and global configuration parameters are passed to plan builders (such as `build_director_plan()`) to construct typed `DirectorPlan` and `SegmentPlan` instances [nodes/director_common.py:19-21]().
2. **ExecutionBlocker Handling**: If timeline validation fails, required segments are missing, or configurations are invalid, helper routines intercept execution and return an `ExecutionBlocker` instance from `comfy_execution.graph_utils`, halting downstream node execution safely [nodes/director_common.py:9-10]().
3. **Output Finalization**: Completed segments, decoded video frames, and generated audio assets are aggregated, padded or trimmed using `pad_or_trim_frames()`, and packaged via `build_director_audio_outputs()` and `released_output_slots()` [nodes/director_common.py:11-20]().

Sources: `nodes/director_common.py:1-28`

---

# Page: Extension Packer Nodes

# Extension Packer Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/refine_pack.py
- nodes/director_face_refine.py
- nodes/director_groups.py
- nodes/director_refine.py
- nodes/director_selflift.py
- nodes/director_semantic_bridge.py

</details>



### Purpose and Scope
This page details the technical implementation, payload data structures, and pipeline wiring of the extension packer nodes in `ComfyUI_MiniMaxH3_Director`. Packer nodes act as modular configuration conduits in ComfyUI, transforming widget values from auxiliary UI nodes into typed dictionary payloads (`MMX_DIR_*`). These payloads are consumed by the primary director node (`MiniMaxH3Director`) and compiled into segment execution plans.

---

### 1. Architecture of Packer Nodes and Payloads

Packer nodes do not execute sampling or model inference themselves; instead, they encapsulate configurations for specialized sub-pipelines—such as second-pass refinement, progressive sampling, token rewriting, face patching, and multi-shot grouping—into standardized dictionaries (`pack_*`).

```mermaid
graph TD
    UserUI[""ComfyUI Frontend UI""] --> NodeRefine[""MiniMaxH3DirectorRefine (nodes/director_refine.py)""]
    UserUI --> NodeSelfLift[""MiniMaxH3DirectorSelfLift (nodes/director_selflift.py)""]
    UserUI --> NodeBridge[""MiniMaxH3DirectorSemanticBridge (nodes/director_semantic_bridge.py)""]
    UserUI --> NodeFace[""MiniMaxH3DirectorFaceRefine (nodes/director_face_refine.py)""]
    UserUI --> NodeGroup[""MiniMaxH3DirectorGroupImageToVideo (nodes/director_groups.py)""]

    NodeRefine --> PackRefine[""pack_refine (director/refine_pack.py)""]
    NodeSelfLift --> PackSelfLift[""pack_selflift (director/selflift/pack.py)""]
    NodeBridge --> PackBridge[""pack_semantic_bridge (director/semantic_bridge.py)""]
    NodeFace --> PackFace[""pack_face_refine (director/face_refine/pack.py)""]
    NodeGroup --> PackGroup[""pack_i2v_group / pack_r2v_group (director/external_groups.py)""]

    PackRefine --> Director[""MiniMaxH3Director (nodes/director.py)""]
    PackSelfLift --> Director
    PackBridge --> Director
    PackFace --> Director
    PackGroup --> Director

    subgraph "Code Entity Space"
        NodeRefine
        PackRefine
        Director
    end
```
*Sources: [nodes/director_refine.py:25-179](), [director/refine_pack.py:1-199](), [nodes/director_groups.py:131-209](), [nodes/director_semantic_bridge.py:15-88](), [nodes/director_face_refine.py:23-187](), [nodes/director_selflift.py:23-182]()*

---

### 2. Refine and Upscale Node (`MiniMaxH3DirectorRefine`)

The `MiniMaxH3DirectorRefine` class [nodes/director_refine.py:25-33]() wraps second-pass refinement and scaling behaviors. It exposes inputs for refinement modes, upscale methodologies, latent upscaler models, sigma schedules, and seed control [nodes/director_refine.py:35-179]().

```markdown
| Mode | Description | Key Parameters |
| :--- | :--- | :--- |
| `refine` | Same-resolution second pass (precision enhancement) | `sampler`, `passes`, `seed_mode` |
| `upscale` | Enlarge to target canvas then second-pass | `upscale_method`, `megapixels`, `upscale_model` |
| `latent_upscale` | H3 latent enlarge only, bypasses second-pass sampling | `latent_upscale_model` |
```

The underlying packer function `pack_refine` [director/refine_pack.py:1-199]() parses tensor sigmas via `parse_refine_sigmas` [director/refine_pack.py:45-79]() and resolves 3D latent upscale weights using `resolve_latent_upscale_ref` [director/refine_pack.py:107-123]().

Sources: [nodes/director_refine.py:25-179](), [director/refine_pack.py:1-199]()

---

### 3. SelfLift Progressive Sampling Node (`MiniMaxH3DirectorSelfLift`)

The `MiniMaxH3DirectorSelfLift` class [nodes/director_selflift.py:23-33]() handles progressive first-pass sampling configurations. When wired, it splits segment sampling into a low-resolution prefix, a 3D latent lift stage, and a high-resolution tail.

* **Split Modes**: Supports `highres_steps` (tail-budgeted steps) and `transition_step` (explicit prefix step count $k$) [nodes/director_selflift.py:42-69]().
* **Scaling & Lift**: Manages `lowres_scale` multipliers, 3D latent upscale weights (`latent_upscale_model`), and pixel-anchor mixing parameters (`rho`, `w_min`, `w_max`) [nodes/director_selflift.py:70-156]().
* **Carry Control**: Enables `native_low_carry` to pass low-resolution trailing context across segment boundaries [nodes/director_selflift.py:93-103]().

Sources: [nodes/director_selflift.py:23-182]()

---

### 4. Semantic Bridge Node (`MiniMaxH3DirectorSemanticBridge`)

The `MiniMaxH3DirectorSemanticBridge` class [nodes/director_semantic_bridge.py:15-25]() provides student-MLP conditioning rewrites.

* **Payload Construction**: The `pack` method invokes `pack_semantic_bridge` to package the adapter filename, residual mixing factor `alpha`, and `magnitude_match` boolean flags [nodes/director_semantic_bridge.py:80-88]().
* **Pipeline Action**: During execution, the director passes official conditioning token tensors through the RMS-norm and MLP layers (`5120→512→512→5120`), blending them via residual scaling $C = H + \alpha(S' - H)$ [nodes/director_semantic_bridge.py:15-25]().

Sources: [nodes/director_semantic_bridge.py:15-88]()

---

### 5. Face Refine Node (`MiniMaxH3DirectorFaceRefine`)

The `MiniMaxH3DirectorFaceRefine` class [nodes/director_face_refine.py:23-29]() provisions bounding-box tracking and crop re-sampling parameters.

* **Detection & Cropping**: Configures Ultralytics YOLO models (`detector`), confidence thresholds, and `crop_factor` multipliers [nodes/director_face_refine.py:32-65]().
* **Canvas and Sampling**: Specifies `canvas_width`, `canvas_height`, `canvas_mode`, re-sampling `denoise`, `steps`, and schedule configuration [nodes/director_face_refine.py:66-140]().
* **Stitching**: Controls blending parameters including `paste_region`, `mask_dilation`, `feather` radius, and color matching [nodes/director_face_refine.py:149-186]().

Sources: [nodes/director_face_refine.py:23-187]()

---

### 6. Group Nodes and Batch Combination

Image-to-Video (`MiniMaxH3DirectorGroupImageToVideo`) and Reference-to-Video (`MiniMaxH3DirectorGroupReferenceToVideo`) nodes encapsulate multi-segment definitions [nodes/director_groups.py:131-209]().

```mermaid
graph TD
    GroupI2V[""MiniMaxH3DirectorGroupImageToVideo (nodes/director_groups.py)""] --> PackI2V[""pack_i2v_group""]
    GroupR2V[""MiniMaxH3DirectorGroupReferenceToVideo (nodes/director_groups.py)""] --> PackR2V[""pack_r2v_group""]
    
    PackI2V --> Combine[""_combine_groups (nodes/director_groups.py)""]
    PackR2V --> Combine
    
    Combine --> DirectorInput[""Director Input Ports""]

    subgraph "Code Entity Space"
        GroupI2V
        GroupR2V
        Combine
    end
```
*Sources: [nodes/director_groups.py:67-200]()*

* **Group Normalization**: `_autogrow_to_index_map` parses dynamic autogrow input slots (`ref_image_0`, `ref_video_0`, etc.) into index-keyed dictionaries [nodes/director_groups.py:67-85]().
* **Family Validation**: `_combine_groups` enforces uniform grouping families, raising exceptions if Image-to-Video and Reference-to-Video lists are intermixed improperly [nodes/director_groups.py:172-200]().

Sources: [nodes/director_groups.py:1-209]()

---

# Page: Planning and Timeline Model

# Planning and Timeline Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/plan.py

</details>



The Planning and Timeline Model is responsible for transforming raw JSON timeline data originating from the ComfyUI frontend web UI into a structured, strongly-typed execution plan (`DirectorPlan`) used by the execution engine [director/plan.py:1-14](). 

---

## 1. High-Level Architecture: UI to Typed Plan

When a user manipulates segments, keyframes, prompts, or reference media in the frontend timeline editor, the configuration is serialized into a timeline JSON structure. The backend entry point `director/plan.py` reads this JSON payload, validates settings, resolves reference images, audio clips, and video clips, and instantiates typed Python data structures (`DirectorPlan`, `SegmentPlan`, `SegmentRef`, `SegmentRefAudio`, `SegmentRefVideo`) [director/plan.py:1-204]().

```mermaid
graph TD
  A["Frontend Timeline UI"] -->|JSON Payload| B["director/plan.py: build_director_plan"]
  B --> C["Typed DirectorPlan"]
  C --> D["Executor Core Loop"]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style B fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Timeline JSON to DirectorPlan pipeline.*
Sources: `director/plan.py:1-204`

---

## 2. DirectorPlan and SegmentPlan

For full technical details, see [DirectorPlan and SegmentPlan](#3.1).

The core planning module `director/plan.py` handles parsing of segment ranges, edit modes (such as guide vs. guide+redraw), reference image/audio/video mappings, run selections, and export clipping windows. It exposes helper utilities like `normalize_ref_image_size` and `resolve_ref_image_size` to handle dimension constraints (match vs max, long-edge presets) across frames [director/plan.py:86-173]().

```mermaid
graph TD
  sub-title["Timeline JSON Translation"]
  JSON["Timeline JSON Data"] -->|"director/plan.py: build_director_plan"| DP["DirectorPlan"]
  DP --> SP["SegmentPlan List"]
  SP --> SR["SegmentRef / SegmentRefAudio / SegmentRefVideo"]

  style JSON fill:#fff,stroke:#333,stroke-width:2px
  style DP fill:#fff,stroke:#333,stroke-width:2px
  style SP fill:#fff,stroke:#333,stroke-width:2px
  style SR fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Mapping natural timeline parameters to code entities in `director/plan.py`.*
Sources: `director/plan.py:1-204`

Sources: `director/plan.py:1-204`

---

## 3. Alternate Timeline Builders (fl2v, gen, external groups)

For full technical details, see [Alternate Timeline Builders (fl2v, gen, external groups)](#3.2).

In addition to standard multi-segment video timelines, the plugin supports alternate timeline structures:
- **`fl2v_timeline.py`**: Manages Frame-Latent-to-Video (FL2V) shot timelines, mapping start and end slots, drag-and-drop shot sequencing, and flattening shots into segments and keyframes [director/plan.py:35-39]().
- **`gen_timeline.py`**: Handles batch and generative multi-prompt timelines (`build_gen_director_plan`, `is_gen_timeline`), allowing rapid text-to-video prompt matrix evaluation [director/plan.py:35-39]().
- **External Graph-Wired Groups**: Integrates external graph-wired image-to-video (i2v) and reference-to-video (r2v) node groups directly into the execution flow.

Sources: `director/plan.py:35-39`

---

## 4. Director Pack Import/Export

For full technical details, see [Director Pack Import/Export](#3.3).

The director pack subsystem standardizes project sharing via self-contained archive bundles (`*.mmxpack.zip`). 
- **Backend (`pack.py`)**: Assembles shared parameters (`shared_params`), asset groups (`asset_groups`), and source video clips into a portable archive layout.
- **Frontend (`minimax_pack.js`)**: Provides UI controls for packing, unpacking, previewing, and restoring complete timeline states inside ComfyUI.

Sources: `director/plan.py:1-204`

---

# Page: DirectorPlan and SegmentPlan

# DirectorPlan and SegmentPlan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/frame_align.py
- director/plan.py

</details>



## Purpose and Scope

This page documents the planning subsystem of the ComfyUI MiniMax H3 Director extension. Specifically, it covers how raw timeline JSON data from the frontend UI is ingested and parsed by `director/plan.py` into typed Python data structures, including `DirectorPlan`, individual segment ranges, edit modes, reference assets (`SegmentRef`, `SegmentRefAudio`, `SegmentRefVideo`), run selection flags, export clipping bounds, and plan summary generation (`plan_summary`).

Sources: `[director/plan.py:1-204]`, `[director/frame_align.py:1-29]`

---

## 1. Timeline Parsing and Plan Construction

The primary entry point for converting timeline payloads into execution objects is `build_director_plan`. It ingests the raw dictionary timeline configuration provided by the ComfyUI node widget and extracts global outputs, frame rates, resolution constraints, and individual segment definitions.

The system normalizes reference image sizing using utility functions like `normalize_ref_image_size` and `official_ref_image_size`, ensuring that strict dimension requirements (such as 1024, 1280, 1536, or `max` / `match`) align with the underlying MiniMax H3 constraints. Reference images are cached using an LRU mechanism (`_REF_IMAGE_CACHE`) to avoid redundant disk reads across repeated execution cycles.

### Diagram: Timeline Parsing Flow to Code Entities

```mermaid
graph TD
    UI["TimelineJSONWidget"] -->|Raw JSON dict| BDP["build_director_plan"]
    BDP -->|Extract settings| RRS["resolve_ref_image_size"]
    RRS -->|Normalize dimensions| NORM["normalize_ref_image_size"]
    BDP -->|Parse tracks| SEG["SegmentPlan Data Structures"]
    SEG -->|Cache lookup| RIC["_ref_image_cache_get / _ref_image_cache_put"]
    RIC -->|Return Tensor| DP["DirectorPlan Execution Model"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[director/plan.py:1-174]`

---

## 2. Segment Ranges, Edit Modes, and Run Selection

Each segment within a timeline represents a distinct operational range characterized by start frames, end frames, and specific task keys (e.g., `t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`). 

- **Segment Ranges**: Frames are strictly aligned to the MiniMax H3 frame grid using `minimax_align_frame_count` from `director/frame_align.py`, ensuring frame counts conform to the $17k + 5$ rule.
- **Edit Modes**: Segments specify how content transitions or persists across boundaries, integrating with continuity parameters (such as `DEFAULT_CONTINUITY_OVERLAP`).
- **Run Selection**: The planning layer evaluates run-selection metadata, allowing users to execute individual selected segments or skip muted/deselected timeline blocks during batch generation.

### Diagram: Segment Resolution Pipeline

```mermaid
graph TD
    JSON["Timeline JSON Segments"] -->|Parse Frame Bounds| MAF["minimax_align_frame_count"]
    MAF -->|Validate Frame Grid (17k+5)| PTR["pad_or_trim_frames"]
    PTR -->|Apply Task Spec| TSK["resolve_task_key / get_task_prompt_spec"]
    TSK -->|Build Segment Plan| SP["Segment Object Collection"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[director/plan.py:1-204]`, `[director/frame_align.py:1-29]`

---

## 3. Reference Assets (`SegmentRef`, `SegmentRefAudio`, `SegmentRefVideo`)

Timeline segments frequently incorporate multiple reference modalities. The planning module defines specific dataclasses to encapsulate these assets:

- `SegmentRef`: Holds reference images tied to a specific index, maintaining tensors and original image file paths `[director/plan.py:175-181]()`.
- `SegmentRefAudio`: Represents standalone reference audio files mapped to MiniMax prompt tokens like `<Audio N>` `[director/plan.py:183-191]()`.
- `SegmentRefVideo`: Manages reference video clips and associated metadata for video-to-video or reference-video workflows `[director/plan.py:193-200]()`.

Caching and validation routines ensure that unchanged reference images utilize `_ref_image_cache_key` to monitor file modification times (`st_mtime_ns`) and sizes, preventing redundant tensor allocation.

Sources: `[director/plan.py:45-200]`

---

## 4. Export Clipping and Plan Summary (`plan_summary`)

Once all segments, reference assets, and global parameters are compiled into a `DirectorPlan`, the planner constructs an execution summary (`plan_summary`). 

- **Export Clipping**: The plan evaluates timeline bounds and trim settings to establish precise start and end markers for final video encoding and audio muxing.
- **Plan Summary**: Generates structured log payloads summarizing total frame counts, active reference counts, segment task types, and memory optimization flags. This summary is returned alongside the plan to inform downstream execution logging and UI progress updates.

Sources: `[director/plan.py:1-204]`

---

# Page: Alternate Timeline Builders (fl2v, gen, external groups)

# Alternate Timeline Builders (fl2v, gen, external groups)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/external_groups.py
- director/fl2v_timeline.py
- director/gen_timeline.py
- director/pack.py

</details>



## Purpose and Scope
This page details the implementation of alternate timeline construction modules in ComfyUI_MiniMaxH3-Director. Beyond the default sequential video timeline mode, the system supports first/last-frame shot workbenches (`fl2v_timeline.py`), generative/batch prompt panels (`gen_timeline.py`), and graph-wired external multi-group nodes (`external_groups.py`). These modules normalize disparate input topologies into standard `DirectorPlan` segments.

Sources: `director/fl2v_timeline.py:1-12`, `director/gen_timeline.py:1-5`, `director/external_groups.py:1-5`

---

## 1. FL2V Shot Timelines (`fl2v_timeline.py`)

First/last-frame (`fl2v`) timelines organize inputs around discrete shots where each shot may define a `startImage`, an `endImage`, or both, alongside text prompts. When explicit `shots[]` arrays are absent, legacy flat keyframes are expanded.

The core normalization logic is handled by `_normalize_shots()`, which calculates frame allocations using MiniMax timing formulas and sanitizes prompt tags [director/fl2v_timeline.py:63-127]. Frame counts are derived via `_duration_to_minimax_frames()`, which enforces a minimum frame count and aligns lengths to official grid constraints [director/fl2v_timeline.py:34-41]. Legacy hard-lock prompt wrappers are stripped via `_strip_fl2v_wraps()` to prevent redundant prompt stacking across re-runs [director/fl2v_timeline.py:175-192].

```mermaid
graph TD
    A["UIFl2vWorkbench"] -->|"shots[] Array"| B["_normalize_shots"]
    B --> C["_duration_to_minimax_frames"]
    C --> D["_strip_fl2v_wraps"]
    D --> E["DirectorPlanSegment"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for FL2V timeline compilation.*

Sources: `director/fl2v_timeline.py:34-41`, `director/fl2v_timeline.py:63-127`, `director/fl2v_timeline.py:175-192`

---

## 2. Generative and Batch Timelines (`gen_timeline.py`)

The module `gen_timeline.py` handles non-video timeline modes including `gen_blank`, `gen_image`, `prompt_batch`, and `image_batch` [director/gen_timeline.py:38-55]. Task keys are filtered via lookup sets such as `GEN_BLANK_KEYS`, `GEN_IMAGE_KEYS`, and `MIXED_SEGMENT_KEYS` [director/gen_timeline.py:21-28].

Segment boundaries and frame intervals are established via `_gen_segment_ranges()`, which iterates through raw segment records and computes segment durations using `_segment_frame_count()` [director/gen_timeline.py:82-124]. Image generation references (`genImage`) are resolved via `_resolve_gen_image_ref()` depending on whether the edit mode is set to global or segment-level scope [director/gen_timeline.py:126-145].

```mermaid
graph TD
    A["GenTimelineUI"] -->|"timelineMode"| B["is_gen_timeline"]
    B --> C["_gen_segment_ranges"]
    C --> D["_segment_frame_count"]
    D --> E["_resolve_gen_image_ref"]
    E --> F["DirectorPlanSegment"]
```
*Figure 2: Natural Language Space to Code Entity Space mapping for generative and batch timeline construction.*

Sources: `director/gen_timeline.py:21-55`, `director/gen_timeline.py:82-145`

---

## 3. External Graph-Wired Groups (`external_groups.py`)

External packer nodes output `MMX_DIR_GROUPS` lists that override UI-defined timeline media and prompts at execution time with external priority [director/external_groups.py:1-38]. 

To track changes in graph-wired inputs that cannot be inferred solely from widget values, a change-detection witness token (`EXTERNAL_WITNESS_KEY`) is embedded into `timeline_data` [director/external_groups.py:39-63]. The witness structure is normalized via `normalize_external_witness()` and records are stamped using `stamp_execute_group_records()` [director/external_groups.py:108-133, director/external_groups.py:165-183]. Prompt content is fingerprinted using a UTF-16 FNV-1a hash implementation in `_digest32()` and `witness_prompt_digest()` [director/external_groups.py:66-89].

Sources: `director/external_groups.py:1-38`, `director/external_groups.py:39-89`, `director/external_groups.py:108-133`, `director/external_groups.py:165-183`

---

# Page: Director Pack Import/Export

# Director Pack Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/fl2v_timeline.py
- director/pack.py
- web/js/minimax_pack.js

</details>



This leaf page details the `*.mmxpack.zip` archive format, directory layouts, and the full implementation of the Director Pack import and export pipeline spanning both the backend module `director/pack.py` and the frontend interface `web/js/minimax_pack.js`.

---

## 1. Archive Format and Directory Layout

The Director Pack uses a compressed zip archive (`*.mmxpack.zip`) to bundle a project's timeline parameters, global sampling settings, and all associated media assets (images, videos, audio clips, and reference files). To ensure cross-platform compatibility and prevent corruption across Windows, Linux, and macOS environments, the archive strictly mandates ASCII-only paths that mirror the English UI layout [director/pack.py:3-5]().

### Archive Structure

| Directory / Prefix | Description | Key File Patterns |
| :--- | :--- | :--- |
| `shared_params/` | Global timeline settings, task type, and shared execution configurations. | `timeline.json`, `widgets.json` |
| `asset_groups/` | Segment-specific or group-specific asset folders containing referenced media. | `Picture1..9.*`, `Video1..3.*`, `Audio1..3.*` |
| `source_video/` | Input source videos for video-to-video, shot detection, or reference tasks. | `start.*`, `end.*`, media files |
| `extra/` | Optional metadata, custom LoRA configurations, or preview artifacts. | `*.json`, `loras.json` |

### Supported Media Extensions
The backend enforces explicit file extension checks to reject unauthorized or unsafe binary payload types:
* **Images**: `.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.gif`, `.tif`, `.tiff` [director/pack.py:43]()
* **Videos**: `.mp4`, `.mov`, `.webm`, `.mkv`, `.avi`, `.m4v`, `.mpg`, `.mpeg`, `.mts`, `.ts` [director/pack.py:44]()
* **Audio**: `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`, `.aac`, `.wma` [director/pack.py:45]()

Sources: `[director/pack.py:1-60]()`, `[web/js/minimax_pack.js:1-25]()`

---

## 2. Backend Pack Implementation (`director/pack.py`)

The backend module `director/pack.py` handles parsing incoming zip archives, validating asset paths, performing dry-run size calculations, generating zipped exports with TTL-based temporary file cleanups, and processing chunked file uploads.

### Key Backend Functions

```python
# Core functions defined in director/pack.py
def _pack_export_root() -> Path: ...
def _purge_pack_exports(*, keep: str | None = None) -> None: ...
def resolve_media_path(rel: str, *, subfolder: str = "", type_name: str = "input") -> Path | None: ...
async def _send_zip_file(request, path: Path, download_name: str, extra_headers: dict[str, str] | None = None, *, unlink_after: bool = False): ...
```
*(See `[director/pack.py:63-145]()` for implementation details of export root management, stream chunking, and HTTP response handling).*

### Data Flow Diagram: Backend Pack Processing

```mermaid
graph TD
    ClientReq["Client HTTP Request"] -->|"/minimax/director/export_pack"| ExportRoute["Export Route Handler"]
    ClientReq -->|"/minimax/director/import_pack"| ImportRoute["Import Route Handler"]
    
    ExportRoute --> CheckDryRun{{"Dry Run?"}}
    CheckDryRun -->|Yes| CalcBytes["Calculate Total Payload Size"]
    CheckDryRun -->|No| BuildZip["Assemble zip & write to _pack_export_root()"]
    BuildZip --> StreamZip["_send_zip_file() StreamResponse"]
    
    ImportRoute --> CheckSize{{"File Size <= CHUNK_SOFT_LIMIT?"}}
    CheckSize -->|Yes| ParseDirect["Extract & Parse JSON/Assets Directly"]
    CheckSize -->|No| ChunkUpload["Handle via /minimax/director/upload_chunk"]
    ChunkUpload --> Reassemble["Reassemble & Unpack Archive"]
    
    subD["Code Entity Space"]
    ExportRoute -.->|calls| CalcBytes
    ExportRoute -.->|calls| BuildZip
    BuildZip -.->|calls| StreamZip
    ImportRoute -.->|calls| ParseDirect
    ImportRoute -.->|calls| ChunkUpload
```
Sources: `[director/pack.py:63-211]()`

---

## 3. Frontend Pack UI (`web/js/minimax_pack.js`)

The frontend module `web/js/minimax_pack.js` exposes UI triggers for exporting project packs, picking local archives, and streaming large `.mmxpack.zip` files using chunked multipart uploads to avoid browser memory limits.

### Widget Collection & Chunked Uploads

The frontend collects global sampling configuration widgets (such as steps, samplers, schedulers, CFG, video/audio shifts, and seeds) alongside the active task type using `collectPackWidgets()` [web/js/minimax_pack.js:12-21]().

```javascript
// Example snippet from web/js/minimax_pack.js for chunked upload
async function uploadZipChunked(file, onProgress) {
    const filename = safeUploadFilename(file?.name || "pack.mmxpack.zip", "application/zip");
    const zipName = filename.toLowerCase().endsWith(".zip") ? filename : `${filename}.zip`;
    const uploadId = crypto.randomUUID();
    const totalChunks = Math.ceil(file.size / CHUNK_SIZE);
    for (let i = 0; i < totalChunks; i++) {
        const start = i * CHUNK_SIZE;
        const end = Math.min(start + CHUNK_SIZE, file.size);
        const body = new FormData();
        body.append("upload_id", uploadId);
        body.append("chunk_index", String(i));
        body.append("total_chunks", String(totalChunks));
        body.append("filename", zipName);
        body.append("chunk", file.slice(start, end), `${zipName}.part`);
        const resp = await api.fetchApi("/minimax/director/upload_chunk", { method: "POST", body });
        if (!resp.ok) {
            const text = await resp.text();
            throw new Error(text || t("upload.chunkFailed", { status: resp.status }));
        }
        onProgress?.((i + 1) / totalChunks);
        const data = await resp.json();
        if (data.name) return data;
    }
    throw new Error(t("upload.chunkIncomplete"));
}
```
*(Cited from `[web/js/minimax_pack.js:91-115]()`)*

### Data Flow Diagram: Frontend Pack Workflow

```mermaid
graph TD
    UserAction["User Clicks Export / Import"] -->|exportDirectorPack| GatherWidgets["collectPackWidgets(editor)"]
    GatherWidgets --> PostPreview["POST /minimax/director/export_pack (dryRun: true)"]
    PostPreview --> SizeCheck{{"totalBytes > LARGE_PACK_BYTES?"}}
    SizeCheck -->|Yes| PromptConfirm["packConfirm() Dialog"]
    SizeCheck -->|No| FetchZip["POST /minimax/director/export_pack (Full Zip)"]
    PromptConfirm -->|Confirmed| FetchZip
    FetchZip --> DownloadBlob["downloadBlob(blob, downloadName)"]
    
    UserAction -->|importDirectorPack| PickFile["pickZipFile() File Input"]
    PickFile --> SizeCheckImport{{"file.size <= CHUNK_SOFT_LIMIT?"}}
    SizeCheckImport -->|Yes| DirectPost["POST /minimax/director/import_pack"]
    SizeCheckImport -->|No| ChunkLoop["uploadZipChunked(file, onProgress)"]
    ChunkLoop --> ChunkAPI["POST /minimax/director/upload_chunk"]
    
    subUI["Code Entity Space"]
    GatherWidgets -.->|uses| CollectNames["PACK_WIDGET_NAMES"]
    ChunkLoop -.->|calls| ChunkAPI
    DownloadBlob -.->|invokes| BrowserAPI["URL.createObjectURL"]
```
Sources: `[web/js/minimax_pack.js:1-180]()`

---

# Page: Execution Engine

# Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/executor_core.py

</details>



The execution engine is responsible for driving multi-segment video generation plans through ComfyUI's core sampling and VAE pipelines [director/executor_core.py:1-2]. It manages the lifecycle of each segment, orchestrating input preparation, motion context injection, conditioning, sampling stages, disk caching, VRAM cleanup, and progressive exports [director/executor_core.py:106-215]. 

This page serves as a high-level parent overview of the execution subsystem. Detailed technical breakdowns for each module are maintained in their respective child pages.

```mermaid
graph TD
    sub-topic1["Executor Core Loop"] -->|Invokes| sub-topic2["Conditioning and Sampling"]
    sub-topic1 -->|Injects| sub-topic3["Segment Continuity & Motion Context"]
    sub-topic1 -->|Triggers| sub-topic4["SelfLift Progressive Sampling"]
    sub-topic1 -->|Passes To| sub-topic5["Refine and Upscale Second Pass"]
    sub-topic1 -->|Applies| sub-topic6["Face Refine"]
    sub-topic1 -->|Rewrites Tokens| sub-topic7["Semantic Bridge"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: High-Level Execution Engine Component Relationship.*
Sources: `director/executor_core.py:1-125`

---

## 4.1 Executor Core Loop

The core execution loop is centered around `execute_director_plan_core`, which iterates through each segment in a `DirectorPlan`, constructs segment-specific inputs, executes model inference, decodes latents, aggregates chunks, and releases GPU memory [director/executor_core.py:1-102]. It handles disk caching decisions (`_segment_disk_cache_needed`), tracks progress via callback hooks, and coordinates progressive MP4 export tasks [director/executor_core.py:106-125].

For technical details on per-segment lifecycles, input building, decoding, and VRAM management, see [Executor Core Loop](#4.1).

```mermaid
graph TD
    A["DirectorPlan"] --> B["execute_director_plan_core"]
    B --> C["_segment_disk_cache_needed"]
    C --> D["_build_minimax_inputs"]
    D --> E["sample_single_stage"]
    E --> F["_decode_av_latent"]
    F --> G["cleanup_segment_vram"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Executor Core Loop Code Entity Mapping.*
Sources: `director/executor_core.py:1-125`, `director/executor_core.py:196-215`

Sources: `director/executor_core.py:1-125`

---

## 4.2 Conditioning and Sampling

Text encoding and prompt conditioning are managed via `run_minimax_conditioning`, translating textual prompts and reference tokens into tensors accepted by the UNET [director/executor_core.py:14]. Sampling operations utilize `ShiftedModelCache` and `sample_single_stage` to handle single-stage sampling, sigma shifting, spatial tiled sampling, and latent upscaling [director/executor_core.py:15].

For deep dives into text encoding, MiniMax conditioning parameters, sigma shifts, and tiled spatial sampling, see [Conditioning and Sampling](#4.2).

Sources: `director/executor_core.py:12-15`, `director/core_sampling.py:1-10`

---

## 4.3 Segment Continuity and Motion Context

To prevent visual jarring between sequential segments, the engine implements motion context injection and continuity tracking (`continuity_enabled`) [director/executor_core.py:61-72]. Functions such as `apply_motion_context`, `select_continuity_pin_latent`, and `trim_context_prefix` handle guide vs. guide+redraw modes, latent continuation, and phase-alignment trimming [director/executor_core.py:61-72].

For details on continuity modes, pin windows, and motion context handoffs, see [Segment Continuity and Motion Context](#4.3).

Sources: `director/h3_motion_context.py:61-72`, `director/segment_continuity.py:94-100`

---

## 4.4 SelfLift Progressive Sampling

The `director/selflift/` package handles progressive grid sampling, pack normalization, and carry-state management [director/executor_core.py:16-20]. It coordinates lift stages and sample loops through `sample_selflift_stage`, integrating with frontend selflift widgets to iteratively enhance resolution and temporal consistency [director/executor_core.py:16-20].

For implementation details on grid configurations and carry states, see [SelfLift Progressive Sampling](#4.4).

Sources: `director/executor_core.py:16-20`, `director/selflift/sample.py:1-10`

---

## 4.5 Refine and Upscale Second Pass

Second-pass operations are governed by `refine_sampling.py` and `refine_pack.py` [director/executor_core.py:21-28]. They support multiple execution modes including `refine`, `upscale`, and `latent_upscale`, managing specialized pass counts, seed modes, and upscale methodologies via `apply_segment_refine` [director/executor_core.py:21-28].

For complete parameters on second-pass refine pipelines and upscale modes, see [Refine and Upscale Second Pass](#4.5).

Sources: `director/executor_core.py:21-28`, `director/refine_sampling.py:1-15`

---

## 4.6 Face Refine

The `director/face_refine/` package provides facial tracking, bounding-box crop injection, secondary re-sampling, and seam-fade blending back into the main video frames. This isolates facial regions to suppress artifacts during high-motion shots.

For algorithms related to face tracking, crop stitching, and seam blending, see [Face Refine](#4.6).

Sources: `director/executor_core.py:116`, `director/face_refine/`

---

## 4.7 Semantic Bridge

The Semantic Bridge subsystem utilizes a Student-MLP architecture to rewrite conditioning tokens, apply specialized adapters, and execute alpha/magnitude matching [director/executor_core.py]. It bridges external semantic spaces with MiniMax H3's internal token representations across backend runners, custom nodes, and UI widgets.

For technical descriptions of token rewriting and adapter weights, see [Semantic Bridge](#4.7).

Sources: `director/executor_core.py:1-15`

---

# Page: Executor Core Loop

# Executor Core Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/core_sampling.py
- director/executor_core.py
- director/h3_latent_continue.py
- director/progress.py
- director/segment_runtime.py
- director/tae_preview.py
- director/vram_cleanup.py

</details>



The Executor Core Loop (`execute_director_plan_core`) manages the end-to-end execution lifecycle for multi-segment video/audio generation plans in ComfyUI. It handles segment iteration, disk caching checks, input preparation, conditional encoding, single-stage or multi-pass sampling, audio-video latent decoding, frame trimming, chunk aggregation, VRAM reclamation, and real-time WebSocket progress reporting.

---

## Per-Segment Execution Lifecycle

The executor processes a `DirectorPlan` sequentially segment by segment. For each segment, it checks whether disk caching is required based on user configuration, run settings, and continuity modes (`_segment_disk_cache_needed`) [director/executor_core.py:106-125](). 

The segment lifecycle transitions through distinct execution phases defined in `DIRECTOR_PHASES`: `prepare`, `context_encode`, `sample`, `upscale`, `refine`, and `decode` [director/progress.py:9-16](). Progress and phase changes are dispatched via `report_director_progress` [director/progress.py:37-111]().

```mermaid
graph TD
    sub:Plan["DirectorPlan (director/executor_core.py)"] -->|Iterate Segments| Seg["SegmentPlan"]
    Seg --> CheckCache["_segment_disk_cache_needed()"]
    CheckCache -->|Cache Miss / Re-run| Prep["resolve_segment_raw_clip()"]
    Prep --> Cond["run_minimax_conditioning()"]
    Cond --> Sample["sample_single_stage()"]
    Sample --> Decode["_decode_av_latent()"]
    Decode --> Trim["_trim_decoded_to_export()"]
    Trim --> VRAM["cleanup_segment_vram()"]
    VRAM --> Agg["Concatenate / Save Cache"]
    CheckCache -->|Cache Hit| LoadCache["load_segment_cache()"]
    LoadCache --> Agg
    
    classDef default font-family:sans-serif;
```
*Diagram 1: Natural Language to Code Entity Space mapping the segment execution lifecycle from plan initialization to caching and VRAM cleanup.*

Sources: `director/executor_core.py:1-125](), `director/progress.py:9-111](), `director/segment_runtime.py:22-49]()

---

## Input Building and Conditioning

Before sampling a segment, raw source clips and reference tokens are resolved and mapped into official MiniMax H3 input formats via `_build_minimax_inputs` [director/executor_core.py:196-215](). Task types (`t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`) determine whether first frames, last frames, reference images, reference videos, or reference audio dicts are injected into the conditioning pipeline.

```mermaid
graph TD
    Segment["SegmentPlan (seg)"] --> BuildInputs["_build_minimax_inputs()"]
    BuildInputs --> ResolveClip["resolve_segment_raw_clip()"]
    ResolveClip --> FitCanvas["fit_canvas() / fit_video_long_edge()"]
    FitCanvas --> Cond["run_minimax_conditioning()"]
    Cond --> ShiftCache["ShiftedModelCache.get()"]
    ShiftCache --> Sampler["sample_single_stage()"]

    classDef default font-family:sans-serif;
```
*Diagram 2: Data Flow for segment input preparation, sizing, model shifting, and sampling initiation.*

Sources: `director/executor_core.py:196-215](), `director/core_sampling.py:78-101](), `director/segment_runtime.py:22-49]()

---

## Decoding, Trimming, and Aggregation

Once sampling concludes, the resulting audio-video latents are decoded using `_decode_av_latent`, which invokes ComfyUI's `VAEDecode` for the video stream and `VAEDecodeAudio` for the audio stream [director/executor_core.py:138-156](). 

The decoded tensors are then passed to `_trim_decoded_to_export` to strip motion-context prefix frames and crop the temporal length to the user-specified UI export duration [director/executor_core.py:159-184](). Consecutive segment outputs are concatenated using continuity handlers (`concat_continuous_chunks`) [director/segment_continuity.py:95-100]() or written directly to segment disk caches (`save_segment_cache`) [director/segment_cache.py:84-86]().

Sources: `director/executor_core.py:138-184](), `director/segment_cache.py:84-86](), `director/segment_continuity.py:95-100]()

---

## VRAM Release and Memory Management

To prevent out-of-memory errors during multi-segment generation, `cleanup_segment_vram` is invoked after each segment finishes execution [director/vram_cleanup.py:47-69](). 

This function triggers Python garbage collection (`gc.collect()`), invokes ComfyUI model cleanup utilities (`mm.cleanup_models_gc()`), unloads models if configured (`mm.unload_all_models()`), evicts dead loaded model weak references (`_evict_dead_loaded_models`), and clears the PyTorch CUDA caching allocator (`mm.soft_empty_cache()`) [director/vram_cleanup.py:11-69](). Additionally, `ShiftedModelCache` maintains cloned model patches across segments to avoid redundant allocations [director/core_sampling.py:78-107]().

Sources: `director/vram_cleanup.py:1-70](), `director/core_sampling.py:78-107]()

---

## Progress Reporting and Live Previews

Throughout execution, progress metrics (current segment, total segments, active phase, and fractional progress) are computed and broadcast via `report_director_progress` [director/progress.py:37-111]() to update the frontend timeline UI and ComfyUI's progress state. During sampling steps, lightweight previews can be generated using TAE or Latent2RGB approximation handlers (`tae_preview.py`) and sent to the client via `report_director_segment_preview` [director/progress.py:113-156]().

Sources: `director/progress.py:37-156](), `director/tae_preview.py:1-183]()

---

# Page: Conditioning and Sampling

# Conditioning and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/core_sampling.py
- director/h3_context_patches.py
- director/h3_latent_continue.py
- director/h3_latent_upscale.py
- director/selflift/sample.py
- director/spatial_tiled_sampling.py
- director/vram_cleanup.py
- docs/r2v-source-audio.md
- web/js/minimax_selflift.js

</details>



## Purpose and Scope
This page documents the conditioning, single-stage sampling, sigma shifting, spatial tiled sampling, and latent upscale subsystems of the `ComfyUI_MiniMaxH3_Director` execution engine. These modules bridge high-level director segment parameters to the underlying MiniMax H3 neural components, handling text-to-video/image-to-video prompt conditioning, custom sampling schedules, spatial memory optimization via tiled inference, and native 3D latent upscaling.

---

## 1. Text Encoding and MiniMax Conditioning Setup
Text prompts and reference asset attributes (images, audio, or video chunks) are transformed into conditioning tensors prior to entering the sampler. The director coordinates multi-segment conditioning through specialized nodes that parse prompt syntax (such as `@-mentions` and task tags) and pass conditioning structures into the scheduling pipeline.

- **Conditioning Tensors**: Produced via official MiniMax H3 conditioning nodes, mapping text embeddings and packed layout constraints.
- **Guidance Selection**: Supports both `BasicGuider` (when CFG $\approx 1.0$ or negative conditioning is omitted) and `CFGGuider` for classifier-free guidance `[director/core_sampling.py:71-76](), [director/core_sampling.py:197-202]()`.

```mermaid
graph TD
    sub5["User Prompt / Assets"] --> sub6["Text Encoder / Prep"]
    sub6 --> sub7["positive / negative Conditioning"]
    sub7 --> sub8["sample_single_stage"]
    
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
    style sub8 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Conditioning flow bridging user input space to sampling execution.*

**Sources:** `director/core_sampling.py`

---

## 2. Single-Stage Sampling Architecture
Segment generation relies on `sample_single_stage` located in `director/core_sampling.py` `[director/core_sampling.py:109-137]()`. This function encapsulates the standard MiniMax H3 custom-sampler node chain into a unified programmatic call.

```mermaid
graph TD
    A["model"] --> B["MiniMaxH3SigmaShift"]
    B --> C["BasicScheduler"]
    C --> D["KSamplerSelect"]
    C --> E["RandomNoise / _FixedNoise / _ZeroNoise"]
    D --> F["SamplerCustomAdvanced"]
    E --> F
    B --> F
    G["positive / negative"] --> F
    H["latent"] --> F
    F --> I["Sampled Latent Output"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Execution graph for `sample_single_stage`.*

### Key Components:
- **Noise Generation**: Supports standard random noise (`RandomNoise`), fixed deterministic noise (`_FixedNoise`), and zero-initialization noise (`_ZeroNoise`) for continuation workflows `[director/core_sampling.py:20-59](), [director/core_sampling.py:180-185]()`.
- **Advanced Sampling**: Leverages ComfyUI's `SamplerCustomAdvanced` to step through custom sigmas derived from `BasicScheduler` `[director/core_sampling.py:139-146](), [director/core_sampling.py:169-172]()`.

**Sources:** `director/core_sampling.py`

---

## 3. Sigma Shift Cache Optimization
Official MiniMax H3 implementations clone the parent model during sigma shifting (`MiniMaxH3SigmaShift`). Instantiating a new clone per segment leaks `LoadedModel` references that ComfyUI's memory management cannot purge `[director/core_sampling.py:78-85]().`

The `ShiftedModelCache` class manages model reuse across segment boundaries `[director/core_sampling.py:78-107]()`:

```python
class ShiftedModelCache:
    def get(self, model, shift_video: float, shift_audio: float): ...
    def holds(self, model) -> bool: ...
    def clear(self) -> None: ...
```

- **Cache Keys**: Indexed by `(id(model), shift_video, shift_audio)` `[director/core_sampling.py:90-91]()`.
- **Memory Lifecycle**: Clones are kept alive during the director execution plan and safely released when segment cleanup unloads the base patcher.

**Sources:** `director/core_sampling.py`

---

## 4. Spatial Tiled Sampling
For high-resolution refinement passes, `spatial_tiled_sampling.py` provides optional spatial cutting along the long axis of video latents while keeping audio streams intact `[director/spatial_tiled_sampling.py:1-10]()`.

```mermaid
graph TD
    A["Full Video Latent"] --> B["compute_tile_starts"]
    B --> C["Tile 1 Slicing & Padding"]
    B --> D["Tile 2 Slicing & Padding"]
    C --> E["Model Sampler Step"]
    D --> F["Model Sampler Step"]
    E --> G["Raised Cosine Blending (_raised_cosine_1d)"]
    F --> G
    G --> H["Merged Full-Resolution Canvas"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Spatial tiled sampling pipeline.*

### Mechanics:
- **Overlap & Stride**: Computes overlapping tile bounds via `compute_tile_starts` using user-defined overlap pixels (default: `128`) `[director/spatial_tiled_sampling.py:44-56]()`.
- **Blending**: Applies 1D raised cosine window functions (`_raised_cosine_1d`) across tile boundaries to eliminate seam artifacts `[director/spatial_tiled_sampling.py:59-74]()`.

**Sources:** `director/spatial_tiled_sampling.py`

---

## 5. In-Repo H3 Latent Upscale
To support second-pass refines and latent upscaling without depending on external custom nodes, `h3_latent_upscale.py` implements an inference-only 24-channel 3D spatial upscaler `[director/h3_latent_upscale.py:1-9]()`.

- **Scope**: Scales spatial dimensions ($H \times W$) while preserving the temporal axis and leaving audio untouched `[director/h3_latent_upscale.py:8-9]()`.
- **Architecture**: Employs 3D residual blocks with embedding modulation (`ResBlockEmb3D`) and temporal convolutions (`TemporalConv`) `[director/h3_latent_upscale.py:122-178]()`.
- **Weights Management**: Scans and loads weights from `ComfyUI/models/latent_upscale_models/` supporting safetensors and pth formats `[director/h3_latent_upscale.py:56-104]()`.

**Sources:** `director/h3_latent_upscale.py`

---

# Page: Segment Continuity and Motion Context

# Segment Continuity and Motion Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/core_sampling.py
- director/h3_latent_continue.py
- director/h3_motion_context.py
- director/segment_continuity.py
- director/vram_cleanup.py
- nodes/conditioning.py

</details>



## Purpose and Scope
This page details the segment continuity and motion context subsystem of `ComfyUI_MiniMaxH3_Director`. It covers the implementation of cross-segment temporal linking (`continuity_enabled`), strategy resolution between official guidance (`guide`) and latent redraw (`guide+redraw` / `continue`), motion context injection via `director/h3_motion_context.py` [director/h3_motion_context.py:1-193](), latent-continue handoffs via `director/h3_latent_continue.py` [director/h3_latent_continue.py:1-195](), and phase-aligned frame trimming.

---

## 1. Continuity Strategies: Guide vs. Guide+Redraw

The director supports two primary cross-segment continuity workflows governed by timeline configuration settings:
1. **Guide Mode (`guide`)**: Pins the tail of the preceding segment's Audio-Video (AV) latent into the subsequent segment's initialization as never-denoised conditioning. The pinned prefix is then trimmed from the final decoded output.
2. **Continue / Guide+Redraw Mode (`continue`)**: Overwrites the initial frames of the target segment latent with the previous segment's tail and applies a customized noise mask ramp (`_spatial_video_mask`) controlled by the user-defined redraw factor (`_director_continue_seam_min`).

### Strategy Resolution Functions
The backend resolves user selections using helper functions defined in `director/segment_continuity.py`:
- `resolve_continuity_mode(timeline)`: Inspects the timeline output dictionary (`output.continuityMode` or `output.continuity_mode`) and returns either `CONTINUITY_MODE_GUIDE` ("guide") or `CONTINUITY_MODE_CONTINUE` ("continue") [director/segment_continuity.py:130-146]().
- `resolve_continuity_redraw(timeline)`: Extracts the redraw magnitude (`continuityRedraw`, `continuity_redraw`, or `continueSeam`), passing it through `clamp_seam_min_mask` [director/segment_continuity.py:148-165]().
- `resolve_continuity_keep_tail(timeline)`: Determines whether to preserve alignment remainders after the pinned head (`continuityKeepTail`) [director/segment_continuity.py:167-174]().

```mermaid
graph TD
    TimelineJSON["Timeline JSON Output Dict"] --> ResolveMode["resolve_continuity_mode()"]
    ResolveMode --> CheckMode{"Mode String?"}
    CheckMode -->|guide| ModeGuide["CONTINUITY_MODE_GUIDE"]
    CheckMode -->|continue/redraw| ModeContinue["CONTINUITY_MODE_CONTINUE"]
    TimelineJSON --> ResolveRedraw["resolve_continuity_redraw()"]
    ResolveRedraw --> Clamp["clamp_seam_min_mask()"]
    Clamp --> RedrawFloat["Redraw Factor FLOAT"]

    Sources: director/segment_continuity.py:130-174, director/h3_latent_continue.py:46-54
```

Sources: `director/segment_continuity.py:130-174`, `director/h3_latent_continue.py:46-54`

---

## 2. Motion Context Injection (`h3_motion_context.py`)

When motion context is active, `director/h3_motion_context.py` handles the extraction, reshaping, and re-packing of MiniMax H3 AV nested tensors.

### VAE Grid Alignment and Context Windows
MiniMax H3 video VAE tokenization enforces strict cycle-0 frame boundaries. The module defines supported pixel windows that map to whole numbers of VAE latent steps:
- `CONTEXT_FRAME_CHOICES = (5, 22, 39, 56)` [director/h3_motion_context.py:30]()
- `DEFAULT_CONTEXT_FRAMES = 22` [director/h3_motion_context.py:31]()
- `snap_context_frames(raw)` snaps arbitrary UI overlap settings to the nearest valid window using `min(CONTEXT_FRAME_CHOICES, key=lambda g: (abs(g - n), -g))` [director/h3_motion_context.py:42-49]().

### Stream Handling and Repacking
MiniMax H3 uses `NestedTensor` structures containing video and audio streams. 
- `_streams_from_latent(latent)` extracts stream components from the dictionary samples [director/h3_motion_context.py:78-96]().
- `_repack_av_streams(streams, template)` reconstructs the `NestedTensor` using `comfy.nested_tensor.NestedTensor` without flattening [director/h3_motion_context.py:99-115]().
- `slice_av_prefix(latent, n_frames)` slices the first `n_frames` (VAE grid steps) of an AV latent while maintaining spatial dimensions [director/h3_motion_context.py:159-192]().

```mermaid
graph TD
    InputLatent["Input Latent DICT"] --> UnbindStreams["_streams_from_latent()"]
    UnbindStreams --> ExtractVideo["Video Tensor [B,C,T,H,W]"]
    ExtractVideo --> CheckSteps["steps_for_frames(n_frames)"]
    CheckSteps --> SliceHead["video[:, :, :steps].contiguous()"]
    SliceHead --> Repack["_repack_av_streams()"]
    Repack --> OutputPrefix["Sliced AV Prefix LATENT"]

    Sources: director/h3_motion_context.py:78-115, director/h3_motion_context.py:159-192
```

Sources: `director/h3_motion_context.py:78-115`, `director/h3_motion_context.py:159-192`

---

## 3. Latent Continue Handoff (`h3_latent_continue.py`)

For latent continuation (`apply_latent_continue`), the executor writes the previous sampled AV tail directly into the target segment's latent space and builds a corresponding noise mask [director/h3_latent_continue.py:127-144]().

### Key Functions and Parameters
- `apply_latent_continue(...)`: Takes the target latent, previous AV latent `prev_av`, previous decoded frames `prev_tail`, VAE objects, and context lengths. It writes the tail into the latent samples and constructs a noise mask [director/h3_latent_continue.py:127-144]().
- `clamp_seam_min_mask(value)`: Clamps the redraw magnitude between `SEAM_FLOOR_MIN` (0.0) and `SEAM_FLOOR_MAX` (0.95) [director/h3_latent_continue.py:46-54]().
- `prefix_token_weights(prefix_steps, taper_steps, seam_min)`: Generates weights starting at `1.0` on the disposable head and tapering toward `seam_min` to handle temporal seams [director/h3_latent_continue.py:57-71]().
- `_spatial_video_mask(...)`: Creates an H3 `mask_row_values` tensor of shape `[B,1,T,H,W]` incorporating the computed token weights [director/h3_latent_continue.py:86-110]().

```mermaid
graph TD
    TargetLatent["Target Latent"] --> CheckContext{"Prev AV Available?"}
    CheckContext -->|Yes| CheckSize["Compare Spatial Size width x height"]
    CheckContext -->|No| FallbackPixels["Use prev_tail Decoded Frames"]
    CheckSize -->|Match| UseLatentTail["Extract Latent Tail"]
    CheckSize -->|Mismatch| FallbackPixels
    UseLatentTail --> BuildMask["_spatial_video_mask()"]
    FallbackPixels --> BuildMask
    BuildMask --> AttachNoiseMask["Inject noise_mask into Latent"]
    AttachNoiseMask --> OutputContinue["Continuous Latent Ready for Sampler"]

    Sources: director/h3_latent_continue.py:127-195
```

Sources: `director/h3_latent_continue.py:127-195`

---

## 4. Phase-Align Trimming and Canvas Resolution

When executing segments sequentially, canvas resolution changes between Refine passes can cause spatial dimension discrepancies.

### Canvas Resolution Reconciliation
- `select_continuity_pin_latent(target_latent, first_pass_av, final_av)` inspects whether a Refine pass altered the canvas dimensions [director/h3_motion_context.py:139-156](). If the target canvas matches the previous first-pass AV dimensions (`first_sz == target`) but differs from the final refined output, it selects the previous first-pass latent to preserve continuity geometry [director/h3_motion_context.py:144-156]().

### End-to-End Continuity Execution Flow
The following diagram maps the logical execution phases of segment continuity to their backing code entities:

```mermaid
graph TD
    DirectorPlan["DirectorPlan Execution"] --> SegmentLoop["For Each SegmentPlan"]
    SegmentLoop --> CheckContinuity{"continuity_enabled?"}
    CheckContinuity -->|Yes| ResolveModeCall["resolve_continuity_mode(timeline)"]
    ResolveModeCall --> ModeCheck{Mode Type?}
    ModeCheck -->|Guide| MotionContext["h3_motion_context.slice_av_prefix()"]
    ModeCheck -->|Continue| LatentContinue["h3_latent_continue.apply_latent_continue()"]
    MotionContext --> Sampler["core_sampling.sample_single_stage()"]
    LatentContinue --> Sampler
    CheckContinuity -->|No| Sampler
    Sampler --> VRAMCleanup["vram_cleanup.cleanup_segment_vram()"]

    Sources: director/h3_motion_context.py:139-192, director/segment_continuity.py:130-146, director/h3_latent_continue.py:127-144, director/vram_cleanup.py:47-70
```

Sources: `director/h3_motion_context.py:139-192`, `director/segment_continuity.py:130-146`, `director/h3_latent_continue.py:127-144`, `director/vram_cleanup.py:47-70`

---

# Page: SelfLift Progressive Sampling

# SelfLift Progressive Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/h3_latent_upscale.py
- director/selflift/__init__.py
- director/selflift/carry.py
- director/selflift/cond.py
- director/selflift/grid.py
- director/selflift/lift.py
- director/selflift/pack.py
- director/selflift/sample.py
- director/spatial_tiled_sampling.py
- web/js/minimax_selflift.js

</details>



## Purpose and Scope
The `director/selflift/` package implements a progressive dual-resolution sampling pipeline for ComfyUI_MiniMaxH3_Director. By executing initial sampling steps on a scaled-down low-resolution latent grid (`director/selflift/grid.py`), SelfLift drastically reduces VRAM consumption and execution time. At a configured transition point (`director/selflift/pack.py`), latents are upscaled via 3D latent upscaling (`director/selflift/lift.py`), carry states and prefixes are adjusted (`director/selflift/carry.py`), and sampling finishes at full target resolution (`director/selflift/sample.py`). Frontend interactions are managed via `web/js/minimax_selflift.js`.

Sources: `[director/selflift/__init__.py:1-20]`, `[director/selflift/pack.py:1-101]`, `[director/selflift/grid.py:1-47]`, `[director/selflift/lift.py:1-66]`, `[director/selflift/carry.py:1-61]`, `[director/selflift/sample.py:1-38]`, `[web/js/minimax_selflift.js:1-12]`

---

## 1. Pipeline Architecture and Data Flow
SelfLift intercepts segment generation to split the sampling process into two distinct phases:
1. **Low-Resolution Prefix Phase**: Conditioning tensors are resized (`director/selflift/cond.py`), and Euler sampling runs on a downscaled latent canvas (`director/selflift/grid.py`).
2. **Lift and Tail Phase**: At step $k$ (`resolve_transition_k`), latents undergo 3D spatial lift (`director/selflift/lift.py`), seam DC adjustment (`director/selflift/carry.py`), and high-resolution completion via `sample_single_stage`.

Below is a diagram bridging high-level system functions to their concrete code entities:

```mermaid
graph TD
    A["UserTimelineConfig"] -->|normalize_selflift_pack| B["pack.py::pack_selflift"]
    B --> C["sample.py::sample_selflift_stage"]
    C -->|Scale Canvas| D["grid.py::lowres_canvas"]
    C -->|Resize Cond| E["cond.py::resize_av_video"]
    C -->|Low-Res Euler Steps| F["core_sampling.py::sample_single_stage"]
    F -->|3D Spatial Upscale| G["lift.py::lift_video_tensor"]
    G -->|Seam DC Match| H["carry.py::match_lift_prefix_dc"]
    H -->|High-Res Completion| I["sample.py::_euler_step"]
```
Sources: `[director/selflift/pack.py:48-101]`, `[director/selflift/sample.py:186-250]`, `[director/selflift/grid.py:20-34]`, `[director/selflift/lift.py:22-66]`, `[director/selflift/carry.py:87-125]`

---

## 2. Pack Normalization and Configuration (`director/selflift/pack.py`)
Configuration payloads for SelfLift are parsed, clamped, and normalized by `pack_selflift` and `normalize_selflift_pack`. 

Key functions:
* `pack_selflift`: Assembles dictionary parameters including `split_mode`, `highres_steps`, `transition_step`, `lowres_scale`, `rho`, and tiling options [director/selflift/pack.py:48-101]().
* `normalize_selflift_pack`: Validates raw dictionary inputs from the timeline widget and returns a structured configuration or `None` if disabled [director/selflift/pack.py:103-132]().
* `resolve_transition_k`: Computes the exact sigma index $k$ where the transition from low-res to high-res occurs [director/selflift/pack.py:143-157]().
* `require_euler`: Enforces that the active sampler is Euler, raising a `ValueError` if incompatible samplers are specified [director/selflift/pack.py:159-170]().

Sources: `[director/selflift/pack.py:48-170]`

---

## 3. Low-Resolution Grid and Canvas Scaling (`director/selflift/grid.py`)
To prevent VRAM spikes during early sampling steps, SelfLift constructs a reduced latent canvas.

Key functions:
* `lowres_canvas`: Multiplies target dimensions by `lowres_scale`, snaps results to MiniMax canvas strides (`MINIMAX_CANVAS_STRIDE`), and ensures dimensions do not exceed the source canvas [director/selflift/grid.py:20-34]().
* `pixel_to_latent_hw`: Converts pixel dimensions to VAE latent spatial coordinates by dividing by `VAE_SPATIAL` (16) [director/selflift/grid.py:37-43]().
* `is_same_canvas`: Compares two canvas resolution tuples [director/selflift/grid.py:45-46]().

Sources: `[director/selflift/grid.py:1-47]`

---

## 4. 3D Latent Lift and Anchor Mixing (`director/selflift/lift.py`)
Once the low-res prefix sampling concludes, latents are upscaled to the full target resolution using 3D spatial operators.

Key functions:
* `lift_video_tensor`: Calls `upscale_h3_video_latent` from `director/h3_latent_upscale.py` to scale BCTHW/CTHW tensors across spatial and temporal dimensions [director/selflift/lift.py:22-66]().
* `mix_rho`: Applies high-frequency residual weighting (`_highfreq_weights`) to blend 3D upscaled latents with pixel-anchored references according to parameter $\rho$ [director/selflift/lift.py:89-106]().
* `pixel_anchor_latent`: Decodes low-res latents into pixel frames, resizes via Lanczos upscaling, and re-encodes them into target resolutions [director/selflift/lift.py:108-157]().

Sources: `[director/selflift/lift.py:22-157]`

---

## 5. Continuity and Carry States (`director/selflift/carry.py`)
Maintaining smooth temporal coherence across video segments requires careful handling of carry tokens and seam matching.

Key functions:
* `copy_low_tail`: Splices the previous segment's native low-res tail into the current segment's prefix [director/selflift/carry.py:32-61]().
* `match_lift_prefix_dc`: Computes a per-channel median delta between the 3D-lifted prefix and the predecessor, subtracting a clamped DC bias to avoid visible boundary flashes [director/selflift/carry.py:87-125]().
* `restore_high_pin`: Re-applies sharp opening continue pins over upscaled prefixes to preserve high-frequency detail [director/selflift/carry.py:128-185]().

Sources: `[director/selflift/carry.py:32-185]`

---

## 6. Progressive Sampling Engine (`director/selflift/sample.py`)
The orchestrator `sample_selflift_stage` manages the execution flow between low-res prefix sampling, latent lifting, and high-res completion.

```mermaid
graph TD
    A["sample_selflift_stage"] -->|Resize Tensors| B["cond.py::_resize_payload"]
    B -->|Execute Low-Res Steps| C["core_sampling.py::sample_single_stage"]
    C -->|Extract x0 Prefix| D["lift.py::lift_video_tensor"]
    D -->|Match Seam DC| E["carry.py::match_lift_prefix_dc"]
    E -->|Execute High-Res Tail| F["sample.py::_euler_step"]
```
Sources: `[director/selflift/sample.py:1-38]`, `[director/selflift/cond.py:118-150]`, `[director/selflift/lift.py:22-66]`, `[director/selflift/carry.py:87-125]`

---

## 7. Frontend SelfLift Integration (`web/js/minimax_selflift.js`)
The frontend module `web/js/minimax_selflift.js` monitors ComfyUI node widgets for `MiniMaxH3DirectorSelfLift`, handling dynamic visibility toggles, widget reordering, and Vue state synchronization [web/js/minimax_selflift.js:1-207]().

Sources: `[web/js/minimax_selflift.js:1-207]`

---

## 8. System-to-Code Mapping Reference
This second diagram maps the conceptual components of SelfLift directly to their file and function locations in the codebase:

```mermaid
graph LR
    subgraph "Pack & Config"
      P1["pack_selflift"]:::code
      P2["normalize_selflift_pack"]:::code
    end
    subgraph "Grid & Scaling"
      G1["lowres_canvas"]:::code
      G2["pixel_to_latent_hw"]:::code
    end
    subgraph "Lift & Anchor"
      L1["lift_video_tensor"]:::code
      L2["mix_rho"]:::code
    end
    subgraph "Carry & Seam"
      C1["copy_low_tail"]:::code
      C2["match_lift_prefix_dc"]:::code
    end
    P1 --> G1
    G1 --> L1
    L1 --> C2

    classDef code font-family:monospace;
```
Sources: `[director/selflift/pack.py:48-132]`, `[director/selflift/grid.py:20-43]`, `[director/selflift/lift.py:22-106]`, `[director/selflift/carry.py:32-125]`

---

# Page: Refine and Upscale Second Pass

# Refine and Upscale Second Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/refine_pack.py
- director/refine_sampling.py
- nodes/director_refine.py
- web/js/minimax_refine.js

</details>



## Purpose and Scope
This page documents the second-pass refinement and upscaling subsystems handled by `director/refine_sampling.py` [director/refine_sampling.py:1-25](), `director/refine_pack.py` [director/refine_pack.py:1-27](), and `nodes/director_refine.py` [nodes/director_refine.py:1-33](). These modules provide graph-wired capabilities to run subsequent sampling passes, upscale latent representations or decoded pixel frames using various methods (Lanczos, NVIDIA RTX VSR, or H3 3D latent upscalers), and manage custom seed modes and sigma schedules for Director video segments.

---

## 1. Refine Modes and Node Configuration
The second pass is configured via the `MiniMaxH3DirectorRefine` node in `nodes/director_refine.py` [nodes/director_refine.py:25-33](), which outputs an `MMX_DIR_REFINE` pack payload parsed by `director/refine_pack.py` [director/refine_pack.py:14-19](). Three primary operational modes are supported:

* **`refine`**: Performs a same-resolution second sampling pass using a secondary UNET or the main director model with a refined sigma schedule [nodes/director_refine.py:38-48]().
* **`upscale`**: Enlarges the first-pass output to a target resolution/canvas (determined by megapixels or custom width/height) and executes a second-pass sample [nodes/director_refine.py:38-48]().
* **`latent_upscale`**: Enlarges the H3 video latent representation directly using an H3 latent upscaler model without running an additional sampling pass [nodes/director_refine.py:38-48]().

```mermaid
graph TD
    A["MiniMaxH3DirectorRefine"] -->|"pack_refine()"| B["director/refine_pack.py"]
    B --> C{"mode"}
    C -->|"refine"| D["Same-Resolution Second Sample"]
    C -->|"upscale"| E["Pixel/Latent Upscale + Second Sample"]
    C -->|"latent_upscale"| F["H3 Latent Upscale Only"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    sub5 -.-> node_director_refine["nodes/director_refine.py:25-99"]
    sub5 -.-> director_refine_pack["director/refine_pack.py:14-27"]
```
Sources: `nodes/director_refine.py:25-99` [nodes/director_refine.py:25-99](), `director/refine_pack.py:14-27` [director/refine_pack.py:14-27]()

---

## 2. Upscale Methods and Frame Processing
When running in `upscale` mode, `director/refine_sampling.py` [director/refine_sampling.py:1-25]() dispatches frame enlargement based on the selected `upscale_method` [nodes/director_refine.py:49-62]():

* **`h3_latent`**: Leverages specialized 3D latent upscaler models located in ComfyUI's latent upscale directories [nodes/director_refine.py:63-75]().
* **`lanczos`**: Performs standard ComfyUI `common_upscale` interpolation [director/refine_sampling.py:126-133](), with optional integration of pixel-level upscale models (e.g., RealESRGAN) via `_upscale_with_model` [director/refine_sampling.py:178-193]().
* **`nvidia_rtx_vsr`**: Integrates NVIDIA Video Super Resolution via the `nvvfx` library for hardware-accelerated tensor processing [director/refine_sampling.py:135-155]().

```mermaid
graph TD
    A["Input Latents/Frames"] --> B{"upscale_method"}
    B -->|"h3_latent"| C["H3 Latent Upscaler Model"]
    B -->|"lanczos"| D["VAE Decode -> common_upscale -> VAE Encode"]
    B -->|"nvidia_rtx_vsr"| E["VAE Decode -> nvvfx.VideoSuperRes -> VAE Encode"]

    sub4["Sources"]
    style sub4 fill:none,stroke:none
    sub4 -.-> director_refine_sampling["director/refine_sampling.py:1-25"]
    sub4 -.-> nodes_director_refine["nodes/director_refine.py:49-75"]
```
Sources: `director/refine_sampling.py:1-25` [director/refine_sampling.py:1-25](), `nodes/director_refine.py:49-75` [nodes/director_refine.py:49-75]()

---

## 3. Passes, Seed Modes, and Sigma Schedulers
Refinement execution supports multi-pass configurations, seed management, and flexible sigma schedules.

### Passes and Seed Control
* **`passes`**: Controls the number of refinement iterations (clamped by `MAX_REFINE_PASSES`) [nodes/director_refine.py:86-98](). In `upscale` mode, resizing occurs exclusively on the first pass, while subsequent passes operate at the target resolution.
* **`seed_mode`**: Governs how the second-pass random seed is derived relative to the primary generation pass [nodes/director_refine.py:133-145]():
  * `inherit`: Reuses the primary director seed [web/js/minimax_refine.js:139-139]().
  * `offset`: Increments the director seed by `1` (`seed + 1`) [web/js/minimax_refine.js:140-140]().
  * `independent`: Uses a dedicated, user-provided seed value [web/js/minimax_refine.js:141-143]().

### Sigma Parsing
Sigmas for the second pass can be supplied via ComfyUI `BasicScheduler` or `ManualSigmas` tensors. `parse_refine_sigmas` in `director/refine_pack.py` processes raw schedules, ensuring a trailing `0.0` endpoint and falling back to default configurations like `HAILUO_REFINE_SIGMAS` if necessary [director/refine_pack.py:45-80]().

```mermaid
graph TD
    A["Director Segment Plan"] --> B["refine_sampling.py"]
    B --> C["parse_refine_sigmas()"]
    C --> D["refine_seed_for()"]
    D --> E["sample_single_stage()"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    sub6 -.-> director_refine_pack_sigmas["director/refine_pack.py:45-105"]
    sub6 -.-> director_refine_sampling_core["director/refine_sampling.py:10-12"]
```
Sources: `director/refine_pack.py:45-105` [director/refine_pack.py:45-105](), `director/refine_sampling.py:10-12` [director/refine_sampling.py:10-12]()

---

# Page: Face Refine

# Face Refine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- __init__.py
- director/face_refine/__init__.py
- director/face_refine/inject.py
- director/face_refine/pack.py
- director/face_refine/runtime.py
- director/face_refine/stitch.py
- director/face_refine/track.py
- nodes/director_face_refine.py

</details>



## Purpose and Scope
The `director/face_refine/` subsystem provides an in-tree face refinement pipeline (adapted from ComfyUI-H3-FaceRefine) that executes post-processing on generated video segments `[director/face_refine/__init__.py:1-5]()`. When the `MiniMaxH3DirectorFaceRefine` node is wired into a workflow, the execution engine tracks the primary face across decoded frames, generates sub-pixel affine crops, encodes these crops into MiniMax H3 joint AV latents via `r2v` conditioning, re-samples the face region, and stitches the refined patch back into the source frames with mask feathering, color matching, and temporal seam-fade handling `[nodes/director_face_refine.py:23-29](), [director/face_refine/runtime.py:32-148]()`.

---

## 1. Pack Configuration and Parameters
The face refine configuration is packed via `nodes/director_face_refine.py` and validated/normalized via `director/face_refine/pack.py`. Unconnected nodes evaluate to `None` and have zero execution impact `[director/face_refine/pack.py:1-4]`.

```mermaid
graph TD
    Node["MiniMaxH3DirectorFaceRefine"] -->|INPUT_TYPES| Pack["pack_face_refine"]
    Pack -->|normalize_face_refine_pack| Plan["DirectorPlan"]
    Plan -->|face_refine_fingerprint| Cache["Segment Cache Fingerprint"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Face Refine configuration and plan pipeline.*
Sources: `nodes/director_face_refine.py:23-187()`, `director/face_refine/pack.py:66-179()`

The configuration payload exposes detector weights from `models/ultralytics/bbox/`, confidence thresholds, crop scaling factors, canvas dimensions, sampling parameters, seed inheritance modes, and paste blending controls `[nodes/director_face_refine.py:32-186]()`:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `detector` | String | `face_yolov8m.pt` | Ultralytics YOLO face detection model weight file `[nodes/director_face_refine.py:37-45]()`. |
| `confidence` | Float | `0.35` | Detection threshold for bounding box extraction `[nodes/director_face_refine.py:46-55]()`. |
| `crop_factor` | Float | `2.5` | Crop bounding box expansion factor relative to face height `[nodes/director_face_refine.py:56-65]()`. |
| `canvas_width` / `height` | Integer | `768` | Target generation resolution for the face crop canvas `[nodes/director_face_refine.py:66-85]()`. |
| `select` | String | `largest_face` | Primary subject locking mode (`largest_face` or `centre_most`) `[nodes/director_face_refine.py:96-102]()`. |
| `denoise` | Float | `0.40` | Denoising strength for crop re-sampling `[nodes/director_face_refine.py:104-116]()`. |
| `steps` / `sampler` | Int / Str | `8` / `euler` | KSampler configuration for the second-pass generation `[nodes/director_face_refine.py:117-132]()`. |
| `paste_region` | String | `face_only` | Region pasting strategy (`face_only`, `face_ellipse`, `full_crop`) `[nodes/director_face_refine.py:149-156]()`. |

Sources: `nodes/director_face_refine.py:32-186()`, `director/face_refine/pack.py:66-134()`

---

## 2. Detection, Trajectory Smoothing, and Affine Crop
Frame analysis and subject tracking are handled in `director/face_refine/track.py`. The detector model is loaded and cached via `load_detector()` `[director/face_refine/track.py:27-60]()`. 

```mermaid
graph TD
    Frames["Base Frames Tensor"] --> Det["load_detector (YOLO)"]
    Det --> Track["Track & Rank Subject"]
    Track --> Interp["_interp_gaps & _smooth"]
    Interp --> Crop["affine_crop (Sub-pixel)"]
    Crop --> Pad["_pad_frames (Gen Len)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Frame tracking and sub-pixel affine crop workflow.*
Sources: `director/face_refine/track.py:27-122()`, `director/face_refine/runtime.py:32-72()`

Key functions in `director/face_refine/track.py`:
- `load_detector(name: str)`: Resolves YOLO weights from `models/ultralytics/bbox/` or `models/ultralytics/` via `folder_paths` `[director/face_refine/track.py:27-60]()`.
- `affine_crop(img: torch.Tensor, box: tuple, cw: int, ch: int)`: Performs sub-pixel crop and resize using PyTorch `F.affine_grid` and `F.grid_sample` with bilinear interpolation `[director/face_refine/track.py:104-122]()`.
- `_smooth(vals: np.ndarray, window: int, method: str)`: Applies Gaussian or Savitzky-Golay filtering to trajectory bounds to prevent jitter across frames `[director/face_refine/track.py:76-102]()`.

Sources: `director/face_refine/track.py:27-122()`

---

## 3. Latent Injection and Re-sampling Pipeline
The runtime execution of face refinement is orchestrated in `director/face_refine/runtime.py` via `apply_segment_face_refine()` `[director/face_refine/runtime.py:32-148]()`.

```mermaid
graph TD
    Runtime["apply_segment_face_refine"] --> Cond["run_minimax_conditioning (r2v)"]
    Runtime --> Inject["inject_video_latent"]
    Cond --> Sample["sample_single_stage"]
    Inject --> Sample
    Sample --> Decode["VAEDecode"]
    Decode --> Stitch["stitch_faces"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Latent injection and re-sampling data flow.*
Sources: `director/face_refine/runtime.py:32-148()`, `director/face_refine/inject.py:15-50()`

The pipeline performs the following sequence:
1. Extracts crops and transformation matrices from decoded frames `[director/face_refine/runtime.py:65]()`.
2. Generates conditioning tensors using `run_minimax_conditioning` with task key `r2v` `[director/face_refine/runtime.py:96-109]()`.
3. Encodes the padded face crops through the VAE and injects them into the joint AV latent nested tensor via `inject_video_latent()` `[director/face_refine/inject.py:15-50(), director/face_refine/runtime.py:110]()`.
4. Invokes `sample_single_stage()` with configured steps, denoise, and schedule settings `[director/face_refine/runtime.py:119-135]()`.

Sources: `director/face_refine/runtime.py:32-148()`, `director/face_refine/inject.py:15-50()`

---

## 4. Stitching and Seam-Fade Blend
Once sampled frames are decoded back to pixel space, `director/face_refine/stitch.py` merges the refined face patches back into the original segment frames `[director/face_refine/stitch.py:21-120]()`.

- `stitch_faces()`: Applies inverse affine transformation grids (`F.affine_grid` and `F.grid_sample`), performs optional color matching between source base and patch, and blends using a feathered mask (`face_region_mask` or `feather_edge_mask`) `[director/face_refine/stitch.py:21-120]()`.
- `fade_stitch_at_seams()`: Lerps the face refine paste back to the unstitched source clip across continuity cuts (defaulting to `FACE_REFINE_SEAM_FADE_FRAMES = 12` frames at segment boundaries) using a cosine ramp function to prevent pop artifacts and hair/identity discrepancies at boundaries `[director/face_refine/stitch.py:123-168]()`.

Sources: `director/face_refine/stitch.py:21-169()`

---

# Page: Semantic Bridge

# Semantic Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/semantic_bridge.py
- nodes/director_semantic_bridge.py
- web/js/minimax_semantic_bridge.js

</details>



## Purpose and Scope

The Semantic Bridge subsystem implements a student-MLP distillation rewrite of official MiniMax H3 conditioning tokens. It modifies the core conditioning tensor (`CONDITIONING[0][0]`) using a root-mean-square normalization, a 3-layer student MLP, an optional magnitude matching step, and a residual mixture controlled by an alpha parameter. This page details the mathematical formulation, backend model loading and parameter helpers in `director/semantic_bridge.py`, the ComfyUI graph packer node in `nodes/director_semantic_bridge.py`, and the frontend graph traversal and witness collection module in `web/js/minimax_semantic_bridge.js`.

Sources: `director/semantic_bridge.py:1-208`, `nodes/director_semantic_bridge.py:1-88`, `web/js/minimax_semantic_bridge.js:1-126`

---

## Mathematical Formulation and Backend Implementation

The Semantic Bridge rewrite operates on the tensor representation of conditioning tokens. Given a teacher conditioning tensor $H$ of shape `[B, T, 5120]` [director/semantic_bridge.py:10-10], the transformation proceeds through the following sequence:

1. **RMS Normalization**:
   $$x = \text{RMS\_norm}(H)$$
   Implemented via `_rms_norm` [director/semantic_bridge.py:157-158] with $\epsilon = 10^{-6}$.

2. **Student MLP Forward Pass**:
   The `SemanticStudent` module [director/semantic_bridge.py:47-58] maps hidden dimensions through two intermediate SiLU activations:
   $$S = \text{fc}_3(\text{SiLU}(\text{fc}_2(\text{SiLU}(\text{fc}_1(x)))))$$
   where `HIDDEN_DIM` is `5120` [director/semantic_bridge.py:37-37] and `STUDENT_DIM` is `512` [director/semantic_bridge.py:38-38].

3. **Magnitude Matching**:
   If enabled, `_magnitude_match` scales the student output $S$ to match the norm of the teacher tensor $H$ [director/semantic_bridge.py:161-164]:
   $$S' = S \cdot \frac{\|H\|}{\|S\| + \epsilon}$$

4. **Residual Mix**:
   $$C = H + \alpha \cdot (S' - H)$$
   where $\alpha$ defaults to `0.15` [director/semantic_bridge.py:39-39] and is clamped between `0.0` and `1.0` via `_clamp_float` [director/semantic_bridge.py:60-65].

The backend manages model weights stored under `ComfyUI/models/semantic_bridge/` [director/semantic_bridge.py:13-13]. Folder initialization and path resolution are handled by `ensure_semantic_bridge_folder` [director/semantic_bridge.py:72-85], `list_semantic_bridge_adapters` [director/semantic_bridge.py:87-104], and `resolve_semantic_bridge_path` [director/semantic_bridge.py:107-127]. State dictionaries are loaded using `_load_state_dict` [director/semantic_bridge.py:130-144] and cached in `_MODEL_CACHE` via `load_semantic_student` [director/semantic_bridge.py:146-154].

Ref2VA tasks (`r2v`, `v2v`, `rv2v`), defined in `REF2VA_TASKS` [director/semantic_bridge.py:42-42] and checked via `is_ref2va_task` [director/semantic_bridge.py:68-69], apply the full-tensor math with a compatibility warning because the published adapter was originally distilled on FL2VA [director/semantic_bridge.py:14-16]. Packing and normalization utilities (`pack_semantic_bridge`, `normalize_semantic_bridge_pack`, and `semantic_bridge_enabled`) standardize these configurations into dictionary payloads [director/semantic_bridge.py:167-206].

```mermaid
graph TD
    "TeacherConditioningTensor" -->|"_rms_norm"| "RMSNormOutput"
    "RMSNormOutput" -->|"SemanticStudent"| "StudentMLPOutput"
    "StudentMLPOutput" & "TeacherConditioningTensor" -->|"_magnitude_match"| "MagnitudeMatchedOutput"
    "MagnitudeMatchedOutput" & "TeacherConditioningTensor" -->|"ResidualMixAlpha"| "FinalRewrittenConditioning"
```
Sources: `director/semantic_bridge.py:1-208`

---

## ComfyUI Node Wrapper

The graph packer node is implemented by `MiniMaxH3DirectorSemanticBridge` [nodes/director_semantic_bridge.py:15-88]. It exposes controls for adapter selection, alpha mixing strength, and magnitude matching [nodes/director_semantic_bridge.py:28-68].

| Parameter | Type | Default | Role / Description |
| :--- | :--- | :--- | :--- |
| `adapter` | `COMBO` | First available weight file | Selects the student MLP safetensors/pt file from `models/semantic_bridge/` [nodes/director_semantic_bridge.py:33-43]. |
| `alpha` | `FLOAT` | `0.15` [nodes/director_semantic_bridge.py:47-47] | Residual blend weight, clamped between `0.0` and `1.0` [nodes/director_semantic_bridge.py:45-56]. |
| `magnitude_match` | `BOOLEAN` | `True` [nodes/director_semantic_bridge.py:60-60] | Normalizes student output vector magnitudes against the original hidden state [nodes/director_semantic_bridge.py:57-65]. |

The node outputs a custom connection type `MMX_DIR_SEMANTIC_BRIDGE` (aliased as `semantic_bridge`) [nodes/director_semantic_bridge.py:70-71]. The execution method `pack()` calls `pack_semantic_bridge` to return the configuration dictionary [nodes/director_semantic_bridge.py:80-88].

Sources: `nodes/director_semantic_bridge.py:1-88`

---

## Frontend Witness and Graph Traversal

The frontend module `web/js/minimax_semantic_bridge.js` supports the director UI and cache validation by inspecting upstream graph connections to locate and serialize Semantic Bridge settings.

- `resolveSemanticBridgeNode(director)` [web/js/minimax_semantic_bridge.js:69-90]: Traverses upstream links starting from the `semantic_bridge` input slot of the director node, traversing through reroutes or virtual passthrough nodes (`isPassthroughNode` [web/js/minimax_semantic_bridge.js:49-58]) while verifying that source nodes are not bypassed (`nodeMuted` [web/js/minimax_semantic_bridge.js:65-67]).
- `collectSemanticBridgeWitness(director)` [web/js/minimax_semantic_bridge.js:117-126]: Extracts widget values (`adapter`, `alpha`, `magnitude_match`) from the resolved node to build a fingerprint witness matching the backend plan structure.

```mermaid
graph TD
    "MiniMaxH3DirectorSemanticBridge" -->|"MMX_DIR_SEMANTIC_BRIDGE"| "MiniMaxH3DirectorNode"
    "DirectorUIInstance" -->|"resolveSemanticBridgeNode"| "GraphLinkTraversal"
    "GraphLinkTraversal" -->|"collectSemanticBridgeWitness"| "FirstPassCacheWitness"
```
Sources: `web/js/minimax_semantic_bridge.js:1-126`

---

# Page: Caching, Memory and Export

# Caching, Memory and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/segment_cache.py

</details>



This section provides an architectural overview of the disk caching, VRAM management, and media export subsystems within `ComfyUI_MiniMaxH3_Director`. These components ensure that long-running multi-segment generations remain resilient to interruptions, memory-efficient during heavy inference tasks, and capable of producing structured progressive exports.

For deep technical details, implementation specifics, and configuration parameters, see the child pages:
- [Segment Disk Cache and Fingerprints](#5.1)
- [Video and Audio Export](#5.2)
- [VRAM Cleanup and Live Preview](#5.3)

---

## 5.1 Segment Disk Cache and Fingerprints

The disk caching subsystem persists segment decode outputs (tensors, audio arrays, handoff metadata, and frames) to allow partial re-runs and immediate segment recovery without full pipeline re-execution [director/segment_cache.py:1-11](). Cache keys are dynamically hashed based on segment fingerprints, prompt structures, reference counts, and source video identity [director/segment_cache.py:50-67,89-108]. 

Frames are written losslessly via `lib/frames_ffv1` into `.mkv` payloads, supporting both first-pass and final renders [director/segment_cache.py:3-7]. The caching layer employs robust directory normalization [director/segment_cache.py:155-178] and atomic write patterns to ensure multi-threaded or interrupted jobs do not corrupt stored assets.

For details, see [Segment Disk Cache and Fingerprints](#5.1).

```mermaid
graph TD
    sub51["Segment Disk Cache Subsystem"]
    Plan["DirectorPlan"] --> CacheMgr["segment_cache.py"]
    CacheMgr --> FP["compute_segment_fingerprint"]
    CacheMgr --> FFV1["encode_frames_ffv1"]
    CacheMgr --> Disk[(minimax_seg_cache)]
    
    style sub51 fill:none,stroke:#000,stroke-width:1px
    style Plan fill:none,stroke:#000,stroke-width:1px
    style CacheMgr fill:none,stroke:#000,stroke-width:1px
    style FP fill:none,stroke:#000,stroke-width:1px
    style FFV1 fill:none,stroke:#000,stroke-width:1px
    style Disk fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-67`

---

## 5.2 Video and Audio Export

The export subsystem compiles processed latent sequences and audio streams into standard production-ready container formats. Progressive segment MP4 export stitches segments together sequentially, handling seam alignments and frame-rate conversions [director/segment_cache.py:1-11]. 

Media generation coordinates through dedicated I/O helpers located in the library layer, managing multi-track audio mapping, sample rate resampling, and container multiplexing via external binaries like FFmpeg.

For details, see [Video and Audio Export](#5.2).

```mermaid
graph TD
    sub52["Video and Audio Export Subsystem"]
    ExecOut["Execution Outputs"] --> VideoExport["video_export.py"]
    VideoExport --> VideoIO["video_io.py"]
    VideoExport --> AudioIO["audio_io.py"]
    VideoIO --> FinalFile["MP4 / MKV Container"]
    
    style sub52 fill:none,stroke:#000,stroke-width:1px
    style ExecOut fill:none,stroke:#000,stroke-width:1px
    style VideoExport fill:none,stroke:#000,stroke-width:1px
    style VideoIO fill:none,stroke:#000,stroke-width:1px
    style AudioIO fill:none,stroke:#000,stroke-width:1px
    style FinalFile fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-11`

---

## 5.3 VRAM Cleanup and Live Preview

Managing memory constraints during high-resolution UNET and VAE decoding is critical for multi-segment pipelines. The VRAM cleanup utilities (`vram_cleanup.py`) execute explicit garbage collection and cache flushing stages between pipeline iterations to prevent out-of-memory (OOM) faults.

Simultaneously, the live preview system (`tae_preview.py` and `progress.py`) generates lightweight, real-time WebP previews using Tiny AutoEncoders (TAE) during active sampling phases, streaming progress updates directly back to the ComfyUI frontend interface without heavy decoding overhead.

For details, see [VRAM Cleanup and Live Preview](#5.3).

```mermaid
graph TD
    sub53["Memory and Live Preview Subsystem"]
    Sampling["Sampling Loop"] --> TAEPreview["tae_preview.py"]
    Sampling --> VRAMClean["vram_cleanup.py"]
    TAEPreview --> WebUI["Frontend WebP Stream"]
    VRAMClean --> TorchGC["torch.cuda.empty_cache"]
    
    style sub53 fill:none,stroke:#000,stroke-width:1px
    style Sampling fill:none,stroke:#000,stroke-width:1px
    style TAEPreview fill:none,stroke:#000,stroke-width:1px
    style VRAMClean fill:none,stroke:#000,stroke-width:1px
    style WebUI fill:none,stroke:#000,stroke-width:1px
    style TorchGC fill:none,stroke:#000,stroke-width:1px
```
Sources: `director/segment_cache.py:1-11`

---

# Page: Segment Disk Cache and Fingerprints

# Segment Disk Cache and Fingerprints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/segment_cache.py
- lib/frames_ffv1.py

</details>



## Overview and Scope

The segment disk cache subsystem is implemented in `director/segment_cache.py` and supports partial re-runs and segment merging by persisting segment decode outputs to disk [director/segment_cache.py:1-11](). Frame payloads are stored losslessly using the FFV1 codec (`lib/frames_ffv1.py`) rather than raw uncompressed PyTorch tensors, significantly reducing disk footprint while maintaining bit-exact accuracy required for continuity seams [director/segment_cache.py:3-11](), [lib/frames_ffv1.py:1-10](). The cache operates on a best-effort basis, ensuring that write failures (such as read-only cloud mounts or full disks) do not abort the active generation run [director/segment_cache.py:9-11]().

Sources: `director/segment_cache.py:1-11`, `lib/frames_ffv1.py:1-10`

---

## Directory Layout and Cache Naming

Cache files are rooted under `minimax_seg_cache` (`CACHE_ROOT_DIRNAME`) within ComfyUI's standard output or custom paths [director/segment_cache.py:142](). User-supplied cache labels are sanitized through `normalize_cache_name()` to prevent path traversal and illegal character usage on Windows and Linux filesystems [director/segment_cache.py:145-178](). 

The active directory name is resolved via `resolve_segment_cache_key()`, which combines an optional cache name with the node identifier to isolate separate Director nodes while allowing copied workflows to share caches when explicitly desired [director/segment_cache.py:180-191]().

```mermaid
graph TD
    A["RawCacheName"] --> B["normalize_cache_name"]
    B --> C["SafeCacheStem"]
    C --> D["resolve_segment_cache_key"]
    NodeID["NodeID"] --> D
    D --> E["DiskCacheDirectory"]

    style A fill:none
    style E fill:none
```
*Figure 1: Resolution path from raw user input to disk cache directory.*

Sources: `director/segment_cache.py:142-191`

---

## Fingerprinting and Source Identity

To determine whether a cached segment remains valid, the cache compares runtime parameters against stored metadata fingerprints. For video-to-video or reference workflows, `source_video_identity()` computes a stable clip signature containing the relative path, file size, and modification timestamp (`st_mtime_ns`) [director/segment_cache.py:89-108](). 

If the source video changes, `source_identity_changed()` flags the mismatch, causing `_reject_source_stale()` to ignore the outdated cached render [director/segment_cache.py:111-139](). For external graph-wired groups, `EXTERNAL_SEGMENT_FP_KEY` and `GROUP_DERIVED_FP_KEYS` track parameters such as prompts, task keys, indices, and reference counts independently [director/segment_cache.py:44-67]().

Sources: `director/segment_cache.py:44-139`

---

## First-Pass vs Final Caches and FFV1 Storage

Segments utilize distinct cache slots for first-pass generations (`seg_XXXX.pre.frames.mkv`) and final polished outputs (`seg_XXXX.frames.mkv`) [director/segment_cache.py:3-8](). 

The underlying codec is powered by `lib/frames_ffv1.py`, which invokes FFmpeg to compress NHWC uint8 PyTorch tensors losslessly into a Matroska container using the `rgb24` pixel format and intra-only `ffv1` encoding [lib/frames_ffv1.py:1-133]().

```mermaid
graph TD
    Tensor["PyTorchTensorNHWC"] --> AsRGB["_as_rgb_u8"]
    AsRGB --> FFmpegPipe["FFmpegSubprocessPipe"]
    FFmpegPipe --> Encode["encode_frames_ffv1"]
    Encode --> MatroskaDisk["MatroskaFileFFV1"]
    MatroskaDisk --> Decode["decode_frames_ffv1"]
    Decode --> OutputTensor["OutputTensorNHWC"]

    style Tensor fill:none
    style OutputTensor fill:none
```
*Figure 2: FFV1 frame encoding and decoding workflow.*

Sources: `director/segment_cache.py:3-8`, `lib/frames_ffv1.py:1-212`

---

## Atomic Writes and Best-Effort Safety

Cache generation and persistence employ atomic operations. Frame payloads and auxiliary files (such as `.handoff.json`, `.meta.json`, `.av.pt`, and `.audio.pt`) are written through temporary staging files before replacing target slots [director/segment_cache.py:3-8](). 

Because caching is strictly best-effort, any exception encountered during encoding or disk I/O is caught and logged without disrupting the execution engine [director/segment_cache.py:9-11]().

Sources: `director/segment_cache.py:1-11`, `lib/frames_ffv1.py:84-171`

---

# Page: Video and Audio Export

# Video and Audio Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/audio_export.py
- director/segment_mp4_export.py
- lib/audio_io.py
- lib/video_export.py
- lib/video_io.py
- requirements.txt
- tests/test_audio_io.py

</details>



## Purpose and Scope
This page details the media export subsystems within the `ComfyUI_MiniMaxH3-Director` extension. It covers incremental per-segment MP4 file generation (`director/segment_mp4_export.py`), audio mode resolution and fallback handling (`director/audio_export.py`), source audio extraction and alignment (`lib/audio_io.py`), and raw frame-to-video FFmpeg multiplexing (`lib/video_export.py`).

---

## Incremental Segment MP4 Export
When generation runs in segment export mode (`export_mode == "segments"`), completed segments are incrementally written to disk as independent MP4 files. This behavior prevents data loss on failure and allows previewing individual clips while generation continues.

### Run Directories and File Naming
The export routine provisions a unique run directory under `output/minimax_seg_export/<YYYYMMDD_HHMMSS>/` via `new_segment_mp4_run_dir()` [director/segment_mp4_export.py:33-57](). File naming conventions encode the segment index and processing stage:
- `seg_XXXX.mp4`: Final clip (post-refine or direct generation; includes FaceRefine stitching if enabled) [director/segment_mp4_export.py:7-11]()
- `seg_XXXX_pre.mp4`: First-pass clip (`一采`), generated only when a Refine pass is executed [director/segment_mp4_export.py:8]()
- `seg_XXXX_pN.mp4`: Refine pass N clip (when multi-pass refinement is active) [director/segment_mp4_export.py:9]()
- `seg_XXXX_facepre.mp4`: Intermediate clip before FaceRefine stitching, when requested [director/segment_mp4_export.py:10]()

### Export Functions
The core functions managing segment exports are `maybe_export_segment_mp4` and `maybe_export_segment_mp4s`, which orchestrate audio attachment and invoke the FFmpeg backend:

```python
# Conceptual execution flow in maybe_export_segment_mp4
path = write_frames_to_mp4(
    dest,
    frames.detach().cpu().float(),
    fps=float(getattr(plan, "frame_rate", 24) or 24),
    audio=audio,
)
```
*(Cited from [director/segment_mp4_export.py:136-141]())*

Sources: [director/segment_mp4_export.py:1-188]()

---

## Audio Mode Resolution and Export
Audio multiplexing supports three operational modes defined in the timeline output specification: `generate`, `source`, and `mute` [director/audio_export.py:24-26]().

### Mode Resolution
`resolve_audio_mode()` inspects the timeline JSON output configuration, handling aliases for generation, source passthrough, and muting [director/audio_export.py:44-68](). For non-video-edit tasks (such as pure `t2v`), explicit `source` modes are safely downgraded to `generate` [director/audio_export.py:66-68]().

```mermaid
graph TD
    A["resolve_audio_mode(plan)"] --> B{"Check timeline.output.audioMode"}
    B -->|"generate / model"| C["AUDIO_MODE_GENERATE"]
    B -->|"source / passthrough"| D{"Task supports source audio?"}
    D -->|Yes| E["AUDIO_MODE_SOURCE"]
    D -->|No| C
    B -->|"mute / silent"| F["AUDIO_MODE_MUTE"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Audio Mode Resolution Flow (`resolve_audio_mode`)*

Sources: [director/audio_export.py:44-68]()

### Audio Materialization and Normalization
- **Model Audio**: Prefers model-generated audio from AV latent decodes when available under `AUDIO_MODE_GENERATE` [director/audio_export.py:3-4]().
- **Source Extract**: Falls back to timeline source-video audio extraction (`extract_timeline_audio`) or reference audio loading (`load_reference_audio`) when source mode is active [director/audio_export.py:100-176]().
- **Normalization**: `_normalize_audio()` forces reference audio into 44.1 kHz stereo using `torchaudio.functional.resample` prior to muxing [director/audio_export.py:71-92]().

Sources: [director/audio_export.py:1-178](), [lib/audio_io.py:1-41]()

---

## FFmpeg Video and Audio Multiplexing (`lib/video_export.py`)
The low-level media writer `write_frames_to_mp4` converts PyTorch `IMAGE` tensors into H.264 MP4 files [lib/video_export.py:1-89]().

### Pipeline Steps
1. **Tensor Conversion**: `_frames_to_rgb_u8` clamps float tensors to `[0.0, 1.0]` and converts them to `uint8` RGB NumPy arrays [lib/video_export.py:34-42]().
2. **Dimension Padding**: `_pad_even_hw` pads height and width to even integers required by `yuv420p` pixel formats and libx264 [lib/video_export.py:45-54]().
3. **Audio Tempfile**: If an audio dictionary is provided, `_write_wav` exports a temporary WAV file to be muxed by FFmpeg [lib/video_export.py:56-79]().
4. **Subprocess Execution**: `subprocess.Popen` streams raw video frames into FFmpeg via standard input with `libx264`, `veryfast` preset, and CRF 18 quality settings [lib/video_export.py:112-156]().
5. **Atomic Publication**: Completed files are written to a temporary sibling path and atomically replaced via `os.replace` [lib/video_export.py:178-185]().

```mermaid
graph TD
    A["write_frames_to_mp4()"] --> B["_frames_to_rgb_u8()"]
    B --> C["_pad_even_hw()"]
    C --> D{"Optional Audio?"}
    D -->|Yes| E["_write_wav()"]
    D -->|No| F["Video-only stream (-an)"]
    E --> G["subprocess.Popen(ffmpeg)"]
    F --> G
    G --> H["Atomic Sibling Rename (os.replace)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: FFmpeg Encoding and Multiplexing Pipeline (`write_frames_to_mp4`)*

Sources: [lib/video_export.py:1-191]()

---

## System Integration
The following diagram illustrates how timeline planning, audio extraction, and segment export integrate during execution:

```mermaid
graph TD
    subgraph "Plan Execution"
        A["DirectorPlan"] --> B["SegmentPlan"]
    end
    subgraph "Export Subsystem"
        B --> C["new_segment_mp4_run_dir()"]
        B --> D["prepare_segment_audio_for_file_export()"]
        D --> E["audio_export.py"]
        C --> F["maybe_export_segment_mp4()"]
        F --> G["video_export.py"]
        G --> H["write_frames_to_mp4()"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: Segment Export Integration Flow*

Sources: [director/segment_mp4_export.py:33-156](), [director/audio_export.py:127-177](), [lib/video_export.py:82-191]()

---

# Page: VRAM Cleanup and Live Preview

# VRAM Cleanup and Live Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/core_sampling.py
- director/h3_latent_continue.py
- director/progress.py
- director/segment_runtime.py
- director/tae_preview.py
- director/vram_cleanup.py

</details>



## Purpose and Scope
This page details the subsystems responsible for GPU memory management, execution progress reporting, and real-time sampling previews within the ComfyUI MiniMax H3 Director plugin. Specifically, it covers memory reclamation routines in `director/vram_cleanup.py`, WebSocket-driven progress synchronization in `director/progress.py`, and the Tiny AutoEncoder (TAE) / Latent2RGB preview pipeline implemented in `director/tae_preview.py`.

---

## 1. VRAM Management and Dead Model Eviction (`vram_cleanup.py`)

During multi-segment generation workflows, holding large UNET weights and optimizer states across consecutive segments causes Out-Of-Memory (OOM) errors. The `director/vram_cleanup.py` module coordinates periodic VRAM purges between segment execution steps.

### Key Functions
- `cleanup_segment_vram(*, enabled: bool = True, unload_models: bool = True)` [director/vram_cleanup.py:47-69](): Triggers Python garbage collection, invokes ComfyUI model management cleanup hooks, evicts dead loaded models, unloads all active models if requested, and executes `soft_empty_cache()`.
- `_evict_dead_loaded_models()` [director/vram_cleanup.py:11-44](): Scans ComfyUI's internal `current_loaded_models` registry for slots where `cur.is_dead()` returns `true` (weak references expired due to lingering Sage/graph cycles). Removing these stale slots prevents memory leak warnings and allows subsequent segment loads to correctly allocate model memory.

```mermaid
graph TD
    A["cleanup_segment_vram"] --> B["gc.collect"]
    B --> C["mm.cleanup_models_gc"]
    C --> D["_evict_dead_loaded_models"]
    D --> E{"unload_models?"}
    E -- "Yes" --> F["mm.unload_all_models"]
    F --> G["mm.cleanup_models"]
    G --> H["_evict_dead_loaded_models"]
    E -- "No" --> I["mm.soft_empty_cache"]
    F --> I
    H --> I
    I --> J["GC Finalize & Return"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [director/vram_cleanup.py:1-69]()

---

## 2. WebSocket Progress and Phase Tracking (`progress.py`)

The `director/progress.py` module bridges backend sampling milestones with the ComfyUI frontend by emitting structured progress events and step previews over WebSockets.

### Execution Phases
The executor tracks progress across a strict linear phase progression defined in `DIRECTOR_PHASES` [director/progress.py:9-16]():
1. `prepare` — Segment input assembly and conditioning prep.
2. `context_encode` — MiniMax H3 context embedding injection.
3. `sample` — Primary or continued latent sampling steps.
4. `upscale` — Spatial tiled sampling or latent upscale passes.
5. `refine` — Second-pass refine workflows.
6. `decode` — VAE decoding of latented streams into pixel frames.

### Key Functions
- `report_director_progress()` [director/progress.py:37-111](): Computes overall and phase-specific completion fractions, broadcasting a `minimax_director_progress` JSON payload via `PromptServer.instance` alongside ComfyUI's native progress state tracker.
- `report_director_segment_preview()` [director/progress.py:113-156](): Dispatches intermediate step frames and encoded image strings (`minimax_director_preview`) to the frontend canvas.

```mermaid
graph TD
    A["report_director_progress"] --> B["Compute overall_value & remaining_segments"]
    B --> C["PromptServer.instance.send_sync minimax_director_progress"]
    C --> D["get_progress_state().update_progress"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [director/progress.py:1-183]()

---

## 3. Live Previews via TAE and Latent2RGB (`tae_preview.py`)

To provide immediate visual feedback during multi-step sampling without incurring full VAE decode overhead, `director/tae_preview.py` decodes latents using lightweight approximate decoders.

### Decoder Resolution Strategy
1. **Tiny AutoEncoder (TAE)**: Attempts to load `taeh3.safetensors` from ComfyUI's `vae_approx` model directory via `get_tae_decoder()` [director/vram_cleanup.py:11-44, director/tae_preview.py:89-119](). The `_TinyVAEDecoder` class [director/tae_preview.py:63-87]() reconstructs a flat sequential PyTorch module from state dict indices.
2. **Latent2RGB Fallback**: If `taeh3.safetensors` is missing or unsupported (e.g., temporal TAEHV weights), the system falls back to `Latent2RGBPreviewer` using MiniMax H3 latent normalization factors [director/tae_preview.py:161-179]().

```mermaid
graph TD
    A["get_tae_decoder"] --> B{"taeh3.safetensors found?"}
    B -- "Yes" --> C["_TinyVAEDecoder initialization"]
    B -- "No" --> D["Fallback to Latent2RGBPreviewer"]
    C --> E["_tae_frames decode_frame"]
    D --> F["_latent2rgb_frames decode_latent_to_preview"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [director/tae_preview.py:1-286]()

---

## 4. Subsystem Integration Architecture

The following diagram maps the high-level VRAM cleanup, progress reporting, and live preview architecture to their respective code entities.

```mermaid
graph TD
    subgraph "Execution Engine"
        A["Segment Execution Loop"] -->|Complete Segment| B["cleanup_segment_vram"]
        A -->|Step Progress| C["report_director_progress"]
        A -->|Intermediate Latent| D["_tae_frames or _latent2rgb_frames"]
    end

    subgraph "Memory & VRAM Code Entities"
        B --> B1["_evict_dead_loaded_models"]
        B --> B2["comfy.model_management.unload_all_models"]
    end

    subgraph "Progress & WebSocket Code Entities"
        C --> C1["PromptServer.send_sync minimax_director_progress"]
        D --> C2["PromptServer.send_sync minimax_director_preview"]
    end

    subgraph "Preview Code Entities"
        D --> D1["get_tae_decoder"]
        D1 --> D2["_TinyVAEDecoder"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [director/vram_cleanup.py:47-69](), [director/progress.py:37-111](), [director/tae_preview.py:89-119]()

---

# Page: Backend Services and Media Library

# Backend Services and Media Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/http_routes.py
- lib/__init__.py

</details>



This page provides a high-level overview of the backend services, HTTP API endpoints, media helper libraries, and prompt enhancement subsystems that support the ComfyUI MiniMax H3 Director extension. These components bridge the gap between the frontend web UI and the core execution engine, handling asynchronous media uploads, asset management, automated shot detection, and prompt augmentation.

For deep technical details, implementation specifics, and complete API specifications, please refer to the dedicated child pages linked below:
- [HTTP API Routes](#6.1)
- [Media Helper Library (lib/)](#6.2)
- [Prompt Enhancer](#6.3)

---

## 6.1. HTTP API Routes

The director backend registers a suite of custom aiohttp endpoints under the `/minimax/director/*` namespace inside `director/http_routes.py` [director/http_routes.py:1](). These routes manage high-bandwidth operations such as chunked video uploads for timeline assets, reference audio extraction, video probing, input media listing, automated shot detection, segment cache status inspection and clearing, as well as pack and LoRA preview routes.

### API Routing Architecture
```mermaid
graph TD
    ClientUI["Frontend UI minimax_*.js"] -->|HTTP Request| Server[PromptServer]
    Server -->|Route Dispatch| HttpRoutes["director/http_routes.py"]
    HttpRoutes --> ChunkHandler["minimax_upload_video_chunk"]
    HttpRoutes --> MediaLister["_list_input_media"]
    HttpRoutes --> VideoProber["peek_video_size / probe_video"]
    HttpRoutes --> CacheRoute["Segment Cache Status & Clear"]
    ChunkHandler --> TempChunks["minimax_upload_chunks/"]
    MediaLister --> FolderInput["folder_paths.get_input_directory()"]

    style ClientUI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HttpRoutes fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: `director/http_routes.py:1-182`*

For complete endpoint paths, request/response payloads, and error handling behaviors, see [HTTP API Routes](#6.1).

---

## 6.2. Media Helper Library (`lib/`)

The reusable library modules located in `lib/` provide core helper routines for processing input assets before they reach the sampling pipeline. These include utilities for reference images (`ref_images`), reference audios (`ref_audios`), reference videos (`ref_videos`), image preparation (`image_prep.py`), automated shot detection (`shot_detect.py`), task modes (`task_modes.py`), and task prompts (`task_prompts.py`) [lib/__init__.py:1]().

### Media Helper Integration
```mermaid
graph TD
    DirectorPlan["DirectorPlan / SegmentPlan"] --> LibInit["lib/__init__.py"]
    LibInit --> ImagePrep["image_prep.py"]
    LibInit --> ShotDetect["shot_detect.py"]
    LibInit --> TaskModes["task_modes.py"]
    LibInit --> TaskPrompts["task_prompts.py"]
    ImagePrep --> ExecutorCore["execute_director_plan_core"]
    ShotDetect --> FL2VTimeline["fl2v_timeline.py"]

    style DirectorPlan fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LibInit fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Sources: `lib/__init__.py:1-2`*

For detailed documentation on each helper module and its role in plan creation and execution, see [Media Helper Library (lib/)](#6.2).

---

## 6.3. Prompt Enhancer

The Prompt Enhancer subsystem supplies intelligent prompt expansion and styling tools. It consists of runtime handlers (`prompt_enhance_runtime`), media connectors (`prompt_enhance_media`), dedicated HTTP routes (`prompt_enhance_routes`), library templates (`lib/prompt_enhancer`), and frontend widgets that allow users to iteratively refine their visual and auditory descriptions before execution.

For details on prompt templates, runtime execution flow, and UI widget integration, see [Prompt Enhancer](#6.3).

---

# Page: HTTP API Routes

# HTTP API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/http_routes.py
- director/prompt_enhance_routes.py

</details>



## Purpose and Scope

This page documents the HTTP API route subsystem implemented under `director/http_routes.py` [director/http_routes.py:1-182]() and `director/prompt_enhance_routes.py` [director/prompt_enhance_routes.py:1-168](). These endpoints are mounted under the `/minimax/director/*` namespace on ComfyUI's internal `aiohttp` web application server (`PromptServer.instance().app`). They provide asynchronous backend capabilities to the frontend web UI extensions (`web/js/`), supporting chunked media uploads, input media directory listing, video property probing, shot detection, reference audio extraction, disk cache status inspections, cache clearing, and LLM-powered prompt enhancement services.

---

## 1. Core HTTP Route Architecture and Registration

The director HTTP layer initializes route bindings when the extension loads within ComfyUI's server lifecycle. The routing module defines safety filters for uploaded file names (`_safe_basename`), validates media extensions against strict whitelists (`IMAGE_EXTS`, `VIDEO_EXTS`, `AUDIO_EXTS`), and manages temporary chunk assembly directories (`CHUNK_ROOT`, `REF_AUDIO_CHUNK_ROOT`) [director/http_routes.py:20-28]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ClientUI["Client Web UI / Director Panel"]
        ChunkUpload["Chunked Video/Audio Uploads"]
        MediaListing["Media Asset Library Browser"]
        PromptEnhance["LLM Prompt Enhancement Service"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ServerApp["PromptServer.instance().app"]
        RouteHandler["director/http_routes.py"]
        UploadFn["minimax_upload_video_chunk()"]
        ListMediaFn["_list_input_media()"]
        EnhanceRoute["director_enhance_prompt()"]
    end

    ClientUI --> ServerApp
    ServerApp --> RouteHandler
    ChunkUpload --> UploadFn
    MediaListing --> ListMediaFn
    PromptEnhance --> EnhanceRoute

    style ClientUI fill:#fff,stroke:#000,stroke-width:1px
    style ServerApp fill:#fff,stroke:#000,stroke-width:1px
    style RouteHandler fill:#fff,stroke:#000,stroke-width:1px
    style UploadFn fill:#fff,stroke:#000,stroke-width:1px
    style ListMediaFn fill:#fff,stroke:#000,stroke-width:1px
    style EnhanceRoute fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [director/http_routes.py:1-30](), [director/prompt_enhance_routes.py:1-40]()*

---

## 2. Media Library and Listing Endpoints

The media cataloguing subsystem scans ComfyUI's input directories to populate the timeline and batch panel pickers. The core listing helper `_list_input_media(kind)` traverses the input folder recursively, skipping dotfiles and hidden subdirectories, while filtering files by category (image, video, audio, or reference audio) [director/http_routes.py:71-124]().

```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant Route as "http_routes.py"
    participant Folder as "folder_paths.get_input_directory()"
    participant Pager as "_peek_image_size() / peek_video_size()"

    UI->>Route: "GET /minimax/director/list_media?kind=video"
    Route->>Folder: "os.walk(input_dir)"
    Folder-->>Route: "File paths & stats"
    loop For each valid extension match
        Route->>Pager: "Extract width, height, & duration"
        Pager-->>Route: "Dimensions tuple"
    end
    Route-->>UI: "JSON array of media items"
```

For images and videos, lightweight header parsing extracts width and height dimensions without fully decoding pixel buffers into memory [director/http_routes.py:59-68]() [director/http_routes.py:100-107]().

*Sources: [director/http_routes.py:46-124]()*

---

## 3. Chunked Upload Subsystem

To bypass HTTP payload limits when uploading large video segments or reference audio files from the browser, the backend provides chunked upload endpoints (`minimax_upload_video_chunk`) [director/http_routes.py:127-182](). 

Upload sessions are separated by unique `upload_id` strings. Individual binary parts are streamed directly to disk under `minimax_upload_chunks/{upload_id}/` using sequential part naming (`{chunk_index:06d}.part`) [director/http_routes.py:151-161](). Once the final chunk arrives (`chunk_index + 1 == total_chunks`), the backend stitches all parts into ComfyUI's input directory, handling name collisions automatically via numerical suffixing (`_1`, `_2`, etc.) [director/http_routes.py:165-182]().

*Sources: [director/http_routes.py:127-182]()*

---

## 4. Video Probing, Shot Detection, and Reference Audio Extraction

The HTTP routing layer exposes auxiliary media processing routes that interface with underlying utility libraries:
* **Video Probing**: Inspects container metadata, framerates, codecs, and dimensions.
* **Shot Detection**: Triggers automated cut detection algorithms (e.g., PySceneDetect integration) to segment long source videos into distinct structural shots.
* **Reference Audio Extraction**: Separates and extracts audio tracks from video files into temporary cache directories (`REF_AUDIO_CHUNK_ROOT`) [director/http_routes.py:21]() for use in lipsync and audio-driven generation workflows (`r2v`/`rv2v`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        VideoInspect["Video Probe Request"]
        ShotBoundary["Shot Detection Task"]
        AudioExtract["Reference Audio Extraction"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ProbeRoute["probe_video()"]
        DetectRoute["detect_shots()"]
        AudioRoute["REF_AUDIO_CHUNK_ROOT"]
    end

    VideoInspect --> ProbeRoute
    ShotBoundary --> DetectRoute
    AudioExtract --> AudioRoute

    style VideoInspect fill:#fff,stroke:#000,stroke-width:1px
    style ShotBoundary fill:#fff,stroke:#000,stroke-width:1px
    style AudioExtract fill:#fff,stroke:#000,stroke-width:1px
    style ProbeRoute fill:#fff,stroke:#000,stroke-width:1px
    style DetectRoute fill:#fff,stroke:#000,stroke-width:1px
    style AudioRoute fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: [director/http_routes.py:20-25](), [director/http_routes.py:71-124]()*

---

## 5. Cache Management, Pack, and LoRa Preview Endpoints

To maintain responsive UI interactions during timeline editing and execution planning, specific endpoints manage disk cache inspections and archive previews:
* **Cache Status and Clear**: Queries segment disk cache directories, calculates storage footprints, and clears stale first-pass or final render caches.
* **Pack and LoRa Preview Routes**: Inspects `.mmxpack.zip` archive structures (`pack.py`) and serves thumbnail previews for available LoRa adapters and reference assets.

*Sources: [director/http_routes.py:1-30]*

---

## 6. LLM Prompt Enhancement API Routes

Prompt enhancement routes (`director/prompt_enhance_routes.py`) bridge the frontend UI with local or remote Large Language Models (such as Ollama or OpenAI-compatible endpoints) [director/prompt_enhance_routes.py:1-40]().

* `director_enhance_models`: Queries available LLM model identifiers from the configured URL and API format [director/prompt_enhance_routes.py:40-52]().
* `director_get_template`: Retrieves task-specific system prompt templates based on the active segment task key (`t2v`, `i2v`, `fl2v`, etc.) [director/prompt_enhance_routes.py:55-65]().
* `director_enhance_prompt`: Orchestrates full prompt expansion, incorporating vision frame base64 payloads, character feature enhancement directives, and language constraints [director/prompt_enhance_routes.py:68-151]().
* `director_extract_frames`: Extracts key frames from input videos as base64-encoded images for multimodal LLM analysis [director/prompt_enhance_routes.py:153-167]().

*Sources: [director/prompt_enhance_routes.py:1-168]()*

---

# Page: Media Helper Library (lib/)

# Media Helper Library (lib/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/image_prep.py
- lib/ref_audios.py
- lib/ref_images.py
- lib/ref_videos.py
- lib/shot_detect.py
- lib/task_modes.py
- lib/task_prompts.py

</details>



The `lib/` directory provides core helper modules supporting asset slot configuration, spatial constraint validation, task mode inference, prompt specification, and shot boundary detection. These utilities are consumed directly by plan construction modules and execution pipelines.

---

## 1. Canvas and Image Preprocessing (`lib/image_prep.py`)

MiniMax H3 models require spatial dimensions that fit specific tensor constraints. Because the VAE applies a spatial division factor of 16 followed by a 2×2 patchify operation, canvas dimensions must be exact multiples of 32 [lib/image_prep.py:9-10] (`MINIMAX_CANVAS_STRIDE = 32`).

Key functions handle snapping, canvas validation, and edge-fitting:
* `snap_dimension(value: int, stride: int = 32) -> int`: Rounds a dimension to the nearest multiple of the stride [lib/image_prep.py:13-15].
* `ensure_minimax_canvas(width: int, height: int) -> tuple[int, int]`: Enforces canvas sizing [lib/image_prep.py:18-20].
* `assert_minimax_canvas(width: int, height: int) -> None`: Raises a `ValueError` with detailed recovery advice if dimensions violate the stride requirement [lib/image_prep.py:23-33].
* `fit_edge_limit(image: torch.Tensor, max_px: int, *, edge: str = "short", stride: int = 2) -> torch.Tensor`: Downscales input images without upscaling, keeping the target edge within `max_px` [lib/image_prep.py:36-62].
* `resolve_output_dimensions(...) -> tuple[int, int, int, str]`: Computes target widths, heights, reference bounds, and sizing modes for video export [lib/image_prep.py:159-186].

```mermaid
graph TD
    A["InputFrames"] --> B["assert_minimax_canvas"]
    B -->|CheckW/H % 32 == 0| C{"Valid?"}
    C -->|No| D["ValueError & Suggested Dimensions"]
    C -->|Yes| E["fit_long_edge / fit_canvas"]
    E --> F["SnapDimension"]
    F --> G["ReadyTensor"]

    sub: "Code Entity Space"
    click B href "lib/image_prep.py"
    click F href "lib/image_prep.py"
```
*Sources: [lib/image_prep.py:1-186]()*.

---

## 2. Reference Asset Slots and Tagging (`lib/ref_images.py`, `lib/ref_audios.py`, `lib/ref_videos.py`)

Reference asset management modules map connected input streams to official MiniMax H3 reference tags (`<Picture N>`, `<Audio J>`, `<Video K>`).

### Reference Images (`lib/ref_images.py`)
* Supports up to 9 reference images (`MAX_REFERENCE_IMAGES = 9`) mapped to prefixes `reference_image_0` through `reference_image_8` [lib/ref_images.py:8-9, 17-30].
* `flatten_reference_kwargs(kwargs)` validates and filters image slot parameters [lib/ref_images.py:33-45].
* `sorted_reference_items(extra_refs)` orders connected reference images sequentially [lib/ref_images.py:52-60].

### Reference Audios and Videos (`lib/ref_audios.py`, `lib/ref_videos.py`)
* Reference audios: Supports up to 3 slots (`MAX_REFERENCE_AUDIOS = 3`) producing `<Audio 1>` to `<Audio 3>` tags via `ref_audios_dict` [lib/ref_audios.py:8-32].
* Reference videos: Supports up to 3 slots (`MAX_REFERENCE_VIDEOS = 3`) producing `<Video 1>` to `<Video 3>` tags via `ref_videos_dict` [lib/ref_videos.py:10-33].

```mermaid
graph TD
    A["UserInputs"] --> B["flatten_reference_kwargs"]
    B --> C["sorted_reference_items"]
    C --> D["collect_reference_batches"]
    D --> E["ImageBatches"]

    sub: "Code Entity Space"
    click B href "lib/ref_images.py"
    click C href "lib/ref_images.py"
    click D href "lib/ref_images.py"
```
*Sources: [lib/ref_images.py:1-74](), [lib/ref_audios.py:1-32](), [lib/ref_videos.py:1-33]()*.

---

## 3. Task Modes and Prompt Configuration (`lib/task_modes.py`, `lib/task_prompts.py`)

Task mode inference and prompt specifications coordinate how user inputs map to execution strategies.

* `MiniMaxH3Task`: Enumeration defining task types: `t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, and `rv2v` [lib/task_modes.py:9-16].
* `infer_task(ref_image_count, ref_video_count)`: Automatically determines the correct task enum based on connected reference assets [lib/task_modes.py:46-49].
* `TaskPromptSpec`: Dataclass defining task labels, descriptions, and system prompt parameters [lib/task_prompts.py:8-14].
* `resolve_task_key(task_type_value)`: Extracts the core task key from formatted UI selection strings [lib/task_prompts.py:96-103].
* `apply_task_system_prompt`: Acts as a direct pass-through for raw user prompts because H3 models tokenize prompts natively without T5 prefixes [lib/task_prompts.py:111-114].

```mermaid
graph TD
    A["RawTaskString"] --> B["resolve_task_key"]
    B --> C["TASK_PROMPT_BY_KEY"]
    C --> D["TaskPromptSpec"]
    D --> E["apply_task_system_prompt"]
    E --> F["TokenizedPrompt"]

    sub: "Code Entity Space"
    click B href "lib/task_prompts.py"
    click C href "lib/task_prompts.py"
    click E href "lib/task_prompts.py"
```
*Sources: [lib/task_modes.py:1-49](), [lib/task_prompts.py:1-114]()*.

---

## 4. Shot Boundary Detection (`lib/shot_detect.py`)

Automated shot boundary detection leverages PySceneDetect's `AdaptiveDetector` to split source videos into logical timeline segments [lib/shot_detect.py:1-195].

* `MIN_SEG_FRAMES = 4`: Enforces a minimum segment duration constraint [lib/shot_detect.py:12].
* `_SENSITIVITY_THRESHOLD`: Maps sensitivity profiles (`low`, `medium`, `high`) to numeric thresholds [lib/shot_detect.py:15-19].
* `scenedetect_available()`: Safely checks for the presence of the `scenedetect` package [lib/shot_detect.py:28-34].
* `detect_shots_in_file(...)`: Analyzes a video file path and returns detected hard cut frames [lib/shot_detect.py:97-134].
* `detect_timeline_shot_cuts(...)`: Coordinates multi-clip timeline splitting and cut merging via `_merge_close_cuts` [lib/shot_detect.py:70-94, 137-195].

```mermaid
graph TD
    A["VideoFilePath"] --> B["scenedetect_available"]
    B --> C["_require_scenedetect"]
    C --> D["AdaptiveDetector"]
    D --> E["detect_shots_in_file"]
    E --> F["_merge_close_cuts"]
    F --> G["CutFrameIndices"]

    sub: "Code Entity Space"
    click B href "lib/shot_detect.py"
    click D href "lib/shot_detect.py"
    click E href "lib/shot_detect.py"
    click F href "lib/shot_detect.py"
```
*Sources: [lib/shot_detect.py:1-236]()*.

---

## 5. Integration with Plan and Executor Subsystems

The helpers in `lib/` interface directly with planning and execution layers:
1. **Planning**: `DirectorPlan` and timeline builders call `resolve_output_dimensions` and `infer_task` to structure segment metadata.
2. **Execution**: The core execution loop (`execute_director_plan_core`) invokes `assert_minimax_canvas` and reference collection utilities (`flatten_reference_kwargs`, `ref_audios_dict`, `ref_videos_dict`) before passing data to sampling nodes.

```mermaid
graph TD
    A["UI Timeline Data"] --> B["task_modes.infer_task"]
    A --> C["image_prep.resolve_output_dimensions"]
    B --> D["DirectorPlan Creation"]
    C --> D
    D --> E["Executor Core Loop"]
    E --> F["ref_images.collect_reference_batches"]
    E --> G["image_prep.assert_minimax_canvas"]
    F --> H["MiniMax H3 Sampling"]
    G --> H

    sub: "Code Entity Space"
    click B href "lib/task_modes.py"
    click C href "lib/image_prep.py"
    click F href "lib/ref_images.py"
    click G href "lib/image_prep.py"
```
*Sources: [lib/task_modes.py:46-49](), [lib/image_prep.py:23-33, 159-186](), [lib/ref_images.py:63-74]()*.

---

# Page: Prompt Enhancer

# Prompt Enhancer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/prompt_enhance_media.py
- director/prompt_enhance_runtime.py
- lib/official_pe_templates.py
- lib/prompt_enhance_templates.py
- lib/prompt_enhancer.py
- web/js/minimax_prompt_enhancer.js

</details>



The Prompt Enhancer subsystem provides automated prompt expansion and refinement for segment generation tasks using local or remote Large Language Models (LLMs) such as Ollama, Zhipu GLM, and OpenAI-compatible endpoints. It supports vision-language (VLM) context by processing reference images, source video tensors, and user-specified `@imageN` mention slots to steer multi-modal prompt generation [director/prompt_enhance_runtime.py:1-24]().

---

## 1. Runtime Settings and Execution Hooks

The backend runtime configuration is modeled by `PromptEnhanceSettings`, which parses ComfyUI node inputs or widget states to configure LLM communication parameters, fallback handling, custom prompt templates, output languages, and character feature enhancement toggles [director/prompt_enhance_runtime.py:27-70]().

The core execution hook `maybe_enhance_segment_prompt()` intercepts user prompts during segment planning/execution, injects relevant vision frames via base64 encoding, dispatches synchronous LLM requests, and strips formatting artifacts for tasks like official Image-to-Video [director/prompt_enhance_runtime.py:77-145]().

```mermaid
graph TD
    A["UserPrompt"] --> B["maybe_enhance_segment_prompt"]
    B --> C{"Settings Active & Text Valid?"}
    C -- Yes --> D["collect_segment_vision_b64"]
    D --> E["enhance_prompt_sync"]
    E --> F{"Enhancement Success?"}
    F -- Yes --> G["fl2v_prompt_body_only / Clean Output"]
    F -- No --> H["Return Original Prompt"]
    C -- No --> H

    sub_sources["Sources: director/prompt_enhance_runtime.py"]
```
Sources: [director/prompt_enhance_runtime.py:27-145]()

---

## 2. Vision Media Collection and Downscaling Pipeline

To fit multi-modal context windows (especially local Ollama instances), the media subsystem extracts, downscales, and packages video tensor clips and reference images into base64 JPEG payloads [director/prompt_enhance_media.py:32-82]().

- **`downscale_b64_jpeg()`**: Constrains image dimensions by `BERNINI_PE_VISION_MAX_SIDE` (default `512`) using Lanczos resampling and compresses with `BERNINI_PE_VISION_JPEG_QUALITY` (default `65`) [director/prompt_enhance_media.py:27-53]().
- **`parse_user_reference_slots()`**: Scans user text for `@imageN` or `imageN` tokens to restrict vision context to explicitly referenced image slots [director/prompt_enhance_media.py:117-131]().
- **`filter_vision_for_user_slots()`**: Filters reference attachments to match user-specified indices while preserving source video frames [director/prompt_enhance_media.py:134-161]().

```mermaid
graph TD
    A["SourceTensor / ReferenceImages"] --> B["_tensor_frame_to_b64"]
    B --> C["prepare_llm_vision_images"]
    C --> D["downscale_b64_jpeg"]
    D --> E["parse_user_reference_slots"]
    E --> F["filter_vision_for_user_slots"]
    F --> G["Base64 Payload Array"]

    sub_sources["Sources: director/prompt_enhance_media.py"]
```
Sources: [director/prompt_enhance_media.py:32-161]()

---

## 3. Library Core and Prompt Templates

Prompt enhancement templates mirror official Bernini task requirements (`r2v`, `r2i`, `rv2v`, `t2v`, `t2i`) housed in `lib/official_pe_templates.py` and wrapped by `lib/prompt_enhance_templates.py` and `lib/prompt_enhancer.py` [lib/official_pe_templates.py:1-47](), [lib/prompt_enhance_templates.py:1-35](), [lib/prompt_enhancer.py:1-40]().

- **Task Modes**: Automatically selects JSON response modes for reference-driven tasks (`uses_json_mode`) [lib/prompt_enhance_templates.py:41-43]().
- **Character Feature Enhancement**: When enabled (`build_character_detail_directive`), appends strict structural directives forcing the LLM to output detailed multi-part descriptions covering head, face, upper garments, lower garments, and accessories grounded exclusively in reference images [lib/prompt_enhance_templates.py:127-172]().
- **API Formats**: Manages distinct endpoints and request payload structures for Ollama (`/api/chat`), Zhipu GLM (`/chat/completions`), and OpenAI-compatible servers [lib/prompt_enhancer.py:136-150]().

Sources: [lib/official_pe_templates.py:1-47](), [lib/prompt_enhance_templates.py:1-172](), [lib/prompt_enhancer.py:1-150]()

---

## 4. Frontend Enhancer Widget and UI Integration

The browser-side controller located in `web/js/minimax_prompt_enhancer.js` mounts an interactive panel inside the ComfyUI node graph interface [web/js/minimax_prompt_enhancer.js:1-173]().

```mermaid
graph TD
    A["ComfyUI Node UI"] --> B["mountPromptEnhancerPanel"]
    B --> C["ensurePeStyles"]
    C --> D["API Format Selector (Ollama / Zhipu / OpenAI)"]
    C --> E["Endpoint URL & Model Inputs"]
    C --> F["Character Feature Enhance Checkbox"]
    C --> G["Output Language Selector"]
    
    sub_sources["Sources: web/js/minimax_prompt_enhancer.js"]
```
Sources: [web/js/minimax_prompt_enhancer.js:1-173]()

The panel synchronizes widget values (`llm_auto_enhance`, `llm_api_format`, `llm_url`, `llm_model`, `llm_output_language`, `llm_character_feature_enhance`) with backend graph execution states, while supporting base64 image retrieval via `/minimax/director/image_b64` API routes [web/js/minimax_prompt_enhancer.js:113-154]().

Sources: [web/js/minimax_prompt_enhancer.js:113-154]()

---

# Page: Frontend Director UI

# Frontend Director UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_i18n.js
- web/js/minimax_timeline.js

</details>



The Frontend Director UI subsystem comprises a suite of modular web extension components written in vanilla JavaScript that render an interactive, CapCut-style multi-segment timeline editor directly inside ComfyUI nodes [web/js/minimax_timeline.js:1-160]. It acts as the primary authoring layer for managing prompts, reference assets, shots, batch groups, and timeline configurations, serializing the final editing state into a JSON widget consumed by the backend execution plan [web/js/minimax_timeline.js:1-48].

For detailed information on specific modules, refer to the following child pages:
- [Timeline Editor Core](#7.1) — Canvas rendering, segment cards, toolbar, and state synchronization.
- [Batch / Multi-Prompt Group Panel](#7.2) — Prompt groups, run-select modes, common references, and chunked uploads.
- [FL2V Shot Workbench](#7.3) — Shot manipulation, start/end slots, drag-and-drop, and thumbnail rendering.
- [Prompt Token Mentions and Frame Math](#7.4) — Token chips, @-mention menus, and resolution/frame-alignment helpers.
- [Auxiliary UI Modules](#7.5) — Refine cache status UI, external witness, segment LoRAs, and reference audio pickers.
- [Internationalization](#7.6) — Localization dictionaries, locale persistence, and translation helpers.

---

## UI Component Architecture to Code Entities

The following diagram maps the conceptual UI layout of the Director interface to its implementing JavaScript modules in the codebase.

```mermaid
graph TD
    UI["Frontend Director UI"] --> TimelineCore["Timeline Editor Core<br/>minimax_timeline.js"]
    UI --> BatchPanel["Batch & Prompt Groups<br/>minimax_image_batch.js"]
    UI --> FL2VWorkbench["FL2V Shot Workbench<br/>minimax_fl2v.js"]
    UI --> MentionMath["Mentions & Frame Math<br/>minimax_prompt_mentions.js<br/>minimax_gen_timeline.js"]
    UI --> AuxModules["Auxiliary UI Modules<br/>minimax_segment_loras.js<br/>minimax_pack.js<br/>minimax_external_witness.js"]
    UI --> I18n["Internationalization<br/>minimax_i18n.js"]

    TimelineCore -->|Syncs state| GenTimeline["minimax_gen_timeline.js"]
    BatchPanel -->|Handles uploads| API["ComfyUI API /minimax/director/*"]
    I18n -->|Applies locale| DOM["DOM Elements"]
```
Sources: [web/js/minimax_timeline.js:1-130](), [web/js/minimax_i18n.js:1-10]()

---

## Timeline Editor Core and State Synchronization

The central canvas rendering engine is initialized in `web/js/minimax_timeline.js`, which defines track heights, rulers, stage preview heights, and segment management properties [web/js/minimax_timeline.js:131-160]. It handles user interactions such as zooming, dragging segment handles, toggling run-select checkboxes, and managing segment continuity markers (`isContinuityEnabled`, `isContinuityKeepTail`, `isContinuityEligible`) [web/js/minimax_timeline.js:161-208].

For complete details on canvas drawing loops, mouse hit-testing, and timeline state syncing, see [Timeline Editor Core](#7.1).

```mermaid
sequenceDiagram
    participant User as "User"
    participant Timeline as "minimax_timeline.js"
    participant GenTime as "minimax_gen_timeline.js"
    participant Widget as "timeline_data Widget"

    User->>Timeline: "Interact (Zoom/Split/Drag)"
    Timeline->>GenTime: "Resolve Task & Frame Math"
    GenTime-->>Timeline: "Updated Segment JSON"
    Timeline->>Widget: "Sync State (DEBOUNCE_MS)"
    Widget-->>ComfyUI: "Graph Execution Payload Updated"
```
Sources: [web/js/minimax_timeline.js:1-208]()

---

## Batch Panels, Shot Workbenches, and Specialized Editors

The frontend delegates specialized editing modes to dedicated sub-modules:
- **Batch / Multi-Prompt Group Panel:** Managed via `minimax_image_batch.js`, providing multi-prompt grouping, run-select controls, and chunked uploads for media assets [web/js/minimax_timeline.js:49-76]. For details, see [Batch / Multi-Prompt Group Panel](#7.2).
- **FL2V Shot Workbench:** Managed via `minimax_fl2v.js`, supplying dual-frame (start/end) slot allocation, shot reordering, and preview thumbnail generation [web/js/minimax_timeline.js:77-106]. For details, see [FL2V Shot Workbench](#7.3).
- **Prompt Token Mentions and Frame Math:** Managed via `minimax_prompt_mentions.js` and `minimax_gen_timeline.js`, handling @-mention chips, token editors, and canvas multiple alignment [web/js/minimax_timeline.js:1-48, 107-107]. For details, see [Prompt Token Mentions and Frame Math](#7.4).
- **Auxiliary UI Modules:** Encompassing segment LoRAs (`minimax_segment_loras.js`), director pack import/export (`minimax_pack.js`), external witnesses (`minimax_external_witness.js`), and audio pickers (`minimax_ref_audio.js`) [web/js/minimax_timeline.js:77-130]. For details, see [Auxiliary UI Modules](#7.5).

Sources: [web/js/minimax_timeline.js:49-130]()

---

## Internationalization and Localization Support

Localization is handled by `web/js/minimax_i18n.js`, which stores dictionaries for supported languages (such as Chinese and English) and manages locale persistence in browser `localStorage` under `LOCALE_STORAGE_KEY` [web/js/minimax_i18n.js:1-4]. The module exports helper functions such as `t()` for string translation and `applyI18nDom()` for updating UI component labels dynamically [web/js/minimax_timeline.js:115-123].

For details on translation dictionaries and locale switching bindings, see [Internationalization](#7.6).

Sources: [web/js/minimax_i18n.js:1-10]()

---

# Page: Timeline Editor Core

# Timeline Editor Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_gen_timeline.js
- web/js/minimax_prompt_mentions.js
- web/js/minimax_timeline.js

</details>



The timeline editor core (`web/js/minimax_timeline.js`) serves as the primary visual interface for composing multi-segment video projects within ComfyUI. It manages the CapCut-style timeline canvas rendering, segment card interactions, editing toolbars, timeline scaling, prompt mention expansions, and real-time state synchronization with the underlying `timeline_data` widget consumed by backend planning functions.

---

## 1. Canvas Layout and Rendering Architecture

The timeline visualization is structured around fixed layout dimensions and vertical track allocations. Rulers, track headers, and segment clips are rendered directly onto an HTML5 canvas or synchronized DOM layers. Layout calculations rely on strict vertical offsets and zoom scaling factors defined globally in the module scope.

The core layout constants dictate canvas sizing, track positioning, and ruler granularity:
- `RULER_H` (24px): Height allocated for the timecode ruler.
- `SEG_LABEL_H` (20px): Height for segment label headers.
- `TRACK_H` (160px): Total track height for segment waveform/thumbnail representations.
- `TRACK_Y` (`RULER_H + SEG_LABEL_H`): Vertical offset where segment cards begin rendering.
- `RULER_MAJOR_SEC`: Standard intervals for major timecode ticks (`[1, 2, 5, 10, 15, 30, 60, ...]` seconds).

```mermaid
graph TD
    sub:UI["UI Module Space"]
    sub:Canvas["Canvas Layout Hierarchy"]
    
    sub:UI -->|"Imports constants"| sub:Gen["minimax_gen_timeline.js"]
    sub:UI -->|"Renders Ruler"| A["RULER_H (24px)"]
    sub:UI -->|"Renders Header"| B["SEG_LABEL_H (20px)"]
    sub:UI -->|"Renders Track"| C["TRACK_H (160px)"]
    
    A --> D["TRACK_Y (44px)"]
    B --> D
    C --> E["Segment Cards & Clip Joints"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Mapping for Timeline Canvas Layout.*

Sources: `web/js/minimax_timeline.js:131-134`

---

## 2. Segment Cards and Interactive Controls

Segment cards represent individual video clips within the timeline sequence. Each card handles frame allocations, resolution scaling, edit modes, and reference mappings. 

### Frame Alignment and Resolution Math
Segment durations and resolutions are constrained by MiniMax H3 engine requirements. Frame counts are clamped and snapped to multiples using functions imported from `web/js/minimax_gen_timeline.js`:
- `durationToMiniMaxFrames(seconds, fps)`: Calculates aligned frame counts using the official MiniMax formula `max(5, round(a * 24)) + (5 - (max(5, round(a * 24)) % 17)) % 17`.
- `alignMiniMaxFrameCount(n)`: Ensures frame counts satisfy the `n % 17 === 5` constraint.
- `resolutionFromSelector(aspectRatio, megapixels, multiple)`: Computes width and height dimensions snapped to `MINIMAX_CANVAS_MULTIPLE` (32px).

```mermaid
graph TD
    sub:Input["User Duration / Resolution Input"] --> sub:Math["minimax_gen_timeline.js Functions"]
    sub:Math -->|"durationToMiniMaxFrames()"| A["Aligned Frame Count (n % 17 == 5)"]
    sub:Math -->|"resolutionFromSelector()"| B["Snapped Width & Height (Multiple = 32)"]
    A --> C["Segment Card Model"]
    B --> C
    C -->|"State Sync"| D["timeline_data Widget"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Data Flow from UI Interaction to Aligned Timeline Segments and Widget Sync.*

Sources: `web/js/minimax_gen_timeline.js:85-164`, `web/js/minimax_timeline.js:162-199`

---

## 3. Prompt Tokens and Mention Integration

The timeline editor embeds advanced text input formatting via `web/js/minimax_prompt_mentions.js`. This module bridges human-readable `@-mentions` with the official MiniMax XML-style tag system (`<Picture N>`, `<Video K>`, `<Audio J>`).

### Token Chip Rendering
- Contenteditable elements are wrapped in `.bd-token-wrap` containers with hidden textareas serving as the canonical storage source (`.bd-token-source`).
- Tokens are rendered as atomic inline DOM chips (`.bd-token`) carrying specific styling classes based on media type (`.bd-token-image`, `.bd-token-video`, `.bd-token-audio`).
- Missing reference assets automatically apply an `.is-missing` modifier class with strikethrough styling on labels.

Sources: `web/js/minimax_prompt_mentions.js:1-115`

---

## 4. State Synchronization and Widget Binding

The timeline editor continuously maintains state parity between the interactive canvas/DOM UI and ComfyUI's node serialization structure.

### Debounced Serialization Loop
Changes made to segments, groups, durations, or prompt texts trigger a debounced update cycle governed by `TIMELINE_SYNC_DEBOUNCE_MS` (500ms). The serialized output is written directly to the node's `timeline_data` widget value, ensuring that workflow execution queueing uses the latest timeline state.

- **Continuity Flags**: Segment continuity is checked via `isContinuityEnabled(output)` and `isContinuityKeepTail(output)`, evaluating boolean or string representations from widget configurations.
- **Task Resolution**: Task types are mapped and normalized via `resolveTaskKey()` to handle both global node modes and segment-specific overrides.

Sources: `web/js/minimax_timeline.js:154-208`, `web/js/minimax_timeline.js:1-48`

---

# Page: Batch / Multi-Prompt Group Panel

# Batch / Multi-Prompt Group Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_image_batch.js

</details>



## Purpose and Scope

This page covers the technical implementation of `web/js/minimax_image_batch.js`, which renders and manages the multi-prompt group panel for batch task types (`t2i`, `i2i`, `r2i`, `t2v`, `i2v`, `r2v`) [web/js/minimax_image_batch.js:1-1]. It details how prompt groups are structured, how common reference assets are managed and indexed, how slot rebasing prevents index collisions, how chunked media uploads integrate with ComfyUI's backend API, and how the UI layout and panel sizing function.

---

## Prompt Groups and Segment Batch Architecture

The multi-prompt group panel organizes execution into discrete prompt groups (or segments) where each entry can carry distinct text prompts, reference images, reference audio, and reference videos. The system resolves task keys and variants using helper utilities imported from `web/js/minimax_gen_timeline.js` [web/js/minimax_image_batch.js:5-39].

Task types such as reference-to-video (`r2v`) utilize a structured picture grid (e.g., 9 slots in a 3x3 layout managed via `R2V_PICTURE_SLOTS` and `R2V_PICTURE_STEP`) [web/js/minimax_image_batch.js:50-53]. The panel coordinates segment creation (`newBatchSegment`) and task key resolution (`resolveSegmentTaskKey`, `resolveTaskKey`) to ensure proper parameter binding when executing mixed or homogenous batch jobs [web/js/minimax_image_batch.js:5-39].

Sources: `web/js/minimax_image_batch.js:1-54`, `web/js/minimax_gen_timeline.js:1-40`

---

## Common References and Index Rebasing

When global common references are enabled via `isR2vCommonEnabled()`, assets defined at the timeline global level take precedence [web/js/minimax_image_batch.js:87-93]. Group-level media slots must be re-indexed to avoid colliding with common indices.

The module implements boundary calculators and slot rebasing algorithms:
- `nextRefIndexAfter(refs, hasFn)`: Computes the highest filled absolute index + 1 for a given set of references [web/js/minimax_image_batch.js:76-84].
- `r2vCommonPicOffset(editor)`, `r2vCommonAudioOffset(editor)`, `r2vCommonVideoOffset(editor)`: Determine the starting index offsets for group-level slots based on common reference occupancy [web/js/minimax_image_batch.js:87-109].
- `_rebaseIndexedMedia(list, hasFn, offset, maxSlots)`: Handles legacy block shifts or partial collisions by bumping colliding low-index entries into the next free high slots `>= offset` [web/js/minimax_image_batch.js:131-181].
- `rebaseR2vGroupSlotsForCommon(editor)`: Iterates through timeline segments to apply slot rebasing when common parameters are active [web/js/minimax_image_batch.js:183-193].

```mermaid
graph TD
    A["User Enables Common Refs"] --> B["r2vCommonPicOffset(editor)"]
    B --> C["rebaseR2vGroupSlotsForCommon(editor)"]
    C --> D["_rebaseIndexedMedia(list, hasFn, offset, maxSlots)"]
    D --> E["Shift Block or Bump Colliding Slots"]
    E --> F["Updated Segment Reference Indices"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `web/js/minimax_image_batch.js:75-193`

---

## Architecture to Code Entity Mapping

The following diagram bridges the conceptual prompt group management features to their concrete functions and modules within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LS1["Common Reference Assets"]
        LS2["Multi-Prompt Batch Groups"]
        LS3["Reference Slot Indexing"]
        LS4["Chunked Media Uploads"]
    end

    subgraph "CodeEntitySpace"
        CE1["isR2vCommonEnabled() / listCommonImageRefs()"]
        CE2["newBatchSegment() / resolveSegmentTaskKey()"]
        CE3["_rebaseIndexedMedia() / rebaseR2vGroupSlotsForCommon()"]
        CE4["fileForComfyUpload() / safeUploadFilename()"]
    end

    LS1 --> CE1
    LS2 --> CE2
    LS3 --> CE3
    LS4 --> CE4

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `web/js/minimax_image_batch.js:1-193`, `web/js/minimax_gen_timeline.js:1-40`

---

## Run-Select Mode and Execution Filtering

The panel supports run-select modes where specific prompt groups can be toggled on or off for execution. The UI tracks active states per segment, allowing users to build large prompt batches while selectively running subsets without needing to delete or re-enter data. Task variants are evaluated via `imageBatchVariant` and `isVideoBatchTask` checks [web/js/minimax_image_batch.js:13-16], ensuring that prompt groups map correctly to backend execution expectations.

Sources: `web/js/minimax_image_batch.js:1-40`

---

## Chunked Uploads and Media Integration

To handle large image, audio, and video reference assets within prompt groups, `minimax_image_batch.js` relies on helper utilities from `minimax_gen_timeline.js` (`fileForComfyUpload`, `safeUploadFilename`) [web/js/minimax_image_batch.js:37-38] and specialized audio handlers (`prepareLocalReferenceAudio`, `hasDuplicateReferenceAudio`) [web/js/minimax_image_batch.js:43-47]. 

Media files dropped or selected in the batch panel are normalized, validated against slot limits (`MAX_REFERENCE_IMAGES`, `MAX_REFERENCE_AUDIOS`, `MAX_REFERENCE_VIDEOS`) [web/js/minimax_image_batch.js:17-20], and routed through ComfyUI's upload endpoints prior to timeline serialization.

Sources: `web/js/minimax_image_batch.js:37-47`, `web/js/minimax_gen_timeline.js:1-40`

---

## UI Panel Sizing, Layout, and Prompt Mentions

The batch panel integrates deeply with adjacent UI modules:
- **Prompt Mentions**: Text input fields within prompt groups are wired using `wirePromptImageMentions()` and refreshed via `refreshPromptTokenEditors()`, with cleanup handled by `teardownPromptImageMentions()` [web/js/minimax_image_batch.js:40].
- **LoRA Integration**: Segment-specific LoRA configuration sections are rendered via `createLoraSection()` imported from `minimax_segment_loras.js` [web/js/minimax_image_batch.js:4].
- **Internationalization**: All labels, tooltips, and structural strings utilize the `t()` translation function from `minimax_i18n.js` [web/js/minimax_image_batch.js:41].
- **Panel Sizing & Layout**: The panel dynamically adjusts its dimensions and grid view based on the active task type, canvas multiples (`MINIMAX_CANVAS_MULTIPLE`) [web/js/minimax_image_batch.js:22], and media grid slots (`R2V_PICTURE_SLOTS`) [web/js/minimax_image_batch.js:51].

Sources: `web/js/minimax_image_batch.js:1-48`

---

# Page: FL2V Shot Workbench

# FL2V Shot Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_fl2v.js

</details>



## Purpose and Scope

The FL2V Shot Workbench (`web/js/minimax_fl2v.js`) provides a specialized timeline interface for configuring first-to-last frame (FL2V) video generation tasks in ComfyUI_MiniMaxH3_Director. It manages explicit shot groups where each shot represents an atomic transition defined by a starting image (`startImage`), an ending image (`endImage`), a duration in seconds, per-shot prompts, and continuity settings. This document details the layout architecture, data models, drag-and-drop interactions, thumbnail management, and the flattening process that converts shot workbenches into backend-compatible segment arrays.

Sources: `[web/js/minimax_fl2v.js:1-100]()`

---

## Workbench UI Layout and Styles

The workbench user interface is defined by the CSS template string `FL2V_STYLES` `[web/js/minimax_fl2v.js:26-86]()`, which injects layout rules into the ComfyUI extension DOM. The layout separates live sample monitors, shot configuration containers, slot grids, and prompt details.

```
+---------------------------------------------------------------------------------+
|                                FL2V_STYLES                                      |
|  .bd-fl2v-workbench -> .bd-live-sample (live preview)                           |
|                    -> .bd-fl2v-shots (shot container grid)                      |
|                       -> .bd-fl2v-shot (individual shot card)                   |
|                          -> .bd-fl2v-shot-head (drag handle, continuity)        |
|                          -> .bd-fl2v-slots (start & end image drop slots)       |
|                          -> .bd-fl2v-shot-foot (duration input, metadata)       |
+---------------------------------------------------------------------------------+
```

Sources: `[web/js/minimax_fl2v.js:26-86]()`

---

## Shot Data Model and Slot Management

Each shot entity maintained within the workbench represents a discrete interval in the timeline. A shot configuration contains:
- `startImage`: Optional reference image string for the start frame.
- `endImage`: Optional reference image string for the end frame (omission transitions the shot toward text-to-video or pure forward generation).
- `durationSec`: Shot duration, validated against boundaries provided by `minDurationSec` and `maxDurationSec` `[web/js/minimax_fl2v.js:16-17]()`.
- `continuity`: Boolean state determining whether the shot inherits motion or visual context from the preceding segment, integrated with `isSegmentContinuityFromPrev` `[web/js/minimax_fl2v.js:14]()`.

Slots within each shot card are managed via `.bd-fl2v-slot` elements that switch between empty placeholders (`.ph`) and active thumbnail states (`.has-img`) when an asset is assigned `[web/js/minimax_fl2v.js:56-65]`. Clear buttons (`.x`) are positioned outside the draggable zone to prevent HTML5 drag-and-drop event capture conflicts `[web/js/minimax_fl2v.js:66-73]`.

Sources: `[web/js/minimax_fl2v.js:1-100]()`

---

## Drag-and-Drop and File Ingestion

The workbench supports drag-and-drop operations for assigning images to start and end slots, alongside click-to-pick workflows. When media files are dropped onto a slot, utility functions such as `fileForComfyUpload` `[web/js/minimax_fl2v.js:22]()` process the file payloads for upload through ComfyUI's API infrastructure `[web/js/minimax_fl2v.js:7]()`.

```mermaid
graph TD
    UserDrop[""User Drop Event on .bd-fl2v-slot""] --> ProcessFile[""fileForComfyUpload()""]
    ProcessFile --> ApiUpload[""ComfyUI api.js Upload""]
    ApiUpload --> AssignSlot[""Update Shot slot property startImage/endImage""]
    AssignSlot --> RenderThumb[""Render Thumbnail in DOM img tag""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space — Media Drop and Slot Assignment Flow*

Sources: `[web/js/minimax_fl2v.js:7-25]`, `[web/js/minimax_fl2v.js:56-65]()`

---

## Flattening Shots to Segments and Keyframes

To interface with the core execution engine and planning routines (`build_director_plan`), the FL2V Shot Workbench flattens individual shots into standard segment structures and keyframe definitions. Duration values are translated into frame counts using `durationToMiniMaxFrames` `[web/js/minimax_fl2v.js:12]()` and bounded by `preferredDurationSecFromFrames` `[web/js/minimax_fl2v.js:19]`. Task keys are resolved using `resolveTaskKey` `[web/js/minimax_fl2v.js:20]()` based on whether start or end images are present.

```mermaid
graph TD
    WorkbenchState[""FL2V Shot Workbench State (Shots Array)""] --> FlattenLoop[""Iterate over Shot Entities""]
    FlattenLoop --> ResolveTask[""resolveTaskKey(shot)""]
    FlattenLoop --> CalcFrames[""durationToMiniMaxFrames(durationSec)""]
    ResolveTask --> BuildSegment[""Construct Typed SegmentPlan Dictionary""]
    CalcFrames --> BuildSegment
    BuildSegment --> DirectorPlan[""Backend DirectorPlan / timeline_data JSON""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Data Flow for Shot Workbench Flattening into Timeline Segments*

Sources: `[web/js/minimax_fl2v.js:9-24]()`

---

# Page: Prompt Token Mentions and Frame Math

# Prompt Token Mentions and Frame Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_gen_timeline.js
- web/js/minimax_prompt_mentions.js

</details>



## Purpose and Scope
This section details the frontend implementation of prompt token mentions (`web/js/minimax_prompt_mentions.js`) and the core generation math utilities (`web/js/minimax_gen_timeline.js`). The prompt mentions subsystem provides an interactive contenteditable editor that translates user-facing atomic token chips (`<Picture N>`, `<Video K>`, `<Audio J>`) into the canonical MiniMax tag string required by the backend. The generation timeline helpers enforce grid constraints, computing exact frame counts via the official MiniMax alignment formula and scaling canvas resolutions against a standard multiple of 32.

---

## 1. Prompt Token Mentions and Contenteditable Chips (`minimax_prompt_mentions.js`)

The prompt mention editor decouples the user-facing visual representation from the underlying text payload. Canonical storage is always maintained as an official MiniMax tag string within a hidden textarea (`bd-token-source`), while the visible surface is rendered inside a contenteditable container (`bd-token-editor`) that manages atomic styling and token chips [web/js/minimax_prompt_mentions.js:1-5]().

### Core DOM Structure and Styling
The editor wraps a hidden textarea and an editable div alongside a dynamic resizing handle [web/js/minimax_prompt_mentions.js:39-67](). Tokens are styled as inline flex containers (`.bd-token`) supporting image, video, and audio variations (`.bd-token-image`, `.bd-token-video`, `.bd-token-audio`) with dedicated status classes like `.is-missing` for broken references [web/js/minimax_prompt_mentions.js:83-114]().

### The @-Mention Popup Menu
When a user types `@` inside the contenteditable editor, an absolute-positioned dropdown menu (`.bd-mention-menu`) is invoked [web/js/minimax_prompt_mentions.js:23-37](). This menu lists available reference assets (pictures, videos, audios) loaded from the director state, rendering custom thumbnail previews and asset metadata.

```mermaid
title "Natural Language Space to Code Entity Space: Mention and Token Flow"
graph TD
    User["User Types '@' in UI"] -->|Triggers| MentionMenu["bd-mention-menu DOM Element"]
    MentionMenu -->|Selects Asset| InsertToken["insertToken() / bd-token Element"]
    InsertToken -->|Updates Contenteditable| TokenEditor["bd-token-editor Contenteditable Div"]
    TokenEditor -->|Syncs Value| TokenSource["bd-token-source Hidden Textarea"]
    TokenSource -->|Sends Canonical Text| Backend["Backend Task Prompts & Executor"]

    subclass["Code Entities"]
    click MentionMenu "web/js/minimax_prompt_mentions.js"
    click TokenEditor "web/js/minimax_prompt_mentions.js"
    click TokenSource "web/js/minimax_prompt_mentions.js"
```
Sources: [web/js/minimax_prompt_mentions.js:1-141]()

---

## 2. Frame Math and Resolution Alignment (`minimax_gen_timeline.js`)

The `minimax_gen_timeline.js` module supplies the mathematical foundation for task generation parameters, enforcing canvas constraints and mapping user-facing duration intents to official MiniMax frame grids.

### Canvas Multiples and Resolution Selectors
MiniMax H3 nodes require spatial dimensions to align with a canvas multiple of `32` (`MINIMAX_CANVAS_MULTIPLE`) [web/js/minimax_gen_timeline.js:5-6](). The `resolutionFromSelector` helper computes target widths and heights based on aspect ratios defined in `RESOLUTION_ASPECTS`, megapixel allocations (`DEFAULT_MEGAPIXELS = 0.4`), and spatial snapping [web/js/minimax_gen_timeline.js:9-18, 149-164]().

### Official Frame Count Formula
To comply with model architecture requirements, user duration intents are translated into aligned frame counts using the official MiniMax formula [web/js/minimax_gen_timeline.js:85-98](). 

The formula guarantees that frame counts snap to increments satisfying `n % 17 === 5`:
$$\text{frames} = \max(5, \text{round}(a \times fps)) + \left(5 - (\max(5, \text{round}(a \times fps)) \pmod{17})\right) \pmod{17}$$

where $a$ is the duration in seconds.

```mermaid
title "Natural Language Space to Code Entity Space: Frame Math Pipeline"
graph TD
    UserDuration["User Duration Intent (seconds)"] -->|Calls| DurationFunc["durationToMiniMaxFrames()"]
    DurationFunc -->|Applies Formula| SnapMath["alignMiniMaxFrameCount() (n % 17 == 5)"]
    SnapMath -->|Outputs Aligned Frames| TimelineJson["SegmentPlan Frame Target"]
    
    AspectInput["Aspect Ratio & Megapixels"] -->|Calls| ResFunc["resolutionFromSelector()"]
    ResFunc -->|Applies Multiple| CanvasSnap["snapResolutionDim() (Multiple = 32)"]
    CanvasSnap -->|Outputs Dimensions| WidthHeight["width & height Tensor Specs"]

    subclass["Code Entities"]
    click DurationFunc "web/js/minimax_gen_timeline.js"
    click SnapMath "web/js/minimax_gen_timeline.js"
    click ResFunc "web/js/minimax_gen_timeline.js"
    click CanvasSnap "web/js/minimax_gen_timeline.js"
```
Sources: [web/js/minimax_gen_timeline.js:1-166]()

---

# Page: Auxiliary UI Modules

# Auxiliary UI Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_external_witness.js
- web/js/minimax_pack.js
- web/js/minimax_ref_audio.js
- web/js/minimax_refine.js
- web/js/minimax_segment_loras.js

</details>



## Purpose and Scope
This section details the auxiliary frontend JavaScript modules in `web/js/` that support specialized editor workflows within the ComfyUI_MiniMaxH3_Director plugin. These modules handle refine node configuration and parameter migration (`minimax_refine.js`), external group cache-invalidation witnessing (`minimax_external_witness.js`), per-segment LoRA management (`minimax_segment_loras.js`), reference audio selection and chunked preparation (`minimax_ref_audio.js`), and package import/export archiving (`minimax_pack.js`).

Sources: `web/js/minimax_refine.js:1-14`, `web/js/minimax_external_witness.js:1-36`, `web/js/minimax_segment_loras.js:1-12`, `web/js/minimax_ref_audio.js:1-24`, `web/js/minimax_pack.js:1-5`

---

## 1. Refine Node UI & Parameter Migration
The refine node interface (`MiniMaxH3DirectorRefine`) provides canvas widget controls mirroring the primary director output bar, allowing multi-pass upscaling and latent refinement. 

Key functions handle parameter validation and backward compatibility for workflows created across different version iterations:
- `migrateRefineWidgetOrder()`: Validates sampler names against `SAMPLER_HINTS`, clamps pass counts, and enforces default upscale methods (`h3_latent`) [web/js/minimax_refine.js:118-131]().
- `migrateLegacyPrePassesValues()`: Detects legacy workflows where the `passes` widget was absent, shifting values (`seed_mode`, `aspect_ratio`, `megapixels`, `width`, `height`) into their proper slots [web/js/minimax_refine.js:133-164]().
- `setWidgetVisible()`: Dynamically toggles widget layout visibility and overrides `computeSize()` to collapse hidden elements cleanly [web/js/minimax_refine.js:41-70]().

Sources: `web/js/minimax_refine.js:14-164`

---

## 2. External Director Group Witness
When external graph-wired `i2v_groups` or `r2v_groups` are connected to the Director, segment definitions live outside the static timeline UI JSON. To prevent cache-status mismatches, `minimax_external_witness.js` generates a deterministic structural digest (`externalGroupsWitness`) that travels inside the `timeline_data` payload [web/js/minimax_external_witness.js:1-38]().

The witness collects:
1. Upstream node topology and live widget states connected to group inputs [web/js/minimax_external_witness.js:11-14]().
2. A plan-relevant projection of the timeline payload (`timelineProjection`) [web/js/minimax_external_witness.js:11-14]().
3. Per-segment run metadata derived via `groupSpecsProvider` [web/js/minimax_external_witness.js:11-14]().

Facets (`wiring`, `prompt`, `length`, `media`, `other`) bucket changes so the cache status panel can pinpoint exact discrepancy causes [web/js/minimax_external_witness.js:21-27]().

```mermaid
graph TD
    A["minimax_timeline.js"] -->| "setExternalGroupSpecsProvider" | B["minimax_external_witness.js"]
    B -->| "collectExternalGroupsWitness()" | C["timeline_data Payload"]
    C -->| "Sent to Backend" | D["segment_cache.py Check"]
    D -->| "Cache Hit / Miss" | E["UI Status Indicator"]

    sub: "Sources: web/js/minimax_external_witness.js:1-93"
```
Sources: `web/js/minimax_external_witness.js:1-93`

---

## 3. Per-Segment LoRAs
The segment LoRA manager (`minimax_segment_loras.js`) allows individual timeline segments to maintain custom LoRA stacks (`segment.loras = [{name, strength, active}]`) [web/js/minimax_segment_loras.js:1-12](). 

- `loraNames()`: Queries ComfyUI's `/object_info/LoraLoader` endpoint to retrieve available safetensors files [web/js/minimax_segment_loras.js:28-39]().
- `loraInfo()`: Fetches sidecar metadata, preview images/videos, and trigger words from `/minimax/director/lora_previews` [web/js/minimax_segment_loras.js:42-59]().
- `makeThumb()`: Renders thumbnail elements with fallback initials (`loraInitials`) and hover-playback for video previews [web/js/minimax_segment_loras.js:150-191]().

Sources: `web/js/minimax_segment_loras.js:1-191`

---

## 4. Reference Audio Picker & Extraction
The reference audio module (`minimax_ref_audio.js`) handles audio/video source validation, chunked upload streaming for large files, and audio extraction from existing timeline videos.

- `isReferenceAudioSourceFile()`: Validates MIME types and file extensions against supported audio/video formats (`.wav`, `.mp3`, `.mp4`, etc.) [web/js/minimax_ref_audio.js:7-23]().
- `prepareLocalReferenceAudio()`: Uploads files under `COMFY_UPLOAD_SOFT_LIMIT` directly via `/upload/image`, or streams larger files in 8MB chunks through `/minimax/director/prepare_reference_audio_chunk` [web/js/minimax_ref_audio.js:40-85]().
- `extractReferenceAudioFromExistingVideo()`: Posts video reference metadata to `/minimax/director/extract_reference_audio` to generate isolated reference audio tracks [web/js/minimax_ref_audio.js:87-103]().

Sources: `web/js/minimax_ref_audio.js:1-116`

---

## 5. Director Pack Import/Export UI
The pack UI (`minimax_pack.js`) bundles timeline JSON scripts with local reference assets into self-contained `*.mmxpack.zip` archives.

- `exportDirectorPack()`: Collects timeline payloads and global parameters (`collectPackWidgets`), performs a dry-run preview against `/minimax/director/export_pack`, warns users if archives exceed `LARGE_PACK_BYTES` (500MB), and initiates browser downloads [web/js/minimax_pack.js:117-165]().
- `importDirectorPack()`: Opens a file picker, inspects archive size, and uploads smaller files directly or streams oversized zip files via `uploadZipChunked()` [web/js/minimax_pack.js:91-115, 167-180]().

```mermaid
graph TD
    A["minimax_pack.js exportDirectorPack()"] -->| "POST /minimax/director/export_pack" | B["director/pack.py Backend"]
    B -->| "Zip Archive / Base64" | C["downloadBlob()"]
    D["importDirectorPack()"] -->| "Pick Zip File" | E["uploadZipChunked()"]
    E -->| "POST /minimax/director/upload_chunk" | F["Server Chunk Assembly"]
    F -->| "POST /minimax/director/import_pack" | G["Timeline & Asset Restoration"]

    sub: "Sources: web/js/minimax_pack.js:91-180"
```
Sources: `web/js/minimax_pack.js:1-214`

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_i18n.js

</details>



The internationalization (i18n) subsystem manages multi-language user interface rendering, supporting Chinese (`ZH`) and English (`EN`) localization. It provides persistent locale storage in browser `localStorage`, a centralized dictionary structure (`ZH`), translation lookup functions (`t()`), DOM internationalization application helpers (`applyI18nDom`), and task/aspect label mapping helpers [web/js/minimax_i18n.js:1-3].

---

## 1. Dictionary Layout and Structure

The internationalization module stores localization dictionaries as nested string key-value maps. Keys follow a dot-notation namespace convention corresponding to UI component categories, such as toolbar actions (`toolbar.*`), tooltips (`tooltip.*`), output configurations (`output.*`), batch settings (`batch.*`), and panels (`panel.*`) [web/js/minimax_i18n.js:5-148].

```mermaid
title "Natural Language Space to Code Entity Space: I18n Dictionaries"
graph TD
    NL1[""UI Text (Chinese/English)""] --> CE1[""web/js/minimax_i18n.js: ZH / EN Dictionaries""]
    NL2[""Storage Key Name""] --> CE2[""web/js/minimax_i18n.js: LOCALE_STORAGE_KEY""]
    NL3[""Translation Lookup""] --> CE3[""web/js/minimax_i18n.js: t() Function""]
    NL4[""DOM Mutation""] --> CE4[""web/js/minimax_i18n.js: applyI18nDom()""]

    CE1 --> CE3
    CE2 --> CE3
    CE3 --> CE4

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: [web/js/minimax_i18n.js:1-148]()

---

## 2. Locale Persistence and State Management

Locale persistence is anchored by the export constant `LOCALE_STORAGE_KEY`, which is set to `"mmx_director_ui_locale"` [web/js/minimax_i18n.js:3]. When a user toggles languages via the toolbar (e.g., clicking `toolbar.langToggle`), the active locale state is written to the browser's `localStorage` under this key. Upon subsequent initialization, the UI reads the stored locale preference to load the appropriate dictionary (`ZH` or `EN`) without resetting user workspace context.

```mermaid
title "Locale Persistence and State Flow"
graph TD
    A[""User Click langToggle""] --> B[""Update Active Locale State""]
    B --> C[""Persist to localStorage LOCALE_STORAGE_KEY""]
    C --> D[""Trigger applyI18nDom()""]
    D --> E[""Re-render UI Labels & Tooltips""]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: [web/js/minimax_i18n.js:3-23]()

---

## 3. Translation Functions and DOM Helpers

The runtime translation subsystem exposes core utilities to query dictionary values and inject them into the Document Object Model (DOM):
* **`t(key)`**: Retrieves the localized string for a given dot-notation key from the active dictionary. If a key is missing, it falls back to the key string itself or a default fallback.
* **`applyI18nDom(rootNode)`**: Scans the provided DOM subtree (or document root), locating elements flagged with translation attributes (e.g., data-i18n or title keys) and updating their text content or tooltips dynamically using `t()`.

Sources: [web/js/minimax_i18n.js:1-148]()

---

## 4. Task, Aspect, and Helper Label Mappings

To maintain consistency across timeline cards, batch panels, and export dialogues, specialized helper mappings translate backend enumeration values into human-readable labels:
* **Task Type Labels**: Maps internal identifiers (`t2v`, `i2v`, `fl2v`, `r2v`, `v2v`, `rv2v`) to localized descriptive strings.
* **Aspect Ratios & Resolutions**: Translates preset ratios and megapixels parameters (e.g., `output.megapixels`, `output.resolution`) [web/js/minimax_i18n.js:75-79].
* **Audio & Continuity Modes**: Provides localized labels for audio generation states (`output.audio.generate`, `output.audio.source`, `output.audio.mute`) and segment continuity parameters (`output.segmentContinuity`, `output.continuityMode`) [web/js/minimax_i18n.js:82-108].

Sources: [web/js/minimax_i18n.js:74-112]()

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .comfyignore
- .github/workflows/publish.yml

</details>



This page provides a high-level overview of the repository tooling, packaging configuration, continuous integration workflows, testing setups, and documentation assets for `ComfyUI_MiniMaxH3_Director`. 

As a PARENT page, this section introduces the core infrastructure components and links to dedicated child pages for deep technical details.

---

## Overview of Repository Tooling

The infrastructure layer coordinates how the extension is packaged for distribution, published to the official Comfy registry, excluded from runtime caches via ignore rules, tested, and documented. 

```mermaid
graph TD
    "PublishWorkflow"["github/workflows/publish.yml"] -->|triggers| "PublishAction"["Comfy-Org/publish-node-action"]
    "IgnoreRules"[" .comfyignore "] -->|filters| "DistributionArchive"["pyproject.toml"]
    "TestSubsystem"["tests/test_audio_io.py"] -->|validates| "AudioIO"["lib/audio_io.py"]
    "Documentation"["docs/r2v-source-audio.md"] -->|informs| "UserGuides"["Wiki/UI"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 8.1: Infrastructure and Tooling Component Mapping.*

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

## 8.1 Packaging and CI

Distribution and publishing are managed through standard metadata configurations and automated GitHub Actions workflows. The repository defines packaging rules in `pyproject.toml`, ensures clean archives using `.comfyignore` and `.gitignore`, and automates registry deployments when changes land on the `main` branch.

- **Publish Workflow**: The CI pipeline defined in [.github/workflows/publish.yml:1-37]() checks for a configured `REGISTRY_ACCESS_TOKEN` secret and runs the `Comfy-Org/publish-node-action@main` action to publish the custom node package.
- **Exclusion Filters**: Files and directories such as development scratchpads (`.cursor/`), local segment caches (`.minimax_seg_cache/`), and temporary probe folders are filtered out of distribution archives via [.comfyignore:1-11]().

For deep technical details, configuration parameters, and publishing instructions, see [Packaging and CI](#8.1).

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

## 8.2 Tests and Docs

Automated tests and user documentation validate the reliability of underlying helper libraries and provide operational references for advanced task types (such as reference-to-video audio handling).

- **Test Suite**: Automated tests like `tests/test_audio_io.py` verify media processing routines, ensuring robust handling of audio tracks across different sampling rates and formats.
- **Documentation Assets**: The `docs/` directory contains supplementary markdown guides, such as `r2v-source-audio.md`, alongside reference screenshots illustrating workflow layouts and timeline configurations.

For a complete breakdown of test cases, execution commands, and documentation guides, see [Tests and Docs](#8.2).

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

# Page: Packaging and CI

# Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .comfyignore
- .github/workflows/publish.yml
- .gitignore
- LICENSE
- README_ZH.md
- director/__init__.py
- director/core_text_encode.py
- pyproject.toml

</details>



## Purpose and Scope
This page details the project infrastructure supporting packaging, version control exclusions, runtime cache isolation, and automated distribution of the `minimax-h3-director` custom node to the official Comfy Registry. The packaging subsystem relies on standard Python packaging standards via `pyproject.toml`, exclusion files (`.comfyignore`, `.gitignore`), and a GitHub Actions workflow that executes automated publishing [pyproject.toml:1-25](), [.comfyignore:1-11](), [.gitignore:1-34](), [.github/workflows/publish.yml:1-37]().

---

## 1. Project Configuration and Metadata (`pyproject.toml`)
The project metadata, build requirements, and Comfy registry parameters are declared in `pyproject.toml`. 

- **Project Definition**: Configures the package name as `minimax-h3-director`, specifies Python version compatibility (`>=3.10`), and sets up dynamic dependency resolution pointing directly to `requirements.txt` [pyproject.toml:1-15]().
- **Comfy Registry Extension (`[tool.comfy]`)**: Supplies metadata consumed by the Comfy Registry publishing tools, including the publisher ID (`aimixer`), display name (`MiniMax H3 Director`), and ComfyUI version requirement (`>=0.30.0`) [pyproject.toml:21-25]().

```toml
[project]
name = "minimax-h3-director"
description = "Multi-segment MiniMax H3 Director — official MiniMaxH3ImageToVideo / ReferenceToVideo pipeline."
version = "1.0.0"
requires-python = ">=3.10"
dynamic = ["dependencies"]

[tool.setuptools.dynamic]
dependencies = {file = ["requirements.txt"]}

[tool.comfy]
PublisherId = "aimixer"
DisplayName = "MiniMax H3 Director"
requires-comfyui = ">=0.30.0"
```

Sources: [pyproject.toml:1-25]()

---

## 2. File Exclusions and Workspace Cleansing
To prevent local development artifacts, debug dumps, and large runtime caches from bloating version control or published registry archives, the repository uses two exclusion filters:

### `.gitignore`
Restricts local workspace tracking. It excludes Python compilation artefacts (`__pycache__/`, `*.py[cod]`), IDE configurations (`.idea/`, `.vscode/`), local agent directories (`.cursor/`), and heavy local disk caches such as `.minimax_seg_cache/` and `.bernini_seg_cache/` [.gitignore:1-34](). Temporary seam analysis dumps (`_seam_probe/`) are also ignored [.gitignore:29-32]().

### `.comfyignore`
Controls what files are packaged when publishing to the Comfy Registry. It explicitly strips development-only directories like `.github/`, `.cursor/`, seam probe folders, and local runtime segment caches from the published artifact archive [.comfyignore:1-11]().

```mermaid
graph TD
  SourceRepo["Source Repository"] --> GitIgnore[".gitignore"]
  SourceRepo --> ComfyIgnore[".comfyignore"]
  GitIgnore --> LocalDev["Local Workspace (ignores .minimax_seg_cache, .cursor, etc.)"]
  ComfyIgnore --> PublishedArchive["Published Node Archive (excludes .github, caches, probes)"]
  PyProject["pyproject.toml"] --> PublishedArchive
```

Sources: [.gitignore:1-34](), [.comfyignore:1-11]()

---

## 3. Automated Registry Publication (`publish.yml`)
The GitHub Actions workflow defined in `.github/workflows/publish.yml` automates the release of the custom node to the Comfy Registry whenever updates are pushed to the `main` branch or triggered manually [.github/workflows/publish.yml:1-10]().

### Workflow Execution Steps
1. **Trigger Phase**: Activated on `workflow_dispatch` or `push` to `main` restricted to changes affecting `pyproject.toml` [.github/workflows/publish.yml:2-9]().
2. **Token Verification**: Checks if the `REGISTRY_ACCESS_TOKEN` secret is configured in the repository settings [.github/workflows/publish.yml:17-28](). If missing, the workflow logs a notice and skips publishing safely.
3. **Checkout**: Checks out the repository source code using `actions/checkout@v7` [.github/workflows/publish.yml:29-31]().
4. **Registry Publish**: Invokes the official `Comfy-Org/publish-node-action@main` action, transmitting the package using the stored access token [.github/workflows/publish.yml:32-37]().

```mermaid
graph TD
  Push["git push to main"] --> Workflow["GitHub Action publish.yml"]
  Workflow --> TokenCheck["Check REGISTRY_ACCESS_TOKEN"]
  TokenCheck -->|Present| Checkout["actions/checkout@v7"]
  Checkout --> PublishAction["Comfy-Org/publish-node-action@main"]
  PublishAction --> Registry["Comfy Registry"]
```

Sources: [.github/workflows/publish.yml:1-37]()

---

# Page: Tests and Docs

# Tests and Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- director/h3_context_patches.py
- docs/r2v-source-audio.md
- docs/screenshot.png
- lib/audio_io.py
- tests/test_audio_io.py

</details>



## Overview and Scope

This page details the testing infrastructure and documentation assets provided within the ComfyUI MiniMaxH3 Director codebase. Specifically, it covers the automated audio input/output test suite located in `tests/test_audio_io.py`, the architectural and behavioral documentation found in `docs/r2v-source-audio.md`, and visual interface documentation references such as `docs/screenshot.png`.

---

## 1. Automated Testing Suite (`tests/`)

The test suite validates media processing routines, ensuring that audio sample rate handling, channel parsing, and fallback mechanisms remain robust against format variations. The primary test module is `tests/test_audio_io.py`.

### Test Architecture and `AudioSampleRateTests`

The test suite relies on `unittest` and requires external `ffmpeg` and `ffprobe` binaries on the system path [tests/test_audio_io.py:14-15](). 

Key components of `tests/test_audio_io.py`:
* **Temporary Workspace (`setUp`)**: Initializes a temporary directory managed via `tempfile.TemporaryDirectory` and cleaned up automatically [tests/test_audio_io.py:16-18]().
* **Synthetic Tone Generator (`make_tone`)**: Generates 2-second 440 Hz sine wave PCM WAV files across configurable sample rates (`16000`, `24000`, `32000`, `44100`, `48000`) and channel counts (`1` or `2`) [tests/test_audio_io.py:20-30]().
* **Spectral Assertion (`assert_tone`)**: Asserts that loaded audio dictionaries match expected sample rates, tensor shapes `(1, channels, samples)`, and verifies peak frequency using Fast Fourier Transform (`np.fft.rfft`) [tests/test_audio_io.py:32-41]().

```mermaid
title "Test Suite to Code Execution Mapping"
graph TD
    TestClass["AudioSampleRateTests"] -->|setUp| TempDir["tempfile.TemporaryDirectory"]
    TestClass -->|make_tone| WAVGen["lib/audio_io.py WAV Writer"]
    TestClass -->|test_native_rate_preserves_duration_and_pitch| LoadRef["lib/audio_io.py:load_reference_audio"]
    TestClass -->|test_missing_probe_resamples_to_declared_fallback_rate| MockFFProbe["unittest.mock.patch.object(audio_io, 'ffprobe_bin')"]
    LoadRef --> AssertTone["assert_tone (FFT Peak 440Hz Check)"]
    MockFFProbe --> LoadRef
```

Sources: [tests/test_audio_io.py:1-56]()

### Specific Test Cases

1. **`test_native_rate_preserves_duration_and_pitch`**: Iterates through multiple native sample rates and mono/stereo configurations, verifying that `audio_io.load_reference_audio()` correctly preserves sample rates, duration, and pitch without unintended stretching [tests/test_audio_io.py:42-48]().
2. **`test_missing_probe_resamples_to_declared_fallback_rate`**: Mocks `audio_io.ffprobe_bin` to return `None`, simulating environments lacking `ffprobe`, and verifies that the loader falls back gracefully to standard rates [tests/test_audio_io.py:49-53]().

Sources: [tests/test_audio_io.py:42-53]()

---

## 2. Documentation and R2V Source Audio Design (`docs/`)

The `docs/` directory maintains technical notes addressing specific subsystem repairs, design choices, and user workflows. A core document is `docs/r2v-source-audio.md`, which details the implementation of reference-to-video (`r2v`) source audio preservation.

### R2V Source Audio Architecture

Historically, `r2v` tasks silently fell back to `generate` mode for audio, forcing model-generated audio output regardless of user settings. `docs/r2v-source-audio.md` outlines the root causes across layers and their fixes [docs/r2v-source-audio.md:1-20]().

| Layer | Root Cause | Resolution |
| :--- | :--- | :--- |
| **Backend** | `VIDEO_EDIT_AUDIO_TASKS` restricted to `v2v`/`rv2v`; `resolve_audio_mode()` forced `r2v` source to `generate` [docs/r2v-source-audio.md:9]() | Added `r2v` to the source audio whitelist |
| **Frontend** | Audio dropdown menus hidden for non-v2v/rv2v tasks [docs/r2v-source-audio.md:10]() | Enabled audio selectors for `r2v` task types |
| **Extraction** | `r2v` lacked source video timelines, preventing audio extraction [docs/r2v-source-audio.md:11]() | Fallback to segment-associated reference audio when source video is absent [docs/r2v-source-audio.md:17]() |
| **Format** | Mismatched sample rates caused speed distortions (e.g., 16kHz played at 44.1kHz) [docs/r2v-source-audio.md:12]() | Normalize audio streams to 44.1kHz stereo prior to muxing [docs/r2v-source-audio.md:18]() |

```mermaid
title "R2V Source Audio Pipeline and Documentation Mapping"
graph TD
    DocGuide["docs/r2v-source-audio.md"] --> ModeResolve["resolve_audio_mode"]
    ModeResolve --> TaskWhitelist["VIDEO_EDIT_AUDIO_TASKS"]
    TaskWhitelist --> AudioExtract["lib/audio_io.py extraction"]
    AudioExtract --> AudioVAE["MiniMaxH3ReferenceToVideo._encode_ref_audio"]
    AudioVAE --> NormMux["FFmpeg 44100Hz Stereo Normalization & Muxing"]
```

Sources: [docs/r2v-source-audio.md:1-37]()

### Dual-Channel Reference Audio Modes

The documentation establishes two distinct processing paths for reference audio during execution:

* **`generate` (Default)**: Audio is synthesized by the model via AV latent decoding, while reference audio acts purely as a condition to drive lip synchronization and rhythm [docs/r2v-source-audio.md:21-26]().
* **`source`**: Reference audio is muxed directly into the final output as raw WAV data, while simultaneously functioning as conditioning to align visual mouth movements [docs/r2v-source-audio.md:21-27]().

Sources: [docs/r2v-source-audio.md:21-37]()

---

## 3. Visual Documentation Assets (`docs/screenshot.png`)

`docs/screenshot.png` provides a canonical visual reference of the ComfyUI MiniMax H3 Director node layout and timeline web interface. It is packaged within repository documentation to illustrate proper node wiring, widget positioning, and UI state during release publications and wiki maintenance.

Sources: [docs/screenshot.png:1-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_EN.md
- director/plan.py
- director/segment_cache.py
- web/js/minimax_i18n.js

</details>



This page provides definitions, technical scopes, and code pointers for core concepts, data structures, subsystem names, and UI features across the ComfyUI_MiniMaxH3_Director codebase.

---

## 1. Core Plans and Task Keys

### Director Plan
The high-level execution script parsed from frontend timeline JSON. It encapsulates global timeline settings, render parameters, and a sequence of individual segment plans.
- **Code Pointers**: `director/plan.py:1-100` [director/plan.py]()
- **Sources**: `director/plan.py`

### SegmentPlan
A typed dataclass representing an individual chunk of the timeline to be processed by the sampling engine. It contains prompt texts, task types, start/end frames, reference assets, and per-segment LoRA configurations.
- **Code Pointers**: `director/plan.py:175-250` [director/plan.py]()
- **Sources**: `director/plan.py`

### Task Keys (`t2v` / `i2v` / `fl2v` / `r2v` / `v2v` / `rv2v` / `t2i` / `i2i` / `r2i`)
String identifiers defining the generation mode for a timeline segment or group:
- `t2v`: Text-to-Video (uses `fl2va` UNET)
- `i2v`: Image-to-Video (uses `fl2va` UNET)
- `fl2v`: First/Last Frame to Video (uses `fl2va` UNET)
- `r2v`: Reference-to-Video / Material Group (uses `ref2va` UNET)
- `v2v`: Video-to-Video source editing (uses `ref2va` UNET)
- `rv2v`: Reference-guided Video-to-Video (uses `ref2va` UNET)
- `t2i` / `i2i` / `r2i`: Image-domain reference tasks where applicable.
- **Code Pointers**: `lib/task_prompts.py:1-50` [lib/task_prompts.py]()
- **Sources**: `lib/task_prompts.py`

### Edit Mode
The scope mode of timeline editing in the UI (e.g., Global mode vs. Segment mode), dictating whether property changes affect all segments or only the currently selected segment.
- **Code Pointers**: `web/js/minimax_timeline.js:1-120` [web/js/minimax_timeline.js]()
- **Sources**: `web/js/minimax_timeline.js`

### Run Selection
A filtering mechanism enabling users to selectively sample specific segments or prompt groups while skipping others (using cache or source passthrough for unselected items during full exports).
- **Code Pointers**: `director/plan.py:100-180` [director/plan.py]()
- **Sources**: `director/plan.py`

---

```mermaid
graph TD
    A["Frontend UI Timeline JSON"] -->|parse_director_plan| B["Director Plan"]
    B --> C["SegmentPlan List"]
    C -->|task_key lookup| D["Task Types (t2v, i2v, fl2v, r2v, v2v, rv2v)"]
    C -->|run_select filter| E["Execution Pipeline"]

    subgraph CodeSpace
        B
        C
        D
        E
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Sources: `director/plan.py`, `lib/task_prompts.py`*

---

## 2. Execution, Continuity, and Sampling

### Segment Continuity
A feature that injects the tail frames and generated audio of the preceding segment into the current segment's sampling context to maintain visual and auditory flow across hard cuts.
- **Code Pointers**: `director/h3_motion_context.py:1-80` [director/h3_motion_context.py]()
- **Sources**: `director/h3_motion_context.py`

### Motion Context
The subsystem managing overlap window extraction, latent padding, and phase-align trimming for continuous multi-segment generation.
- **Code Pointers**: `director/h3_motion_context.py:81-160` [director/h3_motion_context.py]()
- **Sources**: `director/h3_motion_context.py`

### Guide + Redraw
A continuity mode (`continue`) where the previous segment's tail serves as a motion initial value (latent base) rather than a rigid official Guide, applying a controlled redraw magnitude to blend seams.
- **Code Pointers**: `director/h3_motion_context.py:161-240` [director/h3_motion_context.py]()
- **Sources**: `director/h3_motion_context.py`

### SelfLift
A progressive first-pass sampling extension (`director/selflift/`) that breaks generation into a low-resolution prefix, a 3D lift stage, and a high-resolution tail on the Director canvas using Euler sampling.
- **Code Pointers**: `director/selflift/__init__.py:1-50` [director/selflift/__init__.py]()
- **Sources**: `director/selflift/__init__.py`

### Low Carry
The state propagation mechanism in SelfLift that carries intermediate lower-resolution features forward to guide the high-resolution lift stages.
- **Code Pointers**: `director/selflift/` [director/selflift/]()
- **Sources**: `director/selflift/`

### Refine / Upscale
A second-pass sampling module supporting multiple modes (`refine`, `upscale`, `latent_upscale`), repeatable passes, and optional UNET model swaps (`refine_model`).
- **Code Pointers**: `director/refine_sampling.py:1-90` [director/refine_sampling.py]()
- **Sources**: `director/refine_sampling.py`

### Face Refine
A specialized processing pipeline (`director/face_refine/`) for face tracking, crop injection, secondary re-sampling, and seam-fade stitching back into full frames.
- **Code Pointers**: `director/face_refine/__init__.py:1-60` [director/face_refine/__init__.py]()
- **Sources**: `director/face_refine/__init__.py`

### Semantic Bridge
An external model integration module that rewrites official conditioning tokens via a student MLP (applying RMS-norm and residual mixing) to adjust semantics (e.g., static layout vs. action ownership).
- **Code Pointers**: `director/semantic_bridge/__init__.py:1-70` [director/semantic_bridge/__init__.py]()
- **Sources**: `director/semantic_bridge/__init__.py`

---

```mermaid
graph TD
    A["Segment N Output Tail"] --> B["Motion Context Subsystem"]
    B -->|continuity_enabled| C["Segment N+1 Input Inject"]
    C --> D{"Continuity Mode"}
    D -->|guide| E["Official Guide Lock"]
    D -->|continue| F["Guide + Redraw Seam Blend"]
    
    subgraph ExecutionSpace
        B
        C
        E
        F
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: `director/h3_motion_context.py`*

---

## 3. Caching, Storage, and Infrastructure

### Director Pack
An archived bundle format (`*.mmxpack.zip`) containing `pack.json`, `timeline.json`, shared parameters, and asset group folders (`shared_params/`, `asset_groups/01/`, etc.) for lossless round-trip sharing.
- **Code Pointers**: `director/pack.py:1-100` [director/pack.py]()
- **Sources**: `director/pack.py`

### First-Pass Cache
The persistent disk caching tier that stores intermediate segment outputs to enable partial re-runs and fast timeline merging without re-sampling unmodified segments.
- **Code Pointers**: `director/segment_cache.py:1-90` [director/segment_cache.py]()
- **Sources**: `director/segment_cache.py`

### Segment Fingerprint
A deterministic hash derived from segment prompts, task keys, durations, reference asset counts, and source video identity to validate cache validity.
- **Code Pointers**: `director/segment_cache.py:91-180` [director/segment_cache.py]()
- **Sources**: `director/segment_cache.py`

### FFV1 Frames
Lossless video container format (`seg_XXXX.frames.mkv`) used for storing decoded frame tensors on disk with high fidelity and efficient read/write speeds.
- **Code Pointers**: `lib/frames_ffv1.py:1-60` [lib/frames_ffv1.py]()
- **Sources**: `lib/frames_ffv1.py`

### Handoff Metadata
JSON files (`.handoff.json`) storing state transition data between segments, ensuring continuity parameters match across re-runs.
- **Code Pointers**: `director/segment_cache.py` [director/segment_cache.py]()
- **Sources**: `director/segment_cache.py`

### External Groups
Nodes wired externally into the director (`i2v_groups` / `r2v_groups`) that override UI-defined material groups while participating in batching and run selection.
- **Code Pointers**: `nodes/director_common.py` [nodes/director_common.py]()
- **Sources**: `nodes/director_common.py`

### ExecutionBlocker
A helper utility used to halt node execution or raise explicit validation errors when required inputs or model configurations are invalid.
- **Code Pointers**: `nodes/director_common.py:50-120` [nodes/director_common.py]()
- **Sources**: `nodes/director_common.py`

### Cache Name
A user-defined string identifier (`cache_name`) specified in performance settings that customizes the segment disk cache storage subdirectory (`output/minimax_seg_cache/<name>_<node_id>/`).
- **Code Pointers**: `director/segment_cache.py:155-195` [director/segment_cache.py]()
- **Sources**: `director/segment_cache.py`

---

## 4. UI, Canvas, and Formatting

### Token Chips
Visual UI elements representing inline asset references (`<Picture N>`, `<Video K>`, `<Audio J>`) inside prompt input fields.
- **Code Pointers**: `web/js/minimax_prompt_mentions.js:1-90` [web/js/minimax_prompt_mentions.js]()
- **Sources**: `web/js/minimax_prompt_mentions.js`

### Mention Menu
The autocomplete popup triggered by typing `@` inside prompt editors to select and insert reference assets or variables.
- **Code Pointers**: `web/js/minimax_prompt_mentions.js:91-180` [web/js/minimax_prompt_mentions.js]()
- **Sources**: `web/js/minimax_prompt_mentions.js`

### Canvas Multiple (32)
The architectural constraint requiring video dimensions (width and height) to be exact multiples of 32 for compatibility with MiniMax VAE and UNET spatial requirements.
- **Code Pointers**: `lib/image_prep.py:1-50` [lib/image_prep.py]()
- **Sources**: `lib/image_prep.py`

### Frame Alignment Formula
Mathematical alignment rules ensuring frame counts match temporal patch requirements and latent stride constraints of the H3 architecture.
- **Code Pointers**: `web/js/minimax_gen_timeline.js:1-70` [web/js/minimax_gen_timeline.js]()
- **Sources**: `web/js/minimax_gen_timeline.js`

### TAE Preview
Tiny AutoEncoder (TAE) integration rendering live WebP previews during the sampling loop for real-time visual feedback.
- **Code Pointers**: `director/tae_preview.py:1-60` [director/tae_preview.py]()
- **Sources**: `director/tae_preview.py`

### Audio Modes
Execution choices governing audio generation behavior: generating new model audio (`generate`), retaining source audio (`source`), or outputting silence (`mute`).
- **Code Pointers**: `lib/audio_io.py:1-80` [lib/audio_io.py]()
- **Sources**: `lib/audio_io.py`

---

## Summary of Glossary Mapping

| Term Category | Key Entities / Modules | Primary Source Files |
|---|---|---|
| Plans & Tasks | `DirectorPlan`, `SegmentPlan`, Task Keys | `director/plan.py`, `lib/task_prompts.py` |
| Execution & Continuity | Segment Continuity, Motion Context, SelfLift | `director/h3_motion_context.py`, `director/selflift/` |
| Refinement & Bridges | Refine/Upscale, Face Refine, Semantic Bridge | `director/refine_sampling.py`, `director/face_refine/`, `director/semantic_bridge/` |
| Storage & Caching | Director Pack, First-Pass Cache, FFV1 Frames | `director/pack.py`, `director/segment_cache.py`, `lib/frames_ffv1.py` |
| UI & Geometry | Token Chips, Canvas Multiple (32), TAE Preview | `web/js/minimax_prompt_mentions.js`, `lib/image_prep.py`, `director/tae_preview.py` |

Sources: `director/plan.py`, `lib/task_prompts.py`, `director/h3_motion_context.py`, `director/selflift/__init__.py`, `director/refine_sampling.py`, `director/face_refine/__init__.py`, `director/semantic_bridge/__init__.py`, `director/pack.py`, `director/segment_cache.py`, `lib/frames_ffv1.py`, `web/js/minimax_prompt_mentions.js`, `lib/image_prep.py`, `director/tae_preview.py`, `lib/audio_io.py`