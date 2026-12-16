<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMontageInc/OpenMontage · extra page Documentary Montage & Cinematic Pipelines · fetched 2026-11-19 -->

# Documentary Montage & Cinematic Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/clip_embedder.py](lib/clip_embedder.py)
- [lib/corpus.py](lib/corpus.py)
- [pipeline_defs/cinematic.yaml](pipeline_defs/cinematic.yaml)
- [pipeline_defs/documentary-montage.yaml](pipeline_defs/documentary-montage.yaml)
- [remotion-composer/src/components/EndTag.tsx](remotion-composer/src/components/EndTag.tsx)
- [skills/pipelines/cinematic/asset-director.md](skills/pipelines/cinematic/asset-director.md)
- [skills/pipelines/cinematic/compose-director.md](skills/pipelines/cinematic/compose-director.md)
- [skills/pipelines/documentary-montage/asset-director.md](skills/pipelines/documentary-montage/asset-director.md)
- [skills/pipelines/documentary-montage/compose-director.md](skills/pipelines/documentary-montage/compose-director.md)
- [skills/pipelines/documentary-montage/edit-director.md](skills/pipelines/documentary-montage/edit-director.md)
- [skills/pipelines/documentary-montage/executive-producer.md](skills/pipelines/documentary-montage/executive-producer.md)
- [skills/pipelines/documentary-montage/idea-director.md](skills/pipelines/documentary-montage/idea-director.md)
- [skills/pipelines/documentary-montage/scene-director.md](skills/pipelines/documentary-montage/scene-director.md)
- [tests/lib/test_corpus_diversify_scale.py](tests/lib/test_corpus_diversify_scale.py)
- [tests/tools/test_cinematic_remotion_adapter.py](tests/tools/test_cinematic_remotion_adapter.py)
- [tests/tools/test_corpus_builder_path_traversal.py](tests/tools/test_corpus_builder_path_traversal.py)
- [tests/tools/test_corpus_builder_total_failure.py](tests/tools/test_corpus_builder_total_failure.py)
- [tools/video/corpus_builder.py](tools/video/corpus_builder.py)
- [tools/video/direct_clip_search.py](tools/video/direct_clip_search.py)
- [tools/video/stock_sources/__init__.py](tools/video/stock_sources/__init__.py)
- [tools/video/stock_sources/pond5_pd.py](tools/video/stock_sources/pond5_pd.py)

</details>



This page details the technical implementation, architectural design, state machines, and operational guidelines for stock-footage-driven documentary montage directors (`pipeline_defs/documentary-montage.yaml`) and mood-led cinematic pipelines (`pipeline_defs/cinematic.yaml`). It covers local corpus building, CLIP vector retrieval, multi-source fanouts, prompt self-reviews, and runtime rendering governance across Remotion and FFmpeg.

---

## 1. Documentary Montage Pipeline Architecture

The documentary-montage pipeline is a retrieval-first thematic montage generator inspired by cinematic essayists (such as Adam Curtis, Chris Marker, and Errol Morris). Instead of hitting external stock APIs during final composition, it builds a project-scoped, offline vector search index (`lib/corpus.py`) and resolves slot descriptions into concrete video/image artifacts `[pipeline_defs/documentary-montage.yaml:1-9]()`.

### Stage State Machine & Data Flow

```mermaid
graph TD
    A["Idea Stage\n(idea-director.md)"] -->|"brief.schema.json"| B["Scene Plan Stage\n(scene-director.md)"]
    B -->|"scene_plan.schema.json"| C["Asset Stage\n(asset-director.md)"]
    C -->|"asset_manifest.schema.json"| D["Edit Stage\n(edit-director.md)"]
    D -->|"edit_decisions.schema.json"| E["Compose Stage\n(compose-director.md)"]
    E -->|"render_report.schema.json"| F(["Final Render mp4"])

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `pipeline_defs/documentary-montage.yaml:45-169`*

---

## 2. Corpus Building & CLIP Retrieval Engine

The core infrastructure for documentary montage is defined in `tools/video/corpus_builder.py` and `lib/corpus.py`. The corpus isolates raw stock source adapters from agent reasoning and selection layers.

### Corpus Storage Structure on Disk

```
<corpus_dir>/
  clips/                # Downloaded assets, named <clip_id>.<ext>
  thumbnails/
    <clip_id>/
      frame_00.jpg      # 5 evenly-spaced frames per video (or image as frame_00)
      ...
  embeddings.npy        # (N, 512) float32, L2-normalised visual vectors
  tag_embeddings.npy    # (N, 512) float32, L2-normalised text vectors
  index.jsonl           # One row per clip, metadata + provenance
```
*Sources: `lib/corpus.py:7-19`*

### Corpus Retrieval & Indexing Mechanics

| Class / File | Role / Responsibility |
| :--- | :--- |
| `tools/video/corpus_builder.py` | Fans queries out across stock source adapters, downloads candidates, extracts OpenCV thumbnails, computes motion scores, and embeds via CLIP `[tools/video/corpus_builder.py:1-53]()`. |
| `lib/corpus.py` | Owns `ClipRecord` schema, append-only JSONL indices, memory-mapped NumPy embedding stacks (`embeddings.npy`, `tag_embeddings.npy`), and k-NN or text-ranking query logic `[lib/corpus.py:44-88]()`. |
| `tools/video/stock_sources/pond5_pd.py` | Wraps Pond5's public domain historical/archival API (WWI/WWII, early cinema, space launches) behind the unified `StockSource` protocol `[tools/video/stock_sources/pond5_pd.py:1-19]()`. |

### Dual Acquisition Paths for Assets

1. **Standard Path (Corpus + CLIP Retrieval):**
   - Builds a dense project corpus (`corpus_builder`) fanning out across Pexels, Pixabay Video, Coverr, Mixkit, Archive.org, NARA, Library of Congress, Pond5 PD, Videvo, NASA, ESA, JAXA, NOAA, Wikimedia, and Unsplash `[skills/pipelines/documentary-montage/asset-director.md:8-14]`.
   - Runs CLIP semantic retrieval against the corpus index using slot descriptions (`clip_search`) to rank and assign winning clips per slot `[skills/pipelines/documentary-montage/asset-director.md:15-19]`.

2. **Fast Path (Direct Search):**
   - Bypasses embedding arrays and `.npy` generation via `direct_clip_search` to download 2–3 candidate clips per query directly into project subfolders `[skills/pipelines/documentary-montage/asset-director.md:21-25]`.
   - Used for act-by-act production under 30 slots per act where manual or sub-agent thumbnail inspection speeds up iteration `[skills/pipelines/documentary-montage/asset-director.md:31-37]`.

---

## 3. Cinematic Pipeline & Executive Producer Orchestration

The cinematic pipeline (`pipeline_defs/cinematic.yaml`) handles mood-led trailers, brand films, montages, and explicit 3D-world fly-throughs. It enforces rigorous emotional pacing, color consistency, and audio dynamics governed by an Executive Producer model `[pipeline_defs/cinematic.yaml:1-10]()`.

### Code Entity to System Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Executive Producer Orchestration"]
        B["Asset Director Generation Review"]
        C["Compose Director Runtime Selection"]
    end

    subgraph "Code Entity Space"
        D["pipeline_defs/cinematic.yaml\n(orchestration mode: executive-producer)"]
        E["skills/pipelines/cinematic/asset-director.md\n(3-step self-review, 5-aspect breakdown)"]
        F["skills/pipelines/cinematic/compose-director.md\n(Remotion vs HyperFrames vs FFmpeg routing)"]
        G["tools/tool_registry.py\n(registry.get('video_compose'))"]
    end

    A --> D
    B --> E
    C --> F
    F --> G

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
```
*Sources: `pipeline_defs/cinematic.yaml:24-31`, `skills/pipelines/cinematic/asset-director.md:120-130`, `skills/pipelines/cinematic/compose-director.md:7-18`*

### Stage Breakdown in `cinematic.yaml`

| Stage Name | Responsible Skill | Required Artifacts In | Produces | Key Review Focus |
| :--- | :--- | :--- | :--- | :--- |
| **`research`** | `pipelines/cinematic/research-director` | none (Web search) | `research_brief` | At least 3 distinct cinematic directions; substantive sound/music direction `[pipeline_defs/cinematic.yaml:61-78]` |
| **`proposal`** | `pipelines/cinematic/proposal-director` | `research_brief` | `proposal_packet`, `decision_log` | Explicit delivery promise, motion-required flag, selected renderer family `[pipeline_defs/cinematic.yaml:79-103]` |
| **`script`** | `pipelines/cinematic/script-director` | `proposal_packet` | `script` | Beat map escalation; sparse and purposeful dialogue/title-card usage `[pipeline_defs/cinematic.yaml:115-136]` |
| **`scene_plan`** | `pipelines/cinematic/scene-director` | `script` | `scene_plan` | Hero frames and reveal moments defined; source-led scenes prioritized `[pipeline_defs/cinematic.yaml:137-160]` |
| **`assets`** | `pipelines/cinematic/asset-director` | `scene_plan` | `asset_manifest` | Motion-required beats use real video clips; music plan matches beat map `[pipeline_defs/cinematic.yaml:161-205]` |

---

## 4. Composition Runtimes & Governance Rules

Both documentary montage and cinematic pipelines rely on strict runtime routing and enforcement to prevent silent degradation of rendering quality.

### Runtime Routing & Governance Contracts

| Pipeline | Permitted Runtimes | Enforcement & Restrictions |
| :--- | :--- | :--- |
| **Documentary Montage** | `remotion` (Mandatory) | HyperFrames is deferred for this pipeline in Phase 1 because the ProRes 4444 alpha end-tag overlay stack depends directly on Remotion's `CinematicRenderer` components `[skills/pipelines/documentary-montage/compose-director.md:12-18]`. |
| **Cinematic** | `remotion`, `hyperframes`, `ffmpeg` | Routed via `edit_decisions.render_runtime`. `delivery_promise.motion_required=true` makes the locked runtime a binding commitment; silent fallback to FFmpeg still-image Ken Burns is a critical governance violation `[skills/pipelines/cinematic/compose-director.md:7-37]`. |

### Preflight Diagnostics and Remotion Validation

Before executing renders in compose stages, agents execute runtime verification to ensure composition engines are registered and active:

```python
from tools.tool_registry import registry
registry.discover()
info = registry.get('video_compose').get_info()
print('Render engines:', info.get('render_engines'))
print('Remotion note:', info.get('remotion_note'))
```
*Sources: `skills/pipelines/cinematic/compose-director.md:64-70`*

---

## 5. Asset Generation & Pre-Prompt Quality Control

When generating support clips, title assets, or hero frames, asset directors apply a strict pre/post self-review protocol modeled on the CHAI oversight framework (`skills/pipelines/cinematic/asset-director.md`).

### The 5-Aspect Breakdown Checklist

Before sending any prompt to image or video generation tools, agents evaluate prompts across five dimensions:
1. **Subject** — Core entities present in the frame.
2. **Subject Motion** — Dynamic movement or kinetic behavior of the subject.
3. **Scene** — Environmental context, background setting, and architecture.
4. **Spatial Framing** — Composition, lens perspective, angle, and depth of field.
5. **Camera** — Motion dynamics of the recording device (pan, tilt, track, static).

---

## 6. End-Tag Architecture & Overlay Compositing

Documentary montage films conclude with a philosophical end-tag rendered through Remotion components (`remotion-composer/src/components/EndTag.tsx`) `[skills/pipelines/documentary-montage/idea-director.md:104-108]`.

### End-Tag Modes

| Mode | Implementation Mechanism | Visual Behavior |
| :--- | :--- | :--- |
| **`overlay` (Default)** | ProRes 4444 with alpha channel rendered via Remotion, then composited onto final body footage using the FFmpeg overlay filter `[skills/pipelines/documentary-montage/idea-director.md:110-146]`. | Text fades in over the last several seconds of live body footage, aligning the video's exit fade with the typography fade. |
| **`concat`** | Opaque MP4 rendered independently and appended directly after the body timeline via FFmpeg concatenation `[skills/pipelines/documentary-montage/idea-director.md:147-148]`. | Standalone black card displayed after body video completes. Total output duration equals body plus tag duration. |

---

## Sources
- `skills/pipelines/documentary-montage/asset-director.md`
- `tools/video/corpus_builder.py`
- `skills/pipelines/documentary-montage/scene-director.md`
- `pipeline_defs/cinematic.yaml`
- `skills/pipelines/cinematic/compose-director.md`
- `pipeline_defs/documentary-montage.yaml`
- `skills/pipelines/cinematic/asset-director.md`
- `skills/pipelines/documentary-montage/idea-director.md`
- `tools/video/stock_sources/pond5_pd.py`
- `skills/pipelines/documentary-montage/edit-director.md`
- `skills/pipelines/documentary-montage/compose-director.md`
- `lib/corpus.py`

---

