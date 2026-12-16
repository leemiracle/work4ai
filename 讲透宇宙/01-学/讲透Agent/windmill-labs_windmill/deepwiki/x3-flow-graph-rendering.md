<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Flow Graph Rendering · fetched 2026-11-13 -->

# Flow Graph Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/lib/components/CronBuilder.svelte](frontend/src/lib/components/CronBuilder.svelte)
- [frontend/src/lib/components/CronInput.svelte](frontend/src/lib/components/CronInput.svelte)
- [frontend/src/lib/components/FakeMonacoPlaceHolder.svelte](frontend/src/lib/components/FakeMonacoPlaceHolder.svelte)
- [frontend/src/lib/components/FlowLoopIterationPreview.svelte](frontend/src/lib/components/FlowLoopIterationPreview.svelte)
- [frontend/src/lib/components/copilot/CodeCompletionStatus.svelte](frontend/src/lib/components/copilot/CodeCompletionStatus.svelte)
- [frontend/src/lib/components/copilot/CronGen.svelte](frontend/src/lib/components/copilot/CronGen.svelte)
- [frontend/src/lib/components/copilot/IteratorGen.svelte](frontend/src/lib/components/copilot/IteratorGen.svelte)
- [frontend/src/lib/components/copilot/PredicateGen.svelte](frontend/src/lib/components/copilot/PredicateGen.svelte)
- [frontend/src/lib/components/copilot/RegexGen.svelte](frontend/src/lib/components/copilot/RegexGen.svelte)
- [frontend/src/lib/components/copilot/ScriptFix.svelte](frontend/src/lib/components/copilot/ScriptFix.svelte)
- [frontend/src/lib/components/copilot/ScriptGen.svelte](frontend/src/lib/components/copilot/ScriptGen.svelte)
- [frontend/src/lib/components/copilot/StepInputGen.svelte](frontend/src/lib/components/copilot/StepInputGen.svelte)
- [frontend/src/lib/components/copilot/StepInputsGen.svelte](frontend/src/lib/components/copilot/StepInputsGen.svelte)
- [frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte](frontend/src/lib/components/flows/content/BranchPredicateEditor.svelte)
- [frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte](frontend/src/lib/components/flows/content/DynamicInputHelpBox.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesAllWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte](frontend/src/lib/components/flows/content/FlowBranchesOneWrapper.svelte)
- [frontend/src/lib/components/flows/content/FlowLoop.svelte](frontend/src/lib/components/flows/content/FlowLoop.svelte)
- [frontend/src/lib/components/flows/content/FlowModuleSkip.svelte](frontend/src/lib/components/flows/content/FlowModuleSkip.svelte)
- [frontend/src/lib/components/flows/content/FlowWhileLoop.svelte](frontend/src/lib/components/flows/content/FlowWhileLoop.svelte)
- [frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte](frontend/src/lib/components/flows/map/FlowGraphPreviewButton.svelte)
- [frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte](frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte)
- [frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte](frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte)
- [frontend/src/lib/components/flows/map/MapItem.svelte](frontend/src/lib/components/flows/map/MapItem.svelte)
- [frontend/src/lib/components/flows/map/VirtualItem.svelte](frontend/src/lib/components/flows/map/VirtualItem.svelte)
- [frontend/src/lib/components/graph/FlowGraphV2.svelte](frontend/src/lib/components/graph/FlowGraphV2.svelte)
- [frontend/src/lib/components/graph/flowRunStatus.svelte.ts](frontend/src/lib/components/graph/flowRunStatus.svelte.ts)
- [frontend/src/lib/components/graph/graphBuilder.svelte.ts](frontend/src/lib/components/graph/graphBuilder.svelte.ts)
- [frontend/src/lib/components/graph/renderers/edges/BaseEdge.svelte](frontend/src/lib/components/graph/renderers/edges/BaseEdge.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte](frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/AIToolNode.test.ts](frontend/src/lib/components/graph/renderers/nodes/AIToolNode.test.ts)
- [frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte](frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchAllEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchAllEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchAllStart.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchAllStart.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/BranchOneStart.svelte](frontend/src/lib/components/graph/renderers/nodes/BranchOneStart.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/CollapsedGroupNode.svelte](frontend/src/lib/components/graph/renderers/nodes/CollapsedGroupNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/FailureModuleNode.svelte](frontend/src/lib/components/graph/renderers/nodes/FailureModuleNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ForLoopEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ForLoopEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ForLoopStartNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ForLoopStartNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/InputNode.svelte](frontend/src/lib/components/graph/renderers/nodes/InputNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/ModuleNode.svelte](frontend/src/lib/components/graph/renderers/nodes/ModuleNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/NoBranchNode.svelte](frontend/src/lib/components/graph/renderers/nodes/NoBranchNode.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/NodeWrapper.svelte](frontend/src/lib/components/graph/renderers/nodes/NodeWrapper.svelte)
- [frontend/src/lib/components/graph/renderers/nodes/assetNode.test.ts](frontend/src/lib/components/graph/renderers/nodes/assetNode.test.ts)
- [frontend/src/lib/components/graph/renderers/nodes/branchOneEndNode.svelte](frontend/src/lib/components/graph/renderers/nodes/branchOneEndNode.svelte)
- [frontend/src/lib/components/graph/renderers/utils.ts](frontend/src/lib/components/graph/renderers/utils.ts)
- [frontend/src/lib/components/modulesTest.svelte.ts](frontend/src/lib/components/modulesTest.svelte.ts)
- [frontend/src/lib/components/toast.ts](frontend/src/lib/components/toast.ts)
- [frontend/src/lib/components/wizards/TableColumnWizard.svelte](frontend/src/lib/components/wizards/TableColumnWizard.svelte)
- [frontend/src/lib/editorFontSize.svelte.ts](frontend/src/lib/editorFontSize.svelte.ts)

</details>



This page details the implementation of Windmill's visual flow graph rendering engine (`FlowGraphV2`), layout calculation (`graphBuilder`), node and edge renderers, `FlowModuleSchemaMap`, and selection management.

## 1. Purpose and Architecture of Flow Graph V2

The Windmill workflow graph visualization engine is built on top of `@xyflow/svelte` (Svelte Flow). It transitions a tree-based OpenFlow schema into a two-dimensional graph structure consisting of nodes and edges, supporting real-time status reporting, interactive drag-and-drop modification, subflow nesting, and AI tool node attachments.

The primary entry point for the graph rendering UI is `FlowGraphV2.svelte`, which orchestrates the Svelte Flow viewport, coordinate projections, zoom controls, and event handler pipelines.

```mermaid
graph TD
    A["FlowGraphV2.svelte"] --> B["FlowModuleSchemaMap.svelte"]
    B --> C["graphBuilder.svelte.ts"]
    C --> D["Nodes (ModuleNode, InputNode, etc.)"]
    C --> E["Edges (BaseEdge, DataflowEdge, etc.)"]
    F["SelectionManager"] -.-> A
    G["MoveManager"] -.-> A
    
    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte:1-114]`, `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-50]`, `frontend/src/lib/components/graph/graphBuilder.svelte.ts:1-90`*

## 2. Layout Generation (`graphBuilder`)

The graph layout engine (`graphBuilder.svelte.ts`) converts recursive flow schema definitions into flat collections of nodes and edges that Svelte Flow can render. It maps structural entities (such as standard scripts, loops, conditional branches, and subflows) into precise 2D spatial coordinates.

### Core Types and Data Structures
- **`InsertKind`**: Enumerates all insertable module types including `'script'`, `'forloop'`, `'whileloop'`, `'branchone'`, `'branchall'`, `'flow'`, `'trigger'`, `'approval'`, `'aiagent'`, and various tool variants [frontend/src/lib/components/graph/graphBuilder.svelte.ts:21-37]().
- **`GraphEventHandlers`**: Defines the contract for graph interactions (insertion, deletion, branch creation, node movement, mocking, and subflow toggling) [frontend/src/lib/components/graph/graphBuilder.svelte.ts:52-88]().
- **`NodeLayout`**: Combines Svelte Flow's `Node` type with parent tracking and interactive metadata [frontend/src/lib/components/graph/graphBuilder.svelte.ts:96-102]().

```mermaid
graph TD
    subgraph "OpenFlow Schema"
        F[FlowModule Tree]
    end

    subgraph "graphBuilder.svelte.ts"
        GB[buildStructureTree & computeLayout]
    end

    subgraph "Svelte Flow Entities"
        N[NodeLayout Array]
        E[Edge Array]
    end

    F --> GB
    GB --> N
    GB --> E

    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/graphBuilder.svelte.ts:1-126`*

## 3. Node and Edge Renderers

Nodes and edges are rendered using specialized Svelte components mapped from the node types generated by `graphBuilder`.

### Key Node Renderers
- **`ModuleNode.svelte`**: Renders standard script, flow, or app execution steps with status badges, execution duration, and mock states [frontend/src/lib/components/graph/FlowGraphV2.svelte:35]().
- **`InputNode.svelte`**: Represents the initial trigger or flow input payload payload parameters [frontend/src/lib/components/graph/FlowGraphV2.svelte:37]().
- **`BranchAllStart.svelte` / `BranchOneStart.svelte`**: Represent parallel and conditional branching boundaries [frontend/src/lib/components/graph/FlowGraphV2.svelte:38,49]().
- **`ForLoopStartNode.svelte` / `ForLoopEndNode.svelte`**: Handle loop scope boundaries [frontend/src/lib/components/graph/FlowGraphV2.svelte:40-41]().
- **`AssetNode.svelte` & `AIToolNode.svelte`**: Render attached data assets (read/write storage) and agent tool bindings directly adjacent to parent nodes using relative offsets [frontend/src/lib/components/graph/FlowGraphV2.svelte:61,64]().

```mermaid
graph TD
    subgraph "Node Renderers"
        MN[ModuleNode.svelte]
        IN[InputNode.svelte]
        BN[BranchOneStart.svelte]
        AN[AssetNode.svelte]
        TN[AIToolNode.svelte]
    end

    subgraph "Edge Renderers"
        BE[BaseEdge.svelte]
        DE[DataflowEdge.svelte]
        EE[EmptyEdge.svelte]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte:35-51]`, `frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte:1-82]`, `frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte:1-125`*

## 4. `FlowModuleSchemaMap`

`FlowModuleSchemaMap.svelte` acts as the intermediary container mapping schema state transformations to graph actions. It binds the global `flowStore` and `flowStateStore` to the graph canvas, managing subflow expansion, multi-select operations, and inline module creation via helpers like `insertNewModuleAtIndex` and `insertAgentTool` [frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-125]().

```mermaid
graph TD
    FS[flowStore / flowStateStore] --> FMSM[FlowModuleSchemaMap.svelte]
    FMSM --> MM[MoveManager]
    FMSM --> FG[FlowGraphV2.svelte]
    FMSM --> DN[createNewModule / insertAgentTool]
    
    classDef default stroke:#000,fill:none;
```
*Sources: `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte:1-163`*

## 5. Selection Management and Interaction Flow

Selection state, node dragging, and multi-selection are coordinated via `SelectionManager` and `MoveManager`. 

When users interact with canvas items (`MapItem.svelte` or `FlowModuleSchemaItem.svelte`), selection Intents are propagated up through event handlers to update active focus indices, filter pickable properties for variable interpolation, and highlight dependent/dependee graph edges.

```mermaid
sequenceDiagram
    participant User
    participant MapItem as MapItem.svelte
    participant SM as SelectionManager
    participant FG as FlowGraphV2.svelte

    User->>MapItem: Click / PointerDown (button 0)
    MapItem->>SM: isNodeSelected(mod.id) / select(mod.id)
    SM-->>FG: Update selectedIds state
    FG-->>MapItem: Re-render with active selection classes
```
*Sources: `frontend/src/lib/components/flows/map/MapItem.svelte:101-106]`, `frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte:1-40`*

Sources: `frontend/src/lib/components/graph/FlowGraphV2.svelte`, `frontend/src/lib/components/flows/map/FlowModuleSchemaMap.svelte`, `frontend/src/lib/components/flows/map/FlowModuleSchemaItem.svelte`, `frontend/src/lib/components/flows/map/MapItem.svelte`, `frontend/src/lib/components/graph/graphBuilder.svelte.ts`, `frontend/src/lib/components/graph/renderers/nodes/AssetNode.svelte`, `frontend/src/lib/components/graph/renderers/nodes/AIToolNode.svelte`

---

