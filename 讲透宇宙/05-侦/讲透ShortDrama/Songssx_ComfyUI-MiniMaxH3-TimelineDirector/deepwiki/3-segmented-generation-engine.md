<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 3 Segmented Generation Engine · fetched 2026-11-12 -->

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

