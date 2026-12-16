# Page: OpenCTI Platform Overview

# OpenCTI Platform Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/LABELS.md](.github/LABELS.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/instructions/docs.instructions.md](.github/instructions/docs.instructions.md)
- [.github/labels.yml](.github/labels.yml)
- [.github/workflows/pr-add-labels.yml](.github/workflows/pr-add-labels.yml)
- [.github/workflows/pr-check-conventions.yml](.github/workflows/pr-check-conventions.yml)
- [.github/workflows/pr-check-linked-issue.yml](.github/workflows/pr-check-linked-issue.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [client-python/docs/make.bat](client-python/docs/make.bat)
- [client-python/pycti/__init__.py](client-python/pycti/__init__.py)
- [client-python/pycti/entities/opencti_audit.py](client-python/pycti/entities/opencti_audit.py)
- [client-python/pycti/entities/opencti_log.py](client-python/pycti/entities/opencti_log.py)
- [docs/README.md](docs/README.md)
- [docs/docs/assets/css/custom.css](docs/docs/assets/css/custom.css)
- [docs/docs/assets/images/favicon.png](docs/docs/assets/images/favicon.png)
- [docs/docs/assets/logo.png](docs/docs/assets/logo.png)
- [docs/docs/deployment/assets/cluster-mode.png](docs/docs/deployment/assets/cluster-mode.png)
- [docs/docs/deployment/assets/csv.png](docs/docs/deployment/assets/csv.png)
- [docs/docs/deployment/assets/streams.png](docs/docs/deployment/assets/streams.png)
- [docs/docs/deployment/assets/taxii.png](docs/docs/deployment/assets/taxii.png)
- [docs/docs/deployment/authentication.md](docs/docs/deployment/authentication.md)
- [docs/docs/deployment/breaking-changes.md](docs/docs/deployment/breaking-changes.md)
- [docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md](docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md)
- [docs/docs/deployment/connectors.md](docs/docs/deployment/connectors.md)
- [docs/docs/deployment/installation.md](docs/docs/deployment/installation.md)
- [docs/docs/deployment/integrations.md](docs/docs/deployment/integrations.md)
- [docs/docs/deployment/mcp-server.md](docs/docs/deployment/mcp-server.md)
- [docs/docs/deployment/overview.md](docs/docs/deployment/overview.md)
- [docs/docs/deployment/resources.md](docs/docs/deployment/resources.md)
- [docs/docs/deployment/upgrade.md](docs/docs/deployment/upgrade.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/main.html](docs/overrides/main.html)
- [opencti-platform/opencti-front/package.json](opencti-platform/opencti-front/package.json)
- [opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json](opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json)
- [opencti-platform/opencti-front/yarn.lock](opencti-platform/opencti-front/yarn.lock)
- [opencti-platform/opencti-graphql/package.json](opencti-platform/opencti-graphql/package.json)
- [opencti-platform/opencti-graphql/src/python/requirements.txt](opencti-platform/opencti-graphql/src/python/requirements.txt)
- [opencti-platform/opencti-graphql/yarn.lock](opencti-platform/opencti-graphql/yarn.lock)
- [opencti-worker/config.yml.sample](opencti-worker/config.yml.sample)
- [opencti-worker/requirements.txt](opencti-worker/requirements.txt)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a high-level introduction to OpenCTI (Open Cyber Threat Intelligence Platform), explaining its purpose as a comprehensive threat intelligence management system, its architectural philosophy centered on modularity and scalability, and its three-tier system design consisting of frontend, backend, and worker components. It outlines the platform’s core technology stack, infrastructure dependencies, and the interactions between major components to enable collaborative cyber threat intelligence operations.

As a parent page, this section covers high-level architectural concepts. For detailed information on specific subsystems, consult the child pages:
- [System Architecture and Components](#1.1) — Detailed explanation of infrastructure dependencies, platform initialization lifecycle, and the migration framework.
- [Installation and Deployment](#1.2) — Methods for Docker, Kubernetes, FIPS-compliant builds, and production tuning.
- [Development and CI/CD](#1.3) — Monorepo structure, build processes, Nx tasks, and CI/CD pipelines.
- [Testing Strategy](#1.4) — Testing pyramid including backend unit/integration tests (`vitest`), frontend tests, and Playwright E2E suites.

**Sources:**  
[README.md:19-34](), [docs/mkdocs.yml:113-116]()

---

## What is OpenCTI?

OpenCTI is an open-source platform designed to help organizations manage, analyze, and share cyber threat intelligence (CTI) knowledge and observables in a structured and standardized way. The platform structures data using a knowledge schema based on the **STIX 2.1** standard, facilitating the organization and visualization of both technical and non-technical threat information.

**Current Version**: 7.261002.0

**Key Objectives**:
- **Capitalization**: Capitalize on both technical elements (such as TTPs and observables) and non-technical information (such as attribution and victimology), linking each piece to its primary source (reports, MISP events, etc.).
- **Inference**: Automatically derive new relations from existing data through an advanced Rule Engine, helping analysts gain meaningful knowledge from raw inputs.
- **Integration**: Support STIX2 bundles natively and enable connections with other tools such as MISP, TheHive, and MITRE ATT&CK frameworks.
- **Editions**: Available in Community (CE) and Enterprise (EE) editions, with the Enterprise Edition offering additional advanced features.

The platform aims to provide a comprehensive tool allowing users to build, maintain, and explore cyber threat intelligence knowledge with confidence levels, linking, history, and workflow support.

**Sources:**  
[README.md:19-43](), [opencti-platform/opencti-graphql/package.json:3-3](), [opencti-platform/opencti-front/package.json:3-3]()

---

## Three-Tier Architecture

OpenCTI adopts a classical three-tier architecture pattern separating concerns into distinct layers:

- **Frontend (Presentation Tier)**  
  A React Single Page Application (SPA) that provides an interactive and modern user interface with real-time capabilities.

- **Backend (Application Tier)**  
  A Node.js-based GraphQL API server that manages business logic, data processing, interfacing with databases, and various platform services.

- **Worker (Processing Tier)**  
  Asynchronous Python workers handle heavy tasks such as data ingestion, complex processing, and external connector integrations.

This separation enables scalability, modularity, and flexibility, allowing each tier to scale independently and be maintained or extended with minimal cross-impact.

### OpenCTI System Architecture and Code Mapping

```mermaid
graph TB
    subgraph "Presentation Tier"
        frontend["opencti-front<br/>React 19.2 + Vite<br/>Relay GraphQL Client"]
    end

    subgraph "Application Tier"
        backend["opencti-graphql<br/>Node.js Backend<br/>Apollo Server<br/>src/http/httpPlatform.js"]
        sse["sseMiddleware.js<br/>createSseMiddleware()"]
        managers["Manager Services<br/>history_manager, rule_engine, task_scheduler"]
    end

    subgraph "Worker Tier"
        python_worker["opencti-worker<br/>Python Worker<br/>worker.py<br/>pycti SDK"]
    end

    subgraph "Infrastructure Layer"
        redis["Redis 5.8+<br/>ioredis<br/>Streams & Cache"]
        elasticsearch["Elasticsearch / OpenSearch<br/>Primary Data Store"]
        storage["MinIO / S3<br/>@aws-sdk/client-s3<br/>File Storage"]
        rabbitmq["RabbitMQ<br/>amqplib<br/>Message Queue"]
    end

    frontend -->|"GraphQL (Relay)"| backend
    frontend -->|"SSE Subscription"| sse
    backend --> redis
    backend --> elasticsearch
    backend --> storage
    backend --> rabbitmq
    sse --> redis
    managers --> redis
    managers --> elasticsearch
    managers --> rabbitmq
    rabbitmq --> python_worker
    python_worker -->|"GraphQL API calls"| backend
```

For detailed architectural workflows, see [System Architecture and Components](#1.1).

**Sources:**  
[opencti-platform/opencti-front/package.json:39-136](), [opencti-platform/opencti-graphql/package.json:54-142](), [opencti-worker/requirements.txt:1-5]()

---

## Frontend Layer

The frontend (`opencti-front`) is a modern React-based SPA that communicates with the backend through a GraphQL API using Relay. It provides a rich and intuitive user interface for analysts to navigate, query, and visualize threat intelligence data, including real-time notifications using Server-Sent Events (SSE).

### Frontend Technology Stack

| Component       | Technology        | Description                              |
|-----------------|-------------------|------------------------------------------|
| Framework       | React 19.2        | UI component library and rendering       |
| Build Tool      | Vite              | Efficient bundling and development server |
| GraphQL Client  | Relay 21.0.1      | Declarative and efficient data fetching |
| UI Components   | Material-UI 6.5   | Design system and reusable components    |
| Visualization   | react-force-graph | 2D/3D graph visualization of threat data|

For details on component structures, filtering, and the design system migration, see [System Architecture and Components](#1.1) and [Development and CI/CD](#1.3).

**Sources:**  
[opencti-platform/opencti-front/package.json:10-135]()

---

## Backend Layer

The backend (`opencti-graphql`) is a Node.js 20+ application serving as the core orchestrator of the platform. It exposes a GraphQL API (via Apollo Server) for data access and mutation and hosts various supporting HTTP endpoints for integrations. It also manages system state, business logic, and coordination of background tasks using a modular manager service framework.

### Core Backend Components

| Component           | Description                                     | Relevant Code Entity                    |
|---------------------|------------------------------------------------|---------------------------------------|
| GraphQL API Server  | Handles queries, mutations, subscriptions       | `@apollo/server` [opencti-platform/opencti-graphql/package.json:55-55]() |
| Express HTTP Server | Serves REST endpoints including TAXII, feeds, SSE | `express` [opencti-platform/opencti-graphql/package.json:118-118]() |
| Middleware Layer    | Abstractions for DB and event stores             | Redis, Elasticsearch interaction layers |
| Manager Services    | Background jobs and modules like history, rules, connectors | Managed via platform initialization scripts |

For deep dives into database adapters, query builders, and managers, see [System Architecture and Components](#1.1).

**Sources:**  
[opencti-platform/opencti-graphql/package.json:51-142]()

---

## Worker Layer

OpenCTI’s worker layer (`opencti-worker`) is implemented in Python and is responsible for asynchronous processing tasks such as STIX bundle ingestion, connector operations, rule evaluations, and other background jobs that require scalability and concurrency outside the main Node.js process.

### Worker Architecture

- Python 3.12-based worker processes (`opencti-worker`).
- Integration with RabbitMQ message queues using standard Python AMQP clients (`amqplib` equivalents via `pycti`).
- Uses the official `pycti` Python client library to communicate with the OpenCTI GraphQL API.
- Supports parallel processing and real-time message handling.

### Key Dependencies

| Dependency | Purpose                              |
|------------|------------------------------------|
| pycti      | Official Python SDK for OpenCTI API [opencti-worker/requirements.txt:1-1]() |
| parsuricata, yara-python, pysigma | Threat signature parsing and detection libraries [opencti-platform/opencti-graphql/src/python/requirements.txt:2-4]() |
| OpenTelemetry | Telemetry and monitoring instrumentation [opencti-worker/requirements.txt:2-4]() |

**Sources:**  
[opencti-platform/opencti-graphql/src/python/requirements.txt:1-9](), [opencti-worker/requirements.txt:1-7](), [client-python/pycti/__init__.py:1-108]()

---

## Infrastructure Dependencies

OpenCTI relies on several specialized infrastructure components for storage, caching, and messaging. These external dependencies and their configuration keys are all manageable via environment variables or configuration files.

| Dependency      | Role                           | Code Reference or Technology                 |
|-----------------|--------------------------------|----------------------------------------------|
| Redis           | Caching, User Sessions, Event Streams | `ioredis` client [opencti-platform/opencti-graphql/package.json:137-137]() |
| Elasticsearch / OpenSearch | Primary data storage and search  | `@elastic/elasticsearch` [opencti-platform/opencti-graphql/package.json:62-62]() |
| MinIO / S3      | Object storage for files and artifacts | AWS SDK for S3 client [opencti-platform/opencti-graphql/package.json:57-57]() |
| RabbitMQ        | Asynchronous messaging broker | `amqplib` client [opencti-platform/opencti-graphql/package.json:95-95]() |

For deployment configurations and tuning, see [Installation and Deployment](#1.2).

**Sources:**  
[opencti-platform/opencti-graphql/package.json:57-137]()

---

## CI/CD and Development

OpenCTI development uses a monorepo structure with Yarn Workspaces and Nx (`nx`) to organize frontend and backend codebases efficiently.

- The **frontend** and **backend** packages are independently built with reusable scripts defined in root and workspace `package.json` files.
- The backend uses Node.js and TypeScript with strict code linting and testing setups.
- Python dependencies managed separately for worker components.
- CI/CD pipelines automate testing, linting, building, and deployment preparations.

For complete environment setup instructions and deployment details, refer to [Installation and Deployment](#1.2) and [Development and CI/CD](#1.3).

**Sources:**  
[package.json:10-31](), [opencti-platform/opencti-front/package.json:5-34](), [opencti-platform/opencti-graphql/package.json:6-42]()

---

## Summary of Child Pages

- **[System Architecture and Components](#1.1)**: Three-tier architecture details, infrastructure bindings, and lifecycle management.
- **[Installation and Deployment](#1.2)**: Docker Compose setup, environment variables, FIPS-compliant builds, and Kubernetes options.
- **[Development and CI/CD](#1.3)**: Nx monorepo workflows, development containers, and build automation pipelines.
- **[Testing Strategy](#1.4)**: Backend testing with `vitest`, frontend testing, and Playwright end-to-end suites.

**Sources:**  
[README.md:52-60]()

---

# Page: System Architecture and Components

# System Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/docs.instructions.md](.github/instructions/docs.instructions.md)
- [docs/README.md](docs/README.md)
- [docs/docs/assets/css/custom.css](docs/docs/assets/css/custom.css)
- [docs/docs/assets/images/favicon.png](docs/docs/assets/images/favicon.png)
- [docs/docs/assets/logo.png](docs/docs/assets/logo.png)
- [docs/docs/deployment/assets/cluster-mode.png](docs/docs/deployment/assets/cluster-mode.png)
- [docs/docs/deployment/assets/csv.png](docs/docs/deployment/assets/csv.png)
- [docs/docs/deployment/assets/streams.png](docs/docs/deployment/assets/streams.png)
- [docs/docs/deployment/assets/taxii.png](docs/docs/deployment/assets/taxii.png)
- [docs/docs/deployment/authentication.md](docs/docs/deployment/authentication.md)
- [docs/docs/deployment/breaking-changes.md](docs/docs/deployment/breaking-changes.md)
- [docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md](docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md)
- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/connectors.md](docs/docs/deployment/connectors.md)
- [docs/docs/deployment/installation.md](docs/docs/deployment/installation.md)
- [docs/docs/deployment/integrations.md](docs/docs/deployment/integrations.md)
- [docs/docs/deployment/mcp-server.md](docs/docs/deployment/mcp-server.md)
- [docs/docs/deployment/overview.md](docs/docs/deployment/overview.md)
- [docs/docs/deployment/resources.md](docs/docs/deployment/resources.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/deployment/upgrade.md](docs/docs/deployment/upgrade.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/main.html](docs/overrides/main.html)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/boot.ts](opencti-platform/opencti-graphql/src/boot.ts)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/config/tracing.ts](opencti-platform/opencti-graphql/src/config/tracing.ts)
- [opencti-platform/opencti-graphql/src/database/migration-metrics.ts](opencti-platform/opencti-graphql/src/database/migration-metrics.ts)
- [opencti-platform/opencti-graphql/src/database/migration.js](opencti-platform/opencti-graphql/src/database/migration.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/graphql/graphql.js](opencti-platform/opencti-graphql/src/graphql/graphql.js)
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js](opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js)
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js](opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/initialization.ts](opencti-platform/opencti-graphql/src/initialization.ts)
- [opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts](opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts)
- [opencti-platform/opencti-graphql/src/lock/master-lock.js](opencti-platform/opencti-graphql/src/lock/master-lock.js)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the OpenCTI platform’s system architecture and key components. It covers the platform's three-tiered structure — frontend, backend, and worker tiers — detailing their respective roles, implementations, and interactions. Furthermore, it describes the external infrastructure dependencies (Redis, Elasticsearch/OpenSearch, MinIO, RabbitMQ), the platform’s lifecycle during initialization including dependency checks, and the migration framework that ensures schema upgrades and platform continuity.

For subsystem-specific details, see further documentation references.

---

## Three-Tier Architecture

OpenCTI’s architecture strictly separates concerns into three tiers, each running in dedicated processes or containers:

- **Frontend Tier:** User interface and client interactions.
- **Backend Tier:** Core server logic, GraphQL API, data persistence, and service orchestration.
- **Worker Tier:** Background processing and external connector execution.

This clear separation allows scalability, maintainability, and decoupling of components.

### Architecture Overview

```mermaid
graph TB
    subgraph "Frontend Tier"
        FRONT["opencti-front<br/>React 19.2.8 + Vite<br/>Relay GraphQL Client"]
        FRONT_PKG["package.json<br/>Deps: react@19.x, react-relay@21.x, vite@8.2"]
    end
    
    subgraph "Backend Tier"
        BACK["opencti-graphql<br/>Node.js + Express 5.2.1<br/>Apollo Server 5.5.1"]
        BACK_PKG["package.json<br/>Deps: express@5.2.1, @apollo/server@5.5.1, elasticsearch@8.19.2"]
        HTTP_PLATFORM["src/http/httpPlatform.js<br/>HTTP Server Setup"]
        HTTP_SERVER["src/http/httpServer.js<br/>Server Initialization"]
        CONF["src/config/conf.js<br/>Configuration Manager"]
        INIT["src/initialization.js<br/>Platform Init & Migration"]
    end
    
    subgraph "Worker Tier"
        WORKER["opencti-worker<br/>Python Worker<br/>RabbitMQ Consumer"]
        WORKER_REQ["src/requirements.txt<br/>Deps: pycti==7.260907.0, yara-python, pysigma"]
    end
    
    FRONT --> |"GraphQL over HTTP"| BACK
    BACK --> |"RabbitMQ messages"| WORKER
    WORKER --> |"GraphQL mutations"| BACK
    
    FRONT_PKG -.-> FRONT
    BACK_PKG -.-> BACK
    HTTP_PLATFORM -.-> BACK
    HTTP_SERVER -.-> BACK
    CONF -.-> BACK
    INIT -.-> BACK
    WORKER_REQ -.-> WORKER
```

**Sources:**

- [opencti-platform/opencti-front/package.json]()
- [opencti-platform/opencti-graphql/package.json]()
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:1-160]()
- [opencti-platform/opencti-graphql/src/initialization.js]()


### Frontend Tier: `opencti-front`

Implemented as a React single-page application (SPA), enhanced by:

- **Relay** for strongly-typed, declarative GraphQL data querying.
- **Vite** as the development and production build tool.
- **Material-UI** / Filigran Design System for UI components and theming.
- Various visualization libraries power interactive graphs and dashboards.

All client-server communication occurs via GraphQL over HTTP(S).

**Sources:**

- [opencti-platform/opencti-front/package.json]()


### Backend Tier: `opencti-graphql`

The backend is the core orchestrator implemented in Node.js using:

- **Express** as the HTTP server and middleware framework.
- **Apollo Server** to serve the GraphQL API [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-134]().
- Elasticsearch/OpenSearch as the main data store with flexible querying.
- Redis used for caching, pub/sub, streams, and distributed locks.
- RabbitMQ for asynchronous task messaging to/from the Python worker.
- MinIO (or S3 compatible storage) for artifact and file storage accessed via AWS SDK.

The backend serves REST endpoints, GraphQL API, and other services such as TAXII, rolling feeds, and SSE streams.

#### HTTP Server Initialization and Middleware Stack

`src/http/httpPlatform.js` manages the Express app setup:

- Trusted proxies configuration [opencti-platform/opencti-graphql/src/http/httpPlatform.js:127-130]().
- Security through Helmet with tailored headers for public assets and private routes [opencti-platform/opencti-graphql/src/http/httpPlatform.js:135-146]().
- Disabling crawler indexing via `robots.txt` and headers [opencti-platform/opencti-graphql/src/http/httpPlatform.js:148-154]().
- Response compression with content-type awareness.
- Rate limiting and request size protections.
- Passport.js for authentication middleware supporting strategies (local, SAML, LDAP, OAuth) [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-4]() [docs/docs/deployment/authentication.md]() [opencti-platform/opencti-graphql/config/default.json]() .
- SSE middleware serving live data streams [opencti-platform/opencti-graphql/src/http/httpPlatform.js:28-28]().
- Static assets serving from the front-end build output [opencti-platform/opencti-graphql/src/http/httpPlatform.js:60-60]().

```mermaid
graph LR
    EXPRESS["express() App"]
    TRUSTED_PROXY["Set trusted proxies"]
    HELMET_PUBLIC["helmet() public paths"]
    HELMET_DEFAULT["helmet() default paths"]
    COMPRESSION["compression()"]
    PASSPORT["passport authentication"]
    APOLLO["apolloServer - GraphQL API"]
    SSE["SSE Middleware"]
    TAXII["TAXII API (/taxii2)"]
    FEEDS["Rolling Feeds (/feeds)"]
    
    EXPRESS --> TRUSTED_PROXY
    TRUSTED_PROXY --> HELMET_PUBLIC
    TRUSTED_PROXY --> HELMET_DEFAULT
    HELMET_PUBLIC --> COMPRESSION
    HELMET_DEFAULT --> COMPRESSION
    COMPRESSION --> PASSPORT
    PASSPORT --> APOLLO
    PASSPORT --> SSE
    PASSPORT --> TAXII
    PASSPORT --> FEEDS
```

The backend also manages platform initialization on startup, including dependency checks and migration management.

**Sources:**

- [opencti-platform/opencti-graphql/package.json]()
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:1-160]()


### Worker Tier: `opencti-worker`

The worker is a Python process responsible for asynchronous background tasks such as ingestion, data enrichment, import/export operations, and external connector execution.

- Uses **RabbitMQ** as the message broker.
- Employs `pycti` Python SDK for interacting with the OpenCTI GraphQL API.
- Implements message consumption and processing with pika and advanced task management features.

**Sources:**

- [docs/docs/deployment/overview.md:19-25]()


---

## Infrastructure Dependencies

OpenCTI depends on four external infrastructure services, which must be configured and operational prior to startup.

### Overview of Infrastructure Components

```mermaid
graph TB
    subgraph "Data Storage Services"
        ES["Elasticsearch / OpenSearch<br/>Port 9200<br/>Primary Search & Data Store"]
        MINIO["MinIO / S3-compatible Storage<br/>Port 9000<br/>File Storage for Artifacts"]
    end
    
    subgraph "Messaging and Cache Services"
        REDIS["Redis<br/>Port 6379<br/>Caching, Pub/Sub, Streams, Locks"]
        RABBITMQ["RabbitMQ<br/>Port 5672<br/>Asynchronous Message Broker"]
    end
    
    OPENCTI_BACKEND["opencti-graphql Backend Service"]
    OPENCTI_WORKER["opencti-worker Worker Service"]
    
    OPENCTI_BACKEND -->|Search, CRUD| ES
    OPENCTI_BACKEND -->|Cache, Streams, Locks| REDIS
    OPENCTI_BACKEND -->|File Storage API| MINIO
    OPENCTI_BACKEND -->|Publish Tasks| RABBITMQ
    
    OPENCTI_WORKER -->|Consume Tasks| RABBITMQ
    OPENCTI_WORKER -->|GraphQL API Calls| OPENCTI_BACKEND
```

These dependencies are configured primarily through environment variables or JSON configuration (`default.json`) [opencti-platform/opencti-graphql/config/default.json]() [docs/docs/deployment/configuration.md]() [docs/docs/deployment/overview.md:44-55]() . Typical ports and protocols are:

- **Elasticsearch/OpenSearch**: HTTP API on port 9200.
- **MinIO/S3**: HTTP API on port 9000 (or AWS S3).
- **Redis**: TCP port 6379 for caching and Redis Streams.
- **RabbitMQ**: AMQP 0-9-1 protocol on TCP port 5672 for queueing.

The backend and workers communicate through the RabbitMQ message queues and GraphQL API. Redis streams and locks coordinate distributed operations and cache coherency.

**Sources:**

- [docs/docs/deployment/overview.md:44-55]()
- [opencti-platform/opencti-graphql/config/default.json]()


---

## Platform Initialization Lifecycle and Migration Framework

Platform initialization logic coordinates dependency health verification, schema setup, version validation, and database migrations.

### Initialization Flow Overview

```mermaid
flowchart TD
    Start([Start platformInit])
    AcquireLock["Acquire distributed lock\n'platform_init_lock'"]
    CheckPlatform["Check if existing platform"]
    NewPlatform{"No existing migration status?"}
    InitResources["Initialize resources & Schema"]
    ApplyMigrations["Apply pending migrations\nvia applyMigration()"]
    Done([Platform initialization done!])

    Start --> AcquireLock --> CheckPlatform --> NewPlatform
    NewPlatform -- Yes --> InitResources --> Done
    NewPlatform -- No --> ApplyMigrations --> Done
```

### Technical Details & Migration Framework

- **Distributed Locking:** Uses Redis locks to prevent race conditions during cluster startup.
- **Dependency Health Checks:** Validates active connectivity to Elasticsearch, Redis, RabbitMQ, and MinIO based on interval checks configured via `app:health_monitoring:dependency_check_interval` [docs/docs/deployment/configuration.md:50-52]() [opencti-platform/opencti-graphql/config/default.json:90-93]().
- **Migration Engine (`src/database/migration.js`):**
  - Uses `MigrationSet` and database-stored reference entities (`ENTITY_TYPE_MIGRATION_STATUS`, `ENTITY_TYPE_MIGRATION_REFERENCE`, `RELATION_MIGRATES`) to track completed schema changes [opencti-platform/opencti-graphql/src/database/migration.js:42-92]().
  - `applyMigration(context)` scans available webpack-compiled migrations, compares timestamps against `state.lastRun`, and executes missing `up` routines sequentially [opencti-platform/opencti-graphql/src/database/migration.js:94-149]().
  - Updates the platform version attribute upon completion [opencti-platform/opencti-graphql/src/database/migration.js:143-148]().

**Sources:**

- [opencti-platform/opencti-graphql/src/database/migration.js:1-149]()
- [opencti-platform/opencti-graphql/config/default.json:90-93]()


---

## Summary Table of Platform Manager Services

OpenCTI runs background manager loops inside the backend service for continuous asynchronous tasks (such as history recording, rule inference evaluation, usage metrics reporting, etc.), coordinated via distributed locks.

| Manager Name       | Config Key          | Lock Key                 | Responsibilities                                  |
|--------------------|---------------------|--------------------------|--------------------------------------------------|
| Rule Manager       | `rule_engine`       | `rule_engine_lock`       | Executes inference and automated enrichment rules [opencti-platform/opencti-graphql/config/default.json:241-244]() |
| History Manager    | `history_manager`   | `history_manager_lock`   | Tracks audit and historical activity data [opencti-platform/opencti-graphql/config/default.json:245-249]() |

**Sources:**

- [opencti-platform/opencti-graphql/config/default.json:241-249]()


---

## Configuration and Environment Variable Management

OpenCTI utilizes `nconf` for hierarchical configuration [opencti-platform/opencti-graphql/src/config/conf.js:1-110]() with the following precedence:

1. **Environment Variables:** Double underscores (`__`) map to nested config paths (e.g., `APP__PORT=4000` sets `app.port`) [docs/docs/deployment/configuration.md:7-28]() [opencti-platform/opencti-graphql/src/config/conf.js:76-78]().
2. **Command Line Arguments:** `-e` (environment) and `-c` (configuration file override) [opencti-platform/opencti-graphql/src/config/conf.js:85-94]().
3. **Environment JSON Files:** e.g., `production.json`, `development.json` [opencti-platform/opencti-graphql/src/config/conf.js:100-122]().
4. **Default Configuration:** `default.json` [opencti-platform/opencti-graphql/src/config/conf.js:121-121]().

**Sources:**

- [opencti-platform/opencti-graphql/src/config/conf.js:1-122]()
- [docs/docs/deployment/configuration.md:1-29]()


---

## System-to-Code Entity Mappings

### 1. Platform Infrastructure Components to Code Entities

```mermaid
graph LR
    "SystemFrontend[Frontend SPA: opencti-front]" --> "FrontPackage[opencti-front/package.json]"
    "SystemBackend[Backend API: opencti-graphql]" --> "BackPackage[opencti-graphql/package.json]"
    "SystemHttpServer[HTTP Platform Server]" --> "HttpPlatformFile[src/http/httpPlatform.js]"
    "SystemMigration[Migration Framework]" --> "MigrationFile[src/database/migration.js]"
    "SystemConfig[Configuration Manager]" --> "ConfFile[src/config/conf.js]"
```

**Sources:**

- [opencti-platform/opencti-front/package.json]()
- [opencti-platform/opencti-graphql/package.json]()
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:1-160]()
- [opencti-platform/opencti-graphql/src/database/migration.js:1-149]()
- [opencti-platform/opencti-graphql/src/config/conf.js:1-122]()

### 2. Initialization and Migration Lifecycle to Code Entities

```mermaid
graph LR
    "LifecycleMigration[Migration Execution]" --> "applyMigrationFn[src/database/migration.js#94]"
    "LifecycleMigration" --> "retrieveMigrationsFn[src/database/migration.js#23]"
    "LifecycleMigration" --> "migrationStorageObj[src/database/migration.js#42]"
    "ConfigResolution[Configuration Parsing]" --> "confEnvMap[src/config/conf.js#76]"
    "ConfigResolution" --> "booleanConfFn[src/config/conf.js#67]"
```

**Sources:**

- [opencti-platform/opencti-graphql/src/database/migration.js:23-94]()
- [opencti-platform/opencti-graphql/src/config/conf.js:67-78]()

---

**End of page.**

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/config.json](.devcontainer/config.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install.dependencies.sh](.devcontainer/install.dependencies.sh)
- [client-python/docs/conf.py](client-python/docs/conf.py)
- [client-python/examples/upload_artifacts.py](client-python/examples/upload_artifacts.py)
- [client-python/pycti/api/opencti_api_client.py](client-python/pycti/api/opencti_api_client.py)
- [client-python/pycti/api/opencti_api_connector.py](client-python/pycti/api/opencti_api_connector.py)
- [client-python/pycti/entities/opencti_settings.py](client-python/pycti/entities/opencti_settings.py)
- [client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py](client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py)
- [client-python/pycti/utils/constants.py](client-python/pycti/utils/constants.py)
- [client-python/pycti/utils/opencti_stix2_utils.py](client-python/pycti/utils/opencti_stix2_utils.py)
- [client-python/requirements.txt](client-python/requirements.txt)
- [client-python/setup.cfg](client-python/setup.cfg)
- [client-python/test-requirements.txt](client-python/test-requirements.txt)
- [client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py](client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py)
- [client-python/tests/01-unit/entity/__init__.py](client-python/tests/01-unit/entity/__init__.py)
- [client-python/tests/01-unit/entity/test_add_file_mime_type.py](client-python/tests/01-unit/entity/test_add_file_mime_type.py)
- [client-python/tests/01-unit/utils/test_created_by_ref_omission.py](client-python/tests/01-unit/utils/test_created_by_ref_omission.py)
- [client-python/tests/02-integration/entities/test_user.py](client-python/tests/02-integration/entities/test_user.py)
- [client-python/tests/cases/entities.py](client-python/tests/cases/entities.py)
- [docs/docs/deployment/advanced/map.md](docs/docs/deployment/advanced/map.md)
- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/reference/fips.md](docs/docs/reference/fips.md)
- [opencti-platform/Dockerfile](opencti-platform/Dockerfile)
- [opencti-platform/Dockerfile_fips](opencti-platform/Dockerfile_fips)
- [opencti-platform/Dockerfile_ubi9](opencti-platform/Dockerfile_ubi9)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)
- [opencti-platform/project.json](opencti-platform/project.json)
- [opencti-worker/Dockerfile](opencti-worker/Dockerfile)
- [opencti-worker/Dockerfile_fips](opencti-worker/Dockerfile_fips)
- [opencti-worker/Dockerfile_ubi9](opencti-worker/Dockerfile_ubi9)

</details>



## Purpose and Scope

This document covers the installation, configuration, and deployment processes for the OpenCTI platform and its associated worker components. It details container build architectures (including FIPS-compliant variants), configuration hierarchy (`opencti-graphql/config/default.json` and `opencti-graphql/src/config/conf.js`), environment variable conventions, CI/CD pipelines (`.circleci/config.yml`), and production deployment options such as Docker Compose, manual installation, and Kubernetes.

For underlying architectural components and system dependencies, see [System Architecture and Components](#1.1). For local development workflow and monorepo structure, see [Development and CI/CD](#1.3).

---

## Infrastructure Dependencies

OpenCTI requires several backing services to be operational before starting platform containers:

| Service | Purpose | Default Port(s) | Recommended Version |
| :--- | :--- | :--- | :--- |
| **Redis** | Cache, event streams, session storage, distributed locks | `6379` | `8.6.4` |
| **Elasticsearch / OpenSearch** | Primary database and search engine | `9200` (ES) / `9201` (OS) | Elasticsearch `8.19.20` / OpenSearch `3.7.0` |
| **MinIO** | Object storage for binary attachments and reports | `9000`, `9001` | `RELEASE.2025-06-13T11-33-47Z` |
| **RabbitMQ** | Message broker for asynchronous worker queue processing | `5672` (AMQP), `15672` (Management) | `4.3.5-management` |

Sources: [docs/docs/deployment/configuration.md:1-59]()

---

## Container Build Architecture

OpenCTI uses multi-stage Docker builds to compile the TypeScript backend and React frontend while keeping runtime production images lightweight.

### Multi-stage Build Pipeline

```mermaid
graph TB
    subgraph "Docker Build Environment"
      base["base [node:22-alpine]"] --> builder_back["builder-back [opencti-graphql/]"]
      base --> builder_front["builder-front [opencti-front/]"]
      builder_back --> app["app [build/back.mjs]"]
      builder_front --> app
    end
    subgraph "Python Worker"
      worker_base["python:3.12-alpine"] --> worker_app["opencti-worker/ [worker.py]"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Build Stages and Implementation

- **`builder-back`**: Compiles the GraphQL backend using `yarn build:prod` within `opencti-graphql/` [opencti-platform/Dockerfile:28-44]().
- **`builder-front`**: Compiles the React frontend using Vite and bundles static outputs [opencti-platform/Dockerfile:50-62]().
- **`app`**: The final production image copies compiled artifacts (`build/`, `config/`, `static/`), installs runtime Python requirements, and sets entrypoint [opencti-platform/Dockerfile:68-111](). It configures memory boundaries via `NODE_OPTIONS="--max_old_space_size=12288"` [opencti-platform/Dockerfile:97]() and uses `tini` as the init process [opencti-platform/Dockerfile:110]().
- **`Dockerfile_fips`**: Provides a FIPS-compliant cryptographic build variant utilizing specialized base images (`filigran/alpine-python-nodejs-fips`) [opencti-platform/Dockerfile_fips:1-111]().

Sources: [opencti-platform/Dockerfile:1-111](), [opencti-worker/Dockerfile:1-17](), [opencti-platform/Dockerfile_fips:1-111]()

---

## Configuration Management

Configuration parameters are managed hierarchically via `opencti-graphql/config/default.json` and overridden by environment variables parsed in `opencti-graphql/src/config/conf.js` [opencti-platform/opencti-graphql/src/config/conf.js:76-78]().

### Environment Variable Mapping Rules

Nested JSON keys are mapped to environment variables using a double-underscore (`__`) delimiter.

```mermaid
graph LR
    jsonConfig["default.json <br/> app:port"] --> confJs["conf.js <br/> nconf.env()"]
    envVar["Environment Variable <br/> APP__PORT=4000"] --> confJs
    confJs --> runtime["Runtime Platform Execution"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For example, configuration parameters map as follows:

| Configuration Path | Environment Variable | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `app:port` | `APP__PORT` | `4000` | HTTP listening port for the GraphQL API server [opencti-platform/opencti-graphql/config/default.json:3-3]() |
| `app:base_url` | `APP__BASE_URL` | `http://localhost:4000/` | Publicly accessible base URL of the platform [opencti-platform/opencti-graphql/config/default.json:5-5]() |
| `app:admin:email` | `APP__ADMIN__EMAIL` | `admin@opencti.io` | Default administrative account email [opencti-platform/opencti-graphql/config/default.json:134-134]() |
| `app:admin:password` | `APP__ADMIN__PASSWORD` | `ChangeMe` | Default administrative account password [opencti-platform/opencti-graphql/config/default.json:135-135]() |
| `app:admin:token` | `APP__ADMIN__TOKEN` | `ChangeMe` | Default administrative API authentication token [opencti-platform/opencti-graphql/config/default.json:136-136]() |

Sources: [opencti-platform/opencti-graphql/config/default.json:1-156](), [opencti-platform/opencti-graphql/src/config/conf.js:76-122](), [docs/docs/deployment/configuration.md:1-59]()

---

## CI/CD Pipeline

OpenCTI utilizes CircleCI for continuous integration and automated builds, ensuring version parity between the core platform and the Python SDK (`pycti`).

```mermaid
graph TB
    subgraph "CircleCI Pipeline"
      build_pycti["build_pycti <br/> client-python/"] --> deploy_pycti["deploy_pycti <br/> PyPI Publishing"]
      build_frontend["build_frontend <br/> opencti-front/"] --> build_platform["build_platform <br/> opencti-graphql/"]
      build_platform_musl["build_platform_musl <br/> Alpine/Musl Variant"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

### Pipeline Jobs

- **`build_pycti`**: Validates package versions against Git tags, builds distribution files using python's `build` module, and persists packages to workspace volumes [.circleci/config.yml:7-49]().
- **`build_frontend`**: Installs React dependencies with `yarn install` and builds static artifacts [.circleci/config.yml:77-92]().
- **`build_platform`**: Installs GraphQL server packages, resolves native dependencies via `node-gyp`, and executes `yarn build:prod` with embedded version tags [.circleci/config.yml:116-135]().
- **`build_platform_musl`**: Compiles platform images targeted at Alpine Linux environments requiring `musl-dev` [.circleci/config.yml:142-167]().

Sources: [.circleci/config.yml:1-194]()

---

## Deployment Options

### Docker Deployment
1. Deploy required backing services (Redis, Elasticsearch, MinIO, RabbitMQ) via Docker Compose.
2. Configure environment variables in a `.env` file referencing required tokens and database connections.
3. Start the main platform container image (`opencti/platform`) exposing port `4000`.

### Manual Installation
1. Ensure runtime dependencies (Node.js 22+, Python 3.12+) are installed.
2. Initialize configuration files or pass required environment variables.
3. Start the GraphQL backend server entry point:
   ```bash
   node build/back.mjs
   ```
4. Start asynchronous worker instances:
   ```bash
   python3 worker.py
   ```

### Kubernetes Deployment
Production deployments on Kubernetes clusters use official Helm charts provided by Filigran to orchestrate stateful database services alongside stateless API server replicas and worker daemon sets.

Sources: [opencti-platform/Dockerfile:110-111](), [opencti-worker/Dockerfile:16-17](), [docs/docs/deployment/configuration.md:1-59]()

---

## Production Tuning Recommendations

- **Operating System Memory Maps**: Host systems running Elasticsearch or OpenSearch must increase the maximum memory map count to prevent cluster instability:
  ```bash
  sudo sysctl -w vm.max_map_count=262144
  ```
- **Node.js Heap Allocation**: Ensure memory limits are scaled appropriately for high-throughput environments by adjusting `--max_old_space_size` environment parameters [opencti-platform/Dockerfile:97]().
- **Keep-Alive Timeouts**: Configure load balancer idle timeouts to be shorter than `app:keep_alive_timeout` (`65000` ms default) to prevent HTTP 502 gateway errors on reused socket connections [opencti-platform/opencti-graphql/config/default.json:95-95]().

Sources: [opencti-platform/opencti-graphql/config/default.json:1-156](), [opencti-platform/Dockerfile:1-111]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/docker-build-builder/action.yml](.github/actions/docker-build-builder/action.yml)
- [.github/actions/docker-build-platform/action.yml](.github/actions/docker-build-platform/action.yml)
- [.github/actions/docker-build-worker/action.yml](.github/actions/docker-build-worker/action.yml)
- [.github/actions/generate-sbom/action.yml](.github/actions/generate-sbom/action.yml)
- [.github/codeql-config.yml](.github/codeql-config.yml)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend.instructions.md](.github/instructions/backend.instructions.md)
- [.github/instructions/backend/patterns/logging-levels.md](.github/instructions/backend/patterns/logging-levels.md)
- [.github/instructions/code-review.instructions.md](.github/instructions/code-review.instructions.md)
- [.github/skills/create-workflow/SKILL.md](.github/skills/create-workflow/SKILL.md)
- [.github/workflows/cd-build-rolling-images-on-merge.yml](.github/workflows/cd-build-rolling-images-on-merge.yml)
- [.github/workflows/cd-check-images-on-pr.yml](.github/workflows/cd-check-images-on-pr.yml)
- [.github/workflows/ci-check-migrations-timestamps.yml](.github/workflows/ci-check-migrations-timestamps.yml)
- [.github/workflows/ci-docker-build.yml](.github/workflows/ci-docker-build.yml)
- [.github/workflows/ci-license-check.yml](.github/workflows/ci-license-check.yml)
- [.github/workflows/ci-main.yml](.github/workflows/ci-main.yml)
- [.github/workflows/ci-test-backend.yml](.github/workflows/ci-test-backend.yml)
- [.github/workflows/ci-test-client-python.yml](.github/workflows/ci-test-client-python.yml)
- [.github/workflows/ci-test-frontend-quality.yml](.github/workflows/ci-test-frontend-quality.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/test-feature-branch.yml](.github/workflows/test-feature-branch.yml)
- [.gitignore](.gitignore)
- [.yarnrc.yml](.yarnrc.yml)
- [client-python/project.json](client-python/project.json)
- [client-python/pycti/api/opencti_api_work.py](client-python/pycti/api/opencti_api_work.py)
- [docs/docs/deployment/advanced/clustering.md](docs/docs/deployment/advanced/clustering.md)
- [docs/docs/development/connectors.md](docs/docs/development/connectors.md)
- [docs/docs/development/platform.md](docs/docs/development/platform.md)
- [docs/docs/development/python.md](docs/docs/development/python.md)
- [docs/docs/usage/assets/suggested-mapping.png](docs/docs/usage/assets/suggested-mapping.png)
- [nx.json](nx.json)
- [opencti-platform/.yarnrc.yml](opencti-platform/.yarnrc.yml)
- [opencti-platform/opencti-dev/README.md](opencti-platform/opencti-dev/README.md)
- [opencti-platform/opencti-dev/docker-compose.yml](opencti-platform/opencti-dev/docker-compose.yml)
- [opencti-platform/opencti-front/project.json](opencti-platform/opencti-front/project.json)
- [opencti-platform/opencti-front/vite.config.ts](opencti-platform/opencti-front/vite.config.ts)
- [opencti-platform/opencti-graphql/project.json](opencti-platform/opencti-graphql/project.json)
- [opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts](opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts](opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts](opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts](opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js)
- [opencti-worker/project.json](opencti-worker/project.json)
- [scripts/ci/docker-compose.yml](scripts/ci/docker-compose.yml)
- [scripts/with_python_virtual_env.mjs](scripts/with_python_virtual_env.mjs)

</details>



## Purpose and Scope

This document details the development environment setup, build and packaging processes, and continuous integration/continuous deployment (CI/CD) pipelines for OpenCTI. It covers local development using Docker and dev containers, profiles for Docker Compose orchestration, various Docker image variants (standard, FIPS, MUSL, UBI9), build automation workflows in CircleCI and GitHub Actions, as well as the Nx monorepo structure that organizes code and tooling. This technical overview aims at developers and DevOps engineers seeking to understand or contribute to OpenCTI’s development lifecycle and delivery automation.

For context on installation and system components, see [Installation and Deployment (1.2)](1.2) and [System Architecture and Components (1.1)](1.1).

Sources: [docs/docs/development/platform.md:1-10](), [.github/workflows/ci-main.yml:1-16]()

---

## CI/CD Pipeline Overview

OpenCTI utilizes a hybrid CI/CD pipeline strategy that integrates core release automation with GitHub Actions workflows such as testing feature branches, Python client testing, and security scans.

### Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph "SourceControlTriggers"
        TAG["GitTag<br/>(versiontags)"]
        MASTER["MasterBranch"]
        RELEASE["ReleaseBranch<br/>(release/*)"]
        FEATURE["FeatureBranch"]
    end
    
    subgraph "GitHubActionsPipeline"
        GHA_MAIN[".github/workflows/ci-main.yml"]
        GHA_PYCTI[".github/workflows/ci-test-client-python.yml"]
        GHA_CODEQL[".github/workflows/codeql-analysis.yml"]
        GHA_FEATURE[".github/workflows/test-feature-branch.yml"]
        GHA_BUILD[".github/workflows/ci-docker-build.yml"]
    end
    
    subgraph "ArtifactOutputs"
        DOCKERHUB["DockerHub<br/>filigran/platform"]
        GHCR["GitHubContainerRegistry"]
        AWX["AWX/Ansible<br/>StagingEnvironments"]
        PYPI["PyPI<br/>pyctipackage"]
    end
    
    TAG --> GHA_MAIN
    MASTER --> GHA_MAIN
    RELEASE --> GHA_MAIN
    
    GHA_MAIN --> GHA_BUILD
    GHA_BUILD --> DOCKERHUB
    GHA_BUILD --> GHCR
    
    FEATURE --> GHA_FEATURE
    GHA_FEATURE --> AWX
    
    TAG --> GHA_PYCTI
    GHA_PYCTI --> PYPI
```

The pipeline begins with source triggers (tags, branches). GitHub Actions orchestrates builds, test suites, and Docker image generation for platform variants using workflows like [.github/workflows/ci-main.yml:1-91]() and [.github/workflows/ci-docker-build.yml:1-173](). Feature branches deploy to staging via AWX using [.github/workflows/test-feature-branch.yml:1-65](), while Python client tests execute via [.github/workflows/ci-test-client-python.yml:1-155]().

Sources: [.github/workflows/ci-main.yml:1-91](), [.github/workflows/ci-docker-build.yml:1-173](), [.github/workflows/test-feature-branch.yml:1-65](), [.github/workflows/ci-test-client-python.yml:1-155]()

---

## Build Variants and Dependency Injection

OpenCTI produces multiple Docker images tailored for different deployment environments and compliance requirements.

### Build Variants Matrix

| Variant         | Base Image             | Python Client Usage                | Multi-Arch Support        | Use Case                      |
|-----------------|-----------------------|----------------------------------|--------------------------|-------------------------------|
| **Standard**    | `node:22-alpine`       | Stable PyPI version (`pycti`)     | Yes (amd64, arm64)       | Most production environments   |
| **Rolling**     | `node:22-alpine`       | Pycti from GitHub `master` branch | Yes (amd64, arm64)       | Bleeding-edge feature testing  |
| **Musl**        | `node:22-alpine` (Alpine musl variant) | Stable PyPI version               | Yes (amd64, arm64)       | Small Alpine container size    |
| **FIPS**        | `filigran/alpine-python-nodejs-fips` | Stable PyPI version               | No (amd64 only)          | Compliance with FIPS requirements |
| **UBI9**        | Red Hat UBI9 base       | Stable PyPI version               | TBD                      | Enterprise/RedHat environments |

### Python Client Injection Mechanism

Depending on the build variant, the `pycti` Python client library dependency inside `requirements.txt` is dynamically adjusted during the build using git references, as implemented in workflow steps [.github/workflows/ci-test-backend.yml:38-43]() and [.github/workflows/ci-docker-build.yml:53-58](). For local or branch-specific integration tests, `sed` updates the requirement pointer:

```bash
sed 's|^pycti==.*$|pycti @ git+https://github.com/OpenCTI-Platform/opencti@'"$CHECKOUT_REF"'#subdirectory=client-python|' ./opencti-platform/opencti-graphql/src/python/requirements.txt
```

Sources: [.github/workflows/ci-test-backend.yml:38-43](), [.github/workflows/ci-docker-build.yml:53-58]()

---

## Frontend Build Process

The frontend React application is configured via Vite in [opencti-platform/opencti-front/vite.config.ts:1-182]() and built once per pipeline run.

### Frontend Vite Configuration Highlights
- **Base Path Resolution:** Handled dynamically via `APP__BASE_PATH` environment variables [opencti-platform/opencti-front/vite.config.ts:51-54]().
- **Backend Proxies:** Routes `/graphql`, `/stream`, `/storage`, `/taxii2`, and `/auth` to the backend server during development [opencti-platform/opencti-front/vite.config.ts:166-179]().
- **Relay Schema Watcher:** Integrates a compiler watcher on `./src/schema/relay.schema.graphql` to trigger reloads on schema alterations [opencti-platform/opencti-front/vite.config.ts:90-144]().

Sources: [opencti-platform/opencti-front/vite.config.ts:1-182]()

---

## Development Environment Setup

OpenCTI provides Docker Compose profiles and dev container support to facilitate local development with customizable infrastructure stacks.

### Docker Compose Profiles

The development Docker Compose setup in [opencti-platform/opencti-dev/docker-compose.yml:1-218]() uses multiple profiles to enable optional components:

| Profile     | Purpose                                     |
|-------------|---------------------------------------------|
| `default`   | Core backend infrastructure: Redis, Elasticsearch, MinIO, RabbitMQ, MailDev. [opencti-platform/opencti-dev/docker-compose.yml:1-54]() |
| `opensearch`| Replaces Elasticsearch with OpenSearch for testing. [opencti-platform/opencti-dev/docker-compose.yml:62-96]() |
| `telemetry` | Adds telemetry components: Pyroscope, Jaeger, Prometheus, Grafana. [opencti-platform/opencti-dev/docker-compose.yml:125-176]() |
| `keycloak`  | Identity provider for testing Keycloak-based authentication. [opencti-platform/opencti-dev/docker-compose.yml:180-195]() |
| `mokapi`    | Mock services (LDAP, CyberArk) for simplified local testing. [opencti-platform/opencti-dev/docker-compose.yml:196-207]() |

### Local Development Workflow
As documented in [docs/docs/development/platform.md:75-140](), setting up local development involves:
1. Initializing Python virtual environments in `opencti-platform/opencti-graphql`:
   ```bash
   python3 -m venv .venv --prompt "graphql"
   source .venv/bin/activate
   pip install --upgrade pip wheel setuptools
   yarn install
   yarn install:python
   ```
2. Starting backend dependencies via Docker Compose:
   ```bash
   cd opencti-platform/opencti-dev
   docker compose up -d
   ```
3. Starting the GraphQL API backend:
   ```bash
   cd opencti-platform/opencti-graphql
   yarn start
   ```
4. Starting the React frontend:
   ```bash
   cd opencti-platform/opencti-front
   yarn start
   ```

Sources: [opencti-platform/opencti-dev/docker-compose.yml:1-218](), [docs/docs/development/platform.md:75-140]()

---

## Nx Monorepo Structure

OpenCTI uses the Nx monorepo system to manage code organization, dependency graphs, and tooling integration across packages.

### Nx Layout Overview

```mermaid
graph LR
    Root["NxWorkspaceRoot<br/>(nx.json)"]
    ClientPython["client-python<br/>(client-python/project.json)"]
    OpenCTIFront["opencti-front<br/>(opencti-platform/opencti-front/project.json)"]
    OpenCTIGraphQL["opencti-graphql<br/>(opencti-platform/opencti-graphql/project.json)"]
    OpenCTIWorker["opencti-worker<br/>(opencti-worker/project.json)"]

    Root --> ClientPython
    Root --> OpenCTIFront
    Root --> OpenCTIGraphQL
    Root --> OpenCTIWorker
```

Each subsystem is registered as an Nx project with its own `project.json` file at its root, enabling orchestrated caching and task dependency resolution.

Sources: [client-python/project.json](), [opencti-platform/opencti-front/project.json](), [opencti-platform/opencti-graphql/project.json](), [opencti-worker/project.json](), [nx.json]()

---

## Summary Diagram Bridging Terminology to Code Entities

```mermaid
graph TB
    TermFrontend["UserTerm: Frontend UI"] --> CodeFront["CodeEntity: opencti-platform/opencti-front<br/>(Vite, React, Relay)"]
    TermBackend["UserTerm: GraphQL Backend"] --> CodeBack["CodeEntity: opencti-platform/opencti-graphql<br/>(Node.js, Express, Apollo)"]
    TermWorker["UserTerm: Async Worker"] --> CodeWorker["CodeEntity: opencti-worker<br/>(Python consumer, pika)"]
    TermSDK["UserTerm: Python Client SDK"] --> CodeSDK["CodeEntity: client-python/pycti<br/>(OpenCTIApiClient)"]
    TermInfra["UserTerm: Local Dev Stack"] --> CodeInfra["CodeEntity: opencti-platform/opencti-dev/docker-compose.yml"]
    TermCI["UserTerm: CI Workflows"] --> CodeCI["CodeEntity: .github/workflows/ci-main.yml"]

    CodeFront --> opencti-platform/opencti-front/vite.config.ts
    CodeBack --> opencti-platform/opencti-graphql/src
    CodeWorker --> opencti-worker/src
    CodeSDK --> client-python/pycti
    CodeInfra --> opencti-platform/opencti-dev/docker-compose.yml
    CodeCI --> .github/workflows/ci-main.yml
```

Sources: [opencti-platform/opencti-front/vite.config.ts:1-182](), [opencti-platform/opencti-dev/docker-compose.yml:1-218](), [.github/workflows/ci-main.yml:1-91]()

---

# References and Sources

- [opencti-platform/opencti-dev/docker-compose.yml:1-218]()
- [scripts/ci/docker-compose.yml:1-168]()
- [.github/workflows/codeql-analysis.yml:1-49]()
- [.github/workflows/ci-test-client-python.yml:1-155]()
- [.github/workflows/test-feature-branch.yml:1-65]()
- [.github/workflows/ci-test-backend.yml:1-145]()
- [.github/workflows/ci-docker-build.yml:1-173]()
- [.github/workflows/ci-main.yml:1-91]()
- [docs/docs/development/platform.md:1-190]()
- [opencti-platform/opencti-front/vite.config.ts:1-182]()
- [client-python/project.json]()
- [opencti-platform/opencti-front/project.json]()
- [opencti-platform/opencti-graphql/project.json]()
- [opencti-worker/project.json]()
- [nx.json]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/playwright.config.ts](opencti-platform/opencti-front/playwright.config.ts)
- [opencti-platform/opencti-front/setup-vitest.ts](opencti-platform/opencti-front/setup-vitest.ts)
- [opencti-platform/opencti-front/src/private/components/analyses/security_coverages/GoToOpenAEVDrawer.tsx](opencti-platform/opencti-front/src/private/components/analyses/security_coverages/GoToOpenAEVDrawer.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/security_coverages/SecurityCoverageInformation.test.tsx](opencti-platform/opencti-front/src/private/components/analyses/security_coverages/SecurityCoverageInformation.test.tsx)
- [opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/useBuildAttributesOutcome.test.ts](opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/useBuildAttributesOutcome.test.ts)
- [opencti-platform/opencti-front/tests_e2e/backgroundTask/_backgroundTask.spec.ts](opencti-platform/opencti-front/tests_e2e/backgroundTask/_backgroundTask.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/backgroundTask/backgroudTaskSteps.ts](opencti-platform/opencti-front/tests_e2e/backgroundTask/backgroudTaskSteps.ts)
- [opencti-platform/opencti-front/tests_e2e/backgroundTask/backgroundTask.spec.ts](opencti-platform/opencti-front/tests_e2e/backgroundTask/backgroundTask.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/dashboard/dashboardRestriction.spec.ts](opencti-platform/opencti-front/tests_e2e/dashboard/dashboardRestriction.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/README.md](opencti-platform/opencti-front/tests_e2e/dataForTesting/README.md)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/graphql.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/graphql.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/group.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/group.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/init.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/init.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/role.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/role.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/user.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/user.data.ts)
- [opencti-platform/opencti-front/tests_e2e/filters/addFilter.spec.ts](opencti-platform/opencti-front/tests_e2e/filters/addFilter.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/incidentResponse/incidentResponse.spec.ts](opencti-platform/opencti-front/tests_e2e/incidentResponse/incidentResponse.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/model/filters.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/filters.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/menu/topMenuProfile.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/menu/topMenuProfile.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/report.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/report.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/reportDetails.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/reportDetails.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/taskPopup.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/taskPopup.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/pir/pir.spec.ts](opencti-platform/opencti-front/tests_e2e/pir/pir.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/report/report.spec.ts](opencti-platform/opencti-front/tests_e2e/report/report.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/settings/forcePasswordChange.spec.ts](opencti-platform/opencti-front/tests_e2e/settings/forcePasswordChange.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/utils.ts](opencti-platform/opencti-front/tests_e2e/utils.ts)
- [opencti-platform/opencti-front/tsconfig.front.json](opencti-platform/opencti-front/tsconfig.front.json)
- [opencti-platform/opencti-front/tsconfig.json](opencti-platform/opencti-front/tsconfig.json)
- [opencti-platform/opencti-front/tsconfig.tool.json](opencti-platform/opencti-front/tsconfig.tool.json)
- [opencti-platform/opencti-front/vitest.d.ts](opencti-platform/opencti-front/vitest.d.ts)
- [opencti-platform/opencti-graphql/config/test.json](opencti-platform/opencti-graphql/config/test.json)
- [opencti-platform/opencti-graphql/src/database/data-changes.ts](opencti-platform/opencti-graphql/src/database/data-changes.ts)
- [opencti-platform/opencti-graphql/src/modules/securityCoverage/securityCoverage-domain.ts](opencti-platform/opencti-graphql/src/modules/securityCoverage/securityCoverage-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/securityCoverage/securityCoverageResult/securityCoverageResult-utils.ts](opencti-platform/opencti-graphql/src/modules/securityCoverage/securityCoverageResult/securityCoverageResult-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-publicSharingHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-publicSharingHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-restrictedMembers.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-restrictedMembers.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-rights.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-rights.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/generate-message-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/generate-message-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/taskManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/taskManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-exposure-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-exposure-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-registry-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-registry-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/parser/json-mapper-indicators.ts](opencti-platform/opencti-graphql/tests/01-unit/parser/json-mapper-indicators.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/securityCoverage/securityCoverage-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/securityCoverage/securityCoverage-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/audit-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/audit-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/connector-composer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/connector-composer-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/draft-organization-sharing-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/draft-organization-sharing-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/history-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/history-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/log-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/log-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/organization-sharing-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/organization-sharing-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/support-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/support-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/04-manager/fileIndexManager-test.ts](opencti-platform/opencti-graphql/tests/03-integration/04-manager/fileIndexManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/04-manager/indicatorDecayManager-test.ts](opencti-platform/opencti-graphql/tests/03-integration/04-manager/indicatorDecayManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/04-manager/telemetryManager-test.ts](opencti-platform/opencti-graphql/tests/03-integration/04-manager/telemetryManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/customView/customView-resolvers-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/customView/customView-resolvers-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-restrictedMembers-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-restrictedMembers-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-rightsHandler-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-rightsHandler-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-scalarHandler-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-scalarHandler-test.ts)
- [opencti-platform/opencti-graphql/tests/data/data-test-stix-e2e.json](opencti-platform/opencti-graphql/tests/data/data-test-stix-e2e.json)
- [opencti-platform/opencti-graphql/tests/utils/rule-utils.js](opencti-platform/opencti-graphql/tests/utils/rule-utils.js)
- [opencti-platform/opencti-graphql/tests/utils/syncCountHelper.ts](opencti-platform/opencti-graphql/tests/utils/syncCountHelper.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQueryHelper.ts](opencti-platform/opencti-graphql/tests/utils/testQueryHelper.ts)
- [opencti-platform/opencti-graphql/tsconfig.back.json](opencti-platform/opencti-graphql/tsconfig.back.json)
- [opencti-platform/opencti-graphql/tsconfig.json](opencti-platform/opencti-graphql/tsconfig.json)

</details>



This page documents the comprehensive testing strategy of the OpenCTI Platform, covering backend unit and integration tests using Vitest, frontend component tests, Playwright end-to-end tests leveraging page models, and the Python client library (`pycti`) test suites. It articulates the testing pyramid's structure designed to ensure code quality, system reliability, and functional correctness across all platform components.

---

## Overview

The OpenCTI platform employs a **testing pyramid** approach balancing:

- **Unit and integration tests** at the backend (Vitest), verifying service logic, database interactions, resolver behavior, rule engines, and telemetry collectors.
- **Component tests** for frontend UI components utilizing React Testing Library and Vitest.
- **End-to-end (E2E) tests**, powered by Playwright, mimicking full user workflows via page models and multi-user fixtures.
- **Python client library (`pycti`) test suites**, ensuring correctness of connector helpers, API client requests, and bundle processing.

---

## 1. Backend Testing — Unit and Integration Tests (Vitest)

### Purpose

Backend tests validate:
- Business domain logic correctness and data sanitization.
- GraphQL resolvers and schema behavior using lightweight Apollo Server shunts (`[opencti-graphql/tests/utils/testQueryHelper.ts:24-41]()`).
- Database queries and updates using middleware abstractions.
- Rule engine inferences (`[opencti-graphql/tests/utils/rule-utils.js:46-89]()`) and manager services like telemetry metrics collection (`[opencti-graphql/tests/03-integration/04-manager/telemetryManager-test.ts:43-134]()`).
- Expected event distribution counts during synchronization workflows (`[opencti-graphql/tests/utils/syncCountHelper.ts:1-70]()`).

### Implementation Details

- **Test Framework:** Vitest executes both unit and integration tests under `opencti-graphql/tests/`.
- **Test Helpers:** Testing utilities streamline queries and validations:
  - `queryAsAdminWithSuccess` and `queryAsAdminWithError`: Execute and validate GraphQL operations against an initialized test schema (`[opencti-graphql/tests/utils/testQueryHelper.ts:47-81]()`).
  - `queryAsUserIsExpectedForbidden` and `queryAsUserWithSuccess`: Test RBAC and authorization constraints (`[opencti-graphql/tests/utils/testQueryHelper.ts:88-154]()`).
  - `changeRule` / `activateRule`: Manage rule activation states and wait for rule stabilization via background tasks (`[opencti-graphql/tests/utils/rule-utils.js:46-92]()`).

```mermaid
graph TD
  VitestTest["Vitest Test Case"] -->|Calls| TestQueryHelper["queryAsAdminWithSuccess / queryAsAdminWithError (opencti-graphql/tests/utils/testQueryHelper.ts)"]
  TestQueryHelper -->|Executes Query| ApolloServer["Apollo GraphQL Server"]
  ApolloServer -->|Resolves| DomainLogic["Domain Resolvers & Middleware"]
  DomainLogic -->|Reads/Writes| TestDB["Test Database / Redis (opencti-graphql/config/test.json)"]

  Sources: opencti-graphql/tests/utils/testQueryHelper.ts:24-81, opencti-graphql/config/test.json:1-74
```

Sources: [opencti-graphql/tests/utils/testQueryHelper.ts:24-154](), [opencti-graphql/tests/utils/rule-utils.js:46-92](), [opencti-graphql/config/test.json:1-74]()

---

## 2. Frontend Component and UI Tests

### Purpose

To ensure UI components render correctly, handle user inputs, manage local storage state, and correctly integrate with Relay and GraphQL queries.

### Implementation Details

- **Framework:** React Testing Library combined with Vitest/Jest configuration inside the frontend workspace.
- **Data Mocking:** Components using Relay fragments and pagination hooks (`usePaginationLocalStorage`, `useQueryLoading`) are tested in isolation using query mocking wrappers.
- **Component Coverage:** Verifies user interactions, form input validation, dynamic filter applications, and accessibility attributes.

Sources: [opencti-front/tsconfig.json:1-24]()

---

## 3. End-to-End (E2E) Testing — Playwright with Page Models

### Purpose

E2E tests validate complete user scenarios spanning the React frontend, GraphQL API server, RabbitMQ message queues, and database layer under browser automation.

### Implementation Details

- **Playwright Configuration:** Configured via `[opencti-front/playwright.config.ts:1-118]()`, running tests in serial or parallel depending on CI requirements, capturing trace logs, videos, and screenshots on failure.
- **Page Models:** Encapsulate page element locators and user actions. For example, `LeftBarPage` handles navigation menu expansion, collapsible rails, and submenu clicks (`[opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts:19-86]()`).
- **Complex Scenarios:**
  - **Report CRUD:** Validates form opening/closing, default values, validation errors, file uploads, and detail view assertions (`[opencti-front/tests_e2e/report/report.spec.ts:32-152]()`).
  - **Background Tasks:** Verifies asynchronous task execution, state transitions (`Waiting` -> `Processing` -> `Complete`), and entity tag additions (`[opencti-front/tests_e2e/backgroundTask/backgroundTask.spec.ts:23-83]()`).
  - **Dashboard Restrictions:** Uses multi-user fixtures (`secondUserFixtures`) to test concurrent sessions with differing permission levels (`can view`, `can edit`, no access, `can manage`) (`[opencti-front/tests_e2e/dashboard/dashboardRestriction.spec.ts:13-157]()`).

```mermaid
graph TD
  PlaywrightRunner["Playwright Test Suite (opencti-front/tests_e2e)"] -->|Drives Browser| LeftBarPage["LeftBarPage / ReportFormPage (opencti-front/tests_e2e/model/)"]
  LeftBarPage -->|Simulates User Action| FrontendUI["React Frontend UI"]
  FrontendUI -->|GraphQL Requests| GraphQLServer["GraphQL API Server"]
  GraphQLServer -->|Worker Processing| RabbitMQ["RabbitMQ / Workers"]

  Sources: opencti-front/tests_e2e/report/report.spec.ts:32-152, opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts:19-86
```

Sources: [opencti-front/playwright.config.ts:1-118](), [opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts:19-86](), [opencti-front/tests_e2e/report/report.spec.ts:32-152](), [opencti-front/tests_e2e/backgroundTask/backgroundTask.spec.ts:23-83](), [opencti-front/tests_e2e/dashboard/dashboardRestriction.spec.ts:13-157]()

---

## 4. Python Client Library (`pycti`) Tests

### Purpose

The Python SDK (`pycti`) provides test suites validating external connector behavior, API client helpers, bundle generation, and data serialization.

### Implementation Details

- **Test Runner:** pytest suites residing within the pycti package structure.
- **Coverage:** Tests verify `OpenCTIConnectorHelper` message handling, rate limiting, batch callbacks, and API client request error handling.

Sources: Repository structure for pycti testing.

---

## Testing Pyramid Summary Diagram

```mermaid
graph TD
  User["Operator / Browser"] -->|Playwright Automation| Frontend[Frontend React Components]
  Frontend -->|GraphQL API Requests| Backend[GraphQL API Server]
  Backend --> Database["Elasticsearch / Redis / MinIO"]
  PyctiSDK[pycti Python SDK] -->|API / Connector Helpers| Backend
  VitestUnit[Vitest Backend Tests] -.->|Direct Resolver Calls| Backend
  PlaywrightTests[Playwright E2E Tests] -.->|Simulated Browser Actions| Frontend

  Sources: opencti-front/playwright.config.ts:1-118, opencti-graphql/tests/utils/testQueryHelper.ts:24-81
```

---

## Bridging Natural Language and Code Entities

### 1. E2E Test Execution Mapping

```mermaid
graph LR
  UserAction["User Action in E2E Spec"] -->|Calls Page Model| ReportFormPage["ReportFormPageModel (opencti-front/tests_e2e/model/form/reportForm.pageModel.ts)"]
  ReportFormPage -->|Triggers UI Event| ReportSpec["report.spec.ts (opencti-front/tests_e2e/report/report.spec.ts)"]
  ReportSpec -->|HTTP Request| GraphQLServer["Apollo GraphQL Server"]
  GraphQLServer -->|Data Domain| DomainMutation["reportAdd / reportEdit Domain Logic"]

  subgraph FrontendE2E
    ReportFormPage
    ReportSpec
  end
  subgraph BackendGraphQL
    GraphQLServer
    DomainMutation
  end

  Sources: opencti-front/tests_e2e/report/report.spec.ts:32-152, opencti-front/playwright.config.ts:1-118
```

### 2. Backend Test Execution Framework

```mermaid
graph TD
  VitestRunner[Vitest Test Suite] -->|Executes| TestQueryHelper["queryAsAdminWithSuccess / queryAsAdminWithError (opencti-graphql/tests/utils/testQueryHelper.ts)"]
  TestQueryHelper -->|Loads Schema| GraphQLSchema["createSchema (src/graphql/schema.ts)"]
  GraphQLSchema -->|Invokes Resolver| ResolverModule["Backend Resolvers & Modules"]
  ResolverModule -->|Persistence Layer| DatabaseMiddleware["Middleware Loader (src/database/middleware-loader.ts)"]

  Sources: opencti-graphql/tests/utils/testQueryHelper.ts:1-81, opencti-graphql/config/test.json:1-131
```

---

# Sources

- opencti-platform/opencti-graphql/tests/utils/syncCountHelper.ts:1-182
- opencti-platform/opencti-graphql/config/test.json:1-131
- opencti-platform/opencti-graphql/tests/utils/testQueryHelper.ts:1-355
- opencti-platform/opencti-front/tests_e2e/report/report.spec.ts:1-485
- opencti-platform/opencti-front/tests_e2e/backgroundTask/backgroundTask.spec.ts:1-83
- opencti-platform/opencti-front/tests_e2e/dashboard/dashboardRestriction.spec.ts:1-179
- opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/connector-composer-test.ts:1-1898
- opencti-platform/opencti-graphql/tests/03-integration/04-manager/telemetryManager-test.ts:1-271
- opencti-platform/opencti-front/playwright.config.ts:1-118
- opencti-platform/opencti-front/tests_e2e/model/menu/leftBar.pageModel.ts:1-87
- opencti-platform/opencti-front/tsconfig.json:1-24
- opencti-platform/opencti-graphql/tests/utils/rule-utils.js:1-93

---

# Page: Backend Core Architecture

# Backend Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/administration/cookies.md](docs/docs/administration/cookies.md)
- [docs/docs/deployment/advanced/ai-import-document.md](docs/docs/deployment/advanced/ai-import-document.md)
- [docs/docs/deployment/advanced/liveness-probe.md](docs/docs/deployment/advanced/liveness-probe.md)
- [docs/docs/deployment/advanced/rate-limiting.md](docs/docs/deployment/advanced/rate-limiting.md)
- [docs/docs/deployment/advanced/rollover.md](docs/docs/deployment/advanced/rollover.md)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx)
- [opencti-platform/opencti-graphql/patch/graphql-17.patch](opencti-platform/opencti-graphql/patch/graphql-17.patch)
- [opencti-platform/opencti-graphql/src/boot.ts](opencti-platform/opencti-graphql/src/boot.ts)
- [opencti-platform/opencti-graphql/src/config/tracing.ts](opencti-platform/opencti-graphql/src/config/tracing.ts)
- [opencti-platform/opencti-graphql/src/database/migration-metrics.ts](opencti-platform/opencti-graphql/src/database/migration-metrics.ts)
- [opencti-platform/opencti-graphql/src/database/migration.js](opencti-platform/opencti-graphql/src/database/migration.js)
- [opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts](opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts)
- [opencti-platform/opencti-graphql/src/graphql/graphql.js](opencti-platform/opencti-graphql/src/graphql/graphql.js)
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js](opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js)
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js](opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js)
- [opencti-platform/opencti-graphql/src/http/httpConfig.ts](opencti-platform/opencti-graphql/src/http/httpConfig.ts)
- [opencti-platform/opencti-graphql/src/http/httpLiveness.ts](opencti-platform/opencti-graphql/src/http/httpLiveness.ts)
- [opencti-platform/opencti-graphql/src/http/httpServer.js](opencti-platform/opencti-graphql/src/http/httpServer.js)
- [opencti-platform/opencti-graphql/src/http/httpUtils.ts](opencti-platform/opencti-graphql/src/http/httpUtils.ts)
- [opencti-platform/opencti-graphql/src/initialization.ts](opencti-platform/opencti-graphql/src/initialization.ts)
- [opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts](opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts)
- [opencti-platform/opencti-graphql/src/lock/master-lock.js](opencti-platform/opencti-graphql/src/lock/master-lock.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts](opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts](opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts](opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts](opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-unit.ts](opencti-platform/opencti-graphql/vitest.config.ci-unit.ts)
- [opencti-platform/opencti-graphql/vitest.config.dev.ts](opencti-platform/opencti-graphql/vitest.config.dev.ts)
- [opencti-platform/opencti-graphql/vitest.config.integration.ts](opencti-platform/opencti-graphql/vitest.config.integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ts](opencti-platform/opencti-graphql/vitest.config.ts)

</details>



## Purpose and Scope

This document presents a high-level overview of the OpenCTI backend GraphQL server internals (`opencti-graphql`). It outlines the core HTTP server layer, middleware abstractions, event-streaming mechanisms, and the main service infrastructure that supports platform functionalities. This page acts as a parent, linking to detailed child pages covering each major subsystem in depth.

For focused documentation, please refer to these child pages:
- [GraphQL API Server](#2.1) — Detailed GraphQL schema, Apollo Server setup, HTTP endpoints, authentication middleware, and API request lifecycle.
- [Database Middleware and Search Engine](#2.2) — Middleware abstraction, Elasticsearch/OpenSearch integration, query building, indexing, and data access.
- [Redis Event Streaming](#2.3) — Redis Streams as event bus, event publishing/consumption, pub/sub, distributed locking, and cache synchronization.
- [Manager Services](#2.4) — Background manager services like History, Rule, Activity, Sync, Connector, and others.
- [File Storage System](#2.5) — MinIO/S3 file storage, upload handling, artifact processing, metadata, indexing, and access control.

---

## High-Level Architecture

The OpenCTI backend is a Node.js application based on Express and Apollo Server. It orchestrates platform operations through a GraphQL API for synchronous queries/mutations, Server-Sent Events (SSE) for real-time streaming, and additional REST endpoints for specialized protocols (e.g., TAXII 2.1, CSV feeds).

### Core Components Diagram

Title: "Backend Subsystem Interaction Overview"

```mermaid
graph TB
    subgraph "HTTP Layer"
        EXPRESS["ExpressApp"]
        APOLLO["ApolloServer"]
    end
    
    subgraph "GraphQL API Layer"
        SCHEMA["GraphQLSchema"]
        ARMOR["ApolloArmor"]
    end
    
    subgraph "Database Layer"
        ENGINE["SearchEngine"]
        REDIS["RedisClient"]
    end
    
    EXPRESS --> APOLLO
    APOLLO --> SCHEMA
    APOLLO --> ARMOR
    SCHEMA --> ENGINE
    SCHEMA --> REDIS
```

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-160]()
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:16-132]()

---

## Core Server Infrastructure

### HTTP Server Layer

The HTTP backend is configured in `httpServer.js` and built on Express.js [opencti-platform/opencti-graphql/src/http/httpServer.js:86-117](). It exposes HTTP/HTTPS endpoints, rate-limiting (`express-rate-limit`), session management (`express-session`), and security middleware via `helmet` [opencti-platform/opencti-graphql/src/http/httpUtils.ts:152-183]().

Key mechanisms include:
- Rate limiting applied before session creation to prevent resource exhaustion [opencti-platform/opencti-graphql/src/http/httpServer.js:91-93]().
- Passport integration for authentication strategy handling [opencti-platform/opencti-graphql/src/http/httpServer.js:94-95]().
- WebSocket server integration (`graphql-ws`) for real-time GraphQL subscriptions sharing session context [opencti-platform/opencti-graphql/src/http/httpServer.js:122-132]().

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-168]()
- [opencti-platform/opencti-graphql/src/http/httpUtils.ts:152-183]()

### GraphQL API Server

The GraphQL layer uses Apollo Server configured in `graphql.js`, with integrated protection mechanisms managed by `ApolloArmor`, query validation plugins (`graphql-constraint-directive`), and alias batching controls (`graphql-no-alias`) [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-68]().

Additional plugins include:
- `loggerPlugin` for API call logging, redaction of sensitive input fields, and performance metrics [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js:36-128]().
- `telemetryPlugin` for request duration histograms and error counters via `meterManager` [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js:23-52]().
- Tracing and performance monitoring hooks [opencti-platform/opencti-graphql/src/config/tracing.ts:14-129]().

Sources:
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-134]()
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js:36-128]()
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js:23-52]()

---

## Subsystem Overviews and Child Page Links

### 2.1 GraphQL API Server
Covers the complete GraphQL schema definition, Apollo Server setup, HTTP endpoints, authentication middleware, error handling, and directives like `@auth` and `@constraint`.
For details, see [GraphQL API Server](#2.1).

### 2.2 Database Middleware and Search Engine
Explains the middleware abstraction layer, Elasticsearch/OpenSearch integration, dynamic query building, document indexing, and upsert logic.
For details, see [Database Middleware and Search Engine](#2.2).

### 2.3 Redis Event Streaming
Documents Redis Streams acting as the core platform event bus, event publishing and stream consumption patterns, pub/sub, distributed locking via `master-lock.js`, and cache synchronization across API nodes.
For details, see [Redis Event Streaming](#2.3).

### 2.4 Manager Services
Covers background manager services (History, Rule, Publisher, Activity, Sync, Connector, Expired, Indicator Decay, Telemetry, File Index, Data Sanity, Hub Registration, PIR) and the manager module lifecycle.
For details, see [Manager Services](#2.4).

### 2.5 File Storage System
Explains file storage architecture using MinIO/S3, upload handling, artifact processing, metadata management, file indexing for search, and access control policies.
For details, see [File Storage System](#2.5).

---

## Summary Diagram Bridging Natural Language to Key Code Entities

Title: "Mapping Core Architecture Concepts to Code Entities"

```mermaid
graph TD
    HTTP_Layer["HTTPServerLayer"]
    GraphQL_Server["GraphQLServer"]
    Lock_System["DistributedLocking"]
    Tracing_Metrics["MetricsAndTelemetry"]

    HttpServerFile["httpServer.js"]
    GraphqlFile["graphql.js"]
    MasterLockFile["master-lock.js"]
    TracingFile["tracing.ts"]

    HTTP_Layer --> HttpServerFile
    GraphQL_Server --> GraphqlFile
    Lock_System --> MasterLockFile
    Tracing_Metrics --> TracingFile
```

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-117]()
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:16-132]()
- [opencti-platform/opencti-graphql/src/lock/master-lock.js:35-72]()
- [opencti-platform/opencti-graphql/src/config/tracing.ts:14-129]()

---

## Next Steps

Navigate to the specialized child pages for granular technical details:
- [GraphQL API Server](#2.1)
- [Database Middleware and Search Engine](#2.2)
- [Redis Event Streaming](#2.3)
- [Manager Services](#2.4)
- [File Storage System](#2.5)

---

# Page: GraphQL API Server

# GraphQL API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/administration/cookies.md](docs/docs/administration/cookies.md)
- [docs/docs/deployment/advanced/ai-import-document.md](docs/docs/deployment/advanced/ai-import-document.md)
- [docs/docs/deployment/advanced/liveness-probe.md](docs/docs/deployment/advanced/liveness-probe.md)
- [docs/docs/deployment/advanced/rate-limiting.md](docs/docs/deployment/advanced/rate-limiting.md)
- [docs/docs/deployment/advanced/rollover.md](docs/docs/deployment/advanced/rollover.md)
- [opencti-platform/opencti-front/lang/front/de.json](opencti-platform/opencti-front/lang/front/de.json)
- [opencti-platform/opencti-front/lang/front/en.json](opencti-platform/opencti-front/lang/front/en.json)
- [opencti-platform/opencti-front/lang/front/es.json](opencti-platform/opencti-front/lang/front/es.json)
- [opencti-platform/opencti-front/lang/front/fr.json](opencti-platform/opencti-front/lang/front/fr.json)
- [opencti-platform/opencti-front/lang/front/it.json](opencti-platform/opencti-front/lang/front/it.json)
- [opencti-platform/opencti-front/lang/front/ja.json](opencti-platform/opencti-front/lang/front/ja.json)
- [opencti-platform/opencti-front/lang/front/ko.json](opencti-platform/opencti-front/lang/front/ko.json)
- [opencti-platform/opencti-front/lang/front/ru.json](opencti-platform/opencti-front/lang/front/ru.json)
- [opencti-platform/opencti-front/lang/front/zh.json](opencti-platform/opencti-front/lang/front/zh.json)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx)
- [opencti-platform/opencti-front/src/schema/relay.schema.graphql](opencti-platform/opencti-front/src/schema/relay.schema.graphql)
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql](opencti-platform/opencti-graphql/config/schema/opencti.graphql)
- [opencti-platform/opencti-graphql/patch/graphql-17.patch](opencti-platform/opencti-graphql/patch/graphql-17.patch)
- [opencti-platform/opencti-graphql/src/boot.ts](opencti-platform/opencti-graphql/src/boot.ts)
- [opencti-platform/opencti-graphql/src/config/tracing.ts](opencti-platform/opencti-graphql/src/config/tracing.ts)
- [opencti-platform/opencti-graphql/src/database/migration-metrics.ts](opencti-platform/opencti-graphql/src/database/migration-metrics.ts)
- [opencti-platform/opencti-graphql/src/database/migration.js](opencti-platform/opencti-graphql/src/database/migration.js)
- [opencti-platform/opencti-graphql/src/generated/graphql.ts](opencti-platform/opencti-graphql/src/generated/graphql.ts)
- [opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts](opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts)
- [opencti-platform/opencti-graphql/src/graphql/graphql.js](opencti-platform/opencti-graphql/src/graphql/graphql.js)
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js](opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js)
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js](opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js)
- [opencti-platform/opencti-graphql/src/http/httpConfig.ts](opencti-platform/opencti-graphql/src/http/httpConfig.ts)
- [opencti-platform/opencti-graphql/src/http/httpLiveness.ts](opencti-platform/opencti-graphql/src/http/httpLiveness.ts)
- [opencti-platform/opencti-graphql/src/http/httpServer.js](opencti-platform/opencti-graphql/src/http/httpServer.js)
- [opencti-platform/opencti-graphql/src/http/httpUtils.ts](opencti-platform/opencti-graphql/src/http/httpUtils.ts)
- [opencti-platform/opencti-graphql/src/initialization.ts](opencti-platform/opencti-graphql/src/initialization.ts)
- [opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts](opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts)
- [opencti-platform/opencti-graphql/src/lock/master-lock.js](opencti-platform/opencti-graphql/src/lock/master-lock.js)
- [opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.graphql](opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.graphql)
- [opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.graphql](opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.graphql)
- [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.graphql](opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.graphql)
- [opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.graphql](opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.graphql)
- [opencti-platform/opencti-graphql/src/modules/case/case.graphql](opencti-platform/opencti-graphql/src/modules/case/case.graphql)
- [opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.graphql](opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.graphql)
- [opencti-platform/opencti-graphql/src/modules/channel/channel.graphql](opencti-platform/opencti-graphql/src/modules/channel/channel.graphql)
- [opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.graphql](opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.graphql)
- [opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.graphql](opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.graphql)
- [opencti-platform/opencti-graphql/src/modules/event/event.graphql](opencti-platform/opencti-graphql/src/modules/event/event.graphql)
- [opencti-platform/opencti-graphql/src/modules/grouping/grouping.graphql](opencti-platform/opencti-graphql/src/modules/grouping/grouping.graphql)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator.graphql](opencti-platform/opencti-graphql/src/modules/indicator/indicator.graphql)
- [opencti-platform/opencti-graphql/src/modules/language/language.graphql](opencti-platform/opencti-graphql/src/modules/language/language.graphql)
- [opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.graphql](opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.graphql)
- [opencti-platform/opencti-graphql/src/modules/narrative/narrative.graphql](opencti-platform/opencti-graphql/src/modules/narrative/narrative.graphql)
- [opencti-platform/opencti-graphql/src/modules/organization/organization.graphql](opencti-platform/opencti-graphql/src/modules/organization/organization.graphql)
- [opencti-platform/opencti-graphql/src/modules/task/task.graphql](opencti-platform/opencti-graphql/src/modules/task/task.graphql)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.graphql](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.graphql)
- [opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts](opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts](opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts](opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts](opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-unit.ts](opencti-platform/opencti-graphql/vitest.config.ci-unit.ts)
- [opencti-platform/opencti-graphql/vitest.config.dev.ts](opencti-platform/opencti-graphql/vitest.config.dev.ts)
- [opencti-platform/opencti-graphql/vitest.config.integration.ts](opencti-platform/opencti-graphql/vitest.config.integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ts](opencti-platform/opencti-graphql/vitest.config.ts)

</details>



The GraphQL API Server serves as the primary HTTP interface for the OpenCTI platform, exposing a comprehensive GraphQL API that supports data queries, mutations, and real-time subscriptions. It is responsible for client authentication, authorization, request routing, and integration with database middleware and underlying infrastructure services.

**Scope:** This page details the server's Express and Apollo Server setup, the structure of the GraphQL schema, authentication middleware, the request lifecycle, logger and telemetry plugins, error handling strategies, and the role of custom directives like `@auth` and `@constraint`.

---

## Server Architecture Overview

The GraphQL API Server is implemented as an Express.js application enhanced by Apollo Server 5, integrated using the `@as-integrations/express5` package. It acts as the orchestration layer, handling all incoming API requests and coordinating interactions with the backend subsystems.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        WEB["WebBrowser<br/>(React/Relay)"]
        API_CLIENT["ApiClient<br/>(REST/GraphQL)"]
    end
    
    subgraph "GraphQL API Server"
        EXPRESS["ExpressServer<br/>httpPlatform.js"]
        MIDDLEWARE["MiddlewareStack<br/>helmet, compression,<br/>bodyParser, cors"]
        APOLLO["ApolloServer5<br/>@apollo/server"]
        AUTH["AuthenticationLayer<br/>Passport.js<br/>AuthenticationProvider"]
        SESSION["SessionManagement<br/>express-session<br/>Redis/Memory store"]
        
        EXPRESS --> MIDDLEWARE
        MIDDLEWARE --> AUTH
        AUTH --> SESSION
        SESSION --> APOLLO
    end
    
    subgraph "GraphQL Layer"
        SCHEMA["GraphQLSchema<br/>opencti.graphql"]
        RESOLVERS["ResolverFunctions<br/>graphql.js"]
        TYPEDEFS["GeneratedTypes<br/>graphql.ts"]
        PLUGINS["Plugins<br/>loggerPlugin.js, telemetryPlugin.js"]
        
        APOLLO --> SCHEMA
        SCHEMA --> RESOLVERS
        APOLLO --> PLUGINS
        RESOLVERS --> TYPEDEFS
    end
    
    subgraph "Infrastructure"
        REDIS_SESS[(RedisSessionStore)]
        MIDDLEWARE_DB["DatabaseMiddleware<br/>engine.ts"]
        ACCESS["AccessControl<br/>access.ts"]
    end
    
    WEB --> EXPRESS
    API_CLIENT --> EXPRESS
    
    SESSION --> REDIS_SESS
    RESOLVERS --> MIDDLEWARE_DB
    RESOLVERS --> ACCESS
```

This architecture positions the Express application as the HTTP server foundation, with middleware for security, parsing, and CORS. Authentication and session management are layered before requests reach the Apollo server, which parses, validates, and executes GraphQL operations against its schema and resolvers.

Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:1-500]()  
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-100]()  
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-100]()  
- [opencti-platform/opencti-graphql/package.json:52-53]()  

---

## HTTP Server Setup

The HTTP server is bootstrapped in `httpPlatform.js`, where the Express app is configured with a security-focused stack and middleware for request processing.

### Express Middleware Initialization Order

| Order | Middleware         | Purpose                                                        | File Reference                                |
|-------|--------------------|----------------------------------------------------------------|-----------------------------------------------|
| 1     | `compression`       | Compress HTTP responses to improve efficiency                 | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:105-105]()          |
| 2     | `helmet`            | Adds various HTTP headers for security (CSP, HSTS)            | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:130-130]()          |
| 3     | `bodyParser.json`   | Parses JSON request bodies with size limit (~100mb)            | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:103-103]()          |
| 4     | `express-session`   | Manages session state with support for Redis or memory store   | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:117-117]()          |
| 5     | `passport`          | Provides authentication middleware integrating local and SSO  | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:88-88]()            |
| 6     | `cors`              | Enables Cross-Origin Resource Sharing                          | [opencti-platform/opencti-graphql/src/http/httpPlatform.js:109-109]()          |

The server listens on a configurable port (defaulting to 4000) and supports HTTPS with custom certificates if configured. This provides a secure, performant HTTP server foundation for the GraphQL API [opencti-platform/opencti-graphql/src/http/httpServer.js:1-50]().

Sources:
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:88-130]()
- [opencti-platform/opencti-graphql/src/http/httpServer.js:1-50]()

---

### Apollo Server 5 Integration

Apollo Server 5 is instantiated and integrated into the Express app in `graphql.js`. The server consumes a unified schema constructed from domain-specific GraphQL modules, supports request lifecycle plugins, and provides a context factory that injects the authenticated user, access capabilities, and workspace information into resolvers.

Key points:

- **Schema:** The schema is composed using `@graphql-tools/schema` by merging multiple `.graphql` files defining entities, enums, inputs, and directives. The master schema is in `opencti.graphql` [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-528]() and resolvers are defined in `graphql.js`.

- **Plugins:** Logger (`loggerPlugin.js`) and telemetry (`telemetryPlugin.js`) plugins provide observability at the request level.

- **Security:** GraphQL Armor middleware is used to prevent denial-of-service attacks by limiting query depth, complexity, and disabling excessive batching.

- **Context:** The `expressMiddleware` injects context including the authenticated user, capabilities, and any workspace associations.

Sources:  
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-134]()  
- [opencti-platform/opencti-graphql/package.json:60-62]()  
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-528]()

---

## GraphQL Schema and Directives

The schema is defined in the `opencti.graphql` file. It declares types, inputs, enums, and custom directives used throughout the platform.

### Key Custom Directives

| Directive      | Target                  | Purpose                                                                                      | Location                              |
|----------------|-------------------------|----------------------------------------------------------------------------------------------|-------------------------------------|
| `@auth`        | Object, FieldDefinition  | Enforces capability-based authorization on objects or fields                                | [opencti-platform/opencti-graphql/config/schema/opencti.graphql:3-3]()              |
| `@constraint`  | InputFieldDefinition     | Validates input arguments (minLength, pattern, ranges)                                     | [opencti-platform/opencti-graphql/config/schema/opencti.graphql:7-23]()             |
| `@public`      | Object, FieldDefinition  | Marks schema elements as accessible without authentication                                 | [opencti-platform/opencti-graphql/config/schema/opencti.graphql:4-4]()              |
| `@ff`          | FieldDefinition         | Gates fields based on feature flags                                                        | [opencti-platform/opencti-graphql/config/schema/opencti.graphql:24-24]()            |

Example Defs:

```graphql
directive @auth(for: [Capabilities] = [], and: Boolean = false, forDraft: [Capabilities] = []) on OBJECT | FIELD_DEFINITION

directive @constraint(
  minLength: Int
  maxLength: Int
  startsWith: String
  endsWith: String
  notContains: String
  pattern: String
  format: String

  min: Int
  max: Int
  exclusiveMin: Int
  exclusiveMax: Int
  multipleOf: Int
) on INPUT_FIELD_DEFINITION
```

### EditInput Mutation Pattern

OpenCTI employs an atomic mutation input pattern to modify entity fields:

```graphql
enum EditOperation {
  add
  replace
  remove
}

input EditInput {
  key: String!             # Field name to modify
  object_path: String      # For nested objects, path to field
  value: [Any]!            # Values to apply
  operation: EditOperation # Operation type, default replace
}
```

This pattern enables consistent, fine-grained edits across diverse entity types in the system.

Sources:  
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql:3-208]()  
- [opencti-platform/opencti-graphql/src/generated/graphql.ts:205-221]()  

---

## Plugins and Observability

Two core Apollo Server plugins add observability and monitoring capabilities.

### Logger Plugin

Located in `loggerPlugin.js`, this plugin hooks into the GraphQL request lifecycle:

- `requestDidStart`: Logs operation details and start time.  
- `didEncounterErrors`: Logs errors with context such as user info and stack trace.  
- `willSendResponse`: Logs completion status and total execution time.

This provides detailed audit trails for API usage and troubleshooting.

### Telemetry Plugin

Implemented in `telemetryPlugin.js`, it utilizes OpenTelemetry APIs to:

- Track active and total GraphQL request metrics using counters and gauges.  
- Create trace spans per GraphQL operation enabling distributed tracing through backend components.

This plugin integrates with the OpenCTI telemetry infrastructure to provide monitoring dashboards and alerting capabilities.

Sources:  
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js:1-50]()  
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js:1-40]()  
- [opencti-platform/opencti-graphql/src/config/tracing.ts:1-50]()  

---

## Error Handling

Error definitions and handling are centralized in `errors.js`, providing typed exceptions that can be thrown within GraphQL resolvers to signal various failure conditions.

### Error Classes and Semantics

| Error Class          | HTTP Status | Description                                          |
|----------------------|-------------|------------------------------------------------------|
| `AuthenticationFailure` | 401       | Invalid credentials or expired session              |
| `ForbiddenAccess`       | 403       | User lacks required capabilities or organization access |
| `ValidationFailure`     | 400       | Input validation failed (schema or constraint checks) |
| `DatabaseError`         | 500       | Unexpected failure from persistence layer            |

Apollo Server formats these errors to include stable `code` and `data` for the frontend to consume, facilitating consistent UX messaging and error handling.

Sources:  
- [opencti-platform/opencti-graphql/src/config/errors.js:1-100]()  

---

## API Request Flow

This sequence diagram bridges a natural language API request to internal code entities illustrating the typical operations from HTTP POST to GraphQL response.

```mermaid
sequenceDiagram
    participant C as ClientRelay
    participant H as httpPlatform.js
    participant P as passport.js
    participant A as ApolloServerGraphqlJs
    participant D as DirectivesAuth
    participant R as ResolverUserModule
    participant M as EngineMiddlewareDb

    C->>H: "HTTPPOST /graphql (query/mutation)"
    H->>P: "Authenticate request (passport strategies)"
    P-->>H: "Attach user context"
    H->>A: "Execute operation (query/mutation)"
    A->>D: "Enforce @auth capabilities"
    alt Unauthorized access
        D-->>C: "ForbiddenAccess error response"
    else Authorized
        A->>R: "Invoke resolver function"
        R->>M: "Query DB or services (findAll/findById)"
        M-->>R: "Return data results"
        R-->>A: "Return resolver result"
        A-->>C: "Return JSON response"
    end
```

This flow highlights how authentication, authorization, schema resolution, and data retrieval interact from the client request to the final JSON response.

Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:1-600]()  
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-134]()  
- [opencti-platform/opencti-graphql/src/config/errors.js:1-50]()  

---

# Summary

The OpenCTI GraphQL API Server is a modular, secure, and observable backend API platform that serves as the foundation for all user and connector interactions. Its layered architecture with Express and Apollo Server enables flexible schema-driven operations, rigorous authentication and authorization, and robust telemetry and logging for operational insight. Custom schema directives enforce access control and validation, improving security and data integrity.

This comprehensive foundation enables OpenCTI's reactive and extensible threat intelligence platform to serve rich data efficiently and securely.

---

# Page: Database Middleware and Search Engine

# Database Middleware and Search Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-python/tests/01-unit/stix/test_bundle_ids_rewrite.py](client-python/tests/01-unit/stix/test_bundle_ids_rewrite.py)
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownField.test.tsx](opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownField.test.tsx)
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownFieldBase.tsx](opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownFieldBase.tsx)
- [opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImageInteractions.ts](opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImageInteractions.ts)
- [opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImages.test.ts](opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImages.test.ts)
- [opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImages.ts](opencti-platform/opencti-front/src/components/fields/markdownField/hooks/useMarkdownImages.ts)
- [opencti-platform/opencti-front/src/private/components/common/ai/AISummaryActivity.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AISummaryActivity.tsx)
- [opencti-platform/opencti-front/src/private/components/common/ai/AISummaryContainers.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AISummaryContainers.tsx)
- [opencti-platform/opencti-front/src/private/components/common/ai/AISummaryForecast.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AISummaryForecast.tsx)
- [opencti-platform/opencti-front/src/private/components/common/ai/AISummaryHistory.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AISummaryHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesList.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesList.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/Indicator.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/Indicator.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEdition.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEditionContainer.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEditionContainer.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEditionOverview.tsx)
- [opencti-platform/opencti-front/src/utils/ai/agentApi.test.ts](opencti-platform/opencti-front/src/utils/ai/agentApi.test.ts)
- [opencti-platform/opencti-front/src/utils/ai/agentApi.ts](opencti-platform/opencti-front/src/utils/ai/agentApi.ts)
- [opencti-platform/opencti-front/src/utils/ai/useAgentStream.ts](opencti-platform/opencti-front/src/utils/ai/useAgentStream.ts)
- [opencti-platform/opencti-graphql/src/database/draft-engine.ts](opencti-platform/opencti-graphql/src/database/draft-engine.ts)
- [opencti-platform/opencti-graphql/src/database/engine-config.ts](opencti-platform/opencti-graphql/src/database/engine-config.ts)
- [opencti-platform/opencti-graphql/src/database/engine.ts](opencti-platform/opencti-graphql/src/database/engine.ts)
- [opencti-platform/opencti-graphql/src/database/markdown-embedded-images.ts](opencti-platform/opencti-graphql/src/database/markdown-embedded-images.ts)
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts](opencti-platform/opencti-graphql/src/database/middleware-loader.ts)
- [opencti-platform/opencti-graphql/src/database/middleware.ts](opencti-platform/opencti-graphql/src/database/middleware.ts)
- [opencti-platform/opencti-graphql/src/database/middlewareEmbeddedImages.ts](opencti-platform/opencti-graphql/src/database/middlewareEmbeddedImages.ts)
- [opencti-platform/opencti-graphql/src/domain/container.js](opencti-platform/opencti-graphql/src/domain/container.js)
- [opencti-platform/opencti-graphql/src/migrations/1672652100502-entity-settings-mapping.js](opencti-platform/opencti-graphql/src/migrations/1672652100502-entity-settings-mapping.js)
- [opencti-platform/opencti-graphql/src/migrations/1779435787999-attack_pattern_case_insensitive_standard_id.js](opencti-platform/opencti-graphql/src/migrations/1779435787999-attack_pattern_case_insensitive_standard_id.js)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/container-wrapper-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/container-wrapper-component.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/create-indicator-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/create-indicator-component.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/security-coverage-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/security-coverage-component.ts)
- [opencti-platform/opencti-graphql/src/resolvers/container.js](opencti-platform/opencti-graphql/src/resolvers/container.js)
- [opencti-platform/opencti-graphql/src/utils/ai/cleanHtmlTags.ts](opencti-platform/opencti-graphql/src/utils/ai/cleanHtmlTags.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-completeSpecialFilterKeys.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-completeSpecialFilterKeys.ts)
- [opencti-platform/opencti-graphql/src/utils/refang.js](opencti-platform/opencti-graphql/src/utils/refang.js)
- [opencti-platform/opencti-graphql/src/utils/upsert-utils.js](opencti-platform/opencti-graphql/src/utils/upsert-utils.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/engine-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/engine-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/filtering-utils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/filtering-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/markdown-embedded-images-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/markdown-embedded-images-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/middleware-embedded-images-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/middleware-embedded-images-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/middleware-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/middleware-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js](opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/indicator/indicator-utils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/indicator/indicator-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/refang-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/refang-test.ts)
- [opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/filterGroup-test.js](opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/filterGroup-test.js)
- [opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/middleware-test.js](opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/middleware-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/csv-bundler-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/csv-bundler-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/filtering-utils-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/filtering-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/indicator-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/indicator-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/attackPattern-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/attackPattern-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/container-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/container-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/report-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/report-test.js)

</details>



This document describes the database middleware abstraction layer and search engine integration that form the data access foundation of OpenCTI. The middleware provides a unified interface for all data operations, abstracting Elasticsearch/OpenSearch complexity and enforcing access control, validation, and consistency rules.

**Related Documentation:**
- For GraphQL API layer that consumes the middleware, see [2.1]()
- For Redis event streaming triggered by middleware operations, see [2.3]()
- For STIX data model and entity types, see [4]()
- For authentication and authorization enforcement, see [5]()

---

## Architecture Overview

The database middleware serves as the central data access layer, positioned between domain logic and the search engine. All data operations flow through this layer, which handles validation, access control, dependency resolution, and event publishing.

```mermaid
%% Title: Database Middleware Data Flow
graph TB
    subgraph "Domain Layer"
        DOMAIN["Domain Functions<br/>(e.g., container.js: objects)"]
    end
    
    subgraph "Middleware Layer - database/middleware.ts & middleware-loader.ts"
        CREATE["createEntity()<br/>createRelation()"]
        UPDATE["updateAttribute()<br/>patchAttribute()"]
        DELETE["deleteElementById()<br/>deleteRelationsByFromAndTo()"]
        LOAD["storeLoadById()<br/>storeLoadByIdsWithRefs()"]
        LIST["pageEntitiesConnection()<br/>fullEntitiesOrRelationsList()"]
        AGGREGATE["distributionEntities()<br/>timeSeriesEntities()"]
        MERGE["mergeEntities()"]
        
        RESOLVE["loadElementsWithDependencies()<br/>inputResolveRefs()"]
        VALIDATE["validateInputCreation()<br/>validateInputUpdate()"]
        ACCESS["userFilterStoreElements()<br/>isUserCanAccessStoreElement()"]
    end
    
    subgraph "Search Engine Layer - database/engine.ts"
        ENGINE_INIT["searchEngineInit()<br/>engine (ElkClient/OpenClient)"]
        INDEX["elIndexElements()<br/>elUpdateElement()"]
        SEARCH["elRawSearch()<br/>elPaginate()"]
        DELETE_EL["elDeleteElements()"]
        AGG["elAggregationCount()<br/>elHistogramCount()"]
        REBUILD["elRebuildRelation()"]
    end
    
    subgraph "Data Stores"
        ES["Elasticsearch/OpenSearch<br/>Indices by entity type"]
        REDIS["Redis<br/>Event Streams"]
    end
    
    DOMAIN --> CREATE
    DOMAIN --> UPDATE
    DOMAIN --> DELETE
    DOMAIN --> LOAD
    DOMAIN --> LIST
    DOMAIN --> AGGREGATE
    DOMAIN --> MERGE
    
    CREATE --> RESOLVE
    UPDATE --> RESOLVE
    CREATE --> VALIDATE
    UPDATE --> VALIDATE
    
    RESOLVE --> ACCESS
    LOAD --> ACCESS
    LIST --> ACCESS
    
    CREATE --> INDEX
    UPDATE --> INDEX
    DELETE --> DELETE_EL
    LOAD --> SEARCH
    LIST --> SEARCH
    AGGREGATE --> AGG
    
    INDEX --> ES
    SEARCH --> ES
    DELETE_EL --> ES
    AGG --> ES
    REBUILD --> ES
    
    CREATE -.->|storeCreateEntityEvent| REDIS
    UPDATE -.->|storeUpdateEvent| REDIS
    DELETE -.->|storeDeleteEvent| REDIS
    MERGE -.->|storeMergeEvent| REDIS
    
    ENGINE_INIT --> ES
```

**Sources:**
- [opencti-platform/opencti-graphql/src/database/engine.ts:1-120]()
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:1-100]()

---

## Search Engine Initialization and Client Selection

OpenCTI supports both Elasticsearch and OpenSearch as the primary data store. The engine initialization dynamically selects the client based on configuration and environment.

### Engine Client Architecture

```mermaid
%% Title: Search Engine Client Selection
graph TB
    CONFIG["Configuration<br/>conf.get('elasticsearch:*')"]
    SELECTOR["engineSelector<br/>auto/elk/opensearch"]
    
    subgraph "Client Selection"
        AUTO["Auto-Detection<br/>searchEngineVersion()"]
        ELK_CLIENT["ElkClient<br/>@elastic/elasticsearch"]
        OPEN_CLIENT["OpenClient<br/>@opensearch-project/opensearch"]
    end
    
    subgraph "Connection Configuration"
        AUTH["Auth: username/password/apiKey<br/>enrichWithRemoteCredentials()"]
        SSL["SSL/TLS: ca certificates<br/>rejectUnauthorized"]
        AWS["AWS SigV4 Signer<br/>AwsSigv4Signer"]
    end
    
    ENGINE["Global engine variable<br/>ElkClient or OpenClient instance"]
    
    FEATURES["Feature Detection<br/>isRuntimeSortingEnable<br/>attachmentProcessorEnabled"]
    
    CONFIG --> SELECTOR
    SELECTOR --> AUTO
    SELECTOR --> ELK_CLIENT
    SELECTOR --> OPEN_CLIENT
    
    AUTO --> ELK_CLIENT
    AUTO --> OPEN_CLIENT
    
    AUTH --> ENGINE
    SSL --> ENGINE
    AWS --> ENGINE
    
    ELK_CLIENT --> ENGINE
    OPEN_CLIENT --> ENGINE
    
    ENGINE --> FEATURES
```

The `searchEngineInit()` function carries out the following steps:

1. Loads configuration from environment and config files (e.g., `conf.get('elasticsearch:*')`).
2. Uses the configuration or auto-detection to determine the Elasticsearch or OpenSearch engine type.
3. Creates the client instance, `ElkClient` for Elasticsearch or `OpenClient` for OpenSearch.
4. Configures authentication (basic auth, API key, or AWS Sigv4 signer).
5. Applies SSL/TLS options and cert validation.
6. Detects engine version to enable runtime features such as the experimental `runtimeFieldObservableValueScript` support.

This initialization enables the API to transparently abstract the concrete search engine used.

**Sources:**
- [opencti-platform/opencti-graphql/src/database/engine.ts:1-120]()

---

## Index Structure and Mapping

OpenCTI employs a multi-index pattern on Elasticsearch/OpenSearch to separate data by entity types and use cases like drafts and inferred data.

### Index Categories and Constants

| Category                      | Constant                             | Description                                  |
|-------------------------------|------------------------------------|----------------------------------------------|
| Domain Object Indices          | `READ_INDEX_STIX_DOMAIN_OBJECTS`   | Domain entities like Campaigns, Threats, etc. |
| Cyber Observable Indices       | `READ_INDEX_STIX_CYBER_OBSERVABLES`| Observable entities like IPs, Files            |
| Core Relationship Indices      | `READ_INDEX_STIX_CORE_RELATIONSHIPS`| Relationships between core entities            |
| Sighting Relationships         | `READ_INDEX_STIX_SIGHTING_RELATIONSHIPS`| Observed relationships                        |
| Meta Relationships             | `READ_INDEX_STIX_META_RELATIONSHIPS`| Metadata relations like markings, created-by |
| Meta Object Indices            | `READ_INDEX_STIX_META_OBJECTS`     | Labels, Markings, External References          |
| Internal Object Indices        | `READ_INDEX_INTERNAL_OBJECTS`      | Internal platform data like Users, Settings    |
| Internal Relationship Indices  | `READ_INDEX_INTERNAL_RELATIONSHIPS`| Internal relations like memberships            |
| Draft Indices                  | `INDEX_DRAFT_OBJECTS`               | Staged user edits and draft data                |

Indices have rollover suffixes (`-000001`) for lifecycle management, e.g. `opencti_stix_domain_objects-000001`.

The middleware uses functions like `inferIndexFromConceptType(entityType)` to resolve which index to query or write to depending on the entity type and context (e.g., draft operations).

### Index Resolution Strategy

```mermaid
%% Title: Index Resolution Strategy
graph LR
    TYPE["Entity Type<br/>(e.g., 'Malware')"]
    INFER["inferIndexFromConceptType()"]
    BASE["Base Index Name<br/>(e.g., 'opencti_stix_domain_objects')"]
    PATTERN["Index Pattern with Suffix<br/>(e.g., 'opencti_stix_domain_objects-000001')"]
    
    READ_INDICES["READ_DATA_INDICES<br/>READ_ENTITIES_INDICES<br/>READ_RELATIONSHIPS_INDICES"]
    WRITE_INDICES["WRITE_PLATFORM_INDICES"]
    
    TYPE --> INFER
    INFER --> BASE
    BASE --> PATTERN
    
    READ_INDICES -.-> PATTERN
    WRITE_INDICES -.-> PATTERN
```

Mappings are defined in attribute schemas linking fields to Elasticsearch types (`keyword`, `text`, `date`, `long`). Draft indices isolate staging data and support filtering via dedicated draft filters.

**Sources:**
- [opencti-platform/opencti-graphql/src/database/engine.ts:15-50]()
- [opencti-platform/opencti-graphql/src/schema/attribute-definition.ts:140-160]()

---

## Middleware CRUD Operations

The middleware encapsulates create, read, update, and delete operations for entities and relationships, combining validation, access control, and atomic event publishing.

### Draft Workspaces and Staging

OpenCTI supports staged changes via a Draft Workspaces domain:

- Draft data is indexed in `INDEX_DRAFT_OBJECTS` allowing users to work on tentative changes without affecting production.
- Key functions like `buildDraftFilter()` in `middlewareLoader` support querying with or without drafts.
- Users can create, patch, remove, and publish drafts with isolated IDs and metadata.

### Attribute and Relation Definitions

- The `InternalEditInput` structure represents patches with keys, values, and operation flags (`replace`, `add`, `remove`).
- The middleware uses strict type definitions for attributes using schema definitions and validates inputs using `validateDataBeforeIndexing()` in the engine.
- Relationship operations validate type constraints and permissions before updating join fields.

### Upsert Logic

The upsert mechanism in `utils/upsert-utils.js` generates attribute updates intelligently by:

- Comparing incoming and existing values
- Considering confidence levels for conditional updates
- Supporting operation modifiers on multi-valued fields (add/remove/replace)
- Aligning temporal fields respecting oldest/newest semantics (e.g., created and modified dates)

This logic prevents overwriting important data with lower-confidence updates and respects STIX conventions.

**Sources:**
- [opencti-platform/opencti-graphql/src/database/middleware.ts:1-201]()
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:1-187]()
- [opencti-platform/opencti-graphql/src/utils/upsert-utils.js:1-130]()
- [opencti-platform/opencti-graphql/src/types/store.d.ts:60-220]()

---

## Query Building and Filtering

OpenCTI's middleware translates high-level filter groups into Elasticsearch query clauses robustly supporting complex boolean logic, nested filtering, and special operators.

### Filter System Architecture

```mermaid
%% Title: Filter Translation Logic
graph TB
    FILTER_GROUP["FilterGroup<br/>mode: 'and' | 'or'"]
    FILTER["Filter[]<br/>key, values, operator, mode"]
    
    BUILD_MUST["buildLocalMustFilter()"]
    GEN_SEARCH["elGenerateFullTextSearchShould()"]
    ESCAPE["specialElasticCharsEscape()"]
    
    ID_SUB["ID_SUBFILTER"]
    REL_TYPE["RELATION_TYPE_SUBFILTER"]
    REGARDING["INSTANCE_REGARDING_OF"]
    
    FILTER_GROUP --> BUILD_MUST
    BUILD_MUST --> ID_SUB
    BUILD_MUST --> REL_TYPE
    BUILD_MUST --> REGARDING
    
    GEN_SEARCH --> ESCAPE
```

- Filters are specified as nested groups with modes (`and`/`or`).
- `buildLocalMustFilter()` converts internal filter representations, handling terms, wildcards, scripts, and nested filters safely.
- To prevent injection errors, `specialElasticCharsEscape()` escapes user-provided input for query strings.
- Special filters like `ID_SUBFILTER` enable optimized lookup on multiple identifiers in composite fields.

### Full-text Search Clauses

- The function `elGenerateFullTextSearchShould(searchString)` generates a list of clauses for multi-field text search and query strings, applying wildcard suffixes and escaping.
- Search logic supports edge cases like URLs and complex punctuation.
- History and activity fields are included conditionally for enriched searching.

### Python Bridge Integration (Pattern Parsing)

OpenCTI utilizes a Python process bridge for advanced STIX pattern parsing and validations (also for YARA/Sigma):

- Commands are sent via message passing to a persistent Python process.
- When unavailable, a Python subprocess is spawned.
- This architecture isolates complex pattern syntax parsing to a specialized component.

**Sources:**
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:10-187]()
- [opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js:1-130]()
- [opencti-platform/opencti-graphql/src/python/pythonBridge.js:1-178]()

---

## Data Loading and Pagination

The middleware-loader provides multiple data access patterns optimized for GraphQL usage.

### Loading Functions

- `elPaginate()` performs cursor-based pagination using Elasticsearch's `search_after` feature.
- `elLoadById()` loads a single entity or relationship by any ID (internal, standard, or alias).
- `pageEntitiesConnection()` and `pageRegardingEntitiesConnection()` deliver paginated lists with filters and sorting.
- Functions support inferences, draft inclusion, and history filtering options.

### Container Resolution Pattern

Containers represent groupings of objects (e.g., investigations, cases). The container domain implements:

- `objects()`: fetches contained entities with optional aggregation of all objects via paginated loops if `all` is specified.
- Counts and distributions for containers are implemented using tailored queries with filters on relationship keys.
- Relies on database middleware-loader functions for efficient querying (`storeLoadById()`, `pageRegardingEntitiesConnection()`).

**Sources:**
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:12-24]()
- [opencti-platform/opencti-graphql/src/domain/container.js:44-108]()

---

## Data Changes Tracking and Embedded Image Management

### Change Tracking for Workflow and History

- Entities keep metadata of attribute changes via a special attributes field tracking update timestamps and source info.
- Draft changes are tracked with detailed patch sets relating to draft workspace context.
- Middleware functions emit event notifications consumed through Redis event streams for platform synchronization and history.

### Markdown Embedded Image Lifecycle

- Markdown fields may embed images with URLs in the `opencti-image://temp/...` namespace for temporary upload.
- The frontend Markdown editor component manages uploads and tracks embedded image references.
- Server middleware finalizes these images on entity save, migrating them to persistent storage.
- Tests validate the lifecycle ensuring no orphaned temporary storage remains and that references are kept consistent.

**Sources:**
- [opencti-platform/opencti-graphql/src/types/store.d.ts:97-120]()
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownFieldBase.tsx:106-121]()
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownField.test.tsx:78-78]()

---

## Performance and Batching

### DataLoader Pattern

To optimize database performance and prevent N+1 query problems:

- The middleware employs `dataloader` batches for common entity load operations.
- Batched queries group multiple IDs in a single Elasticsearch search request.
- Results are cached in memory for the duration of a GraphQL request.

### Aggregation Optimization

- Aggregations such as `elAggregationCount()` and `elHistogramCount()` run efficient counts and time series queries.
- Nested aggregations are supported for relationship distributions (e.g., counts by entity or date).
- The middleware optimizes these calls via pre-calculated filter sets and combined queries, reducing search engine load and improving user experience.

**Sources:**
- [opencti-platform/opencti-graphql/src/database/middleware.ts:3-80]()
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:13-24]()
- [opencti-platform/opencti-graphql/src/database/engine.ts:11-24]()

---

# Mapping from Natural Language Concepts to Code Entities (Diagram 1)

```mermaid
%% Title: Natural Language to Code Entity Space - Middleware & Engine
graph LR
    NL_MW["Natural Language<br/>Database Middleware Layer"]
    NL_SE["Natural Language<br/>Search Engine (Elasticsearch/OpenSearch)"]
    NL_COD["Natural Language<br/>Domain & Container Logic"]

    MW_CORE["Middleware Core<br/>FILE: database/middleware.ts"]
    MW_LOADER["Middleware Loader<br/>FILE: database/middleware-loader.ts"]
    ENGINE_TS["Engine Client<br/>FILE: database/engine.ts"]
    CONTAINER_DOMAIN["Container Domain<br/>FILE: domain/container.js"]

    NL_MW --> MW_CORE
    NL_MW --> MW_LOADER
    NL_SE --> ENGINE_TS
    NL_COD --> CONTAINER_DOMAIN

    MW_CORE --- ENGINE_TS
    MW_LOADER --- ENGINE_TS
    CONTAINER_DOMAIN --- MW_LOADER
```

---

# Mapping from Elasticsearch Management to Middleware Interfaces (Diagram 2)

```mermaid
%% Title: Search Engine Client and Middleware Interaction
graph TB
    ES_CLUSTER["Elasticsearch/OpenSearch Cluster"]
    ENGINE_CLIENT["Engine Client (ElkClient/OpenClient)<br/>FILE: database/engine.ts"]
    INDEXING["Indexing Functions<br/>elIndexElements(), elUpdateElement()"]
    SEARCHING["Search Functions<br/>elRawSearch(), elPaginate()"]
    MIDDLEWARE["Middleware Functions<br/>createEntity(), storeLoadById()<br/>FILE: database/middleware-loader.ts"]
    DOMAIN_LOGIC["Domain Functions<br/>container.js, report.js"]

    ES_CLUSTER --> ENGINE_CLIENT
    ENGINE_CLIENT --> INDEXING
    ENGINE_CLIENT --> SEARCHING
    MIDDLEWARE --> INDEXING
    MIDDLEWARE --> SEARCHING
    DOMAIN_LOGIC --> MIDDLEWARE
```

---

This page documents the database middleware and search engine integration in full detail, explaining how OpenCTI abstracts data operations from Elasticsearch/OpenSearch, implements query building, indexing, data loading, and tracks data changes. It presents key interface points, data flow, and relevant classes and functions as documented in the codebase.

**Sources Summary:**
- [opencti-platform/opencti-graphql/src/database/engine.ts]()
- [opencti-platform/opencti-graphql/src/database/middleware-loader.ts]()
- [opencti-platform/opencti-graphql/src/domain/container.js]()
- [opencti-platform/opencti-graphql/src/utils/upsert-utils.js]()
- [opencti-platform/opencti-graphql/src/database/middleware.ts]()
- [opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js]()
- [opencti-platform/opencti-graphql/src/python/pythonBridge.js]()
- [opencti-platform/opencti-graphql/src/types/store.d.ts]()
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownFieldBase.tsx]()
- [opencti-platform/opencti-front/src/components/fields/markdownField/MarkdownField.test.tsx]()

---

# Page: Redis Event Streaming

# Redis Event Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/Root.tsx](opencti-platform/opencti-front/src/private/components/settings/users/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/UserCreation.jsx](opencti-platform/opencti-front/src/private/components/settings/users/UserCreation.jsx)
- [opencti-platform/opencti-graphql/src/database/cache.ts](opencti-platform/opencti-graphql/src/database/cache.ts)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/cacheManager.ts](opencti-platform/opencti-graphql/src/manager/cacheManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/user/user-domain.ts](opencti-platform/opencti-graphql/src/modules/user/user-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/cache-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/cache-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-customField-sync-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-customField-sync-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-reset-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-reset-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-subscriptions-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/cacheManager-subscriptions-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/user-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/user-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/databaseCacheMock.ts](opencti-platform/opencti-graphql/tests/utils/databaseCacheMock.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

This document covers Redis Streams as the central event bus in OpenCTI, implemented via `ioredis` and custom stream handlers. Redis Streams distribute data mutation events (`create`, `update`, `delete`, `merge`) to multiple asynchronous consumers, including the Server-Sent Events (SSE) middleware for real-time client updates and background manager services (such as history logging, rule evaluation, and notifications). Additionally, this document details the Redis Pub/Sub architecture used for cross-node cache synchronization and distributed locking via Redlock.

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-75]()

---

## Stream Architecture

OpenCTI utilizes three primary Redis Streams, prefixed and configured for different subsystems:

| Stream Name | Constant / Reference | Purpose |
|------------|----------------------|---------|
| `opencti_stream.opencti` | `LIVE_STREAM_NAME` [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:41-41]() | Main knowledge event stream capturing all data mutations |
| `opencti_stream.notification` | `NOTIFICATION_STREAM_NAME` [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:46-46]() | Notification events triggered after rule/filter matching |
| `opencti_stream.activity` | `ACTIVITY_STREAM_NAME` | Audit trail and user activity log events |

```mermaid
graph TB
    sub-config["Configuration Space"]
    PREFIX["REDIS_PREFIX<br/>(conf.get)"] --> MAIN["LIVE_STREAM_NAME<br/>'stream.opencti'"]
    PREFIX --> NOTIF["NOTIFICATION_STREAM_NAME<br/>'stream.notification'"]
    PREFIX --> ACTIVITY["ACTIVITY_STREAM_NAME<br/>'stream.activity'"]

    sub-code["Code Entity Space"]
    MAIN --> SSE["createStreamProcessor()<br/>(graphql/sseMiddleware.js)"]
    MAIN --> HIST["historyManager.ts<br/>(buildHistoryElementsFromEvents)"]
    MAIN --> RULE["ruleManager.ts<br/>(getManagerInfo)"]
    MAIN --> NOTIFMGR["notificationManager.ts<br/>(getNotifications)"]
    NOTIF --> PUBMGR["publisherManager.ts<br/>(processNotificationData)"]
```

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:6-6](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:44-49](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:41-45]()

---

## Event Publishing

### Publishing Pipeline

Data mutations performed in the database middleware layer generate standardized events that are pushed into Redis Streams.

```mermaid
sequenceDiagram
    participant MW as "Database Middleware<br/>(database/middleware)"
    participant Redis as "Redis Client<br/>(pushToStream)"
    participant Stream as "LIVE_STREAM_NAME"
    participant Consumer as "createStreamProcessor"

    MW->>MW: "Mutate Data (create/update/delete)"
    MW->>Redis: "pushToStream(event, opts)"
    Redis->>Redis: "mapJSToStream(event)"
    Redis->>Stream: "XADD stream * fields..."
    Stream->>Consumer: "Stream entry available"
```

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:509-524](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:63-72]()

### Event Publication Functions

The platform exposes helper functions to commit specific event types to the stream:
- `storeCreateEntityEvent` / `storeCreateRelationEvent` (`EVENT_TYPE_CREATE`) [opencti-platform/opencti-graphql/src/database/utils.ts:12-16]()
- `storeUpdateEvent` (`EVENT_TYPE_UPDATE`) [opencti-platform/opencti-graphql/src/database/utils.ts:16-16]()
- `storeDeleteEvent` (`EVENT_TYPE_DELETE`) [opencti-platform/opencti-graphql/src/database/utils.ts:13-13]()
- `storeMergeEvent` (`EVENT_TYPE_MERGE`) [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:13-13]()

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:613-682](), [opencti-platform/opencti-graphql/src/database/utils.ts:11-26]()

---

## Event Structure

### Event Envelope Format

Events serialized into Redis Streams follow a strict versioned envelope structure (`StreamDataEvent`):

```mermaid
graph TB
    ENV["StreamDataEvent"] --> VER["version: EVENT_CURRENT_VERSION<br/>(e.g., v5)"]
    ENV --> TYP["type: create | update | delete | merge"]
    ENV --> SCP["scope: external | internal"]
    ENV --> MSG["message: string"]
    ENV --> ORG["origin: UserOrigin"]
    ENV --> DAT["data: StixObject"]
    ENV --> CTX["context: object<br/>(patch, reverse_patch, sources)"]
```

Sources: [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:63-72](), [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:58-63]()

---

## Stream Consumption

### Stream Processor

Consumers leverage `createStreamProcessor` to poll Redis Streams using `XREAD` blocks. It abstracts batching, error recovery, and consumer group coordination.

```mermaid
graph TB
    CSP["createStreamProcessor()"] --> OPTS["Options:<br/>- withInternal<br/>- bufferTime<br/>- autoReconnect<br/>- streamName"]
    CSP --> PROC["StreamProcessor"]
    PROC --> START["start(fromEventId)"]
    PROC --> LOOP["XREAD Processing Loop"]
    LOOP --> BATCH["Fetch Stream Batch"]
    BATCH --> CB["Invoke Callback(events)"]
```

Sources: [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:7-8](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:5-6](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:4-6]()

---

## SSE Broadcasting

The Server-Sent Events (SSE) middleware bridges Redis Stream data to live web clients via HTTP connections.

### SSE Request Flow

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant SSE as "sseMiddleware.js"
    participant Auth as "authenticate()"
    participant Proc as "createStreamProcessor"
    participant Redis as "Redis Stream"

    Client->>SSE: "GET /stream/{id}"
    SSE->>Auth: "createAuthenticatedContext(req, res)"
    Auth-->>SSE: "req.user & capabilities"
    SSE->>Proc: "start(fromEventId)"
    Proc->>Redis: "XREAD"
    Redis-->>Proc: "Batch of events"
    Proc->>SSE: "onEvents(events)"
    SSE->>SSE: "isStixMatchFilterGroup()"
    SSE->>Client: "sendEvent(eventId, topic, event)"
```

Sources: [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-146](), [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:540-570]()

### Dependency Resolution

To prevent dangling references on the client side, `resolveAndPublishDependencies` extracts embedded STIX relationships using `stixRefsExtractor()` and loads missing references via `storeLoadByIdsWithRefs()`.

Sources: [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:37-41](), [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:401-438]()

---

## Cache Manager and Synchronization

The `CacheManager` maintains an in-memory cache of configuration and metadata entities. To keep multiple API cluster nodes synchronized, it publishes invalidation and update notifications through Redis Pub/Sub channels.

### Synchronization Channels and Flow

```mermaid
graph LR
    API1["API Node 1"] -->|"Entity Mutation"| ES["Elasticsearch"]
    API1 -->|"publish(EDITS_TOPIC)"| PUB["Redis Pub/Sub"]
    PUB -->|"Broadcast message"| API2["API Node 2"]
    API2 -->|"refreshLocalCacheForEntity()"| CACHE["In-Memory Cache"]
```

Synchronized entities include `ENTITY_TYPE_SETTINGS`, `ENTITY_TYPE_USER`, `ENTITY_TYPE_MARKING_DEFINITION`, `ENTITY_TYPE_STREAM_COLLECTION`, and `ENTITY_TYPE_TRIGGER`.

Sources: [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:12-28](), [opencti-platform/opencti-graphql/src/database/redis.ts:19-21]()

---

## Redis Client Implementation

OpenCTI uses `ioredis` supporting Standalone, Sentinel, and Cluster deployment topologies [opencti-platform/opencti-graphql/src/database/redis.ts:1-127]().

### Specialized Clients

To avoid request queue congestion, distinct clients are initialized in `initializeRedisClients()`:
- `base`: General metadata, database operations, and state tracking.
- `xrange`: Dedicated for blocking stream reads (`XREAD`).
- `lock`: Dedicated exclusively to distributed locking via Redlock [opencti-platform/opencti-graphql/src/database/redis.ts:136-148]().
- `pubsub`: Combines publisher/subscriber sockets for cache sync.

### Distributed Locking (Redlock)

Critical singleton background tasks (such as `taskManager`, `ruleManager`, and `historyManager`) utilize the `@sesamecare-oss/redlock` library via the `lock` client to ensure exclusive execution across clustered instances.

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:3-9](), [opencti-platform/opencti-graphql/src/manager/taskManager.js:5-5]()

---

# Page: Manager Services

# Manager Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend.instructions.md](.github/instructions/backend.instructions.md)
- [.github/instructions/backend/patterns/logging-levels.md](.github/instructions/backend/patterns/logging-levels.md)
- [.github/instructions/code-review.instructions.md](.github/instructions/code-review.instructions.md)
- [client-python/pycti/api/opencti_api_work.py](client-python/pycti/api/opencti_api_work.py)
- [docs/docs/deployment/advanced/clustering.md](docs/docs/deployment/advanced/clustering.md)
- [docs/docs/development/connectors.md](docs/docs/development/connectors.md)
- [docs/docs/development/platform.md](docs/docs/development/platform.md)
- [docs/docs/development/python.md](docs/docs/development/python.md)
- [docs/docs/reference/usage-telemetry.md](docs/docs/reference/usage-telemetry.md)
- [docs/docs/usage/assets/suggested-mapping.png](docs/docs/usage/assets/suggested-mapping.png)
- [opencti-platform/opencti-dev/README.md](opencti-platform/opencti-dev/README.md)
- [opencti-platform/opencti-dev/docker-compose.yml](opencti-platform/opencti-dev/docker-compose.yml)
- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/file-search.js](opencti-platform/opencti-graphql/src/database/file-search.js)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/file.js](opencti-platform/opencti-graphql/src/domain/file.js)
- [opencti-platform/opencti-graphql/src/domain/indexedFile.ts](opencti-platform/opencti-graphql/src/domain/indexedFile.ts)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/clusterManager.ts](opencti-platform/opencti-graphql/src/manager/clusterManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts](opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts](opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts](opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts](opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts)
- [opencti-platform/opencti-graphql/src/manager/managerModule.ts](opencti-platform/opencti-graphql/src/manager/managerModule.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts](opencti-platform/opencti-graphql/src/manager/telemetryManager.ts)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts](opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/resolvers/file.js](opencti-platform/opencti-graphql/src/resolvers/file.js)
- [opencti-platform/opencti-graphql/src/resolvers/indexedFile.js](opencti-platform/opencti-graphql/src/resolvers/indexedFile.js)
- [opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts](opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/telemetryTags-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/telemetryTags-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)
- [scripts/ci/docker-compose.yml](scripts/ci/docker-compose.yml)

</details>



## Purpose and Scope

Manager Services are background processes that run continuously within the OpenCTI GraphQL backend to perform automated system tasks [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](). These services consume events from Redis Streams, coordinate through distributed locks via Redlock, and execute operations such as audit logging, rule inference, notification delivery, platform synchronization, connector lifecycle management, data expiration, indicator decay, file indexing, telemetry collection, data sanity checks, hub registration, and PIR (Priority Intelligence Requirements) processing [opencti-platform/opencti-graphql/src/manager/historyManager.ts:33-35](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:48-52](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:30-31](). Coordination is handled via the `managerModule` framework, which provides a unified interface for manager lifecycle management [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50]().

This document covers the architecture, implementation, and coordination mechanisms of the History Manager, Rule Manager, Publisher Manager, Activity Manager, Sync Manager, Connector Manager, Expired Manager, Indicator Decay Manager, Telemetry Manager, File Index Manager, Data Sanity Manager, Hub Registration Manager, PIR Managers, and the manager module framework.

Sources: [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:33-35](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:48-52](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:30-31]()

---

## Manager Services Architecture

Manager Services operate as independent processes that share common patterns for stream consumption, lock-based coordination, and scheduled execution [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50]().

### High-Level Manager Coordination

Title: "Manager Coordination and Data Flow"
```mermaid
graph TB
    subgraph "Event Sources"
        STREAM["REDIS_STREAM_NAME<br/>Knowledge events"]
        NOTIF_STREAM["NOTIFICATION_STREAM_NAME<br/>Notification events"]
        ACTIVITY_STREAM["ACTIVITY_STREAM_NAME<br/>Activity events"]
    end
    
    subgraph "Lock-Based Managers"
        HISTORY["History Manager<br/>historyManager.ts<br/>HISTORY_ENGINE_KEY"]
        RULE["Rule Manager<br/>ruleManager.ts<br/>RULE_ENGINE_KEY"]
        ACTIVITY["Activity Listener<br/>activityListener.ts<br/>EE Audit"]
        PUBLISHER["Publisher Manager<br/>publisherManager.ts<br/>PUBLISHER_ENGINE_KEY"]
        SYNC["Sync Manager<br/>syncManager.js<br/>SYNC_MANAGER_KEY"]
        CONNECTOR["Connector Manager<br/>connectorManager.js<br/>CONNECTOR_MANAGER_KEY"]
        EXPIRED["Expired Manager<br/>expiredManager.js<br/>EXPIRED_MANAGER_KEY"]
        TELEMETRY["Telemetry Manager<br/>telemetryManager.ts<br/>TELEMETRY_MANAGER_KEY"]
    end
    
    subgraph "Coordination Infrastructure"
        REDIS_LOCK["lockResources<br/>master-lock.ts"]
        STREAM_PROC["createStreamProcessor<br/>stream-handler.ts"]
        SCHEDULER["setIntervalAsync<br/>set-interval-async"]
    end
    
    subgraph "Output Systems"
        ES_HISTORY["INDEX_HISTORY<br/>Audit logs"]
        ES_RULES["Elasticsearch<br/>Inferred entities"]
        EMAIL["SMTP<br/>Email delivery"]
        WEBHOOK["HTTP<br/>Webhook delivery"]
        UI_NOTIF["Elasticsearch<br/>UI notifications"]
        OTLP["OpenTelemetry<br/>Metrics Export"]
    end
    
    STREAM --> HISTORY
    STREAM --> RULE
    ACTIVITY_STREAM --> ACTIVITY
    NOTIF_STREAM --> PUBLISHER
    
    HISTORY --> REDIS_LOCK
    RULE --> REDIS_LOCK
    PUBLISHER --> REDIS_LOCK
    SYNC --> REDIS_LOCK
    CONNECTOR --> REDIS_LOCK
    EXPIRED --> REDIS_LOCK
    TELEMETRY --> REDIS_LOCK
    
    HISTORY --> STREAM_PROC
    RULE --> STREAM_PROC
    PUBLISHER --> STREAM_PROC
    
    SYNC --> SCHEDULER
    CONNECTOR --> SCHEDULER
    EXPIRED --> SCHEDULER
    TELEMETRY --> SCHEDULER
    
    HISTORY --> ES_HISTORY
    RULE --> ES_RULES
    PUBLISHER --> EMAIL
    PUBLISHER --> WEBHOOK
    PUBLISHER --> UI_NOTIF
    TELEMETRY --> OTLP
    ACTIVITY --> ES_HISTORY
```

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:33-35](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:48-52](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:30-31](), [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:31-33]()

### Common Manager Patterns

All manager services follow a standard initialization and lifecycle pattern governed by `managerModule.ts`. They use `lockResources` from the master lock system to ensure only a single instance of a manager executes across a cluster [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:6-9]().

Title: "Manager Lifecycle Pattern"
```mermaid
graph LR
    subgraph "Manager Lifecycle"
        INIT["registerManager<br/>managerModule.ts"]
        START["start<br/>Begin scheduling"]
        HANDLER["HandlerFunction<br/>Lock + Execute"]
        LOCK["lockResources<br/>master-lock.ts"]
        PROCESS["ProcessingLogic<br/>Stream or scheduled"]
        UNLOCK["unlock<br/>Release resources"]
        SHUTDOWN["shutdown<br/>Clean termination"]
    end
    
    INIT --> START
    START --> HANDLER
    HANDLER --> LOCK
    LOCK --> PROCESS
    PROCESS --> UNLOCK
    START --> SHUTDOWN
```

Sources: [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](), [opencti-platform/opencti-graphql/src/manager/connectorManager.js:102-130](), [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:9-10]()

---

## Manager Module Framework

The Manager Module framework (`managerModule.ts`) acts as the central registry and orchestrator for all background services in OpenCTI [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](). It handles application startup sequencing, configuration validation per manager, and graceful shutdown handling [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50](). Each background service registers its start and stop callbacks with the module framework, ensuring that dependencies are initialized in the correct order before stream processing or scheduled intervals begin [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50]().

Sources: [opencti-platform/opencti-graphql/src/manager/managerModule.ts:1-50]()

---

## History Manager

The History Manager consumes events from the main knowledge Redis stream and converts them into audit log entries indexed in the `INDEX_HISTORY` Elasticsearch index [opencti-platform/opencti-graphql/src/manager/historyManager.ts:8](). It tracks knowledge events including creations, updates, merges, and deletions, and preserves visibility restrictions by including `object_marking_refs` and `granted_refs_ids` with each history record [opencti-platform/opencti-graphql/src/manager/historyManager.ts:153-157]().

### Key Functions

- `buildHistoryElementsFromEvents`: Converts Redis stream events into `HistoryData` entities, adding metadata such as timestamps, user IDs, PIR context, granted refs, markings, and history patch changes for audit trails [opencti-platform/opencti-graphql/src/manager/historyManager.ts:143-238]().
- `resolveGrantedRefsIds`: For legacy events missing `granted_refs_ids`, resolves organization standard IDs to internal IDs for access control consistency [opencti-platform/opencti-graphql/src/manager/historyManager.ts:71-94]().
- `generatePirContextData`: Extracts PIR-related metadata from event payloads including PIR IDs and scores to associate intelligence requirements with history entries [opencti-platform/opencti-graphql/src/manager/historyManager.ts:96-141]().

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:1-240]()

---

## Rule Manager

The Rule Manager applies inference rules to incoming knowledge data via events on the Redis stream, enabling automatic relationship enrichment or deletion based on business logic [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:11-14](). It listens for create, update, merge, and delete events [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:11-14]().

### Implementation Details

- Rules have defined scopes (entity types, attributes) and conditions. When an event matches a rule's filter scope as evaluated by `isMatchRuleFilters`, the rule is triggered [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-157]().
- Rule handlers can invoke `.insert()` to create inferred relationships or `.clean()` to remove obsolete inferences [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-157]().
- Events are tracked with `lastEventId` state stored in Redis for consistent continuation after restarts [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-157]().
- Merges are handled through internal event generation so related entities' rules are updated [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:74-88]().

Sources: [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-157]()

---

## Publisher Manager

The Publisher Manager delivers notifications generated by the platform to users via several channels including UI notifications, emails, and webhooks [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:114-171]().

### Notification Delivery

- **UI Notifications**: Uses `handleUINotification` which wraps around the core `addNotification` function to persist notifications into the platform database for frontend display [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:114-140]().
- **Email Notifications**: Supports both customizable templates with `handleEmailNotification` and simplified standard emails with `handleSimplifiedEmailNotification`, utilizing SMTP integration [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:142-186]().
- **Webhook Notifications**: External webhook receivers are supported by sending HTTP POST requests with event payloads using `getHttpClient` [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:38-40]().

### Features

- Supports buffering of notifications to batch and throttle delivery with configurable timing via `PUBLISHER_ENABLE_BUFFERING` and `PUBLISHER_BUFFERING_SECONDS` [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:49-50]().

Sources: [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-200]()

---

## Sync Manager

The Sync Manager enables synchronization of knowledge between distinct OpenCTI platform instances by consuming server-sent events (SSE) from remote instances and applying patches locally [opencti-platform/opencti-graphql/src/manager/syncManager.js:115-134]().

### Streaming and Transformation

- Implements `streamEvents` async generator which parses the raw HTTP SSE stream using the `eventsource-parser` library to yield discrete events [opencti-platform/opencti-graphql/src/manager/syncManager.js:115-134]().
- Uses data transformation utilities to handle payload enrichment, including fetching and embedding file contents for synced entities to support downstream processing by workers [opencti-platform/opencti-graphql/src/manager/syncManager.js:129-153]().
- Resolves remote storage URIs to local accessible paths with `buildSyncStorageFetchUri`, supporting embedded markdown image handling and URL normalization [opencti-platform/opencti-graphql/src/manager/syncManager.js:53-102]().

Sources: [opencti-platform/opencti-graphql/src/manager/syncManager.js:1-161]()

---

## Connector Manager

The Connector Manager oversees the lifecycle of ingestion works produced by various connectors, ensuring stale works are closed and completed works are cleaned from storage [opencti-platform/opencti-graphql/src/manager/connectorManager.js:13-16]().

### Core Responsibilities

- **Close Old Works**: The `closeOldWorks` function scans works in statuses `wait` or `progress` and promotes them to `complete` if a more recent status is available, preventing stale work blocking progress [opencti-platform/opencti-graphql/src/manager/connectorManager.js:22-73]().
- **Deletion of Completed Works**: Via `deleteCompletedWorks`, it purges works from Elasticsearch and Redis older than the configured work range to maintain storage hygiene [opencti-platform/opencti-graphql/src/manager/connectorManager.js:75-100]().

Sources: [opencti-platform/opencti-graphql/src/manager/connectorManager.js:1-100]()

---

## Expired Manager

The Expired Manager periodically evaluates entities against expiration criteria (such as valid-until dates or TTL settings) and marks them as expired or archived within the database [opencti-platform/opencti-graphql/src/manager/expiredManager.js:1-50](). It relies on scheduled intervals protected by Redlock to prevent duplicate execution across cluster nodes [opencti-platform/opencti-graphql/src/manager/expiredManager.js:1-50]().

Sources: [opencti-platform/opencti-graphql/src/manager/expiredManager.js:1-50]()

---

## Indicator Decay Manager

The Indicator Decay Manager processes scoring decay rules (`ENTITY_TYPE_DECAY_RULE`) associated with indicators, lowering confidence or score values over time based on inactivity or age [opencti-platform/opencti-graphql/src/utils/access.ts:81](), [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100](). It updates Elasticsearch indices to reflect decayed indicator scores [opencti-platform/opencti-graphql/src/utils/access.ts:81]().

Sources: [opencti-platform/opencti-graphql/src/utils/access.ts:81](), [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()

---

## File Index Manager

The File Index Manager scans file storage paths (`import/`) based on manager configurations (`FILE_INDEX_MANAGER`), parses supported MIME types, extracts text content, and indexes files for searchability and automated ingestion triggers [opencti-platform/opencti-graphql/src/domain/file.js:27-45](), [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-50]().

Sources: [opencti-platform/opencti-graphql/src/domain/file.js:27-45](), [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-50]()

---

## Data Sanity, Hub Registration, and PIR Managers

- **Data Sanity Manager**: Runs periodic validation checks on database records to detect and repair orphaned relations, index mismatches, or schema inconsistencies [opencti-platform/opencti-graphql/src/utils/access.ts:88]().
- **Hub Registration Manager**: Handles secure communication with the Filigran XTM Hub for license verification, telemetry reporting, and platform registration [opencti-platform/opencti-graphql/src/utils/access.ts:87](), [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts:1-50]().
- **PIR Managers**: Process Priority Intelligence Requirements criteria, evaluating incoming stream events against defined intelligence objectives and scoring matched entities [opencti-platform/opencti-graphql/src/utils/access.ts:86](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:96-141]().

Sources: [opencti-platform/opencti-graphql/src/utils/access.ts:86-88](), [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts:1-50](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:96-141]()

---

## Telemetry Manager

The Telemetry Manager collects extensive usage and operational metrics from the platform and exports them to OpenTelemetry (OTLP) endpoints or local files for analytics and monitoring [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:1-15]().

### Metric Collection

It tracks counters and gauges including:

- Natural Language Query counts (`nlqQueryCount`)
- Number of active connectors (`activeConnectorsCount`)
- User login events and service account transformations
- Background task counts and email sent statistics

Metrics are buffered and persisted in Redis via `redisSetTelemetryAdd` and exported on schedule using OTLP or file exports [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:74-131](), [opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts:1-100]().

Sources: [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:1-131](), [opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts:1-100]()

---

## Cache Manager and Synchronization

The Cache Manager keeps local runtime caches synchronized with the global platform state [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:62-64](). It listens on Redis Pub/Sub topics for cache invalidation and update notices: `ADDS_TOPIC`, `EDITS_TOPIC`, and `DELETES_TOPIC` [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:62-64]().

### Cached Entities

Key entities cached locally include:

- Settings (`ENTITY_TYPE_SETTINGS`), Users (`ENTITY_TYPE_USER`) [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()
- Notification Triggers (`ENTITY_TYPE_TRIGGER`), Notifiers (`ENTITY_TYPE_NOTIFIER`) [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()
- Decay Rules (`ENTITY_TYPE_DECAY_RULE`) [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()
- Playbooks (`ENTITY_TYPE_PLAYBOOK`), Stream Collections (`ENTITY_TYPE_STREAM_COLLECTION`) [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()
- Priority Intelligence Requirements (`ENTITY_TYPE_PIR`) [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()

Sources: [opencti-platform/opencti-graphql/src/manager/cacheManager.ts:1-100]()

---

## Infrastructure and Coordination

### Redis Stream Consumption

All manager services utilize a common stream consumption utility provided by `createStreamProcessor` (in `stream-handler.ts`) which manages backpressure, XREAD stream requests, and cursor management on configured Redis streams [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:7]().

### Distributed Locking

To ensure single execution of manager tasks in a multi-node deployment, each manager acquires a distributed lock via `lockResources` implemented with Redlock over Redis clients [opencti-platform/opencti-graphql/src/database/redis.ts:3](). Locks are acquired on known keys such as `HISTORY_ENGINE_KEY`, `RULE_ENGINE_KEY`, or `SYNC_MANAGER_KEY` to control execution exclusivity [opencti-platform/opencti-graphql/src/manager/historyManager.ts:33](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:30]().

### Activity Listener (Enterprise Edition)

The Activity Listener is an Enterprise Edition-specific manager that logs detailed user interactions such as logins, reads, mutations, downloads, and imports [opencti-platform/opencti-graphql/src/manager/activityListener.ts:40-108](). It processes recorded `UserAction` events, sanitizes sensitive inputs using configured redaction rules, and stores them in the activity stream for auditing [opencti-platform/opencti-graphql/src/manager/activityListener.ts:40-108]().

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:1-130](), [opencti-platform/opencti-graphql/src/manager/activityListener.ts:1-108]()

---

## Mapping Natural Language Space to Code Entity Space

### Manager Services and Locks

Title: "Manager Services Code Mapping"
```mermaid
graph TB
    HISTORY_MGR["History Manager"] --> LOCK_HIST["HISTORY_ENGINE_KEY<br/>lockResources"]
    RULE_MGR["Rule Manager"] --> LOCK_RULE["RULE_ENGINE_KEY<br/>lockResources"]
    PUB_MGR["Publisher Manager"] --> LOCK_PUB["PUBLISHER_ENGINE_KEY<br/>lockResources"]
    SYNC_MGR["Sync Manager"] --> LOCK_SYNC["SYNC_MANAGER_KEY<br/>lockResources"]
    CONN_MGR["Connector Manager"] --> LOCK_CONN["CONNECTOR_MANAGER_KEY<br/>lockResources"]
    EXP_MGR["Expired Manager"] --> LOCK_EXP["EXPIRED_MANAGER_KEY<br/>lockResources"]
    TEL_MGR["Telemetry Manager"] --> LOCK_TEL["TELEMETRY_MANAGER_KEY<br/>lockResources"]
    
    LOCK_HIST --> FILE_HIST["historyManager.ts"]
    LOCK_RULE --> FILE_RULE["ruleManager.ts"]
    LOCK_PUB --> FILE_PUB["publisherManager.ts"]
    LOCK_SYNC --> FILE_SYNC["syncManager.js"]
    LOCK_CONN --> FILE_CONN["connectorManager.js"]
    LOCK_EXP --> FILE_EXP["expiredManager.js"]
    LOCK_TEL --> FILE_TEL["telemetryManager.ts"]
```

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:33-35](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:48-52](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:30-31](), [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:31-33]()

### Event Streams and Manager Processors

Title: "Stream Event Processors Code Mapping"
```mermaid
graph LR
    REDIS_STREAM["Redis Streams"] --> PROC_HIST["historyManager<br/>createStreamProcessor"]
    REDIS_STREAM --> PROC_RULE["ruleManager<br/>createStreamProcessor"]
    NOTIF_STREAM["Notification Stream"] --> PROC_PUB["publisherManager<br/>streamProcessor"]
    ACTIVITY_STREAM["Activity Stream"] --> PROC_ACT["activityListener<br/>UserActionListener"]

    PROC_HIST --> ES_HIST["INDEX_HISTORY<br/>elIndexElements"]
    PROC_RULE --> ELASTIC_RULES["Elasticsearch<br/>elList"]
    PROC_PUB --> EMAIL["sendMail"]
    PROC_PUB --> WEBHOOK["getHttpClient"]
    PROC_PUB --> UI_NOTIF["addNotification"]
    PROC_TEL --> OTLP["TelemetryMeterManager"]
```

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:1-240](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-157](), [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-200](), [opencti-platform/opencti-graphql/src/manager/activityListener.ts:1-108]()

---

## References

- History Manager: `opencti-platform/opencti-graphql/src/manager/historyManager.ts`
- Rule Manager: `opencti-platform/opencti-graphql/src/manager/ruleManager.ts`
- Publisher Manager: `opencti-platform/opencti-graphql/src/manager/publisherManager.ts`
- Sync Manager: `opencti-platform/opencti-graphql/src/manager/syncManager.js`
- Connector Manager: `opencti-platform/opencti-graphql/src/manager/connectorManager.js`
- Telemetry Manager: `opencti-platform/opencti-graphql/src/manager/telemetryManager.ts`
- Cache Manager: `opencti-platform/opencti-graphql/src/manager/cacheManager.ts`
- Activity Listener: `opencti-platform/opencti-graphql/src/manager/activityListener.ts`
- Expired Manager: `opencti-platform/opencti-graphql/src/manager/expiredManager.js`
- File Index Manager: `opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts`
- Hub Registration Manager: `opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts`
- Master Lock: `opencti-platform/opencti-graphql/src/lock/master-lock.ts`
- Stream Handler: `opencti-platform/opencti-graphql/src/database/stream/stream-handler.ts`
- Redis Client and Locking: `opencti-platform/opencti-graphql/src/database/redis.ts`
- Manager Module Framework: `opencti-platform/opencti-graphql/src/manager/managerModule.ts`

---

# Page: File Storage System

# File Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/reference/usage-telemetry.md](docs/docs/reference/usage-telemetry.md)
- [opencti-platform/opencti-front/src/components/Breadcrumbs.tsx](opencti-platform/opencti-front/src/components/Breadcrumbs.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Sync.tsx](opencti-platform/opencti-front/src/private/components/data/Sync.tsx)
- [opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx](opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx](opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/database/file-search.js](opencti-platform/opencti-graphql/src/database/file-search.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/domain/file.js](opencti-platform/opencti-graphql/src/domain/file.js)
- [opencti-platform/opencti-graphql/src/domain/indexedFile.ts](opencti-platform/opencti-graphql/src/domain/indexedFile.ts)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/manager/clusterManager.ts](opencti-platform/opencti-graphql/src/manager/clusterManager.ts)
- [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts](opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts)
- [opencti-platform/opencti-graphql/src/manager/managerModule.ts](opencti-platform/opencti-graphql/src/manager/managerModule.ts)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts](opencti-platform/opencti-graphql/src/manager/telemetryManager.ts)
- [opencti-platform/opencti-graphql/src/resolvers/file.js](opencti-platform/opencti-graphql/src/resolvers/file.js)
- [opencti-platform/opencti-graphql/src/resolvers/indexedFile.js](opencti-platform/opencti-graphql/src/resolvers/indexedFile.js)
- [opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts](opencti-platform/opencti-graphql/src/telemetry/TelemetryMeterManager.ts)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/telemetryTags-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/telemetryTags-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)

</details>



## Purpose and Scope

The File Storage System manages the storage, secure upload, retrieval, and indexing of files within the OpenCTI platform. It supports handling various file types, notably STIX bundles, reports, artifacts, and other attachments associated with threat intelligence data [opencti-platform/opencti-graphql/src/resolvers/file.js:1-41]().

Using S3-compatible storage (e.g., MinIO) as the backend and Elasticsearch/OpenSearch for content indexing, this system ensures efficient storage, searchability, and fine-grained access control over files [opencti-platform/opencti-graphql/src/domain/file.js:1-152](). This page explains the system’s implementation details, data flows, and critical functions/classes across file storage, file metadata handling, indexing, artifact processing, and access control.

Sources: [opencti-platform/opencti-graphql/src/resolvers/file.js:1-41](), [opencti-platform/opencti-graphql/src/domain/file.js:1-152]()

---

## Architecture Overview

The file storage system is layered, integrating storage, indexing, GraphQL resolvers, domain logic, and background managers.

### Core Components Architecture

```mermaid
graph TB
    subgraph "GraphQL API Layer"
        fileResolvers["fileResolvers"] 
    end
    
    subgraph "Domain Layer" 
        fileDomain["fileDomain"]
        documentDomain["documentDomain"]
    end
    
    subgraph "Database Layer"
        fileStorage["fileStorage"]
        fileSearch["fileSearch"]
    end
    
    subgraph "Background Processing"
        fileIndexManager["fileIndexManager"]
    end
    
    subgraph "External Storage"
        minioS3["MinIOS3Backend"]
        elasticsearch["ElasticsearchEngine"]
    end
    
    fileResolvers --> fileDomain
    fileDomain --> fileStorage
    fileDomain --> documentDomain
    fileDomain --> fileIndexManager
    documentDomain --> elasticsearch
    fileStorage --> minioS3
    fileSearch --> elasticsearch
    fileIndexManager --> fileSearch
    fileIndexManager --> fileStorage
```

This architecture illustrates the flow starting at GraphQL resolvers (`fileResolvers`), moving through domain logic (`file.js`), stored in S3-compatible backend (`raw-file-storage.ts`), with file content indexed for search in Elasticsearch (`file-search.js`). The `fileIndexManager` service orchestrates periodic indexing asynchronously [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:70-109]().

Sources: [opencti-platform/opencti-graphql/src/resolvers/file.js:1-41](), [opencti-platform/opencti-graphql/src/domain/file.js:1-152](), [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-149](), [opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts:1-150](), [opencti-platform/opencti-graphql/src/database/file-search.js:1-292]()

---

## Storage Backend Configuration

OpenCTI uses a MinIO or AWS S3-compatible service for file storage. The configuration includes endpoint, port, bucket name, region, SSL use, and credential mechanisms.

### Storage Client Initialization

The storage client initialization process in `raw-file-storage.ts` builds credentials, instantiates an S3 client, and verifies bucket existence, creating it if missing [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts:1-150]():

```mermaid
graph LR
    A["storageInit"] --> B["initializeFileStorageClient"]
    B --> C["buildCredentialProvider"]
    C --> D{"useAwsRole"}
    D -- Yes --> E["defaultProvider"]
    D -- No --> F["enrichWithRemoteCredentials"]
    E --> G["newS3Client"]
    F --> G
    G --> H["initializeBucket"]
    H --> I["HeadBucketCommand"]
    I --> J{"BucketExists"}
    J -- No --> K["CreateBucketCommand"]
    J -- Yes --> L["ReadyState"]
    K --> L
```

- Credential resolution adapts to the environment [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts:1-150]().
- Bucket presence is verified and created if absent [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts:1-150]().
- SSL and region parameters are handled explicitly for connection setup [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts:1-150]().

Sources: [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts:1-150]()

---

## File Operations and Lifecycle

File operations cover upload, download, metadata querying, and deletion. The domain layer includes upload handlers wrapping storage interaction and business logic [opencti-platform/opencti-graphql/src/domain/file.js:78-141]().

### Storage Path Organization

Files are organized under key folders within the storage bucket:

| Storage Path          | Purpose                     | Required Capability               |
|-----------------------|-----------------------------|---------------------------------|
| `import/`             | Imported data files         | `KNOWLEDGE`                     |
| `import/global/`      | Global import files         | `KNOWLEDGE_KNASKIMPORT`         |
| `import/pending/`     | Workbench (pending imports) | `KNOWLEDGE`                     |
| `export/`             | Generated export files      | `KNOWLEDGE`                     |
| `support/`            | Support packages            | `SETTINGS_SUPPORT`              |

Sources: [opencti-platform/opencti-graphql/src/domain/file.js:27-45](), [opencti-platform/opencti-graphql/src/resolvers/file.js:10-18]()

### Upload Handling Flow

The central upload function (`uploadToStorage`) accepts files and metadata, validates markings and user capabilities, determines the correct key, checks version conflicts, streams the upload to S3, and triggers document indexing [opencti-platform/opencti-graphql/src/domain/file.js:78-91]().

Below is the simplified process flow from `domain/file.js` and `database/file-storage.ts`:

```mermaid
graph TD
    UA["uploadToStorage"] --> VM["validateMarking"]
    VM --> GK["GenerateStorageKey"]
    GK --> DC["CheckDraftContext"]
    DC -->|Yes| DP["AddDraftPrefixToKey"]
    DC -->|No| CD["CheckExistingFile"]
    CD --> FE{"FileExists"}
    FE -->|Yes| VC["CompareMetadataVersion"]
    FE -->|No| UP["UploadFileToS3"]
    VC --> NV{"IsNewVersion"}
    NV -->|No| RTU["ReturnUntouchedFileInfo"]
    NV -->|Yes| UP
    UP --> GS["getFileSize"]
    GS --> IF["indexFileToDocument"]
    IF --> IT{"IsImportPath"}
    IT -->|Yes| TJ["triggerJobImport"]
    IT -->|No| RF["ReturnFileMetadata"]
```

- File versioning ensures that only newer versions replace previous files [opencti-platform/opencti-graphql/src/domain/file.js:78-91]().
- After uploading, the file is indexed into Elasticsearch for searchability [opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts:40-75]().
- Files in `import/` paths trigger the import workflow via connectors [opencti-platform/opencti-graphql/src/domain/file.js:143-152]().

Sources: [opencti-platform/opencti-graphql/src/domain/file.js:78-91](), [opencti-platform/opencti-graphql/src/database/file-storage.ts:49-134](), [opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts:40-75]()

---

## Content Indexing and Search

OpenCTI provides full-text search on stored files leveraging Elasticsearch with the ingest-attachment plugin, allowing to search inside documents like PDFs or Word files [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:58-68]().

### File Indexing Process

The file indexing is managed in the `fileIndexManager.ts` module as a background service. It periodically fetches recently modified files and indexes their content [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:70-109]().

```mermaid
graph TB
    subgraph IndexManagerModule
        sch["SchedulerLoop"]
        strSch["StreamEventsScheduler"]
    end
    
    subgraph IndexingLogic
        fiHandler["fileIndexHandler"]
        buildOpts["buildOptionsFromFileManager"]
        allFiles["allFilesForPaths"]
        loadIndex["loadFilesToIndex"]
    end
    
    subgraph ElasticsearchIntegration
        indexFiles["elIndexFiles"]
        indexPipeline["IndexWithAttachmentPipeline"]
    end
    
    sch --> fiHandler
    fiHandler --> buildOpts
    buildOpts --> allFiles
    allFiles --> loadIndex
    loadIndex --> indexFiles
    indexFiles --> indexPipeline
    
    strSch --> strEvents["handleStreamEvents"]
    strEvents --> updateRestrict["elUpdateFilesWithEntityRestrictions"]
```

- The manager batches files in groups (e.g., 20) and fetches their content encoded in base64 [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:58-81]().
- File content is then indexed in Elasticsearch with special attachment handlers extracting textual content [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:97-101]().
- Real-time streaming events update entity filtering restrictions on indexed files [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:110-138]().

Sources: [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-149](), [opencti-platform/opencti-graphql/src/database/file-search.js:46-78](), [opencti-platform/opencti-graphql/src/domain/file.js:27-45](), [opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts:46-60]()

### File Search Query Construction

File search queries apply content full-text search and user access restrictions [opencti-platform/opencti-graphql/src/database/file-search.js:129-254]().

```mermaid
graph LR
    req["elSearchFiles"] --> bldQuery["elBuildSearchFilesQueryBody"]
    bldQuery --> dataRestrict["buildDataRestrictions"]
    bldQuery --> fullText["simpleQueryStringAttachmentContent"]
    bldQuery --> queryBody["ConstructEsQueryBody"]
    queryBody --> search["elRawSearch"]
```

- The query ensures the user can only access files that respect their entity and marking restrictions [opencti-platform/opencti-graphql/src/database/file-search.js:129-254]().
- Full-text is run on the extracted content field from attachments [opencti-platform/opencti-graphql/src/database/file-search.js:129-254]().

Sources: [opencti-platform/opencti-graphql/src/database/file-search.js:129-254]()

---

## Security and Access Control

File access is guarded by user capabilities and data restrictions enforced at multiple levels [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156]().

### Access Control in File Retrieval

The main entry-point for retrieving files is `loadFile()` in `file-storage.ts` [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156](). The process includes:

```mermaid
graph TD
    req["loadFileRequest"] --> pathCheck["AnalyzeStoragePath"]
    pathCheck --> supPath{"IsSupportPath"}
    pathCheck --> knowPath{"IsKnowledgePath"}
    
    supPath -->|Yes| reqSupCapa["RequireSettingsSupportCapability"]
    knowPath -->|Yes| reqKnowCapa["RequireKnowledgeCapability"]
    
    reqSupCapa --> docAccess["documentFindById"]
    reqKnowCapa --> docAccess
    
    docAccess --> docFound{"DocumentFound"}
    docFound -->|No| deny["ThrowAccessDeniedError"]
    docFound -->|Yes| entIdCheck{"IsEntityIdSet"}
    entIdCheck -->|Yes| entAccess["internalLoadById"]
    entIdCheck -->|No| allow["AllowAccess"]
    
    entAccess --> entAllowed{"HasEntityAccess"}
    entAllowed -->|No| deny
    entAllowed -->|Yes| allow
```

- The system enforces capability checks on folder level [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156]().
- Documents linked to entities require user access to those entities [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156]().
- Access denied errors are thrown on any failure to pass controls [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156]().

Sources: [opencti-platform/opencti-graphql/src/database/file-storage.ts:101-156](), [opencti-platform/opencti-graphql/src/domain/file.js:11-13](), [opencti-platform/opencti-graphql/src/resolvers/file.js:9-21]()

---

## File Processing and Workbenches

OpenCTI supports an Analyst Workbench workflow via `import/pending/` folder, where files are first uploaded pending validation/import [opencti-platform/opencti-graphql/src/domain/file.js:93-141]().

### Workbench Upload Handling

The function `uploadPending()` in `domain/file.js` manages uploads into the pending workbench directory with [opencti-platform/opencti-graphql/src/domain/file.js:93-141]():

- Support for refreshing an entity’s data in the STIX bundle before upload [opencti-platform/opencti-graphql/src/domain/file.js:105-128]().
- Attaching labels and file markings with metadata [opencti-platform/opencti-graphql/src/domain/file.js:97-100]().
- Telemetry update through `addWorkbenchUploadCount()` [opencti-platform/opencti-graphql/src/domain/file.js:132]().
- User action publishing for auditing [opencti-platform/opencti-graphql/src/domain/file.js:133-139]().

When refreshing entity data (`refreshEntity` flag), the uploaded STIX bundle is parsed, the specific entity replaced with the latest data from Elasticsearch, then the bundle is reserialized into a readable stream for upload [opencti-platform/opencti-graphql/src/domain/file.js:105-128]().

| Feature                                      | Description                                                                                                          |
|----------------------------------------------|----------------------------------------------------------------------------------------------------------------------|
| `refreshEntity`                              | If true, reloads the entity’s data from search and replaces within the uploaded STIX bundle before storage.            |
| `addWorkbenchUploadCount()`                  | Increments telemetry counters to measure workbench usage.                                                            |
| `publishUserAction()`                        | Records the upload event with extended user audit context.                                                            |

Sources: [opencti-platform/opencti-graphql/src/domain/file.js:93-141](), [opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:128-136](), [opencti-platform/opencti-graphql/src/database/middleware-loader.ts:1-50]()

---

# Summary Diagram: File Storage from Natural Language to Code Entities

```mermaid
graph TD
    UI["UserApiRequestGraphQL"] --> FR["fileResolvers"]
    FR --> FD["fileDomain"]
    FD --> FS["fileStorageImplementation"]
    FS --> MINIO["MinIOS3BucketStorage"]
    FD --> DOC["documentDomainModule"]
    DOC --> ES["ElasticsearchDatabase"]
    FD --> FI["fileIndexManagerModule"]
    FI --> FS
    FI --> FSCH["fileSearchModule"]
    FSCH --> ES
    FR --> UC["uploadImportUploadPendingUploadAndAskJobImport"]
```

Sources: [opencti-platform/opencti-graphql/src/resolvers/file.js:1-41](), [opencti-platform/opencti-graphql/src/domain/file.js:1-152](), [opencti-platform/opencti-graphql/src/database/file-storage.ts:1-156](), [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-149]()

# Summary Diagram: File Indexing and Search Flow

```mermaid
graph LR
    FI["fileIndexManagerIndexImportedFiles"] --> BO["buildOptionsFromFileManager"]
    BO --> AFP["allFilesForPaths"]
    AFP --> LFI["loadFilesToIndex"]
    LFI --> EIF["elIndexFiles"]
    EIF --> ES["ElasticsearchAttachmentPipeline"]

    FSCH["fileSearchElSearchFiles"] --> BQ["elBuildSearchFilesQueryBody"]
    BQ --> DR["buildDataRestrictions"]
    BQ --> FTS["simpleQueryStringSearch"]
    BQ --> RE["elRawSearch"]
```

Sources: [opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:58-109](), [opencti-platform/opencti-graphql/src/database/file-search.js:129-254]()

---

# References

- [Resolvers File Module]()[opencti-platform/opencti-graphql/src/resolvers/file.js:1-41]()
- [File Domain]()[opencti-platform/opencti-graphql/src/domain/file.js:1-152]()
- [File Storage]()[opencti-platform/opencti-graphql/src/database/file-storage.ts:1-156]()
- [File Search]()[opencti-platform/opencti-graphql/src/database/file-search.js:1-292]()
- [File Index Manager]()[opencti-platform/opencti-graphql/src/manager/fileIndexManager.ts:1-149]()
- [Document Domain]()[opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts:1-150]()
- [Telemetry Manager]()[opencti-platform/opencti-graphql/src/manager/telemetryManager.ts:128-136]()

---

# Page: Worker System and Message Processing

# Worker System and Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/database/rabbitmq.js](opencti-platform/opencti-graphql/src/database/rabbitmq.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts)
- [opencti-worker/src/listen_handler.py](opencti-worker/src/listen_handler.py)
- [opencti-worker/src/message_queue_consumer.py](opencti-worker/src/message_queue_consumer.py)
- [opencti-worker/src/push_handler.py](opencti-worker/src/push_handler.py)
- [opencti-worker/src/thread_pool_selector.py](opencti-worker/src/thread_pool_selector.py)
- [opencti-worker/src/worker.py](opencti-worker/src/worker.py)
- [opencti-worker/tests/test_message_queue_consumer_resilience.py](opencti-worker/tests/test_message_queue_consumer_resilience.py)
- [opencti-worker/tests/test_push_handler_resilience.py](opencti-worker/tests/test_push_handler_resilience.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Python worker system in OpenCTI, which handles asynchronous processing of messages received from RabbitMQ queues. It covers the worker architecture including thread pool management, message consumption patterns, STIX bundle processing, webhook forwarding, and telemetry instrumentation.

We also overview how the worker interacts with RabbitMQ queues configured by the backend and integrates with external connectors. For more detailed coverage, this page links down to child pages on worker implementation, RabbitMQ queue management, and connector integration.

---

## Worker Architecture Overview

The worker is a standalone Python service that manages multiple message consumers for connector queues dynamically discovered through the OpenCTI API. It supports separate thread pools for standard and realtime jobs, and differentiated handling for push (ingestion) and listen (webhook) messages.

### Key Components and Relationships

| Component               | Code Entity and Location                                | Responsibility                                     |
|------------------------|---------------------------------------------------------|--------------------------------------------------|
| `Worker`               | `opencti-worker/src/worker.py:52-192`                   | Orchestrates consumers, config, thread pools     |
| `MessageQueueConsumer` | `opencti-worker/src/message_queue_consumer.py:10-105`   | Consumes messages from RabbitMQ queues            |
| `PushHandler`          | `opencti-worker/src/push_handler.py:14-165`             | Processes STIX bundle ingestion messages          |
| `ListenHandler`        | `opencti-worker/src/listen_handler.py:18-87`             | Forwards messages to external connector webhooks |

Title: Worker Architecture Component Mapping
```mermaid
graph TB
    subgraph Worker_Process ["Worker Process (worker.py)"]
        WORKER["Worker<br/>class"]
        EXIT_EVENT["threading.Event (exit_event)"]
        API_CLIENT["OpenCTIApiClient (self.api)"]
    end

    subgraph Thread_Pools
        DEFAULT_POOL["ThreadPoolExecutor<br/>default_execution_pool"]
        REALTIME_POOL["ThreadPoolExecutor<br/>realtime_execution_pool"]
        LISTEN_POOL["ThreadPoolExecutor<br/>listen_execution_pool"]
    end

    subgraph Consumers ["Consumers (Dict[str, MessageQueueConsumer])"]
        MQC_PUSH["MessageQueueConsumer (push queue)"]
        MQC_LISTEN["MessageQueueConsumer (listen queue)"]
        MQC_OTHERS["..."]
    end

    subgraph Handlers
        PUSH_HANDLER["PushHandler (handle_message)"]
        LISTEN_HANDLER["ListenHandler (handle_message)"]
    end

    WORKER --> EXIT_EVENT
    WORKER --> API_CLIENT
    WORKER --> DEFAULT_POOL
    WORKER --> REALTIME_POOL
    WORKER --> LISTEN_POOL

    WORKER --> MQC_PUSH
    WORKER --> MQC_LISTEN
    WORKER --> MQC_OTHERS

    MQC_PUSH --> PUSH_HANDLER
    MQC_PUSH --> DEFAULT_POOL
    MQC_PUSH --> REALTIME_POOL

    MQC_LISTEN --> LISTEN_HANDLER
    MQC_LISTEN --> LISTEN_POOL

    PUSH_HANDLER --> API_CLIENT
```

Sources: [opencti-worker/src/worker.py:52-190](), [opencti-worker/src/message_queue_consumer.py:10-105](), [opencti-worker/src/push_handler.py:14-165](), [opencti-worker/src/listen_handler.py:18-87]()

---

## Worker Initialization and Configuration

The `Worker` class loads its configuration from environment variables and optionally a YAML file `config.yml`. The `get_config_variable` function manages variable precedence.

### Important Configuration Parameters

| Parameter                        | Env Variable / YAML Key                 | Default | Description                                           |
|---------------------------------|---------------------------------------|---------|-------------------------------------------------------|
| `opencti_url`                   | `OPENCTI_URL` / `opencti.url`         | None    | URL of the OpenCTI API                                |
| `opencti_token`                 | `OPENCTI_TOKEN` / `opencti.token`     | None    | Authentication token for the API                      |
| `opencti_pool_size`             | `OPENCTI_EXECUTION_POOL_SIZE`          | 2       | Number of threads in the default push thread pool    |
| `opencti_realtime_pool_size`    | `OPENCTI_REALTIME_EXECUTION_POOL_SIZE`| 3       | Number of threads for realtime priority tasks        |
| `listen_pool_size`              | `WORKER_LISTEN_POOL_SIZE`               | 5       | Thread pool size for listen (webhook) queue consumers|
| `objects_max_refs`              | `WORKER_OBJECTS_MAX_REFS`               | 0       | Threshold of max refs on objects before bundle splitting |
| `telemetry_enabled`             | `WORKER_TELEMETRY_ENABLED`              | False   | Enable Prometheus telemetry                            |
| `telemetry_prometheus_port`    | `WORKER_PROMETHEUS_TELEMETRY_PORT`     | 14270   | Port exposing Prometheus metrics                       |

The worker creates `OpenCTIApiClient` for backend API access and sets up telemetry if enabled [opencti-worker/src/worker.py:57-190]().

Sources: [opencti-worker/src/worker.py:52-190]()

---

## Telemetry and Metrics

OpenTelemetry metrics instruments the worker for Prometheus scraping. Provided metrics include:

| Metric Name                   | Type      | Description                             |
|-------------------------------|-----------|-------------------------------------|
| `opencti_bundles_global_counter` | Counter   | Total number of bundles processed    |
| `opencti_bundles_processing_time_gauge` | Histogram | Processing time distribution of bundles |
| `opencti_max_ingestion_units`  | Gauge     | Configured maximum ingestion unit count |
| `opencti_running_ingestion_units` | Gauge     | Current running ingestion units     |

When telemetry is enabled, a Prometheus server is started on the configured port [opencti-worker/src/worker.py:28-44,169-178]().

Sources: [opencti-worker/src/worker.py:28-44,169-178]()

---

## Message Consumer Lifecycle and Thread Pools

The worker manages dynamic consumers for RabbitMQ queues identified per connector. The main `consumers` dictionary maps queue names to `MessageQueueConsumer` instances.

Each consumer consumes messages on its thread, handing off message processing to thread pools:

- **Default push pool:** For regular push message processing.
- **Realtime push pool:** For priority realtime connectors to ensure timely processing.
- **Listen pool:** For listen queue messages forwarded to external connectors.

A specialized `ThreadPoolSelector` class manages submission of tasks, balancing load between default and realtime pools, ensuring the realtime pool's capacity is respected but allowing spillover to the default pool if full [opencti-worker/src/thread_pool_selector.py:7-57]().

### Consumer Management Flow

Title: Consumer Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> FetchConnectors: Periodic fetch (every 60s)
    FetchConnectors --> CheckConsumers: For each connector queue
    CheckConsumers --> CreateConsumer: If consumer missing
    CheckConsumers --> VerifyAlive: If consumer present
    VerifyAlive --> RecreateConsumer: If consumer thread not alive
    VerifyAlive --> KeepConsumer: If consumer alive
    CreateConsumer --> RegisterConsumer: Instantiate `MessageQueueConsumer`
    RecreateConsumer --> RegisterConsumer
```

Consumers use `pika` `BlockingConnection` consuming messages with prefetch count 1 [opencti-worker/src/message_queue_consumer.py:20-105]().

Sources: [opencti-worker/src/message_queue_consumer.py:20-105](), [opencti-worker/src/thread_pool_selector.py:7-57]()

---

## Message Processing Handlers

### PushHandler: STIX Bundle Ingestion

The `PushHandler` handles messages delivered to push queues, representing STIX bundles sent from connectors.

Steps:

1. Deserialize JSON message, decode base64-encoded STIX bundle [opencti-worker/src/push_handler.py:87-117]().
2. Set API headers for tracking (`applicant_id`, `playbook_id`, `event_id`, `draft_id`, `work_id`) [opencti-worker/src/push_handler.py:101-108]().
3. If bundle contains one STIX object or is marked `no_split`, directly import the bundle via `OpenCTIApiClient.stix2.import_bundle_from_json()` [opencti-worker/src/push_handler.py:122-130]().
4. If the bundle has multiple objects and not marked to skip splitting, split the bundle into sub-bundles via `OpenCTIStix2Splitter` and requeue each sub-bundle onto the push queue for efficient processing [opencti-worker/src/push_handler.py:124,162-165]().
5. Log and send too-large bundles to a dead-letter queue [opencti-worker/src/push_handler.py:131-160]().

Title: Push Bundle Processing Flow
```mermaid
graph TB
    Start["PushHandler.handle_message(body)"]
    Parse["Parse JSON"]
    SetHeaders["Set API Headers"]
    Decode["Decode base64 content"]
    CheckSplit{"Bundle Single Object or no_split?"}
    DirectImport["import_bundle_from_json()"]
    SplitBundle["Split bundle via OpenCTIStix2Splitter"]
    RequeueSubBundles["Send sub-bundles to push queue"]
    DeadLetter["Send too large bundles to dead letter queue"]
    Ack["Return 'ack'"]

    Start --> Parse --> SetHeaders --> Decode --> CheckSplit
    CheckSplit -- Yes --> DirectImport --> DeadLetter --> Ack
    CheckSplit -- No --> SplitBundle --> RequeueSubBundles --> Ack
```

This architecture prevents memory exhaustion when processing large bundles and enables parallel processing of smaller bundles [opencti-worker/src/push_handler.py:76-165]().

Sources: [opencti-worker/src/push_handler.py:76-165]()

### ListenHandler: External Connector Webhook Forwarding

The `ListenHandler` forwards listen queue messages to external connector webhooks via HTTP POST [opencti-worker/src/listen_handler.py:46-64]().

Key features:

- Uses an internal cached JWT token for authentication, refreshed every 30 minutes [opencti-worker/src/listen_handler.py:15,33-44]().
- Handles network errors or timeouts by re-queuing the message [opencti-worker/src/listen_handler.py:69-77]().
- Nacks unrecoverable errors without requeue [opencti-worker/src/listen_handler.py:78-87]().

This handler ensures external connectors receive relevant events asynchronously and reliably [opencti-worker/src/listen_handler.py:18-87]().

Sources: [opencti-worker/src/listen_handler.py:18-87]()

---

## RabbitMQ Queue Management Overview

RabbitMQ infrastructure is managed primarily by the backend GraphQL server to enforce queue consistency and routing [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]().

### Naming Conventions and Exchanges

Queues follow a naming and routing pattern:

| Naming Prefix         | Purpose                      | Exchange                        |
|----------------------|------------------------------|--------------------------------|
| `push_`              | Queues for STIX ingestion     | `WORKER_EXCHANGE` (`${RABBIT_QUEUE_PREFIX}amqp.worker.exchange`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-19]() |
| `listen_`            | Queues for connector webhook  | `CONNECTOR_EXCHANGE` (`${RABBIT_QUEUE_PREFIX}amqp.connector.exchange`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-19]() |

Exchange and queue lifecycle, including creation and binding, is ensured by backend initialization and connection code [opencti-platform/opencti-graphql/src/database/rabbitmq.js:65-161]().

Sources: [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]()

---

## Connector Integration and Work Tracking

Connectors are external processes that communicate bidirectionally with OpenCTI using queues:

- **Push queues:** Connectors push STIX data for ingestion.
- **Listen queues:** Workers push updates and notifications for connectors to consume via webhooks.

The python `pycti` client SDK includes the `OpenCTIConnectorHelper` to assist connector development (more in [Connector Integration](#3.3)).

To track progress, OpenCTI uses a `Work` API:

| Operation         | Description                                  | Code Reference                           |
|-------------------|----------------------------------------------|-----------------------------------------|
| `initiate_work`   | Create new work tracking entry               | `client-python/pycti/api/opencti_api_work.py:46-71` |
| `add_expectations`| Increment expected objects count             | `client-python/pycti/api/opencti_api_work.py:115-151` |
| `to_processed`    | Mark work unit processed                      | `client-python/pycti/api/opencti_api_work.py:182-205` |

These functions enable coordinating asynchronous ingestion workflows and reporting accurate progress and error states.

Sources: [opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-161]()

---

## Summary and Further Reading

The OpenCTI worker system is a resilient, multithreaded Python service that efficiently processes asynchronous ingestion and webhook notification messages from RabbitMQ. It integrates tightly with the platform API, uses thread pools to prioritize realtime work, splits large STIX bundles for scalable ingestion, and exposes operational telemetry.

For extensive technical details, consult the linked child pages:

- [Worker Architecture](#3.1) — Detailed worker.py internals, thread pool behavior, consumers, bundle splitting, and telemetry
- [RabbitMQ Queue Management](#3.2) — Queue naming, exchange routing, queue lifecycle, and backend queue consistency
- [Connector Integration](#3.3) — External connector system, pycti helpers, webhook callbacks, lifecycle, and ingestion catalog

Sources:  
- [opencti-worker/src/worker.py:1-190]()  
- [opencti-worker/src/message_queue_consumer.py:1-105]()  
- [opencti-worker/src/push_handler.py:1-165]()  
- [opencti-worker/src/listen_handler.py:1-87]()  
- [opencti-worker/src/thread_pool_selector.py:1-57]()  
- [opencti-platform/opencti-graphql/src/database/rabbitmq.js:1-161]()

---

# Page: Worker Architecture

# Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/database/rabbitmq.js](opencti-platform/opencti-graphql/src/database/rabbitmq.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts)
- [opencti-worker/src/listen_handler.py](opencti-worker/src/listen_handler.py)
- [opencti-worker/src/message_queue_consumer.py](opencti-worker/src/message_queue_consumer.py)
- [opencti-worker/src/push_handler.py](opencti-worker/src/push_handler.py)
- [opencti-worker/src/thread_pool_selector.py](opencti-worker/src/thread_pool_selector.py)
- [opencti-worker/src/worker.py](opencti-worker/src/worker.py)
- [opencti-worker/tests/test_message_queue_consumer_resilience.py](opencti-worker/tests/test_message_queue_consumer_resilience.py)
- [opencti-worker/tests/test_push_handler_resilience.py](opencti-worker/tests/test_push_handler_resilience.py)

</details>



## Purpose and Scope

This document describes the Python worker architecture (`opencti-worker`) responsible for asynchronous message processing in OpenCTI. The worker consumes messages from RabbitMQ queues, processes STIX bundles, performs webhook callbacks to external connectors, and implements telemetry, thread pool balancing, and dead-letter routing mechanisms.

For details about RabbitMQ queue infrastructure and message routing from the backend perspective, see [RabbitMQ Queue Management](3.2). For information on external connector integration, see [Connector Integration](3.3).

Sources: `[opencti-worker/src/worker.py:1-190]()`, `[opencti-worker/src/push_handler.py:1-50]()`

---

## System Overview

The worker is implemented in Python and bridges the backend API and external connectors. It independently consumes RabbitMQ messages, processes STIX bundles or events, and hands messages to appropriate handlers. The worker isolates processing into multiple thread pools to balance real-time versus default workloads and to handle outgoing webhook callbacks.

### Worker Process Architecture

```mermaid
graph TB
    subgraph "WorkerProcess [worker.py]"
        WORKER["Worker Class<br/>[opencti-worker/src/worker.py:52-343]"]
        CONFIG["Config loading<br/>Environment + config.yml"]
        API_CLIENT["OpenCTIApiClient instance<br/>[opencti-worker/src/worker.py:180-189]"]
    end

    subgraph "ThreadPoolManagement"
        PUSH_DEFAULT["default_execution_pool<br/>ThreadPoolExecutor<br/>opencti_pool_size workers"]
        PUSH_REALTIME["realtime_execution_pool<br/>ThreadPoolExecutor<br/>realtime_execution_pool_size"]
        LISTEN["listen_execution_pool<br/>ThreadPoolExecutor<br/>listen_pool_size workers"]
    end

    subgraph "MessageConsumers"
        PUSH_CONSUMER["MessageQueueConsumer<br/>push type<br/>[opencti-worker/src/message_queue_consumer.py:11-105]"]
        LISTEN_CONSUMER["MessageQueueConsumer<br/>listen type<br/>[opencti-worker/src/message_queue_consumer.py:11-105]"]
    end

    subgraph "MessageHandlers"
        PUSH_HANDLER["PushHandler<br/>STIX bundle processing<br/>[opencti-worker/src/push_handler.py:15-286]"]
        LISTEN_HANDLER["ListenHandler<br/>Webhook callbacks<br/>[opencti-worker/src/listen_handler.py:19-88]"]
    end

    subgraph "RabbitMQQueues"
        PUSH_QUEUES["push_<connector-id> queues"]
        LISTEN_QUEUES["listen_<connector-id> queues"]
    end

    WORKER --> CONFIG
    WORKER --> API_CLIENT
    WORKER --> PUSH_DEFAULT
    WORKER --> PUSH_REALTIME
    WORKER --> LISTEN

    WORKER --> PUSH_CONSUMER
    WORKER --> LISTEN_CONSUMER

    PUSH_CONSUMER -->|"submits tasks to"| PUSH_DEFAULT
    PUSH_CONSUMER -->|"or realtime pool"| PUSH_REALTIME
    PUSH_CONSUMER --> PUSH_HANDLER

    LISTEN_CONSUMER --> LISTEN
    LISTEN_CONSUMER --> LISTEN_HANDLER

    PUSH_QUEUES --> PUSH_CONSUMER
    LISTEN_QUEUES --> LISTEN_CONSUMER

    PUSH_HANDLER --> API_CLIENT
    LISTEN_HANDLER --> API_CLIENT
```

Sources: `[opencti-worker/src/worker.py:1-343]()`, `[opencti-worker/src/message_queue_consumer.py:1-105]()`, `[opencti-worker/src/push_handler.py:1-286]`, `[opencti-worker/src/listen_handler.py:1-87]()`

---

## Worker Main Class

`Worker` is a `dataclass` defined in `worker.py` `[opencti-worker/src/worker.py:52-331]()`. It manages message consumers, thread pools, configuration loading, telemetry, and the main execution loop that maintains queue consumers.

### Configuration Loading

The Worker loads configuration from:
- A local `config.yml` file, if available.
- Environment variables (taking precedence over the config file).
- Built-in defaults.

Key configuration parameters include:

| Config Parameter | Env Variable | Default | Description |
|------------------|--------------|---------|-------------|
| `opencti_pool_size` | `OPENCTI_EXECUTION_POOL_SIZE` | 2 | Size of default push thread pool `[opencti-worker/src/worker.py:81-87]()` |
| `opencti_realtime_pool_size` | `OPENCTI_REALTIME_EXECUTION_POOL_SIZE` | 3 | Size of real-time push thread pool `[opencti-worker/src/worker.py:88-94]()` |
| `listen_pool_size` | `WORKER_LISTEN_POOL_SIZE` | 5 | Number of listen handler threads `[opencti-worker/src/worker.py:95-101]()` |
| `objects_max_refs` | `WORKER_OBJECTS_MAX_REFS` | 0 | Max object refs before triggering bundle splitting `[opencti-worker/src/worker.py:161-167]()` |
| `log_level` | `WORKER_LOG_LEVEL` | info | Logging verbosity `[opencti-worker/src/worker.py:115-120]()` |
| Telemetry options | Various | Off by default | Enables Prometheus metrics `[opencti-worker/src/worker.py:139-177]()` |

The Worker instantiates an `OpenCTIApiClient` with these settings for use by handlers `[opencti-worker/src/worker.py:180-190]()`.

Sources: `[opencti-worker/src/worker.py:55-190]()`

### Thread Pools

The Worker creates three `ThreadPoolExecutor` pools at startup:
- `push_execution_pool`: For standard push queue processing.
- `realtime_push_execution_pool`: For "REALTIME" priority connectors.
- `listen_execution_pool`: For listen webhook callbacks.

Pool sizes derive from configuration variables. Separate pools allow dedicated capacity for real-time processing without impacting default workers `[opencti-worker/src/worker.py:231-236]()`.

Internally, `ThreadPoolSelector` manages submission logic to balance load and fallback pools `[opencti-worker/src/thread_pool_selector.py:6-57]()`.

Sources: `[opencti-worker/src/worker.py:231-236]()`, `[opencti-worker/src/thread_pool_selector.py:1-57]()`

### Consumer Management Loop

The Worker's main loop `[opencti-worker/src/worker.py:231-331]()` periodically checks connector statuses and maintains consumers:
1. Fetch active connectors from the API `[opencti-worker/src/worker.py:246]()`.
2. For each connector, verify if a push consumer exists and is alive.
3. If missing or dead, instantiate a `PushHandler` and `MessageQueueConsumer`.
4. If a listen callback URI is defined, check and spawn a corresponding listen consumer.
5. Cleanup consumers whose queues no longer exist.
6. Sleep for 60 seconds before repeating.

Sources: `[opencti-worker/src/worker.py:231-331]()`

### Graceful Shutdown

The Worker installs signal handlers for `SIGINT` and `SIGTERM` `[opencti-worker/src/worker.py:336-342]()`, which trigger:
- Requesting all consumers to stop processing new messages (`request_stop()`).
- Joining consumer threads.
- Shutting down the Prometheus HTTP server if telemetry was enabled.

Sources: `[opencti-worker/src/worker.py:317-342]()`

---

## Message Consumption Model

### MessageQueueConsumer

Each RabbitMQ queue is consumed by a `MessageQueueConsumer` instance `[opencti-worker/src/message_queue_consumer.py:11-105]()`. Key characteristics:
- Runs a dedicated `Thread` consuming messages in a blocking loop `[opencti-worker/src/message_queue_consumer.py:24-25]()`.
- Uses `pika.BlockingConnection` and `basic_qos(prefetch_count=1)` for strict message flow control `[opencti-worker/src/message_queue_consumer.py:21-23]()`.
- Submits tasks to the configured thread pool via `submit_fn` `[opencti-worker/src/message_queue_consumer.py:94]()`.
- Waits synchronously for task completion before acknowledging `[opencti-worker/src/message_queue_consumer.py:95-96]()`.
- Supports three acknowledgment outcomes: `"ack"`, `"nack"`, and `"requeue"` `[opencti-worker/src/message_queue_consumer.py:58-67]()`.
- Implements resilience: if an unhandled exception occurs during `consume_message`, it defaults to an `"ack"` (with a bounded error log excerpt) to prevent stalling the queue `[opencti-worker/src/message_queue_consumer.py:46-57]()`, `[opencti-worker/tests/test_message_queue_consumer_resilience.py:23-39]()`.
- Uses `add_callback_threadsafe()` to safely interact with RabbitMQ from background threads `[opencti-worker/src/message_queue_consumer.py:61-67]()`.

Sources: `[opencti-worker/src/message_queue_consumer.py:10-105]()`, `[opencti-worker/tests/test_message_queue_consumer_resilience.py:1-76]()`

---

## PushHandler — STIX Bundle Processing

The `PushHandler` class `[opencti-worker/src/push_handler.py:15-285]()` processes messages from `push_<connector-id>` queues. Its responsibilities include:
- Decoding Base64-encoded STIX bundles.
- Importing bundles via `OpenCTIApiClient.stix2.import_bundle_from_json`.
- Handling bundle splitting when objects exceed size reference thresholds (`objects_max_refs`).
- Sending too-large sub-bundles to a dead-letter queue via `send_bundle_to_specific_queue` `[opencti-worker/src/push_handler.py:42-82]()`.
- Recording telemetry counters and histograms safely (ensuring telemetry errors do not mask task results) `[opencti-worker/tests/test_push_handler_resilience.py:38-82]()`.

Sources: `[opencti-worker/src/push_handler.py:15-285]()`, `[opencti-worker/tests/test_push_handler_resilience.py:1-82]()`

---

## ListenHandler — Webhook Callbacks

`ListenHandler` `[opencti-worker/src/listen_handler.py:19-87]()` handles messages consumed from `listen_<connector-id>` queues, forwarding them as HTTP POST requests to connector callback URIs.
- Caches a connector JWT token, refreshing it every 30 minutes via `_get_connector_jwt()` `[opencti-worker/src/listen_handler.py:33-44]()`.
- Posts received message bodies with `Authorization: Bearer <JWT>` headers `[opencti-worker/src/listen_handler.py:50-57]()`.
- Retries network errors and timeouts by sleeping with jitter (`random.uniform(10, 30)`) and returning `"requeue"` `[opencti-worker/src/listen_handler.py:69-77]()`.

Sources: `[opencti-worker/src/listen_handler.py:19-87]()`

---

## Telemetry and Monitoring

The worker implements Prometheus-compatible telemetry via `opentelemetry` instrumentation, exporting metrics via an embedded HTTP server on a configurable port `[opencti-worker/src/worker.py:28-44, 139-177]()`.

| Metric | Type | Description |
|--------|------|-------------|
| `opencti_bundles_global_counter` | Counter | Counts the number of bundles processed globally `[opencti-worker/src/worker.py:29-32]()` |
| `opencti_bundles_processing_time_gauge` | Histogram | Measures bundle processing latency `[opencti-worker/src/worker.py:33-36]()` |
| `opencti_max_ingestion_units` | Gauge | Maximum number of ingestion units `[opencti-worker/src/worker.py:37-40]()` |
| `opencti_running_ingestion_units` | Gauge | Number of running ingestion units `[opencti-worker/src/worker.py:41-44]()` |

Sources: `[opencti-worker/src/worker.py:28-44]`, `[opencti-worker/src/worker.py:139-177]()`

---

## Thread Pool Management

The `ThreadPoolSelector` class `[opencti-worker/src/thread_pool_selector.py:7-57]()` handles dynamic task allocation between default and real-time thread pools under concurrency locks (`threading.Lock`). If the preferred pool is full while the alternative pool has available capacity, tasks gracefully spill over to the secondary pool `[opencti-worker/src/thread_pool_selector.py:41-57]()`.

Sources: `[opencti-worker/src/thread_pool_selector.py:1-57]()`, `[opencti-worker/src/worker.py:277-280]()`

---

## Dead-Letter Routing

When bundles contain references exceeding `objects_max_refs`, `PushHandler` isolates those oversized items into separate bundles and publishes them to the dead-letter routing key via `send_bundle_to_specific_queue` `[opencti-worker/src/push_handler.py:42-82, 140-160]()`.

Sources: `[opencti-worker/src/push_handler.py:42-82, 140-160]()`

---

# Summary Diagram: From Incoming Messages to Processed Results

```mermaid
graph TB
    RABBITMQ["RabbitMQ Queues"]

    PUSH_Q["push_<connector-id>"]
    LISTEN_Q["listen_<connector-id>"]

    MQC_PUSH["MessageQueueConsumer [opencti-worker/src/message_queue_consumer.py]"]
    MQC_LISTEN["MessageQueueConsumer [opencti-worker/src/message_queue_consumer.py]"]

    POOLS["ThreadPoolSelector [opencti-worker/src/thread_pool_selector.py]"]
    PUSH_POOL["push_execution_pool & realtime_execution_pool"]
    LISTEN_POOL["listen_execution_pool"]

    HANDLERS_PUSH["PushHandler [opencti-worker/src/push_handler.py]"]
    HANDLERS_LISTEN["ListenHandler [opencti-worker/src/listen_handler.py]"]

    API_CLIENT["OpenCTIApiClient [opencti-worker/src/worker.py]"]

    RABBITMQ -->|messages| PUSH_Q
    RABBITMQ -->|messages| LISTEN_Q

    PUSH_Q --> MQC_PUSH
    LISTEN_Q --> MQC_LISTEN

    MQC_PUSH -->|submits to| POOLS
    MQC_LISTEN -->|submits to| LISTEN_POOL

    POOLS --> PUSH_POOL
    POOLS --> LISTEN_POOL

    PUSH_POOL --> HANDLERS_PUSH
    LISTEN_POOL --> HANDLERS_LISTEN

    HANDLERS_PUSH --> API_CLIENT
    HANDLERS_LISTEN --> API_CLIENT
```

Sources: `[opencti-worker/src/worker.py:1-343]()`, `[opencti-worker/src/message_queue_consumer.py:1-105]()`, `[opencti-worker/src/push_handler.py:1-285]()`, `[opencti-worker/src/listen_handler.py:1-87]()`, `[opencti-worker/src/thread_pool_selector.py:1-57]()`

---

# Code Entity Mapping: System Components vs. Code Files

```mermaid
graph LR
    WorkerClass["Worker [opencti-worker/src/worker.py]"]
    MQConsumer["MessageQueueConsumer [opencti-worker/src/message_queue_consumer.py]"]
    PushHandlerClass["PushHandler [opencti-worker/src/push_handler.py]"]
    ListenHandlerClass["ListenHandler [opencti-worker/src/listen_handler.py]"]
    ThreadPoolSelectorClass["ThreadPoolSelector [opencti-worker/src/thread_pool_selector.py]"]

    WorkerClass --> MQConsumer
    MQConsumer --> PushHandlerClass
    MQConsumer --> ListenHandlerClass

    WorkerClass --> ThreadPoolSelectorClass
    PushHandlerClass --> OpenCTIApiClient["OpenCTIApiClient"]
    ListenHandlerClass --> OpenCTIApiClient
```

Sources: `[opencti-worker/src/worker.py:52-331]()`, `[opencti-worker/src/message_queue_consumer.py:11-105]()`, `[opencti-worker/src/push_handler.py:15-285]()`, `[opencti-worker/src/listen_handler.py:19-87]()`, `[opencti-worker/src/thread_pool_selector.py:7-57]()`

---

# Page: RabbitMQ Queue Management

# RabbitMQ Queue Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/database/rabbitmq.js](opencti-platform/opencti-graphql/src/database/rabbitmq.js)
- [opencti-platform/opencti-graphql/src/domain/connector.ts](opencti-platform/opencti-graphql/src/domain/connector.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/rabbitmq-test.ts)
- [opencti-worker/src/listen_handler.py](opencti-worker/src/listen_handler.py)
- [opencti-worker/src/message_queue_consumer.py](opencti-worker/src/message_queue_consumer.py)
- [opencti-worker/src/push_handler.py](opencti-worker/src/push_handler.py)
- [opencti-worker/src/thread_pool_selector.py](opencti-worker/src/thread_pool_selector.py)
- [opencti-worker/src/worker.py](opencti-worker/src/worker.py)
- [opencti-worker/tests/test_message_queue_consumer_resilience.py](opencti-worker/tests/test_message_queue_consumer_resilience.py)
- [opencti-worker/tests/test_push_handler_resilience.py](opencti-worker/tests/test_push_handler_resilience.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of RabbitMQ queue management within OpenCTI. It covers critical aspects such as queue naming conventions (notably the `push_` and `listen_` prefixes), exchange routing strategies, queue lifecycle management, the enforcement of queue consistency, persistent confirm channels for message publishing, and the registration of queues used by connectors.

The content targets backend engineers and developers working with the OpenCTI worker system and backend RabbitMQ integration. Understanding these fundamentals is essential for maintaining reliable asynchronous messaging and seamless connector interaction.

For related details, see the worker consumption architecture in [3.1 Worker Architecture](3.1) and the connector system in [3.3 Connector Integration](3.3).

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:1-163`[], `opencti-worker/src/worker.py:1-190`[]

---

## Queue Architecture Overview

OpenCTI employs a dual-exchange RabbitMQ topology to separate concerns between worker ingestion flows (`WORKER_EXCHANGE`) and connector webhook callback flows (`CONNECTOR_EXCHANGE`). All queues are systematically named and strictly follow a naming convention based on their function and owning connector. 

### Exchanges and Queue Types

```mermaid
graph TB
    subgraph "Exchange Layer"
        WORKER_EX["WORKER_EXCHANGE<br/>opencti_amqp.worker.exchange<br/>(direct)"]
        CONNECTOR_EX["CONNECTOR_EXCHANGE<br/>opencti_amqp.connector.exchange<br/>(direct)"]
    end
    
    subgraph "Queue Types"
        PUSH_Q["Push Queues<br/>opencti_push_{connector_id}<br/>Data ingestion"]
        LISTEN_Q["Listen Queues<br/>opencti_listen_{connector_id}<br/>Webhook callbacks"]
    end
    
    subgraph "Routing Keys"
        PUSH_RK["opencti_push_routing_{connector_id}"]
        LISTEN_RK["opencti_listen_routing_{connector_id}"]
    end
    
    WORKER_EX -->|"Push Routing Key"| PUSH_RK
    PUSH_RK -->|Routes to| PUSH_Q
    
    CONNECTOR_EX -->|"Listen Routing Key"| LISTEN_RK
    LISTEN_RK -->|Routes to| LISTEN_Q
    
    subgraph "Message Flow Overview"
        API["GraphQL API"]
        WORKER["Worker (opencti-worker/src/worker.py)"]
        EXT_CONN["External Connector"]
    end
    
    API -->|"pushToWorkerForConnector()"| WORKER_EX
    PUSH_Q --> WORKER
    WORKER -->|"Processed Results"| API
    
    API -->|"pushToConnector()"| CONNECTOR_EX
    LISTEN_Q --> WORKER
    WORKER -->|"HTTP POST (ListenHandler)"| EXT_CONN
```

**Explanation:**

- The `WORKER_EXCHANGE` (direct exchange) routes messages to **Push Queues**, which workers consume for STIX bundle ingestion `[opencti-platform/opencti-graphql/src/database/rabbitmq.js:19]`.
- The `CONNECTOR_EXCHANGE` (direct exchange) routes messages to **Listen Queues**, used for webhook callback communication from workers to connectors `[opencti-platform/opencti-graphql/src/database/rabbitmq.js:18]`.
- Routing keys are consistently prefixed by queue type (push vs listen) and suffixed by connector or queue ID.

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-33`[], `opencti-worker/src/worker.py:51-190`[]

---

## Queue Naming Conventions

OpenCTI enforces a disciplined queue naming scheme to distinguish queue roles and ownership.

### Queue Name Structure and Examples

```mermaid
graph LR
    PREFIX["RABBIT_QUEUE_PREFIX<br/>(typically 'opencti_')"]
    TYPE["Queue Type Prefix<br/>(push_ or listen_)"]
    ID["Connector or Queue Identifier"]
    
    PREFIX --> TYPE
    TYPE --> ID
    
    EXAMPLE_PUSH["Example Push Queue<br/>opencti_push_12345"]
    EXAMPLE_LISTEN["Example Listen Queue<br/>opencti_listen_12345"]
    EXAMPLE_BACKGROUND["Example Background Task Queue<br/>opencti_push_background-task-0"]
```

### Queue Categories and Patterns

| Category           | Push Queue Pattern                  | Listen Queue Pattern                | Notes                                                  |
|--------------------|-----------------------------------|-----------------------------------|--------------------------------------------------------|
| External Connectors | `opencti_push_{connector_id}`     | `opencti_listen_{connector_id}`   | One push and one listen queue per registered connector |
| Background Tasks    | `opencti_push_background-task-{0-N}` | N/A                               | Multiple queues to balance workload; configurable count |
| Playbooks          | `opencti_push_{playbook_id}`       | N/A                               | Dedicated queue for each playbook                      |
| Synchronizers      | `opencti_push_{sync_id}`            | N/A                               | Dedicated queue per external platform synchronizer     |
| Dead Letter         | `opencti_push_too-large-bundle`    | N/A                               | For bundles exceeding size limits                       |

These prefixes and suffixes help systematically organize queues in the messaging system and prevent naming collisions.

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:9-33`[]

---

## Exchange Routing and Bindings

### Exchange Configuration

Both `WORKER_EXCHANGE` and `CONNECTOR_EXCHANGE` are defined as **direct** and **durable** exchanges, ensuring messages survive broker restarts.

```mermaid
graph TB
    subgraph "WORKER_EXCHANGE Setup"
        WE_TYPE["Type: direct"]
        WE_DURABLE["Durable: true"]
        WE_AUTO["AutoDelete: false"]
    end
    
    subgraph "CONNECTOR_EXCHANGE Setup"
        CE_TYPE["Type: direct"]
        CE_DURABLE["Durable: true"]
        CE_AUTO["AutoDelete: false"]
    end
    
    subgraph "Queue Bindings"
        ASSERT_EX["assertExchange()"]
        ASSERT_Q["assertQueue()"]
        BIND_Q["bindQueue()"]
    end
    
    ASSERT_EX --> ASSERT_Q --> BIND_Q
    BIND_Q -->|"Push queue bind to"| WE_TYPE
    BIND_Q -->|"Listen queue bind to"| CE_TYPE
```

RabbitMQ exchanges must be asserted before queues are bound. Queues are created with specific binding arguments to the exchanges with the routing keys described earlier.

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:18-20`[]

---

## Queue Registration and Lifecycle

### Connector Queue Registration

The core function `registerConnectorQueues()` manages queue creation and binding for a connector:

1. Asserts the exchanges (`WORKER_EXCHANGE` and `CONNECTOR_EXCHANGE`).
2. Creates the listen queue (if applicable) and binds it to the connector exchange with the listen routing key.
3. Creates the push queue and binds it to the worker exchange with the push routing key.
4. Applies queue arguments including the type of queue (classic, quorum, stream) and metadata about the connector.

```mermaid
sequenceDiagram
    participant API as GraphQL API (opencti-graphql)
    participant AMQP as RabbitMQ Broker
    participant Channel as AMQP Confirm Channel
    
    API->>AMQP: Establish AMQP connection & create confirm channel
    Channel->>Channel: assertExchange(CONNECTOR_EXCHANGE)
    Channel->>Channel: assertExchange(WORKER_EXCHANGE)
    
    alt listen_callback_uri present
      Channel->>Channel: assertQueue(listen_queue)
      Channel->>Channel: bindQueue(listen_queue, CONNECTOR_EXCHANGE, listen_routing)
    end
    
    Channel->>Channel: assertQueue(push_queue)
    Channel->>Channel: bindQueue(push_queue, WORKER_EXCHANGE, push_routing)
    
    Channel->>AMQP: Close channel and connection
    AMQP->>API: Return connector queue configuration
```

This function handles queue lifecycle ops systematically to enable workers and connectors to exchange messages reliably.

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:65-160`[], `opencti-platform/opencti-graphql/src/domain/connector.ts:6`[]

### Queue Consistency Enforcement

The function `enforceQueuesConsistency()` iterates over all connectors, playbooks, and synchronizers to ensure their queues are registered (re-created if missing). It is typically invoked during platform initialization to maintain messaging integrity after restarts or configuration changes.

```mermaid
graph TD
    START["enforceQueuesConsistency()"]
    
    CONNECTORS["Retrieve all connectors<br/>fullEntitiesList(ENTITY_TYPE_CONNECTOR)"]
    PLAYBOOKS["Retrieve all playbooks<br/>getInternalPlaybookQueues()"]
    SYNCS["Retrieve all syncs<br/>getInternalSyncQueues()"]
    
    LOOP_CONN["For each connector"]
    LOOP_PLAY["For each playbook"]
    LOOP_SYNC["For each sync"]
    
    REGISTER_CONN["registerConnectorQueues(id, name, type, scope)"]
    REGISTER_PLAY["registerConnectorQueues(id, name, type, scope)"]
    REGISTER_SYNC["registerConnectorQueues(id, name, type, scope)"]
    
    START --> CONNECTORS
    START --> PLAYBOOKS
    START --> SYNCS
    
    CONNECTORS --> LOOP_CONN --> REGISTER_CONN
    PLAYBOOKS --> LOOP_PLAY --> REGISTER_PLAY
    SYNCS --> LOOP_SYNC --> REGISTER_SYNC
```

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:306-326`[]

---

## Persistent Confirm Channels and Publishing

OpenCTI maintains a **persistent AMQP connection** and a **confirm channel** for sequential, reliable message publishing `[opencti-platform/opencti-graphql/src/database/rabbitmq.js:65-160]`. This connection automatically reconnects with exponential backoff (`RECONNECT_INITIAL_DELAY`, `RECONNECT_MAX_DELAY`, `RECONNECT_MULTIPLIER`) in case of disconnections, avoiding message loss or duplicate sends.

### Publishing Helper Functions

Two helper functions simplify message publishing to exchanges with the appropriate routing keys:

- `pushToWorkerForConnector(connectorId, message)`: Publishes to `WORKER_EXCHANGE` using the push routing key `[opencti-platform/opencti-graphql/src/database/rabbitmq.js:19]`.
- `pushToConnector(connectorId, message)`: Publishes to `CONNECTOR_EXCHANGE` using the listen routing key `[opencti-platform/opencti-graphql/src/database/rabbitmq.js:18]`.

These helpers utilize the persistent confirm channel (`createConfirmChannel`) to guarantee delivery acknowledgments from the broker.

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:65-160`[]

---

# Summary Diagram: System Name to Code Entity Mapping

```mermaid
graph LR
    API["GraphQL API"] -->|Register queues| RegisterQueues["registerConnectorQueues()"]
    API -->|Push messages| PushToWorker["pushToWorkerForConnector()"]
    API -->|Push to connector queues| PushToConnector["pushToConnector()"]
    API -->|Fetch connectors| WorkerFetch["Worker: fetchConnectorList()"]
    
    WorkerFetch -->|Manage consumers| WorkerClass["Worker class, opencti-worker/src/worker.py"]
    WorkerClass --> CreateConsumer["Create MessageQueueConsumer (push & listen)"]
    
    CreateConsumer --> MqConsumer["MessageQueueConsumer, opencti-worker/src/message_queue_consumer.py"]
    MqConsumer --> PushHandlerClass["PushHandler, opencti-worker/src/push_handler.py"]
    MqConsumer --> ListenHandlerClass["ListenHandler, opencti-worker/src/listen_handler.py"]
    
    API -->|Enforce queues on init| EnforceQueues["enforceQueuesConsistency()"]

    subgraph RabbitMQ
        WorkerExchange["WORKER_EXCHANGE / opencti_amqp.worker.exchange"]
        ConnectorExchange["CONNECTOR_EXCHANGE / opencti_amqp.connector.exchange"]
        PushQueues["Push Queues: opencti_push_*"]
        ListenQueues["Listen Queues: opencti_listen_*"]
    end
    RegisterQueues --> WorkerExchange
    RegisterQueues --> ConnectorExchange
    WorkerExchange --> PushQueues
    ConnectorExchange --> ListenQueues
    
    PushToWorker --> WorkerExchange
    PushToConnector --> ConnectorExchange
    PushQueues --> MqConsumer
    ListenQueues --> MqConsumer
```

Sources: `opencti-platform/opencti-graphql/src/database/rabbitmq.js:1-163`[], `opencti-worker/src/worker.py:50-190`[], `opencti-worker/src/message_queue_consumer.py:10-106`[], `opencti-worker/src/push_handler.py:10-165`[]

---

---

# Page: Connector Integration

# Connector Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-python/pycti/connector/opencti_connector_helper.py](client-python/pycti/connector/opencti_connector_helper.py)
- [client-python/tests/01-unit/connector/test_ping_alive_state_sync.py](client-python/tests/01-unit/connector/test_ping_alive_state_sync.py)
- [client-python/tests/01-unit/connector_helper/__init__.py](client-python/tests/01-unit/connector_helper/__init__.py)
- [client-python/tests/01-unit/connector_helper/test_api_listen_concurrency.py](client-python/tests/01-unit/connector_helper/test_api_listen_concurrency.py)
- [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py](client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py)
- [client-python/tests/01-unit/connector_helper/test_rate_limiter.py](client-python/tests/01-unit/connector_helper/test_rate_limiter.py)
- [opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorsStatus.tsx](opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorsStatus.tsx)
- [opencti-platform/opencti-front/src/private/components/data/connectors/SortConnectorsHeader.tsx](opencti-platform/opencti-front/src/private/components/data/connectors/SortConnectorsHeader.tsx)
- [opencti-platform/opencti-graphql/src/database/repository.js](opencti-platform/opencti-graphql/src/database/repository.js)
- [opencti-platform/opencti-graphql/src/domain/connector.ts](opencti-platform/opencti-graphql/src/domain/connector.ts)
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts](opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-repository.ts](opencti-platform/opencti-graphql/src/modules/catalog/catalog-repository.ts)
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-resolver.ts](opencti-platform/opencti-graphql/src/modules/catalog/catalog-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-types.ts](opencti-platform/opencti-graphql/src/modules/catalog/catalog-types.ts)
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog.graphql](opencti-platform/opencti-graphql/src/modules/catalog/catalog.graphql)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/connector-ping-state-consistency-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/connector-ping-state-consistency-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/catalog/catalog-repository-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/catalog/catalog-repository-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/catalog/catalog-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/catalog/catalog-resolver-test.ts)

</details>



## Purpose and Scope

This document describes how external connectors integrate with the OpenCTI platform through the worker system and the Ingestion Catalog. Connectors are standalone processes that extend OpenCTI's functionalities by importing data, enriching entities, performing analysis, exporting information, and triggering notifications. This page details the external connector system, various connector types, the Python client helper `OpenCTIConnectorHelper`, webhook callback mechanisms, connector lifecycle and work tracking, the Ingestion Catalog, and the Connectors Status UI.

For core worker concepts such as thread pool management and message consumption, refer to [Worker Architecture (3.1)](). For RabbitMQ queue naming, exchange routing, and lifecycle management, see [RabbitMQ Queue Management (3.2)]().

Sources: [client-python/pycti/connector/opencti_connector_helper.py:1-18]()

---

## Connector Types and Architecture

OpenCTI connectors are categorized by their operational roles in the threat intelligence lifecycle. Connectors can either be built-in (native to platform) or external (third-party or user-developed). Some external connectors are "managed" and deployed automatically by the `ConnectorManager` from the Ingestion Catalog.

```mermaid
graph TB
    subgraph "ConnectorTypes"
        IMPORT["CONNECTOR_INTERNAL_IMPORT_FILE"]
        ENRICH["CONNECTOR_INTERNAL_ENRICHMENT"]
        ANALYSIS["CONNECTOR_INTERNAL_ANALYSIS"]
        EXPORT["CONNECTOR_INTERNAL_EXPORT_FILE"]
        NOTIFICATION["CONNECTOR_INTERNAL_NOTIFICATION"]
    end

    subgraph "ExecutionPatterns"
        PUSH["push_ queues"]
        LISTEN["listen_ queues"]
    end

    subgraph "ConnectorDeployment"
        BUILTIN["builtInConnector"]
        EXTERNAL["ExternalConnectors"]
        MANAGED["managedConnectorAdd"]
    end

    IMPORT --> PUSH
    ENRICH --> PUSH
    ANALYSIS --> PUSH
    EXPORT --> PUSH
    NOTIFICATION --> PUSH

    IMPORT -.-> LISTEN
    ENRICH -.-> LISTEN

    IMPORT --> EXTERNAL
    ENRICH --> EXTERNAL
    ANALYSIS --> EXTERNAL

    IMPORT --> BUILTIN
    EXPORT --> BUILTIN

    IMPORT --> MANAGED
    ENRICH --> MANAGED
```

Sources: [opencti-platform/opencti-graphql/src/schema/general.js:13-17](), [opencti-platform/opencti-graphql/src/database/repository.js:5-10]()

**Connector Type Constants:**

| Type           | Constant                       | Purpose                                                       |
|----------------|-------------------------------|---------------------------------------------------------------|
| Import         | `CONNECTOR_INTERNAL_IMPORT_FILE`       | Ingests STIX bundles, CSV files, external feeds             |
| Enrichment     | `CONNECTOR_INTERNAL_ENRICHMENT`         | Augments entities with data from external sources            |
| Analysis       | `CONNECTOR_INTERNAL_ANALYSIS`            | Performs automated analysis like malware scans or YARA rules |
| Export         | `CONNECTOR_INTERNAL_EXPORT_FILE`         | Generates reports or exports such as STIX, PDF, CSV          |
| Notification   | `CONNECTOR_INTERNAL_NOTIFICATION`        | Sends alerts to external systems (email, Slack, webhooks)    |

Sources: [opencti-platform/opencti-graphql/src/schema/general.js:13-17](), [opencti-platform/opencti-graphql/src/database/repository.js:5-10]()

---

## Connector Registration and Configuration

Connectors register with the OpenCTI platform via GraphQL mutations and receive dedicated RabbitMQ queues and authentication tokens for communication.

### Registration Flow

1. **Entity Creation:** Connector registration creates the connector entity in the database, validating input configuration and type [opencti-platform/opencti-graphql/src/domain/connector.ts:3-15]()
2. **Queue Provisioning:** RabbitMQ queues are created and bound using `registerConnectorQueues` [opencti-platform/opencti-graphql/src/database/repository.js:6-6]()
3. **Authentication:** A dedicated user is linked to the connector. For managed connectors deployed via the Catalog, a composer token (`COMPOSER_TOKEN`) is generated, encrypted with the `ConnectorManager`'s public key via `encryptValue`, and cached in Redis with expiration [opencti-platform/opencti-graphql/src/database/repository.js:100-147]()

### Heartbeat and Status

Connectors maintain their active status by periodically invoking `pingConnector`, which updates their `updated_at` timestamp. A connector is evaluated as active via `completeConnector` if updated within the last 5 minutes [opencti-platform/opencti-graphql/src/database/repository.js:44-63]()

Sources: [opencti-platform/opencti-graphql/src/domain/connector.ts:115-147](), [opencti-platform/opencti-graphql/src/database/repository.js:44-147]()

---

## Ingestion Catalog and Managed Connectors

The Ingestion Catalog provides a UI-driven catalog of pre-defined connector contracts (`CatalogContract`) enabling standardized configuration and deployment.

### Contract Schema and Deployment

- **Contract Definition:** Managed connectors rely on `CatalogContract` entities storing container images (`container_image`), JSON schemas (`config_schema`), and validation constraints [opencti-platform/opencti-graphql/src/modules/catalog/catalog-types.ts:37-70]()
- **Validation and Normalization:** Configuration schemas are compiled using `getOrCompileValidator` backed by `Ajv` with format checks for URIs, passwords, and emails [opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts:61-71]()
- **Sensitive Data Encryption:** Password and sensitive properties are processed and encrypted using `processPasswordConfigurationValue` and `encryptValue` before storage [opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts:84-110]()

```mermaid
graph TD
    subgraph "CatalogSystem"
        Contract["CatalogContract"]
        Validator["getOrCompileValidator"]
        Encrypt["encryptValue"]
        Repository["findCatalogContractsBySlug"]
    end

    Contract --> Validator
    Contract --> Encrypt
    Repository --> Contract
```

Sources: [opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts:61-110](), [opencti-platform/opencti-graphql/src/modules/catalog/catalog-repository.ts:195-216]()

---

## pycti OpenCTIConnectorHelper Library

The Python client library `pycti` provides `OpenCTIConnectorHelper` to abstract platform interaction, RabbitMQ communication, and batching workflows.

### Key Components

- **Configuration Loading:** `get_config_variable` resolves variables with precedence: environment variables override YAML settings, which override default values [client-python/pycti/connector/opencti_connector_helper.py:99-173]()
- **Batch Processing Wrapper:** `BatchCallbackWrapper` manages message batching based on `batch_size` and `batch_timeout`, ensuring orderly flushing on shutdown or limits [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:53-196]()
- **Queue and Stream Integration:** Connectors consume messages via `ListenQueue` or stream events via `ListenStream` [client-python/pycti/connector/opencti_connector_helper.py:7-13]()

```mermaid
graph TD
    subgraph "pyctiConnectorClient"
        Helper["OpenCTIConnectorHelper"]
        Config["get_config_variable"]
        Wrapper["BatchCallbackWrapper"]
    end

    Config --> Helper
    Helper --> Wrapper
```

Sources: [client-python/pycti/connector/opencti_connector_helper.py:99-173](), [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:53-196]()

---

## Connector Lifecycle and Work Tracking

### Work Entities

Connector operations are recorded as `Work` entities (`ENTITY_TYPE_WORK`).

- **Status Computation:** `computeWorkStatus` checks if a work is completed or queries Redis via `redisGetWork` for running progress metrics [opencti-platform/opencti-graphql/src/domain/connector.ts:102-110]()
- **Connector Association:** `connectorForWork` loads the parent connector entity from a given work ID [opencti-platform/opencti-graphql/src/domain/connector.ts:96-100]()
- **Cleanup:** `deleteWorkForConnector` purges historical work entries associated with a specific connector ID [opencti-platform/opencti-graphql/src/domain/connector.ts:51-51]()

Sources: [opencti-platform/opencti-graphql/src/domain/connector.ts:51-110]()

---

## Webhook Callbacks and Listen Pattern

Connectors operating in the listen pattern establish an embedded FastAPI web server (`app = FastAPI()`) inside `OpenCTIConnectorHelper` to ingest webhook payloads or HTTP callbacks asynchronously [client-python/pycti/connector/opencti_connector_helper.py:47-66]().

Sources: [client-python/pycti/connector/opencti_connector_helper.py:47-66]()

---

## Connectors Status and Metrics UI

The React component `ConnectorsStatusContent` renders the health, logs, and queue backlog for all registered connectors.

### Queue Metrics Extraction

The frontend parses RabbitMQ queues (`queues` array) and maps names containing `push_` or `listen_` back to individual connector IDs to aggregate total pending messages per connector in a single pass [opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorsStatus.tsx:142-164]().

```mermaid
graph LR
    subgraph "ConnectorsStatusUI"
        Status["ConnectorsStatusContent"]
        QueueParsing["queueMessagesByConnector"]
        StateData["ConnectorsStateQuery"]
    end

    StateData --> QueueParsing
    QueueParsing --> Status
```

Sources: [opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorsStatus.tsx:87-164]()

---

# Sources

- [client-python/pycti/connector/opencti_connector_helper.py:1-173]()
- [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:53-196]()
- [opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorsStatus.tsx:87-164]()
- [opencti-platform/opencti-graphql/src/database/repository.js:5-147]()
- [opencti-platform/opencti-graphql/src/domain/connector.ts:3-110]()
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-domain.ts:61-110]()
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-repository.ts:195-216]()
- [opencti-platform/opencti-graphql/src/modules/catalog/catalog-types.ts:37-70]()
- [opencti-platform/opencti-graphql/src/schema/general.js:13-17]()

---

# Page: STIX Data Model

# STIX Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx](opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx)
- [opencti-platform/opencti-graphql/src/database/stix.ts](opencti-platform/opencti-graphql/src/database/stix.ts)
- [opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts](opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts](opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts](opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts](opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case.ts](opencti-platform/opencti-graphql/src/modules/case/case.ts)
- [opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts](opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts)
- [opencti-platform/opencti-graphql/src/modules/channel/channel.ts](opencti-platform/opencti-graphql/src/modules/channel/channel.ts)
- [opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts](opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts)
- [opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts](opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-converter.ts](opencti-platform/opencti-graphql/src/modules/event/event-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-types.ts](opencti-platform/opencti-graphql/src/modules/event/event-types.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event.ts](opencti-platform/opencti-graphql/src/modules/event/event.ts)
- [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts](opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts)
- [opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts](opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts)
- [opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts](opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts)
- [opencti-platform/opencti-graphql/src/modules/organization/organization.ts](opencti-platform/opencti-graphql/src/modules/organization/organization.ts)
- [opencti-platform/opencti-graphql/src/modules/task/task.ts](opencti-platform/opencti-graphql/src/modules/task/task.ts)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts)
- [opencti-platform/opencti-graphql/src/schema/module.ts](opencti-platform/opencti-graphql/src/schema/module.ts)
- [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts](opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts)

</details>



This document describes the data model architecture used in OpenCTI, which is built on the STIX 2.1 (Structured Threat Information eXchange) standard with OpenCTI-specific extensions. The data model provides the foundation for storing, organizing, and relating cyber threat intelligence information.

For information about how this data is accessed and manipulated through the API layer, see [GraphQL API Server](#2.1). For details on how data flows through the system's background processing, see [Worker Architecture](#3.1).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:111-111]()

## STIX-Based Object Hierarchy

OpenCTI's data model follows the STIX 2.1 specification as its core foundation, extended with OpenCTI-specific object types and relationships. The system organizes all data into a hierarchical structure of objects and relationships defined in the GraphQL schema via module definitions (`ModuleDefinition`) [opencti-platform/opencti-graphql/src/schema/module.ts:40-71]().

```mermaid
graph TB
    STIX["STIX Objects"]
    
    SDO["STIX Domain Objects<br/>'StixDomainObject'"]
    SCO["STIX Cyber Observables<br/>'StixCyberObservable'"]  
    SRO["STIX Relationship Objects<br/>'StixRelationship'"]
    SMO["STIX Meta Objects<br/>'StixMetaObject'"]
    
    INTERNAL["Internal Objects<br/>'BasicObject'"]
    
    SDO_TYPES["• Attack Pattern<br/>• Campaign<br/>• Course of Action<br/>• Identity<br/>• Incident<br/>• Infrastructure<br/>• Intrusion Set<br/>• Location<br/>• Malware<br/>• Note<br/>• Opinion<br/>• Report<br/>• Threat Actor<br/>• Tool<br/>• Vulnerability<br/>• Channel<br/>• Event<br/>• Case"]
    
    SCO_TYPES["• Artifact<br/>• Autonomous System<br/>• Directory<br/>• Domain Name<br/>• Email Address<br/>• File<br/>• IPv4/IPv6 Address<br/>• MAC Address<br/>• Network Traffic<br/>• Process<br/>• Software<br/>• URL<br/>• User Account<br/>• Windows Registry"]
    
    SRO_TYPES["• Core Relationships<br/>• Sighting Relationships<br/>• Ref Relationships"]
    
    SMO_TYPES["• Marking Definition<br/>• Label<br/>• Kill Chain Phase<br/>• External Reference"]
    
    INTERNAL_TYPES["• User<br/>• Group<br/>• Role<br/>• Connector<br/>• Work<br/>• Rule"]
    
    STIX --> SDO
    STIX --> SCO
    STIX --> SRO
    STIX --> SMO
    
    SDO --> SDO_TYPES
    SCO --> SCO_TYPES
    SRO --> SRO_TYPES
    SMO --> SMO_TYPES
    
    INTERNAL --> INTERNAL_TYPES
```

This hierarchy lays out the main categories of objects in OpenCTI's STIX model:

- **STIX Domain Objects (SDOs):** Represent high-level threat intelligence entities such as Campaigns, Threat Actors, Reports, Malware, Channels [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-55](), and Events [opencti-platform/opencti-graphql/src/modules/event/event.ts:11-17]().
- **STIX Cyber Observables (SCOs):** Technical artifacts like files, IP addresses, processes, network traffic, etc.
- **STIX Relationship Objects:** Model connections between entities and observables, divided into Core Relationships (e.g., `RELATION_USES`, `RELATION_TARGETS`) [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-8](), Sightings, and Reference Relationships (`relationsRefs`).
- **STIX Meta Objects:** Supporting objects like Marking Definitions, Labels, and Kill Chain Phases.
- **Internal Objects:** OpenCTI-specific internal entities such as Users, Groups, Connectors, and Work items.

For details on managing these entities, including SDO and SCO specific operations, validation, enrichment, and the observable-to-indicator promotion workflow, see [STIX Entity Management](#4.1).

Sources: [opencti-platform/opencti-graphql/src/schema/module.ts:40-71](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-55]()

## Standard Identifier System

OpenCTI implements a deterministic identifier generation system that creates unique IDs for objects based on their essential properties (e.g., `NAME_FIELD` and internal resolvers) [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:56-65](). This system ensures data consistency and enables proper deduplication across the platform.

```mermaid
graph TB
    input["StixIdInputData"]
    generateStandardId["generateStandardId"]
    
    schema_logic["opencti-graphql/src/database/stix.ts"]
    
    typeCheck["ObjectTypeCheck"]
    isStixCyberObservable["isStixCyberObservable"]
    isInternalObject["BasicObject"]
    
    uuidv5["UUIDv5Computation"]
    uuidv1["UUIDv1Transient"]
    
    finalId["StandardID_TypeUUID"]
    
    input --> generateStandardId
    generateStandardId --> schema_logic
    schema_logic --> typeCheck
    
    typeCheck --> uuidv5
    typeCheck --> uuidv1
    
    uuidv5 --> finalId
    uuidv1 --> finalId
```

The platform uses specialized UUID approaches leveraging UUIDv5 (namespace-based) and UUIDv1 (timestamp-based via `uuid-time`) to generate STIX IDs, handled via `cleanStixIds` and `onlyStableStixIds` [opencti-platform/opencti-graphql/src/database/stix.ts:110-135](). 

For a deep dive into UUID strategies, canonicalization, alias IDs, contribution definitions, attribute registration, and identifier migrations, see [Identifier Generation and Schema](#4.3).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:110-135](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:56-65]()

## Relationship System

OpenCTI implements three primary types of relationships to model connections between objects: Core, Sighting, and Reference relationships (`relationsRefs`).

```mermaid
graph TB
    abstractStixRelationship["StixRelationship"]
    
    abstractStixCoreRelationship["StixCoreRelationship"]
    stixSightingRelationship["StixSightingRelationship"]
    abstractStixRefRelationship["StixRefRelationship"]
    
    stixCoreRelationshipsMapping["stixCoreRelationshipsMapping"]
    
    coreRelTypes["CoreRelationshipTypes_uses_indicates_targets"]
    
    refTypes["RefRelationshipTypes_objectMarking_createdBy"]
    
    abstractStixRelationship --> abstractStixCoreRelationship
    abstractStixRelationship --> stixSightingRelationship
    abstractStixRelationship --> abstractStixRefRelationship
    
    abstractStixCoreRelationship --> stixCoreRelationshipsMapping
    abstractStixRefRelationship --> refTypes
    stixCoreRelationshipsMapping --> coreRelTypes
```

The `stixCoreRelationshipsMapping` object defines allowed relationship types between entity pairs, categorized into built-in (`REL_BUILT_IN`), new (`REL_NEW`), or extended (`REL_EXTENDED`) types [opencti-platform/opencti-graphql/src/database/stix.ts:137-182](). For instance, channel definitions specify allowed `relations` and `relationsRefs` [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-156]().

For details on relationship types, `stixCoreRelationshipsMapping`, relationship validation, schema extensions, the `stix.ts` converter, and STIX 2.0 backward compatibility, see [STIX Relationships and Validation](#4.2).

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:137-182](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-156](), [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-68]()

## Container Objects and Data Organization

OpenCTI provides container objects like Reports, Groupings (`ENTITY_TYPE_CONTAINER_GROUPING`) [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:9-17](), Cases (`ENTITY_TYPE_CONTAINER_CASE_RFI`) [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts:14-17](), Tasks (`ENTITY_TYPE_CONTAINER_TASK`) [opencti-platform/opencti-graphql/src/modules/task/task.ts:13-15](), and Observed Data to organize and group related intelligence data. These containers facilitate analytical workflows and investigations by associating collections of related entities through schema attributes and reference relationships.

```mermaid
graph TB
    CONTAINER["ContainerObjects"]
    
    REPORT["Report"]
    GROUPING["Grouping"]
    CASE["Case"]
    TASK["Task"]
    
    OBJECTS["ContainsObjects_objectsField"]
    
    CONTAINER --> REPORT
    CONTAINER --> GROUPING
    CONTAINER --> CASE
    CONTAINER --> TASK
    
    REPORT --> OBJECTS
    GROUPING --> OBJECTS
    CASE --> OBJECTS
    TASK --> OBJECTS
```

Containers use specialized attributes (such as `authorizedMembers` and context properties) to control visibility and structuring across analytical workflows [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:35-43]().

For details on container entity management, CRUD operations, and workflows, see [STIX Entity Management](#4.1).

Sources: [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts:9-43](), [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts:11-47](), [opencti-platform/opencti-graphql/src/modules/task/task.ts:10-39]()

---

This page provides a high-level overview of the OpenCTI STIX 2.1 data model implementation, object hierarchy, relationship systems, and identifier generation. For detailed operational and technical insights, please refer to the following child pages:

- [STIX Entity Management](#4.1) — Document STIX Domain Objects (SDOs), Cyber Observables (SCOs), entity CRUD, validation, enrichment, indicator decay, and the observable-to-indicator promotion workflow.
- [STIX Relationships and Validation](#4.2) — Explain relationship types (core, ref, sighting), stixCoreRelationshipsMapping, relationship validation, schema extensions, the stix.ts converter, and STIX 2.0 backward compatibility.
- [Identifier Generation and Schema](#4.3) — Document STIX ID generation, UUID strategies, standard ID computation via UUIDv5, contribution definitions, canonicalization, alias IDs, attribute registration, and identifier migrations.
- [Entity Settings, Vocabularies and Workflows](#4.4) — Document entity settings (attribute customization, mandatory fields), open vocabularies, status templates, workflow/status transitions, labels, markings and kill chain phases.

Sources: [opencti-platform/opencti-graphql/src/database/stix.ts:111-135](), [opencti-platform/opencti-graphql/src/modules/channel/channel.ts:49-164]()

---

# Page: STIX Entity Management

# STIX Entity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/common/files/FileLine.tsx](opencti-platform/opencti-front/src/private/components/common/files/FileLine.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/FileWork.jsx](opencti-platform/opencti-front/src/private/components/common/files/FileWork.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/securityPlatforms/Root.tsx](opencti-platform/opencti-front/src/private/components/entities/securityPlatforms/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationshipLine.tsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationshipLine.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationshipsDonut.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationshipsDonut.jsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntity.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntity.jsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntityStixCyberObservablesLines.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntityStixCyberObservablesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntityStixDomainObjectsLines.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreationFromEntityStixDomainObjectsLines.jsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipOverview.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/Root.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/Root.tsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/Root.tsx)
- [opencti-platform/opencti-graphql/src/domain/note.js](opencti-platform/opencti-graphql/src/domain/note.js)
- [opencti-platform/opencti-graphql/src/domain/observedData.js](opencti-platform/opencti-graphql/src/domain/observedData.js)
- [opencti-platform/opencti-graphql/src/domain/opinion.js](opencti-platform/opencti-graphql/src/domain/opinion.js)
- [opencti-platform/opencti-graphql/src/domain/report.js](opencti-platform/opencti-graphql/src/domain/report.js)
- [opencti-platform/opencti-graphql/src/domain/stix.js](opencti-platform/opencti-graphql/src/domain/stix.js)
- [opencti-platform/opencti-graphql/src/domain/stixCoreObject.js](opencti-platform/opencti-graphql/src/domain/stixCoreObject.js)
- [opencti-platform/opencti-graphql/src/domain/stixCoreRelationship.js](opencti-platform/opencti-graphql/src/domain/stixCoreRelationship.js)
- [opencti-platform/opencti-graphql/src/domain/stixCyberObservable.js](opencti-platform/opencti-graphql/src/domain/stixCyberObservable.js)
- [opencti-platform/opencti-graphql/src/domain/stixDomainObject.js](opencti-platform/opencti-graphql/src/domain/stixDomainObject.js)
- [opencti-platform/opencti-graphql/src/domain/stixRelationship.js](opencti-platform/opencti-graphql/src/domain/stixRelationship.js)
- [opencti-platform/opencti-graphql/src/modules/case/case-resolvers.ts](opencti-platform/opencti-graphql/src/modules/case/case-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator-domain.ts](opencti-platform/opencti-graphql/src/modules/indicator/indicator-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts](opencti-platform/opencti-graphql/src/modules/internal/document/document-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/task/task-resolvers.ts](opencti-platform/opencti-graphql/src/modules/task/task-resolvers.ts)
- [opencti-platform/opencti-graphql/src/resolvers/incident.js](opencti-platform/opencti-graphql/src/resolvers/incident.js)
- [opencti-platform/opencti-graphql/src/resolvers/note.js](opencti-platform/opencti-graphql/src/resolvers/note.js)
- [opencti-platform/opencti-graphql/src/resolvers/observedData.js](opencti-platform/opencti-graphql/src/resolvers/observedData.js)
- [opencti-platform/opencti-graphql/src/resolvers/opinion.js](opencti-platform/opencti-graphql/src/resolvers/opinion.js)
- [opencti-platform/opencti-graphql/src/resolvers/report.js](opencti-platform/opencti-graphql/src/resolvers/report.js)
- [opencti-platform/opencti-graphql/src/resolvers/stix.js](opencti-platform/opencti-graphql/src/resolvers/stix.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixCoreObject.js](opencti-platform/opencti-graphql/src/resolvers/stixCoreObject.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixCoreRelationship.js](opencti-platform/opencti-graphql/src/resolvers/stixCoreRelationship.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixCyberObservable.js](opencti-platform/opencti-graphql/src/resolvers/stixCyberObservable.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixDomainObject.js](opencti-platform/opencti-graphql/src/resolvers/stixDomainObject.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixRefRelationship.js](opencti-platform/opencti-graphql/src/resolvers/stixRefRelationship.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixRelationship.js](opencti-platform/opencti-graphql/src/resolvers/stixRelationship.js)
- [opencti-platform/opencti-graphql/src/resolvers/stixSightingRelationship.js](opencti-platform/opencti-graphql/src/resolvers/stixSightingRelationship.js)
- [opencti-platform/opencti-graphql/src/schema/stixDomainObject.ts](opencti-platform/opencti-graphql/src/schema/stixDomainObject.ts)

</details>



This page documents the management of STIX entities within OpenCTI, covering STIX Domain Objects (SDOs), STIX Cyber Observables (SCOs), entity CRUD operations, attribute validation, automated enrichment, indicator decay mechanics, and the observable-to-indicator promotion workflow.

---

## 1. STIX Entity Hierarchy

OpenCTI organizes the STIX 2.1 data model around a inheritance hierarchy rooted at `ABSTRACT_STIX_CORE_OBJECT` [`[src/schema/general.js:28-37]()`]. This core type bifurcates into STIX Domain Objects (SDOs) and STIX Cyber Observables (SCOs) [`[src/schema/stixCyberObservable.js:31-35]()`].

### STIX Entity Type Hierarchy Diagram
```mermaid
flowchart TD
    CORE["ABSTRACT_STIX_CORE_OBJECT"] --> DOMAIN["ABSTRACT_STIX_DOMAIN_OBJECT"]
    CORE --> OBSERVABLE["ABSTRACT_STIX_CYBER_OBSERVABLE"]
    
    DOMAIN --> THREAT["Threat-Actor-Group, Threat-Actor-Individual, Campaign, Intrusion-Set, Malware"]
    DOMAIN --> ARSENAL["Tool, Attack-Pattern, Course-Of-Action, Vulnerability"]
    DOMAIN --> TARGETS["Individual, Sector, System, City, Country, Region, Position"]
    DOMAIN --> CONTAINERS["Report, Grouping, Note, Opinion, Case"]
    
    OBSERVABLE --> NETWORK["IPv4-Addr, IPv6-Addr, Domain-Name, URL, Network-Traffic"]
    OBSERVABLE --> FILES["StixFile, Artifact, Directory"]
    OBSERVABLE --> IDENTITY_OBS["Email-Addr, User-Account"]
    OBSERVABLE --> SYSTEM["Software, Process, Mutex, Windows-Registry-Key"]
```
**Sources:** `[src/schema/general.js:28-37]()`, `[src/schema/stixDomainObject.ts:125-158]`, `[src/schema/stixCyberObservable.js:31-35]()`

---

## 2. GraphQL Type Resolution

Because OpenCTI uses polymorphic GraphQL interfaces (such as `StixCoreObject`), the API layer dynamically resolves concrete GraphQL Object Types at runtime based on the underlying entity's `entity_type` field [`[src/resolvers/stixCoreObject.js:101-107]()`].

### Type Resolution Flow
```mermaid
flowchart TD
    QUERY["Query.stixCoreObject(id)"] --> RESOLVER["stixCoreObjectResolvers.StixCoreObject.__resolveType(obj)"]
    RESOLVER --> CHECK{"obj.entity_type is present?"}
    CHECK -->|Yes| TRANSFORM["replace(/(?:^|-|_)(w)/g, match => match.toUpperCase())"]
    TRANSFORM --> RETURN_TYPE["Return Concrete GraphQL Object Type (e.g., 'Campaign', 'Malware', 'IPv4Addr')"]
    CHECK -->|No| RETURN_UNKNOWN["Return 'Unknown'"]
```
**Sources:** `[src/resolvers/stixCoreObject.js:101-107]()`, `[src/domain/stixCoreObject.js:132-143]()`, `[src/domain/stixCyberObservable.js:54-63]()`

---

## 3. STIX Domain Objects (SDOs) and CRUD Operations

SDOs represent higher-level threat intelligence entities (e.g., campaigns, threat actors, reports). They are processed within `src/domain/stixDomainObject.js` and `src/domain/stixCoreObject.js`.

### SDO Update and Validation Flow
```mermaid
flowchart TD
    EDIT["stixDomainObjectEditField(context, user, id, input)"] --> LOAD["storeLoadById(context, user, id, ABSTRACT_STIX_DOMAIN_OBJECT)"]
    LOAD --> VAL_SCORE{"Input contains score?"}
    VAL_SCORE -->|Yes| CHECK_SCORE["checkScore(input.score)"]
    VAL_SCORE -->|No| VAL_MARK{"Input contains markings?"}
    CHECK_SCORE --> VAL_MARK
    
    VAL_MARK -->|Yes| VALIDATE_MARKING["validateMarking(user, markings)"]
    VAL_MARK -->|No| UPDATE["updateAttribute(context, user, id, input)"]
    VALIDATE_MARKING --> UPDATE
    
    UPDATE --> NOTIFY["notify(BUS_TOPICS.ABSTRACT_STIX_DOMAIN_OBJECT.EDITED_TOPIC, updated, user)"]
```
**Sources:** `[src/domain/stixDomainObject.js:10-13]()`, `[src/domain/stixCoreObject.js:4-11]()`, `[src/utils/format.js:40]()`

---

## 4. STIX Cyber Observables (SCOs) and Indicator Promotion

SCOs represent technical artifacts. The `stixCyberObservable.js` domain module handles their lifecycle, including generating standard keys and transforming observables into detection indicators [`[src/domain/stixCyberObservable.js:79-162]()`].

### Observable-to-Indicator Promotion Workflow
```mermaid
flowchart TD
    CALL["generateIndicatorFromObservable(context, user, input, observable)"] --> KEYVAL["generateKeyValueForIndicator(entityType, indicatorName, observable)"]
    KEYVAL --> HASHCHECK{"isStixCyberObservableHashedObservable(entityType)"}
    HASHCHECK -->|Yes| HASHES["Extract SHA-256, SHA-512, SHA-1, MD5 hashes"]
    HASHCHECK -->|No| PROPS["Extract pid, subject, body, fingerprint"]
    HASHES --> PATTERN["createStixPattern(context, user, key, value)"]
    PROPS --> PATTERN
    PATTERN --> ADD_IND["addIndicator(context, user, indicatorInput)"]
    ADD_IND --> LINK["Create 'basedOn' relation between indicator and observable.id"]
```
**Sources:** `[src/domain/stixCyberObservable.js:79-162]`, `[src/python/pythonBridge.js:26]()`

---

## 5. Indicator Decay Management

OpenCTI calculates live scores for indicators over time through decay rules implemented in `indicator-domain.ts` [`[src/modules/indicator/indicator-domain.ts:79-110]()`].

### Decay Calculation Pipeline
```mermaid
flowchart TD
    JOB["Indicator Decay Manager Background Worker"] --> FIND["findIndicatorsForDecay(context, user, maxSize)"]
    FIND --> COMPUTE["computeLiveScore(indicator)"]
    COMPUTE --> CHECK_DATE["Compare decay_base_score_date with current timestamp"]
    CHECK_DATE --> APPLY["Apply decay formula via computeScoreFromExpectedTime()"]
    APPLY --> UPDATE_DB["patchAttribute(context, system, indicatorId, { x_opencti_score: liveScore })"]
```
**Sources:** `[src/modules/indicator/indicator-domain.ts:79-87]`, `[src/modules/indicator/indicator-domain.ts:149-165]()`

---

## 6. Entity Deletion and Lifecycle

Entity deletion is managed centrally by `stixDelete` in `src/domain/stix.js`, routing requests through internal middleware helpers [`[src/domain/stix.js:33-51]()`].

### Deletion Flow
```mermaid
flowchart TD
    REQ["stixDelete(context, user, id, opts)"] --> LOAD["internalLoadById(context, user, id)"]
    LOAD --> TYPE_CHECK{"entity_type == Marking-Definition?"}
    TYPE_CHECK -->|Yes| MARKING_DEL["markingDefinitionDeleteAndUpdateGroups(context, user, id, opts)"]
    TYPE_CHECK -->|No| STD_DEL["deleteElementById(context, user, id, element.entity_type, opts)"]
    STD_DEL --> NOTIFY["notify(BUS_TOPICS[ABSTRACT_STIX_CORE_OBJECT].DELETED_TOPIC, id, user)"]
```
**Sources:** `[src/domain/stix.js:33-51]`, `[src/database/middleware.js:6]()`

---

## 7. Enrichment and Background Analysis

OpenCTI provides connectors and background managers to enrich and analyze stored STIX entities [`[src/resolvers/stixCoreObject.js:6-8]()`].

- **Enrichment Requests:** Handled via `askElementEnrichmentForConnector` or `askElementEnrichmentForConnectors` to invoke registered worker tasks [`[src/domain/stixCoreObject.js:32-33]()`].
- **Active Operations:** Tracked using `stixCoreBackgroundActiveOperations` to inspect pending tasks targeting an entity ID [`[src/domain/stixCoreObject.js:145-146]()`].

**Sources:** `[src/resolvers/stixCoreObject.js:6-8]`, `[src/domain/stixCoreObject.js:32-33]`, `[src/domain/stixCoreObject.js:145-146]()`

---

# Summary Diagram: Natural Language Space to Code Entity Space Mapping (Concepts)

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_SDO["STIX Domain Objects (SDOs)"]
        NL_SCO["STIX Cyber Observables (SCOs)"]
        NL_IND["Indicator Decay & Scoring"]
        NL_DEL["Entity Deletion"]
        NL_ENR["Connector Enrichment"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DO["domain/stixDomainObject.js"]
        CO["domain/stixCyberObservable.js"]
        IND_DOMAIN["modules/indicator/indicator-domain.ts"]
        STIX_BASE["domain/stix.js"]
        CORE_OBJ["domain/stixCoreObject.js"]
    end

    NL_SDO --> DO
    NL_SCO --> CO
    NL_IND --> IND_DOMAIN
    NL_DEL --> STIX_BASE
    NL_ENR --> CORE_OBJ
```
**Sources:** `[src/domain/stixDomainObject.js:1-70]()`, `[src/domain/stixCyberObservable.js:50-63]()`, `[src/modules/indicator/indicator-domain.ts:67-87]()`, `[src/domain/stix.js:33-51]()`, `[src/domain/stixCoreObject.js:32-33]()`

---

# Summary Diagram: Natural Language Space to Code Entity Space Mapping (Execution Flow)

```mermaid
flowchart LR
    subgraph NL_Flow ["Operational Concepts"]
        F1["Query / Mutation Request"]
        F2["Type Resolution"]
        F3["Attribute Validation"]
        F4["Database Middleware Persistence"]
        F5["Redis Event Notification"]
    end

    subgraph Code_Flow ["Code Symbols & Modules"]
        CF1["resolvers/stixCoreObject.js"]
        CF2["stixCoreObjectResolvers.StixCoreObject.__resolveType()"]
        CF3["domain/stixDomainObject.js & checkScore()"]
        CF4["database/middleware.js (storeLoadById / createEntity)"]
        CF5["database/redis.js (notify)"]
    end

    F1 --> CF1
    F2 --> CF2
    F3 --> CF3
    F4 --> CF4
    F5 --> CF5
```
**Sources:** `[src/resolvers/stixCoreObject.js:67-109]()`, `[src/domain/stixDomainObject.js:10-13]()`, `[src/database/middleware.js:12]()`, `[src/database/redis.js:11]()`

---

# Page: STIX Relationships and Validation

# STIX Relationships and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/data/csvMapper/CsvMapperTestDialog.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/CsvMapperTestDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/CsvMapperRepresentationForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/CsvMapperRepresentationForm.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/Representation.d.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/Representation.d.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/RepresentationUtils.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/RepresentationUtils.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/AttributeUtils.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/AttributeUtils.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributeRefForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributeRefForm.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributesForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributesForm.tsx)
- [opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx](opencti-platform/opencti-front/src/private/components/entities/events/EventDetails.jsx)
- [opencti-platform/opencti-front/src/utils/Relation.test.ts](opencti-platform/opencti-front/src/utils/Relation.test.ts)
- [opencti-platform/opencti-front/src/utils/Relation.ts](opencti-platform/opencti-front/src/utils/Relation.ts)
- [opencti-platform/opencti-front/src/utils/stixTypeUtils.ts](opencti-platform/opencti-front/src/utils/stixTypeUtils.ts)
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts](opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts)
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-domain.ts](opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-domain.ts)
- [opencti-platform/opencti-graphql/src/database/stix.ts](opencti-platform/opencti-graphql/src/database/stix.ts)
- [opencti-platform/opencti-graphql/src/domain/attribute-utils.ts](opencti-platform/opencti-graphql/src/domain/attribute-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts](opencti-platform/opencti-graphql/src/modules/administrativeArea/administrativeArea.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts](opencti-platform/opencti-graphql/src/modules/case/case-incident/case-incident.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts](opencti-platform/opencti-graphql/src/modules/case/case-rfi/case-rfi.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts](opencti-platform/opencti-graphql/src/modules/case/case-rft/case-rft.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case.ts](opencti-platform/opencti-graphql/src/modules/case/case.ts)
- [opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts](opencti-platform/opencti-graphql/src/modules/case/feedback/feedback.ts)
- [opencti-platform/opencti-graphql/src/modules/channel/channel.ts](opencti-platform/opencti-graphql/src/modules/channel/channel.ts)
- [opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts](opencti-platform/opencti-graphql/src/modules/dataComponent/dataComponent.ts)
- [opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts](opencti-platform/opencti-graphql/src/modules/dataSource/dataSource.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-attributeUtils.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-attributeUtils.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-converter.ts](opencti-platform/opencti-graphql/src/modules/event/event-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event-types.ts](opencti-platform/opencti-graphql/src/modules/event/event-types.ts)
- [opencti-platform/opencti-graphql/src/modules/event/event.ts](opencti-platform/opencti-graphql/src/modules/event/event.ts)
- [opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts](opencti-platform/opencti-graphql/src/modules/grouping/grouping.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-resolvers.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-utils.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts](opencti-platform/opencti-graphql/src/modules/malwareAnalysis/malwareAnalysis.ts)
- [opencti-platform/opencti-graphql/src/modules/managerConfiguration/managerConfiguration-domain.ts](opencti-platform/opencti-graphql/src/modules/managerConfiguration/managerConfiguration-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts](opencti-platform/opencti-graphql/src/modules/narrative/narrative.ts)
- [opencti-platform/opencti-graphql/src/modules/organization/organization.ts](opencti-platform/opencti-graphql/src/modules/organization/organization.ts)
- [opencti-platform/opencti-graphql/src/modules/task/task.ts](opencti-platform/opencti-graphql/src/modules/task/task.ts)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-bundler.ts](opencti-platform/opencti-graphql/src/parser/csv-bundler.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-mapper.ts](opencti-platform/opencti-graphql/src/parser/csv-mapper.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-parser.ts](opencti-platform/opencti-graphql/src/parser/csv-parser.ts)
- [opencti-platform/opencti-graphql/src/schema/module.ts](opencti-platform/opencti-graphql/src/schema/module.ts)
- [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts](opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts)
- [opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts](opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts)

</details>



## Purpose and Scope

This document provides a technical overview of how OpenCTI handles STIX relationships and their validation. It explains the three primary relationship types supported (core, ref, sighting), details the `stixCoreRelationshipsMapping` data structure that defines allowed relationships between entity types, and describes validation processes ensuring data integrity. Additionally, the document discusses schema extensions, the use of the `stix.ts` converter for entity transformation, and backward compatibility with STIX 2.0.

For adjacent topics such as entity definitions and identifier generation, refer to pages 4.1 and 4.3 respectively.

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:1-135]()`, `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:1-138]()`

---

## STIX Relationship Types in OpenCTI

OpenCTI classifies relationships into the following categories:

- **Core Relationships**: Fundamental STIX relationships as specified by the STIX 2.1 standard or OpenCTI extensions of these. They connect domain objects or observables.
- **Reference (Ref) Relationships**: Attribute-like connections representing references to auxiliary objects (e.g., created-by, object-marking). These are not considered core relationships but hold metadata or provenance.
- **Sighting Relationships**: Indicate that an entity (e.g., an indicator or malware) was sighted or observed at some place/time. These have their own dedicated handling.

The classification allows OpenCTI to validate and process relationships properly, ensuring data consistency and respecting the STIX specification.

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:93-142]()`, `[opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts:1-56]()`

---

## stixCoreRelationshipsMapping Structure

The heart of the relationship validation system is the `stixCoreRelationshipsMapping` object defined in `[opencti-platform/opencti-graphql/src/database/stix.ts:144]()`. It maps valid relationship types allowed between each pair of source and target STIX entity types.

### Key Characteristics

- **Key format**: `${sourceEntityType}_${targetEntityType}`
- **Value**: Array of `RelationDefinition` objects, each having:
  - `name`: Constant string naming the relationship type (e.g., `RELATION_USES`, `RELATION_TARGETS`) from `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-46]()`.
  - `type`: One of `REL_BUILT_IN`, `REL_NEW`, or `REL_EXTENDED` categorizing relationship source (core STIX, OpenCTI custom, or extended standard) as defined in `[opencti-platform/opencti-graphql/src/database/stix.ts:137-141]()`.

### Relation Type Constants

Defined at `[opencti-platform/opencti-graphql/src/database/stix.ts:137-141]()`:

```typescript
type RelationType = 'builtin' | 'new' | 'extended';
export const REL_BUILT_IN: RelationType = 'builtin';
export const REL_NEW: RelationType = 'new';
export const REL_EXTENDED: RelationType = 'extended';
export type RelationDefinition = { name: string; type: RelationType };
export type RelationshipMappings = { [k: `${string}_${string}`]: Array<RelationDefinition> };
```

### Example: Attack Pattern to Malware Relationships

```typescript
[`${ENTITY_TYPE_ATTACK_PATTERN}_${ENTITY_TYPE_MALWARE}`]: [
  { name: RELATION_DELIVERS, type: REL_BUILT_IN },
  { name: RELATION_USES, type: REL_BUILT_IN }
]
```

### Data Flow Overview: Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLCore["Core Relationship Mappings"]
    end

    subgraph "Code Entity Space"
        MappingObj["stixCoreRelationshipsMapping [opencti-platform/opencti-graphql/src/database/stix.ts]"]
        RelConstants["stixCoreRelationship.ts [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts]"]
        CheckFn["isStixCoreRelationship [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts]"]
    end

    NLCore --> MappingObj
    MappingObj --> RelConstants
    RelConstants --> CheckFn
```

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:136-182]()`, `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:1-138]()`

---

## Relationship Type Classification

OpenCTI distinguishes relationships with three main categories backed by constants in `[opencti-platform/opencti-graphql/src/database/stix.ts:137-141]()`:

| Constant       | String Value | Scope                                  | Description                                                    |
|----------------|--------------|----------------------------------------|----------------------------------------------------------------|
| `REL_BUILT_IN` | `'builtin'`  | Core STIX relationships                | Relationships defined by the official STIX 2.1 specification.  |
| `REL_NEW`      | `'new'`      | OpenCTI custom relationships           | Custom relationships introduced by OpenCTI extensions.         |
| `REL_EXTENDED` | `'extended'` | Extended standard relationships        | STIX standard relationships applied to additional entity types.|

### Example Core Relationship Constants

From `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:5-68]()`:

```typescript
export const RELATION_DELIVERS = 'delivers';
export const RELATION_TARGETS = 'targets';
export const RELATION_USES = 'uses';
export const RELATION_ATTRIBUTED_TO = 'attributed-to';

// OpenCTI extensions
export const RELATION_PART_OF = 'part-of';
export const RELATION_PUBLISHES = 'publishes';
export const RELATION_AMPLIFIES = 'amplifies';
export const RELATION_SUPPORTS = 'supports';
```

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:136-141]`, `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:1-130]()`

---

## Module-Level Relationship Definition and Registration

OpenCTI entity modules declare their possible relationships in `relations` arrays inside their `ModuleDefinition`. These are registered with the schema infrastructure to build a comprehensive set of allowed relationships.

### Example: Channel Module Relationship Declaration

From `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-153]()`:

```typescript
relations: [
  {
    name: RELATION_TARGETS,
    targets: [
      { name: ENTITY_TYPE_IDENTITY_INDIVIDUAL, type: REL_EXTENDED },
      { name: ENTITY_TYPE_IDENTITY_ORGANIZATION, type: REL_EXTENDED },
      { name: ENTITY_TYPE_EVENT, type: REL_EXTENDED },
      { name: ENTITY_TYPE_VULNERABILITY, type: REL_EXTENDED }
    ]
  },
  {
    name: RELATION_PUBLISHES,
    targets: [
      { name: ENTITY_HASHED_OBSERVABLE_STIX_FILE, type: REL_NEW },
      { name: ENTITY_URL, type: REL_NEW },
      { name: ENTITY_TEXT, type: REL_NEW },
    ]
  }
]
```

### Registration Flow

The definition is registered via a call to `registerDefinition` in `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:164]()`, which integrates the relationship rules into the platform's schema.

```mermaid
graph LR
    subgraph "Module Definition Space"
        Def["CHANNEL_DEFINITION [opencti-platform/opencti-graphql/src/modules/channel/channel.ts]"]
    end
    
    subgraph "Registration Layer"
        Register["registerDefinition [opencti-platform/opencti-graphql/src/schema/module.ts]"]
    end
    
    subgraph "Schema Store"
        SchemaMap["schemaTypesDefinition [opencti-platform/opencti-graphql/src/schema/schema-types.ts]"]
    end
    
    Def --> Register
    Register --> SchemaMap
```

Sources: `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:80-164]()`, `[opencti-platform/opencti-graphql/src/schema/module.ts:1-50]()`

---

## Relationship Validation in Detail

Validation enforces that only permitted relationships between entity types are created or queried. This process typically occurs in the domain layer, particularly in functions managing creation, update, or deletion of relationships.

### Core Relationship Validation Walkthrough

- **Type Verification**: Checked via `isStixCoreRelationship()` defined in `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:133-134]()`.
- **Mapping Verification**: Evaluated against `stixCoreRelationshipsMapping` in `[opencti-platform/opencti-graphql/src/database/stix.ts:144]()`.

### Helper: Checking Core Relationship Type

```typescript
export const isStixCoreRelationship = (type: string): boolean => schemaTypesDefinition.isTypeIncludedIn(type, ABSTRACT_STIX_CORE_RELATIONSHIP)
  || type === ABSTRACT_STIX_CORE_RELATIONSHIP;
```

Sources: `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:132-134]`, `[opencti-platform/opencti-graphql/src/database/stix.ts:136-144]()`

---

## Reference (Ref) Relationships and Sightings

### Reference Relationships

Ref relationships represent attribute-like relations pointing from domain objects to metadata entities like creators, markings, labels, or external references.

- Defined in `[opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts:119-194]()` and managed distinctly from core relationships.
- Examples include `operatingSystems`, `samples`, and `contains` attributes.

### Sightings

Sightings indicate the detection or observation of entities such as indicators.

- Managed via dedicated schema definitions (`STIX_TYPE_SIGHTING` in `[opencti-platform/opencti-graphql/src/schema/general.ts:20]()`).

Sources: `[opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts:1-194]`, `[opencti-platform/opencti-graphql/src/schema/general.ts:1-30]()`

---

## Schema Extensions

OpenCTI extends the STIX schema to enable additional attributes and relationships beyond the standard, such as extended relationships `part-of`, `publishes`, `amplifies`, and `supports` defined in `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:48-68]()`.

Sources: `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:48-68]()`

---

## The `stix.ts` Converter: Data Transformation and Validation

The `stix.ts` file (`[opencti-platform/opencti-graphql/src/database/stix.ts:1-135]()`) plays a central role in:

- Maintaining relationship mappings and constants.
- Managing identifier hygiene, including filtering transient STIX IDs (UUID v1) via `onlyStableStixIds`:

```typescript
export const onlyStableStixIds = (ids = []) => R.filter((n) => uuidVersion(R.split('--', n)[1]) !== 1, ids);
```

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:110-135]()`

---

## STIX 2.0 Backward Compatibility

OpenCTI supports STIX 2.0 in addition to 2.1 for interoperability.

- Modules provide specialized conversion functions for entities and relationships (`converter_2_1` and `converter_2_0`).
- Example: The `CHANNEL_DEFINITION` module declares converters for 2.0 and 2.1 in `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:160-161]()`.

Sources: `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:160-161]()`

---

## Summary Diagram: Relating Natural Language Concepts to Code Artifacts

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLCoreRel["Core STIX Relationships"]
    NLRefRef["Reference Relationships"]
    NLSightings["Sighting Objects"]
  end

  subgraph "Code Entity Space"
    CodeMapping["stixCoreRelationshipsMapping [opencti-platform/opencti-graphql/src/database/stix.ts]"]
    CodeConstants["STIX_CORE_RELATIONSHIPS [opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts]"]
    CodeRefDef["RefAttribute [opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts]"]
    CodeConverters["convertChannelToStix_2_0 [opencti-platform/opencti-graphql/src/modules/channel/channel.ts]"]
  end

  NLCoreRel --> CodeMapping
  NLCoreRel --> CodeConstants
  NLRefRef --> CodeRefDef
  NLSightings --> CodeConverters
```

Sources: `[opencti-platform/opencti-graphql/src/database/stix.ts:136-182]()`, `[opencti-platform/opencti-graphql/src/schema/stixCoreRelationship.ts:1-138]()`, `[opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts:119-194]()`, `[opencti-platform/opencti-graphql/src/modules/channel/channel.ts:154-164]()`

---

# Page: Identifier Generation and Schema

# Identifier Generation and Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/database/stix-2-0-converter.ts](opencti-platform/opencti-graphql/src/database/stix-2-0-converter.ts)
- [opencti-platform/opencti-graphql/src/database/stix-2-1-converter.ts](opencti-platform/opencti-graphql/src/database/stix-2-1-converter.ts)
- [opencti-platform/opencti-graphql/src/database/stix-converter-utils.ts](opencti-platform/opencti-graphql/src/database/stix-converter-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/attributes/internalObject-registrationAttributes.ts](opencti-platform/opencti-graphql/src/modules/attributes/internalObject-registrationAttributes.ts)
- [opencti-platform/opencti-graphql/src/modules/attributes/stixDomainObject-registrationAttributes.ts](opencti-platform/opencti-graphql/src/modules/attributes/stixDomainObject-registrationAttributes.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/manipulate-knowledge-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/manipulate-knowledge-component.ts)
- [opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-converter.ts](opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-graphql.ts](opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-graphql.ts)
- [opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-types.ts](opencti-platform/opencti-graphql/src/modules/savedFilter/savedFilter-types.ts)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual-converter.ts](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual-types.ts](opencti-platform/opencti-graphql/src/modules/threatActorIndividual/threatActorIndividual-types.ts)
- [opencti-platform/opencti-graphql/src/schema/attribute-definition.ts](opencti-platform/opencti-graphql/src/schema/attribute-definition.ts)
- [opencti-platform/opencti-graphql/src/schema/general.js](opencti-platform/opencti-graphql/src/schema/general.js)
- [opencti-platform/opencti-graphql/src/schema/identifier.js](opencti-platform/opencti-graphql/src/schema/identifier.js)
- [opencti-platform/opencti-graphql/src/schema/schema-attributes.ts](opencti-platform/opencti-graphql/src/schema/schema-attributes.ts)
- [opencti-platform/opencti-graphql/src/types/stix-2-0-common.d.ts](opencti-platform/opencti-graphql/src/types/stix-2-0-common.d.ts)
- [opencti-platform/opencti-graphql/src/types/stix-2-0-sdo.d.ts](opencti-platform/opencti-graphql/src/types/stix-2-0-sdo.d.ts)
- [opencti-platform/opencti-graphql/src/types/stix-2-0-sro.d.ts](opencti-platform/opencti-graphql/src/types/stix-2-0-sro.d.ts)
- [opencti-platform/opencti-graphql/src/types/stix-2-1-common.d.ts](opencti-platform/opencti-graphql/src/types/stix-2-1-common.d.ts)
- [opencti-platform/opencti-graphql/src/types/store.d.ts](opencti-platform/opencti-graphql/src/types/store.d.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-fixtures/SROs/pir-relation.ts](opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-fixtures/SROs/pir-relation.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-fixtures/SROs/relation.ts](opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-fixtures/SROs/relation.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-0-converter-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-1-converter-report-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/stix-2-1-converter-report-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js](opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/stix-converter-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/stix-converter-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/playbook/playbookComponents/manipulate-knowledge-component-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/playbook/playbookComponents/manipulate-knowledge-component-test.ts)

</details>



This page documents OpenCTI's identifier generation system, which produces deterministic STIX-compliant identifiers for entities and relationships. The system ensures that identical threat intelligence objects receive identical identifiers across different OpenCTI instances, enabling data deduplication and synchronization. For information about STIX entity types and their attributes, see [STIX Entity Management](4.1). For relationship validation rules, see [STIX Relationships and Validation](4.2).

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:1-57]()

---

## Overview

OpenCTI uses multiple identifier types for each entity internally and externally:

- **Internal ID** (`internal_id`): Random UUIDv4 used as the primary key for database operations and internal references [opencti-platform/opencti-graphql/src/types/store.d.ts:102-104]().
- **Standard ID** (`standard_id`): Deterministic STIX identifier following the format `type--uuid` (e.g., `ipv4-addr--uuid`), generated using a UUIDv5-based algorithm [opencti-platform/opencti-graphql/src/types/store.d.ts:103-105]().
- **Transient IDs** (`x_opencti_stix_ids`): Historical identifiers preserved from merges or system upgrades for backward compatibility [opencti-platform/opencti-graphql/src/types/store.d.ts:106-107]().
- **Aliased IDs** (`i_aliased_ids`): IDs derived from entity aliases, supporting multi-attribute deduplication and consistent referencing across different names [opencti-platform/opencti-graphql/src/types/store.d.ts:124-124]().

The deterministic standard ID generation algorithm ensures that objects with identical contributing attributes receive the same identifier, enabling automatic deduplication when importing data from various sources or sharing data across platforms.

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:1-57](), [opencti-platform/opencti-graphql/src/types/store.d.ts:102-125]()

---

## UUID Generation Strategies

OpenCTI leverages different UUID versions for specific use cases:

- **UUIDv1**: Timestamp-based UUIDs primarily used for transient identifiers such as work/job tracking within the system.
- **UUIDv4**: Random UUIDs mostly used to generate internal stable primary keys (`internal_id`) for database entities [opencti-platform/opencti-graphql/src/schema/identifier.js:1-1]().
- **UUIDv5**: Namespace-based deterministic UUIDs used to generate standard STIX identifiers (`standard_id`) based on entity properties [opencti-platform/opencti-graphql/src/schema/identifier.js:1-1]().

### Namespaces Used for UUIDv5

- `OASIS_NAMESPACE` (`00abedb4-aa42-466c-9c01-fed23315a9b7`): The namespace prescribed by the OASIS STIX specification for stable STIX IDs [opencti-platform/opencti-graphql/src/schema/general.js:56-56]().
- `OPENCTI_NAMESPACE` (`b639ff3b-00eb-42ed-aa36-a8dd6f8fb4cf`): OpenCTI-specific extension namespace to differentiate internal or extended identifier generation [opencti-platform/opencti-graphql/src/schema/general.js:57-57]().
- `OPENCTI_PLATFORM_UUID` (`d06053cb-7123-404b-b092-6606411702d2`): A fixed platform-level UUID used for singleton internal objects like global settings [opencti-platform/opencti-graphql/src/schema/general.js:58-58]().

### Diagram: UUID Strategy and Namespace Mapping

```mermaid
graph TB
    subgraph "UUID_Versions"
        V1["uuidv1() Timestamp-based, Transient identifiers"]
        V4["uuidv4() Random, Internal IDs"]
        V5["uuidv5() Deterministic, Standard IDs"]
    end
    
    subgraph "Code_Entity_Space"
        INTERNAL["internal_id Database PK (uuidv4)"]
        STANDARD["standard_id STIX-compliant ID (uuidv5)"]
        WORK["work_id Job tracking (uuidv1)"]
    end
    
    subgraph "Namespaces_in_general.js"
        OASIS["OASIS_NAMESPACE OASIS STIX UUID"]
        OPENCTI["OPENCTI_NAMESPACE OpenCTI extension UUID"]
        PLATFORM["OPENCTI_PLATFORM_UUID Singleton internal objects"]
    end
    
    V4 --> INTERNAL
    V5 --> STANDARD
    V1 --> WORK
    
    STANDARD --> OASIS
    STANDARD --> OPENCTI
    STANDARD --> PLATFORM
```

| UUID Version | Use Case                      | Implementation (file:lines)                  |
|--------------|------------------------------|----------------------------------------------|
| **v1**       | Transient, job/work tracking | `uuidv1()` in `identifier.js`                |
| **v4**       | Internal database identifiers| `uuidv4()` in `identifier.js` [opencti-platform/opencti-graphql/src/schema/identifier.js:1-1]() |
| **v5**       | Standard STIX IDs            | `uuidv5(data, namespace)` in `identifier.js` [opencti-platform/opencti-graphql/src/schema/identifier.js:1-1]() |

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:1-4](), [opencti-platform/opencti-graphql/src/schema/general.js:56-60]()

---

## Standard ID Generation Algorithm

OpenCTI generates deterministic standard IDs using the following approach:

1. **Contribution Schemas**: For each STIX entity type, OpenCTI defines "contributing fields" whose values are used to build the unique identity of an object, called contributions [opencti-platform/opencti-graphql/src/schema/identifier.js:96-135]().

2. **Canonicalization**: The values of these fields are extracted and composed into a JSON structure that is canonicalized using RFC 8785 canonicalization (`jsonCanonicalize`) to ensure stable key order and representation [opencti-platform/opencti-graphql/src/schema/identifier.js:4-4]().

3. **UUIDv5 Hashing**: The canonical JSON string is hashed into a UUIDv5 applying the appropriate namespace, producing a UUID [opencti-platform/opencti-graphql/src/schema/identifier.js:1-1]().

4. **Standard ID Formatting**: The final standard ID string combines the STIX type and the generated UUID using the format `type--uuid` [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:63-65]().

### Diagram: Deterministic ID Computation Pipeline

```mermaid
graph TB
    INPUT["Entity Data Object"]
    
    subgraph "Logic_in_identifier.js"
        RESOLVE["resolveContribution(type) Lookup contribution schema"]
        EXTRACT["generateDataUUID(type, input) Extract contributing attributes"]
        CANONICAL["jsonCanonicalize(input) RFC 8785 Canonicalization"]
        UUID5["uuidv5(canonicalized_data, namespace) Generate UUIDv5"]
    end
    
    CONTRIB["stixBaseEntityContribution, stixBaseCyberObservableContribution"]
    
    INPUT --> RESOLVE
    RESOLVE --> CONTRIB
    CONTRIB --> EXTRACT
    EXTRACT --> CANONICAL
    CANONICAL --> UUID5
    UUID5 --> OUTPUT["standard_id (e.g. malware--uuid)"]
```

### Key Functions

- `normalizeName(name: string): string`  
  Sanitizes names by trimming whitespace and converting to lowercase for case-insensitive deduplication.  
  _Defined at_: `opencti-platform/opencti-graphql/src/schema/identifier.js:62-64`()

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:1-4](), [opencti-platform/opencti-graphql/src/schema/identifier.js:62-64](), [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:63-65]()

---

## Contributing Fields Schema

OpenCTI defines specific sets of contributing fields for each STIX type to form the basis for deterministic identifiers.

### Domain Objects (STIX Domain Objects - SDOs)

The contribution maps pair STIX SDO entity types to arrays defining sequences of contributing attributes [opencti-platform/opencti-graphql/src/schema/identifier.js:96-135](). Some contributions are prioritized alternatives expressed as nested arrays.

| Entity Type               | Contributing Fields / Order of Priority                                                                              |
|---------------------------|---------------------------------------------------------------------------------------------------------------------|
| `Attack-Pattern`          | Name and/or MITRE ID (`x_mitre_id`) [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:65-68]() |
| `Campaign`                | Name (`name`) normalized [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:70-70]() |
| `Identity`                | Name and identity class [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:88-91]() |
| `Note`                    | Content, created date, abstract [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:72-75]() |
| `Malware`                 | Name normalized [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:63-65]() |
| `Report`                  | Name or publication date [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:82-82]() |

Contributions often normalize names to lowercase for case-insensitivity [opencti-platform/opencti-graphql/src/schema/identifier.js:62-64]().

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:62-64](), [opencti-platform/opencti-graphql/tests/01-unit/domain/identifier-test.js:63-95]()

---

### Cyber Observables (STIX Cyber Observables - SCOs)

The `stixBaseCyberObservableContribution` maps SCO types to their defining attributes [opencti-platform/opencti-graphql/src/schema/identifier.js:96-135]().

Examples include:

| Entity Type                  | Contributing Fields                                                        |
|------------------------------|---------------------------------------------------------------------------|
| `ipv4-addr`                  | `value` [opencti-platform/opencti-graphql/src/schema/identifier.js:107-107]() |
| `domain-name`                | `value` [opencti-platform/opencti-graphql/src/schema/identifier.js:101-101]() |
| `file`                       | `hashes` or `name` [opencti-platform/opencti-graphql/src/schema/identifier.js:105-105]() |
| `process`                    | `pid` and `command_line` [opencti-platform/opencti-graphql/src/schema/identifier.js:120-120]() |
| `software`                   | `name`, `cpe`, `swid`, `vendor`, `version` [opencti-platform/opencti-graphql/src/schema/identifier.js:121-121]() |

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:96-135]()

---

### Relationships and Sightings

OpenCTI computes relationship and sighting IDs deterministically:

- **Relationships** (`stixCoreRelationship` types) use `relationship_type`, `from`, `to`, and time boundaries as contributing fields [opencti-platform/opencti-graphql/src/schema/identifier.js:14-17]().
- **Sightings** evaluate sighted references and timestamps [opencti-platform/opencti-graphql/src/schema/identifier.js:14-17]().

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:14-20]()

---

## Identifier Lifecycle and Stability

OpenCTI manages the lifecycle of identifiers carefully to maintain data integrity and backward compatibility during entity updates:

- When data changes occur, OpenCTI uses `fast-json-patch` to track field modifications [opencti-platform/opencti-graphql/src/schema/identifier.js:3-3]().
- Previous standard IDs are preserved in `x_opencti_stix_ids` arrays as alias IDs for backward compatibility [opencti-platform/opencti-graphql/src/types/store.d.ts:107-107]().

### Diagram: Standard ID Lifecycle Management

```mermaid
graph TB
    subgraph "Update_Detection"
        PATCH["Detect Changes with fast-json-patch"]
        CONTRIB_CHECK["Check if Updated Field Contributes to standard_id"]
    end
    
    subgraph "Transition_Logic"
        SAME["Keep standard_id"]
        UPGRADE["New ID + old in x_opencti_stix_ids"]
        DOWNGRADE["New ID + old in x_opencti_stix_ids"]
    end
    
    PATCH --> CONTRIB_CHECK
    CONTRIB_CHECK --> SAME
    CONTRIB_CHECK --> UPGRADE
    CONTRIB_CHECK --> DOWNGRADE
```

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:3-3](), [opencti-platform/opencti-graphql/src/types/store.d.ts:107-107]()

---

## Static and Deterministic IDs

### TLP Marking Definitions

OpenCTI uses static UUIDs for TLP (Traffic Light Protocol) marking definitions that are globally recognized [opencti-platform/opencti-graphql/src/schema/identifier.js:66-82]().

Example static marking IDs:
- `MARKING_TLP_CLEAR_ID` (`613f2e26-407d-48c7-9eca-b8e91df99dc9`) [opencti-platform/opencti-graphql/src/schema/identifier.js:66-66]()
- `MARKING_TLP_GREEN_ID` (`34098fce-860f-48ae-8e50-ebd3cc5e41da`) [opencti-platform/opencti-graphql/src/schema/identifier.js:68-68]()
- `MARKING_TLP_AMBER_ID` (`f88d31f6-486f-44da-b317-01333bde0b82`) [opencti-platform/opencti-graphql/src/schema/identifier.js:70-70]()
- `MARKING_TLP_AMBER_STRICT_ID` (`826578e1-40ad-459f-bc73-ede076f81f37`) [opencti-platform/opencti-graphql/src/schema/identifier.js:72-72]()
- `MARKING_TLP_RED_ID` (`5e57c739-391a-4eb3-b6be-7d15ca92d5ed`) [opencti-platform/opencti-graphql/src/schema/identifier.js:74-74]()

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:66-82]()

---

### Singleton/Internal Objects

Certain internal OpenCTI objects use fixed platform UUIDs to ensure uniqueness across the platform [opencti-platform/opencti-graphql/src/schema/general.js:58-60](). For example, global settings use `OPENCTI_PLATFORM_UUID` (`d06053cb-7123-404b-b092-6606411702d2`) [opencti-platform/opencti-graphql/src/schema/general.js:58-58]().

Sources: [opencti-platform/opencti-graphql/src/schema/general.js:58-60]()

---

## Attribute Registration and Migrations

OpenCTI registers attributes related to identifiers like `i_aliased_ids` and `standard_id` through the attribute definition framework [opencti-platform/opencti-graphql/src/modules/attributes/internalObject-registrationAttributes.ts:1-26](). Internal reference handling ensures that updates and migrations maintain referential integrity.

Sources: [opencti-platform/opencti-graphql/src/modules/attributes/internalObject-registrationAttributes.ts:1-26](), [opencti-platform/opencti-graphql/src/schema/attribute-definition.ts:100-112]()

---

# Summary

OpenCTI implements a robust identifier generation and resolution system fully compliant with STIX specifications. Key aspects include:
- Deterministic standard identifiers generated via UUIDv5 with contribution schemas per entity type [opencti-platform/opencti-graphql/src/schema/identifier.js:1-135]().
- Multiple UUID versions for internal IDs and work tracking [opencti-platform/opencti-graphql/src/schema/identifier.js:1-4]().
- Static IDs for standardized markings and platform singletons [opencti-platform/opencti-graphql/src/schema/identifier.js:66-82](), [opencti-platform/opencti-graphql/src/schema/general.js:56-60]().

Sources: [opencti-platform/opencti-graphql/src/schema/identifier.js:1-135](), [opencti-platform/opencti-graphql/src/schema/general.js:56-60]()

---

# Page: Entity Settings, Vocabularies and Workflows

# Entity Settings, Vocabularies and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/AutocompleteField.tsx](opencti-platform/opencti-front/src/components/AutocompleteField.tsx)
- [opencti-platform/opencti-front/src/components/ItemMarkings.tsx](opencti-platform/opencti-front/src/components/ItemMarkings.tsx)
- [opencti-platform/opencti-front/src/components/ItemStatusTemplate.tsx](opencti-platform/opencti-front/src/components/ItemStatusTemplate.tsx)
- [opencti-platform/opencti-front/src/components/common/card/CardTitle.tsx](opencti-platform/opencti-front/src/components/common/card/CardTitle.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/notes/AddNotesLines.jsx](opencti-platform/opencti-front/src/private/components/analyses/notes/AddNotesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTaskOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTaskOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ArtifactField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ArtifactField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/CoverageInformationField.tsx](opencti-platform/opencti-front/src/private/components/common/form/CoverageInformationField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ObjectMarkingField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ObjectMarkingField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ObjectOrganizationField.jsx](opencti-platform/opencti-front/src/private/components/common/form/ObjectOrganizationField.jsx)
- [opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx](opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ReferenceField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ReferenceField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/StatusTemplateField.tsx](opencti-platform/opencti-front/src/private/components/common/form/StatusTemplateField.tsx)
- [opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.test.ts](opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.test.ts)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/playbookFlow/playbookFlowFields/PlaybookFlowFieldArray.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/playbookFlow/playbookFlowFields/PlaybookFlowFieldArray.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableMalwareAnalysesDummyList.tsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableMalwareAnalysesDummyList.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/KillChainPhases.jsx](opencti-platform/opencti-front/src/private/components/settings/KillChainPhases.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/Labels.jsx](opencti-platform/opencti-front/src/private/components/settings/Labels.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/Notifiers.tsx](opencti-platform/opencti-front/src/private/components/settings/Notifiers.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/Vocabularies.tsx](opencti-platform/opencti-front/src/private/components/settings/Vocabularies.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/VocabularyCategories.tsx](opencti-platform/opencti-front/src/private/components/settings/VocabularyCategories.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/Root.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/alerting/Alerting.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/alerting/Alerting.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/audit/Audit.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/audit/Audit.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/audit/Root.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/audit/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/configuration/Configuration.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/configuration/Configuration.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyCreation.tsx](opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyEdition.tsx](opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyPopover.tsx](opencti-platform/opencti-front/src/private/components/settings/attributes/VocabularyPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplates.tsx](opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplates.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganizationEdition.tsx](opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganizationEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/status_templates/StatusTemplates.tsx](opencti-platform/opencti-front/src/private/components/settings/status_templates/StatusTemplates.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/Root.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubType.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubType.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflow.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflow.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowPopover.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowStatusEdit.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowStatusEdit.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowStatusPopover.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeWorkflowStatusPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypes.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypes.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypesLine.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypesLine.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/entity_setting/EntitySettingSettings.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/entity_setting/EntitySettingSettings.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/fintel_templates/FintelTemplatePopover.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/fintel_templates/FintelTemplatePopover.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetAttributesInput.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetAttributesInput.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationPerspective.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationPerspective.tsx)
- [opencti-platform/opencti-front/src/utils/edition.js](opencti-platform/opencti-front/src/utils/edition.js)
- [opencti-platform/opencti-front/src/utils/hooks/useOverviewLayoutCustomization.ts](opencti-platform/opencti-front/src/utils/hooks/useOverviewLayoutCustomization.ts)
- [opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/StixCoreObjectsAttributesQuery.tsx](opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/StixCoreObjectsAttributesQuery.tsx)
- [opencti-platform/opencti-front/src/utils/vocabularyMapping.ts](opencti-platform/opencti-front/src/utils/vocabularyMapping.ts)
- [opencti-platform/opencti-front/tests_e2e/model/DashboardWidgets.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/DashboardWidgets.pageModel.ts)
- [opencti-platform/opencti-graphql/src/domain/externalReference.js](opencti-platform/opencti-graphql/src/domain/externalReference.js)
- [opencti-platform/opencti-graphql/src/domain/grant.js](opencti-platform/opencti-graphql/src/domain/grant.js)
- [opencti-platform/opencti-graphql/src/domain/group.js](opencti-platform/opencti-graphql/src/domain/group.js)
- [opencti-platform/opencti-graphql/src/domain/killChainPhase.js](opencti-platform/opencti-graphql/src/domain/killChainPhase.js)
- [opencti-platform/opencti-graphql/src/domain/label.js](opencti-platform/opencti-graphql/src/domain/label.js)
- [opencti-platform/opencti-graphql/src/domain/markingDefinition.js](opencti-platform/opencti-graphql/src/domain/markingDefinition.js)
- [opencti-platform/opencti-graphql/src/domain/status.ts](opencti-platform/opencti-graphql/src/domain/status.ts)
- [opencti-platform/opencti-graphql/src/domain/subType.ts](opencti-platform/opencti-graphql/src/domain/subType.ts)
- [opencti-platform/opencti-graphql/src/migrations/1774531353818-rename-coverage-vocabulary.js](opencti-platform/opencti-graphql/src/migrations/1774531353818-rename-coverage-vocabulary.js)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-resolvers.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-types.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-types.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-utils.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-validators.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-validators.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting.graphql](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting.graphql)
- [opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary-domain.ts](opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary-utils.ts](opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary.graphql](opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary.graphql)
- [opencti-platform/opencti-graphql/src/resolvers/externalReference.js](opencti-platform/opencti-graphql/src/resolvers/externalReference.js)
- [opencti-platform/opencti-graphql/src/resolvers/status.ts](opencti-platform/opencti-graphql/src/resolvers/status.ts)
- [opencti-platform/opencti-graphql/src/resolvers/subType.js](opencti-platform/opencti-graphql/src/resolvers/subType.js)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__executiveSummary.template.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__executiveSummary.template.ts)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__fintelTemplateWidgets.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__fintelTemplateWidgets.ts)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__incidentCase.template.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__incidentCase.template.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/group-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/group-test.ts)

</details>



This page provides a comprehensive technical overview of entity settings in OpenCTI, focusing on attribute customization, mandatory fields, open vocabularies, status templates, workflow and status transitions, as well as labels, markings, and kill chain phases. It details their implementation, data flow, key functions and classes, and links code entities to their natural language concepts for easier understanding and system navigation.

---

## 1. Purpose and Scope

OpenCTI provides flexible customization mechanisms for entities, enabling administrators and users to tailor entity attributes, workflows, and taxonomies to their threat intelligence and operational needs. This page documents:

- **Entity Settings:** Attribute configuration, mandatory fields, status workflows, and attribute-level customization.
- **Vocabularies:** Open controlled vocabularies classified by categories and their management via GraphQL queries and frontend components.
- **Workflows:** Status templates, allowed status transitions, and their linkage with entity processing (`status.ts`).
- **Labels and Markings:** Entity tagging and data classification, featuring permission integrations and group-based maximum shareable markings.
- **Kill Chain Phases:** Representation of attack lifecycle phases used for threat modeling.

Sources: `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:1-132]()`, `[opencti-platform/opencti-front/src/private/components/settings/sub_types/SubType.tsx:1-124]()`

---

## 2. Entity Settings

Entity settings provide runtime customization of entity types, controlling attributes, mandatory fields, workflows, and metadata schemas.

### 2.1 Overview and Storage

- Entity settings are stored as entities of type `ENTITY_TYPE_ENTITY_SETTING` (`[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-types.ts]()`).
- Each setting record targets a specific entity type via the `target_type` attribute (e.g., `Stix-Domain-Object`, `Attack-Pattern`).
- Configurations include attribute overrides, overview layout customizations, authorized members, and workflow enablement flags.

### 2.2 Data Access and API

Core domain operations in `entitySetting-domain.ts` include:
- `findById`: Retrieves a specific entity setting by identifier `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:30-32]()`.
- `findByType`: Queries entity settings matching a specific target type `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:34-52]()`.
- `batchEntitySettingsByType`: Bulk-loads entity settings for performance optimization `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:54-73]()`.
- `entitySettingEditField`: Patches attributes, enforcing validation rules such as ensuring authorized members contain an administrator `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:79-105]()`.

### Diagram 1: Entity Setting Domain Architecture

```mermaid
graph TD
  UI["SubType.tsx"] -->|GraphQL Query: subTypeQuery| API["entitySetting-resolvers.ts"]
  API -->|Call findByType / batchEntitySettingsByType| Domain["entitySetting-domain.ts"]
  Domain -->|Query / Update Store| DB["Database (Middleware Layer)"]
  DB -->|Return EntitySetting Record| Domain
  Domain -->|Publish Notification| Redis["Redis BUS_TOPICS"]
  Redis -->|Sync UI State| UI
```

*This diagram illustrates the data flow from the React settings UI through GraphQL resolvers into the domain layer and persistent storage, backed by Redis notifications.*

Sources: `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:1-127]()`, `[opencti-platform/opencti-front/src/private/components/settings/sub_types/SubType.tsx:1-45]()`

---

## 3. Open Vocabularies

### 3.1 Vocabulary Concepts

Vocabularies provide controlled lists of values used to standardize entity attributes (e.g., malware types, attack motivations, case severities). They are grouped by categories (`VocabularyCategory`) and contain fields such as name, description, usages, aliases, and order.

### 3.2 Implementation and Frontend Flow

- Backend query and mutations handle `Vocabulary` entities (`[opencti-platform/opencti-graphql/src/modules/vocabulary/vocabulary.graphql]()`).
- `OpenVocabField.tsx` implements a combobox field that dynamically fetches valid vocabulary items using `vocabularyQuery` filtered by category `[opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx:12-36]()`.
- `Vocabularies.tsx` provides tabular management of vocabulary lists using `DataTable` and pagination hooks `[opencti-platform/opencti-front/src/private/components/settings/Vocabularies.tsx:79-201]()`.
- `VocabularyCategories.tsx` manages vocabulary categories at the top level `[opencti-platform/opencti-front/src/private/components/settings/VocabularyCategories.tsx:16-98]()`.

### Diagram 2: Frontend Vocabulary Query Data Flow

```mermaid
graph LR
  OpenVocab["OpenVocabField.tsx"] -->|Execute vocabularyQuery| Relay["Relay Client Environment"]
  Relay -->|GraphQL Request| GQL["opencti-graphql Server"]
  GQL -->|Fetch Vocabulary Entities| DB["Database Middleware"]
  DB --> GQL
  GQL --> Relay
  Relay -->|Render Combobox Options| OpenVocab
```

*Data flow for rendering open vocabulary options within entity forms in the frontend.*

Sources: `[opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx:1-190]()`, `[opencti-platform/opencti-front/src/private/components/settings/Vocabularies.tsx:1-201]()`, `[opencti-platform/opencti-front/src/private/components/settings/VocabularyCategories.tsx:1-98]()`

---

## 4. Status Templates and Workflow/Status Transitions

Processing statuses and workflow configurations are managed via `status.ts`. 

- `findTemplateById`: Loads a specific status template entity `[opencti-platform/opencti-graphql/src/domain/status.ts:35-37]()`.
- `findAllTemplatesByStatusScope`: Retrieves status templates matching a given scope `[opencti-platform/opencti-graphql/src/domain/status.ts:41-46]()`.
- `getTypeStatuses`: Queries operational status items ordered by sequence for a given entity type `[opencti-platform/opencti-graphql/src/domain/status.ts:80-101]()`.
- `batchRequestAccessStatusesByType` and `batchGlobalStatusesByType`: Provide optimized batch data loaders for status states across multiple types `[opencti-platform/opencti-graphql/src/domain/status.ts:105-136]()`.

Sources: `[opencti-platform/opencti-graphql/src/domain/status.ts:1-136]()`

---

## 5. Labels and Markings

### 5.1 Labels

Labels are simple tagging entities (`ENTITY_TYPE_LABEL`) used across the platform to organize and classify objects.

### 5.2 Marking Definitions and Group Restrictions

- Marking definitions (`ENTITY_TYPE_MARKING_DEFINITION`) enforce data classification and access boundaries.
- `markingDefinition.js` defines `addAllowedMarkingDefinition`, which automatically registers new markings into groups configured with `auto_new_marking = true` and updates their maximum shareable markings list `[opencti-platform/opencti-graphql/src/domain/markingDefinition.js:59-114]()`.
- `group.js` provides functions such as `groupMaxShareableMarkings` and `defaultMarkingDefinitions` to resolve effective marking boundaries per user group `[opencti-platform/opencti-graphql/src/domain/group.js:78-104]()`.
- `ItemMarkings.tsx` renders markup tags with color indicators matching TLP/PAP classifications or custom admin-assigned colors `[opencti-platform/opencti-front/src/components/ItemMarkings.tsx:27-93]()`.

Sources: `[opencti-platform/opencti-graphql/src/domain/markingDefinition.js:1-114]()`, `[opencti-platform/opencti-graphql/src/domain/group.js:71-104()`, `[opencti-platform/opencti-front/src/components/ItemMarkings.tsx:1-195]()`

---

## 6. Kill Chain Phases

Kill chain phases (`ENTITY_TYPE_KILL_CHAIN_PHASE`) model sequential attack stages (e.g., MITRE ATT&CK tactics) used to enrich adversary techniques and campaigns.

---

## 7. Natural Language Space to Code Entity Space Mapping

### Diagram 3: Entity Settings Natural Language to Code Entities

```mermaid
graph LR
  NL_Settings["Entity Settings Concept"] --> Code_EntitySetting["ENTITY_TYPE_ENTITY_SETTING"]
  Code_EntitySetting --> Code_Find["findByType()"]
  Code_EntitySetting --> Code_Batch["batchEntitySettingsByType()"]
  Code_EntitySetting --> Code_Edit["entitySettingEditField()"]
  Code_Edit --> Code_Notify["notify() (Redis BUS_TOPICS)"]
```

### Diagram 4: Vocabularies and Status Templates Natural Language to Code Entities

```mermaid
graph LR
  NL_Vocab["Open Vocabularies Concept"] --> Code_VocabEntity["ENTITY_TYPE_VOCABULARY"]
  Code_VocabEntity --> Code_VocabField["OpenVocabField.tsx"]
  Code_VocabField --> Code_Query["OpenVocabFieldQuery"]
  
  NL_Workflow["Status Templates Concept"] --> Code_Status["ENTITY_TYPE_STATUS"]
  Code_Status --> Code_StatusDomain["status.ts"]
  Code_StatusDomain --> Code_GetTypeStatus["getTypeStatuses()"]
```

Sources: `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:30-105]()`, `[opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx:12-36]()`, `[opencti-platform/opencti-graphql/src/domain/status.ts:35-101]()`

---

## 8. Summary

- **Entity Settings:** Centralize customization for entities including attribute enforcement, mandatory inputs, and workflow settings.
- **Vocabularies:** Provide standardized taxonomies organized into categories accessed via React combobox components.
- **Workflows & Status Templates:** Control entity processing lifecycles through ordered states and status batch loading.
- **Labels & Markings:** Enforce classification boundaries and tagging with dynamic group inheritance and color mapping.
- **Kill Chain Phases:** Structure adversary tactics and stages for threat intelligence analysis.

Sources: `[opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-domain.ts:1-132]()`, `[opencti-platform/opencti-graphql/src/domain/status.ts:1-136]()`, `[opencti-platform/opencti-front/src/components/ItemMarkings.tsx:1-195]()`

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-test-docs.yml](.github/workflows/ci-test-docs.yml)
- [docs/docs/administration/assets/authentication-strategies.png](docs/docs/administration/assets/authentication-strategies.png)
- [docs/docs/administration/assets/login-message-configuration1.png](docs/docs/administration/assets/login-message-configuration1.png)
- [docs/docs/administration/assets/login-message-configuration2.jpeg](docs/docs/administration/assets/login-message-configuration2.jpeg)
- [docs/docs/administration/assets/login-message-illustration1.jpeg](docs/docs/administration/assets/login-message-illustration1.jpeg)
- [docs/docs/administration/assets/login-message-illustration2.png](docs/docs/administration/assets/login-message-illustration2.png)
- [docs/docs/administration/assets/platform_banner.png](docs/docs/administration/assets/platform_banner.png)
- [docs/docs/administration/assets/sso-oidc-configuration-example.png](docs/docs/administration/assets/sso-oidc-configuration-example.png)
- [docs/docs/administration/assets/sso-oidc-groups-example.png](docs/docs/administration/assets/sso-oidc-groups-example.png)
- [docs/docs/administration/authentication-via-ui.md](docs/docs/administration/authentication-via-ui.md)
- [docs/docs/administration/merging.md](docs/docs/administration/merging.md)
- [docs/docs/administration/policies.md](docs/docs/administration/policies.md)
- [docs/docs/administration/segregation.md](docs/docs/administration/segregation.md)
- [docs/docs/administration/users.md](docs/docs/administration/users.md)
- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/usage/dashboards-share.md](docs/docs/usage/dashboards-share.md)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)

</details>



This document provides a high-level overview of the authentication mechanisms, authorization model, and security features implemented in OpenCTI. It covers how the platform identifies users, enforces access controls, manages sessions, and handles enterprise licensing.

For detailed technical implementation, see the following child pages:
- [Authentication System](#5.1) — Detailed strategies (Local, LDAP, OpenID, SAML, OAuth), Passport.js integration, database-driven `AuthenticationProvider` module, CyberArk secrets integration, XTM JWT auth, and platform crypto / multi-token HMAC.
- [Authorization and Access Control](#5.2) — Capability system, Role-Based Access Control (RBAC), user/group/organization hierarchy, marking definitions, organization restriction, effective confidence level, authorized members, dissemination/exclusion lists, user merge, and request access workflow.
- [Session Management](#5.3) — Session storage in Redis or in-memory, session lifecycle, cookie handling, session timeout via `TimeoutLock`, and `sessionStore` implementations.
- [Enterprise Edition and Licensing](#5.4) — Enterprise Edition license model, license verification, XTM Hub registration and client, feature gating, and EE-only features.

---

## Authentication System

OpenCTI utilizes `passport.js` as the foundation for authentication middleware integration, supporting multiple authentication strategies ranging from local database credentials to enterprise single sign-on (SSO) providers [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-4](). 

The platform supports local authentication (via hashed passwords using `bcryptjs`), LDAP directories, OpenID Connect (OIDC), SAML 2.1, and HTTP header/certificate-based authentications [docs/docs/administration/authentication-via-ui.md:13-23](). The configuration is managed dynamically through a database-driven `AuthenticationProvider` module rather than static environment files [opencti-platform/opencti-graphql/src/config/conf.js:46-46](). Additionally, API token generation utilizes a secure multi-token HMAC cryptographic verification scheme [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts:1-12]().

For details, see [Authentication System](#5.1).

Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-4]()  
- [docs/docs/administration/authentication-via-ui.md:13-23]()  
- [opencti-platform/opencti-graphql/src/config/conf.js:46-46]()  
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts:1-12]()

---

## Authorization and Access Control

Authorization in OpenCTI combines a capability-based system with Role-Based Access Control (RBAC) and strict data segregation [docs/docs/administration/users.md:1-5](). Permissions are structured around discrete capabilities (e.g., `KNOWLEDGE_KNUPDATE`, `SETTINGS_SETACCESSES`) assigned to roles and grouped within user-organization hierarchies [docs/docs/administration/users.md:13-20]().

Data segregation is enforced via marking definitions (such as TLP and PAP levels) and organization-level restrictions [docs/docs/administration/segregation.md:1-17](). The platform also calculates an effective confidence level per user to govern interaction with sensitive knowledge, while dissemination and exclusion lists control external data sharing.

For details, see [Authorization and Access Control](#5.2).

Sources:  
- [docs/docs/administration/users.md:1-20]()  
- [docs/docs/administration/segregation.md:1-17]()

---

## Session Management

User sessions are managed using `express-session` backed by either a Redis cluster or an in-memory session store [opencti-platform/opencti-graphql/config/default.json:96-107](). Session identifiers are securely signed using derived platform cryptographic keys [opencti-platform/opencti-graphql/src/database/session.js:14-17]().

The platform supports configurable session timeouts (`app:session_timeout`), absolute limits, and idle locking via the frontend `TimeoutLock` component [docs/docs/deployment/configuration.md:43-44](). Administrators can also forcibly terminate active sessions (`killUserSessions`) to enforce security policies immediately after credential modifications [opencti-platform/opencti-graphql/src/database/session.js:66-142]().

For details, see [Session Management](#5.3).

Sources:  
- [opencti-platform/opencti-graphql/config/default.json:96-107]()  
- [opencti-platform/opencti-graphql/src/database/session.js:14-142]()  
- [docs/docs/deployment/configuration.md:43-44]()

---

## Enterprise Edition and Licensing

The Enterprise Edition (EE) subsystem provides license verification, client registration with the XTM Hub, and UI feature gating [opencti-platform/opencti-graphql/config/default.json:6-6](). 

Licenses are verified cryptographically upon platform startup and periodically refreshed. Depending on the validity of the license, advanced automation, expanded access controls, and specialized connectors are enabled or hidden within the React frontend and GraphQL API middleware.

For details, see [Enterprise Edition and Licensing](#5.4).

Sources:  
- [opencti-platform/opencti-graphql/config/default.json:6-6]()

---

## Security Integrations and Background Tasks

Platform background tasks (managed by `taskManager.js`) execute under the permission context of the user who initiated them, ensuring that bulk actions, merges, and automated playbooks strictly respect RBAC and data marking constraints [opencti-platform/opencti-graphql/src/manager/taskManager.js:90-133](). 

Furthermore, OpenCTI integrates with enterprise secret management systems such as **CyberArk CCP** to dynamically fetch sensitive backend credentials, mitigating risks associated with plain-text configuration files.

Sources:  
- [opencti-platform/opencti-graphql/src/manager/taskManager.js:90-133]()

---

## Security Architecture Code Mapping

Title: "Authentication and Authorization Code Entity Architecture"
```mermaid
graph TD
    subgraph "HTTP & Routing Layer"
        HTTP["httpPlatform.js"] --> Passport["passport.authenticate()"]
    end

    subgraph "Strategy & Provider Domain"
        Passport --> AuthProv["authenticationProvider-domain.ts"]
        AuthProv --> UserDom["user-domain.js"]
    end

    subgraph "Authorization & Crypto Core"
        UserDom --> Access["access.ts (isUserHasCapability)"]
        UserDom --> Crypto["platformCrypto.ts (generateTokenHmac)"]
    end

    subgraph "Database & Storage"
        Crypto --> DB["Elasticsearch / OpenSearch Middleware"]
    end
```
Sources:  
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js:3-15]()  
- [opencti-platform/opencti-graphql/src/domain/user.js:1-126]()  
- [opencti-platform/opencti-graphql/src/utils/access.ts:1-123]()  

Title: "Session and State Management Code Entity Architecture"
```mermaid
graph LR
    subgraph "Session Layer"
        Req["Incoming Request"] --> SessMid["express-session Middleware"]
        SessMid --> Store["sessionStore-redis.js / sessionStore-memory.js"]
    end

    subgraph "Redis Infrastructure"
        Store --> RedisDB["Redis Cache & Stream Bus"]
    end

    subgraph "Frontend UI Components"
        Timeout["TimeoutLock.tsx"] -.->|Idle Monitoring| SessMid
    end
```
Sources:  
- [opencti-platform/opencti-graphql/src/database/session.js:1-142]()  
- [opencti-platform/opencti-graphql/src/database/sessionStore-redis.js:1-103]()  
- [opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx:1-50]()

---

# Page: Authentication System

# Authentication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-test-docs.yml](.github/workflows/ci-test-docs.yml)
- [docs/docs/administration/assets/authentication-strategies.png](docs/docs/administration/assets/authentication-strategies.png)
- [docs/docs/administration/assets/login-message-configuration1.png](docs/docs/administration/assets/login-message-configuration1.png)
- [docs/docs/administration/assets/login-message-configuration2.jpeg](docs/docs/administration/assets/login-message-configuration2.jpeg)
- [docs/docs/administration/assets/login-message-illustration1.jpeg](docs/docs/administration/assets/login-message-illustration1.jpeg)
- [docs/docs/administration/assets/login-message-illustration2.png](docs/docs/administration/assets/login-message-illustration2.png)
- [docs/docs/administration/assets/platform_banner.png](docs/docs/administration/assets/platform_banner.png)
- [docs/docs/administration/assets/sso-oidc-configuration-example.png](docs/docs/administration/assets/sso-oidc-configuration-example.png)
- [docs/docs/administration/assets/sso-oidc-groups-example.png](docs/docs/administration/assets/sso-oidc-groups-example.png)
- [docs/docs/administration/authentication-via-ui.md](docs/docs/administration/authentication-via-ui.md)
- [docs/docs/administration/merging.md](docs/docs/administration/merging.md)
- [docs/docs/administration/policies.md](docs/docs/administration/policies.md)
- [docs/docs/administration/segregation.md](docs/docs/administration/segregation.md)
- [docs/docs/administration/users.md](docs/docs/administration/users.md)
- [docs/docs/deployment/configuration.md](docs/docs/deployment/configuration.md)
- [docs/docs/deployment/telemetry.md](docs/docs/deployment/telemetry.md)
- [docs/docs/usage/dashboards-share.md](docs/docs/usage/dashboards-share.md)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx)
- [opencti-platform/opencti-graphql/config/default.json](opencti-platform/opencti-graphql/config/default.json)
- [opencti-platform/opencti-graphql/src/config/conf.js](opencti-platform/opencti-graphql/src/config/conf.js)
- [opencti-platform/opencti-graphql/src/database/raw-file-storage.ts](opencti-platform/opencti-graphql/src/database/raw-file-storage.ts)
- [opencti-platform/opencti-graphql/src/database/smtp.js](opencti-platform/opencti-graphql/src/database/smtp.js)
- [opencti-platform/opencti-graphql/src/domain/xtm-auth.ts](opencti-platform/opencti-graphql/src/domain/xtm-auth.ts)
- [opencti-platform/opencti-graphql/src/http/httpPlatform.js](opencti-platform/opencti-graphql/src/http/httpPlatform.js)
- [opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts](opencti-platform/opencti-graphql/src/manager/platformUsageMetricsManager.ts)
- [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts](opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql)
- [opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts](opencti-platform/opencti-graphql/src/telemetry/platformHealthMetrics.ts)
- [opencti-platform/opencti-graphql/src/utils/email.ts](opencti-platform/opencti-graphql/src/utils/email.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/xtmAuth-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/platformUsageMetricsManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/file-storage-used-size-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts)

</details>



This document details the authentication mechanisms implemented in OpenCTI, covering the Passport.js integration, supported authentication strategies (local, LDAP, OpenID Connect, SAML, OAuth2), the database-driven SSO configuration system (`AuthenticationProvider`), external secret management with CyberArk, XTM JWT authentication, and the platform cryptographic multi-token HMAC architecture.

For authorization and access control mechanisms, see section 5.2. For session management details, see section 5.3.

---

## Authentication Architecture Overview

OpenCTI implements a pluggable authentication system orchestrated via Passport.js [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-5](). The platform supports both static configuration-based strategies and dynamic, database-driven Single Sign-On (SSO) providers managed via the `AuthenticationProvider` module [opencti-platform/opencti-graphql/src/modules/authenticationProvider/authenticationProvider-types.ts]().

### Diagram: Natural Language Space to Code Entity Space for Authentication

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        WebLogin["Web Login Form"]
        SSOCallback["SSO Identity Provider Callback"]
        APIRequest["API Bearer Token Request"]
    end

    subgraph "CodeEntitySpace"
        HttpPlatform["opencti-platform/opencti-graphql/src/http/httpPlatform.js"]
        PassportMiddleware["passport.authenticate()"]
        UserDomain["opencti-platform/opencti-graphql/src/domain/user.js"]
        AuthProviderConfig["opencti-platform/opencti-graphql/src/modules/authenticationProvider/providers-configuration.ts"]
    end

    WebLogin -->|"Triggers Route"| HttpPlatform
    SSOCallback -->|"Invokes Strategy"| PassportMiddleware
    APIRequest -->|"Extracts Bearer Token"| UserDomain
    HttpPlatform -->|"Loads Providers"| AuthProviderConfig
    PassportMiddleware -->|"Resolves User"| UserDomain
```

Sources: [opencti-platform/opencti-graphql/src/http/httpPlatform.js:4-5](), [opencti-platform/opencti-graphql/src/domain/user.js:107-122](), [opencti-platform/opencti-graphql/modules/authenticationProvider/providers-configuration.ts]()

---

## Passport.js Integration and Strategy Configuration

OpenCTI leverages Passport.js middleware to handle incoming requests across various authentication pipelines. Configuration parameters defined at the platform level are mapped to strategy options to unify handling across providers.

| Configuration Key    | Passport Option   | Applicable Strategy    |
|----------------------|-------------------|-----------------------|
| `client_id`          | `clientID`        | OAuth2, OpenID Connect |
| `client_secret`      | `clientSecret`    | OAuth2, OpenID Connect |
| `callback_url`       | `callbackURL`     | All SSO strategies     |
| `bind_dn`            | `bindDN`          | LDAP                   |
| `search_base`        | `searchBase`      | LDAP                   |
| `entry_point`        | `entryPoint`      | SAML                   |

Sources: [docs/docs/deployment/authentication.md:51-138](), [docs/docs/deployment/configuration.md:13-28]()

---

## Database-Driven SSO Configuration (`AuthenticationProvider`)

The platform utilizes the `AuthenticationProvider` module to store SSO configurations as database entities (`ENTITY_TYPE_AUTHENTICATION_PROVIDER`) [opencti-platform/opencti-graphql/src/config/conf.js:46](). This architecture allows administrators to add, modify, or toggle external authentication mechanisms dynamically through the UI without requiring backend restarts or modifications to static environment variables.

Each authentication provider entity contains:
- **Type**: Identifies the strategy category (e.g., `LDAP`, `OIDC`, `SAML`, `OAUTH2`).
- **Configuration**: A JSON payload storing strategy-specific endpoints, secrets, and mapping rules.
- **Enabled Flag**: Controls whether the provider option is exposed on the login interface.

Sources: [docs/docs/administration/authentication-via-ui.md:1-23](), [opencti-platform/opencti-graphql/src/config/conf.js:46]()

---

## Authentication Strategies

### Local Strategy

The local strategy authenticates users against credential records stored within the OpenCTI database [docs/docs/administration/authentication-via-ui.md:60-64]().
- Passwords are secured using `bcrypt` hashing [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts:1-2]().
- Enforces configurable local password policies (minimum length, required character classes, validity duration) [docs/docs/administration/policies.md:26-40]().
- The default admin user is pre-provisioned on startup unless `APP__ADMIN__EXTERNALLY_MANAGED` is set to `true` [docs/docs/deployment/configuration.md:46]().

### LDAP Strategy

LDAP authentication validates user credentials against an enterprise directory service [docs/docs/administration/authentication-via-ui.md:20]().
- Supports connection strings, bind DNs, search bases, and custom filters.
- Handles automatic mapping of directory groups and organizations into OpenCTI authorization structures.

### SAML and OpenID Connect (OIDC)

Enterprise SSO strategies provide integration with identity providers such as Keycloak, Azure AD, or Okta [docs/docs/administration/authentication-via-ui.md:21-22]().
- **OpenID Connect**: Configured via discovery endpoints, client IDs, and client secrets [docs/docs/administration/authentication-via-ui.md:98-106]().
- **SAML v2.0**: Requires an entry point, issuer identifier, and PEM-formatted IdP certificate for signature validation [docs/docs/administration/authentication-via-ui.md:107-118](). Supports assertion signing and request signing options.

Sources: [docs/docs/administration/authentication-via-ui.md:13-118](), [docs/docs/administration/policies.md:26-40](), [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts:1-2]()

---

## Secret Management Integration (CyberArk)

To support enterprise-grade security compliance, OpenCTI integrates with external secret stores:
- **CyberArk Central Credential Provider (CCP)**: The platform can retrieve sensitive LDAP bind passwords or SAML/OIDC client secrets dynamically at runtime from CyberArk CCP, eliminating the need to store plaintext secrets in configuration files or database fields.
- **Mocking Services**: Development and testing environments use mock containers (`mokapi`) to simulate secure credential retrieval [opencti-platform/opencti-dev/docker-compose.yml:195-206]().

Sources: [opencti-platform/opencti-dev/docker-compose.yml:195-206]()

---

## XTM JWT Authentication and Platform Crypto

### XTM Ecosystem JWT Authentication
OpenCTI integrates with the broader Filigran XTM (Extended Threat Management) ecosystem [opencti-platform/opencti-graphql/config/default.json:223-237](). The platform retrieves JSON Web Key Sets (JWKS) via `getXtmJwks` to validate incoming cross-platform JSON Web Tokens, allowing unified authentication across connected XTM components [opencti-platform/opencti-graphql/src/http/httpPlatform.js:17]().

### Multi-Token HMAC System
The platform implements a cryptographic multi-token authentication mechanism for API access:
- User API tokens are stored securely as **HMAC hashes** rather than plaintext strings, preventing exposure if the database is read [opencti-platform/opencti-graphql/src/domain/user.js:49-50]().
- Tokens support optional **expiration timestamps** and granular usage auditing via `getTokensUsage` and `updateTokenUsage`.

Sources: [opencti-platform/opencti-graphql/config/default.json:223-237](), [opencti-platform/opencti-graphql/src/http/httpPlatform.js:17](), [opencti-platform/opencti-graphql/src/domain/user.js:49-50]()

---

## Admin User Initialization and External Management

Platform bootstrapping ensures an initial administrator account exists using environment variables:
- `APP__ADMIN__EMAIL` (default: `admin@opencti.io`) [docs/docs/deployment/configuration.md:47]()
- `APP__ADMIN__PASSWORD` (default: `ChangeMe`) [docs/docs/deployment/configuration.md:48]()
- `APP__ADMIN__TOKEN` (default: `ChangeMe`, must be a valid UUIDv4) [docs/docs/deployment/configuration.md:49]()

When `APP__ADMIN__EXTERNALLY_MANAGED` is enabled (`true`), the default admin provisioning logic is bypassed, delegating user administration entirely to external identity providers [docs/docs/deployment/configuration.md:46]().

Sources: [docs/docs/deployment/configuration.md:45-49](), [opencti-platform/opencti-graphql/src/domain/user.js:113-116]()

---

## Diagram: Authentication Class and Execution Mapping

```mermaid
classDiagram
    class HttpPlatform {
        +sanitizeReferer()
        +decodeStoragePath()
    }
    class UserDomain {
        +getLocalProviderUser()
        +sessionAuthenticateUser()
        +userWithOrigin()
    }
    class AuthDomain {
        +askSendOtp()
        +verifyOtp()
        +verifyMfa()
    }
    class XtmAuth {
        +getXtmJwks()
    }

    HttpPlatform --> UserDomain : "authenticates session"
    HttpPlatform --> XtmAuth : "fetches JWT keys"
    UserDomain --> AuthDomain : "delegates OTP/MFA"
```

Sources: [opencti-platform/opencti-graphql/src/http/httpPlatform.js:15-17](), [opencti-platform/opencti-graphql/src/domain/user.js:107-122](), [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts:35-153]()

---

# Page: Authorization and Access Control

# Authorization and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetListCoreObjects.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetListCoreObjects.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/import/Root.tsx](opencti-platform/opencti-front/src/private/components/data/import/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionContainer.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionContainer.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionMarkings.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionMarkings.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionRoles.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionRoles.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionUsers.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionUsers.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganizationEdition.tsx](opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganizationEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/CapabilitiesList.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/CapabilitiesList.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/Role.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/Role.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/RoleEdition.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/RoleEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/RoleEditionCapabilities.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/RoleEditionCapabilities.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/PublicDashboardCreationForm.tsx](opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/PublicDashboardCreationForm.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/public-dashboard-utils.ts](opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/public-dashboard-utils.ts)
- [opencti-platform/opencti-front/src/public/components/PublicDashboard.tsx](opencti-platform/opencti-front/src/public/components/PublicDashboard.tsx)
- [opencti-platform/opencti-front/src/public/components/dashboard/stix_core_objects/PublicStixCoreObjectsList.tsx](opencti-platform/opencti-front/src/public/components/dashboard/stix_core_objects/PublicStixCoreObjectsList.tsx)
- [opencti-platform/opencti-front/src/public/components/dashboard/stix_relationships/PublicStixRelationshipsList.tsx](opencti-platform/opencti-front/src/public/components/dashboard/stix_relationships/PublicStixRelationshipsList.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useGranted.test.ts](opencti-platform/opencti-front/src/utils/hooks/useGranted.test.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useImportAccess.test.ts](opencti-platform/opencti-front/src/utils/hooks/useImportAccess.test.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useImportAccess.ts](opencti-platform/opencti-front/src/utils/hooks/useImportAccess.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useSensitiveModifications.ts](opencti-platform/opencti-front/src/utils/hooks/useSensitiveModifications.ts)
- [opencti-platform/opencti-front/src/utils/tests/PublicDashboardUtils.test.ts](opencti-platform/opencti-front/src/utils/tests/PublicDashboardUtils.test.ts)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/database/redis/token_usage.ts](opencti-platform/opencti-graphql/src/database/redis/token_usage.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/externalReference.js](opencti-platform/opencti-graphql/src/domain/externalReference.js)
- [opencti-platform/opencti-graphql/src/domain/grant.js](opencti-platform/opencti-graphql/src/domain/grant.js)
- [opencti-platform/opencti-graphql/src/domain/group.js](opencti-platform/opencti-graphql/src/domain/group.js)
- [opencti-platform/opencti-graphql/src/domain/killChainPhase.js](opencti-platform/opencti-graphql/src/domain/killChainPhase.js)
- [opencti-platform/opencti-graphql/src/domain/label.js](opencti-platform/opencti-graphql/src/domain/label.js)
- [opencti-platform/opencti-graphql/src/domain/markingDefinition.js](opencti-platform/opencti-graphql/src/domain/markingDefinition.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/authDirective.ts](opencti-platform/opencti-graphql/src/graphql/authDirective.ts)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/form/form.graphql](opencti-platform/opencti-graphql/src/modules/form/form.graphql)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts](opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-utils.ts](opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-blobTargets.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-blobTargets.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-blobsHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-blobsHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-bulk.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-bulk.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-engine.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-engine.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-filterTargets.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-filterTargets.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-filtersHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-filtersHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-handler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-handler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-handlers.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-handlers.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-individualHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-individualHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-journal.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-journal.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-jsonRemap.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-jsonRemap.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-operationalRelationsHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-operationalRelationsHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-rightsHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-rightsHandler.ts)
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-runtimeHandler.ts](opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-runtimeHandler.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/resolvers/externalReference.js](opencti-platform/opencti-graphql/src/resolvers/externalReference.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/graphql/authDirective-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/graphql/authDirective-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-distribution-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-distribution-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-getWidgetArguments-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-getWidgetArguments-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-utils-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-utils-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/user/isUserInPlatformOrganization-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/user/isUserInPlatformOrganization-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-blobs-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-blobs-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-bulk-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-bulk-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-engine-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-engine-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-filters-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-filters-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-filtersHandler-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-filtersHandler-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-journal-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-journal-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-runtime-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-runtime-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-silentWrite-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/userMerge/userMerge-silentWrite-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/group-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/group-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-data.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-data.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-individualHandler-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-individualHandler-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-operationalRelationsHandler-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-operationalRelationsHandler-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-resolvers-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/userMerge/userMerge-resolvers-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



This page explains OpenCTI's authorization model, which controls what users can access and modify within the platform. The system implements a multi-layered approach combining capability-based permissions, role-based access control (RBAC), organizational boundaries, data classification markings, and confidence levels.

For information about authentication mechanisms (login methods, session management), see [Authentication System](#5.1). For details about session lifecycle and storage, see [Session Management](#5.3).

---

## Overview

OpenCTI's authorization architecture operates at multiple levels:

1. **Capability-Based Access Control**: Granular permissions assigned to roles and inherited by users.
2. **Role-Based Access Control (RBAC)**: Users belong to groups that have roles with specific capabilities.
3. **Organizational Access Control**: Data can be restricted to specific organizations via "Orga-Restriction".
4. **Marking-Based Access Control**: STIX marking definitions classify data sensitivity.
5. **Confidence Level Restrictions**: Groups/users have maximum confidence levels that limit data impact.
6. **Access Restriction (Member-Based)**: Individual entities (feeds, collections, dashboards) can have authorized member lists.

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:38-72]()  
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-146]()

---

## Authorization Architecture

The following diagram illustrates how the system resolves access rights from the user context to the resource layer.

### Natural Language to Code Entity Space: Authorization Resolution

```mermaid
graph TB
    subgraph "UserContext [AuthUser]"
        USER["AuthUser Object"]
        USER_CAPS["capabilities: Capability[]"]
        USER_ORGS["organizations: Organization[]"]
        USER_GROUPS["groups: Group[]"]
        USER_CONF["effective_confidence_level"]
    end
    
    subgraph "DomainEntities [InternalObject]"
        GROUP["ENTITY_TYPE_GROUP"]
        ROLE["ENTITY_TYPE_ROLE"]
        CAP["ENTITY_TYPE_CAPABILITY"]
    end
    
    subgraph "LogicAndMiddleware [access.ts]"
        IS_BYPASS["isBypassUser()"]
        HAS_CAP["isUserHasCapability()"]
        ORGA_RESTRICT["buildUserOrganizationRestrictedFiltersOptions()"]
    end
    
    subgraph "Resource [BasicStoreEntity]"
        ENTITY["Entity Data"]
        ENTITY_ORGS["objectOrganization"]
        ENTITY_MARKS["objectMarking"]
    end
    
    USER --> USER_GROUPS
    USER_GROUPS --> GROUP
    GROUP --> ROLE
    ROLE --> CAP
    
    CAP --> USER_CAPS
    
    USER_CAPS --> IS_BYPASS
    USER_CAPS --> HAS_CAP
    
    USER_ORGS --> ORGA_RESTRICT
    
    IS_BYPASS --> ENTITY
    HAS_CAP --> ENTITY
    ORGA_RESTRICT --> ENTITY
```

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:1-72]()  
- [opencti-platform/opencti-graphql/src/schema/internalObject.js:1-25]()  

---

## Capabilities

Capabilities are atomic permissions defined as strings in the backend. They are assigned to roles and inherited by users via group membership.

### Key Capabilities and Implementation

| Constant | Description | Implementation Pointer |
|------------|-------------|-----------------------|
| `BYPASS` | Super admin access, bypasses all access checks | [opencti-platform/opencti-graphql/src/utils/access.ts:41-41]() |
| `KNOWLEDGE_KNUPDATE` | Permission to edit knowledge entities | [opencti-platform/opencti-graphql/src/utils/access.ts:53-53]() |
| `KNOWLEDGE_KNUPDATE_KNDELETE` | Permission to delete entities | [opencti-platform/opencti-graphql/src/utils/access.ts:55-55]() |
| `KNOWLEDGE_KNUPDATE_KNMERGE` | Permission to merge entities | [opencti-platform/opencti-graphql/src/utils/access.ts:56-56]() |
| `SETTINGS_SETACCESSES` | Manage users, groups, and roles | [opencti-platform/opencti-graphql/src/utils/access.ts:44-44]() |
| `KNOWLEDGE_ORGANIZATION_RESTRICT` | Manage organization-based access restrictions | [opencti-platform/opencti-graphql/src/utils/access.ts:54-54]() |

### Capability Check Flow

The function `isUserHasCapability(user, capability)` is the primary method for validating capabilities across domain logic. It verifies if the user inherits the given capability either directly or through role/group membership.

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:38-72]()  
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:33-33]()

---

## User, Group, and Role Hierarchy

OpenCTI uses a relationship-based model for access inheritance, which supports flexible and fine-grained permission assignments.

- **User**: Identity linked to authentication; can belong to multiple groups.
- **Group**: Collections of users; defines default markings, confidence levels, roles, and marking restrictions.
- **Role**: Bundles capabilities to be assigned to groups.

### Implementation of Inheritance

The key internal relationships linking these entities are:
- User to Group membership via `RELATION_MEMBER_OF`
- Group to Role assignment via `RELATION_HAS_ROLE`
- Role to Capability definition via `RELATION_HAS_CAPABILITY`

These relationships define the effective permissions a user holds by aggregating all capabilities from their groups' roles.

### Effective Confidence Level Computation

Groups define a maximum confidence level with optional per-entity-type overrides. The user's effective confidence is the highest allowable confidence level inherited from all their groups, considering overrides.

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:100-145]()  
- [opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx:60-66]()

---

## Marking-Based Access Control

OpenCTI classifies data sensitivity using STIX marking definitions (e.g., TLP levels).

- Users gain allowed markings from the aggregation of their groups' marking relations.
- Entities have `objectMarking` properties that must be included within the user's allowed markings for access.

Groups can restrict shareable marking types and define default markings automatically assigned to new data.

### Access Decision Logic

```mermaid
graph LR
    subgraph "UserAccess"
        USER["AuthUser"]
        ALLOWED["allowed_marking[]"]
    end
    
    subgraph "EntityData"
        ENTITY["BasicStoreEntity"]
        OBJ_MARKING["objectMarking[]"]
    end
    
    USER --> ALLOWED
    ENTITY --> OBJ_MARKING
    ALLOWED -- "Must contain all" --> OBJ_MARKING
```

Sources:  
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:144-144]()  
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts:104-124]()

---

## Organization Restriction (Orga-Restriction)

OpenCTI supports organizational access segregation.

- Entities may have an `objectOrganization` relation restricting visibility.
- Users belong to organizations; access is granted only if the entity belongs to a user's organization or its descendants.
- This restriction is optional and disabled for users with the `BYPASS` capability.

### Restriction Implementation

Implemented primarily in utility functions like `isUserInPlatformOrganization` or organization restriction queries which filter search and data access paths based on assigned organization IDs.

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:34-34]()  
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:11-11]()

---

## Effective Confidence Level

OpenCTI controls data impact confidence via user/group confidence levels to prevent unauthorized users from assigning or modifying entities with confidence levels beyond their permitted range.

- Confidence levels cascade from groups to users.
- Entities carry confidence marking properties.
- Requests and operations validate confidence level compliance.

Sources:  
- [opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx:60-66]()  

---

## Authorized Members Lists and Access Restriction

OpenCTI supports finer member-based access controls on entities like Workspaces, Dashboards, or Feeds.

- An entity can define an `authorizedMembers` list setting explicit access per member.
- Access rights include `view`, `edit`, `admin`, and optionally `use`.
- Dissemination and exclusion lists use a similar approach to control sharing and data distribution.

### Access Rights Model

| Access Right | Description |
|--------------|-------------|
| `view`       | Read-only access |
| `use`        | Limited usage access (feature-flag controlled) |
| `edit`       | Modification permitted |
| `admin`      | Full control including access management |

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:97-106]()  

---

## User Merge Workflow

When two user identities are merged, the `userMerge` engine reassigned associated history, tokens, groups, and permissions to the target user while cleaning up references to the source user.

Sources:  
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-engine.ts:1-50]()  
- [opencti-platform/opencti-graphql/src/modules/userMerge/userMerge-handlers.ts:1-30]()

---

## Request Access Workflow

When a user requires access to an entity for which they lack permission:

1. They can submit a **Request Access** action or form in the UI.
2. The request triggers notifications or workflow entries to administrators.
3. Administrators may grant access by adding the user/group to the `authorizedMembers` list or adjusting group memberships.

Sources:  
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts:1-40]()  
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:61-61]()

---

## Summary of Access Decision Flow

When a user requests access to an entity, the platform performs authorization and visibility validations:

### Code-Entity Mapping: Access Control Decision Flow Diagram

```mermaid
sequenceDiagram
    participant C as "GraphQL_Context"
    participant A as "access.ts"
    participant D as "Task_Manager"
    participant E as "ElasticSearch_Engine"

    C->>A: "isBypassUser(user)"
    alt Bypass User
        A->>D: "Return no filters"
    else Normal User
        A->>A: "buildUserOrganizationRestrictedFiltersOptions(user)"
        A->>D: "Return orga-restricted filters"
    end
    D->>E: "elList with filters"
    E-->>D: "Filtered results back"
```

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:38-72]()  
- [opencti-platform/opencti-graphql/src/manager/taskManager.js:79-120]()  

---

## Key Classes and Functions

| Name | Description | Location |
|-------|------------|----------|
| `isUserHasCapability(user, capability)` | Checks if user has a specific capability | [opencti-platform/opencti-graphql/src/utils/access.ts:33-33]() |
| `isUserInPlatformOrganization(user)` | Checks if user belongs to the platform organization | [opencti-platform/opencti-graphql/src/utils/access.ts:34-34]() |
| `computeUserMemberAccessIds(...)` | Computes member access rights mapping | [opencti-platform/opencti-graphql/src/utils/access.ts:30-30]() |

---

## Summary

OpenCTI implements comprehensive, layered authorization and access control based on capabilities, roles, groups, organizations, markings, confidence levels, and member-based restrictions to enforce data confidentiality and integrity while supporting flexible workflows.

Sources:  
- [opencti-platform/opencti-graphql/src/utils/access.ts:1-1335]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/Index.tsx](opencti-platform/opencti-front/src/private/Index.tsx)
- [opencti-platform/opencti-front/src/private/components/AuthBoundary.jsx](opencti-platform/opencti-front/src/private/components/AuthBoundary.jsx)
- [opencti-platform/opencti-front/src/private/components/Error.jsx](opencti-platform/opencti-front/src/private/components/Error.jsx)
- [opencti-platform/opencti-front/src/private/components/RootSearch.tsx](opencti-platform/opencti-front/src/private/components/RootSearch.tsx)
- [opencti-platform/opencti-front/src/private/components/Search.tsx](opencti-platform/opencti-front/src/private/components/Search.tsx)
- [opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx](opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Entities.tsx](opencti-platform/opencti-front/src/private/components/data/Entities.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Relationships.tsx](opencti-platform/opencti-front/src/private/components/data/Relationships.tsx)
- [opencti-platform/opencti-front/src/private/components/search/SearchContainerQuery.tsx](opencti-platform/opencti-front/src/private/components/search/SearchContainerQuery.tsx)
- [opencti-platform/opencti-front/src/private/components/search/SearchIndexedFiles.tsx](opencti-platform/opencti-front/src/private/components/search/SearchIndexedFiles.tsx)
- [opencti-platform/opencti-graphql/src/database/session.js](opencti-platform/opencti-graphql/src/database/session.js)
- [opencti-platform/opencti-graphql/src/database/sessionStore-memory.js](opencti-platform/opencti-graphql/src/database/sessionStore-memory.js)
- [opencti-platform/opencti-graphql/src/database/sessionStore-redis.js](opencti-platform/opencti-graphql/src/database/sessionStore-redis.js)

</details>



## Purpose and Scope

This document details the implementation and operational aspects of the session management system in OpenCTI. It covers the session storage options (`RedisStore` vs `SessionStoreMemory`), session lifecycle including creation, extension, and termination, cookie configuration parameters, the frontend session timeout lock mechanism (`TimeoutLock`), and available backend session helper APIs for session operations.

The session management system is critical to maintaining user authentication state across HTTP requests. It ensures proper session storage, security, and timeout handling, enabling a secure and scalable multi-node or single-node deployment.

The document excludes authentication mechanisms and authorization logic, which are covered separately in [Authentication System](#5.1) and [Authorization and Access Control](#5.2).

Sources: `[opencti-graphql/src/database/session.js:1-143]()`, `[opencti-graphql/src/database/sessionStore-redis.js:11-103]()`, `[opencti-graphql/src/database/sessionStore-memory.js:25-150]()`

---

## Session Storage Architecture

OpenCTI supports two types of session stores, selectable via configuration (`app:session_manager`):

| Storage Strategy | Config (`app:session_manager`) | Use Case               | Code Entity / Implementation         |
|------------------|-------------------------------|------------------------|-------------------------------------|
| Redis-based      | `"shared"`                    | Multi-node deployments | `RedisStore` in `sessionStore-redis.js` |
| Memory-based     | Any other value               | Single-node deployments | `SessionStoreMemory` in `sessionStore-memory.js` |

When Redis is chosen, the platform relies on Redis as a centralized session store that supports distributed locking via `AsyncLock` and persistence of session data `[opencti-graphql/src/database/sessionStore-redis.js:3-20]()`. The memory store uses an `LRUCache` in a single backend instance, suitable for non-scaled setups `[opencti-graphql/src/database/sessionStore-memory.js:1-38]()`.

### Storage Architecture Bridge (Code Entity Space)

```mermaid
graph TB
    subgraph "Natural Language Space"
        API["Application Session Request"]
        CONFIG["Session Manager Config"]
    end

    subgraph "Code Entity Space"
        GET_APP_SESSION["createApplicationSession() in session.js"] --> CHECK{{"sessionManager === 'shared'"}}
        CHECK -->|Yes| REDIS_STORE["RedisStore in sessionStore-redis.js"]
        CHECK -->|No| MEM_STORE["SessionStoreMemory in sessionStore-memory.js"]
        REDIS_STORE --> REDIS_OPS["redis.js (getSession, setSession, extendSession)"]
        MEM_STORE --> LRU_CACHE["LRUCache (lru-cache)"]
    end

    API --> GET_APP_SESSION
    CONFIG --> GET_APP_SESSION
```

Sources: `[opencti-graphql/src/database/session.js:29-58]`, `[opencti-graphql/src/database/sessionStore-redis.js:11-67]`, `[opencti-graphql/src/database/sessionStore-memory.js:25-40]()`

---

## Session Middleware Configuration

The session middleware integrates with the Express HTTP server stack to handle session management transparently. It uses the `express-session` library and instantiates a store depending on the configured session manager `[opencti-graphql/src/database/session.js:1-58]()`.

### Middleware Initialization Flow

```mermaid
graph TB
    subgraph "Code Entity Initialization"
        CONFIG_FN["nconf.get('app:session_manager')"] --> CREATE_SESSION["createApplicationSession()"]
        CREATE_SESSION --> STORE_CHECK{{"isRedisSession"}}
        STORE_CHECK -->|True| REDIS_INIT["createRedisSessionStore()"]
        STORE_CHECK -->|False| MEM_INIT["createMemorySessionStore()"]
        REDIS_INIT --> STORE_OBJ["sessionStore wrapper"]
        MEM_INIT --> STORE_OBJ
        STORE_OBJ --> SESSION_EXPRESS["session() from express-session"]
    end

    subgraph "Execution Pipeline"
        SESSION_EXPRESS --> EXPORT_MID["getSessionMiddleware()"]
        EXPORT_MID --> EXPRESS_SERVER["Express Server Middleware Stack"]
    end
```

### Key Configuration Parameters

| Parameter           | Config Key                     | Default           | Description                                             |
|---------------------|--------------------------------|-------------------|---------------------------------------------------------|
| `session_manager`    | `app:session_manager`           | Not set by default | Selects session store implementation (`shared` for Redis, else memory) `[opencti-graphql/src/database/session.js:10-31]()`. |
| `session_timeout`    | `app:session_timeout`           | N/A               | TTL of user sessions in milliseconds `[opencti-graphql/src/database/session.js:26-33]()`. |
| `session_cookie`     | `app:session_cookie` (boolean)  | `false`           | If `true`, uses browser session cookies without expiry `[opencti-graphql/src/database/session.js:32-33]()`. |
| `session_secret`     | Derived from platform crypto   | N/A               | Secret key for signing session cookies via `getPlatformCrypto()` `[opencti-graphql/src/database/session.js:14-17]()`. |

Sources: `[opencti-graphql/src/database/session.js:1-58]()`

---

## Session Lifecycle & Operations API

User sessions are managed through creation, extension, and termination using the `express-session` store interface, along with helper APIs exposed in `session.js` `[opencti-graphql/src/database/session.js:66-142]()`.

```mermaid
sequenceDiagram
    participant Client
    participant Express as "Express Server"
    participant Session as "session.js"
    participant Store as "RedisStore / SessionStoreMemory"

    Client->>Express: "POST /graphql (login mutation)"
    Express->>Session: "getSessionMiddleware()"
    Session->>Store: "set(sid, sessionData)"
    Store-->>Client: "Set-Cookie: opencti_session=..."
    
    Client->>Express: "Subsequent HTTP request"
    Express->>Store: "get(sid) & touch(sid)"
    Store-->>Express: "Session active & TTL extended"

    Client->>Express: "Logout or session termination"
    Express->>Session: "killSession(sessionId)"
    Session->>Store: "destroy(sid)"
    Store-->>Client: "Clear-Cookie: opencti_session"
```

### Session Management Functions (`session.js`)

- `findSessions()`: Fetches all active sessions from the store via `store.all()`, groups them by `user.id`, and maps them to clean metadata objects `[opencti-graphql/src/database/session.js:66-81]()`.
- `findUserSessions(userId)`: Calls `findSessions()` and extracts active sessions for a specific user ID `[opencti-graphql/src/database/session.js:83-87]()`.
- `killSession(sessionId)`: Strips the store prefix and invokes `store.destroy(sessionId)` `[opencti-graphql/src/database/session.js:90-93]()`.
- `killUserSessions(userId)`: Resolves all sessions for a given user and terminates them in a loop `[opencti-graphql/src/database/session.js:104-108]()`.
- `killOtherUserSessions(userId, currentSessionId)`: Terminates all sessions for a user except the current session ID `[opencti-graphql/src/database/session.js:110-118]()`.
- `killUserSessionsOverLimit(userId, maxConcurrentSessions)`: Sorts user sessions by creation time (oldest first) and evicts excess sessions to enforce concurrency limits `[opencti-graphql/src/database/session.js:120-142]()`.

Sources: `[opencti-graphql/src/database/session.js:66-142]()`

---

## Redis Session Store Implementation

The `RedisStore` class in `sessionStore-redis.js` extends `session.Store` to provide Redis-backed session persistence with concurrency locking and caching `[opencti-graphql/src/database/sessionStore-redis.js:11-103]()`.

```mermaid
classDiagram
    class Store {
        <<express-session>>
    }

    class RedisStore {
        -ttl: number
        -prefix: string
        -scanCount: number
        -serializer: JSON
        -touchCache: LRUCache
        -locker: AsyncLock
        +get(sid, cb)
        +set(sid, sess, cb)
        +touch(sid, sess, cb)
        +destroy(sid, cb)
        +all(cb)
        +clear(cb)
        +length(cb)
        +expiration(sid, cb)
        -_getAllKeys(cb)
    }

    Store <|-- RedisStore
    RedisStore --> AsyncLock : uses for concurrency control
    RedisStore --> LRUCache : uses for touch caching
```

### Key Implementation Mechanisms

- **Concurrency Control:** Utilizes `AsyncLock` (`this.locker.acquire(key, ...)`) to serialize read, write, and touch operations per session key `[opencti-graphql/src/database/sessionStore-redis.js:20-66]()`.
- **Touch Cache:** Uses an `LRUCache` (`this.touchCache`) to throttle frequent `EXPIRE` commands on session touches if requests happen closely together `[opencti-graphql/src/database/sessionStore-redis.js:18-20, 50-67]()`.
- **Delegated Redis Calls:** Interacts with internal Redis helper functions (`getSession`, `setSession`, `extendSession`, `killSession`, `getSessions`) defined in `redis.js` `[opencti-graphql/src/database/sessionStore-redis.js:4-67]()`.

Sources: `[opencti-graphql/src/database/sessionStore-redis.js:11-103]()`

---

## Memory Session Store Implementation

The `SessionStoreMemory` class in `sessionStore-memory.js` provides an in-memory fallback store using `lru-cache` when Redis is not shared `[opencti-graphql/src/database/sessionStore-memory.js:1-150]()`.

```mermaid
classDiagram
    class Store {
        <<express-session>>
    }

    class SessionStoreMemory {
        -options: Object
        -serializer: JSON
        -store: LRUCache
        -_checkInterval: NodeJS.Timeout
        +get(sid, fn)
        +set(sid, sess, fn)
        +touch(sid, sess, fn)
        +destroy(sid, fn)
        +ids(fn)
        +all(fn)
        +clear(fn)
        +length(fn)
        +startInterval()
        +stopInterval()
        +prune()
    }

    Store <|-- SessionStoreMemory
    SessionStoreMemory --> LRUCache : manages session entries
```

### Characteristics

- **LRU Cache Backing:** Stores stringified JSON session payloads in an `LRUCache` instance with configurable max entries and TTL `[opencti-graphql/src/database/sessionStore-memory.js:25-40]()`.
- **Periodic Pruning:** Runs an interval timer governed by `checkPeriod` (default 1 hour) to proactively prune expired session entries `[opencti-graphql/src/database/sessionStore-memory.js:21-23, 129-139]()`.

Sources: `[opencti-graphql/src/database/sessionStore-memory.js:25-150]()`

---

## Cookie Management

Session cookies are configured within the Express middleware initialization in `session.js` `[opencti-graphql/src/database/session.js:43-57]()`:

| Attribute  | Configuration Source / Behavior                                              |
|------------|------------------------------------------------------------------------------|
| Name       | Fixed as `opencti_session` via constant `OPENCTI_SESSION` `[opencti-graphql/src/database/session.js:44]()` |
| Secure     | Controlled by `app:https_cert:cookie_secure`, defaulting to `false` `[opencti-graphql/src/database/session.js:53]()` |
| SameSite   | Controlled by `app:https_cert:cookie_samesite`, defaulting to `'lax'` `[opencti-graphql/src/database/session.js:54]()` |
| Expiration | Set to `app:session_timeout` unless `app:session_cookie` is true (browser session cookie) `[opencti-graphql/src/database/session.js:32-33, 51-52]()` |

Cookies are signed using a secret derived dynamically from the platform encryption key via `getPlatformCrypto().deriveSecret(['session', 'signature'], 1)` `[opencti-graphql/src/database/session.js:14-17, 46]()`.

Sources: `[opencti-graphql/src/database/session.js:14-57]()`

---

## Frontend Session Timeout (`TimeoutLock`)

The frontend component `TimeoutLock` (`TimeoutLock.tsx`) manages idle timeouts and screen locking on the React client side `[opencti-front/src/private/components/TimeoutLock.tsx:1-193]()`.

```mermaid
sequenceDiagram
    participant User
    participant TimeoutLock as "TimeoutLock.tsx"
    participant LocalStorage as "localStorage (lockoutTracker)"
    participant Backend as "GraphQL Backend"

    User->>TimeoutLock: Click event / user interaction
    TimeoutLock->>LocalStorage: Reset idle timer offset
    TimeoutLock->>TimeoutLock: Decrement idleCount via timeoutReducer
    
    Note over TimeoutLock: When idleCount reaches 0
    TimeoutLock->>TimeoutLock: setDialogOpen(true) (locks screen blur)
    
    User->>TimeoutLock: Click "Continue"
    TimeoutLock->>Backend: fetchQuery(TimeoutLockRefreshQuery)
    Backend-->>TimeoutLock: Session renewed
    TimeoutLock->>LocalStorage: Reset lockoutTracker
    TimeoutLock->>TimeoutLock: setDialogOpen(false)
```

### Key Behaviors

- **Idle Tracking & Sync:** Tracks idle status using `localStorage` item `"lockoutTracker"` to synchronize timeout states across multiple browser tabs `[opencti-front/src/private/components/TimeoutLock.tsx:51-61]()`.
- **Screen Lock Dialog:** When timeouts expire, renders a blocking modal dialog that blurs the application view until the user either clicks "Continue" (which refreshes session state via `TimeoutLockRefreshQuery`) or logs out via `/logout` `[opencti-front/src/private/components/TimeoutLock.tsx:127-163]()`.

Sources: `[opencti-front/src/private/components/TimeoutLock.tsx:1-193]`, `[opencti-front/src/private/Index.tsx:113]`

---

# Summary

OpenCTI’s session management system combines robust backend storage (`RedisStore` or `SessionStoreMemory`), flexible cookie configuration with crypto-derived secrets, comprehensive administrative session control APIs (`findSessions`, `killUserSessions`), and an interactive frontend idle timeout locking component (`TimeoutLock`).

---

# Page: Enterprise Edition and Licensing

# Enterprise Edition and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/docs/administration/assets/audit.png](docs/docs/administration/assets/audit.png)
- [docs/docs/administration/assets/enterprise-activate.png](docs/docs/administration/assets/enterprise-activate.png)
- [docs/docs/administration/assets/enterprise-eula.png](docs/docs/administration/assets/enterprise-eula.png)
- [docs/docs/administration/audit/configuration.md](docs/docs/administration/audit/configuration.md)
- [docs/docs/administration/audit/events.md](docs/docs/administration/audit/events.md)
- [docs/docs/administration/audit/overview.md](docs/docs/administration/audit/overview.md)
- [docs/docs/administration/audit/triggers.md](docs/docs/administration/audit/triggers.md)
- [docs/docs/administration/decay-rules.md](docs/docs/administration/decay-rules.md)
- [docs/docs/administration/enterprise.md](docs/docs/administration/enterprise.md)
- [docs/docs/administration/file-indexing.md](docs/docs/administration/file-indexing.md)
- [docs/docs/usage/indicators-lifecycle.md](docs/docs/usage/indicators-lifecycle.md)
- [opencti-platform/opencti-front/src/private/Root.tsx](opencti-platform/opencti-front/src/private/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.test.tsx](opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.test.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx](opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.test.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.test.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.test.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.test.tsx)
- [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.test.tsx](opencti-platform/opencti-front/src/utils/ai/ResponseDialog.test.tsx)
- [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx](opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx)
- [opencti-platform/opencti-front/src/utils/ai/containerReport.test.ts](opencti-platform/opencti-front/src/utils/ai/containerReport.test.ts)
- [opencti-platform/opencti-front/src/utils/ai/containerReport.ts](opencti-platform/opencti-front/src/utils/ai/containerReport.ts)
- [opencti-platform/opencti-graphql/src/domain/settings.js](opencti-platform/opencti-graphql/src/domain/settings.js)
- [opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one-client.ts](opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one-client.ts)
- [opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts](opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts)
- [opencti-platform/opencti-graphql/src/resolvers/settings.js](opencti-platform/opencti-graphql/src/resolvers/settings.js)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/xtm/xtm-one-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/xtm/xtm-one-test.ts)

</details>



This page documents the OpenCTI Enterprise Edition (EE) license model, backend license verification and XTM license proof handling (`licensing.ts` and `xtm-one.ts`), XTM One registration workflows, frontend Relay integration via `Root.tsx`, and the catalog of EE-only features.

---

## 1. OpenCTI Enterprise Edition License Model and Activation

OpenCTI follows an open core architectural model. The codebase resides in a single repository where core components are licensed under the Apache License, Version 2.0, while Enterprise Edition features are governed by the proprietary OpenCTI Enterprise Edition License `[docs/docs/administration/enterprise.md:7-10]()`.

Features specific to the Enterprise Edition remain dormant or throw capability errors unless a valid license key or an XTM One sub-license is detected by the backend settings domain `[opencti-platform/opencti-graphql/src/domain/settings.js:129-136]()`.

### Activation Channels

1. **Direct License Insertion:** Administrators can submit an Enterprise license PEM via the UI settings, which is processed by the backend mutation resolver `setupEnterpriseLicense` `[opencti-platform/opencti-graphql/src/resolvers/settings.js:98]()`.
2. **XTM One Sublicensing:** When registered against an XTM One platform, OpenCTI verifies Filigran-signed XTM license proofs during heartbeat cycles, allowing XTM One to dynamically sub-license Enterprise capabilities without requiring a local OpenCTI license key `[docs/docs/administration/enterprise.md:23-26]()`.

Sources: `docs/docs/administration/enterprise.md:7-32()`, `opencti-platform/opencti-graphql/src/resolvers/settings.js:98()`

---

## 2. License Verification Architecture (`licensing.ts` & `xtm-one.ts`)

The backend evaluates licensing state dynamically upon querying platform settings. The core function `getEnterpriseEditionInfo(settings)` extracts license metadata, expiration parameters, and validation flags `[opencti-platform/opencti-graphql/src/domain/settings.js:129]()`.

### License Verification Flow and Code Mapping

When `getSettings` runs in `opencti-platform/opencti-graphql/src/domain/settings.js`, it invokes `refreshXtmLicenseProof()` to load the active XTM license certificate from Redis cache/storage, validates it against platform constraints, and computes the active Enterprise Edition parameters `[opencti-platform/opencti-graphql/src/domain/settings.js:127-136]()`.

```mermaid
graph TD
  A["Client Request getSettings"] --> B["getSettings (opencti-platform/opencti-graphql/src/domain/settings.js)"]
  B --> C["refreshXtmLicenseProof (xtm-one.ts)"]
  C --> D["verifyXtmLicenseProof (xtm-one-license.ts)"]
  D --> E["getEnterpriseEditionInfo (licensing.ts)"]
  E --> F["Settings GraphQL Type (resolvers/settings.js)"]
```
Sources: `opencti-platform/opencti-graphql/src/domain/settings.js:121-136()`, `opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts:43-51()`

---

## 3. XTM Hub and XTM One Registration Client

The platform interacts with external management infrastructure via managers and client utilities. The XTM One registration module (`xtm-one.ts`) manages periodic heartbeats and synchronization of licensing tokens.

### Registration and Heartbeat Lifecycle

The `registerWithXtmOne` function executes on a scheduled ticker (every 5 minutes by default, defined by `XTM_ONE_SCHEDULE_TIME`) `[opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts:14-15]()`. It constructs platform metadata, includes active enterprise license PEMs, and invokes `xtmOneClient.register(...)` `[opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts:97-126]()`.

```mermaid
graph TD
  RM["xtmManager / Timer Tick"] --> RWO["registerWithXtmOne (xtm-one.ts)"]
  RWO --> GEP["getEnterpriseEditionActivePem (licensing.ts)"]
  RWO --> XOC["xtmOneClient.register (xtm-one-client.ts)"]
  XOC --> RES["redisSetXtmRegistrationResult (redis.ts)"]
  RES --> PXR["publishCacheResetEvent (redis.ts)"]
```
Sources: `opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts:14-126()`

---

## 4. Frontend Feature Gating and UI State (`Root.tsx`)

In the React frontend, the Relay root query fetches platform configuration and enterprise validation status via the `RootSettings` GraphQL fragment `[opencti-platform/opencti-front/src/private/Root.tsx:30-93]()`.

### Key Frontend Fields Retrieved
* `platform_enterprise_edition`: Contains `license_validated`, `license_expired`, `license_customer`, and `license_type` `[opencti-platform/opencti-front/src/private/Root.tsx:78-93]()`.
* `platform_modules`: Dynamic toggles for running background services and features `[opencti-platform/opencti-front/src/private/Root.tsx:70-75]()`.

Components such as `TextFieldAskAI.tsx`, `StixCoreObjectAskAI.tsx`, and `ResponseDialog.tsx` inspect these flags to gate advanced AI, playbook, or enterprise features or display upgrade tooltips (`EETooltip`) when an EE feature is accessed without an active license `[opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:99-121]()`.

Sources: `opencti-platform/opencti-front/src/private/Root.tsx:30-166()`, `opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:99-121()`

---

## 5. Enterprise Edition Exclusive Features

The Enterprise Edition license unlocks several domain subsystems across backend managers and frontend modules:

| Subsystem / Feature | Implementation / Domain Module | Description |
|---|---|---|
| **Activity Monitoring** | `opencti-graphql/src/listener/UserActionListener.ts` | Immutable audit trails tracking who performed operations and when `[docs/docs/administration/enterprise.md:37-38]()`. |
| **Playbook Automation** | `opencti-graphql/src/modules/playbook/` | Drag-and-drop automated data enrichment and transformation pipelines `[docs/docs/administration/enterprise.md:40-42]()`. |
| **Organizations Segregation** | `opencti-graphql/src/modules/organization/` | Multi-tenant organization isolation and scoping rules `[docs/docs/administration/enterprise.md:44-46]()`. |
| **Authorized Members** | Access control sub-schemas | Fine-grained read/edit permissions assigned directly to specific entities `[docs/docs/administration/enterprise.md:48-51]()`. |
| **Full Text Indexing** | Elasticsearch attachment ingest pipelines | Deep indexing of document attachments and unstructured file contents `[docs/docs/administration/enterprise.md:56-58]()`. |
| **AI Insights & NLQ** | `opencti-graphql/src/http/httpChatbotProxy.ts` | Natural Language Query translation and automated threat forecasting summaries `[docs/docs/administration/enterprise.md:60-70]()`. |
| **Fintel & Dissemination** | `opencti-graphql/src/modules/` | Templated Finished Intelligence report generation and email dissemination lists `[docs/docs/administration/enterprise.md:72-78]()`. |
| **SSO Definitions** | `opencti-graphql/src/modules/authenticationProvider/` | UI-driven configuration of SAML, OIDC, LDAP, and X.509 cert authentication providers `[docs/docs/administration/enterprise.md:88-90]()`. |

Sources: `docs/docs/administration/enterprise.md:34-91()`

---

# Page: Real-time Systems and Notifications

# Real-time Systems and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of OpenCTI's real-time systems architecture, focusing on event streaming, notification delivery, and platform synchronization. Real-time capabilities are driven by Redis Streams acting as an asynchronous event bus [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), which powers Server-Sent Events (SSE) for clients [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), automated notifications [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), and instance-to-instance synchronization [opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]().

As a parent page, this section introduces the core concepts and links to detailed child pages:
- For details on SSE streaming, client connection management, and filtering, see [Server-Sent Events (SSE) Streaming](#6.1).
- For details on triggers, notification buffering, and multi-channel publishing, see [Notification and Publishing System](#6.2).
- For details on cross-instance synchronization, see [Platform Synchronization](#6.3).

Sources: 
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## High-Level System Overview

OpenCTI decouples data mutations from real-time consumers by publishing events to Redis Streams. Background managers and HTTP streaming layers consume these streams independently.

```mermaid
graph TB
    subgraph "Event Bus"
        REDIS["Redis Streams<br/>(redis.ts)"]
    end
    
    subgraph "Subsystems"
        SSE["SSE Streaming<br/>(sseMiddleware.js)"]
        NOTIF["Notification System<br/>(notificationManager.ts & publisherManager.ts)"]
        SYNC["Platform Synchronization<br/>(syncManager.js)"]
    end
    
    REDIS --> SSE
    REDIS --> NOTIF
    REDIS --> SYNC
```

Sources: 
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](), 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149](), 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## 6.1 Server-Sent Events (SSE) Streaming

The SSE subsystem handles live data delivery to web and API clients over HTTP connections. It integrates with Redis Streams to stream knowledge changes in real time. 

Key aspects covered in the child page include:
- **Middleware and Authentication:** Managing authenticated sessions via `authenticate` in `sseMiddleware.js`.
- **Stream Filtering & Collections:** Supporting both the default live stream and custom filtered `StreamCollection` entities.
- **Permission-Based Visibility:** Ensuring users only receive events for entities they are authorized to access.
- **Dependency Resolution:** Resolving missing reference objects dynamically before dispatching events.

For complete details, see [Server-Sent Events (SSE) Streaming](#6.1).

Sources: 
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151]()

---

## 6.2 Notification and Publishing System

The notification framework evaluates platform stream events against user-defined triggers, supports live or digest delivery modes, and dispatches alerts across multiple channels (UI, email, and webhooks).

Key aspects covered in the child page include:
- **Trigger Matching:** Evaluating events via `notificationManager.ts` using filter groups and scoping rules.
- **Buffering & Aggregation:** Managing digest periods and size caps for batched notifications.
- **Multi-Channel Delivery:** Rendering templates and delivering alerts via `publisherManager.ts` and SMTP/webhook integrations.
- **Activity Auditing:** Listening to security and user actions for enterprise auditing.

For complete details, see [Notification and Publishing System](#6.2).

Sources: 
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](), 
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149]()

---

## 6.3 Platform Synchronization

Platform synchronization allows independent OpenCTI instances to mirror data by connecting to remote SSE streams. 

Key aspects covered in the child page include:
- **SSE Client Implementation:** Consuming remote streams inside `syncManager.js` using `eventsource-parser`.
- **Event Transformation & Enrichment:** Handling payload encoding, dropping oversized attachments gracefully, and fetching remote storage files.
- **State Management:** Tracking synchronization offsets and managing configuration via the Sync UI.

For complete details, see [Platform Synchronization](#6.3).

Sources: 
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108]()

---

## Diagram: System Names to Code Entities

```mermaid
graph LR
  subgraph "Real-time & Sync Code Entities"
    SSE["SSE Middleware<br/>opencti-graphql/src/graphql/sseMiddleware.js"]
    NOTIF_MGR["Notification Manager<br/>opencti-graphql/src/manager/notificationManager.ts"]
    PUB_MGR["Publisher Manager<br/>opencti-graphql/src/manager/publisherManager.ts"]
    SYNC_MGR["Sync Manager<br/>opencti-graphql/src/manager/syncManager.js"]
    REDIS_BUS["Redis Client Bus<br/>opencti-graphql/src/database/redis.ts"]
  end

  REDIS_BUS --> SSE
  REDIS_BUS --> NOTIF_MGR
  NOTIF_MGR --> PUB_MGR
  REDIS_BUS --> SYNC_MGR
```

Sources:
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-151](),
[opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-140](),
[opencti-platform/opencti-graphql/src/manager/publisherManager.ts:1-149](),
[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-108](),
[opencti-platform/opencti-graphql/src/database/redis.ts:1-148]()

---

# Page: Server-Sent Events (SSE) Streaming

# Server-Sent Events (SSE) Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts](opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts)
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js](opencti-platform/opencti-graphql/src/http/httpTaxii.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts)
- [opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts](opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

This document details OpenCTI's Server-Sent Events (SSE) streaming implementation located in `opencti-graphql/src/graphql/sseMiddleware.js` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-931](). The SSE infrastructure provides real-time, event-driven data streaming from internal Redis Streams to authenticated HTTP clients. It implements multi-tenant visibility controls, collection-based stream filtering, recursive dependency resolution (`resolveMissingReferences`), catch-up/recovery parsing, and active connection tracking (`userStreamConnections`, `broadcastClients`).

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-931](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-148]()

---

## Architecture Overview

The SSE subsystem bridges the platform's core data mutation middleware with external consumers. Mutations publish events to Redis Streams, which are then consumed by `createStreamProcessor` instances in `sseMiddleware.js`. These events pass through security checks, filter evaluations, and dependency resolution before being formatted and broadcasted to connected clients.

### SSE Streaming System Components and Code Entities

```mermaid
graph TB
    subgraph "opencti-graphql/src/database"
        MIDDLEWARE["DB Middleware<br/>storeCreateEvent / storeUpdateEvent"]
        REDIS_STREAM["Redis Stream Bus<br/>createStreamProcessor()"]
    end

    subgraph "opencti-graphql/src/graphql/sseMiddleware.js"
        AUTH_GENERIC["authenticate()<br/>Generic Stream Middleware"]
        AUTH_PUBLIC["authenticateForPublic()<br/>Collection Stream Middleware"]
        HANDLER_GENERIC["genericStreamHandler()<br/>Admin Live Stream"]
        HANDLER_LIVE["liveStreamHandler()<br/>Collection Stream Filtered"]
        CHANNEL["createSseChannel()<br/>Channel Lifecycle & Heartbeat"]
        BROADCAST["broadcastClients<br/>userStreamConnections()"]
    end

    subgraph "Security & Filtering"
        ACCESS["computeUserAndCollection()<br/>utils/access.ts"]
        FILTER["isStixMatchFilterGroup()<br/>filtering-stix.ts"]
    end

    subgraph "Dependency Resolution"
        DEP_RES["resolveMissingReferences()<br/>sseMiddleware.js"]
        DEP_PUB["resolveAndPublishDependencies()<br/>sseMiddleware.js"]
    end

    subgraph "Connected Consumers"
        WEB["Web Browsers<br/>EventSource API"]
        SYNC["syncManager.js<br/>Platform Synchronization"]
    end

    MIDDLEWARE -->|"Push Event"| REDIS_STREAM
    REDIS_STREAM -->|"Stream Read"| AUTH_GENERIC
    REDIS_STREAM -->|"Stream Read"| AUTH_PUBLIC
    
    AUTH_GENERIC --> HANDLER_GENERIC
    AUTH_PUBLIC --> HANDLER_LIVE

    HANDLER_GENERIC --> ACCESS
    HANDLER_LIVE --> ACCESS

    ACCESS --> FILTER
    FILTER --> DEP_RES
    DEP_RES --> DEP_PUB
    DEP_PUB --> CHANNEL
    
    CHANNEL --> BROADCAST
    BROADCAST --> WEB
    BROADCAST --> SYNC
```

- Data modifications route through database utility handlers which write into Redis Streams.
- `sseMiddleware.js` exposes Express routes mapped to `genericStreamHandler` and `liveStreamHandler`.
- `computeUserAndCollection` [opencti-platform/opencti-graphql/src/utils/access.ts:1-120]() verifies user permissions, capabilities, and marking definitions against stream collections.
- `resolveMissingReferences` recursively loads missing entity graphs prior to dispatch.

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:1-931](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), [opencti-platform/opencti-graphql/src/utils/access.ts:1-120]()

---

## Stream Types and Endpoints

OpenCTI exposes two main SSE stream categories via its GraphQL/Express server:

| Stream Category | Endpoint Path | Authentication Middleware | Required Capability / Permission | Filtering Engine | Primary Use Case |
|---|---|---|---|---|---|
| **Generic Live Stream** | `/stream` | `authenticate` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-150]() | `BYPASS` | None (Platform-wide) | Administrative monitoring, system tools |
| **Stream Collections** | `/stream/:collectionId` | `authenticateForPublic` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:160-210]() | `TAXIIAPI` or public flag (`stream_public`) | Stix Filter Group (`ENTITY_TYPE_STREAM_COLLECTION`) | Tailored intelligence sharing, third-party sync |

### Generic Stream Routing and Execution

- Registered at `/stream`, the generic live stream delivers all platform events for users possessing the `BYPASS` capability.
- Each event is evaluated against per-entity access controls (`isUserCanAccessStixElement`) [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:31-38]().

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-210](), [opencti-platform/opencti-graphql/src/utils/access.ts:40-65]()

---

## Authentication and Authorization Flow

### Authentication Middleware Architecture

Authentication for stream requests is handled by dedicated Express middleware functions:

- **`authenticate`**: Defined in [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-150](), this validates session tokens via `createAuthenticatedContext` [opencti-platform/opencti-graphql/src/http/httpAuthenticatedContext.ts:1-50](), checks OTP validation status (`checkOTPValidationStatus`), and attaches user credentials and capabilities to `req.context`.
- **`authenticateForPublic`**: Defined in [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:160-210](), this handles collection streams. If a collection is configured as public (`stream_public: true`), it resolves a public user context; otherwise, it enforces standard token authentication.

### Authorization Flow with Code Entities

```mermaid
graph TD
    REQ["HTTP GET Request<br/>/stream or /stream/:collectionId"]
    AUTH_CALL["createAuthenticatedContext()<br/>httpAuthenticatedContext.ts"]
    OTP_CHECK["checkOTPValidationStatus()<br/>sseMiddleware.js"]
    COLLECTION_LOAD["findById()<br/>streamCollection-domain.ts"]
    PUBLIC_CHECK{"collection.stream_public === true?"}
    RESTRICT_CHECK{"User in restricted_members?<br/>or has BYPASS?"}
    MARKING_CHECK{"User allowed_marking covers entity?"}
    ALLOW["Proceed to streamHandler"]
    REJECT["sendErrorStatus(req, res, 401)<br/>sseMiddleware.js"]

    REQ --> AUTH_CALL
    AUTH_CALL --> OTP_CHECK
    OTP_CHECK -->|Invalid OTP| REJECT
    OTP_CHECK -->|Valid| COLLECTION_LOAD
    COLLECTION_LOAD -->|For /stream| ALLOW
    COLLECTION_LOAD -->|For /stream/:id| PUBLIC_CHECK
    PUBLIC_CHECK -->|Yes| ALLOW
    PUBLIC_CHECK -->|No| RESTRICT_CHECK
    RESTRICT_CHECK -->|No| REJECT
    RESTRICT_CHECK -->|Yes| MARKING_CHECK
    MARKING_CHECK -->|No| REJECT
    MARKING_CHECK -->|Yes| ALLOW
```

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:120-210](), [opencti-platform/opencti-graphql/src/utils/access.ts:28-40]()

---

## Event Processing Pipeline

### Pipeline Flow and Filter Evaluation

Events read from Redis Streams are processed through a series of validation, filtering, and resolution stages before delivery:

- **Version & Scope Filters**: Events below `EVENT_CURRENT_VERSION` [opencti-platform/opencti-graphql/src/database/stream/stream-utils.ts:1-50](), or those with internal scopes, are discarded.
- **Filter Evaluation**: `isStixMatchFilterGroup` evaluates current and previous object states (via `fast-json-patch` reverse patches).
- **Dependency Resolution**: Missing relationships and embedded references are loaded and pushed via `resolveAndPublishDependencies`.

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:575-661](), [opencti-platform/opencti-graphql/src/database/utils.ts:1-40]()

---

## Dependency Resolution

### Recursive Reference Resolution

To ensure clients receive complete data graphs, `resolveMissingReferences` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:204-232]() recursively traverses embedded STIX object references (`stixRefsExtractor`).

- **LRU Cache Integration**: Utilizes an `LRUCache` instance to prevent redundant database lookups for already-resolved entities.
- **Batch Loading**: Calls `storeLoadByIdsWithRefs` to fetch missing entity graphs in batches.

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:204-250](), [opencti-platform/opencti-graphql/src/database/middleware.ts:1-50]()

---

## Stream Recovery and Catch-up

### Recovery Parameters and Handling

Clients can resume streams or catch up on missed events using query parameters:
- `from`: Start timestamp or Redis Stream event ID.
- `recover`: Upper bound for historical replay before transitioning to live real-time streaming.
- `no-dependencies`: Boolean flag to disable dependency resolution during historical catch-up phases.

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:504-540]()

---

## Connection Management

### Channel Lifecycle and Heartbeats

`createSseChannel` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:251-317]() manages persistent HTTP connections:
- Sets standard SSE headers (`Content-Type: text/event-stream`, `Cache-Control: no-cache`).
- Registers client handles in the process-level `broadcastClients` map [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:68-98]().
- Dispatches periodic heartbeat events (`HEARTBEAT_PERIOD`, default `5000ms`) to prevent proxy timeouts.
- Tracks active user connections via `userStreamConnections(userId)` and supports forced termination via `closeUserStreamConnections(userId)`.

**Sources:** [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:68-317]()

---

## Integration with Platform Components

### Event Bus and Manager Consumers

The SSE streaming system shares the Redis event bus with other core platform managers:
- **History Manager** (`historyManager.ts`) [opencti-platform/opencti-graphql/src/manager/historyManager.ts:1-40](): Consumes stream events to generate audit trails and history records.
- **Notification Manager** (`notificationManager.ts`) [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-50](): Matches stream events against user notification triggers.
- **Synchronization Manager** (`syncManager.js`) [opencti-platform/opencti-graphql/src/manager/syncManager.js:1-35](): Consumes remote SSE streams for platform-to-platform replication.

**Sources:** [opencti-platform/opencti-graphql/src/database/redis.ts:110-148](), [opencti-platform/opencti-graphql/src/manager/historyManager.ts:1-40](), [opencti-platform/opencti-graphql/src/manager/notificationManager.ts:1-50](), [opencti-platform/opencti-graphql/src/manager/syncManager.js:1-35]()

---

# Page: Notification and Publishing System

# Notification and Publishing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/ItemHistory.tsx](opencti-platform/opencti-front/src/components/ItemHistory.tsx)
- [opencti-platform/opencti-front/src/components/list_cards/ListCardsContent.jsx](opencti-platform/opencti-front/src/components/list_cards/ListCardsContent.jsx)
- [opencti-platform/opencti-front/src/components/list_lines/ListLinesContent.jsx](opencti-platform/opencti-front/src/components/list_lines/ListLinesContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerCreation.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLine.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLine.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLiveCreation.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLiveCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerPopover.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggersLines.tsx](opencti-platform/opencti-front/src/private/components/profile/triggers/TriggersLines.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/activity/alerting/AlertingLine.tsx](opencti-platform/opencti-front/src/private/components/settings/activity/alerting/AlertingLine.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/common/Triggers.tsx](opencti-platform/opencti-front/src/private/components/settings/common/Triggers.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypesLines.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypesLines.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/UserHistory.tsx](opencti-platform/opencti-front/src/private/components/settings/users/UserHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryLine.tsx](opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryLine.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryLines.tsx](opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryLines.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryTab.tsx](opencti-platform/opencti-front/src/private/components/settings/users/UserHistoryTab.tsx)
- [opencti-platform/opencti-graphql/src/database/smtp.js](opencti-platform/opencti-graphql/src/database/smtp.js)
- [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts](opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql)
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts](opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/notification/notification-resolver.ts](opencti-platform/opencti-graphql/src/modules/notification/notification-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/notification/notification-types.ts](opencti-platform/opencti-graphql/src/modules/notification/notification-types.ts)
- [opencti-platform/opencti-graphql/src/modules/notification/notification.graphql](opencti-platform/opencti-graphql/src/modules/notification/notification.graphql)
- [opencti-platform/opencti-graphql/src/modules/notification/notification.ts](opencti-platform/opencti-graphql/src/modules/notification/notification.ts)
- [opencti-platform/opencti-graphql/src/utils/email.ts](opencti-platform/opencti-graphql/src/utils/email.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts)

</details>



## Purpose and Scope

The Notification and Publishing System is responsible for matching platform events against user-defined triggers and delivering notifications through multiple channels including UI alerts, emails, and webhooks. It supports both real-time (`live`) notifications as well as periodic (`digest`) notifications, managing buffering and filtering to optimize delivery. The system also includes an activity listener for Enterprise Edition (EE) audit logging.

This leaf page details the core implementation of notification triggers, event matching and buffering, multi-channel delivery via the notifier framework and publisher manager templates, and integration with the EE activity listener.

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:77-126]()
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLiveCreation.tsx:32-41]()

---

## Architecture Overview

The notification system is composed of:
- **Notification Manager**: Evaluates triggers against events (knowledge or activity) and generates notification events.
- **Publisher Manager**: Processes published notification events and delivers them to configured notifiers (UI, email, webhook).
- **Redis Streams**: Acts as the event bus decoupling event production from consumption.

### Notification System Data Flow

```mermaid
graph TB
  subgraph EventSources["Event Sources"]
    STIX_EVENTS["Knowledge Events<br/>REDIS_STIX_STREAM"]
    ACTIVITY_EVENTS["Activity Events<br/>REDIS_ACTIVITY_STREAM"]
    DIGEST_CRON["Digest Scheduler<br/>CRON"]
  end

  subgraph NotificationManager["notificationManager.ts"]
    TRIGGER_EVAL["Trigger Evaluation"]
    LIVE_MATCH["Live Trigger Match<br/>isStixMatchFilterGroup"]
    ACTIVITY_MATCH["Activity Trigger Match<br/>isActivityEventMatchFilterGroup"]
    DIGEST_GEN["Digest Generation"]
  end

  subgraph RedisNotificationStream["Redis Stream"]
    NOTIF_STREAM["Notification Stream<br/>opencti_stream.notification"]
  end

  subgraph Buffering["Buffering Layer"]
    BUFFER["Buffered Notifications<br/>liveNotificationBufferPerEntity"]
  end

  subgraph PublisherManager["publisherManager.ts"]
    STREAM_PROC["Stream Processor<br/>createStreamProcessor"]
    NOTIF_PROC["Notification Processor<br/>processNotificationData"]
  end

  subgraph DeliveryChannels["Delivery Channels"]
    UI["UI Notifications<br/>handleUINotification"]
    EMAIL["Email Notifications<br/>handleEmailNotification"]
    WEBHOOK["Webhook Notifications<br/>handleWebhookNotification"]
  end

  STIX_EVENTS --> TRIGGER_EVAL
  ACTIVITY_EVENTS --> TRIGGER_EVAL
  DIGEST_CRON --> DIGEST_GEN

  TRIGGER_EVAL --> LIVE_MATCH
  TRIGGER_EVAL --> ACTIVITY_MATCH
  TRIGGER_EVAL --> DIGEST_GEN

  LIVE_MATCH --> NOTIF_STREAM
  ACTIVITY_MATCH --> NOTIF_STREAM
  DIGEST_GEN --> NOTIF_STREAM

  NOTIF_STREAM --> BUFFER
  BUFFER --> STREAM_PROC
  NOTIF_STREAM -.Direct Mode.-> STREAM_PROC

  STREAM_PROC --> NOTIF_PROC
  NOTIF_PROC --> UI
  NOTIF_PROC --> EMAIL
  NOTIF_PROC --> WEBHOOK
```

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:1-54]()

---

## Trigger System

### Trigger Types and Configuration

OpenCTI supports distinct trigger types used to detect and notify about events:

| Trigger Type | Context Type | Timing | Description |
|--------------|--------------|--------|-------------|
| **live** | knowledge | Immediate | Detects real-time changes to knowledge entities (STIX objects). |
| **live** | activity | Immediate | Captures user activity events like logins, exports, etc. |
| **digest** | knowledge | Scheduled | Periodic batch notification aggregation for events matching filters. |

Triggers are stored as `ENTITY_TYPE_TRIGGER` entities and define specific parameters such as `event_types` (e.g., `create`, `update`, `delete`), `filters`, and associated `notifiers`.

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-types.ts:10-38]()
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:83-126]()

### Default Platform Triggers

OpenCTI manages default triggers that ensure essential system operations and ownership alerts are tracked. Triggers can be configured via GraphQL mutations like `triggerKnowledgeLiveAdd` defined in `TriggerLiveCreation.tsx` and edited via `TriggerEditionOverview.tsx`.

Sources:
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLiveCreation.tsx:32-41]()
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerEditionOverview.tsx:38-47]()

---

## Event Processing Pipeline

### Knowledge Event Flow

When data mutations occur, objects are converted to STIX 2.1 format and published to Redis streams. The notification manager evaluates each event against live knowledge triggers using `validateFilterGroupForStixMatch` and `isStixMatchFilterGroup`.

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:88-92]()

### Activity Event Flow (Enterprise Edition)

For Enterprise Edition audit and security logging, activity events are processed through activity triggers where filter groups are validated via `validateFilterGroupForActivityEventMatch`.

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:140-144]()

---

## Notification Channels and Notifier Framework

Notification delivery relies on configurable channels. Email delivery is managed via `smtp.js`, utilizing `sendMail()` and `smtpComputeFrom()` to dispatch messages over SMTP configured with basic auth or OAuth2 (`buildSmtpAuth`).

### Email Dispatch Data Flow

```mermaid
graph TB
  subgraph DomainLayer["disseminationList-domain.ts / auth-domain.ts"]
    SEND_DISSEMINATION["sendDisseminationEmail()"]
    ASK_OTP["askSendOtp()"]
  end

  subgraph SmtpModule["smtp.js"]
    COMPUTE_FROM["smtpComputeFrom()"]
    BUILD_AUTH["buildSmtpAuth()"]
    SEND_MAIL["sendMail()"]
  end

  subgraph ExternalTransport["Nodemailer & SMTP Server"]
    TRANSPORTER["nodemailer.createTransport()"]
    SMTP_SERVER["SMTP Server Endpoint"]
  end

  SEND_DISSEMINATION --> COMPUTE_FROM
  SEND_DISSEMINATION --> BUILD_AUTH
  SEND_DISSEMINATION --> SEND_MAIL
  ASK_OTP --> SEND_MAIL

  COMPUTE_FROM --> SEND_MAIL
  BUILD_AUTH --> SEND_MAIL
  SEND_MAIL --> TRANSPORTER
  TRANSPORTER --> SMTP_SERVER
```

Sources:
- [opencti-platform/opencti-graphql/src/database/smtp.js:96-132]()
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts:61-127]()
- [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts:68-84]()

---

## Buffering Strategy

To mitigate notification flooding during bursts of events, buffering aggregates notifications per entity before dispatching them through the publisher pipeline.

Sources:
- [opencti-platform/opencti-graphql/src/modules/notification/notification-domain.ts:1-25]()

---

## Natural Language to Code Entity Space Mapping

```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Concept"]
    NL_LIVE_TRIG["Live Trigger Creation UI"]
    NL_EDIT_TRIG["Trigger Edition & Patching"]
    NL_SMTP_DISPATCH["SMTP Email Dispatch"]
  end

  subgraph CodeSpace["Code Entity Space"]
    CE_CREATE["TriggerLiveCreation.tsx<br/>triggerKnowledgeLiveAdd"]
    CE_EDIT["TriggerEditionOverview.tsx<br/>triggerKnowledgeFieldPatch"]
    CE_SMTP["smtp.js<br/>sendMail() / buildSmtpAuth()"]
  end

  NL_LIVE_TRIG --> CE_CREATE
  NL_EDIT_TRIG --> CE_EDIT
  NL_SMTP_DISPATCH --> CE_SMTP
```

Sources:
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerLiveCreation.tsx:32-41]()
- [opencti-platform/opencti-front/src/private/components/profile/triggers/TriggerEditionOverview.tsx:38-47]()
- [opencti-platform/opencti-graphql/src/database/smtp.js:96-132]()

---

# Page: Platform Synchronization

# Platform Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/Breadcrumbs.tsx](opencti-platform/opencti-front/src/components/Breadcrumbs.tsx)
- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Sync.tsx](opencti-platform/opencti-front/src/private/components/data/Sync.tsx)
- [opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx](opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx](opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

This document describes the platform synchronization system enabling bidirectional data exchange between OpenCTI instances. Platform synchronization allows multiple OpenCTI deployments to share threat intelligence in real-time by consuming Server-Sent Events (SSE) streams from remote platforms and importing events into the local instance via the worker pool `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-35]()`.

For information about SSE streaming within a single platform instance, see [Server-Sent Events (SSE) Streaming](6.1). For notification delivery across platforms, see [Notification and Publishing System](6.2).

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-35]()`

---

## System Overview

Platform synchronization operates by having synchronizer instances connect to remote OpenCTI platforms' SSE event streams and ingest inbound event data. Events are parsed, transformed (including file embedding and ID mapping), and then pushed into the local worker queue for processing `[opencti-platform/opencti-graphql/src/manager/syncManager.js:36-110]()`.

```mermaid
graph TB
    subgraph "RemoteOpenCTIPlatform"
        REMOTE_SSE["SSE Stream Endpoint /stream/:id"]
        REMOTE_STORAGE["File Storage Endpoint /storage/get/*"]
    end

    subgraph "LocalPlatformSyncManager"
        SYNC_MANAGER["Sync Manager initSyncManager"]
        SYNC_INSTANCE["Sync Instance syncManagerInstance"]
        SSE_PARSER["SSE Parser createParser"]
        EVENT_STREAM["SSE Event Stream Generator streamEvents"]
    end

    subgraph "EventProcessingPipeline"
        DATA_PROCESSOR["Event Consumer / Transformer while loop"]
        FILE_FETCHER["File Fetch & Markdown Resolver transformDataWithReverseIdAndFilesData"]
        STATE_PERSIST["State Persistence saveCurrentState"]
        METRICS_COLLECTOR["Metrics Collector storeSyncConsumerMetrics"]
    end

    subgraph "WorkerSystem"
        RABBITMQ_QUEUE["RabbitMQ Sync Queue push_connector-id"]
        WORKER_POOL["Python Worker Pool Import Processors"]
    end

    subgraph "SyncConfigurationStorage"
        SYNC_DB["Elasticsearch ENTITY_TYPE_SYNC"]
    end

    REMOTE_SSE -->|"SSE chunked data stream"| EVENT_STREAM
    EVENT_STREAM -->|"chunked feed"| SSE_PARSER
    SSE_PARSER -->|"yield parsed events"| DATA_PROCESSOR
    DATA_PROCESSOR --> FILE_FETCHER
    FILE_FETCHER -->|"GET file content"| REMOTE_STORAGE
    DATA_PROCESSOR -->|"push transformed events"| RABBITMQ_QUEUE
    RABBITMQ_QUEUE --> WORKER_POOL

    SYNC_MANAGER -->|"periodic sync config check"| SYNC_DB
    SYNC_MANAGER -->|"start/stop sync instances"| SYNC_INSTANCE
    SYNC_INSTANCE --> EVENT_STREAM

    DATA_PROCESSOR -->|"update metrics"| METRICS_COLLECTOR
    STATE_PERSIST -->|"patch sync state"| SYNC_DB
```

*Diagram: Platform Synchronization Architecture*

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-310]()`

---

## Core Components

### Sync Manager

The Sync Manager (`initSyncManager`) is a scheduled background service responsible for managing lifecycle and coordination of all synchronizer instances `[opencti-platform/opencti-graphql/src/manager/syncManager.js:275-315]`. It periodically fetches the current synchronization configurations and starts/stops sync instances accordingly.

| Configuration            | Default           | Description                                          |
|-------------------------|-------------------|------------------------------------------------------|
| `SYNC_MANAGER_KEY`       | `sync_manager_lock` | Redis lock key used for distributed locking `[opencti-platform/opencti-graphql/src/manager/syncManager.js:33-34]()` |
| `SCHEDULE_TIME`          | 10000 ms (10 sec) | Interval for scanning sync configurations and updating sync instances `[opencti-platform/opencti-graphql/src/manager/syncManager.js:34]()` |

**Responsibilities**:
- Fetch synchronization configurations from Elasticsearch for `ENTITY_TYPE_SYNC` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:280-290]()`.
- Start active synchronizers by instantiating `syncManagerInstance` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:290-305]()`.
- Stop synchronizers for disabled or deleted configs `[opencti-platform/opencti-graphql/src/manager/syncManager.js:300-312]()`.
- Ensure only one instance of sync manager is active via Redis distributed locking `[opencti-platform/opencti-graphql/src/manager/syncManager.js:275-285]()`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:275-315]()`

### Sync Instance

Each synchronization configuration results in a `syncManagerInstance` specialized handler managing the connection to a remote stream `[opencti-platform/opencti-graphql/src/manager/syncManager.js:102-273]()`.

```mermaid
graph TB
    subgraph "SyncInstanceModule"
        START["start(context)"]
        LOOP["Reconnection Loop while(running)"]
        STREAM_GEN["streamEvents(sseUri) generator"]
        EVENT_PROCESS["Event Processing & Transformation while(running)"]
        STOP["stop()"]
    end

    START --> LOOP
    LOOP --> STREAM_GEN
    STREAM_GEN --> EVENT_PROCESS
    EVENT_PROCESS --> LOOP
    STOP -->|"abortController.abort()"| STREAM_GEN
```

*Diagram: Sync Instance Execution Flow*

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:102-273]()`

---

## Synchronization Lifecycle

### Initialization and Connection

For each synchronizer:
1. The last known event date/state is retrieved from the synchronization configuration `[opencti-platform/opencti-graphql/src/manager/syncManager.js:115-125]()`.
2. The remote SSE URI is constructed with this position for incremental updates via `createSyncHttpUri` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:19-25]()`.
3. `streamEvents` opens an HTTP connection via `getHttpClient` to the remote SSE stream endpoint passing necessary headers (e.g., Bearer token) `[opencti-platform/opencti-graphql/src/manager/syncManager.js:180-200]()`.
4. SSL verification can be enabled or disabled using the synchronizer configuration (`ssl_verify`) `[opencti-platform/opencti-graphql/src/manager/syncManager.js:190-205]()`.
5. An `AbortController` instance manages stream termination on stop requests `[opencti-platform/opencti-graphql/src/manager/syncManager.js:110-120]()`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:115-214]()`

### Event Processing Loop

Once connected, the instance:
- Iterates asynchronously over events yielded by the SSE parser `[opencti-platform/opencti-graphql/src/manager/syncManager.js:211-230]`.
- Handles special control event types (`connected`, `heartbeat`, `metrics`) `[opencti-platform/opencti-graphql/src/manager/syncManager.js:231-250]`.
- For data payload event types (`create`, `update`, `delete`, `merge`):
  - Applies transformation to reload embedded files and reverse ID patching `[opencti-platform/opencti-graphql/src/manager/syncManager.js:129-171]()`.
  - Publishes enriched events to the local worker queue `[opencti-platform/opencti-graphql/src/manager/syncManager.js:255-259]()`.
  - Saves current synchronization state periodically `[opencti-platform/opencti-graphql/src/manager/syncManager.js:176-188]()`.
  - Updates metrics for monitoring `[opencti-platform/opencti-graphql/src/manager/syncManager.js:231-241]()`.
- On connection error or termination, the loop retries establishing connection after a delay `[opencti-platform/opencti-graphql/src/manager/syncManager.js:209-214]()`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:176-270]()`

---

## Event Processing Pipeline

### SSE Event Stream Generator (`streamEvents`)

- Uses Node fetch API to open an HTTP request stream `[opencti-platform/opencti-graphql/src/manager/syncManager.js:180-200]()`.
- Reads raw chunks and feeds them into `eventsource-parser` created by `createParser` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:22-25]()`.
- Emits parsed SSE events (`connected`, `heartbeat`, `metrics`, `create/update/delete/merge`) `[opencti-platform/opencti-graphql/src/manager/syncManager.js:211-270]()`.
- Incorporates robust error handling and aborts on stop requests `[opencti-platform/opencti-graphql/src/manager/syncManager.js:215-230]`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:180-230]()`

### Data Transformation and File Embedding

Upon event arrival:
- Detects if the event data ID was swapped via `reverse_patch` and corrects the ID accordingly `[opencti-platform/opencti-graphql/src/manager/syncManager.js:129-150]()`.
- Extracts any files listed in `extensions[STIX_EXT_OCTI].files` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:49-67]()`.
- Performs HTTP GET requests to the remote platform to fetch and embed file contents as base64 strings into event data `[opencti-platform/opencti-graphql/src/manager/syncManager.js:150-175]()`.
- Resolves markdown fields with embedded images to local storage paths by rewriting image URLs `[opencti-platform/opencti-graphql/src/manager/syncManager.js:110-140]()`.
- Ensures the event JSON is appropriately transformed before worker ingestion `[opencti-platform/opencti-graphql/src/manager/syncManager.js:70-108]()`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:49-175]()`

### Worker Queue Integration

Transformed events are sent to the local worker queue for import:
- The function `pushBundleToWorker` publishes to RabbitMQ queue `push_connector-id` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:16]()`.
- The pushed message includes the encoded event data and metadata (`event_id`, `synchronized`) `[opencti-platform/opencti-graphql/src/manager/syncManager.js:71-108]()`.
- The `applicant_id` attribute is set to the configured user or defaults to system user `[opencti-platform/opencti-graphql/src/manager/syncManager.js:5-17]`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:16-17]`, `[opencti-platform/opencti-graphql/src/manager/syncManager.js:71-108]()`

---

## State Management

### State Persistence (`saveCurrentState`)

- Saves the latest `lastEventDate` to the Elasticsearch synchronization config document `[opencti-platform/opencti-graphql/src/manager/syncManager.js:176-188]()`.
- Uses `patchSync` to update `current_state_date` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:8]()`.
- Only persists state if the time has changed and at least 15 seconds have passed since last save to reduce overhead `[opencti-platform/opencti-graphql/src/manager/syncManager.js:176-188]()`.

### Reconnection Semantics

- The sync instance function `start` maintains a reconnection loop `[opencti-platform/opencti-graphql/src/manager/syncManager.js:102-135]()`.
- On any error or stream abort, the loop restarts, constructing a new SSE URI with the latest known event date `[opencti-platform/opencti-graphql/src/manager/syncManager.js:209-214]()`.
- This guarantees lossless event consumption with automatic retry and back-off.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:176-214]()`

---

## Sync Configuration UI and Metrics

The OpenCTI frontend has configuration forms and dashboards enabling users to manage sync definitions and monitor synchronization health metrics.

- Synchronization configurations are persisted as Elasticsearch documents of `ENTITY_TYPE_SYNC` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:7]()`.
- For each sync, the UI displays status, last event processed, and synchronization health `[opencti-platform/opencti-graphql/src/resolvers/connector.js:97-104]()`.
- Sync consumer metrics are tracked and stored by `storeSyncConsumerMetrics` from metrics events sent through the remote platform stream `[opencti-platform/opencti-graphql/src/manager/syncManager.js:21]()`.
- When a synchronizer is stopped, ephemeral metrics data is cleared by `clearSyncConsumerMetrics` `[opencti-platform/opencti-graphql/src/manager/syncManager.js:21]()`.

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:21]`, `[opencti-platform/opencti-graphql/src/resolvers/connector.js:97-104]()`

---

## Natural Language to Code Entity Association Diagrams

```mermaid
flowchart TB
    NL_SyncManager["Natural Language: Sync Manager Scheduler"]
    Code_SyncManager["Code Entity: initSyncManager in syncManager.js"]

    NL_SyncInstance["Natural Language: Individual Synchronizer Instance"]
    Code_SyncInstance["Code Entity: syncManagerInstance in syncManager.js"]

    NL_SSEParser["Natural Language: SSE Parsing & Event Generation"]
    Code_SSEParser["Code Entity: createParser from eventsource-parser"]

    NL_EventTransformer["Natural Language: Event Transformer with File Embedding"]
    Code_EventTransformer["Code Entity: transformDataWithReverseIdAndFilesData in syncManager.js"]

    NL_SyncManager --> Code_SyncManager
    NL_SyncInstance --> Code_SyncInstance
    NL_SSEParser --> Code_SSEParser
    NL_EventTransformer --> Code_EventTransformer
```

*Diagram: Component Mapping 1*

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-310]()`

```mermaid
flowchart TB
    NL_WorkerIntegration["Natural Language: Enqueue for Worker Processing"]
    Code_WorkerIntegration["Code Entity: pushBundleToWorker in rabbitmq.ts"]

    NL_StateManagement["Natural Language: Sync State Persistence"]
    Code_StateManagement["Code Entity: saveCurrentState in syncManager.js"]

    NL_SyncConfigUI["Natural Language: Sync Config UI and Monitoring"]
    Code_SyncConfigUI["Code Entity: Sync.tsx and synchronizer resolvers in connector.js"]

    NL_Metrics["Natural Language: Consumer Metrics Storage"]
    Code_Metrics["Code Entity: storeSyncConsumerMetrics in syncConsumerMetrics.ts"]

    NL_WorkerIntegration --> Code_WorkerIntegration
    NL_StateManagement --> Code_StateManagement
    NL_SyncConfigUI --> Code_SyncConfigUI
    NL_Metrics --> Code_Metrics
```

*Diagram: Component Mapping 2*

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-310]`, `[opencti-platform/opencti-graphql/src/resolvers/connector.js:97-153]()`

---

## Additional Technical Details

| Aspect                        | Description & Implementation Detail                                                              | Reference File & Lines                   |
|-------------------------------|-------------------------------------------------------------------------------------------------|------------------------------------------|
| SSE Authentication             | Token-based Bearer auth is injected into HTTP headers for sync stream connection.                | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:180-200]()` |
| Restart Strategy               | Manual disconnect triggers reconnection with last saved eventDate to avoid event loss.           | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:209-214]()` |
| Event Types Handled            | `create`, `update`, `delete`, `merge` plus meta-events `connected`, `heartbeat`, `metrics`.      | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:211-270]()` |
| File Fetching & Embedding      | Reserved file MIME types checked before embedding base64 content fetched from `/storage/get/*`. | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:129-175]()` |
| Markdown Image Rewriting       | Markdown image URLs are rewritten for local storage access during sync.                           | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:110-140]()` |
| Event Queue Format             | RabbitMQ messages contain serialized base64 JSON with event data and sync metadata.              | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:71-108]()`  |
| Sync Consumer Metrics Storage  | Metrics pushed upstream for monitoring latency and consumer health.                               | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:21]()`      |
| Redis Distributed Locking      | Sync manager uses Redis locks to avoid multi-instances running concurrently.                      | `[opencti-platform/opencti-graphql/src/manager/syncManager.js:33-34]()`   |

Sources: `[opencti-platform/opencti-graphql/src/manager/syncManager.js:1-310]()`

---

# Page: Background Processing and Automation

# Background Processing and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



This page provides an overview of OpenCTI's background processing and automation infrastructure, which enables asynchronous execution of long-running operations, event-driven workflows, and automated rule-based inferences. The platform coordinates these operations across GraphQL API nodes, Redis locks [opencti-platform/opencti-graphql/src/database/redis.ts:1-148](), RabbitMQ message brokers, and Python worker processes.

For details on the worker processes that consume these tasks, see [Worker System and Message Processing](#3). For real-time streaming events that trigger automated execution, see [Redis Event Streaming](#2.3).

---

## Overview

OpenCTI decouples resource-intensive workloads from synchronous HTTP/GraphQL request-response cycles. Background processing is handled by dedicated manager services running within the backend application and dispatched via asynchronous message queues or streams.

- **Task Management System**: Manages user-initiated bulk operations on large sets of entities (`taskManager.js`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-76]().
- **Playbook Automation**: Orchestrates event-driven graph workflows and transformations (Enterprise Edition).
- **Rule Engine**: Evaluates active rules via `ruleManager.ts` to generate inference relationships and property enrichments [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55]().
- **Priority Intelligence Requirements (PIR)**: Evaluates incoming streaming elements against defined criteria using `pirManager`.

---

## 7.1. Task Management System

The Task Management System handles asynchronous execution of bulk actions on knowledge entities (`TASK_TYPE_QUERY`, `TASK_TYPE_LIST`, and `TASK_TYPE_RULE`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:48-52](). The background scheduler (`taskManager.js`) periodically queries pending tasks, batches target entities, converts them into STIX bundles, and pushes them to workers or processes them via internal callbacks [opencti-platform/opencti-graphql/src/manager/taskManager.js:73-120]().

For detailed documentation on task types, task lifecycle, action processing (merge, promote, enrichment, share), scope validation, and the `DataTableToolBar` bulk action UI, see [Task Management System](#7.1).

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-135]()

---

## 7.2. Playbook Automation

The Playbook system (Enterprise Edition) provides visual workflow automation using a graph-based node and link structure edited via React Flow. Components include entry points, data matching, reducers, connectors, ingestion handlers, rule triggers, and AI agents. Playbooks consume event streams, execute transformation pipelines, and interact with RabbitMQ for message delivery.

For detailed documentation on component types, execution pipelines, configuration schemas, and the visual editor, see [Playbook Automation](#7.2).

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:15-16]()

---

## 7.3. Rule Engine and Inferences

The Rule Engine operates through `ruleManager.ts` to automatically apply inference rules, generating derived relationships and maintaining graph consistency [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55](). It listens to internal data modification events or executes batch scans using distributed Redis locking (`RULE_ENGINE_KEY`) to prevent concurrent processing conflicts across clustered API nodes.

For detailed documentation on inference rules, automated enrichment via inferred relationships, and the `ruleManager` lifecycle, see [Rule Engine and Inferences](#7.3).

Sources: [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:51-55]()

---

## 7.4. PIR (Priority Intelligence Requirements)

The PIR module evaluates incoming platform data against customized intelligence requirements and criteria definitions. Managed via `pirManager`, it performs stream processing to match entities, computes scores, records PIR history (`ENTITY_TYPE_PIR_HISTORY`) [opencti-platform/opencti-graphql/src/manager/historyManager.ts:20](), and drives overview and knowledge UI dashboards.

For detailed documentation on criteria definition, stream processing, scoring, and history tracking, see [PIR (Priority Intelligence Requirements)](#7.4).

Sources: [opencti-platform/opencti-graphql/src/manager/historyManager.ts:20]()

---

## Execution Infrastructure and Coordination

### Distributed Locking and Managers

OpenCTI utilizes distributed locks via Redis (`master-lock.ts`) to ensure singleton execution of background managers across multi-node deployments. For example, `ruleManager` and `taskManager` acquire cluster-wide locks before polling or processing jobs, preventing duplicate operations.

### RabbitMQ-Based Work Distribution

Long-running tasks and connector payloads are pushed to RabbitMQ message queues (`rabbitmq.ts`), allowing Python worker containers to process bundles asynchronously while updating tracking information via `work.js` [opencti-platform/opencti-graphql/src/domain/work.js:28-46]().

Sources: [opencti-platform/opencti-graphql/src/database/redis.ts:3-8](), [opencti-platform/opencti-graphql/src/domain/work.js:28-46]()

---

# Summary Diagrams

### Mapping Background Processing System Names to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TaskSystem["Task Management System"]
        RuleSystem["Rule Engine"]
        StreamSystem["Stream Processing"]
    end

    subgraph "CodeEntitySpace"
        TaskManagerCode["opencti-graphql/src/manager/taskManager.js"]
        RuleManagerCode["opencti-graphql/src/manager/ruleManager.ts"]
        RedisClientCode["opencti-graphql/src/database/redis.ts"]
        WorkDomainCode["opencti-graphql/src/domain/work.js"]
    end

    TaskSystem --> TaskManagerCode
    TaskSystem --> WorkDomainCode
    RuleSystem --> RuleManagerCode
    StreamSystem --> RedisClientCode
```

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-120](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:50-60](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-15]()

### Background Task and Manager Architecture

```mermaid
graph TB
    subgraph "API Node"
        API["GraphQL API Server"]
        TM["taskManager.js"]
        RM["ruleManager.ts"]
    end

    subgraph "Broker & Storage"
        REDIS["Redis Lock & Stream"]
        RMQ["RabbitMQ Queues"]
    end

    subgraph "Worker"
        PYTHON_WORKER["Python Worker Process"]
    end

    API --> TM
    API --> RM
    TM --> REDIS
    RM --> REDIS
    TM --> RMQ
    RMQ --> PYTHON_WORKER
```

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-140](), [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:50-55](), [opencti-platform/opencti-graphql/src/database/redis.ts:1-148]()

---

# Page: Task Management System

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx](opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx)
- [opencti-platform/opencti-front/src/private/components/data/ToolBar.jsx](opencti-platform/opencti-front/src/private/components/data/ToolBar.jsx)
- [opencti-platform/opencti-front/src/private/components/data/drawers/PromoteDrawer.tsx](opencti-platform/opencti-front/src/private/components/data/drawers/PromoteDrawer.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

The Task Management System provides background processing capabilities for bulk operations on knowledge entities, notifications, users, and other system resources. It enables users to perform large-scale updates, deletions, enrichments, and other actions across multiple entities through a distributed, lock-based scheduler that coordinates execution across multiple API nodes (`opencti-platform/opencti-graphql/src/manager/taskManager.js` [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-76]()).

For information about the Playbook automation system which provides workflow-based automation, see [7.2 Playbook Automation](). For information about the Rule Engine which applies inference rules, see [7.3 Rule Engine]().

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-76](), [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:1-64]()

---

## Task Types and Scopes

### Task Types

The system supports three primary task types defined in `backgroundTask-common.js`:

| Task Type | Constant | Description | Source Data |
|-----------|----------|-------------|-------------|
| Query Task | `TASK_TYPE_QUERY` | Operates on entities matching filter criteria | Filter group + search terms [opencti-platform/opencti-graphql/src/manager/taskManager.js:115-120]() |
| List Task | `TASK_TYPE_LIST` | Operates on a specific list of entity IDs | Array of entity IDs [opencti-platform/opencti-graphql/src/manager/taskManager.js:122-134]() |
| Rule Task | `TASK_TYPE_RULE` | Applies or clears inference rules | Rule definition + enable flag [opencti-platform/opencti-graphql/src/manager/taskManager.js:93-113]() |

These task types determine how entities are selected for processing and executed within `opencti-platform/opencti-graphql/src/manager/taskManager.js`.

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:37-39](), [opencti-platform/opencti-graphql/src/manager/taskManager.js:93-134]()

### Task Scopes

Tasks are categorized by scope to enforce appropriate access controls via `checkActionValidity()` function (`opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js`). Each scope requires different user capabilities and targets different entity sets.

| Scope | Constant | Required Capability | Target Entities |
|-------|----------|---------------------|-----------------|
| Knowledge | `BackgroundTaskScope.Knowledge` | `KNOWLEDGE_KNUPDATE` [opencti-platform/opencti-graphql/src/utils/access.ts:53-53]() | STIX objects, relationships |
| Settings | `BackgroundTaskScope.Settings` | `SETTINGS_SETLABELS` [opencti-platform/opencti-graphql/src/utils/access.ts:68-68]() | Labels, vocabularies |
| User | `BackgroundTaskScope.User` | `SETTINGS_SET_ACCESSES` [opencti-platform/opencti-graphql/src/utils/access.ts:44-44]() | User accounts |
| Import | `BackgroundTaskScope.Import` | `KNOWLEDGE_KNASKIMPORT` [opencti-platform/opencti-graphql/src/utils/access.ts:59-59]() | Import files |
| Dashboard | `BackgroundTaskScope.Dashboard` | `EXPLORE_EXUPDATE_EXDELETE` | Dashboard workspaces |
| Investigation | `BackgroundTaskScope.Investigation` | `INVESTIGATION_INUPDATE_INDELETE` | Investigation workspaces |
| Public Dashboard | `BackgroundTaskScope.PublicDashboard` | `EXPLORE_EXUPDATE_PUBLISH` | Public dashboards |
| Playbook | `BackgroundTaskScope.Playbook` | `SETTINGS_SET_ACCESSES` [opencti-platform/opencti-graphql/src/utils/access.ts:44-44]() | Playbooks |

Access control is enforced strictly during task creation to ensure appropriate permissions are assigned.

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:73-125](), [opencti-platform/opencti-graphql/src/utils/access.ts:44-68]()

---

## Task Actions

### Action Types

A list of supported action types defined in `backgroundTask-common.js` and handled in `taskManager.js` define what changes can be applied to the selected entities during task execution:

```mermaid
graph TB
    subgraph "KnowledgeOperations"
        ADD["ACTION_TYPE_ADD"]
        REMOVE["ACTION_TYPE_REMOVE"]
        REPLACE["ACTION_TYPE_REPLACE"]
        DELETE["ACTION_TYPE_DELETE"]
        COMPLETE_DELETE["ACTION_TYPE_COMPLETE_DELETE"]
        RESTORE["ACTION_TYPE_RESTORE"]
    end
    
    subgraph "AdvancedOperations"
        MERGE["ACTION_TYPE_MERGE"]
        PROMOTE["ACTION_TYPE_PROMOTE"]
        ENRICHMENT["ACTION_TYPE_ENRICHMENT"]
        RESCAN["ACTION_TYPE_RULE_ELEMENT_RESCAN"]
    end
    
    subgraph "SharingOperations"
        SHARE["ACTION_TYPE_SHARE"]
        UNSHARE["ACTION_TYPE_UNSHARE"]
        SHARE_MULTIPLE["ACTION_TYPE_SHARE_MULTIPLE"]
        UNSHARE_MULTIPLE["ACTION_TYPE_UNSHARE_MULTIPLE"]
    end
    
    subgraph "AccessUserOperations"
        REMOVE_AUTH["ACTION_TYPE_REMOVE_AUTH_MEMBERS"]
        REMOVE_DRAFT["ACTION_TYPE_REMOVE_FROM_DRAFT"]
        ADD_ORGS["ACTION_TYPE_ADD_ORGANIZATIONS"]
        REMOVE_ORGS["ACTION_TYPE_REMOVE_ORGANIZATIONS"]
        ADD_GROUPS["ACTION_TYPE_ADD_GROUPS"]
        REMOVE_GROUPS["ACTION_TYPE_REMOVE_GROUPS"]
    end
    
    subgraph "RuleOperations"
        RULE_APPLY["ACTION_TYPE_RULE_APPLY"]
        RULE_CLEAR["ACTION_TYPE_RULE_CLEAR"]
    end
    
    subgraph "Communication"
        SEND_EMAIL["ACTION_TYPE_SEND_EMAIL"]
    end
```

These actions are the fundamental building blocks for batch operations, enriching data, promoting data types, managing user/group sharing, and applying rules (`opencti-platform/opencti-graphql/src/manager/taskManager.js` [opencti-platform/opencti-graphql/src/manager/taskManager.js:22-52]()).

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:41-63](), [opencti-platform/opencti-graphql/src/manager/taskManager.js:22-52]()

---

## Architecture and Components

### System Architecture Overview

The Task Management System comprises multiple layers: user interaction via `DataTableToolBar.jsx`, validation and task creation on the API, a scheduled task manager coordinating executions in `taskManager.js`, and backend worker processing for importing and applying changes.

```mermaid
graph TB
    subgraph "UserInitiation"
        UI["DataTableToolBar_jsx"]
        MUTATIONS["GraphQLMutations"]
    end
    
    subgraph "TaskCreationLayer"
        VALIDATION["checkActionValidity"]
        CREATE_DEFAULT["createDefaultTask"]
    end
    
    subgraph "TaskStorage"
        ES_TASKS["Elasticsearch_INDEX_INTERNAL_OBJECTS"]
    end
    
    subgraph "TaskManagerScheduler"
        SCHEDULER["setIntervalAsync"]
        LOCK["lockResources"]
        FINDER["findTasksToExecute"]
        HANDLER["taskHandlerGenerator"]
    end
    
    subgraph "TaskExecution"
        TASK_HANDLER["workerTaskHandler"]
        QUERY_HANDLER["taskQuery"]
        LIST_HANDLER["taskList"]
        RULE_HANDLER["taskRule"]
        CALLBACK["computeOperationCallback"]
    end
    
    subgraph "WorkerProcessing"
        BUNDLE_BUILD["convertStoreToStix_2_1"]
        QUEUE["pushBundleToWorker"]
        WORKER["WorkerProcesses"]
        WORK["ENTITY_TYPE_WORK"]
    end
    
    UI --> MUTATIONS
    MUTATIONS --> VALIDATION
    VALIDATION --> CREATE_DEFAULT
    CREATE_DEFAULT --> ES_TASKS
    
    SCHEDULER --> LOCK
    LOCK --> FINDER
    FINDER --> ES_TASKS
    FINDER --> HANDLER
    HANDLER --> TASK_HANDLER
    
    TASK_HANDLER --> QUERY_HANDLER
    TASK_HANDLER --> LIST_HANDLER
    TASK_HANDLER --> RULE_HANDLER
    
    QUERY_HANDLER --> CALLBACK
    LIST_HANDLER --> CALLBACK
    RULE_HANDLER --> CALLBACK
    
    CALLBACK --> BUNDLE_BUILD
    BUNDLE_BUILD --> QUEUE
    QUEUE --> WORKER
    WORKER --> WORK
    WORK --> ES_TASKS
```

**Explanation:**
- **Frontend UI (`DataTableToolBar.jsx`)**: Enables users to select entities and actions for bulk operations [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:817-913]().
- **GraphQL Mutations**: Trigger task creation (`listTaskAdd`, `queryTaskAdd`) [opencti-platform/opencti-graphql/src/domain/backgroundTask.js:1-110]().
- **Validation Layer**: `checkActionValidity()` ensures action permissions and scope compliance [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:71-125]().
- **Task Creation**: Creates task entities with metadata, linking to a background connector and creating a `Work` entity (`opencti-platform/opencti-graphql/src/domain/work.js` [opencti-platform/opencti-graphql/src/domain/work.js:49-70]()).
- **Storage**: Tasks are stored in Elasticsearch under `ENTITY_TYPE_BACKGROUND_TASK`.
- **Task Manager Scheduler (`taskManager.js`)**: Runs at configured intervals (`SCHEDULE_TIME`), acquires a distributed Redis lock (`lockResources`) to coordinate among API instances [opencti-platform/opencti-graphql/src/manager/taskManager.js:574-659]().
- **Task Execution**: Dispatches tasks according to type (`taskQuery`, `taskList`, `taskRule`).
- **Workers**: Process bundles via RabbitMQ and update `Work` entities [opencti-platform/opencti-graphql/src/domain/work.js:1-173]().

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-689](), [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:71-156](), [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:817-913]()

---

## Task Data Model

### Background Task Entity

The core background task entity is stored as Elasticsearch documents (`ENTITY_TYPE_BACKGROUND_TASK`). It tracks task details, processing status, and relevant metadata.

```mermaid
erDiagram
    BACKGROUND_TASK {
        string id "Internal ID"
        string internal_id "Same as id"
        string standard_id "STIX standard ID"
        string entity_type "ENTITY_TYPE_BACKGROUND_TASK"
        string description "Task description"
        string initiator_id "User who created task"
        datetime created_at "Creation timestamp"
        boolean completed "Task completion status"
        string work_id "Associated Work entity"
        boolean work_completed "Worker completion status"
        string connector_id "Background connector ID"
        string type "QUERY/LIST/RULE"
        int task_processed_number "Elements processed"
        int task_expected_number "Expected elements"
        array errors "Task errors"
        string scope "Task scope"
    }
    
    QUERY_TASK {
        array actions "Action definitions"
        string task_filters "Filter group JSON"
        string task_search "Search terms"
        array task_excluded_ids "Excluded entity IDs"
        string task_order_mode "Ordering mode"
        string draft_context "Draft workspace ID"
    }
    
    LIST_TASK {
        array actions "Action definitions"
        array task_ids "Target entity IDs"
        string draft_context "Draft workspace ID"
    }
    
    RULE_TASK {
        string rule "Rule ID"
        boolean enable "Apply or clear rule"
    }
    
    WORK {
        string id "Work ID"
        string connector_id "Connector ID"
        datetime received_time "Start time"
        datetime completed_time "End time"
        string status "wait/progress/complete"
    }
    
    BACKGROUND_TASK ||--o| QUERY_TASK : "type=QUERY"
    BACKGROUND_TASK ||--o| LIST_TASK : "type=LIST"
    BACKGROUND_TASK ||--o| RULE_TASK : "type=RULE"
    BACKGROUND_TASK ||--|| WORK : "work_id"
```

- Background tasks encapsulate task scope, lists or filters for entity selection, and linked actions to apply.
- `Work` entities track progress and execution status for monitoring (`opencti-platform/opencti-graphql/src/domain/work.js` [opencti-platform/opencti-graphql/src/domain/work.js:58-70]()).

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:320-364](), [opencti-platform/opencti-graphql/src/domain/work.js:49-70]()

---

## Task Lifecycle

### Task Creation and Validation Flow

The following sequence illustrates task creation from frontend user interaction through task storage in Elasticsearch:

```mermaid
sequenceDiagram
    participant User
    participant UI as DataTableToolBar_jsx
    participant GraphQL as GraphQLAPI
    participant Validator as checkActionValidity
    participant Creator as createTask
    participant ES as Elasticsearch
    participant Connector as getBestBackgroundConnectorId
    participant Work as createWorkForBackgroundTask
    
    User->>UI: Select entities and actions
    UI->>GraphQL: listTaskAdd or queryTaskAdd
    GraphQL->>Validator: Validate scope and permissions
    
    Validator->>Validator: Check field update constraints
    Validator->>Validator: Verify user capabilities
    
    Validator-->>Creator: Valid
    Creator->>Connector: Get best background connector
    Connector-->>Creator: connector_id
    
    Creator->>Work: createWorkForBackgroundTask
    Work-->>Creator: work_id
    
    Creator->>ES: elIndex task entity
    ES-->>Creator: Success
    Creator-->>GraphQL: Task created
    GraphQL-->>UI: Task ID returned
```

Key steps:
- User selects entities and intended actions via the bulk action toolbar (`DataTableToolBar.jsx` [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:817-913]()).
- Frontend calls GraphQL mutations (`listTaskAdd`, `queryTaskAdd`) [opencti-platform/opencti-graphql/src/domain/backgroundTask.js:1-110]().
- Backend applies `checkActionValidity()` to enforce scope and permission rules [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:71-125]().
- System picks the best suitable background connector (`getBestBackgroundConnectorId`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js]().
- A linked `Work` entity is created (`createWorkForBackgroundTask`) to track task execution progress [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:47-47]().
- Task is saved to Elasticsearch.

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:71-313](), [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:817-913]()

### Task Execution Flow

The task manager periodically executes scheduled tasks using a coordinated concurrency approach (`opencti-platform/opencti-graphql/src/manager/taskManager.js` [opencti-platform/opencti-graphql/src/manager/taskManager.js:70-76]()):

```mermaid
sequenceDiagram
    participant Scheduler as taskManager_js
    participant Lock as RedisLock
    participant Finder as findTasksToExecute
    participant Executor as workerTaskHandler
    participant Callback as computeOperationCallback
    participant Queue as RabbitMQ
    
    loop Every SCHEDULE_TIME
        Scheduler->>Lock: lockResources(TASK_MANAGER_KEY)
        
        alt Lock acquired
            Scheduler->>Finder: Find incomplete tasks in ES
            Finder-->>Scheduler: Task list
            
            par For each task (TASK_CONCURRENCY)
                Scheduler->>Executor: workerTaskHandler
                
                alt TASK_TYPE_QUERY
                    Executor->>Executor: taskQuery with callback
                    loop Paginate results
                        Executor->>Callback: Process batch
                        Callback->>Queue: pushBundleToWorker
                    end
                end
                
                alt TASK_TYPE_LIST
                    Executor->>Executor: taskList with callback
                    Executor->>Callback: Process IDs
                    Callback->>Queue: pushBundleToWorker
                end
                
                alt TASK_TYPE_RULE
                    Executor->>Executor: taskRule with callback
                    Executor->>Callback: Process elements
                    Callback->>Queue: pushBundleToWorker
                end
                
                Executor->>Executor: Mark task completed in ES
            end
            
            Scheduler->>Lock: Release lock
        end
    end
```

Highlights:
- The scheduler runs continuously at a defined interval (`task_scheduler:interval`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:73-76]().
- It attempts to acquire a distributed Redis lock (`TASK_MANAGER_KEY`) via `lockResources()` to prevent duplicate task processing [opencti-platform/opencti-graphql/src/manager/taskManager.js:5-5]().
- If the lock is granted, it finds incomplete tasks from Elasticsearch [opencti-platform/opencti-graphql/src/manager/taskManager.js:79-91]().
- Dispatches tasks to `taskQuery`, `taskList`, or `taskRule` [opencti-platform/opencti-graphql/src/manager/taskManager.js:93-134]().
- Each entity batch passes to `computeOperationCallback` which builds STIX bundles and pushes work into RabbitMQ queues (`pushBundleToWorker`) [opencti-platform/opencti-graphql/src/database/rabbitmq.js]().

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-689](), [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:1-156]()

---

## Task Manager Implementation

### Scheduler Configuration

The task manager is configured via configuration keys:

| Configuration Key | Default Value | Description |
|-------------------|---------------|-------------|
| `task_scheduler:interval` | 10000 ms (10s) [opencti-platform/opencti-graphql/src/manager/taskManager.js:73-73]() | Polling interval for task execution |
| `task_scheduler:lock_key` | `task_manager_lock` [opencti-platform/opencti-graphql/src/manager/taskManager.js:74-74]() | Redis key to control distributed locking |
| `task_scheduler:max_concurrency` | 4 [opencti-platform/opencti-graphql/src/manager/taskManager.js:75-75]() | Max parallel tasks execution count |

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:71-76]()

### Distributed Locking and Concurrency

The manager uses the Redlock-based `lockResources` function for distributed coordination across API instances (`opencti-platform/opencti-graphql/src/lock/master-lock.ts`):

```javascript
const TASK_MANAGER_KEY = conf.get('task_scheduler:lock_key');
const lock = await lockResources([TASK_MANAGER_KEY], { retryCount: 0 });
```

- Only one API node holds the lock concurrently.
- If acquisition fails, the instance skips the cycle.
- Once acquired, tasks are processed in parallel up to `max_concurrency`.

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:5-5](), [opencti-platform/opencti-graphql/src/manager/taskManager.js:71-76]()

---

## Action Processing

### Standard Operation Callback

`computeOperationCallback` in `taskManager.js` handles entity batch processing:
1. **Build Minimal STIX Bundles**: Creates minimal STIX 2.1 representations for each entity and annotates operation metadata using OpenCTI extensions (`convertStoreToStix_2_1`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:57-58]().
2. **Submit to Worker Queue**: Calls `pushBundleToWorker()` to submit bundles to the assigned background connector queue [opencti-platform/opencti-graphql/src/manager/taskManager.js:55-55]().
3. **Update Progress**: Updates task processed counts and work figures [opencti-platform/opencti-graphql/src/domain/work.js:15-17]().

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-689](), [opencti-platform/opencti-graphql/src/domain/work.js:1-173]()

### Specialized Callbacks

- **Promotion (`ACTION_TYPE_PROMOTE`)**: Converts between Indicators and Observables using pattern parsing and observable extraction utilities [opencti-platform/opencti-graphql/src/manager/taskManager.js:20-21]().
- **Sharing (`ACTION_TYPE_SHARE`, `ACTION_TYPE_UNSHARE`)**: Recursively fetches inner objects associated with containers and propagates permissions (`sharing_direct_container: true`) [opencti-platform/opencti-graphql/src/manager/taskManager.js:43-46]() [opencti-platform/opencti-graphql/src/manager/taskManager.js:370-515]().

Sources: [opencti-platform/opencti-graphql/src/manager/taskManager.js:370-515]()

---

## Frontend Integration

### DataTableToolBar Bulk Actions UI

The React component `DataTableToolBar.jsx` provides the user interface for bulk actions:
- Displays selected element counts and selection state [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:817-913]().
- Triggers GraphQL mutations (`listTaskAdd`, `queryTaskAdd`) for bulk operations.
- Manages drawers and dialogs for task customization (`PromoteDrawer.tsx`, `EnrollPlaybookDrawer.tsx`) [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:122-124]().

Sources: [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:1-3589]()

---

## Security and Access Control

### Permission Validation

`checkActionValidity()` in `backgroundTask-common.js` enforces security checks:
- Validates user capabilities against the task scope (`KNOWLEDGE_UPDATE`, `KNOWLEDGE_DELETE`, `KNOWLEDGE_MERGE`, `SETTINGS_SETLABELS`) [opencti-platform/opencti-graphql/src/utils/access.ts:44-68]().
- Rejects unauthorized or conflicting updates by throwing `FunctionalError` or `ForbiddenAccess` [opencti-platform/opencti-graphql/src/config/errors.ts]().

Sources: [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:73-125](), [opencti-platform/opencti-graphql/src/utils/access.ts:44-68]()

---

Sources:
- [opencti-platform/opencti-graphql/src/manager/taskManager.js:1-689]()
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js:1-156]()
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js:44-193]()
- [opencti-platform/opencti-front/src/private/components/data/DataTableToolBar.jsx:1-3589]()
- [opencti-platform/opencti-graphql/src/utils/access.ts:44-68]()

---

# Page: Playbook Automation

# Playbook Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend.instructions.md](.github/instructions/backend.instructions.md)
- [.github/instructions/backend/patterns/logging-levels.md](.github/instructions/backend/patterns/logging-levels.md)
- [.github/instructions/code-review.instructions.md](.github/instructions/code-review.instructions.md)
- [client-python/pycti/api/opencti_api_work.py](client-python/pycti/api/opencti_api_work.py)
- [docs/docs/deployment/advanced/clustering.md](docs/docs/deployment/advanced/clustering.md)
- [docs/docs/development/connectors.md](docs/docs/development/connectors.md)
- [docs/docs/development/platform.md](docs/docs/development/platform.md)
- [docs/docs/development/python.md](docs/docs/development/python.md)
- [docs/docs/usage/assets/suggested-mapping.png](docs/docs/usage/assets/suggested-mapping.png)
- [opencti-platform/opencti-dev/README.md](opencti-platform/opencti-dev/README.md)
- [opencti-platform/opencti-dev/docker-compose.yml](opencti-platform/opencti-dev/docker-compose.yml)
- [opencti-platform/opencti-front/src/components/PageContainer.tsx](opencti-platform/opencti-front/src/components/PageContainer.tsx)
- [opencti-platform/opencti-front/src/components/common/card/Card.tsx](opencti-platform/opencti-front/src/components/common/card/Card.tsx)
- [opencti-platform/opencti-front/src/components/common/card/CardAccordion.tsx](opencti-platform/opencti-front/src/components/common/card/CardAccordion.tsx)
- [opencti-platform/opencti-front/src/components/common/header/HeaderMainEntityLayout.tsx](opencti-platform/opencti-front/src/components/common/header/HeaderMainEntityLayout.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/StixCoreObjectExternalReferences.tsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/StixCoreObjectExternalReferences.tsx)
- [opencti-platform/opencti-front/src/private/components/common/CardListSkeleton.tsx](opencti-platform/opencti-front/src/private/components/common/CardListSkeleton.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistory.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistoryLines.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistoryLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLatestHistory.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLatestHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectKnowledge.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopover.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopoverToggleDialog.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopoverToggleDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/hooks/useLayout.ts](opencti-platform/opencti-front/src/private/components/data/playbooks/hooks/useLayout.ts)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/types/nodes/NodeWorkflow.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/types/nodes/NodeWorkflow.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplateTasks.tsx](opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplateTasks.tsx)
- [opencti-platform/opencti-front/src/utils/Card.tsx](opencti-platform/opencti-front/src/utils/Card.tsx)
- [opencti-platform/opencti-graphql/src/domain/basicObject.ts](opencti-platform/opencti-graphql/src/domain/basicObject.ts)
- [opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts](opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts](opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts](opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts](opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts](opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts](opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/playbook-resolvers.ts](opencti-platform/opencti-graphql/src/modules/playbook/playbook-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/playbook-types.ts](opencti-platform/opencti-graphql/src/modules/playbook/playbook-types.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/playbook.graphql](opencti-platform/opencti-graphql/src/modules/playbook/playbook.graphql)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-utils.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-utils.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/playbook-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/playbook-test.ts)
- [scripts/ci/docker-compose.yml](scripts/ci/docker-compose.yml)

</details>



## Purpose and Scope

This document details the Playbook Automation system, an Enterprise Edition ("EE") feature in OpenCTI that enables powerful, flexible visual workflows to automate the processing and management of threat intelligence data [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:4-14](). Playbooks model complex scenarios by connecting modular components that can filter, enrich, transform, and act on STIX 2.1 bundles flowing through the system.

Playbooks support automated enrichment via connectors, conditional data transformations, creation of containers such as reports or cases, sharing data with organizations, and sending notifications [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:46-60](). They serve as event-driven pipelines to react programmatically to incoming or existing data events [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:4-14` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:4-14]()
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:1-127` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:1-127]()

---

## System Architecture

Playbooks are modeled as directed graphs where each node is a processing component and edges define data flow (STIX bundles) between components [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:70-87](). A playbook always has a designated entry point node (e.g., `PLAYBOOK_INTERNAL_DATA_STREAM` or `PLAYBOOK_INTERNAL_MANUAL_TRIGGER`) which initiates execution based on triggers such as data streams, scheduled tasks, or manual user activation [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:72-88]().

The backend `playbookManager` service (`playbookManager.ts`) continuously listens to Redis/SSE streams or cron schedules to evaluate which playbooks match incoming entities or events [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]().

**Execution Flow Diagram**

```mermaid
graph TB
    subgraph "Playbook Definition"
        ENTRY[""PLAYBOOK_INTERNAL_DATA_STREAM"""]
        FILTER[""Filtering / Matching Logic""]
        AI_TRANSFORM[""PLAYBOOK_AI_AGENT_TRANSFORM_COMPONENT""]
        ACTION[""Action / Wrapper / Sharing Node""]
    end

    subgraph "Execution Pipeline"
        BUNDLE_IN[""StixBundle (Input)""]
        BUNDLE_FILTERED[""StixBundle (Filtered)""]
        BUNDLE_TRANSFORMED[""StixBundle (Enhanced)""]
        BUNDLE_FINAL[""StixBundle (Consumed)""]
    end

    ENTRY --> BUNDLE_IN
    BUNDLE_IN --> FILTER
    FILTER --> BUNDLE_FILTERED
    BUNDLE_FILTERED --> AI_TRANSFORM
    AI_TRANSFORM --> BUNDLE_TRANSFORMED
    BUNDLE_TRANSFORMED --> ACTION
    ACTION --> BUNDLE_FINAL
```

Sources:
- `opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121` [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]()
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:62-89` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:62-89]()

---

## Playbook Component Types

### Component Interface and Structure

Each playbook component follows a strict schema definition containing metadata, configuration validation schema, and an asynchronous `executor` function [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:60-94]().

```mermaid
classDiagram
class PlaybookComponent {
  +string id
  +string name
  +string description
  +string icon
  +string category
  +boolean is_entry_point
  +boolean is_internal
  +PortDefinition[] ports
  +JSONSchemaType configuration_schema
  +executor(ExecutorParameters) Promise
}
class ExecutorParameters {
  +string playbookId
  +string eventId
  +string executionId
  +NodeInstance playbookNode
  +StixBundle bundle
}
PlaybookComponent ..> ExecutorParameters : processes
```

Sources:
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:60-94` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:60-94]()

### Entry Point Components

Entry point components initiate playbooks and are categorized under `start_playbook` with `is_entry_point = true` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:114-147](). Examples include `PLAYBOOK_INTERNAL_DATA_STREAM` (listening to knowledge events) and `PLAYBOOK_INTERNAL_MANUAL_TRIGGER` (manual user-driven enrollment) [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:114-147]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:103-148` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:103-148]()

---

## Playbook Definition and Configuration Schema

Playbooks store their graph topology as a serialized JSON string in `playbook_definition`, representing nodes, positions, component mappings, and links [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:70-76](). Configuration parameters for individual nodes are validated against JSON schemas using `ajv` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:16-76]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:16-76` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:16-76]()
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:70-87` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:70-87]()

---

## RabbitMQ Integration and Execution Pipeline

Playbooks integrate with RabbitMQ for message passing, connector delegation (`pushToConnector`), and bundle queueing (`pushBundleToWorker`) [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:19-20](). The `playbookManager` service checks stream events, matches rules via filter groups, and routes bundles through `playbookExecutor` [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:19-20` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:19-20]()
- `opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121` [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]()

---

## React Flow UI Editor and Monitoring

The frontend provides management interfaces and execution monitoring via React components such as `PlaybookHeader.tsx`, which periodically refetches execution traces and queue statistics using RxJS intervals [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx:43-78]().

Sources:
- `opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx:43-78` [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx:43-78]()

---

## Natural Language to Code Entity Space Bridges

### Playbook System Mapping

```mermaid
graph LR
  PLB[""Playbook System""] -->|Backend Manager| MGR[""playbookManager.ts""]
  PLB -->|Domain Logic| DOMAIN[""playbook-domain.ts""]
  PLB -->|Built-in Components| COMPS[""playbook-components.ts""]
  PLB -->|Execution Engine| EXEC[""playbookExecutor.ts""]
  PLB -->|UI Header| UI[""PlaybookHeader.tsx""]
```

Sources:
- `opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:1-120` [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:1-120]()
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:1-90` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-domain.ts:1-90]()
- `opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx:40-80` [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx:40-80]()

### Stream Processing & RabbitMQ Data Flow

```mermaid
graph TD
  STREAM[""stream-handler.ts""] -->|playbookStreamHandler| MGR[""playbookManager.ts""]
  MGR -->|isStixMatchFilterGroup| FILTER[""stix-filtering.ts""]
  MGR -->|pushToConnector / pushBundleToWorker| RABBIT[""rabbitmq.ts""]
  RABBIT -->|Queue Processing| WORKER[""playbookExecutor.ts""]
```

Sources:
- `opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121` [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts:86-121]()
- `opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:19-20` [opencti-platform/opencti-graphql/src/modules/playbook/playbook-components.ts:19-20]()

---

# Page: Rule Engine and Inferences

# Rule Engine and Inferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/TaskScope.tsx](opencti-platform/opencti-front/src/components/TaskScope.tsx)
- [opencti-platform/opencti-front/src/components/i18n.jsx](opencti-platform/opencti-front/src/components/i18n.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/ProcessingStatusOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx](opencti-platform/opencti-front/src/private/components/data/tasks/TasksList.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/decay/DecayChart.tsx](opencti-platform/opencti-front/src/private/components/settings/decay/DecayChart.tsx)
- [opencti-platform/opencti-front/src/utils/Time.ts](opencti-platform/opencti-front/src/utils/Time.ts)
- [opencti-platform/opencti-front/src/utils/bannerUtils.test.ts](opencti-platform/opencti-front/src/utils/bannerUtils.test.ts)
- [opencti-platform/opencti-front/src/utils/bannerUtils.ts](opencti-platform/opencti-front/src/utils/bannerUtils.ts)
- [opencti-platform/opencti-graphql/src/database/redis.ts](opencti-platform/opencti-graphql/src/database/redis.ts)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js](opencti-platform/opencti-graphql/src/domain/backgroundTask-common.js)
- [opencti-platform/opencti-graphql/src/domain/backgroundTask.js](opencti-platform/opencti-graphql/src/domain/backgroundTask.js)
- [opencti-platform/opencti-graphql/src/domain/work.js](opencti-platform/opencti-graphql/src/domain/work.js)
- [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js](opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js)
- [opencti-platform/opencti-graphql/src/listener/UserActionListener.ts](opencti-platform/opencti-graphql/src/listener/UserActionListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityListener.ts](opencti-platform/opencti-graphql/src/manager/activityListener.ts)
- [opencti-platform/opencti-graphql/src/manager/activityManager.ts](opencti-platform/opencti-graphql/src/manager/activityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/connectorManager.js](opencti-platform/opencti-graphql/src/manager/connectorManager.js)
- [opencti-platform/opencti-graphql/src/manager/expiredManager.js](opencti-platform/opencti-graphql/src/manager/expiredManager.js)
- [opencti-platform/opencti-graphql/src/manager/historyManager.ts](opencti-platform/opencti-graphql/src/manager/historyManager.ts)
- [opencti-platform/opencti-graphql/src/manager/notificationManager.ts](opencti-platform/opencti-graphql/src/manager/notificationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/publisherManager.ts](opencti-platform/opencti-graphql/src/manager/publisherManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ruleManager.ts](opencti-platform/opencti-graphql/src/manager/ruleManager.ts)
- [opencti-platform/opencti-graphql/src/manager/syncManager.js](opencti-platform/opencti-graphql/src/manager/syncManager.js)
- [opencti-platform/opencti-graphql/src/manager/taskManager.js](opencti-platform/opencti-graphql/src/manager/taskManager.js)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts](opencti-platform/opencti-graphql/src/modules/notifier/notifier-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccess-domain.ts)
- [opencti-platform/opencti-graphql/src/resolvers/connector.js](opencti-platform/opencti-graphql/src/resolvers/connector.js)
- [opencti-platform/opencti-graphql/src/rules/localization-of-targets/LocalizationOfTargetsRule.ts](opencti-platform/opencti-graphql/src/rules/localization-of-targets/LocalizationOfTargetsRule.ts)
- [opencti-platform/opencti-graphql/src/rules/observable-related/ObservableRelatedRule.ts](opencti-platform/opencti-graphql/src/rules/observable-related/ObservableRelatedRule.ts)
- [opencti-platform/opencti-graphql/src/rules/participate-to-parts/ParticipateToPartsRule.ts](opencti-platform/opencti-graphql/src/rules/participate-to-parts/ParticipateToPartsRule.ts)
- [opencti-platform/opencti-graphql/src/rules/relationToRelationBuilder.ts](opencti-platform/opencti-graphql/src/rules/relationToRelationBuilder.ts)
- [opencti-platform/opencti-graphql/src/rules/relationWithRelationBuilder.ts](opencti-platform/opencti-graphql/src/rules/relationWithRelationBuilder.ts)
- [opencti-platform/opencti-graphql/src/rules/report-refs-indicator-based-on/ReportRefIndicatorBasedOnDefinition.ts](opencti-platform/opencti-graphql/src/rules/report-refs-indicator-based-on/ReportRefIndicatorBasedOnDefinition.ts)
- [opencti-platform/opencti-graphql/src/rules/report-refs-observable-based-on/ReportRefObservableBasedOnDefinition.ts](opencti-platform/opencti-graphql/src/rules/report-refs-observable-based-on/ReportRefObservableBasedOnDefinition.ts)
- [opencti-platform/opencti-graphql/src/rules/report-refs-observable-based-on/ReportRefObservableBasedOnRule.ts](opencti-platform/opencti-graphql/src/rules/report-refs-observable-based-on/ReportRefObservableBasedOnRule.ts)
- [opencti-platform/opencti-graphql/src/types/rules.d.ts](opencti-platform/opencti-graphql/src/types/rules.d.ts)
- [opencti-platform/opencti-graphql/src/utils/access.ts](opencti-platform/opencti-graphql/src/utils/access.ts)
- [opencti-platform/opencti-graphql/src/utils/format.js](opencti-platform/opencti-graphql/src/utils/format.js)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/backgroundTask-common-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/publisherManager-webhook-timeout-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/dataSharing/dataSharing-http-middleware-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/access-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/format-utils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/format-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/dataSharing/stream-test.ts)
- [opencti-platform/opencti-graphql/tests/20-rules/relationToRelationBuilder-test.ts](opencti-platform/opencti-graphql/tests/20-rules/relationToRelationBuilder-test.ts)
- [opencti-platform/opencti-graphql/tests/utils/testQuery.ts](opencti-platform/opencti-graphql/tests/utils/testQuery.ts)

</details>



## Purpose and Scope

The Rule Engine is a core background manager service in OpenCTI designed for automated enrichment of the knowledge graph by applying inference rules. Its fundamental purpose is to analyze incoming data events—such as creations, updates, merges, and deletions of STIX objects and relationships—and apply logical inference rules to derive new knowledge. These inferred entities and relationships augment the manually curated data, improving the overall intelligence quality by automatically relating disparate data points based on defined logic patterns.

The Rule Engine operates as a continuously running service that:

- Processes event batches from the Redis event stream.
- Applies a set of user-activated rules with defined scoping filters.
- Generates and updates inferred knowledge entities in dedicated storage indices.
- Manages dependencies and cleans inferred data when source data changes.
- Coordinates execution with other cluster nodes via distributed locking.

This page details the implementation, data flow, key functions, classes, and lifecycle of the Rule Engine and its inference process.

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-60](),  
[opencti-platform/opencti-graphql/src/database/redis.ts:3-8](),  
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:20-21]()

---

## Architecture Overview

The Rule Manager runs inside the backend GraphQL API service as a background task. It subscribes to the Redis-based live data stream (`LIVE_STREAM_NAME`) using `createStreamProcessor` and processes data mutation events asynchronously [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:5-41]().

A distributed lock (using `lockResources` via `Redlock`) ensures that only one API instance actively runs the Rule Engine at any time in a clustered environment. Processing state, including the last event processed, is persisted in Redis for fault tolerance.

### High-level Rule Engine Component Interaction

```mermaid
graph TB
    subgraph "Data Event Stream"
        STREAM["Redis Stream (live)"]
        EVENTS["Stream Events (create/update/delete/merge)"]
    end
    
    subgraph "RuleManager Service [ruleManager.ts]"
        PROCESSOR["createStreamProcessor()"]
        MATCHER["isMatchRuleFilters()"]
        EVALUATOR["isAttributesImpactDependencies()"]
        LOCK["lockResources(RULE_ENGINE_KEY)"]
    end
    
    subgraph "Rule Definitions [domain/rules.ts]"
        RULE_DEF["getActivatedRules()"]
        RULE_SCOPE["RuleScope (types/fromTypes/toTypes)"]
        RULE_ATTRS["RuleAttribute (dependency: true)"]
    end
    
    subgraph "Execution Handlers"
        MERGE["ruleMergeHandler()"]
        APPLY["rulesApplyHandler()"]
        INSERT["rulesInsertHandler()"]
    end
    
    subgraph "Storage [database/engine.ts]"
        ES_MAIN[("Standard Indices")]
        ES_INFER[("Inferred Indices")]
    end
    
    STREAM --> PROCESSOR
    EVENTS --> PROCESSOR
    PROCESSOR --> LOCK
    LOCK --> MATCHER
    
    RULE_DEF --> MATCHER
    RULE_SCOPE --> MATCHER
    MATCHER --> EVALUATOR
    RULE_ATTRS --> EVALUATOR
    
    EVALUATOR --> APPLY
    EVENTS -- "Merge Event" --> MERGE
    MERGE -- "Internal Events" --> APPLY
    
    APPLY --> INSERT
    INSERT --> ES_INFER
```

- **Redis Stream (live)**: Provides a continuous flow of data mutation events that the Rule Manager consumes.
- **createStreamProcessor()**: Abstracts the consuming of the Redis stream with batching and checkpoint management [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:5-5]().
- **lockResources(RULE_ENGINE_KEY)**: Enforces the single active Rule Engine instance using distributed Redis locks [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:7-52]().
- **Rule Definitions**: The domain logic specifying which rules are active and their scopes [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:36-36]().
- **isMatchRuleFilters()**: Evaluates if a particular STIX object matches the rule's scoping filters [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:146-151]().
- **isAttributesImpactDependencies()**: Checks if updated attributes affect rule dependencies to determine if re-application is required [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]().
- **ruleMergeHandler()**: Transforms MERGE events into internal delete and update events for proper inference recalculation [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:74-88]().
- **rulesApplyHandler() & rulesInsertHandler()**: Core logic to execute rule insertions, updates, and cleanups.
- **Inferred Indices**: Elasticsearch indices dedicated to inferred entities and relationships, distinct from manual data storage.

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-60](),  
[opencti-platform/opencti-graphql/src/database/redis.ts:137-143](),  
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:20-21]()

---

## Rule Definition and Scoping

Rules in OpenCTI are defined as `RuleRuntime` objects comprising scopes, attributes, and handlers [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:27-27](). They capture logical inference patterns and define how to process matching data events.

### Rule Structure Components

| Component          | Description                                                | Code Reference                                 |
|--------------------|------------------------------------------------------------|-----------------------------------------------|
| `RuleRuntime`      | Main rule object specifying scopes, attributes, and handlers. | [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:27-27]() |
| `RuleScope`        | Defines filters on STIX types and relationship source/target types for rule applicability. | [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:104-144]() |
| `RuleAttribute`    | Attributes within a scope flagged as dependencies (`dependency: true`) that drive re-evaluation on changes. | [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]() |
| `insert()` Handler | Function invoked when an entity matching the rule scope is created or needs inference.   | [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:27-27]() |
| `clean()` Handler  | Function invoked to clean up inferred data related to missing or deleted source dependencies. | [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:27-27]() |

### Scoping Logic via `isMatchRuleScope`

Rules apply conditionally based on the type of the STIX object or relationship involved in the event.

- **Type Filtering**: The STIX object type (or parent types) must be included in the rule's `types` filter [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:108-114]().
- **Relationship Source and Target**: For relationship objects, the rule can define `fromTypes` and `toTypes` filters which are checked against the source and target types respectively [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:115-142]().

This filtering ensures that the rules apply only within the intended data domain, thus optimizing performance and semantic correctness.

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-156]()

---

## Event Processing Flow

The Rule Engine consumes data events from the Redis live stream in batches and processes them considering the event type:

- **CREATE** events trigger rule `insert()` calls if the STIX object matches rule filters [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:41-41]().
- **UPDATE** events are analyzed. If changed attributes impact rule dependencies, a `clean()` followed by `insert()` is performed. Otherwise, `update()` handlers are called [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]().
- **DELETE** events result in dependency cleanups via `clean()` calls for all dependent inferred data [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:11-14]().
- **MERGE** events are internally transformed to DELETE and UPDATE events by `ruleMergeHandler()` to maintain inference consistency [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:74-88]().

### Processing Flow to Code Mapping

```mermaid
sequenceDiagram
    participant S as "Redis Stream (LIVE_STREAM_NAME)"
    participant M as "ruleManager.ts"
    participant H as "rulesApplyHandler"
    participant R as "RuleRuntime"
    participant ES as "Elasticsearch (READ_INDEX_INFERRED_*)"
    
    S->>M: "Batch of SseEvent<StreamDataEvent>"
    M->>H: "Process batch"
    
    loop "For each event"
        alt "EVENT_TYPE_CREATE"
            H->>R: "insert(context, stix)"
            R->>ES: "Index inferred relationship/entity"
        else "EVENT_TYPE_UPDATE"
            H->>M: "isAttributesImpactDependencies()"
            alt "Dependency impacted"
                H->>R: "clean() → insert()"
            else "No impact"
                H->>R: "update(context, stix, previous)"
            end
        else "EVENT_TYPE_DELETE"
            H->>M: "applyCleanupOnDependencyIds()"
            M->>R: "clean(context, stix, dependencies)"
            R->>ES: "Remove inferred data"
        end
    end
```

### Merge Event Handling

Merges are critical to maintain consistency across inferred knowledge. The `ruleMergeHandler` converts a MERGE event into:

- Internal DELETE events for all source entities merged [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:77-80]().
- An internal UPDATE event for the resulting merged entity [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:82-86]().

This allows the inference logic to clean outdated inferences of sources and apply updated inferences for the merged object.

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:74-88](),  
[opencti-platform/opencti-graphql/src/database/stream/stream-utils.ts:41-41]()

---

## Automated Data Enrichment and Inferences

### Inferred Relationships and Entities

The core output of the Rule Engine is the creation of **inferred relationships and entities**. These are logically deduced facts stored separately from manually entered data. They enable semantic links such as transitive relationships or aggregated indicators without manual effort.

To separate inferred data:

- Inferred entities use a specific prefix in their identifiers (`RULE_PREFIX`) to uniquely identify inference-generated data [opencti-platform/opencti-graphql/src/schema/general.ts:20-20]().
- They are indexed in dedicated Elasticsearch indices: `READ_INDEX_INFERRED_ENTITIES` and `READ_INDEX_INFERRED_RELATIONSHIPS` [opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:20-21]().

### Dependency Tracking

Rules define specific attributes as dependencies. The attribute graph is used to quickly identify if a data update requires re-evaluation or can be ignored [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]().

The function `isAttributesImpactDependencies` performs this check by comparing JSON patch operations against the rule's dependency attributes and deciding if cleanup and re-insertion should be triggered [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]().

### Inference Lifecycle

1. New data events matching rule scopes trigger inference insertions [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:41-41]().
2. Updates trigger dependency impact checks; if impacted, old inferences are cleaned, and new ones generated [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-102]().
3. Deletes trigger cleanup of all inferred data depending on the deleted objects [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:11-14]().
4. The cache and indices are updated to reflect the latest inferred state [opencti-platform/opencti-graphql/src/database/middleware.ts:9-9]().

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:90-162](),  
[opencti-platform/opencti-graphql/src/schema/general.ts:20-20]()

---

## Rule Manager Implementation Details

### Key Functions

- `getManagerInfo(context, user)`: Retrieves current rule engine state, including activation flag and last event ID, fetching the persistent state from Redis and system modules [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:56-61]().
- `buildInternalEvent(type, stix)`: Constructs an internal event object wrapping a STIX object for processing within rules [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:63-72]().
- `ruleMergeHandler(event)`: Converts MERGE events into internal DELETE and UPDATE operations to maintain inference integrity [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:74-88]().

### Rule Manager Lifecycle and Locking

The Rule Engine runs on a timed schedule (default 10 seconds) to poll and process events [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:53-53](). Before each cycle, it attempts to acquire a distributed Redis lock keyed by `rule_engine:lock_key` from the system configuration (`lockResources`), ensuring only one API node executes inference rules at a time in a clustered deployment [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:7-52]().

The last processed event ID is saved and retrieved from Redis via `redisGetManagerEventState` and `redisSetManagerEventState` to maintain continuity in case of restarts or failover [opencti-platform/opencti-graphql/src/manager/ruleManager.ts:59-60]().

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:50-72](),  
[opencti-platform/opencti-graphql/src/database/redis.ts:3-8]()

---

## Natural Language Space to Code Entity Space Mapping

```mermaid
graph LR
    NL_RuleEngine["Natural Language: Rule Engine & Inferences"]
    NL_Events["Natural Language: Event Stream (CRUD Operations)"]
    NL_Rules["Natural Language: Rule Definitions & Scopes"]
    NL_Dependencies["Natural Language: Attribute Dependencies"]
    NL_Inferences["Natural Language: Inferred Entities & Relationships"]
    NL_Lifecycle["Natural Language: Manager Lifecycle & Locking"]

    CE_ruleManager["Code: ruleManager.ts"]
    CE_createStreamProcessor["Code: createStreamProcessor() (stream-handler.ts)"]
    CE_isMatchRuleFilters["Code: isMatchRuleFilters() (ruleManager.ts)"]
    CE_isAttributesImpactDeps["Code: isAttributesImpactDependencies() (ruleManager.ts)"]
    CE_ruleMergeHandler["Code: ruleMergeHandler() (ruleManager.ts)"]
    CE_getActivatedRules["Code: getActivatedRules() (domain/rules.ts)"]
    CE_lockResources["Code: lockResources() (master-lock.ts)"]
    CE_createEntity["Code: createEntity() (middleware.ts)"]
    CE_inferredIndices["Code: READ_INDEX_INFERRED_* (sseMiddleware.js)"]

    NL_RuleEngine --> CE_ruleManager
    NL_Events --> CE_createStreamProcessor
    CE_createStreamProcessor --> CE_ruleManager
    NL_Rules --> CE_getActivatedRules
    NL_Dependencies --> CE_isAttributesImpactDeps
    CE_ruleManager --> CE_isMatchRuleFilters
    CE_ruleManager --> CE_isAttributesImpactDeps
    NL_Inferences --> CE_createEntity
    CE_ruleManager --> CE_createEntity
    NL_Lifecycle --> CE_lockResources
    CE_lockResources --> CE_ruleManager
    CE_ruleMergeHandler --> CE_ruleManager
    CE_inferredIndices --> CE_createEntity
```

Sources:  
[opencti-platform/opencti-graphql/src/manager/ruleManager.ts:1-160](),  
[opencti-platform/opencti-graphql/src/database/redis.ts:3-8](),  
[opencti-platform/opencti-graphql/src/graphql/sseMiddleware.js:20-21]()

---

# Page: PIR (Priority Intelligence Requirements)

# PIR (Priority Intelligence Requirements)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/lang/back/de.json](opencti-platform/opencti-front/lang/back/de.json)
- [opencti-platform/opencti-front/lang/back/en.json](opencti-platform/opencti-front/lang/back/en.json)
- [opencti-platform/opencti-front/lang/back/es.json](opencti-platform/opencti-front/lang/back/es.json)
- [opencti-platform/opencti-front/lang/back/fr.json](opencti-platform/opencti-front/lang/back/fr.json)
- [opencti-platform/opencti-front/lang/back/it.json](opencti-platform/opencti-front/lang/back/it.json)
- [opencti-platform/opencti-front/lang/back/ja.json](opencti-platform/opencti-front/lang/back/ja.json)
- [opencti-platform/opencti-front/lang/back/ko.json](opencti-platform/opencti-front/lang/back/ko.json)
- [opencti-platform/opencti-front/lang/back/ru.json](opencti-platform/opencti-front/lang/back/ru.json)
- [opencti-platform/opencti-front/lang/back/zh.json](opencti-platform/opencti-front/lang/back/zh.json)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetDistributionList.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetDistributionList.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetListRelationships.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetListRelationships.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/dataTableHooks.ts](opencti-platform/opencti-front/src/components/dataGrid/dataTableHooks.ts)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceStixCoreObjects.jsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceStixCoreObjects.jsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRelationships.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftSightings.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftSightings.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntitiesTable.tsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntitiesTable.tsx)
- [opencti-platform/opencti-front/src/private/components/pir/pir_knowledge/PirKnowledgeEntities.tsx](opencti-platform/opencti-front/src/private/components/pir/pir_knowledge/PirKnowledgeEntities.tsx)
- [opencti-platform/opencti-front/src/public/LoginRoot.tsx](opencti-platform/opencti-front/src/public/LoginRoot.tsx)
- [opencti-platform/opencti-front/src/public/PublicRoot.tsx](opencti-platform/opencti-front/src/public/PublicRoot.tsx)

</details>



This page documents the PIR (Priority Intelligence Requirements) module of the OpenCTI platform, detailing its internal criteria definition, real-time event stream processing by the `pirManager`, scoring of matched entities against PIR criteria, PIR history management, and the PIR overview and knowledge user interface.

---

## Purpose and Scope

PIRs define prioritized intelligence requirements as complex filter criteria, applied to incoming threat intelligence data streams. The module supports evaluating new and updated entities against these criteria to identify relevant intelligence per user-defined priorities, score matched entities, maintain PIR-related event history, and provide a comprehensive UI overview.

Sources: `opencti-graphql/src/modules/pir/pir.ts:1-60`

---

## 1. PIR Entity and Criteria Definition

PIRs are internal objects with attributes defining their type, description, criteria, filters, and configuration such as rescan intervals.

- **Entity Type:** PIR is registered as the internal entity type `ENTITY_TYPE_PIR` with attributes like `name`, `pir_type` (e.g., ThreatLandscape), `description`, `pir_rescan_days`, `pir_criteria` (an array), and `pir_filters` (a global filter).
- **Criteria and Filters:**
  - Each PIR consists of multiple criteria, and each criterion embeds filter groups that define precise conditions.
  - Additionally, global PIR filters apply to all evaluated data as a primary filtering layer.
- **Storage & Serialization:** Filters and criteria filters are stored as JSON strings in the data store; helper functions `parsePir()` and `serializePir()` handle translation between JSON strings and in-memory object structures.

The `ENTITY_PIR_DEFINITION` module registers PIR entity metadata, including attributes and conversion rules to STIX 2.1 PIR representations.

**File references:**  
- PIR entity definition and attributes are declared in `opencti-graphql/src/modules/pir/pir.ts:16-52`  
- Filter parsing and serialization helpers in `opencti-graphql/src/modules/pir/pir-utils.ts:30-62`  

Sources: `opencti-graphql/src/modules/pir/pir.ts:16-52`, `opencti-graphql/src/modules/pir/pir-utils.ts:30-62`

---

## 2. PIR Manager: Stream Event Processing

The PIR manager (`pirManager`) is a background service responsible for monitoring real-time data events, matching them against configured PIR criteria, and scheduling them for further processing.

### Core Responsibilities

- **Event Matching:**  
  For each incoming event, the manager verifies if it satisfies the PIR filters (global) and then scans criteria filters individually to identify which criteria match.

- **Flagging / Unflagging Elements:**  
  - If an event matches one or more criteria, it is flagged for the PIR, and a bundle message encoding the PIR operation (`pir_flag_element`) is pushed to the worker queue for further processing.  
  - If the event no longer matches but had been flagged, it sends an unflag operation to remove the flag.

- **Stream Batch Processing:**  
  Events arrive in batches from the Redis event stream. The manager processes each batch for each PIR, filtering only relation type events.

- **Concurrency and Locking:**  
  The PIR manager enforces a distributed locking mechanism to ensure only a single instance processes any PIR at a time, with configured maximum concurrency and time intervals.

### Key Functions

- `checkEventOnPir(context, event, pir)`: Returns matching PIR criteria for a given stream event. It first applies PIR global filters, then matches criteria filters iteratively.
- `processStreamEventsForPir(context, pir)`: Returns an async function that consumes batches of stream events, applies `checkEventOnPir` for each, and schedules flag or unflag operations as appropriate.
- `pirFlagElementToQueue(context, pir, relationshipId, sourceId, matchingCriteria, relationshipAuthorId)`: Prepares and pushes a STIX bundle to the worker queue indicating a flag operation on an event.
- `pirUnflagElementFromQueue(context, pir, relationshipId, sourceId)`: Similar to flag, but sending unflag operations.

### Configuration Variables

- `PIR_MANAGER_INTERVAL`: Interval between processing cycles (default 10 seconds).
- `PIR_MANAGER_STREAM_BATCH_SIZE`: Maximum number of stream events processed in batch (default 7500).
- `PIR_MANAGER_LOCK_KEY`: Distributed lock key.
- `PIR_MANAGER_ENABLED`: Enable flag.
- `PIR_MANAGER_MAX_CONCURRENCY`: Maximum concurrent processing tasks (default 5).

**File reference:**  
- PIR Manager implementation: `opencti-graphql/src/manager/pirManager.ts:15-153`  

Sources: `opencti-graphql/src/manager/pirManager.ts:15-153`

---

## Diagram: PIR Manager Processing Flow

```mermaid
flowchart TD
  subgraph StreamEvents ["Redis Event Stream"]
    E1["Event Batch"]
  end

  subgraph PIRManager ["pirManager (opencti-graphql/src/manager/pirManager.ts)"]
    A["Fetch PIRs to Process"]
    B["Parse PIR Criteria and Filters"]
    C["For each Event in Batch"]
    D["checkEventOnPir()"]
    E["Match Criteria Iteratively"]
    F["Flag matched entities"]
    G["Unflag unmatched entities"]
    H["pirFlagElementToQueue() / pirUnflagElementFromQueue()"]
  end

  subgraph WorkerQueue ["RabbitMQ Worker Queue"]
    W["Receive PIR Processing Bundle"]
  end

  E1 --> A
  A --> B
  B --> C
  C --> D
  D --> E
  E -- matches --> F
  E -- no match, flagged before --> G
  F --> H
  G --> H
  H --> W
```

Sources: `opencti-graphql/src/manager/pirManager.ts:15-153`

---

## 3. PIR Scoring and Matched Entity Updates

The system computes and maintains a numeric score for each entity relative to a PIR, reflecting the degree of match to PIR criteria.

### Scoring Algorithm

- For given PIR explanations (i.e., matched criteria along with dependencies), the score is computed as the normalized sum of weights of matched criteria over the sum of all PIR criteria weights.
- Each unique criterion is only counted once, preventing double counting.
- Scores are rounded to an integer between 0 and 100.

### Updating PIR Information on Entities

- Upon scoring, entity documents are updated in Elasticsearch with PIR-specific metadata, including:
  - PIR ID
  - PIR score
  - Date of last PIR score update
- This update is done via an Elasticsearch painless script through the `updatePirInformationOnEntity()` method, avoiding trigger of event streams or update timestamps.

### Other Utilities

- Functions for comparing explanations (`arePirExplanationsEqual`) and diffing new explanations against existing ones are present to prevent redundant updates.
- Helpers for parsing and serializing PIR definitions.

**File reference:**  
- Scoring methods and entity updates: `opencti-graphql/src/modules/pir/pir-utils.ts:81-133`  

Sources: `opencti-graphql/src/modules/pir/pir-utils.ts:81-133`

---

## Diagram: PIR Entity Processing and Scoring

```mermaid
flowchart TD
  PIREntity["PIR Entity (Elasticsearch / DB)"]
  PIRCriteria["PIR Criteria & Filters (parsePir)"]
  Event["Stream Event (Stix Relation)"]
  MatchingCriteria["Matched Criteria List"]
  ScoreCalc["Compute PIR Score (computePirScore)"]
  PIRInfoUpdate["updatePirInformationOnEntity() (Elasticsearch)"]
  PIRHistoryLog["Log PIR History Event"]

  PIREntity --> PIRCriteria
  Event --> MatchingCriteria
  MatchingCriteria --> ScoreCalc
  PIRCriteria --> ScoreCalc
  ScoreCalc --> PIRInfoUpdate
  PIRInfoUpdate --> PIRHistoryLog
```

Sources: `opencti-graphql/src/modules/pir/pir-utils.ts:81-133`, `opencti-graphql/src/modules/pir/pir.ts:16-52`

---

## 4. PIR History Management

The platform tracks PIR-related activities such as entity flaggings, unflaggings, and score changes as logs in a PIR history entity, providing a timeline of PIR events for audit and review.

- PIR history can be queried as paginated results filtered by PIR ID.
- Filtering uses standard Elasticsearch indexes for history logs.
- History entries include timestamp, user, entity type, messages, and PIR match context.
- Link redirection logic in the UI prefers showing knowledge overview when related to flagged relationships; otherwise, it links to flagged entities or containers.

**File reference:**  
- PIR history query and filters: `opencti-graphql/src/modules/pir/pir-domain.ts:134-146`  
- PIR history UI and filters: `opencti-front/src/private/components/pir/pir_history/PirHistory.tsx` and `pir-history-utils.ts`  

Sources: `opencti-graphql/src/modules/pir/pir-domain.ts:134-146`, `opencti-front/src/private/components/pir/pir_history/PirHistory.tsx`

---

## 5. PIR Overview and Knowledge User Interface (UI)

The PIR overview UI provides a rich dashboard summarizing PIR statistics, processing status, matched entity counts, recent activity, and interactive threat maps.

### Components

- **PirOverviewDetails:**  
  Displays PIR metadata such as description, rescan period, filters, creation date, queue messages count, and latency between the last processed event and the latest Redis stream event.
- **PirOverviewCounts:**  
  Shows aggregated counts of matched entities by type (e.g., Malware, Campaign, Intrusion Set, Threat Actor), including 24-hour deltas.
- **PirOverviewHistory:**  
  Displays a table of PIR-related historical logs with contextual filtering and search capabilities.
- **PirThreatMap:**  
  Visualizes source entities geographical or organizational distribution for the PIR.
- **PirOverviewTopSources:**  
  Ranks sources contributing flagged elements.
- **PirOverviewCountFlagged:**  
  A summary count of flagged relationships or entities currently matched by the PIR.

### Data Loading & Querying

- Fragments using Relay GraphQL queries load PIR data and related redis stream info, history, and threat map filters.
- Hooks manage query loading and suspense handling.
- Components are composed to form a comprehensive PIR dashboard.

**File references:**  
- PIR Overview main component: `opencti-front/src/private/components/pir/pir_overview/PirOverview.tsx`  
- PIR Overview details: `opencti-front/src/private/components/pir/pir_overview/PirOverviewDetails.tsx`  
- PIR Overview counts: `opencti-front/src/private/components/pir/pir_overview/PirOverviewCounts.tsx`  
- PIR History UI: `opencti-front/src/private/components/pir/pir_history/PirHistory.tsx`  
- PIR history utils: `opencti-front/src/private/components/pir/pir-history-utils.ts`  
- PIR main routing and tabs: `opencti-front/src/private/components/pir/Pir.tsx`  

Sources: `opencti-front/src/private/components/pir/pir_overview/PirOverview.tsx`, `opencti-front/src/private/components/pir/Pir.tsx`

---

## Diagram: PIR Overview UI Data Associations

```mermaid
flowchart TD
  PIRPage["Pir.tsx & PirOverview.tsx"]
  PIRData["PIR Data (GraphQL Query)"]
  RedisStream["Redis Stream Info (GraphQL)"]
  PIRHistory["PIR History (GraphQL)"]
  ThreatMap["PIR Threat Map (GraphQL)"]
  PIROverviewDetails["PirOverviewDetails.tsx"]
  PIROverviewCounts["PirOverviewCounts.tsx"]
  PIROverviewHistory["PirHistory.tsx"]
  PirThreatMapComp["PirThreatMap Component"]

  PIRPage -->|Load data fragments| PIRData
  PIRPage -->|Load redis data| RedisStream
  PIRPage -->|Load history| PIRHistory
  PIRPage -->|Load threat map| ThreatMap

  PIRData --> PIROverviewDetails
  RedisStream --> PIROverviewDetails
  PIRData --> PIROverviewCounts
  PIRHistory --> PIROverviewHistory
  ThreatMap --> PirThreatMapComp
  PIRPage --> PIROverviewDetails & PIROverviewCounts & PIROverviewHistory & PirThreatMapComp
```

Sources: `opencti-front/src/private/components/pir/pir_overview/PirOverview.tsx`, `opencti-front/src/private/components/pir/Pir.tsx`

---

# Summary

The PIR module provides a critical intelligence prioritization mechanism in OpenCTI by allowing complex, user-defined criteria to match incoming STIX entities and relations in the platform’s real-time event streams. The `pirManager` service is the core engine performing event-to-PIR matching, flagging, and orchestration with downstream worker processing. The system computes quantitative scores for matched entities per PIR, maintains a rich event history, and exposes a multi-panel UI overview for analysts to track PIR performance and matched threats efficiently.

Sources: `opencti-graphql/src/manager/pirManager.ts:1-153`, `opencti-graphql/src/modules/pir/pir-utils.ts:1-150`

---

# Page: Data Exchange and Integration

# Data Exchange and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx)
- [opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx](opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx)
- [opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx](opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx)
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts](opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts)
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js](opencti-platform/opencti-graphql/src/http/httpTaxii.js)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts](opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of OpenCTI's data import and export mechanisms, standard protocols, and external system integration architecture [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51](). OpenCTI supports bidirectional exchange via external connectors, feed ingestion (`ingestionManager.ts`) [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51](), TAXII 2.1 endpoints (`httpTaxii.js`) [opencti-platform/opencti-graphql/src/http/httpTaxii.js:105-123](), CSV rolling feeds (`httpRollingFeed.ts`) [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-26](), and stream collections.

As a parent page, this section provides a high-level summary. For deep technical details, refer to the child pages:
- [TAXII Collections](#8.1) — TAXII 2.1 API implementation, collection management, access control, STIX retrieval, and push ingestion [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]().
- [Feeds and Stream Collections](#8.2) — CSV rolling feeds, neighbor resolution, stream collections, and the ingestion manager [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-100]().
- [Data Import Pipeline](#8.3) — STIX bundle import, splitting, reference resolution, and CSV mapping.
- [Draft Workspaces](#8.4) — Draft creation, engine, isolated indexing, and merge back.
- [Export and Reporting](#8.5) — CSV/STIX/PDF exports, export connectors, and HTML-to-PDF generation.

---

## Integration Architecture Overview

OpenCTI unifies various data inputs into a message processing pipeline and provides multiple export interfaces for external consumers [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:44-47]().

### High-Level Data Exchange Workflow

```mermaid
graph TB
  subgraph Import_Sources ["Data Import Sources"]
    Connectors["External Connectors"]
    IngestionManager["IngestionManager ingestionManager.ts"]
    FileUploads["File Uploads / Workbench"]
    OpenCTIInstances["Remote OpenCTI Platforms (Sync)"]
  end

  subgraph Messaging ["Message Routing via RabbitMQ"]
    WORKER_EX["WORKER_EXCHANGE"]
    PushQueues["push_connectorId Queues"]
  end

  subgraph WorkerPipeline ["Worker Processing"]
    PushHandler["PushHandler push_handler.py"]
    BundleSplitter["OpenCTIStix2Splitter"]
    StixImporter["STIX Import Pipeline"]
  end

  subgraph Storage ["Data Storage"]
    Elasticsearch["Elasticsearch Engine"]
    MinIO["MinIO File Storage"]
  end

  subgraph ExportAPIs ["Export Interfaces"]
    TAXII["TAXII 2.1 Server httpTaxii.js"]
    CSVFeeds["CSV Rolling Feeds httpRollingFeed.ts"]
    StreamCollections["Stream Collections SSE"]
  end

  Connectors --> WORKER_EX
  IngestionManager --> WORKER_EX
  FileUploads --> WORKER_EX
  OpenCTIInstances --> WORKER_EX

  WORKER_EX --> PushQueues
  PushQueues --> PushHandler
  PushHandler --> BundleSplitter
  BundleSplitter --> StixImporter
  StixImporter --> Elasticsearch
  StixImporter --> MinIO

  Elasticsearch --> TAXII
  Elasticsearch --> CSVFeeds
  Elasticsearch --> StreamCollections
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-51]()  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:105-150]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-26]()

---

## Automated Ingestion Manager

The `IngestionManager` runs as a background service across API instances, using distributed locks (`INGESTION_MANAGER_KEY`) to poll configured feeds (RSS, TAXII, CSV, JSON) and enqueue STIX bundles [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-88]().

For detailed feed configuration and ingestion mechanics, see [Feeds and Stream Collections](#8.2).

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-88]()  
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:111-117]()

---

## Data Export Protocols

OpenCTI supports standard exchange protocols like TAXII 2.1 (`httpTaxii.js`) [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]() and CSV rolling feeds with neighbor resolution (`httpRollingFeed.ts`) [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-181]().

For detailed information on collections, feeds, and reporting, see [TAXII Collections](#8.1), [Feeds and Stream Collections](#8.2), and [Export and Reporting](#8.5).

**Sources:**  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-181]()

---

## Diagrams Bridging Natural Language to Code Entities

### Data Import Integration Map

```mermaid
graph TD
  ExternalConnectors["External Connectors"]
  IngestionManager["IngestionManager ingestionManager.ts"]
  RabbitMQ["RabbitMQ WORKER_EXCHANGE"]
  PushQueue["push_connector-ID queues"]
  PushHandler["PushHandler push_handler.py"]
  StixSplitter["OpenCTIStix2Splitter importer.py"]
  StixImporter["STIX Import Pipeline importer.py"]
  ElasticSearch["Elasticsearch Engine engine.ts"]
  MinIOStorage["MinIO File Storage file-storage"]
  
  ExternalConnectors -->|Push bundles| RabbitMQ
  IngestionManager -->|Fetch/parse feeds| RabbitMQ
  RabbitMQ --> PushQueue
  PushQueue --> PushHandler
  PushHandler --> StixSplitter
  StixSplitter --> StixImporter
  StixImporter --> ElasticSearch
  StixImporter --> MinIOStorage
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:1-145]()  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:1-130]()

---

### Export Interfaces Code Mapping

```mermaid
graph LR
  ElasticSearch["Elasticsearch engine.ts"]
  TAXIIServer["TAXII 2.1 Server httpTaxii.js"]
  CSVFeedsHandler["CSV RollingFeeds httpRollingFeed.ts"]
  SSEStreams["Stream Collections streamManager.ts"]

  ElasticSearch --> TAXIIServer
  ElasticSearch --> CSVFeedsHandler
  ElasticSearch --> SSEStreams
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-163]()  
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-181]()

---

# Page: TAXII Collections

# TAXII Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts](opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts)
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js](opencti-platform/opencti-graphql/src/http/httpTaxii.js)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts)
- [opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts](opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts)

</details>



## Purpose and Scope

TAXII Collections implement the TAXII 2.1 (Trusted Automated Exchange of Intelligence Information) standard for distributing and ingesting threat intelligence via REST APIs in OpenCTI. This page documents the collection management system, REST API implementation (`httpTaxii.js`), query processing, access control mechanisms for STIX 2.1-compliant data exchange, score-to-confidence mappings, and the TAXII push ingestion workflow.

For related data sharing mechanisms, see:
- [Feeds and Stream Collections](#8.2) - CSV rolling feeds and real-time SSE streams
- [Data Import Pipeline](#8.3) - Ingestion of STIX bundles and external data

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-29]`, `[opencti-platform/opencti-graphql/src/modules/dataSharing/taxiiCollection-domain.js:1-12]`

---

## TAXII 2.1 Standard Implementation

OpenCTI implements the TAXII 2.1 specification, enabling clients to query subsets of the platform's knowledge graph via standardized collections organized through RESTful endpoints. TAXII collections encapsulate filtered views of STIX domain objects and relationships.

### Collection Entity Model

TAXII collections are stored as internal platform objects. Their configuration attributes govern data filtering, public sharing, and transformation behaviors:

| Attribute              | Type        | Description                                         |
|------------------------|-------------|-----------------------------------------------------|
| `name`                 | String      | Collection display name                             |
| `description`          | String      | Collection description                              |
| `filters`              | JSON String | Serialized FilterGroup defining collection scope    |
| `taxii_public`         | Boolean     | Indicates whether collection is accessible publicly |
| `taxii_public_user_id` | String (ID) | User ID employed for public evaluation              |
| `include_inferences`   | Boolean     | Whether to include rule-inferred knowledge          |
| `score_to_confidence`  | Boolean     | Maps indicator internal score to STIX confidence    |
| `authorized_members`   | Array       | Access control list with member IDs and rights      |

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:69-87]`, `[opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts:116-129]`

---

## Architecture and Data Flow

### TAXII Request Routing and Code Entities

The following diagram bridges the natural language concept of the TAXII request lifecycle to the underlying code entities in `httpTaxii.js` and domain modules.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["TAXII Client / TIP"] --> Discovery["Discovery & Root API"]
        Client --> CollectionAPI["Collection & Object Retrieval"]
        Client --> PushIngest["TAXII Push Ingestion"]
    end

    subgraph "Code Entity Space - opencti-graphql/src/http/httpTaxii.js"
        Discovery --> InitTaxiiApi["initTaxiiApi(app)<br/>Registers /taxii2/ routes"]
        CollectionAPI --> AuthCheck["checkAuthenticationFromRequest(req, res)<br/>Calls createAuthenticatedContext"]
        CollectionAPI --> ExtractUser["extractUserAndCollection(req, res, id)<br/>Evaluates taxii_public or resolves user"]
        PushIngest --> JsonMW["JsonTaxiiMiddleware<br/>Validates application/taxii+json or stix+json"]
        PushIngest --> PostRoute["app.post('/objects/')<br/>pushes bundle to queue via pushBundleToConnectorQueue"]
    end

    subgraph "Domain & Manager Space"
        ExtractUser --> FindColl["findById(taxiiContext, user, id)<br/>taxiiCollection-domain.js"]
        ExtractUser --> PublicUser["resolvePublicUser()<br/>dataSharing-utils.js"]
        PostRoute --> ScoreTrans["handleConfidenceToScoreTransformation()<br/>ingestionManager.ts"]
    end
```

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:46-163]`, `[opencti-platform/opencti-graphql/src/modules/dataSharing/taxiiCollection-domain.js:12-15]`

---

## REST API Endpoints and Headers

### TAXII 2.1 API Surface

OpenCTI exposes TAXII 2.1 endpoints initialized by `initTaxiiApi(app)` in `httpTaxii.js`:

| Endpoint Pattern                          | HTTP Method | Handler / Function            | Description                       |
|-----------------------------------------|-------------|------------------------------|---------------------------------|
| `${basePath}/taxii2/`                   | GET         | Discovery                    | TAXII server discovery endpoint |
| `${basePath}/taxii2/root/`              | GET         | Root                         | API root metadata (`100mb` max) |
| `${basePath}/taxii2/root/collections/`  | GET         | `restAllCollections`          | List all accessible collections |
| `${basePath}/taxii2/root/collections/:id/` | GET      | `restBuildCollection`         | Get collection metadata         |
| `${basePath}/taxii2/root/collections/:id/objects/` | GET | `restCollectionStix`       | Retrieve STIX objects (filtered)|
| `${basePath}/taxii2/root/collections/:id/manifest/` | GET | `restCollectionManifest`   | Get collection manifest         |
| `${basePath}/taxii2/root/collections/:id/objects/` | POST | TAXII Push Ingestion       | Receive inbound STIX bundles    |

Request content-types for POST endpoints are strictly validated against `TAXII_REQUEST_ALLOWED_CONTENT_TYPE`:
```javascript
const TAXII_REQUEST_ALLOWED_CONTENT_TYPE = ['application/taxii+json', 'application/vnd.oasis.stix+json'];
const TAXII_VERSION = '2.1';
const TAXII_RESPONSE_CONTENT_TYPE = `application/taxii+json;version=${TAXII_VERSION}`;
```
Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:26-36]`, `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:89-163]`

### Query Parameters for STIX Object Retrieval

The `/objects/` GET endpoint parses query parameters via Express (`query parser: extended`), handling parameters such as `added_after`, `limit`, `next`, and `match`:
```javascript
const rebuildParamsForObject = (id, req) => {
  const { added_after, limit, next, match = {} } = req.query;
  const { spec_version, version } = match;
  const argsMatch = { id, spec_version, version };
  return { added_after, limit, next, match: argsMatch };
};
```
Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:58-64]`, `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:107-111]`

---

## TAXII Push Ingestion and Score-to-Confidence Mapping

### Push Ingestion Pipeline

External TIPs or connectors can push STIX bundles into OpenCTI collections. The following diagram illustrates the execution flow from the HTTP layer down to the ingestion queue.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExternalClient["External TAXII Client"] --> HTTPPost["POST /collections/:id/objects"]
    end

    subgraph "Code Entity Space - httpTaxii.js"
        HTTPPost --> CheckContentType["isValidTaxiiPostContentType(req)<br/>Checks content-type & version 2.1"]
        CheckContentType --> CheckAuth["checkAuthenticationFromRequest(req, res)<br/>Requires TAXIIAPI capability"]
        CheckAuth --> ExtractColl["extractUserAndCollection(req, res, id)<br/>Retrieves collection entity"]
    end

    subgraph "Manager Entity Space - ingestionManager.ts"
        ExtractColl --> ScoreTransform["handleConfidenceToScoreTransformation()<br/>Converts confidence to x_opencti_score if needed"]
        ScoreTransform --> PushQueue["pushBundleToConnectorQueue()<br/>Enqueues bundle in RabbitMQ"]
    end
```

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:46-104]`, `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:18-24]`, `[opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts:72-86]`

### Score-to-Confidence Mapping

When `score_to_confidence` is configured on a collection:
- On outgoing **GET** requests, indicator scores (`x_opencti_score`) are mapped to STIX `confidence` values.
- On incoming **POST** push bundles, STIX `confidence` fields are mapped back to internal scores via `handleConfidenceToScoreTransformation`.

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:18]`, `[opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts:124]`

---

## Access Control and Authentication

### Authentication Requirements

1. **Authentication Middleware**: `checkAuthenticationFromRequest` invokes `createAuthenticatedContext`, setting `WWW-Authenticate: Basic, Bearer` headers on failure.
2. **Capability Check**: Authenticated users must possess the `TAXIIAPI` capability. If absent, a `ForbiddenAccess()` error is thrown.
3. **Public Collections**: If `taxii_public` is true on a collection, `extractUserAndCollection` bypasses explicit request credentials and resolves the designated `taxii_public_user_id` account, evaluating platform organization membership via `isUserInPlatformOrganization`.

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:46-87]`, `[opencti-platform/opencti-graphql/src/modules/user/user-domain.js:22]`

---

## Summary

OpenCTI's TAXII Collections module delivers a robust, secure implementation of the TAXII 2.1 standard. Through expressive REST routing in `httpTaxii.js`, comprehensive domain modeling in `taxiiCollection-domain.js`, and seamless ingestion queue integration, the platform facilitates interoperable threat intelligence exchange while enforcing granular access control and schema validation.

Sources: `[opencti-platform/opencti-graphql/src/http/httpTaxii.js:1-335]`, `[opencti-platform/opencti-graphql/src/modules/dataSharing/taxiiCollection-domain.js:1-20]`

---

# Page: Feeds and Stream Collections

# Feeds and Stream Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/Breadcrumbs.tsx](opencti-platform/opencti-front/src/components/Breadcrumbs.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneBlock.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneButton.tsx)
- [opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx](opencti-platform/opencti-front/src/private/components/common/danger_zone/DangerZoneChip.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRss.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionRssImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx](opencti-platform/opencti-front/src/private/components/data/IngestionTaxiis.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Sync.tsx](opencti-platform/opencti-front/src/private/components/data/Sync.tsx)
- [opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx](opencti-platform/opencti-front/src/private/components/data/SyncImport.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionCsv/IngestionCsvLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionJson/IngestionJsonLogsTab.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRss.graphql.ts)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssPopover.jsx)
- [opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx](opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx)
- [opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx](opencti-platform/opencti-front/src/private/components/integrations/feeds/FeedDetail.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx](opencti-platform/opencti-front/src/private/components/settings/exclusion_lists/ExclusionListsStatus.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexing.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfiguration.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingConfigurationAndMonitoring.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx](opencti-platform/opencti-front/src/private/components/settings/file_indexing/FileIndexingMonitoring.tsx)
- [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts](opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts)
- [opencti-platform/opencti-graphql/src/http/httpTaxii.js](opencti-platform/opencti-graphql/src/http/httpTaxii.js)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerPushToQueue.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-common.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-execution-identity.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-rss.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-collection-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.graphql)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii.ts)
- [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts](opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestion-execution-identity-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/ingestion/ingestionManager-json-executor-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/platformCrypto-database-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpAuthenticatedContext-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpLiveness-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpRollingFeed-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/http/httpServer-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-csv-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-json-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts](opencti-platform/opencti-graphql/tests/03-integration/10-modules/ingestion/ingestion-rss-resolver-test.ts)
- [opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts](opencti-platform/opencti-graphql/tests/30-httpTaxii/httpTaxii-test.ts)

</details>



## Overview

Feeds and Stream Collections serve as OpenCTI's primary mechanisms for automated data ingestion and live data distribution. They enable integration with external threat intelligence sources via standard protocols like TAXII, RSS, CSV, and JSON feeds, as well as live streaming of STIX objects.

- **CSV Rolling Feeds:** Export endpoints providing tabular, incremental data using a rolling time window for efficient updates [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-66]().
- **Stream Collections:** Real-time, filtered Server-Sent Events (SSE) streams delivering live STIX 2.1 data to connected clients or remote OpenCTI instances (Sync) [opencti-platform/opencti-front/src/private/components/data/Sync.tsx:1-120]().
- **Ingestion Manager:** A centralized service that automates ingestion from external TAXII servers, RSS feeds, CSV, and JSON sources, processing and dispatching data via connector queues [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:49-145]().
- **JSON Mapper and HTTP Client:** Utilities to map JSON structures to STIX objects and perform authenticated HTTP requests with credential management [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts:54-132]().

Sources: [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:1-145](), [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts:7-210](), [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:1-130]()

---

## Ingestion Manager

The `IngestionManager` is a key background service running on each API server node tasked with periodically executing data fetches from configured ingestion sources (`IngestionRss`, `IngestionTaxii`, `IngestionCsv`, `IngestionJson`). It uses a distributed lock (`master-lock`) to ensure only one instance executes ingestion tasks at a time across all running cluster nodes [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:10-53]().

- **Locking:** Uses `lockResources` with `INGESTION_MANAGER_KEY` to coordinate execution [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:10-53]().
- **Scheduling:** Tasks run asynchronously via `setIntervalAsync` on a configurable period (`INGESTION_MANAGER_SCHEDULE_TIME`) [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:6-45]().
- **Feed Execution Conditions:** Validated via `isMustExecuteIteration` and `shouldExecuteIngestion` to respect scheduling periods and minimum interval constraints [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:73-100]().

### Main Execution Flow

```mermaid
flowchart TD
  Start["IngestionManagerStart"]
  Lock["lockResources"]
  Loop["setIntervalAsync"]
  FetchIngestions["findAllIngestions"]
  CheckDue["isMustExecuteIteration"]
  ProcessRss["processRss"]
  ProcessTaxii["processTaxii"]
  ProcessCsv["processCsv"]
  ProcessJson["processJson"]
  PushToQueue["pushBundleToConnectorQueue"]

  Start --> Lock --> Loop
  Loop --> FetchIngestions --> CheckDue
  CheckDue -->|RSSFeed| ProcessRss --> PushToQueue
  CheckDue -->|TaxiiFeed| ProcessTaxii --> PushToQueue
  CheckDue -->|CsvFeed| ProcessCsv --> PushToQueue
  CheckDue -->|JsonFeed| ProcessJson --> PushToQueue
```
Sources: [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-145]()

---

## CSV Rolling Feeds and the CsvMapper

CSV feeds ingest tabular data from a specified URI, mapping rows into STIX Domain Objects via `CsvMapper` configurations.

- **Rolling Time Window:** Managed via `last_execution_date` and `current_state_hash` to pull incremental updates [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:50-140]().
- **CsvMapper Resolution:** Supports inline configurations or referenced entities of type `CsvMapper` [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:25-35]().
- **Data Bundling:** Utilizes `generateAndSendBundleProcess()` from `csv-bundler.ts` to parse rows, resolve neighbor links, and push resulting bundles to connector queues [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:32-44]().

### Data Flow in CSV Ingestion

```mermaid
graph TD
  CSV_Feed["IngestionCsvEntity"] --> HTTP_Client["getHttpClient"]
  HTTP_Client --> CSV_Content["RawCsvContent"]
  CSV_Content --> CsvMapperParser["parseCsvMapper"]
  CsvMapperParser --> StixMapping["generateAndSendBundleProcess"]
  StixMapping --> BundleQueue["pushBundleToConnectorQueue"]
  BundleQueue --> Worker["PythonWorker"]
```
Sources: [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:50-130](), [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:30-45]()

---

## Stream Collections: Live Data Distribution via SSE

Stream collections provide real-time event streaming using Server-Sent Events (SSE), backed by Redis Streams [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-26]().

### Core Components

| Component | Role / Class | Code Reference |
| --------- | ------------ | -------------- |
| **Sync Manager** | Frontend UI state and configuration | [opencti-platform/opencti-front/src/private/components/data/Sync.tsx:1-120]() |
| **Rolling Feed HTTP Handler** | Exports filtered CSV records for feeds | [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-180]() |
| **TAXII HTTP Handler** | Exposes TAXII 2.1 API collections | [opencti-platform/opencti-graphql/src/http/httpTaxii.js:106-163]() |

### Stream Collection Data Flow

```mermaid
sequenceDiagram
  participant Client as SseClient
  participant OpenCTI as GraphqlServer
  participant Redis as RedisEventBus
  participant Worker as PythonWorker

  Client->>OpenCTI: "Connects to SSE Stream"
  OpenCTI->>Redis: "Subscribes to Event Stream"
  Redis->>OpenCTI: "Streams STIX Events"
  OpenCTI->>Client: "Dispatches SSE Payload"
  Worker->>Redis: "Publishes New STIX Objects"
```
Sources: [opencti-platform/opencti-front/src/private/components/data/Sync.tsx:1-80](), [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:1-40]()

---

## TAXII 2.1 Ingestion

OpenCTI supports polling external TAXII 2.1 server collections and ingestion through secure endpoints.

- **Polling & Cursors:** Tracks state using `added_after_start` and `current_state_cursor` [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts:78-92]().
- **Authentication:** Supports `none`, `basic`, `bearer`, and `certificate` modes with encrypted credential storage [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts:49-56]().
- **Confidence Mapping:** Optional conversion from TAXII confidence scores to internal confidence metrics [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts:65-75]().

Sources: [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-taxii-domain.ts:1-149]()

---

## JSON Mapper and HTTP Client

### JSON Mapper

The JSON ingestion subsystem processes complex HTTP JSON responses by evaluating `jsonpath-plus` expressions against responses and applying `JsonMapper` transformations to produce valid STIX bundles [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts:16-56]().

### HTTP Client Utility

- Provided by `getHttpClient()` supporting customized Axios instances [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:14-15]().
- Automatically injects decrypted authentication headers and handles proxy/timeout settings (`DEFAULT_FEED_REQUEST_TIMEOUT`) [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts:52-132]().

Sources: [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts:1-132](), [opencti-platform/opencti-graphql/src/utils/http-client.ts:1-50]()

---

## Technical Architecture Diagrams

### Natural Language Space to Code Entity Space: Ingestion Subsystem

```mermaid
graph LR
  IngestionManager["IngestionManager (ingestionManager.ts)"] -->|PollsTaxii| TaxiiDomain["ingestionTaxiiAdd (ingestion-taxii-domain.ts)"]
  IngestionManager -->|PollsRss| RssDomain["findAllRssIngestion (ingestion-rss-domain.ts)"]
  IngestionManager -->|PollsCsv| CsvDomain["findAllCsvIngestion (ingestion-csv-domain.ts)"]
  IngestionManager -->|PollsJson| JsonDomain["executeJsonQuery (ingestion-json-domain.ts)"]
  CsvDomain -->|UsesMapper| CsvMapper["findCsvMapperById (csvMapper-domain.ts)"]
  JsonDomain -->|UsesMapper| JsonMapper["createJsonMapperFromConfiguration (jsonMapper-domain.ts)"]
  IngestionManager -->|Dispatches| Queue["pushBundleToConnectorQueue (ingestionManagerPushToQueue.ts)"]
```
Sources: [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:19-45](), [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-csv-domain.ts:25-66](), [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-json-domain.ts:30-40]()

### Natural Language Space to Code Entity Space: Rolling Feed and TAXII APIs

```mermaid
graph LR
  RollingFeedRouter["HttpRollingFeed (httpRollingFeed.ts)"] -->|ResolvesNeighbors| Neighbors["resolveNeighborsForFeed"]
  RollingFeedRouter -->|FetchesList| MiddlewareLoader["fullRelationsList (middleware-loader.ts)"]
  TaxiiRouter["HttpTaxiiApi (httpTaxii.js)"] -->|ExtractsCollection| TaxiiDomain["extractUserAndCollection"]
  TaxiiRouter -->|BuildsCollection| TaxiiDomainRest["restBuildCollection (taxiiCollection-domain.ts)"]
```
Sources: [opencti-platform/opencti-graphql/src/http/httpRollingFeed.ts:67-145](), [opencti-platform/opencti-graphql/src/http/httpTaxii.js:69-158]()

---

## Monitoring and Management Interfaces

- **CSV Feeds UI:** Managed via `IngestionCsv.tsx`, `IngestionCsvCreation.tsx`, and `IngestionCsvEdition.tsx` under `/dashboard/integrations/deployed?kind=csv` [opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx:33-175]().
- **Sync & Stream UI:** Configured through `SyncEdition.jsx` and related components [opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx:1-110]().

Sources: [opencti-platform/opencti-front/src/private/components/data/IngestionCsv.tsx:33-175](), [opencti-platform/opencti-front/src/private/components/data/sync/SyncEdition.jsx:85-172]()

---

# Summary

OpenCTI's feed and stream architecture coordinates automated external ingestion across RSS, TAXII, CSV, and JSON sources via the `IngestionManager`, applying strict scheduling rules, mappers, and secure HTTP clients. Concurrently, stream collections enable high-performance real-time data distribution over SSE and platform synchronization.

Sources: [opencti-platform/opencti-graphql/src/manager/ingestionManager.ts:50-145](), [opencti-platform/opencti-graphql/src/modules/ingestion/ingestion-types.ts:7-210]()

# End of "8.2 Feeds and Stream Collections"

---

# Page: Data Import Pipeline

# Data Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage/assets/container-add-entities.png](docs/docs/usage/assets/container-add-entities.png)
- [docs/docs/usage/assets/dashboard.png](docs/docs/usage/assets/dashboard.png)
- [docs/docs/usage/assets/investigation.png](docs/docs/usage/assets/investigation.png)
- [docs/docs/usage/assets/stix.png](docs/docs/usage/assets/stix.png)
- [docs/docs/usage/containers.md](docs/docs/usage/containers.md)
- [docs/docs/usage/deduplication.md](docs/docs/usage/deduplication.md)
- [docs/docs/usage/getting-started.md](docs/docs/usage/getting-started.md)
- [docs/docs/usage/nested.md](docs/docs/usage/nested.md)
- [opencti-platform/opencti-front/src/components/common/form/FormButtonContainer.tsx](opencti-platform/opencti-front/src/components/common/form/FormButtonContainer.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/GraphToolbarContentTools.tsx](opencti-platform/opencti-front/src/components/graph/components/GraphToolbarContentTools.tsx)
- [opencti-platform/opencti-front/src/components/graph/graph.types.ts](opencti-platform/opencti-front/src/components/graph/graph.types.ts)
- [opencti-platform/opencti-front/src/private/components/analyses/notes/StixCoreObjectOrStixCoreRelationshipNotes.tsx](opencti-platform/opencti-front/src/private/components/analyses/notes/StixCoreObjectOrStixCoreRelationshipNotes.tsx)
- [opencti-platform/opencti-front/src/private/components/common/bulk/utils/querySearchEntityByText.ts](opencti-platform/opencti-front/src/private/components/common/bulk/utils/querySearchEntityByText.ts)
- [opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx](opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx)
- [opencti-platform/opencti-front/src/private/components/common/files/LaunchImportDialog.tsx](opencti-platform/opencti-front/src/private/components/common/files/LaunchImportDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/draftWorkspace/DraftWorkspaceDialogCreation.tsx](opencti-platform/opencti-front/src/private/components/common/files/draftWorkspace/DraftWorkspaceDialogCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesFreeText.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesFreeText.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesToggleMode.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesToggleMode.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesUploader.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesUploader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFileContent.jsx](opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFileContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFilePopover.jsx](opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFilePopover.jsx)
- [opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFileToolbar.jsx](opencti-platform/opencti-front/src/private/components/common/files/workbench/WorkbenchFileToolbar.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExports.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExports.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExports.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExports.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectThreatKnowledge.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectThreatKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExports.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExports.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/CsvMapperTestDialog.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/CsvMapperTestDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/CsvMapperRepresentationForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/CsvMapperRepresentationForm.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/Representation.d.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/Representation.d.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/RepresentationUtils.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/RepresentationUtils.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/AttributeUtils.ts](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/AttributeUtils.ts)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributeRefForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributeRefForm.tsx)
- [opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributesForm.tsx](opencti-platform/opencti-front/src/private/components/data/csvMapper/representations/attributes/CsvMapperRepresentationAttributesForm.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftCreation.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExportCreation.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExports.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExports.jsx)
- [opencti-platform/opencti-front/src/private/components/settings/marking_definitions/markingDefinition.types.ts](opencti-platform/opencti-front/src/private/components/settings/marking_definitions/markingDefinition.types.ts)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/ToolBar.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/ToolBar.tsx)
- [opencti-platform/opencti-front/src/utils/Relation.test.ts](opencti-platform/opencti-front/src/utils/Relation.test.ts)
- [opencti-platform/opencti-front/src/utils/Relation.ts](opencti-platform/opencti-front/src/utils/Relation.ts)
- [opencti-platform/opencti-front/src/utils/defaultRepresentatives.ts](opencti-platform/opencti-front/src/utils/defaultRepresentatives.ts)
- [opencti-platform/opencti-front/src/utils/stixTypeUtils.ts](opencti-platform/opencti-front/src/utils/stixTypeUtils.ts)
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts](opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts)
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-domain.ts](opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-domain.ts)
- [opencti-platform/opencti-graphql/src/database/entity-representative.js](opencti-platform/opencti-graphql/src/database/entity-representative.js)
- [opencti-platform/opencti-graphql/src/domain/attribute-utils.ts](opencti-platform/opencti-graphql/src/domain/attribute-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-attributeUtils.ts](opencti-platform/opencti-graphql/src/modules/entitySetting/entitySetting-attributeUtils.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-resolvers.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-utils.ts](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/managerConfiguration/managerConfiguration-domain.ts](opencti-platform/opencti-graphql/src/modules/managerConfiguration/managerConfiguration-domain.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-bundler.ts](opencti-platform/opencti-graphql/src/parser/csv-bundler.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-mapper.ts](opencti-platform/opencti-graphql/src/parser/csv-mapper.ts)
- [opencti-platform/opencti-graphql/src/parser/csv-parser.ts](opencti-platform/opencti-graphql/src/parser/csv-parser.ts)
- [opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts](opencti-platform/opencti-graphql/src/schema/stixRefRelationship.ts)

</details>



## Purpose and Scope

The Data Import Pipeline is the core system responsible for ingesting, validating, and normalizing threat intelligence data into the OpenCTI platform. It supports asynchronous processing of STIX 2.1 bundles and raw CSV data, utilizing a distributed architecture with RabbitMQ workers and specialized parsers. This page documents the technical implementation of STIX bundle ingestion, bundle splitting, reference resolution, worker import via the `pycti` client, the CSV mapper/parser/bundler subsystem, the draft/workbench staging workflow, and the UI components facilitating manual file uploads and import management.

**Sources:**  
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:69-144]()  
- [opencti-platform/opencti-graphql/src/parser/csv-bundler.ts:1-172]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:46-103]()

---

## Import Pipeline Architecture

The import pipeline is designed to handle potentially large and complex threat intelligence inputs efficiently and reliably, separating import operations from the core synchronous GraphQL API. It supports both direct STIX bundle submission and CSV-based imports that require mapping and bundling into STIX.

### High-Level Import Flow Diagram

```mermaid
graph TB
  subgraph "Import Entry Points"
    UI["ImportFilesDialog.tsx (Front-end UI)"]
    CSV_CONN["importCsv-connector.ts (CSV Import Connector)"]
    EXT_CONN["OpenCTIConnectorHelper (External Connectors)"]
  end

  subgraph "Queue and Message Bus"
    RMQ["rabbitmq.ts (RabbitMQ Queues)"]
    WORK_MGR["work.ts (Work Management)"]
  end

  subgraph "Processing"
    CSV_BUNDLER["csv-bundler.ts (Bundle Generation)"]
    CSV_MAPPER["csv-mapper.ts (Mapping & Conversion)"]
    REF_RESOLVE["attribute-utils.ts (Reference Resolution)"]
  end

  subgraph "Target Storage"
    DRAFTS["DraftCreation.tsx (DraftWorkspace)"]
    LIVE_KB["Middleware Loader & Search Engine"]
  end

  UI -->|uploadAndAskJobImport| RMQ
  CSV_CONN -->|processCSVforWorkers| CSV_BUNDLER
  CSV_BUNDLER -->|csvMapperTest| CSV_MAPPER
  CSV_BUNDLER --> RMQ
  RMQ --> WORK_MGR
  WORK_MGR -->|If draftId present| DRAFTS
  WORK_MGR -->|Else| LIVE_KB
```

This architecture bridges the frontend interaction space with backend processing code entities, enabling scalable, asynchronous ingestion while supporting controlled validation workflows (drafts/workbenches) prior to final knowledge base integration.

**Sources:**  
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:69-144]()  
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:39-62]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:46-103]()

---

## STIX Bundle Import and Reference Resolution

The pipeline accepts STIX 2.1 bundles (JSON documents encapsulating threat data) either directly or after CSV-to-STIX transformation.

### Bundle Splitting and Reference Resolution

- Bundles are split into constituent STIX objects and relationships.
- The platform resolves references between entities using efficient lookup via `internalFindByIdsMapped` and related middleware loader functions.
- Deterministic ID generation is performed using UUIDv5 strategies combined with entity type and attribute inputs to prevent duplicate entity records.

### Key Functions and Classes

| Symbol | Location | Purpose |
|--------|----------|---------|
| `generateStandardId` | [opencti-platform/opencti-graphql/src/parser/csv-mapper.ts:1-157]() | Generates deterministic STIX IDs based on entity attributes ensuring consistency. |
| `internalFindByIdsMapped` | [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:1-146]() | Backend database lookup for internal objects by IDs for reference resolution. |
| `IDS_ATTRIBUTES` | [opencti-platform/opencti-graphql/src/domain/attribute-utils.ts:27-27]() | Array of attribute names used for tracking object identifiers and mappings. |

### Reference Resolution Diagram

```mermaid
graph LR
  RawInput["RawRecordInput"]
  IdGen["generateStandardId()"]
  StixId["StandardStixId (UUIDv5)"]
  AttrDef["AttributeDefinition"]
  InternalAttrs["INTERNAL_ATTRIBUTES"]
  RefAttrs["INTERNAL_REFS"]

  RawInput --> IdGen --> StixId
  StixId --> AttrDef
  AttrDef --> InternalAttrs
  AttrDef --> RefAttrs
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/domain/attribute-utils.ts:27-139]()  
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:1-146]()  
- [opencti-platform/opencti-graphql/src/parser/csv-mapper.ts:1-157]()

---

## CSV Mapper / Parser / Bundler Subsystem

CSV ingestion involves converting tabular rows into STIX objects using configurable mappers and a bundling process.

### CSV Mapper

- Defines a mapping configuration (`CsvMapperParsed`) mapping CSV columns to STIX entity attributes and relationships.
- Supports formatting values respecting attribute types (string, date, boolean, numeric).
- Validates completeness of required properties, including relationship constraints (`from`, `to`).
- Default values and multiple values are handled via `parseCsvMapperWithDefaultValues`.

### CSV Bundler

- Reads CSV files via streaming and processes lines in bulks (`BULK_LINE_PARSING_NUMBER`, default `5000`) to limit memory overhead [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:21-21]().
- Handles CSV headers or comment lines via `has_header` and `skipLineChar` in the mapper [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:103-112]().
- Uses `generateAndSendBundleProcess` to translate CSV lines into STIX bundles and push them to RabbitMQ [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:127-129]().
- Supports testing configurations interactively through `csvMapperTest` [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:39-62]().

### Key Functions and Data Flow

| Symbol | Location | Description |
|--------|----------|-------------|
| `processCSVforWorkers` | [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:69-144]() | Main orchestrator for CSV ingestion in worker mode; reads file chunks, parses lines, and triggers bundle generation. |
| `csvMapperTest` | [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:39-62]() | Test execution function for previewing mapped CSV test objects. |
| `parseCsvMapper` | [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:1-146]() | Parses and validates raw CSV mapper configuration structures. |

### CSV Ingestion Flow Diagram

```mermaid
graph TD
  FileStream["downloadFile(fileId)"]
  ReadLines["readline.createInterface (Bulk window)"]
  ValidateMapper["validateCsvMapper()"]
  BundleGen["generateAndSendBundleProcess()"]
  WorkerPush["Push STIX bundles to RabbitMQ"]

  FileStream --> ReadLines --> ValidateMapper --> BundleGen --> WorkerPush
```

**Sources:**  
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:35-144]()  
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:39-62]()  
- [opencti-platform/opencti-graphql/src/parser/csv-bundler.ts:1-172]()  

---

## Worker Import via `pycti`

- The Python worker system asynchronously consumes RabbitMQ queues (`push_` / `listen_`) to perform the actual creation and update of data in OpenCTI.
- Bundle processing requested by CSV ingestion or external connectors is dispatched through this architecture.
- The worker leverages the `pycti` client library for standardized integration, job tracking (`OpenCTIApiWork`), and import helpers (`opencti_stix2`).

**Sources:**  
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:6-19]()  

---

## Analyst Workbench (Legacy) and Draft Workspaces

OpenCTI provides staging areas for validation before actual data ingestion:

1. **Draft Workspaces (Current recommended):**  
   - Isolated containers allowing analysts to stage and validate data before merging.  
   - Managed by the `DraftWorkspace` entity and associated domain logic [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:8-9]().  
   - Imports can specify a `draftId` to route imported objects directly into the draft context [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:46-66]().  

2. **Analyst Workbench (Legacy):**  
   - A file-based staging area managed with pending files in MinIO and Elasticsearch.  
   - Deprecated in favor of draft workspaces but supported for legacy workflows.

### Draft Workspace Integration in UI

- **ImportFilesDialog.tsx**: Multi-step file import wizard supporting `draft` or `workbench` validation modes [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:112-122]().
- **ImportFilesOptions.tsx**: Renders form fields for draft names, descriptions, assignments, creators, and authorized members (`AuthorizedMembersField`) [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx:110-158]().

**Sources:**  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:1-130]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx:23-164]()  
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx:1-76]()  

---

## Import Files Dialog and User Interaction

The `ImportFilesDialog` React component orchestrates the user workflow for importing files into entities or globally.

- Supports uploading files via `ImportFilesUploader`, selecting import modes via `ImportFilesContext`, and configuring options via `ImportFilesOptions`.
- Uses Relay mutations such as `ImportFilesDialogGlobalMutation` and `ImportFilesDialogEntityMutation` [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:46-103]().

### ImportFilesDialog Code Entity Mapping

```mermaid
graph LR
  UIComponent["ImportFiles.tsx"]
  ContextProvider["ImportFilesProvider (ImportFilesContext.tsx)"]
  GlobalMut["uploadAndAskJobImport (ImportFilesDialogGlobalMutation)"]
  EntityMut["stixCoreObjectEdit.uploadAndAskJobImport (ImportFilesDialogEntityMutation)"]
  FileMgr["fileManagerAskJobImportMutation (FileManager.jsx)"]

  UIComponent --> ContextProvider
  ContextProvider --> GlobalMut
  ContextProvider --> EntityMut
  GlobalMut --> FileMgr
```

**Sources:**  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:1-124]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx:1-189]()  
- [opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx:49-70]()  

---

## Summary of Key Components and Interfaces

| Component / Function | File Location | Role / Description |
|---------------------|---------------|--------------------|
| `processCSVforWorkers` | [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:69-144]() | Main CSV processing function that reads bulk lines, validates, and triggers bundle generation |
| `csvMapperTest` | [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:39-62]() | Tests CSV mapper configurations against sample uploaded data |
| `ImportFiles` | [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:124-124]() | Main importing dialog component handling multi-step upload and configuration |
| `ImportFilesProvider` | [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx:189-192]() | React Context provider managing import state, guess MIME types, and query refs |
| `fileManagerAskJobImportMutation` | [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:1-273]() | GraphQL mutation for triggering job imports on files |

**Sources:**  
- [opencti-platform/opencti-graphql/src/connector/importCsv/importCsv-connector.ts:1-273]()  
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper-domain.ts:1-146]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx:1-124]()  
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx:1-259]()

---

# Page: Draft Workspaces

# Draft Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/app.tsx](opencti-platform/opencti-front/src/app.tsx)
- [opencti-platform/opencti-front/src/appRouterTransitions.test.tsx](opencti-platform/opencti-front/src/appRouterTransitions.test.tsx)
- [opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx](opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetDistributionList.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetDistributionList.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetListRelationships.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetListRelationships.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/dataTableHooks.ts](opencti-platform/opencti-front/src/components/dataGrid/dataTableHooks.ts)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceStixCoreObjects.jsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceStixCoreObjects.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRelationships.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftSightings.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftSightings.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/Drafts.tsx](opencti-platform/opencti-front/src/private/components/drafts/Drafts.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntitiesTable.tsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntitiesTable.tsx)
- [opencti-platform/opencti-front/src/private/components/pir/pir_knowledge/PirKnowledgeEntities.tsx](opencti-platform/opencti-front/src/private/components/pir/pir_knowledge/PirKnowledgeEntities.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganization.tsx](opencti-platform/opencti-front/src/private/components/settings/organizations/SettingsOrganization.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx)
- [opencti-platform/opencti-front/src/public/LoginRoot.tsx](opencti-platform/opencti-front/src/public/LoginRoot.tsx)
- [opencti-platform/opencti-front/src/public/PublicRoot.tsx](opencti-platform/opencti-front/src/public/PublicRoot.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-converter.ts](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-converter.ts)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-resolvers.ts](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-resolvers.ts)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-types.ts](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-types.ts)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql)
- [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.ts](opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.ts)
- [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts](opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts)

</details>



This page documents the **Draft Workspaces** subsystem of OpenCTI. Draft workspaces enable isolated creation, editing, and validation of threat intelligence data before merging into the live environment. The feature consists of backend draft-engine logic, utility modules, isolated draft indexing, extensive validation and approval workflows, and frontend views dedicated to managing and reviewing drafts.

---

## 1. Purpose and Scope

Draft Workspaces provide a mechanism to collaboratively prepare and validate threat intelligence data in isolation from the main knowledge base. Changes made inside drafts (add, update, delete) are tracked independently, enabling formal review and automated validation pipelines. Once validated, draft content can be merged back into the live data environment to ensure integrity and controlled updates.

The subsystem comprises:
- Backend draft engine and data loaders maintaining a dedicated draft index (`READ_INDEX_DRAFT_OBJECTS`) [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20]().
- Draft creation, retrieval, operations (`DRAFT_OPERATION_CREATE`, `DRAFT_OPERATION_UPDATE`, `DRAFT_OPERATION_DELETE`), and membership management [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:70]().
- Validation workflows with asynchronous work tracking for importing and error reporting [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:35-41]().
- Frontend React components for draft browsing, entities, relationships, sightings, and review interfaces [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-11]().
- UI context and routing to enter/exit draft mode with role-based access control [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:142-153]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20-70`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:35-41`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-153`

---

## 2. Backend Implementation Overview

### 2.1 Draft Workspace Core Domain

Implemented in `opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts`, the domain provides logic to:
- Load draft workspace entities via `findById()` and `checkAndReturnDraft()` and enforce access/validation [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:117-127]().
- Manage draft-specific filters and isolate queries on the draft Elasticsearch index [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20]().
- Handle draft operations including creation, editing, deletion, and membership rights validation [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:70]().
- Separate draft data paths from core data via `isDraftIndex()` checks and direct Elasticsearch queries to `READ_INDEX_DRAFT_OBJECTS` [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20]().
- Manage draft validation tasks and track validation errors and processing state [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:41]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20-127`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:41`

### 2.2 Draft Index and Isolation

The draft system isolates draft data in the Elasticsearch draft index (`READ_INDEX_DRAFT_OBJECTS`). Indexed objects include staged changes, ensuring:
- Draft queries (`draftWorkspaceEntities`, `draftWorkspaceRelationships`, etc.) query only the draft index [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:99-133]().
- Bulk operations and updates modify draft documents, leaving the main live index untouched [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:3-15]().
- Draft updates stage patches tracking `draft_operation` for subsequent merge or discard [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:18]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:18-133`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:3-15`

### 2.3 Draft Validation Workflows

Validation workflows leverage background tasks (`ENTITY_TYPE_WORK`) triggered from the draft domain [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:40](). The system records `validationWork` objects per draft to track:
- Processing, errors, and completion times [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:86-93]().
- Import expected vs. processed numbers [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:93-96]().
- Error messages and sequences for user review [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:97-102]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:40`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:86-102`

### 2.4 Access Control and Authorized Members

Authorized members control draft access. The subsystem:
- Uses `MemberAccessInput` and authorized members lists to specify view/edit permissions [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:42, 203]().
- Validates member access rights including admin, edit, and creator roles via `getAuthorizedMembers()` [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97]().
- Sanitizes authorized members input via `sanitizeAuthorizedMembers()` to avoid duplicates [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:133-147]().
- Validates that at least one member holds admin rights via `containsValidAdmin()` before critical operations [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:99-131]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:42, 203`
- `opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-147`

---

## 3. Frontend User Interface

The draft workspace UI is implemented in React using Relay for GraphQL data fetching, located in `opencti-front/src/private/components/drafts`:

### 3.1 Draft Root Component (`DraftRoot.tsx`)

The root component for a draft workspace:
- Loads draft workspace details using `draftRootQuery` [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:34-40]().
- Displays metadata, object counts, validation status, and workflow comments [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:43-110]().
- Manages switching into draft mode using `useSwitchDraft()` [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:142-152]().
- Polls for updates via an interval subscription every 10 seconds [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:32, 155-163]().

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:32-163`

### 3.2 Draft Entities, Relationships, and Sightings Views

Separate components provide paginated lists (`DraftEntities.tsx`, `DraftRelationships.tsx`, `DraftSightings.tsx`):
- Fetch data through paginated Relay queries scoped by `draftId` [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:56-79]().
- Implement filtering, searching, and sorting via `usePaginationLocalStorage` [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:160-168]().
- Expose draft version status (`draft_operation`) and object markings [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:28-36]().

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:28-180`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRelationships.tsx:128-189`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftSightings.tsx:216-240`

---

## 4. Data Flow and Interactions

### Architecture and Data Flow Diagram

```mermaid
graph TD
  subgraph Frontend["Frontend UI Space"]
    DraftRoot["DraftRoot.tsx"]
    DraftEntities["DraftEntities.tsx"]
    DraftRelationships["DraftRelationships.tsx"]
  end

  subgraph Backend["GraphQL Backend Space"]
    Domain["draftWorkspace-domain.ts"]
    Engine["draft-engine.ts"]
    AuthUtils["authorizedMembers.ts"]
  end

  subgraph Storage["Elasticsearch Storage Space"]
    DraftIndex["READ_INDEX_DRAFT_OBJECTS"]
    LiveIndex["Live Production Index"]
  end

  DraftRoot --> Domain
  DraftEntities --> Domain
  DraftRelationships --> Domain

  Domain --> Engine
  Domain --> AuthUtils
  Engine --> DraftIndex
  Domain -. "Validation & Merge" .-> LiveIndex
```

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-40`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:1-25`
- `opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97`

---

## 5. Component-to-Code Mapping

### System-to-Code Association Diagram

```mermaid
graph LR
  subgraph "User Action"
    UI["Draft Root View"]
  end

  subgraph "React Components"
    RootComp["DraftRoot.tsx"]
    EntitiesComp["DraftEntities.tsx"]
  end

  subgraph "Backend Resolvers & Domain"
    DomainFn["draftWorkspace-domain.ts"]
    FindById["findById()"]
    CheckDraft["checkAndReturnDraft()"]
  end

  subgraph "Database Engine"
    ESIndex["READ_INDEX_DRAFT_OBJECTS"]
  end

  UI --> RootComp
  UI --> EntitiesComp
  RootComp --> DomainFn
  EntitiesComp --> DomainFn
  DomainFn --> FindById
  DomainFn --> CheckDraft
  CheckDraft --> ESIndex
```

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:119-125`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:117-127`

---

## 6. Key Backend Classes and Functions

- **`findById(context, user, id)`**: Loads a draft workspace by ID from the store with user access checks [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:125-127]().
- **`checkAndReturnDraft(context, user, draftId)`**: Ensures a draft exists, otherwise throws a `FunctionalError` [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:117-123]().
- **`getAuthorizedMembers(context, user, entity)`**: Resolves authorized members and restrictions for a draft/container [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97]().
- **`sanitizeAuthorizedMembers(input)`**: Deduplicates and normalizes member access rules [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:133-147]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:117-127`
- `opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97, 133-147`

---

## 7. Frontend React Components and Hooks

- **`RootDraftComponent`**: Main container handling preloaded queries, timer polling intervals, and read-only versus active state switches [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:119-168]().
- **`useSwitchDraft`**: Hook managing entry and exit into the active draft context workspace [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:142]().
- **`DraftEntities`**: Renders data grids for staged entities and observables with pagination support [opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:127-188]().

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:119-168`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftEntities.tsx:127-188`

---

## 8. Draft UI Structure and Navigation

Draft workspace views are mounted under the routing structure:
```
/dashboard/data/import/draft/:draftId
```

| Tab | Sub-route Path | Description |
|---|---|---|
| Overview | `/overview` | Draft metadata summary and statistics |
| Entities | `/entities` | List and manage draft entities |
| Relationships | `/relationships` | List and manage draft relationships |
| Sightings | `/sightings` | List and manage draft sightings |

Sources:
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:170`

---

## 9. Summary

The **Draft Workspaces** subsystem in OpenCTI enables safe, isolated authoring and validation of STIX intelligence data:
- Backend draft engine manages data isolation with a dedicated draft Elasticsearch index (`READ_INDEX_DRAFT_OBJECTS`) [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20]().
- Robust validation and workflow integration supports staged approval processes [opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:35-41]().
- Access control enforces membership-based permissions inside drafts [opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97]().
- Frontend components provide views for browsing, editing, and reviewing drafts with real-time updates [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-11]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace-domain.ts:20`
- `opencti-platform/opencti-graphql/src/modules/draftWorkspace/draftWorkspace.graphql:35-41`
- `opencti-platform/opencti-graphql/src/utils/authorizedMembers.ts:54-97`
- `opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-11`

---

# Page: Export and Reporting

# Export and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/ExportButtons.test.tsx](opencti-platform/opencti-front/src/components/ExportButtons.test.tsx)
- [opencti-platform/opencti-front/src/components/PdfViewer.test.tsx](opencti-platform/opencti-front/src/components/PdfViewer.test.tsx)
- [opencti-platform/opencti-front/src/components/PdfViewer.tsx](opencti-platform/opencti-front/src/components/PdfViewer.tsx)
- [opencti-platform/opencti-front/src/components/common/form/FormButtonContainer.tsx](opencti-platform/opencti-front/src/components/common/form/FormButtonContainer.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/DashboardContent.tsx](opencti-platform/opencti-front/src/components/dashboard/DashboardContent.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/DashboardTimeFilters.tsx](opencti-platform/opencti-front/src/components/dashboard/DashboardTimeFilters.tsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetText.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetText.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx](opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx)
- [opencti-platform/opencti-front/src/private/components/common/files/LaunchImportDialog.tsx](opencti-platform/opencti-front/src/private/components/common/files/LaunchImportDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/draftWorkspace/DraftWorkspaceDialogCreation.tsx](opencti-platform/opencti-front/src/private/components/common/files/draftWorkspace/DraftWorkspaceDialogCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesContext.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesFreeText.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesFreeText.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesOptions.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesToggleMode.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesToggleMode.tsx)
- [opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesUploader.tsx](opencti-platform/opencti-front/src/private/components/common/files/import_files/ImportFilesUploader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx](opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFiles.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFiles.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExports.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExports.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExports.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExports.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectThreatKnowledge.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectThreatKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExports.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExports.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportsContent.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectsExportsContent.jsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftCreation.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExportCreation.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExportCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExports.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservablesExports.jsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/dashboards/CustomDashboard.tsx](opencti-platform/opencti-front/src/private/components/workspaces/dashboards/CustomDashboard.tsx)
- [opencti-platform/opencti-front/src/utils/Image.test.ts](opencti-platform/opencti-front/src/utils/Image.test.ts)
- [opencti-platform/opencti-front/src/utils/Image.ts](opencti-platform/opencti-front/src/utils/Image.ts)
- [opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.test.ts](opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.test.ts)
- [opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts](opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts)
- [opencti-platform/opencti-front/src/utils/htmlToPdf/utils/pdfTableWidth.test.ts](opencti-platform/opencti-front/src/utils/htmlToPdf/utils/pdfTableWidth.test.ts)
- [opencti-platform/opencti-front/src/utils/htmlToPdf/utils/pdfTableWidth.ts](opencti-platform/opencti-front/src/utils/htmlToPdf/utils/pdfTableWidth.ts)
- [opencti-platform/opencti-graphql/src/database/smtp.js](opencti-platform/opencti-graphql/src/database/smtp.js)
- [opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts](opencti-platform/opencti-graphql/src/modules/auth/auth-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql](opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList.graphql)
- [opencti-platform/opencti-graphql/src/utils/email.ts](opencti-platform/opencti-graphql/src/utils/email.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/smtp-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/disseminationList/disseminationList-domain-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/email-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/user-domain-test.ts)

</details>



This section documents the comprehensive export and reporting capabilities within OpenCTI, covering export creation flows for various formats (CSV, STIX, PDF), export connector integrations, file export forms, HTML-to-PDF transformation, fintel (intelligence) templates, and the dissemination of generated files. The documentation explains the technical implementation, data flows, key functions and classes, and augmented workflows with diagrams to bridge the natural language domain and specific code entities.

---

## 1. Overview and Purpose

OpenCTI facilitates exporting threat intelligence data into multiple standardized formats (e.g., CSV, STIX, PDF) and managing these files via connectors and internal templates. Exports can be created directly from threat entities, managed through export connectors, or generated via fintel templates which enable customizable reporting layouts.

The export and reporting subsystem integrates tightly with the frontend UI for user interactions, the backend GraphQL API, and connector services which handle distribution or external integration.

---

## 2. Export Creation Flows (CSV / STIX / PDF)

### 2.1 Supported Export Formats and Types

OpenCTI supports exporting data in multiple formats:

- **CSV**: For spreadsheet-friendly export.
- **STIX**: JSON-based threat intelligence standard format.
- **PDF**: For document-style reports, which can be built from HTML or templates.
- **Markdown/HTML**: Internal intermediate formats supporting PDF generation.
- **AI-generated content**: Integration for AI-assisted export content enhancement.

These formats are selectable in the export forms.

---

### 2.2 Export Triggers and Workflow

Export creation is initiated mainly through user interactions in the frontend on a given STIX Core Object (SCO), Domain Object, or container entity. The flow is as follows:

1. **User selects Export in UI:** The user starts an export via UI buttons or menus, opening an export dialog form (`StixCoreObjectFileExportForm`) to configure parameters: format, connector, template, file markings, etc. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:1-76]()

2. **Export Request Mutation:** Upon submission, the client sends a GraphQL mutation (`exportAsk` mutation) to the backend with export parameters such as format, type, and marking selections. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx:78-104]()

3. **Backend Processing:** The backend initiates a background job to process the export request:

   - For CSV/STIX, data is serialized accordingly.
   - For PDF, HTML content is rendered or template applied.
   - It leverages internal utilities, e.g., `htmlToPdf` for HTML-to-PDF rendering. [opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts:71-110]()
   
4. **File Creation:** The processed export file is saved in the MinIO/S3-backed file storage and linked to the STIX object as an export file.

5. **Export Connectors/Dissemination:** If configured, export connectors can further disseminate or transmit the export files to external systems.

This process involves usage tracking statuses like `uploadStatus` on files, error messaging, and supports cross-referencing marking restrictions.

---

## 3. Export Connectors

Export connectors define the possible external handlers for export files, such as pushing the file to another system or service. Connectors have the following characteristics:

- Defined with `id`, `name`, `active` flags, and scopes defining supported mime-types or export formats. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:135-142]()
- Filtered in the UI per scope and availability. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx:106-120]()
- Selection in the export form binds the requested export to a specific connector. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:58-61]()

The frontend queries export connectors via the GraphQL query (`connectorsForExport`) attached to STIX objects to build the selectable list. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:40-143]()

---

## 4. File Export Forms and Frontend Components

### 4.1 Main Export Form

- Implemented by **`StixCoreObjectFileExportForm`** React component. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:116-129]()
- Provides stepwise UI for selecting:
  - Connector to use.
  - Export format (CSV, STIX JSON, PDF).
  - File origin or template.
  - Markings to apply.
  - Optional fintel report design templates.
- Integrates validation via `Yup` schemas. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:155-167]()
- Supports AI-assisted enhancements (`askAi` feature). [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:88]()
- Uses icons representing export types/formats for clarity. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:92-114]()
- Tracks state like selected connector, template, file markings, and options like cover page include. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:58-71]()

### 4.2 File Options and Template Selection

- File selections include imported files (`importFiles`), exports (`exportFiles`), and files generated from fintel templates (`filesFromTemplate`). [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:56-124]()
- Templates provide customizable report designs. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:96-103]()
- Templates and files are organized and sorted by last modification date.
- Templates may specify cover/back page defaults. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:52-56]()

### 4.3 Form Submission and Handling

- On submit, the form calls `fileManagerExportMutation` to request export creation. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:20-20]()
- UI reacts with file export status messages and errors.
- Handles file naming conventions, optionally normalizing entity names and date-time stamps in exported filenames. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:36-36]()

Sources:
- `opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:1-129`
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:40-143`

---

## 5. HTML-to-PDF Generation

OpenCTI supports generating PDFs from HTML content, including rich formatted reports:

- The utility function `htmlToPdf` (and `htmlToPdfReport`) converts HTML content or templates into PDF blobs. [opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts:71-110]()
- Behind the scenes, browser or server-side rendering libraries produce clean PDFs.
- Supported MIME types for source content include `'text/html'` and `'text/markdown'`.
- This function is used internally by export commands, including built-in connectors for HTML-to-PDF.

Sources:
- `opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts:1-110`

---

## 6. Fintel Templates and Their Role

Fintel templates are pre-configured report layouts enabling:

- Inclusion of cover and back pages by default or optionally. [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:52-56]()
- Consistent styling and branding for reports.
- Reuse across exports with options to customize design on export form.

Templates are loaded as part of the export page's GraphQL query for containers or reports, and users can select them on the export form. Generated files may be marked with the fintel template ID in metadata for tracking. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:61-64]()

Sources:
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:96-124`

---

## 7. Dissemination of Exported Files

- Exported files, especially PDFs, may be further disseminated through specific UI components such as `StixCoreObjectContentFilesDissemination`. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx:18-18]()
- Dissemination involves pushing files to other systems or sharing with authorized members via background operations (`sendDisseminationEmail`). [opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts:61-127]()
- Access control and marking restrictions apply to dissemination.
- Distribution actions are authorized only for users with permissions (`KNOWLEDGE_KNDISSEMINATION`). [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx:146-160]()
- File lists in the frontend provide action buttons to disseminate or delete files. [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx:130-178]()

Sources:
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesList.tsx:130-178`
- `opencti-platform/opencti-graphql/src/modules/disseminationList/disseminationList-domain.ts:61-127`

---

## 8. Key Classes, Functions, and Components

| Name | Role and Description | File Reference |
|---|---|---|
| `StixCoreObjectFileExportForm` | React form component managing export configuration inputs, validations, and submission. | `StixCoreObjectFileExportForm.tsx` [1-167]() |
| `StixCoreObjectFileExportComponent` | Container component loading export connectors and entity data, rendering export form UI and handling state. | `StixCoreObjectFileExport.tsx` [161-215]() |
| `fileManagerExportMutation` | GraphQL mutation to request export creation on backend. | `FileManager.jsx` [103-129]() |
| `htmlToPdf` / `htmlToPdfReport` | Utility functions transforming HTML or markdown content into PDF files. | `htmlToPdf/htmlToPdf.ts` [71-110]() |
| `StixCoreObjectContentFilesList` | Component listing export/import files with actions to delete or disseminate. | `StixCoreObjectContentFilesList.tsx` [69-178]() |
| `scopesConn` | Helper to map connectors per scope for UI filtering. | `StixCoreObjectFilesAndHistory.jsx` [106-120]() |
| `exportAsk` mutation | GraphQL mutation requesting creation of an export file for a STIX Domain Object. | `StixCoreObjectFilesAndHistory.jsx` [78-104]() |
| `fintelTemplates` GraphQL fragment | Represents report templates selectable in export UI. | `StixCoreObjectFileExport.tsx` [96-104]() |

Sources:
- `opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:1-167`
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:96-215`
- `opencti-platform/opencti-front/src/private/components/common/files/FileManager.jsx:103-129`
- `opencti-platform/opencti-front/src/utils/htmlToPdf/htmlToPdf.ts:71-110`

---

## 9. Data Flow Diagram: Export Creation

```mermaid
flowchart TD
  User["User selects Export in UI"]
  ExportForm[/"StixCoreObjectFileExportForm Component"/]
  ExportMutation["GraphQL exportAsk Mutation"]
  Backend["Backend Export Handler\n(serialization, templates, PDF generation)"]
  Storage["MinIO File Storage"]
  ExportFile["Export File linked to STIX Object"]
  ExportConnector["Export Connector\n(optional dissemination)"]
  
  User --> ExportForm
  ExportForm --> ExportMutation
  ExportMutation --> Backend
  Backend --> Storage
  Storage --> ExportFile
  ExportFile -->|Trigger| ExportConnector
```

Sources:
- `opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:1-76`
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFilesAndHistory.jsx:78-104`

---

## 10. Component-Entity-Algorithm Mapping Diagram

This diagram relates UI components, backend mutations, and export connectors handling:

```mermaid
graph LR
  SCO["StixCoreObject"]
  FileExportForm["StixCoreObjectFileExportForm"]
  ExportMutation["exportAsk Mutation (GraphQL)"]
  BackendProcessor["Export Processing Logic"]
  FileStorage["MinIO File Storage"]
  ExportConnector["Export Connectors\n(connectorsForExport)"]
  DisseminationUI["File Dissemination UI\n(StixCoreObjectContentFilesDissemination)"]
  
  SCO --> FileExportForm
  FileExportForm --> ExportMutation
  ExportMutation --> BackendProcessor
  BackendProcessor --> FileStorage
  FileStorage --> ExportConnector
  ExportConnector --> DisseminationUI
```

Sources:
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:40-143`
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentFilesDissemination.tsx`

---

## 11. Reporting and AI Integration

- OpenCTI features AI-assisted content generation in export forms via `TextFieldAskAI` and response dialogs. [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx]()
- Users can request operations on report text such as summarization, tone change, spelling corrections before exporting.
- Integrates with AI agents or backend transformations to enrich generated reports.

Sources:
- `opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx`

---

## 12. Summary

The Export and Reporting subsystem in OpenCTI offers flexible, multi-format export workflows integrated with user-friendly forms, backend processing, and external connector dissemination capabilities. It supports advanced PDF generation from HTML/Markdown and templating with fintel templates. The full export lifecycle is managed from frontend UI forms through GraphQL mutations, backend job handlers, and eventual file storage and distribution.

Sources:
- `opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.tsx:1-167`
- `opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.tsx:1-215`

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-python/docs/make.bat](client-python/docs/make.bat)
- [client-python/pycti/__init__.py](client-python/pycti/__init__.py)
- [client-python/pycti/entities/opencti_audit.py](client-python/pycti/entities/opencti_audit.py)
- [client-python/pycti/entities/opencti_log.py](client-python/pycti/entities/opencti_log.py)
- [opencti-platform/opencti-front/package.json](opencti-platform/opencti-front/package.json)
- [opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json](opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json)
- [opencti-platform/opencti-front/src/app.tsx](opencti-platform/opencti-front/src/app.tsx)
- [opencti-platform/opencti-front/src/appRouterTransitions.test.tsx](opencti-platform/opencti-front/src/appRouterTransitions.test.tsx)
- [opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx](opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts)
- [opencti-platform/opencti-front/yarn.lock](opencti-platform/opencti-front/yarn.lock)
- [opencti-platform/opencti-graphql/package.json](opencti-platform/opencti-graphql/package.json)
- [opencti-platform/opencti-graphql/src/python/requirements.txt](opencti-platform/opencti-graphql/src/python/requirements.txt)
- [opencti-platform/opencti-graphql/yarn.lock](opencti-platform/opencti-graphql/yarn.lock)
- [opencti-worker/config.yml.sample](opencti-worker/config.yml.sample)
- [opencti-worker/requirements.txt](opencti-worker/requirements.txt)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a high-level overview of the OpenCTI frontend architecture. It covers the React-based client implementation, Relay GraphQL integration, UI component system, state management, and the design system migration. The frontend is responsible for rendering the user interface, managing client-side state, and interacting securely and efficiently with the backend GraphQL API.

For detailed technical insights into individual parts, this page links to child pages covering application structure and Relay [Application Structure and Relay](#9.1), the UI component system [UI Component System](#9.2), filtering and search [Filtering and Search](#9.3), AI features [AI Features and Integrations](#9.4), entity views and knowledge navigation [Entity Views and Knowledge Navigation](#9.5), graph visualization [Graph Visualization and Investigations](#9.6), dashboards and widgets [Dashboards and Widgets](#9.7), and the design system migration [Design System Migration (FDS) and Dynamic Forms](#9.8).

Sources: [opencti-platform/opencti-front/package.json:1-35]()

---

## Technology Stack and Application Structure

The OpenCTI frontend is organized as a modern Single Page Application (SPA) built with React. It employs Vite as the build and development server for fast iteration and efficient bundling. Relay is integrated as the core GraphQL client for declarative data fetching, enabling complex queries and cache consistency. Material-UI (MUI) and the Filigran Design System (FDS) are used extensively as the UI library, providing theming, layout, and accessible components, while React Router handles client-side routing.

Key architectural highlights include:
- **React** for component-based UI construction, lifecycle management, and declarative rendering [opencti-platform/opencti-front/package.json:99-105]().
- **Relay** environment providing a normalized GraphQL store, query/mutation handling, and subscription support [opencti-platform/opencti-front/package.json:116-125]().
- **Vite** build tool configured for environment variables, backend proxying, and plugin support including React and Relay [opencti-platform/opencti-front/vite.config.ts:1-91]().
- **Material-UI & Filigran Design System** themes with custom light and dark appearances, integrating a design system for consistent visual language [opencti-platform/opencti-front/package.json:44-56]().
- **Routing setup** in `App.tsx` manages authentication boundaries, navigation bars, and lazy-loaded routes for entity pages, dashboards, search, and settings [opencti-platform/opencti-front/src/app.tsx:1-38]().

Sources: [opencti-platform/opencti-front/package.json:39-136](), [opencti-platform/opencti-front/src/app.tsx:1-38]()

---

## Relay GraphQL Client Architecture

The frontend uses Relay for GraphQL data management, enabling declarative queries, normalized cache, and efficient updates.

### Relay Environment Overview

```mermaid
graph TB
    subgraph "React Application Layer"
        Frontend["front.tsx"] --> RelayProv["RelayEnvironmentProvider"]
    end

    subgraph "Relay Core"
        RelayProv --> RelayEnv["Relay Environment (environment.ts)"]
        RelayEnv --> Store["Normalized GraphQL Store"]
        RelayEnv --> Network["Network Layer"]
    end

    subgraph "Transport Layer"
        Network --> Fetch["GraphQL Fetch (Queries & Mutations)"]
        Network --> Subs["Subscriptions (aiBus / SSE)"]
    end

    Fetch --> BackendAPI["/graphql API"]
    Subs --> EventStream["/stream SSE"]
```

For details on the Relay environment and app routing, see [Application Structure and Relay](#9.1).

Sources: [opencti-platform/opencti-front/src/front.tsx:1-40](), [opencti-platform/opencti-front/src/app.tsx:1-38]()

---

## UI Component System and Theming

The UI is composed of a rich component library built on Material-UI and the Filigran Design System, with two primary themes: `ThemeLight` and `ThemeDark`. These themes define standardized colors, typography, spacing, and critical severity colors used throughout the app for consistent risk visualization.

For detailed component system documentation, see [UI Component System](#9.2). For details on migrating components to FDS, see [Design System Migration (FDS) and Dynamic Forms](#9.8).

Sources: [opencti-platform/opencti-front/package.json:44-56]()

---

## Frontend State Management and URL Synchronization

State management in OpenCTI's frontend primarily leverages React hooks combined with Relay's data store and local storage for UI parameters persistence. The utility modules handle converting complex UI state (like filters, pagination, sorting) into URL search parameters for shareable views and persistent browser local storage.

Sources: [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-40]()

---

## Filtering, Search, and AI Features

OpenCTI implements an advanced filtering engine centered around `FilterGroup` syntax, allowing composable, nested filters on entity properties. The search components integrate directly with Relay to efficiently refetch data on filter or text input changes, complemented by Natural Language Query (NLQ) search and the Ask Ariane AI subsystem.

For comprehensive coverage of filtering, search syntax, and AI-powered search, see [Filtering and Search](#9.3) and [AI Features and Integrations](#9.4).

Sources: [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx:1-40]()

---

## Bridging Natural Language Concepts to Code Entities

### Diagram: Frontend Concept to Code Implementation Mapping

```mermaid
graph LR
    subgraph "Navigation & Layout"
        Nav["Navigation Bar"] --- LeftBar["src/private/components/nav/LeftBar.jsx"]
        Header["Top Bar & Search"] --- IndexRoot["src/private/Index.tsx"]
        SearchComp["Search Components"] --- Search["src/private/components/Search.tsx"]
    end

    subgraph "Theming & Styling"
        ThemeProvider["AppThemeProvider"] --- ThemeLight["ThemeLight.ts"]
        ThemeProvider --- ThemeDark["ThemeDark.ts"]
        ThemeProvider --- designSystem["designSystem Palette"]
    end

    subgraph "State Management & Routing"
        ListParams["ListParameters Utilities"] --- ListParamsFile["src/utils/ListParameters.js"]
        Routing["React Router"] --- AppTsx["src/app.tsx"]
    end

    subgraph "GraphQL & Data"
        RelayEnv["Relay Environment"] --- environmentTs["src/relay/environment.ts"]
        Queries["GraphQL Queries & Fragments"] --- SearchFragment["Search.tsx Fragments & Queries"]
    end

    subgraph "AI Features"
        AskAriane["Ask Ariane Chatbot"] --- AskBtn["AskArianeButton.tsx"]
        AskPanel["AskArianePanel.tsx"] --- AiBus["aiBus GraphQL Streams"]
        TextFieldAI["TextFieldAskAI"] --- TextFieldAskAIFile["TextFieldAskAI.tsx"]
        ResponseDialog["ResponseDialog.tsx"]
    end

    subgraph "Build & Dev Tools"
        ViteConfig["vite.config.ts"] --- FrontTsx["front.tsx"]
    end
```

Sources: [opencti-platform/opencti-front/src/app.tsx:1-38](), [opencti-platform/opencti-front/vite.config.ts:1-91]()

---

## Links to Child Pages

| Child Page | Description |
|------------|-------------|
| [Application Structure and Relay](#9.1) | React app setup, routing, Relay environment, i18n pipeline |
| [UI Component System](#9.2) | Component library, theming, navigation bars, data tables, drawers |
| [Filtering and Search](#9.3) | Filter syntax, search hooks, filter chips, stix-testers, NLQ search |
| [AI Features and Integrations](#9.4) | Ask Ariane chatbot, AI text field actions, streaming, backend integration |
| [Entity Views and Knowledge Navigation](#9.5) | Per-entity root/tab structures, overview/edit forms, panels |
| [Graph Visualization and Investigations](#9.6) | Graph components, parsers, toolbars, attack pattern matrices |
| [Dashboards and Widgets](#9.7) | Custom dashboards, widget configuration, public dashboards |
| [Design System Migration (FDS) and Dynamic Forms](#9.8) | FDS migration tooling, conformity checks, and dynamic form builder |

Sources: [opencti-platform/opencti-front/package.json:1-35]()

---

# Page: Application Structure and Relay

# Application Structure and Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/lang/front/de.json](opencti-platform/opencti-front/lang/front/de.json)
- [opencti-platform/opencti-front/lang/front/en.json](opencti-platform/opencti-front/lang/front/en.json)
- [opencti-platform/opencti-front/lang/front/es.json](opencti-platform/opencti-front/lang/front/es.json)
- [opencti-platform/opencti-front/lang/front/fr.json](opencti-platform/opencti-front/lang/front/fr.json)
- [opencti-platform/opencti-front/lang/front/it.json](opencti-platform/opencti-front/lang/front/it.json)
- [opencti-platform/opencti-front/lang/front/ja.json](opencti-platform/opencti-front/lang/front/ja.json)
- [opencti-platform/opencti-front/lang/front/ko.json](opencti-platform/opencti-front/lang/front/ko.json)
- [opencti-platform/opencti-front/lang/front/ru.json](opencti-platform/opencti-front/lang/front/ru.json)
- [opencti-platform/opencti-front/lang/front/zh.json](opencti-platform/opencti-front/lang/front/zh.json)
- [opencti-platform/opencti-front/src/app.tsx](opencti-platform/opencti-front/src/app.tsx)
- [opencti-platform/opencti-front/src/appRouterTransitions.test.tsx](opencti-platform/opencti-front/src/appRouterTransitions.test.tsx)
- [opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx](opencti-platform/opencti-front/src/components/SlugRedirectHandler.tsx)
- [opencti-platform/opencti-front/src/private/Index.tsx](opencti-platform/opencti-front/src/private/Index.tsx)
- [opencti-platform/opencti-front/src/private/Root.tsx](opencti-platform/opencti-front/src/private/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/AuthBoundary.jsx](opencti-platform/opencti-front/src/private/components/AuthBoundary.jsx)
- [opencti-platform/opencti-front/src/private/components/Error.jsx](opencti-platform/opencti-front/src/private/components/Error.jsx)
- [opencti-platform/opencti-front/src/private/components/RootSearch.tsx](opencti-platform/opencti-front/src/private/components/RootSearch.tsx)
- [opencti-platform/opencti-front/src/private/components/Search.tsx](opencti-platform/opencti-front/src/private/components/Search.tsx)
- [opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx](opencti-platform/opencti-front/src/private/components/TimeoutLock.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/Opinion.jsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/Opinion.jsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/AddSoftwares.jsx](opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/AddSoftwares.jsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/AddSoftwaresLines.jsx](opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/AddSoftwaresLines.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/CaseIncidents.tsx](opencti-platform/opencti-front/src/private/components/cases/CaseIncidents.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/CaseRfis.tsx](opencti-platform/opencti-front/src/private/components/cases/CaseRfis.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/CaseRfts.tsx](opencti-platform/opencti-front/src/private/components/cases/CaseRfts.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/Feedbacks.tsx](opencti-platform/opencti-front/src/private/components/cases/Feedbacks.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/Tasks.tsx](opencti-platform/opencti-front/src/private/components/cases/Tasks.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCyberObservables.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCyberObservables.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjects.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjects.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjectsLines.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjectsLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectsOrStixRelationships.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectsOrStixRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectsOrStixRelationshipsLines.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectsOrStixRelationshipsLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectContentHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectTabsBox.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Entities.tsx](opencti-platform/opencti-front/src/private/components/data/Entities.tsx)
- [opencti-platform/opencti-front/src/private/components/data/Relationships.tsx](opencti-platform/opencti-front/src/private/components/data/Relationships.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftRoot.tsx)
- [opencti-platform/opencti-front/src/private/components/events/Incidents.tsx](opencti-platform/opencti-front/src/private/components/events/Incidents.tsx)
- [opencti-platform/opencti-front/src/private/components/events/ObservedDatas.tsx](opencti-platform/opencti-front/src/private/components/events/ObservedDatas.tsx)
- [opencti-platform/opencti-front/src/private/components/events/StixSightingRelationships.tsx](opencti-platform/opencti-front/src/private/components/events/StixSightingRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/events/incidents/IncidentLine.tsx](opencti-platform/opencti-front/src/private/components/events/incidents/IncidentLine.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/StixCyberObservables.tsx](opencti-platform/opencti-front/src/private/components/observations/StixCyberObservables.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorAddObservablesLines.jsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorAddObservablesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/search/SearchContainerQuery.tsx](opencti-platform/opencti-front/src/private/components/search/SearchContainerQuery.tsx)
- [opencti-platform/opencti-front/src/private/components/search/SearchIndexedFiles.tsx](opencti-platform/opencti-front/src/private/components/search/SearchIndexedFiles.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/decay/DecayRules.tsx](opencti-platform/opencti-front/src/private/components/settings/decay/DecayRules.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/SubTypeMenu.tsx)
- [opencti-platform/opencti-front/src/schema/relay.schema.graphql](opencti-platform/opencti-front/src/schema/relay.schema.graphql)
- [opencti-platform/opencti-front/src/utils/ListParameters.js](opencti-platform/opencti-front/src/utils/ListParameters.js)
- [opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts](opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.test.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts](opencti-platform/opencti-front/src/utils/hooks/useSplatLessBasePath.ts)
- [opencti-platform/opencti-front/src/utils/utils.test.ts](opencti-platform/opencti-front/src/utils/utils.test.ts)
- [opencti-platform/opencti-front/src/utils/utils.ts](opencti-platform/opencti-front/src/utils/utils.ts)
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql](opencti-platform/opencti-graphql/config/schema/opencti.graphql)
- [opencti-platform/opencti-graphql/src/database/session.js](opencti-platform/opencti-graphql/src/database/session.js)
- [opencti-platform/opencti-graphql/src/database/sessionStore-memory.js](opencti-platform/opencti-graphql/src/database/sessionStore-memory.js)
- [opencti-platform/opencti-graphql/src/database/sessionStore-redis.js](opencti-platform/opencti-graphql/src/database/sessionStore-redis.js)
- [opencti-platform/opencti-graphql/src/domain/settings.js](opencti-platform/opencti-graphql/src/domain/settings.js)
- [opencti-platform/opencti-graphql/src/generated/graphql.ts](opencti-platform/opencti-graphql/src/generated/graphql.ts)
- [opencti-platform/opencti-graphql/src/resolvers/settings.js](opencti-platform/opencti-graphql/src/resolvers/settings.js)

</details>



## Purpose and Scope

This document describes the frontend application structure of the OpenCTI platform, located in the `opencti-platform/opencti-front` directory [opencti-platform/opencti-front/package.json:1-200](). It details the React application setup, Vite configuration for development and build, Relay environment initialization for GraphQL data fetching, and the overall integration of data flow and state management. The page covers the key components responsible for initializing the platform UI, the routing system (`app.tsx`, `Index.tsx`, `Root.tsx`), user context, persistence mechanisms for list parameters via local storage, and the i18n localization pipeline.

---

## Frontend Technology Stack

OpenCTI's frontend is a single-page application utilizing core modern libraries and build systems:

| Technology | Version | Purpose | Code Citation |
|------------|---------|---------|---------------|
| **React** | 19.0.0 | Core UI framework | [opencti-platform/opencti-front/package.json:111]() |
| **Relay** | 18.2.0 | GraphQL client managing queries, mutations, and caching | [opencti-platform/opencti-front/package.json:117-121]() |
| **Vite** | 6.0.11 | Development server and optimized build tooling | [opencti-platform/opencti-front/package.json:177]() |
| **TypeScript** | 5.7.3 | Static type checking | [opencti-platform/opencti-front/package.json:176]() |
| **MUI** | 6.4.1 | Material UI components and theming | [opencti-platform/opencti-front/package.json:73-107]() |

Sources: [opencti-platform/opencti-front/package.json:1-200]()

---

## Build Process and Environment Configuration

### Vite Configuration

The `vite.config.mts` file defines the frontend build and development environment:
- Defines path aliases (e.g., `@components` mapped to `src/private/components` and `@common` mapped to `src/components/common`) for modular imports [opencti-platform/opencti-front/vite.config.mts:1-248]().
- Configures development server proxying for routes like `/graphql`, `/stream`, and `/auth` targeting the backend API (`http://localhost:4000`) [opencti-platform/opencti-front/vite.config.mts:1-248]().
- Pre-optimizes external dependencies using `esbuild` to prevent frequent rebuild delays.

### Development and Production Builders

- **Development (`builder/dev/dev.js`):** Runs an Express server watching source files via `chokidar`, leveraging Server-Sent Events (`EventSource`) to trigger browser reloads upon compilation [opencti-platform/opencti-front/builder/dev/dev.js:1-143]().
- **Production (`builder/prod/prod.js`):** Bundles, minifies, and outputs optimized static distribution artifacts [opencti-platform/opencti-front/builder/prod/prod.js:1-50]().

Sources: [opencti-platform/opencti-front/vite.config.mts:1-248](), [opencti-platform/opencti-front/builder/dev/dev.js:1-143](), [opencti-platform/opencti-front/builder/prod/prod.js:1-50]()

---

## Relay Environment and GraphQL Integration

OpenCTI utilizes Relay as its declarative GraphQL client to manage data fetching, caching, and client-side store updates.

### Data Flow in Relay

User interactions drive React component rendering, triggering Relay hooks (`usePreloadedQuery`, `useLazyLoadQuery`) which fetch data through the configured Relay environment and network layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User interacts with threat view, e.g. viewing a Campaign"]
    end

    subgraph "Code Entity Space"
        ReactComp["CampaignComponent (Campaign.tsx)"]
        GQLQuery["GraphQL Tagged Query (graphql`...`)"]
        RelayCompile["Relay Compiler"]
        RelayArtifact["Generated Artifact (__generated__/*.graphql.ts)"]
        RelayEnv["Relay Environment Network Layer (relay/environment.ts)"]
        Backend["Apollo GraphQL Server (/graphql)"]

        UserAction --> ReactComp
        ReactComp --> GQLQuery
        GQLQuery -->|Compilation| RelayCompile
        RelayCompile --> RelayArtifact
        ReactComp --> RelayArtifact
        RelayArtifact --> RelayEnv
        RelayEnv --> Backend
    end
```
Title: Relay Data Flow and Compilation Pipeline
Sources: [opencti-platform/opencti-front/package.json:117-121]()

---

## Persistence and UI State Management

### useLocalStorage Hook

The hook implemented in `src/utils/hooks/useLocalStorage.ts` manages persistent UI settings relating to pagination, sorting, filters, and list preferences:
- Synchronizes React state with browser `localStorage` and URL query parameters [opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts:1-175]().
- Provides utility helpers to convert stored options into Relay pagination and filtering parameters [opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts:1-175]().
- Updates state and browser history entries without triggering full-page reloads [opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts:1-175]().

Sources: [opencti-platform/opencti-front/src/utils/hooks/useLocalStorage.ts:1-175]()

---

## Routing and UI Root Components

### Application Entry Point and Layout

The application mounts via `src/front.tsx`, passing through top-level context and theme providers [opencti-platform/opencti-front/src/front.tsx:1-20](). Routing and layout management are handled by `src/private/Index.tsx` and `src/private/Root.tsx`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AppBoot["User loads OpenCTI platform UI"]
    end

    subgraph "Code Entity Space"
        FrontEntry["front.tsx (Entry Point)"]
        AppWrapper["app.tsx (Application Wrapper)"]
        RelayProvider["RelayEnvironmentProvider"]
        ThemeProvider["AppThemeProvider.tsx"]
        UserContext["UserContextProvider"]
        I18nContext["I18nProvider"]
        IndexLayout["Index.tsx (Private Layout Container)"]
        RootRoute["Root.tsx (Route Controller)"]
        TimeoutLock["TimeoutLock.tsx (Inactivity Lock)"]
        ErrorBound["Error.jsx (Error Boundary)"]

        AppBoot --> FrontEntry
        FrontEntry --> AppWrapper
        AppWrapper --> RelayProvider
        RelayProvider --> ThemeProvider
        ThemeProvider --> UserContext
        UserContext --> I18nContext
        I18nContext --> IndexLayout
        IndexLayout --> TimeoutLock
        IndexLayout --> ErrorBound
        IndexLayout --> RootRoute
    end
```
Title: Frontend Initialization and Routing Structure
Sources: [opencti-platform/opencti-front/src/front.tsx:1-20](), [opencti-platform/opencti-front/src/private/Index.tsx:1-100](), [opencti-platform/opencti-front/src/private/Root.tsx:1-50]()

---

## List Parameters and URL Synchronization

The `ListParameters.js` utility manages view persistence by merging URL query parameters with local storage states [opencti-platform/opencti-front/src/utils/ListParameters.js:1-198]().

```mermaid
flowchart LR
    URLParams["URL Search Params"] --> MergeParams["Merge Logic (ListParameters.js)"]
    LocalStorage["Local Storage State"] --> MergeParams
    MergeParams --> FinalParams["Final View State Parameters"]
    FinalParams --> UpdateState["React UI State & Relay Queries"]
    UpdateState --> PersistStore["Persist in localStorage"]
    PersistStore --> BrowserHistory["Update History (replaceState)"]
```
Title: List Parameters Synchronization Flow
Sources: [opencti-platform/opencti-front/src/utils/ListParameters.js:1-198]()

---

## i18n Localization Pipeline

OpenCTI supports multilingual localization across the frontend UI using translation dictionaries:
- Frontend JSON dictionaries reside in `lang/front/` (supporting English, French, Chinese, Japanese, German, Spanish, Korean, Italian, Russian) [opencti-platform/opencti-front/lang/front/en.json:1-100](), [opencti-platform/opencti-front/lang/front/fr.json:1-155](), [opencti-platform/opencti-front/lang/front/ja.json:1-200](), [opencti-platform/opencti-front/lang/front/zh.json:1-159](), [opencti-platform/opencti-front/lang/front/ko.json:1-201]().
- The `I18nProvider` context exposes translation functions to React components, dynamically reacting to user language preferences provided through `UserContext`.

Sources: [opencti-platform/opencti-front/lang/front/en.json:1-100](), [opencti-platform/opencti-front/lang/front/fr.json:1-155](), [opencti-platform/opencti-front/lang/front/ja.json:1-200](), [opencti-platform/opencti-front/lang/front/zh.json:1-159](), [opencti-platform/opencti-front/lang/front/ko.json:1-201]()

---

# Page: UI Component System

# UI Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/AutocompleteField.tsx](opencti-platform/opencti-front/src/components/AutocompleteField.tsx)
- [opencti-platform/opencti-front/src/components/ItemMarkings.tsx](opencti-platform/opencti-front/src/components/ItemMarkings.tsx)
- [opencti-platform/opencti-front/src/components/ItemYears.tsx](opencti-platform/opencti-front/src/components/ItemYears.tsx)
- [opencti-platform/opencti-front/src/components/SearchInput.jsx](opencti-platform/opencti-front/src/components/SearchInput.jsx)
- [opencti-platform/opencti-front/src/components/Theme.d.ts](opencti-platform/opencti-front/src/components/Theme.d.ts)
- [opencti-platform/opencti-front/src/components/ThemeDark.ts](opencti-platform/opencti-front/src/components/ThemeDark.ts)
- [opencti-platform/opencti-front/src/components/ThemeLight.ts](opencti-platform/opencti-front/src/components/ThemeLight.ts)
- [opencti-platform/opencti-front/src/components/common/card/CardTitle.tsx](opencti-platform/opencti-front/src/components/common/card/CardTitle.tsx)
- [opencti-platform/opencti-front/src/components/common/drawer/DrawerHeader.tsx](opencti-platform/opencti-front/src/components/common/drawer/DrawerHeader.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/DataTable.tsx](opencti-platform/opencti-front/src/components/dataGrid/DataTable.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/DataTableFilters.tsx](opencti-platform/opencti-front/src/components/dataGrid/DataTableFilters.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/DataTablePagination.tsx](opencti-platform/opencti-front/src/components/dataGrid/DataTablePagination.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/DataTableWithoutFragment.tsx](opencti-platform/opencti-front/src/components/dataGrid/DataTableWithoutFragment.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableBody.tsx](opencti-platform/opencti-front/src/components/dataGrid/components/DataTableBody.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableComponent.tsx](opencti-platform/opencti-front/src/components/dataGrid/components/DataTableComponent.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableHeader.tsx](opencti-platform/opencti-front/src/components/dataGrid/components/DataTableHeader.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableHeaders.tsx](opencti-platform/opencti-front/src/components/dataGrid/components/DataTableHeaders.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableLine.tsx](opencti-platform/opencti-front/src/components/dataGrid/components/DataTableLine.tsx)
- [opencti-platform/opencti-front/src/components/dataGrid/dataTableTypes.ts](opencti-platform/opencti-front/src/components/dataGrid/dataTableTypes.ts)
- [opencti-platform/opencti-front/src/components/dataGrid/dataTableUtils.tsx](opencti-platform/opencti-front/src/components/dataGrid/dataTableUtils.tsx)
- [opencti-platform/opencti-front/src/components/list_lines/ListLines.jsx](opencti-platform/opencti-front/src/components/list_lines/ListLines.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/AddExternalReferences.jsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/AddExternalReferences.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/AddExternalReferencesLines.jsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/AddExternalReferencesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceEnrichment.tsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/ExternalReferenceEnrichment.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/notes/AddNotesLines.jsx](opencti-platform/opencti-front/src/private/components/analyses/notes/AddNotesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTaskOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTaskOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx](opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ArtifactField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ArtifactField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/CoverageInformationField.tsx](opencti-platform/opencti-front/src/private/components/common/form/CoverageInformationField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ObjectMarkingField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ObjectMarkingField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx](opencti-platform/opencti-front/src/private/components/common/form/OpenVocabField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/ReferenceField.tsx](opencti-platform/opencti-front/src/private/components/common/form/ReferenceField.tsx)
- [opencti-platform/opencti-front/src/private/components/common/lists/Filters.tsx](opencti-platform/opencti-front/src/private/components/common/lists/Filters.tsx)
- [opencti-platform/opencti-front/src/private/components/common/lists/ListFilters.tsx](opencti-platform/opencti-front/src/private/components/common/lists/ListFilters.tsx)
- [opencti-platform/opencti-front/src/private/components/common/menus/NavToolbarMenu.tsx](opencti-platform/opencti-front/src/private/components/common/menus/NavToolbarMenu.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreation.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainLines.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectEdition.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectEdition.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectGlobalKillChain.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectGlobalKillChain.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectVictimology.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectVictimology.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectVictimologySectors.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectVictimologySectors.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.test.ts](opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.test.ts)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/playbookFlow/playbookFlowFields/PlaybookFlowFieldArray.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/playbookFlow/playbookFlowFields/PlaybookFlowFieldArray.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreation.jsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx](opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/sub_types/fintel_templates/FintelTemplatePopover.tsx](opencti-platform/opencti-front/src/private/components/settings/sub_types/fintel_templates/FintelTemplatePopover.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetAttributesInput.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetAttributesInput.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationPerspective.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationPerspective.tsx)
- [opencti-platform/opencti-front/src/utils/edition.js](opencti-platform/opencti-front/src/utils/edition.js)
- [opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/StixCoreObjectsAttributesQuery.tsx](opencti-platform/opencti-front/src/utils/outcome_template/engine/stix_core_objects/StixCoreObjectsAttributesQuery.tsx)
- [opencti-platform/opencti-front/src/utils/vocabularyMapping.ts](opencti-platform/opencti-front/src/utils/vocabularyMapping.ts)
- [opencti-platform/opencti-front/tests_e2e/model/DashboardWidgets.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/DashboardWidgets.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/dataProcessing.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/dataProcessing.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/dataSharing.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/dataSharing.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/settingsActivity.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/settingsActivity.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/settingsCustomization.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/settingsCustomization.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/settingsSecurity.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/settingsSecurity.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/settingsTaxonomies.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/settingsTaxonomies.pageModel.ts)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__executiveSummary.template.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__executiveSummary.template.ts)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__fintelTemplateWidgets.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__fintelTemplateWidgets.ts)
- [opencti-platform/opencti-graphql/src/utils/fintelTemplate/__incidentCase.template.ts](opencti-platform/opencti-graphql/src/utils/fintelTemplate/__incidentCase.template.ts)

</details>



## Purpose and Scope

The UI Component System is the visual and interactive foundation of OpenCTI’s React frontend. It standardizes component structure, theming (`ThemeLight` and `ThemeDark`), navigation (`LeftBar` and `TopBar`), advanced grid engines (`DataTable` and `ListLines`), drawers, form inputs, search components with AI/NLQ integration, and reusable patterns.

This page details the implementation, state management, hooks, and integration with the Filigran Design System (FDS) and Material-UI (MUI). For related frontend details, see [Application Structure and Relay](9.1) and [Filtering and Search](9.3).

Sources: 
[opencti-platform/opencti-front/src/components/ThemeLight.ts:1-38](), 
[opencti-platform/opencti-front/src/components/dataGrid/DataTable.tsx:1-51]()

---

## Theming Architecture: ThemeLight and ThemeDark

OpenCTI implements light and dark modes via extended MUI theme definitions (`ThemeLight` and `ThemeDark`). These modules leverage FDS design tokens (`FDS.colors.light` and `FDS.colors.dark`) to establish unified palettes, typography, shapes, and elevation layer variables.

### Theme Configuration Objects

- **Palette & Modes**: Configures `mode: 'light'` or `'dark'`, mapping semantic roles (`primary`, `secondary`, `error`, `warn`, `success`) to FDS variables.
- **Background Layers**: Utilizes surface elevation scales (`--bg-elevation-default-layer-0` through `layer-3`), navigation background (`background.nav`), paper surfaces (`background.paper`), and custom gradients.
- **Design System Tokens**: The `designSystem` palette group standardizes brand families (`primary`, `secondary`, `destructive`, `ia`, `background`) across UI components.
- **Specialized Groups**: Includes definitions for enterprise edition (`ee`) indicators, AI prompt boxes (`ai`), and threat severity levels (`severity`).

```mermaid
graph TB
    subgraph "Theme_Modules"
        TL["ThemeLight (src/components/ThemeLight.ts)"]
        TD["ThemeDark (src/components/ThemeDark.ts)"]
    end
    
    subgraph "FDS_Tokens"
        FDSLight["FDS.colors.light"]
        FDSDark["FDS.colors.dark"]
    end
    
    subgraph "Palette_Structure"
        Palette["palette.background, palette.primary, palette.designSystem"]
    end
    
    TL --> FDSLight
    TD --> FDSDark
    FDSLight --> Palette
    FDSDark --> Palette
```

Sources: 
[opencti-platform/opencti-front/src/components/ThemeLight.ts:11-162](), 
[opencti-platform/opencti-front/src/components/ThemeDark.ts:11-161]()

---

## Navigation Subsystem: LeftBar and TopBar

### LeftBar Sidebar
`LeftBar.jsx` manages primary navigation with permission-aware item rendering:
- Supports collapsing and expanding widths between `SMALL_BAR_WIDTH` and `OPEN_BAR_WIDTH` [opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx:1-1]().
- Access control is governed by `useGranted` checking capabilities like `KNOWLEDGE` and `TAXIIAPI`.
- Tooltips display labels when collapsed.

### TopBar Header
`TopBar.tsx` serves as the application header bar:
- Subscribes to real-time notification updates using Relay GraphQL subscriptions (`TopBarNotificationNumberSubscription`) [opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx:54-60]().
- Subscribes to news feed counts if the XTM Hub is accessible [opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx:62-68]().
- Integrates `SearchInput` and user profile actions.
- Synchronizes navigation toggle state via the `MESSAGING$.toggleNav` observable stream [opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx:156-159]().

```mermaid
graph LR
    subgraph "Navigation_Components"
        LB["LeftBar (src/private/components/nav/LeftBar.jsx)"]
        TB["TopBar (src/private/components/nav/TopBar.tsx)"]
    end
    
    subgraph "Subsystems"
        Sub["TopBarNotificationNumberSubscription"]
        Msg["MESSAGING$.toggleNav"]
        Auth["useGranted() / useAuth()"]
    end
    
    TB --> Sub
    TB --> Msg
    LB --> Auth
    TB --> Auth
```

Sources: 
[opencti-platform/opencti-front/src/private/components/nav/TopBar.tsx:1-160]()

---

## Data Grid Systems: DataTable and ListLines

### DataTable Architecture
`DataTable` is OpenCTI’s high-performance, filterable grid component built around modular hooks and context providers:
- **`DataTableContext`**: Shares column models, filters, pagination settings, and selection state across sub-components [opencti-platform/opencti-front/src/components/dataGrid/dataTableTypes.ts:43-86]().
- **LocalStorage Persistence**: `useDataTablePaginationLocalStorage`, `useDataTableToggle`, and `useDataTableColumnsLocalStorage` persist user preferences for column visibility, widths, order, and page size [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableComponent.tsx:94-101]().
- **`DataTableComponent.tsx`**: Dynamically merges base columns, metric columns, and localStorage preferences [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableComponent.tsx:126-166]().
- **`DataTableLine.tsx`**: Renders individual rows with support for shift-click range selections, navigational routing, and hover actions [opencti-platform/opencti-front/src/components/dataGrid/components/DataTableLine.tsx:91-189]().
- **`dataTableUtils.tsx`**: Supplies robust default formatters and renderers for STIX objects, markings, confidence scores, and tags [opencti-platform/opencti-front/src/components/dataGrid/dataTableUtils.tsx:53-139]().

### ListLines
`ListLines.jsx` offers an alternative list layout with integrated parameter toolbars, custom view toggles (cards, lists, groupings), and built-in export triggers [opencti-platform/opencti-front/src/components/list_lines/ListLines.jsx:55-210]().

```mermaid
graph TD
    subgraph "DataTable_Ecosystem"
        DT["DataTable (src/components/dataGrid/DataTable.tsx)"]
        DTC["DataTableComponent (src/components/dataGrid/components/DataTableComponent.tsx)"]
        CTX["DataTableContext (src/components/dataGrid/dataTableTypes.ts)"]
        BODY["DataTableBody (src/components/dataGrid/components/DataTableBody.tsx)"]
        LINE["DataTableLine (src/components/dataGrid/components/DataTableLine.tsx)"]
        UTIL["dataTableUtils.tsx (Column Renderers)"]
    end
    
    DT --> DTC
    DTC --> CTX
    CTX --> BODY
    BODY --> LINE
    LINE --> UTIL
```

Sources: 
[opencti-platform/opencti-front/src/components/dataGrid/DataTable.tsx:1-202](), 
[opencti-platform/opencti-front/src/components/dataGrid/dataTableTypes.ts:43-167](), 
[opencti-platform/opencti-front/src/components/dataGrid/dataTableUtils.tsx:53-140](), 
[opencti-platform/opencti-front/src/components/dataGrid/components/DataTableComponent.tsx:57-196](), 
[opencti-platform/opencti-front/src/components/dataGrid/components/DataTableLine.tsx:91-190](), 
[opencti-platform/opencti-front/src/components/list_lines/ListLines.jsx:40-113]()

---

## Overlay and Drawer Components

`Drawer.tsx` provides a side-panel wrapper for creation and edition workflows:
- **Sizes**: Supports `'small'` (420px), `'medium'` (640px), `'large'` (960px), and `'extraLarge'` (90vw) [opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx:13-82]().
- **Elevation Layers**: Applies `fdsLayerClass(SURFACE_LAYER)` and layer variables for consistent surface hierarchy [opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx:191-197]().
- **Controlled Dial & Callbacks**: Accepts `controlledDial` render props and executes `onClose` cleanup callbacks [opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx:47-73]().

Sources: 
[opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx:1-223]()

---

## Form Fields, Search, and Reusable Patterns

### SearchInput Component
`SearchInput.jsx` provides an input field integrated with Filigran Design System's `SearchField` and supports Natural Language Query (NLQ) modes (`nlq:<agentSlug>`) and bulk search states [opencti-platform/opencti-front/src/components/SearchInput.jsx:28-64](). It manages dynamic agent fetching via `fetchAgentsForIntent` for AI-powered search workflows [opencti-platform/opencti-front/src/components/SearchInput.jsx:87-98]().

### Form Fields and Widgets
The UI system includes specialized fields (e.g., `OpenVocabField`, `ObjectMarkingField`, `RatingField`) ensuring strict validation against STIX 2.1 controlled vocabularies and platform access control lists.

```mermaid
graph LR
    subgraph "Input_And_Search"
        SI["SearchInput (src/components/SearchInput.jsx)"]
        SF["SearchField (@filigran/design-system)"]
        DR["Drawer (src/private/components/common/drawer/Drawer.tsx)"]
    end
    
    subgraph "Domain_Fields"
        OV["OpenVocabField"]
        OM["ObjectMarkingField"]
    end
    
    SI --> SF
    SI --> OV
    DR --> OM
```

Sources: 
[opencti-platform/opencti-front/src/components/SearchInput.jsx:1-125](), 
[opencti-platform/opencti-front/src/private/components/common/drawer/Drawer.tsx:85-223]()

---

# Page: Filtering and Search

# Filtering and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-python/tests/01-unit/stix/test_bundle_ids_rewrite.py](client-python/tests/01-unit/stix/test_bundle_ids_rewrite.py)
- [opencti-platform/opencti-front/src/components/FilterIconButton.tsx](opencti-platform/opencti-front/src/components/FilterIconButton.tsx)
- [opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx](opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx)
- [opencti-platform/opencti-front/src/components/FilterValuesContent.tsx](opencti-platform/opencti-front/src/components/FilterValuesContent.tsx)
- [opencti-platform/opencti-front/src/components/TaskFilterValue.tsx](opencti-platform/opencti-front/src/components/TaskFilterValue.tsx)
- [opencti-platform/opencti-front/src/components/TasksFilterValueContainer.tsx](opencti-platform/opencti-front/src/components/TasksFilterValueContainer.tsx)
- [opencti-platform/opencti-front/src/components/fields/EntitySelectWithTypes.tsx](opencti-platform/opencti-front/src/components/fields/EntitySelectWithTypes.tsx)
- [opencti-platform/opencti-front/src/components/filters/FilterChipPopover.tsx](opencti-platform/opencti-front/src/components/filters/FilterChipPopover.tsx)
- [opencti-platform/opencti-front/src/components/filters/FilterFiltersInput.tsx](opencti-platform/opencti-front/src/components/filters/FilterFiltersInput.tsx)
- [opencti-platform/opencti-front/src/components/filters/FilterValues.tsx](opencti-platform/opencti-front/src/components/filters/FilterValues.tsx)
- [opencti-platform/opencti-front/src/private/components/common/lists/FilterAutocomplete.tsx](opencti-platform/opencti-front/src/private/components/common/lists/FilterAutocomplete.tsx)
- [opencti-platform/opencti-front/src/private/components/common/lists/FiltersElement.tsx](opencti-platform/opencti-front/src/private/components/common/lists/FiltersElement.tsx)
- [opencti-platform/opencti-front/src/private/components/data/stream/StreamCollectionCreation.tsx](opencti-platform/opencti-front/src/private/components/data/stream/StreamCollectionCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/data/stream/StreamCollectionEdition.tsx](opencti-platform/opencti-front/src/private/components/data/stream/StreamCollectionEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/WorkspaceTurnToContainerDialog.tsx](opencti-platform/opencti-front/src/private/components/workspaces/WorkspaceTurnToContainerDialog.tsx)
- [opencti-platform/opencti-front/src/utils/filters/SearchEntitiesUtil.ts](opencti-platform/opencti-front/src/utils/filters/SearchEntitiesUtil.ts)
- [opencti-platform/opencti-front/src/utils/filters/filtersHelpers-types.ts](opencti-platform/opencti-front/src/utils/filters/filtersHelpers-types.ts)
- [opencti-platform/opencti-front/src/utils/filters/filtersManageStateUtil.ts](opencti-platform/opencti-front/src/utils/filters/filtersManageStateUtil.ts)
- [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx](opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx)
- [opencti-platform/opencti-front/src/utils/filters/useFiltersState.tsx](opencti-platform/opencti-front/src/utils/filters/useFiltersState.tsx)
- [opencti-platform/opencti-front/src/utils/filters/useSearchEntities.tsx](opencti-platform/opencti-front/src/utils/filters/useSearchEntities.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useAttributes.ts](opencti-platform/opencti-front/src/utils/hooks/useAttributes.ts)
- [opencti-platform/opencti-graphql/src/database/ai-llm.ts](opencti-platform/opencti-graphql/src/database/ai-llm.ts)
- [opencti-platform/opencti-graphql/src/database/draft-engine.ts](opencti-platform/opencti-graphql/src/database/draft-engine.ts)
- [opencti-platform/opencti-graphql/src/database/engine-config.ts](opencti-platform/opencti-graphql/src/database/engine-config.ts)
- [opencti-platform/opencti-graphql/src/database/engine.ts](opencti-platform/opencti-graphql/src/database/engine.ts)
- [opencti-platform/opencti-graphql/src/domain/filterKeysSchema.ts](opencti-platform/opencti-graphql/src/domain/filterKeysSchema.ts)
- [opencti-platform/opencti-graphql/src/migrations/1672652100502-entity-settings-mapping.js](opencti-platform/opencti-graphql/src/migrations/1672652100502-entity-settings-mapping.js)
- [opencti-platform/opencti-graphql/src/migrations/1779435787999-attack_pattern_case_insensitive_standard_id.js](opencti-platform/opencti-graphql/src/migrations/1779435787999-attack_pattern_case_insensitive_standard_id.js)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-few-shot-examples.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-few-shot-examples.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-utils.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/fintelTemplate/fintelTemplate-domain.ts](opencti-platform/opencti-graphql/src/modules/fintelTemplate/fintelTemplate-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/container-wrapper-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/container-wrapper-component.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/create-indicator-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/create-indicator-component.ts)
- [opencti-platform/opencti-graphql/src/modules/playbook/components/security-coverage-component.ts](opencti-platform/opencti-graphql/src/modules/playbook/components/security-coverage-component.ts)
- [opencti-platform/opencti-graphql/src/modules/theme/theme-domain.ts](opencti-platform/opencti-graphql/src/modules/theme/theme-domain.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/boolean-logic-engine.ts](opencti-platform/opencti-graphql/src/utils/filtering/boolean-logic-engine.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-completeSpecialFilterKeys.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-completeSpecialFilterKeys.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-resolution.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-resolution.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-filtering.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-filtering.ts)
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts](opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts)
- [opencti-platform/opencti-graphql/src/utils/refang.js](opencti-platform/opencti-graphql/src/utils/refang.js)
- [opencti-platform/opencti-graphql/src/utils/templateContextSanitizer.ts](opencti-platform/opencti-graphql/src/utils/templateContextSanitizer.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/engine-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/engine-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/filtering-utils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/filtering-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/stix-filtering-testers-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/stix-filtering-testers-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js](opencti-platform/opencti-graphql/tests/01-unit/domain/search-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/manager/notificationManager-update-context-test.ts](opencti-platform/opencti-graphql/tests/01-unit/manager/notificationManager-update-context-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/refang-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/refang-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/templateContextSanitizer-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/templateContextSanitizer-test.ts)
- [opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/filterGroup-test.js](opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/filterGroup-test.js)
- [opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/middleware-test.js](opencti-platform/opencti-graphql/tests/02-dataInjection/01-dataCount/middleware-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/01-database/filtering-utils-test.ts](opencti-platform/opencti-graphql/tests/03-integration/01-database/filtering-utils-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/attackPattern-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/attackPattern-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/container-test.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/container-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/report-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/report-test.js)
- [opencti-platform/opencti-graphql/tests/03-integration/04-manager/notificationManager-test.ts](opencti-platform/opencti-graphql/tests/03-integration/04-manager/notificationManager-test.ts)

</details>



## Purpose and Scope

This document describes the filtering and search system in OpenCTI, providing a comprehensive overview of the architecture, data structures, key functions, UI integrations, backend processing, and the AI-powered Natural Language Query (NLQ) integration. Filtering is fundamental across the platform, used for querying entity lists, complex playbook automations, exports, feeds, dashboards, and notification triggers.

The system supports highly flexible, nested filter groups with a wide range of operators and specialized filtering keys, including dynamic filters for relationship traversal. Filtering interfaces combine frontend React components and backend GraphQL resolvers, with optimized data flow and caching. The platform also offers an AI-powered NLQ feature enabling natural language search queries that transform into structured filters.

---

## Filter Group Data Structure

The core of the filtering system is the recursive `FilterGroup` data structure, which allows expressing complex boolean logic.

### Core Data Model

```mermaid
graph TB
  subgraph "Filter Domain Model"
    FG["FilterGroup"]
    F["Filter"]
    
    FG -->|mode| Mode["mode: 'and' | 'or'"]
    FG -->|filters| F
    FG -->|filterGroups| FG
    
    F -->|key| Key["key: string[]"]
    F -->|values| Values["values: any[]"]
    F -->|operator| Operator["operator: string"]
    F -->|mode| FilterMode["mode: 'and' | 'or'"]
  end
```

- A `FilterGroup` aggregates multiple `Filter` instances as well as nested `FilterGroup` objects, enabling recursive and nested boolean logic construction [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:31-35]().
- The `mode` controls how filters and nested groups are combined logically with `'and'` or `'or'` conjunctions [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:202-205]().
- Each `Filter` targets a specific key or attribute, applies an operator against provided values, and optionally aggregates multiple values [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:10-10]().

### TypeScript Interface

```ts
type FilterGroup = {
  mode: 'and' | 'or';
  filters: Filter[];
  filterGroups: FilterGroup[];
}

type Filter = {
  key: string[];          // usually one string, but supports multi-key internally
  values: any[];          // usually array of strings; can include nested FilterGroup for dynamic filters
  operator: string;       // e.g. 'eq', 'not_eq', 'gt', 'within', etc.
  mode: 'and' | 'or';     // conjunction mode on multiple values
}
```

Sources: 
- [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:31-35]()
- [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:198-206]()

---

## Special Filter Keys and Semantic Meaning

Certain filters keys have specific semantics and are used throughout OpenCTI to express common relationship and metadata filtering.

### Notable Filter Keys

| Filter Key | Constant Name | Description |
|---|---|---|
| `regardingOf` | `INSTANCE_REGARDING_OF` | Key to filter entities involved by relationships, enabling context-aware filtering [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:22-22](). |
| `objectMarking` | `MARKING_FILTER` | Filters on marking definitions (e.g., TLP) on objects [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:13-13](). |
| `createdBy` | `CREATED_BY_FILTER` | Filters by the creator identity or organization [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:14-14](). |
| `objectLabel` | `LABEL_FILTER` | Filters on labels attached to entities [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:12-12](). |
| `entity_type` | `TYPE_FILTER` | Filters by the STIX entity type [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:49-49](). |
| `objectAssignee` | `ASSIGNEE_FILTER` | Filters by assigned users [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:16-16](). |

Sources:
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-constants.ts:1-127]()

---

## Backend Filter Evaluation: stix-testers

The OpenCTI backend includes an evaluation engine implemented in `stix-testers.ts` that processes `FilterGroup` objects directly against STIX entities to determine matches. This allows filtering in-memory or streaming contexts without database queries.

### Evaluation Architecture

```mermaid
graph TD
    SO["StixObject"] 
    FT["stix-testers.ts"]
    FT1["testIds()"]
    FT2["testEntityType()"]
    FT3["testMarkingFilter()"]
    RES["Boolean Match Result"]

    SO --> FT
    FT --> FT1 --> RES
    FT --> FT2 --> RES
    FT --> FT3 --> RES
```

Key tester functions handle:
- `testIds()`: matches on STIX ID and extensions [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts:88-91]().
- `testEntityType()`: matches the entity type considering parent types for inheritance [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts:98-102]().
- `testMarkingFilter()`: evaluates markings present on STIX objects [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts:78-81]().

Sources:
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts:78-102]()

---

## Frontend Filter Architecture

The frontend React architecture manages filter state, UI rendering, and autocomplete search using specialized hooks and UI components.

### useSearchEntities Hook
- Encapsulates logic to query the backend for matching entities based on typed user filter input.
- Executes GraphQL queries like `useSearchEntitiesStixCoreObjectsSearchQuery` to return filtered entities [opencti-platform/opencti-front/src/utils/filters/useSearchEntities.tsx:47-58]().

### Filter UI Components
1. **FilterIconButton**: Renders filter chips and controls filter modifications, removals, and mode toggles [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:118-186]().
2. **FilterIconButtonContainer**: Manages the layout and interactions of filter chips [opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx:64-136]().
3. **FilterChipPopover**: Popover UI allowing users to dynamically edit operators and values [opencti-platform/opencti-front/src/components/filters/FilterChipPopover.tsx:96-160]().
4. **FilterValues**: Renders representations of filter values, including special formatting for relative dates (`within`), `nil` values, and translations [opencti-platform/opencti-front/src/components/filters/FilterValues.tsx:47-114]().

Sources:
- [opencti-platform/opencti-front/src/utils/filters/useSearchEntities.tsx:47-58]()
- [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:118-186]()
- [opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx:64-136]()
- [opencti-platform/opencti-front/src/components/filters/FilterChipPopover.tsx:96-160]()
- [opencti-platform/opencti-front/src/components/filters/FilterValues.tsx:47-114]()

---

## Dynamic Filter Values and Filter Chips UI

- Filters operating on entity types or relationship types fetch possible values dynamically via backend queries [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:66-72]().
- Representative names and icons are resolved via `filterValuesContentQuery` [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:66-72]().
- Chips support local/global boolean mode switching and respect restrictions via `FiltersRestrictions` [opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx:50-137]().

Sources:
- [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:66-72]()
- [opencti-platform/opencti-front/src/components/FilterIconButtonContainer.tsx:50-137]()

---

## Filtering Utilities

`filtersUtils.tsx` and backend filtering modules provide:
- Normalization of filter groups for backend consumption and frontend display [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:340-360]().
- Validation with functions like `isFilterGroupFormatCorrect` [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:198-206]().
- Check and convert routines like `checkAndConvertFilters` in `engine.ts` [opencti-platform/opencti-graphql/src/database/engine.ts:139-140]().

Sources:
- [opencti-platform/opencti-front/src/utils/filters/filtersUtils.tsx:1-207]()
- [opencti-platform/opencti-graphql/src/database/engine.ts:139-140]()

---

## Natural Language Query (NLQ) Integration

OpenCTI supports an AI-powered Natural Language Query mode, allowing users to write search queries in plain language which are transformed into structured `FilterGroup` JSON.

### NLQ Flow

```mermaid
graph LR
    UserQuery["User NLP Query"] --> TopBar["Search TopBar Component"]
    TopBar --> NLQMutation["GraphQL Mutation aiNLQ"]
    NLQMutation --> AIService["ai-llm.ts / ai-domain.ts"]
    AIService --> GqlFilterGroup["FilterGroup Result"]
    GqlFilterGroup --> SearchHandler["Search Engine"]
```

Sources:
- [opencti-platform/opencti-graphql/src/database/ai-llm.ts:104-140]()
- [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:18-31]()

---

## Bridge: Natural Language to Code Entity Space

### Search Request Flow

```mermaid
sequenceDiagram
    participant User as U
    participant FrontendFilters as filtersUtils.tsx
    participant SearchEntities as useSearchEntities.tsx
    participant GraphQLBackend as engine.ts

    U->>SearchEntities: Types search or selects filter
    SearchEntities->>GraphQLBackend: Sends search query with FilterGroup
    GraphQLBackend-->>SearchEntities: Returns matching entities
    SearchEntities->>FrontendFilters: Deserializes and normalizes
    FrontendFilters-->>SearchEntities: Validated clean filters for UI
```

### UI Components and Code Entity Space Mapping

```mermaid
graph TD
  subgraph "UI Component Space"
    Chip["FilterChip"]
    Popover["FilterChipPopover.tsx"]
  end

  subgraph "Frontend Code Space"
    FIconButton["FilterIconButton.tsx"]
    FIconButtonContainer["FilterIconButtonContainer.tsx"]
    SearchHook["useSearchEntities.tsx"]
    FilterUtils["filtersUtils.tsx"]
  end

  subgraph "Backend Code Space"
    GQLQuery["useSearchEntitiesStixCoreObjectsSearchQuery"]
    Engine["engine.ts"]
    StixTesters["stix-testers.ts"]
  end

  Chip --> FIconButton
  FIconButton --> FIconButtonContainer
  Popover --> FilterUtils
  SearchHook --> FilterUtils
  SearchHook --> GQLQuery
  GQLQuery --> Engine
  Engine --> StixTesters
```

Sources:
- [opencti-platform/opencti-front/src/utils/filters/useSearchEntities.tsx:47-58]()
- [opencti-platform/opencti-front/src/components/FilterIconButton.tsx:118-186]()
- [opencti-platform/opencti-graphql/src/database/engine.ts:139-140]()
- [opencti-platform/opencti-graphql/src/utils/filtering/filtering-stix/stix-testers.ts:63-100]()

---

# Page: AI Features and Integrations

# AI Features and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/Message.tsx](opencti-platform/opencti-front/src/components/Message.tsx)
- [opencti-platform/opencti-front/src/components/ViewSwitchingButtons.tsx](opencti-platform/opencti-front/src/components/ViewSwitchingButtons.tsx)
- [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx](opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx)
- [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx](opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx)
- [opencti-platform/opencti-front/src/private/components/common/FiligranIcon.tsx](opencti-platform/opencti-front/src/private/components/common/FiligranIcon.tsx)
- [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.test.tsx](opencti-platform/opencti-front/src/private/components/common/form/StixCoreObjectFileExportForm.test.tsx)
- [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx](opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.test.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.test.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.test.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectFileExport.test.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/Narratives.tsx](opencti-platform/opencti-front/src/private/components/techniques/Narratives.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativeLine.tsx](opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativeLine.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativesLines.tsx](opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativesLines.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativesWithSubnarrativesLines.tsx](opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativesWithSubnarrativesLines.tsx)
- [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.test.tsx](opencti-platform/opencti-front/src/utils/ai/ResponseDialog.test.tsx)
- [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx](opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx)
- [opencti-platform/opencti-front/src/utils/ai/containerReport.test.ts](opencti-platform/opencti-front/src/utils/ai/containerReport.test.ts)
- [opencti-platform/opencti-front/src/utils/ai/containerReport.ts](opencti-platform/opencti-front/src/utils/ai/containerReport.ts)
- [opencti-platform/opencti-graphql/src/database/ai-llm.ts](opencti-platform/opencti-graphql/src/database/ai-llm.ts)
- [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts](opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-few-shot-examples.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-few-shot-examples.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts)
- [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-utils.ts](opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccessUtils.ts](opencti-platform/opencti-graphql/src/modules/requestAccess/requestAccessUtils.ts)
- [opencti-platform/opencti-graphql/src/modules/theme/theme-domain.ts](opencti-platform/opencti-graphql/src/modules/theme/theme-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one-client.ts](opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one-client.ts)
- [opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts](opencti-platform/opencti-graphql/src/modules/xtm/one/xtm-one.ts)
- [opencti-platform/opencti-graphql/src/utils/templateContextSanitizer.ts](opencti-platform/opencti-graphql/src/utils/templateContextSanitizer.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/http/httpChatbotProxy-test.ts](opencti-platform/opencti-graphql/tests/01-unit/http/httpChatbotProxy-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/xtm/xtm-one-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/xtm/xtm-one-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/utils/templateContextSanitizer-test.ts](opencti-platform/opencti-graphql/tests/01-unit/utils/templateContextSanitizer-test.ts)

</details>



This page documents the AI and Large Language Model (LLM) subsystem of the OpenCTI platform. It covers the technical implementation of frontend components, backend services, AI/LLM communication, and integration points enabling advanced AI-assisted capabilities such as the Ask Ariane chatbot, natural language query (NLQ), inline text field AI helpers, container report generation, AI-based insights, real-time streaming, and backend LLM integration.

---

## 1. Overview and Purpose

The OpenCTI AI subsystem provides Enterprise Edition features enabling analysts to leverage AI-powered assistance integrated throughout the platform:

- **Ask Ariane Chatbot**: Conversational assistant available via a panel or sidebar, interacting with the XTM One AI backend or legacy implementations [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:22-123]().
- **Natural Language Query (NLQ)**: Transforms natural language queries into structured platform filters for semantic search [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:30-50]().
- **TextFieldAskAI Actions**: Inline AI text transformations such as spelling correction, summarization, and tone adjustment, available via dedicated form fields [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:91-155]().
- **StixCoreObjectAskAI**: Automated AI-generated reports and summaries based on container knowledge graphs or files [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx:79-157]().
- **AIInsights**: Enhanced entity drawer aggregating multiple AI agent analyses [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:120-185]().
- **aiBus Streaming**: Redis-based event streaming bus for real-time AI response delivery to the frontend [opencti-platform/opencti-graphql/src/database/ai-llm.ts:103-180]().
- **Backend AI Integration (`ai-llm.ts`)**: Configurable gateway to various LLM providers supporting streaming chat completions and direct queries [opencti-platform/opencti-graphql/src/database/ai-llm.ts:29-102]().

Sources: [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:22-123](), [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:30-50](), [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:91-155](), [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx:79-157](), [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:120-185](), [opencti-platform/opencti-graphql/src/database/ai-llm.ts:29-180]()

---

## 2. Ask Ariane Chatbot and Proxy

### 2.1 Frontend Components: AskArianeButton and AskArianePanel

The `AskArianeButton` React component serves as the primary UI entry point to the chatbot feature. It handles:
- User consent via the Terms of Use dialog (`ValidateTermsOfUseDialog`) [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:77-87]().
- Determining whether the platform is configured to use the XTM One AI backend (`xtmOneConfigured`) [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:31-40]().
- Rendering the legacy embedded chatbot widget or the new `AskArianePanel` component accordingly [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:46-120]().

The `AskArianePanel` component implements the chat window UI powered by the Filigran chat SDK (`ChatPanel`). It manages:
- Environment adaptation such as dark mode state [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx:84-141]().
- User page context forwarding (`pageContext`) for agent awareness of the active URI path [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx:98-107]().
- Draft context headers (`opencti-draft-id`) for isolated AI evaluations [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx:92-96]().
- Prompt suggestions and REST endpoint configuration (`/agents`, `/messages`, `/steer`, `/approve`, `/sessions`, `/upload`, `/files`, `/prompts`, `/quota`) [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx:86-180]().

### 2.2 Backend Chatbot Proxy (`httpChatbotProxy.ts`)

The backend proxy routes frontend chatbot requests to the external XTM One AI platform:
- **Authenticated Context**: Uses `createAuthenticatedContext` to bind requests to user sessions and verify permissions [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:133-137]().
- **CGU (Terms of Use) Verification**: Checks acceptance status (`CGUStatus`) before allowing chatbot access [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:139-141]().
- **JWT Generation**: Issues a signed JWT token (`issueXtmJwt`) for XTM One authentication, integrating with OpenCTI user credentials [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:112-123]().
- **Multipart Parsing**: Uses `Busboy` to parse incoming file uploads (up to 50MB) for file-based agent calls [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:79-109]().
- **Caching**: Caches XTM One agent responses in Redis, keyed by `sha256(agent_slug + opencti-draft-id + content)` with configurable TTL (`ai:agents_refresh_timeout`, default 1440 minutes) [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:33-48]().

Sources: [opencti-platform/opencti-front/src/private/components/chatbox/AskArianeButton.tsx:22-127](), [opencti-platform/opencti-front/src/private/components/chatbox/AskArianePanel.tsx:1-180](), [opencti-platform/opencti-graphql/src/http/httpChatbotProxy.ts:33-141]()

---

## 3. Natural Language Query (NLQ) Search

The NLQ subsystem enables users to perform semantic search by expressing queries in natural language, which the backend translates into structured filter criteria.

### 3.1 NLQ Workflow

- The user inputs a query in the search bar with NLQ mode enabled.
- The frontend retrieves AI agents capable of NLQ interpretation using `fetchAgentsForIntent()` [opencti-platform/opencti-front/src/components/SearchInput.jsx:29-30]().
- The frontend sends a GraphQL mutation `aiNLQ` to the backend [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:30-50]().
- The backend formats the input with `NLQPromptTemplate`, passing it to the LLM via `queryNLQAi()` [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:18-50]().
- The resulting structured JSON output conforms to `OutputSchema` (defined using Zod in `ai-nlq-schema.ts`), describing backend filters for STIX entities [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts:186-195]().
- Filters are applied to Elasticsearch queries via middleware to retrieve matching entities [opencti-platform/opencti-graphql/src/database/middleware-loader.ts]().

### 3.2 Diagram: NLQ Filter Resolution Flow

```mermaid
graph "LR" {
  "Input"[""Malware targeting France""]
  "SearchInput"[""SearchInput.jsx""]
  "useAI"[""useAI Hook""]
  "agentApi"[""agentApi.ts: fetchAgentsForIntent""]
  "aiDomain"[""ai-domain.ts: queryNLQAi""]
  "NLQSchema"[""ai-nlq-schema.ts: OutputSchema""]
  "aiLLM"[""ai-llm.ts: queryAi""]
  "FilterGroup"[""FilterGroup JSON""]
  "Search"[""Elasticsearch via middleware-loader.ts""]

  "Input" --> "SearchInput"
  "SearchInput" --> "useAI"
  "SearchInput" -->|"Get NLQ Agents"| "agentApi"
  "SearchInput" -->|"Mutation aiNLQ"| "aiDomain"
  "aiDomain" --> "NLQSchema"
  "aiDomain" --> "aiLLM"
  "aiLLM" -->|"Structured Output"| "aiDomain"
  "aiDomain" -->|"Returns Filters"| "SearchInput"
  "SearchInput" --> "FilterGroup"
  "FilterGroup" --> "Search"
}
```

Sources: [opencti-platform/opencti-front/src/components/SearchInput.jsx:160-203](), [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:1-50](), [opencti-platform/opencti-graphql/src/modules/ai/ai-nlq-schema.ts:186-195](), [opencti-platform/opencti-graphql/src/database/ai-llm.ts:183-194]()

---

## 4. TextFieldAskAI Actions and ResponseDialog

### 4.1 Component Overview

`TextFieldAskAI` is a reusable React form field component that provides an AI menu for inline processing of editable content fields. It supports actions such as:
- Fixing spelling and grammar (`spelling`) [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:34-56]()
- Making content shorter or longer (`shorter`, `longer`) [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:34-68]()
- Changing tone (`tone`) [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:34-74]()
- Summarizing or explaining content (`summarize`, `explain`) [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:34-86]()

### 4.2 ResponseDialog and Streaming

When an action is triggered, `ResponseDialog` opens and streams the AI output live:
- Subscribes to the `aiBus` Relay subscription to receive real-time fragments of the AI response [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:71-77]().
- Supports both legacy GraphQL mutations (`aiFixSpelling`, `aiMakeShorter`, `aiMakeLonger`, `aiChangeTone`, `aiSummarize`, `aiExplain`) and XTM One agent streaming modes (`useAgentStream`) [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:125-133]().

| UI Action | Backend Prompt Logic / Mutation |
| --------- | ------------------------------- |
| Spelling  | `aiFixSpelling` (corrects spelling/grammar while preserving format) [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:56-74]() |
| Shorter   | `aiMakeShorter` (shortens text by half while preserving concepts) [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:77-95]() |
| Longer    | `aiMakeLonger` (doubles text length and explains concepts) [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:98-116]() |
| Tone      | `aiChangeTone` (adjusts tone to tactical, operational, or strategic) [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:120-134]() |

Sources: [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:1-155](), [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:71-133](), [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:56-134]()

---

## 5. StixCoreObjectAskAI and AI Insights

### 5.1 StixCoreObjectAskAI

`StixCoreObjectAskAI` enables AI-assisted generation of textual reports and file summaries based on STIX container knowledge graphs (e.g., Reports, Groupings, Cases) [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx:54-78]().
- Users specify parameters such as paragraph count, tone, output format (`html`, `markdown`, `text`, `json`), destination (`content` or `file`), and language [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx:96-105]().
- The backend invokes `aiContainerGenerateReport` or file summarization mutations, extracting container knowledge via `getContainerKnowledge()` [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:44-50]().

### 5.2 AIInsights

`AIInsights` provides an entity drawer aggregating multiple AI agent analyses across tabs such as activity, containers, forecast, and history [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:120-185](). It integrates with `fetchAgentsForIntent()` and renders AI summary components with enterprise edition validation.

Sources: [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectAskAI.tsx:54-157](), [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:120-185](), [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:44-50]()

---

## 6. Backend AI Integration (`ai-llm.ts`) and Streaming

### 6.1 Providers and Initialization

The `ai-llm.ts` module centralizes LLM provider integration:
- Initializes clients based on platform configuration (`ai:type`):
  - **MistralAI**: Official API or vLLM-compatible endpoint via `@langchain/mistralai` and `@mistralai/mistralai` [opencti-platform/opencti-graphql/src/database/ai-llm.ts:31-62]().
  - **OpenAI**: GPT models via `openai` and `@langchain/openai` [opencti-platform/opencti-graphql/src/database/ai-llm.ts:64-79]().
  - **Azure OpenAI**: Enterprise Azure deployments via `AzureOpenAI` and `AzureChatOpenAI` [opencti-platform/opencti-graphql/src/database/ai-llm.ts:81-96]().

### 6.2 Streaming Query Functions and aiBus

- `queryMistralAi()` and `queryChatGpt()` invoke respective provider APIs with streaming enabled [opencti-platform/opencti-graphql/src/database/ai-llm.ts:103-180]().
- As response chunks stream in, partial content is published to Redis via `notify(BUS_TOPICS[AI_BUS].EDIT_TOPIC, { bus_id: busId, content }, user)` [opencti-platform/opencti-graphql/src/database/ai-llm.ts:125-127, 164-166]().
- The frontend subscribes to the `aiBus(id)` subscription topic to incrementally render output [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:71-77]().

### 6.3 Diagram: AI Streaming Data Flow

```mermaid
sequenceDiagram
    participant "UI" as "ResponseDialog.tsx (Frontend)"
    participant "GQL" as "ai-domain.ts GraphQL Mutations"
    participant "LLM" as "ai-llm.ts LLM Provider Client"
    participant "Redis" as "Redis Pub/Sub (BUS_TOPICS.AI_BUS)"

    "UI"->>"GQL": "Call AI Mutation (e.g. aiFixSpelling)"
    "GQL"->>"LLM": "queryAi(busId, prompt)"
    "LLM"->>"LLM": "Initialize Provider Client"
    loop "Stream Result Chunks"
        "LLM"->>"Redis": "notify(EDIT_TOPIC, { bus_id, content })"
        "Redis"-->>"UI": "aiBus Subscription Update"
    end
    "LLM"-->>"GQL": "Return Final Full Text"
    "GQL"-->>"UI": "Mutation Response"
```

Sources: [opencti-platform/opencti-graphql/src/database/ai-llm.ts:29-180](), [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:71-77]()

---

## 7. UI Theming and Styling for AI Components

The platform uses dedicated theme color tokens for AI UI elements (`palette.ai`) to visually distinguish AI features:
- **AI Primary Color (`ai.main`)**: `#5E1AD5` (light mode) / `#B286FF` (dark mode) [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:69-71]().
- **Gradient Borders**: Search inputs and AI buttons use custom gradient borders and background fills (`palette.ai.background`, `palette.ai.light`) to highlight active AI/NLQ states [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:69-76]().

Sources: [opencti-platform/opencti-front/src/private/components/common/ai/AIInsights.tsx:69-77]()

---

## 8. Summary Diagrams: Natural Language Space to Code Entity Space Bridges

### 8.1 NLQ System Mapping

```mermaid
graph "TD" {
  "NLQ_NaturalLanguage"[""Natural Language Input""]
  "SearchInput_JS"[""UI: SearchInput.jsx""]
  "useAI_Hook"[""React: useAI Hook""]
  "Agents_API"[""agentApi.ts: fetchAgentsForIntent('NLQ_INTENT')""]
  "AI_Domain"[""Backend: ai-domain.ts (queryNLQAi)""]
  "NLQ_Schema"[""ai-nlq-schema.ts: OutputSchema (FilterGroup JSON)""]
  "AI_LLM"[""Backend: ai-llm.ts (queryAi)""]
  "Elasticsearch"[""Elasticsearch (via middleware-loader.ts)""]

  "NLQ_NaturalLanguage" --> "SearchInput_JS"
  "SearchInput_JS" --> "useAI_Hook"
  "SearchInput_JS" -->|"Request Agents"| "Agents_API"
  "SearchInput_JS" -->|"GraphQL aiNLQ mutation"| "AI_Domain"
  "AI_Domain" --> "NLQ_Schema"
  "AI_Domain" --> "AI_LLM"
  "AI_LLM" -->|"Structured JSON"| "AI_Domain"
  "AI_Domain" -->|"Filters JSON"| "SearchInput_JS"
  "SearchInput_JS" --> "Elasticsearch"
}
```

### 8.2 AskAI / TextFieldAskAI Integration

```mermaid
graph "TD" {
  "User_UI"[""User UI""]
  "TextFieldAskAI"[""Component: TextFieldAskAI.tsx""]
  "ResponseDialog"[""Component: ResponseDialog.tsx""]
  "GraphQL"[""Backend: ai-domain.ts (mutations)""]
  "aiLLM_Ts"[""Backend: ai-llm.ts""]
  "RedisBus"[""Redis: BUS_TOPICS.AI_BUS (Pub/Sub)""]

  "User_UI" --> "TextFieldAskAI"
  "TextFieldAskAI" --> "ResponseDialog"
  "ResponseDialog" --> "GraphQL"
  "GraphQL" --> "aiLLM_Ts"
  "aiLLM_Ts" --> "RedisBus"
  "RedisBus" --> "ResponseDialog"
  "ResponseDialog" --> "User_UI"
}
```

Sources: [opencti-platform/opencti-front/src/components/SearchInput.jsx:160-203](), [opencti-platform/opencti-graphql/src/modules/ai/ai-domain.ts:1-50](), [opencti-platform/opencti-graphql/src/database/ai-llm.ts:100-180](), [opencti-platform/opencti-front/src/private/components/common/form/TextFieldAskAI.tsx:1-155](), [opencti-platform/opencti-front/src/utils/ai/ResponseDialog.tsx:55-174]()

---

# Page: Entity Views and Knowledge Navigation

# Entity Views and Knowledge Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/usage/assets/incidents_list_view.png](docs/docs/usage/assets/incidents_list_view.png)
- [docs/docs/usage/assets/markdown-image-preview-1.png](docs/docs/usage/assets/markdown-image-preview-1.png)
- [docs/docs/usage/assets/markdown-image-upload-1.png](docs/docs/usage/assets/markdown-image-upload-1.png)
- [docs/docs/usage/assets/reports-list.png](docs/docs/usage/assets/reports-list.png)
- [docs/docs/usage/assets/sightings_list.png](docs/docs/usage/assets/sightings_list.png)
- [docs/docs/usage/assets/threat-actor-individual-biographics.png](docs/docs/usage/assets/threat-actor-individual-biographics.png)
- [docs/docs/usage/assets/threat-actor-individual-demographics.png](docs/docs/usage/assets/threat-actor-individual-demographics.png)
- [docs/docs/usage/exploring-analysis.md](docs/docs/usage/exploring-analysis.md)
- [docs/docs/usage/exploring-arsenal.md](docs/docs/usage/exploring-arsenal.md)
- [docs/docs/usage/exploring-cases.md](docs/docs/usage/exploring-cases.md)
- [docs/docs/usage/exploring-entities.md](docs/docs/usage/exploring-entities.md)
- [docs/docs/usage/exploring-events.md](docs/docs/usage/exploring-events.md)
- [docs/docs/usage/exploring-locations.md](docs/docs/usage/exploring-locations.md)
- [docs/docs/usage/exploring-observations.md](docs/docs/usage/exploring-observations.md)
- [docs/docs/usage/exploring-techniques.md](docs/docs/usage/exploring-techniques.md)
- [docs/docs/usage/exploring-threats.md](docs/docs/usage/exploring-threats.md)
- [docs/docs/usage/overview.md](docs/docs/usage/overview.md)
- [opencti-platform/opencti-front/src/components/CreateEntityControlledDial.tsx](opencti-platform/opencti-front/src/components/CreateEntityControlledDial.tsx)
- [opencti-platform/opencti-front/src/components/ItemOrganizations.tsx](opencti-platform/opencti-front/src/components/ItemOrganizations.tsx)
- [opencti-platform/opencti-front/src/components/PageContainer.tsx](opencti-platform/opencti-front/src/components/PageContainer.tsx)
- [opencti-platform/opencti-front/src/components/UploadImport.tsx](opencti-platform/opencti-front/src/components/UploadImport.tsx)
- [opencti-platform/opencti-front/src/components/common/card/Card.tsx](opencti-platform/opencti-front/src/components/common/card/Card.tsx)
- [opencti-platform/opencti-front/src/components/common/card/CardAccordion.tsx](opencti-platform/opencti-front/src/components/common/card/CardAccordion.tsx)
- [opencti-platform/opencti-front/src/components/common/header/HeaderMainEntityLayout.tsx](opencti-platform/opencti-front/src/components/common/header/HeaderMainEntityLayout.tsx)
- [opencti-platform/opencti-front/src/components/common/tag/TagsOverflow.tsx](opencti-platform/opencti-front/src/components/common/tag/TagsOverflow.tsx)
- [opencti-platform/opencti-front/src/components/fields/DisseminationListField.tsx](opencti-platform/opencti-front/src/components/fields/DisseminationListField.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/external_references/StixCoreObjectExternalReferences.tsx](opencti-platform/opencti-front/src/private/components/analyses/external_references/StixCoreObjectExternalReferences.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingDetails.jsx](opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingDetails.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingEditionOverview.jsx](opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingEditionOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/groupings/Root.tsx](opencti-platform/opencti-front/src/private/components/analyses/groupings/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysis.tsx](opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysis.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysisCreation.tsx](opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysisCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysisEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/MalwareAnalysisEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/Root.tsx](opencti-platform/opencti-front/src/private/components/analyses/malware_analyses/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/notes/Root.jsx](opencti-platform/opencti-front/src/private/components/analyses/notes/Root.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/OpinionPopover.tsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/OpinionPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinions.tsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinions.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsList.tsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsList.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsRadar.tsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsRadar.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsRadarDialog.tsx](opencti-platform/opencti-front/src/private/components/analyses/opinions/StixCoreObjectOpinionsRadarDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/analyses/reports/ReportDetails.jsx](opencti-platform/opencti-front/src/private/components/analyses/reports/ReportDetails.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/reports/ReportEditionOverview.jsx](opencti-platform/opencti-front/src/private/components/analyses/reports/ReportEditionOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/analyses/reports/Root.tsx](opencti-platform/opencti-front/src/private/components/analyses/reports/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/Channels.tsx](opencti-platform/opencti-front/src/private/components/arsenal/Channels.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/Malwares.tsx](opencti-platform/opencti-front/src/private/components/arsenal/Malwares.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/Tools.tsx](opencti-platform/opencti-front/src/private/components/arsenal/Tools.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/Vulnerabilities.tsx](opencti-platform/opencti-front/src/private/components/arsenal/Vulnerabilities.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/channels/ChannelKnowledge.jsx](opencti-platform/opencti-front/src/private/components/arsenal/channels/ChannelKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/channels/Root.tsx](opencti-platform/opencti-front/src/private/components/arsenal/channels/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/malwares/MalwareCard.tsx](opencti-platform/opencti-front/src/private/components/arsenal/malwares/MalwareCard.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/malwares/MalwareKnowledge.jsx](opencti-platform/opencti-front/src/private/components/arsenal/malwares/MalwareKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/malwares/Root.tsx](opencti-platform/opencti-front/src/private/components/arsenal/malwares/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/tools/Root.tsx](opencti-platform/opencti-front/src/private/components/arsenal/tools/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/tools/ToolKnowledge.jsx](opencti-platform/opencti-front/src/private/components/arsenal/tools/ToolKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/Root.tsx](opencti-platform/opencti-front/src/private/components/arsenal/vulnerabilities/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncident.tsx](opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncident.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncidentDetails.tsx](opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncidentDetails.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncidentEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_incidents/CaseIncidentEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_incidents/Root.tsx](opencti-platform/opencti-front/src/private/components/cases/case_incidents/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfi.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfi.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiDetails.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiDetails.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/Root.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRft.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRft.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftDetails.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftDetails.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfts/Root.tsx](opencti-platform/opencti-front/src/private/components/cases/case_rfts/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/feedbacks/Feedback.tsx](opencti-platform/opencti-front/src/private/components/cases/feedbacks/Feedback.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/feedbacks/FeedbackEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/feedbacks/FeedbackEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/feedbacks/Root.tsx](opencti-platform/opencti-front/src/private/components/cases/feedbacks/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTasksLine.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTasksLine.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTasksLines.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/CaseTasksLines.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/Root.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/TasksEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/TasksEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/tasksDataColumns.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/tasksDataColumns.tsx)
- [opencti-platform/opencti-front/src/private/components/common/CardListSkeleton.tsx](opencti-platform/opencti-front/src/private/components/common/CardListSkeleton.tsx)
- [opencti-platform/opencti-front/src/private/components/common/ai/AINLQ.tsx](opencti-platform/opencti-front/src/private/components/common/ai/AINLQ.tsx)
- [opencti-platform/opencti-front/src/private/components/common/bulk/useForceUpdate.ts](opencti-platform/opencti-front/src/private/components/common/bulk/useForceUpdate.ts)
- [opencti-platform/opencti-front/src/private/components/common/cards/GenericAttackCard.tsx](opencti-platform/opencti-front/src/private/components/common/cards/GenericAttackCard.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjects.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjects.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsInLine.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsInLine.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsLine.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsLine.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsLines.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjectsLines.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerHeader.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerHeader.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectPopover.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectPopover.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMapping.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMapping.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMappingLine.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMappingLine.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMappingLines.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsMappingLines.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsSuggestedMappingLine.tsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixCoreObjectsSuggestedMappingLine.tsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjectLine.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixDomainObjectLine.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectOrStixRelationshipLine.jsx](opencti-platform/opencti-front/src/private/components/common/containers/ContainerStixObjectOrStixRelationshipLine.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/related_containers/RelatedContainers.tsx](opencti-platform/opencti-front/src/private/components/common/containers/related_containers/RelatedContainers.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectEnrichment.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectEnrichment.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistory.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistoryLines.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistoryLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLabels.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLabels.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLatestHistory.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectLatestHistory.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectSharing.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectSharing.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectSharingList.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectSharingList.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/EntityStixCoreRelationships.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/EntityStixCoreRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFormStage.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFormStage.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromEntity.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromEntity.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromRelation.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromRelation.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromRelationStixDomainObjectsLines.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromRelationStixDomainObjectsLines.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipPopover.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipPopover.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsContextualView.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsContextualView.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesView.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesView.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesViewLines.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesViewLines.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsRelationshipsView.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsRelationshipsView.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicators.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicators.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicatorsContextualView.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicatorsContextualView.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicatorsEntitiesView.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicatorsEntitiesView.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectHeader.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectHeader.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectKnowledge.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectOverview.jsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntity.jsx](opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntity.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityContainer.tsx](opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityContainer.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityLine.tsx](opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityLine.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityLines.jsx](opencti-platform/opencti-front/src/private/components/common/stix_nested_ref_relationships/StixNestedRefRelationshipCreationFromEntityLines.jsx)
- [opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorWorkLine.tsx](opencti-platform/opencti-front/src/private/components/data/connectors/ConnectorWorkLine.tsx)
- [opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssEdition.jsx](opencti-platform/opencti-front/src/private/components/data/ingestionRss/IngestionRssEdition.jsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopover.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopoverToggleDialog.tsx](opencti-platform/opencti-front/src/private/components/data/playbooks/PlaybookPopoverToggleDialog.tsx)
- [opencti-platform/opencti-front/src/private/components/drafts/DraftPopover.tsx](opencti-platform/opencti-front/src/private/components/drafts/DraftPopover.tsx)
- [opencti-platform/opencti-front/src/private/components/entities/events/EventKnowledge.jsx](opencti-platform/opencti-front/src/private/components/entities/events/EventKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/individuals/IndividualAnalysis.jsx](opencti-platform/opencti-front/src/private/components/entities/individuals/IndividualAnalysis.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/individuals/IndividualKnowledge.jsx](opencti-platform/opencti-front/src/private/components/entities/individuals/IndividualKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/organizations/OrganizationAnalysis.jsx](opencti-platform/opencti-front/src/private/components/entities/organizations/OrganizationAnalysis.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/organizations/OrganizationKnowledge.jsx](opencti-platform/opencti-front/src/private/components/entities/organizations/OrganizationKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/organizations/Root.tsx](opencti-platform/opencti-front/src/private/components/entities/organizations/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/entities/sectors/SectorKnowledge.jsx](opencti-platform/opencti-front/src/private/components/entities/sectors/SectorKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/systems/SystemAnalysis.jsx](opencti-platform/opencti-front/src/private/components/entities/systems/SystemAnalysis.jsx)
- [opencti-platform/opencti-front/src/private/components/entities/systems/SystemKnowledge.jsx](opencti-platform/opencti-front/src/private/components/entities/systems/SystemKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/events/incidents/IncidentKnowledge.tsx](opencti-platform/opencti-front/src/private/components/events/incidents/IncidentKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/events/incidents/Root.tsx](opencti-platform/opencti-front/src/private/components/events/incidents/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationships.tsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/EntityStixSightingRelationships.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationship.tsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationship.tsx)
- [opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipHeader.tsx](opencti-platform/opencti-front/src/private/components/events/stix_sighting_relationships/StixSightingRelationshipHeader.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/administrative_areas/AdministrativeAreaEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/locations/administrative_areas/AdministrativeAreaEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/administrative_areas/AdministrativeAreaKnowledge.tsx](opencti-platform/opencti-front/src/private/components/locations/administrative_areas/AdministrativeAreaKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/administrative_areas/Root.tsx](opencti-platform/opencti-front/src/private/components/locations/administrative_areas/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/cities/CityEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/locations/cities/CityEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/cities/CityKnowledge.tsx](opencti-platform/opencti-front/src/private/components/locations/cities/CityKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/cities/Root.tsx](opencti-platform/opencti-front/src/private/components/locations/cities/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/countries/CountryEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/locations/countries/CountryEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/countries/CountryKnowledge.tsx](opencti-platform/opencti-front/src/private/components/locations/countries/CountryKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/countries/Root.tsx](opencti-platform/opencti-front/src/private/components/locations/countries/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/positions/PositionEditionOverview.jsx](opencti-platform/opencti-front/src/private/components/locations/positions/PositionEditionOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/locations/regions/RegionEditionOverview.tsx](opencti-platform/opencti-front/src/private/components/locations/regions/RegionEditionOverview.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/regions/RegionKnowledge.tsx](opencti-platform/opencti-front/src/private/components/locations/regions/RegionKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/locations/regions/Root.tsx](opencti-platform/opencti-front/src/private/components/locations/regions/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/Indicators.tsx](opencti-platform/opencti-front/src/private/components/observations/Indicators.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorCreation.tsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntities.jsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntities.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntitiesLines.jsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntitiesLines.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntityLine.jsx](opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorEntityLine.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/infrastructures/InfrastructureCreation.tsx](opencti-platform/opencti-front/src/private/components/observations/infrastructures/InfrastructureCreation.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/infrastructures/InfrastructureKnowledge.tsx](opencti-platform/opencti-front/src/private/components/observations/infrastructures/InfrastructureKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/infrastructures/Root.tsx](opencti-platform/opencti-front/src/private/components/observations/infrastructures/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableAddIndicators.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableAddIndicators.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableCreation.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableCreation.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableEditionOverview.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableEditionOverview.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableHeader.jsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableHeader.jsx)
- [opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntities.tsx](opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableNestedEntities.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplateTasks.tsx](opencti-platform/opencti-front/src/private/components/settings/case_templates/CaseTemplateTasks.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/AttackPatternKnowledge.jsx](opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/AttackPatternKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/techniques/courses_of_action/CourseOfActionKnowledge.jsx](opencti-platform/opencti-front/src/private/components/techniques/courses_of_action/CourseOfActionKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/techniques/courses_of_action/Root.jsx](opencti-platform/opencti-front/src/private/components/techniques/courses_of_action/Root.jsx)
- [opencti-platform/opencti-front/src/private/components/techniques/data_components/Root.tsx](opencti-platform/opencti-front/src/private/components/techniques/data_components/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/data_sources/Root.tsx](opencti-platform/opencti-front/src/private/components/techniques/data_sources/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativeKnowledge.jsx](opencti-platform/opencti-front/src/private/components/techniques/narratives/NarrativeKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/threats/Campaigns.tsx](opencti-platform/opencti-front/src/private/components/threats/Campaigns.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/IntrusionSets.tsx](opencti-platform/opencti-front/src/private/components/threats/IntrusionSets.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/ThreatActorsGroup.tsx](opencti-platform/opencti-front/src/private/components/threats/ThreatActorsGroup.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/ThreatActorsIndividual.tsx](opencti-platform/opencti-front/src/private/components/threats/ThreatActorsIndividual.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/campaigns/Campaign.tsx](opencti-platform/opencti-front/src/private/components/threats/campaigns/Campaign.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/campaigns/CampaignCard.tsx](opencti-platform/opencti-front/src/private/components/threats/campaigns/CampaignCard.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/campaigns/CampaignKnowledge.jsx](opencti-platform/opencti-front/src/private/components/threats/campaigns/CampaignKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/threats/campaigns/Root.tsx](opencti-platform/opencti-front/src/private/components/threats/campaigns/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSet.tsx](opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSet.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSetCard.tsx](opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSetCard.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSetKnowledge.jsx](opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/IntrusionSetKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/Root.tsx](opencti-platform/opencti-front/src/private/components/threats/intrusion_sets/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/Root.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroup.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroup.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroupCard.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroupCard.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroupKnowledge.jsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_group/ThreatActorGroupKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/AddIndividualsThreatActorIndividual.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/AddIndividualsThreatActorIndividual.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/AddPersonasThreatActorIndividual.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/AddPersonasThreatActorIndividual.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/Root.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividual.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividual.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualCard.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualCard.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualDetailsChips.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualDetailsChips.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualKnowledge.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorIndividualKnowledge.tsx)
- [opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorsIndividualCards.tsx](opencti-platform/opencti-front/src/private/components/threats/threat_actors_individual/ThreatActorsIndividualCards.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetConfigContext.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetConfigContext.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationAddStixCoreObjects.jsx](opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationAddStixCoreObjects.jsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationAddStixCoreObjectsLine.tsx](opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationAddStixCoreObjectsLine.tsx)
- [opencti-platform/opencti-front/src/utils/Card.tsx](opencti-platform/opencti-front/src/utils/Card.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useDraftContext.ts](opencti-platform/opencti-front/src/utils/hooks/useDraftContext.ts)
- [opencti-platform/opencti-front/tests_e2e/intrusionSet/createIntrusionSetRelationship.spec.ts](opencti-platform/opencti-front/tests_e2e/intrusionSet/createIntrusionSetRelationship.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/model/intrusionSet.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/intrusionSet.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/intrusionSetDetails.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/intrusionSetDetails.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/observable.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/observable.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/observableDetails.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/observableDetails.pageModel.ts)
- [opencti-platform/opencti-graphql/src/migrations/1668537693266-group_restrictions.js](opencti-platform/opencti-graphql/src/migrations/1668537693266-group_restrictions.js)

</details>



This page documents the technical implementation details of per-entity views and knowledge navigation within the OpenCTI React frontend. It covers the root and tab structures utilized across threats, arsenal, techniques, locations, cases, events, and observations. It also examines entity headers (`ContainerHeader`, `StixDomainObjectHeader`), overview panels (`StixDomainObjectOverview`, `ReportDetails`, `CaseRfiDetails`), edition overviews, contextual creation forms (`IndicatorCreationForm`, `StixCyberObservableCreation`), relationship views (`EntityStixCoreRelationshipsEntitiesView`), container integrations, history tracking, and notes/opinions components.

---

## 1. Entity Root Components and Tab Architecture

OpenCTI organizes entity navigation through root components (e.g., `Root.tsx` implementations under case, incident, and threat directories) that configure Relay preloaded queries, GraphQL subscriptions, and tab-based layouts via `StixDomainObjectMain`. 

When an entity route is loaded, the root component queries the backend via `usePreloadedQuery` and establishes real-time synchronization through Relay subscriptions (`useSubscription`). It splits the UI into standardized navigation tabs: `overview`, `knowledge`, `content`, `entities`, `observables`, and `files`.

```tsx
<StixDomainObjectMain
  entity={caseData}
  basePath={basePath}
  pages={{
    overview: <CaseRfi caseRfiData={caseData} enableReferences={enableReferences} />,
    knowledge: <CaseRfiKnowledgeComponent caseData={caseData} enableReferences={enableReferences} />,
    content: <StixCoreObjectContentRoot stixCoreObject={caseData} isContainer={true} />,
    entities: <ContainerStixDomainObjects container={caseData} enableReferences={enableReferences} />,
    observables: <ContainerStixCyberObservables container={caseData} enableReferences={enableReferences} />,
    files: <StixCoreObjectFilesAndHistory id={caseId} connectorsExport={connectorsForExport} connectorsImport={connectorsForImport} entity={caseData} />,
  }}
/>
```

Sources:
- opencti-platform/opencti-front/src/private/components/cases/case_rfis/Root.tsx [1-181]()
- opencti-platform/opencti-front/src/private/components/cases/case_rfts/Root.tsx [1-176]()
- opencti-platform/opencti-front/src/private/components/cases/case_incidents/Root.tsx [1-171]()
- opencti-platform/opencti-front/src/private/components/events/incidents/Root.tsx [1-169]()

---

## 2. Entity Headers and Control Layouts

Entity headers (`ContainerHeader` and `StixDomainObjectHeader`) render the primary title, confidence scores, creator information, markings, organization scoping, and action buttons (such as editing, deletion, export, quick subscription, playbook enrollment, and enrichment).

- `ContainerHeader`: Manages container-specific objects queries (`containerHeaderObjectsQuery`) and handles actions like export popovers, sharing lists (`StixCoreObjectSharingList`), and background active tasks (`StixCoreObjectActiveBackgroundTasks`).
- `StixDomainObjectHeader`: Handles field patches via `stixDomainObjectMutation` for inline or drawer-based updates on SDOs (aliases, assignees, participants, markings).

Permissions are evaluated using `useGranted` hooks with capabilities like `KNOWLEDGE_KNUPDATE`, `KNOWLEDGE_KNENRICHMENT`, and `KNOWLEDGE_KNUPDATE_KNDELETE`.

Sources:
- opencti-platform/opencti-front/src/private/components/common/containers/ContainerHeader.jsx [1-217]()
- opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectHeader.jsx [1-214]()

---

## 3. Overview Layout Customization and Detail Panels

The `Overview` tab uses customizable grid layouts driven by `useOverviewLayoutCustomization`. Components like `CaseRfi`, `ReportDetails`, and `StixDomainObjectOverview` render specific domain properties alongside distribution charts and related containers.

- `ReportDetails`: Fetches report-specific metadata (`published`, `report_types`, `description`) and uses `StixRelationshipsHorizontalBars` with an `entitiesDistributionDataSelection` configuration to display entity distribution graphs.
- `CaseRfi`: Renders case-specific workflows, task pagination lists (`CaseTasksLines`), assignees, and participant slots based on overview layout configurations.

Sources:
- opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfi.tsx [1-200]()
- opencti-platform/opencti-front/src/private/components/analyses/reports/ReportDetails.jsx [1-133]()

---

## 4. Knowledge Navigation and Relationship Views

The `Knowledge` tab provides deep relational exploration between entities. Components such as `EntityStixCoreRelationshipsEntitiesView` and `EntityStixCoreRelationshipsIndicatorsEntitiesView` manage table grids, column definitions, sorting, and contextual filtering for core relationships (`regardingOf`).

- `EntityStixCoreRelationshipsEntitiesView`: Configures `dataColumns` (entity type, name/value, author, creator, labels, created date, markings), builds `contextFilters` combining target object types and relationship rules, and integrates with `CreateRelationshipContext` to synchronize relationship creation dialogs (`StixCoreRelationshipCreationFromEntity`).
- `EntityStixCoreRelationshipsIndicatorsEntitiesView`: Tailors views specifically for indicator nodes linked via core relationships, supporting pattern types, validity windows, and scores.

Sources:
- opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesView.tsx [1-193]()
- opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/indicators/EntityStixCoreRelationshipsIndicatorsEntitiesView.tsx [1-190]()
- opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromEntity.tsx [1-192]()

---

## 5. Entity Creation Forms and Drawers

Creation dialogs and drawers allow users to instantiate new domain objects, observables, or indicators directly within context.

- `IndicatorCreationForm`: Validates inputs using `useDynamicSchemaCreationValidation` against dynamic platform settings (`useIsMandatoryAttribute`), handling patterns, valid-from/until dates, scores, confidence, and file attachments via `useMarkdownCreationFilesInput`. Mutations commit via `indicatorMutation`.
- `StixCyberObservableCreation`: Manages multi-type observable creation supporting `stixCyberObservableMutation` across 30+ SCO types (IPv4, Domain, Artifact, File, etc.) with bulk text input and contextual speed dials.
- `ContainerAddStixCoreObjects`: Coordinates adding existing or newly created SDOs/SCOs to containers, managing local storage persistence for view state, filtering, and speed-dial creation actions.

Sources:
- opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorCreation.tsx [1-155]()
- opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableCreation.jsx [1-172]()
- opencti-platform/opencti-front/src/private/components/common/containers/ContainerAddStixCoreObjects.jsx [1-202]()

---

## 6. Containers, History, and Notes/Opinions Panels

Entities aggregate associated operational data through specialized sub-components:

- `ContainerStixObjectsOrStixRelationships`: Surfaces containers (reports, groupings, cases) referencing the current entity.
- `StixCoreObjectLatestHistory` and `StixCoreObjectHistoryLines`: Render chronological audit logs of modifications made to the entity and its relationships.
- `StixCoreObjectOrStixCoreRelationshipNotes` and `StixCoreObjectOpinions`: Provide collaborative annotation layers where analysts can attach structured opinions and markdown notes.

Sources:
- opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfi.tsx [1-104]()
- opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectHistoryLines.tsx [1-50]()

---

## 7. Mermaid Diagrams

### 7.1 Natural Language Space to Code Entity Space: Entity Root Architecture

```mermaid
graph TD
  User["User Entity Navigation"] --> RootComp["Root.tsx (e.g. RootCaseRfiComponent)"]
  RootComp --> PreloadedQuery["usePreloadedQuery(RootCaseRfiCaseQuery)"]
  RootComp --> Subscription["useSubscription(RootCaseRfiCaseSubscription)"]
  RootComp --> Header["ContainerHeader.jsx"]
  RootComp --> MainLayout["StixDomainObjectMain.tsx"]
  
  MainLayout --> TabOverview["Overview Tab: CaseRfi.tsx"]
  MainLayout --> TabKnowledge["Knowledge Tab: KnowledgeView"]
  MainLayout --> TabEntities["Entities Tab: ContainerStixDomainObjects"]
  MainLayout --> TabObservables["Observables Tab: ContainerStixCyberObservables"]
  MainLayout --> TabFiles["Files Tab: StixCoreObjectFilesAndHistory"]

  style User fill:#f9f,stroke:#333,stroke-width:1px
  style RootComp fill:#bbf,stroke:#333,stroke-width:1px
  style PreloadedQuery fill:#bfb,stroke:#333,stroke-width:1px
  style MainLayout fill:#ffb,stroke:#333,stroke-width:1px
```

Sources:
- opencti-platform/opencti-front/src/private/components/cases/case_rfis/Root.tsx [1-181]()
- opencti-platform/opencti-front/src/private/components/common/containers/ContainerHeader.jsx [1-50]()

---

### 7.2 Code Entity Space: Knowledge Navigation and Relationship Creation Flow

```mermaid
flowchart LR
  subgraph "Knowledge Tab Views"
    View[EntityStixCoreRelationshipsEntitiesView.tsx]
    IndView[EntityStixCoreRelationshipsIndicatorsEntitiesView.tsx]
  end

  subgraph "Context and State"
    Ctx[CreateRelationshipContextProvider.tsx]
    LS[usePaginationLocalStorage]
  end

  subgraph "Creation & Mutation"
    CreateModal[StixCoreRelationshipCreationFromEntity.tsx]
    IndCreate[IndicatorCreation.tsx]
    ObsCreate[StixCyberObservableCreation.jsx]
  end

  View --> LS
  View --> Ctx
  Ctx --> CreateModal
  CreateModal --> StixRelMutation["stixCoreRelationshipAddMutation"]
  IndCreate --> IndicatorMutation["IndicatorCreationMutation"]
  ObsCreate --> ObservableMutation["StixCyberObservableCreationMutation"]

  style View fill:#eef,stroke:#000
  style Ctx fill:#efe,stroke:#000
  style CreateModal fill:#fbb,stroke:#000
  style StixRelMutation fill:#bfb,stroke:#000
```

Sources:
- opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/views/EntityStixCoreRelationshipsEntitiesView.tsx [1-193]()
- opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipCreationFromEntity.tsx [1-50]()
- opencti-platform/opencti-front/src/private/components/observations/indicators/IndicatorCreation.tsx [38-53]()
- opencti-platform/opencti-front/src/private/components/observations/stix_cyber_observables/StixCyberObservableCreation.jsx [69-164]()

---

# Page: Graph Visualization and Investigations

# Graph Visualization and Investigations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/index.d.ts](opencti-platform/opencti-front/index.d.ts)
- [opencti-platform/opencti-front/src/components/graph/Graph.tsx](opencti-platform/opencti-front/src/components/graph/Graph.tsx)
- [opencti-platform/opencti-front/src/components/graph/GraphContainerCorrelation.tsx](opencti-platform/opencti-front/src/components/graph/GraphContainerCorrelation.tsx)
- [opencti-platform/opencti-front/src/components/graph/GraphContainerKnowledge.tsx](opencti-platform/opencti-front/src/components/graph/GraphContainerKnowledge.tsx)
- [opencti-platform/opencti-front/src/components/graph/GraphContext.tsx](opencti-platform/opencti-front/src/components/graph/GraphContext.tsx)
- [opencti-platform/opencti-front/src/components/graph/SimpleGraph2D.tsx](opencti-platform/opencti-front/src/components/graph/SimpleGraph2D.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/GraphLoadingAlert.tsx](opencti-platform/opencti-front/src/components/graph/components/GraphLoadingAlert.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/GraphToolbarRemoveConfirm.tsx](opencti-platform/opencti-front/src/components/graph/components/GraphToolbarRemoveConfirm.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/LassoSelection.tsx](opencti-platform/opencti-front/src/components/graph/components/LassoSelection.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/RectangleSelection.test.tsx](opencti-platform/opencti-front/src/components/graph/components/RectangleSelection.test.tsx)
- [opencti-platform/opencti-front/src/components/graph/components/RelationSelection.tsx](opencti-platform/opencti-front/src/components/graph/components/RelationSelection.tsx)
- [opencti-platform/opencti-front/src/components/graph/utils/graphUtils.ts](opencti-platform/opencti-front/src/components/graph/utils/graphUtils.ts)
- [opencti-platform/opencti-front/src/components/graph/utils/useGraphInteractions.ts](opencti-platform/opencti-front/src/components/graph/utils/useGraphInteractions.ts)
- [opencti-platform/opencti-front/src/components/graph/utils/useGraphPainter.ts](opencti-platform/opencti-front/src/components/graph/utils/useGraphPainter.ts)
- [opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.test.ts](opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.test.ts)
- [opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.ts](opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.ts)
- [opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingKnowledge.jsx](opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx](opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiKnowledge.jsx](opencti-platform/opencti-front/src/private/components/cases/case_rfis/CaseRfiKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftKnowledge.jsx](opencti-platform/opencti-front/src/private/components/cases/case_rfts/CaseRftKnowledge.jsx)
- [opencti-platform/opencti-front/src/private/components/common/containers/KnowledgeGraphQuery.tsx](opencti-platform/opencti-front/src/private/components/common/containers/KnowledgeGraphQuery.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipInference.jsx](opencti-platform/opencti-front/src/private/components/common/stix_core_relationships/StixCoreRelationshipInference.jsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatterns.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatterns.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChain.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChain.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainContainer.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainContainer.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainMatrix.tsx](opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainMatrix.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrix.tsx](opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrix.tsx)
- [opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrixColumns.tsx](opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrixColumns.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx](opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx)

</details>



This page documents the graph visualization and investigation capabilities within the OpenCTI React frontend. It details the core graph component stack (`Graph.tsx`, `GraphContext`, interaction hooks, parsers, toolbars), knowledge and correlation views across various entity contexts, MITRE ATT&CK kill chain matrices, and interactive investigation workspaces.

---

## 1. Core Graph Component Stack

The graph visualization system is built on top of `react-force-graph-2d` and `react-force-graph-3d`. The architecture separates rendering (`Graph.tsx`), state (`GraphContext`), interaction handlers (`useGraphInteractions`), layout parsing (`useGraphParser`), and custom styling (`useGraphPainter`).

### `Graph.tsx`
`Graph` is the central rendering wrapper that selects between `ForceGraph2D` and `ForceGraph3D` based on `mode3D` state [opencti-platform/opencti-front/src/components/graph/Graph.tsx:144-170]. It integrates:
- `useResizeObserver` for dynamic sizing inside parent layout containers [opencti-platform/opencti-front/src/components/graph/Graph.tsx:30].
- `RectangleSelection`, `LassoSelection`, and `RelationSelection` components for freeform and bound node/link batch selections [opencti-platform/opencti-front/src/components/graph/Graph.tsx:137-190].
- `useGraphPainter` callbacks for node/link canvas rendering and custom three.js objects [opencti-platform/opencti-front/src/components/graph/Graph.tsx:73-85].
- `useGraphInteractions` for handling drag-end positional persistence and node/link click events [opencti-platform/opencti-front/src/components/graph/Graph.tsx:110-134].

### `GraphContext` and State Management
`GraphContext` provides a unified state container supplying nodes, links, raw object positions (`OctiGraphPositions`), filters, and viewport zoom levels to all child components and interaction hooks.

### Interaction and Parsing Hooks
- `useGraphInteractions`: Manages state transitions for 3D toggles, tree layout directions (`modeTree`), force simulation parameters (`withForces`), node/link selections, relationship creation modes, and zoom levels [opencti-platform/opencti-front/src/components/graph/utils/useGraphInteractions.ts:52-207].
- `useGraphParser`: Transforms raw OpenCTI domain objects (`ObjectToParse`) into normalized `GraphNode` and `GraphLink` structures, computing representative names, icons (`GRAPH_IMAGES`), and colors (`itemColor`) [opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.ts:10-175].

Title: Graph Component Stack Architecture
```mermaid
flowchart TD
  Parent["ParentContainer"] --> GraphComp["Graph.tsx"]
  GraphComp --> Context["GraphContext"]
  Context --> Interacting["useGraphInteractions.ts"]
  Context --> Parsing["useGraphParser.ts"]
  Context --> Painting["useGraphPainter.ts"]
  Interacting --> Force2D["ForceGraph2D"]
  Interacting --> Force3D["ForceGraph3D"]
  Painting --> Force2D
  Painting --> Force3D
```
Sources:
- `opencti-platform/opencti-front/src/components/graph/Graph.tsx:1-228`
- `opencti-platform/opencti-front/src/components/graph/utils/useGraphInteractions.ts:1-207`
- `opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.ts:1-175`

---

## 2. Knowledge and Correlation Graphs

Specialized container views embed graph visualizations to explore relationships around specific analytical objects such as Incidents, RFI/RFT Cases, and Groupings.

### Knowledge Views
Components such as `IncidentKnowledge.jsx`, `GroupingKnowledge.jsx`, `CaseRftKnowledge.jsx`, and `CaseRfiKnowledge.jsx` configure routing for sub-views like `/graph`, `/correlation`, `/matrix`, and `/timeline` [opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx:163-190, opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingKnowledge.jsx:71-141].
- **Knowledge Graphs** fetch associated container entities via Relay queries (e.g., `incidentKnowledgeGraphQuery`, `groupingKnowledgeGraphQuery`) and pass them to graph renderers [opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx:178-190].
- **Correlation Graphs** display connections and overlaps across shared observables or contextual characteristics.

Title: Knowledge View Routing and Data Flow
```mermaid
flowchart LR
  Container["Container Header"] --> Router["React Router Routes"]
  Router -->|" /graph " | QRenderer["QueryRenderer"]
  QRenderer -->|" Relay Data " | KnowledgeGraph["KnowledgeGraph Component"]
  KnowledgeGraph -->|" Parsed Nodes/Edges " | GraphStack["Graph.tsx"]
```
Sources:
- `opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx:1-194`
- `opencti-platform/opencti-front/src/private/components/analyses/groupings/GroupingKnowledge.jsx:1-170`

---

## 3. Attack Pattern Kill Chain Matrices

The attack pattern kill chain view maps MITRE ATT&CK and custom kill chain phases against associated attack patterns and security coverage metrics.

### Key Components
- `StixDomainObjectAttackPatternsKillChain.tsx`: Manages query loading (`stixDomainObjectAttackPatternsKillChainQuery`), state for selected kill chains (`selectedKillChain`), and filter options [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChain.tsx:51-148].
- `StixDomainObjectAttackPatternsKillChainMatrix.tsx`: Acts as a bridge to `AttackPatternsMatrix`, extracting edge nodes and passing parameters [opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainMatrix.tsx:17-40].
- `AttackPatternsMatrixColumns.tsx`: Renders phase columns, handles cell hover states, computes coverage via `isSubAttackPatternCovered()`, and manages styling via `getBoxStyles()` [opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrixColumns.tsx:95-142].

Title: Attack Pattern Matrix Architecture
```mermaid
flowchart TD
  Container["StixDomainObjectAttackPatternsKillChainContainer.tsx"] --> KillChain["StixDomainObjectAttackPatternsKillChain.tsx"]
  KillChain --> MatrixWrap["StixDomainObjectAttackPatternsKillChainMatrix.tsx"]
  MatrixWrap --> BaseMatrix["AttackPatternsMatrix.tsx"]
  BaseMatrix --> Columns["AttackPatternsMatrixColumns.tsx"]
  Columns --> Styling["getBoxStyles() & isSubAttackPatternCovered()"]
```
Sources:
- `opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChain.tsx:1-148`
- `opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainContainer.tsx:1-203`
- `opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChainMatrix.tsx:1-42`
- `opencti-platform/opencti-front/src/private/components/techniques/attack_patterns/attack_patterns_matrix/AttackPatternsMatrixColumns.tsx:1-187`

---

## 4. Investigation Workspaces

Investigation Workspaces provide dedicated scratchpads for analysts to build, query, and manipulate interactive knowledge graphs.

### Implementation Details
- `InvestigationGraph.tsx`: Loads workspace metadata (`investigationGraphFragment`) and paginated workspace objects (`investigationGraphObjectsQuery`) [opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx:36-64].
- Integrates `GraphProvider` and `Graph` with `GraphToolbar` to support actions like node expansion, batch deletion, filtering, and layout rearrangement.
- Serializes graph state and positional layouts for persistence within workspace manifests using base64 encoding helpers (`serializeObjectB64`, `deserializeObjectB64`) [opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx:22].

Sources:
- `opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx:1-203`

---

## 5. Summary: Natural Language to Code Entity Mapping

Title: Natural Language to Code Mapping for Graphs
```mermaid
graph LR
  subgraph "Natural Language Space"
    NL1["Core Graph Engine"]
    NL2["Interaction Controller"]
    NL3["Data Parser"]
    NL4["Incident Knowledge View"]
    NL5["Attack Pattern Matrix"]
    NL6["Investigation Workspace"]
  end
  subgraph "Code Entity Space"
    C1["Graph.tsx"]
    C2["useGraphInteractions.ts"]
    C3["useGraphParser.ts"]
    C4["IncidentKnowledge.jsx"]
    C5["StixDomainObjectAttackPatternsKillChain.tsx"]
    C6["InvestigationGraph.tsx"]
  end

  NL1 --> C1
  NL2 --> C2
  NL3 --> C3
  NL4 --> C4
  NL5 --> C5
  NL6 --> C6
```
Sources:
- `opencti-platform/opencti-front/src/components/graph/Graph.tsx:1-228`
- `opencti-platform/opencti-front/src/components/graph/utils/useGraphInteractions.ts:1-207`
- `opencti-platform/opencti-front/src/components/graph/utils/useGraphParser.ts:1-175`
- `opencti-platform/opencti-front/src/private/components/cases/case_incidents/IncidentKnowledge.jsx:1-194`
- `opencti-platform/opencti-front/src/private/components/common/stix_domain_objects/StixDomainObjectAttackPatternsKillChain.tsx:1-148`
- `opencti-platform/opencti-front/src/private/components/workspaces/investigations/InvestigationGraph.tsx:1-203`

---

# Page: Dashboards and Widgets

# Dashboards and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/ExportButtons.jsx](opencti-platform/opencti-front/src/components/ExportButtons.jsx)
- [opencti-platform/opencti-front/src/components/dashboard/WidgetListCoreObjects.tsx](opencti-platform/opencti-front/src/components/dashboard/WidgetListCoreObjects.tsx)
- [opencti-platform/opencti-front/src/private/components/common/audits/AuditsNumber.tsx](opencti-platform/opencti-front/src/private/components/common/audits/AuditsNumber.tsx)
- [opencti-platform/opencti-front/src/private/components/common/drafts/DraftsNumber.tsx](opencti-platform/opencti-front/src/private/components/common/drafts/DraftsNumber.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsDistributionList.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsDistributionList.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsDonut.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsDonut.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsHorizontalBars.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsHorizontalBars.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsList.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsList.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsMultiHorizontalBars.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsMultiHorizontalBars.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsNumber.tsx](opencti-platform/opencti-front/src/private/components/common/stix_core_objects/StixCoreObjectsNumber.tsx)
- [opencti-platform/opencti-front/src/private/components/common/stix_relationships/StixRelationshipsNumber.tsx](opencti-platform/opencti-front/src/private/components/common/stix_relationships/StixRelationshipsNumber.tsx)
- [opencti-platform/opencti-front/src/private/components/data/import/Root.tsx](opencti-platform/opencti-front/src/private/components/data/import/Root.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/Group.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionContainer.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionContainer.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionMarkings.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionMarkings.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionRoles.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionRoles.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionUsers.tsx](opencti-platform/opencti-front/src/private/components/settings/groups/GroupEditionUsers.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/CapabilitiesList.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/CapabilitiesList.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/Role.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/Role.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/RoleEdition.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/RoleEdition.tsx)
- [opencti-platform/opencti-front/src/private/components/settings/roles/RoleEditionCapabilities.tsx](opencti-platform/opencti-front/src/private/components/settings/roles/RoleEditionCapabilities.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.utils.test.ts](opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.utils.test.ts)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.utils.ts](opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.utils.ts)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.test.ts](opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.test.ts)
- [opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.tsx](opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.tsx)
- [opencti-platform/opencti-front/src/private/components/widgets/useWidgetConfigValidateForm.tsx](opencti-platform/opencti-front/src/private/components/widgets/useWidgetConfigValidateForm.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/PublicDashboardCreationForm.tsx](opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/PublicDashboardCreationForm.tsx)
- [opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/public-dashboard-utils.ts](opencti-platform/opencti-front/src/private/components/workspaces/dashboards/public_dashboards/public-dashboard-utils.ts)
- [opencti-platform/opencti-front/src/public/components/PublicDashboard.tsx](opencti-platform/opencti-front/src/public/components/PublicDashboard.tsx)
- [opencti-platform/opencti-front/src/public/components/dashboard/stix_core_objects/PublicStixCoreObjectsList.tsx](opencti-platform/opencti-front/src/public/components/dashboard/stix_core_objects/PublicStixCoreObjectsList.tsx)
- [opencti-platform/opencti-front/src/public/components/dashboard/stix_relationships/PublicStixRelationshipsList.tsx](opencti-platform/opencti-front/src/public/components/dashboard/stix_relationships/PublicStixRelationshipsList.tsx)
- [opencti-platform/opencti-front/src/utils/filters/filtersUtils.test.tsx](opencti-platform/opencti-front/src/utils/filters/filtersUtils.test.tsx)
- [opencti-platform/opencti-front/src/utils/hooks/useEntityTranslation.test.ts](opencti-platform/opencti-front/src/utils/hooks/useEntityTranslation.test.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useEntityTranslation.ts](opencti-platform/opencti-front/src/utils/hooks/useEntityTranslation.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useGranted.test.ts](opencti-platform/opencti-front/src/utils/hooks/useGranted.test.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useImportAccess.test.ts](opencti-platform/opencti-front/src/utils/hooks/useImportAccess.test.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useImportAccess.ts](opencti-platform/opencti-front/src/utils/hooks/useImportAccess.ts)
- [opencti-platform/opencti-front/src/utils/hooks/useSensitiveModifications.ts](opencti-platform/opencti-front/src/utils/hooks/useSensitiveModifications.ts)
- [opencti-platform/opencti-front/src/utils/tests/PublicDashboardUtils.test.ts](opencti-platform/opencti-front/src/utils/tests/PublicDashboardUtils.test.ts)
- [opencti-platform/opencti-front/src/utils/widget/widgetUtils.test.tsx](opencti-platform/opencti-front/src/utils/widget/widgetUtils.test.tsx)
- [opencti-platform/opencti-front/src/utils/widget/widgetUtils.tsx](opencti-platform/opencti-front/src/utils/widget/widgetUtils.tsx)
- [opencti-platform/opencti-front/tests_e2e/auth.setup.ts](opencti-platform/opencti-front/tests_e2e/auth.setup.ts)
- [opencti-platform/opencti-front/tests_e2e/dashboard/dashboard.spec.ts](opencti-platform/opencti-front/tests_e2e/dashboard/dashboard.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/entitySetting.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/entitySetting.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/retentionRule.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/retentionRule.data.ts)
- [opencti-platform/opencti-front/tests_e2e/dataForTesting/settings.data.ts](opencti-platform/opencti-front/tests_e2e/dataForTesting/settings.data.ts)
- [opencti-platform/opencti-front/tests_e2e/enableReferences/addReportObservable.spec.ts](opencti-platform/opencti-front/tests_e2e/enableReferences/addReportObservable.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/model/dashboard.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/dashboard.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/dashboardDetails.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/dashboardDetails.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/model/field/TextField.pageModel.ts](opencti-platform/opencti-front/tests_e2e/model/field/TextField.pageModel.ts)
- [opencti-platform/opencti-front/tests_e2e/settings/entitySettings.spec.ts](opencti-platform/opencti-front/tests_e2e/settings/entitySettings.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/settings/parameters.spec.ts](opencti-platform/opencti-front/tests_e2e/settings/parameters.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/settings/retention.spec.ts](opencti-platform/opencti-front/tests_e2e/settings/retention.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/settings/themes.spec.ts](opencti-platform/opencti-front/tests_e2e/settings/themes.spec.ts)
- [opencti-platform/opencti-front/tests_e2e/z_logout.spec.ts](opencti-platform/opencti-front/tests_e2e/z_logout.spec.ts)
- [opencti-platform/opencti-graphql/src/graphql/authDirective.ts](opencti-platform/opencti-graphql/src/graphql/authDirective.ts)
- [opencti-platform/opencti-graphql/src/modules/case/case-template/case-template.graphql](opencti-platform/opencti-graphql/src/modules/case/case-template/case-template.graphql)
- [opencti-platform/opencti-graphql/src/modules/form/form.graphql](opencti-platform/opencti-graphql/src/modules/form/form.graphql)
- [opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper.graphql](opencti-platform/opencti-graphql/src/modules/internal/csvMapper/csvMapper.graphql)
- [opencti-platform/opencti-graphql/src/modules/internal/jsonMapper/jsonMapper.graphql](opencti-platform/opencti-graphql/src/modules/internal/jsonMapper/jsonMapper.graphql)
- [opencti-platform/opencti-graphql/src/modules/notifier/notifier.graphql](opencti-platform/opencti-graphql/src/modules/notifier/notifier.graphql)
- [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts](opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-utils.ts](opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-utils.ts)
- [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard.graphql](opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard.graphql)
- [opencti-platform/opencti-graphql/src/modules/task/task-template/task-template.graphql](opencti-platform/opencti-graphql/src/modules/task/task-template/task-template.graphql)
- [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts](opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/workspace/workspace-resolver.ts](opencti-platform/opencti-graphql/src/modules/workspace/workspace-resolver.ts)
- [opencti-platform/opencti-graphql/src/modules/workspace/workspace.graphql](opencti-platform/opencti-graphql/src/modules/workspace/workspace.graphql)
- [opencti-platform/opencti-graphql/src/utils/fileToContent.ts](opencti-platform/opencti-graphql/src/utils/fileToContent.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/workspace-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/workspace-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/graphql/authDirective-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/graphql/authDirective-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-distribution-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-distribution-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-getWidgetArguments-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-getWidgetArguments-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-utils-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/publicDashboard/publicDashboard-utils-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/user/isUserInPlatformOrganization-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/user/isUserInPlatformOrganization-test.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-data.ts](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-data.ts)
- [opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-test.js](opencti-platform/opencti-graphql/tests/03-integration/02-resolvers/publicDashboard-test.js)

</details>



## Purpose and Scope

This section documents the **Dashboards and Widgets** subsystem in OpenCTI. It covers custom dashboards (workspaces), widget configuration, data selection parameters, visualization types (distribution, list, timeseries), public dashboards, export flows, and the underlying backend domain logic, GraphQL resolvers, and access control models.

---

## 1. Overview: Dashboards as Workspaces

In OpenCTI, dashboards are implemented as a specialized type of workspace (`Workspace` entity) where the `type` field is set to `"dashboard"` (investigations use `"investigation"`). A workspace acts as a container organizing investigated entities, a JSON configuration manifest of widgets, and authorized members.

The workspace GraphQL schema defines entities and connection methods in `opencti-graphql/src/modules/workspace/workspace.graphql` [opencti-platform/opencti-graphql/src/modules/workspace/workspace.graphql:1-45](). Key fields include `manifest`, `investigated_entities_ids`, `authorizedMembers`, and `objects`.

```graphql
type Workspace implements InternalObject & BasicObject {
    id: ID!
    entity_type: String!
    type: String
    name: String!
    description: String
    manifest: String
    investigated_entities_ids: [String]
    authorizedMembers: [MemberAccess!]!
    currentUserAccessRight: String
    objects(first: Int, after: ID): StixObjectOrStixRelationshipRefConnection
}
```

Sources:
- `opencti-platform/opencti-graphql/src/modules/workspace/workspace.graphql:1-45`

---

## 2. Backend Domain Logic for Workspaces and Widgets

Workspace management and widget domain logic reside primarily in `workspace-domain.ts`. 

### Key Functions and Classes

- `findById(context, user, workspaceId)`: Resolves a workspace by ID, handling the special platform-wide dashboard identifier `PLATFORM_DASHBOARD` (`cf093b57-713f-404b-a210-a1c5c8cb3791`) [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:36-58]().
- `findAllWorkspaces(context, user, args)`: Retrieves all workspaces [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:61-63]().
- `addWorkspace(context, user, input)`: Instantiates a workspace after verifying user capabilities (`EXPLORE_EXUPDATE` for dashboards, `INVESTIGATION_INUPDATE` for investigations) [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:162-176]().
- `objects(context, user, workspace, args)`: Evaluates `investigated_entities_ids` and fetches associated entities or relationships via `fullEntitiesOrRelationsConnection` or `pageEntitiesOrRelationsConnection` [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:102-118]().
- `workspaceEditAuthorizedMembers(...)`: Updates access control lists via `editAuthorizedMembers` [opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:69-84]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:36-176`

---

## 3. Widget Configuration, Visualization Types, and Data Selection

Widgets are structured within the workspace manifest. The frontend provides configuration utilities in `widgetUtils.tsx`, defining available visualization types such as `attribute`, `text`, `number`, `list`, `distribution-list`, `vertical-bar`, `line`, `area`, `timeline`, `donut`, `horizontal-bar`, `radar`, `polar-area`, `heatmap`, `tree`, `map`, `bookmark`, and `wordcloud` [opencti-platform/opencti-front/src/utils/widget/widgetUtils.tsx:26-207]().

### Widget Parameters and Attributes

Widget creation parameters (`WidgetCreationParameters.tsx`) manage sorting attributes (`created`, `created_at`, `modified`, `name`, `entity_type`, etc.) and data selection limits [opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.tsx:45-78]. Default columns for relationships and entities are defined in `WidgetListsDefaultColumns.tsx` [opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.tsx:1-28].

```mermaid
graph TD
  A[WidgetCreationParameters.tsx] -->|Uses| B[widgetUtils.tsx]
  A -->|Uses| C[WidgetListsDefaultColumns.tsx]
  B -->|Defines Types| D[WidgetVisualizationTypes]
  C -->|Provides Columns| E[DefaultWidgetColumns]
```

Sources:
- `opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.tsx:45-78`
- `opencti-platform/opencti-front/src/utils/widget/widgetUtils.tsx:26-207`
- `opencti-platform/opencti-front/src/private/components/widgets/WidgetListsDefaultColumns.tsx:1-28`

---

## 4. Public Dashboards and Access Model

Public dashboards allow external, unauthenticated (or restricted) viewing of dashboards via a unique URI key.

### Domain Implementation

- Managed via `PublicDashboard` entities (`ENTITY_TYPE_PUBLIC_DASHBOARD`) [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:4-67]().
- `getPublicDashboardByUriKey(context, uri_key)`: Loads a public dashboard matching the secret URI key using system privileges [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:109-128]().
- `createPublicManifest(...)`: Strips sensitive filter criteria and data selections from widget manifests, retaining only display configurations [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:164-185]().
- `getAllowedMarkings(...)`: Restricts query results based on the public dashboard's configured marking definitions [opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:130-142]().

Sources:
- `opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:4-185`

---

## 5. Frontend Components and Export Flows

The React frontend manages workspaces through specialized views and controllers:
- `Workspaces.tsx`: Renders lists of dashboards or investigations with Relay pagination and filtering.
- `WorkspaceHeader.tsx`: Exposes export actions, import dialogs, and editing controls.
- `ExportButtons.jsx`: Handles dashboard export to PDF, PNG image (via html2canvas/jspdf utilities), and CSV format, temporarily hiding navigation and refresh elements during rendering [opencti-platform/opencti-front/src/components/ExportButtons.jsx:70-195]().

Sources:
- `opencti-platform/opencti-front/src/components/ExportButtons.jsx:70-195`

---

## 6. System Architecture & Code Mapping

### Diagram: Natural Language Space to Code Entity Space (Backend Workspaces)

```mermaid
graph TB
  subgraph NaturalLanguage["Natural Language Space"]
    NL1["Dashboard Workspace CRUD"]
    NL2["Workspace Object Query"]
    NL3["Public Dashboard Access"]
  end

  subgraph CodeSpace["Code Entity Space"]
    C1["workspace-domain.ts: addWorkspace() & findById()"]
    C2["workspace-domain.ts: objects()"]
    C3["publicDashboard-domain.ts: getPublicDashboardByUriKey()"]
  end

  NL1 --> C1
  NL2 --> C2
  NL3 --> C3
```

Sources:
- `opencti-platform/opencti-graphql/src/modules/workspace/workspace-domain.ts:36-176`
- `opencti-platform/opencti-graphql/src/modules/publicDashboard/publicDashboard-domain.ts:109-128`

### Diagram: Natural Language Space to Code Entity Space (Frontend Widgets)

```mermaid
graph TB
  subgraph NaturalLanguage["Natural Language Space"]
    NL_W1["Widget Visualization Definitions"]
    NL_W2["Widget Creation Parameters & Columns"]
    NL_W3["Dashboard Export Actions"]
  end

  subgraph CodeSpace["Code Entity Space"]
    CW1["widgetUtils.tsx: widgetVisualizationTypes"]
    CW2["WidgetCreationParameters.tsx & WidgetListsDefaultColumns.tsx"]
    CW3["ExportButtons.jsx: exportImage() & exportPdf()"]
  end

  NL_W1 --> CW1
  NL_W2 --> CW2
  NL_W3 --> CW3
```

Sources:
- `opencti-platform/opencti-front/src/utils/widget/widgetUtils.tsx:26-207`
- `opencti-platform/opencti-front/src/private/components/widgets/WidgetCreationParameters.tsx:45-78`
- `opencti-platform/opencti-front/src/components/ExportButtons.jsx:70-195`

---

## Summary

OpenCTI's dashboard and widget architecture combines persistent workspace entities (`Workspace`, `PublicDashboard`), flexible JSON widget manifests, visualization mapping (`widgetUtils.tsx`), and secure public rendering paths (`publicDashboard-domain.ts`).

---

# Page: Design System Migration (FDS) and Dynamic Forms

# Design System Migration (FDS) and Dynamic Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opencti-platform/opencti-front/src/components/Theme.d.ts](opencti-platform/opencti-front/src/components/Theme.d.ts)
- [opencti-platform/opencti-front/src/components/ThemeDark.ts](opencti-platform/opencti-front/src/components/ThemeDark.ts)
- [opencti-platform/opencti-front/src/components/ThemeLight.ts](opencti-platform/opencti-front/src/components/ThemeLight.ts)
- [opencti-platform/opencti-front/src/private/components/data/forms/Form.d.ts](opencti-platform/opencti-front/src/private/components/data/forms/Form.d.ts)
- [opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx](opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx)
- [opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.ts](opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.ts)
- [opencti-platform/opencti-front/src/private/components/data/forms/view/FormFieldRenderer.tsx](opencti-platform/opencti-front/src/private/components/data/forms/view/FormFieldRenderer.tsx)
- [opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx](opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx)
- [opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts](opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts)
- [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts](opencti-platform/opencti-graphql/src/modules/form/form-domain.ts)
- [opencti-platform/opencti-graphql/src/modules/form/form-types.ts](opencti-platform/opencti-graphql/src/modules/form/form-types.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/modules/forms/form-domain-test.ts](opencti-platform/opencti-graphql/tests/01-unit/modules/forms/form-domain-test.ts)

</details>



## Purpose and Scope
This page documents two major subsystems within the OpenCTI platform:
1. **The Filigran Design System (FDS) Migration Tooling**: The architectural token integration, custom theme adaptations (`ThemeLight.ts`, `ThemeDark.ts`), and the `fds-migration/` migration tooling used to systematically transition the frontend from legacy Material-UI (MUI) components to FDS.
2. **The Dynamic Form Builder Module**: The end-to-end data intake framework comprising backend domain services (`form-domain.ts`), schema definitions (`form-types.ts`), schema editing (`FormSchemaEditor.tsx`), and runtime form rendering and validation (`FormView.tsx`, `FormFieldRenderer.tsx`, `FormViewUtils.ts`).

---

## 1. Filigran Design System (FDS) Migration Tooling & Architecture

### FDS Tokens and Code Generation
OpenCTI integrates the **Filigran Design System (FDS)** to establish a unified visual language across its platform ecosystem (including OpenCTI, OpenAEV, etc.). Token definitions are auto-generated and imported into the front-end codebase from `@filigran/design-system` packages, yielding typed color variables and elevation scales (`FDS.colors.light` and `FDS.colors.dark`) [opencti-platform/opencti-front/src/components/ThemeLight.ts:7-18]().

### Theme Integration (`ThemeLight` and `ThemeDark`)
The application themes wrap standard Material-UI theme structures with FDS token values. 
* **Light Theme (`ThemeLight.ts`)**: Initializes default backgrounds, brand colors, and feedback palettes directly from FDS tokens (e.g., `--color-filigran-brand-primary`, `--bg-elevation-default-layer-0`) [opencti-platform/opencti-front/src/components/ThemeLight.ts:11-18](). Severity levels map to FDS feedback tokens [opencti-platform/opencti-front/src/components/ThemeLight.ts:123-132]().
* **Dark Theme (`ThemeDark.ts`)**: Configures dark-mode elevation layers (`--bg-elevation-default-layer-0..3`), brand families, and design system color palettes (`designSystem` object with primary, secondary, destructive, and ia variants) [opencti-platform/opencti-front/src/components/ThemeDark.ts:11-161]().
* **TypeScript Augmentations (`Theme.d.ts`)**: Extends MUI module declarations to recognize custom theme slices such as `border`, `gradient`, `ai`, `ee`, `xtmhub`, `severity`, and the `DesignSystemPalette` type specifications [opencti-platform/opencti-front/src/components/Theme.d.ts:45-117]().

### Diagram: FDS Token & Theme Integration Architecture
```mermaid
graph TD
  A["FDS Token Package (@filigran/design-system)"] -->|Generates| B["fds-tokens.generated.ts"]
  B --> C["ThemeLight.ts"]
  B --> D["ThemeDark.ts"]
  C --> E["ExtendedThemeOptions (Theme.d.ts)"]
  D --> E
  E --> F["MUI Theme Provider (ThemeProvider)"]
  F --> G["React Components & FDS Primitives"]

  subName1["Sources"]
  style subName1 fill:none,stroke:none
  click A href ""
  click B href ""
  click C href "[opencti-platform/opencti-front/src/components/ThemeLight.ts:7-18]()"
  click D href "[opencti-platform/opencti-front/src/components/ThemeDark.ts:7-19]()"
  click E href "[opencti-platform/opencti-front/src/components/Theme.d.ts:45-117]()"
```
Sources: [opencti-platform/opencti-front/src/components/ThemeLight.ts:7-18](), [opencti-platform/opencti-front/src/components/ThemeDark.ts:7-19](), [opencti-platform/opencti-front/src/components/Theme.d.ts:45-117]()

### Migration Tooling & Conformity (`fds-migration/`)
To govern the transition from legacy MUI components to FDS primitives, OpenCTI maintains migration tooling under `fds-migration/`:
* **Census & Token Mapping**: Scripts scan source files to track legacy props, hardcoded color codes, and MUI component usages against approved FDS replacements.
* **Conformity & Regression Checks**: Automated regression scripts analyze code structures to verify adherence to design system guidelines and prevent regressions (e.g. tracking exceptions via comments like `// fds:keep-mui`).
* **Migration State Tracking (`migration-state.json`)**: Persistent JSON state logs the migration progress across individual view files, tracking which modules have been fully migrated and which require manual refactoring.

---

## 2. Dynamic Form Builder & Subsystem Architecture

### Overview of the Dynamic Form Module
The dynamic form module allows administrators to construct custom data-intake forms via a visual editor (`FormSchemaEditor.tsx`), persist them as JSON schemas (`FormSchemaDefinition`) via GraphQL (`form-domain.ts`), and render them dynamically for end-users (`FormView.tsx`).

### Backend Domain & Validation (`form-domain.ts` & `form-types.ts`)
* **Entity Type**: Forms are stored as custom entities with `ENTITY_TYPE_FORM` (`Form`) [opencti-platform/opencti-graphql/src/modules/form/form-types.ts:5]().
* **Schema Validation**: When adding or updating a form, `addForm` and `formEditField` parse the `form_schema` JSON string and validate it against `FormSchemaDefinitionSchema` using the `Ajv` JSON schema validator [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:31-46]() & [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:138-156]().
* **Connector Registration**: Upon form creation or activation toggle (`active`), `registerConnectorForIngestion` registers the form as an active ingestion pipeline (`type: 'FORM'`) [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:80-87]() & [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:162-172]().

Sources: [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:31-186](), [opencti-platform/opencti-graphql/src/modules/form/form-types.ts:1-159]()

### Schema Editor & Management (`FormSchemaEditor.tsx` & `FormUtils.ts`)
* **`FormSchemaEditor.tsx`**: Provides the administrative interface for configuring main entity types, container inclusion, draft settings, advanced defaults (assignees, participants, authorized members), and additional child entities/relationships [opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx:1-195](). It leverages `@filigran/design-system` components such as `Input`, `Select`, `Tabs`, and `IconButton` [opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx:1-6]().
* **`FormUtils.ts`**: Supplies constant mappings (`FIELD_TYPES`, `CONTAINER_TYPES`, `FIELD_TYPE_TO_ATTRIBUTE_TYPE`), unique ID generators (`generateFieldId`, `generateEntityId`), and attribute filtering logic (`getAvailableFieldTypes`, `getAttributesForEntityType`) [opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.ts:10-198]().

Sources: [opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx:1-195](), [opencti-platform/opencti-front/src/private/components/data/forms/FormUtils.ts:10-198]()

### Runtime Rendering & Validation (`FormView.tsx`, `FormFieldRenderer.tsx`, & `FormViewUtils.ts`)
* **`FormView.tsx`**: Loads a specific form via `formViewQuery`, evaluates active status, computes initial values from `draftDefaults` and field definitions, and submits form payloads via `formSubmitMutation` [opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx:96-193]().
* **`FormViewUtils.ts`**: Converts a `FormSchemaDefinition` into a runtime `Yup.ObjectSchema` via `convertFormSchemaToYupSchema` and `getYupValidationForField`, handling type-specific rules (text, number, boolean, multiselect, openvocab, and object lookups) [opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts:1-74]().
* **`FormFieldRenderer.tsx`**: Renders individual input controls based on `field.type`, integrating both FDS components (e.g. `Checkbox`) and specialized OpenCTI form fields (`CreatedByField`, `ObjectMarkingField`, `MarkdownField`, etc.) [opencti-platform/opencti-front/src/private/components/data/forms/view/FormFieldRenderer.tsx:1-121]().

Sources: [opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx:96-193](), [opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts:1-74](), [opencti-platform/opencti-front/src/private/components/data/forms/view/FormFieldRenderer.tsx:1-121]()

### Diagram: Dynamic Form Creation & Submission Data Flow
```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Editor as FormSchemaEditor.tsx
    participant Backend as form-domain.ts
    participant User as End-User
    participant View as FormView.tsx
    participant Validator as FormViewUtils.ts

    Admin->>Editor: "Configure Form Schema & Fields"
    Editor->>Backend: "addForm(input) with JSON form_schema"
    Backend->>Backend: "Validate via Ajv & FormSchemaDefinitionSchema"
    Backend->>Backend: "Register Form Connector for Ingestion"
    
    User->>View: "Open Form View (formViewQuery)"
    View->>Validator: "convertFormSchemaToYupSchema(schema)"
    Validator-->>View: "Return Yup Validation Object"
    User->>View: "Fill & Submit Form Data"
    View->>Backend: "formSubmitMutation(input, isDraft)"
    Backend->>Backend: "Process Bundle & Ingest Entities"

  subName2["Sources"]
  style subName2 fill:none,stroke:none
  click Editor href "[opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx:1-195]()"
  click Backend href "[opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:31-102]()"
  click View href "[opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx:96-193]()"
  click Validator href "[opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts:75-121]()"
```
Sources: [opencti-platform/opencti-front/src/private/components/data/forms/FormSchemaEditor.tsx:1-195](), [opencti-platform/opencti-graphql/src/modules/form/form-domain.ts:31-102](), [opencti-platform/opencti-front/src/private/components/data/forms/view/FormView.tsx:96-193](), [opencti-platform/opencti-front/src/private/components/data/forms/view/FormViewUtils.ts:75-121]()

---

# Page: Python Client Library (pycti)

# Python Client Library (pycti)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/config.json](.devcontainer/config.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install.dependencies.sh](.devcontainer/install.dependencies.sh)
- [client-python/docs/conf.py](client-python/docs/conf.py)
- [client-python/examples/upload_artifacts.py](client-python/examples/upload_artifacts.py)
- [client-python/pycti/api/opencti_api_client.py](client-python/pycti/api/opencti_api_client.py)
- [client-python/pycti/api/opencti_api_connector.py](client-python/pycti/api/opencti_api_connector.py)
- [client-python/pycti/entities/opencti_settings.py](client-python/pycti/entities/opencti_settings.py)
- [client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py](client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py)
- [client-python/pycti/utils/constants.py](client-python/pycti/utils/constants.py)
- [client-python/pycti/utils/opencti_stix2_utils.py](client-python/pycti/utils/opencti_stix2_utils.py)
- [client-python/requirements.txt](client-python/requirements.txt)
- [client-python/setup.cfg](client-python/setup.cfg)
- [client-python/test-requirements.txt](client-python/test-requirements.txt)
- [client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py](client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py)
- [client-python/tests/01-unit/entity/__init__.py](client-python/tests/01-unit/entity/__init__.py)
- [client-python/tests/01-unit/entity/test_add_file_mime_type.py](client-python/tests/01-unit/entity/test_add_file_mime_type.py)
- [client-python/tests/01-unit/utils/test_created_by_ref_omission.py](client-python/tests/01-unit/utils/test_created_by_ref_omission.py)
- [client-python/tests/02-integration/entities/test_user.py](client-python/tests/02-integration/entities/test_user.py)
- [client-python/tests/cases/entities.py](client-python/tests/cases/entities.py)
- [docs/docs/deployment/advanced/map.md](docs/docs/deployment/advanced/map.md)
- [docs/docs/reference/fips.md](docs/docs/reference/fips.md)

</details>



The `pycti` library is the official Python SDK for interacting with the OpenCTI platform. It provides a high-level abstraction over the GraphQL API, allowing developers to manage STIX 2.1 entities, automate intelligence ingestion, and build external connectors. The library is a critical dependency for the [Worker System and Message Processing](#3) and is required by both the platform's internal Python logic and external ingestion components [.devcontainer/install.dependencies.sh:1-12]().

### Library Architecture

The library is organized into primary layers defined across its modular package structure:
1.  **API Client**: Low-level communication with the GraphQL backend and job tracking via `OpenCTIApiClient` [client-python/pycti/api/opencti_api_client.py:160-167]().
2.  **Entity Classes**: High-level Python classes representing STIX Domain Objects (SDOs), STIX Cyber Observables (SCOs), and internal objects such as `Malware`, `Indicator`, `Settings`, and `StixCyberObservable` [client-python/pycti/api/opencti_api_client.py:29-86](), [client-python/pycti/entities/opencti_settings.py:4-16]().
3.  **Connector Helper**: A specialized framework in `OpenCTIConnectorHelper` for building microservices that ingest or enrich data, managing messaging, scheduling, and heartbeats [client-python/pycti/connector/opencti_connector_helper.py:1-10]().
4.  **STIX Utilities**: Support for STIX 2.1 bundle processing and related helper functions through `OpenCTIStix2` and `OpenCTIStix2Utils` [client-python/pycti/utils/opencti_stix2_utils.py:180-225]().

#### Code-to-System Mapping

The following diagram bridges natural language functional concepts to exact codebase symbols within `pycti` and connected services:

**Diagram: pycti Code Entity Mapping**
```mermaid
graph TD
    subgraph "pycti SDK Space (client-python)"
        A["OpenCTIApiClient"] -- "GraphQL mutations/queries" --> B["GraphQL API Endpoints"]
        C["OpenCTIConnectorHelper"] -- "wraps OpenCTIApiClient, manages RabbitMQ" --> A
        D["Entity Classes (Malware, Indicator, Settings, StixCyberObservable)"] -- "STIX 2.1 objects abstraction" --> E["OpenCTI STIX Model"]
        F["OpenCTIStix2"] -- "STIX 2 bundle processing helper" --> E
        G["OpenCTIStix2Utils"] -- "STIX helper functions" --> E
    end

    subgraph "Platform Backend Space (opencti-graphql)"
        B --> H["Apollo Server (GraphQL Backend)"]
        I["RabbitMQ"] -- "used by connectors" --> C
        J["MinIO/S3"] -- "file storage access via API client" --> A
    end

    subgraph "Worker Space (opencti-worker)"
        K["worker.py"] -- "imports OpenCTIStix2, OpenCTIApiClient" --> F
    end
```
Sources: [client-python/pycti/api/opencti_api_client.py:29-90](), [client-python/pycti/entities/opencti_settings.py:4-16](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225]()

---

### API Client and Entity Classes

At the core is the `OpenCTIApiClient` which serves as the primary interface for scripts and applications communicating with the OpenCTI backend [client-python/pycti/api/opencti_api_client.py:160-167](). It abstracts GraphQL operations including authentication, custom headers [client-python/pycti/api/opencti_api_client.py:98-130](), and exposes rich domain object models:

- **Entity Classes**: The client provides specialized classes for all major OpenCTI entities including `AttackPattern`, `Campaign`, `Malware`, `Indicator`, `Settings` [client-python/pycti/entities/opencti_settings.py:4-16](), and `StixCyberObservable` [client-python/pycti/api/opencti_api_client.py:29-86](). These classes encapsulate CRUD operations, list queries, and platform-specific mutations.

- **STIX2 Utilities**: The `OpenCTIStix2` class manages conversions between OpenCTI data structures and STIX 2.1 bundles, including import and export processes (handling omissions like `created_by_ref` without turning them into explicit nulls) [client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104](). The complement `OpenCTIStix2Utils` provides core STIX helper functions such as `create_stix_pattern` and `stix_observable_opencti_type` [client-python/pycti/utils/opencti_stix2_utils.py:180-225]().

- **Job and Work Tracking**: The `OpenCTIApiWork` class supports tracking long-running import or connector jobs, enabling status reporting and lifecycle management across the platform.

For full details about the API client and entity classes, see the child page **[pycti API Client](#10.1)**.

Sources: [client-python/pycti/api/opencti_api_client.py:98-167](), [client-python/pycti/entities/opencti_settings.py:4-24](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225](), [client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104]()

---

### Connector Development

The `OpenCTIConnectorHelper` encapsulates the complexity of developing connectors for the OpenCTI platform. It offers:

- **Connector Registration and Heartbeat**: Automatic registration with the platform and regular ping messages to maintain connector liveness state.

- **Message Queue Interaction**: Consumes RabbitMQ queues, listens on streams, handles rate limiting, batch processing, and message acknowledgments.

- **GraphQL API Client Wrapper**: Uses an embedded `OpenCTIApiClient` instance to manage entity operations and enables connectors to create, update, and query data efficiently.

- **Utilities**: Provides helpers like batch callback wrappers and concurrency management to optimize ingestion and enrichment workflows.

**Diagram: Connector Lifecycle and Helper Flow**
```mermaid
sequenceDiagram
    participant Connector as "Connector (User Code)"
    participant Helper as "OpenCTIConnectorHelper"
    participant RabbitMQ as "RabbitMQ"
    participant Platform as "OpenCTI Platform (GraphQL)"

    Connector->>Helper: instantiate(config)
    Helper->>Platform: register_connector()
    Helper->>RabbitMQ: listen_to_queue(push_...)
    RabbitMQ->>Helper: deliver_message(bundle)
    Helper->>Connector: call_process_message(bundle_data)
    Connector->>Helper: send_stix_bundle(bundles)
    Helper->>RabbitMQ: publish(listen_...)
    Helper->>Platform: ping_connector_alive()
```

This design supports connector development patterns for both import (ingestion) and enrichment connectors.

For a hands-on guide on building connectors, see the child page **[Connector Development with pycti](#10.2)**.

Sources: [client-python/pycti/api/opencti_api_connector.py:1-50](), [client-python/pycti/api/opencti_api_client.py:160-167]()

---

### Integration Patterns with pycti

The library supports multiple integration styles depending on project requirements:

| Pattern            | Component                   | Purpose                                                |
|--------------------|-----------------------------|--------------------------------------------------------|
| **Direct API**     | `OpenCTIApiClient`           | Scripted or programmatic direct GraphQL API access for one-off or custom workflows. |
| **Ingestion**      | `OpenCTIConnectorHelper`     | For connectors that import external feed data continuously. |
| **Enrichment**     | `OpenCTIConnectorHelper`     | For reactive connectors that enrich existing entities as they appear. |
| **Streaming**      | `OpenCTIStix2`               | For handling large STIX bundles via stream splitting and asynchronous processing. |

These patterns collectively cover scenarios ranging from initial threat intelligence ingestion to real-time enrichment and data export.

Sources: [client-python/pycti/api/opencti_api_client.py:160-167](), [client-python/pycti/utils/opencti_stix2_utils.py:180-225]()

---

## Child Pages

For detailed usage, API reference, and development instructions, please refer to the following child pages:

- **10.1 pycti API Client** — Full documentation of `OpenCTIApiClient`, entity classes, STIX utilities, mappings, job tracking, and bundle processing.

- **10.2 Connector Development with pycti** — How to use `OpenCTIConnectorHelper` for building, testing, and deploying external connectors including message handling, rate limiting, and integration testing.

---

# Summary

`pycti` is an essential toolkit enabling Python clients and connectors to interact with the OpenCTI platform, providing robust abstractions for STIX 2.1 entities, background job management, and connector development. Its layered design and utility helpers facilitate rapid, maintainable integration into threat intelligence workflows.

Sources:  
[client-python/setup.cfg:1-57](),  
[client-python/pycti/api/opencti_api_client.py:29-167](),  
[client-python/pycti/entities/opencti_settings.py:4-24](),  
[client-python/pycti/utils/opencti_stix2_utils.py:180-225](),  
[client-python/tests/01-unit/utils/test_created_by_ref_omission.py:48-104]()

---

# Page: pycti API Client

# pycti API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/config.json](.devcontainer/config.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/install.dependencies.sh](.devcontainer/install.dependencies.sh)
- [client-python/docs/conf.py](client-python/docs/conf.py)
- [client-python/docs/make.bat](client-python/docs/make.bat)
- [client-python/examples/upload_and_export_external_reference_file.py](client-python/examples/upload_and_export_external_reference_file.py)
- [client-python/examples/upload_artifacts.py](client-python/examples/upload_artifacts.py)
- [client-python/pycti/__init__.py](client-python/pycti/__init__.py)
- [client-python/pycti/api/opencti_api_client.py](client-python/pycti/api/opencti_api_client.py)
- [client-python/pycti/api/opencti_api_connector.py](client-python/pycti/api/opencti_api_connector.py)
- [client-python/pycti/entities/opencti_audit.py](client-python/pycti/entities/opencti_audit.py)
- [client-python/pycti/entities/opencti_external_reference.py](client-python/pycti/entities/opencti_external_reference.py)
- [client-python/pycti/entities/opencti_log.py](client-python/pycti/entities/opencti_log.py)
- [client-python/pycti/entities/opencti_settings.py](client-python/pycti/entities/opencti_settings.py)
- [client-python/pycti/entities/opencti_stix_cyber_observable.py](client-python/pycti/entities/opencti_stix_cyber_observable.py)
- [client-python/pycti/entities/opencti_vocabulary.py](client-python/pycti/entities/opencti_vocabulary.py)
- [client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py](client-python/pycti/entities/stix_cyber_observable/opencti_stix_cyber_observable_properties.py)
- [client-python/pycti/utils/constants.py](client-python/pycti/utils/constants.py)
- [client-python/pycti/utils/opencti_stix2.py](client-python/pycti/utils/opencti_stix2.py)
- [client-python/pycti/utils/opencti_stix2_markdown_embedded_file_utils.py](client-python/pycti/utils/opencti_stix2_markdown_embedded_file_utils.py)
- [client-python/pycti/utils/opencti_stix2_utils.py](client-python/pycti/utils/opencti_stix2_utils.py)
- [client-python/requirements.txt](client-python/requirements.txt)
- [client-python/setup.cfg](client-python/setup.cfg)
- [client-python/test-requirements.txt](client-python/test-requirements.txt)
- [client-python/tests/01-unit/api/test_opencti_api_client_fetch_file.py](client-python/tests/01-unit/api/test_opencti_api_client_fetch_file.py)
- [client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py](client-python/tests/01-unit/api/test_opencti_api_client_mime_type.py)
- [client-python/tests/01-unit/entity/__init__.py](client-python/tests/01-unit/entity/__init__.py)
- [client-python/tests/01-unit/entity/test_add_file_mime_type.py](client-python/tests/01-unit/entity/test_add_file_mime_type.py)
- [client-python/tests/01-unit/utils/test_created_by_ref_omission.py](client-python/tests/01-unit/utils/test_created_by_ref_omission.py)
- [client-python/tests/01-unit/utils/test_opencti_stix2.py](client-python/tests/01-unit/utils/test_opencti_stix2.py)
- [client-python/tests/01-unit/utils/test_opencti_stix2_import_retries.py](client-python/tests/01-unit/utils/test_opencti_stix2_import_retries.py)
- [client-python/tests/02-integration/entities/test_observables.py](client-python/tests/02-integration/entities/test_observables.py)
- [client-python/tests/02-integration/entities/test_user.py](client-python/tests/02-integration/entities/test_user.py)
- [client-python/tests/cases/entities.py](client-python/tests/cases/entities.py)
- [client-python/tests/data/windows_registry_key_bundle.json](client-python/tests/data/windows_registry_key_bundle.json)
- [docs/docs/deployment/advanced/map.md](docs/docs/deployment/advanced/map.md)
- [docs/docs/reference/fips.md](docs/docs/reference/fips.md)
- [opencti-platform/opencti-front/package.json](opencti-platform/opencti-front/package.json)
- [opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json](opencti-platform/opencti-front/packages/eslint-plugin-custom-rules/package.json)
- [opencti-platform/opencti-front/src/utils/hooks/useDistributionGraphData.ts](opencti-platform/opencti-front/src/utils/hooks/useDistributionGraphData.ts)
- [opencti-platform/opencti-front/yarn.lock](opencti-platform/opencti-front/yarn.lock)
- [opencti-platform/opencti-graphql/package.json](opencti-platform/opencti-graphql/package.json)
- [opencti-platform/opencti-graphql/src/python/requirements.txt](opencti-platform/opencti-graphql/src/python/requirements.txt)
- [opencti-platform/opencti-graphql/tests/01-unit/database/middleware-distribution-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/middleware-distribution-unit-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/middleware-restricted-entity-unit-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/middleware-restricted-entity-unit-test.ts)
- [opencti-platform/opencti-graphql/yarn.lock](opencti-platform/opencti-graphql/yarn.lock)
- [opencti-worker/config.yml.sample](opencti-worker/config.yml.sample)
- [opencti-worker/requirements.txt](opencti-worker/requirements.txt)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The `pycti` library is the official Python SDK for interfacing with the OpenCTI platform. It provides a high-level, Pythonic abstraction over OpenCTI’s GraphQL API, enabling management of threat intelligence entities, import/export of STIX 2.1 data, and integration for connectors and automation tasks.

This page provides an in-depth technical overview of the `pycti` API client, its core classes, STIX utilities, cyber observable mappings, job tracking mechanisms, and bundle processing features.

---

## Overview and Purpose

The `pycti` client facilitates communication between Python-based components (connectors, workers, automation scripts) and OpenCTI's backend. It simplifies complex GraphQL queries and encapsulates domain logic related to OpenCTI entities and data models. The client also bundles utilities for processing STIX 2.1 objects and extensions, ensuring compatibility and smooth ingestion pipelines.

Sources: `[client-python/pycti/__init__.py:1-205]()`, `[client-python/setup.cfg:1-57]()`

---

## 1. OpenCTIApiClient: Core API Client Class

### Implementation

The central class of the `pycti` library is the `OpenCTIApiClient`, implemented in `client-python/pycti/api/opencti_api_client.py`. It encapsulates:

- **Initialization**: Takes platform URL, API token, optional SSL verification flag, and logging setup. It configures HTTP session headers (including bearer tokens) and prepares HTTP client state.
- **GraphQL Request Execution**: Provides a generic `query` method to send arbitrary GraphQL queries/mutations to the `/graphql` endpoint. It uses Python's `requests` for synchronous HTTP communication.
- **Domain Entity Managers**: The client exposes properties corresponding to core OpenCTI entity classes, such as `AttackPattern`, `Malware`, `Indicator`, `StixCyberObservable`, among others. These classes implement CRUD and search operations scoped to the API client instance.

It supports context injection headers (like applicant IDs, playbook IDs, and `work_id`) critical for multi-tenant or automation tracing scenarios, following patterns used in worker message handling.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UI["User or Script wants to Create Entity"]
    end

    subgraph "pycti_Code_Entity_Space"
        OC["OpenCTIApiClient"]
        AP["AttackPattern class"]
        ST["OpenCTIStix2 Utility"]
    end

    subgraph "OpenCTI_Backend"
        GQL["GraphQL API Endpoint /graphql"]
        MQ["RabbitMQ Event Bus"]
    end

    UI -->|Create malware| AP
    AP -->|Calls| OC
    OC -->|Posts GraphQL Query| GQL
    GQL -->|Processes & Resolves| MQ
    ST -.->|Formats STIX Bundles| AP
```
*Diagram: User Intent mapped via pycti classes to GraphQL backend operations and asynchronous worker queues.*

Sources: `[client-python/pycti/api/opencti_api_client.py:1-190]()`

---

## 2. Entity Classes

`pycti` defines numerous entity classes representing OpenCTI STIX Domain Objects (SDOs), Cyber Observables (SCOs), and platform internal objects.

### Overview

- Each entity class wraps API calls related to their corresponding OpenCTI type, enabling users to manage specific data models programmatically.
- Common methods across entities include:
  - `list(filters, params)`: Search with pagination and filtering.
  - `read(id)`: Fetch single entity by ID.
  - `create(data)`: Create a new entity.
  - `update_field(id, input)`: Partial update of entity fields.

### Examples of Entity Classes and Purpose

| Class Name | Description | Source Location |
|---|---|---|
| `AttackPattern` | Manage attack techniques and kill chains | `client-python/pycti/entities/opencti_attack_pattern.py` |
| `Malware` | Handle malicious software entities | `client-python/pycti/entities/opencti_malware.py` |
| `Indicator` | Detection patterns and indicators | `client-python/pycti/entities/opencti_indicator.py` |
| `StixCyberObservable` | Technical observables like IPs, domains, hashes | `client-python/pycti/entities/opencti_stix_cyber_observable.py` |
| `Settings` | Platform configuration and UI settings | `client-python/pycti/entities/opencti_settings.py` |

Sources: `[client-python/pycti/__init__.py:13-68]()`, `[client-python/pycti/entities/opencti_settings.py:189-214]()`

---

## 3. STIX 2.1 Utilities and Mappings

### OpenCTIStix2 Utility

- Located in `client-python/pycti/utils/opencti_stix2.py`.
- Responsibilities:
  - Importing STIX bundles by parsing JSON payloads and converting them to OpenCTI domain entities.
  - Splitting large bundles into smaller parts using `OpenCTIStix2Splitter` for efficient processing and ingestion scheduling.
  - Rewriting markdown embedded files and handling specific field transformations.
  - Caching resolved IDs for performance during bulk processing.

### STIX Extension Constants

- `STIX_EXT_OCTI` and `STIX_EXT_OCTI_SCO` are URNs identifying OpenCTI-specific STIX extensions used in bundles to represent additional platform data and SCO custom types.

### Mappings

- **STIX_CYBER_OBSERVABLE_MAPPING**: Maps STIX observable types (e.g., `ipv4-addr`, `domain-name`) to OpenCTI internal types used in entity classes.
- **PATTERN_MAPPING**: Used to convert STIX pattern expressions into actionable detection patterns supported by OpenCTI.

Sources: `[client-python/pycti/utils/opencti_stix2.py:40-177]`, `[client-python/pycti/utils/opencti_stix2_utils.py:35-41]()`

---

## 4. OpenCTIApiWork: Job Tracking for Async Tasks

OpenCTI supports asynchronous jobs, called "works," to track background processing like bulk bundle imports or enrichment tasks.

- The `OpenCTIApiWork` class allows creating, updating, and monitoring these works programmatically.
- Workers report their progress by setting the `work_id` in the API client headers before submission.
- This workflow enables robust coordination of complex, long-running processes without blocking CLI or automation.

```mermaid
sequenceDiagram
    participant MQ as RabbitMQ msg_queue_consumer
    participant PH as push_handler Worker
    participant API as OpenCTIApiClient
    participant W as OpenCTIApiWork

    MQ->>PH: "handle_message(body)"
    PH->>API: "set_work_id(work_id)"
    PH->>API: "import STIX bundle"
    loop Processing bundle
        API->>API: "create/update entities"
        API->>W: "update work progress/status"
    end
    PH->>MQ: "ack_message(delivery_tag)"
```
*Diagram: Worker message handling and job tracking sequence using OpenCTIApiWork.*

Sources: `[client-python/pycti/api/opencti_api_work.py:1-100]()`, `[client-python/pycti/__init__.py:6-6]()`

---

## 5. opencti_stix2 Bundle Processing

The library provides extensive utilities to handle STIX 2 data bundles:

- **Importing and Splitting**: `OpenCTIStix2Splitter` breaks large bundles into smaller chunks for stable ingestion without overloading system resources.
- **Markdown Rewriting**: Converts HTML-embedded content in STIX notes and descriptions to compliant markdown to avoid rendering issues.
- **Caching and Aliases Resolution**: Implements caching for resolving references and handling aliases fields per STIX spec with OpenCTI extensions.

```mermaid
graph LR
    S["STIX 2.1 Bundle"] --> ST["OpenCTIStix2 Import"]
    ST --> SP["OpenCTIStix2Splitter"]
    ST --> OC["OpenCTIApiClient"]
    OC --> API["GraphQL API"]
    OC --> W["OpenCTIApiWork Work Tracking"]
```
*Diagram: STIX bundle processing and job tracking data flow.*

Sources: `[client-python/pycti/utils/opencti_stix2.py:106-177]()`, `[client-python/pycti/utils/opencti_stix2_splitter.py:1-50]()`

---

## Summary Table of Key Components

| Component | Description | Location/Source |
|---|---|---|
| `OpenCTIApiClient` | Core API client class, manages GraphQL calls | `client-python/pycti/api/opencti_api_client.py` |
| Entity classes (e.g., Malware, Indicator) | Wrappers for domain object CRUD operations | `client-python/pycti/entities/` |
| `OpenCTIStix2` | STIX bundle processing utilities | `client-python/pycti/utils/opencti_stix2.py` |
| `STIX_CYBER_OBSERVABLE_MAPPING` | Mapping from STIX observable types to OpenCTI internal types | `client-python/pycti/utils/opencti_stix2_utils.py` |
| `PATTERN_MAPPING` | STIX pattern to internal pattern mappings | `client-python/pycti/utils/opencti_stix2_utils.py` |
| `OpenCTIApiWork` | Job tracking for background tasks | `client-python/pycti/api/opencti_api_work.py` |

Sources: `[client-python/pycti/__init__.py:1-205]()`

---

# Page: Connector Development with pycti

# Connector Development with pycti

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/instructions/backend.instructions.md](.github/instructions/backend.instructions.md)
- [.github/instructions/backend/patterns/logging-levels.md](.github/instructions/backend/patterns/logging-levels.md)
- [.github/instructions/code-review.instructions.md](.github/instructions/code-review.instructions.md)
- [client-python/pycti/api/opencti_api_work.py](client-python/pycti/api/opencti_api_work.py)
- [client-python/pycti/connector/opencti_connector_helper.py](client-python/pycti/connector/opencti_connector_helper.py)
- [client-python/tests/01-unit/connector/test_ping_alive_state_sync.py](client-python/tests/01-unit/connector/test_ping_alive_state_sync.py)
- [client-python/tests/01-unit/connector_helper/__init__.py](client-python/tests/01-unit/connector_helper/__init__.py)
- [client-python/tests/01-unit/connector_helper/test_api_listen_concurrency.py](client-python/tests/01-unit/connector_helper/test_api_listen_concurrency.py)
- [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py](client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py)
- [client-python/tests/01-unit/connector_helper/test_rate_limiter.py](client-python/tests/01-unit/connector_helper/test_rate_limiter.py)
- [docs/docs/deployment/advanced/clustering.md](docs/docs/deployment/advanced/clustering.md)
- [docs/docs/development/connectors.md](docs/docs/development/connectors.md)
- [docs/docs/development/platform.md](docs/docs/development/platform.md)
- [docs/docs/development/python.md](docs/docs/development/python.md)
- [docs/docs/usage/assets/suggested-mapping.png](docs/docs/usage/assets/suggested-mapping.png)
- [opencti-platform/opencti-dev/README.md](opencti-platform/opencti-dev/README.md)
- [opencti-platform/opencti-dev/docker-compose.yml](opencti-platform/opencti-dev/docker-compose.yml)
- [opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts](opencti-platform/opencti-graphql/src/manager/dataSanityManager.ts)
- [opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts](opencti-platform/opencti-graphql/src/manager/hubRegistrationManager.ts)
- [opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts](opencti-platform/opencti-graphql/src/manager/indicatorDecayManager.ts)
- [opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts](opencti-platform/opencti-graphql/src/manager/ingestionManager/ingestionManagerUtils.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookExecutor.ts)
- [opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts](opencti-platform/opencti-graphql/src/manager/playbookManager/playbookManager.ts)
- [opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts](opencti-platform/opencti-graphql/src/modules/indicator/indicator.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js](opencti-platform/opencti-graphql/tests/01-unit/database/redis-test.js)
- [opencti-platform/opencti-graphql/tests/01-unit/domain/connector-ping-state-consistency-test.ts](opencti-platform/opencti-graphql/tests/01-unit/domain/connector-ping-state-consistency-test.ts)
- [scripts/ci/docker-compose.yml](scripts/ci/docker-compose.yml)

</details>



## Purpose and Scope

This page documents the architecture, implementation details, and operational patterns for building external OpenCTI connectors using the `pycti` Python library. It covers the core `OpenCTIConnectorHelper` class, connector types and configuration precedence, message handling mechanisms, rate limiting, batch callback wrappers, STIX bundle publishing workflows, and integration testing strategies.

---

## OpenCTIConnectorHelper Architecture & Core Responsibilities

The `OpenCTIConnectorHelper` is the central component in `client-python/pycti/connector/opencti_connector_helper.py` that abstracts the operational complexity of running an OpenCTI connector. It manages platform registration, heartbeat maintenance, RabbitMQ message consumption, SSE stream listening, and configuration parsing [client-python/pycti/connector/opencti_connector_helper.py:1-18]().

### Core Components and Responsibilities

- **Connector Registration**: Upon initialization, the helper connects via `OpenCTIApiClient` to register the connector's scope, type, and capabilities with the OpenCTI backend [client-python/pycti/connector/opencti_connector_helper.py:8-55]().
- **Heartbeat Maintenance (`PingAlive`)**: Runs a background thread sending regular ping signals to the platform to ensure the connector status remains active in the platform UI [client-python/pycti/connector/opencti_connector_helper.py:11-12]().
- **Message Queue Consumer (`ListenQueue`)**: Manages AMQP consumer threads via `pika` to consume tasks from push and listen queues (`push_` / `listen_`) [client-python/pycti/connector/opencti_connector_helper.py:8-10]().
- **Stream Listener (`ListenStream`)**: Connects to platform Server-Sent Events (SSE) endpoints using `filigran_sseclient` to ingest live stream events for `STREAM` connectors [client-python/pycti/connector/opencti_connector_helper.py:9-10]().
- **Configuration Resolution (`get_config_variable`)**: Implements hierarchical configuration lookups checking environment variables first, then YAML files, and finally falling back to defaults [client-python/pycti/connector/opencti_connector_helper.py:97-171]().

### Diagram: Connector Initialization & Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration (Env / YAML)"]
        UserCallback["User Processing Callback Function"]
    end

    subgraph "Code Entity Space (pycti)"
        Helper["OpenCTIConnectorHelper"]
        APIClient["OpenCTIApiClient"]
        PingThread["PingAlive"]
        QueueConsumer["ListenQueue"]
        StreamListener["ListenStream"]
    end

    UserConfig -->|"get_config_variable()"| Helper
    Helper -->|"Init"| APIClient
    Helper -->|"Register"| APIClient
    Helper -->|"Spawn heartbeat"| PingThread
    Helper -->|"Start AMQP consumer"| QueueConsumer
    Helper -->|"Start SSE consumer"| StreamListener
    UserCallback -->|"Passed to"| QueueConsumer
    QueueConsumer -->|"Invoke callback"| UserCallback
```

Sources: [client-python/pycti/connector/opencti_connector_helper.py:1-18](), [client-python/pycti/connector/opencti_connector_helper.py:97-171]()

---

## Connector Types and Configuration Management

Connectors are classified into distinct types that govern their interaction model with the OpenCTI platform [docs/docs/development/connectors.md:15-25]().

| Connector Type | Primary Purpose | Typical Use Case |
| -------------- | --------------- | ---------------- |
| `EXTERNAL_IMPORT` | Ingest threat intelligence from external feeds or platforms | AlienVault, MISP ingestion |
| `INTERNAL_ANALYSIS` | Analyze unstructured data files or entity attributes | File parsing and extraction |
| `INTERNAL_ENRICHMENT` | Enrich existing entities with external context | AbuseIP, Shodan lookup |
| `INTERNAL_IMPORT_FILE` | Bulk import knowledge from structured files | Batch report ingestion |
| `INTERNAL_EXPORT_FILE` | Bulk export knowledge from OpenCTI to files | STIX / CSV file generation |
| `STREAM` | Stream live platform events for real-time processing | SIEM forwarding, Elastic Security |

### Configuration Precedence

The `get_config_variable` function in `client-python/pycti/connector/opencti_connector_helper.py` resolves configuration values using strict precedence:
1. **Environment Variables**: Checked first via `os.getenv(env_var)` [client-python/pycti/connector/opencti_connector_helper.py:145-146]().
2. **YAML Configuration Dictionary**: Looked up via `yaml_path` [client-python/pycti/connector/opencti_connector_helper.py:147-150]().
3. **Default Value**: Returned if neither source provides a value [client-python/pycti/connector/opencti_connector_helper.py:151]().

It also performs automatic type casting for booleans (`TRUTHY` / `FALSY` arrays) and numeric inputs [client-python/pycti/connector/opencti_connector_helper.py:60-64](), [client-python/pycti/connector/opencti_connector_helper.py:155-160]().

Sources: [docs/docs/development/connectors.md:15-25](), [client-python/pycti/connector/opencti_connector_helper.py:60-64](), [client-python/pycti/connector/opencti_connector_helper.py:97-171]()

---

## Message Handling, Rate Limiting, and Batch Processing

Connectors communicate with OpenCTI asynchronously via RabbitMQ. The `OpenCTIConnectorHelper` utilizes `pika` to manage connection channels, message acknowledgment, and unroutable error handling [client-python/pycti/connector/opencti_connector_helper.py:44-51]().

### Rate Limiting and Batching Constructs

- **Rate Limiter**: Implemented in `client-python/tests/01-unit/connector_helper/test_rate_limiter.py`, ensuring connectors respect external API rate limits during polling or enrichment [client-python/tests/01-unit/connector_helper/test_rate_limiter.py:1-5]().
- **Batch Callback Wrapper**: Implemented in `client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py`, grouping multiple incoming messages or objects into batched execution blocks to reduce overhead and enable atomic bulk operations [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:1-5]().

Sources: [client-python/pycti/connector/opencti_connector_helper.py:44-51](), [client-python/tests/01-unit/connector_helper/test_rate_limiter.py:1-5](), [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:1-5]()

---

## Data Flow: STIX Bundle Processing and Job Tracking

When a connector generates or processes threat intelligence, it packages the entities into STIX 2.1 bundles and pushes them back to the platform.

### Data Flow Execution Path

1. The connector invokes `helper.send_stix2_bundle(bundle)` [client-python/pycti/connector/opencti_connector_helper.py:53-57]().
2. The helper serializes and publishes the bundle into the RabbitMQ connector exchange.
3. The platform worker consumes the message, splitting large bundles using `OpenCTIStix2Splitter` [client-python/pycti/connector/opencti_connector_helper.py:58]().
4. Entities are imported via the GraphQL API (`OpenCTIApiClient`).
5. Work execution progress is tracked using `OpenCTIApiWork` [client-python/pycti/api/opencti_api_work.py:1-27]().

### Diagram: STIX Bundle Publishing & Work Tracking

```mermaid
sequenceDiagram
    participant Connector as Connector (Python)
    participant Helper as OpenCTIConnectorHelper
    participant RMQ as RabbitMQ (Connector Exchange)
    participant Splitter as OpenCTIStix2Splitter
    participant API as OpenCTIApiClient
    participant Work as OpenCTIApiWork

    Connector->>Helper: send_stix2_bundle(bundle)
    Helper->>RMQ: Publish bundle JSON
    Note over RMQ: Platform worker consumes message
    RMQ->>Splitter: Split bundle into individual SDOs/SCOs
    Splitter->>API: Import entities via GraphQL mutations
    API->>Work: Update ingestion progress and work status
```

Sources: [client-python/pycti/connector/opencti_connector_helper.py:53-58](), [client-python/pycti/api/opencti_api_work.py:1-27](), [client-python/pycti/api/opencti_api_client.py:150-175]()

---

## Integration Testing Patterns

Testing OpenCTI connectors involves unit tests with mocking and end-to-end integration tests using local infrastructure [docs/docs/development/platform.md:81-93]().

### Testing Strategies

- **Unit Testing with Mocks**: Test suites (`pytest`) mock network calls and override `send_stix2_bundle` on `OpenCTIConnectorHelper` to inspect generated STIX bundles without a running backend [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:1-5]() [client-python/setup.cfg:67-70]().
- **Local Infrastructure Deployment**: Developers spin up Elasticsearch, Redis, RabbitMQ, and MinIO via Docker Compose (`opencti-platform/opencti-dev/docker-compose.yml`) to test live connector registration, message queue consumption, and work tracking [opencti-platform/opencti-dev/docker-compose.yml:1-122](), [docs/docs/development/platform.md:81-93]().

### Diagram: Development & Testing Architecture Bridging Domain to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        LocalDev["Local Development Environment"]
        DockerInfra["Docker Infrastructure Stack"]
        ConnectorSrc["Connector Source Code (src/main.py)"]
        TestSuite["Connector Test Suite"]
    end

    subgraph "Code Entity Space (OpenCTI Python)"
        Helper["OpenCTIConnectorHelper"]
        APIClient["OpenCTIApiClient"]
        RabbitMQ["pika / RabbitMQ Broker"]
        WorkTracker["OpenCTIApiWork"]
        PytestEngine["pytest Framework"]
    end

    LocalDev --> DockerInfra
    DockerInfra --> RabbitMQ
    ConnectorSrc --> Helper
    Helper --> APIClient
    Helper --> RabbitMQ
    RabbitMQ --> WorkTracker
    TestSuite --> Helper
    TestSuite --> PytestEngine
    PytestEngine --> ConnectorSrc
```

Sources: [opencti-platform/opencti-dev/docker-compose.yml:1-122](), [docs/docs/development/platform.md:81-93](), [client-python/setup.cfg:67-70](), [client-python/tests/01-unit/connector_helper/test_batch_callback_wrapper.py:1-5](), [client-python/pycti/api/opencti_api_work.py:1-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/instructions/docs.instructions.md](.github/instructions/docs.instructions.md)
- [docs/README.md](docs/README.md)
- [docs/docs/assets/css/custom.css](docs/docs/assets/css/custom.css)
- [docs/docs/assets/images/favicon.png](docs/docs/assets/images/favicon.png)
- [docs/docs/assets/logo.png](docs/docs/assets/logo.png)
- [docs/docs/deployment/assets/cluster-mode.png](docs/docs/deployment/assets/cluster-mode.png)
- [docs/docs/deployment/assets/csv.png](docs/docs/deployment/assets/csv.png)
- [docs/docs/deployment/assets/streams.png](docs/docs/deployment/assets/streams.png)
- [docs/docs/deployment/assets/taxii.png](docs/docs/deployment/assets/taxii.png)
- [docs/docs/deployment/authentication.md](docs/docs/deployment/authentication.md)
- [docs/docs/deployment/breaking-changes.md](docs/docs/deployment/breaking-changes.md)
- [docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md](docs/docs/deployment/breaking-changes/6.5-generation-scenario-opencti-openbas-placeholders.md)
- [docs/docs/deployment/connectors.md](docs/docs/deployment/connectors.md)
- [docs/docs/deployment/installation.md](docs/docs/deployment/installation.md)
- [docs/docs/deployment/integrations.md](docs/docs/deployment/integrations.md)
- [docs/docs/deployment/mcp-server.md](docs/docs/deployment/mcp-server.md)
- [docs/docs/deployment/overview.md](docs/docs/deployment/overview.md)
- [docs/docs/deployment/resources.md](docs/docs/deployment/resources.md)
- [docs/docs/deployment/upgrade.md](docs/docs/deployment/upgrade.md)
- [docs/docs/index.md](docs/docs/index.md)
- [docs/mkdocs.yml](docs/mkdocs.yml)
- [docs/overrides/main.html](docs/overrides/main.html)
- [opencti-platform/opencti-front/lang/back/de.json](opencti-platform/opencti-front/lang/back/de.json)
- [opencti-platform/opencti-front/lang/back/en.json](opencti-platform/opencti-front/lang/back/en.json)
- [opencti-platform/opencti-front/lang/back/es.json](opencti-platform/opencti-front/lang/back/es.json)
- [opencti-platform/opencti-front/lang/back/fr.json](opencti-platform/opencti-front/lang/back/fr.json)
- [opencti-platform/opencti-front/lang/back/it.json](opencti-platform/opencti-front/lang/back/it.json)
- [opencti-platform/opencti-front/lang/back/ja.json](opencti-platform/opencti-front/lang/back/ja.json)
- [opencti-platform/opencti-front/lang/back/ko.json](opencti-platform/opencti-front/lang/back/ko.json)
- [opencti-platform/opencti-front/lang/back/ru.json](opencti-platform/opencti-front/lang/back/ru.json)
- [opencti-platform/opencti-front/lang/back/zh.json](opencti-platform/opencti-front/lang/back/zh.json)
- [opencti-platform/opencti-front/lang/front/de.json](opencti-platform/opencti-front/lang/front/de.json)
- [opencti-platform/opencti-front/lang/front/en.json](opencti-platform/opencti-front/lang/front/en.json)
- [opencti-platform/opencti-front/lang/front/es.json](opencti-platform/opencti-front/lang/front/es.json)
- [opencti-platform/opencti-front/lang/front/fr.json](opencti-platform/opencti-front/lang/front/fr.json)
- [opencti-platform/opencti-front/lang/front/it.json](opencti-platform/opencti-front/lang/front/it.json)
- [opencti-platform/opencti-front/lang/front/ja.json](opencti-platform/opencti-front/lang/front/ja.json)
- [opencti-platform/opencti-front/lang/front/ko.json](opencti-platform/opencti-front/lang/front/ko.json)
- [opencti-platform/opencti-front/lang/front/ru.json](opencti-platform/opencti-front/lang/front/ru.json)
- [opencti-platform/opencti-front/lang/front/zh.json](opencti-platform/opencti-front/lang/front/zh.json)
- [opencti-platform/opencti-front/src/schema/relay.schema.graphql](opencti-platform/opencti-front/src/schema/relay.schema.graphql)
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql](opencti-platform/opencti-graphql/config/schema/opencti.graphql)
- [opencti-platform/opencti-graphql/src/generated/graphql.ts](opencti-platform/opencti-graphql/src/generated/graphql.ts)

</details>



This page provides definitions for codebase-specific terms, abbreviations, jargon, and domain concepts used throughout the OpenCTI platform. It is intended as a detailed technical reference for onboarding engineers to understand how domain concepts map to concrete code implementations and data flows within the system. Each entry contains pointers to relevant files, classes, or functions to facilitate further exploration of the codebase.

---

## Core Domain Terms

### SDO (STIX Domain Object)
A **STIX Domain Object** represents a contextual entity in the cyber threat intelligence (CTI) graph, such as Threat Actors, Intrusion Sets, Malware, or Reports. SDOs model real-world threat concepts and group related data. In OpenCTI, SDOs are implemented as classes extending the `StixDomainObject` base, managing CRUD, validation, enrichment, and relationships.

- **Implementation & Logic:**
  - Core SDO behaviors, including data model representation and business logic for attributes specific to domain objects.
- **Schema:**
  - The GraphQL schema defines the `StixDomainObject` type and implements access control capabilities via the `@auth` directive [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3]().
- **TypeScript Types:**
  - SDO types can be found in generated TypeScript definitions, facilitating type-safe API usage [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]().

**Code Pointers:**
- [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3]()
- [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-3](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-110]()

---

### SCO (STIX Cyber Observable)
A **STIX Cyber Observable** captures technical artifacts or observable facts about a network or host environment, such as IP addresses, domain names, file hashes, or email messages. Unlike SDOs which represent threat entities, SCOs represent concrete technical observations.

- **Implementation & Logic:**
  - Core logic managing SCOs resides in domain modules, including specialized validation and persistence logic.
- **Schema:**
  - Defined across GraphQL schemas supporting polymorphic SCO types.
- **Mappings:**
  - The Python SDK (`pycti`) includes mapping utilities to correlate observable types to their STIX equivalents.

**Code Pointers:**
- Relay Schema: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:31-43]()
- Generated Types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-98]()

Sources: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:31-43](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:84-98]()

---

### Internal ID vs. STIX ID
OpenCTI utilizes two identifier systems to balance internal performance needs with STIX interoperability:

1. **Internal ID:**  
   A random UUIDv4 generated internally for database indexing, fast lookups, and internal referencing.

2. **STIX ID:**  
   A deterministic UUIDv5 computed from object type and intrinsic attributes, following STIX 2.1 standards (e.g., `indicator--<UUID>`), enabling consistent interchange between OpenCTI instances and other CTI systems.

Identification logic is carefully encapsulated, enabling seamless translation between these IDs in API, database, and the GraphQL layer via specialized scalars.

**Code Pointers:**
- GraphQL scalar `StixId`: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:32-32]()
- GraphQL scalar `StixRef`: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:33-33]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:32-33]()

---

## System Components & Services

### Manager Services
Manager services are backend workers running within the OpenCTI backend or as separate nodes handling asynchronous tasks, data synchronization, and maintenance operations.

- **History Manager:**  
  Tracks entity changes for auditability and history UI tabs. It subscribes to Redis Streams events for change logs.

- **Task Manager:**  
  Controls and schedules bulk operations like merges, enrichment, and rules application.

- **Sync Manager:**  
  Handles synchronization between multiple OpenCTI instances by streaming events in real-time with SSE.

- **Publisher Manager:**  
  Manages notification deliveries (email, webhook, UI notifications) based on platform triggers.

- **Decay Manager:**  
  Applies automatic decay to indicator scores based on configured rules.

**Code Pointers:**
- Generated Manager Configuration Types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25]()

Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25]()

---

### Connector
Connectors are external Python processes that ingest, enrich, or export data by interacting with OpenCTI via RabbitMQ queues and the GraphQL API. There are distinct connector types:

- **Import Connectors:** ingest external data sources (e.g., TAXII, CSV).
- **Enrichment Connectors:** augment existing data with additional context.
- **Stream Connectors:** export data to external systems in real time.

Connectors use the Python SDK and are integrated into the worker system for asynchronous processing.

**Code Pointers:**
- GraphQL Connector Definition: [opencti-platform/opencti-graphql/src/generated/graphql.ts:87-87]()

Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:87-87]()

---

## Code Patterns & Jargon

### EditInput / EditOperation
OpenCTI adopts a generic GraphQL input pattern to perform edits on entities rather than defining distinct mutations for every attribute. 

- `EditInput` describes the target field, operation, and values.
- `EditOperation` enum supports `add`, `replace`, and `remove`.

This pattern enables flexibility in mutations, allowing batch updates on nested or complex fields.

**Code Pointers:**
- GraphQL input and enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:200-210]()
- Relay Schema edit input: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:211-222]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:200-210](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:211-222]()

---

### FilterGroup
`FilterGroup` is a recursive GraphQL input type that enables construction of complex nested logical queries using `AND` / `OR` semantics. This mechanism underpins the platform's advanced filtering features in API queries and UI search.

- Supports logical grouping of filters for granular queries.
- Manages combination of multiple conditions with different operators (e.g., `contains`, `search`).
- Backend utilities transform these filter groups into middleware queries targeting Elasticsearch or OpenSearch.

**Code Pointers:**
- GraphQL input: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:159-163]()
- Filter operators: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()
- Relay Schema filter definition: [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-163](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

---

## Technical Abbreviations

| Abbreviation | Full Term                          | Context in Code                                                                                      |
|--------------|----------------------------------|----------------------------------------------------------------------------------------------------|
| **RBAC**     | Role-Based Access Control         | Managed using GraphQL `Capabilities` enums and roles defined in user and access domains [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95](). |
| **SSE**      | Server-Sent Events                | Used for real-time streaming of data updates to the frontend UI and Sync manager.                   |
| **TTL**      | Time To Live                     | Used for cache expiration, Redis session timeouts, and indicator score decay.                       |
| **EE**       | Enterprise Edition                | Special features gated by license checks and enabled only for Enterprise subscriptions.             |
| **TAXII**    | Trusted Automated Exchange of Intelligence Information | Protocol implemented in backend API for standardized threat data sharing.                           |
| **NLQ**      | Natural Language Query            | AI-powered query interface converting text into filter groups for search.                           |
| **PIR**      | Priority Intelligence Requirement | Intelligence collection priorities managed via a dedicated module and related APIs [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44](). |

**Code Pointers:**
- `Capabilities` enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()
- PIR types: [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95](), [opencti-platform/opencti-graphql/src/generated/graphql.ts:44-44]()

---

## Data Flow Diagrams

### Query Resolution Data Flow: From Natural Language UI to Code Entity

Shows how a user-generated filter in the React UI propagates through the system layers to produce filtered data from the search engine.

```mermaid
graph TD
    User["UserInterfaceReactUI"] -->|SelectsFilterGroup| Relay["RelayGraphQLClient"]
    Relay -->|GraphQLQuery| Apollo["ApolloServerOpenCTIGraphQL"]
    Apollo -->|CallsResolverLogic| Resolver["stixCoreObjectResolver"]
    Resolver -->|InvokesDomain| Domain["stixCoreObjectDomain"]
    Domain -->|ProxiesToMiddleware| Middleware["middlewareLoader"]
    Middleware -->|ExecutesQuery| SearchEngine["ElasticsearchOpenSearch"]

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        Relay
        Apollo
        Resolver
        Domain
        Middleware
        SearchEngine
    end
```
Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-163](), [opencti-platform/opencti-front/src/schema/relay.schema.graphql:171-182]()

---

### Connector Ingestion Lifecycle: From External Connector to Core Storage

Illustrates how an external Python connector pushes a STIX bundle into OpenCTI, which is processed by the worker, ingested into the database, and triggers manager updates and synchronization.

```mermaid
graph LR
    Connector["ExternalPythonConnector"] -->|PushesSTIXBundle| RabbitMQ["RabbitMQPushQueue"]
    RabbitMQ -->|ConsumedByWorker| Worker["openctiWorkerPython"]
    Worker -->|CallsGraphQLMutation| API["openctiGraphqlHttpApi"]
    API -->|ProcessesImport| ImportLogic["stixCoreObjectDomain"]
    ImportLogic -->|PublishesEvent| Redis["RedisStreamsEventBus"]
    Redis -->|NotifiesManagers| Managers["taskManagerHistoryManager"]

    subgraph "External Space"
        Connector
    end

    subgraph "Processing Space"
        Worker
        API
        ImportLogic
        Redis
        Managers
    end
```
Sources: [opencti-platform/opencti-graphql/src/generated/graphql.ts:24-25](), [opencti-platform/opencti-graphql/config/schema/opencti.graphql:87-87]()

---

## Additional Terminology

### Capabilities
Authorization capabilities enumerate fine-grained permissions for different API and UI functionalities (e.g., `KNOWLEDGE_KNUPDATE`, `CONNECTORAPI`). These enumerated capabilities are used with the GraphQL `@auth` directive to enforce role-based access on schema fields and mutations.

**Source:**  
- `Capabilities` enum in schema: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:42-95]()

---

### Filters and Filter Operators
Filters define criteria for querying objects using operators like `eq` (equals), `contains`, `search`, `starts_with`, etc. Supported operators facilitate expressive querying capabilities exposed in APIs and UI search.

**Source:**  
- FilterOperator enum: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:126-150]()

---

### GraphQL Directives in OpenCTI Schema
- `@auth`: Authorization directive to restrict access based on capabilities.
- `@constraint`: Input validation (e.g., minLength, pattern).
- `@ff`: Feature flags to enable/disable APIs or fields dynamically.
- `@public`: Marks publicly accessible fields.

**Source:**  
- Schema directives: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-25]()

Sources: [opencti-platform/opencti-graphql/config/schema/opencti.graphql:1-25]()