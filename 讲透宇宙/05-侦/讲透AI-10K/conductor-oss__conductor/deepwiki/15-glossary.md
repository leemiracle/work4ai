<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java](core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java](core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java](core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java](core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java](core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java](core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [docs/design/2026-07-09-lock-contention-decider-requeue.md](docs/design/2026-07-09-lock-contention-decider-requeue.md)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy)

</details>



This glossary provides technical definitions and code pointers for terms, jargon, and domain concepts specific to the Conductor codebase. It is intended to help onboarding engineers navigate the relationships between system architecture and the underlying Java implementation.

## Core Domain Entities

### Workflow
A "Workflow" is a stateful execution of a directed acyclic graph (DAG) of tasks. In the code, it exists in two forms: the definition (`WorkflowDef`) and the runtime instance (`WorkflowModel`).

*   **WorkflowDef**: The blueprint containing the metadata, version, and the list of `WorkflowTask` objects to be executed. [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-55]()
*   **WorkflowModel**: The runtime state of a workflow execution, including its current status, input/output data, and the list of tasks executed so far. [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java]()
*   **WorkflowTask**: A specific step within a `WorkflowDef`. It defines the task type, input parameters, and control flow logic (e.g., optional, retry logic). [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-160]()

### Task
The fundamental unit of work. Tasks are either "System Tasks" (executed by the engine) or "Worker Tasks" (polled and executed by external clients).

*   **TaskDef**: The template for a task, defining its timeouts, retry counts, and rate limits. [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java]()
*   **TaskModel**: The runtime instance of a task within a workflow. It tracks `startTime`, `endTime`, `status`, and `pollCount`. [core/src/main/java/com/netflix/conductor/model/TaskModel.java]()
*   **Task Status**: Defined by the `Task.Status` enum, indicating if a task is `IN_PROGRESS`, `COMPLETED`, `FAILED`, `TIMED_OUT`, or `SKIPPED`. [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:36-73]()

### Natural Language to Code Entity Mapping: Workflow Lifecycle

The following diagram maps high-level workflow actions to the primary service methods and models that handle them.

**Diagram: "Workflow Lifecycle Mapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Workflow"]
        B["Decide Next Step"]
        C["Update Task Result"]
    end

    subgraph "Code Entity Space"
        A --> START["WorkflowExecutor.startWorkflow(StartWorkflowInput)"]
        B --> DECIDE["DeciderService.decide(WorkflowModel)"]
        C --> UPDATE["WorkflowExecutor.updateTask(TaskResult)"]
        
        START -.-> WM["WorkflowModel"]
        DECIDE -.-> DO["DeciderOutcome"]
        UPDATE -.-> TM["TaskModel"]
    end
```
**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:32-196](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]()

---

## Orchestration Components

### Decider Service
The "brain" of Conductor. It evaluates the current state of a workflow against its definition to determine the next set of tasks to schedule or whether the workflow should transition to a terminal state.

*   **Decide Logic**: The `decide` method iterates through the workflow's tasks, checks for timeouts, and uses `TaskMappers` to generate new `TaskModel` instances. [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-150]()
*   **DeciderOutcome**: A container object returned by the decider containing the list of tasks to be scheduled and tasks to be updated. [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:130-131]()

### Workflow Executor
The operational interface for managing workflow lifecycles. It handles the persistence of state changes and coordination between the `DeciderService` and the `ExecutionDAO`.

*   **Key Functions**: `restart`, `retry`, `terminateWorkflow`, and `pauseWorkflow`. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:59-159]()
*   **Task Updates**: The `updateTask` method is the entry point for worker results, which then triggers a new "decide" loop. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:77-77]()

### Task Mapper
A component responsible for taking a `WorkflowTask` definition and mapping it to one or more `TaskModel` instances based on the current execution context.

*   **Implementations**: Different mappers exist for `DECISION`, `SWITCH`, `FORK`, and `JOIN` tasks. [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java:172-174]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DAO** | Data Access Object. Interfaces for persisting metadata and execution state. | [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java]() |
| **ExecutionDAOFacade** | A facade that coordinates between the primary `ExecutionDAO` and the `IndexDAO` for dual-writes. | [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java]() |
| **External Payload Storage** | A mechanism to store large JSON inputs/outputs in S3/GCS instead of the primary DB to prevent performance degradation. | [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:58-58]() |
| **Indexing Backend** | The search engine (Elasticsearch or OpenSearch) used for workflow searching and historical analysis. | [docker/server/Dockerfile:15-15]() |
| **System Task** | A task executed internally by the Conductor server (e.g., HTTP, JSON_JQ, SUB_WORKFLOW). | [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java]() |
| **ProtoMapper** | Logic used to convert between internal Java POJOs and gRPC/Protocol Buffer messages. | [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:67-68]() |
| **Sweeper** | A background reconciliation process that identifies workflows that have stalled and re-queues them for evaluation. | [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:51-62]() |

---

## Agentic & AI Concepts

### AgentSpan
The embedded agent runtime in Conductor that allows defining autonomous agents that can think, act, and use tools.

*   **AgentConfig**: The configuration model for an agent, including its LLM provider, tools, and guardrails. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:18-20]()
*   **MCP (Model Context Protocol)**: A protocol used to discover and call tools (functions) from external servers. [README.md:92-107]()

### LLM Provider
A native integration with Large Language Model services (e.g., OpenAI, Anthropic, Gemini).

*   **OpenAI Implementation**: Handles chat completion requests and tool calling for OpenAI models. [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java]()

---

## Infrastructure and Build

### Build-time Backend Selection
Conductor allows selecting different persistence and indexing backends at build time using Gradle properties.

*   **Indexing Selection**: The `INDEXING_BACKEND` argument in the Dockerfile determines the search implementation included in the build. [docker/server/Dockerfile:15-15]()
*   **Docker Build**: Uses a multi-stage build to compile the Java server and the `ui-next` React application. [docker/server/Dockerfile:12-87]()

### Metrics and Monitoring
The system uses Micrometer for metrics collection, accessible via the `Monitors` class.

*   **Counters and Timers**: Used to track workflow execution time, task poll rates, and server errors. [core/src/main/java/com/netflix/conductor/metrics/Monitors.java]()

### Architecture to Code Entity Mapping: Persistence & Polling

This diagram shows how the `ExecutionService` interacts with the `QueueDAO` and `ExecutionDAOFacade` during the task polling lifecycle.

**Diagram: "Task Polling Data Flow"**
```mermaid
sequenceDiagram
    participant W as "Worker (SDK)"
    participant ES as "ExecutionService"
    participant Q as "QueueDAO"
    participant ED as "ExecutionDAOFacade"

    W->>ES: "poll(taskType, workerId)"
    ES->>Q: "pop(queueName, count, timeout)"
    Q-->>ES: "List<taskId>"
    loop For each taskId
        ES->>ED: "getTaskModel(taskId)"
        ED-->>ES: "TaskModel"
        ES->>ED: "exceedsInProgressLimit(taskModel)"
        Note over ES: "If limit exceeded, call queueDAO.postpone()"
    end
    ES-->>W: "List<Task>"
```
**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:94-158](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java]()

---

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](), [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](), [docker/server/Dockerfile](), [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java]()