<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 6 Glossary · fetched 2026-11-12 -->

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