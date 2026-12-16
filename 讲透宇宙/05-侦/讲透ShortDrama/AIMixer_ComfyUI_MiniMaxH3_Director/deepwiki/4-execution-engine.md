<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 4 Execution Engine · fetched 2026-11-12 -->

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

