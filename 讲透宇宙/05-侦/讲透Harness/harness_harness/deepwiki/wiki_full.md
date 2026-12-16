# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/commit.go](app/api/controller/repo/commit.go)
- [app/api/controller/repo/commit_test.go](app/api/controller/repo/commit_test.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/create_branch.go](app/api/controller/repo/create_branch.go)
- [app/api/controller/repo/create_commit_tag.go](app/api/controller/repo/create_commit_tag.go)
- [app/api/controller/repo/delete_branch.go](app/api/controller/repo/delete_branch.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/handler/repo/delete_branch.go](app/api/handler/repo/delete_branch.go)
- [app/api/handler/repo/find_redirect.go](app/api/handler/repo/find_redirect.go)
- [app/api/handler/repo/summary.go](app/api/handler/repo/summary.go)
- [app/api/middleware/encode/encode.go](app/api/middleware/encode/encode.go)
- [app/api/middleware/encode/encode_test.go](app/api/middleware/encode/encode_test.go)
- [app/api/middleware/goget/goget.go](app/api/middleware/goget/goget.go)
- [app/api/middleware/logging/logging.go](app/api/middleware/logging/logging.go)
- [app/api/middleware/web/public_access.go](app/api/middleware/web/public_access.go)
- [app/api/openapi/rules.go](app/api/openapi/rules.go)
- [app/api/request/connector.go](app/api/request/connector.go)
- [app/api/request/infra_provider.go](app/api/request/infra_provider.go)
- [app/api/request/rule.go](app/api/request/rule.go)
- [app/api/request/secret.go](app/api/request/secret.go)
- [app/paths/paths.go](app/paths/paths.go)
- [app/paths/paths_test.go](app/paths/paths_test.go)
- [app/router/api.go](app/router/api.go)
- [app/router/git.go](app/router/git.go)
- [app/router/secure.go](app/router/secure.go)
- [app/router/web.go](app/router/web.go)
- [app/router/wire.go](app/router/wire.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [git/api/diff.go](git/api/diff.go)
- [git/branch.go](git/branch.go)
- [git/diff.go](git/diff.go)
- [git/enum/ref.go](git/enum/ref.go)
- [git/merge.go](git/merge.go)
- [git/merge/check.go](git/merge/check.go)
- [git/merge/merge.go](git/merge/merge.go)
- [git/operations.go](git/operations.go)
- [git/parser/diff_cut.go](git/parser/diff_cut.go)
- [git/parser/diff_cut_test.go](git/parser/diff_cut_test.go)
- [git/parser/errors.go](git/parser/errors.go)
- [git/parser/hunk.go](git/parser/hunk.go)
- [git/ref.go](git/ref.go)
- [git/tag.go](git/tag.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/check/path.go](types/check/path.go)
- [types/commit.go](types/commit.go)
- [types/config.go](types/config.go)
- [types/enum/rule.go](types/enum/rule.go)
- [types/path.go](types/path.go)
- [web/dist.go](web/dist.go)

</details>



This document explains the overall system architecture of Harness Gitness, covering the main architectural patterns, component relationships, system initialization, and how the various subsystems interact. It focuses on the structural organization and technical implementation patterns that define the system.

Gitness is a comprehensive DevOps platform with three major functional areas:
1. **Core Git Platform** - Traditional source control with repositories, pull requests, webhooks, and CI/CD pipelines.
2. **Gitspace (Cloud Development Environments)** - Provisions and manages remote development workspaces with multiple IDE support.
3. **Artifact Registry** - Multi-protocol package registry supporting Docker, Helm, Maven, NPM, and 10+ other package types.

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["web/dist<br/>React SPA"]
        RepoUI["RepositoriesListing.tsx"]
        PRUI["PullRequest.tsx<br/>Conversation.tsx"]
        PipelineUI["AddUpdatePipeline.tsx"]
        GitspaceUI["ListGitspaces.tsx"]
        ARUI["Artifact Registry MFE<br/>VersionFactory"]
    end
    
    subgraph "API Gateway"
        Router["app/router.APIRouter"]
        Auth["authz.Authorizer"]
    end
    
    subgraph "Controllers - app/api/controller"
        RepoCtrl["repo.Controller"]
        PRCtrl["pullreq.Controller"]
        GitspaceCtrl["gitspace.Controller"]
        PipelineCtrl["pipeline.Controller"]
        RegistryCtrl["registry.APIHandler"]
    end
    
    subgraph "Services - app/services"
        RepoSvc["repo.Service"]
        PRSvc["pullreq.Service"]
        GitspaceSvc["gitspace.Service"]
        ProtectionSvc["protection.Manager"]
        ImporterSvc["importer.JobRepository"]
    end
    
    subgraph "Stores - app/store/database"
        RepoStore["database.RepoStore"]
        PullReqStore["database.PullReqStore"]
        GitspaceConfigStore["database.GitspaceConfigStore"]
        GitspaceInstanceStore["database.GitspaceInstanceStore"]
    end
    
    subgraph "Infrastructure"
        DB["database.Database<br/>sqlx.DB"]
        Git["git.Service"]
        Blob["blob.Store"]
        Redis["redis.UniversalClient"]
        Events["events.System"]
    end
    
    UI --> Router
    Router --> Auth
    Auth --> RepoCtrl
    Auth --> PRCtrl
    Auth --> GitspaceCtrl
    Auth --> PipelineCtrl
    Auth --> RegistryCtrl
    
    RepoCtrl --> RepoSvc
    PRCtrl --> PRSvc
    GitspaceCtrl --> GitspaceSvc
    RepoSvc --> ProtectionSvc
    RepoSvc --> ImporterSvc
    
    RepoSvc --> RepoStore
    PRSvc --> PullReqStore
    GitspaceSvc --> GitspaceConfigStore
    GitspaceSvc --> GitspaceInstanceStore
    
    RepoStore --> DB
    PullReqStore --> DB
    GitspaceConfigStore --> DB
    
    RepoSvc --> Git
    PRSvc --> Git
    GitspaceSvc --> Events
    
    RepoSvc --> Redis
    PRSvc --> Redis
    RegistryCtrl --> Blob
```

**Sources:** [cmd/gitness/wire_gen.go:186-243](), [app/api/controller/repo/controller.go:83-124](), [app/store/database.go:175-220]()

## System Initialization and Dependency Injection

Gitness uses Google Wire for compile-time dependency injection. The main entry point is `cmd/gitness/main.go`, which calls `initSystem()` to bootstrap the entire application. Wire generates the dependency graph in `wire_gen.go` at build time, ensuring all dependencies are resolved correctly.

### Main System Bootstrap Flow

```mermaid
graph TB
    main["main.go<br/>Entry Point"]
    load["LoadConfig()<br/>cli/operations/server"]
    init["initSystem(ctx, config)<br/>wire_gen.go:181"]
    system["cliserver.System"]
    
    main --> load
    load --> typesConfig["types.Config<br/>200+ env variables"]
    main --> init
    init --> system
    
    subgraph "Wire Dependency Injection"
        wireSet["wire.Build()<br/>158 provider sets"]
        providers["Providers from<br/>90+ packages"]
    end
    
    init --> wireSet
    wireSet --> providers
    
    subgraph "Initialization Order"
        infra["Infrastructure<br/>(DB, Redis, Git)"]
        stores["Data Stores<br/>(database package)"]
        services["Business Services<br/>(app/services)"]
        controllers["API Controllers<br/>(app/api/controller)"]
        router["HTTP Router<br/>(app/router)"]
        server["HTTP Server<br/>(app/server)"]
    end
    
    providers --> infra
    infra --> stores
    stores --> services
    services --> controllers
    controllers --> router
    router --> server
    
    system --> server
```

The `initSystem` function coordinates the creation of 100+ components in the correct dependency order, from low-level infrastructure to high-level HTTP handlers.

**Sources:** [cmd/gitness/wire_gen.go:181-1050](), [cmd/gitness/wire.go:15-322](), [cli/operations/server/config.go:60-104]()

### Wire Provider Sets and Component Wiring

The Wire framework generates `wire_gen.go` with over 1000 lines of initialization code, creating components in topologically sorted dependency order. Each component is instantiated exactly once (singleton pattern) and injected into its dependents.

```mermaid
graph TB
    subgraph "wire.Build() - cmd/gitness/wire.go"
        wireSet["158 WireSet providers"]
    end
    
    subgraph "Infrastructure Providers"
        db["database.ProvideDatabase<br/>wire_gen.go:183"]
        redis["ProvideRedis<br/>wire_gen.go:193-196"]
        gitAPI["git.ProvideService<br/>wire_gen.go:267-270"]
        blobStore["blob.ProvideStore<br/>wire_gen.go:329-332"]
        eventsSystem["events.ProvideSystem<br/>wire_gen.go:228-231"]
    end
    
    subgraph "Store Layer"
        repoStore["database.ProvideRepoStore<br/>wire_gen.go:208"]
        pullReqStore["database.ProvidePullReqStore<br/>wire_gen.go:249"]
        gitspaceStore["database.ProvideGitspaceConfigStore<br/>wire_gen.go:366"]
        pipelineStore["database.ProvidePipelineStore<br/>wire_gen.go:245"]
    end
    
    subgraph "Service Layer"
        pullreqSvc["pullreq.ProvideService<br/>wire_gen.go:471-474"]
        repoSvc["reposervice.WireSet"]
        gitspaceSvc["gitspace.ProvideGitspace<br/>wire_gen.go:437"]
    end
    
    subgraph "Controller Layer"
        pullreqCtrl["pullreq.ProvideController<br/>wire_gen.go:477"]
        repoCtrl["repo.ProvideController<br/>wire_gen.go:337"]
        gitspaceCtrl["gitspace.ProvideController<br/>wire_gen.go:521"]
    end
    
    wireSet --> db
    wireSet --> redis
    wireSet --> gitAPI
    wireSet --> blobStore
    wireSet --> eventsSystem
    
    db --> repoStore
    db --> pullReqStore
    db --> gitspaceStore
    db --> pipelineStore
    
    repoStore --> repoSvc
    pullReqStore --> pullreqSvc
    gitspaceStore --> gitspaceSvc
    
    pullreqSvc --> pullreqCtrl
    repoSvc --> repoCtrl
    gitspaceSvc --> gitspaceCtrl
```

**Sources:** [cmd/gitness/wire_gen.go:181-1050](), [cmd/gitness/wire.go:52-138](), [app/store/database/wire.go:31-96]()

## Frontend Architecture

The frontend is a React Single Page Application (SPA) built with Webpack Module Federation, enabling deployment as both a standalone application and as micro-frontends consumable by the Harness platform.

### Module Federation Architecture

```mermaid
graph TB
    subgraph "Module Federation Config"
        mfeConfig["moduleFederation.config.js<br/>name: 'codeRemote'"]
        remoteEntry["remoteEntry.js"]
    end
    
    subgraph "Exposed Components"
        app["./App"]
        repos["./Repositories<br/>pages/RepositoriesListing.tsx"]
        repo["./Repository<br/>pages/Repository.tsx"]
        prs["./PullRequests<br/>pages/PullRequests.tsx"]
        pr["./PullRequest<br/>pages/PullRequest/PullRequest.tsx"]
        gitspaces["./Gitspaces<br/>cdegitness/CDEHomePage.tsx"]
        pipelines["./Pipelines<br/>pages/Pipelines.tsx"]
    end
    
    subgraph "Shared Singletons"
        react["react: 17.0.2<br/>singleton: true"]
        reactRouter["react-router-dom: 5.2.1<br/>singleton: true"]
        blueprint["@blueprintjs/core<br/>singleton: true"]
        restful["restful-react<br/>singleton: true"]
    end
    
    subgraph "API Integration"
        codeApi["services/code<br/>OpenAPI generated"]
        cdeApi["services/cde<br/>OpenAPI generated"]
    end
    
    mfeConfig --> remoteEntry
    remoteEntry --> app
    remoteEntry --> repos
    remoteEntry --> repo
    remoteEntry --> prs
    remoteEntry --> pr
    remoteEntry --> gitspaces
    
    app --> react
    app --> reactRouter
    app --> blueprint
    app --> restful
    
    repos --> codeApi
    pr --> codeApi
    gitspaces --> cdeApi
```

**Module Federation Details:**
- **Remote Entry**: The UI is served via `web.Handler`, which reads `remoteEntry.js` and manages CDN settings [web/dist.go:47-116]().
- **Exposed Modules**: Page-level components accessible via dynamic imports.
- **API Layer**: Auto-generated from OpenAPI specs using `restful-react` for type-safe API calls. The backend serves these routes under `/v1` [app/router/api.go:155-165]().

**Sources:** [web/dist.go:47-116](), [app/router/api.go:104-135]()

## Backend Architecture

The backend follows a layered architecture: HTTP Handlers -> Controllers -> Services -> Stores.

### Controller-Service-Store Pattern

```mermaid
graph TB
    subgraph "HTTP Layer"
        router["router.NewAPIHandler<br/>app/router/api.go"]
        middleware["authn.Authenticator<br/>authz.Authorizer"]
    end
    
    subgraph "Controllers - app/api/controller"
        repoCtrl["repo.Controller<br/>NewController()"]
        prCtrl["pullreq.Controller<br/>NewController()"]
        gitspaceCtrl["gitspace.Controller"]
    end
    
    subgraph "Services - app/services"
        repoSvc["repo.Service"]
        pullreqSvc["pullreq.Service"]
        protectionSvc["protection.Manager"]
    end
    
    subgraph "Stores - app/store/database"
        repoStore["database.RepoStore"]
        pullReqStore["database.PullReqStore"]
    end
    
    subgraph "Infrastructure"
        db["database.Database"]
        git["git.Interface<br/>git/interface.go"]
    end
    
    router --> middleware
    middleware --> repoCtrl
    middleware --> prCtrl
    
    repoCtrl --> repoSvc
    prCtrl --> pullreqSvc
    
    repoSvc --> protectionSvc
    repoSvc --> repoStore
    pullreqSvc --> pullReqStore
    
    repoStore --> db
    pullReqStore --> db
    repoSvc --> git
    pullreqSvc --> git
```

**Key Architectural Patterns:**
- **Controller Layer**: Handles request validation, authorization checks, and maps internal types to API responses. For example, `repo.Controller` coordinates repository operations, access control, and auditing [app/api/controller/repo/controller.go:83-133]().
- **Service Layer**: Implements cross-domain business logic. Services are often injected into controllers to handle complex operations like branch protection or repository imports [app/api/controller/repo/controller.go:103-110]().
- **Store Layer**: Abstractions over SQL database operations. The `store.RepoStore` and `store.PullReqStore` interfaces define the persistence layer [app/store/database.go:29-220]().
- **Git Abstraction**: The `git.Interface` abstracts the underlying Git engine, allowing business logic to perform operations like `CommitFiles` [git/operations.go:96-158]() and `Merge` [git/merge.go:143-203]() through a unified API.

**Sources:** [app/api/controller/repo/controller.go:83-133](), [app/store/database.go:29-220](), [git/operations.go:96-158](), [git/merge.go:143-203]()

## Data Layer and Infrastructure

### Configuration Management

Configuration is loaded via environment variables prefixed with `GITNESS_`. The `types.Config` struct defines the system parameters.

| Category | Key Configuration Options | Environment Variables |
|----------|---------------------------|----------------------|
| **HTTP Server** | `HTTP.Port`, `HTTP.Host` | `GITNESS_HTTP_PORT`, `GITNESS_HTTP_HOST` |
| **Git Engine** | `Git.Root`, `Git.DefaultBranch` | `GITNESS_GIT_ROOT`, `GITNESS_GIT_DEFAULTBRANCH` |
| **URLs** | `URL.Base`, `URL.API`, `URL.Git` | `GITNESS_URL_BASE`, `GITNESS_URL_API` |
| **Security** | `Encrypter.Secret` | `GITNESS_ENCRYPTER_SECRET` |

**URL Backfilling**: The system automatically calculates internal and external URLs if not provided. For instance, `URL.API` defaults to `URL.Base + "/api"` [cli/operations/server/config.go:187-189]().

**Sources:** [types/config.go:30-133](), [cli/operations/server/config.go:107-201]()

### Data Access and Caching

The system uses a repository pattern for data access, with interfaces defined in `app/store`.

- **PrincipalStore**: Manages Users, Service Accounts, and Groups [app/store/database.go:30-140]().
- **RepoStore**: Manages repository metadata and hierarchy [app/store/database.go:175-220]().
- **SpacePathStore**: Manages hierarchical paths for spaces and sub-spaces [app/store/database.go:157-172]().

**Caching Layer**: Gitness employs multiple caching strategies:
- **Last Commit Cache**: Configurable via `GITNESS_GIT_LAST_COMMIT_CACHE_MODE` (in-memory or redis) [types/config.go:112-120]().
- **Space Path Cache**: Used by `ProvideSpaceStore` to accelerate resolution of hierarchical paths to space IDs [app/store/database/wire.go:165-171]().

**Sources:** [app/store/database.go:28-220](), [types/config.go:112-120](), [app/store/database/wire.go:31-96]()

---

# Page: Dependency Injection with Wire

# 1.2 Dependency Injection with Wire

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [Makefile](Makefile)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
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
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



The backend uses [Google Wire](https://github.com/google/wire) for compile-time dependency injection. Wire analyzes provider functions and generates a single `initSystem()` function that constructs all application components in correct dependency order. This eliminates reflection-based DI overhead and provides compile-time safety for dependency resolution.

The system consists of approximately 600+ components including stores, services, controllers, and infrastructure objects, all wired together through Wire's code generation mechanism.

## Wire Code Generation Flow

Wire uses a two-file pattern: a definition file ([cmd/gitness/wire.go]()) and a generated file ([cmd/gitness/wire_gen.go]()). The `wire` command reads the definition and generates constructor code.

**Wire Definition File Structure**

```mermaid
graph TB
    subgraph "cmd/gitness/wire.go"
        BuildTag["//go:build wireinject"]
        InitFunc["initSystem(ctx, config)"]
        WireBuild["wire.Build(...)"]
        WireSets["60+ wire.NewSet imports"]
    end
    
    subgraph "Wire Command"
        WireCmd["go run github.com/google/wire/cmd/wire"]
    end
    
    subgraph "cmd/gitness/wire_gen.go"
        GenBuildTag["//go:build !wireinject"]
        GenInitFunc["initSystem(ctx, config)"]
        ProviderCalls["~1000 lines of<br/>provider function calls"]
        ErrorHandling["if err != nil return nil, err"]
    end
    
    BuildTag --> InitFunc
    InitFunc --> WireBuild
    WireSets --> WireBuild
    
    WireBuild --> WireCmd
    WireCmd --> GenInitFunc
    GenInitFunc --> ProviderCalls
    ProviderCalls --> ErrorHandling
```

The `//go:build wireinject` tag ensures the definition file is only compiled during wire generation, while `//go:build !wireinject` ensures the generated file is used in normal builds.

**Sources:** [cmd/gitness/wire.go:15-16](), [cmd/gitness/wire_gen.go:4-5]()

## initSystem Function Definition

The `initSystem` function in [cmd/gitness/wire.go:160-328]() uses `wire.Build()` to declare all providers and wire sets:

```go
func initSystem(ctx context.Context, config *types.Config) (*cliserver.System, error) {
    wire.Build(
        cliserver.NewSystem,
        bootstrap.WireSet,
        database.WireSet,
        blob.WireSet,
        // ... 60+ wire sets ...
    )
    return &cliserver.System{}, nil
}
```

Wire analyzes these declarations and generates code that:
1. Calls providers in dependency order.
2. Passes outputs to dependent providers.
3. Propagates errors up the call stack.
4. Returns the fully-constructed `*cliserver.System`.

**Sources:** [cmd/gitness/wire.go:160-328]()

## System Initialization Flow

The `initSystem` function orchestrates the construction of the entire application dependency graph. Wire analyzes the provider functions and wire sets to determine the correct construction order.

```mermaid
graph TD
    Context["context.Context"]
    ConfigStruct["*types.Config"]
    
    subgraph "Core Infrastructure"
        DB["database.Database"]
        Redis["universalClient (Redis)"]
        PubSub["pubsub.PubSub"]
        Events["events.System"]
    end
    
    subgraph "Configuration Providers"
        DBConfig["ProvideDatabaseConfig()"]
        RedisConfig["ProvideRedis()"]
        PubSubConfig["ProvidePubsubConfig()"]
        EventsConfig["ProvideEventsConfig()"]
    end
    
    subgraph "Caching Layer"
        SpaceCache["cache.SpacePathCache"]
        RepoCache["cache.RepoIDCache"]
        PermCache["authz.PermissionCache"]
    end
    
    subgraph "Business Services"
        AuthZ["authz.Authorizer"]
        GitSvc["git.Service"]
        UserSvc["user.Controller"]
        RepoSvc["repo.Controller"]
    end
    
    subgraph "Final System"
        System["cliserver.System"]
    end
    
    Context --> System
    ConfigStruct --> DBConfig
    ConfigStruct --> RedisConfig
    ConfigStruct --> PubSubConfig
    ConfigStruct --> EventsConfig
    
    DBConfig --> DB
    RedisConfig --> Redis
    PubSubConfig --> PubSub
    EventsConfig --> Events
    
    DB --> SpaceCache
    Redis --> PubSub
    PubSub --> SpaceCache
    
    SpaceCache --> RepoCache
    RepoCache --> PermCache
    PermCache --> AuthZ
    
    DB --> GitSvc
    AuthZ --> UserSvc
    GitSvc --> RepoSvc
    
    UserSvc --> System
    RepoSvc --> System
```

**Sources:** [cmd/gitness/wire_gen.go:166-617](), [cli/operations/server/config.go:64-108]()

## Configuration Management

Configuration is loaded from environment variables into `types.Config` ([types/config.go:30-155]()), then backfilled with default values or derived paths in [cli/operations/server/config.go]().

**Configuration Loading Flow**

```mermaid
graph LR
    EnvVars["Environment Variables<br/>GITNESS_*"]
    LoadConfig["LoadConfig()<br/>envconfig.Process()"]
    Backfill["backfillURLs()<br/>getSanitizedMachineName()"]
    TypesConfig["types.Config struct"]
    
    Providers["Provider Functions"]
    
    DBConfig["database.Config"]
    GitConfig["gittypes.Config"]
    EventsConfig["events.Config"]
    WebhookConfig["webhook.Config"]
    
    EnvVars --> LoadConfig
    LoadConfig --> Backfill
    Backfill --> TypesConfig
    TypesConfig --> Providers
    
    Providers --> DBConfig
    Providers --> GitConfig
    Providers --> EventsConfig
    Providers --> WebhookConfig
```

**Key Configuration Backfilling**
The `backfillURLs` function ensures that if specific external URLs (API, Git, UI) aren't provided, they are derived from a single `GITNESS_URL_BASE` [cli/operations/server/config.go:111-205]().

**Sources:** [cli/operations/server/config.go:64-205](), [types/config.go:30-155]()

## WireSet Pattern

A `wire.NewSet` groups related provider functions. Each package defines its own `WireSet` (e.g., `database.WireSet`, `services.WireSet`).

**WireSet Declaration Pattern**

```go
// Example pattern for controller wiring
var WireSet = wire.NewSet(
    ProvideController,  // Provider function
)

func ProvideController(
    config *types.Config,
    tx dbtx.Transactor,
    authorizer authz.Authorizer,
    // ... dependencies
) *Controller {
    return NewController(config, tx, authorizer, ...)
}
```

**WireSets in initSystem**

```mermaid
graph TB
    subgraph "Data Access Layer"
        databaseWireSet["database.WireSet"]
        dbtxWireSet["dbtx.WireSet"]
        refcacheWireSet["refcache.WireSet"]
    end
    
    subgraph "Infrastructure Services"
        gitWireSet["git.WireSet"]
        blobWireSet["blob.WireSet"]
        eventsWireSet["events.WireSet"]
        lockWireSet["lock.WireSet"]
    end
    
    subgraph "Core Business Services"
        servicesWireSet["services.WireSet"]
        importerWireSet["importer.WireSet"]
        protectionWireSet["protection.WireSet"]
    end
    
    subgraph "API Controllers"
        repoWireSet["repo.WireSet"]
        spaceWireSet["space.WireSet"]
        pullreqWireSet["pullreq.WireSet"]
        gitspaceCtrlWireSet["gitspaceCtrl.WireSet"]
    end
    
    databaseWireSet --> servicesWireSet
    dbtxWireSet --> repoWireSet
    refcacheWireSet --> repoWireSet
    
    gitWireSet --> servicesWireSet
    eventsWireSet --> repoWireSet
    
    servicesWireSet --> repoWireSet
    protectionWireSet --> repoWireSet
    importerWireSet --> repoWireSet
    
    repoWireSet --> routerSystem["router.WireSet"]
```

The `wire.Build()` call in [cmd/gitness/wire.go:161-326]() lists all wire sets. Wire analyzes provider signatures across all sets to determine construction order.

**Sources:** [cmd/gitness/wire.go:161-326](), [app/api/controller/repo/controller.go:135-184](), [app/services/wire.go:1-20]()

## Generated Code Structure

The generated [cmd/gitness/wire_gen.go]() file contains explicit provider calls in dependency order. Wire ensures each dependency is constructed before being passed to dependent components.

**Dependency Construction Order Example**

```mermaid
graph TD
    config["*types.Config<br/>(input parameter)"]
    
    db["database.ProvideDatabase(ctx, config)"]
    
    transactor["dbtx.ProvideTransactor(db)"]
    
    repoStore["database.ProvideRepoStore(db)"]
    spaceStore["database.ProvideSpaceStore(db)"]
    
    authorizer["authz.ProvideAuthorizer(...)"]
    
    repoCtrl["repo.NewController(<br/>config, transactor,<br/>authorizer, repoStore, ...)"]
    
    config --> db
    db --> transactor
    db --> repoStore
    db --> spaceStore
    
    spaceStore --> authorizer
    repoStore --> authorizer
    
    transactor --> repoCtrl
    authorizer --> repoCtrl
    repoStore --> repoCtrl
```

Each provider function is called once. If multiple components need the same dependency, Wire reuses the result:

```go
// From wire_gen.go
db, err := database.ProvideDatabase(ctx, config)
if err != nil {
    return nil, err
}
// db is reused by multiple dependent providers
repoStore := database.ProvideRepoStore(db)
spaceStore := database.ProvideSpaceStore(db)
pullReqStore := database.ProvidePullReqStore(db)
```

**Sources:** [cmd/gitness/wire_gen.go:1-1000]()

## Controller Construction Example

Controllers are high-level components with many dependencies. The `repo.Controller` ([app/api/controller/repo/controller.go:83-133]()) demonstrates typical dependency patterns:

**repo.Controller Dependencies**

| Dependency | Code Entity | Role |
|------------|-------------|------|
| Transactor | `dbtx.Transactor` | Manages DB transactions [app/api/controller/repo/controller.go:86]() |
| RepoStore | `store.RepoStore` | Database access for repositories [app/api/controller/repo/controller.go:89]() |
| Git Interface | `git.Interface` | Abstraction for Git operations [app/api/controller/repo/controller.go:104]() |
| Authorizer | `authz.Authorizer` | RBAC and permission checks [app/api/controller/repo/controller.go:88]() |
| Importer | `importer.JobRepository` | Background repository import logic [app/api/controller/repo/controller.go:107]() |

**Sources:** [app/api/controller/repo/controller.go:83-133](), [cmd/gitness/wire_gen.go:1-1000]()

## Key Dependency Injection Patterns

### Transactor Pattern
The `dbtx.Transactor` is injected into controllers like `repo.Controller` to allow wrapping multiple store operations in a single transaction, ensuring data integrity during complex operations like repository creation.

### Finder and Cache Pattern
`refcache.RepoFinder` and `refcache.SpaceFinder` are injected to resolve identifiers to IDs with path-based caching, reducing database load for frequent lookups [app/api/controller/repo/controller.go:105-106]().

### Service Abstraction
Interfaces like `git.Interface` are injected rather than concrete implementations, allowing for easier testing and isolation of the Git engine [app/api/controller/repo/controller.go:104]().

**Sources:** [app/api/controller/repo/controller.go:83-133](), [cmd/gitness/wire_gen.go:1-500]()

---

# Page: Frontend Architecture and Module Federation

# Frontend Architecture and Module Federation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/config/moduleFederation.config.js](web/config/moduleFederation.config.js)
- [web/config/webpack.common.js](web/config/webpack.common.js)
- [web/config/webpack.dev.js](web/config/webpack.dev.js)
- [web/config/webpack.prod.js](web/config/webpack.prod.js)
- [web/cypress/utils/generateRequestObject.ts](web/cypress/utils/generateRequestObject.ts)
- [web/package.json](web/package.json)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/AppContext.tsx](web/src/AppContext.tsx)
- [web/src/AppProps.ts](web/src/AppProps.ts)
- [web/src/AppUtils.ts](web/src/AppUtils.ts)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/src/bootstrap.tsx](web/src/bootstrap.tsx)
- [web/src/global.d.ts](web/src/global.d.ts)
- [web/src/hooks/useFeatureFlag.ts](web/src/hooks/useFeatureFlag.ts)
- [web/src/hooks/useSpaceSSE.tsx](web/src/hooks/useSpaceSSE.tsx)
- [web/src/index.html](web/src/index.html)
- [web/src/index_public.html](web/src/index_public.html)
- [web/src/layouts/layout.module.scss](web/src/layouts/layout.module.scss)
- [web/src/layouts/layout.module.scss.d.ts](web/src/layouts/layout.module.scss.d.ts)
- [web/src/layouts/layout.tsx](web/src/layouts/layout.tsx)
- [web/src/pages/RepositoryCommit/RepositoryCommit.module.scss.d.ts](web/src/pages/RepositoryCommit/RepositoryCommit.module.scss.d.ts)
- [web/src/pages/RepositoryCommits/RepositoryCommits.module.scss](web/src/pages/RepositoryCommits/RepositoryCommits.module.scss)
- [web/src/pages/RepositoryCommits/RepositoryCommits.module.scss.d.ts](web/src/pages/RepositoryCommits/RepositoryCommits.module.scss.d.ts)
- [web/src/services/config.ts](web/src/services/config.ts)
- [web/src/utils/FileUtils.ts](web/src/utils/FileUtils.ts)
- [web/src/utils/SessionToken.ts](web/src/utils/SessionToken.ts)
- [web/src/utils/types.ts](web/src/utils/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



## Purpose and Scope

This document describes the frontend architecture of the Harness Gitness platform, focusing on the main React application, the Micro Frontend (MFE) patterns used for the Artifact Registry (AR), and the underlying build infrastructure. The architecture is designed to support both standalone operation and integration into the broader Harness platform using Webpack Module Federation.

**Sources**: [web/package.json:1-43](), [web/src/App.tsx:41-55]()

---

## Application Bootstrap and Entry Point

The Gitness frontend is a React 17 application. The bootstrap process initializes global managers and provides essential contexts to the component tree.

### Bootstrap Sequence

1.  **Entry Point**: The application starts at `web/src/bootstrap.tsx` (or `web/src/public-path.ts` for Module Federation entry).
2.  **Global Styles**: Blueprint.js and Harness UI styles are loaded. `FocusStyleManager.onlyShowFocusOnTabs()` is invoked to manage accessibility outlines [web/src/App.tsx:39-39]().
3.  **Language Loading**: The `languageLoader` fetches the required locale records (e.g., `stringsRecordsEN`) [web/src/App.tsx:60-68]().
4.  **Context Initialization**: The `App` component wraps the tree in several providers:
    *   `StringsContextProvider`: Provides internationalization support [web/src/App.tsx:74-74]().
    *   `RestfulProvider`: Configures the base API URL and global 401 (unauthorized) handling [web/src/App.tsx:76-84]().
    *   `AppContextProvider`: Holds core application state like `standalone` mode, `routingId`, and `currentUser` [web/src/App.tsx:85-101]().
    *   `IconoirProvider` & `ModalProvider`: Provide icon styling and global modal management [web/src/App.tsx:102-109]().

### Main App Configuration

| Property | Description | Source |
| :--- | :--- | :--- |
| `standalone` | Boolean flag indicating if the app is running without the Harness platform wrapper. | [web/src/AppProps.ts:42-42]() |
| `routingId` | Derived from the `space` path, used for API routing in multi-tenant environments. | [web/src/App.tsx:57-57]() |
| `isCurrentSessionPublic` | Determines if the UI should show public-access views based on `window.publicAccessOnGitness`. | [web/src/App.tsx:53-53]() |

**Sources**: [web/src/App.tsx:41-118](), [web/src/AppProps.ts:40-106]()

---

## Micro Frontend (MFE) Architecture

Gitness uses Webpack Module Federation to enable a pluggable architecture. The **Artifact Registry (AR)** is a primary example of this MFE pattern.

### Module Federation Configuration

The configuration in `web/config/moduleFederation.config.js` defines how the application "exposes" its parts to a host (like the Harness Manager) and how it shares dependencies to avoid duplicate loading.

*   **Exposed Modules**: Core pages like `Repositories`, `PullRequests`, and the `HAREnterpriseApp` are exposed as remote modules [web/config/moduleFederation.config.js:39-61]().
*   **Shared Dependencies**: Critical libraries like `react`, `react-dom`, and `@blueprintjs/core` are marked as singletons with exact version requirements to ensure runtime compatibility [web/config/moduleFederation.config.js:23-31](), [web/config/moduleFederation.config.js:62-69]().

### Artifact Registry MFE Integration

The Artifact Registry operates within the main app but maintains a strict contract via `MFEAppProps`. This allows it to be developed in `web/src/ar/` with its own specialized logic while consuming parent services.

#### MFE Data Flow and Contract
```mermaid
graph TD
    subgraph "Host Application (Gitness/Harness)"
        App["App.tsx"]
        ParentCtx["ParentContextObj"]
        SharedHooks["Hooks (usePermission, etc)"]
    end

    subgraph "Artifact Registry MFE Contract (MFEAppProps)"
        MFEProps["MFEAppProps"]
        Scope["Scope (accountId, space, etc)"]
        CustomHooks["CustomHooks (useQueryParams, etc)"]
        CustomUtils["CustomUtils (generateToken, etc)"]
    end

    subgraph "AR Implementation (src/ar/)"
        ARApp["EnterpriseApp.tsx"]
        RepoFact["RepositoryFactory"]
        VerFact["VersionFactory"]
    end

    App -->|Injects| MFEProps
    ParentCtx --> MFEProps
    SharedHooks --> MFEProps
    MFEProps --> ARApp
    ARApp --> RepoFact
    ARApp --> VerFact
```
**Sources**: [web/src/ar/MFEAppTypes.ts:45-153](), [web/config/moduleFederation.config.js:59-60]()

---

## Build System and Webpack Configuration

The build system is divided into common, development, and production configurations.

### Webpack Pipeline

1.  **Common Configuration (`webpack.common.js`)**:
    *   **Loaders**: Handles TypeScript (`ts-loader`), SCSS (with CSS Modules support), and assets like SVGs (using `@svgr/webpack`) [web/config/webpack.common.js:62-146]().
    *   **Plugins**: Includes `MonacoWebpackPlugin` for the code editor and custom plugins like `GenerateArStringTypesPlugin` for type-safe i18n [web/config/webpack.common.js:218-230]().
2.  **MFE Specific Builds**:
    *   Artifact Registry and CDE have dedicated build scripts that target their specific sub-directories and configurations [web/package.json:26-31]().
3.  **Chunk Loading**: Uses `RetryChunkLoadPlugin` to automatically retry loading failed JS chunks (e.g., due to network blips during navigation) [web/config/webpack.common.js:226-228]().

### Package Type & Version Factories

The AR MFE utilizes a factory pattern to handle the diversity of package types (Docker, Maven, Helm, etc.).

*   **RepositoryFactory**: Determines the UI and configuration requirements for different registry types [web/src/ar/pages/repository-details/RepositoryFactory.tsx]().
*   **VersionFactory**: Manages how specific versions of artifacts are displayed based on their package format [web/src/ar/pages/version-details/VersionFactory.tsx]().
*   **Dynamic Types**: `useGetRepositoryTypes` and `useGetUpstreamRepositoryPackageTypes` hooks dynamically filter available types based on active Feature Flags [web/src/ar/hooks/useGetRepositoryTypes.ts:38-53](), [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts:39-54]().

#### Artifact Registry Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        RPT["RepositoryPackageType (Enum)"]
        UPPT["UpstreamProxyPackageType (Enum)"]
        URPL["UpstreamProxyPackageTypeList (Array)"]
        RT["RepositoryTypes (Array)"]
    end

    subgraph "Natural Language / UI Space"
        Docker["Docker Registry"]
        Maven["Maven Registry"]
        Helm["Helm Chart Repository"]
        Generic["Generic Artifacts"]
    end

    RPT -- "defines" --> Docker
    RPT -- "defines" --> Maven
    RT -- "provides labels for" --> Docker
    UPPT -- "defines proxy for" --> Helm
    URPL -- "lists" --> Generic
```
**Sources**: [web/src/ar/hooks/useGetRepositoryTypes.ts:55-166](), [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts:56-166]()

---

## Internationalization and Shared Libraries

### Type-Safe Strings (i18n)

Gitness implements a custom string management system where YAML files are converted into TypeScript interfaces.

*   **Source**: `web/src/ar/strings/strings.en.yaml` contains key-value pairs for UI text [web/src/ar/strings/strings.en.yaml:1-50]().
*   **Generation**: The `GenerateArStringTypesPlugin` processes these YAML files into `web/src/ar/strings/types.ts` [web/src/ar/strings/types.ts:12-40]().
*   **Usage**: Components use these generated types to ensure that only valid string keys are requested from the `useStrings` hook.

### Shared UI Components

The frontend relies heavily on `@harnessio/uicore` and `@blueprintjs/core` for consistent UI.

*   **Code Editor**: Monaco Editor is integrated for YAML pipelines and file browsing [web/package.json:87-89]().
*   **Diff Rendering**: `diff2html` is used to render Git diffs within the PR and Commit views [web/package.json:71]().
*   **File Viewing**: `useFileContentViewerDecision` determines how to render a file (as text, image, PDF, etc.) based on its extension and size [web/src/utils/FileUtils.ts:50-98]().

| File Category | Detection Logic | Source |
| :--- | :--- | :--- |
| `TEXT` | Checks `TextExtensions` or if it's a symlink/submodule. | [web/src/utils/FileUtils.ts:69-77]() |
| `IMAGE` | Matches against `ImageExtensions`. | [web/src/utils/FileUtils.ts:66-66]() |
| `PDF` | Matches `.pdf` extension. | [web/src/utils/FileUtils.ts:64-64]() |

**Sources**: [web/package.json:45-114](), [web/src/utils/FileUtils.ts:136-147](), [web/src/ar/strings/types.ts:12-100]()

---

# Page: API Layer and Service Architecture

# API Layer and Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/merge_queue_get.go](app/api/controller/pullreq/merge_queue_get.go)
- [app/api/controller/pullreq/merge_queue_remove.go](app/api/controller/pullreq/merge_queue_remove.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/merge_queue_clear.go](app/api/controller/repo/merge_queue_clear.go)
- [app/api/controller/repo/merge_queue_list.go](app/api/controller/repo/merge_queue_list.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/handler/pullreq/merge_queue_enable.go](app/api/handler/pullreq/merge_queue_enable.go)
- [app/api/handler/repo/merge_queue_clear.go](app/api/handler/repo/merge_queue_clear.go)
- [app/api/handler/repo/merge_queue_list.go](app/api/handler/repo/merge_queue_list.go)
- [app/api/openapi/repo.go](app/api/openapi/repo.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/mergequeue/handlers_checks.go](app/services/mergequeue/handlers_checks.go)
- [app/services/mergequeue/handlers_updated.go](app/services/mergequeue/handlers_updated.go)
- [app/services/mergequeue/job_overdue_checks.go](app/services/mergequeue/job_overdue_checks.go)
- [app/services/mergequeue/mq_entry_info.go](app/services/mergequeue/mq_entry_info.go)
- [app/services/mergequeue/mq_get.go](app/services/mergequeue/mq_get.go)
- [app/services/mergequeue/mq_process.go](app/services/mergequeue/mq_process.go)
- [app/services/mergequeue/pull_request_enqueue.go](app/services/mergequeue/pull_request_enqueue.go)
- [app/services/mergequeue/pull_request_remove.go](app/services/mergequeue/pull_request_remove.go)
- [app/services/mergequeue/wire.go](app/services/mergequeue/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/rule.go](app/store/database/rule.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/merge_queue.go](types/enum/merge_queue.go)
- [types/merge_queue.go](types/merge_queue.go)
- [web/src/components/Changes/Changes.module.scss](web/src/components/Changes/Changes.module.scss)
- [web/src/components/Changes/Changes.module.scss.d.ts](web/src/components/Changes/Changes.module.scss.d.ts)
- [web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx](web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx)
- [web/src/framework/strings/stringTypes.ts](web/src/framework/strings/stringTypes.ts)
- [web/src/i18n/strings.en.yaml](web/src/i18n/strings.en.yaml)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx)
- [web/src/pages/PullRequest/Conversation/SystemComment.tsx](web/src/pages/PullRequest/Conversation/SystemComment.tsx)
- [web/src/pages/PullRequest/PullRequestUtils.tsx](web/src/pages/PullRequest/PullRequestUtils.tsx)
- [web/src/services/code/index.tsx](web/src/services/code/index.tsx)
- [web/src/services/code/swagger.yaml](web/src/services/code/swagger.yaml)
- [web/src/utils/GitUtils.ts](web/src/utils/GitUtils.ts)
- [web/src/utils/Utils.ts](web/src/utils/Utils.ts)

</details>



## Purpose and Scope

This document describes the API layer architecture and service patterns used in the Harness Gitness backend. It covers the HTTP routing structure, controller design patterns, request/response handling, input validation, and the separation between API controllers and business services. 

The architecture bridges the gap between raw HTTP requests and domain-specific business logic, utilizing a layered approach: Router -> Handler -> Controller -> Service -> Store.

---

## API Router Architecture

The Harness Gitness backend uses the **Chi router** for HTTP request routing. The main API handler is constructed in `NewAPIHandler` and exposes a versioned REST API under the `/v1` path prefix.

### Router Initialization and Middleware Stack

The API router applies a standard middleware stack to all requests to handle cross-cutting concerns like logging, recovery, and authentication.

| Middleware | Purpose | Implementation |
|------------|---------|----------------|
| `nocache.NoCache` | Prevents caching of API responses | [app/router/api.go:140-140]() |
| `middleware.Recoverer` | Recovers from panics and returns 500 | [app/router/api.go:141-141]() |
| `logging.URLHandler` | Logs request URLs | [app/router/api.go:144-144]() |
| `hlog.MethodHandler` | Logs HTTP methods | [app/router/api.go:145-145]() |
| `logging.HLogRequestIDHandler` | Adds unique request IDs to headers | [app/router/api.go:146-146]() |
| `logging.HLogAccessLogHandler` | Standard access logging | [app/router/api.go:147-147]() |
| `address.Handler` | IP address and host handling | [app/router/api.go:148-148]() |
| `corsHandler` | Configures Cross-Origin Resource Sharing | [app/router/api.go:151-151]() |
| `audit.Middleware` | Captures audit trails for operations | [app/router/api.go:153-153]() |
| `middlewareauthn.Attempt` | Performs authentication using the provided authenticator | [app/router/api.go:162-162]() |

**API Router Structure**

```mermaid
graph TB
    HTTP["HTTP Request"]
    Router["chi.Router<br/>/v1"]
    
    subgraph "Middleware Stack"
        NoCache["nocache.NoCache"]
        Recoverer["middleware.Recoverer"]
        Logging["Logging Middlewares"]
        CORS["CORS Handler"]
        Audit["audit.Middleware"]
        Auth["middlewareauthn.Attempt"]
    end
    
    subgraph "Route Groups"
        Account["Account Routes<br/>setupAccountWithAuth"]
        Spaces["Space Routes<br/>setupSpaces"]
        Repos["Repo Routes<br/>setupRepos"]
        Pipelines["Pipeline Routes<br/>setupPipelines"]
        Gitspaces["Gitspace Routes<br/>setupGitspaces"]
        Internal["Internal Routes<br/>setupInternal"]
    end
    
    subgraph "Controllers"
        SpaceCtrl["space.Controller"]
        RepoCtrl["repo.Controller"]
        PullReqCtrl["pullreq.Controller"]
        GitspaceCtrl["gitspace.Controller"]
        PipelineCtrl["pipeline.Controller"]
    end
    
    HTTP --> Router
    Router --> NoCache
    NoCache --> Recoverer
    Recoverer --> Logging
    Logging --> CORS
    CORS --> Audit
    Audit --> Auth
    
    Auth --> Account
    Auth --> Spaces
    Auth --> Repos
    Auth --> Pipelines
    Auth --> Gitspaces
    Auth --> Internal
    
    Spaces --> SpaceCtrl
    Repos --> RepoCtrl
    Repos --> PullReqCtrl
    Gitspaces --> GitspaceCtrl
    Pipelines --> PipelineCtrl
```

**Sources:** [app/router/api.go:103-173]()

### Path Parameter Handling

Gitness supports complex path parameters (e.g., nested space paths like `space1/subspace2/repo3`). To handle this, the system uses a terminated path encoder. Certain API prefixes require resolving these terminated paths to distinguish between resource identifiers and sub-resource paths.

```go
var terminatedPathPrefixesAPI = []string{
    "/v1/spaces/", 
    "/v1/repos/",
    "/v1/secrets/", 
    "/v1/connectors", 
    "/v1/templates/step", 
    "/v1/templates/stage", 
    "/v1/gitspaces", 
    "/v1/infraproviders",
    "/v1/migrate/repos", 
    "/v1/pipelines"
}
```

The router is wrapped with `encode.TerminatedPathBefore` to ensure these paths are correctly decoded before the Chi router attempts matching.

**Sources:** [app/router/api.go:97-101]()

---

## Controller Pattern

Controllers are the primary entry point for business logic. They are decoupled from HTTP-specific logic (which resides in Handlers) and focus on orchestrating domain services.

### Controller Structure and Dependency Injection

Controllers are initialized via **Wire** in `wire_gen.go`. They hold references to necessary stores and services.

| Controller | Role | Source |
|------------|------|--------|
| `repo.Controller` | Manages repository lifecycle and Git operations | [app/api/controller/repo/controller.go]() |
| `pullreq.Controller` | Orchestrates PR creation, updates, and merging | [app/api/controller/pullreq/controller.go]() |
| `space.Controller` | Manages space hierarchy and membership | [app/api/controller/space/controller.go]() |
| `gitspace.Controller` | Manages CDE (Gitspace) environments | [app/api/controller/gitspace/controller.go]() |

**Controller Method Pattern**

A typical controller method follows this sequence:
1. **Sanitize Input**: Call `in.Sanitize()` on the request struct.
2. **Authorization**: Call a helper like `getRepoCheckAccess` to verify the session has the required permission (e.g., `enum.PermissionRepoPush`).
3. **Domain Logic**: Interact with `git.Interface`, `Store` interfaces, or specialized services.
4. **Audit/Events**: Report events via `audit.Service`.

**Sources:** [cmd/gitness/wire_gen.go:12-40](), [cmd/gitness/wire.go:23-50]()

---

## Frontend-Backend Communication

The frontend interacts with the backend using RESTful endpoints defined in the OpenAPI specification.

### Generated Service Hooks

The frontend does not manually construct fetch calls. Instead, it uses `restful-react` hooks generated from the OpenAPI spec (`web/src/services/code/swagger.yaml`).

**Frontend Code Entity Mapping**

```mermaid
graph LR
    subgraph "Frontend Space (web/src)"
        Hook["useMutate / useGet<br/>(restful-react)"]
        ServiceIndex["services/code/index.tsx<br/>(Generated Types)"]
        ActionsBox["PullRequestActionsBox.tsx"]
    end

    subgraph "API Layer (app/api)"
        Handler["handlerpullreq.HandleMerge"]
        Ctrl["pullreq.Controller.Merge"]
    end

    ActionsBox --> Hook
    Hook --> ServiceIndex
    ServiceIndex -.->|HTTP POST| Handler
    Handler --> Ctrl
```

In `PullRequestActionsBox.tsx`, the PR merge operation is invoked using a generated mutate hook:
```typescript
const { mutate: mergePR, loading } = useMutate({
    verb: 'POST',
    path: `/api/v1/repos/${repoMetadata.path}/+/pullreq/${pullReqMetadata.number}/merge`
})
```

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:128-131](), [web/src/services/code/index.tsx:1-10](), [web/src/services/code/swagger.yaml:1-9]()

---

## Request Flow: Pull Request Merge Example

This diagram bridges the "Natural Language Space" of a user clicking "Merge" to the "Code Entity Space" of the backend.

```mermaid
sequenceDiagram
    participant UI as PullRequestActionsBox.tsx
    participant Handler as handlerpullreq.HandleMerge
    participant Ctrl as pullreq.Controller
    participant Git as git.Interface
    participant Store as PullReqStore

    UI->>Handler: POST /v1/repos/.../pullreq/1/merge
    Handler->>Ctrl: Merge(ctx, session, repoRef, pullreqNum, in)
    
    Note over Ctrl: Auth Check via getRepoCheckAccess()
    
    Ctrl->>Git: Merge(ctx, params)
    Git-->>Ctrl: merge_sha
    
    Ctrl->>Store: Update(ctx, pr)
    Note over Store: Update state to MERGED
    
    Ctrl-->>Handler: types.MergeResponse
    Handler-->>UI: 200 OK (JSON)
```

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:128-131](), [app/router/api.go:60-60]()

---

## Summary of Key Entities

| Entity | Path | Purpose |
|--------|------|---------|
| `NewAPIHandler` | `app/router/api.go` | Main router entry point. |
| `Config` | `types/config.go` | System configuration including URL bases for API/UI. |
| `wire_gen.go` | `cmd/gitness/wire_gen.go` | Dependency injection wiring for all controllers. |
| `PrincipalStore` | `app/store/database.go` | Interface for managing users and service accounts. |
| `swagger.yaml` | `web/src/services/code/swagger.yaml` | The source of truth for the API contract. |

**Sources:** [app/router/api.go:103-135](), [types/config.go:30-96](), [cmd/gitness/wire_gen.go:1-100](), [app/store/database.go:29-140](), [web/src/services/code/swagger.yaml:1-9]()

---

# Page: Pull Request System

# Pull Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)
- [web/src/components/Changes/Changes.module.scss](web/src/components/Changes/Changes.module.scss)
- [web/src/components/Changes/Changes.module.scss.d.ts](web/src/components/Changes/Changes.module.scss.d.ts)
- [web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx](web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx)
- [web/src/framework/strings/stringTypes.ts](web/src/framework/strings/stringTypes.ts)
- [web/src/i18n/strings.en.yaml](web/src/i18n/strings.en.yaml)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx)
- [web/src/pages/PullRequest/Conversation/SystemComment.tsx](web/src/pages/PullRequest/Conversation/SystemComment.tsx)
- [web/src/pages/PullRequest/PullRequestUtils.tsx](web/src/pages/PullRequest/PullRequestUtils.tsx)
- [web/src/services/code/index.tsx](web/src/services/code/index.tsx)
- [web/src/services/code/swagger.yaml](web/src/services/code/swagger.yaml)
- [web/src/utils/GitUtils.ts](web/src/utils/GitUtils.ts)
- [web/src/utils/Utils.ts](web/src/utils/Utils.ts)

</details>



## Purpose and Scope

The Pull Request System is a core subsystem that implements sophisticated workflows for code collaboration. It handles the complete pull request lifecycle from creation through merge, including:

- **Creation & Validation**: Pull request creation with source/target branch validation and merge-base calculation. [app/api/controller/pullreq/pr_create.go:82-172]()
- **Three-stage Merge Validation**: Rules check, mergeability check, and final merge execution. [app/api/controller/pullreq/merge.go:128-172]()
- **Code Review**: Real-time collaboration via Server-Sent Events (SSE), comment threading, and code suggestions. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:100-121]()
- **Branch Protection**: Enforcing approval requirements and status checks before allowing merges. [app/api/controller/pullreq/merge.go:139-147]()
- **Multiple Merge Strategies**: Support for merge, squash, rebase, and fast-forward. [web/src/utils/GitUtils.ts:238-243]()

For repository-level operations outside pull requests, see [Repository Management](#3).

## System Architecture Overview

The Pull Request System follows a layered architecture (Controller-Service-Store) with event-driven communication and optimistic locking for data consistency.

### Architecture Diagram: Component Interaction

```mermaid
graph TB
    subgraph "Frontend - React SPA"
        PRActions["PullRequestActionsBox.tsx"]
        PRUtils["PullRequestUtils.tsx"]
        PRStrings["stringTypes.ts"]
    end
    
    subgraph "Backend - API Controllers"
        PRCtrl["pullreq.Controller"]
        CreateAPI["pr_create.go: Create()"]
        UpdateAPI["pr_update.go: Update()"]
        MergeAPI["merge.go: Merge()"]
        StateAPI["pr_state.go: UpdateState()"]
    end
    
    subgraph "Services & Handlers"
        PRService["pullreq.Service"]
        BranchHandler["handlers_branch.go"]
        MergeableHandler["handlers_mergeable.go"]
        CodeOwners["codeowners.Service"]
    end
    
    subgraph "Data Layer"
        PRStore["types.PullReq"]
        DBStore["PullReqStore Interface"]
    end
    
    subgraph "Git Engine"
        GitSvc["git.Interface"]
        GitCmd["Git Command Builder"]
    end
    
    PRActions --> PRCtrl
    PRCtrl --> PRService
    PRCtrl --> DBStore
    PRService --> BranchHandler
    PRService --> MergeableHandler
    PRService --> GitSvc
    PRCtrl --> CodeOwners
```

**Key Components:**
- `pullreq.Controller`: Main API entry point handling requests for creation, updates, and merge operations. [app/api/controller/pullreq/pr_create.go:82-87]()
- `types.PullReq`: Central data structure representing a pull request, including state and merge status. [types/pullreq.go:25-81]()
- `pullreq.Service`: Manages background operations like mergeability checks and branch update events. [app/api/openapi/pullreq.go:24-24]()
- `EnumPullReqState`: Enum defining PR states: `open`, `merged`, and `closed`. [web/src/services/code/index.tsx:205-205]()

**Sources:** [app/api/controller/pullreq/pr_create.go:82-100](), [types/pullreq.go:25-81](), [web/src/services/code/index.tsx:205-205]()

## Pull Request Lifecycle and State Management

Pull requests transition through several states defined in `EnumPullReqState`. A boolean `is_draft` flag handles the draft state which blocks merging. [app/api/controller/pullreq/merge.go:200-204]()

### Lifecycle Diagram: Creation and State Transitions

```mermaid
graph TD
    Start["User Action"] --> Create["POST /pullreq"]
    Create --> Sanitize["CreateInput.Sanitize()"]
    Sanitize --> Verify["verifyBranchExistence()"]
    Verify --> MergeBase["git.MergeBase()"]
    MergeBase --> DBInsert["PullReqStore.Create()"]
    
    DBInsert --> IsDraft{is_draft?}
    IsDraft -->|Yes| Draft["State: Open (Draft)"]
    IsDraft -->|No| Open["State: Open"]
    
    Open --> BranchUpdate["Git Push to Source"]
    BranchUpdate --> TriggerSSE["SSE: pullreq_updated"]
    
    Open --> Merge["POST /merge"]
    Merge --> Merged["State: Merged"]
    
    Open --> Close["POST /state {state: closed}"]
    Close --> Closed["State: Closed"]
```

**State Management Details:**
- **Creation**: Validates that source and target branches exist and calculates the `merge_base_sha`. [app/api/controller/pullreq/pr_create.go:163-172]()
- **Optimistic Locking**: The backend uses versioning to prevent concurrent updates from overwriting each other. [types/pullreq.go:27-27]()
- **Mergeability**: The system tracks mergeability via `MergeCheckStatus` (e.g., `mergeable`, `conflict`, `unchecked`). [types/pullreq.go:65-68]()

For details, see [Pull Request Lifecycle and State Management](#2.2).

**Sources:** [app/api/controller/pullreq/pr_create.go:48-64](), [app/api/controller/pullreq/pr_create.go:163-172](), [types/pullreq.go:25-40](), [app/api/controller/pullreq/merge.go:200-204]()

## Data Model and Backend Services

The PR system relies on a structured data model centered around the `PullReq` type.

### Core Data Model

| Entity | Type | Description |
| :--- | :--- | :--- |
| **Pull Request** | `types.PullReq` | Contains branches, SHAs, state, and stats. [types/pullreq.go:25-81]() |
| **Merge Input** | `pullreq.MergeInput` | Payload for merge requests, including method and bypass options. [app/api/controller/pullreq/merge.go:46-57]() |
| **Reviewer** | `ReviewerAddInput` | User or Group assigned to review the PR. [app/api/openapi/pullreq.go:133-136]() |
| **Stats** | `PullReqStats` | Statistics including additions, deletions, and conversation counts. [types/pullreq.go:154-158]() |

**Backend Services:**
- **Merge Service**: Executes the actual Git merge, squash, or rebase operations. [app/api/controller/pullreq/merge.go:128-134]()
- **CodeOwners Service**: Resolves automatic reviewers based on repository configuration. [app/api/controller/pullreq/pr_create.go:218-225]()

For details, see [Pull Request Data Model and Backend Services](#2.1).

**Sources:** [types/pullreq.go:25-81](), [app/api/controller/pullreq/merge.go:46-57](), [app/api/openapi/pullreq.go:133-141]()

## Pull Request UI Components

The PR UI is a complex React interface providing listing, creation, and management capabilities.

- **Actions Box**: The primary interface for merging, closing, or rebasing a PR. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:100-121]()
- **Merge Strategy Selector**: Allows users to choose between `merge`, `squash`, `rebase`, and `fast-forward`. [web/src/utils/GitUtils.ts:238-243]()
- **Review Status**: Displays approval status, including code owner requirements. [web/src/framework/strings/stringTypes.ts:96-127]()
- **Branch Actions**: Buttons for deleting or restoring source branches after merge. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:87-91]()

For details, see [Pull Request UI Components](#2.3).

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:77-121](), [web/src/utils/GitUtils.ts:238-243]()

## Code Review: Diff Viewer and Comments

The code review system is the primary collaboration tool within the PR.

- **Diff View**: Displays changes between source and target branches. [app/api/openapi/pullreq.go:162-172]()
- **Comments**: Supports general comments and inline comments tied to specific file paths. [app/api/openapi/pullreq.go:87-100]()
- **Suggestions**: Reviewers can propose code changes that can be applied directly. [app/api/openapi/pullreq.go:92-95]()
- **Comment Status**: Tracking if conversations are `active` or `resolved`. [web/src/services/code/index.tsx:199-199]()

For details, see [Code Review: Diff Viewer and Comments](#2.4).

**Sources:** [app/api/openapi/pullreq.go:87-119](), [app/api/openapi/pullreq.go:162-172](), [web/src/services/code/index.tsx:199-199]()

## Branch Protection and Merge Process

Gitness enforces safety through branch protection rules and a rigorous merge execution pipeline.

- **Merge Verifier**: Backend logic that checks for rule violations before allowing a merge. [app/api/controller/pullreq/merge.go:128-134]()
- **Bypass System**: Authorized users can bypass rules by providing a bypass message. [app/api/controller/pullreq/merge.go:53-54]()
- **Dry Run**: Supports `dry_run` to validate a merge without executing it. [app/api/controller/pullreq/merge.go:55-56]()
- **Conflict Detection**: Identifies files with merge conflicts and surfaces them in the UI. [types/pullreq.go:66-68]()

For details, see [Branch Protection and Merge Process](#2.5).

**Sources:** [app/api/controller/pullreq/merge.go:46-57](), [types/pullreq.go:66-68](), [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:132-135]()

## Review System and Approvals

The review system tracks the decisions made by individuals and groups.

- **Reviewers**: Can be explicitly added or resolved via `codeowners`. [app/api/controller/pullreq/pr_create.go:58-59]()
- **Review Decisions**: Tracking `approved`, `changereq`, `pending`, or `reviewed` states. [web/src/services/code/index.tsx:201-201]()
- **Approval Backfilling**: Service to populate principal information for default reviewer approvals. [app/api/controller/pullreq/merge.go:92-115]()
- **User Groups**: Support for adding entire groups as reviewers with specific resolution logic. [app/api/openapi/pullreq.go:72-80]()

For details, see [Review System and Approvals](#2.6).

**Sources:** [app/api/controller/pullreq/pr_create.go:58-59](), [app/api/controller/pullreq/merge.go:92-115](), [web/src/services/code/index.tsx:201-201]()

---

# Page: Pull Request Data Model and Backend Services

# Pull Request Data Model and Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/activity_list.go](app/api/controller/pullreq/activity_list.go)
- [app/api/controller/pullreq/comment_reaction.go](app/api/controller/pullreq/comment_reaction.go)
- [app/api/controller/pullreq/comment_reaction_create.go](app/api/controller/pullreq/comment_reaction_create.go)
- [app/api/controller/pullreq/comment_reaction_delete.go](app/api/controller/pullreq/comment_reaction_delete.go)
- [app/api/controller/pullreq/label_assign.go](app/api/controller/pullreq/label_assign.go)
- [app/api/controller/pullreq/label_unassign.go](app/api/controller/pullreq/label_unassign.go)
- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/handler/pullreq/comment_reaction_create.go](app/api/handler/pullreq/comment_reaction_create.go)
- [app/api/handler/pullreq/comment_reaction_delete.go](app/api/handler/pullreq/comment_reaction_delete.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/label.go](app/api/request/label.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/api/request/space.go](app/api/request/space.go)
- [app/api/request/util.go](app/api/request/util.go)
- [app/services/label/label.go](app/services/label/label.go)
- [app/services/label/label_pullreq.go](app/services/label/label_pullreq.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/store/database/label.go](app/store/database/label.go)
- [app/store/database/label_pullreq.go](app/store/database/label_pullreq.go)
- [app/store/database/label_value.go](app/store/database/label_value.go)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/enum/pullreq_comment_reaction.go](types/enum/pullreq_comment_reaction.go)
- [types/enum/pullreq_comment_reaction_test.go](types/enum/pullreq_comment_reaction_test.go)
- [types/label.go](types/label.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity.go](types/pullreq_activity.go)
- [types/pullreq_activity_metadata.go](types/pullreq_activity_metadata.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)

</details>



## Purpose and Scope

This document describes the data model for pull requests and the backend service architecture that manages pull request lifecycle, state transitions, and persistence. It covers the core `PullReq` type, database schema, store layer, service layer, and API controller operations.

For information about pull request UI components and user interactions, see [2.3](). For details on the merge process, branch protection rules, and the bypass system, see [2.5](). For the review and approval system, see [2.6]().

---

## Core Data Model

### PullReq Type

The `types.PullReq` struct represents the primary pull request entity. It contains comprehensive metadata about the pull request's state, branches, merge information, and statistics.

**Key Field Categories:**

| Category | Fields | Description |
|----------|--------|-------------|
| **Identity** | `ID`, `Version`, `Number` | Internal ID, optimistic lock version, user-facing PR number [types/pullreq.go:26-28]() |
| **Timestamps** | `Created`, `Updated`, `Edited`, `Closed`, `Merged` | Lifecycle timestamps (milliseconds since epoch) [types/pullreq.go:33-36]() |
| **State** | `State`, `SubState`, `IsDraft` | Current state (open/closed/merged), sub-state (auto-merge/queue), and draft flag [types/pullreq.go:38-40]() |
| **Branches** | `SourceRepoID`, `SourceBranch`, `SourceSHA`, `TargetRepoID`, `TargetBranch` | Source and target branch references [types/pullreq.go:48-52]() |
| **Merge Metadata** | `MergeBaseSHA`, `MergeTargetSHA`, `MergeSHA`, `MergeMethod`, `MergeCheckStatus`, `MergeConflicts`, `RebaseCheckStatus` | Merge base commit, merge status, conflict information [types/pullreq.go:58-68]() |
| **Content** | `Title`, `Description` | User-provided PR content [types/pullreq.go:45-46]() |
| **Participants** | `Author`, `Merger` | Principal info for the creator and the person who merged the PR [types/pullreq.go:70-71]() |
| **Statistics** | `Stats`, `CommentCount`, `UnresolvedCount` | Commit count, file changes, additions/deletions, conversation metrics [types/pullreq.go:72, 42-43]() |
| **Activities** | `ActivitySeq` | Sequence number for ordering PR activities [types/pullreq.go:54]() |

The `enum.PullReqState` can be:
- `open` - Active pull request accepting changes
- `closed` - Closed without merging
- `merged` - Successfully merged into target branch
- **Sources:** [types/pullreq.go:25-81](), [types/enum/pullreq.go:29-33]()

---

### Database Schema Mapping

The database representation uses the `pullReq` struct (lowercase) which maps fields to database columns with the `pullreq_` prefix.

**Column Mapping Example:**

```
pullreq_id              -> PullReq.ID
pullreq_version         -> PullReq.Version
pullreq_number          -> PullReq.Number
pullreq_state           -> PullReq.State
pullreq_source_sha      -> PullReq.SourceSHA
pullreq_merge_base_sha  -> PullReq.MergeBaseSHA
pullreq_merge_conflicts -> PullReq.MergeConflicts (JSON array)
```

The schema uses nullable types (`null.Int`, `null.String`, `null.Bool`) for optional fields like `SourceRepoID`, `Merged`, `MergeSHA`, and `MergeTargetSHA`.

**Sources:** [app/store/database/pullreq.go:58-109]()

---

### Related Entity Types

#### PullReqActivity

Timeline of PR events represented by `types.PullReqActivity`. It contains:
- `Type` - `enum.PullReqActivityType` (comment, state-change, merge, branch-update, etc.) [types/enum/pullreq.go:102-123]()
- `Kind` - `enum.PullReqActivityKind` (system, comment, change-comment) [types/enum/pullreq.go:164-168]()
- `PayloadRaw` - JSON payload specific to activity type [types/pullreq_activity.go:48]()

#### Activity Payloads

Activity payloads are defined in `types/pullreq_activity_payload.go`. Each payload implements the `PullReqActivityPayload` interface and is associated with a specific `ActivityType`.

| Payload Type | Activity Type | Fields |
|--------------|---------------|--------|
| `PullRequestActivityPayloadComment` | `comment` | Empty (text is in `PullReqActivity.Text`) [types/pullreq_activity_payload.go:89]() |
| `PullRequestActivityPayloadCodeComment` | `code-comment` | `Title`, `Lines`, `LineStartNew`, `LineEndNew` [types/pullreq_activity_payload.go:95]() |
| `PullRequestActivityPayloadMerge` | `merge` | `MergeMethod`, `MergeSHA`, `TargetSHA`, `SourceSHA`, `RulesBypassed` [types/pullreq_activity_payload.go:106]() |
| `PullRequestActivityPayloadStateChange` | `state-change` | `Old`, `New`, `OldDraft`, `NewDraft` [types/pullreq_activity_payload.go:119]() |
| `PullRequestActivityPayloadBranchUpdate` | `branch-update` | `Old`, `New`, `Forced`, `CommitTitle` [types/pullreq_activity_payload.go:173]() |

**Sources:** [types/pullreq_activity_payload.go:35-182](), [types/pullreq_activity.go:26-65]()

---

## Store Layer Architecture

### PullReqStore Interface

The `store.PullReqStore` interface defines the data access contract. The primary implementation is `database.PullReqStore` backed by PostgreSQL/SQLite.

#### Core Operations

**Find Operations:**
- `Find(ctx, id)` - Retrieve by internal ID [app/store/database/pullreq.go:161]()
- `FindByNumber(ctx, repoID, number)` - Retrieve by user-facing number [app/store/database/pullreq.go:209]()
- `FindByNumberWithLock(ctx, repoID, number)` - Retrieve with row lock for transactions [app/store/database/pullreq.go:200]()

**Create/Update Operations:**
- `Create(ctx, pr)` - Insert new pull request [app/store/database/pullreq.go:214]()
- `UpdateOptLock(ctx, pr, mutateFn)` - Retry loop with automatic refetch on version conflict [app/store/database/pullreq.go:408]()
- `UpdateMergeCheckMetadataOptLock(ctx, pr, mutateFn)` - Update merge-related fields with retry logic [app/store/database/pullreq.go:434]()

**State Management:**
- `ResetMergeCheckStatus(ctx, repoID, branch)` - Mark all PRs targeting a branch as unchecked when the target branch moves [app/services/pullreq/handlers_branch.go:59]()

**Sources:** [app/store/database/pullreq.go:39-54]()

---

## Service Layer Architecture

### Service Component Overview

The Pull Request system uses a layered approach where the `Controller` handles HTTP logic and the `Service` handles background events and asynchronous processing.

Title: Pull Request System Entity Association
```mermaid
graph TB
    subgraph "API Space (Controller)"
        PR_CTRL["pullreq.Controller"]
        CREATE_PR["Create()"]
        MERGE_PR["Merge()"]
        STATE_PR["State()"]
    end
    
    subgraph "Service Space (Background Handlers)"
        PR_SVC["pullreq.Service"]
        BRANCH_UPDATE["updatePullReqOnBranchUpdate()"]
        MERGE_CHECK["updateMergeData()"]
    end
    
    subgraph "Data Space (Store)"
        PR_STORE["database.PullReqStore"]
        ACT_STORE["database.ActivityStore"]
        DB["PostgreSQL / SQLite"]
    end

    PR_CTRL --> PR_SVC
    PR_CTRL --> PR_STORE
    PR_SVC --> PR_STORE
    PR_SVC --> ACT_STORE
    PR_STORE --> DB
    ACT_STORE --> DB
```
**Sources:** [app/api/controller/pullreq/pr_create.go:82](), [app/services/pullreq/handlers_branch.go:47](), [app/services/pullreq/handlers_mergeable.go:101](), [app/store/database/pullreq.go:51]()

---

### Main Service Handlers

#### Branch Update Handler (`updatePullReqOnBranchUpdate`)

This handler reacts to `gitevents.BranchUpdatedPayload`. It performs several critical tasks:
1. Resets the merge check status for all PRs targeting the updated branch [app/services/pullreq/handlers_branch.go:59]().
2. For cross-repo PRs, it fetches Git objects from the source repository into the target repository [app/services/pullreq/handlers_branch.go:132]().
3. Updates the PR head reference (`refs/pullreq/{number}/head`) [app/services/pullreq/handlers_branch.go:144]().
4. Recalculates the merge base between the new source SHA and the target branch [app/services/pullreq/handlers_branch.go:168]().
5. Updates the database via `UpdateOptLock` and creates a `branch-update` activity [app/services/pullreq/handlers_branch.go:199-224]().

**Sources:** [app/services/pullreq/handlers_branch.go:47-247]()

#### Mergeability Handler (`updateMergeData`)

Triggered by PR creation, branch updates, or target branch changes. It manages the asynchronous calculation of merge status.
1. Cancels any existing merge checks for the previous SHA using `pubsub` [app/services/pullreq/handlers_mergeable.go:123]().
2. Performs a Git merge dry-run using `git.Merge` [app/services/pullreq/handlers_mergeable.go:175]().
3. Updates the `MergeSHA`, `MergeBaseSHA`, and `MergeConflicts` in the database via `UpdateMergeCheckMetadataOptLock` [app/services/pullreq/handlers_mergeable.go:194-220]().
4. Publishes an `SSETypePullReqUpdated` event to notify the frontend [app/services/pullreq/handlers_mergeable.go:225]().

**Sources:** [app/services/pullreq/handlers_mergeable.go:101-233]()

---

## API Controller Operations

### Create Pull Request

**Handler:** `Controller.Create` [app/api/controller/pullreq/pr_create.go:82]()

1. **Access Check:** Verifies permissions on both target and source repositories [app/api/controller/pullreq/pr_create.go:97-112]().
2. **Git Validation:** Verifies branch existence and ensures the source branch has new commits relative to the target [app/api/controller/pullreq/pr_create.go:118-176]().
3. **Reviewer Preparation:** Resolves requested reviewers, code owners, and default reviewers from protection rules [app/api/controller/pullreq/pr_create.go:192-240]().
4. **Persistence:** Saves the PR and reviewer records in the database [app/api/controller/pullreq/pr_create.go:313-350]().

### State Management

**Handler:** `Controller.State` [app/api/controller/pullreq/pr_state.go:64]()

Manages transitions between `open` and `closed` states, and toggles the `is_draft` flag.
- **Closing:** Sets state to `closed` and clears merge metadata [app/api/controller/pullreq/pr_state.go:210]().
- **Reopening:** Validates branches still exist, recalculates merge base, and potentially fetches objects for fork PRs [app/api/controller/pullreq/pr_state.go:151-209]().

Title: Pull Request Creation Flow
```mermaid
sequenceDiagram
    participant API as "pullreq.Controller.Create"
    participant Git as "git.Interface"
    participant DB as "database.PullReqStore"
    participant Event as "pullreqevents.Reporter"

    API->>Git: "GetRef(target_branch)"
    API->>Git: "MergeBase(source_sha, target_sha)"
    API->>DB: "Create(PullReq)"
    API->>Event: "Created(payload)"
    Note right of Event: Triggers mergeCheckOnCreated
```
**Sources:** [app/api/controller/pullreq/pr_create.go:82-436](), [app/services/pullreq/handlers_mergeable.go:42]()

---

## Label and Activity Management

### Label Assignment
Labels are assigned via `Controller.AssignLabel`. It uses `labelSvc.AssignToPullReq` within a transaction and creates a `label-modify` activity entry [app/api/controller/pullreq/label_assign.go:33-88]().

### Activity Payloads
Activities are polymorphic. The `PullReqActivity.PayloadRaw` is unmarshaled into specific types like `PullRequestActivityPayloadMerge` or `PullRequestActivityPayloadStateChange` based on the `PullReqActivity.Type` using a factory pattern [types/pullreq_activity_payload.go:47-87]().

**Sources:** [app/api/controller/pullreq/label_assign.go:33-113](), [types/pullreq_activity_payload.go:47-87]()

---

# Page: Pull Request Lifecycle and State Management

# Pull Request Lifecycle and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/auto_merge_disable.go](app/api/controller/pullreq/auto_merge_disable.go)
- [app/api/controller/pullreq/auto_merge_enable.go](app/api/controller/pullreq/auto_merge_enable.go)
- [app/api/controller/pullreq/auto_merge_get.go](app/api/controller/pullreq/auto_merge_get.go)
- [app/api/controller/pullreq/controller.go](app/api/controller/pullreq/controller.go)
- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/merge_queue_enable.go](app/api/controller/pullreq/merge_queue_enable.go)
- [app/api/controller/pullreq/merge_queue_get.go](app/api/controller/pullreq/merge_queue_get.go)
- [app/api/controller/pullreq/merge_queue_remove.go](app/api/controller/pullreq/merge_queue_remove.go)
- [app/api/controller/pullreq/pr_branch_candidates.go](app/api/controller/pullreq/pr_branch_candidates.go)
- [app/api/controller/pullreq/pr_commits.go](app/api/controller/pullreq/pr_commits.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_find.go](app/api/controller/pullreq/pr_find.go)
- [app/api/controller/pullreq/pr_list.go](app/api/controller/pullreq/pr_list.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/controller/pullreq/wire.go](app/api/controller/pullreq/wire.go)
- [app/api/controller/repo/diff.go](app/api/controller/repo/diff.go)
- [app/api/controller/repo/get_branch.go](app/api/controller/repo/get_branch.go)
- [app/api/controller/repo/get_commit.go](app/api/controller/repo/get_commit.go)
- [app/api/controller/repo/get_commit_divergences.go](app/api/controller/repo/get_commit_divergences.go)
- [app/api/controller/repo/languages.go](app/api/controller/repo/languages.go)
- [app/api/controller/repo/list_commits.go](app/api/controller/repo/list_commits.go)
- [app/api/controller/repo/merge_check.go](app/api/controller/repo/merge_check.go)
- [app/api/controller/repo/merge_queue_clear.go](app/api/controller/repo/merge_queue_clear.go)
- [app/api/controller/repo/merge_queue_list.go](app/api/controller/repo/merge_queue_list.go)
- [app/api/handler/pullreq/merge_queue_enable.go](app/api/handler/pullreq/merge_queue_enable.go)
- [app/api/handler/pullreq/pr_find.go](app/api/handler/pullreq/pr_find.go)
- [app/api/handler/pullreq/pr_metadata.go](app/api/handler/pullreq/pr_metadata.go)
- [app/api/handler/repo/languages.go](app/api/handler/repo/languages.go)
- [app/api/handler/repo/merge_queue_clear.go](app/api/handler/repo/merge_queue_clear.go)
- [app/api/handler/repo/merge_queue_list.go](app/api/handler/repo/merge_queue_list.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/repo.go](app/api/openapi/repo.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/git.go](app/api/request/git.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/pipeline/commit/gitness.go](app/pipeline/commit/gitness.go)
- [app/services/automerge/automerge.go](app/services/automerge/automerge.go)
- [app/services/automerge/disable.go](app/services/automerge/disable.go)
- [app/services/automerge/handlers.go](app/services/automerge/handlers.go)
- [app/services/automerge/service.go](app/services/automerge/service.go)
- [app/services/automerge/wire.go](app/services/automerge/wire.go)
- [app/services/branch/handler_branch.go](app/services/branch/handler_branch.go)
- [app/services/branch/handler_pullreq.go](app/services/branch/handler_pullreq.go)
- [app/services/branch/service.go](app/services/branch/service.go)
- [app/services/branch/wire.go](app/services/branch/wire.go)
- [app/services/languageanalyzer/analyzer.go](app/services/languageanalyzer/analyzer.go)
- [app/services/languageanalyzer/event_handlers.go](app/services/languageanalyzer/event_handlers.go)
- [app/services/languageanalyzer/wire.go](app/services/languageanalyzer/wire.go)
- [app/services/merge/ancestor.go](app/services/merge/ancestor.go)
- [app/services/merge/pr_after_merge.go](app/services/merge/pr_after_merge.go)
- [app/services/merge/pr_after_merge_test.go](app/services/merge/pr_after_merge_test.go)
- [app/services/merge/rules.go](app/services/merge/rules.go)
- [app/services/merge/service.go](app/services/merge/service.go)
- [app/services/merge/wire.go](app/services/merge/wire.go)
- [app/services/mergequeue/handlers_checks.go](app/services/mergequeue/handlers_checks.go)
- [app/services/mergequeue/handlers_updated.go](app/services/mergequeue/handlers_updated.go)
- [app/services/mergequeue/job_overdue_checks.go](app/services/mergequeue/job_overdue_checks.go)
- [app/services/mergequeue/mq_checks_test.go](app/services/mergequeue/mq_checks_test.go)
- [app/services/mergequeue/mq_entry_info.go](app/services/mergequeue/mq_entry_info.go)
- [app/services/mergequeue/mq_get.go](app/services/mergequeue/mq_get.go)
- [app/services/mergequeue/mq_process.go](app/services/mergequeue/mq_process.go)
- [app/services/mergequeue/pull_request_enqueue.go](app/services/mergequeue/pull_request_enqueue.go)
- [app/services/mergequeue/pull_request_remove.go](app/services/mergequeue/pull_request_remove.go)
- [app/services/mergequeue/service.go](app/services/mergequeue/service.go)
- [app/services/mergequeue/wire.go](app/services/mergequeue/wire.go)
- [app/services/metric/event_handlers.go](app/services/metric/event_handlers.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/services/pullreq/wire.go](app/services/pullreq/wire.go)
- [app/store/database/branch.go](app/store/database/branch.go)
- [app/store/database/migrate/postgres/0137_alter_branch_add_last_created_pullreq.down.sql](app/store/database/migrate/postgres/0137_alter_branch_add_last_created_pullreq.down.sql)
- [app/store/database/migrate/postgres/0159.down.sql](app/store/database/migrate/postgres/0159.down.sql)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [app/store/database/rule.go](app/store/database/rule.go)
- [types/auto_merge.go](types/auto_merge.go)
- [types/branch.go](types/branch.go)
- [types/enum/merge_queue.go](types/enum/merge_queue.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/merge_queue.go](types/merge_queue.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)

</details>



## Purpose and Scope

This document covers the pull request lifecycle in Gitness, including state transitions, optimistic locking for concurrent operations, event-driven updates, and mergeability checking. It focuses on the backend state management and database operations that ensure pull requests maintain consistency across concurrent updates and branch changes.

For information about the merge process with protection rules and validation, see [Branch Protection and Merge Process](#2.5). For the UI components and frontend state management, see [Pull Request UI Components](#2.3).

---

## Pull Request State Model

Pull requests in Gitness use a multi-dimensional state model consisting of a primary state, sub-state (for specialized flows like merge queues), draft flag, and merge check statuses.

### Core State Fields

```mermaid
stateDiagram-v2
    [*] --> Open: Create PR
    Open --> Closed: Close
    Closed --> Open: Reopen
    Open --> Merged: Merge
    Merged --> [*]
    
    note right of Open
        "IsDraft: true/false"
        "MergeCheckStatus: unchecked/mergeable/conflict"
        "RebaseCheckStatus: unchecked/mergeable/conflict"
        "SubState: none/auto_merge/merge_queue"
    end note
    
    note right of Merged
        "Final state - no transitions allowed"
        "Merged timestamp and MergedBy set"
        "MergeMethod recorded"
    end note
```

| Field | Type | Description |
|-------|------|-------------|
| `State` | `enum.PullReqState` | Primary state: `open`, `closed`, `merged`. [types/enum/pullreq.go:29-33]() |
| `SubState` | `enum.PullReqSubState` | Specialized state: `none`, `auto_merge`, `merge_queue`. [types/enum/pullreq.go:51-55]() |
| `IsDraft` | `bool` | Draft PRs cannot be merged. [types/pullreq.go:40]() |
| `MergeCheckStatus` | `enum.MergeCheckStatus` | Merge/squash mergeability: `unchecked`, `mergeable`, `conflict`. [types/pullreq.go:65]() |
| `RebaseCheckStatus` | `enum.MergeCheckStatus` | Rebase mergeability: `unchecked`, `mergeable`, `conflict`. [types/pullreq.go:67]() |
| `MergeConflicts` | `[]string` | Files with merge conflicts. [types/pullreq.go:66]() |

**Sources:** [types/pullreq.go:25-81](), [types/enum/pullreq.go:22-61](), [app/store/database/pullreq.go:58-109]()

### Version-Based Optimistic Locking

Every pull request includes a `Version` field that increments with each update, enabling optimistic concurrency control. This is critical for preventing lost updates when multiple services (like CI status updates and user edits) modify a PR simultaneously.

```mermaid
graph LR
    A["Read PR<br/>Version=5"] --> B["Modify in Memory<br/>Version=5"]
    B --> C["Update DB<br/>WHERE Version=5<br/>SET Version=6"]
    C --> D{Rows Affected?}
    D -->|0 rows| E["Return ErrVersionConflict"]
    D -->|1 row| F["Success"]
```

The `UpdateOptLock` function in `PullReqStore` enforces this pattern by comparing the version in the `WHERE` clause.

**Sources:** [types/pullreq.go:27](), [app/store/database/pullreq.go:465-479]()

---

## Creation and Initialization

### Creation Flow

The creation process involves verifying branch existence, calculating the merge base, and initializing internal Git references.

```mermaid
sequenceDiagram
    participant Client
    participant Controller as pullreq.Controller
    participant Store as PullReqStore
    participant Git as git.Interface
    participant EventReporter
    
    Client->>Controller: Create(CreateInput)
    Controller->>Controller: Sanitize & Validate
    Controller->>Git: VerifyBranchExistence
    Controller->>Git: MergeBase(source, target)
    
    Note over Controller: Transaction Start
    Controller->>Store: Create(PullReq)
    Controller->>Git: UpdateRef(PR head ref)
    Note over Controller: Transaction Commit
    
    Controller->>EventReporter: Created event
    Controller-->>Client: Return PullReq
```

### Initial State Setup

When a PR is created via `pr_create.go`, the system initializes it with specific state values. If it's a cross-repository PR, Git objects are fetched from the source repository into the target repository before reference creation.

**Sources:** [app/api/controller/pullreq/pr_create.go:82-144](), [app/api/controller/pullreq/pr_create.go:308-340]()

---

## State Transitions and Management

### State Change Implementation

The `State` API endpoint in `pr_state.go` handles transitions between `open` and `closed`. Merged PRs are terminal and cannot be modified via this API.

**Reopening a Closed PR:**
1. **Validation**: Checks if the source/target branches exist and ensures no other open PR exists for the same branch pair via `checkIfAlreadyExists`. [app/api/controller/pullreq/pr_state.go:164-167]()
2. **Git Sync**: Fetches objects if cross-repo and recalculates the `MergeBaseSHA`. [app/api/controller/pullreq/pr_state.go:170-202]()
3. **Ref Update**: Re-creates the `refs/pullreq/{number}/head` reference. [app/api/controller/pullreq/pr_state.go:243-252]()
4. **Metadata Reset**: Resets merge check status to `unchecked` using `MarkAsMergeUnchecked`. [app/api/controller/pullreq/pr_state.go:234](), [types/pullreq.go:111-116]()

**Closing an Open PR:**
1. Sets `State` to `closed` and clears `MergeSHA`. [app/api/controller/pullreq/pr_state.go:226-234]()
2. Deletes the merge reference `refs/pullreq/{number}/merge`. [app/api/controller/pullreq/pr_state.go:239-241]()

**Sources:** [app/api/controller/pullreq/pr_state.go:64-210](), [app/api/controller/pullreq/pr_state.go:212-282]()

---

## Advanced Lifecycle: Auto-Merge and Merge Queue

Gitness supports automated merging and ordered merge queues to manage high-velocity repositories.

### Auto-Merge System
Users can enable auto-merge if repository settings allow it. The system attempts an immediate merge; if it fails due to non-critical reasons (e.g., waiting for CI), it enters the `PullReqSubStateAutoMerge` state.

**Sources:** [app/api/controller/pullreq/auto_merge_enable.go:65-148](), [app/api/controller/pullreq/auto_merge_enable.go:173-196]()

### Merge Queue Processing
When a PR enters the merge queue (`PullReqSubStateMergeQueue`), the `MergeQueue` service manages its lifecycle.

```mermaid
graph TD
    subgraph "Code Entity Space"
        MQ_SVC["mergequeue.Service"]
        MQ_PROCESS["mq_process.go"]
        PR_STORE["PullReqStore"]
    end
    
    subgraph "Lifecycle Logic"
        REPROCESS["reprocess()"]
        PROCESS["process()"]
        LOCK["LockPR(repoID, 0)"]
    end
    
    MQ_SVC --> MQ_PROCESS
    MQ_PROCESS --> REPROCESS
    REPROCESS --> PROCESS
    PROCESS --> LOCK
    PROCESS --> PR_STORE
```

The processor performs the following:
1. **Acquires Repository Lock**: Prevents concurrent merges during queue processing using `locker.LockPR`. [app/services/mergequeue/mq_process.go:73-82]()
2. **Creates Merge Commits**: Iterates through entries, creating virtual merge commits against the latest target branch or the previous entry's merge commit. [app/services/mergequeue/mq_process.go:119-199]()
3. **Status Tracking**: Updates entries to `MergeQueueEntryStateChecksPending`. [app/services/mergequeue/mq_process.go:222-235]()

**Sources:** [app/services/mergequeue/mq_process.go:37-64](), [app/services/mergequeue/mq_process.go:67-235]()

---

## Event-Driven State Updates

### Branch Update Synchronization
When Git branches are updated, the `pullreq.Service` reacts via event listeners.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PUSH["User Pushes Code"]
        SYNC["PRs Sync with Branch"]
        RECHECK["Mergeability Re-evaluated"]
    end
    
    subgraph "Code Entity Space"
        EV_READER["gitevents.Reader"]
        HANDLER["updatePullReqOnBranchUpdate"]
        GIT_INT["git.Interface.UpdateRef"]
        PS_STORE["PullReqStore.UpdateOptLock"]
    end
    
    PUSH --> EV_READER
    EV_READER --> HANDLER
    HANDLER --> SYNC
    SYNC --> GIT_INT
    HANDLER --> PS_STORE
    PS_STORE --> RECHECK
```

1. **Target Branch Updates**: Resets merge status for all PRs targeting that branch via `ResetMergeCheckStatus`. [app/services/pullreq/handlers_branch.go:58-63]()
2. **Source Branch Updates**:
    - Updates the internal head reference (`RefTypePullReqHead`). [app/services/pullreq/handlers_branch.go:144-153]()
    - Recalculates the merge base. [app/services/pullreq/handlers_branch.go:168-190]()
    - Resets merge check status via `UpdateOptLock`. [app/services/pullreq/handlers_branch.go:196-224]()

**Sources:** [app/services/pullreq/handlers_branch.go:47-263](), [app/services/pullreq/service.go:116-131]()

### Asynchronous Mergeability Checking
Mergeability checks are performed out-of-band to ensure API responsiveness.

1. **Cancellation**: When a new check starts, any existing check for the previous SHA is cancelled via PubSub. [app/services/pullreq/handlers_mergeable.go:122-126]()
2. **Execution**: The service performs a dry-run merge and updates metadata like `MergeConflicts`. [app/services/pullreq/handlers_mergeable.go:175-191]()
3. **Persistence**: Uses `UpdateMergeCheckMetadataOptLock` to save results without updating the main PR `updated` timestamp. [app/services/pullreq/handlers_mergeable.go:194-220]()

**Sources:** [app/services/pullreq/handlers_mergeable.go:101-263](), [app/store/database/pullreq.go:360-428]()

---

## Data Access and Locking Implementation

### PullReqStore Interface
The store provides specialized methods for state management:

| Method | Role | Implementation |
|--------|------|----------------|
| `FindByNumberWithLock` | Pessimistic locking for merge operations | Uses `FOR UPDATE` (non-sqlite). [app/store/database/pullreq.go:198-206]() |
| `UpdateOptLock` | General optimistic update | Checks version in `WHERE`. [app/store/database/pullreq.go:413-479]() |
| `UpdateMergeCheckMetadataOptLock` | Update check results | Skips timestamp update. [app/store/database/pullreq.go:360-428]() |
| `ResetMergeCheckStatus` | Bulk reset on branch change | Updates by target branch. [app/store/database/pullreq.go:628-665]() |

**Sources:** [app/store/database/pullreq.go:154-204](), [app/store/database/pullreq.go:360-479]()

---

# Page: Pull Request UI Components

# Pull Request UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/Changes/Changes.module.scss](web/src/components/Changes/Changes.module.scss)
- [web/src/components/Changes/Changes.module.scss.d.ts](web/src/components/Changes/Changes.module.scss.d.ts)
- [web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx](web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx)
- [web/src/components/CodeCommentStatusSelect/CodeCommentStatusSelect.tsx](web/src/components/CodeCommentStatusSelect/CodeCommentStatusSelect.tsx)
- [web/src/components/CommitInfo/CommitInfo.tsx](web/src/components/CommitInfo/CommitInfo.tsx)
- [web/src/components/ExecutionStatus/ExecutionStatus.module.scss](web/src/components/ExecutionStatus/ExecutionStatus.module.scss)
- [web/src/components/ExecutionStatus/ExecutionStatus.module.scss.d.ts](web/src/components/ExecutionStatus/ExecutionStatus.module.scss.d.ts)
- [web/src/components/ExecutionStatus/ExecutionStatus.tsx](web/src/components/ExecutionStatus/ExecutionStatus.tsx)
- [web/src/components/Label/LabelSelector/LabelSelector.module.scss](web/src/components/Label/LabelSelector/LabelSelector.module.scss)
- [web/src/components/LogViewer/LogViewer.module.scss](web/src/components/LogViewer/LogViewer.module.scss)
- [web/src/components/LogViewer/LogViewer.module.scss.d.ts](web/src/components/LogViewer/LogViewer.module.scss.d.ts)
- [web/src/components/LogViewer/LogViewer.tsx](web/src/components/LogViewer/LogViewer.tsx)
- [web/src/components/ReviewerSelect/ReviewerSelect.module.scss](web/src/components/ReviewerSelect/ReviewerSelect.module.scss)
- [web/src/components/ReviewerSelect/ReviewerSelect.module.scss.d.ts](web/src/components/ReviewerSelect/ReviewerSelect.module.scss.d.ts)
- [web/src/components/ReviewerSelect/ReviewerSelect.tsx](web/src/components/ReviewerSelect/ReviewerSelect.tsx)
- [web/src/framework/strings/stringTypes.ts](web/src/framework/strings/stringTypes.ts)
- [web/src/hooks/usePRChecksDecision.tsx](web/src/hooks/usePRChecksDecision.tsx)
- [web/src/hooks/usePRChecksDecision3.tsx](web/src/hooks/usePRChecksDecision3.tsx)
- [web/src/hooks/useScheduleJob.ts](web/src/hooks/useScheduleJob.ts)
- [web/src/i18n/strings.en.yaml](web/src/i18n/strings.en.yaml)
- [web/src/icons/ignoreFailed.svg](web/src/icons/ignoreFailed.svg)
- [web/src/layouts/menu/NavMenuItem.module.scss](web/src/layouts/menu/NavMenuItem.module.scss)
- [web/src/pages/PullRequest/Checks/CheckPipelineSteps.tsx](web/src/pages/PullRequest/Checks/CheckPipelineSteps.tsx)
- [web/src/pages/PullRequest/Checks/Checks.module.scss](web/src/pages/PullRequest/Checks/Checks.module.scss)
- [web/src/pages/PullRequest/Checks/Checks.module.scss.d.ts](web/src/pages/PullRequest/Checks/Checks.module.scss.d.ts)
- [web/src/pages/PullRequest/Checks/Checks.tsx](web/src/pages/PullRequest/Checks/Checks.tsx)
- [web/src/pages/PullRequest/Checks/ChecksMenu.tsx](web/src/pages/PullRequest/Checks/ChecksMenu.tsx)
- [web/src/pages/PullRequest/Checks/ChecksOverview.tsx](web/src/pages/PullRequest/Checks/ChecksOverview.tsx)
- [web/src/pages/PullRequest/Checks/ChecksUtils.ts](web/src/pages/PullRequest/Checks/ChecksUtils.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChecksSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChecksSection.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/StatusCircle.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/StatusCircle.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.module.scss](web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx](web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx)
- [web/src/pages/PullRequest/Conversation/SystemComment.tsx](web/src/pages/PullRequest/Conversation/SystemComment.tsx)
- [web/src/pages/PullRequest/PullRequest.module.scss](web/src/pages/PullRequest/PullRequest.module.scss)
- [web/src/pages/PullRequest/PullRequest.module.scss.d.ts](web/src/pages/PullRequest/PullRequest.module.scss.d.ts)
- [web/src/pages/PullRequest/PullRequestTitle.tsx](web/src/pages/PullRequest/PullRequestTitle.tsx)
- [web/src/pages/PullRequest/PullRequestUtils.tsx](web/src/pages/PullRequest/PullRequestUtils.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContentHeader/BranchesContentHeader.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContentHeader/BranchesContentHeader.tsx)
- [web/src/services/code/index.tsx](web/src/services/code/index.tsx)
- [web/src/services/code/swagger.yaml](web/src/services/code/swagger.yaml)
- [web/src/utils/ExecutionUtils.ts](web/src/utils/ExecutionUtils.ts)
- [web/src/utils/GitUtils.ts](web/src/utils/GitUtils.ts)
- [web/src/utils/Utils.ts](web/src/utils/Utils.ts)

</details>



## Purpose and Scope

This document describes the UI components that comprise the Pull Request interface in Gitness. It covers the main PR page structure, the tabbed interface, the actions box, and sidebars for reviewers and labels. For information about the diff viewer and code review functionality, see [Code Review: Diff Viewer and Comments](./2.4). For backend PR services and state management, see [Pull Request Lifecycle and State Management](./2.2).

## Component Architecture Overview

The Pull Request UI is organized around a main `PullRequest` page component that coordinates several sub-components through a tabbed interface.

```mermaid
graph TB
    PullRequestPage["PullRequest Page<br/>(web/src/pages/PullRequest/PullRequest.tsx)"]
    PRHeader["RepositoryPageHeader<br/>(web/src/components/RepositoryPageHeader/)"]
    PRTitle["PullRequestTitle<br/>(web/src/pages/PullRequest/PullRequestTitle.tsx)"]
    PRTabs["Tabs<br/>(BlueprintJS/UICore)"]
    
    PullRequestPage --> PRHeader
    PRHeader --> PRTitle
    PullRequestPage --> PRTabs
    
    subgraph "Tab Panels"
        ConversationTab["Conversation<br/>(Conversation/Conversation.tsx)"]
        CommitsTab["PullRequestCommits<br/>(PullRequestCommits/PullRequestCommits.tsx)"]
        ChecksTab["Checks<br/>(Checks/Checks.tsx)"]
        ChangesTab["Changes<br/>(web/src/components/Changes/Changes.tsx)"]
    end
    
    PRTabs --> ConversationTab
    PRTabs --> CommitsTab
    PRTabs --> ChecksTab
    PRTabs --> ChangesTab
```

**Sources:** `web/src/pages/PullRequest/PullRequest.tsx`, `web/src/pages/PullRequest/PullRequestTitle.tsx`

## Main Pull Request Page

The `PullRequest` component serves as the layout wrapper. It coordinates state between the header and the active tab.

### Layout and Navigation
The page uses the `PullRequestSection` enum to manage active tabs and routing:
- `CONVERSATION`: The main activity timeline and PR actions.
- `COMMITS`: List of commits in the PR.
- `CHECKS`: CI/CD status and execution details.
- `FILES_CHANGED`: The diff viewer for code review.

**Sources:** [web/src/utils/Utils.ts:80-85](), [web/src/pages/PullRequest/PullRequest.tsx:1-100]()

### PullRequestTitle
The `PullRequestTitle` component handles the display and editing of the PR title.
- **Editing**: It provides an inline edit mode for users with `CODE_REPO_EDIT` permissions.
- **Data Flow**: Updates are sent via a `PATCH` request to `/api/v1/repos/{repo_path}/+/pullreq/{pullreq_number}`.

**Sources:** [web/src/pages/PullRequest/PullRequestTitle.tsx:1-110]()

## Pull Request Actions Box

The `PullRequestActionsBox` is the primary interface for merging or closing a PR. It dynamically adjusts its UI based on the `merge_check_status` and PR state.

### State-Driven Rendering
The component uses the PR metadata to determine which merge strategies are available and whether the PR is "mergeable".

| PR State | UI Background Class | Significance |
| :--- | :--- | :--- |
| `MERGED` | `.merged` | PR is already merged; shows revert options. |
| `CLOSED` | `.closed` | PR is closed; shows restore options. |
| `CONFLICT` | `.error` | Merge conflicts detected. |
| `UNCHECKED`| `.unchecked` | Background mergeability check is in progress. |
| `DRAFT` | `.draft` | PR is in draft mode; merge is restricted. |

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:153-164](), [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss:17-56]()

### Merge Logic
- **Dry Run**: Before allowing a merge, the UI performs a `dryMerge` to check for rule violations. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:183-195]()
- **Strategies**: Supported strategies include `merge`, `squash`, `rebase`, and `fast-forward`. [web/src/utils/GitUtils.ts:238-243]()
- **Bypass**: If branch protection rules are violated, users with sufficient permissions can check a "Bypass rules" option. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:135-135]()

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:128-131](), [web/src/pages/PullRequest/PullRequestUtils.tsx:40-45]()

## PullRequestSideBar Component

The sidebar manages PR metadata that is secondary to the conversation, specifically Reviewers and Labels.

### Reviewer Management
The `ReviewerSelect` component allows adding both individual users and user groups as reviewers.
- **User Reviewers**: Uses `PUT /api/v1/repos/${repoMetadata.path}/+/pullreq/${pullRequestMetadata.number}/reviewers`. [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx:73-76]()
- **User Group Reviewers**: Uses `PUT /api/v1/repos/${repoMetadata.path}/+/pullreq/${pullRequestMetadata.number}/reviewers/usergroups`. [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx:77-80]()

### Label Assignment
The `LabelSelector` allows searching and toggling labels.
- **Data Source**: Fetched via `useGet<TypesScopesLabels>` from `/repos/${repoMetadata.path}/+/pullreq/${pullRequestMetadata?.number}/labels`. [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx:102-107]()
- **Removal**: Triggered by a `DELETE` request to the specific label ID path. [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx:92-96]()

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestSideBar/PullRequestSideBar.tsx:1-135]()

## Checks Tab

The `Checks` component displays CI/CD status. It integrates with the pipeline execution system to show live logs and status updates.

```mermaid
graph TD
    Checks["Checks Component<br/>(web/src/pages/PullRequest/Checks/Checks.tsx)"]
    useExecutionData["useExecutionDataHook<br/>(Context Hook)"]
    LogViewer["LogViewer<br/>(web/src/components/LogViewer/LogViewer.tsx)"]
    
    Checks --> useExecutionData
    useExecutionData --> |Polling 4s| API["/api/v1/repos/.../executions/..."]
    Checks --> LogViewer
    LogViewer --> |Stream| LiveLogs["Live Log Stream"]
```

- **Polling**: The component polls for execution data every 4000ms when a check is active. [web/src/pages/PullRequest/Checks/Checks.tsx:115-127]()
- **Markdown Support**: If the check payload kind is `markdown`, it renders using the `MarkdownViewer`. [web/src/pages/PullRequest/Checks/Checks.tsx:65-68]()

**Sources:** [web/src/pages/PullRequest/Checks/Checks.tsx:56-128](), [web/src/services/code/index.tsx:25-27]()

## System Comments

`SystemComment` renders activities that are not user-generated text comments, such as branch updates, state changes, and label modifications.

- **Activity Types**: Handled via `EnumPullReqActivityType` (e.g., `branch-delete`, `merge`, `reviewer-add`). [web/src/services/code/index.tsx:182-198]()
- **Payload Parsing**: Each activity kind has a specific payload (e.g., `MergePayload` contains the `merge_sha` and `merge_method`). [web/src/pages/PullRequest/Conversation/SystemComment.tsx:43-47]()
- **Rendering**: Uses `StringSubstitute` and `i18n` strings to construct human-readable messages like "merged branch X into Y". [web/src/pages/PullRequest/Conversation/SystemComment.tsx:165-186]()

**Sources:** [web/src/pages/PullRequest/Conversation/SystemComment.tsx:153-190](), [web/src/i18n/strings.en.yaml:1-200]()

---

# Page: Code Review: Diff Viewer and Comments

# Code Review: Diff Viewer and Comments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/Changes/Changes.tsx](web/src/components/Changes/Changes.tsx)
- [web/src/components/CommentBox/CommentBox.module.scss](web/src/components/CommentBox/CommentBox.module.scss)
- [web/src/components/CommentBox/CommentBox.module.scss.d.ts](web/src/components/CommentBox/CommentBox.module.scss.d.ts)
- [web/src/components/CommentBox/CommentBox.tsx](web/src/components/CommentBox/CommentBox.tsx)
- [web/src/components/CommitsView/CommitsView.module.scss](web/src/components/CommitsView/CommitsView.module.scss)
- [web/src/components/CommitsView/CommitsView.module.scss.d.ts](web/src/components/CommitsView/CommitsView.module.scss.d.ts)
- [web/src/components/CommitsView/CommitsView.tsx](web/src/components/CommitsView/CommitsView.tsx)
- [web/src/components/DiffViewer/DiffViewer.module.scss](web/src/components/DiffViewer/DiffViewer.module.scss)
- [web/src/components/DiffViewer/DiffViewer.module.scss.d.ts](web/src/components/DiffViewer/DiffViewer.module.scss.d.ts)
- [web/src/components/DiffViewer/DiffViewer.tsx](web/src/components/DiffViewer/DiffViewer.tsx)
- [web/src/components/DiffViewer/DiffViewerUtils.tsx](web/src/components/DiffViewer/DiffViewerUtils.tsx)
- [web/src/components/DiffViewer/usePullReqComments.tsx](web/src/components/DiffViewer/usePullReqComments.tsx)
- [web/src/components/Editor/Editor.module.scss](web/src/components/Editor/Editor.module.scss)
- [web/src/components/Editor/Editor.tsx](web/src/components/Editor/Editor.tsx)
- [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.module.scss](web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.module.scss)
- [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.module.scss.d.ts](web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.module.scss.d.ts)
- [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx](web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx)
- [web/src/components/MarkdownViewer/MarkdownViewer.module.scss](web/src/components/MarkdownViewer/MarkdownViewer.module.scss)
- [web/src/components/MarkdownViewer/MarkdownViewer.module.scss.d.ts](web/src/components/MarkdownViewer/MarkdownViewer.module.scss.d.ts)
- [web/src/components/MarkdownViewer/MarkdownViewer.tsx](web/src/components/MarkdownViewer/MarkdownViewer.tsx)
- [web/src/hooks/useIsSidebarExpanded.ts](web/src/hooks/useIsSidebarExpanded.ts)
- [web/src/pages/Compare/Compare.module.scss](web/src/pages/Compare/Compare.module.scss)
- [web/src/pages/Compare/Compare.module.scss.d.ts](web/src/pages/Compare/Compare.module.scss.d.ts)
- [web/src/pages/Compare/Compare.tsx](web/src/pages/Compare/Compare.tsx)
- [web/src/pages/PullRequest/Conversation/Conversation.module.scss](web/src/pages/PullRequest/Conversation/Conversation.module.scss)
- [web/src/pages/PullRequest/Conversation/Conversation.module.scss.d.ts](web/src/pages/PullRequest/Conversation/Conversation.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/Conversation.tsx](web/src/pages/PullRequest/Conversation/Conversation.tsx)
- [web/src/pages/PullRequest/Conversation/DescriptionBox.tsx](web/src/pages/PullRequest/Conversation/DescriptionBox.tsx)
- [web/src/pages/PullRequest/PullRequest.tsx](web/src/pages/PullRequest/PullRequest.tsx)
- [web/src/pages/PullRequest/PullRequestCommits/PullRequestCommits.tsx](web/src/pages/PullRequest/PullRequestCommits/PullRequestCommits.tsx)
- [web/src/pages/PullRequest/useGetPullRequestInfo.ts](web/src/pages/PullRequest/useGetPullRequestInfo.ts)
- [web/src/pages/Repository/RepositoryContent/FileContent/GitBlame.module.scss](web/src/pages/Repository/RepositoryContent/FileContent/GitBlame.module.scss)
- [web/src/pages/Repository/RepositoryContent/FileContent/GitBlame.tsx](web/src/pages/Repository/RepositoryContent/FileContent/GitBlame.tsx)
- [web/src/pages/RepositoryCommit/RepositoryCommit.tsx](web/src/pages/RepositoryCommit/RepositoryCommit.tsx)
- [web/src/pages/Search/Search.tsx](web/src/pages/Search/Search.tsx)
- [web/src/utils/utils.scss](web/src/utils/utils.scss)

</details>



## Purpose and Scope

This page documents the diff viewing and inline commenting system used for code review in Pull Requests. It covers the rendering of file diffs, syntax highlighting, inline comment creation, comment threading, and performance optimizations for large diffs.

For information about the Pull Request page structure and tabs, see [Pull Request UI Components](#2.3). For the overall Pull Request lifecycle and merge process, see [Pull Request Lifecycle and State Management](#2.2).

---

## System Architecture

The diff viewer system consists of several interconnected components that work together to provide a comprehensive code review experience.

```mermaid
graph TB
    Changes["Changes Component<br/>web/src/components/Changes/Changes.tsx"]
    DiffViewer["DiffViewer Component<br/>web/src/components/DiffViewer/DiffViewer.tsx"]
    usePullReqComments["usePullReqComments Hook<br/>web/src/components/DiffViewer/usePullReqComments.tsx"]
    CommentBox["CommentBox Component<br/>web/src/components/CommentBox/CommentBox.tsx"]
    DiffViewerUtils["DiffViewerUtils<br/>Diff2Html parsing & utilities"]
    InViewRenderer["InViewDiffBlockRenderer<br/>Off-screen optimization"]
    
    API["/api/v1/repos/{repo}/+/diff<br/>/api/v1/repos/{repo}/+/pullreq/{id}/comments"]
    Activities["TypesPullReqActivity[]<br/>Comment data"]
    
    Changes -->|"Fetches raw diff"| API
    Changes -->|"Parses with Diff2Html"| DiffViewerUtils
    Changes -->|"Renders blocks"| InViewRenderer
    InViewRenderer -->|"Wraps each"| DiffViewer
    
    DiffViewer -->|"Uses"| usePullReqComments
    usePullReqComments -->|"Fetches activities"| Activities
    usePullReqComments -->|"Renders threads"| CommentBox
    usePullReqComments -->|"POST/PATCH/DELETE"| API
    
    CommentBox -->|"Markdown editor"| MarkdownEditorWithPreview["MarkdownEditorWithPreview"]
    CommentBox -->|"Displays"| MarkdownViewer["MarkdownViewer"]
```

**Sources:** 
- [web/src/components/Changes/Changes.tsx:92-150]()
- [web/src/components/DiffViewer/DiffViewer.tsx:85-161]()
- [web/src/components/DiffViewer/usePullReqComments.tsx:64-73]()
- [web/src/components/CommentBox/CommentBox.tsx:109-135]()

---

## Component Responsibilities

| Component | File Path | Primary Responsibilities |
|-----------|-----------|-------------------------|
| `Changes` | [web/src/components/Changes/Changes.tsx]() | Fetches diff from API, parses with Diff2Html, manages view configuration, renders diff blocks. |
| `DiffViewer` | [web/src/components/DiffViewer/DiffViewer.tsx]() | Renders individual file diff, manages collapse/expand, file viewed state, full diff loading. |
| `usePullReqComments` | [web/src/components/DiffViewer/usePullReqComments.tsx]() | Manages comment state, handles line selection, creates/updates/deletes comments, attaches comment threads to DOM. |
| `CommentBox` | [web/src/components/CommentBox/CommentBox.tsx]() | Reusable comment thread UI, markdown editing, reply functionality, status management. |
| `MarkdownViewer` | [web/src/components/MarkdownViewer/MarkdownViewer.tsx]() | Renders markdown content, handles user mentions via AST manipulation, and intercepts link clicks. |

**Sources:** [web/src/components/Changes/Changes.tsx:92-109](), [web/src/components/DiffViewer/DiffViewer.tsx:85-100](), [web/src/components/DiffViewer/usePullReqComments.tsx:64-73](), [web/src/components/CommentBox/CommentBox.tsx:77-107](), [web/src/components/MarkdownViewer/MarkdownViewer.tsx:53-62]()

---

## Diff Rendering Pipeline

The system transforms raw Git diffs into interactive, syntax-highlighted UI components through multiple stages.

```mermaid
sequenceDiagram
    participant API as Diff API
    participant Changes as Changes Component
    participant Diff2Html as Diff2Html Parser
    participant DiffViewer as DiffViewer
    participant Diff2HtmlUI as Diff2HtmlUI Renderer
    participant DOM as Browser DOM
    
    Changes->>API: GET /repos/{path}/+/diff/{refs}
    API-->>Changes: Raw unified diff string
    
    Changes->>Diff2Html: parse(rawDiff, DIFF2HTML_CONFIG)
    Diff2Html-->>Changes: DiffFileEntry[]
    
    Note over Changes: Groups diffs into blocks<br/>for lazy rendering
    
    Changes->>DiffViewer: Render each diff
    
    DiffViewer->>Diff2HtmlUI: new Diff2HtmlUI(contentRef, [diff])
    Diff2HtmlUI->>DOM: Insert HTML tables
    
    Note over DOM: Side-by-side: 2 tables<br/>Line-by-line: 1 table
    
    DiffViewer->>DOM: Attach comment threads<br/>Add line number annotations
```

**Sources:** [web/src/components/Changes/Changes.tsx:122-146](), [web/src/components/DiffViewer/DiffViewer.tsx:263-284]()

---

## Diff Configuration and Parsing

The `DIFF2HTML_CONFIG` object defines how diffs are parsed and rendered, including custom HTML templates for line numbers and diff structure.

**Key Configuration:**
- [web/src/components/DiffViewer/DiffViewerUtils.tsx:78-161]()

```typescript
// Key settings in web/src/components/DiffViewer/DiffViewerUtils.tsx
export const DIFF2HTML_CONFIG = {
  outputFormat: 'side-by-side',
  drawFileList: false,
  matching: 'lines',
  synchronisedScroll: true,
  highlight: true,
  compiledTemplates: {
    'generic-line': HoganJsUtils.compile(`...`), // Includes annotation-for-line span
    'side-by-side-file-diff': HoganJsUtils.compile(`...`),
    'line-by-line-file-diff': HoganJsUtils.compile(`...`)
  }
}
```

**DiffFileEntry Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `filePath` | string | Path of the file being diffed |
| `addedLines` | number | Count of added lines |
| `deletedLines` | number | Count of deleted lines |
| `isBinary` | boolean | Whether file is binary |
| `isDeleted` | boolean | Whether file was deleted |
| `checksumAfter` | string | Checksum for tracking viewed state |

**Sources:** [web/src/components/DiffViewer/DiffViewerUtils.tsx:78-161](), [web/src/utils/types.ts]()

---

## Inline Comment System Architecture

The inline comment system allows reviewers to select specific lines in a diff and add threaded comments.

```mermaid
graph TB
    subgraph "User Interaction"
        LineNumber["Line number<br/>hover/click"]
        AnnotationBtn["+ annotation button"]
        SelectoTool["Selecto.js<br/>multi-line selection"]
    end
    
    subgraph "Comment Creation Flow"
        LineNumber --> AnnotationBtn
        AnnotationBtn --> SelectoTool
        SelectoTool --> HandleAddComment["handleAddComment()<br/>Creates new comment thread"]
        HandleAddComment --> InsertCommentRow["Insert <tr> with CommentBox<br/>into diff table"]
    end
    
    subgraph "Comment State Management"
        Comments["Map<lineNumber, DiffCommentItem>"]
        Activities["TypesPullReqActivity[]<br/>from API"]
        
        Activities --> ParseComments["activitiesToDiffCommentItems()"]
        ParseComments --> Comments
        Comments --> RenderComments["attachAllCommentThreads()"]
    end
    
    subgraph "Comment Actions"
        CommentAPI["/api/v1/repos/{repo}/+/pullreq/{id}/comments"]
        
        RenderComments --> CommentBoxUI["CommentBox renders inline"]
        CommentBoxUI --> SaveComment["POST comment"]
        CommentBoxUI --> UpdateComment["PATCH comment/{id}"]
        CommentBoxUI --> DeleteComment["DELETE comment/{id}"]
        
        SaveComment --> CommentAPI
        UpdateComment --> CommentAPI
        DeleteComment --> CommentAPI
    end
    
    InsertCommentRow --> CommentBoxUI
```

**Sources:** [web/src/components/DiffViewer/usePullReqComments.tsx:115-380]()

---

## Comment Data Model

Comments are represented as `DiffCommentItem` objects that contain both the comment data and positioning information.

```typescript
// DiffCommentItem structure in web/src/components/DiffViewer/DiffViewerUtils.tsx
export interface DiffCommentItem<T = Unknown> {
  inner: T
  left: boolean
  right: boolean
  lineNumberStart: number
  lineNumberEnd: number
  span: number
  commentItems: CommentItem<T>[]
  filePath: string
  codeBlockContent?: string
  destroy: (() => void) | undefined
}
```

**Comment Positioning in `TypesPullReqActivity`:**
The backend payload includes `code_comment` metadata such as `path`, `line_new`, `line_old`, and `span`.

**Sources:** [web/src/components/DiffViewer/DiffViewerUtils.tsx:64-76](), [web/src/services/code.ts]()

---

## Performance Optimizations

The diff viewer implements several strategies to handle large PRs with many files and comments.

### 1. Block-Based Lazy Rendering
Diffs are grouped into blocks and only rendered when in or near viewport using `InViewDiffBlockRenderer`.
[web/src/components/Changes/Changes.tsx:150-154]()

### 2. Content Serialization
When diffs scroll off-screen, their HTML is serialized to text to reduce DOM node count.
[web/src/components/DiffViewer/DiffViewer.tsx:320-368]()

### 3. Request Idle Callback Task Pool
Heavy rendering operations are scheduled during browser idle time using `createRequestIdleCallbackTaskPool`.
[web/src/components/Changes/Changes.tsx:55]()

### 4. Memorized State
Component internal states (collapsed, useFullDiff) are preserved in a `Map` to survive virtualization.
[web/src/components/DiffViewer/DiffViewer.tsx:157-160]()

**Sources:** [web/src/components/Changes/Changes.tsx:150-154](), [web/src/components/DiffViewer/DiffViewer.tsx:157-160](), [web/src/components/DiffViewer/DiffViewer.tsx:320-368]()

---

## Markdown Editor Integration

Comments support rich markdown formatting through the `MarkdownEditorWithPreview` component.

**Features:**
- **Toolbar Actions:** Supports Header, Bold, Italic, Upload, and Code Block [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx:62-71]().
- **Mentions:** Intercepts `@[mailto:email](email)` patterns in the AST to display safe display names [web/src/components/MarkdownViewer/MarkdownViewer.tsx:91-150]().
- **Suggestions:** Supports `SUGGESTION` toolbar action when a `suggestionBlock` is provided [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx:202-204]().
- **File Uploads:** Handles file drops and pastes via `handleUpload` [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx:49]().

**Sources:** [web/src/components/MarkdownEditorWithPreview/MarkdownEditorWithPreview.tsx:62-215](), [web/src/components/MarkdownViewer/MarkdownViewer.tsx:91-150](), [web/src/components/CommentBox/CommentBox.tsx:318-391]()

---

## File Viewed Tracking

Users can mark files as "viewed" to track review progress. This state is persisted per file and PR.

**Implementation:**
[web/src/components/DiffViewer/DiffViewer.tsx:104-109]()

```typescript
const viewedPath = useMemo(
  () => `/api/v1/repos/${repoMetadata.path}/+/pullreq/${pullReqMetadata?.number}/file-views`,
  [repoMetadata.path, pullReqMetadata?.number]
)
const { mutate: markViewed } = useMutate({ verb: 'PUT', path: viewedPath })
const { mutate: unmarkViewed } = useMutate({ verb: 'DELETE', path: ({ filePath }) => `${viewedPath}/${filePath}` })
```

**Visual Indicators:**
- Checkbox in diff header [web/src/components/DiffViewer/DiffViewer.tsx:28]().
- Badge indicating file has changed since last view [web/src/components/DiffViewer/DiffViewer.tsx:131-137]().

**Sources:** [web/src/components/DiffViewer/DiffViewer.tsx:104-137](), [web/src/components/DiffViewer/DiffViewerUtils.tsx:22]()

---

# Page: Branch Protection and Merge Process

# Branch Protection and Merge Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/execution/create.go](app/api/controller/execution/create.go)
- [app/api/controller/githook/controller.go](app/api/controller/githook/controller.go)
- [app/api/controller/githook/extender.go](app/api/controller/githook/extender.go)
- [app/api/controller/githook/git.go](app/api/controller/githook/git.go)
- [app/api/controller/githook/post_receive.go](app/api/controller/githook/post_receive.go)
- [app/api/controller/githook/pre_receive.go](app/api/controller/githook/pre_receive.go)
- [app/api/controller/githook/pre_receive_process.go](app/api/controller/githook/pre_receive_process.go)
- [app/api/controller/githook/pre_receive_scan_secrets.go](app/api/controller/githook/pre_receive_scan_secrets.go)
- [app/api/controller/githook/print.go](app/api/controller/githook/print.go)
- [app/api/controller/githook/update.go](app/api/controller/githook/update.go)
- [app/api/controller/githook/wire.go](app/api/controller/githook/wire.go)
- [app/api/controller/repo/list_branches.go](app/api/controller/repo/list_branches.go)
- [app/api/controller/repo/list_commit_tags.go](app/api/controller/repo/list_commit_tags.go)
- [app/api/controller/util.go](app/api/controller/util.go)
- [app/services/protection/repo_target.go](app/services/protection/repo_target.go)
- [app/services/protection/repo_target_test.go](app/services/protection/repo_target_test.go)
- [app/services/protection/rule_branch.go](app/services/protection/rule_branch.go)
- [app/services/protection/rule_branch_infos.go](app/services/protection/rule_branch_infos.go)
- [app/services/protection/rule_branch_test.go](app/services/protection/rule_branch_test.go)
- [app/services/protection/rule_push.go](app/services/protection/rule_push.go)
- [app/services/protection/rule_tag.go](app/services/protection/rule_tag.go)
- [app/services/protection/service.go](app/services/protection/service.go)
- [app/services/protection/service_test.go](app/services/protection/service_test.go)
- [app/services/protection/set_branch.go](app/services/protection/set_branch.go)
- [app/services/protection/set_branch_test.go](app/services/protection/set_branch_test.go)
- [app/services/protection/set_common.go](app/services/protection/set_common.go)
- [app/services/protection/set_push.go](app/services/protection/set_push.go)
- [app/services/protection/set_tag.go](app/services/protection/set_tag.go)
- [app/services/protection/verify_pullreq.go](app/services/protection/verify_pullreq.go)
- [app/services/protection/verify_pullreq_test.go](app/services/protection/verify_pullreq_test.go)
- [app/services/protection/verify_push.go](app/services/protection/verify_push.go)
- [app/services/pullreq/service_list.go](app/services/pullreq/service_list.go)
- [app/services/rules/common.go](app/services/rules/common.go)
- [app/services/rules/create.go](app/services/rules/create.go)
- [app/services/rules/delete.go](app/services/rules/delete.go)
- [app/services/rules/find.go](app/services/rules/find.go)
- [app/services/rules/list.go](app/services/rules/list.go)
- [app/services/rules/service.go](app/services/rules/service.go)
- [app/services/rules/update.go](app/services/rules/update.go)
- [app/services/rules/wire.go](app/services/rules/wire.go)
- [git/blob.go](git/blob.go)
- [git/commit.go](git/commit.go)
- [git/hook/cli_core.go](git/hook/cli_core.go)
- [git/interface.go](git/interface.go)
- [git/mapping.go](git/mapping.go)
- [git/parser/lfs_pointers.go](git/parser/lfs_pointers.go)
- [git/pre_receive_pre_processor.go](git/pre_receive_pre_processor.go)
- [types/git.go](types/git.go)
- [types/rule.go](types/rule.go)

</details>



This document covers the branch protection and merge process system in Harness Gitness, which controls when and how pull requests can be merged into protected branches. The system validates pull requests against configurable protection rules, enforces review requirements, manages merge conflicts, and executes Git merge operations with support for multiple merge strategies.

For information about the pull request data model and lifecycle, see page 2.1. For details about the pull request UI components, see page 2.3. For information about code reviews and approvals, see page 2.6.

## Overview

The branch protection and merge process system consists of several interconnected components:

- **Protection Rules Engine** (`app/services/protection/`): Validates merge eligibility against configurable branch protection rules. It implements the `MergeVerifier` interface [app/services/protection/verify_pullreq.go:33-36]().
- **Merge Controller** (`pullreq.Controller.Merge`): Orchestrates the merge process with dry-run capabilities, rule enforcement, and conflict detection [app/api/controller/pullreq/merge.go:128]().
- **Merge Methods** (`enum.MergeMethod`): Supports four Git merge strategies - merge, squash, rebase, and fast-forward [types/pullreq.go:79-100]().
- **Rule Bypass System**: Allows authorized users to bypass protection rules with a full audit trail [app/services/protection/rule_branch.go:30-59]().
- **Frontend Actions Interface** (`PullRequestActionsBox`): Provides user controls for selecting merge methods, handling rule violations, and executing merges.
- **Merge Status Tracking**: Maintains separate merge and rebase check status with conflict file tracking [types/pullreq.go:63-66]().

Sources: [app/api/controller/pullreq/merge.go:128-200](), [app/services/protection/verify_pullreq.go:33-36](), [types/pullreq.go:52-124](), [app/services/protection/rule_branch.go:30-59]()

## Core Data Models

### Pull Request Merge State

The `PullReq` type tracks merge-related state in the `types` package [types/pullreq.go:25](). Key fields include:

- `MergeCheckStatus` - Status of merge operation (mergeable, conflict, unchecked) [types/pullreq.go:63]().
- `MergeConflicts` - List of files with conflicts for merge/squash methods [types/pullreq.go:64]().
- `RebaseCheckStatus` - Status of rebase operation [types/pullreq.go:65]().
- `RebaseConflicts` - List of files with conflicts for rebase method [types/pullreq.go:66]().
- `MergeMethod` - The method used to merge (merge, squash, rebase, fast-forward) [types/pullreq.go:56]().
- `MergeViolationsBypassed` - Whether protection rules were bypassed [types/pullreq.go:57]().
- `MergeTargetSHA` - SHA of target branch at merge time [types/pullreq.go:59]().
- `MergeBaseSHA` - Common ancestor SHA between source and target [types/pullreq.go:60]().

The system tracks merge and rebase status separately because they have different conflict detection requirements. Rebase must check each commit individually, while merge/squash check the overall diff [types/pullreq.go:79-100]().

### Merge Input Parameters

The `MergeInput` structure in the `pullreq` controller defines parameters for merge operations [app/api/controller/pullreq/merge.go:46-57]():

- `Method` - Merge strategy to use (merge, squash, rebase, fast-forward).
- `SourceSHA` - Expected SHA of source branch (prevents race conditions).
- `Title` - Custom commit title (not used for rebase/fast-forward).
- `Message` - Custom commit message (not used for rebase/fast-forward).
- `DeleteSourceBranch` - Whether to delete source branch after merge.
- `BypassRules` - Whether to bypass protection rules (requires permission).
- `DryRun` - Test merge without creating commits.
- `DryRunRules` - Check rules without testing merge.

The `sanitize()` method validates the input, ensuring the method is supported and commit customization isn't used with rebase/fast-forward methods [app/api/controller/pullreq/merge.go:59-89]().

Sources: [types/pullreq.go:52-100](), [app/api/controller/pullreq/merge.go:46-89]()

## Protection Rule Engine

The protection system is managed by the `Manager` class [app/services/protection/service.go:72-76](), which registers different rule types such as `branch`, `tag`, and `push` [app/services/protection/service.go:112-121]().

### Branch Protection (`rule_branch.go`)
The `Branch` struct implements protection rules for the `TypeBranch` rule type [app/services/protection/rule_branch.go:26-33](). It aggregates several definitions:
- `Bypass`: Defines who can bypass rules [app/services/protection/rule_branch.go:30]().
- `PullReq`: Defines requirements for merging PRs (approvals, status checks) [app/services/protection/rule_branch.go:31]().
- `Lifecycle`: Defines branch lifecycle rules (creation, deletion, update) [app/services/protection/rule_branch.go:32]().

### MergeVerifier Interface
The `MergeVerifier` interface is the core of PR validation [app/services/protection/verify_pullreq.go:33-36]():
- `MergeVerify`: Validates if a PR can be merged based on reviewers, checks, and code owners [app/services/protection/verify_pullreq.go:34]().
- `RequiredChecks`: Returns a list of mandatory status check identifiers [app/services/protection/verify_pullreq.go:35]().

### System Component Architecture

```mermaid
graph TB
    subgraph "API Layer"
        MC["pullreq.Controller.Merge"]
        GHC["githook.Controller.PreReceive"]
    end
    
    subgraph "Protection Engine"
        PM["protection.Manager"]
        BR["protection.Branch"]
        PR["protection.DefPullReq"]
        MV["MergeVerifier Interface"]
    end
    
    subgraph "Git Layer"
        GI["git.Interface"]
        PP["ProcessPreReceiveObjects"]
    end
    
    MC --> PM
    GHC --> PM
    PM --> BR
    BR --> PR
    PR -- implements --> MV
    MC --> GI
    GHC --> GI
    GI --> PP
```

Sources: [app/services/protection/service.go:72-121](), [app/services/protection/rule_branch.go:26-40](), [app/services/protection/verify_pullreq.go:33-141](), [app/api/controller/githook/pre_receive.go:42-191]()

## Merge Execution Pipeline

### Complete Merge Flow

The `Merge` function in the PR controller follows a strict execution pipeline [app/api/controller/pullreq/merge.go:128]():

1.  **Access Check**: Verifies user has `repo.push` permission (or `repo.view` for dry-runs) [app/api/controller/pullreq/merge.go:139-147]().
2.  **Concurrency Locking**: Acquires a PR-level lock using `locker.LockPR` to prevent race conditions during the merge [app/api/controller/pullreq/merge.go:160-170]().
3.  **State Validation**: Ensures the PR is open, not already merged, and the provided `SourceSHA` is the latest [app/api/controller/pullreq/merge.go:177-188]().
4.  **Rule Verification**: Calls `protectionManager.ListRepoRules` and `MergeVerify` to check for violations [app/api/controller/pullreq/merge.go:247-279]().
5.  **Git Execution**: If validation passes, calls `git.Interface.Merge` to perform the actual Git operation [app/api/controller/pullreq/merge.go:504-530]().
6.  **Post-Merge Actions**: Updates the PR state to `Merged`, creates activity logs, and optionally deletes the source branch [app/api/controller/pullreq/merge.go:548-615]().

### Merge and Git Hooks Integration

```mermaid
sequenceDiagram
    participant API as "pullreq.Controller.Merge"
    participant PM as "protection.Manager"
    participant Git as "git.Interface"
    participant Hook as "githook.Controller.PreReceive"
    
    API->>PM: MergeVerify(PR, Method, Actor)
    PM-->>API: MergeVerifyOutput, RuleViolations
    
    Note over API: If validation passes and not DryRun
    
    API->>Git: Merge(targetBranch, sourceSHA, method)
    Git->>Hook: Trigger Pre-Receive Hook
    
    Hook->>PM: ListRepoRules(repoID)
    Hook->>Hook: checkPushProtection()
    Hook->>Hook: scanSecrets()
    Hook-->>Git: Hook.Output (Success/Error)
    
    Git-->>API: MergeOutput (SHA, ConflictFiles)
    
    Note over API: Update PR State in DB
```

Sources: [app/api/controller/pullreq/merge.go:128-652](), [app/api/controller/githook/pre_receive.go:42-191](), [app/api/controller/githook/pre_receive_scan_secrets.go:36-64]()

## Push Protection and Git Hooks

The `githook.Controller` handles logic during Git operations like `git push` or internal merges [app/api/controller/githook/controller.go]().

### Pre-Receive Logic (`pre_receive.go`)
The `PreReceive` hook is critical for enforcing branch protection during direct pushes and merges [app/api/controller/githook/pre_receive.go:42]():
- **Secret Scanning**: Scans incoming commits for secrets using `scanSecrets` [app/api/controller/githook/pre_receive_scan_secrets.go:36-64]().
- **Reference Validation**: Blocks deletion of the default branch [app/api/controller/githook/pre_receive.go:112-116]().
- **Object Processing**: Uses `processObjects` which calls `git.Interface.ProcessPreReceiveObjects` to check for file size limits and committer mismatches [app/api/controller/githook/pre_receive_process.go:31-92]().
- **Rule Enforcement**: Calls `checkRefRules` to validate branch/tag protection rules against the update [app/api/controller/githook/pre_receive.go:163-169]().

### Post-Receive Logic (`post_receive.go`)
The `PostReceive` hook handles asynchronous updates after a successful Git operation [app/api/controller/githook/post_receive.go:59]():
- **Event Reporting**: Triggers `BranchCreated`, `BranchUpdated`, or `TagCreated` events [app/api/controller/githook/post_receive.go:142-213]().
- **PR Messaging**: Notifies users about related PRs in the Git CLI output [app/api/controller/githook/post_receive.go:95]().
- **Audit Logging**: Logs force pushes and other sensitive operations [app/api/controller/githook/post_receive.go:102]().

Sources: [app/api/controller/githook/pre_receive.go:42-191](), [app/api/controller/githook/post_receive.go:59-112](), [app/api/controller/githook/pre_receive_process.go:31-156](), [app/api/controller/githook/pre_receive_scan_secrets.go:36-150]()

## Merge Strategies and Conflict Handling

### Supported Strategies
Gitness supports multiple merge methods through the `git.Interface` [git/interface.go:111]():
- **Merge**: Standard merge commit.
- **Squash**: Combines all source commits into a single commit on the target branch.
- **Rebase**: Replays source commits on top of the target branch.
- **Fast-Forward**: Updates the target branch pointer to the source branch SHA if no divergence exists.

### Conflict Detection
Conflicts are detected during the merge execution or dry-run [app/api/controller/pullreq/merge.go:532-545](). If `git.Merge` returns `ConflictFiles`, the PR is updated with `MergeCheckStatusConflict` and the list of files is stored [types/pullreq.go:79-88]().

Sources: [git/interface.go:111](), [app/api/controller/pullreq/merge.go:532-545](), [types/pullreq.go:79-100]()

---

# Page: Review System and Approvals

# Review System and Approvals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/check/check_report.go](app/api/controller/check/check_report.go)
- [app/api/controller/check/check_report_test.go](app/api/controller/check/check_report_test.go)
- [app/api/controller/check/controller.go](app/api/controller/check/controller.go)
- [app/api/controller/check/wire.go](app/api/controller/check/wire.go)
- [app/api/controller/pullreq/codeowner.go](app/api/controller/pullreq/codeowner.go)
- [app/api/controller/pullreq/review_submit.go](app/api/controller/pullreq/review_submit.go)
- [app/api/controller/pullreq/review_submit_test.go](app/api/controller/pullreq/review_submit_test.go)
- [app/api/controller/pullreq/reviewer_add.go](app/api/controller/pullreq/reviewer_add.go)
- [app/api/controller/pullreq/reviewer_delete.go](app/api/controller/pullreq/reviewer_delete.go)
- [app/api/handler/pullreq/review_submit.go](app/api/handler/pullreq/review_submit.go)
- [app/api/usererror/translate.go](app/api/usererror/translate.go)
- [app/api/usererror/usererror.go](app/api/usererror/usererror.go)
- [app/api/usererror/usererror_test.go](app/api/usererror/usererror_test.go)
- [app/services/codeowners/service.go](app/services/codeowners/service.go)
- [app/services/codeowners/service_test.go](app/services/codeowners/service_test.go)
- [app/store/database/check.go](app/store/database/check.go)
- [app/store/database/migrate/postgres/0186.down.sql](app/store/database/migrate/postgres/0186.down.sql)
- [app/store/database/migrate/postgres/0186.up.sql](app/store/database/migrate/postgres/0186.up.sql)
- [app/store/database/migrate/sqlite/0186.down.sql](app/store/database/migrate/sqlite/0186.down.sql)
- [app/store/database/migrate/sqlite/0186.up.sql](app/store/database/migrate/sqlite/0186.up.sql)
- [errors/status.go](errors/status.go)
- [errors/status_test.go](errors/status_test.go)
- [git/api/commit.go](git/api/commit.go)
- [git/api/ref.go](git/api/ref.go)
- [git/api/rev.go](git/api/rev.go)
- [git/command/error.go](git/command/error.go)
- [git/command/error_test.go](git/command/error_test.go)
- [git/hook/refupdate.go](git/hook/refupdate.go)
- [git/push_remote.go](git/push_remote.go)
- [git/sharedrepo/sharedrepo.go](git/sharedrepo/sharedrepo.go)
- [mocks/store/pullreq_review_store.go](mocks/store/pullreq_review_store.go)
- [types/check.go](types/check.go)
- [types/codeowners.go](types/codeowners.go)
- [types/enum/check.go](types/enum/check.go)
- [types/enum/codeowner_violation.go](types/enum/codeowner_violation.go)
- [web/src/components/Changes/Changes.module.scss](web/src/components/Changes/Changes.module.scss)
- [web/src/components/Changes/Changes.module.scss.d.ts](web/src/components/Changes/Changes.module.scss.d.ts)
- [web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx](web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx)
- [web/src/framework/strings/stringTypes.ts](web/src/framework/strings/stringTypes.ts)
- [web/src/i18n/strings.en.yaml](web/src/i18n/strings.en.yaml)
- [web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.module.scss](web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.module.scss)
- [web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.module.scss.d.ts](web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.module.scss.d.ts)
- [web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.tsx](web/src/pages/PullRequest/CodeOwners/CodeOwnersOverview.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.module.scss](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChangesSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChangesSection.tsx)
- [web/src/pages/PullRequest/Conversation/SystemComment.tsx](web/src/pages/PullRequest/Conversation/SystemComment.tsx)
- [web/src/pages/PullRequest/PullRequestUtils.tsx](web/src/pages/PullRequest/PullRequestUtils.tsx)
- [web/src/services/code/index.tsx](web/src/services/code/index.tsx)
- [web/src/services/code/swagger.yaml](web/src/services/code/swagger.yaml)
- [web/src/utils/GitUtils.ts](web/src/utils/GitUtils.ts)
- [web/src/utils/Utils.ts](web/src/utils/Utils.ts)

</details>



## Purpose and Scope

This page documents the review and approval system for pull requests in Harness Gitness. It covers the data models for review decisions, the implementation of the code owner service, user group resolution, and the logic used to track and enforce approval requirements. For information about the merge process itself and branch protection rules, see [Branch Protection and Merge Process (2.5)](2.5). For PR lifecycle and state management, see [Pull Request Lifecycle and State Management (2.2)](2.2).

---

## Reviewer Data Model

### Reviewer Types

The system supports multiple types of reviewers, which determine how they were added to the PR and how their approvals are weighted.

| Reviewer Type | Enum Value | Description |
|---------------|------------|-------------|
| Assigned | `assigned` | Manually assigned by PR author or maintainers |
| Requested | `requested` | Review explicitly requested from a user |
| Self-Assigned | `self_assigned` | Reviewer added themselves to the PR |
| Code Owners | `code_owners` | Automatically assigned based on `CODEOWNERS` file |
| Default Reviewers | `default` | Automatically assigned based on protection rules |

**Sources:** [web/src/services/code/index.tsx:203-203](), [app/services/codeowners/service.go:182-186]()

### Review Decision States

Each reviewer provides a decision that transitions the review state.

```mermaid
stateDiagram-v2
    [*] --> pending: Reviewer Added
    pending --> approved: Approve
    pending --> changereq: Request Changes
    pending --> reviewed: Comment Without Decision
    approved --> changereq: Request Changes
    changereq --> approved: Approve
    reviewed --> approved: Approve
    reviewed --> changereq: Request Changes
```

| Decision State | Enum Value | Impact on Merge |
|----------------|------------|-----------------|
| Pending | `pending` | No approval given yet |
| Approved | `approved` | Counts toward approval requirements |
| Change Requested | `changereq` | Blocks merge unless bypassed |
| Reviewed | `reviewed` | Commented but no explicit approval/rejection |

**Sources:** [web/src/services/code/index.tsx:201-201](), [app/services/codeowners/service.go:182-186]()

---

## Code Owner Service

The `codeowners.Service` is responsible for parsing ownership files and evaluating which users or groups must approve a PR based on the files changed.

### CODEOWNERS File Implementation
The service searches for a `CODEOWNERS` file in the repository at specific paths (e.g., `.harness/CODEOWNERS`, `CODEOWNERS`, or `.github/CODEOWNERS`).

- **Maximum File Size:** The service enforces a limit of 4MB for the `CODEOWNERS` file [app/services/codeowners/service.go:43-43]().
- **Parsing:** It uses `bufio.Scanner` to process the file line-by-line [app/services/codeowners/service.go:232-234](). Lines starting with `#` or empty lines are skipped [app/services/codeowners/service.go:237-240]().
- **Pattern Matching:** It uses the `doublestar` library to match file patterns against the repository structure [app/services/codeowners/service.go:34-34]().

### User Group Resolution
Code owners can be specified using the `@` prefix to indicate a user group [app/services/codeowners/service.go:45-45](). The `usergroup.Resolver` is used to expand these groups into individual members during evaluation [app/services/codeowners/service.go:134-134]().

**Sources:** [app/services/codeowners/service.go:129-162](), [app/services/codeowners/service.go:205-227]()

---

## Review Submission and Tracking

### Review Submission Flow

Review decisions are submitted via the UI, which interacts with the PR state and review APIs.

```mermaid
sequenceDiagram
    participant UI as ReviewSplitButton
    participant API as POST /api/v1/repos/{path}/+/pullreq/{num}/reviews
    participant Controller as pullreq.Controller
    participant ReviewerStore as reviewerStore
    
    UI->>API: submitReview({decision, sha})
    API->>Controller: ReviewSubmit()
    
    Controller->>ReviewerStore: UpdateLatestReview()
    Note over ReviewerStore: Updates reviewer.review_decision<br/>and reviewer.sha
    
    Controller->>API: Success
    API->>UI: Update UI State
```

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:136-139](), [web/src/services/code/index.tsx:190-190]()

### System Activities
When a review is submitted or a reviewer is added, the system generates a `TypesPullReqActivity` with a specific `EnumPullReqActivityType` such as `review-submit` or `reviewer-add` [web/src/services/code/index.tsx:190-191](). These are rendered in the conversation timeline via the `SystemComment` component [web/src/pages/PullRequest/Conversation/SystemComment.tsx:153-190]().

**Sources:** [web/src/services/code/index.tsx:182-198](), [web/src/pages/PullRequest/Conversation/SystemComment.tsx:126-153]()

---

## Approval Tracking Logic

### Merge Check Status
The system maintains a `merge_check_status` on the pull request metadata to track if the PR is currently mergeable based on approvals and checks.

| Status | Code Symbol | Description |
|--------|-------------|-------------|
| Mergeable | `MergeCheckStatus.MERGEABLE` | All approval and check requirements met |
| Conflict | `MergeCheckStatus.CONFLICT` | Git merge conflicts exist |
| Unchecked | `MergeCheckStatus.UNCHECKED` | Requirements have not been evaluated yet |

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:153-164](), [web/src/utils/Utils.ts:67-67]()

### Approval Counting and Status Display
The `ChangesSection` component aggregates review data to display the status of approvals, including code owners and default reviewers.

- **Outdated Reviews:** The system checks if a review was performed on an older SHA compared to the current source SHA [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChangesSection.tsx:107-107]().
- **Rule Violations:** The `PullRequestActionsBox` tracks `ruleViolation` states, which are updated via `dryMerge` calls [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:132-135]().
- **Bypass Logic:** If rules are violated but the user has bypass permissions, the system allows the merge to proceed while logging the bypass [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:135-135]().

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/ChangesSection.tsx:77-134](), [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:183-195]()

---

## UI Components

### ReviewSplitButton
Located in the PR "Files Changed" tab, this button allows users to submit their review decision. It supports actions defined by `EnumPullReqReviewDecision`.

**Sources:** [web/src/services/code/index.tsx:201-201]()

### PullRequestActionsBox
The primary container for PR status and merge actions. It reflects the aggregate state of approvals, CI checks, and rule violations.

- **Status Colors:** The box changes color based on the PR state: `.primary` (green) for mergeable, `.merged` (purple), `.error`/`.ruleViolation` (red), `.draft` (orange), and `.closed` (grey) [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss:24-55]().
- **Merge Strategy:** Supports `merge`, `squash`, `rebase`, and `fast-forward` strategies [web/src/services/code/index.tsx:170-170]().

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:100-150](), [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss:17-146]()

### Checks System
The review system integrates with the CI status via `EnumCheckStatus`. The UI surfaces whether all required checks passed or if some are failing/pending.

| Check Status | Enum Value |
|--------------|------------|
| Success | `success` |
| Failure | `failure` |
| Running | `running` |
| Pending | `pending` |
| Error | `error` |

**Sources:** [web/src/services/code/index.tsx:27-27](), [web/src/framework/strings/stringTypes.ts:130-142]()

---

## String Localization

Approval-related strings are managed in `strings.en.yaml` and mapped via `stringTypes.ts`.

| Key | Value |
|-----|-------|
| `approve` | Approve |
| `approved` | Approved |
| `changesRequested` | Changes Requested |
| `codeOwner.title` | Code Owners |
| `checkSection.allReqChecksPassed` | All required checks have passed |

**Sources:** [web/src/i18n/strings.en.yaml:506-509](), [web/src/framework/strings/stringTypes.ts:39-41](), [web/src/framework/strings/stringTypes.ts:131-131]()

---

# Page: Repository Management

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



The Repository Management system in Gitness provides the core infrastructure for organizing, creating, and browsing Git repositories. It handles the hierarchical organization of repositories within spaces, manages metadata, and provides the primary interface for repository lifecycles.

## Sub-pages
- [Repository Data Model and Storage](#3.1) — Document the repository data model, storage layer, and database schema for repositories and related entities. Cover `types/repo.go`, `RepoStore`, space hierarchy, soft deletion, fork tracking, and the Git interface abstraction.
- [Repository Listing and Creation UI](#3.2) — Explain the repository listing page, including filtering, sorting, import progress tracking, and SSE updates. Cover `RepositoriesListing`, `NewRepoModalButton`, `SpaceSelector`, and the home/sign-in pages.
- [Repository Content Browsing](#3.3) — Detail the folder content view, file browsing, lazy loading of commit details, and Git blame functionality. Cover `FolderContent`, `FileContent`, `SourceCodeViewer`, `CommitsView`, `ContentHeader`, and the file editor.
- [Branch, Tag, and Commit Management](#3.4) — Document branch and tag management UI, divergence calculation, and commit history viewing. Cover `BranchesContent`, `TagsContent`, `RepositoryCommits`, `BranchTagSelect`, and the backend branch/tag/commit controllers.
- [Repository Import System](#3.5) — Explain the repository import functionality for pulling repositories from external SCM providers (GitHub, GitLab, etc.). Cover the importer service, provider types, linked repositories, fork sync, and the multi-repo bulk import pipeline.

## System Overview

The system is architected around a layered pattern where the frontend interacts with RESTful controllers, which in turn utilize specialized stores for database persistence and a Git abstraction layer for disk-level Git operations.

### High-Level Architecture
```mermaid
graph TB
    subgraph "Frontend Layer"
        RL["RepositoriesListing.tsx"]
        NRB["NewRepoModalButton.tsx"] 
        UGRM["useGetRepositoryMetadata"]
    end
    
    subgraph "Backend API Layer"
        RC["repo.Controller"]
        RH["repo.Handler"]
        RI["repo.Import"]
    end
    
    subgraph "Persistence Layer"
        RS["RepoStore (SQL)"]
        GI["git.Interface (Git Engine)"]
    end
    
    subgraph "Data Entities"
        T_REPO["types.Repository"]
        T_CORE["types.RepositoryCore"]
    end
    
    RL --> RH
    NRB --> RH
    RH --> RC
    RI --> RC
    RC --> RS
    RC --> GI
    RS --> T_REPO
    T_REPO --> T_CORE
```
Sources: [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:148-165](), [app/store/database/repo.go:57-62](), [types/repo.go:42-85](), [app/api/controller/repo/create.go:72-107]()

## Repository Data Model

Repositories are represented by the `Repository` struct, which includes metadata such as identifiers, paths, descriptions, and statistics (fork counts, pull request counts). A lighter `RepositoryCore` struct is used for operations requiring only basic identity and path information.

Key attributes of a repository include:
- **Hierarchy**: Linked to a parent space via `ParentID` [types/repo.go:46]().
- **Git Identity**: Tracks the internal `GitUID` and `DefaultBranch` [types/repo.go:64-65]().
- **State Management**: Supports soft deletion via the `Deleted` timestamp and lifecycle states via `enum.RepoState` [types/repo.go:55,75]().
- **Stats**: Aggregates counts for forks and pull requests (open, merged, closed) [types/repo.go:69-73]().

For details on the database schema and storage implementation, see [Repository Data Model and Storage](#3.1).

Sources: [types/repo.go:25-35](), [types/repo.go:42-85](), [app/store/database/repo.go:64-102]()

## Repository Listing and Discovery

The primary entry point for users is the `RepositoriesListing` component. It provides a searchable, sortable table of repositories within the current space context.

- **Real-time Updates**: Uses `useSpaceSSE` to listen for `repository_import_completed` events to update the UI without manual refreshes [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:187-193]().
- **Search & Sort**: Supports server-side filtering and sorting by name, creation date, or last push [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:95-101]().
- **Contextual Scope**: Can display repositories recursively from sub-spaces using the `recursive` query parameter [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:154-164]().

For details on the listing UI and filtering logic, see [Repository Listing and Creation UI](#3.2).

Sources: [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:103-165](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:187-193](), [app/api/request/common.go:32-33]()

## Repository Creation and Import

Gitness supports creating empty repositories, initializing with templates, or importing from external providers.

- **Creation Logic**: The `repo.Controller.Create` method handles repository initialization, including Git repository creation and database persistence within a transaction [app/api/controller/repo/create.go:72-153]().
- **Import System**: The `Import` method triggers the `importer.Run` service, which handles the asynchronous migration of code and pipelines from providers like GitHub or GitLab [app/api/controller/repo/import.go:48-102]().
- **Bulk Import**: The `ImportRepositories` method in the space controller allows for importing multiple repositories into a single space in one operation [app/api/controller/space/import_repositories.go:48-135]().

For details on the import pipeline and provider adapters, see [Repository Import System](#3.5).

Sources: [app/api/controller/repo/create.go:72-153](), [app/api/controller/repo/import.go:48-102](), [app/api/controller/space/import_repositories.go:48-135]()

## Reference and Webhook Management

Repositories allow for management of Git references and external integrations via webhooks.

- **Branch and Tag Management**: Dedicated UI components like `TagsContent` provide interfaces for viewing, searching, and deleting Git references [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:47-80]().
- **Webhooks**: The `Webhooks` component allows users to configure HTTP callbacks for repository events such as pushes or pull request updates [web/src/pages/Webhooks/Webhooks.tsx:65-94]().
- **Pull Request Discovery**: The `PullRequests` page lists all PRs for a repository, supporting filtering by state (Open, Merged, Closed) and author [web/src/pages/PullRequests/PullRequests.tsx:77-157]().

For details on branch and tag operations, see [Branch, Tag, and Commit Management](#3.4). For webhook configuration, see [Webhook Management](#7.1).

Sources: [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:47-80](), [web/src/pages/Webhooks/Webhooks.tsx:65-94](), [web/src/pages/PullRequests/PullRequests.tsx:77-157]()

---

# Page: Repository Data Model and Storage

# Repository Data Model and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/purge.go](app/api/controller/repo/purge.go)
- [app/api/controller/repo/restore.go](app/api/controller/repo/restore.go)
- [app/api/controller/repo/soft_delete.go](app/api/controller/repo/soft_delete.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/controller/space/restore.go](app/api/controller/space/restore.go)
- [app/api/handler/repo/linked_sync.go](app/api/handler/repo/linked_sync.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [git/api/repo.go](git/api/repo.go)
- [git/api/repo_test.go](git/api/repo_test.go)
- [git/parser/reference_list.go](git/parser/reference_list.go)
- [git/parser/reference_list_test.go](git/parser/reference_list_test.go)
- [git/repo.go](git/repo.go)
- [git/scan_secrets.go](git/scan_secrets.go)
- [git/service.go](git/service.go)
- [git/sharedrepo/remote.go](git/sharedrepo/remote.go)
- [git/tempdir/file.go](git/tempdir/file.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)

</details>



## Purpose and Scope

This document covers the repository entity data model, database schema, storage layer implementation (`RepoStore`), space hierarchy integration, soft deletion, and the Git interface abstraction. It focuses on how repository metadata is persisted and queried in the database, and how the system abstracts Git operations.

For repository creation and import logic, see [Repository Listing and Creation UI](#3.2). For Git operations and content browsing, see [Repository Content Browsing](#3.3).

---

## Repository Entity Structure

### Core Data Types

The repository system defines three primary types to represent a repository at different layers of the application:

| Type | Purpose | Location |
|------|---------|----------|
| `types.Repository` | Complete repository entity with all metadata used across the application. | [types/repo.go:42-87]() |
| `types.RepositoryCore` | Minimal repository data for high-performance references and lookups. | [types/repo.go:25-35]() |
| `repository` (internal) | Internal database mapping struct with `db` tags for `sqlx` mapping. | [app/store/database/repo.go:64-102]() |

### Repository Fields

The `types.Repository` struct contains several field categories:

#### Identity and Hierarchy
| Field | Type | Description |
|-------|------|-------------|
| `ID` | `int64` | Primary key, auto-generated by the database. |
| `ParentID` | `int64` | Foreign key to the parent space ID. |
| `Identifier` | `string` | Human-readable unique identifier within the parent space. |
| `Path` | `string` | Full hierarchical path (computed from space path + identifier). |
| `GitUID` | `string` | Internal Git storage identifier used to locate the repo on disk. |
| `RootSpaceID` | `int64` | The ID of the top-level space in the hierarchy. |

#### Timestamps and Versioning
| Field | Type | Description |
|-------|------|-------------|
| `Version` | `int64` | Optimistic locking version counter. |
| `Created` | `int64` | Creation timestamp (Unix milliseconds). |
| `Updated` | `int64` | Last update timestamp (Unix milliseconds). |
| `Deleted` | `*int64` | Soft delete timestamp (nil if the repository is active). |
| `LastGITPush` | `int64` | Timestamp of the last successful Git push operation. |

#### Git Configuration and State
| Field | Type | Description |
|-------|------|-------------|
| `DefaultBranch` | `string` | Name of the default branch (e.g., "main"). |
| `ForkID` | `int64` | ID of the upstream repository if this is a fork; 0 otherwise. |
| `State` | `enum.RepoState` | Current lifecycle state (e.g., `Active`, `Importing`, `Migrating`). |
| `IsEmpty` | `bool` | Boolean flag indicating if the repository has any commits. |
| `Type` | `enum.RepoType` | The type of repository (e.g., `Code`, `Linked`). |

**Sources:** [types/repo.go:42-87](), [app/store/database/repo.go:64-102]()

---

## Database Schema

### Table: `repositories`

The database table uses the `repo_` prefix for all columns. The schema includes counters for pull requests and forks to avoid expensive joins during listing.

```mermaid
erDiagram
    "repositories" {
        bigint repo_id PK
        bigint repo_version
        bigint repo_parent_id FK
        text repo_uid
        text repo_description
        bigint repo_root_space_id
        text repo_root_space_identifier
        bigint repo_created_by
        bigint repo_created
        bigint repo_updated
        bigint repo_deleted
        bigint repo_last_git_push
        bigint repo_size
        bigint repo_lfs_size
        bigint repo_size_updated
        text repo_git_uid
        text repo_default_branch
        bigint repo_fork_id
        bigint repo_pullreq_seq
        int repo_num_forks
        int repo_num_pulls
        int repo_num_closed_pulls
        int repo_num_open_pulls
        int repo_num_merged_pulls
        text repo_state
        boolean repo_is_empty
        jsonb repo_tags
        text repo_type
    }
    "spaces" {
        bigint space_id PK
    }
    "repositories" }o--|| "spaces" : "repo_parent_id"
```

### Column Mapping

The internal `repository` struct in the database layer maps Go fields to database columns:

| Go Field | DB Column | Go Type |
|----------|-----------|---------|
| `ID` | `repo_id` | `int64` |
| `Version` | `repo_version` | `int64` |
| `ParentID` | `repo_parent_id` | `int64` |
| `Identifier` | `repo_uid` | `string` |
| `GitUID` | `repo_git_uid` | `string` |
| `Deleted` | `repo_deleted` | `null.Int` |
| `Tags` | `repo_tags` | `[]byte` |

**Sources:** [app/store/database/repo.go:64-102](), [app/store/database/repo.go:104-136]()

---

## RepoStore Implementation

### Architecture

The `RepoStore` handles all CRUD operations and path resolution by interacting with `SpaceStore` and `SpacePathCache`.

```mermaid
graph TB
    subgraph "Controller Layer"
        "repo.Controller"["repo.Controller"]
    end

    subgraph "Store Layer"
        "RepoStore"["database.RepoStore"]
        "SpaceStore"["database.SpaceStore"]
        "SpacePathCache"["store.SpacePathCache"]
    end

    subgraph "Data Layer"
        "DB"["sqlx.DB"]
    end

    "repo.Controller" -- "Calls" --> "RepoStore"
    "RepoStore" -- "SQL Queries" --> "DB"
    "RepoStore" -- "Path Lookup" --> "SpacePathCache"
    "RepoStore" -- "Space Context" --> "SpaceStore"
```

**Sources:** [app/store/database/repo.go:42-62]()

### Key Store Functions

| Method | Purpose |
|--------|---------|
| `Find` | Retrieves a repository by ID, excluding soft-deleted ones. [app/store/database/repo.go:139-141]() |
| `FindActiveByUID` | Finds a repo by parent ID and identifier (case-insensitive). [app/store/database/repo.go:172-197]() |
| `Create` | Inserts a new repository record. [app/store/database/repo.go:229-289]() |
| `Update` | Updates an existing repository with optimistic locking via `repo_version`. [app/store/database/repo.go:296-354]() |
| `SoftDelete` | Marks a repository as deleted by setting `repo_deleted` timestamp. [app/store/database/repo.go:501-527]() |

---

## Git Interface Abstraction

Gitness abstracts Git operations through a service layer that separates DB metadata from Git data on disk.

### Repository Identification

Repositories on disk are identified by a `GitUID`, which is a 42-character string generated using a specific alphabet to ensure compatibility across filesystems.

*   **Generation:** `gonanoid.Generate(repoGitUIDAlphabet, repoGitUIDLength)` [git/repo.go:230-231]()
*   **Alphabet:** `abcdefghijklmnopqrstuvwxyz0123456789` [git/repo.go:49]()

### Git Operations Data Flow

The following sequence illustrates the creation of a repository, bridging the DB and Git layers.

```mermaid
sequenceDiagram
    participant Ctrl as repo.Controller
    participant DB as RepoStore
    participant GitSvc as git.Service
    participant FS as Filesystem

    Ctrl->>GitSvc: CreateRepository(CreateRepositoryParams)
    GitSvc->>FS: git init --bare [repoUID]
    FS-->>GitSvc: Success
    GitSvc-->>Ctrl: CreateRepositoryOutput{UID}
    
    Ctrl->>DB: Create(types.Repository)
    Note over DB: Sets repo_git_uid = UID
    DB-->>Ctrl: Success
```

**Sources:** [git/repo.go:166-227](), [app/api/controller/repo/create.go:121-153]()

---

## Space Hierarchy and Fork Tracking

### Hierarchy Resolution

Repositories exist within a nested `Space` structure. The `RepoStore` uses `SpacePathCache` to resolve full human-readable paths.

*   **Path Lookup:** `s.spacePathCache.Get(ctx, spaceRef)` resolves path strings to `SpaceID`. [app/store/database/space.go:209-215]()
*   **Recursive Queries:** `RepoStore` can list repositories across a space hierarchy using `Recursive: true` in `RepoFilter`. [types/repo.go:141](), [app/store/database/repo.go:733-766]()

### Fork Tracking

Forks are tracked via the `repo_fork_id` column in the database.
*   **Fork Creation:** When forking, `repo_fork_id` is set to the upstream repo's ID. [app/api/controller/repo/create_fork.go:174]()
*   **Stats Update:** The upstream's `repo_num_forks` is incremented atomically. [app/api/controller/repo/create_fork.go:186-189]()

---

## Soft Deletion and Purging

Gitness implements a two-stage deletion process to allow for recovery and clean cleanup of Git data.

1.  **Soft Delete:** The `repo_deleted` column is set to the current Unix timestamp. The repository is hidden from standard API views. [app/api/controller/repo/soft_delete.go:55-75]()
2.  **Purge:** The database record is permanently removed. The Git repository on disk is moved to a `reposGraveyard` directory before deletion to prevent partial deletion errors. [git/repo.go:241-256]()

### Repository Restore

A soft-deleted repository can be restored by clearing the `repo_deleted` field, provided the identifier is not taken by a new repository in the same space.

**Sources:** [app/store/database/repo.go:501-527](), [git/repo.go:241-256]()

---

## Optimistic Locking

To prevent lost updates, the system uses a `Version` field. Every `Update` operation increments the `repo_version` and includes the previous version in the `WHERE` clause.

```go
// From app/store/database/repo.go
stmt := database.Builder.
    Update("repositories").
    Set("repo_version", repo.Version).
    // ... other fields
    Where("repo_id = ? AND repo_version = ?", repo.ID, repo.Version-1)
```

**Sources:** [app/store/database/repo.go:318-340]()

---

# Page: Repository Listing and Creation UI

# Repository Listing and Creation UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/NewRepoModalButton/ImportForm/ImportForm.tsx](web/src/components/NewRepoModalButton/ImportForm/ImportForm.tsx)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss](web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss.d.ts](web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss.d.ts)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.tsx](web/src/components/NewRepoModalButton/NewRepoModalButton.tsx)
- [web/src/components/NewSpaceModalButton/ImportSpaceForm/ImportSpaceForm.tsx](web/src/components/NewSpaceModalButton/ImportSpaceForm/ImportSpaceForm.tsx)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss](web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss.d.ts](web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss.d.ts)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx](web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/components/SpaceSelector/SpaceSelector.module.scss](web/src/components/SpaceSelector/SpaceSelector.module.scss)
- [web/src/components/SpaceSelector/SpaceSelector.module.scss.d.ts](web/src/components/SpaceSelector/SpaceSelector.module.scss.d.ts)
- [web/src/components/SpaceSelector/SpaceSelector.tsx](web/src/components/SpaceSelector/SpaceSelector.tsx)
- [web/src/components/UserManagementFlows/AddUserModal.tsx](web/src/components/UserManagementFlows/AddUserModal.tsx)
- [web/src/components/UserManagementFlows/ResetPassword.tsx](web/src/components/UserManagementFlows/ResetPassword.tsx)
- [web/src/components/UserManagementFlows/UserManagementFlows.module.scss](web/src/components/UserManagementFlows/UserManagementFlows.module.scss)
- [web/src/components/UserManagementFlows/UserManagementFlows.module.scss.d.ts](web/src/components/UserManagementFlows/UserManagementFlows.module.scss.d.ts)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/icons/private.svg](web/src/icons/private.svg)
- [web/src/pages/Compare/CompareContentHeader/CompareContentHeader.tsx](web/src/pages/Compare/CompareContentHeader/CompareContentHeader.tsx)
- [web/src/pages/Home/Home.module.scss](web/src/pages/Home/Home.module.scss)
- [web/src/pages/Home/Home.module.scss.d.ts](web/src/pages/Home/Home.module.scss.d.ts)
- [web/src/pages/Home/Home.tsx](web/src/pages/Home/Home.tsx)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/SignIn/SignIn.tsx](web/src/pages/SignIn/SignIn.tsx)
- [web/src/pages/SignUp/SignUp.tsx](web/src/pages/SignUp/SignUp.tsx)
- [web/src/pages/UsersListing/UsersListing.module.scss](web/src/pages/UsersListing/UsersListing.module.scss)
- [web/src/pages/WebhookNew/WebhookNew.tsx](web/src/pages/WebhookNew/WebhookNew.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



## Purpose and Scope

This page documents the Repository Listing UI, which provides users with a paginated view of repositories within a space, along with controls for creating, searching, filtering, and managing repositories. The listing supports both standalone and hierarchical organizational structures, displays import progress for repositories being imported from external SCM providers, and receives real-time updates via Server-Sent Events (SSE).

For information about repository content browsing, see [Repository Content Browsing](#3.3). For details on the repository import system backend, see [Repository Import System](#3.5).

---

## Component Architecture

### Main Component Structure

The repository listing is implemented in the `RepositoriesListing` component, which serves as the main orchestrator for all listing functionality.

```mermaid
graph TB
    RL["RepositoriesListing<br/>web/src/pages/RepositoriesListing/RepositoriesListing.tsx"]
    PH["PageHeader<br/>@harnessio/uicore"]
    PB["PageBody<br/>@harnessio/uicore"]
    NRB["NewRepoModalButton<br/>web/src/components/NewRepoModalButton/NewRepoModalButton.tsx"]
    CB["Checkbox<br/>@harnessio/uicore"]
    FSD["FiltersSelectDropDown<br/>@harnessio/uicore"]
    SD["SortDropdown<br/>@harnessio/uicore"]
    SI["SearchInputWithSpinner<br/>web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.tsx"]
    TBL["TableV2<br/>@harnessio/uicore"]
    SB["ScopeBadge<br/>web/src/components/ScopeBadge/ScopeBadge.tsx"]
    FS["FavoriteStar<br/>web/src/components/FavoriteStar/FavoriteStar.tsx"]
    OMB["OptionsMenuButton<br/>web/src/components/OptionsMenuButton/OptionsMenuButton.tsx"]
    
    RL --> PH
    RL --> PB
    PB --> NRB
    PB --> CB
    PB --> FSD
    PB --> SD
    PB --> SI
    PB --> TBL
    TBL --> SB
    TBL --> FS
    TBL --> OMB
    PB --> RLP["ResourceListingPagination<br/>web/src/components/ResourceListingPagination/ResourceListingPagination.tsx"]
    PB --> NRC["NoResultCard<br/>web/src/components/NoResultCard/NoResultCard.tsx"]
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:103-565](), [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx:17-17](), [web/src/components/NoResultCard/NoResultCard.tsx:28-28]()

### Key State Management

The component manages several pieces of local state to handle UI interactions and data synchronization:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `page` | `number` | Current page index for pagination, managed via `usePageIndex`. |
| `searchTerm` | `string` | User-entered search query (immediate UI update). |
| `debouncedSearchTerm` | `string` | Debounced search term used for API calls to prevent flooding. |
| `showScopeInfo` | `boolean` | Whether to display organizational scope information (recursive view). |
| `selectedSortMethod` | `RepoSortMethod` | Selected sorting method (e.g., Last Push, Name). |
| `updatedRepositories` | `RepoRepositoryOutput[]` | Repository data extended with import progress metadata. |

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:114-120](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:95-101]()

---

## Data Flow and API Integration

### Repository Fetching Flow

The UI interacts with the Gitness backend via generated hooks and `restful-react`.

```mermaid
sequenceDiagram
    participant UI as RepositoriesListing
    participant API as /api/v1/spaces/{space}/+/repos
    participant Progress as /repos/{path}/+/import-progress
    participant SSE as useSpaceSSE
    
    UI->>UI: Initialize (page=1, limit=20)
    UI->>API: Fetch repositories (page, query, sort, recursive)
    API-->>UI: RepoRepositoryOutput[] + pagination headers
    
    Note over UI: Check for importing repos
    
    loop For each importing repo
        UI->>Progress: Fetch current state via getUsingFetch
        Progress-->>UI: { state: "running" | "failed" | ... }
    end
    
    UI->>UI: setUpdatedRepositories()
    
    SSE-->>UI: repository_import_completed
    UI->>API: refetch()
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:148-165](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:205-242](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:74-74]()

### API Endpoint Configuration

The component fetches repositories using the following query parameters:

```typescript
{
  page: pageBrowser.page,
  limit: LIST_FETCHING_LIMIT, // Constant value: 20
  query: debouncedSearchTerm,
  only_favorites: pageBrowser.only_favorites,
  recursive: isParamTrue(pageBrowser.recursive),
  sort: selectedSortMethod.split(',')[0],
  order: selectedSortMethod.split(',')[1]
}
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:156-164](), [web/src/utils/Utils.ts:49-49]()

---

## Repository Import Progress Tracking

### Import State Management

Repositories being imported from external providers (GitHub, GitLab, etc.) display progress bars instead of standard timestamps. The component extends the base repository type:

```typescript
interface TypesRepoExtended extends RepoRepositoryOutput {
  importing?: boolean
  importProgress?: string
  importProgressErrorMessage?: string
}
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:80-84]()

### Import Progress States

| State | Display Behavior |
|-------|------------------|
| `importing: true` | Shows a BlueprintJS `ProgressBar` in the "Last Updated" column. |
| `importProgress: "failed"` | Shows "Import failed" text with an option to delete the failed import. |
| `importProgress: "fetch failed"` | Indicates a failure to retrieve progress metadata. |

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:304-336](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:86-89]()

---

## Filtering and Search Functionality

### Sort Options

The component provides sorting methods enumerated in `RepoSortMethod`:

```typescript
export enum RepoSortMethod {
  IdentifierAsc = 'identifier,asc',
  IdentifierDesc = 'identifier,desc',
  Newest = 'created,desc',
  Oldest = 'created,asc',
  LastPush = 'last_git_push,desc'
}
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:95-101]()

### Search Debouncing

The search input uses a 500ms debounce to prevent excessive API calls:

```typescript
const debouncedRefetch = useCallback(
  debounce((value: string) => {
    setDebouncedSearchTerm(value)
    setPage(1)
  }, 500),
  []
)
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:167-173]()

---

## Repository Creation UI

### NewRepoModalButton

The `NewRepoModalButton` component handles the creation and import workflows. It supports three primary modes:
1.  **Create**: Direct repository creation with README, .gitignore, and License initialization via `createRepo` mutation.
2.  **Import**: Single repository import from a provider via `importRepo` mutation.
3.  **Import Multiple**: Bulk import of repositories from an organization/project via `importMultipleRepositories`.

**Sources:** [web/src/components/NewRepoModalButton/NewRepoModalButton.tsx:123-144](), [web/src/components/NewRepoModalButton/NewRepoModalButton.tsx:168-195]()

### Implementation Detail: Creation Request

When creating a repository, the `createRepo` mutation is called with an `OpenapiCreateRepositoryRequest` payload:

```typescript
const payload: OpenapiCreateRepositoryRequest = {
  default_branch: branchName || get(formData, 'defaultBranch', DEFAULT_BRANCH_NAME),
  description: get(formData, 'description', '').trim(),
  git_ignore: get(formData, 'gitignore', 'none'),
  is_public: get(formData, 'isPublic') === RepoVisibility.PUBLIC,
  license: get(formData, 'license', 'none'),
  identifier: get(formData, 'name', '').trim(),
  readme: get(formData, 'addReadme', false),
  parent_ref: space
}
```

**Sources:** [web/src/components/NewRepoModalButton/NewRepoModalButton.tsx:170-179]()

---

## Real-time Updates via SSE

The listing page utilizes Server-Sent Events (SSE) via the `useSpaceSSE` hook to update the repository status automatically when an import completes.

```mermaid
sequenceDiagram
    participant S as useSpaceSSE<br/>web/src/hooks/useSpaceSSE.ts
    participant L as RepositoriesListing
    participant API as Gitness Backend
    
    Note over S: SSE connection to /api/v1/spaces/{space}/events
    S-->>L: repository_import_completed event
    L->>L: Check if repo ID exists in current list
    alt Match Found
        L->>API: refetch() repositories
    end
```

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:175-193](), [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:64-64]()

---

## Space Selection and Navigation

The `SpaceSelector` component allows users to navigate between different projects/spaces. It uses the `useGet` hook to fetch memberships from `/api/v1/user/memberships`.

```typescript
const {
  data: spaces,
  refetch,
  response
} = useGet({
  path: '/api/v1/user/memberships',
  queryParams: { query: searchTerm },
  debounce: 500
})
```

**Sources:** [web/src/components/SpaceSelector/SpaceSelector.tsx:62-70]()

### Home and Sign-In Redirection
If the user is not authenticated or needs to select a space, they are directed through the `Home` or `SignIn` pages. The `Home` page provides a prompt to create a first space or select an existing one via the `SpaceSelector`.

**Sources:** [web/src/pages/Home/Home.tsx:30-112](), [web/src/components/SpaceSelector/SpaceSelector.tsx:109-113]()

---

## Table Structure and Column Definitions

The repository table is built using `react-table` and `TableV2`.

| Column | Content | Logic |
| :--- | :--- | :--- |
| **Name** | Repository Identifier | Uses `Keywords` for search highlighting. Shows `RepoTypeLabel` for Public/Private status. |
| **Scope** | Organizational Path | Displayed only in recursive mode via `ScopeBadge`. |
| **Last Updated** | Timestamp / Progress | Shows `TimePopoverWithLocal` for standard repos or `ProgressBar` for importing ones. |
| **Actions** | Menu Options | Provides "Delete Repository" or "Cancel Import" via `OptionsMenuButton`. |

**Sources:** [web/src/pages/RepositoriesListing/RepositoriesListing.tsx:244-433]()

---

# Page: Repository Content Browsing

# Repository Content Browsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/CommitModalButton/CommitModalButton.module.scss](web/src/components/CommitModalButton/CommitModalButton.module.scss)
- [web/src/components/CommitModalButton/CommitModalButton.module.scss.d.ts](web/src/components/CommitModalButton/CommitModalButton.module.scss.d.ts)
- [web/src/components/CommitModalButton/CommitModalButton.tsx](web/src/components/CommitModalButton/CommitModalButton.tsx)
- [web/src/components/CommitModalButton/useCommitSuggestionModal.tsx](web/src/components/CommitModalButton/useCommitSuggestionModal.tsx)
- [web/src/components/LatestCommit/LatestCommit.module.scss](web/src/components/LatestCommit/LatestCommit.module.scss)
- [web/src/components/LatestCommit/LatestCommit.module.scss.d.ts](web/src/components/LatestCommit/LatestCommit.module.scss.d.ts)
- [web/src/components/LatestCommit/LatestCommit.tsx](web/src/components/LatestCommit/LatestCommit.tsx)
- [web/src/components/PRBanner/PRBanner.module.scss](web/src/components/PRBanner/PRBanner.module.scss)
- [web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.module.scss](web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.module.scss)
- [web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.module.scss.d.ts](web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.module.scss.d.ts)
- [web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.tsx](web/src/components/SearchInputWithSpinner/SearchInputWithSpinner.tsx)
- [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/SourceCodeEditor.tsx](web/src/components/SourceCodeEditor/SourceCodeEditor.tsx)
- [web/src/components/SourceCodeViewer/SourceCodeViewer.tsx](web/src/components/SourceCodeViewer/SourceCodeViewer.tsx)
- [web/src/hooks/useConfirmAction.tsx](web/src/hooks/useConfirmAction.tsx)
- [web/src/hooks/useConfirmationDialog.tsx](web/src/hooks/useConfirmationDialog.tsx)
- [web/src/hooks/useGetResourceContent.ts](web/src/hooks/useGetResourceContent.ts)
- [web/src/hooks/usePullRequestsData.tsx](web/src/hooks/usePullRequestsData.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.module.scss](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.module.scss)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.module.scss.d.ts](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.module.scss.d.ts)
- [web/src/pages/Repository/Repository.module.scss](web/src/pages/Repository/Repository.module.scss)
- [web/src/pages/Repository/Repository.module.scss.d.ts](web/src/pages/Repository/Repository.module.scss.d.ts)
- [web/src/pages/Repository/Repository.tsx](web/src/pages/Repository/Repository.tsx)
- [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.module.scss](web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.module.scss)
- [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx](web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx)
- [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.module.scss](web/src/pages/Repository/RepositoryContent/FileContent/FileContent.module.scss)
- [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FileContent/FileContent.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx](web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx)
- [web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.module.scss](web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.module.scss)
- [web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.tsx](web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.tsx)
- [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.module.scss](web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.module.scss)
- [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx](web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx)
- [web/src/pages/Repository/RepositoryContent/FolderContent/Readme.tsx](web/src/pages/Repository/RepositoryContent/FolderContent/Readme.tsx)
- [web/src/pages/Repository/RepositoryContent/RepositoryContent.tsx](web/src/pages/Repository/RepositoryContent/RepositoryContent.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.module.scss](web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.module.scss)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.module.scss.d.ts](web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.module.scss.d.ts)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.module.scss](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.module.scss)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.module.scss.d.ts](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.module.scss.d.ts)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss.d.ts](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss.d.ts)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx)
- [web/src/pages/RepositoryFileEdit/RepositoryFileEdit.module.scss](web/src/pages/RepositoryFileEdit/RepositoryFileEdit.module.scss)
- [web/src/pages/RepositoryFileEdit/RepositoryFileEdit.tsx](web/src/pages/RepositoryFileEdit/RepositoryFileEdit.tsx)

</details>



This document details the repository content browsing system in Gitness. It covers folder navigation, file content viewing, lazy loading of commit details, and the file editing interface.

## Overview

The repository browsing system is responsible for rendering the directory structure and file contents of a repository at specific Git references (branches, tags, or commit SHAs). The entry point for this system is the `Repository` component, which orchestrates the retrieval of metadata and content via hooks.

### Component Architecture

```mermaid
graph TD
    Repository["Repository.tsx"] --> useGetRepositoryMetadata["useGetRepositoryMetadata()"]
    Repository --> useGetResourceContent["useGetResourceContent()"]
    Repository --> RepositoryHeader["RepositoryHeader.tsx"]
    Repository --> RepositoryContent["RepositoryContent.tsx"]

    RepositoryContent --> ContentHeader["ContentHeader.tsx"]
    RepositoryContent --> Router{"isDir(resourceContent)"}

    Router -->|True| FolderContent["FolderContent.tsx"]
    Router -->|False| FileContent["FileContent.tsx"]

    FolderContent --> LatestCommitForFolder["LatestCommitForFolder"]
    FolderContent --> TableV2["TableV2 (File List)"]
    FolderContent --> Readme["Readme.tsx"]

    FileContent --> SourceCodeViewer["SourceCodeViewer.tsx"]
    FileContent --> CommitsView["CommitsView.tsx"]
    FileContent --> GitBlame["GitBlame.tsx"]
    FileContent --> RenameContentHistory["RenameContentHistory.tsx"]
```

Sources: [web/src/pages/Repository/Repository.tsx:48-182](), [web/src/pages/Repository/RepositoryContent/RepositoryContent.tsx:25-60]()

## Navigation and Headers

### ContentHeader
The `ContentHeader` provides the primary navigation interface within a repository's file tree. It includes the `BranchTagSelect` for switching Git references and a breadcrumb system for directory traversal.

- **Breadcrumbs**: Splits the `resourcePath` and generates links for each parent directory using `routes.toCODERepository` [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:84-95]().
- **Reference Selection**: The `BranchTagSelect` handles switching between branches and tags. When a new reference is selected, it pushes a new route to the history [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:107-120]().
- **PR Banners**: For the root directory, it fetches candidate branches for pull requests and displays `PRBanner` components [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:79-82](), [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:99-105]().
- **Actions**: Provides buttons for "Clone" and "New File". The "New File" button is disabled if the current reference is a tag or a specific commit SHA [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:165-181]().

Sources: [web/src/pages/Repository/RepositoryContent/ContentHeader/ContentHeader.tsx:41-192]()

## Folder Content View

The `FolderContent` component renders a list of files and directories using `TableV2`. It utilizes a performance optimization technique to load commit information only as rows enter the viewport.

### Viewport-Based Lazy Loading
To avoid heavy backend Git operations for large directories, Gitness fetches "last commit" details in chunks.

1. **Chunking**: The file list is divided into chunks defined by `LIST_FETCHING_LIMIT` (typically 30) [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx:33](), [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx:232-242]().
2. **Intersection Detection**: A scroll listener checks if a file path's DOM element (marked with `data-resource-path`) is within the viewport using `isInViewport` [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx:185-187]().
3. **Batch Request**: When a chunk becomes visible, a `POST` request is sent to `/api/v1/repos/{path}/+/path-details` to retrieve the latest commit for those specific paths [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx:146-152]().

```mermaid
sequenceDiagram
    participant UI as FolderContent (Frontend)
    participant API as Backend (/path-details)
    
    UI->>UI: Render file list (names only)
    UI->>UI: Scroll event triggered
    UI->>UI: Check if path row is in viewport
    Note over UI: Chunk detected in viewport
    UI->>API: POST /path-details {paths: [...]}
    API-->>UI: Return {last_commit: TypesCommit}
    UI->>UI: Update lastCommitMapping
    UI->>UI: Re-render table with commit messages
```

Sources: [web/src/pages/Repository/RepositoryContent/FolderContent/FolderContent.tsx:176-229]()

## File Content View

The `FileContent` component manages the viewing of individual files, supporting multiple formats (Text, PDF, Markdown, Images).

- **SourceCodeViewer**: Used for text-based files. It supports syntax highlighting via Monaco Editor and keyword highlighting if a search term is present in the URL [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx:186-210]().
- **Tabs**: The view is split into "Content", "History" (using `CommitsView`), and "Blame" (using `GitBlame`) [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx:91]().
- **File Decision Logic**: The `useFileContentViewerDecision` hook determines if a file is too large to display, if it's LFS-backed, or if it's a binary format [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx:88-89]().
- **Rename History**: The `RenameContentHistory` component handles displaying commit history for files that have been renamed, using `ThreadSection` to toggle visibility of previous file versions [web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.tsx:79-121]().

Sources: [web/src/pages/Repository/RepositoryContent/FileContent/FileContent.tsx:78-435](), [web/src/pages/Repository/RepositoryContent/FileContent/RenameContentHistory.tsx:156-173]()

## File Editing and Committing

The `FileEditor` and `CommitModalButton` provide the interface for modifying repository content directly through the web UI.

### FileEditor
The editor supports creating new files, updating existing ones, or moving/renaming files.
- **Path Reconstruction**: It dynamically calculates the `parentPath` and `fileName` as the user types in the path input [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx:92-123]().
- **Language Detection**: Uses `filenameToLanguage` to switch Monaco syntax highlighting based on the extension [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx:70]().
- **SourceCodeEditor**: A Monaco-based wrapper that supports YAML schema validation via `monaco-yaml` when editing configuration files [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx:75-91]().

### Commit Modal
The `useCommitModal` hook handles the logic for committing changes.
- **Dry Run**: Before submitting, it performs a dry run to check for branch protection rule violations by calling the commits API with `dry_run_rules: true` [web/src/components/CommitModalButton/CommitModalButton.tsx:146-182]().
- **Target Branch**: Users can choose to commit directly to the current branch or create a new branch for the changes [web/src/components/CommitModalButton/CommitModalButton.tsx:86]().
- **Payload Handling**: The modal constructs an `OpenapiCommitFilesRequest` containing an array of actions (CREATE, UPDATE, DELETE, or MOVE) [web/src/components/CommitModalButton/CommitModalButton.tsx:105-122]().

Sources: [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx:59-250](), [web/src/components/CommitModalButton/CommitModalButton.tsx:72-182](), [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx:53-126]()

## Commit History and Divergence

### LatestCommit Component
`LatestCommitForFolder` displays the most recent commit for the current directory and calculates divergence (ahead/behind) relative to the default branch.
- **Divergence Calculation**: Uses the `/calculate-divergence` API to determine how many commits the current ref is ahead or behind the default branch [web/src/components/LatestCommit/LatestCommit.tsx:96-123]().
- **Commit Metadata**: Displays author avatar, commit SHA, and time using `TimePopoverWithLocal` [web/src/components/LatestCommit/LatestCommit.tsx:230-260]().

### Branches Content
The `BranchesContent` component manages the listing of repository branches, showing their status relative to the default branch.
- **Bulk Divergence**: Calculates ahead/behind status for all listed branches in a single request [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.tsx:71-93]().
- **Branch Deletion**: Integrates with `useRuleViolationCheck` and `useConfirmAction` to ensure deletions respect branch protection rules [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.tsx:177-210]().

Sources: [web/src/components/LatestCommit/LatestCommit.tsx:67-270](), [web/src/pages/RepositoryBranches/RepositoryBranchesContent/BranchesContent/BranchesContent.tsx:62-220]()

---

# Page: Branch, Tag, and Commit Management

# Branch, Tag, and Commit Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/commit.go](app/api/controller/repo/commit.go)
- [app/api/controller/repo/commit_test.go](app/api/controller/repo/commit_test.go)
- [app/api/controller/repo/create_branch.go](app/api/controller/repo/create_branch.go)
- [app/api/controller/repo/create_commit_tag.go](app/api/controller/repo/create_commit_tag.go)
- [app/api/controller/repo/delete_branch.go](app/api/controller/repo/delete_branch.go)
- [app/api/handler/repo/delete_branch.go](app/api/handler/repo/delete_branch.go)
- [app/api/handler/repo/summary.go](app/api/handler/repo/summary.go)
- [app/api/openapi/rules.go](app/api/openapi/rules.go)
- [app/api/request/rule.go](app/api/request/rule.go)
- [git/api/diff.go](git/api/diff.go)
- [git/branch.go](git/branch.go)
- [git/diff.go](git/diff.go)
- [git/enum/ref.go](git/enum/ref.go)
- [git/merge.go](git/merge.go)
- [git/merge/check.go](git/merge/check.go)
- [git/merge/merge.go](git/merge/merge.go)
- [git/operations.go](git/operations.go)
- [git/parser/diff_cut.go](git/parser/diff_cut.go)
- [git/parser/diff_cut_test.go](git/parser/diff_cut_test.go)
- [git/parser/errors.go](git/parser/errors.go)
- [git/parser/hunk.go](git/parser/hunk.go)
- [git/ref.go](git/ref.go)
- [git/tag.go](git/tag.go)
- [types/commit.go](types/commit.go)
- [types/enum/rule.go](types/enum/rule.go)
- [web/src/components/BranchTagSelect/BranchTagSelect.module.scss](web/src/components/BranchTagSelect/BranchTagSelect.module.scss)
- [web/src/components/BranchTagSelect/BranchTagSelect.module.scss.d.ts](web/src/components/BranchTagSelect/BranchTagSelect.module.scss.d.ts)
- [web/src/components/BranchTagSelect/BranchTagSelect.tsx](web/src/components/BranchTagSelect/BranchTagSelect.tsx)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/RepositoryPageHeader/RepositoryPageHeader.module.scss](web/src/components/RepositoryPageHeader/RepositoryPageHeader.module.scss)
- [web/src/components/RepositoryPageHeader/RepositoryPageHeader.module.scss.d.ts](web/src/components/RepositoryPageHeader/RepositoryPageHeader.module.scss.d.ts)
- [web/src/components/RepositoryPageHeader/RepositoryPageHeader.tsx](web/src/components/RepositoryPageHeader/RepositoryPageHeader.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Branches.svg](web/src/icons/Branches.svg)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/pages/Compare/CompareContentHeader/CompareContentHeader.module.scss](web/src/pages/Compare/CompareContentHeader/CompareContentHeader.module.scss)
- [web/src/pages/Compare/CompareContentHeader/CompareContentHeader.module.scss.d.ts](web/src/pages/Compare/CompareContentHeader/CompareContentHeader.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



## Purpose and Scope

This document covers the branch, tag, and commit management subsystem within repository operations. It describes how users list, create, delete, and navigate between branches and tags, as well as view commit history. The system includes protection rule integration for safe deletions, divergence calculation for branches, and a unified branch/tag selector component.

For repository content browsing and file operations, see [Repository Content Browsing](3.3). For pull request workflows involving branch comparisons, see [Pull Request System](2).

---

## System Architecture

The branch, tag, and commit management system consists of frontend components for listing and managing refs, along with backend API interactions and protection rule enforcement.

### Branch, Tag, and Commit Components Architecture

```mermaid
graph TB
    subgraph "Repository UI Pages"
        RepoContent["ContentHeader<br/>(ContentHeader.tsx)"]
        BranchesPage["RepositoryBranchesContent<br/>(RepositoryBranchesContent.tsx)"]
        TagsPage["RepositoryTagsContent<br/>(RepositoryTagsContent.tsx)"]
        CommitsPage["RepositoryCommits<br/>(RepositoryCommits.tsx)"]
    end
    
    subgraph "Shared Components"
        BranchTagSelect["BranchTagSelect<br/>(BranchTagSelect.tsx)"]
        LatestCommit["LatestCommitForFolder<br/>(LatestCommit.tsx)"]
        CommitDivergence["CommitDivergence<br/>(CommitDivergence.tsx)"]
    end
    
    subgraph "List Components"
        BranchesContent["BranchesContent<br/>(BranchesContent.tsx)"]
        TagsContent["TagsContent<br/>(TagsContent.tsx)"]
        CommitsView["CommitsView<br/>(CommitsView.tsx)"]
    end
    
    subgraph "Backend API Endpoints"
        BranchesAPI["/api/v1/repos/:path/+/branches"]
        TagsAPI["/api/v1/repos/:path/+/tags"]
        CommitsAPI["/api/v1/repos/:path/+/commits"]
        DivergenceAPI["/api/v1/repos/:path/+/commits/calculate-divergence"]
        DeleteBranchAPI["DELETE /api/v1/repos/:path/+/branches/:name"]
        DeleteTagAPI["DELETE /api/v1/repos/:path/+/tags/:name"]
    end
    
    subgraph "Protection System"
        RuleViolationCheck["useRuleViolationCheck<br/>(useRuleViolationCheck.tsx)"]
        DryRunMode["dry_run_rules query param"]
        BypassMode["bypass_rules query param"]
    end
    
    RepoContent --> BranchTagSelect
    RepoContent --> LatestCommit
    
    BranchesPage --> BranchesContent
    TagsPage --> TagsContent
    CommitsPage --> CommitsView
    
    BranchesContent --> CommitDivergence
    BranchesContent --> RuleViolationCheck
    TagsContent --> RuleViolationCheck
    
    BranchesContent --> BranchesAPI
    BranchesContent --> DivergenceAPI
    BranchesContent --> DeleteBranchAPI
    
    TagsContent --> TagsAPI
    TagsContent --> DeleteTagAPI
    
    CommitsView --> CommitsAPI
    LatestCommit --> DivergenceAPI
    
    RuleViolationCheck --> DryRunMode
    RuleViolationCheck --> BypassMode
    DeleteBranchAPI --> DryRunMode
    DeleteBranchAPI --> BypassMode
    DeleteTagAPI --> DryRunMode
    DeleteTagAPI --> BypassMode
```

**Sources:** [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:37-113](), [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx:39-145](), [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:37-118]()

---

## Branch Management

### Data Model and API

Branches are represented by the `TypesBranchExtended` type, which includes commit information and metadata. The primary API endpoint for fetching branches is `/api/v1/repos/${repoMetadata?.path}/+/branches` [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:52]().

**Key query parameters:**
- `limit`: Number of branches to fetch (defaults to `LIST_FETCHING_LIMIT`) [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:54]()
- `page`: Page number for pagination [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:55]()
- `sort`: Sort field (typically `'date'`) [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:56]()
- `order`: Sort order (`OrderSortDate.DESC`) [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:57]()
- `include_commit`: Boolean to include commit details [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:58]()
- `query`: Search term for filtering branches [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:59]()

**Sources:** [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx:45-62]()

### Branch Listing UI

The `BranchesContent` component displays branches in a table with the following columns:

| Column | Content | Width |
|--------|---------|-------|
| Branch | Branch name (linked to browse) | 30% |
| Status | Default branch tag OR divergence info | calc(70% - 230px) |
| Commit | Commit SHA with actions | 15% |
| Updated | Avatar, author, timestamp | 200px |
| Action | Options menu (browse/compare/delete) | 30px |

The default branch is visually distinguished by checking if `row.original?.name === repoMetadata.default_branch`.

### Branch Divergence Calculation

The system calculates how many commits a branch is ahead or behind the default branch using the divergence API endpoint `/api/v1/repos/${repoMetadata.path}/+/commits/calculate-divergence`.

```mermaid
sequenceDiagram
    participant UI as BranchesContent
    participant API as DivergenceAPI (calculateCommitDivergence)
    participant State as Component State
    
    UI->>UI: Build divergence request body
    Note over UI: requests: [{ from: branch, to: default_branch }]
    
    UI->>API: POST /api/v1/repos/:path/+/commits/calculate-divergence
    Note over API: maxCount: 0
    
    API-->>UI: TypesCommitDivergence[]
    Note over API: [{ ahead: N, behind: M }]
    
    UI->>State: setDivergence(response)
    
    UI->>UI: Render CommitDivergence component
    Note over UI: Display "X ahead, Y behind"
```

---

## Tag Management

### Data Model and API

Tags are represented by the `TypesCommitTag` type. The API endpoint is `/api/v1/repos/${repoMetadata.path}/+/tags` [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx:63]().

Tags display additional information:
- Tag message/description [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:87]()
- Tagger identity (separate from commit author) [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:116-123]()
- Tagger timestamp [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:130-139]()

**Sources:** [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx:56-73](), [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:54-140]()

### Tag Listing UI

The `TagsContent` component displays tags in a table with columns for Tag name, Description, Commit SHA, Tagger, and Creation Date [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:54-142]().

**Sources:** [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:54-142]()

### Tag Operations

The `OptionsMenuButton` for tags provides:

| Action | Icon | Behavior |
|--------|------|----------|
| Create Branch | `CodeIcon.BranchSmall` | Open `CreateBranchModal` with tag as source |
| View Files | `CodeIcon.FileLight` | Navigate to repository at `refs/tags/{tagName}` |
| Delete Tag | `CodeIcon.Delete` | Trigger deletion flow with protection rules [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:148-185]() |

**Sources:** [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:148-185]()

---

## Commit Management

### Commit History Display

The `RepositoryCommits` page displays a paginated list of commits. It uses the `CommitsView` component to render individual commits.

**API endpoint:** `/api/v1/repos/${repoMetadata?.path}/+/commits` [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:53]().

**Query parameters:**
- `limit`: `LIST_FETCHING_LIMIT` [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:55]()
- `page`: Current page index [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:56]()
- `git_ref`: Normalized Git ref (branch, tag, or commit SHA) [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:57]()

**Sources:** [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:37-60]()

### Commit Operations (Backend)

The `repo.Controller` handles complex commit operations like `CommitFiles`.

```mermaid
graph TD
    subgraph "CommitFiles Operation"
        Controller["repo.Controller.CommitFiles<br/>(app/api/controller/repo/commit.go)"]
        Access["getRepoCheckAccess<br/>(PermissionRepoPush)"]
        Verify["protection.RefChangeVerify"]
        GitService["git.Service.CommitFiles<br/>(git/operations.go)"]
        SharedRepo["sharedrepo.Run"]
        Hook["hook.CreateRefUpdater"]
    end
    
    Controller --> Access
    Controller --> Verify
    Controller --> GitService
    GitService --> Hook
    GitService --> SharedRepo
    SharedRepo --> WriteTree["r.WriteTree"]
    SharedRepo --> CommitTree["r.CommitTree"]
```

The `CommitFiles` function supports multiple actions: `CREATE`, `UPDATE`, `DELETE`, `MOVE`, and `PATCH_TEXT` [git/operations.go:39-43](). It uses optimistic locking if a `SHA` is provided for the file being updated [app/api/controller/repo/commit.go:50-54]().

**Sources:** [app/api/controller/repo/commit.go:109-220](), [git/operations.go:96-230]()

---

## Branch/Tag Selection Component

The `BranchTagSelect` component provides a unified dropdown for switching between branches and tags.

**Props:**
- `repoMetadata`: Repository metadata.
- `gitRef`: Current Git ref (branch name, tag name, or SHA).
- `onSelect`: Callback when a new ref is chosen [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:88-97]().

**Sources:** [web/src/pages/RepositoryCommits/RepositoryCommits.tsx:83-97](), [web/src/components/BranchTagSelect/BranchTagSelect.tsx]()

---

## Webhook Integration

Repository events like branch creation, deletion, and tag updates can trigger webhooks. The `WehookForm` allows users to select individual triggers:

| Category | Triggers |
|----------|----------|
| Branch | `BRANCH_CREATED`, `BRANCH_UPDATED`, `BRANCH_DELETED` |
| Tag | `TAG_CREATED`, `TAG_UPDATED`, `TAG_DELETED` |
| Pull Request | `PR_CREATED`, `PR_MERGED`, `PR_CLOSED`, etc. |

**Sources:** [web/src/pages/WebhookNew/WehookForm.tsx:123-140](), [web/src/pages/Webhooks/Webhooks.tsx:77-94]()

---

# Page: Repository Import System

# Repository Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [Makefile](Makefile)
- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/get_linked_source.go](app/api/controller/repo/get_linked_source.go)
- [app/api/controller/repo/get_linked_source_test.go](app/api/controller/repo/get_linked_source_test.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/linked_create.go](app/api/controller/repo/linked_create.go)
- [app/api/controller/repo/linked_create_test.go](app/api/controller/repo/linked_create_test.go)
- [app/api/controller/repo/linked_register_webhook.go](app/api/controller/repo/linked_register_webhook.go)
- [app/api/controller/repo/linked_register_webhook_test.go](app/api/controller/repo/linked_register_webhook_test.go)
- [app/api/controller/repo/linked_sync.go](app/api/controller/repo/linked_sync.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/handler/repo/get_linked_source.go](app/api/handler/repo/get_linked_source.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/services/importer/connector.go](app/services/importer/connector.go)
- [app/services/importer/connector_service.go](app/services/importer/connector_service.go)
- [app/services/importer/connector_service_test.go](app/services/importer/connector_service_test.go)
- [app/services/importer/job_link.go](app/services/importer/job_link.go)
- [app/services/importer/job_sync_linked_repositories.go](app/services/importer/job_sync_linked_repositories.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [app/store/database/linked_repo.go](app/store/database/linked_repo.go)
- [app/store/database/linked_repo_test.go](app/store/database/linked_repo_test.go)
- [app/store/database/migrate/postgres/0181.down.sql](app/store/database/migrate/postgres/0181.down.sql)
- [app/store/database/migrate/postgres/0181.up.sql](app/store/database/migrate/postgres/0181.up.sql)
- [app/store/database/migrate/sqlite/0181.down.sql](app/store/database/migrate/sqlite/0181.down.sql)
- [app/store/database/migrate/sqlite/0181.up.sql](app/store/database/migrate/sqlite/0181.up.sql)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [types/enum/user_test.go](types/enum/user_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [version/version.go](version/version.go)

</details>



## Purpose and Scope

The Repository Import System enables pulling Git repositories from external SCM providers (GitHub, GitLab, Bitbucket, etc.) into Gitness. This system supports single repository imports, bulk space imports, and "Linked Repositories" that maintain a connection to the external provider for synchronization and webhook events. It utilizes an asynchronous job-based processing architecture to handle cloning and metadata synchronization.

---

## System Overview

The system bridges the gap between external SCM APIs and internal Gitness storage.

```mermaid
graph TB
    subgraph "API Layer"
        RepoImportAPI["repo.Controller.Import<br/>(Single Repo)"]
        SpaceImportAPI["space.Controller.Import<br/>(Import Space)"]
        BulkImportAPI["space.Controller.ImportRepositories<br/>(Bulk Import)"]
        LinkedCreateAPI["repo.Controller.LinkedCreate<br/>(Linked Repo)"]
    end
    
    subgraph "Provider Integration"
        ProviderLoader["importer.LoadRepositoryFromProvider"]
        ProviderFactory["importer.getScmClientWithTransport"]
        SCMClients["SCM Client Instances<br/>(GitHub, GitLab, Bitbucket, etc.)"]
    end
    
    subgraph "Job Processing"
        JobRepository["importer.Run / importer.RunMany"]
        Importer["importer.Importer"]
        LinkedSync["importer.JobSyncLinkedRepositories"]
    end
    
    subgraph "Storage"
        RepoStore["store.RepoStore"]
        LinkedRepoStore["store.LinkedRepoStore"]
        GitRepo["Git Repository"]
    end
    
    RepoImportAPI --> ProviderLoader
    LinkedCreateAPI --> ProviderLoader
    ProviderLoader --> ProviderFactory
    ProviderFactory --> SCMClients
    
    RepoImportAPI --> JobRepository
    BulkImportAPI --> JobRepository
    LinkedCreateAPI --> JobRepository
    
    JobRepository --> Importer
    JobRepository --> LinkedSync
    
    Importer --> RepoStore
    Importer --> GitRepo
    LinkedSync --> LinkedRepoStore
```

**Sources:** [app/api/controller/repo/import.go:48-96](), [app/api/controller/space/import_repositories.go:48-60](), [app/api/controller/repo/linked_create.go:67-175](), [app/services/importer/provider.go:141-243]()

---

## SCM Provider Types

Gitness supports seven major SCM providers with specific authentication strategies handled via `go-scm`.

| Provider Type | Implementation | Authentication Method |
|--------------|----------------|----------------------|
| `github` | `github.New` | OAuth Bearer |
| `gitlab` | `gitlab.New` | OAuth Bearer |
| `bitbucket` | `bitbucket.New` | Basic Auth |
| `stash` | `stash.New` | OAuth Bearer |
| `gitea` | `gitea.New` | Auth Header (`token`) |
| `gogs` | `gogs.New` | OAuth Token |
| `azure` | `azure.New` | Basic Auth |

**Code Entity Association:**
The function `getScmClientWithTransport` in `app/services/importer/provider.go` acts as the factory for these clients.

```mermaid
graph LR
    subgraph "importer.Provider Struct"
        PType["Type: ProviderType"]
        PHost["Host: string"]
        PUser["Username: string"]
        PPass["Password: string"]
    end

    subgraph "Transport Logic"
        OT["oauthTransport"]
        BT["basicAuthTransport"]
        HT["authHeaderTransport"]
    end

    PType -->|"github/gitlab/stash"| OT
    PType -->|"bitbucket/azure"| BT
    PType -->|"gitea"| HT
```

**Sources:** [app/services/importer/provider.go:43-63](), [app/services/importer/provider.go:141-233]()

---

## Linked Repositories and Synchronization

### Linked Repositories
Unlike a standard import (which is a one-time clone), a **Linked Repository** maintains a relationship with an external connector. This is used for scenarios where Gitness acts as a mirror or integrated CI/CD platform for an external source.

*   **Controller:** `repo.Controller.LinkedCreate` [app/api/controller/repo/linked_create.go:67-71]()
*   **Storage:** `types.LinkedRepo` table stores `ConnectorPath`, `ConnectorIdentifier`, and `ProviderRepoID` [app/api/controller/repo/linked_create.go:155-166]().
*   **Webhook Integration:** During creation, Gitness attempts to register a webhook on the provider side via `webhookService.UpsertWebhook` [app/api/controller/repo/linked_create.go:115-122]().
*   **Synchronization:** Background jobs like `JobSyncLinkedRepositories` handle periodic updates from the provider [app/services/importer/job_sync_linked_repositories.go:1-10]().

### Data Model
The `LinkedRepo` type tracks the synchronization state and provider metadata:
*   `RepoID`: Internal Gitness repository ID.
*   `LastFullSync`: Timestamp of the last successful full metadata sync.
*   `ConnectorPath`: Reference to the Harness connector used for auth.

**Sources:** [app/api/controller/repo/linked_create.go:39-51](), [types/repo.go:209-220](), [app/api/controller/repo/linked_create.go:155-166]()

---

## Multi-Repo Bulk Import Pipeline

The `ImportRepositories` function in the space controller handles importing multiple repositories into a space simultaneously.

### Execution Flow

1.  **Discovery:** Calls `importer.LoadRepositoriesFromProviderSpace` to list all repositories in the external namespace [app/api/controller/space/import_repositories.go:59-60]().
2.  **Validation:** Checks repository identifiers and resource limits (quotas) [app/api/controller/space/import_repositories.go:82-101]().
3.  **Transaction:** 
    *   Creates repository records in Gitness DB using `repoStore.Create` [app/api/controller/space/import_repositories.go:107-113]().
    *   Schedules background jobs using `c.importer.RunMany` [app/api/controller/space/import_repositories.go:122-132]().
4.  **Audit:** Logs an `audit.ActionCreated` event for every repository queued [app/api/controller/space/import_repositories.go:147-159]().

```mermaid
sequenceDiagram
    participant C as space.Controller
    participant L as importer.LoadRepositories
    participant S as store.RepoStore
    participant I as importer.Importer
    
    C->>L: LoadRepositoriesFromProviderSpace()
    L-->>C: []RepositoryInfo
    C->>S: Create() (State: GitImport)
    C->>I: RunMany(repoIDs)
    Note over I: Background Jobs start cloning...
```

**Sources:** [app/api/controller/space/import_repositories.go:48-133](), [app/api/controller/repo/import.go:93-102]()

---

## Implementation Details

### Repository Creation and States
When importing, Gitness creates the database record before the Git clone is complete. The repository record includes metadata such as `RootSpaceID` and `RootSpaceIdentifier` to maintain the space hierarchy [app/api/controller/repo/import.go:82-83]().

### Sanitization and Validation
All import inputs undergo sanitization:
*   `sanitizeImportInput`: Validates parent space and repository identifier [app/api/controller/repo/import.go:149-168]().
*   `LinkedCreateInput.sanitize`: Ensures `connector_ref` is present and parent references are valid [app/api/controller/repo/linked_create.go:53-65]().

### Resource Limiting
Import operations are subject to `resourceLimiter.RepoCount` checks to prevent space-level exhaustion [app/api/controller/repo/import.go:72-74](), [app/api/controller/space/import_repositories.go:98-101]().

**Sources:** [app/api/controller/repo/create.go:121-151](), [app/api/controller/repo/import.go:149-168](), [app/api/controller/repo/linked_create.go:137-140](), [app/store/database/repo.go:64-102]()

---

# Page: CI/CD Pipeline System

# CI/CD Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/RouteDefinitions.ts](web/src/RouteDefinitions.ts)
- [web/src/RouteDestinations.tsx](web/src/RouteDestinations.tsx)
- [web/src/components/Console/Console.module.scss](web/src/components/Console/Console.module.scss)
- [web/src/components/Console/Console.module.scss.d.ts](web/src/components/Console/Console.module.scss.d.ts)
- [web/src/components/Console/Console.tsx](web/src/components/Console/Console.tsx)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss](web/src/components/ConsoleLogs/ConsoleLogs.module.scss)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts](web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts)
- [web/src/components/ConsoleLogs/ConsoleLogs.tsx](web/src/components/ConsoleLogs/ConsoleLogs.tsx)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss](web/src/components/ConsoleStep/ConsoleStep.module.scss)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts](web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts)
- [web/src/components/ConsoleStep/ConsoleStep.tsx](web/src/components/ConsoleStep/ConsoleStep.tsx)
- [web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx](web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss](web/src/components/ExecutionStageList/ExecutionStageList.module.scss)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts](web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts)
- [web/src/components/ExecutionStageList/ExecutionStageList.tsx](web/src/components/ExecutionStageList/ExecutionStageList.tsx)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss](web/src/components/NewPipelineModal/NewPipelineModal.module.scss)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts](web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts)
- [web/src/components/NewPipelineModal/NewPipelineModal.tsx](web/src/components/NewPipelineModal/NewPipelineModal.tsx)
- [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx](web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx)
- [web/src/components/PipelineConfigPanel/types.ts](web/src/components/PipelineConfigPanel/types.ts)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss](web/src/components/PluginsPanel/PluginsPanel.module.scss)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts](web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts)
- [web/src/components/PluginsPanel/PluginsPanel.tsx](web/src/components/PluginsPanel/PluginsPanel.tsx)
- [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx](web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss](web/src/components/RunPipelineModal/RunPipelineModal.module.scss)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts](web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts)
- [web/src/components/RunPipelineModal/RunPipelineModal.tsx](web/src/components/RunPipelineModal/RunPipelineModal.tsx)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/EditorUtils.ts](web/src/components/SourceCodeEditor/EditorUtils.ts)
- [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx](web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx)
- [web/src/layouts/menu/DefaultMenu.tsx](web/src/layouts/menu/DefaultMenu.tsx)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx)
- [web/src/pages/AddUpdatePipeline/Constants.ts](web/src/pages/AddUpdatePipeline/Constants.ts)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json)
- [web/src/pages/Execution/Execution.module.scss](web/src/pages/Execution/Execution.module.scss)
- [web/src/pages/Execution/Execution.module.scss.d.ts](web/src/pages/Execution/Execution.module.scss.d.ts)
- [web/src/pages/Execution/Execution.tsx](web/src/pages/Execution/Execution.tsx)
- [web/src/pages/ExecutionList/ExecutionList.module.scss](web/src/pages/ExecutionList/ExecutionList.module.scss)
- [web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts](web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts)
- [web/src/pages/ExecutionList/ExecutionList.tsx](web/src/pages/ExecutionList/ExecutionList.tsx)
- [web/src/pages/PipelineList/PipelineList.module.scss](web/src/pages/PipelineList/PipelineList.module.scss)
- [web/src/pages/PipelineList/PipelineList.module.scss.d.ts](web/src/pages/PipelineList/PipelineList.module.scss.d.ts)
- [web/src/pages/PipelineList/PipelineList.tsx](web/src/pages/PipelineList/PipelineList.tsx)

</details>



## Purpose and Scope

The CI/CD Pipeline System provides YAML-based pipeline configuration and execution capabilities within Harness Gitness. Users can define continuous integration workflows using either Drone-compatible YAML (v0) or Harness-native YAML (v1) schemas. The system features a split-panel editor combining direct YAML editing with a visual configuration panel for adding and configuring pipeline steps and plugins.

This document provides a high-level overview of the pipeline configuration, execution lifecycle, and infrastructure.

---

## Child Pages

For detailed technical documentation on specific subsystems, see:

- [Pipeline Configuration and Plugin System](#4.1) — Detail the YAML-based pipeline configuration, plugin catalog, form generation, and bidirectional sync between YAML and UI.
- [Advanced YAML Editor and CodeLens](#4.2) — Explain the Monaco-based editor with schema validation, CodeLens features, and YAML AST manipulation.
- [Pipeline Schema Versions](#4.3) — Document the differences between V0 (Drone) and V1 (Harness) pipeline schema formats and their handling.
- [Pipeline Execution and Live Logs](#4.4) — Document the pipeline execution lifecycle, execution listing UI, console log streaming, and the livelog subsystem.

---

## Pipeline Architecture Overview

The system bridges the "Natural Language Space" of user configuration to the "Code Entity Space" through a set of React components and backend services.

### Configuration and Editor Architecture

```mermaid
graph TB
    subgraph "Frontend Editor Layer"
        AddUpdatePipeline["AddUpdatePipeline<br/>(Main Page Component)"]
        AdvancedSourceCodeEditor["AdvancedSourceCodeEditor<br/>(Monaco-based YAML)"]
        PluginsPanel["PluginsPanel<br/>(Visual Configuration)"]
        PipelineConfigPanel["PipelineConfigPanel<br/>(Form Wrapper)"]
    end

    subgraph "State & Sync"
        YAML_AST["YAML AST<br/>(yaml library)"]
        EntityAddUpdateInterface["EntityAddUpdateInterface<br/>(State Interface)"]
    end

    subgraph "Backend Services"
        PipelineStore["PipelineStore<br/>(Postgres/Sqlite)"]
        ExecutionStore["ExecutionStore<br/>(Postgres/Sqlite)"]
        PluginService["PluginService<br/>(/api/v1/plugins)"]
    end

    AddUpdatePipeline --> AdvancedSourceCodeEditor
    AddUpdatePipeline --> PipelineConfigPanel
    PipelineConfigPanel --> PluginsPanel
    
    AdvancedSourceCodeEditor <-->|Bidirectional Sync| EntityAddUpdateInterface
    EntityAddUpdateInterface <--> PluginsPanel
    
    AdvancedSourceCodeEditor -->|AST Manipulation| YAML_AST
    AddUpdatePipeline --> PipelineStore
    PluginsPanel --> PluginService
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-126](), [web/src/components/PluginsPanel/PluginsPanel.tsx:113-125](), [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-55]()

### Execution and Log Streaming Architecture

```mermaid
graph TB
    subgraph "Execution UI"
        ExecutionList["ExecutionList<br/>(Listing View)"]
        ExecutionPage["Execution<br/>(Execution Detail)"]
        Console["Console<br/>(Log Container)"]
        ConsoleStep["ConsoleStep<br/>(Step Component)"]
    end

    subgraph "Streaming Infrastructure"
        SSE["useSpaceSSE<br/>(Server-Sent Events)"]
        EventSource["EventSource<br/>(Browser API)"]
        LogStream["/api/v1/.../logs/.../stream<br/>(Log Endpoint)"]
    end

    ExecutionList --> SSE
    ExecutionPage --> SSE
    ExecutionPage --> Console
    Console --> ConsoleStep
    ConsoleStep --> EventSource
    EventSource --> LogStream
```

**Sources:** [web/src/pages/ExecutionList/ExecutionList.tsx:110-114](), [web/src/pages/Execution/Execution.tsx:90-95](), [web/src/components/ConsoleStep/ConsoleStep.tsx:69-73]()

---

## Key Concepts

### YAML Schema Versions
The system supports two primary schemas:
- **V0 (Drone)**: Legacy compatibility for Drone CI pipelines, typically identified by `.drone.yml` suffixes. [web/src/pages/AddUpdatePipeline/Constants.ts:45-45]()
- **V1 (Harness)**: The native Gitness format supporting advanced stages and typed steps. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:49-72]()

For details, see [Pipeline Schema Versions](#4.3).

### Bidirectional Synchronization
The system maintains a real-time link between the YAML editor and the visual plugin forms. The `AddUpdatePipeline` component manages state via `entityDataFromYAML` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:123-125](). Manual YAML edits are detected and surfaced in the UI via a synchronization toolbar in `PluginsPanel` [web/src/components/PluginsPanel/PluginsPanel.tsx:177-179]().

For details, see [Advanced YAML Editor and CodeLens](#4.2).

### Plugin Catalog
Steps within a pipeline are often backed by "Plugins". The `PluginsPanel` fetches a catalog of containerized plugins from the backend using the `/api/v1/plugins` endpoint [web/src/components/PluginsPanel/PluginsPanel.tsx:197-201]() and dynamically generates configuration forms based on the plugin's schema definition.

For details, see [Pipeline Configuration and Plugin System](#4.1).

### Execution Lifecycle
Executions are triggered by manual "Run" actions via `useRunPipelineModal` [web/src/components/RunPipelineModal/RunPipelineModal.tsx:61-84](). The system monitors progress using Server-Sent Events (SSE) via `useSpaceSSE` [web/src/pages/Execution/Execution.tsx:90-95]() and streams live logs for each step using standard `EventSource` connections in `ConsoleStep` [web/src/components/ConsoleStep/ConsoleStep.tsx:69-78]().

For details, see [Pipeline Execution and Live Logs](#4.4).

---

## Core Components Reference

| Component | Path | Role |
|-----------|------|------|
| `AddUpdatePipeline` | [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx]() | Parent container for the split-panel editor and save logic. |
| `AdvancedSourceCodeEditor` | [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx]() | Monaco-based YAML editor with CodeLens and schema validation. |
| `PluginsPanel` | [web/src/components/PluginsPanel/PluginsPanel.tsx]() | Visual panel for selecting and configuring pipeline steps. |
| `ExecutionList` | [web/src/pages/ExecutionList/ExecutionList.tsx]() | Tabular view of historical and running pipeline executions. |
| `Execution` | [web/src/pages/Execution/Execution.tsx]() | Detailed view of a specific execution, including stage selection. |
| `ConsoleStep` | [web/src/components/ConsoleStep/ConsoleStep.tsx]() | Handles log streaming and expansion logic for individual pipeline steps. |
| `RunPipelineModal` | [web/src/components/RunPipelineModal/RunPipelineModal.tsx]() | Modal for triggering manual pipeline executions on specific branches. |

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-109](), [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-32](), [web/src/components/PluginsPanel/PluginsPanel.tsx:113-113](), [web/src/pages/ExecutionList/ExecutionList.tsx:55-55](), [web/src/pages/Execution/Execution.tsx:39-39](), [web/src/components/ConsoleStep/ConsoleStep.tsx:37-37](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:47-47]()

---

# Page: Pipeline Configuration and Plugin System

# Pipeline Configuration and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss](web/src/components/NewPipelineModal/NewPipelineModal.module.scss)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts](web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts)
- [web/src/components/NewPipelineModal/NewPipelineModal.tsx](web/src/components/NewPipelineModal/NewPipelineModal.tsx)
- [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx](web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx)
- [web/src/components/PipelineConfigPanel/types.ts](web/src/components/PipelineConfigPanel/types.ts)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss](web/src/components/PluginsPanel/PluginsPanel.module.scss)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts](web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts)
- [web/src/components/PluginsPanel/PluginsPanel.tsx](web/src/components/PluginsPanel/PluginsPanel.tsx)
- [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx](web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss](web/src/components/RunPipelineModal/RunPipelineModal.module.scss)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts](web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts)
- [web/src/components/RunPipelineModal/RunPipelineModal.tsx](web/src/components/RunPipelineModal/RunPipelineModal.tsx)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/EditorUtils.ts](web/src/components/SourceCodeEditor/EditorUtils.ts)
- [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx](web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx)
- [web/src/pages/AddUpdatePipeline/Constants.ts](web/src/pages/AddUpdatePipeline/Constants.ts)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json)

</details>



This document covers the pipeline configuration system that enables users to create, edit, and manage CI/CD pipelines through a visual interface. The system provides a split-screen editor combining YAML editing with a visual plugins panel for configuring pipeline steps and stages.

For information about pipeline execution and monitoring, see [Pipeline Execution and Live Logs](#4.4). For details about the broader CI/CD system architecture, see [CI/CD Pipeline System](#4).

## Architecture Overview

The pipeline configuration system consists of three main components: a YAML editor with code lens support, a visual plugins panel for step configuration, and modal dialogs for pipeline lifecycle management.

### Pipeline Configuration Architecture

```mermaid
graph TD
    subgraph "Pipeline Configuration UI"
        AddUpdatePipeline["AddUpdatePipeline.tsx"]
        AdvancedEditor["AdvancedSourceCodeEditor.tsx"]
        PluginsPanel["PluginsPanel.tsx"]
        PipelineConfigPanel["PipelineConfigPanel.tsx"]
    end
    
    subgraph "Modal Components"
        NewPipelineModal["NewPipelineModal.tsx"]
        RunPipelineModal["RunPipelineModal.tsx"]
    end
    
    subgraph "Step Configuration"
        RunStep["RunStep.tsx"]
        StepCategories["Plugin Categories"]
        StepForms["Dynamic Forms"]
    end
    
    subgraph "Schema Validation"
        SchemaV1["pipeline-schema-v1.json"]
        SchemaV0["pipeline-schema-v0.json"]
        YAMLParser["yaml.parse()"]
    end
    
    subgraph "Backend API"
        PipelineAPI["/api/v1/repos/.../pipelines"]
        CommitAPI["/api/v1/repos/.../commits"]
        ExecutionAPI["/api/v1/repos/.../executions"]
    end
    
    AddUpdatePipeline --> AdvancedEditor
    AddUpdatePipeline --> PipelineConfigPanel
    PipelineConfigPanel --> PluginsPanel
    PluginsPanel --> RunStep
    PluginsPanel --> StepCategories
    
    AdvancedEditor --> SchemaV1
    AdvancedEditor --> SchemaV0
    AdvancedEditor --> YAMLParser
    
    AddUpdatePipeline --> PipelineAPI
    AddUpdatePipeline --> CommitAPI
    NewPipelineModal --> PipelineAPI
    RunPipelineModal --> ExecutionAPI
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-118](), [web/src/components/PluginsPanel/PluginsPanel.tsx:113-126](), [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx:1-100](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:56-59]()

### Data Flow and State Synchronization

The system maintains a bidirectional sync between the YAML text and the visual form state. When a user clicks a CodeLens in the editor, it populates the `entityDataFromYAML` state, which the `PluginsPanel` uses to render the appropriate configuration form.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User clicks 'edit' on YAML line"]
        FormChange["User changes step name in UI"]
    end

    subgraph "Code Entity Space"
        HandleLens["handleOnCodeLensClick()"]
        EntityState["entityDataFromYAML"]
        VisitUpdate["visitAndUpdateYAMLNode()"]
        SetIn["YAMLMap.setIn()"]
    end

    UserAction --> HandleLens
    HandleLens --> EntityState
    FormChange --> VisitUpdate
    VisitUpdate --> SetIn
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:263-270](), [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:112-141](), [web/src/components/PluginsPanel/PluginsPanel.tsx:149-161]()

## YAML Editor System

The YAML editor provides advanced editing capabilities with schema validation, code lens integration, and real-time synchronization with the visual plugins panel.

### Editor Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `AdvancedSourceCodeEditor` | Main editor wrapper | Code lens, debounced updates, schema validation [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-36]() |
| `SourceCodeEditorWithRef` | Monaco editor integration | Forwarded refs, editor lifecycle management [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx:1-100]() |

The editor supports two pipeline schema versions defined in `Constants.ts`:
- **V1 Schema**: Modern Harness pipeline format with stages and steps. [web/src/pages/AddUpdatePipeline/Constants.ts:19-19]()
- **V0 Schema**: Legacy Drone pipeline format. [web/src/pages/AddUpdatePipeline/Constants.ts:18-18]()

### Code Lens Integration

The editor implements code lens functionality to provide inline editing actions. For example, steps in the YAML display an "edit" button that opens the `PluginsPanel`.

```typescript
// Code lens configuration for steps in AdvancedSourceCodeEditor
const codeLensConfigs = [
  {
    containerName: 'steps',
    commands: [
      {
        title: getString('edit'),
        onClick: handleOnCodeLensClick,
        args: [{ entity: PipelineEntity.STEP, action: Action.EDIT }]
      }
    ]
  }
]
```

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:72-108](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:151-160]()

## Plugins Panel System

The `PluginsPanel` provides a visual interface for configuring pipeline steps and plugins. It manages three views: `Category`, `Listing`, and `Configuration`. [web/src/components/PluginsPanel/PluginsPanel.tsx:97-101]()

### Plugin Categories and Discovery

The system supports two main plugin categories:
1.  **Harness (`run`)**: Native steps like the "Run" step. [web/src/components/PluginsPanel/PluginsPanel.tsx:109-111]()
2.  **Drone (`plugin`)**: External plugins fetched from the backend. [web/src/components/PluginsPanel/PluginsPanel.tsx:135-144]()

Plugins are discovered via the `/api/v1/plugins` endpoint, which is fetched in `fetchAllPlugins`. [web/src/components/PluginsPanel/PluginsPanel.tsx:203-215]()

### Dynamic Form Generation

The panel generates forms dynamically based on a plugin's specification. It supports various `ValueType` enums including `STRING`, `BOOLEAN`, `NUMBER`, `ARRAY`, and `OBJECT`. [web/src/components/PluginsPanel/PluginsPanel.tsx:66-72]()

Complex types use specialized components:
- `MultiList`: For `ARRAY` types. [web/src/components/PluginsPanel/PluginsPanel.tsx:41-41]()
- `MultiMap`: For `OBJECT` types. [web/src/components/PluginsPanel/PluginsPanel.tsx:42-42]()

### Run Step Configuration

The `RunStep` component handles the specific configuration for native Harness run steps, including container images, scripts, and environment variables. [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx:1-200]()

## Pipeline Management Workflow

### Creation and Execution

Pipelines are managed through specialized hooks and modals:

| Modal / Hook | Purpose | API Path |
|--------------|---------|----------|
| `useNewPipelineModal` | Creates a new pipeline entry in the DB. | `/api/v1/repos/${repoPath}/+/pipelines` [web/src/components/NewPipelineModal/NewPipelineModal.tsx:59-62]() |
| `useRunPipelineModal` | Triggers a new execution of a pipeline. | `/api/v1/repos/${repoPath}/+/pipelines/${pipeline}/executions` [web/src/components/RunPipelineModal/RunPipelineModal.tsx:56-59]() |
| `AddUpdatePipeline` | The main editor page for YAML and Plugins. | `/api/v1/repos/${repoPath}/+/commits` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:147-150]() |

### Save and Run Actions

The `AddUpdatePipeline` page provides a `SplitButton` to handle different save/run combinations:
- `SAVE`: Commits the YAML changes to the repository. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:128-131]()
- `RUN`: Opens the execution modal. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:133-136]()
- `SAVE_AND_RUN`: Commits changes and then triggers execution. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:138-141]()

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:87-96](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:61-84]()

## Backend Storage and Models

The backend manages pipelines and executions through dedicated stores and types.

### Data Models

```mermaid
classDiagram
    class TypesPipeline {
        +string identifier
        +string config_path
        +string default_branch
        +int64 repo_id
    }
    class TypesExecution {
        +int64 id
        +int64 pipeline_id
        +int64 number
        +string status
        +string branch
    }
    TypesPipeline "1" -- "*" TypesExecution : has
```

**Sources:** [web/src/services/code/index.ts](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:36-36](), [web/src/components/NewPipelineModal/NewPipelineModal.tsx:36-36]()

### Database Stores and API Endpoints

The frontend interacts with the following primary backend resource paths for pipeline management:

*   **Pipeline CRUD**: `POST /api/v1/repos/${repoPath}/+/pipelines` is used by `useNewPipelineModal` to register a new pipeline. [web/src/components/NewPipelineModal/NewPipelineModal.tsx:59-62]()
*   **Pipeline Retrieval**: `GET /api/v1/repos/${repoPath}/+/pipelines/${pipeline}` fetches the metadata required to locate the YAML config. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:153-157]()
*   **Execution Trigger**: `POST /api/v1/repos/${repoPath}/+/pipelines/${pipeline}/executions` starts a new run. [web/src/components/RunPipelineModal/RunPipelineModal.tsx:56-59]()
*   **YAML Commits**: `POST /api/v1/repos/${repoPath}/+/commits` persists the YAML changes to the Git repository. [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:147-150]()

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:147-157](), [web/src/components/NewPipelineModal/NewPipelineModal.tsx:59-62](), [web/src/components/RunPipelineModal/RunPipelineModal.tsx:56-59]()

---

# Page: Advanced YAML Editor and CodeLens

# Advanced YAML Editor and CodeLens

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/CommitModalButton/CommitModalButton.module.scss](web/src/components/CommitModalButton/CommitModalButton.module.scss)
- [web/src/components/CommitModalButton/CommitModalButton.module.scss.d.ts](web/src/components/CommitModalButton/CommitModalButton.module.scss.d.ts)
- [web/src/components/CommitModalButton/CommitModalButton.tsx](web/src/components/CommitModalButton/CommitModalButton.tsx)
- [web/src/components/CommitModalButton/useCommitSuggestionModal.tsx](web/src/components/CommitModalButton/useCommitSuggestionModal.tsx)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss](web/src/components/NewPipelineModal/NewPipelineModal.module.scss)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts](web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts)
- [web/src/components/NewPipelineModal/NewPipelineModal.tsx](web/src/components/NewPipelineModal/NewPipelineModal.tsx)
- [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx](web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx)
- [web/src/components/PipelineConfigPanel/types.ts](web/src/components/PipelineConfigPanel/types.ts)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss](web/src/components/PluginsPanel/PluginsPanel.module.scss)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts](web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts)
- [web/src/components/PluginsPanel/PluginsPanel.tsx](web/src/components/PluginsPanel/PluginsPanel.tsx)
- [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx](web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss](web/src/components/RunPipelineModal/RunPipelineModal.module.scss)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts](web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts)
- [web/src/components/RunPipelineModal/RunPipelineModal.tsx](web/src/components/RunPipelineModal/RunPipelineModal.tsx)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/EditorUtils.ts](web/src/components/SourceCodeEditor/EditorUtils.ts)
- [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/SourceCodeEditor.tsx](web/src/components/SourceCodeEditor/SourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx](web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx)
- [web/src/hooks/useGetResourceContent.ts](web/src/hooks/useGetResourceContent.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx)
- [web/src/pages/AddUpdatePipeline/Constants.ts](web/src/pages/AddUpdatePipeline/Constants.ts)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss.d.ts](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.module.scss.d.ts)
- [web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx](web/src/pages/RepositoryFileEdit/FileEditor/FileEditor.tsx)
- [web/src/pages/RepositoryFileEdit/RepositoryFileEdit.module.scss](web/src/pages/RepositoryFileEdit/RepositoryFileEdit.module.scss)
- [web/src/pages/RepositoryFileEdit/RepositoryFileEdit.tsx](web/src/pages/RepositoryFileEdit/RepositoryFileEdit.tsx)

</details>



This document describes the Monaco-based YAML editor used for pipeline configuration, including its CodeLens integration for inline entity editing, schema validation capabilities, and bidirectional synchronization between form UI and YAML text through AST manipulation. For information about the plugin system and form generation that works with this editor, see [Pipeline Configuration and Plugin System](#4.1). For details on pipeline schema versions, see [Pipeline Schema Versions](#4.3).

## Overview

The Advanced YAML Editor is a Monaco-based code editor that provides an enhanced pipeline editing experience with inline CodeLens actions, JSON schema validation, and seamless synchronization between visual form editing and raw YAML text. The system enables users to click "Edit" or "Add" buttons that appear directly in the editor to open form-based configuration panels, with changes automatically reflected in the YAML text using AST manipulation to preserve formatting and comments.

The editor is implemented in `web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx` as a wrapper around the base Monaco editor, adding CodeLens functionality and YAML-aware editing features.

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:1-196](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:1-523]()

## Component Architecture

```mermaid
graph TB
    subgraph "AddUpdatePipeline Page"
        Page["AddUpdatePipeline Component"]
        EditorRef["editorRef: MonacoCodeEditorRef"]
        YAMLState["pipelineYAML: string"]
    end
    
    subgraph "Advanced Editor"
        AdvEditor["AdvancedSourceCodeEditor"]
        EditorRefInternal["editorRef: MonacoCodeEditorRef"]
        CodeLensHook["useCodeLenses hook"]
        EntityDataState["entityYAMLData state"]
        FieldDataState["entityFieldData state"]
    end
    
    subgraph "Monaco Editor"
        Monaco["SourceCodeEditorWithRef"]
        MonacoCore["Monaco IStandaloneCodeEditor"]
        SchemaValidation["YAML Schema Validation"]
        CodeLensProvider["CodeLens Provider"]
    end
    
    subgraph "PluginsPanel"
        Panel["PipelineConfigPanel"]
        Plugins["PluginsPanel"]
        Forms["Form Components"]
    end
    
    subgraph "YAML Processing"
        YAMLParser["yaml.parse()"]
        YAMLDoc["yaml.parseDocument()"]
        ASTManipulation["AST Node Manipulation"]
    end
    
    Page --> AdvEditor
    Page --> Panel
    Page --> YAMLState
    
    AdvEditor --> Monaco
    AdvEditor --> CodeLensHook
    AdvEditor --> EntityDataState
    AdvEditor --> FieldDataState
    
    Monaco --> MonacoCore
    Monaco --> SchemaValidation
    Monaco --> CodeLensProvider
    
    CodeLensHook --> MonacoCore
    CodeLensProvider --> EntityDataState
    
    EntityDataState --> Panel
    FieldDataState --> Panel
    
    Panel --> Plugins
    Plugins --> Forms
    
    Forms --> ASTManipulation
    ASTManipulation --> YAMLDoc
    YAMLDoc --> YAMLState
    
    MonacoCore --> YAMLParser
```

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:32-196](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:109-523]()

## Monaco Editor Configuration and Schema Validation

The editor is configured with YAML language support and JSON schema validation to provide IntelliSense, error highlighting, and auto-completion based on the pipeline schema version.

### Schema Selection

Two schema versions are supported, selected based on the pipeline file path suffixes defined in `Constants.ts`:

| Schema Version | File Pattern | Schema File |
|---------------|--------------|-------------|
| V0 (Drone) | `.drone.yml`, `.drone.yaml` | `pipeline-schema-v0.json` |
| V1 (Harness) | `.harness/*.yaml` | `pipeline-schema-v1.json` |

The schema is determined in [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:174-180]():

```typescript
useEffect(() => {
  setYAMLVersion(
    DRONE_CONFIG_YAML_FILE_SUFFIXES.find((suffix: string) => 
      pipelineData?.config_path?.endsWith(suffix))
      ? YamlVersion.V0
      : YamlVersion.V1
  )
}, [pipelineData])
```

### Editor Instantiation

The editor is instantiated with schema validation enabled. The `MonacoSourceCodeEditor` component uses `setDiagnosticsOptions` from `monaco-yaml` to attach the JSON schema in [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx:75-91]():

```typescript
useEffect(() => {
  if (language === 'yaml' && schema) {
    setDiagnosticsOptions({
      validate: true,
      enableSchemaRequest: false,
      hover: true,
      completion: true,
      schemas: [
        {
          fileMatch: ['*'],
          schema,
          uri: 'https://github.com/harness/harness-schema'
        }
      ]
    })
  }
}, [language, schema])
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:174-180](), [web/src/components/SourceCodeEditor/MonacoSourceCodeEditor.tsx:75-91](), [web/src/pages/AddUpdatePipeline/Constants.ts:25-27]()

## CodeLens System

CodeLens provides inline, clickable commands that appear directly in the YAML editor above specific entities (like steps). These commands enable users to edit or add entities without manually parsing YAML structure.

### CodeLens Configuration

CodeLens configurations define where CodeLens commands appear and what actions they trigger. The configurations are defined in [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:72-108]():

```typescript
const codeLensConfigs = useMemo<CodeLensConfig[]>(
  () => [
    {
      containerName: 'steps',  // Show above "steps" arrays
      commands: [
        {
          title: getString('edit'),
          onClick: (...args) => handleOnCodeLensClick(args),
          args: [
            {
              entity: PipelineEntity.STEP,
              action: Action.EDIT,
              highlightSelection: true
            } as CodeLensClickMetaData
          ]
        }
      ]
    },
    {
      name: 'steps',  // Show at "steps" property
      commands: [
        {
          title: getString('addLabel'),
          onClick: (...args) => handleOnCodeLensClick(args),
          args: [
            {
              entity: PipelineEntity.STEP,
              action: Action.ADD,
              highlightSelection: false
            } as CodeLensClickMetaData
          ]
        }
      ]
    }
  ],
  []
)
```

### CodeLens Data Structure

```mermaid
graph LR
    subgraph "CodeLens Configuration"
        Config["CodeLensConfig"]
        ContainerName["containerName: 'steps'"]
        Name["name: 'steps'"]
        Commands["commands: Command[]"]
    end
    
    subgraph "Command Entity"
        Cmd["Command"]
        Title["title: string"]
        OnClick["onClick: function"]
        Args["args: CodeLensClickMetaData[]"]
    end
    
    subgraph "Metadata Entity"
        Meta["CodeLensClickMetaData"]
        Entity["entity: PipelineEntity"]
        Action["action: Action.EDIT | ADD"]
        Highlight["highlightSelection: boolean"]
    end
    
    Config --> ContainerName
    Config --> Name
    Config --> Commands
    
    Commands --> Cmd
    Cmd --> Title
    Cmd --> OnClick
    Cmd --> Args
    
    Args --> Meta
    Meta --> Entity
    Meta --> Action
    Meta --> Highlight
```

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:72-110](), [web/src/components/PipelineConfigPanel/types.ts:1-14]()

### CodeLens Click Handler

When a CodeLens command is clicked, the handler extracts the entity data from the YAML and prepares it for form editing:

**CodeLens Click Flow:**

```mermaid
sequenceDiagram
    participant User
    participant CodeLens as "CodeLens Command"
    participant Handler as "handleOnCodeLensClick"
    participant Parser as "yaml.parse()"
    participant State as "entityYAMLData state"
    participant Panel as "PipelineConfigPanel"
    participant Highlight as "highlightInsertedYAML"
    
    User->>CodeLens: Click "Edit" on step
    CodeLens->>Handler: path, range, metadata
    Handler->>Parser: Parse YAML model.getValue()
    Parser-->>Handler: Parsed YAML object
    Handler->>Handler: Extract entity at path
    Handler->>State: setEntityYAMLData({ isUpdate, pathToField, range, formData })
    State->>Panel: entityYAMLData prop updated
    Panel->>Panel: Render PluginsPanel with form
    
    alt highlightSelection is true
        Handler->>Highlight: highlightInsertedYAML({ range, editor })
        Highlight->>Highlight: Create decoration
        Highlight->>Highlight: Scroll to entity
    end
```

The handler implementation in [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:112-141]() uses `lodash.get` to extract the specific YAML segment corresponding to the CodeLens path.

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:112-141](), [web/src/components/SourceCodeEditor/EditorUtils.ts:20-52]()

## YAML AST Manipulation

The system uses the `yaml` library's AST (Abstract Syntax Tree) manipulation capabilities to update YAML text while preserving formatting, comments, and structure.

### AST Update Process

When a form is submitted, the `visitAndUpdateYAMLNode` function updates the YAML AST at the specified path. This is implemented in [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:263-341]().

**Key Operations:**
1. **Parse YAML into AST:** Uses `parseDocument(editorYAMLRef.current)` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:266]().
2. **Update Fields:** Iterates through form fields and uses `yamlDocument.setIn(iterablePathForField, fieldValue)` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:281]().
3. **Handle Type Conversions:** When converting a `Scalar` to a `YAMLMap`, it manually copies comments to ensure they are not lost [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:298-317]().
4. **Serialize:** Converts the AST back to a string using `yamlDocument.toString()` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:334]().

### Preserving Comments and Formatting

The AST manipulation preserves comments by copying the `comment` field from the existing `Scalar` node to the new `YAMLMap` items during conversion:

```typescript
const existingFieldInYamlAST = yamlDocument.getIn(iterablePathForField, true) as Scalar
if (existingFieldInYamlAST && existingFieldInYamlAST.type === yamlNS.Scalar.PLAIN) {
  // ... conversion logic ...
  const mapFields: Pair[] = (fieldMapToBeInserted.items as Pair[]).map((item: Pair) => {
    const fieldComment = existingFieldInYamlAST.comment
    if ((item.value as Scalar).value === existingFieldInYamlAST.value && fieldComment) {
      set(item.value as Scalar, 'comment', fieldComment)
      return item
    }
    return item
  })
}
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:263-341](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:21-22]()

## Bidirectional Sync Between Forms and YAML

The editor maintains bidirectional synchronization between the YAML text and form UI, allowing users to edit in either mode without losing changes.

### YAML → Form Sync

When a CodeLens "Edit" command is clicked or when YAML is edited directly, the form is populated with current YAML values. The form's initial values are computed from YAML in [web/src/components/PluginsPanel/PluginsPanel.tsx:500-529]():

```typescript
const getInitialFormValuesFromYAML = useCallback(
  ({ pathToField, formData }: { pathToField: string[]; formData: PluginFormDataInterface }): PluginInputs => {
    // ... logic to map YAML keys to Formik field names ...
  },
  []
)
```

### Form → YAML Sync

When the form is submitted, changes are applied to the YAML AST. The submission handler in [web/src/components/PluginsPanel/PluginsPanel.tsx:640-658]() packages the form values and triggers the AST update via the `onPluginAddUpdate` callback.

### Real-Time Field Updates and Sync Toolbar

The editor tracks fine-grained field updates as the user types. If the user edits YAML while a form is open, a "sync toolbar" appears offering to refresh the form.

Field update detection in [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:144-172]() uses `getDocumentSymbols` and `getPathFromRange` to determine if the edit happened within the active form's scope.

**Sync Toolbar Implementation:**
The toolbar allows users to either `refresh` the form with the new YAML values or `discard` the sync notification [web/src/components/PluginsPanel/PluginsPanel.tsx:534-568]().

**Sources:** [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx:144-181](), [web/src/components/PluginsPanel/PluginsPanel.tsx:500-529](), [web/src/components/PluginsPanel/PluginsPanel.tsx:534-568](), [web/src/components/PluginsPanel/PluginsPanel.tsx:640-658]()

## Entity Highlighting

The editor provides visual feedback by highlighting the relevant YAML region and scrolling it into view.

### Highlight Implementation

The `highlightInsertedYAML` function in `web/src/components/SourceCodeEditor/EditorUtils.ts` creates a Monaco decoration and auto-scrolls:

```typescript
export const highlightInsertedYAML = ({ range, editor, style }: { ... }): NodeJS.Timeout => {
  const pluginInputDecoration: editor.IModelDeltaDecoration = {
    range,
    options: {
      isWholeLine: false,
      className: style.highlight
    }
  }
  // ... scroll and reveal logic ...
  const decorations = editor.createDecorationsCollection([pluginInputDecoration])
  return setTimeout(() => { decorations.clear() }, 8000)
}
```

The highlight style is defined in `web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss` using `var(--primary-1)`.

**Sources:** [web/src/components/SourceCodeEditor/EditorUtils.ts:20-52](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss:92-94]()

## Type Definitions and Schema Reference

### Key Type Definitions

| Type | Location | Purpose |
|------|----------|---------|
| `EntityAddUpdateInterface` | [web/src/components/PluginsPanel/PluginsPanel.tsx:49-54]() | Data structure for entity operations (path, range, formData) |
| `CodeLensClickMetaData` | [web/src/components/PipelineConfigPanel/types.ts:10-14]() | Metadata for CodeLens click events |
| `YamlVersion` | [web/src/pages/AddUpdatePipeline/Constants.ts:17-20]() | Enum for V0 (Drone) and V1 (Harness) schemas |
| `MonacoCodeEditorRef` | [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx:24]() | Reference type for the Monaco instance |

### Schema Files

| Schema | Location | Covers |
|--------|----------|--------|
| V1 Schema | `web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json` | Harness pipeline format (stages, steps, strategies) |
| V0 Schema | `web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json` | Drone pipeline format |

**Sources:** [web/src/components/PluginsPanel/PluginsPanel.tsx:49-54](), [web/src/components/PipelineConfigPanel/types.ts:10-14](), [web/src/pages/AddUpdatePipeline/Constants.ts:17-20](), [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json:1-100](), [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json:1-72]()

---

# Page: Pipeline Schema Versions

# Pipeline Schema Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.local.env](.local.env)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/api/controller/githook/client.go](app/api/controller/githook/client.go)
- [app/pipeline/runner/runner.go](app/pipeline/runner/runner.go)
- [app/pipeline/runner/runner_test.go](app/pipeline/runner/runner_test.go)
- [infraprovider/docker_client_factory.go](infraprovider/docker_client_factory.go)
- [infraprovider/docker_client_factory_test.go](infraprovider/docker_client_factory_test.go)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss](web/src/components/NewPipelineModal/NewPipelineModal.module.scss)
- [web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts](web/src/components/NewPipelineModal/NewPipelineModal.module.scss.d.ts)
- [web/src/components/NewPipelineModal/NewPipelineModal.tsx](web/src/components/NewPipelineModal/NewPipelineModal.tsx)
- [web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx](web/src/components/PipelineConfigPanel/PipelineConfigPanel.tsx)
- [web/src/components/PipelineConfigPanel/types.ts](web/src/components/PipelineConfigPanel/types.ts)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss](web/src/components/PluginsPanel/PluginsPanel.module.scss)
- [web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts](web/src/components/PluginsPanel/PluginsPanel.module.scss.d.ts)
- [web/src/components/PluginsPanel/PluginsPanel.tsx](web/src/components/PluginsPanel/PluginsPanel.tsx)
- [web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx](web/src/components/PluginsPanel/Steps/HarnessSteps/RunStep/RunStep.tsx)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss](web/src/components/RunPipelineModal/RunPipelineModal.module.scss)
- [web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts](web/src/components/RunPipelineModal/RunPipelineModal.module.scss.d.ts)
- [web/src/components/RunPipelineModal/RunPipelineModal.tsx](web/src/components/RunPipelineModal/RunPipelineModal.tsx)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.module.scss.d.ts)
- [web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx](web/src/components/SourceCodeEditor/AdvancedSourceCodeEditor.tsx)
- [web/src/components/SourceCodeEditor/EditorUtils.ts](web/src/components/SourceCodeEditor/EditorUtils.ts)
- [web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx](web/src/components/SourceCodeEditor/SourceCodeEditorWithRef.tsx)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.module.scss.d.ts)
- [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx](web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx)
- [web/src/pages/AddUpdatePipeline/Constants.ts](web/src/pages/AddUpdatePipeline/Constants.ts)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json)
- [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json](web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json)

</details>



## Purpose and Scope

This document describes the two pipeline schema versions supported in Harness Gitness: **V0 (Drone)** and **V1 (Harness)**. It covers how the system detects which schema version to use, the structural differences between the two formats, and how the runner infrastructure handles execution. For information about pipeline configuration and editing workflows, see [Pipeline Configuration and Plugin System](). For details on the Monaco editor implementation, see [Advanced YAML Editor and CodeLens]().

## Schema Version Enumeration

The system defines two schema versions in the `YamlVersion` enum to distinguish between legacy Drone formats and the native Harness format.

| Version | Description | Legacy |
|---------|-------------|---------|
| `V0` | Drone-compatible pipeline format | Yes |
| `V1` | Harness native pipeline format | No |

**Sources:** [web/src/pages/AddUpdatePipeline/Constants.ts:17-20]()

## Schema Version Detection

The system determines which schema version to use based on the pipeline configuration file path. The detection logic follows this decision tree:

Title: Schema Version Detection Flow
```mermaid
flowchart TD
    Start["Pipeline Metadata Loaded<br/>pipelineData.config_path"]
    CheckSuffix{"Does config_path end with<br/>.drone.yml or .drone.yaml?"}
    CheckV1Regex{"Does path match<br/>V1_SCHEMA_YAML_FILE_REGEX?"}
    SetV0["setYAMLVersion(YamlVersion.V0)"]
    SetV1["setYAMLVersion(YamlVersion.V1)"]
    LoadSchema["Load corresponding schema:<br/>pipelineSchemaV0 or pipelineSchemaV1"]
    
    Start --> CheckSuffix
    CheckSuffix -->|"Yes"| SetV0
    CheckSuffix -->|"No"| CheckV1Regex
    CheckV1Regex -->|"Yes"| SetV1
    CheckV1Regex -->|"No (Default)"| SetV1
    SetV0 --> LoadSchema
    SetV1 --> LoadSchema
```

The detection constants and logic:

```typescript
// Constants defining Drone file suffixes
export const DRONE_CONFIG_YAML_FILE_SUFFIXES = ['.drone.yml', '.drone.yaml']
// Regex for V1 specific files
export const V1_SCHEMA_YAML_FILE_REGEX = /^(.*v1\.ya?ml)$/i

// Detection logic in AddUpdatePipeline.tsx
useEffect(() => {
  setYAMLVersion(
    DRONE_CONFIG_YAML_FILE_SUFFIXES.find((suffix: string) => 
      pipelineData?.config_path?.endsWith(suffix)
    ) ? YamlVersion.V0 : YamlVersion.V1
  )
}, [pipelineData])
```

**Sources:** [web/src/pages/AddUpdatePipeline/Constants.ts:25-27](), [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:174-180]()

## V0 (Drone) Schema Structure

The V0 schema maintains compatibility with Drone CI's pipeline format. It uses a flat structure with steps defined directly at the top level.

### Starter Pipeline Template
The `StarterPipelineV0` object provides a baseline configuration for new Drone pipelines [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:74-85]().

```yaml
kind: pipeline
type: docker
name: default
steps:
  - name: test
    image: alpine
    commands:
      - echo hello world
```

### Schema Properties
The V0 schema is defined in `pipeline-schema-v0.json` and includes standard Drone properties like `image` and `commands` at the step level.

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:74-85](), [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v0.json:1-73]()

## V1 (Harness) Schema Structure

The V1 schema uses a hierarchical structure with explicit versioning, supporting advanced features like stages and multiple step types.

### Starter Pipeline Template
The `StarterPipelineV1` object is the default for native Harness pipelines [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:49-72]().

```yaml
version: 1
kind: pipeline
spec:
  stages:
    - name: build
      type: ci
      spec:
        steps:
          - name: build
            type: run
            spec:
              container: alpine
              script: echo "hello world"
```

### Schema Properties
The V1 schema, defined in `pipeline-schema-v1.json`, utilizes a `spec` block for both the pipeline and its stages/steps. It supports multiple `kind` values including `pipeline`, `plugin`, and `template` [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json:15-23]().

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:49-72](), [web/src/pages/AddUpdatePipeline/schema/pipeline-schema-v1.json:1-200]()

## Structural Comparison

Title: Schema Structural Comparison
```mermaid
graph TB
    subgraph "V0 Schema (Drone)"
        V0Root["Pipeline Root"]
        V0Steps["steps[]"]
        V0Step["Step"]
        V0Props["Properties:<br/>- name<br/>- image<br/>- commands[]"]
        
        V0Root --> V0Steps
        V0Steps --> V0Step
        V0Step --> V0Props
    end
    
    subgraph "V1 Schema (Harness)"
        V1Root["Pipeline Root<br/>version: 1"]
        V1Spec["spec"]
        V1Stages["stages[]"]
        V1Stage["Stage<br/>type: ci"]
        V1StageSpec["spec"]
        V1Steps["steps[]"]
        V1Step["Step<br/>type: run"]
        V1StepSpec["spec"]
        V1Props["Properties:<br/>- container<br/>- script"]
        
        V1Root --> V1Spec
        V1Spec --> V1Stages
        V1Stages --> V1Stage
        V1Stage --> V1StageSpec
        V1StageSpec --> V1Steps
        V1Steps --> V1Step
        V1Step --> V1StepSpec
        V1StepSpec --> V1Props
    end
```

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:49-85]()

## Pipeline Runner Infrastructure

The backend infrastructure in `app/pipeline/runner/runner.go` utilizes a dual-runner approach to support both schema versions. The `NewExecutionRunner` function initializes both a legacy runner for V0 and a modern runner for V1.

Title: Pipeline Runner Initialization
```mermaid
graph TD
    Config["types.Config"]
    Client["runnerclient.Client"]
    
    subgraph "app/pipeline/runner/runner.go"
        NewRunner["NewExecutionRunner()"]
        LegacyRunner["runtime.Runner (Legacy)"]
        V1Runner["runtime2.Runner"]
        
        NewRunner --> LegacyRunner
        NewRunner --> V1Runner
        V1Runner -.->|"LegacyRunner field"| LegacyRunner
    end
    
    subgraph "Docker Engine Integration"
        D1["engine.NewEnv() (V0)"]
        D2["engine2.NewEnv() (V1)"]
    end
    
    LegacyRunner --> D1
    V1Runner --> D2
```

### Docker Configuration and Negotiation
The runner automatically negotiates the Docker API version with the host daemon via `dockerclient.WithAPIVersionNegotiation()` to ensure compatibility with newer Docker versions (e.g., Docker 29.0+) [app/pipeline/runner/runner.go:61]().

- **Environment Overrides:** `GITNESS_DOCKER_HOST` and `GITNESS_DOCKER_API_VERSION` can be set in `.local.env` or the environment to override defaults [app/pipeline/runner/runner.go:63-69]().
- **Privileged Plugins:** Certain plugins (e.g., `plugins/docker`, `plugins/ecr`) are hardcoded to run with privileged capabilities [app/pipeline/runner/runner.go:45-51]().

**Sources:** [app/pipeline/runner/runner.go:73-141](), [app/pipeline/runner/runner.go:45-71](), [.local.env:11-30]()

## UI Integration and Feature Support

The UI dynamically adjusts available features and schema validation based on the detected `yamlVersion`.

Title: UI Feature Availability by Schema Version
```mermaid
graph TD
    Version["YamlVersion"]
    Editor["AdvancedSourceCodeEditor"]
    ConfigPanel["PipelineConfigPanel"]
    PluginsPanel["PluginsPanel"]
    
    Version -->|"V0"| Editor
    Version -->|"V1"| Editor
    Version -->|"V1"| ConfigPanel
    Version -->|"V1"| PluginsPanel
    
    subgraph "web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx"
        V0Schema["pipelineSchemaV0"]
        V1Schema["pipelineSchemaV1"]
    end
    
    Editor -->|"schema prop"| V0Schema
    Editor -->|"schema prop"| V1Schema
```

### Feature Support Matrix

| Feature | V0 (Drone) | V1 (Harness) | Implementation |
|---------|------------|--------------|----------------|
| Visual Config Panel | No | Yes | `PipelineConfigPanel` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:507-513]() |
| CodeLens (Edit/Add) | No | Yes | `enableCodeLens` prop [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:499]() |
| Step Selection | No | Yes | `PluginsPanel` category mapping (`PluginCategory.Harness` vs `PluginCategory.Drone`) [web/src/components/PluginsPanel/PluginsPanel.tsx:92-95]() |
| Schema Validation | Yes | Yes | `schema` prop in `AdvancedSourceCodeEditor` [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:495]() |

**Sources:** [web/src/pages/AddUpdatePipeline/AddUpdatePipeline.tsx:494-514](), [web/src/components/PluginsPanel/PluginsPanel.tsx:92-101](), [web/src/components/PluginsPanel/PluginsPanel.tsx:127-147]()

---

# Page: Pipeline Execution and Live Logs

# Pipeline Execution and Live Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.local.env](.local.env)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [app/api/controller/githook/client.go](app/api/controller/githook/client.go)
- [app/pipeline/runner/runner.go](app/pipeline/runner/runner.go)
- [app/pipeline/runner/runner_test.go](app/pipeline/runner/runner_test.go)
- [infraprovider/docker_client_factory.go](infraprovider/docker_client_factory.go)
- [infraprovider/docker_client_factory_test.go](infraprovider/docker_client_factory_test.go)
- [web/src/RouteDefinitions.ts](web/src/RouteDefinitions.ts)
- [web/src/RouteDestinations.tsx](web/src/RouteDestinations.tsx)
- [web/src/components/Console/Console.module.scss](web/src/components/Console/Console.module.scss)
- [web/src/components/Console/Console.module.scss.d.ts](web/src/components/Console/Console.module.scss.d.ts)
- [web/src/components/Console/Console.tsx](web/src/components/Console/Console.tsx)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss](web/src/components/ConsoleLogs/ConsoleLogs.module.scss)
- [web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts](web/src/components/ConsoleLogs/ConsoleLogs.module.scss.d.ts)
- [web/src/components/ConsoleLogs/ConsoleLogs.tsx](web/src/components/ConsoleLogs/ConsoleLogs.tsx)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss](web/src/components/ConsoleStep/ConsoleStep.module.scss)
- [web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts](web/src/components/ConsoleStep/ConsoleStep.module.scss.d.ts)
- [web/src/components/ConsoleStep/ConsoleStep.tsx](web/src/components/ConsoleStep/ConsoleStep.tsx)
- [web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx](web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss](web/src/components/ExecutionStageList/ExecutionStageList.module.scss)
- [web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts](web/src/components/ExecutionStageList/ExecutionStageList.module.scss.d.ts)
- [web/src/components/ExecutionStageList/ExecutionStageList.tsx](web/src/components/ExecutionStageList/ExecutionStageList.tsx)
- [web/src/layouts/menu/DefaultMenu.tsx](web/src/layouts/menu/DefaultMenu.tsx)
- [web/src/pages/Execution/Execution.module.scss](web/src/pages/Execution/Execution.module.scss)
- [web/src/pages/Execution/Execution.module.scss.d.ts](web/src/pages/Execution/Execution.module.scss.d.ts)
- [web/src/pages/Execution/Execution.tsx](web/src/pages/Execution/Execution.tsx)
- [web/src/pages/ExecutionList/ExecutionList.module.scss](web/src/pages/ExecutionList/ExecutionList.module.scss)
- [web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts](web/src/pages/ExecutionList/ExecutionList.module.scss.d.ts)
- [web/src/pages/ExecutionList/ExecutionList.tsx](web/src/pages/ExecutionList/ExecutionList.tsx)
- [web/src/pages/PipelineList/PipelineList.module.scss](web/src/pages/PipelineList/PipelineList.module.scss)
- [web/src/pages/PipelineList/PipelineList.module.scss.d.ts](web/src/pages/PipelineList/PipelineList.module.scss.d.ts)
- [web/src/pages/PipelineList/PipelineList.tsx](web/src/pages/PipelineList/PipelineList.tsx)

</details>



This page documents the pipeline execution lifecycle, the user interface for monitoring executions, and the technical implementation of log streaming (Livelogs) within the Gitness platform.

## Overview of Pipeline Execution

Pipeline execution in Gitness follows an asynchronous lifecycle driven by events. When a pipeline is triggered (via Git push, manual run, or webhook), an execution record is created and transitioned through various states such as `PENDING`, `RUNNING`, `SUCCESS`, or `FAILURE`.

### Execution Lifecycle and State Management
The system tracks executions using the `TypesExecution` model. The frontend monitors these states using a combination of REST API polling and Server-Sent Events (SSE) to provide a real-time experience.

*   **Triggering**: Executions are initiated via the `RunPipelineModal` [web/src/pages/ExecutionList/ExecutionList.tsx:116-122]() or automatically by the CI subsystem.
*   **SSE Updates**: The frontend uses the `useSpaceSSE` hook to listen for events like `execution_running`, `execution_updated`, and `execution_completed` [web/src/pages/ExecutionList/ExecutionList.tsx:105-114]().
*   **Status Calculation**: The UI maps backend status enums to visual states using `getStatus` and the `ExecutionStatus` component [web/src/pages/ExecutionList/ExecutionList.tsx:46-47]().

## Execution User Interface

The execution UI is divided into two primary views: the list of historical executions and the detailed view of a single execution.

### Execution Listing (`ExecutionList`)
The `ExecutionList` component provides a paginated table of all runs for a specific pipeline.

*   **Route**: `/:space*/:repoName/pipelines/:pipeline/executions` [web/src/RouteDefinitions.ts:114-114]().
*   **Implementation**: It fetches data from `/api/v1/repos/${repoMetadata?.path}/+/pipelines/${pipeline}/executions` [web/src/pages/ExecutionList/ExecutionList.tsx:78-82]().
*   **Live Timers**: For active runs, the `useLiveTimer` hook updates the duration column in real-time [web/src/pages/ExecutionList/ExecutionList.tsx:170-179]().

### Execution Detail Page (`Execution`)
The `Execution` component provides a deep dive into a specific run, featuring a split-pane view with stage navigation and log output.

*   **Route**: `/:space*/:repoName/pipelines/:pipeline/executions/:execution` [web/src/RouteDefinitions.ts:115-115]().
*   **Header**: The `ExecutionPageHeader` displays commit metadata, author information, and provides a "Cancel" action for running executions via the `cancelExecution` mutation [web/src/components/ExecutionPageHeader/ExecutionPageHeader.tsx:91-94]().
*   **Stage Navigation**: The `ExecutionStageList` allows users to select specific stages of the pipeline [web/src/pages/Execution/Execution.tsx:156-160]().

### Data Flow: Execution Monitoring
```mermaid
sequenceDiagram
    participant Browser as "Execution Page (React)"
    participant SSE as "useSpaceSSE"
    participant API as "Execution Controller"
    participant DB as "ExecutionStore (SQL)"

    Browser->>API: GET /api/v1/.../executions/{num}
    API->>DB: Find Execution Record
    DB-->>Browser: Return TypesExecution
    
    Note over Browser, SSE: Establish SSE Connection for Space
    SSE-->>Browser: Event: execution_running
    Browser->>API: Refetch Execution Data via useGet
    
    API->>SSE: Publish(execution_updated)
    SSE-->>Browser: Real-time UI Update
```
Sources: [web/src/pages/Execution/Execution.tsx:45-53](), [web/src/pages/Execution/Execution.tsx:90-95](), [web/src/pages/ExecutionList/ExecutionList.tsx:105-114]()

## Live Logs and Console Subsystem

The console subsystem is responsible for rendering historical logs and streaming live output from active pipeline steps.

### Log Streaming Architecture
Gitness uses `EventSource` (Server-Sent Events) to stream logs from the runner to the browser.

1.  **ConsoleStep**: This component manages the log state for an individual step [web/src/components/ConsoleStep/ConsoleStep.tsx:37-37]().
2.  **Streaming Logic**: If a step's status is `RUNNING` and the step is expanded, the component initializes a new `EventSource` pointing to the `/stream` endpoint [web/src/components/ConsoleStep/ConsoleStep.tsx:60-73]().
3.  **Log Rendering**: As messages arrive, they are parsed and appended to the DOM using `createStreamedLogLineElement` within the `StreamingLogRef` container [web/src/components/ConsoleStep/ConsoleStep.tsx:74-78]().

### Console Components
| Component | Responsibility |
| :--- | :--- |
| `Console` | Orchestrates the display of stages and their constituent steps [web/src/components/Console/Console.tsx:35-35](). |
| `ConsoleStep` | Handles the expansion/collapse of steps and toggles between historical GET requests and live SSE streams [web/src/components/ConsoleStep/ConsoleStep.tsx:45-53](). |
| `ConsoleLogs` | Renders a static array of `LivelogLine` objects for completed steps [web/src/components/ConsoleLogs/ConsoleLogs.tsx:1-20](). |

Sources: [web/src/components/ConsoleStep/ConsoleStep.tsx:19-35](), [web/src/components/Console/Console.tsx:64-75](), [web/src/components/ConsoleStep/ConsoleStep.tsx:69-73]()

## Pipeline Runner Infrastructure

The execution of pipelines is handled by the `NewExecutionRunner`, which utilizes the Drone runner engine to manage Docker containers.

*   **Docker Integration**: The runner supports automatic API version negotiation with the Docker daemon to ensure compatibility across different environments (Colima, Rancher Desktop, Linux) [app/pipeline/runner/runner.go:55-71]().
*   **Privileged Plugins**: Certain plugins (e.g., `plugins/docker`, `plugins/ecr`) are granted privileged capabilities to support Docker-in-Docker (DinD) workflows [app/pipeline/runner/runner.go:45-51]().
*   **Networking**: Containers are configured with extra hosts (e.g., `host.docker.internal`) on non-macOS systems to allow interaction with the Gitness host [app/pipeline/runner/runner.go:80-83]().

### Entity Mapping: Runner System
```mermaid
classDiagram
    class Runner {
        +Client client
        +Compiler compiler
        +Exec exec
    }
    class NewExecutionRunner {
        +NewExecutionRunner(config, client, resolver)
    }
    class dockerOpts {
        +WithAPIVersionNegotiation()
        +WithHost(host)
    }
    NewExecutionRunner ..> Runner : Creates
    NewExecutionRunner ..> dockerOpts : Configures Docker
```
Sources: [app/pipeline/runner/runner.go:73-77](), [app/pipeline/runner/runner.go:55-61](), [app/pipeline/runner/runner.go:130-138]()

## Summary of Key Functions

| Function/Class | File | Description |
| :--- | :--- | :--- |
| `NewExecutionRunner` | `app/pipeline/runner/runner.go` | Initializes the Docker-based pipeline execution engine [app/pipeline/runner/runner.go:73-77](). |
| `ConsoleStep` | `web/src/components/ConsoleStep/ConsoleStep.tsx` | React component managing the `EventSource` for log streaming [web/src/components/ConsoleStep/ConsoleStep.tsx:37-37](). |
| `useSpaceSSE` | `web/src/hooks/useSpaceSSE.ts` | Hook used to refresh execution lists and details on state change events [web/src/pages/ExecutionList/ExecutionList.tsx:110-114](). |
| `dockerOpts` | `app/pipeline/runner/runner.go` | Configures Docker client options including API version negotiation [app/pipeline/runner/runner.go:55-55](). |

Sources: [app/pipeline/runner/runner.go:73-141](), [web/src/components/ConsoleStep/ConsoleStep.tsx:37-88](), [web/src/pages/ExecutionList/ExecutionList.tsx:105-114]()

---

# Page: Artifact Registry

# Artifact Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/app/api/controller/metadata/artifact_mapper.go](registry/app/api/controller/metadata/artifact_mapper.go)
- [registry/app/api/controller/metadata/base.go](registry/app/api/controller/metadata/base.go)
- [registry/app/api/controller/metadata/get_artifact_detail.go](registry/app/api/controller/metadata/get_artifact_detail.go)
- [registry/app/api/controller/metadata/get_artifact_files.go](registry/app/api/controller/metadata/get_artifact_files.go)
- [registry/app/api/controller/metadata/get_artifacts.go](registry/app/api/controller/metadata/get_artifacts.go)
- [registry/app/api/controller/metadata/get_artifacts_docker_details.go](registry/app/api/controller/metadata/get_artifacts_docker_details.go)
- [registry/app/api/controller/metadata/get_artifacts_helm_details.go](registry/app/api/controller/metadata/get_artifacts_helm_details.go)
- [registry/app/api/controller/metadata/get_artifacts_labels.go](registry/app/api/controller/metadata/get_artifacts_labels.go)
- [registry/app/api/controller/metadata/get_artifacts_summary.go](registry/app/api/controller/metadata/get_artifacts_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_version_summary.go](registry/app/api/controller/metadata/get_artifacts_version_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_versions.go](registry/app/api/controller/metadata/get_artifacts_versions.go)
- [registry/app/api/controller/metadata/get_client_setup_details.go](registry/app/api/controller/metadata/get_client_setup_details.go)
- [registry/app/api/controller/metadata/get_registries.go](registry/app/api/controller/metadata/get_registries.go)
- [registry/app/api/controller/metadata/get_registry.go](registry/app/api/controller/metadata/get_registry.go)
- [registry/app/api/controller/metadata/get_registry_artifacts.go](registry/app/api/controller/metadata/get_registry_artifacts.go)
- [registry/app/api/controller/metadata/update_artifact.go](registry/app/api/controller/metadata/update_artifact.go)
- [registry/app/api/controller/metadata/utils.go](registry/app/api/controller/metadata/utils.go)
- [registry/app/api/openapi/api.yaml](registry/app/api/openapi/api.yaml)
- [registry/app/api/openapi/contracts/artifact/services.gen.go](registry/app/api/openapi/contracts/artifact/services.gen.go)
- [registry/app/api/openapi/contracts/artifact/types.gen.go](registry/app/api/openapi/contracts/artifact/types.gen.go)
- [registry/app/store/database.go](registry/app/store/database.go)
- [registry/app/store/database/artifact.go](registry/app/store/database/artifact.go)
- [registry/app/store/database/registry.go](registry/app/store/database/registry.go)
- [registry/app/store/database/tag.go](registry/app/store/database/tag.go)
- [registry/app/store/database/upstream_proxy.go](registry/app/store/database/upstream_proxy.go)
- [registry/types/artifact.go](registry/types/artifact.go)
- [registry/types/tag.go](registry/types/tag.go)
- [registry/types/upstream_proxy_config.go](registry/types/upstream_proxy_config.go)
- [web/package.json](web/package.json)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



The Artifact Registry is a core component of the Harness platform that provides robust storage, management, and distribution capabilities for software packages. It supports a wide array of formats including Docker, Helm, Maven, NPM, Python, and others, allowing teams to manage software supply chains across different environments.

For information about CI/CD pipeline integration with artifacts, see [CI/CD Pipeline System](#4).

## Architecture Overview

The Artifact Registry follows a layered architecture with clear separation of concerns. It handles requests via a specialized metadata controller and routes them to package-specific logic or OCI-compliant handlers.

### System Components

```mermaid
flowchart TD
    subgraph ClientInterfaces["Client Interfaces"]
        WebUI["Web UI\n(AR MFE)"]
        CLI["CLI Clients\n(Docker, Helm, Maven, etc.)"]
        RESTAPI["REST API"]
    end

    subgraph APILayer["API Layer"]
        Router["router.APIRouter"]
        MetadataAPI["metadata.APIController"]
        OpenAPI["OpenAPI Contracts\n(artifact package)"]
    end

    subgraph StoreLayer["Store Interfaces"]
        RegistryRepo["RegistryRepository"]
        TagRepo["TagRepository"]
        ArtifactRepo["ArtifactRepository"]
        ManifestRepo["ManifestRepository"]
        BlobRepo["BlobRepository"]
        UpstreamRepo["UpstreamProxyConfigRepository"]
    end

    subgraph StorageLayer["Storage Layer"]
        Database[("Database\n(PostgreSQL/SQLite)")]
        CAS[("Content-Addressable Storage\n(S3/GCS/Local)")]
    end

    WebUI --> RESTAPI
    CLI --> Router
    RESTAPI --> Router
    
    Router --> MetadataAPI
    MetadataAPI --> OpenAPI
    
    MetadataAPI --> RegistryRepo
    MetadataAPI --> TagRepo
    MetadataAPI --> ArtifactRepo
    MetadataAPI --> ManifestRepo
    MetadataAPI --> BlobRepo
    MetadataAPI --> UpstreamRepo
    
    RegistryRepo --> Database
    TagRepo --> Database
    ArtifactRepo --> Database
    
    BlobRepo --> CAS
```

**Dual Storage Strategy**: The registry uses two storage paths depending on package type:
- **OCI Path**: Docker and Helm packages use `Tag → Manifest → Blob` hierarchy following OCI Distribution Spec [registry/app/store/database.go:77-151]().
- **File Path**: Maven, NPM, Python, and Generic use `Image → Artifact → Node` with hierarchical file system abstraction [registry/app/store/database/artifact.go:55-67]().

Sources:
- [registry/app/api/controller/metadata/base.go:34-70]()
- [registry/app/store/database.go:15-780]()
- [web/package.json:25-26]()

## Data Model

The data model organizes artifacts and their metadata using a relational schema for tracking versions, tags, and registry configurations.

### Core Entity Relationships

```mermaid
erDiagram
    REGISTRY ||--o{ IMAGE : contains
    IMAGE ||--o{ ARTIFACT : has_versions
    REGISTRY ||--o{ TAG : labels
    TAG }o--|| MANIFEST : points_to
    MANIFEST ||--o{ BLOB : references

    REGISTRY {
        int64 id
        string name
        string package_type
        string registry_type
    }
    IMAGE {
        int64 id
        string image_name
        int64 registry_id
    }
    ARTIFACT {
        int64 id
        string artifact_uuid
        string artifact_version
        json_RawMessage artifact_metadata
    }
    TAG {
        int64 id
        string tag_name
        int64 tag_manifest_id
    }
```

### Store Interface Mapping

The data model is accessed through repository interfaces defined in [registry/app/store/database.go]():

| Interface | Purpose | Code Entity |
|-----------|---------|-------------|
| `RegistryRepository` | Manage registry instances | `registry/app/store/database/registry.go` |
| `TagRepository` | Manage OCI tags and version aliases | [registry/app/store/database/tag.go:62-72]() |
| `ArtifactRepository` | Manage versioned artifact records | [registry/app/store/database/artifact.go:43-53]() |
| `ManifestRepository` | Manage OCI manifest layers | [registry/app/store/database.go:77-151]() |
| `BlobRepository` | Manage physical data blobs | [registry/app/store/database.go:36-53]() |

For details, see [Artifact Registry Architecture and Data Model](#5.1).

Sources:
- [registry/app/store/database.go:36-151]()
- [registry/app/store/database/artifact.go:55-67]()
- [registry/app/store/database/tag.go:75-85]()

## Package Types Support

The registry supports multiple formats defined in the `PackageType` enum [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]().

### Supported Formats and Handlers

Each package type has specific client setup generation in `APIController.GenerateClientSetupDetails` [registry/app/api/controller/metadata/get_client_setup_details.go:99-142]():

| Package Type | Client Setup Logic | Storage Strategy |
|--------------|--------------------|------------------|
| `DOCKER` | `generateDockerClientSetupDetail` | OCI |
| `MAVEN` | `generateMavenClientSetupDetail` | File-based |
| `NPM` | `generateNpmClientSetupDetail` | File-based |
| `PYTHON` | `generatePythonClientSetupDetail` | File-based |
| `HELM` | `generateHelmClientSetupDetail` | OCI |
| `GO` | `generateGoClientSetupDetail` | File-based |
| `RPM` | `generateRpmClientSetupDetail` | File-based |

For details, see [Package Type Handlers and Client Setup](#5.3).

Sources:
- [registry/app/api/controller/metadata/get_client_setup_details.go:108-130]()
- [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]()

## Storage and File Management

The registry abstracts storage through a driver system (S3, GCS, Local) and utilizes content-addressable storage (CAS) for blobs to ensure deduplication.

For details, see [Storage System and File Management](#5.2).

Sources:
- [registry/app/store/database.go:36-53]()
- [registry/app/api/controller/metadata/get_artifact_files.go:1-50]()

## Upstream Proxy Configuration

The registry can act as a proxy for external registries (e.g., DockerHub, PyPI), caching artifacts locally to improve build performance and reliability. It supports various authentication modes including `AccessKeySecretKey`, `Anonymous`, and `UserPassword` [registry/app/api/openapi/contracts/artifact/types.gen.go:20-25]().

For details, see [Upstream Proxy Configuration](#5.5).

Sources:
- [registry/app/api/openapi/contracts/artifact/types.gen.go:101-113]()
- [registry/app/api/controller/metadata/utils.go:180-203]()

## Security and Scanning

The registry includes a Dependency Firewall and security scanning system to track vulnerabilities and enforce organizational policies.

- **Security Violations**: Tracks vulnerabilities found during scans.
- **Exemptions**: Manages CRUD for security policy exemptions [web/src/ar/strings/types.ts:85-115]().
- **Scan Status**: Surfaces vulnerability data via the `ScanBadge` component [web/src/ar/components/Badge/ScanBadge.tsx:1-40]().

For details, see [Security Scanning and Dependency Firewall](#5.6).

Sources:
- [web/src/ar/components/Badge/ScanBadge.tsx:1-40]()
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx:1-50]()

## Artifact Registry UI

The UI is implemented as a Micro Frontend (MFE) using React and Webpack Module Federation [web/package.json:26](). It utilizes factory patterns to handle different package types dynamically.

- **Factories**: Uses `RepositoryFactory` and `VersionFactory` to render package-specific metadata and instructions [web/src/ar/pages/repository-details/RepositoryFactory.tsx:1-30]().
- **Routes**: Defines registry-specific navigation and pages in the AR MFE [web/src/ar/MFEAppTypes.ts:1-100]().

For details, see [Artifact Registry UI and Micro-Frontend](#5.4).

Sources:
- [web/src/ar/MFEAppTypes.ts:1-100]()
- [web/src/ar/pages/version-details/VersionFactory.tsx:1-30]()

---

# Page: Artifact Registry Architecture and Data Model

# Artifact Registry Architecture and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/app/api/controller/metadata/artifact_mapper.go](registry/app/api/controller/metadata/artifact_mapper.go)
- [registry/app/api/controller/metadata/base.go](registry/app/api/controller/metadata/base.go)
- [registry/app/api/controller/metadata/controller.go](registry/app/api/controller/metadata/controller.go)
- [registry/app/api/controller/metadata/create_registry.go](registry/app/api/controller/metadata/create_registry.go)
- [registry/app/api/controller/metadata/create_registry_test.go](registry/app/api/controller/metadata/create_registry_test.go)
- [registry/app/api/controller/metadata/get_artifact_detail.go](registry/app/api/controller/metadata/get_artifact_detail.go)
- [registry/app/api/controller/metadata/get_artifact_detail_test.go](registry/app/api/controller/metadata/get_artifact_detail_test.go)
- [registry/app/api/controller/metadata/get_artifact_files.go](registry/app/api/controller/metadata/get_artifact_files.go)
- [registry/app/api/controller/metadata/get_artifact_files_test.go](registry/app/api/controller/metadata/get_artifact_files_test.go)
- [registry/app/api/controller/metadata/get_artifacts.go](registry/app/api/controller/metadata/get_artifacts.go)
- [registry/app/api/controller/metadata/get_artifacts_docker_details.go](registry/app/api/controller/metadata/get_artifacts_docker_details.go)
- [registry/app/api/controller/metadata/get_artifacts_helm_details.go](registry/app/api/controller/metadata/get_artifacts_helm_details.go)
- [registry/app/api/controller/metadata/get_artifacts_labels.go](registry/app/api/controller/metadata/get_artifacts_labels.go)
- [registry/app/api/controller/metadata/get_artifacts_summary.go](registry/app/api/controller/metadata/get_artifacts_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_test.go](registry/app/api/controller/metadata/get_artifacts_test.go)
- [registry/app/api/controller/metadata/get_artifacts_version_summary.go](registry/app/api/controller/metadata/get_artifacts_version_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_versions.go](registry/app/api/controller/metadata/get_artifacts_versions.go)
- [registry/app/api/controller/metadata/get_artifacts_versions_test.go](registry/app/api/controller/metadata/get_artifacts_versions_test.go)
- [registry/app/api/controller/metadata/get_client_setup_details.go](registry/app/api/controller/metadata/get_client_setup_details.go)
- [registry/app/api/controller/metadata/get_client_setup_details_test.go](registry/app/api/controller/metadata/get_client_setup_details_test.go)
- [registry/app/api/controller/metadata/get_registries.go](registry/app/api/controller/metadata/get_registries.go)
- [registry/app/api/controller/metadata/get_registry.go](registry/app/api/controller/metadata/get_registry.go)
- [registry/app/api/controller/metadata/get_registry_artifacts.go](registry/app/api/controller/metadata/get_registry_artifacts.go)
- [registry/app/api/controller/metadata/update_artifact.go](registry/app/api/controller/metadata/update_artifact.go)
- [registry/app/api/controller/metadata/update_registry.go](registry/app/api/controller/metadata/update_registry.go)
- [registry/app/api/controller/metadata/utils.go](registry/app/api/controller/metadata/utils.go)
- [registry/app/api/openapi/api.yaml](registry/app/api/openapi/api.yaml)
- [registry/app/api/openapi/contracts/artifact/services.gen.go](registry/app/api/openapi/contracts/artifact/services.gen.go)
- [registry/app/api/openapi/contracts/artifact/types.gen.go](registry/app/api/openapi/contracts/artifact/types.gen.go)
- [registry/app/api/router/harness/route.go](registry/app/api/router/harness/route.go)
- [registry/app/api/router/wire.go](registry/app/api/router/wire.go)
- [registry/app/store/database.go](registry/app/store/database.go)
- [registry/app/store/database/artifact.go](registry/app/store/database/artifact.go)
- [registry/app/store/database/registry.go](registry/app/store/database/registry.go)
- [registry/app/store/database/tag.go](registry/app/store/database/tag.go)
- [registry/app/store/database/upstream_proxy.go](registry/app/store/database/upstream_proxy.go)
- [registry/types/artifact.go](registry/types/artifact.go)
- [registry/types/tag.go](registry/types/tag.go)
- [registry/types/upstream_proxy_config.go](registry/types/upstream_proxy_config.go)

</details>



This document covers the multi-protocol architecture, protocol handlers, and data models for the Harness Artifact Registry system. It details how different package formats (OCI/Docker/Helm, Maven, NPM, PyPI, etc.) are supported through a unified storage layer, the core data model (Registry, Artifact, Tag, Manifest entities), and the upstream proxy system for caching external registries.

For information about the frontend user interface components, see [Artifact Registry UI and Micro-Frontend](#5.4).

## Multi-Protocol Architecture

The Artifact Registry implements a universal package management system by translating protocol-specific client requests into a common internal metadata and storage model. Each package type has a dedicated protocol handler that implements the native API expected by package managers.

### Protocol Handler Architecture

Protocol Handler Architecture
```mermaid
graph TB
    subgraph "Client Protocol Layer"
        DOCKER_CLI["docker CLI<br/>v2 API"]
        HELM_CLI["helm CLI<br/>OCI v2 API"]
        MAVEN_CLI["mvn CLI<br/>Maven Layout"]
        NPM_CLI["npm CLI<br/>NPM API"]
        PIP_CLI["pip CLI<br/>PyPI Simple API"]
        GENERIC_CLI["curl<br/>REST API"]
    end
    
    subgraph "Protocol Handler Layer"
        OCI_HANDLER["hoci.Handler<br/>oci/handler.go"]
        MAVEN_HANDLER["maven.Handler<br/>maven/handler.go"]
        NPM_HANDLER["npm.Handler<br/>npm/handler.go"]
        PYTHON_HANDLER["python.Handler<br/>python/handler.go"]
        GENERIC_HANDLER["generic.Handler<br/>generic/handler.go"]
    end
    
    subgraph "Unified Storage Layer"
        REGISTRY_REPO["RegistryRepository"]
        ARTIFACT_STORE["ArtifactRepository"]
        MANIFEST_STORE["ManifestRepository"]
        TAG_STORE["TagRepository"]
        BLOB_STORE["BlobRepository"]
    end
    
    DOCKER_CLI --> OCI_HANDLER
    HELM_CLI --> OCI_HANDLER
    MAVEN_CLI --> MAVEN_HANDLER
    NPM_CLI --> NPM_HANDLER
    PIP_CLI --> PYTHON_HANDLER
    GENERIC_CLI --> GENERIC_HANDLER
    
    OCI_HANDLER --> MANIFEST_STORE
    OCI_HANDLER --> BLOB_STORE
    OCI_HANDLER --> TAG_STORE
    
    MAVEN_HANDLER --> ARTIFACT_STORE
    NPM_HANDLER --> ARTIFACT_STORE
    PYTHON_HANDLER --> ARTIFACT_STORE
    GENERIC_HANDLER --> ARTIFACT_STORE
    
    MANIFEST_STORE --> REGISTRY_REPO
    ARTIFACT_STORE --> REGISTRY_REPO
```

**Sources:** [registry/app/api/router/wire.go:58-66](), [registry/app/store/database.go:30-817]()

### Supported Package Types

The `PackageType` enum defines all supported formats:

| Package Type | Protocol Handler | Storage Pattern | Key Features |
|--------------|-----------------|-----------------|--------------|
| `DOCKER` | `hoci.Handler` | Manifest + Blobs | OCI Distribution Spec v2 |
| `HELM` | `hoci.Handler` | Manifest + Blobs | Helm charts as OCI artifacts |
| `MAVEN` | `maven.Handler` | File hierarchy | Maven repository layout |
| `NPM` | `npm.Handler` | File hierarchy | NPM registry protocol |
| `PYTHON` | `python.Handler` | File hierarchy | PyPI Simple API |
| `GENERIC` | `generic.Handler` | File hierarchy | REST file upload/download |
| `RPM` | `rpm.Handler` | File hierarchy | YUM repository metadata |
| `NUGET` | `nuget.Handler` | File hierarchy | NuGet v3 API |
| `CARGO` | `cargo.Handler` | File hierarchy | Sparse index format |
| `GO` | `gopackage.Handler` | File hierarchy | Go module proxy |
| `HUGGINGFACE` | `huggingface.Handler` | File hierarchy | Model/dataset repositories |

**Sources:** [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]()

### Protocol Handler Routing

The routing layer directs incoming requests to the appropriate protocol handler based on URL patterns. The router is initialized in `registry/app/api/router/harness/route.go`.

```mermaid
graph LR
    subgraph "HTTP Router"
        REGISTRY_ROUTER["chi.Router"]
    end
    
    subgraph "Route Patterns"
        V2_ROUTE["/v2/*<br/>OCI Protocol"]
        MAVEN_ROUTE["/maven/*<br/>Maven Protocol"]
        NPM_ROUTE["/npm/*<br/>NPM Protocol"]
        PACKAGES_ROUTE["/packages/*<br/>PyPI Protocol"]
        GENERIC_ROUTE["/generic/*<br/>Generic Protocol"]
    end
    
    subgraph "Handlers"
        OCI_H["oci.Handler"]
        MAVEN_H["maven.Handler"]
        NPM_H["npm.Handler"]
        PYTHON_H["python.Handler"]
        GENERIC_H["generic.Handler"]
    end
    
    REGISTRY_ROUTER --> V2_ROUTE
    REGISTRY_ROUTER --> MAVEN_ROUTE
    REGISTRY_ROUTER --> NPM_ROUTE
    REGISTRY_ROUTER --> PACKAGES_ROUTE
    REGISTRY_ROUTER --> GENERIC_ROUTE
    
    V2_ROUTE --> OCI_H
    MAVEN_ROUTE --> MAVEN_H
    NPM_ROUTE --> NPM_H
    PACKAGES_ROUTE --> PYTHON_H
    GENERIC_ROUTE --> GENERIC_H
```

**Sources:** [registry/app/api/router/harness/route.go:85-113]()

## Upstream Proxy System

The system supports two registry types beyond standard hosted repositories: **upstream proxies** that cache external registries, and **virtual registries** that aggregate multiple upstreams.

### Registry Type Architecture

Registry Configuration Model
```mermaid
graph TB
    REG["Registry<br/>types.Registry"] --> TYPE{"registry_type"}
    
    TYPE -->|"Standard"| HOSTED["Hosted Registry<br/>Stores artifacts directly"]
    TYPE -->|"UPSTREAM"| UPSTREAM["Upstream Proxy<br/>Caches external registry"]
    TYPE -->|"VIRTUAL"| VIRTUAL["Virtual Registry<br/>Aggregates upstreams"]
    
    UPSTREAM --> UP_CONFIG["UpstreamProxyConfig<br/>upstream_proxy_configs table"]
    VIRTUAL --> PROXY_IDS["registry_upstream_proxies<br/>JSON array of IDs"]
    
    UP_CONFIG --> SOURCE["upstream_config_source"]
    UP_CONFIG --> AUTH["upstream_config_auth_type"]
    
    SOURCE --> PREDEFINED["Predefined Sources"]
    SOURCE --> CUSTOM["Custom URL"]
    
    PREDEFINED --> DOCKERHUB["Dockerhub"]
    PREDEFINED --> MAVEN_CENTRAL["MavenCentral"]
    PREDEFINED --> PYPI["PyPi"]
    PREDEFINED --> NPMJS["NpmJs"]
    PREDEFINED --> NUGETORG["NugetOrg"]
    PREDEFINED --> GOPROXY["GoProxy"]
    PREDEFINED --> AWSECR["AwsEcr"]
    PREDEFINED --> HUGGINGFACE["HuggingFace"]
    
    AUTH --> ANONYMOUS["Anonymous"]
    AUTH --> USERPASS["UserPassword"]
    AUTH --> ACCESSKEY["AccessKeySecretKey"]
```

**Sources:** [registry/app/api/openapi/contracts/artifact/types.gen.go:49-52](), [registry/app/api/openapi/contracts/artifact/types.gen.go:102-113](), [registry/app/store/database/registry.go:73-75]()

### Upstream Proxy Configuration

An upstream proxy registry caches artifacts from an external source.

**UpstreamProxyConfig Entity:**
- `upstream_config_source`: Predefined source (e.g., `Dockerhub`) or `Custom`.
- `upstream_config_url`: External registry URL.
- `upstream_config_auth_type`: Authentication method (Anonymous, UserPassword, AccessKeySecretKey).

**Sources:** [registry/app/api/openapi/contracts/artifact/types.gen.go:21-25](), [registry/app/api/openapi/contracts/artifact/types.gen.go:102-113]()

### Virtual Registry Configuration

Virtual registries aggregate multiple registries, searching each in order until the artifact is found.

**Configuration:**
- `registry_upstream_proxies`: JSON array containing ordered list of upstream registry identifiers.
- Cycle detection is performed during creation to ensure no infinite loops in virtual registry chains [registry/app/api/controller/metadata/base.go:234]().

**Sources:** [registry/app/api/controller/metadata/base.go:185-234](), [registry/app/store/database/registry.go:75]()

## Core Data Model

The data model uses a hierarchical structure with `Registry` as the root entity, containing versioned `Artifact` records. OCI-based packages additionally use `Manifest` and `Tag` entities.

### Entity Relationship Model

Core Entity Relationships
```mermaid
erDiagram
    Registry {
        int64 registry_id PK
        string registry_name
        int64 registry_parent_id
        int64 registry_root_parent_id
        PackageType registry_package_type
        RegistryType registry_type
        string registry_upstream_proxies
        int64 registry_created_at
    }
    
    Artifact {
        int64 artifact_id PK
        string artifact_uuid
        string artifact_version
        int64 artifact_image_id FK
        json artifact_metadata
        int64 artifact_created_at
    }
    
    Manifest {
        int64 manifest_id PK
        int64 manifest_registry_id FK
        string manifest_image_name
        digest manifest_digest
        int manifest_schema_version
        bytes manifest_payload
    }
    
    Tag {
        int64 tag_id PK
        string tag_name
        string tag_image_name
        int64 tag_registry_id FK
        int64 tag_manifest_id FK
        int64 tag_created_at
    }
    
    Blob {
        int64 blob_id PK
        digest blob_digest
        string blob_media_type
        int64 blob_size
    }
    
    Registry ||--o{ Artifact : "contains"
    Registry ||--o{ Manifest : "stores"
    Manifest ||--o{ Tag : "tagged_by"
    Manifest }o--o{ Blob : "references"
```

**Sources:** [registry/app/store/database/registry.go:66-86](), [registry/app/store/database/artifact.go:55-67](), [registry/app/store/database/tag.go:75-85]()

### Registry Entity

The `Registry` entity (stored in the `registries` table) represents a package repository.

**Key Fields:**
- `registry_name`: Unique identifier within parent space.
- `registry_package_type`: Format (DOCKER, MAVEN, NPM, etc.) [registry/app/api/openapi/contracts/artifact/types.gen.go:34-46]().
- `registry_type`: Either `UPSTREAM` or `VIRTUAL` [registry/app/api/openapi/contracts/artifact/types.gen.go:49-52]().
- `registry_parent_id`: Link to parent space.

**Database Interface:** `RegistryRepository` [registry/app/store/database.go:399-451]().

**Sources:** [registry/app/store/database/registry.go:66-86](), [registry/app/store/database.go:399-451]()

### Artifact Entity

The `Artifact` entity represents a specific version of a package.

**Key Fields:**
- `artifact_version`: Version string (e.g., `1.0.0`).
- `artifact_metadata`: JSON blob with package-specific metadata [registry/app/store/database/artifact.go:60]().
- `artifact_uuid`: Unique identifier [registry/app/store/database/artifact.go:57]().

**Database Interface:** `ArtifactRepository` [registry/app/store/database.go:510-600]().

**Sources:** [registry/app/store/database/artifact.go:55-67](), [registry/app/store/database.go:510-600]()

### OCI-Specific Entities: Manifest and Tag

For OCI-compatible packages, additional entities track manifests and tags.

**Manifest Entity:**
- `manifest_digest`: Content-addressable digest.
- `manifest_payload`: Raw manifest JSON [registry/app/store/database.go:119]().

**Tag Entity:**
- `tag_name`: Human-readable tag (e.g., `latest`).
- `tag_manifest_id`: Points to manifest [registry/app/store/database/tag.go:80]().

**Sources:** [registry/app/store/database.go:77-149](), [registry/app/store/database/tag.go:75-85]()

## API Controller Architecture

The API is organized around a central `APIController` that coordinates between various repository interfaces.

### Controller Dependencies

```mermaid
graph TB
    API["APIController"] --> REGISTRY_REPO["RegistryRepository"]
    API --> ARTIFACT_STORE["ArtifactRepository"]
    API --> TAG_STORE["TagRepository"]
    API --> MANIFEST_STORE["ManifestRepository"]
    API --> BLOB_STORE["BlobRepository"]
    API --> SPACE_FINDER["SpaceFinder"]
    API --> AUTHORIZER["Authorizer"]
    
    subgraph "Logic Layers"
        API --> PKG_WRAPPER["PackageWrapper"]
        API --> METADATA_HELPER["RegistryMetadataHelper"]
    end
```

**Sources:** [registry/app/api/controller/metadata/controller.go:32-60]()

### Key API Operations

The `APIController` exposes operations through OpenAPI-generated interfaces.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Create Registry | `CreateRegistry` | Handles space permission checks and entity creation [registry/app/api/controller/metadata/create_registry.go:36-182](). |
| Get Client Setup | `GetClientSetupDetails` | Generates CLI setup instructions based on package type [registry/app/api/controller/metadata/get_client_setup_details.go:36-97](). |
| List Artifacts | `GetAllArtifacts` | Lists artifacts across registries in a space [registry/app/api/controller/metadata/get_artifacts.go:35-104](). |

**Sources:** [registry/app/api/openapi/contracts/artifact/services.gen.go:26-113]()

## Client Setup Generation

The system generates package manager configuration and command examples for each supported package type using `GenerateClientSetupDetails`.

### Client Setup Architecture

```mermaid
graph TB
    REQ["GetClientSetupDetails"] --> CONTROLLER["APIController"]
    CONTROLLER --> GENERATOR["GenerateClientSetupDetails"]
    
    GENERATOR --> DOCKER_GEN["generateDockerClientSetupDetail"]
    GENERATOR --> MAVEN_GEN["generateMavenClientSetupDetail"]
    GENERATOR --> NPM_GEN["generateNpmClientSetupDetail"]
    GENERATOR --> PYTHON_GEN["generatePythonClientSetupDetail"]
    
    subgraph "Metadata Mapping"
        MAPPER["artifact_mapper.go"]
    end
```

**Sources:** [registry/app/api/controller/metadata/get_client_setup_details.go:99-142](), [registry/app/api/controller/metadata/artifact_mapper.go:39-69]()

### Setup Details Structure

Each client setup response contains structured sections with commands and configuration:

- **Section Type**: `INLINE` for linear steps, `TABS` for alternative approaches.
- **Step Type**: `Static` for commands, `GenerateToken` for authentication setup [registry/app/api/openapi/contracts/artifact/types.gen.go:28-31]().

**Sources:** [registry/app/api/controller/metadata/get_client_setup_details.go:144-210](), [registry/app/api/openapi/contracts/artifact/types.gen.go:83-86]()

---

# Page: Storage System and File Management

# Storage System and File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/lfs/authenticate.go](app/api/controller/lfs/authenticate.go)
- [app/api/controller/lfs/controller.go](app/api/controller/lfs/controller.go)
- [app/api/controller/lfs/download.go](app/api/controller/lfs/download.go)
- [app/api/controller/lfs/transfer.go](app/api/controller/lfs/transfer.go)
- [app/api/controller/lfs/upload.go](app/api/controller/lfs/upload.go)
- [app/api/controller/lfs/wire.go](app/api/controller/lfs/wire.go)
- [app/api/controller/upload/download.go](app/api/controller/upload/download.go)
- [app/store/database/migrate/postgres/0092_create_ar_file_manager_tables.down.sql](app/store/database/migrate/postgres/0092_create_ar_file_manager_tables.down.sql)
- [app/store/database/migrate/postgres/0092_create_ar_file_manager_tables.up.sql](app/store/database/migrate/postgres/0092_create_ar_file_manager_tables.up.sql)
- [app/store/database/migrate/sqlite/0092_create_ar_file_manager_tables.down.sql](app/store/database/migrate/sqlite/0092_create_ar_file_manager_tables.down.sql)
- [app/store/database/migrate/sqlite/0092_create_ar_file_manager_tables.up.sql](app/store/database/migrate/sqlite/0092_create_ar_file_manager_tables.up.sql)
- [blob/config.go](blob/config.go)
- [blob/filesystem.go](blob/filesystem.go)
- [blob/filesystem_test.go](blob/filesystem_test.go)
- [blob/gcs.go](blob/gcs.go)
- [blob/interface.go](blob/interface.go)
- [blob/options.go](blob/options.go)
- [blob/wire.go](blob/wire.go)
- [registry/app/api/controller/mocks/storage_driver.go](registry/app/api/controller/mocks/storage_driver.go)
- [registry/app/api/handler/oci/post_blob_upload.go](registry/app/api/handler/oci/post_blob_upload.go)
- [registry/app/driver/base/base.go](registry/app/driver/base/base.go)
- [registry/app/driver/base/regulator.go](registry/app/driver/base/regulator.go)
- [registry/app/driver/factory/factory.go](registry/app/driver/factory/factory.go)
- [registry/app/driver/filesystem/driver.go](registry/app/driver/filesystem/driver.go)
- [registry/app/driver/gcs/doc.go](registry/app/driver/gcs/doc.go)
- [registry/app/driver/gcs/gcs.go](registry/app/driver/gcs/gcs.go)
- [registry/app/driver/gcs/gcs_test.go](registry/app/driver/gcs/gcs_test.go)
- [registry/app/driver/s3-aws/s3.go](registry/app/driver/s3-aws/s3.go)
- [registry/app/driver/storagedriver.go](registry/app/driver/storagedriver.go)
- [registry/app/driver/testsuites/testsuites.go](registry/app/driver/testsuites/testsuites.go)
- [registry/app/event/reporter.go](registry/app/event/reporter.go)
- [registry/app/pkg/context.go](registry/app/pkg/context.go)
- [registry/app/pkg/docker/app.go](registry/app/pkg/docker/app.go)
- [registry/app/pkg/docker/bucket_service.go](registry/app/pkg/docker/bucket_service.go)
- [registry/app/pkg/docker/controller.go](registry/app/pkg/docker/controller.go)
- [registry/app/pkg/docker/local.go](registry/app/pkg/docker/local.go)
- [registry/app/pkg/docker/manifest_service.go](registry/app/pkg/docker/manifest_service.go)
- [registry/app/pkg/docker/wire.go](registry/app/pkg/docker/wire.go)
- [registry/app/pkg/filemanager/context.go](registry/app/pkg/filemanager/context.go)
- [registry/app/pkg/filemanager/filemanager.go](registry/app/pkg/filemanager/filemanager.go)
- [registry/app/pkg/filemanager/wire.go](registry/app/pkg/filemanager/wire.go)
- [registry/app/storage/blobStore.go](registry/app/storage/blobStore.go)
- [registry/app/storage/blobs.go](registry/app/storage/blobs.go)
- [registry/app/storage/ociblobstore.go](registry/app/storage/ociblobstore.go)
- [registry/app/storage/paths.go](registry/app/storage/paths.go)
- [registry/app/storage/storageservice.go](registry/app/storage/storageservice.go)
- [registry/app/storage/storageservice_test.go](registry/app/storage/storageservice_test.go)
- [registry/config/helper.go](registry/config/helper.go)
- [registry/types/generic_blob.go](registry/types/generic_blob.go)
- [registry/types/node.go](registry/types/node.go)

</details>



## Purpose and Scope

This document describes the storage layer of the Harness Gitness platform, covering how artifacts, LFS objects, and their associated files are physically stored and managed. The system implements two distinct storage strategies: an OCI-compliant path for container images and Helm charts, and a file-based path for Maven, NPM, Python, Generic, and LFS objects. 

The storage layer is built upon a flexible abstraction that supports multiple backends, including Amazon S3, Google Cloud Storage (GCS), and the local filesystem.

**Sources:** [registry/app/storage/blobs.go:116-174](), [blob/interface.go:29-44]()

---

## Storage Architecture Overview

The system uses a tiered architecture where high-level services (like the Artifact Registry or LFS Controller) interact with storage through unified interfaces.

```mermaid
graph TB
    subgraph "Clients"
        LFS["app/api/controller/lfs/controller.go"]
        AR["registry/app/pkg/docker/controller.go"]
    end
    
    subgraph "Storage Abstractions"
        BlobStoreInterface["blob.Store (blob/interface.go)"]
        OCIBlobStore["OciBlobStore (registry/app/storage/blobs.go)"]
        GenericBlobStore["GenericBlobStore (registry/app/storage/blobs.go)"]
    end
    
    subgraph "Drivers"
        S3Driver["registry/app/driver/s3-aws/s3.go"]
        GCSDriver["registry/app/driver/gcs/gcs.go"]
        FSDriver["registry/app/driver/filesystem/driver.go"]
    end

    LFS --> BlobStoreInterface
    AR --> OCIBlobStore
    AR --> GenericBlobStore
    
    BlobStoreInterface --> FSDriver
    BlobStoreInterface --> GCSDriver
    
    OCIBlobStore --> S3Driver
    GenericBlobStore --> FSDriver
```

**Sources:** [blob/interface.go:29-44](), [registry/app/storage/blobs.go:118-174](), [registry/app/storage/blobStore.go:37-41](), [registry/app/pkg/docker/controller.go:46-54]()

---

## Storage Driver Abstraction

Gitness abstracts physical storage operations behind two primary driver patterns. The core `blob.Store` is used for general platform features like LFS, while the `storagedriver.StorageDriver` (derived from the OCI distribution spec) is used for the Artifact Registry.

### 1. Core Blob Store (`blob.Store`)
The core store provides a simplified interface for basic file operations:
- `Upload(ctx, file, filePath)`: Streams data to the destination. [blob/interface.go:31]()
- `Download(ctx, filePath)`: Returns an `io.ReadCloser`. [blob/interface.go:37]()
- `Move(ctx, srcPath, dstPath)`: Atomically (where supported) moves files. [blob/interface.go:40]()
- `GetSignedURL(ctx, filePath, expire, opts)`: Generates pre-signed URLs for direct access. [blob/interface.go:34]()

### 2. Registry Storage Driver (`storagedriver.StorageDriver`)
The Artifact Registry uses a more complex driver that supports multipart uploads, concurrent operations, and range requests.
- **S3 Driver**: Supports AWS S3 and Cloudflare R2 (`r2`). It handles multipart copies for large objects and chunked uploads. [registry/app/driver/s3-aws/s3.go:62-64](), [registry/app/driver/s3-aws/s3.go:173-175]()
- **GCS Driver**: Supports Google Cloud Storage with service account impersonation and workload identity. [registry/app/driver/gcs/gcs.go:133-221]()
- **Filesystem Driver**: Stores blobs in a local directory (default: `/var/lib/registry`). [registry/app/driver/filesystem/driver.go:40-49]()

**Sources:** [blob/interface.go:29-44](), [registry/app/driver/s3-aws/s3.go:1-208](), [blob/gcs.go:35-84](), [blob/filesystem.go:34-42]()

---

## OCI and Generic Blob Stores

The Artifact Registry implementation differentiates between OCI-compliant blobs and generic files.

### OCI Blob Store
The `OciBlobStore` manages container layers and manifests. It is content-addressable, using the OCI digest (e.g., `sha256:abcd...`) as the primary key. 
- **ServeBlobInternal**: Can serve the blob via HTTP, either by redirecting the client elsewhere or serving data directly via a `FileReader`. [registry/app/storage/blobs.go:120-138]()
- **Deduplication**: Before uploading, the store checks `Stat()` to see if the digest already exists in the repository. [registry/app/storage/blobs.go:148]()

### Generic Blob Store
Used for Maven, NPM, and other file-based artifacts. It maps a file hierarchy to content-addressed storage.
- **Checksum Calculation**: During upload, the system calculates multiple hashes (SHA1, SHA256, SHA512, MD5) to ensure integrity across different package ecosystems. [registry/types/generic_blob.go:25-45]()
- **Storage Service**: Managed by `registrystorage.Service`, which resolves the appropriate storage provider based on configuration. [registry/app/storage/storageservice.go:30-45]()

**Sources:** [registry/app/storage/blobs.go:118-174](), [registry/app/storage/storageservice.go:100-105](), [registry/types/generic_blob.go:25-45]()

---

## File Management Flow (LFS Example)

The Git LFS (Large File Storage) implementation demonstrates how the platform manages file lifecycles using the `blob.Store`.

```mermaid
sequenceDiagram
    participant Client as Git LFS Client
    participant Ctrl as LFS Controller (app/api/controller/lfs)
    participant Store as blob.Store (blob/gcs.go or blob/filesystem.go)
    participant DB as LFS Database Store

    Client->>Ctrl: Upload Request (Pointer)
    Ctrl->>Store: Upload(hashReader, tempPath)
    Note over Store: Writes to lfs/tmp/{uuid}
    Store-->>Ctrl: Success
    Ctrl->>Ctrl: Verify Calculated Hash == Expected OID
    Ctrl->>Store: Move(tempPath, finalPath)
    Note over Store: Moves to lfs/objects/{oid}
    Ctrl->>DB: Create(LFSObject record)
    Ctrl-->>Client: 200 OK (ObjectPath)
```

### Implementation Details:
1. **Staging**: Files are first uploaded to a temporary path to ensure integrity before final placement. [app/api/controller/lfs/upload.go:40-100]()
2. **Hashing**: A `hashingReader` (in the LFS logic) wraps the incoming stream to calculate the SHA256 OID on the fly. [app/api/controller/lfs/upload.go:48-70]()
3. **Atomicity**: The file is only moved to its permanent location and recorded in the database if the hash matches the client's claim. [app/api/controller/lfs/upload.go:113-134]()

**Sources:** [app/api/controller/lfs/upload.go:72-154](), [blob/interface.go:40-43]()

---

## Content-Addressable Storage (CAS)

Gitness uses CAS to ensure data integrity and facilitate deduplication across the Artifact Registry and LFS.

### Registry Node Hierarchy
For generic artifacts, the system maintains a `nodes` table that represents a virtual file system.

```mermaid
graph LR
    subgraph "Virtual File System (DB)"
        Node1["registry.Node: /com/my-lib/1.0.0/lib.jar"]
        Node2["registry.Node: /com/other-lib/2.0.0/lib.jar"]
    end
    
    subgraph "Content-Addressable Storage (Physical)"
        Blob["registry.GenericBlob: sha256:e3b0c442..."]
    end
    
    Node1 --> Blob
    Node2 --> Blob
```

- **Nodes**: Represent the file path and link to a `GenericBlobID`. [registry/types/node.go:25-45]()
- **GenericBlobs**: Store the actual metadata (size, multiple checksums like SHA1, SHA256, SHA512, MD5) and the pointer to physical storage. [registry/types/generic_blob.go:25-45]()

**Sources:** [registry/types/node.go:25-45](), [registry/types/generic_blob.go:25-45]()

---

## Storage Drivers Implementation

### Filesystem Store
The simplest implementation, using standard Go `os` and `io` packages. It guards against path traversal using `safeDiskPath`. [blob/filesystem.go:49-67]()
- **Upload**: Uses `os.MkdirAll` to create parent directories and `os.Create` for the file. [blob/filesystem.go:79-86]()
- **Move**: Uses `os.Rename`. [blob/filesystem.go:156-158]()

### GCS Store
A sophisticated driver supporting Google's Cloud Storage.
- **Authentication**: Supports Service Account keys (`option.WithCredentialsFile`), Default Credentials, and Workload Identity Impersonation. [blob/gcs.go:48-83]()
- **Signed URLs**: Generates pre-signed URLs using `bkt.SignedURL`. [blob/gcs.go:134-145]()

### S3/R2 Driver
A high-performance driver for AWS S3 and compatible APIs (like Cloudflare R2).
- **Multipart Uploads**: Automatically handles large files by splitting them into chunks (minimum 5MB). [registry/app/driver/s3-aws/s3.go:65-74]()
- **Metrics**: The `base.Base` wrapper records operation duration, total operations, and bytes transferred to Prometheus. [registry/app/driver/base/base.go:123-154]()

**Sources:** [blob/filesystem.go:34-134](), [blob/gcs.go:35-255](), [registry/app/driver/s3-aws/s3.go:118-208](), [registry/app/driver/base/base.go:98-114]()

---

# Page: Package Type Handlers and Client Setup

# Package Type Handlers and Client Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [registry/app/api/controller/mocks/package_wrapper.go](registry/app/api/controller/mocks/package_wrapper.go)
- [registry/app/api/controller/pkg/cargo/controller.go](registry/app/api/controller/pkg/cargo/controller.go)
- [registry/app/api/controller/pkg/cargo/regenerate_package_index.go](registry/app/api/controller/pkg/cargo/regenerate_package_index.go)
- [registry/app/api/controller/pkg/cargo/registry_config.go](registry/app/api/controller/pkg/cargo/registry_config.go)
- [registry/app/api/controller/pkg/cargo/response.go](registry/app/api/controller/pkg/cargo/response.go)
- [registry/app/api/controller/pkg/cargo/search_package.go](registry/app/api/controller/pkg/cargo/search_package.go)
- [registry/app/api/controller/pkg/cargo/update_yank.go](registry/app/api/controller/pkg/cargo/update_yank.go)
- [registry/app/api/controller/pkg/cargo/wire.go](registry/app/api/controller/pkg/cargo/wire.go)
- [registry/app/api/controller/pkg/gopackage/controller.go](registry/app/api/controller/pkg/gopackage/controller.go)
- [registry/app/api/controller/pkg/gopackage/response.go](registry/app/api/controller/pkg/gopackage/response.go)
- [registry/app/api/controller/pkg/gopackage/upload_package.go](registry/app/api/controller/pkg/gopackage/upload_package.go)
- [registry/app/api/controller/pkg/npm/controller.go](registry/app/api/controller/pkg/npm/controller.go)
- [registry/app/api/controller/pkg/npm/response.go](registry/app/api/controller/pkg/npm/response.go)
- [registry/app/api/controller/pkg/npm/search_package.go](registry/app/api/controller/pkg/npm/search_package.go)
- [registry/app/api/controller/pkg/nuget/controller.go](registry/app/api/controller/pkg/nuget/controller.go)
- [registry/app/api/controller/pkg/nuget/response.go](registry/app/api/controller/pkg/nuget/response.go)
- [registry/app/api/controller/pkg/nuget/search.go](registry/app/api/controller/pkg/nuget/search.go)
- [registry/app/api/controller/pkg/nuget/search_count_v2.go](registry/app/api/controller/pkg/nuget/search_count_v2.go)
- [registry/app/api/controller/pkg/nuget/search_v2.go](registry/app/api/controller/pkg/nuget/search_v2.go)
- [registry/app/api/handler/cargo/handler.go](registry/app/api/handler/cargo/handler.go)
- [registry/app/api/handler/cargo/regenerate_package_index.go](registry/app/api/handler/cargo/regenerate_package_index.go)
- [registry/app/api/handler/cargo/registry_config.go](registry/app/api/handler/cargo/registry_config.go)
- [registry/app/api/handler/cargo/search_package.go](registry/app/api/handler/cargo/search_package.go)
- [registry/app/api/handler/cargo/un_yank_version.go](registry/app/api/handler/cargo/un_yank_version.go)
- [registry/app/api/handler/cargo/yank_version.go](registry/app/api/handler/cargo/yank_version.go)
- [registry/app/api/handler/generic/base.go](registry/app/api/handler/generic/base.go)
- [registry/app/api/handler/generic/pull_artifact.go](registry/app/api/handler/generic/pull_artifact.go)
- [registry/app/api/handler/generic/push_artifact.go](registry/app/api/handler/generic/push_artifact.go)
- [registry/app/api/handler/gopackage/download_package_file.go](registry/app/api/handler/gopackage/download_package_file.go)
- [registry/app/api/handler/gopackage/handler.go](registry/app/api/handler/gopackage/handler.go)
- [registry/app/api/handler/gopackage/upload_package.go](registry/app/api/handler/gopackage/upload_package.go)
- [registry/app/api/handler/maven/base.go](registry/app/api/handler/maven/base.go)
- [registry/app/api/handler/maven/get_artifact.go](registry/app/api/handler/maven/get_artifact.go)
- [registry/app/api/handler/maven/head_artifact.go](registry/app/api/handler/maven/head_artifact.go)
- [registry/app/api/handler/maven/put_artifact.go](registry/app/api/handler/maven/put_artifact.go)
- [registry/app/api/handler/npm/download.go](registry/app/api/handler/npm/download.go)
- [registry/app/api/handler/npm/download_file.go](registry/app/api/handler/npm/download_file.go)
- [registry/app/api/handler/npm/handler.go](registry/app/api/handler/npm/handler.go)
- [registry/app/api/handler/npm/search.go](registry/app/api/handler/npm/search.go)
- [registry/app/api/handler/nuget/handler.go](registry/app/api/handler/nuget/handler.go)
- [registry/app/api/handler/nuget/package_version_count_v2.go](registry/app/api/handler/nuget/package_version_count_v2.go)
- [registry/app/api/handler/nuget/search.go](registry/app/api/handler/nuget/search.go)
- [registry/app/api/handler/nuget/search_count_v2.go](registry/app/api/handler/nuget/search_count_v2.go)
- [registry/app/api/handler/nuget/search_v2.go](registry/app/api/handler/nuget/search_v2.go)
- [registry/app/api/handler/oci/base.go](registry/app/api/handler/oci/base.go)
- [registry/app/api/handler/packages/handler.go](registry/app/api/handler/packages/handler.go)
- [registry/app/api/handler/utils/errors.go](registry/app/api/handler/utils/errors.go)
- [registry/app/api/handler/utils/request.go](registry/app/api/handler/utils/request.go)
- [registry/app/api/interfaces/package_type_factory.go](registry/app/api/interfaces/package_type_factory.go)
- [registry/app/api/interfaces/package_wrapper.go](registry/app/api/interfaces/package_wrapper.go)
- [registry/app/api/middleware/auth.go](registry/app/api/middleware/auth.go)
- [registry/app/api/middleware/bandwidth_stats.go](registry/app/api/middleware/bandwidth_stats.go)
- [registry/app/api/middleware/download_stats.go](registry/app/api/middleware/download_stats.go)
- [registry/app/api/router/maven/route.go](registry/app/api/router/maven/route.go)
- [registry/app/api/router/packages/route.go](registry/app/api/router/packages/route.go)
- [registry/app/api/wire.go](registry/app/api/wire.go)
- [registry/app/auth/auth.go](registry/app/auth/auth.go)
- [registry/app/helpers/package_wrapper.go](registry/app/helpers/package_wrapper.go)
- [registry/app/helpers/pkg/cargo.go](registry/app/helpers/pkg/cargo.go)
- [registry/app/helpers/pkg/docker.go](registry/app/helpers/pkg/docker.go)
- [registry/app/helpers/pkg/generic.go](registry/app/helpers/pkg/generic.go)
- [registry/app/helpers/pkg/gopkg.go](registry/app/helpers/pkg/gopkg.go)
- [registry/app/helpers/pkg/helm.go](registry/app/helpers/pkg/helm.go)
- [registry/app/helpers/pkg/huggingface.go](registry/app/helpers/pkg/huggingface.go)
- [registry/app/helpers/pkg/maven.go](registry/app/helpers/pkg/maven.go)
- [registry/app/helpers/pkg/npm.go](registry/app/helpers/pkg/npm.go)
- [registry/app/helpers/pkg/nuget.go](registry/app/helpers/pkg/nuget.go)
- [registry/app/helpers/pkg/python.go](registry/app/helpers/pkg/python.go)
- [registry/app/metadata/cargo/metadata.go](registry/app/metadata/cargo/metadata.go)
- [registry/app/metadata/gopackage/metadata.go](registry/app/metadata/gopackage/metadata.go)
- [registry/app/metadata/npm/metadata.go](registry/app/metadata/npm/metadata.go)
- [registry/app/pkg/base/base.go](registry/app/pkg/base/base.go)
- [registry/app/pkg/cargo/helper.go](registry/app/pkg/cargo/helper.go)
- [registry/app/pkg/cargo/local.go](registry/app/pkg/cargo/local.go)
- [registry/app/pkg/cargo/local_helper.go](registry/app/pkg/cargo/local_helper.go)
- [registry/app/pkg/cargo/proxy.go](registry/app/pkg/cargo/proxy.go)
- [registry/app/pkg/cargo/registry.go](registry/app/pkg/cargo/registry.go)
- [registry/app/pkg/cargo/remote_helper.go](registry/app/pkg/cargo/remote_helper.go)
- [registry/app/pkg/cargo/wire.go](registry/app/pkg/cargo/wire.go)
- [registry/app/pkg/gopackage/local.go](registry/app/pkg/gopackage/local.go)
- [registry/app/pkg/gopackage/local_helper.go](registry/app/pkg/gopackage/local_helper.go)
- [registry/app/pkg/gopackage/proxy.go](registry/app/pkg/gopackage/proxy.go)
- [registry/app/pkg/gopackage/registry.go](registry/app/pkg/gopackage/registry.go)
- [registry/app/pkg/gopackage/utils/utils.go](registry/app/pkg/gopackage/utils/utils.go)
- [registry/app/pkg/maven/controller.go](registry/app/pkg/maven/controller.go)
- [registry/app/pkg/maven/local.go](registry/app/pkg/maven/local.go)
- [registry/app/pkg/maven/registry.go](registry/app/pkg/maven/registry.go)
- [registry/app/pkg/maven/remote.go](registry/app/pkg/maven/remote.go)
- [registry/app/pkg/maven/response.go](registry/app/pkg/maven/response.go)
- [registry/app/pkg/maven/utils/utils.go](registry/app/pkg/maven/utils/utils.go)
- [registry/app/pkg/maven/wire.go](registry/app/pkg/maven/wire.go)
- [registry/app/pkg/npm/local.go](registry/app/pkg/npm/local.go)
- [registry/app/pkg/npm/proxy.go](registry/app/pkg/npm/proxy.go)
- [registry/app/pkg/npm/registry.go](registry/app/pkg/npm/registry.go)
- [registry/app/pkg/npm/wire.go](registry/app/pkg/npm/wire.go)
- [registry/app/pkg/nuget/helper.go](registry/app/pkg/nuget/helper.go)
- [registry/app/pkg/nuget/local.go](registry/app/pkg/nuget/local.go)
- [registry/app/pkg/nuget/proxy.go](registry/app/pkg/nuget/proxy.go)
- [registry/app/pkg/nuget/registry.go](registry/app/pkg/nuget/registry.go)
- [registry/app/pkg/nuget/wire.go](registry/app/pkg/nuget/wire.go)
- [registry/app/pkg/python/local_helper_test.go](registry/app/pkg/python/local_helper_test.go)
- [registry/app/pkg/python/utils/utils.go](registry/app/pkg/python/utils/utils.go)
- [registry/app/pkg/types/cargo/types.go](registry/app/pkg/types/cargo/types.go)
- [registry/app/pkg/types/gopackage/types.go](registry/app/pkg/types/gopackage/types.go)
- [registry/app/pkg/types/npm/types.go](registry/app/pkg/types/npm/types.go)
- [registry/app/pkg/types/nuget/types.go](registry/app/pkg/types/nuget/types.go)
- [registry/app/remote/controller/proxy/maven/controller.go](registry/app/remote/controller/proxy/maven/controller.go)
- [registry/app/remote/controller/proxy/maven/local.go](registry/app/remote/controller/proxy/maven/local.go)
- [registry/app/remote/registry/cargo.go](registry/app/remote/registry/cargo.go)
- [registry/app/utils/cargo/wire.go](registry/app/utils/cargo/wire.go)
- [registry/app/utils/gopackage/helper.go](registry/app/utils/gopackage/helper.go)
- [registry/app/utils/gopackage/wire.go](registry/app/utils/gopackage/wire.go)
- [registry/tests/gopkg/00_conformance_suite_test.go](registry/tests/gopkg/00_conformance_suite_test.go)
- [registry/tests/gopkg/01_download_test.go](registry/tests/gopkg/01_download_test.go)
- [registry/tests/gopkg/02_upload_test.go](registry/tests/gopkg/02_upload_test.go)
- [registry/tests/gopkg/03_content_discovery_test.go](registry/tests/gopkg/03_content_discovery_test.go)
- [registry/tests/gopkg/04_error_test.go](registry/tests/gopkg/04_error_test.go)
- [registry/tests/gopkg/README.md](registry/tests/gopkg/README.md)
- [registry/tests/gopkg/config.go](registry/tests/gopkg/config.go)
- [registry/tests/gopkg/reporter.go](registry/tests/gopkg/reporter.go)
- [registry/tests/gopkg/reporter_init.go](registry/tests/gopkg/reporter_init.go)

</details>



## Purpose and Scope

This page documents the package type handler system and client setup detail generation within the Artifact Registry. It covers how the registry generates package-specific instructions for users to push, pull, and manage artifacts across different package formats (Docker, Maven, NPM, NuGet, Cargo, Go, etc.). The page explains the architecture for dispatching to package-specific handlers and generating CLI commands for client tools.

For information about the overall Artifact Registry architecture and data model, see [Artifact Registry Architecture and Data Model](#5.1). For details about the storage layer implementation, see [Storage System and File Management](#5.2).

## Package Type System

The registry supports multiple package formats through a unified package type system. Each package type has distinct storage patterns, metadata requirements, and client interaction protocols.

### Supported Package Types

The system defines package types as an enumeration in the OpenAPI contract:

| Package Type | Constant | Description |
|--------------|----------|-------------|
| Docker | `PackageTypeDOCKER` | OCI-compliant container images |
| Helm | `PackageTypeHELM` | Kubernetes package manager charts |
| Maven | `PackageTypeMAVEN` | Java build tool artifacts |
| NPM | `PackageTypeNPM` | Node.js packages |
| Python | `PackageTypePYTHON` | Python packages (wheels, source dists) |
| Generic | `PackageTypeGENERIC` | Arbitrary file artifacts |
| Go | `PackageTypeGO` | Go modules |
| Nuget | `PackageTypeNUGET` | .NET packages |
| RPM | `PackageTypeRPM` | Red Hat package manager |
| Cargo | `PackageTypeCARGO` | Rust packages |
| HuggingFace | `PackageTypeHUGGINGFACE` | ML models and datasets |

**Sources:** [registry/app/api/openapi/contracts/artifact/types.gen.go:33-46]()

## Client Setup Details API

The registry provides an API endpoint to generate package-specific setup instructions for CLI clients. This endpoint returns structured data containing commands, authentication steps, and configuration examples.

### API Endpoint

The endpoint is defined as:
- **Path:** `/registry/{registry_ref}/client-setup-details`
- **Method:** GET
- **Handler:** `GetClientSetupDetails`
- **Parameters:** `artifact` (optional), `version` (optional)

```mermaid
graph TB
    Request["GET /registry/{registry_ref}/client-setup-details"]
    GetClientSetupDetails["GetClientSetupDetails<br/>(get_client_setup_details.go:36)"]
    GetRegistryRequestBaseInfo["GetRegistryRequestBaseInfo"]
    CheckPermissions["CheckRegistry<br/>(enum.PermissionRegistryView)"]
    GetRegistry["RegistryRepository.GetByParentIDAndName"]
    GenerateClientSetupDetails["GenerateClientSetupDetails<br/>(get_client_setup_details.go:99)"]
    PackageTypeSwitch{"Switch on<br/>packageType"}
    DockerHandler["generateDockerClientSetupDetail"]
    MavenHandler["generateMavenClientSetupDetail"]
    HelmHandler["generateHelmClientSetupDetail"]
    GenericHandler["generateGenericClientSetupDetail"]
    OtherHandlers["Other package handlers"]
    PackageWrapper["PackageWrapper.GetClientSetupDetails"]
    ReplacePlaceholders["replacePlaceholders"]
    Response["ClientSetupDetailsResponseJSONResponse"]
    
    Request --> GetClientSetupDetails
    GetClientSetupDetails --> GetRegistryRequestBaseInfo
    GetClientSetupDetails --> CheckPermissions
    GetClientSetupDetails --> GetRegistry
    GetClientSetupDetails --> GenerateClientSetupDetails
    GenerateClientSetupDetails --> PackageTypeSwitch
    PackageTypeSwitch -->|"PackageTypeDOCKER"| DockerHandler
    PackageTypeSwitch -->|"PackageTypeMAVEN"| MavenHandler
    PackageTypeSwitch -->|"PackageTypeHELM"| HelmHandler
    PackageTypeSwitch -->|"PackageTypeGENERIC"| GenericHandler
    PackageTypeSwitch -->|"Other types"| OtherHandlers
    PackageTypeSwitch -->|"default"| PackageWrapper
    DockerHandler --> ReplacePlaceholders
    MavenHandler --> ReplacePlaceholders
    HelmHandler --> ReplacePlaceholders
    GenericHandler --> ReplacePlaceholders
    ReplacePlaceholders --> Response
```

**Sources:** [registry/app/api/controller/metadata/get_client_setup_details.go:36-142](), [registry/app/api/openapi/api.yaml:440-463]()

### ClientSetupDetails Structure

The response contains a structured representation of setup instructions organized into sections and steps.

```mermaid
classDiagram
    class ClientSetupDetails {
        +string MainHeader
        +string SecHeader
        +ClientSetupSection[] Sections
    }
    
    class ClientSetupSection {
        +string Header
        +string SecHeader
        +SectionType Type
        +ClientSetupStep[] Steps
    }
    
    class ClientSetupStep {
        +string Header
        +ClientSetupStepCommand[] Commands
        +ClientSetupStepType Type
    }
    
    class ClientSetupStepCommand {
        +string Label
        +string Value
    }
    
    class SectionType {
        <<enumeration>>
        INLINE
        TABS
    }
    
    class ClientSetupStepType {
        <<enumeration>>
        Static
        GenerateToken
    }
    
    ClientSetupDetails --> ClientSetupSection
    ClientSetupSection --> ClientSetupStep
    ClientSetupSection --> SectionType
    ClientSetupStep --> ClientSetupStepCommand
    ClientSetupStep --> ClientSetupStepType
```

**Sources:** [registry/app/api/openapi/contracts/artifact/types.gen.go:384-422]()

## Package Type Handlers

The system uses specialized handlers for each package type. These handlers manage local storage, proxying to upstream registries, and protocol-specific metadata.

### Router and Dispatching
The `NewRouter` function in `registry/app/api/router/packages/route.go` sets up routes for all supported package types. It applies middleware for authentication, authorization, and statistics tracking before calling the specific handler.

```mermaid
graph TD
    Router["chi.Router"]
    Authn["middlewareauthn.Attempt"]
    Access["middleware.RequestPackageAccess"]
    Stats["middleware.TrackDownloadStat"]
    
    Router -->|"/maven"| Maven["maven.Handler"]
    Router -->|"/generic"| Generic["generic.Handler"]
    Router -->|"/python"| Python["python.Handler"]
    Router -->|"/nuget"| Nuget["nuget.Handler"]
    Router -->|"/npm"| NPM["npm.Handler"]
    Router -->|"/cargo"| Cargo["cargo.Handler"]
    Router -->|"/go"| Go["gopackage.Handler"]
    
    Maven --> Controller["maven.Controller"]
    Controller --> Local["maven.LocalRegistry"]
    Controller --> Remote["maven.RemoteRegistry"]
```

**Sources:** [registry/app/api/router/packages/route.go:50-160]()

### Docker/OCI Implementation
The Docker implementation follows the OCI distribution specification. It uses a `ManifestService` to handle manifest operations and a `LocalRegistry` for blob and tag management.

- **Local Registry:** Manages manifests, blobs, and tags in the database and underlying storage.
- **Manifest Service:** Handles DB operations for tagging, putting manifests, and checking for existence.

**Sources:** [registry/app/pkg/docker/local.go:150-205](), [registry/app/pkg/docker/manifest_service.go:113-144]()

### Maven Implementation
The Maven handler extracts group ID, artifact ID, and version from the URL path. It supports both local storage and upstream proxying.

- **Path Extraction:** `ExtractPathVars` splits the path into segments to identify the artifact coordinates [registry/app/api/handler/maven/base.go:182-196]().
- **Local Registry:** Uses a `FileManager` to store and retrieve `.jar`, `.pom`, and metadata files [registry/app/pkg/maven/local.go:93-130]().
- **Handler Logic:** `GetArtifactInfo` validates the root space and registry before dispatching requests [registry/app/api/handler/maven/base.go:88-177]().

**Sources:** [registry/app/api/handler/maven/base.go:88-196](), [registry/app/pkg/maven/local.go:93-130]()

### NPM Implementation
The NPM implementation handles `.tgz` uploads and metadata updates. It uses a specialized `NPMPackageType` helper to manage metadata asynchronously.

- **Upload:** `UploadPackageFile` parses the package, uploads the tarball, and updates metadata [registry/app/pkg/npm/local.go:131-177]().
- **Metadata:** `UpdatePackageMetadata` is used to rebuild the `package.json` representation for the registry [registry/app/helpers/pkg/npm.go:241-256]().
- **Local Base Integration:** Uses `UpdateFileManagerAndCreateArtifact` to persist the artifact and its metadata [registry/app/pkg/npm/local.go:155-163]().

**Sources:** [registry/app/pkg/npm/local.go:131-177](), [registry/app/helpers/pkg/npm.go:241-256](), [registry/app/pkg/base/base.go:89-96]()

### NuGet Implementation
NuGet handlers support both V2 and V3 API endpoints.
- **Service Endpoints:** `GetServiceEndpoint` generates the V3 service index URL [registry/app/pkg/nuget/local.go:79-88]().
- **Package Listing:** `ListPackageVersion` retrieves versions from the `ArtifactRepository` [registry/app/pkg/nuget/local.go:109-136]().
- **Authentication:** Supports NuGet API keys via `middleware.CheckNugetAPIKey` [registry/app/api/middleware/auth.go:195-207]().

**Sources:** [registry/app/pkg/nuget/local.go:79-136](), [registry/app/api/middleware/auth.go:195-207]()

### Generic Package Handler
The Generic handler supports arbitrary file artifacts with both flat and nested path structures.

- **File Operations:** Supports `GetFile`, `PutFile`, and `DeleteFile` via the `generic.Handler` [registry/app/api/router/packages/route.go:97-111]().
- **Path Validation:** Uses regex for package names, versions, and file paths [registry/app/api/handler/generic/base.go:52-65]().
- **Artifact Info:** `GetGenericArtifactInfo` resolves the registry and validates patterns [registry/app/api/handler/generic/base.go:103-195]().

**Sources:** [registry/app/api/router/packages/route.go:81-111](), [registry/app/api/handler/generic/base.go:103-195]()

## Pull Command Generation

The system generates package-specific pull commands for displaying in artifact lists and details. The `GetPullCommand` function dispatches to package-specific command generators based on the package type.

```mermaid
graph LR
    GetPullCommand["GetPullCommand<br/>(utils.go:318)"]
    PackageTypeSwitch{"Package Type"}
    DockerPull["GetDockerPullCommand<br/>docker pull ..."]
    HelmPull["GetHelmPullCommand<br/>helm pull oci://..."]
    GenericPull["GetGenericArtifactFileDownloadCommand<br/>curl ..."]
    PythonPull["GetPythonDownloadCommand<br/>pip install ..."]
    NPMPull["GetNPMDownloadCommand<br/>npm install ..."]
    RPMPull["GetRPMDownloadCommand<br/>yum install ..."]
    NugetPull["GetNugetDownloadCommand<br/>nuget install ..."]
    GoPull["GetGoDownloadCommand<br/>go get ..."]
    HFPull["GetHuggingFaceArtifactFileDownloadCommand<br/>curl ..."]
    
    GetPullCommand --> PackageTypeSwitch
    PackageTypeSwitch -->|"DOCKER"| DockerPull
    PackageTypeSwitch -->|"HELM"| HelmPull
    PackageTypeSwitch -->|"GENERIC"| GenericPull
    PackageTypeSwitch -->|"PYTHON"| PythonPull
    PackageTypeSwitch -->|"NPM"| NPMPull
    PackageTypeSwitch -->|"RPM"| RPMPull
    PackageTypeSwitch -->|"NUGET"| NugetPull
    PackageTypeSwitch -->|"GO"| GoPull
    PackageTypeSwitch -->|"HUGGINGFACE"| HFPull
```

**Sources:** [registry/app/api/controller/metadata/utils.go:318-371]()

## Placeholder Replacement

The client setup details use placeholders that are replaced with actual values based on the request context and artifact metadata.

| Placeholder | Description |
|-------------|-------------|
| `<HOSTNAME>` | Registry hostname without protocol |
| `<REGISTRY_NAME>` | Registry identifier |
| `<IMAGE_NAME>` | Artifact/image name |
| `<VERSION>` | Version/tag |
| `<USERNAME>` | User's email from session |
| `<API_KEY>` | Placeholder for token |

The `replacePlaceholders` function iterates through all sections and steps in the `ClientSetupDetails` structure, replacing placeholders in command values with actual values derived from the registry and user session.

**Sources:** [registry/app/api/controller/metadata/get_client_setup_details.go:2326-2522]()

## PackageWrapper Extension Point

The system provides an extension mechanism through the `PackageWrapper` interface, allowing new package types to be added without modifying core code.

### PackageWrapper Interface

```mermaid
classDiagram
    class PackageWrapper {
        <<interface>>
        +GetClientSetupDetails()
        +GetPackageURL()
        +GetFilePath()
        +GetFileMetadata()
        +GetArtifactMetadata()
    }
    
    class APIController {
        +PackageWrapper PackageWrapper
    }
    
    APIController --> PackageWrapper
```

When `GenerateClientSetupDetails` encounters a package type not handled by built-in handlers, it delegates to `PackageWrapper.GetClientSetupDetails`.

**Sources:** [registry/app/api/controller/metadata/get_client_setup_details.go:130-141](), [registry/app/api/interfaces/package_wrapper.go:24-52]()

---

# Page: Artifact Registry UI and Micro-Frontend

# Artifact Registry UI and Micro-Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/package.json](web/package.json)
- [web/scripts/jest/setup-file.js](web/scripts/jest/setup-file.js)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/app/app.module.scss](web/src/ar/app/app.module.scss)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/components/PackageTypeSelector/PackageTypeSelector.tsx](web/src/ar/components/PackageTypeSelector/PackageTypeSelector.tsx)
- [web/src/ar/components/TableCells/TableCells.tsx](web/src/ar/components/TableCells/TableCells.tsx)
- [web/src/ar/frameworks/RepositoryStep/Repository.tsx](web/src/ar/frameworks/RepositoryStep/Repository.tsx)
- [web/src/ar/frameworks/Version/Version.tsx](web/src/ar/frameworks/Version/Version.tsx)
- [web/src/ar/frameworks/strings/languageLoader.ts](web/src/ar/frameworks/strings/languageLoader.ts)
- [web/src/ar/gitness/utils/getARRouteDefinitions.ts](web/src/ar/gitness/utils/getARRouteDefinitions.ts)
- [web/src/ar/hooks/index.ts](web/src/ar/hooks/index.ts)
- [web/src/ar/hooks/useGetDownloadFileURL.ts](web/src/ar/hooks/useGetDownloadFileURL.ts)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/artifact-details/ArtifactDetails.tsx](web/src/ar/pages/artifact-details/ArtifactDetails.tsx)
- [web/src/ar/pages/artifact-details/components/ArtifactDetailsHeader/ArtifactDetailsHeader.tsx](web/src/ar/pages/artifact-details/components/ArtifactDetailsHeader/ArtifactDetailsHeader.tsx)
- [web/src/ar/pages/artifact-list/ArtifactListPage.tsx](web/src/ar/pages/artifact-list/ArtifactListPage.tsx)
- [web/src/ar/pages/artifact-list/RegistryArtifactListPage.tsx](web/src/ar/pages/artifact-list/RegistryArtifactListPage.tsx)
- [web/src/ar/pages/artifact-list/__tests__/ArtifactListPage.test.tsx](web/src/ar/pages/artifact-list/__tests__/ArtifactListPage.test.tsx)
- [web/src/ar/pages/artifact-list/__tests__/RegistryArtifactListPage.test.tsx](web/src/ar/pages/artifact-list/__tests__/RegistryArtifactListPage.test.tsx)
- [web/src/ar/pages/artifact-list/__tests__/__mockData__.ts](web/src/ar/pages/artifact-list/__tests__/__mockData__.ts)
- [web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTable.module.scss](web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTable.module.scss)
- [web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTable.tsx](web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTable.tsx)
- [web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTableCell.tsx](web/src/ar/pages/artifact-list/components/ArtifactListTable/ArtifactListTableCell.tsx)
- [web/src/ar/pages/artifact-list/components/RegistryArtifactListTable/RegistryArtifactListTable.tsx](web/src/ar/pages/artifact-list/components/RegistryArtifactListTable/RegistryArtifactListTable.tsx)
- [web/src/ar/pages/artifact-list/components/RegistryArtifactListTable/RegistryArtifactListTableCell.tsx](web/src/ar/pages/artifact-list/components/RegistryArtifactListTable/RegistryArtifactListTableCell.tsx)
- [web/src/ar/pages/dependency-firewall/DependencyFirewallPage.module.scss](web/src/ar/pages/dependency-firewall/DependencyFirewallPage.module.scss)
- [web/src/ar/pages/dependency-firewall/DependencyFirewallPage.module.scss.d.ts](web/src/ar/pages/dependency-firewall/DependencyFirewallPage.module.scss.d.ts)
- [web/src/ar/pages/dependency-firewall/DependencyFirewallPage.tsx](web/src/ar/pages/dependency-firewall/DependencyFirewallPage.tsx)
- [web/src/ar/pages/dependency-firewall/constants.ts](web/src/ar/pages/dependency-firewall/constants.ts)
- [web/src/ar/pages/digest-list/DigestListPage.tsx](web/src/ar/pages/digest-list/DigestListPage.tsx)
- [web/src/ar/pages/repository-details/CargoRepository/CargoRepositoryType.tsx](web/src/ar/pages/repository-details/CargoRepository/CargoRepositoryType.tsx)
- [web/src/ar/pages/repository-details/DockerRepository/DockerRepositoryType.tsx](web/src/ar/pages/repository-details/DockerRepository/DockerRepositoryType.tsx)
- [web/src/ar/pages/repository-details/GenericRepository/GenericRepositoryType.tsx](web/src/ar/pages/repository-details/GenericRepository/GenericRepositoryType.tsx)
- [web/src/ar/pages/repository-details/GoRepository/GoRepositoryType.tsx](web/src/ar/pages/repository-details/GoRepository/GoRepositoryType.tsx)
- [web/src/ar/pages/repository-details/HelmRepository/HelmRepositoryType.tsx](web/src/ar/pages/repository-details/HelmRepository/HelmRepositoryType.tsx)
- [web/src/ar/pages/repository-details/HuggingfaceRepositoryType/HuggingfaceRepositoryType.tsx](web/src/ar/pages/repository-details/HuggingfaceRepositoryType/HuggingfaceRepositoryType.tsx)
- [web/src/ar/pages/repository-details/MavenRepository/MavenRepository.tsx](web/src/ar/pages/repository-details/MavenRepository/MavenRepository.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/NpmRepositoryType.tsx](web/src/ar/pages/repository-details/NpmRepository/NpmRepositoryType.tsx)
- [web/src/ar/pages/repository-details/NuGetRepository/NuGetRepositoryType.tsx](web/src/ar/pages/repository-details/NuGetRepository/NuGetRepositoryType.tsx)
- [web/src/ar/pages/repository-details/PythonRepository/PythonRepositoryType.tsx](web/src/ar/pages/repository-details/PythonRepository/PythonRepositoryType.tsx)
- [web/src/ar/pages/repository-details/RPMRepository/RPMRepositoryType.tsx](web/src/ar/pages/repository-details/RPMRepository/RPMRepositoryType.tsx)
- [web/src/ar/pages/repository-details/RepositoryDetails.tsx](web/src/ar/pages/repository-details/RepositoryDetails.tsx)
- [web/src/ar/pages/repository-details/RepositoryDetailsTabPage.tsx](web/src/ar/pages/repository-details/RepositoryDetailsTabPage.tsx)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/repository-details/components/SetupClientContent/SetupClientContent.tsx](web/src/ar/pages/repository-details/components/SetupClientContent/SetupClientContent.tsx)
- [web/src/ar/pages/repository-details/constants.ts](web/src/ar/pages/repository-details/constants.ts)
- [web/src/ar/pages/repository-list/RepositoryListPage.tsx](web/src/ar/pages/repository-list/RepositoryListPage.tsx)
- [web/src/ar/pages/repository-list/RepositoryListTreeViewPage.tsx](web/src/ar/pages/repository-list/RepositoryListTreeViewPage.tsx)
- [web/src/ar/pages/repository-list/components/RepositoryListTable/index.tsx](web/src/ar/pages/repository-list/components/RepositoryListTable/index.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/DockerVersion/DockerVersionType.tsx](web/src/ar/pages/version-details/DockerVersion/DockerVersionType.tsx)
- [web/src/ar/pages/version-details/DockerVersion/__tests__/DockerArtifactListPage.test.tsx](web/src/ar/pages/version-details/DockerVersion/__tests__/DockerArtifactListPage.test.tsx)
- [web/src/ar/pages/version-details/GenericVersion/GenericVersionType.tsx](web/src/ar/pages/version-details/GenericVersion/GenericVersionType.tsx)
- [web/src/ar/pages/version-details/GenericVersion/__tests__/GenericArtifactListPage.test.tsx](web/src/ar/pages/version-details/GenericVersion/__tests__/GenericArtifactListPage.test.tsx)
- [web/src/ar/pages/version-details/HelmVersion/HelmVersionType.tsx](web/src/ar/pages/version-details/HelmVersion/HelmVersionType.tsx)
- [web/src/ar/pages/version-details/HelmVersion/__tests__/HelmArtifactListPage.test.tsx](web/src/ar/pages/version-details/HelmVersion/__tests__/HelmArtifactListPage.test.tsx)
- [web/src/ar/pages/version-details/MavenVersion/MavenVersion.tsx](web/src/ar/pages/version-details/MavenVersion/MavenVersion.tsx)
- [web/src/ar/pages/version-details/MavenVersion/__tests__/MavenArtifactListPage.test.tsx](web/src/ar/pages/version-details/MavenVersion/__tests__/MavenArtifactListPage.test.tsx)
- [web/src/ar/pages/version-details/NpmVersion/NpmVersionType.tsx](web/src/ar/pages/version-details/NpmVersion/NpmVersionType.tsx)
- [web/src/ar/pages/version-details/NuGetVersion/NuGetVersionType.tsx](web/src/ar/pages/version-details/NuGetVersion/NuGetVersionType.tsx)
- [web/src/ar/pages/version-details/PythonVersion/PythonVersionType.tsx](web/src/ar/pages/version-details/PythonVersion/PythonVersionType.tsx)
- [web/src/ar/pages/version-details/RPMVersion/RPMVersionType.tsx](web/src/ar/pages/version-details/RPMVersion/RPMVersionType.tsx)
- [web/src/ar/pages/version-details/VersionDetailsPage.tsx](web/src/ar/pages/version-details/VersionDetailsPage.tsx)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactFileListTable.module.scss](web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactFileListTable.module.scss)
- [web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactFilesContent.tsx](web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactFilesContent.tsx)
- [web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactListTableCells.tsx](web/src/ar/pages/version-details/components/ArtifactFileListTable/ArtifactListTableCells.tsx)
- [web/src/ar/pages/version-details/components/ArtifactFileListTable/utils.ts](web/src/ar/pages/version-details/components/ArtifactFileListTable/utils.ts)
- [web/src/ar/pages/version-details/components/VersionActions/AddTagMenuItem.module.scss](web/src/ar/pages/version-details/components/VersionActions/AddTagMenuItem.module.scss)
- [web/src/ar/pages/version-details/components/VersionActions/AddTagMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/AddTagMenuItem.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/AddTagModalContent.tsx](web/src/ar/pages/version-details/components/VersionActions/AddTagModalContent.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/VersionActions.tsx](web/src/ar/pages/version-details/components/VersionActions/VersionActions.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/types.ts](web/src/ar/pages/version-details/components/VersionActions/types.ts)
- [web/src/ar/pages/version-details/components/VersionDetailsHeader/VersionDetailsHeader.tsx](web/src/ar/pages/version-details/components/VersionDetailsHeader/VersionDetailsHeader.tsx)
- [web/src/ar/pages/version-details/context/VersionFilesProvider.tsx](web/src/ar/pages/version-details/context/VersionFilesProvider.tsx)
- [web/src/ar/pages/version-details/hooks/useAddTagModal.tsx](web/src/ar/pages/version-details/hooks/useAddTagModal.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/version-list/DockerVersion/VersionListTable/DockerDigestListTable.tsx](web/src/ar/pages/version-list/DockerVersion/VersionListTable/DockerDigestListTable.tsx)
- [web/src/ar/pages/version-list/DockerVersion/VersionListTable/__tests__/DockerVersionListTable.test.tsx](web/src/ar/pages/version-list/DockerVersion/VersionListTable/__tests__/DockerVersionListTable.test.tsx)
- [web/src/ar/pages/version-list/VersionListPage.tsx](web/src/ar/pages/version-list/VersionListPage.tsx)
- [web/src/ar/pages/version-list/__tests__/DockerVersionListPage.test.tsx](web/src/ar/pages/version-list/__tests__/DockerVersionListPage.test.tsx)
- [web/src/ar/pages/version-list/__tests__/HelmVersionListPage.test.tsx](web/src/ar/pages/version-list/__tests__/HelmVersionListPage.test.tsx)
- [web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.module.scss](web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.module.scss)
- [web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.module.scss.d.ts](web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.module.scss.d.ts)
- [web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.tsx](web/src/ar/pages/version-list/components/VersionListTable/VersionListTable.tsx)
- [web/src/ar/pages/version-list/components/VersionListTable/__tests__/VersionListTable.test.tsx](web/src/ar/pages/version-list/components/VersionListTable/__tests__/VersionListTable.test.tsx)
- [web/src/ar/pages/version-list/components/VersionListTable/constants.tsx](web/src/ar/pages/version-list/components/VersionListTable/constants.tsx)
- [web/src/ar/pages/version-list/components/VersionListTable/types.ts](web/src/ar/pages/version-list/components/VersionListTable/types.ts)
- [web/src/ar/pages/version-list/components/VersionListTable/utils.ts](web/src/ar/pages/version-list/components/VersionListTable/utils.ts)
- [web/src/ar/pages/version-list/strings/strings.en.yaml](web/src/ar/pages/version-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/routes/RouteDefinitions.ts](web/src/ar/routes/RouteDefinitions.ts)
- [web/src/ar/routes/RouteDestinations.tsx](web/src/ar/routes/RouteDestinations.tsx)
- [web/src/ar/routes/types.ts](web/src/ar/routes/types.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



## Overview

The Artifact Registry (AR) UI is a Module Federation micro-frontend that provides package management for 18 package types (Docker, Helm, Maven, NPM, Python, NuGet, RPM, Cargo, Go, Huggingface, Generic, Conda, Dart, Composer, Raw, Swift, Debian, Alpine). The MFE is consumed by Harness Enterprise or deployed standalone in Gitness OSS. This page covers the `MFEAppProps` interface contract, factory-based package type rendering, feature flag-driven type availability, upstream proxy configuration, and internationalization.

For backend registry storage and API handlers, see [5.1](), [5.2](), and [5.3]().

---

## Micro-Frontend Module Architecture

The Artifact Registry is built as a separate Webpack Module Federation micro-frontend. The module is configured with its own build pipeline and exposes specific components and utilities.

**Build Configuration and Entry Points**

```mermaid
graph TB
    subgraph BuildScripts["Build Scripts (package.json)"]
        DevAR["dev:ar<br/>NODE_ENV=development webpack serve"]
        BuildAR["build:ar<br/>rm -rf dist && webpack --config"]
        WebpackDevConfig["src/ar/config/webpack.dev.js"]
        WebpackProdConfig["src/ar/config/webpack.prod.js"]
    end
    
    subgraph MFEInterface["MFE Interface (MFEAppTypes.ts)"]
        MFEAppProps["interface MFEAppProps"]
        RenderUrl["renderUrl: string"]
        MatchPath["matchPath: string"]
        Scope["scope: Scope"]
        ParentContextObj["parentContextObj: ParentContextObj"]
        CustomHooks["customHooks: CustomHooks"]
        Components["components: Components"]
        CustomUtils["customUtils: CustomUtils"]
    end
    
    subgraph Consumers["Parent Applications"]
        Enterprise["Harness Enterprise<br/>(parent: Parent.Enterprise)"]
        OSS["Gitness OSS<br/>(parent: Parent.OSS)"]
    end
    
    DevAR --> WebpackDevConfig
    BuildAR --> WebpackProdConfig
    WebpackDevConfig --> MFEAppProps
    WebpackProdConfig --> MFEAppProps
    
    MFEAppProps --> RenderUrl
    MFEAppProps --> MatchPath
    MFEAppProps --> Scope
    MFEAppProps --> ParentContextObj
    MFEAppProps --> CustomHooks
    MFEAppProps --> Components
    MFEAppProps --> CustomUtils
    
    MFEAppProps --> Enterprise
    MFEAppProps --> OSS
```

Sources: [web/package.json:25-31](), [web/src/ar/MFEAppTypes.ts:135-153]()

### MFE Interface Contract

The `MFEAppProps` interface at [web/src/ar/MFEAppTypes.ts:135-153]() defines the contract:

| Property | Type | Purpose |
|----------|------|---------|
| `renderUrl` | `string` | Base URL for routing |
| `matchPath` | `string` | URL pattern match for the module |
| `scope` | `Scope` | `accountId`, `orgIdentifier`, `projectIdentifier`, `space` |
| `parentContextObj` | `ParentContextObj` | `appStoreContext`, `permissionsContext`, `licenseStoreProvider` |
| `customHooks` | `CustomHooks` | `useQueryParams`, `useModalHook`, `useConfirmationDialog`, etc. |
| `components` | `Components` | `RbacButton`, `RbacMenuItem`, `NGBreadcrumbs` |
| `customComponents` | `CustomComponents` | `SecretFormInput`, `VulnerabilityView`, `DependencyView` |
| `customUtils` | `CustomUtils` | `generateToken()`, `getCustomHeaders()`, `routeToRegistryDetails()` |
| `parent` | `Parent` | `Parent.OSS` or `Parent.Enterprise` |

Sources: [web/src/ar/MFEAppTypes.ts:45-50](), [web/src/ar/MFEAppTypes.ts:75-81](), [web/src/ar/MFEAppTypes.ts:89-104](), [web/src/ar/MFEAppTypes.ts:106-115](), [web/src/ar/MFEAppTypes.ts:124-133]()

---

## Package Type Management with Feature Flags

The AR UI supports multiple package types through a configuration system that uses feature flags to control availability. Package types can be enabled/disabled based on the deployment environment (OSS vs Enterprise) and feature flag settings.

**Repository Package Types**

```mermaid
graph TB
    subgraph Hook["useGetRepositoryTypes()"]
        UseFeatureFlags["useFeatureFlags()"]
        UseAppStore["useAppStore()"]
        RepositoryTypesArray["RepositoryTypes: RepositoryTypeListItem[]"]
    end
    
    subgraph FilterLogic["Filtering Logic (useGetRepositoryTypes.ts)"]
        MapFunction[".map(repo => ...)"]
        FFCheck["if (repo.disabled && repo.featureFlag &&<br/>featureFlags[repo.featureFlag])"]
        ParentCheck[".filter(each => each.parent<br/>? each.parent === parent : true)"]
        TagUpdate["tag: ComingSoon → Beta"]
    end
    
    subgraph PackageTypes["RepositoryPackageType Enum (types.ts)"]
        DOCKER["DOCKER"]
        HELM["HELM"]
        GENERIC["GENERIC"]
        RAW["RAW<br/>FF: HAR_RAW_PACKAGE"]
        MAVEN["MAVEN"]
        PYTHON["PYTHON"]
        NPM["NPM"]
        NUGET["NUGET"]
        RPM["RPM"]
        CARGO["CARGO"]
        GO["GO"]
        SWIFT["SWIFT<br/>FF: HAR_SWIFT_PACKAGE"]
    end
    
    UseFeatureFlags --> MapFunction
    UseAppStore --> MapFunction
    RepositoryTypesArray --> MapFunction
    
    MapFunction --> FFCheck
    FFCheck --> TagUpdate
    MapFunction --> ParentCheck
    
    RepositoryTypesArray --> DOCKER
    RepositoryTypesArray --> HELM
    RepositoryTypesArray --> GENERIC
    RepositoryTypesArray --> RAW
    RepositoryTypesArray --> MAVEN
    RepositoryTypesArray --> PYTHON
    RepositoryTypesArray --> NPM
    RepositoryTypesArray --> NUGET
    RepositoryTypesArray --> RPM
    RepositoryTypesArray --> CARGO
    RepositoryTypesArray --> GO
    RepositoryTypesArray --> SWIFT
```

Sources: [web/src/ar/hooks/useGetRepositoryTypes.ts:38-53](), [web/src/ar/hooks/useGetRepositoryTypes.ts:55-166]()

### Feature Flag Enum

The `FeatureFlags` enum at [web/src/ar/MFEAppTypes.ts:155-165]() controls package type availability:

| Feature Flag | Purpose |
|--------------|---------|
| `HAR_SOFT_DELETE_SUPPORT` | Enable soft delete/restore for artifacts |
| `HAR_DEPENDENCY_FIREWALL` | Enable security scanning and violations list |
| `HAR_SWIFT_PACKAGE` | Enable Swift package type |
| `HAR_RAW_PACKAGE` | Enable Raw package type |
| `HAR_ENABLE_UNTAGGED_IMAGES_SUPPORT` | Enable Docker untagged image support |

Sources: [web/src/ar/MFEAppTypes.ts:155-165]()

---

## Repository and Version Factory Pattern

The AR UI uses the factory pattern to handle package types with type-specific rendering.

### Version Factory Registration

The version factory provides package-specific rendering for version detail pages. Classes like `MavenVersionType` extend `VersionStep<T>` to implement specific UI behaviors.

| Method | Implementation (e.g., MavenVersionType) |
|--------|------------------------------------------|
| `renderVersionListTable` | Returns `VersionListTable` with specific column widths |
| `renderVersionDetailsTab` | Routes between OVERVIEW, ARTIFACT_DETAILS, EVALUATION_DETAILS |
| `renderVersionActions` | Returns `VersionActions` filtered by `allowedActionsOnVersion` |
| `renderArtifactRowSubComponent` | Provides expandable row content (e.g., file list) |

Sources: [web/src/ar/pages/version-details/MavenVersion/MavenVersion.tsx:55-162](), [web/src/ar/pages/version-details/GenericVersion/GenericVersionType.tsx:52-156](), [web/src/ar/pages/version-details/VersionFactory.tsx]()

---

## Upstream Proxy and Security UI

The AR acts as a caching proxy for external registries. The UI manages configuration and security violations.

**Upstream Proxy Package Types**

```mermaid
graph TB
    subgraph Hook["useGetUpstreamRepositoryPackageTypes()"]
        UpstreamList["UpstreamProxyPackageTypeList"]
    end
    
    subgraph TypeDefs["UpstreamProxyPackageType Enum (types.ts)"]
        UpstreamDOCKER["DOCKER"]
        UpstreamHELM["HELM"]
        UpstreamMAVEN["MAVEN"]
        UpstreamPYTHON["PYTHON"]
        UpstreamNPM["NPM"]
        UpstreamNUGET["NUGET"]
        UpstreamRPM["RPM"]
        UpstreamCARGO["CARGO"]
    end
    
    UpstreamList --> UpstreamDOCKER
    UpstreamList --> UpstreamHELM
    UpstreamList --> UpstreamMAVEN
    UpstreamList --> UpstreamPYTHON
    UpstreamList --> UpstreamNPM
    UpstreamList --> UpstreamNUGET
    UpstreamList --> UpstreamRPM
    UpstreamList --> UpstreamCARGO
```

Sources: [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts:56-166](), [web/src/ar/pages/upstream-proxy-details/types.ts:26-35]()

### Security Scanning and Violations

The UI provides a dedicated `ViolationsListPage` to track security policy breaches.

| Component | Purpose |
|-----------|---------|
| `ViolationsListPage` | Global list of blocked or warned dependencies |
| `BasicInformationContent` | Renders violation metadata with links to specific artifact versions |
| `ScanBadge` | Visual indicator of vulnerability status (Critical, High, Medium, Low) |
| `CreateExemptionForm` | UI for requesting temporary bypass of security blocks |

Sources: [web/src/ar/pages/violations-list/ViolationsListPage.tsx](), [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx:34-78](), [web/src/ar/pages/violations-list/strings/strings.en.yaml:68-87](), [web/src/ar/strings/strings.en.yaml:184-188](), [web/src/ar/components/Badge/ScanBadge.tsx]()

---

## Internationalization (i18n)

The AR UI uses a type-safe string management system. Strings are defined in YAML and transformed into the `StringsMap` interface.

**String Type System**

```mermaid
graph TB
    subgraph Generation["String Generation"]
        YAMLBase["strings.en.yaml"]
        YAMLVersion["version-details/strings/strings.en.yaml"]
        YAMLViolations["violations-list/strings/strings.en.yaml"]
        TypesOutput["src/ar/strings/types.ts<br/>interface StringsMap"]
    end
    
    subgraph Keys["StringsMap Example Keys"]
        VioName["'violationsList.violationDetailsModal.basicInformationSection.packageName'"]
        VerDel["'versionDetails.deleteVersionModal.title'"]
        RepoType["'repositoryTypes.docker'"]
    end
    
    YAMLBase --> TypesOutput
    YAMLVersion --> TypesOutput
    YAMLViolations --> TypesOutput
    
    TypesOutput --> VioName
    TypesOutput --> VerDel
    TypesOutput --> RepoType
```

Sources: [web/src/ar/strings/types.ts:12-160](), [web/src/ar/strings/strings.en.yaml:126-145](), [web/src/ar/pages/version-details/strings/strings.en.yaml:130-134](), [web/src/ar/pages/violations-list/strings/strings.en.yaml:18-22]()

### Parent Application Utilities

The MFE consumes utilities via `customUtils` for cross-module navigation and authentication.

| Utility | Code Entity |
|---------|-------------|
| Token Generation | `generateToken: () => Promise<string | GenerateTokenResponse>` |
| Route Resolution | `getRouteDefinitions: (routeParams) => ARRouteDefinitionsReturn` |
| Pipeline Linking | `getRouteToPipelineExecutionView: (params) => string` |

Sources: [web/src/ar/MFEAppTypes.ts:117-133](), [web/src/ar/gitness/utils/getARRouteDefinitions.ts]()

---

# Page: Upstream Proxy Configuration

# Upstream Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/secret/service.go](app/services/secret/service.go)
- [app/services/secret/wire.go](app/services/secret/wire.go)
- [app/url/package_paths.go](app/url/package_paths.go)
- [app/url/package_paths_test.go](app/url/package_paths_test.go)
- [app/url/provider.go](app/url/provider.go)
- [app/url/wire.go](app/url/wire.go)
- [git/api/foreachref/format.go](git/api/foreachref/format.go)
- [registry/app/api/controller/mocks/url_provider.go](registry/app/api/controller/mocks/url_provider.go)
- [registry/app/api/handler/python/handler_test.go](registry/app/api/handler/python/handler_test.go)
- [registry/app/common/url_utils.go](registry/app/common/url_utils.go)
- [registry/app/pkg/docker/compat.go](registry/app/pkg/docker/compat.go)
- [registry/app/pkg/docker/remote.go](registry/app/pkg/docker/remote.go)
- [registry/app/pkg/docker/response.go](registry/app/pkg/docker/response.go)
- [registry/app/pkg/gopackage/remote_helper.go](registry/app/pkg/gopackage/remote_helper.go)
- [registry/app/pkg/gopackage/wire.go](registry/app/pkg/gopackage/wire.go)
- [registry/app/pkg/python/local.go](registry/app/pkg/python/local.go)
- [registry/app/pkg/python/proxy.go](registry/app/pkg/python/proxy.go)
- [registry/app/pkg/python/remote_helper.go](registry/app/pkg/python/remote_helper.go)
- [registry/app/pkg/python/wire.go](registry/app/pkg/python/wire.go)
- [registry/app/remote/adapter/adapter.go](registry/app/remote/adapter/adapter.go)
- [registry/app/remote/adapter/awsecr/adapter.go](registry/app/remote/adapter/awsecr/adapter.go)
- [registry/app/remote/adapter/awsecr/auth.go](registry/app/remote/adapter/awsecr/auth.go)
- [registry/app/remote/adapter/commons/pypi/dto.go](registry/app/remote/adapter/commons/pypi/dto.go)
- [registry/app/remote/adapter/commons/pypi/dto_test.go](registry/app/remote/adapter/commons/pypi/dto_test.go)
- [registry/app/remote/adapter/crates/adapter.go](registry/app/remote/adapter/crates/adapter.go)
- [registry/app/remote/adapter/dockerhub/adapter.go](registry/app/remote/adapter/dockerhub/adapter.go)
- [registry/app/remote/adapter/dockerhub/consts.go](registry/app/remote/adapter/dockerhub/consts.go)
- [registry/app/remote/adapter/generic/adapter.go](registry/app/remote/adapter/generic/adapter.go)
- [registry/app/remote/adapter/goproxy/adapter.go](registry/app/remote/adapter/goproxy/adapter.go)
- [registry/app/remote/adapter/maven/adapter.go](registry/app/remote/adapter/maven/adapter.go)
- [registry/app/remote/adapter/native/adapter.go](registry/app/remote/adapter/native/adapter.go)
- [registry/app/remote/adapter/npmjs/adaptor.go](registry/app/remote/adapter/npmjs/adaptor.go)
- [registry/app/remote/adapter/nuget/adapter.go](registry/app/remote/adapter/nuget/adapter.go)
- [registry/app/remote/adapter/pypi/adapter.go](registry/app/remote/adapter/pypi/adapter.go)
- [registry/app/remote/adapter/rpm/adapter.go](registry/app/remote/adapter/rpm/adapter.go)
- [registry/app/remote/clients/registry/auth/authorizer.go](registry/app/remote/clients/registry/auth/authorizer.go)
- [registry/app/remote/clients/registry/client.go](registry/app/remote/clients/registry/client.go)
- [registry/app/remote/controller/proxy/controller.go](registry/app/remote/controller/proxy/controller.go)
- [registry/app/remote/controller/proxy/remote.go](registry/app/remote/controller/proxy/remote.go)
- [registry/app/remote/registry/gopackage.go](registry/app/remote/registry/gopackage.go)
- [web/src/ar/pages/repository-details/DockerRepository/__tests__/CreateDockerUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/DockerRepository/__tests__/CreateDockerUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/DockerRepository/__tests__/EditDockerRegistry.test.tsx](web/src/ar/pages/repository-details/DockerRepository/__tests__/EditDockerRegistry.test.tsx)
- [web/src/ar/pages/repository-details/DockerRepository/__tests__/EditDockerUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/DockerRepository/__tests__/EditDockerUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/GenericRepository/__tests__/EditGenericRegistry.test.tsx](web/src/ar/pages/repository-details/GenericRepository/__tests__/EditGenericRegistry.test.tsx)
- [web/src/ar/pages/repository-details/HelmRepository/__tests__/CreateHelmUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/HelmRepository/__tests__/CreateHelmUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/HelmRepository/__tests__/EditHelmRegistry.test.tsx](web/src/ar/pages/repository-details/HelmRepository/__tests__/EditHelmRegistry.test.tsx)
- [web/src/ar/pages/repository-details/HelmRepository/__tests__/EditHelmUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/HelmRepository/__tests__/EditHelmUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/MavenRepository/__tests__/CreateMavenUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/MavenRepository/__tests__/CreateMavenUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/MavenRepository/__tests__/EditMavenRegistry.test.tsx](web/src/ar/pages/repository-details/MavenRepository/__tests__/EditMavenRegistry.test.tsx)
- [web/src/ar/pages/repository-details/MavenRepository/__tests__/EditMavenUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/MavenRepository/__tests__/EditMavenUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/__tests__/CreateNpmRegistry.test.tsx](web/src/ar/pages/repository-details/NpmRepository/__tests__/CreateNpmRegistry.test.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/__tests__/CreateNpmUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/NpmRepository/__tests__/CreateNpmUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/__tests__/EditNpmRegistry.test.tsx](web/src/ar/pages/repository-details/NpmRepository/__tests__/EditNpmRegistry.test.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/__tests__/EditNpmUpstreamRegistry.test.tsx](web/src/ar/pages/repository-details/NpmRepository/__tests__/EditNpmUpstreamRegistry.test.tsx)
- [web/src/ar/pages/repository-details/NpmRepository/__tests__/__mockData__.ts](web/src/ar/pages/repository-details/NpmRepository/__tests__/__mockData__.ts)
- [web/src/ar/pages/repository-details/components/FormContent/RepositoryConfigurationFormContent.tsx](web/src/ar/pages/repository-details/components/FormContent/RepositoryConfigurationFormContent.tsx)
- [web/src/ar/pages/repository-details/components/FormContent/SelectContainerScannersFormSection.tsx](web/src/ar/pages/repository-details/components/FormContent/SelectContainerScannersFormSection.tsx)
- [web/src/ar/pages/repository-details/components/FormContent/SelectScannerFormSection.tsx](web/src/ar/pages/repository-details/components/FormContent/SelectScannerFormSection.tsx)
- [web/src/ar/pages/repository-details/components/FormContent/__tests__/RepositoryConfigurationFormContent.test.tsx](web/src/ar/pages/repository-details/components/FormContent/__tests__/RepositoryConfigurationFormContent.test.tsx)
- [web/src/ar/pages/repository-details/components/FormContent/__tests__/SelectContainerScannersFormSection.test.tsx](web/src/ar/pages/repository-details/components/FormContent/__tests__/SelectContainerScannersFormSection.test.tsx)
- [web/src/ar/pages/repository-details/strings/strings.en.yaml](web/src/ar/pages/repository-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/components/FormContent/DependencyFirewallConfigurationFormContent.tsx](web/src/ar/pages/upstream-proxy-details/components/FormContent/DependencyFirewallConfigurationFormContent.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx](web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx)

</details>



## Purpose and Scope

This document describes the Upstream Proxy configuration system within the Artifact Registry. Upstream proxies enable the registry to act as a caching layer for external artifact registries (such as Docker Hub, Maven Central, npmjs, PyPI, etc.), allowing users to pull artifacts through Harness while benefiting from local caching, unified access control, and reduced bandwidth consumption.

**Sources**: [registry/app/remote/controller/proxy/controller.go:51-89](), [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx:38-40]()

---

## System Overview

The Upstream Proxy system allows administrators to configure connections to external artifact registries. When a user requests an artifact that exists in an upstream proxy source, the registry fetches it from the external source, caches it locally, and serves it to the user. Subsequent requests are served from the local cache.

### Backend Proxy Controller
The core logic for handling proxied requests resides in the `proxy.Controller`. It manages the decision-making process for whether to serve a blob or manifest from local storage or fetch it from a remote source.

```mermaid
graph TB
    subgraph "External Registries"
        DockerHub["Docker Hub"]
        PyPI["PyPI"]
        NugetOrg["NuGet.org"]
        AWSECR["AWS ECR"]
    end
    
    subgraph "Proxy Controller Layer"
        Controller["proxy.Controller"]
        RemoteInterface["proxy.RemoteInterface"]
        Adapter["adapter.Adapter"]
    end
    
    subgraph "Local Storage"
        LocalReg["registryInterface"]
        LocalManifest["registryManifestInterface"]
        BlobStore["BlobStore"]
    end
    
    Controller -->|"UseLocalBlob"| LocalReg
    Controller -->|"UseLocalManifest"| LocalReg
    Controller -->|"ProxyManifest"| RemoteInterface
    RemoteInterface -->|"Implementation"| Adapter
    Adapter -->|"Fetch"| DockerHub
    Adapter -->|"Fetch"| PyPI
```

**Key Functions in `proxy.Controller`**:
- `UseLocalBlob`: Checks if a blob exists in local storage before attempting a remote fetch [registry/app/remote/controller/proxy/controller.go:135-142]().
- `UseLocalManifest`: Checks local storage for a manifest. If found, it compares the local digest with the remote digest to ensure the registry behaves as a true mirror. If a mismatch is detected, it forces a re-pull [registry/app/remote/controller/proxy/controller.go:156-202]().
- `ProxyManifest`: Proxies the manifest request to the remote server using the appropriate `RemoteInterface` [registry/app/remote/controller/proxy/controller.go:68-78]().

**Sources**: [registry/app/remote/controller/proxy/controller.go:52-89](), [registry/app/remote/controller/proxy/controller.go:197-202]()

---

## Remote Adapters and Registry Implementation

The system uses a factory pattern to create package-specific adapters that handle communication with different upstream providers.

### Adapter Architecture
Each package type implements the `adapter.Adapter` interface. The `native.Adapter` provides a base implementation for Docker V2 compatible registries [registry/app/remote/adapter/native/adapter.go:45-48]().

| Adapter Type | Implementation Class | Default URL / Entry Point |
|--------------|----------------------|---------------------------|
| DockerHub | `dockerhub.adapter` | `https://registry-1.docker.io` |
| PyPI | `pypi.adapter` | `https://pypi.org` |
| NuGet | `nuget.adapter` | `https://api.nuget.org/v3/index.json` [registry/app/remote/adapter/nuget/adapter.go:41-41]() |
| Python Proxy | `python.proxy` | Managed via `NewProxy` [registry/app/pkg/python/proxy.go:66-89]() |

### Example: Python (PyPI) Proxy Flow
For Python packages, the `python.proxy` implementation handles metadata fetching and file streaming. When a file is requested, it first checks `localRegistryHelper.FileExists`. If missing, it fetches from the remote and triggers an asynchronous `putFileToLocal` to cache the artifact [registry/app/pkg/python/proxy.go:112-141]().

```mermaid
sequenceDiagram
    participant Client
    participant PyProxy as python.proxy
    participant RemoteHelper as RemoteRegistryHelper
    participant LocalStore as python.LocalRegistryHelper
    
    Client->>PyProxy: DownloadPackageFile(info)
    PyProxy->>LocalStore: FileExists(info)
    LocalStore-->>PyProxy: false
    PyProxy->>RemoteHelper: GetFile(filename)
    RemoteHelper-->>PyProxy: io.ReadCloser
    PyProxy-->>Client: Stream file
    
    Note over PyProxy: Async Cache Task
    PyProxy->>PyProxy: putFileToLocal(info)
    PyProxy->>RemoteHelper: GetJSON(metadata)
    PyProxy->>LocalStore: Save file and metadata
```

**Sources**: [registry/app/pkg/python/proxy.go:99-144](), [registry/app/pkg/python/proxy.go:189-205](), [registry/app/remote/adapter/commons/pypi/dto.go:107-154]()

---

## Authentication and Security

Upstream proxies support various authentication modes to connect to private or rate-limited external registries.

### Authentication Modes
- **Anonymous**: No credentials required.
- **Username/Password**: Basic authentication using a username and a secret from the Harness Secret Manager.
- **Access Key/Secret Key**: Specifically for AWS ECR, using AWS IAM credentials.
- **Token Based**: Used for OCI registries that require bearer tokens [registry/app/remote/clients/registry/client.go:176-177]().

### Credential Resolution
The `native.NewAdapter` function resolves credentials using the `commons.GetCredentials` utility, which interacts with the `secret.Service` and `refcache.SpaceFinder` to retrieve decrypted values for `accessKey` and `secretKey` [registry/app/remote/adapter/native/adapter.go:51-69]().

**Sources**: [registry/app/remote/adapter/native/adapter.go:59-67](), [registry/app/remote/clients/registry/client.go:104-171]()

---

## UI Configuration and Frontend Components

The frontend provides a comprehensive interface for managing upstream proxies, integrated into both the standalone proxy settings and the repository configuration.

### Configuration Forms
The `UpstreamProxyConfigurationFormContent` component renders the main editing interface, which includes:
- **Details**: Basic metadata (name, URL) handled by `UpstreamProxyDetailsFormContent` [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx:92-92]().
- **Authentication**: Credential configuration via `UpstreamProxyAuthenticationFormContent` [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyAuthenticationFormContent.tsx:93-93]().
- **Filtering**: Include/Exclude patterns for controlling which artifacts are allowed to be proxied [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyIncludeExcludePatternFormContent.tsx:118-118]().
- **Dependency Firewall**: (Enterprise Only) Configuration for blocking or warning on malicious upstream packages [web/src/ar/pages/upstream-proxy-details/components/FormContent/DependencyFirewallConfigurationFormContent.tsx:129-129]().

### Advanced Options and Cleanup
In Enterprise environments, upstream proxies support advanced features like cleanup policies to manage the disk space consumed by cached artifacts. The form uses `CollapseContainer` to hide these by default unless configured [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx:121-127]().

```mermaid
graph LR
    subgraph "UpstreamProxyConfigurationForm"
        Details["UpstreamProxyDetailsFormContent"]
        Auth["UpstreamProxyAuthenticationFormContent"]
        Visibility["RepositoryVisibilityContent"]
        
        subgraph "Advanced (Enterprise)"
            Firewall["DependencyFirewallConfigurationFormContent"]
            Cleanup["UpstreamProxyCleanupPoliciesFormContent"]
            Patterns["UpstreamProxyIncludeExcludePatternFormContent"]
        end
    end
    
    UpstreamProxyConfigurationFormContent --> Details
    UpstreamProxyConfigurationFormContent --> Auth
    UpstreamProxyConfigurationFormContent --> Firewall
    UpstreamProxyConfigurationFormContent --> Cleanup
```

**Sources**: [web/src/ar/pages/upstream-proxy-details/components/FormContent/UpstreamProxyConfigurationFormContent.tsx:47-142](), [web/src/ar/pages/repository-details/components/FormContent/RepositoryConfigurationFormContent.tsx:122-144]()

---

## Integration with Virtual Repositories

A "Virtual" repository (local registry) can be configured to use multiple upstream proxies. The proxies are queried in a specific order defined by the user.

- **Ordering**: Proxies are queried by the ordered list provided in the repository configuration. The UI provides a `RepositoryUpstreamProxiesFormContent` to manage this list [web/src/ar/pages/repository-details/components/FormContent/RepositoryConfigurationFormContent.tsx:35-35]().
- **Filtering Rules**: `RepositoryIncludeExcludePatternFormContent` allows administrators to define patterns (e.g., `com.harness.*`) to restrict which artifacts can be pulled through specific proxies [web/src/ar/pages/repository-details/components/FormContent/RepositoryIncludeExcludePatternFormContent.tsx:37-37]().

**Sources**: [web/src/ar/pages/repository-details/components/FormContent/RepositoryConfigurationFormContent.tsx:129-133](), [web/src/ar/pages/repository-details/strings/strings.en.yaml:70-79]()

---

# Page: Security Scanning and Dependency Firewall

# Security Scanning and Dependency Firewall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/store/database/migrate/postgres/0158.down.sql](app/store/database/migrate/postgres/0158.down.sql)
- [app/store/database/migrate/postgres/0158.up.sql](app/store/database/migrate/postgres/0158.up.sql)
- [app/store/database/migrate/sqlite/0158.down.sql](app/store/database/migrate/sqlite/0158.down.sql)
- [app/store/database/migrate/sqlite/0158.up.sql](app/store/database/migrate/sqlite/0158.up.sql)
- [registry/app/api/controller/pkg/rpm/download.go](registry/app/api/controller/pkg/rpm/download.go)
- [registry/app/api/controller/pkg/rpm/metadata.go](registry/app/api/controller/pkg/rpm/metadata.go)
- [registry/app/api/controller/pkg/rpm/wire.go](registry/app/api/controller/pkg/rpm/wire.go)
- [registry/app/api/handler/rpm/download.go](registry/app/api/handler/rpm/download.go)
- [registry/app/api/handler/rpm/handler.go](registry/app/api/handler/rpm/handler.go)
- [registry/app/api/interfaces/dependency_firewall_checker.go](registry/app/api/interfaces/dependency_firewall_checker.go)
- [registry/app/api/interfaces/registry_helper.go](registry/app/api/interfaces/registry_helper.go)
- [registry/app/events/asyncprocessing/events.go](registry/app/events/asyncprocessing/events.go)
- [registry/app/helpers/dependency_firewall_checker.go](registry/app/helpers/dependency_firewall_checker.go)
- [registry/app/helpers/pkg/download_url_test.go](registry/app/helpers/pkg/download_url_test.go)
- [registry/app/helpers/pkg/node_path_test.go](registry/app/helpers/pkg/node_path_test.go)
- [registry/app/helpers/registry_helper.go](registry/app/helpers/registry_helper.go)
- [registry/app/helpers/wire.go](registry/app/helpers/wire.go)
- [registry/app/pkg/base/wrapper.go](registry/app/pkg/base/wrapper.go)
- [registry/app/pkg/rpm/helper.go](registry/app/pkg/rpm/helper.go)
- [registry/app/pkg/rpm/remote_helper.go](registry/app/pkg/rpm/remote_helper.go)
- [registry/app/store/database/task.go](registry/app/store/database/task.go)
- [registry/app/utils/rpm/helper.go](registry/app/utils/rpm/helper.go)
- [registry/services/asyncprocessing/rpm_helper.go](registry/services/asyncprocessing/rpm_helper.go)
- [registry/services/asyncprocessing/service.go](registry/services/asyncprocessing/service.go)
- [registry/services/asyncprocessing/wire.go](registry/services/asyncprocessing/wire.go)
- [registry/types/task.go](registry/types/task.go)
- [web/package.json](web/package.json)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/common/permissionTypes.ts](web/src/ar/common/permissionTypes.ts)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/exemption-details/components/ExemptionDetailsHeader/ExemptionDetailsHeaderContent.tsx](web/src/ar/pages/exemption-details/components/ExemptionDetailsHeader/ExemptionDetailsHeaderContent.tsx)
- [web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/Components.tsx](web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/Components.tsx)
- [web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.module.scss](web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.module.scss)
- [web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.module.scss.d.ts](web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.module.scss.d.ts)
- [web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.tsx](web/src/ar/pages/exemption-details/components/ExemptionDetailsSection/ExemptionDetailsSection.tsx)
- [web/src/ar/pages/exemption-list/components/ExemptionActions/DeleteExemptionMenuItem.tsx](web/src/ar/pages/exemption-list/components/ExemptionActions/DeleteExemptionMenuItem.tsx)
- [web/src/ar/pages/exemption-list/components/ExemptionActions/EditExemptionMenuItem.tsx](web/src/ar/pages/exemption-list/components/ExemptionActions/EditExemptionMenuItem.tsx)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationActions/RequestExemptionActionItem.tsx](web/src/ar/pages/violations-list/components/ViolationActions/RequestExemptionActionItem.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



The Security Scanning and Dependency Firewall system provides automated vulnerability assessment and policy enforcement for artifacts stored in the Harness Artifact Registry. It includes a sophisticated violation tracking system, exemption management workflows, and an asynchronous processing pipeline for handling package metadata and security evaluations.

## Dependency Firewall and Violations

The Dependency Firewall acts as a gatekeeper for upstream proxies and local repositories. When enabled via the `HAR_DEPENDENCY_FIREWALL` feature flag, it evaluates artifacts against defined policy sets [web/src/ar/MFEAppTypes.ts:161-162]().

### Violations Management
Violations are tracked at the version level. If a package version violates a policy (e.g., security vulnerabilities, license restrictions, or package age), it is marked with a specific status such as `BLOCKED` or `WARNING` [web/src/ar/strings/strings.en.yaml:34-40]().

*   **ViolationsListPage**: The central UI for viewing all security violations across the registry [web/src/ar/pages/violations-list/ViolationsListPage.tsx]().
*   **ScanBadge**: A reusable component that visualizes the security status of an artifact, including Critical, High, Medium, and Low vulnerability counts [web/src/ar/components/Badge/ScanBadge.tsx](), [web/src/ar/strings/strings.en.yaml:184-188]().
*   **ViolationDetailsModal**: Provides deep-dive information into why a package was flagged, including CVE IDs, CVSS scores, and fixed versions [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx:34-78]().

### Security Violation Data Flow
The frontend consumes the `ArtifactScanV3` and `ArtifactScanDetailsV3` contracts to render violation data [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx:49-51](). The UI displays details such as the "Policy Set Violated", "Last Evaluated At", and "Upstream Proxy" source [web/src/ar/pages/violations-list/strings/strings.en.yaml:9-15]().

Sources: [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx:51-84](), [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx:34-78](), [web/src/ar/strings/strings.en.yaml:184-188](), [web/src/ar/pages/violations-list/strings/strings.en.yaml:1-17]()

## Exemption Management

Exemptions allow users to temporarily bypass Dependency Firewall blocks for business-critical operations. This sub-system handles the full CRUD lifecycle of exemption requests.

### Exemption Workflow
1.  **Request**: Users request an exemption from the `ViolationActionsCell` or the violation details modal [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx:114-128]().
2.  **Justification**: Requests require business justification, duration in days, and a remediation plan [web/src/ar/pages/violations-list/strings/strings.en.yaml:75-82]().
3.  **Review**: Approvers can approve or reject requests. When a status is updated, notifications are sent to users with the "Exemption Approver" role [web/src/ar/pages/violations-list/strings/strings.en.yaml:61-70]().
4.  **Tracking**: The `ExemptionList` page tracks status (Pending, Approved, Rejected, Expired) and provides metadata like expiration dates [web/src/ar/strings/types.ts:116-134]().

### Code Entity Mapping: Exemptions
| UI Component | Purpose | Key Code Reference |
| :--- | :--- | :--- |
| `RequestExemptionActionItem` | Trigger for new exemption request | [web/src/ar/pages/violations-list/components/ViolationActions/RequestExemptionActionItem.tsx]() |
| `EditExemptionMenuItem` | Updates existing request details | [web/src/ar/pages/exemption-list/components/ExemptionActions/EditExemptionMenuItem.tsx]() |
| `DeleteExemptionMenuItem` | Removes an exemption request | [web/src/ar/pages/exemption-list/components/ExemptionActions/DeleteExemptionMenuItem.tsx]() |
| `createExemptionForm` | Form for submitting new justification | [web/src/ar/pages/violations-list/strings/strings.en.yaml:68-87]() |

Sources: [web/src/ar/pages/violations-list/strings/strings.en.yaml:59-87](), [web/src/ar/MFEAppTypes.ts:162](), [web/src/ar/strings/types.ts:85-136]()

## Async Processing Pipeline

The backend utilizes an asynchronous service to handle long-running tasks such as building registry indices, processing package metadata, and performing security evaluations.

### Async Service Architecture
The `asyncprocessing.Service` listens for events on the `RegistryAsyncProcessing` stream [registry/services/asyncprocessing/service.go:87-90](). It uses a `locker.Locker` to ensure that tasks for the same resource are processed sequentially [registry/services/asyncprocessing/service.go:164-169]().

### Task Handling
The service dispatches tasks based on `types.TaskKind` [registry/services/asyncprocessing/service.go:183-208]():
*   **BuildRegistryIndex**: Rebuilds top-level registry metadata (e.g., for RPM or Cargo).
*   **BuildPackageIndex**: Updates package-level version lists.
*   **BuildPackageMetadata**: Extracts metadata from package binaries (e.g., RPM headers).

### RPM Processing Implementation
The `rpmHelper` is a specialized component for managing RPM repository metadata (`repomd.xml`, `primary.xml.gz`, etc.) [registry/services/asyncprocessing/rpm_helper.go:47-55](). It supports both local repositories and upstream proxies [registry/services/asyncprocessing/rpm_helper.go:150-153]().

#### Registry Files Construction Flow
1.  **Find Root**: Locates the root space of the registry [registry/services/asyncprocessing/rpm_helper.go:142-145]().
2.  **Fetch Existing**: Retrieves current artifact information from the `ArtifactRepository` [registry/services/asyncprocessing/rpm_helper.go:146-149]().
3.  **Build Components**: Generates `primary`, `filelists`, and `other` metadata files [registry/services/asyncprocessing/rpm_helper.go:175-206]().
4.  **Finalize**: Updates the `repomd.xml` file to point to the new metadata chunks [registry/services/asyncprocessing/rpm_helper.go:208-210]().

### Async Pipeline Data Flow
Title: Registry Async Processing Flow
```mermaid
sequenceDiagram
    participant E as "events.System"
    participant S as "asyncprocessing.Service"
    participant L as "locker.Locker"
    participant H as "rpmHelper"
    participant DB as "store.TaskRepository"

    E->>S: "handleEventExecuteAsyncTask(Payload)"
    S->>L: "LockResource(TaskKey)"
    S->>DB: "Find(TaskKey)"
    alt "TaskKind == BuildRegistryIndex"
        S->>H: "BuildRegistryFiles(Registry)"
        H->>H: "buildPrimary()"
        H->>H: "buildRepoMDFile()"
    end
    S->>DB: "finalStatusUpdate(Success/Error)"
    S->>L: "Unlock()"
```
Sources: [registry/services/asyncprocessing/service.go:160-210](), [registry/services/asyncprocessing/rpm_helper.go:136-158](), [registry/services/asyncprocessing/service.go:43-46]()

## Integration with Frontend

The Artifact Registry Micro Frontend (MFE) integrates security scanning through the `VersionFactory` and `RepositoryFactory`.

### Security Visualization
The frontend uses the `ScanBadge` and specialized table cells to surface security data in package lists [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx:108-112]().

Title: Security UI Entity Mapping
```mermaid
graph TD
    subgraph "Frontend UI Components"
        VLP["ViolationsListPage"]
        SB["ScanBadge"]
        VDM["ViolationDetailsModal"]
        REA["RequestExemptionActionItem"]
    end

    subgraph "Backend Processing Logic"
        APS["asyncprocessing.Service"]
        RH["rpmHelper"]
        TK["TaskKindBuildPackageMetadata"]
    end

    VLP -- "Renders" --> SB
    VLP -- "Opens" --> VDM
    VDM -- "Contains" --> REA
    TK -- "Metadata Used By" --> VLP
    APS -- "Triggers" --> RH
    RH -- "Updates" --> TK
```
Sources: [web/src/ar/pages/violations-list/ViolationsListPage.tsx](), [web/src/ar/components/Badge/ScanBadge.tsx](), [registry/services/asyncprocessing/service.go:183-208](), [web/src/ar/pages/violations-list/components/ViolationActions/RequestExemptionActionItem.tsx]()

---

# Page: Gitspace Development Environments

# Gitspace Development Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/gitspace.go](types/gitspace.go)
- [types/infra_provider.go](types/infra_provider.go)
- [web/src/cde-gitness/assests/codeSandboxLogo.svg](web/src/cde-gitness/assests/codeSandboxLogo.svg)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx)
- [web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss](web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx](web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx)
- [web/src/cde-gitness/constants/index.ts](web/src/cde-gitness/constants/index.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx)
- [web/src/cde-gitness/strings/strings.en.yaml](web/src/cde-gitness/strings/strings.en.yaml)
- [web/src/cde-gitness/utils/SelectRepository.utils.tsx](web/src/cde-gitness/utils/SelectRepository.utils.tsx)
- [web/src/cde-gitness/utils/nameGenerator.utils.ts](web/src/cde-gitness/utils/nameGenerator.utils.ts)
- [web/src/services/cde/index.tsx](web/src/services/cde/index.tsx)
- [web/src/services/cde/swagger.yaml](web/src/services/cde/swagger.yaml)

</details>



## Overview

Gitspace is a Cloud Development Environment (CDE) system that provisions and manages remote, containerized development workspaces. Each gitspace provides an isolated environment connected to a Git repository with a user-selected IDE (VS Code, JetBrains IDEs, or AI-native editors). The system handles infrastructure provisioning, container orchestration, IDE setup, and lifecycle management.

**Key Components:**
- **Configuration Layer**: `GitspaceConfig` stores workspace templates with repository, IDE, and infrastructure settings.
- **Runtime Layer**: `GitspaceInstance` represents running workspace instances with state tracking.
- **Infrastructure Layer**: Pluggable providers (Docker, GCP, AWS) for compute resources.
- **Orchestration Layer**: Container management, IDE installation, SSH server setup.
- **Access Layer**: Multiple access methods (browser, SSH, IDE extensions) with authentication.

For deep technical details, see the following child pages:
- [Gitspace Architecture and Orchestration](#6.1)
- [Gitspace Data Model and State Management](#6.2)
- [Gitspace UI and User Workflows](#6.3)
- [Infrastructure Provisioning System](#6.4)
- [IDE Integration and Setup](#6.5)
- [Event-Driven Gitspace Operations](#6.6)

**Sources**: [types/gitspace.go:1-136](), [web/src/services/cde/index.tsx:80-104]()

## Core Data Model

The gitspace data model separates configuration (template) from runtime state (instance). A `types.GitspaceConfig` defines the workspace specification, while `types.GitspaceInstance` tracks the running state.

**Gitspace Configuration and Instance Relationship**

```mermaid
erDiagram
    GitspaceConfig ||--o{ GitspaceInstance : "instance"
    GitspaceConfig ||--|| "InfraProviderResource" : "resource"
    GitspaceConfig ||--|| "CodeRepo" : "embedded"
    GitspaceConfig ||--|| "GitspaceUser" : "embedded"
    
    GitspaceConfig {
        int64 ID "Internal DB ID"
        string Identifier "gconf_uid"
        string Name "gconf_display_name"
        enum_IDEType IDE "gconf_ide"
        int64 SpaceID "gconf_space_id"
        string SSHTokenIdentifier "gconf_ssh_token_identifier"
        bool IsMarkedForReset "gconf_is_marked_for_reset"
        string LogKey "Log stream key"
    }
    
    GitspaceInstance {
        int64 ID "gits_id"
        string Identifier "gits_uid"
        string URL "gits_url"
        string SSHCommand "gits_ssh_command"
        enum_GitspaceInstanceStateType State "gits_state"
        string ResourceUsage "gits_resource_usage"
        int64 TotalTimeUsed "gits_total_time_used"
        int64 LastUsed "gits_last_used"
        bool HasGitChanges "gits_has_git_changes"
    }
    
    "CodeRepo" {
        string URL "gconf_code_repo_url"
        string Ref "gconf_code_repo_ref"
        enum_GitspaceCodeRepoType Type "gconf_code_repo_type"
        string Branch "gconf_branch"
        string DevcontainerPath "gconf_devcontainer_path"
    }
```

**State Enums:**
- `enum.IDEType`: `vs_code`, `vs_code_web`, `cursor`, `windsurf`, `intellij`, `pycharm`, `goland`, `webstorm`, `clion`, `phpstorm`, `rubymine`, `rider` [web/src/services/cde/index.tsx:106-119]()
- `enum.GitspaceStateType`: `running`, `stopped`, `error`, `uninitialized`, `starting`, `stopping`, `cleaning` [web/src/services/cde/index.tsx:97-104]()
- `enum.GitspaceCodeRepoType`: `github`, `gitlab`, `harness_code`, `bitbucket`, `unknown`, `gitness`, `gitlab_on_prem`, `bitbucket_server`, `github_enterprise` [web/src/services/cde/index.tsx:25-34]()

For details, see [Gitspace Data Model and State Management](#6.2).

**Sources**: [types/gitspace.go:25-95](), [app/store/database/gitspace_config.go:65-91](), [app/store/database/gitspace_instance.go:64-87](), [web/src/services/cde/index.tsx:80-104]()

## System Architecture

The gitspace system uses a layered architecture. Components are organized into API controllers, services, orchestration, and data stores.

**Component Dependency Graph**

```mermaid
graph TB
    subgraph "Frontend Components"
        [ListGitspaces.tsx]
        [GitspaceDetails.tsx]
        [CDECreateGitspace.tsx]
    end
    
    subgraph "API Controllers"
        [gitspace_Controller]
        [Create_Action]
        [Action_Handler]
    end
    
    subgraph "Service Layer"
        [gitspace_Service]
        [infraprovider_Service]
    end
    
    subgraph "Data Persistence"
        [gitspaceConfigStore]
        [gitspaceInstanceStore]
    end
    
    [ListGitspaces.tsx] -- "Calls Action API" --> [Action_Handler]
    [GitspaceDetails.tsx] -- "Fetches Logs/State" --> [gitspace_Controller]
    [CDECreateGitspace.tsx] -- "Calls Create API" --> [Create_Action]
    
    [Create_Action] -- "Orchestrates creation" --> [gitspace_Service]
    [Action_Handler] -- "Triggers lifecycle actions" --> [gitspace_Service]
    
    [gitspace_Service] -- "CRUD Operations" --> [gitspaceConfigStore]
    [gitspace_Service] -- "Instance tracking" --> [gitspaceInstanceStore]
    [gitspace_Service] -- "Resource provisioning" --> [infraprovider_Service]
```

For details, see [Gitspace Architecture and Orchestration](#6.1).

**Sources**: [app/api/controller/gitspace/controller.go:29-60](), [app/api/controller/gitspace/create.go:71-75](), [app/api/controller/gitspace/action.go:37-41](), [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:112-160]()

## Gitspace Lifecycle and State Management

Gitspaces transition through states managed by `gitspace.Service` and tracked in `GitspaceInstance`. State transitions trigger events and orchestration operations.

**State Transition Flow:**
1. **Action Handler** ([app/api/controller/gitspace/action.go:80-107]()): Receives `start`, `stop`, or `reset` actions via `enum.GitspaceActionType`.
2. **Service Layer**: `gitspace.Service` methods like `StartGitspaceAction` or `StopGitspaceAction` trigger the underlying orchestration and emit events like `enum.GitspaceEventTypeGitspaceActionStart` [app/api/controller/gitspace/action.go:87]().
3. **State Mapping**: The `GetGitspaceState` function in [types/gitspace.go:129-158]() maps internal `GitspaceInstanceStateType` (e.g., `starting`, `running`, `cleaning`) to high-level `GitspaceStateType`.

For details, see [Gitspace Data Model and State Management](#6.2) and [Event-Driven Gitspace Operations](#6.6).

**Sources**: [app/api/controller/gitspace/action.go:80-107](), [types/gitspace.go:129-158](), [web/src/services/cde/index.tsx:38-77]()

## Infrastructure Provisioning System

The infrastructure layer provides compute resources. The system supports multiple provider types including `docker`, `harness_gcp`, and `harness_cloud` [web/src/services/cde/index.tsx:120]().

- **Resource Selection**: Handled via `SelectInfraProvider` components during creation [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:48]().
- **Provisioning**: The `createOrFindInfraProviderResource` method in the controller ensures compute resources are available before gitspace initialization [app/api/controller/gitspace/create.go:143-147]().
- **Monitoring**: Usage is tracked via `ResourceUsage` and `TotalTimeUsed` in the `GitspaceInstance` model [types/gitspace.go:79-81]().

For details, see [Infrastructure Provisioning System](#6.4).

**Sources**: [app/api/controller/gitspace/create.go:143-152](), [types/gitspace.go:70-95](), [web/src/services/cde/index.tsx:120-120]()

## IDE Integration and Access

Gitspace supports a wide variety of IDEs, including browser-based and desktop-based editors.

- **VS Code Web**: Accessed via a direct URL with a JWT token generated by the service [app/services/gitspace/find.go:165-177]().
- **Desktop IDEs**: Accessed via SSH commands stored in the instance [types/gitspace.go:75]().
- **AI-Native Editors**: Native support for `cursor` and `windsurf` via `enum.IDEType` [web/src/services/cde/index.tsx:109-110]().

For details, see [IDE Integration and Setup](#6.5).

**Sources**: [app/services/gitspace/find.go:154-177](), [web/src/services/cde/index.tsx:106-119](), [web/src/cde-gitness/constants/index.ts:76-100]()

## UI and User Workflows

The frontend provides a comprehensive interface for managing the Gitspace lifecycle:
- **Listing**: `ListGitspaces` displays status, resource usage, and action menus. It uses `getStatusColor` and `getStatusText` to represent the environment state [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104]().
- **Creation**: `CDECreateGitspace` handles SCM selection (Harness Code, GitHub, GitLab, etc.), IDE choice, and automated name generation [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:75-160]().
- **Monitoring**: `GitspaceDetails` provides an `EventTimelineAccordion` and a `Logger` component for viewing live container logs [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:46-68]().

For details, see [Gitspace UI and User Workflows](#6.3).

**Sources**: [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104](), [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:71-110](), [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:75-97]()

---

# Page: Gitspace Architecture and Orchestration

# Gitspace Architecture and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/gitspace/infrastructure/infra_post_exec.go](app/gitspace/infrastructure/infra_post_exec.go)
- [app/gitspace/infrastructure/trigger_infra_event.go](app/gitspace/infrastructure/trigger_infra_event.go)
- [app/gitspace/orchestrator/container/container_orchestrator.go](app/gitspace/orchestrator/container/container_orchestrator.go)
- [app/gitspace/orchestrator/container/devcontainer_config_utils.go](app/gitspace/orchestrator/container/devcontainer_config_utils.go)
- [app/gitspace/orchestrator/container/devcontainer_container_utils.go](app/gitspace/orchestrator/container/devcontainer_container_utils.go)
- [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go](app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go)
- [app/gitspace/orchestrator/container/runarg_utils.go](app/gitspace/orchestrator/container/runarg_utils.go)
- [app/gitspace/orchestrator/container/types.go](app/gitspace/orchestrator/container/types.go)
- [app/gitspace/orchestrator/container/util.go](app/gitspace/orchestrator/container/util.go)
- [app/gitspace/orchestrator/devcontainer/exec.go](app/gitspace/orchestrator/devcontainer/exec.go)
- [app/gitspace/orchestrator/ide/ide.go](app/gitspace/orchestrator/ide/ide.go)
- [app/gitspace/orchestrator/ide/vscode.go](app/gitspace/orchestrator/ide/vscode.go)
- [app/gitspace/orchestrator/ide/vscodeweb.go](app/gitspace/orchestrator/ide/vscodeweb.go)
- [app/gitspace/orchestrator/orchestrator_resume.go](app/gitspace/orchestrator/orchestrator_resume.go)
- [app/gitspace/orchestrator/orchestrator_trigger.go](app/gitspace/orchestrator/orchestrator_trigger.go)
- [app/gitspace/orchestrator/runarg/runArgs.yaml](app/gitspace/orchestrator/runarg/runArgs.yaml)
- [app/gitspace/orchestrator/runarg/static_provider.go](app/gitspace/orchestrator/runarg/static_provider.go)
- [app/gitspace/orchestrator/runarg/wire.go](app/gitspace/orchestrator/runarg/wire.go)
- [app/gitspace/orchestrator/utils/build_with_features.go](app/gitspace/orchestrator/utils/build_with_features.go)
- [app/gitspace/orchestrator/utils/download_features.go](app/gitspace/orchestrator/utils/download_features.go)
- [app/gitspace/orchestrator/utils/environment.go](app/gitspace/orchestrator/utils/environment.go)
- [app/gitspace/orchestrator/utils/image.go](app/gitspace/orchestrator/utils/image.go)
- [app/gitspace/orchestrator/utils/resolve_features.go](app/gitspace/orchestrator/utils/resolve_features.go)
- [app/gitspace/orchestrator/utils/sort_features.go](app/gitspace/orchestrator/utils/sort_features.go)
- [app/gitspace/orchestrator/wire.go](app/gitspace/orchestrator/wire.go)
- [app/gitspace/types/types.go](app/gitspace/types/types.go)
- [app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql](app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql)
- [app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql](app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql)
- [app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql](app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql)
- [app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql](app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql)
- [infraprovider/docker_provider.go](infraprovider/docker_provider.go)
- [infraprovider/infra_provider.go](infraprovider/infra_provider.go)
- [infraprovider/wire.go](infraprovider/wire.go)
- [types/devcontainer_config.go](types/devcontainer_config.go)
- [types/devcontainer_feature_config.go](types/devcontainer_feature_config.go)
- [types/enum/feature_option_value_type.go](types/enum/feature_option_value_type.go)
- [types/enum/feature_source_type.go](types/enum/feature_source_type.go)
- [types/gitspace_run_arg.go](types/gitspace_run_arg.go)
- [types/infrastructure.go](types/infrastructure.go)
- [types/resolved_feature.go](types/resolved_feature.go)

</details>



## Purpose and Scope

This page documents the architecture of the Gitspace system, which provides Cloud Development Environment (CDE) functionality in Harness Gitness. It covers the overall system design, the orchestrator component, infrastructure provisioning, container management abstraction, and the orchestrator trigger/resume flow.

For information about the Gitspace data model and state management, see [Gitspace Data Model and State Management](#6.2). For details on the UI components and user workflows, see [Gitspace UI and User Workflows](#6.3). For infrastructure provider details, see [Infrastructure Provisioning System](#6.4), and for IDE integration specifics, see [IDE Integration and Setup](#6.5).

---

## System Architecture Overview

The Gitspace system is built on a layered architecture with clear separation between API controllers, service orchestration, infrastructure provisioning, and container management.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "API Layer"
        GitspaceController["gitspace.Controller<br/>[controller/gitspace]"]
        InfraController["infraprovider.Controller<br/>[controller/infraprovider]"]
    end
    
    subgraph "Service Layer"
        GitspaceService["gitspace.Service<br/>[services/gitspace]"]
        InfraProviderService["infraprovider.Service<br/>[services/infraprovider]"]
        GitspaceEventService["gitspaceevent.Service"]
        GitspaceInfraEventService["gitspaceinfraevent.Service"]
    end
    
    subgraph "Orchestration Layer"
        Orchestrator["orchestrator.Orchestrator<br/>[app/gitspace/orchestrator]"]
        InfraProvisioner["infrastructure.InfraProvisioner<br/>[app/gitspace/infrastructure]"]
        ContainerOrchestrator["container.EmbeddedDockerOrchestrator<br/>[app/gitspace/orchestrator/container]"]
        IDEFactory["ide.Factory<br/>[app/gitspace/orchestrator/ide]"]
    end
    
    subgraph "Data Stores"
        GitspaceConfigStore["GitspaceConfigStore"]
        GitspaceInstanceStore["GitspaceInstanceStore"]
        InfraProviderResourceStore["InfraProviderResourceStore"]
        InfraProvisionedStore["InfraProvisionedStore"]
    end
    
    subgraph "External Systems"
        SCMProviders["SCM Providers<br/>(Gitness/GitHub/GitLab)"]
        InfraProviders["Infrastructure Providers<br/>(Docker/AWS/GCP)"]
        EventSystem["Event System<br/>(Redis/In-Memory)"]
    end
    
    GitspaceController --> GitspaceService
    InfraController --> InfraProviderService
    
    GitspaceService --> Orchestrator
    GitspaceService --> GitspaceConfigStore
    GitspaceService --> GitspaceInstanceStore
    
    Orchestrator --> InfraProvisioner
    Orchestrator --> ContainerOrchestrator
    Orchestrator --> IDEFactory
    Orchestrator --> SCMProviders
    
    InfraProvisioner --> InfraProviders
    InfraProvisioner --> InfraProviderResourceStore
    InfraProvisioner --> InfraProvisionedStore
```

**Sources:** [app/gitspace/orchestrator/orchestrator_trigger.go:48-63](), [app/gitspace/orchestrator/wire.go:38-70]()

---

## Orchestrator Component

The `Orchestrator` is the central component responsible for coordinating the entire gitspace lifecycle. It splits the workflow into two primary phases: **Trigger** (initiating infrastructure) and **Resume** (finalizing container and IDE setup).

### Orchestrator Responsibilities

```mermaid
graph LR
    subgraph "orchestrator.Orchestrator"
        TriggerStart["TriggerStartGitspace()"]
        ResumeStart["ResumeStartGitspace()"]
        FinishResume["FinishResumeStartGitspace()"]
        TriggerStop["TriggerStopGitspace()"]
    end
    
    subgraph "Dependencies"
        SCM["scm.SCM<br/>Code Repository Access"]
        InfraProvisioner["infrastructure.InfraProvisioner<br/>Infrastructure Setup"]
        ContainerFactory["container.Factory<br/>Container Management"]
        IDEFactory["ide.Factory<br/>IDE Installation"]
        EventReporter["events.Reporter<br/>Event Publishing"]
    end
    
    TriggerStart --> SCM
    TriggerStart --> InfraProvisioner
    ResumeStart --> ContainerFactory
    ResumeStart --> IDEFactory
    
    TriggerStart -.uses.-> EventReporter
```

**Sources:** [app/gitspace/orchestrator/orchestrator_trigger.go:48-96](), [app/gitspace/orchestrator/orchestrator_resume.go:36-148](), [app/gitspace/orchestrator/orchestrator_trigger.go:100-168]()

### Trigger/Resume Flow

The Gitspace lifecycle is asynchronous to handle long-running infrastructure provisioning.

1.  **TriggerStartGitspace**: Fetches `devcontainer.json` via the SCM service [app/gitspace/orchestrator/orchestrator_trigger.go:105-113](), validates settings [app/gitspace/orchestrator/orchestrator_trigger.go:119-122](), and triggers an infrastructure event [app/gitspace/orchestrator/orchestrator_trigger.go:157-165]().
2.  **ResumeStartGitspace**: Called once infrastructure is provisioned. It resolves secrets [app/gitspace/orchestrator/orchestrator_resume.go:44-50](), gets the appropriate container orchestrator for the provider type [app/gitspace/orchestrator/orchestrator_resume.go:86-93](), and calls `CreateAndStartGitspace` [app/gitspace/orchestrator/orchestrator_resume.go:138-145]().

---

## Container Management and Abstraction

The system abstracts container operations through the `container.Orchestrator` interface, allowing for different backends (primarily Docker).

### Embedded Docker Orchestrator

The `EmbeddedDockerOrchestrator` implements container management using the Docker SDK. It manages the lifecycle of the Gitspace container, including creation, starting stopped instances, and executing setup steps [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:48-53]().

| Function | Description |
| :--- | :--- |
| `CreateAndStartGitspace` | Main entry point to ensure a container is running and configured [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:108-115](). |
| `ExecuteSteps` | Sequentially executes a slice of `step` functions (e.g., clone, IDE setup) [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:70-88](). |
| `checkContainerState` | Maps Docker states (running, exited, etc.) to internal Gitspace states [app/gitspace/orchestrator/container/devcontainer_container_utils.go:103-131](). |

**Sources:** [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:41-102](), [app/gitspace/orchestrator/container/devcontainer_container_utils.go:54-60]()

### Container Setup Pipeline

When a container is newly created, the orchestrator executes a series of setup steps defined as `step` structs [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:56-60]().

```mermaid
graph TD
    subgraph "Setup Pipeline"
        Step1["Pull Image"]
        Step2["Create Container"]
        Step3["Start Container"]
        Step4["Clone Repository"]
        Step5["Setup IDE"]
        Step6["PostCreate Commands"]
    end
    
    CreateAndStartGitspace["EmbeddedDockerOrchestrator.CreateAndStartGitspace"] --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
```

**Sources:** [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:108-175]()

---

## Devcontainer Configuration Utilities

Gitspace heavily utilizes the `devcontainer.json` specification to define the development environment.

### Configuration Extraction

The system provides utilities to parse and apply devcontainer settings to the underlying container:

*   **Port Mapping**: `applyPortMappings` converts ports from the config into Docker `nat.PortMap` [app/gitspace/orchestrator/container/devcontainer_container_utils.go:152-153]().
*   **Lifecycle Hooks**: `mergeLifeCycleHooks` retrieves `postCreateCommand` or `postStartCommand` from features and config [app/gitspace/orchestrator/container/devcontainer_container_utils.go:216-240]().
*   **Run Arguments**: `prepareHostConfig` parses raw Docker CLI-style arguments like `capAdd`, `privileged`, and `securityOpt` [app/gitspace/orchestrator/container/devcontainer_container_utils.go:156-160]().

### Lifecycle Commands

The `LifecycleCommand` type handles the flexible nature of devcontainer commands, which can be strings, arrays, or maps [types/devcontainer_config.go:125-130](). It includes logic for unmarshaling [types/devcontainer_config.go:132-177]() and converting to executable arrays [types/devcontainer_config.go:196-224]().

**Sources:** [types/devcontainer_config.go:98-130](), [app/gitspace/orchestrator/container/devcontainer_container_utils.go:134-214]()

---

## IDE Integration Pattern

The `ide.IDE` interface defines how different editors are installed and launched within the container.

```mermaid
classDiagram
    class IDE {
        <<interface>>
        +Setup(ctx, exec, args, logger) error
        +Run(ctx, exec, args, logger) error
        +Port() *GitspacePort
        +Type() IDEType
        +GenerateURL(...) string
    }
    class VSCode {
        +Setup() Installs SSH & Extensions
        +Run() Starts SSH Server
    }
    class VSCodeWeb {
        +Setup() Downloads code-server
        +Run() Starts code-server binary
    }
    IDE <|-- VSCode
    IDE <|-- VSCodeWeb
```

### Key Implementations

1.  **VSCode (Desktop)**: Utilizes an SSH-based remote connection. Setup involves installing an SSH server [app/gitspace/orchestrator/ide/vscode.go:62-67]() and extensions [app/gitspace/orchestrator/ide/vscode.go:69-74]().
2.  **VSCode Web**: Installs `code-server` inside the container [app/gitspace/orchestrator/ide/vscodeweb.go:68-98](). It uses a custom script to find the installation path and injects media files for the UI [app/gitspace/orchestrator/ide/vscodeweb.go:100-122]().

**Sources:** [app/gitspace/orchestrator/ide/ide.go:35-64](), [app/gitspace/orchestrator/ide/vscode.go:34-78](), [app/gitspace/orchestrator/ide/vscodeweb.go:38-98]()

---

## Infrastructure Provisioning System

The `InfraProvisioner` manages the lifecycle of infrastructure resources. It uses a `Factory` to retrieve the correct `InfraProvider` implementation (e.g., `DockerProvider`) [app/gitspace/infrastructure/trigger_infra_event.go:100-103]().

### Docker Infrastructure Provider

The `DockerProvider` reuses the Docker engine running on the host. It provisions a named volume for the gitspace [infraprovider/docker_provider.go:53-87]() and handles port mapping [infraprovider/docker_provider.go:94-105]().

| Method | Description |
| :--- | :--- |
| `Provision` | Creates a Docker volume and initializes infrastructure metadata [infraprovider/docker_provider.go:53-118](). |
| `Deprovision` | Deletes the volume if user data deletion is requested [infraprovider/docker_provider.go:205-218](). |
| `Find` | Retrieves the current state of the provisioned Docker host and volume [infraprovider/docker_provider.go:121-155](). |

**Sources:** [infraprovider/infra_provider.go:24-99](), [infraprovider/docker_provider.go:33-200](), [app/gitspace/infrastructure/trigger_infra_event.go:42-67]()

---

## Summary of Key Classes and Functions

| Entity | Path | Role |
| :--- | :--- | :--- |
| `Orchestrator` | [app/gitspace/orchestrator/orchestrator_trigger.go:48]() | High-level coordinator of the Gitspace lifecycle. |
| `EmbeddedDockerOrchestrator` | [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:48]() | Docker-specific implementation of container management. |
| `DevcontainerConfig` | [types/devcontainer_config.go:98]() | Data structure representing the `devcontainer.json` spec. |
| `ManageContainer` | [app/gitspace/orchestrator/container/devcontainer_container_utils.go:69]() | Generic wrapper for Docker container actions (Start/Stop/Remove). |
| `InfraProvisioner` | [app/gitspace/infrastructure/trigger_infra_event.go:42]() | Service for triggering infrastructure events across providers. |
| `IDE` | [app/gitspace/orchestrator/ide/ide.go:35]() | Interface for IDE-specific setup and execution logic. |

**Sources:** [app/gitspace/orchestrator/orchestrator_trigger.go:48-63](), [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:48-53](), [types/devcontainer_config.go:98-115](), [app/gitspace/orchestrator/container/devcontainer_container_utils.go:69-75](), [app/gitspace/infrastructure/trigger_infra_event.go:42-67](), [app/gitspace/orchestrator/ide/ide.go:35-64]()

---

# Page: Gitspace Data Model and State Management

# Gitspace Data Model and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/events.go](app/api/controller/gitspace/events.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/api/handler/space/list_gitspaces.go](app/api/handler/space/list_gitspaces.go)
- [app/api/openapi/gitspace.go](app/api/openapi/gitspace.go)
- [app/api/request/gitspace.go](app/api/request/gitspace.go)
- [app/events/gitspace/events.go](app/events/gitspace/events.go)
- [app/services/gitspace/action_cleanup.go](app/services/gitspace/action_cleanup.go)
- [app/services/gitspace/action_delete.go](app/services/gitspace/action_delete.go)
- [app/services/gitspace/action_reset.go](app/services/gitspace/action_reset.go)
- [app/services/gitspace/actions.go](app/services/gitspace/actions.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceevent/handler.go](app/services/gitspaceevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/gitspaceoperationsevent/handler.go](app/services/gitspaceoperationsevent/handler.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_event.go](app/store/database/gitspace_event.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [types/enum/common.go](types/enum/common.go)
- [types/enum/gitspace.go](types/enum/gitspace.go)
- [types/enum/gitspace_event_type.go](types/enum/gitspace_event_type.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/gitspace.go](types/gitspace.go)
- [types/gitspace_event.go](types/gitspace_event.go)
- [types/image_data.go](types/image_data.go)
- [types/infra_provider.go](types/infra_provider.go)

</details>



## Purpose and Scope

This document describes the data model and state management system for Gitspaces (cloud development environments). It covers the core entities (`GitspaceConfig` and `GitspaceInstance`), their state machines, database schema, and how state transitions are tracked throughout the lifecycle.

For information about infrastructure provisioning workflows, see [Infrastructure Provisioning System](#6.4). For event-driven state updates, see [Event-Driven Gitspace Operations](#6.6). For the overall orchestration architecture, see [Gitspace Architecture and Orchestration](#6.1).

---

## Core Data Models

### GitspaceConfig Entity

The `GitspaceConfig` represents the desired configuration for a gitspace. It is the persistent definition that can spawn multiple instances over time.

**Key Attributes:**

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `int64` | Internal database identifier |
| `Identifier` | `string` | User-facing unique identifier (e.g., `my-gitspace-a1b2c3`) |
| `Name` | `string` | Display name |
| `IDE` | `enum.IDEType` | IDE type (VSCode, JetBrains, etc.) |
| `State` | `enum.GitspaceStateType` | Current computed state (derived from latest instance) |
| `InfraProviderResource` | `InfraProviderResource` | Infrastructure resource configuration |
| `CodeRepo` | `CodeRepo` | Source code repository details |
| `GitspaceUser` | `GitspaceUser` | Owner information |
| `GitspaceInstance` | `*GitspaceInstance` | Reference to latest instance |
| `IsDeleted` | `bool` | Soft delete flag |
| `IsMarkedForDeletion` | `bool` | Pending deletion flag |
| `IsMarkedForReset` | `bool` | Pending reset flag |
| `IsMarkedForInfraReset` | `bool` | Pending infrastructure reset flag |
| `AIAgents` | `[]enum.AIAgent` | AI agents enabled for this gitspace |

**Nested Structures:**

The `CodeRepo` embedded struct contains:
- `URL` - Repository URL
- `Type` - Repository type (`enum.GitspaceCodeRepoType`)
- `Branch` - Target branch
- `Ref` - Optional repository reference (for internal Gitness repos)
- `DevcontainerPath` - Path to devcontainer configuration

**Sources:** [types/gitspace.go:25-49](), [app/store/database/gitspace_config.go:65-91]()

---

### GitspaceInstance Entity

The `GitspaceInstance` represents a runtime instance of a gitspace. Multiple instances can exist for a single config (e.g., after stopping and restarting).

**Key Attributes:**

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `int64` | Internal database identifier |
| `GitSpaceConfigID` | `int64` | Foreign key to parent config |
| `Identifier` | `string` | Unique identifier for this instance |
| `State` | `enum.GitspaceInstanceStateType` | Instance runtime state |
| `URL` | `*string` | Access URL (e.g., IDE endpoint) |
| `SSHCommand` | `*string` | SSH command for access |
| `PluginURL` | `*string` | IDE-specific plugin URL |
| `ResourceUsage` | `*string` | Current resource utilization |
| `LastUsed` | `*int64` | Last access timestamp |
| `LastHeartbeat` | `*int64` | Last health check timestamp |
| `TotalTimeUsed` | `int64` | Cumulative runtime in milliseconds |
| `ActiveTimeStarted` | `*int64` | When instance became active |
| `ActiveTimeEnded` | `*int64` | When instance stopped being active |
| `AccessType` | `enum.GitspaceAccessType` | Access mechanism (SSH, etc.) |
| `MachineUser` | `*string` | Machine username for SSH |
| `HasGitChanges` | `*bool` | Whether uncommitted changes exist |
| `ErrorMessage` | `*string` | Error details if state is error |

**Sources:** [types/gitspace.go:70-95](), [app/store/database/gitspace_instance.go:64-87]()

---

### Infrastructure Provider Resource

The `InfraProviderResource` defines the compute resources available for gitspaces.

**Key Attributes:**

| Field | Type | Purpose |
|-------|------|---------|
| `ID` | `int64` | Internal identifier |
| `UID` | `string` | Resource identifier |
| `InfraProviderConfigID` | `int64` | Parent config ID |
| `InfraProviderType` | `enum.InfraProviderType` | Provider type (Docker, K8s, etc.) |
| `CPU`, `Memory`, `Disk` | `null.String` | Resource limits |
| `Region` | `string` | Geographic region |
| `Metadata` | `[]byte` | Provider-specific parameters (stored as JSON) |

**Sources:** [types/infra_provider.go:43-63](), [app/store/database/infra_provider_resource.go:58-75]()

---

## State Machine

### GitspaceConfig State Types

The `GitspaceConfig.State` field is **derived** from its latest `GitspaceInstance.State`. The mapping function `GetGitspaceState()` translates instance states to config states.

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "Config created"
    Uninitialized --> Starting: "Start action (GitspaceActionTypeStart)"
    Starting --> Running: "Provision complete"
    Starting --> Error: "Provision failed"
    Running --> Stopping: "Stop action (GitspaceActionTypeStop)"
    Stopping --> Stopped: "Stop complete"
    Stopped --> Starting: "Restart"
    Running --> Cleaning: "Reset action (GitspaceActionTypeReset)"
    Cleaning --> Starting: "Reset complete"
    Error --> Starting: "Retry start"
    Error --> Cleaning: "Reset after error"
```

**State Definitions:**

| Config State | Description | Derived From Instance States |
|--------------|-------------|------------------------------|
| `Uninitialized` | No instance or instance is deleted | `Uninitialized`, `Deleted`, `Cleaned`, empty |
| `Starting` | Infrastructure being provisioned | `Starting` |
| `Running` | Gitspace is active and accessible | `Running` |
| `Stopping` | Gitspace is being stopped | `Stopping` |
| `Stopped` | Gitspace is stopped but resources exist | `Stopped` |
| `Cleaning` | Resources being cleaned/reset | `Cleaning`, `Resetting` |
| `Error` | Operation failed | `Error`, `Unknown` |

**Sources:** [types/gitspace.go:129-158](), [app/api/controller/gitspace/action.go:81-103]()

---

### GitspaceInstance State Types

Instance states track the low-level infrastructure lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "Instance created"
    Uninitialized --> Starting: "Begin provision"
    Starting --> Running: "Container ready"
    Starting --> Error: "Provision error"
    Running --> Stopping: "Stop requested"
    Stopping --> Stopped: "Container stopped"
    Stopped --> Cleaning: "Reset/cleanup"
    Stopped --> Deleted: "Full deletion"
    Cleaning --> Cleaned: "Cleanup complete"
    Cleaned --> Deleted: "Purge"
    Error --> Cleaning: "Recovery cleanup"
```

**State Definitions:**

| Instance State | Description | Active Time Tracking |
|----------------|-------------|---------------------|
| `Uninitialized` | Record created, no infrastructure | No active time |
| `Starting` | Infrastructure provisioning in progress | No active time |
| `Running` | Container running, IDE accessible | `ActiveTimeStarted` set |
| `Stopping` | Shutting down container | Active time being calculated |
| `Stopped` | Container stopped, volumes preserved | `ActiveTimeEnded` set, `TotalTimeUsed` updated |
| `Cleaning` | Cleaning up resources (reset) | N/A |
| `Resetting` | Full reset in progress | N/A |
| `Cleaned` | Resources removed, config remains | N/A |
| `Deleted` | Fully deleted | N/A |
| `Error` | Operation failed with error | Varies by failure point |
| `Unknown` | State cannot be determined | N/A |

**Sources:** [types/gitspace.go:129-158](), [app/services/gitspaceinfraevent/handler.go:71-134]()

---

### State Transition Flow

**Gitspace Creation and Start:**

```mermaid
sequenceDiagram
    participant API as "gitspace.Controller.Create()"
    participant Svc as "gitspace.Service"
    participant Store as "gitspaceConfigStore"
    participant Orch as "Orchestrator"
    
    API->>Svc: "Create(gitspaceConfig)"
    Svc->>Store: "Insert into gitspace_configs"
    Note over Store: "State = Uninitialized"
    Store-->>API: "Config created"
    
    Note over API: "User triggers Action (Start)"
    API->>Svc: "StartGitspaceAction()"
    Svc->>Orch: "Trigger provisioning"
    Note over Orch: "Async provisioning"
    Svc->>Svc: "Emit GitspaceEventTypeGitspaceActionStart"
    Svc-->>API: "Config.State = Starting"
```

**Instance State Update via Event:**

```mermaid
sequenceDiagram
    participant Event as "gitspaceinfraevent.Service"
    participant Svc as "gitspace.Service"
    participant Store as "gitspaceInstanceStore"
    participant ConfigStore as "gitspaceConfigStore"
    
    Event->>Svc: "FindWithLatestInstance()"
    Svc->>ConfigStore: "FindByIdentifier()"
    ConfigStore-->>Svc: "Config with latest Instance"
    
    Event->>Event: "Process InfraEvent (Provision/Stop/Delete)"
    Event->>Store: "Update(instance)"
    Note over Store: "Update gits_state, gits_url, etc."
    
    Event->>Svc: "getGitspaceConfigState(instance)"
    Note over Svc: "Maps Instance State to Config State"
```

**Sources:** [app/api/controller/gitspace/create.go:71-202](), [app/api/controller/gitspace/action.go:37-107](), [app/services/gitspaceinfraevent/handler.go:31-141](), [app/services/gitspace/find.go:43-76]()

---

## Database Schema and Storage

### GitspaceConfig Table Schema

**Table:** `gitspace_configs`

| Column | Type | Description |
|--------|------|-------------|
| `gconf_id` | `int64` | Primary key |
| `gconf_uid` | `string` | Unique identifier |
| `gconf_display_name` | `string` | Display name |
| `gconf_ide` | `enum` | IDE type |
| `gconf_infra_provider_resource_id` | `int64` | FK to `infra_provider_resources` |
| `gconf_code_repo_url` | `string` | Repository URL |
| `gconf_code_repo_type` | `enum` | Repository type |
| `gconf_code_repo_ref` | `string` | Repository reference (nullable) |
| `gconf_branch` | `string` | Target branch |
| `gconf_devcontainer_path` | `string` | Devcontainer path (nullable) |
| `gconf_user_uid` | `string` | Owner user identifier |
| `gconf_space_id` | `int64` | FK to `spaces` |
| `gconf_created` | `int64` | Creation timestamp |
| `gconf_updated` | `int64` | Last update timestamp |
| `gconf_is_deleted` | `bool` | Soft delete flag |
| `gconf_is_marked_for_deletion` | `bool` | Pending deletion |
| `gconf_is_marked_for_reset` | `bool` | Pending reset |
| `gconf_is_marked_for_infra_reset` | `bool` | Pending infra reset |
| `gconf_ssh_token_identifier` | `string` | SSH token reference |
| `gconf_ai_agents` | `string` | JSON string of AI agent types |

**Sources:** [app/store/database/gitspace_config.go:35-63]()

---

### GitspaceInstance Table Schema

**Table:** `gitspaces`

| Column | Type | Description |
|--------|------|-------------|
| `gits_id` | `int64` | Primary key |
| `gits_gitspace_config_id` | `int64` | FK to `gitspace_configs` |
| `gits_uid` | `string` | Unique identifier |
| `gits_url` | `string` | Access URL (nullable) |
| `gits_ssh_command` | `string` | SSH command (nullable) |
| `gits_state` | `enum` | Instance state |
| `gits_user_uid` | `string` | Owner identifier |
| `gits_resource_usage` | `string` | Resource utilization string |
| `gits_last_used` | `int64` | Last access timestamp |
| `gits_total_time_used` | `int64` | Total active time in ms |
| `gits_active_time_started` | `int64` | When became active |
| `gits_active_time_ended` | `int64` | When stopped being active |
| `gits_last_heartbeat` | `int64` | Last health check |
| `gits_access_type` | `enum` | Access mechanism |
| `gits_access_key_ref` | `string` | Access key reference |
| `gits_machine_user` | `string` | SSH username |
| `gits_has_git_changes` | `bool` | Uncommitted changes flag |
| `gits_error_message` | `string` | Error details |
| `gits_space_id` | `int64` | FK to `spaces` |
| `gits_created` | `int64` | Creation timestamp |
| `gits_updated` | `int64` | Last update timestamp |

**Sources:** [app/store/database/gitspace_instance.go:38-62]()

---

### Query Pattern: Latest Instance Join

The system frequently needs the config with its latest instance. A window function query retrieves this efficiently in the `gitspaceConfigStore`. The `getLatestInstanceQuery` helper generates a subquery that ranks instances by creation date for each config.

```sql
SELECT config.*, instance.*
FROM gitspace_configs config
LEFT JOIN (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY gits_gitspace_config_id ORDER BY gits_created DESC) as rn 
    FROM gitspaces
) AS instance ON config.gconf_id = instance.gits_gitspace_config_id AND instance.rn = 1
```

This pattern is used by:
- `gitspaceConfigStore.Count()` - Count configs matching filters including instance state.
- `gitspace.Service.FindWithLatestInstance()` - Retrieves a config and attaches the most recent instance record.

**Sources:** [app/store/database/gitspace_config.go:125-130](), [app/services/gitspace/find.go:43-76]()

---

## Lifecycle Management

### Creation Flow

**Diagram: GitspaceConfig Creation with Resource Resolution**

```mermaid
graph TB
    subgraph "gitspace.Controller"
        A["Create()"]
    end
    
    subgraph "Resource Resolution"
        B["createOrFindInfraProviderResource()"]
        C["gitspacesettings.Service.ValidateGitspaceConfigCreate()"]
        D["gitspaceLimiter.Usage() Check"]
    end
    
    subgraph "Database Transaction"
        E["gitspace.Service.Create()"]
        F["Store.Create(gitspaceConfig)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Key Steps:**

1. **Identifier Generation** - User provides prefix, system appends a random suffix if not unique via `buildIdentifier`. ([app/api/controller/gitspace/create.go:108-111]())
2. **Resource Resolution** - Find or auto-create infrastructure resource via `createOrFindInfraProviderResource`. ([app/api/controller/gitspace/create.go:143-147]())
3. **Validation** - Check usage limits and validate config against settings. ([app/api/controller/gitspace/create.go:149-152](), [app/api/controller/gitspace/create.go:186-189]())
4. **Database Insert** - Create config record via `gitspace.Service` within a transaction. ([app/api/controller/gitspace/create.go:191-194]())

**Sources:** [app/api/controller/gitspace/create.go:71-202](), [app/services/gitspace/gitspace.go:156-158]()

---

### Active Time and Usage Tracking

Usage tracking is managed in `gitspaceInstanceStore` and updated during state transitions:

**Usage Calculation:**

The `FindTotalUsage` function calculates cumulative active time within a time range for billing or reporting. It uses `GREATEST` and `LEAST` (or `MAX`/`MIN` depending on the DB driver) to clip instance sessions to the requested window.

```sql
SELECT SUM(effective_end_time - effective_start_time) 
FROM (
    SELECT 
        GREATEST(gits_active_time_started, :fromTime) AS effective_start_time,
        LEAST(COALESCE(gits_active_time_ended, :toTime), :toTime) AS effective_end_time
    FROM gitspaces
    WHERE gits_active_time_started < :toTime AND (gits_active_time_ended IS NULL OR gits_active_time_ended > :fromTime)
)
```

**Sources:** [app/store/database/gitspace_instance.go:105-161]()

---

### Event-Driven Lifecycle Tracking

Gitspace operations emit granular events defined in `enum.GitspaceEventType`. These are used for auditing, logging, and driving the state machine via the orchestrator.

**Core Event Categories:**
- **Action Events:** `gitspace_action_start`, `gitspace_action_stop`, `gitspace_action_reset`.
- **Infrastructure Events:** `infra_provisioning_start`, `infra_stop_start`, `infra_cleanup_start`.
- **Agent Events:** `agent_connect_start`, `agent_gitspace_creation_start`, `agent_gitspace_state_report_running`.

**Sources:** [types/enum/gitspace_event_type.go:76-151](), [app/api/controller/gitspace/events.go:34-81]()

---

## Data Access Layer

### Store Implementations

The Gitspace subsystem relies on several specialized stores:

- **gitspaceConfigStore**: Manages the persistent definitions. Implements `store.GitspaceConfigStore`. ([app/store/database/gitspace_config.go:99]())
- **gitspaceInstanceStore**: Manages the runtime instance lifecycle. Implements `store.GitspaceInstanceStore`. ([app/store/database/gitspace_instance.go:36]())
- **infraProviderResourceStore**: Manages the compute resource definitions used by gitspaces. ([app/store/database/infra_provider_resource.go:77]())

**Sources:** [app/store/database/gitspace_config.go:99-121](), [app/store/database/gitspace_instance.go:36-103](), [app/store/database/infra_provider_resource.go:77-93]()

---

# Page: Gitspace UI and User Workflows

# Gitspace UI and User Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/restful-react.config.js](web/restful-react.config.js)
- [web/src/cde-gitness/assests/codeSandboxLogo.svg](web/src/cde-gitness/assests/codeSandboxLogo.svg)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.module.scss](web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.module.scss)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.module.scss.d.ts](web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.module.scss.d.ts)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx)
- [web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx](web/src/cde-gitness/components/CDEAnyGitImport/CDEUnknownSCM.tsx)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.module.scss.d.ts)
- [web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx](web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx)
- [web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss](web/src/cde-gitness/components/ContainerLogs/ContainerLogs.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts](web/src/cde-gitness/components/DetailsCard/DetailsCard.module.scss.d.ts)
- [web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx](web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx)
- [web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.module.scss](web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.module.scss)
- [web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.module.scss.d.ts](web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.module.scss.d.ts)
- [web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.tsx](web/src/cde-gitness/components/GitnessRepoImportForm/GitnessRepoImportForm.tsx)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.module.scss.d.ts)
- [web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx](web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx)
- [web/src/cde-gitness/components/GitspaceOwnerDropdown/GitspaceOwnerDropdown.tsx](web/src/cde-gitness/components/GitspaceOwnerDropdown/GitspaceOwnerDropdown.tsx)
- [web/src/cde-gitness/components/GitspaceSelect/GitspaceSelect.tsx](web/src/cde-gitness/components/GitspaceSelect/GitspaceSelect.tsx)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.module.scss.d.ts)
- [web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx](web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx)
- [web/src/cde-gitness/components/SortByDropdown/SortByDropdown.tsx](web/src/cde-gitness/components/SortByDropdown/SortByDropdown.tsx)
- [web/src/cde-gitness/components/StatusDropdown/StatusDropdown.tsx](web/src/cde-gitness/components/StatusDropdown/StatusDropdown.tsx)
- [web/src/cde-gitness/components/ThirdPartyRepoImportForm/ThirdPartyRepoImportForm.tsx](web/src/cde-gitness/components/ThirdPartyRepoImportForm/ThirdPartyRepoImportForm.tsx)
- [web/src/cde-gitness/constants/index.ts](web/src/cde-gitness/constants/index.ts)
- [web/src/cde-gitness/hooks/useLisitngApi.tsx](web/src/cde-gitness/hooks/useLisitngApi.tsx)
- [web/src/cde-gitness/hooks/usePaginationProps.tsx](web/src/cde-gitness/hooks/usePaginationProps.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx](web/src/cde-gitness/pages/GitspaceCreate/GitnessCreateGitspace.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.constants.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.constants.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.tsx](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.tsx)
- [web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts](web/src/cde-gitness/pages/GitspaceCreate/GitspaceCreate.utils.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.module.scss.d.ts)
- [web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx](web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.module.scss)
- [web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx](web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx)
- [web/src/cde-gitness/pages/GitspaceListing/GitspaceListing.tsx](web/src/cde-gitness/pages/GitspaceListing/GitspaceListing.tsx)
- [web/src/cde-gitness/pages/GitspaceListing/GitspacesListing.module.scss](web/src/cde-gitness/pages/GitspaceListing/GitspacesListing.module.scss)
- [web/src/cde-gitness/pages/GitspaceListing/GitspacesListing.module.scss.d.ts](web/src/cde-gitness/pages/GitspaceListing/GitspacesListing.module.scss.d.ts)
- [web/src/cde-gitness/services/index.tsx](web/src/cde-gitness/services/index.tsx)
- [web/src/cde-gitness/strings/strings.en.yaml](web/src/cde-gitness/strings/strings.en.yaml)
- [web/src/cde-gitness/utils/SelectRepository.utils.tsx](web/src/cde-gitness/utils/SelectRepository.utils.tsx)
- [web/src/cde-gitness/utils/nameGenerator.utils.ts](web/src/cde-gitness/utils/nameGenerator.utils.ts)
- [web/src/images/graduation-hat.svg](web/src/images/graduation-hat.svg)
- [web/src/services/cde/index.tsx](web/src/services/cde/index.tsx)
- [web/src/services/cde/swagger.yaml](web/src/services/cde/swagger.yaml)

</details>



This document describes the user interface components and workflows for managing Gitspaces (cloud development environments). It covers the listing, creation, editing, and detail views, along with the component architecture that enables these interactions.

For backend Gitspace architecture and orchestration, see [6.1](). For data model and state management, see [6.2]().

## Overview

The Gitspace UI enables users to:
- **List and filter** all Gitspaces with real-time status updates [[web/src/cde-gitness/pages/GitspaceListing/GitspaceListing.tsx:193-200]]().
- **Create new Gitspaces** by selecting repository, IDE, infrastructure provider, and machine resources [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:111-141]]().
- **View detailed information** about running Gitspaces including logs, events, and configuration [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:133-144]]().
- **Perform actions** on Gitspaces (start, stop, reset, delete, edit) [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:529-776]]().
- **Connect to Gitspaces** via browser IDE or SSH [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:42-50]]().

The UI is built with React and uses Formik for form management, with components located primarily in `web/src/cde-gitness/components/` and `web/src/cde-gitness/pages/`.

**Sources:** [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:1-975]](), [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:1-700]](), [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:1-406]]()

## Component Architecture

The Gitspace UI follows a hierarchical component structure with three main page-level components and numerous reusable sub-components.

### UI Architecture Diagram
```mermaid
graph TB
    subgraph "Page Components"
        ListPage["ListGitspaces<br/>GitspaceListing/ListGitspaces.tsx"]
        CreatePage["CDECreateGitspace<br/>GitspaceCreate/CDECreateGitspace.tsx"]
        DetailsPage["GitspaceDetails<br/>GitspaceDetails/GitspaceDetails.tsx"]
    end
    
    subgraph "Listing Components"
        TableRenderer["TableV2<br/>with custom renderers"]
        RenderActions["RenderActions<br/>Action menu & modals"]
        RenderGitspaceName["getRenderGitspaceName<br/>Name & ID display"]
        RenderRepository["RenderRepository<br/>Repo & branch info"]
        RenderStatus["RenderGitspaceStatus<br/>Status indicator"]
        RenderInfraProvider["RenderInfraProvider<br/>Provider & resources"]
    end
    
    subgraph "Creation Form Components"
        GitspaceSelect["GitspaceSelect<br/>Custom dropdown wrapper"]
        CDEAnyGitImport["CDEAnyGitImport<br/>Repository selection"]
        CDEIDESelect["CDEIDESelect<br/>IDE picker"]
        SelectInfraProvider["SelectInfraProvider<br/>Infrastructure chooser"]
        CDESSHSelect["CDESSHSelect<br/>SSH key selection"]
    end
    
    subgraph "Detail View Components"
        DetailsCard["DetailsCard<br/>Config summary"]
        Logger["Logger<br/>Log streaming"]
        ContainerLogs["ContainerLogs<br/>Container output"]
        ConnectWithSSHDialog["ConnectWithSSHDialog<br/>SSH instructions"]
    end
    
    ListPage --> TableRenderer
    TableRenderer --> RenderActions
    TableRenderer --> RenderGitspaceName
    TableRenderer --> RenderStatus
    
    CreatePage --> CDEAnyGitImport
    CreatePage --> CDEIDESelect
    CreatePage --> SelectInfraProvider
    
    DetailsPage --> DetailsCard
    DetailsPage --> Logger
    DetailsPage --> ContainerLogs
    DetailsPage --> ConnectWithSSHDialog
```

**Sources:** [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:17-64]](), [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:16-59]](), [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:17-69]]()

## Gitspace Listing Interface

The `ListGitspaces` component displays a table of Gitspaces with columns showing name, infrastructure, repository, status, and actions.

### Table Structure and Renderers

The listing uses `TableV2` with custom cell renderers. The table adapts its column layout based on whether it's running in standalone mode or in the CDE platform [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:785-800]]().

| Column | Renderer Function | Information Displayed |
|--------|------------------|----------------------|
| Gitspaces | `getRenderGitspaceName` | IDE icon, name, identifier, project path [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:126-143]]() |
| Infrastructure | `RenderInfraProvider` | Provider icon, config name, region & machine [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:285-300]]() |
| Repository | `RenderRepository` | SCM icon, repo name, branch, changes [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:241-260]]() |
| Status | `RenderGitspaceStatus` | Status indicator (color + text) [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:320-344]]() |
| Actions | `RenderActions` | Three-dot menu with action items [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:529-550]]() |

### Status Display and Color Coding

The status rendering uses `getStatusColor` and `getStatusText` to map `EnumGitspaceStateType` values to visual indicators [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104]]().

### Status Mapping Diagram
```mermaid
graph LR
    RUNNING["GitspaceStatus.RUNNING"] --> Green["Color.SUCCESS<br/>Online"]
    STOPPED["GitspaceStatus.STOPPED"] --> Grey["Color.GREY_200<br/>Offline"]
    ERROR["GitspaceStatus.ERROR"] --> Red["Color.ERROR<br/>Error"]
    STARTING["GitspaceStatus.STARTING"] --> Orange["Loading spinner<br/>Starting"]
    STOPPING["GitspaceStatus.STOPPING"] --> Warning["Color.WARNING<br/>Stopping"]
```

**Sources:** [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:67-104]](), [[web/src/cde-gitness/constants/index.ts:236-245]]()

## Gitspace Creation Workflow

The creation flow is implemented in `CDECreateGitspace` using Formik for state management [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:195-200]]().

### Data Flow: Creation to Backend
```mermaid
sequenceDiagram
    participant User
    participant Form["CDECreateGitspace (Formik)"]
    participant API["useCreateGitspace (REST)"]
    participant Srv["CDE Backend Service"]

    User->>Form: Select Repository (CDEAnyGitImport)
    User->>Form: Select IDE (CDEIDESelect)
    User->>Form: Select Infrastructure (SelectInfraProvider)
    Form->>API: mutate(OpenapiCreateGitspaceRequest)
    API->>Srv: POST /accounts/{acc}/gitspaces
    Srv-->>API: 201 Created (TypesGitspaceConfig)
    API-->>Form: Redirect to GitspaceDetails
```

**Sources:** [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:99-141]](), [[web/src/services/cde/index.tsx:122-140]]()

### Repository and Branch Selection
The `CDEAnyGitImport` component handles repository selection. For Cloud SCMs, it uses `useRepoLookupForGitspace` to validate URLs and fetch default branches [[web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx:187-210]](). For on-prem providers, it utilizes SCM connectors via `useGetPaginatedListOfReposByRefConnector` [[web/src/cde-gitness/components/CDEAnyGitImport/CDEAnyGitImport.tsx:76-86]]().

### IDE Selection
The `CDEIDESelect` component displays IDE options grouped by provider (Microsoft, JetBrains, AI Native) [[web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx:98-130]](). Available options are pre-filtered based on admin settings retrieved via `useFindGitspaceSettings` [[web/src/cde-gitness/pages/GitspaceCreate/CDECreateGitspace.tsx:153-157]]().

**Sources:** [[web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx:1-136]](), [[web/src/cde-gitness/constants/index.ts:126-222]]()

## Gitspace Detail View

The `GitspaceDetails` component provides a real-time view of a single Gitspace.

### Detail View Components
- **DetailsCard**: Displays a summary of the Gitspace configuration, including repository, branch, and infrastructure resources [[web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx:35-58]]().
- **Logger**: Handles log streaming for initialization and runtime logs [[web/src/cde-gitness/pages/GitspaceDetails/Logger/Logger.tsx:1-100]]().
- **Action Buttons**: Dynamically rendered based on state. For example, the "Open IDE" button is only active when state is `RUNNING` [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:415-425]]().

### Log Streaming and Polling
The detail view uses `usePolling` to refresh Gitspace state and events [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:188-200]](). Logs are refreshed when specific events (like `agent_gitspace_creation_start`) are detected [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:160-175]]().

**Sources:** [[web/src/cde-gitness/pages/GitspaceDetails/GitspaceDetails.tsx:112-200]](), [[web/src/cde-gitness/components/DetailsCard/DetailsCard.tsx:35-140]]()

## User Actions and State Transitions

Users interact with Gitspaces through the `useGitspaceActions` hook, which triggers state transitions in the backend.

| Action | Request | Valid States | Resulting Transitions |
|--------|---------|--------------|-----------------------|
| Start | `action: 'start'` | `STOPPED`, `ERROR` | `starting` -> `running` |
| Stop | `action: 'stop'` | `RUNNING` | `stopping` -> `stopped` |
| Reset | `action: 'reset'` | `RUNNING`, `STOPPED` | `resetting` -> `uninitialized` |

**Sources:** [[web/src/services/cde/index.tsx:162-164]](), [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:529-776]](), [[web/src/services/cde/index.tsx:80-91]]()

### Shared UI Patterns
- **CDECustomDropdown**: A base component for all Gitspace-related dropdowns (IDE, Region, Machine) [[web/src/cde-gitness/components/CDEIDESelect/CDEIDESelect.tsx:68-71]]().
- **ResourceDetails**: A compact component for showing CPU, Memory, and Disk specs [[web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx:9-31]]().
- **CopyButton**: Standardized component for copying Gitspace identifiers [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:172]]().

**Sources:** [[web/src/cde-gitness/components/ResourceDetails/ResourceDetails.tsx:1-31]](), [[web/src/cde-gitness/components/GitspaceListing/ListGitspaces.tsx:126-174]]()

---

# Page: Infrastructure Provisioning System

# Infrastructure Provisioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/infraprovider/create_resources.go](app/api/controller/infraprovider/create_resources.go)
- [app/gitspace/infrastructure/infra_post_exec.go](app/gitspace/infrastructure/infra_post_exec.go)
- [app/gitspace/infrastructure/trigger_infra_event.go](app/gitspace/infrastructure/trigger_infra_event.go)
- [app/services/infraprovider/create_config_and_resources.go](app/services/infraprovider/create_config_and_resources.go)
- [app/services/infraprovider/create_resource.go](app/services/infraprovider/create_resource.go)
- [app/services/infraprovider/upsert.go](app/services/infraprovider/upsert.go)
- [app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql](app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql)
- [app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql](app/store/database/migrate/postgres/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql)
- [app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql](app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.down.sql)
- [app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql](app/store/database/migrate/sqlite/0105_alter_table_infra_provisioned_add_column_gateway_host.up.sql)
- [infraprovider/docker_provider.go](infraprovider/docker_provider.go)
- [infraprovider/infra_provider.go](infraprovider/infra_provider.go)
- [infraprovider/wire.go](infraprovider/wire.go)
- [types/infrastructure.go](types/infrastructure.go)
- [web/src/cde-gitness/components/CDECustomDropdown/CDECustomDropdown.tsx](web/src/cde-gitness/components/CDECustomDropdown/CDECustomDropdown.tsx)
- [web/src/cde-gitness/components/CDESSHSelect/CDESSHSelect.tsx](web/src/cde-gitness/components/CDESSHSelect/CDESSHSelect.tsx)
- [web/src/cde-gitness/components/CustomInput/CustomInput.tsx](web/src/cde-gitness/components/CustomInput/CustomInput.tsx)
- [web/src/cde-gitness/components/MachineModal/AwsMachineModal.tsx](web/src/cde-gitness/components/MachineModal/AwsMachineModal.tsx)
- [web/src/cde-gitness/components/MachineModal/MachineModal.tsx](web/src/cde-gitness/components/MachineModal/MachineModal.tsx)
- [web/src/cde-gitness/components/RegionTable/RegionTable.module.scss](web/src/cde-gitness/components/RegionTable/RegionTable.module.scss)
- [web/src/cde-gitness/components/RegionTable/RegionTable.module.scss.d.ts](web/src/cde-gitness/components/RegionTable/RegionTable.module.scss.d.ts)
- [web/src/cde-gitness/components/RegionTable/RegionTable.tsx](web/src/cde-gitness/components/RegionTable/RegionTable.tsx)
- [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx](web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx)
- [web/src/cde-gitness/components/SelectInfraProviderType/SelectInfraProviderType.tsx](web/src/cde-gitness/components/SelectInfraProviderType/SelectInfraProviderType.tsx)
- [web/src/cde-gitness/components/SelectMachine/SelectMachine.tsx](web/src/cde-gitness/components/SelectMachine/SelectMachine.tsx)
- [web/src/cde-gitness/components/SelectRegion/SelectRegion.tsx](web/src/cde-gitness/components/SelectRegion/SelectRegion.tsx)
- [web/src/cde-gitness/pages/GitspaceInfra/MachineLocationContent/MachineLocationContent.tsx](web/src/cde-gitness/pages/GitspaceInfra/MachineLocationContent/MachineLocationContent.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/AwsInfraDetails.tsx](web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/AwsInfraDetails.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/BasicDetails.tsx](web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/BasicDetails.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/ConfigureLocations.tsx](web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/ConfigureLocations.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/NewRegionModal.tsx](web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/NewRegionModal.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/BasicDetails.tsx](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/BasicDetails.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/ConfigureLocations.tsx](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/ConfigureLocations.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/GcpInfraDetails.tsx](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/GcpInfraDetails.tsx)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/InfraDetails.module.scss](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/InfraDetails.module.scss)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/InfraDetails.module.scss.d.ts](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/InfraDetails.module.scss.d.ts)
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/NewRegionModal.tsx](web/src/cde-gitness/pages/InfraConfigure/InfraDetails/NewRegionModal.tsx)
- [web/src/cde-gitness/utils/InfraValidations.utils.ts](web/src/cde-gitness/utils/InfraValidations.utils.ts)

</details>



This document explains the infrastructure provisioning and container orchestration system within Harness Gitspaces. The system is responsible for creating, configuring, and managing containerized development environments, including infrastructure provider management, resource selection, and the complete provisioning workflow.

## Overview

The Infrastructure Provisioning system provides the foundation for Gitspaces through two primary layers: infrastructure provisioning and container orchestration. While the orchestration layer manages the container lifecycle, the infrastructure layer handles the underlying compute resources (VMs, Docker Engines) and storage.

### Infrastructure Architecture and Code Entities

```mermaid
graph TD
    subgraph "Infrastructure Layer (Logic)"
        InfraProvisioner["InfraProvisioner (app/gitspace/infrastructure/trigger_infra_event.go)"]
        ProviderFactory["infraprovider.Factory"]
        InfraProvider["InfraProvider Interface (infraprovider/infra_provider.go)"]
    end
    
    subgraph "Provider Implementations"
        DockerProvider["DockerProvider (infraprovider/docker_provider.go)"]
        HarnessGCP["HarnessGCPProvider"]
        HybridVM["HybridVMProvider"]
    end
    
    subgraph "Data Model (types/infrastructure.go)"
        InfraConfig["InfraProviderConfig"]
        InfraResource["InfraProviderResource"]
        Infrastructure["Infrastructure (Runtime State)"]
        InfraProvisioned["InfraProvisioned (Audit/State Store)"]
    end
    
    subgraph "Frontend Components"
        SelectInfra["SelectInfraProvider.tsx"]
        MachineLoc["MachineLocationContent.tsx"]
        AwsInfra["AwsInfraDetails.tsx"]
        SelectInfraType["SelectInfraProviderType.tsx"]
    end

    SelectInfra --> SelectInfraType
    SelectInfra --> InfraResource
    InfraProvisioner --> ProviderFactory
    ProviderFactory --> InfraProvider
    InfraProvider <|-- DockerProvider
    InfraProvisioner --> InfraProvisioned
    Infrastructure --> InfraProvider
```

Sources:
- [infraprovider/infra_provider.go:24-99]()
- [app/gitspace/infrastructure/trigger_infra_event.go:42-67]()
- [types/infrastructure.go:57-105]()
- [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx:30-117]()
- [web/src/cde-gitness/components/SelectInfraProviderType/SelectInfraProviderType.tsx:21-118]()

## Infrastructure Provisioning Workflow

The `InfraProvisioner` service coordinates interactions with infrastructure providers. It translates high-level events (Provision, Stop, Cleanup, Deprovision) into provider-specific actions.

### Provisioning Flow

The system distinguishes between two types of provisioning defined in `enum.InfraProvisioningType`:
1.  **New**: Provisions fresh resources (e.g., spinning up a new VM in AWS/GCP).
2.  **Existing**: Reuses existing infrastructure (e.g., creating a volume on a running Docker engine).

```mermaid
sequenceDiagram
    participant GS as GitspaceService
    participant IP as InfraProvisioner
    participant ST as InfraProvisionedStore
    participant PR as InfraProvider (e.g. Docker)
    
    GS->>IP: TriggerInfraEvent(InfraEventProvision)
    IP->>PR: ProvisioningType()
    
    alt ProvisioningType == New
        IP->>ST: FindLatestByGitspaceInstanceID()
        IP->>PR: Provision(new_params)
    else ProvisioningType == Existing
        IP->>IP: getAllParamsFromDB()
        IP->>PR: Provision(existing_params)
    end
    
    PR-->>IP: Success (Infrastructure Details)
    IP->>ST: Create/Update InfraProvisioned
```

Sources:
- [app/gitspace/infrastructure/trigger_infra_event.go:87-168]()
- [infraprovider/infra_provider.go:88-89]()
- [app/gitspace/infrastructure/trigger_infra_event.go:125-143]()

## Infrastructure Providers

Infrastructure providers implement the `InfraProvider` interface, abstracting the complexities of different cloud or local environments.

### Key Data Structures

*   **InfraProviderConfig**: Defines the global configuration for a provider, such as credentials and project settings. [app/api/controller/infraprovider/create_resources.go:52-55]()
*   **InfraProviderResource**: Represents a specific pool of resources within a config (e.g., a specific VPC, subnet, or machine type). It includes metadata for CPU, Memory, and Disk. [types/infrastructure.go:19-31]() [app/api/controller/infraprovider/create_resources.go:114-132]()
*   **Infrastructure**: The runtime object containing access details like `AgentHost`, `AgentPort`, `Storage` identifiers, and `GitspacePortMappings`. [types/infrastructure.go:57-105]()

### Docker Provider Implementation

The `DockerProvider` reuses the Docker engine running on the host machine. Instead of creating VMs, it manages Docker volumes for persistence.

*   **Provision**: Assumes a docker engine is already running. It creates a docker volume using the gitspace config identifier and emits a `InfraEventProvision` event. [infraprovider/docker_provider.go:53-118]()
*   **Find**: Fetches the infrastructure state, including storage volume names, without side effects. [infraprovider/docker_provider.go:121-155]()
*   **Deprovision**: Deletes the volume only if `canDeleteUserData` is true. [infraprovider/docker_provider.go:205-232]()

Sources:
- [infraprovider/docker_provider.go:31-49]()
- [infraprovider/docker_provider.go:53-118]()
- [infraprovider/docker_provider.go:205-232]()

## Infrastructure Selection UI

The frontend provides components for users to select where their Gitspace will be provisioned.

### SelectInfraProvider Component

The `SelectInfraProvider` component handles the cascading selection of Provider -> Region -> Machine.

1.  **Provider Selection**: Fetches available providers via `useInfraListingApi` and uses `SelectInfraProviderType` for the dropdown. [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx:36-40]() [web/src/cde-gitness/components/SelectInfraProviderType/SelectInfraProviderType.tsx:41-115]()
2.  **Resource Filtering**: Groups `InfraProviderResource` by region using `SelectRegion`. [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx:91-93]() [web/src/cde-gitness/components/SelectRegion/SelectRegion.tsx:1-20]()
3.  **Machine Selection**: Filters resources based on the selected region using `SelectMachine`. [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx:95-100]() [web/src/cde-gitness/components/SelectMachine/SelectMachine.tsx:1-20]()

### Infrastructure Configuration (AWS/GCP)

For Hybrid VM providers (AWS/GCP), the UI includes detailed configuration forms:
*   **BasicDetails**: Configures instance names, machine types, gateway images, and delegate selectors. [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/BasicDetails.tsx:17-129]()
*   **AwsInfraDetails**: Manages AWS-specific metadata like AMI IDs, VPC CIDR blocks, and availability zones. It handles both creation and updates via `useCreateInfraProvider` and `useUpdateInfraProvider`. [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/AwsInfraDetails.tsx:37-184]()
*   **MachineLocationContent**: Displays a table of provisioned machines with columns for Image, Machine Type, Disk, and actions to delete resources. [web/src/cde-gitness/pages/GitspaceInfra/MachineLocationContent/MachineLocationContent.tsx:45-168]()

Sources:
- [web/src/cde-gitness/components/SelectInfraProvider/SelectInfraProvider.tsx:30-117]()
- [web/src/cde-gitness/pages/InfraConfigure/InfraDetails/BasicDetails.tsx:42-127]()
- [web/src/cde-gitness/pages/InfraConfigure/AWS/InfraDetails/AwsInfraDetails.tsx:129-184]()
- [web/src/cde-gitness/pages/GitspaceInfra/MachineLocationContent/MachineLocationContent.tsx:169-200]()

## Infrastructure Events and State

Infrastructure operations are event-driven. The `InfraProvisioner` emits events that are handled asynchronously to update the system state.

### Event Types (`enum.InfraEvent`)
*   `InfraEventProvision`: Triggered when starting or creating a Gitspace. [app/gitspace/infrastructure/trigger_infra_event.go:111]()
*   `InfraEventStop`: Triggered to pause the infrastructure. [app/gitspace/infrastructure/trigger_infra_event.go:162]()
*   `InfraEventCleanup`: Cleans up instance-specific ephemeral resources. [app/gitspace/infrastructure/trigger_infra_event.go:159]()
*   `InfraEventDeprovision`: Triggered upon Gitspace deletion. [app/gitspace/infrastructure/trigger_infra_event.go:145]()

### State Tracking
The `InfraProvisionedStore` tracks the result of these events. During provisioning, the system checks for existing pending states to prevent concurrent provisioning of the same instance. [app/gitspace/infrastructure/trigger_infra_event.go:181-194]()

Sources:
- [app/gitspace/infrastructure/trigger_infra_event.go:110-167]()
- [infraprovider/docker_provider.go:107-115]()
- [app/gitspace/infrastructure/trigger_infra_event.go:181-194]()

## Resource and Template Management

The `infraprovider.Service` handles the creation and validation of infrastructure resources and templates.

*   **CreateResources**: Performs a transaction to upsert resources, validating parameters and updating metadata based on the provider type. [app/services/infraprovider/create_resource.go:28-46]()
*   **ValidateParams**: Ensures that resource parameters (like CPU, Memory, Region) conform to the provider's requirements before persistence. [app/services/infraprovider/create_resource.go:131-156]()
*   **Templates**: Allows defining reusable infrastructure templates (`InfraProviderTemplate`) associated with a specific provider configuration. [app/api/controller/infraprovider/create_resources.go:29-73]()

Sources:
- [app/services/infraprovider/create_resource.go:48-112]()
- [app/services/infraprovider/create_resource.go:131-156]()
- [app/api/controller/infraprovider/create_resources.go:29-73]()

---

# Page: IDE Integration and Setup

# IDE Integration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/lookup_repo.go](app/api/controller/gitspace/lookup_repo.go)
- [app/gitspace/infrastructure/find.go](app/gitspace/infrastructure/find.go)
- [app/gitspace/orchestrator/container/container_orchestrator.go](app/gitspace/orchestrator/container/container_orchestrator.go)
- [app/gitspace/orchestrator/container/devcontainer_config_utils.go](app/gitspace/orchestrator/container/devcontainer_config_utils.go)
- [app/gitspace/orchestrator/container/devcontainer_container_utils.go](app/gitspace/orchestrator/container/devcontainer_container_utils.go)
- [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go](app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go)
- [app/gitspace/orchestrator/container/runarg_utils.go](app/gitspace/orchestrator/container/runarg_utils.go)
- [app/gitspace/orchestrator/container/types.go](app/gitspace/orchestrator/container/types.go)
- [app/gitspace/orchestrator/container/util.go](app/gitspace/orchestrator/container/util.go)
- [app/gitspace/orchestrator/devcontainer/exec.go](app/gitspace/orchestrator/devcontainer/exec.go)
- [app/gitspace/orchestrator/ide/cursor.go](app/gitspace/orchestrator/ide/cursor.go)
- [app/gitspace/orchestrator/ide/factory.go](app/gitspace/orchestrator/ide/factory.go)
- [app/gitspace/orchestrator/ide/ide.go](app/gitspace/orchestrator/ide/ide.go)
- [app/gitspace/orchestrator/ide/jetbrains.go](app/gitspace/orchestrator/ide/jetbrains.go)
- [app/gitspace/orchestrator/ide/vscode.go](app/gitspace/orchestrator/ide/vscode.go)
- [app/gitspace/orchestrator/ide/vscodeweb.go](app/gitspace/orchestrator/ide/vscodeweb.go)
- [app/gitspace/orchestrator/ide/windsurf.go](app/gitspace/orchestrator/ide/windsurf.go)
- [app/gitspace/orchestrator/ide/wire.go](app/gitspace/orchestrator/ide/wire.go)
- [app/gitspace/orchestrator/orchestrator_resume.go](app/gitspace/orchestrator/orchestrator_resume.go)
- [app/gitspace/orchestrator/orchestrator_trigger.go](app/gitspace/orchestrator/orchestrator_trigger.go)
- [app/gitspace/orchestrator/runarg/runArgs.yaml](app/gitspace/orchestrator/runarg/runArgs.yaml)
- [app/gitspace/orchestrator/runarg/static_provider.go](app/gitspace/orchestrator/runarg/static_provider.go)
- [app/gitspace/orchestrator/runarg/wire.go](app/gitspace/orchestrator/runarg/wire.go)
- [app/gitspace/orchestrator/utils/build_with_features.go](app/gitspace/orchestrator/utils/build_with_features.go)
- [app/gitspace/orchestrator/utils/download_features.go](app/gitspace/orchestrator/utils/download_features.go)
- [app/gitspace/orchestrator/utils/environment.go](app/gitspace/orchestrator/utils/environment.go)
- [app/gitspace/orchestrator/utils/image.go](app/gitspace/orchestrator/utils/image.go)
- [app/gitspace/orchestrator/utils/resolve_features.go](app/gitspace/orchestrator/utils/resolve_features.go)
- [app/gitspace/orchestrator/utils/sort_features.go](app/gitspace/orchestrator/utils/sort_features.go)
- [app/gitspace/orchestrator/utils/tools.go](app/gitspace/orchestrator/utils/tools.go)
- [app/gitspace/orchestrator/wire.go](app/gitspace/orchestrator/wire.go)
- [app/gitspace/platformconnector/gitnessplatformconnector.go](app/gitspace/platformconnector/gitnessplatformconnector.go)
- [app/gitspace/platformconnector/platformconnector.go](app/gitspace/platformconnector/platformconnector.go)
- [app/gitspace/scm/gitness_scm.go](app/gitspace/scm/gitness_scm.go)
- [app/gitspace/scm/public_scm.go](app/gitspace/scm/public_scm.go)
- [app/gitspace/scm/scm.go](app/gitspace/scm/scm.go)
- [app/gitspace/scm/scm_auth_file_provider.go](app/gitspace/scm/scm_auth_file_provider.go)
- [app/gitspace/scm/scm_factory.go](app/gitspace/scm/scm_factory.go)
- [app/gitspace/scm/scm_listing_provider.go](app/gitspace/scm/scm_listing_provider.go)
- [app/gitspace/scm/types.go](app/gitspace/scm/types.go)
- [app/gitspace/scm/wire.go](app/gitspace/scm/wire.go)
- [app/gitspace/types/types.go](app/gitspace/types/types.go)
- [app/services/gitspacesettings/service.go](app/services/gitspacesettings/service.go)
- [app/services/gitspacesettings/wire.go](app/services/gitspacesettings/wire.go)
- [app/store/database/infra_provider_template.go](app/store/database/infra_provider_template.go)
- [app/store/database/infra_provisioned.go](app/store/database/infra_provisioned.go)
- [app/store/database/migrate/postgres/0062_create_cde_delegate_provision_tables.down.sql](app/store/database/migrate/postgres/0062_create_cde_delegate_provision_tables.down.sql)
- [app/store/database/migrate/postgres/0062_create_cde_delegate_provision_tables.up.sql](app/store/database/migrate/postgres/0062_create_cde_delegate_provision_tables.up.sql)
- [app/store/database/migrate/sqlite/0062_create_cde_delegate_provision_tables.down.sql](app/store/database/migrate/sqlite/0062_create_cde_delegate_provision_tables.down.sql)
- [app/store/database/migrate/sqlite/0062_create_cde_delegate_provision_tables.up.sql](app/store/database/migrate/sqlite/0062_create_cde_delegate_provision_tables.up.sql)
- [types/devcontainer_config.go](types/devcontainer_config.go)
- [types/devcontainer_feature_config.go](types/devcontainer_feature_config.go)
- [types/enum/feature_option_value_type.go](types/enum/feature_option_value_type.go)
- [types/enum/feature_source_type.go](types/enum/feature_source_type.go)
- [types/enum/gitspace_code_repo_type.go](types/enum/gitspace_code_repo_type.go)
- [types/enum/ide.go](types/enum/ide.go)
- [types/enum/infra_provider_type.go](types/enum/infra_provider_type.go)
- [types/gitspace_run_arg.go](types/gitspace_run_arg.go)
- [types/infra_provisioned.go](types/infra_provisioned.go)
- [types/mask_secret.go](types/mask_secret.go)
- [types/platform_connector.go](types/platform_connector.go)
- [types/resolved_feature.go](types/resolved_feature.go)

</details>



## Purpose and Scope

This document describes the IDE integration system within Gitness Gitspaces, which enables developers to connect to their cloud development environments using their preferred integrated development environment (IDE). The system provides a factory-based architecture that supports multiple IDE types, including desktop IDEs (VSCode, JetBrains suite), web-based IDEs (VSCode Web), and AI-native IDEs (Cursor, Windsurf).

This document covers:
- The IDE factory pattern and service provider architecture.
- Configuration of IDE-specific parameters (ports, plugins, installation paths).
- SSH server setup and authentication for IDE connections.
- IDE installation and initialization within Gitspace containers.
- The SCM factory for managing code repository access.

For information about the overall Gitspace orchestration flow, see [Gitspace Architecture and Orchestration](#6.1). For infrastructure provisioning that hosts the IDE environments, see [Infrastructure Provisioning System](#6.4).

---

## IDE Factory Architecture

### IDE Interface and Service Contract

All IDE implementations satisfy the `IDE` interface defined in `app/gitspace/orchestrator/ide/ide.go`. This interface ensures that the container orchestrator can set up and run any supported IDE without knowing its specific implementation details.

```mermaid
classDiagram
    class IDE {
        <<interface>>
        +Setup(ctx, exec, args, logger) error
        +Run(ctx, exec, args, logger) error
        +Port() *types.GitspacePort
        +Type() enum.IDEType
        +GenerateURL(repoPath, host, port, user) string
        +GeneratePluginURL(projectName, instanceUID) string
    }
    
    class VSCode {
        -config *VSCodeConfig
        +Setup()
        +Run()
        +Port()
    }
    
    class VSCodeWeb {
        -config *VSCodeWebConfig
        +Setup()
        +Run()
        +Port()
    }

    IDE <|.. VSCode : implements
    IDE <|.. VSCodeWeb : implements
```

**Key Methods:**
- `Setup()`: Responsible for installation, copying settings, and configurations inside the container [app/gitspace/orchestrator/ide/ide.go:38-43]().
- `Run()`: Starts the IDE and supporting services (e.g., SSH server or HTTP server) [app/gitspace/orchestrator/ide/ide.go:46-51]().
- `Port()`: Returns the port and protocol (SSH or HTTP) used by the IDE [app/gitspace/orchestrator/ide/ide.go:54-54]().

**Sources:** [app/gitspace/orchestrator/ide/ide.go:35-64](), [app/gitspace/orchestrator/ide/vscode.go:34-34](), [app/gitspace/orchestrator/ide/vscodeweb.go:38-38]()

### IDE Factory and Orchestrator Integration

The `Orchestrator` uses the `ide.Factory` to retrieve the correct IDE service based on the `GitspaceConfig`.

```mermaid
graph TD
    subgraph "Orchestrator Flow - orchestrator_resume.go"
        Resume["ResumeStartGitspace()"]
        GetIDE["ideFactory.GetIDE(gitspaceConfig.IDE)"]
        Create["containerOrchestrator.CreateAndStartGitspace()"]
    end

    subgraph "IDE Implementations"
        VSCodeSvc["VSCode Service"]
        VSCodeWebSvc["VSCodeWeb Service"]
        JetBrainsSvc["JetBrains Service"]
    end

    Resume --> GetIDE
    GetIDE --> VSCodeSvc
    GetIDE --> VSCodeWebSvc
    GetIDE --> JetBrainsSvc
    GetIDE --> Create
    Create -->|Calls| Setup["IDE.Setup()"]
    Create -->|Calls| Run["IDE.Run()"]
```

**Sources:** [app/gitspace/orchestrator/orchestrator_resume.go:52-55](), [app/gitspace/orchestrator/orchestrator_resume.go:138-139](), [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:108-115]()

---

## SSH Server and Environment Setup

Most desktop IDEs (VSCode, Cursor, Windsurf, JetBrains) connect to Gitspaces via SSH. Gitness provides common utility functions to manage this lifecycle inside the container.

### Common Setup Functions
- `setupSSHServer`: Installs `openssh-server` and configures the `harness` user's `authorized_keys` using a template script [app/gitspace/orchestrator/ide/ide.go:73-96]().
- `runSSHServer`: Executes the SSH daemon on a specific port defined in the IDE configuration [app/gitspace/orchestrator/ide/ide.go:100-121]().

### IDE Specifics

| IDE Type | Protocol | Port | Setup Action |
|----------|----------|------|--------------|
| **VSCode** | SSH | Configurable | Installs SSH server and VSCode extensions via `setup_vscode_extensions.sh` [app/gitspace/orchestrator/ide/vscode.go:56-78](). |
| **VSCode Web** | HTTP | Configurable | Downloads `code-server`, copies media files, and runs via `run_vscode_web.sh` [app/gitspace/orchestrator/ide/vscodeweb.go:68-98](). |
| **JetBrains** | SSH | Configurable | Installs SSH server and configures the environment for Gateway connections [app/gitspace/orchestrator/ide/jetbrains.go:52-64](). |
| **Cursor / Windsurf** | SSH | Configurable | Similar to VSCode, these utilize SSH for remote development [app/gitspace/orchestrator/ide/cursor.go:52-64](), [app/gitspace/orchestrator/ide/windsurf.go:52-64](). |

**Sources:** [app/gitspace/orchestrator/ide/vscode.go:130-135](), [app/gitspace/orchestrator/ide/vscodeweb.go:181-186](), [app/gitspace/orchestrator/ide/jetbrains.go:94-99]()

---

## SCM Factory and Repository Access

The `SCM` system handles the resolution of repository details, credentials, and `devcontainer.json` configurations.

### SCM Architecture

The `SCM` struct uses a `Factory` to get specific providers (Gitness, GitHub, GitLab, etc.) for repository operations.

```mermaid
graph LR
    subgraph "SCM Service - scm.go"
        SCMObj["SCM Struct"]
        GetDetails["GetSCMRepoDetails()"]
    end

    subgraph "Providers"
        GitnessSCM["GitnessSCM"]
        PublicSCM["PublicSCM"]
    end

    SCMObj -->|Factory.Get| GitnessSCM
    SCMObj -->|Factory.Get| PublicSCM
    GetDetails -->|Calls| Resolve["ResolveCredentials()"]
    GetDetails -->|Calls| GetConfig["getDevcontainerConfig()"]
```

**Key Responsibilities:**
- **Credential Resolution**: `ResolveCredentials` generates JWT tokens for Gitness repositories or retrieves stored tokens for external providers [app/gitspace/scm/gitness_scm.go:153-212]().
- **Config Detection**: `getDevcontainerConfig` reads and parses `.devcontainer/devcontainer.json` from the source repository to determine IDE customizations and image requirements [app/gitspace/scm/scm.go:179-202]().
- **Authenticated URLs**: `BuildAuthenticatedCloneURL` injects access tokens into the Git clone URL based on the provider type (e.g., `x-oauth-basic` for GitHub) [app/gitspace/scm/scm.go:204-212]().

**Sources:** [app/gitspace/scm/scm.go:41-47](), [app/gitspace/scm/scm.go:84-111](), [app/gitspace/scm/gitness_scm.go:153-212]()

---

## IDE Customization Flow

Gitspaces support IDE-specific customizations (like extensions or settings) defined in the repository's `devcontainer.json`.

1. **Extraction**: During orchestration, the `SCM` service fetches the `devcontainer.json` [app/gitspace/orchestrator/orchestrator_trigger.go:105-115]().
2. **Mapping**: Customizations are passed as `IDEArg` maps to the IDE `Setup` method [app/gitspace/orchestrator/ide/vscode.go:141-164]().
3. **Execution**: 
   - For **VSCode**, the `setup_vscode_extensions.sh` script is generated with the list of extensions and executed in the container [app/gitspace/orchestrator/ide/vscode.go:93-104]().
   - For **VSCode Web**, the `install_vscode_web.sh` script incorporates these extensions during the setup phase [app/gitspace/orchestrator/ide/vscodeweb.go:81-92]().

**Sources:** [app/gitspace/orchestrator/ide/vscode.go:80-110](), [app/gitspace/orchestrator/ide/vscodeweb.go:68-98](), [app/gitspace/types/types.go:23-32]()

---

## Summary of Data Flow

The following diagram illustrates how the IDE setup is triggered and finalized:

```mermaid
sequenceDiagram
    participant Orch as Orchestrator
    participant SCM as SCM Service
    participant IDE as IDE Service
    participant Cont as Container Orchestrator

    Orch->>SCM: GetSCMRepoDetails()
    SCM-->>Orch: ResolvedDetails (Credentials + Devcontainer)
    Orch->>IDE: Setup(exec, args)
    IDE->>Cont: ExecuteCommand (Install SSH/Extensions)
    Orch->>IDE: Run(exec, args)
    IDE->>Cont: ExecuteCommand (Start SSH/Web Server)
    Cont-->>Orch: Container Ports & Status
    Orch-->>Orch: Emit GitspaceOperationsEvent (Start)
```

**Sources:** [app/gitspace/orchestrator/orchestrator_resume.go:78-83](), [app/gitspace/orchestrator/container/embedded_docker_container_orchestrator.go:189-198](), [app/gitspace/orchestrator/ide/ide.go:35-64]()

---

# Page: Event-Driven Gitspace Operations

# Event-Driven Gitspace Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/events.go](app/api/controller/gitspace/events.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/api/handler/space/list_gitspaces.go](app/api/handler/space/list_gitspaces.go)
- [app/api/openapi/gitspace.go](app/api/openapi/gitspace.go)
- [app/api/request/gitspace.go](app/api/request/gitspace.go)
- [app/events/gitspace/events.go](app/events/gitspace/events.go)
- [app/services/gitspace/action_cleanup.go](app/services/gitspace/action_cleanup.go)
- [app/services/gitspace/action_delete.go](app/services/gitspace/action_delete.go)
- [app/services/gitspace/action_reset.go](app/services/gitspace/action_reset.go)
- [app/services/gitspace/actions.go](app/services/gitspace/actions.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceevent/handler.go](app/services/gitspaceevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/gitspaceoperationsevent/handler.go](app/services/gitspaceoperationsevent/handler.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_event.go](app/store/database/gitspace_event.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [types/enum/common.go](types/enum/common.go)
- [types/enum/gitspace.go](types/enum/gitspace.go)
- [types/enum/gitspace_event_type.go](types/enum/gitspace_event_type.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/gitspace.go](types/gitspace.go)
- [types/gitspace_event.go](types/gitspace_event.go)
- [types/image_data.go](types/image_data.go)
- [types/infra_provider.go](types/infra_provider.go)

</details>



This document explains the asynchronous, event-driven architecture used for Gitspace lifecycle operations. Long-running infrastructure operations (provisioning containers, installing IDEs, cloning repositories) are handled asynchronously through an event system that decouples API responses from infrastructure execution. This design prevents request timeouts and enables resilient retry mechanisms.

For information about the Gitspace data model and state machine, see [Gitspace Data Model and State Management](#6.2). For details on the orchestrator and infrastructure provisioning, see [Infrastructure Provisioning System](#6.4).

## Event System Overview

Gitspace operations are divided into two phases:

1.  **Synchronous Phase**: API controllers (e.g., `gitspace.Controller`) validate inputs, update database records, and emit events using the `gitspace.Service`.
2.  **Asynchronous Phase**: Event handlers process infrastructure operations and update instance state.

The system uses three primary event types for infrastructure and lifecycle management:

| Event Type | Purpose | Handler Location |
| :--- | :--- | :--- |
| `GitspaceInfraEvent` | Infrastructure operations (provision, stop, deprovision, cleanup) | [app/services/gitspaceinfraevent/handler.go:31-141]() |
| `GitspaceOperationsEvent` | Higher-level container operations (start, stop, delete) | [app/services/gitspaceoperationsevent/handler.go:32-144]() |
| `GitspaceDeleteEvent` | Gitspace configuration deletion with cleanup | [app/services/gitspacedeleteevent/handler.go:27-48]() |

**Sources**: [app/api/controller/gitspace/controller.go:30-43](), [app/services/gitspaceinfraevent/handler.go:31-141](), [app/services/gitspaceoperationsevent/handler.go:32-144](), [app/services/gitspacedeleteevent/handler.go:27-48]()

## Infrastructure and Operation Event Types

Events represent discrete phases of container lifecycle management. Each event type triggers specific orchestrator operations.

### Gitspace Event Enums

The system defines a comprehensive list of event types in `enum.GitspaceEventType` to track every step from fetching devcontainer configs to agent-reported states.

**Code-to-System Mapping: Event Lifecycle**

```mermaid
graph TB
    subgraph "Infrastructure & Operation Events [enum.GitspaceEventType]"
        Provision["GitspaceEventTypeInfraProvisioningStart<br/>(infra_provisioning_start)"]
        Stop["GitspaceEventTypeInfraStopStart<br/>(infra_stop_start)"]
        Deprovision["GitspaceEventTypeInfraDeprovisioningStart<br/>(infra_deprovisioning_start)"]
        OpStart["GitspaceEventTypeAgentGitspaceCreationStart<br/>(agent_gitspace_creation_start)"]
    end
    
    subgraph "State Transitions [enum.GitspaceInstanceStateType]"
        Starting["GitspaceInstanceStateStarting"]
        Running["GitspaceInstanceStateRunning"]
        Stopping["GitspaceInstanceStateStopping"]
        Stopped["GitspaceInstanceStateStopped"]
        Error["GitspaceInstanceStateError"]
    end
    
    Provision -->|Triggers| Starting
    OpStart -->|Success| Running
    OpStart -->|Failure| Error
    Stop -->|Success| Stopped
    Stop -->|Failure| Error
```

**Sources**: [types/enum/gitspace_event_type.go:76-152](), [app/services/gitspaceinfraevent/handler.go:80-134](), [app/services/gitspaceoperationsevent/handler.go:73-134](), [types/gitspace.go:129-158]()

### Event Payload Structure

Events carry detailed metadata about the operation and current infrastructure state. The `GitspaceOperationsEventPayload` includes a `Response` field used to pass orchestrator results back to handlers.

| Field | Description |
| :--- | :--- |
| `Type` | Event type enum (e.g., `infra_provisioning_start`) |
| `Infra.GitspaceConfigIdentifier` | Config identifier for lookup |
| `Infra.GitspaceInstanceIdentifier` | Specific instance being operated on |
| `Response` | Castable response object (e.g., `*response.StartResponse`) |

**Sources**: [app/services/gitspaceinfraevent/handler.go:31-67](), [app/services/gitspaceoperationsevent/handler.go:79-117]()

## Infrastructure Event Handling Flow

The infrastructure event handler processes async operations by resuming orchestrator workflows. Each event type corresponds to a specific orchestrator resume method.

**Natural Language to Code Entity Mapping: Resume Flow**

```mermaid
sequenceDiagram
    participant API as "gitspace.Controller (Action)"
    participant Service as "gitspace.Service"
    participant EventBus as "events.Reporter"
    participant Handler as "gitspaceinfraevent.Service"
    participant Orch as "orchestrator.Orchestrator"
    
    Note over API: User triggers START action
    API->>Service: StartGitspaceAction
    Service->>Orch: TriggerStartGitspace
    Service->>EventBus: EmitGitspaceEvent (GitspaceEventTypeGitspaceActionStart)
    
    Note over Orch: Async Infra Work...
    Orch->>EventBus: EmitInfraEvent (InfraEventProvision)
    
    EventBus->>Handler: handleGitspaceInfraResumeEvent
    Handler->>Orch: ResumeStartGitspace
    Orch-->>Handler: Updated types.GitspaceInstance
    Handler->>Service: UpdateInstance (State=GitspaceInstanceStateStarting)
```

**Sources**: [app/api/controller/gitspace/action.go:80-91](), [app/services/gitspace/actions.go:60-116](), [app/services/gitspaceinfraevent/handler.go:31-141]()

### Resume Operations

The handler uses "resume" methods on the orchestrator to continue operations from where the async infrastructure work completed.

*   **Provision Resume**: Calls `orchestrator.ResumeStartGitspace`. If it fails, it emits `GitspaceEventTypeGitspaceActionStartFailed` and sets the state to `enum.GitspaceInstanceStateError` ([app/services/gitspaceinfraevent/handler.go:85-91]()).
*   **Stop Resume**: Calls `orchestrator.ResumeStopGitspace`. On failure, emits `GitspaceEventTypeGitspaceActionStopFailed` ([app/services/gitspaceinfraevent/handler.go:96-102]()).
*   **Deprovision Resume**: Calls `orchestrator.ResumeDeleteGitspace`. If the config is marked for deletion (`IsMarkedForDeletion`), it sets `IsDeleted = true` and updates the config ([app/services/gitspaceinfraevent/handler.go:107-117]()).

**Sources**: [app/services/gitspaceinfraevent/handler.go:80-134]()

## Operations Event Handling

The `GitspaceOperationsEvent` handler manages the final stages of container lifecycle events (Start, Stop, Delete) reported by the agent or orchestrator.

1.  **Start Operation**: Casts the payload response to `*response.StartResponse` and calls `orchestrator.FinishResumeStartGitspace` ([app/services/gitspaceoperationsevent/handler.go:74-96]()).
2.  **Stop Operation**: Casts to `*response.StopResponse` and calls `orchestrator.FinishStopGitspaceContainer` ([app/services/gitspaceoperationsevent/handler.go:97-114]()).
3.  **Delete Operation**: Casts to `*response.DeleteResponse` and calls `orchestrator.FinishRemoveGitspaceContainer` ([app/services/gitspaceoperationsevent/handler.go:116-134]()).

**Sources**: [app/services/gitspaceoperationsevent/handler.go:73-137]()

## Delete Event Handling

Delete events handle asynchronous cleanup when a gitspace is marked for deletion.

```mermaid
graph LR
    DeleteAPI["gitspace.Controller.Delete"]
    MarkDelete["gitspace.Service.DeleteGitspaceByIdentifier"]
    EmitDelete["Emit GitspaceDeleteEvent"]
    Handler["gitspacedeleteevent.Handler"]
    RemoveSvc["gitspace.Service.RemoveGitspace"]
    
    DeleteAPI --> MarkDelete
    MarkDelete --> EmitDelete
    EmitDelete --> Handler
    Handler --> RemoveSvc
```

If a gitspace instance is `Uninitialized`, it is deleted immediately. Otherwise, it is marked for deletion via `IsMarkedForDeletion`, and a `GitspaceDeleteEvent` is emitted ([app/services/gitspace/action_delete.go:38-61]()). The handler then triggers `RemoveGitspace`, which transitions the state to `Cleaning` or `Stopping` before invoking the orchestrator's `TriggerDeleteGitspace` ([app/services/gitspace/action_delete.go:63-111]()).

**Sources**: [app/api/controller/gitspace/delete.go:26-38](), [app/services/gitspace/action_delete.go:29-111](), [app/services/gitspacedeleteevent/handler.go:27-48]()

## Gitspace Events API

The system provides an API for users to track the history of events for a specific Gitspace. This is used by the UI to show progress bars and logs.

### Controller.Events

The `Events` function in the Gitspace controller retrieves events from the `GitspaceEventStore`.

*   **Authorization**: Checks `enum.PermissionGitspaceView` using `apiauth.CheckGitspace` ([app/api/controller/gitspace/events.go:47]()).
*   **Filtering**: Automatically skips internal cleanup events (e.g., `enum.GitspaceEventTypeInfraCleanupStart`) to keep the user-facing log clean ([app/api/controller/gitspace/events.go:56-60]()).
*   **Mapping**: Maps event enums to human-readable messages using `enum.EventsMessageMapping()` ([app/api/controller/gitspace/events.go:75]()).

### OpenAPI Definition

The endpoint is exposed at `GET /gitspaces/{gitspace_identifier}/events`.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `gitspace_identifier` | Path | Identifier of the Gitspace |
| `page` | Query | Pagination page number |
| `limit` | Query | Results per page |

**Sources**: [app/api/controller/gitspace/events.go:34-81](), [app/api/openapi/gitspace.go:152-162]()

## State Markers and Persistence

The `GitspaceEventStore` persists every significant transition to the `gitspace_events` table.

```mermaid
classDiagram
    class gitspaceEvent {
        +int64 ID
        +enum.GitspaceEventType Event
        +int64 EntityID
        +string QueryKey
        +int64 Timestamp
    }
    class GitspaceEventStore {
        +Create(ctx, event)
        +List(ctx, filter)
        +FindLatestByTypeAndGitspaceConfigID(ctx, type, id)
    }
    GitspaceEventStore ..> gitspaceEvent : manages
```

**Sources**: [app/store/database/gitspace_event.go:33-60](), [app/store/database/gitspace_event.go:91-114]()

## Error Handling and Recovery

1.  **Busy Operations**: Before starting an operation, `gitspaceBusyOperation` checks if an instance is stuck in a "busy" state. If the state has persisted longer than `BusyActionInMins`, it forces the state to `Error` to allow recovery ([app/services/gitspace/actions.go:40-58]()).
2.  **Async Timeouts**: Operations triggered via `submitAsyncOps` use a timeout context derived from `InfraTimeoutInMins`. If the operation exceeds this, the state is updated to `Error` and a failure event is emitted ([app/services/gitspace/actions.go:79-115]()).
3.  **Atomic Updates**: Event handlers use `defer` blocks to ensure the `GitspaceInstance` state is updated in the database even if the processing logic returns an error ([app/services/gitspaceinfraevent/handler.go:60-66](), [app/services/gitspaceoperationsevent/handler.go:64-69]()).

**Sources**: [app/services/gitspace/actions.go:40-116](), [app/services/gitspaceinfraevent/handler.go:60-66](), [app/services/gitspaceoperationsevent/handler.go:64-69]()

---

# Page: Webhooks and Event System

# Webhooks and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/comment_create.go](app/api/controller/pullreq/comment_create.go)
- [app/api/controller/pullreq/comment_delete.go](app/api/controller/pullreq/comment_delete.go)
- [app/api/controller/pullreq/comment_status.go](app/api/controller/pullreq/comment_status.go)
- [app/api/controller/pullreq/comment_update.go](app/api/controller/pullreq/comment_update.go)
- [app/api/controller/webhook/preprocessor.go](app/api/controller/webhook/preprocessor.go)
- [app/api/controller/webhook/repo_create.go](app/api/controller/webhook/repo_create.go)
- [app/api/controller/webhook/repo_delete.go](app/api/controller/webhook/repo_delete.go)
- [app/api/controller/webhook/repo_update.go](app/api/controller/webhook/repo_update.go)
- [app/api/controller/webhook/space_create.go](app/api/controller/webhook/space_create.go)
- [app/api/controller/webhook/space_delete.go](app/api/controller/webhook/space_delete.go)
- [app/api/controller/webhook/space_update.go](app/api/controller/webhook/space_update.go)
- [app/api/handler/webhook/repo_create.go](app/api/handler/webhook/repo_create.go)
- [app/api/handler/webhook/repo_update.go](app/api/handler/webhook/repo_update.go)
- [app/api/handler/webhook/space_create.go](app/api/handler/webhook/space_create.go)
- [app/api/handler/webhook/space_update.go](app/api/handler/webhook/space_update.go)
- [app/events/mergequeue/events.go](app/events/mergequeue/events.go)
- [app/services/mergequeue/mq_checks.go](app/services/mergequeue/mq_checks.go)
- [app/services/migrate/webhook.go](app/services/migrate/webhook.go)
- [app/services/webhook/common.go](app/services/webhook/common.go)
- [app/services/webhook/common_test.go](app/services/webhook/common_test.go)
- [app/services/webhook/create.go](app/services/webhook/create.go)
- [app/services/webhook/delete.go](app/services/webhook/delete.go)
- [app/services/webhook/handler_branch.go](app/services/webhook/handler_branch.go)
- [app/services/webhook/handler_mergequeue.go](app/services/webhook/handler_mergequeue.go)
- [app/services/webhook/handler_pullreq.go](app/services/webhook/handler_pullreq.go)
- [app/services/webhook/handler_tag.go](app/services/webhook/handler_tag.go)
- [app/services/webhook/http_client.go](app/services/webhook/http_client.go)
- [app/services/webhook/http_client_test.go](app/services/webhook/http_client_test.go)
- [app/services/webhook/service.go](app/services/webhook/service.go)
- [app/services/webhook/trigger.go](app/services/webhook/trigger.go)
- [app/services/webhook/types.go](app/services/webhook/types.go)
- [app/services/webhook/types_test.go](app/services/webhook/types_test.go)
- [app/services/webhook/update.go](app/services/webhook/update.go)
- [app/services/webhook/wire.go](app/services/webhook/wire.go)
- [app/store/database/webhook.go](app/store/database/webhook.go)
- [git/enum/diff.go](git/enum/diff.go)
- [types/enum/webhook.go](types/enum/webhook.go)
- [types/webhook.go](types/webhook.go)

</details>



This document describes the webhook management system and the underlying event-driven architecture in Gitness. The webhook system allows external services to receive notifications when specific events occur in repositories or spaces. The event system provides asynchronous processing capabilities for long-running operations and real-time updates to connected clients.

---

## System Overview

The Gitness platform implements two complementary systems:

1.  **Webhook System**: Outbound HTTP notifications to external services when repository/space events occur.
2.  **Event System**: Internal event bus for asynchronous processing and real-time UI updates via Server-Sent Events (SSE).

### Architecture Bridge: Natural Language to Code Entities

The following diagram maps high-level concepts to the specific Go types and services that implement them.

Title: Webhook and Event Entity Mapping
```mermaid
graph TB
    subgraph "Event Infrastructure"
        Bus["events.ReaderFactory"]
        Trans["dbtx.Transactor"]
        SSE["sse.Streamer"]
    end
    
    subgraph "Webhook Core"
        Svc["webhook.Service"]
        Exec["webhook.WebhookExecutor"]
        Payloads["webhook.BaseSegment"]
    end
    
    subgraph "Storage Entities"
        WStore["store.WebhookStore"]
        EStore["store.WebhookExecutionStore"]
        WType["types.Webhook"]
        EType["types.WebhookExecution"]
    end
    
    Svc --> Exec
    Svc --> WStore
    Svc --> EStore
    Exec --> Payloads
    WStore -.-> WType
    EStore -.-> EType
    Bus --> Svc
    SSE --> Svc
```

**Sources**: [app/services/webhook/service.go:174-192](), [app/services/webhook/wire.go:42-91](), [types/webhook.go:25-50]()

---

## Webhook Management

The webhook system manages configuration and delivery of HTTP payloads to external endpoints. It supports repository-level, space-level, and registry-level scopes via the `WebhookParent` enum [types/enum/webhook.go:85-98]().

### Webhook Data Model and Storage
The system uses `WebhookStore` for configuration and `WebhookExecutionStore` for tracking delivery history.

| Entity | Code Identifier | Description |
| :--- | :--- | :--- |
| **Webhook** | `types.Webhook` | Configuration including URL, secret, and triggers. [types/webhook.go:25-50]() |
| **Execution** | `types.WebhookExecution` | Result of a single delivery attempt including request/response. [types/webhook.go:133-146]() |
| **Trigger** | `enum.WebhookTrigger` | Enumeration of supported events (e.g., `branch_created`, `pullreq_merged`). [types/enum/webhook.go:151-190]() |

### Core Logic and Delivery
The `webhook.Service` processes internal events and translates them into external HTTP calls.

*   **Sanitization**: Validates URLs, secrets, and triggers before persistence. It enforces length limits and host restrictions. [app/services/webhook/create.go:35-83](), [app/services/webhook/common.go:32-39]()
*   **Execution**: The `WebhookExecutor` handles the actual HTTP POST, including HMAC signing and network security checks (blocking private IPs by default). [app/services/webhook/trigger.go:190-213]()
*   **Payloads**: Standardized segments (e.g., `BaseSegment`, `PullReqSegment`, `ReferenceSegment`) ensure consistent payload structures across different triggers. [app/services/webhook/types.go:38-82]()
*   **Retries**: Supports retriggering failed executions if the body was successfully captured. [app/services/webhook/trigger.go:149-187]()

For detailed management operations, see [Webhook Management](#7.1).

**Sources**: [app/services/webhook/service.go:174-192](), [app/services/webhook/trigger.go:78-147](), [app/store/database/webhook.go:47-74](), [app/services/webhook/types.go:31-35]()

---

## Event-Driven Architecture

Gitness uses a robust event framework to decouple synchronous API actions from long-running or side-effect heavy operations.

### Event Processing Flow
The following diagram illustrates how a code action (like creating a PR comment) flows through the internal event bus to reach external webhooks.

Title: Pull Request Comment Event Flow
```mermaid
graph LR
    subgraph "API Layer"
        CC["CommentCreate"]
    end

    subgraph "Event Bus"
        PR_Reader["pullreqevents.Reader"]
        PR_Created["enum.WebhookTriggerPullReqCommentCreated"]
    end

    subgraph "Webhook Service"
        HPR["handleEventPullReqCreated"]
        TW["triggerForEventWithPullReq"]
    end

    CC -->|reportCommentCreated| PR_Reader
    PR_Reader --> PR_Created
    PR_Created --> HPR
    HPR --> TW
```

### Event Consumption Patterns
*   **Event Readers**: The service initializes readers for Git, Pull Request, and Merge Queue events using `events.ReaderFactory`. [app/services/webhook/service.go:198-200]()
*   **Pull Request Events**: Actions like creating a comment trigger `reportCommentCreated`, which publishes an event consumed by the webhook service and SSE streamer. [app/api/controller/pullreq/comment_create.go:222-229]()
*   **Real-time Updates**: The `sse.Streamer` publishes events to the frontend to update UI state (e.g., `enum.SSETypePullReqUpdated`) without page refreshes. [app/api/controller/pullreq/comment_create.go:219-219]()

For technical details on the event bus and job scheduling, see [Event-Driven Architecture](#7.2).

**Sources**: [app/services/webhook/service.go:40-58](), [app/services/webhook/wire.go:42-65](), [app/api/controller/pullreq/comment_create.go:151-203](), [app/services/webhook/handler_pullreq.go:44-94]()

---

## Configuration and Security

The system is highly configurable to balance performance and security.

*   **Concurrency and Retries**: Controlled via `Config.Concurrency` and `Config.MaxRetries` to manage throughput and reliability. [app/services/webhook/service.go:52-53]()
*   **Network Security**: Configurable flags like `AllowPrivateNetwork`, `AllowLoopback`, and `AllowLinkLocal` prevent Server-Side Request Forgery (SSRF) attacks via webhooks. [app/services/webhook/service.go:54-56]()
*   **Secret Management**: Webhook secrets are encrypted using the system's `encrypt.Encrypter` before being stored in the database. [app/services/webhook/create.go:97-100]()
*   **Timeouts**: Individual webhook executions are limited to 10 seconds to prevent resource exhaustion. [app/services/webhook/trigger.go:41-43]()

**Sources**: [app/services/webhook/service.go:44-58](), [app/services/webhook/common.go:44-106](), [app/services/webhook/trigger.go:40-53]()

---

# Page: Webhook Management

# Webhook Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/comment_create.go](app/api/controller/pullreq/comment_create.go)
- [app/api/controller/pullreq/comment_delete.go](app/api/controller/pullreq/comment_delete.go)
- [app/api/controller/pullreq/comment_status.go](app/api/controller/pullreq/comment_status.go)
- [app/api/controller/pullreq/comment_update.go](app/api/controller/pullreq/comment_update.go)
- [app/api/controller/webhook/preprocessor.go](app/api/controller/webhook/preprocessor.go)
- [app/api/controller/webhook/repo_create.go](app/api/controller/webhook/repo_create.go)
- [app/api/controller/webhook/repo_delete.go](app/api/controller/webhook/repo_delete.go)
- [app/api/controller/webhook/repo_update.go](app/api/controller/webhook/repo_update.go)
- [app/api/controller/webhook/space_create.go](app/api/controller/webhook/space_create.go)
- [app/api/controller/webhook/space_delete.go](app/api/controller/webhook/space_delete.go)
- [app/api/controller/webhook/space_update.go](app/api/controller/webhook/space_update.go)
- [app/api/handler/webhook/repo_create.go](app/api/handler/webhook/repo_create.go)
- [app/api/handler/webhook/repo_update.go](app/api/handler/webhook/repo_update.go)
- [app/api/handler/webhook/space_create.go](app/api/handler/webhook/space_create.go)
- [app/api/handler/webhook/space_update.go](app/api/handler/webhook/space_update.go)
- [app/events/mergequeue/events.go](app/events/mergequeue/events.go)
- [app/services/mergequeue/mq_checks.go](app/services/mergequeue/mq_checks.go)
- [app/services/migrate/webhook.go](app/services/migrate/webhook.go)
- [app/services/webhook/common.go](app/services/webhook/common.go)
- [app/services/webhook/common_test.go](app/services/webhook/common_test.go)
- [app/services/webhook/create.go](app/services/webhook/create.go)
- [app/services/webhook/delete.go](app/services/webhook/delete.go)
- [app/services/webhook/handler_branch.go](app/services/webhook/handler_branch.go)
- [app/services/webhook/handler_mergequeue.go](app/services/webhook/handler_mergequeue.go)
- [app/services/webhook/handler_pullreq.go](app/services/webhook/handler_pullreq.go)
- [app/services/webhook/handler_tag.go](app/services/webhook/handler_tag.go)
- [app/services/webhook/http_client.go](app/services/webhook/http_client.go)
- [app/services/webhook/http_client_test.go](app/services/webhook/http_client_test.go)
- [app/services/webhook/service.go](app/services/webhook/service.go)
- [app/services/webhook/trigger.go](app/services/webhook/trigger.go)
- [app/services/webhook/types.go](app/services/webhook/types.go)
- [app/services/webhook/types_test.go](app/services/webhook/types_test.go)
- [app/services/webhook/update.go](app/services/webhook/update.go)
- [app/services/webhook/wire.go](app/services/webhook/wire.go)
- [app/store/database/webhook.go](app/store/database/webhook.go)
- [git/enum/diff.go](git/enum/diff.go)
- [types/enum/webhook.go](types/enum/webhook.go)
- [types/webhook.go](types/webhook.go)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



## Overview

The Webhook Management system in Harness Gitness allows repository and space administrators to configure HTTP callbacks triggered by specific events. This enables integration with external systems (CI/CD pipelines, Slack notifications, custom automation) by delivering real-time event payloads. The system supports CRUD operations for webhooks, a robust HTTP delivery client with retry logic, and a granular trigger system covering branches, tags, pull requests, and artifacts.

**Sources:** [web/src/pages/Webhooks/Webhooks.tsx:1-385](), [app/services/webhook/service.go:174-230]()

---

## Backend Architecture and Data Flow

The webhook system is built as a service that consumes internal events and translates them into external HTTP calls. It integrates with the internal event bus to react to Git and Pull Request activities.

### System Components

```mermaid
graph TD
    subgraph "Event Sources"
        GitEvents["Git Events<br/>(Push, Branch, Tag)"]
        PREvents["Pull Request Events<br/>(Created, Commented, Merged)"]
    end

    subgraph "Webhook Service"
        WService["webhook.Service<br/>(service.go)"]
        WExecutor["WebhookExecutor<br/>(service.go)"]
        HBranch["handler_branch.go"]
        HPR["handler_pullreq.go"]
        HTag["handler_tag.go"]
    end

    subgraph "Delivery"
        HTTPClient["Secure HTTP Client<br/>(http_client.go)"]
        External["External Webhook URL"]
    end

    GitEvents --> WService
    PREvents --> WService
    WService --> HBranch
    WService --> HPR
    WService --> HTag
    HBranch & HPR & HTag --> WExecutor
    WExecutor --> HTTPClient
    HTTPClient --> External
```

**Diagram: Webhook Backend Data Flow**

**Sources:** [app/services/webhook/service.go:174-192](), [app/services/webhook/handler_pullreq.go:44-94](), [app/services/webhook/http_client.go:34-60]()

### Key Backend Entities

- **`webhook.Service`**: The main entry point that registers event readers (Git, PR, Merge Queue) and dispatches events to specific handlers. It holds references to stores like `RepoStore` and `PullReqStore` to enrich payloads. [app/services/webhook/service.go:174-192]()
- **`webhook.WebhookExecutor`**: Manages the actual HTTP delivery. It handles URL validation, secret encryption, and uses specialized HTTP clients (secure vs. insecure). [app/services/webhook/service.go:112-125]()
- **`webhook.BaseSegment`**: The common structure for all webhook payloads, containing the trigger type, repository info, and the principal (user) who initiated the event. [app/services/webhook/types.go:38-42]()
- **`GitnessWebhookExecutorStore`**: An implementation of `WebhookExecutorStore` that interacts with the database via `webhookStore` and `webhookExecutionStore`. [app/services/webhook/service.go:222-225]()

---

## Webhook Triggers and Payloads

Gitness supports a wide array of triggers defined in `enum.WebhookTrigger`. Payloads are constructed using a "Segment" pattern to ensure consistency across different event types.

### Supported Triggers

| Category | Triggers (`enum.WebhookTrigger`) |
| :--- | :--- |
| **Branch** | `branch_created`, `branch_updated`, `branch_deleted` |
| **Tag** | `tag_created`, `tag_updated`, `tag_deleted` |
| **Pull Request** | `pullreq_created`, `pullreq_reopened`, `pullreq_branch_updated`, `pullreq_closed`, `pullreq_merged`, `pullreq_comment_created`, `pullreq_label_assigned`, `pullreq_comment_status_updated` |

**Sources:** [types/enum/webhook.go:160-190]()

### Payload Construction Logic

Each event handler (e.g., `handleEventPullReqCreated` in `handler_pullreq.go`) constructs a specific payload by embedding segments. This allows payloads to share a common structure while providing specific details for the event type.

- **`PullReqCreatedPayload`**: Combines `BaseSegment`, `PullReqSegment`, `PullReqTargetReferenceSegment`, `ReferenceSegment`, and `ReferenceDetailsSegment`. [app/services/webhook/handler_pullreq.go:34-40]()
- **`repositoryInfoFrom`**: A helper function that maps a `types.Repository` to a `RepositoryInfo` object for the payload, including UI and Git URLs generated via the `url.Provider`. [app/services/webhook/types.go:141-157]()

---

## Webhook Delivery and Security

The `WebhookExecutor` utilizes a specialized HTTP client to prevent Server-Side Request Forgery (SSRF) and manage security policies defined in `webhook.Config`.

### HTTP Delivery Client
The system creates clients via `newHTTPClient`, which can be configured to:
- **Block Private Networks**: Prevent webhooks from hitting internal infrastructure (`AllowPrivateNetwork`). [app/services/webhook/service.go:54]()
- **Block Loopback**: Prevent hitting `localhost` (`AllowLoopback`). [app/services/webhook/service.go:55]()
- **Handle Insecure SSL**: The `insecureHTTPClient` is used if the webhook is configured with `insecure: true`. [app/services/webhook/service.go:145-150]()

**Sources:** [app/services/webhook/http_client.go:34-60](), [app/services/webhook/service.go:137-171]()

### Secret Management and Custom Headers
- **Secrets**: Webhooks can include a secret. The backend uses `encrypt.Encrypter` to store these securely. During delivery, the secret is used to sign payloads. [app/services/webhook/service.go:119-121]()
- **Extra Headers**: Users can define custom HTTP headers. These are modeled as `TypesExtraHeader` and can be "masked" in the UI for security. [web/src/pages/WebhookNew/WehookForm.tsx:142-146]()

---

## Webhook Management UI

The UI provides a full management suite for repository webhooks, located in the repository settings.

### Webhook Listing (`Webhooks.tsx`)
The listing page displays all configured webhooks for a repository, showing their status and latest execution result.

- **Status Management**: Users can toggle a webhook's `enabled` state directly from the list. This triggers a `PATCH` request to the webhook endpoint. [web/src/pages/Webhooks/Webhooks.tsx:107-176]()
- **Pagination**: Uses `ResourceListingPagination` to handle large numbers of webhooks. [web/src/pages/Webhooks/Webhooks.tsx:349]()

### Webhook Creation and Editing (`WehookForm.tsx`)
The `WehookForm` component handles the complex logic of selecting triggers and configuring custom headers using `Formik` and `yup` for validation.

```mermaid
graph TD
    Form["WehookForm.tsx"]
    Sub["onSubmit"]
    
    subgraph "Form Fields"
        URL["URL (yup.url validation)"]
        Secret["Secret (Masked if editing)"]
        Triggers["Trigger Selection (Individual vs All)"]
        Headers["Custom Headers (Key/Value/Masked)"]
    end

    Form --> URL & Secret & Triggers & Headers
    Triggers --> TriggerLogic["Map checkboxes to EnumWebhookTrigger[]"]
    TriggerLogic --> Sub
    URL & Secret & Headers --> Sub
    Sub --> Mutate["useMutate (POST/PATCH)"]
```

**Diagram: Webhook Form Logic**

**Sources:** [web/src/pages/WebhookNew/WehookForm.tsx:115-155](), [web/src/pages/WebhookNew/WehookForm.tsx:157-185]()

### UI Components and Navigation

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `Webhooks` | [web/src/pages/Webhooks/Webhooks.tsx]() | Main listing page for repository webhooks. |
| `WebhooksHeader` | [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx]() | Search bar and "New Webhook" action button. |
| `WehookForm` | [web/src/pages/WebhookNew/WehookForm.tsx]() | Shared form for creating and editing webhooks. |

**Sources:** [web/src/pages/Webhooks/Webhooks.tsx:65-100](), [web/src/pages/WebhookNew/WehookForm.tsx:91-112]()

---

## Permission Gating

Webhook management is restricted to users with repository edit permissions.

- **Frontend**: Buttons and toggles are wrapped in `permissionProps` checking for `code_repo_edit`. [web/src/pages/Webhooks/Webhooks.tsx:291-301](), [web/src/pages/WebhookNew/WehookForm.tsx:102-111]()
- **Backend**: Repository-level webhook controllers (e.g., `webhook.RepoCreate`) use `getRepoCheckAccess` with `enum.PermissionRepoEdit` to authorize the request. [app/api/controller/webhook/repo_create.go]()

**Sources:** [web/src/pages/Webhooks/Webhooks.tsx:172](), [web/src/pages/WebhookNew/WehookForm.tsx:102-111]()

---

# Page: Event-Driven Architecture

# Event-Driven Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/usergroup_reviewer_add.go](app/api/controller/pullreq/usergroup_reviewer_add.go)
- [app/events/pullreq/events_reviewer.go](app/events/pullreq/events_reviewer.go)
- [app/events/pullreq/events_state.go](app/events/pullreq/events_state.go)
- [app/services/linkedpr/event.go](app/services/linkedpr/event.go)
- [app/services/linkedpr/event_check.go](app/services/linkedpr/event_check.go)
- [app/services/linkedpr/event_pullrequest.go](app/services/linkedpr/event_pullrequest.go)
- [app/services/linkedpr/handlers/github/check.go](app/services/linkedpr/handlers/github/check.go)
- [app/services/linkedpr/handlers/github/check_test.go](app/services/linkedpr/handlers/github/check_test.go)
- [app/services/linkedpr/handlers/github/pullrequest.go](app/services/linkedpr/handlers/github/pullrequest.go)
- [app/services/linkedpr/handlers/github/pullrequest_refs_test.go](app/services/linkedpr/handlers/github/pullrequest_refs_test.go)
- [app/services/linkedpr/handlers/github/pullrequest_test.go](app/services/linkedpr/handlers/github/pullrequest_test.go)
- [app/services/linkedpr/handlers/github/wire.go](app/services/linkedpr/handlers/github/wire.go)
- [app/services/linkedpr/handlers/sync_refs.go](app/services/linkedpr/handlers/sync_refs.go)
- [app/services/linkedpr/handlers/sync_refs_test.go](app/services/linkedpr/handlers/sync_refs_test.go)
- [app/services/notification/client_interface.go](app/services/notification/client_interface.go)
- [app/services/notification/comment_created.go](app/services/notification/comment_created.go)
- [app/services/notification/comment_created_test.go](app/services/notification/comment_created_test.go)
- [app/services/notification/mail_client.go](app/services/notification/mail_client.go)
- [app/services/notification/mail_client_test.go](app/services/notification/mail_client_test.go)
- [app/services/notification/pullreq_created.go](app/services/notification/pullreq_created.go)
- [app/services/notification/pullreq_created_test.go](app/services/notification/pullreq_created_test.go)
- [app/services/notification/service.go](app/services/notification/service.go)
- [app/services/notification/templates/reviewers_added.html](app/services/notification/templates/reviewers_added.html)
- [app/services/notification/usergroup_reviewer_added.go](app/services/notification/usergroup_reviewer_added.go)
- [app/services/notification/usergroup_reviewer_added_test.go](app/services/notification/usergroup_reviewer_added_test.go)
- [app/services/repo/reposize.go](app/services/repo/reposize.go)
- [app/services/usage/config.go](app/services/usage/config.go)
- [app/services/usage/event_handlers.go](app/services/usage/event_handlers.go)
- [app/services/usage/io.go](app/services/usage/io.go)
- [app/services/usage/io_test.go](app/services/usage/io_test.go)
- [app/services/usage/middleware.go](app/services/usage/middleware.go)
- [app/services/usage/middleware_int_test.go](app/services/usage/middleware_int_test.go)
- [app/services/usage/middleware_test.go](app/services/usage/middleware_test.go)
- [app/services/usage/mocks.go](app/services/usage/mocks.go)
- [app/services/usage/usage.go](app/services/usage/usage.go)
- [app/services/usage/usage_test.go](app/services/usage/usage_test.go)
- [app/services/usage/wire.go](app/services/usage/wire.go)
- [app/store/database/linked_pullreq_test.go](app/store/database/linked_pullreq_test.go)
- [app/store/database/usage_metrics.go](app/store/database/usage_metrics.go)
- [events/metrics.go](events/metrics.go)
- [events/reader.go](events/reader.go)
- [events/system.go](events/system.go)
- [events/wire.go](events/wire.go)
- [mocks/pullreq/stub.go](mocks/pullreq/stub.go)
- [stream/error.go](stream/error.go)
- [stream/redis_consumer.go](stream/redis_consumer.go)
- [types/usage_metric.go](types/usage_metric.go)

</details>



This document describes the event-driven architecture in Harness Gitness, which decouples core operations from side effects and enables asynchronous processing, real-time updates, and extensibility. The system uses a pub/sub pattern with Redis or in-memory backends to distribute events across multiple event types and consumers.

For information about webhook delivery (which consumes events), see [Webhook Management](#7.1).

## Purpose and Scope

Gitness implements an event-driven architecture to:
- Decouple primary operations (e.g., PR merge) from secondary effects (e.g., webhook delivery, search indexing, and email notifications).
- Enable asynchronous processing of long-running tasks like Git reference synchronization for linked PRs.
- Support horizontal scaling through distributed event processing via Redis Streams.
- Allow for retry logic and fault tolerance in event consumers using consumer group acknowledgments.
- Drive background services such as usage metric aggregation and PR mergeability checks.

## Core Components

The event system consists of a low-level streaming abstraction and a higher-level event framework.

### Event System Abstraction

The system supports two primary modes defined in `events.Config`: `ModeRedis` and `ModeInMemory` [events/wire.go:47-54](). 

- **Redis Mode**: Uses Redis Streams via `stream.RedisConsumer` [stream/redis_consumer.go:31-50](). It supports consumer groups, message reclamation for failed consumers, and horizontal concurrency [stream/redis_consumer.go:159-177]().
- **In-Memory Mode**: Uses a `stream.MemoryBroker` for local development or single-node deployments [events/wire.go:63-72]().

### Code Entity Space: Events Infrastructure

```mermaid
graph TB
    subgraph "stream package"
        SC["stream.StreamConsumer<br/>(Interface)"]
        RC["stream.RedisConsumer"]
        MC["stream.MemoryConsumer"]
        SP["stream.StreamProducer<br/>(Interface)"]
    end
    
    subgraph "events package"
        ES["events.System"]
        RF["events.ReaderFactory[R]"]
        GR["events.GenericReader"]
        EV["events.Event[T]"]
    end

    ES --> SP
    RF --> SC
    RF --> GR
    GR --> SC
    RC -- implements --> SC
    MC -- implements --> SC
    GR -- processes --> EV
```

**Sources:** [events/reader.go:35-41](), [events/reader.go:162-165](), [stream/redis_consumer.go:31-50](), [events/wire.go:41-61]()

## Event Consumers and Services

### Notification Service
The `notification.Service` consumes pull request events to send emails. It uses a `ReaderFactory` to launch a consumer for the group `gitness:notification` [app/services/notification/service.go:33-35]().

**Key Handlers:**
- `notifyCommentCreated`: Processes `CommentCreatedPayload`, resolves mentions and participants, and uses `MailClient` to send notifications [app/services/notification/comment_created.go:37-92]().
- `notifyReviewerAdded`: Notifies users when they are assigned to a PR [app/services/notification/service.go:143-143]().

### Usage Metrics Service
The usage service tracks bandwidth and storage. It uses a `Mediator` that buffers metrics in a queue [app/services/usage/usage.go:67-78]() and flushes them to the database at a configured `FlushInterval` [app/services/usage/usage.go:114-126]().

### Linked PR Handlers (GitHub)
For imported repositories, Gitness handles external GitHub webhooks by mirroring state. The `PullRequestHandler` in the `linkedpr` service syncs Git references and recomputes merge bases asynchronously when it detects SHA changes in the webhook payload [app/services/linkedpr/handlers/github/pullrequest.go:159-172]().

## Data Flow: Pull Request Comment Notification

The following diagram bridges the natural language concept of "Notifying a mentioned user" to the specific code entities involved.

```mermaid
sequenceDiagram
    participant C as pullreq.Controller
    participant R as pullreqevents.Reporter
    participant B as events.System (Bus)
    participant S as notification.Service
    participant Store as store.PullReqActivityStore
    participant M as notification.MailClient

    C->>Store: CreateWithPayload(...)
    C->>R: CommentCreated(ctx, payload)
    R->>B: Publish(PullReqCommentCreated)
    B-->>S: Reader triggers notifyCommentCreated()
    S->>Store: Find(activityID)
    S->>S: processMentions(metadata)
    S->>M: SendCommentMentions(recipients, payload)
    M->>M: GenerateEmailFromPayload()
    Note over M: Send via SMTP/Mailer
```

**Sources:** [app/api/controller/pullreq/usergroup_reviewer_add.go:159-167](), [app/services/notification/comment_created.go:37-50](), [app/services/notification/mail_client.go:66-83](), [app/services/notification/service.go:141-153]()

## Key Classes and Functions

| Class/Function | Role | Source |
|----------------|------|--------|
| `events.ProvideSystem` | Initializes the event system based on `Mode` (Redis/InMemory). | [events/wire.go:36-61]() |
| `stream.RedisConsumer.reader` | Blocks on `XREADGROUP` to fetch new messages from Redis. | [stream/redis_consumer.go:199-239]() |
| `events.ReaderRegisterEvent` | Registers a type-safe handler for a specific event type. | [events/reader.go:170-176]() |
| `usage.Mediator.Send` | Non-blocking push of usage metrics to an internal channel. | [app/services/usage/usage.go:142-151]() |
| `github.PullRequestHandler.Handle` | Synchronizes GitHub PR state and triggers internal Gitness events. | [app/services/linkedpr/handlers/github/pullrequest.go:86-103]() |

## Asynchronous Job Scheduling

For operations that are not strictly event-driven but require background execution, Gitness utilizes a job scheduler.

- **Usage Metrics Flushing**: The `Mediator` uses a background goroutine and a `time.Ticker` to flush aggregated metrics to `MetricStore` [app/services/usage/usage.go:102-126]().
- **GitHub Ref Syncing**: The `linkedpr` handlers execute `RunSyncRefs` which performs Git fetch operations outside the main request/response cycle [app/services/linkedpr/handlers/github/pullrequest.go:112-117]().

**Sources:** [app/services/usage/usage.go:80-100](), [app/services/linkedpr/handlers/github/pullrequest.go:159-173]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [app/api/auth/infraprovider.go](app/api/auth/infraprovider.go)
- [app/api/controller/infraprovider/create_config.go](app/api/controller/infraprovider/create_config.go)
- [app/api/controller/infraprovider/delete_config.go](app/api/controller/infraprovider/delete_config.go)
- [app/api/controller/infraprovider/delete_resource.go](app/api/controller/infraprovider/delete_resource.go)
- [app/api/controller/infraprovider/find.go](app/api/controller/infraprovider/find.go)
- [app/api/controller/infraprovider/list.go](app/api/controller/infraprovider/list.go)
- [app/api/handler/infraprovider/delete.go](app/api/handler/infraprovider/delete.go)
- [app/api/handler/space/events.go](app/api/handler/space/events.go)
- [app/api/handler/space/list_infraproviders.go](app/api/handler/space/list_infraproviders.go)
- [app/api/handler/user/delete_favorite.go](app/api/handler/user/delete_favorite.go)
- [app/api/request/context.go](app/api/request/context.go)
- [app/api/request/favorite.go](app/api/request/favorite.go)
- [app/services/infraprovider/create_config.go](app/services/infraprovider/create_config.go)
- [app/services/infraprovider/delete_config.go](app/services/infraprovider/delete_config.go)
- [app/services/infraprovider/delete_resource.go](app/services/infraprovider/delete_resource.go)
- [app/services/infraprovider/update_config.go](app/services/infraprovider/update_config.go)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)
- [types/enum/membership_role.go](types/enum/membership_role.go)
- [types/enum/permission.go](types/enum/permission.go)
- [types/enum/resource.go](types/enum/resource.go)
- [web/src/components/FavoriteStar/FavoriteStar.tsx](web/src/components/FavoriteStar/FavoriteStar.tsx)

</details>



## Purpose and Scope

This document describes the authentication and authorization mechanisms in the Harness Gitness platform. Authentication (`authn`) verifies the identity of users and services, while authorization (`authz`) determines what actions authenticated principals can perform on resources.

For detailed implementation details, see the following child pages:
- [Authentication Flow](#8.1) — Detailed explanation of JWT, session management, and SSH key authentication.
- [Authorization and RBAC](#8.2) — Deep dive into the permission model, resource hierarchy, and access control enforcement.

---

## System Architecture

The authentication and authorization system is built around several core components that work together to secure access to resources. The `JWTAuthenticator` is the primary entry point for HTTP requests, while the `Authorizer` handles permission checks against the hierarchical space model. For SSH-based Git operations, a dedicated SSH server handles public key verification.

### Auth Layer Components

```mermaid
graph TB
    subgraph "Authentication Layer"
        JWTAuth["JWTAuthenticator<br/>app/auth/authn/jwt.go"]
        SSHServer["ssh.Server<br/>ssh/server.go"]
        Extract["extractToken()<br/>Headers/Cookies/Query"]
        PKHandler["publicKeyHandler<br/>ssh/server.go"]
    end
    
    subgraph "Authorization Layer"
        Authz["Authorizer<br/>app/auth/authz"]
        RBAC["MembershipRole<br/>types/enum/membership_role.go"]
        Perms["Permission Enums<br/>types/enum/permission.go"]
    end
    
    subgraph "Storage & Context"
        PrincipalStore["store.PrincipalStore"]
        Session["auth.Session"]
    end
    
    JWTAuth --> Extract
    SSHServer --> PKHandler
    Extract --> PrincipalStore
    PKHandler --> PrincipalStore
    PrincipalStore --> Session
    Session --> Authz
    Authz --> RBAC
    RBAC --> Perms
```

**Sources:** [app/auth/authn/jwt.go:42-61](), [types/enum/permission.go:18-20](), [types/enum/membership_role.go:20-31](), [ssh/server.go:88-108]()

---

## Authentication Flow

Authentication in Gitness is primarily handled via JSON Web Tokens (JWT) for HTTP and Public Key authentication for SSH. The `JWTAuthenticator` extracts tokens from the `Authorization` header (Bearer or Basic), cookies, or query parameters.

### Key Authentication Entities

| Entity | Role | Location |
|---|---|---|
| `JWTAuthenticator` | Main logic for parsing and verifying JWTs. | [app/auth/authn/jwt.go:42]() |
| `extractToken` | Helper to find tokens in request headers or cookies. | [app/auth/authn/jwt.go:174]() |
| `ssh.Server` | Handles SSH connections for Git operations (clone/push/pull). | [ssh/server.go:88]() |
| `publicKeyHandler` | Verifies SSH keys against the `publickey.SSHAuthService`. | [ssh/server.go:150-153]() |
| `GitBasicAuth` | Renders the `WWW-Authenticate` header for Git CLI clients. | [app/api/render/render.go:143]() |

For more details on token stores and SSH authentication, see [Authentication Flow](#8.1).

**Sources:** [app/auth/authn/jwt.go:63-129](), [ssh/server.go:137-177](), [app/api/render/render.go:143-147]()

---

## Authorization and RBAC

Gitness uses a Role-Based Access Control (RBAC) system where permissions are assigned to roles, and roles are assigned to principals within a specific space or repository.

### Permission and Resource Model

Permissions are defined as string constants in `types/enum/permission.go` and are grouped by `ResourceType`.

```mermaid
graph LR
    subgraph "ResourceType Enum<br/>types/enum/resource.go"
        RT_Space["ResourceTypeSpace"]
        RT_Repo["ResourceTypeRepo"]
        RT_Infra["ResourceTypeInfraProvider"]
    end

    subgraph "Permission Enum<br/>types/enum/permission.go"
        P_View["PermissionRepoView"]
        P_Push["PermissionRepoPush"]
        P_InfraView["PermissionInfraProviderView"]
    end

    subgraph "RBAC Roles<br/>types/enum/membership_role.go"
        Role_Reader["MembershipRoleReader"]
        Role_Contrib["MembershipRoleContributor"]
        Role_Owner["MembershipRoleSpaceOwner"]
    end

    RT_Repo --> P_View
    RT_Repo --> P_Push
    RT_Infra --> P_InfraView
    Role_Reader --> P_View
    Role_Contrib --> P_Push
    Role_Owner --> P_InfraView
```

**Sources:** [types/enum/permission.go:20-158](), [types/enum/resource.go:20-34](), [types/enum/membership_role.go:140-144]()

### Membership Roles

Roles define a collection of permissions. For example, the `contributor` role includes permissions to push code and review pull requests, while the `reader` role is restricted to viewing.

| Role | Primary Permissions |
|---|---|
| `reader` | `repo_view`, `space_view`, `pipeline_view`, `infraprovider_view` |
| `contributor` | All `reader` + `repo_push`, `repo_review`, `gitspace_create` |
| `executor` | All `reader` + `pipeline_execute`, `secret_access`, `gitspace_use` |
| `space_owner` | Full administrative control, including `space_delete` and `repo_create`. |

**Sources:** [types/enum/membership_role.go:33-114](), [types/enum/membership_role.go:124-137]()

### Enforcement Pattern

Controllers enforce authorization by calling the `authorizer` before executing business logic. A common pattern is using helper functions in the `apiauth` package.

**Example: InfraProvider Check**
In `infraprovider.Controller`, the `List` method explicitly checks for `enum.PermissionInfraProviderView` using `apiauth.CheckInfraProvider`.

```go
// Example enforcement in app/api/controller/infraprovider/list.go
err = apiauth.CheckInfraProvider(ctx, c.authorizer, session, space.Path, "", enum.PermissionInfraProviderView)
```

**Sources:** [app/api/controller/infraprovider/list.go:37-40](), [app/api/auth/infraprovider.go:21-23](), [app/api/controller/infraprovider/delete_config.go:36-39]()

For more details on the hierarchy and specific enforcement patterns, see [Authorization and RBAC](#8.2).

---

# Page: Authentication Flow

# Authentication Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [app/api/controller/pullreq/usergroup_reviewer_add.go](app/api/controller/pullreq/usergroup_reviewer_add.go)
- [app/api/request/context.go](app/api/request/context.go)
- [app/events/pullreq/events_reviewer.go](app/events/pullreq/events_reviewer.go)
- [app/events/pullreq/events_state.go](app/events/pullreq/events_state.go)
- [app/services/notification/client_interface.go](app/services/notification/client_interface.go)
- [app/services/notification/comment_created.go](app/services/notification/comment_created.go)
- [app/services/notification/comment_created_test.go](app/services/notification/comment_created_test.go)
- [app/services/notification/mail_client.go](app/services/notification/mail_client.go)
- [app/services/notification/mail_client_test.go](app/services/notification/mail_client_test.go)
- [app/services/notification/pullreq_created.go](app/services/notification/pullreq_created.go)
- [app/services/notification/pullreq_created_test.go](app/services/notification/pullreq_created_test.go)
- [app/services/notification/service.go](app/services/notification/service.go)
- [app/services/notification/templates/reviewers_added.html](app/services/notification/templates/reviewers_added.html)
- [app/services/notification/usergroup_reviewer_added.go](app/services/notification/usergroup_reviewer_added.go)
- [app/services/notification/usergroup_reviewer_added_test.go](app/services/notification/usergroup_reviewer_added_test.go)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)

</details>



## Purpose and Scope

This document describes the authentication mechanisms in the Harness Gitness platform. It covers how users and services authenticate to the system through tokens, SSH keys, and sessions. This page focuses specifically on authentication (verifying identity). For information about authorization (verifying permissions), see [Authorization and RBAC](8.2).

## Authentication Overview

Gitness supports multiple authentication mechanisms to accommodate both web-based interactions and command-line Git operations:

| Mechanism | Use Case | Primary Interface |
|-----------|----------|------------------|
| Token-based (Cookie/Header) | Web UI, API clients | HTTP requests |
| SSH Key Authentication | Git operations over SSH | SSH protocol |
| Service Account Authentication | Inter-service communication | API tokens |
| Anonymous Access | Public resources | No authentication required |

**Sources:** [ssh/server.go:142-165](), [ssh/server.go:56-61]()

## Core Authentication Components

The authentication system is initialized through Wire dependency injection and consists of several key components that bridge identity storage with protocol-specific handlers.

### Entity Association Diagram
This diagram associates system concepts with the specific Go classes and interfaces used in the authentication flow.

```mermaid
graph TB
    subgraph "Authentication Layer"
        JWTAuthenticator["authn.JWTAuthenticator<br/>(app/auth/authn/jwt.go)"]
        PrincipalStore["store.PrincipalStore<br/>(app/store/database.go)"]
        TokenStore["store.TokenStore<br/>(app/store/database.go)"]
        SSHServer["ssh.Server<br/>(ssh/server.go)"]
        PublicKeyService["publickey.SSHAuthService<br/>(app/services/publickey)"]
    end
    
    subgraph "Request Processing"
        Session["auth.Session<br/>(app/auth/session.go)"]
        Principal["types.Principal<br/>(app/store/database.go)"]
    end
    
    subgraph "Configuration"
        Config["types.Config<br/>Token.CookieName<br/>Auth.AnonymousUserSecret"]
    end
    
    Config --> JWTAuthenticator
    JWTAuthenticator --> PrincipalStore
    JWTAuthenticator --> TokenStore
    
    JWTAuthenticator --> Session
    Session --> Principal
    
    SSHServer --> PublicKeyService
    PublicKeyService --> PrincipalStore

    style JWTAuthenticator fill:#f9f9f9
    style Session fill:#f9f9f9
```

**Sources:** [ssh/server.go:88-108](), [ssh/server.go:37-39]()

## Token-Based Authentication Flow

The system supports extracting tokens from multiple sources: query parameters, `Authorization` headers (Bearer, Basic, or RemoteAuth), and cookies.

### Authentication Logic
1. **Extraction**: The system checks the request for a JWT in headers or cookies.
2. **Principal Lookup**: It parses the unverified claims to find the `PrincipalID`. If the ID is `-1`, it defaults to the `AnonymousPrincipal`.
3. **Signature Verification**: The system supports multiple salt values. It attempts to verify the JWT signature using each salt until one succeeds.
4. **Session Creation**: Once verified, an `auth.Session` is built containing the principal and metadata (like token ID or space membership).

## SSH Authentication Flow

The SSH server facilitates Git operations such as `git-upload-pack` and `git-receive-pack`, as well as LFS authentication over the SSH protocol [ssh/server.go:56-61]().

### Public Key Verification
The `ssh.Server` uses a `PublicKeyHandler` which invokes `publicKeyHandler`. This handler utilizes the `publickey.SSHAuthService` to verify the provided public key against the database [ssh/server.go:150-153]().

### Git LFS Authentication
For LFS operations over SSH, the server handles `git-lfs-authenticate`. It generates a temporary JWT token for the user, which the Git LFS client then uses to perform HTTP-based transfer operations [ssh/server.go:243-258]().

```mermaid
sequenceDiagram
    participant Client as "Git/LFS Client"
    participant SSH as "ssh.Server"
    participant PKService as "publickey.SSHAuthService"
    participant PrincipalStore as "store.PrincipalStore"

    Client->>SSH: SSH Connection (Public Key)
    SSH->>PKService: Authenticate(key)
    PKService->>PrincipalStore: FindByPublicKey(key)
    PrincipalStore-->>PKService: Principal
    PKService-->>SSH: PrincipalInfo
    SSH-->>Client: Auth Success
    
    opt LFS Authentication
        Client->>SSH: git-lfs-authenticate <repo> <op>
        SSH->>SSH: generate temporary JWT
        SSH-->>Client: JSON {header, token, expires_at}
    end
```

**Sources:** [ssh/server.go:137-177](), [ssh/server.go:218-260]()

## User Event Notifications

Authentication events and pull request interactions trigger notifications through an asynchronous event-driven architecture. The `notification.Service` consumes events from the `pullreqevents.Reader` [app/services/notification/service.go:129-154]().

### Notification System Implementation
The service registers handlers for various events, including reviewer additions and comment creations [app/services/notification/service.go:141-152]().

- **Reviewer Notifications**: When a user or group is added as a reviewer, `notifyUserGroupReviewerAdded` is triggered. It sends a summary email to the PR author and individual emails to each new reviewer [app/services/notification/usergroup_reviewer_added.go:35-94]().
- **Comment Mentions**: The `notifyCommentCreated` function processes `@mentions` in PR comments. It uses `principalInfoCache.Map` to resolve user IDs to email addresses and sends notifications via the `notificationClient` [app/services/notification/comment_created.go:37-92]().

### Mail Client and Templating
The `MailClient` wraps a `mailer.Mailer` to send HTML emails based on predefined templates [app/services/notification/mail_client.go:38-46]().

| Template | Usage |
|-----------|------|
| `reviewer_added.html` | Individual reviewer addition [app/services/notification/mail_client.go:28]() |
| `reviewers_added.html` | Bulk/Group reviewer addition [app/services/notification/mail_client.go:29]() |
| `comment_mentions.html` | User mentioned in a comment [app/services/notification/mail_client.go:31]() |
| `pullreq_state_changed.html` | PR merged, closed, or reopened [app/services/notification/mail_client.go:35]() |

**Sources:** [app/services/notification/service.go:87-99](), [app/services/notification/mail_client.go:229-251](), [app/services/notification/comment_created.go:158-186]()

## Session Management

Identity is maintained throughout the request lifecycle via the `auth.Session` and `auth.Session` context keys [ssh/server.go:53]().

| Component | Role |
|-----------|------|
| `Principal` | The `types.Principal` entity representing the user/service. |
| `Metadata` | Contextual information, such as `TokenMetadata` or `MembershipMetadata`. |

**Sources:** [ssh/server.go:218-226](), [app/api/request/context.go:21-35]()

## Summary of Authentication Files

| File | Responsibility |
|------|----------------|
| `ssh/server.go` | SSH protocol handling, public key authentication, and Git/LFS command routing. |
| `app/services/notification/service.go` | Event consumption and notification orchestration. |
| `app/services/notification/mail_client.go` | Template execution and email delivery via `mailer.Payload`. |
| `app/services/notification/comment_created.go` | Logic for processing mentions and participants in PR comments. |
| `app/services/notification/usergroup_reviewer_added.go` | Handling notifications for bulk reviewer additions. |

**Sources:** [ssh/server.go:88-108](), [app/services/notification/service.go:87-99](), [app/services/notification/mail_client.go:38-46]()

---

# Page: Authorization and RBAC

# Authorization and RBAC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/auth/infraprovider.go](app/api/auth/infraprovider.go)
- [app/api/controller/infraprovider/create_config.go](app/api/controller/infraprovider/create_config.go)
- [app/api/controller/infraprovider/delete_config.go](app/api/controller/infraprovider/delete_config.go)
- [app/api/controller/infraprovider/delete_resource.go](app/api/controller/infraprovider/delete_resource.go)
- [app/api/controller/infraprovider/find.go](app/api/controller/infraprovider/find.go)
- [app/api/controller/infraprovider/list.go](app/api/controller/infraprovider/list.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/handler/infraprovider/delete.go](app/api/handler/infraprovider/delete.go)
- [app/api/handler/space/events.go](app/api/handler/space/events.go)
- [app/api/handler/space/list_infraproviders.go](app/api/handler/space/list_infraproviders.go)
- [app/api/handler/user/delete_favorite.go](app/api/handler/user/delete_favorite.go)
- [app/api/request/favorite.go](app/api/request/favorite.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/infraprovider/create_config.go](app/services/infraprovider/create_config.go)
- [app/services/infraprovider/delete_config.go](app/services/infraprovider/delete_config.go)
- [app/services/infraprovider/delete_resource.go](app/services/infraprovider/delete_resource.go)
- [app/services/infraprovider/update_config.go](app/services/infraprovider/update_config.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/membership_role.go](types/enum/membership_role.go)
- [types/enum/permission.go](types/enum/permission.go)
- [types/enum/resource.go](types/enum/resource.go)
- [web/src/components/FavoriteStar/FavoriteStar.tsx](web/src/components/FavoriteStar/FavoriteStar.tsx)

</details>



## Purpose and Scope

This document describes the authorization and Role-Based Access Control (RBAC) system in Harness Gitness. The system controls access to resources (spaces, repositories, pipelines, etc.) based on user identity, roles, and permissions. It covers the authorization architecture, permission checking mechanisms, principal types, membership management, and how authorization integrates with API controllers.

For information about authentication (verifying user identity), see [Authentication Flow](8.1). For details on specific resource types like repositories and spaces, see [Repository Management](3) and related sections.

---

## Authorization Architecture Overview

The Gitness authorization system is built around a central `Authorizer` interface that performs permission checks before allowing operations on protected resources. The system supports hierarchical resource organization (spaces containing repositories) with permission inheritance, role-based access control through memberships, and public access overrides.

### Authorization Component Interaction
```mermaid
graph TB
    subgraph "API Layer"
        [repo.Controller]
        [space.Controller]
        [OtherCtrls]
    end
    
    subgraph "Authorization Core"
        [authz.Authorizer]
        [authz.PermissionCache]
        [publicaccess.Service]
    end
    
    subgraph "Identity & Membership"
        [types.Principal]
        [store.MembershipStore]
        [store.PrincipalStore]
    end
    
    subgraph "Resource Hierarchy"
        [refcache.SpaceFinder]
        [refcache.RepoFinder]
        [store.SpaceStore]
        [store.RepoStore]
    end
    
    subgraph "Data Layer"
        [sqlx.DB]
    end
    
    [repo.Controller] --> [authz.Authorizer]
    [space.Controller] --> [authz.Authorizer]
    [OtherCtrls] --> [authz.Authorizer]
    
    [authz.Authorizer] --> [authz.PermissionCache]
    [authz.Authorizer] --> [publicaccess.Service]
    
    [authz.PermissionCache] --> [refcache.SpaceFinder]
    [authz.PermissionCache] --> [store.MembershipStore]
    
    [publicaccess.Service] --> [store.SpaceStore]
    [publicaccess.Service] --> [store.RepoStore]
    
    [store.MembershipStore] --> [sqlx.DB]
    [store.PrincipalStore] --> [sqlx.DB]
    [store.SpaceStore] --> [sqlx.DB]
    [store.RepoStore] --> [sqlx.DB]
    
    [refcache.SpaceFinder] --> [store.SpaceStore]
    [refcache.RepoFinder] --> [store.RepoStore]
```

**Sources:** [cmd/gitness/wire_gen.go:211-224](), [app/api/controller/repo/controller.go:88-89](), [app/api/controller/space/controller.go:83](), [app/store/database/wire.go:105-123]()

---

## Core Authorization Components

### Authorizer Interface

The `authz.Authorizer` is the central authorization interface used throughout the codebase. It provides permission checking capabilities for all protected resources. The authorizer is created during system initialization through Wire dependency injection and passed to all controllers.

**Sources:** [cmd/gitness/wire_gen.go:225](), [cmd/gitness/wire.go:53](), [cmd/gitness/wire.go:199]()

### Principal System

Principals represent authenticated entities in the system. There are three primary types defined in `enum.PrincipalType`:

| Principal Type | Description | Use Case |
|----------------|-------------|----------|
| **User** | Human users | Interactive operations via UI/API |
| **ServiceAccount** | Machine accounts scoped to a space/repo | Automation, CI/CD pipelines |
| **Service** | System-level service accounts | Internal operations (e.g., Gitspace service) |

**Sources:** [app/store/database.go:29-140](), [types/enum/resource.go:1-50]()

### Membership and Roles

The `store.MembershipStore` manages the relationship between principals and spaces. Memberships define which users have access to which spaces and with what roles. Roles are defined in `enum.MembershipRole`:

*   **Owner**: Full control over the space and its resources.
*   **Contributor**: Can modify resources (push code, edit pipelines).
*   **Reader**: Read-only access to resources.

**Sources:** [app/store/database.go:358-373](), [types/enum/membership_role.go:1-30]()

### Permission Enums

Permissions are granular actions that can be performed on resources, defined as `enum.Permission`.

| Resource Category | Permission Constants (Examples) |
|-------------------|--------------------------------|
| **Space** | `PermissionSpaceView`, `PermissionSpaceEdit`, `PermissionSpaceDelete` |
| **Repository** | `PermissionRepoView`, `PermissionRepoPush`, `PermissionRepoReview` |
| **Pipeline** | `PermissionPipelineExecute`, `PermissionPipelineEdit` |
| **Gitspace** | `PermissionGitspaceCreate`, `PermissionGitspaceUse` |
| **Artifacts** | `PermissionArtifactsUpload`, `PermissionArtifactsDownload` |

**Sources:** [types/enum/permission.go:20-158]()

---

## Authorization Enforcement Patterns

### Controller Access Checks

Controllers enforce authorization using helper methods like `getRepoCheckAccess` or `getSpaceCheckAuth`. These methods consolidate resource resolution and permission verification.

#### Repository Access Flow
```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Controller as "repo.Controller"
    participant Authorizer as "authz.Authorizer"
    participant RepoStore as "store.RepoStore"

    Client->>Controller: UpdateRepository(repoRef)
    Controller->>Controller: getRepoCheckAccess(ctx, repoRef, PermissionRepoEdit)
    Controller->>RepoStore: FindByRef(repoRef)
    RepoStore-->>Controller: Repository Object
    Controller->>Authorizer: Check(session, PermissionRepoEdit, ResourceRepo, repoID)
    Authorizer-->>Controller: Authorized
    Controller->>Controller: Execute Update
    Controller-->>Client: 200 OK
```

**Sources:** [app/api/controller/repo/controller.go:88-133](), [app/api/controller/repo/controller.go:185-230]()

### Implementation Example: Repository Controller

The `repo.Controller` requires an `authz.Authorizer` during initialization to protect its methods. It uses `refcache.RepoFinder` to resolve repository references before performing authorization checks.

```go
type Controller struct {
	// ... other fields
	authorizer authz.Authorizer
	repoStore  store.RepoStore
	repoFinder refcache.RepoFinder
	// ...
}
```

**Sources:** [app/api/controller/repo/controller.go:83-133](), [app/api/controller/repo/wire.go:56-105]()

---

## Resource Hierarchy and Inheritance

Gitness uses a hierarchical structure where permissions at a parent level (Space) can grant access to child resources (Repositories, Pipelines).

### Hierarchical Resource Model
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["User Alice"]
        ["Project X Space"]
        ["Source Code Repo"]
    end

    subgraph "Code Entity Space"
        [types.Principal]
        [types.Space]
        [types.Repository]
        [types.Membership]
    end

    ["User Alice"] --- [types.Principal]
    ["Project X Space"] --- [types.Space]
    ["Source Code Repo"] --- [types.Repository]
    
    [types.Principal] -- "has" --> [types.Membership]
    [types.Membership] -- "links to" --> [types.Space]
    [types.Space] -- "contains" --> [types.Repository]
```

**Sources:** [app/store/database.go:175-187](), [app/api/controller/repo/controller.go:83-133](), [app/store/database/wire.go:173-181]()

### Public Access Overrides

The `publicaccess.Service` provides a way to bypass standard RBAC for resources marked as public. If a repository is public, `PermissionRepoView` is granted even to unauthenticated users. The configuration `PublicResourceCreationEnabled` controls whether users can create such resources.

**Sources:** [app/api/controller/repo/controller.go:119](), [cmd/gitness/wire_gen.go:224](), [types/config.go:46]()

---

## Technical Data Flow: Authorization Check

When `authorizer.Check` is called, the following logic is typically executed:

1.  **System Admin Check**: If the principal is a system administrator, access is granted immediately.
2.  **Public Access Check**: If the resource is public and the requested permission is a "read" action (e.g., `PermissionRepoView`), access is granted.
3.  **Membership Resolution**: The `MembershipStore` is queried to find the principal's role in the resource's space (or parent spaces if `NestedSpacesEnabled` is true).
4.  **Role-Permission Mapping**: The system checks if the resolved role (Owner, Contributor, Reader) contains the requested `enum.Permission`.

**Sources:** [app/store/database.go:358-373](), [types/enum/permission.go:1-158](), [types/config.go:43](), [app/api/controller/space/controller.go:170-178]()

---

# Page: Data Access Layer

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/reposettings/controller.go](app/api/controller/reposettings/controller.go)
- [app/api/controller/reposettings/general_find_space.go](app/api/controller/reposettings/general_find_space.go)
- [app/api/controller/reposettings/general_update_space.go](app/api/controller/reposettings/general_update_space.go)
- [app/api/controller/reposettings/wire.go](app/api/controller/reposettings/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/handler/reposettings/general_find_space.go](app/api/handler/reposettings/general_find_space.go)
- [app/api/handler/reposettings/general_update_space.go](app/api/handler/reposettings/general_update_space.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/settings/general_space.go](app/services/settings/general_space.go)
- [app/services/settings/general_space_test.go](app/services/settings/general_space_test.go)
- [app/services/settings/service.go](app/services/settings/service.go)
- [app/services/settings/service_space.go](app/services/settings/service_space.go)
- [app/services/settings/settings.go](app/services/settings/settings.go)
- [app/services/settings/wire.go](app/services/settings/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/settings.go](app/store/database/settings.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [audit/audit.go](audit/audit.go)
- [audit/objects.go](audit/objects.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [registry/app/api/controller/pkg/generic/controller.go](registry/app/api/controller/pkg/generic/controller.go)
- [registry/app/api/controller/pkg/generic/wire.go](registry/app/api/controller/pkg/generic/wire.go)
- [registry/app/pkg/audit/artifact.go](registry/app/pkg/audit/artifact.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)

</details>



## Purpose and Scope

The Data Access Layer in Gitness provides a clean abstraction over database operations through the Repository pattern. It defines store interfaces for all major entities (repositories, spaces, pull requests, pipelines, etc.) and their implementations, along with a multi-layered caching system for performance optimization. This document covers the store interface definitions, database implementations, transaction management, and caching strategies.

For details, see [Store Interfaces and Implementations](#9.1), [Caching and Reference Resolution](#9.2), and [Audit Logging and Settings](#9.3).

---

## Store Interface Pattern and Repository Pattern

Gitness uses the Repository pattern to separate data access logic from business logic. All data access is performed through store interfaces defined in `app/store/database.go`, which are then implemented by concrete database implementations using `sqlx` and `squirrel` for query building.

### Core Architecture

```mermaid
graph TB
    subgraph "Business Layer"
        Controllers["Controllers<br/>(repo.Controller, space.Controller)"]
        Services["Services<br/>(pullreq.Service, gitspace.Service)"]
    end
    
    subgraph "Data Access Layer"
        StoreInterfaces["Store Interfaces<br/>app/store/database.go"]
        
        subgraph "Store Implementations"
            DatabaseStores["Database Stores<br/>app/store/database/*"]
            CacheStores["Cache Stores<br/>app/store/cache/*"]
        end
        
        Transactor["dbtx.Transactor<br/>Transaction Management"]
    end
    
    subgraph "Infrastructure"
        DB["sqlx.DB<br/>(PostgreSQL/SQLite)"]
        Redis["Redis UniversalClient<br/>(Optional Caching)"]
    end
    
    Controllers --> StoreInterfaces
    Services --> StoreInterfaces
    Controllers --> Transactor
    Services --> Transactor
    
    StoreInterfaces --> DatabaseStores
    StoreInterfaces --> CacheStores
    
    DatabaseStores --> DB
    CacheStores --> Redis
    Transactor --> DB
```

**Sources:** [app/store/database.go:28-28](), [app/api/controller/repo/controller.go:89-102](), [app/api/controller/space/controller.go:85-94]()

---

## Core Store Interfaces

The system defines store interfaces for all major entities. Each interface follows a consistent pattern with CRUD operations and query methods.

### Primary Store Entities and Types

| Entity Type | Store Interface | Definition | Implementation Provider |
| :--- | :--- | :--- | :--- |
| `Principal` | `PrincipalStore` | [app/store/database.go:30-140]() | [app/store/database/wire.go:126-128]() |
| `Repository` | `RepoStore` | [app/store/database.go:203-248]() | [app/store/database/wire.go:174-181]() |
| `Space` | `SpaceStore` | [app/store/database.go:175-201]() | [app/store/database/wire.go:165-171]() |
| `PullReq` | `PullReqStore` | [app/store/database.go:346-402]() | [app/store/database/wire.go:255-255]() |
| `GitspaceConfig` | `GitspaceConfigStore` | [app/store/database.go:618-644]() | [app/store/database/wire.go:236-243]() |

For details on implementations, see [Store Interfaces and Implementations](#9.1).

---

## Transaction Management and Migrations

The system uses a `Transactor` interface for managing database transactions across store operations. Controllers use the `dbtx` package to ensure atomicity. The database is initialized and migrated automatically on startup using the `ProvideDatabase` function.

### Database Initialization Flow

```mermaid
graph LR
    Wire["Wire Provider<br/>cmd/gitness/wire_gen.go"]
    ProvideDB["ProvideDatabase<br/>app/store/database/wire.go"]
    Connect["ConnectAndMigrate<br/>store/database/config.go"]
    Migrator["migrator (migrate.Migrate)<br/>app/store/database/wire.go"]
    
    Wire --> ProvideDB
    ProvideDB --> Connect
    Connect --> Migrator
```

**Sources:** [app/store/database/wire.go:105-123](), [app/store/database/wire.go:98-102](), [cmd/gitness/wire_gen.go:129-129]()

### Optimistic Locking Pattern

Many stores implement optimistic locking to prevent lost updates. This is handled at the controller level when updating entities that may have concurrent modifications, such as repositories or pull requests.

```go
// Example reference to Transactor usage in Repo Controller
type Controller struct {
    tx dbtx.Transactor
    repoStore store.RepoStore
    // ...
}
```

**Sources:** [app/api/controller/repo/controller.go:86-89](), [app/api/controller/space/controller.go:80-81]()

---

## Caching Architecture

The system implements a multi-layered caching architecture using both in-memory and Redis backends. The `refcache` package provides high-level "finders" that abstract the complexity of looking up entities by various references (IDs vs. Paths).

### Cache Flow and Entity Resolution

```mermaid
graph TB
    subgraph "API Layer"
        Request["HTTP Request<br/>repo_ref: 'space1/repo1'"]
    end
    
    subgraph "RefCache Layer"
        RepoFinder["RepoFinder.FindByRef()<br/>app/services/refcache/repo_finder.go"]
        SpacePathCache["SpacePathCache.Get()<br/>app/store/cache/space_path.go"]
    end
    
    subgraph "Cache Implementation"
        Redis["Redis[K, V]<br/>cache/redis_cache.go"]
        RepoIDCache["RepoIDCache<br/>ID -> RepositoryCore"]
    end
    
    subgraph "Database Layer"
        RepoStore["RepoStore.Find()<br/>app/store/database/repo.go"]
    end
    
    Request --> RepoFinder
    RepoFinder --> SpacePathCache
    RepoFinder --> RepoIDCache
    RepoIDCache --> Redis
    Redis -- "Miss" --> RepoStore
```

**Sources:** [app/api/controller/repo/controller.go:105-106](), [types/config.go:113-120](), [app/store/database/wire.go:166-170]()

### Key Caching Components

*   **`SpacePathCache`**: Essential for resolving hierarchical paths in a flat database structure. [app/store/database/wire.go:157-162]()
*   **`PrincipalInfoCache`**: Used to quickly fetch user details for display (e.g., in PR activity). [app/store/database/wire.go:138-142]()
*   **`LastCommitCache`**: Specialized cache for Git operations, configurable via `GITNESS_GIT_LAST_COMMIT_CACHE_MODE`. [types/config.go:113-120]()

For details, see [Caching and Reference Resolution](#9.2).

---

## Audit Logging and Settings

Gitness includes an audit subsystem for tracking resource changes and a hierarchical settings system for space and repository configuration.

*   **Audit Service**: Logs actions like `ActionCreated`, `ActionUpdated`, and `ActionDeleted` for resources like `ResourceTypeRepository` and `ResourceTypePullRequest`. [audit/audit.go:57-93]()
*   **Settings Store**: Manages per-resource configuration, provided via `ProvideSettingsStore`. [app/store/database/wire.go:68-68]()

For details, see [Audit Logging and Settings](#9.3).

---

## Child Pages

*   **[Store Interfaces and Implementations](#9.1)**: Detailed look at `RepoStore`, `SpaceStore`, and the database schema mapping. Covers `dbtx` and the migration system.
*   **[Caching and Reference Resolution](#9.2)**: Deep dive into `RepoFinder`, `SpaceFinder`, and the Redis/In-memory cache provider implementations.
*   **[Audit Logging and Settings](#9.3)**: Documentation for the `audit.Service` and the hierarchical settings system for repositories and spaces.

**Sources:** [app/store/database.go:15-26](), [app/store/database/wire.go:31-96](), [audit/audit.go:160-171]()

---

# Page: Store Interfaces and Implementations

# Store Interfaces and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/router/api.go](app/router/api.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)

</details>



## Purpose and Scope

This document describes the data access layer of Gitness, which follows the Repository Pattern to abstract database operations behind well-defined interfaces. These store interfaces provide a consistent API for all database operations, allowing the business logic layer to remain independent of the underlying persistence mechanism.

For information about caching and reference resolution built on top of these stores, see [Caching and Reference Resolution](9.2). For details on the overall data layer architecture, see [Data Access Layer](9).

## Overview

The Gitness data access layer is built on the Repository Pattern, where each domain entity (Space, Repository, Pull Request, etc.) has a corresponding store interface that defines all CRUD and query operations for that entity. These interfaces are defined in [app/store/database.go:28-1400]() and implemented by concrete database adapters in the `app/store/database` package.

Key characteristics:
- **Interface-based design**: All data access goes through well-defined interfaces [app/store/database.go:28-1400]().
- **Dependency Injection**: Store implementations are provided via Wire [cmd/gitness/wire.go:160-328]().
- **Transaction Support**: Stores participate in database transactions via the `dbtx` layer [app/store/database/repo.go:28-28]().
- **Secret Storage**: Sensitive data is managed via the `encrypt` package [cmd/gitness/wire_gen.go:136-136]().

**Sources**: [app/store/database.go:15-1400](), [cmd/gitness/wire_gen.go:1-250](), [app/store/database/repo.go:28-28]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Controllers & Services"
        RepoCtrl["repo.Controller"]
        SpaceCtrl["space.Controller"]
        PRSvc["pullreq.Service"]
        GitspaceSvc["gitspaceservice.Service"]
    end
    
    subgraph "Store Interfaces (app/store/database.go)"
        RepoStore["RepoStore"]
        SpaceStore["SpaceStore"]
        PullReqStore["PullReqStore"]
        GitspaceConfigStore["GitspaceConfigStore"]
        PrincipalStore["PrincipalStore"]
    end
    
    subgraph "Database Implementations (app/store/database/)"
        RepoStoreImpl["database.RepoStore"]
        SpaceStoreImpl["database.SpaceStore"]
        PullReqStoreImpl["database.PullReqStore"]
        PrincipalStoreImpl["database.PrincipalStore"]
    end
    
    subgraph "Database Layer"
        DB["*sqlx.DB (PostgreSQL/SQLite)"]
        Transactor["dbtx.Transactor"]
    end
    
    RepoCtrl --> RepoStore
    SpaceCtrl --> SpaceStore
    PRSvc --> PullReqStore
    
    RepoStore -.implements.- RepoStoreImpl
    SpaceStore -.implements.- SpaceStoreImpl
    PullReqStore -.implements.- PullReqStoreImpl
    
    RepoStoreImpl --> DB
    SpaceStoreImpl --> DB
    PullReqStoreImpl --> DB
    
    Transactor --> DB
```

**Diagram: Store Architecture** - Shows how controllers and services interact with store interfaces, which are implemented by concrete database adapters that connect to PostgreSQL or SQLite.

**Sources**: [app/store/database.go:28-140](), [cmd/gitness/wire_gen.go:186-220](), [app/api/controller/repo/controller.go:83-133]()

## Store Interface Categories

### Principal Management Stores

| Store Interface | Purpose | Key Methods |
|----------------|---------|-------------|
| `PrincipalStore` | Users, service accounts, and services | `Find()`, `FindByUID()`, `CreateUser()`, `CreateServiceAccount()` |
| `PrincipalInfoView` | Lightweight principal information lookup | `Find()`, `FindMany()` |

The `PrincipalStore` interface handles three types of principals defined in [app/store/database.go:29-140]():
- **Users**: Interactive human users [app/store/database.go:54-80]().
- **Service Accounts**: Non-interactive automation accounts [app/store/database.go:85-114]().
- **Services**: System-level service principals (e.g., "gitness-system") [app/store/database.go:120-139]().

**Sources**: [app/store/database.go:29-140](), [app/store/database.go:144-147]()

### Space and Repository Stores

| Store Interface | Purpose | Key Methods |
|----------------|---------|-------------|
| `SpaceStore` | Space hierarchy and metadata | `Find()`, `Create()`, `GetAncestors()`, `SoftDelete()` |
| `SpacePathStore` | Space path segments and resolution | `FindByPath()`, `FindPrimaryBySpaceID()`, `InsertSegment()` |
| `RepoStore` | Repository metadata and lifecycle | `Find()`, `Create()`, `UpdateOptLock()`, `SoftDelete()` |

The `RepoStore` implementation utilizes `sqlx.DB` and interacts with `SpacePathStore` for path resolution [app/store/database/repo.go:42-62](). Repository metadata is mapped from the `repository` internal struct to the public `types.Repository` [app/store/database/repo.go:64-102]().

**Sources**: [app/store/database.go:156-327](), [app/store/database/repo.go:42-62](), [types/repo.go:42-87]()

### Pull Request Stores

| Store Interface | Purpose | Key Methods |
|----------------|---------|-------------|
| `PullReqStore` | Pull request metadata and state | `Find()`, `FindByNumber()`, `UpdateOptLock()` |
| `PullReqActivityStore` | Timeline of PR activities | `Create()`, `List()`, `CountUnresolved()` |
| `PullReqReviewStore` | Review decisions | `Find()`, `Create()` |

**Sources**: [app/store/database.go:407-573]()

## Database Migration System

Gitness includes a robust database migration system that handles both SQLite and PostgreSQL.

- **Format**: Migrations are written as SQL files or Go-based migrations for complex data transformations [app/store/database/migrate/migrate_0151_migrate_artifacts.go:1-50]().
- **Initialization**: The database pool is initialized via the `database` package, which configures connection limits and drivers [store/database/pool/pool.go]().
- **Configuration**: The migration system is controlled via the `migrate.Controller` [app/api/controller/migrate/create_repo.go]().

**Sources**: [app/store/database/migrate/migrate.go](), [store/database/pool/pool.go](), [app/api/controller/migrate/create_repo.go]()

## Secret Storage and Encryption

Secrets (like CI variables or integration tokens) are encrypted before storage using the `encrypt` package.

- **Encrypter**: The `Encrypter` interface is used by services to handle sensitive data [types/config.go:123-126]().
- **Configuration**: The encryption key is provided via `GITNESS_ENCRYPTER_SECRET` [types/config.go:124-124]().
- **Usage**: Encrypted content is used in various stores, including secret storage and connector configurations [app/api/controller/secret/controller.go]().

**Sources**: [types/config.go:123-126](), [cmd/gitness/wire_gen.go:136-136]()

## Transaction Management (dbtx)

The `dbtx` layer provides transaction support, allowing multiple store operations to be wrapped in a single ACID transaction.

```mermaid
graph LR
    [Controller] -- "tx.WithTx(ctx, fn)" --> [Transactor]
    [Transactor] -- "Begin Tx" --> [DB]
    [Transactor] -- "Inject Tx into Context" --> [Store_A]
    [Transactor] -- "Inject Tx into Context" --> [Store_B]
    [Store_A] -- "Execute SQL" --> [DB]
    [Store_B] -- "Execute SQL" --> [DB]
```

**Diagram: Transaction Flow** - The Transactor manages the lifecycle of a database transaction across multiple stores.

### Usage in Code
Controllers access the transactor via dependency injection [app/api/controller/repo/controller.go:86-86](). A typical pattern involves wrapping multiple store calls in `c.tx.WithTx` to ensure atomicity, such as during repository creation where both the repository record and resource limits must be updated [app/api/controller/repo/create.go:121-153]().

Stores retrieve the current transaction or a standard accessor from the context using `dbtx.GetAccessor(ctx, s.db)` [app/store/database/repo.go:156-156]().

**Sources**: [app/api/controller/repo/controller.go:86-86](), [app/api/controller/repo/create.go:121-153](), [app/store/database/repo.go:156-156]()

## Optimistic Locking Pattern

Gitness uses optimistic locking to prevent lost updates in high-concurrency scenarios (e.g., two users updating a repository's metadata simultaneously).

- **Implementation**: Entities like `Repository` [types/repo.go:45-45]() include a `Version` field.
- **Store Logic**: The `UpdateOptLock` method performs an `UPDATE` where the `version` matches the known version. If 0 rows are affected, it indicates a concurrent modification [app/store/database.go:287-291]().

**Sources**: [app/store/database.go:287-291](), [types/repo.go:45-45]()

## Dependency Injection with Wire

The backend uses Google Wire to initialize the data access layer. The main wiring logic is in `cmd/gitness/wire.go`.

```mermaid
graph TD
    subgraph "cmd/gitness/wire.go"
        WireGen["Wire Provider Sets"]
    end
    
    subgraph "Store Providers"
        PR_Store["database.NewPrincipalStore"]
        Repo_Store["database.NewRepoStore"]
        Space_Store["database.NewSpaceStore"]
    end
    
    WireGen --> PR_Store
    WireGen --> Repo_Store
    WireGen --> Space_Store
    
    PR_Store --> PrincipalStoreImpl["app/store/database/principal.go"]
    Repo_Store --> RepoStoreImpl["app/store/database/repo.go"]
    Space_Store --> SpaceStoreImpl["app/store/database/space.go"]
```

**Diagram: Store Dependency Wiring** - Illustrates how Wire connects provider functions to concrete store implementations.

**Sources**: [cmd/gitness/wire.go:160-328](), [cmd/gitness/wire_gen.go:186-250](), [app/store/database/repo.go:42-54]()

## Store Method Conventions

| Method Pattern | Purpose | Example |
|---------------|---------|---------|
| `Find(ctx, id)` | Find by primary key | `repoStore.Find(ctx, 123)` [app/store/database/repo.go:139-141]() |
| `FindActiveByUID(ctx, parentID, uid)` | Find by unique identifier string (non-deleted) | `repoStore.FindActiveByUID(ctx, 1, "my-repo")` [app/store/database/repo.go:172-176]() |
| `Create(ctx, entity)` | Insert new record | `repoStore.Create(ctx, &repo)` [app/store/database/repo.go:229-230]() |
| `Update(ctx, entity)` | Update existing record | `repoStore.Update(ctx, &repo)` [app/store/database/repo.go:275-276]() |

**Sources**: [app/store/database.go:28-1400](), [app/store/database/repo.go:139-276]()

---

# Page: Caching and Reference Resolution

# Caching and Reference Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/codeowner.go](app/api/controller/pullreq/codeowner.go)
- [app/api/usererror/translate.go](app/api/usererror/translate.go)
- [app/api/usererror/usererror.go](app/api/usererror/usererror.go)
- [app/api/usererror/usererror_test.go](app/api/usererror/usererror_test.go)
- [app/services/codeowners/service.go](app/services/codeowners/service.go)
- [app/services/codeowners/service_test.go](app/services/codeowners/service_test.go)
- [errors/status.go](errors/status.go)
- [errors/status_test.go](errors/status_test.go)
- [git/api/commit.go](git/api/commit.go)
- [git/api/ref.go](git/api/ref.go)
- [git/api/rev.go](git/api/rev.go)
- [git/command/error.go](git/command/error.go)
- [git/command/error_test.go](git/command/error_test.go)
- [git/hook/refupdate.go](git/hook/refupdate.go)
- [git/push_remote.go](git/push_remote.go)
- [git/sharedrepo/sharedrepo.go](git/sharedrepo/sharedrepo.go)
- [registry/app/api/controller/mocks/registry_finder.go](registry/app/api/controller/mocks/registry_finder.go)
- [registry/app/services/refcache/reg_finder.go](registry/app/services/refcache/reg_finder.go)
- [registry/app/services/refcache/upstream_proxy_finder.go](registry/app/services/refcache/upstream_proxy_finder.go)
- [registry/app/services/refcache/wire.go](registry/app/services/refcache/wire.go)
- [registry/app/store/cache.go](registry/app/store/cache.go)
- [registry/app/store/cache/reg_uuid.go](registry/app/store/cache/reg_uuid.go)
- [registry/app/store/cache/upstream_proxy_registry_id.go](registry/app/store/cache/upstream_proxy_registry_id.go)
- [registry/app/store/cache/wire.go](registry/app/store/cache/wire.go)
- [types/codeowners.go](types/codeowners.go)
- [types/enum/codeowner_violation.go](types/enum/codeowner_violation.go)

</details>



## Purpose and Scope

This document describes the multi-layered caching system and reference resolution mechanisms used throughout the Harness Gitness platform. These systems optimize database access by caching frequently accessed entities (Repositories, Spaces, Registries) and their mappings, significantly reducing database load for read-heavy operations like Git push/pull, API authorization checks, and Artifact Registry lookups.

---

## Caching Architecture Overview

The caching system uses a **three-tier architecture** with coordinated cache eviction via PubSub. It supports both in-memory and Redis-backed implementations.

```mermaid
graph TB
    subgraph "Application Layer"
        Controller["Controllers<br/>(e.g., pullreq.Controller)"]
        Finder["Finders<br/>(e.g., refcache.SpaceFinder)"]
        Service["Services<br/>(e.g., codeowners.Service)"]
    end
    
    subgraph "Cache Layer"
        IDCache["ID Caches<br/>(RegistryIDCache)"]
        RefCache["Reference Caches<br/>(SpacePathCache, RegistryRootRefCache)"]
        GitCache["Git Operation Caches<br/>(Last Commit Cache)"]
    end
    
    subgraph "Eviction Coordination"
        Evictor["Cache Evictors<br/>(ProvideEvictorRegistryCore)"]
        PubSub["PubSub System<br/>(Redis/InMemory)"]
    end
    
    subgraph "Storage Layer"
        Store["Store Interfaces<br/>(RepoStore, RegistryRepository)"]
        DB["Database<br/>(PostgreSQL/SQLite)"]
    end
    
    Controller --> Finder
    Finder --> IDCache
    Finder --> RefCache
    Service --> Store
    
    IDCache --> Store
    RefCache --> Store
    
    Store --> DB
    
    Evictor --> IDCache
    Evictor --> RefCache
    
    PubSub --> Evictor
    
    Store -.->|"Publish eviction"| PubSub
```

**Sources:** [registry/app/store/cache/wire.go:43-49](), [registry/app/services/refcache/reg_finder.go:46-54](), [app/services/codeowners/service.go:129-135]()

---

## Cache Types and Implementations

### Registry Caches
The Artifact Registry utilizes specific durations and eviction topics for its metadata. It maps UUIDs and Path-based references to internal numeric IDs to facilitate fast joins and lookups.

| Cache Name | Duration | Evictor Topic | File |
|------------|----------|---------------|------|
| `RegistryIDCache` | 15m | `reg-core-update` | [registry/app/store/cache/wire.go:31,51-57]() |
| `RegistryUUIDToIDCache` | 60m | `reg-core-update` | [registry/app/store/cache/wire.go:32,67-73]() |
| `RegistryRootRefCache` | 15m | `reg-core-update` | [registry/app/store/cache/wire.go:59-65]() |
| `UpstreamProxyCache` | 15m | `upstream-proxy-update` | [registry/app/store/cache/wire.go:33,75-81]() |

### Git Operation Caching
Gitness caches specific Git-related metadata that is expensive to compute, such as `CODEOWNERS` evaluation and commit divergence.

- **CODEOWNERS Cache**: The `codeowners.Service` parses and evaluates ownership rules. It uses the `FileSHA` of the `CODEOWNERS` file to ensure the evaluation is consistent with the specific version of the repository [app/services/codeowners/service.go:143-146]().
- **Ref Updates**: The `RefUpdater` uses an internal state machine (`stateInit` -> `statePre` -> `stateUpdate` -> `statePost`) to manage reference changes, incorporating optimistic locking by verifying the old SHA matches the current state before updating [git/hook/refupdate.go:58-91, 237-248]().

**Sources:** [registry/app/store/cache/wire.go:30-41](), [app/services/codeowners/service.go:205-227](), [git/hook/refupdate.go:212-261]()

---

## Reference Resolution System

The **Finder pattern** provides a unified interface for resolving string references (paths, identifiers, UIDs) to entity objects, orchestrating lookups across multiple cache layers.

### Registry Reference Resolution
`RegistryFinder` handles resolution for artifact registries, supporting lookup by ID, UUID, and Root Reference (space path + registry identifier).

```mermaid
sequenceDiagram
    participant App as Registry Controller
    participant Finder as RegistryFinder
    participant SpaceCache as SpaceFinder
    participant RefCache as RegistryRootRefCache
    participant IDCache as RegistryIDCache

    App->>Finder: FindByRootRef("org/project", "docker-reg")
    Finder->>SpaceCache: FindByRef("org/project")
    SpaceCache-->>Finder: SpaceID: 101
    Finder->>RefCache: Get({RootParentID: 101, Identifier: "docker-reg"})
    RefCache-->>Finder: RegistryID: 999
    Finder->>IDCache: Get(999)
    IDCache-->>Finder: *types.Registry
    Finder-->>App: Result
```

- **Soft Delete Filtering**: The `RegistryFinder` applies filters (`DeleteFilterExcludeDeleted`, `DeleteFilterOnlyDeleted`) after cache retrieval to ensure the caller's visibility requirements are met [registry/app/services/refcache/reg_finder.go:134-148]().

**Sources:** [registry/app/services/refcache/reg_finder.go:100-128](), [registry/app/services/refcache/reg_finder.go:88-98]()

---

## Cache Eviction and State Changes

### Evictor Pattern
Evictors subscribe to PubSub topics and invalidate cache entries across all instances when an entity is modified.

- **Registry Eviction**: When a registry is updated via `RegistryFinder.Update`, it calls `MarkChanged`, which triggers the evictor and also invalidates the associated `UpstreamProxyCache` to prevent stale proxy configurations [registry/app/services/refcache/reg_finder.go:76-86, 151-157]().
- **Shared Repository Clean-up**: Temporary bare repositories used for Git operations are managed via `SharedRepo`, which ensures temporary paths are removed upon closing, preventing "cache leakage" in the filesystem [git/sharedrepo/sharedrepo.go:75-81]().

### Error Translation in Reference Resolution
If a reference cannot be resolved, the system translates internal store/git errors into user-facing HTTP errors. For example, `store.ErrResourceNotFound` becomes `http.StatusNotFound` [app/api/usererror/translate.go:71-72]().

**Sources:** [registry/app/services/refcache/reg_finder.go:76-86](), [app/api/usererror/translate.go:36-50](), [git/sharedrepo/sharedrepo.go:49-73]()

---

## Download Count Caching

The registry system employs an `ExtendedCache` for tracking download statistics. These caches use Redis to handle high-frequency updates and batch retrievals.

| Cache Interface | Entity | Key |
|-----------------|--------|-----|
| `DownloadCountRegistryCache` | Registry Stats | `int64` (RegistryID) |
| `DownloadCountImageCache` | Image Stats | `int64` (ImageID) |
| `DownloadCountArtifactCache` | Artifact Stats | `int64` (ArtifactID) |
| `DownloadCountManifestCache` | Manifest Stats | `string` (Digest) |

**Sources:** [registry/app/store/cache/wire.go:83-109](), [registry/app/services/refcache/wire.go:54-61]()

---

## Initialization and Dependency Injection

The caching layer is wired using Google Wire. Caches are injected into Finders, which are then injected into Controllers and Services.

- **Registry Finder Wiring**: `ProvideRegistryFinder` combines the repository, multiple cache layers (ID, UUID, RootRef), and the `SpaceFinder` [registry/app/services/refcache/wire.go:26-44]().
- **Upstream Proxy Finder**: Specifically manages the lifecycle of upstream configurations, ensuring they are evicted when the parent registry changes [registry/app/services/refcache/wire.go:46-52]().

**Sources:** [registry/app/services/refcache/wire.go:63-67](), [registry/app/store/cache/wire.go:111-122]()

---

# Page: Audit Logging and Settings

# Audit Logging and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/reposettings/controller.go](app/api/controller/reposettings/controller.go)
- [app/api/controller/reposettings/general_find_space.go](app/api/controller/reposettings/general_find_space.go)
- [app/api/controller/reposettings/general_update_space.go](app/api/controller/reposettings/general_update_space.go)
- [app/api/controller/reposettings/wire.go](app/api/controller/reposettings/wire.go)
- [app/api/handler/reposettings/general_find_space.go](app/api/handler/reposettings/general_find_space.go)
- [app/api/handler/reposettings/general_update_space.go](app/api/handler/reposettings/general_update_space.go)
- [app/services/repo/reposize.go](app/services/repo/reposize.go)
- [app/services/settings/general_space.go](app/services/settings/general_space.go)
- [app/services/settings/general_space_test.go](app/services/settings/general_space_test.go)
- [app/services/settings/service.go](app/services/settings/service.go)
- [app/services/settings/service_space.go](app/services/settings/service_space.go)
- [app/services/settings/settings.go](app/services/settings/settings.go)
- [app/services/settings/wire.go](app/services/settings/wire.go)
- [app/services/usage/config.go](app/services/usage/config.go)
- [app/services/usage/event_handlers.go](app/services/usage/event_handlers.go)
- [app/services/usage/io.go](app/services/usage/io.go)
- [app/services/usage/io_test.go](app/services/usage/io_test.go)
- [app/services/usage/middleware.go](app/services/usage/middleware.go)
- [app/services/usage/middleware_int_test.go](app/services/usage/middleware_int_test.go)
- [app/services/usage/middleware_test.go](app/services/usage/middleware_test.go)
- [app/services/usage/mocks.go](app/services/usage/mocks.go)
- [app/services/usage/usage.go](app/services/usage/usage.go)
- [app/services/usage/usage_test.go](app/services/usage/usage_test.go)
- [app/services/usage/wire.go](app/services/usage/wire.go)
- [app/store/database/settings.go](app/store/database/settings.go)
- [app/store/database/usage_metrics.go](app/store/database/usage_metrics.go)
- [audit/audit.go](audit/audit.go)
- [audit/objects.go](audit/objects.go)
- [events/metrics.go](events/metrics.go)
- [events/reader.go](events/reader.go)
- [events/system.go](events/system.go)
- [events/wire.go](events/wire.go)
- [mocks/pullreq/stub.go](mocks/pullreq/stub.go)
- [registry/app/api/controller/pkg/generic/controller.go](registry/app/api/controller/pkg/generic/controller.go)
- [registry/app/api/controller/pkg/generic/wire.go](registry/app/api/controller/pkg/generic/wire.go)
- [registry/app/pkg/audit/artifact.go](registry/app/pkg/audit/artifact.go)
- [stream/error.go](stream/error.go)
- [stream/redis_consumer.go](stream/redis_consumer.go)
- [types/usage_metric.go](types/usage_metric.go)

</details>



This page documents the systems responsible for compliance tracking (Audit), hierarchical configuration (Settings), and resource consumption monitoring (Usage Tracking) within Harness Gitness.

## 1. Audit Logging Service

The audit service provides a centralized mechanism for tracking administrative and state-changing actions across the platform. It is designed for compliance, allowing administrators to see who did what, when, and where.

### 1.1 Core Components and Data Model

The audit system is built around the `audit.Event` object, which captures the context of a change.

*   **`audit.Event`**: The primary data structure containing the actor (`types.Principal`), the target `Resource`, the `Action` performed, and optional `DiffObject` for state comparison [audit/audit.go:160-171]().
*   **`audit.Resource`**: Defines the entity being acted upon (e.g., repository, branch_rule, registry) [audit/audit.go:78-93]().
*   **`audit.Action`**: Standardized verbs like `created`, `updated`, `deleted`, `uploaded`, `downloaded`, `bypassed`, and `forcePush` [audit/audit.go:57-65]().

### 1.2 Audit Flow Diagram

The following diagram illustrates how controllers and specialized package handlers interact with the `audit.Service` to record events.

**Audit Event Submission Flow**
```mermaid
graph TD
    subgraph "Controllers / Services"
        A["registry.pkg.audit.LogArtifactUpload"] 
        B["reposettings.Controller"]
    end

    subgraph "Audit Service Layer"
        C["audit.Service (Interface)"]
        D["audit.Log()"]
        E["audit.NewResource()"]
    end

    subgraph "Data Entities"
        F["audit.Event"]
        G["audit.DiffObject"]
    end

    A -- "LogArtifactUpload" --> D
    B -- "UpdateSettings" --> D
    D --> E
    E --> F
    D -- "WithOldObject / WithNewObject" --> G
    G --> F
    F --> H[("Audit Store / External Log")]
```
Sources: [audit/audit.go:124-135](), [audit/audit.go:195-202](), [registry/app/pkg/audit/artifact.go:42-50](), [app/api/controller/reposettings/controller.go:32-38]()

### 1.3 Specialized Audit Objects
To ensure consistent logging, Gitness uses specialized "Audit Objects" that wrap internal types to provide a stable schema for audit logs, such as `RepositoryObject`, `PullRequestObject`, `CommitObject`, and `RegistryUpstreamProxyConfigObject` [audit/objects.go:26-92]().

## 2. Settings System

The settings system manages configuration values at different levels: **System**, **Space**, and **Repository**. It supports hierarchical overrides and type-safe access.

### 2.1 Settings Storage and Scope
Settings are stored in the `settings` table, indexed by a combination of scope and key [app/store/database/settings.go:48-54]().

| Scope | Description | Code Entity |
| :--- | :--- | :--- |
| **System** | Global defaults for the entire instance. | `enum.SettingsScopeSystem` |
| **Space** | Config applied to a namespace and its children. | `enum.SettingsScopeSpace` |
| **Repo** | Configuration specific to a single repository. | `enum.SettingsScopeRepo` |

Sources: [app/store/database/settings.go:76-83](), [app/services/settings/general_space_test.go:108-113]()

### 2.2 Key Configuration Constants
Standard keys used throughout the system are defined in the settings service:
*   `KeySecretScanningEnabled`: Boolean to toggle push-time scanning [app/services/settings/settings.go:21]().
*   `KeyFileSizeLimit`: Max size for Git blobs, defaults to 100MB [app/services/settings/settings.go:23-24]().
*   `KeyAutoMergeEnabled`: Toggle for PR auto-merge functionality [app/services/settings/settings.go:31]().
*   `DefaultBranchKey`: Configuration for the default branch name (e.g., "main") [app/services/settings/settings.go:33-34]().

### 2.3 Implementation Details
The `SettingsStore` provides `Upsert` and `Find` methods that handle JSON serialization of values [app/store/database/settings.go:153-158](). The `reposettings.Controller` acts as the API entry point for modifying these values, performing authorization checks via `apiauth.CheckRepo` or `apiauth.CheckSpaceScope` before allowing changes [app/api/controller/reposettings/controller.go:58-105]().

## 3. Usage Tracking Service

The usage service monitors resource consumption, specifically bandwidth (ingress/egress), storage (Git and LFS), and activity (pushes).

### 3.1 Usage Mediator Architecture
To prevent database bottlenecks, usage metrics are not written synchronously. Instead, the `usage.Mediator` uses an internal queue (`chan Metric`) and a flushing mechanism [app/services/usage/usage.go:67-78]().

**Usage Metric Aggregation**
```mermaid
sequenceDiagram
    participant P as "Git/Registry Service"
    participant M as "usage.Mediator"
    participant C as "Internal Cache (Map)"
    participant S as "usage.MetricStore"

    P->>M: Send(Metric)
    M->>M: Push to queue (chan)
    Note over M: Start() loop reads queue
    M->>C: Aggregate (Bandwidth.In/Out += val)
    
    loop Every FlushInterval
        M->>C: Drain Cache
        M->>S: Upsert(metrics[])
    end
```
Sources: [app/services/usage/usage.go:88-100](), [app/services/usage/usage.go:102-139](), [app/services/usage/usage.go:142-151]()

### 3.2 Metric Types
The system tracks several specific fields in the `usage.Metric` struct:
*   `Bandwidth.Out` / `Bandwidth.In`: Network traffic [app/services/usage/usage.go:33-36]().
*   `StorageTotal`: Total repository size on disk [app/services/usage/usage.go:42]().
*   `LFSStorageTotal`: Size of Large File Storage objects [app/services/usage/usage.go:43]().
*   `Pushes`: Count of Git push operations [app/services/usage/usage.go:44]().

### 3.3 Event-Driven Usage Tracking
The usage service integrates with the global event system. It uses `events.ReaderFactory` to launch readers that listen for repository events (like `Pushed`) to increment activity counters automatically [app/services/usage/usage_test.go:116-119](). The underlying transport for these events can be either `ModeInMemory` or `ModeRedis` [events/wire.go:47-54]().

**Event to Usage Mapping**
```mermaid
graph LR
    subgraph "Event System"
        RE["repo.PushedPayload"]
        RC["repo.CreatedPayload"]
        EC["events.RedisConsumer"]
    end

    subgraph "Usage Service"
        UM["usage.Mediator"]
        UH["usage.RegisterEventListeners"]
    end

    EC -- "Message" --> UH
    UH -- "Metric{Pushes: 1}" --> UM
    RE -- "Published to" --> EC
    RC -- "Published to" --> EC
```
Sources: [app/services/usage/usage_test.go:138-158](), [events/reader.go:170-175](), [stream/redis_consumer.go:31-45]()

## 4. Integration Summary

The following table maps system features to their implementation components:

| Component | Service Class | Store Class | Key Files |
| :--- | :--- | :--- | :--- |
| **Audit** | `audit.Noop` (or impl) | N/A | [audit/audit.go](), [audit/objects.go]() |
| **Settings** | `settings.Service` | `database.SettingsStore` | [app/services/settings/settings.go](), [app/store/database/settings.go]() |
| **Usage** | `usage.Mediator` | `database.UsageMetricStore` | [app/services/usage/usage.go](), [app/store/database/usage_metrics.go]() |

Sources: [app/services/usage/wire.go:34-41](), [app/api/controller/reposettings/controller.go:32-38](), [app/store/database/settings.go:33-40](), [app/services/settings/wire.go:24-28]()

---

# Page: Git Engine

# Git Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/execution/create.go](app/api/controller/execution/create.go)
- [app/api/controller/githook/controller.go](app/api/controller/githook/controller.go)
- [app/api/controller/githook/extender.go](app/api/controller/githook/extender.go)
- [app/api/controller/githook/git.go](app/api/controller/githook/git.go)
- [app/api/controller/githook/post_receive.go](app/api/controller/githook/post_receive.go)
- [app/api/controller/githook/pre_receive.go](app/api/controller/githook/pre_receive.go)
- [app/api/controller/githook/pre_receive_process.go](app/api/controller/githook/pre_receive_process.go)
- [app/api/controller/githook/pre_receive_scan_secrets.go](app/api/controller/githook/pre_receive_scan_secrets.go)
- [app/api/controller/githook/print.go](app/api/controller/githook/print.go)
- [app/api/controller/githook/update.go](app/api/controller/githook/update.go)
- [app/api/controller/githook/wire.go](app/api/controller/githook/wire.go)
- [app/api/controller/repo/list_commit_tags.go](app/api/controller/repo/list_commit_tags.go)
- [app/api/controller/util.go](app/api/controller/util.go)
- [app/services/protection/rule_push.go](app/services/protection/rule_push.go)
- [app/services/protection/set_push.go](app/services/protection/set_push.go)
- [app/services/protection/verify_push.go](app/services/protection/verify_push.go)
- [git/api/blob.go](git/api/blob.go)
- [git/api/branch.go](git/api/branch.go)
- [git/api/cat-file.go](git/api/cat-file.go)
- [git/api/last_commit_cache.go](git/api/last_commit_cache.go)
- [git/api/service_pack.go](git/api/service_pack.go)
- [git/api/submodule.go](git/api/submodule.go)
- [git/api/tag.go](git/api/tag.go)
- [git/blob.go](git/blob.go)
- [git/command/builder.go](git/command/builder.go)
- [git/command/command.go](git/command/command.go)
- [git/command/option.go](git/command/option.go)
- [git/command/parser.go](git/command/parser.go)
- [git/command/parser_test.go](git/command/parser_test.go)
- [git/commit.go](git/commit.go)
- [git/hook/cli_core.go](git/hook/cli_core.go)
- [git/interface.go](git/interface.go)
- [git/mapping.go](git/mapping.go)
- [git/parser/lfs_pointers.go](git/parser/lfs_pointers.go)
- [git/parser/raw_object.go](git/parser/raw_object.go)
- [git/parser/raw_object_test.go](git/parser/raw_object_test.go)
- [git/pre_receive_pre_processor.go](git/pre_receive_pre_processor.go)
- [types/git.go](types/git.go)

</details>



The Git Engine is the core subsystem responsible for abstracting all interactions with the underlying Git binary and repository storage. It provides a clean, type-safe Go interface for high-level repository operations while managing the complexities of process execution, argument sanitization, and raw Git object parsing.

The engine is architected in layers, moving from high-level domain services to low-level command builders that interface directly with the `git` executable.

## Architecture Overview

The Git Engine follows a layered approach to isolate the rest of the application from Git's CLI-heavy nature:

1.  **Service Layer (`git.Service`)**: The entry point for the application. It handles parameter mapping and repository path resolution.
2.  **API Layer (`api.Git`)**: Implements specific Git logic (e.g., listing commits, creating tags) by combining multiple low-level Git commands [git/commit.go:92-110]().
3.  **Command Layer (`command.Command`)**: A robust builder pattern for executing Git commands. It handles argument validation and prevents command injection [git/command/command.go:36-62]().
4.  **Parser Layer (`parser`)**: Responsible for turning raw Git output (like `cat-file` or `diff` streams) into structured Go types [git/api/cat-file.go:233-241]().

### Component Relationship

The following diagram illustrates how a high-level request (like fetching a commit) flows through the system entities.

**Git Operation Flow**
```mermaid
graph TD
    subgraph "Controller Space"
        C["app/api/controller/repo/GetCommit"]
    end

    subgraph "Service Space"
        S["git.Service.GetCommit"]
        M["git.mapCommit"]
    end

    subgraph "API Space"
        A["api.Git.GetCommitFromRev"]
        CF["api.CatFileBatch"]
    end

    subgraph "Command Space"
        CB["command.New('cat-file')"]
        CR["command.Command.Run"]
    end

    C --> S
    S --> A
    A --> CF
    CF --> CB
    CB --> CR
    CR -- "Executes" --> GIT["/usr/bin/git"]
    A -- "Raw Bytes" --> P["git/parser.Object"]
    P --> M
    M --> S
```
Sources: [git/commit.go:92-110](), [git/api/cat-file.go:44-49](), [git/command/command.go:129-143]()

## Command Execution and Safety

All Git operations are executed via the `command` package. This package enforces security and correctness by using a `builder` that knows which flags are valid for specific Git sub-commands [git/command/builder.go:46-290]().

*   **Argument Validation**: Prevents malicious positional arguments (e.g., arguments starting with `-` that could be interpreted as flags) [git/command/builder.go:55-68]().
*   **Environment Management**: Injects necessary environment variables like `GIT_CONFIG_COUNT` for operation-specific configurations [git/command/command.go:64-70]().
*   **Process Lifecycle**: Manages `stdin/stdout` pipes and ensures processes are killed if the context is cancelled [git/command/command.go:166-176]().

Sources: [git/command/command.go:75-84](), [git/command/builder.go:25-30]()

## Core Abstractions

### Git Interface and Operations
The `git.Interface` defines the full contract for Git operations, including repository management, content browsing (trees, blobs, submodules), and history traversal [git/interface.go:24-133](). It also includes specialized services for diffing, merging, and revert operations [git/interface.go:96-113]().

For details, see [Git Interface and Operations](#10.1).

### Shared Repository Pattern
For operations that require a temporary workspace (like merges or complex commits), the engine uses the `SharedRepo` pattern. This creates a temporary bare repository that uses the source repository as an "alternate" object store to avoid expensive data copying.

*   **Alternates**: Uses `objects/info/alternates` to link to the source repo.
*   **Index Management**: Supports reading/writing to a temporary Git index without touching the main repository.

### Git Hooks and Protection
Gitness enforces policies at the Git protocol level using `pre-receive` and `post-receive` hooks. The `githook.Controller` manages these hooks, performing critical checks such as:
*   **Secret Scanning**: Using `scanSecrets` to detect sensitive data in incoming commits [app/api/controller/githook/pre_receive_scan_secrets.go:36-64]().
*   **Object Processing**: Validating file size limits and committer identity matching via `processObjects` [app/api/controller/githook/pre_receive_process.go:31-42]().
*   **Branch Protection**: Enforcing rules before references are updated [app/api/controller/githook/pre_receive.go:163-171]().

For details, see [Git Hooks and Push Protection](#10.2).

## Data Mapping

The engine maintains a strict separation between internal Git types and the API types used by the rest of the application. The `mapping.go` file contains the logic to convert between `api` types and the `git` package types [git/mapping.go:1-242]().

| Internal Type | API Type | Purpose |
| :--- | :--- | :--- |
| `git.Commit` | `types.Commit` | Represents a Git commit with Author/Committer info [git/commit.go:46-56](), [types/git.go:92-104]() |
| `git.Signature` | `types.Signature` | Identity and timestamp for Git actors [git/commit.go:62-65](), [types/git.go:129-132]() |
| `sha.SHA` | `sha.SHA` | Type-safe wrapper for 40-character hex strings [git/sha/sha.go]() |

**Entity Relationship: Code to Logic**
```mermaid
classDiagram
    class GitInterface {
        <<interface>>
        +GetCommit()
        +Diff()
        +Merge()
        +ScanSecrets()
    }
    class GithookController {
        +PreReceive()
        +PostReceive()
        +processObjects()
        +scanSecrets()
    }
    class RestrictedGIT {
        <<interface>>
        +IsAncestor()
        +ScanSecrets()
        +ProcessPreReceiveObjects()
    }
    class CommandBuilder {
        +New(name)
        +Run(ctx)
    }

    GithookController --> RestrictedGIT : uses for quarantine data
    GitInterface <|.. GitService : implements
    GitService --> CommandBuilder : uses
    GithookController --> GitReporter : reports events
```
Sources: [git/interface.go:24-133](), [app/api/controller/githook/controller.go:47-67](), [app/api/controller/githook/git.go:29-41](), [git/commit.go:92-110]()

---

# Page: Git Interface and Operations

# Git Interface and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/execution/create.go](app/api/controller/execution/create.go)
- [app/api/controller/githook/controller.go](app/api/controller/githook/controller.go)
- [app/api/controller/githook/extender.go](app/api/controller/githook/extender.go)
- [app/api/controller/githook/git.go](app/api/controller/githook/git.go)
- [app/api/controller/githook/post_receive.go](app/api/controller/githook/post_receive.go)
- [app/api/controller/githook/pre_receive.go](app/api/controller/githook/pre_receive.go)
- [app/api/controller/githook/pre_receive_process.go](app/api/controller/githook/pre_receive_process.go)
- [app/api/controller/githook/pre_receive_scan_secrets.go](app/api/controller/githook/pre_receive_scan_secrets.go)
- [app/api/controller/githook/print.go](app/api/controller/githook/print.go)
- [app/api/controller/githook/update.go](app/api/controller/githook/update.go)
- [app/api/controller/githook/wire.go](app/api/controller/githook/wire.go)
- [app/api/controller/repo/commit.go](app/api/controller/repo/commit.go)
- [app/api/controller/repo/commit_test.go](app/api/controller/repo/commit_test.go)
- [app/api/controller/repo/create_branch.go](app/api/controller/repo/create_branch.go)
- [app/api/controller/repo/create_commit_tag.go](app/api/controller/repo/create_commit_tag.go)
- [app/api/controller/repo/delete_branch.go](app/api/controller/repo/delete_branch.go)
- [app/api/controller/repo/list_commit_tags.go](app/api/controller/repo/list_commit_tags.go)
- [app/api/controller/repo/purge.go](app/api/controller/repo/purge.go)
- [app/api/controller/repo/restore.go](app/api/controller/repo/restore.go)
- [app/api/controller/repo/soft_delete.go](app/api/controller/repo/soft_delete.go)
- [app/api/controller/space/restore.go](app/api/controller/space/restore.go)
- [app/api/controller/util.go](app/api/controller/util.go)
- [app/api/handler/repo/delete_branch.go](app/api/handler/repo/delete_branch.go)
- [app/api/handler/repo/linked_sync.go](app/api/handler/repo/linked_sync.go)
- [app/api/handler/repo/summary.go](app/api/handler/repo/summary.go)
- [app/api/openapi/rules.go](app/api/openapi/rules.go)
- [app/api/request/rule.go](app/api/request/rule.go)
- [app/services/protection/rule_push.go](app/services/protection/rule_push.go)
- [app/services/protection/set_push.go](app/services/protection/set_push.go)
- [app/services/protection/verify_push.go](app/services/protection/verify_push.go)
- [git/api/blob.go](git/api/blob.go)
- [git/api/branch.go](git/api/branch.go)
- [git/api/cat-file.go](git/api/cat-file.go)
- [git/api/diff.go](git/api/diff.go)
- [git/api/last_commit_cache.go](git/api/last_commit_cache.go)
- [git/api/repo.go](git/api/repo.go)
- [git/api/repo_test.go](git/api/repo_test.go)
- [git/api/service_pack.go](git/api/service_pack.go)
- [git/api/submodule.go](git/api/submodule.go)
- [git/api/tag.go](git/api/tag.go)
- [git/blob.go](git/blob.go)
- [git/branch.go](git/branch.go)
- [git/command/builder.go](git/command/builder.go)
- [git/command/command.go](git/command/command.go)
- [git/command/option.go](git/command/option.go)
- [git/command/parser.go](git/command/parser.go)
- [git/command/parser_test.go](git/command/parser_test.go)
- [git/commit.go](git/commit.go)
- [git/diff.go](git/diff.go)
- [git/enum/ref.go](git/enum/ref.go)
- [git/hook/cli_core.go](git/hook/cli_core.go)
- [git/interface.go](git/interface.go)
- [git/mapping.go](git/mapping.go)
- [git/merge.go](git/merge.go)
- [git/merge/check.go](git/merge/check.go)
- [git/merge/merge.go](git/merge/merge.go)
- [git/operations.go](git/operations.go)
- [git/parser/diff_cut.go](git/parser/diff_cut.go)
- [git/parser/diff_cut_test.go](git/parser/diff_cut_test.go)
- [git/parser/errors.go](git/parser/errors.go)
- [git/parser/hunk.go](git/parser/hunk.go)
- [git/parser/lfs_pointers.go](git/parser/lfs_pointers.go)
- [git/parser/raw_object.go](git/parser/raw_object.go)
- [git/parser/raw_object_test.go](git/parser/raw_object_test.go)
- [git/parser/reference_list.go](git/parser/reference_list.go)
- [git/parser/reference_list_test.go](git/parser/reference_list_test.go)
- [git/pre_receive_pre_processor.go](git/pre_receive_pre_processor.go)
- [git/ref.go](git/ref.go)
- [git/repo.go](git/repo.go)
- [git/scan_secrets.go](git/scan_secrets.go)
- [git/service.go](git/service.go)
- [git/sharedrepo/remote.go](git/sharedrepo/remote.go)
- [git/tag.go](git/tag.go)
- [git/tempdir/file.go](git/tempdir/file.go)
- [types/commit.go](types/commit.go)
- [types/enum/rule.go](types/enum/rule.go)
- [types/git.go](types/git.go)

</details>



The Git Engine in Gitness provides a high-level abstraction for interacting with Git repositories. It separates the business logic of repository management from the low-level Git command execution, supporting operations like branch/tag management, complex commits, merges, and secret scanning.

## Git Interface Abstraction

The system interacts with Git through the `git.Interface` (defined in `git/interface.go`), which is implemented by the `git.Service`. This abstraction ensures that the rest of the application does not need to know the specifics of how Git commands are constructed or executed.

### Key Components

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `git.Interface` | [git/interface.go:24-133]() | Defines the full contract for Git operations (Blobs, Commits, Diffs, Merges, etc.). |
| `git.Service` | [git/service.go:37-64]() | The primary implementation of the Git interface, managing repository roots and the hook client factory. |
| `git.api.Git` | [git/api/repo.go:32-40]() | Low-level wrapper that executes raw Git commands and parses their output. |
| `command.Builder` | [git/command/builder.go:34-45]() | A fluent API for building Git commands with flags, arguments, and environment variables. |

### Data Flow: API to Git Engine
The following diagram illustrates how a request to commit files moves from the API controller through the Git abstraction layer down to the command execution.

**Commit Files Flow**
```mermaid
graph TD
    subgraph "app/api/controller/repo"
        A["CommitFiles()"] -- "Sanitize & Verify Rules" --> B["CreateRPCAPIContentWriteParams()"]
    end

    subgraph "git/Service"
        B -- "git.CommitFilesParams" --> C["CommitFiles()"]
        C -- "sharedrepo.Run()" --> D["sharedrepo.SharedRepo"]
    end

    subgraph "git/command"
        D -- "WriteTree/CommitTree" --> E["command.Builder"]
        E -- "Run()" --> F["Git Binary Execution"]
    end
```
Sources: [app/api/controller/repo/commit.go:109-214](), [git/operations.go:96-161](), [git/command/builder.go:34-50]()

## Shared Repository Pattern

For operations that require a temporary workspace (like complex commits involving multiple file actions or merges), Gitness uses the `sharedrepo` pattern. This avoids the overhead of a full `git clone` by using Git's "alternates" mechanism.

- **Initialization**: A new bare repository is created in a temporary directory.
- **Alternates**: The `objects/info/alternates` file is pointed to the source repository's object store, allowing the temporary repo to "see" all existing objects without copying them.
- **Operations**: Files are added to the index, trees are written, and commits are created within this temporary context [git/operations.go:161-195]().
- **Safety**: The `sharedrepo.Run` function handles the lifecycle, including setting the index and ensuring cleanup after execution.

Sources: [git/operations.go:161-190](), [git/merge.go:210-220]()

## Supported Git Operations

### Commits and File Operations
The `CommitFiles` operation supports multiple atomic actions within a single commit, including `CREATE`, `UPDATE`, `DELETE`, `MOVE`, and `PATCH_TEXT` [git/operations.go:38-44]().

- **Optimistic Locking**: Users can provide a `SHA` for a file; if the current file SHA in the repository doesn't match, the operation fails [app/api/controller/repo/commit.go:50-54]().
- **Encoding**: Payloads can be sent as `UTF8` or `Base64` [app/api/controller/repo/commit.go:44-48]().
- **Signature**: The service supports overwriting `Committer` and `Author` identities and dates [git/operations.go:67-78]().

### Branches and Tags
Gitness provides standard CRUD operations for references:
- **CreateBranch**: Creates a new branch from a target (defaulting to the repository's default branch) [app/api/controller/repo/create_branch.go:47-60]().
- **ListCommits**: Retrieves a paginated list of commits for a given reference, with support for filtering by path, author, and time range [git/commit.go:163-186]().
- **Divergence**: Calculates how many commits a branch is "ahead" or "behind" another reference via `GetCommitDivergences` [git/commit.go:250-253]().

### Merges and Rebases
The system supports multiple merge strategies defined in `git/enum/merge.go`:
- **Merge**: Creates a standard merge commit [git/merge.go:161-162]().
- **Squash**: Flattens all commits into a single commit on the target branch [git/merge.go:163-164]().
- **Rebase**: Rebases the source branch onto the target [git/merge.go:165-166]().
- **Fast-Forward**: Only moves the pointer if no merge commit is required [git/merge.go:167-168]().

**Merge Implementation Logic**
```mermaid
sequenceDiagram
    participant C as repo.Controller
    participant S as git.Service
    participant G as git.api.Git
    
    C->>S: Merge(MergeParams)
    S->>G: ResolveRev(BaseBranch)
    G-->>S: baseCommitSHA
    S->>G: ResolveRev(HeadBranch)
    G-->>S: headCommitSHA
    S->>G: GetMergeBase(baseSHA, headSHA)
    G-->>S: mergeBaseCommitSHA
    S->>S: Select mergeFunc (merge.Merge/Squash/Rebase/FF)
    S->>G: Execute Git Commands
    S-->>C: MergeOutput (MergeSHA, ConflictFiles)
```
Sources: [git/merge.go:143-202](), [app/api/controller/repo/commit.go:109-113]()

## Write Parameters and Hooks

Every write operation requires `WriteParams`, which encapsulate the identity of the actor and environment variables required for Git hooks to function correctly [git/repo.go:186-190]().

| Parameter | Type | Purpose |
| :--- | :--- | :--- |
| `RepoUID` | `string` | The unique identifier of the Git repository on disk. |
| `Actor` | `Identity` | The user performing the action (Name/Email). |
| `EnvVars` | `map[string]string` | Variables passed to `pre-receive` and `post-receive` hooks. |

These parameters ensure that the `pre-receive` [app/api/controller/githook/pre_receive.go:42-47]() and `post-receive` [app/api/controller/githook/post_receive.go:59-64]() hooks can verify permissions, scan for secrets, and trigger asynchronous events.

### Secret Scanning and Object Processing
During the `pre-receive` phase, Gitness performs advanced checks:
- **Secret Scanning**: Uses `ScanSecrets` to detect leaks in the incoming commits [app/api/controller/githook/pre_receive_scan_secrets.go:36-43]().
- **Object Processing**: The `ProcessPreReceiveObjects` function identifies oversized files, committer mismatches, and missing LFS pointers [app/api/controller/githook/pre_receive_process.go:31-42]().

Sources: [app/api/controller/githook/pre_receive.go:42-191](), [app/api/controller/githook/pre_receive_process.go:64-95](), [git/operations.go:155-158]()

---

# Page: Git Hooks and Push Protection

# Git Hooks and Push Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/execution/create.go](app/api/controller/execution/create.go)
- [app/api/controller/githook/controller.go](app/api/controller/githook/controller.go)
- [app/api/controller/githook/extender.go](app/api/controller/githook/extender.go)
- [app/api/controller/githook/git.go](app/api/controller/githook/git.go)
- [app/api/controller/githook/post_receive.go](app/api/controller/githook/post_receive.go)
- [app/api/controller/githook/pre_receive.go](app/api/controller/githook/pre_receive.go)
- [app/api/controller/githook/pre_receive_process.go](app/api/controller/githook/pre_receive_process.go)
- [app/api/controller/githook/pre_receive_scan_secrets.go](app/api/controller/githook/pre_receive_scan_secrets.go)
- [app/api/controller/githook/print.go](app/api/controller/githook/print.go)
- [app/api/controller/githook/update.go](app/api/controller/githook/update.go)
- [app/api/controller/githook/wire.go](app/api/controller/githook/wire.go)
- [app/api/controller/repo/list_commit_tags.go](app/api/controller/repo/list_commit_tags.go)
- [app/api/controller/util.go](app/api/controller/util.go)
- [app/services/protection/rule_branch.go](app/services/protection/rule_branch.go)
- [app/services/protection/rule_branch_test.go](app/services/protection/rule_branch_test.go)
- [app/services/protection/rule_push.go](app/services/protection/rule_push.go)
- [app/services/protection/service.go](app/services/protection/service.go)
- [app/services/protection/set_branch.go](app/services/protection/set_branch.go)
- [app/services/protection/set_branch_test.go](app/services/protection/set_branch_test.go)
- [app/services/protection/set_push.go](app/services/protection/set_push.go)
- [app/services/protection/verify_pullreq.go](app/services/protection/verify_pullreq.go)
- [app/services/protection/verify_pullreq_test.go](app/services/protection/verify_pullreq_test.go)
- [app/services/protection/verify_push.go](app/services/protection/verify_push.go)
- [git/blob.go](git/blob.go)
- [git/commit.go](git/commit.go)
- [git/hook/cli_core.go](git/hook/cli_core.go)
- [git/interface.go](git/interface.go)
- [git/mapping.go](git/mapping.go)
- [git/parser/lfs_pointers.go](git/parser/lfs_pointers.go)
- [git/pre_receive_pre_processor.go](git/pre_receive_pre_processor.go)
- [types/git.go](types/git.go)
- [types/rule.go](types/rule.go)

</details>



Harness Gitness enforces repository policies and security checks at the Git protocol level using server-side hooks. This system intercepts Git operations (like `push`) to validate content, check for secrets, and enforce branch protection rules before any changes are finalized in the repository.

## Overview

The Git hook system is centered around the `githook.Controller`, which handles the logic for `pre-receive`, `update`, and `post-receive` hooks. These hooks are invoked by the Git binary during a push operation. Gitness uses these hooks to bridge the gap between the raw Git data (quarantine objects) and the application's policy engine.

Key features include:
*   **Secret Scanning**: Detecting sensitive information (API keys, tokens) in incoming commits.
*   **Push Protection**: Enforcing file size limits, committer email matching, and LFS object existence.
*   **Branch Protection**: Validating that the user has permissions to modify specific references and that the push complies with configured rules (e.g., no force-push).

### Data Flow: Git Push to Hook Execution

The following diagram illustrates how a Git push interacts with the Gitness backend controllers.

```mermaid
sequenceDiagram
    participant Git as "Git Client"
    participant Gitaly as "Git Service (git.Interface)"
    participant Ctrl as "githook.Controller"
    participant Scan as "Secret Scanner"
    participant Prot as "protection.Manager"

    Git->>Gitaly: git push
    Gitaly->>Ctrl: PreReceive(ctx, in)
    Note over Ctrl: [app/api/controller/githook/pre_receive.go:42]()
    
    Ctrl->>Prot: ListRepoRules(repoID, Branch, Tag, Push)
    Note over Ctrl: [app/api/controller/githook/pre_receive.go:132]()
    
    Ctrl->>Ctrl: scanSecrets(ctx, rgit, repo, ...)
    Note over Ctrl: [app/api/controller/githook/pre_receive_scan_secrets.go:36]()
    Ctrl->>Scan: rgit.ScanSecrets(params)
    
    Ctrl->>Ctrl: processObjects(ctx, rgit, ...)
    Note over Ctrl: [app/api/controller/githook/pre_receive_process.go:31]()
    
    Ctrl-->>Gitaly: hook.Output (Error/Messages)
    Gitaly-->>Git: Reject/Accept Push
```

**Sources:**
*   `githook.Controller` definition: [app/api/controller/githook/controller.go:47-67]()
*   `PreReceive` entry point: [app/api/controller/githook/pre_receive.go:42-47]()
*   `PostReceive` entry point: [app/api/controller/githook/post_receive.go:59-64]()

---

## Pre-Receive Hook and Protection Rules

The `PreReceive` function is the primary gatekeeper. It performs several layers of checks before allowing Git to accept the objects.

### 1. Basic Validation
The controller first checks the repository state. Pushes are generally only allowed if the state is `enum.RepoStateActive` or `enum.RepoStateMigrateGitPush` [app/api/controller/githook/pre_receive.go:39-40](). It also blocks deletion of the default branch [app/api/controller/githook/pre_receive.go:112-116]() and unauthorized modifications to internal references like `refs/pullreq/` [app/api/controller/githook/pre_receive.go:119-122]().

### 2. Secret Scanning
If enabled in repository settings, the controller executes `scanSecrets`. It calculates the `baseRev` (the commit to compare against) using `GetBaseSHAForScanningChanges` [app/api/controller/githook/pre_receive_scan_secrets.go:89-96]().
*   **Function**: `scanSecretsInternal` [app/api/controller/githook/pre_receive_scan_secrets.go:66]()
*   **Logic**: It iterates through `RefUpdates`, identifies new commits, and calls `rgit.ScanSecrets` [app/api/controller/githook/pre_receive_scan_secrets.go:117]().
*   **Output**: Findings are formatted into user-friendly messages and returned to the Git client [app/api/controller/githook/print.go:34-40]().

### 3. Object Processing (Size & Committer)
The `processObjects` function uses the `ProcessPreReceiveObjects` Git operation to inspect the actual blobs and commits being pushed without fully "accepting" them yet [app/api/controller/githook/pre_receive_process.go:31]().
*   **File Size Limits**: Checks if any new blob exceeds the `FileSizeLimit` [app/api/controller/githook/pre_receive_process.go:71-76]().
*   **Committer Verification**: If `PrincipalCommitterMatch` is enabled, it verifies that the committer email in the new commits matches the authenticated user's email [app/api/controller/githook/pre_receive_process.go:78-84]().
*   **LFS Verification**: Checks if LFS pointers reference objects that actually exist in the `lfsStore` [app/api/controller/githook/pre_receive_process.go:125-136]().

**Sources:**
*   Ref grouping: [app/api/controller/githook/pre_receive.go:110]()
*   Object processing: [app/api/controller/githook/pre_receive_process.go:31-42]()
*   Secret scanning: [app/api/controller/githook/pre_receive_scan_secrets.go:36-46]()

---

## Branch and Push Protection Rules

Protection is managed via the `protection.Manager` [app/services/protection/service.go:72](). Gitness distinguishes between branch protection (lifecycle and PR requirements) and push protection (content requirements).

### Protection Interfaces
The system uses several interfaces to enforce rules:
*   `BranchProtection`: Handles `MergeVerify`, `RefChangeVerify`, and `CreatePullReqVerify` [app/services/protection/service.go:39-46]().
*   `PushProtection`: Handles `PushVerify` for content-level checks [app/services/protection/service.go:53-56]().

### Branch Rule Definition
The `Branch` struct [app/services/protection/rule_branch.go:29-33]() aggregates:
*   `Bypass`: Defines who can skip the rules [app/services/protection/rule_branch.go:30]().
*   `PullReq`: Defines requirements for merging PRs (approvals, status checks) [app/services/protection/rule_branch.go:31]().
*   `Lifecycle`: Controls branch creation, deletion, and force-pushes [app/services/protection/rule_branch.go:32]().

### Implementation of Verification
The `pushRuleSet` implements the `PushProtection` interface. It aggregates multiple rules and determines the most restrictive set of requirements.

```go
func (s pushRuleSet) PushVerify(ctx context.Context, in PushVerifyInput) (PushVerifyOutput, []types.RuleViolations, error)
```
[app/services/protection/set_push.go:31-34]()

This method iterates through all applicable rules, parses their JSON definitions using `s.manager.FromJSON` [app/services/protection/service.go:123-154](), and collects the aggregate limits for `FileSizeLimits` and boolean flags for scanning.

**Sources:**
*   `PushVerifier` interface: [app/services/protection/verify_push.go:65-72]()
*   `Branch` struct: [app/services/protection/rule_branch.go:29-33]()
*   `MergeVerifier`: [app/services/protection/verify_pullreq.go:33-36]()

---

## Post-Receive Hook and Event Reporting

Once a push is accepted by Git, the `PostReceive` hook handles asynchronous updates and event notifications.

### Key Operations
1.  **Empty Repo Handling**: If the repository was empty, it updates the default branch based on the first push [app/api/controller/githook/post_receive.go:83]().
2.  **Metadata Updates**: Updates the `last_git_push_time` for the repository [app/api/controller/githook/post_receive.go:86]().
3.  **Reference Events**: Calls `reportReferenceEvents` to emit events for branch creation, deletion, or updates [app/api/controller/githook/post_receive.go:117-123]().
4.  **SSE Streaming**: Publishes Server-Sent Events (e.g., `enum.SSETypeBranchUpdated`) so the UI can update in real-time [app/api/controller/githook/post_receive.go:202]().

### Force Push Detection
In `PostReceive`, Gitness determines if an update was a force push by calling `isForcePush` [app/api/controller/githook/post_receive.go:181](). This uses `rgit.IsAncestor` to check if the old commit is a direct ancestor of the new commit [app/api/controller/githook/controller.go:202-214]().

**Sources:**
*   `PostReceive` implementation: [app/api/controller/githook/post_receive.go:59-112]()
*   `reportBranchEvent`: [app/api/controller/githook/post_receive.go:142-149]()

---

## Code Entity Mapping

The following diagram maps the high-level Git Hook concepts to the specific Go types and interfaces in the codebase.

```mermaid
classDiagram
    class RestrictedGIT {
        <<interface>>
        +IsAncestor()
        +ScanSecrets()
        +ProcessPreReceiveObjects()
    }
    note for RestrictedGIT "app/api/controller/githook/git.go"

    class Controller {
        +PreReceive()
        +PostReceive()
        -scanSecrets()
        -processObjects()
    }
    note for Controller "app/api/controller/githook/controller.go"

    class BranchProtection {
        <<interface>>
        +MergeVerify()
        +RefChangeVerify()
        +CreatePullReqVerify()
    }
    note for BranchProtection "app/services/protection/service.go"

    class Branch {
        +Bypass DefBypass
        +PullReq DefPullReq
        +Lifecycle DefBranchLifecycle
    }
    note for Branch "app/services/protection/rule_branch.go"

    Controller ..> RestrictedGIT : uses
    Controller ..> BranchProtection : delegates to
    BranchProtection <|-- branchRuleSet
    branchRuleSet o-- Branch
```

**Sources:**
*   `RestrictedGIT`: [app/api/controller/githook/git.go:29-41]()
*   `Controller`: [app/api/controller/githook/controller.go:47-67]()
*   `BranchProtection`: [app/services/protection/service.go:39-46]()
*   `Branch`: [app/services/protection/rule_branch.go:29-33]()

---

## Pull Request Merge Verification

The `DefPullReq` struct [app/services/protection/verify_pullreq.go:139]() implements the logic for verifying if a Pull Request can be merged based on protection rules.

### Verification Logic
The `MergeVerify` function [app/services/protection/verify_pullreq.go:170-173]() checks:
*   **Approvals**: Minimum required count and latest commit approval [app/services/protection/verify_pullreq.go:183-189]().
*   **Comments**: Whether all comments must be resolved [app/services/protection/verify_pullreq.go:179]().
*   **Code Owners**: Requirement for code owner approval [app/services/protection/verify_pullreq.go:184-187]().
*   **Status Checks**: Validation of required external status check identifiers [app/services/protection/verify_pullreq.go:164]().

**Sources:**
*   `MergeVerify`: [app/services/protection/verify_pullreq.go:170-173]()
*   `MergeVerifyInput`: [app/services/protection/verify_pullreq.go:38-53]()
*   `MergeVerifyOutput`: [app/services/protection/verify_pullreq.go:55-72]()

---

# Page: Space and User Management

# Space and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/find.go](app/api/controller/repo/find.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/controller/space/list_repositories.go](app/api/controller/space/list_repositories.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx](web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx](web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx)
- [web/src/components/CopyButton/CopyButton.tsx](web/src/components/CopyButton/CopyButton.tsx)
- [web/src/hooks/useGetRepositoryMetadata.ts](web/src/hooks/useGetRepositoryMetadata.ts)
- [web/src/pages/Repository/EmptyRepositoryInfo.tsx](web/src/pages/Repository/EmptyRepositoryInfo.tsx)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx)
- [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx](web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx)

</details>



This section covers the management of hierarchical namespaces (Spaces) and the administration of users and access control within the Gitness platform. Spaces serve as the primary organizational unit for repositories, pipelines, and secrets, while User Management handles the lifecycle of principals and their permissions.

## Space Management

Spaces are hierarchical containers that allow for logical grouping of resources. They support nested structures, enabling organizations to mirror their internal hierarchy. The `space.Controller` manages the lifecycle of these entities, including creation, updates, and deletion.

### Key Components
*   **Hierarchical Paths**: Gitness uses a path-based resolution system where each space has a unique path (e.g., `org/team/project`). This is managed by the `SpaceStore` and cached via `SpacePathCache` [app/store/database/space.go:43-50]().
*   **Recursive Resolution**: The system supports recursive path resolution to find spaces by their full string reference, handling both top-level and nested segments [app/store/database/space.go:155-187]().
*   **Bulk Repository Import**: Spaces support the bulk import of repositories from external providers. The `ImportRepositories` and `Import` methods in the controller coordinate with the `importer` service to migrate multiple repositories asynchronously [app/api/controller/space/import_repositories.go:48-67](), [app/api/controller/space/import.go:48-71]().
*   **Public Access**: Visibility is governed at the space level, impacting all child resources. The `publicAccess` service checks if public access is supported before allowing a space or repository to be marked as public [app/api/controller/repo/create.go:82-93]().

### Space Operations Flow
The following diagram illustrates the relationship between the UI and the backend controller logic for space and repository operations within spaces.

**Space and Repository Creation Flow**
```mermaid
graph TD
    subgraph "web/src (Frontend)"
        A["NewSpaceModalButton"] -- "POST /api/v1/spaces" --> B["Space Creation"]
        C["NewRepoModalButton"] -- "POST /api/v1/repos" --> D["Repo Creation"]
        E["ImportSpaceForm"] -- "POST /api/v1/spaces/import" --> F["Bulk Import"]
    end

    subgraph "app/api/controller (Backend)"
        B --> G["space.Controller.Create"]
        D --> H["repo.Controller.Create"]
        F --> I["space.Controller.Import"]
        H --> J["repo.Controller.getSpaceCheckAuthRepoCreation"]
    end

    subgraph "app/store/database (Data Layer)"
        G --> K["SpaceStore.Create"]
        H --> L["RepoStore.Create"]
        K --> M[("Table: spaces")]
        L --> N[("Table: repositories")]
    end

    style G stroke-width:2px
    style H stroke-width:2px
```
Sources: [app/api/controller/repo/create.go:72-107](), [app/api/controller/space/import.go:79-125](), [app/store/database/space.go:61-74](), [app/store/database/repo.go:64-102]().

For details, see [Space Management](#11.1).

## User Management and Access Control

User Management handles registration, authentication, and the assignment of permissions within spaces. Gitness implements a Role-Based Access Control (RBAC) system where users (Principals) are granted memberships to spaces with specific roles.

### Key Components
*   **Principals and Members**: A `Principal` represents a user or service account [types/repo.go:121](). Membership is established at the space level, and permissions are checked against the `auth.Session` of the actor [app/api/controller/repo/create.go:72-77]().
*   **Access Control UI**: The `SpaceAccessControl` page and `AddNewMember` component allow administrators to manage who has access to a specific namespace [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](), [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx]().
*   **Clone Credentials**: To interact with repositories via CLI, users can generate temporary credentials. The `CloneButtonTooltip` triggers the `CloneCredentialDialog`, which interacts with the backend to provide the necessary Git authentication details [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:108-131]().

### Code Entity Mapping
The diagram below bridges the natural language concepts of "Users" and "Spaces" to the internal code structures used for storage and authorization.

**Entity Relationship Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        U["User"]
        S["Space"]
        R["Repository"]
    end

    subgraph "Code Entity (types/)"
        TP["types.Principal"]
        TS["types.Space"]
        TR["types.Repository"]
    end

    subgraph "Database Store (app/store/database/)"
        PS["PrincipalStore"]
        SS["SpaceStore"]
        RS["RepoStore"]
    end

    U -- "maps to" --> TP
    S -- "maps to" --> TS
    R -- "maps to" --> TR
    TP -- "stored via" --> PS
    TS -- "stored via" --> SS
    TR -- "stored via" --> RS
    TS -- "parent of" --> TR
```
Sources: [types/repo.go:42-87](), [app/store/database/repo.go:57-62](), [app/store/database/space.go:54-58]().

### Access Control Features
*   **Resource Limiting**: The backend enforces limits on the number of repositories a space can contain via `resourceLimiter` [app/api/controller/repo/create.go:122-124]().
*   **Audit Logging**: Significant actions like repository creation or imports are recorded in the audit trail using `auditService.Log` [app/api/controller/repo/import.go:113-125]().

For details, see [User Management and Access Control](#11.2).

## Summary Table of Space and User Operations

| Feature | Backend Controller / Service | Frontend Component |
| :--- | :--- | :--- |
| **Space Creation** | `space.Controller.Create` | `NewSpaceModalButton` |
| **Space Path Lookup** | `SpaceStore.FindByRef` | `SpaceSelector` |
| **Repository Creation** | `repo.Controller.Create` | `NewRepoModalButton` |
| **Forking** | `repo.Controller.CreateFork` | `RepositoryHeader` |
| **Access Management** | `apiauth.Check` | `SpaceAccessControl` |
| **Clone Credentials** | `urlProvider.GenerateGITCloneURL` | `CloneCredentialDialog` |

Sources: [app/api/controller/repo/create.go:69-72](), [app/api/controller/repo/create_fork.go:64-69](), [app/store/database/space.go:150-154](), [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40-47]().

---

# Page: Space Management

# Space Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/migrate/create_repo.go](app/api/controller/migrate/create_repo.go)
- [app/api/controller/repo/create.go](app/api/controller/repo/create.go)
- [app/api/controller/repo/create_fork.go](app/api/controller/repo/create_fork.go)
- [app/api/controller/repo/helper.go](app/api/controller/repo/helper.go)
- [app/api/controller/repo/import.go](app/api/controller/repo/import.go)
- [app/api/controller/repo/update_public_access.go](app/api/controller/repo/update_public_access.go)
- [app/api/controller/repo/update_public_access_test.go](app/api/controller/repo/update_public_access_test.go)
- [app/api/controller/space/create.go](app/api/controller/space/create.go)
- [app/api/controller/space/import.go](app/api/controller/space/import.go)
- [app/api/controller/space/import_repositories.go](app/api/controller/space/import_repositories.go)
- [app/api/request/common.go](app/api/request/common.go)
- [app/api/request/repo.go](app/api/request/repo.go)
- [app/store/database/repo.go](app/store/database/repo.go)
- [app/store/database/repo_test.go](app/store/database/repo_test.go)
- [app/store/database/space.go](app/store/database/space.go)
- [app/store/database/space_test.go](app/store/database/space_test.go)
- [types/repo.go](types/repo.go)
- [types/space.go](types/space.go)
- [web/src/icons/CodeFileFill.svg](web/src/icons/CodeFileFill.svg)
- [web/src/icons/Harness.svg](web/src/icons/Harness.svg)
- [web/src/icons/Submodules.svg](web/src/icons/Submodules.svg)
- [web/src/icons/Symlink.svg](web/src/icons/Symlink.svg)
- [web/src/icons/Upgrade.svg](web/src/icons/Upgrade.svg)
- [web/src/pages/RepositorySettings/GeneralSettingsContent/DeleteRepoModal/DeleteRepoModal.tsx](web/src/pages/RepositorySettings/GeneralSettingsContent/DeleteRepoModal/DeleteRepoModal.tsx)
- [web/src/pages/SpaceSettings/DeleteSpaceModal/DeleteSpaceModal.tsx](web/src/pages/SpaceSettings/DeleteSpaceModal/DeleteSpaceModal.tsx)
- [web/src/pages/SpaceSettings/ExportForm/ExportForm.tsx](web/src/pages/SpaceSettings/ExportForm/ExportForm.tsx)
- [web/src/pages/SpaceSettings/SpaceSettings.module.scss](web/src/pages/SpaceSettings/SpaceSettings.module.scss)
- [web/src/pages/SpaceSettings/SpaceSettings.module.scss.d.ts](web/src/pages/SpaceSettings/SpaceSettings.module.scss.d.ts)
- [web/src/pages/SpaceSettings/SpaceSettings.tsx](web/src/pages/SpaceSettings/SpaceSettings.tsx)

</details>



Space management in Gitness provides the hierarchical organizational structure for repositories and other resources. Spaces act as namespaces that can contain repositories, child spaces, and shared configurations like secrets, connectors, and protection rules.

## Overview

The space management system is governed by the `space.Controller`, which orchestrates operations between the storage layer (`SpaceStore`), the path resolution system (`SpacePathStore`), and various integrated services such as the importer and public access management.

### Key Components

| Component | Responsibility |
| --- | --- |
| `space.Controller` | Primary entry point for space-related API requests. Handles business logic and authorization. [app/api/controller/space/controller.go:77-114]() |
| `store.SpaceStore` | Interface for database CRUD operations on the `spaces` table. [app/store/database/space.go:54-58]() |
| `store.SpacePathStore` | Manages the mapping between hierarchical string paths and unique space identifiers. [app/store/database/space.go:45-45]() |
| `refcache.SpaceFinder` | A caching layer used to resolve space references (IDs or Paths) efficiently. [app/store/database/space.go:44-44]() |
| `publicaccess.Service` | Manages the visibility (Public vs. Private) of spaces and their children. [app/api/controller/repo/create.go:82-83]() |

**Sources:** [app/api/controller/space/controller.go:77-114](), [app/store/database/space.go:54-58](), [app/api/controller/repo/create.go:82-83]()

---

## Space Hierarchy and Path Resolution

Gitness supports nested spaces. This hierarchy is maintained through `ParentID` references in the database and a specialized path resolution system. The `SpaceStore` utilizes recursive CTEs (Common Table Expressions) to resolve paths into IDs and vice-versa.

### Data Flow: Space Creation
The following diagram illustrates the flow from an API request to the persistence of a new space.

```mermaid
sequenceDiagram
    participant API as "space.Handler"
    participant Ctrl as "space.Controller"
    participant IDCheck as "check.SpaceIdentifier"
    participant Store as "database.SpaceStore"
    participant PathStore as "database.SpacePathStore"
    participant DB as "sqlx.DB (dbtx)"

    API->>Ctrl: Create(ctx, session, input)
    Ctrl->>IDCheck: Check(identifier)
    Ctrl->>DB: WithTx()
    DB->>Store: Create(ctx, space_entity)
    Store-->>DB: INSERT INTO spaces
    DB->>PathStore: Insert(ctx, path_entry)
    PathStore-->>DB: INSERT INTO space_paths
    DB-->>Ctrl: Commit
    Ctrl-->>API: SpaceOutput
```
**Sources:** [app/api/controller/space/create.go](), [app/store/database/space.go:229-270](), [app/api/controller/repo/create.go:121-153]()

---

## Repository Import and Export

Spaces serve as the target for bulk repository imports from external providers like GitHub, GitLab, and Bitbucket.

### Space-Level Import
The `ImportRepositories` function allows users to import multiple repositories into an existing space. It uses the `importer` service to load metadata from the provider and then triggers asynchronous jobs.

1.  **Load Metadata:** Calls `importer.LoadRepositoriesFromProviderSpace` to fetch remote repo details. [app/api/controller/space/import_repositories.go:59-61]()
2.  **Validation:** Checks repository identifiers against naming rules using `repoIdentifierCheck`. [app/api/controller/space/import_repositories.go:82-84]()
3.  **Persistence:** Creates repository records in the local `repoStore` within a transaction. [app/api/controller/space/import_repositories.go:107-113]()
4.  **Job Execution:** Triggers `importer.RunMany` to start the background Git cloning and pipeline conversion process. [app/api/controller/space/import_repositories.go:122-129]()

### Supported Providers
Gitness supports several SCM providers for importing spaces and repositories, including GitHub, GitLab, and Bitbucket. The `ImportInput` struct captures the provider and space details required for the operation.

**Sources:** [app/api/controller/space/import_repositories.go:48-177](), [app/api/controller/space/import.go:33-43]()

---

## Public Access Management

Space visibility is managed through the `publicaccess.Service`. When a space's visibility is updated, the change can propagate or be checked against parent space constraints.

*   **Creation:** During creation, the controller checks if public access is supported for the parent path using `IsPublicAccessSupported`. [app/api/controller/repo/create.go:82-93]()
*   **Update:** Visibility can be toggled, which updates the record in the public access management system. [app/api/controller/repo/update_public_access.go]()
*   **Forking:** By default, forks are created as private repositories (`isForkPublic = false`). [app/api/controller/repo/create_fork.go:115-115]()

**Sources:** [app/api/controller/repo/create.go:82-93](), [app/api/controller/repo/create_fork.go:115-115](), [app/api/controller/repo/update_public_access.go]()

---

## Space Settings UI

The frontend manages space configuration through the `SpaceSettings` component. This interface provides tabs for different management aspects.

### UI Tab Structure
| Tab ID | Component | Description |
| --- | --- | --- |
| `general` | `GeneralSpaceSettings` | Rename space, update description, and delete space. |
| `labels` | `LabelsListing` | Manage labels defined at the space scope. |
| `protection_rules` | `ProtectionRulesListing` | Manage branch protection rules that apply to all repos in the space. |

**Sources:** [web/src/pages/SpaceSettings/SpaceSettings.tsx:39-59]()

---

## Technical Implementation Details

### Implementation Diagram: Space Controller Dependencies
This diagram shows how the `Controller` interacts with internal services and stores defined in the Go code.

```mermaid
classDiagram
    class Controller {
        +SpaceStore spaceStore
        +SpacePathStore spacePathStore
        +Transactor tx
        +Authorizer authorizer
        +PublicAccess publicAccess
        +Importer importer
        +Create(ctx, session, in)
        +Import(ctx, session, in)
    }

    class SpaceStore {
        <<interface>>
        +Create(ctx, space)
        +Find(ctx, id)
        +FindForUpdate(ctx, id)
        +FindByRef(ctx, ref)
    }

    class SpacePathStore {
        <<interface>>
        +Insert(ctx, path)
        +Delete(ctx, path)
    }

    class PublicAccess {
        <<interface>>
        +Set(ctx, type, path, isPublic)
        +IsPublicAccessSupported(ctx, type, path)
    }

    Controller --> SpaceStore : uses
    Controller --> SpacePathStore : resolves paths
    Controller --> PublicAccess : manages visibility
```

**Sources:** [app/api/controller/space/controller.go:77-114](), [app/store/database/space.go:54-62](), [app/api/controller/repo/create.go:82-83]()

### Data Models
The `types.Space` struct is the primary data model for namespaces.
*   **Identifier:** The URL-friendly name of the space (`space_uid` in DB). [app/store/database/space.go:66-66]()
*   **ParentID:** ID of the parent space (null for root). [app/store/database/space.go:65-65]()
*   **RootSpaceID:** The ID of the top-level space in the hierarchy. [app/store/database/space.go:68-68]()

The `types.Repository` model also tracks its position within the space hierarchy via `ParentID` and `RootSpaceID`. [app/store/database/repo.go:67-70]()

**Sources:** [app/store/database/space.go:61-74](), [app/store/database/repo.go:64-102](), [types/repo.go:42-87]()

---

# Page: User Management and Access Control

# User Management and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/find.go](app/api/controller/repo/find.go)
- [app/api/controller/space/list_repositories.go](app/api/controller/space/list_repositories.go)
- [web/src/App.module.scss](web/src/App.module.scss)
- [web/src/Config.ts](web/src/Config.ts)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx](web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx](web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx)
- [web/src/components/CommentBox/comment-resolved.svg](web/src/components/CommentBox/comment-resolved.svg)
- [web/src/components/CopyButton/CopyButton.tsx](web/src/components/CopyButton/CopyButton.tsx)
- [web/src/components/DiffViewer/InViewDiffBlockRenderer.module.scss](web/src/components/DiffViewer/InViewDiffBlockRenderer.module.scss)
- [web/src/components/DiffViewer/InViewDiffBlockRenderer.tsx](web/src/components/DiffViewer/InViewDiffBlockRenderer.tsx)
- [web/src/components/NewRepoModalButton/ImportForm/ImportForm.tsx](web/src/components/NewRepoModalButton/ImportForm/ImportForm.tsx)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss](web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss.d.ts](web/src/components/NewRepoModalButton/NewRepoModalButton.module.scss.d.ts)
- [web/src/components/NewRepoModalButton/NewRepoModalButton.tsx](web/src/components/NewRepoModalButton/NewRepoModalButton.tsx)
- [web/src/components/NewSecretModalButton/NewSecretModalButton.module.scss](web/src/components/NewSecretModalButton/NewSecretModalButton.module.scss)
- [web/src/components/NewSecretModalButton/NewSecretModalButton.module.scss.d.ts](web/src/components/NewSecretModalButton/NewSecretModalButton.module.scss.d.ts)
- [web/src/components/NewSecretModalButton/NewSecretModalButton.tsx](web/src/components/NewSecretModalButton/NewSecretModalButton.tsx)
- [web/src/components/NewSpaceModalButton/ImportSpaceForm/ImportSpaceForm.tsx](web/src/components/NewSpaceModalButton/ImportSpaceForm/ImportSpaceForm.tsx)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss](web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss.d.ts](web/src/components/NewSpaceModalButton/NewSpaceModalButton.module.scss.d.ts)
- [web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx](web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx)
- [web/src/components/SpaceSelector/SpaceSelector.module.scss](web/src/components/SpaceSelector/SpaceSelector.module.scss)
- [web/src/components/SpaceSelector/SpaceSelector.module.scss.d.ts](web/src/components/SpaceSelector/SpaceSelector.module.scss.d.ts)
- [web/src/components/SpaceSelector/SpaceSelector.tsx](web/src/components/SpaceSelector/SpaceSelector.tsx)
- [web/src/components/UpdateSecretModal/UpdateSecretModal.module.scss](web/src/components/UpdateSecretModal/UpdateSecretModal.module.scss)
- [web/src/components/UpdateSecretModal/UpdateSecretModal.module.scss.d.ts](web/src/components/UpdateSecretModal/UpdateSecretModal.module.scss.d.ts)
- [web/src/components/UpdateSecretModal/UpdateSecretModal.tsx](web/src/components/UpdateSecretModal/UpdateSecretModal.tsx)
- [web/src/components/UserManagementFlows/AddUserModal.tsx](web/src/components/UserManagementFlows/AddUserModal.tsx)
- [web/src/components/UserManagementFlows/ResetPassword.tsx](web/src/components/UserManagementFlows/ResetPassword.tsx)
- [web/src/components/UserManagementFlows/UserManagementFlows.module.scss](web/src/components/UserManagementFlows/UserManagementFlows.module.scss)
- [web/src/components/UserManagementFlows/UserManagementFlows.module.scss.d.ts](web/src/components/UserManagementFlows/UserManagementFlows.module.scss.d.ts)
- [web/src/hooks/useGetRepositoryMetadata.ts](web/src/hooks/useGetRepositoryMetadata.ts)
- [web/src/icons/private.svg](web/src/icons/private.svg)
- [web/src/pages/Compare/CompareContentHeader/CompareContentHeader.tsx](web/src/pages/Compare/CompareContentHeader/CompareContentHeader.tsx)
- [web/src/pages/Home/Home.module.scss](web/src/pages/Home/Home.module.scss)
- [web/src/pages/Home/Home.module.scss.d.ts](web/src/pages/Home/Home.module.scss.d.ts)
- [web/src/pages/Home/Home.tsx](web/src/pages/Home/Home.tsx)
- [web/src/pages/Repository/EmptyRepositoryInfo.tsx](web/src/pages/Repository/EmptyRepositoryInfo.tsx)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx)
- [web/src/pages/SecretList/SecretList.module.scss](web/src/pages/SecretList/SecretList.module.scss)
- [web/src/pages/SecretList/SecretList.module.scss.d.ts](web/src/pages/SecretList/SecretList.module.scss.d.ts)
- [web/src/pages/SecretList/SecretList.tsx](web/src/pages/SecretList/SecretList.tsx)
- [web/src/pages/SignIn/SignIn.tsx](web/src/pages/SignIn/SignIn.tsx)
- [web/src/pages/SignUp/SignUp.tsx](web/src/pages/SignUp/SignUp.tsx)
- [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx](web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx)
- [web/src/pages/UsersListing/UsersListing.module.scss](web/src/pages/UsersListing/UsersListing.module.scss)
- [web/src/pages/WebhookNew/WebhookNew.tsx](web/src/pages/WebhookNew/WebhookNew.tsx)

</details>



This page documents the frontend implementation of user authentication, space membership management, and the credential systems used for secure repository access and secret management in Harness Gitness.

## User Authentication and Registration

The authentication system manages user entry points through dedicated Sign-In and Sign-Up flows. Registration utilizes the `useOnRegister` hook to communicate with the backend API, passing user details and requesting session cookies.

### Registration Flow
The `SignUp` component provides a form validated via `Yup` [web/src/pages/SignUp/SignUp.tsx:98-105](). Upon submission, the `onRegister` callback calls the registration mutation which includes the `include_cookie: true` parameter to automatically authenticate the user after account creation [web/src/pages/SignUp/SignUp.tsx:45-62]().

### Home Page and Onboarding
The `Home` component serves as the landing page after authentication. It checks for existing space memberships via the `/api/v1/user/memberships` endpoint [web/src/pages/Home/Home.tsx:37-41](). If a user has no memberships, it displays a welcome screen with a `NewSpaceModalButton` to initiate the onboarding process [web/src/pages/Home/Home.tsx:69-86]().

**Sources:** [web/src/pages/SignUp/SignUp.tsx:40-152](), [web/src/pages/Home/Home.tsx:30-112]()

## Space Membership and Access Control

Access control in Gitness is managed at the Space level. Users can be added as members with specific roles that define their permissions within that namespace.

### Member Management UI
The `SpaceAccessControl` and `AddNewMember` components handle the RBAC (Role-Based Access Control) interface. 
*   **Roles:** Supported roles include `reader`, `executor`, `contributor`, and `space_owner` [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:34]().
*   **Principal Selection:** The `AddNewMember` hook fetches available users from the `/api/v1/principals` endpoint to populate a searchable selection list [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:51-60]().
*   **Operations:** It supports both adding new members via `useMembershipAdd` and updating existing roles via `useMembershipUpdate` [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:45-49]().

### Space Selector
The `SpaceSelector` component allows users to switch between different spaces they belong to. It fetches memberships from the backend and provides a searchable popover interface [web/src/components/SpaceSelector/SpaceSelector.tsx:62-70](). If the API returns a 403 Forbidden, the user is redirected to the sign-in page [web/src/components/SpaceSelector/SpaceSelector.tsx:110-113]().

**Sources:** [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:36-157](), [web/src/components/SpaceSelector/SpaceSelector.tsx:51-203]()

## Clone Credential System

Gitness provides a mechanism to generate temporary or managed credentials for Git operations over HTTPS.

### Clone Tooltip and Dialog
The `CloneButtonTooltip` displays repository URLs and provides a toggle between HTTPS and SSH [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:67-76](). For HTTPS, it offers a "Generate Clone Credentials" button [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:110-117]().

The `CloneCredentialDialog` manages the actual token generation:
1.  **Token Generation:** It uses a mutation to `POST /api/v1/user/tokens` [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:42]().
2.  **Display:** It presents the generated `access_token` as a password and the user's display name as the username [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:82-103]().
3.  **Standalone vs Managed:** In standalone mode, it generates a unique hash for the token UID [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:65-67]().

### Authentication Flow Diagram

```mermaid
graph TD
    subgraph "web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx"
        A["CloneButtonTooltip"] -- "Click Generate" --> B["CloneCredentialDialog"]
    end

    subgraph "web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx"
        B -- "Calls" --> C["genToken()"]
        C -- "mutate()" --> D["POST /api/v1/user/tokens"]
    end

    subgraph "Backend Controller Space"
        D -- "TokenController.Create" --> E["access_token"]
    end

    subgraph "UI State"
        E -- "setToken()" --> F["Display: Username & Password"]
    end
```
**Sources:** [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40-134](), [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:34-117]()

## Secret Management

Secrets are sensitive key-value pairs stored at the space level, typically used for CI/CD pipelines.

### Secret Lifecycle
The system provides a full CRUD interface for secrets:
*   **Listing:** `SecretList` displays secrets for a given space using the `/api/v1/spaces/{space}/+/secrets` endpoint [web/src/pages/SecretList/SecretList.tsx:67]().
*   **Creation:** `NewSecretModalButton` opens a dialog to define the secret name, value, and description [web/src/components/NewSecretModalButton/NewSecretModalButton.tsx:1-45]().
*   **Updating:** `useUpdateSecretModal` provides a `PATCH` mutation to `/api/v1/secrets/${space}/${secret?.identifier}/+` [web/src/components/UpdateSecretModal/UpdateSecretModal.tsx:52-55]().

### Secret Data Flow

```mermaid
sequenceDiagram
    participant UI as web/src/components/UpdateSecretModal/UpdateSecretModal.tsx
    participant Form as Formik (SecretFormData)
    participant API as useMutate (PATCH)
    participant Store as Backend SecretStore

    UI->>Form: Load existing TypesSecret [98-104]
    Form->>UI: User enters new value/description
    UI->>API: handleSubmit(formData) [57-78]
    API->>Store: PATCH /api/v1/secrets/{space}/{identifier}/+
    Store-->>API: 200 OK (TypesSecret)
    API-->>UI: showSuccess() [66-73]
    UI->>UI: hideModal() & postUpdate.current() [65-74]
```

**Sources:** [web/src/pages/SecretList/SecretList.tsx:52-187](), [web/src/components/UpdateSecretModal/UpdateSecretModal.tsx:45-201]()

## Key Implementation Details

| Component | Purpose | Key Hooks/Functions |
| :--- | :--- | :--- |
| `SignUp` | User registration | `useOnRegister` [web/src/pages/SignUp/SignUp.tsx:45]() |
| `AddNewMember` | RBAC management | `useMembershipAdd`, `useMembershipUpdate` [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:45-46]() |
| `CloneCredentialDialog` | HTTPS Git Auth | `genToken` [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:43]() |
| `useUpdateSecretModal` | Secret encryption/update | `updateSecret` (PATCH) [web/src/components/UpdateSecretModal/UpdateSecretModal.tsx:52]() |
| `SpaceSelector` | Namespace navigation | `useGet` (/api/v1/user/memberships) [web/src/components/SpaceSelector/SpaceSelector.tsx:62]() |
| `NewSpaceModalButton` | Space creation & import | `createSpace`, `importSpace` [web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx:110-117]() |

**Sources:** [web/src/pages/SignUp/SignUp.tsx:45](), [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx:45-46](), [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:43](), [web/src/components/UpdateSecretModal/UpdateSecretModal.tsx:52](), [web/src/components/SpaceSelector/SpaceSelector.tsx:62](), [web/src/components/NewSpaceModalButton/NewSpaceModalButton.tsx:110-117]()

---

# Page: Repository Settings and Security

# Repository Settings and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx)
- [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx](web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss](web/src/pages/RepositorySettings/RepositorySettings.module.scss)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts](web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/RepositorySettings.tsx](web/src/pages/RepositorySettings/RepositorySettings.tsx)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx)
- [web/src/pages/WebhookNew/WehookForm.module.scss](web/src/pages/WebhookNew/WehookForm.module.scss)

</details>



The Repository Settings and Security module provides the administrative interface for managing individual Gitness repositories. This subsystem handles repository lifecycle operations (rename, archive, delete), visibility controls, security scanning configurations, and branch protection policies. The UI is structured as a tabbed interface within the `RepositorySettings` component, centralizing all repository-level configurations.

### System Overview and UI Structure

The repository settings are primarily managed through the `RepositorySettings` component [web/src/pages/RepositorySettings/RepositorySettings.tsx:37-114](). It utilizes a tabbed layout to organize different administrative domains:

| Tab ID | Component | Responsibility |
| :--- | :--- | :--- |
| `general` | `GeneralSettingsContent` | Lifecycle, name, description, and visibility. |
| `labels` | `LabelsListing` | Management of repository-specific labels. |
| `protection-rules` | `ProtectionRulesListing` | Branch protection and merge restrictions. |
| `security` | `SecurityScanSettings` | Secret scanning and vulnerability detection. |

**Code Entity Mapping**

```mermaid
graph TD
    subgraph "Frontend Components"
        RS["RepositorySettings (RepositorySettings.tsx)"]
        GSC["GeneralSettingsContent (GeneralSettingsContent.tsx)"]
        SSS["SecurityScanSettings (SecurityScanSettings.tsx)"]
        PRL["ProtectionRulesListing (ProtectionRulesListing.tsx)"]
    end

    subgraph "Backend API Endpoints"
        R_GEN["/api/v1/repos/{path}/+/settings/general"]
        R_SEC["/api/v1/repos/{path}/+/settings/security"]
        R_PUB["/api/v1/repos/{path}/+/public-access"]
        R_PATCH["PATCH /api/v1/repos/{path}/+/"]
    end

    RS --> GSC
    RS --> SSS
    RS --> PRL
    GSC --> R_GEN
    GSC --> R_PUB
    GSC --> R_PATCH
    SSS --> R_SEC
```
Sources: [web/src/pages/RepositorySettings/RepositorySettings.tsx:50-80](), [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:76-96](), [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:73-82]()

---

### General Repository Settings

The `GeneralSettingsContent` component handles the core identity and lifecycle of a repository [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:59](). It allows administrators to modify the repository name, description, and default branch. It also manages the transition between `Public` and `Private` visibility states through a confirmation modal [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:119-188]().

Key functionalities include:
*   **Default Branch Management**: Changing the primary branch for the repository via `useDefaultBranchModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:65]().
*   **Archiving**: Marking a repository as read-only using `useArchiveRepoModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:73]().
*   **Deletion**: Permanent removal of the repository via `useDeleteRepoModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:61]().
*   **Public Access**: Toggling visibility via the `/public-access` endpoint [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:81-84]().

For details, see [General Repository Settings](#12.1).

---

### Security Scan Settings

Security configurations are handled by the `SecurityScanSettings` component [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:56](). This section allows users to toggle automated security features that run during the Git push lifecycle.

The system supports several security modes:
*   **Secret Scanning**: Detects hardcoded credentials and secrets in the codebase [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:142-151]().
*   **Vulnerability Scanning**: Identifies known vulnerabilities in dependencies. It supports modes defined in `VulnerabilityScanningType` such as `DETECT` or `DISABLED` [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:91-93]().
*   **Committer Identity Verification**: Ensures that the `Principal` pushing the code matches the committer identity in the Git history via `principal_committer_match` [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:94]().

**Security Configuration Flow**

```mermaid
sequenceDiagram
    participant User
    participant SSS as SecurityScanSettings
    participant API as Backend API
    
    User->>SSS: Toggle Secret Scanning
    SSS->>API: PATCH /settings/security (secret_scanning_enabled: true)
    API-->>SSS: Return updated SecuritySettings
    SSS->>SSS: handleSubmit() calls resetForm(updatedValues)
```
Sources: [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:84-112](), [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx:38-40]()

---

### Repository Summary

The `RepositorySummary` component provides a high-level overview of the repository's state, displayed in the folder content view [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:50](). It serves as a dashboard for administrative quick-links.

Key metrics displayed:
*   **Creation Date**: Formatted via `formatDate` [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:126]().
*   **Resource Counts**: Aggregated counts for commits, branches, tags, and open Pull Requests from `repoSummaryData` [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:152-164]().
*   **Metadata Navigation**: Uses `useHistory` to route users to branches, tags, or commit history pages [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:59-88]().

Sources: [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx:120-168](), [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss:17-78]()

---

### Branch Protection Rules

Branch protection is a critical security feature managed under the `SettingsTab.PROTECTION_RULES` tab [web/src/pages/RepositorySettings/RepositorySettings.tsx:71](). It interfaces with the `ProtectionRulesListing` component to define requirements for merging code, such as mandatory reviews, status checks, and restricted push access.

For details, see [Branch Protection Rules UI](#12.2).

---

# Page: General Repository Settings

# General Repository Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/repo/find.go](app/api/controller/repo/find.go)
- [app/api/controller/space/list_repositories.go](app/api/controller/space/list_repositories.go)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts](web/src/components/CloneButtonTooltip/CloneButtonTooltip.module.scss.d.ts)
- [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx](web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts](web/src/components/CloneCredentialDialog/CloneCredentialDialog.module.scss.d.ts)
- [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx](web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx)
- [web/src/components/CopyButton/CopyButton.tsx](web/src/components/CopyButton/CopyButton.tsx)
- [web/src/hooks/useGetRepositoryMetadata.ts](web/src/hooks/useGetRepositoryMetadata.ts)
- [web/src/pages/Repository/EmptyRepositoryInfo.tsx](web/src/pages/Repository/EmptyRepositoryInfo.tsx)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx](web/src/pages/Repository/RepositoryContent/FolderContent/RepositorySummary/RepositorySummary.tsx)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.module.scss.d.ts)
- [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx](web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx)
- [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx](web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss](web/src/pages/RepositorySettings/RepositorySettings.module.scss)
- [web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts](web/src/pages/RepositorySettings/RepositorySettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/RepositorySettings.tsx](web/src/pages/RepositorySettings/RepositorySettings.tsx)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.module.scss.d.ts)
- [web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx](web/src/pages/RepositorySettings/SecurityScanSettings/SecurityScanSettings.tsx)
- [web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx](web/src/pages/SpaceAccessControl/AddNewMember/AddNewMember.tsx)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts](web/src/pages/SpaceAccessControl/SpaceAccessControl.module.scss.d.ts)
- [web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx](web/src/pages/SpaceAccessControl/SpaceAccessControl.tsx)
- [web/src/pages/WebhookNew/WehookForm.module.scss](web/src/pages/WebhookNew/WehookForm.module.scss)

</details>



The General Repository Settings page provides administrative controls for a specific repository, allowing users to modify metadata, manage branch defaults, adjust visibility, and handle the repository lifecycle (archiving or deletion). It also integrates with the repository header to provide unified access to clone credentials and repository-wide information.

## Overview and Structure

The repository settings interface is organized into a tabbed layout managed by the `RepositorySettings` component [web/src/pages/RepositorySettings/RepositorySettings.tsx:37-114](). The general settings content is encapsulated in the `GeneralSettingsContent` component, which is the primary interface for repository metadata management [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:59-191]().

### Data Flow and Initialization
1.  **Metadata Retrieval**: The page uses the `useGetRepositoryMetadata` hook to fetch repository details (path, identifier, default branch, etc.) via the `/api/v1/repos/${repoPath}/+/` endpoint [web/src/hooks/useGetRepositoryMetadata.ts:29-50]().
2.  **State Management**: Repository metadata is cached using `jotai` atoms (`repoMetadataAtom`) to ensure consistency across the UI [web/src/hooks/useGetRepositoryMetadata.ts:51-75]().
3.  **Permissions**: Access to specific settings is controlled via the `usePermissionTranslate` hook, checking for `code_repo_edit` and `code_repo_delete` permissions [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:98-117]().

### UI Layout Components
| Component | Role |
| :--- | :--- |
| `RepositorySettings` | Main container with `Tabs` for General, Labels, Protection Rules, and Security [web/src/pages/RepositorySettings/RepositorySettings.tsx:50-80](). |
| `GeneralSettingsContent` | Form-based view for renaming, description updates, and branch management [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:192-205](). |
| `RepositoryPageHeader` | Displays the repository identifier and provides a summary view [web/src/pages/RepositorySettings/RepositorySettings.tsx:83-88](). |

**Sources:** [web/src/pages/RepositorySettings/RepositorySettings.tsx:37-114](), [web/src/hooks/useGetRepositoryMetadata.ts:29-75](), [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:59-117]()

---

## Repository Metadata and Visibility

The system allows users to modify the repository's identity and accessibility through the `GeneralSettingsContent` form.

### Rename and Description
The repository name and description are updated via a `PATCH` request to `/api/v1/repos/${repoMetadata?.path}/+/` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:76-79]().

### Visibility Management
Visibility (Public vs. Private) is toggled through a specialized endpoint `/api/v1/repos/${repoMetadata?.path}/+/public-access` using a `POST` verb [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:81-84](). 
*   **Public**: Accessible to all users in the instance.
*   **Private**: Restricted based on Space and Repository memberships.

The UI triggers a confirmation dialog (`ModalComponent`) before changing visibility to warn about the implications of making a repository public [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:119-188]().

### Default Branch Management
The default branch is managed via the `useDefaultBranchModal` hook. It allows users to select a new reference (branch) which the system then uses for initial cloning and default PR targets [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:64-65]().

**Sources:** [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:76-84](), [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:119-188]()

---

## Lifecycle Workflows: Archive and Delete

Harness Gitness implements specific workflows for decommissioning repositories to prevent accidental data loss.

### Archiving
Archiving puts the repository into a read-only state. The state is tracked via the `archived` boolean in `RepoRepositoryOutput` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:72](). The UI uses `useArchiveRepoModal` to handle the transition [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:73]().

### Deletion
Deletion is a destructive action managed by `useDeleteRepoModal` [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:61]().
1.  **Trigger**: User clicks the delete button in General Settings.
2.  **Confirmation**: A modal requires explicit confirmation.
3.  **Execution**: A `DELETE` request is sent to the backend repository controller.

**Sources:** [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:61-73]()

---

## Repository Header and Clone Options

The `RepositoryHeader` provides the primary interface for repository identity and access [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx:37-67]().

### Clone Options and Credentials
The `CloneButtonTooltip` provides URLs for HTTPS and SSH access [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40-106]().
*   **HTTPS URL**: Uses the standard repository path.
*   **SSH URL**: Only displayed if `CODE_SSH_ENABLED` is true or in standalone mode [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:45-46]().

### Credential Generation Flow
For HTTPS cloning, users often need personal access tokens. The `CloneCredentialDialog` automates this:
1.  **Token Generation**: Calls `POST /api/v1/user/tokens` to create a token [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:42-54]().
2.  **User Identity**: Displays the current user's display name and the generated token for easy copying [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:82-103]().

**Sources:** [web/src/pages/Repository/RepositoryHeader/RepositoryHeader.tsx:37-67](), [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40-106](), [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:42-103]()

---

## Technical Architecture Diagrams

### Data Flow: Metadata and Settings Update
This diagram shows how the frontend interacts with the backend controllers to update repository settings.

```mermaid
graph TD
    subgraph "Frontend_React_Space"
        GS["GeneralSettingsContent.tsx"]
        URM["useGetRepositoryMetadata.ts"]
        RM["repoMetadataAtom"]
    end

    subgraph "API_Layer_Code_Entity_Space"
        R_PATCH["PATCH /api/v1/repos/{path}/+/"]
        V_POST["POST /api/v1/repos/{path}/+/public-access"]
        S_GET["GET /api/v1/repos/{path}/+/settings/general"]
    end

    GS -- "mutate (Rename/Desc)" --> R_PATCH
    GS -- "mutate (Visibility)" --> V_POST
    URM -- "useGet (Initial Load)" --> S_GET
    S_GET -- "RepoRepositoryOutput" --> RM
    RM -- "Subscribe" --> GS
```
**Sources:** [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:76-96](), [web/src/hooks/useGetRepositoryMetadata.ts:47-51]()

### Clone Credential Workflow
This diagram bridges the UI interaction for cloning to the underlying principal and token services.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User clicks Generate Clone Credentials"]
    end

    subgraph "Code_Entity_Space"
        CBT["CloneButtonTooltip.tsx"]
        CCD["CloneCredentialDialog.tsx"]
        UT_API["POST /api/v1/user/tokens"]
        PrincipalStore["PrincipalStore (Backend)"]
    end

    User --> CBT
    CBT -- "setFlag(true)" --> CCD
    CCD -- "mutate({uid})" --> UT_API
    UT_API -- "Generates Token" --> PrincipalStore
    CCD -- "Display Token/Username" --> User
```
**Sources:** [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:108-131](), [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:34-54]()

---

## Component Summary Table

| File Path | Description | Key Code Entities |
| :--- | :--- | :--- |
| `web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx` | Main logic for general settings. | `GeneralSettingsContent`, `mutate`, `changeVisibility` |
| `web/src/hooks/useGetRepositoryMetadata.ts` | Centralized hook for repo data. | `useGetRepositoryMetadata`, `repoMetadataAtom` |
| `web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx` | Popover for clone URLs. | `CloneButtonTooltip`, `CloneType` |
| `web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx` | Dialog for generating git tokens. | `CloneCredentialDialog`, `genToken` |
| `web/src/pages/RepositorySettings/RepositorySettings.tsx` | Tabbed container for all settings. | `RepositorySettings`, `tabListArray` |

**Sources:** [web/src/pages/RepositorySettings/GeneralSettingsContent/GeneralSettingsContent.tsx:59](), [web/src/hooks/useGetRepositoryMetadata.ts:29](), [web/src/components/CloneButtonTooltip/CloneButtonTooltip.tsx:40](), [web/src/components/CloneCredentialDialog/CloneCredentialDialog.tsx:34](), [web/src/pages/RepositorySettings/RepositorySettings.tsx:37]()

---

# Page: Branch Protection Rules UI

# Branch Protection Rules UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/services/protection/rule_branch.go](app/services/protection/rule_branch.go)
- [app/services/protection/rule_branch_test.go](app/services/protection/rule_branch_test.go)
- [app/services/protection/rule_tag.go](app/services/protection/rule_tag.go)
- [app/services/protection/service.go](app/services/protection/service.go)
- [app/services/protection/service_test.go](app/services/protection/service_test.go)
- [app/services/protection/set_branch.go](app/services/protection/set_branch.go)
- [app/services/protection/set_branch_test.go](app/services/protection/set_branch_test.go)
- [app/services/protection/verify_pullreq.go](app/services/protection/verify_pullreq.go)
- [app/services/protection/verify_pullreq_test.go](app/services/protection/verify_pullreq_test.go)
- [app/services/rules/common.go](app/services/rules/common.go)
- [app/services/rules/create.go](app/services/rules/create.go)
- [app/services/rules/delete.go](app/services/rules/delete.go)
- [app/services/rules/find.go](app/services/rules/find.go)
- [app/services/rules/list.go](app/services/rules/list.go)
- [app/services/rules/service.go](app/services/rules/service.go)
- [app/services/rules/update.go](app/services/rules/update.go)
- [app/services/rules/wire.go](app/services/rules/wire.go)
- [types/rule.go](types/rule.go)
- [web/src/components/NoResultCard/NoResultCard.module.scss](web/src/components/NoResultCard/NoResultCard.module.scss)
- [web/src/components/NoResultCard/NoResultCard.tsx](web/src/components/NoResultCard/NoResultCard.tsx)
- [web/src/components/ResourceListingPagination/ResourceListingPagination.tsx](web/src/components/ResourceListingPagination/ResourceListingPagination.tsx)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.module.scss.d.ts)
- [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx](web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx)
- [web/src/hooks/useUpdateQueryParams.ts](web/src/hooks/useUpdateQueryParams.ts)
- [web/src/icons/Launch.svg](web/src/icons/Launch.svg)
- [web/src/pages/PullRequests/PullRequests.module.scss](web/src/pages/PullRequests/PullRequests.module.scss)
- [web/src/pages/PullRequests/PullRequests.module.scss.d.ts](web/src/pages/PullRequests/PullRequests.module.scss.d.ts)
- [web/src/pages/PullRequests/PullRequests.tsx](web/src/pages/PullRequests/PullRequests.tsx)
- [web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx](web/src/pages/PullRequests/PullRequestsContentHeader/PullRequestsContentHeader.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx](web/src/pages/RepositoriesListing/FeatureMap/FeatureMap.tsx)
- [web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json](web/src/pages/RepositoriesListing/FeatureMap/featureRoadmap.json)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss)
- [web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts](web/src/pages/RepositoriesListing/RepositoriesListing.module.scss.d.ts)
- [web/src/pages/RepositoriesListing/RepositoriesListing.tsx](web/src/pages/RepositoriesListing/RepositoriesListing.tsx)
- [web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx](web/src/pages/RepositoryBranches/RepositoryBranchesContent/RepositoryBranchesContent.tsx)
- [web/src/pages/RepositoryCommits/RepositoryCommits.tsx](web/src/pages/RepositoryCommits/RepositoryCommits.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx](web/src/pages/RepositoryTags/RepositoryTagsContent/RepositoryTagsContent.tsx)
- [web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx](web/src/pages/RepositoryTags/RepositoryTagsContentHeader/RepositoryTagsContentHeader.tsx)
- [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx](web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx)
- [web/src/pages/WebhookNew/WehookForm.tsx](web/src/pages/WebhookNew/WehookForm.tsx)
- [web/src/pages/Webhooks/Webhooks.module.scss](web/src/pages/Webhooks/Webhooks.module.scss)
- [web/src/pages/Webhooks/Webhooks.module.scss.d.ts](web/src/pages/Webhooks/Webhooks.module.scss.d.ts)
- [web/src/pages/Webhooks/Webhooks.tsx](web/src/pages/Webhooks/Webhooks.tsx)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.module.scss.d.ts)
- [web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx](web/src/pages/Webhooks/WebhooksHeader/WebhooksHeader.tsx)

</details>



The Branch Protection Rules UI provides a comprehensive management interface for defining, editing, and enforcing policies on Git references (branches and tags) and repository pull request workflows. It bridges the frontend configuration forms with a backend protection engine that intercepts Git operations and Pull Request actions to ensure compliance.

## Overview and Purpose

Branch protection rules allow repository administrators to enforce workflows, such as requiring pull request reviews, requiring specific status checks to pass, or blocking force pushes. The UI allows users to define these rules at both the repository and space (namespace) levels.

### Key Components
*   **Rule Management UI**: Interfaces for listing, creating, and updating rules.
*   **Protection Service**: Backend logic that validates incoming Git operations and PR merges against defined rules [app/services/protection/service.go:72]().
*   **Merge Verifier**: Specialized logic to determine if a Pull Request satisfies all protection requirements (approvals, comments, etc.) [app/services/protection/verify_pullreq.go:33]().
*   **Violation Feedback**: Frontend modals and CLI messages that inform users why an operation was blocked [web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx:28]().

---

## Data Flow: Rule Creation and Enforcement

The lifecycle of a protection rule starts in the UI and ends with enforcement in the Git engine or Pull Request service.

### 1. Rule Configuration Flow
When a user creates a rule in the UI, the frontend sends a payload to the rules service.

| Field | Description | Source |
| :--- | :--- | :--- |
| `Type` | The type of protection (e.g., `branch`, `tag`, `push`). | [app/services/protection/rule_branch.go:26]() |
| `Pattern` | Glob or regex pattern for matching branches/tags. | [app/services/protection/service.go:81]() |
| `Definition` | A JSON blob containing specific rule logic like approval counts. | [app/services/protection/service.go:124]() |

### 2. Pull Request Enforcement Flow
When a PR is evaluated for mergeability, the `MergeVerifier` is invoked.

```mermaid
sequenceDiagram
    participant UI as Pull Request UI
    participant PR as Pull Request Service
    participant PM as Protection Manager
    participant BV as Branch Verifier

    UI->>PR: Attempt Merge
    PR->>PM: ListRepoBranchRules(RepoID)
    PM->>BV: MergeVerify(ctx, input)
    Note over BV: Checks Approvals, Checks, Comments
    BV-->>PR: Return RuleViolations
    PR-->>UI: 422 Unprocessable Entity + Violations
    UI->>UI: Show RuleViolationAlertModal
```
*Sources: [app/services/protection/service.go:234-247](), [app/services/protection/rule_branch.go:41-60](), [app/services/protection/verify_pullreq.go:170-200]()*

---

## Backend Implementation

### Rule Definitions
Rules are defined as structured types that implement the `Definition` interface. The `Branch` rule type is the most complex, encompassing lifecycle, pull request, and bypass settings.

*   **Branch Definition**: Contains `Bypass`, `PullReq`, and `Lifecycle` definitions [app/services/protection/rule_branch.go:29-33]().
*   **Sanitization**: Rules are sanitized before persistence to ensure patterns are valid and parents (Space vs Repo) are supported [app/services/protection/rule_branch.go:197-220]().

### Pull Request Verification Logic
The `DefPullReq.MergeVerify` function is the core of the PR protection logic. It checks several conditions:

*   **Approvals**: Validates `MinimumRequiredCount` and `RequireLatestCommit` [app/services/protection/verify_pullreq.go:183-190]().
*   **Status Checks**: Ensures all `RequiredIdentifiers` from the rule match successful `CheckResults` [app/services/protection/verify_pullreq.go:164]().
*   **Comment Resolution**: Blocks merge if `RequireResolveAll` is true and unresolved comments exist [app/services/protection/verify_pullreq.go:179]().
*   **Merge Strategies**: Restricts allowed merge methods (Merge, Squash, Rebase) [app/services/protection/verify_pullreq.go:157]().

### Bypass Mechanism
Rules include a `DefBypass` structure allowing specific users or user groups to skip enforcement. The `matches` function determines if the current actor can bypass a rule [app/services/protection/rule_branch.go:52-57]().

---

## Frontend Implementation

### Rule Violation Alert Modal
The `RuleViolationAlertModal` is the primary UI component for surfacing protection failures. It maps backend violation codes to human-readable strings.

*   **Component**: `web/src/components/RuleViolationAlertModal/RuleViolationAlertModal.tsx`
*   **Usage**: Triggered when API calls return a `422` status with a `rule_violations` payload.

### Dry-Run Rule Checks
To provide a better UX, the UI often performs "dry runs" before an action is finalized. For example, when deleting a tag, the UI calls the delete API with `dry_run_rules: true` to check for violations without actually deleting the resource [web/src/pages/RepositoryTags/TagsContent/TagsContent.tsx:151-180]().

---

## Code Entity Map

The following diagrams map the logical protection concepts to their specific implementation classes and interfaces.

### Natural Language to Code Entity Space: Rule Structures

```mermaid
classDiagram
    class BranchRule {
        <<Entity>>
        +DefBypass Bypass
        +DefPullReq PullReq
        +DefBranchLifecycle Lifecycle
    }
    class DefPullReq {
        <<Sub-Definition>>
        +DefApprovals Approvals
        +DefStatusChecks StatusChecks
        +DefMerge Merge
    }
    class MergeVerifier {
        <<Interface>>
        +MergeVerify()
    }
    class ProtectionManager {
        <<Service>>
        +ListRepoBranchRules()
        +FilterBranchProtection()
    }

    BranchRule "1" *-- "1" DefPullReq : contains
    BranchRule ..|> MergeVerifier : implements
    ProtectionManager --> BranchRule : manages
```
*Sources: [app/services/protection/rule_branch.go:29](), [app/services/protection/verify_pullreq.go:33](), [app/services/protection/service.go:72]()*

### Protection Verification Flow

```mermaid
flowchart LR
    subgraph "Request Layer"
        PRH["PullReq Merge Handler"]
    end
    subgraph "Protection Service"
        PM["Manager.ListRepoBranchRules"]
        BR["Branch.MergeVerify"]
        PRV["DefPullReq.MergeVerify"]
    end
    subgraph "Validation Logic"
        AC["Check Approvals"]
        SC["Check Status Identifiers"]
        CR["Check Comment Resolution"]
    end

    PRH --> PM
    PM --> BR
    BR --> PRV
    PRV --> AC
    PRV --> SC
    PRV --> CR
```
*Sources: [app/services/protection/service.go:234](), [app/services/protection/rule_branch.go:41](), [app/services/protection/verify_pullreq.go:170]()*

---

## Pull Request Protection Codes

The backend uses specific strings to identify different types of rule violations.

| Code | Description | Implementation |
| :--- | :--- | :--- |
| `pullreq.approvals.require_minimum_count` | Insufficient number of approvals. | [app/services/protection/verify_pullreq.go:144]() |
| `pullreq.status_checks.required_identifiers` | Required CI/status checks have not passed. | [app/services/protection/verify_pullreq.go:164]() |
| `pullreq.comments.require_resolve_all` | There are unresolved comments in the PR. | [app/services/protection/verify_pullreq.go:163]() |
| `pullreq.merge.strategies_allowed` | The selected merge method is not permitted. | [app/services/protection/verify_pullreq.go:157]() |
| `pullreq.merge_queue.branch_change_block` | Blocked due to merge queue requirements. | [app/services/protection/verify_pullreq.go:161]() |

---

## Summary of Key Functions

| Function | Location | Purpose |
| :--- | :--- | :--- |
| `MergeVerify` | `app/services/protection/verify_pullreq.go` | Evaluates if a PR meets all protection requirements for merging. |
| `RefChangeVerify` | `app/services/protection/rule_branch.go` | Checks if branch creation/deletion/updates are allowed. |
| `ListRepoBranchRules` | `app/services/protection/service.go` | Retrieves all active branch rules for a repository. |
| `useRuleViolationCheck` | `web/src/hooks/useRuleViolationCheck.ts` | React hook for managing violation state in UI components. |
| `Sanitize` | `app/services/protection/rule_branch.go` | Validates rule configuration before it is saved to the database. |

*Sources: [app/services/protection/verify_pullreq.go:170](), [app/services/protection/rule_branch.go:114](), [app/services/protection/service.go:234](), [app/services/protection/rule_branch.go:197]()*

---

# Page: Infrastructure and Deployment

# Infrastructure and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [app/api/request/context.go](app/api/request/context.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



The Harness Gitness platform is designed as a portable, high-performance DevOps platform. The infrastructure supports multiple deployment modes, ranging from single-binary local execution to containerized orchestration via Kubernetes. This section documents the build system, containerization strategies, and developer tooling that facilitate the platform's lifecycle.

## Deployment Infrastructure

Gitness is primarily distributed as a multi-architecture Docker image. The deployment strategy focuses on an "all-in-one" approach where the frontend, backend, and integrated services (like the Git engine and SSH server) are bundled together.

### Containerization
The platform utilizes multi-stage Dockerfiles to produce lean production images.
*   **Web Build**: Compiles the React frontend using Node 16 [Dockerfile:4-17]().
*   **Go Builder**: Compiles the backend binary with `CGO_ENABLED=1` for SQLite support and injects versioning metadata (Git commit, major/minor/patch versions) via `LDFLAGS` [Dockerfile:21-62]().
*   **Final Image**: Uses an `alpine/git:2.49.1` base to provide necessary Git binaries, exposes ports `3000` (HTTP) and `3022` (SSH), and sets default environment variables for database and storage paths [Dockerfile:72-96]().
*   **UIv2 Support**: An alternative `Dockerfile.uiv2` exists to build images using the `harness/opensource-ui` standalone assets [Dockerfile.uiv2:6-31]().

### Environment Configuration
The application is configured via environment variables. For local development, these are typically stored in a `.local.env` file and loaded via the `Makefile` [Makefile:11-14](). Key configurations include:
*   **Database**: Selection between `sqlite3` and `postgres` drivers [Dockerfile:81-82]().
*   **Storage**: Configuration for the Git root and registry filesystem root [Dockerfile:79-80]().
*   **SSH**: Settings for the internal SSH server used for Git operations [ssh/server.go:88-108]().

For details on Kubernetes deployment and advanced Docker configurations, see [Docker and Helm Deployment](#13.1).

## Build System and Developer Tooling

The Gitness build system is centered around a `Makefile` that orchestrates code generation, linting, and binary compilation.

### Build Pipeline and Tools
The system relies on several Go-based tools for code generation and maintenance:
*   **Wire**: Used for compile-time dependency injection [Makefile:171-173]().
*   **Dbmate**: Manages database migrations [Makefile:175-177]().
*   **Golangci-lint**: Executes the linting suite during CI and local development [Makefile:120-131]().
*   **Mockery**: Generates mocks for controller testing [Makefile:140-141]().

### Local Development Workflow
Developers can run the full suite of services locally by compiling the binary directly [Makefile:45-48]().
*   **Git Hooks**: The project uses `.githooks` to enforce pre-commit checks and standard commit message templates [Makefile:24-26]().
*   **CI Linter**: A GitHub Actions workflow (`ci-lint.yml`) runs `golangci-lint` and `yarn check:all` on every pull request [.github/workflows/ci-lint.yml:1-30]().
*   **Dependency Management**: Dependencies are managed via `go.mod` [go.mod:1-102]() and `go.tool.mod` for build-time tools [go.tool.mod:1-8]().

For details on Makefile targets and environment setup, see [Build System and Developer Tooling](#13.2).

## System Component Mapping

The following diagram bridges the high-level infrastructure concepts to the specific code entities and files that implement them.

### Infrastructure to Code Mapping
| Infrastructure Concept | Code Entity / File | Description |
| :--- | :--- | :--- |
| **Main Entrypoint** | `cmd/gitness` | The primary package for the all-in-one binary [Dockerfile:62](). |
| **SSH Server** | `ssh.Server` | Internal SSH server for Git protocol support [ssh/server.go:88](). |
| **Dependency Injection** | `cmd/gitness/wire_gen.go` | Generated wiring for all system components [Makefile:146-152](). |
| **Version Metadata** | `version.GitCommit` | Variables populated during build time via `LDFLAGS` [Dockerfile:59](). |
| **SCM Provider Logic** | `importer.getScmClientWithTransport` | Factory for creating SCM clients (GitHub, GitLab, etc.) [app/services/importer/provider.go:141](). |

### Build and Execution Flow
This diagram illustrates how the `Makefile` and `Dockerfile` interact with the source code to produce the final executable.

```mermaid
graph TD
    subgraph "Source_Space"
        A["cmd/gitness/wire.go"]
        B["web/package.json"]
        C[".local.env"]
    end

    subgraph "Build_Space_Makefile"
        D["make_wire"] --> E["wire_gen.go"]
        F["make_web-build"] --> G["web/dist/"]
        H["make_build"] --> I["gitness_binary"]
    end

    subgraph "Runtime_Space"
        I --> J["gitness_server_cmd"]
        J --> K["ssh_Server_Listen"]
        J --> L["http_Handler"]
    end

    A -- "Wire_Tool" --> E
    B -- "Yarn_Build" --> G
    E -- "Go_Build" --> I
    G -- "Docker_COPY" --> I
    C -- "Load_Env" --> J
```
**Sources:** [Makefile:41-48](), [Dockerfile:41-62](), [ssh/server.go:137-177]().

## Deployment Logic Association
The following diagram maps deployment configurations to the specific logic in the codebase that consumes them.

```mermaid
graph LR
    subgraph "Configuration_Environment"
        V1["GITNESS_DATABASE_DRIVER"]
        V2["GITNESS_SSH_ENABLE"]
        V3["GITNESS_GIT_ROOT"]
    end

    subgraph "Code_Logic"
        L1["cmd/gitness/main"]
        L2["ssh_Server_sanitize"]
        L3["Dockerfile_ENV"]
    end

    V1 --> L1
    V2 --> L2
    V3 --> L3

    L1 -- "Selects" --> D1["sqlite3_or_postgres"]
    L2 -- "Configures" --> D2["ssh_internal_server"]
    L3 -- "Sets_Defaults" --> D3["/data_volume"]
```
**Sources:** [ssh/server.go:110-135](), [Dockerfile:78-89](), [go.mod:54-65]().

---

**Child Pages:**
*   [Docker and Helm Deployment](#13.1)
*   [Build System and Developer Tooling](#13.2)

---

# Page: Docker and Helm Deployment

# Docker and Helm Deployment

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
- [app/pipeline/runner/runner.go](app/pipeline/runner/runner.go)
- [app/pipeline/runner/runner_test.go](app/pipeline/runner/runner_test.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [infraprovider/docker_client_factory.go](infraprovider/docker_client_factory.go)
- [infraprovider/docker_client_factory_test.go](infraprovider/docker_client_factory_test.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



This page documents the containerization and orchestration strategies for the Harness Gitness platform. It covers the multi-stage Docker build process, environment configuration, and the CI pipelines used to ensure code quality across the backend and frontend.

## Dockerfile Configurations

The repository provides two primary Dockerfile configurations to support different frontend versions while maintaining a consistent backend build process.

### Standard Dockerfile
The primary `Dockerfile` utilizes a multi-stage build to produce a lean production image. It consists of four distinct stages:
1.  **web**: Builds the React-based user interface using Node.js 16 and Yarn [Dockerfile:4-17]().
2.  **builder**: Compiles the Go backend using `golang:1.26.5-alpine3.23`. It installs necessary tools like `protoc` and `build-base`, fetches dependencies via `go mod`, and builds the static binary with specific versioning metadata injected via `LDFLAGS` [Dockerfile:21-62]().
3.  **cert-image**: A minimal stage to fetch up-to-date CA certificates using `alpine:latest` [Dockerfile:65-68]().
4.  **final**: The runtime image based on `alpine/git:2.49.1`. It configures default environment variables for SQLite, Git storage, and SSH, and sets the entrypoint to `/app/gitness server` [Dockerfile:72-96]().

### Dockerfile.uiv2
`Dockerfile.uiv2` is a specialized configuration used for testing or deploying the next-generation UI (UIv2). Instead of building the web assets from source, it pulls pre-built assets from a standalone image (`harness/opensource-ui:standalone.alpha.480`) and injects them into the standard Gitness backend build [Dockerfile.uiv2:6-31]().

### Docker Build Flow
The following diagram illustrates the data flow and stage dependencies within the standard Docker build process.

**Docker Build Pipeline Architecture**
```mermaid
graph TD
    subgraph "Stage: web (node:16)"
        W1["COPY web/package.json"] --> W2["yarn install"]
        W2 --> W3["yarn build"]
        W3 --> W4["/usr/src/app/dist"]
    end

    subgraph "Stage: builder (golang:1.26.5-alpine)"
        B1["make dep & make tools"] --> B2["COPY . ."]
        W4 -- "COPY --from=web" --> B3["/app/web/dist"]
        B2 --> B3
        B3 --> B4["go build -o ./gitness ./cmd/gitness"]
    end

    subgraph "Stage: cert-image"
        C1["apk add ca-certificates"]
    end

    subgraph "Stage: final (alpine/git:2.49.1)"
        B4 -- "COPY --from=builder" --> F1["/app/gitness"]
        C1 -- "COPY --from=cert-image" --> F2["/etc/ssl/certs/"]
        F1 --> F3["ENTRYPOINT [server]"]
        F2 --> F3
    end
```
Sources: [Dockerfile:4-96](), [Dockerfile.uiv2:6-86]()

## Environment Configuration

Gitness is configured primarily through environment variables. For local development and standalone Docker runs, these are often managed via a `.local.env` file.

### Key Configuration Variables
| Variable | Description | Default/Example |
| :--- | :--- | :--- |
| `GITNESS_DATABASE_DRIVER` | Database engine (sqlite3 or postgres) | `sqlite3` [Dockerfile:81]() |
| `GITNESS_DATABASE_DATASOURCE` | Connection string or file path | `/data/database.sqlite` [Dockerfile:82]() |
| `GITNESS_GIT_ROOT` | Path where Git repositories are stored | `/data` [Dockerfile:79]() |
| `GITNESS_DOCKER_HOST` | Socket path for CI pipeline execution | `unix:///var/run/docker.sock` [.local.env:25]() |
| `GITNESS_SSH_ENABLE` | Enables the internal SSH server for Git | `true` [Dockerfile:87]() |
| `GITNESS_REGISTRY_STORAGE_TYPE` | Storage backend for artifacts | `filesystem` [.local.env:36]() |

### Docker Socket Negotiation
The application includes logic to automatically negotiate the Docker API version with the host daemon. This is critical for compatibility with various runtimes like Colima, Rancher Desktop, or native Linux Docker [README:94-106](). The `dockerOpts` function in the runner subsystem handles this by calling `dockerclient.WithAPIVersionNegotiation()` [app/pipeline/runner/runner.go:55-71]().

Sources: [.local.env:1-40](), [app/pipeline/runner/runner.go:55-71](), [Dockerfile:78-89]()

## CI Lint Workflow

The project uses GitHub Actions to enforce code quality through the `ci-lint.yml` workflow. This pipeline runs on every push to `main` and on all pull requests [.github/workflows/ci-lint.yml:2-9]().

### Workflow Jobs
1.  **web**: Focuses on the frontend. It installs dependencies using Yarn and executes `yarn check:all` to run linters and type checks before attempting a production build [.github/workflows/ci-lint.yml:15-30]().
2.  **gitness**: Focuses on the Go backend. It utilizes `golangci-lint-action` (specifically version `v1.64.5`) to run a comprehensive suite of Go linters against the codebase [.github/workflows/ci-lint.yml:31-47]().

**CI Pipeline Entity Map**
```mermaid
graph LR
    subgraph "GitHub Actions: CI Linter"
        Trigger["on: push/pull_request"] --> JobWeb["Job: web"]
        Trigger --> JobGo["Job: gitness"]
        
        subgraph "Frontend Validation"
            JobWeb --> Y1["yarn install"]
            Y1 --> Y2["yarn check:all"]
            Y2 --> Y3["yarn build"]
        end

        subgraph "Backend Validation"
            JobGo --> G1["golangci-lint"]
            G1 --> G2["go-version: 1.26.4"]
        end
    end

    subgraph "Codebase Entities"
        Y2 -- "Validates" --> TS["web/src/**/*.ts"]
        G1 -- "Validates" --> GO["**/*.go"]
        TS -.-> WebDir["/web"]
        GO -.-> CmdDir["/cmd/gitness"]
    end
```
Sources: [.github/workflows/ci-lint.yml:1-67](), [go.tool.mod:3-6]()

## Kubernetes and Helm Deployment

While the primary repository focus is on the core application logic, it supports deployment to Kubernetes via Helm (typically located in `charts/gitness`).

### Resource Management
The deployment requires persistent storage for both the database (if using SQLite) and the Git repository root. The Docker image defines `/data` as a volume to ensure persistence across container restarts [Dockerfile:76](). In a Kubernetes context, this is typically mapped to a `PersistentVolumeClaim` (PVC).

### Port Mapping
The container exposes two primary ports:
-   **3000**: The main HTTP port for the UI and REST API [Dockerfile:93]().
-   **3022**: The SSH port for Git operations [Dockerfile:94]().

### Integration with Docker Runtimes
For CI pipelines to function within a Kubernetes/Docker environment, Gitness requires access to a Docker daemon. The `NewExecutionRunner` function initializes the pipeline runtime, configuring `extraHosts` (e.g., `host.docker.internal:host-gateway`) for non-Darwin systems to allow containers to communicate back to the Gitness server [app/pipeline/runner/runner.go:73-83]().

Sources: [Dockerfile:75-96](), [app/pipeline/runner/runner.go:73-141](), [README:14-22]()

---

# Page: Build System and Developer Tooling

# Build System and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/ci-lint.yml](.github/workflows/ci-lint.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.uiv2](Dockerfile.uiv2)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [app/api/request/context.go](app/api/request/context.go)
- [app/services/importer/provider.go](app/services/importer/provider.go)
- [app/services/importer/provider_test.go](app/services/importer/provider_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.tool.mod](go.tool.mod)
- [go.tool.sum](go.tool.sum)
- [ssh/log.go](ssh/log.go)
- [ssh/middleware.go](ssh/middleware.go)
- [ssh/server.go](ssh/server.go)
- [ssh/wire.go](ssh/wire.go)
- [types/enum/user_test.go](types/enum/user_test.go)
- [version/version.go](version/version.go)

</details>



This page documents the infrastructure supporting the development, building, and maintenance of the Harness Gitness platform. It covers the automation provided by the `Makefile`, local development configurations, containerization, and the scripts responsible for code generation and environment consistency.

## Makefile and Build Automation

The project uses a central `Makefile` to manage the lifecycle of the application, from dependency installation to binary compilation and testing.

### Key Makefile Targets

The build system categorizes tasks into initialization, building, testing, and formatting.

| Target | Description | Implementation |
| :--- | :--- | :--- |
| `init` | Configures local git hooks and commit templates. | `git config core.hooksPath .githooks` [Makefile:24-26]() |
| `dep` | Downloads Go modules and installs `wire` and `dbmate`. | `go mod download` [Makefile:28-31]() |
| `build` | Triggers code generation and compiles the main binary. | `go build -o ./gitness ./cmd/gitness` [Makefile:45-47]() |
| `web-build` | Builds the React frontend assets. | `cd web && yarn install && yarn build` [Makefile:41-43]() |
| `generate` | Orchestrates code generation (mocks and DI). | Calls `wire` and `generate-mocks` [Makefile:140-146]() |
| `lint` | Runs `golangci-lint` with a 5-minute timeout. | `go tool -modfile=go.tool.mod golangci-lint run` [Makefile:120-123]() |
| `ar-conformance-test` | Runs OCI artifact registry compliance tests. | Executes `./registry/tests/conformance_test.sh` [Makefile:66-74]() |

### Code Generation Workflow
The backend relies heavily on `google/wire` for compile-time dependency injection. The `Makefile` ensures that `cmd/gitness/wire_gen.go` is updated whenever the definitions in `cmd/gitness/wire.go` change.

**Build and Generation Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        W["cmd/gitness/wire.go"]
        M["registry/app/api/controller/.mockery.yaml"]
    end

    subgraph "Tooling Space"
        WT["google/wire"]
        MT["mockery"]
    end

    subgraph "Generated Space"
        WG["cmd/gitness/wire_gen.go"]
        MG["Generated Mocks"]
    end

    W -->|make wire| WT
    WT --> WG
    M -->|make generate-mocks| MT
    MT --> MG
    WG -->|go build| B["gitness binary"]
```
Sources: [Makefile:140-153](), [go.mod:44]()

## Developer Environment Configuration

### Local Environment Loading
The `Makefile` automatically detects and exports environment variables from a `.local.env` file if it exists in the root directory.
Sources: [Makefile:11-14]()

### Pre-commit Hooks
The project enforces code quality via a custom git hook located in `.githooks/pre-commit`. When initialized via `make init`, this script runs automatically before every commit.

1.  **File Filtering**: It identifies staged `.go` files using `git diff --cached`.
2.  **Validation**: It executes `make format` and `make lint`.
3.  **Auto-Staging**: If formatting changes are made, the hook automatically runs `git add` on those files.

Sources: [Makefile:24-27](), [Makefile:101-131]()

## Containerization and Deployment Infrastructure

Gitness provides multiple Dockerfile configurations to support different frontend builds and architectures.

### Multi-Stage Build Process
The standard `Dockerfile` uses a multi-stage approach to build both the web frontend and the Go backend, resulting in a minimal final image based on `alpine/git`.

| Stage | Purpose | Details |
| :--- | :--- | :--- |
| `web` | Frontend Build | Uses `node:16` to run `yarn build`. [Dockerfile:4-17]() |
| `builder` | Backend Build | Uses `golang:1.26.5-alpine` to compile `cmd/gitness`. [Dockerfile:21-63]() |
| `final` | Runtime | Packages the binary, CA certs, and default env. [Dockerfile:72-96]() |

### Architecture and Drivers
The Docker image is configured by default to use `sqlite3` for the database and `/data` for persistence.

*   **Database**: `GITNESS_DATABASE_DRIVER=sqlite3` [Dockerfile:81]()
*   **Git Root**: `GITNESS_GIT_ROOT=/data` [Dockerfile:79]()
*   **Registry**: `GITNESS_REGISTRY_FILESYSTEM_ROOT_DIRECTORY=/data/registry` [Dockerfile:80]()

### Alternative UI Builds
`Dockerfile.uiv2` provides an alternative build that pulls a pre-compiled UI image (`harness/opensource-ui`) instead of building the web assets from source.
Sources: [Dockerfile.uiv2:6-31]()

## Database Driver Selection

Gitness supports both SQLite and PostgreSQL. The selection is handled via Go build tags and specific driver imports in the `go.mod` file.

*   **SQLite Support**: Uses `github.com/mattn/go-sqlite3`. [go.mod:65]()
*   **PostgreSQL Support**: Uses `github.com/lib/pq` and `github.com/jackc/pgx/v5`. [go.mod:59](), [go.mod:54]()
*   **Query Building**: The project utilizes `github.com/Masterminds/squirrel` for generating SQL queries compatible with multiple dialects. [go.mod:8]()

## CI Pipeline and Linting

The project uses GitHub Actions for continuous integration, defined in `.github/workflows/ci-lint.yml`.

**CI Workflow Association**
```mermaid
graph LR
    subgraph "CI Pipeline [ci-lint.yml]"
        WJ["web job"]
        GJ["gitness job"]
    end

    subgraph "Code Entities"
        Y["web/yarn.lock"]
        G["go.mod"]
        L["golangci-lint"]
    end

    WJ -->|uses| Y
    GJ -->|uses| G
    GJ -->|executes| L
```

*   **Web Linting**: Runs `yarn check:all` and `yarn build` using Node 16. [.github/workflows/ci-lint.yml:15-30]()
*   **Go Linting**: Uses `golangci-lint-action` (v1.64.5) to validate backend code quality. [.github/workflows/ci-lint.yml:31-67]()

## File Exclusion Patterns
The project maintains strict `.gitignore` and `.dockerignore` files to prevent environment-specific data from leaking.

*   **Database Files**: `*.sqlite`, `*.sqlite3`, and `test.db` are ignored. [/.gitignore:6-7](), [/.dockerignore:1-2]()
*   **Secrets**: `.env`, `*.rsa`, and `*.rsa.pub` are excluded. [/.gitignore:5,20-21](), [/.dockerignore:8-9]()
*   **Build Artifacts**: `web/dist`, `web/node_modules`, and the compiled `gitness` binary are ignored. [/.gitignore:8-9,30](), [/.dockerignore:3-5,12]()

Sources: [/.gitignore:1-52](), [/.dockerignore:1-12](), [go.mod:1-102]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/gitspace/action.go](app/api/controller/gitspace/action.go)
- [app/api/controller/gitspace/controller.go](app/api/controller/gitspace/controller.go)
- [app/api/controller/gitspace/create.go](app/api/controller/gitspace/create.go)
- [app/api/controller/gitspace/delete.go](app/api/controller/gitspace/delete.go)
- [app/api/controller/gitspace/find.go](app/api/controller/gitspace/find.go)
- [app/api/controller/gitspace/wire.go](app/api/controller/gitspace/wire.go)
- [app/api/controller/infraprovider/controller.go](app/api/controller/infraprovider/controller.go)
- [app/api/controller/infraprovider/wire.go](app/api/controller/infraprovider/wire.go)
- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/controller/repo/controller.go](app/api/controller/repo/controller.go)
- [app/api/controller/repo/wire.go](app/api/controller/repo/wire.go)
- [app/api/controller/space/controller.go](app/api/controller/space/controller.go)
- [app/api/controller/space/list_gitspaces.go](app/api/controller/space/list_gitspaces.go)
- [app/api/controller/space/wire.go](app/api/controller/space/wire.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/router/api.go](app/router/api.go)
- [app/services/gitspace/find.go](app/services/gitspace/find.go)
- [app/services/gitspace/gitspace.go](app/services/gitspace/gitspace.go)
- [app/services/gitspacedeleteevent/handler.go](app/services/gitspacedeleteevent/handler.go)
- [app/services/gitspaceinfraevent/handler.go](app/services/gitspaceinfraevent/handler.go)
- [app/services/importer/wire.go](app/services/importer/wire.go)
- [app/services/infraprovider/find.go](app/services/infraprovider/find.go)
- [app/services/infraprovider/infraprovider.go](app/services/infraprovider/infraprovider.go)
- [app/services/infraprovider/list.go](app/services/infraprovider/list.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/services/wire.go](app/services/wire.go)
- [app/store/database.go](app/store/database.go)
- [app/store/database/gitspace_config.go](app/store/database/gitspace_config.go)
- [app/store/database/gitspace_instance.go](app/store/database/gitspace_instance.go)
- [app/store/database/infra_provider_config.go](app/store/database/infra_provider_config.go)
- [app/store/database/infra_provider_resource.go](app/store/database/infra_provider_resource.go)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [app/store/database/wire.go](app/store/database/wire.go)
- [cli/operations/server/config.go](cli/operations/server/config.go)
- [cmd/gitness/wire.go](cmd/gitness/wire.go)
- [cmd/gitness/wire_gen.go](cmd/gitness/wire_gen.go)
- [registry/app/api/controller/metadata/artifact_mapper.go](registry/app/api/controller/metadata/artifact_mapper.go)
- [registry/app/api/controller/metadata/base.go](registry/app/api/controller/metadata/base.go)
- [registry/app/api/controller/metadata/get_artifact_detail.go](registry/app/api/controller/metadata/get_artifact_detail.go)
- [registry/app/api/controller/metadata/get_artifact_files.go](registry/app/api/controller/metadata/get_artifact_files.go)
- [registry/app/api/controller/metadata/get_artifacts.go](registry/app/api/controller/metadata/get_artifacts.go)
- [registry/app/api/controller/metadata/get_artifacts_docker_details.go](registry/app/api/controller/metadata/get_artifacts_docker_details.go)
- [registry/app/api/controller/metadata/get_artifacts_helm_details.go](registry/app/api/controller/metadata/get_artifacts_helm_details.go)
- [registry/app/api/controller/metadata/get_artifacts_labels.go](registry/app/api/controller/metadata/get_artifacts_labels.go)
- [registry/app/api/controller/metadata/get_artifacts_summary.go](registry/app/api/controller/metadata/get_artifacts_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_version_summary.go](registry/app/api/controller/metadata/get_artifacts_version_summary.go)
- [registry/app/api/controller/metadata/get_artifacts_versions.go](registry/app/api/controller/metadata/get_artifacts_versions.go)
- [registry/app/api/controller/metadata/get_client_setup_details.go](registry/app/api/controller/metadata/get_client_setup_details.go)
- [registry/app/api/controller/metadata/get_registries.go](registry/app/api/controller/metadata/get_registries.go)
- [registry/app/api/controller/metadata/get_registry.go](registry/app/api/controller/metadata/get_registry.go)
- [registry/app/api/controller/metadata/get_registry_artifacts.go](registry/app/api/controller/metadata/get_registry_artifacts.go)
- [registry/app/api/controller/metadata/update_artifact.go](registry/app/api/controller/metadata/update_artifact.go)
- [registry/app/api/controller/metadata/utils.go](registry/app/api/controller/metadata/utils.go)
- [registry/app/api/openapi/api.yaml](registry/app/api/openapi/api.yaml)
- [registry/app/api/openapi/contracts/artifact/services.gen.go](registry/app/api/openapi/contracts/artifact/services.gen.go)
- [registry/app/api/openapi/contracts/artifact/types.gen.go](registry/app/api/openapi/contracts/artifact/types.gen.go)
- [registry/app/store/database.go](registry/app/store/database.go)
- [registry/app/store/database/artifact.go](registry/app/store/database/artifact.go)
- [registry/app/store/database/registry.go](registry/app/store/database/registry.go)
- [registry/app/store/database/tag.go](registry/app/store/database/tag.go)
- [registry/app/store/database/upstream_proxy.go](registry/app/store/database/upstream_proxy.go)
- [registry/types/artifact.go](registry/types/artifact.go)
- [registry/types/tag.go](registry/types/tag.go)
- [registry/types/upstream_proxy_config.go](registry/types/upstream_proxy_config.go)
- [store/database/config.go](store/database/config.go)
- [store/database/pool/pool.go](store/database/pool/pool.go)
- [types/config.go](types/config.go)
- [types/enum/gitspace_state_type.go](types/enum/gitspace_state_type.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/gitspace.go](types/gitspace.go)
- [types/infra_provider.go](types/infra_provider.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)
- [web/package.json](web/package.json)
- [web/src/ar/MFEAppTypes.ts](web/src/ar/MFEAppTypes.ts)
- [web/src/ar/common/types.ts](web/src/ar/common/types.ts)
- [web/src/ar/components/Badge/ScanBadge.tsx](web/src/ar/components/Badge/ScanBadge.tsx)
- [web/src/ar/components/Badge/ScanCategoryBadge.tsx](web/src/ar/components/Badge/ScanCategoryBadge.tsx)
- [web/src/ar/hooks/useGetRepositoryTypes.ts](web/src/ar/hooks/useGetRepositoryTypes.ts)
- [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts](web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts)
- [web/src/ar/pages/repository-details/RepositoryFactory.tsx](web/src/ar/pages/repository-details/RepositoryFactory.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx](web/src/ar/pages/upstream-proxy-details/components/AuthenticationFormInput/constants.tsx)
- [web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts](web/src/ar/pages/upstream-proxy-details/components/RepositoryUrlInput/constants.ts)
- [web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml](web/src/ar/pages/upstream-proxy-details/strings/strings.en.yaml)
- [web/src/ar/pages/upstream-proxy-details/types.ts](web/src/ar/pages/upstream-proxy-details/types.ts)
- [web/src/ar/pages/version-details/VersionFactory.tsx](web/src/ar/pages/version-details/VersionFactory.tsx)
- [web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx](web/src/ar/pages/version-details/components/VersionActions/ReEvaluateMenuItem.tsx)
- [web/src/ar/pages/version-details/strings/strings.en.yaml](web/src/ar/pages/version-details/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/ViolationsListPage.tsx](web/src/ar/pages/violations-list/ViolationsListPage.tsx)
- [web/src/ar/pages/violations-list/__tests__/mockData.ts](web/src/ar/pages/violations-list/__tests__/mockData.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts](web/src/ar/pages/violations-list/components/TableCells/TableCells.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx](web/src/ar/pages/violations-list/components/TableCells/TableCells.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/BasicInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/EvaluationInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/FixInformationContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/InformationMetrics.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetails.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.module.scss.d.ts)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationDetailsContent.tsx)
- [web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx](web/src/ar/pages/violations-list/components/ViolationDetailsContent/ViolationFailureDetails.tsx)
- [web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx](web/src/ar/pages/violations-list/hooks/useViolationDetailsModal/useViolationDetailsModal.tsx)
- [web/src/ar/pages/violations-list/strings/strings.en.yaml](web/src/ar/pages/violations-list/strings/strings.en.yaml)
- [web/src/ar/pages/violations-list/utils.ts](web/src/ar/pages/violations-list/utils.ts)
- [web/src/ar/strings/strings.en.yaml](web/src/ar/strings/strings.en.yaml)
- [web/src/ar/strings/types.ts](web/src/ar/strings/types.ts)
- [web/yarn.lock](web/yarn.lock)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and technical jargon used throughout the Gitness platform. It maps high-level system concepts to their specific implementations in the Go backend and React frontend.

## Core System Concepts

### Space
A **Space** is the primary organizational unit in Gitness, acting as a container for repositories, pipelines, secrets, and other resources. Spaces are hierarchical, meaning a space can contain multiple sub-spaces.
*   **Backend Implementation:** `types.Space` [app/store/database.go:175-188]() defines the data structure and `SpaceStore` handles persistence.
*   **Path Resolution:** Spaces use a hierarchical path system managed by the `SpacePathStore` [app/store/database.go:157-172]().

### Principal
A **Principal** is any entity that can be authenticated and authorized within the system. There are three main types: `User`, `ServiceAccount`, and `Service`.
*   **Code Reference:** Managed via the `PrincipalStore` [app/store/database.go:30-140]().
*   **Information View:** `PrincipalInfoView` [app/store/database.go:144-147]() provides a simplified view for fetching principal details like display names and emails.

### Repository (Repo)
A **Repository** represents a Git repository hosted on the platform. It belongs to a Space and contains the actual Git data plus platform-specific metadata.
*   **Backend Implementation:** Managed via `RepoStore` [app/store/database.go:210-230]().
*   **Git Abstraction:** All Git-level operations are abstracted through the `git.Interface` [app/router/api.go:122-122]().

---

## Pull Request Terminology

### Merge Check Status
The status of a Pull Request regarding its ability to be merged into the target branch without conflicts.
*   **Values:** `Unchecked`, `Mergeable`, `Conflict`.
*   **Code Reference:** `enum.MergeCheckStatus` [types/pullreq.go:65-68]().
*   **Logic:** Updated via `UpdateMergeOutcome` [types/pullreq.go:83-104]().

### Dry Run (Merge)
A process that simulates a merge to check for conflicts and rule violations without actually modifying the Git references.
*   **Implementation:** The `Merge` function in the controller accepts a `DryRun` flag in `MergeInput` [app/api/controller/pullreq/merge.go:46-57]().

### Pull Request Activity
Events that occur within a PR's lifecycle, such as comments, status changes, or code reviews.
*   **Data Model:** `PullReq` [types/pullreq.go:25-81]() tracks an `ActivitySeq` [types/pullreq.go:54-54]() to maintain chronological order.

---

## Gitspace & Infrastructure Concepts

### Gitspace
A cloud-based development environment (CDE) that provides a pre-configured IDE and runtime for a repository.
*   **GitspaceConfig:** The definition of the environment (image, IDE, resource requirements) [app/store/database/gitspace_config.go]().
*   **GitspaceInstance:** The actual running instance of a config [app/store/database/gitspace_instance.go]().

### Infrastructure Provider
A service that provisions the underlying resources (like Docker containers or VMs) for a Gitspace.
*   **Resource Management:** Handled by `InfraProviderResourceView` [app/store/database.go:149-154]().

---

## Artifact Registry Terminology

### Registry Repository
A container for artifacts (packages) of a specific type (e.g., Docker, Maven, NPM).
*   **Backend Implementation:** `RegistryRepository` [registry/app/store/database.go:200-210]() (referenced via store interfaces).
*   **Package Types:** Defined in `artifact.PackageType` [registry/app/api/controller/metadata/get_client_setup_details.go:108-128]().

### Manifest & Blob
Low-level storage entities for OCI-compliant and generic artifacts.
*   **Manifest:** Describes the artifact content and layers [registry/app/store/database.go:77-151]().
*   **Blob:** The actual binary data content-addressed by digest [registry/app/store/database.go:36-53]().

---

## Technical Mapping Diagrams

### Entity Relationship: Natural Language to Code Space
The following diagram illustrates how conceptual entities in the user's mind map to specific Go types and Store interfaces in the backend.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConcept["'A User'"]
        RepoConcept["'A Repository'"]
        PRConcept["'A Pull Request'"]
        SpaceConcept["'A Project/Folder'"]
        ArtifactConcept["'A Package/Image'"]
    end

    subgraph "Code Entity Space (Go Types & Stores)"
        UserType["types.User"]
        PrincipalStore["store.PrincipalStore"]
        
        RepoType["types.Repository"]
        RepoStore["store.RepoStore"]
        
        PRType["types.PullReq"]
        PRStore["store.PullReqStore"]
        
        SpaceType["types.Space"]
        SpaceStore["store.SpaceStore"]

        ManifestType["types.Manifest"]
        ManifestRepo["store.ManifestRepository"]
    end

    UserConcept --> UserType
    UserType -.-> PrincipalStore
    
    RepoConcept --> RepoType
    RepoType -.-> RepoStore
    
    PRConcept --> PRType
    PRType -.-> PRStore
    
    SpaceConcept --> SpaceType
    SpaceType -.-> SpaceStore

    ArtifactConcept --> ManifestType
    ManifestType -.-> ManifestRepo

    PRType -- "target_repo_id" --> RepoType
    RepoType -- "parent_id" --> SpaceType
```
**Sources:** [app/store/database.go:30-230](), [types/pullreq.go:25-81](), [registry/app/store/database.go:77-151]()

### Workflow Mapping: Pull Request Merge Logic
This diagram bridges the UI action of "Merging" to the underlying controller and service logic.

**Diagram: PR Merge Workflow Mapping**
```mermaid
sequenceDiagram
    participant UI as "Web Frontend"
    participant Ctrl as "pullreq.Controller.Merge"
    participant Locker as "locker.Locker"
    participant Store as "pullreq.PullReqStore"
    participant Git as "git.Interface"

    Note over UI: User triggers Merge action
    UI->>Ctrl: POST /v1/repos/{repo}/pullreq/{num}/merge
    
    Ctrl->>Ctrl: sanitize() [merge.go:59]
    Ctrl->>Locker: LockPR(repoID, prNum) [merge.go:160]
    
    Ctrl->>Store: FindByNumber(repoID, prNum) [merge.go:172]
    
    alt is DryRun
        Note over Ctrl: Perform validation only
    else is Actual Merge
        Ctrl->>Git: Merge(...) [merge.go:206]
    end
    
    Ctrl-->>UI: Return types.MergeResponse
```
**Sources:** [app/api/controller/pullreq/merge.go:46-210](), [app/store/database.go:191-207]()

---

## Glossary Table

| Term | Definition | Key Code Pointers |
| :--- | :--- | :--- |
| **Bypass** | Overriding branch protection rules during a merge or push. | `BypassRules` in `MergeInput` [app/api/controller/pullreq/merge.go:53-53]() |
| **Wire** | The compile-time dependency injection tool used to initialize the system. | `cmd/gitness/wire.go` [cmd/gitness/wire.go:1-20](), `wire_gen.go` [cmd/gitness/wire_gen.go:1-100]() |
| **MFE** | Micro-Frontend architecture used for Artifact Registry. | `MFEAppTypes.ts` [web/src/ar/MFEAppTypes.ts]() |
| **SHA** | A hexadecimal string representing a Git commit or object. | `sha.SHA` type in `PullReqFilter` [types/pullreq.go:169-169]() |
| **Client Setup** | Commands generated for developers to configure local tools (Docker, Maven, etc.) to talk to Gitness. | `GenerateClientSetupDetails` [registry/app/api/controller/metadata/get_client_setup_details.go:99-142]() |
| **Upstream Proxy** | A registry configuration that proxies and caches requests to external registries. | `useGetUpstreamRepositoryPackageTypes` [web/src/ar/hooks/useGetUpstreamRepositoryPackageTypes.ts]() |
| **Diff Stats** | Summary of changes in a PR (additions, deletions, files changed). | `types.DiffStats` [types/pullreq.go:137-142]() |
| **Instance ID** | Unique identifier for a Gitness installation, usually the hostname. | `InstanceID` in `Config` [types/config.go:31-33]() |

**Sources:** [app/api/controller/pullreq/merge.go:46-90](), [types/pullreq.go:128-176](), [registry/app/api/controller/metadata/get_client_setup_details.go:1-150](), [cmd/gitness/wire_gen.go:1-150]()