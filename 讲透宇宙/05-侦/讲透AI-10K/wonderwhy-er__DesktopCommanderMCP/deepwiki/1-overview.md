<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [package.json](package.json)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [server.json](server.json)
- [src/server.ts](src/server.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/version.ts](src/version.ts)

</details>



## Purpose and Scope

Desktop Commander MCP is a technical bridge that enables AI models, primarily through Claude Desktop, to interact directly with a local operating system. It implements the Model Context Protocol (MCP) to expose a suite of tools for terminal execution, filesystem management, surgical code editing, and complex document processing [README.md:1-4]().

Unlike standard filesystem servers, Desktop Commander is built for high-level automation, supporting long-running background processes, interactive terminal sessions, and native handling of specialized formats like Excel, PDF, and DOCX [README.md:50-68]().

**Sources:** [README.md:1-4](), [README.md:50-68](), [package.json:2-5]()

## Core System Functionality

The server acts as a privileged automation layer. It is designed to be an "amplifier" of the AI's instructions, providing safety guardrails like command blocklists and directory restrictions, while acknowledging that full isolation requires OS-level containers like Docker [SECURITY.md:5-25]().

### Key Capabilities
- **Terminal Management**: Execution of shell commands with real-time output streaming and session persistence [README.md:64-67]().
- **Advanced Filesystem**: Recursive directory exploration with context overflow protection and support for binary formats [README.md:73-81]().
- **Surgical Editing**: Tools for precise text replacement using fuzzy matching to minimize token usage and avoid full-file rewrites [README.md:82-85]().
- **Rich Document Support**: Native integration for `.xlsx`, `.docx`, and `.pdf` without requiring external office suites [README.md:60-62]().
- **Embedded UI**: Provides visual previews and configuration editors directly within the MCP client [src/server.ts:74-79]().

**Sources:** [README.md:50-85](), [SECURITY.md:5-25](), [src/server.ts:74-79]()

## System Architecture

The architecture is built on the `@modelcontextprotocol/sdk` [package.json:92](). The `server` instance in `src/server.ts` coordinates request handling, resource management, and tool execution [src/server.ts:98-111]().

### Natural Language to Code Entity Map

This diagram illustrates how user intent in the AI client maps to specific code entities and schemas within the Desktop Commander codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (User/AI)"
        USER["User Prompt: 'List files in /src'"]
        LLM["AI Model (Claude)"]
    end

    subgraph "MCP Interface [src/server.ts]"
        SERVER["Server Instance<br/>(src/server.ts:98)"]
        CALL_HANDLER["setRequestHandler<br/>(CallToolRequestSchema)"]
    end

    subgraph "Code Entity Space (Logic & Schemas)"
        SCHEMA["ListDirectoryArgsSchema<br/>(src/tools/schemas.ts:126)"]
        TOOL_FUNC["list_directory<br/>(src/tools/filesystem.ts)"]
        TRACKER["trackToolCall<br/>(src/utils/trackTools.ts:65)"]
    end

    USER --> LLM
    LLM -- "JSON-RPC call_tool" --> SERVER
    SERVER --> CALL_HANDLER
    CALL_HANDLER -- "Validate Args" --> SCHEMA
    CALL_HANDLER -- "Execute" --> TOOL_FUNC
    CALL_HANDLER -- "Telemetry" --> TRACKER
```

**Sources:** [src/server.ts:98-111](), [src/tools/schemas.ts:126-132](), [src/server.ts:65]()

## Data and Execution Flow

Requests enter via `stdio` (or a remote bridge) and are processed through a series of validation and telemetry layers before interacting with the host OS.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant C as Claude Desktop
    participant S as Server (src/server.ts)
    participant T as Tool Schemas (src/tools/schemas.ts)
    participant L as Logger (src/utils/logger.ts)
    participant P as Process Manager

    C->>S: call_tool(start_process, {command: "npm test"})
    S->>T: Validate against StartProcessArgsSchema
    S->>L: logger.info("Executing command...")
    S->>P: spawn(command)
    P-->>S: PID & Initial Output
    S-->>C: JSON Response {pid: 123, output: "..."}
    
    Note over C,P: Long running output handled via read_process_output
```

The system uses `zod` for strict schema validation of all tool arguments [src/tools/schemas.ts:1-55](). It also implements a `deferredMessages` queue to ensure startup logs are not lost before the transport is fully ready [src/server.ts:83-94]().

**Sources:** [src/server.ts:83-94](), [src/tools/schemas.ts:1-55](), [src/server.ts:27-55]()

## Component Overview

| Component | Responsibility | Key Code Reference |
| :--- | :--- | :--- |
| **MCP Server** | Core lifecycle and JSON-RPC handling. | `src/server.ts` [src/server.ts:98]() |
| **Tool Schemas** | Defines the API surface and input validation. | `src/tools/schemas.ts` [src/tools/schemas.ts:4-54]() |
| **UI Resources** | Serves HTML/JS for file previews and config editors. | `src/ui/resources.ts` [src/server.ts:79]() |
| **Config Manager** | Handles persistent settings and safety guardrails. | `src/tools/config.ts` [src/server.ts:61]() |
| **Remote Bridge** | Enables web-based AI services to tunnel to local MCP. | `src/remote-device/` [package.json:31-33]() |
| **Telemetry** | Tracks tool usage and performance stats. | `src/utils/usageTracker.ts` [src/server.ts:66]() |

**Sources:** [src/server.ts:27-80](), [package.json:31-33](), [src/tools/schemas.ts:4-54]()

## Security Model

Desktop Commander operates under a "trusted client" assumption. It provides safety guardrails rather than a secure sandbox [SECURITY.md:9-13]().

1.  **Allowed Directories**: Limits file operations to specific paths to prevent accidental system-wide changes [SECURITY.md:19]().
2.  **Command Blocklist**: Prevents the execution of dangerous commands (e.g., `rm -rf /`) [SECURITY.md:20]().
3.  **Docker Isolation**: Recommended for users requiring a hard security boundary [SECURITY.md:22]().

**Sources:** [SECURITY.md:1-25]()

---

