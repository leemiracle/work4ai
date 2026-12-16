<!-- source: DeepWiki mcp.deepwiki.com · repo Songssx/ComfyUI-MiniMaxH3-TimelineDirector · page 2 Timeline Planning Layer · fetched 2026-11-12 -->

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

