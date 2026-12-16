<!-- source: DeepWiki mcp.deepwiki.com · repo temporalio/temporal · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/persistence/v1/executions.pb.go](api/persistence/v1/executions.pb.go)
- [chasm/context.go](chasm/context.go)
- [chasm/context_mock.go](chasm/context_mock.go)
- [chasm/field.go](chasm/field.go)
- [chasm/field_internal.go](chasm/field_internal.go)
- [chasm/field_test.go](chasm/field_test.go)
- [chasm/field_type.go](chasm/field_type.go)
- [chasm/fields_iterator.go](chasm/fields_iterator.go)
- [chasm/fields_iterator_test.go](chasm/fields_iterator_test.go)
- [chasm/lib/activity/library.go](chasm/lib/activity/library.go)
- [chasm/lib/workflow/library.go](chasm/lib/workflow/library.go)
- [chasm/lib/workflow/workflow_test.go](chasm/lib/workflow/workflow_test.go)
- [chasm/library_core.go](chasm/library_core.go)
- [chasm/test_component_test.go](chasm/test_component_test.go)
- [chasm/test_library_test.go](chasm/test_library_test.go)
- [chasm/tree.go](chasm/tree.go)
- [chasm/tree_test.go](chasm/tree_test.go)
- [common/constants.go](common/constants.go)
- [proto/internal/temporal/server/api/persistence/v1/executions.proto](proto/internal/temporal/server/api/persistence/v1/executions.proto)
- [service/history/api/describeworkflow/api.go](service/history/api/describeworkflow/api.go)
- [service/history/interfaces/chasm_tree.go](service/history/interfaces/chasm_tree.go)
- [service/history/interfaces/chasm_tree_mock.go](service/history/interfaces/chasm_tree_mock.go)
- [service/history/interfaces/mutable_state.go](service/history/interfaces/mutable_state.go)
- [service/history/interfaces/mutable_state_mock.go](service/history/interfaces/mutable_state_mock.go)
- [service/history/workflow/mutable_state_impl.go](service/history/workflow/mutable_state_impl.go)
- [service/history/workflow/mutable_state_impl_test.go](service/history/workflow/mutable_state_impl_test.go)
- [service/history/workflow/mutable_state_rebuilder.go](service/history/workflow/mutable_state_rebuilder.go)
- [service/history/workflow/mutable_state_rebuilder_test.go](service/history/workflow/mutable_state_rebuilder_test.go)
- [service/history/workflow/noop_chasm_tree.go](service/history/workflow/noop_chasm_tree.go)
- [service/history/workflow/task_generator.go](service/history/workflow/task_generator.go)
- [service/history/workflow/task_generator_mock.go](service/history/workflow/task_generator_mock.go)
- [service/history/workflow/task_generator_test.go](service/history/workflow/task_generator_test.go)
- [service/history/workflow/task_refresher.go](service/history/workflow/task_refresher.go)
- [service/history/workflow/task_refresher_test.go](service/history/workflow/task_refresher_test.go)
- [service/history/workflow/workflow_task_state_machine.go](service/history/workflow/workflow_task_state_machine.go)

</details>





This glossary defines codebase-specific terms, abbreviations, and domain concepts essential for navigating the Temporal server repository. It maps high-level architectural concepts to their specific implementation points in the Go source code.

## Core Domain Concepts

### Namespace
A logical isolation unit within a Temporal cluster. All workflows, activities, and task queues exist within a namespace.
*   **Implementation**: Represented by the `Namespace` struct which contains metadata like ID, name, and replication state. [common/namespace/namespace.go:42-88]()
*   **Registry**: The `Registry` interface provides methods to look up namespaces by name or ID and manages the lifecycle of namespace data. [common/namespace/registry.go:37-53]()

### Workflow Execution
A durable, reliable execution of a workflow definition. It is uniquely identified by a `Namespace`, `WorkflowID`, and `RunID`.
*   **State**: Managed via `MutableStateImpl`, which tracks the current progress, pending tasks, and history events. [service/history/workflow/mutable_state_impl.go:131-141]()
*   **Consistency**: Workflow state transitions are protected by a shard-level lock (`rwLock`) and versioning. [service/history/shard/context_impl.go:135-141]()

### Shard
A partition of the workflow execution space. The History service uses shards to scale; each shard is responsible for a subset of workflow executions based on their `WorkflowID`.
*   **Context**: `ContextImpl` manages the lifecycle of a shard, including ownership, range ID renewal, and the state machine registry. [service/history/shard/context_impl.go:86-159]()
*   **Controller**: `ControllerImpl` handles the acquisition and distribution of shards across history service nodes via membership monitoring. [service/history/shard/controller_impl.go:50-100]()

**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [service/history/shard/context_impl.go:86-159](), [common/namespace/namespace.go:42-88](), [service/history/shard/controller_impl.go:50-100]()

---

## Codebase-Specific Jargon

### HSM (Hierarchical State Machine)
A framework within the History service used to model complex, nested states of workflow components (e.g., Activities, Nexus Operations) within the `MutableState`.
*   **Registry**: Defines the available state machine types and their transition logic. [service/history/hsm/registry.go:25-50]()
*   **Node**: The basic building block of the hierarchy, representing a specific component in the state tree. [service/history/hsm/node.go:30-60]()

### CHASM
A newer component system built on top of HSM to simplify the implementation of long-running operations like Nexus tasks and internal system workflows. It provides a more structured way to define "pure" in-memory tasks.
*   **Registry**: Maps CHASM component types to their logic within a shard. [service/history/shard/context_impl.go:154-156]()
*   **Node**: The in-memory representation of a persisted CHASM node, managing its value, state, and children. [chasm/tree.go:88-140]()
*   **Task Types**: Specific task categories defined for the CHASM scheduler, such as `ChasmTaskTypeTagName`. [common/metrics/metric_defs.go:35-35]()

### NDC (Next Generation Disaster Recovery)
Refers to the multi-cluster replication system that allows workflow state to be synchronized across geographically distributed Temporal clusters using an event-sourcing model.
*   **Replicator**: `HistoryReplicator` handles the application of replicated history events from remote clusters. [service/history/replication/history_replicator.go:40-80]()
*   **Conflict Resolution**: Uses `WorkflowResetter` to handle branch forking when divergent histories are detected. [service/history/replication/workflow_resetter.go:30-60]()

**Sources**: [service/history/shard/context_impl.go:154-156](), [common/metrics/metric_defs.go:35-35](), [service/history/hsm/registry.go:25-50](), [chasm/tree.go:88-140]()

---

## Service Architecture Entities

### Frontend Service
The gateway for all incoming gRPC requests (from SDKs and CLI).
*   **Workflow Handler**: `WorkflowHandler` implements the primary `WorkflowService` gRPC interface, validating and routing requests. [service/frontend/workflow_handler.go:121-162]()
*   **Config**: Dynamic configuration for rate limits, quotas, and visibility settings. [service/frontend/service.go:35-120]()

### History Service
The stateful heart of the system that manages workflow transitions and persists history.
*   **Engine**: `historyi.Engine` is the interface for processing workflow tasks and events within a shard. [service/history/interfaces/interfaces.go:100-150]()
*   **Handler**: The top-level `Handler` routes RPC calls to the correct shard engine based on the `WorkflowID`. [service/history/handler.go:45-90]()

### Matching Service
Responsible for hosting Task Queues and matching pollers (Workers) to pending tasks.
*   **Matching Engine**: `matchingEngineImpl` manages the lifecycle of task queue partitions and handles poll requests. [service/matching/matching_engine.go:143-170]()
*   **Task Queue Partition Manager**: Manages the hierarchy of partitions for a specific task queue. [service/matching/task_queue_partition_manager.go:30-60]()

### Worker Service
Internal Temporal service that runs system workflows and background maintenance tasks.
*   **Service Class**: Hosts the `scanner`, `replicator`, and `archiver` components. [service/worker/service.go:45-77]()

**Sources**: [service/frontend/service.go:35-120](), [service/history/handler.go:45-90](), [service/matching/matching_engine.go:143-170](), [service/worker/service.go:45-77](), [service/frontend/workflow_handler.go:121-162]()

---

## Data Flow Diagrams

### From RPC to Shard Engine
This diagram bridges the "Natural Language Space" (an RPC call) to the "Code Entity Space" (Shard Engine logic).

```mermaid
graph TD
    subgraph "Frontend Service (service/frontend/workflow_handler.go)"
        A["gRPC: StartWorkflowExecution"] --> B["WorkflowHandler.StartWorkflowExecution"]
    end

    subgraph "History Service (service/history/service.go)"
        B --> C["history.Handler.StartWorkflowExecution"]
        C --> D["shard.ControllerImpl.GetShard(workflowID)"]
        D --> E["shard.ContextImpl.GetEngine()"]
        E --> F["historyEngineImpl.StartWorkflowExecution"]
    end

    subgraph "Persistence (service/history/workflow/mutable_state_impl.go)"
        F --> G["persistence.ExecutionManager.CreateWorkflowExecution"]
        G --> H["workflow.MutableStateImpl.FlushBufferedEvents"]
    end
```
**Sources**: [service/frontend/workflow_handler.go:121-162](), [service/history/service.go:73-75](), [service/history/shard/context_impl.go:102-102](), [service/history/workflow/mutable_state_impl.go:131-135](), [service/history/shard/controller_impl.go:50-100]()

### Task Generation and Refresh
This diagram illustrates the process of generating and refreshing tasks within the `MutableState`.

```mermaid
graph TD
    subgraph "History Service (service/history/workflow)"
        A[("MutableStateImpl.CloseTransactionAsSnapshot")] --> B["TaskGenerator.GenerateWorkflowStartTasks"]
        A --> C["TaskGenerator.GenerateWorkflowCloseTasks"]
        A --> D["TaskGenerator.GenerateActivityTasks"]
        A --> E["TaskGenerator.GenerateUserTimerTasks"]
        A --> F["TaskGenerator.GenerateDirtySubStateMachineTasks"]

        B --> G["tasks.WorkflowExecutionTimeoutTask"]
        C --> H["tasks.CloseExecutionVisibilityTask"]
        C --> I["tasks.ArchiveExecutionTask"]
        D --> J["tasks.ActivityTask"]
        E --> K["tasks.UserTimerTask"]
        F --> L["tasks.ChasmTask"]

        M["TaskRefresher.Refresh"] --> N["TaskGenerator.GenerateDeleteHistoryEventTask"]
        N --> O["tasks.DeleteHistoryEventTask"]
    end
```
**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [service/history/workflow/task_generator.go:34-98](), [service/history/workflow/task_refresher.go:20-43]()

---

## Abbreviations Table

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **MS** | Mutable State | The in-memory representation of a workflow's current state. | `MutableStateImpl` [service/history/workflow/mutable_state_impl.go:131]() |
| **TQ** | Task Queue | A queue where tasks are stored until picked up by a worker. | `TaskQueueManager` [service/matching/matching_engine.go:166]() |
| **DC** | Dynamic Config | System for updating server configuration without restart. | `dynamicconfig.Collection` [common/dynamicconfig/constants.go:19]() |
| **WFT** | Workflow Task | A task for the worker to execute workflow logic. | `WorkflowTaskStateMachine` [service/history/workflow/workflow_task_state_machine.go:40]() |
| **AT** | Activity Task | A task for the worker to execute an activity. | `ActivityInfo` [service/history/workflow/mutable_state_impl.go:132]() |
| **SA** | Search Attribute | Key-value pairs used for filtering and searching workflows. | `searchattribute.Provider` [service/history/shard/context_impl.go:112]() |
| **LWT** | Lightweight Transaction | Persistence requests that use conditional updates (e.g., in Cassandra). | `ioSemaphore` [service/history/shard/context_impl.go:129]() |
| **SAA** | Standalone Activity | An activity executed outside the context of a workflow run. | `activity.FrontendHandler` [service/frontend/workflow_handler.go:116]()

**Sources**: [service/history/workflow/mutable_state_impl.go:131-141](), [common/dynamicconfig/constants.go:19-23](), [service/history/shard/context_impl.go:110-129](), [service/frontend/workflow_handler.go:116-124](), [service/history/workflow/workflow_task_state_machine.go:40-43]()