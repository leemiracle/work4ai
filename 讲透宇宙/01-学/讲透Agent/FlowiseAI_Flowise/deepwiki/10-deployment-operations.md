<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 10 Deployment & Operations · fetched 2026-11-13 -->

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image-dockerhub.yml](.github/workflows/docker-image-dockerhub.yml)
- [.github/workflows/docker-image-ecr.yml](.github/workflows/docker-image-ecr.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/proprietary-path-guard.yml](.github/workflows/proprietary-path-guard.yml)
- [.github/workflows/test_docker_build.yml](.github/workflows/test_docker_build.yml)
- [.husky/pre-push](.husky/pre-push)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [docker/Dockerfile](docker/Dockerfile)
- [packages/server/src/enterprise/utils/tenantRequestGuards.test.ts](packages/server/src/enterprise/utils/tenantRequestGuards.test.ts)

</details>



This document provides a high-level overview of deploying and operating Flowise in production environments, covering installation methods, deployment architectures, runtime modes, and operational patterns. For detailed information on specific topics, see the following child pages:

- **Environment Configuration**: [Environment Configuration](#10.1) — Comprehensive guide to environment variables, configuration precedence, and runtime overrides.
- **Docker & Container Deployment**: [Docker & Container Deployment](#10.2) — Docker Compose configurations, standard vs. queue mode, and CI/CD workflows.
- **Logging & Observability**: [Logging & Observability](#10.3) — Monitoring, Winston logging, OpenTelemetry integration, and LLM observability.
- **Evaluation System**: [Evaluation System](#10.4) — Framework for running evaluations, calculating costs, and tracing execution quality.

---

## Installation Methods

Flowise supports multiple deployment entry points depending on whether you are running from source, via global npm packages, or inside containerized infrastructure.

### Deployment Entry Points

The following diagram maps natural language deployment concepts to the specific code entities that handle system startup.

**Startup Sequence & Code Entities**
```mermaid
graph TB
    subgraph "CLI_Entry_Points"
        NPM["NPM Global<br/>'flowise start'"]
        Source["Source Build<br/>'pnpm start'"]
    end

    subgraph "Command_Logic_[packages/server/src/commands/]"
        StartClass["class Start extends BaseCommand"]
        BaseClass["abstract class BaseCommand"]
        StartRun["Start.run()"]
        BaseInit["BaseCommand.init()"]
    end

    subgraph "Server_Initialization_[packages/server/src/]"
        DataSourceInit["DataSource.init()"]
        ServerStart["Server.start()"]
        AppClass["class App"]
    end

    NPM --> StartRun
    Source --> StartRun
    StartRun --> BaseInit
    BaseInit --> DataSourceInit
    DataSourceInit --> ServerStart
    ServerStart --> AppClass
```
Sources: [packages/server/src/commands/start.ts:6-11](), [packages/server/src/commands/base.ts:13-168](), [packages/server/src/commands/start.ts:24-25]()

### NPM Installation
The simplest method for quick deployment or development:
```bash
npm install -g flowise
flowise start
```
This method uses the pre-built package and defaults to a SQLite database.
Sources: [docker/Dockerfile:15-16](), [packages/server/.env.example:7]()

### Docker Deployment
Docker provides consistent runtime environments. Flowise provides multi-stage `Dockerfile` definitions and automated GitHub Actions workflows for building and pushing images [Dockerfile:1-45](), [docker/Dockerfile:1-40](), [.github/workflows/docker-image-dockerhub.yml:1-147]().
- **Standard Image**: `flowiseai/flowise:latest`
- **Worker Image**: Used for horizontal scaling in Queue Mode (`flowiseai/flowise-worker`)
- **Build Process**: Relies on Node.js 24 Alpine base images and multi-stage compilation steps [Dockerfile:7](), [docker/Dockerfile:5]().

Sources: [Dockerfile:1-45](), [docker/Dockerfile:1-40](), [.github/workflows/docker-image-dockerhub.yml:39-62]()

---

## Deployment Architectures

Flowise supports two main architectures depending on scaling requirements. For deep configuration details, see [Docker & Container Deployment](#10.2).

### Single Server Architecture (Default)
In this mode, the Express server handles API requests, the UI, and the execution of chatflows synchronously.
- **MODE**: `main` (implicit default)
- **Database**: Configurable via `DATABASE_TYPE` (postgres, mysql, sqlite, etc.).
- **Storage**: Configurable via `STORAGE_TYPE` (local, s3, gcs, azure).

Sources: [packages/server/.env.example:1-72](), [packages/server/src/commands/base.ts:89]()

### Queue Mode Architecture (Scalable)
Queue mode separates the API gateway from workflow execution using **BullMQ** and **Redis**.

**Queue Mode Entity Mapping**
```mermaid
graph LR
    subgraph "Main_Process_[MODE=queue]"
        API["Express App"]
        PQ["PredictionQueue"]
    end

    subgraph "Message_Broker"
        Redis[("Redis Instance<br/>REDIS_URL")]
    end

    subgraph "Worker_Process_[MODE=queue]"
        Worker["Worker"]
        WorkerHealth["WorkerPort Server"]
    end

    API --> PQ
    PQ -->|"Enqueue Job"| Redis
    Redis -->|"Dequeue Job"| Worker
    Worker -->|"Status Updates"| Redis
```
Sources: [packages/server/src/commands/base.ts:89-105](), [docker/docker-compose.yml:121-137](), [docker/worker/docker-compose.yml:8]()

---

## Configuration & Initialization

### Configuration Hierarchy
Flowise resolves runtime configuration with the following precedence:
1. **CLI Flags**: Passed during startup (e.g., `--PORT=3001`). Defined as `Flags` in `BaseCommand`.
2. **Environment Variables**: Defined in `.env` files via `dotenv.config()`.
3. **Defaults**: Hardcoded values in the codebase.

The `BaseCommand` class defines flags that map directly to `process.env` variables for database, storage, security, and more. For exhaustive documentation on all available variables, see [Environment Configuration](#10.1).
Sources: [packages/server/src/commands/base.ts:6-168]()

### Component Discovery
At startup, the `NodesPool` class dynamically discovers and loads all available nodes and credentials.
- **Filtering**: Nodes can be excluded via the `DISABLED_NODES` environment variable.
- **Customization**: Community nodes visibility can be toggled via `SHOW_COMMUNITY_NODES`.

Sources: [packages/server/src/commands/base.ts:25-27](), [packages/server/.env.example:83-85]()

---

## Operations & Health

### Health Checks & Monitoring
Flowise and its workers provide mechanisms for monitoring system health and execution tracing. For application logging, OpenTelemetry integration, and metrics configuration, see [Logging & Observability](#10.3).
- **Worker Health**: Workers run on a dedicated `WORKER_PORT` (default 5566).
- **Redis Connectivity**: Essential for Queue Mode operations.

Sources: [packages/server/.env.example:127-136](), [docker/worker/docker-compose.yml:8]()

### Graceful Shutdown
The system implements a graceful shutdown pattern to ensure in-flight executions complete and database connections close properly.
- **Signals**: Listens for termination signals via `onTerminate()`.
- **Cleanup**: Calls `stopApp()` on the `Server` instance to release resources.
- **Timeout**: Forces shutdown after 30 seconds if cleanup hangs.

Sources: [packages/server/src/commands/base.ts:174-188](), [packages/server/src/commands/start.ts:21-32]()

### Logging & Sanitization
The logging system supports multiple levels (`error`, `warn`, `info`, `verbose`, `debug`). It automatically sanitizes sensitive fields from request bodies and headers to prevent credential leakage in logs.
- **Sanitized Body Fields**: `password`, `secret`, `token`, `apikey`, etc.
- **Sanitized Header Fields**: `authorization`, `x-api-key`, `cookie`.

Sources: [packages/server/.env.example:38-42](), [packages/server/src/commands/base.ts:31-33]()

---

