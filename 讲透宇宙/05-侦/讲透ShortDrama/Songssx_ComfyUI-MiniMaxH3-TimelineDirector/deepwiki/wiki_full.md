# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_CN.md
- __init__.py

</details>



ComfyUI-MiniMaxH3-TimelineDirector is a custom extension for ComfyUI that provides an interactive, clip-based timeline and advanced orchestration layer for the native MiniMax H3 Reference-to-Video model [README.md:1-83](). 

The core problem it solves is the native length constraint and reference management complexity of MiniMax H3. While the base H3 model generates fixed-duration video clips from references and prompts, long-form video production requires continuous multi-segment generation, audio-visual synchronization, drift control, and precise control over reference weighting across boundaries. Timeline Director solves this by introducing a clip-based timeline UI, material planning, direct AV-latent continuation, and memory-efficient segment streaming.

## Overall Node Topology

The core generation pipeline flows from material authoring through prompt bridging and encoding into finite segment execution [README_CN.md:110-111](). The primary node topology consists of four main architectural stages:

1. **Material Planner (`MiniMaxH3TimelinePlanner`)**: Manages the timeline EDL, clip positions, reference modes (`Fixed Guide`, `Editable Reference`, `Boundary Only`), prompt editing, and outputs a structured material plan and Omni media bundle [README_CN.md:99-102]().
2. **Omni Prompt Bridge (`MiniMaxH3OmniPromptBridge`)**: Interfacing node that forwards the Omni media bundle to external prompt-rewriting tools and extracts the `rewritten_prompt` [README_CN.md:103, 156-158]().
3. **Plan Encoder (`MiniMaxH3TimelineEncoder`)**: Takes the material plan and prompt data, translating timeline structures into internal conditioning tensors and frame metadata [README_CN.md:111]().
4. **Finite Segment Sampler (`MiniMaxH3FiniteSegmentSampler`) / Low-Memory Sampler**: Unrolls the multi-segment timeline into an acyclic execution graph, performing latent continuation, drift-control masking, Soft AV audio blending, and final synchronized assembly [README.md:11-15](), [README_CN.md:103-104]().

### Diagram: Core Node Topology and Code Entities

```mermaid
graph TD
    A["Material Planner \n (MiniMaxH3TimelinePlanner)"] -->|"Material Plan / Omni Bundle"| B["Omni Prompt Bridge \n (MiniMaxH3OmniPromptBridge)"]
    B -->|"Rewritten Prompt"| C["Plan Encoder \n (MiniMaxH3TimelineEncoder)"]
    A -->|"Segment Timing & References"| C
    C -->|"Expanded Plan & Conditions"| D["Finite Segment Sampler \n (MiniMaxH3FiniteSegmentSampler)"]
    D -->|"Final Synchronized Video/Audio"| E["ComfyUI Save Nodes"]
```
Sources: `[__init__.py:37-40]()`, `[README_CN.md:99-111]()`

### Diagram: Architectural Pipeline Mapping

```mermaid
graph LR
    subgraph Planning ["Planning Layer"]
    F1["Material Planner \n (minimax_h3_timeline_director.py)"]
    end
    subgraph Execution ["Segmented Generation Engine"]
    F2["Finite Segment Sampler \n (minimax_h3_finite_segments.py)"]
    F3["Low-Memory Video Sampler \n (segment_video_sampler.py)"]
    end
    subgraph Runtime ["Two-Stage Runtime"]
    F4["SelfLift Sampler \n (selflift_runtime.py)"]
    end
    F1 --> F2
    F1 --> F3
    F2 -.->|"Optional Two-Stage"| F4
```
Sources: `[__init__.py:26-33]`, `[CHANGELOG.md:12-16]()`

---

## Child Pages

For detailed technical specifications, implementation guides, and historical context, refer to the child pages:

- **[Installation and Setup](#1.1)** — Covers package metadata, Python and ComfyUI requirements, directory layout, web extension registration, model placement (`models/latent_upscale_models`), and optional dependencies.
- **[Node Catalog](#1.2)** — Full listing of registered nodes from `NODE_CLASS_MAPPINGS` and `NODE_DISPLAY_NAME_MAPPINGS`, categorized into planning, sampling, loop, audio-internal, preset, and runtime nodes [__init__.py:35-91]().
- **[Example Workflows and Guides](#1.3)** — Walkthroughs of bundled workflow JSONs (all-in-one director console, low-memory output, native Loop) and agent guides.
- **[Release History](#1.4)** — Architectural evolution across versions, moving from a monolithic director to the planner/encoder split, finite segment sampler, spill-seg-offload, and two-stage sampling.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- __init__.py
- pyproject.toml

</details>



## Purpose and Scope
This page details the installation requirements, package metadata, directory layout, web extension registration mechanism, and asset placement expectations for the `ComfyUI-MiniMaxH3-TimelineDirector` codebase. It outlines how ComfyUI discovers the custom nodes and loads the frontend web extension bundle.

---

## Package Metadata and Requirements
The package configuration is defined in `pyproject.toml`, specifying a standard ComfyUI custom node layout compatible with Python 3.10 or newer [pyproject.toml:1-17](). 

Key requirements and metadata include:
- **Package Name**: `comfyui-minimax-h3-timeline-director` [pyproject.toml:2-2]()
- **Version**: `0.8.0` [pyproject.toml:3-3]()
- **Python Requirement**: `>=3.10` [pyproject.toml:7-7]()
- **ComfyUI Publisher ID**: `local` [pyproject.toml:15-15]()
- **Display Name**: `MiniMax H3 Timeline Director` [pyproject.toml:16-16]()

The extension registers its backend node classes and display names via `__init__.py`, exposing `NODE_CLASS_MAPPINGS`, `NODE_DISPLAY_NAME_MAPPINGS`, and the frontend web root via `WEB_DIRECTORY` [__init__.py:35-95]().

```mermaid
graph TD
    A["pyproject.toml"] -->|Defines Metadata| B["ComfyUI Manager / Loader"]
    C["__init__.py"] -->|Exports NODE_CLASS_MAPPINGS| D["Backend Node Registry"]
    C -->|Exports WEB_DIRECTORY| E["Frontend JS Extension Loader"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [pyproject.toml:1-17](), [__init__.py:35-95]()*

---

## Directory Layout and Web Extension Registration
The repository follows the standard ComfyUI custom node structure, keeping source files at the root level and placing frontend extensions inside the `./js` directory. Ignored build artifacts, temporary cache directories, and local media files are excluded via `.gitignore` [.gitignore:1-27]().

```mermaid
graph TD
    Root["ComfyUI-MiniMaxH3-TimelineDirector/"] --> Init["__init__.py"]
    Root --> Config["pyproject.toml"]
    Root --> Git[".gitignore"]
    Root --> Backend["minimax_h3_timeline_director.py"]
    Root --> Sampler["minimax_h3_finite_segments.py"]
    Root --> VideoSampler["segment_video_sampler.py"]
    Root --> SelfLift["selflift_runtime.py"]
    Root --> Presets["preset_nodes.py"]
    Root --> JSDir["js/"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [__init__.py:1-95](), [pyproject.toml:1-17](), [.gitignore:1-27]()*

The frontend web extension directory is explicitly registered in `__init__.py` through the `WEB_DIRECTORY` variable:
```python
WEB_DIRECTORY = "./js"
```
[__init__.py:93-93]()

This instructs ComfyUI's web server to serve all JavaScript and CSS assets contained within the `js/` directory to the browser client interface.

*Sources: [__init__.py:93-93]()*

---

## Models and Latent Upscale Models Placement
The timeline director and its segmented sampling execution engines interact with standard ComfyUI model paths for MiniMax H3 reference-to-video checkpoints, upscale models, and auxiliary networks. 

- **Checkpoints and Safetensors**: Model weights (such as base H3 checkpoints and upscalers) should be placed in ComfyUI's standard model directories (e.g., `ComfyUI/models/checkpoints/` or `ComfyUI/models/latent_upscale_models/`).
- **Local Excluded Directories**: Local working folders like `preview_cache/`, `proxies/`, `temp/`, and various media extensions (`.mp4`, `.safetensors`, `.wav`) are explicitly ignored by version control to prevent repository bloat [.gitignore:11-27]().

*Sources: [.gitignore:1-27]()*

---

## Optional Prompt Rewriter Omni Dependency
The package includes integration points for enhanced prompt engineering via the Omni Media Prompt Bridge node (`MiniMaxH3OmniPromptBridge`), mapped in `__init__.py` [__init__.py:39-39,68-68](). 

This node acts as a bridge for the optional Prompt Rewriter Omni dependency, translating timeline clip descriptions and global style prompts into structured inputs suitable for downstream finite segment samplers. When the optional dependency or external rewriter nodes are absent, standard prompt strings flow directly through the `MiniMaxH3TimelineDirector` and `MiniMaxH3TimelinePlanner` execution paths [__init__.py:36-39]().

*Sources: [__init__.py:36-39](), [__init__.py:68-68]()*

---

# Page: Node Catalog

# Node Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- __init__.py
- minimax_h3_finite_segments.py
- preset_nodes.py

</details>



### Purpose and Scope

This page provides the complete technical catalog of all registered nodes exposed by the MiniMax H3 Timeline Director extension. It maps every entry in `NODE_CLASS_MAPPINGS` and `NODE_DISPLAY_NAME_MAPPINGS` to its internal Python implementation, categorizing them into planning, sampling, loop, audio-internal, preset, and runtime nodes. Each node's dual-language display name (English and Chinese) is documented alongside its architectural role, data inputs, and execution behavior.

Sources: [__init__.py:1-95]()

---

## 1. Planning and Authoring Nodes

Planning nodes handle timeline EDL (Edit Decision List) ingestion, material inspection, asset parsing, prompt restructuring, and plan serialization.

| System Name (Class) | English Display Name | Chinese Display Name | Primary Role |
| :--- | :--- | :--- | :--- |
| `MiniMaxH3TimelineDirector` | MiniMax H3 Timeline Director | MiniMax H3 Timeline Director | Full timeline authoring UI canvas and EDL state coordinator [__init__.py:36,65]() |
| `MiniMaxH3TimelinePlanner` | MiniMax H3 Material Planner | MiniMax H3 Material Planner | Parses timeline segments into structured material bundles [__init__.py:37,66]() |
| `MiniMaxH3TimelineEncoder` | MiniMax H3 Plan Encoder | MiniMax H3 Plan Encoder | Encodes material plan into tensors and prompt guidance [__init__.py:38,67]() |
| `MiniMaxH3OmniPromptBridge` | MiniMax H3 Omni Media Prompt Bridge | MiniMax H3 Omni Media Prompt Bridge | Bridges external multimodal inputs via the Omni prompt rewriter [__init__.py:39,68]() |

```mermaid
graph TD
    UserUI["TimelineDirectorUI (Frontend)"] -->|EDL JSON| DirectorNode["MiniMaxH3TimelineDirector"]
    DirectorNode -->|TimelinePlan| PlannerNode["MiniMaxH3TimelinePlanner"]
    PlannerNode -->|Material Plan| EncoderNode["MiniMaxH3TimelineEncoder"]
    OmniBridge["MiniMaxH3OmniPromptBridge"] -->|Rewritten Prompt| EncoderNode
    EncoderNode -->|Encoded Plan & Tensors| SamplerEngine["Finite Segment Sampler"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space — Planning & Authoring Pipeline*

Sources: [__init__.py:36-39](), [__init__.py:65-68]()

---

## 2. Sampling and Execution Engine Nodes

Sampling nodes control generation across temporal windows, managing the transition between single-stage execution, finite segment iteration, and low-memory offloading.

| System Name (Class) | English Display Name | Chinese Display Name | Primary Role |
| :--- | :--- | :--- | :--- |
| `MiniMaxH3FiniteSegmentSampler` | MiniMax H3 Finite Segment Sampler | MiniMax H3 Finite Segment Sampler | Main execution loop for multi-segment long video generation [__init__.py:40,69]() |
| `MiniMaxH3TimelineSelfLiftSampler` | MiniMax H3 Two-Stage Sampler | MiniMax H3 Two-Stage Sampler | Progressive-resolution sampling runtime (SelfLift integration) [__init__.py:55,84]() |
| `MiniMaxH3FiniteSegmentVideoSampler` | MiniMax H3 有限分段采样(低内存版本) | MiniMax H3 有限分段采样(低内存版本) | Spill-directory architecture sampler for memory-constrained environments [__init__.py:58,87]() |

Sources: [__init__.py:40](), [__init__.py:55](), [__init__.py:58](), [__init__.py:69](), [__init__.py:84](), [__init__.py:87]()

---

## 3. Native Loop Nodes and Temporary Segment Handlers

Loop nodes manage iterative segment accumulation, state transport across graph executions, and temporary file archival for disk-level assembly.

| System Name (Class) | English Display Name | Chinese Display Name | Primary Role |
| :--- | :--- | :--- | :--- |
| `MiniMaxH3FiniteLoopInitialize` | MiniMax H3 Initialize Segment Loop | MiniMax H3 Initialize Segment Loop | Initializes `FiniteLoopState` for segmented execution [__init__.py:41,70]() |
| `MiniMaxH3FiniteLoopSegment` | MiniMax H3 Select Loop Segment | MiniMax H3 Select Loop Segment | Selects active clip/segment index per iteration [__init__.py:42,71]() |
| `MiniMaxH3FiniteLoopPrepare` | MiniMax H3 Prepare Loop Segment | MiniMax H3 Prepare Loop Segment | Prepares latents and audio slices for the active segment [__init__.py:43,72]() |
| `MiniMaxH3FiniteLoopAccumulate` | MiniMax H3 Accumulate Loop Segment | MiniMax H3 Accumulate Loop Segment | Appends generated frames to cumulative tensor storage [__init__.py:44,73]() |
| `MiniMaxH3FiniteLoopOutput` | MiniMax H3 Finish Segment Loop | MiniMax H3 Finish Segment Loop | Finalizes loop output and compiles video/audio stream [__init__.py:45,74]() |
| `MiniMaxH3SegmentVideoInitialize` | MiniMax H3 Initialize Temporary Segment Video | MiniMax H3 Initialize Temporary Segment Video | Starts spill-directory disk session [__init__.py:59,88]() |
| `MiniMaxH3SegmentVideoArchive` | MiniMax H3 Archive Temporary Segment Video | MiniMax H3 Archive Temporary Segment Video | Encodes and writes intermediate segment MP4 to disk [__init__.py:60,89]() |
| `MiniMaxH3SegmentVideoOutput` | MiniMax H3 Finish Temporary Segment Video | MiniMax H3 Finish Temporary Segment Video | Assembles final video from spill directory [__init__.py:61,90]() |

```mermaid
graph TD
    InitLoop["MiniMaxH3FiniteLoopInitialize"] --> SelectSeg["MiniMaxH3FiniteLoopSegment"]
    SelectSeg --> PrepSeg["MiniMaxH3FiniteLoopPrepare"]
    PrepSeg --> ExecSample["MiniMaxH3FiniteSegmentSampler"]
    ExecSample --> AccumLoop["MiniMaxH3FiniteLoopAccumulate"]
    AccumLoop -->|More Segments| SelectSeg
    AccumLoop -->|Complete| OutLoop["MiniMaxH3FiniteLoopOutput"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Natural Language Space to Code Entity Space — Native Loop Execution Flow*

Sources: [__init__.py:41-45](), [__init__.py:59-61](), [__init__.py:70-74](), [__init__.py:88-90]()

---

## 4. Internal, Audio, and Latent Continuation Nodes

Internal helper nodes handle low-level slice operations, audio tailoring, latent continuation across segment seams, and silence/locked-audio mixing.

| System Name (Class) | English Display Name | Chinese Display Name | Primary Role |
| :--- | :--- | :--- | :--- |
| `MiniMaxH3FiniteAudioTrimTail` | MiniMax H3 Finite Audio Tail Trim (Internal) | MiniMax H3 Finite Audio Tail Trim (Internal) | Trims audio tail alignment across segment seams [__init__.py:46,75]() |
| `MiniMaxH3FiniteOutputTrim` | MiniMax H3 Finite Output Trim (Internal) | MiniMax H3 Finite Output Trim (Internal) | Trims boundary padding from final outputs [__init__.py:47,76]() |
| `MiniMaxH3FiniteLatentContinuation` | MiniMax H3 Finite Latent Continuation (Internal) | MiniMax H3 Finite Latent Continuation (Internal) | Handles direct AV latent tail carry across segments [__init__.py:48,77]() |
| `MiniMaxH3FiniteSegmentFinalize` | MiniMax H3 Finite Segment Finalize (Internal) | MiniMax H3 Finite Segment Finalize (Internal) | Cleans up and finalizes segment tensor buffers [__init__.py:49,78]() |
| `MiniMaxH3LockedAudioSlice` | MiniMax H3 Locked Audio Slice (Internal) | MiniMax H3 Locked Audio Slice (Internal) | Extracts locked soundtrack slice for segment [__init__.py:50,79]() |
| `MiniMaxH3SilentAudioSlice` | MiniMax H3 Silent Audio Slice (Internal) | MiniMax H3 Silent Audio Slice (Internal) | Generates silent audio padding slice [__init__.py:51,80]() |
| `MiniMaxH3LockAudioLatent` | MiniMax H3 Lock Audio Latent (Internal) | MiniMax H3 Lock Audio Latent (Internal) | Binds audio representation to latent tensor stream [__init__.py:52,81]() |
| `MiniMaxH3LockedAudioMaster` | MiniMax H3 Locked Audio Master (Internal) | MiniMax H3 Locked Audio Master (Internal) | Manages master track for locked audio assets [__init__.py:53,82]() |
| `MiniMaxH3SilentAudioMaster` | MiniMax H3 Silent Audio Master (Internal) | MiniMax H3 Silent Audio Master (Internal) | Manages master track for silent fallback [__init__.py:54,83]() |

Sources: [__init__.py:46-54](), [__init__.py:75-83]()

---

## 5. Preset Management Nodes

Preset nodes support serialization and loading of portable timeline presets and media collections.

| System Name (Class) | English Display Name | Chinese Display Name | Primary Role |
| :--- | :--- | :--- | :--- |
| `MiniMaxH3PresetLoader` | MiniMax H3 Local Preset Loader | MiniMax H3 Local Preset Loader | Loads portable timeline presets and assets from local folders [__init__.py:56,85]() |
| `MiniMaxH3PresetExporter` | MiniMax H3 Preset Export | MiniMax H3 Preset Export | Exports current timeline plan and media bundles as presets [__init__.py:57,86]() |

Sources: [__init__.py:56-57](), [__init__.py:85-86]()

---

# Page: Example Workflows and Guides

# Example Workflows and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/AGENT_LONG_VIDEO_GUIDE_CN.md
- docs/MEDIA_CHECKLIST.md
- docs/MiniMax_H3_循环分段提示词_Agent规范.md
- docs/images/workflow-basic.webp
- docs/images/workflow-prompt.webp
- docs/images/workflow-split.webp
- example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json
- example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json
- example_workflows/MiniMax_H3时间规划+Prompt提示词生成.json

</details>



This document provides a technical walkthrough of the bundled example workflow JSON files and documentation guides provided in the `ComfyUI-MiniMaxH3-TimelineDirector` repository. It details how the nodes interoperate across complete director console setups, prompt planning workflows, and native loop architectures, alongside the operational specifications required for automated video generation agents.

---

## 1. Bundled Example Workflows

The repository provides production-ready workflow JSONs inside the `example_workflows/` directory. These workflows showcase different integration patterns for timeline planning, sampling, and looping.

### 1.1 Full Director Console Workflow (`MiniMaxH3全功能合一完全体导演台工作流.json`)

This comprehensive workflow wires the `MiniMaxH3TimelinePlanner` frontend/backend node directly into the `MiniMaxH3FiniteSegmentSampler` engine, handling video VAEs, audio VAEs, CLIP text encoders, and video creation nodes.

- **Key Nodes & Data Flow**:
  - `CLIPLoader` [example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json:117-154]() provides the Qwen3-VL text encoder (`minimax`) to the sampler.
  - `VAELoader` [example_workflows/MiniMaxH3全功能合1完全体导演台工作流.json:8-42]() and [example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json:44-78]() supply the video VAE (`minimax_h3_video_vae_fp16.safetensors`) and audio VAE (`minimax_h3_audio_vae_fp32.safetensors`).
  - `MiniMaxH3FiniteSegmentSampler` [example_workflows/MiniMaxH3全功能合1完全体导演台工作流.json:157-249]() orchestrates the multi-segment generation plan (`MINIMAX_H3_FINITE_SEGMENT_PLAN`), yielding merged frames (`IMAGE`) and merged audio (`AUDIO`).
  - `CreateVideo` [example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json:252-296]() encodes the output tensors into a final video file.

Sources: `example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json:1-296`

### 1.2 Prompt Planning Workflow (`MiniMax_H3时间规划+Prompt提示词生成.json`)

This workflow isolates the timeline planning and prompt engineering pipeline, connecting custom timeline states to advanced sampling guiders and custom samplers.

- **Key Nodes & Data Flow**:
  - `CLIPLoader` [example_workflows/MiniMax_H3时间规划+Prompt提示词生成.json:86-130]() and `VAELoader` [example_workflows/MiniMax_H3时间规划+Prompt提示词生成.json:133-218]() load text and latent spaces.
  - `SamplerCustomAdvanced` [example_workflows/MiniMax_H3时间规划+Prompt提示词生成.json:221-282]() executes custom sampling loops driven by advanced time-conditioned embeddings generated from timeline segment configurations.

Sources: `example_workflows/MiniMax_H3时间规划+Prompt提示词生成.json:1-283`

### 1.3 Native Loop Finite Segment Workflow (`MiniMaxH3原生Loop有限分段示例工作流.json`)

This workflow demonstrates integration with ComfyUI's native loop blocks (`StartLoop`, `EndLoop`) combined with the plugin's finite loop state management nodes.

- **Key Nodes & Data Flow**:
  - `MiniMaxH3TimelinePlanner` [example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:93-120]() outputs a `MINIMAX_H3_FINITE_SEGMENT_PLAN`.
  - `MiniMaxH3FiniteLoopInitialize` [example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:123-135]() converts the segment plan into an initial `MINIMAX_H3_FINITE_LOOP_STATE`.
  - `StartLoop` [example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:138-155]() iterates over segment states, supplying iteration indices and current loop values to downstream samplers.

Sources: `example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:1-155`

---

## 2. Architecture and Data Flow in Workflows

To bridge natural language workflow concepts with the underlying Python code entities, the following diagram maps frontend console actions and workflow nodes to their execution classes.

```mermaid
title "Workflow Architecture to Code Entity Mapping"
graph TD
    A["User Timeline UI Interaction"] -->|"Author EDL JSON"| B["MiniMaxH3TimelinePlanner"]
    B -->|"Material Plan & Segment Plan"| C["MINIMAX_H3_FINITE_SEGMENT_PLAN"]
    C -->|"Initialize Loop State"| D["MiniMaxH3FiniteLoopInitialize"]
    D -->|"MINIMAX_H3_FINITE_LOOP_STATE"| E["StartLoop"]
    E -->|"Iteration Index & Plan Slice"| F["MiniMaxH3FiniteSegmentSampler"]
    F -->|"Merged Frames & Audio"| G["CreateVideo"]
```
Sources: `example_workflows/MiniMaxH3全功能合一完全体导演台工作流.json:157-296`, `example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:93-155`

---

## 3. Documentation Guides and Agent Operational Specs

The `docs/` folder contains operational manuals designed for automated agents and human directors producing long-form video content with MiniMax H3.

### 3.1 Agent Long-Video Guide (`AGENT_LONG_VIDEO_GUIDE_CN.md`)

This guide establishes strict rules for breaking down long videos into 4–15 second segments while maintaining temporal consistency across segment seams [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:5-15]():

- **Mandatory Prompt Skills**: Agents must incorporate the official MiniMax H3 `h3-prompt-writing` Skill [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:18-27]() and adhere strictly to a six-part structure:
  ```text
  subject_definitions:
  summary:
  retention_analysis:
  detailed_description:
  overall_soundscape:
  non_diegetic_music:
  ```
  [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:38-49]()
- **Overlap Generation Rules**: Given segment length $G$ and overlap $O$, subsequent segments contribute $G - O$ new content [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:66-74](). The opening of segment $N$ must exactly reproduce the final frames of segment $N-1$ as a `Fixed Guide` [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:141-149]().
- **Splicing Policy**: Master assembly requires stripping duplicate guide frames from the beginning of segments $2 \dots K$ [docs/AGENT_LONG_VIDEO_GUIDE_CN.md:185-207]().

Sources: `docs/AGENT_LONG_VIDEO_GUIDE_CN.md:1-280`

### 3.2 Circular Prompt Agent Specifications (`MiniMax_H3_循环分段提示词_Agent规范.md`)

This specification guides agents in generating multi-segment Ref2VA prompts for looping and segmented nodes [docs/MiniMax_H3_循环分段提示词_Agent规范.md:1-10]():

- **Parameter Extraction**: Agents must extract `segment_duration_seconds`, `actual_overlap_frames`, `fps`, and `segment_count` before drafting prompts [docs/MiniMax_H3_循环分段提示词_Agent规范.md:12-21]().
- **Output Delimiters**: Prompts must be output as plain text separated strictly by `--- SEGMENT ---` lines [docs/MiniMax_H3_循环分段提示词_Agent规范.md:192-209]().
- **Reference Tag Mapping**: Tags like `<Picture 1>`, `<Video 1>`, and `<Audio 1>` map directly to `ref_image_0`, `ref_video_0`, and `ref_audio_0` respectively [docs/MiniMax_H3_循环分段提示词_Agent规范.md:237-251]().

Sources: `docs/MiniMax_H3_循环分段提示词_Agent规范.md:1-263`

### 3.3 Documentation Media Checklist (`MEDIA_CHECKLIST.md`)

The media checklist defines required visual assets for repository releases and documentation builds [docs/MEDIA_CHECKLIST.md:1-6]():
- **Priority A (Required)**: Hero timeline screenshot (`docs/images/hero-timeline.png`), workflow overview (`docs/images/workflow-overview.png`), and partial-overlap examples [docs/MEDIA_CHECKLIST.md:26-78]().
- **Priority B (Strongly Recommended)**: Reference numbering close-ups, low-resolution scrubbing GIFs (`docs/media/preview-scrubbing.gif`), and editing/snapping animations [docs/MEDIA_CHECKLIST.md:79-126]().
- **Capture Guidelines**: Recommends PNG format, 1440p+ capture resolution, and hiding sensitive user paths or API keys [docs/MEDIA_CHECKLIST.md:136-151]().

Sources: `docs/MEDIA_CHECKLIST.md:1-157`

---

## 4. Execution Pipeline Flow

The following diagram maps the transition from agent-planned temporal metadata and prompt structures to the underlying execution entities within the Python codebase.

```mermaid
title "Agent Specification to Execution Entity Mapping"
graph TD
    A["Agent Prompt Spec (MINIMAX_H3_TIMELINE_PLAN)"] -->|"EDL Parsing"| B["minimax_h3_timeline_director.py"]
    B -->|"_prepare_finite_plan"| C["MiniMaxH3FiniteSegmentSampler"]
    C -->|"GraphBuilder Expansion"| D["Segment Video Sampler / SelfLift Engine"]
    D -->|"Spill Directory & Tensor Concatenation"| E["TrimmedTimelineVideo & Audio Outputs"]
```
Sources: `docs/AGENT_LONG_VIDEO_GUIDE_CN.md:96-112`, `docs/MiniMax_H3_循环分段提示词_Agent规范.md:12-21`

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md

</details>



This page documents the architectural evolution of `ComfyUI-MiniMaxH3-TimelineDirector`, tracing the system's progression from early monolithic designs to the current modular architecture comprising the Material Planner, H3 Plan Encoder, Finite Segment Sampler, spill-segment offload engine, and the vendored SelfLift two-stage progressive sampling runtime.

Sources: [CHANGELOG.md:1-73]()

---

## Architectural Evolution Overview

The ComfyUI-MiniMaxH3-TimelineDirector architecture has evolved through distinct phases to solve long-form video generation challenges under strict VRAM and RAM constraints. The progression moved from user-authored EDL timelines and experimental auto-segmentation toward a clean separation of concerns between timeline authoring (`MaterialPlanner`), graph compilation (`H3PlanEncoder`), segmented execution (`FiniteSegmentSampler`), memory management (`segment_video_sampler.py`), and progressive resolution scaling (SelfLift runtime).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Monolithic Timeline Director"] --> B["Planner / Encoder Split"]
        B --> C["Finite Segment Sampler"]
        C --> D["Spill-Seg-Offload Engine"]
        D --> E["Two-Stage Progressive Sampling & Native Loops"]
    end

    subgraph "CodeEntitySpace"
        F["TimelineDirectorUI"] --> G["minimax_h3_timeline_director.py"]
        G --> H["MaterialPlanner & H3PlanEncoder"]
        H --> I["FiniteSegmentSampler"]
        I --> J["segment_video_sampler.py"]
        J --> K["SelfLiftH3Sampler & Native Loop Nodes"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
```

Sources: [CHANGELOG.md:19-66]()

---

## Phase 1: Monolithic Timeline Director to Planner/Encoder Split

Early iterations experimented with automated long-reference segmentation and embedded global configuration panels. Version `0.7.0` established the foundation for clean plan compilation by splitting the timeline authoring interface from the low-level execution encoder [CHANGELOG.md:62-64]().

### Key Architectural Changes
* **Separation of Concerns**: The monolithic timeline director was refactored into the `MaterialPlanner` UI node and the hidden-by-default `H3PlanEncoder` compilation node [CHANGELOG.md:62-64]().
* **User-Authored EDLs**: Removed Long Reference Auto Segmentation in favor of explicit user-authored generation (GEN) windows, per-segment prompts, media assignments, and overlap calculations [CHANGELOG.md:62-64]().
* **Prompt Engineering Pivot**: Replaced the global prompt textarea with per-segment prompt editors while preserving backward-compatible schema parsing for legacy workflows [CHANGELOG.md:19-21]().

Sources: [CHANGELOG.md:19-21](), [CHANGELOG.md:62-64]()

---

## Phase 2: Finite Segment Sampler & Drift Control

To support long-form generation exceeding MiniMax H3's single-pass context limits, the system introduced the Finite Segment Sampler.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        MP["MaterialPlanner"] --> PE["H3PlanEncoder"]
        PE --> FSS["FiniteSegmentSampler"]
        FSS --> DC["Adaptive Drift-Control Mask"]
        FSS --> SAV["Soft AV Half-Cosine Release"]
    end
```

### Core Implementations
* **Finite Segment Expansion**: Compiles material plans into discrete segments using the 5+17n frame grid, aligning overlaps to maintain temporal consistency [CHANGELOG.md:32-70]().
* **Adaptive Drift-Control**: Replaced user-selectable continuation modes with a single, highly tuned adaptive mask. The temporal prefix derives from the H3-aligned overlap, preserving up to 4 clean-boundary taper steps and integrating with external sigma schedules [CHANGELOG.md:65-66]().
* **Soft AV Audio Continuity**: Implemented a half-cosine release over the final eight latent ticks of continued audio, passing generation ownership to incoming segments to eliminate audible seams [CHANGELOG.md:65-66]().

Sources: [CHANGELOG.md:32-70]()

---

## Phase 3: Low-Memory Spill-Seg-Offload Engine

As generated video lengths scaled past standard VRAM boundaries, holding full RGB timelines and latent checkpoints in memory caused frequent Out-Of-Memory (OOM) crashes. 

### Implementation of `segment_video_sampler.py`
* **Spill Directory Architecture**: Introduced a low-memory segment video sampler that decodes and encodes each segment directly to ComfyUI's temporary directory as MP4 files [CHANGELOG.md:11-13]().
* **Eviction Strategy (`spill-seg-offload`)**: `FiniteSegmentFinalize` evicts per-segment decoded frames and superseded accumulated tensors immediately after merge, leaving final sampled latents, merged outputs, and audio untouched [CHANGELOG.md:30]().
* **Float16 Optimization**: Added the `H3_MERGED_FP16=1` environment flag to store merged frames in `float16` precision, halving retained memory footprint with negligible perceptual loss [CHANGELOG.md:30]().

Sources: [CHANGELOG.md:11-13](), [CHANGELOG.md:30]()

---

## Phase 4: Two-Stage Sampling & Native Loop Node Set

Versions `0.8.0` and unreleased updates integrated the bundled ComfyUI-SelfLift progressive-resolution runtime and native ComfyUI loop structures [CHANGELOG.md:11-18](), [CHANGELOG.md:32-38]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SL["SelfLift Bundled Runtime"] --> TS["Two-Stage Sampling"]
        NL["Native Loop Architecture"] --> LS["Start Loop / End Loop Blocks"]
    end

    subgraph "CodeEntitySpace"
        TS --> SLS["SelfLiftH3Sampler"]
        TS --> UP["h3_upscaler"]
        TS --> TST["h3_tst"]
        LS --> LSI["FiniteLoopState"]
        LS --> SLSN["Loop Selection & Accumulation Nodes"]
    end
```

### Key Additions
* **SelfLift Integration**: Bundled the progressive-resolution sampling runtime directly into the codebase, enabling two-stage segmented generation (`SelfLiftH3Sampler`, `SelfLiftImageSampler`, `SelfLiftH3TST`) without requiring external plugins [CHANGELOG.md:36]().
* **Native Loop Node Set**: Public nodes for loop-state initialization, per-iteration segment selection (`FiniteLoopState`), continuation preparation, overlap-aware accumulation, and final output resolution [CHANGELOG.md:16]().
* **Preset & Localization Framework**: Added configuration-only and complete-media preset folders, export/import nodes, and localized `locales/en` and `locales/zh` UI support [CHANGELOG.md:14-15](), [CHANGELOG.md:67]().

Sources: [CHANGELOG.md:11-18](), [CHANGELOG.md:32-38](), [CHANGELOG.md:67]()

---

# Page: Timeline Planning Layer

# Timeline Planning Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/minimax_h3_timeline_director.js
- minimax_h3_timeline_director.py

</details>



The Timeline Planning Layer serves as the authoring, serialization, and ingestion bridge between the browser-based Edit Decision List (EDL) UI and the ComfyUI backend execution engine. It translates user-arranged video clips, reference images, audio tracks, and generation region markers into structured timeline plans (`MINIMAX_H3_TIMELINE_PLAN`) and Omni media bundles (`MINIMAX_H3_OMNI_MEDIA_BUNDLE`).

Sources: [js/minimax_h3_timeline_director.js:1-58](), [minimax_h3_timeline_director.py:1-85]()

---

## Architecture and Data Flow

The timeline planning layer bridges human-readable clip arrangements in the browser UI into rigorous backend data structures consumed by samplers and prompt rewriters.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]
    
    sub5 -->|UI Authoring| sub6
    
    sub5_1["User Clip Arrangement"] --> sub6_1["TimelineDirectorUI"]
    sub5_2["Material Drag & Drop"] --> sub6_2["MiniMaxH3TimelinePlanner"]
    sub5_3["Proxy Video Preview"] --> sub6_3["/preview_proxy Route"]
    
    sub6_1 -->|"EDL JSON State"| sub6_2
    sub6_2 -->|"MINIMAX_H3_TIMELINE_PLAN"| sub6_4["TrimmedTimelineVideo"]
    sub6_2 -->|"MINIMAX_H3_OMNI_MEDIA_BUNDLE"| sub6_5["_load_omni_rewriter"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2.1: Mapping timeline authoring concepts from the browser workspace to ComfyUI node and route entities.*

Sources: [js/minimax_h3_timeline_director.js:1-40](), [minimax_h3_timeline_director.py:75-103]()

---

## Frontend Timeline UI

The frontend interface is coordinated by the `TimelineDirectorUI` class, which manages state normalization, DOM widget creation, node height synchronization, and pointer events (dragging, snapping, trimming, and splitting). It handles segment windows, preview proxy playback, and ComfyUI extension registration hooks.

For detailed information on the UI architecture, state persistence, and DOM bindings, see [Frontend Timeline UI](#2.1).

Sources: [js/minimax_h3_timeline_director.js:1-58]()

---

## Backend Planner, Encoder, and Omni Bridge

The backend planner logic is implemented in `minimax_h3_timeline_director.py`. It parses incoming EDL states, executes `_build_references` to extract video frames, computes gap guides, handles `_fit_image`, manages reference sizing, and performs audio mixing. It also introduces specialized classes such as `TrimmedTimelineVideo` to wrap source videos without leaking untrimmed boundaries, and interfaces with the optional prompt rewriter plugin via `_load_omni_rewriter()`.

```mermaid
graph TD
    sub7["Natural Language Space"]
    sub8["Code Entity Space"]
    
    sub7 -->|Backend Resolution| sub8
    
    sub7_1["EDL Parsing & Validation"] --> sub8_1["MiniMaxH3TimelinePlanner.execute()"]
    sub7_2["Trimmed Video Source"] --> sub8_2["TrimmedTimelineVideo"]
    sub7_3["HTTP Media Inspection"] --> sub8_3["/minimax_h3_timeline/media_info"]
    sub7_4["Omni Prompt Integration"] --> sub8_4["PromptMediaBundle"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2.2: Backend mapping of EDL parsing and media wrapping classes.*

For deeper documentation on backend execution, clip purpose modes, and HTTP proxy routes, see [Backend Planner, Encoder and Omni Bridge](#2.2).

Sources: [minimax_h3_timeline_director.py:1-187]()

---

## Presets and Localization

Configuration templates and localization strings are managed via dedicated preset nodes and locale directory files. Preset export and load nodes serialize timeline structures to disk, while i18n JSON files (`en`/`zh` variants under `main.json` and `nodeDefs.json`) supply localized node definitions and UI labels fetched via ComfyUI endpoints.

For details on local preset folders and i18n integration, see [Presets and Localization](#2.3).

Sources: [js/minimax_h3_timeline_director.js:16-58]()

---

# Page: Frontend Timeline UI

# Frontend Timeline UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/TIMELINE_SEGMENT_WINDOWS_CN.md
- js/minimax_h3_timeline_director.js
- js/segment_windows.mjs

</details>



## Purpose and Scope

This page documents the frontend architecture and implementation of the Timeline Director user interface in `ComfyUI-MiniMaxH3-TimelineDirector`. The frontend UI is responsible for authoring timeline state, managing EDL (Edit Decision List) structures, executing frame-based geometry calculations for segment windows, handling pointer-based drag/snap/trim/split interactions, rendering proxy preview playbacks, and synchronizing DOM widget layouts inside ComfyUI custom nodes.

Sources: [js/minimax_h3_timeline_director.js:1-58](), [js/segment_windows.mjs:1-42]()

---

## Extension Registration and Core UI Architecture

The frontend hooks into ComfyUI's extension loading lifecycle through `app.registerExtension` inside `js/minimax_h3_timeline_director.js`. It targets specific node classes defined in `TIMELINE_NODE_NAMES` (`MiniMaxH3TimelinePlanner` and `MiniMaxH3TimelineDirector`) to inject custom DOM widgets, manage canvas sizing, and handle node height synchronization.

```mermaid
graph TD
  subCodeEntitySpace["Code Entity Space"]
  ComfyUIApp["app.registerExtension() /scripts/app.js"] -->|hooks into| TimelineNode["TIMELINE_NODE_NAMES (MiniMaxH3TimelinePlanner)"]
  TimelineNode -->|initializes| TimelineUI["TimelineDirectorUI Class js/minimax_h3_timeline_director.js"]
  TimelineUI -->|calls| WindowEngine["createWindows() / editWindow() js/segment_windows.mjs"]

  style subCodeEntitySpace fill:none,stroke:none
```
*Figure 1: Extension Registration and Component Flow*

Sources: [js/minimax_h3_timeline_director.js:1-5](), [js/segment_windows.mjs:1-23]()

---

## Frame-Based Geometry and Segment Windows

The temporal geometry of timeline segments is managed by pure utility functions defined in `js/segment_windows.mjs`. These functions operate independently of the DOM, making them testable in isolation. 

### Key Geometry Constants and Functions

- `FPS`: Fixed temporal base of `24` frames per second [js/segment_windows.mjs:2]().
- `MAX_LENGTH`: Hard ceiling of `3592` frames [js/segment_windows.mjs:3]().
- `alignedLength(frames, minimum)`: Snaps frame durations to the H3 frame grid constraint (`5 + 17 * n`) [js/segment_windows.mjs:4-7]().
- `nearestOverlap(frames, maximum)`: Computes the closest valid overlap frame count (`0, 1, 5, 22, 39, 56...`) constrained by segment length [js/segment_windows.mjs:8-12]().
- `createWindows(previous, count, defaultFrames)`: Generates or updates an array of segment window metadata objects (`startFrame`, `endFrame`, `images`, `audios`, `prompt`) [js/segment_windows.mjs:13-23]().
- `editWindow(windows, index, mode, frame)`: Modifies a segment window via operations (`move`, `left`, `right`) and ripples subsequent windows to preserve seam geometry [js/segment_windows.mjs:24-42]().

```mermaid
graph TD
  NaturalLanguageSpace["Natural Language Space: Segment Geometry Calculation"] --> CodeSpace["Code Entity Space: js/segment_windows.mjs"]
  CodeSpace --> A["alignedLength() frames, minimum"]
  CodeSpace --> B["nearestOverlap() frames, maximum"]
  CodeSpace --> C["createWindows() previous, count, defaultFrames"]
  CodeSpace --> D["editWindow() windows, index, mode, frame"]

  style NaturalLanguageSpace fill:none,stroke:none
  style CodeSpace fill:none,stroke:none
```
*Figure 2: Natural Language to Code Entity Mapping for Segment Windows*

Sources: [js/segment_windows.mjs:1-42](), [docs/TIMELINE_SEGMENT_WINDOWS_CN.md:1-45]()

---

## State Normalization, Serialization, and DOM Widget Layout

The UI maintains internal state representing global prompts, segment-specific prompts, asset allocations (reference images and audios), and timeline markers. 

- **State Normalization**: When a workflow is loaded or updated, missing properties are populated with defaults (e.g., empty prompt arrays, default frame spans).
- **Serialization**: Timeline structures are serialized into custom widget values that backend nodes (`MiniMaxH3TimelinePlanner`) parse via EDL conversion routines.
- **Node Height Synchronization**: As users expand or collapse segment inspection panels or modify asset library lists (`MAX_SEGMENT_IMAGES = 9`, `MAX_SEGMENT_AUDIOS = 3`), the node graph updates its DOM bounding boxes and canvas widget heights (defaulting to `DIRECTOR_HEIGHT = 674` pixels) to prevent visual clipping.

Sources: [js/minimax_h3_timeline_director.js:7-11](), [js/minimax_h3_timeline_director.js:16-58]()

---

## Pointer Interactions, Trimming, Splitting, and Proxy Preview

User interactions on the timeline canvas combine pointer events with frame snapping:
- **Dragging and Snapping**: Moving clips or playheads snaps frame boundaries to the nearest valid H3 temporal grid markers.
- **Trimming and Splitting**: The `splitAtPlayhead` action slices existing segments at the red playhead position, recalculating subsequent segment start and end frames [js/minimax_h3_timeline_director.js:24]().
- **Proxy Preview Playback**: Low-resolution video proxies (`up to 480x270 / 12 fps`) are generated and fetched via backend preview endpoints (`/preview_proxy`) to allow users to inspect temporal regions without full-resolution decoding [js/minimax_h3_timeline_director.js:30]().

Sources: [js/minimax_h3_timeline_director.js:24-32](), [js/minimax_h3_timeline_director.js:44-46]()

---

# Page: Backend Planner, Encoder and Omni Bridge

# Backend Planner, Emitter, and Omni Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- minimax_h3_timeline_director.py
- tests/browser_prompt_interaction.py
- tests/smoke_media_pipeline.py

</details>



This parent page covers the core backend orchestration implemented in `minimax_h3_timeline_director.py` [minimax_h3_timeline_director.py:1-187](). It handles Edit Decision List (EDL) parsing, reference building (`_build_references`), gap guides, image fitting (`_fit_image`), reference sizing, audio mixing, bounded media wrappers (`TrimmedTimelineVideo`), custom ComfyUI IO types, and integration with the optional Omni prompt rewriter.

For deep dives into specific sub-topics, refer to the child pages:
- **HTTP Endpoints and Media Inspection**: See [HTTP Endpoints and Media Inspection](#2.2.1) for routes like `/minimax_h3_timeline/media_info` and `/preview_proxy`, bounded uploads via `/upload/image`, proxy caching, and safety limits.
- **Clip Modes and Guide Resolution**: See [Clip Modes and Guide Resolution](#2.2.2) for Fixed Guide, Editable Reference, and Boundary Only semantics, keyframe bindings, and audio locking behavior.

---

## 1. Timeline Planning and EDL Processing

The backend timeline planner consumes JSON-serialized EDL structures (`timeline_data`) from the UI and translates them into structured execution artifacts. At queue time, the engine resolves overlapping generation selections into H3 references, standalone assets, and native keyframe guides [minimax_h3_timeline_director.py:3-10]().

The planning layer relies on several core helper functions to normalize asset dimensions, bound input files to target resolutions, and construct manifest representations.

```mermaid
graph TD
    EDL["EDL State (timeline_data)"] --> Parse["EDL Parser & Normalizer"]
    Parse --> RefBuild["_build_references()"]
    RefBuild --> Fit["_fit_image() & _reference_size()"]
    RefBuild --> Gap["Gap Guides & Single-Frame Fallbacks"]
    Parse --> Plan["_create_timeline_plan()"]
    
    sub:CodeEntities ["Code Entity Space"]
    Parse -.->|"MiniMaxH3TimelinePlanner"| CE1["minimax_h3_timeline_director.py"]
    RefBuild -.->|"_build_references"| CE2["minimax_h3_timeline_director.py"]
    Plan -.->|"_create_timeline_plan"| CE3["minimax_h3_timeline_director.py"]
```
*Figure 1: Timeline planning pipeline bridging EDL state to backend code entities.*

> **Sources:** `minimax_h3_timeline_director.py:1-12`, `tests/smoke_media_pipeline.py:73-115`

---

## 2. Audio Mixing and Video Wrapping (`TrimmedTimelineVideo`)

To prevent media readers from leaking untrimmed source files to downstream nodes or prompt rewriters, the backend defines `TrimmedTimelineVideo`. This wrapper subclasses ComfyUI's `VideoInput` and restricts frame extraction strictly to active trim windows [minimax_h3_timeline_director.py:86-103]().

```mermaid
graph LR
    Raw["Raw VideoFromFile"] --> Wrapper["TrimmedTimelineVideo"]
    Wrapper --> ActiveTrim["Active Trim Window (start_time, duration)"]
    ActiveTrim --> Downstream["Downstream Encoders & Omni Rewriter"]
    
    sub:CodeEntities ["Code Entity Space"]
    Wrapper -.->|"TrimmedTimelineVideo"| CE4["minimax_h3_timeline_director.py:86"]
    Downstream -.->|"get_components / save_to"| CE5["minimax_h3_timeline_director.py:104"]
```
*Figure 2: Encapsulation and enforcement of trimmed video boundaries.*

Audio mixing utilities process timeline-aligned tracks alongside video clips, supporting both paired audio channels and standalone audio assets [minimax_h3_timeline_director.py:1-12]().

> **Sources:** `minimax_h3_timeline_director.py:86-156`, `tests/smoke_media_pipeline.py:116-140`

---

## 3. Omni Prompt Rewriter Bridge and Custom IO Types

The module defines custom ComfyUI custom IO types to pass structured metadata between timeline planning, encoding, and prompt generation nodes [minimax_h3_timeline_director.py:75-78]():
- `TimelinePlan`: Encapsulates normalized EDL timelines.
- `PresetData`: Stores serialized user presets.
- `PromptMediaBundle`: Aggregates media items for prompt expansion.
- `H3_REWRITER_OPTIONS`: Configuration for prompt rewriting passes.

Integration with the optional MiniMax H3 Prompt Rewriter plugin is handled lazily via `_load_omni_rewriter()` [minimax_h3_timeline_director.py:157-174](). If the plugin directory is present under `custom_nodes/`, it is dynamically imported into `sys.path`; otherwise, structured compatibility errors are raised [minimax_h3_timeline_director.py:163-173]().

> **Sources:** `minimax_h3_timeline_director.py:75-187`, `tests/smoke_media_pipeline.py:141-147`

---

## 4. HTTP Endpoints and Media Inspection

The backend registers specialized server routes on ComfyUI's `PromptServer` instance to handle asynchronous media metadata inspection and proxy generation [minimax_h3_timeline_director.py:43-74](). 

For full details on endpoint paths, concurrency limits, payload sizes, and caching behavior, see [HTTP Endpoints and Media Inspection](#2.2.1).

> **Sources:** `minimax_h3_timeline_director.py:43-74`, `tests/smoke_media_pipeline.py:49-55`

---

# Page: HTTP Endpoints and Media Inspection

# HTTP Endpoints and Media Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- minimax_h3_timeline_director.py
- tests/browser_prompt_interaction.py
- tests/smoke_media_pipeline.py

</details>



## Purpose and Scope

This page documents the backend HTTP routing and media inspection layer implemented in `minimax_h3_timeline_director.py`. The module registers specialized `aiohttp` endpoints (`/minimax_h3_timeline/media_info` and `/minimax_h3_timeline/preview_proxy`) to support the timeline UI frontend [minimax_h3_timeline_director.py:34-43](), [tests/smoke_media_pipeline.py:49-54](). These endpoints provide asynchronous inspection of uploaded assets, enforce strict media bounds, and generate downscaled proxy videos (480x270 at 12fps) with bounded disk caching to ensure real-time scrubbing performance without overwhelming memory or storage limits.

Sources: [minimax_h3_timeline_director.py:34-74](), [tests/smoke_media_pipeline.py:49-54]()

---

## Media Inspection and Bounded Upload Policy

The backend restricts client uploads and media references through a dedicated upload subdirectory `UPLOAD_SUBDIR = "minimax_h3_timeline_director"` [minimax_h3_timeline_director.py:53](). Assets processed by the timeline must adhere to strict dimensional, duration, and file-size boundaries to prevent out-of-memory errors during downstream VAE encoding.

The inspection route (`POST /minimax_h3_timeline/media_info`) evaluates uploaded files using an asynchronous semaphore `_MEDIA_INFO_SEMAPHORE` configured with a concurrency limit of `MEDIA_INFO_CONCURRENCY = 2` [minimax_h3_timeline_director.py:65,72](). This prevents thread exhaustion when multiple client panels inspect media simultaneously.

The following limits are enforced globally across media inspection operations:
* Maximum file size (`MAX_HTTP_MEDIA_BYTES`): 512 MB [minimax_h3_timeline_director.py:58]().
* Maximum media duration (`MAX_HTTP_MEDIA_SECONDS`): 30 minutes [minimax_h3_timeline_director.py:59]().
* Maximum resolution dimension (`MAX_HTTP_MEDIA_DIMENSION`): 16,384 pixels [minimax_h3_timeline_director.py:61]().
* Maximum pixel count (`MAX_HTTP_MEDIA_PIXELS`): $8192 \times 8192$ [minimax_h3_timeline_director.py:62]().

```mermaid
graph TD
  A["Client UI Request"] --> B["POST /minimax_h3_timeline/media_info"]
  B --> C["_MEDIA_INFO_SEMAPHORE (Concurrency=2)"]
  C --> D["Validate Path & UPLOAD_SUBDIR"]
  D --> E["Check MAX_HTTP_MEDIA_BYTES (512MB)"]
  E --> F["Inspect Metadata via av / PIL"]
  F --> G["Return Media Properties JSON"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [minimax_h3_timeline_director.py:53-72](), [tests/smoke_media_pipeline.py:49-53]()

---

## Proxy Generation and Caching

To facilitate smooth playback scrubbing inside the timeline UI canvas, the backend exposes the `/minimax_h3_timeline/preview_proxy` route [tests/smoke_media_pipeline.py:54](). This endpoint converts high-resolution source videos into lightweight proxy streams stored under `PREVIEW_SUBDIR = "minimax_h3_timeline_director/preview_proxies"` [minimax_h3_timeline_director.py:54]().

Proxy generation parameters are strictly bounded:
* Target maximum width (`PREVIEW_MAX_WIDTH`): 480 pixels [minimax_h3_timeline_director.py:55]().
* Target maximum height (`PREVIEW_MAX_HEIGHT`): 270 pixels [minimax_h3_timeline_director.py:56]().
* Target frame rate (`PREVIEW_FPS`): 12 fps [minimax_h3_timeline_director.py:57]().
* Maximum source duration for proxying (`MAX_PREVIEW_SOURCE_SECONDS`): 15 minutes [minimax_h3_timeline_director.py:60]().

To manage cache accumulation on disk, the proxy subsystem enforces limits on total cache volume and file count via `MAX_PREVIEW_CACHE_BYTES = 2 * 1024 * 1024 * 1024` (2 GB) and `MAX_PREVIEW_CACHE_FILES = 256` [minimax_h3_timeline_director.py:63-64](). Concurrent proxy rendering is serialized using `_PREVIEW_SEMAPHORE` with `PREVIEW_CONCURRENCY = 1` [minimax_h3_timeline_director.py:66,73]().

```mermaid
graph TD
  A["Timeline UI Scrubbing"] --> B["POST /minimax_h3_timeline/preview_proxy"]
  B --> C["_PREVIEW_SEMAPHORE (Concurrency=1)"]
  C --> D["Check Cache (Max 2GB / 256 Files)"]
  D -- "Cache Miss" --> E["Transcode Source (480x270 @ 12fps)"]
  E --> F["Store in PREVIEW_SUBDIR"]
  D -- "Cache Hit" --> G["Serve Cached Proxy Path"]
  F --> G

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [minimax_h3_timeline_director.py:54-73](), [tests/smoke_media_pipeline.py:54]()

---

# Page: Clip Modes and Guide Resolution

# Clip Modes and Guide Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/images/partial-overlap.webp
- minimax_h3_timeline_director.py

</details>



## Purpose and Scope
This section details the backend resolution logic for the MiniMax H3 Timeline Director. It covers how timeline edit decision lists (EDLs) process different clip modes (`Fixed Guide`, `Editable Reference`, and `Boundary Only`), map media assets to native MiniMax H3 parameter slots (`<Picture N>`, `<Video N>`, `<Audio N>`), generate keyframe guides via `MiniMaxH3AddGuide`, and manage audio streams through reference vs. locked audio policies [minimax_h3_timeline_director.py:1-11, README.md:83-96]().

---

## 1. Clip Mode Semantics
The Timeline Director assigns every timeline segment one of three distinct operational modes that dictate how the underlying media participates in the generation range:

* **Fixed Guide**: The clip's visual content is enforced as a structural guide across the intersecting generation interval, forcing the model to adhere to spatial or temporal keyframes [README.md:83-93]().
* **Editable Reference**: The media functions as a reference video or image asset injected into the H3 conditioning context, allowing style, motion, or character transfer [README.md:83-93]().
* **Boundary Only**: The clip is excluded from active internal conditioning ranges, participating only if it touches the absolute start or end boundaries of the active generation window as a transition anchor.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ClipMode Evaluation"] --> B["Fixed Guide"]
        A --> C["Editable Reference"]
        A --> D["Boundary Only"]
    end
    subgraph "Code Entity Space"
        B --> E["h3_nodes.MiniMaxH3AddGuide"]
        C --> F["TrimmedTimelineVideo"]
        D --> G["FilterBoundaryClips"]
    end
```
> **Diagram 1**: Mapping natural language clip modes to backend classes in `minimax_h3_timeline_director.py` and `nodes_minimax_h3`.

**Sources:** `README.md:83-96`, `minimax_h3_timeline_director.py:1-11`

---

## 2. Asset Mapping and EDL Resolution
At queue execution time, the backend parses the JSON edit decision list (`timeline_data`) and resolves overlapping time intervals [minimax_h3_timeline_director.py:1-11](). Media inputs are wrapped to ensure time boundaries are respected without mutating untrimmed files on disk using `TrimmedTimelineVideo` [minimax_h3_timeline_director.py:86-103]().

```mermaid
sequenceDiagram
    participant UI as TimelineDirectorUI
    participant Backend as minimax_h3_timeline_director.py
    participant Wrapper as TrimmedTimelineVideo
    participant H3 as h3_nodes

    UI->>Backend: Submit timeline_data (EDL)
    Backend->>Backend: Parse active generation range
    Backend->>Wrapper: Instantiate TrimmedTimelineVideo(path, start_time, duration)
    Wrapper->>H3: Map to <Video N> / <Picture N> / <Audio N>
    H3--Y Backend: Return resolved H3 Plan
```
> **Diagram 2**: Data flow for EDL resolution and media wrapping.

Assets are mapped to discrete index limits enforced by global constraints:
* Maximum reference images: `MAX_REF_IMAGES = 9` [minimax_h3_timeline_director.py:48-52]()
* Maximum reference videos: `MAX_REF_VIDEOS = 3` [minimax_h3_timeline_director.py:48-52]()
* Maximum reference audios: `MAX_REF_AUDIOS = 3` [minimax_h3_timeline_director.py:48-52]()

**Sources:** `minimax_h3_timeline_director.py:1-150`

---

## 3. Keyframe Guides and `MiniMaxH3AddGuide`
Portions of video clips overlapping the generated generation range are transformed into fixed guide clips and injected as keyframes [minimax_h3_timeline_director.py:1-11](). 
* Gaps between separate clips automatically utilize native first/last single-frame guides [minimax_h3_timeline_director.py:1-11]().
* The `TrimmedTimelineVideo` class manages active trim windows through `get_active_trim_window()` and yields sub-clips via `as_trimmed()` to match segment boundaries [minimax_h3_timeline_director.py:120-134]().

**Sources:** `minimax_h3_timeline_director.py:1-134`

---

## 4. Locked vs. Reference Audio
Audio streams tied to timeline video clips undergo distinct routing policies:
* **Reference Audio**: Bound source audio follows video edits dynamically, passing through standard AV latent conditioning paths [README.md:17-20, README.md:93-96]().
* **Locked Original Audio**: For long-form digital humans or locked avatars, standalone source waveforms are sliced directly on the timeline and injected via the native AV-latent mask/sigma pipeline, keeping lip motion audio-driven while preserving the uploaded master track unchanged [README.md:17-20]().

**Sources:** `README.md:1-20`, `minimax_h3_timeline_director.py:1-150`

---

# Page: Presets and Localization

# Presets and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- locales/en/main.json
- locales/en/nodeDefs.json
- locales/zh/main.json
- locales/zh/nodeDefs.json
- preset_nodes.py
- tests/smoke_i18n.py
- tests/smoke_presets.py

</details>



## Purpose and Scope
This page details the implementation of preset serialization, local preset management, and localization (i18n) mechanisms within `ComfyUI-MiniMaxH3-TimelineDirector`. It covers how timeline configurations and media assets are packaged, exported, loaded, and synchronized across ComfyUI node graphs via `preset_nodes.py`, as well as how English and Chinese localizations (`main.json` and `nodeDefs.json`) are structured, validated, and rendered by frontend scripts and tested via static analysis scripts.

---

## 1. Local Preset Architecture & Export/Load Nodes

Presets in the Timeline Director allow users to store timeline state, track metadata, and optionally referenced media assets into portable local folders under the ComfyUI output directory.

### Core Preset Classes and Functions
Presets are managed by `preset_nodes.py`, defining custom ComfyUI IO types and execution nodes:
* `PresetData`: A custom I/O type defined as `io.Custom("MINIMAX_H3_TIMELINE_PRESET")` [preset_nodes.py:23]().
* `MiniMaxH3PresetLoader`: Discovers local presets in the output folder and exposes preset data, names, and loading status [locales/en/nodeDefs.json:3]().
* `MiniMaxH3PresetExporter`: Serializes material plans into either `configuration` (metadata only) or `complete` (metadata plus copied media assets) formats [locales/en/nodeDefs.json:4](), [preset_nodes.py:29]().

```
+-----------------------------------------------------------------+
|                       Preset Data Flow                          |
+-----------------------------------------------------------------+

  [Material Plan / Segment Plan]
               │
               ▼
     _source_plan() [preset_nodes.py:85]
               │
               ▼
   _portable_timeline() [preset_nodes.py:94]
               │
               ├─────────────────────────┐ (Save Mode)
               ▼                         ▼
   configuration mode            complete mode
   (JSON metadata only)          (_copy_media() [preset_nodes.py:130])
               │                         │
               └───────────┬─────────────┘
                           ▼
            MiniMaxH3PresetExporter.execute()
                           │
                           ▼
          [Local Preset Folder: preset.json + media/]
                           │
                           ▼
            MiniMaxH3PresetLoader.execute()
                           │
                           ▼
           MiniMaxH3TimelinePlanner.execute()
                           │
                           ▼
      PromptServer.instance.send_sync() [tests/smoke_presets.py:74]
```

Sources: `preset_nodes.py`, `tests/smoke_presets.py`, `locales/en/nodeDefs.json`

### Scrubbing and Portability
When exporting a preset via `_portable_timeline()`, machine-specific settings, absolute paths, and transient proxy data are stripped [preset_nodes.py:94-117]():
* Keys containing `lora`, `secondPassModel`, `modelName`, `checkpoint`, and version identifiers (`pluginVersion`, `comfyVersion`) are filtered out [preset_nodes.py:99-105]().
* Video clip properties like `proxy` file paths and audio `peaks` arrays are removed to ensure cross-machine compatibility [preset_nodes.py:113-116]().
* In `complete` save mode, `_copy_media()` copies referenced source videos, images, and audio files into a portable `media/` subdirectory inside the preset package and updates relative paths [preset_nodes.py:130-161]().

---

## 2. Localization and i18n Architecture

The plugin implements a dual-language (English `en` and Chinese `zh`) localization system for UI strings and node definitions.

### Directory Layout & Localization Files
Localization dictionaries reside in the `locales/` directory:
* `locales/en/main.json`: English UI labels, timeline instructions, status messages, and error hints [locales/en/main.json:1-28]().
* `locales/zh/main.json`: Chinese UI equivalents [locales/zh/main.json:1-28]().
* `locales/en/nodeDefs.json`: English display names and tooltips for all registered ComfyUI nodes [locales/en/nodeDefs.json:1-16]().
* `locales/zh/nodeDefs.json`: Chinese translations for node display names and tooltips [locales/zh/nodeDefs.json:1-21]().

```
+-----------------------------------------------------------------+
|               i18n Verification and Pipeline                    |
+-----------------------------------------------------------------+

  [locales/en/main.json] ──┐
                           ▼
  [locales/zh/main.json] ──┼──> tests/smoke_i18n.py load() [tests/smoke_i18n.py:24]
                           │
  [locales/en/nodeDefs.json] ──┐
                           │   ▼
  [locales/zh/nodeDefs.json] ──┴──> Static Key Parity Validation
                                       │
                                       ▼
                     js/minimax_h3_timeline_director.js tr() [tests/smoke_i18n.py:37]
                                       │
                                       ▼
                     Regex CJK Hardcoding Guard [tests/smoke_i18n.py:51]
```

Sources: `tests/smoke_i18n.py`, `locales/en/main.json`, `locales/zh/main.json`

### Static Validation (`smoke_i18n.py`)
To prevent missing translation keys or accidental hardcoded strings, `tests/smoke_i18n.py` performs static verification during test suites:
* Asserts key parity between `en` and `zh` dictionaries for timeline UI labels [tests/smoke_i18n.py:33]().
* Verifies that all expected node classes [tests/smoke_i18n.py:10-21]() are fully defined in both `nodeDefs.json` files [tests/smoke_i18n.py:34]().
* Scans `js/minimax_h3_timeline_director.js` for `tr("KEY")` patterns and asserts that every used key exists in `en` timeline dictionaries [tests/smoke_i18n.py:36-39]().
* Enforces a zero-tolerance policy for hardcoded CJK characters in backend Python files (`__init__.py`, `minimax_h3_timeline_director.py`, `minimax_h3_finite_segments.py`, `preset_nodes.py`, etc.) via regular expression scanning (`[\u3400-\u9fff]`) [tests/smoke_i18n.py:43-51]().

---

## Summary of Preset Actions and States

| Action / Mode | Function / Class | Description |
| :--- | :--- | :--- |
| **Export Configuration** | `MiniMaxH3PresetExporter.execute(..., "configuration")` [preset_nodes.py:29]() | Serializes timeline JSON metadata only, removing local paths, proxies, and hardware-tied checkpoint names. |
| **Export Complete** | `MiniMaxH3PresetExporter.execute(..., "complete")` [preset_nodes.py:29]() | Copies timeline JSON along with all referenced video, image, and audio assets into a self-contained local folder. |
| **Preset Loading** | `MiniMaxH3PresetLoader.execute()` [tests/smoke_presets.py:67]() | Reads `preset.json` from the local preset directory, materializes assets if necessary, and feeds preset data into the planner. |
| **Sync Event** | `PromptServer.instance.send_sync()` [tests/smoke_presets.py:74]() | Broadcasts the `minimax_h3_preset_applied` event back to the frontend UI to update the timeline canvas state. |

Sources: `preset_nodes.py`, `tests/smoke_presets.py`

---

# Page: Segmented Generation Engine

# Segmented Generation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example_workflows/MiniMaxH3全功能合一低内存视频输出工作流.json
- minimax_h3_finite_segments.py
- segment_video_sampler.py

</details>



The Segmented Generation Engine handles long-video execution for MiniMax H3 within ComfyUI-MiniMaxH3-TimelineDirector. Because transformer-based video models have strict temporal context limits, the engine decomposes extended user timelines into discrete, overlapping chunks. It manages latent tensor continuation across segment seams, synchronizes audio tracks, integrates with native ComfyUI loop blocks, and provides a low-memory variant that spills intermediate decodes to disk.

For deeper technical implementation details, refer to the child pages:
- [Finite Segment Sampler and Plan Expansion](#3.1)
- [Latent Continuation and Drift-Control](#3.2)
- [Audio Continuity and Locked Audio](#3.3)
- [Native Loop Node Set](#3.4)
- [Low-Memory Segment Video Sampler](#3.5)

---

## 3.1 Finite Segment Sampler and Plan Expansion

Long-video generation begins by transforming a global timeline plan into a sequence of finite segments governed by the MiniMax H3 temporal grid constraints. The system enforces a specific frame structure (`5+17n`) to match the underlying architecture's native block sizing. Overlap regions between segments are aligned to ensure smooth transitions, and acyclic graph expansion constructs the execution pipeline using `GraphBuilder`.

For complete details on segment plan creation, grid enforcement, and trimming nodes, see [Finite Segment Sampler and Plan Expansion](#3.1).

### Diagram: Plan Expansion Architecture

```mermaid
graph TD
    A["Timeline Plan Input"] --> B["_prepare_finite_plan()"]
    B --> C["_prepare_timeline_segments()"]
    C --> D["5+17n Frame Grid Calculator"]
    D --> E["GraphBuilder Acyclic Expansion"]
    E --> F["Finalize and Trim Nodes"]

    sub:CodeEntities[Code Entities]
    style sub:CodeEntities fill:none,stroke:none
```

Sources: `minimax_h3_finite_segments.py:1-43`

---

## 3.2 Latent Continuation and Drift-Control

To prevent visual drift and abrupt scene changes across segment boundaries, the engine carries forward direct AV latent tails from preceding segments into subsequent generation passes. Linear temporal noise masks govern how much historical context is retained, while model patching utilities (`drift_control_av`) intervene during sampling steps to stabilize visual consistency.

For detailed mechanics on latent tail carry, noise masking formulas, and experimental guide nodes, see [Latent Continuation and Drift-Control](#3.2).

### Diagram: Latent Continuation Seam Bridge

```mermaid
graph TD
    L1["Segment N Latent Tail"] --> M["_apply_linear_temporal_noise_mask()"]
    M --> P["drift_control_av Model Patch"]
    P --> L2["Segment N+1 Initial Latent"]

    sub:CodeEntities[Code Entities]
    style sub:CodeEntities fill:none,stroke:none
```

Sources: `minimax_h3_finite_segments.py:20-38`, `segment_video_sampler.py:21-22`

---

## 3.3 Audio Continuity and Locked Audio

Audio handling supports both generated soundtracks and locked original audio assets. The engine manages locked audio slices, silent padding, and master audio nodes alongside the video latent path. Soft AV half-cosine release curves and precise audio trimming functions ensure that audio streams align seamlessly across segment seams without clicks or phase artifacts.

For complete coverage of audio slicing, masking paths, and seam concatenation, see [Audio Continuity and Locked Audio](#3.3).

Sources: `minimax_h3_finite_segments.py:96-121`, `segment_video_sampler.py:59-90`

---

## 3.4 Native Loop Node Set

The native loop node set provides stateful execution tracking across multiple sampling iterations. Nodes such as `MiniMaxH3SegmentVideoInitialize` and archive/accumulate handlers manage the `FiniteLoopState` data structure. This design integrates cleanly with ComfyUI's standard `Start Loop` and `End Loop` execution blocks.

For a full breakdown of loop node definitions and state payloads, see [Native Loop Node Set](#3.4).

### Diagram: Loop State Execution Cycle

```mermaid
graph TD
    Init["MiniMaxH3SegmentVideoInitialize"] --> State["FiniteLoopState Data"]
    State --> Arch["MiniMaxH3SegmentVideoArchive"]
    Arch --> State

    sub:CodeEntities[Code Entities]
    style sub:CodeEntities fill:none,stroke:none
```

Sources: `segment_video_sampler.py:93-176`

---

## 3.5 Low-Memory Segment Video Sampler

When working with high-resolution or very long timelines, GPU VRAM constraints can cause out-of-memory errors. The low-memory variant implemented in `segment_video_sampler.py` utilizes a spill-directory architecture. Each generated segment is decoded and encoded into an intermediate MP4 file on disk (`SPILL_ROOT`). The engine offloads tensors between segments, leverages `H3_MERGED_FP16` configurations, and performs final disk-level assembly and cleanup.

For implementation details on temporary directory management, stream offloading, and final muxing, see [Low-Memory Segment Video Sampler](#3.5).

Sources: `segment_video_sampler.py:37-56`, `segment_video_sampler.py:93-176`

---

# Page: Finite Segment Sampler and Plan Expansion

# Finite Segment Sampler and Plan Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FINITE_SEGMENT_EXPANSION_CN.md
- experimental_latent_guide.py
- minimax_h3_finite_segments.py
- tests/smoke_finite_segments.py
- tests/smoke_latent_guide.py

</details>



## Purpose and Scope

This page details the implementation of the segmented generation engine's core planning and sampling mechanism: **Finite Segment Sampler and Plan Expansion**. This architecture enables long-video generation in MiniMax H3 by breaking down a timeline timeline plan into discrete segment definitions, enforcing the rigid `5 + 17n` frame grid, managing temporal overlap alignment via noise masking and drift control, and utilizing ComfyUI's `GraphBuilder` for dynamic acyclic graph expansion.

Sources: `minimax_h3_finite_segments.py:1-43]`, `docs/FINITE_SEGMENT_EXPANSION_CN.md:1-34]()`

---

## Plan Expansion and Timeline Segment Preparation

Long-video generation begins with plan expansion, orchestrated by `MiniMaxH3FiniteSegmentExpansion` and its internal helper routines (such as `_prepare_finite_plan` and `_prepare_timeline_segments`). 

The expansion process ingests an authored timeline plan (`MINIMAX_H3_TIMELINE_PLAN`), user-supplied segment prompts, overlap constraints, and segment counts. It splits the total generation scope into discrete segment plans (`MINIMAX_H3_FINITE_SEGMENT_PLAN`), validating that each segment conforms to the required frame boundaries and metadata structures before execution [tests/smoke_finite_segments.py:151-157]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 -->|UserAuthoring| sub6
    
    subgraph NaturalLanguageSpace
        A["TimelineUIAndPrompts"] --> B["SegmentPromptSplitting"]
    end

    subgraph CodeEntitySpace
        C["MiniMaxH3FiniteSegmentExpansion.execute"] --> D["_prepare_finite_plan"]
        D --> E["_prepare_timeline_segments"]
        E --> F["FiniteSegmentPlan"]
    end

    Sources: `minimax_h3_finite_segments.py:1-43]`, `tests/smoke_finite_segments.py:148-157]()`
```

Sources: `minimax_h3_finite_segments.py:1-43]`, `tests/smoke_finite_segments.py:148-157]()`

---

## The 5+17n Frame Grid and Overlap Alignment

MiniMax H3 models require video latents and token lengths to adhere strictly to a specific temporal structure: the **`5 + 17n` frame grid**. 

To satisfy this constraint, helper functions in the module validate and snap requested frame counts:
- `_valid_guide_frames(requested)`: Adjusts frame counts to conform to the `5 + 17n` progression (`1`, `5`, `22`, `39`, etc.) [experimental_latent_guide.py:35-41]().
- `_video_latent_t(frame_count)`: Computes the corresponding H3 video token length required by the transformer backbone [experimental_latent_guide.py:43-45]().

### Overlap Alignment and Noise Masking
When adjacent segments overlap, the engine configures temporal noise masks via `_apply_linear_temporal_noise_mask` [experimental_latent_guide.py:98-115](). This function copies the tail latents from the preceding segment into the target segment's start window and sets up a linear temporal gradient mask (where `0` preserves the input tail and `1` fully denoises new content).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["OverlapFrameConfig"] --> B["TemporalNoiseMasking"]
    end

    subgraph CodeEntitySpace
        C["_valid_guide_frames"] --> D["_video_latent_t"]
        D --> E["_apply_linear_temporal_noise_mask"]
    end

    Sources: `experimental_latent_guide.py:35-115]()`
```

Sources: `experimental_latent_guide.py:35-115]()`

---

## GraphBuilder Acyclic Expansion and Sampler Nodes

The execution of finite segment sampling is driven by `MiniMaxH3FiniteSegmentSampler`, which consumes a `FiniteSegmentPlan` and dynamically constructs a ComfyUI execution subgraph using `GraphBuilder` [minimax_h3_finite_segments.py:41]().

### Dynamic Subgraph Assembly
1. **Model & Sampler Binding**: The sampler iterates through each segment plan, provisioning samplers with shared seeds and custom sigmas (`_selflift_settings`) [minimax_h3_finite_segments.py:45-93]().
2. **Audio and Video Slicing**: Depending on the timeline audio mode (`_locked_audio_for_plan`, `_finite_locked_audio_asset`), the engine routes locked soundtracks or silent audio slices (`MiniMaxH3LockedAudioSlice`, `MiniMaxH3SilentAudioSlice`) to each segment [minimax_h3_finite_segments.py:162-183]().
3. **Trim & Finalize Nodes**: Once all segments are sampled and decoded, individual video/audio streams are concatenated, trimmed to match the target output frames, and assembled into the final output bundle.

Sources: `minimax_h3_finite_segments.py:41-183]`, `tests/smoke_finite_segments.py:83-111]()`

---

# Page: Latent Continuation and Drift-Control

# Latent Continuation and Drift-Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FINITE_SEGMENT_EXPANSION_CN.md
- drift_control_av.py
- experimental_latent_guide.py
- minimax_h3_finite_segments.py
- tests/smoke_drift_control.py
- tests/smoke_latent_guide.py
- tests/smoke_timeline_segments.py

</details>



## Purpose and Scope
This page details the mechanisms responsible for maintaining temporal and audio-visual continuity across finite video segment boundaries in the ComfyUI-MiniMaxH3-TimelineDirector plugin. It covers direct AV latent tail carry, linear temporal noise masks, schedule-matched prefix masking via `drift_control_av.py`, visual difference metrics, and experimental latent guide nodes.

Sources: `minimax_h3_finite_segments.py:1-43` [minimax_h3_finite_segments.py:1-43](), `experimental_latent_guide.py:1-106` [experimental_latent_guide.py:1-106](), `drift_control_av.py:1-60` [drift_control_av.py:1-60]()

---

## 1. Direct AV Latent Tail Extraction and Frame Grid Alignment
MiniMax H3 video and audio are processed as a nested tensor (`NestedTensor`) containing a 5D video stream (`[B, 24, T, H, W]`) and a 4D audio latent (`[B, 32, C, S]`). When finite segments are chained together, the sampling engine extracts the trailing token block of the preceding segment's latent to condition the next segment.

Frame grid alignment is governed by the `5 + 17*n` rule implemented in `_valid_guide_frames` and `_video_latent_t`:
- Frame counts must resolve such that video tokens map cleanly onto the H3 temporal compression schedule.
- `_h3_streams` in `experimental_latent_guide.py` validates both video and audio stream dimensions before any tail extraction occurs.

Sources: `experimental_latent_guide.py:19-46` [experimental_latent_guide.py:19-46](), `minimax_h3_finite_segments.py:180-210` [minimax_h3_finite_segments.py:180-210]()

---

## 2. Linear Temporal Noise Masks
The function `_apply_linear_temporal_noise_mask` constructs schedule-aware noise masks for latent continuation seams. 

```
┌─────────────────────────────────────────────────────────────┐
│                 _apply_linear_temporal_noise_mask           │
├──────────────────────────┬──────────────────────────────────┤
│ Input Tensors            │ target_latent, source_latent     │
├──────────────────────────┼──────────────────────────────────┤
│ Video Token Extraction   │ source_video[:1, :, -tokens:]    │
├──────────────────────────┼──────────────────────────────────┤
│ Gradient Ramping         │ torch.linspace(0.0, 1.0, steps)  │
└──────────────────────────┴──────────────────────────────────┘
```

### Key Parameters and Behaviors
- **Gradient Mode (`gradient=True`)**: The noise mask ramps linearly from `0.0` (fully preserved input from the tail) to `1.0` (fully denoised new content) across the overlap window.
- **Fixed Mode (`gradient=False`)**: The noise mask stays at `0.0` across the overlap window to strictly preserve the copied guide latent, stepping to `1.0` for new frames.
- **Audio Soft Release (`audio_soft_release=True`)**: Applies a half-cosine release curve over audio overlap tokens to avoid popping artifacts at segment seams.

Sources: `experimental_latent_guide.py:98-178` [experimental_latent_guide.py:98-178]()

---

## 3. Drift-Control AV Model Patching
Drift-Control AV (`drift_control_av.py`) provides schedule-matched prefix masking adapted from context-loop architectures. Instead of modifying the saved predecessor latent on disk, it alters only the disposable video prefix used during the active sampling run.

### Core Classes and Functions
- `_schedule_values(sigmas)`: Extracts finite, non-negative scheduler sigmas in descending order [drift_control_av.py:22-34]().
- `apply_dynamic_prefix_mask`: Computes temporal prefix weights across `prefix_steps` and `taper_steps`, scaling by the active noise ratio [drift_control_av.py:80-117]().
- `_DriftControlMaskState`: Binds active latent shapes and sigmas to the model wrapper, generating live video and audio masks per diffusion step [drift_control_av.py:119-172]().
- `install_drift_control_av_model`: Patches the ComfyUI model instance with `denoise_mask_function` and model wrappers [drift_control_av.py:170-220]().

Sources: `drift_control_av.py:1-220` [drift_control_av.py:1-220]()

---

## 4. Experimental Latent Guide Nodes and Metrics
The module `experimental_latent_guide.py` defines nodes for A/B testing direct latent continuity against standard RGB-to-VAE encoding paths.

### Registered Nodes
- `MiniMaxH3AddLatentGuide`: Injects a cropped source latent tail directly into target conditioning keyframes (`minimax_keyframes`) [experimental_latent_guide.py:47-96]().
- `MiniMaxH3VisualDifferenceMetrics`: Computes Mean Absolute Error (MAE) and difference metrics between reference and comparison tensors for quality evaluation [experimental_latent_guide.py:100-140]().

Sources: `experimental_latent_guide.py:1-140` [experimental_latent_guide.py:1-140]()

---

## 5. Architecture and Data Flow

### Diagram: Natural Language Space to Code Entity Space (Drift-Control & Masking)
```mermaid
graph TD
    A["Natural Language: Scheduler Sigmas"] --> B["Code: _schedule_values(sigmas)"]
    B --> C["Code: drift_control_step_count(sigmas)"]
    D["Natural Language: Live Denoising Step"] --> E["Code: _DriftControlMaskState._update_masks()"]
    E --> F["Code: apply_dynamic_prefix_mask()"]
    F --> G["Code: temporal_prefix_weights()"]
    G --> H["Code: install_drift_control_av_model()"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `drift_control_av.py:22-120` [drift_control_av.py:22-120](), `tests/smoke_drift_control.py:56-114` [tests/smoke_drift_control.py:56-114]()

### Diagram: Finite Segment Latent Continuation Pipeline
```mermaid
graph TD
    A["Segment N-1 Output Latent"] --> B["MiniMaxH3FiniteLatentContinuation"]
    B --> C["_apply_linear_temporal_noise_mask"]
    C --> D["install_drift_control_av_model"]
    D --> E["Segment N Sampler Execution"]
    E --> F["MiniMaxH3FiniteSegmentFinalize"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `minimax_h3_finite_segments.py:180-250` [minimax_h3_finite_segments.py:180-250](), `tests/smoke_timeline_segments.py:85-120` [tests/smoke_timeline_segments.py:85-120]()

---

# Page: Audio Continuity and Locked Audio

# Audio Continuity and Locked Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FINITE_SEGMENT_EXPANSION_CN.md
- experimental_latent_guide.py
- minimax_h3_finite_segments.py
- tests/smoke_latent_guide.py

</details>



## Purpose and Scope

This page covers the technical implementation of audio handling, locked soundtracks, noise-mask alignment across audio/video nested tensors, the Soft AV half-cosine release mechanism, and cross-segment audio concatenation within the MiniMax H3 timeline generation engine.

Sources:
- `minimax_h3_finite_segments.py:1-183`
- `experimental_latent_guide.py:98-178`

---

## Locked Audio and Soundtrack Management

When a user defines a locked soundtrack or enables a reference video's original soundtrack, the generation engine ensures that PCM data remains consistent across segment boundaries. 

The system provides several core functions in `minimax_h3_finite_segments.py`:
- `_decode_locked_audio_file`: Caches decoded PCM streams via `@lru_cache(maxsize=8)` using file modification timestamps (`modified_ns`) and file size (`file_size`) as cache keys to avoid stale audio reuse [minimax_h3_finite_segments.py:96-110]().
- `_locked_audio_pcm`: Resolves asset paths, checks file stats, and invokes `_decode_locked_audio_file` [minimax_h3_finite_segments.py:112-120]().
- `_video_soundtrack_lock_for_plan`: Extracts and encapsulates enabled reference-video audio clips into a unified `timeline_video_audio` lock descriptor [minimax_h3_finite_segments.py:123-160]().
- `_locked_audio_for_plan`: Resolves explicit locked audio assets or falls back to the reference video soundtrack if enabled [minimax_h3_finite_segments.py:162-177]().

```mermaid
graph TD
    A["TimelinePlan"] --> B["_locked_audio_for_plan"]
    B -->|Explicit Audio| C["Audio Asset File"]
    B -->|Fallback| D["_video_soundtrack_lock_for_plan"]
    C --> E["_locked_audio_pcm"]
    D --> E
    E --> F["_decode_locked_audio_file"]
    F -->|LRU Cache Hit/Miss| G["Decoded PCM Dictionary"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Locked Audio Resolution and Caching Flow*

Sources:
- `minimax_h3_finite_segments.py:96-177`

---

## AV Mask/Sigma Path and Nested Tensor Alignment

MiniMax H3 represents video and audio simultaneously inside a ComfyUI `NestedTensor`. The latent structure contains two distinct tensor streams: a 5D video latent stream (shape `[B, 24, T, H, W]`) and a 4D audio latent stream (shape `[B, 32, C, T_audio]`). 

During segment continuation, noise masks control how much of the previous segment's latent tail is preserved versus denoised:
- A noise mask value of `0.0` preserves the input tensor entirely (locked/guide region).
- A noise mask value of `1.0` allows full denoising (new content region).

The function `_apply_linear_temporal_noise_mask` in `experimental_latent_guide.py` constructs these temporal noise ramps for both video and audio streams [experimental_latent_guide.py:98-178]().

```mermaid
graph TD
    A["target_latent & source_latent"] --> B["_h3_streams"]
    B --> C["target_video & target_audio"]
    B --> D["source_video & source_audio"]
    C --> E["_apply_linear_temporal_noise_mask"]
    D --> E
    E --> F["video_mask & audio_mask Generation"]
    F --> G["Noise Masked NestedTensor Output"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: AV Nested Tensor and Noise Mask Pipeline*

Sources:
- `experimental_latent_guide.py:19-28`, `experimental_latent_guide.py:98-178`

---

## Soft AV Half-Cosine Release

To prevent abrupt audio clicks or phase artifacts at segment seams when audio latents overlap, the system implements a Soft AV half-cosine release curve. 

When `audio_soft_release=True` is passed to `_apply_linear_temporal_noise_mask`, the audio noise mask transitions smoothly from `0.0` (fully preserved overlap) to `1.0` (fully denoised active generation) using a half-cosine curve [experimental_latent_guide.py:177-178]() and `tests/smoke_latent_guide.py:89-104`():

$$\text{release}(t) = 0.5 - 0.5 \cdot \cos\left(\frac{\pi \cdot i}{N}\right)$$

where $i$ represents the index within the release window and $N$ is the step count of the release interval.

Sources:
- `experimental_latent_guide.py:177-178`
- `tests/smoke_latent_guide.py:89-105`

---

## Audio Trimming, Seam Concatenation, and Cross-Segment Continuity

Across finite segment boundaries, audio tracks must be trimmed, aligned, and concatenated without temporal drift. The pipeline uses ComfyUI's standard `AudioConcat` utility (`comfy_extras.nodes_audio`) [minimax_h3_finite_segments.py:18]() alongside custom audio segment extraction logic. 

When combining consecutive segments:
1. Individual segment audio buffers are decoded or sliced to match the precise start and end frame grid (`5 + 17*n`).
2. Overlapping audio regions apply the temporal noise masks and soft release ramps.
3. Seams are concatenated sequentially to form a continuous output soundtrack for the final video asset.

Sources:
- `minimax_h3_finite_segments.py:18`
- `docs/FINITE_SEGMENT_EXPANSION_CN.md:18-24`

---

# Page: Native Loop Node Set

# Native Loop Node Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json
- minimax_h3_finite_segments.py

</details>



## Purpose and Scope
This page documents the Native Loop Node Set implemented for ComfyUI-MiniMaxH3-TimelineDirector. The loop node set orchestrates long-video multi-segment generation by integrating finite segment plans with ComfyUI's native iterative execution blocks (`StartLoop` and `EndLoop`). It defines custom data types—specifically `FiniteLoopState`—and provides nodes to initialize, select, prepare, accumulate, and finalize loop iterations.

Sources: `[minimax_h3_finite_segments.py:41-43]`, `[example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:123-155]()`

---

## Loop Node Catalog and Responsibilities
The native loop node set consists of specialized custom nodes that manage state across segment boundaries during graph execution:

- **`MiniMaxH3FiniteLoopInitialize`**: Accepts a `MINIMAX_H3_FINITE_SEGMENT_PLAN` (`FiniteSegmentPlan`) and initializes the starting state wrapper (`FiniteLoopState`), determining the total segment count.
- **`MiniMaxH3FiniteLoopSelect`**: Extracts the current segment configuration and index from the loop state during an active iteration.
- **`MiniMaxH3FiniteLoopPrepare`**: Resolves segment-specific assets, reference latents, noise masks, and guidance parameters for the current iteration index.
- **`MiniMaxH3FiniteLoopAccumulate`**: Collects and bundles generated video latents, audio streams, and continuation data from the current segment, merging them into the evolving loop state for the next iteration.
- **`MiniMaxH3FiniteLoopFinish`**: Consolidates the final loop state after all segments have been processed, releasing intermediate buffers and outputting the final concatenated media assets.

Sources: `[minimax_h3_finite_segments.py:41-43]`, `[example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:123-155]()`

---

## `FiniteLoopState` Contents and Lifecycle
The `FiniteLoopState` custom type (`MINIMAX_H3_FINITE_LOOP_STATE`) serves as the mutable context container passed through ComfyUI loop wires. 

### Data Structure Contents
- `plan`: Reference to the underlying finite segment plan (`FiniteSegmentPlan`).
- `currentIndex`: Current integer iteration index representing the active segment.
- `totalSegments`: Total count of segments to be generated.
- `accumulatedLatents`: List or nested tensor container holding the completed latent frames from previous segments for drift-control and continuation.
- `accumulatedAudio`: Assembled audio timeline segments corresponding to generated frames.

Sources: `[minimax_h3_finite_segments.py:41-43]()`

---

## Integration with ComfyUI Start / End Loop Blocks
The native loop node set relies on standard ComfyUI control flow constructs (`StartLoop` and `EndLoop`) to execute iterative segment generation without requiring custom monolithic Python loops in the sampler body.

### Graph Topologies
1. **Initialization**: The `FiniteSegmentPlan` output from `MiniMaxH3TimelinePlanner` flows into `MiniMaxH3FiniteLoopInitialize`.
2. **Loop Entry**: The initial `FiniteLoopState` connects to the `initial_iteration_value` input of ComfyUI's `StartLoop` node.
3. **Iteration Body**: Inside the loop block, `MiniMaxH3FiniteLoopSelect` and `MiniMaxH3FiniteLoopPrepare` parse the `current_iteration_value` to set up sampling parameters for KSamplers and VAE decoders.
4. **Loop Exit / Accumulation**: The generated outputs pass through `MiniMaxH3FiniteLoopAccumulate`, whose state output connects back to the loop accumulator input of `EndLoop`.

Sources: `[example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:123-155]()`

---

## Loop Execution Flow Diagram
The following diagram maps the conceptual user loop actions to the underlying ComfyUI-MiniMaxH3-TimelineDirector code entities and graph nodes.

```mermaid
graph TD
    A["UserTimelinePlan"] --> B["MiniMaxH3TimelinePlanner"]
    B -->|"FiniteSegmentPlan"| C["MiniMaxH3FiniteLoopInitialize"]
    C -->|"InitialLoopState"| D["StartLoop"]
    D -->|"current_iteration_value"| E["MiniMaxH3FiniteLoopSelect"]
    E -->|"SegmentParameters"| F["MiniMaxH3FiniteLoopPrepare"]
    F -->|"SegmentSamplingContext"| G["KSampler / Segment Sampler"]
    G -->|"GeneratedSegmentLatents"| H["MiniMaxH3FiniteLoopAccumulate"]
    H -->|"UpdatedLoopState"| I["EndLoop"]
    I -->|"FinalLoopState"| J["MiniMaxH3FiniteLoopFinish"]
    J -->|"AssembledVideoAndAudio"| K["SaveVideo / Preview"]
```
Sources: `[minimax_h3_finite_segments.py:41-43]`, `[example_workflows/MiniMaxH3原生Loop有限分段示例工作流.json:123-155]()`

---

## State Data Flow Diagram
This diagram illustrates how data flows through the `FiniteLoopState` across consecutive segment iterations.

```mermaid
graph LR
    subgraph "Iteration N"
        S1["FiniteLoopState(N)"] --> P1["MiniMaxH3FiniteLoopSelect"]
        P1 --> P2["MiniMaxH3FiniteLoopPrepare"]
        P2 --> S2["Sampling Pipeline"]
        S2 --> ACC["MiniMaxH3FiniteLoopAccumulate"]
    end
    subgraph "Iteration N+1"
        ACC -->|"FiniteLoopState(N+1)"| NX["Next StartLoop Iteration"]
    end
```
Sources: `[minimax_h3_finite_segments.py:41-43]()`

---

# Page: Low-Memory Segment Video Sampler

# Low-Memory Segment Video Sampler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- example_workflows/MiniMaxH3全功能合一低内存视频输出工作流.json
- segment_video_sampler.py

</details>



### Purpose and Scope

The Low-Memory Segment Video Sampler solves the out-of-memory (OOM) limitations encountered when generating long-form videos in ComfyUI using MiniMax H3. Traditional samplers retain the entire uncompressed RGB tensor timeline and dense latent checkpoints in RAM. The memory-bounded segment video sampler implemented in `segment_video_sampler.py` introduces a spill-directory architecture. It decodes and encodes each generated segment into temporary MP4 video files on disk, offloads intermediate tensors, manages audio continuity via sliding window truncation, and performs a final disk-level assembly before purging temporary artifacts [CHANGELOG.md:12-13](), [segment_video_sampler.py:1-35]().

Sources: `CHANGELOG.md:1-35](), [segment_video_sampler.py:1-35()`

---

## Spill-Directory Architecture and Initialization

To prevent memory exhaustion during long sequence generation, `segment_video_sampler.py` establishes a dedicated temporary storage workspace within ComfyUI's temp directory [segment_video_sampler.py:40-47](). 

The initialization sequence is managed by `_spill_root()`, which resolves the base temp path, creates a sub-directory named `minimax_h3_segment_spill`, and automatically prunes any stale spill directories older than 24 hours [segment_video_sampler.py:40-47](). The function `_inside_spill()` enforces security constraints by validating that any target file path resides strictly within this designated spill root [segment_video_sampler.py:50-56]().

When starting a low-memory sampling job, the node `MiniMaxH3SegmentVideoInitialize` consumes a `FiniteSegmentPlan` and instantiates a `FiniteLoopState` dictionary containing an isolated UUID-based run directory, iteration counters, and accumulator references [segment_video_sampler.py:93-123]().

```mermaid
graph TD
    A["FiniteSegmentPlan"] --> B["MiniMaxH3SegmentVideoInitialize"]
    B --> C["_spill_root()"]
    C --> D["DiskSpillDirectory"]
    B --> E["FiniteLoopState"]
    
    sub: "Spill Lifecycle"
    C --> F["CleanupStaleDirs"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Initialization and spill directory setup flow mapping to `segment_video_sampler.py` entities.*

Sources: `segment_video_sampler.py:37-123()`

---

## Per-Segment Decode, Encode, and Offload

As each finite segment completes sampling, `MiniMaxH3SegmentVideoArchive` processes the raw sampled latents [segment_video_sampler.py:126-177](). The execution pipeline performs the following steps:
1. Unbinds nested temporal latents if present and decodes them via `vae.decode()` [segment_video_sampler.py:151-153]().
2. Decodes segment audio via `vae_decode_audio()` unless locked audio or muted flags are active [segment_video_sampler.py:156-158]().
3. Trims opening overlap frames using `_valid_guide_frames()` to align segment seams [segment_video_sampler.py:159-164]().
4. Wraps frames into a video component structure via `InputImpl.VideoFromComponents` and saves them to disk as H.264 MP4 files at CRF 18.0 inside the active spill directory (`segment_XXX.mp4`) [segment_video_sampler.py:171-176]().

To handle audio boundary seams across segments, helper functions `_trim_audio_head()` and `_trim_audio_tail()` adjust waveform lengths relative to frame overlap rates, while `_concat_audio()` stitches waveforms together [segment_video_sampler.py:59-90]().

Memory offloading (`spill-seg-offload`) explicitly evicts per-segment decoded frames and superseded accumulated tensors immediately after merging [CHANGELOG.md:30-30](). Additionally, setting the environment variable `H3_MERGED_FP16=1` forces merged frames to be stored in 16-bit floating point precision, halving memory usage without perceptual degradation [CHANGELOG.md:30-30]().

```mermaid
graph TD
    A["sampled_latent"] --> B["MiniMaxH3SegmentVideoArchive"]
    B --> C["vae.decode()"]
    B --> D["vae_decode_audio()"]
    C --> E["_valid_guide_frames()"]
    E --> F["InputImpl.VideoFromComponents"]
    F --> G["MP4SegmentFile"]
    
    sub: "Audio Seams"
    D --> H["_trim_audio_head()"]
    D --> I["_trim_audio_tail()"]
    H --> J["_concat_audio()"]
    I --> J
    
    classDef default stroke:#000,fill:none;
```
*Figure 2: Per-segment archiving and audio slicing pipeline across functions in `segment_video_sampler.py`.*

Sources: `CHANGELOG.md:1-33](), [segment_video_sampler.py:59-177()`

---

## Final Assembly and Cleanup

Once all segments have been individually processed, encoded to disk, and offloaded from active memory, the final assembly node consolidates the temporary video files into a single master container [CHANGELOG.md:12-13](). 

The workflow integrates directly with standard output nodes, as demonstrated in `MiniMaxH3全功能合一低内存视频输出工作流.json`, where the `MiniMaxH3FiniteSegmentVideoSampler` routes its `Final Video` output directly into ComfyUI's `SaveVideo` node [example_workflows/MiniMaxH3全功能合一低内存视频输出工作流.json:157-217](). Following assembly, the spill directory context and its temporary MP4 files are purged to ensure no residual data remains on disk [CHANGELOG.md:12-13](), [segment_video_sampler.py:40-47]().

Sources: `CHANGELOG.md:1-33](), [segment_video_sampler.py:40-47](), example_workflows/MiniMaxH3全功能合一低内存视频输出工作流.json:157-217()`

---

# Page: SelfLift Two-Stage Runtime

# SelfLift Two-Stage Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [selflift_runtime/NOTICE.md
- selflift_runtime/__init__.py
- selflift_runtime/nodes.py

</details>



The SelfLift Two-Stage Runtime is a bundled progressive-resolution sampling runtime integrated into MiniMax H3 Timeline Director. Derived from `facok/comfyui-SelfLift` and adapted for MiniMax H3 latent-upscaler architectures, it accelerates long-video segment generation by executing initial sampling steps on a spatially downscaled latent, lifting the clean endpoint to target resolution using an upscaler or consistency lift, re-noising at a transition sigma, and completing the schedule at full resolution [selflift_runtime/NOTICE.md:1-7](), [selflift_runtime/nodes.py:1-13]().

Sources:
- `selflift_runtime/NOTICE.md:1-8`
- `selflift_runtime/nodes.py:1-13`

## Architecture and Segment Integration

The runtime plugs directly into the segment sampling pipeline to handle nested audio-video latents and high-resolution video continuations. It exposes nodes such as `SelfLiftH3Sampler` for audio-video models and manages low-resolution temporal carries across chunked timeline segments [selflift_runtime/__init__.py:1-5](), [selflift_runtime/nodes.py:81-118]().

```mermaid
flowchart TD
    subcode ["Natural Language to Code Entity Mapping"]
        Node["SelfLiftH3Sampler\n(selflift_runtime/nodes.py)"]
        Engine["progressive_sample\n(selflift_runtime/selflift.py)"]
        Upscale["h3_upscaler\n(selflift_runtime/h3_upscaler.py)"]
        Tiling["h3_tiling\n(selflift_runtime/h3_tiling.py)"]
        TST["h3_tst\n(selflift_runtime/h3_tst.py)"]

        Node -->|Calls| Engine
        Engine -->|Invokes| Upscale
        Upscale -->|Passes To| Tiling
        Engine -->|Uses| TST
    end
```
Sources:
- `selflift_runtime/__init__.py:1-6`
- `selflift_runtime/nodes.py:81-118`

## Progressive Sampling Flow

```mermaid
sequenceDiagram
    participant S as "SelfLiftH3Sampler"
    participant E as "progressive_sample"
    participant U as "h3_upscaler"
    participant F as "EulerSampler"

    Note over S,F: "Stage 1: Low-Resolution Sampling"
    S->>E: "Run initial steps on downscaled latent"
    E->>F: "Sample up to transition_step"
    Note over S,F: "Stage 2: Resolution Lift & Re-noising"
    E->>U: "Upscale latent via h3_upscaler"
    Note over S,F: "Stage 3: Full-Resolution Finish"
    E->>F: "Complete schedule at target resolution"
```
Sources:
- `selflift_runtime/nodes.py:1-158`

## Child Page Index

For detailed technical breakdowns of the components making up the SelfLift Two-Stage Runtime, refer to the following child pages:

- **Progressive Sampling Nodes**: Covers `SelfLiftH3Sampler`, `SelfLiftImageSampler`, `SelfLiftH3TST`, and the `progressive_sample` engine parameters including `transition_step`, `lowres_scale`, `rho`, `w_min`/`w_max`, and low-res carry mechanisms. For details, see [Progressive Sampling Nodes](#4.1).
- **Latent Upscaling, Tiling and Diagnostics**: Covers `h3_upscaler` model loading and compatibility checks, `h3_tiling` for high-resolution passes, `h3_tst` temporal state transport, and diagnostics and wall-time instrumentation via `_StageTimer`. For details, see [Latent Upscaling, Tiling and Diagnostics](#4.2).

Sources:
- `selflift_runtime/nodes.py:1-72`

---

# Page: Progressive Sampling Nodes

# Progressive Sampling Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/images/two-stage-controls.png
- selflift_runtime/nodes.py
- selflift_runtime/selflift.py

</details>



## Purpose and Scope

This page documents the SelfLift two-stage progressive-resolution sampling runtime vendored under `selflift_runtime/` and exposed via specialized nodes in `selflift_runtime/nodes.py`. The progressive sampling engine implements the training-free Artifact-Aware Consistency Lift (arXiv:2609.02036) to perform initial sampling steps on a spatially downscaled latent, lift the clean endpoint to target resolution, re-noise it at the transition sigma, and complete the schedule at full resolution.

Scope covers `SelfLiftH3Sampler`, `SelfLiftImageSampler`, `SelfLiftH3TST`, and the core engine parameters: `transition_step`, `lowres_scale`, `rho`, `w_min/w_max`, and low-resolution carry mechanisms.

Sources: `selflift_runtime/nodes.py:1-13](), [selflift_runtime/selflift.py:1-11]()

---

## Node Catalog and Parameters

The progressive sampling runtime provides three primary nodes tailored for rectified-flow models, with specific handling for MiniMax H3 nested audio-video latents.

### Node Definitions

*   `SelfLiftH3Sampler`: Designed for MiniMax H3 audio-video models using nested AV latents. The audio stream lacks spatial dimensions and passes through the Euler boundary step unchanged `[selflift_runtime/nodes.py:9-11]()`.
*   `SelfLiftImageSampler`: Compatible with standard rectified-flow image models `[selflift_runtime/nodes.py:12-12]()`.
*   `SelfLiftH3TST`: Handles temporal state transport (TST) across segment boundaries.

### Core Parameters

| Parameter | Type | Default / Range | Description |
| :--- | :--- | :--- | :--- |
| `transition_step` | Integer | Schedule-dependent | Step index at which the sampling transitions from low-resolution to high-resolution. Validated against schedule bounds `[selflift_runtime/nodes.py:130-145]()`. |
| `lowres_scale` | Float | `0.5` | Spatial downscaling factor applied to the input latents before the first sampling stage. |
| `rho` | Float | `0.0 - 1.0` | Top-rho inconsistency fraction corrected during the consistency lift `[selflift_runtime/selflift.py:103-137]()`. |
| `w_min` / `w_max` | Float | `0.0 - 2.0` | Minimum and maximum blending weights applied to the residual correction `[selflift_runtime/selflift.py:103-137]()`. |
| `lowres_carry` | Tensor | Optional | Carries low-resolution tail frames across segment boundaries via `_splice_previous_low_tail` `[selflift_runtime/nodes.py:38-40](), [selflift_runtime/nodes.py:93-118]()`. |

Sources: `selflift_runtime/nodes.py:1-13](), [selflift_runtime/nodes.py:38-145](), [selflift_runtime/selflift.py:103-137]()

---

## Progressive Sampling Engine and Execution Flow

The execution engine splits the sampling schedule into two distinct resolution stages governed by `_validate_schedule` and executed under timed wrapper utilities like `_StageTimer` `[selflift_runtime/nodes.py:42-72](), [selflift_runtime/nodes.py:130-145]()`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Start["Model & Latents Input"] --> ValSchedule["_validate_schedule()"]
    ValSchedule --> LowStage["Low-Res Sampling Stage"]
    LowStage --> CleanPred["Clean Endpoint Prediction (Eq. 3)"]
    CleanPred --> PairedLifts["paired_lifts()"]
    PairedLifts --> ConsistencyLift["artifact_aware_consistency_lift()"]
    ConsistencyLift --> Renoise["Re-noise at transition sigma (Eq. 10)"]
    Renoise --> HighStage["High-Res Finishing Stage"]
    HighStage --> Output["Final Latents Output"]
    
    subgraph "SelfLift Engine Flow"
        LowStage
        CleanPred
        PairedLifts
        ConsistencyLift
        Renoise
        HighStage
    end
```

Sources: `selflift_runtime/nodes.py:42-145](), [selflift_runtime/selflift.py:1-137]()

---

## Artifact-Aware Consistency Lift Implementation

The core mathematical operations from Algorithm 1 (mode=zero) of arXiv:2609.02036 are implemented in `selflift_runtime/selflift.py`.

### Paired Lifts (`paired_lifts`)

The function `paired_lifts` computes both a direct latent upsample (`z_lat`) and a pixel-VAE re-encode (`z_pix`) of the low-resolution clean endpoint prediction `[selflift_runtime/selflift.py:18-63]()`. For video latents, `_pixel_anchor_video_single` chunks frames in fp16 GPU memory to avoid high CPU memory overhead during Lanczos upscaling `[selflift_runtime/selflift.py:75-102]()`.

```python
def artifact_aware_consistency_lift(z_lat, z_pix, rho, w_min, w_max, mask=None):
    """Selective correction of the direct lift toward the pixel-VAE anchor (Eqs. 6-9)."""
    if rho <= 0.0 or w_max <= 0.0:
        return z_lat
    if mask is None and rho >= 1.0 and w_min >= 1.0 and w_max >= 1.0:
        return z_pix
    delta = z_pix - z_lat
    # ... calculates per-location inconsistency and blends via w ...
    return z_lat + w * delta
```

Sources: `selflift_runtime/selflift.py:18-138]()

---

## Data Flow and Module Integration

The following diagram maps the natural language concepts of progressive sampling to the specific code functions and classes handling streams, upscaling, and low-res carry states.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Input Latents & Streams"] --> NL2["Low-Res Carry Management"]
        NL2 --> NL3["Two-Stage Euler Sampling"]
        NL3 --> NL4["Resolution Lifting & Correction"]
    end

    subgraph "Code Entity Space"
        CE1["_streams() / _pack()"] --> CE2["_splice_previous_low_tail()"]
        CE2 --> CE3["comfy.sample.sample_custom()"]
        CE3 --> CE4["paired_lifts() & artifact_aware_consistency_lift()"]
    end

    CE1 -.-> CE2
    CE2 -.-> CE3
    CE3 -.-> CE4
```

Sources: `selflift_runtime/nodes.py:81-118](), [selflift_runtime/selflift.py:18-137]()

---

# Page: Latent Upscaling, Tiling and Diagnostics

# Latent Upscaling, Tiling and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- selflift_runtime/diagnostics.py
- selflift_runtime/h3_tiling.py
- selflift_runtime/h3_tst.py
- selflift_runtime/h3_upscaler.py

</details>



This page documents the advanced runtime components responsible for learned latent upscaling (`h3_upscaler.py`), high-resolution spatial tiling (`h3_tiling.py`), Temporal State Transport (`h3_tst.py`), and memory/timing instrumentation (`diagnostics.py`) within the `selflift_runtime` package.

---

## 1. `h3_upscaler` Model Loading and Compatibility

The `h3_upscaler.py` module implements a learned 3D-convolutional latent-space upscaler based on the LBH-123-AI MiniMax H3 Latent Upscaler architecture. It functions as an optional replacement for nearest-neighbor latent interpolation during progressive sampling passes [selflift_runtime/h3_upscaler.py:1-9]().

### Model Pathing and Registration
The module automatically registers `latent_upscale_models` with ComfyUI's `folder_paths` manager at initialization [selflift_runtime/h3_upscaler.py:26-30]():
* Target folder: `ComfyUI/models/latent_upscale_models/`
* Normalization: Group Normalization with 32 groups via `_normalization(channels)` [selflift_runtime/h3_upscaler.py:32-33]()
* Zero-initialization helper: `_zero_module(module)` zeros out network parameters for residual injection stability [selflift_runtime/h3_upscaler.py:36-39]()

### Core Architecture Classes
* `AttnBlock3D`: Implements 3D self-attention by reshaping spatial-temporal tokens, computing scaled dot-product attention via `F.scaled_dot_product_attention`, and projecting outputs back to residual streams [selflift_runtime/h3_upscaler.py:48-64]().
* `ResBlockEmb3D`: Residual block with embedded timestep/scale conditioning, utilizing `nn.SiLU`, group normalization, and zero-initialized output convolutions [selflift_runtime/h3_upscaler.py:67-96]().
* `TemporalConv`: Depthwise-separable 3D temporal convolution operating across time with configurable kernel size (default `5`), maintaining identity skip connections [selflift_runtime/h3_upscaler.py:99-119]().
* `LatentResizer3D`: The primary backbone class combining input/output convolutions, embedding MLPs, alternating `ResBlockEmb3D` and `TemporalConv` layers, and a temporal receptive radius calculator `temporal_receptive_radius()` to prevent seam artifacts during continuation lifting [selflift_runtime/h3_upscaler.py:121-173]().

Sources: `selflift_runtime/h3_upscaler.py:1-175()`

---

## 2. High-Resolution Spatial Tiling (`h3_tiling.py`)

When processing high-resolution video latents, `h3_tiling.py` divides the latent grid into spatial regions to prevent out-of-memory errors on accelerator devices [selflift_runtime/h3_tiling.py:1-8]().

### Region Partitioning and Payload Adaptation
* `_regions(length, tile_count)`: Computes overlapping spatial or temporal slice boundaries based on patch counts, ensuring a safe overlap budget (up to 4 patches) between adjacent tiles [selflift_runtime/h3_tiling.py:17-30]().
* `_packed_layout(signature, payload)`: Reconstructs packed attention layouts for specific tile dimensions, querying parameter signatures of `PackedLayout` dynamically [selflift_runtime/h3_tiling.py:33-38]().
* `_tile_payload(payload, context, video, audio, axis, start, end)`: Adjusts keyframe latents and position identifiers (`position_ids`) to match the spatial dimensions of the active tile window [selflift_runtime/h3_tiling.py:40-71]().

### Tiled Forward Execution
* `_tiled_forward(...)`: Iterates through spatial regions, executing the executor callback on individual tiles while keeping accumulated outputs on the CPU to conserve VRAM [selflift_runtime/h3_tiling.py:74-112](). 
* Overlapping regions are blended using linear ramp windows (`torch.ones` adjusted by triangular weights) and divided by accumulated weights (`video_output.div_(weights.view(window_shape))`) to eliminate seam boundaries [selflift_runtime/h3_tiling.py:94-112](). Note that high-resolution H3 tiling does not support ControlNet inputs (`kwargs.get("control")`) [selflift_runtime/h3_tiling.py:82-83]().

Sources: `selflift_runtime/h3_tiling.py:1-140()`

---

## 3. Temporal State Transport (`h3_tiling.py` to `h3_tst.py`)

The `h3_tst.py` module ports Temporal State Transport (TST) to MiniMax H3's single-stream packed attention architecture [selflift_runtime/h3_tst.py:1-24](). Because H3 lacks a dedicated temporal attention mechanism, TST builds frame-level transport operators directly from spatial mean-pooled post-RoPE queries and keys of the video segment [selflift_runtime/h3_tst.py:5-9]().

### Spectral Tension Calculation
* `_spectral_tension(q, k, v0, frames, rows_per_frame, eps)`: Computes per-head signed Spectral Tension ($T = H_{row} - H_{vN}$) [selflift_runtime/h3_tst.py:45-63](). 
  * $T > 0$ diagnoses over-mixed temporal states.
  * $T < 0$ diagnoses fragmented temporal states.
* `_exact_tension(...)`: Evaluates exact frame-mass operator tension using chunked matrix multiplication for calibration purposes [selflift_runtime/h3_tst.py:66-96]().

### Attention Override and Modulation
* `_attention_override(state)`: Intercepts attention calls via ComfyUI's optimized attention override hook [selflift_runtime/h3_tst.py:99-140]() [selflift_runtime/h3_tst.py:15-17]().
* Combines layer-wise and step-wise cosine schedules (`layer_weight`, `step_weight`) with spectral tension to compute the homeostatic query temperature scale $\gamma = \exp(\text{tension} \cdot \tau_{\text{eff}})$, which rescales video-row queries in place [selflift_runtime/h3_tst.py:123-136]().

Sources: `selflift_runtime/h3_tst.py:1-140()`

---

## 4. Diagnostics and Timing Instrumentation (`diagnostics.py`)

The `diagnostics.py` utility module provides lightweight memory and timing profiling without disrupting shared PyTorch allocator statistics [selflift_runtime/diagnostics.py:1-32]().

### Memory Profiling
* `log_memory(label, device)`: Checked against the environment variable `SELFLIFT_MEMORY_LOG=1`. When enabled, it captures:
  * Host RAM usage via `psutil.Process().memory_info().rss` and virtual memory stats [selflift_runtime/diagnostics.py:16-17]().
  * CUDA memory allocations, reserved VRAM, peak allocated memory, and free device memory via `torch.cuda.mem_get_info` and `torch.cuda.memory_allocated` [selflift_runtime/diagnostics.py:20-29]().
  * Emits formatted log records prefixed with `[SelfLift memory]` [selflift_runtime/diagnostics.py:32]().

Sources: `selflift_runtime/diagnostics.py:1-33()`

---

## 5. System Architecture Mapping

### Upscaling and Tiling Entity Flow
```mermaid
graph TD
    NaturalInput[""High-Resolution Latent Stream""] --> TilingModule[""h3_tiling.py: _tiled_forward()""]
    TilingModule --> RegionSplit[""h3_tiling.py: _regions()""]
    RegionSplit --> TileBuild[""h3_tiling.py: _tile_payload()""]
    TileBuild --> UpscaleCheck[""h3_upscaler.py: LatentResizer3D""]
    UpscaleCheck --> TemporalConvBlock[""h3_upscaler.py: TemporalConv""]
    UpscaleCheck --> AttnBlock[""h3_upscaler.py: AttnBlock3D""]

    subgraph NaturalLanguageSpace
        NaturalInput
    end

    subgraph CodeEntitySpace
        TilingModule
        RegionSplit
        TileBuild
        UpscaleCheck
        TemporalConvBlock
        AttnBlock
    end
```
Sources: `selflift_runtime/h3_tiling.py:1-114()`, `selflift_runtime/h3_upscaler.py:48-173()`

### TST and Diagnostics Entity Flow
```mermaid
graph TD
    AttentionHook[""h3_tst.py: _attention_override()""] --> TensionCalc[""h3_tst.py: _spectral_tension()""]
    TensionCalc --> ScaleMod[""h3_tst.py: gamma scaling of queries""]
    ScaleMod --> RuntimeExec[""Model Forward Execution""]
    RuntimeExec --> MemLogger[""diagnostics.py: log_memory()""]
    MemLogger --> PsutilMetrics[""psutil & torch.cuda stats""]

    subgraph NaturalLanguageSpace
        RuntimeExec
    end

    subgraph CodeEntitySpace
        AttentionHook
        TensionCalc
        ScaleMod
        MemLogger
        PsutilMetrics
    end
```
Sources: `selflift_runtime/h3_tst.py:45-140()`, `selflift_runtime/diagnostics.py:10-33()`

---

# Page: Testing and Experiments

# Testing and Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/browser_prompt_interaction.py
- tests/smoke_finite_segments.py
- tests/smoke_media_pipeline.py

</details>



The `tests/` directory contains validation scripts, integration smoke tests, browser-based user interface automation, and algorithmic A/B experiment runners for the `ComfyUI-MiniMaxH3-TimelineDirector` codebase. These tools ensure that the media processing pipeline, finite segment expansion, timeline UI behaviors, and progressive sampling runtimes maintain correctness across modifications.

For details on individual test suites, see the child pages:
- [Smoke and Unit Tests](#5.1)
- [Browser and API Experiments](#5.2)

```mermaid
graph TD
    A["Testing Suite Overview"] --> B["Smoke & Unit Tests"]
    A --> C["Browser & API Experiments"]
    B --> D["Media Pipeline Smoke\ntests/smoke_media_pipeline.py"]
    B --> E["Finite Segments Smoke\ntests/smoke_finite_segments.py"]
    C --> F["Prompt Interaction Automation\ntests/browser_prompt_interaction.py"]
    C --> G["A/B Latent Guide Experiments"]
```
Sources: `tests/smoke_media_pipeline.py:1-433`, `tests/smoke_finite_segments.py:1-337`, `tests/browser_prompt_interaction.py:1-102`

---

## 5.1 Smoke and Unit Tests

The smoke test suite verifies backend schema definitions, media pipeline transformations, reference sizing, and finite segment expansions without requiring a full ComfyUI server startup. Scripts like `tests/smoke_media_pipeline.py` and `tests/smoke_finite_segments.py` mock or initialize minimal `PromptServer` instances to exercise route registration and tensor outputs.

```mermaid
graph TD
    sub-title["Natural Language Space to Code Entity Space: Smoke Testing"]
    NS["Media Pipeline Validation"] -->|Invokes| CP["tests/smoke_media_pipeline.py"]
    CP -->|Validates Schema| RS["backend.MiniMaxH3TimelinePlanner.define_schema()\nbackend.MiniMaxH3TimelineEncoder.define_schema()"]
    CP -->|Builds References| BR["backend._build_references()"]
    CP -->|Creates Plan| TP["backend._create_timeline_plan()"]
    
    FS["Finite Segments Validation"] -->|Invokes| FP["tests/smoke_finite_segments.py"]
    FP -->|Expands Plan| FSE["finite.MiniMaxH3FiniteSegmentExpansion.execute()"]
    FP -->|Executes Sampler| FSS["finite.MiniMaxH3FiniteSegmentSampler.execute()"]
```
Sources: `tests/smoke_media_pipeline.py:40-147`, `tests/smoke_finite_segments.py:59-157`

For detailed breakdowns of the standalone smoke scripts and JavaScript segment window test routines, see [Smoke and Unit Tests](#5.1).

---

## 5.2 Browser and API Experiments

UI regression and interaction behaviors are verified through browser automation scripts utilizing Playwright. These tests check node resizing rules, prompt text area behaviors, wheel event isolation, and LiteGraph node compatibility under both standard and Vue-based node rendering modes. Additionally, research experiments investigate A/B comparisons for latent guide strategies.

```mermaid
graph TD
    sub-title["Natural Language Space to Code Entity Space: Browser Automation"]
    UI["UI Regression Testing"] -->|Launches Playwright| PA["tests/browser_prompt_interaction.py"]
    PA -->|Validates Element| GE["page.locator('[data-global-prompt]')"]
    PA -->|Tests Resize| RE["page.mouse.move() & page.mouse.down()"]
    PA -->|Tests Wheel Isolation| WH["page.mouse.wheel()"]
    
    AB["A/B Latent Guide Experiments"] -->|Evaluates| EXP["tests/experiments A/B runner"]
```
Sources: `tests/browser_prompt_interaction.py:1-102`

For details on Playwright automation scripts and A/B API evaluation runners, see [Browser and API Experiments](#5.2).

---

# Page: Smoke and Unit Tests

# Smoke and Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- drift_control_av.py
- tests/browser_prompt_interaction.py
- tests/segment_windows.test.mjs
- tests/smoke_drift_control.py
- tests/smoke_finite_segments.py
- tests/smoke_i18n.py
- tests/smoke_media_pipeline.py
- tests/smoke_presets.py
- tests/smoke_text_to_video.py
- tests/smoke_timeline_segments.py

</details>



The testing suite validates the structural integrity, media asset handling, finite segment expansions, temporal mask math, local preset serialization, and localization consistency across the ComfyUI-MiniMaxH3-TimelineDirector codebase. The suite includes standalone Python smoke scripts executed against ComfyUI's internal runtime mock environment and a standalone Node.js test module for UI segment window geometry.

---

## 1. Media Pipeline and Text-to-Video Smoke Scripts

The media pipeline smoke script [tests/smoke_media_pipeline.py:1-147]() executes without starting a live HTTP server by injecting a lightweight route definition into `PromptServer.instance`. It verifies route bindings (`/minimax_h3_timeline/media_info` and `/preview_proxy`), input path security via `_safe_uploaded_path()`, frame boundary calculations via `_aligned_h3_length()`, and reference sizing via `_reference_size()`.

```mermaid
graph TD
    sub51_nl1["Natural Language Space: Media Pipeline Smoke Test"] --> sub51_code1["Code Entity Space: tests/smoke_media_pipeline.py"]
    sub51_code1 --> sub51_fn1["_build_references()"]
    sub51_code1 --> sub51_fn2["_create_timeline_plan()"]
    sub51_code1 --> sub51_fn3["_plan_prompt_media()"]
    sub51_fn1 --> sub51_out1["Extracts Pictures, Videos, and Audio Assets"]
    sub51_fn2 --> sub51_out2["Produces MINIMAX_H3_TIMELINE_PLAN"]
    sub51_fn3 --> sub51_out3["Generates Trimmed Video Objects"]

    classDef default stroke:#000,fill:none;
```
*Sources: [tests/smoke_media_pipeline.py:1-147]()*

The text-to-video regression smoke test [tests/smoke_text_to_video.py:1-84]() ensures that material-free executions—where no video clips, images, or audio assets are attached to the timeline—bypass reference item creation. It uses a mock `FakeClip` class to verify that `_encode_timeline_plan()` passes text tokens directly without injecting `minimax_refs` into conditioning structures [tests/smoke_text_to_video.py:37-80]().

*Sources: [tests/smoke_media_pipeline.py:1-147](), [tests/smoke_text_to_video.py:1-85]*

---

## 2. Finite Segments and Timeline Geometry Unit Tests

Finite segment expansion and validation are tested via [tests/smoke_finite_segments.py:1-157]() and [tests/smoke_timeline_segments.py:1-125](). These scripts assert correct handling of single-segment vs. multi-segment plans, automatic audio locking modes (such as `timeline_video_audio` vs. silent fallback nodes), prompt inheritance rules, and per-seam overlap calculations.

The JavaScript unit test [tests/segment_windows.test.mjs:1-30]() tests the frontend segment window math engine located in `js/segment_windows.mjs`. It validates frame constraints, alignment rules, and active editing states across random movement sequences.

```mermaid
graph TD
    sub51_nl2["Natural Language Space: Segment Window Geometry Tests"] --> sub51_code2["Code Entity Space: tests/segment_windows.test.mjs"]
    sub51_code2 --> sub51_fn4["createWindows()"]
    sub51_code2 --> sub51_fn5["editWindow()"]
    sub51_code2 --> sub51_fn6["alignedLength()"]
    sub51_fn4 --> sub51_res1["Validates Frame Range and 5+17n Grid"]
    sub51_fn5 --> sub51_res2["Asserts Move/Left/Right Constraints"]
    sub51_fn6 --> sub51_res3["Computes Aligned Target Lengths"]

    classDef default stroke:#000,fill:none;
```
*Sources: [tests/segment_windows.test.mjs:1-30](), [tests/smoke_finite_segments.py:1-157](), [tests/smoke_timeline_segments.py:1-125]*

*Sources: [tests/smoke_finite_segments.py:1-157](), [tests/smoke_timeline_segments.py:1-125](), [tests/segment_windows.test.mjs:1-31]*

---

## 3. Drift-Control and Latent Guide Mask Math

The drift control validation script [tests/smoke_drift_control.py:1-145]() verifies temporal prefix weighting and dynamic mask calculation routines defined in [drift_control_av.py:1-172](). It checks `drift_control_step_count()`, `next_schedule_sigma()`, `matched_noise_ratio()`, and `apply_dynamic_prefix_mask()`.

Key behaviors verified by the smoke test:
* **Audio Tail Preservation**: Asserts that the packed audio tail remains untouched while video prefix weights are dynamically updated [tests/smoke_drift_control.py:67-80]().
* **SelfLift Stage Configuration**: Confirms that `_DriftControlMaskState.configure_selflift_stage()` adapts to spatial grid resolutions without disabling sigma-driven video release [tests/smoke_drift_control.py:123-141]().

*Sources: [drift_control_av.py:1-172](), [tests/smoke_drift_control.py:1-146]*

---

## 4. Presets and Localization Static Validations

Preset serialization and localization integrity are validated by [tests/smoke_presets.py:1-91]() and [tests/smoke_i18n.py:1-56]().

| Test File | Target Subsystem | Key Assertions |
| :--- | :--- | :--- |
| `tests/smoke_presets.py` | Preset Exporter/Loader | Strips machine-specific metadata in configuration-only mode; packs media bundles correctly; triggers `minimax_h3_timeline_preset_applied` sync events [tests/smoke_presets.py:54-86](). |
| `tests/smoke_i18n.py` | Localization & CJK Checks | Asserts key parity between English and Chinese JSON locales; checks frontend JS translation key usage via `tr()`; scans source files for hard-coded CJK characters [tests/smoke_i18n.py:28-52](). |

*Sources: [tests/smoke_presets.py:1-91](), [tests/smoke_i18n.py:1-57]*

---

# Page: Browser and API Experiments

# Browser and API Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/browser_prompt_interaction.py
- tests/browser_timeline_windows.py
- tests/experiments/README_CN.md
- tests/experiments/minimax_h3_latent_guide_ab_api.json
- tests/experiments/run_minimax_h3_finite_segments.py
- tests/smoke_media_pipeline.py

</details>



## Purpose and Scope
This section covers automated browser-based interaction tests and backend API runner experiments designed to validate frontend ergonomics and backend generation mechanics. Specifically, it documents Playwright test suites for prompt sizing, scrolling, node scaling, and timeline window management [tests/browser_prompt_interaction.py:1-101](), [tests/browser_timeline_windows.py:1-72](), alongside API runner setups used for comparative A/B testing of latent guides versus RGB guides [tests/experiments/README_CN.md:1-43](), [tests/experiments/minimax_h3_latent_guide_ab_api.json:1-255]().

---

## 1. Browser Automation and UI Testing

Browser tests use Playwright in headless mode (targeting Chromium/Edge channels) against an isolated test server to verify UI stability under different scaling, viewports, and ComfyUI Vue node states [tests/browser_prompt_interaction.py:1-101](), [tests/browser_timeline_windows.py:1-72]().

### Prompt Sizing, Scrolling, and Node Resizing
The script `tests/browser_prompt_interaction.py` verifies that prompt textareas and global inputs correctly scale and maintain scroll boundaries without bleeding canvas zoom events:
- **Vue Mode Switching**: Iterates through `Comfy.VueNodes.Enabled` states (`false` and `true`) to check node layouts [tests/browser_prompt_interaction.py:12-18]().
- **Corner Resizing**: Interacts with bottom-right handles (`[data-corner="SE"]`) or native LiteGraph resize events to assert that node height adjustments scale internal text containers properly [tests/browser_prompt_interaction.py:31-63]().
- **Scroll Isolation**: Simulates mouse wheel events (`page.mouse.wheel`) over active prompt textareas and ensures `scrollTop` changes while the underlying canvas zoom scale remains completely stable [tests/browser_prompt_interaction.py:82-89]().

```mermaid
title "Browser Prompt Interaction Test Flow"
graph TD
    A[LaunchPlaywrightBrowser] --> B[SetComfyVueNodesState]
    B --> C[CreateTargetNode: MiniMaxH3TimelineDirector]
    C --> D[SimulateResizeEvent: SEHandleOrLiteGraph]
    D --> E[AssertTextareaHeightChanges]
    E --> F[Inject150PromptLines]
    F --> G[DispatchMouseWheelEvent]
    G --> H[AssertScrollTopGreaterThanZero]
    H --> I[AssertCanvasScaleUnchanged]

    subCodeSources["Sources: tests/browser_prompt_interaction.py"]
    style subCodeSources fill:none,stroke:none
```
Sources: [tests/browser_prompt_interaction.py:1-101]()

### Timeline Windows and Segment Dragging
The script `tests/browser_timeline_windows.py` targets `MiniMaxH3TimelinePlanner` instances to test segment window creation, drag-trimming, asset dropping, and workflow serialization round-tripping [tests/browser_timeline_windows.py:1-72]():
- **Segment Count Configuration**: Populates `[data-field="segmentCount"]` and triggers `applySegments` to spawn interactive timeline segment windows (`[data-window]`) [tests/browser_timeline_windows.py:23-26]().
- **Edge Dragging & Snapping**: Locates edge handles (`[data-edge="right"]`, `[data-edge="left"]`) to drag boundaries, asserting adjacent segment frame synchronization [tests/browser_timeline_windows.py:32-44]().
- **Asset Dropping**: Drags synthetic image and audio assets onto segment drop targets (`[data-segment-drop]`) [tests/browser_timeline_windows.py:52-59]().
- **Serialization Round-Trip**: Serializes the graph via `app.graph.serialize()`, reloads it, and verifies that prompts and segment configurations are perfectly preserved [tests/browser_timeline_windows.py:61-64]().

```mermaid
title "Timeline Window Browser Automation Workflow"
graph TD
    A["LoadComfyUIWithTimelinePlanner"] --> B["SetSegmentCount: 4"]
    B --> C["VerifyWindowCount: 4"]
    C --> D["DragRightEdge: Segment1"]
    D --> E["AssertAdjacentSegmentShift"]
    E --> F["DragImageAndAudioAssetsToDropZones"]
    F --> G["SerializeAndConfigureGraph"]
    G --> H["VerifyPromptAndSegmentStatePreserved"]

    subCodeSources["Sources: tests/browser_timeline_windows.py"]
    style subCodeSources fill:none,stroke:none
```
Sources: [tests/browser_timeline_windows.py:1-72]()

---

## 2. API Runner Experiments: Latent Guide A/B Comparison

The `tests/experiments/` directory hosts scripts and raw API JSON payloads used to run quantitative comparisons between different continuation mechanics [tests/experiments/README_CN.md:1-43](), [tests/experiments/minimax_h3_latent_guide_ab_api.json:1-255]().

### A/B Hypothesis: RGB Guide vs. Direct Latent Guide
When generating long videos across multiple segments, maintaining visual consistency across the seam requires passing visual context from the end of segment 1 to the beginning of segment 2 [tests/experiments/README_CN.md:1-13]():
- **Branch A (Native RGB Guide)**: Decodes segment 1 terminal latents to RGB via VAE, extracts the final 22 frames (`ImageFromBatch`), and re-encodes them into segment 2 using `MiniMaxH3AddGuide` [tests/experiments/README_CN.md:5-6](), [tests/experiments/minimax_h3_latent_guide_ab_api.json:144-250]().
- **Branch B (Direct Latent Guide)**: Slices the H3 video latent tokens directly from the tail of segment 1 and feeds them into segment 2 via `MiniMaxH3AddLatentGuide` [tests/experiments/README_CN.md:7-8]().

```mermaid
title "Latent vs RGB Guide A/B Experiment Architecture"
graph TD
    subgraph Segment1 ["First Segment Sampling"]
        S1["SamplerCustomAdvanced"] --> D1["VAEDecode"]
        S1 --> L1["Raw H3 Latent Output"]
    end

    subgraph BranchA ["Branch A: RGB Guide Path"]
        D1 --> ExtA["ImageFromBatch: Final 22 Frames"]
        ExtA --> EncA["MiniMaxH3AddGuide: VAE Encode & Inject"]
        EncA --> SampA["Segment 2 Sampler"]
    end

    subgraph BranchB ["Branch B: Direct Latent Guide Path"]
        L1 --> ExtB["Slice Final 7 H3 Latent Tokens"]
        ExtB --> EncB["MiniMaxH3AddLatentGuide: Direct Inject"]
        EncB --> SampB["Segment 2 Sampler"]
    end

    SampA --> Met["MiniMaxH3VisualDifferenceMetrics"]
    SampB --> Met

    subCodeSources["Sources: tests/experiments/README_CN.md, tests/experiments/minimax_h3_latent_guide_ab_api.json"]
    style subCodeSources fill:none,stroke:none
```
Sources: [tests/experiments/README_CN.md:1-43](), [tests/experiments/minimax_h3_latent_guide_ab_api.json:1-255]()

### Quantitative Metrics
The experiment runner compares both branches using visual difference metrics (`MiniMaxH3VisualDifferenceMetrics`), calculating:
- **MAE & PSNR**: Pixel-level error and peak signal-to-noise ratio against source references [tests/experiments/README_CN.md:30-35]().
- **Saturation & Extreme Pixels**: Tracking color saturation shifts and extreme clipping proportions to measure color drift induced by repeated VAE round-trips [tests/experiments/README_CN.md:32-37]().

---

## Summary of Experiment Suites

| Test Suite / Experiment | Target Entity / File | Primary Assertion / Goal |
| :--- | :--- | :--- |
| **Prompt Interaction** | `tests/browser_prompt_interaction.py` [tests/browser_prompt_interaction.py:1-101]() | Verifies textarea resizing, scroll containment, and canvas scale stability during wheel events. |
| **Timeline Windows** | `tests/browser_timeline_windows.py` [tests/browser_timeline_windows.py:1-72]() | Validates segment window layout, edge dragging, asset drop targets, and graph serialization round-trips. |
| **Finite Segments API** | `tests/experiments/run_minimax_h3_finite_segments.py` [tests/experiments/run_minimax_h3_finite_segments.py:1-99]() | Submits plugin-owned multi-segment expansion workflows to ComfyUI and monitors task success history. |
| **Latent Guide A/B** | `tests/experiments/minimax_h3_latent_guide_ab_api.json` [tests/experiments/minimax_h3_latent_guide_ab_api.json:1-255]() | Compares RGB VAE round-trip guides against direct latent continuation tokens for color and detail preservation. |

Sources: [tests/browser_prompt_interaction.py:1-101](), [tests/browser_timeline_windows.py:1-72](), [tests/experiments/run_minimax_h3_finite_segments.py:1-99](), [tests/experiments/minimax_h3_latent_guide_ab_api.json:1-255](), [tests/experiments/README_CN.md:1-43]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- docs/FINITE_SEGMENT_EXPANSION_CN.md
- experimental_latent_guide.py
- minimax_h3_finite_segments.py
- selflift_runtime/nodes.py
- tests/smoke_latent_guide.py

</details>



## Purpose and Scope

This page provides precise technical definitions for codebase-specific terms, architectural abstractions, data structures, and algorithmic mechanisms implemented across `ComfyUI-MiniMaxH3-TimelineDirector`. Each entry details its conceptual role, underlying data flow, implementation files, and key functions or classes.

---

## Timeline and Data Structure Terms

### EDL (Edit Decision List)
* **Definition**: The underlying JSON serialization format representing user timeline edits, including video clips, audio tracks, static images, clip boundaries, trims, offsets, and generation windows (`GEN` boxes).
* **Implementation & Flow**: Authored in the frontend via `TimelineDirectorUI` (`CHANGELOG.md:75-78`()), parsed and normalized on the backend in `minimax_h3_timeline_director.py` to construct execution payloads.

### Material Plan (`TimelinePlan`)
* **Definition**: A structured intermediate representation containing parsed timeline metadata, active media assets, per-segment prompts, and temporal bounds.
* **Implementation & Flow**: Defined as a custom I/O type in `minimax_h3_timeline_director.py` (`CHANGELOG.md:30-31`()). It serves as the output of the Material Planner node and feeds into the Plan Encoder and finite segment planners.

### Omni Media Bundle
* **Definition**: The consolidated payload containing synchronized references, spatial dimensions, audio tracks, and temporal keyframes passed to MiniMax H3's underlying conditioning pipeline.
* **Implementation & Flow**: Constructed via `_build_references` and associated routing functions in `minimax_h3_timeline_director.py` to unify text, image, audio, and video inputs.

### Finite Plan / Loop State
* **Definition**: Execution state tokens (`FiniteSegmentPlan` and `FiniteLoopState`) representing unrolled segment schedules and iterative loop continuation variables.
* **Implementation & Flow**: Defined in `minimax_h3_finite_segments.py` (`minimax_h3_finite_segments.py:40-43`()) to manage multi-segment expansions and native ComfyUI loop blocks without generic loop node overhead.

Sources:
- `CHANGELOG.md:30-32`()
- `CHANGELOG.md:75-79`()
- `minimax_h3_finite_segments.py:40-43`()

---

## Clip Modes and Guidance Semantics

### Fixed Guide
* **Definition**: A clip mode where reference video frames are explicitly encoded through the VAE and injected as static guidance keyframes into the generation process.
* **Implementation & Flow**: Handled by `_apply_h3_guides` in `minimax_h3_timeline_director.py` (`minimax_h3_finite_segments.py:29-38`()), anchoring the visual trajectory.

### Editable Reference
* **Definition**: The default mode for uploaded reference videos where clips participate in reference orchestration, conditioning, and spatial alignment while remaining open to temporal edits and prompt guidance (`CHANGELOG.md:19-21`()).
* **Implementation & Flow**: Processed during asset normalization and reference sizing in `minimax_h3_timeline_director.py` with 32-pixel grid alignment.

### Boundary Only
* **Definition**: A clip restriction mode where media assets only contribute structural boundary constraints or transition alignment markers rather than continuous internal conditioning.
* **Implementation & Flow**: Evaluated during timeline intersection checks against the active cyan generation range (`README.md:87-90`()).

Sources:
- `README.md:87-91`()
- `CHANGELOG.md:19-22`()
- `minimax_h3_finite_segments.py:29-38`()

---

## Continuation and Audio Policies

### Drift-Control
* **Definition**: An adaptive video continuation mechanism that applies a temporal prefix mask derived from user-selected segment overlaps, preventing drift across long-video segment boundaries.
* **Implementation & Flow**: Installed via `install_drift_control_av_model` and `drift_control_step_count` in `drift_control_av.py`, coordinated with temporal noise masks in `experimental_latent_guide.py` (`experimental_latent_guide.py:98-115`()).

### Soft AV
* **Definition**: An audio continuation policy where the final latent ticks of an overlapping audio segment follow a half-cosine release curve, allowing the incoming segment to assume smooth ownership of the soundtrack transition (`CHANGELOG.md:62-69`()).
* **Implementation & Flow**: Implemented via `_apply_linear_temporal_noise_mask` with `audio_soft_release=True` in `experimental_latent_guide.py` (`experimental_latent_guide.py:98-115`(), `tests/smoke_latent_guide.py:89-105`()).

### Locked Audio
* **Definition**: A feature for long-form digital humans where standalone or reference video audio is sliced per segment, injected via the native AV mask/sigma path for lip-sync guidance, and restored unchanged during final assembly (`CHANGELOG.md:57-61`()).
* **Implementation & Flow**: Decoded and managed via `_locked_audio_pcm` and `_video_soundtrack_lock_for_plan` in `minimax_h3_finite_segments.py` (`minimax_h3_finite_segments.py:96-160`()).

Sources:
- `CHANGELOG.md:57-69`()
- `minimax_h3_finite_segments.py:96-160`()
- `experimental_latent_guide.py:98-115`()
- `tests/smoke_latent_guide.py:89-105`()

---

## Runtime, Memory, and Sampling Terms

### spill-seg-offload
* **Definition**: A memory-management optimization that evicts per-segment decoded frames and superseded accumulated tensors immediately after merge during finite segment finalization (`CHANGELOG.md:30-31`()).
* **Implementation & Flow**: Controlled by environment flag `H3_MERGED_FP16=1` in `CHANGELOG.md` (`CHANGELOG.md:30-31`()) to halve retained bytes and prevent RAM OOM on multi-segment sampler jobs.

### SelfLift
* **Definition**: A bundled progressive-resolution sampling runtime (adapted from `comfyui-SelfLift`) that performs initial steps on a downscaled latent, applies an Artifact-Aware Consistency Lift, re-noises at the transition sigma, and finishes at full resolution (`CHANGELOG.md:36-39`(), `selflift_runtime/nodes.py:1-14`()).
* **Implementation & Flow**: Managed via `_selflift_settings` in `minimax_h3_finite_segments.py` (`minimax_h3_finite_segments.py:45-93`()) and executed across `selflift_runtime/nodes.py`.

### TST (Temporal State Transport)
* **Definition**: A mechanism within the SelfLift runtime managing temporal state and low-resolution carry propagation across segment boundaries (`selflift_runtime/nodes.py:38-40`(), `selflift_runtime/nodes.py:93-119`()).
* **Implementation & Flow**: Implemented in `selflift_runtime/h3_tst.py` and spliced using `_splice_previous_low_tail` (`selflift_runtime/nodes.py:93-119`()).

### 5+17n Grid
* **Definition**: The mathematical frame-count constraint imposed by MiniMax H3 architecture where total segment frames must conform to $5 + 17n$ (e.g., 5, 22, 39, 56 frames) (`docs/FINITE_SEGMENT_EXPANSION_CN.md:14-19`()).
* **Implementation & Flow**: Validated and enforced via `_valid_guide_frames` in `experimental_latent_guide.py` (`experimental_latent_guide.py:35-41`()) and `minimax_h3_finite_segments.py`.

### AV Nested Latent
* **Definition**: ComfyUI `NestedTensor` structures bundling video and audio latent streams into a single composite tensor (`experimental_latent_guide.py:19-28`()).
* **Implementation & Flow**: Unpacked and inspected via `_h3_streams` in `experimental_latent_guide.py` (`experimental_latent_guide.py:19-28`()) to process 5D video streams (24 channels) and 4D audio streams (32 channels).

### Proxy Video
* **Definition**: Low-resolution, silent preview monitoring videos generated up to `480x270 / 12fps` for fast UI verification (`README.md:92-96`()).
* **Implementation & Flow**: Served via `/preview_proxy` HTTP endpoints and media inspection routes defined in `minimax_h3_timeline_director.py`.

Sources:
- `CHANGELOG.md:30-39`()
- `README.md:92-96`()
- `minimax_h3_finite_segments.py:45-93`()
- `experimental_latent_guide.py:19-28`()
- `experimental_latent_guide.py:35-41`()
- `selflift_runtime/nodes.py:38-40`()
- `selflift_runtime/nodes.py:93-119`()

---

## Architecture Mappings (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_EDL["EDL State"]
        NL_PLAN["Material Plan"]
        NL_BUNDLE["Omni Media Bundle"]
    end

    subgraph "CodeEntitySpace"
        CE_UI["TimelineDirectorUI"]
        CE_PLANNER["TimelinePlan / minimax_h3_timeline_director.py"]
        CE_ENCODER["_build_references()"]
    end

    NL_EDL --> CE_UI
    NL_PLAN --> CE_PLANNER
    NL_BUNDLE --> CE_ENCODER
```
Sources:
- `CHANGELOG.md:75-79`()
- `minimax_h3_timeline_director.py`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace2"
        NL_DRIFT["Drift-Control"]
        NL_SOFT["Soft AV Release"]
        NL_OFFLOAD["spill-seg-offload"]
        NL_LIFT["SelfLift Runtime"]
    end

    subgraph "CodeEntitySpace2"
        CE_DRIFT["install_drift_control_av_model()"]
        CE_MASK["_apply_linear_temporal_noise_mask()"]
        CE_FINALIZE["FiniteSegmentFinalize / H3_MERGED_FP16"]
        CE_SELFLIFT["selflift_runtime/nodes.py"]
    end

    NL_DRIFT --> CE_DRIFT
    NL_SOFT --> CE_MASK
    NL_OFFLOAD --> CE_FINALIZE
    NL_LIFT --> CE_SELFLIFT
```
Sources:
- `CHANGELOG.md:30-31`()
- `minimax_h3_finite_segments.py:24-27`()
- `experimental_latent_guide.py:98-115`()
- `selflift_runtime/nodes.py:1-14`()