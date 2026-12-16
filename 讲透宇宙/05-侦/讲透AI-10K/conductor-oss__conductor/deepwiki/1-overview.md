<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/documentation.yaml](.github/ISSUE_TEMPLATE/documentation.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELATED.md](RELATED.md)
- [SECURITY.md](SECURITY.md)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [annotations-processor/README.md](annotations-processor/README.md)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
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
- [docs/quickstart/index.md](docs/quickstart/index.md)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [rest/src/main/resources/static/index.html](rest/src/main/resources/static/index.html)
- [rest/src/main/resources/static/logo.png](rest/src/main/resources/static/logo.png)
- [server/build.gradle](server/build.gradle)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



This document provides a high-level introduction to Conductor, explaining its purpose as a microservices orchestration engine, its architectural design, core components, and deployment options. For detailed information about specific subsystems, refer to the child pages: [Key Concepts](#1.1), [System Architecture](#2), and subsequent sections.

## What is Conductor?

Conductor is an open-source, durable workflow engine built at [Netflix](https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40) for orchestrating microservices, AI agents, and durable workflows at internet scale [README.md:23-23](). It enables developers to define, execute, and monitor complex workflows that coordinate interactions between distributed services, external APIs, and LLM providers [README.md:73-73]().

The platform treats workflows as first-class citizens defined in JSON format, decoupling orchestration logic from business logic [README.md:80-80](). This separation allows workflows to evolve independently of the underlying microservices, enabling flexibility and resilience in distributed architectures.

**Key capabilities:**
- **Durable Execution**: Every step is persisted, surviving crashes and network failures [README.md:79-79]().
- **AI Agent Orchestration**: Native support for 14+ LLM providers, MCP tool calling, and vector databases [README.md:81-81]().
- **Polyglot Workers**: SDKs in Java, Python, Go, JavaScript, C#, Ruby, or Rust [README.md:85-85]().
- **Full Replayability**: Restart from the beginning or retry failed steps at any time [README.md:83-83]().
- **Internet Scale**: Battle-tested at companies like Netflix, Tesla, and LinkedIn [README.md:84-84]().

**Sources**: [README.md:23-86]()

## Problem Domain

Conductor addresses the complexity of coordinating work across distributed systems where:

1. **Service orchestration** requires defining execution order, conditional logic, loops, and parallel execution.
2. **Failure handling** must be automated with retries, timeouts, and fallback strategies [README.md:21-21]().
3. **State management** needs to persist across long-running workflows (hours/days) [README.md:79-79]().
4. **Observability** requires tracking execution progress and debugging failed workflows visually via the UI [README.md:38-38]().
5. **Decoupling** is necessary to prevent tight coupling between services [README.md:80-80]().

The platform provides a declarative model for defining workflows while handling the operational complexity of distributed execution and state persistence.

**Sources**: [README.md:21-86]()

## High-Level Architecture

Conductor follows a layered architecture with clear separation of concerns. It is built as a Spring Boot application [server/build.gradle:15-15]().

### Code-to-System Mapping
The following diagram bridges the natural language components to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "API & Entrypoints"
        RestAPI["conductor-rest<br/>(REST Controllers)"]
        GrpcAPI["conductor-grpc-server<br/>(gRPC Services)"]
        Main["com.netflix.conductor.Conductor<br/>(Main Entrypoint)"]
    end
    
    subgraph "Core Orchestration Engine"
        WE["WorkflowExecutor<br/>(core module)"]
        DS["DeciderService<br/>(Decision Logic)"]
        ES["ExecutionService<br/>(Task/Workflow Ops)"]
        MS["MetadataService<br/>(Def Management)"]
    end
    
    subgraph "Execution & Persistence"
        Facade["ExecutionDAOFacade<br/>(DAO Orchestrator)"]
        EDAO["ExecutionDAO<br/>(Persistence Interface)"]
        MDAO["MetadataDAO<br/>(Metadata Interface)"]
        IDAO["IndexDAO<br/>(Search Interface)"]
    end

    Main --> RestAPI
    Main --> GrpcAPI
    RestAPI --> WE
    RestAPI --> ES
    GrpcAPI --> WE
    WE --> DS
    WE --> Facade
    ES --> Facade
    MS --> MDAO
    Facade --> EDAO
    Facade --> IDAO
```

**Sources**: [server/build.gradle:19-21](), [server/build.gradle:121-121](), [settings.gradle:21-23]()

## Core Components

The orchestration engine centers around four primary services that work together to execute workflows:

### WorkflowExecutor
The `WorkflowExecutor` manages the complete workflow lifecycle including starting workflows, updating task states, and scheduling tasks. It acts as the main coordinator that invokes decision logic to evaluate workflow state after each update.

### DeciderService
The `DeciderService` is the "brain" of Conductor. It evaluates the current workflow state against the workflow definition to determine which tasks should be scheduled next. It handles conditional logic, loops (e.g., `DO_WHILE` [README.md:111-111]()), and parallel execution.

### ExecutionService
The `ExecutionService` provides the API for task polling, task updates, and search operations. Workers poll this service for tasks, execute business logic, and report results back.

### MetadataService
The `MetadataService` manages workflow definitions, task definitions, and event handler configurations. It provides validation and CRUD operations for all metadata objects.

For details, see [Key Concepts](#1.1).

**Sources**: [server/build.gradle:19-21](), [settings.gradle:22-23]()

## Module Structure

Conductor uses a modular Gradle-based build system. All projects use Java 21 [build.gradle:48-53]().

```mermaid
graph TD
    subgraph "Foundation"
        Common["conductor-common"]
        Core["conductor-core"]
        Annotations["conductor-annotations"]
    end

    subgraph "Persistence Implementations"
        Redis["conductor-redis-persistence"]
        Postgres["conductor-postgres-persistence"]
        MySQL["conductor-mysql-persistence"]
        Cassandra["conductor-cassandra-persistence"]
        SQLite["conductor-sqlite-persistence"]
    end

    subgraph "Indexing (Build-time Selection)"
        ES7["conductor-es7-persistence"]
        ES8["conductor-es8-persistence"]
        OS2["conductor-os-persistence-v2"]
        OS3["conductor-os-persistence-v3"]
    end

    subgraph "AI & Agents"
        AI["conductor-ai"]
        AgentSpan["conductor-agentspan"]
    end

    Core --> Common
    Common --> Annotations
    Redis --> Core
    Postgres --> Core
    AI --> Core
    AgentSpan --> AI
```

**Sources**: [server/build.gradle:19-61](), [build.gradle:40-53](), [settings.gradle:14-81]()

## Persistence and Indexing

Conductor employs a pluggable persistence strategy. Operators can choose backends at build or runtime.

### Primary Storage
The system supports multiple relational and NoSQL backends:
- **Redis**: High-performance in-memory storage [server/build.gradle:44-44]().
- **PostgreSQL / MySQL**: ACID-compliant relational storage [server/build.gradle:46-47]().
- **Cassandra**: Distributed NoSQL for horizontal scalability [server/build.gradle:45-45]().
- **SQLite**: Default lightweight storage for local development [server/build.gradle:48-48](), [application.properties:17-17]().

### Indexing Layer
Indexing backends for search and analytics are selected at build-time via the `indexingBackend` property to avoid classpath conflicts [server/build.gradle:51-64]().
- **Elasticsearch (v7, v8)** [server/build.gradle:58-61]().
- **OpenSearch (v2, v3)** [server/build.gradle:53-57]().

**Sources**: [server/build.gradle:42-64](), [application.properties:16-19]()

## Deployment Options

### Quick Start
The easiest way to run Conductor is via the CLI or Docker:
- **CLI**: `conductor server start` [README.md:35-35]().
- **Docker**: `docker run -p 5000:5000 -p 8080:8080 conductoross/conductor:next` [README.md:67-67]().

### Building from Source
Conductor is a Spring Boot application [server/build.gradle:15-15](). It can be built using Gradle:
```shell
./gradlew build -x test
```
The server entrypoint is `com.netflix.conductor.Conductor` [server/build.gradle:121-121]().

**Sources**: [README.md:29-70](), [server/build.gradle:116-127](), [docker/server/Dockerfile:27-31]()

## Technology Stack

| Component | Technology | Version / Reference |
|-----------|-----------|---------|
| **Language** | Java | 21 [build.gradle:48-53]() |
| **Framework** | Spring Boot | 3.3.5 [build.gradle:24-24]() |
| **Build System** | Gradle | [build.gradle:1-25]() |
| **UI** | React / Node.js | v16+ [README.md:31-31]() |
| **Persistence** | Redis, Postgres, MySQL, Cassandra, SQLite | [server/build.gradle:43-48]() |
| **Indexing** | Elasticsearch, OpenSearch | [server/build.gradle:51-64]() |
| **AI Integration** | Spring AI | 1.1.2 [dependencies.gradle:91-91]() |
| **Protocols** | REST (Jersey/Spring), gRPC | [dependencies.gradle:30-59](), [grpc/build.gradle:34-36]() |

**Sources**: [build.gradle:24-53](), [dependencies.gradle:17-100](), [server/build.gradle:18-114]()

---

