# Page: Introduction to Filestash

# Introduction to Filestash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Jenkinsfile](Jenkinsfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [public/assets/helpers/loader.js](public/assets/helpers/loader.js)
- [public/assets/lib/skeleton/index.js](public/assets/lib/skeleton/index.js)
- [public/global.d.ts](public/global.d.ts)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_backend_samba/index.go](server/plugin/plg_backend_samba/index.go)
- [server/plugin/plg_backend_samba/readahead.go](server/plugin/plg_backend_samba/readahead.go)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)
- [server/plugin/plg_video_transcoder/config.go](server/plugin/plg_video_transcoder/config.go)
- [server/plugin/plg_video_transcoder/index.go](server/plugin/plg_video_transcoder/index.go)

</details>



This document provides a high-level overview of Filestash, a modern, web-based file manager that allows users to manage their data across various storage backends through a single unified interface [README.md:3-6](). It explains the system's core architecture, key components, and design philosophy, serving as an entry point for developers who want to understand how Filestash works.

For information about installation and deployment, see [Installation and Deployment](#1.2).

Sources: [README.md:3-6]()

## What is Filestash?

Filestash is a storage-agnostic, plugin-driven file management platform [README.md:3-11](). It abstracts away the complexity of connecting to different storage providers, allowing users to access, view, edit, and share files stored in various backends including FTP, SFTP, WebDAV, S3, Git, SMB, and many more through a user-friendly web interface [README.md:6-7]().

The core philosophy guiding the project is that anything that is not a fundamental truth of the universe lives in a plugin [README.md:16](). This keeps the core lightweight and extensible [README.md:16]().

Key features include:
- **Plugin Driven Architecture**: Everything that matters is a plugin, allowing users to build or load custom extensions [README.md:26]().
- **Universal Access**: Data can be accessed via the web client or exposed over protocols like SFTP, S3, FTP, WebDAV, and MCP [README.md:27]().
- **Extensive File Apps**: Support for specialized file types ranging from photography (RAW, HEIF) to data engineering (Parquet, Avro), astronomy, and 3D models [README.md:30-41]().
- **Workflow Engine**: Automation of file events through actions like Slack notifications, webhooks, or API calls [README.md:29]().

Sources: [README.md:3-41]()

## System Architecture

Filestash is structured as a client-server application with a clear separation of concerns. The backend is written in Go, and the frontend is a handcrafted Single Page Application (SPA) [README.md:21]().

### High-Level Architecture Bridge

The following diagram maps high-level concepts to specific code entities found in the repository.

```mermaid
graph TD
    subgraph "Frontend public/"
        Skeleton["public/assets/lib/skeleton/index.js"]
        Router["public/assets/lib/skeleton/router.js"]
        Loader["public/assets/helpers/loader.js"]
    end
    
    subgraph "Server Core server/"
        Common["server/common/"]
        Hooks["server/common/plugin.go"]
        Main["cmd/main.go"]
    end
    
    subgraph "Plugin System server/plugin/"
        AuthPlugins["server/plugin/index.go"]
        BackendPlugins["server/plugin/plg_backend_samba/index.go"]
        HandlerPlugins["server/plugin/plg_handler_mcp/"]
    end

    Main --> Common
    Common --> Hooks
    Hooks --> AuthPlugins
    Hooks --> BackendPlugins
    Hooks --> HandlerPlugins
    Skeleton --> Router
    Router --> Loader
```
*Figure 1: High-level architecture mapping natural language concepts to Go and JavaScript code entities.*

Sources: [server/plugin/index.go:1-50](), [public/assets/lib/skeleton/index.js:1-15](), [public/assets/helpers/loader.js:1-30](), [README.md:10-21]()

The architecture consists of four main layers:
1. **Client Layer**: A vanilla JS frontend built on a custom "skeleton" framework [public/assets/lib/skeleton/index.js:1-15](). It uses dynamic loaders for scripts and CSS [public/assets/helpers/loader.js:3-30]().
2. **Server Core**: Go-based backend handling core routing and the plugin registry.
3. **Plugin System**: A robust system where backends, authentication methods, and handlers are registered [server/plugin/index.go:5-45]().
4. **Storage Layer**: Abstracted backends (S3, FTP, SMB, etc.) that implement the internal storage interfaces.

For details, see [System Architecture](#1.1).

Sources: [server/plugin/index.go:1-50](), [public/assets/lib/skeleton/index.js:1-15](), [public/assets/helpers/loader.js:1-30](), [README.md:10-21]()

## Plugin System and Extensibility

The core philosophy of Filestash is its plugin-driven nature. Plugins are registered in the server-side `init()` functions and linked into the main binary [server/plugin/index.go:48-50]().

### Code Entity Bridge: Plugin Registration

```mermaid
graph LR
    subgraph "Registry"
        Hooks["server/common/plugin.go"]
    end

    subgraph "Backend Plugins"
        S3["server/plugin/plg_backend_s3"]
        SFTP["server/plugin/plg_backend_sftp"]
        Local["server/plugin/plg_backend_local"]
        Git["server/plugin/plg_backend_git"]
    end

    subgraph "Specialized Handlers"
        MCP["server/plugin/plg_handler_mcp"]
        Console["server/plugin/plg_handler_console"]
        Scanner["server/plugin/plg_security_scanner/index.go"]
    end

    S3 --> Hooks
    SFTP --> Hooks
    Local --> Hooks
    Git --> Hooks
    MCP --> Hooks
    Console --> Hooks
    Scanner --> Hooks
```
*Figure 2: Plugin registration pattern linking backend modules and handlers to the core plugin hooks.*

Filestash supports a wide variety of plugin types:
- **Authentication**: LDAP, Htpasswd, WordPress, Passthrough, and Local [server/plugin/index.go:5-9]().
- **Backends**: S3, SFTP, WebDAV, Git, MySQL, NFS, Samba, and many more [server/plugin/index.go:10-30]().
- **Editors/Viewers**: CodeMirror, WOPI (Office), and specialized image/video transcoders [server/plugin/index.go:31-44]().
- **Gateways**: The MCP (Model Context Protocol) handler exposes storage to AI agents [server/plugin/index.go:34]().
- **Security**: Active protection against scanners via gzip bombs or "billions of lol" XML attacks [server/plugin/plg_security_scanner/index.go:14-16]().

Sources: [server/plugin/index.go:1-50](), [server/plugin/plg_security_scanner/index.go:1-35](), [README.md:20-22]()

## Build and Deployment

Filestash uses a `Makefile` to coordinate the build process, which includes generating code and building the Go binary with specific tags like `fts5` for search capabilities [Makefile:9-10]().

| Tool | Purpose | Source Citation |
|------|---------|-----------------|
| **Go** | Primary backend language (v1.26) | [go.mod:3](), [docker/Dockerfile:9]() |
| **Node/NPM** | Frontend dependency management and linting | [Jenkinsfile:45-50]() |
| **Make** | Build automation (`make init`, `make build`) | [Makefile:1-10]() |
| **Docker** | Containerization for deployment (multi-stage build) | [docker/Dockerfile:1-36]() |

The project supports containerized deployment via Docker and automated CI/CD via Jenkins, which runs smoke tests, frontend lints, and backend unit tests [Jenkinsfile:33-69]().

For details, see [Installation and Deployment](#1.2).

Sources: [Makefile:1-10](), [docker/Dockerfile:1-36](), [Jenkinsfile:1-82](), [go.mod:1-51]()

## Summary

Filestash is designed to be a lightweight core with a comprehensive plugin system to handle opinions and extensibility [README.md:16](). By abstracting storage and authentication, it provides a unified platform for file management, automation, and AI integration.

- [System Architecture](#1.1) — Overall model and plugin system details.
- [Installation and Deployment](#1.2) — Setting up Filestash via Docker and Make.
- [Core Server Components](#2) — Configuration and static assets.
- [File Management](#3) — Storage abstraction and upload systems.
- [File Viewers and Editors](#4) — Handling different MIME types and office docs.
- [Authentication and User Management](#5) — Session security and auth methods.
- [Administration](#6) — Admin UI and Workflow engine.
- [UI Components](#7) — Frontend framework details.
- [Advanced Features and Integrations](#8) — AI Gateway (MCP) and SDKs.

Sources: [README.md:10-23]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/lib/skeleton/router.js](public/assets/lib/skeleton/router.js)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/middleware/index.go](server/middleware/index.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/routes.go](server/routes.go)

</details>



## Purpose and Scope

This document provides a comprehensive technical breakdown of Filestash's system architecture, detailing the interaction between its Go backend, the `gorilla/mux` routing engine, the custom JavaScript skeleton SPA framework, the plugin hook system, and the structural separation between the frontoffice and backoffice single-page applications (SPAs).

---

## High-Level Client-Server Architecture

Filestash is architected around a stateless client-server model designed for storage agnosticism. The server component is written in Go, acting as a unified HTTP gateway and abstraction layer over various storage backends, while the client side runs entirely inside a browser-based custom SPA framework.

```mermaid
graph TD
    subgraph ClientSpace["Client Layer (Vanilla JS SPA)"]
        FrontOffice["FrontofficeSPA"]
        BackOffice["BackofficeSPA"]
        Skeleton["SkeletonFramework"]
    end
    
    subgraph ServerSpace["Server Core (Go Backend)"]
        MuxRouter["mux.Router"]
        BuildFn["Build(r *mux.Router)"]
        MiddlewareChain["NewMiddlewareChain()"]
        PluginRegistry["common.Hooks"]
    end
    
    subgraph PluginSpace["Plugin & Storage Layer"]
        BackendImpl["IBackend"]
        AuthImpl["IAuthentication"]
        HandlerImpl["HttpEndpoint"]
    end
    
    FrontOffice -->|Imports| Skeleton
    BackOffice -->|Imports| Skeleton
    Skeleton -->|HTTP/REST/SSE| MuxRouter
    
    MuxRouter -->|Routes| BuildFn
    BuildFn -->|Executes| MiddlewareChain
    MiddlewareChain -->|Injects| PluginRegistry
    
    PluginRegistry --> BackendImpl
    PluginRegistry --> AuthImpl
    PluginRegistry --> HandlerImpl
```

Sources: [server/routes.go:23-105](), [server/common/index.go:38-42]()

---

## Server Routing and Middleware Pipeline

The server's routing core is configured in `server/routes.go` via the `Build(r *mux.Router)` function [server/routes.go:23-105](). It leverages `gorilla/mux` to map REST endpoints and subrouters, wrapped by composable middleware chains constructed through `middleware.NewMiddlewareChain` [server/middleware/index.go:11-26]().

### Route Categories and Endpoints

| API Group | Route Prefix | Key Handlers & Methods | Middleware Applied |
|---|---|---|---|
| **Session API** | `/api/session` | `session.SessionGet` (GET), `session.SessionAuthenticate` (POST), `session.SessionLogout` (DELETE) [server/routes.go:30-36]() | `ApiHeaders`, `SecureHeaders`, `SecureOrigin`, `SessionStart`, `PluginInjector` |
| **Admin API** | `/admin/api` | `admin.AdminSessionGet` (GET), `admin.PrivateConfigHandler` (GET), `workflow.WorkflowAll` (GET) [server/routes.go:42-57]() | `ApiHeaders`, `AdminOnly`, `SecureOrigin`, `PluginInjector` |
| **File API** | `/api/files` | `files.FileLs` (GET), `files.FileCat` (GET/HEAD), `files.FileSave` (POST/PATCH), `files.FileWatch` (GET) [server/routes.go:60-76]() | `ApiHeaders`, `SecureHeaders`, `SessionStart`, `LoggedInOnly`, `PluginInjector` |
| **Share API** | `/api/share` | `share.ShareListHandler` (GET), `share.ShareVerifyProofHandler` (POST), `share.ShareUpsertHandler` (POST) [server/routes.go:79-87]() | `ApiHeaders`, `SecureHeaders`, `SecureOrigin`, `CanManageShare` |
| **Metadata API** | `/api/metadata` | `files.MetaGet` (GET), `files.MetaUpsert` (POST), `files.MetaSearch` (POST) [server/routes.go:89-93]() | `ApiHeaders`, `SecureHeaders`, `SecureOrigin`, `SessionStart`, `LoggedInOnly` |

```mermaid
graph LR
    IncomingReq["Incoming HTTP Request"] --> Mux["mux.Router"]
    Mux --> Match{Route Match}
    Match -->|"/api/session"| SessionRoute["Session Subrouter"]
    Match -->|"/api/files"| FilesRoute["Files Subrouter"]
    Match -->|"/admin/api"| AdminRoute["Admin Subrouter"]
    
    SessionRoute --> MW1["NewMiddlewareChain"]
    FilesRoute --> MW2["NewMiddlewareChain"]
    AdminRoute --> MW3["NewMiddlewareChain"]
    
    MW1 --> Handler1["session.* Handlers"]
    MW2 --> Handler2["files.* Handlers"]
    MW3 --> Handler3["admin.* / workflow.* Handlers"]
```

Sources: [server/routes.go:23-105](), [server/middleware/index.go:11-26]()

---

## File Operation Pipeline and Handlers

File operations are handled by package `files`, where each HTTP request is verified against user permissions [server/pkg/files/handler_ls.go:31-39](), audited via the `journal` package [server/pkg/files/handler_ls.go:46-47](), and authorized via hook middlewares [server/pkg/files/handler_ls.go:53-80]().

### Listing Files (`FileLs`)
`FileLs` queries the active storage backend (`ctx.Backend.Ls`), evaluates capabilities, computes ETags using `crc32`, and returns file lists alongside metadata [server/pkg/files/handler_ls.go:30-146]().

### Serving Files (`FileCat`)
`FileCat` streams file content from `ctx.Backend.Cat`, handles range requests, and passes content through plugin interceptors such as thumbnailers and `ProcessFileContentBeforeSend` hooks [server/pkg/files/handler_cat.go:44-173]().

### Saving Files and Uploads (`FileSave`)
`FileSave` supports classic POST uploads, chunked uploads via the TUS protocol (`handlerTUS`), and binary deltas (`handlerRDIFF`), enforcing session limits and authorization checks [server/pkg/files/handler_save.go:26-95]().

### Real-Time File Watcher (`FileWatch`)
`FileWatch` establishes a Server-Sent Events (SSE) stream by subscribing to the internal observation journal (`journal.Subscribe`), pushing real-time filesystem mutation events to the frontend [server/pkg/files/handler_watch.go:19-94]().

```mermaid
graph TD
    Client["Client Request"] --> FileRoute["FileSave / FileLs / FileCat"]
    FileRoute --> PermCheck["permissions.CanRead/CanEdit()"]
    PermCheck --> JournalPub["journal.PublishFS()"]
    JournalPub --> AuthHooks["Hooks.Get.AuthorisationMiddleware()"]
    AuthHooks --> BackendOp["ctx.Backend.{Ls, Cat, Save, Rm}"]
    BackendOp --> Response["SendSuccessResult / Stream"]
```

Sources: [server/pkg/files/handler_ls.go:30-146](), [server/pkg/files/handler_cat.go:44-173](), [server/pkg/files/handler_save.go:26-95](), [server/pkg/files/handler_watch.go:19-94]()

---

## Frontend SPA Architecture

Filestash avoids heavy frontend frameworks (React/Vue) in favor of a lightweight custom SPA framework known as the **Skeleton Framework**.

### Application Structure
*   **Skeleton Router**: Located in `public/assets/lib/skeleton/router.js`, manages client-side route registration, dynamic script/view imports, and page transition lifecycles.
*   **Frontoffice SPA**: Bootstrapped for end-user file management, storage navigation, and media viewing.
*   **Backoffice SPA**: Bootstrapped for administrative tasks, configuration forms, and user/workflow monitoring.

Sources: [public/assets/lib/skeleton/router.js:1-45]()

---

## Plugin Hook System

The architecture is driven by an extension registry (`common.Hooks`), allowing plugins to inject backend implementations, authentication strategies, and middleware at startup [server/common/index.go:38-42]().

```mermaid
graph LR
    Init["Server Startup (cmd/main.go)"] --> Register["Hooks.Register.*"]
    Register --> Registry["common.Hooks Registry"]
    Registry --> Injector["PluginInjector Middleware"]
    Injector --> Execution["Runtime Request Lifecycle"]
```

Sources: [server/common/index.go:38-42]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/ISSUE_TEMPLATE/feature.md](.github/ISSUE_TEMPLATE/feature.md)
- [.github/ISSUE_TEMPLATE/support.md](.github/ISSUE_TEMPLATE/support.md)
- [Jenkinsfile](Jenkinsfile)
- [Makefile](Makefile)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [public/Makefile](public/Makefile)
- [public/assets/helpers/loader.js](public/assets/helpers/loader.js)
- [public/assets/lib/skeleton/index.js](public/assets/lib/skeleton/index.js)
- [public/assets/logo/favicon.svg](public/assets/logo/favicon.svg)
- [public/global.d.ts](public/global.d.ts)
- [server/plugin/plg_backend_samba/index.go](server/plugin/plg_backend_samba/index.go)
- [server/plugin/plg_backend_samba/readahead.go](server/plugin/plg_backend_samba/readahead.go)
- [server/plugin/plg_video_transcoder/config.go](server/plugin/plg_video_transcoder/config.go)
- [server/plugin/plg_video_transcoder/index.go](server/plugin/plg_video_transcoder/index.go)

</details>



This page provides technical documentation for installing, configuring, and deploying Filestash. It covers containerized deployments via Docker and Docker Compose, compiling from source using `Makefile` targets, orchestrating the CI/CD pipeline via `Jenkinsfile`, and managing frontend runtime assets.

## Prerequisites

Filestash requires specific system packages and runtime environments to support its storage backends, image/video processing pipelines, and build targets.

| Component | Requirement | Code Reference / Source |
|-----------|-------------|-------------------------|
| **Operating System** | Linux (Debian stable recommended for production), macOS, or Windows | [docker/Dockerfile:20-22]() |
| **Go Version** | 1.26+ (Required for FTS5 and modern dependencies) | [go.mod:3-4](), [docker/Dockerfile:9]() |
| **Node.js** | 20+ (Required for frontend linting and testing) | [Jenkinsfile:45-50]() |
| **System Libraries** | `libjpeg`, `libtiff`, `libpng`, `libwebp`, `libraw`, `libheif`, `libgif`, `libvips` | [docker/Dockerfile:14]() |
| **Media Codecs / Tools** | `ffmpeg`, `libavcodec`, `libavformat`, `libavutil`, `libswscale`, `libbrotli` | [docker/Dockerfile:15](), [docker/Dockerfile:26]() |

Sources: [docker/Dockerfile:9-28](), [go.mod:3-4](), [Jenkinsfile:45-50]()

## Installation Methods

### Docker Deployment (Recommended)

The official container image is built using a multi-stage `Dockerfile` designed to isolate heavy compilation dependencies from the lean production image [docker/Dockerfile:1-36]().

#### Docker Compose Orchestration
For full-stack deployments (including WebDAV or WOPI office document servers like Collabora), use `docker-compose.yml` [docker/docker-compose.yml:1-36]().

```yaml
version: '2'
services:
  app:
    container_name: filestash
    image: machines/filestash:latest
    restart: always
    environment:
    - APPLICATION_URL=
    - CANARY=true
    - OFFICE_URL=http://wopi_server:9980
    ports:
    - "8334:8334"
    volumes:
    - filestash:/app/data/state/
```

Sources: [docker/docker-compose.yml:1-17]()

#### Multi-Stage Build Process
1. **`builder_prepare`**: Clones the git repository from `GIT_REPO` and `GIT_BRANCH` using `alpine/git` [docker/Dockerfile:1-6]().
2. **`builder_backend`**: Uses `golang:1.26-trixie`, installs all required C development libraries (`libvips-dev`, `libavcodec-dev`, etc.), and executes `make init` and `make build` [docker/Dockerfile:9-17]().
3. **Production Image (`debian:stable-slim`)**: Copies only the compiled binary and static assets from `dist/`, installs runtime libraries (`ffmpeg`, `poppler-utils`, `libbrotli1`), creates a non-privileged `filestash` user, and configures data directories [docker/Dockerfile:20-35]().

Sources: [docker/Dockerfile:1-36]()

### Manual Compilation from Source

To compile Filestash manually on a development or native server environment:

1. **Initialize Dependencies**:
   Run `make init` to execute `go get ./...` and `go generate -x ./server/...` which prepares asset generators and plugins [Makefile:5-8]().
2. **Build Binary**:
   Run `make build`, which invokes the Go compiler with the mandatory `fts5` tag required for SQLite full-text search indexing [Makefile:9-10]().
   ```bash
   go build --tags "fts5" -o dist/filestash cmd/main.go
   ```

Sources: [Makefile:1-10](), [go.mod:1-65]()

## Build and Deployment Architecture

The following diagram bridges the high-level deployment orchestration with the specific code entities and Makefile targets involved in compilation.

```mermaid
graph TD
    subgraph "Build System"
        Makefile["Makefile"]
        Jenkinsfile["Jenkinsfile"]
        Dockerfile["docker/Dockerfile"]
    end

    subgraph "Code Entity Space"
        InitTarget["make_init"]
        BuildTarget["make_build"]
        FtsTag["fts5_tag"]
        CgoEnv["CGO_ENABLED_0"]
    end

    Makefile -->|Executes| InitTarget
    Makefile -->|Executes| BuildTarget
    BuildTarget -->|Includes| FtsTag
    Jenkinsfile -->|Configures| CgoEnv
    Dockerfile -->|Invokes| Makefile

    subgraph "Artifacts"
        Binary["dist/filestash"]
        Config["dist/data/state/"]
    end

    BuildTarget --> Binary
    Dockerfile --> Config
```

Sources: [Makefile:1-10](), [Jenkinsfile:25-29](), [docker/Dockerfile:16-19]()

## CI/CD Pipeline

The `Jenkinsfile` orchestrates continuous integration and delivery across four main stages: Setup, Build, Test, and Release [Jenkinsfile:1-82]().

### Pipeline Stages

1. **Setup**: Clones the main repository and the private test suite (`filestash-test.git`) [Jenkinsfile:7-21]().
2. **Build**: Compiles the backend inside a `golang:1.26-trixie` container with `CGO_ENABLED=0` where applicable [Jenkinsfile:22-32]().
3. **Test Suite**:
   * **Smoke Test**: Validates that `./dist/filestash` boots, listens on its configured port, and outputs startup logs without errors [Jenkinsfile:37-43]().
   * **Frontend Testing**: Runs `npm install`, `npm run lint`, and `npm run check` within a `node:20` environment [Jenkinsfile:45-50]().
   * **Backend Unit Tests**: Executes `go test` across the core server packages while excluding generator and plugin stubs [Jenkinsfile:52-58]().
   * **End-to-End Tests**: Launches the binary alongside a mock WebDAV server for Puppeteer-based browser validation [Jenkinsfile:60-66]().
4. **Release**: Builds multi-architecture Docker images (`linux/amd64`, `linux/arm64`) using `docker buildx` and pushes them to the registry [Jenkinsfile:71-75]().

Sources: [Jenkinsfile:1-82]()

## Deployment Configuration and Runtime Initialization

### File System Permissions and Security
The container enforces strict privilege separation:
* **Runtime User**: The application runs under the unprivileged `filestash` user account [docker/Dockerfile:27](), [docker/Dockerfile:34]().
* **State Persistence**: State files are stored in `/app/data/state/`, which is mapped to a named volume in `docker-compose.yml` [docker/docker-compose.yml:16]().
* **File Permissions**: The binary permissions are locked down via `chmod 730` during the build sequence [docker/Dockerfile:30]().

Sources: [docker/Dockerfile:27-35](), [docker/docker-compose.yml:15-17]()

### Frontend Asset Loading Mechanics
At runtime, dynamic JavaScript modules, CSS stylesheets, and workers are loaded asynchronously via `public/assets/helpers/loader.js`:
* `loadJS` and `loadCSS` dynamically inject script and link tags into `document.head` with duplicate checking [public/assets/helpers/loader.js:3-30]().
* `loadWorker` compiles worker scripts into Blob URLs to bypass iframe security boundaries and cross-origin restrictions [public/assets/helpers/loader.js:32-55]().

Sources: [public/assets/helpers/loader.js:1-69]()

### Code Entity Mapping: Deployment to Runtime Logic

The following diagram illustrates how deployment artifacts map to internal server entrypoints and frontend initialization logic.

```mermaid
graph LR
    subgraph "Deployment Artifacts"
        BIN["dist/filestash"]
        CONF["config.json"]
        PUB["public/assets/"]
    end

    subgraph "Code Logic"
        Main["cmd/main.go"]
        Router["skeleton_router"]
        Loader["loader.js_loadJS"]
    end

    BIN -->|Entrypoint| Main
    CONF -->|LoadedBy| Main
    PUB -->|ServedVia| Loader
    Loader -->|TriggeredBy| Router
```

Sources: [cmd/main.go:1-50](), [public/assets/helpers/loader.js:1-16](), [public/assets/lib/skeleton/index.js:1-29]()

---

# Page: Core Server Components

# Core Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/main.go](cmd/main.go)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/pkg/sdk/auth.go](server/pkg/sdk/auth.go)
- [server/pkg/sdk/files.go](server/pkg/sdk/files.go)
- [server/pkg/sdk/index.go](server/pkg/sdk/index.go)
- [server/pkg/sdk/token.go](server/pkg/sdk/token.go)
- [server/pkg/sdk/utils.go](server/pkg/sdk/utils.go)
- [server/routes.go](server/routes.go)

</details>



This page documents the fundamental server-side components that power Filestash. It focuses on the server's core architecture, initialization process, request routing, and how requests flow through middleware chains to controllers. For detailed explorations of specific subsystems, refer to the child pages for configuration, static assets, the plugin system, and runtime extensions.

## Server Architecture and Request Lifecycle

Filestash uses a modular server architecture built around `gorilla/mux` routing [server/routes.go:10-23]() and custom middleware chains. Incoming HTTP requests pass through security headers, rate limiters, session loaders, and plugin injectors before reaching endpoint controllers in packages like `files`, `admin`, `session`, or `share`.

```mermaid
flowchart TB
    subgraph "Routing & Middleware [server/routes.go]"
        Router["mux.Router\nserver/routes.go"]
        MiddlewareChain["NewMiddlewareChain()\nserver/middleware/"]
    end

    subgraph "Controllers [server/pkg/]"
        FileCat["files.FileCat\nserver/pkg/files/handler_cat.go"]
        FileSave["files.FileSave\nserver/pkg/files/handler_save.go"]
        FileLs["files.FileLs\nserver/pkg/files/handler_ls.go"]
        SessionAuth["session.SessionAuthenticate\nserver/pkg/session/"]
    end

    Request["HTTP Request"] --> Router
    Router --> MiddlewareChain
    MiddlewareChain --> FileCat
    MiddlewareChain --> FileSave
    MiddlewareChain --> FileLs
    MiddlewareChain --> SessionAuth
```

Sources: [server/routes.go:23-105](), [server/pkg/files/handler_cat.go:44-75](), [server/pkg/files/handler_save.go:26-95]()

## Server Initialization

The server initialization process is coordinated by `cmd/main.go`, which configures logging, loads configuration files, discovers extensions, registers plugin hooks, and builds the HTTP multiplexer before starting the server starter plugin.

```mermaid
sequenceDiagram
    participant main as "cmd/main.go"
    participant config as "server/pkg/config"
    participant extension as "server/pkg/extension"
    participant workflow as "server/pkg/workflow"
    participant server as "server"

    main->>main: InitLogger()
    main->>config: InitConfig()
    main->>extension: extension.Discovery()
    main->>extension: extension.InitPluginList()
    main->>workflow: workflow.Init()
    main->>server: server.Build(router)
    main->>server: server.PluginRoutes(router)
    main->>main: Hooks.Get.Starter()()
```

The initialization sequence guarantees that configuration stores are ready, plugins are compiled or loaded via zip discovery [cmd/main.go:26-31](), and HTTP endpoints declared by plugins and core packages are registered on the `mux.Router` before listening for network connections [cmd/main.go:35-47]().

Sources: [cmd/main.go:26-51](), [server/common/constants.go:12-31]()

## Configuration System

Filestash manages application configuration through a structured schema model supporting environment variables, dot-notation access via `Config.Get()`, and `config.json` persistence. The configuration engine dynamically generates form definitions used by the admin UI.

For complete details on schema definitions, secret key derivation, and configuration persistence, see [Configuration System](#2.1).

Sources: [server/common/index.go:204](), [server/pkg/sdk/utils.go:25-72]()

## Static Asset Serving

Static assets, including the Single Page Application (SPA) bundles, are served with compression (Gzip/Brotli), ETag caching, and chunk registration. The server supports git-style static patching and manages the initialization sequence (`ignitionSequence()` and `liftoff()`) along with `BUILD_REF` cache busting.

For details on the bundler pipeline and frontend asset integration, see [Static Asset Serving](#2.2).

Sources: [server/routes.go:102-105]()

## Plugin System

Extensibility is provided via a hook-based architecture (`Hooks.Register.*`) spanning multiple categories (OSS, Enterprise, Custom, Apps). It defines storage integration through the `IBackend` interface and leverages extension discovery for packaged zip plugins and middleware/workflow adapters.

For an in-depth breakdown of hook points and backend implementations, see [Plugin System](#2.3).

Sources: [server/common/index.go:38](), [cmd/main.go:28-42]()

## Runtime Extensions and Rust/WASM SDK

Filestash supports WebAssembly (WASM) runtime plugins executed via `wazero`. These runtime extensions are packaged with a `manifest.json` descriptor and can leverage a comprehensive Rust SDK (`lib.rs`, `app.rs`, `form.rs`, `http.rs`, `authentication.rs`, `authorisation.rs`, `ffi.rs`) to interact with the host environment under strict memory, file system, and socket permissions.

For documentation on writing WASM plugins and utilizing the SDK cookbook examples, see [Runtime Extensions and Rust/WASM SDK](#2.4).

Sources: [cmd/main.go:13-16]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/pkg/admin/handler_config.go](server/pkg/admin/handler_config.go)
- [server/pkg/config/config.go](server/pkg/config/config.go)
- [server/pkg/config/config_state.go](server/pkg/config/config_state.go)
- [server/pkg/config/init.go](server/pkg/config/init.go)
- [server/pkg/config/utils.go](server/pkg/config/utils.go)
- [server/pkg/env/constants.go](server/pkg/env/constants.go)
- [server/pkg/files/config.go](server/pkg/files/config.go)
- [server/pkg/files/handler_access.go](server/pkg/files/handler_access.go)
- [server/pkg/files/handler_extract.go](server/pkg/files/handler_extract.go)
- [server/pkg/files/handler_zip.go](server/pkg/files/handler_zip.go)
- [server/pkg/frontend/config.go](server/pkg/frontend/config.go)
- [server/pkg/kernel/http.go](server/pkg/kernel/http.go)
- [server/pkg/middleware/http.go](server/pkg/middleware/http.go)
- [server/pkg/utils/crypto.go](server/pkg/utils/crypto.go)
- [server/pkg/utils/error.go](server/pkg/utils/error.go)

</details>



The Configuration System in Filestash provides a centralized mechanism for managing application settings, features, and behavior. This document details how configuration values are defined, accessed, stored, encrypted, and modified throughout the application.

## Overview

The Filestash configuration system is designed around a hierarchical structure that supports various types of settings, from basic application parameters to complex feature configurations. It handles persistence through a JSON-based storage mechanism (`config.json`), provides default values, supports environment variable overrides, and provides runtime changes with an atomic state container.

### Configuration Lifecycle and Entity Mapping

The following diagram maps the high-level configuration lifecycle to specific Go functions and structures within the codebase.

Title: Configuration Lifecycle and Entity Mapping
```mermaid
flowchart TD
    subgraph "Initialization Space"
        Init["InitConfig()"] --> NewConf["NewConfiguration()"]
        NewConf --> LoadConf["Config.Load()"]
        LoadConf --> InitConf["Config.Initialise()"]
    end

    subgraph "Data Entities"
        ConfigVar["config.Config"]
        ConfStruct["config.Configuration"]
        StateStruct["config.configState"]
        FormStruct["core.Form"]
        ElmntStruct["core.FormElement"]
    end

    subgraph "Access Patterns"
        Get["Config.Get(key)"] --> Traverse["traverse form tree"]
        Set["Config.Set(val)"] --> Save["SaveConfig(v)"]
    end

    Init -.-> ConfigVar
    ConfigVar === ConfStruct
    ConfStruct --> StateStruct
    StateStruct o-- FormStruct
    FormStruct o-- ElmntStruct
    Traverse -.-> FormStruct
```

Sources: [server/pkg/config/config.go:17-40](), [server/pkg/config/config_state.go:33-117]()

## Configuration Data Structure

The configuration system is built around several key data structures that organize settings hierarchically into forms and form elements.

### Key Classes and Structures

| Entity | Role | Source |
|:---|:---|:---|
| `Configuration` | The root container wrapping an atomic pointer to `configState`. | [server/pkg/config/config.go:19-22]() |
| `configState` | Internal state struct containing the list of `Form` definitions and connection maps. | [server/pkg/config/config.go:23-26]() |
| `ConfigElement` | A helper structure used during traversal to track the current position in the config tree. | [server/pkg/config/config.go:28-32]() |
| `Form` | Represents a logical group of settings (e.g., "general", "email"). Can contain nested forms. | [server/pkg/config/config.go:46-120]() |
| `FormElement` | Represents an individual setting with metadata like `Name`, `Type`, `Default`, `Description`, and `Opts`. | [server/pkg/config/config.go:49-69]() |

Sources: [server/pkg/config/config.go:19-69]()

## Configuration Storage, Persistence, and Encryption

Filestash stores configuration settings in a JSON file format under the state directory.

### Path Management
The location of configuration files is determined during initialization in `server/pkg/env/constants.go`. By default, configurations reside in `state/config/config.json`, but the root path can be overridden via the `FILESTASH_PATH` environment variable.

Sources: [server/pkg/env/constants.go:16-46]()

### Loading, Saving, and Encryption
When `InitConfig()` is called, it loads the configuration state:
1. **`LoadConfig()`**: Reads `config.json` from `CONFIG_PATH`. If the file does not exist, it creates the directory and returns an empty payload [server/pkg/config/config_state.go:33-41]().
2. **Secret Derivation**: During load, if `CONFIG_SECRET` environment variable is absent, it extracts `general.secret_key` and initializes secret derivation via `InitSecretDerivate` [server/pkg/config/config_state.go:48-50]().
3. **Sensitive Field Encryption**: Specific config paths defined in `configKeysToEncrypt` (such as identity provider and attribute mapping parameters) are automatically decrypted using AES-GCM and re-encrypted on save (`SaveConfig`) [server/pkg/config/config_state.go:28-31](), [server/pkg/config/config_state.go:52-73](), [server/pkg/config/config_state.go:91-117]().

Sources: [server/pkg/config/config.go:34-40](), [server/pkg/config/config_state.go:33-117]()

## Accessing and Modifying Values

The configuration system provides a fluent dot-notation accessor API through `Config.Get(key)`.

### The `Get` Pattern
The `Get(key string)` method uses a dot-notation string (e.g., `"general.port"`) to traverse the form hierarchy and return a `ConfigElement`.

```go
// Usage example
port := Config.Get("general.port").Int()
```

- **Type Conversion**: The `ConfigElement` provides helper methods to cast the underlying value or default value to specific types:
    - `String()`
    - `Int()`
    - `Bool()`
    - `Schema()`

### Modification and API Handlers
Admin configuration endpoints are exposed via `PrivateConfigHandler` and `PrivateConfigUpdateHandler`, which read and write configuration state dynamically [server/pkg/admin/handler_config.go:12-24]().

Sources: [server/pkg/config/config.go:17-32](), [server/pkg/admin/handler_config.go:12-24]()

## Secret Key Derivation

Filestash uses a primary `SECRET_KEY` (defined in configuration or environment variables) to derive specialized keys for different security domains. This is executed by `InitSecretDerivate` [server/pkg/config/init.go:10-17]().

| Derived Key Variable | Purpose | Source |
|:---|:---|:---|
| `SECRET_KEY_DERIVATE_FOR_PROOF` | Encrypting shared link proof cookies and config encryption fallback. | [server/pkg/config/init.go:12](), [server/pkg/config/config_state.go:51]() |
| `SECRET_KEY_DERIVATE_FOR_ADMIN` | Encrypting admin session tokens. | [server/pkg/config/init.go:13]() |
| `SECRET_KEY_DERIVATE_FOR_USER` | Encrypting standard user session data. | [server/pkg/config/init.go:14]() |
| `SECRET_KEY_DERIVATE_FOR_HASH` | Hashing operations across services. | [server/pkg/config/init.go:15]() |
| `SECRET_KEY_DERIVATE_FOR_SIGNATURE` | Signing URL parameters for authentication verification. | [server/pkg/config/init.go:16]() |

Sources: [server/pkg/config/init.go:10-17]()

## Environment Variable Integration

Filestash integrates environment variables during the configuration initialization and default value population phases.

| Environment Variable | Target Configuration Key | Usage |
|:---|:---|:---|
| `FILESTASH_PORT` | `general.port` | Sets the default application listening port. [server/pkg/config/config.go:51]() |
| `LOG_LEVEL` | `log.level` | Sets the default logging verbosity level (`DEBUG`, `INFO`, `WARNING`, `ERROR`). [server/pkg/config/config.go:102]() |
| `CONFIG_SECRET` | Encryption Key | Overrides the secret used for encrypting sensitive configuration JSON fields. [server/pkg/config/config_state.go:48-51]() |
| `FILESTASH_PATH` | Storage Root | Overrides the root directory for all state, logs, and config files. [server/pkg/env/constants.go:42-45]() |

Sources: [server/pkg/config/config.go:51](), [server/pkg/config/config.go:102](), [server/pkg/config/config_state.go:48-51](), [server/pkg/env/constants.go:40-46]()

## Security and Middleware Integration

Configuration values directly drive application security posture, CORS handling, and routing constraints through server middleware.

Title: Config-Driven Security and API Flow
```mermaid
graph LR
    subgraph "Config Entities"
        ForceSSL["general.force_ssl"]
        HostConf["general.host"]
        ApiEnable["features.api.enable"]
    end

    subgraph "Middleware Functions"
        SecureHeaders["middleware.SecureHeaders"]
        SecureOrigin["middleware.SecureOrigin"]
        ApiHeaders["middleware.ApiHeaders"]
    end

    subgraph "Admin Handlers"
        PrivGet["admin.PrivateConfigHandler"]
        PrivUpdate["admin.PrivateConfigUpdateHandler"]
    end

    ForceSSL --> SecureHeaders
    HostConf --> SecureOrigin
    ApiEnable --> SecureOrigin
    PrivGet --> ConfigVar["config.Config"]
    PrivUpdate --> SaveConfig["config.SaveConfig"]
```

- **`SecureHeaders`**: Evaluates `general.force_ssl` to conditionally inject the `Strict-Transport-Security` header [server/pkg/middleware/http.go:91-106]().
- **`SecureOrigin`**: Validates incoming `Host` headers against `general.host` to prevent host header injection attacks, logging warnings or blocking requests accordingly [server/pkg/middleware/http.go:108-134]().
- **`PublicConfigHandler`**: Exposes sanitized public configuration values to the frontend single-page application (SPA) via `server/pkg/frontend/config.go` [server/pkg/frontend/config.go:14-90]().

Sources: [server/pkg/middleware/http.go:91-134](), [server/pkg/frontend/config.go:14-90](), [server/pkg/admin/handler_config.go:12-24]()

---

# Page: Static Asset Serving

# Static Asset Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/bundler_complete.js](public/assets/boot/bundler_complete.js)
- [public/assets/boot/bundler_init.js](public/assets/boot/bundler_init.js)
- [public/assets/boot/ctrl_boot_backoffice.js](public/assets/boot/ctrl_boot_backoffice.js)
- [public/assets/css/designsystem.css](public/assets/css/designsystem.css)
- [public/assets/embed/filestash-image.js](public/assets/embed/filestash-image.js)
- [public/assets/embed/filestash-map.js](public/assets/embed/filestash-map.js)
- [public/assets/embed/filestash-table.js](public/assets/embed/filestash-table.js)
- [public/assets/helpers/loader_wasm.js](public/assets/helpers/loader_wasm.js)
- [public/assets/model/plugin.js](public/assets/model/plugin.js)
- [public/assets/pages/viewerpage/application_downloader.css](public/assets/pages/viewerpage/application_downloader.css)
- [public/assets/pages/viewerpage/application_editor.css](public/assets/pages/viewerpage/application_editor.css)
- [public/assets/pages/viewerpage/application_editor/orgmode.js](public/assets/pages/viewerpage/application_editor/orgmode.js)
- [public/assets/pages/viewerpage/application_pdf.css](public/assets/pages/viewerpage/application_pdf.css)
- [public/assets/pages/viewerpage/application_skeleton.css](public/assets/pages/viewerpage/application_skeleton.css)
- [public/assets/pages/viewerpage/application_skeleton.js](public/assets/pages/viewerpage/application_skeleton.js)
- [public/index.backoffice.html](public/index.backoffice.html)
- [public/index.frontoffice.html](public/index.frontoffice.html)
- [public/package.json](public/package.json)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/generator/constants.go](server/generator/constants.go)
- [server/generator/mime.go](server/generator/mime.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/plugin/plg_security_svg/index.go](server/plugin/plg_security_svg/index.go)

</details>



This page documents the static asset serving subsystem in Filestash, which is responsible for delivering CSS, JavaScript, HTML, and media resources to client browsers. The system utilizes Go's embedding capabilities, content negotiation for compression, ETag-based caching, `BUILD_REF` cache busting, a unique patch mechanism for runtime asset modification, and the SPA initialization lifecycle.

## System Overview and Routing

Filestash serves static assets through a series of server-side handlers that bridge internal storage (embedded or filesystem) and client browsers.

```mermaid
flowchart TD
    subgraph "Client"
        Browser["Web Browser"]
    end
    
    subgraph "Server Code Entities"
        Router["mux.Router"]
        ServeFile["ServeFile()"]
        ServeIndex["ServeIndex()"]
        ApplyPatch["applyPatch()"]
        WWWPublic["WWWPublic (fs.FS)"]
    end

    Browser -->|"GET /assets/..."| Router
    Router --> ServeFile
    ServeFile -->|"Check Patches"| ApplyPatch
    ServeFile -->|"Lookup Asset"| WWWPublic
    WWWPublic -->|"Read File"| ServeFile
    ServeFile -->|"304/200 OK"| Browser
    
    Browser -->|"GET /"| ServeIndex
    ServeIndex -->|"Template Execution"| Browser
```
Sources: [server/ctrl/static.go:141-159](), [server/ctrl/static.go:203-212](), [server/routes.go:103-104]()

## Asset Storage, Versioning, and BUILD_REF Cache Busting

### Embedded Filesystem & BUILD_REF
Filestash uses Go's `embed` package to bundle assets into the server binary via `WWWPublic` (aliased from `WWWDir`). Assets are versioned using the `BUILD_REF` variable defined in environment configurations (`[server/common/constants.go:14]()`). 

```mermaid
flowchart LR
    ClientReq["GET /assets/v1.0.0/js/main.js"] --> StripVersion["Strip BUILD_REF v1.0.0"]
    StripVersion --> InternalFS["WWWPublic fs.FS lookup"]
    InternalFS --> Serve["Serve asset bytes"]
```
Sources: [server/common/constants.go:12-31](), [server/ctrl/static.go:28-40](), [server/ctrl/static.go:143-151]()

## Serving Mechanisms: Compression and ETags

### Content Negotiation and Compression
The `ServeFile` handler implements manual content negotiation for pre-compressed static assets, prioritizing Brotli (`.br`) and Gzip (`.gz`) streams based on the client's `Accept-Encoding` header.

| Encoding | File Extension | Priority |
| :--- | :--- | :--- |
| Brotli | `.br` | 1 |
| Gzip | `.gz` | 2 |
| Identity | (none) | 3 |

Sources: [server/ctrl/static.go:162-174]()

### ETag Caching
Caching relies on `If-None-Match` checks. The server generates an ETag hash via `QuickHash` using the file's path, size, mode, and modification timestamp.

```mermaid
sequenceDiagram
    participant C as Browser
    participant S as ServeFile()
    C->>S: GET /assets/style.css
    S->>S: QuickHash() (Path, Size, ModTime)
    S-->>C: 200 OK (ETag: "hash")
    C->>S: GET /assets/style.css (If-None-Match: "hash")
    S->>S: Verify ETag
    S-->>C: 304 Not Modified
```
Sources: [server/ctrl/static.go:179-189]()

## Dynamic Index Serving and Template Injection

The `ServeIndex` function renders the entry point templates (`index.frontoffice.html` and `index.backoffice.html`) to inject configuration and runtime variables.

| Variable / Function | Description | Source |
| :--- | :--- | :--- |
| `.base` | Base URL path | [server/ctrl/static.go:241]() |
| `.version` | Current `BUILD_REF` version string | [server/ctrl/static.go:245]() |
| `.bundle` | Preloaded asset chunks | [server/ctrl/static.go:249-252]() |
| `.appname` | Application name | [public/index.frontoffice.html:19]() |

Sources: [server/ctrl/static.go:220-237](), [public/index.frontoffice.html:13-21]()

## Runtime Asset Patching via Git-Style Diffs

Filestash includes a "Hot Patch" mechanism allowing plugins to modify static assets in memory during serving.

```mermaid
flowchart LR
    Req["Request for Asset"] --> Check["ServeFile()"]
    Check --> Patch{"applyPatch()"}
    Patch -->|"Match Found"| GitDiff["Apply gitdiff Patch in Memory"]
    GitDiff --> Send["Serve Modified Bytes"]
    Patch -->|"No Match"| SendOrig["Serve Original Asset"]
```
The `applyPatch` function checks registered plugin hooks for asset patches and applies git-style diffs dynamically [server/ctrl/static.go:154-159](), [server/ctrl/static.go:465-478]().

Sources: [server/ctrl/static.go:154-159](), [server/ctrl/static.go:465-478]()

## SPA Initialization Lifecycle: Ignition Sequence and Liftoff

Once the HTML skeleton is retrieved, the client browser initiates the Single Page Application through a strict startup sequence defined in `[public/index.frontoffice.html:72-98]()`.

### Ignition Sequence (`ignitionSequence()`)
1. **Bundler Initialization**: Executes `bundler_init.js` to set up module loading [public/index.frontoffice.html:75]().
2. **Module Preloading**: Appends asynchronous `<script type="module">` elements for all items in the `.bundle` list [public/index.frontoffice.html:77-82]().
3. **Core Component Load**: Dynamically imports essential UI elements like `loader.js`, `modal.js`, and `notification.js` [public/index.frontoffice.html:86-93]().
4. **Design System Injection**: Loads `designsystem.css` via the `loadCSS` helper [public/index.frontoffice.html:90-92]().

### Liftoff (`liftoff()`)
1. **DOM Mount**: Appends the content of `<template id="body">` directly to `document.body` [public/index.frontoffice.html:96-98]().
2. **Skeleton Startup**: Invokes the main skeleton entrypoint (`skeleton/index.js`) with routes (`router_frontoffice.js`) and the boot controller (`ctrl_boot_frontoffice.js`) [public/index.frontoffice.html:27-34]().

Sources: [public/index.frontoffice.html:72-98](), [public/assets/boot/ctrl_boot_frontoffice.js:10-26]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/pkg/extension/adapter/lifecycle.go](server/pkg/extension/adapter/lifecycle.go)
- [server/pkg/extension/adapter/middleware.go](server/pkg/extension/adapter/middleware.go)
- [server/pkg/extension/adapter/permission.go](server/pkg/extension/adapter/permission.go)
- [server/pkg/extension/adapter/runtime/fs.go](server/pkg/extension/adapter/runtime/fs.go)
- [server/pkg/extension/adapter/runtime/option.go](server/pkg/extension/adapter/runtime/option.go)
- [server/pkg/extension/adapter/runtime/runtime.go](server/pkg/extension/adapter/runtime/runtime.go)
- [server/pkg/extension/adapter/runtime/socket.go](server/pkg/extension/adapter/runtime/socket.go)
- [server/pkg/extension/discovery.go](server/pkg/extension/discovery.go)
- [server/pkg/extension/index.go](server/pkg/extension/index.go)
- [server/pkg/extension/sdk/rust/src/logger.rs](server/pkg/extension/sdk/rust/src/logger.rs)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_license/index.go](server/plugin/plg_license/index.go)
- [server/plugin/plg_runtime_cookbook/.gitignore](server/plugin/plg_runtime_cookbook/.gitignore)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)

</details>



Filestash is built on a plugin-driven architecture where the core server acts as a thin orchestrator. The design philosophy dictates that everything not considered a "fundamental truth of the universe" resides in a plugin [README.md:9-11](). This approach prevents bloat while allowing deep extensibility across storage protocols, authentication methods, and UI behavior [README.md:20]().

Sources: [README.md:9-11](), [README.md:20]()

## Plugin Architecture Overview

The system uses a hook-based registration pattern. At startup, plugins register themselves with the global `Hooks` system, which the core application queries during the request lifecycle. Statically compiled plugins are initialized via Go's init mechanism [server/plugin/index.go:48-50](), whereas dynamic extensions are loaded at runtime from ZIP packages [server/pkg/extension/discovery.go:18-35]().

```mermaid
graph TD
    subgraph "Plugin Layer"
        P_Static["index.go (Static Go Plugins)"]
        P_Dynamic["discovery.go (Dynamic .zip Plugins)"]
    end

    subgraph "Registration Registry"
        Hooks_Reg["plugin.Hooks (Global Hooks)"]
    end

    subgraph "Core Server Logic"
        C_Files["server/ctrl/files.go"]
        C_Auth["server/ctrl/session.go"]
        C_Router["gorilla/mux Router"]
    end

    P_Static -- "Hooks.Register.*" --> Hooks_Reg
    P_Dynamic -- "extension.Discovery()" --> Hooks_Reg
    
    C_Files -- "Hooks.Get.AuthorisationMiddleware()" --> Hooks_Reg
    C_Auth -- "Hooks.Get.AuthenticationMiddleware()" --> Hooks_Reg
    C_Router -- "Hooks.Get.HttpEndpoint()" --> Hooks_Reg
```

Sources: [server/plugin/index.go:48-50](), [server/pkg/extension/discovery.go:18-35]()

## The Hooks System

The `Hooks` system is the central nervous system for extensibility, divided into `Register` (write) and `Get` (read) interfaces.

### Core Interfaces Mapping

| Hook Method | Implementation Detail | Code Entity |
|:---|:---|:---|
| `IBackend` | Interface for storage protocols (S3, FTP, etc) | `server/common/types.go` |
| `IAuthentication` | Interface for login providers (LDAP, SAML) | `server/common/types.go` |
| `IAuthorisation` | Middleware for fine-grained file access control | `server/common/types.go` |
| `ISearch` | Pluggable search engines (Stateless, SQLite FTS) | `server/common/types.go` |
| `HttpEndpoint` | Registers new routes via `mux.Router` | `server/common/plugin.go` |
| `Starter` | Controls the server listener (HTTP, HTTPS, Tor) | `server/common/plugin.go` |

### Code-to-System Association

The following diagram bridges the natural language concepts of the plugin system to their specific Go types and variables.

```mermaid
classDiagram
    class Hooks {
        <<global>>
        +Get Get
        +Register Register
    }
    class IBackend {
        <<interface>>
        +Ls(path)
        +Cat(path)
        +Save(path, reader)
        +LoginForm()
    }
    class IAuthentication {
        <<interface>>
        +EntryPoint()
        +Callback()
    }
    class IAuthorisation {
        <<interface>>
        +Ls(ctx, path)
        +Cat(ctx, path)
    }

    class PluginImpl {
        +Author string
        +Version string
        +Modules []map[string]string
        +Permissions []string
    }

    Hooks ..> IBackend : "Manages plg_backend_*"
    Hooks ..> IAuthentication : "Registers authentication_middleware"
    Hooks ..> IAuthorisation : "Registers authorisation_middleware"
    PluginImpl <-- extension : "Loaded via Discovery()"
```

Sources: [server/pkg/extension/index.go:5-10]()

## Plugin Categories

Plugins are categorized by their prefix and functional role:

1.  **OSS Plugins**: Open-source components like `plg_backend_s3` or `plg_authenticate_local` [server/plugin/index.go:5-30]().
2.  **Enterprise Plugins**: Features like `plg_license` that manage commercial licensing [server/plugin/plg_license/index.go:1-57]().
3.  **Custom/Apps**: High-level applications (Photography, GIS, Engineering) often packaged as ZIP files [README.md:24-41]().
4.  **Security Plugins**: Active protection like `plg_security_scanner` which can be toggled via config [server/plugin/plg_security_scanner/index.go:21-35]().

Sources: [server/plugin/index.go:5-30](), [server/plugin/plg_license/index.go:1-57](), [server/plugin/plg_security_scanner/index.go:21-35](), [README.md:24-41]()

## Extension Discovery System

Filestash features a dynamic discovery system for ZIP-packaged plugins located in the directory defined by `PLUGIN_PATH` [server/pkg/extension/discovery.go:18-22]().

### Discovery Process
1.  **Scan**: The `Discovery()` function reads the plugin directory looking for `.zip` files [server/pkg/extension/discovery.go:18-30]().
2.  **Inspect**: It opens each zip file and decodes its `manifest.json` into a `PluginImpl` struct [server/pkg/extension/discovery.go:132-160]().
3.  **Register**: Based on the manifest module `type`, it registers components:
    *   `css`: Injects custom stylesheets via `Hooks.Register.CSS` [server/pkg/extension/discovery.go:37-43]().
    *   `patch`: Registers static asset diffs via `Hooks.Register.StaticPatch` [server/pkg/extension/discovery.go:44-49]().
    *   `favicon`: Registers custom favicons via `Hooks.Register.Favicon` [server/pkg/extension/discovery.go:50-55]().
    *   `abi`: Initializes WASM-based plugins using the `adapter` runtime, registering middlewares, endpoints, and lifecycle hooks [server/pkg/extension/discovery.go:56-92]().

Sources: [server/pkg/extension/discovery.go:18-100]()

## Middleware and Workflow Adapter Pattern

Filestash uses an adapter pattern to bridge external logic (such as WebAssembly modules managed by `wazero`) into the standard Go request pipeline [server/pkg/extension/adapter/runtime/runtime.go:22-57]().

### WASM Middleware Flow
The `Middleware()` method wraps a WebAssembly instance into a standard Go HTTP middleware function [server/pkg/extension/adapter/middleware.go:29-42](). It uses an internal execution context to coordinate request and response states between host and guest modules [server/pkg/extension/adapter/middleware.go:13-27]().

```mermaid
sequenceDiagram
    participant C as Core Handler
    participant A as adapter.Instance.Middleware()
    participant R as runtime.Runtime
    participant H as Host Module Builder

    C->>A: Invoke Middleware
    A->>R: Call "middleware" export
    R->>H: ffi_middleware_push_next()
    alt Allow Request
        R-->>A: Next called / No error
        A->>C: next(app, w, r)
    else Block/Response
        A-->>C: Terminate Chain or Log Error
    end
```

Sources: [server/pkg/extension/adapter/middleware.go:23-42](), [server/pkg/extension/adapter/runtime/runtime.go:63-78]()

---

# Page: Runtime Extensions and Rust/WASM SDK

# Runtime Extensions and Rust/WASM SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/pkg/extension/adapter/authentication.go](server/pkg/extension/adapter/authentication.go)
- [server/pkg/extension/adapter/authorisation.go](server/pkg/extension/adapter/authorisation.go)
- [server/pkg/extension/adapter/http.go](server/pkg/extension/adapter/http.go)
- [server/pkg/extension/adapter/index.go](server/pkg/extension/adapter/index.go)
- [server/pkg/extension/adapter/lifecycle.go](server/pkg/extension/adapter/lifecycle.go)
- [server/pkg/extension/adapter/middleware.go](server/pkg/extension/adapter/middleware.go)
- [server/pkg/extension/adapter/permission.go](server/pkg/extension/adapter/permission.go)
- [server/pkg/extension/adapter/runtime/error.go](server/pkg/extension/adapter/runtime/error.go)
- [server/pkg/extension/adapter/runtime/fs.go](server/pkg/extension/adapter/runtime/fs.go)
- [server/pkg/extension/adapter/runtime/memory.go](server/pkg/extension/adapter/runtime/memory.go)
- [server/pkg/extension/adapter/runtime/module.go](server/pkg/extension/adapter/runtime/module.go)
- [server/pkg/extension/adapter/runtime/option.go](server/pkg/extension/adapter/runtime/option.go)
- [server/pkg/extension/adapter/runtime/runtime.go](server/pkg/extension/adapter/runtime/runtime.go)
- [server/pkg/extension/adapter/runtime/socket.go](server/pkg/extension/adapter/runtime/socket.go)
- [server/pkg/extension/discovery.go](server/pkg/extension/discovery.go)
- [server/pkg/extension/index.go](server/pkg/extension/index.go)
- [server/pkg/extension/sdk/rust/.gitignore](server/pkg/extension/sdk/rust/.gitignore)
- [server/pkg/extension/sdk/rust/Cargo.toml](server/pkg/extension/sdk/rust/Cargo.toml)
- [server/pkg/extension/sdk/rust/src/app.rs](server/pkg/extension/sdk/rust/src/app.rs)
- [server/pkg/extension/sdk/rust/src/authentication.rs](server/pkg/extension/sdk/rust/src/authentication.rs)
- [server/pkg/extension/sdk/rust/src/authorisation.rs](server/pkg/extension/sdk/rust/src/authorisation.rs)
- [server/pkg/extension/sdk/rust/src/context.rs](server/pkg/extension/sdk/rust/src/context.rs)
- [server/pkg/extension/sdk/rust/src/error.rs](server/pkg/extension/sdk/rust/src/error.rs)
- [server/pkg/extension/sdk/rust/src/ffi.rs](server/pkg/extension/sdk/rust/src/ffi.rs)
- [server/pkg/extension/sdk/rust/src/form.rs](server/pkg/extension/sdk/rust/src/form.rs)
- [server/pkg/extension/sdk/rust/src/http.rs](server/pkg/extension/sdk/rust/src/http.rs)
- [server/pkg/extension/sdk/rust/src/lib.rs](server/pkg/extension/sdk/rust/src/lib.rs)
- [server/pkg/extension/sdk/rust/src/lifecycle.rs](server/pkg/extension/sdk/rust/src/lifecycle.rs)
- [server/pkg/extension/sdk/rust/src/logger.rs](server/pkg/extension/sdk/rust/src/logger.rs)
- [server/plugin/plg_runtime_cookbook/.gitignore](server/plugin/plg_runtime_cookbook/.gitignore)
- [server/plugin/plg_runtime_cookbook/Makefile](server/plugin/plg_runtime_cookbook/Makefile)
- [server/plugin/plg_runtime_cookbook/authentication/Cargo.toml](server/plugin/plg_runtime_cookbook/authentication/Cargo.toml)
- [server/plugin/plg_runtime_cookbook/authentication/Makefile](server/plugin/plg_runtime_cookbook/authentication/Makefile)
- [server/plugin/plg_runtime_cookbook/authentication/lib.rs](server/plugin/plg_runtime_cookbook/authentication/lib.rs)
- [server/plugin/plg_runtime_cookbook/authorisation/Cargo.toml](server/plugin/plg_runtime_cookbook/authorisation/Cargo.toml)
- [server/plugin/plg_runtime_cookbook/authorisation/Makefile](server/plugin/plg_runtime_cookbook/authorisation/Makefile)
- [server/plugin/plg_runtime_cookbook/authorisation/lib.rs](server/plugin/plg_runtime_cookbook/authorisation/lib.rs)
- [server/plugin/plg_runtime_cookbook/http/lib.rs](server/plugin/plg_runtime_cookbook/http/lib.rs)
- [server/plugin/plg_runtime_cookbook/manifest.json](server/plugin/plg_runtime_cookbook/manifest.json)
- [server/plugin/plg_runtime_cookbook/onChange/lib.rs](server/plugin/plg_runtime_cookbook/onChange/lib.rs)
- [server/plugin/plg_runtime_cookbook/onInit/lib.rs](server/plugin/plg_runtime_cookbook/onInit/lib.rs)
- [server/plugin/plg_runtime_cookbook/onQuit/lib.rs](server/plugin/plg_runtime_cookbook/onQuit/lib.rs)
- [server/plugin/plg_runtime_cookbook/permission_fs/Cargo.toml](server/plugin/plg_runtime_cookbook/permission_fs/Cargo.toml)
- [server/plugin/plg_runtime_cookbook/permission_fs/Makefile](server/plugin/plg_runtime_cookbook/permission_fs/Makefile)

</details>



## Purpose and Scope
This document details the WebAssembly (WASM) runtime plugin system in Filestash. It covers the `wazero`-based Go runtime adapter, the plugin packaging specification (`manifest.json`), the Rust SDK architecture (`lib.rs`, `app.rs`, `form.rs`, `http.rs`, `authentication.rs`, `authorisation.rs`, `ffi.rs`), and the reference implementation patterns provided in the `plg_runtime_cookbook`.

---

## 1. WASM Plugin Discovery and Manifest Packaging
Filestash discovers runtime extensions by scanning the plugin directory for ZIP archives containing a `manifest.json` file and compiled WebAssembly binaries (`.wasm`). The `Discovery` function iterates over files in the plugin path, inspects each archive, and registers CSS patches, static web assets, and ABI modules [server/pkg/extension/discovery.go:18-101]().

```mermaid
graph TD
    A["Discovery()"] --> B["os.ReadDir(PLUGIN_PATH)"]
    B --> C{"Is .zip file?"}
    C -->|Yes| D["initModule(fname)"]
    D --> E["Parse manifest.json"]
    E --> F{"Module Type?"}
    F -->|css| G["Hooks.Register.CSS()"]
    F -->|patch| H["Hooks.Register.StaticPatch()"]
    F -->|abi| I["adapter.NewInstance(b, impl.Permissions...)"]
    I --> J{"Provides Capability?"}
    J -->|authentication| K["Hooks.Register.AuthenticationMiddleware()"]
    J -->|authorisation| L["Hooks.Register.AuthorisationMiddleware()"]
    J -->|middleware| M["Hooks.Register.Middleware()"]
    J -->|http| N["Hooks.Register.HttpEndpoint()"]
    J -->|on_init| O["Hooks.Register.Onload()"]

    style A fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Plugin discovery and capability registration pipeline.*

The manifest structure (`PluginImpl`) defines the metadata, list of module entrypoints, and required permissions (such as filesystem access or TCP sockets) [server/plugin/plg_runtime_cookbook/manifest.json:1-18]().

Sources: [server/pkg/extension/discovery.go:18-161](), [server/plugin/plg_runtime_cookbook/manifest.json:1-18]()

---

## 2. The Wazero-Based Runtime Adapter
The Go adapter layer (`server/pkg/extension/adapter/`) bridges Filestash's core server with sandboxed WASM guest modules using the `wazero` engine (`github.com/tetratelabs/wazero`). 

### Runtime Initialization and Host Functions
`NewInstance` configures the security mounts and binds host functions (like logging, HTTP header manipulation, request reading, and session serialization) into the WASM import namespace before invoking the guest's `init` function [server/pkg/extension/adapter/index.go:17-37]().

```go
func NewInstance(wasm []byte, permissions ...string) (*Instance, error) {
	opts, err := mounts(permissions)
	if err != nil {
		return nil, err
	}
	rt, err := runtime.New(wasm, append(opts, runtime.WithExports(func(b *runtime.HostModuleBuilder) {
		exportShared(b)
		exportAuthentication(b)
		exportAuthorisation(b)
		exportMiddleware(b)
		exportHttp(b)
	}))...)
    ...
}
```
*Citation: [server/pkg/extension/adapter/index.go:17-37]()*

The `Runtime` struct encapsulates the `wazero.Runtime`, active module instance, and a function cache to execute guest routines safely across thread boundaries [server/pkg/extension/adapter/runtime/runtime.go:12-20]().

```mermaid
graph TD
    A["runtime.New()"] --> B["wazero.NewRuntime()"]
    B --> C["CompileModule()"]
    C --> D["Apply Options & Mounts (FS/Socket)"]
    D --> E["InstantiateModule()"]
    E --> F["Runtime Struct (Instance Cache)"]
    F --> G["rt.Call(ctx, fnName, key, val)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Lifecycle of a `runtime.Runtime` instance.*

Sources: [server/pkg/extension/adapter/index.go:17-106](), [server/pkg/extension/adapter/runtime/runtime.go:12-83]()

---

## 3. Rust SDK Architecture & FFI Layer
The Rust SDK (`server/pkg/extension/sdk/rust/`) provides high-level abstractions for building Filestash plugins. It defines traits and macros that compile into compatible FFI symbols.

### The `register!` Macro
The core entrypoint macro `register!` initializes thread-local state and generates the C-compatible exported symbols (`no_mangle`) expected by the Go host adapter [server/pkg/extension/sdk/rust/src/app.rs:1-152]().

```rust
#[macro_export]
macro_rules! register {
    ($app:ident : $head:ident $(+ $rest:ident)*) => {
        ::std::thread_local! {
            static APP: $app = <$app as ::std::default::Default>::default();
        }

        #[no_mangle]
        pub extern "C" fn init() {
            $crate::logger::init();
            APP.with(|_| {});
        }
        // Capability expansions...
    };
}
```
*Citation: [server/pkg/extension/sdk/rust/src/app.rs:1-16]()*

### SDK Modules
- **`app.rs`**: Macro definitions mapping Rust traits (`Authorisation`, `Authentication`, `Http`, `OnInit`, `OnChanges`, `OnDestroy`, `Middleware`) to FFI endpoints [server/pkg/extension/sdk/rust/src/app.rs:1-152]().
- **`form.rs`**: Schema definitions for configuration elements and dynamic form builders (`Form`) [server/pkg/extension/sdk/rust/src/form.rs:1-10]().
- **`http.rs`**: Request routing and handler dispatching.
- **`authentication.rs` / `authorisation.rs`**: Identity provider integration and file action permissions (e.g., `ls`, `cat`, `stat`, `mkdir`, `rm`, `mv`, `save`, `touch`) [server/pkg/extension/sdk/rust/src/app.rs:18-62]().
- **`ffi.rs`**: Low-level memory reading/writing across the WASM boundary.

Sources: [server/pkg/extension/sdk/rust/src/lib.rs:1-40](), [server/pkg/extension/sdk/rust/src/app.rs:1-152](), [server/pkg/extension/sdk/rust/src/form.rs:1-10]()

---

## 4. Cookbook Examples (`plg_runtime_cookbook`)
The `plg_runtime_cookbook` package contains fully functional reference plugins demonstrating various runtime capabilities. Managed via a root `Makefile`, each sub-crate compiles to `wasm32-wasip1` target and packs into `cookbook.zip` [server/plugin/plg_runtime_cookbook/Makefile:1-35]().

```mermaid
graph TD
    A["Makefile"] --> B["http (/endpoint.wasm)"]
    A --> C["onInit (/oninit.wasm)"]
    A --> D["onChange (/onchange.wasm)"]
    A --> E["onQuit (/onquit.wasm)"]
    A --> F["permission_sock (/socket.wasm)"]
    A --> G["permission_fs (/filesystem.wasm)"]
    A --> H["authorisation (/authorisation.wasm)"]
    A --> I["authentication (/authentication.wasm)"]
    B & C & D & E & F & G & H & I --> J["cookbook.zip"]
    J --> K["dist/data/state/plugins/"]

    style A fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Build and packaging pipeline for `plg_runtime_cookbook`.*

### Example Sub-Crates:
- **`onInit`**: Implements `Lifecycle::on_init` to log server readiness upon plugin load [server/plugin/plg_runtime_cookbook/onInit/lib.rs:1-12]().
- **`onChange`**: Implements `Lifecycle::on_changes` to react to configuration reloads [server/plugin/plg_runtime_cookbook/onChange/lib.rs:1-12]().
- **`http` / `authorisation` / `authentication`**: Showcase custom HTTP routing, access control decision trees, and SSO setup configurations.

Sources: [server/plugin/plg_runtime_cookbook/Makefile:1-35](), [server/plugin/plg_runtime_cookbook/manifest.json:1-18](), [server/plugin/plg_runtime_cookbook/onInit/lib.rs:1-12](), [server/plugin/plg_runtime_cookbook/onChange/lib.rs:1-12]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/modal.css](public/assets/components/modal.css)
- [public/assets/components/modal.js](public/assets/components/modal.js)
- [public/assets/pages/ctrl_filespage.js](public/assets/pages/ctrl_filespage.js)
- [public/assets/pages/filespage/ctrl_newitem.css](public/assets/pages/filespage/ctrl_newitem.css)
- [public/assets/pages/filespage/ctrl_newitem.js](public/assets/pages/filespage/ctrl_newitem.js)
- [public/assets/pages/filespage/modal_delete.js](public/assets/pages/filespage/modal_delete.js)
- [public/assets/pages/filespage/modal_rename.js](public/assets/pages/filespage/modal_rename.js)
- [public/assets/pages/filespage/modal_share.css](public/assets/pages/filespage/modal_share.css)
- [public/assets/pages/filespage/modal_share.js](public/assets/pages/filespage/modal_share.js)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/routes.go](server/routes.go)

</details>



The File Management system in Filestash handles all file operations across storage backends via the unified `IBackend` interface, providing a consistent API for browsing, organizing, and manipulating files. This parent page provides a high-level architectural overview of the file operation pipeline, request routing, and caching mechanisms.

For child page details, see:
- [File Browser Interface](#3.1)
- [File Upload System](#3.2)
- [Storage Backend Abstraction](#3.3)
- [Sharing and Public Links](#3.4)

## Architecture & Server Routing

File management endpoints are routed via `server/routes.go` under the `/api/files` prefix, dispatching requests through middleware chains (`ApiHeaders`, `SecureHeaders`, `SessionStart`, `LoggedInOnly`, `PluginInjector`) to specific handler functions in `server/pkg/files/`.

```mermaid
graph TD
    subgraph "HTTP Routing Space"
        Router["server.Build mux.Router<br/>server/routes.go"]
        RouteLs["GET /api/files/ls<br/>files.FileLs"]
        RouteSave["POST/PATCH /api/files/save<br/>files.FileSave"]
        RouteCat["GET /api/files/cat<br/>files.FileCat"]
        RouteRm["POST /api/files/rm<br/>files.FileRm"]
    end

    subgraph "Backend Operation Space"
        BackendLs["ctx.Backend.Ls()<br/>server/pkg/files/handler_ls.go"]
        BackendSave["ctx.Backend.Save()<br/>server/pkg/files/handler_save.go"]
        BackendCat["ctx.Backend.Cat()<br/>server/pkg/files/handler_cat.go"]
        BackendRm["ctx.Backend.Rm()<br/>server/pkg/files/handler_rm.go"]
    end

    Router --> RouteLs --> BackendLs
    Router --> RouteSave --> BackendSave
    Router --> RouteCat --> BackendCat
    Router --> RouteRm --> BackendRm

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Title: File Routing and Execution Pipeline
Sources: `[server/routes.go:60-77]()`, `[server/pkg/files/handler_ls.go:30-105]()`, `[server/pkg/files/handler_save.go:26-95]()`

## File Operation Pipeline

The server-side file pipeline coordinates permission checks, authorization middleware, journal logging, and backend interactions. Each operation validates user permissions using `permissions` checks and `Hooks.Get.AuthorisationMiddleware()` before invoking storage backend methods.

```mermaid
sequenceDiagram
    participant Client as Frontend SPA
    participant Handler as files.FileLs / FileSave / FileRm
    participant Auth as AuthorisationMiddleware
    participant Backend as ctx.Backend
    participant Journal as journal.PublishFS

    Client->>Handler: HTTP Request (/ls, /save, /rm, /mv, /mkdir, /touch)
    Handler->>Journal: PublishFS() audit log
    Handler->>Auth: Authorisation Middleware check
    Auth-->>Handler: Authorization granted/denied
    Handler->>Backend: Invoke Ls() / Save() / Rm() / Mv() / Mkdir() / Touch()
    Backend-->>Handler: Storage result / error
    Handler-->>Client: SendSuccessResult / SendErrorResult
```
Title: Server File Operation Pipeline
Sources: `[server/pkg/files/handler_ls.go:30-146]()`, `[server/pkg/files/handler_save.go:26-128]()`, `[server/pkg/files/handler_rm.go:14-45]()`, `[server/pkg/files/handler_mv.go:14-56]()`, `[server/pkg/files/handler_mkdir.go:14-45]()`, `[server/pkg/files/handler_touch.go:14-45]()`

## File System Operations Summary

The table below maps the REST API endpoints to their underlying Go handler functions and storage backend operations:

| Endpoint | HTTP Method | Handler Function | Backend Method | Source File |
| :--- | :--- | :--- | :--- | :--- |
| `/api/files/ls` | GET | `files.FileLs` | `Ls()` | `[server/pkg/files/handler_ls.go:30]()` |
| `/api/files/cat` | GET/HEAD | `files.FileCat` | `Cat()` / `Stat()` | `[server/pkg/files/handler_cat.go:44]()` |
| `/api/files/save` | POST/PATCH | `files.FileSave` | `Save()` / `Init()` | `[server/pkg/files/handler_save.go:26]()` |
| `/api/files/rm` | POST | `files.FileRm` | `Rm()` | `[server/pkg/files/handler_rm.go:14]()` |
| `/api/files/mv` | POST | `files.FileMv` | `Mv()` | `[server/pkg/files/handler_mv.go:14]()` |
| `/api/files/mkdir` | POST | `files.FileMkdir` | `Mkdir()` | `[server/pkg/files/handler_mkdir.go:14]()` |
| `/api/files/touch` | POST | `files.FileTouch` | `Touch()` | `[server/pkg/files/handler_touch.go:14]()` |
| `/api/files/watch` | GET | `files.FileWatch` | Journal Subscriptions | `[server/pkg/files/handler_watch.go:19]()` |

Sources: `[server/routes.go:60-77]()`, `[server/pkg/files/handler_ls.go:30-146]()`, `[server/pkg/files/handler_save.go:26-128]()`, `[server/pkg/files/handler_cat.go:44-230]()`, `[server/pkg/files/handler_rm.go:14-45]()`, `[server/pkg/files/handler_mv.go:14-56]()`, `[server/pkg/files/handler_mkdir.go:14-45]()`, `[server/pkg/files/handler_touch.go:14-45]()`, `[server/pkg/files/handler_watch.go:19-94]()`

## Real-time File Watching (`FileWatch`)

The `files.FileWatch` handler provides Server-Sent Events (SSE) streaming for real-time filesystem synchronization. It subscribes to `journal.FileOp` events using `journal.Subscribe` and filters changes matching the current user session and chroot path [server/pkg/files/handler_watch.go:19-94]().

Sources: `[server/pkg/files/handler_watch.go:19-94]()`

## Frontend File Management Structure

The frontend file browser UI is orchestrated by `public/assets/pages/ctrl_filespage.js`, which mounts the filesystem component (`ctrl_filesystem.js`), submenu actions (`ctrl_submenu.js`), new item creation (`ctrl_newitem.js`), and upload dropzones (`ctrl_upload.js`).

- **File Browser Interface**: For details on virtual scrolling, the `Thing` abstraction, selection state, and IndexedDB caching, see [File Browser Interface](#3.1).
- **File Upload System**: For details on the TUS chunked upload protocol, concurrent task queues (`MAX_WORKERS`), and directory traversal, see [File Upload System](#3.2).
- **Storage Backend Abstraction**: For details on the `IBackend` interface and multi-backend support, see [Storage Backend Abstraction](#3.3).
- **Sharing and Public Links**: For details on share links, proof verification, and WebDAV gateways, see [Sharing and Public Links](#3.4).

Sources: `[public/assets/pages/ctrl_filespage.js:1-68]()`, `[public/assets/pages/filespage/ctrl_newitem.js:1-50]()`

---

# Page: File Browser Interface

# File Browser Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/decorator_shell_filemanager.css](public/assets/components/decorator_shell_filemanager.css)
- [public/assets/components/decorator_shell_filemanager.js](public/assets/components/decorator_shell_filemanager.js)
- [public/assets/components/modal.css](public/assets/components/modal.css)
- [public/assets/components/modal.js](public/assets/components/modal.js)
- [public/assets/pages/ctrl_filespage.js](public/assets/pages/ctrl_filespage.js)
- [public/assets/pages/filespage/ctrl_filesystem.css](public/assets/pages/filespage/ctrl_filesystem.css)
- [public/assets/pages/filespage/ctrl_filesystem.js](public/assets/pages/filespage/ctrl_filesystem.js)
- [public/assets/pages/filespage/ctrl_newitem.css](public/assets/pages/filespage/ctrl_newitem.css)
- [public/assets/pages/filespage/ctrl_newitem.js](public/assets/pages/filespage/ctrl_newitem.js)
- [public/assets/pages/filespage/ctrl_submenu.css](public/assets/pages/filespage/ctrl_submenu.css)
- [public/assets/pages/filespage/ctrl_submenu.js](public/assets/pages/filespage/ctrl_submenu.js)
- [public/assets/pages/filespage/helper.js](public/assets/pages/filespage/helper.js)
- [public/assets/pages/filespage/modal_delete.js](public/assets/pages/filespage/modal_delete.js)
- [public/assets/pages/filespage/modal_rename.js](public/assets/pages/filespage/modal_rename.js)
- [public/assets/pages/filespage/modal_share.css](public/assets/pages/filespage/modal_share.css)
- [public/assets/pages/filespage/modal_share.js](public/assets/pages/filespage/modal_share.js)
- [public/assets/pages/filespage/model_files.js](public/assets/pages/filespage/model_files.js)
- [public/assets/pages/filespage/model_virtual_layer.js](public/assets/pages/filespage/model_virtual_layer.js)
- [public/assets/pages/filespage/state_config.js](public/assets/pages/filespage/state_config.js)
- [public/assets/pages/filespage/state_selection.js](public/assets/pages/filespage/state_selection.js)
- [public/assets/pages/filespage/thing.css](public/assets/pages/filespage/thing.css)
- [public/assets/pages/filespage/thing.js](public/assets/pages/filespage/thing.js)

</details>



The File Browser Interface is the core frontend module of Filestash, responsible for rendering filesystem directories, managing item selection, handling view mode transformations, implementing virtual scrolling, executing toolbar actions via the submenu, and coordinating the multi-layer caching strategy.

## Component Architecture and Code Mapping

The file browser interface is structured around a main page controller (`ctrl_filespage.js`) that mounts specialized sub-controllers for filesystem listing (`ctrl_filesystem.js`), action toolbars (`ctrl_submenu.js`), item creation (`ctrl_newitem.js`), and file uploads (`ctrl_upload.js`). Individual file or folder entries are encapsulated by the `Thing` component (`thing.js`).

```mermaid
graph TD
    subgraph "FilesPage Controller Space"
        FilesPage["ctrl_filespage.js"] --> Submenu["ctrl_submenu.js"]
        FilesPage --> Filesystem["ctrl_filesystem.js"]
        FilesPage --> NewItem["ctrl_newitem.js"]
        FilesPage --> Upload["ctrl_upload.js"]
    end

    subgraph "Filesystem & Item Rendering Space"
        Filesystem --> Thing["thing.js (createThing)"]
        Thing --> Checkbox["state_selection.js"]
        Thing --> VirtualLayer["model_virtual_layer.js"]
    end

    subgraph "Data & State Management Space"
        Filesystem --> ModelFiles["model_files.js (ls)"]
        ModelFiles --> FSCache["cache.js (fscache)"]
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
Title: "Browser Architecture to Code Entity Mapping"

Sources: [public/assets/pages/ctrl_filespage.js:25-45](), [public/assets/pages/filespage/ctrl_filesystem.js:1-17](), [public/assets/pages/filespage/thing.js:1-13](), [public/assets/pages/filespage/model_files.js:84-126]()

## The Thing Abstraction (`thing.js`)

Files and folders are represented uniformly via the `createThing` function defined in `public/assets/pages/filespage/thing.js`. This component handles the DOM lifecycle, mouse/touch events, inline renaming forms, and visual overlays for selection states.

### View Modes
The file browser supports switching between list and grid views, governed by state configurations and CSS classes defined in `public/assets/pages/filespage/thing.css`:
- **List View**: Renders items as compact horizontal rows displaying inline metadata such as file size (`.component_filesize`) and modification timestamp (`.component_datetime`).
- **Grid View**: Renders items as fixed-height cards featuring large icon containers or image thumbnails (`.thumbnail`), extension badges (`.info_extension`), and centered filenames.

| UI Element | List View Representation | Grid View Representation | Code Implementation |
| :--- | :--- | :--- | :--- |
| Container | `.component_thing` | `.component_thing.view-grid` | [public/assets/pages/filespage/thing.css:147-162]() |
| Icon / Preview | `.component_icon` (small) | `.thumbnail` / `.component_icon` (large) | [public/assets/pages/filespage/thing.css:51-54](), [public/assets/pages/filespage/thing.css:168-191]() |
| Metadata | Inline size & datetime | Hidden / Floating overlay | [public/assets/pages/filespage/thing.css:55-67]() |
| Selection Indicator | Checkbox component | Absolute `.selectionOverlay` | [public/assets/pages/filespage/thing.css:68-76](), [public/assets/pages/filespage/thing.css:133-144]() |

Sources: [public/assets/pages/filespage/thing.js:1-23](), [public/assets/pages/filespage/thing.css:1-144]()

## Selection State Management (`state_selection.js`)

Selection state is decoupled from the UI components and managed globally through RxJS streams in `public/assets/pages/filespage/state_selection.js`. 

Key functions provided by the selection module include:
- `getSelection$()`: Returns an RxJS observable emitting the current array of selected filesystem paths or objects.
- `addSelection(thing)`: Adds an entry to the active selection set.
- `isSelected(path)`: Evaluates whether a given file path is currently selected.
- `clearSelection()`: Flushes all active selections.
- `expandSelection()`: Resolves selected item metadata from the active filesystem state.

Selected items have the `.selected` CSS class applied, rendering the `.selectionOverlay` and adjusting hover/focus behaviors.

Sources: [public/assets/pages/filespage/state_selection.js:1-20](), [public/assets/pages/filespage/thing.css:124-144]()

## Submenu and Toolbar Actions (`ctrl_submenu.js`)

The submenu toolbar (`public/assets/pages/filespage/ctrl_submenu.js`) acts as a context-sensitive command center. Its layout splits into left and right action containers governed by `getSelectionLength$`.

- **Zero Selection**: Renders action buttons for "New File" and "New Folder", mapped to `ACTION` state dispatchers (`state_newthing.js`).
- **Single Selection**: Renders context actions including "Download", "Remove", "Rename", "Share" (`modal_share.js`), and "Tag" (`modal_tag.js`).
- **Multiple Selection**: Renders bulk operations such as batch download (packaged as an archive) and batch removal (`rm`).

The submenu implements a sticky positioning model with a `scroll` listener on the parent container (`.scroll-y`) that toggles the `.scrolling` class when `scrollTop > 12`, adding a backdrop blur and box shadow.

Sources: [public/assets/pages/filespage/ctrl_submenu.js:45-125](), [public/assets/pages/filespage/ctrl_submenu.css:1-21]()

## Virtual Scrolling and Performance Optimization

To handle directories containing thousands of entries without degrading browser rendering performance, the file browser incorporates a virtual scrolling layer. 

- **Trigger Threshold**: Virtual scrolling activates when directory item counts exceed `VIRTUAL_SCROLL_MINIMUM_TRIGGER`.
- **Block Allocation**: Files are rendered in fixed-size chunks defined by `BLOCK_SIZE`, recycling DOM nodes as the user scrolls through the container viewport.
- **Virtual Layer Mutations**: The virtual layer (`model_virtual_layer.js`) maintains transient states (`virtualFiles$` and `mutationFiles$`) to display optimistic updates (e.g., loading spinners on newly touched or uploaded items) before backend confirmation.

Sources: [public/assets/pages/filespage/model_virtual_layer.js:1-42](), [public/assets/pages/filespage/ctrl_filesystem.js:1-13]()

## Data Flow and IndexedDB Caching Strategy (`cache.js`, `model_files.js`)

Filestash implements a dual-layer caching architecture to ensure navigation across directories feels instantaneous.

```mermaid
graph TD
    subgraph "Data Flow Code Space: model_files.js & cache.js"
        Navigation["User Navigates Path"] --> LSCore["ls(path) function"]
        LSCore --> CacheFetch["fscache().get(fullpath)"]
        CacheFetch -->|Hit: IndexedDB| RenderInstant["Immediate UI Render"]
        LSCore --> SSEWatch["EventSource api/files/watch"]
        LSCore --> HTTPFetch["ajax GET api/files/ls"]
        HTTPFetch --> CacheStore["fscache().store(path, data)"]
        CacheStore --> RenderFresh["Fresh UI Render"]
        SSEWatch -->|File Mutation Event| HTTPFetch
    end

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```
Title: "Filesystem Data Flow and Caching Code Architecture"

Sources: [public/assets/pages/filespage/model_files.js:84-148](), [public/assets/pages/filespage/cache.js:1-50]()

1. **IndexedDB Persistent Cache (`fscache`)**: Directory listings and ACL permissions are serialized into IndexedDB via `cache.js`. When a user visits a path, cached records are returned immediately.
2. **Network Synchronization (`EventSource`)**: An `EventSource` connection pointing to `api/files/watch` listens for real-time filesystem events (`mkdir`, `rm`, `mv`, `save`, `touch`). Upon receiving an event matching the current path, it triggers an asynchronous refresh via `ajax` (`api/files/ls`).
3. **Cross-Tab Synchronization**: A `BroadcastChannel` named `filestash::ls::refresh` synchronizes state changes across multiple browser tabs.

Sources: [public/assets/pages/filespage/model_files.js:16-148](), [public/assets/pages/filespage/cache.js:1-30]()

---

# Page: File Upload System

# File Upload System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/pages/filespage/ctrl_upload.css](public/assets/pages/filespage/ctrl_upload.css)
- [public/assets/pages/filespage/ctrl_upload.js](public/assets/pages/filespage/ctrl_upload.js)
- [server/pkg/files/handler_cat.go](server/pkg/files/handler_cat.go)
- [server/pkg/files/handler_ls.go](server/pkg/files/handler_ls.go)
- [server/pkg/files/handler_mkdir.go](server/pkg/files/handler_mkdir.go)
- [server/pkg/files/handler_mv.go](server/pkg/files/handler_mv.go)
- [server/pkg/files/handler_rm.go](server/pkg/files/handler_rm.go)
- [server/pkg/files/handler_save.go](server/pkg/files/handler_save.go)
- [server/pkg/files/handler_touch.go](server/pkg/files/handler_touch.go)
- [server/pkg/files/handler_watch.go](server/pkg/files/handler_watch.go)
- [server/routes.go](server/routes.go)

</details>



This document describes Filestash's file upload system, which enables users to upload single files, batches, and entire folder hierarchies to remote storage backends through the web interface. It covers the frontend worker pool, user interface queue components, chunked uploads via the TUS protocol, backend protocol dispatching in `server/pkg/files/handler_save.go`, and permission enforcement.

## Overview Architecture

The file upload system spans a reactive frontend architecture in JavaScript and a multi-protocol routing and saving engine in Go. It handles native browser drag-and-drop events, mobile file inputs, queue scheduling, and resumption protocols.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual upload stages to specific JavaScript functions and Go backend entities in the codebase.

```mermaid
graph TD
    subgraph "Frontend Upload Controller [public/assets/pages/filespage/ctrl_upload.js]"
        Drop["Drop Zone & FAB<br/>componentFilezone() / componentUploadFAB()"]
        Process["Process Files & Items<br/>processFiles() / processItems()"]
        Queue["Upload Queue State<br/>workers$ BehaviorSubject"]
    end
    
    subgraph "Server Routing [server/routes.go]"
        SaveRoute["/api/files/save<br/>files.FileSave"]
    end
    
    subgraph "Backend Protocol Handler [server/pkg/files/handler_save.go]"
        Dispatcher["Protocol Switch<br/>FileSave()"]
        TUSHandler["TUS Protocol Handler<br/>handlerTUS()"]
        ClassicHandler["Classic Handler<br/>handlerClassic()"]
        Uploader["Chunked Uploader<br/>createChunkedUploader()"]
    end

    Drop --> Process
    Process --> Queue
    Queue --> SaveRoute
    SaveRoute --> Dispatcher
    Dispatcher --> TUSHandler
    Dispatcher --> ClassicHandler
    TUSHandler --> Uploader
```

Sources:
- [public/assets/pages/filespage/ctrl_upload.js:20-64]()
- [server/routes.go:67-68]()
- [server/pkg/files/handler_save.go:26-95]()

## Frontend Upload Components

### 1. Concurrent Worker Pool (`MAX_WORKERS = 4`)
The frontend manages concurrent transfers by restricting active uploads to a maximum worker count (`MAX_WORKERS = 4`) [public/assets/pages/filespage/ctrl_upload.js:101](). This prevents browser resource exhaustion and network congestion when uploading large file batches. Tasks are tracked via the `workers$` `BehaviorSubject` [public/assets/pages/filespage/ctrl_upload.js:16]().

### 2. Directory Traversal & Folder Uploads
When users drag and drop folders into the dropzone (`componentFilezone`), the frontend recursively traverses the directory tree using Breadth-First Search (BFS) patterns. It provisions destination directories on the remote backend via `mkdir` calls [public/assets/pages/filespage/ctrl_upload.js:13]() before transmitting file payloads, ensuring the directory hierarchy exists prior to invoking backend `Save` methods.

### 3. Progress Tracking & Queue UI
The `componentUploadQueue` interface renders real-time transfer progress, speed calculations, and completion statistics [public/assets/pages/filespage/ctrl_upload.js:103-126](). Visual row states are driven by CSS classes defined in `ctrl_upload.css`:
- `.todo_color`: Queued items awaiting worker allocation [public/assets/pages/filespage/ctrl_upload.css:75-77]().
- `.error_color`: Failed uploads resulting from network errors or permission rejections [public/assets/pages/filespage/ctrl_upload.css:72-74]().
- Completed count and grand totals are updated dynamically within the header block [public/assets/pages/filespage/ctrl_upload.css:29-42]().

Sources:
- [public/assets/pages/filespage/ctrl_upload.js:16-126]()
- [public/assets/pages/filespage/ctrl_upload.css:3-125]()

## Protocol and Transport Layer

Upload requests are routed via `/api/files/save` (and `/cat`) supporting `POST` and `PATCH` methods [server/routes.go:67-68](). The backend handler `FileSave` inspects incoming headers to delegate execution to specific transport protocols [server/pkg/files/handler_save.go:26-95]().

### TUS Resumable Uploads
For resilient chunked transfers, Filestash implements the TUS protocol (`handlerTUS`) [server/pkg/files/handler_save.go:87,131-217]().
- **`HEAD` Requests**: Query the current upload offset via `Upload-Offset` and total length via `Upload-Length` to resume interrupted transfers [server/pkg/files/handler_save.go:136-149]().
- **`POST` Requests**: Initialize a new chunked upload session, registering the target path and size with `createChunkedUploader()` [server/pkg/files/handler_save.go:150-174]().
- **`PATCH` Requests**: Stream binary chunks (`application/offset+octet-stream`) at specific offsets, optionally validating integrity hashes (`Upload-Checksum` supporting `sha1` or `crc32`) [server/pkg/files/handler_save.go:175-217]().

### Classic Uploads and Preconditions
Standard single-request uploads are handled by `handlerClassic` [server/pkg/files/handler_save.go:86,97-129](). It respects `If-Unmodified-Since` preconditions by comparing modification timestamps against storage backend metadata before writing the request body directly [server/pkg/files/handler_save.go:103-121]().

### The io.Pipe Bridge
To bridge HTTP `PATCH` chunks from TUS requests and backend `Save` implementations without buffering entire multi-gigabyte files into memory or temporary disk storage, the server utilizes Go's `io.Pipe`. This streams incoming request bodies directly into the backend storage reader/writer interface.

### TUS Data Flow

```mermaid
sequenceDiagram
    participant Client as Frontend [public/assets/pages/filespage/ctrl_upload.js]
    participant Server as Route [server/routes.go]
    participant SaveHandler as FileSave [server/pkg/files/handler_save.go]
    participant Uploader as chunkedUpload [server/pkg/files/handler_save.go]
    participant Backend as Storage Backend

    Client->>Server: POST /api/files/save (Tus-Resumable)
    Server->>SaveHandler: FileSave()
    SaveHandler->>Uploader: createChunkedUploader(b.Save, path, size)
    Uploader-->>Client: 201 Created (Location Header)
    
    loop Chunk Upload
        Client->>Server: PATCH /api/files/save (Upload-Offset, application/offset+octet-stream)
        Server->>SaveHandler: handlerTUS()
        SaveHandler->>Uploader: uploader.Next(req.Body, requestOffset)
        Uploader->>Backend: Save(path, reader)
        Uploader-->>Client: 204 No Content (Upload-Offset)
    end
```

Sources:
- [server/routes.go:67-68]()
- [server/pkg/files/handler_save.go:26-217]()
- [public/assets/pages/filespage/ctrl_upload.js:20-64]()

## Permissions and Security

Upload operations pass through multiple verification layers prior to executing storage modifications:

| Security Layer | Implementation Mechanism | Code Reference |
| :--- | :--- | :--- |
| **Frontend ACL** | Reactive permission checks via `calculatePermission(currentPath(), "upload")` | [public/assets/pages/filespage/ctrl_upload.js:27-28]() |
| **Backend Permission** | `permissions.CanUpload(ctx)` validation | [server/pkg/files/handler_save.go:46-51]() |
| **Conflict Safeguards** | Enforces non-overwrite rules for users with upload-only (non-edit) rights by listing the directory | [server/pkg/files/handler_save.go:52-68]() |
| **Authorisation Hooks** | Iterates through registered authorisation middleware hooks (`Auth.Save`) | [server/pkg/files/handler_save.go:70-76]() |

If any authorization check fails, the backend immediately terminates execution and returns `ErrPermissionDenied` or `ErrConflict`.

Sources:
- [public/assets/pages/filespage/ctrl_upload.js:27-28]()
- [server/pkg/files/handler_save.go:46-76]()

---

# Page: Storage Backend Abstraction

# Storage Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/fab.css](public/assets/components/fab.css)
- [server/pkg/files/index.go](server/pkg/files/index.go)
- [server/pkg/system/linux.go](server/pkg/system/linux.go)
- [server/pkg/tracer/index.go](server/pkg/tracer/index.go)
- [server/pkg/tracer/nop.go](server/pkg/tracer/nop.go)
- [server/pkg/tracer/transport.go](server/pkg/tracer/transport.go)
- [server/pkg/tracer/types.go](server/pkg/tracer/types.go)
- [server/plugin/plg_backend_artifactory/index.go](server/plugin/plg_backend_artifactory/index.go)
- [server/plugin/plg_backend_azure/index.go](server/plugin/plg_backend_azure/index.go)
- [server/plugin/plg_backend_backblaze/index.go](server/plugin/plg_backend_backblaze/index.go)
- [server/plugin/plg_backend_dav/index.go](server/plugin/plg_backend_dav/index.go)
- [server/plugin/plg_backend_dropbox/index.go](server/plugin/plg_backend_dropbox/index.go)
- [server/plugin/plg_backend_ftp/index.go](server/plugin/plg_backend_ftp/index.go)
- [server/plugin/plg_backend_ftp/tracing.go](server/plugin/plg_backend_ftp/tracing.go)
- [server/plugin/plg_backend_gdrive/index.go](server/plugin/plg_backend_gdrive/index.go)
- [server/plugin/plg_backend_git/index.go](server/plugin/plg_backend_git/index.go)
- [server/plugin/plg_backend_ipfs/README.md](server/plugin/plg_backend_ipfs/README.md)
- [server/plugin/plg_backend_ipfs/index.go](server/plugin/plg_backend_ipfs/index.go)
- [server/plugin/plg_backend_local/direct_linux.go](server/plugin/plg_backend_local/direct_linux.go)
- [server/plugin/plg_backend_local/direct_other.go](server/plugin/plg_backend_local/direct_other.go)
- [server/plugin/plg_backend_local/index.go](server/plugin/plg_backend_local/index.go)
- [server/plugin/plg_backend_mysql/index.go](server/plugin/plg_backend_mysql/index.go)
- [server/plugin/plg_backend_nfs/auth_helper.go](server/plugin/plg_backend_nfs/auth_helper.go)
- [server/plugin/plg_backend_nfs/auth_unix.go](server/plugin/plg_backend_nfs/auth_unix.go)
- [server/plugin/plg_backend_nfs/index.go](server/plugin/plg_backend_nfs/index.go)
- [server/plugin/plg_backend_nfs4/index.go](server/plugin/plg_backend_nfs4/index.go)
- [server/plugin/plg_backend_nfs4/repo/nfs4/client.go](server/plugin/plg_backend_nfs4/repo/nfs4/client.go)
- [server/plugin/plg_backend_nop/index.go](server/plugin/plg_backend_nop/index.go)
- [server/plugin/plg_backend_nop/utils.go](server/plugin/plg_backend_nop/utils.go)
- [server/plugin/plg_backend_perkeep/index.go](server/plugin/plg_backend_perkeep/index.go)
- [server/plugin/plg_backend_perkeep/types.go](server/plugin/plg_backend_perkeep/types.go)
- [server/plugin/plg_backend_psql/index.go](server/plugin/plg_backend_psql/index.go)
- [server/plugin/plg_backend_psql/index_cat.go](server/plugin/plg_backend_psql/index_cat.go)
- [server/plugin/plg_backend_psql/index_ls.go](server/plugin/plg_backend_psql/index_ls.go)
- [server/plugin/plg_backend_psql/index_rm.go](server/plugin/plg_backend_psql/index_rm.go)
- [server/plugin/plg_backend_psql/index_save.go](server/plugin/plg_backend_psql/index_save.go)
- [server/plugin/plg_backend_psql/types.go](server/plugin/plg_backend_psql/types.go)
- [server/plugin/plg_backend_psql/utils.go](server/plugin/plg_backend_psql/utils.go)
- [server/plugin/plg_backend_s3/index.go](server/plugin/plg_backend_s3/index.go)
- [server/plugin/plg_backend_s3/utils.go](server/plugin/plg_backend_s3/utils.go)
- [server/plugin/plg_backend_sftp/index.go](server/plugin/plg_backend_sftp/index.go)
- [server/plugin/plg_backend_sftp/tracing.go](server/plugin/plg_backend_sftp/tracing.go)
- [server/plugin/plg_backend_syncthing/index_helper.go](server/plugin/plg_backend_syncthing/index_helper.go)
- [server/plugin/plg_backend_tmp/index.go](server/plugin/plg_backend_tmp/index.go)
- [server/plugin/plg_backend_url/index.go](server/plugin/plg_backend_url/index.go)
- [server/plugin/plg_backend_webdav/index.go](server/plugin/plg_backend_webdav/index.go)
- [server/plugin/plg_handler_console/index_linux.go](server/plugin/plg_handler_console/index_linux.go)
- [server/plugin/plg_handler_site/middleware.go](server/plugin/plg_handler_site/middleware.go)
- [server/plugin/plg_handler_syncthing/index.go](server/plugin/plg_handler_syncthing/index.go)
- [server/plugin/plg_image_light/index.go](server/plugin/plg_image_light/index.go)

</details>



The Storage Backend Abstraction system is a core architectural component of Filestash that enables the application to connect to multiple storage providers (such as S3, FTP, WebDAV, Git, Samba, NFS, Azure, Backblaze, and local filesystem) through a unified interface. This abstraction layer allows Filestash to support diverse storage systems without duplicating code or complicating the application logic.

## IBackend Interface

At the core of the storage abstraction is the `IBackend` interface. While defined in the `common` package, it establishes the contract that every storage plugin must satisfy to be usable by the Filestash core.

### Code Entity Space: The IBackend Contract

The following diagram bridges the abstract requirements of a storage system to the concrete Go interface methods implemented across the codebase using exact class and method names from code.

```mermaid
classDiagram
    class IBackend {
        <<interface>>
        +Init(params map[string]string, app *App) (IBackend, error)
        +Ls(path string) ([]os.FileInfo, error)
        +Cat(path string) (io.ReadCloser, error)
        +Mkdir(path string) error
        +Rm(path string) error
        +Mv(from string, to string) error
        +Save(path string, file io.Reader) error
        +Touch(path string) error
        +LoginForm() Form
    }

    class S3Backend {
        -config *aws.Config
        -threadSize int
        +Init(params map[string]string, app *App) (IBackend, error)
        +Ls(path string) (files []os.FileInfo, err error)
        +LoginForm() Form
        +Meta(path string) Metadata
    }

    class Ftp {
        -client *goftp.Client
        -params map[string]string
        -app *App
        -wg *sync.WaitGroup
        +Init(params map[string]string, app *App) (IBackend, error)
        +LoginForm() Form
        +Meta(path string) Metadata
        +Home() (string, error)
    }

    class NfsShare {
        -mount *nfs.Mount
        -v *nfs.Target
        -mu *sync.Mutex
        -wg *sync.WaitGroup
        +Init(params map[string]string, app *App) (IBackend, error)
        +LoginForm() Form
        +Meta(path string) Metadata
        +Ls(path string) ([]os.FileInfo, error)
    }

    class AzureBlob {
        -client *azblob.Client
        -ctx context.Context
        +Init(params map[string]string, app *App) (IBackend, error)
        +LoginForm() Form
        +Ls(path string) ([]os.FileInfo, error)
        +Cat(path string) (io.ReadCloser, error)
        +Stat(path string) (os.FileInfo, error)
    }

    IBackend <|-- S3Backend : implements
    IBackend <|-- Ftp : implements
    IBackend <|-- NfsShare : implements
    IBackend <|-- AzureBlob : implements
```
Sources: [server/plugin/plg_backend_s3/index.go:29-42](), [server/plugin/plg_backend_ftp/index.go:20-47](), [server/plugin/plg_backend_nfs/index.go:22-54](), [server/plugin/plg_backend_azure/index.go:18-27]()

### Interface Methods Detail

| Method | Description |
|--------|-------------|
| `Init` | Initializes the backend with connection parameters (e.g., credentials, hostnames). |
| `Ls` | Lists files and directories at a given path, returning standard `os.FileInfo`. |
| `Cat` | Reads a file and returns its contents as an `io.ReadCloser` stream. |
| `Mkdir` | Creates a directory at the specified path. |
| `Rm` | Removes a file or directory (often recursively in cloud backends). |
| `Mv` | Moves or renames a file or directory. |
| `Save` | Writes content from an `io.Reader` to a file. |
| `Touch` | Creates an empty file. |
| `LoginForm` | Returns a `Form` struct defining the UI fields required for connection. |

Sources: [server/plugin/plg_backend_s3/index.go:42-180](), [server/plugin/plg_backend_local/index.go:21-53]()

## Backend Registry and Lifecycle

Each storage backend implementation registers itself with a central registry during the Go `init()` phase. This registration allows the Filestash session manager to instantiate the correct backend based on the `type` parameter stored in a user's session.

### Code Entity Space: Registration & Instantiation Sequence

```mermaid
sequenceDiagram
    participant Plg as "plg_backend_s3.init()"
    participant Reg as "common.Backend"
    participant AppEngine as "App Engine / Session"
    
    Note over Plg: Go init() phase
    Plg->>Reg: Backend.Register("s3", S3Backend{})
    
    Note over AppEngine: User connection request
    AppEngine->>Reg: Backend.Get("s3")
    Reg->>Plg: S3Backend.Init(params, app)
    Plg-->>AppEngine: return IBackend instance
```
Sources: [server/plugin/plg_backend_s3/index.go:37-40](), [server/plugin/plg_backend_local/index.go:13-15]()

### Registration Examples
- **S3**: Registers and initializes an `S3Cache` (type `AppCache`) with size and eviction policies [server/plugin/plg_backend_s3/index.go:27-40]().
- **Local**: Registers an instance of `Local` supporting administrative password verification [server/plugin/plg_backend_local/index.go:13-31]().
- **FTP/SFTP/NFS**: Uses dedicated `AppCache` instances to manage socket and connection lifecycles [server/plugin/plg_backend_ftp/index.go:18-45](), [server/plugin/plg_backend_sftp/index.go:16-42](), [server/plugin/plg_backend_nfs/index.go:20-52]().

Sources: [server/plugin/plg_backend_s3/index.go:27-40](), [server/plugin/plg_backend_local/index.go:13-31](), [server/plugin/plg_backend_ftp/index.go:18-45]()

## Backend Implementation Variations

### 1. Object Storage (S3, Azure, Backblaze)
- **S3**: Supports `credentials.NewChainCredentials` including static keys, environment variables, and IAM roles via `stscreds.AssumeRoleProvider` [server/plugin/plg_backend_s3/index.go:53-79](). It implements multi-threaded operations controlled by `threadSize` [server/plugin/plg_backend_s3/index.go:87-92]().
- **Azure**: Uses `azblob.Client` and supports listing container hierarchies [server/plugin/plg_backend_azure/index.go:19-25](), [server/plugin/plg_backend_azure/index.go:93-120](). File streaming is managed via `azureFilecat` implementing `Read` and `Seek` [server/plugin/plg_backend_azure/index.go:135-198]().
- **Backblaze**: Authorizes accounts via B2 API, maintaining bucket mapping in `Backblaze` structs and caching query results via `backblaze_cache` [server/plugin/plg_backend_backblaze/index.go:23-43](), [server/plugin/plg_backend_backblaze/index.go:45-104]().

Sources: [server/plugin/plg_backend_s3/index.go:29-99](), [server/plugin/plg_backend_azure/index.go:18-39](), [server/plugin/plg_backend_backblaze/index.go:23-44]()

### 2. Network Protocols (FTP, SFTP, NFS, WebDAV, Git)
- **FTP**: Implements connection resilience by attempting multiple security modes (`ftp`, `ftps::implicit`, `ftps::explicit`) [server/plugin/plg_backend_ftp/index.go:86-172]().
- **SFTP**: Supports SSH authentication methods including passwords, keyboard-interactive prompts, and private keys with passphrases [server/plugin/plg_backend_sftp/index.go:128-152]().
- **NFS**: Manages Unix user identities by mapping `uid`, `gid`, and auxiliary groups via `ExtractUserInfo` and constructing `AuthUnix` credentials [server/plugin/plg_backend_nfs/index.go:81-94](), [server/plugin/plg_backend_nfs/auth_helper.go:22-49]().
- **WebDAV**: Communicates with standard WebDAV servers via `PROPFIND`, `MKCOL`, and custom HTTP request wrappers using `WebDav` clients [server/plugin/plg_backend_webdav/index.go:17-50](), [server/plugin/plg_backend_webdav/index.go:91-249]().
- **Git**: Clones and manages repositories using `go-git`, persisting modifications as Git commits via `GitLib` [server/plugin/plg_backend_git/index.go:24-72](), [server/plugin/plg_backend_git/index.go:237-278]().

Sources: [server/plugin/plg_backend_ftp/index.go:86-172](), [server/plugin/plg_backend_sftp/index.go:128-152](), [server/plugin/plg_backend_nfs/index.go:81-94](), [server/plugin/plg_backend_webdav/index.go:17-50](), [server/plugin/plg_backend_git/index.go:24-72]()

### 3. Local and Temporary Filesystems
- **Local**: Interacts directly with the host filesystem using safety wrappers `SafeOsOpenFile` and `SafeOsMkdir` [server/plugin/plg_backend_local/index.go:17-31](), [server/plugin/plg_backend_local/index.go:72-154]().
- **Tmp**: Provides isolated temporary storage spaces for users, managed by `ChrootCache` with automatic cleanup on eviction [server/plugin/plg_backend_tmp/index.go:18-30](), [server/plugin/plg_backend_tmp/index.go:36-52]().

Sources: [server/plugin/plg_backend_local/index.go:17-31](), [server/plugin/plg_backend_tmp/index.go:18-52]()

## Connection Resilience and AppCache

Filestash uses the `AppCache` pattern to reuse expensive network connections and authentication tokens across multiple HTTP requests within user sessions.

```mermaid
graph TD
    InitReq["Request Init(params)"] --> CacheCheck{"AppCache.Get(params)"}
    CacheCheck -- "Hit" --> AddGroup["Increment WaitGroup"]
    AddGroup --> ReturnBackend["Return Existing Backend"]
    CacheCheck -- "Miss" --> DialBackend["Dial / Connect to Backend"]
    DialBackend --> CacheSet["AppCache.Set(params, backend)"]
    CacheSet --> RegisterEvict["Register OnEvict Hook"]
    RegisterEvict --> ReturnBackend
    
    ContextDone["Context.Done()"] --> DecGroup["Decrement WaitGroup"]
    DecGroup --> WaitClose{"Wait for WaitGroup Done"}
    WaitClose --> OnEvictClose["OnEvict: Close / Unmount Session"]
```
Sources: [server/plugin/plg_backend_nfs/index.go:37-51](), [server/plugin/plg_backend_ftp/index.go:30-44](), [server/plugin/plg_backend_sftp/index.go:27-41]()

## Security, Path Validation, and Summary Table

Filestash enforces strict path normalization and permission checks across storage backends to prevent directory traversal vulnerabilities and unauthorized access.

### Backend Implementation Summary

| Backend | Struct Name | Key Method / API | Source File |
|---------|-------------|------------------|-------------|
| **S3** | `S3Backend` | `ListObjectsV2PagesWithContext` | [server/plugin/plg_backend_s3/index.go:29]() |
| **Azure** | `AzureBlob` | `NewListBlobsHierarchyPager` | [server/plugin/plg_backend_azure/index.go:18]() |
| **FTP** | `Ftp` | `goftp.DialConfig` | [server/plugin/plg_backend_ftp/index.go:20]() |
| **SFTP** | `Sftp` | `ssh.Dial` & `sftp.NewClient` | [server/plugin/plg_backend_sftp/index.go:18]() |
| **NFS** | `NfsShare` | `nfs.DialMount` & `ReadDirPlus` | [server/plugin/plg_backend_nfs/index.go:22]() |
| **WebDAV** | `WebDav` | `PROPFIND` XML decoder | [server/plugin/plg_backend_webdav/index.go:17]() |
| **Git** | `Git` | `go-git` repository manager | [server/plugin/plg_backend_git/index.go:24]() |
| **Local** | `Local` | `SafeOsOpenFile` | [server/plugin/plg_backend_local/index.go:17]() |
| **Backblaze**| `Backblaze`| `b2_authorize_account` | [server/plugin/plg_backend_backblaze/index.go:23]() |

Sources: [server/plugin/plg_backend_s3/index.go:29](), [server/plugin/plg_backend_azure/index.go:18](), [server/plugin/plg_backend_ftp/index.go:20](), [server/plugin/plg_backend_sftp/index.go:18](), [server/plugin/plg_backend_nfs/index.go:22](), [server/plugin/plg_backend_webdav/index.go:17](), [server/plugin/plg_backend_git/index.go:24](), [server/plugin/plg_backend_local/index.go:17](), [server/plugin/plg_backend_backblaze/index.go:23]()

---

# Page: Sharing and Public Links

# Sharing and Public Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/router_frontoffice.js](public/assets/boot/router_frontoffice.js)
- [public/assets/pages/ctrl_sharepage.css](public/assets/pages/ctrl_sharepage.css)
- [public/assets/pages/ctrl_sharepage.js](public/assets/pages/ctrl_sharepage.js)
- [server/pkg/env/generator.go](server/pkg/env/generator.go)
- [server/pkg/session/from.go](server/pkg/session/from.go)
- [server/pkg/share/from.go](server/pkg/share/from.go)
- [server/pkg/share/handler.go](server/pkg/share/handler.go)
- [server/pkg/share/model.go](server/pkg/share/model.go)
- [server/pkg/share/webdav_handler.go](server/pkg/share/webdav_handler.go)
- [server/pkg/share/webdav_model.go](server/pkg/share/webdav_model.go)
- [server/pkg/workflow/trigger/filewatch.go](server/pkg/workflow/trigger/filewatch.go)

</details>



## Purpose and Scope
This page documents the public link and sharing architecture in Filestash, located in `server/pkg/share/` and `public/assets/pages/ctrl_sharepage.js`. It covers the share link model, database persistence, request interception, the proof-based security system (passwords and email OTP codes), the WebDAV gateway enabling shares to be mounted as network drives, and the reactive frontend controller handling share login flows.

---

## 1. Share Link Model and Database Schema
Share links allow external users to access specific files or directories without a standard user account. The core data model and persistence logic are implemented in `server/pkg/share/model.go` and exposed via HTTP endpoints in `server/pkg/share/handler.go`.

When a share is created or queried, `ShareUpsert` serializes parameters into a SQLite database (`server/pkg/share/model.go:106-160`). The database schema tracks shares via the `Share` table, linking them to backend storage targets via `Location`.

### Key Functions and Data Structures
* `ShareRedact(s Share) Share`: Strips authentication tokens and substitutes passwords with `PASSWORD_DUMMY` before returning share metadata to clients [server/pkg/share/model.go:30-37]().
* `ShareIsValid(s Share) error`: Validates share expiration timestamps against the current time (`410 Gone` if expired) [server/pkg/share/model.go:39-47]().
* `ShareGet(id string) (Share, error)`: Retrieves a share record from the SQLite database by its unique identifier [server/pkg/share/model.go:87-104]().
* `ShareUpsert(p *Share) error`: Creates or updates a share record, hashing passwords with `bcrypt` if modified [server/pkg/share/model.go:106-160]().
* `ShareListHandler` & `ShareUpsertHandler`: REST handlers managing share CRUD operations under `/api/share/` [server/pkg/share/handler.go:18-90]().

### Request Interception (`FromRequest`)
Incoming requests targeting a shared resource are intercepted by `FromRequest` (`server/pkg/share/from.go:18-73`). It extracts the share ID via `_extractShareId` (`server/pkg/share/from.go:75-85`), verifies feature flags, checks expiration, and validates proof tokens passed through cookies or HTTP Basic Authentication headers.

```mermaid
graph TD
    A["HTTP Request"] --> B["_extractShareId(req)"]
    B --> C{{"Share ID Found?"}}
    C -->|No| D["Return Empty Share"]
    C -->|Yes| E["ShareGet(shareID)"]
    E --> F["ShareIsValid(s)"]
    F --> G["ShareVerified(req) & BasicAuth"]
    G --> H["ShareRemainings()"]
    H -->|Has Remainder| I["Return Error 400 Unauthorized"]
    H -->|Satisfied| J["Return Active Share Model"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `server/pkg/share/model.go:30-160](), `server/pkg/share/handler.go:18-90](), `server/pkg/share/from.go:18-85`*

---

## 2. Share Proof System (Password and Email Verification)
To restrict access to sensitive shares, Filestash implements a multi-factor **Proof System**. Proofs can require a shared password, email whitelist validation, or a one-time passcode (OTP) sent via SMTP.

### Proof Verification Flow
1. **Initiation**: When a user visits `/s/{id}`, `ShareVerifyProofHandler` evaluates required vs. verified proofs [server/pkg/share/handler.go:102-124]().
2. **Execution**: `ShareVerify(s Share, proof Proof)` processes submitted credentials [server/pkg/share/model.go:171-247]().
   * **Password Proof**: Validates against the stored `bcrypt` hash with a `1000ms` brute-force mitigation delay [server/pkg/share/model.go:174-185]().
   * **Email Proof**: Validates the email against an allowed list (`s.Users`), generates a 4-character verification code, and dispatches an HTML email using `gomail` (`server/pkg/share/model.go:187-247`) [server/pkg/share/model.go:187-247]().
3. **Persistence**: Verified proofs are serialized, encrypted using `SECRET_KEY_DERIVATE_FOR_PROOF`, and stored in the `filestash_proof` HTTP cookie (`COOKIE_NAME_PROOF`) [server/pkg/share/handler.go:176-189]().

```mermaid
graph TD
    A["ShareVerifyProofHandler"] --> B["ShareGet(share_id)"]
    B --> C["ShareVerify(s, submittedProof)"]
    C --> D{{"Proof Type"}}
    D -->|Password| E["bcrypt.CompareHashAndPassword"]
    D -->|Email| F["Verify Email Whitelist & Send OTP via gomail"]
    D -->|Code| G["Validate Verification Table Row"]
    E --> H["Append to verifiedProof"]
    F --> H
    G --> H
    H --> I["Encrypt & Set COOKIE_NAME_PROOF"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `server/pkg/share/model.go:171-247](), `server/pkg/share/handler.go:102-210`*

---

## 3. WebDAV Gateway for Shared Links
Filestash includes a fully functional WebDAV server dedicated to shared links, allowing external clients (like macOS Finder, Windows Explorer, or Linux davfs2) to mount shared folders directly.

### Architecture and Components
* **`WebdavHandler`**: Inspects HTTP methods (`GET`, `PUT`, `PROPFIND`, `MKCOL`, `DELETE`, etc.) and enforces share permissions (`CanRead`, `CanEdit`, `CanUpload`) [server/pkg/share/webdav_handler.go:16-63]().
* **`WebdavBlacklist`**: Middleware that filters out garbage files generated by operating system clients (e.g., `.DS_Store`, `._*`, `.Spotlight-V100`, `.localized`), responding with `403 Forbidden` or `405 Method Not Allowed` to prevent flooding storage backends [server/pkg/share/webdav_handler.go:70-143]().
* **`WebdavFs` & `WebdavFile`**: Implements `webdav.FileSystem` and `webdav.File` interfaces. It provides memoization and temporary local file caching (`TMP_PATH`) to handle greedy WebDAV client requests without overwhelming the underlying `IBackend` storage [server/pkg/share/webdav_model.go:35-150]().

```mermaid
graph TD
    A["WebdavHandler"] --> B["WebdavBlacklist"]
    B --> C["webdav.Handler"]
    C --> D["NewWebdavFs()"]
    D --> E["WebdavFile.OpenFile / Stat / Readdir"]
    E --> F["pull_remote_file() / push_to_remote_if_needed()"]
    F --> G["IBackend Storage Adapter"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `server/pkg/share/webdav_handler.go:16-143](), `server/pkg/share/webdav_model.go:35-252`*

---

## 4. Frontend Share Controller and Flow
The frontend component responsible for handling incoming share requests is `ctrl_sharepage.js`, mapped to the `/s/.*` route in the frontoffice router [public/assets/boot/router_frontoffice.js:9]().

### State Machine and UI Lifecycle
Managed via RxJS `BehaviorSubject`, the controller cycles through authentication steps (`password`, `email`, `code`, `done`) [public/assets/pages/ctrl_sharepage.js:17-34]():
* `null`: Initial verification check against `api/share/${shareID}/proof` (`verify`) [public/assets/pages/ctrl_sharepage.js:84-97]().
* `password` / `email` / `code`: Renders input forms with smooth SVG icon transitions and autofocus handlers (`ctrlAbstract`) [public/assets/pages/ctrl_sharepage.js:36-82, 103-153]().
* `done`: Navigates the user to the file browser (`/files/?share=${shareID}`) or file viewer (`/view/...`) depending on whether the share targets a directory or single file [public/assets/pages/ctrl_sharepage.js:27-31]().

```mermaid
graph TD
    A["URL: /s/{shareID}"] --> B["default() Controller Init"]
    B --> C["verify(render, { body: null })"]
    C --> D{{"Response key?"}}
    D -->|"" (Empty)| E["Set Step: done -> Navigate to Files/Viewer"]
    D -->|"password"| F["ctrlPassword() Render Form"]
    D -->|"email"| G["ctrlEmail() Render Form"]
    D -->|"code"| H["ctrlEmailCodeVerification() Render Form"]
    F --> I["Submit Credentials to api/share/{id}/proof"]
    G --> I
    H --> I
    I --> C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `public/assets/boot/router_frontoffice.js:9](), `public/assets/pages/ctrl_sharepage.js:1-154`*

---

# Page: File Viewers and Editors

# File Viewers and Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/loader.js](public/assets/components/loader.js)
- [public/assets/lib/animate.js](public/assets/lib/animate.js)
- [public/assets/lib/chromecast.js](public/assets/lib/chromecast.js)
- [public/assets/pages/ctrl_viewerpage.js](public/assets/pages/ctrl_viewerpage.js)
- [public/assets/pages/viewerpage/application_audio.js](public/assets/pages/viewerpage/application_audio.js)
- [public/assets/pages/viewerpage/application_downloader.js](public/assets/pages/viewerpage/application_downloader.js)
- [public/assets/pages/viewerpage/application_ebook.js](public/assets/pages/viewerpage/application_ebook.js)
- [public/assets/pages/viewerpage/application_editor.js](public/assets/pages/viewerpage/application_editor.js)
- [public/assets/pages/viewerpage/application_image.css](public/assets/pages/viewerpage/application_image.css)
- [public/assets/pages/viewerpage/application_image.js](public/assets/pages/viewerpage/application_image.js)
- [public/assets/pages/viewerpage/application_video.js](public/assets/pages/viewerpage/application_video.js)
- [public/assets/pages/viewerpage/component_menubar.js](public/assets/pages/viewerpage/component_menubar.js)
- [public/assets/pages/viewerpage/mimetype.js](public/assets/pages/viewerpage/mimetype.js)

</details>



## Purpose and Scope

This document details Filestash's file viewing and editing system, which allows users to view, edit, and interact with various file types directly in the browser. This system encompasses MIME type detection, viewer selection, and specialized viewers for different file formats including text/code, images, PDFs, videos, audio, and more.

For information about file management and navigation interfaces, see [File Management](#3) and [File Browser Interface](#3.1). For details on uploading files, see [File Upload System](#3.2).

## Viewer System Architecture

The Filestash file viewer system is built around dynamically selecting and loading the appropriate viewer component based on the file's MIME type. The `ctrl_viewerpage.js` controller acts as the main entry point for the viewer SPA, orchestrating the loading of specific application modules via a module memory cache [public/assets/pages/ctrl_viewerpage.js:19-62]().

### System Flow Diagram
The following diagram maps the high-level request to the specific code entities responsible for rendering the viewer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User clicks a file"]
        FileDetection["Determine File Type"]
        ModuleLoading["Load Specialized UI"]
    end

    subgraph "Code Entity Space"
        UserRequest --> ctrl_viewerpage["ctrl_viewerpage.js: WithShell"]
        ctrl_viewerpage --> opener["mimetype.js: opener()"]
        opener --> getMimeType["mimetype.js: getMimeType()"]
        getMimeType --> mime_json["config/mime.json"]
        
        opener --> loadModule["ctrl_viewerpage.js: loadModuleWithMemory()"]
        
        loadModule --> app_editor["application_editor.js"]
        loadModule --> app_image["application_image.js"]
        loadModule --> app_video["application_video.js"]
        loadModule --> app_table["application_table.js"]
        loadModule --> app_pdf["application_pdf.js"]
    end
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:19-52]()
- [public/assets/pages/ctrl_viewerpage.js:64-86]()
- [public/assets/pages/viewerpage/mimetype.js:3-42]()
- [public/assets/pages/viewerpage/application_editor.js:27-41]()

## MIME Type System and Viewer Selection

### MIME Type Detection

The viewer selection begins with determining the file's MIME type based on its extension. This mapping is defined in `config/mime.json` and is utilized by the client-side `getMimeType` helper [public/assets/pages/viewerpage/mimetype.js:44-46]().

### Opener Dispatch System

The `opener` function follows a hierarchical approach to determine the appropriate viewer application:
1. **Plugin Overrides**: Check for high-priority overrides via `window.overrides["xdg-open"]` [public/assets/pages/viewerpage/mimetype.js:7-12]().
2. **Registered Plugins**: Check for installed plugins registered for the specific MIME type [public/assets/pages/viewerpage/mimetype.js:14-15]().
3. **Hardcoded Defaults**: Fall back to built-in handlers based on MIME category (e.g., `text/*` or `application/json` defaults to the editor) [public/assets/pages/viewerpage/mimetype.js:17-41]().

For details, see [MIME Type System](#4.1).

Sources:
- [public/assets/pages/viewerpage/mimetype.js:1-46]()

## Core Viewer Types

### Text and Code Editor
The code editor uses CodeMirror and supports advanced features like Vim/Emacs keybindings [public/assets/pages/viewerpage/application_editor.js:81-102](). It implements a `MAX_EDIT_SIZE` limit of 100MB [public/assets/pages/viewerpage/application_editor.js:23]() and a specialized save pipeline that uses a Floating Action Button (FAB) to trigger the `save` command [public/assets/pages/viewerpage/application_editor.js:145-162]().

For details, see [Text and Code Editor](#4.2).

### Media Viewers
Dedicated viewers handle media content with specialized libraries:
- **Images**: Features EXIF information panels, zoom capabilities, and Chromecast support for JPEGs and PNGs [public/assets/pages/viewerpage/application_image.js:59-123]().
- **Video**: Uses `hls.js` for streaming and custom playback controls [public/assets/pages/viewerpage/application_video.js:8-91]().
- **Audio**: Integrates `WaveSurfer` for visual waveform rendering and playback [public/assets/pages/viewerpage/application_audio.js:44-74]().

For details, see [Media Viewers](#4.3).

### Table Viewer
The table viewer (`application_table.js`) provides a high-interface for tabular data (CSV, Excel).
- **Infinite Scroll**: Loads rows in chunks to maintain performance.
- **In-memory Search**: Real-time filtering of the table body.

### PDF Viewer
Filestash employs a dual-strategy for PDFs:
1. **Native**: Uses the browser's built-in `<embed>` tag if available.
2. **PDF.js**: Falls back to canvas-based rendering using the `pdfjsLib` for browsers without native support.

### Map Viewer
Geospatial data (GeoJSON, KML, etc.) is rendered using the Leaflet library. It supports popup content and automatic map centering based on the data bounds.

### Office Document Integration
Filestash integrates with external office suites (OnlyOffice, Collabora) and provides client-side viewing capabilities for documents.

For details, see [Office Document Integration](#4.4).

## Component Lifecycle and UI Patterns

Viewers generally follow a common lifecycle pattern managed by the `viewerpage` controller:

```mermaid
sequenceDiagram
    participant Ctrl as ctrl_viewerpage.js
    participant App as application_*.js
    participant Menu as component_menubar.js
    participant Loader as components/loader.js

    Ctrl->>App: default(render, opts)
    App->>Loader: createLoader($page)
    App->>Menu: renderMenubar($menubar, buttons)
    Note over App: Fetch content (ajax/cat)
    App->>Loader: removeLoader()
    App->>App: Render content to DOM
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:64-75]()
- [public/assets/pages/viewerpage/application_editor.js:27-46]()
- [public/assets/pages/viewerpage/component_menubar.js:41-47]()
- [public/assets/components/loader.js:47-79]()

---

# Page: MIME Type System

# MIME Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/loader.js](public/assets/components/loader.js)
- [public/assets/lib/animate.js](public/assets/lib/animate.js)
- [public/assets/pages/ctrl_viewerpage.js](public/assets/pages/ctrl_viewerpage.js)
- [public/assets/pages/viewerpage/application_skeleton.css](public/assets/pages/viewerpage/application_skeleton.css)
- [public/assets/pages/viewerpage/application_skeleton.js](public/assets/pages/viewerpage/application_skeleton.js)
- [public/assets/pages/viewerpage/mimetype.js](public/assets/pages/viewerpage/mimetype.js)
- [server/generator/constants.go](server/generator/constants.go)
- [server/generator/mime.go](server/generator/mime.go)
- [server/plugin/plg_security_svg/index.go](server/plugin/plg_security_svg/index.go)

</details>



The MIME Type System in Filestash is responsible for detecting file types based on file extensions and mapping them to appropriate viewer components. This system allows Filestash to provide specialized viewing and editing experiences for different file formats, such as text editors for code files, image viewers for photos, PDF viewers for documents, and media players for audio and video.

## Core Components

The MIME Type System consists of three main components:

1.  **MIME Type Configuration**: A mapping of file extensions to MIME types stored in `config/mime.json` [config/mime.json:1-217]().
2.  **MIME Type Detection**: Logic to extract file extensions and determine MIME types [public/assets/pages/viewerpage/mimetype.js:44-46]().
3.  **Opener Selection**: Logic that selects the appropriate viewer component based on detected MIME types [public/assets/pages/viewerpage/mimetype.js:3-42]().

### MIME Type System Architecture

The following diagram maps the logical flow to specific code entities within the Filestash frontend.

```mermaid
flowchart TD
    subgraph "LogicLayer"
        ctrl_viewer["ctrl_viewerpage.js"] -- "1. Calls" --> opener["opener() in mimetype.js"]
        opener -- "2. Uses" --> getMimeType["getMimeType() in mimetype.js"]
        getMimeType -- "3. Reads" --> mime_json["config/mime.json"]
    end

    subgraph "DispatchLayer"
        opener -- "Checks" --> overrides["window.overrides['xdg-open']"]
        opener -- "Checks" --> plg_model["get() in model/plugin.js"]
        opener -- "Default" --> default_logic["Category Mapping Logic"]
    end

    subgraph "ExecutionLayer"
        loadModule["loadModule() in ctrl_viewerpage.js"] -- "Imports" --> AppEditor["application_editor.js"]
        loadModule -- "Imports" --> AppTable["application_table.js"]
        loadModule -- "Imports" --> AppPDF["application_pdf.js"]
        loadModule -- "Imports" --> AppSkeleton["application_skeleton.js"]
    end

    default_logic --> loadModule
    overrides --> loadModule
    plg_model --> loadModule
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:19-52]()
- [public/assets/pages/viewerpage/mimetype.js:3-46]()
- [public/assets/model/plugin.js:1-15]()

## MIME Type Configuration

Filestash maintains a comprehensive database of file extension to MIME type mappings in the `config/mime.json` file [config/mime.json:1-217](). This configuration is also compiled into the Go backend via a generator script [server/generator/mime.go:1-20]() which creates `server/common/mime_generated.go`.

A small excerpt from the configuration file:

| Extension | MIME Type |
| :--- | :--- |
| `docx` | `application/word` | [config/mime.json:54]() |
| `js` | `application/javascript` | [config/mime.json:123]() |
| `json` | `application/json` | [config/mime.json:124]() |
| `org` | `text/org` | [config/mime.json:176]() |
| `parquet` | `application/vnd.apache.parquet` | [config/mime.json:178]() |

Sources:
- [config/mime.json:1-217]()
- [server/generator/mime.go:1-20]()

## MIME Type Detection

The core of MIME type detection is implemented in the `getMimeType` function. It performs a case-insensitive lookup of the final segment of the filename [public/assets/pages/viewerpage/mimetype.js:44-46]().

```javascript
export function getMimeType(file, mimes = {}) {
    return mimes[file.split(".").slice(-1)[0].toLowerCase()] || "text/plain";
}
```

Sources:
- [public/assets/pages/viewerpage/mimetype.js:44-46]()

## Opener Selection

After determining the MIME type, the `opener` function in `mimetype.js` selects an appropriate viewer component. This selection follows a priority order:

1.  **XDG-Open Override**: Checks if a plugin has registered an override via `window.overrides["xdg-open"]` [public/assets/pages/viewerpage/mimetype.js:7-12]().
2.  **Registered Plugins**: Checks the plugin model for a specific MIME handler using `getPlugin(mime)` [public/assets/pages/viewerpage/mimetype.js:14-15]().
3.  **Hardcoded Defaults**: Maps categories (e.g., `image/*`, `video/*`) or specific types to internal applications [public/assets/pages/viewerpage/mimetype.js:17-41]().

### Opener Dispatch Mapping

| Condition | Opener App | Target Code |
| :--- | :--- | :--- |
| `type === "text"` | `editor` | `application_editor.js` |
| `mime === "application/pdf"` | `pdf` | `application_pdf.js` |
| `type === "image"` | `image` | `application_image.js` |
| `mime === "application/x-form"` | `form` | `application_form.js` |
| `mime === "application/geo+json"` | `map` | `application_map.js` |
| Fallback | `editor` | `application_editor.js` |

Sources:
- [public/assets/pages/viewerpage/mimetype.js:3-42]()
- [public/assets/pages/ctrl_viewerpage.js:19-52]()

## Viewer Component Loading

The loading process is orchestrated by `ctrl_viewerpage.js`. It uses a dynamic import mechanism to fetch the necessary application code only when needed [public/assets/pages/ctrl_viewerpage.js:19-62]().

```mermaid
sequenceDiagram
    participant Ctrl as "ctrl_viewerpage.js"
    participant Mime as "mimetype.js"
    participant Plugin as "model/plugin.js"
    participant App as "application_*.js"

    Ctrl->>Mime: "opener(filename, config)"
    Mime->>Mime: "getMimeType()"
    Mime-->>Ctrl: "[openerName, options]"
    Ctrl->>Ctrl: "loadModule(openerName)"
    Ctrl->>App: "default(render, { ...opts })"
    alt "is Plugin Based"
        App->>Plugin: "load(mime)"
        Plugin-->>App: "plugin_loader"
        App->>App: "plugin_loader(createRender($container), ...)"
    end
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:64-75]()
- [public/assets/pages/viewerpage/application_skeleton.js:22-33]()

## Specialized Application Handlers

### Form Viewer (`application_form.js`)
Handles files with the `application/x-form` MIME type [public/assets/pages/viewerpage/mimetype.js:28-29](). This is notably used by the LDAP backend, where directory entries are represented as `.form` files to allow attribute editing.

### Skeleton Viewer (`application_skeleton.js`)
A generic wrapper used when a MIME type is handled by an external plugin. It attempts to load the plugin using `loadPlugin(mime)` and falls back to the downloader if no specialized loader is found [public/assets/pages/viewerpage/application_skeleton.js:22-33](). It manages the rendering of a standard menubar [public/assets/pages/viewerpage/application_skeleton.js:12-19]() and a loading state [public/assets/pages/viewerpage/application_skeleton.js:21]().

### Server-Side MIME Generation
The backend maintains its own copy of the MIME database. The `server/generator/mime.go` script reads `config/mime.json` [server/generator/mime.go:1-20]() and generates server-side mappings used during file handling and security filters (such as SVG sanitization via `server/plugin/plg_security_svg/index.go:34-42]`).

Sources:
- [public/assets/pages/viewerpage/application_skeleton.js:11-34]()
- [server/generator/mime.go:1-20]()
- [server/plugin/plg_security_svg/index.go:34-42]()
- [public/assets/pages/ctrl_viewerpage.js:69-73]()

---

# Page: Text and Code Editor

# Text and Code Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/bundler_complete.js](public/assets/boot/bundler_complete.js)
- [public/assets/boot/bundler_init.js](public/assets/boot/bundler_init.js)
- [public/assets/embed/filestash-image.js](public/assets/embed/filestash-image.js)
- [public/assets/embed/filestash-map.js](public/assets/embed/filestash-map.js)
- [public/assets/embed/filestash-table.js](public/assets/embed/filestash-table.js)
- [public/assets/helpers/loader_wasm.js](public/assets/helpers/loader_wasm.js)
- [public/assets/lib/chromecast.js](public/assets/lib/chromecast.js)
- [public/assets/model/plugin.js](public/assets/model/plugin.js)
- [public/assets/pages/viewerpage/application_audio.js](public/assets/pages/viewerpage/application_audio.js)
- [public/assets/pages/viewerpage/application_downloader.js](public/assets/pages/viewerpage/application_downloader.js)
- [public/assets/pages/viewerpage/application_ebook.js](public/assets/pages/viewerpage/application_ebook.js)
- [public/assets/pages/viewerpage/application_editor.js](public/assets/pages/viewerpage/application_editor.js)
- [public/assets/pages/viewerpage/application_editor/orgmode.js](public/assets/pages/viewerpage/application_editor/orgmode.js)
- [public/assets/pages/viewerpage/application_image.css](public/assets/pages/viewerpage/application_image.css)
- [public/assets/pages/viewerpage/application_image.js](public/assets/pages/viewerpage/application_image.js)
- [public/assets/pages/viewerpage/application_video.js](public/assets/pages/viewerpage/application_video.js)
- [public/assets/pages/viewerpage/component_menubar.js](public/assets/pages/viewerpage/component_menubar.js)
- [public/package.json](public/package.json)
- [server/plugin/plg_editor_codemirror/assets/application_editor.patch](server/plugin/plg_editor_codemirror/assets/application_editor.patch)
- [server/plugin/plg_editor_codemirror/config.go](server/plugin/plg_editor_codemirror/config.go)
- [server/plugin/plg_editor_codemirror/handler.go](server/plugin/plg_editor_codemirror/handler.go)
- [server/plugin/plg_editor_codemirror/index.go](server/plugin/plg_editor_codemirror/index.go)
- [server/plugin/plg_editor_codemirror/state.go](server/plugin/plg_editor_codemirror/state.go)
- [server/plugin/plg_editor_codemirror/types.go](server/plugin/plg_editor_codemirror/types.go)

</details>



The Text and Code Editor is a core viewer module in Filestash designed to inspect and modify text documents, source code, and structured notes directly within the browser interface. Built around **CodeMirror**, it handles syntax highlighting, code folding, multi-cursor editing, keybinding schemes (Sublime, Vim, Emacs), and specialized text runtimes like Org-mode.

---

## 1. Purpose and Scope

The scope of this page covers the frontend implementation of the text/code editor (`application_editor.js`), its integration with the viewer dispatch system, binary/size restrictions (`MAX_EDIT_SIZE`), dynamic mode loading, the reactive save pipeline, and the backend server plugin `plg_editor_codemirror` that extends or patches its baseline capabilities.

Sources: [public/assets/pages/viewerpage/application_editor.js:23-33]()

---

## 2. Architecture and Data Flow

When a file is targeted for editing, the viewer routing system invokes `application_editor.js`. Content is asynchronously retrieved from the storage backend, analyzed for size and binary signatures, and bound to a CodeMirror DOM container (`.component_editor`).

```mermaid
graph TD
    subgraph "Natural Language Space: Routing and Selection"
        Router["ctrl_viewerpage.js"] -->|"dispatches"| MimeCheck["mimetype.js::opener"]
        MimeCheck -->|"resolves to"| EditorApp["application_editor.js"]
    end

    subgraph "Code Entity Space: Initialization Pipeline"
        EditorApp -->|"calls stat()"| StatCheck["model_files.js::stat"]
        EditorApp -->|"calls cat()"| CatContent["model_files.js::cat"]
        StatCheck -->|"validates size"| SizeLimit["MAX_EDIT_SIZE = 100MB"]
        SizeLimit -->|Exceeded| Downloader["application_downloader.js"]
        CatContent -->|"streams data"| CMInstance["window.CodeMirror"]
    end

    subgraph "Code Entity Space: Extension and Save"
        CMInstance -->|"loads mode"| ModeLoader["loadMode()"]
        CMInstance -->|"listens change"| DirtyState["Observable Change Stream"]
        DirtyState -->|"triggers"| Fab["component-fab (Saving)"]
        Fab -->|"executes"| SaveCmd["CodeMirror.commands.save()"]
        SaveCmd -->|"persists"| SaveAPI["model_files.js::save"]
    end
```

Sources: [public/assets/pages/viewerpage/application_editor.js:27-155]()

---

## 3. Editor Initialization and Size Limits

The editor initializes inside an RxJS setup pipe that concurrently validates file metadata and content streams before mounting CodeMirror.

*   **Size Restriction**: Before loading the entire file into memory, `stat()` inspects the file length against `MAX_EDIT_SIZE` ($100 \times 1024 \times 1024$ bytes). If this limit is exceeded, the pipeline aborts and falls back to `application_downloader.js` [public/assets/pages/viewerpage/application_editor.js:23-57]().
*   **Timeout Guard**: A race condition timer (`TIME_BEFORE_ABORT_EDIT` = 5000ms) safeguards against hanging network streams [public/assets/pages/viewerpage/application_editor.js:22-54]().
*   **Binary Content Check**: `has_binary(content)` evaluates the payload; binary streams trigger an automatic fallback to download-only mode [public/assets/pages/viewerpage/application_editor.js:61-67]().
*   **Access Control**: Read-only restrictions are enforced based on the user's ACL permissions. If `PUT` or `POST` actions are missing from the `acl$` stream, CodeMirror initializes with `readOnly: true` [public/assets/pages/viewerpage/application_editor.js:87]().

Sources: [public/assets/pages/viewerpage/application_editor.js:22-108]()

---

## 4. Language Modes and Keybindings

The editor determines syntax highlighters and keyboard shortcuts dynamically based on configuration profiles and file extensions.

### Dynamic Mode Loading
The file extension is extracted via `extname(getFilename())` and mapped to a corresponding CodeMirror mode loader (`loadMode`) [public/assets/pages/viewerpage/application_editor.js:72-74](). 

### Keymap Integration
User preferences retrieved from `getConfig().editor` dictate the active keymap schema:
*   **Sublime**: The default fallback keymap [public/assets/pages/viewerpage/application_editor.js:85]().
*   **Vim / Emacs**: Loaded if explicitly configured. For instance, the Emacs keymap injects custom hotkey bindings such as `Ctrl-X Ctrl-C` to trigger a window history back navigation [public/assets/pages/viewerpage/application_editor.js:96-98]().

Sources: [public/assets/pages/viewerpage/application_editor.js:69-102]()

---

## 5. Multi-Stage Save Pipeline

The editor tracks modifications via reactive streams to update UI states and trigger persistence operations.

```mermaid
graph TD
    subgraph "Natural Language Space: User Modification Flow"
        UserEdit["User Modifies Text"] -->|"fires"| CMChange["CodeMirror 'change' Event"]
    end

    subgraph "Code Entity Space: Pipeline Logic"
        CMChange -->|"emits"| StreamEval["content$.pipe(compare old vs new)"]
        StreamEval -->|"content matches"| HideFab["Hide FAB & Clear Indicator"]
        StreamEval -->|"content differs"| ShowFab["Reveal FAB with slideXIn()"]
        ShowFab -->|"sets"| BreadcrumbIndicator["Breadcrumb 'indicator=true'"]
        ShowFab -->|"binds onclick"| SaveCommand["window.CodeMirror.commands.save"]
        SaveCommand -->|"invokes"| BackendSave["model_files.js::save()"]
    end
```

Sources: [public/assets/pages/viewerpage/application_editor.js:127-155]()

1.  **Change Event Emission**: Any document mutation triggers a CodeMirror `change` event observer [public/assets/pages/viewerpage/application_editor.js:129]().
2.  **Dirty State Evaluation**: If `newContent === oldContent`, the Floating Action Button (`$fab`) is hidden and the breadcrumb indicator is removed [public/assets/pages/viewerpage/application_editor.js:135-140]().
3.  **UI Assertion**: When modifications are present, the breadcrumb receives an indicator attribute, the FAB animates into view via `slideXIn(40)`, and its icon updates to `_ICON.SAVING` [public/assets/pages/viewerpage/application_editor.js:141-147]().
4.  **Command Execution**: Clicking the FAB invokes `window.CodeMirror.commands.save(editor)`, feeding the buffer into the backend save pipeline [public/assets/pages/viewerpage/application_editor.js:145-154]().

Sources: [public/assets/pages/viewerpage/application_editor.js:127-155]()

---

## 6. Specialized Editors and Plugins

### Org-Mode Integration
When a file matching the `.org` extension is opened, the editor initializes the specialized Org-mode helper [public/assets/pages/viewerpage/application_editor.js:99-100]():
*   `window.CodeMirror.orgmode.init(editor)` configures folding, agenda views, and syntax rules.
*   An `onDestroy(cleanup)` hook ensures DOM listeners and internal states are garbage collected when navigating away [public/assets/pages/viewerpage/application_editor.js:100-102]().

### `plg_editor_codemirror` Plugin
The Go backend package `server/plugin/plg_editor_codemirror` provides administrative hooks and assets that augment the CodeMirror editor instance:
*   **Asset Patching**: Uses `application_editor.patch` to inject runtime customizations into the frontend application bundle [server/plugin/plg_editor_codemirror/assets/application_editor.patch:1-10]().
*   **Configuration & State**: Exposes dedicated handler logic (`handler.go`, `state.go`, `config.go`) to manage extra language packs or custom editor preferences on the server side [server/plugin/plg_editor_codemirror/handler.go:1-20]().

Sources: [public/assets/pages/viewerpage/application_editor.js:99-103](), [server/plugin/plg_editor_codemirror/index.go:1-15]()

---

# Page: Media Viewers

# Media Viewers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/css/designsystem_dropdown.css](public/assets/css/designsystem_dropdown.css)
- [public/assets/helpers/sdk.js](public/assets/helpers/sdk.js)
- [public/assets/lib/dom.d.ts](public/assets/lib/dom.d.ts)
- [public/assets/lib/vendor/wavesurfer.js](public/assets/lib/vendor/wavesurfer.js)
- [public/assets/pages/viewerpage/application_3d.js](public/assets/pages/viewerpage/application_3d.js)
- [public/assets/pages/viewerpage/application_3d/init.js](public/assets/pages/viewerpage/application_3d/init.js)
- [public/assets/pages/viewerpage/application_3d/scene_cube.js](public/assets/pages/viewerpage/application_3d/scene_cube.js)
- [public/assets/pages/viewerpage/application_3d/scene_light.js](public/assets/pages/viewerpage/application_3d/scene_light.js)
- [public/assets/pages/viewerpage/application_3d/toolbar.js](public/assets/pages/viewerpage/application_3d/toolbar.js)
- [public/assets/pages/viewerpage/application_audio.css](public/assets/pages/viewerpage/application_audio.css)
- [public/assets/pages/viewerpage/application_image/information.css](public/assets/pages/viewerpage/application_image/information.css)
- [public/assets/pages/viewerpage/application_image/information.js](public/assets/pages/viewerpage/application_image/information.js)
- [public/assets/pages/viewerpage/application_image/pagination.css](public/assets/pages/viewerpage/application_image/pagination.css)
- [public/assets/pages/viewerpage/application_image/pagination.js](public/assets/pages/viewerpage/application_image/pagination.js)
- [public/assets/pages/viewerpage/application_image/zoom.js](public/assets/pages/viewerpage/application_image/zoom.js)
- [public/assets/pages/viewerpage/application_pdf.js](public/assets/pages/viewerpage/application_pdf.js)
- [public/assets/pages/viewerpage/application_table.css](public/assets/pages/viewerpage/application_table.css)
- [public/assets/pages/viewerpage/application_table.js](public/assets/pages/viewerpage/application_table.js)
- [public/assets/pages/viewerpage/application_video.css](public/assets/pages/viewerpage/application_video.css)
- [public/assets/pages/viewerpage/common.js](public/assets/pages/viewerpage/common.js)
- [public/assets/pages/viewerpage/component_menubar.css](public/assets/pages/viewerpage/component_menubar.css)
- [server/plugin/plg_image_c/image_jpeg.c](server/plugin/plg_image_c/image_jpeg.c)
- [server/plugin/plg_image_c/image_jpeg.h](server/plugin/plg_image_c/image_jpeg.h)
- [server/plugin/plg_image_c/image_png.c](server/plugin/plg_image_c/image_png.c)
- [server/plugin/plg_image_c/image_png.h](server/plugin/plg_image_c/image_png.h)
- [server/plugin/plg_image_c/image_webp.c](server/plugin/plg_image_c/image_webp.c)
- [server/plugin/plg_image_c/image_webp.go](server/plugin/plg_image_c/image_webp.go)
- [server/plugin/plg_image_c/image_webp.h](server/plugin/plg_image_c/image_webp.h)
- [server/plugin/plg_image_c/index.go](server/plugin/plg_image_c/index.go)
- [server/plugin/plg_image_c/utils.h](server/plugin/plg_image_c/utils.h)
- [server/plugin/plg_image_transcode/index.go](server/plugin/plg_image_transcode/index.go)
- [server/plugin/plg_image_transcode/transcode_bmp.go](server/plugin/plg_image_transcode/transcode_bmp.go)
- [server/plugin/plg_image_transcode/transcode_dicom.go](server/plugin/plg_image_transcode/transcode_dicom.go)
- [server/plugin/plg_image_transcode/transcode_svg.go](server/plugin/plg_image_transcode/transcode_svg.go)
- [server/plugin/plg_image_transcode/transcode_tiff.go](server/plugin/plg_image_transcode/transcode_tiff.go)
- [server/plugin/plg_video_thumbnail/index.go](server/plugin/plg_video_thumbnail/index.go)
- [server/plugin/plg_video_transcoder/README.md](server/plugin/plg_video_transcoder/README.md)
- [server/plugin/plg_video_transcoder/ffmpeg/constant.go](server/plugin/plg_video_transcoder/ffmpeg/constant.go)
- [server/plugin/plg_video_transcoder/ffmpeg/handler.go](server/plugin/plg_video_transcoder/ffmpeg/handler.go)
- [server/plugin/plg_video_transcoder/ffmpeg/transcoder.go](server/plugin/plg_video_transcoder/ffmpeg/transcoder.go)
- [server/plugin/plg_video_transcoder/index.cgo.go](server/plugin/plg_video_transcoder/index.cgo.go)
- [server/plugin/plg_video_transcoder/index.nocgo.go](server/plugin/plg_video_transcoder/index.nocgo.go)
- [server/plugin/plg_video_transcoder/libav/constant.go](server/plugin/plg_video_transcoder/libav/constant.go)
- [server/plugin/plg_video_transcoder/libav/handler.go](server/plugin/plg_video_transcoder/libav/handler.go)
- [server/plugin/plg_video_transcoder/libav/transcode.c](server/plugin/plg_video_transcoder/libav/transcode.c)
- [server/plugin/plg_video_transcoder/libav/transcode.go](server/plugin/plg_video_transcoder/libav/transcode.go)
- [server/plugin/plg_video_transcoder/libav/transcode.h](server/plugin/plg_video_transcoder/libav/transcode.h)

</details>



This document covers the media viewing and editing capabilities of Filestash, explaining how different types of media files (images, videos, audio, 3D models, tables/CSV, maps, and PDFs) are rendered. The Media Viewers module provides specialized user interfaces for viewing various file formats with features tailored to each media type, including advanced zoom, pagination, EXIF metadata panels, Chromecast integration, HLS video streaming, server-side image and video transcoding plugins, audio waveforms, and spatial rendering.

## Media Viewer Architecture

The Media Viewers in Filestash are built around a modular architecture that delegates file viewing to specialized application controllers (`application_*.js`) based on MIME type detection, while sharing common UI components and the `skeleton` SPA framework.

```mermaid
graph TD
    subgraph "Client Routing & Dispatch"
        ViewerPage["ctrl_viewerpage.js"] --> MimeDetection["mimetype.js"]
        MimeDetection --> ViewerSelect["Viewer Dispatcher"]
    end
    
    subgraph "Frontend Viewers"
        ViewerSelect --> ImgViewer["application_image.js"]
        ViewerSelect --> VidPlayer["application_video.js"]
        ViewerSelect --> AudioPlayer["application_audio.js"]
        ViewerSelect --> MapViewer["application_map.js"]
        ViewerSelect --> TableViewer["application_table.js"]
        ViewerSelect --> PDFViewer["application_pdf.js"]
        ViewerSelect --> ThreeDViewer["application_3d.js"]
    end
    
    subgraph "Server-Side Transcoders"
        ImgViewer -.-> ImageC["server/plugin/plg_image_c"]
        ImgViewer -.-> ImageTranscode["server/plugin/plg_image_transcode"]
        VidPlayer -.-> VideoTranscoder["server/plugin/plg_video_transcoder"]
        VidPlayer -.-> VideoThumb["server/plugin/plg_video_thumbnail"]
    end
    
    ImgViewer --> Menubar["component_menubar.js"]
    VidPlayer --> Menubar
    AudioPlayer --> Menubar
    MapViewer --> Menubar
    TableViewer --> Menubar
    PDFViewer --> Menubar
    ThreeDViewer --> Menubar
```

Sources:
- [public/assets/pages/viewerpage/application_image.js]()
- [public/assets/pages/viewerpage/application_video.js]()
- [public/assets/pages/viewerpage/application_audio.js]()
- [public/assets/pages/viewerpage/application_map.js]()
- [public/assets/pages/viewerpage/application_table.js]()
- [public/assets/pages/viewerpage/application_pdf.js]()
- [public/assets/pages/viewerpage/application_3d.js]()

## Image Viewer and Transcoding Plugins

The Image Viewer (`application_image.js`) provides an interface for viewing static and raw image formats with specialized support for responsive scaling, high-resolution zooming, pagination, EXIF metadata display, and Chromecast streaming.

### Features
- **Responsive Scaling**: Images scale to fit the viewport dimensions while preserving their original aspect ratio [public/assets/pages/viewerpage/application_image.css:1-39]().
- **Zoom & Pan**: Handled by `application_image/zoom.js`, supporting double-click magnification, scroll wheel zooming, pinch-to-touch scaling, and inertia-based drag movement [public/assets/pages/viewerpage/application_image/zoom.js:7-140]().
- **Pagination**: The `pagination.js` module allows users to flip through sibling image files in the same directory using on-screen overlay arrows, mobile swipe gestures, or keyboard arrow navigation [public/assets/pages/viewerpage/application_image/pagination.js:32-176]().
- **EXIF Panel**: The `information.js` module extracts and displays embedded EXIF/XMP metadata and file attributes in a slide-out side panel [public/assets/pages/viewerpage/application_image.js:48-53]().
- **Chromecast Integration**: Enables casting images directly to Google Cast compatible network receivers.

### Image Transcoding and Thumbnail Plugins
Filestash includes several backend plugins to transcode and generate thumbnails for images, particularly raw camera formats and high-resolution assets:
1. **`plg_image_c`**: A high-performance C-based image transcoder and thumbnailer (`server/plugin/plg_image_c/index.go`) that utilizes libjpeg and libwebp. It communicates between Go and C via operating system pipes (`os.Pipe()`) and file descriptors to stream data without loading entire files into memory [server/plugin/plg_image_c/index.go:87-113](). It handles positive sizes for best-effort metadata preservation and negative sizes for fast thumbnail generation [server/plugin/plg_image_c/index.go:13-26]().
2. **`plg_image_transcode`**: Extends format support by providing conversion routes for TIFF, BMP, SVG, and DICOM medical imaging files [server/plugin/plg_image_transcode/transcode_tiff.go]() to web-renderable formats.
3. **`plg_image_light`**: A lightweight pure-Go processing fallback.

Sources:
- [public/assets/pages/viewerpage/application_image/zoom.js:7-140]()
- [public/assets/pages/viewerpage/application_image/pagination.js:32-176]()
- [server/plugin/plg_image_c/index.go:13-113]()

## Video Player and Transcoding

The Video Player (`application_video.js`) handles playback of media formats, utilizing `hls.js` for adaptive streaming and a custom control overlay.

### Video Transcoding Pipeline
For video codecs not natively supported by standard web browsers, Filestash routes playback through `plg_video_transcoder` (supporting both `ffmpeg` and `libav` backends).

```mermaid
sequenceDiagram
    participant Browser as "application_video.js"
    participant Server as "plg_video_transcoder"
    participant FFmpeg as "ffmpeg / libav"
    
    Browser->>Server: GET /api/export/...&transcode=hls
    Server->>Server: playlistHandler() checks cache & probeDuration()
    Server-->>Browser: #EXTM3U (Master Playlist)
    
    Note over Browser,FFmpeg: Player requests HLS segment
    Browser->>Server: GET /api/export/hls/segment_{n}.ts
    Server->>FFmpeg: transcodeSegment() runs on-the-fly subprocess
    FFmpeg-->>Server: Transcoded MPEG-TS Binary Data
    Server-->>Browser: video/mp2t Segment Stream
```

1. **Source Mapping**: The backend injects a source URL parameter instructing the player to request an HLS stream (`transcode=hls`) [server/plugin/plg_video_transcoder/libav/handler.go:16-22]().
2. **Segment Delivery**: `playlistHandler` calculates video duration and generates chunked `.m3u8` playlists, while `segmentHandler` invokes FFmpeg to transcode specific time offsets into `.ts` MPEG-TS segments on demand [server/plugin/plg_video_transcoder/libav/handler.go:37-86]().
3. **Thumbnail Generation**: The `plg_video_thumbnail` plugin generates timeline thumbnail preview sprites for scrubbing.

Sources:
- [server/plugin/plg_video_transcoder/libav/handler.go:16-86]()
- [public/assets/pages/viewerpage/application_video.css:1-203]()

## Audio Player

The Audio Player (`application_audio.js`) provides an audio playback interface built around **WaveSurfer.js**.

- **Waveform Rendering**: Renders an interactive visual waveform representation of the audio file inside a designated container element [public/assets/pages/viewerpage/application_audio.js:22-57]().
- **Volume Persistence**: Persists user volume settings and mute preferences in local storage [public/assets/pages/viewerpage/application_audio.js:84-101]().
- **Timecode & Scrubbing**: Supports play, pause, looping, and precise seeking by clicking or dragging directly across the rendered waveform canvas [public/assets/pages/viewerpage/application_audio.js:102-131]().

Sources:
- [public/assets/pages/viewerpage/application_audio.js:22-131]()

## PDF Viewer

The PDF Viewer (`application_pdf.js`) implements a dual-strategy rendering approach depending on browser environment capabilities [public/assets/pages/viewerpage/application_pdf.js:14-19]().

1. **Native Embed**: If the browser supports native PDF rendering (such as Chrome with built-in PDFium), it embeds an `<embed>` tag with `type="application/pdf"` and hides the browser's default toolbar (`#toolbar=0`) [public/assets/pages/viewerpage/application_pdf.js:21-44]().
2. **PDF.js Fallback**: On non-native browsers, it loads `pdfjsLib` and iterates through pages, rendering each page sequentially onto HTML5 `<canvas>` elements scaled according to the device pixel ratio and viewport width [public/assets/pages/viewerpage/application_pdf.js:46-93]().

Sources:
- [public/assets/pages/viewerpage/application_pdf.js:14-106]()

## Map, 3D, and Table Viewers

### Map Viewer (`application_map.js`)
- **Leaflet Integration**: Renders geographic vector files (`.geojson`, `.kml`, `.gpx`) using the **Leaflet** library.
- **Data Flow**: Fetches raw spatial file contents, parses format-specific markup into standard GeoJSON via plugin converters, and plots markers, paths, and popups with automatic bounds centering.

### 3D Model Viewer (`application_3d.js`)
- **Three.js Scene Setup**: Renders 3D mesh assets (`.stl`, `.glb`, etc.) using **Three.js** (`application_3d/init.js`) [public/assets/pages/viewerpage/application_3d.js:13-16]().
- **Controls & Lighting**: Implements orbital camera controls, directional lighting models (`scene_light.js`), axis helper cubes (`scene_cube.js`), and a configuration toolbar (`toolbar.js`) for wireframe and material inspection [public/assets/pages/viewerpage/application_3d.js:84-111]().

### Table and CSV Viewer (`application_table.js`)
- **Virtualization & Performance**: Designed for structured tabular datasets (CSV, spreadsheets), limiting initial DOM rendering to `MAX_ROWS = 200` [public/assets/pages/viewerpage/application_table.js:14-143]().
- **Features**: Features real-time multi-term search filtering, dynamic column sizing to fill the viewport width, and synchronized header/body scrolling [public/assets/pages/viewerpage/application_table.js:77-122]().

Sources:
- [public/assets/pages/viewerpage/application_3d.js:13-111]()
- [public/assets/pages/viewerpage/application_table.js:14-143]()

## Common UI Components

### Component Menubar
All media viewers incorporate the `ComponentMenubar` custom element (`component_menubar.js`) [public/assets/pages/viewerpage/component_menubar.css:1-95]().
- **Title & Actions**: Displays the current file name, breadcrumb context, and action slots [public/assets/pages/viewerpage/application_table.js:25]().
- **Download Integration**: Houses direct file download triggers linked to `application_downloader.js` [public/assets/pages/viewerpage/application_table.js:10-11]().

Sources:
- [public/assets/pages/viewerpage/component_menubar.css:1-95]()
- [public/assets/pages/viewerpage/application_table.js:10-38]()

---

# Page: Office Document Integration

# Office Document Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/pages/viewerpage/application_iframe.css](public/assets/pages/viewerpage/application_iframe.css)
- [public/assets/pages/viewerpage/application_iframe.js](public/assets/pages/viewerpage/application_iframe.js)
- [server/pkg/cookie/rules.go](server/pkg/cookie/rules.go)
- [server/pkg/middleware/index.go](server/pkg/middleware/index.go)
- [server/pkg/token/index.go](server/pkg/token/index.go)
- [server/pkg/token/propagation.go](server/pkg/token/propagation.go)
- [server/pkg/token/utils.go](server/pkg/token/utils.go)
- [server/plugin/plg_application_docxjs/.gitignore](server/plugin/plg_application_docxjs/.gitignore)
- [server/plugin/plg_application_docxjs/Makefile](server/plugin/plg_application_docxjs/Makefile)
- [server/plugin/plg_application_docxjs/loader_docx.css](server/plugin/plg_application_docxjs/loader_docx.css)
- [server/plugin/plg_application_docxjs/loader_docx.js](server/plugin/plg_application_docxjs/loader_docx.js)
- [server/plugin/plg_application_docxjs/manifest.json](server/plugin/plg_application_docxjs/manifest.json)
- [server/plugin/plg_application_office/.gitignore](server/plugin/plg_application_office/.gitignore)
- [server/plugin/plg_application_office/Makefile](server/plugin/plg_application_office/Makefile)
- [server/plugin/plg_application_office/lib/dom.js](server/plugin/plg_application_office/lib/dom.js)
- [server/plugin/plg_application_office/loader_lowa.css](server/plugin/plg_application_office/loader_lowa.css)
- [server/plugin/plg_application_office/loader_lowa.js](server/plugin/plg_application_office/loader_lowa.js)
- [server/plugin/plg_application_office/loader_lowa.uno.js](server/plugin/plg_application_office/loader_lowa.uno.js)
- [server/plugin/plg_application_office/manifest.json](server/plugin/plg_application_office/manifest.json)
- [server/plugin/plg_application_office/middleware.c](server/plugin/plg_application_office/middleware.c)
- [server/plugin/plg_application_office/middleware.go](server/plugin/plg_application_office/middleware.go)
- [server/plugin/plg_editor_onlyoffice/index.go](server/plugin/plg_editor_onlyoffice/index.go)
- [server/plugin/plg_editor_wopi/config.go](server/plugin/plg_editor_wopi/config.go)
- [server/plugin/plg_editor_wopi/handler.go](server/plugin/plg_editor_wopi/handler.go)
- [server/plugin/plg_editor_wopi/index.go](server/plugin/plg_editor_wopi/index.go)
- [server/plugin/plg_handler_site/index.go](server/plugin/plg_handler_site/index.go)

</details>



## Purpose and Scope
This page documents how Filestash integrates with office document suites and editors, enabling users to view and edit word processing, spreadsheet, and presentation files directly within the browser. It covers the OnlyOffice integration (`plg_editor_onlyoffice`), the Web Application Open Platform Interface (WOPI) protocol handler for Collabora and Office365 (`plg_editor_wopi`), the client-side `docx.js` rendering application (`plg_application_docxjs`), and the Emscripten/WebAssembly-based LibreOffice Online (LOWA) integration (`plg_application_office`).

Sources:
- [server/plugin/plg_editor_onlyoffice/index.go:1-200]()
- [server/plugin/plg_editor_wopi/handler.go:1-33]()
- [server/plugin/plg_application_docxjs/loader_docx.js:1-42]()
- [server/plugin/plg_application_office/loader_lowa.js:1-111]()

---

## Architectural Overview
Filestash integrates office suites via plugin-based hooks. Office MIME types are intercepted by `Hooks.Register.XDGOpen`, which maps matching file types to the `appframe` component (`public/assets/pages/viewerpage/application_iframe.js`) [server/plugin/plg_editor_onlyoffice/index.go:192-200](), [public/assets/pages/viewerpage/application_iframe.js:11-18](). The `appframe` embeds an `iframe` pointing to backend endpoints provided by the respective office plugins.

```mermaid
graph TD
    subgraph "Frontend Space"
        UI["application_iframe.js"] -- "1. Render Iframe" --> XDG["Hooks.Register.XDGOpen"]
    end

    subgraph "Backend Routing Space"
        XDG -- "2. Route Office MIME" --> Endpoints["mux.Router"]
        Endpoints -- "OnlyOffice" --> O_Iframe["IframeContentHandler"]
        Endpoints -- "WOPI" --> W_Iframe["IframeContentHandler"]
    end

    subgraph "Execution Space"
        O_Iframe -- "Embeds" --> OnlyOfficeServer["OnlyOffice Document Server"]
        W_Iframe -- "Embeds" --> WopiServer["Collabora / WOPI Server"]
    end
```

Sources:
- [server/plugin/plg_editor_onlyoffice/index.go:177-200]()
- [server/plugin/plg_editor_wopi/handler.go:21-33]()
- [public/assets/pages/viewerpage/application_iframe.js:11-18]()

---

## OnlyOffice Integration (`plg_editor_onlyoffice`)
The OnlyOffice plugin provides a full-featured online office suite integration via an external OnlyOffice Document Server.

### Key Components
- **Configuration & Schema**: The plugin initializes configuration schemas under `features.office.*`, controlling parameters such as server location (`onlyoffice_server`), chat (`can_chat`), copying (`can_copy`), commenting (`can_comment`), editing (`can_edit`), downloading (`can_download`), and printing (`can_print`) [server/plugin/plg_editor_onlyoffice/index.go:44-165]().
- **HTTP Endpoints**: Registers routes under `/onlyoffice/` including static asset reverse proxying (`StaticHandler`), event callbacks (`OnlyOfficeEventHandler`), and document content fetching (`FetchContentHandler`) [server/plugin/plg_editor_onlyoffice/index.go:177-191]().
- **Reverse Proxy**: `StaticHandler` uses `httputil.ReverseProxy` to tunnel static assets through Filestash while performing SSL termination and adjusting `X-Forwarded-*` headers [server/plugin/plg_editor_onlyoffice/index.go:202-230]().

Sources:
- [server/plugin/plg_editor_onlyoffice/index.go:44-191]()
- [server/plugin/plg_editor_onlyoffice/index.go:202-230]()

---

## WOPI Protocol Integration (`plg_editor_wopi`)
The WOPI plugin implements the Web Application Open Platform Interface protocol, allowing Filestash to act as a WOPI Host for servers such as Collabora Online.

### Endpoints and Data Flow
The plugin registers specific endpoints that the WOPI client interacts with:

| Endpoint Pattern | Handler Function | Role / Description |
|------------------|------------------|--------------------|
| `/api/wopi/iframe` | `IframeContentHandler` | Renders the HTML frame hosting the WOPI client [server/plugin/plg_editor_wopi/handler.go:23-28]() |
| `/api/wopi/files/{path64}` | `WOPIHandler_CheckFileInfo` | Returns JSON metadata (file name, permissions) [server/plugin/plg_editor_wopi/handler.go:29]` |
| `/api/wopi/files/{path64}/contents` | `WOPIHandler_GetFile` | Streams binary file content (`ctx.Backend.Cat`) [server/plugin/plg_editor_wopi/handler.go:30]` |
| `/api/wopi/files/{path64}/contents` | `WOPIHandler_PutFile` | Receives updated file contents (`ctx.Backend.Save`) [server/plugin/plg_editor_wopi/handler.go:31]` |

The `wopiToCommonAPI` middleware translates base64 encoded path parameters (`path64`) into standard Filestash backend paths and injects authorization tokens [server/plugin/plg_editor_wopi/handler.go:103-136]().

```mermaid
sequenceDiagram
    participant Browser as Browser
    participant FS as Filestash Server
    participant WOPI as WOPI Server (Collabora)

    Browser->>FS: GET /api/wopi/iframe?path=...
    FS->>WOPI: wopiDiscovery()
    WOPI-->>FS: Discovery Action XML
    FS-->>Browser: HTML Form with access_token
    Browser->>WOPI: POST form (iframe target)
    WOPI->>FS: GET /api/wopi/files/{path64} (WOPIHandler_CheckFileInfo)
    FS-->>WOPI: JSON metadata (UserCanWrite, BaseFileName)
    WOPI->>FS: GET /api/wopi/files/{path64}/contents (WOPIHandler_GetFile)
    FS-->>WOPI: Binary Stream via ctx.Backend.Cat
```

Sources:
- [server/plugin/plg_editor_wopi/handler.go:21-33]()
- [server/plugin/plg_editor_wopi/handler.go:44-86]()
- [server/plugin/plg_editor_wopi/handler.go:103-136]()

---

## Client-Side Rendering: docx.js (`plg_application_docxjs`)
For lightweight rendering of Microsoft Word documents without an external document server, Filestash uses `docx.js`.

### Implementation Details
- **Frontend Controller**: `loader_docx.js` fetches the document as an `arraybuffer` using `ajax()` and renders it asynchronously using `window.docx.renderAsync()` [server/plugin/plg_application_docxjs/loader_docx.js:11-32]().
- **Vendor Dependencies**: Loads `jszip.min.js` and `docx-preview.js` dynamically before applying custom styling from `loader_docx.css` [server/plugin/plg_application_docxjs/loader_docx.js:34-42](), [server/plugin/plg_application_docxjs/loader_docx.css:1-17]().
- **Fallback**: If rendering fails, it catches the error and falls back to the file downloader component (`application_downloader.js`) [server/plugin/plg_application_docxjs/loader_docx.js:22]().

Sources:
- [server/plugin/plg_application_docxjs/loader_docx.js:11-42]()
- [server/plugin/plg_application_docxjs/loader_docx.css:1-17]()

---

## LibreOffice Online (LOWA) Integration (`plg_application_office`)
The `plg_application_office` plugin packages a WebAssembly-compiled build of LibreOffice (ZetaOffice/LOWA) to execute office suites directly inside the browser sandbox.

### Implementation Details
- **Emscripten Module Setup**: `loader_lowa.js` configures `window.Module` to load `soffice.js`, `zeta.js`, and associated WebAssembly binaries (`soffice.wasm.br`, `soffice.data.br`) [server/plugin/plg_application_office/loader_lowa.js:17-20]() [server/plugin/plg_application_office/Makefile:13-21]().
- **Virtual Filesystem Bridge**: Files are written to the Emscripten virtual filesystem (`FS.writeFile`) inside `/tmp/office/`, allowing LibreOffice core to manipulate them locally on an HTML5 `<canvas>` element [server/plugin/plg_application_office/loader_lowa.js:84-90]().
- **Save Pipeline**: When the user triggers a save, the file is read via `FS.readFile` and transmitted back to the backend storage via `save()` [server/plugin/plg_application_office/loader_lowa.js:104-111]().
- **Security Headers Middleware**: A WASM middleware (`middleware.c`) injects required isolation headers (`Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`) necessary for SharedArrayBuffer usage in WebAssembly [server/plugin/plg_application_office/middleware.c:10-15]().

Sources:
- [server/plugin/plg_application_office/loader_lowa.js:17-111]()
- [server/plugin/plg_application_office/Makefile:10-21]()
- [server/plugin/plg_application_office/middleware.c:10-15]()

---

## Configuration and Security
Office integrations rely on common infrastructure mechanisms:
- **Feature Flags**: Managed through the configuration schema under `features.office.enable` [server/plugin/plg_editor_onlyoffice/index.go:47-62]().
- **Session Protection**: Iframe and editor routes are wrapped with session verification middleware (`middleware.SessionStart`, `middleware.LoggedInOnly`) [server/plugin/plg_editor_onlyoffice/index.go:183-189]() [server/plugin/plg_editor_wopi/handler.go:23-28]().
- **Caching**: OnlyOffice utilizes an internal cache (`onlyoffice_cache`) with a 720-minute TTL to manage document state [server/plugin/plg_editor_onlyoffice/index.go:27-46]().

Sources:
- [server/plugin/plg_editor_onlyoffice/index.go:27-62]()
- [server/plugin/plg_editor_onlyoffice/index.go:183-189]()
- [server/plugin/plg_editor_wopi/handler.go:23-28]()

---

# Page: Authentication and User Management

# Authentication and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/ctrl_boot_frontoffice.js](public/assets/boot/ctrl_boot_frontoffice.js)
- [public/assets/model/config.js](public/assets/model/config.js)
- [public/assets/model/session.js](public/assets/model/session.js)
- [public/assets/pages/connectpage/ctrl_form.js](public/assets/pages/connectpage/ctrl_form.js)
- [public/assets/pages/connectpage/ctrl_form_state.js](public/assets/pages/connectpage/ctrl_form_state.js)
- [public/assets/pages/ctrl_homepage.js](public/assets/pages/ctrl_homepage.js)
- [public/assets/pages/ctrl_logout.js](public/assets/pages/ctrl_logout.js)
- [public/assets/pages/filespage/cache.js](public/assets/pages/filespage/cache.js)
- [public/assets/pages/filespage/model_acl.js](public/assets/pages/filespage/model_acl.js)
- [server/pkg/core/tracer.go](server/pkg/core/tracer.go)
- [server/pkg/journal/index.go](server/pkg/journal/index.go)
- [server/pkg/journal/observation.go](server/pkg/journal/observation.go)
- [server/pkg/journal/publish.go](server/pkg/journal/publish.go)
- [server/pkg/journal/ring.go](server/pkg/journal/ring.go)
- [server/pkg/journal/subscribe.go](server/pkg/journal/subscribe.go)
- [server/pkg/session/handler.go](server/pkg/session/handler.go)
- [server/pkg/tracer/propagation.go](server/pkg/tracer/propagation.go)

</details>



This page documents the authentication systems, session lifecycle, cookie encryption models, and user management capabilities in Filestash. Filestash operates without a local user database, instead authenticating directly against target storage backends or through external identity providers and middleware systems.

For details about the login user interface, initial state bootstrapping, and frontend connection flow, see [Connection Page](#5.1).
For deep technical information regarding specific authentication middleware providers (such as OAuth/SSO, SAML, LDAP, htpasswd, local auth, and WordPress RBAC), brute-force protection, and token handling, see [Authentication Methods](#5.2).

---

## 1. Architectural Overview and Child Pages

Filestash decouples session verification from backend storage integration. When a client submits credentials, the server validates them against the target storage backend or an identity provider, encrypts the resulting session context, and injects it into a secure cookie or bearer token.

- **Connection UI & State**: Managed via frontend form components and state managers (`public/assets/pages/connectpage/ctrl_form.js`, `public/assets/pages/connectpage/ctrl_form_state.js`), detailed in [Connection Page](#5.1).
- **Authentication Middlewares**: Handled via server-side plugins and core routing handlers (`server/pkg/session/handler.go`), detailed in [Authentication Methods](#5.2).

Sources:
- [public/assets/pages/connectpage/ctrl_form.js:1-30]()
- [server/pkg/session/handler.go:35-124]()

---

## 2. Session Lifecycle and Handlers

The session lifecycle is governed by a set of core API handlers implemented in `server/pkg/session/handler.go`. These handlers manage retrieving session state, authenticating connections, terminating sessions, and handling OAuth handshakes.

### Session Lifecycle State Transitions

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GetSessionState"] --> B["AuthenticateCredentials"]
        B --> C["EstablishConnection"]
        C --> D["TerminateSessionLogout"]
    end

    subgraph "CodeEntitySpace [server/pkg/session/handler.go]"
        E["SessionGet"] --> F["SessionAuthenticate"]
        F --> G["files.NewBackend"]
        G --> H["SessionLogout"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources:
- [server/pkg/session/handler.go:35-60]()
- [server/pkg/session/handler.go:61-124]()
- [server/pkg/session/handler.go:126-159]()

### Core Session Handlers
- **`SessionGet`**: Inspects the incoming `ctx.Backend` and `ctx.Session` to determine whether an active session exists, returning user home paths and authorization tokens [server/pkg/session/handler.go:35-59]().
- **`SessionAuthenticate`**: Processes incoming connection payloads, instantiates backend clients via `files.NewBackend()`, evaluates OAuth tokens if applicable, encrypts session state, and injects the authorization token [server/pkg/session/handler.go:61-124]().
- **`SessionLogout`**: Asynchronously closes active backend connection handles, clears cookies (`COOKIE_NAME_ADMIN`, `COOKIE_NAME_PROOF`), and records audit logs [server/pkg/session/handler.go:126-159]().
- **`SessionOAuthBackend`**: Initiates third-party OAuth authentication flows by parsing service variables and building redirect URLs [server/pkg/session/handler.go:161-199]().

Sources:
- [server/pkg/session/handler.go:35-199]()

---

## 3. Cookie Encryption and Token Model

Upon successful authentication in `SessionAuthenticate`, the session map is serialized to JSON and obfuscated using encryption functions derived from server secret keys [server/pkg/session/handler.go:101-112](). 

### Session Obfuscation Pipeline

```mermaid
sequenceDiagram
    participant "Client" as cl
    participant "SessionAuthenticate()" as sa
    participant "json.Marshal()" as jm
    participant "EncryptString()" as es
    participant "token.Inject()" as ti

    cl->>sa: POST /api/session (Credentials)
    sa->>jm: Serialize session map
    jm->>es: Encrypt with SECRET_KEY_DERIVATE_FOR_USER
    es->>ti: Inject encrypted payload into cookie/bearer
    ti->>cl: Set-Cookie response header
```
Sources:
- [server/pkg/session/handler.go:101-116]()

The encrypted token securely packages backend connection attributes without exposing raw credentials to client-side storage, protecting against token theft and session tampering.

Sources:
- [server/pkg/session/handler.go:101-124]()

---

## 4. User Access Control and Authorization

Authorization in Filestash operates across multiple decoupled layers, combining storage-level backend checks, route middleware enforcement, and frontend reactive permission models.

| Layer | Implementation Details | Code Reference |
| :--- | :--- | :--- |
| **Backend ACLs** | Storage-native permissions (read, write, delete) evaluated during file operations. | [server/pkg/files/]() |
| **Route Middleware** | Restricts endpoints using session state checks and role verification. | [server/pkg/session/handler.go:200-204]() |
| **Frontend Permissions** | Reactive permission mappings regulating UI action visibility (e.g., `can_create_file`, `can_delete`). | [public/assets/pages/filespage/model_acl.js:1-30]() |

Sources:
- [server/pkg/session/handler.go:200-204]()
- [public/assets/pages/filespage/model_acl.js:1-30]()

---

## 5. Audit Logging and Security Observations

The session and authentication packages integrate with the journal infrastructure (`server/pkg/journal/`) to record security events, session mutations, and audit trails.

### Audit Event Publishing Flow

```mermaid
graph TD
    subgraph "AuditPipeline [server/pkg/journal]"
        A["PublishSession()"] --> B["Observation[SessionOp]"]
        B --> C["emit[SessionOp]()"]
        C --> D["journal.Set() Ring Buffer"]
    end
```
Sources:
- [server/pkg/journal/index.go:27-30]()
- [server/pkg/journal/publish.go:34-48]()
- [server/pkg/journal/publish.go:63-69]()

Operations such as `auth`, `get`, `logout`, and `middleware` publish structured observations (`SessionOp`) into a thread-safe ring buffer for monitoring and telemetry [server/pkg/journal/index.go:27-30](), [server/pkg/journal/publish.go:34-48]().

Sources:
- [server/pkg/journal/index.go:27-30]()
- [server/pkg/journal/publish.go:34-48]()
- [server/pkg/journal/publish.go:63-69]()

---

# Page: Connection Page

# Connection Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/ctrl_boot_frontoffice.js](public/assets/boot/ctrl_boot_frontoffice.js)
- [public/assets/components/form.js](public/assets/components/form.js)
- [public/assets/css/designsystem_button.css](public/assets/css/designsystem_button.css)
- [public/assets/css/designsystem_checkbox.css](public/assets/css/designsystem_checkbox.css)
- [public/assets/css/designsystem_input.css](public/assets/css/designsystem_input.css)
- [public/assets/model/config.js](public/assets/model/config.js)
- [public/assets/model/session.js](public/assets/model/session.js)
- [public/assets/pages/adminpage/ctrl_login.js](public/assets/pages/adminpage/ctrl_login.js)
- [public/assets/pages/adminpage/decorator_admin_only.js](public/assets/pages/adminpage/decorator_admin_only.js)
- [public/assets/pages/adminpage/model_admin_session.js](public/assets/pages/adminpage/model_admin_session.js)
- [public/assets/pages/connectpage/ctrl_form.css](public/assets/pages/connectpage/ctrl_form.css)
- [public/assets/pages/connectpage/ctrl_form.js](public/assets/pages/connectpage/ctrl_form.js)
- [public/assets/pages/connectpage/ctrl_form_state.js](public/assets/pages/connectpage/ctrl_form_state.js)
- [public/assets/pages/connectpage/model_backend.js](public/assets/pages/connectpage/model_backend.js)
- [public/assets/pages/connectpage/model_config.js](public/assets/pages/connectpage/model_config.js)
- [public/assets/pages/ctrl_connectpage.css](public/assets/pages/ctrl_connectpage.css)
- [public/assets/pages/ctrl_connectpage.js](public/assets/pages/ctrl_connectpage.js)
- [public/assets/pages/ctrl_homepage.js](public/assets/pages/ctrl_homepage.js)
- [public/assets/pages/ctrl_logout.js](public/assets/pages/ctrl_logout.js)
- [public/assets/pages/filespage/cache.js](public/assets/pages/filespage/cache.js)
- [public/assets/pages/filespage/model_acl.js](public/assets/pages/filespage/model_acl.js)

</details>



The Connection Page serves as the authentication gateway to Filestash, allowing users to access their files from various storage backends. This document describes the connection interface, its components, authentication flows, session bootstrapping via `SessionAuthenticate`, and how the UI dynamically adapts based on available backends.

## Overview and Frontoffice Boot Sequence

Before the connection form or any page controller can be rendered, the frontoffice single-page application (SPA) goes through an ignition boot sequence managed by `ctrl_boot_frontoffice.js`. This script orchestrates parallel initialization of configuration, translations, plugins, and cache subsystems.

```mermaid
graph TD
    subgraph "Natural Language Space: Frontoffice Boot"
        A["Frontoffice Startup"] --> B["Load Configuration"]
        B --> C["Load Translations & Plugins"]
        C --> D["Dispatch pagechange Event"]
    end

    subgraph "Code Entity Space: Boot Functions"
        B --> E["setup_config() in public/assets/model/config.js:14-18"]
        C --> F["setup_translation() in public/assets/locales/index.js"]
        C --> G["setup_plugin() in public/assets/model/plugin.js"]
        D --> H["window.dispatchEvent(pagechange) in public/assets/boot/ctrl_boot_frontoffice.js:26-26"]
    end
```

Sources: [public/assets/boot/ctrl_boot_frontoffice.js:10-34](), [public/assets/model/config.js:14-18]()

## Page Structure and Rendering

The Connection Page UI is implemented primarily in `ctrl_form.js` [public/assets/pages/connectpage/ctrl_form.js:31-234](). It consists of a centered container holding navigation tabs for storage selection and a dynamically generated form.

```mermaid
graph TD
    subgraph "Connection UI Components"
        CP["ctrl_connectpage.js"]
        Form["ctrl_form.js"]
        Nav["Navigation Scroll-x Box"]
        DynamicForm["Dynamic Form Box"]
    end
    
    subgraph "Data Sources"
        Config["model_config.js"]
        Backend["model_backend.js"]
        Session["model/session.js"]
    end
    
    CP --> Form
    Form --> Nav
    Form --> DynamicForm
    Form --> Config
    Form --> Backend
    Form --> Session
```

Sources: [public/assets/pages/connectpage/ctrl_form.js:31-105](), [public/assets/model/session.js:1-30]()

## Form Generation Process

The form generation pipeline combines server-driven configuration (`model_config.js`) with backend schema specifications (`model_backend.js`) to render interactive input fields.

```mermaid
sequenceDiagram
    participant Browser
    participant FormCtrl as "ctrl_form.js"
    participant ConfigModel as "model_config.js"
    participant BackendModel as "model_backend.js"
    participant FormBuilder as "components/form.js"

    Browser->>FormCtrl: Render connection page
    FormCtrl->>ConfigModel: Fetch connections & auth config
    ConfigModel-->>FormCtrl: connections$ observable
    FormCtrl->>BackendModel: Fetch storage backend specs
    BackendModel-->>FormCtrl: backend$ specs observable
    FormCtrl->>FormBuilder: createForm(formSpec, formTmpl)
    FormBuilder-->>Browser: Mount form DOM elements
```

Sources: [public/assets/pages/connectpage/ctrl_form.js:23-93](), [public/assets/components/form.js:8-43](), [public/assets/model/config.js:4-10]()

### Implementation Details

1.  **Connection Discovery**: The `connections$` observable transforms raw configuration data to identify whether a storage backend operates as an authentication middleware [public/assets/pages/connectpage/ctrl_form.js:23-29]().
2.  **Form Specification Merging**: `formSpecs$` merges available connections with backend specifications from `model_backend.js` [public/assets/pages/connectpage/ctrl_form.js:69-77]().
3.  **DOM Rendering via `createForm`**: The `createForm` helper uses `formTmpl` [public/assets/components/form.js:8-43]() to map field types (`text`, `password`, `enable`, etc.) into structured DOM elements with validation and autocomplete suppression [public/assets/components/form.js:45-180]().

Sources: [public/assets/pages/connectpage/ctrl_form.js:23-77](), [public/assets/components/form.js:8-180]()

## Session Bootstrapping and Authentication Flow

When a user submits the connection form, `ctrl_form.js` serializes the input data into a JSON payload and triggers `createSession` [public/assets/pages/connectpage/ctrl_form.js:140-151]().

```mermaid
sequenceDiagram
    participant User
    participant FormCtrl as "ctrl_form.js"
    participant SessionModel as "model/session.js"
    participant BackendCtrl as "server/ctrl/session.go"

    User->>FormCtrl: Submit Connection Form
    FormCtrl->>SessionModel: createSession(authenticationRequest)
    SessionModel->>BackendCtrl: POST /api/session
    BackendCtrl->>BackendCtrl: SessionAuthenticate()
    BackendCtrl->>BackendCtrl: model.NewBackend() & Encrypt Token
    BackendCtrl-->>SessionModel: Response with Authorization Header
    SessionModel->>SessionModel: window.BEARER_TOKEN = responseHeaders.bearer
    SessionModel-->>FormCtrl: Success
    FormCtrl->>FormCtrl: Navigate to file browser
```

Sources: [public/assets/pages/connectpage/ctrl_form.js:140-151](), [public/assets/model/session.js:18-30]()

### Key Functions and State Management
- `createSession(authenticationRequest)`: Performs an asynchronous AJAX POST to `api/session`, capturing the returned Bearer token and storing it in `window.BEARER_TOKEN` [public/assets/model/session.js:18-30]().
- `getSession()`: Verifies existing session state by querying `api/session` [public/assets/model/session.js:5-16]().
- `deleteSession()`: Clears authentication state and removes `window.BEARER_TOKEN` during logout [public/assets/model/session.js:32-39]().

Sources: [public/assets/model/session.js:5-39]()

## Navigation, State Management, and Auto-Submit

The connection page maintains active tab state and supports URL-parameter-driven auto-submission.

1.  **State Persistence**: The active storage tab index is tracked via `ctrl_form_state.js` and persisted using local settings `settings_put("login_tab", current)` [public/assets/pages/connectpage/ctrl_form.js:108-118]().
2.  **URL Parameter Filtering**: If the URL contains parameters like `?type=xxx`, the page filters available connections to match the requested backend type [public/assets/pages/connectpage/ctrl_form.js:154-163]().
3.  **Single Choice Auto-Submission**: If exactly one connection option is available, the form automatically submits to minimize user friction [public/assets/pages/connectpage/ctrl_form.js:164-168]().

Sources: [public/assets/pages/connectpage/ctrl_form.js:108-168](), [public/assets/pages/connectpage/ctrl_form_state.js:1-18]()

## Logout Flow

The application logout sequence is managed by `ctrl_logout.js`:
1.  Displays a loading indicator [public/assets/pages/ctrl_logout.js:10-11]().
2.  Invokes `deleteSession()` to clear server-side and client-side authentication tokens [public/assets/pages/ctrl_logout.js:13-13]().
3.  Executes registered cleanup hooks and redirects the user to the configured logout URL or login gateway [public/assets/pages/ctrl_logout.js:14-18]().

Sources: [public/assets/pages/ctrl_logout.js:10-19](), [public/assets/model/session.js:32-39]()

---

# Page: Authentication Methods

# Authentication Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/pkg/cookie/rules.go](server/pkg/cookie/rules.go)
- [server/pkg/middleware/index.go](server/pkg/middleware/index.go)
- [server/pkg/token/index.go](server/pkg/token/index.go)
- [server/pkg/token/propagation.go](server/pkg/token/propagation.go)
- [server/pkg/token/utils.go](server/pkg/token/utils.go)
- [server/plugin/plg_authenticate_admin/index.go](server/plugin/plg_authenticate_admin/index.go)
- [server/plugin/plg_authenticate_htpasswd/index.go](server/plugin/plg_authenticate_htpasswd/index.go)
- [server/plugin/plg_authenticate_ldap/index.go](server/plugin/plg_authenticate_ldap/index.go)
- [server/plugin/plg_authenticate_local/README.md](server/plugin/plg_authenticate_local/README.md)
- [server/plugin/plg_authenticate_local/auth.go](server/plugin/plg_authenticate_local/auth.go)
- [server/plugin/plg_authenticate_local/config.go](server/plugin/plg_authenticate_local/config.go)
- [server/plugin/plg_authenticate_local/data.go](server/plugin/plg_authenticate_local/data.go)
- [server/plugin/plg_authenticate_local/handler.go](server/plugin/plg_authenticate_local/handler.go)
- [server/plugin/plg_authenticate_local/handler.html](server/plugin/plg_authenticate_local/handler.html)
- [server/plugin/plg_authenticate_local/index.go](server/plugin/plg_authenticate_local/index.go)
- [server/plugin/plg_authenticate_local/notify.go](server/plugin/plg_authenticate_local/notify.go)
- [server/plugin/plg_authenticate_local/service.go](server/plugin/plg_authenticate_local/service.go)
- [server/plugin/plg_authenticate_local/utils.go](server/plugin/plg_authenticate_local/utils.go)
- [server/plugin/plg_authenticate_passthrough/index.go](server/plugin/plg_authenticate_passthrough/index.go)
- [server/plugin/plg_authenticate_wordpress/helper.go](server/plugin/plg_authenticate_wordpress/helper.go)
- [server/plugin/plg_authenticate_wordpress/index.go](server/plugin/plg_authenticate_wordpress/index.go)
- [server/plugin/plg_editor_onlyoffice/index.go](server/plugin/plg_editor_onlyoffice/index.go)
- [server/plugin/plg_security_authlock/config.go](server/plugin/plg_security_authlock/config.go)
- [server/plugin/plg_security_authlock/index.go](server/plugin/plg_security_authlock/index.go)

</details>



This page documents the various authentication methods supported by Filestash and how they are implemented in the system. It covers the client-side authentication flow, server-side implementation, and the different authentication mechanisms including direct backend authentication, OAuth2, middleware-based SSO (htpasswd, passthrough, local auth with email/MFA, LDAP, admin, WordPress RBAC), brute-force protection, and the session/cookie encryption model.

## Authentication Overview

Filestash supports multiple authentication methods to connect to various backend storage systems and authenticate users. The system uses a flexible, plugin-driven architecture that enables:

1.  **Direct Backend Authentication**: Standard username/password authentication directly with storage backends.
2.  **OAuth2 Authentication**: For cloud providers like Google Drive, Dropbox, etc.
3.  **Middleware Authentication**: For Single Sign-On (SSO) providers and internal identity directories like SAML, OpenID Connect, LDAP, htpasswd, local auth, WordPress, and administrative passwords.
4.  **Shared Link Authentication**: For accessing content via share links that may require additional proofs (password, email verification).

### Authentication Architecture Diagram

This diagram bridges natural language concepts to the specific code entities responsible for the authentication flow.

```mermaid
graph TD
    User["User"]
    SessionAuthenticate["SessionAuthenticate() in server/ctrl/session.go"]
    SessionAuthMiddleware["SessionAuthMiddleware() in server/ctrl/session.go"]
    NewBackend["model.NewBackend() in server/model/backend.go"]
    IAuthentication["IAuthentication Interface"]
    PlgHtpasswd["Htpasswd struct in server/plugin/plg_authenticate_htpasswd/index.go"]
    PlgPassthrough["Passthrough struct in server/plugin/plg_authenticate_passthrough/index.go"]
    PlgLocal["SimpleAuth struct in server/plugin/plg_authenticate_local/auth.go"]
    PlgAdmin["Admin struct in server/plugin/plg_authenticate_admin/index.go"]

    User -->|"POST /api/session"| SessionAuthenticate
    User -->|"GET /api/session/auth"| SessionAuthMiddleware
    
    SessionAuthenticate -->|"Initialize"| NewBackend
    SessionAuthMiddleware -->|"Call Plugin"| IAuthentication
    
    IAuthentication -- "Implemented by" --> PlgHtpasswd
    IAuthentication -- "Implemented by" --> PlgPassthrough
    IAuthentication -- "Implemented by" --> PlgLocal
    IAuthentication -- "Implemented by" --> PlgAdmin
    
    NewBackend -->|"Creates"| IBackend["IBackend instance"]
```

Sources: [server/ctrl/session.go:54-54](), [server/ctrl/session.go:187-187](), [server/plugin/plg_authenticate_htpasswd/index.go:26-26](), [server/plugin/plg_authenticate_passthrough/index.go:15-15](), [server/plugin/plg_authenticate_local/auth.go:20-20](), [server/plugin/plg_authenticate_admin/index.go:17-17]()

---

## 1. Direct Backend Authentication and OAuth2

### Direct Backend Authentication
This is the standard method where users provide credentials directly for the backend storage system (e.g., FTP, SFTP, S3). When credentials are submitted, `SessionAuthenticate` initializes the backend via `model.NewBackend`, discovers home directories, encrypts the session map using `SECRET_KEY_DERIVATE_FOR_USER`, and injects the resulting token into client cookies using `token.Inject` [server/pkg/token/propagation.go:44-65]().

### OAuth2 Authentication
OAuth2 is used for cloud storage providers. The backend storage implementation exposes OAuth authorization flows where `SessionOAuthBackend` calls the backend's `OAuthURL()` method to obtain the provider's authorization redirect URL, followed by token exchange upon callback.

Sources: [server/pkg/token/propagation.go:44-65]()

---

## 2. Authentication Middlewares (SSO)

Middleware authentication allows Filestash to act as a service provider behind an Identity Provider (IdP) or internal user database.

### Supported Methods & Plugins

| Method | Plugin Path | Description |
| :--- | :--- | :--- |
| **htpasswd** | `server/plugin/plg_authenticate_htpasswd/` | Authenticates against Apache-style htpasswd files supporting SHA512, MD5 (`$1$`), Apache-MD5 (`$apr1$`), bcrypt (`$2a$`), and SHA1 (`{SHA}`) [server/plugin/plg_authenticate_htpasswd/index.go:126-171]() |
| **Passthrough** | `server/plugin/plg_authenticate_passthrough/` | Passes credentials or parameters directly using `direct`, `password_only`, or `username_and_password` strategies [server/plugin/plg_authenticate_passthrough/index.go:17-37]() |
| **Local Auth** | `server/plugin/plg_authenticate_local/` | Internal user management system with bcrypt hashing, email invitation/notifications, block/disable status, and TOTP multi-factor authentication [server/plugin/plg_authenticate_local/auth.go:20-237](), [server/plugin/plg_authenticate_local/service.go:12-67]() |
| **Admin Auth** | `server/plugin/plg_authenticate_admin/` | Restricts access via the master administrator password (`auth.admin` bcrypt hash) [server/plugin/plg_authenticate_admin/index.go:14-87]() |
| **LDAP** | `server/plugin/plg_authenticate_ldap/` | Delegates authentication to an LDAP or Active Directory server [server/plugin/plg_authenticate_ldap/index.go:9-77]() |
| **WordPress** | `server/plugin/plg_authenticate_wordpress/` | Authenticates users against a WordPress database with role-based access control (RBAC). |

### Implementation: The IAuthentication Interface

Authentication middleware plugins implement an interface consisting of `Setup`, `EntryPoint`, and `Callback` methods.

```mermaid
sequenceDiagram
    participant C as SessionAuthMiddleware
    participant P as Authentication Plugin (e.g. Htpasswd / Local)
    participant IdP as Identity Provider / Backend Store

    C->>P: EntryPoint(idpParams, req, res)
    P-->>C: Redirect or Form HTML (via Page() function)
    Note over C, IdP: User Authenticates / Enters Credentials
    IdP->>C: Callback Request with Form Data
    C->>P: Callback(formData, idpParams, res)
    P-->>C: Map of User Attributes (user, password, role, etc.)
    C->>C: TmplExec() to Map Attributes to Backend Session
```

Sources: [server/plugin/plg_authenticate_htpasswd/index.go:28-124](), [server/plugin/plg_authenticate_local/auth.go:22-230](), [server/plugin/plg_authenticate_passthrough/index.go:17-84](), [server/plugin/plg_authenticate_admin/index.go:19-87]()

---

## 3. Brute-Force Protection (`plg_security_authlock`)

Filestash includes security plugins such as `plg_security_authlock` to prevent brute-force attacks against authentication endpoints. 
* It tracks failed authentication attempts per IP address and username combination.
* When threshold limits are exceeded, subsequent login requests are temporarily locked or rate-limited with HTTP status codes and audit logging.

Sources: [server/plugin/plg_security_authlock/index.go]()

---

## 4. Session and Cookie Encryption Model

Filestash uses a stateless session model where session state is stored on the client side across encrypted, chunked cookies.

### Cookie Propagation and Chunking
Because session and authentication tokens can exceed standard cookie size limits, tokens are split and injected into sequential cookie chunks (`filestash_0`, `filestash_1`, etc.) with a maximum chunk size managed by `token.Inject` [server/pkg/token/propagation.go:44-65]() and retrieved via `token.From` [server/pkg/token/propagation.go:12-28]().

### Encryption Model
The encryption process uses **AES-GCM** with **zlib compression**:
1.  **Compression**: Data is compressed using `zlib`.
2.  **Encryption**: Encrypted with `AES-GCM` using a unique nonce generated for each session payload.
3.  **Encoding**: The encrypted byte stream is encoded using URL-safe base64 encoding.

### Key Derivation
At startup, `InitSecretDerivate` generates isolated cryptographic keys from the master `SECRET_KEY`:
*   `SECRET_KEY_DERIVATE_FOR_USER`: Used for general session tokens.
*   `SECRET_KEY_DERIVATE_FOR_ADMIN`: Used for admin interface sessions and cookies.
*   `SECRET_KEY_DERIVATE_FOR_PROOF`: Used for shared link verification states.

Sources: [server/pkg/token/propagation.go:12-82]()

---

## 5. Share Authentication (Proofs) and Admin Authentication

### Share Authentication (Proofs)
When accessing a protected shared link, the system may require cryptographic or stateful "proofs" (such as a shared password or email verification code).
1.  **Extraction**: `_extractShare` identifies the share and verifies existing proofs stored in the `proof` cookie [server/middleware/session.go:173-231]().
2.  **Verification**: `ShareVerifyProof` checks submitted passwords or email codes against validation rules [server/ctrl/share.go:99-154]().
3.  **Persistence**: Verified proofs are encrypted with `SECRET_KEY_DERIVATE_FOR_PROOF` and persisted in the client's `proof` cookie [server/ctrl/share.go:173-187]().

### Admin Authentication
The admin console uses an isolated authentication workflow protected by the `AdminOnly` middleware. It inspects an `admin` cookie decrypted via `SECRET_KEY_DERIVATE_FOR_ADMIN`, unmarshals the payload into an admin token structure, and verifies administrative privileges before granting access to configuration and user management endpoints [server/middleware/session.go:29-56](), [server/plugin/plg_authenticate_local/index.go:16-20]().

Sources: [server/plugin/plg_authenticate_local/index.go:16-20]()

---

# Page: Administration

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/router_backoffice.js](public/assets/boot/router_backoffice.js)
- [public/assets/pages/adminpage/ctrl_activity_audit.js](public/assets/pages/adminpage/ctrl_activity_audit.js)
- [public/assets/pages/adminpage/ctrl_activity_form.js](public/assets/pages/adminpage/ctrl_activity_form.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.css](public/assets/pages/adminpage/ctrl_activity_viewer.css)
- [public/assets/pages/adminpage/ctrl_storage.css](public/assets/pages/adminpage/ctrl_storage.css)
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js](public/assets/pages/adminpage/ctrl_storage_component_authentication.js)
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js](public/assets/pages/adminpage/ctrl_storage_component_backend.js)
- [public/assets/pages/adminpage/ctrl_storage_state.js](public/assets/pages/adminpage/ctrl_storage_state.js)
- [public/assets/pages/ctrl_adminpage.js](public/assets/pages/ctrl_adminpage.js)
- [server/pkg/admin/middleware.go](server/pkg/admin/middleware.go)
- [server/pkg/compress/nocgo.go](server/pkg/compress/nocgo.go)
- [server/pkg/frontend/static/about.html](server/pkg/frontend/static/about.html)

</details>



The Administration section in Filestash provides a high-level web-based interface for configuring the server, managing storage backends, and monitoring system activity. This page serves as a central hub for administrative capabilities, which are further detailed in their respective child pages.

## Admin Interface and Session Management

The administrative interface is protected by a dedicated session mechanism. Access is controlled via a password hashed with `bcrypt` [server/ctrl/admin.go:60-63](). Successful authentication generates an `AdminToken` [server/ctrl/admin.go:66](), which is encrypted using a derived secret key [server/ctrl/admin.go:67]() and stored in a secure cookie named `filestash_admin` [server/ctrl/admin.go:73]().

The admin area is served as a separate Single Page Application (SPA). The `ctrl_adminpage.js` [public/assets/pages/ctrl_adminpage.js:6]() controller ensures that only authenticated administrators can access these pages by wrapping them with the `AdminOnly` decorator [public/assets/pages/ctrl_adminpage.js:4](). This decorator redirects unauthenticated users to the admin login page [public/assets/pages/ctrl_adminpage.js:8](). The server-side `AdminOnly` middleware [server/pkg/admin/middleware.go:15]() performs similar checks for API requests.

For details on the setup wizard, configuration options, and the audit trail, see [Admin Interface](#6.1).

### Admin Authentication Flow
The following diagram illustrates the relationship between the administrative controller and the security primitives used to manage sessions.

```mermaid
flowchart TD
    subgraph "Admin Session Management"
        A["AdminSessionAuthenticate"] --> |"bcrypt.Compare"| B["Config: auth.admin"]
        A --> |"Encrypt"| C["COOKIE_NAME_ADMIN"]
        D["AdminSessionGet"] --> |"Decrypt"| E["SECRET_KEY_DERIVATE_FOR_ADMIN"]
        E --> |"Validate"| F["AdminToken.IsValid"]
    end

    subgraph "Code Entities"
        ctrl_admin_go["server/ctrl/admin.go"]
        admin_middleware_go["server/pkg/admin/middleware.go"]
        ctrl_adminpage_js["public/assets/pages/ctrl_adminpage.js"]
        decorator_admin_only_js["public/assets/pages/adminpage/decorator_admin_only.js"]
    end

    A -.-> ctrl_admin_go
    D -.-> ctrl_admin_go
    B -.-> admin_middleware_go
    F -.-> admin_middleware_go
    ctrl_adminpage_js --> |"Uses"| decorator_admin_only_js
    decorator_admin_only_js --> |"Checks AdminOnly"| admin_middleware_go
```
Sources:
- [server/ctrl/admin.go:47-84]()
- [server/pkg/admin/middleware.go:15-42]()
- [public/assets/pages/ctrl_adminpage.js:4-14]()

## Backend Management

Filestash abstracts different storage protocols through the `IBackend` interface. The admin interface allows for dynamic discovery of available drivers [server/ctrl/admin.go:87-94]() and their respective configuration forms. Administrators can also manage authentication middleware such as LDAP or SAML through the `AdminAuthenticationMiddleware` [server/ctrl/admin.go:96-104]().

The frontend components `ctrl_storage_component_backend.js` [public/assets/pages/adminpage/ctrl_storage_component_backend.js:14]() and `ctrl_storage_component_authentication.js` [public/assets/pages/adminpage/ctrl_storage_component_authentication.js:20]() handle the UI for managing storage backends and authentication middleware, respectively. These components interact with `ctrl_storage_state.js` [public/assets/pages/adminpage/ctrl_storage_state.js:10]() to manage the state of enabled backends and middleware.

For details on configuring and managing storage backends, see [Backend Management](#6.2).

Sources:
- [server/ctrl/admin.go:86-104]()
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js:14-134]()
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js:20-274]()
- [public/assets/pages/adminpage/ctrl_storage_state.js:10-141]()

## Workflow Engine

Filestash includes a workflow system designed to automate tasks based on system events or schedules. This engine integrates with the core hooks system to trigger actions such as email notifications or API calls when specific file operations occur. The admin interface provides a dedicated controller, `ctrl_workflow.js` [public/assets/boot/router_backoffice.js:3](), for managing these workflows.

For details on triggers, actions, and the job execution model, see [Workflow Engine](#6.3).

Sources:
- [public/assets/boot/router_backoffice.js:3]()

## Search System

The administration of search involves managing full-text search (FTS) capabilities. Filestash supports a search pipeline that can utilize an indexer (typically SQLite FTS5) or fall back to stateless search methods. The search system is extensible via the `SearchEngine` hook.

For details on the crawler, indexer pipeline, and search configuration, see [Search System](#6.4).

## System Monitoring and Logging

Administrators can monitor system health through logs and telemetry. The system maintains an `access.log` [server/common/log.go:17]() and provides an endpoint to fetch recent log entries [server/ctrl/admin.go:106-136](). Logging levels (DEBUG, INFO, WARN, ERROR) can be adjusted dynamically [server/common/log.go:90-118](). The `ctrl_activity_audit.js` [public/assets/pages/adminpage/ctrl_activity_audit.js:11]() and `ctrl_activity_form.js` [public/assets/pages/adminpage/ctrl_activity_form.js:10]() frontend components are responsible for displaying and configuring activity logs and audit trails.

For details on the journal package, tracing, and telemetry, see [Observability: Journal and Tracing](#6.5).

### Logging and Telemetry Architecture
The system uses a middleware-based approach to capture request data, which can be sent to a telemetry service if enabled in the configuration via `log.telemetry` [server/middleware/telemetry.go:82]().

```mermaid
flowchart LR
    subgraph "Request Pipeline"
        MC["NewMiddlewareChain"] --> L["logger (middleware)"]
        L --> |"Config: log.enable"| S["Log.Stdout"]
        L --> |"Config: log.telemetry"| T["Telemetry.Record"]
    end

    subgraph "Storage/Output"
        S --> AL["access.log"]
        T --> F["Telemetry.Flush"]
        F --> |"HTTP POST"| EXT["downloads.filestash.app/event"]
    end

    subgraph "Code Components"
        middleware_idx["server/middleware/index.go"]
        middleware_tel["server/middleware/telemetry.go"]
        common_log["server/common/log.go"]
        ctrl_admin_go["server/ctrl/admin.go"]
        ctrl_activity_audit_js["public/assets/pages/adminpage/ctrl_activity_audit.js"]
        ctrl_activity_form_js["public/assets/pages/adminpage/ctrl_activity_form.js"]
    end

    L -.-> middleware_tel
    MC -.-> middleware_idx
    AL -.-> common_log
    ctrl_activity_audit_js --> |"getAudit()"| ctrl_admin_go
    ctrl_activity_form_js --> |"getAdminConfig(), saveConfig()"| ctrl_admin_go
```

| Component | Function | File |
|-----------|----------|------|
| `Log` | Global logger instance for system events | [server/common/log.go:12]() |
| `logger` | Middleware function capturing HTTP metrics | [server/middleware/telemetry.go:39]() |
| `FetchLogHandler` | API endpoint for viewing logs in Admin UI | [server/ctrl/admin.go:106]() |
| `Telemetry.Flush` | Periodic task sending anonymized usage data | [server/middleware/telemetry.go:108]() |
| `HealthHandler` | Endpoint for automated health checks | [server/ctrl/report.go:30]() |
| `ctrl_activity_audit.js` | Frontend controller for displaying audit logs | [public/assets/pages/adminpage/ctrl_activity_audit.js:11]() |
| `ctrl_activity_form.js` | Frontend controller for configuring activity logging | [public/assets/pages/adminpage/ctrl_activity_form.js:10]() |

Sources:
- [server/common/log.go:11-32]()
- [server/middleware/telemetry.go:39-93]()
- [server/middleware/index.go:21-26]()
- [server/ctrl/admin.go:106-136]()
- [server/ctrl/report.go:30-130]()
- [public/assets/pages/adminpage/ctrl_activity_audit.js:11-66]()
- [public/assets/pages/adminpage/ctrl_activity_form.js:10-59]()

---

# Page: Admin Interface

# Admin Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/notification.js](public/assets/components/notification.js)
- [public/assets/css/designsystem_utils.css](public/assets/css/designsystem_utils.css)
- [public/assets/pages/adminpage/ctrl_activity.js](public/assets/pages/adminpage/ctrl_activity.js)
- [public/assets/pages/adminpage/ctrl_activity_graph.css](public/assets/pages/adminpage/ctrl_activity_graph.css)
- [public/assets/pages/adminpage/ctrl_activity_graph.js](public/assets/pages/adminpage/ctrl_activity_graph.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.js](public/assets/pages/adminpage/ctrl_activity_viewer.js)
- [public/assets/pages/adminpage/ctrl_login.js](public/assets/pages/adminpage/ctrl_login.js)
- [public/assets/pages/adminpage/ctrl_setup.css](public/assets/pages/adminpage/ctrl_setup.css)
- [public/assets/pages/adminpage/ctrl_setup.js](public/assets/pages/adminpage/ctrl_setup.js)
- [public/assets/pages/adminpage/ctrl_storage.js](public/assets/pages/adminpage/ctrl_storage.js)
- [public/assets/pages/adminpage/ctrl_storage_component_banner.js](public/assets/pages/adminpage/ctrl_storage_component_banner.js)
- [public/assets/pages/adminpage/decorator_admin_only.js](public/assets/pages/adminpage/decorator_admin_only.js)
- [public/assets/pages/adminpage/decorator_sidemenu.css](public/assets/pages/adminpage/decorator_sidemenu.css)
- [public/assets/pages/adminpage/model_admin_session.js](public/assets/pages/adminpage/model_admin_session.js)
- [public/assets/pages/adminpage/model_log.js](public/assets/pages/adminpage/model_log.js)
- [public/assets/pages/connectpage/model_backend.js](public/assets/pages/connectpage/model_backend.js)
- [public/assets/pages/connectpage/model_config.js](public/assets/pages/connectpage/model_config.js)

</details>



The Admin Interface in Filestash is a dedicated management console for system configuration, storage backend orchestration, and security auditing. It is implemented as a Single Page Application (SPA) component that interacts with the server's administrative API endpoints, primarily defined in the `ctrl` package.

## Setup Wizard and Initialization

Upon first installation, Filestash enters a setup mode if no admin password is set. The setup wizard, managed by `ctrl_setup.js`, guides the administrator through initial security configuration and environment validation.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Setup as "ctrl_setup.js"
    participant AdminModel as "model_admin_session.js"
    participant API as "ctrl.AdminSessionAuthenticate"
    participant Config as "ctrl.PrivateConfigUpdateHandler"

    User->>Setup: Enter Password
    Setup->>Setup: bcrypt.hashSync(pwd) [public/assets/pages/adminpage/ctrl_setup.js:91]()
    Setup->>Config: Save password to auth.admin [public/assets/pages/adminpage/ctrl_setup.js:95]()
    Config-->>Setup: Success
    Setup->>AdminModel: authenticate$({password}) [public/assets/pages/adminpage/ctrl_setup.js:96]()
    AdminModel->>API: POST /admin/api/session [public/assets/pages/adminpage/model_admin_session.js:27-30]()
    Note right of API: time.Sleep(1500ms) to thwart brute force
    API-->>AdminModel: Set COOKIE_NAME_ADMIN
    AdminModel-->>Setup: Authorized
    Setup->>User: Show Dependency Check (Step 2)
```

Sources:
- [public/assets/pages/adminpage/ctrl_setup.js:57-103]()
- [server/ctrl/admin.go:47-84]()
- [server/ctrl/config.go:15-23]()
- [public/assets/pages/adminpage/model_admin_session.js:27-30]()

### Dependency Validation
The setup wizard includes a dependency checker that validates the server environment (e.g., presence of `ffmpeg`, `pdftotext`, `git`). This is handled by `getDeps` in `model_setup.js` and rendered in the second step of the wizard using `applyMutation` to update the DOM with the status of each dependency.

Sources:
- [public/assets/pages/adminpage/ctrl_setup.js:131-145]()

## Authentication and Session Management

The admin session is distinct from regular user sessions and is protected by a dedicated cookie and encryption key derived specifically for administrative access.

| Entity | Value / Implementation |
|:---|:---|
| **Cookie Name** | `fs_admin` ([server/ctrl/admin.go:73]()) |
| **Encryption Key** | `SECRET_KEY_DERIVATE_FOR_ADMIN` ([server/ctrl/admin.go:67]()) |
| **Session Duration** | 1 Hour ([server/ctrl/admin.go:76]()) |
| **Security** | `SameSiteStrictMode`, Password hashing via `bcrypt` |

The `AdminSessionGet` function validates the session by decrypting the admin token using `DecryptString` and checking its validity via `token.IsValid()`. The frontend `isAdmin$()` observable in `model_admin_session.js` periodically checks the admin session status by making requests to `admin/api/session` [public/assets/pages/adminpage/model_admin_session.js:13]().

Sources:
- [server/ctrl/admin.go:16-45]()
- [server/ctrl/admin.go:72-78]()
- [public/assets/pages/adminpage/model_admin_session.js:6-19]()

## Configuration Data Flow

The interface uses a dynamic form system to bridge the gap between JSON configuration files and the UI. Configuration is persisted in `config.json`.

### Natural Language to Code Entity Space: Configuration

```mermaid
graph TD
    subgraph "Frontend (JS Space)"
        UI["ctrl_settings.js"]
        Form["helper_form.js"]
        ConfigModel["model_config.js"]
    end

    subgraph "Backend (Go Space)"
        ConfigCtrl["ctrl/config.go"]
        ConfigEntity["common.Config"]
        JSONFile["config.json"]
    end

    UI -->|uses| Form
    Form -->|formObjToJSON$ [public/assets/pages/adminpage/ctrl_setup.js:106]()| ConfigModel
    ConfigModel -->|POST /api/config| ConfigCtrl
    ConfigCtrl -->|SaveConfig()| ConfigEntity
    ConfigEntity -->|io.Write| JSONFile
```

Sources:
- [server/ctrl/config.go:9-23]()
- [public/assets/pages/adminpage/ctrl_setup.js:105-114]()

## Logging and Activity Visualization

Filestash provides robust activity tracking through system logs and real-time visualization components.

### System Logs
System logs capture internal server events and HTTP traffic. The `logger` function in `server/middleware/telemetry.go` records request details including latency, status codes, and backend types.
- **Path**: `data/state/log/access.log` ([server/ctrl/admin.go:14]())
- **Handler**: `FetchLogHandler` ([server/ctrl/admin.go:106-136]())
- **Functionality**: Supports tailing logs via the `maxSize` query parameter using `file.Seek` to read the end of the file.
- **Frontend Viewer**: `ctrl_activity_viewer.js` displays the log content in a `<pre>` tag and provides a download button [public/assets/pages/adminpage/ctrl_activity_viewer.js:9-17](). It automatically scrolls to the bottom unless the user is hovering over the log content [public/assets/pages/adminpage/ctrl_activity_viewer.js:27-28]().

Sources:
- [server/middleware/telemetry.go:39-93]()
- [server/ctrl/admin.go:106-136]()
- [public/assets/pages/adminpage/ctrl_activity_viewer.js:9-32]()

### Activity Graphing
The `ctrl_activity_graph.js` controller provides a visual representation of log events. It uses `rxjs.scan` to bucket log entries into time-based segments and renders them as a bar chart. The graph updates every 2.5 seconds [public/assets/pages/adminpage/ctrl_activity_graph.js:17]().

```mermaid
graph LR
    subgraph "Activity Pipeline"
        Logs["model_log.js::getLogs"]
        Scan["rxjs.scan (Bucketing) [public/assets/pages/adminpage/ctrl_activity_graph.js:18-62]"]
        Render["ctrl_activity_graph.js"]
    end

    Logs -->|getLogs| Scan
    Scan -->|buckets| Render
    Render -->|DOM| Chart[".chart .bar"]
```

Sources:
- [server/middleware/telemetry.go:39-93]()
- [server/ctrl/admin.go:106-136]()
- [public/assets/pages/adminpage/ctrl_activity_graph.js:18-62]()

## Audit Trail

The Audit Trail provides a high-level view of user actions, distinct from raw system logs, and is extensible via plugins.
- **Handler**: `FetchAuditHandler` ([server/ctrl/admin.go:138-158]())
- **Data Flow**: The handler retrieves the registered `AuditEngine` from `Hooks.Get.AuditEngine()` and executes `plg.Query(ctx, searchParams)`.
- **Frontend Component**: `ctrl_activity_audit.js` (not shown in provided files) would be responsible for rendering the audit report. The `ctrl_activity.js` page includes `componentAuditor` [public/assets/pages/adminpage/ctrl_activity.js:29]() to render this.

Sources:
- [server/ctrl/admin.go:138-158]()
- [public/assets/pages/adminpage/ctrl_activity.js:29]()

## UI Architecture: Sidemenu and Layout

The admin interface uses a "Shell" pattern via `decorator_sidemenu.js`. This decorator wraps admin pages to provide a consistent navigation sidebar.

- **Navigation**: Managed by `router_backoffice.js`.
- **Styling**: `adminpage/index.css` defines the `.component_page_admin` layout, which uses a flexbox container for the sidebar and the main `.page_container`. The `decorator_sidemenu.css` file defines the styling for the sidebar itself, including responsive adjustments for different screen sizes [public/assets/pages/adminpage/decorator_sidemenu.css:1-109]().
- **Admin Only Access**: Protected by `decorator_admin_only.js` on the frontend to ensure unauthorized users are redirected to the login page (`ctrl_login.js`) if they are not an admin [public/assets/pages/adminpage/decorator_admin_only.js:9-11]().

Sources:
- [public/assets/pages/adminpage/index.css:1-15]()
- [public/assets/pages/adminpage/decorator_sidemenu.js:1-10]()
- [public/assets/pages/adminpage/decorator_sidemenu.css:1-109]()
- [public/assets/boot/router_backoffice.js:1-14]()
- [public/assets/pages/adminpage/decorator_admin_only.js:9-11]()

## Telemetry System

Filestash collects anonymous usage statistics to improve the software, provided the feature is enabled.
- **In-Memory Buffer**: `telemetry.Data` stores `LogEntry` objects ([server/middleware/telemetry.go:13-37]()).
- **Background Flush**: An `init` function in `server/middleware/index.go` starts a goroutine that calls `telemetry.Flush()` every 10 seconds.
- **Transmission**: Data is POSTed to `https://downloads.filestash.app/event` ([server/middleware/telemetry.go:121]()).
- **Frontend Opt-in**: The setup wizard (`ctrl_setup.js`) includes a telemetry popup allowing the admin to opt-in or out of sending crash reports and anonymous usage statistics [public/assets/pages/adminpage/ctrl_setup.js:160-175]().

Sources:
- [server/middleware/telemetry.go:108-133]()
- [server/middleware/index.go:10-19]()
- [public/assets/pages/adminpage/ctrl_setup.js:160-175]()

---

# Page: Backend Management

# Backend Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/router_backoffice.js](public/assets/boot/router_backoffice.js)
- [public/assets/components/notification.js](public/assets/components/notification.js)
- [public/assets/css/designsystem_utils.css](public/assets/css/designsystem_utils.css)
- [public/assets/pages/adminpage/ctrl_activity_audit.js](public/assets/pages/adminpage/ctrl_activity_audit.js)
- [public/assets/pages/adminpage/ctrl_activity_form.js](public/assets/pages/adminpage/ctrl_activity_form.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.css](public/assets/pages/adminpage/ctrl_activity_viewer.css)
- [public/assets/pages/adminpage/ctrl_setup.css](public/assets/pages/adminpage/ctrl_setup.css)
- [public/assets/pages/adminpage/ctrl_setup.js](public/assets/pages/adminpage/ctrl_setup.js)
- [public/assets/pages/adminpage/ctrl_storage.css](public/assets/pages/adminpage/ctrl_storage.css)
- [public/assets/pages/adminpage/ctrl_storage.js](public/assets/pages/adminpage/ctrl_storage.js)
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js](public/assets/pages/adminpage/ctrl_storage_component_authentication.js)
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js](public/assets/pages/adminpage/ctrl_storage_component_backend.js)
- [public/assets/pages/adminpage/ctrl_storage_component_banner.js](public/assets/pages/adminpage/ctrl_storage_component_banner.js)
- [public/assets/pages/adminpage/ctrl_storage_state.js](public/assets/pages/adminpage/ctrl_storage_state.js)
- [public/assets/pages/adminpage/decorator_sidemenu.css](public/assets/pages/adminpage/decorator_sidemenu.css)
- [server/pkg/config/config.go](server/pkg/config/config.go)
- [server/pkg/files/config.go](server/pkg/files/config.go)
- [server/pkg/files/handler_access.go](server/pkg/files/handler_access.go)
- [server/pkg/files/handler_extract.go](server/pkg/files/handler_extract.go)
- [server/pkg/files/handler_zip.go](server/pkg/files/handler_zip.go)
- [server/pkg/kernel/http.go](server/pkg/kernel/http.go)
- [server/pkg/middleware/http.go](server/pkg/middleware/http.go)
- [server/pkg/utils/crypto.go](server/pkg/utils/crypto.go)
- [server/pkg/utils/error.go](server/pkg/utils/error.go)

</details>



## Purpose and Scope

The Backend Management system in Filestash allows administrators to configure and manage connections to different storage providers such as S3, FTP, SFTP, Google Drive, and others. This system is responsible for the lifecycle of storage configurations, from the initial setup wizard to granular attribute mapping for complex enterprise environments and SDK integrations.

## Backend Architecture

Filestash uses a plugin-based architecture where each storage type implements a common `IBackend` interface [server/pkg/core/backend.go:12-35](). This allows the system to interact with diverse storage providers through a consistent API for operations like listing files (`Ls`), reading content (`Cat`), or managing metadata (`Meta`).

### Backend System Flow

The following diagram illustrates how the backend management logic bridges the Natural Language Space (User UI) to the Code Entity Space (Server components).

```mermaid
graph TD
    subgraph "Frontend (Natural Language Space)"
        AdminUI["Admin UI /admin/storage"]
        SetupWizard["Setup Wizard /admin/setup"]
    end
    
    subgraph "Backend (Code Entity Space)"
        Config["config.Configuration [server/pkg/config/config.go]"]
        ModelBackend["model.NewBackend [server/pkg/core/session.go]"]
        SessionCtrl["ctrl.SessionAuthenticate [server/pkg/core/session.go]"]
        Tmpl["ctrl.TmplExec [server/pkg/core/tmpl.go]"]
    end
    
    AdminUI -->|"saveConfig()"| Config
    SetupWizard -->|"saveConfig()"| Config
    Config -->|"initializes"| ModelBackend
    SessionCtrl -->|"validates"| ModelBackend
    SessionCtrl -->|"dynamic mapping"| Tmpl
```

Sources: [server/pkg/config/config.go:17-22](), [server/pkg/core/session.go:52-81](), [public/assets/pages/adminpage/ctrl_setup.js:88-95](), [server/pkg/core/tmpl.go:20-38]()

## Managing Storage Backends

### The Setup Wizard
When a new instance is deployed, the system redirects to `/admin/setup`. The setup process involves:
1.  **Password Initialization**: Setting the admin password, which is hashed using `bcrypt` before being saved via `saveConfig` [public/assets/pages/adminpage/ctrl_setup.js:88-95]().
2.  **Dependency Check**: Verifying system dependencies (e.g., `ffmpeg`, `vlc`, `git`) required for specific backend features using `getDeps` [public/assets/pages/adminpage/ctrl_setup.js:131-145]().

The setup wizard also displays a banner (`ctrl_storage_component_banner.js`) to guide first-time users, offering options to connect directly or use the configuration wizard presets [public/assets/pages/adminpage/ctrl_storage_component_banner.js:10-26]().

Sources: [public/assets/pages/adminpage/ctrl_setup.js:88-95](), [public/assets/pages/adminpage/ctrl_setup.js:131-145](), [public/assets/pages/adminpage/ctrl_storage_component_banner.js:10-26]()

### Backend UI Components
The admin interface for storage is composed of several reactive components:
*   `ctrl_storage.js`: The main controller for the storage management page.
*   `ctrl_storage_component_backend.js`: Handles the selection and configuration of specific storage types (e.g., choosing "SFTP" or "S3").
*   `ctrl_storage_component_authentication.js`: Manages how users authenticate against these backends, including support for custom forms and attribute mapping.

Each backend plugin provides its own UI schema via the `LoginForm()` method. For example:
*   **FTP**: Defines fields for `hostname`, `port`, and `conn` (number of connections) [server/plugin/plg_backend_ftp/index.go:187-236]().
*   **SFTP**: Includes fields for `passphrase` and `hostkey` verification [server/plugin/plg_backend_sftp/index.go:198-252]().

### Configuration Structure
Backend configurations are stored within the `Configuration` struct [server/pkg/config/config.go:19-21](). Each connection is stored in the `conn` slice as a map of strings to interfaces [server/pkg/config/config.go:25-26]().

Sources: [server/pkg/config/config.go:19-21](), [server/pkg/config/config.go:25-26](), [server/plugin/plg_backend_ftp/index.go:187-236](), [server/plugin/plg_backend_sftp/index.go:198-252]()

## Template Engine (TmplExec)

Filestash features a dynamic template engine used to map attributes from identity providers or environment variables to backend connection parameters.

### Dynamic Attribute Mapping
The `TmplExec` function [server/pkg/core/tmpl.go:20-38]() uses Go's `text/template` package, augmented with custom functions (`tmplFuncs`) to process dynamic strings. This is critical for enterprise setups where backend credentials or paths depend on the logged-in user's metadata.

| Function | Description | Implementation |
| :--- | :--- | :--- |
| `jq` | Parses JSON strings using a path-like syntax (e.g., `.user.id`) | [server/pkg/core/tmpl.go:210-243]() |
| `jwt` | Decodes and verifies JWT/OIDC tokens to extract claims | [server/pkg/core/tmpl.go:173-209]() |
| `encryptGCM` | Encrypts a string using AES-GCM for secure parameter passing | [server/pkg/core/tmpl.go:169-172]() |
| `filter` | Uses regex to filter comma-separated strings | [server/pkg/core/tmpl.go:115-128]() |

### Contextual Parameters
Templates have access to a rich context via `TmplParams`, which includes [server/pkg/core/tmpl.go:40-53]():
*   `machine_id`: A unique identifier for the Filestash instance.
*   `ENV_*`: All system environment variables (e.g., `ENV_HOME`, `ENV_PATH`).
*   User-provided form data from the login sequence.

Sources: [server/pkg/core/tmpl.go:20-250]()

## SDK Token Generation

The Backend Management system supports programmatic access via the Filestash Go SDK. This flow allows developers to generate short-lived, encrypted tokens that encapsulate backend connection details.

### Token Flow Implementation
The `NewToken` method in the SDK package [server/pkg/sdk/token.go:11-47]() performs the following:
1.  **Attribute Mapping**: Fetches global mapping rules from `middleware.attribute_mapping.params` [server/pkg/sdk/token.go:14]().
2.  **Template Execution**: Processes the `formData` through `TmplExec` to resolve dynamic backend attributes [server/pkg/sdk/token.go:27]().
3.  **Encryption**: The resulting session map is marshaled to JSON and encrypted using `SECRET_KEY_DERIVATE_FOR_USER` [server/pkg/sdk/token.go:40]().

### SDK Interaction Model

```mermaid
graph LR
    subgraph "Go SDK [server/pkg/sdk/]"
        NewClient["NewClient()"]
        NewToken["NewToken()"]
        LS["Ls(path)"]
    end
    
    subgraph "Server API"
        API["/api/files/ls"]
    end
    
    NewClient --> NewToken
    NewToken -->|"Bearer Token"| LS
    LS -->|"HTTP GET"| API
```

Sources: [server/pkg/sdk/index.go:21-33](), [server/pkg/sdk/token.go:11-47](), [server/pkg/sdk/files.go:15-39]()

## Connection Resilience and Caching

To optimize performance, backends often implement a caching layer for active connections using `AppCache`.

### AppCache Pattern
The FTP and SFTP plugins use `AppCache` to reuse existing connections across multiple requests from the same user session:
*   **FTP Cache**: Initialized with a capacity for 2 active connections per key [server/plugin/plg_backend_ftp/index.go:30]().
*   **Eviction**: When a connection is evicted, the system waits for any pending operations (`wg.Wait()`) before calling `Close()` to prevent resource leaks [server/plugin/plg_backend_ftp/index.go:31-44]().
*   **SFTP Resilience**: The SFTP plugin attempts multiple authentication methods (PublicKeys, Password, KeyboardInteractive) and handles username normalization to lowercase if the initial dial fails [server/plugin/plg_backend_sftp/index.go:128-180]().

Sources: [server/plugin/plg_backend_ftp/index.go:18-45](), [server/plugin/plg_backend_sftp/index.go:128-180]()

---

# Page: Workflow Engine

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/pages/adminpage/ctrl_settings.js](public/assets/pages/adminpage/ctrl_settings.js)
- [public/assets/pages/adminpage/ctrl_workflow.css](public/assets/pages/adminpage/ctrl_workflow.css)
- [public/assets/pages/adminpage/ctrl_workflow.js](public/assets/pages/adminpage/ctrl_workflow.js)
- [public/assets/pages/adminpage/ctrl_workflow_details.js](public/assets/pages/adminpage/ctrl_workflow_details.js)
- [public/assets/pages/adminpage/ctrl_workflow_list.js](public/assets/pages/adminpage/ctrl_workflow_list.js)
- [public/assets/pages/adminpage/decorator_sidemenu.js](public/assets/pages/adminpage/decorator_sidemenu.js)
- [server/pkg/workflow/actions/notify_email.go](server/pkg/workflow/actions/notify_email.go)
- [server/pkg/workflow/actions/run_api.go](server/pkg/workflow/actions/run_api.go)
- [server/pkg/workflow/actions/tools_debug.go](server/pkg/workflow/actions/tools_debug.go)
- [server/pkg/workflow/actions/utils.go](server/pkg/workflow/actions/utils.go)
- [server/pkg/workflow/config.go](server/pkg/workflow/config.go)
- [server/pkg/workflow/handler.go](server/pkg/workflow/handler.go)
- [server/pkg/workflow/index.go](server/pkg/workflow/index.go)
- [server/pkg/workflow/model/block.go](server/pkg/workflow/model/block.go)
- [server/pkg/workflow/model/index.go](server/pkg/workflow/model/index.go)
- [server/pkg/workflow/model/job.go](server/pkg/workflow/model/job.go)
- [server/pkg/workflow/trigger/fileaction.go](server/pkg/workflow/trigger/fileaction.go)
- [server/pkg/workflow/trigger/index.go](server/pkg/workflow/trigger/index.go)
- [server/pkg/workflow/trigger/schedule.go](server/pkg/workflow/trigger/schedule.go)
- [server/pkg/workflow/trigger/webhook.go](server/pkg/workflow/trigger/webhook.go)
- [server/plugin/plg_widget_chat/workflow.go](server/plugin/plg_widget_chat/workflow.go)

</details>



The Workflow Engine is a server-side automation system designed to execute a sequence of actions in response to specific events. It follows a "Trigger-Action" model where triggers (such as schedules or webhooks) produce events that are processed by a pipeline of configurable actions.

## Job Execution Model

Workflows are defined by a `Workflow` model consisting of a single `Trigger` and a list of `Actions` [public/assets/pages/adminpage/ctrl_workflow_list.js:39-43](). The execution flow is asynchronous and event-driven:

1.  **Trigger Registration**: Triggers register themselves with the system via `Hooks.Register.WorkflowTrigger` during initialization [server/pkg/workflow/trigger/schedule.go:20-21]().
2.  **Event Emission**: When a trigger condition is met, it emits an `ITriggerEvent` into a channel [server/pkg/workflow/trigger/schedule.go:46-54]().
3.  **Action Pipeline**: Actions are executed sequentially via their `Execute` method. Each action takes the output of the previous step (or the trigger) as its `input` and returns an updated `output` map [server/pkg/workflow/actions/run_api.go:52]().
4.  **Monitoring**: The execution state (PENDING, RUNNING, FAILURE, READY) and history are tracked and exposed via the Admin UI [public/assets/pages/adminpage/ctrl_workflow_details.js:110-142]().

### Data Flow Diagram

The following diagram illustrates how an external event moves from a Trigger into the Action execution logic.

```mermaid
graph TD
    subgraph "Trigger Space"
        A["External Event (Cron/HTTP/FS)"] --> B["ITrigger.Init()"]
        B --> C["TriggerEvents() Channel"]
    end

    subgraph "Execution Space"
        C --> D["Workflow Manager"]
        D --> E["Action 1: Execute()"]
        E --> F["Action 2: Execute()"]
        F --> G["Action N: Execute()"]
    end

    subgraph "Persistence"
        D --> H[("SQLite / Workflow History")]
    end
```
**Sources:** [server/pkg/workflow/trigger/schedule.go:46-54](), [server/pkg/workflow/actions/notify_email.go:41-68](), [public/assets/pages/adminpage/ctrl_workflow_details.js:118-137](), [server/pkg/workflow/actions/run_api.go:52-86]()

## Triggers

Triggers are the entry points for the workflow engine. Each trigger implementation must satisfy the `WorkflowTrigger` interface and provide a `Manifest` containing its configuration schema (using the `Form` model) for the UI [server/pkg/workflow/trigger/schedule.go:25-42]().

### Supported Trigger Types

| Trigger Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Schedule** | `ScheduleTrigger` | Executes workflows based on cron expressions (e.g., `@daily`, `@always`) [server/pkg/workflow/trigger/schedule.go:23](). |
| **File Action** | `FileEventTrigger` | Triggers when file operations (`ls`, `cat`, `mkdir`, `mv`, `rm`, `touch`, `save`, `stat`) occur via `AuthorisationMiddleware` hooks [server/pkg/workflow/trigger/fileaction.go:63-89](). |
| **Webhook** | `WebhookTrigger` | Exposes an HTTP endpoint at `/api/workflow/webhook` to trigger jobs externally [server/pkg/workflow/trigger/webhook.go:55-102](). |
| **Chat Mention** | `MentionTrigger` | Triggers when a user is mentioned (`@username`) in the chat widget, resolving names via the Directory Service [server/plugin/plg_widget_chat/workflow.go:23-62](). |

### Code Mapping: Trigger Implementation

This diagram bridges the natural language triggers to their specific Go implementations.

```mermaid
classDiagram
    class ITrigger {
        <<interface>>
        +Manifest() WorkflowSpecs
        +Init() (chan ITriggerEvent, error)
    }
    class ScheduleTrigger {
        +Manifest()
        +Init()
        -scheduleCallback()
    }
    class FileEventTrigger {
        +Manifest()
        +Init()
        -processFileAction()
    }
    class WebhookTrigger {
        +Manifest()
        +Init()
        -webhookCallback()
    }
    class MentionTrigger {
        +Manifest()
        +Init()
        -processMention()
    }

    ITrigger <|-- ScheduleTrigger : [server/pkg/workflow/trigger/schedule.go]
    ITrigger <|-- FileEventTrigger : [server/pkg/workflow/trigger/fileaction.go]
    ITrigger <|-- WebhookTrigger : [server/pkg/workflow/trigger/webhook.go]
    ITrigger <|-- MentionTrigger : [server/plugin/plg_widget_chat/workflow.go]
```
**Sources:** [server/pkg/workflow/trigger/schedule.go:23](), [server/pkg/workflow/trigger/fileaction.go:63](), [server/pkg/workflow/trigger/webhook.go:55](), [server/plugin/plg_widget_chat/workflow.go:23]()

## Actions

Actions are the functional units of a workflow. They are registered via `Hooks.Register.WorkflowAction` and are identified by a unique name [server/pkg/workflow/actions/run_api.go:18]().

### Key Actions
*   **Email Notification (`notify/email`)**: Sends HTML emails using the `gomail.v2` package. It uses system-wide SMTP settings (`email.server`, `email.port`, etc.) and supports dynamic variable injection via `Render` [server/pkg/workflow/actions/notify_email.go:41-67]().
*   **API Call (`run/api`)**: Performs HTTP requests (POST, PUT, GET, PATCH). It automatically sets `Content-Type: application/json` for mutation methods and captures the response status and body into the workflow context as `http::status` and `http::response` [server/pkg/workflow/actions/run_api.go:52-86]().
*   **Debug (`tools/debug`)**: A utility action for debugging workflows, typically used during development.

### Code Mapping: Action Implementation

This diagram illustrates the relationship between the conceptual actions and their Go implementations.

```mermaid
classDiagram
    class IAction {
        <<interface>>
        +Manifest() WorkflowSpecs
        +Execute(params map[string]string, input map[string]string) (map[string]string, error)
    }
    class NotifyEmail {
        +Manifest()
        +Execute()
    }
    class RunApi {
        +Manifest()
        +Execute()
    }
    class ToolsDebug {
        +Manifest()
        +Execute()
    }

    IAction <|-- NotifyEmail : [server/pkg/workflow/actions/notify_email.go]
    IAction <|-- RunApi : [server/pkg/workflow/actions/run_api.go]
    IAction <|-- ToolsDebug : [server/pkg/workflow/actions/tools_debug.go]
```
**Sources:** [server/pkg/workflow/actions/notify_email.go:17](), [server/pkg/workflow/actions/run_api.go:21](), [server/pkg/workflow/actions/tools_debug.go:17]()

## Administration and UI

The Workflow Engine is managed through the Backoffice SPA using a set of controllers and models.

### Frontend Controllers
*   **Workflow List (`ctrl_workflow_list.js`)**: Lists existing workflows and provides a multi-step creation modal. Step 1 names the workflow, and Step 2 selects a trigger [public/assets/pages/adminpage/ctrl_workflow_list.js:11-122]().
    *   Workflows are sorted by their `published` status and then iterated to create UI elements using `createWorkflow` [public/assets/pages/adminpage/ctrl_workflow_list.js:25-27]().
    *   The "add" button and empty state both trigger `ctrlModal` to initiate workflow creation [public/assets/pages/adminpage/ctrl_workflow_list.js:29-35](), [public/assets/pages/adminpage/ctrl_workflow_list.js:62-64]().
    *   The creation modal dynamically updates the workflow `specs` in the URL as the user types the name and selects a trigger [public/assets/pages/adminpage/ctrl_workflow_list.js:113-118]().
*   **Workflow Details (`ctrl_workflow_details.js`)**: Handles the configuration of a specific workflow. It manages the addition and removal of actions, trigger parameterization, and displays execution history [public/assets/pages/adminpage/ctrl_workflow_details.js:11-143]().
    *   The workflow name is editable via an `<input>` element within an `<h2>` tag [public/assets/pages/adminpage/ctrl_workflow_details.js:20-22]().
    *   `createTrigger` and `createAction` functions are used to render the forms for the trigger and actions, respectively [public/assets/pages/adminpage/ctrl_workflow_details.js:37-38](), [public/assets/pages/adminpage/ctrl_workflow_details.js:41-43]().
    *   A floating action button (FAB) handles saving and deleting workflows, with a `select` element to choose between "publish", "draft", and "delete" states [public/assets/pages/adminpage/ctrl_workflow_details.js:60-96]().
*   **Main Entry (`ctrl_workflow.js`)**: Acts as a router to dispatch between the list and details views based on the `specs` query parameter [public/assets/pages/adminpage/ctrl_workflow.js:9-18]().

### Persistence and API
Workflows are persisted and retrieved via the `model_workflow.js` abstraction, which interacts with the server-side storage (typically SQLite). The UI uses `workflowUpsert`, `workflowDelete`, and `workflowGet` to manage the lifecycle of workflow definitions [public/assets/pages/adminpage/ctrl_workflow_details.js:8-115]().

### Activity Monitoring
The activity monitor in `ctrl_workflow_details.js` provides a visual representation of the execution pipeline. It polls the backend every 5 seconds and renders status icons for each step:
- `[✓]`: Success/Done
- `[○]`: Pending/Running
- `[✗]`: Failure

```mermaid
graph LR
    subgraph "Frontend (Admin UI)"
        UI["ctrl_workflow_details.js"] -- "workflowGet(id)" --> API["API Endpoint"]
        API -- "JSON History" --> UI
        UI -- "Render" --> HTML["Activity Pre-tag"]
    end

    subgraph "Backend (State)"
        API -- "Query" --> DB[("SQLite: workflow_history")]
    end
```
**Sources:** [public/assets/pages/adminpage/ctrl_workflow_details.js:110-142](), [public/assets/pages/adminpage/ctrl_workflow.js:13-17](), [public/assets/pages/adminpage/decorator_sidemenu.js:34-37](), [public/assets/pages/adminpage/ctrl_workflow_list.js:11-122](), [public/assets/pages/adminpage/ctrl_workflow_details.js:11-143]()

---

# Page: Search System

# Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/pages/adminpage/model_setup.js](public/assets/pages/adminpage/model_setup.js)
- [server/pkg/textify/README.md](server/pkg/textify/README.md)
- [server/pkg/textify/office.go](server/pkg/textify/office.go)
- [server/pkg/textify/pdf.go](server/pkg/textify/pdf.go)
- [server/pkg/textify/txt.go](server/pkg/textify/txt.go)
- [server/plugin/plg_image_golang/index.go](server/plugin/plg_image_golang/index.go)
- [server/plugin/plg_metadata_sqlite/index.go](server/plugin/plg_metadata_sqlite/index.go)
- [server/plugin/plg_search_sqlitefts/config/configuration.go](server/plugin/plg_search_sqlitefts/config/configuration.go)
- [server/plugin/plg_search_sqlitefts/converter/index.go](server/plugin/plg_search_sqlitefts/converter/index.go)
- [server/plugin/plg_search_sqlitefts/crawler/daemon.go](server/plugin/plg_search_sqlitefts/crawler/daemon.go)
- [server/plugin/plg_search_sqlitefts/crawler/events.go](server/plugin/plg_search_sqlitefts/crawler/events.go)
- [server/plugin/plg_search_sqlitefts/crawler/phase.go](server/plugin/plg_search_sqlitefts/crawler/phase.go)
- [server/plugin/plg_search_sqlitefts/crawler/phase_explore.go](server/plugin/plg_search_sqlitefts/crawler/phase_explore.go)
- [server/plugin/plg_search_sqlitefts/crawler/phase_indexing.go](server/plugin/plg_search_sqlitefts/crawler/phase_indexing.go)
- [server/plugin/plg_search_sqlitefts/crawler/phase_maintain.go](server/plugin/plg_search_sqlitefts/crawler/phase_maintain.go)
- [server/plugin/plg_search_sqlitefts/crawler/phase_utils.go](server/plugin/plg_search_sqlitefts/crawler/phase_utils.go)
- [server/plugin/plg_search_sqlitefts/index.go](server/plugin/plg_search_sqlitefts/index.go)
- [server/plugin/plg_search_sqlitefts/indexer/error.go](server/plugin/plg_search_sqlitefts/indexer/error.go)
- [server/plugin/plg_search_sqlitefts/indexer/index.go](server/plugin/plg_search_sqlitefts/indexer/index.go)
- [server/plugin/plg_search_sqlitefts/query.go](server/plugin/plg_search_sqlitefts/query.go)
- [server/plugin/plg_search_sqlitefts/workflow/index.go](server/plugin/plg_search_sqlitefts/workflow/index.go)
- [server/plugin/plg_search_stateless/config.go](server/plugin/plg_search_stateless/config.go)
- [server/plugin/plg_search_stateless/index.go](server/plugin/plg_search_stateless/index.go)
- [server/plugin/plg_search_stateless/scoring.go](server/plugin/plg_search_stateless/scoring.go)

</details>



Filestash provides two primary search mechanisms: a high-performance **SQLite FTS5** indexed search for persistent indexing of file metadata and content, and a **Stateless** fallback that performs real-time discovery on backends where indexing is not configured or available.

## Architecture Overview

The search system is integrated via the `SearchEngine` hook [server/ctrl/search.go:23-28](). When a user performs a search, the `FileSearch` controller [server/ctrl/search.go:10]() identifies the registered search engine and executes the query.

### Search Engines Comparison

| Feature | SQLite FTS5 (`plg_search_sqlitefts`) | Stateless (`plg_search_stateless`) |
|:---|:---|:---|
| **Persistence** | Yes (SQLite DB) | No (In-memory) |
| **Full-Text** | Yes (via `content` column) | No (Filename only) |
| **Discovery** | Background Crawler Pipeline | Real-time BFS with Scoring |
| **Overhead** | Higher (Requires Indexing) | Lower (Immediate) |

---

## SQLite FTS5 Crawler Pipeline

The `plg_search_sqlitefts` plugin implements a state-machine based crawler that traverses backends to populate a local SQLite database using the FTS5 virtual table module [server/plugin/plg_search_sqlitefts/indexer/index.go:82-84]().

### Data Flow: Crawler & Indexer

This diagram bridges the background crawling logic with the database schema.

**Title: SQLite FTS5 Indexing Pipeline**
```mermaid
graph TD
    subgraph "Crawler Space (crawler/)"
        C["Crawler.Run()"] --> P1["PHASE_EXPLORE"]
        C --> P2["PHASE_INDEXING"]
        C --> P3["PHASE_MAINTAIN"]
        C --> P4["PHASE_PAUSE"]
    end

    subgraph "Code Entity Space (indexer/)"
        P1 -- "dbInsert/dbUpsert" --> Manager["indexer.Manager.FileCreate()"]
        P2 -- "updateFile" --> Content["indexer.Manager.FileContentUpdate()"]
        P3 -- "updateFolder" --> Meta["indexer.Manager.FileMetaUpdate()"]
        
        subgraph "SQLite Schema (fts.sql)"
            T1[("Table: file")]
            T2[("Virtual Table: file_index (FTS5)")]
            Manager --> T1
            Content --> T2
            T1 -- "Trigger: after_file_insert" --> T2
            T1 -- "Trigger: after_file_delete" --> T2
            T1 -- "Trigger: after_file_update_path" --> T2
        end
    end

    subgraph "External Backends"
        P1 -- "Backend.Ls()" --> BE["IBackend"]
        P2 -- "Backend.Cat()" --> BE
    end
```
**Sources:** [server/plugin/plg_search_sqlitefts/crawler/phase_explore.go:15-28](), [server/plugin/plg_search_sqlitefts/indexer/index.go:73-94](), [server/plugin/plg_search_sqlitefts/crawler/phase_indexing.go:11-37](), [server/plugin/plg_search_sqlitefts/crawler/phase.go:39-51]()

### Crawler Phases

The crawler operates in distinct phases to manage resource consumption [server/plugin/plg_search_sqlitefts/crawler/phase.go:60-71]():
1.  **Discovery (`PHASE_EXPLORE`)**: Uses `Backend.Ls` to find new files and folders. Folders are added to a `FoldersUnknown` heap for recursive traversal [server/plugin/plg_search_sqlitefts/crawler/phase_explore.go:78-85](). The `DiscoverPush` function [server/plugin/plg_search_sqlitefts/crawler/phase_explore.go:37-103]() handles adding new files/directories to the index and updating `indexTime` for existing ones.
2.  **Indexing (`PHASE_INDEXING`)**: Processes files with `indexTime IS NULL`. It downloads file content via `Cat`, passes it through a converter, and updates the FTS5 index [server/plugin/plg_search_sqlitefts/crawler/phase_indexing.go:11-31](). The `updateFile` function [server/plugin/plg_search_sqlitefts/crawler/phase_utils.go:14-33]() is responsible for this.
3.  **Maintenance (`PHASE_MAINTAIN`)**: Re-scans existing paths based on the `SEARCH_REINDEX` configuration to detect external changes [server/plugin/plg_search_sqlitefts/crawler/phase_maintain.go:11-42](). The `Consolidate` function [server/plugin/plg_search_sqlitefts/crawler/phase_maintain.go:11-42]() uses `updateFolder` [server/plugin/plg_search_sqlitefts/crawler/phase_utils.go:35-105]() to synchronize the index with the actual backend state.
4.  **Pause (`PHASE_PAUSE`)**: Idle state before restarting the cycle from the discovery phase [server/plugin/plg_search_sqlitefts/crawler/phase.go:68-69]().

### Textify Converters
During `PHASE_INDEXING`, file content is extracted using the `converter.Convert` function [server/plugin/plg_search_sqlitefts/crawler/phase_utils.go:24-27](). This leverages specialized text extractors (Textify) for various formats:
*   **PDF**: Uses `server/pkg/textify/pdf.go` to extract text from PDF layers.
*   **Office**: Handles `.docx`, `.xlsx`, `.pptx` via `server/pkg/textify/office.go`.
*   **Text**: Standard text extraction for `.txt`, `.md`, `.org` [server/pkg/textify/txt.go]().

### Real-time Hinting
To keep the index fresh without waiting for a full crawl, the system uses `FileHook` (an `AuthorisationMiddleware`) to listen for user actions [server/plugin/plg_search_sqlitefts/crawler/events.go:16-24](). Actions like `Mkdir`, `Rm`, `Mv`, and `Save` trigger "hints" (`HintLs`, `HintRm`, `HintFile`) that prioritize specific paths in the crawler's queue [server/plugin/plg_search_sqlitefts/crawler/daemon.go:86-185]().

**Title: Real-time Index Hinting**
```mermaid
graph TD
    UserAction[("User Action (e.g., Save, Rm, Mv)")] --> FileHook["crawler.FileHook (AuthorisationMiddleware)"]
    FileHook -- "Calls HintLs, HintRm, HintFile" --> Daemon["crawler.daemonState"]
    Daemon -- "Adds/Removes paths from indexer queues" --> Crawler["Crawler Instance"]
    Crawler -- "Prioritizes indexing/removal" --> SQLiteFTS5["SQLite FTS5 Index"]
```
**Sources:** [server/plugin/plg_search_sqlitefts/crawler/events.go:16-24](), [server/plugin/plg_search_sqlitefts/crawler/daemon.go:86-185]()

---

## Stateless Search Fallback

When persistent indexing is unavailable, the `plg_search_stateless` plugin provides search capability by performing a Breadth-First Search (BFS) on the backend in real-time.

### Scoring and Prioritization
Since real-time search is time-constrained, it uses a scoring system to decide which directories to explore first:
*   **Path Boost**: Higher scores for directories containing "document", "project", or "note" [server/plugin/plg_search_stateless/scoring.go:21-30]().
*   **Depth Penalty**: Deeper paths are penalized to favor surface-level results [server/plugin/plg_search_stateless/scoring.go:57-59]().
*   **File Type Boost**: Directories containing `.org`, `.pdf`, or `.docx` files get a score increase [server/plugin/plg_search_stateless/scoring.go:33-55]().

**Title: Stateless Search Logic Flow**
```mermaid
flowchart TD
    Start["StatelessSearch.Query()"] --> Queue["Queue: [PathQuandidate]"]
    Queue --> Loop{"Time < SEARCH_TIMEOUT?"}
    Loop -- "No" --> Return["Return results"]
    Loop -- "Yes" --> Pop["Pop PathQuandidate (highest score)"]
    Pop --> Ls["Backend.Ls(currentPath.Path)"]
    Ls --> Match{"IsSearchQueryMatchingFilename?"}
    Match -- "Yes" --> Results["Add to results list"]
    Match -- "No" --> Dir{"Is Directory?"}
    Dir -- "Yes" --> Score["Calculate Score (scoreBoostForPath, scoreBoostOnDepth, scoreBoostForFilesInDirectory)"]
    Score --> Push["Push to Queue (Sorted by Score)"]
    Push --> Loop
```
**Sources:** [server/plugin/plg_search_stateless/index.go](), [server/plugin/plg_search_stateless/scoring.go:9-59]()

---

## Search Workflow Integration

The search system is also exposed as a Workflow action via `StepIndexer` [server/plugin/plg_search_sqlitefts/workflow/index.go:17-19](). This allows administrators to schedule or manually trigger index refreshes through the Filestash workflow engine.

### StepIndexer Execution
When executed, the `StepIndexer` performs the following:
1.  **Session Bootstrapping**: Decrypts the provided token to reconstruct a user session [server/plugin/plg_search_sqlitefts/workflow/index.go:49-58]().
2.  **Parallel Discovery**: Spawns `SEARCH_PROCESS_PAR` workers to perform parallel `Ls` operations and update the SQLite index [server/plugin/plg_search_sqlitefts/workflow/index.go:96-131]().
3.  **Concurrency Control**: Uses `runningIndexers` (a `sync.Map`) to ensure only one indexing task runs per session ID at a time [server/plugin/plg_search_sqlitefts/workflow/index.go:25-63]().

**Title: Workflow Triggered Indexing**
```mermaid
graph TD
    WorkflowTrigger["Workflow Trigger (e.g., Schedule, Manual)"] --> StepIndexer["workflow.StepIndexer.Execute()"]
    StepIndexer -- "Decrypts token, creates App context" --> AppContext["App Context (with Backend, Session)"]
    AppContext --> GetCrawler["Daemon.GetCrawler(app, true)"]
    GetCrawler --> CrawlerInit["Crawler Initialization (indexer.NewIndex, State.Init)"]
    CrawlerInit --> PushRoot["heap.Push(FoldersUnknown, root path)"]
    PushRoot --> ParallelWorkers["N parallel goroutines (SEARCH_PROCESS_PAR)"]
    ParallelWorkers -- "Call crwlr.DiscoverPop(), Backend.Ls(), crwlr.DiscoverPush()" --> IndexingProcess["Indexing Process (PHASE_EXPLORE)"]
    IndexingProcess --> CommitTx["Transaction Commit"]
```
**Sources:** [server/plugin/plg_search_sqlitefts/workflow/index.go:48-136]()

---

# Page: Observability: Journal and Tracing

# Observability: Journal and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/pages/adminpage/ctrl_activity.js](public/assets/pages/adminpage/ctrl_activity.js)
- [public/assets/pages/adminpage/ctrl_activity_graph.css](public/assets/pages/adminpage/ctrl_activity_graph.css)
- [public/assets/pages/adminpage/ctrl_activity_graph.js](public/assets/pages/adminpage/ctrl_activity_graph.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.js](public/assets/pages/adminpage/ctrl_activity_viewer.js)
- [public/assets/pages/adminpage/model_log.js](public/assets/pages/adminpage/model_log.js)
- [server/pkg/core/tracer.go](server/pkg/core/tracer.go)
- [server/pkg/journal/index.go](server/pkg/journal/index.go)
- [server/pkg/journal/observation.go](server/pkg/journal/observation.go)
- [server/pkg/journal/publish.go](server/pkg/journal/publish.go)
- [server/pkg/journal/ring.go](server/pkg/journal/ring.go)
- [server/pkg/journal/subscribe.go](server/pkg/journal/subscribe.go)
- [server/pkg/session/handler.go](server/pkg/session/handler.go)
- [server/pkg/tracer/index.go](server/pkg/tracer/index.go)
- [server/pkg/tracer/nop.go](server/pkg/tracer/nop.go)
- [server/pkg/tracer/propagation.go](server/pkg/tracer/propagation.go)
- [server/pkg/tracer/types.go](server/pkg/tracer/types.go)
- [server/plugin/plg_backend_s3/index.go](server/plugin/plg_backend_s3/index.go)
- [server/plugin/plg_backend_s3/utils.go](server/plugin/plg_backend_s3/utils.go)

</details>



This page details Filestash's observability features, focusing on the `journal` package for activity logging and the `tracer` package for distributed tracing. It covers their implementation, data flow, key components, and how they contribute to the system's overall monitoring capabilities, including the telemetry endpoint.

## Journal Package: Activity Logs

The `journal` package [server/pkg/journal/index.go:1-34]() provides a mechanism for recording and distributing system events, forming the basis of Filestash's activity logs. It utilizes a ring buffer for efficient storage and a publish/subscribe model for event consumption.

### Ring Buffer

At the core of the journal is a fixed-size ring buffer, initialized with a capacity of 5000 entries [server/pkg/journal/index.go:10](). This buffer stores `IObservation` instances, which are generic event records. The `NewRing` function [server/pkg/journal/ring.go:11-18]() creates and initializes this circular buffer.

The `Ring` struct [server/pkg/journal/ring.go:7-9]() wraps a `container/ring.Ring` and provides methods like `Get()` [server/pkg/journal/ring.go:20-22](), `Set()` [server/pkg/journal/ring.go:24-26](), `Next()` [server/pkg/journal/ring.go:28-30](), `Prev()` [server/pkg/journal/ring.go:32-34](), and `Len()` [server/pkg/journal/ring.go:36-38]() to interact with the buffer. When a new observation is published, it's added to the ring buffer, overwriting the oldest entry if the buffer is full [server/pkg/journal/publish.go:65-66]().

### Observations

An observation is a structured record of an event within the system. The `Observation` struct [server/pkg/journal/observation.go:11-18]() is generic and can hold different types of `Payload` [server/pkg/journal/index.go:15-17](), such as `FileOp`, `SessionOp`, or `EventOp`.

Key fields of an `Observation` include:
*   `Kind`: A string indicating the type of observation (e.g., "fs", "session", "event") [server/pkg/journal/publish.go:21, 39, 56]().
*   `At`: The timestamp when the observation occurred [server/pkg/journal/observation.go:13]().
*   `Payload`: The specific data related to the event [server/pkg/journal/observation.go:14]().
*   `Trace`: A `tracer.TraceContext` for correlating observations with distributed traces [server/pkg/journal/observation.go:15]().
*   `Done`: A boolean indicating if the operation associated with the observation has completed [server/pkg/journal/observation.go:16]().
*   `Error`: An error associated with the operation, if any [server/pkg/journal/observation.go:17]().
*   `Emit`: A function to publish the observation to the journal [server/pkg/journal/observation.go:18]().

The `NewObservation` function [server/pkg/journal/observation.go:25-31]() is used to create and optionally emit a new observation. The `Close` method [server/pkg/journal/observation.go:33-46]() marks an observation as `Done` and records any HTTP status errors.

#### Payload Types

The `journal` package defines several payload types for different kinds of events:
*   `FileOp` [server/pkg/journal/index.go:19-25](): Records file system operations like `Operation` (e.g., "mv", "rm", "mkdir", "touch", "save"), whether it's a `Mutation`, the `Path` involved, an optional `Target` path, and the `StorageID`.
*   `SessionOp` [server/pkg/journal/index.go:27-30](): Records session-related operations, including the `Operation` (e.g., "get", "auth", "logout", "oauth", "middleware") and the `Session` data.
*   `EventOp` [server/pkg/journal/index.go:32](): A generic map for other event data.
*   `Nop` [server/pkg/journal/index.go:34](): A placeholder for no payload.

### Publish/Subscribe Model

The journal implements a publish/subscribe model using a `sync.Cond` (`gate`) [server/pkg/journal/index.go:11]() to signal new events to subscribers.

#### Publishing Events

Events are published using `PublishFS` [server/pkg/journal/publish.go:15-31](), `PublishSession` [server/pkg/journal/publish.go:34-47](), and `PublishEvent` [server/pkg/journal/publish.go:50-60]() functions. These functions create an `Observation` with the appropriate payload and then call the `emit` function [server/pkg/journal/publish.go:63-69]().

The `emit` function:
1.  Acquires a lock on `gate.L` [server/pkg/journal/publish.go:64]().
2.  Sets the new observation in the ring buffer [server/pkg/journal/publish.go:65]().
3.  Advances the ring buffer pointer [server/pkg/journal/publish.go:66]().
4.  Broadcasts a signal to all waiting subscribers using `gate.Broadcast()` [server/pkg/journal/publish.go:67]().
5.  Releases the lock [server/pkg/journal/publish.go:68]().

#### Subscribing to Events

The `Subscribe` function [server/pkg/journal/subscribe.go:9-49]() allows consumers to receive a stream of observations. It returns a channel `<-chan []Observation[T]` [server/pkg/journal/subscribe.go:10]() through which batches of observations are sent.

The subscription process involves:
1.  Incrementing an atomic counter `subscribers` [server/pkg/journal/subscribe.go:11]() to track active subscribers.
2.  Launching a goroutine that continuously checks for new observations.
3.  Inside the goroutine, it acquires a lock, waits on `gate.Wait()` [server/pkg/journal/subscribe.go:22]() until a new event is published or the context is canceled.
4.  It then iterates through the ring buffer from the latest entry backwards, collecting observations that occurred `since` the last checkpoint and match the provided `filter` [server/pkg/journal/subscribe.go:24-31]().
5.  The collected observations are reversed to maintain chronological order [server/pkg/journal/subscribe.go:36]() and sent to the output channel [server/pkg/journal/subscribe.go:38]().
6.  A separate goroutine ensures that when the context is canceled, the `gate.Broadcast()` is called to unblock any waiting subscribers, allowing them to exit gracefully [server/pkg/journal/subscribe.go:41-47]().

### Activity Graph and Viewer

The frontend utilizes these journal events to display activity logs.
*   `ctrl_activity_graph.js` [public/assets/pages/adminpage/ctrl_activity_graph.js:11-87]() fetches logs and processes them to generate a time-series graph of events. It uses `rxjs` operators like `first()`, `repeat()`, `scan()`, and `tap()` to continuously update the graph.
*   `ctrl_activity_viewer.js` [public/assets/pages/adminpage/ctrl_activity_viewer.js:8-33]() displays raw log data in a `<pre>` element, automatically scrolling to the bottom for real-time updates.

```mermaid
graph TD
    subgraph "Journal Package"
        A[PublishFS/PublishSession/PublishEvent] --> B{emit function};
        B -- "Sets Observation in Ring Buffer" --> C[Ring Buffer (journal)];
        C -- "Broadcasts Signal" --> D[gate.Broadcast()];
        D --> E[Subscribe function];
        E -- "Receives Observations" --> F[Output Channel];
    end

    subgraph "Frontend"
        F --> G[ctrl_activity_graph.js];
        F --> H[ctrl_activity_viewer.js];
        G -- "Processes for Graph" --> I[Activity Graph UI];
        H -- "Displays Raw Logs" --> J[Activity Viewer UI];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#eac,stroke:#333,stroke-width:2px
    style H fill:#eac,stroke:#333,stroke-width:2px
    style I fill:#eac,stroke:#333,stroke-width:2px
    style J fill:#eac,stroke:#333,stroke-width:2px
```
**Journal Package Data Flow**
Sources:
- [server/pkg/journal/index.go:1-34]()
- [server/pkg/journal/observation.go:11-18]()
- [server/pkg/journal/observation.go:25-31]()
- [server/pkg/journal/observation.go:33-46]()
- [server/pkg/journal/publish.go:15-31]()
- [server/pkg/journal/publish.go:34-47]()
- [server/pkg/journal/publish.go:50-60]()
- [server/pkg/journal/publish.go:63-69]()
- [server/pkg/journal/ring.go:7-9]()
- [server/pkg/journal/ring.go:11-18]()
- [server/pkg/journal/ring.go:20-22]()
- [server/pkg/journal/ring.go:24-26]()
- [server/pkg/journal/ring.go:28-30]()
- [server/pkg/journal/ring.go:32-34]()
- [server/pkg/journal/ring.go:36-38]()
- [server/pkg/journal/subscribe.go:9-49]()
- [public/assets/pages/adminpage/ctrl_activity_graph.js:11-87]()
- [public/assets/pages/adminpage/ctrl_activity_viewer.js:8-33]()

## Tracer Package: Distributed Tracing

The `tracer` package [server/pkg/tracer/index.go]() provides functionality for distributed tracing, allowing the tracking of requests as they flow through different parts of the system and across services.

### Spans and Trace Context

The core concepts in the `tracer` package are `TraceContext` and `ISpan`.
*   `TraceContext` [server/pkg/core/tracer.go:17-21]() carries information about a trace, including `UserAgent`, `TraceID`, and `SpanID`. This context is propagated across service boundaries.
*   `ISpan` [server/pkg/core/tracer.go:5-9]() represents a single operation within a trace. It has methods to `SetError()` and `Close()`, and to retrieve its `TraceContext()`.

The `SpanOptions` struct [server/pkg/core/tracer.go:11-15]() allows configuring a span with a `Kind` (e.g., `tracer.KindClient`), `Service`, and `Attributes` (key-value pairs for additional metadata).

### Propagation

Trace context is propagated using HTTP headers:
*   `X-Request-Id` for `TraceID` [server/pkg/tracer/propagation.go:22]().
*   `X-Parent-Span-Id` for `SpanID` [server/pkg/tracer/propagation.go:23]().
*   `User-Agent` for `UserAgent` [server/pkg/tracer/propagation.go:21]().

The `Extract` function [server/pkg/tracer/propagation.go:19-24]() retrieves `TraceContext` from an incoming `http.Request`'s headers.
The `Inject` function [server/pkg/tracer/propagation.go:27-33]() sets `TraceContext` into an outgoing `http.Request`'s headers.

Within the application, `TraceContext` is stored and retrieved from the `context.Context` using `ContextWithTrace` [server/pkg/tracer/propagation.go:10-12]() and `TraceFromContext` [server/pkg/tracer/propagation.go:14-16]().

### Nop Tracer

The `tracer` package includes a "no-operation" (nop) tracer [server/pkg/tracer/nop.go]() which provides a default implementation of `ITracer` and `ISpan` that does nothing. This is useful when tracing is disabled or not configured, preventing nil pointer dereferences. The `StartSpan` function [server/pkg/tracer/index.go:10-12]() returns a `nopSpan` if no active tracer is set.

### HTTP Transport Integration

The `tracer` package integrates with HTTP transport to automatically inject and extract trace context. For example, in the S3 backend plugin, a `request.NamedHandler` is used to start a new span before an AWS SDK request is sent and close it upon completion [server/plugin/plg_backend_s3/utils.go:19-53](). This span captures details like the AWS service, operation, region, and S3-specific parameters (bucket, key, prefix).

```mermaid
graph TD
    subgraph "Request Flow"
        A[Incoming HTTP Request] --> B{tracer.Extract(req)};
        B -- "TraceContext" --> C[ContextWithTrace];
        C -- "Context with Trace" --> D[Application Logic];
        D -- "Outgoing HTTP Request" --> E{tracer.Inject(tc, req)};
        E --> F[External Service / Backend];
    end

    subgraph "Span Lifecycle (e.g., S3 Backend)"
        G[S3Backend.newSession()] --> H{request.NamedHandler (PushFrontNamed)};
        H -- "StartSpan" --> I[ISpan];
        I -- "Operation Details" --> J[SpanOptions];
        J -- "Attributes (aws.service, s3.bucket, etc.)" --> I;
        F -- "Response" --> K{request.NamedHandler (PushBackNamed)};
        K -- "SetError / Close" --> I;
    end

    style A fill:#eac,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#eac,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#eac,stroke:#333,stroke-width:2px
    style G fill:#eac,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
**Tracer Package Data Flow**
Sources:
- [server/pkg/core/tracer.go:5-9]()
- [server/pkg/core/tracer.go:11-15]()
- [server/pkg/core/tracer.go:17-21]()
- [server/pkg/tracer/index.go:10-12]()
- [server/pkg/tracer/nop.go]()
- [server/pkg/tracer/propagation.go:10-12]()
- [server/pkg/tracer/propagation.go:14-16]()
- [server/pkg/tracer/propagation.go:19-24]()
- [server/pkg/tracer/propagation.go:27-33]()
- [server/plugin/plg_backend_s3/utils.go:19-53]()

## Report/Telemetry Endpoint

While not explicitly detailed as a single "telemetry endpoint" in the provided code, the combination of the `journal` and `tracer` packages forms the basis for reporting and telemetry.

*   **Activity Logs**: The `journal` package provides a stream of structured events that can be consumed by monitoring systems or displayed in the admin interface. The `ctrl_activity_graph.js` and `ctrl_activity_viewer.js` components demonstrate how these logs are used for real-time activity monitoring within the Filestash UI.
*   **Distributed Tracing**: The `tracer` package generates spans that can be exported to external tracing systems (e.g., Jaeger, Zipkin) for end-to-end request visibility. The `TraceContext` embedded in `Observation` payloads [server/pkg/journal/observation.go:15]() allows correlating journal events with specific traces.

This integrated approach provides comprehensive observability, enabling administrators to understand system behavior, diagnose issues, and monitor performance.

Sources:
- [server/pkg/journal/observation.go:15]()
- [public/assets/pages/adminpage/ctrl_activity_graph.js]()
- [public/assets/pages/adminpage/ctrl_activity_viewer.js]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/breadcrumb.css](public/assets/components/breadcrumb.css)
- [public/assets/components/breadcrumb.js](public/assets/components/breadcrumb.js)
- [public/assets/components/sidebar.css](public/assets/components/sidebar.css)
- [public/assets/components/sidebar.js](public/assets/components/sidebar.js)
- [public/assets/index.js](public/assets/index.js)
- [public/assets/lib/assert.js](public/assets/lib/assert.js)
- [public/assets/lib/rx.js](public/assets/lib/rx.js)
- [public/assets/pages/connectpage/ctrl_forkme.js](public/assets/pages/connectpage/ctrl_forkme.js)
- [public/assets/pages/connectpage/ctrl_poweredby.js](public/assets/pages/connectpage/ctrl_poweredby.js)
- [public/assets/pages/filespage/modal_tag.css](public/assets/pages/filespage/modal_tag.css)
- [public/assets/pages/filespage/modal_tag.js](public/assets/pages/filespage/modal_tag.js)

</details>



This page documents the reusable UI components used throughout Filestash. These components form the building blocks of the user interface and provide consistent interaction patterns across the application. The Filestash design system is built on a foundation of CSS variables, reactive patterns with RxJS, and a custom element architecture.

## Component Architecture

Filestash uses a component-based architecture for its user interface. The modern architecture favors vanilla JavaScript Web Components and a lightweight framework defined in `public/assets/lib/skeleton/`.

### Reactive Patterns
The UI is built using **RxJS** to manage state and event streams. The `effect` function is used to handle side effects and automatically manage subscription lifecycles [public/assets/lib/rx.js:9-13](). DOM interactions often utilize helper functions like `onClick` and `applyMutation` to bind observable values directly to HTML elements [public/assets/lib/rx.js:21-31](), [public/assets/lib/rx.js:42-54]().

### Design System
The visual language is defined in `public/assets/css/designsystem.css`, which imports modular stylesheets for inputs, buttons, icons, and layout containers. The core design system CSS is loaded during the frontend boot sequence [public/assets/index.js:38]().

Key CSS variables used for theming include:
| Variable | Value (Light) | Purpose |
| :--- | :--- | :--- |
| `--bg-color` | `#f9f9fa` | Main application background |
| `--primary` | `#9AD1ED` | Brand color for active states |
| `--surface` | `#525659` | Background for viewer overlays |
| `--error` | `#f26d6d` | Validation and error states |
| `--border` | `rgba(198,200,204,0.25)` | Standard border color |

```mermaid
graph TD
    subgraph "Design System"
        A[("public/assets/css/designsystem.css")]
        B[("CSS Variables")]
        C[("Base Styles (html, body)")]
        D[("Scrollbar Styling")]
    end

    subgraph "Core Components"
        E["Navigation Components"]
        F["Viewer Components"]
        G["Modal Dialogs"]
    end

    A --> B
    A --> C
    A --> D
    B --> E
    B --> F
    B --> G
    C --> E
```
Sources: [public/assets/index.js:38]()

## Navigation Components

Navigation in Filestash is handled by specialized components that manage path state and provide breadcrumb and sidebar functionality.

For details, see [Navigation Components](#7.1).

### Breadcrumb
Defined as a custom element `ComponentBreadcrumb`, it provides path-based navigation [public/assets/components/breadcrumb.js:19-27](). It features animated transitions when navigating between folders using `slideYIn` and `slideYOut` [public/assets/components/breadcrumb.js:77-148](). It also acts as a drag-and-drop target for file move operations [public/assets/components/breadcrumb.js:14-17](). The breadcrumb also includes a button to toggle the sidebar visibility [public/assets/components/breadcrumb.js:34](), [public/assets/components/breadcrumb.js:40-43]().

### Sidebar
The sidebar (`ctrlSidebar`) provides a hierarchical view of files and tags [public/assets/components/sidebar.js:13-31](). It includes a `withResize` wrapper for resizable widths [public/assets/components/sidebar.js:93-115]() and `withInstantLoad` which caches the DOM state to ensure immediate rendering during SPA navigation [public/assets/components/sidebar.js:118-130](). The sidebar's visibility can be toggled via `Ctrl+B` keyboard shortcut or by clicking the close icon [public/assets/components/sidebar.js:56-63](), [public/assets/components/sidebar.js:84-90](). Its width is responsive to screen size [public/assets/components/sidebar.css:6-11]().

## Modal Dialogs and Forms

Filestash utilizes a modular modal system to handle complex user interactions. These are built using a `FormBuilder` pattern and design system inputs.

For details, see [Modal Dialogs and Forms](#7.2).

### Tag Management
The `modal_tag.js` component allows users to add and toggle metadata tags [public/assets/pages/filespage/modal_tag.js:22-32](). It uses an RxJS `BehaviorSubject` to manage the list of active and available tags, syncing changes back to the server via `api/metadata` [public/assets/pages/filespage/modal_tag.js:35-88](). Tags can be added by submitting the form [public/assets/pages/filespage/modal_tag.js:119-137]() and removed by clicking the close icon on an active tag [public/assets/pages/filespage/modal_tag.js:97-108]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MT["public/assets/pages/filespage/modal_tag.js"]
        API["api/metadata"]
        RX_BS["rxjs.BehaviorSubject"]
        RX_FE["rxjs.fromEvent"]
        RX_ME["rxjs.mergeMap"]
        RX_TAP["rxjs.tap"]
        RX_FIL["rxjs.filter"]
        RX_DBT["rxjs.debounceTime"]
        RX_MAP["rxjs.map"]
        DOM_EL["HTMLElement"]
    end

    subgraph "Natural Language Space"
        A[("User opens Tag Modal")]
        B[("Fetch existing tags for path")]
        C[("Fetch all available tags")]
        D[("Combine and initialize tag state")]
        E[("Render tags in UI")]
        F[("User adds new tag via form")]
        G[("User clicks on a tag to toggle active state")]
        H[("User clicks 'x' to remove tag")]
        I[("Save updated tags to backend")]
        J[("Dispatch 'filestash::tag' event")]
    end

    A --> B
    A --> C
    B & C --> RX_BS{tags$}
    RX_BS --> RX_MAP --> E
    E --> DOM_EL{Tag Elements}

    F --> RX_FE["form submit"]
    RX_FE --> RX_FIL["!shareID"]
    RX_FIL --> RX_TAP["prevent default, get tagname"]
    RX_TAP --> RX_BS
    RX_BS --> RX_ME --> I

    DOM_EL --> RX_ME["onClick($nodes)"]
    RX_ME --> RX_FIL["!shareID"]
    RX_FIL --> RX_TAP["toggle active class"]
    RX_TAP --> RX_DBT
    RX_DBT --> RX_MAP["get active tags"]
    RX_MAP --> RX_ME --> I

    DOM_EL --> RX_TAP["svg.onclick (remove)"]
    RX_TAP --> RX_FIL["!shareID"]
    RX_FIL --> RX_BS
    RX_BS --> I

    I --> J
```
Sources: [public/assets/pages/filespage/modal_tag.js:22-32](), [public/assets/pages/filespage/modal_tag.js:35-88](), [public/assets/pages/filespage/modal_tag.js:97-108](), [public/assets/pages/filespage/modal_tag.js:119-137](), [public/assets/pages/filespage/modal_tag.js:140-155]()

## Content and Viewer Components

The application includes specialized components for viewing and interacting with specific file types.

### Viewer Styles
Each viewer type has a dedicated stylesheet to handle its unique layout requirements:
- **Image Viewer**: Manages fullscreen overlays, information panels for EXIF data, and loading spinners.
- **Text Editor**: Integrates CodeMirror with custom themes and responsive line numbers.
- **File Downloader**: A fallback component providing a download button for unsupported file types.

```mermaid
classDiagram
    class HTMLElement {
        <<Built-in>>
    }
    class ComponentBreadcrumb {
        +renderPath()
        +setupDragDropTarget()
        +attributeChangedCallback()
    }
    class CtrlSidebar {
        +withResize()
        +withInstantLoad()
    }
    class ModalTag {
        +tags$
        +save()
    }
    
    HTMLElement <|-- ComponentBreadcrumb
    HTMLElement <|-- CtrlSidebar
    HTMLElement <|-- ModalTag
```
Sources: [public/assets/components/breadcrumb.js:19-58](), [public/assets/components/sidebar.js:13-31](), [public/assets/components/sidebar.js:93-115](), [public/assets/components/sidebar.js:118-130](), [public/assets/pages/filespage/modal_tag.js:22-32]()

## Utility and Safety
The UI layer uses a central `assert` utility to enforce type safety and truthiness during component initialization [public/assets/lib/assert.js:1-13](). This ensures that components fail fast with descriptive errors if the DOM structure or data types deviate from expectations [public/assets/lib/assert.js:22-36]().

Sources: [public/assets/lib/assert.js:1-45]()

---

# Page: Navigation Components

# Navigation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/boot/router_backoffice.js](public/assets/boot/router_backoffice.js)
- [public/assets/components/breadcrumb.css](public/assets/components/breadcrumb.css)
- [public/assets/components/breadcrumb.js](public/assets/components/breadcrumb.js)
- [public/assets/components/sidebar.css](public/assets/components/sidebar.css)
- [public/assets/components/sidebar.js](public/assets/components/sidebar.js)
- [public/assets/components/sidebar_files.js](public/assets/components/sidebar_files.js)
- [public/assets/components/sidebar_tags.js](public/assets/components/sidebar_tags.js)
- [public/assets/lib/assert.js](public/assets/lib/assert.js)
- [public/assets/lib/rx.js](public/assets/lib/rx.js)
- [public/assets/lib/skeleton/router.js](public/assets/lib/skeleton/router.js)
- [public/assets/pages/adminpage/ctrl_activity_audit.js](public/assets/pages/adminpage/ctrl_activity_audit.js)
- [public/assets/pages/adminpage/ctrl_activity_form.js](public/assets/pages/adminpage/ctrl_activity_form.js)
- [public/assets/pages/adminpage/ctrl_activity_viewer.css](public/assets/pages/adminpage/ctrl_activity_viewer.css)
- [public/assets/pages/adminpage/ctrl_storage.css](public/assets/pages/adminpage/ctrl_storage.css)
- [public/assets/pages/adminpage/ctrl_storage_component_authentication.js](public/assets/pages/adminpage/ctrl_storage_component_authentication.js)
- [public/assets/pages/adminpage/ctrl_storage_component_backend.js](public/assets/pages/adminpage/ctrl_storage_component_backend.js)
- [public/assets/pages/adminpage/ctrl_storage_state.js](public/assets/pages/adminpage/ctrl_storage_state.js)
- [public/assets/pages/filespage/modal_tag.css](public/assets/pages/filespage/modal_tag.css)
- [public/assets/pages/filespage/modal_tag.js](public/assets/pages/filespage/modal_tag.js)
- [server/plugin/plg_widget_chat/assets/sidebar.diff](server/plugin/plg_widget_chat/assets/sidebar.diff)
- [server/plugin/plg_widget_chat/assets/sidebar_chat.js](server/plugin/plg_widget_chat/assets/sidebar_chat.js)
- [server/plugin/plg_widget_chat/config.go](server/plugin/plg_widget_chat/config.go)
- [server/plugin/plg_widget_chat/db.go](server/plugin/plg_widget_chat/db.go)
- [server/plugin/plg_widget_chat/handler.go](server/plugin/plg_widget_chat/handler.go)
- [server/plugin/plg_widget_chat/index.go](server/plugin/plg_widget_chat/index.go)
- [server/plugin/plg_widget_chat/type.go](server/plugin/plg_widget_chat/type.go)
- [server/plugin/plg_widget_chat/utils.go](server/plugin/plg_widget_chat/utils.go)
- [server/plugin/plg_widget_description/assets/sidebar.diff](server/plugin/plg_widget_description/assets/sidebar.diff)
- [server/plugin/plg_widget_description/assets/sidebar_description.js](server/plugin/plg_widget_description/assets/sidebar_description.js)
- [server/plugin/plg_widget_description/config.go](server/plugin/plg_widget_description/config.go)
- [server/plugin/plg_widget_description/db.go](server/plugin/plg_widget_description/db.go)
- [server/plugin/plg_widget_description/handler.go](server/plugin/plg_widget_description/handler.go)
- [server/plugin/plg_widget_description/index.go](server/plugin/plg_widget_description/index.go)
- [server/plugin/plg_widget_description/type.go](server/plugin/plg_widget_description/type.go)
- [server/plugin/plg_widget_description/utils.go](server/plugin/plg_widget_description/utils.go)

</details>



This page documents the navigation components in Filestash that allow users to browse and interact with files across different storage backends. These components work together to provide a consistent and intuitive navigation experience regardless of the underlying storage system, utilizing a skeleton SPA framework and reactive programming with RxJS.

## Overview

Filestash implements several interconnected navigation components that work together to enable efficient file browsing:

Title: Navigation Component Interaction
```mermaid
graph TD
    subgraph "Navigation Components"
        Breadcrumb["Breadcrumb Navigation (ComponentBreadcrumb)"]
        Sidebar["Sidebar (ctrlSidebar)"]
        FilesView["Files View (ctrlNavigationPane)"]
        TagsView["Tags View (ctrlTagPane)"]
    end
    
    subgraph "User Interactions"
        PathClick["Path Click"]
        DirTreeClick["Directory Tree Click"]
        SearchInput["Quick Search Input"]
        Resize["Sidebar Resize"]
    end
    
    subgraph "State & Data Flow"
        URLState["URL searchParams (nav, share)"]
        FilesModel["Files Model (hooks.ls)"]
        Cache["Client Cache (cache.js)"]
        Settings["Store (settingsGet/Save)"]
    end
    
    PathClick --> Breadcrumb
    DirTreeClick --> Sidebar
    SearchInput --> FilesView
    Resize --> Sidebar
    
    Breadcrumb --> URLState
    Sidebar --> Settings
    
    FilesModel --> Cache
    Cache --> FilesView
    FilesModel --> FilesView
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Breadcrumb,Sidebar,FilesView,TagsView component
```

Sources:
- [public/assets/components/sidebar.js:13-91]()
- [public/assets/components/breadcrumb.js:19-44]()
- [public/assets/components/sidebar_files.js:12-91]()

## Breadcrumb Navigation

The breadcrumb component provides hierarchical path navigation, allowing users to see their current location in the file system and easily navigate to parent directories. It is implemented as a Custom Element.

### Features

- **Dynamic Path Rendering**: Displays the complete path from root to current location using `renderPath` [public/assets/components/breadcrumb.js:64-131]().
- **Responsive Compression**: Middle segments in deep paths are automatically minified to "..." to save space based on `document.body.clientWidth` [public/assets/components/breadcrumb.js:104-119]().
- **Sidebar Toggle**: Includes a button (alt="sidebar-open") that appears on mobile/small screens to reopen the sidebar [public/assets/components/breadcrumb.js:34-43]().
- **Logout Integration**: Renders a logout button at the end of the path [public/assets/components/breadcrumb.js:36-36]().
- **Drag-and-Drop Target**: Path segments act as drop targets for moving files, utilizing `setupDragDropTarget` [public/assets/components/breadcrumb.js:132-132]().

### Implementation Details

The `ComponentBreadcrumb` class observes the `path` and `indicator` attributes [public/assets/components/breadcrumb.js:60-62](). When the path changes, it performs a multi-step update:
1. **Leaving Animation**: Elements that will be removed are animated out using `slideYOut` [public/assets/components/breadcrumb.js:70-80]().
2. **Content Setup**: Generates HTML for each path segment, mapping the root segment to the configured application name via `getConfig("name", "Filestash")` [public/assets/components/breadcrumb.js:83-131]().
3. **Entering Animation**: New segments are animated in [public/assets/components/breadcrumb.js:135-140]().

Sources:
- [public/assets/components/breadcrumb.js:19-140]()
- [public/assets/components/breadcrumb.css:1-46]()
- [public/assets/components/breadcrumb.js:84-84]()

## Sidebar Navigation

The sidebar provides a tree view of the directory structure and a tag-based navigation pane. It is a highly reactive component built with RxJS.

### Features

- **Collapsible Tree**: Users can expand and collapse directories.
- **Quick Search**: A text input in the sidebar header filters the visible directory tree in real-time by manipulating CSS classes [public/assets/components/sidebar_files.js:73-90]().
- **Keyboard Shortcut**: `Ctrl+B` toggles the sidebar visibility globally by updating `settingsSave` and the `.hidden` class [public/assets/components/sidebar.js:56-63]().
- **Resizability**: A custom resizer handle allows users to adjust sidebar width between 250px and 400px, persisting the state in a local `memory` variable [public/assets/components/sidebar.js:93-115]().
- **Tag Integration**: Displays a list of tags that, when clicked, filter the file view [public/assets/components/sidebar_tags.js]().

### Component Architecture

The sidebar is divided into two primary sub-controllers: `ctrlNavigationPane` for files and `ctrlTagPane` for tags.

Title: Sidebar Code Entity Mapping
```mermaid
graph LR
    subgraph "sidebar.js (Main Controller)"
        ctrlSidebar["ctrlSidebar()"]
        withResize["withResize()"]
        withInstantLoad["withInstantLoad()"]
    end

    subgraph "sidebar_files.js (File Tree)"
        ctrlNavigationPane["ctrlNavigationPane()"]
        createListOfFiles["_createListOfFiles()"]
    end

    subgraph "sidebar_tags.js (Tag List)"
        ctrlTagPane["ctrlTagPane()"]
    end

    ctrlSidebar --> ctrlNavigationPane
    ctrlSidebar --> ctrlTagPane
    ctrlNavigationPane --> createListOfFiles
    
    subgraph "Data Entities"
        cache["cache.js"]
        hooks["hooks.mutation / hooks.ls"]
    end

    createListOfFiles -- fetches --> cache
    ctrlNavigationPane -- listens --> hooks
```

Sources:
- [public/assets/components/sidebar.js:13-51]()
- [public/assets/components/sidebar_files.js:12-30]()
- [public/assets/components/sidebar_files.js:98-121]()
- [public/assets/components/sidebar.js:108-108]()

### Directory Tree Logic

The `_createListOfFiles` function in `sidebar_files.js` is responsible for fetching directory contents from the `cache()` [public/assets/components/sidebar_files.js:100-106](). It filters for items where `type === "directory"` and ignores hidden folders (starting with `.`). It then generates `<li>` elements containing links formatted with `toHref` and `forwardURLParams` [public/assets/components/sidebar_files.js:113-118]().

The sidebar stays in sync with the server using `hooks.ls` and `hooks.mutation` [public/assets/components/sidebar_files.js:33-41](). When a move (`mv`), directory creation (`mkdir`), or removal (`rm`) occurs, the relevant branch of the tree is re-rendered [public/assets/components/sidebar_files.js:36-46]().

Sources:
- [public/assets/components/sidebar_files.js:32-51]()
- [public/assets/components/sidebar_files.js:98-125]()

## Skeleton Framework and Routing

Navigation is powered by a lightweight SPA framework ("skeleton") that handles routing and DOM rendering without full page reloads.

### Key Framework Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `createElement` | `lib/skeleton/index.js` | Converts HTML strings into DOM nodes. |
| `createRender` | `lib/skeleton/index.js` | Returns a function that efficiently updates a specific DOM container. |
| `toHref` | `lib/skeleton/router.js` | Generates application-internal links. |
| `forwardURLParams` | `lib/path.js` | Preserves critical URL parameters (like `share` or `canary`) during navigation. |
| `onDestroy` | `lib/skeleton/index.js` | Cleanup lifecycle hook for components. |

Sources:
- [public/assets/components/sidebar.js:1-1]()
- [public/assets/components/breadcrumb.js:1-3]()
- [public/assets/components/sidebar_files.js:2-5]()
- [public/assets/components/sidebar.js:125-125]()

### Visibility and Persistence

Sidebar state (visible or hidden) is persisted in the local store using `settingsGet` and `settingsSave` [public/assets/components/sidebar.js:54-60](). On window resize, the sidebar automatically hides if the client width is less than 1100px to ensure the breadcrumb remains usable [public/assets/components/sidebar.js:64-78]().

The `withInstantLoad` utility provides a caching mechanism for the sidebar DOM itself. When the sidebar is destroyed (e.g., during page transitions), it clones its current state via `cloneNode(true)` and restores it immediately upon re-initialization to prevent layout shift and maintain scroll position [public/assets/components/sidebar.js:117-129]().

Sources:
- [public/assets/components/sidebar.js:53-63]()
- [public/assets/components/sidebar.js:117-129]()
- [public/assets/components/sidebar.css:1-11]()

---

# Page: Modal Dialogs and Forms

# Modal Dialogs and Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/dropdown.js](public/assets/components/dropdown.js)
- [public/assets/components/form.js](public/assets/components/form.js)
- [public/assets/components/modal.css](public/assets/components/modal.css)
- [public/assets/components/modal.js](public/assets/components/modal.js)
- [public/assets/css/designsystem_button.css](public/assets/css/designsystem_button.css)
- [public/assets/css/designsystem_checkbox.css](public/assets/css/designsystem_checkbox.css)
- [public/assets/css/designsystem_formbuilder.css](public/assets/css/designsystem_formbuilder.css)
- [public/assets/css/designsystem_input.css](public/assets/css/designsystem_input.css)
- [public/assets/lib/animate.d.ts](public/assets/lib/animate.d.ts)
- [public/assets/lib/form.js](public/assets/lib/form.js)
- [public/assets/lib/polyfill.js](public/assets/lib/polyfill.js)
- [public/assets/pages/adminpage/ctrl_about.css](public/assets/pages/adminpage/ctrl_about.css)
- [public/assets/pages/adminpage/helper_form.js](public/assets/pages/adminpage/helper_form.js)
- [public/assets/pages/adminpage/index.css](public/assets/pages/adminpage/index.css)
- [public/assets/pages/connectpage/ctrl_form.css](public/assets/pages/connectpage/ctrl_form.css)
- [public/assets/pages/ctrl_connectpage.css](public/assets/pages/ctrl_connectpage.css)
- [public/assets/pages/ctrl_connectpage.js](public/assets/pages/ctrl_connectpage.js)
- [public/assets/pages/ctrl_filespage.js](public/assets/pages/ctrl_filespage.js)
- [public/assets/pages/filespage/ctrl_newitem.css](public/assets/pages/filespage/ctrl_newitem.css)
- [public/assets/pages/filespage/ctrl_newitem.js](public/assets/pages/filespage/ctrl_newitem.js)
- [public/assets/pages/filespage/modal_delete.js](public/assets/pages/filespage/modal_delete.js)
- [public/assets/pages/filespage/modal_rename.js](public/assets/pages/filespage/modal_rename.js)
- [public/assets/pages/filespage/modal_share.css](public/assets/pages/filespage/modal_share.css)
- [public/assets/pages/filespage/modal_share.js](public/assets/pages/filespage/modal_share.js)
- [public/assets/pages/viewerpage/application_form.css](public/assets/pages/viewerpage/application_form.css)
- [public/assets/pages/viewerpage/application_form.js](public/assets/pages/viewerpage/application_form.js)
- [public/assets/pages/viewerpage/application_map.js](public/assets/pages/viewerpage/application_map.js)
- [public/assets/pages/viewerpage/application_url.js](public/assets/pages/viewerpage/application_url.js)

</details>



This document details the modal dialog and form components used throughout Filestash for user interactions. These reusable UI elements handle everything from simple confirmations to complex multi-step forms, providing a consistent experience across the application.

## Modal Dialog Architecture

The modal system is built around a custom HTML element, `ModalComponent`, that manages dialog display, user interaction, and animations.

### Modal Component Structure

```mermaid
classDiagram
    class ModalComponent {
        +connectedCallback()
        +trigger($node, options)
    }

    class createModal {
        <<Function>>
        +trigger($node, fn)
    }

    class Constants {
        +MODAL_LEFT_BUTTON: 1
        +MODAL_RIGHT_BUTTON: 2
        +MODAL_QUIT: 0
    }

    ModalComponent --|> HTMLElement : "extends"
    createModal ..> ModalComponent : "targets <component-modal>"
    Constants ..> ModalComponent : "return values for onQuit"
```

Sources: [public/assets/components/modal.js:8-17](), [public/assets/components/modal.js:36-124]()

### Modal Dialog Lifecycle

The `ModalComponent` handles the lifecycle of a dialog, from appending content to the DOM to executing clean-up logic via RxJS observables.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Modal as "ModalComponent"
    participant Rx as "RxJS close$"
    participant DOM as "Browser DOM"

    App->>Modal: trigger($node, options)
    Modal->>DOM: replaceChildren($modal)
    Modal->>DOM: animate(entrance)
    Note over DOM: User clicks Button or presses ESC
    DOM->>Rx: next(buttonIndex)
    Rx->>App: onQuit(data, $node)
    Rx->>DOM: animate(exit)
    Rx->>DOM: $modal.remove()
```

Sources: [public/assets/components/modal.js:41-77](), [public/assets/components/modal.js:81-122]()

## Form Building System

Filestash implements a declarative form building system that generates complex forms from JavaScript objects. The `formTmpl` function provides the base structure, while `$renderInput` handles specific input types.

### Form Input Types

The form system supports numerous input types with consistent styling and behavior:

| Input Type | Description | Implementation |
|------------|-------------|----------------|
| `text` | Basic text input with datalist support | [public/assets/components/form.js:83-125]() |
| `password` | Masked input with "eye" toggle icon | [public/assets/components/form.js:152-178]() |
| `enable` | Toggle checkbox for conditional fields | [public/assets/components/form.js:126-139]() |
| `number` | Numeric input | [public/assets/components/form.js:140-151]() |
| `long_text`| Multi-line text area | [public/assets/components/form.js:179-180]() |
| `select` | Dropdown selection | [public/assets/components/form.js:210-234]() |

Sources: [public/assets/components/form.js:45-313]()

## Specific Modal Implementations

### Share Modal
The share modal (`modal_share.js`) manages the creation and updating of shared links. It utilizes `createForm` and `mutateForm` to handle complex link roles (Viewer, Editor, Uploader) and advanced options like password protection.

- **Key Function**: `export default function(render, { path })` [public/assets/pages/filespage/modal_share.js:24]()
- **Role Selection**: Viewer, Editor, and Uploader buttons update the form state. [public/assets/pages/filespage/modal_share.js:29-31]()
- **Data Persistence**: Uses `ajax` to interact with backend share endpoints. [public/assets/pages/filespage/modal_share.js:5]()

### Tag Management Modal
The tag modal (`modal_tag.js`) allows users to manage metadata tags for files and folders.

- **Data Flow**: Fetches current tags via `api/metadata` and all available tags via `api/metadata/search`. [public/assets/pages/filespage/modal_tag.js:36-51]()
- **Interaction**: Users can toggle existing tags or create new ones via a form. [public/assets/pages/filespage/modal_tag.js:119-154]()
- **State Synchronization**: Dispatches `filestash::tag` events to update the sidebar and other UI components. [public/assets/pages/filespage/modal_tag.js:88]()

### New Item and Move Dialogs
- **New Item**: Handled by `ctrl_newitem.js`, providing options to create files or folders. It uses a virtual layer to provide instant UI feedback before server confirmation. [public/assets/pages/filespage/ctrl_newitem.js:12-19]()
- **Move Dialog**: `ctrl_move.js` manages file movement across the filesystem. [public/assets/pages/filespage/ctrl_filespage.js:13]()

### Rename and Delete Modals
- **Rename Modal**: `modal_rename.js` provides a dialog for renaming files or folders. It typically takes the current path and a callback for when the rename operation is complete.
- **Delete Modal**: `modal_delete.js` presents a confirmation dialog before deleting files or folders. It handles the actual deletion logic and updates the UI upon success.

### Form Viewer Application
The `application_form.js` component is a specialized viewer for forms defined as JSON. It dynamically renders forms based on a fetched specification and handles saving changes.

```mermaid
graph TD
    A[application_form.js] --> B{Fetch Form Spec}
    B -- cat(getDownloadUrl()) --> C[Parse JSON]
    C --> D{Check ACL for POST}
    D -- "POST allowed" --> E[createForm(formSpec)]
    D -- "POST not allowed" --> F[readOnlyForm(formSpec)]
    E --> G[Render Form]
    F --> G
    G --> H[Monitor Form Changes]
    H -- "Changes detected" --> I[Show Save FAB]
    I -- "FAB Clicked" --> J[mutateForm(formSpec, formState())]
    J --> K[save(formSpec)]
    K --> L[Update UI / Hide FAB]
```
The `application_form.js` component [public/assets/pages/viewerpage/application_form.js:19-148]() is responsible for rendering and managing forms that are themselves files. It fetches a form specification (JSON) using `cat(getDownloadUrl())` [public/assets/pages/viewerpage/application_form.js:50](), parses it, and then dynamically creates the form using `createForm` and `formTmpl` [public/assets/pages/viewerpage/application_form.js:58](). If the user does not have `POST` permissions, the form is rendered as read-only via `readOnlyForm` [public/assets/pages/viewerpage/application_form.js:54, 168-177]().

The component also includes a Floating Action Button (FAB) for saving changes. This FAB's visibility is controlled by monitoring changes in the form state [public/assets/pages/viewerpage/application_form.js:101-126](). When the FAB is clicked, `mutateForm` is used to apply the current form state to the original form specification, and then `save(formSpec)` persists the changes [public/assets/pages/viewerpage/application_form.js:136-138]().

Sources:
- [public/assets/pages/viewerpage/application_form.js:19-148]()
- [public/assets/pages/viewerpage/application_form.js:50]()
- [public/assets/pages/viewerpage/application_form.js:58]()
- [public/assets/pages/viewerpage/application_form.js:54, 168-177]()
- [public/assets/pages/viewerpage/application_form.js:101-126]()
- [public/assets/pages/viewerpage/application_form.js:136-138]()

## Sidebar and Navigation Integration

The sidebar (`sidebar.js`) and breadcrumb (`breadcrumb.js`) interact closely with the modal and form systems to provide context for operations like tagging and renaming.

```mermaid
flowchart TD
    subgraph "Navigation Space"
        B[breadcrumb.js]
        S[sidebar.js]
    end

    subgraph "Action Space"
        MT[modal_tag.js]
        MS[modal_share.js]
        NI[ctrl_newitem.js]
    end

    subgraph "Code Entity Space"
        API_M["api/metadata"]
        API_S["api/share"]
        EV["filestash::tag Event"]
    end

    S -- "Triggers" --> MT
    B -- "Path Context" --> MS
    MT -- "POST" --> API_M
    API_M -- "Dispatches" --> EV
    EV -- "Refreshes" --> S
```

Sources: [public/assets/components/sidebar.js:41-51](), [public/assets/pages/filespage/modal_tag.js:88](), [public/assets/components/breadcrumb.js:132]()

## Styling and Design System

The visual appearance of modals and forms is governed by a modular CSS architecture.

### Design System Layers
Filestash uses specialized styling for different contexts:
- **Admin Forms**: The admin page uses `index.css` for specialized fieldsets and labels to handle complex configuration hierarchies. [public/assets/pages/adminpage/index.css:131-181]()
- **Form Viewer**: `application_form.css` defines the layout and styling for the dynamic form viewer, including responsive adjustments for labels and inputs. [public/assets/pages/viewerpage/application_form.css:1-79]()
- **Input Elements**: `designsystem_input.css` provides base styling for all input and select elements, including focus states and file input buttons. [public/assets/css/designsystem_input.css:1-51]()
- **Sidebar Styling**: `sidebar.css` manages the layout of the navigation and tag panes. [public/assets/components/sidebar.css:12-35]()
- **Tag UI**: `modal_tag.css` defines the appearance of tag chips and their active states. [public/assets/pages/filespage/modal_tag.css:31-47]()

Sources:
- [public/assets/components/modal.js:1-133]()
- [public/assets/components/form.js:1-43]()
- [public/assets/pages/filespage/modal_share.js:1-32]()
- [public/assets/pages/filespage/modal_tag.js:1-156]()
- [public/assets/components/sidebar.js:1-131]()
- [public/assets/components/breadcrumb.js:19-140]()
- [public/assets/pages/adminpage/index.css:131-181]()
- [public/assets/pages/viewerpage/application_form.css:1-79]()
- [public/assets/css/designsystem_input.css:1-51]()

---

# Page: Frontend Core Libraries and i18n

# Frontend Core Libraries and i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/helpers/log.js](public/assets/helpers/log.js)
- [public/assets/index.js](public/assets/index.js)
- [public/assets/lib/ajax.js](public/assets/lib/ajax.js)
- [public/assets/lib/error.d.ts](public/assets/lib/error.d.ts)
- [public/assets/lib/error.js](public/assets/lib/error.js)
- [public/assets/lib/rx.d.ts](public/assets/lib/rx.d.ts)
- [public/assets/locales/index.js](public/assets/locales/index.js)
- [public/assets/locales/no.json](public/assets/locales/no.json)
- [public/assets/pages/connectpage/ctrl_forkme.js](public/assets/pages/connectpage/ctrl_forkme.js)
- [public/assets/pages/connectpage/ctrl_poweredby.js](public/assets/pages/connectpage/ctrl_poweredby.js)
- [public/assets/pages/ctrl_error.js](public/assets/pages/ctrl_error.js)
- [public/assets/pages/filespage/ctrl_move.js](public/assets/pages/filespage/ctrl_move.js)
- [public/assets/pages/viewerpage/application_video/sources.js](public/assets/pages/viewerpage/application_video/sources.js)
- [public/tsconfig.json](public/tsconfig.json)
- [server/plugin/plg_video_transcoder/index.js](server/plugin/plg_video_transcoder/index.js)

</details>



This page documents the core frontend libraries and internationalization (i18n) system used in Filestash. These components provide fundamental functionalities such as reactive programming, AJAX communication, error handling, DOM manipulation, animation, and localization, forming the bedrock of the Filestash single-page application (SPA) framework.

## Reactive Programming with RxJS

Filestash leverages RxJS for reactive programming, enabling a declarative and functional approach to handle asynchronous operations and events. The `public/assets/lib/rx.js` module re-exports and wraps various RxJS operators and observables, providing a consistent interface for reactive patterns throughout the frontend.

The `rxjs` object [public/assets/lib/rx.d.ts:17-65]() provides access to a wide array of RxJS functionalities, including:
*   **Creation Operators**: `of`, `from`, `fromEvent`, `interval`, `timer`, `animationFrames`.
*   **Transformation Operators**: `map`, `mapTo`, `filter`, `mergeMap`, `switchMap`, `concatMap`, `scan`, `toArray`, `pairwise`.
*   **Filtering Operators**: `first`, `distinct`, `distinctUntilChanged`, `skip`, `skipUntil`, `takeUntil`.
*   **Combination Operators**: `combineLatest`, `merge`, `race`, `zip`, `forkJoin`.
*   **Error Handling Operators**: `catchError`, `throwError`, `retry`.
*   **Utility Operators**: `tap`, `delay`, `debounce`, `debounceTime`, `finalize`, `share`, `shareReplay`, `repeat`.
*   **Subjects**: `BehaviorSubject`, `Subject`, `ReplaySubject`.

Beyond standard RxJS, `public/assets/lib/rx.js` also provides helper functions for common UI interactions:
*   `effect(obs)`: Subscribes to an observable, executing its side effects. [public/assets/lib/rx.d.ts:71]()
*   `applyMutation($node, ...keys)`: Returns a `tap` operator that applies mutations to a DOM node's properties or class list. [public/assets/lib/rx.d.ts:73]()
*   `stateMutation($node, attr)`: Manages a DOM node's attribute based on observable values. [public/assets/lib/rx.d.ts:77]()
*   `preventDefault()`: Returns a `tap` operator that calls `event.preventDefault()`. [public/assets/lib/rx.d.ts:79]()
*   `onClick($node, opts)`: Creates an observable from a click event on a node, with an option to prevent default behavior. [public/assets/lib/rx.d.ts:81]()
*   `onLoad($node)`: Handles load events for a node. [public/assets/lib/rx.d.ts:83]()

These helpers simplify common reactive patterns in the UI, such as toggling CSS classes based on observable states [public/assets/pages/ctrl_error.js:54-57]() or handling drag-and-drop events [public/assets/pages/filespage/ctrl_move.js:13-44]().

### RxJS Integration Example: Error Page Details Toggle

The error page uses RxJS to toggle the visibility of error details.

```javascript
// public/assets/pages/ctrl_error.js:54-57
effect(rxjs.fromEvent(qs($page, "button[data-bind=\"details\"]"), "click").pipe(
    rxjs.mapTo(["hidden"]),
    applyMutation(qs($page, "pre"), "classList", "toggle")
));
```
This snippet creates an observable from the click event of the "More details" button. When clicked, it maps the event to an array `["hidden"]` and then uses `applyMutation` to toggle the `hidden` class on the `<pre>` element containing the trace.

Sources:
*   [public/assets/lib/rx.d.ts:1-83]()
*   [public/assets/pages/ctrl_error.js:54-57]()
*   [public/assets/pages/filespage/ctrl_move.js:13-44]()

## AJAX Communication

The `public/assets/lib/ajax.js` module provides a wrapper around RxJS's `ajax` operator for making HTTP requests. It standardizes request headers, handles SDK-specific URL transformations, and processes responses, including error handling.

Key features of `ajax.js`:
*   **Standard Headers**: Automatically sets `X-Requested-With` to `XmlHttpRequest` and `X-Request-ID` with a generated trace ID [public/assets/lib/ajax.js:11-12](). If `window.BEARER_TOKEN` is available, it adds an `Authorization` header [public/assets/lib/ajax.js:13]().
*   **SDK Integration**: If running in SDK mode (`isSDK()`), it modifies URLs and disables `withCredentials` for certain API calls [public/assets/lib/ajax.js:16-19]().
*   **Data URL Handling**: Supports `data:` URLs by parsing them directly without making an HTTP request [public/assets/lib/ajax.js:15]().
*   **JSON Response Processing**: For `responseType: "json"`, it parses the `responseText` and checks for a `"status": "ok"` field, throwing an `AjaxError` if not present [public/assets/lib/ajax.js:28-33]().
*   **Error Handling**: Catches errors from the `ajax` observable and processes them using the `processError` function, which categorizes HTTP errors into specific `AjaxError` instances [public/assets/lib/ajax.js:37-41]().
*   **Page Activity Tracking**: Uses an `activePage` flag to prevent error processing if the page is being unloaded [public/assets/lib/ajax.js:38-40, public/assets/lib/ajax.js:45-48]().

### AJAX Request Flow

```mermaid
graph TD
    A[Call ajax(opts)] --> B{opts.url starts with "data:"?};
    B -- Yes --> C[Parse Data URL];
    B -- No --> D{isSDK() and URL is not /api/config?};
    D -- Yes --> E[Modify URL for SDK, disable withCredentials];
    D -- No --> F[Set default headers: X-Requested-With, X-Request-ID, Authorization (if BEARER_TOKEN)];
    F --> G[Call rxjs.ajax(processedOpts)];
    G --> H[Pipe: map response];
    H -- responseType is "json" --> I[Parse JSON, check "status: ok"];
    I -- "status: ok" is false --> J[Throw AjaxError];
    H -- responseType is not "json" --> K[Return raw response];
    G --> L[Pipe: catchError];
    L --> M{activePage is true?};
    M -- Yes --> N[Call processError(xhr, err)];
    N --> O[Throw specific AjaxError];
    M -- No --> P[Return rxjs.EMPTY];
    C --> Q[Return rxjs.of(parsedData)];
    J --> L;
    O --> End;
    P --> End;
    Q --> End;
    K --> End;
```
**Diagram: AJAX Request Flow**

Sources:
*   [public/assets/lib/ajax.js:1-143]()
*   [public/assets/lib/rx.js:1]()

## Error Handling and Error Page

Filestash defines custom error classes and a dedicated error page to provide a consistent and informative user experience when errors occur.

### Error Classes

The `public/assets/lib/error.js` module defines two primary error classes:
*   `AjaxError`: Extends `Error` and is used for errors originating from AJAX requests. It includes properties for `code`, original error (`errOrig`), and a `traceID` for debugging [public/assets/lib/error.js:1-25]().
*   `ApplicationError`: Extends `Error` and is used for client-side application logic errors. It includes a `debugMsg` property [public/assets/lib/error.js:27-40]().

The `processError` function in `public/assets/lib/ajax.js` [public/assets/lib/ajax.js:76-143]() is responsible for converting raw XMLHttpRequest errors into specific `AjaxError` instances based on HTTP status codes (e.g., 401 Unauthorized, 403 Forbidden, 500 Internal Server Error). It also handles cases like network loss (`NO_INTERNET`) and attempts to extract a meaningful message from the response text.

### Error Page (`ctrl_error.js`)

The `public/assets/pages/ctrl_error.js` module is the controller for the error page. It is responsible for rendering a user-friendly error message and providing options to the user.

Key functionalities:
*   **Error Processing**: The `processError` function [public/assets/pages/ctrl_error.js:71-95]() determines the message and trace information to display based on the type of error (`AjaxError`, `ApplicationError`, or generic `Error`).
*   **Dynamic Content**: The page displays a localized "Oops!" message, a localized error message, and a "More details" button to reveal the error trace [public/assets/pages/ctrl_error.js:39-45]().
*   **Navigation**: It provides a "Reload" button [public/assets/pages/ctrl_error.js:44]() and a "Home" link [public/assets/pages/ctrl_error.js:34-37](). The "Home" link's target is dynamically calculated by `calculateBacklink` [public/assets/pages/ctrl_error.js:162-177]() to navigate to the parent folder or root depending on the current URL.
*   **Authentication Redirect**: If an `AjaxError` with status 401 (Unauthorized) occurs, the "Reload" button redirects to the login page, preserving the current URL as a `next` parameter [public/assets/pages/ctrl_error.js:23-29, public/assets/pages/ctrl_error.js:64]().
*   **Trace Formatting**: The `formatTrace` function [public/assets/pages/ctrl_error.js:97-105]() sanitizes and formats the error stack trace for display, highlighting vendor library lines with reduced opacity.
*   **Reporting**: The `report` function in `public/assets/helpers/log.js` [public/assets/helpers/log.js:4-15]() can be used to send error details to the server for logging and analysis.

```mermaid
graph TD
    A[Error Occurs] --> B{Error Type?};
    B -- AjaxError --> C[Extract message, code, traceID];
    B -- ApplicationError --> D[Extract message, debugMsg];
    B -- Other Error --> E[Default message "Internal Error", generic trace];
    C --> F[Call processError(err)];
    D --> F;
    E --> F;
    F --> G[Render Error Page (ctrl_error.js)];
    G --> H[Display Localized "Oops!" and Error Message];
    G --> I[Display "More details" button];
    I -- Click --> J[Toggle visibility of formatted trace];
    G --> K[Display "Reload" button];
    K -- Click and 401 AjaxError --> L[Navigate to /login?next=current_url];
    K -- Click and other error --> M[Reload current page];
    G --> N[Display "Home" link];
    N -- Click --> O[Navigate to calculated backlink];
```
**Diagram: Error Handling and Error Page Flow**

Sources:
*   [public/assets/lib/error.js:1-40]()
*   [public/assets/lib/error.d.ts:1-14]()
*   [public/assets/lib/ajax.js:76-143]()
*   [public/assets/pages/ctrl_error.js:1-177]()
*   [public/assets/helpers/log.js:4-15]()

## Assertions (`assert.js`)

While not explicitly provided in the file contents, the presence of `assertArgs` in `public/assets/index.js` [public/assets/index.js:30]() suggests a pattern of using assertion functions for input validation. This typically involves a module like `assert.js` that provides functions to check conditions and throw errors if they are not met, aiding in development and debugging by catching invalid states early.

Example of an assertion:
```javascript
// public/assets/index.js:30-33
function assertArgs(module, $app) {
    if (typeof module.default !== "function") throw new TypeError("Unsupported module - see the SDK documentation");
    else if (!($app instanceof Node)) throw new TypeError("Invalid node - see the SDK documentation");
}
```
This `assertArgs` function ensures that the `module` passed to the `render` function has a `default` export that is a function, and that `$app` is a valid DOM `Node`.

Sources:
*   [public/assets/index.js:30-33]()

## Animations (`animate.js`)

The `public/assets/lib/animate.js` module (implied by `import { transition } from "../../lib/animate.js";` [public/assets/pages/connectpage/ctrl_poweredby.js:3]()) provides utilities for UI animations. The `transition` function is used to apply CSS transitions to elements, often for fade-in/fade-out effects or other visual changes.

Example usage:
```javascript
// public/assets/pages/connectpage/ctrl_poweredby.js:14-39
render(transition(createElement(`
    <div class="component_poweredbyfilestash">
        ${t("Powered by")} <strong><a href="https://www.filestash.app">Filestash</a></strong>
        <style>
            /* ... CSS for transition ... */
        </style>
    </div>
`)));
```
Here, `transition` wraps the `createElement` call, indicating that the newly created element will be animated when rendered. This helps in creating a smoother and more engaging user interface.

Sources:
*   [public/assets/pages/connectpage/ctrl_poweredby.js:3]()
*   [public/assets/pages/connectpage/ctrl_poweredby.js:14-39]()

## DOM and Loader Helpers

Filestash includes several utility functions for DOM manipulation and dynamic loading of resources.

*   **DOM Helpers (`public/assets/lib/dom.js`)**:
    *   `qs`: A shorthand for `document.querySelector`.
    *   `safe`: A function to sanitize HTML strings, preventing XSS attacks.
*   **Loader Helpers (`public/assets/helpers/loader.js`)**:
    *   `loadCSS`: Dynamically loads CSS files into the document. This is used, for example, to load the main design system CSS [public/assets/index.js:38]().

These helpers streamline common tasks, making DOM interaction safer and more efficient, and enabling modular loading of styles.

Sources:
*   [public/assets/pages/ctrl_error.js:5]()
*   [public/assets/index.js:23]()
*   [public/assets/index.js:38]()

## Polyfills

While not explicitly detailed in the provided files, a modern web application like Filestash often relies on polyfills to ensure compatibility across different browsers, especially for older environments. Polyfills typically provide implementations of newer JavaScript features (e.g., `Promise`, `fetch`, `Array.prototype.includes`) for browsers that do not natively support them. These are usually loaded early in the application's bootstrap process.

## TypeScript `.d.ts` Typing Setup

Filestash uses TypeScript for type checking, even though the primary frontend codebase is in JavaScript. This is achieved through `.d.ts` declaration files, which provide type information for JavaScript modules.

The `public/tsconfig.json` file [public/tsconfig.json:1-48]() configures the TypeScript compiler for the frontend:
*   `allowJs: true`, `checkJs: true`: Enables TypeScript to type-check JavaScript files. [public/tsconfig.json:3, public/tsconfig.json:7]()
*   `noEmit: true`: Prevents TypeScript from emitting JavaScript output, as it's only used for type checking. [public/tsconfig.json:11]()
*   `strict` mode: A comprehensive set of strict type-checking options are enabled, including `alwaysStrict`, `exactOptionalPropertyTypes`, `noImplicitReturns`, `noImplicitThis`, `strictNullChecks`, etc. [public/tsconfig.json:6-25]()
*   `lib`: Specifies the built-in library files to be included in the compilation, such as `dom`, `dom.iterable`, and `es2022`. [public/tsconfig.json:26-30]()
*   `module: "es2022"`, `moduleResolution: "bundler"`, `target: "es2022"`: Configures module system and target JavaScript version. [public/tsconfig.json:31-33]()
*   `include`: Specifies which files to include for type checking, such as boot scripts, page controllers, and `global.d.ts`. [public/tsconfig.json:36-40]()
*   `exclude`: Specifies files to exclude from type checking, like test files and build artifacts. [public/tsconfig.json:41-47]()

An example of a declaration file is `public/assets/lib/rx.d.ts` [public/assets/lib/rx.d.ts:1-83](), which provides type definitions for the `rxjs` object and custom helper functions in `public/assets/lib/rx.js`. This allows developers to benefit from autocompletion, type safety, and early error detection in their JavaScript code.

Sources:
*   [public/tsconfig.json:1-48]()
*   [public/assets/lib/rx.d.ts:1-83]()

## Locales and i18n System

Filestash implements an internationalization (i18n) system to support multiple languages. The core of this system resides in `public/assets/locales/index.js`.

### Translation Function (`t`)

The `t` function [public/assets/locales/index.js:7-21]() is the primary interface for retrieving translated strings.
*   It takes a string (`str`) as input, which serves as the default text and a basis for the translation key.
*   It converts the input string into a standardized key format (e.g., "Hello World" becomes "HELLO_WORLD") [public/assets/locales/index.js:8-11]().
*   It looks up the translated value in the `LNG` object, which holds the loaded locale data [public/assets/locales/index.js:13-15]().
*   If a translation is not found, it falls back to the original string.
*   It supports basic string replacement using `{{VALUE}}` placeholders [public/assets/locales/index.js:18-20]().
*   The `reformat` function [public/assets/locales/index.js:57-62]() handles capitalization based on the initial string.

### Initialization (`init`)

The `init` function [public/assets/locales/index.js:23-55]() is responsible for loading the appropriate language file:
*   It determines the user's preferred language from `navigator.language` [public/assets/locales/index.js:24-41]().
*   It constructs the URL for the corresponding JSON locale file (e.g., `no.json` for Norwegian) [public/assets/locales/index.js:46]().
*   It uses the `ajax` utility to fetch the JSON file [public/assets/locales/index.js:45-47]().
*   Upon successful download, it parses the JSON response and populates the `LNG` object [public/assets/locales/index.js:47-51]().
*   If the selected language is English (`en`), it resolves immediately without fetching a file, as English is the default. [public/assets/locales/index.js:42-44]()

### Locale File Structure

Locale files, such as `public/assets/locales/no.json` [public/assets/locales/no.json:1-130](), are simple JSON objects where keys are the standardized uppercase strings and values are their translations.

```json
// public/assets/locales/no.json:48-48
{
    "HOME": "Hjem",
    "OOPS": "Oops!",
    "MORE_DETAILS": "Mer informasjon",
    "POWERED_BY": "Drevet av",
    "A_FILE_NAMED_{{VALUE}}_WAS_CREATED": "En fil med navn \"{{VALUE}}\" ble opprettet"
}
```

```mermaid
graph TD
    A[Application Starts] --> B[Call locales.init()];
    B --> C{navigator.language?};
    C -- "en" --> D[Resolve immediately (English is default)];
    C -- Other Language (e.g., "no") --> E[Construct URL for locale file (e.g., /locales/no.json)];
    E --> F[Call ajax() to fetch locale file];
    F --> G{AJAX Response?};
    G -- Success (JSON) --> H[Parse JSON response];
    H --> I[Populate LNG object with translations];
    I --> J[locales.init() resolves];
    G -- Failure --> K[Throw Error];
    J --> L[Application uses t() for translations];
    L --> M[t(str, replacement) called];
    M --> N[Standardize str to KEY (e.g., "Home" -> "HOME")];
    N --> O{KEY in LNG?};
    O -- Yes --> P[Return LNG[KEY] with replacements];
    O -- No --> Q[Return original str with replacements];
```
**Diagram: i18n System Flow**

Sources:
*   [public/assets/locales/index.js:1-55]()
*   [public/assets/locales/no.json:1-130]()
*   [public/assets/pages/ctrl_error.js:6]()
*   [public/assets/pages/connectpage/ctrl_poweredby.js:4]()

---

# Page: Advanced Features and Integrations

# Advanced Features and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/main.go](cmd/main.go)
- [server/pkg/sdk/auth.go](server/pkg/sdk/auth.go)
- [server/pkg/sdk/files.go](server/pkg/sdk/files.go)
- [server/pkg/sdk/index.go](server/pkg/sdk/index.go)
- [server/pkg/sdk/token.go](server/pkg/sdk/token.go)
- [server/pkg/sdk/utils.go](server/pkg/sdk/utils.go)
- [server/plugin/plg_handler_mcp/README.md](server/plugin/plg_handler_mcp/README.md)
- [server/plugin/plg_handler_mcp/config/config.go](server/plugin/plg_handler_mcp/config/config.go)
- [server/plugin/plg_handler_mcp/handler.go](server/plugin/plg_handler_mcp/handler.go)
- [server/plugin/plg_handler_mcp/handler_auth.go](server/plugin/plg_handler_mcp/handler_auth.go)
- [server/plugin/plg_handler_mcp/handler_state.go](server/plugin/plg_handler_mcp/handler_state.go)
- [server/plugin/plg_handler_mcp/impl/completion.go](server/plugin/plg_handler_mcp/impl/completion.go)
- [server/plugin/plg_handler_mcp/impl/prompts.go](server/plugin/plg_handler_mcp/impl/prompts.go)
- [server/plugin/plg_handler_mcp/impl/prompts_fs.go](server/plugin/plg_handler_mcp/impl/prompts_fs.go)
- [server/plugin/plg_handler_mcp/index.go](server/plugin/plg_handler_mcp/index.go)
- [server/plugin/plg_handler_mcp/utils/cors.go](server/plugin/plg_handler_mcp/utils/cors.go)

</details>





Filestash provides advanced capabilities that extend its utility beyond a standard file manager. These include an AI-ready gateway using the Model Context Protocol (MCP), a Go-based SDK for programmatic storage manipulation, embeddable web components for third-party integrations, and a modular sidebar widget system.

### AI and Developer Integration Map

The following diagram illustrates how advanced features bridge the gap between high-level user requirements and the underlying code entities.

**AI and SDK Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AI Agent (ChatGPT/Claude)"]
        B["Custom Go Application"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["plg_handler_mcp"]
        D["sdk.Filestash (Go Client)"]
        E["IBackend Interface"]
        F["sseHandler"]
        G["JSON-RPC Dispatcher"]
    end

    A -- "Model Context Protocol" --> C
    C -- "sseHandler" --> F
    F -- "messageHandler" --> G
    G -- "ExecResourceRead / tool.Run" --> E

    B -- "NewClient()" --> D
    D -- "request()" --> E
```
Sources: [server/plugin/plg_handler_mcp/handler.go:21-36](), [server/plugin/plg_handler_mcp/index.go:23-43]()

---

## MCP AI Gateway

The Model Context Protocol (MCP) plugin (`plg_handler_mcp`) acts as a standardized interface for AI agents to interact with any storage backend configured in Filestash [server/plugin/plg_handler_mcp/README.md:1-1](). It exposes storage as a set of tools, resources, and prompts that agents like ChatGPT or Claude can consume.

- **Authentication**: Implements a full OAuth2-compatible flow including authorization endpoints [server/plugin/plg_handler_mcp/handler_auth.go:27-55](), token exchange [server/plugin/plg_handler_mcp/handler_auth.go:88-107](), and dynamic client registration [server/plugin/plg_handler_mcp/handler_auth.go:109-136]().
- **Protocol**: Implements the JSON-RPC 2.0 protocol over Server-Sent Events (SSE) [server/plugin/plg_handler_mcp/handler.go:38-68](). It maintains stateful sessions via `userSession` structs [server/plugin/plg_handler_mcp/handler_state.go:10-15]().
- **Capabilities**:
    - **Tools**: Operations like `ls`, `cat`, and `save` are registered and exposed to the agent [server/plugin/plg_handler_mcp/handler.go:156-160]().
    - **Resources**: Direct access to file contents and metadata through `resources/read` [server/plugin/plg_handler_mcp/handler.go:107-134]().
    - **Prompts**: Pre-defined templates (e.g., `ls`, `cat`, `pwd`, `cd`, `save`) to guide AI interactions with the filesystem [server/plugin/plg_handler_mcp/impl/prompts_fs.go:10-148]().

For details, see [MCP AI Gateway](#8.1).

Sources: [server/plugin/plg_handler_mcp/handler.go:85-180](), [server/plugin/plg_handler_mcp/index.go:23-43](), [server/plugin/plg_handler_mcp/handler_auth.go:19-25](), [server/plugin/plg_handler_mcp/handler_state.go:10-15]()

---

## Embeddable Components and SDK

Filestash offers multiple ways to integrate its functionality into external applications, ranging from frontend UI components to backend Go libraries.

### Web Components
Filestash provides custom HTML elements that allow developers to embed specific file viewers into any webpage using iFrames and Shadow DOM. These components use a `loader_wasm.js` to initialize the runtime environment and a `bundler_init.js` to resolve dependencies.

- `filestash-table`: Embeds a spreadsheet/table viewer.
- `filestash-image`: Embeds an image viewer.
- `filestash-map`: Embeds a map viewer.

### Go SDK
The `sdk` package provides a programmatic way to interact with Filestash instances. The `sdk.Filestash` struct [server/pkg/sdk/index.go:11-19]() represents a client connection. A new client can be initialized using `sdk.NewClient()` [server/pkg/sdk/index.go:21-33](). Authentication is handled by `sdk.Authenticate()` [server/pkg/sdk/auth.go:13-46]() or by generating a token with `sdk.NewToken()` [server/pkg/sdk/token.go:13-49](). The SDK supports file operations such as `Ls` [server/pkg/sdk/files.go:15-39](), `Stat` [server/pkg/sdk/files.go:41-66](), `Cat` [server/pkg/sdk/files.go:69-72](), `Rm` [server/pkg/sdk/files.go:74-80](), `Mkdir` [server/pkg/sdk/files.go:82-88](), `Mv` [server/pkg/sdk/files.go:90-96](), and `Save` [server/pkg/sdk/files.go:98-104](). Requests are processed through a pipeline that includes tracing via `tracer.Inject` [server/pkg/sdk/utils.go:28]() and error mapping [server/pkg/sdk/utils.go:36-43](). The `cmd/main.go` file serves as the CLI entrypoint for the Filestash application [cmd/main.go:22-24]().

For details, see [Embeddable Components and SDK](#8.2).

Sources: [server/pkg/sdk/index.go:11-19](), [server/pkg/sdk/index.go:21-33](), [server/pkg/sdk/auth.go:13-46](), [server/pkg/sdk/token.go:13-49](), [server/pkg/sdk/files.go:15-39](), [server/pkg/sdk/files.go:41-66](), [server/pkg/sdk/files.go:69-72](), [server/pkg/sdk/files.go:74-80](), [server/pkg/sdk/files.go:82-88](), [server/pkg/sdk/files.go:90-96](), [server/pkg/sdk/files.go:98-104](), [server/pkg/sdk/utils.go:28](), [server/pkg/sdk/utils.go:36-43](), [cmd/main.go:22-24]()

---

## Sidebar Widgets

The sidebar widget system allows for contextual information and interactive tools to be displayed alongside the file browser. These widgets are implemented as plugins that hook into the frontend UI.

**Widget Interaction Flow**
```mermaid
graph LR
    subgraph "Frontend UI"
        UI["Sidebar Container"]
        W1["plg_widget_chat"]
        W2["plg_widget_description"]
        W3["plg_widget_terminal"]
    end

    subgraph "Backend Hooks"
        H1["Hooks.Register.HttpEndpoint"]
        H2["IBackend.Middleware"]
    end

    UI --> W1
    UI --> W2
    UI --> W3
    W1 -- "API Requests" --> H1
    W3 -- "WebSocket" --> H2
```
Sources: [server/plugin/plg_handler_mcp/index.go:23-26]()

- **Productivity**: Widgets for "Favourites" and "Recent Files" provide quick navigation.
- **Collaboration**: The "Chat" and "Description" widgets allow for file-centric metadata and communication.
- **Security**: The PGP encryption widget handles client-side cryptographic operations.
- **Advanced**: The terminal console widget provides a command-line interface directly in the browser for supported backends (like SFTP/SSH).
- **Specialized Editors**: Features like `orgmode.js` extend the editor's capability with Emacs-style organization tools, including folding and checkbox toggling.

For details, see [Sidebar Widgets](#8.3).

Sources: [server/plugin/plg_handler_mcp/index.go:23-43]()

---

## Server Starters, Network and Security

Filestash uses server starter plugins to abstract the underlying network listener logic. This allows the application to support diverse networking environments including standard HTTP/S, HTTP/2, and even Tor hidden services. The `Hooks.Get.Starter()` function [cmd/main.go:32]() retrieves the active starter plugin, which then handles the server's lifecycle with signal handling [cmd/main.go:47]().

For details, see [Server Starters, Network and Security](#8.4).

Sources: [cmd/main.go:32](), [cmd/main.go:47]()

---

# Page: MCP AI Gateway

# MCP AI Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/plugin/plg_handler_mcp/README.md](server/plugin/plg_handler_mcp/README.md)
- [server/plugin/plg_handler_mcp/config/config.go](server/plugin/plg_handler_mcp/config/config.go)
- [server/plugin/plg_handler_mcp/handler.go](server/plugin/plg_handler_mcp/handler.go)
- [server/plugin/plg_handler_mcp/handler_auth.go](server/plugin/plg_handler_mcp/handler_auth.go)
- [server/plugin/plg_handler_mcp/handler_state.go](server/plugin/plg_handler_mcp/handler_state.go)
- [server/plugin/plg_handler_mcp/impl/completion.go](server/plugin/plg_handler_mcp/impl/completion.go)
- [server/plugin/plg_handler_mcp/impl/prompts.go](server/plugin/plg_handler_mcp/impl/prompts.go)
- [server/plugin/plg_handler_mcp/impl/prompts_fs.go](server/plugin/plg_handler_mcp/impl/prompts_fs.go)
- [server/plugin/plg_handler_mcp/impl/public/file-list.html](server/plugin/plg_handler_mcp/impl/public/file-list.html)
- [server/plugin/plg_handler_mcp/impl/resources.go](server/plugin/plg_handler_mcp/impl/resources.go)
- [server/plugin/plg_handler_mcp/impl/tools.go](server/plugin/plg_handler_mcp/impl/tools.go)
- [server/plugin/plg_handler_mcp/impl/tools_fs.go](server/plugin/plg_handler_mcp/impl/tools_fs.go)
- [server/plugin/plg_handler_mcp/index.go](server/plugin/plg_handler_mcp/index.go)
- [server/plugin/plg_handler_mcp/types/mcp_completion.go](server/plugin/plg_handler_mcp/types/mcp_completion.go)
- [server/plugin/plg_handler_mcp/types/mcp_init.go](server/plugin/plg_handler_mcp/types/mcp_init.go)
- [server/plugin/plg_handler_mcp/types/mcp_prompts.go](server/plugin/plg_handler_mcp/types/mcp_prompts.go)
- [server/plugin/plg_handler_mcp/types/mcp_resources.go](server/plugin/plg_handler_mcp/types/mcp_resources.go)
- [server/plugin/plg_handler_mcp/types/mcp_tools.go](server/plugin/plg_handler_mcp/types/mcp_tools.go)
- [server/plugin/plg_handler_mcp/utils/cors.go](server/plugin/plg_handler_mcp/utils/cors.go)

</details>



The Model Context Protocol (MCP) gateway in Filestash acts as a standardized interface for AI agents (such as ChatGPT, Claude, or local LLMs) to interact with remote storage backends [server/plugin/plg_handler_mcp/README.md:1-1](). By exposing Filestash's unified storage abstraction through MCP, AI agents can perform file operations like listing directories, reading file contents, and moving files across any protocol Filestash supports (S3, FTP, SFTP, WebDAV, SMB, etc.) [server/plugin/plg_handler_mcp/README.md:1-1]().

## Architecture Overview

The MCP implementation is structured as a Filestash plugin (`plg_handler_mcp`) that implements a JSON-RPC 2.0 interface over Server-Sent Events (SSE) [server/plugin/plg_handler_mcp/handler.go:62-67]().

### Request Flow and Session Management

The gateway maintains stateful sessions for AI agents using a `sync.Map` of `UserSession` objects [server/plugin/plg_handler_mcp/index.go:14-16](). Each session tracks the user's authentication token, current working directory, and a communication channel for asynchronous JSON-RPC messages [server/plugin/plg_handler_mcp/handler_state.go:23-35]().

**Data Flow: AI Agent to Filestash Backend**

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `sseHandler` | Establishes a persistent connection and assigns a `sessionId` [server/plugin/plg_handler_mcp/handler.go:38-67](). |
| 2 | `messageHandler` | Receives POST requests from the agent and routes them to the session channel [server/plugin/plg_handler_mcp/handler.go:21-36](). |
| 3 | `JSONRPCRequest` | The request is decoded and processed based on the `Method` (e.g., `tools/call`) [server/plugin/plg_handler_mcp/handler.go:85-180](). |
| 4 | `Tool.Run` | The specific tool implementation executes against the `IBackend` [server/plugin/plg_handler_mcp/impl/tools_fs.go:34-233](). |

**Sequence Diagram: MCP Communication Flow**

Title: "MCP Communication Flow"
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant H as "plg_handler_mcp.Server"
    participant S as "UserSession (Chan)"
    participant B as "Storage Backend (IBackend)"

    Agent->>H: "GET /sse (with Bearer Token)"
    H-->>Agent: "event: endpoint (data: /messages?sessionId=...)"
    Agent->>H: "POST /messages (JSON-RPC: tools/call 'ls')"
    H->>S: "Push JSONRPCRequest to Chan"
    S->>H: "Process Request"
    H->>B: "Call Backend.Ls(path)"
    B-->>H: "File List"
    H-->>Agent: "SSE event: message (ToolResponse)"
```
Sources: [server/plugin/plg_handler_mcp/handler.go:38-102](), [server/plugin/plg_handler_mcp/handler.go:160-174](), [server/plugin/plg_handler_mcp/handler_state.go:23-35]()

## Authentication and OAuth2

The MCP gateway implements an OAuth2-compatible flow to allow AI agents to securely access user storage [server/plugin/plg_handler_mcp/handler_auth.go:27-44]().

1.  **Discovery**: Agents query `.well-known/oauth-authorization-server` to find endpoints [server/plugin/plg_handler_mcp/handler_auth.go:27-44]().
2.  **Authorization**: The `AuthorizeHandler` redirects users to the Filestash login page, passing a callback URL [server/plugin/plg_handler_mcp/handler_auth.go:66-86]().
3.  **Token Exchange**: After login, the `CallbackHandler` generates an encrypted code using `KEY_FOR_CODE` [server/plugin/plg_handler_mcp/handler_auth.go:138-155](). The agent exchanges this for an `access_token` via the `TokenHandler` [server/plugin/plg_handler_mcp/handler_auth.go:88-107]().
4.  **Resource Access**: The `access_token` is a Bearer token used in the SSE connection header [server/plugin/plg_handler_mcp/handler.go:39-53]().

Sources: [server/plugin/plg_handler_mcp/handler_auth.go:27-155](), [server/plugin/plg_handler_mcp/handler.go:39-53]()

## Tools, Resources, and Prompts

The gateway exposes storage functionality through three MCP primitives:

### 1. Tools
Tools are executable functions that the AI can invoke. Most are modeled after Unix filesystem commands [server/plugin/plg_handler_mcp/impl/tools_fs.go:21-233]().

| Tool | Function | Source |
| :--- | :--- | :--- |
| `ls` | List files and directories | [server/plugin/plg_handler_mcp/impl/tools_fs.go:21-45]() |
| `cat` | Read file content | [server/plugin/plg_handler_mcp/impl/tools_fs.go:64-83]() |
| `pwd` / `cd` | Manage working directory state | [server/plugin/plg_handler_mcp/impl/tools_fs.go:85-120]() |
| `mkdir` / `touch` | Create directories/files | [server/plugin/plg_handler_mcp/impl/tools_fs.go:147-187]() |
| `mv` / `rm` | Move/Rename or Delete files | [server/plugin/plg_handler_mcp/impl/tools_fs.go:122-145](), [server/plugin/plg_handler_mcp/impl/tools_fs.go:189-208]() |
| `save` | Write/Overwrite file content | [server/plugin/plg_handler_mcp/impl/tools_fs.go:210-233]() |

### 2. Resources
Resources provide static or dynamic data to the agent. A notable resource is the `ui://widget/render-ls.html`, which allows AI agents (like ChatGPT) to render a visual file browser widget directly in their interface using an embedded HTML template [server/plugin/plg_handler_mcp/impl/tools_fs.go:47-62]().

### 3. Prompts
Prompts are predefined templates that guide the AI on how to use the available tools [server/plugin/plg_handler_mcp/impl/prompts_fs.go:8-149](). For example, the `ls` prompt tells the AI to "call ls(path)" to satisfy a user request for directory contents [server/plugin/plg_handler_mcp/impl/prompts_fs.go:10-36]().

**Entity Mapping: MCP Interface to Code Implementation**

Title: "MCP Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'List my files'"]
        AgentLogic["AI Agent Reasoning"]
    end

    subgraph "MCP Interface"
        MCP_Tool["MCP Tool: ls"]
        MCP_Prompt["MCP Prompt: ls"]
    end

    subgraph "Code Entity Space"
        RegisterTool["impl.RegisterTool()"]
        ToolFSLs["impl.ToolFSLs()"]
        GetBackend["utils.getBackend()"]
        IBackend["common.IBackend"]
    end

    UserQuery --> AgentLogic
    AgentLogic --> MCP_Prompt
    MCP_Prompt --> MCP_Tool
    MCP_Tool --> RegisterTool
    RegisterTool --> ToolFSLs
    ToolFSLs --> GetBackend
    GetBackend --> IBackend
```
Sources: [server/plugin/plg_handler_mcp/impl/tools_fs.go:21-45](), [server/plugin/plg_handler_mcp/impl/prompts_fs.go:10-36](), [server/plugin/plg_handler_mcp/handler.go:72-83]()

## Configuration and CORS

The MCP gateway is disabled by default. It is controlled via the Filestash configuration system under the `features.mcp.enable` key [server/plugin/plg_handler_mcp/config/config.go:7-19]().

When enabled, the plugin registers several HTTP endpoints on the main router using `WithCORS` middleware to allow cross-origin requests from AI providers [server/plugin/plg_handler_mcp/index.go:23-43](), [server/plugin/plg_handler_mcp/utils/cors.go:9-19]():
- `/sse`: The main SSE connection point [server/plugin/plg_handler_mcp/index.go:29]().
- `/messages`: The endpoint for sending JSON-RPC requests [server/plugin/plg_handler_mcp/index.go:30]().
- `/mcp/authorize`, `/mcp/token`, `/mcp/register`: OAuth2 flow endpoints [server/plugin/plg_handler_mcp/index.go:35-39]().

Sources: [server/plugin/plg_handler_mcp/config/config.go:7-19](), [server/plugin/plg_handler_mcp/index.go:23-43](), [server/plugin/plg_handler_mcp/utils/cors.go:9-19]()

---

# Page: Embeddable Components and SDK

# Embeddable Components and SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/main.go](cmd/main.go)
- [public/assets/boot/bundler_complete.js](public/assets/boot/bundler_complete.js)
- [public/assets/boot/bundler_init.js](public/assets/boot/bundler_init.js)
- [public/assets/embed/filestash-image.js](public/assets/embed/filestash-image.js)
- [public/assets/embed/filestash-map.js](public/assets/embed/filestash-map.js)
- [public/assets/embed/filestash-table.js](public/assets/embed/filestash-table.js)
- [public/assets/helpers/loader_wasm.js](public/assets/helpers/loader_wasm.js)
- [public/assets/model/plugin.js](public/assets/model/plugin.js)
- [public/assets/pages/viewerpage/application_editor/orgmode.js](public/assets/pages/viewerpage/application_editor/orgmode.js)
- [public/package.json](public/package.json)
- [server/pkg/sdk/auth.go](server/pkg/sdk/auth.go)
- [server/pkg/sdk/files.go](server/pkg/sdk/files.go)
- [server/pkg/sdk/index.go](server/pkg/sdk/index.go)
- [server/pkg/sdk/token.go](server/pkg/sdk/token.go)
- [server/pkg/sdk/utils.go](server/pkg/sdk/utils.go)

</details>



Filestash provides two primary methods for programmatic and external integration: a set of **Embeddable Web Components** for frontend integration and a **Go SDK** for backend automation and distributed systems integration. These tools allow developers to leverage Filestash's file viewing, editing, and management capabilities within their own applications.

## Embeddable Web Components

Filestash exposes custom HTML elements (Web Components) that encapsulate complex file viewers within an isolated `iframe` using Shadow DOM [public/assets/embed/filestash-table.js:4-9](). These components allow developers to embed Filestash's UI for specific file types (tables, images, maps) by simply providing a source URL and a filename.

### Component Architecture

Each component follows a standard lifecycle:
1.  **Initialization**: Creates a shadow root and an `iframe` with strict sandbox attributes (`allow-scripts`, `allow-forms`, `allow-same-origin`) [public/assets/embed/filestash-table.js:6-9]().
2.  **Bootstrapping**: The `iframe`'s `srcdoc` contains a minimal HTML loader that fetches the Filestash configuration and initializes the frontend bundler [public/assets/embed/filestash-table.js:41-93]().
3.  **Rendering**: It dynamically imports the Filestash application core and specific viewer pages (e.g., `application_table.js`) to render the content [public/assets/embed/filestash-table.js:95-105]().
4.  **Reactivity**: Listens for attribute changes on `src` and `name` to refresh the content via `postMessage` [public/assets/embed/filestash-table.js:18-29]().

### WASM Loader Integration

For components requiring heavy client-side processing (like certain file conversions or complex parsers), Filestash utilizes a WASM loader (`loader_wasm.js`). This loader manages the WebAssembly lifecycle, including:
- **Streaming Instantiation**: Uses `WebAssembly.instantiateStreaming` to load modules [public/assets/helpers/loader_wasm.js:17-28]().
- **WASI & Syscall Emulation**: Provides a shim for standard syscalls like `fcntl64`, `ioctl`, and `newfstatat` to allow Go/C code to run in the browser [public/assets/helpers/loader_wasm.js:80-122]().
- **Virtual Filesystem (VFS)**: Implements a basic in-memory filesystem for WASM modules to read and write data via file descriptors [public/assets/helpers/loader_wasm.js:35-67]().

### Available Components

| Tag | Purpose | Implementation File |
| :--- | :--- | :--- |
| `<filestash-table>` | CSV/Spreadsheet viewer and editor | [public/assets/embed/filestash-table.js:123]() |
| `<filestash-image>` | Image viewer with zoom/pan | [public/assets/embed/filestash-image.js:125]() |
| `<filestash-map>` | GPX/KML map visualizer | [public/assets/embed/filestash-map.js:124]() |

**Sources:** [public/assets/embed/filestash-table.js:1-123](), [public/assets/helpers/loader_wasm.js:1-190](), [public/assets/boot/bundler_init.js:1-43](), [public/assets/embed/filestash-image.js:1-125](), [public/assets/embed/filestash-map.js:1-124]()

---

## Go SDK

The Go SDK (`server/pkg/sdk`) provides a programmatic interface to interact with the Filestash backend. It handles authentication, session management, tracing, and file operations.

### The Filestash Client

The core entity is the `Filestash` struct, which maintains the state for API requests and holds a reference to a `TraceContext` for distributed tracing [server/pkg/sdk/index.go:11-19]().

```go
type Filestash struct {
    Token    string
    URL      string
    Insecure bool
    Storage  string
    Client   *http.Client
    Trace    tracer.TraceContext
    onDone   func(error) error
}
```
The `NewClient()` function initializes a new `Filestash` client, setting the base URL to the local Filestash instance and configuring the HTTP client, potentially with insecure TLS settings for local development [server/pkg/sdk/index.go:21-33]().

### Authentication and Session Management

The SDK supports establishing sessions through:
1.  **Direct Authentication**: `Authenticate(user, password, storage)` performs a POST to `/api/session/auth/`, extracts the `auth` cookie, and stores it as the Bearer token [server/pkg/sdk/auth.go:13-46]().
2.  **Token Generation**: `NewToken(storage, path, formData)` programmatically generates an encrypted session token using `SECRET_KEY_DERIVATE_FOR_USER`. This is often used for creating restricted-access links or pre-authenticated sessions. The `formData` is mapped using `middleware.attribute_mapping.params` configuration and then encrypted [server/pkg/sdk/token.go:13-49]().

### File Operations

The SDK maps standard file system operations to Filestash API endpoints:

| SDK Method | API Endpoint | Description |
| :--- | :--- | :--- |
| `Ls(path)` | `GET /api/files/ls` | Lists directory contents [server/pkg/sdk/files.go:15-39]() |
| `Stat(path)` | `HEAD /api/files/cat` | Retrieves file metadata via headers [server/pkg/sdk/files.go:41-67]() |
| `Cat(path)` | `GET /api/files/cat` | Streams file content [server/pkg/sdk/files.go:69-72]() |
| `Save(path, body)` | `POST /api/files/cat` | Uploads/Overwrites file content [server/pkg/sdk/files.go:98-104]() |
| `Rm(path)` | `POST /api/files/rm` | Deletes a file or directory [server/pkg/sdk/files.go:74-80]() |
| `Mkdir(path)` | `POST /api/files/mkdir` | Creates a new directory [server/pkg/sdk/files.go:82-88]() |
| `Mv(from, to)` | `POST /api/files/mv` | Renames or moves a file [server/pkg/sdk/files.go:90-96]() |

### Implementation Detail: Request Pipeline

All SDK methods utilize a private `request` helper. This helper manages the lifecycle of an HTTP request, including:
- **Tracing**: Injects trace context into request headers using `tracer.Inject` [server/pkg/sdk/utils.go:28]().
- **Authorization**: Sets the `Authorization: Bearer <token>` header [server/pkg/sdk/utils.go:23]().
- **Error Mapping**: Converts HTTP status codes (401, 403, 404) into internal Filestash errors like `ErrPermissionDenied` or `ErrNotFound` [server/pkg/sdk/utils.go:31-41]().
- **Response Unmarshalling**: The `unmarshalResults` method handles parsing the standard JSON API response format, extracting the `results` field and checking the `status` [server/pkg/sdk/utils.go:48-64]().

**SDK to Backend Entity Mapping**
```mermaid
graph TD
    subgraph "SDK Code (server/pkg/sdk)"
        FS["Filestash Client Struct"]
        LS["Ls() Method"]
        STAT["Stat() Method"]
        CAT["Cat() Method"]
        SAVE["Save() Method"]
        RM["Rm() Method"]
        MKDIR["Mkdir() Method"]
        MV["Mv() Method"]
        REQ["request() Helper"]
        UNMARSHAL["unmarshalResults() Helper"]
        TC["tracer.TraceContext"]
    end

    subgraph "Server API (server/ctrl)"
        API_LS["/api/files/ls"]
        API_CAT["/api/files/cat"]
        API_RM["/api/files/rm"]
        API_MKDIR["/api/files/mkdir"]
        API_MV["/api/files/mv"]
    end

    subgraph "Tracing (server/pkg/tracer)"
        INJ["tracer.Inject()"]
    end

    FS --> LS
    FS --> STAT
    FS --> CAT
    FS --> SAVE
    FS --> RM
    FS --> MKDIR
    FS --> MV

    LS --> REQ
    STAT --> REQ
    CAT --> REQ
    SAVE --> REQ
    RM --> REQ
    MKDIR --> REQ
    MV --> REQ

    REQ --> INJ
    INJ --> TC

    REQ -- "HTTP GET /api/files/ls" --> API_LS
    REQ -- "HTTP HEAD/GET/POST /api/files/cat" --> API_CAT
    REQ -- "HTTP POST /api/files/rm" --> API_RM
    REQ -- "HTTP POST /api/files/mkdir" --> API_MKDIR
    REQ -- "HTTP POST /api/files/mv" --> API_MV

    API_LS -- "JSON Response" --> UNMARSHAL
    API_CAT -- "Raw Body / Headers" --> REQ
    API_RM -- "Status" --> REQ
    API_MKDIR -- "Status" --> REQ
    API_MV -- "Status" --> REQ
```

**Sources:** [server/pkg/sdk/index.go:1-43](), [server/pkg/sdk/utils.go:1-73](), [server/pkg/sdk/files.go:1-104](), [server/pkg/sdk/auth.go:1-46](), [server/pkg/sdk/token.go:1-49]()

---

## Distributed Tracing

Filestash includes a tracing package (`server/pkg/tracer`) used by both the SDK and backend plugins (like S3, FTP, SFTP) to provide visibility into request lifecycles across distributed systems.

### Tracing in Backends

Backends like FTP and SFTP use a `tracedClient` wrapper to log operations and associate them with the incoming request context.
- **FTP**: Wraps `goftp.Client` and logs command execution with timing [server/plugin/plg_backend_ftp/tracing.go:1-20]().
- **SFTP**: Wraps `sftp.Client` and provides similar tracing for SSH-based file operations [server/plugin/plg_backend_sftp/tracing.go:1-20]().

### Request Flow with Tracing

**Tracing Data Flow**
```mermaid
sequenceDiagram
    participant SDK as "Go SDK"
    participant CTRL as "Server Controller"
    participant TRACER as "pkg/tracer"
    participant BACKEND as "S3/FTP Backend"

    SDK->>TRACER: tracer.Inject(context, request)
    SDK->>CTRL: HTTP Request + Trace Headers
    CTRL->>TRACER: tracer.Extract(request)
    CTRL->>BACKEND: Backend.Ls(path) with TraceContext
    BACKEND->>BACKEND: Execute Op & Log Trace
    BACKEND-->>CTRL: Result
    CTRL-->>SDK: Result + Status
```

**Sources:** [server/pkg/tracer/propagation.go:1-30](), [server/plugin/plg_backend_ftp/index.go:253-257](), [server/plugin/plg_backend_sftp/index.go:187-195]()

---

## CLI Entrypoint (`cmd/main.go`)

The `cmd/main.go` file serves as the primary entry point for the Filestash server application. It orchestrates the initialization of various core components and starts the HTTP server.

The `main()` function simply calls `Run()` with a new `gorilla/mux` router [cmd/main.go:23-24]().

The `Run()` function performs the following critical steps:
1.  **Logger Initialization**: Initializes the logging system [cmd/main.go:27]().
2.  **Configuration Initialization**: Loads and initializes the application configuration [cmd/main.go:28]().
3.  **Extension Discovery**: Discovers available plugins and extensions [cmd/main.go:29]().
4.  **Plugin Initialization**: Initializes the discovered plugins, including embedded ones [cmd/main.go:30]().
5.  **Workflow Initialization**: Sets up the workflow engine [cmd/main.go:31]().
6.  **Starter Plugin Check**: Ensures a starter plugin (e.g., HTTP/HTTPS server) is available [cmd/main.go:32-34]().
7.  **Onload Hooks**: Executes any registered `Onload` hooks from plugins [cmd/main.go:35-37]().
8.  **HTTP Endpoint Hooks**: Registers HTTP endpoints provided by plugins with the router [cmd/main.go:38-40]().
9.  **Server Build**: Builds the core server routes [cmd/main.go:41]().
10. **Plugin Routes**: Registers additional plugin-specific routes [cmd/main.go:42]().
11. **Debug Routes**: If `DEBUG` environment variable is "true", registers debug routes [cmd/main.go:43-45]().
12. **Catch-All Route**: Configures a catch-all route for unmatched requests [cmd/main.go:46]().
13. **Starter Execution**: Invokes the configured starter plugin to begin serving HTTP requests, passing a context that handles OS signals for graceful shutdown [cmd/main.go:47]().
14. **OnQuit Hooks**: Executes any registered `OnQuit` hooks when the server shuts down [cmd/main.go:48-50]().

The `check()` helper function is used to handle errors during initialization, logging them and exiting the application if a critical error occurs [cmd/main.go:53-59]().
The `withSignal()` function creates a context that is canceled upon receiving `SIGTERM` or `SIGINT` signals, allowing for graceful shutdown [cmd/main.go:61-70]().

**CLI Entrypoint Flow**
```mermaid
graph TD
    A[main()] --> B{Run(router)}
    B --> C[InitLogger()]
    B --> D[InitConfig()]
    B --> E[extension.Discovery()]
    B --> F[extension.InitPluginList()]
    B --> G[workflow.Init()]
    B --> H{Hooks.Get.Starter() check}
    H -- "No Starter" --> I[Error & Exit]
    H -- "Starter Exists" --> J[Hooks.Get.Onload() calls]
    J --> K[Hooks.Get.HttpEndpoint() calls]
    K --> L[server.Build(router)]
    L --> M[server.PluginRoutes(router)]
    M --> N{DEBUG env var?}
    N -- "true" --> O[server.DebugRoutes(router)]
    N -- "false" --> P[server.CatchAll(router)]
    O --> P
    P --> Q[Hooks.Get.Starter()(withSignal(), router)]
    Q --> R[Hooks.Get.OnQuit() calls]
    R --> S[Application Exit]
```

**Sources:** [cmd/main.go:1-70]()

---

# Page: Sidebar Widgets

# Sidebar Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/fab.js](public/assets/components/fab.js)
- [public/assets/components/sidebar_files.js](public/assets/components/sidebar_files.js)
- [public/assets/components/sidebar_tags.js](public/assets/components/sidebar_tags.js)
- [public/assets/pages/viewerpage/common_fab.js](public/assets/pages/viewerpage/common_fab.js)
- [public/assets/pages/viewerpage/model_files.js](public/assets/pages/viewerpage/model_files.js)
- [server/plugin/plg_widget_chat/assets/sidebar.diff](server/plugin/plg_widget_chat/assets/sidebar.diff)
- [server/plugin/plg_widget_chat/assets/sidebar_chat.js](server/plugin/plg_widget_chat/assets/sidebar_chat.js)
- [server/plugin/plg_widget_chat/config.go](server/plugin/plg_widget_chat/config.go)
- [server/plugin/plg_widget_chat/db.go](server/plugin/plg_widget_chat/db.go)
- [server/plugin/plg_widget_chat/handler.go](server/plugin/plg_widget_chat/handler.go)
- [server/plugin/plg_widget_chat/index.go](server/plugin/plg_widget_chat/index.go)
- [server/plugin/plg_widget_chat/type.go](server/plugin/plg_widget_chat/type.go)
- [server/plugin/plg_widget_chat/utils.go](server/plugin/plg_widget_chat/utils.go)
- [server/plugin/plg_widget_console/assets/commands.js](server/plugin/plg_widget_console/assets/commands.js)
- [server/plugin/plg_widget_console/assets/registry.js](server/plugin/plg_widget_console/assets/registry.js)
- [server/plugin/plg_widget_console/assets/shell.css](server/plugin/plg_widget_console/assets/shell.css)
- [server/plugin/plg_widget_console/assets/shell.js](server/plugin/plg_widget_console/assets/shell.js)
- [server/plugin/plg_widget_console/assets/shell.patch](server/plugin/plg_widget_console/assets/shell.patch)
- [server/plugin/plg_widget_console/assets/vendor/README.md](server/plugin/plg_widget_console/assets/vendor/README.md)
- [server/plugin/plg_widget_console/generator.go](server/plugin/plg_widget_console/generator.go)
- [server/plugin/plg_widget_console/index.go](server/plugin/plg_widget_console/index.go)
- [server/plugin/plg_widget_description/assets/sidebar.diff](server/plugin/plg_widget_description/assets/sidebar.diff)
- [server/plugin/plg_widget_description/assets/sidebar_description.js](server/plugin/plg_widget_description/assets/sidebar_description.js)
- [server/plugin/plg_widget_description/config.go](server/plugin/plg_widget_description/config.go)
- [server/plugin/plg_widget_description/db.go](server/plugin/plg_widget_description/db.go)
- [server/plugin/plg_widget_description/handler.go](server/plugin/plg_widget_description/handler.go)
- [server/plugin/plg_widget_description/index.go](server/plugin/plg_widget_description/index.go)
- [server/plugin/plg_widget_description/type.go](server/plugin/plg_widget_description/type.go)
- [server/plugin/plg_widget_description/utils.go](server/plugin/plg_widget_description/utils.go)
- [server/plugin/plg_widget_pgp/assets/pgp.diff](server/plugin/plg_widget_pgp/assets/pgp.diff)
- [server/plugin/plg_widget_pgp/assets/pgp.js](server/plugin/plg_widget_pgp/assets/pgp.js)
- [server/plugin/plg_widget_pgp/index.go](server/plugin/plg_widget_pgp/index.go)
- [server/plugin/plg_widget_recent/ai.go](server/plugin/plg_widget_recent/ai.go)
- [server/plugin/plg_widget_recent/config.go](server/plugin/plg_widget_recent/config.go)
- [server/plugin/plg_widget_recent/db.go](server/plugin/plg_widget_recent/db.go)
- [server/plugin/plg_widget_recent/decorator.go](server/plugin/plg_widget_recent/decorator.go)
- [server/plugin/plg_widget_recent/index.go](server/plugin/plg_widget_recent/index.go)
- [server/plugin/plg_widget_recent/service.go](server/plugin/plg_widget_recent/service.go)

</details>



Sidebar widgets in Filestash are specialized plugins that extend the functionality of the file browser's side panel or provide global interactive utilities. These widgets range from content metadata management (descriptions) to communication (chat) and system interaction (terminal console).

## Overview of Sidebar Plugins

The sidebar widget ecosystem is built on a plugin architecture where each widget typically consists of a backend handler (Go) and a frontend component (JavaScript/CSS).

| Widget | Purpose | Key Components |
|:---|:---|:---|
| **Chat** | Real-time messaging and file mentions | `plg_widget_chat` [server/plugin/plg_widget_chat/handler.go:1]() |
| **Description** | Persistent text metadata for files/folders | `plg_widget_description` [server/plugin/plg_widget_description/assets/sidebar_description.js:1]() |
| **Console** | In-browser terminal emulator | `plg_widget_console` [server/plugin/plg_widget_console/assets/shell.js:12]() |
| **Recent Files** | Tracking and displaying recently accessed items | `plg_widget_recent` [server/plugin/plg_widget_recent/index.go:10]() |
| **PGP Encryption** | Client-side encryption/decryption of `.gpg` files | `plg_widget_pgp` [server/plugin/plg_widget_pgp/assets/pgp.js:13]() |

---

## Terminal Console Widget

The Console widget provides a terminal emulator integrated into the UI using `xterm.js`. It allows users to navigate the file system and execute commands directly within the browser context.

### Implementation and Command Registry
The console is implemented as a custom HTML element `<component-shell>` [server/plugin/plg_widget_console/assets/shell.js:12](). It maintains its own command registry and execution environment. The `bootstrap` method [server/plugin/plg_widget_console/assets/shell.js:50]() initializes the `xterm.js` terminal and sets up event listeners for user input. The shell's size can be adjusted via a draggable handle [server/plugin/plg_widget_console/assets/shell.js:88-112]().

#### Data Flow: Command Execution
1.  **Input**: User types into the `xterm` instance.
2.  **Processing**: The `onKey` handler captures the "Enter" key [server/plugin/plg_widget_console/assets/shell.js:157]().
3.  **Dispatch**: The `getCommand` function retrieves the registered command object [server/plugin/plg_widget_console/assets/shell.js:163]().
4.  **Execution**: The command's `run` function is called with the current `shell` context and arguments [server/plugin/plg_widget_console/assets/shell.js:165]().
5.  **File System Interaction**: Commands like `ls` [server/plugin/plg_widget_console/assets/commands.js:181]() and `cd` [server/plugin/plg_widget_console/assets/commands.js:159]() interact with the Filestash backend via `model_files.js` functions like `ls` and `stat` [server/plugin/plg_widget_console/assets/commands.js:194](), [server/plugin/plg_widget_console/assets/commands.js:168]().

### Command Entity Map
This diagram maps the natural language commands to their implementation in the code.

Title: Console Command Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD_LS["List Files"]
        CMD_CD["Change Directory"]
        CMD_PWD["Print Path"]
        CMD_MIME["Check File Type"]
        CMD_HELP["Show Help"]
        CMD_ABOUT["Show About"]
        CMD_CLEAR["Clear Screen"]
        CMD_EXIT["Close Shell"]
    end

    subgraph "Code Entity Space (server/plugin/plg_widget_console/assets/commands.js)"
        REG_LS["register({ id: 'ls', ... })"]
        REG_CD["register({ id: 'cd', ... })"]
        REG_PWD["register({ id: 'pwd', ... })"]
        REG_MIME["register({ id: 'mimetype', ... })"]
        REG_HELP["register({ id: 'help', ... })"]
        REG_ABOUT["register({ id: 'about', ... })"]
        REG_CLEAR["register({ id: 'clear', ... })"]
        REG_EXIT["register({ id: 'exit', ... })"]
    end

    CMD_LS --> REG_LS
    CMD_CD --> REG_CD
    CMD_PWD --> REG_PWD
    CMD_MIME --> REG_MIME
    CMD_HELP --> REG_HELP
    CMD_ABOUT --> REG_ABOUT
    CMD_CLEAR --> REG_CLEAR
    CMD_EXIT --> REG_EXIT
    
    REG_LS -.-> LS_FUNC["ls() from public/assets/pages/filespage/model_files.js"]
    REG_CD -.-> STAT_FUNC["stat() from public/assets/pages/viewerpage/model_files.js"]
    REG_MIME -.-> GETMIMETYPE_FUNC["getMimeType() from public/assets/pages/viewerpage/mimetype.js"]
    REG_MIME -.-> STAT_FUNC
    REG_ABOUT -.-> FETCH_ABOUT["fetch('/about')"]
```
Sources: [server/plugin/plg_widget_console/assets/commands.js:11-214](), [server/plugin/plg_widget_console/assets/shell.js:163-170](), [server/plugin/plg_widget_console/assets/shell.js:50-86]()

---

## Chat Widget

The Chat widget (`plg_widget_chat`) allows users to leave messages associated with specific file paths. It supports user mentions and thread views.

### Backend Logic
Messages are stored in a SQLite database with fields for `path`, `author`, `message`, and `creation_date` [server/plugin/plg_widget_chat/handler.go:19-20]().
- **List Messages**: The `listMessages` handler [server/plugin/plg_widget_chat/handler.go:11]() uses a `GLOB` pattern to find messages related to a given path [server/plugin/plg_widget_chat/handler.go:21]().
- **Create Message**: The `createMessage` handler [server/plugin/plg_widget_chat/handler.go:49]() inserts new messages into the database [server/plugin/plg_widget_chat/handler.go:61-64]().
- **Mentions**: The backend extracts mentions using a regular expression (`mention_re`) and triggers `processMention` for each detected user [server/plugin/plg_widget_chat/handler.go:71-89](). This `processMention` function (not shown in detail) would typically integrate with the workflow engine or notification system.
- **User Lookup**: The `lookupUsers` handler [server/plugin/plg_widget_chat/handler.go:92]() queries the configured `DirectoryService` to find users for mentions [server/plugin/plg_widget_chat/handler.go:97-102]().

### Frontend Components
The UI is built using `sidebar_chat.js`, which utilizes `rxjs` for reactive state management and DOM updates [server/plugin/plg_widget_chat/assets/sidebar_chat.js:3]().
- **`renderMessages`**: Fetches and displays messages, supporting a modal view for full threads [server/plugin/plg_widget_chat/assets/sidebar_chat.js:44-101]().
- **`renderCompose`**: Provides the input field for sending new messages. It debounces input and sends messages via an AJAX `POST` request [server/plugin/plg_widget_chat/assets/sidebar_chat.js:104-123]().
- **`renderMentions`**: Handles autocompletion for user mentions in the input field [server/plugin/plg_widget_chat/assets/sidebar_chat.js:154-164]().

Title: Chat Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant UI as sidebar_chat.js
    participant API as plg_widget_chat/handler.go
    participant DB as SQLite/Database
    participant DirectoryService

    User->>UI: Types message and submits
    UI->>API: POST /api/plg_widget_chat/message {path, message}
    API->>DB: INSERT INTO messages (id, path, author, message, creation_date)
    API->>API: extractMentions(message)
    API->>API: processMention(mention_data)
    API-->>UI: 200 OK (empty result)
    UI->>UI: Clears input, calls onRefresh()
    UI->>API: GET /api/plg_widget_chat/messages?path=...
    API->>DB: SELECT path, author, message, creation_date FROM messages WHERE path GLOB ?
    DB-->>API: Message records
    API-->>UI: JSON Message List
    UI->>User: Displays updated messages

    User->>UI: Types "@" for mention
    UI->>API: GET /api/plg_widget_chat/users?q=...
    API->>DirectoryService: Search(query)
    DirectoryService-->>API: User results
    API-->>UI: JSON User List
    UI->>User: Displays mention suggestions
```
Sources: [server/plugin/plg_widget_chat/handler.go:11-108](), [server/plugin/plg_widget_chat/assets/sidebar_chat.js:44-123]()

---

## Description Widget

The Description widget provides a simple textarea in the sidebar for users to add notes to any file or folder.

- **Frontend**: The `sidebar_description.js` component [server/plugin/plg_widget_description/assets/sidebar_description.js:13]() renders a `textarea` for input.
- **Persistence**: The `textarea`'s `input` event is observed using `rxjs`. Updates are debounced by 200ms before being sent to the server via `PUT` requests to `/api/plg_widget_description/description` [server/plugin/plg_widget_description/assets/sidebar_description.js:39-44]().
- **Backend**: The `get` handler [server/plugin/plg_widget_description/handler.go:11]() retrieves descriptions from a SQLite database, while the `update` handler [server/plugin/plg_widget_description/handler.go:30]() inserts or updates descriptions, using `ON CONFLICT` for atomic updates [server/plugin/plg_widget_description/handler.go:47-53](). If the text is empty, the description is deleted [server/plugin/plg_widget_description/handler.go:41-44]().
- **Visual Feedback**: The icon switches from a default document icon to a loading spinner (`component-icon name="loading"`) during the save operation and back to default upon completion [server/plugin/plg_widget_description/assets/sidebar_description.js:42-44]().

Sources: [server/plugin/plg_widget_description/assets/sidebar_description.js:35-46](), [server/plugin/plg_widget_description/handler.go:11-60]()

---

## PGP Encryption Widget

Unlike other widgets, the PGP plugin (`plg_widget_pgp`) heavily modifies the standard file access flow by intercepting file read/write operations.

### Interception Mechanism
The plugin uses a `.diff` file (`pgp.diff`) to patch `model_files.js`, wrapping the `cat` (read) and `save` (write) functions [server/plugin/plg_widget_pgp/assets/pgp.diff:25-37]().
- **Read Interception**: If `isPGP(path)` is true (checks for `.gpg` or `.pgp` extensions), it calls `decode(url)` to decrypt the content before returning it [server/plugin/plg_widget_pgp/assets/pgp.diff:27]().
- **Write Interception**: Before saving, it calls `encode(content)` to encrypt data client-side using `openpgp.js` [server/plugin/plg_widget_pgp/assets/pgp.diff:35]().
- **MIME Type Adjustment**: The `mimetype.js` is also patched to remove the `.gpg` extension when determining the file type, ensuring the correct viewer is selected for the decrypted content [server/plugin/plg_widget_pgp/assets/pgp.diff:7]().
- **Image Viewer Integration**: The `application_image.js` is patched to call `decode` for image sources if the file is PGP encrypted [server/plugin/plg_widget_pgp/assets/pgp.diff:14-15]().

### Cryptographic Operations
The widget uses `openpgp.js` loaded from a CDN [server/plugin/plg_widget_pgp/assets/pgp.js:8](). It manages private keys in-memory (`KEY` variable) and clears them on destruction [server/plugin/plg_widget_pgp/assets/pgp.js:10-11]().
- **`decode(src)`**: Prompts the user to upload a private key if `KEY` is not set, then decrypts the fetched `src` (an `ArrayBuffer`) using `openpgp.decrypt` [server/plugin/plg_widget_pgp/assets/pgp.js:20-61]().
- **`encode(data)`**: Prompts for a private key if `KEY` is not set, or generates a new key pair if none is provided. It then encrypts the `data` using `openpgp.encrypt` with the public key derived from `KEY` [server/plugin/plg_widget_pgp/assets/pgp.js:64-122]().

Sources: [server/plugin/plg_widget_pgp/assets/pgp.js:13-123](), [server/plugin/plg_widget_pgp/assets/pgp.diff:16-37]()

---

## Recent Files Widget

The Recent Files widget tracks user activity across the application by wrapping the backend with a decorator.

### Middleware Tracking
The plugin registers a middleware that intercepts various API calls to log activity [server/plugin/plg_widget_recent/index.go:11-12]():
- **`ls`**: Adds the directory to "Recent" [server/plugin/plg_widget_recent/index.go:47]().
- **`cat` / `save`**: Adds the specific file to "Recent" [server/plugin/plg_widget_recent/index.go:49-54]().
- **`rm`**: Removes the item from "Recent" [server/plugin/plg_widget_recent/index.go:55-57]().

### AI-Powered Filtering
The widget includes an AI component that can filter recent files based on natural language queries (e.g., "files from 2 hours ago") [server/plugin/plg_widget_recent/ai.go:45](). It sends the file list and query to a configured LLM endpoint to determine the most relevant indices [server/plugin/plg_widget_recent/ai.go:66-75]().

Title: Recent Files System Architecture
```mermaid
graph LR
    subgraph "Request Pipeline"
        REQ["Incoming Request"] --> MW["Recent Middleware"]
        MW --> NEXT["Backend Handler"]
    end

    subgraph "Tracking Logic"
        MW -- "Path & Size" --> SR["StoreRecent()"]
        SR --> RDB[("Recent DB")]
    end

    subgraph "AI Integration"
        RDB --> AIF["aiFilterRecent()"]
        AIF -- "JSON Prompt" --> LLM["External LLM"]
        LLM -- "Indices" --> AIF
    end
```
Sources: [server/plugin/plg_widget_recent/index.go:11-89](), [server/plugin/plg_widget_recent/ai.go:17-106]()

---

# Page: Server Starters, Network and Security

# Server Starters, Network and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [server/pkg/ssl/cert.go](server/pkg/ssl/cert.go)
- [server/pkg/ssl/generate.go](server/pkg/ssl/generate.go)
- [server/pkg/ssl/index.go](server/pkg/ssl/index.go)
- [server/pkg/ssl/private.go](server/pkg/ssl/private.go)
- [server/pkg/ssl/root.go](server/pkg/ssl/root.go)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_override_actiondelete/filespage_thing.diff](server/plugin/plg_override_actiondelete/filespage_thing.diff)
- [server/plugin/plg_override_actiondelete/index.go](server/plugin/plg_override_actiondelete/index.go)
- [server/plugin/plg_override_download/README.md](server/plugin/plg_override_download/README.md)
- [server/plugin/plg_override_download/assets/pages/filespage/thing.js](server/plugin/plg_override_download/assets/pages/filespage/thing.js)
- [server/plugin/plg_override_download/index.go](server/plugin/plg_override_download/index.go)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)
- [server/plugin/plg_starter_http/index.go](server/plugin/plg_starter_http/index.go)
- [server/plugin/plg_starter_http2/index.go](server/plugin/plg_starter_http2/index.go)
- [server/plugin/plg_starter_https/index.go](server/plugin/plg_starter_https/index.go)
- [server/plugin/plg_starter_tor/index.go](server/plugin/plg_starter_tor/index.go)

</details>



This page details the server starter plugins that define how Filestash listens for network connections, including HTTP, HTTPS with auto-TLS, HTTP/2, and Tor hidden services. It also covers the SSL certificate management package, the security scanner honeypot, SVG sanitisation, and override plugins for download and delete actions.

## Architecture Overview

Filestash uses a hook-based system to initialize network listeners. Plugins register a `Starter` function via `Hooks.Register.Starter` [server/plugin/plg_starter_http/index.go:15](). When the application boots, it executes these starters, passing them a context for lifecycle management and the primary `mux.Router`.

### Network Startup Flow

The following diagram illustrates how the server starters interact with the core router and the configuration system.

**Server Startup and Listener Initialization**
```mermaid
graph TD
    subgraph "Core Initialization"
        Main["main.go"] -- "Invoke" --> HookExec["Hooks.Get.Starter()"]
    end

    subgraph "Server Starters (Plugins)"
        HTTP["plg_starter_http"]
        HTTPS["plg_starter_https"]
        HTTP2["plg_starter_http2"]
        TOR["plg_starter_tor"]
    end

    subgraph "Network Layer"
        HTTPSrv["http.Server"]
        Mux["gorilla/mux.Router"]
    end

    HookExec --> HTTP
    HookExec --> HTTPS
    HookExec --> HTTP2
    HookExec --> TOR

    HTTP -- "Start()" --> HTTPSrv
    HTTPS -- "ListenAndServeTLS()" --> HTTPSrv
    HTTP2 -- "autocert / self-signed" --> HTTPSrv
    
    HTTPSrv -- "Handler" --> Mux
    Mux -- "Route" --> Controllers["Controllers (ctrl package)"]
```
**Sources:** [server/plugin/plg_starter_http/index.go:18-36](), [server/plugin/plg_starter_https/index.go:19-57](), [server/plugin/plg_starter_http2/index.go:39-83]()

---

## Starter Plugins

### plg_starter_http
The standard HTTP starter listens on the port defined in `general.port` [server/plugin/plg_starter_http/index.go:20](). It includes a safety mechanism, `ensureAppHasBooted`, which polls the `/about` endpoint locally to verify the server is ready before logging a successful startup message [server/plugin/plg_starter_http/index.go:38-56]().

### plg_starter_https
The HTTPS starter provides TLS termination. It automatically generates a self-signed certificate using the `ssl` package if no specific configuration is found [server/plugin/plg_starter_https/index.go:31](). It also configures the internal `HTTPClient` used by the server to trust these self-signed roots for internal loopback requests [server/plugin/plg_starter_https/index.go:38-43]().

### plg_starter_http2
The HTTP/2 starter utilizes the `TLSNextProto` mechanism in Go's `http` package [server/plugin/plg_starter_http2:4-7](). It features an integrated `autocert` manager for automatic SSL certificate provisioning via Let's Encrypt when a `general.host` is configured [server/plugin/plg_starter_http2:63-69](). If no host is defined, it falls back to self-signed certificates [server/plugin/plg_starter_http2:51-61]().

### plg_starter_tor
This starter enables Filestash to run as a Tor hidden service (`.onion`). It manages the lifecycle of a Tor process and maps a local port to the Tor network [server/plugin/plg_starter_tor/index.go:21-36](). The onion service ID is then stored in the configuration under `features.server.tor_url` [server/plugin/plg_starter_tor/index.go:46]().

**Sources:** [server/plugin/plg_starter_http/index.go](), [server/plugin/plg_starter_https/index.go](), [server/plugin/plg_starter_http2/index.go](), [server/plugin/plg_starter_tor/index.go]()

---

## SSL Certificate Management

The `server/pkg/ssl` package handles the technical details of certificate generation and management.

| Function | Description |
| :--- | :--- |
| `GenerateSelfSigned()` | Generates a temporary RSA certificate and a root CA for internal use [server/pkg/ssl/generate.go:31](). |
| `autocert.Manager` | Used in `plg_starter_http2` to handle ACME challenges and cache certificates in the `CERT_PATH/ssl` directory [server/plugin/plg_starter_http2:35-37, 63-68](). |
| `DefaultTLSConfig` | A shared `tls.Config` object ensuring consistent cipher suites and security settings across starters [server/plugin/plg_starter_https/index.go:27](). |

**Sources:** [server/pkg/ssl/generate.go](), [server/plugin/plg_starter_http2/index.go:63-69](), [server/plugin/plg_starter_https/index.go:27]()

---

## Security Features

Filestash includes several security-focused plugins and features to enhance its robustness.

### Security Scanner Honeypot (`plg_security_scanner`)
The `plg_security_scanner` plugin acts as a honeypot to detect and respond to security scanners and automated attacks. When enabled via `features.protection.enable` [server/plugin/plg_security_scanner/index.go:23-34](), it can serve various deceptive responses to probing requests, such as:
*   **Gzip Bomb:** A highly compressed file that expands to an extremely large size, designed to exhaust scanner resources [server/plugin/plg_security_scanner/index.go:15]().
*   **Billions of LOLs:** A large, repetitive text file intended to waste scanner time and resources [server/plugin/plg_security_scanner/index.go:16]().
*   **Fake Login Pages:** Redirects to a fake login page to capture credentials or identify automated attempts.
*   **Slow Responses:** Delays responses to slow down scanners.

This plugin intercepts requests to common scanner targets (e.g., `/admin`, `/phpmyadmin`, `.env`) and responds with these deceptive payloads or behaviors.

**Security Scanner Honeypot Data Flow**
```mermaid
graph TD
    A[Incoming HTTP Request] --> B{Is Honeypot Enabled?};
    B -- Yes --> C{Request Path Matches Scanner Pattern?};
    C -- Yes --> D[plg_security_scanner.ServeHTTP];
    D --> E{Determine Response Type};
    E -- "Gzip Bomb" --> F[Serve Gzip Bomb];
    E -- "Billions of LOLs" --> G[Serve Billions of LOLs];
    E -- "Fake Login" --> H[Redirect to Fake Login];
    E -- "Slow Response" --> I[Delay Response];
    C -- No --> J[Normal Request Handling];
    B -- No --> J;
```
**Sources:** [server/plugin/plg_security_scanner/index.go:14-34]()

### SVG Sanitisation (`plg_security_svg`)
The `plg_security_svg` plugin is responsible for sanitizing SVG files to prevent potential XSS (Cross-Site Scripting) vulnerabilities. SVG files can embed scripts or external resources, which, if not properly handled, could be exploited. This plugin ensures that any SVG content served or processed by Filestash is stripped of malicious elements.

**Sources:** [server/plugin/index.go:42]() (Implicitly loaded)

---

## Override Plugins

Filestash's plugin architecture allows for overriding core functionalities. Two examples related to file operations are:

### Download Override (`plg_override_download`)
The `plg_override_download` plugin allows modifying the default download behavior. This could involve adding custom logic before a download starts, changing how files are served, or integrating with external download managers. The specific implementation details would be found within the plugin's code, potentially patching frontend JavaScript or backend handlers.

**Sources:** [server/plugin/plg_override_download/index.go]() (Implicitly loaded)

### Action Delete Override (`plg_override_actiondelete`)
The `plg_override_actiondelete` plugin provides a mechanism to customize or extend the file deletion process. This plugin uses a static patch (`filespage_thing.diff`) to modify the frontend `thing.js` component, specifically altering the behavior of the delete action button [server/plugin/plg_override_actiondelete/index.go:13](), [server/plugin/plg_override_actiondelete/filespage_thing.diff:18-37]().

The patch injects custom JavaScript logic to handle the delete action, including:
1.  **Confirmation Modal:** Displays a confirmation modal before deletion [server/plugin/plg_override_actiondelete/filespage_thing.diff:27-32]().
2.  **Virtual Layer Integration:** Calls both the standard `rm$` (remove) function and `rmVL` (remove from virtual layer) [server/plugin/plg_override_actiondelete/filespage_thing.diff:23-26](). This suggests that the plugin might interact with a virtualized filesystem view or a caching layer.
3.  **Event Dispatch:** Dispatches a keyboard event (`keydown`, `keyCode: 27` for Escape) after deletion, likely to close the modal or refresh the UI [server/plugin/plg_override_actiondelete/filespage_thing.diff:35]().

**Action Delete Override Flow**
```mermaid
sequenceDiagram
    participant User
    participant FrontendThingJS as "Frontend (thing.js)"
    participant OverridePlugin as "plg_override_actiondelete"
    participant Backend as "Backend (model_files.js)"
    participant VirtualLayer as "Virtual Layer (model_virtual_layer.js)"

    User->>FrontendThingJS: Click "Delete" button
    FrontendThingJS->>OverridePlugin: Intercept click (via patch)
    OverridePlugin->>FrontendThingJS: createModal()
    FrontendThingJS->>User: Show confirmation modal
    User->>FrontendThingJS: Confirm deletion
    FrontendThingJS->>OverridePlugin: Trigger delete logic
    OverridePlugin->>Backend: rm$(path)
    OverridePlugin->>VirtualLayer: rmVL(path)
    Backend-->>OverridePlugin: Deletion result
    VirtualLayer-->>OverridePlugin: Virtual layer update result
    OverridePlugin->>FrontendThingJS: Dispatch KeyboardEvent (Escape)
    FrontendThingJS->>User: Close modal / Update UI
```
**Sources:** [server/plugin/plg_override_actiondelete/index.go:13](), [server/plugin/plg_override_actiondelete/filespage_thing.diff:18-37]()

---

## Telemetry and Health Monitoring

Filestash includes a reporting system to monitor server health and optional telemetry.

### Health Controller (`ctrl.HealthHandler`)
The health check endpoint (`/healthz`) performs three primary validation steps:
1.  **Filesystem Check:** Attempts to open `config.json` to ensure the process has sufficient permissions [server/ctrl/report.go:34-50]().
2.  **Network Check:** Performs an internal HTTP GET to the `/about` endpoint to verify the router is responding [server/ctrl/report.go:53-70]().
3.  **Sanity Check:** Validates that critical configuration keys (like `general.secret_key` and `auth.admin`) have the expected lengths and formats [server/ctrl/report.go:73-123]().

### Telemetry System
If `log.telemetry` is enabled in the configuration, the `middleware.logger` captures metadata about every request [server/middleware/telemetry.go:82-84]().

**Telemetry Data Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant M as Middleware (NewMiddlewareChain)
    participant T as Telemetry Buffer
    participant A as Filestash API (downloads.filestash.app)

    C->>M: HTTP Request
    M->>M: Capture Request Start Time
    M->>T: Record LogEntry (Path, Status, Duration, Backend)
    M-->>C: HTTP Response
    
    loop Every 10 Seconds
        T->>T: Flush()
        T->>A: POST /event (JSON Array)
    end
```

The telemetry system buffers `LogEntry` objects in memory and flushes them every 10 seconds to `https://downloads.filestash.app/event` [server/middleware/index.go:12-18](), [server/middleware/telemetry.go:108-133]().

**Sources:** [server/ctrl/report.go:30-130](), [server/middleware/telemetry.go:39-93](), [server/middleware/index.go:10-19]()

---

## Security Reporting

The `WellKnownSecurityHandler` serves the `/.well-known/security.txt` standard. It provides contact information for security researchers to report vulnerabilities [server/ctrl/report.go:19-28](). This handler is automatically disabled if "White Label" mode is active to protect the privacy of the deployment [server/ctrl/report.go:20-23]().

**Sources:** [server/ctrl/report.go:19-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [public/assets/components/decorator_shell_filemanager.css](public/assets/components/decorator_shell_filemanager.css)
- [public/assets/components/decorator_shell_filemanager.js](public/assets/components/decorator_shell_filemanager.js)
- [public/assets/pages/filespage/ctrl_filesystem.css](public/assets/pages/filespage/ctrl_filesystem.css)
- [public/assets/pages/filespage/ctrl_filesystem.js](public/assets/pages/filespage/ctrl_filesystem.js)
- [public/assets/pages/filespage/ctrl_submenu.css](public/assets/pages/filespage/ctrl_submenu.css)
- [public/assets/pages/filespage/ctrl_submenu.js](public/assets/pages/filespage/ctrl_submenu.js)
- [public/assets/pages/filespage/helper.js](public/assets/pages/filespage/helper.js)
- [public/assets/pages/filespage/model_files.js](public/assets/pages/filespage/model_files.js)
- [public/assets/pages/filespage/state_config.js](public/assets/pages/filespage/state_config.js)
- [public/assets/pages/filespage/state_selection.js](public/assets/pages/filespage/state_selection.js)
- [public/assets/pages/filespage/thing.css](public/assets/pages/filespage/thing.css)
- [public/assets/pages/filespage/thing.js](public/assets/pages/filespage/thing.js)
- [server/common/constants.go](server/common/constants.go)
- [server/common/index.go](server/common/index.go)
- [server/pkg/env/whitelabel.go](server/pkg/env/whitelabel.go)
- [server/pkg/extension/registry.go](server/pkg/extension/registry.go)
- [server/pkg/frontend/about.go](server/pkg/frontend/about.go)
- [server/pkg/frontend/plugin.go](server/pkg/frontend/plugin.go)
- [server/pkg/frontend/report.go](server/pkg/frontend/report.go)
- [server/pkg/frontend/static.go](server/pkg/frontend/static.go)
- [server/pkg/frontend/static/loader.html](server/pkg/frontend/static/loader.html)
- [server/pkg/kernel/static/404.html](server/pkg/kernel/static/404.html)
- [server/plugin/index.go](server/plugin/index.go)
- [server/plugin/plg_authenticate_wordpress/README.md](server/plugin/plg_authenticate_wordpress/README.md)
- [server/plugin/plg_handler_console/generator.go](server/plugin/plg_handler_console/generator.go)
- [server/plugin/plg_handler_console/index.go](server/plugin/plg_handler_console/index.go)
- [server/plugin/plg_security_scanner/index.go](server/plugin/plg_security_scanner/index.go)

</details>





This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Filestash codebase.

## Core Concepts

### IBackend
The primary interface that all storage connectors (S3, FTP, SFTP, etc.) must implement. It abstracts file operations into a unified set of methods like `Ls`, `Cat`, `Stat`, `Put`, and `Rm`.
*   **Implementation**: Backends are registered via `Backend.Register(name, implementation)` [server/plugin/plg_backend_s3/index.go:38-38]().
*   **Data Flow**: The server receives a request, identifies the backend from the session, and calls the corresponding `IBackend` method [server/ctrl/files.go:146-146]().

### App Context (`ctx *App`)
A struct passed through the request lifecycle containing the current session, the initialized `IBackend` instance, and the HTTP request/response context.
*   **Definition**: Found in `server/common/types.go`.
*   **Usage**: Used in controllers to access backend capabilities [server/ctrl/files.go:79-79]().

### Virtual Layer
A frontend abstraction that allows for "optimistic UI" updates and managing local-only state (like pending uploads or temporary moves) before they are committed to the physical storage backend.
*   **Code Pointers**: `withVirtualLayer` in [public/assets/pages/filespage/ctrl_submenu.js:35-43]() and [public/assets/pages/filespage/thing.js:14-17]().

---

## System Architecture Diagram

The following diagram bridges Natural Language concepts to the specific Code Entities that implement them.

### Mapping: UI to Backend Logic
```mermaid
graph TD
    subgraph "Frontend (JS Space)"
        A["File Browser UI"] --> B["ctrl_filesystem.js"]
        B --> C["model_files.js"]
        C --> D["Ajax Request (/api/files/ls)"]
    end

    subgraph "Backend (Go Space)"
        D --> E["ctrl.FileLs"]
        E --> F["IBackend Interface"]
        F --> G["plg_backend_s3.S3Backend"]
        F --> H["plg_backend_ftp.FtpBackend"]
    end

    style G stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
```
**Sources**: [public/assets/pages/filespage/ctrl_filesystem.js:16-16](), [server/ctrl/files.go:79-79](), [server/plugin/plg_backend_s3/index.go:29-35]()

---

## Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AppCache** | An internal caching mechanism used for range requests and temporary file storage to improve performance on slow backends. | [server/ctrl/files.go:37-37](), [server/ctrl/files.go:68-71]() |
| **Middleware** | Functions that wrap HTTP handlers to provide cross-cutting concerns like Authentication, CORS, and Rate Limiting. | [server/middleware/http.go:14-15]() |
| **Hooks** | A global registry used for plugin extensibility, allowing plugins to trigger actions on events like `Onload`. | [server/plugin/index.go:49-49](), [server/common/index.go:39-39]() |
| **FormElement** | A structural definition used to dynamically generate configuration UIs in the Admin panel and Login forms. | [server/common/index.go:19-19]() |
| **TUS** | The protocol used for resumable, chunked file uploads, handled via a dedicated uploader. | [server/ctrl/files.go:76-76]() |
| **WhiteLabel** | A mode where Filestash branding is removed, controlled via configuration checks in headers. | [server/pkg/env/whitelabel.go:10-10]() |
| **BUILD_REF** | A constant used for cache busting of static assets in the browser. | [server/common/constants.go:14-14]() |
| **Thing** | A frontend abstraction for a file or folder entry in the file browser. | [public/assets/pages/filespage/thing.js:1-25]() |

---

## Data Flow: Authentication & Session

Filestash uses an encrypted session model where backend credentials are encrypted and stored in the user's browser cookies.

```mermaid
sequenceDiagram
    participant User as "Browser (UI)"
    participant SessionCtrl as "ctrl.SessionAuthenticate"
    participant Model as "model.NewBackend"
    participant Crypto as "common.EncryptString"

    User->>SessionCtrl: POST /api/session (Credentials)
    SessionCtrl->>Model: Validate Credentials
    Model-->>SessionCtrl: Backend Instance
    SessionCtrl->>Crypto: Encrypt(Credentials, SECRET_KEY)
    Crypto-->>SessionCtrl: Obfuscated String
    SessionCtrl->>User: Set-Cookie (token.Inject)
```

### Key Components:
1.  **OAuth Integration**: Some backends support an OAuth flow, triggered during authentication if the backend implements `OAuthToken` [server/ctrl/session.go:67-74]().
2.  **Secret Key**: The `SECRET_KEY_DERIVATE_FOR_USER` is used to ensure the server can decrypt the session on subsequent requests [server/ctrl/session.go:98-98]().
3.  **Audit Logging**: Successful and failed logins are recorded in the audit trail using `Log.Stdout` [server/ctrl/session.go:62-62](), [server/ctrl/session.go:108-108]().
4.  **Token Injection**: The encrypted session is injected into the response via the `token.Inject` helper [server/ctrl/session.go:104-104]().

**Sources**: [server/ctrl/session.go:54-115](), [server/common/config.go:71-71]()

---

## File Operations Glossary

### `FileLs`
The controller responsible for listing directory contents. It handles permission checks via `AuthorisationMiddleware`, populates `Metadata` for UI actions, and generates ETags for caching [server/ctrl/files.go:79-191]().

### `FileCat`
The controller for downloading or viewing file content. It supports HTTP Range requests for streaming media and utilizes `AppCache` to store temporary files for range-based access [server/ctrl/files.go:193-250]().

### `Metadata`
A struct representing the capabilities of a specific file or folder (e.g., `CanRename`, `CanDelete`). This is often determined by the backend or middleware and sent to the frontend to toggle UI buttons [server/ctrl/files.go:95-98](), [server/plugin/plg_backend_s3/index.go:182-192]().

### `Form` / `FormElement`
The schema used to define what inputs a backend needs for authentication. For example, S3 requires `access_key_id` and `secret_access_key` [server/plugin/plg_backend_s3/index.go:103-180]().

### `Static Asset Serving`
The mechanism for serving the SPA files. It includes logic for applying git-style patches to static files at runtime [server/ctrl/static.go:154-159]() and serving compressed versions (Gzip/Brotli) [server/ctrl/static.go:163-198]().

**Sources**: [server/ctrl/files.go:1-250](), [server/ctrl/static.go:1-201](), [server/common/config.go:29-51]()