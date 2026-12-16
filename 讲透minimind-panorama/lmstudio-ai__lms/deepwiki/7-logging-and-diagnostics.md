<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 7 Logging and Diagnostics · fetched 2026-11-26 -->

# Logging and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/logLevel.ts](src/logLevel.ts)
- [src/subcommands/log.ts](src/subcommands/log.ts)
- [src/subcommands/status.ts](src/subcommands/status.ts)

</details>



The logging and diagnostics system provides comprehensive visibility into both CLI operations and LM Studio backend behavior. The system has two primary components: CLI internal logging controlled by `SimpleLogger`, and backend log streaming through the Diagnostics API. Additionally, the system provides system status monitoring for checking server health and loaded models.

This page provides an overview of the logging architecture. For detailed information on specific commands, see [Log Streaming](#7.1) and [System Status](#7.2).

## System Architecture

The logging system has three distinct layers that serve different purposes:

### Logging System Architecture

```mermaid
graph TB
    subgraph "CLI Internal Logging"
        CLILogger["SimpleLogger"]
        LogLevelArgs["LogLevelArgs interface"]
        createLogger["createLogger()"]
        LogLevelMap["LogLevelMap"]
    end
    
    subgraph "Backend Log Sources"
        ModelLogs["Model Logs<br/>llm.prediction.input<br/>llm.prediction.output"]
        ServerLogs["Server Logs<br/>server.log events"]
        RuntimeLogs["Runtime Logs<br/>runtime.log events"]
    end
    
    subgraph "Diagnostics API"
        DiagnosticsAPI["client.diagnostics"]
        unstable_streamLogs["unstable_streamLogs()"]
        DiagnosticsLogEvent["DiagnosticsLogEvent"]
    end
    
    subgraph "Output Channels"
        Stderr["process.stderr<br/>CLI diagnostics"]
        Stdout["process.stdout<br/>Command output"]
    end
    
    LogLevelArgs --> createLogger
    createLogger --> CLILogger
    CLILogger --> Stderr
    
    ModelLogs --> DiagnosticsAPI
    ServerLogs --> DiagnosticsAPI
    RuntimeLogs --> DiagnosticsAPI
    
    DiagnosticsAPI --> unstable_streamLogs
    unstable_streamLogs --> DiagnosticsLogEvent
    DiagnosticsLogEvent --> Stderr
    DiagnosticsLogEvent --> Stdout
```

**Sources:** [src/logLevel.ts:1-105](), [src/subcommands/log.ts:1-183]()

## CLI Internal Logging

The CLI maintains its own internal logging system for diagnostic messages about CLI operations. This is separate from backend log streaming and is controlled through log level arguments.

### Log Level Configuration

The `addLogLevelOptions` function [src/logLevel.ts:17-32]() adds three mutually-exclusive options to commands:

| Option | Description |
|--------|-------------|
| `--log-level <level>` | Explicit level: `debug`, `info`, `warn`, `error`, or `none` |
| `--verbose` | Shorthand for `--log-level debug` |
| `--quiet` | Shorthand for `--log-level none` |

The `getLogLevelMap` function [src/logLevel.ts:47-83]() enforces mutual exclusion and converts these arguments into a `LogLevelMap` object with boolean flags for each level. If multiple conflicting options are specified, the function throws a `makePrettyError` [src/logLevel.ts:63-69]().

**Sources:** [src/logLevel.ts:17-32](), [src/logLevel.ts:47-83]()

### Logger Creation

The `createLogger` function [src/logLevel.ts:85-105]() creates a `SimpleLogger` instance that writes to `process.stderr`. All CLI diagnostic messages go through stderr, leaving stdout clean for command output (e.g., JSON data, model lists).

#### Logger Configuration Flow

```mermaid
flowchart TD
    LogLevelArgs["LogLevelArgs"] --> getLogLevelMap["getLogLevelMap()"]
    getLogLevelMap --> LogLevelMap["LogLevelMap<br/>{debug, info, warn, error}"]
    
    LogLevelMap --> consoleObj["Console object mapping"]
    consoleObj --> debugFn["debug: console.debug or noop"]
    consoleObj --> infoFn["info: console.info or noop"]
    consoleObj --> warnFn["warn: console.warn or noop"]
    consoleObj --> errorFn["error: console.error or noop"]
    
    Console["new Console({stdout: stderr, stderr})"] --> consoleObj
    
    consoleObj --> SimpleLogger["new SimpleLogger"]
    LogLevelArgs --> infoPrefixConfig["infoPrefix config"]
    infoPrefixConfig --> SimpleLogger
```

The logger uses conditional prefix configuration:
- In verbose/debug mode: Uses default "I" prefix for info messages [src/logLevel.ts:100-101]().
- In normal mode: Sets `infoPrefix: null` for cleaner output [src/logLevel.ts:102]().
- Error messages: Always prefixed with red "Error:" text [src/logLevel.ts:103]().

**Sources:** [src/logLevel.ts:85-105]()

## Backend Log Streaming

The `client.diagnostics.unstable_streamLogs` method [src/subcommands/log.ts:81]() provides access to real-time logs from the LM Studio backend. The stream emits `DiagnosticsLogEvent` objects containing log data from three sources: model operations, server activity, and runtime engine processes.

### Log Event Types

The backend generates three categories of log events [src/subcommands/log.ts:107-128]():

| Event Type | Description | Data Fields |
|------------|-------------|-------------|
| `llm.prediction.input` | Model input data before inference | `modelIdentifier`, `modelPath`, `input` |
| `llm.prediction.output` | Model output data after inference | `modelIdentifier`, `output`, `stats` (optional) |
| `server.log` | HTTP server activity logs | `content` |
| `runtime.log` | Runtime engine process logs | `engineName`, `engineVersion`, `engineType`, `level`, `message`, `modelIdentifier`, `pid` |

**Sources:** [src/subcommands/log.ts:3-7](), [src/subcommands/log.ts:130-177]()

### Event Stream Architecture

```mermaid
flowchart LR
    Backend["LM Studio Backend"] --> DiagnosticsAPI["client.diagnostics"]
    DiagnosticsAPI --> unstable_streamLogs["unstable_streamLogs(callback)"]
    
    unstable_streamLogs --> DiagnosticsLogEvent["DiagnosticsLogEvent"]
    DiagnosticsLogEvent --> timestamp["timestamp: number"]
    DiagnosticsLogEvent --> data["data: DiagnosticsLogEventData"]
    
    data --> ModelEventData["Model Events<br/>llm.prediction.*"]
    data --> ServerEventData["Server Events<br/>server.log"]
    data --> RuntimeEventData["Runtime Events<br/>runtime.log"]
```

The `unstable_streamLogs` method returns an unsubscribe function. The CLI handles `SIGINT` and `SIGTERM` signals [src/subcommands/log.ts:95-104]() to properly unsubscribe and dispose of the client before exiting.

**Sources:** [src/subcommands/log.ts:81-105]()

## Log Filtering and Formatting

The `lms log stream` command implements a filtering layer on top of the diagnostic stream, allowing users to focus on specific log sources and event types.

### Filter Logic

The `shouldShowLogEvent` function [src/subcommands/log.ts:107-128]() implements the filtering logic:

```mermaid
flowchart TD
    DiagnosticsLogEvent["DiagnosticsLogEvent"] --> sourceCheck{"source parameter"}
    
    sourceCheck -->|"model"| modelFilter["Filter by type"]
    modelFilter --> filterTypes{"filterTypes array"}
    filterTypes -->|"Not empty"| matchFilter["Match llm.prediction.{type}"]
    filterTypes -->|"Empty"| allPrediction["Match llm.prediction.*"]
    
    sourceCheck -->|"server"| serverFilter["Match server.log"]
    sourceCheck -->|"runtime"| runtimeFilter["Match runtime.log"]
```

For model logs, the `--filter` option accepts comma-separated values like `input` or `output` [src/subcommands/log.ts:67-77]().

**Sources:** [src/subcommands/log.ts:107-128](), [src/subcommands/log.ts:56-78]()

## System Status Monitoring

The `lms status` command [src/subcommands/status.ts:21]() provides a high-level overview of the current system state. It checks the health of the local server and retrieves lists of loaded and downloaded models.

### Status Check Flow

```mermaid
sequenceDiagram
    participant CLI as lms status
    participant Config as getServerConfig()
    participant Server as HTTP Server
    participant Client as LMStudioClient
    
    CLI->>Config: Get port/host
    Config-->>CLI: Return 127.0.0.1:1234
    CLI->>Server: checkHttpServer(port, host)
    Server-->>CLI: ON / OFF
    
    alt Server is ON
        CLI->>Client: createClient()
        CLI->>Client: llm.listLoaded()
        CLI->>Client: embedding.listLoaded()
        CLI->>Client: system.listDownloadedModels()
        Client-->>CLI: Model lists
        CLI->>CLI: Format & Print Status
    else Server is OFF
        CLI->>CLI: Suggest 'lms server start'
    end
```

The command retrieves loaded models from both `llm` and `embedding` namespaces [src/subcommands/status.ts:55-57]() and correlates them with downloaded models to display file sizes [src/subcommands/status.ts:64-68]().

**Sources:** [src/subcommands/status.ts:28-82]()

## Child Pages

- [Log Streaming](#7.1) — Detailed documentation of the `lms log stream` command, including source filtering (`model`, `server`, `runtime`) and the `--stats` flag.
- [System Status](#7.2) — Detailed documentation of the `lms status` command for checking server availability and model inventory.

---

