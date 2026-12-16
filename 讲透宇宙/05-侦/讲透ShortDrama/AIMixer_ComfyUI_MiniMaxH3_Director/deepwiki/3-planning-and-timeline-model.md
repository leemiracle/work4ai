<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 3 Planning and Timeline Model · fetched 2026-11-12 -->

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

