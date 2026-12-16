<!-- source: DeepWiki mcp.deepwiki.com · repo kestra-io/kestra · page 1 Kestra Overview · fetched 2026-11-19 -->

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

