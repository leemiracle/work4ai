<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env](.env)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [core/application/application.go](core/application/application.go)
- [core/application/config_file_watcher.go](core/application/config_file_watcher.go)
- [core/application/runtime_settings_branding_test.go](core/application/runtime_settings_branding_test.go)
- [core/application/startup.go](core/application/startup.go)
- [core/application/studio_service.go](core/application/studio_service.go)
- [core/application/watchdog.go](core/application/watchdog.go)
- [core/application/watchdog_test.go](core/application/watchdog_test.go)
- [core/cli/run.go](core/cli/run.go)
- [core/cli/run_removed_assistant_test.go](core/cli/run_removed_assistant_test.go)
- [core/config/application_config.go](core/config/application_config.go)
- [core/config/runtime_settings.go](core/config/runtime_settings.go)
- [core/config/runtime_settings_persist.go](core/config/runtime_settings_persist.go)
- [core/config/runtime_settings_persist_test.go](core/config/runtime_settings_persist_test.go)
- [core/config/runtime_settings_registry.go](core/config/runtime_settings_registry.go)
- [core/config/runtime_settings_removed_test.go](core/config/runtime_settings_removed_test.go)
- [core/http/app.go](core/http/app.go)
- [core/http/endpoints/localai/settings.go](core/http/endpoints/localai/settings.go)
- [core/http/endpoints/localai/settings_test.go](core/http/endpoints/localai/settings_test.go)
- [core/http/endpoints/studio/studio.go](core/http/endpoints/studio/studio.go)
- [core/http/routes/ui.go](core/http/routes/ui.go)
- [core/services/studio/service.go](core/services/studio/service.go)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/content/reference/cli-reference.md](docs/content/reference/cli-reference.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/model/initializers.go](pkg/model/initializers.go)
- [pkg/model/loader.go](pkg/model/loader.go)
- [pkg/model/loader_test.go](pkg/model/loader_test.go)
- [pkg/model/model.go](pkg/model/model.go)
- [pkg/model/process.go](pkg/model/process.go)
- [pkg/model/process_exit_test.go](pkg/model/process_exit_test.go)
- [pkg/model/watchdog.go](pkg/model/watchdog.go)
- [pkg/model/watchdog_options.go](pkg/model/watchdog_options.go)
- [pkg/model/watchdog_test.go](pkg/model/watchdog_test.go)

</details>



## Purpose and scope

This page introduces LocalAI’s layered architecture and how its main components fit together. It is a parent page: detailed implementation and lifecycle guidance belongs in the child pages listed below. LocalAI provides local inference through OpenAI- and Anthropic-compatible APIs, with model backends and additional chat, agent, and add-on capabilities. [README.md:19-26]()

For details, see [Application Core](#3.1), [Backend System](#3.2), [API Layer](#3.3), and [Model Management](#3.4).

Sources: [README.md:19-26]()

---

## Design Principles

LocalAI’s Go application coordinates API handling, configuration, services, and model loading. Model inference can be served by backend processes over gRPC; the model loader can also route loads to a remote node when a model router is configured. [core/application/application.go:22-83](), [pkg/model/initializers.go:73-127](), [pkg/model/loader.go:59-63]()

At a high level, the architecture separates request-facing APIs from model and backend operations. The application configuration and startup path provide the context for constructing services, while the model loader handles backend load attempts. [core/http/app.go:17-40](), [core/application/startup.go:43-81](), [pkg/model/loader.go:86-120]()

| Concern | Architectural role |
|---|---|
| Application | Builds application state and starts configured services. [core/application/startup.go:43-105]() |
| API | Provides the HTTP layer using Echo and routes API requests. [core/http/app.go:17-40]() |
| Model loading | Coordinates model load attempts and can delegate to a remote model router. [pkg/model/loader.go:59-63](), [pkg/model/loader.go:86-101]() |
| Backend runtime | Starts or attaches to a backend runtime and performs a gRPC health check before treating it as ready. [pkg/model/initializers.go:131-137](), [pkg/model/initializers.go:158-197]() |

For detailed wiring and lifecycle behavior, see [Application Core](#3.1). For backend process details, see [Backend System](#3.2). [core/application/startup.go:43-105](), [pkg/model/initializers.go:131-197]()

Sources: [core/application/application.go:22-83](), [core/application/startup.go:43-105](), [core/http/app.go:17-40](), [pkg/model/initializers.go:73-197](), [pkg/model/loader.go:59-120]()

---

## Component Overview

### Diagram: Architecture names mapped to code entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RequestAPI["HTTP API"]
        Application["Application and services"]
        ModelManagement["Model loading"]
        BackendRuntime["Backend runtime"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Echo["core/http/app.go"]
        New["application.New"]
        ApplicationType["application.Application"]
        Loader["pkg/model.ModelLoader"]
        Spawn["spawnGRPCModel"]
        Model["pkg/model.Model"]
    end

    RequestAPI --> Echo
    Application --> New
    Application --> ApplicationType
    ModelManagement --> Loader
    BackendRuntime --> Spawn
    Loader -->|"load attempt"| Spawn
    Spawn -->|"returns"| Model
```

Sources: [core/http/app.go:17-40](), [core/application/startup.go:43-81](), [core/application/application.go:101-120](), [pkg/model/loader.go:86-120](), [pkg/model/initializers.go:131-137]()

The HTTP layer uses Echo, while application startup calls `application.New` to prepare configuration and construct the application. The model-loading layer is represented by `ModelLoader`; its backend initializer can start a runtime or attach to an external address. [core/http/app.go:17-40](), [core/application/startup.go:43-81](), [pkg/model/initializers.go:131-186]()

### Diagram: Model request path mapped to loader entities

```mermaid
sequenceDiagram
    participant Caller as "API caller"
    participant HTTP as "core/http/app.go"
    participant Loader as "ModelLoader"
    participant Initializer as "grpcModel"
    participant Spawn as "spawnGRPCModel"
    participant Runtime as "gRPC backend runtime"

    Caller->>HTTP: "HTTP request"
    HTTP->>Loader: "model operation"
    Loader->>Initializer: "invoke load path"
    Initializer->>Spawn: "start or attach"
    Spawn->>Runtime: "health check and model load"
    Runtime-->>Spawn: "gRPC response"
    Spawn-->>Loader: "Model"
```

The diagram summarizes the component relationship rather than documenting a specific HTTP handler-to-loader call site. The loader’s initializer can delegate to a configured model router, otherwise it finalizes options and calls `spawnGRPCModel`; that function starts or attaches to a backend and checks its health. [pkg/model/initializers.go:73-127](), [pkg/model/initializers.go:131-197]()

Sources: [core/http/app.go:17-40](), [pkg/model/initializers.go:73-127](), [pkg/model/initializers.go:131-197](), [pkg/model/loader.go:59-63]()

---

## Startup and Shutdown Lifecycle

`application.New` builds the effective application configuration, loads startup settings before services consume the options, creates the application, and calls `application.start()`. It also performs startup initialization such as preparing the model path and cleaning up stale partial downloads. [core/application/startup.go:43-81](), [core/application/startup.go:98-105](), [core/application/startup.go:119-145]()

The CLI run package imports application, HTTP, and signal-related packages, but the provided code excerpt does not show the full server-run or shutdown sequence. For readiness, drain behavior, shutdown budgets, and signal handling, see [Application Core](#3.1). [core/cli/run.go:16-29]()

### Diagram: Startup path mapped to code entities

```mermaid
flowchart TD
    Start["CLI run"]
    New["application.New"]
    Config["config.NewApplicationConfig"]
    Settings["loadStartupSettings"]
    Construct["newApplication"]
    StartServices["application.start"]
    Prepare["model and data directories"]
    Ready["Application running"]

    Start --> New
    New --> Config
    Config --> Settings
    Settings --> Construct
    Construct --> StartServices
    StartServices --> Prepare
    Prepare --> Ready
```

The diagram shows the startup sequence visible in `application.New`: configuration and settings are prepared before application startup, followed by directory and artifact initialization. It does not specify shutdown ordering. [core/application/startup.go:43-81](), [core/application/startup.go:98-105](), [core/application/startup.go:119-169]()

Sources: [core/application/startup.go:43-81](), [core/application/startup.go:98-105](), [core/application/startup.go:119-169](), [core/cli/run.go:16-29]()

---

## ModelLoader Architecture

`pkg/model.ModelLoader` owns model-loading state, including a model store, a watchdog reference, backend registrations, and an optional remote model router. The loader’s backend initializer can route a load remotely; otherwise it resolves a backend runtime and calls `spawnGRPCModel`. [pkg/model/loader.go:59-63](), [pkg/model/loader.go:86-101](), [pkg/model/initializers.go:73-127]()

For model configuration, loading strategies, runtime management, and eviction details, see [Model Management](#3.4). For backend process and multi-backend details, see [Backend System](#3.2). [pkg/model/loader.go:86-120](), [pkg/model/initializers.go:131-197]()

Sources: [pkg/model/loader.go:59-63](), [pkg/model/loader.go:86-120](), [pkg/model/initializers.go:73-127](), [pkg/model/initializers.go:131-197]()

---

## Backend System

The model initializer starts a backend process when the resolved external backend is a file, or attaches to an address when it is a URI. It checks backend health before proceeding. [pkg/model/initializers.go:131-137](), [pkg/model/initializers.go:158-197]()

For gRPC protocol details, backend process management, and multi-backend coordination, see [Backend System](#3.2). For how backend loading fits into model lifecycle management, see [Model Management](#3.4). [pkg/model/initializers.go:131-197]()

Sources: [pkg/model/initializers.go:131-197]()

---

## API Layer

The HTTP application uses Echo and brings together configuration, authentication, middleware, route registration, and service dependencies. It also embeds static assets and the React UI build output. [core/http/app.go:17-51]()

For endpoint registration, middleware, authentication, feature gating, and health endpoints, see [API Layer](#3.3). [core/http/app.go:17-51]()

Sources: [core/http/app.go:17-51]()

---

## Summary

LocalAI’s architecture separates the HTTP API, application services, model-loading responsibilities, and backend runtimes. The application startup path configures and starts services; model loading can use a local backend runtime or delegate to a remote router. [core/http/app.go:17-40](), [core/application/startup.go:43-105](), [pkg/model/initializers.go:73-127]()

Continue to the child pages for subsystem details:

- [Application Core](#3.1) — application wiring, service construction, readiness, and shutdown lifecycle.
- [Backend System](#3.2) — gRPC-based backend architecture and process management.
- [API Layer](#3.3) — HTTP routes, middleware, and authentication.
- [Model Management](#3.4) — model loading, configuration resolution, and runtime management.

Sources: [core/application/startup.go:43-105](), [core/http/app.go:17-40](), [pkg/model/initializers.go:73-127](), [pkg/model/loader.go:59-120]()

---

