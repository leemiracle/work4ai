<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [build.gradle](build.gradle)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java](core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java)
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java](core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java)
- [core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java](core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java)
- [core/src/main/java/com/netflix/conductor/core/utils/Utils.java](core/src/main/java/com/netflix/conductor/core/utils/Utils.java)
- [core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java](core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java](core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java)
- [core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java](core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java](core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java](core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java)
- [dependencies.gradle](dependencies.gradle)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



## Purpose and Scope

This document describes the high-level architecture of Conductor, a microservices orchestration engine. It covers the layered structure of the system, core components responsible for workflow execution, data persistence strategies, and integration points. For detailed information about specific subsystems, see:
- Module organization and Gradle build structure: [Module Structure and Dependencies](#2.1)
- Workflow decision-making and task scheduling: [Workflow Execution Engine](#2.2)  
- Task polling and data access patterns: [Execution Service and Data Access](#2.3)
- Workflow and task definition management: [Metadata Management](#2.4)

---

## Layered Architecture

Conductor follows a layered architecture pattern with clear separation between the API surface, core orchestration logic, data access, and storage backends. The system is designed for pluggability, allowing operators to choose different persistence and indexing implementations without changing application code.

### System Layers

```mermaid
graph TB
    subgraph "API Layer - Port 8080"
        RestAPI["conductor-rest<br/>MetadataResource<br/>WorkflowResource<br/>TaskResource"]
        GrpcAPI["conductor-grpc-server<br/>WorkflowServiceImpl<br/>TaskServiceImpl"]
    end
    
    subgraph "Service Layer"
        ExecService["ExecutionService<br/>core/service/ExecutionService.java<br/>poll(), updateTask()"]
        MetaService["MetadataService<br/>core/service/MetadataService.java<br/>registerWorkflowDef()"]
    end
    
    subgraph "Core Orchestration Engine - conductor-core"
        WorkflowExec["WorkflowExecutor<br/>core/execution/WorkflowExecutorOps.java<br/>decide(), scheduleTask()"]
        DeciderSvc["DeciderService<br/>core/execution/DeciderService.java<br/>decide(), getNextTask()"]
        SystemTaskReg["SystemTaskRegistry<br/>HTTP, SubWorkflow, DoWhile"]
        Sweeper["WorkflowSweeper<br/>core/reconciliation/WorkflowSweeper.java"]
        SystemTaskWorkerCoord["SystemTaskWorkerCoordinator<br/>core/execution/tasks/SystemTaskWorkerCoordinator.java"]
    end
    
    subgraph "Data Access Facade"
        DAOFacade["ExecutionDAOFacade<br/>core/dal/ExecutionDAOFacade.java<br/>Dual-write coordinator"]
    end
    
    subgraph "DAO Interfaces - conductor-core"
        ExecDAO["ExecutionDAO<br/>dao/ExecutionDAO.java"]
        MetaDAO["MetadataDAO<br/>dao/MetadataDAO.java"]
        QueueDAO["QueueDAO<br/>dao/QueueDAO.java"]
        IndexDAO["IndexDAO<br/>dao/IndexDAO.java"]
    end
    
    subgraph "Persistence Implementations"
        RedisImpl["conductor-redis-persistence<br/>RedisExecutionDAO"]
        PostgresImpl["conductor-postgres-persistence<br/>PostgresExecutionDAO"]
        MySQLImpl["conductor-mysql-persistence<br/>MySQLExecutionDAO"]
        SQLiteImpl["conductor-sqlite-persistence<br/>SQLiteExecutionDAO"]
    end
    
    subgraph "Indexing Implementations - Build-time Selection"
        ES7["conductor-es7-persistence<br/>ES7PersistenceModule"]
        ES8["conductor-es8-persistence<br/>ES8PersistenceModule"]
        OS["conductor-os-persistence<br/>OSPersistenceModule"]
    end
    
    RestAPI --> ExecService
    RestAPI --> MetaService
    GrpcAPI --> ExecService
    
    ExecService --> WorkflowExec
    ExecService --> DAOFacade
    MetaService --> MetaDAO
    
    WorkflowExec --> DeciderSvc
    WorkflowExec --> DAOFacade
    WorkflowExec --> SystemTaskReg
    Sweeper --> WorkflowExec
    SystemTaskWorkerCoord --> WorkflowExec
    
    DAOFacade --> ExecDAO
    DAOFacade --> IndexDAO
    
    ExecDAO --> RedisImpl
    ExecDAO --> PostgresImpl
    ExecDAO --> MySQLImpl
    ExecDAO --> SQLiteImpl
    
    IndexDAO --> ES7
    IndexDAO --> ES8
    IndexDAO --> OS
    
    style WorkflowExec fill:#e1e1e1
    style DeciderSvc fill:#e1e1e1
    style DAOFacade fill:#d1d1d1
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70](), [server/build.gradle:18-82](), [server/src/main/resources/application.properties:16-20]()

---

## Core Orchestration Components

The orchestration engine consists of components that work together to execute workflows and reconcile state:

| Component | Location | Primary Responsibilities |
|-----------|----------|-------------------------|
| `WorkflowExecutor` | [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:66-125]() | Lifecycle management, task scheduling, state transitions. |
| `DeciderService` | `core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java` | State evaluation, next task determination, completion detection. |
| `WorkflowSweeper` | `core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java` | Background reconciliation, handling unacks, and triggering `decide()`. |
| `SystemTaskWorkerCoordinator` | [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70]() | Manages polling for async system tasks (HTTP, Kafka, etc.) based on execution namespace. |
| `ExecutionDAOFacade` | `core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java` | Coordinating dual-writes between operational DB and Indexing. |

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant API as REST/gRPC API
    participant WE as WorkflowExecutorOps
    participant DS as DeciderService
    participant DAO as ExecutionDAOFacade
    participant Queue as QueueDAO
    
    API->>WE: startWorkflow(input)
    WE->>DAO: createWorkflow(WorkflowModel)
    WE->>WE: decide(workflowId)
    WE->>DS: decide(workflowModel)
    
    DS-->>WE: DeciderOutcome (tasksToBeScheduled)
    
    WE->>DAO: createTasks(tasks)
    
    alt System Task
        WE->>WE: executeSystemTask()
    else User Task
        WE->>Queue: push(taskId, queueName)
    end
    
    Note over API,Queue: Task Execution Phase
    
    API->>WE: updateTask(taskResult)
    WE->>DAO: updateTask(TaskModel)
    WE->>WE: decide(workflowId)
    
    DS-->>WE: isComplete=true
    WE->>DAO: updateWorkflow(COMPLETED)
    WE->>Queue: remove(DECIDER_QUEUE, workflowId)
```

The `WorkflowExecutorOps` acts as the coordinator, invoking `DeciderService.decide()` after every state change. System tasks are managed by internal workers coordinated by `SystemTaskWorkerCoordinator` which initializes polling for async tasks upon `ApplicationReadyEvent` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:54-63]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:54-63](), [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java:109-126]()

---

## Data Access Layer

Conductor uses a DAO (Data Access Object) pattern with a facade that coordinates writes to both operational storage and search indexes.

### DAO Interface Hierarchy

| DAO Interface | Location | Purpose |
|---------------|----------|---------|
| `ExecutionDAO` | [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23-216]() | CRUD operations for workflows and tasks. |
| `QueueDAO` | [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:23-100]() | Internal queueing for the decider and workers. |
| `IndexDAO` | [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-250]() | Search indexing and query operations. |
| `MetadataDAO` | `core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java` | Storage for workflow and task definitions. |

**Sources:** [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23-216](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:23-100](), [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-250]()

---

## Pluggable Storage and Indexing

Conductor supports multiple backends through Gradle module composition and Spring properties.

### Indexing Backend Selection
At build time, the indexing backend is selected via the `indexingBackend` property [server/build.gradle:51-64](). This prevents Lucene version conflicts between Elasticsearch and OpenSearch.

```gradle
def indexingBackend = project.findProperty('indexingBackend') ?: 'elasticsearch'

if (indexingBackend == 'opensearch3' || indexingBackend == 'os3') {
    implementation project(':conductor-os-persistence-v3')
} else if (indexingBackend == 'elasticsearch8' || indexingBackend == 'es8') {
    implementation project(':conductor-es8-persistence')
}
```

### Persistence Backends
Available persistence modules include Redis, Cassandra, Postgres, MySQL, and SQLite [server/build.gradle:43-48](). Default configuration uses SQLite for rapid local development [server/src/main/resources/application.properties:16-19]().

**Sources:** [server/build.gradle:43-64](), [server/src/main/resources/application.properties:16-19](), [settings.gradle:52-60]()

---

## Module Organization

The codebase is organized into functional modules to separate the engine from persistence, transport, and AI capabilities.

```mermaid
graph TB
    subgraph "Foundation"
        Common["conductor-common<br/>Models & JSON"]
        Annotations["conductor-annotations"]
    end
    
    subgraph "Core Logic"
        Core["conductor-core<br/>Engine Logic"]
        AI["conductor-ai<br/>LLM Integration"]
        AgentSpan["conductor-agentspan<br/>Embedded Agent Runtime"]
    end
    
    subgraph "Transport"
        Rest["conductor-rest"]
        Grpc["conductor-grpc-server"]
    end
    
    subgraph "Persistence"
        Relational["conductor-postgres-persistence<br/>conductor-mysql-persistence<br/>conductor-sqlite-persistence"]
        NoSQL["conductor-redis-persistence<br/>conductor-cassandra-persistence"]
    end
    
    Common --> Annotations
    Core --> Common
    AI --> Core
    AgentSpan --> AI
    Rest --> Core
    Grpc --> Core
    Relational --> Core
    NoSQL --> Core
    
    Server["conductor-server"] --> Rest
    Server --> Grpc
    Server --> Relational
    Server --> NoSQL
    Server --> AI
    Server --> AgentSpan
```

**Sources:** [settings.gradle:14-80](), [server/build.gradle:19-25](), [build.gradle:172-178]()

---

## Communication Protocols

Conductor supports multi-protocol interaction for both administration and worker execution:

1.  **REST API**: The primary interface for UI and management, using JSON serialization [server/build.gradle:92]().
2.  **gRPC**: Optimized for high-throughput worker communication using Protocol Buffers [grpc/build.gradle:33-36]().
3.  **Events**: Integration with external message brokers like AMQP, Kafka, and NATS for event-driven triggers [server/build.gradle:28-32]().

**Sources:** [grpc/build.gradle:48-76](), [server/build.gradle:28-32](), [server/build.gradle:92]()

---

