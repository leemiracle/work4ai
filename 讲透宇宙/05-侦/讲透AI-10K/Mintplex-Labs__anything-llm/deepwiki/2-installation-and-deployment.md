<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 2 Installation and Deployment · fetched 2026-11-19 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [README.md](README.md)
- [docker/HOW_TO_USE_DOCKER.md](docker/HOW_TO_USE_DOCKER.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [locales/README.fa-IR.md](locales/README.fa-IR.md)
- [locales/README.ja-JP.md](locales/README.ja-JP.md)
- [locales/README.tr-TR.md](locales/README.tr-TR.md)
- [locales/README.zh-CN.md](locales/README.zh-CN.md)

</details>



This parent section covers deployment options, initial setup, environment management, and packaging workflows for AnythingLLM. The application is designed to run primarily as a containerized stack with persistent storage for relational data, vector embeddings, and uploaded documents.

For detailed deployment procedures, see [Docker Deployment](#2.1). For setting up environment variables, see [Environment Configuration](#2.2). For local development builds and CI pipelines, see [Build Process and CI/CD](#2.3). For production cloud and orchestration guides, see [Cloud Deployments](#2.4).

## Deployment Overview

AnythingLLM packages its core server runtime, document collector pipeline, and React frontend into a unified container image (`mintplexlabs/anythingllm`) [docker/HOW_TO_USE_DOCKER.md:38-41](). 

| Deployment Approach | Target Use Case | Complexity |
|---------------------|-----------------|------------|
| **Docker Run / Compose** | Production single-instance deployments, local evaluation | Low |
| **Local Source Build** | Development, custom modifications, bare-metal setups | High |
| **Cloud Templates & Helm** | Kubernetes clusters, AWS CloudFormation, GCP, DigitalOcean | Medium/High |

**Sources:** [docker/HOW_TO_USE_DOCKER.md:38-41](), [docker/docker-compose.yml:8-12]()

## System Requirements and Default Components

The application requires modest resources for baseline operation, scaling proportionally with document volume and vector database size.

### Minimum Hardware Requirements
- **RAM**: 2GB minimum (4GB+ recommended for cloud instances) [docker/HOW_TO_USE_DOCKER.md:8-10]().
- **Disk**: 10GB minimum storage recommended for documents, SQLite databases, and vector stores [docker/HOW_TO_USE_DOCKER.md:9-10]().
- **CPU**: Multi-architecture support for `amd64` and `arm64` [docker/HOW_TO_USE_DOCKER.md:38-38]().

### Default Out-of-the-Box Components
- **Vector Database**: Embedded `LanceDB` instance [docker/HOW_TO_USE_DOCKER.md:16-16]().
- **Embedding Engine**: Native on-instance embedder (`Xenova/all-MiniLM-L6-v2` via server runtime) [docker/HOW_TO_USE_DOCKER.md:18-18]().
- **Relational DB**: SQLite (`anythingllm.db`) managed through Prisma ORM.

**Sources:** [docker/HOW_TO_USE_DOCKER.md:5-18]()

## Deployment Architecture & Component Mapping

The following diagram maps the logical system components to their physical code entities and container network interfaces:

**System Entity Mapping**
```mermaid
graph TB
    subgraph Container["Docker Runtime: mintplexlabs/anythingllm"]
        Server["Server Process<br/>"server/index.js""]
        Collector["Collector Process<br/>"collector/index.js""]
        Frontend["Frontend Bundle<br/>"server/public""]
        Prisma["Prisma ORM Client<br/>"server/prisma""]
    end
    
    subgraph Volumes["Persistent Bindings"]
        Storage["/app/server/storage<br/>("anythingllm.db", "lancedb/")"]
        Env[".env Configuration<br/>("server/.env")"]
        HotDir["/app/collector/hotdir<br/>(Staging Directory)"]
    end
    
    subgraph External["External Host Services"]
        Ollama["Ollama API<br/>"host.docker.internal:11434""]
        CloudLLM["OpenAI/Anthropic API<br/>"api.openai.com""]
    end
    
    Server ---|Port 3001| Frontend
    Server --- Prisma
    Prisma ---|SQLite| Storage
    Server ---|Internal RPC| Collector
    Collector --- HotDir
    Server --- Env
    Server --- External
```

**Sources:** [docker/docker-compose.yml:8-31](), [docker/HOW_TO_USE_DOCKER.md:58-63]()

## Storage and Persistence Architecture

To preserve state across container updates and image rebuilds, critical runtime paths must be mounted to host volumes.

### Critical Storage Paths

| Container Path | Purpose & Code Entity | Persistence Method |
|----------------|-----------------------|--------------------|
| `/app/server/storage` | SQLite database (`anythingllm.db`), `lancedb/` vector store, and parsed documents [docker/docker-compose.yml:20-20]() | Bind Mount |
| `/app/collector/hotdir` | Raw document upload staging area [docker/docker-compose.yml:21-21]() | Bind Mount |
| `/app/server/.env` | Runtime configuration variables [docker/docker-compose.yml:19-19]() | Bind Mount |

**Storage Volume Layout**
```mermaid
graph LR
    subgraph Host["Host Machine Storage"]
        Path["$STORAGE_LOCATION"]
    end
    
    subgraph ContainerStorage["Container Storage Root"]
        DB["anythingllm.db<br/>(Prisma Relational Data)"]
        Vector["lancedb/<br/>(LanceDB Vectors)"]
        Docs["documents/<br/>(Parsed Content)"]
    end
    
    Path -->|Bind Mount| ContainerStorage
    ContainerStorage --- DB
    ContainerStorage --- Vector
    ContainerStorage --- Docs
```

**Sources:** [docker/docker-compose.yml:18-22](), [docker/HOW_TO_USE_DOCKER.md:122-123]()

## Sub-Topic Guides

For implementation specifics and deep dives into each installation facet, refer to the child pages:
- **[Docker Deployment](#2.1)** — Detailed docker-compose templates, volume permission configurations, and host networking resolutions.
- **[Environment Configuration](#2.2)** — Comprehensive documentation of `.env` schema, security keys, and tuning options.
- **[Build Process and CI/CD](#2.3)** — Contribution workflows, build scripts, and devcontainer environments.
- **[Cloud Deployments](#2.4)** — Terraform scripts, AWS CloudFormation templates, Kubernetes Helm charts, and bare-metal installation procedures.

**Sources:** [docker/HOW_TO_USE_DOCKER.md:1-204](), [docker/docker-compose.yml:1-31]()

---

