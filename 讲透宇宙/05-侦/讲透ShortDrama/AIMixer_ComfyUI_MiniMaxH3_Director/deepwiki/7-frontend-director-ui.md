<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 7 Frontend Director UI · fetched 2026-11-12 -->

# Frontend Director UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/js/minimax_i18n.js
- web/js/minimax_timeline.js

</details>



The Frontend Director UI subsystem comprises a suite of modular web extension components written in vanilla JavaScript that render an interactive, CapCut-style multi-segment timeline editor directly inside ComfyUI nodes [web/js/minimax_timeline.js:1-160]. It acts as the primary authoring layer for managing prompts, reference assets, shots, batch groups, and timeline configurations, serializing the final editing state into a JSON widget consumed by the backend execution plan [web/js/minimax_timeline.js:1-48].

For detailed information on specific modules, refer to the following child pages:
- [Timeline Editor Core](#7.1) — Canvas rendering, segment cards, toolbar, and state synchronization.
- [Batch / Multi-Prompt Group Panel](#7.2) — Prompt groups, run-select modes, common references, and chunked uploads.
- [FL2V Shot Workbench](#7.3) — Shot manipulation, start/end slots, drag-and-drop, and thumbnail rendering.
- [Prompt Token Mentions and Frame Math](#7.4) — Token chips, @-mention menus, and resolution/frame-alignment helpers.
- [Auxiliary UI Modules](#7.5) — Refine cache status UI, external witness, segment LoRAs, and reference audio pickers.
- [Internationalization](#7.6) — Localization dictionaries, locale persistence, and translation helpers.

---

## UI Component Architecture to Code Entities

The following diagram maps the conceptual UI layout of the Director interface to its implementing JavaScript modules in the codebase.

```mermaid
graph TD
    UI["Frontend Director UI"] --> TimelineCore["Timeline Editor Core<br/>minimax_timeline.js"]
    UI --> BatchPanel["Batch & Prompt Groups<br/>minimax_image_batch.js"]
    UI --> FL2VWorkbench["FL2V Shot Workbench<br/>minimax_fl2v.js"]
    UI --> MentionMath["Mentions & Frame Math<br/>minimax_prompt_mentions.js<br/>minimax_gen_timeline.js"]
    UI --> AuxModules["Auxiliary UI Modules<br/>minimax_segment_loras.js<br/>minimax_pack.js<br/>minimax_external_witness.js"]
    UI --> I18n["Internationalization<br/>minimax_i18n.js"]

    TimelineCore -->|Syncs state| GenTimeline["minimax_gen_timeline.js"]
    BatchPanel -->|Handles uploads| API["ComfyUI API /minimax/director/*"]
    I18n -->|Applies locale| DOM["DOM Elements"]
```
Sources: [web/js/minimax_timeline.js:1-130](), [web/js/minimax_i18n.js:1-10]()

---

## Timeline Editor Core and State Synchronization

The central canvas rendering engine is initialized in `web/js/minimax_timeline.js`, which defines track heights, rulers, stage preview heights, and segment management properties [web/js/minimax_timeline.js:131-160]. It handles user interactions such as zooming, dragging segment handles, toggling run-select checkboxes, and managing segment continuity markers (`isContinuityEnabled`, `isContinuityKeepTail`, `isContinuityEligible`) [web/js/minimax_timeline.js:161-208].

For complete details on canvas drawing loops, mouse hit-testing, and timeline state syncing, see [Timeline Editor Core](#7.1).

```mermaid
sequenceDiagram
    participant User as "User"
    participant Timeline as "minimax_timeline.js"
    participant GenTime as "minimax_gen_timeline.js"
    participant Widget as "timeline_data Widget"

    User->>Timeline: "Interact (Zoom/Split/Drag)"
    Timeline->>GenTime: "Resolve Task & Frame Math"
    GenTime-->>Timeline: "Updated Segment JSON"
    Timeline->>Widget: "Sync State (DEBOUNCE_MS)"
    Widget-->>ComfyUI: "Graph Execution Payload Updated"
```
Sources: [web/js/minimax_timeline.js:1-208]()

---

## Batch Panels, Shot Workbenches, and Specialized Editors

The frontend delegates specialized editing modes to dedicated sub-modules:
- **Batch / Multi-Prompt Group Panel:** Managed via `minimax_image_batch.js`, providing multi-prompt grouping, run-select controls, and chunked uploads for media assets [web/js/minimax_timeline.js:49-76]. For details, see [Batch / Multi-Prompt Group Panel](#7.2).
- **FL2V Shot Workbench:** Managed via `minimax_fl2v.js`, supplying dual-frame (start/end) slot allocation, shot reordering, and preview thumbnail generation [web/js/minimax_timeline.js:77-106]. For details, see [FL2V Shot Workbench](#7.3).
- **Prompt Token Mentions and Frame Math:** Managed via `minimax_prompt_mentions.js` and `minimax_gen_timeline.js`, handling @-mention chips, token editors, and canvas multiple alignment [web/js/minimax_timeline.js:1-48, 107-107]. For details, see [Prompt Token Mentions and Frame Math](#7.4).
- **Auxiliary UI Modules:** Encompassing segment LoRAs (`minimax_segment_loras.js`), director pack import/export (`minimax_pack.js`), external witnesses (`minimax_external_witness.js`), and audio pickers (`minimax_ref_audio.js`) [web/js/minimax_timeline.js:77-130]. For details, see [Auxiliary UI Modules](#7.5).

Sources: [web/js/minimax_timeline.js:49-130]()

---

## Internationalization and Localization Support

Localization is handled by `web/js/minimax_i18n.js`, which stores dictionaries for supported languages (such as Chinese and English) and manages locale persistence in browser `localStorage` under `LOCALE_STORAGE_KEY` [web/js/minimax_i18n.js:1-4]. The module exports helper functions such as `t()` for string translation and `applyI18nDom()` for updating UI component labels dynamically [web/js/minimax_timeline.js:115-123].

For details on translation dictionaries and locale switching bindings, see [Internationalization](#7.6).

Sources: [web/js/minimax_i18n.js:1-10]()

---

