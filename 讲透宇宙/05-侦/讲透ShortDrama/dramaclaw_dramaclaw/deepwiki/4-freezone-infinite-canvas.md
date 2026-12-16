<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 4 Freezone (Infinite Canvas) · fetched 2026-11-12 -->

# Freezone (Infinite Canvas)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/api/ops.ts
- frontend/src/features/canvas/Canvas.tsx
- frontend/src/features/canvas/domain/assetDrag.ts
- frontend/src/features/canvas/ui/CanvasHistoryAssetsModal.tsx
- license-inventory.csv
- src/novelvideo/api/routes/freezone.py

</details>



Freezone is a non-linear, node-based creative workbench designed as a complement to the structured mainline production pipeline. While the [Production Pipeline](#3) follows a strict novel-to-video flow, Freezone provides an infinite spatial canvas for experimental generation, asset editing, and multi-modal orchestration. It allows creators to bridge "Natural Language Space" (prompts) and "Code Entity Space" (node data, backend jobs, and persistent assets).

### System Purpose and Integration
Freezone acts as a "scratchpad" where users can ingest assets from the mainline pipeline (e.g., Beat Contexts), perform specialized AI tasks (e.g., Image-to-Video, Outpainting), and then "Commit" results back into the project's canonical slots.

```mermaid
graph LR
    subgraph "Mainline Pipeline"
        [BeatContext]
        [AssetLibrary]
    end

    subgraph "Freezone Canvas (ReactFlow)"
        direction TB
        Node1["ImageGenNode"]
        Node2["VideoNode"]
        Node3["ThreeDWorldNode"]
        Node1 --> Node2
    end

    subgraph "Backend (FastAPI)"
        [SkillRegistry]
        [TaskRunner]
        [CanvasStore]
    end

    [BeatContext] -- "Drag & Drop" --> Node1
    Node2 -- "Commit to Slot" --> [AssetLibrary]
    Node1 -- "SkillRunRequest" --> [SkillRegistry]
    [TaskRunner] -- "SSE Progress" --> Node1
```
**Sources:** `frontend/src/features/canvas/Canvas.tsx:43-64`(), `src/novelvideo/api/routes/freezone.py:190-212`()

---

## 4.1 Canvas Engine and Interaction Model
The Freezone frontend is built on **ReactFlow**, utilizing a custom interaction model for high-density creative work. It supports standard node/edge lifecycles alongside advanced spatial features like marquee selection, snap-align guides, and viewport bookmarks.

*   **Interaction Primitives:** Includes `alt-drag` for node duplication, `space-bar` for panning, and middle-mouse pan [frontend/src/features/canvas/Canvas.tsx:145-149]().
*   **Asset Ingestion:** Supports `application/x-freezone-asset` MIME types for dragging assets from the sidebar or history into the canvas [frontend/src/features/canvas/domain/assetDrag.ts:13-21]().
*   **Viewport Management:** Users can capture and jump to viewport bookmarks using digit keys [frontend/src/features/canvas/Canvas.tsx:67-68]().

For details, see [Canvas Engine and Interaction Model](#4.1).

**Sources:** `frontend/src/features/canvas/Canvas.tsx:13-31`(), `frontend/src/features/canvas/domain/assetDrag.ts:10-21`()

---

## 4.2 Canvas Node Types
Freezone defines a specialized registry of `CANVAS_NODE_TYPES` that represent various AI capabilities and data entities. Each node is a self-contained unit of state and execution.

| Node Type | Purpose | Key Data Entities |
| :--- | :--- | :--- |
| `imageGen` | Text-to-image and album management | `imageUrl`, `prompt`, `model` |
| `imageEdit` | Image-to-image, outpainting, relighting | `referenceUrls`, `maskUrl` |
| `video` | Multi-mode video generation | `videoUrl`, `cameraTemplateId`, `durationSeconds` |
| `threeDWorld` | 3D Gaussian Splatting and Pano-360 viewers | `plyUrl`, `panoUrl`, `director_control_bundle` |
| `beatContext` | Bridge to mainline pipeline beats | `beat_id`, `episode_id` |

For details, see [Canvas Node Types](#4.2).

**Sources:** `frontend/src/features/canvas/domain/canvasNodes.ts:3-56`(), `frontend/src/features/canvas/domain/assetDrag.ts:85-119`(), `frontend/src/api/ops.ts:189-210`()

---

## 4.3 Freezone Backend: Skills, Jobs, and Task Runners
The backend implements a **Skill Registry** pattern. Every node action (e.g., "Generate Video") maps to a `SkillDefinition` which validates inputs (`ResolvedSkillInput`) and dispatches asynchronous jobs.

### Execution Flow: Node to Task
The bridge between the UI and the execution engine is mediated by `SkillRunRequest` and the `TaskRunner`.

```mermaid
sequenceDiagram
    participant UI as Canvas Node (React)
    participant API as /freezone/skill/run
    participant SR as SkillRegistry
    participant TR as TaskRunner (Celery/In-Process)

    UI->>API: POST SkillRunRequest {node_id, skill_id, params}
    API->>SR: find_skill(skill_id)
    SR-->>API: ResolvedSkillInput
    API->>TR: Dispatch Job (job_id)
    TR-->>API: Accepted
    API-->>UI: FreezoneJobAcceptedResponse
    TR->>UI: SSE: Task Progress / Completion
```
**Sources:** `src/novelvideo/api/routes/freezone.py:190-201`(), `frontend/src/api/ops.ts:134-161`()

For details, see [Freezone Backend: Skills, Jobs, and Task Runners](#4.3).

---

## 4.4 Auto-Layout and Spatial Orchestration
To manage complex node graphs, Freezone includes a spatial orchestration layer using the **Sugiyama algorithm** for hierarchical auto-layout.

*   **Component Identification:** The system identifies disconnected sub-graphs (components) and layers them based on edge directionality [frontend/src/features/canvas/Canvas.tsx:128]().
*   **Shelf Packing:** Disconnected components or orphaned nodes are organized using a shelf-packing algorithm to maximize canvas utility.
*   **Batch Actions:** The `MultiSelectionToolbar` allows users to perform batch skill execution (e.g., "Upscale all selected images") and batch connections [frontend/src/features/canvas/Canvas.tsx:104-108]().

For details, see [Auto-Layout and Spatial Orchestration](#4.4).

**Sources:** `frontend/src/features/canvas/Canvas.tsx:104-128`(), `frontend/src/features/canvas/application/autoLayout.ts`()

---

