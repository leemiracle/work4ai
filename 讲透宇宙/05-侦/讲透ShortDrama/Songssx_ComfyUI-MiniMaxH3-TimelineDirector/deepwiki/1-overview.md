<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 1 Overview · fetched 2026-11-12 -->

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

