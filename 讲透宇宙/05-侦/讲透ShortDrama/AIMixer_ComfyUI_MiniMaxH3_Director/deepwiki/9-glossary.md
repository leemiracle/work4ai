<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 9 Glossary · fetched 2026-11-12 -->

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