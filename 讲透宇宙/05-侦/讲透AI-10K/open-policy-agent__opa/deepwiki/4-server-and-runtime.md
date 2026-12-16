<!-- source: DeepWiki mcp.deepwiki.com · repo open-policy-agent/opa · page 4 Server and Runtime · fetched 2026-11-19 -->

# Server and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/run.go](cmd/run.go)
- [cmd/run_test.go](cmd/run_test.go)
- [logging/logging.go](logging/logging.go)
- [logging/test/test.go](logging/test/test.go)
- [repl/repl.go](repl/repl.go)
- [repl/repl_test.go](repl/repl_test.go)
- [runtime/logging.go](runtime/logging.go)
- [runtime/runtime.go](runtime/runtime.go)
- [server/buffer.go](server/buffer.go)
- [server/server.go](server/server.go)
- [server/types/types.go](server/types/types.go)
- [server/writer/writer.go](server/writer/writer.go)
- [test/e2e/testing.go](test/e2e/testing.go)
- [v1/config/config.go](v1/config/config.go)
- [v1/plugins/plugins.go](v1/plugins/plugins.go)
- [v1/plugins/plugins_test.go](v1/plugins/plugins_test.go)
- [v1/runtime/runtime.go](v1/runtime/runtime.go)
- [v1/runtime/runtime_test.go](v1/runtime/runtime_test.go)
- [v1/server/server.go](v1/server/server.go)
- [v1/server/server_test.go](v1/server/server_test.go)
- [v1/test/e2e/h2c/h2c_test.go](v1/test/e2e/h2c/h2c_test.go)
- [v1/test/e2e/metrics/metrics_test.go](v1/test/e2e/metrics/metrics_test.go)
- [v1/util/read_gzip_body.go](v1/util/read_gzip_body.go)
- [v1/util/read_gzip_body_test.go](v1/util/read_gzip_body_test.go)

</details>



This document provides detailed information about OPA's Server and Runtime components, which form the core operational infrastructure for the Open Policy Agent. It covers how OPA operates in both server mode (exposing HTTP APIs) and interactive mode (REPL), along with the underlying runtime that powers both modes.

For details on server-specific logic, see [Server Architecture](#4.1). For runtime management and startup, see [Runtime System](#4.2). For interactive usage, see [Read-Eval-Print Loop (REPL)](#4.3). For API specifications, see [REST API](#4.4). For security setup, see [Security Configuration](#4.5).

## Overview

The Server and Runtime components of OPA provide the foundation for running policy engines, either as an interactive shell or as a server exposing policy APIs. These components handle:

- Starting OPA in server or REPL mode [cmd/run.go:75-94]()
- Managing the lifecycle of OPA instances [runtime/runtime.go:33-40]()
- Plugin registration and orchestration [runtime/runtime.go:14-20]()
- HTTP API exposure and routing [v1/server/server.go:112-157]()
- Authentication and authorization [server/server.go:11-30]()
- Health monitoring and diagnostics [v1/server/server.go:83-95]()

Sources: [server/server.go:1-65](), [runtime/runtime.go:1-40](), [cmd/run.go:71-213]()

## Architecture

The Server and Runtime architecture consists of several interconnected components that work together to provide OPA's functionality.

### Component Relationship

The following diagram bridges the high-level system components to the specific code entities that implement them.

```mermaid
flowchart TD
    subgraph "CLI Entrypoint"
        RUN["cmd.initRun()"]
    end

    subgraph "Runtime Layer"
        RT["v1/runtime.Runtime"]
        RP["v1/runtime.Params"]
        PM["v1/plugins.Manager"]
    end

    subgraph "Execution Modes"
        SVR["v1/server.Server"]
        RPL["v1/repl.REPL"]
    end

    RUN -- "Configures" --> RP
    RP -- "Initializes" --> RT
    RT -- "Owns" --> PM
    RT -- "Starts (Server Mode)" --> SVR
    RT -- "Starts (REPL Mode)" --> RPL

    SVR -- "Uses" --> PM
    RPL -- "Uses" --> STORE["v1/storage.Store"]
```

Sources: [cmd/run.go:71-75](), [runtime/runtime.go:33-40](), [v1/runtime/runtime.go:108-182](), [v1/server/server.go:112-157](), [repl/repl.go:19-26]()

### Runtime Component

The Runtime component represents a single OPA instance. It is responsible for initializing the engine, loading policies/data, and managing plugins. The main entry point is `runtime.Runtime` [runtime/runtime.go:33-34](), which delegates to the `v1/runtime` implementation.

```mermaid
classDiagram
    class Runtime {
        +Store storage.Store
        +Manager *plugins.Manager
        +Params Params
        +NewRuntime(ctx, params)
    }
    
    class Params {
        +ID string
        +Addrs *[]string
        +Authentication AuthenticationScheme
        +Authorization AuthorizationScheme
        +Certificate *tls.Certificate
        +Paths []string
        +BundleMode bool
        +Watch bool
    }
    
    Runtime --> Params : initialized with
```

Sources: [runtime/runtime.go:22-40](), [v1/runtime/runtime.go:108-182]()

### Server Component

The Server component [server/server.go:48]() exposes OPA via HTTP. It handles API routing, authentication (Token, TLS), and authorization (Basic). The `server.Server` struct contains the primary HTTP `Handler` and a `DiagnosticHandler` for health/metrics [v1/server/server.go:112-114]().

For details, see [Server Architecture](#4.1).

Sources: [server/server.go:11-48](), [v1/server/server.go:112-157]()

### REPL Component

The REPL (Read-Eval-Print Loop) provides an interactive shell [repl/repl.go:5-9](). It is created via `repl.New` [repl/repl.go:23-26]() and allows for one-shot execution of Rego queries against a storage backend [repl/repl_test.go:102-103]().

For details, see [Read-Eval-Print Loop (REPL)](#4.3).

Sources: [repl/repl.go:19-26](), [repl/repl_test.go:17-123]()

## Startup Flow

When the `opa run` command is executed, the system follows a specific sequence to transition from CLI parameters to a running engine.

```mermaid
sequenceDiagram
    participant CLI as "cmd.initRun"
    participant RT as "v1/runtime.NewRuntime"
    participant PM as "v1/plugins.Manager"
    participant SVR as "v1/server.New"

    CLI->>RT: NewRuntime(ctx, Params)
    RT->>PM: NewManager(config, id, store)
    Note over PM: Load Plugins (Bundle, Logs, etc.)
    
    alt Server Mode (-s)
        CLI->>SVR: server.New()
        SVR->>SVR: Init(ctx)
        Note over SVR: Register HTTP Handlers
    else REPL Mode
        CLI->>RT: StartREPL(ctx)
    end
```

Sources: [cmd/run.go:71-128](), [runtime/runtime.go:38-40](), [v1/runtime/runtime.go:392-410](), [v1/server/server.go:187-196]()

## Server Mode and REST API

When running as a server, OPA exposes a REST API for policy management and data evaluation. These endpoints are mapped to internal handler names for metrics tracking [server/server.go:33-45]().

| API Endpoint | Purpose | Handler Constant |
| :--- | :--- | :--- |
| `/v1/data` | Policy evaluation / Data access | `PromHandlerV1Data` |
| `/v1/policies` | Policy management | `PromHandlerV1Policies` |
| `/v1/query` | Ad-hoc query execution | `PromHandlerV1Query` |
| `/v1/compile` | Partial evaluation / Compilation | `PromHandlerV1Compile` |
| `/health` | Health checks | `PromHandlerHealth` |

For details, see [REST API](#4.4).

Sources: [server/server.go:33-45](), [server/types/types.go:53-169](), [v1/server/server.go:85-95]()

## Security and Configuration

OPA's security model is built into the server and runtime initialization. It supports:

- **Authentication**: Determining client identity via `AuthenticationToken` or `AuthenticationTLS` [server/server.go:11-20]().
- **Authorization**: Controlling access to the OPA API via `AuthorizationBasic` [server/server.go:22-30]().
- **TLS**: Encrypting traffic and verifying clients using `TLSConfig` [server/server.go:54-57]().

The `Params` struct in the runtime [v1/runtime/runtime.go:108-182]() acts as the primary container for these security settings during the bootstrap process.

For details, see [Security Configuration](#4.5).

Sources: [server/server.go:11-30](), [v1/runtime/runtime.go:124-150](), [cmd/run.go:60-69]()

## Runtime Management

The runtime manages the lifecycle of the engine, including:
- **File Watching**: Automatically reloading policies when files change on disk [v1/runtime/runtime.go:171-176]().
- **Plugin Lifecycle**: Starting and stopping plugins via the `plugins.Manager` [v1/plugins/plugins.go:191-205]().
- **Storage Backend**: Initializing the data store (defaults to `inmem`) [v1/runtime/runtime.go:101-105]().

For details, see [Runtime System](#4.2) and [Plugin System](#7).

Sources: [runtime/runtime.go:14-20](), [v1/runtime/runtime.go:108-182](), [v1/plugins/plugins.go:88-109]()

---

