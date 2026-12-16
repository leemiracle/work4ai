<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 1 OpenCTI Platform Overview · fetched 2026-11-19 -->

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

