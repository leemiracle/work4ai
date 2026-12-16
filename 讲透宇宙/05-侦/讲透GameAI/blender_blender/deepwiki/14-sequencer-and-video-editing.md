<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 14 Sequencer and Video Editing · fetched 2026-11-12 -->

# Sequencer and Video Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_ui/properties_strip.py
- scripts/startup/bl_ui/space_sequencer.py
- source/blender/editors/animation/keyframes_keylist.cc
- source/blender/editors/space_sequencer/sequencer_add.cc
- source/blender/editors/space_sequencer/sequencer_clipboard.cc
- source/blender/editors/space_sequencer/sequencer_drag_drop.cc
- source/blender/editors/space_sequencer/sequencer_edit.cc
- source/blender/editors/space_sequencer/sequencer_intern.hh
- source/blender/editors/space_sequencer/sequencer_retiming.cc
- source/blender/editors/space_sequencer/sequencer_retiming_draw.cc
- source/blender/editors/space_sequencer/sequencer_select.cc
- source/blender/editors/space_sequencer/sequencer_thumbnails.cc
- source/blender/editors/space_sequencer/sequencer_timeline_draw.cc
- source/blender/editors/space_sequencer/space_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer_image.cc
- source/blender/editors/transform/transform_convert_sequencer_retiming.cc
- source/blender/editors/transform/transform_gizmo_2d.cc
- source/blender/editors/transform/transform_snap_sequencer.cc
- source/blender/makesdna/DNA_sequence_types.h
- source/blender/makesrna/intern/rna_sequencer.cc
- source/blender/makesrna/intern/rna_sequencer_api.cc
- source/blender/sequencer/SEQ_add.hh
- source/blender/sequencer/SEQ_edit.hh
- source/blender/sequencer/SEQ_iterator.hh
- source/blender/sequencer/SEQ_retiming.hh
- source/blender/sequencer/SEQ_sequencer.hh
- source/blender/sequencer/SEQ_time.hh
- source/blender/sequencer/SEQ_transform.hh
- source/blender/sequencer/SEQ_utils.hh
- source/blender/sequencer/intern/iterator.cc
- source/blender/sequencer/intern/sequencer.cc
- source/blender/sequencer/intern/strip_add.cc
- source/blender/sequencer/intern/strip_edit.cc
- source/blender/sequencer/intern/strip_retiming.cc
- source/blender/sequencer/intern/strip_time.cc
- source/blender/sequencer/intern/strip_time.hh
- source/blender/sequencer/intern/strip_transform.cc

</details>



The Video Sequence Editor (VSE) is Blender's multi-track video editing system. It allows users to assemble various media types—videos, images, audio, and Blender scenes—into a timeline, apply effects, and render the final result. The system is split between the `blender::seq` namespace (core logic, rendering, and data management) and the `blender::ed::vse` namespace (UI, operators, and timeline drawing).

### Core Architecture and Data Model

The sequencer's data model is centered around the `Editing` struct, which is stored within a `Scene` [source/blender/sequencer/intern/sequencer.cc:205-207](). The primary unit of data is the `Strip` (represented by the `Strip` struct), which can contain various types of media or effects [source/blender/makesdna/DNA_sequence_types.h:13-14]().

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Sequencer Data** | `Editing` | Root container for strips, channels, and VSE-specific scene settings [source/blender/makesdna/DNA_sequence_types.h:34-35](). |
| **Sequence Strip** | `Strip` | Individual timeline element (Movie, Image, Sound, Effect, etc.) [source/blender/makesdna/DNA_sequence_types.h:10-11](). |
| **Strip Element** | `StripElem` | Represents individual frames/files within a strip (e.g., image sequences) [source/blender/makesrna/intern/rna_sequencer.cc:209-213](). |
| **Timeline Channel** | `SeqTimelineChannel` | Horizontal track for organizing strips; supports locking and muting [source/blender/makesdna/DNA_sequence_types.h:222-227](). |

The following diagram illustrates the relationship between the Scene, the Editing state, and the underlying Strip data structures:

**Sequencer Data Entity Relationship**
```mermaid
graph TD
    subgraph "DNA_scene_types.h"
        Scene["struct Scene"]
    end

    subgraph "DNA_sequence_types.h"
        Scene -- "ed" --> Editing["struct Editing"]
        Editing -- "seqbase (ListBase)" --> Strip["struct Strip"]
        Editing -- "channels (ListBase)" --> SeqTimelineChannel["struct SeqTimelineChannel"]
        
        Strip -- "data" --> StripData["struct StripData"]
        StripData -- "stripdata (void*)" --> StripElem["struct StripElem"]
        Strip -- "proxy" --> StripProxy["struct StripProxy"]
    end

    subgraph "BKE / SEQ Namespaces"
        Strip -- "calls" --> BKE_sound["BKE_sound_..."]
        Strip -- "processed by" --> SEQ_render["SEQ_render_..."]
    end
```
Sources: [source/blender/makesdna/DNA_sequence_types.h:40-270](), [source/blender/sequencer/intern/sequencer.cc:127-164]()

### Strip Types and Effects

Strips are categorized by their source or function. Core types include:
*   **Media Strips**: `STRIP_TYPE_MOVIE`, `STRIP_TYPE_IMAGE`, `STRIP_TYPE_SOUND` [source/blender/makesdna/DNA_sequence_types.h:122-126]().
*   **Blender Integration**: `STRIP_TYPE_SCENE` (renders a 3D scene directly into the timeline) and `STRIP_TYPE_MASK` [source/blender/makesdna/DNA_sequence_types.h:124-129]().
*   **Effect Strips**: `STRIP_TYPE_CROSS`, `STRIP_TYPE_COLOR`, `STRIP_TYPE_GAUSSIAN_BLUR`, etc. [source/blender/makesdna/DNA_sequence_types.h:131-153]().

Effects are managed via the `SEQ_effects.hh` interface. Some effects are "internal" (built into the core), while others are handled as modifiers via `StripModifierData` [source/blender/makesrna/intern/rna_sequencer.cc:50-64](). The `rna_enum_strip_modifier_type_items` array defines the available video and audio modifiers [source/blender/makesrna/intern/rna_sequencer.cc:66-80]().

For details on the rendering pipeline and effect processing, see [Sequencer Core and Rendering](#14.1).

### Timeline and Rendering Pipeline

The rendering pipeline in the VSE is a stack-based evaluator. It iterates through channels from bottom to top, blending strips based on their `blend_mode` (e.g., `STRIP_BLEND_ALPHAOVER`, `STRIP_BLEND_ADD`) [source/blender/makesdna/DNA_sequence_types.h:162-193]().

**Key Rendering Components:**
*   **Prefetch System**: A background job (`PrefetchJob`) that pre-renders frames around the playhead into a cache to ensure smooth playback [source/blender/sequencer/intern/prefetch.cc:63-104]().
*   **Cache Management**: Multiple cache levels exist, including `source_image_cache`, `intra_frame_cache`, and `final_image_cache` (composited frames) [source/blender/sequencer/intern/render.cc:73-75]().
*   **Retiming**: A system for non-linear time warping of strips using `retiming_keys` [source/blender/makesdna/DNA_sequence_types.h:61]().

**Rendering Pipeline Overview**
```mermaid
graph LR
    InputMedia[("Input Media (Movie, Image, Sound)")] --> Read[("MOV_read / IMB_imbuf")]
    Read --> Transform["SEQ_transform_..."]
    Transform --> Effects["SEQ_effects_..."]
    Effects --> Blending["seq_render_strip_stack"]
    Blending --> Cache["Final Image Cache"]
    Cache --> Display["SpaceSeq Preview"]

    subgraph "Code Entities"
        SEQ_render["source/blender/sequencer/intern/render.cc"]
        SEQ_prefetch["source/blender/sequencer/intern/prefetch.cc"]
        SEQ_transform["source/blender/sequencer/intern/render.cc:68"]
        SEQ_effects["source/blender/sequencer/intern/render.cc:60"]
    end
```
Sources: [source/blender/sequencer/intern/render.cc:89-94](), [source/blender/sequencer/intern/prefetch.cc:209-216](), [source/blender/sequencer/intern/render.cc:73-75]()

### User Interface and Interaction

The VSE UI is defined in `space_sequencer.cc`. It consists of several regions:
*   **Timeline (RGN_TYPE_WINDOW)**: The main area for manipulating strips [source/blender/editors/space_sequencer/space_sequencer.cc:165-168]().
*   **Preview (RGN_TYPE_PREVIEW)**: Visual output of the current frame [source/blender/editors/space_sequencer/space_sequencer.cc:144-147]().
*   **Channels (RGN_TYPE_CHANNELS)**: UI for track headers and management [source/blender/editors/space_sequencer/space_sequencer.cc:135-138]().

The interface utilizes the `View2D` system for zooming and panning the timeline and preview [source/blender/editors/space_sequencer/space_sequencer.cc:149-162](). Selection logic is handled in `sequencer_select.cc`, supporting box selection, handle selection, and linked time selection [source/blender/editors/space_sequencer/sequencer_select.cc:77-114]().

The `SpaceSeq` struct holds the editor's runtime data, including `view_type` (e.g., `SEQUENCER`, `PREVIEW`, `SEQUENCER_PREVIEW`) and display options [source/blender/editors/space_sequencer/sequencer_intern.hh:45](). UI elements like headers and panels are defined in `scripts/startup/bl_ui/space_sequencer.py`, using `bpy.types.Header` and `bpy.types.Panel` [scripts/startup/bl_ui/space_sequencer.py:7-9]().

For details on the UI framework and editor regions, see [Sequencer UI and Timeline](#14.2).

### Audio Integration

Audio strips (`STRIP_TYPE_SOUND`) interface with Blender's sound system via `BKE_sound`. The sequencer manages volume, pitch, and panning animation through F-Curves [source/blender/makesdna/DNA_sequence_types.h:69-73](). It also supports pitch correction and waveform drawing, controlled by flags like `SEQ_AUDIO_DRAW_WAVEFORM` and `SEQ_AUDIO_PITCH_CORRECTION` [source/blender/makesdna/DNA_sequence_types.h:72-81](). Audio modifiers like `SOUND_EQUALIZER` and `PITCH` are defined in `rna_sequencer.cc` [source/blender/makesrna/intern/rna_sequencer.cc:60-63]().

Sources: [source/blender/makesdna/DNA_sequence_types.h:69-81](), [source/blender/makesrna/intern/rna_sequencer.cc:60-63](), [source/blender/editors/space_sequencer/sequencer_edit.cc:37-40]()

---
**Child Pages:**
- [Sequencer Core and Rendering](#14.1) — Detailed documentation of the data model, prefetch/cache systems, and rendering stack.
- [Sequencer UI and Timeline](#14.2) — Deep dive into the VSE editor UI, View2D synchronization, and timeline interaction operators.

---

