<!-- source: DeepWiki mcp.deepwiki.com · repo wonderwhy-er/DesktopCommanderMCP · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [screenshots/docker-config.png](screenshots/docker-config.png)
- [src/config-manager.ts](src/config-manager.ts)
- [src/custom-stdio.ts](src/custom-stdio.ts)
- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [src/terminal-manager.ts](src/terminal-manager.ts)
- [src/tools/config.ts](src/tools/config.ts)
- [src/tools/filesystem.ts](src/tools/filesystem.ts)
- [src/tools/improved-process-tools.ts](src/tools/improved-process-tools.ts)
- [src/tools/schemas.ts](src/tools/schemas.ts)
- [src/types.ts](src/types.ts)
- [src/ui/config-editor/src/app.ts](src/ui/config-editor/src/app.ts)
- [src/ui/file-preview/src/file-type-handlers.ts](src/ui/file-preview/src/file-type-handlers.ts)
- [src/utils/capture.ts](src/utils/capture.ts)
- [test/integration/terminal-output-buffer-leak.js](test/integration/terminal-output-buffer-leak.js)
- [test/run-all-tests.js](test/run-all-tests.js)
- [test/test-allowed-directories.js](test/test-allowed-directories.js)
- [test/test-read-completed-process.js](test/test-read-completed-process.js)
- [test/test-telemetry-handling.js](test/test-telemetry-handling.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Desktop Commander MCP project.

## Core Concepts

### Model Context Protocol (MCP)
The open standard that enables AI models (like Claude) to safely interact with local tools and data. Desktop Commander implements the MCP server specification to expose filesystem and terminal capabilities.
- **Implementation**: The server is initialized using the `@modelcontextprotocol/sdk` in `src/server.ts`.
- **Sources**: [src/server.ts:2-15](), [src/server.ts:98-111]()

### Tool
An individual function exposed by the MCP server that the AI model can call. Each tool is defined by a name, a description, and a Zod schema for its arguments.
- **Definition**: Tools are registered and handled in the `CallToolRequestSchema` handler.
- **Schemas**: Defined in `src/tools/schemas.ts` using Zod to enforce input types.
- **Sources**: [src/server.ts:27-55](), [src/tools/schemas.ts:1-215]()

### Resource
A data entity provided by the server to the client. Desktop Commander uses resources to provide UI components like the Config Editor and File Preview.
- **URIs**: `dc://ui/config-editor` and `dc://ui/file-preview`.
- **Sources**: [src/server.ts:74-79](), [src/server.ts:113-128]()

### Remote Device
A mode where Desktop Commander serves remote services rather than a local MCP client, often triggered by the `DC_REMOTE_DEVICE` environment variable.
- **Detection**: The server checks for the environment marker or specific client names.
- **Sources**: [src/server.ts:141-148](), [src/server.ts:179-181]()

---

## Technical Terms & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Allowed Directories** | A security whitelist of filesystem paths the AI is permitted to access. | `allowedDirectories` in [src/tools/filesystem.ts:111-131]() |
| **Blocklist** | A list of prohibited terminal commands (e.g., `mkfs`, `sudo`, `reg`) to prevent system damage. | `blockedCommands` in [src/config-manager.ts:123-169]() |
| **Surgical Edit** | Replacing a specific block of text in a file (via `old_string`/`new_string`) without rewriting the entire file. | `EditBlockArgsSchema` in [src/tools/schemas.ts:148-169]() |
| **Session (Terminal)** | A persistent process handle allowing the AI to interact with long-running commands. | `TerminalSession` in [src/types.ts:17-27]() |
| **Telemetry Proxy** | A middleware service that ingests usage data into BigQuery. | `TELEMETRY_PROXY_URL` in [src/utils/capture.ts:40-41]() |
| **UI Origin Call** | A tool call triggered by a UI component (like a preview refresh) rather than the LLM, typically excluded from telemetry. | `isInsideUiOriginCall` in [src/utils/capture.ts:7-21]() |

---

## Architecture & Data Flow

The following diagrams illustrate the relationship between Natural Language requests and the internal Code Entities that handle them.

### Request Execution Flow
"Natural Language Space" meets "Code Entity Space".

```mermaid
graph TD
    subgraph "Natural Language Space (User/AI)"
        User["'Read the file at ~/project/main.ts'"]
        AI["Decides to call 'read_file'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        Server["src/server.ts"]
        Router["CallToolRequestSchema handler"]
        Validator["validatePath()"]
        FS["src/tools/filesystem.ts"]
        Config["src/config-manager.ts"]
    end

    User --> AI
    AI -- "JSON-RPC Call" --> Server
    Server --> Router
    Router -- "Extracts path" --> Validator
    Validator -- "Checks config.allowedDirectories" --> Config
    Validator -- "If valid" --> FS
    FS -- "fs.readFile" --> OS["Operating System"]
```
**Sources**: [src/server.ts:245-250](), [src/tools/filesystem.ts:173-190](), [src/config-manager.ts:113-131]()

### Terminal Process Management
How terminal commands are managed, buffered, and paginated.

```mermaid
graph LR
    subgraph "Process Control"
        TM["TerminalManager"]
        Spawn["child_process.spawn()"]
        Session["TerminalSession"]
    end

    subgraph "Data Flow"
        Output["outputLines (Buffer)"]
        Pagination["PaginatedOutputResult"]
    end

    TM -- "executeCommand" --> Spawn
    Spawn -- "STDOUT/STDERR" --> Output
    Output -- "Capped at MAX_BUFFERED_OUTPUT_CHARS" --> Session
    Session -- "Read via offset/length" --> Pagination
    Pagination -- "Tool Result" --> Client["MCP Client (Claude)"]
```
**Sources**: [src/terminal-manager.ts:56-58](), [src/terminal-manager.ts:147-175](), [src/terminal-manager.ts:177-210]()

---

## Tool-Specific Abbreviations

*   **PID**: Process Identifier. Used to track and interact with specific terminal sessions. [src/terminal-manager.ts:157-175]()
*   **PATHEXT**: A Windows environment variable used to resolve executable extensions. Desktop Commander repairs this if corrupted to ensure tools like `git` or `node` function. [src/terminal-manager.ts:10-36]()
*   **REPL**: Read-Eval-Print Loop. Interactive environments that Desktop Commander supports via `interact_with_process`. [src/terminal-manager.ts:190-191]()
*   **node:local**: A special command prefix that executes Node.js code directly in the MCP server's memory rather than a shell. [src/tools/improved-process-tools.ts:130-151]()

## System Detection & Configuration

Desktop Commander performs environment detection to adjust its behavior:
*   **isWindows**: Boolean derived from `os.platform() === 'win32'` to handle path and shell differences. [src/config-manager.ts:171]()
*   **fileReadLineLimit**: The default maximum number of lines returned by file read operations (default: 1000). [src/config-manager.ts:185]()
*   **fileWriteLineLimit**: The maximum number of lines allowed in a single write operation to prevent context overflow (default: 50). [src/config-manager.ts:184]()
*   **MAX_BUFFERED_OUTPUT_CHARS**: The hard cap (50MB) on terminal output per session to prevent V8 memory errors. [src/terminal-manager.ts:56]()

**Sources**: [src/config-manager.ts:123-189](), [src/terminal-manager.ts:48-58](), [src/tools/filesystem.ts:63-66]()