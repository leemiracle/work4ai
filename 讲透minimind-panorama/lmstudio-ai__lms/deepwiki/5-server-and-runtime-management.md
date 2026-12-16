<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 5 Server and Runtime Management · fetched 2026-11-26 -->

# Server and Runtime Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloadPbUpdater.ts](src/downloadPbUpdater.ts)
- [src/formatBytes.ts](src/formatBytes.ts)
- [src/subcommands/runtime/survey.ts](src/subcommands/runtime/survey.ts)
- [src/subcommands/server.ts](src/subcommands/server.ts)

</details>



This document provides an overview of the server and runtime management capabilities in the `lms` CLI. These features control the local HTTP API server lifecycle and the inference runtime engines that power model execution.

The server management subsystem controls the local HTTP API server that exposes LM Studio's capabilities through REST/WebSocket endpoints. The runtime management subsystem handles the installation, selection, and hardware surveying of inference engines (such as llama.cpp, MLX, etc.) that execute model predictions.

For detailed information about individual server commands, see [Server Commands](#5.1). For runtime engine management specifics, see [Runtime Management](#5.2).

---

## System Architecture

The server and runtime management systems operate as parallel subsystems that interact through the LM Studio backend. The server subsystem manages the HTTP API server process, while the runtime subsystem manages inference engine installations and hardware compatibility.

### Server and Runtime Management Components

```mermaid
graph TB
    subgraph CLI["CLI Layer"]
        ServerCmd["server command<br/>src/subcommands/server.ts"]
        RuntimeCmd["runtime command<br/>src/subcommands/runtime/index.ts"]
    end
    
    subgraph ServerSubcommands["Server Subcommands"]
        StartCmd["start<br/>ServerStartCommandOptions"]
        StopCmd["stop<br/>ServerStopCommandOptions"]
        StatusCmd["status<br/>ServerStatusCommandOptions"]
    end
    
    subgraph RuntimeSubcommands["Runtime Subcommands"]
        SurveyCmd["survey<br/>src/subcommands/runtime/survey.ts"]
        LsCmd["ls<br/>src/subcommands/runtime/list.ts"]
        SelectCmd["select<br/>src/subcommands/runtime/select.ts"]
        RemoveCmd["remove<br/>src/subcommands/runtime/remove.ts"]
    end
    
    subgraph ConfigMgmt["Configuration Management"]
        ServerConfig["HttpServerConfig<br/>port, networkInterface"]
        ServerConfigPath["serverConfigPath<br/>lmstudioPaths.ts"]
        GetConfigFn["getServerConfig()<br/>Read persisted config"]
    end
    
    subgraph BackendAPIs["Backend API Clients"]
        SystemAPI["client.system<br/>startHttpServer()<br/>stopHttpServer()"]
        RuntimeAPI["client.runtime.engine<br/>list()<br/>select()"]
        DiagnosticsAPI["client.diagnostics<br/>getHardwareSurvey()"]
    end
    
    subgraph BackendServices["Backend Services"]
        HTTPServer["HTTP API Server<br/>Port binding<br/>CORS configuration"]
        EngineRegistry["Runtime Engine Registry<br/>Installed engines<br/>Selected engine"]
        HardwareSurveyor["Hardware Surveyor<br/>GPU/CPU Detection"]
    end
    
    ServerCmd --> ServerSubcommands
    RuntimeCmd --> RuntimeSubcommands
    
    StartCmd --> GetConfigFn
    StartCmd --> SystemAPI
    StopCmd --> GetConfigFn
    StopCmd --> SystemAPI
    StatusCmd --> GetConfigFn
    
    GetConfigFn --> ServerConfigPath
    ServerConfigPath --> ServerConfig
    
    SurveyCmd --> DiagnosticsAPI
    LsCmd --> RuntimeAPI
    SelectCmd --> RuntimeAPI
    RemoveCmd --> RuntimeAPI
    
    SystemAPI --> HTTPServer
    DiagnosticsAPI --> HardwareSurveyor
    RuntimeAPI --> EngineRegistry
    
    EngineRegistry -.->|"Used by"| HTTPServer
```

Sources: [src/subcommands/server.ts:69-214](), [src/subcommands/runtime/survey.ts:219-230](), [src/subcommands/server.ts:15-18](), [src/subcommands/server.ts:59-67]()

---

## Server Management System

The server management system controls the lifecycle of the local HTTP API server. The server exposes LM Studio's model inference and management capabilities through a REST API, typically running on port 1234.

### Server Configuration and Persistence

Server configuration is persisted to disk at the location specified by `serverConfigPath` in [src/lmstudioPaths.ts:11](). The `HttpServerConfig` interface defines the persisted state:

| Property | Type | Description |
|----------|------|-------------|
| `port` | `number` | TCP port for the HTTP server |
| `networkInterface` | `string` | Network binding address (e.g., "127.0.0.1" or "0.0.0.0") |

The `getServerConfig()` function at [src/subcommands/server.ts:59-67]() reads this persisted configuration, which is used to:
- Restore the last-used port when starting the server without explicit port specification [src/subcommands/server.ts:116]().
- Determine the server status by checking connectivity at the persisted address [src/subcommands/server.ts:187-195]().
- Display the current server configuration in status commands [src/subcommands/server.ts:203]().

### Server Lifecycle Operations

```mermaid
sequenceDiagram
    participant User
    participant StartCmd as "start command"
    participant GetConfig as "getServerConfig()"
    participant SystemAPI as "client.system"
    participant CheckServer as "checkHttpServerWithRetries()"
    participant HTTPServer as "HTTP API Server"
    
    User->>StartCmd: lms server start --port 1234 --cors
    StartCmd->>GetConfig: Read persisted config
    GetConfig-->>StartCmd: HttpServerConfig or undefined
    Note over StartCmd: Priority: CLI > Env > Persisted > Default
    StartCmd->>StartCmd: Resolve port and networkInterface
    StartCmd->>SystemAPI: startHttpServer({port, cors, networkInterface})
    SystemAPI->>HTTPServer: Start server process
    HTTPServer-->>SystemAPI: Started
    StartCmd->>CheckServer: Verify server running (5 attempts)
    loop Retry up to 5 times
        CheckServer->>HTTPServer: Check /lmstudio-greeting
        HTTPServer-->>CheckServer: Response or timeout
    end
    CheckServer-->>StartCmd: Server verified
    StartCmd->>User: Success message with port
```

Sources: [src/subcommands/server.ts:99-138](), [src/subcommands/server.ts:38-54](), [src/createClient.ts:5-9]()

---

## Runtime Management System

The runtime management system handles inference engines—the underlying execution frameworks that perform model inference. It also includes hardware diagnostic capabilities to ensure compatibility between engines and the host system.

### Hardware Survey and Compatibility

The `survey` subcommand at [src/subcommands/runtime/survey.ts]() provides visibility into the system's hardware capabilities as seen by the LM Studio backend.

- **GPU Detection**: Identifies GPU names, detection platforms (CUDA, Metal, ROCm, etc.), and VRAM capacity [src/subcommands/runtime/survey.ts:144-171]().
- **CPU Analysis**: Reports CPU architecture (x86_64, ARM64) and supported instruction set extensions [src/subcommands/runtime/survey.ts:173-184]().
- **Compatibility Status**: Maps backend survey results to human-readable status labels like `incompatibleBackendVersion` or `gpuDriverUnsupported` [src/subcommands/runtime/survey.ts:32-77]().

### Hardware Logic Mapping

| Code Entity | Purpose | Source |
|-------------|---------|--------|
| `RuntimeHardwareSurveyEngine` | Interface for hardware and memory survey results | [src/subcommands/runtime/survey.ts:8-9]() |
| `getGpuMemoryMetrics` | Extracts VRAM capacity from GPU info | [src/subcommands/runtime/survey.ts:22-30]() |
| `formatSizeBytes1024` | Formats RAM/VRAM using base-1024 units (KiB, MiB, GiB) | [src/formatBytes.ts:44-50]() |

### Runtime Engine Management

The CLI provides commands to list, select, and remove runtime extensions.

| Operation | Logic Location | Code Entity |
|-----------|----------------|-------------|
| **Listing** | [src/subcommands/runtime/list.ts]() | `listEngines` |
| **Selection** | [src/subcommands/runtime/select.ts]() | `selectRuntimeEngine` |
| **Removal** | [src/subcommands/runtime/remove.ts]() | `removeRuntimeEngine` |

---

## Command Summary

### Server Commands

For details, see [Server Commands](#5.1).

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `lms server start` | Start HTTP API server | `--port`, `--bind`, `--cors` |
| `lms server stop` | Stop HTTP API server | N/A |
| `lms server status` | Display server status | `--json` |

Sources: [src/subcommands/server.ts:69-214]()

### Runtime Commands

For details, see [Runtime Management](#5.2).

| Command | Purpose | Key Options |
|---------|---------|-------------|
| `lms runtime survey` | Diagnostic hardware survey | N/A |
| `lms runtime ls` | List installed LLM engines | N/A |
| `lms runtime select` | Select active runtime engine | `--latest` |
| `lms runtime remove` | Remove extension packs | `--yes` |

Sources: [src/subcommands/runtime/survey.ts:1-218](), [src/subcommands/runtime/index.ts:1-22]()

---

## Configuration Priority and Environment Variables

### Server Environment Variables

- **`LMS_SERVER_HOST`**: Overrides default network binding address.
  - Checked at [src/subcommands/server.ts:110-113]().
  - Priority: CLI `--bind` > `LMS_SERVER_HOST` > persisted config > "127.0.0.1" [src/subcommands/server.ts:109-114]().

Sources: [src/subcommands/server.ts:109-116]()

---

