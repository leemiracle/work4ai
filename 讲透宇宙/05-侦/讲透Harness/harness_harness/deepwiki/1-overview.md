<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [.local.env](.local.env)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [Makefile](Makefile)
- [README.md](README.md)
- [app/api/controller/githook/client.go](app/api/controller/githook/client.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/pipeline/runner/runner.go](app/pipeline/runner/runner.go)
- [app/pipeline/runner/runner_test.go](app/pipeline/runner/runner_test.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [infraprovider/docker_client_factory.go](infraprovider/docker_client_factory.go)
- [infraprovider/docker_client_factory_test.go](infraprovider/docker_client_factory_test.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



Harness Gitness is an open-source development platform that provides source code hosting, pull request management, CI/CD pipeline execution, artifact registry, and cloud-based development environments (Gitspaces). It combines the functionality of platforms like GitHub/GitLab with integrated build automation and container-based development environments.

This document provides a high-level overview of the Gitness system architecture, core subsystems, and how the codebase is organized. For detailed information on specific subsystems:
- Overall architecture and data flow: see [System Architecture](#1.1)
- Dependency management and initialization: see [Dependency Injection with Wire](#1.2)
- Frontend structure and Micro-Frontends: see [Frontend Architecture and Module Federation](#1.3)
- API design and communication: see [API Layer and Service Architecture](#1.4)

---

## System Architecture

The Gitness architecture follows a layered approach, separating concerns between the presentation (UI), API handling, business logic, and data persistence.

### Bridging Natural Language to Code Entity Space

The following diagram maps high-level system components to their specific implementation entities in the codebase.

**Component to Code Mapping**
```mermaid
graph TB
    subgraph "Presentation & API"
        UI["Web UI<br/>(React SPA)"]
        Router["NewAPIHandler<br/>app/router/api.go"]
        AuthN["JWTAuthenticator<br/>app/auth/authn"]
    end
    
    subgraph "Domain Logic (Controllers)"
        RepoCtrl["repo.Controller<br/>app/api/controller/repo"]
        PRCtrl["pullreq.Controller<br/>app/api/controller/pullreq"]
        GSCtrl["gitspace.Controller<br/>app/api/controller/gitspace"]
    end
    
    subgraph "Business Services"
        MergeSvc["merge.Service<br/>app/services/merge"]
        GSOrch["orchestrator.Orchestrator<br/>app/gitspace/orchestrator"]
        Importer["importer.Service<br/>app/services/importer"]
    end
    
    subgraph "Data & Infrastructure"
        GitEngine["git.Interface<br/>git/interface.go"]
        Store["PrincipalStore / RepoStore<br/>app/store/database.go"]
        DB["SQL Database<br/>(Postgres/SQLite)"]
    end

    UI -- "REST Calls" --> Router
    Router -- "Middleware" --> AuthN
    AuthN --> RepoCtrl
    AuthN --> PRCtrl
    
    RepoCtrl --> Importer
    PRCtrl --> MergeSvc
    GSCtrl --> GSOrch
    
    MergeSvc --> GitEngine
    Importer --> Store
    Store --> DB
```

**Sources**:
- [app/router/api.go:104-135]()
- [app/store/database.go:28-140]()
- [cmd/gitness/wire_gen.go:12-39]()

For a deep dive into the interactions between these layers, see [System Architecture](#1.1).

---

## Core Subsystems

Gitness is organized into distinct functional domains, each with dedicated controllers, services, and data stores:

### Git Hosting and Repository Management
Handles Git repository operations, including creation, cloning, browsing content, and managing branches/tags. The `repo.Controller` serves as the primary entry point for repository-related API requests.
- **Key Files**: [app/api/controller/repo/controller.go](), [git/interface.go]()
- **Details**: see [Repository Management](#3)

### Pull Request System
Manages code review workflows, including creating PRs, submitting reviews, tracking approvals, and executing merges with branch protection rules.
- **Key Files**: [app/api/controller/pullreq/controller.go](), [app/services/pullreq/pullreq.go]()
- **Details**: see [Pull Request System](#2)

### CI/CD Pipeline System
Executes containerized builds based on YAML configurations. It supports both Drone (V0) and Harness (V1) schema formats and uses a runner architecture for execution.
- **Key Files**: [app/pipeline/runner/runner.go](), [app/api/controller/pipeline/controller.go]()
- **Details**: see [CI/CD Pipeline System](#4)

### Artifact Registry
A multi-package registry supporting Docker, Maven, NPM, and more. It utilizes a specialized storage layer for OCI and generic blobs.
- **Key Files**: [registry/app/api/]() (not fully shown), [types/config.go:95-96]()
- **Details**: see [Artifact Registry](#5)

### Gitspace Development Environments
Provisioning of cloud-based development environments (CDE) using container orchestrators and IDE integrations (VSCode, JetBrains).
- **Key Files**: [app/api/controller/gitspace/controller.go](), [app/gitspace/orchestrator/orchestrator.go]()
- **Details**: see [Gitspace Development Environments](#6)

---

## Technology Stack and Wiring

### Backend Stack
Gitness is written in **Go** and utilizes **Google Wire** for compile-time dependency injection. It supports both **PostgreSQL** and **SQLite3** as database backends.

**Dependency Graph and Entry Point**
```mermaid
graph LR
    subgraph "Initialization"
        Main["main.go"]
        Config["types.Config"]
        Wire["wire_gen.go<br/>(initSystem)"]
    end
    
    subgraph "Infrastructure"
        DB["*sqlx.DB"]
        Git["git.Interface"]
        Events["events.System"]
    end
    
    subgraph "Application"
        Stores["PrincipalStore / SpaceStore"]
        Services["importer.Service / pullreq.Service"]
        Controllers["repo.Controller / pullreq.Controller"]
    end

    Main --> Config
    Main --> Wire
    Wire --> DB
    Wire --> Git
    Wire --> Events
    DB --> Stores
    Stores --> Services
    Services --> Controllers
    Git --> Services
```

**Sources**:
- [cmd/gitness/wire_gen.go:1-100]()
- [types/config.go:30-96]()
- [app/store/database.go:28-140]()

For details on how these components are wired together, see [Dependency Injection with Wire](#1.2).

### Frontend Stack
The frontend is a **React** Single Page Application (SPA) using **TypeScript**. It employs **Module Federation** to integrate the Artifact Registry as a Micro-Frontend (MFE).
- **Build System**: Webpack and Yarn [Dockerfile:16-17]().
- **API Integration**: Generated hooks based on OpenAPI specifications [README.md:134-141]().

For more information, see [Frontend Architecture and Module Federation](#1.3) and [API Layer and Service Architecture](#1.4).

---

## Configuration and Deployment

The system is configured via environment variables and `.env` files. The primary configuration structure is `types.Config`.

| Category | Config Prefix | Description |
| :--- | :--- | :--- |
| **Server** | `GITNESS_HTTP_` | Port, host, and protocol settings [types/config.go:129-133]() |
| **Database** | `GITNESS_DATABASE_` | Driver (postgres/sqlite3) and datasource [Dockerfile:81-82]() |
| **Git** | `GITNESS_GIT_` | Root directory and default branch [types/config.go:99-111]() |
| **URL** | `GITNESS_URL_` | Base URLs for API, UI, and Git operations [types/config.go:54-96]() |

**Sources**:
- [types/config.go:30-153]()
- [cli/operations/server/config.go:60-104]()
- [Dockerfile:72-96]()

For build instructions and local setup, see [Build System and Developer Tooling](#13.2).

---

