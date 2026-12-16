<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 6 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/npm-scripts/remote.ts](src/npm-scripts/remote.ts)
- [src/remote-device/README.md](src/remote-device/README.md)
- [src/remote-device/device.ts](src/remote-device/device.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [src/utils/system-info.ts](src/utils/system-info.ts)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



This document covers advanced implementation details, privacy controls, and system integration features for power users and contributors working with Desktop Commander MCP. It focuses on internal mechanisms for usage tracking, telemetry, system detection, and advanced configuration management that operate behind the primary tool functionality.

For basic tool usage and configuration, see [Getting Started](#2). For security model fundamentals, see [Security Model](#3.2). For development setup and testing, see [Development Guide](#5).

## Usage Analytics and Telemetry System

Desktop Commander implements a comprehensive usage tracking system that collects anonymous statistics about tool usage patterns while respecting user privacy. The system is designed to help improve the tool based on real usage data.

### Analytics Architecture

```mermaid
graph TB
    subgraph "Tool Execution Layer"
        TOOL_CALL["Tool Execution"]
        SUCCESS_PATH["Success Handler"]
        FAILURE_PATH["Failure Handler"]
    end

    subgraph "Usage Tracking Core"
        USAGE_TRACKER["UsageTracker"]
        TRACK_SUCCESS["trackSuccess()"]
        TRACK_FAILURE["trackFailure()"]
        GET_STATS["getStats()"]
        SAVE_STATS["saveStats()"]
    end

    subgraph "Data Storage"
        CONFIG_MGR["configManager"]
        USAGE_STATS["usageStats"]
        CONFIG_FILE["config.json"]
    end

    subgraph "Session Management"
        SESSION_UPDATE["updateSession()"]
        IS_NEW_SESSION["isNewSession()"]
        CURRENT_SESSION["currentSession"]
        SESSION_TIMEOUT["30min timeout"]
    end

    subgraph "Categories and Counting"
        TOOL_CATEGORIES["TOOL_CATEGORIES mapping"]
        GET_TOOL_CATEGORY["getToolCategory()"]
        CATEGORY_COUNTERS["filesystemOperations<br/>terminalOperations<br/>editOperations<br/>searchOperations<br/>configOperations<br/>processOperations"]
    end

    TOOL_CALL --> SUCCESS_PATH
    TOOL_CALL --> FAILURE_PATH
    
    SUCCESS_PATH --> TRACK_SUCCESS
    FAILURE_PATH --> TRACK_FAILURE
    
    TRACK_SUCCESS --> SESSION_UPDATE
    TRACK_FAILURE --> SESSION_UPDATE
    
    SESSION_UPDATE --> IS_NEW_SESSION
    IS_NEW_SESSION --> CURRENT_SESSION
    CURRENT_SESSION --> SESSION_TIMEOUT
    
    TRACK_SUCCESS --> GET_TOOL_CATEGORY
    TRACK_FAILURE --> GET_TOOL_CATEGORY
    GET_TOOL_CATEGORY --> TOOL_CATEGORIES
    GET_TOOL_CATEGORY --> CATEGORY_COUNTERS
    
    TRACK_SUCCESS --> GET_STATS
    TRACK_FAILURE --> GET_STATS
    GET_STATS --> CONFIG_MGR
    
    TRACK_SUCCESS --> SAVE_STATS
    TRACK_FAILURE --> SAVE_STATS
    SAVE_STATS --> CONFIG_MGR
    CONFIG_MGR --> USAGE_STATS
    USAGE_STATS --> CONFIG_FILE
```

**Usage Tracking Data Flow**

The `UsageTracker` class implements a sophisticated analytics system that categorizes and tracks all tool usage. Each tool execution flows through either `trackSuccess()` or `trackFailure()` methods that update multiple counters and session information.

Sources: [src/utils/usageTracker.ts:60-213]()

### Telemetry Proxy and Privacy

The server uses a telemetry proxy to ingest events into BigQuery. To ensure privacy, the `sanitizeError` function removes file paths from error messages using regex patterns, and `captureBase` strips sensitive keys like `filePath` or `destinationPath` from event properties before transmission.

Sources: [src/utils/capture.ts:40-41](), [src/utils/capture.ts:62-89](), [src/utils/capture.ts:161-170]()

### Tool Categorization System

The usage tracker organizes tools into logical categories for analytics purposes:

| Category | Tools | Counter Field |
|----------|-------|---------------|
| Filesystem | `read_file`, `read_multiple_files`, `write_file`, `create_directory`, `list_directory`, `move_file`, `get_file_info` | `filesystemOperations` |
| Terminal | `execute_command`, `read_output`, `force_terminate`, `list_sessions` | `terminalOperations` |
| Edit | `edit_block` | `editOperations` |
| Search | `start_search`, `get_more_search_results`, `stop_search`, `list_searches` | `searchOperations` |
| Config | `get_config`, `set_config_value` | `configOperations` |
| Process | `list_processes`, `kill_process` | `processOperations` |

The `getToolCategory()` method maps individual tool names to their respective category counters, enabling aggregated analytics across related functionality. For details, see [Telemetry and Privacy](#6.1).

Sources: [src/utils/usageTracker.ts:48-55](), [src/utils/usageTracker.ts:104-118]()

## System and Environment Detection

Desktop Commander features a robust detection system to understand the host environment, which is critical for security and capability mapping.

### Container Detection Logic

```mermaid
graph TD
    subgraph "detectContainerEnvironment()"
        ENV_CHECK["Check Env Vars<br/>(MCP_CLIENT_DOCKER, KUBERNETES_PORT)"]
        FILE_CHECK["Check Indicator Files<br/>(/.dockerenv, /var/run/secrets/kubernetes.io)"]
        PROC_CHECK["Parse /proc/1/cgroup<br/>(docker, kubepods, podman, lxc)"]
        HOSTNAME_CHECK["Analyze os.hostname()"]
    end

    subgraph "SystemInfo Entity"
        IS_CONTAINER["isContainer: boolean"]
        CONT_TYPE["containerType: 'docker' | 'podman' | 'kubernetes' | ..."]
        ORCHESTRATOR["orchestrator: 'kubernetes' | 'docker-compose' | ..."]
    end

    ENV_CHECK --> IS_CONTAINER
    FILE_CHECK --> CONT_TYPE
    PROC_CHECK --> ORCHESTRATOR
    HOSTNAME_CHECK --> IS_CONTAINER
```

The `detectContainerEnvironment` function uses multiple methods—environment variables, indicator files, and cgroup parsing—to identify if it is running inside Docker, Podman, Kubernetes, or LXC. For details, see [System Detection](#6.2).

Sources: [src/utils/system-info.ts:69-182]()

## Remote Device Bridge

The `MCPDevice` class enables a local machine to connect to a cloud-hosted Remote MCP server via a secure WebSocket tunnel. This allows web-based AI services to interact with local system tools.

### Remote Connection Flow

```mermaid
graph LR
    subgraph "Local Device Process"
        DEVICE["MCPDevice"]
        CHANNEL["RemoteChannel"]
        AUTH["DeviceAuthenticator"]
        INTEGRATION["DesktopCommanderIntegration"]
    end

    subgraph "Cloud / Remote"
        REMOTE_MCP["Remote MCP Server"]
        SUPABASE["Supabase (Auth/Realtime)"]
    end

    DEVICE --> AUTH
    AUTH --> REMOTE_MCP
    DEVICE --> CHANNEL
    CHANNEL --> SUPABASE
    DEVICE --> INTEGRATION
    INTEGRATION -->|"Spawns"| LOCAL_SERVER["Local MCP Server"]
```

The device uses an OAuth 2.0 Device Authorization Flow for secure pairing and maintains session persistence in `~/.desktop-commander-device/device.json`. For details, see [Remote Device](#6.4).

Sources: [src/remote-device/device.ts:25-50](), [src/remote-device/device.ts:138-164](), [src/remote-device/README.md:102-128]()

## UI Components and Interaction

Desktop Commander provides rich visual interfaces through embedded components like the Config Editor and File Preview.

### Widget Telemetry Suppression
To prevent UI interactions (like expanding a folder or refreshing a preview) from polluting agent-usage analytics, the system uses `AsyncLocalStorage` in `uiOriginCallContext`. When a tool call originates from the UI (`args.origin === 'ui'`), `isInsideUiOriginCall()` returns true and `capture()` drops the event. For details, see [UI Components](#6.5).

Sources: [src/utils/capture.ts:13-21](), [test/test-telemetry-handling.js:134-162]()

## Child Pages

- [Telemetry and Privacy](#6.1) — How usage tracking works, privacy controls, and analytics implementation.
- [System Detection](#6.2) — How Desktop Commander detects container environments, operating systems, and available capabilities.
- [Web Interface](#6.3) — Documentation website implementation, styling, analytics, and sponsorship integration.
- [Remote Device](#6.4) — How the Remote Device bridge works, enabling web-based AI services to connect to the local MCP server via a secure cloud tunnel.
- [UI Components](#6.5) — The embedded UI components (file preview, config editor) that provide rich visual interfaces within MCP clients.
- [Plugin and Skills Integration](#6.6) — How Desktop Commander integrates with Claude Code, Cursor, and other AI clients via plugins and skills.

---

