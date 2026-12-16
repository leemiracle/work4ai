<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 2 Installation and Deployment · fetched 2026-11-16 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [BARE_METAL.md](BARE_METAL.md)
- [docker/HOW_TO_USE_DOCKER.md](docker/HOW_TO_USE_DOCKER.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This section provides an overview of deploying AnythingLLM, including system requirements, deployment architecture, and storage considerations. AnythingLLM is designed to run as a containerized application with persistent storage for databases, vector stores, and uploaded documents.

For detailed deployment instructions, see [Docker Deployment](#2.1). For configuration options, see [Environment Configuration](#2.2). For build and development setup, see [Build Process and CI/CD](#2.3). For specialized environments, see [Cloud Deployments](#2.4).

## Deployment Overview

AnythingLLM is distributed as a Docker container and supports multiple deployment approaches:

| Deployment Method | Use Case | Complexity |
|------------------|----------|------------|
| **Docker Pull + Run** | Production deployments, single-instance setup | Low |
| **Docker Compose** | Production with custom configuration | Low |
| **Local Build** | Development, custom modifications | High |
| **Helm / Cloud Templates** | Kubernetes, AWS, GCP, DigitalOcean | Medium/High |

The application packages three core services into a single container:
- **Server Process**: Main application API and UI serving on Port 3001.
- **Collector Process**: Document processing service.
- **Frontend**: Static React application built and served by the server.

**Sources:** [docker/HOW_TO_USE_DOCKER.md:1-20]()

## System Requirements

### Minimum Hardware Requirements

| Resource | Requirement | Notes |
|----------|-------------|-------|
| **RAM** | 2GB minimum | 4GB+ recommended for cloud instances (AWS/GCP/Azure) [docker/HOW_TO_USE_DOCKER.md:8-10]() |
| **Disk** | 10GB minimum | Proportional to data (documents, vectors, models) [docker/HOW_TO_USE_DOCKER.md:10-10]() |
| **CPU** | amd64 or arm64 | Multi-architecture support for Intel/AMD and Apple Silicon/ARM [docker/HOW_TO_USE_DOCKER.md:38-38]() |

### Software Requirements

- **Docker** v18.03+ (Win/Mac) or v20.10+ (Linux) [docker/HOW_TO_USE_DOCKER.md:27-28]()
- **Node.js** v18 and **Yarn** (for local development/builds) [BARE_METAL.md:15-16]()
- Access to an LLM (local via Ollama/LocalAI or remote via OpenAI/Anthropic)

### Default Components

AnythingLLM includes built-in components that require no external setup:
- **Vector Database**: `LanceDB` (embedded) [docker/HOW_TO_USE_DOCKER.md:16-16]()
- **Embedding Engine**: Native embedder (on-instance privately) [docker/HOW_TO_USE_DOCKER.md:18-18]()
- **SQLite Database**: `anythingllm.db` (managed via Prisma) [BARE_METAL.md:26-26]()

**Sources:** [docker/HOW_TO_USE_DOCKER.md:5-18](), [BARE_METAL.md:10-16]()

## Deployment Architecture

The following diagram maps the logical system components to their physical code entities and network interfaces:

**System Entity Mapping**
```mermaid
graph TB
    subgraph Container["Docker: mintplexlabs/anythingllm"]
        Server["Server (Node.js)<br/>'server/index.js'"]
        Collector["Collector (Node.js)<br/>'collector/index.js'"]
        Frontend["Frontend (React Dist)<br/>'server/public'"]
        Prisma["Prisma Client<br/>'server/prisma'"]
    end
    
    subgraph Volumes["Persistent Storage Bindings"]
        Storage["/app/server/storage<br/>(anythingllm.db, lancedb/)"]
        Env[".env File<br/>(Config Variables)"]
        HotDir["/app/collector/hotdir<br/>(Upload Staging)"]
    end
    
    subgraph External["External Services"]
        Ollama["Ollama API<br/>'host.docker.internal:11434'"]
        CloudLLM["OpenAI/Anthropic API<br/>'api.openai.com'"]
    end
    
    Server ---|Port 3001| Frontend
    Server --- Prisma
    Prisma ---|SQLite| Storage
    Server ---|Internal Request| Collector
    Collector --- HotDir
    Server --- Env
    Server --- External
```

**Sources:** [docker/docker-compose.yml:8-31](), [docker/HOW_TO_USE_DOCKER.md:94-133]()

### Port Mapping

| Container Port | Host Port | Service | Purpose |
|----------------|-----------|---------|---------|
| 3001 | 3001 | `anythingllm` | Main UI and API [docker/docker-compose.yml:25-25]() |

### Container Capabilities

The container requires the `SYS_ADMIN` capability for sandbox operations and certain document processing tasks:

```yaml
cap_add:
  - SYS_ADMIN
```

**Sources:** [docker/docker-compose.yml:16-17](), [docker/HOW_TO_USE_DOCKER.md:59-59]()

## Storage Architecture

AnythingLLM uses a persistent storage volume that must be mounted from the host to preserve data across container updates.

### Critical Storage Paths

| Path in Container | Code Entity / Purpose | Persistence Method |
|------------------|-----------------------|---------------------|
| `/app/server/storage` | SQLite Database (`anythingllm.db`), LanceDB vector store, and parsed documents | Volume Mount [docker/docker-compose.yml:20-20]() |
| `/app/collector/hotdir` | Document upload staging directory | Volume Mount [docker/docker-compose.yml:21-21]() |
| `/app/server/.env` | Environment configuration file | Volume Mount [docker/docker-compose.yml:19-19]() |

### Storage Volume Structure
```mermaid
graph LR
    subgraph Host["Host Machine"]
        Path["$STORAGE_LOCATION"]
    end
    
    subgraph AppStorage["/app/server/storage"]
        DB["anythingllm.db<br/>(Relational Data)"]
        Vector["lancedb/<br/>(Vector Data)"]
        Docs["documents/<br/>(Parsed Content)"]
    end
    
    Path -->|Mount| AppStorage
    AppStorage --- DB
    AppStorage --- Vector
    AppStorage --- Docs
```

**Sources:** [docker/docker-compose.yml:18-22](), [docker/HOW_TO_USE_DOCKER.md:122-123]()

## Host Service Access

When running in Docker, services on the host (like Ollama) are not reachable via `localhost`.

### Host Networking Translation

| Environment | Host Service URL | URL in AnythingLLM |
|-------------|------------------|-------------------|
| **Windows/Mac** | `http://localhost:11434` | `http://host.docker.internal:11434` [docker/HOW_TO_USE_DOCKER.md:27-31]() |
| **Linux** | `http://localhost:11434` | `http://172.17.0.1:11434` [docker/HOW_TO_USE_DOCKER.md:182-183]() |

**Sources:** [docker/HOW_TO_USE_DOCKER.md:182-186](), [docker/docker-compose.yml:30-31]()

## User and Permission Management

The Docker container runs as a non-root user by default.

| Setting | Default | Purpose |
|---------|---------|---------|
| `ARG_UID` | 1000 | User ID for container process [docker/docker-compose.yml:14-14]() |
| `ARG_GID` | 1000 | Group ID for container process [docker/docker-compose.yml:15-15]() |

If there is a mismatch between your host user UID/GID and what is set in the `.env` file, you may experience permission issues [docker/HOW_TO_USE_DOCKER.md:146-148]().

**Sources:** [docker/docker-compose.yml:13-15](), [docker/HOW_TO_USE_DOCKER.md:146-148]()

## Quick Start Reference

### Standard Docker Run (Linux/MacOS)

```bash
export STORAGE_LOCATION=$HOME/anythingllm
mkdir -p $STORAGE_LOCATION && touch "$STORAGE_LOCATION/.env"
docker run -d -p 3001:3001 \
  --cap-add SYS_ADMIN \
  -v ${STORAGE_LOCATION}:/app/server/storage \
  -v ${STORAGE_LOCATION}/.env:/app/server/.env \
  -e STORAGE_DIR="/app/server/storage" \
  mintplexlabs/anythingllm
```

**Sources:** [docker/HOW_TO_USE_DOCKER.md:54-64]()

## Related Documentation

- **[Docker Deployment](#2.1)** — Advanced Docker and Compose configurations.
- **[Environment Configuration](#2.2)** — Reference for all `.env` variables.
- **[Build Process and CI/CD](#2.3)** — Local setup via `yarn setup`.
- **[Cloud Deployments](#2.4)** — Helm charts and Terraform/CloudFormation templates.

---

