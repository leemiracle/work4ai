<!-- source: DeepWiki mcp.deepwiki.com · repo langgenius/dify · page 1 Introduction to Dify · fetched 2026-11-19 -->

# Introduction to Dify

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/backend-code-review/SKILL.md](.agents/skills/backend-code-review/SKILL.md)
- [.gitattributes](.gitattributes)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/linters/.yaml-lint.yml](.github/linters/.yaml-lint.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.vite-hooks/pre-commit](.vite-hooks/pre-commit)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [api/AGENTS.md](api/AGENTS.md)
- [api/controllers/API_SCHEMA_GUIDE.md](api/controllers/API_SCHEMA_GUIDE.md)
- [api/tests/unit_tests/services/billing_client/conftest.py](api/tests/unit_tests/services/billing_client/conftest.py)
- [docs/BACKEND_ARCHITECTURE.md](docs/BACKEND_ARCHITECTURE.md)
- [docs/BACKEND_DATABASE_SCHEMA.md](docs/BACKEND_DATABASE_SCHEMA.md)
- [docs/BACKEND_REPOSITORIES.md](docs/BACKEND_REPOSITORIES.md)
- [docs/BACKEND_SQLALCHEMY.md](docs/BACKEND_SQLALCHEMY.md)
- [vite.config.ts](vite.config.ts)
- [web/docs/lint.md](web/docs/lint.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Dify platform, covering its purpose, key features, supported deployment options, and a map of the repository structure. It serves as the entry point for technical onboarding, mapping high-level concepts to key code entities and repository organization. For detailed technical architecture, see [System Architecture Overview]() and for repository insights, see [Repository Layout and Monorepo Packages](#1.1).

**Sources:** [README.md:1-172](), [docker/docker-compose.yaml:7-209]()

---

## What is Dify?

Dify is an open-source LLM (Large Language Model) application development platform that integrates:

- AI workflows with visual canvas design and execution.
- Retrieval-Augmented Generation (RAG) pipelines for knowledge integration.
- Agent capabilities allowing complex task automation.
- Model management supporting over 100 LLM models from numerous providers.
- Observability features integrated with tools like Opik, Langfuse, and Arize Phoenix.

It empowers developers and organizations to rapidly prototype, customize, and deploy AI-powered applications either in the cloud or self-hosted environments.

### Key Characteristics

- **Multi-Tenancy & RBAC:** Workspace and role-based access control enable secure shared environments.
- **Model-Agnostic:** Unified interface supports 100+ models from providers such as OpenAI, Anthropic, Azure, Google, and many more.
- **Extensible:** Offers a plugin and custom tool ecosystem for expanding functionality.
- **Production-Ready:** Includes quota management, telemetry, and robust background processing.

**Sources:** [README.md:63-114](), [api/pyproject.toml:1-51]()

---

## Edition Types

| Edition | Description | Deployment Options |
| :------------------------- | :------------------------------------------ | :----------------------------- |
| **Dify Cloud (Hosted SaaS)** | Managed cloud service for instant use | https://cloud.dify.ai |
| **Self-Hosted (Community)** | Open-source edition for local or private cloud | Docker Compose, Kubernetes |
| **Enterprise** | Advanced features including SSO, branding | Self-hosted or managed solutions |

**Sources:** [README.md:4-8]()

---

## High-Level Service Architecture

Dify follows a modular microservice architecture with separation into layers for client access, application services, execution environments, and data storage.

```mermaid
graph TB
  subgraph Client_Layer["Client Layer"]
    Browser["Browser"]
    APIClient["APIClient"]
  end

  subgraph Edge_Layer["Edge Layer"]
    Nginx["nginx Proxy Server"]
  end

  subgraph Application_Services["Application Services"]
    APIService["api (langgenius/dify-api)"]
    WorkerService["worker (langgenius/dify-api)"]
    BeatService["worker-beat (langgenius/dify-api)"]
    WebService["web (langgenius/dify-web)"]
    PluginDaemon["plugin_daemon (langgenius/dify-plugin-daemon)"]
    AgentRuntime["dify-agent (langgenius/dify-agent)"]
  end

  subgraph Execution_Layer["Execution Layer"]
    Sandbox["sandbox (langgenius/dify-sandbox)"]
    SSRFProxy["ssrf_proxy (langgenius/dify-ssrf-proxy)"]
    LocalSandbox["local_sandbox (dify-agent-local-sandbox)"]
  end

  subgraph Data_Layer["Data Layer"]
    PostgresDB["db_postgres (PostgreSQL 15-alpine)"]
    Redis["redis (redis:6-alpine)"]
    VectorStore["Vector Store (e.g. Weaviate)"]
    StorageBackend["Storage Backend (e.g. OpenDAL)"]
  end

  Browser --> Nginx
  APIClient --> Nginx

  Nginx -->|"/console/api, /api, /v1"| APIService
  Nginx -->|"/"| WebService

  APIService --> PostgresDB
  APIService --> Redis
  APIService --> VectorStore
  APIService --> Sandbox
  APIService --> StorageBackend
  APIService --- PluginDaemon
  APIService --- AgentRuntime

  WorkerService --> PostgresDB
  WorkerService --> Redis
  WorkerService --> VectorStore
  WorkerService --> StorageBackend
  WorkerService --- AgentRuntime

  BeatService --> Redis

  Sandbox --> SSRFProxy
  AgentRuntime --> LocalSandbox
```

### Architecture Notes

- The single Docker image `langgenius/dify-api` runs different roles (API server, Worker, Beat) selected by environment variable `MODE`.
- Internal communication leverages Docker network, e.g., API service connects to `plugin_daemon` with secured keys.
- The `sandbox` and `ssrf_proxy` provide a secure isolated environment for code execution and controlled network access.
- The `dify-agent` runtime is a standalone agent runtime integrated for complex agent workflows, often interacting with `local_sandbox` for shell workspaces.

**Sources:** [docker/docker-compose.yaml:7-209](), [docker/docker-compose.middleware.yaml:1-186](), [api/pyproject.toml:1-31]()

---

## Core Service Components

### API Service (`api`)

- The core Flask application serving RESTful APIs for console management and user apps.
- Uses modular Pydantic-based configuration (`configs.feature`) for extensible settings.
- Runs with Gunicorn using `gevent` workers by default.

### Worker Service (`worker`)

- Celery worker responsible for asynchronous background tasks like indexing, workflow execution, and document processing.
- Scalable with environment-configured worker count and autoscaling options.

### Web Service (`web`)

- Next.js and React-based frontend offering intuitive UI for building AI workflows, managing agents, and datasets.
- Uses state management libraries such as `zustand` and `jotai` to manage complex UI state and data fetching.

### Sandbox Service (`sandbox`)

- A secure isolated execution environment for running untrusted user code safely.
- Written in Go, it manages network restrictions and resource limits for code execution nodes in workflows.

### Local Sandbox Service (`local_sandbox`)

- A Go-based sandbox specifically for Dify Agent shell workspaces, providing a secure environment for agent code execution.
- Exposes a port for the `dify-agent` backend to interact with it.

**Sources:** [api/pyproject.toml:1-40](), [docker/docker-compose.middleware.yaml:100-156](), [web/package.json:1-140](), [api/configs/feature/__init__.py:21-194]()

---

## Data Layer Components

### Databases

- **PostgreSQL 15** is the primary production database for structured data.
- **MySQL 8.0** is also supported as an alternative.

### Redis

- Used as a caching layer and message broker for Celery.
- Configured with authentication and connection pooling.

### Vector Databases (Vector Stores)

- Supports 23+ vector database providers via a factory abstraction located under `api/providers/vdb/`.
- Includes popular options such as Milvus, Qdrant, PGVector, Weaviate, Elasticsearch, Chroma, and many others.
- Default often configured for Weaviate with endpoints settable in environment files.

### Storage Backends

- Implements file storage through Apache OpenDAL abstraction.
- Supports local filesystem and cloud providers like S3, Aliyun OSS, Azure Blob Storage, Google Storage, Tencent COS, Huawei OBS, Baidu OBS, Volcengine TOS, and Supabase.
- Files include document archives, uploaded assets, and application export bundles.

```mermaid
flowchart LR
  subgraph Data_Layer_Code_Entities["Data Layer Code Entities"]
    PostgresDB["Postgres DB (SQLAlchemy models) - api/extensions/ext_database.py"]
    RedisCache["Redis Cache & Broker - api/extensions/ext_celery.py"]
    VectorFactory["VectorFactory & Vector DB Modules - api/providers/vdb/*"]
    StorageModule["Storage Config & OpenDAL Integration - api/configs/middleware/__init__.py"]
  end

  PostgresDB --> RedisCache
  RedisCache --> VectorFactory
  VectorFactory --> StorageModule

  subgraph Natural_Language_Space["Natural Language Space"]
    VectorDB["Vector Databases (Milvus, Qdrant, Weaviate, etc)"]
    BlobStorage["Cloud & Local Storage Backends"]
    SQLDB["Relational Databases (Postgres, MySQL)"]
    RedisCaching["Redis for Cache & Message Brokering"]
  end

  VectorDB -. maps to .-> VectorFactory
  BlobStorage -. configured by .-> StorageModule
  SQLDB -. represented by .-> PostgresDB
  RedisCaching -. used in .-> RedisCache
```

**Sources:** [api/configs/middleware/__init__.py:7-200](), [api/extensions/ext_celery.py:1-184](), [docker/.env.example:15](), [api/uv.lock:12-52]()

---

## Configuration System Overview

Dify uses a layered configuration setup driven by environment variables and managed with Pydantic models (`BaseSettings`). Configuration settings are grouped by domain for clarity and extensibility.

```mermaid
graph LR
    EnvFiles["Environment Variables (.env, *.env)"] --> PydanticSettings["pydantic_settings.BaseSettings"] --> DifyConfig["configs.feature (e.g., SecurityConfig, AppExecutionConfig)"]

    subgraph Config_Modules["Config Modules"]
        SecurityConfig["SecurityConfig (api/configs/feature/__init__.py)"]
        AppExecutionConfig["AppExecutionConfig (api/configs/feature/__init__.py)"]
        CodeExecutionSandboxConfig["CodeExecutionSandboxConfig (api/configs/feature/__init__.py)"]
        TriggerConfig["TriggerConfig (api/configs/feature/__init__.py)"]
    end

    DifyConfig --> SecurityConfig
    DifyConfig --> AppExecutionConfig
    DifyConfig --> CodeExecutionSandboxConfig
    DifyConfig --> TriggerConfig
```

| Configuration Class | Responsibility | File Path |
| :-------------------------- | :------------------------------------------ | :------------------------------------------------ |
| `SecurityConfig` | Secret keys, token expiry, rate limits | [api/configs/feature/__init__.py:29-93]() |
| `AppExecutionConfig` | Max execution time, concurrency limits | [api/configs/feature/__init__.py:96-118]() |
| `CodeExecutionSandboxConfig` | Sandbox API endpoint and request limits | [api/configs/feature/__init__.py:121-204]() |
| `TriggerConfig` | Webhook request size limits | [api/configs/feature/__init__.py:195-204]() |

**Sources:** [api/configs/feature/__init__.py:1-221](), [docker/.env.example:1-15]()

---

## Supported Deployment Options

Dify supports multiple deployment strategies ranging from fully managed cloud services to self-hosted environments. For details on local setups, environment variables, Makefile targets, and helper scripts, see [Quick Start and Local Development](#1.2).

- **Docker Compose (Recommended):** The primary self-hosting deployment path using pre-configured containers orchestrated via `docker/docker-compose.yaml`.
- **Local Development Environments:** Backend development powered by `uv` workspaces and frontend development orchestrated via `pnpm` workspaces.

**Sources:** [README.md:74-81](), [docker/docker-compose.yaml:1-132](), [Makefile:15-48]()

---

## Repository Structure Overview

Dify is structured as a monorepo containing multiple backend services, frontend packages, developer tooling, and SDKs. For a comprehensive tour of monorepo workspaces and package dependencies, see [Repository Layout and Monorepo Packages](#1.1).

| Folder | Description |
| :------------------------- | :-------------------------------------------------------- |
| `api/` | Backend API server and core Python services |
| `web/` | Next.js React web frontend UI |
| `cli/` | CLI tool `difyctl` for managing deployments and devices |
| `packages/` | Shared TypeScript packages: contracts, UI libraries |
| `dify-agent/` | Python-based agent runtime package |
| `dify-agent-runtime/` | Go-based shellctl sandbox environment runtime |
| `docker/` | Docker Compose stack manifests and environment file templates |
| `e2e/` | End-to-end tests using Cucumber and Playwright |
| `sdks/` | Client SDKs for Python, Node.js, and PHP |
| `docs/` | Additional user and developer documentation |

**Sources:** [AGENTS.md:1-5](), [Makefile:1-10]()

---

## Next Steps & Links to Child Pages

- For an in-depth repository tour and package relationship: see [Repository Layout and Monorepo Packages](#1.1).
- To quickly get a local development environment running using Docker or source scripts, see [Quick Start and Local Development](#1.2).
- For a detailed understanding of system architecture, components, and runtime behavior, refer to [System Architecture Overview]().

---

## System Requirements Summary

| Component | Minimum Requirement |
| :---------------- | :----------------------------------- |
| CPU | 2 cores or more |
| Memory (RAM) | 4 GiB or more |
| Operating System | Linux, macOS, Windows (via Docker) |
| Python | Version 3.13 |
| Node.js | Version 22 (for frontend build) |

**Sources:** [README.md:67-70](), [api/pyproject.toml:4-11](), [api/uv.lock:3-10]()

# End of "Introduction to Dify"

---

