<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 7 Canvas System · fetched 2026-11-19 -->

# Canvas System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [invokeai/frontend/webv2/performance/architecture-baseline.json](invokeai/frontend/webv2/performance/architecture-baseline.json)
- [invokeai/frontend/webv2/performance/browser-baseline.json](invokeai/frontend/webv2/performance/browser-baseline.json)
- [invokeai/frontend/webv2/public/locales/en.json](invokeai/frontend/webv2/public/locales/en.json)
- [invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts](invokeai/frontend/webv2/src/platform/ui/theme/recipes.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md](invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engine.ts)
- [invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts](invokeai/frontend/webv2/src/workbench/canvas-engine/engineStores.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts](invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts)
- [invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx](invokeai/frontend/webv2/src/workbench/widgets/canvas/tool-presentation/PropertyPrimitives.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/LayersTree.browser.test.tsx)
- [invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx](invokeai/frontend/webv2/src/workbench/widgets/layers/panes/LayerEditorPanes.browser.test.tsx)
- [invokeai/frontend/webv2/vite.config.mts](invokeai/frontend/webv2/vite.config.mts)

</details>



The Canvas System provides InvokeAI's webv2 interactive image editing and manipulation workspace through a high-performance, React-free engine core bridged to React widgets via external store hooks. It enables users to create, edit, and organize visual content across multiple stack forests—including raster layers, control layers, inpaint masks, and regional guidance—while maintaining strict pixel ownership, transactional concurrency controls, and a robust capabilities API.

This is a PARENT page. For detailed technical specifications, refer to the child pages:
- [Canvas Engine Internals](#7.1) — Engine architecture, document model and index, controllers, history, budgets, and external-store hooks.
- [Canvas Widgets, Tools & Hotkeys](#7.2) — `CanvasWidgetView`, tool options and geometry form, selection edits, canvas hotkey commands.
- [Layers Panel & Layer Commands](#7.3) — `LayersTree`, layer/group context menus, adjustment settings, layer commands and context actions, layer editor panes.

## Core Architecture & Ownership Invariant

The canvas engine separates state persistence and React rendering from pixel and geometry mutations. The Workbench reducer owns serializable canvas contracts, while each active project owns an isolated engine instance managing decoded pixels, rendering, interaction state, and history.

Canvas mutations are explicitly project-addressed via `CanvasProjectMutation` envelopes processed through `CanvasProjectMutationPort` (`[invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md]()`). External engine stores are adapted to React components using specialized hooks in `engineStoreHooks.ts` to preserve the engine's React-free boundary (`[invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts]()`).

```mermaid
graph TB
    subgraph "React Workspace"
        UI["LayersTree / Tool Widgets"]
        Hooks["engineStoreHooks.ts"]
    end
    
    subgraph "Engine Core Boundary"
        Engine["CanvasEngine (engine.ts)"]
        Port["CanvasProjectMutationPort"]
        Index["documentIndex.ts"]
        Model["documentModel.ts"]
    end
    
    subgraph "Redux State Layer"
        Reducer["Workbench Reducer"]
        Project["Project Contracts"]
    end
    
    UI --> Hooks
    Hooks --> Engine
    Engine --> Port
    Port --> Reducer
    Reducer --> Project
    Engine --> Index
    Index --> Model
```

**Sources:** [invokeai/frontend/webv2/src/workbench/canvas-engine/ARCHITECTURE.md:1-35](), [invokeai/frontend/webv2/src/workbench/widgets/canvas/engineStoreHooks.ts:1-43]()

## Capabilities and Guarded Mutations

The canvas system exposes its features through a strongly typed capabilities API (`capabilities.ts`). Operations such as layer filtering, control derivation, and mask modifications are governed by transactional guards (`LayerExportGuard`, `ControlDetectionGuard`) that ensure operations abort safely if layers become stale, locked, or busy during concurrent user edits or background tasks (`[invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts]()`).

```mermaid
graph LR
    subgraph "Capabilities API"
        Cap["CanvasEngine Capabilities"]
        Derivation["CanvasControlDerivationCapability"]
        Filter["CommitRasterFilterOptions"]
        Guard["LayerExportGuard"]
    end
    
    subgraph "Controllers"
        ControlCtl["ControlDerivationController"]
        FilterCtl["FilterResultController"]
        RasterExp["RasterExportController"]
    end
    
    Cap --> Derivation
    Cap --> Filter
    Derivation --> ControlCtl
    Filter --> FilterCtl
    Guard --> RasterExp
```

**Sources:** [invokeai/frontend/webv2/src/workbench/canvas-engine/capabilities.ts:65-111]()

## Child Pages

For comprehensive documentation on specific sub-systems, refer to:
1. **[Canvas Engine Internals](#7.1)** — Deep dive into `CanvasDocumentContractV3`, stack forests (`raster`, `control`, `regional_guidance`, `inpaint_mask`), incremental document indexing, and transaction budgets.
2. **[Canvas Widgets, Tools & Hotkeys](#7.2)** — Details on `CanvasWidgetView`, tool options (brush, eraser, marquee, lasso, gradient, text, shape), selection operations, and hotkey command routing.
3. **[Layers Panel & Layer Commands](#7.3)** — Documentation for `LayersTree`, context actions, adjustment properties, and layer editor panes.

---

