# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [package.json](package.json)
- [skill/SKILL.md](skill/SKILL.md)

</details>



The `mmx-cli` is the official command-line interface for the **MiniMax AI Platform**, designed for both human developers and AI agents (such as OpenClaw, Cursor, or Claude Code) [README.md:1-5](). It provides a unified interface to MiniMax's generative capabilities, including text, image, video, speech, and music generation, as well as web search and vision tasks [README.md:18-27]().

The tool is built as a Node.js ESM package (requiring version 18+) and is bundled using the Bun runtime to produce a single-file executable artifact [package.json:6-11]().

### System Context and Code Entities

The following diagram bridges the high-level functional spaces with the specific code entities that implement them.

**CLI Space to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User / Agent Interface"
        A["Terminal / Shell"] -- "mmx <cmd>" --> B["src/main.ts (Entrypoint)"]
        A -- "npx skills add" --> C["skill/SKILL.md (Agent Integration)"]
    end

    subgraph "Core Logic (Code Entity Space)"
        B --> D["scanCommandPath (src/args.ts)"]
        B --> E["CommandRegistry (src/registry.ts)"]
        E --> F["src/commands/ (Command Implementations)"]
    end

    subgraph "Infrastructure"
        F --> G["requestJson (src/client/http.ts)"]
        F --> H["loadConfig (src/config/loader.ts)"]
        F --> I["resolveCredential (src/auth/resolver.ts)"]
    end

    subgraph "External"
        G -- "HTTPS" --> J["api.minimax.io (Global)"]
        G -- "HTTPS" --> K["api.minimaxi.com (CN)"]
    end
```
Sources: [src/main.ts:1-12](), [src/args.ts:1-5](), [src/registry.ts:1-10](), [src/client/http.ts:1-20](), [src/config/loader.ts:1-15](), [README.md:27]()

---

### Key Capabilities

The CLI organizes its functionality into resource-based command groups:

| Capability | Command Group | Primary Model(s) | Key Features |
| :--- | :--- | :--- | :--- |
| **Text** | `mmx text` | `MiniMax-M2.7` | Multi-turn chat, SSE streaming, tool-calling [README.md:67-75](), [skill/SKILL.md:47-65]() |
| **Image** | `mmx image` | `image-01` | Text-to-image, subject reference, batching [README.md:77-83](), [skill/SKILL.md:85-106]() |
| **Video** | `mmx video` | `MiniMax-Hailuo-2.3` | Async generation, polling, first-frame ref [README.md:85-92](), [skill/SKILL.md:118-135]() |
| **Speech** | `mmx speech` | `speech-2.8-hd` | TTS, 30+ voices, streaming audio, subtitles [README.md:94-102](), [skill/SKILL.md:165-191]() |
| **Music** | `mmx music` | `music-2.6` | Lyrics-to-music, instrumental mode, cover generation [README.md:104-116](), [skill/SKILL.md:205-215]() |
| **Vision** | `mmx vision` | VLM Endpoints | Image description, file-id support [README.md:118-124]() |
| **Search** | `mmx search` | MiniMax Search | Web-powered organic results [README.md:126-131]() |

Sources: [README.md:18-27](), [skill/SKILL.md:47-215]()

---

### High-Level Architecture

The CLI follows a modular architecture designed for extensibility. It uses a registry-based approach where commands are resolved from a trie structure of `CommandNode` objects.

**Command Execution Lifecycle**
```mermaid
sequenceDiagram
    participant U as User/Agent
    participant M as src/main.ts
    participant R as CommandRegistry (src/registry.ts)
    participant C as src/commands/
    participant H as requestJson (src/client/http.ts)

    U->>M: Executes "mmx text chat"
    M->>M: scanCommandPath() in src/args.ts
    M->>R: resolve(commandPath)
    R-->>M: returns { node: CommandNode, ... }
    M->>C: node.command.execute(config, flags)
    C->>H: requestJson(endpoint, payload)
    H-->>C: API Response (base_resp)
    C->>U: Formatted Output (Text/JSON)
```
Sources: [src/main.ts:36-121](), [src/registry.ts:1-20](), [src/args.ts:1-10]()

---

### Navigation

This wiki is structured to guide you from initial setup to deep architectural understanding.

#### [Getting Started](#1.1)
Covers installation via `npm install -g mmx-cli` or `npx skills`, prerequisites (Node.js 18+), and the first-time authentication flow using `mmx auth login` [README.md:31-52](). It also explains the build pipeline that produces the `dist/mmx.mjs` binary [package.json:9-11]().

#### [Command Reference Overview](#1.2)
A summary of the global grammar used by the CLI, including common flags like `--output json`, `--quiet`, and `--non-interactive` which are essential for AI agent integrations [skill/SKILL.md:30-41](). It also introduces the dual-region support for Global and CN platforms [README.md:27]().

#### [Core Architecture](#2)
Detailed breakdown of the internal systems:
*   **Argument Parsing**: How `src/args.ts` handles command path scanning and flag parsing.
*   **Command Registry**: The trie-based resolution in `src/registry.ts`.
*   **HTTP Client**: Request lifecycle and SSE streaming in `src/client/`.
*   **Configuration**: Persistence and schema validation in `src/config/`.

#### [Authentication](#3)
Explains the credential resolution hierarchy (flag → env → config) and the OAuth/API-key login flows implemented in `src/auth/` [README.md:133-150]().

#### [AI Generation Commands](#4)
Deep dives into each specific generative domain (Text, Image, Video, etc.), detailing flag specifications and specialized logic like video polling or audio streaming.

#### [File Management and Output Utilities](#5)
Details on the `mmx file` commands for managing assets and the output formatting subsystem (Text vs JSON) including the status bar and spinners.

#### [Error Handling](#6)
How the CLI handles network errors, API response errors (`base_resp`), and maps them to appropriate `ExitCode` values [src/main.ts:121]().

#### [Build, Release, and Updates](#7)
The engineering pipeline: `build.ts` bundling using Bun, and the self-update mechanism that performs atomic binary swaps [package.json:26-28]().

#### [Testing](#8)
The test suite using Bun's runner, including the mock server infrastructure (`test/helpers/mock-server.ts`) for verifying command behavior [package.json:31-32]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ERRORS.md](ERRORS.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [bin/mmx](bin/mmx)
- [package.json](package.json)
- [skill/SKILL.md](skill/SKILL.md)

</details>



This page provides the technical foundations for installing, setting up, and building the MiniMax CLI (`mmx`). It covers environmental requirements, the build pipeline that produces the distribution binary, and the initial configuration flow for both human users and AI agents.

## Purpose and Scope

The `mmx-cli` is a Node.js-based command-line interface designed to interact with the MiniMax AI Platform [package.json:2-4](). It provides a unified entry point for generating text, images, video, speech, and music [skill/SKILL.md:2-3](). Architecturally, it is written in TypeScript and optimized for the Bun runtime, though it distributes as a standalone Node.js executable targeting Node.js 18+ [package.json:6-8](), [AGENTS.md:7-10]().

## Prerequisites

To run or develop the CLI, the following environment is required:

*   **Node.js**: Version 18 or higher is mandatory for the production binary [package.json:6-8]().
*   **Bun**: Required for development, running tests, and executing the build pipeline [package.json:25-31]().
*   **Operating System**: Supported on Linux (x64/arm64, including musl-based distros) and Darwin (x64/arm64) for self-update features [README.md:11]().
*   **MiniMax Token Plan**: Required for API access (Global or CN platform) [README.md:43-44]().

## Installation and First-Time Setup

The CLI is primarily distributed via NPM. Users can install it globally to make the `mmx` binary available in their PATH.

```bash
# Installation
npm install -g mmx-cli

# Initial Authentication (Interactive)
mmx auth login

# Initial Authentication (Non-interactive)
mmx auth login --api-key sk-xxxxx
```
Sources: [README.md:31-52](), [skill/SKILL.md:12-17]()

### The mmx Binary
The `mmx` command is the primary entry point. In the codebase, this is defined in `package.json` under the `bin` field, pointing to the bundled distribution file `dist/mmx.mjs` [package.json:9-11](). For development, a local wrapper exists at `bin/mmx` which imports the main source file [bin/mmx:1-3]().

## Build Pipeline and Distribution

The CLI uses a build script to transform TypeScript source code into a single, minified executable for Node.js.

### Build Implementation Detail
The build process is managed by `build.ts` (invoked via `bun run build`) [package.json:26](). It utilizes `Bun.build` to bundle the entry point `src/main.ts` [package.json:25]().

**Key Build Steps:**
1.  **Bundling**: All dependencies are resolved and bundled into a single ESM file [package.json:12-16]().
2.  **Version Injection**: The `CLI_VERSION` is injected into the build via `--define`, sourced from `package.json` [package.json:3]().
3.  **Shebang Insertion**: A Node.js shebang (`#!/usr/bin/env node`) is prepended to `dist/mmx.mjs` to ensure it is executable by the Node.js runtime [package.json:10]().
4.  **SDK Generation**: The build also produces an SDK artifact in `dist/sdk.mjs` with accompanying types in `dist/index.d.ts` for programmatic use [package.json:17-21]().

### Distribution Channels
The project supports two primary distribution methods:
1.  **NPM**: The standard channel. The `prepublishOnly` hook ensures a fresh build before publishing [package.json:28]().
2.  **AI Skills**: Integration via `npx skills add MiniMax-AI/cli` for agent environments like Cursor, OpenClaw, or Claude Code [README.md:34-35]().

### Build Data Flow
The following diagram illustrates the transformation from source code to the distributed `mmx` binary.

**Source to Binary Pipeline**
```mermaid
graph TD
    subgraph "SourceSpace"
        A["src/main.ts (Entrypoint)"]
        B["package.json (Metadata/Version)"]
    end

    subgraph "BuildProcess (build.ts)"
        C["Bun.build()"]
        D["Inject CLI_VERSION"]
        E["Prepend Shebang"]
    end

    subgraph "DistributionSpace"
        F["dist/mmx.mjs (Binary)"]
        G["dist/sdk.mjs (Library)"]
        H["NPM Registry"]
    end

    A --> C
    B --> D
    D --> C
    C --> E
    E --> F
    C --> G
    F --> H
```
Sources: [package.json:1-33](), [bin/mmx:1-3]()

## AI-Agent Skill Integration

The CLI includes specific optimizations for integration into AI agent workflows. The `skill/SKILL.md` file defines the interface for agents to use the CLI effectively [skill/SKILL.md:1-4]().

### Non-Interactive Execution
Agents should use specific flags to bypass terminal-only features like spinners or interactive prompts:
*   `--non-interactive`: Fail fast on missing args instead of prompting [skill/SKILL.md:36]().
*   `--quiet`: Suppress spinners/progress; stdout is pure data [skill/SKILL.md:37]().
*   `--output json`: Machine-readable JSON output [skill/SKILL.md:38]().
*   `--yes`: Skip confirmation prompts [skill/SKILL.md:41]().

### Agent Skill Mapping
The following diagram bridges the natural language capabilities requested by an agent to the specific code entities that handle them.

**Agent Skill to Code Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageIntent"
        I1["'Generate a chat response'"]
        I2["'Create an image'"]
        I3["'Synthesize speech'"]
        I4["'Generate a video'"]
    end

    subgraph "CLICommandEntity"
        E1["mmx text chat"]
        E2["mmx image generate"]
        E3["mmx speech synthesize"]
        E4["mmx video generate"]
    end

    subgraph "InternalImplementation"
        C1["src/commands/text/chat.ts"]
        C2["src/commands/image/generate.ts"]
        C3["src/commands/speech/synthesize.ts"]
        C4["src/commands/video/generate.ts"]
    end

    I1 --> E1
    I2 --> E2
    I3 --> E3
    I4 --> E4

    E1 --> C1
    E2 --> C2
    E3 --> C3
    E4 --> C4
```
Sources: [skill/SKILL.md:47-170](), [AGENTS.md:152-167]()

## Update Mechanism

The CLI features an update capability to keep the binary current.

*   **Manual Update**: Users are instructed to run `mmx update` or `npm update -g mmx-cli` [README.md:162-167]().
*   **Update Command**: The `mmx update` command (and `mmx update latest`) provides a dedicated path for checking and applying the latest version [README.md:165-167]().
*   **Version Verification**: The CLI checks its current version (injected during build) against the registry to notify users of available updates [package.json:3]().

Sources: [README.md:162-167](), [package.json:3]()

---

# Page: Command Reference Overview

# Command Reference Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [skill/SKILL.md](skill/SKILL.md)
- [src/command.ts](src/command.ts)
- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/registry.ts](src/registry.ts)
- [src/types/commands.ts](src/types/commands.ts)
- [src/types/flags.ts](src/types/flags.ts)

</details>



The `mmx-cli` follows a strict **resource + verb** grammar, providing a unified interface for MiniMax AI services. This page outlines the command tree structure, global execution flags, exit codes, and the dual-region support mechanism.

## Command Grammar and Tree

The CLI organizes functionality into top-level resources. Each resource contains specific verbs (commands) that execute against MiniMax API endpoints.

### Resource Hierarchy

| Resource | Description | Primary Verbs |
| :--- | :--- | :--- |
| `auth` | Identity and session management | `login`, `logout`, `status`, `refresh` |
| `text` | LLM text generation | `chat`, `repl` |
| `speech` | Text-to-speech synthesis | `synthesize`, `voices` |
| `image` | Image generation | `generate` |
| `video` | Video generation and task management | `generate`, `task get`, `download` |
| `music` | Audio/Music generation | `generate`, `cover` |
| `search` | Web search integration | `query` |
| `vision` | Image understanding | `describe` |
| `quota` | Account usage and limits | `show` |
| `file` | File management for VLM/Video | `upload`, `list`, `delete` |
| `config` | CLI local settings | `show`, `set`, `export-schema` |
| `update` | Self-update mechanism | (Self-titled) |

Sources: [src/registry.ts:6-30](), [src/commands/help.ts:12-21]()

### Implementation: CommandRegistry
The command tree is implemented as a trie of `CommandNode` objects within the `CommandRegistry` class [src/registry.ts:34-40]().

**Command Resolution Logic:**
1. **Path Matching:** The `resolve()` method splits the input string and traverses the trie to find the deepest matching node [src/registry.ts:72-81]().
2. **Auto-Forwarding:** 
    - If a resource has only one child command (e.g., `mmx quota` → `mmx quota show`), the registry automatically forwards to that child [src/registry.ts:87-93]().
    - **Alias Groups:** If all children of a node point to the same command implementation (e.g., `search query` and `search web`), it auto-forwards even with multiple children [src/registry.ts:95-105]().
3. **Help Generation:** If a partial path is provided without a leaf command, the registry throws a `CLIError` containing the available subcommands for that group [src/registry.ts:108-121]().

**Command Structure Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'mmx video generate'"]
    end

    subgraph "Code Entity Space (src/registry.ts)"
        Registry["CommandRegistry"]
        RootNode["root: CommandNode"]
        VideoNode["'video': CommandNode"]
        GenNode["'generate': CommandNode"]
        VideoCmd["videoGenerate: Command (src/commands/video/generate.ts)"]
    end

    Input --> Registry
    Registry -->|resolve| RootNode
    RootNode -->|children.get('video')| VideoNode
    VideoNode -->|children.get('generate')| GenNode
    GenNode -->|node.command| VideoCmd
```
Sources: [src/registry.ts:34-58](), [src/registry.ts:72-105]()

## Global Flags

Global flags are defined in `GLOBAL_OPTIONS` and are available to every command. They are parsed in a separate pass before command-specific options [src/command.ts:44-57]().

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--api-key <key>` | String | Overrides all other authentication methods. |
| `--region <region>` | String | Sets the API target: `global` (default) or `cn`. |
| `--base-url <url>` | String | Overrides the default endpoint for the selected region. |
| `--output <format>` | String | Sets output to `text` (human-readable) or `json`. |
| `--timeout <sec>` | Number | Request timeout in seconds. |
| `--quiet` | Boolean | Suppresses non-essential progress output. |
| `--verbose` | Boolean | Prints raw HTTP request/response details. |
| `--dry-run` | Boolean | Simulates the command without calling the API. |
| `--no-color` | Boolean | Disables ANSI colors in terminal output. |
| `--non-interactive` | Boolean | Disables interactive prompts and spinners. |
| `--help` | Boolean | Displays usage information for the command. |
| `--yes` | Boolean | Skip confirmation prompts. |

Sources: [src/command.ts:44-57](), [src/types/flags.ts:1-15](), [skill/SKILL.md:30-41]()

## Dual-Region Support

The CLI supports two primary regions: `global` and `cn`. This choice affects the base URL and the documentation links provided by the `help` command [README.md:27]().

1. **Resolution Logic:** The region is resolved via the `Config` object, which aggregates values from flags, environment variables, and local files.
2. **Help Links:** The `mmx help` command dynamically adjusts the documentation host based on the active region using the `DOCS_HOSTS` map [src/commands/help.ts:28-32]().
3. **Registry Context:** The `printHelp` method accepts a `region` parameter to display region-specific context if necessary [src/registry.ts:140]().

**Region Flow Diagram**
```mermaid
graph LR
    subgraph "Configuration Space"
        Flag["--region cn"]
        Env["MINIMAX_REGION=cn"]
        ConfigFile["config.json { region: 'cn' }"]
    end

    subgraph "Execution Space (src/commands/help.ts)"
        Config["Config Object"]
        DocHost["DOCS_HOSTS[config.region]"]
        Output["stdout: 'Official docs: https://api.minimaxi.com/docs/...'"]
    end

    Flag --> Config
    Env --> Config
    ConfigFile --> Config
    Config --> DocHost
    DocHost --> Output
```
Sources: [src/commands/help.ts:23-39](), [src/registry.ts:4-5](), [src/command.ts:46](), [README.md:15]()

## Exit Codes

The CLI uses standardized exit codes to facilitate scripting and automation.

| Code | Constant | Meaning |
| :--- | :--- | :--- |
| `0` | `SUCCESS` | Command completed successfully. |
| `1` | `GENERAL` | Unhandled error or server-side failure. |
| `2` | `USAGE` | Invalid arguments or missing required flags [src/registry.ts:118](). |
| `3` | `AUTH` | Authentication failed (expired token/invalid key). |
| `4` | `QUOTA` | Insufficient balance or rate limit exceeded. |
| `5` | `TIMEOUT` | The request exceeded the configured timeout. |
| `6` | `NETWORK` | DNS or connection-level failure. |
| `10` | `CONTENT_FILTER` | The request was blocked by safety filters. |

Sources: [src/errors/codes.ts:1-10](), [src/registry.ts:116-120]()

## Implementation Details

### Command Execution Lifecycle
Every command implements the `Command` interface, which requires an `execute` function [src/command.ts:11-19](). Commands are typically created using the `defineCommand` helper [src/command.ts:31-41]().

1. **Entrypoint:** `main.ts` receives raw arguments.
2. **Registry Lookup:** `CommandRegistry.resolve()` identifies the command object and separates global/local flags [src/registry.ts:72-85]().
3. **Context Injection:** The command's `execute(config, flags)` is called with the resolved `Config` and parsed `GlobalFlags` [src/command.ts:18]().

### Interactive Indicators
Commands like `text chat` implement sophisticated terminal feedback, such as the `ThinkingIndicator`. It uses a Braille spinner [src/commands/text/chat.ts:25]() and hue-shifting ANSI colors [src/commands/text/chat.ts:81-87]() unless `--no-color` or `--non-interactive` is set.

### Message Parsing
For generative commands, the CLI supports complex input parsing. For example, `text chat` can ingest messages from:
- Repeated `--message` flags (with `role:content` support) [src/commands/text/chat.ts:125-144]().
- A JSON file via `--messages-file` (supporting `-` for stdin) [src/commands/text/chat.ts:105-118]().
- System prompts via the `--system` flag [src/commands/text/chat.ts:101-103]().

Sources: [src/command.ts:11-41](), [src/registry.ts:72-85](), [src/commands/text/chat.ts:45-147]()

---

# Page: Core Architecture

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

# Page: Entrypoint and Argument Parsing

# Entrypoint and Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/args.ts](src/args.ts)
- [src/main.ts](src/main.ts)
- [src/utils/env.ts](src/utils/env.ts)
- [test/args.test.ts](test/args.test.ts)
- [test/utils/env.test.ts](test/utils/env.test.ts)

</details>



The `mmx-cli` uses a specialized two-pass argument resolution lifecycle to handle its hierarchical command structure (e.g., `mmx text chat`). This process ensures that global flags, command-specific options, and positional arguments are correctly identified before execution.

## The Argument Resolution Lifecycle

The entrypoint in `src/main.ts` manages the transition from raw strings in `process.argv` to a fully typed execution context. It performs a "quick scan" to identify the command path, followed by a detailed parse once the command's specific schema is known.

### Two-Pass Parsing Logic

1.  **Command Path Identification**: `scanCommandPath` [src/args.ts:46-73]() iterates through `argv` to extract positional arguments while skipping known global flags. This allows flags to be placed anywhere in the command string (e.g., `mmx --verbose text chat` vs `mmx text chat --verbose`).
2.  **Command Resolution**: The resulting `commandPath` is passed to the `registry` [src/main.ts:84-84]() to find the specific `CommandNode`.
3.  **Detailed Flag Parsing**: `parseFlags` [src/args.ts:82-148]() is called using a merged schema of `GLOBAL_OPTIONS` and the specific command's `options` [src/main.ts:85-85](). This pass handles type conversion (numbers, booleans, arrays) based on the `OptionDef` definitions.

### Argument Resolution Flow
The following diagram illustrates how raw input is transformed into a command execution.

| Input Stage | Entity / Function | Responsibility |
| :--- | :--- | :--- |
| **Raw Input** | `process.argv` | The raw array of strings from the shell [src/main.ts:37-37](). |
| **Path Scan** | `scanCommandPath` | Extracts command tokens (e.g., `['text', 'chat']`) [src/args.ts:46-46](). |
| **Registry Lookup** | `registry.resolve` | Maps the path to a `CommandNode` object [src/main.ts:84-84](). |
| **Flag Parsing** | `parseFlags` | Converts `--flag` to camelCase keys with proper types [src/args.ts:82-82](). |
| **Config Load** | `loadConfig` | Merges flags with environment variables and files [src/main.ts:89-89](). |

**Sources:** [src/main.ts:36-121](), [src/args.ts:46-148]()

## Core Functions in `src/args.ts`

### `scanCommandPath`
This function performs a "light" parse. It uses a `FlagSchema` built from `GLOBAL_OPTIONS` to know which flags consume a subsequent value (like `--region us`) and which are standalone booleans [src/args.ts:47-63](). Any string that is not a flag or a flag value is collected into the `path` array [src/args.ts:69-71]().

### `parseFlags`
This function performs the "heavy" lifting. It identifies flag types using the following heuristics:
*   **Boolean**: Defined if `type: 'boolean'` is set or if the flag string lacks `<value>` or `[value]` placeholders [src/args.ts:15-19]().
*   **Number**: Explicitly set via `type: 'number'`. It validates that the input is a finite number [src/args.ts:133-138]().
*   **Array**: Explicitly set via `type: 'array'`, allowing multiple occurrences of the same flag to be collected into a list [src/args.ts:129-132]().
*   **String**: The default type for any flag with a value placeholder.

All flags are converted from `kebab-case` to `camelCase` using the `kebabToCamel` utility [src/args.ts:4-6]().

**Sources:** [src/args.ts:1-148]()

## Entrypoint Logic (`src/main.ts`)

The `main` function coordinates authentication, region detection, and update notifications.

### NO_AUTH_SETUP Whitelist
To allow users to log in or view help without valid credentials, a whitelist defines commands that bypass the `ensureAuth` check [src/main.ts:27-34]().
*   `auth login`, `auth logout`
*   `config show`, `config set`, `config export-schema`
*   `update`

If a command is not in this list, `src/main.ts` calls `ensureAuth(config)` to verify credentials before proceeding [src/main.ts:91-96]().

### Signal Handling and Lifecycle
*   **SIGINT**: The CLI listens for `SIGINT` (Ctrl+C) to exit gracefully with code `130` [src/main.ts:15-18]().
*   **EPIPE**: Handles `stdout` errors (e.g., when piping to a tool like `head` that closes the pipe early) by exiting cleanly [src/main.ts:21-24]().
*   **Proxy Support**: Automatically configures a `ProxyAgent` if proxy environment variables (e.g., `HTTPS_PROXY`) or config file proxy settings are present [src/main.ts:46-54]().
*   **Version Check**: Intercepts `--version` or `-v` immediately to print `CLI_VERSION` [src/main.ts:39-42]().
*   **Region Detection**: If the configuration indicates `needsRegionDetection`, the CLI calls `detectRegion` using the API key and persists the result to avoid future network calls [src/main.ts:98-107]().
*   **Update Notifications**: `checkForUpdate` is triggered in the background before command execution [src/main.ts:109-109](). After the command completes, if an update is available and `--quiet` is not set, a notification is printed to `stderr` [src/main.ts:114-118]().

### Command Execution Sequence
The diagram below maps the logic within `src/main.ts` to the internal components.

```mermaid
graph TD
  Start["main()"] --> Argv["process.argv.slice(2)"]
  Argv --> Scan["scanCommandPath(argv, GLOBAL_OPTIONS)"]
  Scan --> Resolve["registry.resolve(commandPath)"]
  Resolve --> Parse["parseFlags(argv, combinedOptions)"]
  Parse --> LoadCfg["loadConfig(flags)"]
  
  subgraph "Auth & Setup"
    LoadCfg --> AuthCheck{"In NO_AUTH_SETUP?"}
    AuthCheck -- "No" --> EnsureAuth["ensureAuth(config)"]
    AuthCheck -- "Yes" --> RegionCheck
    EnsureAuth --> RegionCheck{"needsRegionDetection?"}
    RegionCheck -- "Yes" --> Detect["detectRegion(apiKey)"]
    Detect --> Exec
    RegionCheck -- "No" --> Exec
  end

  Exec["command.execute(config, flags)"] --> Update["getPendingUpdateNotification()"]
  Update --> End["process.exit()"]

  style Start stroke-width:2px
  style End stroke-width:2px
```

**Sources:** [src/main.ts:15-121](), [src/args.ts:46-148]()

## Data Mapping: Shell to Code

The CLI bridges shell strings to internal TypeScript types using the `OptionDef` interface and the `parseFlags` logic.

| Shell Syntax | Internal Representation (`OptionDef`) | Resulting `flags` Object |
| :--- | :--- | :--- |
| `--quiet` | `{ flag: '--quiet', type: 'boolean' }` | `{ quiet: true }` |
| `--timeout 1.5` | `{ flag: '--timeout <seconds>', type: 'number' }` | `{ timeout: 1.5 }` |
| `--message "hi"` | `{ flag: '--message <text>', type: 'array' }` | `{ message: ["hi"] }` |
| `--region=cn` | `{ flag: '--region <name>' }` | `{ region: "cn" }` |

### Code Entity Association

The following diagram bridges the command line input concepts to the specific TypeScript functions and types that handle them.

```mermaid
graph LR
    subgraph "Natural Language / Shell Space"
        Input["'mmx text chat --message hello'"]
        GlobalFlag["'--verbose'"]
        SubCommand["'text chat'"]
    end

    subgraph "Code Entity Space (src/args.ts & src/command.ts)"
        Input --> ScanFn["scanCommandPath()"]
        ScanFn --> PathArray["string[] (commandPath)"]
        GlobalFlag --> BuildSchemaFn["buildSchema()"]
        BuildSchemaFn --> SchemaObj["FlagSchema"]
        SubCommand --> ParseFlagsFn["parseFlags()"]
        ParseFlagsFn --> OptionDefType["OptionDef"]
        OptionDefType --> FlagsObj["GlobalFlags"]
    end
```

**Sources:** [src/args.ts:8-39](), [src/args.ts:82-148](), [test/args.test.ts:5-28](), [src/main.ts:44-44]()

---

# Page: Command Registry

# Command Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/command.ts](src/command.ts)
- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/registry.ts](src/registry.ts)
- [test/commands/aliases.test.ts](test/commands/aliases.test.ts)
- [test/commands/file/delete.test.ts](test/commands/file/delete.test.ts)
- [test/commands/file/list.test.ts](test/commands/file/list.test.ts)

</details>



The Command Registry is the central dispatching system of the `mmx-cli`. It manages the hierarchical structure of CLI commands using a trie-based data structure, enabling efficient resolution of user input, automatic command forwarding for aliases, and dynamic colorized help generation.

## Command Structure

The CLI uses a "Resource + Verb" grammar (e.g., `mmx video generate`). This hierarchy is represented internally by `CommandNode` objects [src/registry.ts:34-37]().

| Entity | Description |
| :--- | :--- |
| `Command` | An interface defining a terminal command's metadata (name, description, options) and its `execute` logic [src/command.ts:11-19](). |
| `CommandNode` | A node in the registry trie. It may contain a `command` and contains a `children` map of string keys to sub-nodes [src/registry.ts:34-37](). |
| `CommandRegistry` | The manager class that builds the trie and provides methods for command resolution and help output [src/registry.ts:39](). |

### Trie Implementation
When the `CommandRegistry` is instantiated, it iterates through a record of commands and calls the `register` method for each [src/registry.ts:42-46](). The `register` method splits the command path by spaces and traverses/creates nodes in the trie [src/registry.ts:48-58]().

**Trie Visualization: Natural Language to Code Entity**

This diagram illustrates how a command string like `"video task-get"` is mapped to internal `CommandNode` and `Command` objects.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'video task-get'"]
    end

    subgraph "Code Entity Space (CommandRegistry)"
        Root["CommandNode (root)"]
        VideoNode["CommandNode (key: 'video')"]
        TaskGetNode["CommandNode (key: 'task-get')"]
        TaskGetCmd["Command (name: 'video task-get')"]

        Root -- "children.get('video')" --> VideoNode
        VideoNode -- "children.get('task-get')" --> TaskGetNode
        TaskGetNode -- "node.command" --> TaskGetCmd
    end

    Input -.-> |"split(' ')"| Root
```
Sources: [src/registry.ts:34-58](), [src/command.ts:11-19]()

## Command Resolution Logic

The `resolve` method [src/registry.ts:72]() is responsible for finding the correct command to execute based on the user's input array.

### Path Matching and Extra Arguments
The registry walks the trie as long as the input parts match child keys [src/registry.ts:76-81](). Any remaining input parts that follow a matched command are returned as `extra` arguments [src/registry.ts:84]().

### Auto-Forwarding and Aliases
To improve user experience, the registry supports two types of automatic resolution:
1.  **Single-Child Auto-Forwarding**: If a user provides a partial path (e.g., `mmx quota`) and that node has exactly one child that is a command (e.g., `show`), the registry automatically resolves to that child command [src/registry.ts:88-93]().
2.  **Alias-Only Group Forwarding**: If a node has multiple children but all children point to the same `Command` implementation (common for aliases like `search query` and `search web`), the registry forwards the call to that shared command [src/registry.ts:98-105](). This allows `mmx search "query"` to work even if `search` is technically a parent group [test/commands/aliases.test.ts:11-16]().

### Resolution Flow

```mermaid
flowchart TD
    Start(["resolve(commandPath)"]) --> Walk["Walk CommandNode Trie"]
    Walk --> FoundExact{Exact Command Found?}
    
    FoundExact -- Yes --> Return["Return {command, extra}"]
    
    FoundExact -- No --> SingleChild{Matched Path &<br/>node.children.size == 1?}
    
    SingleChild -- Yes --> Forward["Forward to child.command"]
    Forward --> Return
    
    SingleChild -- No --> MultiAlias{All children point<br/>to same Command?}
    
    MultiAlias -- Yes --> Forward
    MultiAlias -- No --> GroupHelp{Matched Path &<br/>node.children.size > 0?}
    
    GroupHelp -- Yes --> ThrowGroup["Throw CLIError (Unknown command + Subcommands list)"]
    GroupHelp -- No --> ThrowRoot["Throw CLIError (Unknown command + mmx --help)"]
```
Sources: [src/registry.ts:72-128](), [test/commands/aliases.test.ts:5-22]()

## Help Generation and Terminal Output

The `CommandRegistry` handles the generation of colorized help text. It detects if the output stream is a TTY to determine whether to apply ANSI escape codes for colors and formatting [src/registry.ts:136-138]().

### Help Types
1.  **Root Help**: Displayed when no command path is provided. It features a color-gradient MiniMax logo and a list of available resources [src/registry.ts:169-196]().
2.  **Group Help**: Displayed when a partial path is provided (e.g., `mmx auth --help`). It lists all subcommands under that group with their descriptions [src/registry.ts:161-167]().
3.  **Command Help**: Displayed for a specific leaf command. It shows the description, API documentation link, usage string, available options (including `GLOBAL_OPTIONS`), and examples [src/registry.ts:227-256]().

### Color Palette and Branding
The registry uses a specific color scheme for TTY output to match MiniMax branding:
*   **Bold**: `\x1b[1m` [src/registry.ts:136]().
*   **Accent (Orange)**: `\x1b[38;2;248;103;58m` [src/registry.ts:137]().
*   **Dim**: `\x1b[2m` [src/registry.ts:138]().
*   **Logo Gradient**: A 6-step gradient from pink (`#F0177A`) to orange (`#FA7B2A`) applied line-by-line to the ASCII logo [src/registry.ts:179-192]().

### Global Options
All command help outputs automatically include `GLOBAL_OPTIONS` defined in `src/command.ts`. These include flags like `--api-key`, `--region`, `--output`, and `--dry-run` [src/command.ts:44-57]().

Sources: [src/registry.ts:130-256](), [src/command.ts:44-57]()

## Key Implementation Details

| Function/Property | Role |
| :--- | :--- |
| `this.root` | The root `CommandNode` of the command trie [src/registry.ts:40](). |
| `register(path, command)` | Parses a space-separated path string to insert a command into the trie [src/registry.ts:48-58](). |
| `getAllCommands()` | Recursively traverses the trie to return a flat list of all registered commands [src/registry.ts:60-70](). |
| `printCommandHelp(cmd, out, region)` | Formats the `OptionDef` array into a two-column layout and appends global options [src/registry.ts:227-256](). |
| `CLIError` usage | Thrown with `ExitCode.USAGE` and a suggestion for `--help` when resolution fails [src/registry.ts:116-127](). |

Sources: [src/registry.ts:34-256](), [src/errors/codes.ts:1-10]()

---

# Page: HTTP Client and API Endpoints

# HTTP Client and API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/endpoints.ts](src/client/endpoints.ts)
- [src/client/http.ts](src/client/http.ts)
- [src/client/stream.ts](src/client/stream.ts)
- [src/types/api.ts](src/types/api.ts)
- [test/client/endpoints.test.ts](test/client/endpoints.test.ts)
- [test/client/http.test.ts](test/client/http.test.ts)
- [test/client/stream.test.ts](test/client/stream.test.ts)

</details>



This section describes the communication layer of the `mmx-cli`. The CLI interacts with MiniMax services through a centralized HTTP client that manages authentication, request lifecycle, error handling, and terminal-specific side effects like the status bar.

## HTTP Client Implementation

The core networking logic resides in `src/client/http.ts`. It provides two primary functions: `request` for raw `Response` objects and `requestJson` for typed JSON responses.

### Request Lifecycle and Authentication

The `request` function [src/client/http.ts:21-79]() manages the following sequence:
1.  **Header Initialization**: Sets the `User-Agent` to `mmx-cli/${CLI_VERSION}` [src/client/http.ts:25]() and defaults `Content-Type` to `application/json` unless `FormData` is detected [src/client/http.ts:29-31]().
2.  **Credential Resolution**: Unless `noAuth` is specified in `RequestOpts`, it calls `resolveCredential(config)` to retrieve a token [src/client/http.ts:33-34]().
3.  **Auth Injection**: Injects credentials based on `authStyle`. It defaults to `Authorization: Bearer <token>` [src/client/http.ts:39]() but supports `x-api-key: <token>` for specific endpoints [src/client/http.ts:36-37]().
4.  **Status Bar Side Effect**: If not in `noAuth` mode, it triggers `maybeShowStatusBar` to display context about the current configuration and model [src/client/http.ts:52]().
5.  **Execution**: Performs the `fetch` call. It uses an `AbortSignal.timeout` derived from `config.timeout` unless the request is a stream [src/client/http.ts:55-66]().

### JSON Handling and Base Response Validation

The `requestJson` wrapper [src/client/http.ts:81-99]() adds application-level error checking. MiniMax APIs often return a `200 OK` HTTP status even when a business-logic error occurs. These errors are nested within a `base_resp` object, defined in various response types like `SpeechResponse` [src/types/api.ts:115]() and `VideoResponse` [src/types/api.ts:191]().

| Logic Step | Implementation | Description |
| :--- | :--- | :--- |
| **JSON Parsing** | `await res.json()` | Attempts to parse the response body [src/client/http.ts:85](). |
| **Format Check** | `res.headers.get('content-type')` | Throws `CLIError` if the server returns non-JSON content [src/client/http.ts:88-91](). |
| **Business Error** | `data.base_resp.status_code !== 0` | If `base_resp` contains a non-zero code, it is mapped to an API error via `mapApiError` [src/client/http.ts:94-96](). |

**Sources:** [src/client/http.ts:1-100](), [src/types/api.ts:114-240]()

---

## API Endpoints and URL Construction

All endpoint URL builders are centralized in `src/client/endpoints.ts`. This ensures consistency across different command groups and simplifies regional base URL management.

### Endpoint Mapping

| Function | Path / Logic | Purpose |
| :--- | :--- | :--- |
| `chatEndpoint` | `/anthropic/v1/messages` | Text generation and chat [src/client/endpoints.ts:1-3](). |
| `speechEndpoint` | `/v1/t2a_v2` | Text-to-speech synthesis [src/client/endpoints.ts:5-7](). |
| `voicesEndpoint` | `/v1/get_voice` | List available voices [src/client/endpoints.ts:9-11](). |
| `imageEndpoint` | `/v1/image_generation` | Image generation [src/client/endpoints.ts:13-15](). |
| `videoGenerateEndpoint`| `/v1/video_generation` | Video generation task submission [src/client/endpoints.ts:17-19](). |
| `videoTaskEndpoint` | `/v1/query/video_generation` | Poll status of a video task [src/client/endpoints.ts:21-23](). |
| `fileRetrieveEndpoint` | `/v1/files/retrieve` | Get metadata for a specific file [src/client/endpoints.ts:25-27](). |
| `musicEndpoint` | `/v1/music_generation` | Music generation [src/client/endpoints.ts:29-31](). |
| `fileUploadEndpoint` | `/v1/files` | Uploading files [src/client/endpoints.ts:45-47](). |
| `quotaEndpoint` | `/v1/token_plan/remains` | Quota/Balance check [src/client/endpoints.ts:41-43](). |

### Request Flow Diagram

This diagram illustrates how a command entity uses the client and endpoint builders to reach the MiniMax API.

**Entity Interaction: Command to API**
```mermaid
graph TD
    subgraph "Command Entity Space"
        A["src/commands/file/list.ts"] -- "calls" --> B["requestJson"]
        A -- "gets URL via" --> C["fileListEndpoint"]
    end

    subgraph "Client Entity Space"
        B -- "calls" --> D["src/client/http.ts:request"]
        D -- "injects token via" --> E["src/auth/resolver.ts:resolveCredential"]
        D -- "triggers" --> F["src/output/status-bar.ts:maybeShowStatusBar"]
    end

    subgraph "Network Space"
        D -- "fetch(url)" --> G["MiniMax API"]
        G -- "returns JSON with base_resp" --> B
    end
```
**Sources:** [src/client/endpoints.ts:1-56](), [src/client/http.ts:21-99](), [test/client/endpoints.test.ts:4-16]()

---

## Server-Sent Events (SSE) Parsing

For streaming responses (used in text chat and music generation), the CLI implements a custom SSE parser in `src/client/stream.ts`. This parser converts a raw byte stream into a sequence of `ServerSentEvent` objects [src/client/stream.ts:1-5]().

### SSE Implementation Details

The `parseSSE` function [src/client/stream.ts:7-82]() is an `AsyncGenerator` that processes the `ReadableStream` from a `fetch` response.

1.  **Buffering**: It reads chunks from the stream reader and decodes them into a string buffer [src/client/stream.ts:51-54]().
2.  **Line Processing**: The buffer is split by `\n`. The `processLine` helper handles field extraction [src/client/stream.ts:56-64]().
3.  **Field Parsing**: It extracts `data`, `event`, and `id`. Multi-line `data` fields are concatenated with newlines [src/client/stream.ts:34-44]().
4.  **Event Dispatch**: When an empty line is encountered (signaling the end of an event block), the accumulated `ServerSentEvent` is yielded [src/client/stream.ts:18-24]().
5.  **Termination**: It handles the final buffer remainder and releases the stream lock [src/client/stream.ts:67-81]().

**Sources:** [src/client/stream.ts:1-83](), [test/client/stream.test.ts:37-210]()

---

## Data Flow: HTTP Request to Response

The following diagram maps the code entities involved in the lifecycle of a standard JSON API request, highlighting error handling paths.

**Code Entity Space: Request Lifecycle**
```mermaid
graph LR
    subgraph "Request Initiation"
        REQ_JSON["src/client/http.ts:requestJson"]
        REQ_RAW["src/client/http.ts:request"]
    end

    subgraph "Preparation"
        RESOLVE["src/auth/resolver.ts:resolveCredential"]
        BAR["src/output/status-bar.ts:maybeShowStatusBar"]
    end

    subgraph "Execution & Validation"
        FETCH["fetch (Native)"]
        MAP_ERR["src/errors/api.ts:mapApiError"]
        BASE_RESP["Validate base_resp.status_code"]
    end

    REQ_JSON --> REQ_RAW
    REQ_RAW --> RESOLVE
    REQ_RAW --> BAR
    REQ_RAW --> FETCH
    REQ_JSON --> BASE_RESP
    BASE_RESP -- "if status_code != 0" --> MAP_ERR
    FETCH -- "if !res.ok" --> MAP_ERR
```
**Sources:** [src/client/http.ts:21-99](), [test/client/http.test.ts:71-95]()

---

## Status Bar Side Effect

The `maybeShowStatusBar` function provides visual feedback in the terminal about the active configuration during an HTTP request.

-   **Trigger**: It is called within `request` before the `fetch` execution [src/client/http.ts:52]().
-   **Context Extraction**: It extracts the `model` name from the request body if present [src/client/http.ts:47-50]() and passes it along with the active `credential.token` [src/client/http.ts:52]().
-   **Verbose Logging**: If `config.verbose` is enabled, the client also logs the request method, URL, and a truncated version of the auth token to `stderr` [src/client/http.ts:42-45]().

**Sources:** [src/client/http.ts:42-53]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/auth/resolver.ts](src/auth/resolver.ts)
- [src/commands/auth/logout.ts](src/commands/auth/logout.ts)
- [src/commands/config/export-schema.ts](src/commands/config/export-schema.ts)
- [src/commands/config/set.ts](src/commands/config/set.ts)
- [src/commands/config/show.ts](src/commands/config/show.ts)
- [src/config/loader.ts](src/config/loader.ts)
- [src/config/paths.ts](src/config/paths.ts)
- [src/config/schema.ts](src/config/schema.ts)
- [test/auth/resolver.test.ts](test/auth/resolver.test.ts)
- [test/commands/config/set.test.ts](test/commands/config/set.test.ts)
- [test/commands/config/show.test.ts](test/commands/config/show.test.ts)
- [test/config/loader.test.ts](test/config/loader.test.ts)
- [test/config/schema.test.ts](test/config/schema.test.ts)

</details>



The configuration system manages how the `mmx` CLI resolves settings such as API keys, regional endpoints, output formats, request timeouts, and default model identifiers. It implements a multi-tiered merging strategy that prioritizes explicit command-line flags over environment variables and persistent local storage.

## Configuration Directory and Paths

The CLI stores its persistent data in a dedicated directory within the user's home folder.

*   **Directory**: `~/.mmx` (or defined by `MMX_CONFIG_DIR`) [src/config/paths.ts:4-9]().
*   **Main Config**: `~/.mmx/config.json` — Stores general settings, region preferences, and default models [src/config/paths.ts:11-13]().

The directory is created with restricted permissions (`0o700`) via `ensureConfigDir` [src/config/paths.ts:15-19](), and the config file is written with `0o600` to ensure sensitive data remains private [src/config/loader.ts:27]().

**Sources:** [src/config/paths.ts:1-20](), [src/config/loader.ts:23-29]()

## Configuration Schemas

The system distinguishes between the **Config File** (what is stored on disk) and the **Config Object** (the final resolved state used by the CLI at runtime).

### ConfigFile Interface
The `ConfigFile` interface represents the structure of `config.json` [src/config/schema.ts:29-41]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `api_key` | `string` | Optional stored API key [src/config/schema.ts:30](). |
| `region` | `global` \| `cn` | Preferred API region [src/config/schema.ts:31](). |
| `base_url` | `string` | Custom API endpoint override [src/config/schema.ts:32](). |
| `output` | `text` \| `json` | Default formatting for stdout [src/config/schema.ts:33](). |
| `timeout` | `number` | Request timeout in seconds [src/config/schema.ts:34](). |
| `oauth` | `OAuthCredentials` | Stored OAuth tokens and metadata [src/config/schema.ts:36](). |
| `default_*_model` | `string` | Default model overrides for text, speech, video, and music [src/config/schema.ts:37-40](). |

### Runtime Config Interface
The `Config` interface contains the fully merged state, including UI flags like `verbose`, `quiet`, and `dryRun` [src/config/schema.ts:84-105]().

**Sources:** [src/config/schema.ts:1-106]()

## Loading and Merging Logic

The `loadConfig` function is the primary entry point for resolving settings [src/config/loader.ts:31](). It merges values from four sources in descending order of priority:

1.  **Command-line Flags**: Highest priority (e.g., `flags.apiKey`, `flags.region`, `flags.output`) [src/config/loader.ts:34-43]().
2.  **Environment Variables**: (e.g., `MINIMAX_REGION`, `MINIMAX_BASE_URL`, `MINIMAX_OUTPUT`, `MINIMAX_TIMEOUT`) [src/config/loader.ts:37, 53, 60, 63]().
3.  **Config File**: Persistent settings from `readConfigFile()` [src/config/loader.ts:32, 45, 54, 66]().
4.  **Hardcoded Defaults**: (e.g., `global` region, `300s` timeout) [src/config/loader.ts:46, 66]().

### Data Flow: Config Resolution
The following diagram illustrates how `loadConfig` aggregates data into the final `Config` object.

```mermaid
graph TD
    subgraph "InputSources"
        FLAGS["GlobalFlags (CLI)"]
        ENV["Process Environment Variables"]
        DISK["ConfigFile (~/.mmx/config.json)"]
    end

    subgraph "src/config/loader.ts"
        READ["readConfigFile()"]
        PARSE["parseConfigFile()"]
        LOAD["loadConfig(flags)"]
    end

    DISK --> READ
    READ --> PARSE
    PARSE --> LOAD
    FLAGS --> LOAD
    ENV --> LOAD

    LOAD --> FINAL["Config Object (Runtime)"]
```
**Sources:** [src/config/loader.ts:31-90](), [src/config/schema.ts:63-82]()

## Persistence Mechanism

Configuration is persisted using an atomic write strategy to prevent file corruption during updates.

1.  **Read**: `readConfigFile()` parses the JSON file using `parseConfigFile`. If the file is corrupted (e.g., `SyntaxError`), it warns the user and returns an empty object [src/config/loader.ts:9-21]().
2.  **Write**: `writeConfigFile(data)` writes to a temporary file (`config.json.tmp`) with `0o600` permissions before performing an atomic `renameSync` to the final destination [src/config/loader.ts:23-29]().

### Configuration Command Entities
The following diagram maps configuration-related CLI commands to their implementation functions and the underlying storage.

```mermaid
graph LR
    subgraph "CLICommands"
        SET["mmx config set (src/commands/config/set.ts)"]
        SHOW["mmx config show (src/commands/config/show.ts)"]
    end

    subgraph "src/config/loader.ts"
        WSF["writeConfigFile()"]
        RSF["readConfigFile()"]
    end

    subgraph "src/config/paths.ts"
        GCP["getConfigPath()"]
    end

    subgraph "Filesystem"
        CFG_JSON["config.json"]
    end

    SET -- "calls" --> WSF
    SHOW -- "calls" --> RSF
    WSF -- "uses" --> GCP
    RSF -- "uses" --> GCP
    GCP -- "points to" --> CFG_JSON
```
**Sources:** [src/config/loader.ts:9-29](), [src/commands/config/set.ts:102-110](), [src/commands/config/show.ts:18-27]()

## Config Management Commands

### `mmx config set`
Allows users to modify specific keys in `~/.mmx/config.json` [src/commands/config/set.ts:19-22]().
*   **Key Normalization**: Supports both underscores and hyphens via `KEY_ALIASES` (e.g., `default-text-model` maps to `default_text_model`) [src/commands/config/set.ts:12-17, 47]().
*   **Validation**: Validates keys against `VALID_KEYS` and ensures specific values like `region` or `output` are valid [src/commands/config/set.ts:49-93]().
*   **Side Effects**: When `api_key` is updated, the cached `region` is deleted to trigger re-detection [src/commands/config/set.ts:106-108]().

### `mmx config show`
Displays the currently active configuration and stored defaults [src/commands/config/show.ts:9-12]().
*   **Masking**: Sensitive data like the `api_key` is passed through `maskToken()` before display [src/commands/config/show.ts:31]().
*   **Default Models**: Includes `default_text_model`, `default_speech_model`, `default_video_model`, and `default_music_model` in the output if defined in the config file [src/commands/config/show.ts:35-38]().
*   **Format**: Respects the configured `output` format (JSON or Text) via `formatOutput` [src/commands/config/show.ts:41]().

**Sources:** [src/commands/config/set.ts:1-116](), [src/commands/config/show.ts:1-43]()

---

# Page: Authentication

# Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/credentials.ts](src/auth/credentials.ts)
- [src/auth/oauth.ts](src/auth/oauth.ts)
- [src/auth/refresh.ts](src/auth/refresh.ts)
- [src/auth/resolver.ts](src/auth/resolver.ts)
- [src/auth/setup.ts](src/auth/setup.ts)
- [src/commands/auth/login.ts](src/commands/auth/login.ts)
- [src/commands/auth/logout.ts](src/commands/auth/logout.ts)
- [src/commands/auth/refresh.ts](src/commands/auth/refresh.ts)
- [src/config/loader.ts](src/config/loader.ts)
- [test/config/loader.test.ts](test/config/loader.test.ts)

</details>



The MiniMax CLI authentication subsystem manages how the tool identifies itself to MiniMax AI services. It supports two primary authentication methods: **API Key** (for server-to-server or programmatic use) and **OAuth 2.0** (for interactive user sessions). The system is designed to resolve credentials from multiple sources, prioritizing developer-provided flags and environment variables over local configuration files.

## Credential Resolution Hierarchy

When a command is executed, the CLI uses a specific resolution order to determine which token to use for the request. This logic is primarily handled by `resolveCredential` [src/auth/resolver.ts:8-31]() and guarded by `ensureAuth` [src/auth/setup.ts:27-62]().

| Priority | Source | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| 1 | **Command Flag** | The `--api-key` flag passed directly to the command. | [src/auth/resolver.ts:10-12]() |
| 2 | **OAuth Storage** | A valid or refreshed token from `~/.mmx/config.json` under the `oauth` key. | [src/auth/resolver.ts:15-19]() |
| 3 | **Config File** | A persistent API key stored in the `api_key` field of `~/.mmx/config.json`. | [src/auth/resolver.ts:22-24]() |
| 4 | **Environment** | The `MINIMAX_API_KEY` environment variable (handled during setup). | [src/auth/setup.ts:31-43]() |

For details on the resolution logic and file guards, see [Credential Resolution and Storage](#3.1).

**Sources:** [src/auth/resolver.ts:1-31](), [src/auth/setup.ts:27-62]()

---

## Authentication Methods

The CLI supports two distinct workflows for obtaining and managing credentials.

### 1. API Key Method
This method involves using a static secret key generated from the MiniMax platform. It is ideal for CI/CD environments or scripts.
- **Storage**: Stored in the `api_key` field of `config.json` [src/commands/auth/login.ts:158-162]().
- **Validation**: The CLI validates the key by attempting to fetch the user's quota via `requestJson` before saving [src/commands/auth/login.ts:140-155]().

### 2. OAuth Method (Default)
The recommended method for interactive use. It uses the OAuth 2.0 protocol to obtain short-lived access tokens and long-lived refresh tokens.
- **Flows**: Supports the **Device Authorization Grant** (RFC 8628) with PKCE [src/auth/oauth.ts:28-34]().
- **Maintenance**: Access tokens are automatically refreshed before expiration using `ensureFreshToken` [src/auth/refresh.ts:99-114]().
- **Storage**: OAuth credentials live inside the user's main `config.json` under the `oauth` subobject [src/auth/credentials.ts:4-8]().

For details on the login flows and token lifecycle, see [Login, OAuth, and Token Refresh](#3.2).

**Sources:** [src/commands/auth/login.ts:134-166](), [src/auth/oauth.ts:35-114](), [src/auth/refresh.ts:99-114](), [src/auth/credentials.ts:10-13]()

---

## Code Entity Map: Authentication Subsystem

The following diagrams map logical authentication concepts to their implementation entities.

### Authentication Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command"
        "Storage"
        "Validation"
    end

    subgraph "Code Entity Space"
        CMD["mmx auth login"] -- "executes" --> LOGIN["src/commands/auth/login.ts"]
        LOGIN -- "calls" --> OAUTH["deviceCodeLogin"]
        LOGIN -- "saves via" --> WRITE["writeConfigFile"]
        
        SETUP["ensureAuth"] -- "calls" --> LOAD["loadCredentials"]
        RESOLVE["resolveCredential"] -- "calls" --> FRESH["ensureFreshToken"]
        
        LOAD -- "reads oauth key" --> JSON["~/.mmx/config.json"]
        FRESH -- "updates" --> JSON
    end

    "User Command" -.-> CMD
    "Storage" -.-> JSON
    "Validation" -.-> FRESH
```
**Sources:** [src/auth/setup.ts:27-62](), [src/auth/credentials.ts:1-27](), [src/commands/auth/login.ts:44-119](), [src/auth/oauth.ts:35-114](), [src/auth/resolver.ts:8-31]()

### Credential Resolution Logic
```mermaid
graph TD
    START["resolveCredential(config)"] --> FLAG{"config.apiKey exists?"}
    FLAG -- "Yes" --> RET_FLAG["Return ResolvedCredential (source: flag)"]
    FLAG -- "No" --> OAUTH_CHECK{"loadCredentials()?"}
    
    OAUTH_CHECK -- "Yes" --> FRESH["ensureFreshToken(oauth)"]
    FRESH --> RET_OAUTH["Return ResolvedCredential (source: config.json)"]
    
    OAUTH_CHECK -- "No" --> FILE_KEY{"config.fileApiKey?"}
    
    FILE_KEY -- "Yes" --> RET_FILE["Return ResolvedCredential (source: config.json)"]
    FILE_KEY -- "No" --> ERR["Throw CLIError (ExitCode.AUTH)"]

    style ERR stroke-width:2px,stroke-dasharray: 5 5
```
**Sources:** [src/auth/resolver.ts:8-31](), [src/errors/codes.ts:1-20]()

---

## Security and Storage Locations

The CLI ensures credential security by centralizing storage and providing easy ways to clear sensitive data.

| File | Purpose | Location |
| :--- | :--- | :--- |
| `config.json` | Stores both persistent `api_key` and the `oauth` credential subobject [src/auth/credentials.ts:10-19](). | `~/.mmx/config.json` [src/auth/setup.ts:107]() |

- **Permissions**: Configuration files are written with `0o600` permissions (read/write for owner only) [src/config/loader.ts:27]().
- **Exclusivity**: OAuth and API keys are treated as mutually exclusive during login; saving one will drop the other from the configuration [src/commands/auth/login.ts:157-160]().
- **Logout**: The `auth logout` command uses `clearCredentials` to remove the `oauth` subobject and manually deletes the `api_key` field [src/commands/auth/logout.ts:37-47]().

**Sources:** [src/auth/credentials.ts:1-27](), [src/commands/auth/login.ts:157-163](), [src/config/loader.ts:23-29](), [src/commands/auth/logout.ts:7-49]()

---

# Page: Credential Resolution and Storage

# Credential Resolution and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/resolver.ts](src/auth/resolver.ts)
- [src/auth/types.ts](src/auth/types.ts)
- [src/commands/auth/logout.ts](src/commands/auth/logout.ts)
- [src/config/loader.ts](src/config/loader.ts)
- [src/config/paths.ts](src/config/paths.ts)
- [test/auth/credentials.test.ts](test/auth/credentials.test.ts)
- [test/auth/resolver.test.ts](test/auth/resolver.test.ts)
- [test/config/loader.test.ts](test/config/loader.test.ts)

</details>



The `mmx-cli` implements a multi-tiered authentication system that allows users to authenticate via long-lived API keys or temporary OAuth tokens. The core logic resides in `src/auth/resolver.ts`, which evaluates credentials based on a strict priority chain to determine the active token for every API request.

## Credential Resolution Priority

The function `resolveCredential` [src/auth/resolver.ts:8-31]() is responsible for finding a valid token. It checks three primary sources in descending order of priority. If no credentials are found in any tier, it throws a `CLIError` with `ExitCode.AUTH` [src/auth/resolver.ts:26-30]().

| Priority | Source | Description | `method` | `source` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Command Flag** | The `--api-key` flag passed directly to a command (e.g., via `config.apiKey`). | `api-key` | `flag` |
| 2 | **OAuth File** | Stored in the credentials file (resolved via `loadCredentials`). | `oauth` | `config.json`* |
| 3 | **Config File** | An API key saved in the configuration (e.g., via `config.fileApiKey`). | `api-key` | `config.json` |

*\*Note: OAuth credentials are managed via `loadCredentials` [src/auth/credentials.ts:3](). While historically separated, current logout and resolution logic interacts with the `config.json` context.*

### Resolution Logic Flow

The following diagram illustrates how `resolveCredential` [src/auth/resolver.ts:8-31]() traverses the available data sources.

**Credential Resolution Lifecycle**
```mermaid
graph TD
    A["resolveCredential(config)"] --> B{"config.apiKey exists?"}
    B -- "Yes" --> C["Return ResolvedCredential<br/>(source: 'flag', method: 'api-key')"]
    B -- "No" --> D["loadCredentials()"]
    D --> E{"OAuth data exists?"}
    E -- "Yes" --> F["ensureFreshToken(oauth)"]
    F --> G["Return ResolvedCredential<br/>(source: 'config.json', method: 'oauth')"]
    E -- "No" --> H{"config.fileApiKey exists?"}
    H -- "Yes" --> I["Return ResolvedCredential<br/>(source: 'config.json', method: 'api-key')"]
    H -- "No" --> J["Throw CLIError<br/>(ExitCode.AUTH)"]
```
**Sources:** [src/auth/resolver.ts:8-31](), [test/auth/resolver.test.ts:42-67](), [src/auth/types.ts:5-9]()

## Credential Storage Management

Credentials for OAuth sessions and API keys are persisted within the configuration directory, typically `~/.mmx` [src/config/paths.ts:4-8](). This directory is created with restricted permissions (`0o700`) [src/config/paths.ts:18]().

### Key Functions
- `loadCredentials()`: Retrieves stored OAuth credentials [src/auth/credentials.ts:3]().
- `saveCredentials(creds)`: Persists OAuth credentials to the storage layer [src/auth/credentials.ts:2]().
- `clearCredentials()`: Removes stored OAuth credentials [src/auth/credentials.ts:2]().
- `getConfigDir()`: Resolves the base directory for all auth and config files, respecting the `MMX_CONFIG_DIR` environment variable [src/config/paths.ts:6-9]().
- `writeConfigFile(data)`: Writes configuration data to disk using an atomic swap pattern (writing to `.tmp` first) and enforcing `0o600` permissions [src/config/loader.ts:23-29]().

### Security and Permissions
The CLI enforces strict filesystem security to protect sensitive tokens:
1. **Directory Permissions**: The configuration directory is initialized with mode `0o700` (read/write/execute for owner only) [src/config/paths.ts:18]().
2. **File Permissions**: When writing the configuration file, `writeConfigFile` uses mode `0o600` [src/config/loader.ts:27]().
3. **Logout Procedure**: The `auth logout` command explicitly clears both OAuth tokens via `clearCredentials()` and removes the `api_key` from the configuration file using `writeConfigFile` [src/commands/auth/logout.ts:37-47]().

**Storage Entity Mapping**
```mermaid
graph LR
    subgraph "Filesystem Space"
        DIR["~/.mmx/ (mode: 0o700)"]
        CONF["~/.mmx/config.json (mode: 0o600)"]
        TMP["~/.mmx/config.json.tmp"]
    end

    subgraph "Code Entity Space"
        EC["ensureConfigDir()"]
        LC["loadCredentials()"]
        WC["writeConfigFile(data)"]
        CC["clearCredentials()"]
    end

    EC -->|"mkdir(0o700)"| DIR
    LC -.->|"reads"| CONF
    WC -->|"writeFileSync(0o600)"| TMP
    TMP -->|"renameSync"| CONF
    CC -->|"modifies/deletes"| CONF
```
**Sources:** [src/config/paths.ts:6-19](), [src/config/loader.ts:23-29](), [src/commands/auth/logout.ts:19-48](), [test/auth/credentials.test.ts:31-61]()

## Data Structures

The authentication system uses specific types defined in `src/auth/types.ts` and `src/config/schema.ts` to ensure consistency during resolution and storage.

### `CredentialFile` (OAuthCredentials)
This represents the structure of stored OAuth data, including tokens and expiration metadata.
```typescript
export interface CredentialFile {
  access_token: string;
  refresh_token: string;
  expires_at: string; // ISO 8601 string
  token_type: 'Bearer';
  account?: string;
}
```
**Sources:** [src/auth/types.ts:3](), [test/auth/credentials.test.ts:32-38]()

### `ResolvedCredential`
This is the internal object used by the HTTP client after resolution is complete.
```typescript
export interface ResolvedCredential {
  token: string;
  method: AuthMethod; // 'api-key' | 'oauth'
  source: string;     // e.g., 'flag' or 'config.json'
}
```
**Sources:** [src/auth/types.ts:5-9]()

## Error Handling and Validation

Credential resolution and management can trigger errors if the environment is not properly configured or credentials are missing.

- **Missing Credentials**: If `resolveCredential` fails to find any token, it throws a `CLIError` with a helpful message directing the user to either run `mmx auth login` or provide a `--api-key` [src/auth/resolver.ts:26-30]().
- **Corrupted Config**: `readConfigFile` catches JSON syntax errors and issues a warning to the user to reset their configuration [src/config/loader.ts:14-20]().
- **Logout Verification**: The `auth logout` command checks for the existence of credentials before attempting to clear them, providing feedback if no credentials were found [src/commands/auth/logout.ts:32-35]().
- **Dry Run Support**: The logout process supports a `--dry-run` flag, allowing users to see which credentials (OAuth or API Key) *would* be removed without modifying the filesystem [src/commands/auth/logout.ts:24-30]().

**Sources:** [src/auth/resolver.ts:26-30](), [src/config/loader.ts:9-21](), [src/commands/auth/logout.ts:24-48]()

---

# Page: Login, OAuth, and Token Refresh

# Login, OAuth, and Token Refresh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/credentials.ts](src/auth/credentials.ts)
- [src/auth/oauth.ts](src/auth/oauth.ts)
- [src/auth/refresh.ts](src/auth/refresh.ts)
- [src/auth/setup.ts](src/auth/setup.ts)
- [src/commands/auth/login.ts](src/commands/auth/login.ts)
- [src/commands/auth/refresh.ts](src/commands/auth/refresh.ts)
- [src/commands/auth/status.ts](src/commands/auth/status.ts)
- [src/commands/quota/show.ts](src/commands/quota/show.ts)
- [src/config/detect-region.ts](src/config/detect-region.ts)
- [test/auth/oauth.test.ts](test/auth/oauth.test.ts)
- [test/auth/timeout-fix.test.ts](test/auth/timeout-fix.test.ts)
- [test/commands/auth/login.test.ts](test/commands/auth/login.test.ts)
- [test/commands/auth/logout.test.ts](test/commands/auth/logout.test.ts)
- [test/commands/auth/refresh.test.ts](test/commands/auth/refresh.test.ts)

</details>



This page details the implementation of the `mmx auth login` command and the underlying mechanisms for OAuth 2.0 flows, PKCE-secured device code authorization, region detection, and automatic token maintenance.

## Authentication Overview

The CLI supports two primary methods of persistent authentication:
1.  **API Key**: Manual entry of a static key, stored in the global configuration file.
2.  **OAuth**: Dynamic credential acquisition via the Device Authorization Grant flow, stored in the configuration file under the `oauth` subobject.

The authentication logic is primarily orchestrated in `src/commands/auth/login.ts` and `src/auth/setup.ts`.

### Login Data Flow

The `auth login` command handles interactive and non-interactive flows. It checks for existing environment variables before prompting for persistent storage.

**Title: Login Command Logic Flow**
```mermaid
graph TD
    Start["mmx auth login"] --> CheckEnv["Check MINIMAX_API_KEY env"]
    CheckEnv -- "Exists" --> Confirm["Prompt: Save to config?"]
    Confirm -- "Yes" --> SaveConfig["persistApiKey()"]
    CheckEnv -- "Not Set" --> ResolveMethod["pickAuthMethod()"]

    ResolveMethod -- "api-key" --> ValidateKey["detectRegion(key)"]
    ValidateKey -- "Success" --> SaveConfigAPI["writeConfigFile(api_key)"]
    
    ResolveMethod -- "oauth-global / oauth-cn" --> DeviceFlow["deviceCodeLogin(region)"]
    
    DeviceFlow --> SaveCreds["writeConfigFile(oauth)"]
    
    SaveConfigAPI --> ShowDashboard["showDashboardAfterLogin()"]
    SaveCreds --> ShowDashboard
    ShowDashboard --> End["Login Complete"]
```
Sources: [src/commands/auth/login.ts:59-118](), [src/auth/setup.ts:27-62](), [src/config/detect-region.ts:42-65]()

---

## OAuth Implementation

The OAuth implementation in `src/auth/oauth.ts` uses the **OAuth 2.0 Device Authorization Grant** (RFC 8628) enhanced with **PKCE** (Proof Key for Code Exchange) for improved security.

### Device Code Flow with PKCE
When `deviceCodeLogin` is invoked, the CLI performs the following steps:
1.  **PKCE Generation**: Generates a `code_verifier` (32 random bytes) and a `code_challenge` using SHA-256 [src/auth/oauth.ts:38-40]().
2.  **Request Device Code**: Sends a POST request to `/oauth2/device/code` with the `code_challenge` and `client_id` [src/auth/oauth.ts:43-53]().
3.  **User Interaction**: Opens the system default browser to the `verification_uri` and displays the `user_code` [src/auth/oauth.ts:69-72]().
4.  **Polling**: Polls the `/oauth2/token` endpoint at the interval specified by the server [src/auth/oauth.ts:78-90]().
5.  **Token Exchange**: Once the user approves, the server returns the `access_token` and `refresh_token`. The CLI provides the `code_verifier` during this final exchange to complete the PKCE handshake [src/auth/oauth.ts:84-89]().

**Title: OAuth Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        OAuthFunc["deviceCodeLogin()"]
        PKCE["createHash('sha256')"]
        TokenReq["fetch('/oauth2/token')"]
        Browser["openBrowser()"]
    end

    subgraph "OAuth Protocol Space"
        DevCode["device_code"]
        UserCode["user_code"]
        Verifier["code_verifier"]
        Challenge["code_challenge"]
        GrantType["urn:ietf:params:oauth:grant-type:device_code"]
    end

    OAuthFunc --> PKCE
    PKCE -.-> Challenge
    OAuthFunc --> Browser
    Browser -.-> UserCode
    OAuthFunc --> TokenReq
    TokenReq -.-> Verifier
    TokenReq -.-> GrantType
```
Sources: [src/auth/oauth.ts:35-114](), [src/auth/oauth.ts:124-134]()

---

## Region Detection

When a user logs in with an API key, the CLI automatically detects the correct region (Global vs China) using `detectRegion` in `src/config/detect-region.ts`.

1.  **Dual Probing**: The CLI sends concurrent requests to both region endpoints [src/config/detect-region.ts:45-50]().
2.  **Auth Style Fallback**: For each region, it tries both `Authorization: Bearer` and `x-api-key` headers to ensure compatibility with different key types [src/config/detect-region.ts:19-24]().
3.  **Validation**: A region is considered valid only if the `/v1/token_plan/remains` endpoint returns a `status_code: 0` [src/config/detect-region.ts:31-34]().

Sources: [src/config/detect-region.ts:10-40](), [test/auth/timeout-fix.test.ts:24-103]()

---

## Token Refresh Mechanism

OAuth tokens are maintained in `src/auth/refresh.ts`. The CLI ensures requests use valid tokens by checking expiration before execution.

### Automatic Refresh (`ensureFreshToken`)
The `ensureFreshToken` function is the primary guard for OAuth credentials:
*   **Proactive Refresh**: If the token expires within **5 minutes**, a refresh is triggered [src/auth/refresh.ts:12](), [src/auth/refresh.ts:101]().
*   **Retry Logic**: The refresh request includes a 10-second timeout and retries up to 2 times on network failures [src/auth/refresh.ts:9-11](), [src/auth/refresh.ts:34-48]().
*   **Persistence**: New tokens are automatically saved back to the configuration file via `saveCredentials` [src/auth/refresh.ts:112]().

### Manual Refresh Command
Users can manually trigger this process using `mmx auth refresh` [src/commands/auth/refresh.ts:11-13](). This command loads credentials, performs the exchange, and updates the configuration file with the new expiration timestamp [src/commands/auth/refresh.ts:19-45]().

Sources: [src/auth/refresh.ts:27-114](), [src/commands/auth/refresh.ts:11-59]()

---

## Authentication Commands

### auth status
Displays the current authentication state by checking the resolution order (flags → env → config). It reports the active region, the authentication method (API Key or OAuth), and masked credentials [src/commands/auth/status.ts:21-60](). It also attempts to fetch a quota snapshot to verify the session [src/commands/auth/status.ts:62-70]().

### auth logout
Clears local credentials and removes the `oauth` subobject and `api_key` from `~/.mmx/config.json` via `clearCredentials()` [src/auth/credentials.ts:21-26]().

### auth login (API Key Method)
When using `--api-key`, the CLI:
1.  **Validation**: Attempts to call the quota endpoint to ensure the key is valid [src/commands/auth/login.ts:147-155]().
2.  **Exclusivity**: Deletes any existing `oauth` block to ensure the API key becomes the single source of truth [src/commands/auth/login.ts:157-162]().

**Title: Credential Storage Mapping**
```mermaid
graph TD
    subgraph "Storage Entities"
        ConfigJSON["~/.mmx/config.json"]
    end

    subgraph "Auth Logic"
        SaveAPI["writeConfigFile()"]
        SaveOAuth["saveCredentials()"]
        LoadCreds["loadCredentials()"]
    end

    subgraph "Config Structure"
        AK["api_key"]
        subgraph "oauth subobject"
            AT["access_token"]
            RT["refresh_token"]
            EXP["expires_at"]
        end
    end

    SaveAPI --> ConfigJSON
    ConfigJSON --- AK
    
    SaveOAuth --> ConfigJSON
    ConfigJSON --- AT
    ConfigJSON --- RT
    ConfigJSON --- EXP
    
    LoadCreds --> ConfigJSON
```
Sources: [src/auth/credentials.ts:10-26](), [src/commands/auth/login.ts:157-163](), [src/auth/setup.ts:90-101]()

---

## Summary of Key Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `deviceCodeLogin` | `src/auth/oauth.ts` | Orchestrates PKCE-based Device Authorization Grant flow. |
| `detectRegion` | `src/config/detect-region.ts` | Probes API endpoints to determine the correct region for an API key. |
| `ensureFreshToken` | `src/auth/refresh.ts` | Checks expiration and refreshes OAuth tokens transparently before API calls. |
| `refreshAccessToken` | `src/auth/refresh.ts` | Performs the `refresh_token` grant request with retry and 10s timeout logic. |
| `ensureAuth` | `src/auth/setup.ts` | Middleware/Guard that ensures valid credentials exist before command execution. |

Sources: [src/auth/oauth.ts:35](), [src/config/detect-region.ts:42](), [src/auth/refresh.ts:99](), [src/auth/refresh.ts:27](), [src/auth/setup.ts:27]()

---

# Page: AI Generation Commands

# AI Generation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [skill/SKILL.md](skill/SKILL.md)
- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/music/generate.ts](src/commands/music/generate.ts)
- [src/commands/speech/synthesize.ts](src/commands/speech/synthesize.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)

</details>



This page provides a high-level overview of the generative AI capabilities within the MiniMax CLI (`mmx`). The CLI organizes these capabilities into specialized resource groups, each targeting a specific modality of the MiniMax platform.

The `CommandRegistry` maps these natural language resources to their respective implementation files [src/registry.ts:9-18](). Each command group supports a common set of global flags defined in `GLOBAL_OPTIONS` (like `--api-key` and `--region`) but features unique flags tailored to its specific media type [src/command.ts:44-57]().

### Command Mapping Architecture

The following diagram bridges the user-facing command space to the internal code structure and specific command implementations.

**Command to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["mmx text chat"]
        B["mmx image generate"]
        C["mmx video generate"]
        D["mmx speech synthesize"]
        E["mmx music generate"]
        F["mmx vision describe"]
        G["mmx search query"]
    end

    subgraph "Code Entity Space (src/commands/)"
        A1["text/chat.ts"]
        B1["image/generate.ts"]
        C1["video/generate.ts"]
        D1["speech/synthesize.ts"]
        E1["music/generate.ts"]
        F1["vision/describe.ts"]
        G1["search/query.ts"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1
```
Sources: [src/registry.ts:9-18](), [skill/SKILL.md:46-230](), [README.md:65-132]()

---

### Text Chat
The `text chat` command is the primary interface for Large Language Model (LLM) interaction, defaulting to the `MiniMax-M2.7` model [skill/SKILL.md:49](). It constructs a `ChatRequest` using a messages API that supports multi-turn conversations and system prompts [skill/SKILL.md:57-59]().

*   **Key Features**: SSE streaming with `thinking` block handling, tool-calling support via `ChatTool` [skill/SKILL.md:65](), and automatic TTY detection for streaming [skill/SKILL.md:64]().
*   **For details, see [Text Chat](#4.1)**.

### Image Generation
The `image generate` command utilizes the `image-01` model to create visual content from text prompts [src/commands/image/generate.ts:18](). It supports parameters including aspect ratios, seeds, and subject references for character consistency [src/commands/image/generate.ts:23-30]().

*   **Key Features**: Character consistency via `subject_reference` [src/commands/image/generate.ts:106-129](), local file to Data URI conversion for reference images [src/commands/image/generate.ts:124](), and prompt optimization [src/commands/image/generate.ts:28]().
*   **For details, see [Image Generation](#4.2)**.

### Video Generation
The `video generate` command interfaces with the `MiniMax-Hailuo` model series [src/commands/video/generate.ts:17](). Video generation is an asynchronous process; the CLI submits a `VideoRequest` and can either return a task ID immediately (`--async`) or use a polling engine to wait for completion [src/commands/video/generate.ts:133-150]().

*   **Key Features**: Image-to-video (I2V) via `first_frame_image` [src/commands/video/generate.ts:91-93](), Start-End-Frame (SEF) interpolation [src/commands/video/generate.ts:96-105](), and automatic polling via `poll()` [src/commands/video/generate.ts:143-150]().
*   **For details, see [Video Generation](#4.3)**.

### Speech Synthesis
The `speech synthesize` command provides high-definition text-to-speech (TTS) capabilities using models like `speech-2.8-hd` [src/commands/speech/synthesize.ts:18](). It populates a `SpeechRequest` with detailed `voice_setting` and `audio_setting` objects [src/commands/speech/synthesize.ts:72-89]().

*   **Key Features**: Streaming raw audio to stdout [src/commands/speech/synthesize.ts:106-110](), subtitle generation and SRT file conversion [src/commands/speech/synthesize.ts:122-148](), and custom pronunciation dictionaries [src/commands/speech/synthesize.ts:94-99]().
*   **For details, see [Speech Synthesis](#4.4)**.

### Music Generation
The `music generate` command uses the `music-2.6` model to synthesize full musical tracks [src/commands/music/generate.ts:18](). It translates granular flags like genre, mood, and BPM into a structured prompt for the model [src/commands/music/generate.ts:105-112]().

*   **Key Features**: Instrumental mode (native or lyrics-workaround) [src/commands/music/generate.ts:26](), `lyrics-optimizer` for auto-generating song words [src/commands/music/generate.ts:25](), and reference-based cover generation via `mmx music cover` [README.md:113-116]().
*   **For details, see [Music Generation](#4.5)**.

### Vision and Search
The CLI includes specialized utility commands for multimodal understanding and real-time data retrieval.

*   **Vision**: The `vision describe` command allows the VLM (Vision-Language Model) to analyze images via local paths, URLs, or existing `file_id` references [README.md:121-124]().
*   **Search**: The `search query` command provides access to MiniMax-powered web search, supporting organic results and machine-readable JSON output [README.md:129-131]().
*   **For details, see [Vision and Search](#4.6)**.

---

### Request Lifecycle Overview

Generative commands follow a standardized internal lifecycle to transform CLI flags into API-ready payloads and handle the resulting data (files, streams, or task IDs).

**Internal Request Lifecycle**
```mermaid
graph TD
    subgraph "CLI Entry"
        Start["User Command"] --> Parse["parseFlags()"]
    end

    subgraph "Preparation"
        Parse --> Auth["resolveCredential()"]
        Auth --> Build["Construct Request Object (e.g., SpeechRequest)"]
        Build --> Encode["resolveImageInput() / localFileToDataUri()"]
    end

    subgraph "Execution"
        Encode --> HTTP["request() / requestJson()"]
        HTTP --> Stream["pipeAudioStream() / pipeChatStream()"]
        HTTP --> Polling["poll() (src/polling/poll.ts)"]
    end

    subgraph "Output"
        Stream --> Render["formatOutput()"]
        Polling --> Save["saveAudioOutput() / downloadFile()"]
    end
```
Sources: [src/commands/video/generate.ts:92-143](), [src/commands/speech/synthesize.ts:72-119](), [src/commands/image/generate.ts:124-156](), [skill/SKILL.md:32-41]()

---

# Page: Text Chat

# Text Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/commands/text/repl.ts](src/commands/text/repl.ts)
- [src/registry.ts](src/registry.ts)
- [test/commands/text/chat.test.ts](test/commands/text/chat.test.ts)
- [test/commands/text/repl.test.ts](test/commands/text/repl.test.ts)

</details>



The `mmx text chat` command provides a command-line interface to the MiniMax Messages API. It supports complex message aggregation from multiple sources, tool-calling definitions, and a specialized Server-Sent Events (SSE) streaming implementation that handles model "thinking" blocks with a dynamic terminal indicator.

## Message Aggregation and Parsing

Before a request is dispatched, the CLI aggregates message data from three potential sources: direct flags, a JSON file, or a system prompt flag. This logic is encapsulated in the `parseMessages` function [src/commands/text/chat.ts:97-147]().

### Parsing Logic
1.  **System Prompt**: If `--system` is provided, it is stored as the primary system instruction [src/commands/text/chat.ts:101-103]().
2.  **Messages File**: If `--messages-file` is provided (or `-` for stdin), the CLI reads and parses a JSON array of `ChatMessage` objects [src/commands/text/chat.ts:105-118]().
    *   If a message in the file has the role `system`, it overrides any previously set system prompt [src/commands/text/chat.ts:112-113]().
3.  **Direct Messages**: The `--message` flag (aliased as `--prompt`) can be repeated [src/commands/text/chat.ts:121-124]().
    *   **Role Prefixing**: Messages prefixed with `role:` (e.g., `assistant:How can I help?`) are parsed into their respective roles (`system`, `user`, or `assistant`) [src/commands/text/chat.ts:128-138]().
    *   **Implicit User Role**: Any string without a valid role prefix is treated as a `user` message [src/commands/text/chat.ts:141-142]().

### ChatRequest Construction
The aggregated messages are transformed into a `ChatRequest` object [src/types/api.ts:12]().

| Field | Source / Logic | Default |
| :--- | :--- | :--- |
| `model` | `--model` flag or `config.defaultTextModel` | `MiniMax-M2.7` [src/commands/text/chat.ts:198-200]() |
| `messages` | Aggregated from `--message` and `--messages-file` | Required [src/commands/text/chat.ts:183-196]() |
| `system` | Aggregated from `--system` or file | Optional [src/commands/text/chat.ts:146]() |
| `max_tokens`| `--max-tokens` flag | `4096` [src/commands/text/chat.ts:166]() |
| `temperature`| `--temperature` flag | API Default [src/commands/text/chat.ts:167]() |
| `stream` | `--stream` flag or TTY detection | `true` in TTY [src/commands/text/chat.ts:169]() |
| `tools` | Parsed from `--tool` (JSON string or file path) | Optional [src/commands/text/chat.ts:170]() |

**Sources:** [src/commands/text/chat.ts:97-147](), [src/commands/text/chat.ts:198-215](), [src/types/api.ts:10-16]()

## Execution Flow

The following diagram bridges the user-facing command flags to the internal `ChatRequest` construction and HTTP dispatch.

### Text Chat Request Lifecycle
```mermaid
graph TD
  subgraph "Natural Language Space (User Input)"
    A["--message 'user:Hello'"]
    B["--system 'Be helpful'"]
    C["--tool './tool.json'"]
  end

  subgraph "Code Entity Space (src/commands/text/chat.ts)"
    D["parseMessages()"]
    E["defineCommand.run()"]
    F["ChatRequest Object"]
    G["chatEndpoint()"]
    H["request()"]
  end

  A --> D
  B --> D
  D --> E
  C --> E
  E --> F
  F --> H
  G --> H
  H --> I["MiniMax API"]
```
**Sources:** [src/commands/text/chat.ts:179-220](), [src/client/endpoints.ts:3](), [src/client/http.ts:15]()

## SSE Streaming and Thinking Blocks

The CLI uses `parseSSE` [src/client/stream.ts:4]() to process the response stream. It implements a specific state machine to handle "thinking" blocks (chain-of-thought) separately from the final response text.

### Thinking Indicator
When the model is in a "thinking" state, the CLI displays a `ThinkingIndicator` [src/commands/text/chat.ts:45](). This class manages a Braille-based spinner and a color-cycling label using HSL-to-RGB conversion to provide visual feedback during long generation tasks [src/commands/text/chat.ts:69-89]().

### Thinking vs. Response Handling
The behavior changes based on terminal interactivity and output formatting [src/commands/text/chat.ts:223-228]():

1.  **Interactive TTY Mode**:
    *   The `ThinkingIndicator` is started when a `thinking` block begins [src/commands/text/chat.ts:245]().
    *   Once `text` content arrives, the indicator is stopped [src/commands/text/chat.ts:251](), and the actual response is streamed to `stdout`.
2.  **Non-TTY Mode (Piping)**:
    *   Thinking blocks and metadata are suppressed or directed to `stderr` if verbose [src/commands/text/chat.ts:246]().
    *   Only the final `text` content is written to `stdout` [src/commands/text/chat.ts:256](), allowing the output to be piped to other utilities.

### Stream Event Handling Logic
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Thinking : "type: content_block_delta (delta.type: thinking_delta)"
    Thinking --> Thinking : "Update ThinkingIndicator"
    Thinking --> Response : "type: content_block_delta (delta.type: text_delta)"
    Response --> Response : "Stream to stdout"
    Response --> [*] : "event: [DONE]"
```
**Sources:** [src/commands/text/chat.ts:235-270](), [src/client/stream.ts:4-30]()

## Tool Calling Support

The `--tool` flag allows users to pass function definitions to the model. The CLI attempts to parse each tool entry [src/commands/text/chat.ts:204-214]():
1.  **Inline JSON**: If the string starts with `{`, it is parsed directly as JSON.
2.  **File Path**: Otherwise, the CLI treats the string as a file path, reads the file contents, and parses them.

This allows for flexible usage:
*   `mmx text chat --tool '{"type":"function",...}'`
*   `mmx text chat --tool ./search_tool.json`

**Sources:** [src/commands/text/chat.ts:170](), [src/commands/text/chat.ts:204-214]()

## Interactive REPL Mode

In addition to the one-shot `chat` command, the CLI provides an interactive REPL (Read-Eval-Print Loop) via `mmx text repl` [src/commands/text/repl.ts:1]().

### Key Features
*   **Custom Line Editor**: Implements `LineEditor` [src/commands/text/repl.ts:67]() with raw-mode keypress handling, history support, and ANSI escape sequences for cursor movement [src/commands/text/repl.ts:100-205]().
*   **Slash Commands**: Supports special commands like `/clear` (reset history), `/system` (change prompt), and `/model` (switch model) [src/commands/text/repl.ts:29-37]().
*   **Context Persistence**: Maintains a `ReplState` object containing the full conversation history to provide context for subsequent messages [src/commands/text/repl.ts:54-61]().

**Sources:** [src/commands/text/repl.ts:1-61](), [src/commands/text/repl.ts:316-350]()

## Non-Interactive Behavior

When the CLI detects a non-interactive environment (e.g., `config.nonInteractive` is set), it modifies its behavior:
*   **Prompting**: If no messages are provided via flags, it fails immediately [src/commands/text/chat.ts:194]() instead of showing an interactive prompt [src/commands/text/chat.ts:185-187]().
*   **Streaming**: Streaming is disabled by default for non-TTY output unless the `--stream` flag is explicitly provided [src/commands/text/chat.test.ts:149-196]().

**Sources:** [src/commands/text/chat.ts:183-196](), [src/utils/env.ts:18](), [test/commands/text/chat.test.ts:149-196]()

---

# Page: Image Generation

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)
- [src/utils/image.ts](src/utils/image.ts)
- [test/commands/image/generate.test.ts](test/commands/image/generate.test.ts)
- [test/commands/video/generate.test.ts](test/commands/video/generate.test.ts)

</details>



The `mmx image generate` command provides a high-level interface for the `image-01` and `image-01-live` models, supporting prompt-based generation, aspect ratio configuration, custom dimensions, and subject-reference integration with local or remote images.

## Overview

The command follows a lifecycle of prompt acquisition, dimension validation, request construction (including base64 encoding for local assets), API submission, and a managed output loop for either base64-embedded images or remote URL downloads.

### Data Flow and Implementation

The generation process is encapsulated within the `run` function of the command definition [src/commands/image/generate.ts:51-180]().

#### 1. Prompt Acquisition
The CLI first attempts to resolve the prompt from the `--prompt` flag or the first positional argument [src/commands/image/generate.ts:52-52](). It then calls `promptOrFail`, which handles interactive input if the prompt is missing or throws an error in non-interactive environments [src/commands/image/generate.ts:54-61]().

#### 2. Dimension Validation
The command enforces specific constraints for custom dimensions:
- **Coupling**: Both `--width` and `--height` must be specified together [src/commands/image/generate.ts:67-72]().
- **Range**: Values must be between 512 and 2048 pixels [src/commands/image/generate.ts:75-77]().
- **Alignment**: Values must be multiples of 8 [src/commands/image/generate.ts:78-80]().
- **Precedence**: If custom dimensions are provided, the `aspect_ratio` field in the request is omitted [src/commands/image/generate.ts:96-96]().

#### 3. Subject Reference Parsing
The `--subject-ref` flag allows users to provide a comma-separated string (e.g., `type=character,image=./me.jpg`) [src/commands/image/generate.ts:106-114](). 
- **Remote Images**: If the `image` parameter starts with `http`, it is assigned to `image_url` [src/commands/image/generate.ts:121-122]().
- **Local Images**: Local files are resolved and converted to a base64-encoded Data URI using `localFileToDataUri` [src/commands/image/generate.ts:124-124]().
- **MIME Mapping**: The utility maps `.jpg`, `.jpeg`, `.png`, and `.webp` extensions to their respective MIME types [src/utils/image.ts:6-11]().

#### 4. ImageRequest Construction
The `ImageRequest` object is populated with the model (`image-01`), the prompt, optional `seed`, `prompt_optimizer`, and `aigc_watermark` settings [src/commands/image/generate.ts:93-104]().

#### 5. Output Management
The command supports two response formats defined by `--response-format`:
- **URL (Default)**: The CLI iterates through the `image_urls` and utilizes `downloadFile` to stream images to the target directory [src/commands/image/generate.ts:165-174]().
- **Base64**: The CLI decodes the `image_base64` string directly and writes it to disk using `writeFileSync` with the `'base64'` encoding [src/commands/image/generate.ts:154-156]().

**Sources:** [src/commands/image/generate.ts:1-180](), [src/utils/image.ts:6-48](), [src/files/download.ts:1-64]()

---

## Logical Flow: Generation to Disk

This diagram illustrates the transition from user input (Natural Language and local files) to the internal API structures and final filesystem artifacts.

### From Prompt to Image Files
```mermaid
graph TD
    subgraph "User_Input_Space"
        A["User Prompt / Flags"]
        B["Local Image File"]
    end

    subgraph "Code_Entity_Space"
        C["run() in src/commands/image/generate.ts"]
        D["ImageRequest (interface)"]
        E["localFileToDataUri() in src/utils/image.ts"]
        F["requestJson() in src/client/http.ts"]
    end

    subgraph "Network_and_Storage"
        G["imageEndpoint() in src/client/endpoints.ts"]
        H["downloadFile() in src/files/download.ts"]
        I["Local Filesystem (.jpg/.png)"]
    end

    A --> C
    B --> E
    E -- "base64 Data URI" --> D
    C --> D
    D -- "POST ImageRequest" --> G
    G -- "ImageResponse" --> F
    F -- "URL Loop" --> H
    F -- "Base64 Loop" --> I
    H --> I
```
**Sources:** [src/commands/image/generate.ts:51-180](), [src/utils/image.ts:13-18](), [src/client/http.ts:4-4](), [src/client/endpoints.ts:5-5]()

---

## Technical Details

### Command Options

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--prompt` | `string` | The text description for generation. (Required) [src/commands/image/generate.ts:22-22]() |
| `--aspect-ratio` | `string` | Target ratio (e.g., `16:9`, `1:1`). Ignored if width/height set. [src/commands/image/generate.ts:23-23]() |
| `--n` | `number` | Number of images to generate (default: 1). [src/commands/image/generate.ts:24-24]() |
| `--width` / `--height` | `number` | Custom dimensions (512-2048, multiple of 8). [src/commands/image/generate.ts:26-27]() |
| `--subject-ref` | `string` | Format: `type=character,image=path-or-url`. [src/commands/image/generate.ts:30-30]() |
| `--response-format` | `string` | `url` (download) or `base64` (embed). [src/commands/image/generate.ts:32-32]() |
| `--out-dir` | `string` | Target directory for downloads. [src/commands/image/generate.ts:33-33]() |

**Sources:** [src/commands/image/generate.ts:21-35]()

### Request Execution Logic
The CLI uses the `requestJson` helper to communicate with the `imageEndpoint` [src/commands/image/generate.ts:134-139]().

```mermaid
sequenceDiagram
    participant CLI as "mmx image generate"
    participant API as "MiniMax API"
    participant FS as "Filesystem"

    CLI->>CLI: "Parse --subject-ref"
    Note over CLI: "If local, convert via localFileToDataUri()"
    CLI->>API: "POST /v1/image_generation (ImageRequest)"
    API-->>CLI: "200 OK (ImageResponse)"
    alt "response_format == 'base64'"
        CLI->>FS: "writeFileSync(dest, data, 'base64')"
    else "response_format == 'url'"
        loop "For each URL in data.image_urls"
            CLI->>FS: "mkdirSync (out-dir)"
            CLI->>API: "GET image_url"
            API-->>CLI: "Binary Data"
            CLI->>FS: "downloadFile (stream to disk)"
        end
    end
    CLI->>CLI: "formatOutput (saved paths)"
```
**Sources:** [src/commands/image/generate.ts:134-176](), [src/utils/image.ts:13-18](), [src/files/download.ts:6-24]()

---

## Error Handling and Constraints
- **Dimension Mismatch**: Providing `--width` without `--height` (or vice versa) throws a `CLIError` with `ExitCode.USAGE` [src/commands/image/generate.ts:67-72]().
- **Output Conflict**: Using `--out` (exact path) with `--n > 1` is prohibited to prevent file collisions; users are directed to `--out-dir` [src/commands/image/generate.ts:87-89]().
- **Invalid Dimensions**: Dimensions outside the 512-2048 range or not divisible by 8 trigger usage errors [src/commands/image/generate.ts:74-84]().
- **File Overwrites**: If the target path exists, a warning is printed to `stderr` before proceeding [src/commands/image/generate.ts:152-153]().

**Sources:** [src/commands/image/generate.ts:63-89](), [src/commands/image/generate.ts:151-153]()

---

# Page: Video Generation

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/video/download.ts](src/commands/video/download.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)
- [src/commands/video/task-get.ts](src/commands/video/task-get.ts)
- [src/polling/poll.ts](src/polling/poll.ts)
- [test/commands/auth/status.test.ts](test/commands/auth/status.test.ts)
- [test/commands/image/generate.test.ts](test/commands/image/generate.test.ts)
- [test/commands/quota/show.test.ts](test/commands/quota/show.test.ts)
- [test/commands/video/download.test.ts](test/commands/video/download.test.ts)
- [test/commands/video/generate.test.ts](test/commands/video/generate.test.ts)
- [test/commands/video/task-get.test.ts](test/commands/video/task-get.test.ts)

</details>



The `mmx video` command group provides tools for generating videos using MiniMax models (e.g., Hailuo-2.3), tracking generation tasks, and retrieving the resulting media files. Video generation is an asynchronous process involving a task submission, a polling phase, and a final file download.

## Video Generation Lifecycle

The `mmx video generate` command handles the end-to-end flow of creating a video. This includes encoding local images for image-to-video (I2V) or start-end-frame (SEF) tasks, submitting a `VideoRequest`, and optionally waiting for completion via a polling engine.

### Task Submission and Request Construction
When `mmx video generate` is invoked, it constructs a `VideoRequest` object [src/commands/video/generate.ts:85-88](). The command automatically determines the appropriate model based on the input flags if an explicit `--model` is not provided:
- **T2V (Text-to-Video)**: Default `MiniMax-Hailuo-2.3` [src/commands/video/generate.ts:82]().
- **I2V (Image-to-Video)**: Uses `--first-frame`. Supports `MiniMax-Hailuo-2.3-Fast` for high-speed generation [src/commands/video/generate.ts:65-70]().
- **SEF (Start-End Frame)**: Uses both `--first-frame` and `--last-frame`, auto-switching to `MiniMax-Hailuo-02` [src/commands/video/generate.ts:77-78, 96-105]().
- **S2V (Subject-to-Video)**: Uses `--subject-image`, auto-switching to `S2V-01` [src/commands/video/generate.ts:79-80, 108-110]().

Local image paths provided to `--first-frame`, `--last-frame`, or `--subject-image` are resolved and converted to Base64-encoded Data URIs using `resolveImageInput` [src/commands/video/generate.ts:92, 104, 109]().

### Async vs. Polling Modes
The CLI supports two primary execution modes:
- **Polling (Default)**: The CLI blocks and repeatedly queries the task status until it reaches a `Success` or `Failed` state [src/commands/video/generate.ts:143-150]().
- **Async (`--async` or `--no-wait`)**: The CLI prints the `task_id` in JSON format and exits immediately [src/commands/video/generate.ts:132-137](). This is intended for CI/CD pipelines or agentic workflows where the agent will poll manually later.

### The Polling Engine
The `poll()` function in `src/polling/poll.ts` is a generic utility used to track asynchronous tasks. It manages a terminal spinner and handles the timing logic.

| Feature | Implementation |
| :--- | :--- |
| **Interval** | Configurable via `--poll-interval` (default 5s) [src/commands/video/generate.ts:140](). |
| **Timeout** | Controlled by global `config.timeout` [src/polling/poll.ts:17](). |
| **Status Tracking** | Uses `getStatus` callback to update the spinner with the current API status [src/polling/poll.ts:26-28](). |
| **Exit Criteria** | Uses `isComplete` (status === 'Success') and `isFailed` (status === 'Failed') predicates [src/commands/video/generate.ts:147-148](). |

**Sources**: [src/commands/video/generate.ts:42-170](), [src/polling/poll.ts:7-60](), [src/client/endpoints.ts:5](), [src/utils/image.ts:1-20]()

---

## Technical Data Flow Diagram

The following diagram illustrates the transition from the user's natural language prompt to the execution of code entities and API communication.

**Logic to Code Mapping: Video Generation**
```mermaid
graph TD
    User["User Prompt / Flags"] --> Cmd["mmx_video_generate"]
    
    subgraph "src/commands/video/generate.ts"
        Cmd --> Body["Construct_VideoRequest"]
        Body --> Frame["resolveImageInput()"]
        Frame --> Req["requestJson(videoGenerateEndpoint)"]
    end

    subgraph "src/polling/poll.ts"
        Req --> Poll["poll&lt;VideoTaskResponse&gt;()"]
        Poll --> Loop["While_Date_now_lt_deadline"]
        Loop --> TaskReq["requestJson(videoTaskEndpoint)"]
    end

    subgraph "File Retrieval"
        Loop -- "Success" --> GetFile["requestJson(fileRetrieveEndpoint)"]
        GetFile --> Down["downloadFile(downloadUrl)"]
    end

    Down --> Output["Local_.mp4_Path"]
```
**Sources**: [src/commands/video/generate.ts:85-173](), [src/polling/poll.ts:16-50](), [src/client/endpoints.ts:5]()

---

## Task Management and Retrieval

Users can interact with existing tasks or files using specialized sub-commands.

### Video Task Status
The `mmx video task get` command allows manual inspection of a `task_id`. It calls the `videoTaskEndpoint` and returns the status, resolution, and `file_id` if available [src/commands/video/task-get.ts:37-52]().

### File Retrieval and Download
Once a task succeeds, it returns a `file_id`. To get the actual video, the CLI must:
1. Query the `fileRetrieveEndpoint` to get a temporary `download_url` [src/commands/video/download.ts:49-52]().
2. Stream the content from that URL to the local filesystem using `downloadFile` [src/commands/video/download.ts:61]().

If `mmx video generate` is run with the `--download` flag, it automatically performs these steps upon task completion [src/commands/video/generate.ts:162-173]().

**Command Relationship**
```mermaid
graph LR
    subgraph "Task_Lifecycle"
        Generate["video_generate"] -- "returns" --> TaskID["task_id"]
        TaskID -- "queried_by" --> TaskGet["video_task_get"]
        TaskGet -- "returns" --> FileID["file_id"]
        FileID -- "downloaded_by" --> Download["video_download"]
    end

    subgraph "Code_Entities"
        TaskGet -- "calls" --> VTE["videoTaskEndpoint"]
        Download -- "calls" --> FRE["fileRetrieveEndpoint"]
        Generate -- "uses" --> P_ENG["poll_engine"]
    end
```

| Command | Primary Flag | Primary API Endpoint |
| :--- | :--- | :--- |
| `video generate` | `--prompt` | `videoGenerateEndpoint` [src/client/endpoints.ts:5]() |
| `video task get` | `--task-id` | `videoTaskEndpoint` [src/client/endpoints.ts:5]() |
| `video download` | `--file-id` | `fileRetrieveEndpoint` [src/client/endpoints.ts:5]() |

**Sources**: [src/commands/video/task-get.ts:11-54](), [src/commands/video/download.ts:12-74](), [src/client/endpoints.ts:5]()

---

## Error Handling in Video Tasks

Video generation involves specific failure modes handled by the CLI:
- **Mutual Exclusion**: The CLI prevents using `--last-frame` and `--subject-image` together as they represent incompatible generation modes (SEF vs S2V) [src/commands/video/generate.ts:55-61]().
- **No File ID**: If the API reports `Success` but provides no `file_id`, the CLI throws a `CLIError` with `ExitCode.GENERAL` [src/commands/video/generate.ts:152-157]().
- **Polling Timeout**: If the task exceeds the `timeoutSec` defined in the configuration, the polling engine throws a `TIMEOUT` error [src/polling/poll.ts:55-59]().
- **Task Failure**: If the API returns a `Failed` status, the CLI stops the spinner and reports the failure message found in `base_resp.status_msg` [src/polling/poll.ts:35-47]().

**Sources**: [src/commands/video/generate.ts:55-71, 152-157](), [src/polling/poll.ts:35-59](), [src/errors/codes.ts:1-10]()

---

# Page: Speech Synthesis

# Speech Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/speech/synthesize.ts](src/commands/speech/synthesize.ts)
- [src/commands/speech/voices.ts](src/commands/speech/voices.ts)
- [src/output/audio.ts](src/output/audio.ts)
- [src/utils/audio-stream.ts](src/utils/audio-stream.ts)
- [test/commands/speech/synthesize.test.ts](test/commands/speech/synthesize.test.ts)
- [test/commands/speech/voices.test.ts](test/commands/speech/voices.test.ts)

</details>



The Speech Synthesis subsystem provides a command-line interface for converting text to high-quality audio using MiniMax TTS models. It supports synchronous generation with hex-encoded file saving, real-time streaming to `stdout`, subtitle generation, and voice discovery.

## 1. Text Ingestion Pipeline

The `mmx speech synthesize` command implements a flexible text ingestion pipeline that prioritizes different input sources to resolve the `text` field for the API request [src/commands/speech/synthesize.ts:16-17]().

| Source | Implementation | Precedence |
| :--- | :--- | :--- |
| `--text-file <path>` | Reads content via `readTextFromPathOrStdin`. Supports `-` for `stdin`. | 1 (Highest) |
| `--text <string>` | Direct flag value. | 2 |
| Positional Arg | The first unnamed argument following the command. | 3 |

The ingestion logic ensures that if no text is provided through these channels, a `CLIError` with `ExitCode.USAGE` is thrown [src/commands/speech/synthesize.ts:47-59]().

### Data Flow: Ingestion to Request
The following diagram illustrates how raw input is transformed into the `SpeechRequest` object.

**Input Resolution to SpeechRequest**
```mermaid
graph TD
  subgraph "InputSources" ["Input Sources"]
    A["--text-file"]
    B["--text"]
    C["PositionalArg"]
    D["stdin"]
  end

  subgraph "Processing" ["src/commands/speech/synthesize.ts"]
    E["readTextFromPathOrStdin"]
    F["SpeechRequest Object"]
  end

  A --> E
  D --> E
  E --> F
  B --> F
  C --> F
```
Sources: [src/commands/speech/synthesize.ts:47-51](), [src/utils/fs.ts:1-10]()

## 2. SpeechRequest Construction

The command maps CLI flags to the structured `SpeechRequest` type required by the MiniMax API [src/commands/speech/synthesize.ts:72-89]().

### Key Components
*   **voice_setting**: Configures the persona using `voice_id` (default: `English_expressive_narrator`), along with `speed`, `vol` (volume), and `pitch` [src/commands/speech/synthesize.ts:75-80]().
*   **audio_setting**: Defines the output container and quality, including `format` (default: `mp3`), `sample_rate`, `bitrate`, and `channel` [src/commands/speech/synthesize.ts:81-86]().
*   **pronunciation_dict**: Constructed from repeatable `--pronunciation <from/to>` flags. It splits the input string by `/` to map a source text to a specific tone/phonetic [src/commands/speech/synthesize.ts:94-99]().
*   **subtitle_enable**: Triggered by the `--subtitles` flag, this instructs the API to generate timing data [src/commands/speech/synthesize.ts:92]().
*   **output_format**: Hardcoded to `hex` for non-streaming requests to facilitate reliable binary reconstruction from JSON responses [src/commands/speech/synthesize.ts:70]().

Sources: [src/commands/speech/synthesize.ts:61-99]()

## 3. Execution Modes: Streaming vs. File-based

The CLI branches its execution logic based on the `--stream` flag [src/commands/speech/synthesize.ts:106]().

### Streaming Mode
When `--stream` is active, the CLI performs a raw `POST` request using the `request` utility with `stream: true` [src/commands/speech/synthesize.ts:107](). It uses `pipeAudioStream` to consume the response and write chunks directly to `stdout` [src/commands/speech/synthesize.ts:108](). 

The `pipeAudioStream` function iterates over SSE events, parses the JSON payload, and writes the hex-decoded `audio` field to `process.stdout` [src/utils/audio-stream.ts:13-28](). Note that certain formats like `wav` are explicitly rejected in streaming mode via `validateT2AStreaming` [src/commands/speech/synthesize.ts:68]().

### File-based Mode
Without the stream flag, the CLI uses `requestJson` to fetch a complete `SpeechResponse` [src/commands/speech/synthesize.ts:112-116](). The audio data is returned as a hex-encoded string within the JSON payload.

The `saveAudioOutput` function handles the finalization [src/commands/speech/synthesize.ts:119]():
1.  **Decoding**: It validates the hex string and converts it to a Buffer using `Buffer.from(audioHex, 'hex')` [src/output/audio.ts:25-46]().
2.  **Persistence**: It writes the buffer to the filesystem at `outPath` [src/output/audio.ts:46]().
3.  **Subtitle Handling**: If `--subtitles` was requested and a `subtitle_file` URL is present in the response, the CLI downloads the JSON file, converts it to SRT format by mapping `time_begin` and `time_end` milliseconds to timestamps, and saves it as a `.srt` file [src/commands/speech/synthesize.ts:122-148]().

**Speech Synthesis Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as "src/commands/speech/synthesize.ts"
    participant HTTP as "src/client/http.ts"
    participant API as "MiniMax Speech API"
    participant FS as "src/output/audio.ts"

    CLI->>HTTP: requestJson(SpeechRequest)
    HTTP->>API: POST /v1/t2a_v2
    API-->>HTTP: JSON { data: { audio: "0f3a...", subtitle_file: "url" } }
    HTTP-->>CLI: SpeechResponse
    CLI->>FS: saveAudioOutput(response, outPath)
    CLI->>API: fetch(subtitle_file)
    API-->>CLI: Subtitle JSON Array
    CLI->>CLI: writeFileSync(outPath.srt)
```
Sources: [src/commands/speech/synthesize.ts:106-150](), [src/output/audio.ts:18-80](), [src/utils/audio-stream.ts:7-29]()

## 4. Voice Management

The `mmx speech voices` command allows users to discover available system voices [src/commands/speech/voices.ts:25-27]().

### Filtering and Extraction
The command fetches a list of voices from the `voicesEndpoint` [src/commands/speech/voices.ts:46-50](). It includes a helper function `extractLanguage` that parses the `voice_id` (typically formatted as `Language_Name` or `Language (Dialect)_Name`) using a regular expression to determine the voice's primary language [src/commands/speech/voices.ts:9-14]().

Users can filter the list using the `--language` flag, which calls `filterByLanguage` to perform a case-insensitive match against the extracted language string or dialect prefix [src/commands/speech/voices.ts:16-23]().

### Output Formatting
*   **Text (Default)**: Prints a simple list of `voice_id`s or a detailed view with `voice_name` and `description` if a language filter is applied [src/commands/speech/voices.ts:63-77]().
*   **JSON**: Returns the raw `SystemVoiceInfo` array for programmatic use [src/commands/speech/voices.ts:58-61]().

**Voice Filtering Logic**
```mermaid
graph LR
  subgraph "API Response" ["VoiceListResponse"]
    V["system_voice: SystemVoiceInfo[]"]
  end

  subgraph "Logic" ["src/commands/speech/voices.ts"]
    F["filterByLanguage"]
    E["extractLanguage"]
  end

  V --> F
  F --> E
  E -->|"Match?"| Out["Filtered List"]
```
Sources: [src/commands/speech/voices.ts:9-23](), [src/commands/speech/voices.ts:38-79]()

---

# Page: Music Generation

# Music Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/music/cover.ts](src/commands/music/cover.ts)
- [src/commands/music/generate.ts](src/commands/music/generate.ts)
- [src/commands/music/models.ts](src/commands/music/models.ts)
- [src/utils/audio-formats.ts](src/utils/audio-formats.ts)
- [src/utils/audio-stream.ts](src/utils/audio-stream.ts)
- [test/commands/music/cover.test.ts](test/commands/music/cover.test.ts)
- [test/commands/music/generate.test.ts](test/commands/music/generate.test.ts)
- [test/commands/music/models.test.ts](test/commands/music/models.test.ts)
- [test/utils/audio-formats.test.ts](test/utils/audio-formats.test.ts)
- [test/utils/model-defaults.test.ts](test/utils/model-defaults.test.ts)

</details>



The `mmx music` command group facilitates high-fidelity song synthesis and style conversion. It supports the `music-2.6`, `music-2.5+`, and `music-2.5` models for generation, and the `music-cover` model for reference-based audio synthesis. The CLI handles the transformation of granular musical flags (like BPM, key, and mood) into structured natural language prompts, manages complex lyrics ingestion, and processes binary audio output via streaming or hex decoding.

## Music Generation (`mmx music generate`)

The `music generate` command allows users to provide a combination of high-level style descriptions and structured lyrics. It supports an extensive list of flags that map to specific musical characteristics.

### Structured Prompt Synthesis
The CLI converts individual flags into a structured string to provide better context to the model. This bridges the gap between discrete parameters and the model's natural language input space.

| Flag | Logic | Resulting Prompt Addition |
|:---|:---|:---|
| `--vocals <text>` | String concatenation | `Vocals: <text>` |
| `--genre <text>` | String concatenation | `Genre: <text>` |
| `--mood <text>` | String concatenation | `Mood: <text>` |
| `--instruments <text>`| String concatenation | `Instruments: <text>` |
| `--tempo <text>` | String concatenation | `Tempo: <text>` |
| `--bpm <number>` | Number conversion | `BPM: <number>` |
| `--key <text>` | String concatenation | `Key: <text>` |
| `--avoid <text>` | String concatenation | `Avoid: <text>` |

**Sources:** [src/commands/music/generate.ts:104-123](), [src/commands/music/generate.ts:133-134](), [test/commands/music/generate.test.ts:47-72]()

### Lyrics and Instrumental Logic
The underlying API requires a `lyrics` field for most models. The CLI manages this through three primary paths:

1.  **Manual/File Input**: Using `--lyrics` or `--lyrics-file` (supports `-` for stdin). The CLI reads text using `readTextFromPathOrStdin` [src/commands/music/generate.ts:23-24](), [src/commands/music/generate.ts:68-70]().
2.  **Lyrics Optimizer**: The `--lyrics-optimizer` flag instructs the model to auto-generate lyrics based on the style prompt [src/commands/music/generate.ts:25-25]().
3.  **Instrumental Workaround**: For models or modes requiring lyrics input even for instrumentals, the CLI uses a "no lyrics" workaround. If `--instrumental` is set, it provides the API with a minimal tag structure `[intro] [outro]` and appends instrumental style instructions to the prompt [src/commands/music/generate.ts:141-151]().

**Sources:** [src/commands/music/generate.ts:68-102](), [test/commands/music/generate.test.ts:100-116](), [test/commands/music/generate.test.ts:118-144]()

## Music Cover (`mmx music cover`)

The `music cover` command performs style transfer by taking a reference audio (via URL or local file) and a target style prompt.

*   **Audio Ingestion**: Local files provided via `--audio-file` are automatically read and base64-encoded before transmission [src/commands/music/cover.ts:101-101]().
*   **ASR Integration**: If `--lyrics` is omitted, the model uses Automatic Speech Recognition (ASR) to extract lyrics from the reference audio [src/commands/music/cover.ts:26-26]().
*   **Model Selection**: Defaults to `music-cover`, but can be overridden by the `defaultMusicModel` in the configuration [src/commands/music/models.ts:9-14]().

**Sources:** [src/commands/music/cover.ts:41-102](), [test/commands/music/cover.test.ts:59-84]()

## Data Flow and Entity Mapping

### From CLI Flags to MusicRequest
This diagram shows the transformation of CLI arguments into the `MusicRequest` object used by the API.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["--prompt 'Upbeat'"]
        B["--bpm 128"]
        C["--genre 'House'"]
        D["--lyrics-file song.txt"]
    end

    subgraph "Code_Entity_Space"
        E["MusicRequest (src/types/api.ts)"]
        F["structuredParts (src/commands/music/generate.ts)"]
        G["readTextFromPathOrStdin (src/utils/fs.ts)"]
        H["MusicResponse (src/types/api.ts)"]
    end

    A --> F
    B --> F
    C --> F
    D --> G
    G -->|"lyrics field"| E
    F -->|"Concatenated prompt"| E
    E -->|"POST musicEndpoint"| API["MiniMax API"]
    API --> H
```
**Sources:** [src/commands/music/generate.ts:104-165](), [src/types/api.ts:203-215](), [src/client/endpoints.ts:5-5]()

### Audio Output Pipeline
The generation process supports both synchronous hex-decoded downloads and raw streaming via Server-Sent Events (SSE).

```mermaid
graph TD
    subgraph "Request_Execution"
        R["run() (src/commands/music/generate.ts)"]
        H["requestJson (src/client/http.ts)"]
        S["request (src/client/http.ts)"]
    end

    subgraph "Output_Processing"
        P["pipeAudioStream (src/utils/audio-stream.ts)"]
        SA["saveAudioOutput (src/output/audio.ts)"]
        W["fs.writeFileSync"]
        ST["stdout"]
        PSSE["parseSSE (src/client/stream.ts)"]
    end

    R -->|"if --stream"| S
    S -->|"Response"| PSSE
    PSSE -->|"SseAudioPayload"| P
    P -->|"Buffer.from(hex, 'hex')"| ST
    R -->|"default (hex)"| H
    H -->|"MusicResponse"| SA
    SA -->|"Buffer.from(data.audio, 'hex')"| W
```
**Sources:** [src/commands/music/generate.ts:184-204](), [src/output/audio.ts:16-46](), [src/utils/audio-stream.ts:7-29]()

## Technical Details

### Model Resolution
The CLI resolves the model to use by checking three tiers: the explicit `--model` flag, the `defaultMusicModel` in the configuration file, and finally a hardcoded fallback (`music-2.6` for generation, `music-cover` for covers).

| Command | Fallback Model | Config Key |
|:---|:---|:---|
| `music generate` | `music-2.6` | `defaultMusicModel` |
| `music cover` | `music-cover` | `defaultMusicModel` |

**Sources:** [src/commands/music/models.ts:3-14](), [test/utils/model-defaults.test.ts:60-63](), [test/commands/music/models.test.ts:1-28]()

### Audio Format Validation
The CLI validates audio formats against a strict whitelist defined in `src/utils/audio-formats.ts`. For music, only `mp3`, `wav`, and `pcm` are supported.

```typescript
export const MUSIC_FORMATS = ['mp3', 'wav', 'pcm'] as const;
```

**Sources:** [src/utils/audio-formats.ts:5-8](), [test/utils/audio-formats.test.ts:24-34]()

### Output Handling and Streaming
When a file path is provided via `--out`, the CLI expects the API to return a `hex` encoded string.
1.  **Decoding**: The hex string is converted to a binary buffer using `Buffer.from(response.data.audio!, 'hex')` [src/output/audio.ts:23-23]().
2.  **Metadata Extraction**: If not in `quiet` mode, the CLI extracts and prints metadata from the `extra_info` block, including `duration_ms` and `bitrate` [src/output/audio.ts:27-32]().
3.  **Provenance**: If `--aigc-watermark` was requested, the generated audio contains an embedded watermark for content provenance [src/commands/music/generate.ts:41-41]().
4.  **Streaming**: `pipeAudioStream` iterates over SSE events, parses the JSON payload, and writes the decoded hex audio chunks directly to `process.stdout` [src/utils/audio-stream.ts:13-28]().

**Sources:** [src/output/audio.ts:16-46](), [src/types/api.ts:217-230](), [src/utils/audio-stream.ts:7-29]()

---

# Page: Vision and Search

# Vision and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/search/query.ts](src/commands/search/query.ts)
- [src/commands/vision/describe.ts](src/commands/vision/describe.ts)
- [src/utils/prompt.ts](src/utils/prompt.ts)
- [test/commands/file/upload.test.ts](test/commands/file/upload.test.ts)
- [test/commands/search/query.test.ts](test/commands/search/query.test.ts)
- [test/commands/vision/describe.test.ts](test/commands/vision/describe.test.ts)

</details>



The `mmx` CLI provides specialized commands for interacting with MiniMax Vision Language Models (VLM) and web search capabilities. These commands allow users to analyze visual content through image description and perform programmatic web searches with structured output.

## Vision Describe

The `mmx vision describe` command utilizes the MiniMax VLM to analyze images. It supports local files, remote URLs, and pre-uploaded file IDs.

### Data Flow and Image Conversion
When a user provides an image, the CLI resolves the source and prepares the request body. The process follows these rules:
1.  **Mutual Exclusivity**: The command enforces that either `--image` or `--file-id` is provided, but not both [src/commands/vision/describe.ts:59-64]().
2.  **Interactive Heuristics**: In interactive terminals, if no source is provided, the CLI prompts the user for a hint via `promptText` [src/commands/vision/describe.ts:39-41](). If the hint lacks a file extension and doesn't start with `http`, it is treated as a `fileId`; otherwise, it is treated as an `image` path/URL [src/commands/vision/describe.ts:47-51]().
3.  **Data URI Conversion**: For local or remote images, the CLI calls `toDataUri()` to convert the source into a base64-encoded string suitable for the `image_url` field [src/commands/vision/describe.ts:77-78]().
4.  **File ID Shortcut**: If a `--file-id` is provided (typically from a previous `mmx file upload`), the CLI skips encoding and passes the ID directly to the API via the `file_id` field [src/commands/vision/describe.ts:72-74]().

### Vision Implementation Diagram

"Vision Command Logic and Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User provides image path or ID"]
        Question["User asks a question"]
    end

    subgraph "Code Entity Space [src/commands/vision/describe.ts]"
        Runner["run(config, flags)"]
        PromptHandler["promptText()"]
        Converter["toDataUri()"]
        Endpoint["vlmEndpoint()"]
        Client["requestJson<VlmResponse>()"]
    end

    Input --> Runner
    Question --> Runner
    Runner -- "If missing & interactive" --> PromptHandler
    Runner -- "image path/URL" --> Converter
    Runner -- "file-id" --> Client
    Converter -- "base64" --> Client
    Client --> Endpoint
    Client -- "VlmResponse.content" --> Stdout["process.stdout"]
```
Sources: [src/commands/vision/describe.ts:31-85](), [src/utils/prompt.ts:25-43](), [src/commands/vision/describe.ts:11]()

### Command Specification
The command is defined using `defineCommand` and handles the mapping of various flag aliases (e.g., `--file`, `--path`, or positional arguments) to the primary image variable [src/commands/vision/describe.ts:17-32]().

| Flag | Type | Description |
| :--- | :--- | :--- |
| `--image` | `string` | Local path or URL. Converted to `image_url` in the request body [src/commands/vision/describe.ts:22](). |
| `--file-id` | `string` | Reference to a pre-uploaded file. Passed as `file_id` [src/commands/vision/describe.ts:23](). |
| `--prompt` | `string` | The instruction for the VLM (Default: "Describe the image.") [src/commands/vision/describe.ts:34](). |

Sources: [src/commands/vision/describe.ts:21-25](), [src/commands/vision/describe.ts:70-79]()

---

## Search Query

The `mmx search query` command provides access to MiniMax's web search engine, returning organic search results.

### Implementation Detail
The command constructs a POST request to the `searchEndpoint` [src/commands/search/query.ts:54]() with the user's query. The response is parsed into a `SearchResponse` interface containing an array of `organic` results [src/commands/search/query.ts:17-19]().

### Search Result Rendering
The CLI handles search output in three distinct modes based on global flags:
1.  **Standard Text (Default)**: Renders a human-readable list including title, link, snippet, and date with spacing for readability [src/commands/search/query.ts:80-86]().
2.  **Quiet Mode (`--quiet`)**: Renders a tab-separated list of titles and links only, suitable for piping to other tools like `awk` or `grep` [src/commands/search/query.ts:68-73]().
3.  **Structured Mode (`--output json/yaml`)**: Returns the raw API response via `formatOutput`, including all metadata [src/commands/search/query.ts:63-66]().

### Search Logic Flow

"Search Query Execution and Data Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant C as query.ts [src/commands/search/query.ts]
    participant H as http.ts [src/client/http.ts]
    participant A as MiniMax Search API

    U->>C: mmx search query --q "MiniMax"
    C->>C: detectOutputFormat(config.output)
    C->>H: requestJson<SearchResponse>(url, {q: query})
    H->>A: POST /v1/coding_plan/search
    A-->>H: SearchResponse (JSON)
    H-->>C: response.organic[]
    
    alt format == 'text' && !quiet
        C->>U: console.log(title, link, snippet, date)
    else format == 'text' && quiet
        C->>U: console.log(title + '\t' + link)
    else format == 'json'
        C->>U: console.log(formatOutput(response, 'json'))
    end
```
Sources: [src/commands/search/query.ts:36-87](), [test/commands/search/query.test.ts:53-59]()

### Error Handling and Validation
Both Vision and Search commands utilize the standard `CLIError` class and `ExitCode` enum to handle invalid states.
- **Vision**: Throws `ExitCode.USAGE` if both `--image` and `--file-id` are provided, or if neither is provided in a non-interactive environment [src/commands/vision/describe.ts:53-63]().
- **Search**: Throws `ExitCode.USAGE` if the query string `--q` (or aliases `--query`, positional) is missing [src/commands/search/query.ts:39-45]().
- **Interactive Safety**: The `promptText` and `isInteractive` utilities ensure that commands can fail gracefully with a hint in CI/Agent environments rather than hanging on a prompt [src/utils/prompt.ts:25-29](), [src/utils/prompt.ts:66-74]().

Sources: [src/commands/vision/describe.ts:5-6](), [src/commands/search/query.ts:5-6](), [test/commands/vision/describe.test.ts:36-68]()

---

# Page: File Management and Output Utilities

# File Management and Output Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/file/delete.ts](src/commands/file/delete.ts)
- [src/commands/file/list.ts](src/commands/file/list.ts)
- [src/commands/file/upload.ts](src/commands/file/upload.ts)
- [src/files/download.ts](src/files/download.ts)
- [src/output/status-bar.ts](src/output/status-bar.ts)
- [test/files/download.test.ts](test/files/download.test.ts)

</details>



This section provides an overview of how the `mmx-cli` handles persistent file storage on the MiniMax platform and the shared infrastructure used to render data to the terminal. These utilities ensure a consistent user experience across different command groups, such as vision, video, and speech synthesis.

## Overview

The file management system allows users to upload local assets (documents, images) to MiniMax storage, which can then be referenced by `file_id` in subsequent AI generation tasks. Complementing this is the output subsystem, which handles ANSI-colored status bars, progress indicators for long-running downloads, and multi-format data rendering (Text vs. JSON).

### System Interaction Map

The following diagram illustrates the relationship between the File Management commands and the Output Utilities.

**File and Output Logic Flow**
```mermaid
graph TD
    subgraph "Command Space"
        UPLOAD["mmx file upload"]
        LIST["mmx file list"]
        DELETE["mmx file delete"]
    end

    subgraph "File Entity Space (src/client/)"
        FUE["fileUploadEndpoint()"]
        FLE["fileListEndpoint()"]
        FDE["fileDeleteEndpoint()"]
    end

    subgraph "Output Entity Space (src/output/)"
        FO["formatOutput()"]
        DOF["detectOutputFormat()"]
        FT["formatTable()"]
        FJ["formatJson()"]
    end

    UPLOAD -->|"POST"| FUE
    LIST -->|"GET"| FLE
    DELETE -->|"POST"| FDE
    
    LIST --> DOF
    DOF --> FO
    FO --> FT
    FO --> FJ
```
Sources: [src/commands/file/list.ts:18-48](), [src/commands/file/delete.ts:43-58](), [src/client/endpoints.ts:47-57](), [src/output/formatter.ts:16-23]()

---

## File Commands

The `mmx file` command group manages remote assets. Uploaded files are assigned a unique `file_id` by the server, which is the primary handle used by other services like the Vision VLM or Video generation models.

*   **Upload**: Uses `FormData` and `Blob` to stream local files to the server [src/commands/file/upload.ts:56-62](). It supports a `--purpose` flag (defaulting to `retrieval`) which determines how the file is indexed [src/commands/file/upload.ts:48-62]().
*   **List**: Fetches a list of all files currently stored in the user's account using the `fileListEndpoint` [src/client/endpoints.ts:51-53](). It renders details such as `file_id`, `filename`, `purpose`, and `bytes` (formatted to KB) [src/commands/file/list.ts:38-44]().
*   **Delete**: Removes a specific file from MiniMax storage using its unique ID [src/commands/file/delete.ts:12-14](). It requires a `--file-id` flag or interactive prompt [src/commands/file/delete.ts:22-34]().
*   **Download Utility**: A shared `downloadFile` function handles binary retrieval with an integrated progress bar, automatic HTTPS forcing for reliability, and an exponential backoff retry mechanism [src/files/download.ts:12-32]().

For detailed implementation of the upload pipeline and file-id lifecycle, see **[File Commands](#5.1)**.

Sources: [src/commands/file/upload.ts:56-62](), [src/commands/file/list.ts:38-47](), [src/commands/file/delete.ts:43-48](), [src/files/download.ts:12-108]()

---

## Output Formatting and Progress

The output subsystem is responsible for translating raw API responses into human-readable or machine-parseable formats. It also manages the terminal's visual state during interactive sessions.

### Formatting Logic
The CLI uses `detectOutputFormat` to determine if the user prefers `text` or `json`. If the output is not a TTY (e.g., piped to another process), it defaults to `json` [src/output/formatter.ts:6-14]().
*   **JSON**: Handled by `formatJson`, which typically provides the raw API response structure [src/output/formatter.ts:18-19]().
*   **Text**: Handled by `formatText`, which often utilizes `formatTable` to render structured data like file lists into aligned columns [src/commands/file/list.ts:46-47]().

### Visual and Progress Utilities
*   **Status Bar**: `maybeShowStatusBar` renders a high-contrast ANSI TrueColor header on `stderr`. It displays the active config path, API URL, and a masked version of the API key to provide context without cluttering `stdout` [src/output/status-bar.ts:27-46]().
*   **Progress Indicators**: Long-running operations use `createProgressBar` (for downloads) or spinners to provide visual feedback [src/files/download.ts:46-48]().
*   **Dry Run**: Commands support a `config.dryRun` check that intercepts the execution flow to print the intended request payload instead of performing the actual network request [src/commands/file/upload.ts:51-54]().

**Output Formatting Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Terminal Table"
        "Machine JSON"
        "Context Header"
        "Download Tracker"
    end

    subgraph "Code Entity Space (src/output/)"
        "Terminal Table" --- FT["formatTable()"]
        "Machine JSON" --- FJ["formatJson()"]
        "Context Header" --- MSB["maybeShowStatusBar()"]
        "Download Tracker" --- CPB["createProgressBar()"]
    end
```
Sources: [src/output/formatter.ts:6-29](), [src/output/status-bar.ts:27-46](), [src/files/download.ts:46-48]()

For details on the formatting subsystem, ANSI rendering, and audio saving, see **[Output Formatting and Progress](#5.2)**.

Sources: [src/output/formatter.ts:1-29](), [src/output/status-bar.ts:11-17](), [src/files/download.ts:110-115]()

---

# Page: File Commands

# File Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/file/delete.ts](src/commands/file/delete.ts)
- [src/commands/file/list.ts](src/commands/file/list.ts)
- [src/commands/file/upload.ts](src/commands/file/upload.ts)
- [src/files/download.ts](src/files/download.ts)
- [src/output/status-bar.ts](src/output/status-bar.ts)
- [test/commands/aliases.test.ts](test/commands/aliases.test.ts)
- [test/commands/file/delete.test.ts](test/commands/file/delete.test.ts)
- [test/commands/file/list.test.ts](test/commands/file/list.test.ts)
- [test/commands/file/upload.test.ts](test/commands/file/upload.test.ts)
- [test/commands/search/query.test.ts](test/commands/search/query.test.ts)
- [test/files/download.test.ts](test/files/download.test.ts)

</details>



The `mmx` CLI provides a robust suite of commands for managing remote assets within MiniMax storage. These commands handle the lifecycle of files—from local upload and listing to deletion—enabling features like Retrieval-Augmented Generation (RAG) and Vision-Language Model (VLM) processing.

## File Lifecycle and Purpose

Files in the MiniMax ecosystem are categorized by their `purpose`, which dictates how they can be used in subsequent generation commands.

| Purpose | Description | Primary Use Case |
| :--- | :--- | :--- |
| `retrieval` | Default purpose. Files are indexed for document search. | Knowledge base for Chat |
| `vision` | Optimized for image/video analysis. | Input for Vision/Video models |

Sources: [src/commands/file/upload.ts:21-26](), [src/commands/file/upload.ts:48-48]()

### The File-ID Lifecycle
1.  **Upload**: User uploads a local file via `mmx file upload`; the API returns a `file_id` inside a `FileUploadResponse`. [src/commands/file/upload.ts:65-73]()
2.  **Reference**: The `file_id` is passed as a shortcut to commands like `mmx vision describe` or video generation tasks. [test/commands/aliases.test.ts:86-105]()
3.  **Management**: Users list files to track storage or delete them by ID to clean up resources. [src/commands/file/list.ts:10-14](), [src/commands/file/delete.ts:12-14]()

## Implementation Detail: File Upload

The `file upload` command transforms local filesystem data into a `multipart/form-data` request compatible with the MiniMax API.

### Data Flow: Local to Remote
The CLI utilizes the standard `FormData` and `Blob` APIs (available in both Node.js and Bun environments) to construct the payload.

1.  **Path Resolution**: The CLI resolves the absolute path and verifies existence using `fs.existsSync`. [src/commands/file/upload.ts:43-46]()
2.  **Binary Reading**: File content is read into a buffer via `fs/promises.readFile`. [src/commands/file/upload.ts:58-58]()
3.  **Blob Construction**: A `Blob` is created from the buffer to ensure correct content-type handling in the `FormData` object. [src/commands/file/upload.ts:60-60]()
4.  **Transmission**: The `requestJson` utility sends the `POST` request to the `fileUploadEndpoint`. [src/commands/file/upload.ts:64-69]()

### Code-to-System Mapping: Upload Process
This diagram maps the CLI logic to the corresponding API entities and internal functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFile["Local File (e.g., doc.pdf)"]
        PurposeFlag["--purpose vision"]
    end

    subgraph "Code Entity Space (src/commands/file/upload.ts)"
        resolvePath["resolve(filePath)"]
        readFile["readFile(fullPath)"]
        BlobObj["new Blob([fileData])"]
        FormDataObj["new FormData()"]
        EP["fileUploadEndpoint(config.baseUrl)"]
        Req["requestJson<FileUploadResponse>()"]
    end

    UserFile --> resolvePath
    resolvePath --> readFile
    readFile --> BlobObj
    BlobObj --> FormDataObj
    PurposeFlag --> FormDataObj
    FormDataObj --> Req
    EP --> Req
```
Sources: [src/commands/file/upload.ts:43-69](), [src/client/endpoints.ts:5-5]()

## Command Implementation Details

### mmx file upload
Constructs a `POST` request to the `/files/upload` endpoint.

*   **Flags**: `--file <path>` (Required), `--purpose <string>` (Optional, defaults to `retrieval`). [src/commands/file/upload.ts:20-23]()
*   **Response Handling**:
    *   **Quiet Mode**: Prints only the `file_id` string. [src/commands/file/upload.ts:71-74]()
    *   **Standard Mode**: Prints a formatted summary of the file object. [src/commands/file/upload.ts:76-76]()
*   **Interactive Fallback**: If `--file` is missing and the terminal is interactive, it prompts the user for a path using `promptText`. [src/commands/file/upload.ts:31-37]()

Sources: [src/commands/file/upload.ts:16-78]()

### mmx file list
Executes a `GET` request to the `fileListEndpoint`.

*   **Logic**: Fetches a list of files and renders them as a table in text mode or raw JSON in JSON mode. [src/commands/file/list.ts:28-48]()
*   **Endpoint**: Built via `fileListEndpoint(config.baseUrl)`. [src/commands/file/list.ts:25-25]()

Sources: [src/commands/file/list.ts:9-49](), [src/client/endpoints.ts:7-7]()

### mmx file delete
Executes a `POST` request to the `fileDeleteEndpoint`.

*   **Logic**: The `file_id` is converted to a `Number` before being sent in the request body. [src/commands/file/delete.ts:47-48]()
*   **Endpoint**: Built via `fileDeleteEndpoint(config.baseUrl)`. [src/commands/file/delete.ts:43-43]()

Sources: [src/commands/file/delete.ts:11-60](), [src/client/endpoints.ts:8-8]()

## Download Utility

While not a standalone user command, `src/files/download.ts` provides a robust `downloadFile` function used by generation commands (like video) to retrieve assets.

### Features
*   **Protocol Enforcement**: Automatically upgrades `http://` to `https://` to ensure reliable downloads. [src/files/download.ts:19-19]()
*   **Progress Tracking**: Integrates with `createProgressBar` to show real-time download status if `content-length` is available. [src/files/download.ts:46-48]()
*   **Streaming Writes**: Uses `fs.createWriteStream` to handle large files without memory exhaustion. [src/files/download.ts:45-45]()
*   **Atomic Replacement**: Downloads to a `.tmp` file first, then uses `fs.renameSync` to replace the destination only upon success. [src/files/download.ts:44-93]()
*   **Retry Logic**: Implements exponential backoff for network failures (default 3 retries). [src/files/download.ts:20-32]()

### Code-to-System Mapping: Download Sequence
This diagram maps the internal download logic to the filesystem and network interactions.

```mermaid
sequenceDiagram
    participant CLI as "downloadFile() (src/files/download.ts)"
    participant API as "MiniMax OSS / API"
    participant FS as "Local Filesystem (Node/Bun fs)"

    CLI->>API: fetch(downloadUrl)
    API-->>CLI: Response (ReadableStream)
    CLI->>FS: createWriteStream(tmpPath)
    loop Every Chunk
        CLI->>API: reader.read()
        API-->>CLI: value (Uint8Array)
        CLI->>FS: writer.write(value)
        CLI->>CLI: progress.update(received)
    end
    CLI->>FS: writer.end()
    CLI->>FS: renameSync(tmpPath, destPath)
```
Sources: [src/files/download.ts:12-108]()

## Status Bar Integration

When running file commands, the CLI provides context via `maybeShowStatusBar`. This informs the user which configuration file and API key are currently active.

*   **Visual Context**: Displays the masked API key (via `maskToken`) and the base URL (via `stripScheme`). [src/output/status-bar.ts:32-35]()
*   **TTY Guard**: Only renders if `stderr.isTTY` is true and the `quiet` flag is false. [src/output/status-bar.ts:28-28]()

Sources: [src/output/status-bar.ts:27-46]()

---

# Page: Output Formatting and Progress

# Output Formatting and Progress

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/file/upload.ts](src/commands/file/upload.ts)
- [src/output/audio.ts](src/output/audio.ts)
- [src/output/formatter.ts](src/output/formatter.ts)
- [src/output/json.ts](src/output/json.ts)
- [src/output/progress.ts](src/output/progress.ts)
- [src/output/quota-table.ts](src/output/quota-table.ts)
- [src/output/status-bar.ts](src/output/status-bar.ts)
- [src/output/text.ts](src/output/text.ts)
- [test/fixtures/quota-response.json](test/fixtures/quota-response.json)
- [test/output/formatter.test.ts](test/output/formatter.test.ts)
- [test/output/quota-table.test.ts](test/output/quota-table.test.ts)

</details>



The output subsystem in the MiniMax CLI is responsible for transforming raw API responses into user-friendly formats, managing terminal-based progress indicators, and handling binary data like synthesized audio. It ensures a consistent experience across different terminal environments by detecting TTY capabilities and respecting global flags like `--quiet` or `--output`.

## Output Formatting Lifecycle

The CLI supports two primary output formats: `text` (human-readable) and `json` (machine-readable). The choice of format is determined during the command execution phase based on environment detection and user overrides.

### Format Detection and Selection

The `detectOutputFormat` function determines the appropriate `OutputFormat` ('text' | 'json'). If the `--output` flag is explicitly provided, it takes precedence [src/output/formatter.ts:7-9](). Otherwise, the system defaults to `json` if the output is being piped (non-TTY) and `text` if running in an interactive terminal [src/output/formatter.ts:10-13]().

Once a format is selected, `formatOutput` dispatches the data to the corresponding formatter [src/output/formatter.ts:16-23](). Commands also use the `dryRun` utility to simulate output by wrapping the request body in a "request" key and formatting it before exiting [src/output/formatter.ts:25-29]().

### Formatter Implementations

| Formatter | Function | Behavior |
| :--- | :--- | :--- |
| **JSON** | `formatJson` | Returns a stringified JSON object with 2-space indentation [src/output/json.ts:1-3](). |
| **Text** | `formatText` | Handles various data types: strings are returned as-is; arrays of objects are rendered as tables; nested objects are converted to key-value pairs [src/output/text.ts:1-19](). |

**Text Formatting Details:**
- **Key-Value:** `formatKeyValue` recursively iterates through objects, applying indentation for nested structures and prefixing array items with dashes [src/output/text.ts:21-45]().
- **Tables:** `formatTable` calculates column widths based on the longest value in each key and generates a header with separators [src/output/text.ts:47-62]().

### Data Flow: API to Terminal

This diagram illustrates how an API response is processed through the formatting layer before being written to `stdout`.

**Logic Flow: Response Formatting**
```mermaid
graph TD
    subgraph "API_Response_Space"
        A["API Response Object"]
    end

    subgraph "Formatting_Logic"
        B["detectOutputFormat(config.output)"]
        C{"Is JSON?"}
        D["formatJson(data)"]
        E["formatText(data)"]
        F["formatTable(rows)"]
        G["formatKeyValue(obj)"]
    end

    subgraph "Terminal_Space"
        H["process.stdout.write()"]
    end

    A --> B
    B --> C
    C -- "Yes" --> D
    C -- "No" --> E
    E -- "Array of Objects" --> F
    E -- "Object" --> G
    D --> H
    F --> H
    G --> H
```
Sources: [src/output/formatter.ts:6-23](), [src/output/text.ts:1-19](), [src/output/json.ts:1-3](), [src/commands/file/upload.ts:49-76]()

## Status Bar and Quota Rendering

The CLI provides rich visual feedback for interactive sessions, including a persistent status bar and a graphical quota dashboard.

### The Status Bar
The `maybeShowStatusBar` function writes configuration metadata to `stderr`. It includes the active config file path (shortened with `tildePath`), the base URL (stripped of scheme), the masked API key, and the model name if provided [src/output/status-bar.ts:27-45](). 
- **ANSI TrueColor:** It uses 24-bit color escapes (e.g., `\x1b[38;2;43;82;255m`) for branding [src/output/status-bar.ts:11-17]().
- **Constraints:** It only renders if `config.quiet` is false, the output is a TTY, and it hasn't been printed yet in the current session (tracked by the `printed` flag) [src/output/status-bar.ts:28-29]().

### Quota Table
The `renderQuotaTable` function generates a sophisticated ASCII/ANSI dashboard for the `quota show` command [src/output/quota-table.ts:166]().
- **Boost and Limits:** It handles `weekly_boost_permille` to display boosted quotas (up to 200%) [src/output/quota-table.ts:79-107]() and detects unlimited status (status code 3) to render "unlimited" or "无限" [src/output/quota-table.ts:81-85](), [src/output/quota-table.ts:124-147]().
- **Progress Bars:** `renderBar` creates a visual representation. It uses `remainingColors` to shift from Green to Yellow to Red as the quota is consumed [src/output/quota-table.ts:19-23](), [src/output/quota-table.ts:109-122]().
- **CJK Support:** `displayWidth` and `isCJK` ensure that Chinese characters (which occupy two cells) do not break table alignment [src/output/quota-table.ts:59-71]().
- **Localization:** Supports English (`LABELS_EN`) and Chinese (`LABELS_CN`) based on the `config.region` setting [src/output/quota-table.ts:35-36](), [src/output/quota-table.ts:168]().

Sources: [src/output/status-bar.ts:7-46](), [src/output/quota-table.ts:19-191]()

## Progress Indicators

To maintain responsiveness during long-running network operations, the CLI uses a spinner and a progress bar, both writing exclusively to `stderr` to avoid polluting piped `stdout` data.

### Spinner
Created via `createSpinner(label)`, it cycles through `SPINNER_FRAMES` every 80ms [src/output/progress.ts:1-21]().
- `start()`: Begins the interval if the environment is a TTY [src/output/progress.ts:16-22]().
- `update(text)`: Changes the label text dynamically (e.g., during polling) [src/output/progress.ts:23-25]().
- `stop(finalText)`: Clears the line using the ANSI escape `\x1b[K` and optionally prints a completion message [src/output/progress.ts:26-38]().

### Progress Bar
Created via `createProgressBar(total, label)`, it visualizes completion percentage using block characters (`█` and `░`) [src/output/progress.ts:46-66]().

Sources: [src/output/progress.ts:1-67]()

## Specialized Output Handling

### Audio Output
For speech and music generation, the CLI handles binary data through `saveAudioOutput` [src/output/audio.ts:18-80](). 
- **Hex Decoding:** API responses return audio data as a hex string in the `audio` field. This function validates the hex format and converts it using `Buffer.from(audioHex, 'hex')` before writing to disk [src/output/audio.ts:25-46]().
- **Error Handling:** It specifically checks for disk space issues (`ENOSPC`) and invalid/truncated hex strings [src/output/audio.ts:33-55]().
- **Metadata Reporting:** If an output path is provided, it saves the file and prints the duration and size via `formatOutput`. If no path is provided, it defaults to printing the `audio_url` [src/output/audio.ts:58-79]().

### Code Entity Mapping: Output Subsystem

This diagram maps the high-level formatting concepts to the specific code entities that implement them.

**Entity Map: Output Utilities**
```mermaid
classDiagram
    class Formatter {
        +detectOutputFormat(flag)
        +formatOutput(data, format)
        +dryRun(config, body)
    }
    class TextFormatter {
        +formatText(data)
        +formatTable(rows)
        +formatKeyValue(obj)
    }
    class ProgressUI {
        +createSpinner(label)
        +createProgressBar(total)
    }
    class Visuals {
        +maybeShowStatusBar(config, token, model)
        +renderQuotaTable(models, config)
        +resetStatusBar()
    }
    class AudioUtility {
        +saveAudioOutput(response, path, format, quiet)
    }

    Formatter ..> TextFormatter : uses
    Formatter ..> "src/output/json.ts" : uses
    Visuals ..> "src/output/quota-table.ts" : implements
    Visuals ..> "src/output/status-bar.ts" : implements
    ProgressUI ..> "src/output/progress.ts" : implements
    AudioUtility ..> "src/output/audio.ts" : implements
```
Sources: [src/output/formatter.ts:1-29](), [src/output/text.ts:1-63](), [src/output/progress.ts:1-67](), [src/output/status-bar.ts:7-46](), [src/output/audio.ts:18-80](), [src/output/quota-table.ts:166-191]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ERRORS.md](ERRORS.md)
- [bin/mmx](bin/mmx)
- [bun.lock](bun.lock)
- [src/errors/api.ts](src/errors/api.ts)
- [src/errors/base.ts](src/errors/base.ts)
- [src/errors/codes.ts](src/errors/codes.ts)
- [src/errors/handler.ts](src/errors/handler.ts)
- [src/sdk/file/index.ts](src/sdk/file/index.ts)
- [src/sdk/index.ts](src/sdk/index.ts)
- [test/errors/api.test.ts](test/errors/api.test.ts)
- [test/errors/base.test.ts](test/errors/base.test.ts)
- [test/sdk/file.test.ts](test/sdk/file.test.ts)

</details>



The MiniMax CLI implements a centralized error handling strategy designed to provide actionable feedback to users while maintaining machine-readable exit codes and JSON output for automation.

## The Error Subsystem

The core of the error handling logic resides in `src/errors/`, where exceptions are categorized, mapped from API responses, and serialized for the terminal.

### CLIError Class
The `CLIError` class is the primary exception type used throughout the application. It extends the native `Error` class to include CLI-specific metadata.

*   **`exitCode`**: A numeric code from the `ExitCode` enum [src/errors/codes.ts:1-10]().
*   **`hint`**: An optional string providing troubleshooting steps (e.g., "Check your network connection") [src/errors/base.ts:5-11]().
*   **`toJSON()`**: Method used to serialize the error when the CLI is run with `--output json` [src/errors/base.ts:14-22]().

### SDKError Class
The `SDKError` class extends `CLIError` and is specifically used within the SDK layer (e.g., `src/sdk/file/index.ts`) to signal issues like missing files before an API request is made [src/errors/base.ts:25-35]().

### Exit Codes
The CLI uses specific exit codes to allow scripts to react to different failure modes:

| Code | Name | Description |
| :--- | :--- | :--- |
| `0` | `SUCCESS` | Command completed successfully [src/errors/codes.ts:2-2](). |
| `1` | `GENERAL` | Unspecified runtime error or filesystem failure [src/errors/codes.ts:3-3](). |
| `2` | `USAGE` | Invalid command-line arguments or flags [src/errors/codes.ts:4-4](). |
| `3` | `AUTH` | Authentication failed (expired tokens, invalid API key) [src/errors/codes.ts:5-5](). |
| `4` | `QUOTA` | Rate limit reached or insufficient balance [src/errors/codes.ts:6-6](). |
| `5` | `TIMEOUT` | Request timed out (client-side or gateway) [src/errors/codes.ts:7-7](). |
| `6` | `NETWORK` | DNS, proxy, or connection refused errors [src/errors/codes.ts:8-8](). |
| `10` | `CONTENT_FILTER` | Input/Output blocked by MiniMax safety filters [src/errors/codes.ts:9-9](). |

Sources: [src/errors/codes.ts:1-13](), [src/errors/base.ts:1-35](), [src/sdk/file/index.ts:30-30]()

## Error Handling Pipeline

The `handleError` function in `src/errors/handler.ts` serves as the global catch-all for the CLI. It performs heuristic analysis on unknown errors to convert them into structured `CLIError` instances.

### Network and Filesystem Heuristics
When a raw `Error` or `NodeJS.ErrnoException` is caught, `handleError` inspects the message and error codes:

1.  **Timeout Heuristics**: Converts `AbortError`, `TimeoutError`, or messages containing "timed out" into `ExitCode.TIMEOUT` [src/errors/handler.ts:22-36]().
2.  **Network Heuristics**: Matches strings like `ECONNREFUSED`, `ENOTFOUND`, `getaddrinfo`, or `proxy` to assign `ExitCode.NETWORK` [src/errors/handler.ts:51-81]().
3.  **Filesystem Heuristics**: Maps Node.js codes (e.g., `ENOENT`, `EACCES`, `ENOSPC`, `EPERM`, `EISDIR`) to `ExitCode.GENERAL` with specific hints like "Disk full" or "Permission denied" [src/errors/handler.ts:84-113]().

### Serialization Logic
The pipeline checks the `MINIMAX_OUTPUT` environment variable via `detectOutputFormat` to determine presentation:
*   **JSON Mode**: Writes a structured JSON object to `stderr` via `err.toJSON()` [src/errors/handler.ts:9-10]().
*   **Text Mode**: Writes a message and indented hint to `stderr` [src/errors/handler.ts:12-17]().

**Error Resolution Flow**
Title: "Error Handling Data Flow"
```mermaid
graph TD
    subgraph "ErrorSources"
        A["Native Error"]
        B["ApiErrorBody"]
        C["CLIError / SDKError"]
    end

    subgraph "Logic: src/errors/handler.ts"
        D["handleError(err)"]
        E["mapApiError(status, body)"]
        F{"instanceof CLIError?"}
        G["Heuristic Matching (Regex/Code)"]
    end

    subgraph "Output: src/output/formatter.ts"
        H["detectOutputFormat()"]
        I["stderr.write(JSON)"]
        J["stderr.write(Text + Hint)"]
    end

    A --> D
    B --> E
    E --> C
    C --> D
    D --> F
    F -- "No" --> G
    G --> C
    F -- "Yes" --> H
    H -- "json" --> I
    H -- "text" --> J
    I --> K["process.exit(code)"]
    J --> K
```
Sources: [src/errors/handler.ts:5-124](), [src/errors/api.ts:31-96](), [src/output/formatter.ts:3-10]()

## API Error Mapping

The `mapApiError` function translates MiniMax API responses into `CLIError` objects. It handles standard HTTP status codes and MiniMax-specific application-level errors.

### Application-Level Errors (`base_resp`)
The CLI recognizes specific status codes returned in the JSON body, even if the HTTP status is 200/400:
*   **Codes 1002, 1039**: Mapped to `ExitCode.CONTENT_FILTER` [src/errors/api.ts:64-70]().
*   **Codes 1028, 1030**: Mapped to `ExitCode.QUOTA` (Insufficient balance) [src/errors/api.ts:73-80]().
*   **Code 2061**: Mapped to `ExitCode.QUOTA` (Model not supported by plan) [src/errors/api.ts:83-90]().

### Plan-Specific Hints
`mapApiError` uses `planHintForUrl` to suggest upgrades based on the endpoint. For example, requests to `/music_generation` failing with quota errors trigger a hint that Music-2.6 requires the Max plan [src/errors/api.ts:16-24]().

**API Error Mapping Entities**
Title: "API Response to CLIError Mapping"
```mermaid
classDiagram
    class ApiErrorBody {
        +base_resp: Object
        +error: Object
    }
    class mapApiError {
        +status: number
        +body: ApiErrorBody
        +url: string
    }
    class CLIError {
        +message: string
        +exitCode: ExitCode
        +hint: string
        +toJSON()
    }
    class SDKError {
        +name: "SDKError"
    }
    
    ApiErrorBody --* mapApiError : "Input"
    mapApiError ..> CLIError : "Instantiates"
    CLIError <|-- SDKError : "Inherits"
    CLIError --* ExitCode : "Uses"
```
Sources: [src/errors/api.ts:4-14](), [src/errors/api.ts:31-45](), [src/errors/codes.ts:1-10](), [src/errors/base.ts:25-35]()

## Error Reference (ERRORS.md)

The project maintains an `ERRORS.md` file that serves as a comprehensive catalog of all user-facing error scenarios.

### Common Scenarios
*   **Auth**: API key rejection (401/403) [src/errors/api.ts:39-45]() and OAuth token exchange failures [ERRORS.md:16-16]().
*   **Video**: Task failures with `status_msg` [ERRORS.md:81-82]() and polling timeouts [ERRORS.md:85-85]().
*   **Text**: Invalid JSON in `--messages-file` or `--tool` arguments [ERRORS.md:49-52]().
*   **Filesystem**: Disk full errors during audio or video synthesis [ERRORS.md:104-104](), [ERRORS.md:119-119]().
*   **SDK**: Pre-flight checks like `File not found` during upload [src/sdk/file/index.ts:29-31]().

Sources: [ERRORS.md:1-210](), [src/errors/api.ts:16-96](), [src/sdk/file/index.ts:20-77]()

---

# Page: Build, Release, and Updates

# Build, Release, and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-pr-review.yml](.github/workflows/ai-pr-review.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.ts](build.ts)
- [docs/cli-design.md](docs/cli-design.md)
- [src/commands/update.ts](src/commands/update.ts)
- [src/update/checker.ts](src/update/checker.ts)
- [src/update/self-update.ts](src/update/self-update.ts)
- [src/version.ts](src/version.ts)
- [test/version.test.ts](test/version.test.ts)

</details>



This section describes the lifecycle of the `mmx-cli` codebase, from local compilation and bundling to automated GitHub releases and the self-update mechanism. The project leverages **Bun** as its primary toolkit for building and testing, while maintaining compatibility with **Node.js** for distribution via npm and standalone binaries.

### Build and Release Overview

The build process transforms TypeScript source files into a single, minified, and executable JavaScript file. This artifact is then distributed via two main channels:
1.  **npm**: A standard Node.js package (`mmx-cli`) containing the bundled script [package.json:2-13]().
2.  **GitHub Releases**: Triggered by version tags, providing automated release notes, npm publishing, and standalone binaries for various platforms [ .github/workflows/release.yml:1-39]().

**Build & Release Pipeline**

```mermaid
graph TD
    subgraph "Local Development"
        A["src/main.ts"] -->|"bun run build"| B["build.ts"]
    end

    subgraph "Build Pipeline (build.ts)"
        B --> C["Bun.build"]
        C -->|"Bundle & Minify"| D["dist/mmx.mjs"]
        D --> E["Inject Shebang"]
        E --> F["writeFileSync"]
    end

    subgraph "CI/CD (GitHub Actions)"
        G[".github/workflows/release.yml"] -->|"Triggers on v* tags"| H["npm publish"]
        G --> I["Create GitHub Release"]
        I --> J["Upload Binaries & manifest.json"]
    end

    F --> G
```

Sources: [build.ts:1-21](), [.github/workflows/release.yml:1-39](), [package.json:24-28]()

---

## 7.1 Build Pipeline

The build pipeline is orchestrated by `build.ts`. It uses the `Bun.build` API to compile the entrypoint `src/main.ts` into a target-compatible Node.js module [build.ts:10-18](). 

Key responsibilities of the pipeline include:
*   **CLI Bundling**: Collapsing the `src/` directory into `dist/mmx.mjs` [build.ts:6-13]().
*   **SDK Generation**: Compiling `src/sdk/index.ts` into `dist/sdk.mjs` with generated type definitions via `bun-plugin-dts` [build.ts:26-33]().
*   **Version Injection**: Using the `define` property to bake the current version string into `process.env.CLI_VERSION` [build.ts:17-17]().
*   **Shebang Injection**: Prepending `#!/usr/bin/env node\n` to the top of the generated CLI file to ensure it can be executed directly as a binary [build.ts:20-21]().
*   **Minification**: Reducing the file size for faster distribution, unless the `--dev` flag is used [build.ts:8-15]().

For details, see [Build Pipeline](#7.1).

Sources: [build.ts:1-37](), [src/version.ts:1-3]()

---

## 7.2 Self-Update Mechanism

The CLI includes a robust self-update mechanism that can detect new versions and perform atomic binary swaps. This is used both for the background update checker and the explicit update command.

### Update Checker
The `checkForUpdate` function runs in the background (throttled to once every 24 hours) to query the GitHub Releases API for the latest tag [src/update/checker.ts:53-76](). If a new version is found, a notification is stored and later displayed to the user during CLI execution.

### Update Execution
The `mmx update` command handles the update flow. While it currently suggests `npm update -g` [src/commands/update.ts:11-15](), the underlying engine in `src/update/self-update.ts` supports:
*   **Platform Detection**: Identifying OS (Darwin/Linux), Architecture (x64/arm64), and C-library (glibc/musl) [src/update/self-update.ts:28-52]().
*   **Manifest Verification**: Fetching a `manifest.json` from GitHub to retrieve the expected SHA-256 checksum [src/update/self-update.ts:85-90]().
*   **Atomic Swap**: Downloading the new binary to a temporary location, verifying the checksum, and then performing an atomic `renameSync` or a backup-and-replace to update the current executable [src/update/self-update.ts:149-186]().

**Update Subsystem Architecture**

```mermaid
graph TD
    subgraph "Update Engine (self-update.ts)"
        D1["detectPlatform()"] --> R1["resolveUpdateTarget()"]
        V1["resolveVersion(channel)"] --> R1
        R1 --> M1["fetchManifest()"]
        M1 --> A1["applySelfUpdate()"]
        A1 --> S1["verifySha256()"]
        S1 --> SW["Atomic Binary Swap"]
    end

    subgraph "Background Checker (checker.ts)"
        C1["checkForUpdate()"] --> F1["fetchLatestVersion()"]
        F1 --> ST["update-state.json"]
        ST --> P1["getPendingUpdateNotification()"]
    end

    subgraph "CLI Integration"
        U1["src/commands/update.ts"]
        M2["src/main.ts"] --> C1
    end
```

For details, see [Self-Update Mechanism](#7.2).

Sources: [src/update/self-update.ts:1-186](), [src/update/checker.ts:1-77](), [src/commands/update.ts:1-17]()

---

# Page: Build Pipeline

# Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.ts](build.ts)
- [package.json](package.json)
- [src/commands/update.ts](src/commands/update.ts)
- [src/version.ts](src/version.ts)
- [test/version.test.ts](test/version.test.ts)

</details>



The build pipeline for the MiniMax CLI (`mmx`) is a streamlined process that transforms TypeScript source code into a single, executable, minified JavaScript file. It leverages the **Bun** runtime's high-performance bundler to handle dependency resolution, version injection, and asset preparation for distribution via npm and GitHub Releases.

## Build Process Overview

The primary entry point for the build process is `build.ts`. This script orchestrates the bundling of `src/main.ts` into a production-ready artifact located at `dist/mmx.mjs`, as well as an SDK artifact at `dist/sdk.mjs`.

### Key Build Stages

| Stage | Description | Code Reference |
| :--- | :--- | :--- |
| **Version Resolution** | Determines the CLI version from the `VERSION` environment variable or `package.json`. | [build.ts:4-5]() |
| **CLI Bundling** | Uses `Bun.build` to compile and minify the CLI source into `dist/mmx.mjs`. | [build.ts:10-18]() |
| **SDK Bundling** | Compiles `src/sdk/index.ts` into `dist/sdk.mjs` with generated type definitions. | [build.ts:26-33]() |
| **Define Injection** | Injects the resolved version string into the code via global constant replacement. | [build.ts:17-17]() |
| **Shebang Prepending** | Adds `#!/usr/bin/env node` to the top of `dist/mmx.mjs` for Node.js execution. | [build.ts:20-21]() |

**Sources:** [build.ts:1-38](), [package.json:1-47]()

## Implementation Detail: build.ts

The `build.ts` script uses the `Bun.build` API to perform the heavy lifting. Unlike traditional bundlers, Bun provides a native implementation that handles TypeScript and minification in a single pass.

### Bundler Configuration
The configuration passed to `Bun.build` for the CLI in [build.ts:10-18]() includes:
- **`entrypoints`**: Set to `['src/main.ts']`, the CLI's main entry point [build.ts:11-11]().
- **`target`**: Set to `'node'`, ensuring compatibility with Node.js environments (version ≥18 as specified in [package.json:7-7]()).
- **`minify`**: Controlled by the `--dev` flag; defaults to `true` for production builds [build.ts:8-15]().
- **`external`**: The `undici` library is marked as external to be resolved at runtime [build.ts:16-16]().
- **`define`**: Replaces `process.env.CLI_VERSION` with the static version string [build.ts:17-17](). This ensures that `src/version.ts` can resolve the correct version even after bundling [src/version.ts:3-3]().

### SDK and Types
The pipeline also builds a secondary artifact, `dist/sdk.mjs`, from `src/sdk/index.ts` [build.ts:27-27](). It uses the `bun-plugin-dts` plugin to automatically generate `dist/index.d.ts` [build.ts:32-32](), which is exported via `package.json` [package.json:17-23]().

### Artifact Post-processing
After the CLI bundle is generated, `build.ts` reads `dist/mmx.mjs` back into memory to prepend the Node.js shebang [build.ts:20-21](). This is critical for the `bin` mapping in `package.json` [package.json:9-11]() to function correctly when the package is installed globally.

### Build Pipeline Logic
The following diagram illustrates the flow of data from source files to the final executable artifact.

**Title: Build Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Input_Space"
        SRC["src/main.ts"]
        SDK_SRC["src/sdk/index.ts"]
        PKG_JSON["package.json"]
        ENV_VAR["process.env.VERSION"]
    end

    subgraph "Processing_build_ts"
        BUN_BUILD_CLI["Bun.build(CLI)"]
        BUN_BUILD_SDK["Bun.build(SDK)"]
        VER_RES["Version_Resolver"]
        SHEBANG["Shebang_Prepend"]
        DTS_GEN["bun-plugin-dts"]
    end

    subgraph "Output_Space"
        DIST_MJS["dist/mmx.mjs"]
        DIST_SDK["dist/sdk.mjs"]
        DIST_DTS["dist/index.d.ts"]
    end

    ENV_VAR --> VER_RES
    PKG_JSON --> VER_RES
    VER_RES -- "CLI_VERSION" --> BUN_BUILD_CLI
    SRC --> BUN_BUILD_CLI
    BUN_BUILD_CLI --> DIST_MJS
    DIST_MJS --> SHEBANG
    SHEBANG --> DIST_MJS

    SDK_SRC --> BUN_BUILD_SDK
    BUN_BUILD_SDK --> DTS_GEN
    DTS_GEN --> DIST_DTS
    BUN_BUILD_SDK --> DIST_SDK
```
**Sources:** [build.ts:4-33](), [package.json:12-23](), [src/version.ts:1-3]()

## Distribution and Release

The build pipeline is integrated into the project's lifecycle through `package.json` scripts and GitHub Actions.

### Lifecycle Scripts
- **`npm run build`**: Executes `bun run build.ts` [package.json:26-26]().
- **`prepublishOnly`**: Ensures that a fresh production build is generated before `npm publish` is executed [package.json:28-28]().
- **`build:dev`**: Runs the build script with the `--dev` flag to disable minification [package.json:27-27](), [build.ts:8-15]().

### Automated Release Workflow
The `.github/workflows/release.yml` file automates the production of artifacts when a new version tag (e.g., `v*`) is pushed [.github/workflows/release.yml:3-6]().

1. **Environment Setup**: Installs Bun and project dependencies [.github/workflows/release.yml:17-19]().
2. **Build**: Runs `bun run build` to generate all artifacts in the `dist/` directory [.github/workflows/release.yml:21-21]().
3. **GitHub Release**: Creates a new release on GitHub and generates release notes [.github/workflows/release.yml:23-28]().
4. **NPM Publish**: Publishes the package to the npm registry [.github/workflows/release.yml:35-38](). The files included are controlled by the `files` array in `package.json` [package.json:12-16]().

**Title: Release Workflow Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub_Actions_release_yml"
        STEP_BUILD["run: bun run build"]
        STEP_PUB["run: npm publish"]
    end

    subgraph "Code_Entities"
        BUILD_TS["build.ts"]
        PKG_FILES["package.json#files"]
        BIN_MAP["package.json#bin"]
        EXPORTS["package.json#exports"]
    end

    subgraph "Artifacts"
        MMX_MJS["dist/mmx.mjs"]
        SDK_MJS["dist/sdk.mjs"]
        NPM_REG["NPM_Registry"]
    end

    STEP_BUILD --> BUILD_TS
    BUILD_TS --> MMX_MJS
    BUILD_TS --> SDK_MJS
    MMX_MJS --> PKG_FILES
    SDK_MJS --> EXPORTS
    PKG_FILES --> STEP_PUB
    BIN_MAP --> STEP_PUB
    STEP_PUB --> NPM_REG
```
**Sources:** [.github/workflows/release.yml:11-39](), [package.json:9-28](), [build.ts:4-33]()

## Artifact Specifications

The final artifacts are self-contained ES modules designed to run in Node.js environments.

| Property | Value / Detail | Source |
| :--- | :--- | :--- |
| **CLI Format** | ES Module (`.mjs`) | [build.ts:6-6]() |
| **CLI Shebang** | `#!/usr/bin/env node` | [build.ts:21-21]() |
| **SDK Format** | ES Module (`.mjs`) | [build.ts:7-7]() |
| **Node Support** | `node >= 18` | [package.json:7-7]() |
| **Bin Mapping** | `mmx` -> `dist/mmx.mjs` | [package.json:9-11]() |

**Sources:** [build.ts:4-37](), [package.json:7-11](), [src/commands/update.ts:11-15]()

---

# Page: Self-Update Mechanism

# Self-Update Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.ts](build.ts)
- [src/commands/update.ts](src/commands/update.ts)
- [src/update/checker.ts](src/update/checker.ts)
- [src/update/self-update.ts](src/update/self-update.ts)

</details>



The self-update mechanism ensures that the `mmx-cli` remains current by providing both an automated background update checker and a manual update path. It handles platform detection (OS, Architecture, and C-standard library), fetches version metadata from GitHub Releases, verifies binary integrity via SHA-256 checksums, and performs atomic binary replacement on the host filesystem.

## Update Strategy and Channels

The CLI supports three types of update resolution channels through the `Channel` type [src/update/self-update.ts:26-26]().

| Channel | Resolution Logic | Implementation |
| :--- | :--- | :--- |
| `stable` | Fetches the latest non-prerelease from GitHub. | `resolveVersion('stable')` [src/update/self-update.ts:78-83]() |
| `latest` | Fetches the most recent release, including pre-releases. | `resolveVersion('latest')` [src/update/self-update.ts:70-76]() |
| `exact` | Uses a specific version tag (e.g., `v0.2.0`). | `resolveVersion(tag)` [src/update/self-update.ts:64-67]() |

**Sources:** [src/update/self-update.ts:26-26](), [src/update/self-update.ts:63-83]()

## Platform Detection

Before downloading an update, the CLI identifies the host environment to select the correct binary artifact. This is critical for Linux environments where both `glibc` and `musl` (e.g., Alpine Linux) may be present.

### Implementation: `detectPlatform`
The `detectPlatform` function maps `process.platform` and `process.arch` to supported identifiers [src/update/self-update.ts:28-36](). On Linux systems, it executes `ldd /bin/ls` via `execSync` to check for the presence of the `musl` string to differentiate the libc implementation [src/update/self-update.ts:43-49]().

**Supported Combinations:**
* `darwin-x64` / `darwin-arm64`
* `linux-x64` / `linux-arm64`
* `linux-x64-musl` / `linux-arm64-musl`

**Sources:** [src/update/self-update.ts:28-52]()

## Update Lifecycle

The update process is split into resolution, download, verification, and replacement.

### 1. Target Resolution
The `resolveUpdateTarget` function coordinates the discovery of the update artifact [src/update/self-update.ts:132-147](). It fetches a `manifest.json` from the GitHub release, which contains checksums and metadata for all supported platforms [src/update/self-update.ts:85-90]().

### 2. Binary Replacement
The `applySelfUpdate` function performs the physical update [src/update/self-update.ts:149-186](). It downloads the binary to a temporary directory using `downloadFile` [src/update/self-update.ts:150-154](), verifies its SHA-256 hash using `verifySha256` [src/update/self-update.ts:162-163](), and attempts an atomic `renameSync` to replace the current executable [src/update/self-update.ts:170-170](). 

If a cross-device link error occurs (e.g., `/tmp` is on a different partition than the binary), it falls back to a copy-and-rename strategy with a `.bak` file for rollback safety [src/update/self-update.ts:171-185]().

### Update Logic Flow
This diagram illustrates the flow from version resolution to filesystem replacement.

```mermaid
graph TD
    subgraph "Resolution_Space"
    A["resolveUpdateTarget(channel)"] --> B["detectPlatform()"]
    A --> C["resolveVersion(channel)"]
    C --> D["fetchManifest(version)"]
    end

    subgraph "Execution_Space"
    D --> E["applySelfUpdate(target, currentBin)"]
    E --> F["downloadFile(url, tmp)"]
    F --> G["verifySha256(tmp, checksum)"]
    G --> H["chmodSync(tmp, 0o755)"]
    H --> I{"renameSync(tmp, currentBin)"}
    I -- "Success" --> J["Update_Complete"]
    I -- "Cross-device_Error" --> K["Copy_Backup_Strategy"]
    K --> J
    end
```
**Sources:** [src/update/self-update.ts:132-186]()

## Background Update Checker

The CLI includes a passive update checker in `src/update/checker.ts` to notify users of new versions without blocking command execution.

### Throttling and State
To avoid hitting GitHub API rate limits, the checker stores its state in a file defined by `STATE_FILE()` (typically `~/.mmx/update-state.json`) [src/update/checker.ts:5-13](). It only performs a network check if more than 24 hours (`CHECK_INTERVAL_MS`) have passed since the last check [src/update/checker.ts:6-6](), [src/update/checker.ts:61-66]().

### Notification Lifecycle
1. **Check**: `checkForUpdate(currentVersion)` is called during CLI startup. It skips checks in CI environments or non-TTY streams [src/update/checker.ts:53-55]().
2. **Fetch**: If the throttle allows, it calls `fetchLatestVersion()` against the GitHub API with a 3-second timeout [src/update/checker.ts:30-45]().
3. **Compare**: It compares the `tag_name` from GitHub with the `currentVersion` (normalizing with a `v` prefix) [src/update/checker.ts:73-75]().
4. **Notify**: If a newer version exists, it sets `pendingNotification`. The main entrypoint can later retrieve this via `getPendingUpdateNotification()` to print a message to the user [src/update/checker.ts:47-51]().

**Sources:** [src/update/checker.ts:1-77]()

## Data Flow: Update Entities

This diagram maps the natural language update process to the specific code entities and data structures used in the implementation.

```mermaid
classDiagram
    class Manifest {
        +version: string
        +platforms: Record~string, ManifestPlatform~
    }
    class ManifestPlatform {
        +checksum: string
        +size: number
    }
    class UpdateTarget {
        +version: string
        +downloadUrl: string
        +checksum: string
    }
    class UpdateState {
        +lastChecked: number
        +latestVersion: string
    }

    UpdateTarget <.. Manifest : "Extracted_from"
    Manifest *-- ManifestPlatform : "Contains"
    UpdateState ..> "update-state.json" : "Persisted_via_writeState()"
    
    class self_update_ts {
        +resolveUpdateTarget(channel)
        +applySelfUpdate(target, currentBin)
        +detectPlatform()
        +verifySha256(filePath, expected)
    }
    class checker_ts {
        +checkForUpdate(currentVersion)
        +getPendingUpdateNotification()
        +fetchLatestVersion()
    }

    self_update_ts ..> UpdateTarget : "Produces"
    checker_ts ..> UpdateState : "Manages"
```
**Sources:** [src/update/self-update.ts:10-24](), [src/update/self-update.ts:28-147](), [src/update/checker.ts:10-13](), [src/update/checker.ts:30-77]()

## Manual Update Command

The CLI provides a manual `update` command. In the current implementation, this command informs the user of their current version (using `CLI_VERSION`) and provides instructions for updating via `npm` [src/commands/update.ts:11-15]().

* **Current Version**: Resolved from the bundled `CLI_VERSION` constant [src/commands/update.ts:2-2](), which is injected during the build process [build.ts:17-17]().
* **Command Definition**: Uses `defineCommand` to register the `update` verb [src/commands/update.ts:4-16]().

**Sources:** [src/commands/update.ts:1-17](), [build.ts:10-18]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/detect-region.ts](src/config/detect-region.ts)
- [src/sdk/image/index.ts](src/sdk/image/index.ts)
- [test/auth/timeout-fix.test.ts](test/auth/timeout-fix.test.ts)
- [test/commands/aliases.test.ts](test/commands/aliases.test.ts)
- [test/commands/file/delete.test.ts](test/commands/file/delete.test.ts)
- [test/commands/file/list.test.ts](test/commands/file/list.test.ts)
- [test/polling/poll.test.ts](test/polling/poll.test.ts)
- [test/sdk/image.test.ts](test/sdk/image.test.ts)
- [test/sdk/text.test.ts](test/sdk/text.test.ts)
- [test/sdk/video.test.ts](test/sdk/video.test.ts)

</details>



The `mmx-cli` test suite is designed to ensure the reliability of command execution, authentication flows, and API interactions. It utilizes the **Bun test runner** for high-performance execution and a custom **mock server infrastructure** to simulate MiniMax API responses without making actual network calls.

## Test Runner and Organization

The project uses `bun test` as its primary test runner, leveraging Bun's built-in support for TypeScript and fast startup times [test/sdk/text.test.ts:1-1](). The test directory structure mirrors the `src/` directory to maintain a clear relationship between implementation and verification.

| Component | Description |
| :--- | :--- |
| **Test Runner** | `bun test` |
| **Mocking** | Custom `Bun.serve` based mock server [test/helpers/mock-server.ts:14-14]() |
| **Assertions** | Standard `expect` matches from `bun:test` [test/sdk/text.test.ts:1-1]() |
| **Mocking Modules** | `mock.module` for silencing UI components like spinners [test/polling/poll.test.ts:6-9]() |
| **Organization** | Mirroring `src/` (e.g., `test/sdk/` for `src/sdk/` or `test/commands/` for `src/commands/`) |

Sources: [test/helpers/mock-server.ts:14-14](), [test/sdk/text.test.ts:1-1](), [test/polling/poll.test.ts:6-9]()

## Test Infrastructure

To provide a hermetic testing environment, the suite relies on a local mock server and unit-level mocks for global functions like `fetch`.

### Mock Server Infrastructure
The `createMockServer` utility spins up a temporary HTTP server on a random available port [test/helpers/mock-server.ts:13-15](). It supports:
*   **Path Matching**: Exact match or prefix-based routing [test/helpers/mock-server.ts:21-31]().
*   **JSON Responses**: Helper for standard API payloads [test/helpers/mock-server.ts:49-54]().
*   **SSE Streaming**: Simulates Server-Sent Events for chat and music generation [test/helpers/mock-server.ts:56-64]().

### Polling and Global Mocks
For asynchronous tasks like video generation, the suite mocks `globalThis.fetch` to simulate multiple polling attempts and state transitions (e.g., from `Processing` to `Success`) [test/polling/poll.test.ts:35-52](). It also tests region detection logic by intercepting probes to `/v1/token_plan/remains` [test/auth/timeout-fix.test.ts:32-38]().

For details on the implementation of these helpers, see **[Test Infrastructure](#8.1)**.

Sources: [test/helpers/mock-server.ts:13-64](), [test/polling/poll.test.ts:35-52](), [test/auth/timeout-fix.test.ts:32-38]()

## System Testing Overview

The following diagram illustrates how the test suite bridges the gap between SDK/CLI logic and the simulated API environment.

### API Interaction Lifecycle in Tests
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'Generate a sunset image'"]
    end

    subgraph "Code Entity Space (Testing Infrastructure)"
        direction TB
        TestFile["test/sdk/image.test.ts"]
        MockSrv["createMockServer()"]
        SDK["MiniMaxSDK.image.generate()"]
        Handler["RouteHandler"]
        
        UI -.->|Invokes| TestFile
        TestFile -->|Setup| MockSrv
        TestFile -->|Execute| SDK
        SDK -->|HTTP POST /v1/image_generation| MockSrv
        MockSrv -->|Dispatch| Handler
        Handler -->|jsonResponse()| SDK
    end
```
Sources: [test/sdk/image.test.ts:41-67](), [test/helpers/mock-server.ts:1-11]()

## Test Coverage Areas

The test suite is divided into several primary domains:

### 1. Parameter Validation
These tests ensure that the CLI/SDK catches invalid inputs before making network requests.
*   **Dimension Checks**: Verifying image/video dimensions are multiples of 8 and within range [test/sdk/image.test.ts:125-147]().
*   **Dependency Logic**: Ensuring specific flags are used together (e.g., `last_frame_image` requiring `first_frame_image`) [test/sdk/video.test.ts:65-69]().
*   **Auth Style Fallback**: Testing that `detectRegion` probes both `Bearer` and `x-api-key` headers [test/auth/timeout-fix.test.ts:24-78]().

### 2. Command and API Tests
These tests verify that responses from the API are correctly handled and persisted.
*   **File Management**: Testing that `file delete` sends the correct `file_id` [test/commands/file/delete.test.ts:82-109]() and `file list` handles empty states [test/commands/file/list.test.ts:71-83]().
*   **File Persistence**: Testing that `ImageSDK.save` correctly writes base64 or URL data to the local filesystem [test/sdk/image.test.ts:70-103]().
*   **Streaming**: Asserting that SSE streams correctly skip empty events and parse content blocks [test/sdk/text.test.ts:40-75]().
*   **Polling Logic**: Verifying that the `poll()` engine handles timeouts and failure states correctly [test/polling/poll.test.ts:67-98]().

### 3. Alias and Registry Resolution
Tests in `test/commands/aliases.test.ts` ensure that command shorthands and flag aliases (like `--prompt` for `--message`) resolve to the correct execution nodes in the `CommandRegistry` [test/commands/aliases.test.ts:5-29]().

For detailed patterns on mocking and assertions, see **[Command and Auth Tests](#8.2)**.

### SDK Validation and Execution Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        Input["generate(params)"]
        Val["validateParams()"]
        Fetch["fetch(baseUrl)"]
        Mock["MockServer / RouteHandler"]
        Err["Throw Error"]

        Input --> Val
        Val -- "Invalid" --> Err
        Val -- "Valid" --> Fetch
        Fetch --> Mock
        Mock -->|Response| Fetch
    end
```
Sources: [test/sdk/image.test.ts:125-153](), [test/sdk/video.test.ts:58-107](), [test/commands/aliases.test.ts:31-49]()

## Child Pages
*   **[Test Infrastructure](#8.1)**: Deep dive into `mock-server.ts`, SSE simulation, and fixture organization.
*   **[Command and Auth Tests](#8.2)**: Detailed examples of testing individual CLI commands, credential resolution logic, and SDK parameter validation.

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/output/quota-table.ts](src/output/quota-table.ts)
- [test/fixtures/error-rate-limit.json](test/fixtures/error-rate-limit.json)
- [test/fixtures/oauth-refresh-response.json](test/fixtures/oauth-refresh-response.json)
- [test/fixtures/oauth-token-response.json](test/fixtures/oauth-token-response.json)
- [test/fixtures/quota-response.json](test/fixtures/quota-response.json)
- [test/fixtures/text-chat-response.json](test/fixtures/text-chat-response.json)
- [test/output/quota-table.test.ts](test/output/quota-table.test.ts)

</details>



The `mmx-cli` test infrastructure is designed to provide hermetic, reproducible testing of CLI commands and HTTP client logic without requiring access to the live MiniMax production API. It leverages the **Bun** test runner and a custom lightweight mock server to simulate API responses, Server-Sent Events (SSE), and network error conditions.

## Mock Server Infrastructure

The core of the testing suite is the `MockServer`, defined in `test/helpers/mock-server.ts`. This utility allows tests to spin up a local HTTP server that intercepts requests and returns predefined responses.

### Implementation Details

*   **Random Port Allocation**: The server uses `port: 0` when calling `Bun.serve`, which instructs the operating system to assign a random available port [test/helpers/mock-server.ts:14-15](). This prevents port collisions during parallel test execution.
*   **Route Resolution**: The server resolves handlers by checking for an exact path match or a method-prefixed path (e.g., `POST /v1/test`) [test/helpers/mock-server.ts:21-21](). If no exact match is found, it attempts a prefix match before falling back to a 404 response [test/helpers/mock-server.ts:26-36]().
*   **Response Helpers**:
    *   `jsonResponse`: Wraps data in a JSON string and sets the `application/json` content-type header [test/helpers/mock-server.ts:49-54]().
    *   `sseResponse`: Simulates a Server-Sent Events stream by formatting an array of data objects into the `data: ...\n\n` protocol, concluding with the `[DONE]` marker used by the MiniMax API [test/helpers/mock-server.ts:56-64]().

### Mock Server Request Flow

This diagram illustrates how a test case interacts with the `MockServer` and the `requestJson` client.

**Mock Server Lifecycle**
```mermaid
sequenceDiagram
    participant T as "test/client/http.test.ts"
    participant MS as "test/helpers/mock-server.ts (createMockServer)"
    participant C as "src/client/http.ts (requestJson)"
    
    T->>MS: "createMockServer({ routes })"
    MS-->>T: "return { url, port, close }"
    T->>C: "requestJson(config, { url: server.url + '/path' })"
    C->>MS: "HTTP Request"
    MS->>MS: "Match route in opts.routes"
    MS-->>C: "Response (jsonResponse/sseResponse)"
    C-->>T: "Parsed JSON / Error"
    T->>MS: "server.close()"
```
**Sources:** [test/helpers/mock-server.ts:13-47](), [test/helpers/mock-server.ts:49-64]()

## Test Fixtures

The `test/fixtures/` directory contains static JSON files that represent authentic API payloads. These fixtures ensure that tests are validated against the actual data structures returned by the MiniMax platform.

| Fixture File | Purpose | Key Entities |
| :--- | :--- | :--- |
| `text-chat-response.json` | Non-streaming chat response | `content`, `usage`, `stop_reason` [test/fixtures/text-chat-response.json:5-16]() |
| `quota-response.json` | Account quota status | `model_remains`, `remains_time` [test/fixtures/quota-response.json:6-11]() |
| `oauth-token-response.json` | Successful login payload | `access_token`, `refresh_token`, `expires_in` [test/fixtures/oauth-token-response.json:2-4]() |
| `oauth-refresh-response.json` | Token rotation response | `access_token` (refreshed) [test/fixtures/oauth-refresh-response.json:2-2]() |
| `error-rate-limit.json` | API error simulation | `base_resp`, `status_code: 1028` [test/fixtures/error-rate-limit.json:2-4]() |

**Sources:** [test/fixtures/text-chat-response.json:1-17](), [test/fixtures/quota-response.json:1-47](), [test/fixtures/error-rate-limit.json:1-7](), [test/fixtures/oauth-token-response.json:1-7](), [test/fixtures/oauth-refresh-response.json:1-7]()

## Testing Patterns

### Quota Table Rendering
Tests for visual output components, such as `renderQuotaTable`, verify that the CLI correctly interprets API data for the end-user. For example, tests in `test/output/quota-table.test.ts` ensure that:
*   The `weekly_boost_permille` factor is applied to percentage calculations [test/output/quota-table.test.ts:133-160]().
*   Unlimited status (status code `3`) is rendered correctly as "无限" or "unlimited" based on the region [test/output/quota-table.test.ts:192-223]().
*   Values are clamped at a maximum display percentage (e.g., 200%) to maintain UI readability [test/output/quota-table.test.ts:162-190]().

### Data Flow: From Fixture to Test Assertion
The following diagram shows how fixtures are integrated into the command testing lifecycle.

**Fixture Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests text chat"]
        B["API returns rate limit error"]
        C["User checks account quota"]
    end

    subgraph "Code Entity Space"
        direction LR
        F1["test/fixtures/text-chat-response.json"] --> H1["RouteHandler"]
        H1 --> MS["createMockServer"]
        MS --> CMD1["mmx text chat"]
        CMD1 --> T1["expect(output).toContain('Hello!')"]

        F2["test/fixtures/error-rate-limit.json"] --> H2["RouteHandler"]
        H2 --> MS2["createMockServer"]
        MS2 --> CMD2["mmx image generate"]
        CMD2 --> T2["expect(err).toThrow('Daily quota exhausted')"]

        F3["test/fixtures/quota-response.json"] --> H3["renderQuotaTable"]
        H3 --> CMD3["mmx quota show"]
        CMD3 --> T3["expect(output).toContain('MiniMax-M*')"]
    end
```
**Sources:** [test/helpers/mock-server.ts:1-5](), [test/fixtures/text-chat-response.json:8-8](), [test/fixtures/error-rate-limit.json:4-4](), [test/output/quota-table.test.ts:90-101]()

## Running Tests

Tests are executed using the `bun test` runner. The infrastructure is optimized for speed by using Bun's native test runner and the lightweight `MockServer`.

*   **Run all tests**: `bun test`
*   **Run specific file**: `bun test test/output/quota-table.test.ts`
*   **Watch mode**: `bun test --watch`

The `MockServer` provides a `close()` method which must be called to release the assigned port and stop the `Bun.serve` instance [test/helpers/mock-server.ts:43-46]().

**Sources:** [test/helpers/mock-server.ts:14-15](), [test/helpers/mock-server.ts:43-46]()

---

# Page: Command and Auth Tests

# Command and Auth Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/image/index.ts](src/sdk/image/index.ts)
- [src/sdk/music/index.ts](src/sdk/music/index.ts)
- [src/sdk/speech/index.ts](src/sdk/speech/index.ts)
- [src/utils/audio-formats.ts](src/utils/audio-formats.ts)
- [test/commands/auth/login.test.ts](test/commands/auth/login.test.ts)
- [test/commands/auth/logout.test.ts](test/commands/auth/logout.test.ts)
- [test/commands/auth/status.test.ts](test/commands/auth/status.test.ts)
- [test/commands/config/set.test.ts](test/commands/config/set.test.ts)
- [test/commands/config/show.test.ts](test/commands/config/show.test.ts)
- [test/commands/image/generate.test.ts](test/commands/image/generate.test.ts)
- [test/commands/music/generate.test.ts](test/commands/music/generate.test.ts)
- [test/commands/quota/show.test.ts](test/commands/quota/show.test.ts)
- [test/commands/speech/synthesize.test.ts](test/commands/speech/synthesize.test.ts)
- [test/commands/text/chat.test.ts](test/commands/text/chat.test.ts)
- [test/commands/video/download.test.ts](test/commands/video/download.test.ts)
- [test/commands/video/generate.test.ts](test/commands/video/generate.test.ts)
- [test/polling/poll.test.ts](test/polling/poll.test.ts)
- [test/sdk/image.test.ts](test/sdk/image.test.ts)
- [test/sdk/music.test.ts](test/sdk/music.test.ts)
- [test/sdk/quota.test.ts](test/sdk/quota.test.ts)
- [test/sdk/speech.test.ts](test/sdk/speech.test.ts)
- [test/sdk/text.test.ts](test/sdk/text.test.ts)
- [test/sdk/video.test.ts](test/sdk/video.test.ts)
- [test/utils/audio-formats.test.ts](test/utils/audio-formats.test.ts)

</details>



This page details the test coverage for the `mmx-cli` command suite, including authentication, configuration, and AI generation commands. The testing infrastructure leverages the Bun test runner and a custom mock server to validate command execution, argument validation, and API integration.

## Overview of Test Coverage

The test suite is designed to verify the integrity of the command-line interface by simulating user input (flags and configuration) and mocking API responses. Tests generally fall into three categories:
1.  **Validation Tests**: Ensuring required flags are present and conflicting flags are caught before execution.
2.  **Mocked API Tests**: Using `createMockServer` to provide JSON or SSE responses and asserting on the console output.
3.  **Dry Run Tests**: Verifying that commands correctly generate request payloads without performing network side effects.

### Command Execution Lifecycle in Tests

The following diagram illustrates how a test case interacts with a command's `execute` method and the mock infrastructure.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Test Space"
        TEST["test/commands/text/chat.test.ts"]
        CONFIG["Config Object"]
        FLAGS["Command Flags"]
    end

    subgraph "Code Entity Space"
        CMD["chatCommand.execute()"]
        MOCK_SRV["MockServer (test/helpers/mock-server.ts)"]
        CLIENT["HttpClient (src/client/http.ts)"]
    end

    TEST -->|1. Setup| MOCK_SRV
    TEST -->|2. Invoke| CMD
    CMD -->|3. Request| CLIENT
    CLIENT -->|4. Fetch| MOCK_SRV
    MOCK_SRV -->|5. JSON/SSE| CLIENT
    CLIENT -->|6. Return| CMD
    CMD -->|7. console.log| TEST
    TEST -->|8. expect()| TEST
```
Sources: [test/sdk/text.test.ts:13-38](), [test/helpers/mock-server.ts:1-18]()

---

## Authentication and Configuration Tests

Auth tests ensure that the CLI correctly handles different credential states and login methods.

### Auth Commands
*   **`auth login`**: Validates that `--api-key` is mandatory when the `api-key` method is selected.
*   **`auth logout`**: Verifies the `dryRun` behavior, ensuring no files are modified when the flag is present [test/commands/auth/logout.test.ts:9-44]().
*   **`auth refresh`**: Asserts that an error is thrown if a refresh is attempted without an existing OAuth session [test/commands/auth/refresh.test.ts:9-36]().
*   **`auth status`**: Validates the JSON output format when no credentials are found, asserting `authenticated: false` [test/commands/auth/status.test.ts:9-45]().

### Config Commands
*   **`config set`**: Ensures that both `--key` and `--value` are provided and that the key exists within the valid `Config` schema [test/commands/config/set.test.ts:1-50]().
*   **`config show`**: Verifies that the current configuration (e.g., `base_url`, `timeout`) is correctly serialized to JSON for inspection [test/commands/config/show.test.ts:1-40]().

Sources: [test/commands/auth/logout.test.ts:1-45](), [test/commands/auth/refresh.test.ts:1-37](), [test/commands/auth/status.test.ts:1-46]()

---

## AI Generation Tests

Generation tests cover the complexity of prompt construction, especially for multi-modal and structured inputs.

### Text Chat
The `text chat` tests verify the `Anthropic Messages API` compatibility.
*   **Request/Response**: Mocks `/anthropic/v1/messages` and asserts that the assistant's response is printed to stdout [test/sdk/text.test.ts:13-38]().
*   **Streaming**: Validates that empty SSE data events are skipped during processing [test/sdk/text.test.ts:40-75]().
*   **Validation**: Throws when the messages array is empty [test/sdk/text.test.ts:81-83]().

### Music and Speech Generation
These commands share patterns for handling audio formats and hex-to-buffer conversion.
*   **Music Prompt Logic**: Requires at least one of `--prompt` or `--lyrics` [test/commands/music/generate.test.ts:35-39](). It specifically tests the logic that treats "无歌词" or "no lyrics" as an instrumental request [test/commands/music/generate.test.ts:118-144]().
*   **Structured Flags**: Music generation supports a wide array of structured flags (e.g., `--vocals`, `--genre`, `--bpm`) which are appended to the prompt in the `buildPrompt` method [src/sdk/music/index.ts:133-161](), [test/commands/music/generate.test.ts:74-90]().
*   **Speech Synthesize**: Validates that `--text` or `--text-file` is provided [test/commands/speech/synthesize.test.ts:9-37]().
*   **Audio Format Validation**: Both `music` and `speech` tests verify that invalid formats (e.g., `aac`) are rejected and that format-specific constraints (like `wav` not being supported in streaming) are enforced [test/commands/speech/synthesize.test.ts:235-261](), [test/utils/audio-formats.test.ts:36-49]().

### Image and Video Generation
*   **Image Dimensions**: Validates that `width` and `height` must be provided together, must be multiples of 8, and must fall between 512 and 2048 [test/commands/image/generate.test.ts:41-69](), [test/sdk/image.test.ts:125-153]().
*   **Video Mode Selection**: Asserts that the SDK auto-selects specific models (SEF vs S2V) based on the presence of `last_frame_image` or `subject_reference` [test/sdk/video.test.ts:88-106]().
*   **Async/Polling**: Validates task creation for async video generation [test/sdk/video.test.ts:13-34]().

**Data Structure Mapping**
```mermaid
classDiagram
    class ChatRequest {
        +string model
        +ChatMessage[] messages
        +boolean stream
    }
    class MusicRequest {
        +string model
        +string prompt
        +string lyrics
        +boolean instrumental
    }
    class VideoRequest {
        +string model
        +string prompt
        +string first_frame_image
    }
    class SpeechRequest {
        +string model
        +string text
        +AudioSetting audio_setting
    }
    
    ChatRequest <.. "text.test.ts" : validates
    MusicRequest <.. "music/generate.test.ts" : validates
    VideoRequest <.. "video.test.ts" : validates
    SpeechRequest <.. "speech.test.ts" : validates
```
Sources: [test/commands/music/generate.test.ts:47-72](), [test/commands/speech/synthesize.test.ts:39-78](), [test/sdk/video.test.ts:58-107](), [src/sdk/music/index.ts:27-56]()

---

## Polling and Async Tasks

For long-running tasks like video generation, tests verify the polling engine logic.
*   **Success Condition**: Asserts that `poll` completes when the `isComplete` callback returns true [test/polling/poll.test.ts:47-65]().
*   **Error Handling**: Verifies that polling throws an error when the task status indicates failure or when the operation times out [test/polling/poll.test.ts:67-98]().
*   **Immediate Return**: Ensures the engine returns immediately if the first request indicates success [test/polling/poll.test.ts:100-118]().

Sources: [test/polling/poll.test.ts:1-119]()

---

## Mocking Patterns

### Capture Output Pattern
Since commands use `console.log` for output, tests temporarily override it to assert on the results:
```typescript
const originalLog = console.log;
let output = '';
console.log = (msg: string) => { output += msg; };
try {
  await command.execute(config, flags);
  expect(output).toContain('expected string');
} finally {
  console.log = originalLog;
}
```
Sources: [test/commands/speech/synthesize.test.ts:55-77](), [test/commands/image/generate.test.ts:78-88]()

### Mock Server Pattern
The `createMockServer` helper allows defining routes that return specific JSON fixtures or SSE streams:
```typescript
server = createMockServer({
  routes: {
    '/v1/image_generation': () => jsonResponse({
      base_resp: { status_code: 0, status_msg: 'success' },
      data: { task_id: 'img-123' },
    }),
  },
});
```
Sources: [test/sdk/image.test.ts:42-53](), [test/sdk/text.test.ts:47-55]()

### File System Mocking
Tests for `ImageSDK.save` and `SpeechSDK.save` verify that files are correctly written to disk and that directories are created recursively [test/sdk/image.test.ts:70-123](), [test/sdk/speech.test.ts:73-108](). The `MusicSDK` also includes logic to decode hex-encoded audio strings into binary buffers before writing [src/sdk/music/index.ts:12-20]().

Sources: [test/sdk/image.test.ts:1-123](), [test/commands/music/generate.test.ts:1-200](), [test/utils/audio-formats.test.ts:1-74](), [test/sdk/quota.test.ts:1-49]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [SDK.md](SDK.md)
- [skill/SKILL.md](skill/SKILL.md)
- [src/args.ts](src/args.ts)
- [src/auth/setup.ts](src/auth/setup.ts)
- [src/commands/auth/login.ts](src/commands/auth/login.ts)
- [src/commands/help.ts](src/commands/help.ts)
- [src/commands/image/generate.ts](src/commands/image/generate.ts)
- [src/commands/music/generate.ts](src/commands/music/generate.ts)
- [src/commands/speech/synthesize.ts](src/commands/speech/synthesize.ts)
- [src/commands/text/chat.ts](src/commands/text/chat.ts)
- [src/commands/video/generate.ts](src/commands/video/generate.ts)
- [src/errors/codes.ts](src/errors/codes.ts)
- [src/main.ts](src/main.ts)
- [src/registry.ts](src/registry.ts)
- [src/types/api.ts](src/types/api.ts)
- [test/args.test.ts](test/args.test.ts)

</details>



This page defines codebase-specific terminology, architectural concepts, and domain jargon used throughout the `mmx-cli` project. It serves as a reference for onboarding engineers to understand how natural language concepts map to internal code entities.

## Core Concepts & Jargon

### Command Path
A `CommandPath` is an array of strings representing the hierarchical route to a specific command. For example, `mmx video generate` results in a path of `['video', 'generate']`.
*   **Implementation**: Resolved via `scanCommandPath` in `src/args.ts` and matched against the `CommandNode` trie in `src/registry.ts`.
*   **Code Pointer**: [src/registry.ts:72-81](), [src/registry.ts:48-58](), [src/args.ts:44-44]()

### Resource
The top-level grouping in the CLI grammar (e.g., `text`, `image`, `video`, `speech`, `music`). In the `CommandRegistry`, these are the first-level children of the `root` node.
*   **Code Pointer**: [src/registry.ts:40-46]()

### Skill
A set of metadata and instructions (located in `skill/SKILL.md`) that allows AI agents (like Cursor, Claude Code, or OpenClaw) to discover and use the CLI as a tool. It defines required flags like `--non-interactive` and `--quiet` for agentic use.
*   **Code Pointer**: [skill/SKILL.md:1-42]()

### Base Response (`base_resp`)
A standard envelope returned by MiniMax APIs containing `status_code` and `status_msg`. The CLI treats a non-zero `status_code` as an application-level error even if the HTTP status is 200.
*   **Code Pointer**: [src/types/api.ts:305-308]()

---

## Architectural Mapping

The following diagram bridges the gap between the user's natural language command and the internal classes/functions that handle the request.

### Command Execution Lifecycle
"How a string in the terminal becomes an API request."

```mermaid
graph TD
    User["User Input: 'mmx text chat'"] --> Main["main() in src/main.ts"]
    Main --> Scanner["scanCommandPath() in src/args.ts"]
    Scanner --> Registry["CommandRegistry.resolve() in src/registry.ts"]
    Registry --> Node["CommandNode (text -> chat)"]
    Node --> Def["defineCommand() in src/commands/text/chat.ts"]
    Def --> Parser["parseFlags() in src/args.ts"]
    Parser --> Execute["command.run() / execute()"]
    Execute --> Req["requestJson() in src/client/http.ts"]
    Req --> Endpoint["chatEndpoint() in src/client/endpoints.ts"]
```
**Sources**: [src/main.ts:44-84](), [src/registry.ts:72-128](), [src/commands/text/chat.ts:156-179](), [src/command.ts:31-41]()

---

## Technical Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events. Used for streaming text generation via `parseSSE`. | [src/client/stream.ts:1-10](), [src/commands/text/chat.ts:4]() |
| **Thinking Block** | A specific content block type (`thinking`) used by models to output internal reasoning before the final answer. | [src/types/api.ts:5]() |
| **Region** | The geographic API endpoint target (`global` vs `cn`). | [src/config/schema.ts:1-4]() |
| **Auto-Forwarding** | Registry logic that resolves `mmx quota` to `mmx quota show` if it's the only child. | [src/registry.ts:87-93]() |
| **Dual Region Probe** | The process in `detectRegion` that checks both `api.minimax.io` and `api.minimaxi.com` to validate an API key. | [src/commands/auth/login.ts:140-143](), [src/config/detect-region.ts:1-10]() |
| **SEF Mode** | Start-End Frame interpolation in video generation, enabled by providing both `--first-frame` and `--last-frame`. | [src/commands/video/generate.ts:24-24](), [src/commands/video/generate.ts:96-105]() |
| **S2V Mode** | Subject-to-Video generation for character consistency, enabled by `--subject-image`. | [src/commands/video/generate.ts:25-25](), [src/commands/video/generate.ts:108-110]() |

---

## Data Flow: Authentication & Configuration

This diagram maps the relationship between configuration files and the internal `Config` object used by the HTTP client.

### Configuration Resolution
"How the CLI decides which API Key and Region to use."

```mermaid
graph LR
    subgraph Filesystem["Filesystem (~/.mmx/)"]
        C[("ConfigFile in config.json")]
        K[("OAuthCredentials in credentials.json")]
    end

    subgraph Logic["src/config/loader.ts"]
        Load["loadConfig()"]
        Read["readConfigFile()"]
    end

    subgraph Runtime["src/auth/setup.ts"]
        Ensure["ensureAuth()"]
        ConfigObj["Config Object"]
    end

    C --> Read
    Read --> Load
    K --> Ensure
    Load --> ConfigObj
    ConfigObj --> Ensure
    Ensure --> AuthHeader["Authorization: Bearer ..."]
```
**Sources**: [src/config/loader.ts:35-50](), [src/auth/setup.ts:27-62](), [src/commands/auth/login.ts:157-162](), [src/auth/credentials.ts:1-15]()

---

## Command Registry Structure

The `CommandRegistry` uses a Trie (Prefix Tree) to store and resolve commands.

*   **`CommandNode`**: A recursive interface containing an optional `Command` object and a `Map` of child nodes. [src/registry.ts:34-37]()
*   **Alias-only Group**: A resolution logic where if multiple subcommands point to the same implementation (e.g., `search query` and `search web`), the registry resolves them identically. [src/registry.ts:98-105]()
*   **Help Rendering**: The registry includes private helpers `bold`, `accent`, and `dim` that use ANSI escape codes (e.g., `\x1b[1m`) only when `out.isTTY` is true. [src/registry.ts:136-138]()

**Sources**: [src/registry.ts:39-128]()

---

## AI Generation Definitions

*   **Subject Reference**: A parameter used in Image and Video generation to maintain consistency (e.g., character consistency). [src/types/api.ts:158-163](), [src/commands/image/generate.ts:106-129]()
*   **Lyrics Optimizer**: A boolean flag in music generation that triggers the model to auto-generate or refine lyrics based on the prompt. [src/types/api.ts:212](), [src/commands/music/generate.ts:25-25]()
*   **Thinking Indicator**: A terminal UI component (spinner) that animates while the model is in the "thinking" phase of a chat response. It uses Braille characters and HSL-to-RGB color shifting. [src/commands/text/chat.ts:45-90]()
*   **AIGC Watermark**: A digital watermark embedded in generated images, video, or music to identify them as AI-generated content for provenance. [src/types/api.ts:156](), [src/types/api.ts:224](), [src/commands/image/generate.ts:29-29]()
*   **Hex Output**: A transfer format where audio data is returned as a hex-encoded string in the JSON response, which the CLI then decodes and saves as a binary file. [src/commands/speech/synthesize.ts:70-70](), [src/output/audio.ts:1-15]()

**Sources**: [src/types/api.ts:1-309](), [src/commands/text/chat.ts:25-90](), [src/commands/video/generate.ts:15-31](), [src/commands/music/generate.ts:16-47]()