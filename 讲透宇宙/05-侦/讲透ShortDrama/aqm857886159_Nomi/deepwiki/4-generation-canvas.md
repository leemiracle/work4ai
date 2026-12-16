<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 4 Generation Canvas · fetched 2026-11-12 -->

# Generation Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/engineering/direction-check-2026-10-10-group-layer-order.md
- docs/engineering/direction-check-storyboard-empty-group.md
- docs/fixes/2026-09-02-canvas-drag-kernel-writeback.root-cause.json
- docs/fixes/2026-10-08-canvas-explicit-delete-write-port.root-cause.json
- docs/fixes/2026-10-08-storyboard-empty-group.root-cause.json
- docs/plan/2026-08-02-shuo-backlog-execution.md
- docs/plan/2026-10-07-canvas-landing-direction-check.md
- docs/qa/2026-09-05-golden-path.md
- electron/capabilityCore/verify985PreviewPayload.test.ts
- electron/capabilityCore/verify985SingleShotRead.test.ts
- electron/projects/projectCanvasWrite.ts
- electron/projects/projectsIpc.ts
- src/devlab/designLab/shotTable/ShotTableStage.tsx
- src/devlab/designLab/shotTable/states/01-table.tsx
- src/workbench/capability/verify985SpendGate.test.ts
- src/workbench/generationCanvas/components/CanvasGroupToolbar.tsx
- src/workbench/generationCanvas/components/CanvasNavigationStack.tsx
- src/workbench/generationCanvas/components/CanvasSelectionToolbar.tsx
- src/workbench/generationCanvas/components/GenerationCanvas.tsx
- src/workbench/generationCanvas/components/GroupFrame.tsx
- src/workbench/generationCanvas/components/GroupFrameHeader.tsx
- src/workbench/generationCanvas/components/SelectionToolbarFrame.tsx
- src/workbench/generationCanvas/components/canvasControlsStructure.test.ts
- src/workbench/generationCanvas/components/useCanvasGroupActions.ts
- src/workbench/generationCanvas/components/useCanvasSelectionDrag.ts
- src/workbench/generationCanvas/events/canvasUndoJournal.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.test.ts
- src/workbench/generationCanvas/events/canvasWriteBoundary.ts
- src/workbench/generationCanvas/model/groupInputLinks.test.ts
- src/workbench/generationCanvas/model/groupInputLinks.ts
- src/workbench/generationCanvas/nodes/contactSheetLayout.test.ts
- src/workbench/generationCanvas/nodes/contactSheetLayout.ts
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx
- src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragDraft.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.test.ts
- src/workbench/generationCanvas/reactFlow/canvasDragWriteback.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.test.ts
- src/workbench/generationCanvas/reactFlow/canvasNodeProjectionSync.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.test.ts
- src/workbench/generationCanvas/reactFlow/canvasViewportScale.ts
- src/workbench/generationCanvas/reactFlow/canvasZoomBoundary.test.ts
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlow.css
- src/workbench/generationCanvas/reactFlow/generationCanvasReactFlowAdapter.ts
- src/workbench/generationCanvas/runner/diskWriteInterleave.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.background.test.ts
- src/workbench/generationCanvas/runner/runProjectDelivery.ts
- src/workbench/generationCanvas/store/canvasDocumentCommit.ts
- src/workbench/generationCanvas/store/canvasGraphActions.ts
- src/workbench/generationCanvas/store/canvasNodeActions.ts
- src/workbench/generationCanvas/store/canvasRunActions.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.test.ts
- src/workbench/generationCanvas/store/canvasSnapshotNormalizer.ts
- src/workbench/generationCanvas/store/canvasStoreTypes.ts
- src/workbench/generationCanvas/store/deletedNodeArrivingOutcome.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.test.ts
- src/workbench/generationCanvas/store/generationCanvasStore.ts
- src/workbench/generationCanvas/store/nodeRunOutcome.ts
- src/workbench/generationCanvas/store/productionCanvasHistorySignals.test.ts
- src/workbench/generationCanvas/styles/generationCanvas.css
- src/workbench/production/ProductionCanvasLandingHost.projectScope.test.tsx
- src/workbench/production/ProductionCanvasLandingHost.tsx
- src/workbench/production/productionCanvasSignals.ts
- src/workbench/production/reportReattachedShotNodes.ts
- src/workbench/project/projectPersistenceService.agentTurn.test.ts
- tests/ux/composerLifecycle.test.mjs
- tests/ux/contact-sheet.walk.mjs
- tests/ux/fixtures/composer-lifecycle-harness.tsx
- tests/ux/fixtures/selection-drag-lifecycle-harness.tsx
- tests/ux/full-walk/escapeLedger/AUD-20261005-15.json
- tests/ux/full-walk/escapeLedger/AUD-20261005-18.json
- tests/ux/grouping-optimization.walk.mjs
- tests/ux/selection-drag-lifecycle.test.mjs

</details>



The **Generation Canvas** is a node-based visual workspace designed for spatial storytelling and AI asset generation. It serves as the "Director's Workbench," where users arrange scripts, characters, scenes, and generated media into a cohesive visual graph. The canvas architecture supports infinite panning, high-performance viewport virtualization, and a robust event-driven state management system that bridges natural language intents with structured generation tasks.

## Workspace Architecture

The canvas is implemented as a layered React environment. The `GenerationCanvas` component acts as the primary shell, managing the viewport transform (pan/zoom) and coordinating between nodes, edges, and group frames. The core rendering is handled by `GenerationCanvasReactFlow` [src/workbench/generationCanvas/components/GenerationCanvas.tsx:9-11](), which integrates with the `@xyflow/react` library [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:13]().

### System Mapping: UI to Code Entities

The following diagram maps the visual elements of the Generation Canvas to their corresponding implementations in the codebase.

```mermaid
graph TD
    subgraph "UI Layer (React Flow)"
        GenerationCanvas_tsx["src/workbench/generationCanvas/components/GenerationCanvas.tsx"]
        GenerationCanvasReactFlow_tsx["src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx"]
        GenerationCanvasReactFlowViewport_tsx["src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx"]
        ReactFlowComponent["ReactFlow (from @xyflow/react)"]
    end

    subgraph "Canvas State & Logic"
        useGenerationCanvasStore_ts["src/workbench/generationCanvas/store/generationCanvasStore.ts"]
        canvasNodeActions_ts["src/workbench/generationCanvas/store/canvasNodeActions.ts"]
        canvasGraphActions_ts["src/workbench/generationCanvas/store/canvasGraphActions.ts"]
        canvasUndoJournal_ts["src/workbench/generationCanvas/events/canvasUndoJournal.ts"]
    end

    subgraph "Visual Components"
        BaseGenerationNode_tsx["src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx"]
        GroupFrame_tsx["src/workbench/generationCanvas/components/GroupFrame.tsx"]
        CanvasToolbar_tsx["src/workbench/generationCanvas/components/CanvasToolbar.tsx"]
        CanvasBatchConnectionLine_tsx["src/workbench/generationCanvas/reactFlow/CanvasBatchConnectionLine.tsx"]
    end

    GenerationCanvas_tsx --> GenerationCanvasReactFlow_tsx
    GenerationCanvasReactFlow_tsx --> GenerationCanvasReactFlowViewport_tsx
    GenerationCanvasReactFlowViewport_tsx --> ReactFlowComponent
    ReactFlowComponent -- "Renders Nodes" --> BaseGenerationNode_tsx
    ReactFlowComponent -- "Renders Edges" --> CanvasBatchConnectionLine_tsx
    ReactFlowComponent -- "Renders Groups" --> GroupFrame_tsx
    GenerationCanvasReactFlow_tsx -- "Uses" --> useGenerationCanvasStore_ts
    useGenerationCanvasStore_ts --> canvasNodeActions_ts
    useGenerationCanvasStore_ts --> canvasGraphActions_ts
    useGenerationCanvasStore_ts --> canvasUndoJournal_ts
    GenerationCanvasReactFlow_tsx -- "Includes" --> CanvasToolbar_tsx
```
**Sources:** [src/workbench/generationCanvas/components/GenerationCanvas.tsx:9-11](), [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlow.tsx:13](), [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:5-16](), [src/workbench/generationCanvas/store/generationCanvasStore.ts:46](), [src/workbench/generationCanvas/store/canvasNodeActions.ts](), [src/workbench/generationCanvas/store/canvasGraphActions.ts](), [src/workbench/generationCanvas/events/canvasUndoJournal.ts](), [src/workbench/generationCanvas/nodes/BaseGenerationNode.tsx](), [src/workbench/generationCanvas/components/GroupFrame.tsx](), [src/workbench/generationCanvas/components/CanvasToolbar.tsx:1](), [src/workbench/generationCanvas/reactFlow/CanvasBatchConnectionLine.tsx:1]()

For details on the viewport, gestures, and coordinate systems, see [Canvas Components & Viewport](#4.1).

## Node & Edge System

Nomi uses a polymorphic node system where a single `BaseGenerationNode` shell wraps specialized rendering logic determined by the node's `kind` (e.g., `image`, `video`, `audio`, `whiteboard`). The `GenerationCanvasReactFlowViewport` component is responsible for rendering these nodes and edges using `nodeTypes` and `edgeTypes` [src/workbench/generationCanvas/reactFlow/GenerationCanvasReactFlowViewport.tsx:30-31]().

### Node Types and Rendering
Nodes are categorized by their `RenderKind`, resolved via `resolveNodeVisualSize` [src/workbench/generationCanvas/store/canvasNodeActions.ts:8]().
*   **Card Nodes:** High-fidelity media nodes (Character, Scene, Prop) with integrated generation controls.
*   **Utility Nodes:** `TextDocumentNode` for scripts and `AudioStripNode` for soundscapes.
*   **Interactive Nodes:** `WhiteboardCardBody` for sketching and `Scene3DEditor` for 3D staging.

### Edge Relationships
Edges represent data flow and semantic relationships (e.g., a character node providing a visual reference to a video node). The `generation-canvas-v2__edge-path` CSS class [src/workbench/generationCanvas/styles/generationCanvas.css:203]() defines the visual style of edges. Edges can have different `mode` values, such as `reference` or `composition_ref` [src/workbench/generationCanvas/store/canvasStoreTypes.ts:107](), which dictate their semantic meaning.

```mermaid
graph LR
    subgraph "Generation Canvas Node"
        Node["GenerationCanvasNode"]
        Kind["kind (e.g., 'image', 'text')"]
        Meta["meta (archetype, modeId)"]
    end
    
    subgraph "Generation Canvas Edge"
        Edge["GenerationCanvasEdge"]
        Source["source: string (Node ID)"]
        Target["target: string (Node ID)"]
        Mode["mode: GenerationCanvasEdgeMode"]
    end
    
    Node -- "Connects to" --> Edge
    Edge -- "Connects to" --> Node
    Kind -- "Determines rendering" --> Node
    Meta -- "Influences generation" --> Node
    Mode -- "Defines relationship" --> Edge

    style Node fill:#fff,stroke:#333,stroke-width:2px
    style Edge fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [src/workbench/generationCanvas/store/canvasStoreTypes.ts:6-15](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:8](), [src/workbench/generationCanvas/styles/generationCanvas.css:203](), [src/workbench/generationCanvas/store/canvasStoreTypes.ts:107]()

For details on node plugins and rendering, see [Node System & Rendering](#4.2). For specialized nodes, see [3D Director's Workbench (Scene3D)](#4.3).

## State Management & Persistence

The canvas state is managed by a **Zustand** store (`useGenerationCanvasStore`) [src/workbench/generationCanvas/store/generationCanvasStore.ts:46]() using a slice-based architecture. It handles node positioning, graph topology, and selection states. Actions are categorized by their `CanvasActionLayer` (e.g., `session`, `edit`, `fact:landing`, `fact:run`, `document`) [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21](), which dictates how they interact with pending proposals and undo history.

| Action Category | Key Functions | Responsibility |
| :--- | :--- | :--- |
| **Node Actions** | `addNode`, `moveNode`, `deleteNode` [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-95]() | Basic CRUD and spatial placement. |
| **Graph Actions** | `connectNodes`, `disconnectEdge` [src/workbench/generationCanvas/store/canvasGraphActions.ts:101-105]() | Managing relationships and references. |
| **Persistence** | `readDocumentSnapshot`, `applyEventTail` [src/workbench/generationCanvas/store/canvasStoreTypes.ts:239]() | Serialization and crash recovery. |
| **Layout** | `tidyCategory` [src/workbench/generationCanvas/store/canvasNodeActions.ts:85]() | Automated grid-based organization. |

**Sources:** [src/workbench/generationCanvas/store/generationCanvasStore.ts:46](), [src/workbench/generationCanvas/events/canvasWriteBoundary.ts:21](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:66-95](), [src/workbench/generationCanvas/store/canvasGraphActions.ts:101-105](), [src/workbench/generationCanvas/store/canvasStoreTypes.ts:239](), [src/workbench/generationCanvas/store/canvasNodeActions.ts:85]()

### Event Replay and Undo
The system uses an event-log pattern for undo/redo and persistence. Every mutation emits a `CanvasGesture` event [src/workbench/generationCanvas/events/canvasEventEmitter.ts:19](), which is processed by the `canvasEventReducer` to update the projection. The `pushUndoSnapshot` function [src/workbench/generationCanvas/events/canvasUndoJournal.ts:16]() is used to create undo points.

For details on the store and event journal, see [Canvas Store & State Management](#4.4).

## Generation Pipeline Integration

The canvas is not just a visual tool but an execution engine. Nodes represent **Generation Tasks**. The `generationNodeExecutor` resolves dependencies across the graph, ensuring that a "Character" node is generated before the "Video" node that references it.

*   **Reference Slots:** Nodes have specific slots (e.g., `first_frame`) that are filled by edges.
*   **Archetype Projection:** Parameters are projected from the node's `meta` and connected references into vendor-specific API calls.
*   **Batch Execution:** The `generationRunController` manages the lifecycle from `pending` to `running` to `success` or `error`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent (e.g., 'Generate a scene')"]
        Prompt["Prompt (Text)"]
    end

    subgraph "Canvas Entity Space"
        GenerationCanvasNode["GenerationCanvasNode"]
        GenerationCanvasEdge["GenerationCanvasEdge"]
        NodeMeta["Node.meta (Archetype, Mode)"]
        ReferenceSlots["Reference Slots (e.g., 'character_ref')"]
    end

    subgraph "Code Entity Space"
        generationNodeExecutor["generationNodeExecutor (src/workbench/generationCanvas/runner/generationNodeExecutor.ts)"]
        generationRunController["generationRunController (src/workbench/generationCanvas/runner/generationRunController.ts)"]
        archetypeForNode["archetypeForNode (src/workbench/generationCanvas/agent/referenceEdgeCapability.ts)"]
        resolveTargetModeForEdge["resolveTargetModeForEdge (src/workbench/generationCanvas/agent/referenceEdgeCapability.ts)"]
        catalogTaskActions_Resolve["catalogTaskActions/Resolve (src/workbench/generation/catalogTaskActions.ts)"]
    end

    UserIntent --> Prompt
    Prompt --> GenerationCanvasNode
    GenerationCanvasNode -- "Defines task" --> generationNodeExecutor
    GenerationCanvasEdge -- "Connects references" --> GenerationCanvasNode
    GenerationCanvasNode -- "Provides context" --> generationRunController
    NodeMeta -- "Guides generation" --> archetypeForNode
    GenerationCanvasEdge -- "Influences" --> resolveTargetModeForEdge
    generationNodeExecutor -- "Executes" --> catalogTaskActions_Resolve
    generationRunController -- "Manages lifecycle" --> generationNodeExecutor
    archetypeForNode -- "Determines capabilities" --> catalogTaskActions_Resolve
    resolveTargetModeForEdge -- "Adjusts node mode" --> GenerationCanvasNode
```
**Sources:** [src/workbench/generationCanvas/runner/generationNodeExecutor.ts](), [src/workbench/generationCanvas/runner/generationRunController.ts](), [src/workbench/generationCanvas/agent/referenceEdgeCapability.ts:5-6](), [src/workbench/generation/catalogTaskActions.ts]()

For details on task execution and parameter resolution, see [Generation Runner & Task Execution](#4.5).

---

