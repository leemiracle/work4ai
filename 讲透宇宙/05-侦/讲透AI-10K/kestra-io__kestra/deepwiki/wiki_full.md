# Page: Kestra Overview

# Kestra Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [docker-compose-ci.yml](docker-compose-ci.yml)
- [docker-compose-dind.yml](docker-compose-dind.yml)
- [docker-compose.yml](docker-compose.yml)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java](jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java)
- [platform/build.gradle](platform/build.gradle)
- [plugins/.gitkeep](plugins/.gitkeep)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [ui/src/translations/en.json](ui/src/translations/en.json)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)

</details>



**Purpose**: This document provides a high-level introduction to Kestra's architecture, covering the overall system design, key components, and how they interact to enable workflow orchestration. It explains the three-tier architecture (frontend, backend, data layer), the module structure, and deployment models.

**Scope**: This overview focuses on architectural patterns and system organization. For detailed information about specific subsystems, see:
- System Architecture details: [System Architecture](#1.1)
- Module structure and dependencies: [Module Structure](#1.2)
- Backend execution orchestration: [Backend Core](#2)
- Frontend application architecture: [Frontend Application](#3)
- Build and deployment processes: [Build and Deployment](#4)

---

## What is Kestra?

Kestra is an open-source, event-driven orchestration platform designed to coordinate and execute complex data pipelines and automation workflows. The system enables users to define flows (workflows) in YAML using a declarative interface, execute them with input parameters, monitor their progress in real-time, and manage execution history.

**Key Capabilities**:
- **Everything as Code**: Workflows are managed declaratively in YAML, supporting Git version control and CI/CD best practices [README.md:50-56]().
- **Event-Driven & Scheduled**: Supports both time-based schedules and real-time event triggers [README.md:51-52]().
- **Declarative YAML Interface**: Built-in code editor with syntax highlighting and auto-completion [README.md:52-54]().
- **Rich Plugin Ecosystem**: Hundreds of plugins to interact with cloud storage, databases, APIs, and script runners [README.md:53-54]().
- **Scalable & Resilient**: High availability architecture designed to handle millions of workflows [README.md:55-57]().

Sources: [README.md:45-65]()

---

## System Architecture

Kestra follows a **three-tier architecture** with clear separation between presentation, business logic, and data persistence layers.

```mermaid
graph TB
    subgraph "Frontend Layer (Vue.js 3)"
        VueApp["App.vue"]
        Router["routes.js"]
        Pinia["Pinia Stores"]
        MonacoEditor["MonacoEditor.vue"]
    end
    
    subgraph "Backend Layer (Micronaut)"
        WebServer["io.kestra.webserver.Application"]
        ExecutionController["io.kestra.webserver.controllers.api.ExecutionController"]
        FlowController["io.kestra.webserver.controllers.api.FlowController"]
        MiscController["io.kestra.webserver.controllers.api.MiscController"]
    end
    
    subgraph "Execution Layer"
        JdbcExecutor["io.kestra.jdbc.runner.JdbcExecutor"]
        WorkerInstances["io.kestra.core.runners.Worker"]
        Scheduler["io.kestra.core.schedulers.AbstractScheduler"]
    end
    
    subgraph "Queue System (JDBC-based)"
        ExecutionQueue["executionQueue"]
        WorkerJobQueue["workerJobQueue"]
        WorkerTaskResultQueue["workerTaskResultQueue"]
    end
    
    subgraph "Data Layer"
        Database["PostgreSQL / MySQL / H2"]
        Storage["StorageInterface"]
    end
    
    VueApp --> Router
    Router --> WebServer
    WebServer --> ExecutionController
    WebServer --> FlowController
    WebServer --> MiscController
    ExecutionController --> ExecutionQueue
    ExecutionQueue --> JdbcExecutor
    JdbcExecutor --> WorkerJobQueue
    WorkerJobQueue --> WorkerInstances
    WorkerInstances --> WorkerTaskResultQueue
    WorkerTaskResultQueue --> JdbcExecutor
    JdbcExecutor --> Database
    WorkerInstances --> Storage
```

**Architecture Diagram: Three-Tier System Organization**
Sources: [webserver/src/main/java/io/kestra/webserver/Application.java](), [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java:50](), [settings.gradle:20-24](), [settings.gradle:28-31]()

**Layer Responsibilities**:

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **Frontend** | Vue 3, Pinia, Monaco Editor | UI, YAML editing, real-time monitoring via SSE. |
| **Backend** | Micronaut, REST Controllers | API endpoints, authentication, and service orchestration [webserver/build.gradle:32-33](). |
| **Execution** | JdbcExecutor, Workers, Scheduler | Flow orchestration, task execution, and trigger evaluation [core/build.gradle:85](). |
| **Data** | JDBC Repositories, Storage | Persistence of flows, executions, logs, and internal storage files. |

For details, see [System Architecture](#1.1).
Sources: [webserver/build.gradle:1-50](), [core/build.gradle:80-86]()

---

## Core Components

### Frontend Application
The frontend is a single-page application built with **Vue.js 3**. It provides a rich UI for flow creation, execution monitoring (topology, logs), and administration. It communicates with the backend via REST APIs and receives real-time updates.

Key UI entities defined in routing:
- **Flows**: List and edit workflow definitions.
- **Executions**: Monitor running and past workflow instances.
- **Dashboards**: Visual analytics and charts.
- **Documentation**: Built-in plugin and system docs.

For details, see [Frontend Application](#3).

### Backend and Execution Engine
The backend is a **Micronaut** application leveraging Java 25 [build.gradle:58](). The execution engine uses a queue-based architecture to decouple orchestration from execution.
- **Executor**: Coordinates the flow lifecycle, moving executions through states [settings.gradle:30]().
- **Worker**: Executes individual tasks. Workers can be distributed and scaled horizontally [settings.gradle:32]().
- **Scheduler**: Evaluates triggers and schedules flows for execution [settings.gradle:31]().

For details, see [Backend Core](#2).
Sources: [build.gradle:56-66](), [settings.gradle:29-31]()

---

## Module Organization

Kestra is structured as a Gradle multi-module project to separate core logic from transport and persistence implementations. The `settings.gradle` file defines the included modules [settings.gradle:9-40]().

```mermaid
graph TD
    subgraph "Core Logic"
        Model["model"]
        Core["core"]
        Processor["processor"]
        Script["script"]
    end
    
    subgraph "Persistence & Queuing"
        JDBC["jdbc"]
        JDBC_H2["jdbc-h2"]
        JDBC_MySQL["jdbc-mysql"]
        JDBC_Postgres["jdbc-postgres"]
        Queue["queue"]
        Queue_JDBC["queue-jdbc"]
        Repository_Memory["repository-memory"]
        Storage_Local["storage-local"]
    end
    
    subgraph "Execution Engine Components"
        Executor["executor"]
        Scheduler["scheduler"]
        Worker["worker"]
        Worker_Controller["worker-controller"]
        Indexer["indexer"]
        Runner_Memory["runner-memory"]
    end
    
    subgraph "Application Entrypoints"
        CLI["cli"]
        Webserver["webserver"]
        UI["ui"]
    end

    CLI --> Webserver
    Webserver --> Core
    Webserver --> JDBC
    Webserver --> Queue
    Core --> Model
    Core --> Processor
    Core --> Script
    JDBC --> Core
    JDBC_H2 --> JDBC
    JDBC_MySQL --> JDBC
    JDBC_Postgres --> JDBC
    Queue_JDBC --> Queue
    Queue_JDBC --> JDBC
    Executor --> Core
    Scheduler --> Core
    Worker --> Core
    Worker_Controller --> Worker
    Indexer --> Core
    Repository_Memory --> Core
    Runner_Memory --> Core
    Storage_Local --> Core
    CLI --> Core
    UI --> Webserver
```

**Module Categories**:
- **Core Logic**: Modules like `model`, `core`, `processor`, and `script` define the fundamental data structures, interfaces, and processing logic of Kestra.
- **Persistence & Queuing**: Modules such as `jdbc`, `jdbc-h2`, `jdbc-mysql`, `jdbc-postgres`, `queue`, `queue-jdbc`, `repository-memory`, and `storage-local` handle data storage and inter-component communication.
- **Execution Engine Components**: `executor`, `scheduler`, `worker`, `worker-controller`, `indexer`, and `runner-memory` implement the distributed execution capabilities.
- **Application Entrypoints**: `cli` provides the command-line interface, `webserver` exposes the REST API and serves the UI, and `ui` contains the frontend application.

For details, see [Module Structure](#1.2).
Sources: [settings.gradle:9-40]()

---

## Deployment Modes

Kestra can be deployed in different modes depending on the scale and infrastructure requirements:

| Mode | Command | Description |
|------|---------|-------------|
| **Local** | `server local` | Runs Kestra in-memory; ideal for quick testing [README.md:109](). |
| **Standalone** | `server standalone` | Runs all components (Webserver, Executor, Worker) in a single process. |
| **Distributed** | Separate commands | Individual components run as separate processes for high scalability [README.md:55-57](). |

For details, see [Build and Deployment](#4).
Sources: [README.md:109]()

---

## Technology Stack

- **Backend**: Java 25 [build.gradle:58](), Micronaut Framework [platform/build.gradle:35]().
- **Frontend**: Vue.js 3, Vite, Pinia, Monaco Editor.
- **Database**: PostgreSQL, MySQL, or H2 [platform/build.gradle:117-119]().
- **Build Tool**: Gradle with a multi-module structure and Platform BOM [platform/build.gradle:6](), [build.gradle:107-110]().
- **Infrastructure**: Docker & Docker Compose for containerized deployments.

Sources: [build.gradle:56-66](), [platform/build.gradle:1-120]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [cli/src/main/java/io/kestra/cli/AbstractCommand.java](cli/src/main/java/io/kestra/cli/AbstractCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/AbstractServerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/AbstractServerCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/SchedulerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/SchedulerCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/StandAloneCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/StandAloneCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/WebServerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/WebServerCommand.java)
- [cli/src/main/java/io/kestra/cli/commands/servers/WorkerCommand.java](cli/src/main/java/io/kestra/cli/commands/servers/WorkerCommand.java)
- [cli/src/main/resources/application.yml](cli/src/main/resources/application.yml)
- [cli/src/test/resources/application-test.yml](cli/src/test/resources/application-test.yml)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/io/kestra/core/queues/QueueSubscriber.java](core/src/main/java/io/kestra/core/queues/QueueSubscriber.java)
- [core/src/main/java/io/kestra/core/server/ServiceRegistry.java](core/src/main/java/io/kestra/core/server/ServiceRegistry.java)
- [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java](core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java)
- [core/src/main/java/io/kestra/core/services/LogStreamingService.java](core/src/main/java/io/kestra/core/services/LogStreamingService.java)
- [core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceDispatchTest.java](core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceDispatchTest.java)
- [core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceTest.java](core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceTest.java)
- [core/src/test/resources/application-test.yml](core/src/test/resources/application-test.yml)
- [core/src/test/resources/flows/valids/sleep-long.yml](core/src/test/resources/flows/valids/sleep-long.yml)
- [docs/architecture/METRICS_GUIDELINES.md](docs/architecture/METRICS_GUIDELINES.md)
- [executor/src/test/resources/application-test.yml](executor/src/test/resources/application-test.yml)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-h2/src/test/resources/application-test.yml](jdbc-h2/src/test/resources/application-test.yml)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-mysql/src/test/resources/application-test.yml](jdbc-mysql/src/test/resources/application-test.yml)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc-postgres/src/test/resources/application-test.yml](jdbc-postgres/src/test/resources/application-test.yml)
- [jdbc/build.gradle](jdbc/build.gradle)
- [platform/build.gradle](platform/build.gradle)
- [queue/src/main/java/io/kestra/queue/AbstractPollingSubscriber.java](queue/src/main/java/io/kestra/queue/AbstractPollingSubscriber.java)
- [queue/src/main/java/io/kestra/queue/AbstractQueue.java](queue/src/main/java/io/kestra/queue/AbstractQueue.java)
- [queue/src/main/java/io/kestra/queue/AbstractSubscriber.java](queue/src/main/java/io/kestra/queue/AbstractSubscriber.java)
- [queue/src/main/java/io/kestra/queue/MonitoredQueueSubscriber.java](queue/src/main/java/io/kestra/queue/MonitoredQueueSubscriber.java)
- [queue/src/main/java/io/kestra/queue/QueueConfiguration.java](queue/src/main/java/io/kestra/queue/QueueConfiguration.java)
- [queue/src/main/java/io/kestra/queue/QueueService.java](queue/src/main/java/io/kestra/queue/QueueService.java)
- [queue/src/test/java/io/kestra/queue/AbstractDispatchQueueTest.java](queue/src/test/java/io/kestra/queue/AbstractDispatchQueueTest.java)
- [queue/src/test/java/io/kestra/queue/AbstractPollingSubscriberTest.java](queue/src/test/java/io/kestra/queue/AbstractPollingSubscriberTest.java)
- [queue/src/test/java/io/kestra/queue/AbstractSubscriberTest.java](queue/src/test/java/io/kestra/queue/AbstractSubscriberTest.java)
- [queue/src/test/java/io/kestra/queue/MonitoredQueueSubscriberTest.java](queue/src/test/java/io/kestra/queue/MonitoredQueueSubscriberTest.java)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [repository-memory/src/test/resources/application-test.yml](repository-memory/src/test/resources/application-test.yml)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [runner-memory/src/test/resources/application-test.yml](runner-memory/src/test/resources/application-test.yml)
- [scheduler/src/test/resources/application-test.yml](scheduler/src/test/resources/application-test.yml)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)
- [webserver/src/main/java/io/kestra/webserver/services/ExecutionDependenciesStreamingService.java](webserver/src/main/java/io/kestra/webserver/services/ExecutionDependenciesStreamingService.java)
- [webserver/src/main/java/io/kestra/webserver/services/FlowAutoLoaderService.java](webserver/src/main/java/io/kestra/webserver/services/FlowAutoLoaderService.java)
- [webserver/src/test/java/io/kestra/webserver/services/ExecutionDependenciesStreamingServiceDispatchTest.java](webserver/src/test/java/io/kestra/webserver/services/ExecutionDependenciesStreamingServiceDispatchTest.java)
- [webserver/src/test/resources/application-test.yml](webserver/src/test/resources/application-test.yml)
- [worker-controller/src/test/resources/application-test.yml](worker-controller/src/test/resources/application-test.yml)
- [worker/src/main/java/io/kestra/worker/WorkerLoop.java](worker/src/main/java/io/kestra/worker/WorkerLoop.java)
- [worker/src/test/resources/application-test.yml](worker/src/test/resources/application-test.yml)

</details>



Kestra is an event-driven, declarative workflow orchestration platform with a modular architecture consisting of a Vue.js frontend, a Micronaut-based backend API layer, and a distributed execution engine. The system leverages JDBC for persistence and supports multiple deployment models ranging from single-binary standalone mode to fully distributed microservices.

## Architectural Overview

Kestra's architecture separates concerns into distinct layers: presentation (Vue.js), API/Webserver (Micronaut), execution orchestration (`JdbcExecutor`), and persistence (JDBC repositories). Communication between layers is handled via REST APIs for the UI-to-backend path and high-performance message queues for internal execution coordination.

### System Component Diagram

```mermaid
graph TB
    subgraph "Presentation_Layer"
        App["App.vue"]
        Router["vue-router<br/>routes.js"]
        Stores["Pinia stores"]
    end
    
    subgraph "API_Layer"
        ExecutionController["ExecutionController<br/>/api/v1/{tenant}/executions"]
        FlowController["FlowController<br/>/api/v1/{tenant}/flows"]
        MicronautServer["Micronaut HTTP Server<br/>:8080"]
    end
    
    subgraph "Execution_Layer"
        JdbcExecutor["JdbcExecutor<br/>@Singleton"]
        DefaultController["DefaultController<br/>gRPC Server"]
        Worker["Worker<br/>io.kestra.core.runners.Worker"]
        WorkerAgent["WorkerAgent<br/>gRPC Client"]
    end
    
    subgraph "Queue_Layer"
        executionQueue["executionQueue<br/>QueueInterface<Execution>"]
        workerJobQueue["workerJobQueue<br/>QueueInterface<WorkerJob>"]
        workerTaskResultQueue["workerTaskResultQueue<br/>QueueInterface<WorkerTaskResult>"]
    end
    
    subgraph "Data_Layer"
        AbstractJdbcExecutionRepository["AbstractJdbcExecutionRepository"]
        AbstractJdbcFlowRepository["AbstractJdbcFlowRepository"]
        Database[("Database<br/>H2/MySQL/PostgreSQL")]
    end
    
    App --> MicronautServer
    Router --> ExecutionController
    Router --> FlowController
    ExecutionController --> executionQueue
    executionQueue --> JdbcExecutor
    JdbcExecutor --> workerJobQueue
    workerJobQueue --> DefaultController
    DefaultController -- "gRPC (Pull/Ack)" --- WorkerAgent
    WorkerAgent --> Worker
    Worker --> workerTaskResultQueue
    workerTaskResultQueue --> JdbcExecutor
    JdbcExecutor --> AbstractJdbcExecutionRepository
    AbstractJdbcExecutionRepository --> Database
```

**Key Components:**

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Webserver** | `WebServerCommand` | Serves the UI and REST API [cli/src/main/java/io/kestra/cli/commands/servers/WebServerCommand.java]() |
| **Executor** | `JdbcExecutor` | Evaluates flow logic and transitions execution states [cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java]() |
| **Worker** | `Worker` | Executes individual tasks (Docker, Scripts, etc.) [core/src/main/java/io/kestra/core/runners/Worker.java]() |
| **Controller** | `DefaultController` | Manages worker connections and job dispatching via gRPC [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java]() |
| **Indexer** | `IndexerCommand` | Starts the embedded indexer to persist data into the database [cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java]() |

Sources: [cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/WebServerCommand.java](), [core/src/main/java/io/kestra/core/runners/Worker.java]()

## Deployment Models

Kestra is designed to scale from a single container to a distributed cluster. The deployment mode is determined by the CLI command used to start the server.

### 1. Standalone Mode
All components (Webserver, Executor, Worker, Scheduler, Indexer) run within a single Java process. This is the default for local development and small-scale production.
- **Command**: `kestra server standalone` [cli/src/main/java/io/kestra/cli/commands/servers/StandAloneCommand.java:29-31]()
- **Implementation**: Uses `StandAloneRunner` to initialize all services in one `ApplicationContext` [cli/src/main/java/io/kestra/cli/StandAloneRunner.java](). It supports disabling specific components via flags like `--no-indexer` or `--no-controller` [cli/src/main/java/io/kestra/cli/commands/servers/StandAloneCommand.java:81-85]().

### 2. Distributed Mode
Each component runs as a separate service, allowing for independent scaling.
- **Webserver**: `kestra server webserver` [cli/src/main/java/io/kestra/cli/commands/servers/WebServerCommand.java]()
- **Executor**: `kestra server executor` [cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java]()
- **Worker**: `kestra server worker` [cli/src/main/java/io/kestra/cli/commands/servers/WorkerCommand.java]()
- **Scheduler**: `kestra server scheduler` [cli/src/main/java/io/kestra/cli/commands/servers/SchedulerCommand.java]()
- **Indexer**: `kestra server indexer` [cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java]()
- **Controller**: `kestra server controller` [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java]()

Sources: [cli/src/main/java/io/kestra/cli/commands/servers/StandAloneCommand.java:29-151](), [cli/src/main/java/io/kestra/cli/commands/servers/ExecutorCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/WorkerCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/SchedulerCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/IndexerCommand.java](), [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java](), [cli/src/main/java/io/kestra/cli/StandAloneRunner.java]()

## Communication and Messaging

The system relies on two primary communication mechanisms: **Queue-based messaging** for internal orchestration and **gRPC** for Worker-to-Controller coordination.

### Queue-Based Orchestration
Kestra uses a set of named queues to decouple components. The `queue` module defines the interfaces for these queues, with `queue-jdbc` providing a JDBC-backed implementation.
- **Execution Queue**: Handles `Execution` objects, managing the lifecycle of flow executions.
- **WorkerJob Queue**: Dispatches `WorkerJob` objects to workers for task execution.
- **WorkerTaskResult Queue**: Receives `WorkerTaskResult` objects from workers after task completion.
- **Broadcast Queue**: Used for broadcasting messages to all subscribed services, implemented by `AbstractBroadcastQueue` [queue/src/main/java/io/kestra/queue/AbstractQueue.java]().
- **Keyed Dispatch Queue**: Dispatches messages to a specific consumer based on a key, implemented by `AbstractKeyedDispatchQueue` [queue/src/main/java/io/kestra/queue/AbstractQueue.java]().
- **VNode Dispatch Queue**: Dispatches messages to virtual nodes, implemented by `AbstractVNodeDispatchQueue` [queue/src/main/java/io/kestra/queue/AbstractQueue.java]().
- **Dispatch Queue**: General dispatch queue, implemented by `AbstractDispatchQueue` [queue/src/main/java/io/kestra/queue/AbstractQueue.java]().

The JDBC implementation of these queues, such as `JdbcDispatchQueue` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcDispatchQueue.java](), `JdbcKeyedDispatchQueue` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcKeyedDispatchQueue.java](), `JdbcVNodeDispatchQueue` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcVNodeDispatchQueue.java](), and `JdbcBroadcastQueue` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcBroadcastQueue.java](), uses a polling mechanism. The `JdbcQueueClient` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/client/JdbcQueueClient.java]() manages interactions with the database for queue operations, and `JdbcQueueCleaner` [queue-jdbc/src/main/java/io/kestra/queue/jdbc/client/JdbcQueueCleaner.java]() handles cleanup of old queue messages.

### Worker-Controller gRPC Bridge
In distributed deployments, Workers connect to a Controller via gRPC to fetch jobs and report status. This allows Workers to reside in different networks or auto-scale groups.

```mermaid
sequenceDiagram
    participant W as WorkerAgent
    participant C as WorkerJobDispatcher (gRPC)
    participant Q as workerJobQueue
    
    W->>C: call GetJobStream(WorkerGroup)
    C->>Q: subscribe to workerJobQueue
    Q-->>C: New WorkerJob
    C-->>W: Stream WorkerJob
    W->>W: Execute Task
    W->>C: call ReportResults(WorkerTaskResult)
    C->>Q: emit to workerTaskResultQueue
```

**Key Entities:**
- `DefaultController`: The gRPC server component managing job distribution [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java]().
- `Worker`: The interface for the worker service [core/src/main/java/io/kestra/core/runners/Worker.java](). It defines `defaultNumThreads()` [core/src/main/java/io/kestra/core/runners/Worker.java:17-19]() for worker thread configuration.
- `MetricRegistry`: Provides metrics for worker and controller activities, such as `METRIC_WORKER_JOB_THREAD_COUNT` and `METRIC_CONTROLLER_JOB_DISPATCHED_TOTAL` [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:34-110]().

Sources: [queue/src/main/java/io/kestra/queue/AbstractQueue.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcDispatchQueue.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcKeyedDispatchQueue.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcVNodeDispatchQueue.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/JdbcBroadcastQueue.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/client/JdbcQueueClient.java](), [queue-jdbc/src/main/java/io/kestra/queue/jdbc/client/JdbcQueueCleaner.java](), [cli/src/main/java/io/kestra/cli/commands/servers/ControllerCommand.java](), [core/src/main/java/io/kestra/core/runners/Worker.java:17-19](), [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:34-110]()

## Persistence and State Management

Kestra supports multiple database backends (PostgreSQL, MySQL, H2) through its JDBC abstraction layer. The `jdbc` module provides common JDBC functionalities, while `jdbc-h2`, `jdbc-mysql`, and `jdbc-postgres` provide specific database drivers and configurations.

### Database Schema and Migrations
Flyway is used to manage database schemas across different engines.
- **H2**: `jdbc-h2` module [jdbc-h2/build.gradle]().
- **MySQL**: `jdbc-mysql` module [jdbc-mysql/build.gradle]().
- **PostgreSQL**: `jdbc-postgres` module [jdbc-postgres/build.gradle]().

The `jdbc` module itself depends on `core`, `executor`, `scheduler`, and `queue` modules, indicating its role in persisting data for these core components [jdbc/build.gradle]().

### Liveness and Heartbeats
To ensure high availability, Kestra implements a liveness mechanism where services (Executors, Workers) heart-beat into the database. This is crucial for distributed deployments to detect and recover from service failures.

Sources: [jdbc-h2/build.gradle](), [jdbc-mysql/build.gradle](), [jdbc-postgres/build.gradle](), [jdbc/build.gradle]()

## Metrics and Observability

Kestra exposes internal metrics via Micrometer, which can be scraped by Prometheus or exported to OpenTelemetry.
- **OTLP Export**: The `cli` module includes `micronaut-micrometer-registry-otlp` for OpenTelemetry Protocol metrics export [cli/build.gradle:35-36]().
- **Worker Metrics**: The `MetricRegistry` class defines numerous metrics related to worker operations, such as `METRIC_WORKER_JOB_THREAD_COUNT`, `METRIC_WORKER_RUNNING_COUNT`, `METRIC_WORKER_QUEUED_DURATION`, and `METRIC_WORKER_ENDED_DURATION` [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:34-66]().
- **Controller Metrics**: The `MetricRegistry` also includes metrics for the controller, such as `METRIC_CONTROLLER_WORKER_ACTIVE`, `METRIC_CONTROLLER_PERMITS_AVAILABLE`, and `METRIC_CONTROLLER_JOB_DISPATCHED_TOTAL` [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:67-110]().
- **Access Logs**: The `webserver` module uses `logback-ecs-encoder` for logging [core/build.gradle:37]().
- **Usage Reporting**: The `webserver` module includes `com.posthog.java:posthog` for anonymous usage reporting [webserver/build.gradle:35]().

Sources: [cli/build.gradle:35-36](), [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:34-110](), [core/build/gradle:37](), [webserver/build.gradle:35]()

---

# Page: Module Structure

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/io/kestra/core/queues/QueueLagPoller.java](core/src/main/java/io/kestra/core/queues/QueueLagPoller.java)
- [core/src/test/java/io/kestra/core/queues/AbstractQueueLagTest.java](core/src/test/java/io/kestra/core/queues/AbstractQueueLagTest.java)
- [executor/build.gradle](executor/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [indexer/build.gradle](indexer/build.gradle)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [platform/build.gradle](platform/build.gradle)
- [queue/src/test/java/io/kestra/queue/AbstractKeyedDispatchQueueTest.java](queue/src/test/java/io/kestra/queue/AbstractKeyedDispatchQueueTest.java)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [scheduler/build.gradle](scheduler/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)
- [worker-controller/build.gradle](worker-controller/build.gradle)
- [worker/build.gradle](worker/build.gradle)
- [worker/src/test/java/io/kestra/worker/WorkerTest.java](worker/src/test/java/io/kestra/worker/WorkerTest.java)

</details>



This document describes the Gradle multi-module project structure of Kestra, including the module dependency hierarchy, the platform BOM pattern for dependency management, and how different modules relate to form deployable artifacts. For information about the build system and CI/CD processes that operate on these modules, see [4.1 Gradle Build System](). For details about the execution architecture built from these modules, see [1.1 System Architecture]().

## Project Organization

Kestra is organized as a Gradle multi-module project with modules grouped into logical layers: platform layer, core modules, storage implementations, and runtime modules. The modules are defined in [settings.gradle:10-40]() and configured via a common build script at [build.gradle:70-167]().

### Module Catalog

The complete module listing from `settings.gradle`:

| Module | Purpose | Layer |
|--------|---------|-------|
| `platform` | Bill of Materials (BOM) for dependency version enforcement | Platform |
| `model` | Core data structures and domain models | Core |
| `processor` | Annotation processor for plugin documentation and validation | Core |
| `script` | Script execution support and Task Runner abstractions | Core |
| `core` | Main execution engine, flow processing, and plugin system | Core |
| `tests` | Shared test utilities and base test classes | Core |
| `jdbc` | Base JDBC abstraction layer and repository interfaces | Storage |
| `jdbc-h2` | H2 database implementation (Default for local/standalone) | Storage |
| `jdbc-mysql` | MySQL database implementation | Storage |
| `jdbc-postgres` | PostgreSQL database implementation | Storage |
| `storage-local` | Local filesystem storage implementation | Storage |
| `repository-memory` | In-memory repository implementation for testing | Storage |
| `runner-memory` | In-memory runner implementation for testing | Storage |
| `executor` | Execution orchestration runtime | Runtime |
| `scheduler` | Trigger scheduling and evaluation runtime | Runtime |
| `worker` | Task execution worker runtime | Runtime |
| `worker-controller` | gRPC-based worker management and job distribution | Runtime |
| `webserver` | HTTP API server and UI hosting | Runtime |
| `cli` | Command-line interface and aggregation module | Entry Point |
| `ui` | Vue.js frontend application | Entry Point |

**Sources:** [settings.gradle:10-40](), [build.gradle:70-167]()

## Platform BOM Pattern

Kestra uses Gradle's platform BOM (Bill of Materials) pattern to enforce consistent dependency versions across all modules. The `platform` module acts as a central dependency catalog.

Title: Platform Dependency Enforcement
```mermaid
graph TB
    Platform["platform module<br/>(java-platform)"]
    
    subgraph "Dependency Sources"
        MicronautBOM["Micronaut Platform<br/>4.10.17"]
        JacksonBOM["Jackson BOM<br/>2.22.1"]
        CloudBOMs["Cloud SDKs<br/>(GCP, Azure, AWS)"]
        DirectConstraints["Direct Constraints<br/>(200+ libraries)"]
    end
    
    subgraph "Consumer Modules"
        Core["core"]
        WebServer["webserver"]
        JDBC["jdbc-*"]
        CLI["cli"]
        AllOthers["all other modules"]
    end
    
    MicronautBOM --> Platform
    JacksonBOM --> Platform
    CloudBOMs --> Platform
    DirectConstraints --> Platform
    
    Platform -->|"enforcedPlatform()"| Core
    Platform -->|"enforcedPlatform()"| WebServer
    Platform -->|"enforcedPlatform()"| JDBC
    Platform -->|"enforcedPlatform()"| CLI
    Platform -->|"enforcedPlatform()"| AllOthers
```

The platform module is defined as a `java-platform` at [platform/build.gradle:1-3]() and imports external BOMs (Micronaut, Jackson, cloud SDKs) while defining constraints for libraries that lack BOMs [platform/build.gradle:32-42]():

```groovy
dependencies {
    api enforcedPlatform("com.fasterxml.jackson:jackson-bom:$jacksonVersion")
    api enforcedPlatform("org.slf4j:slf4j-api:$slf4jVersion")
    api enforcedPlatform("org.eclipse.jetty:jetty-bom:$jettyVersion")
    api platform("io.micronaut.platform:micronaut-platform:4.10.17")
    api platform('com.google.cloud:libraries-bom:26.86.0')
    api platform("com.azure:azure-sdk-bom:1.3.8")
    api platform('software.amazon.awssdk:bom:2.51.3')
    api platform("dev.langchain4j:langchain4j-bom:$langchain4jVersion")
    api platform("dev.langchain4j:langchain4j-community-bom:$langchain4jCommunityVersion")
    
    constraints {
        api("io.opentelemetry.proto:opentelemetry-proto:1.11.0-alpha")
        api("com.google.protobuf:protobuf-java:$protobufVersion")
        api("com.google.protobuf:protobuf-java-util:$protobufVersion")
        // ... 200+ more constraints
    }
}
```

All modules consume the platform via `enforcedPlatform()` to guarantee version alignment [build.gradle:107-110]():

```groovy
dependencies {
    // Platform
    annotationProcessor enforcedPlatform(project(":platform"))
    implementation enforcedPlatform(project(":platform"))
    api enforcedPlatform(project(":platform"))
    micronaut enforcedPlatform(project(":platform"))
}
```

**Sources:** [platform/build.gradle:1-128](), [build.gradle:107-110]()

## Module Dependency Architecture

Title: Module Dependency Hierarchy
```mermaid
graph TB
    subgraph Platform["Platform Layer"]
        PlatformMod["platform<br/>(BOM only)"]
    end
    
    subgraph Core["Core Modules"]
        Model["model<br/>(data structures)"]
        Processor["processor<br/>(annotations)"]
        Script["script<br/>(scripting)"]
        CoreMod["core<br/>(engine)"]
        Tests["tests<br/>(test utils)"]
    end
    
    subgraph Storage["Storage Implementations"]
        JDBC["jdbc<br/>(base)"]
        JDBCH2["jdbc-h2"]
        JDBCMySQL["jdbc-mysql"]
        JDBCPostgres["jdbc-postgres"]
        StorageLocal["storage-local"]
        RepositoryMemory["repository-memory"]
        RunnerMemory["runner-memory"]
    end
    
    subgraph Runtime["Runtime Modules"]
        Executor["executor"]
        Scheduler["scheduler"]
        Worker["worker"]
        WorkerController["worker-controller"]
        WebServer["webserver"]
        Indexer["indexer"]
        Queue["queue"]
        QueueJDBC["queue-jdbc"]
    end
    
    subgraph Entry["Entry Points"]
        CLI["cli<br/>(aggregator)"]
        UI["ui<br/>(frontend)"]
    end
    
    PlatformMod -.->|"version enforcement"| CoreMod
    PlatformMod -.->|"version enforcement"| JDBC
    PlatformMod -.->|"version enforcement"| WebServer
    PlatformMod -.->|"version enforcement"| CLI
    
    CoreMod --> Model
    CoreMod --> Processor
    CoreMod --> Script
    
    JDBC --> CoreMod
    JDBCH2 --> JDBC
    JDBCMySQL --> JDBC
    JDBCPostgres --> JDBC
    StorageLocal --> CoreMod
    RepositoryMemory --> CoreMod
    RunnerMemory --> CoreMod
    
    Executor --> CoreMod
    Scheduler --> CoreMod
    Worker --> CoreMod
    WorkerController --> CoreMod
    Indexer --> CoreMod
    Queue --> CoreMod
    QueueJDBC --> Queue
    
    WebServer --> CoreMod
    WebServer --> Worker
    
    CLI --> CoreMod
    CLI --> Script
    CLI --> RepositoryMemory
    CLI --> RunnerMemory
    CLI --> JDBC
    CLI --> JDBCH2
    CLI --> JDBCMySQL
    CLI --> JDBCPostgres
    CLI --> Queue
    CLI --> QueueJDBC
    CLI --> LocalStore
    CLI --> Executor
    CLI --> Scheduler
    CLI --> WebServer
    CLI --> Worker
    CLI --> WorkerController
    CLI --> Indexer
    
    UI -- "builds static assets" --> WebServer
```

**Sources:** [settings.gradle:10-40](), [core/build.gradle:18-19](), [webserver/build.gradle:11-12](), [cli/build.gradle:47-70]()

## Core Module Dependencies

The `core` module serves as the foundation, depending on `model` and `processor` [core/build.gradle:18-19]():

```groovy
dependencies {
    api project(':model')
    annotationProcessor project(':processor')
    
    // serializers
    implementation "com.fasterxml.jackson.dataformat:jackson-dataformat-ion"

    // reactor
    api "io.projectreactor:reactor-core"

    // awaitility
    api "org.awaitility:awaitility"

    // micronaut
    api "io.micronaut.data:micronaut-data-model"
    implementation "io.micronaut:micronaut-http-server-netty"

    // utils
    implementation 'com.github.oshi:oshi-core'
    implementation 'io.pebbletemplates:pebble'
    implementation "co.elastic.logging:logback-ecs-encoder"
    implementation "de.focus-shift:jollyday-core"
    implementation "de.focus-shift:jollyday-jaxb"
    implementation 'nl.basjes.gitignore:gitignore-reader'
    implementation "dev.failsafe:failsafe"
    implementation 'com.github.ben-manes.caffeine:caffeine'
    implementation 'org.bouncycastle:bcprov-jdk18on'
    implementation 'com.github.ksuid:ksuid:1.1.4'
    api 'org.apache.httpcomponents.client5:httpclient5'

    // plugins
    implementation 'org.apache.maven.resolver:maven-resolver-impl'
    implementation 'org.apache.maven.resolver:maven-resolver-supplier-mvn3'
    implementation 'org.apache.maven.resolver:maven-resolver-connector-basic'
    implementation 'org.apache.maven.resolver:maven-resolver-transport-file'
    implementation 'org.apache.maven.resolver:maven-resolver-transport-apache'

    // scheduler
    implementation "com.cronutils:cron-utils"

    // schema
    implementation ("com.github.victools:jsonschema-generator") {
        exclude group: 'com.fasterxml.jackson.core'
    }
    implementation "com.github.victools:jsonschema-module-jakarta-validation"
    implementation "com.github.victools:jsonschema-module-jackson"
    implementation "com.github.victools:jsonschema-module-swagger-2"

    // Json Diff
    implementation ('com.github.java-json-tools:json-patch') {
        exclude group: 'com.fasterxml.jackson.core'
    }

    // Json schema validator
    implementation 'com.networknt:json-schema-validator'

    // micrometer
    implementation "io.micronaut.micrometer:micronaut-micrometer-observation"
    implementation 'io.micrometer:micrometer-java21'
    // ... more dependencies
}
```

The `core` module provides the execution engine but remains storage-agnostic. It defines abstractions for repositories, queues, and storage that are implemented by the storage layer modules.

**Sources:** [core/build.gradle:1-97]()

## Storage Layer Pattern

Storage modules follow a consistent dependency pattern: a base abstraction (`jdbc`) plus database-specific implementations (`jdbc-h2`, `jdbc-mysql`, `jdbc-postgres`).

### Database-Specific Modules

Each database module depends on `core` and the base `jdbc` module. For example, the CLI module includes all drivers to support different backends [cli/build.gradle:54-57]():

```groovy
implementation project(":jdbc")
implementation project(":jdbc-h2")
implementation project(":jdbc-mysql")
implementation project(":jdbc-postgres")
```

This architecture allows Kestra to be database-agnostic at the core level while providing optimized implementations for supported JDBC backends.

**Sources:** [cli/build.gradle:54-57](), [settings.gradle:21-24]()

## Runtime Module Organization

Runtime modules provide the actual execution infrastructure. The `webserver` module serves the REST API and hosts the UI [webserver/build.gradle:11-38]():

```groovy
dependencies {

    annotationProcessor "io.micronaut.openapi:micronaut-openapi"
    compileOnly "io.micronaut.openapi:micronaut-openapi-annotations"

    annotationProcessor project(':processor')
    implementation project(":core")

    implementation "io.kestra.libs:copilot"

    implementation "io.micronaut:micronaut-management"
    implementation "io.micronaut:micronaut-http-client"
    implementation "io.micronaut:micronaut-http-server-netty"
    // See https://github.com/netty-contrib/codec-multipart/pull/25
    // See https://github.com/kestra-io/kestra/issues/9743
    // There is an issue on Netty multipart content decoding that is fixed in 5.x, this library will bring the same fix for 4.x
    implementation("io.netty.contrib:netty-codec-multipart-vintage:1.0.0.Final")
    implementation "io.micronaut.cache:micronaut-cache-core"
    implementation "io.micronaut.cache:micronaut-cache-caffeine"

    implementation "io.micronaut.security:micronaut-security-csrf"

    implementation("com.posthog.java:posthog:1.2.0")

    // ai
    implementation("dev.langchain4j:langchain4j")
    implementation("dev.langchain4j:langchain4j-mcp")
    implementation("dev.langchain4j:langchain4j-google-ai-gemini")
    implementation("dev.langchain4j:langchain4j-http-client-jdk")
    implementation('org.bouncycastle:bcpkix-jdk18on')
    // ... more dependencies
}
```

The `webserver` depends on `core` and includes specific integrations like LangChain4j for AI capabilities [webserver/build.gradle:30-33]().

**Sources:** [webserver/build.gradle:11-58](), [settings.gradle:29-34]()

## CLI Aggregation Module

The `cli` module serves as the primary entry point and aggregator. It pulls in all runtime components and storage implementations to enable flexible deployment modes.

Title: CLI Aggregation and Entry Point
```mermaid
graph TB
    CLI["io.kestra.cli.Kestra<br/>(Main Class)"]
    
    subgraph "Core & Logic"
        CoreDep["core"]
        ScriptDep["script"]
    end
    
    subgraph "Storage & Persistence"
        JDBCBase["jdbc"]
        H2["jdbc-h2"]
        MySQL["jdbc-mysql"]
        Postgres["jdbc-postgres"]
        LocalStore["storage-local"]
        RepositoryMemory["repository-memory"]
    end
    
    subgraph "Server Components"
        Exec["executor"]
        Sched["scheduler"]
        Web["webserver"]
        Work["worker"]
        WorkCtrl["worker-controller"]
        Indexer["indexer"]
        Queue["queue"]
        QueueJDBC["queue-jdbc"]
    end
    
    CLI --> CoreDep
    CLI --> ScriptDep
    CLI --> RepositoryMemory
    CLI --> JDBCBase
    CLI --> H2
    CLI --> MySQL
    CLI --> Postgres
    CLI --> Queue
    CLI --> QueueJDBC
    CLI --> LocalStore
    CLI --> Exec
    CLI --> Sched
    CLI --> Web
    CLI --> Work
    CLI --> WorkCtrl
    CLI --> Indexer
```

The CLI's build configuration shows it includes every major component of the system [cli/build.gradle:47-70](). This allows the CLI to start Kestra in various modes (standalone, server, worker, etc.) using `io.kestra.cli.Kestra` as the main class [build.gradle:50]().

**Sources:** [cli/build.gradle:47-70](), [build.gradle:50-54]()

## Common Module Configuration

All modules (except `platform`) inherit common configuration from the root build script [build.gradle:70-167]():

### Java Toolchain
Kestra targets Java 25 [build.gradle:57-61]():
```groovy
java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(25)
    }
}
```

### Micronaut and Dependency Injection
Standard Micronaut dependencies are applied to all projects [build.gradle:128-145]():
```groovy
dependencies {
    annotationProcessor "io.micronaut:micronaut-inject-java"
    micronaut "io.micronaut:micronaut-inject"
    micronaut "io.micronaut:micronaut-runtime"
    micronaut "io.micrometer:micrometer-core"
}
```

### Logging and Serialization
A unified logging stack (SLF4J, Logback) and Jackson serialization are enforced across all modules [build.gradle:147-167]().

**Sources:** [build.gradle:57-61](), [build.gradle:128-167]()

## Module Version Management

All modules share a single version defined in [gradle.properties:1]():
```properties
version=2.0.0-SNAPSHOT
```

The platform BOM uses this version to ensure internal Kestra modules are always in sync.

**Sources:** [gradle.properties:1](), [platform/build.gradle:5-6]()

## Frontend Module Integration

The `ui` module contains the Vue.js frontend application. The `webserver` module is configured to ensure the UI is built before resources are processed. This is typically handled by a separate build step or a task dependency in the `webserver`'s `build.gradle` that ensures the frontend assets are available.

**Sources:** [settings.gradle:35]()

## Gradle Wrapper Configuration

The project uses Gradle 9.7.0 as defined in [gradle/wrapper/gradle-wrapper.properties:3]():
```properties
distributionUrl=https\://services.gradle.org/distributions/gradle-9.7.0-bin.zip
```

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-9]()

---

# Page: Backend Core

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/metrics/MetricConfig.java](core/src/main/java/io/kestra/core/metrics/MetricConfig.java)
- [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java](core/src/main/java/io/kestra/core/metrics/MetricRegistry.java)
- [core/src/main/java/io/kestra/core/runners/Worker.java](core/src/main/java/io/kestra/core/runners/Worker.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTask.java](core/src/main/java/io/kestra/core/runners/WorkerTask.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java](core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java](core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java)
- [core/src/main/java/io/kestra/core/server/Metric.java](core/src/main/java/io/kestra/core/server/Metric.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Loop.java](core/src/main/java/io/kestra/plugin/core/flow/Loop.java)
- [core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java](core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java)
- [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java](core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java)
- [core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java](core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java](core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java)
- [executor/src/main/java/io/kestra/executor/DefaultExecutor.java](executor/src/main/java/io/kestra/executor/DefaultExecutor.java)
- [executor/src/main/java/io/kestra/executor/ExecutorContext.java](executor/src/main/java/io/kestra/executor/ExecutorContext.java)
- [executor/src/main/java/io/kestra/executor/ExecutorService.java](executor/src/main/java/io/kestra/executor/ExecutorService.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java)
- [executor/src/test/java/io/kestra/executor/ExecutorContextTest.java](executor/src/test/java/io/kestra/executor/ExecutorContextTest.java)
- [executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java](executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java)
- [jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java](jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java)

</details>



The Backend Core encompasses the execution engine, API layer, and data persistence components that power Kestra's workflow orchestration. This document provides an architectural overview of how executions are orchestrated, managed through APIs, and persisted to the database.

For detailed information about specific subsystems:
- Execution orchestration mechanics: see [Execution Orchestration](#2.1)
- REST API endpoints and webhooks: see [Execution API and Webhooks](#2.2)
- Input handling and validation: see [Input Resolution and Validation](#2.3)
- Database persistence: see [Data Persistence Layer](#2.4)
- Distributed infrastructure and gRPC: see [Distributed Worker and Controller Infrastructure](#2.5)
- Scheduler and Trigger evaluation: see [Scheduler and Trigger System](#2.6)
- Flow model and YAML parsing: see [Flow Model and Validation](#2.7)
- Variable rendering and Pebble: see [RunContext and Pebble Templating](#2.8)
- Internal storage and KV store: see [Storage, KV Store, and Namespace Files](#2.9)
- Plugin architecture: see [Plugin System and Documentation Generation](#2.10)
- Script execution and Docker: see [Script Tasks and Task Runners](#2.11)
- Log and metric indexing: see [Indexer and Log/Metric Pipeline](#2.12)

## Architecture Overview

The Backend Core is organized into three primary layers: the **Execution Engine** (orchestration), the **Service Layer** (business logic), and the **Persistence Layer** (data storage). These layers communicate through message queues and gRPC for asynchronous, distributed execution.

### Component Architecture

```mermaid
graph TB
    subgraph "API Layer"
        EC["ExecutionController<br/>(webserver)"]
        WebhookEndpoints["Webhook Endpoints<br/>POST/GET/PUT /webhook"]
    end
    
    subgraph "Service Layer"
        ES["ExecutionService<br/>(core)"]
        FIO["FlowInputOutput<br/>(core)"]
        WS["WebhookService<br/>(core)"]
        CS["ConditionService<br/>(core)"]
        SS["SLAService<br/>(core)"]
        FS["FlowService<br/>(core)"]
    end
    
    subgraph "Execution Engine"
        DE["DefaultExecutor<br/>(executor)"]
        ExecSvc["ExecutorService<br/>(executor)"]
        FU["FlowableUtils<br/>(core)"]
        DS["DefaultScheduler<br/>(scheduler)"]
        WJD["WorkerJobDispatcher<br/>(worker-controller)"]
    end
    
    subgraph "Message Queues & gRPC"
        EQ["executionQueue<br/>DispatchQueueInterface<Execution>"]
        WJQ["workerJobQueue<br/>DispatchQueueInterface<WorkerJob>"]
        WTRQ["workerTaskResultQueue<br/>DispatchQueueInterface<WorkerTaskResult>"]
KQ["killQueue<br/>BroadcastQueueInterface<ExecutionKilled>"]
        TEQ["triggerEventQueue<br/>DispatchQueueInterface<TriggerEvent>"]
        GRPC["gRPC<br/>(worker-controller)"]
    end
    
    subgraph "Worker Infrastructure"
        WA["WorkerAgent<br/>(worker)"]
        WJE["WorkerJobExecutor<br/>(worker)"]
        W["Worker<br/>(core)"]
    end
    
    subgraph "Persistence Layer"
        ER["ExecutionRepositoryInterface<br/>(core)"]
        FR["FlowRepositoryInterface<br/>(core)"]
        TR["TriggerRepositoryInterface<br/>(core)"]
        DB[("Database<br/>H2/MySQL/PostgreSQL")]
    end
    
    EC --> ES
    EC --> FIO
    WebhookEndpoints --> WS
    WS --> ES
    
    ES --> EQ
    ES --> ER
    
    EQ --> DE
    DE --> ExecSvc
    ExecSvc --> FU
    DE --> WJQ
    DE --> ER
    DE --> FR
    DE --> SS
    DE --> TEQ
    
    DS --> TEQ
    TEQ --> DE
    
    WJQ --> GRPC
    GRPC --> WA
    WA --> WJE
    WJE --> WTRQ
    
    WTRQ --> DE
    KQ --> DE
    
    ER --> DB
    FR --> DB
    TR --> DB
    FS --> FR
```

**Component Architecture: Backend Core layers and message flow**

Sources: [core/src/main/java/io/kestra/core/runners/Worker.java:10-34](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:54-135](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:60-116](), [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:67-88]()

### Core Components

| Component | Module | Purpose |
|-----------|--------|---------|
| `DefaultExecutor` | `executor` | Central orchestrator consuming queues and coordinating execution lifecycle [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:64-64](). |
| `ExecutorService` | `executor` | Core flow processing logic, determines task execution order and handles concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-56](). |
| `ExecutionController` | `webserver` | REST API for triggering, monitoring, and managing executions. |
| `ExecutionService` | `core` | Business logic for execution operations like restart, replay, and resume. |
| `FlowInputOutput` | `core` | Input validation, resolution, and file upload handling. |
| `RunContext` | `core` | Context for task execution, providing access to variables and storage. |
| `Worker` | `core` | Interface for task execution services, managing running jobs [core/src/main/java/io/kestra/core/runners/Worker.java:10-10](). |
| `DefaultScheduler` | `scheduler` | Evaluates triggers and schedules flow executions. |
| `WorkerJobDispatcher` | `worker-controller` | Dispatches `WorkerJob` instances to available `WorkerAgent`s via gRPC. |

Sources: [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-135](), [core/src/main/java/io/kestra/core/runners/Worker.java:10-34](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:64-64]()

## Execution Flow

The execution lifecycle follows a queue-based, event-driven pattern that enables distributed, fault-tolerant workflow execution.

### Execution Lifecycle Flow

```mermaid
sequenceDiagram
    participant User
    participant EC as ExecutionController
    participant FIO as FlowInputOutput
    participant ES as ExecutionService
    participant EQ as executionQueue
    participant DE as DefaultExecutor
    participant ExecSvc as ExecutorService
    participant WJQ as workerJobQueue
    participant WJD as WorkerJobDispatcher
    participant WA as WorkerAgent
    participant WJE as WorkerJobExecutor
    participant WTRQ as workerTaskResultQueue
    
    User->>EC: POST /executions/{namespace}/{id}
    EC->>FIO: readExecutionInputs()
    FIO-->>EC: Validated inputs
    EC->>ES: Execution.newExecution()
    ES->>EQ: emit(Execution)
    EC-->>User: 201 Created
    
    EQ->>DE: receive(Execution)
    DE->>ExecSvc: process(ExecutorContext)
    ExecSvc-->>DE: ExecutorContext with workerTasks
    
    loop For each task
        DE->>WJQ: emit(WorkerJob)
        WJQ->>WJD: receive(WorkerJob)
        WJD->>WA: gRPC dispatch(WorkerJob)
        WA->>WJE: execute()
        WJE->>WTRQ: emit(WorkerTaskResult)
        WTRQ->>DE: receive(WorkerTaskResult)
        DE->>ExecSvc: process with result
    end
```

**Execution Lifecycle: Flow from trigger to completion**

Sources: [core/src/main/java/io/kestra/core/models/executions/Execution.java:151-218](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:137-175](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:135-174]()

### Execution States

The `State` class defines the execution and task run lifecycle.

| State | Type | Description |
|-------|------|-------------|
| `CREATED` | Initial | Execution created, waiting to be processed. |
| `RUNNING` | Running | Task or flow actively executing [executor/src/main/java/io/kestra/executor/ExecutorService.java:154-154](). |
| `PAUSED` | Paused | Execution paused, awaiting resume. |
| `SUCCESS` | Terminal | Execution completed successfully [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:107-107](). |
| `FAILED` | Terminal | Execution failed [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:139-139](). |
| `QUEUED` | Concurrency | Execution is queued due to concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:129-129](). |

Sources: [core/src/main/java/io/kestra/core/models/flows/State.java:1-50](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:129-129]()

## Queue and Messaging Infrastructure

The Backend Core uses specialized queues to coordinate distributed execution. All queues implement `DispatchQueueInterface<T>` or `BroadcastQueueInterface<T>`.

| Queue Name | Message Type | Purpose |
|------------|--------------|---------|
| `executionQueue` | `Execution` | Main execution lifecycle events [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-67](). |
| `logsQueue` | `LogEntry` | Streaming logs from workers to the indexer [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:44-44](). |
| `killQueue` | `ExecutionKilled` | Execution termination requests [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:81-81](). |
| `workerJobQueue` | `WorkerJob` | Jobs dispatched from the executor to workers [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:69-69](). |
| `workerTaskResultQueue` | `WorkerTaskResult` | Results from workers back to the executor [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:79-79](). |
| `triggerEventQueue` | `TriggerEvent` | Events related to trigger evaluation and scheduling [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:114-114](). |

Sources: [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:44-102](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-114]()

## Data Models

### Execution Model
The `Execution` class represents a single workflow execution instance [core/src/main/java/io/kestra/core/models/executions/Execution.java:56-56](). It contains the state, task runs, and inputs/outputs.

```java
// core/src/main/java/io/kestra/core/models/executions/Execution.java:56-138
public class Execution implements SoftDeletable<Execution>, TenantInterface, HasUID, DispatchEvent {
    String id;
    String namespace;
    String flowId;
    Integer flowRevision;
    List<TaskRun> taskRunList;
    Map<String, Object> inputs;
    Map<String, Object> outputs;
    State state;
    ExecutionTrigger trigger;
    // ...
}
```

### Metrics and Monitoring
Kestra exposes extensive metrics through the `MetricRegistry` for both Workers and the Controller infrastructure.

| Metric Name | Description |
|-------------|-------------|
| `worker.running.count` | Number of tasks currently running inside the Worker [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:39-40](). |
| `controller.job.dispatched.total` | Total number of jobs dispatched to workers [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:78-79](). |
| `executor.execution.queued.count` | Number of executions queued due to concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:130-132](). |

Sources: [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:31-88](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:130-132]()

## Build and Dependency Management

The project uses a Gradle multi-module structure with a centralized Platform BOM (Bill of Materials).

- **Platform BOM**: Defined in `platform/build.gradle`, it manages versions for all internal and external dependencies [platform/build.gradle:1-125]().
- **Core Module**: The `core` module contains the primary domain models and runner interfaces [core/build.gradle:16-55]().
- **Executor Module**: Contains the default orchestration logic [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-56]().

Sources: [platform/build.gradle:1-125](), [core/build.gradle:1-97](), [build.gradle:88-186]()

---

# Page: Execution Orchestration

# Execution Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/models/executions/Execution.java](core/src/main/java/io/kestra/core/models/executions/Execution.java)
- [core/src/main/java/io/kestra/core/models/executions/TaskRun.java](core/src/main/java/io/kestra/core/models/executions/TaskRun.java)
- [core/src/main/java/io/kestra/core/models/flows/State.java](core/src/main/java/io/kestra/core/models/flows/State.java)
- [core/src/main/java/io/kestra/core/runners/ExecutableUtils.java](core/src/main/java/io/kestra/core/runners/ExecutableUtils.java)
- [core/src/main/java/io/kestra/core/runners/Executor.java](core/src/main/java/io/kestra/core/runners/Executor.java)
- [core/src/main/java/io/kestra/core/runners/FlowableUtils.java](core/src/main/java/io/kestra/core/runners/FlowableUtils.java)
- [core/src/main/java/io/kestra/core/runners/Services.java](core/src/main/java/io/kestra/core/runners/Services.java)
- [core/src/main/java/io/kestra/core/services/ExecutionService.java](core/src/main/java/io/kestra/core/services/ExecutionService.java)
- [core/src/main/java/io/kestra/core/services/TaskOutputService.java](core/src/main/java/io/kestra/core/services/TaskOutputService.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Loop.java](core/src/main/java/io/kestra/plugin/core/flow/Loop.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Subflow.java](core/src/main/java/io/kestra/plugin/core/flow/Subflow.java)
- [core/src/test/java/io/kestra/core/models/executions/ExecutionTest.java](core/src/test/java/io/kestra/core/models/executions/ExecutionTest.java)
- [core/src/test/java/io/kestra/core/runners/AbstractRunnerConcurrencyTest.java](core/src/test/java/io/kestra/core/runners/AbstractRunnerConcurrencyTest.java)
- [core/src/test/java/io/kestra/core/runners/AbstractRunnerRetryTest.java](core/src/test/java/io/kestra/core/runners/AbstractRunnerRetryTest.java)
- [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java](core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java)
- [core/src/test/java/io/kestra/core/runners/ExecutionServiceTest.java](core/src/test/java/io/kestra/core/runners/ExecutionServiceTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowConcurrencyCaseTest.java](core/src/test/java/io/kestra/core/runners/FlowConcurrencyCaseTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowableUtilsTest.java](core/src/test/java/io/kestra/core/runners/FlowableUtilsTest.java)
- [core/src/test/java/io/kestra/core/runners/RestartCaseTest.java](core/src/test/java/io/kestra/core/runners/RestartCaseTest.java)
- [core/src/test/java/io/kestra/core/runners/ServicesTest.java](core/src/test/java/io/kestra/core/runners/ServicesTest.java)
- [core/src/test/java/io/kestra/core/serializers/YamlParserTest.java](core/src/test/java/io/kestra/core/serializers/YamlParserTest.java)
- [core/src/test/java/io/kestra/core/services/TaskOutputServiceTest.java](core/src/test/java/io/kestra/core/services/TaskOutputServiceTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java](core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/LoopTest.java](core/src/test/java/io/kestra/plugin/core/flow/LoopTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/RetryCaseTest.java](core/src/test/java/io/kestra/plugin/core/flow/RetryCaseTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/SubflowTest.java](core/src/test/java/io/kestra/plugin/core/flow/SubflowTest.java)
- [core/src/test/resources/flows/invalids/if-without-condition.yaml](core/src/test/resources/flows/invalids/if-without-condition.yaml)
- [core/src/test/resources/flows/valids/flow-concurrency-cancel-pause.yml](core/src/test/resources/flows/valids/flow-concurrency-cancel-pause.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-queue-killed-after-execution.yml](core/src/test/resources/flows/valids/flow-concurrency-queue-killed-after-execution.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-queue-killed.yml](core/src/test/resources/flows/valids/flow-concurrency-queue-killed.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-queue-pause.yml](core/src/test/resources/flows/valids/flow-concurrency-queue-pause.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-sla-assert-cancel.yml](core/src/test/resources/flows/valids/flow-concurrency-sla-assert-cancel.yml)
- [core/src/test/resources/flows/valids/labels-deserialization.yaml](core/src/test/resources/flows/valids/labels-deserialization.yaml)
- [core/src/test/resources/flows/valids/loop-outputs-auto.yaml](core/src/test/resources/flows/valids/loop-outputs-auto.yaml)
- [core/src/test/resources/flows/valids/loop-outputs-store.yaml](core/src/test/resources/flows/valids/loop-outputs-store.yaml)
- [core/src/test/resources/flows/valids/loop-until-restart.yaml](core/src/test/resources/flows/valids/loop-until-restart.yaml)
- [core/src/test/resources/flows/valids/loop-values-from-uri.yaml](core/src/test/resources/flows/valids/loop-values-from-uri.yaml)
- [executor/src/main/java/io/kestra/executor/ConcurrencySlotReleaseProcessor.java](executor/src/main/java/io/kestra/executor/ConcurrencySlotReleaseProcessor.java)
- [executor/src/main/java/io/kestra/executor/DefaultExecutor.java](executor/src/main/java/io/kestra/executor/DefaultExecutor.java)
- [executor/src/main/java/io/kestra/executor/ExecutorContext.java](executor/src/main/java/io/kestra/executor/ExecutorContext.java)
- [executor/src/main/java/io/kestra/executor/ExecutorService.java](executor/src/main/java/io/kestra/executor/ExecutorService.java)
- [executor/src/main/java/io/kestra/executor/KillSwitchActionService.java](executor/src/main/java/io/kestra/executor/KillSwitchActionService.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java)
- [executor/src/test/java/io/kestra/executor/AbstractScopedConcurrencyLimitStateStoreTest.java](executor/src/test/java/io/kestra/executor/AbstractScopedConcurrencyLimitStateStoreTest.java)
- [executor/src/test/java/io/kestra/executor/ConcurrencySlotReleaseProcessorTest.java](executor/src/test/java/io/kestra/executor/ConcurrencySlotReleaseProcessorTest.java)
- [executor/src/test/java/io/kestra/executor/ExecutorContextTest.java](executor/src/test/java/io/kestra/executor/ExecutorContextTest.java)
- [executor/src/test/java/io/kestra/executor/KillSwitchActionServiceTest.java](executor/src/test/java/io/kestra/executor/KillSwitchActionServiceTest.java)
- [executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java](executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerRunnerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerRunnerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerTest.java)

</details>



This page documents the execution orchestration system in Kestra, which is responsible for coordinating the execution of workflows from creation through completion. This includes the queue-based architecture, state transitions, worker coordination, and concurrency management.

For information about the HTTP API endpoints that trigger executions, see [Execution API and Webhooks](). For details on input validation and resolution, see [Input Resolution and Validation](). For persistence mechanisms, see [Data Persistence Layer]().

## Architecture Overview

The execution orchestration system follows an event-driven, queue-based architecture centered around the `Executor` implementation, which acts as the main orchestrator. Executions flow through a series of queues, with workers consuming task jobs and returning results asynchronously.

### Core Components

```mermaid
graph TB
    subgraph "Orchestration Layer"
        DefaultExecutor["DefaultExecutor<br/>(Main Orchestrator)"]
        ExecutorService["ExecutorService<br/>(Flow Processing Logic)"]
        FlowableUtils["FlowableUtils<br/>(Task Graph Traversal)"]
    end
    
    subgraph "Queue System"
        ExecutionQueue["executionQueue"]
        WorkerJobQueue["workerJobQueue"]
        WorkerTaskResultQueue["workerTaskResultQueue"]
        KillQueue["killQueue"]
        SubflowResultQueue["subflowExecutionResultQueue"]
        SubflowEndQueue["subflowExecutionEndQueue"]
    end
    
    subgraph "Worker Layer"
        Worker1["Worker Instance 1"]
        WorkerN["Worker Instance N"]
    end
    
    subgraph "Storage Layer"
        ExecutionStateStore["ExecutionStateStore"]
        ConcurrencyLimitStore["ConcurrencyLimitStore"]
    end
    
    ExecutionQueue --> DefaultExecutor
    WorkerTaskResultQueue --> DefaultExecutor
    KillQueue --> DefaultExecutor
    SubflowResultQueue --> DefaultExecutor
    SubflowEndQueue --> DefaultExecutor
    
    DefaultExecutor --> ExecutorService
    ExecutorService --> FlowableUtils
    
    DefaultExecutor --> WorkerJobQueue
    WorkerJobQueue --> Worker1
    WorkerJobQueue --> WorkerN
    Worker1 --> WorkerTaskResultQueue
    WorkerN --> WorkerTaskResultQueue
    
    DefaultExecutor --> ExecutionStateStore
    DefaultExecutor --> ConcurrencyLimitStore
```

Sources: [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-92](), [core/src/main/java/io/kestra/core/runners/FlowableUtils.java:34-80](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:58-106]()

## DefaultExecutor - The Central Orchestrator

`DefaultExecutor` is the primary implementation of the `Executor` interface. It coordinates the execution lifecycle by subscribing to various message queues and delegating processing to specialized handlers.

### Initialization and Queue Consumption

The executor initializes and sets up subscribers for all relevant queues, using specialized message handlers to process incoming events:

```mermaid
graph LR
    DefaultExecutor["DefaultExecutor"]
    
    DefaultExecutor --> EH["ExecutionEventMessageHandler"]
    DefaultExecutor --> WH["WorkerTaskResultMessageHandler"]
    DefaultExecutor --> KH["ExecutionKilledExecutionMessageHandler"]
    DefaultExecutor --> SH["SubflowExecutionResultMessageHandler"]
    DefaultExecutor --> SEH["SubflowExecutionEndMessageHandler"]
    DefaultExecutor --> LHEH["LoopExecutionEventMessageHandler"]
    
    EH --> ExecutionExecutorService["executionExecutorService<br/>(thread pool)"]
    WH --> WorkerTaskResultExecutorService["workerTaskResultExecutorService<br/>(thread pool)"]
```

Sources: [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:139-146](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:161-172]()

The executor uses two dedicated thread pools to process messages:
- **executionExecutorService**: Handles core execution state transitions and flow logic.
- **workerTaskResultExecutorService**: Processes results returning from workers.

The number of threads defaults to the allocated CPU cores or a minimum of 4. [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:167-169]()

## Queue System

The execution orchestration uses multiple specialized queues to coordinate different aspects of workflow execution:

| Queue Name | Purpose | Message Type |
|------------|---------|--------------|
| `executionQueue` | Execution state changes and flow events | `Execution` |
| `workerTaskResultQueue` | Results from worker task execution | `WorkerTaskResult` |
| `killQueue` | Kill execution requests | `ExecutionKilled` |
| `subflowExecutionResultQueue` | Results from subflow tasks | `SubflowExecutionResult` |
| `subflowExecutionEndQueue` | Subflow execution completion events | `SubflowExecutionEnd` |
| `executionCommandQueue` | Commands to control executions (e.g. pause/resume) | `ExecutionCommand` |
| `loopExecutionEventQueue` | Events related to loop task iterations | `LoopExecutionEvent` |

Sources: [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-88]()

## Execution Lifecycle

An execution progresses through multiple states from creation to termination.

### Execution States

The `State.Type` enum defines all possible execution states:

| State | Description | Is Terminal |
|-------|-------------|-------------|
| `CREATED` | Initial state | No |
| `RUNNING` | Execution is running | No |
| `PAUSED` | Execution paused (e.g. for approval) | No |
| `QUEUED` | Waiting for concurrency slot | No |
| `SUCCESS` | Completed successfully | Yes |
| `FAILED` | Execution failed | Yes |
| `KILLING` | Kill requested and in progress | No |
| `KILLED` | Execution killed | Yes |
| `WARNING` | Completed with warnings | Yes |

Sources: [core/src/main/java/io/kestra/core/models/flows/State.java:246-270]()

### State Transition Logic

Executions are created using factory methods in the `Execution` class. A new execution starts in the `CREATED` state. [core/src/main/java/io/kestra/core/models/executions/Execution.java:202-212]()

The `ExecutorService` manages the core logic for transitioning an execution through its lifecycle, including handling restarts, completions, and the next tasks to be executed. [executor/src/main/java/io/kestra/executor/ExecutorService.java:137-176]()

## Concurrency Management

Kestra supports limiting the number of concurrent executions for a specific flow. This is handled by the `ExecutorService.processExecutionRunning()` method.

When an execution is triggered, the executor checks the `Concurrency` configuration:
- **QUEUE**: If the limit is reached, the execution state is set to `QUEUED`. [executor/src/main/java/io/kestra/executor/ExecutorService.java:122-136]()
- **CANCEL**: The execution is set to `CANCELLED`. [executor/src/main/java/io/kestra/executor/ExecutorService.java:137-139]()
- **FAIL**: The execution is set to `FAILED`. [executor/src/main/java/io/kestra/executor/ExecutorService.java:140-146]()

Sources: [executor/src/main/java/io/kestra/executor/ExecutorService.java:113-149]()

## Worker Coordination

Workers are services responsible for executing tasks. They track running jobs and return results to the executor.

### Task Execution Flow

1. The `ExecutorService` identifies a task to run and prepares a `WorkerTask`.
2. The `DefaultExecutor` emits this task to the `workerJobQueue`.
3. A Worker consumes the job, executes it, and returns a `WorkerTaskResult` via the `workerTaskResultQueue`. [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:76-77]()
4. The `WorkerTaskResultMessageHandler` in the executor processes the result and updates the `Execution` state. [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:141-142]()

## Subflow Handling

Subflows allow a flow to execute another flow as a task. This is primarily handled by the `ExecutableUtils` class.

### Subflow Execution Result

When a subflow completes, the `SubflowExecutionResult` is created, containing the child execution's outputs and state, which is then mapped back to the parent `TaskRun`. [core/src/main/java/io/kestra/core/runners/ExecutableUtils.java:56-63]()

### Subflow Restart Behavior

If a parent flow is restarted, the system can search for existing child executions to determine whether to restart them or create new ones, depending on the `RestartBehavior` (e.g., `RETRY_FAILED`). [core/src/main/java/io/kestra/core/runners/ExecutableUtils.java:92-128]()

## Flow Processing Logic

`FlowableUtils` contains the core logic for traversing the task graph.

### Sequential Task Resolution

`resolveSequentialNexts` determines the next task in a list of tasks by checking the status of previous task runs in the execution. [core/src/main/java/io/kestra/core/runners/FlowableUtils.java:39-110]()

### State Resolution

`resolveState` evaluates the overall state of a group of tasks to determine if the parent container (like a `Sequential` task) has finished. [core/src/main/java/io/kestra/core/runners/FlowableUtils.java:182-190]()

## Diagram: Execution to Code Mapping

This diagram maps the natural language concepts of execution orchestration to specific classes and methods.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Trigger["Trigger Workflow"]
        Step["Execute Step"]
        Wait["Wait for Subflow"]
        Finish["Finish Workflow"]
    end

    subgraph "Code Entity Space"
        EC["Execution.newExecution()"]
        ES["ExecutorService.process()"]
        WT["WorkerTaskResultMessageHandler"]
        EU["ExecutableUtils.subflowExecution()"]
        FU["FlowableUtils.resolveSequentialNexts()"]
    end

    Trigger --> EC
    Trigger --> ES
    Step --> WT
    Wait --> EU
    Finish --> FU
```

Sources: [core/src/main/java/io/kestra/core/models/executions/Execution.java:151](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:137](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:141](), [core/src/main/java/io/kestra/core/runners/ExecutableUtils.java:65](), [core/src/main/java/io/kestra/core/runners/FlowableUtils.java:39]()

---

# Page: Execution API and Webhooks

# Execution API and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/async/AsyncOperationsConfiguration.java](core/src/main/java/io/kestra/core/async/AsyncOperationsConfiguration.java)
- [core/src/main/java/io/kestra/core/http/HttpRequest.java](core/src/main/java/io/kestra/core/http/HttpRequest.java)
- [core/src/main/java/io/kestra/core/models/executions/Execution.java](core/src/main/java/io/kestra/core/models/executions/Execution.java)
- [core/src/main/java/io/kestra/core/models/executions/TaskRun.java](core/src/main/java/io/kestra/core/models/executions/TaskRun.java)
- [core/src/main/java/io/kestra/core/models/flows/State.java](core/src/main/java/io/kestra/core/models/flows/State.java)
- [core/src/main/java/io/kestra/core/queues/QueueSubscriber.java](core/src/main/java/io/kestra/core/queues/QueueSubscriber.java)
- [core/src/main/java/io/kestra/core/runners/Executor.java](core/src/main/java/io/kestra/core/runners/Executor.java)
- [core/src/main/java/io/kestra/core/runners/FlowableUtils.java](core/src/main/java/io/kestra/core/runners/FlowableUtils.java)
- [core/src/main/java/io/kestra/core/services/ExecutionService.java](core/src/main/java/io/kestra/core/services/ExecutionService.java)
- [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java](core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java)
- [core/src/main/java/io/kestra/core/services/LogStreamingService.java](core/src/main/java/io/kestra/core/services/LogStreamingService.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/AbstractWebhookTrigger.java](core/src/main/java/io/kestra/plugin/core/trigger/AbstractWebhookTrigger.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java](core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/WebhookContext.java](core/src/main/java/io/kestra/plugin/core/trigger/WebhookContext.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/WebhookInputRenderException.java](core/src/main/java/io/kestra/plugin/core/trigger/WebhookInputRenderException.java)
- [core/src/test/java/io/kestra/core/models/executions/ExecutionTest.java](core/src/test/java/io/kestra/core/models/executions/ExecutionTest.java)
- [core/src/test/java/io/kestra/core/runners/ExecutionServiceTest.java](core/src/test/java/io/kestra/core/runners/ExecutionServiceTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowableUtilsTest.java](core/src/test/java/io/kestra/core/runners/FlowableUtilsTest.java)
- [core/src/test/java/io/kestra/core/runners/RestartCaseTest.java](core/src/test/java/io/kestra/core/runners/RestartCaseTest.java)
- [core/src/test/java/io/kestra/core/serializers/YamlParserTest.java](core/src/test/java/io/kestra/core/serializers/YamlParserTest.java)
- [core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceDispatchTest.java](core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceDispatchTest.java)
- [core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceTest.java](core/src/test/java/io/kestra/core/services/ExecutionStreamingServiceTest.java)
- [core/src/test/java/io/kestra/core/validations/WebhookTest.java](core/src/test/java/io/kestra/core/validations/WebhookTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/LoopTest.java](core/src/test/java/io/kestra/plugin/core/flow/LoopTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/WebhookBuilderTest.java](core/src/test/java/io/kestra/plugin/core/trigger/WebhookBuilderTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/WebhookTestPlugin.java](core/src/test/java/io/kestra/plugin/core/trigger/WebhookTestPlugin.java)
- [core/src/test/resources/flows/invalids/if-without-condition.yaml](core/src/test/resources/flows/invalids/if-without-condition.yaml)
- [core/src/test/resources/flows/valids/labels-deserialization.yaml](core/src/test/resources/flows/valids/labels-deserialization.yaml)
- [core/src/test/resources/flows/valids/loop-outputs-auto.yaml](core/src/test/resources/flows/valids/loop-outputs-auto.yaml)
- [core/src/test/resources/flows/valids/loop-outputs-store.yaml](core/src/test/resources/flows/valids/loop-outputs-store.yaml)
- [core/src/test/resources/flows/valids/loop-until-restart.yaml](core/src/test/resources/flows/valids/loop-until-restart.yaml)
- [core/src/test/resources/flows/valids/loop-values-from-uri.yaml](core/src/test/resources/flows/valids/loop-values-from-uri.yaml)
- [core/src/test/resources/flows/valids/webhook-no-body.yaml](core/src/test/resources/flows/valids/webhook-no-body.yaml)
- [core/src/test/resources/flows/valids/webhook-plugin.yaml](core/src/test/resources/flows/valids/webhook-plugin.yaml)
- [core/src/test/resources/flows/valids/webhook-store-body.yaml](core/src/test/resources/flows/valids/webhook-store-body.yaml)
- [docs/architecture/METRICS_GUIDELINES.md](docs/architecture/METRICS_GUIDELINES.md)
- [queue/src/main/java/io/kestra/queue/AbstractPollingSubscriber.java](queue/src/main/java/io/kestra/queue/AbstractPollingSubscriber.java)
- [queue/src/main/java/io/kestra/queue/AbstractQueue.java](queue/src/main/java/io/kestra/queue/AbstractQueue.java)
- [queue/src/main/java/io/kestra/queue/AbstractSubscriber.java](queue/src/main/java/io/kestra/queue/AbstractSubscriber.java)
- [queue/src/main/java/io/kestra/queue/MonitoredQueueSubscriber.java](queue/src/main/java/io/kestra/queue/MonitoredQueueSubscriber.java)
- [queue/src/main/java/io/kestra/queue/QueueConfiguration.java](queue/src/main/java/io/kestra/queue/QueueConfiguration.java)
- [queue/src/main/java/io/kestra/queue/QueueService.java](queue/src/main/java/io/kestra/queue/QueueService.java)
- [queue/src/test/java/io/kestra/queue/AbstractDispatchQueueTest.java](queue/src/test/java/io/kestra/queue/AbstractDispatchQueueTest.java)
- [queue/src/test/java/io/kestra/queue/AbstractPollingSubscriberTest.java](queue/src/test/java/io/kestra/queue/AbstractPollingSubscriberTest.java)
- [queue/src/test/java/io/kestra/queue/AbstractSubscriberTest.java](queue/src/test/java/io/kestra/queue/AbstractSubscriberTest.java)
- [queue/src/test/java/io/kestra/queue/MonitoredQueueSubscriberTest.java](queue/src/test/java/io/kestra/queue/MonitoredQueueSubscriberTest.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java)
- [webserver/src/main/java/io/kestra/webserver/services/ExecutionDependenciesStreamingService.java](webserver/src/main/java/io/kestra/webserver/services/ExecutionDependenciesStreamingService.java)
- [webserver/src/main/java/io/kestra/webserver/services/MicronautHttpService.java](webserver/src/main/java/io/kestra/webserver/services/MicronautHttpService.java)
- [webserver/src/main/java/io/kestra/webserver/services/WebhookBodyService.java](webserver/src/main/java/io/kestra/webserver/services/WebhookBodyService.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerRunnerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerRunnerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExecutionControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/WebhookPluginTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/WebhookPluginTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/WebhookRoutingTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/WebhookRoutingTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ExecutionDependenciesStreamingServiceDispatchTest.java](webserver/src/test/java/io/kestra/webserver/services/ExecutionDependenciesStreamingServiceDispatchTest.java)
- [worker/src/main/java/io/kestra/worker/WorkerLoop.java](worker/src/main/java/io/kestra/worker/WorkerLoop.java)

</details>



This page documents the Execution API and Webhooks system in Kestra. It covers the `ExecutionController` REST endpoints, the logic for triggering flows via webhooks, the `WebhookService` orchestration layer, and real-time execution monitoring via Server-Sent Events (SSE).

---

## ExecutionController REST API

The `ExecutionController` is the primary entry point for managing executions via HTTP. It handles search, retrieval, creation, and lifecycle commands (kill, resume, replay).

**Sources:** [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:156-157]()

### Key Dependencies and Services

The controller coordinates several core services to handle execution logic:

| Service | Role |
|---------|------|
| `ExecutionRepositoryInterface` | Data access for execution state and history [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:65-66]() |
| `ExecutionService` | Business logic for state transitions (restart, replay, resume) [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:169-170]() |
| `FlowInputOutput` | Processing of flow inputs and file uploads [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:163-164]() |
| `ExecutionStreamingService` | Managing SSE subscribers for real-time updates [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:171-172]() |
| `DispatchQueueInterface<ExecutionCommand>` | The `executionCommandQueue` used to dispatch execution commands [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:181-182]() |

**Sources:** [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:65-78]()

### Core API Operations

#### 1. Execution Search and Retrieval
The API supports complex filtering via `QueryFilter`. The `/search` endpoint maps query parameters to repository filters.
- **Search:** `GET /api/v1/{tenant}/executions/search` [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:230-234]()
- **Retrieval:** `GET /api/v1/{tenant}/executions/{executionId}` [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:371-374]()

#### 2. Triggering Executions
The `createExecution` method handles manual triggers. It supports:
- **Input Resolution:** Uses `flowInputOutput.readExecutionInputs()` to parse multipart data and store files [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:718-719]().
- **Wait Mechanism:** If the `wait` parameter is true, the controller uses `streamingService` to block until the execution reaches a terminal state [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:757-773]().

#### 3. State Management Commands
The controller provides endpoints to change the state of an existing execution:
- **Restart:** `POST /{executionId}/restart` - Restarts a failed execution [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:814-818]().
- **Replay:** `POST /{executionId}/replay` - Replays an execution from a specific task [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:869-873]().
- **Resume:** `POST /{executionId}/resume` - Resumes a paused execution [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:1024-1028]().
- **Kill:** `DELETE /{executionId}/kill` - Sends a kill signal via `killQueue` [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:1106-1110]().

---

## Webhook Trigger System

Webhooks allow external systems to trigger Kestra flows. The `ExecutionController` routes webhook requests to the `WebhookService`.

### Webhook Request Handling
The controller exposes POST, PUT, and GET endpoints for webhooks at `/api/v1/{tenant}/executions/webhook/{namespace}/{flowId}/{key}`.

**Execution Flow:**
1. **Flow Lookup:** Retrieves the flow definition from `flowRepository` [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:562]().
2. **Trigger Matching:** Searches the flow's triggers for an `AbstractWebhookTrigger` where the rendered `key` matches the URL [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:584-600]().
3. **Evaluation:** Delegates to the trigger's `evaluate()` method [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:619]().

**Sources:** [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:511-642]()

### AbstractWebhookTrigger and Implementations
The `AbstractWebhookTrigger` is the base class for HTTP-based triggers.
- **Key Property:** A dynamic string used to identify the webhook in the URL [core/src/main/java/io/kestra/plugin/core/trigger/AbstractWebhookTrigger.java:33-44]().
- **Evaluation:** The `evaluate(WebhookContext context)` method returns a `Mono<HttpResponse<?>>` [core/src/main/java/io/kestra/plugin/core/trigger/AbstractWebhookTrigger.java:58]().

The standard `Webhook` trigger implementation allows:
- **Waiting:** Optional `wait: true` to return flow outputs instead of just an execution ID [core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java:115-116]().
- **Custom Responses:** Configuring `responseCode` and `responseContentType` [core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java:117-118]().

**Sources:** [core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java:115-118]()

---

## WebhookService Orchestration

The `WebhookService` encapsulates the logic for creating and starting executions from webhook requests.

### Execution Creation
The `newExecution()` method performs several steps:
1. **Validation:** Checks trigger conditions via `conditionService.valid()` [core/src/main/java/io/kestra/core/services/WebhookService.java:121-124]().
2. **Input Resolution:** Renders trigger inputs and processes them through `FlowInputOutput` [core/src/main/java/io/kestra/core/services/WebhookService.java:128-136]().
3. **Tracing:** Injects OpenTelemetry `traceparent` headers into the execution labels [core/src/main/java/io/kestra/core/services/WebhookService.java:149-157]().

### Execution Dispatch
The `startExecution()` method emits the prepared `Execution` to the `executionCommandQueue` and publishes a `CrudEvent` [core/src/main/java/io/kestra/core/services/WebhookService.java:159-160]().

**Sources:** [core/src/main/java/io/kestra/core/services/WebhookService.java:95-161]()

---

## Execution Streaming (SSE)

Real-time execution monitoring is implemented using Server-Sent Events (SSE). This allows the UI or webhook clients to receive updates as they happen.

### ExecutionStreamingService
This service maintains a registry of active subscribers.
- **Subscription:** `registerSubscriber()` adds a `FluxSink` associated with an `executionId` [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java:89-95]().
- **Broadcast:** The service consumes the `executionQueue`. When an execution update arrives, it iterates through all registered sinks for that ID and emits the new state [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java:50-83]().
- **Termination:** The stream is closed when the execution reaches a terminal state (Success, Failed, etc.) [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java:70-72]().

**Sources:** [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java:32-128]()

---

## Data Flow Diagrams

### Webhook Execution Flow
This diagram shows how a webhook request moves from the controller through the service layer to the execution queue.

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant EC as "ExecutionController"
    participant WT as "Webhook Trigger (Webhook.java)"
    participant WS as "WebhookService (WebhookService.java)"
    participant FIO as "FlowInputOutput (FlowInputOutput.java)"
    participant ECQ as "executionCommandQueue (DispatchQueueInterface<ExecutionCommand>)"

    Client->>EC: "POST /webhook/{ns}/{id}/{key}"
    EC->>WT: "evaluate(WebhookContext)"
    WT->>WS: "newExecution(context, flow, trigger, output)"
    WS->>FIO: "readExecutionInputs(flow, execution, inputs)"
    FIO-->>WS: "Resolved Inputs"
    WS-->>WT: "Prepared Execution"
    WT->>WS: "startExecution(execution)"
    WS->>ECQ: "emit(Create)"
    WS-->>WT: "void"
    WT-->>EC: "HttpResponse"
    EC-->>Client: "200 OK (Execution ID)"
```
**Sources:** [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:511-642](), [core/src/main/java/io/kestra/core/services/WebhookService.java:95-161](), [core/src/main/java/io/kestra/plugin/core/trigger/Webhook.java:162-185]()

### SSE Streaming Flow
This diagram maps the code entities involved in broadcasting execution updates to HTTP clients.

```mermaid
graph TD
    subgraph "Queue System"
        EQ["executionQueue (DispatchQueueInterface<Execution>)"]
    end

    subgraph "ExecutionStreamingService (ExecutionStreamingService.java)"
        subMap["subscribers (Map<String, Map<String, FluxSink>> )"]
        consumer["Queue Consumer (@PostConstruct)"]
    end

    subgraph "ExecutionController (ExecutionController.java)"
        follow["follow() Endpoint"]
    end

    subgraph "Clients"
        UI["Vue.js UI / Webhook Waiter"]
    end

    UI -->|GET /follow/{id}| follow
    follow -->|registerSubscriber()| subMap
    EQ -->|Poll| consumer
    consumer -->|Find Sinks| subMap
    subMap -->|sink.next(Event)| UI
```
**Sources:** [core/src/main/java/io/kestra/core/services/ExecutionStreamingService.java:32-128](), [webserver/src/main/java/io/kestra/webserver/controllers/api/ExecutionController.java:757-773]()

---

## State Transition Logic

When an execution state is modified (Restart/Replay), the `ExecutionService` handles the underlying model updates.

- **Restart:** Sets the execution and specific task runs back to `RESTARTED` state. It increments histories and preserves the original execution ID unless a specific revision is requested [core/src/main/java/io/kestra/core/services/ExecutionService.java:613-640]().
- **Replay:** Similar to restart but can target a specific `taskRunId`. It resets attempts and sets the state to `RUNNING` [core/src/main/java/io/kestra/core/services/ExecutionService.java:112-148]().
- **Resume:** Transitions a `PAUSED` execution back to `RUNNING` or `RESTARTED` [core/src/main/java/io/kestra/core/services/ExecutionService.java:91-99]().

**Sources:** [core/src/main/java/io/kestra/core/services/ExecutionService.java:63-178]()

---

# Page: Input Resolution and Validation

# Input Resolution and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java](core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java)
- [core/src/main/java/io/kestra/core/models/flows/Input.java](core/src/main/java/io/kestra/core/models/flows/Input.java)
- [core/src/main/java/io/kestra/core/models/flows/Type.java](core/src/main/java/io/kestra/core/models/flows/Type.java)
- [core/src/main/java/io/kestra/core/models/flows/input/IonInput.java](core/src/main/java/io/kestra/core/models/flows/input/IonInput.java)
- [core/src/main/java/io/kestra/core/models/flows/input/MultiselectInput.java](core/src/main/java/io/kestra/core/models/flows/input/MultiselectInput.java)
- [core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java](core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java)
- [core/src/main/java/io/kestra/core/models/flows/input/ValueOption.java](core/src/main/java/io/kestra/core/models/flows/input/ValueOption.java)
- [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java](core/src/main/java/io/kestra/core/runners/FlowInputOutput.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleExpressionService.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleExpressionService.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleFunction.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/SecretFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/SecretFunction.java)
- [core/src/main/java/io/kestra/core/secret/SecretException.java](core/src/main/java/io/kestra/core/secret/SecretException.java)
- [core/src/main/java/io/kestra/core/secret/SecretNotFoundException.java](core/src/main/java/io/kestra/core/secret/SecretNotFoundException.java)
- [core/src/main/java/io/kestra/core/secret/SecretService.java](core/src/main/java/io/kestra/core/secret/SecretService.java)
- [core/src/main/java/io/kestra/core/services/ExpressionCategory.java](core/src/main/java/io/kestra/core/services/ExpressionCategory.java)
- [core/src/main/java/io/kestra/core/services/ExpressionContext.java](core/src/main/java/io/kestra/core/services/ExpressionContext.java)
- [core/src/main/java/io/kestra/core/services/ExpressionContextService.java](core/src/main/java/io/kestra/core/services/ExpressionContextService.java)
- [core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java](core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java)
- [core/src/test/java/io/kestra/core/models/flows/input/MultiselectInputTest.java](core/src/test/java/io/kestra/core/models/flows/input/MultiselectInputTest.java)
- [core/src/test/java/io/kestra/core/models/flows/input/SelectInputTest.java](core/src/test/java/io/kestra/core/models/flows/input/SelectInputTest.java)
- [core/src/test/java/io/kestra/core/models/flows/input/ValueOptionTest.java](core/src/test/java/io/kestra/core/models/flows/input/ValueOptionTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java](core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java)
- [core/src/test/java/io/kestra/core/runners/InputsTest.java](core/src/test/java/io/kestra/core/runners/InputsTest.java)
- [core/src/test/java/io/kestra/core/secret/SecretFunctionTest.java](core/src/test/java/io/kestra/core/secret/SecretFunctionTest.java)
- [core/src/test/resources/flows/valids/inputs.yaml](core/src/test/resources/flows/valids/inputs.yaml)
- [core/src/test/resources/flows/valids/secrets.yaml](core/src/test/resources/flows/valids/secrets.yaml)
- [ui/src/components/flows/FlowRun.vue](ui/src/components/flows/FlowRun.vue)
- [ui/src/components/flows/TriggerFlow.vue](ui/src/components/flows/TriggerFlow.vue)
- [ui/src/components/inputs/InputsForm.vue](ui/src/components/inputs/InputsForm.vue)
- [ui/src/utils/inputs.ts](ui/src/utils/inputs.ts)
- [ui/tests/unit/utils/inputs.spec.ts](ui/tests/unit/utils/inputs.spec.ts)
- [webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java](webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/TriggerPluginCategory.java](webserver/src/main/java/io/kestra/webserver/controllers/api/TriggerPluginCategory.java)
- [webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java](webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ExpressionContextServiceSecretsKvTest.java](webserver/src/test/java/io/kestra/webserver/services/ExpressionContextServiceSecretsKvTest.java)

</details>



## Purpose and Scope

This document explains the backend system for resolving and validating flow inputs in Kestra. It covers the input type hierarchy, dependency resolution, expression rendering, validation flow, file upload handling, and secret encryption. The `FlowInputOutput` service is the central component responsible for processing inputs from HTTP requests into typed, validated values ready for execution.

For information about the frontend input forms and client-side validation, see [Input Forms and Validation](#3.5). For the REST API endpoints that receive execution requests, see [Execution API and Webhooks](#2.2).

---

## Input Type System

### Supported Input Types

Kestra supports a comprehensive set of input types for flow parameters. Each type is defined in the `Type` enum and maps to a specific implementation class via Jackson polymorphic deserialization (`@JsonSubTypes`) defined on the abstract `Input` class. This well-structured input hierarchy allows flexibility in typing and validation.

| Type Enum     | Implementation Class       | Description                                        |
|---------------|----------------------------|--------------------------------------------------|
| `STRING`      | `StringInput`              | Simple string values                              |
| `SELECT`      | `SelectInput`              | Single selection from predefined values or expressions |
| `MULTISELECT` | `MultiselectInput`         | Multiple selections from predefined values or expressions |
| `INT`         | `IntInput`                 | Integer values with optional range validation    |
| `FLOAT`       | `FloatInput`               | Floating-point numbers with optional range       |
| `BOOL`        | `BoolInput`                | Boolean switch                                   |
| `DATETIME`    | `DateTimeInput`            | ISO-8601 `Instant` values                        |
| `DATE`        | `DateInput`                | Date-only values                                 |
| `TIME`        | `TimeInput`                | Time-only values                                 |
| `DURATION`    | `DurationInput`            | ISO-8601 duration values                         |
| `FILE`        | `FileInput`                | File uploads stored internally                   |
| `URI`         | `URIInput`                 | URI or URL string with scheme validation         |
| `SECRET`      | `SecretInput`              | Encrypted string values                           |
| `JSON`        | `JsonInput`                | JSON objects or arrays                            |
| `YAML`        | `YamlInput`                | YAML structured objects                           |
| `ARRAY`       | `ArrayInput`               | Arrays with optional item types                   |
| `EMAIL`       | `EmailInput`               | Email address strings                             |

**Sources:** [core/src/main/java/io/kestra/core/models/flows/Type.java:1-44](), [core/src/main/java/io/kestra/core/models/flows/Input.java:25-56]()

---

### Input Class Hierarchy

The input type system is strongly typed and inherits from the abstract `Input<T>` class that implements the common contract for all input types. The input classes also implement interfaces for features like rendering or item typing as needed.

```mermaid
classDiagram
    class Data {
      <<interface>>
      +getId(): String
      +getType(): Type
    }

    class Input~T~ {
      <<abstract>>
      +id: String
      +type: Type
      +description: String
      +dependsOn: DependsOn
      +required: Boolean
      +defaults: Property~T~
      +prefill: Property~T~
      +displayName: String
      +validate(input: T)
    }

    class ItemTypeInterface {
      <<interface>>
      +getItemType(): Type
    }

    class RenderableInput {
      <<interface>>
      +render(renderer: Function<String, Object>): Input
    }

    Data <|-- Input
    Input <|-- StringInput
    Input <|-- IntInput
    Input <|-- FileInput
    Input <|-- SecretInput
    Input <|-- SelectInput
    Input <|-- MultiselectInput
    Input <|-- ArrayInput

    ItemTypeInterface <|.. MultiselectInput
    ItemTypeInterface <|.. ArrayInput

    RenderableInput <|.. SelectInput
    RenderableInput <|.. MultiselectInput

    class SelectInput {
      +values: List~ValueOption~
      +expression: String
      +allowCustomValue: Boolean
      +isRadio: Boolean
      +autoSelectFirst: Boolean
    }

    class MultiselectInput {
      +values: List~ValueOption~
      +expression: String
      +itemType: Type
      +autoSelectFirst: Boolean
    }
```

**Key Classes:**

- **`Input<T>`**: Abstract class encapsulating the base structure of all inputs:
  - Properties: `id`, `type`, `description`, `dependsOn` (dependencies on other inputs), `required`, `defaults` (with property expression support), and `prefill`.
  - Method: `validate(T input)` to perform type-specific validation [core/src/main/java/io/kestra/core/models/flows/Input.java:55-156]().
- **`RenderableInput`**: Interface for inputs with dynamic values that can render themselves by evaluating expressions. Implemented by select inputs that can have values generated at runtime [core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java:23-134]().
- **`ItemTypeInterface`**: Interface for inputs that have item types, like arrays and multiselects.
- **`InputAndValue`**: Class wrapping an input with its resolved value and metadata (enabled/disabled state, skipping, errors) during runtime [core/src/main/java/io/kestra/core/models/flows/input/InputAndValue.java:15-30]().

**Sources:** [core/src/main/java/io/kestra/core/models/flows/Input.java:25-156](), [core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java:23-134](), [core/src/main/java/io/kestra/core/models/flows/input/MultiselectInput.java:20-58]()

---

## Input Resolution Architecture

### Core Service: FlowInputOutput

The centerpiece of input resolution is the `FlowInputOutput` singleton service. This service manages the lifecycle of input processing in Kestra:

- Reading multipart HTTP form data (including file uploads)
- Rendering input defaults and expressions with a `RunContext`
- Performing dependency resolution to honor conditional inputs (`dependsOn`)
- Parsing and converting input values to strongly typed Java objects
- Validating inputs against constraints
- Handling encryption of secret inputs

```mermaid
graph TB
    subgraph "Entry Points"
        readExec["FlowInputOutput.readExecutionInputs()"]
        validateExec["FlowInputOutput.validateExecutionInputs()"]
    end
    
    subgraph "Internal Processing"
        readData["FlowInputOutput.readData()<br/>Reads multipart parts, handles file upload processing"]
        resolveInputs["FlowInputOutput.resolveInputs()<br/>Dependency and conditional resolution"]
        resolveValue["FlowInputOutput.resolveInputValue()<br/>Per-input resolution with default handling"]
        parseData["FlowInputOutput.parseData()<br/>Type conversion and encryption"]
    end
    
    subgraph "Supporting Services"
        storageInterface["StorageInterface<br/>Uploads files to internal storage"]
        runContextFactory["Provider<RunContextFactory><br/>Creates evaluation context for expressions"]
        encryptionService["EncryptionService<br/>Encrypts secret input values"]
        reusableInputsExpander["ReusableInputsExpander<br/>Expands reusable inputs references"]
    end
    
    readExec --> readData
    validateExec --> readData
    readData --> resolveInputs
    resolveInputs --> resolveValue
    resolveValue --> parseData
    
    readData --> storageInterface
    resolveValue --> runContextFactory
    parseData --> encryptionService
    readData --> reusableInputsExpander
```

**Core Methods:**

- `readExecutionInputs()`: Entry point for reading and resolving inputs at execution creation. It reads multipart data (including files) and processes inputs to produce typed values ready for the execution runtime [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:111-165]().
- `validateExecutionInputs()`: Similar entry for non-persisted validation (e.g., UI validation). Files are not stored but URIs are generated to emulate upload paths [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:92-101]().
- `readData()`: Processes the multipart form parts from Micronaut's `Publisher<CompletedPart>`. Files are saved, regular fields are captured as strings [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:167-180]().
- `resolveInputs()`: Resolves inputs by evaluating `dependsOn` expressions, ensuring proper ordering and skipping disabled inputs [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:245-264]().
- `resolveInputValue()`: For each input, evaluates defaults using the `RunContext`, then parses and validates the converted value [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:314-402]().
- `parseData()`: Converts raw string or generic objects to their strongly-typed Java values depending on the input `Type`, including encryption for `SecretInput` [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:440-484]().

**Sources:** [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:62-264](), [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:313-484]()

---

## Resolution Flow: From HTTP Request to Typed Values

The following sequence diagram illustrates data flow during input resolution when a flow execution is triggered via API:

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant Controller as ExecutionController
    participant FIO as FlowInputOutput
    participant Storage as StorageInterface
    participant RC as RunContext

    Client->>Controller: POST /executions/trigger (multipart/form-data)
    Controller->>FIO: readExecutionInputs(flow, execution, data)

    FIO->>FIO: readData(uploadFiles=true)
    alt File Part (CompletedFileUpload)
        FIO->>Storage: storageInterface.from(execution, inputId, filename, tempFile)
        Storage-->>FIO: URI (kestra:///...)
    else Regular form field (CompletedPart)
        FIO->>FIO: Extract field value as String
    end

    FIO->>FIO: resolveInputs()
    loop For each input respecting dependencies
        FIO->>RC: Build context with previous inputs
        alt No value provided and default exists
            FIO->>RC: Render defaults property expression
        end
        FIO->>FIO: parseData(inputType, rawValue)
        alt SecretInput
            FIO->>EncryptionService: encrypt(plaintext)
            EncryptionService-->>FIO: EncryptedString
        end
        FIO->>Input: validate(parsedValue)
    end

    FIO-->>Controller: Map<String, Object> typed inputs ready for execution
```

Key details:

- File uploads are streamed and stored before input resolution.
- Inputs are resolved respecting conditional enabling with `dependsOn`. Disabled inputs are skipped during resolution.
- Defaults that are expressions are rendered in the context of the current resolved inputs.
- Secret inputs are encrypted transparently.
- Parsing converts all values to concrete Java types matching the input's expected type.
- Validation errors in any input throw exceptions that are aggregated to inform callers.

**Sources:** [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:92-180](), [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:245-402]()

---

## File Upload Handling

### File Input Processing

File inputs are identified by multipart parts of type `CompletedFileUpload` during `readData()`. Kestra treats the multipart part name as the input `id`. File data is saved into the backend storage, and their resolved value is the internal URI pointing to the saved file.

```mermaid
sequenceDiagram
    participant Client as HTTP Client
    participant FIO as FlowInputOutput
    participant Storage as StorageInterface

    Client->>FIO: CompletedFileUpload (part name = inputId)

    alt File upload mode (uploadFiles == true)
        FIO->>FIO: Create temp file with content
        FIO->>Storage: storageInterface.from(execution, inputId, filename, tempFile)
        Storage-->>FIO: URI (kestra:///...)
    else Validation mode (uploadFiles == false)
        FIO->>FIO: Create URI via StorageContext without saving
        FIO->>FIO: fileUpload.discard()
    end

    FIO-->>FIO: Map entry (inputId -> URI)
```

- Files are uploaded to a storage path unique for the execution in the pattern:
  `kestra://{namespace}/{flowId}/executions/{executionId}/inputs/{inputId}/{filename}`.
- During validation (no persistent storage), files are discarded but URI is synthesized to simulate the expected storage path.

**Sources:** [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:167-180]()

---

## Secret Input Encryption

### Encryption Process

Secret input values (`SecretInput`) are encrypted transparently before being stored in execution inputs. `FlowInputOutput` calls the `EncryptionService` to encrypt plain text secrets, which are then represented as `EncryptedString` objects internally.

```mermaid
sequenceDiagram
    participant FIO as FlowInputOutput
    participant EncryptionService as EncryptionService
    participant SecretInput as SecretInput

    FIO->>SecretInput: validate(plaintext value)
    FIO->>EncryptionService: encrypt(plaintext)
    EncryptionService-->>FIO: encrypted String
    FIO->>FIO: Wrap value in EncryptedString object
```

- Secret validation occurs on the plaintext before encryption.
- The encrypted secrets stored in executions ensure sensitive data remains protected.
- Decryption and usage occur later during task execution or Pebble rendering.

**Sources:** [core/src/main/java/io/kestra/core/models/flows/input/SecretInput.java:36-40](), [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:464-473]()

---

## Type Parsing and Validation

### Type Conversion Logic

The `parseType()` method in `FlowInputOutput` performs conversions from raw input values (strings, maps, objects) to strongly typed Java objects according to the input's type.

| Input Type  | Conversion Mechanism                                                                                   |
|-------------|-----------------------------------------------------------------------------------------------------|
| `INT`       | `Integer.valueOf(string)`                                                                            |
| `FLOAT`     | `Float.valueOf(string)`                                                                              |
| `DATETIME`  | `Instant.parse(string)`                                                                              |
| `DATE`      | `LocalDate.parse(string)`                                                                            |
| `TIME`      | `LocalTime.parse(string)`                                                                            |
| `DURATION`  | `Duration.parse(string)`                                                                             |
| `JSON`      | Using Jackson JSON mapper to convert to `Map` or `List`                                              |
| `YAML`      | Using Jackson YAML mapper to parse YAML to `Map` or `List`                                           |
| `ARRAY`     | Jackson mapper to list with each element cast to appropriate item type                               |
| `SECRET`    | Calls `EncryptionService.encrypt()` to obtain encrypted value (`EncryptedString`)                    |
| `FILE`      | Represents stored file as a `URI` pointing to the internal storage location                          |

Validation is done after conversion by calling the input's `validate()` method implemented in each concrete subclass.

Errors during parsing or validation result in `InputOutputValidationException` being thrown and propagated.

**Sources:** [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:443-484](), [core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java:70-83]()

---

## Validation Flow

### Dependency and Conditional Resolution

Inputs can specify `dependsOn` with two components:

- A list of other input IDs on which this input depends.
- A Pebble expression that must evaluate to `true` for the input to be enabled.

`FlowInputOutput.resolveInputs()` uses these to build a dependency graph and determine the enabled state of each input in the given context of input values.

Inputs with a `dependsOn` condition evaluating to `false` are marked disabled and excluded from validation and execution.

Validation occurs on enabled inputs only.

```mermaid
flowchart TD
    subgraph ResolveInputsExecution
    A[All Inputs List] --> B[Expand FORM Inputs to Leaves]
    B --> C[Build Dependency Graph]
    C --> D[Topological Sort Inputs]
    D --> E{For each Input}
    E --> |DependsOn is present| F[Evaluate dependsOn Expression]
    F --> |true| G[Enable Input and Resolve Value]
    F --> |false| H[Disable Input and Skip Validation]
    E --> |No dependsOn| G
    G --> I[Parse Value, Validate]
    I --> J[Add to Resolved Values]
    end
```

This guarantees inputs are interpolated and validated in correct order respecting dependencies.

**Sources:** [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:245-264]()

---

## Frontend Integration

The Vue.js frontend dynamically generates forms for input based on the flow's input definitions and handles client-side validation and input state.

- `InputsForm.vue` renders input components according to input types, e.g., `KsDatePicker` for `DATETIME` and `KsInput` with type `password` for `SECRET`.
- File inputs are handled with standard file upload inputs; file contents are encoded in multipart form data.
- The frontend supports radio groups, selects, multiselects, toggles, number inputs, and more, according to input type properties.
- Client-side validation mirrors server-side to catch errors early, but full validation is always performed backend-side.
  
Form values are submitted as multipart form data to the API. The backend receives this data, persists files, applies input defaults, resolves expressions, validates, and encrypts secrets if needed.

**Sources:** [ui/src/components/inputs/InputsForm.vue:1-153](), [ui/src/components/flows/FlowRun.vue:20-110]()

---

# Summary

Kestra’s `FlowInputOutput` service orchestrates the complex process of reading, resolving, validating, and encrypting inputs supplied when executing a flow. Its key features include:

- Supporting a rich input type hierarchy with dynamic expressions and dependency-based enabling
- Handling multipart HTTP request data, including file uploads to internal storage, with consistent URI referencing
- Rendering default values and expressions in a runtime context using `RunContext`
- Validating input data with type-specific rules and raising detailed validation exceptions
- Encrypting secret inputs before storage to protect sensitive values

The frontend complements this by dynamically rendering input forms, enforcing client-side validation, and submitting inputs properly encoded for the backend processor.

---

# Sources

- core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:59-484  
- core/src/main/java/io/kestra/core/models/flows/Input.java:25-156  
- core/src/main/java/io/kestra/core/models/flows/input/SelectInput.java:23-134  
- core/src/main/java/io/kestra/core/models/flows/input/MultiselectInput.java:20-58  
- core/src/main/java/io/kestra/core/models/flows/input/InputAndValue.java:15-30  
- core/src/main/java/io/kestra/core/models/flows/input/SecretInput.java:30-41  
- core/src/main/java/io/kestra/core/exceptions/InputOutputValidationException.java:15-38  
- core/src/main/java/io/kestra/core/secret/SecretService.java:22-98  
- ui/src/components/inputs/InputsForm.vue:1-153  
- ui/src/components/flows/FlowRun.vue:16-110

---

# Page: Data Persistence Layer

# Data Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/models/QueryFilter.java](core/src/main/java/io/kestra/core/models/QueryFilter.java)
- [core/src/main/java/io/kestra/core/repositories/ExecutionRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/ExecutionRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/FlowRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/FlowRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/repositories/TriggerRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/TriggerRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/runners/DefaultFlowMetaStore.java](core/src/main/java/io/kestra/core/runners/DefaultFlowMetaStore.java)
- [core/src/main/java/io/kestra/core/runners/ExecutionLogMetaStore.java](core/src/main/java/io/kestra/core/runners/ExecutionLogMetaStore.java)
- [core/src/main/java/io/kestra/core/runners/FlowMetaStoreInterface.java](core/src/main/java/io/kestra/core/runners/FlowMetaStoreInterface.java)
- [core/src/main/java/io/kestra/core/runners/FlowMetaStores.java](core/src/main/java/io/kestra/core/runners/FlowMetaStores.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/ErrorLogsFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/ErrorLogsFunction.java)
- [core/src/main/java/io/kestra/core/services/FlowParsingService.java](core/src/main/java/io/kestra/core/services/FlowParsingService.java)
- [core/src/main/java/io/kestra/core/utils/RetryUtils.java](core/src/main/java/io/kestra/core/utils/RetryUtils.java)
- [core/src/test/java/io/kestra/core/models/QueryFilterTest.java](core/src/test/java/io/kestra/core/models/QueryFilterTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractFlowRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractFlowRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractMetricRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractMetricRepositoryTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractTriggerRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractTriggerRepositoryTest.java)
- [core/src/test/java/io/kestra/core/runners/DefaultExecutionLogMetaStoreTest.java](core/src/test/java/io/kestra/core/runners/DefaultExecutionLogMetaStoreTest.java)
- [core/src/test/java/io/kestra/core/runners/DefaultFlowMetaStoreTest.java](core/src/test/java/io/kestra/core/runners/DefaultFlowMetaStoreTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/ErrorLogsFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/ErrorLogsFunctionTest.java)
- [core/src/test/java/io/kestra/core/utils/RetryUtilsTest.java](core/src/test/java/io/kestra/core/utils/RetryUtilsTest.java)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2ExecutionRepositoryService.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2ExecutionRepositoryService.java)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowRepository.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowRepository.java)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowRepositoryService.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowRepositoryService.java)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2Repository.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2Repository.java)
- [jdbc-h2/src/main/java/io/kestra/runner/h2/H2Functions.java](jdbc-h2/src/main/java/io/kestra/runner/h2/H2Functions.java)
- [jdbc-h2/src/test/java/io/kestra/runner/h2/H2FunctionsTest.java](jdbc-h2/src/test/java/io/kestra/runner/h2/H2FunctionsTest.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlExecutionRepositoryService.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlExecutionRepositoryService.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowRepository.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowRepository.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowRepositoryService.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowRepositoryService.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepository.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepository.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresExecutionRepositoryService.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresExecutionRepositoryService.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowRepository.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowRepository.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowRepositoryService.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowRepositoryService.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepository.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/AbstractJdbcRepository.java](jdbc/src/main/java/io/kestra/jdbc/AbstractJdbcRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/JdbcSqlSanitizer.java](jdbc/src/main/java/io/kestra/jdbc/JdbcSqlSanitizer.java)
- [jdbc/src/main/java/io/kestra/jdbc/JdbcTableConfigs.java](jdbc/src/main/java/io/kestra/jdbc/JdbcTableConfigs.java)
- [jdbc/src/main/java/io/kestra/jdbc/JooqDSLContextWrapper.java](jdbc/src/main/java/io/kestra/jdbc/JooqDSLContextWrapper.java)
- [jdbc/src/main/java/io/kestra/jdbc/JooqExecuteListenerFactory.java](jdbc/src/main/java/io/kestra/jdbc/JooqExecuteListenerFactory.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/JdbcFlowRepositoryService.java](jdbc/src/main/java/io/kestra/jdbc/repository/JdbcFlowRepositoryService.java)
- [jdbc/src/test/java/io/kestra/jdbc/JdbcSqlSanitizerTest.java](jdbc/src/test/java/io/kestra/jdbc/JdbcSqlSanitizerTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/JooqDSLContextWrapperDeadlockPredicateTest.java](jdbc/src/test/java/io/kestra/jdbc/JooqDSLContextWrapperDeadlockPredicateTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepositoryTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcRepositoryTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/runner/AbstractJdbcDeserializationIssuesTest.java](jdbc/src/test/java/io/kestra/jdbc/runner/AbstractJdbcDeserializationIssuesTest.java)
- [scheduler/src/main/java/io/kestra/scheduler/internals/TriggerFlowParser.java](scheduler/src/main/java/io/kestra/scheduler/internals/TriggerFlowParser.java)
- [scheduler/src/test/java/io/kestra/scheduler/internals/TriggerFlowParserTest.java](scheduler/src/test/java/io/kestra/scheduler/internals/TriggerFlowParserTest.java)
- [worker-controller/src/main/proto/metastore.proto](worker-controller/src/main/proto/metastore.proto)
- [worker/src/main/java/io/kestra/worker/stores/GrpcWorkerExecutionLogMetaStore.java](worker/src/main/java/io/kestra/worker/stores/GrpcWorkerExecutionLogMetaStore.java)
- [worker/src/test/java/io/kestra/worker/stores/AbstractGrpcMetaStoreTest.java](worker/src/test/java/io/kestra/worker/stores/AbstractGrpcMetaStoreTest.java)
- [worker/src/test/java/io/kestra/worker/stores/GrpcWorkerExecutionLogMetaStoreTest.java](worker/src/test/java/io/kestra/worker/stores/GrpcWorkerExecutionLogMetaStoreTest.java)
- [worker/src/test/java/io/kestra/worker/stores/GrpcWorkerFlowMetaStoreTest.java](worker/src/test/java/io/kestra/worker/stores/GrpcWorkerFlowMetaStoreTest.java)
- [worker/src/test/java/io/kestra/worker/stores/GrpcWorkerKVMetadataStateStoreTest.java](worker/src/test/java/io/kestra/worker/stores/GrpcWorkerKVMetadataStateStoreTest.java)
- [worker/src/test/java/io/kestra/worker/stores/GrpcWorkerNamespaceFileMetadataStateStoreTest.java](worker/src/test/java/io/kestra/worker/stores/GrpcWorkerNamespaceFileMetadataStateStoreTest.java)

</details>



## Purpose and Scope

This document describes Kestra's JDBC-based data persistence layer, which provides storage for executions, flows, triggers, and operational state. The persistence layer uses an abstraction pattern that supports multiple relational databases (H2, MySQL, PostgreSQL) with database-specific optimizations. It leverages jOOQ for type-safe SQL generation and Flyway for schema migrations.

**Sources:** [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java:1-40]()

---

## Architecture Overview

The data persistence layer follows a tiered abstraction model to decouple core business logic from database-specific SQL dialects.

### Persistence Stack

```mermaid
graph TB
    subgraph "Interface Layer (Core Module)"
        ExecutionRepoInt["ExecutionRepositoryInterface"]
        FlowRepoInt["FlowRepositoryInterface"]
        LogRepoInt["LogRepositoryInterface"]
        TriggerRepoInt["TriggerRepositoryInterface"]
        MetricRepoInt["MetricRepositoryInterface"]
    end
    
    subgraph "Abstract JDBC Layer (JDBC Module)"
        AbstractJdbcRepo["AbstractJdbcRepository<br/>(Base helper for jOOQ/Filters)"]
        AbstractJdbcCrud["AbstractJdbcCrudRepository<br/>(Generic CRUD logic)"]
        JdbcExecRepo["AbstractJdbcExecutionRepository"]
        JdbcFlowRepo["AbstractJdbcFlowRepository"]
        JdbcLogRepo["AbstractJdbcLogRepository"]
        JdbcTriggerRepo["AbstractJdbcTriggerRepository"]
        JdbcMetricRepo["AbstractJdbcMetricRepository"]
    end
    
    subgraph "Database Specific Modules"
        PostgresImpl["Postgres Repository Impls"]
        MySQLImpl["MySQL Repository Impls"]
        H2Impl["H2 Repository Impls"]
    end

    ExecutionRepoInt <|-- JdbcExecRepo
    FlowRepoInt <|-- JdbcFlowRepo
    LogRepoInt <|-- JdbcLogRepo
    TriggerRepoInt <|-- JdbcTriggerRepo
    MetricRepoInt <|-- JdbcMetricRepo

    AbstractJdbcRepo <|-- AbstractJdbcCrud
    AbstractJdbcCrud <|-- JdbcExecRepo
    AbstractJdbcCrud <|-- JdbcFlowRepo
    AbstractJdbcCrud <|-- JdbcLogRepo
    AbstractJdbcCrud <|-- JdbcTriggerRepo
    AbstractJdbcCrud <|-- JdbcMetricRepo

    JdbcExecRepo <|-- PostgresImpl
    JdbcExecRepo <|-- MySQLImpl
    JdbcExecRepo <|-- H2Impl
    JdbcFlowRepo <|-- PostgresImpl
    JdbcFlowRepo <|-- MySQLImpl
    JdbcFlowRepo <|-- H2Impl
    JdbcMetricRepo <|-- PostgresImpl
    JdbcMetricRepo <|-- MySQLImpl
    JdbcMetricRepo <|-- H2Impl
    JdbcTriggerRepo <|-- PostgresImpl
    JdbcTriggerRepo <|-- MySQLImpl
    JdbcTriggerRepo <|-- H2Impl
```
**Diagram: Persistence Layer Architecture**
**Sources:** [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java:40-50](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:57-65](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java:56-75](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java:38-46]()

---

## Database Support and Configuration

Kestra supports three primary databases. Configuration is handled via Micronaut's datasource properties, and schema migrations are managed by Flyway.

### Supported Databases

| Database | Implementation Examples | Driver / Dialect |
|----------|----------------|------------------|
| **PostgreSQL** | `PostgresExecutionRepositoryService`, `PostgresFlowRepositoryService` | `jdbc-postgres` module |
| **MySQL** | `MysqlExecutionRepositoryService`, `MysqlFlowRepositoryService` | `jdbc-mysql` module |
| **H2** | `H2ExecutionRepositoryService`, `H2FlowRepositoryService` | `jdbc-h2` module (Local/Test) |

**Sources:** [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepository.java](), [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepository.java](), [jdbc-h2/src/main/java/io/kestra/repository/h2/H2Repository.java](), [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresExecutionRepositoryService.java](), [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlExecutionRepositoryService.java](), [jdbc-h2/src/main/java/io/kestra/repository/h2/H2ExecutionRepositoryService.java](), [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowRepositoryService.java](), [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowRepositoryService.java](), [jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowRepositoryService.java]()

### Retention and Cleanup
Kestra includes background tasks to manage data growth by purging old records based on configurable retention periods.
- **PurgeExecutions:** Cleans up historical execution data.
- **PurgeLogs:** Specifically targets the `LogEntry` records to prevent log table bloat.

**Sources:** [core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java:126-127](), [core/src/test/java/io/kestra/core/repositories/AbstractExecutionRepositoryTest.java:181-182]()

---

## Repository Implementation Details

### Execution Repository
`AbstractJdbcExecutionRepository` handles the persistence of `Execution` objects. It implements both `ExecutionRepositoryInterface` and `ExecutionStateStore`.

- **Filtering:** Uses `JdbcFilterService` to translate `QueryFilter` objects into jOOQ `Condition` statements. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:89-91]()
- **Data Mapping:** Maps internal fields (e.g., `state_current`, `start_date`) to the `Executions.Fields` enum used by the UI and API. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:59-69]()
- **Lookup:** Provides specialized methods like `findAllByTriggerExecutionId` and `findLatestForStates`. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:96-121]()

### Flow Repository
`AbstractJdbcFlowRepository` manages flow definitions and revisions.

- **Deserialization:** Includes a custom deserializer that injects plugin defaults via `FlowParsingService` before converting JSON/YAML to `Flow` objects. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java:85-113]()
- **Revisions:** Supports finding specific revisions or the latest revision of a flow using `fromLastRevision`. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowRepository.java:135-161]()

### Log Repository
`AbstractJdbcLogRepository` is optimized for high-volume log ingestion and retrieval.

- **Querying:** Supports filtering by `executionId`, `taskId`, and `minLevel` (log severity). [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcLogRepository.java:88-100]()
- **Async Access:** Provides `findAsync` returning a Project Reactor `Flux<LogEntry>` for streaming logs to the UI. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcLogRepository.java:82-86]()

### Metric Repository
`AbstractJdbcMetricRepository` handles the persistence and aggregation of `MetricEntry` objects.

- **Filtering:** Provides methods to find metrics by `executionId`, `taskId`, and `taskRunId`. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java:74-100]()
- **Aggregation:** Supports aggregating metrics by flow ID, namespace, and task ID over a time range. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java:147-175]()
- **Distinct Values:** Allows querying for distinct metric names, flow IDs, and task IDs. [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java:103-143]()

**Sources:** [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcMetricRepository.java:38-46]()

---

## Data Access and Filtering Patterns

Kestra uses a unified `QueryFilter` system to allow complex searching across repositories.

### Filter Resolution Flow

```mermaid
sequenceDiagram
    participant API as "ExecutionController / DashboardController"
    participant QF as "QueryFilter"
    participant JFS as "JdbcFilterService"
    participant Repo as "AbstractJdbcExecutionRepository"
    participant jOOQ as "jOOQ DSL"

    API->>QF: build(field, operation, value)
    Repo->>JFS: filter(List<QueryFilter>, dateColumn, resource)
    JFS->>QF: toDashboardFilterBuilder()
    QF-->>JFS: EqualTo / In / StartsWith
    JFS->>jOOQ: buildCondition()
    jOOQ-->>Repo: org.jooq.Condition
    Repo->>Repo: findPage(pageable, tenantId, condition)
```
**Diagram: Query Filter Resolution**
**Sources:** [core/src/main/java/io/kestra/core/models/QueryFilter.java:125-147](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:169-176]()

### Key Filter Operations
The `QueryFilter.Op` enum defines supported operations which are then mapped to SQL:
- `EQUALS`, `IN`, `STARTS_WITH`, `CONTAINS`, `REGEX`, `PREFIX`.

**Sources:** [core/src/main/java/io/kestra/core/models/QueryFilter.java:97-114]()

### Tenant Isolation
All repositories enforce tenant isolation by automatically appending a `tenant_id` condition to queries via `buildTenantCondition()`.

**Sources:** [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java:85-87]()

---

## Repository Interfaces

The persistence layer is defined by several core interfaces in the `core` module:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `ExecutionRepositoryInterface` | Execution lifecycle | `save()`, `findById()`, `findLatestForStates()` |
| `FlowRepositoryInterface` | Flow management | `create()`, `update()`, `findById()`, `findAllWithSource()` |
| `TriggerRepositoryInterface` | Scheduler state | `save()`, `update()`, `findAllForAllTenants()` |
| `LogRepositoryInterface` | Operational logs | `save()`, `findByExecutionId()`, `findAsync()` |
| `MetricRepositoryInterface` | Metric data | `save()`, `findByExecutionId()`, `aggregateByFlowId()` |

**Sources:** [core/src/main/java/io/kestra/core/repositories/FlowRepositoryInterface.java:20-175](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java:37-80](), [core/src/main/java/io/kestra/core/repositories/ExecutionRepositoryInterface.java:29-164](), [core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java:28-42]()

### Trigger State Management
`AbstractJdbcTriggerRepository` manages the `TriggerState`. It tracks the `next_evaluation_epoch` to allow the Scheduler to poll for triggers that are due. It also handles locking via the `LOCKED_FIELD` and `WORKER_ID_FIELD` fields to prevent multiple schedulers from evaluating the same trigger simultaneously.

**Sources:** [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java:40-45](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcTriggerRepository.java:145-167]()

---

# Page: Distributed Worker and Controller Infrastructure

# Distributed Worker and Controller Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/assets/AssetService.java](core/src/main/java/io/kestra/core/assets/AssetService.java)
- [core/src/main/java/io/kestra/core/exceptions/InvalidException.java](core/src/main/java/io/kestra/core/exceptions/InvalidException.java)
- [core/src/main/java/io/kestra/core/metrics/MetricConfig.java](core/src/main/java/io/kestra/core/metrics/MetricConfig.java)
- [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java](core/src/main/java/io/kestra/core/metrics/MetricRegistry.java)
- [core/src/main/java/io/kestra/core/models/assets/AssetsDeclaration.java](core/src/main/java/io/kestra/core/models/assets/AssetsDeclaration.java)
- [core/src/main/java/io/kestra/core/models/collectors/ConfigurationUsage.java](core/src/main/java/io/kestra/core/models/collectors/ConfigurationUsage.java)
- [core/src/main/java/io/kestra/core/models/collectors/FlowUsage.java](core/src/main/java/io/kestra/core/models/collectors/FlowUsage.java)
- [core/src/main/java/io/kestra/core/models/collectors/HostUsage.java](core/src/main/java/io/kestra/core/models/collectors/HostUsage.java)
- [core/src/main/java/io/kestra/core/models/collectors/PluginUsage.java](core/src/main/java/io/kestra/core/models/collectors/PluginUsage.java)
- [core/src/main/java/io/kestra/core/models/collectors/Result.java](core/src/main/java/io/kestra/core/models/collectors/Result.java)
- [core/src/main/java/io/kestra/core/models/executions/TaskRunWithOutput.java](core/src/main/java/io/kestra/core/models/executions/TaskRunWithOutput.java)
- [core/src/main/java/io/kestra/core/models/flows/Concurrency.java](core/src/main/java/io/kestra/core/models/flows/Concurrency.java)
- [core/src/main/java/io/kestra/core/models/tasks/AssetFailureBehavior.java](core/src/main/java/io/kestra/core/models/tasks/AssetFailureBehavior.java)
- [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java](core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java)
- [core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java](core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java)
- [core/src/main/java/io/kestra/core/repositories/ServiceInstanceRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/ServiceInstanceRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/runners/Worker.java](core/src/main/java/io/kestra/core/runners/Worker.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTask.java](core/src/main/java/io/kestra/core/runners/WorkerTask.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java](core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java](core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTrigger.java](core/src/main/java/io/kestra/core/runners/WorkerTrigger.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTriggerRunning.java](core/src/main/java/io/kestra/core/runners/WorkerTriggerRunning.java)
- [core/src/main/java/io/kestra/core/scheduler/events/TriggerEvaluated.java](core/src/main/java/io/kestra/core/scheduler/events/TriggerEvaluated.java)
- [core/src/main/java/io/kestra/core/server/AbstractServiceLivenessTask.java](core/src/main/java/io/kestra/core/server/AbstractServiceLivenessTask.java)
- [core/src/main/java/io/kestra/core/server/ClusterEvent.java](core/src/main/java/io/kestra/core/server/ClusterEvent.java)
- [core/src/main/java/io/kestra/core/server/LocalServiceState.java](core/src/main/java/io/kestra/core/server/LocalServiceState.java)
- [core/src/main/java/io/kestra/core/server/LocalServiceStateFactory.java](core/src/main/java/io/kestra/core/server/LocalServiceStateFactory.java)
- [core/src/main/java/io/kestra/core/server/Metric.java](core/src/main/java/io/kestra/core/server/Metric.java)
- [core/src/main/java/io/kestra/core/server/ServerConfig.java](core/src/main/java/io/kestra/core/server/ServerConfig.java)
- [core/src/main/java/io/kestra/core/server/Service.java](core/src/main/java/io/kestra/core/server/Service.java)
- [core/src/main/java/io/kestra/core/server/ServiceInstance.java](core/src/main/java/io/kestra/core/server/ServiceInstance.java)
- [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java](core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java)
- [core/src/main/java/io/kestra/core/server/ServiceType.java](core/src/main/java/io/kestra/core/server/ServiceType.java)
- [core/src/main/java/io/kestra/core/utils/QueueCache.java](core/src/main/java/io/kestra/core/utils/QueueCache.java)
- [core/src/main/java/io/kestra/core/worker/WorkerQueues.java](core/src/main/java/io/kestra/core/worker/WorkerQueues.java)
- [core/src/main/java/io/kestra/core/worker/models/WorkerTriggerResult.java](core/src/main/java/io/kestra/core/worker/models/WorkerTriggerResult.java)
- [core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java](core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java)
- [core/src/test/java/io/kestra/core/models/collectors/FlowUsageTest.java](core/src/test/java/io/kestra/core/models/collectors/FlowUsageTest.java)
- [core/src/test/java/io/kestra/core/models/executions/TaskRunTest.java](core/src/test/java/io/kestra/core/models/executions/TaskRunTest.java)
- [core/src/test/java/io/kestra/core/models/tasks/AssetFailureBehaviorTest.java](core/src/test/java/io/kestra/core/models/tasks/AssetFailureBehaviorTest.java)
- [core/src/test/java/io/kestra/core/reporter/reports/AbstractFeatureUsageReportTest.java](core/src/test/java/io/kestra/core/reporter/reports/AbstractFeatureUsageReportTest.java)
- [core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java](core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java)
- [core/src/test/java/io/kestra/core/server/ServiceInstanceTest.java](core/src/test/java/io/kestra/core/server/ServiceInstanceTest.java)
- [core/src/test/java/io/kestra/core/server/ServiceLivenessManagerTest.java](core/src/test/java/io/kestra/core/server/ServiceLivenessManagerTest.java)
- [core/src/test/java/io/kestra/core/server/ServiceTypeTest.java](core/src/test/java/io/kestra/core/server/ServiceTypeTest.java)
- [core/src/test/java/io/kestra/core/worker/WorkerQueuesTest.java](core/src/test/java/io/kestra/core/worker/WorkerQueuesTest.java)
- [core/src/test/resources/flows/valids/flow-concurrency-cancel.yml](core/src/test/resources/flows/valids/flow-concurrency-cancel.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-fail.yml](core/src/test/resources/flows/valids/flow-concurrency-fail.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-queue.yml](core/src/test/resources/flows/valids/flow-concurrency-queue.yml)
- [core/src/test/resources/flows/valids/trigger-flow-with-pause.yaml](core/src/test/resources/flows/valids/trigger-flow-with-pause.yaml)
- [executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java](executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java)
- [executor/src/test/java/io/kestra/executor/AbstractServiceLivenessCoordinatorTest.java](executor/src/test/java/io/kestra/executor/AbstractServiceLivenessCoordinatorTest.java)
- [executor/src/test/java/io/kestra/executor/ExecutorServiceProcessTaskRunAssetsTest.java](executor/src/test/java/io/kestra/executor/ExecutorServiceProcessTaskRunAssetsTest.java)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/migration/V2_0_21LocksLockedUntilMigration.java](jdbc-h2/src/main/java/io/kestra/repository/h2/migration/V2_0_21LocksLockedUntilMigration.java)
- [jdbc-h2/src/main/resources/migrations/2.0.21-locks-locked-until-h2.sql](jdbc-h2/src/main/resources/migrations/2.0.21-locks-locked-until-h2.sql)
- [jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java](jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepository.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepositoryTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/runner/JdbcServiceLivenessCoordinatorTest.java](jdbc/src/test/java/io/kestra/jdbc/runner/JdbcServiceLivenessCoordinatorTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/server/JdbcServiceLivenessManagerTest.java](jdbc/src/test/java/io/kestra/jdbc/server/JdbcServiceLivenessManagerTest.java)
- [scheduler/src/main/java/io/kestra/scheduler/pubsub/TriggerWorkerJobPublisher.java](scheduler/src/main/java/io/kestra/scheduler/pubsub/TriggerWorkerJobPublisher.java)
- [tests/build.gradle](tests/build.gradle)
- [tests/src/main/java/io/kestra/core/utils/CountDownLatchTask.java](tests/src/main/java/io/kestra/core/utils/CountDownLatchTask.java)
- [webserver/src/main/java/io/kestra/webserver/models/api/ApiExecution.java](webserver/src/main/java/io/kestra/webserver/models/api/ApiExecution.java)
- [webserver/src/main/java/io/kestra/webserver/models/api/ApiLightExecution.java](webserver/src/main/java/io/kestra/webserver/models/api/ApiLightExecution.java)
- [webserver/src/main/java/io/kestra/webserver/models/api/ApiTaskRun.java](webserver/src/main/java/io/kestra/webserver/models/api/ApiTaskRun.java)
- [worker-controller/src/main/java/io/kestra/controller/DefaultController.java](worker-controller/src/main/java/io/kestra/controller/DefaultController.java)
- [worker-controller/src/main/java/io/kestra/controller/GrpcChannelManager.java](worker-controller/src/main/java/io/kestra/controller/GrpcChannelManager.java)
- [worker-controller/src/main/java/io/kestra/controller/config/ControllerConfiguration.java](worker-controller/src/main/java/io/kestra/controller/config/ControllerConfiguration.java)
- [worker-controller/src/main/java/io/kestra/controller/config/GrpcChannelConfiguration.java](worker-controller/src/main/java/io/kestra/controller/config/GrpcChannelConfiguration.java)
- [worker-controller/src/main/java/io/kestra/controller/config/WorkerControllersConfiguration.java](worker-controller/src/main/java/io/kestra/controller/config/WorkerControllersConfiguration.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/WorkerControllerService.java](worker-controller/src/main/java/io/kestra/controller/grpc/WorkerControllerService.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/resolver/StaticNameResolverProvider.java](worker-controller/src/main/java/io/kestra/controller/grpc/resolver/StaticNameResolverProvider.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/SinglePoolCapacityPolicy.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/SinglePoolCapacityPolicy.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerCapacityPolicy.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerCapacityPolicy.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerCapacityPolicyFactory.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerCapacityPolicyFactory.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerStreamContext.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerStreamContext.java)
- [worker-controller/src/main/proto/worker_controller.proto](worker-controller/src/main/proto/worker_controller.proto)
- [worker-controller/src/test/java/io/kestra/controller/GrpcChannelManagerStorageTest.java](worker-controller/src/test/java/io/kestra/controller/GrpcChannelManagerStorageTest.java)
- [worker-controller/src/test/java/io/kestra/controller/GrpcChannelManagerTest.java](worker-controller/src/test/java/io/kestra/controller/GrpcChannelManagerTest.java)
- [worker-controller/src/test/java/io/kestra/controller/config/GrpcChannelConfigurationTest.java](worker-controller/src/test/java/io/kestra/controller/config/GrpcChannelConfigurationTest.java)
- [worker-controller/src/test/java/io/kestra/controller/config/WorkerControllersConfigurationTest.java](worker-controller/src/test/java/io/kestra/controller/config/WorkerControllersConfigurationTest.java)
- [worker-controller/src/test/java/io/kestra/controller/grpc/services/SinglePoolCapacityPolicyTest.java](worker-controller/src/test/java/io/kestra/controller/grpc/services/SinglePoolCapacityPolicyTest.java)
- [worker-controller/src/test/java/io/kestra/controller/grpc/services/WorkerJobDispatcherTest.java](worker-controller/src/test/java/io/kestra/controller/grpc/services/WorkerJobDispatcherTest.java)
- [worker-controller/src/test/java/io/kestra/controller/grpc/services/WorkerStreamContextTest.java](worker-controller/src/test/java/io/kestra/controller/grpc/services/WorkerStreamContextTest.java)
- [worker-controller/src/test/java/io/kestra/controller/resolver/StaticNameResolverTest.java](worker-controller/src/test/java/io/kestra/controller/resolver/StaticNameResolverTest.java)
- [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java](worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java)
- [worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java](worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java)
- [worker/src/main/java/io/kestra/worker/systemworker/SystemWorker.java](worker/src/main/java/io/kestra/worker/systemworker/SystemWorker.java)
- [worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherBackoffTest.java](worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherBackoffTest.java)
- [worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherCompletionFlushTest.java](worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherCompletionFlushTest.java)
- [worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherMetadataChangeTest.java](worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherMetadataChangeTest.java)
- [worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherPauseTest.java](worker/src/test/java/io/kestra/worker/fetchers/WorkerJobFetcherPauseTest.java)
- [worker/src/test/java/io/kestra/worker/processors/WorkerTaskProcessorTest.java](worker/src/test/java/io/kestra/worker/processors/WorkerTaskProcessorTest.java)

</details>



The Distributed Worker and Controller Infrastructure provides the execution backbone for Kestra. It decouples the orchestration logic (Executor/Scheduler) from the task execution (Worker) using a pull-based job distribution pattern. This architecture supports high availability, worker groups for isolated execution environments, and gRPC-based communication for efficient job fetching and status reporting.

## Worker Architecture

The Worker is a lightweight execution agent responsible for running tasks and evaluating triggers. It operates by polling for jobs from the Controller and reporting results back through a combination of gRPC and internal queues.

### WorkerAgent and Job Fetching
The `WorkerAgent` is the primary entry point for a Worker instance [core/src/main/java/io/kestra/core/runners/Worker.java:10-10](). It manages the lifecycle of the `WorkerJobFetcher`, which uses gRPC to pull work from the Controller.

- **Pull/Ack Pattern**: Workers do not have jobs pushed to them. Instead, the `WorkerJobFetcher` [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java:47-53]() initiates a bidirectional gRPC stream to the Controller. When a job is received, the Worker puts it into a local `WorkerQueue` [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java:101-101]() and sends a "receipt ACK" to the Controller [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java:55-57]().
- **Permit-based Flow Control**: The Worker sends "permits" (available capacity) to the Controller. The Controller only dispatches jobs when the Worker has remaining permits [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java:42-53]().
- **Worker Groups**: Workers can be assigned to specific groups. The `WorkerJobDispatcher` on the Controller side manages subscriptions per worker group [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:111-117]().

### Task Execution Flow
When a `WorkerTask` is fetched, it is handled by the `WorkerTaskProcessor` [worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java:56-56]().

1.  **Context Initialization**: The `RunContextInitializer` hydrates a `RunContext` specifically for the Worker, reconstructing variables and secret consumers from the wire data [worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java:85-86]().
2.  **Task Execution**: If the task is a `RunnableTask`, it is executed. If it is a `WorkingDirectory` task, the processor manages the execution of sub-tasks within a shared local directory [worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java:98-106]().
3.  **Metrics and Logging**: Execution metrics (e.g., `worker.running.count`, `worker.ended.duration`) are recorded via the `MetricRegistry` [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:33-46]().

### Worker to Code Entity Mapping
The following diagram maps high-level Worker concepts to their implementing classes and communication paths.

**Worker Component Interaction**
```mermaid
graph TD
    subgraph "Worker Node"
        WA["WorkerAgent"] -- "manages" --> WJF["WorkerJobFetcher"]
        WJF -- "executes" --> WTP["WorkerTaskProcessor"]
        WTP -- "uses" --> RCI["RunContextInitializer"]
        WTP -- "reports" --> WTRQ["WorkerQueue<WorkerTaskResult>"]
    end

    subgraph "Controller / Executor"
        DC["DefaultController"] -- "gRPC (WorkerControllerService)" --> WJF
        WJD["WorkerJobDispatcher"] -- "manages streams" --> DC
        WTRMH["WorkerTaskResultMessageHandler"] -- "consumes" --> WTRQ
    end

    WTP -- "Task Execution" --> RT["RunnableTask.run()"]
    WJF -- "onNext(WorkerJobRequest)" --> WCS["WorkerControllerService (gRPC)"]
```
Sources: [core/src/main/java/io/kestra/core/runners/Worker.java:10-10](), [worker/src/main/java/io/kestra/worker/fetchers/WorkerJobFetcher.java:42-57](), [worker/src/main/java/io/kestra/worker/processors/WorkerTaskProcessor.java:56-56](), [worker-controller/src/main/java/io/kestra/controller/DefaultController.java:39-48](), [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:84-117]()

## Worker-Controller gRPC Server

The Controller acts as the gateway between the orchestration engine (Executor/Scheduler) and the Workers. It implements the gRPC services defined in `worker_controller.proto` [worker-controller/src/main/proto/worker_controller.proto]().

### DefaultController and Channel Management
The `DefaultController` is the server-side implementation of the gRPC interface [worker-controller/src/main/java/io/kestra/controller/DefaultController.java:39]().
- **Service Discovery**: The `GrpcChannelManager` supports `STATIC`, `DNS`, and `STORAGE` strategies for workers to find controllers [worker-controller/src/main/java/io/kestra/controller/GrpcChannelManager.java:54-59]().
- **Load Balancing**: The controller can be configured with `maxConnectionAge` to force workers to periodically reconnect, redistributing load across multiple controllers [worker-controller/src/main/java/io/kestra/controller/DefaultController.java:123-132]().

### WorkerJobDispatcher
The `WorkerJobDispatcher` is the central coordinator for dispatching `WorkerJob` events [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:58-80]().
- **Queue Subscriptions**: It subscribes to a `KeyedDispatchQueueInterface` for each worker group [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:91-117]().
- **Backpressure**: If no workers in a group have available permits, the dispatcher pauses the queue subscription to prevent message loss [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:65-68]().
- **Killed Execution Filtering**: It maintains a local cache of killed execution IDs to filter out tasks before they are even dispatched to workers [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:120-125]().

**WorkerJobDispatcher Internal Logic**
```mermaid
graph TD
    subgraph "WorkerJobDispatcher"
        direction LR
        SQ["KeyedDispatchQueueInterface<WorkerJobEvent>"] --> WJD["WorkerJobDispatcher"]
        WJD -- "registerWorker()" --> AS["activeStreams (ConcurrentHashMap)"]
        WJD -- "registerWorker()" --> WIWQ["workerIdsByWorkerQueue (ConcurrentHashMap)"]
        WJD -- "registerWorker()" --> WIWG["workerIdsByWorkerGroup (ConcurrentHashMap)"]
        WJD -- "onNext(WorkerJobRequest)" --> KEC["killedExecutionIds (Caffeine Cache)"]
        WJD -- "dispatchJob()" --> WCS["WorkerControllerService (gRPC)"]
        WJD -- "onCompletionsReceived()" --> WJRSS["WorkerJobRunningStateStore"]
        WJD -- "onCompletionsReceived()" --> MR["MetricRegistry"]
    end

    SQ -- "subscribes to" --> WQS["workerQueueStates (ConcurrentHashMap)"]
    WQS -- "contains" --> QSub["QueueSubscriber"]
    QSub -- "pause/resume" --> SQ
```
Sources: [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:58-80](), [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:91-117](), [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:120-125]()

## Executor Module

The Executor is the "brain" of Kestra, responsible for managing the lifecycle of an `Execution`.

### DefaultExecutor and Message Handlers
The `DefaultExecutor` coordinates various message handlers that react to events on the distributed queues [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:118-132]().

| Handler Class | Responsibility |
| :--- | :--- |
| `ExecutionMessageHandler` | Processes new or updated Execution states [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:118](). |
| `WorkerTaskResultMessageHandler` | Handles results coming back from Workers and advances the execution flow [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:124](). |
| `ExecutionEventMessageHandler` | Processes internal events like task creation or state changes [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:122](). |

### ExecutorService and SLA Monitoring
The `ExecutorService` contains the core logic for determining the next task to run, handling flow restarts, and managing concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:113-151]().

- **SLA Monitoring**: The Executor periodically checks for SLA violations (e.g., `MAX_DURATION`). This is handled by a scheduled task in `DefaultExecutor` that monitors the `SLAMonitorStateStore` [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:136]().
- **Concurrency Control**: Before starting an execution, the `ExecutorService` checks the flow's concurrency limits and may transition the execution to a `QUEUED` state [executor/src/main/java/io/kestra/executor/ExecutorService.java:113-131]().

**Executor Data Flow**
```mermaid
sequenceDiagram
    participant Q as ExecutionQueue
    participant DE as DefaultExecutor
    participant ES as ExecutorService
    participant WJD as WorkerJobDispatcher
    participant W as Worker

    Q->>DE: Execution (New/Update)
    DE->>ES: process(ExecutorContext)
    ES->>ES: handleNext()
    ES->>WJD: WorkerTask (via WorkerJobEventQueue)
    WJD->>W: WorkerJob (gRPC Stream)
    W->>DE: WorkerTaskResult (via ResultQueue)
    DE->>ES: process(WorkerTaskResult)
    ES->>Q: Execution (Updated State)
```
Sources: [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:63-71](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:153-177](), [worker-controller/src/main/java/io/kestra/controller/grpc/services/WorkerJobDispatcher.java:58-80]()

## Scheduler Module

The Scheduler manages the timing of flow executions based on triggers.

### TriggerSchedulingLoop
The scheduler runs a continuous loop that evaluates triggers. It uses a `VNodesAssigner` to distribute the trigger evaluation load across multiple scheduler instances using virtual nodes (VNodes).

- **Liveness Coordination**: The `DefaultServiceLivenessCoordinator` ensures that if a scheduler or executor node fails, its assigned tasks or triggers are re-assigned to healthy nodes [executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java]().
- **Trigger State**: Trigger metadata, including the next evaluation date and lock status, is persisted in the `TriggerState` [core/src/main/java/io/kestra/core/models/triggers/Trigger.java:67-84]().

Sources: [executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java:45-47](), [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java:10-10]()

## Liveness and Coordination

Kestra uses a heartbeat mechanism to maintain the cluster state.

### ServiceLivenessManager
Every Kestra service (Worker, Executor, Scheduler, Controller) runs a `ServiceLivenessManager` [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java:33]().
- **Heartbeats**: It periodically updates the `ServiceInstance` record in the database with a "last seen" timestamp [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java:148-170]().
- **State Transitions**: It handles transitions between states like `RUNNING`, `TERMINATING`, and `MAINTENANCE` [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java:129-139]().
- **Graceful Shutdown**: When a service terminates, it transitions to `TERMINATED_GRACEFULLY`, disabling further heartbeats so the coordinator can detect the end of the grace period [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java:135-137]().

### Distributed Repository
The `AbstractJdbcServiceInstanceRepository` provides the persistence layer for service liveness, allowing one node to detect the failure of another by querying instances that haven't sent a heartbeat within the configured timeout [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepository.java:44]().

Sources: [core/src/main/java/io/kestra/core/server/ServiceLivenessManager.java:25-143](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcServiceInstanceRepository.java](), [executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java]()

---

# Page: Scheduler and Trigger System

# Scheduler and Trigger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/events/EventId.java](core/src/main/java/io/kestra/core/events/EventId.java)
- [core/src/main/java/io/kestra/core/models/conditions/ConditionContext.java](core/src/main/java/io/kestra/core/models/conditions/ConditionContext.java)
- [core/src/main/java/io/kestra/core/models/flows/Concurrency.java](core/src/main/java/io/kestra/core/models/flows/Concurrency.java)
- [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java](core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java)
- [core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java](core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java)
- [core/src/main/java/io/kestra/core/models/triggers/Schedulable.java](core/src/main/java/io/kestra/core/models/triggers/Schedulable.java)
- [core/src/main/java/io/kestra/core/models/triggers/TriggerEvaluationResult.java](core/src/main/java/io/kestra/core/models/triggers/TriggerEvaluationResult.java)
- [core/src/main/java/io/kestra/core/models/triggers/TriggerService.java](core/src/main/java/io/kestra/core/models/triggers/TriggerService.java)
- [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleCondition.java](core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleCondition.java)
- [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleConditionStateStore.java](core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleConditionStateStore.java)
- [core/src/main/java/io/kestra/core/runners/RunContextLoggerFactory.java](core/src/main/java/io/kestra/core/runners/RunContextLoggerFactory.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTrigger.java](core/src/main/java/io/kestra/core/runners/WorkerTrigger.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTriggerRunning.java](core/src/main/java/io/kestra/core/runners/WorkerTriggerRunning.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/SubflowFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/SubflowFunction.java)
- [core/src/main/java/io/kestra/core/scheduler/events/TriggerEvaluated.java](core/src/main/java/io/kestra/core/scheduler/events/TriggerEvaluated.java)
- [core/src/main/java/io/kestra/core/scheduler/events/TriggerExecutionTerminated.java](core/src/main/java/io/kestra/core/scheduler/events/TriggerExecutionTerminated.java)
- [core/src/main/java/io/kestra/core/scheduler/events/TriggerWorkerLost.java](core/src/main/java/io/kestra/core/scheduler/events/TriggerWorkerLost.java)
- [core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java](core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java)
- [core/src/main/java/io/kestra/core/scheduler/service/DefaultTriggerExecutionPublisher.java](core/src/main/java/io/kestra/core/scheduler/service/DefaultTriggerExecutionPublisher.java)
- [core/src/main/java/io/kestra/core/scheduler/service/TriggerExecutionPublisher.java](core/src/main/java/io/kestra/core/scheduler/service/TriggerExecutionPublisher.java)
- [core/src/main/java/io/kestra/core/scheduler/vnodes/VNodeController.java](core/src/main/java/io/kestra/core/scheduler/vnodes/VNodeController.java)
- [core/src/main/java/io/kestra/core/server/ServiceType.java](core/src/main/java/io/kestra/core/server/ServiceType.java)
- [core/src/main/java/io/kestra/core/services/ConditionService.java](core/src/main/java/io/kestra/core/services/ConditionService.java)
- [core/src/main/java/io/kestra/core/services/LabelService.java](core/src/main/java/io/kestra/core/services/LabelService.java)
- [core/src/main/java/io/kestra/core/services/WebhookService.java](core/src/main/java/io/kestra/core/services/WebhookService.java)
- [core/src/main/java/io/kestra/core/validations/ScheduleValidation.java](core/src/main/java/io/kestra/core/validations/ScheduleValidation.java)
- [core/src/main/java/io/kestra/core/validations/validator/ScheduleValidator.java](core/src/main/java/io/kestra/core/validations/validator/ScheduleValidator.java)
- [core/src/main/java/io/kestra/core/worker/models/WorkerTriggerResult.java](core/src/main/java/io/kestra/core/worker/models/WorkerTriggerResult.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java](core/src/main/java/io/kestra/plugin/core/trigger/Flow.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/McpToolTrigger.java](core/src/main/java/io/kestra/plugin/core/trigger/McpToolTrigger.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/SchedulableExecutionFactory.java](core/src/main/java/io/kestra/plugin/core/trigger/SchedulableExecutionFactory.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java](core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java)
- [core/src/main/java/io/kestra/plugin/core/trigger/ScheduleOnDates.java](core/src/main/java/io/kestra/plugin/core/trigger/ScheduleOnDates.java)
- [core/src/test/java/io/kestra/core/events/EventIdTest.java](core/src/test/java/io/kestra/core/events/EventIdTest.java)
- [core/src/test/java/io/kestra/core/models/triggers/multipleflows/AbstractMultipleConditionStateStoreTest.java](core/src/test/java/io/kestra/core/models/triggers/multipleflows/AbstractMultipleConditionStateStoreTest.java)
- [core/src/test/java/io/kestra/core/runners/MultipleConditionTriggerCaseTest.java](core/src/test/java/io/kestra/core/runners/MultipleConditionTriggerCaseTest.java)
- [core/src/test/java/io/kestra/core/server/ServiceTypeTest.java](core/src/test/java/io/kestra/core/server/ServiceTypeTest.java)
- [core/src/test/java/io/kestra/core/services/ConditionServiceTest.java](core/src/test/java/io/kestra/core/services/ConditionServiceTest.java)
- [core/src/test/java/io/kestra/core/services/LabelServiceTest.java](core/src/test/java/io/kestra/core/services/LabelServiceTest.java)
- [core/src/test/java/io/kestra/core/validations/ScheduleValidationTest.java](core/src/test/java/io/kestra/core/validations/ScheduleValidationTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/FlowTest.java](core/src/test/java/io/kestra/plugin/core/trigger/FlowTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/ScheduleOnDatesTest.java](core/src/test/java/io/kestra/plugin/core/trigger/ScheduleOnDatesTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/ScheduleTest.java](core/src/test/java/io/kestra/plugin/core/trigger/ScheduleTest.java)
- [core/src/test/java/io/kestra/scheduler/vnodes/VNodeControllerTest.java](core/src/test/java/io/kestra/scheduler/vnodes/VNodeControllerTest.java)
- [core/src/test/resources/flows/valids/flow-concurrency-cancel.yml](core/src/test/resources/flows/valids/flow-concurrency-cancel.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-fail.yml](core/src/test/resources/flows/valids/flow-concurrency-fail.yml)
- [core/src/test/resources/flows/valids/flow-concurrency-queue.yml](core/src/test/resources/flows/valids/flow-concurrency-queue.yml)
- [core/src/test/resources/flows/valids/trigger-flow-with-pause.yaml](core/src/test/resources/flows/valids/trigger-flow-with-pause.yaml)
- [executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java](executor/src/main/java/io/kestra/executor/DefaultServiceLivenessCoordinator.java)
- [executor/src/main/java/io/kestra/executor/FlowTriggerService.java](executor/src/main/java/io/kestra/executor/FlowTriggerService.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionCommandMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionCommandMessageHandler.java)
- [executor/src/test/java/io/kestra/executor/AbstractServiceLivenessCoordinatorTest.java](executor/src/test/java/io/kestra/executor/AbstractServiceLivenessCoordinatorTest.java)
- [executor/src/test/java/io/kestra/executor/FlowTriggerServiceTest.java](executor/src/test/java/io/kestra/executor/FlowTriggerServiceTest.java)
- [executor/src/test/java/io/kestra/executor/handler/ExecutionCommandMessageHandlerTest.java](executor/src/test/java/io/kestra/executor/handler/ExecutionCommandMessageHandlerTest.java)
- [scheduler/src/main/java/io/kestra/scheduler/DefaultScheduler.java](scheduler/src/main/java/io/kestra/scheduler/DefaultScheduler.java)
- [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java](scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java)
- [scheduler/src/main/java/io/kestra/scheduler/TriggerScheduler.java](scheduler/src/main/java/io/kestra/scheduler/TriggerScheduler.java)
- [scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulerMonitor.java](scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulerMonitor.java)
- [scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulingLoop.java](scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulingLoop.java)
- [scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulingLoopFactory.java](scheduler/src/main/java/io/kestra/scheduler/TriggerSchedulingLoopFactory.java)
- [scheduler/src/main/java/io/kestra/scheduler/beans/BeanFactory.java](scheduler/src/main/java/io/kestra/scheduler/beans/BeanFactory.java)
- [scheduler/src/main/java/io/kestra/scheduler/internals/DefaultSchedulableTriggerFetcher.java](scheduler/src/main/java/io/kestra/scheduler/internals/DefaultSchedulableTriggerFetcher.java)
- [scheduler/src/main/java/io/kestra/scheduler/pubsub/TriggerWorkerJobPublisher.java](scheduler/src/main/java/io/kestra/scheduler/pubsub/TriggerWorkerJobPublisher.java)
- [scheduler/src/test/java/io/kestra/scheduler/DefaultSchedulerTest.java](scheduler/src/test/java/io/kestra/scheduler/DefaultSchedulerTest.java)
- [scheduler/src/test/java/io/kestra/scheduler/TriggerEventHandlerTest.java](scheduler/src/test/java/io/kestra/scheduler/TriggerEventHandlerTest.java)
- [scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulerMonitorTest.java](scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulerMonitorTest.java)
- [scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulerTest.java](scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulerTest.java)
- [scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulingLoopTest.java](scheduler/src/test/java/io/kestra/scheduler/TriggerSchedulingLoopTest.java)
- [scheduler/src/test/java/io/kestra/scheduler/utils/CollectorTriggerExecutionPublisher.java](scheduler/src/test/java/io/kestra/scheduler/utils/CollectorTriggerExecutionPublisher.java)
- [scheduler/src/test/java/io/kestra/scheduler/utils/InMemoryTriggerStateStore.java](scheduler/src/test/java/io/kestra/scheduler/utils/InMemoryTriggerStateStore.java)
- [tests/build.gradle](tests/build.gradle)
- [tests/src/main/java/io/kestra/core/utils/CountDownLatchTask.java](tests/src/main/java/io/kestra/core/utils/CountDownLatchTask.java)
- [webserver/src/main/java/io/kestra/mcp/McpToolService.java](webserver/src/main/java/io/kestra/mcp/McpToolService.java)
- [webserver/src/main/java/io/kestra/webserver/models/api/ApiTriggerAndState.java](webserver/src/main/java/io/kestra/webserver/models/api/ApiTriggerAndState.java)
- [webserver/src/main/java/io/kestra/webserver/models/api/ApiTriggerState.java](webserver/src/main/java/io/kestra/webserver/models/api/ApiTriggerState.java)
- [webserver/src/test/java/io/kestra/mcp/McpToolServiceTest.java](webserver/src/test/java/io/kestra/mcp/McpToolServiceTest.java)
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/GrpcWorkerControllerService.java](worker-controller/src/main/java/io/kestra/controller/grpc/services/GrpcWorkerControllerService.java)
- [worker/src/main/java/io/kestra/worker/systemworker/SystemWorker.java](worker/src/main/java/io/kestra/worker/systemworker/SystemWorker.java)

</details>



The Scheduler and Trigger system in Kestra is responsible for initiating flow executions based on time-based schedules or external events. It manages the lifecycle of triggers, ensures exactly-once execution through locking mechanisms, and handles complex dependencies between flows.

## Core Abstractions

### AbstractTrigger
The base class for all trigger implementations is `AbstractTrigger` [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java](). It defines common properties such as `id`, `conditions`, `stopAfter` behavior, and `labels` [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java:27]().

Triggers generally fall into two categories:
1.  **Polling Triggers**: These implement `PollingTriggerInterface` [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java:15]() and are evaluated periodically by the scheduler.
2.  **Real-time/Event Triggers**: These implement `RealtimeTriggerInterface` [core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java:15]() and react to external events immediately.

### TriggerContext
`TriggerContext` [core/src/main/java/io/kestra/core/models/triggers/TriggerContext.java:23]() tracks the state of a trigger, including the `tenantId`, `namespace`, `flowId`, and the `date` of the last evaluation. It also stores `backfill` information and the `nextExecutionDate` for schedulable triggers.

Sources:
- [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java]()
- [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java]()
- [core/src/main/java/io/kestra/core/models/triggers/RealtimeTriggerInterface.java]()
- [core/src/main/java/io/kestra/core/models/triggers/TriggerContext.java]()

## Schedule Trigger Type

The `Schedule` trigger [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java:168]() is the primary time-based trigger. It uses CRON expressions to determine execution times.

### Key Features:
*   **Cron Parsing**: Supports standard 5-field cron or 6-field (with seconds) via `withSeconds` [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java:184-185](). The `CRON_PARSER` and `CRON_PARSER_WITH_SECONDS` static fields handle this [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java:183-185]().
*   **Backfill**: Supports re-running historical periods. The scheduler iterates through missing intervals until the end date is reached [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java:260-262]().
*   **Variables**: Provides `trigger.date`, `trigger.next`, and `trigger.previous` to the flow execution context [core/src/test/java/io/kestra/plugin/core/trigger/ScheduleTest.java:113-114]().
*   **Recover Missed Schedules**: Configuration to decide whether to catch up on missed executions after downtime, defined by the `RecoverMissedSchedules` enum [core/src/main/java/io/kestra/core/models/triggers/RecoverMissedSchedules.java:7]().

### Evaluation Lifecycle
The scheduler evaluates a `Schedule` trigger by comparing the current clock against the `nextEvaluationDate` stored in the trigger state.

```mermaid
sequenceDiagram
    participant S as TriggerScheduler
    participant T as Schedule (Trigger)
    participant DB as TriggerStateStore
    participant Q as TriggerExecutionPublisher

    S->>DB: Fetch triggers where nextEvaluationDate <= now
    S->>T: eval(ConditionContext, TriggerContext)
    T->>T: Calculate next cron occurrence
    T-->>S: Return Optional<TriggerEvaluationResult>
    S->>Q: Emit TriggerEvaluationResult
    S->>DB: Update TriggerState (nextEvaluationDate)
```
Sources:
- [core/src/main/java/io/kestra/plugin/core/trigger/Schedule.java:168-185]()
- [scheduler/src/main/java/io/kestra/scheduler/TriggerScheduler.java]()
- [core/src/main/java/io/kestra/core/models/triggers/PollingTriggerInterface.java:32-52]()
- [core/src/main/java/io/kestra/core/models/triggers/RecoverMissedSchedules.java]()
- [core/src/test/java/io/kestra/plugin/core/trigger/ScheduleTest.java:113-114]()

## Flow and MultipleCondition Triggers

Kestra allows flows to trigger based on the completion of other flows.

### Flow Trigger
The `Flow` trigger [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java:46]() listens for execution state changes. It can be filtered by `namespace`, `flowId`, and specific `states` (e.g., `SUCCESS`, `FAILED`) [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java:113-114]().
*   **Outputs**: Upstream flow outputs are exposed in the downstream flow via `{{ trigger.outputs }}` [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java:110]().
*   **`when` condition**: Allows dynamic evaluation of the trigger based on an expression, often using `flow.namespace` or `labels` of the upstream flow [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java:172]().

### MultipleCondition Triggers
`MultipleCondition` [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleCondition.java:23]() allows complex join logic (e.g., "Trigger Flow C only when Flow A AND Flow B have both succeeded").
*   **Windowing**: Uses `MultipleConditionWindow` to define the timeframe for conditions to be met [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleConditionWindow.java:15]() [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java:27]().
*   **State Persistence**: Uses `MultipleConditionStateStore` to track satisfied conditions over time [core/src/main/java/io/kestra/core/services/ConditionService.java:103-106]().

Sources:
- [core/src/main/java/io/kestra/plugin/core/trigger/Flow.java]()
- [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleCondition.java]()
- [core/src/main/java/io/kestra/core/models/triggers/multipleflows/MultipleConditionWindow.java]()
- [core/src/main/java/io/kestra/core/services/ConditionService.java:103-106]()

## Condition Service

The `ConditionService` [core/src/main/java/io/kestra/core/services/ConditionService.java:31]() evaluates if a trigger's conditions are met.

| Method | Purpose |
| :--- | :--- |
| `isValid()` | Evaluates a `Condition` or `AbstractTrigger` against a context [core/src/main/java/io/kestra/core/services/ConditionService.java:35-56](). |
| `isValid()` | Checks if a list of conditions are all satisfied [core/src/main/java/io/kestra/core/services/ConditionService.java:54-73](). |
| `conditionContext()` | Builds the `ConditionContext` containing `RunContext`, `Flow`, and `Execution` [core/src/main/java/io/kestra/core/services/ConditionService.java:78-84](). |

Sources:
- [core/src/main/java/io/kestra/core/services/ConditionService.java:31-106]()

## Scheduler Implementation and Locking

The `TriggerScheduler` [scheduler/src/main/java/io/kestra/scheduler/TriggerScheduler.java]() manages the evaluation loop, while `TriggerEventHandler` [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:59]() processes state changes.

### Locking Mechanism
To prevent duplicate executions, Kestra uses an evaluation lock mechanism:
*   **`isLocked()`**: A boolean flag on `TriggerState` [core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java:100]() indicating if the trigger is currently being evaluated or has an active execution.
*   **`executionId`**: The ID of the execution that locked the trigger [core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java:103](). This ensures that only one execution can be associated with a trigger at a time, unless `allowConcurrent` is true.
*   **`evaluatedAt`**: Timestamp of the last evaluation [core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java:106]().

### Code Entity Mapping: Scheduler Logic

```mermaid
graph TD
    subgraph "Scheduler Engine"
        A[("TriggerScheduler")] --> B[("TriggerEventHandler")]
        B --> C[("TriggerStateStore")]
    end

    subgraph "Evaluation Logic"
        D[("PollingTriggerInterface.eval()")]
        E[("ConditionService.isValid()")]
        F[("TriggerService.generateEvaluationResult()")]
    end

    subgraph "Queue Interaction"
        G[("TriggerExecutionPublisher")]
    end

    A -- "1. Poll due triggers" --> C
    A -- "2. Evaluate" --> D
    D -- "3. Validate Conditions" --> E
    E -- "4. Result" --> F
    F -- "5. Dispatch Execution" --> G
    B -- "6. Update State" --> C
```
Sources:
- [scheduler/src/main/java/io/kestra/scheduler/TriggerScheduler.java]()
- [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:92-111]()
- [core/src/main/java/io/kestra/core/models/triggers/TriggerService.java:21-29]()
- [core/src/main/java/io/kestra/core/scheduler/model/TriggerState.java]()

## Backfill Operations

Backfill allows Kestra to replay triggers for a past period.

1.  **Event Handling**: `TriggerEventHandler` handles `CreateBackfillTrigger` events [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:118]().
2.  **State Update**: The trigger state is updated with a `Backfill` object containing `start`, `end`, `inputs`, and `labels` [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:156-160]().
3.  **Iteration**: The scheduler detects the backfill and computes the `nextEvaluationDate` accordingly [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:142]().
4.  **Cleanup**: `onDeleteBackfillTrigger` restores the previous schedule state once complete [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:154-168]().

Sources:
- [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:118-168]()
- [core/src/main/java/io/kestra/core/models/triggers/TriggerContext.java:47]()

## Trigger Interaction with Queue Layer

Triggers communicate with the execution engine via the queue layer:

1.  **Result Generation**: `TriggerService.generateEvaluationResult()` creates a `TriggerEvaluationResult` [core/src/main/java/io/kestra/core/models/triggers/TriggerService.java:21-29]().
2.  **Execution Creation**: For legacy or specific cases, `TriggerService.generateExecution()` creates a full `Execution` object with an `ExecutionTrigger` [core/src/main/java/io/kestra/core/models/triggers/TriggerService.java:118-136]().
3.  **Publishing**: The `TriggerExecutionPublisher` [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:79]() sends the execution or result to the `TriggerEventQueue` [worker-controller/src/main/java/io/kestra/controller/grpc/services/GrpcWorkerControllerService.java:54]().
4.  **Logging**: `LogEntry` records trigger-related activity using `triggerId` [core/src/main/java/io/kestra/core/models/executions/LogEntry.java:100-118]().

Sources:
- [core/src/main/java/io/kestra/core/models/triggers/TriggerService.java:16-148]()
- [core/src/main/java/io/kestra/core/models/executions/LogEntry.java:100-118]()
- [scheduler/src/main/java/io/kestra/scheduler/TriggerEventHandler.java:79]()
- [worker-controller/src/main/java/io/kestra/controller/grpc/services/GrpcWorkerControllerService.java:54]()

---

# Page: Flow Model and Validation

# Flow Model and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/main/java/io/kestra/cli/services/FileChangedEventListener.java](cli/src/main/java/io/kestra/cli/services/FileChangedEventListener.java)
- [cli/src/main/java/io/kestra/cli/services/FlowFilesManager.java](cli/src/main/java/io/kestra/cli/services/FlowFilesManager.java)
- [cli/src/main/java/io/kestra/cli/services/LocalFlowFileWatcher.java](cli/src/main/java/io/kestra/cli/services/LocalFlowFileWatcher.java)
- [cli/src/test/java/io/kestra/cli/services/FileChangedEventListenerTest.java](cli/src/test/java/io/kestra/cli/services/FileChangedEventListenerTest.java)
- [cli/src/test/resources/application-file-watch.yml](cli/src/test/resources/application-file-watch.yml)
- [cli/src/test/resources/warning/flow-with-warning.yaml](cli/src/test/resources/warning/flow-with-warning.yaml)
- [core/src/main/java/io/kestra/core/exceptions/CyclicGraphException.java](core/src/main/java/io/kestra/core/exceptions/CyclicGraphException.java)
- [core/src/main/java/io/kestra/core/models/assets/AssetIdentifier.java](core/src/main/java/io/kestra/core/models/assets/AssetIdentifier.java)
- [core/src/main/java/io/kestra/core/models/assets/AssetsInOut.java](core/src/main/java/io/kestra/core/models/assets/AssetsInOut.java)
- [core/src/main/java/io/kestra/core/models/flows/Flow.java](core/src/main/java/io/kestra/core/models/flows/Flow.java)
- [core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java](core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraph.java](core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraph.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraphTask.java](core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraphTask.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraphTrigger.java](core/src/main/java/io/kestra/core/models/hierarchies/AbstractGraphTrigger.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/FlowGraph.java](core/src/main/java/io/kestra/core/models/hierarchies/FlowGraph.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/GraphCluster.java](core/src/main/java/io/kestra/core/models/hierarchies/GraphCluster.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterAfterExecution.java](core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterAfterExecution.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterEnd.java](core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterEnd.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterRoot.java](core/src/main/java/io/kestra/core/models/hierarchies/GraphClusterRoot.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/GraphTrigger.java](core/src/main/java/io/kestra/core/models/hierarchies/GraphTrigger.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/RelationType.java](core/src/main/java/io/kestra/core/models/hierarchies/RelationType.java)
- [core/src/main/java/io/kestra/core/models/hierarchies/SubflowGraphTask.java](core/src/main/java/io/kestra/core/models/hierarchies/SubflowGraphTask.java)
- [core/src/main/java/io/kestra/core/models/tasks/ExecutableTask.java](core/src/main/java/io/kestra/core/models/tasks/ExecutableTask.java)
- [core/src/main/java/io/kestra/core/models/topologies/FlowRelation.java](core/src/main/java/io/kestra/core/models/topologies/FlowRelation.java)
- [core/src/main/java/io/kestra/core/models/topologies/FlowTopologyGraph.java](core/src/main/java/io/kestra/core/models/topologies/FlowTopologyGraph.java)
- [core/src/main/java/io/kestra/core/models/validations/KestraConstraintViolationException.java](core/src/main/java/io/kestra/core/models/validations/KestraConstraintViolationException.java)
- [core/src/main/java/io/kestra/core/models/validations/ModelValidator.java](core/src/main/java/io/kestra/core/models/validations/ModelValidator.java)
- [core/src/main/java/io/kestra/core/plugins/PluginModule.java](core/src/main/java/io/kestra/core/plugins/PluginModule.java)
- [core/src/main/java/io/kestra/core/repositories/FlowTopologyRepositoryInterface.java](core/src/main/java/io/kestra/core/repositories/FlowTopologyRepositoryInterface.java)
- [core/src/main/java/io/kestra/core/runners/ExecutionRunning.java](core/src/main/java/io/kestra/core/runners/ExecutionRunning.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/UrlDecoderFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/UrlDecoderFilter.java)
- [core/src/main/java/io/kestra/core/services/FlowService.java](core/src/main/java/io/kestra/core/services/FlowService.java)
- [core/src/main/java/io/kestra/core/services/Graph2DotService.java](core/src/main/java/io/kestra/core/services/Graph2DotService.java)
- [core/src/main/java/io/kestra/core/services/GraphService.java](core/src/main/java/io/kestra/core/services/GraphService.java)
- [core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java](core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java)
- [core/src/main/java/io/kestra/core/utils/GraphUtils.java](core/src/main/java/io/kestra/core/utils/GraphUtils.java)
- [core/src/main/java/io/kestra/core/utils/IdUtils.java](core/src/main/java/io/kestra/core/utils/IdUtils.java)
- [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java](core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java)
- [core/src/main/java/io/kestra/plugin/core/execution/Fail.java](core/src/main/java/io/kestra/plugin/core/execution/Fail.java)
- [core/src/main/java/io/kestra/plugin/core/flow/AllowFailure.java](core/src/main/java/io/kestra/plugin/core/flow/AllowFailure.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Dag.java](core/src/main/java/io/kestra/plugin/core/flow/Dag.java)
- [core/src/main/java/io/kestra/plugin/core/flow/If.java](core/src/main/java/io/kestra/plugin/core/flow/If.java)
- [core/src/main/java/io/kestra/plugin/core/flow/LoopUntil.java](core/src/main/java/io/kestra/plugin/core/flow/LoopUntil.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Parallel.java](core/src/main/java/io/kestra/plugin/core/flow/Parallel.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Pause.java](core/src/main/java/io/kestra/plugin/core/flow/Pause.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Sequential.java](core/src/main/java/io/kestra/plugin/core/flow/Sequential.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Switch.java](core/src/main/java/io/kestra/plugin/core/flow/Switch.java)
- [core/src/test/java/io/kestra/core/models/flows/FlowTest.java](core/src/test/java/io/kestra/core/models/flows/FlowTest.java)
- [core/src/test/java/io/kestra/core/models/flows/FlowWithSourceTest.java](core/src/test/java/io/kestra/core/models/flows/FlowWithSourceTest.java)
- [core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java](core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java)
- [core/src/test/java/io/kestra/core/repositories/AbstractFlowTopologyRepositoryTest.java](core/src/test/java/io/kestra/core/repositories/AbstractFlowTopologyRepositoryTest.java)
- [core/src/test/java/io/kestra/core/runners/DisabledTest.java](core/src/test/java/io/kestra/core/runners/DisabledTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/filters/UrlDecodeFilter.java](core/src/test/java/io/kestra/core/runners/pebble/filters/UrlDecodeFilter.java)
- [core/src/test/java/io/kestra/core/services/FlowServiceTest.java](core/src/test/java/io/kestra/core/services/FlowServiceTest.java)
- [core/src/test/java/io/kestra/core/topologies/FlowTopologyServiceTest.java](core/src/test/java/io/kestra/core/topologies/FlowTopologyServiceTest.java)
- [core/src/test/java/io/kestra/core/topologies/FlowTopologyTest.java](core/src/test/java/io/kestra/core/topologies/FlowTopologyTest.java)
- [core/src/test/java/io/kestra/core/utils/GraphUtilsTest.java](core/src/test/java/io/kestra/core/utils/GraphUtilsTest.java)
- [core/src/test/java/io/kestra/core/utils/IdUtilsTest.java](core/src/test/java/io/kestra/core/utils/IdUtilsTest.java)
- [core/src/test/java/io/kestra/core/validations/FlowValidationTest.java](core/src/test/java/io/kestra/core/validations/FlowValidationTest.java)
- [core/src/test/java/io/kestra/core/validations/InputTest.java](core/src/test/java/io/kestra/core/validations/InputTest.java)
- [core/src/test/java/io/kestra/core/validations/WorkingDirectoryTest.java](core/src/test/java/io/kestra/core/validations/WorkingDirectoryTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/BadFlowableTest.java](core/src/test/java/io/kestra/plugin/core/flow/BadFlowableTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/CorrelationIdTest.java](core/src/test/java/io/kestra/plugin/core/flow/CorrelationIdTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/DagTest.java](core/src/test/java/io/kestra/plugin/core/flow/DagTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/FinallyTest.java](core/src/test/java/io/kestra/plugin/core/flow/FinallyTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/FlowCaseTest.java](core/src/test/java/io/kestra/plugin/core/flow/FlowCaseTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/FlowTest.java](core/src/test/java/io/kestra/plugin/core/flow/FlowTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/IfTest.java](core/src/test/java/io/kestra/plugin/core/flow/IfTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/ParallelTest.java](core/src/test/java/io/kestra/plugin/core/flow/ParallelTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/PauseTest.java](core/src/test/java/io/kestra/plugin/core/flow/PauseTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/SequentialTest.java](core/src/test/java/io/kestra/plugin/core/flow/SequentialTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/SwitchTest.java](core/src/test/java/io/kestra/plugin/core/flow/SwitchTest.java)
- [core/src/test/resources/flows/invalids/duplicate.yaml](core/src/test/resources/flows/invalids/duplicate.yaml)
- [core/src/test/resources/flows/invalids/inputs-validation.yaml](core/src/test/resources/flows/invalids/inputs-validation.yaml)
- [core/src/test/resources/flows/invalids/switch-invalid.yaml](core/src/test/resources/flows/invalids/switch-invalid.yaml)
- [core/src/test/resources/flows/valids/finally-flow-error-first.yaml](core/src/test/resources/flows/valids/finally-flow-error-first.yaml)
- [core/src/test/resources/flows/valids/finally-sequential-error-first.yaml](core/src/test/resources/flows/valids/finally-sequential-error-first.yaml)
- [core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill-child.yaml](core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill-child.yaml)
- [core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill-grandchild.yaml](core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill-grandchild.yaml)
- [core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill.yaml](core/src/test/resources/flows/valids/flow-concurrency-parallel-subflow-kill.yaml)
- [core/src/test/resources/flows/valids/if-in-parallel.yaml](core/src/test/resources/flows/valids/if-in-parallel.yaml)
- [core/src/test/resources/flows/valids/parallel-disabled-tasks.yaml](core/src/test/resources/flows/valids/parallel-disabled-tasks.yaml)
- [core/src/test/resources/flows/valids/parallel-fail-with-flowable.yaml](core/src/test/resources/flows/valids/parallel-fail-with-flowable.yaml)
- [core/src/test/resources/flows/valids/pause-behavior.yaml](core/src/test/resources/flows/valids/pause-behavior.yaml)
- [core/src/test/resources/flows/valids/pause-errors-finally-after-execution.yaml](core/src/test/resources/flows/valids/pause-errors-finally-after-execution.yaml)
- [core/src/test/resources/flows/valids/replay-sequential-with-error-handler.yaml](core/src/test/resources/flows/valids/replay-sequential-with-error-handler.yaml)
- [core/src/test/resources/flows/valids/sequential-with-disabled.yaml](core/src/test/resources/flows/valids/sequential-with-disabled.yaml)
- [core/src/test/resources/flows/valids/switch-impossible.yaml](core/src/test/resources/flows/valids/switch-impossible.yaml)
- [core/src/test/resources/flows/valids/switch.yaml](core/src/test/resources/flows/valids/switch.yaml)
- [core/src/test/resources/flows/valids/task-flow.yaml](core/src/test/resources/flows/valids/task-flow.yaml)
- [core/src/test/resources/flows/valids/working-directory-loop.yaml](core/src/test/resources/flows/valids/working-directory-loop.yaml)
- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowTopologyRepository.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2FlowTopologyRepository.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowTopologyRepository.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlFlowTopologyRepository.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowTopologyRepository.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresFlowTopologyRepository.java)
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowTopologyRepository.java](jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcFlowTopologyRepository.java)
- [jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowTopologyRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/repository/AbstractJdbcFlowTopologyRepositoryTest.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/FlowControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/FlowControllerTest.java)
- [webserver/src/test/resources/flows/warningsAndInfos.yaml](webserver/src/test/resources/flows/warningsAndInfos.yaml)

</details>



This page documents the internal representation of Flows within Kestra, the mechanisms for parsing YAML into these models, the validation pipeline, and the generation of flow topologies (graphs). It covers the Flow model classes (`Flow.java`, `FlowWithSource`, `FlowInterface`), the `FlowService` for business logic, the `FlowController` REST API, YAML parsing via `YamlFlowParser`, flow validation logic (`FlowValidator`, `ValidationFactory`), the flow graph and topology model, flow revision/versioning management, the namespace hierarchy, and plugin default injection.

---

## The Flow Model Hierarchy

Kestra represents workflows through a hierarchy of Java classes and interfaces. These abstractions encapsulate the flow metadata, task definitions, triggers, and associated properties. 

### Key Classes and Interfaces

- **`FlowInterface`**  
  The common Java interface implemented by all flow representations. Defines basic properties such as `id`, `namespace`, `tenantId`, and version info.

- **`Flow`**  
  The canonical serializable flow class representing a flow without the source YAML. It contains properties for tasks, triggers, inputs, outputs, variables, concurrency, SLA, and more. It also defines utility methods to traverse tasks recursively and extract all trigger ids [core/src/main/java/io/kestra/core/models/flows/Flow.java:38-191]().

- **`FlowWithSource`**  
  Extends `Flow` by including the original YAML `source` string from which the flow was parsed. This is the standard flow model used when returning flows from storage and via API, ensuring the UI has the flow source for display and editing [core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java:10-89]().

- **`FlowWithException`**  
  A special container used when a flow fails to parse from source. It captures the exception and presents a flow-like view enabling error reporting without breaking flow lists [core/src/main/java/io/kestra/core/services/PluginDefaultService.java:32-32]().

### Flow Revisions

Flows are versioned with an integer `revision` field that increments on each change. This allows Kestra to maintain a history of flow versions.

- Each revision captures a snapshot of the flow definition parsed from YAML.
- History enables rollback, audit, and debugging of flows across versions.
- Revisioned flows are persisted in the repository and live queries can retrieve specific versions [core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java:50-58]().

### Flow Entity Relationship Diagram

This diagram shows mapping between natural-language concepts like "YAML Source" and "Workflow Definition" and their corresponding code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        YAML["YAML Source"]
        Workflow["Workflow Definition"]
        Revision["Flow Version"]
    end

    subgraph "Code Entity Space"
        YamlParser["io.kestra.core.serializers.YamlParser"]
        FlowObj["io.kestra.core.models.flows.Flow"]
        FlowWithSource["io.kestra.core.models.flows.FlowWithSource"]
        FlowService["io.kestra.core.services.FlowService"]
        FlowRepo["io.kestra.core.repositories.FlowRepositoryInterface"]
    end

    YAML -->|Parsed by| YamlParser
    YamlParser -->|Produces| FlowWithSource
    FlowWithSource --|> FlowObj
    FlowService -->|Manages| FlowWithSource
    FlowService -->|Persists via| FlowRepo
    FlowRepo -->|Stores| Revision
```

Sources: [core/src/main/java/io/kestra/core/models/flows/Flow.java:38-191](), [core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java:10-89](), [core/src/main/java/io/kestra/core/services/FlowService.java:66-148](), [core/src/main/java/io/kestra/core/serializers/YamlParser.java:1-1]()

---

## YAML Parsing and Plugin Defaults

### YAML Parsing

Flows are authored or imported as YAML documents. The `YamlFlowParser` (through `FlowParsingService`) performs strict parsing:

- Translates YAML source into Java POJOs (`FlowWithSource`).
- Enforces syntax correctness, including detection of duplicate keys.
- Parses inputs, tasks (including nested, subflow tasks), triggers, outputs, and plugin defaults.
- Raises clear exceptions on parsing failures to aid UI and API error reporting [core/src/main/java/io/kestra/core/services/FlowService.java:127-142]().

### Plugin Defaults Injection

Kestra supports **Plugin Defaults** to define default configuration properties for plugins globally or per namespace.

- **Global defaults**: configured centrally for plugin types by administrators and injected during flow parsing. These act as fallback defaults for specific plugin properties.
- **Flow-level defaults**: defined inside a flow YAML block `pluginDefaults`, allow flow-scoped default values for task plugins.
  
The service `PluginDefaultService` merges these defaults into parsed flow definitions before validation or execution, ensuring that all relevant plugins get appropriate default values [core/src/main/java/io/kestra/core/services/FlowService.java:125-135]().

---

## Flow Validation

Validation is performed to guarantee flows are syntactically and semantically correct, preventing runtime failures.

### Validation Pipeline in `FlowService`

- On flow **creation** or **update**, the flow source is parsed with strict checks.
- If the flow is not a draft, the parsed model is passed to the `ModelValidator` for JSR 380 constraint validations.
- Additional custom validations occur using `FlowValidator`, targeting logical flow inconsistencies.
- Validation also includes plugin default detection and their correctness validation.

```java
// Simplified validation call on create
FlowWithSource parsed = flowParsingService.parse(flow.getTenantId(), flow.getSource(), true);
modelValidator.validate(flowParsingService.parseForValidation(parsed));
```

Failures will raise exceptions that are returned via API to the user for correction [core/src/main/java/io/kestra/core/services/FlowService.java:120-141]().

### The `FlowValidator` ConstraintValidator

This is a Micronaut constraint validator implementing the `@FlowValidation` annotation applied on `Flow`.

Checks performed include:

- **Namespace existence**: verifies the namespace exists in the system (unless skipped) [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:40-50]().
- **Uniqueness**: checks for duplicate task IDs, trigger IDs, inputs, outputs, and input expanded paths to avoid shadowing or conflicts [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:52-99]().
- **No recursive subflow calls**: ensures flows do not call themselves as subflows, preventing infinite loops [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:70-77]().
- **Schedule trigger input check**: confirms all inputs referenced in schedule triggers have defaults or are defined [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:112-115]().
- **System label protection**: forbids user-defined labels with reserved system prefixes [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:116-121]().
- **Pebble expression syntax**: validates uses of inputs/outputs keys in variable references, especially disallowing dot notation for keys containing dashes, requiring bracket notation [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:121-147]().
- **Enterprise Edition features**: rejects flow elements (like assets or EE-only inputs) if not allowed in open-source edition [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:156-160]().

When violations are detected, detailed messages are accumulated for display.

### Validation Error Handling

The REST API surfaces these errors via `ConstraintViolationException`, which contains detailed constraint violation messages including locations if YAML syntax fails [core/src/test/java/io/kestra/core/validations/FlowValidationTest.java:55-120]().

---

## Flow Topology and Graph Model

Kestra internally represents a flow as a directed acyclic graph (DAG) for execution order determination, visualization, and analysis. This topology is richer than the linear list of tasks, capturing clusters, parallel execution branches, error handlers, and dependencies.

### Graph Model

- **`FlowGraph`**: Represents the graph output returned by the API. Contains:
  - **Nodes**: AbstractGraphTask instances representing each task, subflow, and control node [core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java:53-110]().
  - **Edges**: Model control flow edges of various types (`SEQUENTIAL`, `PARALLEL`, `CHOICE`, `ERROR`) [core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java:108-109]().
  - **Clusters**: Group sets of tasks, such as nested sequential or parallel groups, represented by `GraphCluster` for UI grouping and logical demarcation [core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java:77-77]().

### Graph Generation Flow

The `GraphService` orchestrates flow conversion into a graph model using the utility `GraphUtils`:

```mermaid
graph LR
    subgraph "Input"
        F["io.kestra.core.models.flows.FlowWithSource"]
    end

    subgraph "Processing"
        GS["io.kestra.core.services.GraphService"]
        GU["io.kestra.core.utils.GraphUtils"]
    end

    subgraph "Output: FlowGraph"
        Nodes["List of io.kestra.core.models.hierarchies.AbstractGraphTask"]
        Edges["List of io.kestra.core.models.topologies.FlowRelation"]
        Clusters["List of io.kestra.core.models.hierarchies.GraphCluster"]
    end

    F --> GS
    GS --> GU
    GU --> Nodes
    GU --> Edges
    GU --> Clusters
```

This graph is used for topology visualization in the UI and for scheduling decisions [core/src/main/java/io/kestra/core/services/GraphService.java:20-40](), [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:130-165]().

### Flow Topology Service

The `FlowTopologyService` constructs and maintains topology relationships between different flows, especially for parent-child relationships:

- Identifies when a flow calls subflows (`ExecutableTask`) or when triggers link flows.
- Builds a topology repository (`FlowTopologyRepositoryInterface`) that caches and manages these relationships for efficient queries [core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java:25-40](), [core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java:160-205]().

### Topology Diagram

```mermaid
graph TD
    subgraph "Flows"
        ParentFlow["Flow A (Parent)"]
        ChildFlow["Flow B (Child)"]
    end

    subgraph "Services"
        FTS["io.kestra.core.topologies.FlowTopologyService"]
        FR["io.kestra.core.repositories.FlowRepositoryInterface"]
        FTR["io.kestra.core.repositories.FlowTopologyRepositoryInterface"]
    end

    subgraph "Output"
        FTG["io.kestra.core.models.topologies.FlowTopologyGraph"]
    end

    ParentFlow -- "Contains ExecutableTask or Flow Trigger" --> FTS
    ChildFlow -- "Is referenced by Parent" --> FTS

    FTS -->|isFlowTaskChild()| ParentFlow
    FTS -->|isTriggerChild()| ChildFlow

    FTS -->|Generates| FlowTopology["io.kestra.core.models.topologies.FlowTopology"]
    FlowTopology --> FTR
    FTR -->|Retrieves| FTG
```

---

## FlowService: Business Logic for Flow Manipulation

`FlowService` is the core service handling flow business logic for creation, update, deletion, and import:

- Validates flow YAML source (strict parsing and schema validation).
- Applies governance and plugin defaults.
- Persists flows through `FlowRepositoryInterface`.
- Broadcasts flow changes downstream to consumers: topology recalculation, scheduler triggers, concurrency limits.
- Supports batch validation of multiple flow sources without persistence.
- Manages flow revisioning automatic increment [core/src/main/java/io/kestra/core/services/FlowService.java:60-150]().

`create()` and `update()` methods perform source parsing and validation. Both methods ensure that downstream services like topology and triggering systems are updated accordingly after changes.

---

## FlowController REST API

`FlowController` exposes HTTP endpoints for CRUD operations on flows:

| Endpoint | HTTP Method | Description |
|----------|-------------|-------------|
| `/api/v1/{tenant}/flows/{namespace}/{id}` | GET | Retrieve a specific flow by namespace and id. Query param `revision` can select specific versions; `source` flag includes the YAML source in response [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:130-165]() |
| `/api/v1/{tenant}/flows` | POST | Create a flow from YAML source via JSON body, returning the created flow [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:190-210]() |
| `/api/v1/{tenant}/flows/{namespace}/{id}/graph` | GET | Generate and return the flow graph topology for a given flow and revision [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:115-165]() |
| `/api/v1/{tenant}/flows/validate` | POST | Validate one or more flow YAML sources without persisting [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:715-745]() |

The controller delegates heavy lifting to `FlowService` and handles exceptions including constraint violations to deliver meaningful HTTP responses.

### Controller and Service Interaction Diagram

```mermaid
graph LR
    A["HTTP Client"] --> |REST API call| FC["io.kestra.webserver.controllers.api.FlowController"]
    FC --> |Delegates create/update| FS["io.kestra.core.services.FlowService"]
    FS --> FR["io.kestra.core.repositories.FlowRepositoryInterface"] 
    FS --> FTR["io.kestra.core.repositories.FlowTopologyRepositoryInterface"]
    FS --> TEQ["io.kestra.core.scheduler.queue.TriggerEventQueue"]
    FS --> BQ["io.kestra.core.queues.BroadcastQueueInterface<FlowInterface>"]

    FC --> |Uses| FPS["io.kestra.core.services.FlowParsingService"]
```

---

## Namespace Hierarchy and Flow Identification

Flows are uniquely identified by `{tenantId, namespace, id, revision}`.

- The namespace groups related flows logically, facilitating multi-tenancy.
- Supporting queries default to the latest revision unless a specific revision is requested.
- When importing flows from files or YAML, files are mapped to namespaces and IDs.
- The identifier system supports flow lifecycle management and rollback.

---

## Flow Revision Import and Update Example

When importing a new flow YAML with an existing id and namespace, the `FlowService.importFlow()`:

- Parses new flow source.
- Checks existing flow presence.
- If different from previous, increments revision and saves new flow revision.
- Returns the created/updated `FlowWithSource`.

This revision management ensures safe versioning of flow definitions [core/src/test/java/io/kestra/core/services/FlowServiceTest.java:145-180]().

---

# Summary

Kestra models workflows through a layered Java object model with `Flow` as the base and `FlowWithSource` including source YAML. The `YamlFlowParser` converts YAML into these models, incorporating plugin defaults. Validation pipelines ensure syntactic and semantic correctness with detailed error reporting via `FlowValidator`. Topologies and graphs represent flows as DAGs using `GraphService` and are crucial for orchestration. The `FlowService` encapsulates flow lifecycle management with revisioning and synchronization to downstream components. The REST API in `FlowController` provides external access to these features.

This comprehensive flow modeling and validation infrastructure guarantees robust workflow definitions ready for orchestration execution.

---

### Sources

- [core/src/main/java/io/kestra/core/models/flows/Flow.java:38-191]()
- [core/src/main/java/io/kestra/core/models/flows/FlowWithSource.java:10-89]()
- [core/src/main/java/io/kestra/core/services/FlowService.java:60-150]()
- [core/src/main/java/io/kestra/core/validations/validator/FlowValidator.java:29-160]()
- [core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java:25-40]()
- [core/src/main/java/io/kestra/core/topologies/FlowTopologyService.java:160-205]()
- [core/src/main/java/io/kestra/core/repositories/FlowTopologyRepositoryInterface.java:1-1]()
- [core/src/test/java/io/kestra/core/models/hierarchies/FlowGraphTest.java:53-115]()
- [webserver/src/main/java/io/kestra/webserver/controllers/api/FlowController.java:74-180]()
- [core/src/test/java/io/kestra/core/validations/FlowValidationTest.java:55-120]()
- [core/src/test/java/io/kestra/core/services/FlowServiceTest.java:51-180]()

---

# Page: RunContext and Pebble Templating

# RunContext and Pebble Templating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java](core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java)
- [core/src/main/java/io/kestra/core/models/executions/LogEntry.java](core/src/main/java/io/kestra/core/models/executions/LogEntry.java)
- [core/src/main/java/io/kestra/core/models/property/Data.java](core/src/main/java/io/kestra/core/models/property/Data.java)
- [core/src/main/java/io/kestra/core/models/property/Property.java](core/src/main/java/io/kestra/core/models/property/Property.java)
- [core/src/main/java/io/kestra/core/models/property/PropertyValueExtractor.java](core/src/main/java/io/kestra/core/models/property/PropertyValueExtractor.java)
- [core/src/main/java/io/kestra/core/models/property/URIFetcher.java](core/src/main/java/io/kestra/core/models/property/URIFetcher.java)
- [core/src/main/java/io/kestra/core/models/tasks/InputFilesInterface.java](core/src/main/java/io/kestra/core/models/tasks/InputFilesInterface.java)
- [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java](core/src/main/java/io/kestra/core/runners/DefaultRunContext.java)
- [core/src/main/java/io/kestra/core/runners/DisplayExpressionRenderer.java](core/src/main/java/io/kestra/core/runners/DisplayExpressionRenderer.java)
- [core/src/main/java/io/kestra/core/runners/FilesService.java](core/src/main/java/io/kestra/core/runners/FilesService.java)
- [core/src/main/java/io/kestra/core/runners/LocalPath.java](core/src/main/java/io/kestra/core/runners/LocalPath.java)
- [core/src/main/java/io/kestra/core/runners/LocalPathFactory.java](core/src/main/java/io/kestra/core/runners/LocalPathFactory.java)
- [core/src/main/java/io/kestra/core/runners/RunContext.java](core/src/main/java/io/kestra/core/runners/RunContext.java)
- [core/src/main/java/io/kestra/core/runners/RunContextFactory.java](core/src/main/java/io/kestra/core/runners/RunContextFactory.java)
- [core/src/main/java/io/kestra/core/runners/RunContextInitializer.java](core/src/main/java/io/kestra/core/runners/RunContextInitializer.java)
- [core/src/main/java/io/kestra/core/runners/RunContextLogger.java](core/src/main/java/io/kestra/core/runners/RunContextLogger.java)
- [core/src/main/java/io/kestra/core/runners/RunContextProperty.java](core/src/main/java/io/kestra/core/runners/RunContextProperty.java)
- [core/src/main/java/io/kestra/core/runners/RunVariables.java](core/src/main/java/io/kestra/core/runners/RunVariables.java)
- [core/src/main/java/io/kestra/core/runners/Secret.java](core/src/main/java/io/kestra/core/runners/Secret.java)
- [core/src/main/java/io/kestra/core/runners/VariableRenderer.java](core/src/main/java/io/kestra/core/runners/VariableRenderer.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskData.java](core/src/main/java/io/kestra/core/runners/WorkerTaskData.java)
- [core/src/main/java/io/kestra/core/runners/configuration/VariableConfiguration.java](core/src/main/java/io/kestra/core/runners/configuration/VariableConfiguration.java)
- [core/src/main/java/io/kestra/core/runners/pebble/AbstractDate.java](core/src/main/java/io/kestra/core/runners/pebble/AbstractDate.java)
- [core/src/main/java/io/kestra/core/runners/pebble/Extension.java](core/src/main/java/io/kestra/core/runners/pebble/Extension.java)
- [core/src/main/java/io/kestra/core/runners/pebble/JsonWriter.java](core/src/main/java/io/kestra/core/runners/pebble/JsonWriter.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleEngineFactory.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleEngineFactory.java)
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleLruCache.java](core/src/main/java/io/kestra/core/runners/pebble/PebbleLruCache.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/KeysFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/KeysFilter.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/TimestampMicroFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/TimestampMicroFilter.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/TimestampMilliFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/TimestampMilliFilter.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/AbstractFileFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/AbstractFileFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/EnvFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/EnvFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/FetchContextFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/FetchContextFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/FileExistsFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/FileExistsFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/FileSizeFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/FileSizeFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/FileURIFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/FileURIFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/HttpFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/HttpFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/IDFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/IDFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/IsFileEmptyFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/IsFileEmptyFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/ReadFileFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/ReadFileFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/RenderFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/RenderFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/RenderOnceFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/RenderOnceFunction.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/UUIDFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/UUIDFunction.java)
- [core/src/main/java/io/kestra/core/secret/SecretObject.java](core/src/main/java/io/kestra/core/secret/SecretObject.java)
- [core/src/main/java/io/kestra/core/utils/Logs.java](core/src/main/java/io/kestra/core/utils/Logs.java)
- [core/src/main/java/io/kestra/core/validations/factory/CustomValidatorFactoryProvider.java](core/src/main/java/io/kestra/core/validations/factory/CustomValidatorFactoryProvider.java)
- [core/src/main/java/io/kestra/core/validations/validator/FileInputValidator.java](core/src/main/java/io/kestra/core/validations/validator/FileInputValidator.java)
- [core/src/main/resources/logback/base.xml](core/src/main/resources/logback/base.xml)
- [core/src/test/java/io/kestra/core/models/property/DynamicPropertyExampleTask.java](core/src/test/java/io/kestra/core/models/property/DynamicPropertyExampleTask.java)
- [core/src/test/java/io/kestra/core/models/property/PropertyTest.java](core/src/test/java/io/kestra/core/models/property/PropertyTest.java)
- [core/src/test/java/io/kestra/core/models/property/URIFetcherTest.java](core/src/test/java/io/kestra/core/models/property/URIFetcherTest.java)
- [core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java](core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/FilesServiceTest.java](core/src/test/java/io/kestra/core/runners/FilesServiceTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextPropertyTest.java](core/src/test/java/io/kestra/core/runners/RunContextPropertyTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextTest.java](core/src/test/java/io/kestra/core/runners/RunContextTest.java)
- [core/src/test/java/io/kestra/core/runners/RunVariablesTest.java](core/src/test/java/io/kestra/core/runners/RunVariablesTest.java)
- [core/src/test/java/io/kestra/core/runners/VariableRendererTest.java](core/src/test/java/io/kestra/core/runners/VariableRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/PebbleExpressionServiceTest.java](core/src/test/java/io/kestra/core/runners/pebble/PebbleExpressionServiceTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/PebbleVariableRendererTest.java](core/src/test/java/io/kestra/core/runners/pebble/PebbleVariableRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/RecursivePebbleVariableRendererTest.java](core/src/test/java/io/kestra/core/runners/pebble/RecursivePebbleVariableRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/filters/DateFilterTest.java](core/src/test/java/io/kestra/core/runners/pebble/filters/DateFilterTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/filters/KeysFilterTest.java](core/src/test/java/io/kestra/core/runners/pebble/filters/KeysFilterTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/AbstractFileFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/AbstractFileFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/EnvFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/EnvFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/FetchContextFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/FetchContextFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/FileExistsFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/FileExistsFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/FileSizeFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/FileSizeFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/FileURIFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/FileURIFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/HttpFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/HttpFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/IDFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/IDFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/IsFileEmptyFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/IsFileEmptyFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/ReadFileFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/ReadFileFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/RenderFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/RenderFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/RenderOncerFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/RenderOncerFunctionTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/UUIDFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/UUIDFunctionTest.java)
- [core/src/test/java/io/kestra/core/utils/LogsTest.java](core/src/test/java/io/kestra/core/utils/LogsTest.java)
- [core/src/test/resources/flows/valids/return.yaml](core/src/test/resources/flows/valids/return.yaml)
- [executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java](executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java)
- [ui/packages/slot-contracts/src/topology-details.ts](ui/packages/slot-contracts/src/topology-details.ts)
- [ui/src/assets/docs/basic.md](ui/src/assets/docs/basic.md)
- [ui/tests/unit/components/plugins/basicDocLinks.spec.ts](ui/tests/unit/components/plugins/basicDocLinks.spec.ts)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java)

</details>



The `RunContext` interface and the Pebble templating integration form the core dynamic expression evaluation mechanism within Kestra's workflow execution engine. This page details the `RunContext` contract, its primary implementations, the way variables are constructed and rendered, the plugin functions & filters available in Pebble templates, and the evaluation pipeline used during task execution.

---

## The RunContext Interface and DefaultRunContext Implementation

### Overview

`RunContext` is an abstract class serving as the main API during task execution. It exposes methods to:

- Access runtime variables (`getVariables()`).
- Render strings/templates with Pebble syntax (`render()` methods).
- Access storage and key-value stores.
- Encrypt and decrypt secrets.
- Log execution steps with progress reporting.
- Register dynamic task results during execution.
- Access OpenTelemetry trace parents.
- Validate beans with Jakarta Bean Validation.

It also exposes variables for secret inputs/outputs, metrics, and manages atomic lifecycle details like logging and storage handles.

### DefaultRunContext

`DefaultRunContext` is the principal mutable implementation used during execution. Its responsibilities include:

- Holding the context variables, storage references, secret keys, validators, and associated beans injected from Micronaut’s `ApplicationContext`.
- Delegating actual variable rendering to the `VariableRenderer`.
- Managing the task-specific logger (`RunContextLogger`) to emit structured logs with secret masking.
- Maintaining metric recording and dynamic results registration.
- Provides utilities to encrypt and decrypt secret data, and accesses local filesystem paths relevant to the running task.
- Exposes `triggerExecutionId`, `traceParent` (for distributed tracing), and secret inputs/outputs.

It uses immutability (`Collections.unmodifiableMap`) on variables for thread safety, and tracks initialization via atomic boolean flags to ensure one-time setup from the application context.

Initialization is manually triggered via `init(ApplicationContext)` which loads essential beans such as:

- `VariableRenderer` for expression rendering.
- `MetricRegistry` for metrics recording.
- `KVStoreService` for KV data access.
- `EncryptionConfig` for secret encryption keys.
- `Validator` for runtime bean validation.
- `RunContextSDKFactory` to provide task SDK services.

_Example methods:_

- `render(String inline)`: Renders a string using Pebble given current variables.
- `metric(AbstractMetricEntry<?>)`: Adds a metric to the context.
- `storage()`: Returns access to Kestra internal storage.
- `logger()`: Returns the contextual logger for emitting logs with masking.

This implementation is the foundation for templating and expression evaluation in the backend.

---

## RunContextFactory and RunContext Lifecycle

`RunContextFactory` builds `RunContext` instances based on:

- Task runtime metadata (execution, flow, trigger).
- Variables aggregation via `RunVariables`.
- Registers secret inputs and outputs for masking.
- Injects necessary service beans and properties from Micronaut `ApplicationContext`.

It ensures all needed context data is merged into a coherent variable map passed to `DefaultRunContext`.

This factory is used both for tasks and for trigger/condition evaluations, ensuring consistent expression support across Kestra.

---

## RunVariables: Constructing the Runtime Variable Map

`RunVariables` statically builds the comprehensive map of all variables accessible in a workflow execution, including:

- **Flow-level metadata:** `flow.id`, `flow.namespace`, `flow.revision`.
- **Execution properties:** `execution.id`, `execution.state`, `execution.startDate`.
- **Input and output maps:** User inputs (`inputs.*`) and task outputs (`outputs.*`).
- **Task and TaskRun details:** Current task id, type, and current taskrun info.
- **Trigger details:** Information about the trigger initiating the flow.
- **Labels and environment variables:** Execution and system labels (`labels.*`, `envs.*`).
- **Iteration context:** For each loop iteration, accessible as `item` variables.
- **Kestra configuration:** `kestra.environment`, `kestra.url`, global configs.
- **Parent tasks:** Access to flow parents via `parent` and `parents`.

The variables map is immutable and used directly by the `RunContext` to feed Pebble template rendering.

### Variable Assembly Pipeline Diagram

```mermaid
graph TD
    subgraph "Data Sources"
        Exec["Execution"]
        Flow["FlowInterface"]
        TaskRun["TaskRun"]
        Trigger["AbstractTrigger"]
        Inputs["Flow Inputs"]
        Vars["Flow Variables"]
        Globals["Global Config"]
        Envs["Environment Variables"]
    end

    subgraph "Code Components"
        RVBuilder["RunVariables.Builder"]
        RC["DefaultRunContext"]
        VR["VariableRenderer"]
    end

    Exec --> RVBuilder
    Flow --> RVBuilder
    TaskRun --> RVBuilder
    Trigger --> RVBuilder
    Inputs --> RVBuilder
    Vars --> RVBuilder
    Globals --> RVBuilder
    Envs --> RVBuilder

    RVBuilder -- "build()" --> VariablesMap["Map<String, Object> variables"]
    VariablesMap --> RC
    RC -- "render()" --> VR
```

---

## VariableRenderer: Pebble Template Rendering Engine

`VariableRenderer` is responsible for evaluating Pebble expressions within string or object templates.

### Key Features

- **Recursive Rendering:** Renders templates repeatedly until no nested expressions remain or max render count (100) is reached.
- **Typed Output Rendering:** Supports returning rendered results as raw Java objects (e.g., Maps, Lists) or JSON strings.
- **Handling Raw Block Tags:** Preserves `{% raw %}` blocks during rendering to avoid unintended substitutions.
- **Exception Handling:** Converts Pebble runtime exceptions into Kestra-specific `IllegalVariableEvaluationException` with helpful diagnostics.
- **Caching:** Uses internally cached Pebble templates for performance, managed via `PebbleLruCache`.

### Rendering Flow

- Inputs can be a string or arbitrary object.
- If no `{` character in a string, rendering shortcut bypasses engine.
- Supports both recursive and one-pass evaluation modes.
- Uses `PebbleEngine` to compile and evaluate templates with the given variables map.

---

## Pebble Engine Configuration and Cache

- `PebbleEngineFactory` creates the main `PebbleEngine` singleton.
- Registers Kestra-specific `Extension` to add custom functions, filters, tests, and operators.
- Uses `PebbleLruCache` — an LRU caching layer built on top of Guava Cache — caching compiled templates keyed by their source string.

This caching reduces template recompilation overhead during workflows that reuse the same expressions across many tasks or executions.

---

## Custom Pebble Extension

### The `Extension` Class

Kestra extends Pebble with:

- **Functions**: e.g., `kv()`, `secret()`, `read()`, `json()`, `now()`, `env()`, `fileURI()`, HTTP calls.
- **Filters:** e.g., `jq`, `toJson`, `yaml`, `date`, `slugify`, `regexMatch`, `indent`, `sha1`, and others.
- **Tests:** e.g., `json` to check if input is JSON.
- **Operators:** Adds custom binary operators like null coalescing (`??`), undefined coalescing (`???`), and membership (`isIn`).

All these extensions enable powerful data querying and transformation capabilities inside task and flow expressions.

### Built-in Functions Highlight

| Function Name | Description | Reference |
|---------------|-------------|-----------|
| `kv(key)`     | Retrieves a value from the Key-Value store scoped to the current namespace, supporting hierarchical keys and fallbacks. | [Extension.java:147]() |
| `secret(key)` | Retrieves secrets securely for injection in templates; wraps secret management. | [Extension.java:146]() |
| `read(path)`  | Reads file contents, supporting Kestra internal storage URIs, namespace files, and local file access through task working directories. | [ReadFileFunction.java:40-86]() |
| `json(string)`| Parses a JSON string to native Pebble objects (maps/lists). | [Extension.java:144]() |
| `now()`      | Returns current datetime for temporal expressions. | [Extension.java:143]() |
| `fileURI(path)`| Returns a URI for a namespace file, making referencing easier in templates. | [Extension.java:150]() |

The `read()` function is particularly significant as it supports multiple URI schemes:

- `kestra:///` for internal storage.
- `file:///` for local disk (working directory).
- Namespace files under `kestra://namespacestorage/`.
- Specific versions via a `revision` parameter.

### Filters and Tests

Kestra offers comprehensive data manipulation filters:

- `jq` enables running jq queries on JSON data.
- Date/time formatters and modifiers (`date`, `dateAdd`).
- String manipulation filters (`slugify`, `regexMatch`, `indent`).
- Hashing filters (SHA1, MD5).
- Flattening and nesting filters for JSON/YAML.

Tests help verify data structures, like `json` for JSON validation.

---

## Expression Evaluation Pipeline

The evaluation of expressions embedded in tasks and flows is a coordinated interaction between task code, the RunContext, Pebble engine, extensions, and lookup services.

### Expression Evaluation Flow

```mermaid
sequenceDiagram
    participant Task as "Task (e.g. Log)"
    participant RC as "DefaultRunContext"
    participant VR as "VariableRenderer"
    participant PE as "PebbleEngine"
    participant EXT as "Extension (Functions/Filters)"
    participant Store as "Data Sources (KV Store, Storage, Secrets)"

    Task->>RC: Call render(propertyString)
    RC->>VR: Delegate render(inline, variables)
    VR->>PE: Compile and evaluate template
    PE->>EXT: Lookup custom functions or filters (kv, secret, read, date, etc.)
    EXT->>Store: Fetch data from KVStore, secrets vault, or Storage
    Store-->>EXT: Return requested data
    EXT-->>PE: Return processed evaluation result
    PE-->>VR: Return rendered output
    VR-->>RC: Return final evaluated value
    RC-->>Task: Provide evaluated property value
```

This flow supports:

- Dynamic variable substitution.
- Secure secret resolution and masking.
- Accessing external/internal files.
- JSON parsing and transformation.
- Complex data computations with date and string operators.

---

## AI and Expression Context

Kestra's AI integration leverages the expression evaluation system to provide context-aware prompts and completions.

- Services like `AiServiceManager` and `GeminiAiService` use expression contexts to resolve flow variables for AI-powered YAML generation and documentation.
- The UI's `FlowAutoCompletionProvider` depends on variable and function metadata to suggest valid completions during flow authoring.

This showcases the extensibility and foundational role of Pebble templates and RunContext in Kestra’s broader ecosystem.

---

# Summary

| Component             | Role                                                                                             | Key Classes/Files                                 |
|-----------------------|-------------------------------------------------------------------------------------------------|--------------------------------------------------|
| **RunContext**        | Interface exposing variables, rendering, storage, and logging during task execution.            | `RunContext.java`, `DefaultRunContext.java`     |
| **RunContextFactory** | Creates and initializes `RunContext` instances with merged variables and services.              | `RunContextFactory.java`                         |
| **RunVariables**      | Static builder aggregating all available variables for the execution context.                    | `RunVariables.java`                              |
| **VariableRenderer**  | Evaluates Pebble templates recursively with Kestra-specific config, error handling, and caching.| `VariableRenderer.java`, `PebbleEngineFactory.java` |
| **Pebble Extension**  | Custom Pebble functions, filters, and operators exposing Kestra-specific capabilities.           | `Extension.java`                                 |
| **Built-in Functions**| `kv()`, `secret()`, `read()`, `json()`, `now()`, `env()` - provide access to storage, secrets, data parsing. | See above in Pebble Functions                   |
| **Expression Pipeline**| Defines the flow of expression rendering from tasks through the template engine and extensions. | Diagram above                                   |

This page highlights how Kestra unifies variable management, secure secret handling, robust storage access, and template-based expression evaluation with Pebble into a seamless developer experience for runtime scripting and flow definition.

---

## Sources

- [core/src/main/java/io/kestra/core/runners/RunContext.java:24-170]()
- [core/src/main/java/io/kestra/core/runners/DefaultRunContext.java:53-233]()
- [core/src/main/java/io/kestra/core/runners/RunContextFactory.java]()
- [core/src/main/java/io/kestra/core/runners/RunVariables.java:29-180]()
- [core/src/main/java/io/kestra/core/runners/VariableRenderer.java:21-183]()
- [core/src/main/java/io/kestra/core/runners/pebble/Extension.java:25-133]()
- [core/src/main/java/io/kestra/core/runners/pebble/functions/ReadFileFunction.java:22-86]()
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleEngineFactory.java]()
- [core/src/main/java/io/kestra/core/runners/pebble/PebbleLruCache.java]()

---

# Page: Storage, KV Store, and Namespace Files

# Storage, KV Store, and Namespace Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/models/flows/FlowWithException.java](core/src/main/java/io/kestra/core/models/flows/FlowWithException.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/TargetOS.java](core/src/main/java/io/kestra/core/models/tasks/runners/TargetOS.java)
- [core/src/main/java/io/kestra/core/runners/pebble/functions/KvFunction.java](core/src/main/java/io/kestra/core/runners/pebble/functions/KvFunction.java)
- [core/src/main/java/io/kestra/core/services/DefaultNamespaceService.java](core/src/main/java/io/kestra/core/services/DefaultNamespaceService.java)
- [core/src/main/java/io/kestra/core/services/KVStoreService.java](core/src/main/java/io/kestra/core/services/KVStoreService.java)
- [core/src/main/java/io/kestra/core/services/NamespaceService.java](core/src/main/java/io/kestra/core/services/NamespaceService.java)
- [core/src/main/java/io/kestra/core/storages/InternalNamespace.java](core/src/main/java/io/kestra/core/storages/InternalNamespace.java)
- [core/src/main/java/io/kestra/core/storages/Namespace.java](core/src/main/java/io/kestra/core/storages/Namespace.java)
- [core/src/main/java/io/kestra/core/storages/NamespaceFile.java](core/src/main/java/io/kestra/core/storages/NamespaceFile.java)
- [core/src/main/java/io/kestra/core/storages/StorageInterface.java](core/src/main/java/io/kestra/core/storages/StorageInterface.java)
- [core/src/main/java/io/kestra/core/storages/configuration/TempFileDeletionConfiguration.java](core/src/main/java/io/kestra/core/storages/configuration/TempFileDeletionConfiguration.java)
- [core/src/main/java/io/kestra/core/storages/configuration/TempFileDeletionConfigurer.java](core/src/main/java/io/kestra/core/storages/configuration/TempFileDeletionConfigurer.java)
- [core/src/main/java/io/kestra/core/storages/kv/InternalKVStore.java](core/src/main/java/io/kestra/core/storages/kv/InternalKVStore.java)
- [core/src/main/java/io/kestra/core/storages/kv/KVStore.java](core/src/main/java/io/kestra/core/storages/kv/KVStore.java)
- [core/src/main/java/io/kestra/core/utils/FileUtils.java](core/src/main/java/io/kestra/core/utils/FileUtils.java)
- [core/src/main/java/io/kestra/core/utils/WindowsUtils.java](core/src/main/java/io/kestra/core/utils/WindowsUtils.java)
- [core/src/main/java/io/kestra/plugin/core/kv/Delete.java](core/src/main/java/io/kestra/plugin/core/kv/Delete.java)
- [core/src/main/java/io/kestra/plugin/core/kv/Get.java](core/src/main/java/io/kestra/plugin/core/kv/Get.java)
- [core/src/main/java/io/kestra/plugin/core/kv/GetKeys.java](core/src/main/java/io/kestra/plugin/core/kv/GetKeys.java)
- [core/src/main/java/io/kestra/plugin/core/kv/Set.java](core/src/main/java/io/kestra/plugin/core/kv/Set.java)
- [core/src/main/java/io/kestra/plugin/core/namespace/DeleteFiles.java](core/src/main/java/io/kestra/plugin/core/namespace/DeleteFiles.java)
- [core/src/main/java/io/kestra/plugin/core/namespace/DownloadFiles.java](core/src/main/java/io/kestra/plugin/core/namespace/DownloadFiles.java)
- [core/src/main/java/io/kestra/plugin/core/namespace/UploadFiles.java](core/src/main/java/io/kestra/plugin/core/namespace/UploadFiles.java)
- [core/src/test/java/io/kestra/core/runners/pebble/functions/KvFunctionTest.java](core/src/test/java/io/kestra/core/runners/pebble/functions/KvFunctionTest.java)
- [core/src/test/java/io/kestra/core/services/KVStoreServiceTest.java](core/src/test/java/io/kestra/core/services/KVStoreServiceTest.java)
- [core/src/test/java/io/kestra/core/storages/InternalKVStoreTest.java](core/src/test/java/io/kestra/core/storages/InternalKVStoreTest.java)
- [core/src/test/java/io/kestra/core/storages/InternalNamespaceTest.java](core/src/test/java/io/kestra/core/storages/InternalNamespaceTest.java)
- [core/src/test/java/io/kestra/core/storages/NamespaceFileTest.java](core/src/test/java/io/kestra/core/storages/NamespaceFileTest.java)
- [core/src/test/java/io/kestra/core/utils/FileUtilsTest.java](core/src/test/java/io/kestra/core/utils/FileUtilsTest.java)
- [core/src/test/java/io/kestra/core/utils/WindowsUtilsTest.java](core/src/test/java/io/kestra/core/utils/WindowsUtilsTest.java)
- [core/src/test/java/io/kestra/plugin/core/kv/DeleteTest.java](core/src/test/java/io/kestra/plugin/core/kv/DeleteTest.java)
- [core/src/test/java/io/kestra/plugin/core/kv/GetKeysTest.java](core/src/test/java/io/kestra/plugin/core/kv/GetKeysTest.java)
- [core/src/test/java/io/kestra/plugin/core/kv/GetTest.java](core/src/test/java/io/kestra/plugin/core/kv/GetTest.java)
- [core/src/test/java/io/kestra/plugin/core/kv/SetTest.java](core/src/test/java/io/kestra/plugin/core/kv/SetTest.java)
- [core/src/test/java/io/kestra/plugin/core/namespace/DeleteFilesTest.java](core/src/test/java/io/kestra/plugin/core/namespace/DeleteFilesTest.java)
- [core/src/test/java/io/kestra/plugin/core/namespace/DownloadFilesTest.java](core/src/test/java/io/kestra/plugin/core/namespace/DownloadFilesTest.java)
- [core/src/test/java/io/kestra/plugin/core/namespace/UploadFilesTest.java](core/src/test/java/io/kestra/plugin/core/namespace/UploadFilesTest.java)
- [storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java](storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java)
- [storage-local/src/test/java/io/kestra/storage/local/LocalStorageTest.java](storage-local/src/test/java/io/kestra/storage/local/LocalStorageTest.java)
- [tests/src/main/java/io/kestra/core/storage/StorageTestSuite.java](tests/src/main/java/io/kestra/core/storage/StorageTestSuite.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/KVController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/KVController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceFileController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceFileController.java)
- [webserver/src/main/java/io/kestra/webserver/exceptions/SecurityExceptionHandler.java](webserver/src/main/java/io/kestra/webserver/exceptions/SecurityExceptionHandler.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/KVControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/KVControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/NamespaceFileControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/NamespaceFileControllerTest.java)

</details>



Kestra provides a unified storage abstraction layer that handles internal data persistence, namespace-scoped files, and a Key-Value (KV) store. This system ensures tenant isolation, supports various backends (including Local, S3, GCS, Azure), and exposes data to the execution engine via a custom URI scheme.

## Internal Storage Architecture

The storage system is based on the `StorageInterface`, which provides an abstraction for file-like operations scoped by tenant and namespace. This interface supports CRUD, listing, and metadata retrieval operations, and its implementations handle different storage backends.

### StorageInterface and Primary Implementations

#### StorageInterface

- Defines operations for accessing internal Kestra storage such as `get`, `put`, `delete`, and `list` [core/src/main/java/io/kestra/core/storages/StorageInterface.java:28-170]().
- All methods take tenant ID and optional namespace identifiers, enforcing strict tenant and namespace isolation.
- Supports retrieval of instance-scoped resources (resources shared across all tenants) via separate methods.
- Protects against path traversal attacks by disallowing relative paths containing "`..`" within implementations.

#### LocalStorage

- Default `StorageInterface` implementation for local filesystem storage [storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java:39-158]().
- Persists files under a configurable `basePath` on disk.
- Tenant isolation is done by appending the tenant ID as a directory in the base path.
- Robust against path traversal attacks; normalizes and validates all paths.
- Supports recursive listing with optional inclusion of directories.
- Maintains metadata file alongside files (e.g., `.metadata` extension) for storing additional attributes.

#### InternalStorage and InternalNamespace

These form in-process abstractions that provide facade APIs over the storage implementation for the current tenant and namespace context:

- `InternalStorage` represents the tenant-scoped storage interface usable by the run context [core/src/main/java/io/kestra/core/storages/InternalStorage.java:18-47]().
- `InternalNamespace` abstracts namespace-level file operations including managing files, directories, and their revisions [core/src/main/java/io/kestra/core/storages/InternalNamespace.java:33-200+]().

### Storage URI Scheme (`kestra:///`)

- Kestra defines a storage URI scheme `kestra:///` to uniquely identify internal storage objects.
- Example usage:
  - `kestra:///namespace/file.txt` refers to a file within a namespace.
  - Paths like `kestra:///tenant/namespace/execution-id/file.ion` refer to execution-specific output files.
- The scheme helps enforce tenant and namespace isolation transparently at the URI layer.
- Implementations resolve these URIs internally without modifying the tenant or namespace segments [storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java:55-88]().

---

### Storage Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task_Output_File["Task Output File"]
        Namespace_File["Namespace File"]
        KV_Value["KV Value"]
    end

    subgraph "Code Entity Space"
        RunContext["RunContext"]
        InternalStorage["InternalStorage"]
        StorageInterface["StorageInterface"]
        LocalStorage["LocalStorage"]
        InternalKVStore["InternalKVStore"]

        RunContext --|"storage()"| InternalStorage
        InternalStorage --|"putFile()"| StorageInterface
        StorageInterface <|-- LocalStorage
        RunContext --|"namespaceKv()"| InternalKVStore
        InternalKVStore --|"uses"| StorageInterface
    end

    Task_Output_File -.-> RunContext
    Namespace_File -.-> InternalStorage
    KV_Value -.-> InternalKVStore
```

Sources:  
[core/src/main/java/io/kestra/core/storages/StorageInterface.java:28-170](),  
[storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java:39-158](),  
[core/src/main/java/io/kestra/core/storages/InternalStorage.java:18-47]().

## Key-Value (KV) Store

The KV Store provides a namespace-scoped, persistent key-value store that allows flows and tasks to save and retrieve arbitrary state and configuration data. It supports metadata, TTL, and hierarchical namespace inheritance.

### KVStore Interface and InternalKVStore Implementation

- `KVStore` interface defines basic KV operations such as `put`, `get`, `list`, and `delete` for keys within a namespace [core/src/main/java/io/kestra/core/storages/kv/KVStore.java:12-40]().
- `InternalKVStore` implements `KVStore` using the underlying `StorageInterface`. It stores KV values in Amazon Ion format with associated metadata files [core/src/main/java/io/kestra/core/storages/kv/InternalKVStore.java:20-75]().

#### Persistence Details

- Keys are stored physically as files in the namespace directory under subfolder `/_kv/`.
- Each key `foo` has a value file `foo.ion` and a metadata file `foo.ion.metadata` that includes JSON metadata such as description, creation, expiration dates, and versioning.
- Expired keys are skipped during list and retrieval.
- Deleted keys are soft-deleted by marking them as deleted in metadata but files are kept, enabling versioning and rollback.

#### Namespace Inheritance

- In hierarchical namespaces (e.g., `io.kestra` is parent of `io.kestra.plugins`), the KV lookup can traverse parent namespaces to inherit values.
- This is supported at the REST API and KV Store service level [webserver/src/main/java/io/kestra/webserver/controllers/api/KVController.java:60-100]().

### KV REST API (`KVController`)

- Provides HTTP endpoints to manage KV entries scoped per tenant and namespace.

| Method | Endpoint                                                 | Description                             |
|--------|----------------------------------------------------------|-------------------------------------|
| GET    | `/api/v1/{tenant}/kv`                                    | List all keys for tenant [57-70]()  |
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/kv/{key}`      | Get value and metadata for a key [103-121]() |
| PUT    | `/api/v1/{tenant}/namespaces/{namespace}/kv/{key}`      | Set key-value (supports Ion/json) [124-141]() |
| DELETE | `/api/v1/{tenant}/namespaces/{namespace}/kv/{key}`      | Delete a key from namespace [144-150]() |

- Supports sorting, paging, filtering keys, and bulk deletion.

### Pebble Template Integration

- KV access is directly supported in Kestra flow YAML using the Pebble helper function `kv()`.

Example usage:
```yaml
{{ kv('exampleKey', namespace='my.namespace') }}
```

- Implemented via `KvFunction` which fetches the KV value from the `RunContext`'s `InternalKVStore` [core/src/main/java/io/kestra/core/runners/pebble/functions/KvFunction.java:20-40]().

---

### KV Store Data Flow Sequence

```mermaid
sequenceDiagram
    participant Worker
    participant RC as RunContext
    participant KV as InternalKVStore
    participant SI as StorageInterface

    Note over Worker, SI: Setting a KV Value (Set Task)
    Worker->>RC: namespaceKv("example.ns")
    RC->>KV: new InternalKVStore(...)
    Worker->>KV: put("key", "value", metadata)
    KV->>SI: put(tenant, "example.ns", "/_kv/key.ion", byte-stream + metadata)

    Note over Worker, SI: Getting a KV Value
    Worker->>RC: namespaceKv("example.ns")
    RC->>KV: get("key")
    KV->>SI: get(tenant, "example.ns", "/_kv/key.ion")
    SI-->>KV: KV data + metadata
    KV-->>Worker: KV value wrapped with metadata
```

Sources:  
[core/src/main/java/io/kestra/core/storages/kv/InternalKVStore.java:30-120](),  
[webserver/src/main/java/io/kestra/webserver/controllers/api/KVController.java:40-150](),  
[core/src/main/java/io/kestra/core/runners/pebble/functions/KvFunction.java:20-40](),  
[core/src/main/java/io/kestra/plugin/core/kv/Set.java:60-140]().

## Namespace Files

Namespace files are mutable user-managed files stored inside a namespace area in the Kestra internal storage. These files are versioned and can be organized in directories. They are commonly used for scripts, configuration, shared resources, or small datasets.

### Namespace File Management (`InternalNamespace` and Tasks)

- `InternalNamespace` acts as a facade over the `StorageInterface` for namespace file operations supporting file upload, retrieval, directory management, deletion, and moving files/folders safely across revisions and versions [core/src/main/java/io/kestra/core/storages/InternalNamespace.java:30-250]().

- Namespace file revisions are stored and handled with the help of `NamespaceFileMetadataStateStore` to track versions safely and enable worker-safe operations.

- Namespace files support directory abstractions, and operations can be recursive.

- Namespace file APIs:

  - `all()`: List all files in the namespace (optionally filtered by substring and directory inclusion).
  - `children()`: Retrieve children files of a directory path.
  - `putFile()`: Upload a single file.
  - `createDirectory()`: Create a directory placeholder.
  - `delete()`: Delete a file or directory recursively.
  - `move()`: Move or rename files or directories atomically.

### Tasks for Namespace Files Manipulation

Kestra provides built-in task plugins to programmatically interact with namespace files:

- **UploadFiles**: Uploads files into a namespace using glob patterns or explicit file map references. Supports destination folder and conflict strategies like OVERWRITE, SKIP, or ERROR [core/src/main/java/io/kestra/plugin/core/namespace/UploadFiles.java:30-190]().

- **DownloadFiles**: Downloads files from a namespace into the local working directory for use in execution [core/src/main/java/io/kestra/plugin/core/namespace/DownloadFiles.java:18-60]().

- **DeleteFiles**: Deletes files or folders from namespace storage [core/src/main/java/io/kestra/plugin/core/namespace/DeleteFiles.java:18-80]().

---

### Namespace File REST API (`NamespaceFileController`)

- Manages namespace file lifecycle through HTTP endpoints, handling content retrieval, file metadata, revisions, and directory listings.

Endpoints examples:

| Method | Endpoint                                          | Description                            |
|--------|--------------------------------------------------|------------------------------------|
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/files` | List all namespace files             |
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/files/search` | Search files by partial path      |
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/files/revisions` | Get file revisions for a path    |
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/files/directory` | List contents of a directory      |
| GET    | `/api/v1/{tenant}/namespaces/{namespace}/files?path={path}` | Get contents of a file               |

- Protects special or sensitive folders (e.g., `/_flows`) via path pattern matching, raising errors if accessed [webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceFileController.java:55-150]().

- Supports revision control and retrieval of previous file versions.

### Namespace File Usage Flow

```mermaid
sequenceDiagram
    participant Executor
    participant NS as InternalNamespace
    participant SI as StorageInterface

    Executor->>NS: all()
    NS->>SI: list files with metadata
    SI-->>NS: file list
    NS-->>Executor: List of NamespaceFile objects

    Executor->>NS: putFile(path, content)
    NS->>SI: put file content at namespace path
    NS->>MetadataStore: update versioned metadata
    SI-->>NS: Acknowledgement

    Executor->>NS: delete(path)
    NS->>SI: mark files as deleted, update metadata
    NS->>MetadataStore: record deletion revision
    SI-->>NS: Acknowledgement
```

Sources:  
[core/src/main/java/io/kestra/core/storages/InternalNamespace.java:30-250](),  
[core/src/main/java/io/kestra/plugin/core/namespace/UploadFiles.java:30-190](),  
[webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceFileController.java:47-180]().

## Storage Utilities and Common Tasks

Kestra includes utility services and common built-in tasks for manipulating storage objects more easily:

- **StorageService**: Provides utilities such as splitting large files by regex patterns, lines, or byte-size chunks without loading all content in memory [core/src/main/java/io/kestra/core/services/StorageService.java:28-67]().

- **Split**: Plugin task to split a file in storage into multiple pieces [core/src/main/java/io/kestra/plugin/core/storage/Split.java:15]().

- **Concat**: Concatenates multiple storage files into one [core/src/main/java/io/kestra/plugin/core/storage/Concat.java:18]().

- **PurgeCurrentExecutionFiles**: Cleans up all storage files generated by the current execution to reclaim space [core/src/main/java/io/kestra/plugin/core/storage/PurgeCurrentExecutionFiles.java:18]().

---

# Summary Table of Main Storage Classes and Components

| Name                 | Role/Function                                   | Description                                                                                                       |
|----------------------|------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| `StorageInterface`   | Base interface for internal storage            | Defines file-like methods scoped by tenant/namespace with retry support.                                           |
| `LocalStorage`       | Filesystem storage implementation               | Stores files under local paths with tenant isolation; enforces path normalization and security.                   |
| `InternalStorage`    | Tenant-scoped abstraction for task context      | Provides storage for the current execution tenant and enables simplified file access.                             |
| `InternalNamespace`  | Namespace-focused abstraction                    | Manages files/directories metadata, revisions, safe operations within a namespace.                                |
| `KVStore`            | Interface for KV operations                       | Supports key-value CRUD, metadata, TTL, and inheritance.                                                        |
| `InternalKVStore`    | Implementation of KVStore                         | Persists KV values and metadata as Ion files within namespace storage using StorageInterface.                     |
| `KVController`       | REST API for KV Store                             | Exposes HTTP endpoints for listing, getting, setting, and deleting KV pairs scoped by tenant and namespace.     |
| `NamespaceFileController` | REST API for Namespace Files                  | Manages namespace files including content, listing, revisions, and directory operations.                        |
| `UploadFiles`        | Task to upload files into namespace storage     | Supports glob patterns and file maps with configurable conflict resolution.                                      |
| `DownloadFiles`      | Task to download namespace files locally         | Retrieves files from namespace storage for execution usage.                                                     |
| `DeleteFiles`        | Task to delete namespace files                    | Deletes files/folders safely within a namespace.                                                                |

---

This page covers the core components, data flows, and integration points for Kestra's internal storage system, KV Store, and namespace file management. For details on API usage, plugin configurations, and advanced usage patterns, see the respective code and examples linked above.

Sources:  
[core/src/main/java/io/kestra/core/storages/StorageInterface.java:28-170](),  
[storage-local/src/main/java/io/kestra/storage/local/LocalStorage.java:39-158](),  
[core/src/main/java/io/kestra/core/storages/InternalNamespace.java:33-250](),  
[core/src/main/java/io/kestra/core/storages/kv/InternalKVStore.java:20-120](),  
[webserver/src/main/java/io/kestra/webserver/controllers/api/KVController.java:40-150](),  
[core/src/main/java/io/kestra/core/runners/pebble/functions/KvFunction.java:20-40](),  
[core/src/main/java/io/kestra/plugin/core/namespace/UploadFiles.java:30-190](),  
[webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceFileController.java:47-180](),  
[core/src/main/java/io/kestra/core/services/StorageService.java:28-67]()

---

# Page: Plugin System and Documentation Generation

# Plugin System and Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/main/java/io/kestra/cli/commands/plugins/PluginDocCommand.java](cli/src/main/java/io/kestra/cli/commands/plugins/PluginDocCommand.java)
- [cli/src/test/java/io/kestra/cli/commands/plugins/PluginDocCommandTest.java](cli/src/test/java/io/kestra/cli/commands/plugins/PluginDocCommandTest.java)
- [cli/src/test/java/io/kestra/cli/commands/plugins/PluginListCommandTest.java](cli/src/test/java/io/kestra/cli/commands/plugins/PluginListCommandTest.java)
- [core/src/main/java/io/kestra/core/docs/AbstractClassDocumentation.java](core/src/main/java/io/kestra/core/docs/AbstractClassDocumentation.java)
- [core/src/main/java/io/kestra/core/docs/ClassPluginDocumentation.java](core/src/main/java/io/kestra/core/docs/ClassPluginDocumentation.java)
- [core/src/main/java/io/kestra/core/docs/Document.java](core/src/main/java/io/kestra/core/docs/Document.java)
- [core/src/main/java/io/kestra/core/docs/DocumentationGenerator.java](core/src/main/java/io/kestra/core/docs/DocumentationGenerator.java)
- [core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java](core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java)
- [core/src/main/java/io/kestra/core/docs/JsonSchemaGenerator.java](core/src/main/java/io/kestra/core/docs/JsonSchemaGenerator.java)
- [core/src/main/java/io/kestra/core/docs/Plugin.java](core/src/main/java/io/kestra/core/docs/Plugin.java)
- [core/src/main/java/io/kestra/core/models/flows/Input.java](core/src/main/java/io/kestra/core/models/flows/Input.java)
- [core/src/main/java/io/kestra/core/models/flows/Type.java](core/src/main/java/io/kestra/core/models/flows/Type.java)
- [core/src/main/java/io/kestra/core/models/flows/input/IonInput.java](core/src/main/java/io/kestra/core/models/flows/input/IonInput.java)
- [core/src/main/java/io/kestra/core/models/tasks/Task.java](core/src/main/java/io/kestra/core/models/tasks/Task.java)
- [core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java](core/src/main/java/io/kestra/core/models/triggers/AbstractTrigger.java)
- [core/src/main/java/io/kestra/core/plugins/PluginScanner.java](core/src/main/java/io/kestra/core/plugins/PluginScanner.java)
- [core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java](core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java)
- [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java](core/src/main/java/io/kestra/core/runners/FlowInputOutput.java)
- [core/src/main/java/io/kestra/core/utils/SecretUtils.java](core/src/main/java/io/kestra/core/utils/SecretUtils.java)
- [core/src/main/resources/docs/index.peb](core/src/main/resources/docs/index.peb)
- [core/src/main/resources/docs/macro.peb](core/src/main/resources/docs/macro.peb)
- [core/src/main/resources/docs/task.peb](core/src/main/resources/docs/task.peb)
- [core/src/test/java/io/kestra/core/docs/ClassPluginDocumentationTest.java](core/src/test/java/io/kestra/core/docs/ClassPluginDocumentationTest.java)
- [core/src/test/java/io/kestra/core/docs/DocumentationGeneratorTest.java](core/src/test/java/io/kestra/core/docs/DocumentationGeneratorTest.java)
- [core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java](core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java)
- [core/src/test/java/io/kestra/core/docs/JsonSchemaGeneratorTest.java](core/src/test/java/io/kestra/core/docs/JsonSchemaGeneratorTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java](core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java)
- [core/src/test/java/io/kestra/core/runners/InputsTest.java](core/src/test/java/io/kestra/core/runners/InputsTest.java)
- [core/src/test/java/io/kestra/core/utils/SecretUtilsTest.java](core/src/test/java/io/kestra/core/utils/SecretUtilsTest.java)
- [core/src/test/java/io/kestra/core/validations/SecretFieldTask.java](core/src/test/java/io/kestra/core/validations/SecretFieldTask.java)
- [core/src/test/resources/flows/valids/inputs.yaml](core/src/test/resources/flows/valids/inputs.yaml)
- [model/src/main/java/io/kestra/core/models/annotations/PluginProperty.java](model/src/main/java/io/kestra/core/models/annotations/PluginProperty.java)
- [ui/src/components/flows/FlowRun.vue](ui/src/components/flows/FlowRun.vue)
- [ui/src/components/flows/TriggerFlow.vue](ui/src/components/flows/TriggerFlow.vue)
- [ui/src/components/inputs/InputsForm.vue](ui/src/components/inputs/InputsForm.vue)
- [ui/src/utils/inputs.ts](ui/src/utils/inputs.ts)
- [ui/tests/unit/utils/inputs.spec.ts](ui/tests/unit/utils/inputs.spec.ts)
- [webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java](webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java)
- [webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java](webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java)

</details>



The Kestra plugin system is a robust framework designed to extend the platform's capabilities by allowing the addition of new Tasks, Triggers, Conditions, and other components. It integrates a plugin discovery model, annotation processing, dynamic JSON Schema generation, documentation generation using Pebble templates, and a REST API controller exposing plugin metadata and documentation.

This page provides a deep technical overview of the plugin system including plugin discovery and registration, annotation processing with `PluginProcessor`, JSON Schema generation for plugin classes, automated documentation rendering, the PluginController REST API, and runtime behavior regarding plugin discovery, registration, and documentation.

---

## Plugin Discovery and Registration

Kestra discovers all plugins by scanning classpaths and external plugin directories using the `PluginScanner`. Plugins are defined as implementations of the `io.kestra.core.models.Plugin` interface and grouped in `RegisteredPlugin` instances.

### Plugin Model and Scanning

- **RegisteredPlugin**  
  Represents a collection of plugin components loaded together. It holds class metadata, class loader, manifest information, and the collections of identified plugin types (tasks, triggers, storages, etc.) within a plugin group [core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java:40-96]().  

- **PluginScanner**  
  Scans locations to discover plugins, supporting:
  1. Scanning the core JVM class loader to register a core plugin group.  
  2. Scanning external plugin directories with jars to create isolated `PluginClassLoader` instances.  
  3. Using `ServiceLoader` on these class loaders to find all `Plugin` implementations.  
  4. Categorizing discovered plugin classes by type (Task, AbstractTrigger, StorageInterface, TaskRunner, etc.).  
  5. Validating plugin presence by verifying at least one executable plugin class is found [core/src/main/java/io/kestra/core/plugins/PluginScanner.java:44-115]().  

The scanning process is parallelized across plugin directories for performance. Manifest information is read from plugin jars or defaults are created for core plugins.

### Plugin Loading Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        JAR["Plugin JAR Files / External Directory"]
        CORE["Kestra Core"]
    end

    subgraph "Code Entity Space"
        PS["PluginScanner.scan(Path)"]
        PCL["PluginClassLoader (isolated class loader)"]
        SL["ServiceLoader<Plugin>"]
        RP["RegisteredPlugin (group of plugin classes)"]
        PR["PluginRegistry (singleton)"]
    end

    JAR --> PS
    CORE --> PS
    PS --> PCL
    PCL --> SL
    SL --> RP
    RP --> PR
```

Sources: [core/src/main/java/io/kestra/core/plugins/PluginScanner.java:44-115](), [core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java:40-96]()

---

## Annotation Processor: `PluginProcessor`

During compilation, Kestra uses the `PluginProcessor` annotation processor to collect metadata about the plugin classes and generate documentation-related artifacts. The processor inspects classes annotated with `@Plugin` and their `@PluginProperty` annotations to extract structured metadata that feeds into JSON Schema generation and documentation.

This compile-time metadata extraction enables seamless later runtime introspection without resorting to heavy reflection at runtime, improving performance and correctness.

Sources: (not included in given file excerpts but part of Kestra's compilation process; mentioned for completeness)

---

## JSON Schema Generation

Kestra automatically generates JSON Schemas (Draft 7) for all plugin classes using the `JsonSchemaGenerator`. These schemas are used for:

- Validating runtime flow and task definitions against expected structures.
- Driving input forms in the UI.
- Generating plugin documentation.

### Implementation Details

- Uses the `victools/jsonschema-generator` library enhanced with custom modules:
  - `JacksonModule`: Honors Jackson annotations including polymorphism with `@JsonTypeInfo`, flattening, etc.
  - `JakartaValidationModule`: Translates bean validation annotations (`@NotNull`, `@Min`, `@Max`) into schema constraints.
  - `Swagger2Module`: Recognizes `@Schema` annotations for enrichments like descriptions and examples.

- Handles special Kestra data types:
  - `Property<T>`: Fields supporting Pebble templated default expressions are resolved correctly in schema.
  - Polymorphic subtypes are rendered using `anyOf` discriminator constructs, with `oneOf` replaced by `anyOf` for compatibility.
    
- Post-processing steps:
  - Removes `required` constraints on properties that have default values.
  - Excludes fields marked as edition-restricted (e.g., `@EeOnly`) in open-source builds.
  - Pulls documentation and example data from annotations and attached metadata.
  
- Configurable to generate schemas as single objects or arrays of objects (arrayOf).

### Key Methods and Flow

- `schemas(cls, arrayOf, allowedPluginTypes, withOutputs)` - main entry to generate JSON Schema for a class or array of class.
- `replaceOneOfWithAnyOf()` - converts all `oneOf` occurrences in schemas to `anyOf` for better UI handling.
- `pullDocumentationAndDefaultFromAnyOf()` and `removeRequiredOnPropsWithDefaults()` - enhance schema for default/GUIDANCE.
- Maintains instances of default classes to extract default values for annotations.

### Example JSON Schema Generation Diagram

```mermaid
graph LR
    PS["PluginScanner"]
    PR["PluginRegistry"]
    JSG["JsonSchemaGenerator"]
    SCH["JSON Schema Draft 7"]
    UI["UI Forms / Validation"]
    DOC["Markdown/HTML Documentation"]

    PS --> PR
    PR --> JSG
    JSG --> SCH
    SCH --> UI
    SCH --> DOC
```

Sources: [core/src/main/java/io/kestra/core/docs/JsonSchemaGenerator.java:73-160](), [core/src/test/java/io/kestra/core/docs/JsonSchemaGeneratorTest.java:55-148]()

---

## Documentation Generation

Plugin documentation is automatically generated from plugin class metadata, JSON Schema, and annotated examples through the `DocumentationGenerator`.

### Workflow

1. **Metadata Aggregation**  
   Using `ClassPluginDocumentation`, Kestra compiles the schema and additional metadata (icon, examples, guides) for each plugin class [core/src/test/java/io/kestra/core/docs/DocumentationGeneratorTest.java:45-72]().

2. **Pebble Templating**  
   Markdown documentation is rendered from Pebble templates located in `core/src/main/resources/docs/` such as `task.peb` and `macro.peb`.  
   Additional Pebble filters and functions are registered to help render JSON snippets, format text, and insert code blocks [core/src/main/java/io/kestra/core/docs/DocumentationGenerator.java:30-79]().

3. **Content Types**
   - **Index Pages**: Summaries of all classes grouped by plugin categories (tasks, triggers) for quick browsing.
   - **Detailed Class Docs**: Detailed per-plugin class pages including descriptions, property tables, examples, output fields, and metrics.
   - **Guides**: Static Markdown guides included in plugin JARs that elaborate on concepts like authentication or configuration.

4. **Output**  
   The generator produces Markdown documents suitable for rendering in the Kestra UI plugin documentation browser and for offline/manual inspection.

### Documentation Rendering Pipeline Diagram

```mermaid
graph LR
    AN["Java Plugin Class with Annotations"]
    CPD["ClassPluginDocumentation (metadata, schema)"]
    JSG["JsonSchemaGenerator (schema generator)"]
    DG["DocumentationGenerator (renders Pebble templates)"]
    DOC["Markdown Documentation"]
    UI["Frontend Plugin Docs Viewer"]

    AN --> CPD
    CPD --> DG
    JSG --> CPD
    DG --> DOC
    DOC --> UI
```

Sources: [core/src/main/java/io/kestra/core/docs/DocumentationGenerator.java:20-90](), [core/src/test/java/io/kestra/core/docs/DocumentationGeneratorTest.java:40-150](), [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java:210-239]()

---

## PluginController REST API

The `PluginController` REST API exposes plugin metadata, schema, and documentation for frontend consumption and tooling.

### Key Endpoints

| Endpoint                         | Method | Description                                                                                          |
|---------------------------------|--------|--------------------------------------------------------------------------------------------------|
| `/api/v1/plugins/`               | GET    | Lists all registered plugins with metadata (title, group, tasks, triggers, guides)               |
| `/api/v1/plugins/icons`          | GET    | Returns a map of plugin class names to their base64-encoded icons & metadata                      |
| `/api/v1/plugins/{cls}`          | GET    | Returns Markdown documentation and JSON Schema details for a specific plugin class                |
| `/api/v1/plugins/schemas/{type}` | GET    | Returns JSON Schema for a given generic type (e.g. FLOW, TASK)                                   |
| `/api/v1/plugins/inputs/{type}`  | GET    | Returns input type documentation and associated JSON Schema for an input plugin type             |

### Caching and ETags

Plugin schemas are cached in memory by `JsonSchemaCache` and returned with ETag headers combining the version and plugin hash, enabling frontend clients to cache and conditionally request updates.

This caching avoids expensive reflection and schema generation on each request. The effect is seamless schema validation and documentation for users without degrading server responsiveness.

### PluginController Flow Diagram

```mermaid
graph TD
    Client["Frontend UI / API Client"]
    PC["PluginController"]
    PR["PluginRegistry"]
    JSG["JsonSchemaGenerator"]
    JSC["JsonSchemaCache"]
    DG["DocumentationGenerator"]
    DOC["Markdown Docs + JSON Schemas"]
    ICONS["Icons (base64)"]

    Client -->|request plugins| PC
    PC --> PR
    PC --> JSC
    JSC --> JSG
    PC --> DG
    PC --> ICONS
    PC --> Client
```

Sources: [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java:60-164](), [webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java:35-184]()

---

## Plugin Runtime Discovery, Registration, and Documentation Flow

At runtime, Kestra initializes by scanning all plugin locations via the `PluginScanner`. Discovered plugins are consolidated in the `PluginRegistry`. The registry holds all the `RegisteredPlugin` instances with their loaded classes.

The server starts the `PluginController` exposing plugin metadata and schema APIs. When the frontend requests plugin lists, schemas, or documentation, these are delivered efficiently via cached JSON Schemas generated by `JsonSchemaGenerator`, and Markdown rendered by `DocumentationGenerator`.

### Plugin System Runtime Flow Diagram

```mermaid
graph TD
    Startup["Kestra Server Startup"]
    PS["PluginScanner scans classpath & plugin dirs"]
    RP["RegisteredPlugin instances created"]
    PR["PluginRegistry registered with plugins"]
    PC["PluginController REST API active"]
    Client["Frontend UI consumers"]

    Startup --> PS
    PS --> RP
    RP --> PR
    PR --> PC
    Client --> PC
```

Sources: [core/src/main/java/io/kestra/core/plugins/PluginScanner.java:44-115](), [core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java:40-96](), [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java:30-164]()

---

## Summary of Key Components

| Component | Role / Responsibility |
|-------------|------------------------|
| `PluginScanner` | Discovers all plugin class implementations on classpath/external jars. |
| `RegisteredPlugin` | Holds the loaded plugin metadata, classes, manifest, and components. |
| `PluginProcessor` | Compile-time annotation processor extracting metadata for plugins. |
| `JsonSchemaGenerator` | Builds JSON schema for plugin classes using victools/jsonschema with custom logic. |
| `DocumentationGenerator` | Converts class metadata and JSON schema into Markdown documentation via Pebble. |
| `PluginController` | REST API serving plugin metadata, icons, JSON Schemas, and rendered docs to UI. |
| `JsonSchemaCache` | Caches generated JSON schemas for performance and consistent ETag generation. |

---

This plugin system enables Kestra to be extensible, allowing seamless addition of new capabilities while maintaining strong validation and clear documentation for all plugins, both built-in and external.

---

# References and Sources

- [core/src/main/java/io/kestra/core/plugins/PluginScanner.java:44-115]()
- [core/src/main/java/io/kestra/core/plugins/RegisteredPlugin.java:40-96]()
- [core/src/main/java/io/kestra/core/docs/JsonSchemaGenerator.java:73-160]()
- [core/src/test/java/io/kestra/core/docs/JsonSchemaGeneratorTest.java:55-148]()
- [core/src/main/java/io/kestra/core/docs/DocumentationGenerator.java:20-90]()
- [core/src/test/java/io/kestra/core/docs/DocumentationGeneratorTest.java:40-150]()
- [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java:30-164]()
- [webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java:35-184]()

---

# Page: Script Tasks and Task Runners

# Script Tasks and Task Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [core/src/main/java/io/kestra/core/models/executions/metrics/Counter.java](core/src/main/java/io/kestra/core/models/executions/metrics/Counter.java)
- [core/src/main/java/io/kestra/core/models/executions/metrics/Gauge.java](core/src/main/java/io/kestra/core/models/executions/metrics/Gauge.java)
- [core/src/main/java/io/kestra/core/models/executions/metrics/Timer.java](core/src/main/java/io/kestra/core/models/executions/metrics/Timer.java)
- [core/src/main/java/io/kestra/core/models/tasks/FileExistComportment.java](core/src/main/java/io/kestra/core/models/tasks/FileExistComportment.java)
- [core/src/main/java/io/kestra/core/models/tasks/NamespaceFiles.java](core/src/main/java/io/kestra/core/models/tasks/NamespaceFiles.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/AbstractLogConsumer.java](core/src/main/java/io/kestra/core/models/tasks/runners/AbstractLogConsumer.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/DefaultLogConsumer.java](core/src/main/java/io/kestra/core/models/tasks/runners/DefaultLogConsumer.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java](core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/RemoteRunnerInterface.java](core/src/main/java/io/kestra/core/models/tasks/runners/RemoteRunnerInterface.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java](core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/TaskCommands.java](core/src/main/java/io/kestra/core/models/tasks/runners/TaskCommands.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/TaskLogLineMatcher.java](core/src/main/java/io/kestra/core/models/tasks/runners/TaskLogLineMatcher.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/TaskRunner.java](core/src/main/java/io/kestra/core/models/tasks/runners/TaskRunner.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/otlp/OtlpRecord.java](core/src/main/java/io/kestra/core/models/tasks/runners/otlp/OtlpRecord.java)
- [core/src/main/java/io/kestra/core/runners/LocalWorkingDir.java](core/src/main/java/io/kestra/core/runners/LocalWorkingDir.java)
- [core/src/main/java/io/kestra/core/runners/WorkingDir.java](core/src/main/java/io/kestra/core/runners/WorkingDir.java)
- [core/src/main/java/io/kestra/core/storages/InternalStorage.java](core/src/main/java/io/kestra/core/storages/InternalStorage.java)
- [core/src/main/java/io/kestra/core/storages/Storage.java](core/src/main/java/io/kestra/core/storages/Storage.java)
- [core/src/main/java/io/kestra/core/utils/NamespaceFilesUtils.java](core/src/main/java/io/kestra/core/utils/NamespaceFilesUtils.java)
- [core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java](core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java)
- [core/src/main/java/io/kestra/plugin/core/runner/Process.java](core/src/main/java/io/kestra/plugin/core/runner/Process.java)
- [core/src/test/java/io/kestra/core/models/executions/AbstractMetricEntryTest.java](core/src/test/java/io/kestra/core/models/executions/AbstractMetricEntryTest.java)
- [core/src/test/java/io/kestra/core/models/tasks/runners/DefaultLogConsumerTest.java](core/src/test/java/io/kestra/core/models/tasks/runners/DefaultLogConsumerTest.java)
- [core/src/test/java/io/kestra/core/models/tasks/runners/ScriptServiceTest.java](core/src/test/java/io/kestra/core/models/tasks/runners/ScriptServiceTest.java)
- [core/src/test/java/io/kestra/core/models/tasks/runners/TaskLogLineMatcherTest.java](core/src/test/java/io/kestra/core/models/tasks/runners/TaskLogLineMatcherTest.java)
- [core/src/test/java/io/kestra/core/models/tasks/runners/TaskRunnerTest.java](core/src/test/java/io/kestra/core/models/tasks/runners/TaskRunnerTest.java)
- [core/src/test/java/io/kestra/core/runners/LocalWorkingDirTest.java](core/src/test/java/io/kestra/core/runners/LocalWorkingDirTest.java)
- [core/src/test/java/io/kestra/core/runners/TestWorkingDir.java](core/src/test/java/io/kestra/core/runners/TestWorkingDir.java)
- [core/src/test/java/io/kestra/core/tasks/test/NullOutputTask.java](core/src/test/java/io/kestra/core/tasks/test/NullOutputTask.java)
- [core/src/test/java/io/kestra/core/utils/NamespaceFilesUtilsTest.java](core/src/test/java/io/kestra/core/utils/NamespaceFilesUtilsTest.java)
- [core/src/test/resources/flows/valids/null-output.yaml](core/src/test/resources/flows/valids/null-output.yaml)
- [core/src/test/resources/flows/valids/working-directory-namespace-files-with-namespaces.yaml](core/src/test/resources/flows/valids/working-directory-namespace-files-with-namespaces.yaml)
- [core/src/test/resources/tasks/otlp/kotlp.ndjson](core/src/test/resources/tasks/otlp/kotlp.ndjson)
- [script/build.gradle](script/build.gradle)
- [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java](script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/DockerOptions.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/DockerOptions.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/RunnerType.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/RunnerType.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/ScriptOutput.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/ScriptOutput.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/ScriptOutputFormat.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/models/ScriptOutputFormat.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java)
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/KotlpUtils.java](script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/KotlpUtils.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Cpu.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/Cpu.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Credentials.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/Credentials.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/DeviceRequest.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/DeviceRequest.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/DockerService.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/DockerService.java)
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Memory.java](script/src/main/java/io/kestra/plugin/scripts/runner/docker/Memory.java)
- [script/src/test/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapperOutputFilesTest.java](script/src/test/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapperOutputFilesTest.java)
- [script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerErrorHandlingTest.java](script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerErrorHandlingTest.java)
- [script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerServiceTest.java](script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerServiceTest.java)
- [script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerTest.java](script/src/test/java/io/kestra/plugin/scripts/runner/docker/DockerTest.java)
- [script/src/test/java/io/kestra/plugin/scripts/runners/LogConsumerTest.java](script/src/test/java/io/kestra/plugin/scripts/runners/LogConsumerTest.java)
- [tests/src/main/java/io/kestra/core/models/tasks/runners/AbstractTaskRunnerTest.java](tests/src/main/java/io/kestra/core/models/tasks/runners/AbstractTaskRunnerTest.java)

</details>



This page documents the Kestra script execution framework, which provides a unified abstraction for running scripts (Python, Node.js, Shell, etc.) across different environments. The framework decouples the script logic from the execution environment using **Task Runners**.

## Core Architecture

The script framework is built around a delegation pattern. A script task defines *what* to run, while a `TaskRunner` defines *where* and *how* to run it.

### The Execution Flow

1.  **Task Initialization**: A script task (extending `AbstractExecScript`) initializes a `CommandsWrapper` [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java:156-169]().
2.  **Environment Preparation**: `CommandsWrapper` handles the injection of `NamespaceFiles`, `inputFiles`, and environment variables into the working directory [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:152-158]().
3.  **Command Rendering**: Commands are rendered using Pebble and processed by `ScriptService` to resolve internal storage URIs (`kestra:///`) [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:53-73]().
4.  **Runner Delegation**: The `TaskRunner` implementation (e.g., `Docker` or `Process`) receives the prepared `TaskCommands` and executes them [core/src/main/java/io/kestra/core/models/tasks/runners/TaskRunner.java:42-76]().
5.  **Output Capture**: `LogConsumer` captures `stdout` and `stderr`, parsing specific patterns for dynamic outputs and metrics [core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java:114-140]().

### Key Components Diagram

This diagram maps the natural language concepts of "Script Execution" to the specific classes in the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AES["AbstractExecScript<br><sup>script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java</sup>"]
        CW["CommandsWrapper<br><sup>script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java</sup>"]
        TR["TaskRunner & TaskRunnerResult<br><sup>core/src/main/java/io/kestra/core/models/tasks/runners/TaskRunner.java</sup>"]
        SS["ScriptService<br><sup>core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java</sup>"]
        NFU["NamespaceFilesUtils<br><sup>io.kestra.core.utils.NamespaceFilesUtils</sup>"]
        PUS["PluginUtilsService<br><sup>core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java</sup>"]
        
        subgraph "Implementations"
            DTR["Docker<br><sup>script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java</sup>"]
            PTR["Process<br><sup>core/src/main/java/io/kestra/plugin/core/runner/Process.java</sup>"]
        end
    end

    AES -->|creates| CW
    CW -->|loads files| NFU
    CW -->|calls run()| TR
    TR -->|implemented by| DTR
    TR -->|implemented by| PTR
    CW -.->|uses utils| SS
    TR -.->|uses utils| PUS
```

Sources: [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java:156-169](), [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:151-179](), [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:35-100](), [core/src/main/java/io/kestra/core/models/tasks/runners/TaskRunner.java:42-76]()

---

## CommandsWrapper and ScriptService

### CommandsWrapper

`CommandsWrapper` implements `TaskCommands` and is the primary orchestrator of script executions:

- **Working Directory Management**: Holds the working directory and optionally an output directory.
- **Input and Namespace Files Injection**: Loads the files to the working directory before running the commands [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:152-158]().
- **Environment Variable Management**: Merges environment variables and additional variables for rendering commands.
- **Command Rendering**: Renders commands, interpreters, and beforeCommands, combining them using `ScriptService.scriptCommands()` according to the target OS [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:187-207]().
- **Execution Delegation**: Delegates execution to the configured `TaskRunner`.
- **Output Collection**: Gathers exit code, standard output, error output, and extracted result outputs after execution [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:198-210]().

### CommandsWrapper.run() Data Flow

```mermaid
sequenceDiagram
    participant CW as CommandsWrapper
    participant NFU as NamespaceFilesUtils
    participant FS as FilesService
    participant TR as TaskRunner
    participant S as Script Container/Process
    participant PUS as PluginUtilsService

    CW->>NFU: loadNamespaceFiles()
    CW->>FS: inputFiles()
    CW->>PUS: replaceInternalStorage in commands
    CW->>TR: run() with rendered commands & env
    TR->>S: start script process/container
    S-->>TR: stdout & stderr streams
    TR->>CW: TaskRunnerResult (exit code, logs)
    CW->>FS: uploadOutputFiles()
    CW-->>RunContext: returns ScriptOutput with outputs & file URIs
```

### ScriptService Utilities

`ScriptService` provides reusable static utilities:

- **replaceInternalStorage**: Replaces internal storage URIs (e.g. `kestra:///...`) in commands with local file paths, downloading files transparently [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:53-73]().
- **uploadOutputFiles**: Uploads files from the output directory after execution to the internal storage [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:130-151]().
- **scriptCommands**: Produces the final list of commands combining interpreter, beforeCommands, and commands suitable for the target OS [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:162-186]().
- **Standard Variables**: Defines important variable and environment variable names for script context like `workingDir`, `outputDir`, `WORKING_DIR`, and `OUTPUT_DIR`.

Sources: [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:34-211](), [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java:35-148]()

---

## Task Runners

### General Concept

Task Runners encapsulate the environment and method of script execution. The script task defines the logic, but the task runner determines execution specifics such as running inside a container or locally.

### Docker Task Runner

- Runs scripts inside a Docker container using the `docker-java` client.
- Supports configuring container image, CPU, memory, pull policies, volume mounts, environment variables, and private registry credentials.
- Manages container lifecycle including create, start, logs streaming, waiting, and clean-up.
- Provides environment variables for paths and supports input/output file handling inside the container [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java:150-178]().
- Allows controlling container deletion after run and supports restart/resume behavior.

### Process Task Runner

- Runs commands as a local subprocess on the worker node using Java `ProcessBuilder`.
- Supports platform-agnostic execution on Windows, MacOS, Linux.
- Captures output streams with dedicated log consumers.
- Safely kills descendant processes on interruption [core/src/main/java/io/kestra/plugin/core/runner/Process.java:100-190]().

### Runner Selection Logic

- Each script task extends `AbstractExecScript`, which exposes a `taskRunner` property.
- If `taskRunner` is not explicitly set, it defaults to the Docker runner with pull policy `IF_NOT_PRESENT`.
- This abstraction allows adding new runners easily without changing task logic [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java:50-58]().

Sources: [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java:150-180](), [core/src/main/java/io/kestra/plugin/core/runner/Process.java:111-185](), [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java:50-58]()

---

## File Injection and Output Handling

### Namespace Files Injection

- The script framework supports injecting files declared at the namespace level into the script working directory.
- `NamespaceFilesUtils.loadNamespaceFiles()` efficiently downloads matching files in parallel from Kestra's internal storage.
- Supports inclusion and exclusion patterns to control which namespace files are added [core/src/main/java/io/kestra/core/utils/NamespaceFilesUtils.java:51-85]().

### Input Files Injection

- `FilesService.inputFiles()` handles user-provided input files.
- Supports both raw content strings and external file URIs resolved and downloaded.
- Ensures files are available in the working directory before script execution.

### Output Capture Mechanisms

- **File-based**: Files written to an output directory (accessed via the `{{outputDir}}` Pebble variable or `OUTPUT_DIR` environment variable) or explicitly declared `outputFiles` are uploaded back to internal storage after the script ends [core/src/main/java/io/kestra/core/runners/FilesService.java]().

- **Log-based**: Script standard output and error streams are continuously parsed by `PluginUtilsService.parseOut()` to extract structured outputs, metrics, or logs encoded using a defined syntax (e.g., `::{"outputs":{...}}::`) [core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java:114-140]().
    - This approach allows scripts to dynamically emit output variables, metrics, and log levels directly in logs.
    - `LogConsumer` implementations inside the runners consume and parse log lines in real-time [script/src/test/java/io/kestra/plugin/scripts/runners/LogConsumerTest.java:50-140]().

```mermaid
sequenceDiagram
    participant Worker as W
    participant CommandsWrapper as CW
    participant TaskRunner as TR
    participant ScriptProcess as S
    participant PluginUtilsService as PUS
    participant FilesService as FS

    W->>CW: run()
    CW->>NamespaceFilesUtils: loadNamespaceFiles()
    CW->>FilesService: inputFiles()
    CW->>TR: run(rendered commands + env)
    TR->>S: start process/container
    S-->>TR: stdout/stderr stream
    TR->>PUS: parseOut() collect outputs from logs
    TR->>CW: TaskRunnerResult(exit code, logConsumer)
    CW->>FS: uploadOutputFiles()
    CW-->>W: ScriptOutput(outputs, URIs)
```

Sources: [core/src/main/java/io/kestra/core/utils/NamespaceFilesUtils.java:20-85](), [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java:150-210](), [core/src/main/java/io/kestra/core/runners/FilesService.java](), [core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java:114-140]()

---

## WorkingDirectory Task

The `WorkingDirectory` task provides a powerful mechanism to run multiple tasks sequentially on the same worker filesystem, sharing the same physical directory.

- **Implementation**: `WorkingDirectory.java` [core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java:44]().

- **Persistence Across Child Tasks**: Files created by one child task persist and can be accessed by subsequent tasks inside the same `WorkingDirectory` block. This avoids explicitly passing outputs and inputs between tasks.

- **Supports InputFiles, OutputFiles, and NamespaceFiles**: These interfaces allow the injection and management of files to/from the single working folder shared by all child tasks.

- **Caching Support**: Supports caching of directory patterns (e.g., `node_modules/**`) with a TTL mechanism, which speeds up repeated executions by reusing previously cached content [core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java:163-166]().

- **Typical usage** includes cloning repositories, installing dependencies once, and running multiple scripts or commands using the same context.

Sources: [core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java:36-176]()

---

# Summary

Kestra's script execution framework abstracts scripting tasks from their execution environments through the unified `TaskRunner` interface. The key components `AbstractExecScript`, `CommandsWrapper`, and `ScriptService` together manage command rendering, environment/setup injection, and final execution. Task runners like `Docker` and `Process` implement the execution details for containerized and local runs respectively.

The system also handles dynamic injection of namespace and input files, and robust handling of outputs through file uploads and log parsing. The `WorkingDirectory` task further extends this model by offering a stateful directory context shared across sequential tasks.

This modular design allows Kestra to flexibly run scripts in containerized or local environments, with rich input/output management and detailed log-driven output extraction.

---

This concludes the "Script Tasks and Task Runners" documentation for Kestra.

Sources:  
- [script/src/main/java/io/kestra/plugin/scripts/exec/AbstractExecScript.java]  
- [script/src/main/java/io/kestra/plugin/scripts/exec/scripts/runners/CommandsWrapper.java]  
- [core/src/main/java/io/kestra/core/models/tasks/runners/ScriptService.java]  
- [core/src/main/java/io/kestra/core/models/tasks/runners/PluginUtilsService.java]  
- [script/src/main/java/io/kestra/plugin/scripts/runner/docker/Docker.java]  
- [core/src/main/java/io/kestra/plugin/core/runner/Process.java]  
- [core/src/main/java/io/kestra/core/utils/NamespaceFilesUtils.java]  
- [core/src/main/java/io/kestra/core/runners/FilesService.java]  
- [core/src/main/java/io/kestra/plugin/core/flow/WorkingDirectory.java]

---

# Page: Indexer and Log/Metric Pipeline

# Indexer and Log/Metric Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java](core/src/main/java/io/kestra/core/exceptions/FlowNotFoundException.java)
- [core/src/main/java/io/kestra/core/models/executions/LogEntry.java](core/src/main/java/io/kestra/core/models/executions/LogEntry.java)
- [core/src/main/java/io/kestra/core/models/namespaces/Namespace.java](core/src/main/java/io/kestra/core/models/namespaces/Namespace.java)
- [core/src/main/java/io/kestra/core/models/tasks/RunnableTaskException.java](core/src/main/java/io/kestra/core/models/tasks/RunnableTaskException.java)
- [core/src/main/java/io/kestra/core/models/tasks/runners/TaskException.java](core/src/main/java/io/kestra/core/models/tasks/runners/TaskException.java)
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
- [core/src/main/java/io/kestra/core/scheduler/events/SetDisableTrigger.java](core/src/main/java/io/kestra/core/scheduler/events/SetDisableTrigger.java)
- [core/src/main/java/io/kestra/core/serializers/FileSerde.java](core/src/main/java/io/kestra/core/serializers/FileSerde.java)
- [core/src/main/java/io/kestra/core/serializers/JacksonMapper.java](core/src/main/java/io/kestra/core/serializers/JacksonMapper.java)
- [core/src/main/java/io/kestra/core/serializers/ion/IonFactory.java](core/src/main/java/io/kestra/core/serializers/ion/IonFactory.java)
- [core/src/main/java/io/kestra/core/serializers/ion/IonGenerator.java](core/src/main/java/io/kestra/core/serializers/ion/IonGenerator.java)
- [core/src/main/java/io/kestra/core/serializers/ion/IonModule.java](core/src/main/java/io/kestra/core/serializers/ion/IonModule.java)
- [core/src/main/java/io/kestra/core/serializers/ion/IonParser.java](core/src/main/java/io/kestra/core/serializers/ion/IonParser.java)
- [core/src/main/java/io/kestra/core/server/ServiceStateChangeEvent.java](core/src/main/java/io/kestra/core/server/ServiceStateChangeEvent.java)
- [core/src/main/java/io/kestra/core/services/AsyncOperationWaiter.java](core/src/main/java/io/kestra/core/services/AsyncOperationWaiter.java)
- [core/src/main/java/io/kestra/core/utils/Logs.java](core/src/main/java/io/kestra/core/utils/Logs.java)
- [core/src/main/resources/logback/base.xml](core/src/main/resources/logback/base.xml)
- [core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java](core/src/test/java/io/kestra/core/runners/DisplayExpressionRendererTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerLabelsTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java](core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java)
- [core/src/test/java/io/kestra/core/runners/RunContextTest.java](core/src/test/java/io/kestra/core/runners/RunContextTest.java)
- [core/src/test/java/io/kestra/core/runners/RunVariablesTest.java](core/src/test/java/io/kestra/core/runners/RunVariablesTest.java)
- [core/src/test/java/io/kestra/core/runners/RunnableTaskExceptionTest.java](core/src/test/java/io/kestra/core/runners/RunnableTaskExceptionTest.java)
- [core/src/test/java/io/kestra/core/runners/test/TaskThatFail.java](core/src/test/java/io/kestra/core/runners/test/TaskThatFail.java)
- [core/src/test/java/io/kestra/core/serializers/FileSerdeTest.java](core/src/test/java/io/kestra/core/serializers/FileSerdeTest.java)
- [core/src/test/java/io/kestra/core/utils/LogsTest.java](core/src/test/java/io/kestra/core/utils/LogsTest.java)
- [core/src/test/resources/flows/valids/exception-with-output.yaml](core/src/test/resources/flows/valids/exception-with-output.yaml)
- [executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java](executor/src/test/java/io/kestra/executor/handler/ExecutionEventMessageHandlerSubflowLogTest.java)
- [repository-memory/src/main/java/io/kestra/runner/memory/DatasourceProvider.java](repository-memory/src/main/java/io/kestra/runner/memory/DatasourceProvider.java)
- [ui/packages/slot-contracts/src/topology-details.ts](ui/packages/slot-contracts/src/topology-details.ts)
- [ui/src/components/triggers/TriggerEnableDialog.vue](ui/src/components/triggers/TriggerEnableDialog.vue)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/BlueprintController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/BlueprintController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/LogController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/LogController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/MetricController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/MetricController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceSecretController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/NamespaceSecretController.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/TriggerController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/TriggerController.java)
- [webserver/src/main/java/io/kestra/webserver/services/TriggerStateService.java](webserver/src/main/java/io/kestra/webserver/services/TriggerStateService.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/BlueprintControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/BlueprintControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/ExpressionControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/LogControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/LogControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/NamespaceControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/NamespaceControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/TriggerControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/TriggerControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/AsyncOperationWaiterTest.java](webserver/src/test/java/io/kestra/webserver/services/AsyncOperationWaiterTest.java)

</details>



This page details the Kestra logging and metric collection system. It covers the `DefaultIndexer` service responsible for batch-indexing queue messages into persistent log and metric repositories, the data models for `LogEntry` and `MetricEntry`, the `RunContextLogger` for task-level logging, and the complete flow of logs from task execution through the queue to persistent storage and the REST API.

---

## Log and Metric Models

Kestra defines specific data models for logs and metrics to ensure consistent storage and retrieval.

### LogEntry

The `LogEntry` class encapsulates a single log event generated during an execution. Each log includes rich metadata that allows contextualization within Kestra's tenancy, flow, and execution structure.

#### Key Properties
- **Identification**: `tenantId`, `namespace`, `flowId` (flow-level context).
- **Task Execution**: Optional `taskId`, `executionId`, `taskRunId`, `attemptNumber`.
- **Trigger ID**: Optional `triggerId` if the log is trigger-related.
- **Event Details**: `timestamp` at the event's occurrence, log `level` (e.g. TRACE, INFO, ERROR), thread name, and the actual text `message`.
- **Execution Kind**: Denotes if the log belongs to flow or task execution.

#### Common Factory Methods
- `of(Execution)`: Creates a LogEntry scoped to the entire execution.
- `of(TaskRun, ExecutionKind)`: For logs originating from a specific task run.
- `of(FlowId, AbstractTrigger)`: For trigger-related logs.

#### Utilities
- Pretty-printing with `toPrettyString()`.
- Map conversion for storage or API serialization.

```java
@Builder(toBuilder = true)
public class LogEntry {
  String tenantId;
  String namespace;
  String flowId;
  String taskId;
  String executionId;
  String taskRunId;
  Integer attemptNumber;
  String triggerId;
  Instant timestamp;
  Level level;
  String thread;
  String message;
  ExecutionKind executionKind;
  String progress; // Optional plugin-defined step
}
```

Sources:
- [core/src/main/java/io/kestra/core/models/executions/LogEntry.java:29-198]()

### MetricEntry

Represents a single metric event emitted during execution.

#### Key Properties
- `tenantId`, `namespace`, `flowId`: Context of the metric.
- `taskId`, `executionId`, `taskRunId`: Optional identifiers for task-related metrics.
- `timestamp`: Metric recording time.
- `name`: Metric's name.
- `value`: Numerical value.
- `tags`: Key-value pairs for metric labeling.

Sources:
- [core/src/main/java/io/kestra/core/models/executions/MetricEntry.java:27-27]()

---

## RunContextLogger for Task-Level Logging

`RunContextLogger` is a pivotal component for task-level log capturing within Kestra. It acts as a contextual logger that ensures every log carries consistent, rich metadata about its execution context, enabling efficient filtering and retrieval downstream.

### Responsibilities

- **Contextual Metadata Attachment**: Associates each log line with tenant, flow, execution, task, and attempt identifiers.
- **Secret Masking**: Masks sensitive secrets (registered via `usedSecret()`) inside log messages to prevent secret leaks.
- **Log Message Splitting**: Handles oversized log messages by splitting them into chunks below a configured max size.
- **Exception Stacktrace Logging**: Captures throwable stack traces and logs causal chains separately.
- **Log Emission**: Uses a `LogEntryEmitter` interface to asynchronously dispatch logs to Kestra's internal queue system.
- **Optional File Logging**: Can write logs to a file on local disk for debugging purposes.
- **Integration with SLF4J/Logback**: Implements `Supplier<Logger>` and dynamically constructs a dedicated logger instance with a custom appender.

### Core Class Structure

```mermaid
classDiagram
    class RunContextLogger {
        -String loggerName
        -Logger logger
        -LogEntryEmitter logEmitter
        -LogEntry logEntry
        -Level loglevel
        -List~String~ useSecrets
        -boolean logToFile
        +RunContextLogger(LogEntryEmitter, LogEntry, Level, boolean)
        +logger(): Logger
        +usedSecret(String)
        +emitLog(LogEntry)
        +emitLogs(List~LogEntry~)
        -initializeLogger(): Logger
        -baseLoggerName(LogEntry): String
        -logEntry(ILoggingEvent, String, Level, LogEntry): List~LogEntry~
        -logEntries(ILoggingEvent, LogEntry): List~LogEntry~
        -throwable(ILoggingEvent): Throwable
    }

    class LogEntryEmitter {
        <<interface>>
        +emits(LogEntry)
        +emits(List~LogEntry~)
    }

    class DefaultLogEntryEmitter {
        +emits(LogEntry)
        +emits(List~LogEntry~)
    }

    class LogEntry {
        +String tenantId
        +String namespace
        +String flowId
        +String taskId
        +String executionId
        +String taskRunId
        +Instant timestamp
        +Level level
        +String message
    }

    class ILoggingEvent {
        <<interface>>
        +String getFormattedMessage()
        +Level getLevel()
        +Instant getInstant()
        +String getThreadName()
        +IThrowableProxy getThrowableProxy()
    }

    class AppenderBase {
        <<abstract>>
        +doAppend(ILoggingEvent)
    }

    class RunContextLoggerAppender {
        -RunContextLogger runContextLogger
        -PatternLayout patternLayout
        +doAppend(ILoggingEvent)
        -formatAndEmit(ILoggingEvent)
    }

    RunContextLogger "1" *-- "1" LogEntryEmitter : "uses"
    RunContextLogger "1" *-- "1" LogEntry : "base context"
    RunContextLogger "1" *-- "1" Logger : "manages"
    RunContextLoggerAppender "1" -- "1" RunContextLogger : "delegates to"
    AppenderBase <|-- RunContextLoggerAppender
    Logger "1" *-- "1" RunContextLoggerAppender : "attaches"
    ILoggingEvent <.. RunContextLoggerAppender : "processes"
    LogEntryEmitter <|.. DefaultLogEntryEmitter
```

### Logging Lifecycle

1. A `RunContextLogger` is created with a base `LogEntry` that contains context for the execution or task.
2. The logger lazily initializes a Logback `Logger` instance with a custom appender (`RunContextLoggerAppender`).
3. When log methods are called (e.g., info, warn), the appender constructs one or more `LogEntry` objects for the message and optional throwable.
4. These `LogEntry`s are passed to the `LogEntryEmitter` which pushes them to the queue.
5. If configured, the logs are also appended to a local file for troubleshooting.

The logger supports masking registered secrets to hide sensitive values in all emitted logs.

Sources:
- [core/src/main/java/io/kestra/core/runners/RunContextLogger.java:33-551]()
- [core/src/test/java/io/kestra/core/runners/RunContextLoggerTest.java:42-176]()

---

## Log and Metric Pipeline Architecture

The Kestra log and metric pipeline is designed for asynchronous collection, batch indexing, and efficient querying of execution data.

```mermaid
graph TD
    subgraph "Task Execution Environment"
        A[Task / Trigger Execution] --> B[RunContextLogger]
        B --> C[LogEntryEmitter]
        B --> D[MetricEntryEmitter]
    end

    subgraph "Kestra Queue System"
        C --> QL[Log Queue]
        D --> QM[Metric Queue]
    end

    subgraph "Kestra Backend Services"
        QL --> I[DefaultIndexer]
        QM --> I
        I --> LR[LogRepositoryInterface]
        I --> MR[MetricRepositoryInterface]
    end

    subgraph "Kestra API and UI"
        LR --> LC[LogController]
        MR --> MC[MetricController]
        LC --> UI_Logs[UI: Log Viewer]
        MC --> UI_Metrics[UI: Metric Viewer]
        LC --> SSE[SSE Endpoint: /follow]
        SSE --> UI_Realtime[UI: Real-time Logs]
    end
```

### Key Components

- **RunContextLogger**: Tasks emit logs and metrics via this contextual logger.
- **LogEntryEmitter/MetricEntryEmitter**: Send log/metric entries asynchronously onto internal Kestra queues (`logQueue` and `metricQueue`), decoupling generation from storage.
- **DefaultIndexer**: Batched consumer of the queues, responsible for persisting logs and metrics into durable stores through repository interfaces.
- **Repositories**: Interfaces like `LogRepositoryInterface` and `MetricRepositoryInterface` abstract storage persistence (JDBC, Elasticsearch, etc.).
- **REST API Controllers**: `LogController` and `MetricController` expose HTTP endpoints to query logs and metrics.
- **Real-time Streaming**: Server-Sent Events (SSE) endpoint in `LogController` enable live log streaming to clients.

### Logback Configuration

Kestra's internal logging uses Logback configured in `logback/base.xml`. The `flow` logger is set to OFF by default, as task-level logs are instead captured by `RunContextLogger` and routed into the queue system for asynchronous processing.

Sources:
- [core/src/main/java/io/kestra/core/runners/RunContextLogger.java]()
- [core/src/main/java/io/kestra/core/runners/LogEntryEmitter.java]()
- [core/src/main/java/io/kestra/core/runners/DefaultLogEntryEmitter.java]()
- [worker/src/main/java/io/kestra/worker/WorkerLogEntryEmitter.java]()
- [core/src/main/java/io/kestra/core/services/DefaultIndexer.java]()
- [core/src/main/java/io/kestra/core/repositories/LogRepositoryInterface.java]()
- [core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java]()
- [webserver/src/main/java/io/kestra/webserver/controllers/api/LogController.java]()
- [webserver/src/main/java/io/kestra/webserver/controllers/api/MetricController.java]()
- [core/src/main/resources/logback/base.xml]()

---

## REST API for Logs and Metrics

Kestra exposes rich REST APIs to query, retrieve, download, and stream logs and metrics.

### LogController

Located at `/api/v1/{tenant}/logs`, the `LogController` provides:

| Endpoint                           | Description                                            |
|----------------------------------|--------------------------------------------------------|
| `GET /search`                    | Search logs with pagination, sorting, and filters     |
| `GET /{executionId}`             | Retrieve all logs for a particular execution          |
| `GET /{executionId}/download`    | Download logs as a plain text file                     |
| `GET /{executionId}/follow`      | Server-Sent Event stream of live logs for an execution|

Filtering supports complex `QueryFilter` objects for fields such as level, time ranges, or task IDs.

### MetricController

Located at `/api/v1/{tenant}/metrics`, the `MetricController` provides:

| Endpoint                            | Description                                         |
|-----------------------------------|----------------------------------------------------|
| `GET /search`                     | Search for metrics with pagination and filters     |
| `GET /{executionId}`              | Retrieve all metrics for a specific execution       |
| `GET /{executionId}/daily`        | Retrieve daily aggregated metrics                   |
| `GET /{executionId}/daily/task/{taskId}` | Daily aggregated metrics for a task                |

```mermaid
classDiagram
    class LogController {
        +searchLogs(page, size, sort, cursor, filters): CursorOrOffsetPagedResults~LogEntry~
        +listLogsFromExecution(executionId, filters): List~LogEntry~
        +downloadLogsFromExecution(executionId, filters): StreamedFile
        +followLogsFromExecution(executionId, filters): Flux~Event~FollowLogEvent~
        -buildExecutionFilters(...)
    }

    class MetricController {
        +searchMetrics(page, size, sort, cursor, filters): CursorOrOffsetPagedResults~MetricEntry~
        +listMetricsFromExecution(executionId, filters): List~MetricEntry~
        +dailyMetricsFromExecution(executionId): List~MetricEntry~
        +dailyMetricsFromTask(executionId, taskId): List~MetricEntry~
    }

    class LogRepositoryInterface {
        <<interface>>
        +find(pageable, tenant, filters): List~LogEntry~
        +findAsync(tenant, filters): Flux~LogEntry~
    }

    class MetricRepositoryInterface {
        <<interface>>
        +find(pageable, tenant, filters): List~MetricEntry~
        +findDaily(tenant, executionId, taskId): List~MetricEntry~
    }

    class LogStreamingService {
        +registerSubscriber(...)
        +unregisterSubscriber(...)
    }

    class QueryFilter {
        +Field field
        +Op operation
        +String value
        +Resource resource
    }

    class QueryFilterUtils {
        +replaceTimeRangeWithComputedStartDateFilter(...)
        +rewriteTriggerDateFilters(...)
    }

    LogController "1" -- "1" LogRepositoryInterface : queries
    LogController "1" -- "1" LogStreamingService : SSE streaming
    LogController "1" -- "1" QueryFilterUtils : filtering helper

    MetricController "1" -- "1" MetricRepositoryInterface : queries
    MetricController "1" -- "1" QueryFilterUtils : filtering helper
```

Sources:
- [webserver/src/main/java/io/kestra/webserver/controllers/api/LogController.java]()
- [webserver/src/main/java/io/kestra/webserver/controllers/api/MetricController.java]()
- [core/src/main/java/io/kestra/core/repositories/LogRepositoryInterface.java]()
- [core/src/main/java/io/kestra/core/repositories/MetricRepositoryInterface.java]()
- [core/src/main/java/io/kestra/core/services/LogStreamingService.java]()
- [webserver/src/main/java/io/kestra/webserver/utils/QueryFilterUtils.java]()
- [core/src/main/java/io/kestra/core/models/QueryFilter.java]()

---

This detailed overview covers how Kestra manages execution logs and metrics, from generation by tasks to persistent storage and interactive querying via REST APIs or real-time streaming. The modular design with queue-based asynchronous processing ensures scalability and flexibility for operational observability.

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/.gitignore](ui/.gitignore)
- [ui/.storybook/main.ts](ui/.storybook/main.ts)
- [ui/eslint.config.js](ui/eslint.config.js)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/packages/design-system/package.json](ui/packages/design-system/package.json)
- [ui/packages/hey-api-plugin/.gitignore](ui/packages/hey-api-plugin/.gitignore)
- [ui/packages/hey-api-plugin/README.md](ui/packages/hey-api-plugin/README.md)
- [ui/packages/hey-api-plugin/package.json](ui/packages/hey-api-plugin/package.json)
- [ui/packages/hey-api-plugin/src/config.ts](ui/packages/hey-api-plugin/src/config.ts)
- [ui/packages/hey-api-plugin/src/errors.ts](ui/packages/hey-api-plugin/src/errors.ts)
- [ui/packages/hey-api-plugin/src/index.ts](ui/packages/hey-api-plugin/src/index.ts)
- [ui/packages/hey-api-plugin/src/runtime.ts](ui/packages/hey-api-plugin/src/runtime.ts)
- [ui/packages/kestra-sdk/package.json](ui/packages/kestra-sdk/package.json)
- [ui/packages/kestra-sdk/src/client-facade.ts](ui/packages/kestra-sdk/src/client-facade.ts)
- [ui/packages/kestra-sdk/src/index.ts](ui/packages/kestra-sdk/src/index.ts)
- [ui/packages/slot-contracts/package.json](ui/packages/slot-contracts/package.json)
- [ui/packages/topology/package.json](ui/packages/topology/package.json)
- [ui/src/App.vue](ui/src/App.vue)
- [ui/src/components/dashboard/components/Header.vue](ui/src/components/dashboard/components/Header.vue)
- [ui/src/components/executions/overview/Overview.vue](ui/src/components/executions/overview/Overview.vue)
- [ui/src/components/layout/SideBar.vue](ui/src/components/layout/SideBar.vue)
- [ui/src/components/layout/TopNavBar.vue](ui/src/components/layout/TopNavBar.vue)
- [ui/src/components/settings/components/block/Block.vue](ui/src/components/settings/components/block/Block.vue)
- [ui/src/override/components/LeftMenu.vue](ui/src/override/components/LeftMenu.vue)
- [ui/src/override/components/layout/DefaultLayout.vue](ui/src/override/components/layout/DefaultLayout.vue)
- [ui/tests/storybook/components/logs/LogLine.stories.jsx](ui/tests/storybook/components/logs/LogLine.stories.jsx)
- [ui/tests/storybook/layout/SideBar.stories.jsx](ui/tests/storybook/layout/SideBar.stories.jsx)
- [ui/tsconfig.json](ui/tsconfig.json)
- [ui/vite.config.js](ui/vite.config.js)
- [ui/vitest.config.js](ui/vitest.config.js)

</details>



The Kestra frontend is a modern, reactive single-page application (SPA) built with **Vue.js 3**, **TypeScript**, and powered by the **Vite** build tool. It provides a comprehensive and extensible user interface for the Kestra workflow orchestration platform, offering functionality such as real-time execution monitoring, a high-performance YAML editor, dynamic dashboards, and administrative settings.

This page presents a high-level overview of the frontend architecture, the main component organization, and key UI patterns. It links to detailed child pages for each major subsystem, facilitating a modular and maintainable documentation structure.

---

## Application Architecture

Kestra's frontend employs a modular architecture emphasizing separation of concerns between core application logic, state management, UI components, layout, and theme configuration. The UI is constructed using Vue 3's Composition API with **Pinia** stores for centralized state management. It uses **Vue Router** for navigation and route-based access control.

```mermaid
graph TB
    subgraph "Bootstrap & Entry Point"
        index["index.html"]
        main["src/main.js"]
        app["src/App.vue"]
    end

    subgraph "State Management"
        pinia["Pinia Stores (useCoreStore, useApiStore, useDocStore, etc.)"]
        apiClient["Axios API Client"]
        i18n["vue-i18n Translation System"]
    end

    subgraph "UI Framework & Components"
        elementPlus["Element Plus (UI component library)"]
        designSystem["@kestra-io/design-system (custom UI components)"]
        monacoEditor["Monaco Editor (YAML editor integration)"]
        topology["@kestra-io/topology (flow visualization)"]
        styles["SCSS Theming / Global Styles"]
    end

    index --> main
    main --> app
    app --> pinia
    app --> apiClient
    app --> i18n
    app --> elementPlus
    designSystem --> elementPlus
    styles --> designSystem
    app --> monacoEditor
    app --> topology
```

Sources: [ui/src/App.vue:1-53](), [ui/package.json:31-123](), [ui/package-lock.json:51-75]()

---

## Technology Stack Summary

| Layer                  | Technology                                      | Purpose                                           |
|------------------------|------------------------------------------------|--------------------------------------------------|
| Framework              | Vue.js 3.5                                     | Component-based reactive UI framework            |
| State Management       | Pinia 3.0                                      | Modular and composable centralized stores        |
| Routing                | Vue Router 5.1                                 | Route navigation and guards                       |
| UI Library             | Element Plus 2.13                              | Rich UI components based on Vue                   |
| Custom UI Components   | @kestra-io/design-system                        | Kestra-styled UI abstractions over Element Plus  |
| Editor                 | Monaco Editor 0.56 + monaco-yaml 5.5.1         | High-performance YAML editing and validation      |
| Visualization          | @kestra-io/topology + ECharts 6.1              | Flow topology graphs and dashboards charts        |
| Localization           | vue-i18n 11.4                                  | Internationalization and translations             |
| Build & Dev Tools      | Vite 8.1 + TypeScript + ESLint + Vitest         | Fast compilation, linting, and testing           |

Sources: [ui/package.json:30-131](), [ui/packages/design-system/package.json:2-63](), [ui/packages/topology/package.json:2-23]()

---

## Component and State Structure

At the core of the frontend lies the `App.vue` component, which manages the global application shell including navigation bars, layout containers, error displays, modals, and initialization of global resources.

`App.vue` integrates several Pinia stores:

- `useCoreStore` – handles core app state like messages and loading status.
- `useApiStore` – manages API communication and data feeds.
- `useDocStore` – provides documentation resources and URL templates.
- `useLayoutStore` – manages UI layout preferences and environment metadata.
- `useMiscStore` – environment config, theme cycling, and auth helpers.

This modular store pattern allows for fine-grained reactivity and separation of concerns.

```mermaid
graph LR
    subgraph "Global State (Pinia Stores)"
        core["useCoreStore"]
        api["useApiStore"]
        doc["useDocStore"]
        layout["useLayoutStore"]
        misc["useMiscStore"]
    end
    
    app["App.vue (root component)"]
    
    core --> app
    api --> app
    doc --> app
    layout --> app
    misc --> app
```

Sources: [ui/src/App.vue:19-126]()

---

## UI Patterns and Layout

Kestra's UI adopts a layered layout system coordinated by `App.vue`:

- **Top Navigation Bar (`AppTopNavBar.vue`)**: Provides global navigation controls.
- **Side Bar / Left Menu (`SideBar.vue` and `LeftMenu.vue`)**: Collapsible and customizable menu navigation, with favorites and contextual actions.
- **Content Area**: Dynamic content rendered via Vue Router `<router-view>` inside layouts.
- **Overlays and Dialogs**: Modals for unsaved changes, onboarding tours, and drill-down details managed by respective components.

The layout components utilize Kestra's design system and integrate accessibility and responsiveness via VueUse composables and CSS.

```mermaid
graph TD
    App["App.vue"]
    TopNavBar["AppTopNavBar.vue"]
    SideBar["SideBar.vue & LeftMenu.vue"]
    Content["Dynamic router-view content"]
    Overlay["Dialogs & Overlays (UnsavedChangesDialog, TourOverlay)"]

    App --> TopNavBar
    App --> SideBar
    App --> Content
    App --> Overlay
```

Sources: [ui/src/App.vue:5-16](), [ui/src/components/layout/SideBar.vue:1-75](), [ui/src/override/components/LeftMenu.vue:1-54]()

---

## Subsystems and Navigation to Child Pages

The frontend is split into specialized subsystems, each with detailed documentation as child pages:

| Subsystem                  | Description                                                                                             | Link    |
|----------------------------|-----------------------------------------------------------------------------------------------------|---------|
| Application Foundation     | `App.vue` lifecycle, routing system (`routes.js`), Pinia architecture, initialization and auth flow.| [3.1]   |
| Code Editor System         | Monaco Editor integration for YAML, syntax highlighting, content widgets, topology interaction.       | [3.2]   |
| Flow and Execution Views   | List views for Flows and Executions, data tables with filtering and bulk actions.                      | [3.3]   |
| Execution Monitoring       | Real-time tabs for execution details; Topology, Gantt charts, logs, metrics, with SSE updates.        | [3.4]   |
| Input Forms and Validation | Dynamic form generation using Element Plus, client and server validation, file input handling.        | [3.5]   |
| Flow Creation and Playground| Flow creation workflow, blueprint integration, execution playground for testing flows.               | [3.6]   |
| Settings and Configuration | User preferences, namespace defaults, save confirmation flows.                                       | [3.7]   |
| Filtering and Search       | QueryFilter system with URL persistence, comparator types, and legacy parameter migration.            | [3.8]   |
| Markdown Rendering         | Markdown component with syntax highlighting and rich rendering, for documentation and descriptions.   | [3.9]   |
| Internationalization      | Translation file structure, vue-i18n integration, domain-organized keys, translation automation.       | [3.10]  |
| Dashboard and Analytics    | Configurable dashboards with charts (time series, bar, pie), YAML-driven layouts, REST API controller.| [3.11]  |
| Navigation and Layout      | TopNavBar, SideBar, documentation browser, plugin docs viewer, dark/light theme handling.             | [3.12]  |
| AI Copilot Integration     | AI-assisted YAML generation and editing workflows integrated into the editor environment.             | [3.13]  |

Each child page delves into technical specifics such as component hierarchies, composables, store usage, and additional integrations.

---

## Bridging Natural Language Concepts to Code Entities

### UI Subsystems to Code Entities

```mermaid
graph LR
    subgraph UI Subsystems
        AF["Application Foundation"]
        CES["Code Editor System"]
        FV["Flow and Execution Views"]
        EM["Execution Monitoring"]
        IFV["Input Forms & Validation"]
        FCP["Flow Creation & Playground"]
        SC["Settings & Configuration"]
        FS["Filtering & Search"]
        MR["Markdown Rendering"]
        I18N["Internationalization"]
        DA["Dashboard & Analytics"]
        NL["Navigation & Layout"]
        AI["AI Copilot Integration"]
    end

    subgraph Code Entities
        APP["src/App.vue"]
        ROUTES["src/router/routes.js"]
        PINIA["src/stores/*"]
        MONACO["src/components/editor/MonacoEditor.vue"]
        DATA_TABLE["src/components/DataTable.vue"]
        EXEC_ROOT["src/components/executions/ExecutionRoot.vue"]
        INPUT_FORM["src/components/inputs/InputsForm.vue"]
        FLOW_CREATE["src/components/flows/FlowCreate.vue"]
        BASIC_SETTINGS["src/components/settings/BasicSettings.vue"]
        QUERY_FILTER["src/utils/QueryFilter.ts"]
        MARKDOWN["src/components/Markdown.vue"]
        I18N_FILES["src/locales/*.json"]
        DASHBOARD["src/components/dashboard/Dashboard.vue"]
        NAV_LAYOUT["src/components/layout/TopNavBar.vue, SideBar.vue"]
        AI_COMPONENTS["src/components/ai/AiCopilot.vue"]
    end
    
    AF --> APP
    AF --> ROUTES
    AF --> PINIA

    CES --> MONACO

    FV --> DATA_TABLE

    EM --> EXEC_ROOT

    IFV --> INPUT_FORM

    FCP --> FLOW_CREATE

    SC --> BASIC_SETTINGS

    FS --> QUERY_FILTER

    MR --> MARKDOWN

    I18N --> I18N_FILES

    DA --> DASHBOARD

    NL --> NAV_LAYOUT

    AI --> AI_COMPONENTS
```

Sources: [ui/src/App.vue:1-126](), [ui/src/components/executions/overview/Overview.vue:1-56](), [ui/src/components/layout/SideBar.vue:1-75]()

---

## Summary

The Kestra frontend application is a sophisticated Vue.js SPA designed for comprehensive workflow orchestration user experiences. It is architected to be modular, reactive, and extendable, balancing a rich UI component set with configurable state management and routing. Its integration of powerful tools like Monaco Editor and flow topology visualization empower users to build, monitor, and operate workflows efficiently.

For in-depth technical information, visit the child pages dedicated to each major subsystem:

- [Application Foundation](#3.1)
- [Code Editor System](#3.2)
- [Flow and Execution Views](#3.3)
- [Execution Monitoring](#3.4)
- [Input Forms and Validation](#3.5)
- [Flow Creation and Playground](#3.6)
- [Settings and Configuration](#3.7)
- [Filtering and Search](#3.8)
- [Markdown Rendering](#3.9)
- [Internationalization](#3.10)
- [Dashboard and Analytics](#3.11)
- [Navigation and Layout](#3.12)
- [AI Copilot Integration](#3.13)

---

Sources:  
[ui/src/App.vue:1-126](),  
[ui/package.json:31-123](),  
[ui/package-lock.json:51-75](),  
[ui/src/components/layout/SideBar.vue:1-75](),  
[ui/src/override/components/LeftMenu.vue:1-54](),  
[ui/src/components/executions/overview/Overview.vue:1-56](),  
[ui/packages/design-system/package.json:2-63](),  
[ui/packages/topology/package.json:2-23]()

---

# Page: Application Foundation

# Application Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/packages/design-system/.storybook/vitest.setup.ts](ui/packages/design-system/.storybook/vitest.setup.ts)
- [ui/packages/design-system/src/components/Form/KsEditor.vue](ui/packages/design-system/src/components/Form/KsEditor.vue)
- [ui/packages/design-system/src/utils/pebbleBlock.ts](ui/packages/design-system/src/utils/pebbleBlock.ts)
- [ui/packages/design-system/src/utils/yamlValidation.ts](ui/packages/design-system/src/utils/yamlValidation.ts)
- [ui/packages/design-system/tests/units/Form/KsEditor.test.ts](ui/packages/design-system/tests/units/Form/KsEditor.test.ts)
- [ui/src/App.vue](ui/src/App.vue)
- [ui/src/assets/success.svg](ui/src/assets/success.svg)
- [ui/src/components/basicauth/BasicAuthLogin.vue](ui/src/components/basicauth/BasicAuthLogin.vue)
- [ui/src/components/basicauth/BasicAuthSetup.vue](ui/src/components/basicauth/BasicAuthSetup.vue)
- [ui/src/components/basicauth/setup.scss](ui/src/components/basicauth/setup.scss)
- [ui/src/components/dashboard/components/Header.vue](ui/src/components/dashboard/components/Header.vue)
- [ui/src/components/executions/overview/Overview.vue](ui/src/components/executions/overview/Overview.vue)
- [ui/src/components/flows/WebhookCurl.vue](ui/src/components/flows/WebhookCurl.vue)
- [ui/src/components/home/Logo.vue](ui/src/components/home/Logo.vue)
- [ui/src/components/layout/FullScreenLayout.vue](ui/src/components/layout/FullScreenLayout.vue)
- [ui/src/components/layout/SideBar.vue](ui/src/components/layout/SideBar.vue)
- [ui/src/components/layout/TopNavBar.vue](ui/src/components/layout/TopNavBar.vue)
- [ui/src/components/settings/components/block/Block.vue](ui/src/components/settings/components/block/Block.vue)
- [ui/src/composables/useSurveyData.ts](ui/src/composables/useSurveyData.ts)
- [ui/src/main.ts](ui/src/main.ts)
- [ui/src/override/components/LeftMenu.vue](ui/src/override/components/LeftMenu.vue)
- [ui/src/override/components/auth/Auth.vue](ui/src/override/components/auth/Auth.vue)
- [ui/src/override/components/layout/DefaultLayout.vue](ui/src/override/components/layout/DefaultLayout.vue)
- [ui/src/override/utils/route.ts](ui/src/override/utils/route.ts)
- [ui/src/routes/routes.ts](ui/src/routes/routes.ts)
- [ui/src/utils/basicAuth.ts](ui/src/utils/basicAuth.ts)
- [ui/src/utils/monacoEnvironment.ts](ui/src/utils/monacoEnvironment.ts)
- [ui/src/utils/monacoNodeTypes.ts](ui/src/utils/monacoNodeTypes.ts)
- [ui/src/utils/preloadErrorReload.ts](ui/src/utils/preloadErrorReload.ts)
- [ui/tests/storybook/components/logs/LogLine.stories.jsx](ui/tests/storybook/components/logs/LogLine.stories.jsx)
- [ui/tests/storybook/layout/SideBar.stories.jsx](ui/tests/storybook/layout/SideBar.stories.jsx)
- [ui/tests/unit/routesOssOnly.spec.ts](ui/tests/unit/routesOssOnly.spec.ts)
- [ui/tests/unit/utils/monacoEnvironment.spec.ts](ui/tests/unit/utils/monacoEnvironment.spec.ts)
- [ui/tests/unit/utils/preloadErrorReload.spec.ts](ui/tests/unit/utils/preloadErrorReload.spec.ts)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java)
- [webserver/src/main/java/io/kestra/webserver/filter/AuthenticationFilter.java](webserver/src/main/java/io/kestra/webserver/filter/AuthenticationFilter.java)
- [webserver/src/main/java/io/kestra/webserver/services/BasicAuthCredentials.java](webserver/src/main/java/io/kestra/webserver/services/BasicAuthCredentials.java)
- [webserver/src/main/java/io/kestra/webserver/services/BasicAuthService.java](webserver/src/main/java/io/kestra/webserver/services/BasicAuthService.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/MiscControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/MiscControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/filter/AuthenticationFilterTest.java](webserver/src/test/java/io/kestra/webserver/filter/AuthenticationFilterTest.java)
- [webserver/src/test/java/io/kestra/webserver/filter/TestAuthFilter.java](webserver/src/test/java/io/kestra/webserver/filter/TestAuthFilter.java)
- [webserver/src/test/java/io/kestra/webserver/services/BasicAuthServiceTest.java](webserver/src/test/java/io/kestra/webserver/services/BasicAuthServiceTest.java)

</details>



This page documents the core architectural components of the Kestra Vue.js frontend, focusing on the `App.vue` lifecycle, the routing system configured via `routes.js`, navigation guards, the Pinia store architecture, the initialization process, and the authentication flow. It describes in-depth how these elements interact to provide a robust and extensible foundation for the Kestra frontend application.

---

## Application Structure and Lifecycle

The Kestra UI is a Vue 3 Single Page Application (SPA) with its root component defined in `App.vue`. The app is bootstrapped in `main.js`, where the core initialization sequence ensures all dependencies like Pinia stores, i18n, and router are set before the UI renders.

### Initialization Sequence

The bootstrap process is a layered sequence between the entry point (`main.js`) and foundational setups (`init.js`).

```mermaid
graph TD
    subgraph "Bootstrap Flow [ui/src/main.js]"
        M1["createApp(App)"]
        M2["initApp()"]
        M3["router.beforeEach() (navigation guards)"]
        M4["setupTenantRouter(router, app)"]
        M5["configureAxios()"]
        M6["app.mount('#app')"]
    end

    subgraph "Foundation Setup [ui/src/utils/init.js]"
        I1["Chart.register()"]
        I2["createRouter()"]
        I3["createPinia()"]
        I4["setupI18n()"]
        I5["createUnsavedChanged()"]
    end

    M1 --> M2
    M2 --> I1
    I1 --> I2
    I2 --> I3
    I3 --> I4
    I4 --> I5
    I5 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
```

The startup ensures third-party chart libraries, the router, Pinia stores, and i18n are ready before the router guards are activated and the app is mounted.

### `App.vue` Root Component

`App.vue` is the core Vue component acting as the application shell. Its responsibilities include:

- Showing global error messages using `ErrorToast`
- Conditionally rendering navigation bar (`AppTopNavBar`), main layout, and router views based on readiness and route metadata
- Loading global configuration and starting analytics instrumentation after authentication

The component uses reactive references to control loaded state.

Key lifecycle activities:

- On mount (`onMounted`), it sets the browser title suffix based on environment name and calls `displayApp()` which applies theming and reveals the app container by removing the loading mask.
- Watches the route for changes to re-fetch resources when switching from anonymous routes to authenticated routes.
- `loadGeneralResources()` asynchronously fetches global config, initializes PostHog analytics if enabled, and loads plugin icons and feeds.
- Uses Vue’s `<component :is="...">` dynamic component binding to select layout components (defaulting to `DefaultLayout`) and embeds the `<router-view />` within them.

```vue
<template>
    <DocIdDisplay />
    <ErrorToast v-if="coreStore.message" :noAutoHide="true" :message="coreStore.message" />
    <component :is="SdkDriftBanner" v-if="SdkDriftBanner" />
    <div id="app-shell">
        <AppTopNavBar v-if="loaded && route?.name && !route.meta?.anonymous" />
        <div id="app-body">
            <component :is="route.meta.layout ?? DefaultLayout" v-if="loaded">
                <router-view />
            </component>
        </div>
    </div>
    <TourOverlay v-if="loaded && route?.name && !route.meta?.anonymous" />
    <UnsavedChangesDialog />
    <DrillDownDrawer />
    <PwaInstallPrompt v-if="loaded && route?.name && !route.meta?.anonymous" />
</template>
```

This arrangement provides flexibility to switch layouts per route, supports global UI features like tours and unsaved changes prompt, and presents user feedback at the top level.

Sources: [ui/src/App.vue:1-126]()

---

## Routing and Navigation Guards

Kestra's frontend application routing logic is defined using `vue-router` 4. The routing configuration is primarily found in `routes.js`. It defines the route-to-component mapping, route parameters, and metadata like required layout or whether authentication is required.

### Routing Configuration Highlights

- Routes contain an optional `:tenant?` parameter for multi-tenancy
- Each route defines:
  - `name` (used for programmatic navigation)
  - `path` (with dynamic segments)
  - `component` to render
  - `meta` fields such as `layout` or `anonymous` (to bypass auth)

Key example routes:

| Route Name       | Path Pattern                        | Component         | Layout                   | Notes                                 |
|------------------|-----------------------------------|-------------------|--------------------------|---------------------------------------|
| `home`           | `/:tenant?/dashboards/:dashboard?` | `Dashboard.vue`     | `DefaultLayout`           | Default landing dashboard view        |
| `flows/list`     | `/:tenant?/flows`                 | `Flows.vue`       | `DefaultLayout`           | List flows                           |
| `flows/update`   | `/:tenant?/flows/edit/:namespace/:id/:tab?` | `FlowRoot.vue`  | `DefaultLayout`           | Flow editor interface                 |
| `docs/view`      | `/:tenant?/docs/:path(.*)?`       | `Docs.vue`         | `OnlyLeftMenuLayout`      | Documentation viewer                  |
| `login`          | `/:tenant?/login`                  | `BasicAuthLogin.vue` | `FullScreenLayout`         | Login page for Basic Auth             |
| `setup`          | `/:tenant?/setup`                  | `BasicAuthSetup.vue` | `FullScreenLayout`         | Onboarding setup for Basic Auth       |

### Navigation Guards Implemented

Kestra establishes navigation guards in multiple places for a layered, robust navigation control:

1. **Authentication Guard (main.js)**
   - On each route navigation, it calls `miscStore.loadConfigs()` to check if Basic Auth is enabled and if the user is authenticated.
   - If Basic Auth is not yet initialized, users are routed to `setup`. If there are Basic Auth validation errors on the server, users are routed to `login`.
   - Routes marked `anonymous` skip authentication.
   - If the user is unauthenticated and visiting a non-anonymous route, they are redirected to `/login`.
   This guard ensures users cannot access protected routes without proper auth.

2. **Unsaved Changes Guard**
   - Registered in `init.js` to prevent navigation if forms have unsaved changes.
   - Watches reactive state flags to conditionally block `router.beforeEach`.

3. **Documentation Guard**
   - Extracts the documentation ID (`docId`) from the path on every navigation.
   - Stores this in the `docStore` so context-sensitive doc content can be shown.

4. **Tenant Guard**
   - Extracts and persists the tenant from route params for multi-tenant routing.
   - Part of tenant-aware routing setup in `setupTenantRouter()`.

These guards are essential to maintain security, preserve user data, and maintain contextual navigation flows.

### Routing and Navigation Diagram

```mermaid
graph TD
    RoutePath["URL Path with :tenant? param"] --> vueRouter["vue-router Instance"]
    vueRouter -->|beforeEach Guards| AuthGuard["AuthenticationGuard (main.js)"]
    AuthGuard -->|Checks| miscStore["useMiscStore.loadConfigs()"]
    AuthGuard -->|Redirects| SetupPage["setup route (BasicAuthSetup.vue)"]
    AuthGuard -->|Redirects| LoginPage["login route (BasicAuthLogin.vue)"]
    vueRouter -->|beforeEach Guards| UnsavedGuard["Unsaved Changes Guard (init.js)"]
    vueRouter -->|beforeEach Guards| DocsGuard["Documentation Guard (populate docStore)"]
    vueRouter -->|beforeEach Guards| TenantGuard["Tenant Guard (multi-tenant)"]

    AuthGuard -->|Allow if authenticated| RouteComponent["Component (Dynamic Layout)"]
    RouteComponent -->|Layout| LayoutWrapper["Layouts (DefaultLayout, FullScreenLayout)"]

    subgraph Code Entities Reference
        miscStore["useMiscStore (Pinia Store)"]
        SetupPage
        LoginPage
        AuthGuard
        UnsavedGuard
        DocsGuard
        TenantGuard
        RouteComponent
        LayoutWrapper
    end
```

Sources: [ui/src/routes/routes.js:1-119](), [ui/src/main.js:15-93](), [ui/src/utils/init.ts:70-110]()

---

## State Management with Pinia

Kestra uses Pinia, the Vue 3 state management library, to manage application-wide state.

### Store Architecture

Key stores and their responsibilities:

| Store Name     | Purpose and Key Methods                                 |
|----------------|--------------------------------------------------------|
| `useMiscStore` | Holds global configuration loaded from backend `/api/v1/configs`. Responsible for loading Basic Auth validation errors, config version, environment info, and plugin metadata. Has method `loadConfigs()` to fetch these settings. |
| `useCoreStore` | Maintains global error messages, e.g., for toasts. Tracks `message` and `error` state to surface errors throughout the application. |
| `usePluginsStore` | Handles plugin icon metadata and caches icons. Caches data fetched on app startup. |
| `useApiStore`  | Loads user-related data feeds after authentication with `loadFeeds()` method. |
| `useDocStore`  | Manages documentation context with the active `docId`, supports contextual help based on route. |

### Store Interaction with Application

- `App.vue` initializes `useMiscStore` to fetch global config on mount and after login initialization.
- Upon successful config load, icons are fetched via `usePluginsStore`.
- `useCoreStore` is watched to display any error messages globally in the `ErrorToast` component.
- `useApiStore.loadFeeds()` is called with user and instance metadata to fetch notification or feed information relevant to the logged-in user.
- `useDocStore` manages documentation ID propagation reacting to route changes.

```mermaid
classDiagram
    class App_vue {
        +onMounted()
        +loadGeneralResources()
        +displayApp()
    }
    class useMiscStore {
        +Object configs
        +loadConfigs()
        +loadBasicAuthValidationErrors()
    }
    class useCoreStore {
        +String message
        +Boolean error
    }
    class usePluginsStore {
        +fetchIcons()
        +icons
    }
    class useApiStore {
        +loadFeeds()
    }
    class useDocStore {
        +String docId
        +initResourceUrlTemplate()
    }

    App_vue --> useMiscStore : manages configs
    App_vue --> useCoreStore : monitors errors
    App_vue --> usePluginsStore : triggers fetchIcons
    App_vue --> useApiStore : loads feeds
    App_vue --> useDocStore : sets docId on route change
    useMiscStore ..> useCoreStore : reports authentication errors
```

Sources: [ui/src/App.vue:20-126](), [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java:116-183]()

---

## Initialization Process

The initialization sequence is foundational to application readiness and data consistency.

Steps:

1. Instantiation of Vue app with `createApp(App)`.
2. Call `initApp()` for foundational setups:
   - Registers Chart.js chart components.
   - Creates the router and Pinia stores.
   - Sets up internationalization.
   - Installs unsaved changes navigation guards.
3. Router `beforeEach` guards are installed.
4. Tenant-aware routing setup is performed via `setupTenantRouter()`.
5. Axios HTTP client is configured for API calls and linked to Pinia stores.
6. The app is mounted to `#app`.

This ensures every dependent module is correctly instantiated and ready before user interaction.

Sources: [ui/src/main.js:1-96](), [ui/src/utils/init.ts:51-167]()

---

## Authentication Flow

Kestra uses a Basic Authentication mechanism supported by both frontend and backend components.

### Frontend Authentication

- **Login State Detection:** Uses a utility function `BasicAuth.isLoggedIn()` that checks for a specific cookie (`BASIC_AUTH`) to determine if the user is authenticated.
- **Login Flow:** On the login page (`BasicAuthLogin.vue`), user credentials are captured and validated using the `KsForm` component with email and password validation rules.
- **Session Handling:** Successfully logged-in users have session cookies set, with a session flag saved in sessionStorage.
- **Error Handling:** Authentication failures return 401 errors, triggering error messages or redirecting to setup if the backend indicates.

### Backend Configuration (MiscController and BasicAuthService)

- `GET /api/v1/configs` returns system configuration including a flag `isBasicAuthInitialized` indicating if a user has been set up.
- `GET /api/v1/configs/login` exposes minimal config required for the login page (e.g., `isBasicAuthInitialized`).
- `POST /api/v1/{tenant}/basicAuth` allows creating or updating Basic Auth credentials.
- `GET /api/v1/basicAuthValidationErrors` returns environment-specific validation errors for authentication setup.
- BasicAuthService contains validation logic for email and password formats, persists salted credentials securely, and manages the authentication cookie.

The frontend enforces route protection based on this authentication state, redirecting users to login/setup accordingly.

### Authentication Flow Diagram

```mermaid
flowchart TD
    User["User"] -->|visit site| App_vue["App.vue"]
    App_vue --> miscStore["useMiscStore.loadConfigs()"]
    miscStore -->|hasBasicAuth? yes/no| AuthCheck{"isBasicAuthInitialized?"}
    AuthCheck -- No --> RedirectSetup["Redirect to Setup Route"]
    AuthCheck -- Yes --> AuthVerified{"Is user authenticated?"}
    AuthVerified -- No --> RedirectLogin["Redirect to Login Route"]
    AuthVerified -- Yes --> LoadApp["Load app resources, display main UI"]

    subgraph Frontend Authentication
        LoginPage["BasicAuthLogin.vue"] -->|submit creds| BasicAuthUtil["BasicAuth.signIn()"]
        BasicAuthUtil -->|set cookie| Cookie["BASIC_AUTH cookie"]
        Cookie --> App_vue
    end

    subgraph Backend Endpoints
        MiscController["MiscController"]
        MiscController -->|GET /configs| Configuration["isBasicAuthInitialized flag"]
        MiscController -->|POST /{tenant}/basicAuth| SaveCreds["Save Basic Auth credentials"]
        MiscController -->|GET /basicAuthValidationErrors| ValidationErrors["Env validation errors"]
    end
```

Sources: [ui/src/components/basicauth/BasicAuthLogin.vue:1-199](), [ui/src/components/basicauth/BasicAuthSetup.vue:1-129](), [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java:116-183](), [webserver/src/main/java/io/kestra/webserver/services/BasicAuthService.java:41-300](), [ui/src/main.js:10-30]()

---

## Summary Diagram: Natural Language Concepts to Code

```mermaid
graph TD
    subgraph Frontend App Foundation
      AppVue["App.vue (Root Component)"]
      Router["vue-router / routes.js"]
      PiniaStores["Pinia Stores (useMiscStore, useCoreStore, etc.)"]
      AuthFlow["Auth Flow (Login/Setup components + BasicAuth utilities)"]
    end

    subgraph Backend Support
      MiscCtrl["MiscController (Config API)"]
      BasicAuthSvc["BasicAuthService"]
    end

    User["User Navigation"] --> Router
    Router -->|route meta data| AppVue
    AppVue --> PiniaStores
    AppVue --> AuthFlow
    AuthFlow -- get/set cookies --> BasicAuthSvc
    AuthFlow --> MiscCtrl
    PiniaStores --> MiscCtrl

    MiscCtrl --> BasicAuthSvc


    note right of AppVue
      * Manages UI shell and launch
      * Dynamic layout injection
      * Error handling support
    end

    note right of Router
      * Declarative route definitions
      * Guards for auth and tenant
      * Dynamic layout per route
    end

    note right of PiniaStores
      * Centralized state for config, errors, docs
      * Reactive resource fetching
    end

    note right of AuthFlow
      * Login/logout logic
      * Session and cookie management
      * Redirects via router guards
    end

    note right of MiscCtrl
      * Supplies global UI config
      * Authentication status
      * Backend validation errors API
    end

    note right of BasicAuthSvc
      * Validates credentials
      * Stores salted password hashes
      * Generates and validates auth cookies
    end
```

---

# References

| Topic                      | File Path & Lines                          |
|----------------------------|--------------------------------------------|
| App.vue root component      | [ui/src/App.vue:1-126]()                   |
| Router configuration       | [ui/src/routes/routes.js:13-119]()         |
| Navigation guards          | [ui/src/main.js:15-93](), [ui/src/utils/init.ts:70-110]() |
| Pinia stores usage         | [ui/src/App.vue:20-126](), [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java:116-183]() |
| Authentication flow - frontend | [ui/src/components/basicauth/BasicAuthLogin.vue:1-199](), [ui/src/components/basicauth/BasicAuthSetup.vue:1-129]() |
| Authentication flow - backend | [webserver/src/main/java/io/kestra/webserver/controllers/api/MiscController.java:116-183](), [webserver/src/main/java/io/kestra/webserver/services/BasicAuthService.java:41-300]() |
| Initialization sequence    | [ui/src/main.js:1-96](), [ui/src/utils/init.ts:51-167]() |

---

This page consolidates the foundational mechanisms underpinning Kestra's frontend application lifecycle, routing, state management, and security flow. Understanding these elements is vital for extending the UI, debugging navigation/auth issues, or integrating additional application-wide behavior.

---

# Page: Code Editor System

# Code Editor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/packages/topology/src/Topology.vue](ui/packages/topology/src/Topology.vue)
- [ui/packages/topology/src/misc/Duration.vue](ui/packages/topology/src/misc/Duration.vue)
- [ui/packages/topology/src/nodes/BasicNode.vue](ui/packages/topology/src/nodes/BasicNode.vue)
- [ui/packages/topology/src/nodes/ClusterNode.vue](ui/packages/topology/src/nodes/ClusterNode.vue)
- [ui/packages/topology/src/nodes/CollapsedClusterNode.vue](ui/packages/topology/src/nodes/CollapsedClusterNode.vue)
- [ui/packages/topology/src/nodes/DotNode.vue](ui/packages/topology/src/nodes/DotNode.vue)
- [ui/packages/topology/src/nodes/EdgeNode.vue](ui/packages/topology/src/nodes/EdgeNode.vue)
- [ui/packages/topology/src/nodes/TaskNode.vue](ui/packages/topology/src/nodes/TaskNode.vue)
- [ui/packages/topology/src/nodes/TriggerNode.vue](ui/packages/topology/src/nodes/TriggerNode.vue)
- [ui/packages/topology/src/topology.scss](ui/packages/topology/src/topology.scss)
- [ui/packages/topology/src/utils/vueFlowUtils.ts](ui/packages/topology/src/utils/vueFlowUtils.ts)
- [ui/packages/topology/tests/units/nodes/BasicNode.test.ts](ui/packages/topology/tests/units/nodes/BasicNode.test.ts)
- [ui/packages/topology/tests/units/utils/vueFlowUtils.test.ts](ui/packages/topology/tests/units/utils/vueFlowUtils.test.ts)
- [ui/src/components/flows/TaskEdit.vue](ui/src/components/flows/TaskEdit.vue)
- [ui/src/components/flows/useTopologyPanels.ts](ui/src/components/flows/useTopologyPanels.ts)
- [ui/src/components/inputs/LowCodeEditor.vue](ui/src/components/inputs/LowCodeEditor.vue)
- [ui/src/components/inputs/LowCodeEditorWrapper.vue](ui/src/components/inputs/LowCodeEditorWrapper.vue)
- [ui/src/components/no-code/NoCode.vue](ui/src/components/no-code/NoCode.vue)
- [ui/src/components/no-code/components/TaskEditor.vue](ui/src/components/no-code/components/TaskEditor.vue)
- [ui/src/components/no-code/components/inputs/InputText.vue](ui/src/components/no-code/components/inputs/InputText.vue)
- [ui/src/components/no-code/components/tasks/TaskAnyOf.vue](ui/src/components/no-code/components/tasks/TaskAnyOf.vue)
- [ui/src/components/no-code/components/tasks/TaskArray.vue](ui/src/components/no-code/components/tasks/TaskArray.vue)
- [ui/src/components/no-code/components/tasks/TaskDict.vue](ui/src/components/no-code/components/tasks/TaskDict.vue)
- [ui/src/components/no-code/components/tasks/TaskExpression.vue](ui/src/components/no-code/components/tasks/TaskExpression.vue)
- [ui/src/components/no-code/components/tasks/TaskList.vue](ui/src/components/no-code/components/tasks/TaskList.vue)
- [ui/src/components/no-code/components/tasks/TaskNamespace.vue](ui/src/components/no-code/components/tasks/TaskNamespace.vue)
- [ui/src/components/no-code/components/tasks/TaskObject.vue](ui/src/components/no-code/components/tasks/TaskObject.vue)
- [ui/src/components/no-code/components/tasks/TaskObjectField.vue](ui/src/components/no-code/components/tasks/TaskObjectField.vue)
- [ui/src/components/no-code/components/tasks/TaskSecret.vue](ui/src/components/no-code/components/tasks/TaskSecret.vue)
- [ui/src/components/no-code/components/tasks/TaskString.vue](ui/src/components/no-code/components/tasks/TaskString.vue)
- [ui/src/components/no-code/components/tasks/TaskTask.vue](ui/src/components/no-code/components/tasks/TaskTask.vue)
- [ui/src/components/no-code/components/tasks/getTaskComponent.ts](ui/src/components/no-code/components/tasks/getTaskComponent.ts)
- [ui/src/components/no-code/components/tasks/useBlockComponent.ts](ui/src/components/no-code/components/tasks/useBlockComponent.ts)
- [ui/src/components/no-code/injectionKeys.ts](ui/src/components/no-code/injectionKeys.ts)
- [ui/src/components/no-code/segments/Task.vue](ui/src/components/no-code/segments/Task.vue)
- [ui/src/components/no-code/styles/code.scss](ui/src/components/no-code/styles/code.scss)
- [ui/src/components/no-code/utils/useFlowFields.ts](ui/src/components/no-code/utils/useFlowFields.ts)
- [ui/src/composables/monaco/languages/abstractLanguageConfigurator.ts](ui/src/composables/monaco/languages/abstractLanguageConfigurator.ts)
- [ui/src/composables/monaco/languages/languagesConfigurator.ts](ui/src/composables/monaco/languages/languagesConfigurator.ts)
- [ui/src/composables/monaco/languages/pebbleLanguageConfigurator.ts](ui/src/composables/monaco/languages/pebbleLanguageConfigurator.ts)
- [ui/src/composables/monaco/languages/yamlLanguageConfigurator.ts](ui/src/composables/monaco/languages/yamlLanguageConfigurator.ts)
- [ui/src/override/services/flowAutoCompletionProvider.ts](ui/src/override/services/flowAutoCompletionProvider.ts)
- [ui/src/override/utils/yamlSchemas.ts](ui/src/override/utils/yamlSchemas.ts)
- [ui/src/services/autoCompletionProvider.ts](ui/src/services/autoCompletionProvider.ts)
- [ui/src/utils/pebbleBlock.ts](ui/src/utils/pebbleBlock.ts)
- [ui/tests/fixtures/flowgraphs/switch-case-labels.json](ui/tests/fixtures/flowgraphs/switch-case-labels.json)
- [ui/tests/storybook/components/plugins/PluginDocumentation.stories.jsx](ui/tests/storybook/components/plugins/PluginDocumentation.stories.jsx)
- [ui/tests/storybook/components/topology/Topology.stories.jsx](ui/tests/storybook/components/topology/Topology.stories.jsx)
- [ui/tests/unit/services/flowAutoCompletionProvider.spec.ts](ui/tests/unit/services/flowAutoCompletionProvider.spec.ts)
- [ui/tests/unit/services/pebbleAutoCompletionProvider.spec.ts](ui/tests/unit/services/pebbleAutoCompletionProvider.spec.ts)
- [ui/tests/unit/utils/pebbleBlock.spec.ts](ui/tests/unit/utils/pebbleBlock.spec.ts)

</details>



## Purpose and Scope

The Code Editor System in Kestra provides advanced code editing capabilities tightly integrated with the Kestra workflow domain. It leverages the Monaco Editor as a core component to offer a rich UX for YAML editing, Pebble templating, and visual topology editing of workflows. This system supports syntax highlighting, schema-based validation, context-aware auto-completions, Pebble-aware expression support, custom content widgets, and seamless synchronization between source-based and low-code visual editing modes.

This page details the architecture, key components, data flows, language integrations, and UI interactions related to the Code Editor System.

---

## Core Architecture

The code editor integration resides primarily in the frontend Vue.js application and is built around a hierarchical component model that abstracts Monaco Editor internals while incorporating Kestra-specific intelligence.

### Editor Component Hierarchy

```mermaid
graph TD
    subgraph "Editor View Layer"
        LCEV["LowCodeEditor.vue"] -- "Manages Topology and Drawer UI" --> T["Topology.vue"]
        LCEV -- "Renders Source Editor Shell" --> KSED["KsEditor (Design System component)"]
    end

    subgraph "Core Editor Engine"
        KSED -- "Wraps and Configures" --> ME["MonacoEditor.vue"]
        ME -- "Instantiates" --> MAPI["monaco-editor API and Workers"]
    end

    subgraph "Language Services"
        MAPI -- "Offloads Parsing & Validation" --> Workers["Web Workers: yaml.worker.js, json.worker.js, ts.worker.js"]
    end

    subgraph "Kestra Intelligence & Integration"
        ME -- "Injects and Configures" --> LC["languagesConfigurator.ts"]
        LC -- "Uses Plugins & Flow Stores for Schema & Completion" --> FAC["FlowAutoCompletion"]
        FAC -- "Fetch Plugin Metadata, Flow Graph etc." --> PS["usePluginsStore, useFlowStore"]
    end

    style ME fill:#f9f9f9
    style KSED fill:#f9f9f9
    style LCEV fill:#f9f9f9
```

---

## Core Editor Components

### 1. KsEditor (Design System Component)

`KsEditor.vue` serves as the UI shell for the Monaco Editor. It encapsulates Monaco's editor instance and provides:

- Navigation bar with fold/unfold all commands and ability to add custom buttons or slots.
- Focus and placeholder state management: shows placeholder text only when the editor is empty.
- Content widgets support: ability to add UI overlays (e.g., placeholder messages) anchored at editor positions.
- Pebble block-aware utilities (`isCursorInPebbleBlock`, `isOffsetInPebbleBlock`) for detecting the presence of templating delimiters `{{ }}`.
- Custom theme registration for dark and light modes with fine-tuned color and tokenization rules.

These features help bridge generic Monaco features with Kestra-specific UX needs such as template context awareness and validation feedback.

*(See [ui/packages/design-system/src/components/Form/KsEditor.vue:1-183]())*

---

### 2. MonacoEditor.vue

This component directly integrates the Monaco Editor API with Vue. Although not fully shown in the provided files, it is the core engine responsible for:

- Creating the Monaco editor instance.
- Configuring the Monaco theme and language workers.
- Managing editor options, content syncing, and lifecycle.
- Highlighting lines per routing parameters to support deep linking (e.g., highlighting tasks on navigation).

Monaco Environment is customized to load Kestra-specific YAML, JSON, and TypeScript workers as web workers for concurrency and performance.

*(Integration details are embedded in the KsEditor wrapper and related composables.)*

---

### 3. LowCodeEditor.vue

`LowCodeEditor.vue` provides the top-level orchestration for editing flows in the low-code mode:

- Renders the `Topology.vue` component for visual graph display and interaction.
- Integrates the `KsEditor` for text editing features alongside the visual editor.
- Manages the task detail drawer UI (`KsDrawer`) which opens on node selection, allowing detailed inspection/editing of tasks, conditions, logs, outputs, and metrics.
- Supports event handling from topology nodes (edit, delete, open links, show details, replay tasks).
- Connects with stores like `executionsStore` and `playgroundStore` to enable on-demand execution and live updates.
- Emits events upward for task management workflows.

This component acts as a controller bridging the topology visualization and the Monaco text editor, syncing state and facilitating editing modes.

*(See [ui/src/components/inputs/LowCodeEditor.vue:1-175]())*

---

## Intelligence and Validation

### YAML Validation and Schema Integration

Kestra integrates Monaco YAML validation tightly into its domain by:

- Using `monaco-yaml` with custom schema registration from `yamlSchemas()` that derive from plugin metadata.
- Keeping validation toggles in sync with the `useBlueprintsStore` reactive setting.
- Overriding completion behavior to support Kestra plugin types where class names are matched by segments. For example, typing "download" matches `io.kestra.plugin.core.http.Download`.
- Filtering required properties intelligently by parsing the YAML AST at cursor position (localizing elements through `flowYamlUtils`) to avoid suggesting already-present fields in the task node.

The core logic is implemented in the `YamlLanguageConfigurator` class managing Monaco YAML and schema configs along with interaction hooks.

*(See [ui/src/composables/monaco/languages/yamlLanguageConfigurator.ts:1-180]())*

---

### Auto-Completion System: FlowAutoCompletion

`FlowAutoCompletion` extends a base YAML auto-completion class to provide:

- Completion of Pebble global variables: `outputs`, `inputs`, `vars`, `flow`, `execution`, `trigger`, etc.
- Context-sensitive Pebble function snippets, with special handling for functions allowed only inside flow root inputs (e.g., `subflow`).
- Lookup of current task context at cursor position by parsing the AST to fetch the current task ID.
- Dynamic fetching and caching of output schema properties for tasks by plugin class type to suggest valid output keys.
- Auto-completion for trigger fields and nested metadata reflecting schema documents from the `PluginsStore`.
- Integration with namespaces, dashboards, MCP servers for namespace and dashboard keys completions.

**Flow of Output Key Completion:**

```mermaid
graph LR
    User["User types '{{ outputs.'"]
    FAC["FlowAutoCompletion (flowAutoCompletionProvider.ts)"]
    FS["useFlowStore"]
    PS["usePluginsStore"]

    User -->|1. Current Cursor & Source| FAC
    FAC -->|2. Identify current task via YAML AST| FS
    FS -->|3. Return task type for current task| FAC
    FAC -->|4. load({cls: taskType}) to fetch plugin metadata| PS
    PS -->|5. Return JSONSchema of outputs| FAC
    FAC -->|6. Suggest output keys to user| User
```

This system enriches the user experience with deeply contextual and plugin-aware auto-completion for Kestra flows.

*(See [ui/src/override/services/flowAutoCompletionProvider.ts:16-183](), [ui/tests/unit/services/flowAutoCompletionProvider.spec.ts]())*

---

## User Interface Integration

### Topology Integration with LowCodeEditor

The visual topology of workflows is integrated with the code editing environment:

- The `Topology.vue` component renders flow nodes and edges with specialized node types (tasks, triggers, clusters).
- The topology supports interactions like node editing, deletion, expansion/collapse of clusters, orientation toggling, and exporting as images (PNG/JPEG).
- Custom content widgets and overlays enable displaying detailed task progress, metrics, and logs linked to the execution store.
- The `LowCodeEditor.vue` component hosts this topology and syncs editing events with the underlying source YAML.
- Detailed drawers open with tabs for logs, outputs, and metrics linked to the selected task instance.

The UI system uses Vue Flow and Kestra-design-system components to render a rich, interactive topology editor tightly wired to the source editor.

*(See [ui/src/components/inputs/LowCodeEditor.vue:4-40](), [ui/packages/topology/src/Topology.vue:1-167]())*

---

### Webhook Curl Command Generation Example

The code editor also supports generating `curl` commands for webhook triggers.

- The `WebhookCurl.vue` component uses the `KsEditor` for displaying and editing the JSON payload inline.
- It programmatically generates shell command examples for invoking webhooks with the appropriate URL, headers, and data body.
- This is useful for users testing webhook triggers from within the Kestra UI.

*(Not shown fully but referenced in existing UI code.)*

---

## Summary Table: Key Code Entities and Their Responsibility

| Component / Module             | Role & Responsibility                                                                                  | Key Files & Lines                         |
|-------------------------------|------------------------------------------------------------------------------------------------------|------------------------------------------|
| `LowCodeEditor.vue`            | Low-code flow editor combining visual topology and source editor, manages drawers, events            | `ui/src/components/inputs/LowCodeEditor.vue:1-175` |
| `KsEditor.vue`                 | Monaco Editor UI shell for Kestra, includes navigation, content widgets, Pebble-aware utilities      | `ui/packages/design-system/src/components/Form/KsEditor.vue:1-183` |
| `MonacoEditor.vue`             | Direct Monaco editor wrapper, theme, and worker setup                                                | Implicitly integrated with KsEditor      |
| `languagesConfigurator.ts`     | Central language configurator injecting Yaml and Pebble support                                     | `ui/src/composables/monaco/languages/languagesConfigurator.ts` |
| `yamlLanguageConfigurator.ts` | Configures Monaco YAML language with Kestra YAML schema, validation, and customized completion      | `ui/src/composables/monaco/languages/yamlLanguageConfigurator.ts` |
| `FlowAutoCompletion.ts`        | Provides Kestra-specific YAML and Pebble auto-completion with context awareness and plugin metadata | `ui/src/override/services/flowAutoCompletionProvider.ts` |
| `Topology.vue`                 | Visual graph rendering of flows with interactive nodes, controls, export                           | `ui/packages/topology/src/Topology.vue`  |

---

## Code Flow Diagrams Bridging User Actions to Code Entities

### 1. User editing a flow → Editor components → Monaco editor and language services

```mermaid
graph TD
    User["User edits YAML or topology"]
    LowCodeEditor["LowCodeEditor.vue"]
    KsEditor["KsEditor.vue"]
    MonacoEditor["MonacoEditor.vue"]
    LangConfig["languagesConfigurator.ts"]
    YamlLang["yamlLanguageConfigurator.ts"]
    AutoComplete["FlowAutoCompletion.ts"]

    User --> LowCodeEditor
    LowCodeEditor --> KsEditor
    KsEditor --> MonacoEditor
    MonacoEditor --> LangConfig
    LangConfig --> YamlLang
    YamlLang --> AutoComplete
```

---

### 2. Auto-completion lookup triggered by cursor position in YAML editor

```mermaid
graph LR
    CursorPos["Cursor position in YAML editor"]
    FAC["FlowAutoCompletion"]
    FS["useFlowStore"]
    PS["usePluginsStore"]

    CursorPos --> FAC
    FAC --> FS["Identify current task from cursor position"]
    FS --> FAC
    FAC --> PS["Load plugin schema for task type"]
    PS --> FAC["Provide output keys and function completions"]
```

---

## Conclusion

The Code Editor System in Kestra is a sophisticated multi-layer integration of Monaco Editor, Vue.js UI components, and Kestra domain intelligence. It enables a feature-rich editing experience combining powerful text editing capabilities with low-code visual flow topology editing, plugin-aware validation, Pebble templating, and rich auto-completions. This system forms a critical productivity foundation for users authoring, inspecting, and debugging workflows in Kestra.

---

## References

- [ui/src/components/inputs/LowCodeEditor.vue:1-175]()
- [ui/packages/design-system/src/components/Form/KsEditor.vue:1-183]()
- [ui/src/composables/monaco/languages/yamlLanguageConfigurator.ts:1-180]()
- [ui/src/override/services/flowAutoCompletionProvider.ts:16-183]()
- [ui/src/composables/monaco/languages/languagesConfigurator.ts:15-42]()
- [ui/packages/topology/src/Topology.vue:1-167]()

---

# Page: Flow and Execution Views

# Flow and Execution Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/test/java/io/kestra/core/services/ExecutionOutputServiceTest.java](core/src/test/java/io/kestra/core/services/ExecutionOutputServiceTest.java)
- [ui/.storybook/apiMock.js](ui/.storybook/apiMock.js)
- [ui/AGENTS.md](ui/AGENTS.md)
- [ui/packages/design-system/src/assets/styles/element-plus.scss](ui/packages/design-system/src/assets/styles/element-plus.scss)
- [ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue](ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue)
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts](ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts)
- [ui/packages/design-system/src/components/Data/KsTable/KsTable.vue](ui/packages/design-system/src/components/Data/KsTable/KsTable.vue)
- [ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts](ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts)
- [ui/packages/design-system/tests/units/Data/KsDataTable.test.ts](ui/packages/design-system/tests/units/Data/KsDataTable.test.ts)
- [ui/packages/kestra-sdk/src/openapi/index.ts](ui/packages/kestra-sdk/src/openapi/index.ts)
- [ui/packages/kestra-sdk/src/openapi/sdk.gen.ts](ui/packages/kestra-sdk/src/openapi/sdk.gen.ts)
- [ui/packages/kestra-sdk/src/openapi/sdk/Outputs.gen.ts](ui/packages/kestra-sdk/src/openapi/sdk/Outputs.gen.ts)
- [ui/packages/kestra-sdk/src/openapi/sdk/shared.gen.ts](ui/packages/kestra-sdk/src/openapi/sdk/shared.gen.ts)
- [ui/packages/kestra-sdk/src/openapi/types.gen.ts](ui/packages/kestra-sdk/src/openapi/types.gen.ts)
- [ui/src/assets/ks-plugin.png](ui/src/assets/ks-plugin.png)
- [ui/src/components/Tabs.vue](ui/src/components/Tabs.vue)
- [ui/src/components/admin/triggers/TriggersManage.vue](ui/src/components/admin/triggers/TriggersManage.vue)
- [ui/src/components/dashboard/Dashboard.vue](ui/src/components/dashboard/Dashboard.vue)
- [ui/src/components/executions/ExecutionRoot.vue](ui/src/components/executions/ExecutionRoot.vue)
- [ui/src/components/executions/Executions.vue](ui/src/components/executions/Executions.vue)
- [ui/src/components/executions/Gantt.vue](ui/src/components/executions/Gantt.vue)
- [ui/src/components/executions/Logs.vue](ui/src/components/executions/Logs.vue)
- [ui/src/components/executions/TaskRunLine.vue](ui/src/components/executions/TaskRunLine.vue)
- [ui/src/components/executions/Topology.vue](ui/src/components/executions/Topology.vue)
- [ui/src/components/executions/outputs/ExecutionVariableExplorer.vue](ui/src/components/executions/outputs/ExecutionVariableExplorer.vue)
- [ui/src/components/filter/configurations/namespacesFilter.ts](ui/src/components/filter/configurations/namespacesFilter.ts)
- [ui/src/components/flows/FlowCreate.vue](ui/src/components/flows/FlowCreate.vue)
- [ui/src/components/flows/FlowMetrics.vue](ui/src/components/flows/FlowMetrics.vue)
- [ui/src/components/flows/FlowRoot.vue](ui/src/components/flows/FlowRoot.vue)
- [ui/src/components/flows/FlowTriggers.vue](ui/src/components/flows/FlowTriggers.vue)
- [ui/src/components/flows/Flows.vue](ui/src/components/flows/Flows.vue)
- [ui/src/components/flows/FlowsSearch.vue](ui/src/components/flows/FlowsSearch.vue)
- [ui/src/components/flows/Overview.vue](ui/src/components/flows/Overview.vue)
- [ui/src/components/flows/blueprints/BlueprintsBrowser.vue](ui/src/components/flows/blueprints/BlueprintsBrowser.vue)
- [ui/src/components/kv/KVTable.vue](ui/src/components/kv/KVTable.vue)
- [ui/src/components/layout/SearchField.vue](ui/src/components/layout/SearchField.vue)
- [ui/src/components/logs/LogLevelNavigator.vue](ui/src/components/logs/LogLevelNavigator.vue)
- [ui/src/components/logs/LogLine.vue](ui/src/components/logs/LogLine.vue)
- [ui/src/components/logs/LogsWrapper.vue](ui/src/components/logs/LogsWrapper.vue)
- [ui/src/components/logs/TaskRunDetails.vue](ui/src/components/logs/TaskRunDetails.vue)
- [ui/src/components/namespaces/components/NamespaceOverview.vue](ui/src/components/namespaces/components/NamespaceOverview.vue)
- [ui/src/components/namespaces/utils/useHelpers.ts](ui/src/components/namespaces/utils/useHelpers.ts)
- [ui/src/components/no-code/components/tasks/TaskNamespaces.vue](ui/src/components/no-code/components/tasks/TaskNamespaces.vue)
- [ui/src/components/no-code/components/tasks/TaskTenants.vue](ui/src/components/no-code/components/tasks/TaskTenants.vue)
- [ui/src/components/secrets/SecretsTable.vue](ui/src/components/secrets/SecretsTable.vue)
- [ui/src/override/components/namespaces/Namespaces.vue](ui/src/override/components/namespaces/Namespaces.vue)
- [ui/src/override/components/namespaces/useTabs.ts](ui/src/override/components/namespaces/useTabs.ts)
- [ui/src/stores/blueprints.ts](ui/src/stores/blueprints.ts)
- [ui/src/stores/executions.ts](ui/src/stores/executions.ts)
- [ui/src/stores/flow.ts](ui/src/stores/flow.ts)
- [ui/src/stores/logs.ts](ui/src/stores/logs.ts)
- [ui/src/styles/app.scss](ui/src/styles/app.scss)
- [ui/src/styles/layout/element-plus-overload.scss](ui/src/styles/layout/element-plus-overload.scss)
- [ui/tests/storybook/components/executions/ExecutionVariableExplorer.stories.tsx](ui/tests/storybook/components/executions/ExecutionVariableExplorer.stories.tsx)
- [ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx](ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx)
- [ui/tests/unit/filter/utils/helpers.spec.ts](ui/tests/unit/filter/utils/helpers.spec.ts)
- [ui/tests/unit/stores/flowDraftSave.spec.ts](ui/tests/unit/stores/flowDraftSave.spec.ts)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/OutputController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/OutputController.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/OutputControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/OutputControllerTest.java)

</details>



This page documents the technical implementation of the primary list views in the Kestra UI, focusing on `Flows.vue` and `Executions.vue`. These components implement comprehensive list views for workflow definitions and their runtime executions, built upon a unified data table architecture with filtering, pagination, sorting, row selection, bulk operations, and CRUD capabilities.

## List View Architecture

Kestra’s list views are based on a modular, layered component design. They leverage shared UI components from the Kestra Design System, centralized state management via Pinia stores, and a unified filtering system to provide consistent user experience and code reuse.

### Component Hierarchy

```mermaid
graph TD
    subgraph "View Layer"
        FlowsVUE["Flows.vue"]
        ExecutionsVUE["Executions.vue"]
        FlowTriggersVUE["FlowTriggers.vue"]
        TriggersManageVUE["TriggersManage.vue"]
        KVTableVUE["KVTable.vue"]
        SecretsTableVUE["SecretsTable.vue"]
        LogsWrapperVUE["LogsWrapper.vue"]
        FlowMetricsVUE["FlowMetrics.vue"]
    end

    subgraph "Design System Components"
        KsDataTable["KsDataTable.vue"]
        KsTable["KsTable.vue"]
        KsTableColumn["KsTableColumn.vue"]
        KsPagination["KsPagination.vue"]
        KsBulkSelect["KsBulkSelect.vue"]
        KSFilter["KSFilter.vue"]
    end

    subgraph "State Management (Pinia)"
        FlowStore["useFlowStore"]
        ExecutionsStore["useExecutionsStore"]
        LogsStore["useLogsStore"]
        DashboardStore["useDashboardStore"]
    end

    FlowsVUE --> KsDataTable
    ExecutionsVUE --> KsDataTable
    FlowTriggersVUE --> KsDataTable
    TriggersManageVUE --> KsDataTable
    KVTableVUE --> KsDataTable
    SecretsTableVUE --> KsDataTable
    LogsWrapperVUE --> KsDataTable
    FlowMetricsVUE --> KSFilter

    KsDataTable --> KsTable
    KsDataTable --> KsTableColumn
    KsDataTable --> KsPagination
    KsDataTable --> KsBulkSelect
    KsDataTable --> KSFilter

    FlowsVUE -.-> FlowStore
    ExecutionsVUE -.-> ExecutionsStore
    LogsWrapperVUE -.-> LogsStore
    ExecutionsVUE -.-> DashboardStore
    LogsWrapperVUE -.-> DashboardStore
    FlowMetricsVUE -.-> FlowStore
```

This diagram shows that `Flows.vue` and `Executions.vue` are the major list view components which integrate `KsDataTable` for table display and management. `KsDataTable` itself composes the lower level reusable components: `KsTable`, `KsTableColumn`, `KsPagination`, `KsBulkSelect`, and `KSFilter`. Both views interact with Pinia state stores (`useFlowStore`, `useExecutionsStore`, etc.) for data management and synchronization.

Sources:  
[ui/src/components/flows/Flows.vue:23-41](),  
[ui/src/components/executions/Executions.vue:38-54](),  
[ui/src/components/flows/FlowTriggers.vue:23-34](),  
[ui/src/components/admin/triggers/TriggersManage.vue:3-19](),  
[ui/src/components/kv/KVTable.vue:2-16](),  
[ui/src/components/secrets/SecretsTable.vue:3-17](),  
[ui/src/components/logs/LogsWrapper.vue:5-25](),  
[ui/src/components/flows/FlowMetrics.vue:2-28](),  
[ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue:1-74]()

---

### `KsDataTable` Component Architecture

`KsDataTable.vue` is a versatile, composable data table abstraction that provides common functionality for Kestra’s list views:

- **Data Loading:** Accepts a `loadData` function that is called with pagination, sorting, and filtering parameters. This function is responsible for fetching fresh data and updating the bound data property [line 104].

- **Pagination:** Manages current page, page size, and total record count. Emits events like `page-changed` to notify parent components of pagination changes. Uses the internal `KsPagination` for UI [lines 94-96, 140-141].

- **Sorting:** Supports client-initiated sorting with `sort-change` events. Default sort order can be provided. Sorting is integrated via `KsTable`, a wrapper around Element Plus's `ElTable` [lines 46, 142].

- **Row Selection:** Implements single and bulk row selection using props `selectable` and `selectionMapper`. It coordinates with the `KsBulkSelect` component to allow users to perform bulk actions on selected rows or all queried data [lines 99-100, 105, 23-31].

- **Slots for UI Extensions:** 
  - `navbar` slot for filters (`KSFilter`).
  - `top` for charts or extra content.
  - `bulk-actions` for action buttons affecting selected rows.
  - `empty` slot for custom "no data" states.

- **Loading State:** Uses the `v-ks-loading` directive to show spinner or placeholders during data fetching.

- **Row Key:** Uniquely identifies rows via the `rowKey` function, crucial for selection and rendering optimizations.

Internally, `KsDataTable` delegates table rendering to `KsTable`, which extends Element Plus's table component with Kestra styling and features.

Sources:  
[ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue:1-129](),  
[ui/packages/design-system/src/components/Data/KsTable/KsTable.vue]()

---

## Filtering System (`KSFilter`)

`KSFilter` is the cornerstone filtering component that enables rich, persistent, and extensible filtering experiences.

### Design and Data Flow

- The filtering UI is configured with a `configuration` object that defines possible fields, filter types, default scopes, and UI behaviors [ui/src/components/flows/Flows.vue:44-59], [ui/src/components/executions/Executions.vue:57-66].

- Filter states are persisted in the URL query parameters in a nested format (`filters[field][comparator]=value`), enabling deep linking, shareability, and restoring on page reload.

- The `useRestoreUrl` composable is used to sync the filter state with the URL at initialization and on updates, ensuring the UI and route stay in sync.

- Encoding and decoding query filters employ utilities like `encodeFiltersToQuery` and `decodeSearchParams` provided by the design system.

- `useComplexFilters` manages filter state logic like determining if filters are applied and helps translate between UI state and backend query format.

- A `QuickFilters` component offers simplified controls for common filter criteria like execution states or log levels.

### Usage in Views

| Component               | Filter Configuration   | Storage Key                         |
|------------------------|------------------------|-----------------------------------|
| `Flows.vue`             | `flowFilter`           | `"flows"`                         |
| `Executions.vue`        | `executionFilter` / `flowExecutionFilter` | `"executions"`                   |
| `FlowTriggers.vue`      | `triggerFilter`        | `"DISPLAY_TRIGGERS_COLUMNS"`      |
| `TriggersManage.vue`    | `triggerFilter`        | `"triggers"`                      |
| `LogsWrapper.vue`       | `logFilter`            | Managed internally, no storage key|
| `KVTable.vue`           | `kvFilter`             | `"kv"`                           |
| `SecretsTable.vue`      | `secretsFilter`        | `"secrets"`                      |
| `FlowMetrics.vue`       | `flowMetricFilter`     | None (uses route query)           |

This consistent approach ensures filtering behavior is standardized across diverse entity views.

Sources:  
[ui/src/components/flows/Flows.vue:43-58](),  
[ui/src/components/executions/Executions.vue:66-81](),  
[ui/src/components/flows/FlowTriggers.vue:22-29](),  
[ui/src/components/admin/triggers/TriggersManage.vue:23-37](),  
[ui/src/components/logs/LogsWrapper.vue:16-25](),  
[ui/src/components/kv/KVTable.vue:18-34](),  
[ui/src/components/secrets/SecretsTable.vue:20-34](),  
[ui/src/components/flows/FlowMetrics.vue:3-13]()

---

## Bulk Operations

Kestra supports bulk operations on list entities (flows, executions, triggers, etc.) allowing users to efficiently manage multiple items.

### Selection Modes

- **Manual Selection:** Users explicitly check entity rows, and a `selection` array tracks the selected items.

- **Select All / Query-based Selection:** The `KsBulkSelect` component allows users to select all items matching the current filters, even those not currently loaded or visible. This is indicated by the `queryBulkAction` flag.

### Implementation Pattern

The bulk actions are placed inside the `bulk-actions` slot of the `KsDataTable` component. When a bulk action button is clicked, the UI confirms the action and dispatches the operation to the related Pinia store with either:

- The explicit list of selected entity IDs (if manual selection).
- The current filter query parameters (if query-based select all is active).

The backend API endpoints support receiving either IDs or a filter query to perform operations efficiently on the server side.

Example sequence for executing a bulk restart on executions:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Executions.vue / Flows.vue"
    participant KsDataTable
    participant KsBulkSelect
    participant Store as "ExecutionsStore / FlowStore"
    participant API as "ExecutionController / FlowController"

    User->>KsDataTable: Select Rows (checkboxes)
    KsDataTable->>KsBulkSelect: selection-change event
    KsBulkSelect->>UI: emits toggle-all / unselect events
    User->>UI: Click "Restart" (bulk action button)
    UI->>User: Show Confirmation Dialog
    User->>UI: Confirm Action
    alt queryBulkAction = true (Select All)
        UI->>Store: Call bulk restart with current filters
        Store->>API: POST /api/v1/executions/restart/by-query?filters[...]
    else queryBulkAction = false (Manual Selection)
        UI->>Store: Call bulk restart with selected IDs
        Store->>API: POST /api/v1/executions/restart {ids: [...]}
    end
    API-->>Store: Response
    Store-->>UI: Update state
    UI->>KsDataTable: Trigger reloadData
    KsDataTable-->>User: Refresh Data View
```

This pattern applies similarly for bulk delete, kill, pause, and label setting operations.

Sources:  
[ui/src/components/executions/Executions.vue:88-128](),  
[ui/src/components/flows/Flows.vue:61-81](),  
[ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue:23-31](),  
[ui/packages/design-system/src/components/Data/KsDataTable/KsBulkSelect/KsBulkSelect.vue]()

---

## Entity Specific Views

### Flows List (`Flows.vue`)

`Flows.vue` manages the workflow definitions:

- **CRUD:**
  - Import flows from ZIP or YAML files via a hidden file input [line 10].
  - Export flows as CSV [line 5].
  - Bulk enable/disable flows [lines 68-79].
  - Delete flows in bulk [lines 67-69].
- **Row Interaction:**
  - Double-click navigates to the flow update page (`flows/update`) [line 33].
- **Visual Elements:** 
  - Uses `MarkdownTooltip` to display flow descriptions on hover [lines 104-114].
  - Shows last execution date with a link to execution details [lines 141-165].
- **Search Integration:**
  - Includes navigation to `FlowsSearch.vue` for source code searching [line 7].

### Executions List (`Executions.vue`)

`Executions.vue` tracks runtime executions:

- **Lifecycle Controls:**
  - Buttons for Restart, Replay, Kill, Resume, Pause, and Force Run [lines 92-125].
  - Bulk state changes (e.g., "Change State") for manual intervention [line 80].
- **Status Visualization:**
  - Integrates `Sections` dashboard charts at the top of the table, displaying execution status summaries [lines 63-65].
- **Export:**
  - Export executions as CSV stream via top nav bar [lines 7-9].
- **Filtering and Sorting:**
  - Supports detailed filtering via `KSFilter` with execution filters [lines 57-66].

### Triggers (`FlowTriggers.vue` and `TriggersManage.vue`)

- **`FlowTriggers.vue`:**
  - Embedded in flow detail view for managing specific triggers.
  - Supports bulk enable/disable, unlock, delete [lines 36-41].
  - Shows backfill status with pause/resume/stop controls [lines 117-128].
  - Embeds `LogsWrapper` for trigger logs [lines 43-52].

- **`TriggersManage.vue`:**
  - Admin view for global trigger management.
  - Similar bulk actions plus backfill management [lines 41-61].
  - Embeds `LogsWrapper` for log access [lines 73-79].

### Logs (`LogsWrapper.vue`)

- Specialized `KsDataTable` view for logs.
- Integrated with `KSFilter` configured with log filters and quick filters for log level selection [lines 16-25, 56-65].
- Displays logs with `LogLine` components and supports toolbar controls for download, copy, and filter adjustments.

### KV Store (`KVTable.vue`) and Secrets (`SecretsTable.vue`)

- `KVTable.vue`: Lists internal key-value pairs with filtering, single-row editing, and bulk deletion.
- `SecretsTable.vue`: Lists secrets with update and deletion functionalities.

### Flow Metrics (`FlowMetrics.vue`)

- Displays flow-related metrics.
- Uses `KSFilter` to select metric type, time window, and aggregation.
- Renders metric charts with `KsBar` and `KsLine` components.

Sources:  
[ui/src/components/flows/Flows.vue:5-165](),  
[ui/src/components/executions/Executions.vue:5-128](),  
[ui/src/components/flows/FlowTriggers.vue:3-165](),  
[ui/src/components/admin/triggers/TriggersManage.vue:3-165](),  
[ui/src/components/logs/LogsWrapper.vue:5-102](),  
[ui/src/components/kv/KVTable.vue:2-144](),  
[ui/src/components/secrets/SecretsTable.vue:3-135](),  
[ui/src/components/flows/FlowMetrics.vue:3-179]()

---

## Shared Logic: `useDataTableActions`

To standardize behavior across list views, Kestra uses a composable module (`useDataTableActions.ts`) managing:

- **Pagination:** Tracks `currentPage` and `pageSize`. The `onPageChanged` method updates state and routes using URL query parameters for persistence [Executions.vue lines 44-45].

- **Sorting:** Converts sort changes into backend-friendly sort strings with ascending/descending mapped to `asc`/`desc` [KsDataTable:49].

- **Loading:** Centralized `loadData` implementation triggers data fetching and handles the loading state visual feedback.

This shared approach reduces duplicated code and fosters consistency.

Sources:  
[ui/src/components/executions/Executions.vue:44-46](),  
[ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue:49, 104]()

---

## Summary Diagram: Natural Language Entities to Code Entities

This diagram bridges user-facing concepts with their key code entities.

```mermaid
graph TD
    User[("User Actions")]
    FlowList["Flows List (Flows.vue)"]
    ExecutionList["Executions List (Executions.vue)"]
    TriggerList["Triggers (FlowTriggers.vue, TriggersManage.vue)"]
    LogsView["Logs View (LogsWrapper.vue)"]
    KVView["KV Store View (KVTable.vue)"]
    SecretsView["Secrets List (SecretsTable.vue)"]

    UIComponents["UI Components"]
    KsDataTableComp["KsDataTable.vue"]
    KSFilterComp["KSFilter.vue"]
    KsBulkSelectComp["KsBulkSelect.vue"]

    Stores["Pinia Stores"]
    FlowStore["useFlowStore"]
    ExecutionsStore["useExecutionsStore"]
    LogsStore["useLogsStore"]
    DashboardStore["useDashboardStore"]

    API["Backend APIs"]
    FlowAPI["FlowController"]
    ExecutionAPI["ExecutionController"]
    TriggerAPI["TriggerController"]

    User --> FlowList
    User --> ExecutionList
    User --> TriggerList
    User --> LogsView
    User --> KVView
    User --> SecretsView

    FlowList --> KsDataTableComp
    ExecutionList --> KsDataTableComp
    TriggerList --> KsDataTableComp
    LogsView --> KsDataTableComp
    KVView --> KsDataTableComp
    SecretsView --> KsDataTableComp

    KsDataTableComp --> KSFilterComp
    KsDataTableComp --> KsBulkSelectComp

    FlowList -.-> FlowStore
    ExecutionList -.-> ExecutionsStore
    LogsView -.-> LogsStore
    ExecutionList -.-> DashboardStore
    LogsView -.-> DashboardStore

    FlowStore --> FlowAPI
    ExecutionsStore --> ExecutionAPI
    TriggerAPI --> TriggerAPI
```

Sources: Overall comprehension from all listed files.

---

## Summary

The Kestra UI's flow and execution views rely on a carefully architected system of reusable table components, centralized state management, and a powerful, URL-synced filtering system. Bulk operations facilitate management of multiple entities simultaneously. Extensive code reuse across views results in a consistent and maintainable UI layer handling CRUD, filtering, visualization, and stateful user interaction.

This page is a technical reference for engineers working on the UI codebase, to understand component relationships, data flow, and key abstractions underpinning list views for workflows and their executions. 

---

Sources:  
- [ui/src/components/flows/Flows.vue:1-165]()  
- [ui/src/components/executions/Executions.vue:1-128]()  
- [ui/src/components/flows/FlowTriggers.vue:1-165]()  
- [ui/src/components/admin/triggers/TriggersManage.vue:1-165]()  
- [ui/src/components/logs/LogsWrapper.vue:1-102]()  
- [ui/src/components/kv/KVTable.vue:1-144]()  
- [ui/src/components/secrets/SecretsTable.vue:1-135]()  
- [ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue:1-150]()  
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts:1-20]()

---

# Page: Execution Monitoring

# Execution Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/AGENTS.md](ui/AGENTS.md)
- [ui/packages/design-system/src/assets/styles/ks-tokens.scss](ui/packages/design-system/src/assets/styles/ks-tokens.scss)
- [ui/packages/design-system/src/components/Data/KsExecutionStatus/KsExecutionStatus.vue](ui/packages/design-system/src/components/Data/KsExecutionStatus/KsExecutionStatus.vue)
- [ui/packages/design-system/src/components/Data/KsExecutionStatus/types.ts](ui/packages/design-system/src/components/Data/KsExecutionStatus/types.ts)
- [ui/packages/design-system/tests/storybook/Data/KsExecutionStatus.stories.ts](ui/packages/design-system/tests/storybook/Data/KsExecutionStatus.stories.ts)
- [ui/packages/design-system/tests/units/Data/KsExecutionStatus/KsExecutionStatus.test.ts](ui/packages/design-system/tests/units/Data/KsExecutionStatus/KsExecutionStatus.test.ts)
- [ui/src/components/Tabs.vue](ui/src/components/Tabs.vue)
- [ui/src/components/admin/triggers/TriggersManage.vue](ui/src/components/admin/triggers/TriggersManage.vue)
- [ui/src/components/executions/ChangeExecutionStatus.vue](ui/src/components/executions/ChangeExecutionStatus.vue)
- [ui/src/components/executions/ChangeStatus.vue](ui/src/components/executions/ChangeStatus.vue)
- [ui/src/components/executions/ExecutionRoot.vue](ui/src/components/executions/ExecutionRoot.vue)
- [ui/src/components/executions/ExecutionRootTopBar.vue](ui/src/components/executions/ExecutionRootTopBar.vue)
- [ui/src/components/executions/Executions.vue](ui/src/components/executions/Executions.vue)
- [ui/src/components/executions/Gantt.vue](ui/src/components/executions/Gantt.vue)
- [ui/src/components/executions/Logs.vue](ui/src/components/executions/Logs.vue)
- [ui/src/components/executions/TaskRunLine.vue](ui/src/components/executions/TaskRunLine.vue)
- [ui/src/components/executions/Topology.vue](ui/src/components/executions/Topology.vue)
- [ui/src/components/executions/VarValue.vue](ui/src/components/executions/VarValue.vue)
- [ui/src/components/executions/Vars.vue](ui/src/components/executions/Vars.vue)
- [ui/src/components/executions/overview/components/Banner.vue](ui/src/components/executions/overview/components/Banner.vue)
- [ui/src/components/executions/overview/components/actions/EditFlow.vue](ui/src/components/executions/overview/components/actions/EditFlow.vue)
- [ui/src/components/executions/overview/components/actions/Restart.vue](ui/src/components/executions/overview/components/actions/Restart.vue)
- [ui/src/components/filter/configurations/namespacesFilter.ts](ui/src/components/filter/configurations/namespacesFilter.ts)
- [ui/src/components/flows/FlowCreate.vue](ui/src/components/flows/FlowCreate.vue)
- [ui/src/components/flows/FlowMetrics.vue](ui/src/components/flows/FlowMetrics.vue)
- [ui/src/components/flows/FlowRoot.vue](ui/src/components/flows/FlowRoot.vue)
- [ui/src/components/flows/FlowTriggers.vue](ui/src/components/flows/FlowTriggers.vue)
- [ui/src/components/flows/Flows.vue](ui/src/components/flows/Flows.vue)
- [ui/src/components/flows/TriggerAvatar.vue](ui/src/components/flows/TriggerAvatar.vue)
- [ui/src/components/flows/TriggerVars.vue](ui/src/components/flows/TriggerVars.vue)
- [ui/src/components/kv/KVTable.vue](ui/src/components/kv/KVTable.vue)
- [ui/src/components/layout/Cron.vue](ui/src/components/layout/Cron.vue)
- [ui/src/components/layout/NavBarActions.vue](ui/src/components/layout/NavBarActions.vue)
- [ui/src/components/logs/LogLevelNavigator.vue](ui/src/components/logs/LogLevelNavigator.vue)
- [ui/src/components/logs/LogLine.vue](ui/src/components/logs/LogLine.vue)
- [ui/src/components/logs/LogsWrapper.vue](ui/src/components/logs/LogsWrapper.vue)
- [ui/src/components/logs/TaskRunDetails.vue](ui/src/components/logs/TaskRunDetails.vue)
- [ui/src/components/namespaces/utils/useHelpers.ts](ui/src/components/namespaces/utils/useHelpers.ts)
- [ui/src/components/secrets/SecretsTable.vue](ui/src/components/secrets/SecretsTable.vue)
- [ui/src/override/components/flows/Actions.vue](ui/src/override/components/flows/Actions.vue)
- [ui/src/override/components/namespaces/Actions.vue](ui/src/override/components/namespaces/Actions.vue)
- [ui/src/override/components/namespaces/Namespaces.vue](ui/src/override/components/namespaces/Namespaces.vue)
- [ui/src/override/components/namespaces/useTabs.ts](ui/src/override/components/namespaces/useTabs.ts)
- [ui/src/stores/executions.ts](ui/src/stores/executions.ts)
- [ui/src/stores/flow.ts](ui/src/stores/flow.ts)
- [ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx](ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx)
- [ui/tests/unit/components/executions/Banner.spec.ts](ui/tests/unit/components/executions/Banner.spec.ts)
- [ui/tests/unit/components/executions/ChangeExecutionStatus.spec.ts](ui/tests/unit/components/executions/ChangeExecutionStatus.spec.ts)
- [ui/tests/unit/components/executions/ExecutionRootTopBar.spec.ts](ui/tests/unit/components/executions/ExecutionRootTopBar.spec.ts)
- [ui/tests/unit/components/layout/NavBarActions.spec.ts](ui/tests/unit/components/layout/NavBarActions.spec.ts)
- [ui/tests/unit/override/components/flows/Actions.spec.ts](ui/tests/unit/override/components/flows/Actions.spec.ts)
- [ui/tests/unit/stores/flowDraftSave.spec.ts](ui/tests/unit/stores/flowDraftSave.spec.ts)

</details>



## Purpose and Scope

This document describes the execution monitoring system in the Kestra frontend, enabling users to track, view, and interact with workflow executions. It covers the primary root components `FlowRoot` and `ExecutionRoot`, the dynamic `Tabs` system for switching views, topology visualization, Gantt charts, log viewing, metrics display, and real-time SSE updates. The system integrates REST API calls for historical data and Server-Sent Events (SSE) for real-time updates.

---

## Architecture Overview

The execution monitoring architecture consists of coordinated frontend Vue components, Pinia stores for state management, backend REST APIs, and SSE streams for live updates.

```mermaid
graph TB
    subgraph "Root Containers"
        FlowRoot["FlowRoot.vue<br/>Flow-level context"]
        ExecutionRoot["ExecutionRoot.vue<br/>Execution-level context"]
    end
    
    subgraph "Navigation"
        Tabs["Tabs.vue<br/>Dynamic Tab System"]
        ExecutionRootTopBar["ExecutionRootTopBar.vue"]
    end
    
    subgraph "Monitoring Views"
        Overview["Overview.vue<br/>Execution Summary"]
        TopologyExec["Topology.vue (executions)<br/>Visual State Graph"]
        Gantt["Gantt.vue<br/>Timeline Chart"]
        Logs["Logs.vue<br/>Log Viewer"]
        Outputs["Wrapper.vue (outputs)<br/>Data Browser"]
    end
    
    subgraph "State Management"
        ExecStore["useExecutionsStore<br/>Execution Data"]
        FlowStore["useFlowStore<br/>Flow Definitions"]
    end
    
    subgraph "Backend Communication"
        SSE["SSE Stream<br/>Real-time Updates"]
        API["ExecutionController<br/>REST API"]
    end
    
    ExecutionRoot --> Tabs
    FlowRoot --> Tabs
    Tabs --> Overview
    Tabs --> TopologyExec
    Tabs --> Gantt
    Tabs --> Logs
    Tabs --> Outputs
    
    TopologyExec --> SSE
    ExecutionRoot --> SSE
    ExecStore --> API
```

**Sources:** [ui/src/components/executions/ExecutionRoot.vue:1-33](), [ui/src/components/flows/FlowRoot.vue:1-29](), [ui/src/components/Tabs.vue:1-66]()

---

## Root Components and the Tabs System

### FlowRoot and ExecutionRoot Components

The execution monitoring distinguishes two main root components for scope:

- **FlowRoot.vue**: Manages flow-scoped views including flow definition, triggers, executions list, and metrics. It initializes with the `useFlowRoot` composable, sets up lifecycle hooks, and provides tab configuration [ui/src/components/flows/FlowRoot.vue:1-29]().

- **ExecutionRoot.vue**: Handles detailed views of a single execution instance. It uses the `useExecutionRoot` composable to load execution data, set up SSE for live updates, and provide tab structure [ui/src/components/executions/ExecutionRoot.vue:1-29]().

Both components render a top bar (e.g., `FlowRootTopBar.vue` or `ExecutionRootTopBar.vue`) and the dynamic `Tabs.vue` component for displaying multiple panels [ui/src/components/executions/ExecutionRoot.vue:2-8](), [ui/src/components/flows/FlowRoot.vue:2-11]().

### Tabs.vue: Dynamic Tab Panel

The `Tabs.vue` component manages the tab navigation and content display:

- Accepts an array of `Tab` objects describing each tab's `name`, `title`, and the component rendered within the tab [ui/src/components/Tabs.vue:77-169]().

- Supports both horizontal tab bars (`KsTabs`) and vertical layouts depending on props.

- Handles embedded tabs and router-view driven tabs for dynamic routing-based content [ui/src/components/Tabs.vue:10-65]().

- Fires a `changed` event on tab switch, enabling parent components to react accordingly.

This flexible tab system centralizes execution monitoring views and allows smooth user navigation between related content panes.

**Sources:** [ui/src/components/flows/FlowRoot.vue:2-29](), [ui/src/components/executions/ExecutionRoot.vue:2-8](), [ui/src/components/Tabs.vue:1-66]()

---

## Topology Visualization

The `Topology.vue` component renders a live graphical representation of the flow’s execution state:

- It leverages the `useExecutionsStore` to load an "augmented" graph combining static flow structure and dynamic runtime task statuses [ui/src/components/executions/Topology.vue:50-120]().

- The graph is rendered with a `LowCodeEditor` component that supports zoom, pan, and task nodes visualization [ui/src/components/inputs/LowCodeEditor.vue:180-200]().

- Support for expanding subflows in execution context is provided — when a subflow node is expanded, a new SSE connection is opened to receive live updates for that sub-execution [ui/src/components/executions/Topology.vue:110-165]().

- To keep UI responsive, execution data updates from SSE are throttled (with a 500ms debounce) to minimize excessive DOM updates and CPU usage [ui/src/components/executions/Topology.vue:55-75]().

```mermaid
graph LR
    subgraph "Topology Space"
        TaskNode["Task Node"]
        StateBadge["Status Badge"]
    end
    
    subgraph "Code Entity Space"
        LowCodeEditor["LowCodeEditor.vue"]
        ExecStore["useExecutionsStore.loadAugmentedGraph()"]
        SSE["Topology.addSSE()"]
    end
    
    TaskNode --- LowCodeEditor
    StateBadge --- ExecStore
    SSE --> StateBadge
```

**Sources:** [ui/src/components/executions/Topology.vue:50-170](), [ui/src/components/inputs/LowCodeEditor.vue:185-200]()

---

## Gantt Chart Visualization

The `Gantt.vue` component provides a timeline view of execution task runs, showing their duration and concurrency:

- Uses `DynamicScroller` for virtual scrolling over large task run sets, ensuring efficient rendering [ui/src/components/executions/Gantt.vue:70-90](). 

- For each task run, renders horizontal bars sized relative to their duration on the timeline, colored by execution state (e.g., running, success, failed) with optional striped animations during active runs [ui/src/components/executions/Gantt.vue:80-110]().

- Displays task labels, attempts count, and supports layout modes (vertical or horizontal).

- Supports task selection, triggering display of detailed logs and outputs for the selected tasks.

This view is critical for identifying bottlenecks and concurrency patterns during an execution.

**Sources:** [ui/src/components/executions/Gantt.vue:1-115]()

---

## Log Viewing and Real-time Streaming

### Logs.vue: Log Viewer Component

Logs are crucial for debugging executions. The `Logs.vue` component supports:

- Dynamic filtering via `KSFilter` including log level, text search, and timestamps [ui/src/components/executions/Logs.vue:3-25]().

- Virtualized log rendering by the `DynamicScroller` and `DynamicScrollerItem` to handle large volumes without performance loss [ui/src/components/executions/Logs.vue:60-95]().

- A compact view that groups logs by task runs and attempts, or a raw detailed view with ANSI escape sequences converted to HTML for colorized output.

- The `LogLevelNavigator` component allows quick navigation between logs of a particular level (INFO, WARN, ERROR).

### TaskRunDetails.vue: Per TaskRun Log Grouping

This component displays logs organized by `TaskRun` and individual attempts to facilitate focused debugging:

- Supports toggling visibility of individual attempts (retries) with `toggleShowAttempt` and swapping displayed attempts via `swapDisplayedAttempt` events [ui/src/components/logs/TaskRunDetails.vue:20-60]().

- Downloads for log files and grouping similar lines for collapsed view are also handled here.

### Real-Time Updates with SSE

Both `Logs.vue` and `TaskRunDetails.vue` utilize SSE connections handled in `useExecutionsStore` to receive live logs streamed during execution:

- The store method `followExecution` subscribes to SSE streams and updates local observable state.

- Components respond to these reactive updates, dynamically appending logs without needing full reload.

```mermaid
graph TD
    ExecutionRoot["ExecutionRoot.vue"] -->|SSE connection| SSE["SSE Stream"]
    SSE -->|Event updates| ExecutionsStore["useExecutionsStore"]
    ExecutionsStore -->|Reactive state| LogsVue["Logs.vue / TaskRunDetails.vue"]
    LogsVue -->|UI| User["User View"]
```

**Sources:** [ui/src/components/executions/Logs.vue:1-100](), [ui/src/components/logs/TaskRunDetails.vue:1-85](), [ui/src/components/logs/LogLine.vue:1-54](), [ui/src/stores/executions.ts]()

---

## Metrics Display

Metrics aggregated during execution are shown in specific UI elements:

- The `FlowMetrics.vue` component (tab under `FlowRoot`) displays metrics aggregated at the flow level.

- Individual task run metrics are surfaced in the `TaskRunLine.vue` dropdowns as counters and timers emitted during execution [ui/src/components/executions/TaskRunLine.vue:80-90]().

These metrics enable users to analyze performance and resource usage.

**Sources:** [ui/src/components/flows/FlowMetrics.vue:10-40](), [ui/src/components/executions/TaskRunLine.vue:80-90](), [ui/src/components/flows/FlowRoot.vue:25-29]()

---

## Outputs and Variables Browser

The `Wrapper.vue` component under the outputs namespace provides hierarchical browsing for all data produced during execution:

- Uses a cascader panel (`KsCascaderPanel`) to navigate nested outputs by task and output key [ui/src/components/executions/outputs/Wrapper.vue:6-14]().

- The `VarValue.vue` component renders output values:

  - Detects if a value represents a file using `isFileValid` computed property, and fetches file size and metadata from the backend [ui/src/components/executions/VarValue.vue:95-165]().

  - Displays complex JSON/YAML outputs with a read-only Monaco editor.

- Includes debug expression panels where users can input Pebble expressions and test them against the current execution context (`onDebugExpression`) [ui/src/components/executions/outputs/Wrapper.vue:75-120]().

```mermaid
graph TD
    Wrapper["Wrapper.vue (outputs)"] --> VarValue["VarValue.vue"]
    VarValue --> InternalStorage["InternalStorage kestra:/// URI resolution"]
    VarValue -.-> FileMetas["ExecutionsAPI.fileMetadatasFromExecution()"]
```

**Sources:** [ui/src/components/executions/outputs/Wrapper.vue:1-146](), [ui/src/components/executions/VarValue.vue:90-165]()

---

## Real-Time Updates and Event Handling

Real-time execution updates are driven by SSE connections:

- The stores responsible for executions (`useExecutionsStore`) manage SSE lifecycle, subscribing and unsubscribing to live update streams from the backend.

- When execution state changes arrive, throttling mechanisms prevent excessive UI renders ([Topology.vue: throttledExecutionUpdate]) and updates propagate to components through reactive Pinia stores.

- The tab components respond to these state changes automatically due to Vue’s reactivity system, refreshing visualizations, logs, and metrics without user intervention.

This architecture ensures a responsive and live user interface to monitor executions as they progress.

---

# Summary

The execution monitoring feature in Kestra frontend comprises:

- Root containers (`FlowRoot.vue` and `ExecutionRoot.vue`) managing context scopes.

- A dynamic tab system (`Tabs.vue`) for flexible layout and navigation.

- Visualization components such as `Topology.vue`, `Gantt.vue`, and log viewers supporting live and filtered views.

- Real-time SSE streaming integrated into the stores to provide immediate feedback.

- Output browsing and variable resolution for execution data inspection.

These components collectively provide a comprehensive and interactive observability platform for workflow executions.

# Full Component-Entity Mapping Diagrams

```mermaid
%% Diagram: Execution Monitoring Natural Language to Code Entities
graph LR
    ExecutionRoot["ExecutionRoot (exec context)"]
    FlowRoot["FlowRoot (flow context)"]
    Tabs["Tabs.vue (Tabs system)"]

    ExecutionRoot --> Tabs
    FlowRoot --> Tabs

    Tabs --> Overview["Overview.vue"]
    Tabs --> Topology["Topology.vue"]
    Tabs --> Gantt["Gantt.vue"]
    Tabs --> Logs["Logs.vue"]
    Tabs --> Outputs["Wrapper.vue (outputs)"]

    ExecStore["useExecutionsStore"]
    FlowStore["useFlowStore"]

    Topology --> ExecStore
    Logs --> ExecStore
    Overview --> FlowStore
    Outputs --> ExecStore

    SSE["SSE real-time updates"] -.-> ExecStore

    API["ExecutionController REST API"] --> ExecStore
```

```mermaid
%% Diagram: Topology Visualization Data Flow to UI Entities
graph TD
    TaskNode["Task Node (execution state)"]
    StatusBadge["Status Badge (state color)"]

    LowCodeEditor["LowCodeEditor.vue"]
    ExecStore["useExecutionsStore.loadAugmentedGraph()"]
    SSE["Topology.addSSE()"]

    TaskNode --> LowCodeEditor
    StatusBadge --> ExecStore
    SSE --> StatusBadge
```

---

# References

- [ui/src/components/flows/FlowRoot.vue:1-29]()
- [ui/src/components/executions/ExecutionRoot.vue:1-30]()
- [ui/src/components/Tabs.vue:1-66]()
- [ui/src/components/executions/Topology.vue:50-170]()
- [ui/src/components/inputs/LowCodeEditor.vue:185-200]()
- [ui/src/components/executions/Gantt.vue:1-115]()
- [ui/src/components/executions/Logs.vue:1-100]()
- [ui/src/components/logs/TaskRunDetails.vue:1-85]()
- [ui/src/components/logs/LogLine.vue:1-54]()
- [ui/src/components/executions/TaskRunLine.vue:80-90]()
- [ui/src/components/flows/FlowMetrics.vue:10-40]()
- [ui/src/components/executions/outputs/Wrapper.vue:1-146]()
- [ui/src/components/executions/VarValue.vue:90-165]()
- [ui/src/stores/executions.ts]()

---

# Page: Input Forms and Validation

# Input Forms and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java](core/src/main/java/io/kestra/core/docs/JsonSchemaCache.java)
- [core/src/main/java/io/kestra/core/models/flows/Input.java](core/src/main/java/io/kestra/core/models/flows/Input.java)
- [core/src/main/java/io/kestra/core/models/flows/Type.java](core/src/main/java/io/kestra/core/models/flows/Type.java)
- [core/src/main/java/io/kestra/core/models/flows/input/IonInput.java](core/src/main/java/io/kestra/core/models/flows/input/IonInput.java)
- [core/src/main/java/io/kestra/core/models/validations/ValidateConstraintViolation.java](core/src/main/java/io/kestra/core/models/validations/ValidateConstraintViolation.java)
- [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java](core/src/main/java/io/kestra/core/runners/FlowInputOutput.java)
- [core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java](core/src/test/java/io/kestra/core/docs/JsonSchemaCacheTest.java)
- [core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java](core/src/test/java/io/kestra/core/runners/FlowInputOutputTest.java)
- [core/src/test/java/io/kestra/core/runners/InputsTest.java](core/src/test/java/io/kestra/core/runners/InputsTest.java)
- [core/src/test/resources/flows/valids/inputs.yaml](core/src/test/resources/flows/valids/inputs.yaml)
- [ui/packages/design-system/src/components/Data/KsMarkdown/shikiHighlighter.ts](ui/packages/design-system/src/components/Data/KsMarkdown/shikiHighlighter.ts)
- [ui/packages/design-system/src/utils/state.ts](ui/packages/design-system/src/utils/state.ts)
- [ui/packages/design-system/tests/storybook/Form/KsEditor.stories.ts](ui/packages/design-system/tests/storybook/Form/KsEditor.stories.ts)
- [ui/plugins/consolidateChunks.js](ui/plugins/consolidateChunks.js)
- [ui/src/components/executions/ReplayWithInputs.vue](ui/src/components/executions/ReplayWithInputs.vue)
- [ui/src/components/flows/FlowRun.vue](ui/src/components/flows/FlowRun.vue)
- [ui/src/components/flows/TriggerFlow.vue](ui/src/components/flows/TriggerFlow.vue)
- [ui/src/components/flows/ValidationError.vue](ui/src/components/flows/ValidationError.vue)
- [ui/src/components/inputs/InputsForm.vue](ui/src/components/inputs/InputsForm.vue)
- [ui/src/utils/executionLabels.ts](ui/src/utils/executionLabels.ts)
- [ui/src/utils/flowUtils.ts](ui/src/utils/flowUtils.ts)
- [ui/src/utils/inputs.ts](ui/src/utils/inputs.ts)
- [ui/src/utils/submitTask.ts](ui/src/utils/submitTask.ts)
- [ui/tests/storybook/components/inputs/InputsForm.stories.jsx](ui/tests/storybook/components/inputs/InputsForm.stories.jsx)
- [ui/tests/storybook/components/no-code/components/tasks/TaskDict.stories.tsx](ui/tests/storybook/components/no-code/components/tasks/TaskDict.stories.tsx)
- [ui/tests/storybook/components/no-code/components/tasks/TaskObject.stories.tsx](ui/tests/storybook/components/no-code/components/tasks/TaskObject.stories.tsx)
- [ui/tests/storybook/components/no-code/components/tasks/TaskObjectField.stories.tsx](ui/tests/storybook/components/no-code/components/tasks/TaskObjectField.stories.tsx)
- [ui/tests/unit/components/dashboard/Markdown.spec.ts](ui/tests/unit/components/dashboard/Markdown.spec.ts)
- [ui/tests/unit/components/inputs/inputsFormLoader.spec.ts](ui/tests/unit/components/inputs/inputsFormLoader.spec.ts)
- [ui/tests/unit/utils/executionLabels.spec.ts](ui/tests/unit/utils/executionLabels.spec.ts)
- [ui/tests/unit/utils/inputs.spec.ts](ui/tests/unit/utils/inputs.spec.ts)
- [webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java](webserver/src/main/java/io/kestra/mcp/FlowToolSchemaMapper.java)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/PluginController.java)
- [webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java](webserver/src/test/java/io/kestra/mcp/FlowToolSchemaMapperTest.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/PluginControllerTest.java)
- [webserver/src/test/resources/flows/validateMultipleValidFlows.yaml](webserver/src/test/resources/flows/validateMultipleValidFlows.yaml)

</details>



The Input Forms and Validation system dynamically generates user input forms from flow input definitions and provides comprehensive validation on both the client and server sides. This system ensures that user-provided inputs conform to the required types, constraints, and dependencies before flow execution. The frontend `InputsForm.vue` Vue component renders the appropriate Element Plus form controls based on the flow input metadata, providing an interactive UI and client-side validation. The backend service `FlowInputOutput` handles server-side validation, type conversion, dependency evaluation, and secure file processing.

---

## System Architecture

Input forms and validation are implemented as a cooperative system spanning frontend and backend modules. The frontend dynamically renders forms from the flow's input schemas and performs optimistic client-side validation. Upon user interaction, the form asynchronously validates inputs via backend API calls, which perform strict validation and type resolution before execution.

The backend `FlowInputOutput` service is the core validation engine responsible for reading, parsing, typecasting, validating inputs, resolving input dependencies (`dependsOn`), rendering expressions with the current run context, and handling file uploads securely.

### Component Architecture Diagram

```mermaid
graph TB
    FlowRun["FlowRun.vue<br/>(Execution UI container)"]
    InputsForm["InputsForm.vue<br/>(Form renderer)"]
    inputsToFormData["inputsToFormData()<br/>(submitTask.js)<br/>Form conversion"]
    ExecutionController["ExecutionController<br/>(REST API endpoint)"]
    
    FlowInputOutput["FlowInputOutput<br/>(Core validation service)"]
    readData["readData()<br/>(File uploads decoding)"]
    resolveInputs["resolveInputs()<br/>(Dependency resolution)"]
    parseType["parseType()<br/>(Type conversion)"]
    
    Input["Input&lt;T&gt;<br/>(Abstract input base class)"]
    StringInput["StringInput"]
    SelectInput["SelectInput"]
    FileInput["FileInput"]
    MultiselectInput["MultiselectInput"]
    
    InputAndValue["InputAndValue<br/>(Input value with validation state)"]
    ResolvableInput["ResolvableInput<br/>(Mutable input wrapper)"]
    
    FlowRun --> InputsForm
    InputsForm --> inputsToFormData
    inputsToFormData --> ExecutionController
    ExecutionController --> FlowInputOutput
    
    FlowInputOutput --> readData
    FlowInputOutput --> resolveInputs
    FlowInputOutput --> parseType
    
    resolveInputs --> ResolvableInput
    ResolvableInput --> InputAndValue
    
    parseType --> Input
    Input --> StringInput
    Input --> SelectInput
    Input --> FileInput
    Input --> MultiselectInput
```

Sources: [ui/src/components/inputs/InputsForm.vue:1-320](), [ui/src/components/flows/FlowRun.vue:1-81](), [ui/src/utils/submitTask.js:1-37](), [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:58-75]()

---

## Frontend Form Generation

### InputsForm.vue: Dynamic Form Rendering

The `InputsForm.vue` component generates a dynamic form UI that adapts the input fields according to the flow input metadata. It supports all Kestra input types through an extensive set of corresponding Element Plus components or custom editors. It handles complex inputs (e.g., forms or multi-select), enforces required field rules, and provides UI affordances like copy-to-clipboard for inputs.

Key input types and their corresponding controls are:

| Input Type                       | Form Control                                     | Details and Code Lines |
|---------------------------------|-------------------------------------------------|-----------------------|
| `STRING`, `URI`, `EMAIL`         | Monaco-based inline editor (`KsEditor`)         | Lines 32-42           |
| `SELECT` (dropdown)              | `KsSelect` dropdown with options                 | Lines 43-66           |
| `SELECT` (radio buttons)         | `KsRadioGroup` with `KsRadio`                    | Lines 67-80           |
| `MULTISELECT`                   | `KsSelect` with `multiple` and tagging           | Lines 81-106          |
| `SECRET`                       | Password masked input (`KsInput` with type=password) | Lines 107-114         |
| `INT`                          | Numeric input with step=1 (`KsInputNumber`)      | Lines 115-125          |
| `FLOAT`                        | Numeric input with decimals (`KsInputNumber`)    | Lines 126-136          |
| `BOOL`                         | Switch toggle (`KsSwitch`)                        | Lines 137-143          |
| `DATETIME`                     | `KsDatePicker` with type `datetime`              | Lines 144-150          |
| `DATE`                         | `KsDatePicker` with type `date`                   | Lines 151-155 (truncated) |

Additionally, special circuit handling is present for file inputs and array inputs.

The form displays input labels, descriptions, tooltips, and validation statuses inline using the Element Plus `KsFormItem` mechanism, integrating third-party editors as needed.

Example excerpt for `STRING` input rendering:

```vue
<KsEditor
  v-if="input.type === 'STRING' || input.type === 'URI' || input.type === 'EMAIL'"
  v-model="inputsValues[input.id]"
  @update:model-value="onChange(input)"
  @confirm="onSubmit"
/>
```

The component also provides features such as drag-and-drop input reordering, copy-to-clipboard for input references, and inline hints.

Sources: [ui/src/components/inputs/InputsForm.vue:1-173]()

---

### Client-Side Validation Flow

Validation is triggered upon user input and engages a backend validation call through the `executionsStore`. The process is asynchronous and updates metadata state with validation errors or statuses. Validation rules for required fields are dynamically attached via the `requiredRules(input)` helper.

#### Validation Flow Diagram

```mermaid
graph LR
    UserInput["User changes value in form"]
    validateInputs["InputsForm.validateInputs()"]
    apiCall["executionsStore.validateExecution()"]
    updateMetadata["Update inputsMetaData with validation errors"]
    displayErrors["KsFormItem displays errors in UI"]
    
    UserInput --> validateInputs
    validateInputs --> apiCall
    apiCall --> updateMetadata
    updateMetadata --> displayErrors
```

Sources: [ui/src/components/inputs/InputsForm.vue:3-11](), [ui/src/components/flows/FlowRun.vue:12-22]()

---

### Form Data Processing for Submission

The method `inputsToFormData()` (in `submitTask.js`) converts the reactive Vue form model (JavaScript objects) into a format suitable for HTTP multipart requests. It properly formats dates, times, durations as strings, and handles file objects. This ensures backend compatibility for file uploads and specialized input types.

#### Data Conversion Highlights

- `DATETIME` values are converted to ISO8601 strings via `$moment(...).toISOString()`.
- `DATE` values formatted as `YYYY-MM-DD`.
- `TIME` values formatted as `HH:mm:ss`.
- File inputs are appended as raw `File` objects directly to FormData.

#### FormData Conversion Diagram

```mermaid
graph LR
    RawInputValues["Reactive Input Values (JS objects)"]
    inputsToFormData["inputsToFormData()"]
    TypeConversions["Apply type-specific conversions"]
    FormDataObj["Construct FormData object for upload"]

    RawInputValues --> inputsToFormData
    inputsToFormData --> TypeConversions
    TypeConversions --> FormDataObj
```

Sources: [ui/src/utils/submitTask.js:5-37]()

---

## Backend Validation Service

### FlowInputOutput: Core Input Handling Service

The `FlowInputOutput` class is a singleton injected service responsible for validating execution inputs on the server side. It is tightly integrated with storage for file uploads, expression evaluation, and secret encryption.

Dependencies include:

- `StorageInterface` for storing file uploads.
- `RunContextFactory` for expression rendering.
- Encryption configuration for handling encrypted secrets.
- `ReusableInputsExpander` for expanding reusable inputs.

Sources: [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:61-82]()

---

### Principal Methods

| Method                      | Description                                     | Return Type               |
|-----------------------------|------------------------------------------------|---------------------------|
| `validateExecutionInputs()` | Validates flow inputs for an execution preview. Reads form data, validates all input values (no file upload handling). | `Mono<List<InputAndValue>>` |
| `readExecutionInputs()`     | Reads and parses inputs including complete file upload handling, converts input values to appropriate types, expands reusable inputs. | `Mono<Map<String,Object>>`  |
| `resolveInputs()`           | Evaluates inputs against their dependencies and validation rules, applying expression rendering and producing a list of `InputAndValue` results with validation states. | `List<InputAndValue>`       |

---

### Validation Processing Flow

```mermaid
graph TD
    validateExec["validateExecutionInputs()"]
    readData["readData() - Read CompletedPart stream, parse inputs and files"]
    resolve["resolveInputs() - Evaluate dependencies and validate"]

    resolveInputValue["resolveInputValue()"]
    checkDependsOn["Check input dependsOn expression"]
    renderInput["RenderableInput.render()"]
    parseInputType["parseType() - Type cast inputs"]
    validateInput["Input.validate() - Input-specific validation"]

    InputAndValue["InputAndValue<br/>(Validated input + metadata)"]

    validateExec --> readData
    readData --> resolve
    resolve --> resolveInputValue

    resolveInputValue --> checkDependsOn
    resolveInputValue --> renderInput
    resolveInputValue --> parseInputType
    resolveInputValue --> validateInput
    resolveInputValue --> InputAndValue
```

---

### File Input Handling

The backend supports file inputs via `CompletedFileUpload` parts within the execution HTTP request. The `readData()` method processes these multipart uploads:

- Files are stored temporarily on the disk via `File.createTempFile()`.
- Then they are uploaded to the designated storage backend folder using `storageInterface.from()`.
- The input value is stored as a `kestra:///` URI referencing the remote stored file for use in downstream tasks.

This ensures secure and traceable handling of uploaded files linked to the execution context.

#### File Upload Storage Flow

```mermaid
graph TB
    CompletedFileUpload["CompletedFileUpload (multipart file)"]
    CheckInputId["Verify input ID matches known inputs"]
    CreateTempFile["Create temp file on disk"]
    UploadStorage["Upload file to storageInterface"]
    ReturnURI["Return storage URI as input value"]

    CompletedFileUpload --> CheckInputId
    CheckInputId --> CreateTempFile
    CreateTempFile --> UploadStorage
    UploadStorage --> ReturnURI
```

Sources: [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:125-165]()

---

## Input Type System

### Abstract Input Base and Type Hierarchy

All flow inputs extend the abstract class `Input<T>`, defined with Jackson polymorphic JSON type information. This base class declares an abstract `validate(T input)` method to be overridden per input type to implement specific validation rules.

The input type hierarchy includes types such as:

| Enum Type             | Java Class                  | Validation Focus                   |
|-----------------------|-----------------------------|----------------------------------|
| `STRING`              | `StringInput`                | Regex pattern validation          |
| `INT`                 | `IntInput`                   | Min/max integer bounds            |
| `FLOAT`               | `FloatInput`                 | Min/max float bounds              |
| `DATETIME`            | `DateTimeInput`              | After/before timestamps           |
| `DATE`                | `DateInput`                  | After/before dates                |
| `TIME`                | `TimeInput`                  | After/before times                |
| `FILE`                | `FileInput`                  | File extensions whitelist         |
| `SECRET`              | `SecretInput`                | Encryption constraints            |
| `SELECT`              | `SelectInput`                | Enumerated value list             |
| `MULTISELECT`         | `MultiselectInput`           | Enumerated multi-value list       |
| `ARRAY`               | `ArrayInput`                 | Validation of all elements        |
| `URI`                 | `URIInput`                   | URI format validation             |
| `EMAIL`               | `EmailInput`                 | Email format                      |
| `JSON`                | `JsonInput`                  | JSON format validation            |
| `YAML`                | `YamlInput`                  | YAML format validation            |
| `DURATION`            | `DurationInput`              | Min/max duration                  |
| `BOOL`                | `BoolInput`                  | Boolean value                    |

These classes also support other metadata such as `defaults`, `prefill`, `dependsOn`, and `displayName`.

---

### Input Base Class Properties

| Property    | Type                          | Description                             |
|-------------|-------------------------------|---------------------------------------|
| `id`        | `String`                      | Unique input identifier; must match regex `"^[a-zA-Z0-9][.a-zA-Z0-9_-]*"` |
| `type`      | `Type` (enum)                 | The input's type (e.g. `STRING`, `INT`) |
| `required`  | `Boolean` (default `true`)    | Whether input is mandatory             |
| `defaults`  | `Property<T>`                 | Optional default expression/value     |
| `prefill`   | `Property<T>`                 | Suggested UI prefill value             |
| `dependsOn` | `DependsOn`                   | Conditional dependency expression     |
| `displayName`| `String`                     | Human-friendly label for UI            |

The method `expandToLeaves()` expands `FormInput` group inputs into dotted leaf paths to flatten the structure for UI rendering and backend consumption.

Sources: [core/src/main/java/io/kestra/core/models/flows/Input.java:25-156]()

---

## Error Handling and Display Patterns

### Frontend Error Display in InputsForm.vue

Validation errors returned from the backend are wired into UI indicators on a per-input basis. The helper function `inputError(input.id)` maps input IDs to error messages, which are then shown as inline validation messages in `KsFormItem`.

The validation status badges and tooltips are rendered to provide clear feedback on errors, warnings, or informational messages.

Sources: [ui/src/components/inputs/InputsForm.vue:9-11]()

---

### AI-assisted Error Resolution

The Kestra frontend includes an AI Copilot integration to help resolve flow validation errors, particularly during flow creation or update:

- The component `ErrorToastContainer.vue` monitors errors globally and detects when the user is on a flow create/update page.
- It offers a **Fix with AI** option, which uses the error details and validation items to build a detailed prompt for the AI system.
- This prompt is stored in session storage and then triggers opening the AI Copilot interface for guided error correction.

This pattern streamlines user recovery from complex validation failures by leveraging AI suggestions.

Sources: [ui/src/components/ErrorToast.vue:115-131](), [ui/src/components/ErrorToastContainer.vue:1-103]()

---

# Summary

The Inputs and Validation system in Kestra provides a sophisticated full-stack solution for declarative flow input forms, real-time client and server validations, secure handling of uploaded files, and extensible input type architectures. Frontend components render rich input widgets with live feedback, while backend core services ensure strict type conformity and robust validation, enabling reliable and user-friendly flow execution experiences.

---

# Appendix: Relationship Mapping Between Natural Language and Code Entities

```mermaid
graph LR
    A["User fills flow input form"]
    B["InputsForm.vue component"]
    C["Element Plus form controls (KsInput, KsSelect, KsEditor, etc.)"]
    D["Inputs metadata from backend (flow.inputs)"]
    E["User input model (Vue reactive)"]
    F["inputsToFormData() in submitTask.js"]
    G["ExecutionController REST API"]
    H["FlowInputOutput.java"]
    I["readData() method (file upload parsing)"]
    J["resolveInputs() method (dependency + validation)"]
    K["Input subclasses (StringInput, FileInput, etc.)"]
    L["InputAndValue records"]
    
    A --> B
    B --> C
    D --> B
    B --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    J --> K
    J --> L
```

```mermaid
graph LR
    "Input Type (STRING, FILE, SELECT)" --> "Input Java Classes (StringInput, FileInput, SelectInput)"
    "Flow Definition (YAML inputs)" --> "Input subclasses"
    "User Input (Vue model)" --> "FormData (inputsToFormData)"
    "REST API (ExecutionController)" --> "FlowInputOutput service"
    "File Upload (CompletedFileUpload)" --> "readData() in FlowInputOutput"
    "Validation Errors (InputAndValue)" --> "Error Display (InputsForm, ValidationMessages)"
    "AI Copilot Prompt" --> "ErrorToastContainer.vue" --> "AI Service"
```

Sources: [ui/src/components/inputs/InputsForm.vue:1-320](), [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java:58-165](), [ui/src/utils/submitTask.js:1-37]()

---

# References

- `InputsForm.vue` — dynamic form rendering, client-side validation, and error display [ui/src/components/inputs/InputsForm.vue]()
- `FlowInputOutput.java` — input reading, type conversion, validation, file upload handling server-side [core/src/main/java/io/kestra/core/runners/FlowInputOutput.java]()
- `Input.java` — input type abstract base and input type mapping [core/src/main/java/io/kestra/core/models/flows/Input.java]()
- `submitTask.js` — form data conversion for submission [ui/src/utils/submitTask.js]()
- `FlowRun.vue` — integration of InputsForm in the execution UI [ui/src/components/flows/FlowRun.vue]()
- `ErrorToastContainer.vue` and `ErrorToast.vue` — error display and AI copilot integration [ui/src/components/ErrorToastContainer.vue](), [ui/src/components/ErrorToast.vue]()

---

# Page: Flow Creation and Playground

# Flow Creation and Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/AGENTS.md](ui/AGENTS.md)
- [ui/src/components/Tabs.vue](ui/src/components/Tabs.vue)
- [ui/src/components/admin/triggers/TriggersManage.vue](ui/src/components/admin/triggers/TriggersManage.vue)
- [ui/src/components/executions/ExecutionRoot.vue](ui/src/components/executions/ExecutionRoot.vue)
- [ui/src/components/executions/Executions.vue](ui/src/components/executions/Executions.vue)
- [ui/src/components/executions/Gantt.vue](ui/src/components/executions/Gantt.vue)
- [ui/src/components/executions/Logs.vue](ui/src/components/executions/Logs.vue)
- [ui/src/components/executions/TaskRunLine.vue](ui/src/components/executions/TaskRunLine.vue)
- [ui/src/components/executions/Topology.vue](ui/src/components/executions/Topology.vue)
- [ui/src/components/filter/configurations/namespacesFilter.ts](ui/src/components/filter/configurations/namespacesFilter.ts)
- [ui/src/components/flows/FlowCreate.vue](ui/src/components/flows/FlowCreate.vue)
- [ui/src/components/flows/FlowMetrics.vue](ui/src/components/flows/FlowMetrics.vue)
- [ui/src/components/flows/FlowPlayground.vue](ui/src/components/flows/FlowPlayground.vue)
- [ui/src/components/flows/FlowRoot.vue](ui/src/components/flows/FlowRoot.vue)
- [ui/src/components/flows/FlowTriggers.vue](ui/src/components/flows/FlowTriggers.vue)
- [ui/src/components/flows/Flows.vue](ui/src/components/flows/Flows.vue)
- [ui/src/components/flows/blueprints/BlueprintCard.vue](ui/src/components/flows/blueprints/BlueprintCard.vue)
- [ui/src/components/flows/blueprints/BlueprintDetailView.vue](ui/src/components/flows/blueprints/BlueprintDetailView.vue)
- [ui/src/components/flows/blueprints/BlueprintEmbedView.vue](ui/src/components/flows/blueprints/BlueprintEmbedView.vue)
- [ui/src/components/flows/blueprints/BlueprintListRow.vue](ui/src/components/flows/blueprints/BlueprintListRow.vue)
- [ui/src/components/flows/blueprints/BlueprintOverview.vue](ui/src/components/flows/blueprints/BlueprintOverview.vue)
- [ui/src/components/inputs/FlowPlaygroundToggle.vue](ui/src/components/inputs/FlowPlaygroundToggle.vue)
- [ui/src/components/inputs/PlaygroundRunTaskButton.vue](ui/src/components/inputs/PlaygroundRunTaskButton.vue)
- [ui/src/components/kv/KVTable.vue](ui/src/components/kv/KVTable.vue)
- [ui/src/components/logs/LogLevelNavigator.vue](ui/src/components/logs/LogLevelNavigator.vue)
- [ui/src/components/logs/LogLine.vue](ui/src/components/logs/LogLine.vue)
- [ui/src/components/logs/LogsWrapper.vue](ui/src/components/logs/LogsWrapper.vue)
- [ui/src/components/logs/TaskRunDetails.vue](ui/src/components/logs/TaskRunDetails.vue)
- [ui/src/components/namespaces/utils/useHelpers.ts](ui/src/components/namespaces/utils/useHelpers.ts)
- [ui/src/components/plugins/BlueprintIconStack.vue](ui/src/components/plugins/BlueprintIconStack.vue)
- [ui/src/components/plugins/PluginGroup.vue](ui/src/components/plugins/PluginGroup.vue)
- [ui/src/components/secrets/SecretsTable.vue](ui/src/components/secrets/SecretsTable.vue)
- [ui/src/composables/useBlueprintPlugins.ts](ui/src/composables/useBlueprintPlugins.ts)
- [ui/src/override/components/flows/blueprints/Blueprints.vue](ui/src/override/components/flows/blueprints/Blueprints.vue)
- [ui/src/override/components/namespaces/Namespaces.vue](ui/src/override/components/namespaces/Namespaces.vue)
- [ui/src/override/components/namespaces/useTabs.ts](ui/src/override/components/namespaces/useTabs.ts)
- [ui/src/stores/executions.ts](ui/src/stores/executions.ts)
- [ui/src/stores/flow.ts](ui/src/stores/flow.ts)
- [ui/src/stores/playground.ts](ui/src/stores/playground.ts)
- [ui/src/stores/plugins.ts](ui/src/stores/plugins.ts)
- [ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx](ui/tests/storybook/components/logs/TaskRunDetails.stories.tsx)
- [ui/tests/unit/composables/useBlueprintPlugins.spec.ts](ui/tests/unit/composables/useBlueprintPlugins.spec.ts)
- [ui/tests/unit/stores/flowDraftSave.spec.ts](ui/tests/unit/stores/flowDraftSave.spec.ts)
- [ui/tests/unit/stores/pluginsInstalledTypes.spec.ts](ui/tests/unit/stores/pluginsInstalledTypes.spec.ts)

</details>



This document details the workflow for flow creation using `FlowCreate.vue` in the Kestra frontend and the integrated Playground system for flow testing with advanced replay capabilities. It explains how flows are initialized from various sources including blueprints, copy or onboarding, and how the playground enables interactive task runs with breakpoint support and execution optimization. Implementation specifics, state management, and user interface components are covered.

---

## Flow Creation System

The flow creation process is centralized in the `FlowCreate.vue` component. This component serves as the unified entry point for creating new flows either from scratch, from blueprints, by copying existing flows, or through guided onboarding.

### Flow Creation Initialization

The key function `setupFlow()` within `FlowCreate.vue` orchestrates flow initialization based on query parameters in the router URL.

The following diagram illustrates how various user actions lead to flow initialization in the `FlowCreate.vue` component:

```mermaid
graph TB
    ["User action"] --> ["FlowCreate.vue: setupFlow()"]
    
    subgraph Creation Sources
        N["New Flow (no params)"]
        B["Blueprint (blueprintId param)"]
        C["Copy Existing (copy=true param)"]
        G["Guided Onboarding (onboarding=guided)"]
        I["Inline Blueprint (blueprintSourceYaml param)"]
    end
    
    subgraph Blueprint Resolution
        CB["Community Blueprint (getBlueprintSource())"]
        FB["Custom Blueprint (getFlowBlueprint())"]
        I
    end
    
    subgraph Store State
        FS["flowStore.flow set"]
        IC["initYamlSource()"]
        VF["validateFlow()"]
        MPE["MultiPanelFlowEditorView"]
    end
    
    ["FlowCreate.vue: setupFlow()"] --> N --> FS
    ["FlowCreate.vue: setupFlow()"] --> B --> CB --> FS
    B --> FB --> FS
    B --> I --> FS
    ["FlowCreate.vue: setupFlow()"] --> C --> FS
    ["FlowCreate.vue: setupFlow()"] --> G --> FS
    
    FS --> IC --> VF --> MPE
```

- The flow is initialized based on URL query parameters:
  - `blueprintId` triggers blueprint fetching.
  - `copy=true` initializes from an existing flow source.
  - `onboarding=guided` creates an empty flow with a hint comment.
  - Default path creates a new flow with randomly generated ID and default namespace.

Source namespaces are resolved in priority order: URL query `namespace`, user default namespace, first permitted namespace, fallback `"company.team"`.

**Sources:** [ui/src/components/flows/FlowCreate.vue:36-98](), [ui/src/stores/flow.ts:156-158]()

---

### Flow YAML Source Determination

The YAML source content that initializes the editor depends on the creation method:

| Creation Source      | Query Parameter         | YAML Source                                                    |
|---------------------|------------------------|----------------------------------------------------------------|
| New Flow            | None                   | Default YAML template with generated random ID                 |
| Blueprint           | `blueprintId`          | Blueprint YAML via API (`getBlueprintSource()` or `getFlowBlueprint()`) or inline YAML param |
| Copy Existing       | `copy=true`            | Current `flowStore.flow.source` (the flow being copied)        |
| Guided Onboarding   | `onboarding=guided`    | Empty flow with a hint comment                                  |
| Inline Blueprint    | `blueprintSourceYaml`  | Decoded YAML string from parameter                              |

The function `getRandomID()` generates a random flow ID if none is provided. The chosen source YAML is set in `flowStore.flow.source` to display in the editor.

**Sources:** [ui/src/components/flows/FlowCreate.vue:36-98]()

---

### Blueprint Source Integration

Blueprints can come from three main sources integrated through the blueprint store (`useBlueprintsStore`):

```mermaid
graph LR
    ["FlowCreate.vue"] --> ["Blueprint Types"]

    subgraph Blueprint Types
        CB["Community Blueprints (api.kestra.io)"]
        FB["Custom Blueprints (Backend API)"]
        IY["Inline YAML (Query param)"]
    end

    subgraph Blueprint Store Functions
        GBS["getBlueprintSource() - community source"]
        GFB["getFlowBlueprint() - custom source"]
    end

    CB --> GBS --> FlowYAML["Flow YAML"]
    FB --> GFB --> FlowYAML
    IY --> FlowYAML
```

- Community blueprints are fetched from API endpoints via `getBlueprintSource()`.
- Custom blueprints use `getFlowBlueprint()` to retrieve full flow blueprint YAML.
- Inline YAML can directly provide blueprint content.

This mechanism allows flexibility to import blueprints from external or internal sources or direct inline definitions.

**Sources:** [ui/src/components/flows/FlowCreate.vue:62-70](), [ui/src/override/components/flows/blueprints/Blueprints.vue:13-28]()

---

### Flow Creation State and Save Outcome

The flow creation process manages state through the Pinia `useFlowStore`. When a flow is saved during creation (`flowStore.isCreating` is `true`), the following process occurs:

```mermaid
graph TB
    FS["flowStore.saveAll()"] --> CChange["Check YAML changes"]
    CChange --> CError["Check Validation Errors"]

    subgraph Save Process
        SWOG["saveWithoutRevisionGuard()"]
        POST["POST /api/v1/flows"]
    end

    CError --> SWOG --> POST
    POST --> Decision["Redirect or saved?"]
    Decision -- redirect_to_update --> Push["router.push to flows/update"]
    Decision -- saved --> End["Save complete"]
```

- The save function checks for changes and validation errors before committing.
- Saves are handled with optimistic concurrency, possibly triggering flow editor redirect.
- The `FlowSaveOutcome` returned can be `"saved"`, `"redirect_to_update"`, `"blocked"`, or `"no_op"`.
- Confirmation dialogs appear if saving outdated revisions.

**Sources:** [ui/src/stores/flow.ts:140-152](), [ui/src/stores/flow.ts:160-172]()

---

## Playground System Architecture

The Playground enables interactive testing of flows and individual tasks inline within the editor. It maintains execution history and uses graph analysis for breakpoints and replay optimization.

### Playground Store Management (`usePlaygroundStore`)

The playground state is encapsulated in a Pinia store which tracks execution data, enabled state, and task mappings.

```mermaid
graph TB
    subgraph Playground State
        ENABLED["enabled (ref<boolean>) with localStorage persistence"]
        EXECUTIONS["executions (Ref<ExecutionWithGraph[]>) - History"]
        LATEST["latestExecution (computed) = executions[0]"]
        READY["readyToStart (ref<boolean>) - Execution readiness"]
        MAP["taskIdToTaskRunIdMap (Map<string,string>)"]
    end

    subgraph URL Sync
        USEURL["useUrlSearchParams() watches enabled"]
        WATCHENABLED["watch(enabled) sets URL param 'playground=on'"]
    end

    subgraph Execution Flow
        RUNUNTIL["runUntilTask(taskId, runDownstreamTasks)"]
        GETNEXT["getNextTaskIds() - Calculate breakpoints"]
        REPLAYORTRIGGER["replayOrTriggerExecution()"]
    end

    ENABLED --> WATCHENABLED --> USEURL
    RUNUNTIL --> GETNEXT --> REPLAYORTRIGGER
    REPLAYORTRIGGER --> EXECUTIONS --> LATEST --> READY
```

- The enabled flag persists in local storage under `"editorPlayground"` and syncs to the URL query.
- Executions array stores past runs used to optimize replays.
- The mapping `taskIdToTaskRunIdMap` relates task IDs in the current flow to task run IDs from existing executions.
- Ready flag indicates if a new execution can start.

**Sources:** [ui/src/stores/playground.ts:23-37](), [ui/src/stores/playground.ts:60-64](), [ui/src/stores/playground.ts:164-192]()

---

### Execution Control: runUntilTask and Breakpoints

The playground allows running the flow until a specific task with optional downstream task execution by computing breakpoints:

```mermaid
graph TB
    RUNUNTIL["runUntilTask(taskId)"]
    LOADGRAPH["Load Flow Graph"]
    FINDNODE["Find task node in graph"]
    NEXTNODES["getNextTaskNodes() - Downstream nodes"]
    MAPTOIDS["Map downstream nodes to task IDs"]
    TRIGGER["triggerExecution(flow, breakpoints)"]
    
    RUNUNTIL --> LOADGRAPH --> FINDNODE --> NEXTNODES --> MAPTOIDS --> TRIGGER
```

- Breakpoints are set as IDs of tasks downstream of the target task.
- Execution halts as soon as those breakpoints are reached.
- This breakpoint system supports precise control over flow run scope.

**Sources:** [ui/src/stores/playground.ts:142-162](), [ui/src/stores/executions.ts:231-242]()

---

### Replay vs Trigger Optimization

The `replayOrTriggerExecution()` function decides whether to replay a previous execution or trigger a fresh new execution:

#### Conditions to Replay
1. Previous executions exist in `executions` store.
2. The current flow and inputs are unchanged compared to the last execution's revision.
3. The flow tasks up to the breakpoint task are structurally identical (`VueFlowUtils.areTasksIdenticalInGraphUntilTask()`).
4. Task run ID available for the target task in `taskIdToTaskRunIdMap`.

If all are met, the playground calls `executionsStore.replayExecution()` passing the last execution and breakpoint taskRunId, minimizing redundant run.

#### Otherwise
Triggers a new execution via `triggerExecution()` with optional breakpoints set.

```mermaid
graph TB
    CHECKS["Check replay conditions"]
    REPLAY["Call executionsStore.replayExecution()"]
    TRIGGER["Call triggerExecution()"]

    CHECKS -->|If all true| REPLAY
    CHECKS -->|Otherwise| TRIGGER
```

This approach reduces load by leveraging prior runs when flow state is unchanged.

**Sources:** [ui/src/stores/playground.ts:99-140](), [ui/src/stores/playground.ts:75-97](), [ui/src/stores/executions.ts:231-242]()

---

### Execution Streaming and File Explorer Refresh

The playground listens for execution state changes to update UI components and refresh file explorers when executions complete:

- Uses Server-Sent Events (SSE) via `executionsStore.waitForStateChange()` to auto-update execution state.
- Watches `latestExecution.state.current` for terminal states to trigger file tree reloads.

**Sources:** [ui/src/stores/playground.ts:173-192](), [ui/src/stores/executions.ts:279-284]()

---

## Playground User Interface

Playground UI components integrate tightly with the editor, providing controls and viewing of execution output inline.

### Components Overview

| Component                   | Description                                                | Source                                      |
|----------------------------|------------------------------------------------------------|---------------------------------------------|
| `FlowPlaygroundToggle.vue` | Toggle switch to enable/disable playground mode in editor | `ui/src/components/inputs/FlowPlaygroundToggle.vue` |
| `PlaygroundRunTaskButton.vue` | Dropdown button with "Run this task" or "Run task and downstream" options | `ui/src/components/inputs/PlaygroundRunTaskButton.vue` |
| `FlowPlayground.vue`        | Container rendering playground execution outputs: logs, Gantt chart, outputs | `ui/src/components/flows/FlowPlayground.vue` |

- These are embedded within the flow editor UI.
- Buttons interact with the playground store to start targeted runs.
- The result components render execution outputs live.

**Sources:** `ui/src/components/inputs/EditorButtonsWrapper.vue`, `ui/src/stores/playground.ts`

---

# Summary Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Flow Creation Natural to Code Mapping

```mermaid
graph LR
    UI("User Action in UI") --> FC["FlowCreate.vue: setupFlow()"]
    FC -->|Creates/Loads flow YAML| FS["flowStore.flow"]
    FS --> FV["Flow Validations (FlowStore)"]
    FC --> BP["Blueprint APIs"]
    BP --> CBR["getBlueprintSource() (community blueprints)"]
    BP --> FBR["getFlowBlueprint() (custom blueprints)"]
    
    FS --> ME["MultiPanelFlowEditor Component"]
    
    UI ---|Namespace from URL or Store| NS["Namespace Resolution Logic"]
```

### Diagram 2: Playground Execution Workflow Natural to Code Mapping

```mermaid
graph TD
    UI("Playground UI Button Click") --> PS["usePlaygroundStore: runUntilTask()"]
    PS --> BT["Calculate breakpoints via getNextTaskIds()"]
    BT --> EXEC["replayOrTriggerExecution() Determines replay or trigger"]
    EXEC --> REP["executionsStore.replayExecution()"]
    EXEC --> TRIG["Trigger new execution"]
    
    PS --> ST["Stores execution history in playground.executions"]
    ST --> LEX["Computed latestExecution"]
    LEX --> UI2["UI updates for execution status and outputs"]
    
    PS --> URLSYNC["Synchronize enabled state to URL query param"]
```

---

# References

- Flow creation logic and blueprint integration in `FlowCreate.vue` [ui/src/components/flows/FlowCreate.vue:30-110]()
- Playground state and execution flow in `usePlaygroundStore` [ui/src/stores/playground.ts:20-210]()
- Playground execution replay vs trigger in `usePlaygroundStore` [ui/src/stores/playground.ts:90-140]()
- Execution replay implementation in executions store [ui/src/stores/executions.ts:230-260]()
- Flow save and validation in `useFlowStore` [ui/src/stores/flow.ts:130-180]()

---

This completes the documentation for Flow Creation and Playground in Kestra frontend, including detailed data flow, state management, key functions, and UI integration.

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/packages/design-system/src/components/Data/KsNewBadge.vue](ui/packages/design-system/src/components/Data/KsNewBadge.vue)
- [ui/packages/design-system/src/components/Navigation/KsSideBar/KsSideBarItem.vue](ui/packages/design-system/src/components/Navigation/KsSideBar/KsSideBarItem.vue)
- [ui/packages/design-system/src/components/Navigation/KsSideBar/KsSideBarSection.vue](ui/packages/design-system/src/components/Navigation/KsSideBar/KsSideBarSection.vue)
- [ui/packages/design-system/tests/storybook/Data/KsNewBadge.stories.ts](ui/packages/design-system/tests/storybook/Data/KsNewBadge.stories.ts)
- [ui/packages/design-system/tests/storybook/Navigation/KsSideBar.stories.ts](ui/packages/design-system/tests/storybook/Navigation/KsSideBar.stories.ts)
- [ui/packages/design-system/tests/units/Data/KsNewBadge.test.ts](ui/packages/design-system/tests/units/Data/KsNewBadge.test.ts)
- [ui/packages/design-system/tests/units/Navigation/KsSideBar.test.ts](ui/packages/design-system/tests/units/Navigation/KsSideBar.test.ts)
- [ui/src/components/admin/AdminItem.vue](ui/src/components/admin/AdminItem.vue)
- [ui/src/components/content/CardLogos.vue](ui/src/components/content/CardLogos.vue)
- [ui/src/components/content/ChildCard.vue](ui/src/components/content/ChildCard.vue)
- [ui/src/components/content/DownloadLogoPack.vue](ui/src/components/content/DownloadLogoPack.vue)
- [ui/src/components/content/ProseImg.vue](ui/src/components/content/ProseImg.vue)
- [ui/src/components/layout/RouteTabsSidebar.vue](ui/src/components/layout/RouteTabsSidebar.vue)
- [ui/src/components/settings/BasicSettings.vue](ui/src/components/settings/BasicSettings.vue)
- [ui/src/composables/useAdminTabs.ts](ui/src/composables/useAdminTabs.ts)
- [ui/src/stores/api.ts](ui/src/stores/api.ts)
- [ui/src/stores/bookmarks.ts](ui/src/stores/bookmarks.ts)
- [ui/src/stores/doc.ts](ui/src/stores/doc.ts)
- [ui/src/stores/featureSpotlight.ts](ui/src/stores/featureSpotlight.ts)
- [ui/src/stores/layout.ts](ui/src/stores/layout.ts)
- [ui/src/stores/routeTabs.ts](ui/src/stores/routeTabs.ts)
- [ui/src/utils/analytics/activation.spec.ts](ui/src/utils/analytics/activation.spec.ts)
- [ui/src/utils/analytics/activation.ts](ui/src/utils/analytics/activation.ts)
- [ui/src/utils/analytics/eventNaming.spec.ts](ui/src/utils/analytics/eventNaming.spec.ts)
- [ui/src/utils/analytics/eventNaming.ts](ui/src/utils/analytics/eventNaming.ts)
- [ui/src/utils/eventsRouter.ts](ui/src/utils/eventsRouter.ts)

</details>



This document describes the user settings and configuration interface within the Kestra frontend application. It covers the implementation and data flow around `BasicSettings.vue`, user preferences management (such as theme, language, and editor settings), namespace default configuration, the pending/original settings state pattern, as well as save confirmation and reset flows.

*Note:* Backend configuration (e.g., `application.yml`, environment variables) is documented separately. This page exclusively addresses frontend user-configurable settings.

---

## Overview

The Kestra frontend exposes a centralized settings UI via the component `BasicSettings.vue`. It allows users to configure:

- Operational defaults in workflow editing and execution behavior.
- Visual preferences including theme and editor appearance.
- Localization options like language, timezone, and date format.
- Namespace-wide default behavior for seamless user experience.
  
Settings persist locally in the browser via `localStorage`, ensuring customization remains across sessions.

Key features of the settings system include:

- **Pending/Original State Pattern:** Tracks working copies of settings separately from last saved states to detect unsaved changes.
- **Logical Blocks:** Settings are grouped visually and structurally (Configuration, Theme, Localization, Export).
- **Reset and Save Flows:** Users can reset categories to defaults and save all pending modifications.
- **Navigation Guards:** Prevent accidental loss of unsaved changes with confirmation dialogs.
- **Two-Way Binding:** Individual settings tie to dedicated components with update event handling.

**Sources:** [ui/src/components/settings/BasicSettings.vue:1-677]()

---

## Architecture

### Component Structure

The settings feature is primarily implemented inside `BasicSettings.vue`, which contains several subordinate UI components organized in blocks to categorize settings. The hierarchy is:

```mermaid
graph TB
    Settings["Settings.vue<br/>(Route Entry Point)"]
    BasicSettings["BasicSettings.vue<br/>(Main Controller)"]
    TopNavBar["TopNavBar<br/>(Save button, confirmation)"]
    Wrapper["Wrapper.vue<br/>(Layout container)"]
    Block1["Block<br/>(Configuration)"]
    Block2["Block<br/>(Theme)"]
    Block3["Block<br/>(Localization)"]
    Block4["Block<br/>(Export)"]
    Row["Row.vue<br/>(el-row wrapper)"]
    Column["Column.vue<br/>(el-col wrapper)"]

    Settings --> BasicSettings
    BasicSettings --> TopNavBar
    BasicSettings --> Wrapper
    Wrapper --> Block1
    Wrapper --> Block2
    Wrapper --> Block3
    Wrapper --> Block4
    Block1 --> Row
    Block2 --> Row
    Block3 --> Row
    Block4 --> Row
    Row --> Column

    Column --> NamespaceSelect["NamespaceSelect"]
    Column --> LogLevelSelector["LogLevelSelector"]
    Column --> KsSelect["KsSelect"]
    Column --> KsInputNumber["KsInputNumber"]
    Column --> KsSwitch["KsSwitch"]
    Column --> KsColorPicker["KsColorPicker"]
```

- **TopNavBar** presents a save button which is enabled when there are unsaved changes.
- Blocks group related settings with a heading and reset actions.
- Specialized selectors and inputs like `NamespaceSelect` and `LogLevelSelector` handle domain-specific options.

**Sources:**  
[ui/src/components/settings/BasicSettings.vue:294-337](), [ui/src/override/components/settings/Settings.vue:1-7](),  
[ui/src/components/settings/components/Wrapper.vue:1-16](), [ui/src/components/settings/components/block/Block.vue:1-29]()

---

## Settings Management

### Pending/Original State Pattern

Settings are managed via two reactive state objects:

- `originalSettings`: Reflects the last saved state of user preferences loaded from `localStorage`.
- `pendingSettings`: The user-editable copy, capturing all current modifications.

A computed property `hasUnsavedChanges` compares the JSON string representation of these to detect differences, enabling/disabling the save button and prompting confirmation on navigation.

```mermaid
graph LR
    LocalStorage["localStorage (Persistent Storage)"]
    Original["originalSettings (Saved State)"]
    Pending["pendingSettings (Editing State)"]
    Compare["hasUnsavedChanges (JSON comparison)"]

    LocalStorage -->|Load on init| Original
    LocalStorage -->|Load on init| Pending
    Pending -->|JSON.stringify comparison| Compare
    Original -->|JSON.stringify comparison| Compare
    Compare -->|true| SaveButton["Enable Save Button"]
    Compare -->|true| NavigationGuard["Show Leave Confirmation"]
    Pending -->|On Save| LocalStorage
    Pending -->|On Save| Original
```

Key methods include:

- `loadSettings()` — Load from `localStorage` to populate states on component creation.
- Event handlers for each individual setting update the `pendingSettings`.
- `saveAllSettings()` writes pending values to `localStorage` and updates `originalSettings`.
- Reset functions restore defaults into `pendingSettings`.

**Sources:** [ui/src/components/settings/BasicSettings.vue:372-434](), [ui/src/components/settings/BasicSettings.vue:438-464]()

---

### Settings Storage Keys and Defaults

Settings are stored in `localStorage` under specific keys or managed by stores/composables. Some use constants (e.g., `EDITOR_VIEW_TYPE`). Important settings and their storage details:

| Setting Key | Storage Location | Type | Default Value |
|-------------|------------------|------|---------------|
| `defaultNamespace` | via `defaultNamespace` composable | string | `undefined` |
| `defaultLogLevel` | `"defaultLogLevel"` | string | `"INFO"` |
| `logDisplay` | `"logDisplay"` | string | `"DEFAULT"` |
| `editorType` | `EDITOR_VIEW_TYPE` | string | `"YAML"` |
| `taskEditDefaultMode` | `"taskEditDefaultMode"` | string | `"FORM"` |
| `executeFlowBehaviour` | `"executeFlowBehaviour"` | string | `"same tab"` |
| `executeDefaultTab` | `"executeDefaultTab"` | string | `"gantt"` |
| `flowDefaultTab` | `"flowDefaultTab"` | string | `"overview"` |
| `triggersDefaultTab` | `"triggersDefaultTab"` | string | `"list"` |
| `autoRefreshInterval` | `AUTO_REFRESH_INTERVAL` | number | `10` |
| `editorPlayground` | `"editorPlayground"` | boolean | `true` |
| `theme` | retrieved via `Utils.getTheme()` | string | `"syncWithSystem"` |
| `logsFontSize` | `"logsFontSize"` | number | `12` |
| `editorFontFamily` | `"editorFontFamily"` | string | `"'Source Code Pro', monospace"` |
| `editorFontSize` | `"editorFontSize"` | number | `12` |
| `autofoldTextEditor` | `"autofoldTextEditor"` | boolean | `false` |
| `hoverTextEditor` | `"hoverTextEditor"` | boolean | `false` |
| `envName` | via `layoutStore` localStorage-backed | string | `undefined` |
| `envColor` | via `layoutStore` | string | `undefined` |
| `lang` | via `Utils.getLang()` | string | `"en"` |
| `timezone` | `TIMEZONE_STORAGE_KEY` | string | system timezone guessed |
| `dateFormat` | `DATE_FORMAT_STORAGE_KEY` | string | `"llll"` |

**Sources:** [ui/src/components/settings/BasicSettings.vue:346-371](), [ui/src/components/settings/BasicSettings.vue:394-433]()

---

## Setting Categories

The UI splits settings logically into blocks for clarity and maintainability.

### Configuration Block

Controls operational workflow and editor behavior.

- **Default Namespace:** Selected with `NamespaceSelect`.
- **Log Level:** Controlled by `LogLevelSelector`.
- **Log Display Mode:** Controlled via `KsSelect`.
- **Editor Type:** Choices between `YAML` or `NO_CODE`.
- **Task Edit Default Mode:** E.g., form or raw YAML editing.
- **Execute Flow Behavior:** How flow execution triggers (same tab, new tab, new window).
- **Execute Default Tab:** Gantt chart, logs, topology.
- **Flow Default Tab:** Overview, source, topology.
- **Triggers Default Tab:** List, graph, etc.
- **Auto Refresh Interval:** Seconds, from 2 to 120 seconds.
- **Editor Playground:** Boolean toggle (`KsSwitch`).

```mermaid
graph TB
    Config["Configuration Block"]

    Config --> NS["Default Namespace<br/>NamespaceSelect"]
    Config --> LogLevel["Log Level<br/>LogLevelSelector"]
    Config --> LogDisplay["Log Display<br/>KsSelect"]
    Config --> EditorType["Editor Type<br/>YAML | NO_CODE"]
    Config --> TaskEditMode["Task Edit Default Mode<br/>form | yaml"]
    Config --> ExecBehavior["Execute Flow Behavior<br/>same tab | new tab | new window"]
    Config --> ExecTab["Execute Default Tab<br/>gantt | logs | topology"]
    Config --> FlowTab["Flow Default Tab<br/>overview | source | topology"]
    Config --> TriggersTab["Triggers Default Tab<br/>list | graph"]
    Config --> AutoRefresh["Auto Refresh Interval<br/>2-120 seconds"]
    Config --> Playground["Editor Playground<br/>KsSwitch"]

    Config --> ResetBtn["Reset to Defaults Button<br/>Reload Icon"]
```

### Theme Block

Controls appearance and branding:

- **Theme:** Select sync with system, light, dark.
- **Logs Font Size:** Integer size.
- **Editor Font Family:** Font selection.
- **Editor Font Size:** Numeric font size.
- **Editor Folding Strategy:** Toggle folding support (`KsSwitch`).
- **Editor Hover Description:** Toggle hover tooltips.
- **Environment Name & Color:** From `layoutStore`, reflected in UI branding.

```mermaid
graph TB
    Theme["Theme Block"]

    Theme --> ThemeSelect["Theme<br/>syncWithSystem | light | dark"]
    Theme --> LogsFont["Logs Font Size<br/>1-50 px"]
    Theme --> EditorFamily["Editor Font Family<br/>Source Code Pro, monospace"]
    Theme --> EditorSize["Editor Font Size<br/>1-50 px"]
    Theme --> Autofold["Editor Folding Strategy<br/>KsSwitch"]
    Theme --> Hover["Editor Hover Description<br/>KsSwitch"]
    Theme --> EnvName["Environment Name<br/>KsInput"]
    Theme --> EnvColor["Environment Color<br/>KsColorPicker"]

    Theme --> ResetBtn["Reset to Defaults Button<br/>Reload Icon"]
```

### Localization Block

Manages internationalization preferences:

- **Language:** Chosen from available translations.
- **Timezone:** Full list of IANA timezone identifiers with UTC offset shown.
- **Date Format:** Preset date-time formats with live previews.

**Sources:** [ui/src/components/settings/BasicSettings.vue:11-273]()

---

## Save and Reset Workflow

### Save All Settings Flow

- The save button in `TopNavBar` becomes enabled when any unsaved changes are detected.
- Clicking triggers `saveAllSettings()` which iterates all keys in `pendingSettings` and updates `localStorage` accordingly.
- After save completes, `originalSettings` are synchronized with `pendingSettings`.
- The unsaved changes flag is reset.

```mermaid
sequenceDiagram
    participant User
    participant PendingSettings
    participant SaveButton
    participant Methods
    participant LocalStorage
    participant OriginalSettings

    User->>PendingSettings: Modify settings values
    PendingSettings->>Methods: Compute if changes exist
    Methods->>SaveButton: Enable button if needed

    User->>SaveButton: Click Save
    SaveButton->>Methods: Invoke saveAllSettings()
    Methods->>LocalStorage: Save each setting key/value
    Methods->>OriginalSettings: Update originalSettings to match pending
    Methods->>SaveButton: Disable button (no unsaved changes)
```

**Sources:** [ui/src/components/settings/BasicSettings.vue:438-441](), [ui/src/components/settings/BasicSettings.vue:622-677]()

---

### Reset to Defaults Flow

- Each settings block shows a reset button if its current settings differ from defaults.
- Clicking the reset triggers `restoreDefaultConfigurations()` or `restoreDefaultPreferences()` depending on section.
- The function overwrites values in `pendingSettings` to defaults.
- Immediately after, it calls `saveAllSettings()` to persist the reset state.

```mermaid
sequenceDiagram
    participant User
    participant ResetButton
    participant Methods
    participant PendingSettings
    participant Defaults

    User->>ResetButton: Click to reset section
    ResetButton->>Methods: Call restoreDefault...()
    Methods->>Defaults: Pull default values
    Methods->>PendingSettings: Set keys to default values
    Methods->>Methods: saveAllSettings() to persist
```

**Sources:** [ui/src/components/settings/BasicSettings.vue:477-516](), [ui/src/components/settings/BasicSettings.vue:343-371]()

---

## Navigation Guards and Change Confirmation

### Preventing Unsaved Data Loss

`BasicSettings.vue` implements:

- A `beforeRouteLeave` navigation guard which checks `hasUnsavedChanges`. If true, the user is prompted to confirm losing changes before navigating away.
- A global `onBeforeUnload` handler that triggers a confirmation dialog if unsaved changes exist when the user attempts to close or refresh the tab.

These safeguards prevent accidental loss of data and encourage explicit saving.

**Sources:** [ui/src/components/settings/BasicSettings.vue:442-465](), [ui/src/components/settings/BasicSettings.vue:517-543]()

---

## Namespace Default Settings

The "Default Namespace" setting uses the `NamespaceSelect` component to allow users to pick a default namespace context for editing and running flows.

- The default namespace is stored in `pendingSettings.defaultNamespace`.
- The selected value comes from a list of namespaces retrieved from the system.
- Updates propagate from the select's model-value event to the internal pending state.
  
This feature enables users to work within their preferred isolated namespace by default.

**Sources:** [ui/src/components/settings/BasicSettings.vue:6-14]()

---

## User Preferences Detail

The user preferences managed inside `BasicSettings.vue` encompass individual UI and editor behaviors:

- **Editor Settings:**
  - `editorType` controls YAML or no-code editor mode.
  - `taskEditDefaultMode` controls task edit default view.
  - `editorFontFamily` and `editorFontSize` govern editor typography.
  - `autofoldTextEditor` toggles default code folding.
  - `hoverTextEditor` enables hover descriptions.

- **Theme and Font:**
  - Theme sync with system, light, or dark.
  - Adjustable font sizes for logs and the editor.
  - Environment name and color for UI branding.

- **Execution and Flow View Defaults:**
  - Tabs to open by default on execution, flows, and triggers.
  - Behavior for executing flows (same tab, new tab, new window).
  - Auto refresh interval for data refresh.

- **Localization:**
  - Language preference.
  - Timezone selector with all IANA timezones and UTC offsets.
  - Date/time format pattern with live preview.

**Sources:** [ui/src/components/settings/BasicSettings.vue:30-273]()

---

## Save Confirmation Flow

The toolbar's `TopNavBar` component triggers the save flow and reflects unsaved changes status.

- On change detection, the save button becomes active.
- Clicking saves and disables the button.
- If the user attempts to leave with unsaved changes, a confirmation dialog appears.

This flow is tightly integrated with the reactive pending/original state comparison in `BasicSettings.vue`.

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    UIUser["User / Browser"]
    BasicSettings["BasicSettings.vue (Settings Page)"]
    LocalStorage["localStorage (Persistent Storage)"]
    PendingState["pendingSettings (Working Copy)"]
    OriginalState["originalSettings (Saved State)"]
    TopNavBar["TopNavBar.vue (Save Button)"]
    NamespaceSelect["NamespaceSelect.vue (Namespace Selector)"]
    LogLevelSelector["LogLevelSelector.vue (Log Level Selector)"]
    KsSelect["KsSelect.vue (Various Dropdowns)"]
    KsSwitch["KsSwitch.vue (Toggle Switch)"]
    LayoutStore["layoutStore (Pinia Store for Env Name/Color)"]
    UtilsTheme["Utils.getTheme() & Utils.getLang()"]

    UIUser --> BasicSettings
    BasicSettings --> PendingState
    BasicSettings --> OriginalState
    BasicSettings --> LocalStorage
    PendingState <--> OriginalState
    PendingState --> TopNavBar
    TopNavBar --> BasicSettings
    BasicSettings --> NamespaceSelect
    BasicSettings --> LogLevelSelector
    BasicSettings --> KsSelect
    BasicSettings --> KsSwitch
    BasicSettings --> LayoutStore
    LayoutStore --> LocalStorage
    BasicSettings --> UtilsTheme
```

**Sources:**  
[ui/src/components/settings/BasicSettings.vue:1-677](), [ui/src/stores/layout.ts:1-102]()

---

## Supplemental: State Persistence and Restore URL

Although not part of settings UI, Kestra frontend manages filter persistence using a `useRestoreUrl` composable that saves and restores URL query parameters in `sessionStorage`. This ensures users return to the same filter state in flows, executions, and other list views after navigation.

**Sources:**  
[ui/src/composables/useRestoreUrl.ts:1-110]()

---

# References

- `BasicSettings.vue` (lines 1-700) — Core settings implementation  
- `NamespaceSelect.vue`, `LogLevelSelector.vue` — Specialized input components  
- `localStorage` — Browser storage for persistence  
- `TopNavBar.vue` — Save action UI  
- `layoutStore.ts` — Pinia store for environment branding variables  
- `useRestoreUrl.ts` — Helpers for query param persistence  

---

This page completes the comprehensive documentation of Kestra's frontend user settings system and configuration workflow.

---

# Page: Filtering and Search

# Filtering and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/utils/DateUtils.java](core/src/main/java/io/kestra/core/utils/DateUtils.java)
- [ui/packages/design-system/src/assets/styles/element-plus.scss](ui/packages/design-system/src/assets/styles/element-plus.scss)
- [ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue](ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue)
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts](ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts)
- [ui/packages/design-system/src/components/Data/KsTable/KsTable.vue](ui/packages/design-system/src/components/Data/KsTable/KsTable.vue)
- [ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts](ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts)
- [ui/packages/design-system/tests/units/Data/KsDataTable.test.ts](ui/packages/design-system/tests/units/Data/KsDataTable.test.ts)
- [ui/src/assets/ks-plugin.png](ui/src/assets/ks-plugin.png)
- [ui/src/components/dashboard/Dashboard.vue](ui/src/components/dashboard/Dashboard.vue)
- [ui/src/components/executions/date-select/DateFilter.vue](ui/src/components/executions/date-select/DateFilter.vue)
- [ui/src/components/executions/date-select/DateSelect.vue](ui/src/components/executions/date-select/DateSelect.vue)
- [ui/src/components/executions/date-select/TimeSelect.vue](ui/src/components/executions/date-select/TimeSelect.vue)
- [ui/src/components/flows/FlowsSearch.vue](ui/src/components/flows/FlowsSearch.vue)
- [ui/src/components/flows/Overview.vue](ui/src/components/flows/Overview.vue)
- [ui/src/components/flows/blueprints/BlueprintsBrowser.vue](ui/src/components/flows/blueprints/BlueprintsBrowser.vue)
- [ui/src/components/layout/SearchField.vue](ui/src/components/layout/SearchField.vue)
- [ui/src/components/namespaces/components/NamespaceOverview.vue](ui/src/components/namespaces/components/NamespaceOverview.vue)
- [ui/src/components/no-code/components/tasks/TaskNamespaces.vue](ui/src/components/no-code/components/tasks/TaskNamespaces.vue)
- [ui/src/components/no-code/components/tasks/TaskTenants.vue](ui/src/components/no-code/components/tasks/TaskTenants.vue)
- [ui/src/stores/blueprints.ts](ui/src/stores/blueprints.ts)
- [ui/src/stores/logs.ts](ui/src/stores/logs.ts)
- [ui/src/styles/app.scss](ui/src/styles/app.scss)
- [ui/src/styles/layout/element-plus-overload.scss](ui/src/styles/layout/element-plus-overload.scss)
- [ui/tests/unit/filter/utils/helpers.spec.ts](ui/tests/unit/filter/utils/helpers.spec.ts)
- [webserver/src/main/java/io/kestra/webserver/utils/QueryFilterUtils.java](webserver/src/main/java/io/kestra/webserver/utils/QueryFilterUtils.java)
- [webserver/src/main/java/io/kestra/webserver/utils/RequestUtils.java](webserver/src/main/java/io/kestra/webserver/utils/RequestUtils.java)
- [webserver/src/main/java/io/kestra/webserver/utils/TimeLineSearch.java](webserver/src/main/java/io/kestra/webserver/utils/TimeLineSearch.java)
- [webserver/src/test/java/io/kestra/webserver/utils/QueryFilterUtilsTest.java](webserver/src/test/java/io/kestra/webserver/utils/QueryFilterUtilsTest.java)
- [webserver/src/test/java/io/kestra/webserver/utils/RequestUtilsTest.java](webserver/src/test/java/io/kestra/webserver/utils/RequestUtilsTest.java)
- [webserver/src/test/java/io/kestra/webserver/utils/TimeLineSearchTest.java](webserver/src/test/java/io/kestra/webserver/utils/TimeLineSearchTest.java)

</details>



This document describes the filtering and search system in Kestra's frontend application and its integration with the backend. It provides a detailed explanation of the `QueryFilter` system, frontend filter configuration and components, comparator types, URL-based filter encoding and persistence, the `useRestoreUrl` composable for URL state synchronization, and migration support for legacy query parameters. Key functions, classes, and data flow diagrams are included to illustrate the end-to-end architecture.

---

## System Overview

The filtering system in Kestra is designed to provide a consistent interface for searching and filtering across diverse entity types (executions, flows, dashboards, blueprints, triggers, logs, etc.) through a combination of frontend components and backend processing.

The system bridges the "natural language space" of user interactions (via UI components) with the "code entity space" of backend query objects and JDBC SQL conditions. Filters are encoded into the URL query parameters, enabling state persistence and shareability.

### Architecture Diagram: Filtering System Components

```mermaid
graph TB
    subgraph "UI Layer [Natural Language Space]"
        KSFilter["KSFilter.vue\n(filter UI component)"]
        useFilters["useFilters.ts\n(filter state composable)"]
        AppliedFilter["AppliedFilter Object\n(filter config & values)"]
    end
    
    subgraph "State & URL Persistence"
        URLQuery["URL Query Params\nfilters[field][OP]"]
        helpers["helpers.ts\n(encode/decode utilities)"]
        useRestoreUrl["useRestoreUrl.ts\n(composable for URL sync)"]
        useDefaultFilter["useDefaultFilter.ts\n(apply default filters)"]
    end
    
    subgraph "Backend [Code Entity Space]"
        RequestUtils["RequestUtils.java\n(legacy param migration)"]
        QueryFilter["QueryFilter.java\n(filter record model)"]
        JdbcFilterService["JdbcFilterService.java\n(build SQL conditions)"]
        AbstractJdbcRepo["AbstractJdbcRepository.java\n(base JDBC repo)"]
        ExecRepo["AbstractJdbcExecutionRepository.java\n(execution repo)"]
    end
    
    KSFilter --> useFilters
    useFilters --> helpers
    helpers --> URLQuery
    URLQuery --> useRestoreUrl
    useRestoreUrl --> KSFilter
    URLQuery --> RequestUtils
    RequestUtils --> QueryFilter
    QueryFilter --> JdbcFilterService
    JdbcFilterService --> AbstractJdbcRepo
    AbstractJdbcRepo --> ExecRepo
```

---

## QueryFilter Model (Backend)

The core filter model is a `QueryFilter` record that defines a filter field, operation, and a value.

```java
public record QueryFilter(
    Field field,
    Op operation,
    Object value
) {
    public enum Op {
        EQUALS,
        NOT_EQUALS,
        GREATER_THAN,
        LESS_THAN,
        GREATER_THAN_OR_EQUAL_TO,
        LESS_THAN_OR_EQUAL_TO,
        IN,
        NOT_IN,
        STARTS_WITH,
        ENDS_WITH,
        CONTAINS,
        REGEX,
        PREFIX;
    }

    public enum Field {
        NAMESPACE,
        STATE,
        START_DATE,
        END_DATE,
        TASK_ID,
        FLOW_ID,
        TRIGGER_ID,
        TRIGGER_EXECUTION_ID,
        TENANT_ID,
        // ... other fields supported
    }
}
```

- **Operations (Op)** include equality, inequality, range comparisons, membership, string matching, and regex.
- **Field-specific supported operations** are enforced in the model:
  - For example, `NAMESPACE` supports `EQUALS`, `NOT_EQUALS`, `CONTAINS`, `STARTS_WITH`, `ENDS_WITH`, `REGEX`, `IN`, `NOT_IN`, `PREFIX`.
  - `STATE` supports `EQUALS`, `NOT_EQUALS`, `IN`, `NOT_IN`.
  - Date fields (START_DATE, END_DATE) support greater-than/less-than operations.

These filters form the basis for query building in JDBC repositories.

Sources: [core/src/main/java/io/kestra/core/models/QueryFilter.java:21-34](), [core/src/main/java/io/kestra/core/models/QueryFilter.java:81-95](), [core/src/main/java/io/kestra/core/models/QueryFilter.java:127-290]()

---

## Frontend Filter Implementation

The frontend filtering is managed primarily through the `KSFilter` Vue component combined with composables to synchronize filter state with the browser URL. Filters are typed and configured using filter configuration objects describing fields, operators, types, options, and UI representations.

### KSFilter Component and useFilters Composable

- `KSFilter.vue` renders the filter UI controls with support for different comparator types and multi-value selections.
- The `useFilters.ts` composable maintains the reactive filter state in synchronization with URL query parameters.
- Each filter condition is represented as an `AppliedFilter` object with:
  - `field` (e.g. namespace, state)
  - `operation` (e.g. EQUALS, IN)
  - `value`: user-selected value(s)

The frontend enforces the allowed comparators per field consistent with the backend's `QueryFilter` model.

### URL Query Encoding

Filters are persisted in the URL using a structured query parameter format:

```
filters[field][OPERATION]=value
```

For example:
- `filters[namespace][EQUALS]=my.namespace`
- `filters[state][IN]=SUCCESS,FAILED`
- `filters[q][EQUALS]=searchtext`

This format allows deep-linking filtered views and shareable URLs.

### Filters Encoding Helpers

Helper functions in `helpers.ts` encode and decode filter objects to/from URL query parameters.

- `encodeFiltersToQuery(filters: AppliedFilter[])` serializes a list of filter objects to URL query keys.
- `decodeSearchParams(query: Record<string, any>): AppliedFilter[]` parses URL params back into applied filter objects.
- Special handling exists for complex value types like key-value maps and multi-select arrays.

Sources: [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts:17-76](), [ui/packages/design-system/src/components/Data/KsDataTable/filter/RightFilter.vue:1-176]()

---

## useRestoreUrl Composable

The `useRestoreUrl` Vue composable is central for loading filter state from the browser URL and applying it to the UI filter components.

**Features:**
- Decodes URL filters on page load using `decodeSearchParams()`.
- Handles legacy parameter migration for backward compatibility.
- Applies default filters if no filters found in URL using the `useDefaultFilter` composable.
- Emits filter changes to linked components to update UI and trigger data reload.

### Data Flow Summary

```mermaid
sequenceDiagram
    participant Browser as Browser URL
    participant useRestoreUrl as useRestoreUrl.ts
    participant helpers as helpers.ts
    participant KSFilter as KSFilter.vue

    Browser->>useRestoreUrl: Read URL query parameters
    useRestoreUrl->>helpers: decodeSearchParams(query)
    helpers->>useRestoreUrl: AppliedFilter[]
    useRestoreUrl->>KSFilter: update filter state
    KSFilter->>useRestoreUrl: emits filter changes
    useRestoreUrl->>Browser: updates URL query params
```

Sources: [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts:17-42](), [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/routeDecoder.ts:1-100](), [ui/components/dashboard/Dashboard.vue:4-56]()

---

## Comparator Types and Filter Configuration Objects

Filter configuration objects specify each filter's allowed fields and comparator types.

Example configuration fields:
- `name`: field key (`namespace`, `state`, etc.)
- `type`: data type (`string`, `enum`, `date`, `boolean`)
- `comparatorType`: allowed operations like `EQUALS`, `IN`, `GREATER_THAN`
- `options`: for dropdowns or enums specifying allowed values
- `multiple`: allows multi-select in UI

This configuration is standardized and reused by components like `KSFilter` to render appropriate input widgets and enforce valid operations.

---

## Legacy Parameter Migration

Legacy query parameters have been migrated to the new `filters[field][OPERATION]` format. To support backward compatibility, the backend utility class `RequestUtils.java` performs the following:

- If filters are explicitly passed, use them as is.
- Otherwise, legacy parameters such as `namespace`, `flowId`, `state`, and others are mapped into a list of `QueryFilter` objects.
- Special transformations convert relative time filters into absolute date filters.
- Parses colon-separated `queryString` parameters into maps with validation errors for invalid inputs.

This mechanism ensures old URLs or API client calls remain functional.

### Legacy Parameter Mapping Flow

```mermaid
flowchart TD
    LegacyParams["Legacy Query Params"]
    RequestUtils["RequestUtils.java\nmapLegacyParamsToFilters()"]
    QueryFilterList["List<QueryFilter>"]
    JdbcFilterService["JdbcFilterService.java\nFilter Processing"]

    LegacyParams --> RequestUtils
    RequestUtils --> QueryFilterList
    QueryFilterList --> JdbcFilterService
```

Sources: [webserver/src/main/java/io/kestra/webserver/utils/RequestUtils.java:70]()

---

## Backend JDBC Integration of Filters

At the backend, filters fall through a chain of modules to be converted into SQL conditions for querying the database.

### Filter to SQL Mapping

- The `JdbcFilterService.java` converts each `QueryFilter` into a jOOQ `Condition` (SQL where clause).
- The `AbstractJdbcRepository.java` provides base methods to build the overall SQL query, including tenant and deletion status constraints.
- The `AbstractJdbcExecutionRepository.java` specializes filtering logic for executions, such as filtering by trigger execution ID or restricting kinds.

### Query Execution Flow Diagram

```mermaid
sequenceDiagram
    participant Controller as ExecutionsController
    participant Repo as AbstractJdbcExecutionRepository
    participant Service as JdbcFilterService
    participant DB as Database (jOOQ)

    Controller->>Repo: find(pageable, tenantId, filters)
    Repo->>Repo: computeFindCondition(filters)
    Repo->>Service: buildCondition(filter)
    Repo->>DB: select(...).from(table).where(conditions)
```

### Tenant and Deletion Filtering

- `defaultFilter(tenant, allowDeleted)` adds fixed conditions:
  - `deleted = false` unless `allowDeleted` is true
  - `tenant_id` matching or null (default tenant)
- `buildTenantCondition(tenantId)` builds tenant-specific filter condition.

Sources: [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java:64-84](), [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:57-112]()

---

# Summary Table of Key File Responsibilities

| File / Component                                      | Role                                                              |
|------------------------------------------------------|-------------------------------------------------------------------|
| `QueryFilter.java`                                   | Defines filter model, operations, validation                      |
| `RequestUtils.java`                                  | Maps legacy query params to modern `QueryFilter` list            |
| `JdbcFilterService.java`                             | Converts filters to SQL conditions                                |
| `AbstractJdbcRepository.java`                        | Base repository with tenant/deleted filtering                     |
| `AbstractJdbcExecutionRepository.java`               | Execution-specific repository extensions and filters             |
| `KSFilter.vue`                                       | Vue component for filter UI                                       |
| `useFilters.ts`                                      | Frontend composable managing reactive filter state               |
| `helpers.ts`                                        | Encode/decode filters to/from URL query params                   |
| `useRestoreUrl.ts`                                   | Composable to restore filter state from URL on page initialization|
| `Dashboard.vue`                                     | Example usage of filters in dashboard contexts                    |

---

This architecture enables flexible, typed, and persistent filtering and search functionality throughout Kestra's UI and backend, maintaining backward compatibility with older URL formats while leveraging advanced filtering capabilities in modern views.

---

## Sources

- [core/src/main/java/io/kestra/core/models/QueryFilter.java:21-34]()
- [core/src/main/java/io/kestra/core/models/QueryFilter.java:81-95]()
- [core/src/main/java/io/kestra/core/models/QueryFilter.java:127-290]()
- [webserver/src/main/java/io/kestra/webserver/utils/RequestUtils.java:70]()
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcRepository.java:64-84]()
- [jdbc/src/main/java/io/kestra/jdbc/repository/AbstractJdbcExecutionRepository.java:57-112]()
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/RightFilter.vue:1-176]()
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts:17-76]()
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/routeDecoder.ts:1-100]()
- [ui/components/dashboard/Dashboard.vue:4-56]()

---

# Page: Markdown Rendering

# Markdown Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue](ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue)
- [ui/packages/design-system/src/index.ts](ui/packages/design-system/src/index.ts)
- [ui/packages/design-system/src/utils/clipboard.ts](ui/packages/design-system/src/utils/clipboard.ts)
- [ui/packages/design-system/tests/units/Data/KsMarkdown/KsMarkdown.test.ts](ui/packages/design-system/tests/units/Data/KsMarkdown/KsMarkdown.test.ts)
- [ui/packages/design-system/tests/units/utils/clipboard.test.ts](ui/packages/design-system/tests/units/utils/clipboard.test.ts)
- [ui/src/components/ContextInfoContent.vue](ui/src/components/ContextInfoContent.vue)
- [ui/src/components/content/ApiDoc.vue](ui/src/components/content/ApiDoc.vue)
- [ui/src/components/content/ApiDocee.vue](ui/src/components/content/ApiDocee.vue)
- [ui/src/components/content/GuidesChildCard.vue](ui/src/components/content/GuidesChildCard.vue)
- [ui/src/components/content/ProseA.vue](ui/src/components/content/ProseA.vue)
- [ui/src/components/docs/ContextChildCard.vue](ui/src/components/docs/ContextChildCard.vue)
- [ui/src/components/docs/ContextDocs.vue](ui/src/components/docs/ContextDocs.vue)
- [ui/src/components/docs/ContextDocsMenu.vue](ui/src/components/docs/ContextDocsMenu.vue)
- [ui/src/components/docs/ContextDocsSearch.vue](ui/src/components/docs/ContextDocsSearch.vue)
- [ui/src/components/docs/Docs.vue](ui/src/components/docs/Docs.vue)
- [ui/src/components/docs/DocsLayout.vue](ui/src/components/docs/DocsLayout.vue)
- [ui/src/components/docs/RecursiveToc.vue](ui/src/components/docs/RecursiveToc.vue)
- [ui/src/components/docs/Toc.vue](ui/src/components/docs/Toc.vue)
- [ui/src/components/docs/docsUtils.ts](ui/src/components/docs/docsUtils.ts)
- [ui/src/components/flows/TaskEditData.vue](ui/src/components/flows/TaskEditData.vue)
- [ui/src/components/layout/BookmarkLink.vue](ui/src/components/layout/BookmarkLink.vue)
- [ui/src/components/layout/BookmarkLinkList.vue](ui/src/components/layout/BookmarkLinkList.vue)
- [ui/src/components/layout/ContextNews.vue](ui/src/components/layout/ContextNews.vue)
- [ui/src/components/plugins/PluginDocumentationWrapper.vue](ui/src/components/plugins/PluginDocumentationWrapper.vue)
- [ui/src/components/plugins/schema/SchemaToCode.vue](ui/src/components/plugins/schema/SchemaToCode.vue)
- [ui/src/styles/vendor.scss](ui/src/styles/vendor.scss)
- [ui/src/utils/utils.ts](ui/src/utils/utils.ts)
- [ui/tests/unit/components/docs/Toc.spec.ts](ui/tests/unit/components/docs/Toc.spec.ts)

</details>



The Markdown Rendering system provides enhanced display of markdown-formatted documentation throughout the Kestra UI. This system transforms raw markdown into interactive content with syntax highlighting, collapsible sections, searchable text, and responsive table-to-card transformations. It is primarily used in plugin documentation, internal help guides, and the news feed.

## Component Architecture

The markdown rendering system centers around the `KsMarkdown` component defined in the design system, which wraps a sophisticated markdown parsing and rendering pipeline. This pipeline integrates the remark ecosystem and the Shiki syntax highlighter to generate interactive and styled Vue components.

### Natural Language to Code Entity Mapping: Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UIComp["Vue Markdown Component"]
        MarkdownEngine["Markdown Parsing & Rendering"]
        Highlighter["Syntax Highlighting"]
        PostProcess["Enhancements & DOM Transformation"]
    end

    subgraph "Code Entity Space"
        MarkdownVue["KsMarkdown.vue (Design System)"]
        RemarkPipeline["remark + unified parser chain"]
        ShikiCore["shikiHighlighter.ts (shiki integration)"]
        EnhanceFn["enhanceContent() in KsMarkdown.vue"]
        TableTrans["transformTables() in KsMarkdown.vue"]
    end

    UIComp -.-> MarkdownVue
    MarkdownEngine -.-> RemarkPipeline
    Highlighter -.-> ShikiCore
    PostProcess -.-> EnhanceFn

    MarkdownVue -- "calls" --> RemarkPipeline
    MarkdownVue -- "executes" --> EnhanceFn
    EnhanceFn -- "calls" --> TableTrans
```

This structure illustrates how the Vue component leverages markdown parsing libraries, integrates syntax highlighting, and post-processes content to augment the rendered output with additional UI features.

**Sources:** [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue:1-200](), [ui/src/components/docs/ContextDocs.vue:36-40](), [ui/src/components/docs/Docs.vue:8-10]()

## KsMarkdown Component

The `KsMarkdown` Vue component is an asynchronous component imported from the Kestra design system. It accepts props controlling the markdown content, XSS protection, and component overrides for custom MDX tags.

| Prop | Type | Default | Description |
|-------|------|---------|-------------|
| `content` | `string` | `""` | The raw markdown string to render. |
| `html` | `boolean` | `true` | Whether to parse HTML inside the markdown. |
| `xssProtection` | `boolean` | `true` | Enables XSS protection using the `xss` library to sanitize content. |
| `components` | `Record<string, Component>` | `{}` | Maps markdown tags (e.g. custom components) to Vue components to render them inline. |

The component parses markdown using the remark ecosystem:
- `remark-parse` to generate the syntax tree (MDAST).
- `remark-gfm` to support GitHub-flavored markdown like tables and task lists.
- `remark-frontmatter` and `remark-directive` to augment parsing abilities.

It then renders the markdown as Vue VNodes, including custom components if specified.

### Markdown Parsing & Rendering Process

1. **Parsing**: The markdown content prop is parsed into an MDAST (Markdown Abstract Syntax Tree) using `unified` with plugins.
2. **Rendering**: The component recursively renders nodes into Vue VNodes, with special care for code blocks and embedded HTML.
3. **Syntax Highlighting**: The `shikiHighlighter` module asynchronously loads Shiki and highlights code blocks as HTML.
4. **XSS Protection**: The rendered HTML is sanitized with the `xss` library to prevent injection attacks.
5. **Custom Components**: Tags that match custom components (specified in the `components` prop) are instantiated with appropriate props.

### Slug Generation and Text Extraction

Helper functions generate URL slugs from headers to enable anchor linking and extract text from markdown nodes for features like linking and table transforms.

**Sources:** [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue:8-180]()

## Syntax Highlighting with Shiki

Shiki, a high-quality syntax highlighter, is integrated to colorize code blocks inside markdown. The component dynamically loads Shiki and its hosted themes asynchronously to avoid increasing initial app bundle size.

- Syntax highlighting is performed by `getShiki()` and `loadLanguageOnDemand()` utility functions.
- The component caches highlighted code blocks keyed by their language and content.
- The Shiki theme switches automatically between light and dark modes based on Kestra UI theme.

```mermaid
graph LR
    MarkdownVue["KsMarkdown.vue"]
    ShikiLoader["getShiki()"]
    ShikiCore["shiki NPM package"]
    Cache["codeHighlights (Map)"]
    HighlightedHTML["Highlighted Code Block HTML"]

    MarkdownVue --> ShikiLoader
    ShikiLoader --> ShikiCore
    ShikiCore --> HighlightedHTML
    HighlightedHTML --> Cache
```

**Sources:** [ui/packages/design-system/src/components/Data/KsMarkdown/shikiHighlighter.ts](), [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue:20-50]()

## Enhanced Rendering for Documentation Content

The `KsMarkdown` component further enhances the rendered markdown content post-render:

### Table-to-Card Transformation

To improve responsiveness, especially on small viewports, tables representing structured data (such as plugin properties) are converted into card layouts. Each table row becomes a card displaying key-value pairs with captions, making content easier to consume on narrow screens.

The transformation is triggered by the `transformTables()` function called inside the enhancement stage.

### Collapsible Sections

Sections delimited by certain header tags and content blocks are wrapped in `<details>` elements to provide collapsible folding behavior. This reduces visual clutter on long documentation pages.

### Smooth Scrolling

Internal anchor links (`<a href="#some-id">`) have their clicks intercepted. Instead of jumping abruptly, smooth scrolling animates the viewport scroll to the target heading.

---

### DOM Enhancement Flow

```mermaid
graph LR
    RawHTML["Rendered HTML from markdown-to-HTML"]
    EnhanceContent["enhanceContent()"]
    TransformTables["transformTables()"]
    SetupCollapsibles["setupCollapsibles()"]
    SetupSmoothScroll["setupSmoothScrolling()"]
    FinalDOM["Enhanced Interactive DOM"]

    RawHTML --> EnhanceContent
    EnhanceContent --> TransformTables
    EnhanceContent --> SetupCollapsibles
    EnhanceContent --> SetupSmoothScroll
    EnhanceContent --> FinalDOM
```

**Sources:** [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue:400-480]()

## Search and Filtering of Documentation

Kestra's documentation system supports searching and filtering within the markdown-rendered documentation.

### Right Sidebar Context Docs Search

- The `ContextDocsSearch.vue` component provides a search box within the right sidebar context panel.
- It implements debounced user input to avoid excessive API calls.
- Results are rendered in a keyboard-navigable dropdown using `ContextDocsLink`.
- Search queries filter the documentation contents, enabling quick navigation to relevant pages.

### Global Search

- The `GlobalSearch.vue` component offers comprehensive cross-application search.
- It indexes various navigable items derived from the left menu and global docs.
- The search supports scoping filters, keyboard navigation, and quick selection.
- Text filtering is performed locally using reactive `ref` variables.

```mermaid
graph TD
    UserInput["User enters search query"]
    ContextDocsSearch["ContextDocsSearch.vue"]
    GlobalSearch["GlobalSearch.vue"]
    DocStore["useDocStore"]
    LeftMenu["useLeftMenu"]
    SearchAPI["Documentation search API"]
    Filter["Local Text Filter"]
    SearchResults["Filtered Documentation Links"]

    UserInput --> ContextDocsSearch
    UserInput --> GlobalSearch

    ContextDocsSearch --> DocStore
    GlobalSearch --> LeftMenu
    ContextDocsSearch --> SearchAPI
    GlobalSearch --> Filter
    SearchAPI --> SearchResults
    Filter --> SearchResults
```

**Sources:** [ui/src/components/docs/ContextDocsSearch.vue:15-130](), [ui/src/components/layout/GlobalSearch.vue:100-220]()

## Integration Points in Kestra UI

Markdown rendering is utilized across multiple UI components to provide uniform and feature-rich documentation display.

| Component | Usage Context |
|-----------|---------------|
| `ContextDocs.vue` | Main documentation rendering in the right sidebar context panel. Renders markdown content with custom components and enhancements. |
| `Docs.vue` | Full documentation browser page showing markdown content with TOC and navigation. |
| `ContextNews.vue` | Displays news feed entries using markdown for changelogs or descriptions. |
| `PluginDocumentationWrapper.vue` | Displays plugin-specific documentation within plugin details. |

These components use the `KsMarkdown` component with customized mappings for plugin-specific or UI-specific markdown extensions.

**Sources:** [ui/src/components/docs/ContextDocs.vue:2-48](), [ui/src/components/docs/Docs.vue:1-35](), [ui/src/components/layout/ContextNews.vue:10-49]()

---

# Summary Diagram of Markdown Rendering System in Kestra UI

```mermaid
graph TB
    subgraph "Frontend UI Components"
        ContextDocs["ContextDocs.vue"]
        DocsView["Docs.vue"]
        NewsFeed["ContextNews.vue"]
        PluginDocs["PluginDocumentationWrapper.vue"]
        KsMarkdownComp["KsMarkdown.vue (design system)"]
    end

    subgraph "Markdown Processing"
        RemarkParser["remark + plugins"]
        ShikiHL["Shiki Syntax Highlighter"]
        Enhancements["enhanceContent(), transformTables(), collapsibles"]
        XSSFilter["XSS Filter (xss lib)"]
    end

    ContextDocs --> KsMarkdownComp
    DocsView --> KsMarkdownComp
    NewsFeed --> KsMarkdownComp
    PluginDocs --> KsMarkdownComp

    KsMarkdownComp --> RemarkParser
    KsMarkdownComp --> ShikiHL
    KsMarkdownComp --> XSSFilter
    KsMarkdownComp --> Enhancements
```

This diagram shows the interaction between Kestra UI components using markdown and the underlying processing and enhancement pipeline inside the design system `KsMarkdown` component.

**Sources:** All files above, predominantly [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue](), [ui/src/components/docs/ContextDocs.vue](), [ui/src/components/docs/Docs.vue]()

---

# References

- `KsMarkdown.vue` component source: [ui/packages/design-system/src/components/Data/KsMarkdown/KsMarkdown.vue:1-480]()
- Docs Viewer component: [ui/src/components/docs/Docs.vue:1-91]()
- Context Docs component: [ui/src/components/docs/ContextDocs.vue:1-148]()
- Context Docs Search: [ui/src/components/docs/ContextDocsSearch.vue:15-130]()
- Design system exports: [`@kestra-io/design-system`: ui/packages/design-system/src/index.ts]()

This concludes the detailed technical overview of the Markdown Rendering subsystem in Kestra UI.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto-translate-ui-keys.yml](.github/workflows/auto-translate-ui-keys.yml)
- [.github/workflows/publish-design-system.yml](.github/workflows/publish-design-system.yml)
- [.github/workflows/publish-hey-api-plugin.yml](.github/workflows/publish-hey-api-plugin.yml)
- [.github/workflows/sync-slot-contracts.yml](.github/workflows/sync-slot-contracts.yml)
- [.github/workflows/update-generated-sdk.yml](.github/workflows/update-generated-sdk.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/README.md](ui/README.md)
- [ui/packages/kestra-sdk/README.md](ui/packages/kestra-sdk/README.md)
- [ui/scripts/ensure-sdk.mjs](ui/scripts/ensure-sdk.mjs)
- [ui/src/translations/de.json](ui/src/translations/de.json)
- [ui/src/translations/en.json](ui/src/translations/en.json)
- [ui/src/translations/es.json](ui/src/translations/es.json)
- [ui/src/translations/fr.json](ui/src/translations/fr.json)
- [ui/src/translations/hi.json](ui/src/translations/hi.json)
- [ui/src/translations/it.json](ui/src/translations/it.json)
- [ui/src/translations/ja.json](ui/src/translations/ja.json)
- [ui/src/translations/ko.json](ui/src/translations/ko.json)
- [ui/src/translations/pl.json](ui/src/translations/pl.json)
- [ui/src/translations/pt.json](ui/src/translations/pt.json)
- [ui/src/translations/pt_BR.json](ui/src/translations/pt_BR.json)
- [ui/src/translations/ru.json](ui/src/translations/ru.json)
- [ui/src/translations/zh_CN.json](ui/src/translations/zh_CN.json)

</details>



## Purpose and Scope

This document provides an in-depth explanation of Kestra's internationalization (i18n) system for its frontend Vue.js application. It covers the translation file structure (`en.json`, `fr.json`, etc.), integration with `vue-i18n`, usage of nested translation keys, organization of translations by feature domain, and the automated translation workflow facilitated by CI/CD and scripting.

## Architecture Overview

Kestra employs a JSON-based localization strategy, storing translations in language-specific JSON files under `ui/src/translations/`. The frontend Vue.js app integrates these translations via `vue-i18n`, enabling dynamic language switching and access to localized text throughout components and templates.

### Translation Data Flow

```mermaid
graph TB
    subgraph "Translation Files [ui/src/translations/]"
        EN["en.json<br/>(reference source)"]
        FR["fr.json, es.json, ...others"]
    end
    
    subgraph "Translation Integration"
        I18N_CONFIG["i18n.ts<br/>(vue-i18n config & loader)"]
        VUE_APP["Vue Application Instance"]
    end
    
    subgraph "Application Usage"
        COMPONENTS["Vue Components<br/>(via $t or useI18n)"]
        DIRECTIVES["Vue Directives<br/>(v-t)"]
    end
    
    EN --> I18N_CONFIG
    FR --> I18N_CONFIG
    
    I18N_CONFIG --> VUE_APP
    VUE_APP --> COMPONENTS
    VUE_APP --> DIRECTIVES
```

This setup ensures translations are centralized and loaded once into the i18n plugin instance, which then exposes them to all Vue components via the `$t` function or `useI18n()` composition API.

Sources: [ui/src/translations/en.json:1-10](), [ui/src/translations/fr.json:1-10](), [ui/src/translations/i18n.ts:1-50]() (implied)

## Translation File Structure

Each translation file is a JSON object with a root key matching the language code. For example, `en.json` begins with an "en" key wrapping all translations. This design avoids key collisions and enables direct mapping between locale codes and translation payloads.

### Hierarchical Key Organization

Translations are structured as nested objects representing UI features and contextual grouping. This hierarchical schema supports easy maintenance and scoped translations for specific modules or components.

- **Top-level keys** correspond to feature domains or global UI terms.
- **Inner keys** represent subdomains or detailed UI strings.
- Example structure (illustrated):

```mermaid
graph TD
    ROOT["en"]
    GLOBAL["Global Terms"]
    COMMON["Common"]
    FEATURE_A["Feature Domain A"]
    FEATURE_B["Feature Domain B"]

    ROOT --> GLOBAL
    ROOT --> COMMON
    ROOT --> FEATURE_A
    ROOT --> FEATURE_B
    FEATURE_A --> FEATURE_A1["Sub-feature or UI section"]
```

### Example Excerpts

- Global keys like `"loading"`, `"ok"`, `"cancel"` appear directly under the root [ui/src/translations/en.json:3-6]().
- Feature domains like `"new_flow_landing"`, `"recipe"`, `"trigger"` contain nested translation keys relevant to their UI module [ui/src/translations/en.json:5-160]().
- Nested keys allow fine-grained context. For example, within `"new_flow_landing.blank"`, keys like `"id_label"` and `"namespace_placeholder"` define specific labels and placeholders [ui/src/translations/en.json:5-38]().

Sources: [ui/src/translations/en.json:1-160](), [ui/src/translations/en.json:964-981]()

## Feature Domain Organization

Translations are grouped by functional features to align with frontend UI modules, supporting modularity and maintainability. Common feature domains include:

- **Global**: universally reused terms such as common buttons and labels.
- **Common**: shared UI parts (e.g., back buttons, open in new tab).
- **Workflow creation** (`new_flow_landing`): onboarding screens, YAML import UI.
- **Recipes and Notifications**: alert recipes, notification channels.
- **Triggers**: scheduling, webhook, execution triggers UI.
- **Blueprints**: community templates.
- **Search and filters**: UI for searching flows and executions.
- **AI features**: AI assistant prompts and instructions.

This modular organization maps directly to components and view modules.

```mermaid
graph TD
    TRANSLATION_JSON["Translation JSON"]
    DOMAIN_GLOBAL["Global Keys"]
    DOMAIN_COMMON["Common UI Elements"]
    DOMAIN_NEWFLOW["New Flow Landing"]
    DOMAIN_RECIPE["Recipe & Notification"]
    DOMAIN_TRIGGER["Trigger Settings"]
    DOMAIN_BLUEPRINT["Blueprints"]

    TRANSLATION_JSON --> DOMAIN_GLOBAL
    TRANSLATION_JSON --> DOMAIN_COMMON
    TRANSLATION_JSON --> DOMAIN_NEWFLOW
    TRANSLATION_JSON --> DOMAIN_RECIPE
    TRANSLATION_JSON --> DOMAIN_TRIGGER
    TRANSLATION_JSON --> DOMAIN_BLUEPRINT
```

Sources: [ui/src/translations/en.json:1-160](), [ui/src/translations/en.json:964-981]()

## Supported Locales

Kestra’s frontend currently supports 12 locales with full or partial translation coverage. The English file (`en.json`) serves as the source of truth and reference for all keys, where other locale files provide localized strings.

| Locale     | File                | Sample Key & Value                   |
|------------|---------------------|------------------------------------|
| English    | `en.json`           | `"more actions": "More actions"`   |
| French     | `fr.json`           | `"more actions": "Plus d'actions"` |
| Hindi      | `hi.json`           | `"more actions": "अधिक क्रियाएँ"`    |
| Spanish    | `es.json`           | `"more actions": "Más acciones"`   |
| Chinese    | `zh_CN.json`        | `"more actions": "更多操作"`         |
| Korean     | `ko.json`           | `"more actions": "추가 작업"`        |
| Russian    | `ru.json`           | `"more actions": "Дополнительные действия"` |
| Italian    | `it.json`           | `"more actions": "Altre azioni"`   |
| German     | `de.json`           | `"more actions": "Weitere Aktionen"` |
| Portuguese | `pt.json`           | `"more actions": "Mais ações"`     |
| Polish     | `pl.json`           | `"more actions": "Więcej akcji"`   |
| Japanese   | `ja.json`           | `"more actions": "その他のアクション"`  |

Each locale file preserves the same key structure to ensure consistency.

Sources: [ui/src/translations/en.json:3-12](), [ui/src/translations/fr.json:3-12](), [ui/src/translations/hi.json:3-12](), others analogously.

## Integration with vue-i18n

The localized JSON files are imported and configured in a central `i18n.ts` file that sets up `vue-i18n`. This file loads the translations and creates an i18n instance passed into the Vue app during initialization.

Frontend components then use:

- `$t('some.key')` for on-the-fly translation retrieval.
- The `v-t` directive in templates to bind translated text.
- The `useI18n()` Composition API where more control or reactive locale switching is needed.

This flexible integration allows dynamic locale switching at runtime.

Sources: [ui/src/i18n.ts:1-50]() (not provided verbatim but standard vue-i18n usage inferred)

## Advanced Translation Features

### 1. Nested and Contextual Keys

The nested JSON structure supports contextual variations of UI strings. Deeply nested keys enable translations specific to submodules or UI states, improving clarity and reusability.

For example, error messages in the flow import UI reside under:

`new_flow_landing.import.error.empty` and `new_flow_landing.import.error.parse_error`

This allows precise localization of error contexts.

### 2. Variable Interpolation

Translations contain placeholders in `{variable}` form that Vue-i18n replaces dynamically at runtime. This supports messages with embedded data.

Example:

```json
"delete confirm": "Are you sure you want to delete <code>{name}</code>?"
```

This key interpolates a dynamic `name` value in the confirmation text.

### 3. HTML Support in Translations

Some translations include HTML tags like `<em>`, `<code>`, or `<b>` embedded in strings. These are rendered safely to provide formatted text in the UI with highlighting or emphasis.

Example:

```json
"saved done": "<em>{name}</em> is successfully saved"
```

Vue components handle these strings appropriately to render formatted content.

### 4. Pluralization and State-Based Entries

Certain translation keys map boolean or numeric states to phrases, enabling pluralized or context-dependent display.

For instance:

```json
"bulk disabled status": {
  "false": "Enable {count} triggers",
  "true": "Disable {count} triggers"
}
```

This enables the UI to toggle labels based on a status flag conveniently.

Sources: [ui/src/translations/en.json:39-62](), [ui/src/translations/en.json:434-437]()

## Automated Translation Workflow

Kestra employs automation to maintain the translation files' consistency, accuracy, and timely updates across all supported locales.

### Workflow Steps

```mermaid
sequenceDiagram
    participant DEV as Developer
    participant EN as en.json (source)
    participant GHA as GitHub Action "auto-translate-ui-keys.yml"
    participant GEN as Script "generate_translations.py"
    participant LOC as Locale Translation Files (*.json)

    DEV->>EN: Add or update translation keys
    EN->>GHA: Push triggers GitHub Action workflow
    GHA->>GEN: Runs translation generation script
    GEN->>LOC: Updates translations in locale files
    LOC-->>DEV: PR created with new translations
```

- Developers add or update keys in the English translation.
- A GitHub Action watches for changes and triggers the translation update workflow.
- This workflow runs the `generate_translations.py` Python script, which synchronizes other language files by generating missing translations or ensuring keys are aligned.
- The automation submits Pull Requests with updated localized files, awaiting human review and merge.

### Purpose of Automation

- Ensures all locales continuously mirror the English source keys, preventing missing keys.
- Helps automate translation, potentially leveraging external services or LLMs.
- Maintains translation files' JSON structure and validity to avoid runtime errors.

Sources: [ui/src/translations/generate_translations.py:1-10](), [.github/workflows/auto-translate-ui-keys.yml:1-20]()

---

# Summary Diagram: Translation Concept to Code Artifacts

```mermaid
graph LR
    LANG_FILES["Translation Files (en.json, fr.json, ...)"]
    VUE_I18N["vue-i18n Setup (i18n.ts)"]
    VUE_APP["Vue Application Instance (main.ts)"]
    VUE_COMP["Vue Components / Templates"]

    LANG_FILES --> VUE_I18N
    VUE_I18N --> VUE_APP
    VUE_APP --> VUE_COMP

    style LANG_FILES stroke-dasharray: 5 5
    classDef dashed stroke-dasharray: 5 5;
    class LANG_FILES dashed;
```

# Summary Diagram: Translation Workflow Automation

```mermaid
sequenceDiagram
    participant Devel as "Developer"
    participant EngFile as "en.json"
    participant GHAction as "auto-translate-ui-keys.yml (GitHub Action)"
    participant PyScript as "generate_translations.py"
    participant Locales as "Other locale files"

    Devel->>EngFile: Add/Update translation keys
    EngFile->>GHAction: Trigger on Git push
    GHAction->>PyScript: Run translation sync script
    PyScript->>Locales: Expand and update keys
    Locales-->>Devel: PR with updated translations
```

---

# References

- Translation JSON files: `ui/src/translations/en.json`, `fr.json`, `hi.json`, etc.
- Automated translation script: `ui/src/translations/generate_translations.py`
- GitHub workflow for translations: `.github/workflows/auto-translate-ui-keys.yml`
- Vue i18n setup and usage (implied in `ui/src/i18n.ts` and application entrypoint)

Sources:  
[ui/src/translations/en.json:1-160](), [ui/src/translations/fr.json:1-60](), [ui/src/translations/generate_translations.py:1-10](), [.github/workflows/auto-translate-ui-keys.yml:1-20]()

---

# Page: Dashboard and Analytics

# Dashboard and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jdbc-h2/src/main/java/io/kestra/repository/h2/H2RepositoryUtils.java](jdbc-h2/src/main/java/io/kestra/repository/h2/H2RepositoryUtils.java)
- [jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepositoryUtils.java](jdbc-mysql/src/main/java/io/kestra/repository/mysql/MysqlRepositoryUtils.java)
- [jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepositoryUtils.java](jdbc-postgres/src/main/java/io/kestra/repository/postgres/PostgresRepositoryUtils.java)
- [jdbc-postgres/src/test/java/io/kestra/repository/postgres/PostgresUtcTimestampFieldTest.java](jdbc-postgres/src/test/java/io/kestra/repository/postgres/PostgresUtcTimestampFieldTest.java)
- [jdbc/src/test/java/io/kestra/jdbc/AbstractJdbcRepositoryTest.java](jdbc/src/test/java/io/kestra/jdbc/AbstractJdbcRepositoryTest.java)
- [ui/packages/design-system/src/assets/styles/element-plus.scss](ui/packages/design-system/src/assets/styles/element-plus.scss)
- [ui/packages/design-system/src/components/Charts/KsBar.vue](ui/packages/design-system/src/components/Charts/KsBar.vue)
- [ui/packages/design-system/src/components/Charts/KsEchart.vue](ui/packages/design-system/src/components/Charts/KsEchart.vue)
- [ui/packages/design-system/src/components/Charts/KsLine.vue](ui/packages/design-system/src/components/Charts/KsLine.vue)
- [ui/packages/design-system/src/components/Charts/KsPie.vue](ui/packages/design-system/src/components/Charts/KsPie.vue)
- [ui/packages/design-system/src/components/Charts/ksChartUtils.ts](ui/packages/design-system/src/components/Charts/ksChartUtils.ts)
- [ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue](ui/packages/design-system/src/components/Data/KsDataTable/KsDataTable.vue)
- [ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts](ui/packages/design-system/src/components/Data/KsDataTable/filter/utils/helpers.ts)
- [ui/packages/design-system/src/components/Data/KsTable/KsTable.vue](ui/packages/design-system/src/components/Data/KsTable/KsTable.vue)
- [ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts](ui/packages/design-system/tests/storybook/Data/KsTable.stories.ts)
- [ui/packages/design-system/tests/units/Data/KsDataTable.test.ts](ui/packages/design-system/tests/units/Data/KsDataTable.test.ts)
- [ui/src/assets/ks-plugin.png](ui/src/assets/ks-plugin.png)
- [ui/src/components/dashboard/Dashboard.vue](ui/src/components/dashboard/Dashboard.vue)
- [ui/src/components/dashboard/composables/chartLoadQueue.spec.ts](ui/src/components/dashboard/composables/chartLoadQueue.spec.ts)
- [ui/src/components/dashboard/composables/chartLoadQueue.ts](ui/src/components/dashboard/composables/chartLoadQueue.ts)
- [ui/src/components/dashboard/composables/charts.ts](ui/src/components/dashboard/composables/charts.ts)
- [ui/src/components/dashboard/composables/useDashboards.ts](ui/src/components/dashboard/composables/useDashboards.ts)
- [ui/src/components/dashboard/sections/Bar.vue](ui/src/components/dashboard/sections/Bar.vue)
- [ui/src/components/dashboard/sections/KPI.vue](ui/src/components/dashboard/sections/KPI.vue)
- [ui/src/components/dashboard/sections/Markdown.vue](ui/src/components/dashboard/sections/Markdown.vue)
- [ui/src/components/dashboard/sections/Pie.vue](ui/src/components/dashboard/sections/Pie.vue)
- [ui/src/components/dashboard/sections/Sections.vue](ui/src/components/dashboard/sections/Sections.vue)
- [ui/src/components/dashboard/sections/Table.vue](ui/src/components/dashboard/sections/Table.vue)
- [ui/src/components/dashboard/sections/TimeSeries.vue](ui/src/components/dashboard/sections/TimeSeries.vue)
- [ui/src/components/flows/FlowsSearch.vue](ui/src/components/flows/FlowsSearch.vue)
- [ui/src/components/flows/Overview.vue](ui/src/components/flows/Overview.vue)
- [ui/src/components/flows/blueprints/BlueprintsBrowser.vue](ui/src/components/flows/blueprints/BlueprintsBrowser.vue)
- [ui/src/components/layout/SearchField.vue](ui/src/components/layout/SearchField.vue)
- [ui/src/components/namespaces/components/NamespaceOverview.vue](ui/src/components/namespaces/components/NamespaceOverview.vue)
- [ui/src/components/no-code/components/tasks/TaskNamespaces.vue](ui/src/components/no-code/components/tasks/TaskNamespaces.vue)
- [ui/src/components/no-code/components/tasks/TaskTenants.vue](ui/src/components/no-code/components/tasks/TaskTenants.vue)
- [ui/src/stores/blueprints.ts](ui/src/stores/blueprints.ts)
- [ui/src/stores/dashboard.ts](ui/src/stores/dashboard.ts)
- [ui/src/stores/logs.ts](ui/src/stores/logs.ts)
- [ui/src/styles/app.scss](ui/src/styles/app.scss)
- [ui/src/styles/layout/element-plus-overload.scss](ui/src/styles/layout/element-plus-overload.scss)
- [ui/tests/unit/dashboard/charts.spec.ts](ui/tests/unit/dashboard/charts.spec.ts)
- [ui/tests/unit/filter/utils/helpers.spec.ts](ui/tests/unit/filter/utils/helpers.spec.ts)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/DashboardControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/DashboardControllerTest.java)

</details>



The Dashboard and Analytics system in Kestra provides a highly customizable observability layer, enabling users to visualize and interact with metrics and data aggregated from flows, namespaces, and the whole Kestra instance. This system consists of frontend UI components, a flexible YAML-based dashboard configuration schema, and a backend REST API to manage dashboards and fetch chart data.

---

## System Architecture and Data Flow

The dashboard infrastructure is architected as a tightly integrated frontend-backend ecosystem:

- **Backend**: Provides REST APIs to create, read, validate, and search dashboards. Dashboards are persisted via `DashboardRepositoryInterface`. Default dashboard YAML definitions are bundled in the backend Java resources.
- **Frontend**: Vue.js-based UI components load these dashboards, parse their configuration, generate filtered requests, and render charts accordingly.

### Main UI Composition Flow

1. **Dashboard.vue**: The root dashboard page component initializes and loads active dashboards based on route, local storage, or tenant defaults. It manages global filters to influence chart queries and delegates rendering to the `Sections.vue` layout component [ui/src/components/dashboard/Dashboard.vue:1-26]().
2. **Sections.vue**: Implements a responsive layout for rendering dashboard charts. For each chart, it dynamically loads the matching chart component (TimeSeries, Bar, Doughnut, Pie, KPI, Table, Markdown) based on its type [ui/src/components/dashboard/sections/Sections.vue:1-95]().
3. **Chart Components**: Individual chart components utilize a shared composable, `useChartGenerator`, which handles data retrieval, filtering, and state (loading, errors). They provide interactive features like legends, drill-down, and export capabilities (CSV, ION) [ui/src/components/dashboard/sections/TimeSeries.vue](), [ui/src/components/dashboard/sections/Bar.vue](), [ui/src/components/dashboard/sections/Table.vue]().

Data flow triggers at chart-level typically happen through calls to the backend API to fetch filtered datasets, which charts then consume for visualization.

```mermaid
graph TD
    subgraph Frontend_UX [Frontend (Vue.js)]
        DV[Dashboard.vue]
        DS[useDashboardStore (Pinia Store)]
        SE[Sections.vue]
        CC[Chart Components: TimeSeries, Bar, Doughnut, Pie, KPI, Table, Markdown]
        CHG[useChartGenerator (Composable)]
        FLTR[Global Filters (KSFilter)]
    end

    subgraph Backend_API [Backend (Micronaut)]
        DC[DashboardController (API Endpoints)]
        DR[DashboardRepositoryInterface]
        FS[FlowRepositoryInterface]
    end

    DV --> DS
    DV --> FLTR
    DV --> SE
    SE --> CC
    CC --> CHG
    CHG --> DS
    DS -- GET /api/v1/{tenant}/dashboards/{id} --> DC
    DS -- POST /api/v1/{tenant}/dashboards/preview --> DC
    DC --> DR
    DC --> FS
```

Sources:  
[ui/src/components/dashboard/Dashboard.vue:1-26]()  
[ui/src/components/dashboard/sections/Sections.vue:1-95]()  
[ui/src/components/dashboard/sections/TimeSeries.vue:1-131]()  
[ui/src/components/dashboard/sections/Bar.vue:1-140]()  
[ui/src/components/dashboard/sections/Table.vue:1-179]()  
[ui/src/stores/dashboard.ts:29-129]()  
[webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:75-185]()

---

## Dashboard.vue: Top-Level State and Lifecycle

`Dashboard.vue` is the entry Vue component for dashboards. It orchestrates loading the dashboard definition and charts, managing filters, and reactive route handling.

- Uses Pinia store `useDashboardStore` to handle dashboard data, loading saved dashboards or default YAML bundles.
- Implements global filters using `KSFilter` affecting time windows and other query parameters.
- Tracks route changes and dashboard ID parameters for dynamic dashboard loading.
- Supports fallback logic: if custom dashboards are disabled in config, loads bundled defaults from YAML resources.
- Passes charts and dashboard props to the `Sections.vue` component for layout and rendering.
- Provides public functions like `refreshCharts` to refresh chart data programmatically.

Key reactive variables: `dashboard` (active dashboard object), `charts` (array of charts), `isDashboardBundledWithUI` (flag for default YAML).

Important logical functions:  
- `load(id: string)`: Resolves the dashboard ID via route parameters, localStorage, tenant defaults, and then loads chart data.  
- `getDefaultDashboardBundledInUI()`: Loads YAML bundled default dashboard depending on context (main, flow overview, namespace overview).  
- Watches route parameter `dashboard` to trigger reloads.

Sources:  
[ui/src/components/dashboard/Dashboard.vue:1-189]()

---

## Sections Layout System

`Sections.vue` implements the responsive dashboard layout grid that contains all chart components.

- Receives a list of `charts` and the `dashboard` object as props.
- Uses CSS container and grid styling to place charts by width (1-12 columns).
- Supports lazy mounting of charts via IntersectionObserver to optimize performance.
- Allows chart export and edit operations if dashboard is not default.
- Dynamically maps chart type strings to corresponding components (`TYPES`) for rendering.

The component internally tracks activated charts — charts become instantiated when scrolled into view. It exposes a `refreshCharts()` method to allow parent components to refresh all child charts. Each chart block includes title, description, legends, and buttons.

```mermaid
flowchart TD
    SE[Sections.vue]
    CHARTS[Chart Components]

    SE -- For each chart --> CHARTS
    CHARTS -- Emits refresh events --> SE
    SE -- Exposes refreshCharts() --> DV[Dashboard.vue]
```

Sources:  
[ui/src/components/dashboard/sections/Sections.vue:1-95]()

---

## Chart Components

Kestra uses several specialized chart components to visualize dashboard metrics. Each handles data querying and rendering based on the dashboard chart configuration.

### TimeSeries.vue

- Visualizes timeseries data using eCharts with support for multiple stacked series and different axis aggregation.
- Loads data asynchronously via `useChartGenerator`.
- Renders a legend with toggle functionality.
- Supports click events for drill-down navigation.
- Automatically parses and formats date/time x-axis values.
- Supports condensed "short" mode for compact dashboards.

Sources:  
[ui/src/components/dashboard/sections/TimeSeries.vue:1-131]()

### Bar.vue

- Shows categorical bar charts stacked by categories and colored by metadata.
- Allows expanding collapsed categories with "view all" toggles.
- Legend supports interactive filtering.
- Uses `useChartGenerator` to asynchronously fetch and process aggregated data.
- Supports durations in axis labels when appropriate.

Sources:  
[ui/src/components/dashboard/sections/Bar.vue:1-140]()

### Table.vue

- Displays tabular data for audit or process metrics.
- Integrates `KsDataTable` for pagination, sorting, and filtering.
- Columns auto-detect special fields like IDs, States, and Dates to render custom components (link, execution status indicator).
- Uses quick filters and state filters for tabbed data presentation.
- Supports refreshing on route filter changes.

Sources:  
[ui/src/components/dashboard/sections/Table.vue:1-179]()

### Other Charts

- **Doughnut.vue** and **Pie.vue** (not detailed, but follow similar pattern to Bar.vue): Show part-to-whole relationship charts.
- **KPI.vue**: Single metric component for key performance indicators.
- **Markdown.vue**: Renders markdown content, often for descriptive elements or rich text annotations.

All charts use the centralized composable `useChartGenerator` for data fetching and filter application.

Sources:  
[ui/src/components/dashboard/sections/KPI.vue](),  
[ui/src/components/dashboard/sections/Markdown.vue]()

---

## Dashboard Store (Pinia)

The `useDashboardStore` in Pinia acts as the single source of truth for dashboard state and operations on the client-side:

- Holds `dashboardList`, `activeDashboard`, `chartErrors`, and other UI state like `sourceCode` for YAML editor.
- Methods to **list**, **load**, and **save** dashboards via backend API.
- Supports loading default dashboards bundled inside the UI or configured by tenant admins.
- Implements logic to determine the active dashboard by route, localStorage key, or tenant defaults.
- Integrates with filtering and unsaved changes tracking.

Key API interactions through the store include:

- `list()`: Searching dashboards from the backend.
- `load(id)`: Retrieves dashboard by ID from backend, falls back to bundled default if not found.
- `saveDefaults()`: Saves tenant-level default dashboard settings.

LocalStorage and URL parameter integration ensures user context is respected.

Sources:  
[ui/src/stores/dashboard.ts:1-172]()

---

## Backend DashboardController REST API

The REST API for dashboard management is provided by `DashboardController` (Micronaut Framework):

### Endpoints

- `GET /api/v1/{tenant}/dashboards`: List dashboards with pagination and search support [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:107-113]().
- `GET /api/v1/{tenant}/dashboards/{id}`: Fetch dashboard by id, returning a default if 'default' id is requested. Bundled dashboards have a special YAML source header prepended [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:116-131]().
- `POST /api/v1/{tenant}/dashboards`: Create a new dashboard from YAML source [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:141-184]().
- `POST /api/v1/{tenant}/dashboards/validate`: Validate YAML configuration for dashboards, returning constraint violations and syntax errors [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:185-210]().

### Bundled Default Dashboards

Kept as static YAML resources inside the backend:

- `default_main_definition.yaml`
- `default_flow_definition.yaml`
- `default_namespace_definition.yaml`

These provide fallback dashboards if none are configured in the database or if custom dashboards are disabled.

### Data Flow

Incoming YAML dashboard definitions are parsed into `Dashboard` model instances and validated. The controller routes storage requests to `DashboardRepositoryInterface` for persistence and querying.

Supporting classes like `ModelValidator` enforce schema constraints. Data returned to clients includes the parsed charts and metadata.

```mermaid
flowchart TD
    ClientApp[Frontend HTTP Client] -->|GET/POST| DC[DashboardController]
    DC --> Repo[DashboardRepositoryInterface]
    DC --> Validator[ModelValidator]
    DC -.-> Defaults[Bundled YAML Defaults]
```

Sources:  
[webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:73-185]()

---

## Dashboard Editor and YAML Configuration

Dashboards are declared in YAML format. The UI provides an editor with multiple modes:

- **NONE**: Full-screen YAML editor view.
- **DOC**: Split view showing YAML editor + dashboard plugin documentation.
- **CHART**: Live preview of the currently edited chart in the YAML.
- **DASHBOARD**: Full dashboard preview rendered from YAML.

Each dashboard YAML contains:

```yaml
id: string
title: string
description: string
charts:
  - id: string
    type: string (plugin type like io.kestra.plugin.core.dashboard.chart.Bar)
    chartOptions:
      displayName: string
      width: int (1-12 grid units)
    data:
      # Chart-specific data columns and config
```

This structure supports complex multi-chart dashboards combining various chart types.

Sources:  
[ui/src/components/dashboard/components/Editor.vue:140-160]()  
[ui/src/components/dashboard/components/Create.vue:60-85]()  
[webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:110-120]()

---

## Summary

Kestra's Dashboard and Analytics system provides:

- A highly modular frontend structure with a top-level `Dashboard.vue` component feeding `Sections.vue` layout and a set of specialized chart components.
- Support for lazy-loading charts, configurable layouts (12 column grid), and rich interactivity (legends, drill-down, exports).
- A Pinia-based dashboard store managing loading, saving, and error states with integration to backend via REST.
- A comprehensive backend REST API that allows YAML-based dashboard creation, validation, and listing with bundled default dashboards as fallback.
- Developer-friendly parsing and validation with reusable YAML utilities and the ability to extend charts with new plugins.
- Strong use of composables and reactive Vue.js patterns to maintain state synchronization between filters, charts, and dashboard metadata.

This system enables flexible visibility into orchestration workflows with dynamic, customizable observability at the namespace, flow, or global levels.

---

# References to Key Code Artifacts

| Concept                        | Code Entity / File                                                       |
|-------------------------------|-------------------------------------------------------------------------|
| Dashboard Root Component       | `Dashboard.vue` [ui/src/components/dashboard/Dashboard.vue:1-189]()    |
| Dashboard Store (Pinia)        | `useDashboardStore` [ui/src/stores/dashboard.ts:1-172]()                |
| Dashboard API Controller       | `DashboardController` [webserver/src/main/java/io/kestra/webserver/controllers/api/DashboardController.java:75-185]() |
| Sections Layout Container      | `Sections.vue` [ui/src/components/dashboard/sections/Sections.vue:1-95]() |
| TimeSeries Chart Component     | `TimeSeries.vue` [ui/src/components/dashboard/sections/TimeSeries.vue:1-131]() |
| Bar Chart Component            | `Bar.vue` [ui/src/components/dashboard/sections/Bar.vue:1-140]()        |
| Table Chart Component          | `Table.vue` [ui/src/components/dashboard/sections/Table.vue:1-179]()    |
| Dashboard YAML Editor          | `Editor.vue` [ui/src/components/dashboard/components/Editor.vue:140-160]() |
| Chart Data Generator Composable| `useChartGenerator` [ui/src/components/dashboard/composables/useDashboards.ts:1-70]() |

---

# Diagrams to Bridge Natural Language to Code Entities

### Dashboard UI to Backend API Flow

```mermaid
graph TD
    DV["Dashboard.vue"]
    DS["useDashboardStore"]
    DC["DashboardController"]
    DR["DashboardRepositoryInterface"]

    DV --> DS
    DS --> DC
    DC --> DR
```

### Chart Rendering Pipeline

```mermaid
graph LR
    SE["Sections.vue"]
    CC["Chart Components"]
    CHG["useChartGenerator"]
    API["DashboardController"]
    
    SE --> CC
    CC --> CHG
    CHG --> API
```

Sources: See above inline citations for all file references.

---

# Page: Navigation and Layout

# Navigation and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/App.vue](ui/src/App.vue)
- [ui/src/components/ContextInfoContent.vue](ui/src/components/ContextInfoContent.vue)
- [ui/src/components/MultiPanelEditorTabs.vue](ui/src/components/MultiPanelEditorTabs.vue)
- [ui/src/components/MultiPanelGenericEditorView.vue](ui/src/components/MultiPanelGenericEditorView.vue)
- [ui/src/components/MultiPanelTabs.vue](ui/src/components/MultiPanelTabs.vue)
- [ui/src/components/content/ApiDoc.vue](ui/src/components/content/ApiDoc.vue)
- [ui/src/components/content/ApiDocee.vue](ui/src/components/content/ApiDocee.vue)
- [ui/src/components/content/GuidesChildCard.vue](ui/src/components/content/GuidesChildCard.vue)
- [ui/src/components/content/ProseA.vue](ui/src/components/content/ProseA.vue)
- [ui/src/components/content/SupportLinks.vue](ui/src/components/content/SupportLinks.vue)
- [ui/src/components/dashboard/components/Header.vue](ui/src/components/dashboard/components/Header.vue)
- [ui/src/components/docs/ContextChildCard.vue](ui/src/components/docs/ContextChildCard.vue)
- [ui/src/components/docs/ContextDocs.vue](ui/src/components/docs/ContextDocs.vue)
- [ui/src/components/docs/ContextDocsMenu.vue](ui/src/components/docs/ContextDocsMenu.vue)
- [ui/src/components/docs/ContextDocsSearch.vue](ui/src/components/docs/ContextDocsSearch.vue)
- [ui/src/components/docs/Docs.vue](ui/src/components/docs/Docs.vue)
- [ui/src/components/docs/DocsLayout.vue](ui/src/components/docs/DocsLayout.vue)
- [ui/src/components/docs/RecursiveToc.vue](ui/src/components/docs/RecursiveToc.vue)
- [ui/src/components/docs/Toc.vue](ui/src/components/docs/Toc.vue)
- [ui/src/components/docs/docsUtils.ts](ui/src/components/docs/docsUtils.ts)
- [ui/src/components/executions/overview/Overview.vue](ui/src/components/executions/overview/Overview.vue)
- [ui/src/components/flows/MultiPanelFlowEditorView.vue](ui/src/components/flows/MultiPanelFlowEditorView.vue)
- [ui/src/components/flows/useFilesPanels.ts](ui/src/components/flows/useFilesPanels.ts)
- [ui/src/components/flows/useNoCodePanels.ts](ui/src/components/flows/useNoCodePanels.ts)
- [ui/src/components/inputs/FileExplorer.vue](ui/src/components/inputs/FileExplorer.vue)
- [ui/src/components/inputs/FlowFileEditorTab.vue](ui/src/components/inputs/FlowFileEditorTab.vue)
- [ui/src/components/layout/BookmarkLink.vue](ui/src/components/layout/BookmarkLink.vue)
- [ui/src/components/layout/BookmarkLinkList.vue](ui/src/components/layout/BookmarkLinkList.vue)
- [ui/src/components/layout/ContextNews.vue](ui/src/components/layout/ContextNews.vue)
- [ui/src/components/layout/SideBar.vue](ui/src/components/layout/SideBar.vue)
- [ui/src/components/layout/TopNavBar.vue](ui/src/components/layout/TopNavBar.vue)
- [ui/src/components/misc/RowLink.vue](ui/src/components/misc/RowLink.vue)
- [ui/src/components/namespaces/components/NamespaceFilesEditorView.vue](ui/src/components/namespaces/components/NamespaceFilesEditorView.vue)
- [ui/src/components/no-code/utils/useKeyboardSave.ts](ui/src/components/no-code/utils/useKeyboardSave.ts)
- [ui/src/components/plugins/PluginCatalog.vue](ui/src/components/plugins/PluginCatalog.vue)
- [ui/src/components/plugins/PluginDocumentation.vue](ui/src/components/plugins/PluginDocumentation.vue)
- [ui/src/components/plugins/PluginDocumentationWrapper.vue](ui/src/components/plugins/PluginDocumentationWrapper.vue)
- [ui/src/components/plugins/PluginList.vue](ui/src/components/plugins/PluginList.vue)
- [ui/src/components/plugins/PluginListWrapper.vue](ui/src/components/plugins/PluginListWrapper.vue)
- [ui/src/components/plugins/PluginUnified.vue](ui/src/components/plugins/PluginUnified.vue)
- [ui/src/components/settings/components/block/Block.vue](ui/src/components/settings/components/block/Block.vue)
- [ui/src/composables/useBaseNamespaces.ts](ui/src/composables/useBaseNamespaces.ts)
- [ui/src/composables/useStoredPanels.ts](ui/src/composables/useStoredPanels.ts)
- [ui/src/override/components/LeftMenu.vue](ui/src/override/components/LeftMenu.vue)
- [ui/src/override/components/flows/panelDefinition.ts](ui/src/override/components/flows/panelDefinition.ts)
- [ui/src/override/components/layout/DefaultLayout.vue](ui/src/override/components/layout/DefaultLayout.vue)
- [ui/src/override/components/useLeftMenu.ts](ui/src/override/components/useLeftMenu.ts)
- [ui/src/stores/fileExplorer.ts](ui/src/stores/fileExplorer.ts)
- [ui/src/styles/vendor.scss](ui/src/styles/vendor.scss)
- [ui/src/utils/multiPanelTypes.ts](ui/src/utils/multiPanelTypes.ts)
- [ui/src/utils/pluginUtils.ts](ui/src/utils/pluginUtils.ts)
- [ui/tests/storybook/components/MultiPanelTabs.stories.tsx](ui/tests/storybook/components/MultiPanelTabs.stories.tsx)
- [ui/tests/storybook/components/logs/LogLine.stories.jsx](ui/tests/storybook/components/logs/LogLine.stories.jsx)
- [ui/tests/storybook/layout/SideBar.stories.jsx](ui/tests/storybook/layout/SideBar.stories.jsx)
- [ui/tests/unit/components/docs/Toc.spec.ts](ui/tests/unit/components/docs/Toc.spec.ts)
- [ui/tests/unit/components/inputs/FlowFileEditorTab.spec.ts](ui/tests/unit/components/inputs/FlowFileEditorTab.spec.ts)

</details>



The Kestra UI employs a comprehensive layout and navigation system providing a cohesive user experience in workflow orchestration. This system integrates a persistent global menu, dynamic top navigation, contextual info panels, and embedded documentation support. The architecture separates global navigation from detailed contextual information, enabling users to maintain operational awareness while engaging with complex workflows, plugins, and documentation.

---

## Core Layout Components

The layout core is composed of a left navigational sidebar (`SideBar.vue`, `LeftMenu.vue`), a top navigation bar (`TopNavBar.vue`), and optional context-related components on the right such as `ContextInfoBar.vue`. The system underpins flexibility, state synchronization, and user customization.

### Left Navigation: `SideBar.vue` and `LeftMenu.vue`

- **`LeftMenu.vue`** acts as a wrapper around `SideBar.vue`, mediating layout decisions based on screen breakpoints and managing footer components (e.g., authentication, environment, onboarding/product tours). It provides responsive behavior switching between full sidebar and overlay on small screens [ui/src/override/components/LeftMenu.vue:2-18]().
- **`SideBar.vue`** defines the comprehensive sidebar menu with:
  - Collapsible sections implemented via `KsSideBarSection`.
  - Support for context menu on right-click to open a sidebar customization modal (`SidebarCustomizeModal.vue`).
  - Dynamic menu rendered from the composable `useLeftMenu`, which constructs hierarchical menu data, including bookmarks (`useBookmarksStore`).
  - State synchronization of collapse and section state through `useLayoutStore`.
  - Swipe gesture support for collapsing the menu on touch devices.
  - Active link highlighting based on current route matching [ui/src/components/layout/SideBar.vue:1-170]().

**Menu Structure and Generation**

The sidebar menu comes from the composable `useLeftMenu` which:

- Defines a hierarchical menu, segmenting workspace features (e.g., "Dashboards", "Flows", "Executions") and admin tools.
- Associates Vue Router route names and paths to menu items.
- Assigns icons from material design icon components.
- Facilitates filtering and conditional visibility of items based on feature flags or authorization [ui/src/override/components/useLeftMenu.ts:38-180]().

This architecture allows dynamic and contextual sidebar generation with customization ability (ordering, visibility).

### Top Navigation: `TopNavBar.vue`

- The top navigation bar injects page-level context including title, breadcrumbs, and optional description.
- It leverages Vue's `<Teleport>` to insert these elements into dedicated slots in the main layout shell (`#topnav-title-slot`, `#topnav-description-slot`, `#topnav-actions-slot`).
- The component communicates with a centralized Pinia store `useTopNavStore` to store and update metadata (title, breadcrumb) and handles ownership using a Symbol `id` to prevent stale state during rapid route changes.
- Reactivity and lifecycle hooks (`onMounted`, `onUnmounted`) maintain the consistency of displayed navigation context [ui/src/components/layout/TopNavBar.vue:1-56]().

### Contextual Information Bar: `ContextInfoBar.vue`

- Renders supplementary info and content based on current navigational context.
- Can host documentation links, plugin details, or other relevant content associated with the current page or selection.
- Integrates with the main layout to conditionally show/hide based on app state or user interaction.
- Often hosts the documentation browser components such as `ContextDocs.vue` which renders help or related docs on the side panel [inferred from overall context].

---

## Documentation and Plugin Browsing System

Kestra integrates documentation and plugin references closely into the UI to facilitate developer self-service and discovery.

### Documentation Browser

- The docs browser is composed of `ContextDocs.vue`, `DocsLayout.vue`, and `Toc.vue`:
  - **`ContextDocs.vue`** manages displaying documentation pages, with navigation history and back-button support. It fetches markdown content, cleans it of MDX imports and JSX fragments, and renders via `KsMarkdown` with a set of custom components for richer rendering (cards, images, support links) [ui/src/components/docs/ContextDocs.vue:1-148]().
  - **`DocsLayout.vue`** provides the dual panel structure: a side TOC menu and main content pane, responsive for smaller devices with toggling [ui/src/components/docs/DocsLayout.vue:9-39]() (file previewed).
  - **`Toc.vue`** builds and renders the table of contents, fetching hierarchical docs tree from the store, supporting search and selection, enabling quick navigation across docs topics [ui/src/components/docs/Toc.vue:55-120]().

### Plugin Documentation Viewer

- The plugin docs UI includes `Plugin.vue` and `PluginDocumentation.vue`.
- **`Plugin.vue`** manages navigation stack within plugin docs (groups, subgroups, individual plugin types). It supports drill-down navigation and search filtering.
- **`PluginDocumentation.vue`** renders detailed plugin info including:
  - Plugin metadata (name, class/type, version, summary).
  - JSON schema rendered via the embedded `SchemaToHtml` component which converts plugin schemas to human-readable HTML and markdown.
  - Navigation chips for sections within the schema.
  - Provides release notes links and copy functionality for plugin type strings.
  - Automatically responds to theme changes for correct syntax highlighting and styling (dark/light mode) [ui/src/components/plugins/PluginDocumentation.vue:1-91]().

**Integrated Documentation Interaction**

Documentation pages, plugin references, and contextual info bars interact to provide a seamless knowledge discovery experience during workflow editing or monitoring.

---

## Overall Layout System and Theme Switching

### Application Shell and Layout Integration (`App.vue`)

- The root component `App.vue` stitches the main layout:
  - Injects the global top navigation bar (`AppTopNavBar`, an alias/override of `TopNavBar.vue`) conditionally.
  - Injects page layouts dynamically using the route meta (`route.meta.layout`), falling back to `DefaultLayout`.
  - Manages application loading state, initialization tasks such as config loading, authentication, document URL template initialization, and analytics setup.
  - Applies theme switching and font scaling using utility composables.
  - Provides global error and tour overlays [ui/src/App.vue:1-126]().

### Layout State via Pinia Stores

| Store           | Purpose                                       | Key Properties & Usage                                        |
|-----------------|------------------------------------------------|--------------------------------------------------------------|
| `useLayoutStore` | Controls sidebar collapse, and menu sections state | `sideMenuCollapsed`, `menuSectionsCollapsed` [SideBar.vue:150]()|
| `useTopNavStore` | Stores and exposes top navigation metadata      | `title`, `breadcrumb`, `description`, `ownerId` [TopNavBar.vue:32-50]()|
| `useMiscStore`   | Holds global state such as theme (`light` or `dark`) | Used for theme switching and UI state [PluginDocumentation.vue:77-81]()|

### Theme Switching

- Managed globally via `useThemeCycle` composable, which watches and switches CSS classes on the root document element to toggle between dark and light modes.
- Plugin documentation and other components are reactive to theme changes, adjusting syntax highlighting and component appearance accordingly.
- Theme switching is coordinated during app initialization (`App.vue`) and can be triggered dynamically [ui/src/App.vue:62-63](), [ui/src/components/plugins/PluginDocumentation.vue:77-81]().

---

## Mermaid Diagrams

### Navigation Component Interaction: Navigation Shell and Logic

```mermaid
graph TD
    subgraph "Navigation Shell"
        LeftMenu["LeftMenu.vue"] --> SideBar["SideBar.vue"]
        TopNavBar["TopNavBar.vue"] --> TopNavBarSlots["#topnav-title-slot, #topnav-description-slot, #topnav-actions-slot"]
    end

    subgraph "Logic and State"
        UseLeftMenu["useLeftMenu.ts"] --> MenuItems["MenuItem[]"]
        MenuItems --> SideBar
        UseTopNavStore["useTopNavStore.ts"] --> TopNavBar
        UseLayoutStore["useLayoutStore.ts"] --> SideBar
        UseBookmarksStore["useBookmarksStore.ts"] --> "Render Bookmarks"
    end

    SideBar --> "Bookmarks"
    SideBar --> UseLayoutStore
    TopNavBar --> UseTopNavStore
```

Sources:  
[ui/src/override/components/LeftMenu.vue:1-18](),  
[ui/src/components/layout/SideBar.vue:1-170](),  
[ui/src/components/layout/TopNavBar.vue:1-56](),  
[ui/src/override/components/useLeftMenu.ts:38-180]().

---

### Plugin Documentation Data Flow and Rendering

```mermaid
sequenceDiagram
    participant PluginList as PluginList.vue
    participant PluginDoc as PluginDocumentation.vue
    participant PluginsStore as usePluginsStore.ts
    participant SchemaRenderer as SchemaToHtml.vue

    PluginList->>PluginDoc: Pass currentPluginDocumentation
    PluginDoc->>PluginsStore: Retrieve plugin metadata & icons
    PluginDoc->>SchemaRenderer: Render JSON schema with pluginType & theme mode
    SchemaRenderer-->>PluginDoc: Return HTML & Markdown components
    PluginDoc->>PluginDoc: Render KsMarkdown with markdown content
```

Sources:  
[ui/src/components/plugins/PluginList.vue:183-188](),  
[ui/src/components/plugins/PluginDocumentation.vue:1-91]().

---

## Summary

The Kestra frontend layout and navigation system are designed for robust extensibility and user customization. Core components like `LeftMenu.vue` (wrapping `SideBar.vue`) and `TopNavBar.vue` provide persistent navigation and context, coordinated via Pinia stores for state synchronization. Documentation and plugin browsing are tightly integrated through specialized components and layouts, ensuring quick access to knowledge during workflow orchestration. Global layout concerns such as theme switching and loading are managed centrally in `App.vue`, yielding a consistent and responsive user interface.

---

Sources:  
- ui/src/App.vue:1-126  
- ui/src/components/layout/SideBar.vue:1-170  
- ui/src/override/components/LeftMenu.vue:1-18  
- ui/src/components/layout/TopNavBar.vue:1-57  
- ui/src/override/components/useLeftMenu.ts:38-180  
- ui/src/components/plugins/PluginDocumentation.vue:1-91  
- ui/src/components/plugins/PluginList.vue:183-188  
- ui/src/components/docs/ContextDocs.vue:1-148  
- ui/src/components/docs/DocsLayout.vue:9-39  
- ui/src/components/docs/Toc.vue:55-120

---

# Page: AI Copilot Integration

# AI Copilot Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/src/assets/copilot-illustration.png](ui/src/assets/copilot-illustration.png)
- [ui/src/components/ai/copilot/CopilotArtefactDraft.vue](ui/src/components/ai/copilot/CopilotArtefactDraft.vue)
- [ui/src/components/ai/copilot/CopilotChat.vue](ui/src/components/ai/copilot/CopilotChat.vue)
- [ui/src/components/ai/copilot/CopilotComposer.vue](ui/src/components/ai/copilot/CopilotComposer.vue)
- [ui/src/components/ai/copilot/CopilotMarkAnimation.vue](ui/src/components/ai/copilot/CopilotMarkAnimation.vue)
- [ui/src/components/ai/copilot/CopilotMessage.vue](ui/src/components/ai/copilot/CopilotMessage.vue)
- [ui/src/components/ai/copilot/CopilotPage.vue](ui/src/components/ai/copilot/CopilotPage.vue)
- [ui/src/components/ai/copilot/CopilotThinking.vue](ui/src/components/ai/copilot/CopilotThinking.vue)
- [ui/src/components/ai/copilot/ProposedActionCard.vue](ui/src/components/ai/copilot/ProposedActionCard.vue)
- [ui/src/components/ai/copilot/types.ts](ui/src/components/ai/copilot/types.ts)
- [ui/src/components/ai/copilot/useAiChat.ts](ui/src/components/ai/copilot/useAiChat.ts)
- [ui/tests/unit/components/ai/copilot/CopilotChat.spec.ts](ui/tests/unit/components/ai/copilot/CopilotChat.spec.ts)
- [ui/tests/unit/components/ai/copilot/CopilotMarkAnimation.spec.ts](ui/tests/unit/components/ai/copilot/CopilotMarkAnimation.spec.ts)
- [ui/tests/unit/components/ai/copilot/CopilotMessage.spec.ts](ui/tests/unit/components/ai/copilot/CopilotMessage.spec.ts)
- [ui/tests/unit/components/ai/copilot/CopilotThinking.spec.ts](ui/tests/unit/components/ai/copilot/CopilotThinking.spec.ts)
- [ui/tests/unit/components/ai/copilot/copilotToolCatalog.spec.ts](ui/tests/unit/components/ai/copilot/copilotToolCatalog.spec.ts)
- [ui/tests/unit/components/ai/copilot/useAiChat.spec.ts](ui/tests/unit/components/ai/copilot/useAiChat.spec.ts)
- [ui/tests/unit/components/dashboard/DrillDownDrawer.spec.ts](ui/tests/unit/components/dashboard/DrillDownDrawer.spec.ts)
- [ui/tests/unit/components/dashboard/Header.spec.ts](ui/tests/unit/components/dashboard/Header.spec.ts)
- [ui/tests/unit/components/docs/Docs.spec.ts](ui/tests/unit/components/docs/Docs.spec.ts)
- [ui/tests/unit/components/logs/logToolbarLayout.spec.ts](ui/tests/unit/components/logs/logToolbarLayout.spec.ts)
- [ui/tests/unit/composables/contextButtons.spec.ts](ui/tests/unit/composables/contextButtons.spec.ts)
- [ui/tests/unit/composables/useLogDisplay.spec.ts](ui/tests/unit/composables/useLogDisplay.spec.ts)
- [ui/tests/unit/composables/usePwaInstall.spec.ts](ui/tests/unit/composables/usePwaInstall.spec.ts)
- [ui/tests/unit/composables/useRouteContext.spec.ts](ui/tests/unit/composables/useRouteContext.spec.ts)
- [webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java](webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/AiConfiguration.java](webserver/src/main/java/io/kestra/webserver/services/ai/AiConfiguration.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/AiService.java](webserver/src/main/java/io/kestra/webserver/services/ai/AiService.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceInterface.java](webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceInterface.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java](webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/KestraDocsContextTool.java](webserver/src/main/java/io/kestra/webserver/services/ai/KestraDocsContextTool.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/MetadataAppenderChatModelListener.java](webserver/src/main/java/io/kestra/webserver/services/ai/MetadataAppenderChatModelListener.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/PosthogChatModelListener.java](webserver/src/main/java/io/kestra/webserver/services/ai/PosthogChatModelListener.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiAiService.java](webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiAiService.java)
- [webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiConfiguration.java](webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiConfiguration.java)
- [webserver/src/main/java/io/kestra/webserver/services/posthog/PosthogService.java](webserver/src/main/java/io/kestra/webserver/services/posthog/PosthogService.java)
- [webserver/src/test/java/io/kestra/webserver/controllers/api/AiControllerTest.java](webserver/src/test/java/io/kestra/webserver/controllers/api/AiControllerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ExpressionContextServiceTest.java](webserver/src/test/java/io/kestra/webserver/services/ExpressionContextServiceTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ai/AiProviderConfigurationBindingTest.java](webserver/src/test/java/io/kestra/webserver/services/ai/AiProviderConfigurationBindingTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ai/AiServiceManagerTest.java](webserver/src/test/java/io/kestra/webserver/services/ai/AiServiceManagerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ai/MetadataAppenderChatModelListenerTest.java](webserver/src/test/java/io/kestra/webserver/services/ai/MetadataAppenderChatModelListenerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ai/PosthogChatModelListenerTest.java](webserver/src/test/java/io/kestra/webserver/services/ai/PosthogChatModelListenerTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/ai/gemini/GeminiAiServiceTest.java](webserver/src/test/java/io/kestra/webserver/services/ai/gemini/GeminiAiServiceTest.java)
- [webserver/src/test/java/io/kestra/webserver/services/posthog/PosthogServiceTest.java](webserver/src/test/java/io/kestra/webserver/services/posthog/PosthogServiceTest.java)

</details>



The AI Copilot integration embeds an interactive, natural language-driven assistant into the Kestra UI, enabling users to author, modify, and optimize workflow and dashboard configurations using simple textual prompts. This integration consists of frontend Vue.js components tightly coupled with backend AI services to bridge natural language requests and Kestra’s internal YAML entities.

---

## Architecture Overview

The AI Copilot system involves significant collaboration between frontend Vue components and backend Micronaut services interfacing with Large Language Models (LLMs), currently Google Gemini via the langchain4j framework.

### Component Interaction Diagram: Natural Language to Code Entity

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space (UI)"]
        AiCopilot["AiCopilot.vue (Prompt Input)"] --> AiCopilotWrapper["AiCopilotWrapper.vue (Context, State)"]
    end

    subgraph FrontendState["Frontend State Management (Pinia Store)"]
        AiCopilotWrapper --> aiTS["ai.ts (Pinia Store)"]
        AiCopilotWrapper --> EditorComponent["Editor Components (NoCode.vue, EditorWrapper.vue)"]
    end

    subgraph Backend["Code Entity Space (Backend)"]
        AiController["AiController.java (REST API)"] --> AiServiceManager["AiServiceManager.java"]
        AiServiceManager --> GeminiAiService["GeminiAiService.java"]
        GeminiAiService --> FlowAiCopilot["FlowAiCopilot Service"]
        GeminiAiService --> DashboardAiCopilot["DashboardAiCopilot Service"]
        FlowAiCopilot --> langchain4j["langchain4j (LLM ChatModel API)"]
    end

    aiTS -- "HTTP POST /api/v1/main/ai/generate/{type}" --> AiController
    EditorComponent -- "YAML content update events" --> MonacoEditor["MonacoEditor.vue"]

```

**Sources:** [ui/src/components/ai/AiCopilot.vue:1-150](), [ui/src/components/ai/AiCopilotWrapper.vue:1-131](), [webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java:20-122](), [webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java:31-112]()

---

## Backend Implementation

The backend implements the core AI services facilitating generation and interaction with LLMs, abstracted via Kestra’s AI service interface.

### AiServiceManager

`AiServiceManager` is a singleton responsible for managing AI service instances and routing requests:

- **Initialization:** On startup, it reads configured AI providers (from `kestra.ai.providers`) and instantiates corresponding AI service instances, currently only supporting the "gemini" type in OSS [webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java:31-112]().
- **Legacy Compatibility:** It supports fallback legacy configuration for single providers.
- **Provider Management:** It holds a map of AI services keyed by provider ID and tracks the default provider.
- **Runtime Behavior:** It throws errors for unsupported provider types in OSS (e.g., OpenAI or Anthropic require enterprise edition) [webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java:130-135]().

### GeminiAiService

`GeminiAiService` extends the generic `AiService` for Google Gemini LLM integration:

- **Model Setup:** Configures the Gemini model parameters like API key, model name (default `"gemini-2.5-flash"`), temperature (default `0.7`), and token limits from `GeminiConfiguration` [webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiAiService.java:29-104](), [webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiConfiguration.java:14-47]().
- **Mutual TLS Support:** Builds HTTP client with optional `clientPem` and `caPem` certificates for mTLS connections using `JdkHttpClientBuilder` [webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiAiService.java:81-101]().
- **Chat Models:** Provides both standard and streaming chat models configured with thinking depth, custom headers, and timeout options.
- **Integrates with:** Kestra’s flow/dashboards AI copilot services and plugins context tools for enhanced prompts.

### AiController REST API

The `AiController` exposes REST endpoints for frontend interaction:

- **Generate Flow YAML:** `POST /api/v1/main/ai/generate/flow` accepts a prompt, optional existing YAML, a namespace, and provider ID; returns generated or modified flow YAML [webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java:43-60]().
- **Generate Dashboard YAML:** `POST /api/v1/main/ai/generate/dashboard` supports similar requests for dashboards [webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java:61-76]().
- **List AI Providers:** `GET /api/v1/main/ai/providers` returns configured AI providers for frontend selection UI [webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java:87-94]().
- **Error Handling:** Responds with HTTP 503 when no provider is configured or when the requested provider is not available [webserver/src/test/java/io/kestra/webserver/controllers/api/AiControllerTest.java:31-52]().

---

## Frontend Integration

The frontend uses multiple Vue components and a Pinia store to manage the AI Copilot lifecycle and communication.

### AiCopilot.vue and AiCopilotWrapper.vue Components

- **AiCopilot.vue**: The main composable and UI for the assistant panel. It renders:

  - Prompt input text area (`CopilotComposer.vue`),
  - Messages transcript including tool calls, results, and draft YAML proposals (`CopilotMessage.vue` and `CopilotArtefactDraft.vue`),
  - Context pills reflecting current editor scope,
  - Provider selection dropdown if multiple AI backends are configured.

- **AiCopilotWrapper.vue**: Wraps the AI Copilot UI and integrates it with the current editor context, managing panel visibility, and click outside detection except for the provider popover, identified with `AI_PROVIDER_POPPER_CLASS`. It emits generated YAML back to the editor for injection [ui/src/components/ai/AiCopilot.vue:1-150](), [ui/src/components/ai/AiCopilotWrapper.vue:1-131]().

### Pinia ai.ts Store and Data Flow

- Stores AI chat state (`messages`, `status`, `streaming`) and user quota,
- Executes backend calls to `AiController` endpoints,
- Reads `X-Kestra-User-Id` header to associate users and tracks usage limits via `x-kestra-ai-quota` header,
- Supports interrupting or retrying streams,
- Emits AI-generated YAML drafts to be applied or opened in editor components [ui/src/stores/ai.ts:1-53]().

### Triggering the AI Copilot from Editor

- The editor components such as `NoCode.vue` or `EditorWrapper.vue` include an AI Copilot button or action that opens `AiCopilotWrapper.vue`.
- The current YAML content of the editor session and namespace context are passed down to the AI Copilot,
- Upon user submitting a prompt, the Pinia store posts to the backend API to generate YAML,
- The AI Copilot emits the "generated-yaml" event with the draft, which editor components handle to update the Monaco Editor content accordingly,
- The user can accept or reject the generated YAML draft via UI controls in `CopilotArtefactDraft.vue`.


---

## AI Generation Lifecycle: Draft / Accept / Reject

The AI Copilot follows a rigorous flow to handle AI-generated YAML drafts safely:

1. **Draft:** The AI returns a YAML draft wrapped in a tool result message (`artefact_draft` event) which is rendered read-only in a syntax-highlighted preview [ui/src/components/ai/copilot/CopilotArtefactDraft.vue:1-121]().
2. **Validate:** The draft is validated before enabling application; validation status and constraints are surfaced inline.
3. **Accept:** If valid, clicking "Apply" or "Open in Editor" sends the draft YAML back to the editor to replace or merge existing content.
4. **Reject:** The user can discard the draft, which cleans up the proposed changes and returns the UI to a prior state.

This flow prevents unintentional overwrites and allows careful user review before modification of workflow or dashboard configurations.

---

## Data Flow Sequence Diagram

```mermaid
sequenceDiagram
  participant User as U
  participant AiWrapper as ACW
  participant AiComponent as AC
  participant AiStore as S
  participant AiApi as B
  participant GeminiService as GS

  U->>AC: User inputs prompt, e.g. "Create flow to read S3 bucket"
  AC->>S: sendChat(prompt, currentYaml, namespaceContext)
  S->>B: POST /api/v1/main/ai/generate/flow with prompt + context
  B->>GS: invoke GeminiAiService.generateFlow(prompt, tenantId, etc)
  GS->>GS: FlowAiCopilot generates enriched prompt with schemas, plugins
  GS->>LLM: Send prompt to langchain4j Google Gemini ChatModel
  LLM-->>GS: Stream generated YAML draft
  GS-->>B: Return completed YAML draft
  B-->>S: HTTP 200 + generated YAML + quota headers
  S-->>AC: update messages, status, quota info
  AC-->>ACW: emit "generated-yaml" event
  ACW->>Editor: inject generated YAML into editor content
```

---

## Summary of AI Copilot Code Entities and Relationships

| System Area         | Code Entities                               | Description                                         |
|---------------------|---------------------------------------------|-----------------------------------------------------|
| Frontend Vue UI     | `AiCopilot.vue`, `AiCopilotWrapper.vue`, `CopilotArtefactDraft.vue`, `CopilotMessage.vue` | User interaction, message display, draft lifecycle  |
| Frontend State Store | `ai.ts` Pinia store                         | Manages chat state, API calls, quota tracking       |
| Backend AI Manager   | `AiServiceManager.java`                     | Singleton creation and management of AI services    |
| Backend Gemini Service | `GeminiAiService.java`, `GeminiConfiguration.java` | Google Gemini LLM integration and configuration     |
| Backend API          | `AiController.java`                         | REST API endpoints for AI generation and providers  |
| Prompt Authoring     | `FlowAiCopilot`, `DashboardAiCopilot`      | Enrich natural language requests with JSON schemas and plugin metadata for prompt context |

---

## References

- `ui/src/components/ai/AiCopilot.vue` (lines 1–150)
- `ui/src/components/ai/AiCopilotWrapper.vue` (lines 1–131)
- `ui/src/components/ai/copilot/CopilotArtefactDraft.vue` (lines 1–122)
- `ui/src/stores/ai.ts` (first 53 lines)
- `webserver/src/main/java/io/kestra/webserver/controllers/api/AiController.java` (lines 20–122)
- `webserver/src/main/java/io/kestra/webserver/services/ai/AiServiceManager.java` (lines 31–112)
- `webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiAiService.java` (lines 29–104)
- `webserver/src/main/java/io/kestra/webserver/services/ai/gemini/GeminiConfiguration.java` (lines 14–47)
- `webserver/src/test/java/io/kestra/webserver/controllers/api/AiControllerTest.java` (lines 31–52)

---

# Explanation Complete

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ee-compile-check/action.yml](.github/actions/ee-compile-check/action.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/e2e-scheduling.yml](.github/workflows/e2e-scheduling.yml)
- [.github/workflows/ee-compile-check-manual.yml](.github/workflows/ee-compile-check-manual.yml)
- [.github/workflows/global-create-new-release-branch.yml](.github/workflows/global-create-new-release-branch.yml)
- [.github/workflows/global-start-release.yml](.github/workflows/global-start-release.yml)
- [.github/workflows/main-build.yml](.github/workflows/main-build.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release-docker.yml](.github/workflows/release-docker.yml)
- [.github/workflows/vulnerabilities-check.yml](.github/workflows/vulnerabilities-check.yml)
- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/jar/selfrun.bat](gradle/jar/selfrun.bat)
- [gradle/jar/selfrun.sh](gradle/jar/selfrun.sh)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [platform/build.gradle](platform/build.gradle)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)

</details>



## Purpose and Scope

This page documents the build system, CI/CD pipeline, testing infrastructure, and development environment setup for Kestra. It covers the Gradle-based multi-module build configuration, GitHub Actions workflows for continuous integration and deployment, artifact generation, and local development setup.

For information about the module structure and dependencies, see [Module Structure](#1.2). For details on the execution engine and runtime components, see [Execution Orchestration](#2.1).

---

## Gradle Build System

Kestra uses a sophisticated Gradle multi-module build system with a platform BOM (Bill of Materials) pattern to enforce consistent dependency versions across all modules.

### Platform BOM Architecture

```mermaid
graph TB
    subgraph "Version Management"
        Platform["platform/build.gradle<br/>BOM - Dependency Versions"]
    end
    
    subgraph "Core Modules"
        Model["model"]
        Processor["processor"]
        Script["script"]
        Core["core"]
    end
    
    subgraph "Storage & Persistence"
        JDBC["jdbc"]
        JDBCH2["jdbc-h2"]
        JDBCMySQL["jdbc-mysql"]
        JDBCPostgres["jdbc-postgres"]
        StorageLocal["storage-local"]
        RepoMemory["repository-memory"]
    end
    
    subgraph "Runtime"
        Executor["executor"]
        Scheduler["scheduler"]
        Worker["worker"]
        WebServer["webserver"]
        CLI["cli"]
    end
    
    subgraph "Frontend"
        UI["ui<br/>Vue.js + Vite"]
    end
    
    Platform -. "enforces versions" .-> Core
    Platform -. "enforces versions" .-> JDBC
    Platform -. "enforces versions" .-> WebServer
    Platform -. "enforces versions" .-> CLI
    
    Core --> Model
    Core --> Processor
    
    JDBCH2 --> JDBC
    JDBCMySQL --> JDBC
    JDBCPostgres --> JDBC
    
    JDBC --> Core
    JDBC --> Executor
    JDBC --> Scheduler
    
    WebServer --> Core
    WebServer --> Worker
    WebServer --> JDBC
    
    CLI --> Core
    CLI --> JDBC
    CLI --> WebServer
    CLI --> Executor
    CLI --> Scheduler
    CLI --> Worker
```

**Platform BOM Pattern**

The `platform` module acts as a centralized dependency version authority using Gradle's `java-platform` plugin [platform/build.gradle:1-11]().

Key version declarations include:
- **Micronaut Platform**: `4.10.17` [platform/build.gradle:35-35]()
- **Jackson**: `2.22.1` [platform/build.gradle:24-24]()
- **Cloud SDKs**: Google Cloud `26.86.0`, Azure `1.3.8`, AWS `2.51.3` [platform/build.gradle:37-39]()
- **Database Drivers**: H2 `2.4.240`, MySQL `26.7.0`, PostgreSQL `42.7.13` [platform/build.gradle:117-119]()

**Module Dependencies**

All non-platform modules enforce the platform BOM using `enforcedPlatform(project(":platform"))` [build.gradle:107-110](). The `cli` module acts as the main entry point, aggregating all server components [cli/build.gradle:64-70]().

For details, see [Gradle Build System](#4.1).

Sources: [platform/build.gradle:1-120](), [build.gradle:70-169](), [cli/build.gradle:64-70]()

---

## CI/CD Pipeline

Kestra uses GitHub Actions for continuous integration and deployment with multiple specialized workflows.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to develop/releases/*"]
        Tag["Tag v*"]
        Schedule["Scheduled"]
    end
    
    subgraph "Validation Workflows"
        BackendTests["Backend Tests"]
        FrontendTests["Frontend Tests"]
        EECheck["EE Compile Check<br/>(via Webhook)"]
    end
    
    subgraph "Publishing"
        DockerPublish["Docker Hub Publish<br/>kestra/kestra:develop"]
        MavenPublish["Maven Central Publish"]
    end
    
    subgraph "Security Scanning"
        OWASP["OWASP Dependency Check"]
        Trivy["Trivy Docker Scan"]
        CodeQL["CodeQL Analysis"]
    end
    
    PR --> BackendTests
    PR --> FrontendTests
    PR --> EECheck
    
    Push --> DockerPublish
    Push --> MavenPublish
    
    Schedule --> OWASP
    Schedule --> Trivy
    Schedule --> CodeQL
```

### Key Automation Components

- **Main Build**: Handles publishing of artifacts to Maven Central and images to Docker Hub when pushing to `develop` [ .github/workflows/main-build.yml:90-117]().
- **PR Validation**: Triggers backend and frontend tests, and includes a synchronous Enterprise Edition (EE) compile gate via a Kestra webhook [ .github/workflows/pull-request.yml:43-55]().
- **Security**: The build system includes daily scheduled OWASP dependency checking [ .github/workflows/vulnerabilities-check.yml:39-43]() and Trivy image scanning for both `develop` and `latest` tags [ .github/workflows/vulnerabilities-check.yml:75-84]().
- **Release Management**: Uses `net.researchgate.release` for automated versioning and tagging [build.gradle:28-28]().

For details, see [CI/CD Pipeline](#4.2).

Sources: [ .github/workflows/main-build.yml:1-185](), [ .github/workflows/pull-request.yml:1-160](), [ .github/workflows/vulnerabilities-check.yml:1-127](), [build.gradle:28-31]()

---

## Testing Infrastructure

Kestra implements a comprehensive testing strategy including unit, integration, and performance benchmarks.

### Test Organization

- **Unit and Integration**: Managed via Gradle subprojects. Parallel execution and caching are enabled globally [gradle.properties:4-5]().
- **Aggregation**: Uses `jacoco-report-aggregation` for unified coverage metrics [build.gradle:25-25]().
- **Benchmarking**: Includes a dedicated `jmh-benchmarks` module for performance testing [settings.gradle:40-40]().

### Backend Testing Environment

The backend tests utilize a shared `:tests` module [core/build.gradle:79-79]() and employ `testcontainers` for database and infrastructure mocking [core/build.gradle:93-94](). Tests are configured with high memory limits, such as `5g` max heap size in the webserver module [webserver/build.gradle:86-88]().

For details, see [Testing Infrastructure](#4.3).

Sources: [gradle.properties:1-7](), [build.gradle:23-25](), [core/build.gradle:77-98](), [webserver/build.gradle:86-88]()

---

## Development Environment

Kestra provides a standardized development environment to ensure consistency across the engineering team.

### Local Execution

Developers can run Kestra locally using Gradle tasks defined in the CLI module:
- **Local Mode**: `gradlew :cli:runLocal` runs Kestra with local configurations and H2 [cli/build.gradle:5-12]().
- **Standalone Mode**: `gradlew :cli:runStandalone` allows specifying a plugin directory via `-PstandalonePlugins` [cli/build.gradle:20-27]().
- **IDE Entry Point**: The main entry point for the application is `io.kestra.cli.Kestra` [build.gradle:50-54]().

### Toolchain

The project enforces **Java 25** across all modules [build.gradle:56-60](). The build uses Gradle 9.7.0 [gradle/wrapper/gradle-wrapper.properties:3-3]().

For details, see [Development Environment](#4.4).

Sources: [cli/build.gradle:5-27](), [build.gradle:50-60](), [gradle/wrapper/gradle-wrapper.properties:1-9]()

---

## Kubernetes Helm Chart

Kestra provides an official Helm chart located in `charts/kestra`. This chart supports various deployment modes, from a simple standalone installation for testing to a highly available distributed architecture for production.

For details, see [Kubernetes Helm Chart](#4.5).

---

## Summary

The Kestra build and deployment system is built on:

1. **Gradle Platform BOM**: Centralized dependency version management [platform/build.gradle:1-120]().
2. **Multi-Module Architecture**: Clear separation of concerns defined in `settings.gradle` [settings.gradle:1-40]().
3. **CI/CD**: Robust automation for validation, security scanning (Trivy, OWASP), and publishing [ .github/workflows/main-build.yml:1-185]().
4. **Toolchain**: Java 25 requirement enforced globally via Gradle toolchains [build.gradle:82-86]().

Sources: [platform/build.gradle:1-120](), [build.gradle:1-170](), [settings.gradle:1-40](), [core/build.gradle:1-98](), [webserver/build.gradle:1-88](), [gradle.properties:1-7](), [ .github/workflows/main-build.yml:1-185]()

---

# Page: Gradle Build System

# Gradle Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/io/kestra/core/queues/QueueLagPoller.java](core/src/main/java/io/kestra/core/queues/QueueLagPoller.java)
- [core/src/test/java/io/kestra/core/queues/AbstractQueueLagTest.java](core/src/test/java/io/kestra/core/queues/AbstractQueueLagTest.java)
- [executor/build.gradle](executor/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [indexer/build.gradle](indexer/build.gradle)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [platform/build.gradle](platform/build.gradle)
- [queue/src/test/java/io/kestra/queue/AbstractKeyedDispatchQueueTest.java](queue/src/test/java/io/kestra/queue/AbstractKeyedDispatchQueueTest.java)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [scheduler/build.gradle](scheduler/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)
- [worker-controller/build.gradle](worker-controller/build.gradle)
- [worker/build.gradle](worker/build.gradle)
- [worker/src/test/java/io/kestra/worker/WorkerTest.java](worker/src/test/java/io/kestra/worker/WorkerTest.java)

</details>



This document describes the Gradle build system configuration for Kestra, including the platform BOM pattern for dependency management, multi-module project structure, build artifact generation (shadow JARs, executable JARs), and Maven publishing setup.

## Overview

Kestra uses Gradle 9.7.0 [gradle/wrapper/gradle-wrapper.properties:3]() with a multi-module project structure organized around a central platform module that enforces dependency versions across all modules. The build system produces multiple artifact types: shadow JARs for deployment, executable self-extracting JARs for CLI distribution, and Maven artifacts published to Maven Central.

**Sources:** [gradle/wrapper/gradle-wrapper.properties:1-9](), [build.gradle:1-38](), [gradlew:1-161]()

## Platform BOM Pattern

The platform module (`platform`) serves as a Bill of Materials (BOM) that centrally defines and enforces dependency versions across all modules using the `java-platform` plugin [platform/build.gradle:1-3](). This ensures version consistency and prevents dependency conflicts across the distributed architecture.

### Dependency Resolution Flow

```mermaid
graph TB
    subgraph "Platform Module [platform/build.gradle]"
        PlatformBOM["java-platform plugin"]
    end
    
    subgraph "Dependency Categories"
        Micronaut["Micronaut Platform BOM<br/>4.10.17"]
        Jackson["Jackson BOM<br/>2.22.1 (enforced)"]
        Cloud["Cloud Provider BOMs<br/>GCP, Azure, AWS"]
        Langchain["Langchain4j BOM<br/>1.18.1"]
        CustomVersions["Custom Version Constraints<br/>slf4j, protobuf, kafka, etc."]
    end
    
    subgraph "Consumer Modules"
        Core["core/build.gradle"]
        WebServer["webserver/build.gradle"]
        JDBC["jdbc-*/build.gradle"]
    end
    
    PlatformBOM -->|"api platform()"| Micronaut
    PlatformBOM -->|"api enforcedPlatform()"| Jackson
    PlatformBOM -->|"api platform()"| Cloud
    PlatformBOM -->|"api platform()"| Langchain
    PlatformBOM -->|"constraints {}"| CustomVersions
    
    Core -->|"enforcedPlatform(project(':platform'))"| PlatformBOM
    WebServer -->|"enforcedPlatform(project(':platform'))"| PlatformBOM
    JDBC -->|"enforcedPlatform(project(':platform'))"| PlatformBOM
```

**Sources:** [platform/build.gradle:1-43](), [build.gradle:107-111]()

### Key Platform Dependencies

The platform module declares versions for major dependency categories:

| Category | Version | Declaration Method |
|----------|---------|-------------------|
| Micronaut Platform | 4.10.17 | `api platform("io.micronaut.platform:micronaut-platform:4.10.17")` |
| Jackson | 2.22.1 | `api enforcedPlatform("com.fasterxml.jackson:jackson-bom:2.22.1")` |
| Google Cloud | 26.86.0 | `api platform('com.google.cloud:libraries-bom:26.86.0')` |
| Azure SDK | 1.3.8 | `api platform("com.azure:azure-sdk-bom:1.3.8")` |
| AWS SDK | 2.51.3 | `api platform('software.amazon.awssdk:bom:2.51.3')` |
| Langchain4j | 1.18.1 | `api platform("dev.langchain4j:langchain4j-bom:1.18.1")` |

**Sources:** [platform/build.gradle:32-41]()

### Jackson Version Enforcement

Jackson requires special handling due to its presence in the Micronaut BOM. The platform uses `enforcedPlatform` for the Jackson BOM [platform/build.gradle:32](), but also explicitly declares versions for individual Jackson modules as a workaround for plugin compatibility [platform/build.gradle:55-67]().

## Multi-Module Structure

Kestra is organized into multiple Gradle modules, each with a specific responsibility. The module structure follows a layered architecture with clear dependency relationships defined in `settings.gradle` [settings.gradle:10-40]().

### Module Dependency Mapping

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["cli<br/>io.kestra.cli.Kestra"]
        WebApp["webserver<br/>HTTP API"]
    end
    
    subgraph "Core & Models"
        Model["model"]
        Processor["processor"]
        Core["core"]
    end
    
    subgraph "Storage & Queue Implementations"
        JDBC["jdbc"]
        JDBCH2["jdbc-h2"]
        JDBCMySQL["jdbc-mysql"]
        JDBCPostgres["jdbc-postgres"]
        QueueJDBC["queue-jdbc"]
    end
    
    subgraph "Runtime Orchestration"
        Executor["executor"]
        Scheduler["scheduler"]
        Worker["worker"]
        Indexer["indexer"]
    end
    
    CLI --> Core
    CLI --> WebApp
    CLI --> JDBCH2
    
    WebApp --> Core
    WebApp --> Indexer
    
    Core --> Model
    Core --> Processor
    
    JDBCH2 --> JDBC
    JDBCH2 --> Executor
    JDBCH2 --> Scheduler
    JDBCH2 --> QueueJDBC
    
    JDBCMySQL --> JDBC
    JDBCMySQL --> QueueJDBC
    
    JDBCPostgres --> JDBC
    JDBCPostgres --> QueueJDBC
```

**Sources:** [settings.gradle:10-40](), [core/build.gradle:18-19](), [cli/build.gradle:47-70](), [jdbc-mysql/build.gradle:7-12](), [jdbc-postgres/build.gradle:7-12]()

### Shared Configuration

Common configurations are applied to all subprojects in the root `build.gradle` [build.gradle:70-169](). This includes:
- **Java Toolchain**: Configured to use Java 25 [build.gradle:56-60]().
- **Annotation Processors**: Centralized setup for Lombok and Micronaut [build.gradle:113-125]().
- **Common Dependencies**: SLF4J, Logback, Jackson, and Guava are injected into all modules [build.gradle:133-167]().

## Build Artifacts

The build system generates multiple artifact types optimized for different deployment scenarios.

### Shadow JAR Generation

Kestra uses the `com.gradleup.shadow` plugin [build.gradle:19]() to create "fat" JARs that include all dependencies. This is particularly important for the CLI and Webserver components to ensure they are portable.

### Executable JAR Creation

The build system supports producing self-extracting JARs. This process involves:
1. Generating a Shadow JAR via the `com.gradleup.shadow` plugin [build.gradle:19]().
2. Prepending a shell script prefix using the `ZipPrefixer` utility [build.gradle:1, 10]().
3. Defining the main entry point as `io.kestra.cli.Kestra` [build.gradle:50-54]().

## Publishing and Release

### Maven Publishing

Kestra uses the `com.vanniktech.maven.publish` plugin [build.gradle:31]() for artifact distribution.
- **Signing**: Artifacts are signed using the `signing` plugin [build.gradle:30]().
- **Metadata**: Git properties are injected via `com.gorylenko.gradle-git-properties` [build.gradle:29]().

### Release Plugin Setup

The `net.researchgate.release` plugin [build.gradle:28]() manages the release lifecycle:
- **Version Management**: Increments versions in `gradle.properties` [gradle.properties:1]().
- **Git Integration**: Handles tagging and branch management during the release process.

## Local Development Workflow

The build system provides specific tasks for local execution within the `cli` module:
- `runLocal`: Runs Kestra as a local server with the `override` Micronaut environment and local plugins directory [cli/build.gradle:5-12]().
- `runStandalone`: Runs Kestra in standalone mode, facilitating testing of the full stack locally [cli/build.gradle:20-27]().

**Sources:** [cli/build.gradle:5-27]()

## Summary Table of Build Components

| Component | Implementation / Tool | File Reference |
|-----------|-----------------------|----------------|
| **BOM** | `java-platform` plugin | [platform/build.gradle:2]() |
| **Main Class** | `io.kestra.cli.Kestra` | [build.gradle:50]() |
| **Java Version** | Java 25 | [build.gradle:58]() |
| **Shadow JAR** | `com.gradleup.shadow` | [build.gradle:19]() |
| **Wrapper** | Gradle 9.7.0 | [gradle/wrapper/gradle-wrapper.properties:3]() |

**Sources:** [build.gradle:19-58](), [platform/build.gradle:2](), [gradle/wrapper/gradle-wrapper.properties:3]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codespellrc](.codespellrc)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/actions/ee-compile-check/action.yml](.github/actions/ee-compile-check/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto-translate-ui-keys.yml](.github/workflows/auto-translate-ui-keys.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/dependency-submission.yml](.github/workflows/dependency-submission.yml)
- [.github/workflows/e2e-scheduling.yml](.github/workflows/e2e-scheduling.yml)
- [.github/workflows/ee-compile-check-manual.yml](.github/workflows/ee-compile-check-manual.yml)
- [.github/workflows/global-create-new-release-branch.yml](.github/workflows/global-create-new-release-branch.yml)
- [.github/workflows/global-push-base-image.yml](.github/workflows/global-push-base-image.yml)
- [.github/workflows/global-start-release.yml](.github/workflows/global-start-release.yml)
- [.github/workflows/main-build.yml](.github/workflows/main-build.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish-design-system.yml](.github/workflows/publish-design-system.yml)
- [.github/workflows/publish-hey-api-plugin.yml](.github/workflows/publish-hey-api-plugin.yml)
- [.github/workflows/pull-request.yml](.github/workflows/pull-request.yml)
- [.github/workflows/release-docker.yml](.github/workflows/release-docker.yml)
- [.github/workflows/sync-slot-contracts.yml](.github/workflows/sync-slot-contracts.yml)
- [.github/workflows/update-generated-sdk.yml](.github/workflows/update-generated-sdk.yml)
- [.github/workflows/vulnerabilities-check.yml](.github/workflows/vulnerabilities-check.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [Dockerfile.base](Dockerfile.base)
- [core/src/main/java/io/kestra/core/runners/pebble/AbstractIndent.java](core/src/main/java/io/kestra/core/runners/pebble/AbstractIndent.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/IndentFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/IndentFilter.java)
- [core/src/main/java/io/kestra/core/runners/pebble/filters/NindentFilter.java](core/src/main/java/io/kestra/core/runners/pebble/filters/NindentFilter.java)
- [core/src/test/java/io/kestra/core/runners/pebble/filters/IndentFilterTest.java](core/src/test/java/io/kestra/core/runners/pebble/filters/IndentFilterTest.java)
- [core/src/test/java/io/kestra/core/runners/pebble/filters/NindentFilterTest.java](core/src/test/java/io/kestra/core/runners/pebble/filters/NindentFilterTest.java)
- [gradle/jar/selfrun.bat](gradle/jar/selfrun.bat)
- [gradle/jar/selfrun.sh](gradle/jar/selfrun.sh)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/README.md](ui/README.md)
- [ui/packages/kestra-sdk/README.md](ui/packages/kestra-sdk/README.md)
- [ui/scripts/ensure-sdk.mjs](ui/scripts/ensure-sdk.mjs)

</details>



The Kestra CI/CD pipeline uses GitHub Actions to automate testing, building, releasing, and deploying the workflow orchestration platform. The system consists of multiple workflows that handle pull request validation, continuous integration on main branches, release management, security scanning, and automated translations.

For Gradle build configuration details, see [4.1. Gradle Build System](). For testing infrastructure details, see [4.3. Testing Infrastructure]().

## Pipeline Architecture Overview

The CI/CD system uses GitHub Actions with multiple independent workflows. The primary workflows are `pull-request.yml` for PR validation, `main-build.yml` for continuous integration on develop and release branches, and `pre-release.yml` for tag-based releases. These workflows call reusable workflows from the `kestra-io/actions` repository.

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["pull_request"]
        PushDevelop["push: develop"]
        PushReleases["push: releases/*"]
        PushTags["push: tags v*"]
        ScheduleDaily["schedule: daily"]
        SchedulePeriodic["schedule: periodic"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Pull Request Workflow"
        PRTriggerEE["trigger-ee job"]
        PRFileChanges["file-changes job"]
        PRFrontend["frontend job"]
        PRBackend["backend job"]
        PRE2E["e2e-tests job"]
        PRDocker["generate-pull-request-docker-image"]
    end
    
    subgraph "Main Build Workflow"
        MainTriggerEE["trigger-ee job"]
        MainBackendTests["backend-tests job"]
        MainFrontendTests["frontend-tests job"]
        MainPublishDocker["publish-develop-docker"]
        MainPublishMaven["publish-develop-maven"]
        MainEnd["end job"]
    end
    
    subgraph "Pre-Release Workflow"
        PreBuildArtifacts["build-artifacts job"]
        PreBackendTests["backend-tests job"]
        PreFrontendTests["frontend-tests job"]
        PrePublishMaven["publish-maven job"]
        PrePublishGithub["publish-github job"]
    end
    
    subgraph "Reusable Workflows (kestra-io/actions)"
        ReusableBackend["kestra-oss-backend-tests.yml"]
        ReusableFrontend["kestra-oss-frontend-tests.yml"]
        ReusableE2E["kestra-oss-e2e-tests.yml"]
        ReusableDocker["kestra-oss-publish-docker.yml"]
        ReusableMaven["kestra-oss-publish-maven.yml"]
        ReusableGithub["kestra-oss-publish-github.yml"]
        ReusableBuildArtifacts["kestra-oss-build-artifacts.yml"]
    end
    
    subgraph "Security & Quality"
        VulnDependency["dependency-check job"]
        VulnDevelopImage["develop-image-check job"]
        VulnLatestImage["latest-image-check job"]
        CodeQL["CodeQL Analysis"]
        E2ESchedule["E2E Scheduling"]
    end
    
    subgraph "Automation"
        AutoTranslate["auto-translate-ui-keys.yml"]
        CreateReleaseBranch["global-create-new-release-branch.yml"]
        StartRelease["global-start-release.yml"]
    end
    
    PR --> PRTriggerEE
    PR --> PRFileChanges
    PRFileChanges --> PRFrontend
    PRFileChanges --> PRBackend
    PRFrontend --> PRE2E
    PRBackend --> PRE2E
    PR --> PRDocker
    
    PushDevelop --> MainTriggerEE
    PushDevelop --> MainBackendTests
    PushDevelop --> MainFrontendTests
    PushReleases --> MainBackendTests
    PushReleases --> MainFrontendTests
    MainBackendTests --> MainPublishDocker
    MainFrontendTests --> MainPublishDocker
    MainBackendTests --> MainPublishMaven
    MainFrontendTests --> MainPublishMaven
    MainPublishDocker --> MainEnd
    MainPublishMaven --> MainEnd
    
    PushTags --> PreBuildArtifacts
    PushTags --> PreBackendTests
    PushTags --> PreFrontendTests
    PreBackendTests --> PrePublishMaven
    PreFrontendTests --> PrePublishMaven
    PreBuildArtifacts --> PrePublishGithub
    PreBackendTests --> PrePublishGithub
    PreFrontendTests --> PrePublishGithub
    
    PRFrontend -.uses.-> ReusableFrontend
    PRBackend -.uses.-> ReusableBackend
    PRE2E -.uses.-> ReusableE2E
    PRDocker -.uses.-> ReusableDocker
    MainBackendTests -.uses.-> ReusableBackend
    MainFrontendTests -.uses.-> ReusableFrontend
    MainPublishDocker -.uses.-> ReusableDocker
    MainPublishMaven -.uses.-> ReusableMaven
    PreBuildArtifacts -.uses.-> ReusableBuildArtifacts
    PreBackendTests -.uses.-> ReusableBackend
    PreFrontendTests -.uses.-> ReusableFrontend
    PrePublishMaven -.uses.-> ReusableMaven
    PrePublishGithub -.uses.-> ReusableGithub
    
    ScheduleDaily --> VulnDependency
    ScheduleDaily --> VulnDevelopImage
    ScheduleDaily --> VulnLatestImage
    SchedulePeriodic --> CodeQL
    SchedulePeriodic --> E2ESchedule
    SchedulePeriodic --> AutoTranslate
    
    ManualDispatch --> CreateReleaseBranch
    ManualDispatch --> StartRelease
```

Sources: [.github/workflows/pull-request.yml:1-125](), [.github/workflows/main-build.yml:1-143](), [.github/workflows/vulnerabilities-check.yml:1-127](), [.github/workflows/pre-release.yml:1-104]()

## Pull Request Validation

The `pull-request.yml` workflow validates pull requests with intelligent file change detection to run only relevant tests. It also triggers corresponding Enterprise Edition (EE) builds when appropriate.

### pull-request.yml Job Flow and Dependencies

```mermaid
graph TD
    subgraph "Concurrency Control"
        ConcurrencyGroup["group: pull_request-$ref_name-pr"]
        CancelInProgress["cancel-in-progress: true"]
    end
    
    subgraph "trigger-ee Job"
        ConditionNotFork["if: PR not from fork"]
        EEWebhook["EE compile check via Kestra webhook"]
        EEOpenAPI["Trigger EE OpenAPI spec check"]
        TriggerEEDispatch["peter-evans/repository-dispatch"]
    end
    
    subgraph "file-changes Job"
        PathsFilter["dorny/paths-filter@v4"]
        UIFilter["ui: 'ui/**'"]
        BackendFilter["backend: '!{ui,.github}/**'"]
        OutputUI["outputs.ui"]
        OutputBackend["outputs.backend"]
    end
    
    subgraph "frontend Job"
        FrontendNeeds["needs: file-changes"]
        FrontendCondition["if: file-changes.outputs.ui == 'true'"]
        FrontendUses["uses: kestra-io/actions/.github/workflows/kestra-oss-frontend-tests.yml@main"]
    end
    
    subgraph "backend Job"
        BackendNeeds["needs: file-changes"]
        BackendCondition["if: file-changes.outputs.backend == 'true'"]
        BackendUses["uses: kestra-io/actions/.github/workflows/kestra-oss-backend-tests.yml@main"]
        JavaVersion["with: java-version: 25"]
    end
    
    ConcurrencyGroup --> file-changes
    CancelInProgress --> file-changes
    
    ConditionNotFork --> EEWebhook
    ConditionNotFork --> EEOpenAPI
    
    PathsFilter --> UIFilter
    PathsFilter --> BackendFilter
    UIFilter --> OutputUI
    BackendFilter --> OutputBackend
    
    OutputUI --> FrontendCondition
    FrontendNeeds --> FrontendCondition
    FrontendCondition --> FrontendUses
    
    OutputBackend --> BackendCondition
    BackendNeeds --> BackendCondition
    BackendCondition --> BackendUses
```

Key implementation details:

| Component | Implementation | Location |
|-----------|---------------|----------|
| Concurrency Control | `group: ${{ github.workflow }}-${{ github.ref_name }}-pr` | [.github/workflows/pull-request.yml:6-8]() |
| EE Compile Check | Uses `.github/actions/ee-compile-check` via Kestra Webhook | [.github/workflows/pull-request.yml:43-55]() |
| UI File Filter | `'ui/**'` | [.github/workflows/pull-request.yml:131-132]() |
| Backend File Filter | `'!{ui,.github}/**'` | [.github/workflows/pull-request.yml:139-140]() |
| EE OpenAPI Check | `peter-evans/repository-dispatch` to `kestra-io/kestra-ee` | [.github/workflows/pull-request.yml:57-69]() |

Sources: [.github/workflows/pull-request.yml:1-143]()

## Main Build Workflow

The `main-build.yml` workflow runs on pushes to `develop` and `releases/*` branches, executing tests and publishing artifacts to Docker Hub and Maven Central snapshots.

### main-build.yml Job Flow and Dependencies

```mermaid
graph TD
    subgraph "Trigger Configuration"
        PushBranches["push: branches: releases/*, develop"]
        WorkflowDispatch["workflow_dispatch: skip-test choice"]
        ConcurrencyGroup["group: Main Workflow-$ref-main"]
    end
    
    subgraph "trigger-ee Job"
        TriggerEECondition["if: push && ref == refs/heads/develop"]
        EEWebhook["EE compile check via Kestra webhook"]
        EEDispatch["Trigger EE Workflow (develop push)"]
    end
    
    subgraph "backend-tests Job"
        BackendCondition["if: skip-test == 'false' || skip-test == ''"]
        BackendUses["uses: kestra-io/actions/.github/workflows/kestra-oss-backend-tests.yml@main"]
        BackendJavaVersion["with: java-version: 25"]
    end
    
    subgraph "publish-develop-docker Job"
        DockerNeeds["needs: backend-tests, frontend-tests, design-system-frontend-tests"]
        DockerCondition["if: !failure() && !cancelled() && ref == refs/heads/develop"]
        DockerUses["uses: kestra-io/actions/.github/workflows/kestra-oss-publish-docker.yml@main"]
    end
    
    subgraph "publish-develop-maven Job"
        MavenNeeds["needs: backend-tests, frontend-tests"]
        MavenCondition["if: !failure() && !cancelled() && ref == refs/heads/develop"]
        MavenUses["uses: kestra-io/actions/.github/workflows/kestra-oss-publish-maven.yml@main"]
    end
    
    subgraph "end Job"
        EndNeeds["needs: backend-tests, frontend-tests, publish-develop-docker, publish-develop-maven"]
        SlackNotification["kestra-io/actions/composite/slack-status@main"]
    end
    
    PushBranches --> TriggerEECondition
    TriggerEECondition --> EEWebhook
    TriggerEECondition --> EEDispatch
    
    BackendCondition --> BackendUses
    BackendUses --> DockerNeeds
    BackendUses --> MavenNeeds
    
    DockerNeeds --> DockerCondition
    DockerCondition --> DockerUses
    
    MavenNeeds --> MavenCondition
    MavenCondition --> MavenUses
    
    DockerUses --> EndNeeds
    MavenUses --> EndNeeds
    EndNeeds --> SlackNotification
```

Key implementation details:

| Component | Implementation | Location |
|-----------|---------------|----------|
| Branch Triggers | `branches: [releases/*, develop]` | [.github/workflows/main-build.yml:3-7]() |
| Concurrency Control | `group: ${{ github.workflow }}-${{ github.ref }}-main` | [.github/workflows/main-build.yml:20-22]() |
| EE Trigger | Webhook and Repository Dispatch to `kestra-ee` | [.github/workflows/main-build.yml:27-55]() |
| Docker Publish | `kestra-oss-publish-docker.yml` with Java 25 | [.github/workflows/main-build.yml:90-99]() |
| Maven Publish | `kestra-oss-publish-maven.yml` with Java 25 | [.github/workflows/main-build.yml:102-117]() |
| Schema Gen | `kestra-configuration-schema` composite action | [.github/workflows/main-build.yml:118-142]() |

Sources: [.github/workflows/main-build.yml:1-150]()

## Security and Quality Assurance

The security pipeline uses `vulnerabilities-check.yml` and `codeql-analysis.yml` for comprehensive vulnerability assessment and code quality analysis.

### Vulnerability Scanning

The `vulnerabilities-check.yml` workflow runs daily to check dependencies and Docker images.

```mermaid
graph TD
    subgraph "Vulnerabilities Checks"
        Schedule["Cron: 0 0 * * *"]
        
        subgraph "dependency-check Job"
            GradleScan["./gradlew dependencyCheckAggregate"]
            NVD["NVD_API_KEY from secrets.NIST_APIKEY"]
        end
        
        subgraph "image-check Jobs"
            TrivyScan["aquasecurity/trivy-action"]
            DevelopImg["kestra/kestra:develop"]
            LatestImg["kestra/kestra:latest"]
            SARIF["Upload Trivy results to GitHub Security"]
        end
    end
    
    Schedule --> GradleScan
    Schedule --> TrivyScan
    TrivyScan --> DevelopImg
    TrivyScan --> LatestImg
    DevelopImg --> SARIF
    LatestImg --> SARIF
```

Sources: [.github/workflows/vulnerabilities-check.yml:1-127]()

### CodeQL Static Analysis

The `codeql-analysis.yml` workflow provides weekly static code analysis for Java and JavaScript:

| Component | Configuration | Location |
|-----------|---------------|----------|
| Schedule | Weekly on Monday at 5 AM UTC | [.github/workflows/codeql-analysis.yml:9-10]() |
| Languages | Java and JavaScript | [.github/workflows/codeql-analysis.yml:24]() |
| Build Command | `./gradlew testClasses` | [.github/workflows/codeql-analysis.yml:65]() |
| Java Version | Temurin 25 | [.github/workflows/codeql-analysis.yml:57]() |

Sources: [.github/workflows/codeql-analysis.yml:1-85]()

## Release Automation

Kestra uses automated workflows for Docker, Maven, and Design System releases.

### Docker and Helm Releases
The `release-docker.yml` workflow is triggered by tags and handles:
*   **Docker Publishing**: Retagging `latest` or `LTS` images via `kestra-oss-publish-docker.yml` [.github/workflows/release-docker.yml:28-38]().
*   **Helm Release**: Releasing Helm charts via `kestra-oss-helm-release.yml` [.github/workflows/release-docker.yml:40-50]().

### Design System Publishing
The `publish-design-system.yml` workflow manages NPM releases for `@kestra-io/design-system` and `@kestra-io/topology`:
*   **Version Bumping**: Bumps versions (patch, minor, major) based on manual input [.github/workflows/publish-design-system.yml:5-20]().
*   **NPM Publishing**: Uses trusted publishing to push to registry.npmjs.org [.github/workflows/publish-design-system.yml:96-103]().

### Base Image Maintenance
The `global-push-base-image.yml` workflow builds and pushes `kestra-base` image variants to GHCR daily [.github/workflows/global-push-base-image.yml:1-9](). It generates four variants covering JRE 21/25 and Python/no-Python configurations [.github/workflows/global-push-base-image.yml:28-54]().

Sources: [.github/workflows/release-docker.yml:1-68](), [.github/workflows/publish-design-system.yml:1-106](), [.github/workflows/global-push-base-image.yml:1-108]()

## Translation Automation

The `auto-translate-ui-keys.yml` workflow maintains internationalization by automatically translating new UI keys using the Gemini API.

```mermaid
graph TD
    subgraph "Translation Pipeline"
        Trigger["Cron Schedule or Manual"]
        Setup["Setup Node 24.x"]
        Gen["node ui/scripts/translations/generate.ts"]
        Gemini["GEMINI_API_KEY"]
        Git["Commit to chore/update-translations-*"]
        PR["gh pr create"]
    end
    
    Trigger --> Setup
    Setup --> Gen
    Gen --> Gemini
    Gen --> Git
    Git --> PR
```

Sources: [.github/workflows/auto-translate-ui-keys.yml:1-76]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [build-and-start-e2e-tests.sh](build-and-start-e2e-tests.sh)
- [cli/src/main/java/io/kestra/cli/StandAloneRunner.java](cli/src/main/java/io/kestra/cli/StandAloneRunner.java)
- [cli/src/main/java/io/kestra/cli/commands/flows/FlowTestCommand.java](cli/src/main/java/io/kestra/cli/commands/flows/FlowTestCommand.java)
- [cli/src/test/java/io/kestra/cli/commands/flows/FlowTestCommandTest.java](cli/src/test/java/io/kestra/cli/commands/flows/FlowTestCommandTest.java)
- [core/src/main/java/io/kestra/core/models/ServerType.java](core/src/main/java/io/kestra/core/models/ServerType.java)
- [core/src/main/java/io/kestra/core/models/dashboards/Dashboard.java](core/src/main/java/io/kestra/core/models/dashboards/Dashboard.java)
- [core/src/main/java/io/kestra/core/models/kv/PersistedKvMetadata.java](core/src/main/java/io/kestra/core/models/kv/PersistedKvMetadata.java)
- [core/src/main/java/io/kestra/core/models/namespaces/NamespaceInterface.java](core/src/main/java/io/kestra/core/models/namespaces/NamespaceInterface.java)
- [core/src/main/java/io/kestra/core/models/namespaces/files/NamespaceFileMetadata.java](core/src/main/java/io/kestra/core/models/namespaces/files/NamespaceFileMetadata.java)
- [core/src/main/java/io/kestra/core/runners/RunContextCache.java](core/src/main/java/io/kestra/core/runners/RunContextCache.java)
- [core/src/main/java/io/kestra/core/test/TestState.java](core/src/main/java/io/kestra/core/test/TestState.java)
- [core/src/main/java/io/kestra/core/test/TestSuite.java](core/src/main/java/io/kestra/core/test/TestSuite.java)
- [core/src/main/java/io/kestra/core/test/TestSuiteRunEntity.java](core/src/main/java/io/kestra/core/test/TestSuiteRunEntity.java)
- [core/src/main/java/io/kestra/core/test/TestSuiteRunResult.java](core/src/main/java/io/kestra/core/test/TestSuiteRunResult.java)
- [core/src/main/java/io/kestra/core/test/TestSuiteUid.java](core/src/main/java/io/kestra/core/test/TestSuiteUid.java)
- [core/src/main/java/io/kestra/core/test/flow/Assertion.java](core/src/main/java/io/kestra/core/test/flow/Assertion.java)
- [core/src/main/java/io/kestra/core/test/flow/AssertionResult.java](core/src/main/java/io/kestra/core/test/flow/AssertionResult.java)
- [core/src/main/java/io/kestra/core/test/flow/AssertionRunError.java](core/src/main/java/io/kestra/core/test/flow/AssertionRunError.java)
- [core/src/main/java/io/kestra/core/test/flow/Fixtures.java](core/src/main/java/io/kestra/core/test/flow/Fixtures.java)
- [core/src/main/java/io/kestra/core/test/flow/TaskFixture.java](core/src/main/java/io/kestra/core/test/flow/TaskFixture.java)
- [core/src/main/java/io/kestra/core/test/flow/TriggerFixture.java](core/src/main/java/io/kestra/core/test/flow/TriggerFixture.java)
- [core/src/main/java/io/kestra/core/test/flow/UnitTest.java](core/src/main/java/io/kestra/core/test/flow/UnitTest.java)
- [core/src/main/java/io/kestra/core/test/flow/UnitTestResult.java](core/src/main/java/io/kestra/core/test/flow/UnitTestResult.java)
- [core/src/main/java/io/kestra/core/validations/TestSuiteAssertionValidation.java](core/src/main/java/io/kestra/core/validations/TestSuiteAssertionValidation.java)
- [core/src/main/java/io/kestra/core/validations/TestSuiteValidation.java](core/src/main/java/io/kestra/core/validations/TestSuiteValidation.java)
- [core/src/main/java/io/kestra/core/validations/validator/TestSuiteAssertionValidator.java](core/src/main/java/io/kestra/core/validations/validator/TestSuiteAssertionValidator.java)
- [core/src/main/java/io/kestra/core/validations/validator/TestSuiteValidator.java](core/src/main/java/io/kestra/core/validations/validator/TestSuiteValidator.java)
- [core/src/test/java/io/kestra/core/junit/extensions/ExtensionContextShutdownGuardTest.java](core/src/test/java/io/kestra/core/junit/extensions/ExtensionContextShutdownGuardTest.java)
- [core/src/test/java/io/kestra/core/junit/extensions/FlowLoaderDirectoryTest.java](core/src/test/java/io/kestra/core/junit/extensions/FlowLoaderDirectoryTest.java)
- [core/src/test/java/io/kestra/core/junit/services/ContextShutdownRecorderTest.java](core/src/test/java/io/kestra/core/junit/services/ContextShutdownRecorderTest.java)
- [core/src/test/java/io/kestra/core/runners/NullOutputTest.java](core/src/test/java/io/kestra/core/runners/NullOutputTest.java)
- [core/src/test/java/io/kestra/core/runners/TestSuiteTest.java](core/src/test/java/io/kestra/core/runners/TestSuiteTest.java)
- [core/src/test/java/io/kestra/core/test/AssertionTest.java](core/src/test/java/io/kestra/core/test/AssertionTest.java)
- [core/src/test/java/io/kestra/core/test/TestSuiteRunResultTest.java](core/src/test/java/io/kestra/core/test/TestSuiteRunResultTest.java)
- [core/src/test/java/io/kestra/core/test/TestSuiteTest.java](core/src/test/java/io/kestra/core/test/TestSuiteTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/VariablesTest.java](core/src/test/java/io/kestra/plugin/core/flow/VariablesTest.java)
- [core/src/test/java/io/kestra/plugin/core/http/TriggerTest.java](core/src/test/java/io/kestra/plugin/core/http/TriggerTest.java)
- [core/src/test/java/io/kestra/plugin/core/trigger/PollingTest.java](core/src/test/java/io/kestra/plugin/core/trigger/PollingTest.java)
- [core/src/test/resources/flows/loaddir/load-directory-first.yaml](core/src/test/resources/flows/loaddir/load-directory-first.yaml)
- [core/src/test/resources/flows/loaddir/load-directory-second.yaml](core/src/test/resources/flows/loaddir/load-directory-second.yaml)
- [core/src/test/resources/flows/tests/trigger-polling.yaml](core/src/test/resources/flows/tests/trigger-polling.yaml)
- [scheduler/src/main/java/io/kestra/scheduler/internals/NextEvaluationDate.java](scheduler/src/main/java/io/kestra/scheduler/internals/NextEvaluationDate.java)
- [scheduler/src/test/java/io/kestra/scheduler/Fixtures.java](scheduler/src/test/java/io/kestra/scheduler/Fixtures.java)
- [tests/src/main/java/io/kestra/core/junit/annotations/EvaluateTrigger.java](tests/src/main/java/io/kestra/core/junit/annotations/EvaluateTrigger.java)
- [tests/src/main/java/io/kestra/core/junit/annotations/ExecuteFlow.java](tests/src/main/java/io/kestra/core/junit/annotations/ExecuteFlow.java)
- [tests/src/main/java/io/kestra/core/junit/annotations/KestraTest.java](tests/src/main/java/io/kestra/core/junit/annotations/KestraTest.java)
- [tests/src/main/java/io/kestra/core/junit/annotations/LoadFlows.java](tests/src/main/java/io/kestra/core/junit/annotations/LoadFlows.java)
- [tests/src/main/java/io/kestra/core/junit/annotations/WithFlow.java](tests/src/main/java/io/kestra/core/junit/annotations/WithFlow.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/AbstractLoaderExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/AbstractLoaderExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/ExtensionUtils.java](tests/src/main/java/io/kestra/core/junit/extensions/ExtensionUtils.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/FlowExecutorExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/FlowExecutorExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/FlowLoaderExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/FlowLoaderExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/FlowLoaderWithTenantExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/FlowLoaderWithTenantExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/TriggerEvaluationExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/TriggerEvaluationExtension.java)
- [tests/src/main/java/io/kestra/core/junit/extensions/WithFlowExtension.java](tests/src/main/java/io/kestra/core/junit/extensions/WithFlowExtension.java)
- [tests/src/main/java/io/kestra/core/junit/services/ContextShutdownRecorder.java](tests/src/main/java/io/kestra/core/junit/services/ContextShutdownRecorder.java)
- [tests/src/main/java/io/kestra/core/junit/services/TestTenantLifecycle.java](tests/src/main/java/io/kestra/core/junit/services/TestTenantLifecycle.java)
- [tests/src/main/java/io/kestra/core/runners/TestRunner.java](tests/src/main/java/io/kestra/core/runners/TestRunner.java)
- [tests/src/main/java/io/kestra/core/runners/TestRunnerUtils.java](tests/src/main/java/io/kestra/core/runners/TestRunnerUtils.java)
- [tests/src/main/java/io/kestra/core/utils/TestsUtils.java](tests/src/main/java/io/kestra/core/utils/TestsUtils.java)
- [tests/src/test/java/io/kestra/tests/architecture/BaseArchitectureTest.java](tests/src/test/java/io/kestra/tests/architecture/BaseArchitectureTest.java)
- [ui/tests/e2e/.env.example](ui/tests/e2e/.env.example)
- [ui/tests/e2e/ReadMe.md](ui/tests/e2e/ReadMe.md)
- [ui/tests/e2e/api/base.api.ts](ui/tests/e2e/api/base.api.ts)
- [ui/tests/e2e/api/executions.api.ts](ui/tests/e2e/api/executions.api.ts)
- [ui/tests/e2e/api/flows.api.ts](ui/tests/e2e/api/flows.api.ts)
- [ui/tests/e2e/docker-compose-postgres.yml](ui/tests/e2e/docker-compose-postgres.yml)
- [ui/tests/e2e/executions/execution-bulk-actions.spec.ts](ui/tests/e2e/executions/execution-bulk-actions.spec.ts)
- [ui/tests/e2e/fixtures/executions.fixture.ts](ui/tests/e2e/fixtures/executions.fixture.ts)
- [ui/tests/e2e/fixtures/flows/failure-then-success.yaml](ui/tests/e2e/fixtures/flows/failure-then-success.yaml)
- [ui/tests/e2e/fixtures/shared.ts](ui/tests/e2e/fixtures/shared.ts)
- [ui/tests/e2e/flow.spec.ts](ui/tests/e2e/flow.spec.ts)
- [ui/tests/e2e/pages/base.page.ts](ui/tests/e2e/pages/base.page.ts)
- [ui/tests/e2e/pages/executions.page.ts](ui/tests/e2e/pages/executions.page.ts)
- [ui/tests/e2e/pages/flows.page.ts](ui/tests/e2e/pages/flows.page.ts)
- [ui/tests/e2e/playwright.config.ts](ui/tests/e2e/playwright.config.ts)

</details>



This document describes the test organization, execution strategies, and tooling used to validate Kestra's codebase. It covers both backend (JUnit 5) and frontend (Vitest/Playwright) testing frameworks, test categorization, parallel execution configuration, and code coverage collection.

---

## Test Organization

Kestra's test suite is organized into multiple categories to support different testing strategies and execution contexts. Tests are classified using JUnit 5 tags and separated into distinct Gradle tasks within the project structure.

### Test Categories

| Category | Tag | Gradle Task | Purpose |
|----------|-----|-------------|---------|
| Unit Tests | none | `test` | Fast, isolated component tests (default) |
| Integration Tests | `integration` | `integrationTest` | Cross-component and database tests |
| Flaky Tests | `flaky` | `flakyTest` | Known unstable tests under investigation |
| E2E Tests | none | `test:e2e` | Full-stack browser automation tests (Frontend) |

**Test Task Hierarchy**

Title: Gradle Test Task Relationships
```mermaid
graph TB
    check["check task<br/>(Gradle lifecycle)"]
    test["test task<br/>(default test execution)"]
    unitTest["unitTest task<br/>(excludes: flaky, integration)"]
    integrationTest["integrationTest task<br/>(includes: integration)"]
    flakyTest["flakyTest task<br/>(includes: flaky)"]
    
    check --> test
    check --> testCodeCoverageReport["testCodeCoverageReport<br/>(Jacoco aggregation)"]
    
    test -. "excludes" .-> flakyTag["@Flaky tests"]
    unitTest -. "excludes" .-> flakyTag
    unitTest -. "excludes" .-> integrationTag["@Integration tests"]
    integrationTest -. "includes only" .-> integrationTag
    flakyTest -. "includes only" .-> flakyTag
    flakyTest -. "depends on" .-> test
    
    testCodeCoverageReport --> jacocoReport["jacocoTestReport<br/>(coverage XML/HTML)"]
```

Sources: `Makefile:41-46`(), `tests/src/main/java/io/kestra/core/junit/annotations/KestraTest.java:6-43`()

---

## Backend Testing Infrastructure

Backend tests use JUnit 5 with the Micronaut Test framework for dependency injection and context management. The project uses a dedicated `:tests` module to provide infrastructure for other modules.

### Test Frameworks and Dependencies
The backend testing stack includes:
- **JUnit 5**: The primary testing engine.
- **AssertJ**: Preferred for descriptive assertions.
- **Mockito**: Used for mocking components in unit tests.
- **Micronaut Test**: Provides JUnit 5 extensions for dependency injection.
- **ArchUnit**: Used to enforce architectural constraints and package boundaries via `BaseArchitectureTest` [`tests/src/test/java/io/kestra/tests/architecture/BaseArchitectureTest.java`]().

### Custom Testing Extensions
Kestra provides custom JUnit 5 extensions to simplify flow execution and environment setup:

- **`@KestraTest`**: A meta-annotation that extends `MicronautJunit5Extension` [`tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java:13-15`](). It can automatically start a full Kestra runner (Executor, Worker, Scheduler, Indexer) for the duration of the test via the `TestRunner` [`tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java:61-71`]().
- **`@ExecuteFlow`**: Automatically loads a flow from a YAML file and executes it, injecting the resulting `Execution` object into the test method using `FlowExecutorExtension` [`tests/src/main/java/io/kestra/core/junit/extensions/FlowExecutorExtension.java:31-59`]().
- **`@EvaluateTrigger`**: Used to evaluate specific triggers and inject an `Optional<Execution>` result [`tests/src/main/java/io/kestra/core/junit/extensions/TriggerEvaluationExtension.java:31-41`]().
- **`FlowLoaderExtension`**: Handles pre-loading flows into the repository before test execution [`tests/src/main/java/io/kestra/core/junit/extensions/AbstractLoaderExtension.java:105-145`]().

Title: Backend Test Component Interaction
```mermaid
graph LR
    subgraph "JUnit 5 Extension Context"
        KT["KestraTestExtension"]
        FE["FlowExecutorExtension"]
        AC["ApplicationContext"]
    end

    subgraph "TestRunner Infrastructure"
        TR["TestRunner"]
        EX["Executor"]
        WK["Worker"]
        SC["Scheduler"]
        IX["Indexer"]
        SW["SystemWorker"]
    end

    subgraph "Test Utilities"
        TRU["TestRunnerUtils"]
        TU["TestsUtils"]
    end

    KT -- "starts" --> TR
    TR -- "runs" --> EX
    TR -- "runs" --> WK
    TR -- "runs" --> SC
    TR -- "runs" --> IX
    TR -- "opt-in" --> SW
    FE -- "uses" --> TRU
    TRU -- "emits to" --> EX
    TU -- "cleans" --> AC
```

Sources: `tests/src/main/java/io/kestra/core/runners/TestRunner.java:59-102`(), `tests/src/main/java/io/kestra/core/runners/TestRunnerUtils.java:37-130`(), `tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java:56-71`()

### Test Utilities
The `TestsUtils` and `TestRunnerUtils` classes provide helper methods for common testing tasks:
- **`TestsUtils.randomNamespace()`**: Generates a unique namespace to avoid collisions between parallel tests [`tests/src/main/java/io/kestra/core/utils/TestsUtils.java:69-71`]().
- **`TestsUtils.awaitLogs()`**: Polling utility using `Await` to wait for specific log entries to appear in the repository [`tests/src/main/java/io/kestra/core/utils/TestsUtils.java:147-170`]().
- **`TestRunnerUtils.runOne()`**: Synchronously executes a flow and waits for it to reach a terminated state [`tests/src/main/java/io/kestra/core/runners/TestRunnerUtils.java:92-131`]().
- **`TestsUtils.queueConsumersCleanup()`**: Cleans up queue subscriptions and cancels subscribers after each test [`tests/src/main/java/io/kestra/core/utils/TestsUtils.java:58-63`]().

---

## Unit Testing Flows (Test Suites)

Kestra includes a native `TestSuite` model that allows users and developers to define unit tests for flows directly in YAML.

- **`TestSuite`**: Defines the target flow and a list of test cases [`core/src/main/java/io/kestra/core/test/TestSuite.java:28-56`]().
- **`UnitTest`**: Represents a single test case with fixtures (mocked task/trigger outputs) and assertions [`core/src/main/java/io/kestra/core/test/flow/UnitTest.java:19-40`]().
- **`Assertion`**: Defines expected outcomes using Kestra expressions [`core/src/main/java/io/kestra/core/test/flow/Assertion.java`]().

Title: Test Suite Execution Data Flow
```mermaid
graph TD
    TS["TestSuite (YAML)"]
    UT["UnitTest Case"]
    FX["Fixtures (Task/Trigger)"]
    AS["Assertions"]
    
    RC["RunContext"]
    EXE["Execution"]
    
    TS --> UT
    UT --> FX
    UT --> AS
    FX -- "injects outputs" --> RC
    EXE -- "provides variables" --> AS
    AS -- "validates" --> EXE
```

Sources: `core/src/main/java/io/kestra/core/test/TestSuite.java:51-56`(), `core/src/main/java/io/kestra/core/test/flow/UnitTest.java:32-39`()

---

## Frontend Testing Infrastructure

### Vitest (Unit Testing)
Vitest is used for testing Vue components and Pinia stores. It provides a fast execution environment and integrates with the existing Vite build pipeline.

### Playwright (E2E Testing)
Playwright is used for browser automation tests, covering critical user journeys. The script `build-and-start-e2e-tests.sh` automates the process of building the backend/frontend and running E2E tests against a Docker container [`build-and-start-e2e-tests.sh:4-55`]().

**Key E2E Test Scenarios:**
- **Flow Creation**: Validating the flow creation wizard and Monaco editor integration [`ui/tests/e2e/flow.spec.ts:57-80`]().
- **Flow Execution**: Triggering executions and verifying real-time log updates [`ui/tests/e2e/flow.spec.ts:71-80`]().
- **Input Handling**: Testing dynamic forms and input validation [`ui/tests/e2e/flow.spec.ts:82-129`]().
- **Bulk Operations**: Testing multi-selection and bulk actions in the execution list, such as restarting or replaying filtered sets [`ui/tests/e2e/executions/execution-bulk-actions.spec.ts:19-137`]().

The E2E suite uses a shared configuration in `playwright.config.ts` and leverages page object patterns for maintainability [`ui/tests/e2e/pages/base.page.ts`]().

---

## Code Coverage and Flaky Test Handling

### Jacoco Coverage
Code coverage is collected using Jacoco. The `testCodeCoverageReport` Gradle task aggregates coverage across all backend modules [`Makefile:42`]().

### Flaky Test Handling
Tests marked with `@Tag("flaky")` are handled specifically in the CI pipeline.
- They are excluded from the standard `check` task.
- Failures in the `flakyTest` task do not block the PR but are reported for developer visibility.

### Cleanup and Isolation
To ensure test isolation:
- Each test typically runs in a unique namespace or tenant generated via `TestsUtils.randomString()` [`tests/src/main/java/io/kestra/core/utils/TestsUtils.java:90-108`]().
- The `KestraTestExtension` triggers `TestsUtils.queueConsumersCleanup()` after each test execution to close all active queue subscribers [`tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java:74-78`]().
- `AbstractLoaderExtension` ensures that loaded flows are deleted after tests, including tenant-specific cleanup [`tests/src/main/java/io/kestra/core/junit/extensions/AbstractLoaderExtension.java:151-164`]().

Sources: `tests/src/main/java/io/kestra/core/utils/TestsUtils.java:58-63`(), `tests/src/main/java/io/kestra/core/junit/extensions/KestraTestExtension.java:77`(), `tests/src/main/java/io/kestra/core/junit/extensions/AbstractLoaderExtension.java:98-103`()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-translate-ui-keys.yml](.github/workflows/auto-translate-ui-keys.yml)
- [.github/workflows/publish-design-system.yml](.github/workflows/publish-design-system.yml)
- [.github/workflows/publish-hey-api-plugin.yml](.github/workflows/publish-hey-api-plugin.yml)
- [.github/workflows/sync-slot-contracts.yml](.github/workflows/sync-slot-contracts.yml)
- [.github/workflows/update-generated-sdk.yml](.github/workflows/update-generated-sdk.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cli/src/main/resources/application.yml](cli/src/main/resources/application.yml)
- [cli/src/test/resources/application-test.yml](cli/src/test/resources/application-test.yml)
- [core/src/test/resources/application-test.yml](core/src/test/resources/application-test.yml)
- [core/src/test/resources/flows/valids/sleep-long.yml](core/src/test/resources/flows/valids/sleep-long.yml)
- [docker-compose-ci.yml](docker-compose-ci.yml)
- [docker-compose-dind.yml](docker-compose-dind.yml)
- [docker-compose.yml](docker-compose.yml)
- [executor/src/test/resources/application-test.yml](executor/src/test/resources/application-test.yml)
- [jdbc-h2/src/test/resources/application-test.yml](jdbc-h2/src/test/resources/application-test.yml)
- [jdbc-mysql/src/test/resources/application-test.yml](jdbc-mysql/src/test/resources/application-test.yml)
- [jdbc-postgres/src/test/resources/application-test.yml](jdbc-postgres/src/test/resources/application-test.yml)
- [jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java](jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java)
- [plugins/.gitkeep](plugins/.gitkeep)
- [repository-memory/src/test/resources/application-test.yml](repository-memory/src/test/resources/application-test.yml)
- [runner-memory/src/test/resources/application-test.yml](runner-memory/src/test/resources/application-test.yml)
- [scheduler/src/test/resources/application-test.yml](scheduler/src/test/resources/application-test.yml)
- [ui/.nvmrc](ui/.nvmrc)
- [ui/README.md](ui/README.md)
- [ui/packages/kestra-sdk/README.md](ui/packages/kestra-sdk/README.md)
- [ui/scripts/ensure-sdk.mjs](ui/scripts/ensure-sdk.mjs)
- [webserver/src/test/resources/application-test.yml](webserver/src/test/resources/application-test.yml)
- [worker-controller/src/test/resources/application-test.yml](worker-controller/src/test/resources/application-test.yml)
- [worker/src/test/resources/application-test.yml](worker/src/test/resources/application-test.yml)

</details>



This document describes the setup and configuration of the Kestra development environment, focusing on the VSCode Dev Container approach, local development setup, and Docker-based configurations. It covers container configuration, multi-architecture support, application runtime modes, and environment-specific settings required for contributing to the codebase.

## VSCode Dev Container

The Kestra repository provides a preconfigured VSCode Dev Container that packages all required dependencies into a reproducible Docker-based development environment. This eliminates manual setup and ensures consistency across developer machines.

### Prerequisites

The Dev Container requires:
- Visual Studio Code
- Remote Development extension pack (`ms-vscode-remote.vscode-remote-extensionpack`)
- Docker Desktop or compatible Docker engine
- Minimum hardware requirements: Java 25+, Node 24+, and Python 3 [.github/CONTRIBUTING.md:36-40]()

### Container Initialization

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant VSC as "VSCode"
    participant Docker as "Docker Engine"
    participant Container as "Dev Container"
    participant Gradle as "Gradle Build"
    
    Dev->>VSC: "Open Folder in Container"
    VSC->>Docker: "Build image from .devcontainer/Dockerfile"
    Docker->>Docker: "Install Ubuntu base packages"
    Docker->>Docker: "Install Java 25"
    Docker->>Docker: "Install Node.js 24 & npm 11"
    Docker->>Docker: "Install Python 3 & venv"
    Docker->>Container: "Start container"
    Container->>VSC: "Mount /workspaces/kestra"
    VSC->>Container: "Install extensions (Java, Vue, YAML)"
    VSC->>Gradle: "./gradlew build"
    Gradle-->>VSC: "Build complete"
    VSC-->>Dev: "Ready for development"
```

Sources: [.github/CONTRIBUTING.md:36-45]()

To start the container:
1. Open the command palette (Ctrl+Shift+P / Cmd+Shift+P)
2. Execute `Dev Containers: Open Folder in Container...`
3. Select the Kestra repository root folder.

The container automatically mounts the repository and forwards ports 5173 (frontend dev server) and 8080 (backend API) [.github/CONTRIBUTING.md:72, 87]().

## Dockerfile Configuration

Kestra maintains different Docker configurations for development and production.

### Development Dockerfile (`.devcontainer/Dockerfile`)
The Dev Container is built to support full-stack development. It configures the primary language runtimes:
- **Java 25**: Required for the Micronaut backend [.github/CONTRIBUTING.md:37]().
- **Node.js 24**: Required for the Vue.js frontend [.github/CONTRIBUTING.md:38]().
- **Python 3**: Required for script task execution and testing [.github/CONTRIBUTING.md:39]().

### Production Dockerfile (`Dockerfile`)
The distribution Dockerfile uses a base image from GHCR (defaulting to `kestra-base:latest-no-plugins`) [Dockerfile:1-2](). Key implementation details include:
- **Path Configuration**: Sets the virtual environment path for Python execution [Dockerfile:4]().
- **User Management**: Runs as a non-root user `kestra` for security [Dockerfile:13]().
- **Plugin Management**: Copies plugins from the build context into `/app/plugins` [Dockerfile:8-11]().
- **Entrypoint**: Uses `docker-entrypoint.sh` to initialize the environment [Dockerfile:15]().

Sources: [Dockerfile:1-17](), [.github/CONTRIBUTING.md:36-45]()

## Multi-Architecture Support

Kestra supports both AMD64 (x64) and ARM64 (aarch64) architectures. This is critical for developers using Apple Silicon (M1/M2/M3) or Graviton-based cloud instances.

The build system handles architecture detection during Docker image creation. The base images are built for both `linux/amd64` and `linux/arm64`. The repository provides `docker-compose.yml` configurations that are architecture-agnostic by pulling the `latest` tag which supports multiple platforms [docker-compose.yml:23-24]().

## Application Configuration

Kestra uses Micronaut's environment-based configuration. Developers primarily interact with `application-override.yml` or the `KESTRA_CONFIGURATION` environment variable.

### application-override.yml
This file (located in `cli/src/main/resources/`) is intended for developer-specific settings. Common overrides include:

1.  **CORS Settings**: Required when running the frontend dev server (`localhost:5173`) against a local backend (`localhost:8080`) [.github/CONTRIBUTING.md:111-122]().
2.  **Database Credentials**: Connection strings for local PostgreSQL instances.
3.  **Plugin Paths**: Setting `KESTRA_PLUGINS_PATH` to load local JARs during development [.github/CONTRIBUTING.md:68]().

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Configuration Sources"
        Default["cli/src/main/resources/application.yml<br/>(Base Config)"]
        EnvSpecific["application-{env}.yml<br/>(e.g. application-test.yml)"]
        Override["application-override.yml<br/>(Developer Specific)"]
        DockerEnv["KESTRA_CONFIGURATION<br/>(Docker Environment Variable)"]
    end

    Default --> EnvSpecific
    EnvSpecific --> Override
    Override --> DockerEnv
    DockerEnv --> Runtime["Micronaut ApplicationContext"]

    subgraph "Key Code Entities"
        KestraClass["io.kestra.cli.Kestra<br/>(Main Entry Point)"]
        ApplicationYml["application.yml<br/>(Default Settings)"]
        JdbcQueues["kestra.jdbc.queues<br/>(Polling intervals)"]
    end

    Runtime --> KestraClass
    ApplicationYml --> Runtime
    JdbcQueues --> Runtime
```

Sources: [.github/CONTRIBUTING.md:63-68](), [docker-compose.yml:36-59](), [cli/src/main/resources/application.yml:1-245](), [core/src/test/resources/application-test.yml:1-104]()

## Local vs Standalone Modes

Kestra can be started in different modes depending on the infrastructure requirements.

### Local Mode (`server local`)
Local mode is designed for zero-dependency quick starts. It uses in-memory implementations for the queue and repository.
- **Command**: `kestra server local` [README.md:102]().
- **Use Case**: Quick testing without external databases.

### Standalone Mode (`server standalone`)
Standalone mode is the recommended development path for testing "real" database interactions. It bundles the Executor, Scheduler, Worker, and Webserver into a single process.
- **Command**: `kestra server standalone` [docker-compose.yml:30]().
- **Persistence**: Typically used with PostgreSQL or MySQL [docker-compose.yml:37-55]().

### Docker Compose Setup
The project provides a `docker-compose.yml` that bootstraps a full Standalone environment:
- **PostgreSQL 18**: Provides the database for the repository and queue [docker-compose.yml:9-20]().
- **Kestra Server**: Configured with `server standalone` command [docker-compose.yml:30]().
- **Volumes**: Mounts `/var/run/docker.sock` to allow the Kestra server (running as `root` in compose) to manage sibling containers for Docker-based tasks [docker-compose.yml:29, 33]().
- **Termination**: Configured with a `stop_grace_period` of 6 minutes to allow for the 5-minute internal `terminationGracePeriod` [docker-compose.yml:26](), [cli/src/main/resources/application.yml:177]().

Sources: [docker-compose.yml:1-68](), [cli/src/main/resources/application.yml:162-208]()

## Frontend Development

The frontend is located in the `/ui` directory and uses Vite for the development server.

1.  **Installation**: `npm install` inside the `ui` folder [.github/CONTRIBUTING.md:85]().
2.  **Dev Server**: `npm run dev` starts the server at `http://localhost:5173` [.github/CONTRIBUTING.md:86-87]().
3.  **Backend Connection**: When running the UI via Vite, the backend must allow the `http://localhost:5173` origin via Micronaut CORS configuration [.github/CONTRIBUTING.md:111-122]().

### Frontend-Backend Communication

```mermaid
graph LR
    subgraph "Frontend Space (Node.js)"
        Vite["Vite Dev Server<br/>(port 5173)"]
        UI["Vue.js Components"]
    end

    subgraph "Backend Space (JVM)"
        Webserver["Micronaut Server<br/>(port 8080)"]
        KestraCLI["io.kestra.cli.Kestra"]
        SecurityFilter["Micronaut Security Filter"]
    end

    UI -- "REST / SSE" --> Vite
    Vite -- "Proxy/CORS" --> Webserver
    Webserver --> SecurityFilter
    SecurityFilter --> KestraCLI
```

Sources: [.github/CONTRIBUTING.md:83-88](), [cli/src/main/resources/application.yml:57-65](), [webserver/src/test/resources/application-test.yml:2-8]()

---

# Page: Kubernetes Helm Chart

# Kubernetes Helm Chart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [cli/build.gradle](cli/build.gradle)
- [codecov.yml](codecov.yml)
- [core/build.gradle](core/build.gradle)
- [docker-compose-ci.yml](docker-compose-ci.yml)
- [docker-compose-dind.yml](docker-compose-dind.yml)
- [docker-compose.yml](docker-compose.yml)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jdbc-h2/build.gradle](jdbc-h2/build.gradle)
- [jdbc-mysql/build.gradle](jdbc-mysql/build.gradle)
- [jdbc-postgres/build.gradle](jdbc-postgres/build.gradle)
- [jdbc/build.gradle](jdbc/build.gradle)
- [jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java](jdbc/src/test/java/io/kestra/jdbc/JdbcTestUtils.java)
- [platform/build.gradle](platform/build.gradle)
- [plugins/.gitkeep](plugins/.gitkeep)
- [repository-memory/build.gradle](repository-memory/build.gradle)
- [runner-memory/build.gradle](runner-memory/build.gradle)
- [settings.gradle](settings.gradle)
- [storage-local/build.gradle](storage-local/build.gradle)
- [webserver/build.gradle](webserver/build.gradle)
- [webserver/src/main/java/io/kestra/webserver/Application.java](webserver/src/main/java/io/kestra/webserver/Application.java)

</details>



The Kestra Helm chart provides a standardized way to deploy Kestra on Kubernetes clusters. It manages the complex orchestration of Kestra's microservices, including the Webserver, Executor, Scheduler, Worker, and Indexer components. The chart supports multiple deployment strategies, from a simplified standalone mode for development to a highly available distributed architecture for production environments.

## Deployment Modes

The Helm chart supports two primary operational modes, which correspond to how the CLI initializes the application context and runners.

### Standalone Mode
In Standalone mode, all Kestra components run within a single process inside a single Pod. This is ideal for testing, small-scale deployments, or environments with limited resources.

*   **Implementation**: Triggered by the `server standalone` command, which is defined in the CLI module [cli/build.gradle:20-27]().
*   **Internal Orchestration**: Uses a unified runner to initialize the Webserver, Executor, Scheduler, Indexer, and Workers within one JVM.
*   **Resource Efficiency**: Reduced overhead as components share memory and CPU within one container.

### Distributed Mode
For production, Kestra is deployed as a set of independent microservices. This allows for individual scaling and high availability. Each component is typically deployed as a separate Kubernetes Deployment or StatefulSet.

*   **Webserver**: Handles the UI and REST API. It depends on the `:webserver` module [webserver/build.gradle:11-17]().
*   **Executor**: Manages the state machine of flow executions [settings.gradle:30]().
*   **Scheduler**: Handles time-based triggers and polling [settings.gradle:31]().
*   **Worker**: Executes the actual tasks. Workers can be scaled horizontally to handle increased load [settings.gradle:32]().
*   **Indexer**: Processes queue messages for logging and metrics persistence [settings.gradle:34]().

### Component Architecture Diagram

The following diagram illustrates how the Helm chart maps deployment concepts to specific code modules and CLI entry points.

**Deployment Mapping: Concepts to Code Entities**
```mermaid
graph TD
    subgraph "Kubernetes Deployment (Helm)"
        A["Helm Chart (charts/kestra)"] --> B{"Deployment Mode"}
        
        B -- "Standalone" --> C["K8s Deployment: kestra-standalone"]
        C --> D["CLI Entry: io.kestra.cli.Kestra"]
        D --> E["Command: server standalone"]
        
        B -- "Distributed" --> F["K8s Microservices"]
        F --> G["kestra-webserver"]
        F --> H["kestra-executor"]
        F --> I["kestra-worker"]
        
        G --> G1["Module: :webserver"]
        H --> H1["Module: :executor"]
        I --> I1["Module: :worker"]
    end

    subgraph "Shared Infrastructure"
        J[("JDBC Database")]
        K["StorageInterface (S3/GCS/Local)"]
    end

    E --> J
    E --> K
    G1 --> J
    H1 --> J
    I1 --> K
```
Sources: [cli/build.gradle:5-27](), [settings.gradle:29-34](), [build.gradle:50-54]().

## Configuration and Values

The `values.yaml` file is the central point for configuring the deployment. Key configuration areas include:

### Database and Queue Configuration
Kestra requires a JDBC-compliant database for metadata and, in many configurations, for the message queue.
*   **Supported Databases**: MySQL, PostgreSQL, and H2 (for testing) [platform/build.gradle:117-119]().
*   **Configuration**: Defined under `datasources` in the configuration block, mapping to the `jdbc-postgres`, `jdbc-mysql`, or `jdbc-h2` modules [cli/build.gradle:55-57]().

### Storage Configuration
Task inputs, outputs, and internal data are stored via a `StorageInterface`.
*   **Local Storage**: Uses a persistent volume within the cluster, implemented in the `:storage-local` module [storage-local/build.gradle:1-5]().
*   **Cloud Storage**: Integration with AWS S3, Google Cloud Storage, or Azure Blob Storage via plugins, using cloud BOMs for version alignment [platform/build.gradle:37-39]().

### Service Accounts and RBAC
The Helm chart allows the creation of a dedicated `ServiceAccount`. This is critical when using the Kubernetes Task Runner or when Kestra needs to interact with the Kubernetes API to manage other resources.

## Autoscaling and Resource Management

Horizontal Pod Autoscaling (HPA) is primarily supported for the **Worker** component. Since Workers are stateless and pull jobs from the queue, they can be scaled dynamically based on CPU or Memory utilization.

**Worker Execution Flow**
```mermaid
graph LR
    subgraph "K8s Cluster"
        Q["Queue (JDBC/Kafka)"] --> W1["Worker Pod 1"]
        Q --> W2["Worker Pod 2"]
        Q --> Wn["Worker Pod n"]
        
        W1 --> T1["Task Execution (:worker)"]
        W2 --> T2["Task Execution (:worker)"]
        Wn --> Tn["Task Execution (:worker)"]
    end

    subgraph "Scaling Logic"
        M["Metrics Server"] --> HPA["HorizontalPodAutoscaler"]
        HPA -- "Scale Up/Down" --> Wn
    end
```
Sources: [settings.gradle:32](), [cli/build.gradle:68](), [docker-compose.yml:54-55]().

## Ingress and Networking

The Webserver component exposes the UI and API on port `8080` by default [docker-compose.yml:60-61](). The Helm chart provides an Ingress resource template to expose Kestra externally, supporting common controllers like NGINX or Traefik. The webserver utilizes Netty for high-performance HTTP handling [webserver/build.gradle:17]().

## Migration Notes (v0.x to v1.0+)

The transition to v1.0 and beyond introduced several changes in how components are structured:
1.  **Unified CLI**: All server components are now sub-commands of the `io.kestra.cli.Kestra` main class [build.gradle:50-54]().
2.  **Java Version**: Kestra now requires Java 25 [build.gradle:56-60]().
3.  **Worker Controller**: Introduction of the `worker-controller` module for improved coordination between Workers and the Executor [settings.gradle:33]().
4.  **Platform BOM**: Centralized dependency management via the `:platform` module to ensure version consistency across all Kubernetes components [platform/build.gradle:1-12]().

## Common Overrides

| Value Path | Description | Default |
| :--- | :--- | :--- |
| `kestra.serverType` | Set to `standalone` or `distributed` | `standalone` |
| `worker.replicaCount` | Number of worker instances in distributed mode | `1` |
| `postgresql.enabled` | Whether to deploy an internal PostgreSQL chart | `true` |
| `ingress.enabled` | Enable Ingress resource for UI access | `false` |
| `kestra.configuration` | YAML string containing Micronaut application configuration | `{}` |

Sources: [docker-compose.yml:22-60](), [cli/build.gradle:5-27](), [platform/build.gradle:119]().

---

# Page: Glossary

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