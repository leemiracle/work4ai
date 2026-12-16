<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 5 Canvas Workspaces · fetched 2026-11-12 -->

# Canvas Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/canvas-agent.md
- src/daemon/canvas-workspace.ts
- src/renderer/asset-canvas-clipboard.ts
- src/renderer/asset-canvas-workspace.tsx
- src/shared/asset-canvas-schema.ts
- src/shared/asset-canvas.ts
- src/shared/canvas-chains.ts
- test/asset-canvas-clipboard.test.ts
- test/asset-canvas-serialize.test.ts
- test/canvas-alt-drag-duplicate.test.tsx
- test/canvas-node-references.test.ts
- test/game-design.test.ts
- test/plugin-canvas.test.ts

</details>



This page provides a high-level architectural overview of the Canvas Workspaces subsystem in OhMyGame (`ohmygame`). Canvas workspaces comprise Design and Asset Canvases, interactive React Flow node graphs, schema validation engines, media pipelines, and synchronization between the Electron renderer and the Fastify daemon. 

For deep technical details, refer to the child pages linked throughout this document.

Sources: `src/daemon/canvas-workspace.ts:40-58` [src/daemon/canvas-workspace.ts:40-58](), `src/renderer/asset-canvas-workspace.tsx:1-129` [src/renderer/asset-canvas-workspace.tsx:1-129]()

---

## Architecture & System Overview

The canvas subsystem coordinates local file persistence under `canvas/`, atomic daemon locking via `withCanvasLock`, rigorous JSON schema validation, and stateful React Flow UI rendering.

Diagram: Canvas Data & Daemon Persistence Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        A["Workspace Board Storage"]
        B["Asset Manifest & References"]
        C["Schema Validation"]
        D["Daemon Canvas Store"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        E["CanvasStore (src/daemon/canvas-workspace.ts)"]
        F["withCanvasLock (src/daemon/canvas-workspace.ts:32-37)"]
        G["validateAssetCanvasDocument (src/shared/asset-canvas.ts:77-137)"]
        H["CanvasBoardStorage (src/renderer/asset-canvas-workspace.tsx)"]
    end

    A --> E
    B --> E
    C --> G
    D --> F
    E --> F
    G --> E
```
Sources: `src/daemon/canvas-workspace.ts:30-37` [src/daemon/canvas-workspace.ts:30-37](), `src/shared/asset-canvas.ts:77-137` [src/shared/asset-canvas.ts:77-137]()

---

## 5.1 Canvas Data Model & Daemon Store

The `canvas/` directory structure organizes boards, markdown documents, tabular data, asset manifests (`assets.json`), and editor viewports. The Fastify daemon manages concurrent modifications through asynchronous locking in `withCanvasLock`, monitors staleness via upstream references in `staleCanvasNodes`, and validates structural integrity using `validateAssetCanvasDocument`.

For comprehensive details on directory layouts, locking, and routes, see [Canvas Data Model & Daemon Store](#5.1).

Sources: `src/daemon/canvas-workspace.ts:40-58` [src/daemon/canvas-workspace.ts:40-58](), `src/shared/canvas-chains.ts:113-124` [src/shared/canvas-chains.ts:113-124]()

---

## 5.2 Canvas Editor UI & Node Types

The interactive canvas editor is built upon React Flow and supports a diverse set of specialized node types including text, documents, images, videos, 3D models, audio, and custom plugin nodes. It incorporates advanced editor features such as clipboard management, multi-node grouping, programmatic resizing via `CanvasNodeResizer`, and spatial alignment.

For comprehensive details on editor components, viewport controls, and node types, see [Canvas Editor UI & Node Types](#5.2).

Sources: `src/renderer/asset-canvas-workspace.tsx:1-129` [src/renderer/asset-canvas-workspace.tsx:1-129](), `src/shared/asset-canvas-schema.ts:19-37` [src/shared/asset-canvas-schema.ts:19-37]()

---

## 5.3 Canvas Templates & Pixel Workflows

Pixel art workflows and templates empower users to quickly bootstrap character sprites, creatures, environments, and animations. Templates apply specific pixel density presets (`coarse`, `classic`, `detailed`), structured prompt guidelines, and material style settings to maintain consistency across generation runs.

For detailed template guides and pixel workflow documentation, see [Canvas Templates & Pixel Workflows](#5.3).

Sources: `docs/canvas-agent.md:14-86` [docs/canvas-agent.md:14-86](), `src/shared/asset-canvas.ts:16-16` [src/shared/asset-canvas.ts:16-16]()

---

## 5.4 Asset Library & Media Editing

The asset library browser provides centralized asset management, workspace-relative URL resolution, model previews, and filtering tools. It also integrates media editing tools such as video trimming (`VideoTrimmer`) to refine generated assets before incorporating them into game projects.

For full details on asset browsers and media editing workflows, see [Asset Library & Media Editing](#5.4).

Sources: `src/renderer/asset-canvas-workspace.tsx:96-121` [src/renderer/asset-canvas-workspace.tsx:96-121]()

---

## Graph Execution & Staleness Pipelines

Canvas nodes interact through data dependencies and reference pointers. The daemon evaluates execution chains and determines which nodes are stale whenever upstream outputs change.

Diagram: Canvas Chain Execution & Staleness Pipeline
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        W["Node Source Dependencies"]
        X["Chain Execution Count"]
        Y["Staleness Detection"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Z["canvasNodeSourceIds (src/shared/canvas-chains.ts:7-17)"]
        AA["canvasChainRuns (src/shared/canvas-chains.ts:79-82)"]
        AB["staleCanvasNodes (src/shared/canvas-chains.ts:113-124)"]
        AC["canvasUpstreamKeys (src/shared/canvas-chains.ts:47-53)"]
    end

    W --> Z
    X --> AA
    Y --> AB
    AB --> AC
```
Sources: `src/shared/canvas-chains.ts:7-124` [src/shared/canvas-chains.ts:7-124]()

---

