<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 2 Core Architecture · fetched 2026-12-14 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/args.ts](src/args.ts)
- [src/command.ts](src/command.ts)
- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/main.ts](src/main.ts)
- [src/registry.ts](src/registry.ts)
- [test/args.test.ts](test/args.test.ts)

</details>



This page provides a high-level overview of the `mmx-cli` internal structure. The CLI is built as a modular Node.js application that uses a two-pass argument resolution strategy, a trie-based command registry, and a centralized configuration and authentication lifecycle.

## System Overview

The CLI lifecycle begins at the entrypoint, which orchestrates argument parsing, configuration loading, and command execution.

### High-Level Request Lifecycle
Title: CLI Execution Flow
```mermaid
graph TD
    subgraph "Entrypoint Space (src/main.ts)"
        START["process.argv"] --> SCAN["scanCommandPath()"]
        SCAN --> REG_RES["registry.resolve()"]
        REG_RES --> PARSE["parseFlags()"]
        PARSE --> LOAD_CFG["loadConfig()"]
        LOAD_CFG --> AUTH_CHECK["ensureAuth()"]
        AUTH_CHECK --> DETECT["detectRegion()"]
        DETECT --> EXEC["command.execute()"]
    end

    subgraph "Registry Space (src/registry.ts)"
        REG_RES -.-> FIND_NODE["CommandNode search"]
        FIND_NODE -.-> MATCH["Match Command object"]
    end

    subgraph "Execution Space"
        EXEC --> HTTP["src/client/http.ts"]
        HTTP --> API["MiniMax API"]
    end
```
Sources: [src/main.ts:36-118](), [src/registry.ts:72-128](), [src/args.ts:46-73]()

---

## 2.1 Entrypoint and Argument Parsing

The CLI entrypoint in `src/main.ts` manages the process lifecycle, including global signal handling (`SIGINT`) [src/main.ts:15-18](), proxy configuration [src/main.ts:47-54](), and update notifications [src/main.ts:109-118](). Argument parsing is split into two distinct phases to handle the flexible "resource + verb" grammar:

1.  **Command Path Scanning**: `scanCommandPath` identifies which command is being called (e.g., `text chat`) while ignoring global flags [src/args.ts:46-73]().
2.  **Flag Parsing**: `parseFlags` performs a full parse of the arguments based on the specific `OptionDef` schema of the resolved command [src/args.ts:82-148]().

A whitelist `NO_AUTH_SETUP` prevents the CLI from demanding credentials for commands like `auth login` or `config show` [src/main.ts:27-34]().

For details, see [Entrypoint and Argument Parsing](#2.1).

Sources: [src/main.ts:15-34](), [src/main.ts:36-121](), [src/args.ts:46-148]()

---

## 2.2 Command Registry

The `CommandRegistry` class organizes all CLI functionality into a trie (prefix tree) of `CommandNode` objects [src/registry.ts:34-40](). This structure allows the CLI to:
*   **Resolve Paths**: Match a sequence of strings (e.g., `['video', 'generate']`) to a specific `Command` implementation [src/registry.ts:72-86]().
*   **Auto-Forward**: If a user types a partial path like `mmx quota`, the registry automatically forwards to the only available child (`mmx quota show`) [src/registry.ts:87-93]().
*   **Generate Help**: Dynamically build colorized terminal help based on the node's position in the tree [src/registry.ts:140-167]().

### Code Entity Mapping: Registry Trie
Title: Command Registry Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        INPUT["'text chat'"]
    end

    subgraph "Code Entity Space (src/registry.ts)"
        ROOT["CommandRegistry.root"] -- "text" --> NODE_T["CommandNode"]
        NODE_T -- "chat" --> NODE_C["CommandNode"]
        NODE_C --> CMD_OBJ["textChat (src/commands/text/chat.ts)"]
    end

    INPUT -.-> ROOT
```
Sources: [src/registry.ts:10-58](), [src/registry.ts:72-86]()

For details, see [Command Registry](#2.2).

---

## 2.3 HTTP Client and API Endpoints

The CLI communicates with MiniMax services through a central HTTP client in `src/client/http.ts`. This layer handles:
*   **Authentication Injection**: Automatically attaching API keys or OAuth tokens to headers.
*   **Response Handling**: Parsing JSON via `requestJson` [src/commands/text/chat.ts:2](), and handling SSE (Server-Sent Events) streams via `parseSSE` [src/commands/text/chat.ts:4]().
*   **Endpoint Resolution**: Centralized URL builders for different services (e.g., `chatEndpoint`) [src/commands/text/chat.ts:3]().

For details, see [HTTP Client and API Endpoints](#2.3).

Sources: [src/commands/text/chat.ts:2-4](), [src/main.ts:98-107]()

---

## 2.4 Configuration System

The configuration system manages the persistence of user settings. It merges settings from multiple sources:
1.  Command-line flags (highest priority) [src/main.ts:89]().
2.  Environment variables (e.g., `HTTPS_PROXY`) [src/main.ts:48-51]().
3.  Local configuration files in the `~/.mmx/` directory.

The `loadConfig` function produces a unified `Config` object used by commands to determine behavior like region and output format [src/main.ts:89]().

### File System Layout
| Path | Purpose | Entity |
| :--- | :--- | :--- |
| `~/.mmx/config.json` | General settings | `readConfigFile()` [src/main.ts:47]() |
| `~/.mmx/credentials.json` | Sensitive tokens | `loadCredentials()` [src/main.ts:72]() |

Sources: [src/main.ts:47-54](), [src/main.ts:89](), [src/main.ts:72]()

For details, see [Configuration System](#2.4).

---

