<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 3 Workflows · fetched 2026-11-13 -->

# Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/app/api/workflows/[id]/execute/route.ts](apps/sim/app/api/workflows/[id]/execute/route.ts)
- [apps/sim/app/workspace/[workspaceId]/logs/components/log-details/components/trace-view/trace-view.tsx](apps/sim/app/workspace/[workspaceId]/logs/components/log-details/components/trace-view/trace-view.tsx)
- [apps/sim/app/workspace/[workspaceId]/logs/components/log-details/utils.ts](apps/sim/app/workspace/[workspaceId]/logs/components/log-details/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/providers/workspace-permissions-provider.tsx](apps/sim/app/workspace/[workspaceId]/providers/workspace-permissions-provider.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/command-list/command-list.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/command-list/command-list.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/cursors/cursors.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/cursors/cursors.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/dropdown/dropdown.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/dropdown/dropdown.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/index.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/index.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/messages-input/messages-input.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/messages-input/messages-input.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/hooks/use-depends-on-gate.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/hooks/use-depends-on-gate.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/hooks/use-sub-block-value.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/hooks/use-sub-block-value.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/sub-block.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/sub-block.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/editor.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/editor.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/utils.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/layout.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/layout.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.test.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.test.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/preview/components/preview-editor/preview-editor.tsx](apps/sim/app/workspace/[workspaceId]/w/components/preview/components/preview-editor/preview-editor.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/preview/preview.tsx](apps/sim/app/workspace/[workspaceId]/w/components/preview/preview.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/avatars/avatars.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workflow-list/components/workflow-item/avatars/avatars.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/page.tsx](apps/sim/app/workspace/[workspaceId]/w/page.tsx)
- [apps/sim/app/workspace/providers/socket-provider.tsx](apps/sim/app/workspace/providers/socket-provider.tsx)
- [apps/sim/blocks/accent.ts](apps/sim/blocks/accent.ts)
- [apps/sim/blocks/block-tile.tsx](apps/sim/blocks/block-tile.tsx)
- [apps/sim/blocks/types.ts](apps/sim/blocks/types.ts)
- [apps/sim/ee/access-control/utils/permission-gate-subject.test.ts](apps/sim/ee/access-control/utils/permission-gate-subject.test.ts)
- [apps/sim/executor/execution/block-executor.test.ts](apps/sim/executor/execution/block-executor.test.ts)
- [apps/sim/executor/execution/block-executor.ts](apps/sim/executor/execution/block-executor.ts)
- [apps/sim/executor/execution/executor.test.ts](apps/sim/executor/execution/executor.test.ts)
- [apps/sim/executor/execution/executor.ts](apps/sim/executor/execution/executor.ts)
- [apps/sim/executor/execution/snapshot-serializer.test.ts](apps/sim/executor/execution/snapshot-serializer.test.ts)
- [apps/sim/executor/execution/types.ts](apps/sim/executor/execution/types.ts)
- [apps/sim/executor/handlers/workflow/workflow-handler.test.ts](apps/sim/executor/handlers/workflow/workflow-handler.test.ts)
- [apps/sim/executor/handlers/workflow/workflow-handler.ts](apps/sim/executor/handlers/workflow/workflow-handler.ts)
- [apps/sim/executor/index.ts](apps/sim/executor/index.ts)
- [apps/sim/executor/types.ts](apps/sim/executor/types.ts)
- [apps/sim/hooks/use-collaborative-workflow.ts](apps/sim/hooks/use-collaborative-workflow.ts)
- [apps/sim/hooks/use-execution-stream.ts](apps/sim/hooks/use-execution-stream.ts)
- [apps/sim/hooks/use-stable-flag.ts](apps/sim/hooks/use-stable-flag.ts)
- [apps/sim/lib/execution/payloads/serializer.test.ts](apps/sim/lib/execution/payloads/serializer.test.ts)
- [apps/sim/lib/execution/payloads/serializer.ts](apps/sim/lib/execution/payloads/serializer.ts)
- [apps/sim/lib/logs/execution/trace-spans/span-factory.ts](apps/sim/lib/logs/execution/trace-spans/span-factory.ts)
- [apps/sim/lib/logs/execution/trace-spans/summarize.ts](apps/sim/lib/logs/execution/trace-spans/summarize.ts)
- [apps/sim/lib/logs/execution/trace-spans/trace-spans.test.ts](apps/sim/lib/logs/execution/trace-spans/trace-spans.test.ts)
- [apps/sim/lib/logs/execution/trace-spans/trace-spans.ts](apps/sim/lib/logs/execution/trace-spans/trace-spans.ts)
- [apps/sim/lib/mcp/tool-validation.ts](apps/sim/lib/mcp/tool-validation.ts)
- [apps/sim/lib/workflows/executor/execution-core.test.ts](apps/sim/lib/workflows/executor/execution-core.test.ts)
- [apps/sim/lib/workflows/executor/execution-core.ts](apps/sim/lib/workflows/executor/execution-core.ts)
- [apps/sim/lib/workflows/executor/execution-events.ts](apps/sim/lib/workflows/executor/execution-events.ts)
- [apps/sim/stores/operation-queue/store.test.ts](apps/sim/stores/operation-queue/store.test.ts)
- [apps/sim/stores/operation-queue/store.ts](apps/sim/stores/operation-queue/store.ts)
- [apps/sim/stores/operation-queue/types.ts](apps/sim/stores/operation-queue/types.ts)
- [apps/sim/stores/terminal/console/store.test.ts](apps/sim/stores/terminal/console/store.test.ts)
- [apps/sim/stores/terminal/console/store.ts](apps/sim/stores/terminal/console/store.ts)
- [apps/sim/stores/terminal/console/types.ts](apps/sim/stores/terminal/console/types.ts)
- [apps/sim/stores/workflows/index.ts](apps/sim/stores/workflows/index.ts)
- [apps/sim/stores/workflows/registry/store.ts](apps/sim/stores/workflows/registry/store.ts)
- [apps/sim/stores/workflows/registry/types.ts](apps/sim/stores/workflows/registry/types.ts)
- [apps/sim/stores/workflows/utils.test.ts](apps/sim/stores/workflows/utils.test.ts)
- [apps/sim/stores/workflows/utils.ts](apps/sim/stores/workflows/utils.ts)
- [apps/sim/stores/workflows/workflow/store.test.ts](apps/sim/stores/workflows/workflow/store.test.ts)
- [apps/sim/stores/workflows/workflow/store.ts](apps/sim/stores/workflows/workflow/store.ts)
- [apps/sim/stores/workflows/workflow/types.ts](apps/sim/stores/workflows/workflow/types.ts)
- [apps/sim/stores/workflows/workflow/utils.test.ts](apps/sim/stores/workflows/workflow/utils.test.ts)
- [apps/sim/stores/workflows/workflow/utils.ts](apps/sim/stores/workflows/workflow/utils.ts)

</details>



Workflows are the core building blocks of Sim Studio, representing directed acyclic graphs (DAGs) of interconnected blocks that define AI agent behaviors and automation logic. A workflow consists of blocks (individual processing units), edges (connections between blocks), and optional subflows (loop/parallel containers for complex control flow). This page provides a high-level overview of workflow architecture, state management, visual editing, collaboration, execution, and persistence.

Each subsection below introduces a major aspect of workflows, linking to detailed child pages for complete technical coverage. Together, these components enable creation, editing, execution, and management of sophisticated AI workflows.

---

## Workflow Data Structure

A workflow is represented by the `WorkflowState` interface which defines the complete graph for a workflow (`[apps/sim/stores/workflows/workflow/types.ts:26-33]()`). It contains blocks, edges, loops, parallels, and tracking metadata (`[apps/sim/stores/workflows/workflow/types.ts:35-57]()`).

Title: Workflow Data Model Architecture
```mermaid
graph TB
    subgraph "DataModel"
        WS["WorkflowState"] --> Blocks["blocks: Record<string, BlockState>"]
        WS --> Edges["edges: Edge[]"]
        WS --> Loops["loops: Record<string, Loop>"]
        WS --> Parallels["parallels: Record<string, Parallel>"]
        WS --> LastSaved["lastSaved: number"]

        BS["BlockState"] --> BSId["id: string"]
        BS --> BSType["type: string"]
        BS --> BSName["name: string"]
        BS --> BSPos["position: { x: number, y: number }"]
        BS --> BSSub["subBlocks: Record<string, SubBlockState>"]
        BS --> BSOut["outputs: Record<string, any>"]
        BS --> BSEn["enabled: boolean"]
        BS --> BSData["data: BlockData"]
        BS --> BSLock["locked: boolean"]

        BD["BlockData"] --> BDParent["parentId?: string"]
        BD --> BDExtent["extent?: 'parent'"]
    end
```

For comprehensive details on core concepts, blocks, edges, triggers, variables, serialization, and execution flow, see [Workflow Fundamentals](#3.1).

Sources: [apps/sim/stores/workflows/workflow/types.ts:26-57]()

---

## State Management Architecture

Workflow state is managed using a layered multi-store approach built on Zustand for performance and modularity:

Title: Zustand Multi-Store Architecture for Workflows
```mermaid
graph TB
    subgraph "RegistryLayer"
        Registry["useWorkflowRegistry"] -->|registry/store.ts| WorkflowRegistryType["WorkflowRegistry"]
    end

    subgraph "WorkflowLayer"
        WStore["useWorkflowStore"] -->|workflow/store.ts| WorkflowStoreType["WorkflowStore"]
    end

    subgraph "SubBlockLayer"
        SubStore["useSubBlockStore"] -->|subblock/store.ts| SubBlockStoreType["SubBlockStore"]
    end

    subgraph "VariableLayer"
        VarStore["useVariablesStore"] -->|variables/store.ts| VariableStoreType["VariablesStore"]
    end

    Registry -.-> WStore
    WStore -.-> SubStore
    Registry -.-> VarStore
```

- **WorkflowRegistry** (`useWorkflowRegistry`): Manages metadata, current active workflow ID, loading/hydration states, and coordinates state lifecycle events such as switching workspaces or workflows (`[apps/sim/stores/workflows/registry/store.ts:48-77]()`).
- **WorkflowStore** (`useWorkflowStore`): Maintains the central graph including blocks, edges, loops, and parallels (`[apps/sim/stores/workflows/workflow/store.ts:49-127]()`).
- **SubBlockStore**: Stores parameter values and UI state per block sub-block inputs (`[apps/sim/stores/workflows/subblock/store.ts:1-20]()`).
- **VariablesStore**: Tracks global variables scoped across workflows.

For details on workflow state persistence, snapshots, migrations, and version management, see [State Persistence](#3.7).

Sources: [apps/sim/stores/workflows/registry/store.ts:48-77](), [apps/sim/stores/workflows/workflow/store.ts:49-127]()

---

## Workflow Canvas & Editor

The visual workspace for workflow creation and editing is implemented using ReactFlow. The primary UI for workflows is the `Workflow` component (`apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx`), which renders the workflow graph as nodes and edges (`[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:1-168]()`). Custom node types correspond to workflow blocks, rendered by the `WorkflowBlock` component (`[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:1-50]()`).

Title: ReactFlow Canvas Integration
```mermaid
graph TB
    subgraph "CanvasLayer"
        WorkflowComponent["Workflow (workflow.tsx)"] --> ReactFlowInstance["ReactFlow"]
        ReactFlowInstance --> WorkflowBlockComp["WorkflowBlock (workflow-block.tsx)"]
    end

    subgraph "StateAndManagement"
        WorkflowStoreRef["useWorkflowStore"] --> WorkflowComponent
        SubBlockStoreRef["useSubBlockStore"] --> WorkflowBlockComp
    end
```

For complete documentation on the ReactFlow-based canvas, block manipulation, drag-and-drop, and visual editing, see [Workflow Canvas & Editor](#3.2).

Sources: [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:1-168](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:1-50]()

---

## Collaborative Editing System

Sim Studio enables real-time collaborative editing of workflows across multiple users through a sophisticated operation queue and socket communication system. Local workflow modifications are recorded as discrete operations, enqueued in the operation queue managed by `useOperationQueueStore`, and emitted via Socket.io (`[apps/sim/stores/operation-queue/store.ts:1-40]()`). The collaborative hook `useCollaborativeWorkflow` handles remote events and conflict resolution (`[apps/sim/hooks/use-collaborative-workflow.ts:62-162]()`).

Title: Collaborative Operation Queue Flow
```mermaid
graph LR
    LocalUI["Local UI Action"] --> Queue["Operation Queue (useOperationQueueStore)"]
    Queue --> SocketEmit["Socket.io Emit"]
    SocketEmit --> SocketServer["Socket.io Server"]
    SocketServer --> RemoteBroadcast["Remote Broadcast"]
    RemoteBroadcast --> CollaborativeHook["useCollaborativeWorkflow"]
    CollaborativeHook --> LocalWorkflowStore["WorkflowStore"]
```

For details on real-time multi-user editing, operation queues, optimistic updates, and conflict resolution, see [Collaborative Editing](#3.3).

Sources: [apps/sim/hooks/use-collaborative-workflow.ts:62-162](), [apps/sim/stores/operation-queue/store.ts:1-40]()

---

## Workflow Execution Engine

The execution engine orchestrates running block logic in the DAG, managing dependency resolution, retries, and lifecycle events. The core function `executeWorkflowCore` traverses and executes the workflow graph (`[apps/sim/lib/workflows/executor/execution-core.ts:1-100]()`), delegating to `BlockExecutor` (`[apps/sim/executor/execution/block-executor.ts:107-123]()`). The orchestrator class is `DAGExecutor`, re-exported as `Executor` (`[apps/sim/executor/index.ts:6-6]()`), working with handlers implementing `BlockHandler` (`[apps/sim/executor/types.ts:46-53]()`).

Title: Execution Engine Architecture
```mermaid
graph TD
    A[Workflow Execution Request] --> B{executeWorkflowCore}
    B --> C[DAGExecutor]
    C --> D[BlockExecutor]
    D --> E[Block Handlers]
    E --> F[Block Output]
    F --> C
    C --> G[Execution Result]

    subgraph "Code Entities"
        B -- "lib/workflows/executor/execution-core.ts" --> B_code[executeWorkflowCore]
        C -- "executor/execution/executor.ts" --> C_code[DAGExecutor]
        D -- "executor/execution/block-executor.ts" --> D_code[BlockExecutor]
        E -- "executor/types.ts" --> E_code[BlockHandler]
    end
```

For deep dives into DAGExecutor, BlockExecutor, execution context, and lifecycle, see [Workflow Execution Engine](#3.4).

Sources: [apps/sim/lib/workflows/executor/execution-core.ts:1-100](), [apps/sim/executor/execution/block-executor.ts:107-123](), [apps/sim/executor/index.ts:6-6](), [apps/sim/executor/types.ts:46-53]()

---

## Natural Language to Core Code Entities Mapping

To bridge concepts with key codebase entities, here is a mapping of common workflow terms to their technical implementations:

Title: Conceptual to Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Workflow["Workflow"]
        NL_Block["Block"]
        NL_Edge["Edge"]
        NL_Execution["Execution Engine"]
        NL_Collab["Collaborative Editing"]
    end

    subgraph "CodeEntitySpace"
        Code_WorkflowStore["useWorkflowStore (workflow/store.ts)"]
        Code_WorkflowBlock["WorkflowBlock (workflow-block.tsx)"]
        Code_Edges["WorkflowStore.edges (workflow/store.ts)"]
        Code_ExecutionCore["executeWorkflowCore (execution-core.ts)"]
        Code_CollabHook["useCollaborativeWorkflow (use-collaborative-workflow.ts)"]
    end

    NL_Workflow --> Code_WorkflowStore
    NL_Block --> Code_WorkflowBlock
    NL_Edge --> Code_Edges
    NL_Execution --> Code_ExecutionCore
    NL_Collab --> Code_CollabHook
```

Sources: [apps/sim/stores/workflows/workflow/store.ts:40-47](), [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:1-30](), [apps/sim/lib/workflows/executor/execution-core.ts:1-50](), [apps/sim/hooks/use-collaborative-workflow.ts:62-100]()

---

## Subsystem Child Pages

For complete technical coverage of each major workflow subsystem, explore the following child pages:

- [Workflow Fundamentals](#3.1) — Core concepts: blocks, edges, triggers, variables, serialization, and execution flow.
- [Workflow Canvas & Editor](#3.2) — Documenting the ReactFlow-based canvas, block manipulation, drag-and-drop, and visual editing.
- [Collaborative Editing](#3.3) — Real-time multi-user editing, operation queues, optimistic updates, and conflict resolution.
- [Workflow Execution Engine](#3.4) — Deep dive into DAGExecutor, BlockExecutor, execution context, and lifecycle.
- [Loop & Parallel Execution](#3.5) — Document loop types and parallel execution orchestrators.
- [Workflow Triggers](#3.6) — Explain trigger types: Start, Webhook, Schedule, pollers, and provider-specific triggers.
- [State Persistence](#3.7) — Workflow state storage, snapshots, migrations, and version management.
- [Deployment & Versioning](#3.8) — Workflow deployment process, versioning strategy, change detection, and draft vs deployed states.
- [Execution Logging & Terminal](#3.9) — Execution logs, terminal console, trace spans, and error handling.
- [Import & Export](#3.10) — Workflow import/export formats, sanitization, folder structure preservation, and workspace migration.
- [Background Execution & Job Queue](#3.11) — Trigger.dev integration and background jobs for webhooks, schedules, and cleanup.
- [Run-from-Block Debugging](#3.12) — Partial re-execution, dirty set computation, and cached output reuse.
- [Nested Workflow Execution](#3.13) — Child workflow execution, call chain validation, depth limits, and trace span aggregation.
- [Human-in-the-Loop & Paused Executions](#3.14) — Pause/resume system, resume queue, contextId-based pause points, and form-based input collection.

Sources:
- [apps/sim/stores/workflows/workflow/types.ts:26-57]()
- [apps/sim/stores/workflows/registry/store.ts:48-77]()
- [apps/sim/stores/workflows/workflow/store.ts:49-127]()
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:1-168]()
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:1-50]()
- [apps/sim/hooks/use-collaborative-workflow.ts:62-162]()
- [apps/sim/stores/operation-queue/store.ts:1-40]()
- [apps/sim/lib/workflows/executor/execution-core.ts:1-100]()
- [apps/sim/executor/execution/block-executor.ts:107-123]()
- [apps/sim/executor/index.ts:6-6]()
- [apps/sim/executor/types.ts:46-53]()

---

