<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 1 Overview · fetched 2026-12-14 -->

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

