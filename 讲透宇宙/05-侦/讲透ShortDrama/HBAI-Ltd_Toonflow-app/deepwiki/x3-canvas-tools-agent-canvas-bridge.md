<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · extra page Canvas Tools & Agent Canvas Bridge · fetched 2026-11-12 -->

# Canvas Tools & Agent Canvas Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- apps/server/src/agent/runtime/subAgent.ts
- apps/server/src/agent/teams/index.ts
- apps/server/src/agent/teams/remote.ts
- apps/server/src/agent/tools/subAgent.ts
- apps/web/src/lib/canvasShortcuts.ts
- apps/web/src/pages/workspace/panels/canvas/canvasDrop.ts
- apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts
- apps/web/src/pages/workspace/panels/canvas/components/nodeMenu.vue
- apps/web/src/pages/workspace/panels/canvas/index.vue
- apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts
- packages/providers/src/media/tfRouter.ts
- packages/teamScaffold/readme.md
- packages/toolScaffold/src/runtime.ts
- packages/tools/canvas/src/nodeFocusCard.vue

</details>



## Purpose and Scope
This page details the implementation of the agent-canvas bridge in Toonflow, which enables AI agents to inspect, query, and manipulate the infinite Vue Flow canvas programmatically. It covers `useCanvasTools`, the `CanvasContext` contract exposed to the agent runtime, the tool execution contracts in `packages/tools/canvas`, the interactive `nodeFocusCard` UI component, and the end-to-end `canvasCall`/`canvasResult` round-trip mechanism.

---

## 1. Architecture of the Agent Canvas Bridge
The agent-canvas bridge decouples the backend agent runtime (hosted via `@earendil-works/pi-coding-agent`) from the frontend Vue Flow instance (`apps/web/src/pages/workspace/panels/canvas/index.vue`). The bridge acts as a secure communication channel where tool calls initiated by the LLM are serialized, validated against strict Zod schemas, translated into canvas mutations via `useCanvasTools`, and committed to the workspace state with automatic persistence (`flushSave()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["UserPrompt"] --> B["PiAgentRuntime"]
    end
    subgraph "Code Entity Space"
      B --> C["CanvasToolPlugin<br/>packages/tools/canvas/src/index.ts"]
      C --> D["CanvasContext<br/>packages/toolScaffold/src/runtime.ts"]
      D --> E["useCanvasTools<br/>apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts"]
      E --> F["VueFlowInstance<br/>@vue-flow/core"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:8-111](), [packages/toolScaffold/src/runtime.ts:69-72]()

---

## 2. The `CanvasContext` and Canvas Runtime API
The agent interacts with the canvas exclusively through the `CanvasContext` interface defined in `packages/toolScaffold/src/runtime.ts` and implemented in the frontend via `useCanvasTools`. 

The backend tool plugin (`packages/tools/canvas/src/index.ts`) exposes operations defined by `canvasSchemas` in `packages/tools/canvas/src/runtime.ts`. Supported operations include:
* **Inspection**: `getCanvas`, `findCanvasNodes`, `getCanvasNodes`, `getCanvasEdges`, `getNodeTools`
* **Navigation & Management**: `addCanvas`, `switchCanvas`, `renameCanvas`
* **Canvas Mutation**: `addNode`, `deleteNodes`, `moveNodes`, `renameNodes`, `connectNodes`, `deleteEdges`, `selectNodes`, `arrangeCanvas`, `fitCanvas`, `nodeTools`

```mermaid
graph TD
    subgraph "Natural Language Space"
      NL["AgentTaskInstruction"] --> Agent["AIModelSession"]
    end
    subgraph "Code Entity Space"
      Agent --> TC["CanvasToolCall<br/>packages/tools/canvas/src/runtime.ts"]
      TC --> CC["CanvasContext.call<br/>packages/toolScaffold/src/runtime.ts"]
      CC --> Exec["execute<br/>useCanvasTools.ts"]
      Exec --> VF["VueFlowStore<br/>@vue-flow/core"]
    end
    style NL fill:#fff,stroke:#333,stroke-width:2px
    style Agent fill:#fff,stroke:#333,stroke-width:2px
    style TC fill:#fff,stroke:#333,stroke-width:2px
    style CC fill:#fff,stroke:#333,stroke-width:2px
    style Exec fill:#fff,stroke:#333,stroke-width:2px
    style VF fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [packages/toolScaffold/src/runtime.ts:59-72](), [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:57-111]()

---

## 3. Implementation of `useCanvasTools` & Canvas Queries
The `useCanvasTools` function (`apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts`) manages reactive synchronization between Vue Flow and the agent. 

### Key Internal Mechanisms
1. **Revision Tracking**: `nodeRevision` and `edgeRevision` counters are incremented via shallow watchers on `flow.nodes` and `flow.edges` to prevent deep-inspecting node data on every mutation.
2. **Query Engine**: `createCanvasQueries` handles filtered pagination, cursor-based chunking, and property projection (`getCanvasNodes`, `findCanvasNodes`).
3. **Async Request Execution & Abort Safety**: The `call()` method wraps execution in a composite `AbortSignal` combining workspace signals, canvas bindings, and a 120-second timeout.
4. **Auto-Persisting**: Except for read operations and `selectNodes`, mutating actions trigger `options.flushSave()` to sync state to disk.

Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:8-111](), [apps/web/src/pages/workspace/panels/canvas/canvasQueries.ts:134-153]()

---

## 4. UI Integration: `nodeFocusCard.vue`
When an agent performs node-level operations or invokes `nodeTools`, the UI renders compact focus chips via `packages/tools/canvas/src/nodeFocusCard.vue`.

### Data Flow and Interaction
1. **Argument & Result Parsing**: `nodeFocusCard.vue` inspects tool call arguments and results to extract impacted `nodeId` values and labels.
2. **Canvas Context Injection**: It injects the `canvas` context via Vue's dependency injection (`provide`/`inject`).
3. **Focus Round-Trip**: Clicking a chip invokes `canvas.call({ name: "fitCanvas", args: { nodeIds: [nodeId] } })` and `canvas.call({ name: "selectNodes", args: { nodeIds: [nodeId] } })` to pan, zoom, and select the target node on the active infinite canvas.

```mermaid
sequenceDiagram
    participant User as "UserInterface"
    participant Card as "nodeFocusCard.vue"
    participant Ctx as "CanvasContext"
    participant VF as "VueFlowInstance"

    User->>Card: "Click node focus chip"
    Card->>Ctx: "call('fitCanvas', { nodeIds: [nodeId] })"
    Ctx->>VF: "findNode & panToNode"
    Card->>Ctx: "call('selectNodes', { nodeIds: [nodeId] })"
    Ctx->>VF: "setNodesSelected(true)"
    VF-->>User: "Canvas centers and selects target node"
```
Sources: [apps/web/src/pages/workspace/panels/canvas/useCanvasTools.ts:57-111]()

---

