<!-- source: DeepWiki mcp.deepwiki.com · repo kestra-io/kestra · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [cli/src/main/java/io/kestra/cli/services/FileChangedEventListener.java](cli/src/main/java/io/kestra/cli/services/FileChangedEventListener.java)
- [cli/src/main/java/io/kestra/cli/services/FlowFilesManager.java](cli/src/main/java/io/kestra/cli/services/FlowFilesManager.java)
- [cli/src/main/java/io/kestra/cli/services/LocalFlowFileWatcher.java](cli/src/main/java/io/kestra/cli/services/LocalFlowFileWatcher.java)
- [cli/src/test/java/io/kestra/cli/services/FileChangedEventListenerTest.java](cli/src/test/java/io/kestra/cli/services/FileChangedEventListenerTest.java)
- [cli/src/test/resources/application-file-watch.yml](cli/src/test/resources/application-file-watch.yml)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java](core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java)
- [core/src/main/java/io/kestra/core/models/QueryFilter.java](core/src/main/java/io/kestra/core/models/QueryFilter.java)
- [core/src/main/java/io/kestra/core/models/assets/AssetIdentifier.java](core/src/main/java/io/kestra/core/models/assets/AssetIdentifier.java)
- [core/src/main/java/io/kestra/core/models/assets/AssetsInOut.java](core/src/main/java/io/kestra/core/models/assets/AssetsInOut.java)
- [core/src/main/java/io/kestra/core/models/executions/LogEntry.java](core/src/main/java/io/kestra/core/models/executions/LogEntry.java)
- [core/src/main/java/io/kestra/core/repositories/ExecutionRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/ExecutionRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/FlowRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/FlowRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/TriggerRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/TriggerRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java](core/src/main/java/io/kestra/core/runners/DefaultRunContext.java)
- [core/src/main/java/io/kestra/core/runners/DisplayExpressionRenderer.java](core/src/main/java/io/kestra/core/runners/DisplayExpressionRenderer.java)
- [core/src/main/java/io/kestra/core/runners/RunContext.java](core/src/main/java/io/kestra/core/runners/RunContext.java)
- [core/src/main/java/io/kestra/core/runners/RunContextFactory.java](core/src/main/java/io/kestra/core/runners/RunContextFactory.java)
- [core/src/main/java/io/kestra/core/runners/RunContextInitializer.java](core/src/main/java/io/kestra/core/runners/RunContextInitializer.java)
- [core/src/main/java/io/kestra/core/runners/RunContextLogger.java](core/src/main/java/io/kestra/core/runners/RunContextLogger.java)
- [core/src/main/java/io/kestra/core/runners/RunVariables.java](core/src/main/java/io/kestra/core/runners/RunVariables.java)
- [core/src/main/java/io/kestra/core/runners/Secret.java](core/src/main/java/io/kestra/core/runners/Secret.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskData.java](core/src/main/java/io/kestra/core/runners/WorkerTaskData.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleEngineFactory.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleEngineFactory.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleLruCache.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleLruCache.java)
- [core/src/main/java/io/kestra/core/services/FlowService.java](core/src/main/java/io/kestra/core/services/FlowService.java)
- [core/src/main/java/io/kestra/core/utils/Logs.java](core/src/main/java/io/kestra/core/utils/Logs.java)
- [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java](core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java)
- [core/src/main/resources/logback/base.xml](core/src/main/resources/logback/base.xml)
- [core/src/test/java/io/kestra/core/models/QueryFilterTest.java](core/src/test/java/io/kestra/core/models/QueryFilterTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractFlowRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractFlowRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractMetricRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractMetricRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractTriggerRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractTriggerRepositoryTest.java)
- [core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java](core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextTest.java](core/src/test/java/io/kestra/core/runners/RunContextTest.java)
- [core/src/test/java/io/kestra/core/runners/RunVariablesTest.java](core/src/test/java/io/kestra/core/runners/RunVariablesTest.java)
- [core/src/test/java/io/kestra/core/services/FlowServiceTest.java](core/src/test/java/io/kestra/core/services/FlowServiceTest.java)
- [core/src/test/java/io/kestra/core/utils/LogsTest.java](core/src/test/java/io/kestra/core/utils/LogsTest.java)
- [core/src/test/java/io/kestra/core/validations/FlowValidationTest.java](core/src/test/java/io/kestra/core/validations/FlowValidationTest.java)
- [core/src/test/java/io/kestra/core/validations/InputTest.java](core/src/test/java/io/kestra/core/validations/InputTest.java)
- [executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java](executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2Repository.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2Repository.java)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepository.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepository.java)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepository.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepository.java)
- [jdbc/build.gradle](jdbc/build.gradle)
- [jdbc/src/main/java/io/kestra/jdbc/AbstractJdbcRepository.java](jdbc/src/main/java/io/kestra/jdbc/AbstractJdbcRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/JdbcFlowRepositoryService.java](jdbc/src/main/java/io/kestra/jdbc/repository/JdbcFlowRepositoryService.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepositoryTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcRepositoryTest.java)
- [platform/build.gradle](platform/build.gradle)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [ui/packages/slot-contracts/src/topology-details.ts](ui/packages/slot-contracts/src/topology-details.ts)
- [ui/src/translations/en.json](ui/src/translations/en.json)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/FlowControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/FlowControllerTest.java)

</details>



This page provides definitions and technical context for codebase-specific terms, jargon, and abbreviations used throughout the Kestra platform. It serves as a reference for onboarding engineers to understand how high-level orchestration concepts map to specific code entities and infrastructure components.

## Orchestration Concepts

The core entities that define and track work within Kestra.

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Flow** | The blueprint of a workflow, defined in YAML. Contains tasks, triggers, and error handlers. | `io.kestra.core.models.flows.Flow` [core/src/main/java/io/kestra/core/models/flows/Flow.java:48-48]() |
| **Execution** | A specific instance of a Flow running. Tracks the overall state, inputs, and outputs. | `io.kestra.core.models.executions.Execution` [core/src/main/java/io/kestra/core/models/executions/Execution.java:31-31]() |
| **TaskRun** | A specific instance of a Task within an Execution. Tracks task-level state, outputs, and metrics. | `io.kestra.core.models.executions.TaskRun` [core/src/main/java/io/kestra/core/models/executions/TaskRun.java:18-18]() |
| **Trigger** | A mechanism to start a Flow automatically based on events (Schedule, Webhook, Flow events). | `io.kestra.core.models.triggers.AbstractTrigger` [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java:25-25]() |
| **Namespace** | A logical grouping for Flows, acting as a folder hierarchy (e.g., `prod.marketing.data`). | `io.kestra.core.models.flows.Flow` [core/src/main/java/io/kestra/core/models/flows/Flow.java:182-182]() |
| **Tenant** | A top-level isolation boundary for multi-tenant deployments. | `io.kestra.core.runners.RunContext.FlowInfo` [core/src/main/java/io/kestra/core/runners/RunContext.java:181-181]() |

### Execution State Machine
Executions and TaskRuns transition through a defined set of states managed by the `State` class.
- **CREATED**: Initial state when an execution is initialized.
- **RUNNING**: The execution/task is currently being processed by a worker or executor.
- **SUCCESS**: Completed successfully. [core/src/test/java/io/kestra/core/runners/RunContextTest.java:153-154]()
- **FAILED**: Terminated with an error.
- **WARNING**: Completed but with non-critical errors.
- **KILLING/KILLED**: States for terminating active executions.

**Sources:** [core/src/main/java/io/kestra/core/models/flows/Flow.java](), [core/src/main/java/io/kestra/core/runners/RunContext.java](), [core/src/test/java/io/kestra/core/runners/RunContextTest.java](), [core/src/main/java/io/kestra/core/models/executions/Execution.java](), [core/src/main/java/io/kestra/core/models/executions/TaskRun.java](), [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java]()

---

## Infrastructure and Runtime

The components responsible for processing and coordinating work.

### Distributed Worker Architecture
Kestra uses a decoupled architecture where work is dispatched from the Controller to Workers.

Title: Execution Pipeline Flow
```mermaid
graph TD
    subgraph "Control Plane"
        Executor["io.kestra.core.runners.Executor"]
        Scheduler["io.kestra.core.runners.AbstractScheduler"]
        Controller["io.kestra.core.runners.WorkerJobDispatcher"]
    end

    subgraph "Data Plane (Workers)"
        Worker["io.kestra.worker.Worker"]
        JobExecutor["io.kestra.worker.WorkerJobExecutor"]
    end

    Executor -- "TaskToRun" --> Queue["io.kestra.core.queues.QueueInterface"]
    Queue -- "Dispatch" --> Controller
    Controller -- "gRPC/Queue" --> Worker
    Worker --> JobExecutor
    JobExecutor -- "WorkerTaskResult" --> Queue
    Queue -- "Update State" --> Executor
```

- **Executor**: The engine that handles flow state transitions and task sequencing.
- **Worker**: A stateless node that executes the actual tasks. [core/build.gradle:84-84]()
- **Scheduler**: Monitors triggers and initiates executions based on schedules or conditions. [core/build.gradle:85-85]()
- **Queue**: The messaging backbone (JDBC, Kafka, or RabbitMQ) used for inter-component communication. [webserver/build.gradle:64-64]()
- **gRPC Controller**: A service component (often `DefaultController`) that facilitates communication between Workers and the Executor in distributed modes.

**Sources:** [core/build.gradle](), [webserver/build.gradle]()

---

## Data and Templating Concepts

How data is stored, referenced, and manipulated during execution.

- **RunContext**: The primary object passed to tasks during execution. It provides access to variables, logs, storage, and the KV store. [core/src/main/java/io/kestra/core/runners/RunContext.java:25-25]()
- **Pebble**: The templating engine used to evaluate expressions (e.g., `{{ inputs.my_var }}`). [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java:56-56]()
- **KV Store**: A persistent Key-Value storage accessible within namespaces via the `KVStore` interface. [core/src/main/java/io/kestra/core/runners/RunContext.java:23-23]()
- **Namespace Files**: Files stored within Kestra's internal storage scoped to a namespace.
- **StorageInterface**: The abstraction for Kestra's internal storage (Local, S3, GCS, etc.). [core/src/main/java/io/kestra/core/storages/StorageInterface.java:12-12]()
- **VariableRenderer**: The service responsible for rendering Pebble templates using the current execution variables. [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java:56-56]()

### Variable Resolution
Title: RunContext Variable Mapping
```mermaid
classDiagram
    class RunContext {
        +getVariables() Map
        +render(String) String
        +renderTyped(String) Object
        +logger() Logger
        +storage() Storage
    }
    class DefaultRunContext {
        -VariableRenderer variableRenderer
        -MetricRegistry meterRegistry
        -KVStoreService kvStoreService
    }
    class RunVariables {
        +EXECUTION_CONTEXT_PATHS List
        +of(Task) Map
        +of(FlowInterface) Map
    }
    RunContext <|-- DefaultRunContext
    DefaultRunContext ..> RunVariables : "uses for initial map"
```

**Sources:** [core/src/main/java/io/kestra/core/runners/RunContext.java](), [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java](), [core/src/main/java/io/kestra/core/runners/RunVariables.java](), [core/src/main/java/io/kestra/core/storages/StorageInterface.java]()

---

## UI Patterns and Visualization

Terms encountered when working with the Vue.js frontend.

- **Topology**: The directed acyclic graph (DAG) visualization of a Flow's tasks. [ui/src/translations/en.json:150-150]()
- **Gantt**: A timeline view showing the duration and overlap of TaskRuns within an Execution. [ui/src/translations/en.json:84-84]()
- **KSFilter**: The standardized filtering system used across the UI for searching and refining lists. [ui/src/translations/en.json:179-186]()
- **DataTable**: The primary component for listing Flows, Executions, and Logs. [ui/src/translations/en.json:74-81]()
- **Pinia Store**: The state management library used in the frontend.

**Sources:** [ui/src/translations/en.json]()

---

## Build and Deployment Jargon

- **BOM (Bill of Materials)**: A Gradle project (`platform`) that manages dependency versions across all modules to ensure compatibility. [platform/build.gradle:6-12]()
- **Shadow JAR**: A "fat JAR" containing all dependencies, created using the `com.gradleup.shadow` plugin for standalone deployment. [build.gradle:19-19]()
- **JDBC Runner**: A deployment mode where Kestra uses a database (PostgreSQL, MySQL, H2) for persistence and task coordination instead of Kafka. [platform/build.gradle:117-119]()
- **Backfill**: The process of running a Flow for a historical time range, typically used with schedule triggers.
- **SLA (Service Level Agreement)**: Logic for monitoring and alerting on flow execution constraints (e.g., maximum duration). [core/src/main/java/io/kestra/core/models/flows/Flow.java:119-119]()
- **Worker Group**: A mechanism to route tasks to specific sets of workers based on their configuration.

**Sources:** [platform/build.gradle](), [build.gradle](), [core/src/main/java/io/kestra/core/models/flows/Flow.java]()