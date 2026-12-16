# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/.vitepress/theme/EvolutionBanner.vue](docs/.vitepress/theme/EvolutionBanner.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/guides/getting-started.md](docs/en/guides/getting-started.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/release-notes/changelog.md](docs/en/release-notes/changelog.md)
- [docs/zh/guides/getting-started.md](docs/zh/guides/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/release-notes/changelog.md](docs/zh/release-notes/changelog.md)

</details>



Kimi Code CLI is an AI agent for software development that runs in your terminal [README.md:57](). It accepts natural-language instructions, plans multi-step actions, and executes them autonomously by reading and writing files, running shell commands, searching the web, and delegating to sub-agents [README.md:57](). This page introduces the system's architecture, key components, and how they interact.

For installation and usage instructions, see [Getting Started](#2). For detailed subsystem documentation, follow the links throughout this page and its child pages:
- [Package Structure](#1.1) — Document the monorepo structure, including `kimi-cli` main package, `kosong` LLM abstraction, `pykaos` utilities, `kimi-sdk`, and web UI components [pyproject.toml:66-72]().
- [Interaction Modes Overview](#1.2) — Provide high-level comparison of the five UI modes (`Shell`, `Web`, `Print`, `ACP`, `Wire`) and when to use each [README.md:13-17]().

---

## What Is Kimi Code CLI?

**Kimi Code CLI** (`kimi-cli` on PyPI) is a terminal-resident AI coding agent that combines conversational AI with code editing, shell execution, web search, and multi-agent coordination [README.md:57](). It operates as a step-based agent that:

- **Reads and writes code** — Edits files via `kimi_cli.tools.file` with structured diffs and line-based reading, supporting project-specific conventions.
- **Executes shell commands** — Runs terminal commands via `kimi_cli.tools.shell:Shell` with approval gating and output capture. On Windows, it uses Git Bash for POSIX compatibility [CHANGELOG.md:59]().
- **Searches and fetches the web** — Integrates web search and scraping via `trafilatura` [pyproject.toml:21]().
- **Delegates to subagents** — Creates specialized agents on-demand or uses pre-configured hierarchies via `LaborMarket` in `src/kimi_cli/soul/agent.py` [CHANGELOG.md:64]().
- **Supports multiple UIs** — Interactive shell (`src/kimi_cli/ui/shell/`), web browser (`src/kimi_cli/web/`), IDE integration via ACP (`src/kimi_cli/acp/`), and scriptable print mode (`src/kimi_cli/ui/print.py`) [README.md:13-17]().
- **Integrates external tools** — Connects to Model Context Protocol (MCP) servers via `fastmcp` for extensibility [pyproject.toml:26]().

The system is distributed as:
- **Python package** — `kimi-cli` on PyPI (requires Python ≥3.12) [pyproject.toml:1-7]().
- **Standalone binaries** — Cross-platform executables built via PyInstaller [pyproject.toml:49]().

The package registers CLI entry points in `pyproject.toml` [pyproject.toml:79-81]():

| Command | Entry Point | Description |
|---------|------------|-------------|
| `kimi` | `kimi_cli.__main__:main` [pyproject.toml:80]() | Primary command-line interface |
| `kimi-cli` | `kimi_cli.__main__:main` [pyproject.toml:81]() | Alias (same implementation) |
| `kimi-code` | `kimi_code:main` [packages/kimi-code/pyproject.toml:16]() | Script provided by legacy `kimi-code` package [packages/kimi-code/pyproject.toml:4]() |

Sources: [pyproject.toml:1-81](), [packages/kimi-code/pyproject.toml:1-17](), [CHANGELOG.md:59-74]()

---

## Layered Architecture

Kimi Code CLI is organized into functional layers, with clear separation of concerns and dependency injection managed by `Runtime` in `src/kimi_cli/soul/agent.py`.

**Overall system architecture by layer**

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["ShellMode <src/kimi_cli/ui/shell/>"]
        WEB["WebUIBackend <src/kimi_cli/web/>"]
        ACP["ACPServer <src/kimi_cli/acp/>"]
        PRINT["PrintMode <src/kimi_cli/ui/print.py>"]
    end
    
    subgraph "Application Layer"
        SOUL["KimiSoul <src/kimi_cli/soul/kimisoul.py>"]
        SESSION["Session <src/kimi_cli/session.py>"]
    end
    
    subgraph "Wire Protocol Layer"
        WIRE["WireServer <src/kimi_cli/wire/>"]
    end
    
    subgraph "Agent Runtime"
        RUNTIME["Runtime <src/kimi_cli/soul/agent.py>"]
        TOOLSET["KimiToolset <src/kimi_cli/soul/toolset.py>"]
        LABORMARKET["LaborMarket <src/kimi_cli/soul/agent.py>"]
    end
    
    subgraph "LLM Abstraction"
        KOSONG["kosong package <packages/kosong/>"]
        PROVIDERS["ChatProvider Protocol <packages/kosong/src/kosong/>"]
    end
    
    subgraph "Tool Ecosystem"
        BUILTIN["Built-in Tools <src/kimi_cli/tools/>"]
        MCP_TOOLS["MCP Tools <fastmcp>"]
    end
    
    CLI --> WIRE
    WEB --> WIRE
    ACP --> WIRE
    PRINT --> WIRE
    
    WIRE --> SOUL
    SOUL --> RUNTIME
    RUNTIME --> TOOLSET
    RUNTIME --> LABORMARKET
    RUNTIME --> KOSONG
    
    KOSONG --> PROVIDERS
    
    TOOLSET --> BUILTIN
    TOOLSET --> MCP_TOOLS
```
Sources: [pyproject.toml:1-75](), [packages/kosong/pyproject.toml:1-17](), [CHANGELOG.md:59-74]()

**Layer responsibilities:**

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **User Interface** | `Shell`, `Print`, `ACP`, `Web UI` | Accept user input, render agent output, handle slash commands, and provide visualization dashboards [README.md:13-17](). |
| **Application** | `KimiSoul`, `Session` | Execute agent turns and manage session state/persistence [src/kimi_cli/soul/kimisoul.py](), [src/kimi_cli/session.py](). |
| **Wire Protocol** | `WireServer`, `WireClient` | Event-driven communication between UI and agent (events like `StepRetry`, `TurnEnd`) [CHANGELOG.md:59](). |
| **Agent Runtime** | `Runtime`, `KimiToolset`, `LaborMarket` | Dependency injection container, tool registry, and subagent management [src/kimi_cli/soul/agent.py](). |
| **LLM Abstraction** | `kosong` package, `ChatProvider` protocol | Unified interface for OpenAI, Anthropic, Google GenAI, and Kimi providers [packages/kosong/pyproject.toml:1-17](). |
| **Tool Ecosystem** | File tools, Shell tool, web tools, MCP tools | File operations (`src/kimi_cli/tools/file.py`), command execution (`src/kimi_cli/tools/shell.py`), and external MCP servers [pyproject.toml:26](). |

Sources: [pyproject.toml:1-75](), [packages/kosong/pyproject.toml:1-17](), [CHANGELOG.md:59-74]()

---

## Package Structure

The repository is structured as a monorepo managed via `uv` workspace members defined in `pyproject.toml` [pyproject.toml:66-72]():

- **kimi-cli** (`src/kimi_cli/`): Main package containing agent logic, UI implementations, toolsets, and session management.
- **kosong** (`packages/kosong/`): Core LLM provider abstraction layer.
- **pykaos** (`packages/kaos/`): Cross-platform utility and path abstraction library.
- **kimi-sdk** (`sdks/kimi-sdk/`): Lightweight Python SDK for programmatic agent integration.
- **kimi-code** (`packages/kimi-code/`): Legacy stub package for PyPI distribution [packages/kimi-code/pyproject.toml:4]().

For detailed monorepo organization, see child page [Package Structure](#1.1).

Sources: [pyproject.toml:66-72](), [packages/kimi-code/pyproject.toml:1-17]()

---

## Interaction Modes Overview

Kimi Code CLI supports five distinct UI interaction modes tailored to different execution environments [README.md:13-17](). For comprehensive comparison and usage guidelines, see child page [Interaction Modes Overview](#1.2).

| Mode | Entry Point / Command | Description |
|------|----------------------|-------------|
| **Shell** | `kimi` | Interactive REPL with rich prompts, markdown rendering, and mode toggling [README.md:22-30](). |
| **Print** | `kimi --print` | Non-interactive execution for scripts and CI pipelines with AFK semantics [CHANGELOG.md:65](). |
| **Web** | `kimi web` | Browser-based GUI with session management and WebSocket streaming [CHANGELOG.md:68-70](). |
| **ACP** | `kimi acp` | Agent Client Protocol server for IDE integration (Zed, JetBrains) [README.md:37-63](). |
| **Wire** | `kimi --wire` | Low-level stdio JSON IPC protocol for external tool integration. |

Sources: [README.md:13-17](), [CHANGELOG.md:62-70]()

---

## Execution Flow

When executing `kimi`, the application initializes a `Runtime` context and enters a turn-based execution loop managed by `KimiSoul`. Each user prompt triggers an agent turn consisting of LLM generation steps and tool execution.

**Agent turn execution sequence**

```mermaid
sequenceDiagram
    participant User
    participant UI as "ShellMode / WebUIBackend"
    participant KimiSoul as "KimiSoul <src/kimi_cli/soul/kimisoul.py>"
    participant LLM as "ChatProvider <packages/kosong/>"
    participant KimiToolset as "KimiToolset <src/kimi_cli/soul/toolset.py>"
    participant Tool as "ReadFile / Shell"

    User->>UI: "User input (text + media)"
    UI->>KimiSoul: "_turn(user_message)"
    
    loop Agent step loop
        KimiSoul->>LLM: "generate(messages, tools)"
        LLM-->>KimiSoul: "AssistantMessage with tool_calls"
        
        alt Tool calls present
            loop For each tool call
                KimiSoul->>KimiToolset: "execute(tool_call)"
                KimiToolset->>Tool: "call(args)"
                Tool-->>KimiToolset: "ToolReturnValue"
                KimiSoul->>UI: "ToolResult events"
            end
        else No tool calls
            KimiSoul->>UI: "ContentPart events"
            KimiSoul->>UI: "TurnEnd event"
        end
    end
```
Sources: [packages/kosong/CHANGELOG.md:1-33](), [CHANGELOG.md:16-74]()

---

## Where to Go Next

- For installation, configuration, and first steps, see [Getting Started](#2).
- For monorepo details, see [Package Structure](#1.1).
- For interaction mode comparisons, see [Interaction Modes Overview](#1.2).
- For internal component design, see [Core Architecture](#3).

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [docs/en/release-notes/breaking-changes.md](docs/en/release-notes/breaking-changes.md)
- [docs/zh/release-notes/breaking-changes.md](docs/zh/release-notes/breaking-changes.md)
- [packages/kaos/CHANGELOG.md](packages/kaos/CHANGELOG.md)
- [packages/kaos/pyproject.toml](packages/kaos/pyproject.toml)
- [packages/kimi-code/pyproject.toml](packages/kimi-code/pyproject.toml)
- [packages/kosong/CHANGELOG.md](packages/kosong/CHANGELOG.md)
- [packages/kosong/pyproject.toml](packages/kosong/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [sdks/kimi-sdk/CHANGELOG.md](sdks/kimi-sdk/CHANGELOG.md)
- [sdks/kimi-sdk/README.md](sdks/kimi-sdk/README.md)
- [sdks/kimi-sdk/pyproject.toml](sdks/kimi-sdk/pyproject.toml)
- [sdks/kimi-sdk/src/kimi_sdk/__init__.py](sdks/kimi-sdk/src/kimi_sdk/__init__.py)
- [uv.lock](uv.lock)

</details>



This page describes the physical layout of the `kimi-cli` repository and what each component contributes. It covers the monorepo workspace structure, the role of each Python package, and the web frontend. For runtime architecture of the main application, see [Core Architecture](). For the detailed `kosong` framework internals, see [LLM Integration and Provider System](). For `pykaos` internals, see [PyKaos System Abstraction]().

---

## Repository Overview

The repository is managed as a `uv` workspace [pyproject.toml:66-72](). The root `pyproject.toml` defines the workspace members, and each subdirectory has its own `pyproject.toml` [pyproject.toml:1-65](). Two React-based frontends (`web/` for the main UI and `vis/` for the visualization dashboard) are compiled and synced into the `kimi-cli` package at build time.

**Workspace members**:

| Directory | PyPI Package Name | Python Module | Role |
|---|---|---|---|
| `(root)` | `kimi-cli` | `kimi_cli` | Core application — CLI, agent loop, tools, web API |
| `packages/kimi-code/` | `kimi-code` | `(none)` | Thin distribution wrapper that depends on `kimi-cli` [packages/kimi-code/pyproject.toml:1-17]() |
| `packages/kosong/` | `kosong` | `kosong` | LLM provider abstraction framework [packages/kosong/pyproject.toml:1-43]() |
| `packages/kaos/` | `pykaos` | `kaos` | Cross-platform async filesystem abstraction [packages/kaos/pyproject.toml:1-28]() |
| `sdks/kimi-sdk/` | `kimi-sdk` | `kimi_sdk` | External consumer SDK [sdks/kimi-sdk/pyproject.toml:1-26]() |
| `web/` | `(not a Python package)` | `(React/TypeScript)` | Browser UI frontend source |
| `vis/` | `(not a Python package)` | `(React/TypeScript)` | Visualization dashboard frontend |

Sources: [pyproject.toml:66-72](), [uv.lock:9-16](), [packages/kosong/pyproject.toml:1-43](), [packages/kimi-code/pyproject.toml:1-17](), [sdks/kimi-sdk/pyproject.toml:1-26]()

---

## Directory Layout and Code Entity Mapping

This diagram bridges natural language module descriptions to concrete code entities within the `kimi_cli` package layout.

Diagram: Code Entity Layout and Directory Structure
```mermaid
graph TD
  root["root/"] --> src["src/kimi_cli/"]
  root --> pkgs["packages/"]
  root --> sdks["sdks/"]
  root --> web["web/"]
  root --> vis["vis/"]

  src --> cli_py["cli/"]
  src --> app_dir["app/"]
  src --> soul_dir["soul/"]
  src --> tools_dir["tools/"]
  src --> ui_dir["ui/"]
  src --> wire_dir["wire/"]
  src --> web_api["web/"]
  src --> vis_api["vis/"]

  app_dir --> AppClass["KimiCLI (app/app.py)"]
  soul_dir --> SoulClass["KimiSoul (soul/kimisoul.py)"]
  soul_dir --> ToolsetClass["KimiToolset (soul/toolset.py)"]
  tools_dir --> FileTools["ReadFile / WriteFile (tools/file/)"]
  tools_dir --> ShellTools["Shell (tools/shell/)"]
  tools_dir --> AgentTool["Agent (tools/agent/)"]
  ui_dir --> ShellRun["Shell.run() (ui/shell/)"]
  ui_dir --> PrintRun["Print.run() (ui/print/)"]
  ui_dir --> ACPRun["ACP.run() (ui/acp/)"]
  wire_dir --> WireSerde["WireMessage (wire/serde.py)"]

  pkgs --> KosongPkg["kosong/ (ChatProvider)"]
  pkgs --> KaosPkg["kaos/ (KaosPath)"]
  pkgs --> KimiCodePkg["kimi-code/"]

  sdks --> KimiSdk["kimi-sdk/"]
  web --> WebReact["React Frontend (web/src)"]
  vis --> VisReact["Vis Frontend (vis/src)"]
```
Sources: [pyproject.toml:66-72](), [uv.lock:9-16]()

---

## Python Packages

### `kimi-cli` (root)

The main package. All application logic lives here.

- **Python module**: `kimi_cli` [pyproject.toml:62-64]()
- **Source root**: `src/kimi_cli/`
- **Entry points**: `kimi`, `kimi-cli` (mapped to `kimi_cli.__main__:main`) [pyproject.toml:79-81]()

Key subdirectories within `src/kimi_cli/`:

| Subdirectory | Key Classes/Functions | Contents |
|---|---|---|
| `app/` | `KimiCLI` | Application class, lifecycle management, `create()` factory |
| `soul/` | `KimiSoul`, `KimiToolset` | Agent execution loop, tool management |
| `tools/` | `ReadFile`, `WriteFile`, `Shell`, `Agent` | Built-in tool implementations (file, shell, web, subagent, MCP) |
| `ui/` | `Shell.run()`, `Print.run()`, `ACP.run()` | User interface modes (shell, print, ACP, wire) |
| `wire/` | `WireMessage`, `WireServer` | Wire IPC protocol types, event stream |
| `web/` | `create_app()`, `SessionStream` | FastAPI application, WebSocket sessions, static assets |
| `vis/` | `create_app()` | Visualization dashboard FastAPI app, static assets |

Notable runtime dependencies:

| Dependency | Version | Purpose |
|---|---|---|
| `kosong[contrib]` | `0.56.0` | LLM provider abstraction (`ChatProvider`, `SimpleToolset`) [pyproject.toml:13-13]() |
| `pykaos` | `0.9.0` | Cross-platform async filesystem (`KaosPath`) [pyproject.toml:29-29]() |
| `agent-client-protocol`| `0.8.0` | ACP server implementation for IDE integration [pyproject.toml:9-9]() |
| `fastapi` | `>=0.115.0` | Web/vis server framework [pyproject.toml:34-34]() |
| `prompt-toolkit` | `3.0.52` | Interactive shell REPL [pyproject.toml:16-16]() |
| `pydantic` | `2.12.5` | Data validation for config, messages, tool parameters [pyproject.toml:27-27]() |
| `jinja2` | `3.1.6` | Agent system prompt templating [pyproject.toml:32-32]() |

Sources: [pyproject.toml:1-40](), [pyproject.toml:79-81]()

---

### `kimi-code` (`packages/kimi-code/`)

A thin re-packaging of `kimi-cli`. Its `pyproject.toml` adds the `kimi-code` entry point alias [packages/kimi-code/pyproject.toml:15-16](). This allows users who install `kimi-code` from PyPI to use either `kimi` or `kimi-code` as the command name. It acts as a metadata package referencing the core CLI.

Sources: [packages/kimi-code/pyproject.toml:1-17]()

---

### `kosong` (`packages/kosong/`)

A standalone LLM abstraction library used by `kimi-cli` as a workspace dependency. It defines the `ChatProvider` protocol, message content types, and tool calling interfaces.

**Version**: `0.56.0` [packages/kosong/pyproject.toml:3-3]()

Key updates in recent versions:
- **Thinking Configuration**: Stop automatically sending legacy `reasoning_effort` when configuring thinking; requests now use `thinking.type` exclusively [packages/kosong/CHANGELOG.md:10-11]().
- **Preserved Thinking**: Added `keep` to `ThinkingConfig` for Moonshot `thinking.keep` passthrough [packages/kosong/CHANGELOG.md:22-23]().
- **OAuth Resilience**: Fixes stale API keys after OAuth token refresh by reading from the live client during retries [packages/kosong/CHANGELOG.md:19-19]().
- **Adaptive Thinking**: Added support for Claude Opus 4.7, using regex version extrapolation for future Claude versions [packages/kosong/CHANGELOG.md:33-33]().
- **Thinking Effort**: Extended `ThinkingEffort` with `xhigh` and `max` tiers [packages/kosong/CHANGELOG.md:35-35]().
- **Think-only Detection**: Detects responses containing only reasoning content as incomplete, triggering retries [packages/kosong/CHANGELOG.md:39-39]().
- **MCP Normalization**: Normalizes MCP tool schemas (inferring `type` for `enum`/`const`) for Moonshot API compatibility [packages/kosong/CHANGELOG.md:25-25]().

Supported chat providers:
- `Kimi` (Moonshot AI)
- `OpenAI`
- `Anthropic` (Claude models)
- `GoogleGenAI` (Gemini models)

Sources: [packages/kosong/pyproject.toml:1-17](), [packages/kosong/CHANGELOG.md:5-35]()

---

### `pykaos` (`packages/kaos/`)

A cross-platform async filesystem library. Used throughout the tool system for non-blocking file I/O. Exposes `KaosPath`, which provides an interface similar to `pathlib.Path` but with async operations.

**Version**: `0.9.0` [packages/kaos/pyproject.toml:1-3]()

Recent updates [packages/kaos/CHANGELOG.md:5-17]():
- **Hidden Files**: Added verification that glob matches dotfiles and hidden directories [packages/kaos/CHANGELOG.md:7-7]().
- **Newline Handling**: Fixed `writetext` to disable universal newline translation on Windows, preventing unintended LF to CRLF conversion [packages/kaos/CHANGELOG.md:11-11]().
- **Environment Support**: Added `env` parameter to `exec()` for subprocess environment variables [packages/kaos/CHANGELOG.md:15-15]().

Sources: [packages/kaos/pyproject.toml:1-3](), [packages/kaos/CHANGELOG.md:5-17]()

---

### `kimi-sdk` (`sdks/kimi-sdk/`)

A lightweight Python SDK targeting external consumers who want to integrate Kimi capabilities into their own applications programmatically. It wraps `kosong` and provides a simplified interface for generation and file management.

Sources: [sdks/kimi-sdk/pyproject.toml:1-8]()

---

## Web and Vis Frontends

Two React/TypeScript frontends are built with Vite and embedded into the `kimi-cli` package:

### Web UI (`web/`)
The main browser-based chat interface.
- **Output location**: `src/kimi_cli/web/static/assets/`
- **Entry point**: `kimi web` command

### Vis UI (`vis/`)
Visualization dashboard for inspecting session traces and Wire protocol events.
- **Output location**: `src/kimi_cli/vis/static/`
- **Entry point**: `kimi vis` command

Sources: [pyproject.toml:34-40]()

---

## Package Dependency and Execution Architecture

This diagram details the dependencies between workspace packages and external libraries, mapping specific runtime boundaries.

Diagram: Package Dependency Flow
```mermaid
graph TD
  KimiCodePkg["packages/kimi-code"] -->|"depends on"| KimiCliPkg["kimi-cli (root)"]
  KimiCliPkg -->|"uses ChatProvider"| KosongPkg["packages/kosong"]
  KimiCliPkg -->|"uses KaosPath"| KaosPkg["packages/kaos"]
  KimiCliPkg -->|"fastapi, prompt-toolkit"| ThirdParty["PyPI Dependencies"]
  
  KimiSdkPkg["sdks/kimi-sdk"] -->|"wraps"| KosongPkg

  KosongPkg -->|"anthropic, openai, google-genai, mcp"| ThirdParty
```
Sources: [pyproject.toml:66-78](), [packages/kimi-code/pyproject.toml:1-17](), [sdks/kimi-sdk/pyproject.toml:1-8]()

---

# Page: Interaction Modes Overview

# Interaction Modes Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/agents.md](docs/en/customization/agents.md)
- [docs/en/guides/interaction.md](docs/en/guides/interaction.md)
- [docs/en/reference/keyboard.md](docs/en/reference/keyboard.md)
- [docs/zh/customization/agents.md](docs/zh/customization/agents.md)
- [docs/zh/guides/interaction.md](docs/zh/guides/interaction.md)
- [docs/zh/reference/keyboard.md](docs/zh/reference/keyboard.md)
- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

Kimi Code CLI provides five distinct interaction modes, each optimized for a different operational paradigm: an interactive terminal shell (REPL), a browser-based Web UI, an IDE integration server via ACP, a programmatic Wire IPC interface, and a scriptable print mode for automation. All five modes share the same agent execution core defined in `KimiSoul` and communicate through a unified `Wire` message bus via `run_soul()` [src/kimi_cli/soul/__init__.py:179-188](). This page provides a high-level comparison of these five UI modes, their architectural entry points, and guidance on when to use each.

Sources: [src/kimi_cli/soul/__init__.py:179-188]()

---

## Mode Summary

| Mode | CLI Invocation | Primary Use Case | Key Implementation Class / Function |
|---|---|---|---|
| **Shell** | `kimi` (default) | Terminal REPL with keyboard shortcuts and local shell execution [docs/en/guides/interaction.md:5-12]() | `CustomPromptSession` [src/kimi_cli/ui/shell/prompt.py:37]() |
| **Web** | `kimi web` | Browser GUI with multi-session management and rich media uploads [docs/en/guides/getting-started.md:16]() | FastAPI application & session worker [src/kimi_cli/web/__init__.py]() |
| **ACP** | `kimi acp` | IDE agent integration panels (Zed, JetBrains) | `ACP` [src/kimi_cli/ui/acp/__init__.py:90-99]() & `ACPServerSingleSession` [src/kimi_cli/ui/acp/__init__.py:17-89]() |
| **Wire** | `kimi --wire` | JSON-RPC / line-delimited IPC for custom external UIs | `run_wire_stdio` [src/kimi_cli/app.py:134]() |
| **Print** | `kimi --print -p "..."` | Scripting, automation pipelines, and CI/CD batch processing | `Print` [src/kimi_cli/ui/print/__init__.py:36-46]() |

Sources: [docs/en/guides/interaction.md:5-12](), [docs/en/guides/getting-started.md:16](), [src/kimi_cli/ui/shell/prompt.py:37](), [src/kimi_cli/ui/acp/__init__.py:17-99](), [src/kimi_cli/app.py:134](), [src/kimi_cli/ui/print/__init__.py:36-46]()

---

## Mode Selection and Entry Points

The application lifecycle begins at the main entry point defined in `kimi_cli.cli:cli`. Depending on CLI subcommands and flags, execution is routed to the appropriate runner through `KimiCLI.create()`.

Title: Mode Selection Routing and Execution Flow

```mermaid
flowchart TD
    User[""User / IDE / Script""]
    CLI[""kimi_cli.cli:cli""]
    
    User --> CLI
    CLI --> Entry{""Subcommand / Flag?""}
    
    Entry -->|""web""| WebCmd[""kimi web""]
    Entry -->|""acp""| ACPCmd[""kimi acp""]
    Entry -->|""default""| MainCmd[""kimi (main callback)""]
    
    MainCmd --> Flags{""Flags?""}
    Flags -->|""--wire""| WireFlag[""wire_mode=True""]
    Flags -->|""--print""| PrintFlag[""print_mode=True""]
    Flags -->|""none""| DefaultFlag[""Shell Mode""]
    
    DefaultFlag --> ShellRunner[""run_shell()""]
    WireFlag --> WireRunner[""run_wire_stdio()""]
    PrintFlag --> PrintRunner[""run_print()""]
    
    WebCmd --> Web[""Web UI Server\nkimi_cli.web""]
    ACPCmd --> ACP[""ACP Server\nkimi_cli.ui.acp:ACP""]
    
    ShellRunner & WireRunner & PrintRunner --> KimiCLI_Create[""KimiCLI.create()""]
    KimiCLI_Create --> SoulRun[""run_soul()""]
    SoulRun --> KimiSoul[""KimiSoul.run()""]
```

Sources: [src/kimi_cli/cli/__init__.py:77-250](), [src/kimi_cli/app.py:121-145](), [src/kimi_cli/soul/__init__.py:179-188]()

---

## Interactive Shell

**Invocation:** `kimi` (no special flags)

The default interactive shell runs a `CustomPromptSession` [src/kimi_cli/ui/shell/prompt.py:37]() supporting two primary sub-modes toggled via `Ctrl-X` [docs/en/guides/interaction.md:5-12]():
- **Agent mode** (default): Input is sent to the AI agent for processing [docs/en/guides/interaction.md:9]().
- **Shell mode**: Direct local shell command execution without entering the agent loop [docs/en/guides/interaction.md:10]().

**Key Technical Features:**
- **Steer Input**: Users can press `Ctrl+S` during execution to inject messages immediately into the running turn context [docs/en/guides/interaction.md:89]().
- **Plan Mode**: A read-only mode toggled via `Shift-Tab` or `/plan`, restricting tools to read-only operations (`Glob`, `Grep`, `ReadFile`) [docs/en/guides/interaction.md:30-40]().
- **Side Questions**: The `/btw` command executes queries in an isolated context without altering the main conversation history [docs/en/guides/interaction.md:97-105]().
- **Background Tasks**: Tasks launched via `Shell(run_in_background=true)` trigger automatic agent resumption upon completion via background watchers [src/kimi_cli/ui/shell/__init__.py:83-101]().
- **History Replay**: Restores recent interaction turns from `wire.jsonl` using `replay_recent_history` [src/kimi_cli/ui/shell/replay.py:45-53]().

Sources: [docs/en/guides/interaction.md:5-105](), [src/kimi_cli/ui/shell/prompt.py:37](), [src/kimi_cli/ui/shell/__init__.py:83-101](), [src/kimi_cli/ui/shell/replay.py:45-53]()

---

## Web UI

**Invocation:** `kimi web`

Launches a FastAPI-backed browser interface enabling multi-session management, configuration tuning, and rich media handling [docs/en/guides/getting-started.md:16]().

**Technical Highlights:**
- **Media Support**: Processes `image_in` and `video_in` capabilities via file uploads and clipboard paste [docs/en/guides/interaction.md:131-142]().
- **Session Worker Model**: Operates dedicated background worker processes for session execution communicating over WebSockets.

Sources: [docs/en/guides/getting-started.md:16](), [docs/en/guides/interaction.md:131-142]()

---

## ACP Server

**Invocation:** `kimi acp`

Implements the Agent Client Protocol standard. The `ACP` class [src/kimi_cli/ui/acp/__init__.py:90-99]() runs an `ACPServerSingleSession` [src/kimi_cli/ui/acp/__init__.py:17-89]() over stdio [src/kimi_cli/ui/acp/__init__.py:98-99]().

**Implementation Details:**
- **Official Library**: Relies on the external `acp` Python library for protocol handling [src/kimi_cli/ui/acp/__init__.py:5]().
- **Deprecation**: The legacy `--acp` flag is deprecated in favor of the clean `kimi acp` subcommand [src/kimi_cli/ui/acp/__init__.py:11-15]().

Sources: [src/kimi_cli/ui/acp/__init__.py:5-99]()

---

## Wire IPC

**Invocation:** `kimi --wire`

Exposes the internal `Wire` message bus over stdio using line-delimited JSON-RPC messages [src/kimi_cli/cli/__init__.py:244-250]().

**Protocol Features:**
- **Wire Message Bus**: The `Wire` class [src/kimi_cli/wire/__init__.py:18-34]() manages Single-Producer Multi-Consumer (SPMC) queues between the agent soul and UI components.
- **Event Stream**: Broadcasts `WireMessage` event types including `ApprovalRequest`, `StatusUpdate`, and `ToolCall` [src/kimi_cli/wire/types.py]().

Sources: [src/kimi_cli/cli/__init__.py:244-250](), [src/kimi_cli/wire/__init__.py:18-34]()

---

## Print Mode

**Invocation:** `kimi --print -p "prompt"`

A non-interactive execution mode implemented by the `Print` class [src/kimi_cli/ui/print/__init__.py:36-46]() designed for batch scripting, automation pipelines, and CI/CD environments.

**Key Technical Details:**
- **Input Formats**: Supports `text` (one-shot command string or reading from stdin) and `stream-json` for multi-turn programmatic piping [src/kimi_cli/ui/print/__init__.py:58]().
- **AFK Integration**: Implicitly enables runtime AFK behavior to handle approval decisions non-interactively [CHANGELOG.md:72]().
- **Background Polling**: Polls active background tasks upon completion before process exit unless `keep_alive_on_exit` is configured [src/kimi_cli/ui/print/__init__.py:118-126]().

Sources: [src/kimi_cli/ui/print/__init__.py:36-126](), [CHANGELOG.md:72]()

---

## Architecture: Modes to Code Entities

The diagram below maps the natural language user interface modes to their underlying Python code entities and the `Wire` communication message bus.

Title: Code Entity Mapping from UI Modes to Agent Core

```mermaid
flowchart TB
    subgraph UI_Layer[""User Interface Layer""]
        Shell[""kimi_cli.ui.shell.Shell\n(run_shell)""]
        Web[""kimi_cli.web\n(FastAPI / WebSocket)""]
        ACP[""kimi_cli.ui.acp.ACP\n(acp.run_agent)""]
        Print[""kimi_cli.ui.print.Print\n(run_print)""]
        Wire[""kimi_cli.app.run_wire_stdio\n(WireServer)""]
    end
    
    subgraph Protocol[""Wire Protocol Bus""]
        WireBus[""kimi_cli.wire.Wire\n(WireUISide)""]
        WireMsg[""kimi_cli.wire.types.WireMessage""]
    end
    
    subgraph Core[""Agent Core""]
        Soul[""kimi_cli.soul.kimisoul.KimiSoul\n(_agent_loop)""]
        Runtime[""kimi_cli.soul.agent.Runtime\n(Dependency Injection)""]
        Context[""kimi_cli.session.Session\n(context.jsonl)""]
    end

    Shell & Web & ACP & Print & Wire <--> WireBus
    WireBus <--> Soul
    Soul --> Runtime
    Soul --> Context
    WireBus -.-> WireMsg
```

**Key Code Entities:**
- `KimiSoul`: Primary execution loop managing agent turns and tool execution [src/kimi_cli/soul/kimisoul.py:30]().
- `KimiCLI`: Application container initializing `Runtime` and `Session` [src/kimi_cli/app.py:119]().
- `run_soul`: Bridge function connecting any `Soul` implementation to UI loops via `Wire` [src/kimi_cli/soul/__init__.py:179-188]().
- `StatusSnapshot`: Immutable state container holding YOLO, AFK, and Plan Mode flags [src/kimi_cli/soul/__init__.py:85-101]().
- `replay_recent_history`: State restoration utility from `wire.jsonl` [src/kimi_cli/ui/shell/replay.py:45-53]().

Sources: [src/kimi_cli/soul/kimisoul.py:30](), [src/kimi_cli/app.py:119](), [src/kimi_cli/soul/__init__.py:85-188](), [src/kimi_cli/ui/shell/replay.py:45-53]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/theme/EvolutionBanner.vue](docs/.vitepress/theme/EvolutionBanner.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/guides/getting-started.md](docs/en/guides/getting-started.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/guides/getting-started.md](docs/zh/guides/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This page serves as a high-level guide for new users to install Kimi Code CLI, configure authentication, and understand basic usage patterns and execution modes. For deep technical details, refer to the respective child pages linked throughout this document.

> [!IMPORTANT]
> **Kimi Code CLI is archived and has evolved into [Kimi Code](https://github.com/MoonshotAI/kimi-code)**. New users should install Kimi Code directly, which handles configuration and session migration automatically [README.md:6-10](), [docs/en/guides/getting-started.md:3-5]().

---

## Installation and Setup

Kimi Code CLI supports installation via multiple channels, including installation scripts, `uv`, standalone binaries, and source checkouts [README.md:16-28](), [docs/en/guides/getting-started.md:33-41](). Initial setup involves configuring the application directory structure under `~/.kimi/` and executing the authentication flow.

For detailed instructions on installation methods across platforms, virtual environment requirements, and initial configuration steps, see [Installation and Setup](#2.1).

### Execution Entry Points and Code Mapping

```mermaid
graph TD
    NL_Shell[""Start Interactive Shell (kimi)""] --> Code_Main[""CLIEntry.main()""]
    NL_Web[""Launch Browser UI (kimi web)""] --> Code_Web[""CLIEntry.web()""]
    NL_ACP[""Run ACP Server (kimi acp)""] --> Code_ACP[""CLIEntry.acp()""]
    Code_Main --> Runtime[""KimiCLI.create()""]
    Code_Web --> Runtime
    Code_ACP --> Runtime
```
Sources: [README.md:86-98](), [docs/en/guides/getting-started.md:33-41]()

---

## Interactive Shell Basics

Shell mode provides an interactive REPL where users can converse with the AI agent using natural language or toggle directly into shell command mode [README.md:65-72](). File context can be attached dynamically using `@` path mentions.

For comprehensive details on prompt modes, file attachments, and switching between agent and shell modes, see [Interactive Shell Basics](#2.2).

Sources: [README.md:63-72](), [docs/en/guides/getting-started.md:17-21]()

---

## Command-Line Options Reference

The `kimi` CLI exposes various subcommands and flags for controlling operational modes, such as `kimi web` for browser UI, `kimi vis` for visualization, `kimi acp` for IDE integration, and `kimi mcp` for Model Context Protocol management [README.md:86-155](), [docs/en/guides/getting-started.md:17-21]().

For a complete reference of all flags, arguments, and execution modifiers across different subcommands, see [Command-Line Options Reference](#2.3).

### Data Directory Structure Mapping

```mermaid
graph TB
    NL_Dir[""User Configuration Directory (~/.kimi/)""] --> Code_Config[""config.toml: load_config()""]
    NL_Dir --> Code_MCP[""mcp.json: load_mcp_config()""]
    NL_Dir --> Code_Creds[""credentials/: OAuthTokenStorage""]
    NL_Dir --> Code_Sessions[""sessions/: SessionManager""]
```
Sources: [README.md:30](), [docs/en/guides/getting-started.md:43]()

---

## Slash Commands Reference

Session control and auxiliary functions are managed via slash commands entered directly into the prompt [docs/en/guides/getting-started.md:62-80](). These are categorized into shell-level utilities and soul-level agent behaviors, including commands like `/login`, `/init`, `/yolo`, and `/btw`.

For a comprehensive reference of all available slash commands and their behavior, see [Slash Commands Reference](#2.4).

Sources: [docs/en/guides/getting-started.md:62-80]()

---

## Keyboard Shortcuts

Shell mode supports various keyboard shortcuts for operational efficiency, such as toggling agent and shell modes (`Ctrl-X`), accessing plan mode (`Shift-Tab`), or managing history and context panels [README.md:67]().

For a complete list of keyboard shortcuts available in interactive shell mode, see [Keyboard Shortcuts](#2.5).

Sources: [README.md:67]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/theme/EvolutionBanner.vue](docs/.vitepress/theme/EvolutionBanner.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/guides/getting-started.md](docs/en/guides/getting-started.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/guides/getting-started.md](docs/zh/guides/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [src/kimi_cli/cli/toad.py](src/kimi_cli/cli/toad.py)

</details>



This page covers the installation process for Kimi Code CLI, initial authentication setup, platform configuration, and essential integrations. Kimi Code CLI is an AI agent that runs in the terminal, helping with software development tasks by reading/editing code and executing shell commands [README.md:14-14]().

> [!CAUTION]
> **This project has been archived and is no longer maintained.** Python-based Kimi CLI has been replaced by **[Kimi Code CLI](https://github.com/MoonshotAI/kimi-code)** [README.md:5-9](). New installations should use Kimi Code CLI, though legacy installation methods are documented below for historical reference.

---

## Installation Methods

Kimi Code CLI can be installed through automated shell/PowerShell scripts, the `uv` package manager, or from source for development.

### Automated Installation Script

The recommended installation method uses platform-specific scripts that handle both `uv` (a fast Python package manager) and Kimi Code CLI setup [docs/en/guides/getting-started.md:31-32]().

**Linux / macOS:**
```bash
curl -fsSL https://code.kimi.com/kimi-code/install.sh | bash
```

**Windows (PowerShell):**
```powershell
irm https://code.kimi.com/kimi-code/install.ps1 | iex
```

These scripts perform the following operations:
1. Check for an existing `uv` executable [scripts/install.ps1:14-14]().
2. Install `uv` if not present [scripts/install.ps1:3-12]().
3. Install Kimi Code CLI using `uv tool install --python 3.13 kimi-cli` [scripts/install.ps1:26-26]().

### Direct Installation via uv

If you already have `uv` installed, you can run the following command directly:

```bash
uv tool install --python 3.13 kimi-cli
```
Kimi Code CLI supports Python 3.12–3.14, with Python 3.13 recommended for optimal compatibility [scripts/install.ps1:26-26]().

### Installation from Source

For development and source inspection:
```bash
git clone https://github.com/MoonshotAI/kimi-cli.git
cd kimi-cli
make prepare  # Prepares the development environment
```
Refer to the project's `Makefile` for development targets like formatting, type checking, and testing.

Sources: [README.md:16-32](), [docs/en/guides/getting-started.md:29-44](), [scripts/install.ps1:1-26]()

---

## Installation Flow Diagram

The following diagram bridges natural language installation commands and automated setup steps to the underlying execution code entities.

Title: "Installation and Setup Flow"
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserCommand["curl install.sh / irm install.ps1"]
        ManualUV["uv tool install --python 3.13 kimi-cli"]
    end

    subgraph "CodeEntitySpace"
        InstallScript["scripts/install.ps1"]
        InstallUvFunc["Install-Uv (scripts/install.ps1:3)"]
        CliPackage["kimi-cli PyPI package"]
    end

    UserCommand --> InstallScript
    InstallScript --> InstallUvFunc
    InstallUvFunc --> CliPackage
    ManualUV --> CliPackage
```

Sources: [scripts/install.ps1:1-26](), [docs/en/guides/getting-started.md:29-44]()

---

## Initial Authentication and Configuration

### Authentication Architecture

Initial setup requires authenticating with an LLM provider via the `/login` command [docs/en/guides/getting-started.md:62-66](). The authentication subsystem is managed by `OAuthManager` (`src/kimi_cli/auth/oauth.py`) and platform registry (`src/kimi_cli/auth/platforms.py`).

Title: "Authentication Mapping"
```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        LoginCmd["/login command"]
        EnvVars["Environment Variables (KIMI_API_KEY)"]
    end

    subgraph "CodeEntitySpace"
        OAuthManager["OAuthManager class (src/kimi_cli/auth/oauth.py)"]
        Platforms["PLATFORMS list (src/kimi_cli/auth/platforms.py)"]
        Config["Config class (src/kimi_cli/config.py)"]
        LLMProvider["LLMProvider class (src/kimi_cli/config.py)"]
    end

    LoginCmd --> OAuthManager
    EnvVars --> LLMProvider
    OAuthManager --> Platforms
    OAuthManager --> Config
    LLMProvider --> Config
```

Sources: [src/kimi_cli/auth/oauth.py:1-60](), [src/kimi_cli/auth/platforms.py:59-79](), [src/kimi_cli/config.py:32-45](), [docs/en/guides/getting-started.md:62-69]()

### Authentication Logic

The system supports two primary authentication paths:

1. **Kimi Code (OAuth)**: The recommended platform. It automatically opens a browser for device authorization / OAuth grant via `OAuthManager` [docs/en/guides/getting-started.md:67-68]().
2. **Other Platforms**: Requires entering an API key manually. Keys are stored securely as `SecretStr` within the `LLMProvider` data class [src/kimi_cli/auth/platforms.py:122-134]().

### Configuration Management

The `Config` class manages the system's global runtime configuration [src/kimi_cli/config.py:186-186]().

- **Default Location**: Loaded from `~/.kimi/config.toml` [src/kimi_cli/share.py]().
- **Format Support**: Supports TOML configuration schemas.
- **OAuth References**: Credentials are coordinated via `OAuthRef` referencing keyring or file storage [src/kimi_cli/config.py:38-40]().

Sources: [src/kimi_cli/auth/oauth.py:1-60](), [src/kimi_cli/auth/platforms.py:59-79](), [src/kimi_cli/config.py:32-45](), [docs/en/guides/getting-started.md:62-69]()

---

## Configuration Structure

The configuration file defines providers, models, loop parameters, and services.

| Section | Class | Description |
| :--- | :--- | :--- |
| `providers` | `LLMProvider` | API endpoints, credentials, and OAuth references [src/kimi_cli/config.py:35-45]() |
| `models` | `LLMModel` | Model mappings and context sizes [src/kimi_cli/config.py:60-70]() |
| `loop_control` | `LoopControl` | Step limits and compaction thresholds [src/kimi_cli/config.py:75-97]() |
| `services` | `Services` | Search and fetch tool endpoints [src/kimi_cli/config.py:162-170]() |

### Context and Compaction Limits
The `LoopControl` class controls execution bounds and context window management [src/kimi_cli/config.py:75-97]():
- `reserved_context_size`: Tokens reserved for LLM generation responses.
- `compaction_trigger_ratio`: Threshold ratio triggering automatic context compaction.

Sources: [src/kimi_cli/config.py:32-182](), [tests/auth/test_platforms.py:15-41]()

---

## Integrations

### Zsh Integration
You can integrate Kimi Code CLI with Zsh to toggle agent mode using `Ctrl-X` [README.md:109-128]().
1. Clone the `zsh-kimi-cli` plugin into your Zsh custom plugins directory [README.md:113-116]().
2. Add `kimi-cli` to your plugin list in `~/.zshrc` [README.md:121-125]().

### IDE Integration (ACP)
Kimi Code CLI supports the **Agent Client Protocol (ACP)**, acting as an agent server for IDEs such as Zed or JetBrains [README.md:81-105]().
1. Execute `/login` in the terminal to complete authentication first [README.md:86-87]().
2. Configure your editor client to launch `kimi acp` as a custom agent server [README.md:91-100]().

### MCP Support
Kimi Code CLI supports **Model Context Protocol (MCP)** tools via the `kimi mcp` command group or ad-hoc configuration [README.md:129-173]().
- **Transports**: Supports both HTTP streaming and `stdio` transports [README.md:138-145]().
- **Server Management**: Use `kimi mcp add`, `kimi mcp list`, and `kimi mcp remove` to manage external tool servers [README.md:137-152]().

Sources: [README.md:64-173]()

---

# Page: Interactive Shell Basics

# Interactive Shell Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/agents.md](docs/en/customization/agents.md)
- [docs/en/guides/interaction.md](docs/en/guides/interaction.md)
- [docs/en/reference/keyboard.md](docs/en/reference/keyboard.md)
- [docs/zh/customization/agents.md](docs/zh/customization/agents.md)
- [docs/zh/guides/interaction.md](docs/zh/guides/interaction.md)
- [docs/zh/reference/keyboard.md](docs/zh/reference/keyboard.md)
- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)

</details>



This page covers the fundamental interaction patterns when using Kimi Code CLI in interactive shell mode (the default `kimi` command). It details the operating modes (Agent and Shell), navigation, input enhancement features, steering, background tasks, and core UI components.

## Shell Architecture Overview

The interactive shell is implemented via the `Shell` class in `src/kimi_cli/ui/shell/__init__.py`, providing a Read-Eval-Print Loop (REPL) interface [src/kimi_cli/ui/shell/__init__.py:184-196](). It leverages `prompt_toolkit` for terminal handling and `rich` for formatted output. The primary control loop is managed by `Shell.run()`, which initializes prompt sessions, handles dispatching between slash commands, shell execution, and the agent run loop (`KimiSoul`) [src/kimi_cli/ui/shell/__init__.py:227-331]().

Title: "Shell Interaction and Data Flow"
```mermaid
graph TB
    User["User"]
    PromptSession["CustomPromptSession<br/>(src/kimi_cli/ui/shell/prompt.py)"]
    ShellLoop["Shell.run()<br/>(src/kimi_cli/ui/shell/__init__.py)"]
    KimiSoul["KimiSoul<br/>(src/kimi_cli/soul/kimisoul.py)"]
    Visualize["visualize()<br/>(src/kimi_cli/ui/shell/visualize.py)"]
    
    User -->|"Types Input"| PromptSession
    PromptSession -->|"UserInput"| ShellLoop
    ShellLoop -->|"Parse & Dispatch"| Decision{"Input Type?"}
    Decision -->|"Natural Language"| KimiSoul
    Decision -->|"Slash Command"| SlashHandler["_run_slash_command()"]
    Decision -->|"Shell Command"| ShellExec["_run_shell_command()"]
    Decision -->|"Exit/Quit"| Exit["_should_exit_input()"]
    
    KimiSoul -->|"Wire Messages"| Visualize
    Visualize -->|"Rich Output"| User
    SlashHandler -->|"Action"| User
    ShellExec -->|"Command Output"| User
```

**Shell Input Processing Flow**

Sources: [src/kimi_cli/ui/shell/__init__.py:183-196](), [src/kimi_cli/ui/shell/prompt.py:682-824](), [src/kimi_cli/app.py:120-146]()

## Operating Modes

The shell operates in two primary input modes that can be toggled dynamically using `Ctrl-X` [docs/en/guides/interaction.md:12-12]().

### Agent Mode
Agent mode is the default interactive execution mode [docs/en/guides/interaction.md:9-9](). Key characteristics include:
- **Natural language input** is routed to the AI agent via `KimiSoul` [docs/en/guides/interaction.md:9-9](), [src/kimi_cli/soul/kimisoul.py:158-161]().
- **Slash commands** (prefixed with `/`) invoke system operations [docs/en/guides/interaction.md:143-145]().
- **File mentions** (prefixed with `@`) provide inline context path completion [docs/en/guides/interaction.md:147-156]().
- The prompt symbol dynamically updates to `✨` (normal), `💫` (thinking mode), or `📋` (plan mode) [src/kimi_cli/ui/shell/prompt.py:79-82]().

### Shell Mode
Shell mode allows direct execution of local shell commands without agent mediation [docs/en/guides/interaction.md:10-10]().
- Commands execute immediately in the local environment [docs/en/guides/interaction.md:14-20]().
- The prompt symbol changes to `$` [src/kimi_cli/ui/shell/prompt.py:80-80]().
- **Stateless Execution**: Each command executes independently; environment changes like `cd` or `export` do not persist across subsequent command invocations [docs/en/guides/interaction.md:24-26]().

Title: "Mode Toggle Mechanism"
```mermaid
graph LR
    AgentMode["PromptMode.AGENT<br/>(src/kimi_cli/ui/shell/prompt.py)"]
    ShellMode["PromptMode.SHELL<br/>(src/kimi_cli/ui/shell/prompt.py)"]
    ToggleHandler["CustomPromptSession._apply_mode()<br/>(src/kimi_cli/ui/shell/prompt.py:767)"]
    
    AgentMode -->|"Ctrl-X / KeyPressEvent"| ToggleHandler
    ToggleHandler -->|"Set Mode"| ShellMode
    ShellMode -->|"Ctrl-X / KeyPressEvent"| ToggleHandler
    ToggleHandler -->|"Set Mode"| AgentMode
```

**Mode Toggle Mechanism**

Sources: [src/kimi_cli/ui/shell/prompt.py:15-771](), [src/kimi_cli/ui/shell/__init__.py:183-196](), [docs/en/guides/interaction.md:12-12]()

### Mode Implementation Mapping

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Mode Enum | `PromptMode` | Defines `AGENT` and `SHELL` modes [src/kimi_cli/ui/shell/prompt.py:15-15]() |
| Toggle Handler | `CustomPromptSession._apply_mode()` | Switches state and UI parameters upon toggle [src/kimi_cli/ui/shell/prompt.py:767-771]() |
| Mode State | `CustomPromptSession._mode` | Tracks active prompt mode [src/kimi_cli/ui/shell/prompt.py:714-720]() |
| Prompt Renderer | `CustomPromptSession._render_message()` | Generates mode-specific prompt UI elements [src/kimi_cli/ui/shell/prompt.py:927-998]() |

Sources: [src/kimi_cli/ui/shell/prompt.py:15-998]()

## Starting and Exiting

### Starting the Shell
The shell starts via `Shell.run()` [src/kimi_cli/ui/shell/__init__.py:220-225](). If a single command is supplied via arguments, it executes that command directly and terminates; otherwise, it opens the interactive session [src/kimi_cli/ui/shell/__init__.py:183-331]().

### Exit Methods
| Method | Behavior |
|--------|----------|
| `exit` / `quit` | Text commands that trigger session shutdown [src/kimi_cli/ui/shell/slash.py:45-50]() |
| `/exit` | Slash command terminating the REPL loop [docs/en/guides/interaction.md:22-22]() |
| `Ctrl-D` | Sends EOF signal, exiting gracefully when the input buffer is empty [docs/en/reference/keyboard.md:128-129]() |
| `Ctrl-C` | Interrupts current input buffer or active agent turn [docs/en/reference/keyboard.md:133-135]() |

Sources: [src/kimi_cli/ui/shell/__init__.py:183-331](), [docs/en/reference/keyboard.md:128-135]()

## Plan Mode

Plan mode provides a read-only exploration state where the agent investigates the codebase and drafts an implementation plan before modifying files [docs/en/guides/interaction.md:28-32]().

- **Activation**: Toggle via `Shift-Tab` or the `/plan` slash command [docs/en/guides/interaction.md:38-40]().
- **Prompt Indicator**: Changes to `📋` [src/kimi_cli/ui/shell/prompt.py:82-82]().
- **Tool Restrictions**: The agent is restricted to read-only toolsets (`ReadFile`, `Glob`, `Grep`) [docs/en/guides/interaction.md:31-31]().
- **Implementation**: Managed by `KimiSoul` through internal execution state flags, utilizing `PROMPT_SYMBOL_PLAN` for UI rendering [src/kimi_cli/soul/kimisoul.py:191-191](), [src/kimi_cli/ui/shell/prompt.py:82-82]().

Sources: [src/kimi_cli/soul/kimisoul.py:191-201](), [docs/en/guides/interaction.md:28-43]()

## Input Enhancement Features

### File Mentions with `@`
Typing `@` triggers fuzzy workspace path completion [docs/en/guides/interaction.md:147-156](). This is coordinated by file mention completer integrations, scanning the workspace or leveraging `git ls-files` for high performance [docs/en/guides/interaction.md:155-155]().

### Image and Media Handling
Pressing `Ctrl-V` allows pasting images or files from the clipboard [docs/en/guides/interaction.md:131-133]().
1. Clipboard parsing utilities detect media payloads [src/kimi_cli/ui/shell/prompt.py:66-69]().
2. Media files are cached to disk, inserting placeholders such as `[image:...]` [docs/en/guides/interaction.md:135-136]().
3. In Agent mode, long text blocks are automatically collapsed into `[Pasted text #n]` placeholders to maintain interface clarity [docs/en/guides/interaction.md:133-134]().

Sources: [src/kimi_cli/ui/shell/prompt.py:60-72](), [docs/en/guides/interaction.md:130-140]()

### External Editor (`Ctrl-O`)
Users can edit input content within an external editor (`$EDITOR` or `$VISUAL`) by pressing `Ctrl-O` [docs/en/reference/keyboard.md:11-11](). The shell suspends the `prompt_toolkit` application context using `run_in_terminal` to spawn the editor process [src/kimi_cli/ui/shell/prompt.py:773-795]().

Sources: [src/kimi_cli/ui/shell/prompt.py:773-795](), [docs/en/reference/keyboard.md:11-11]()

## Steering and Background Tasks

### Steering (Real-Time Interaction)
During agent generation (streaming), users can steer execution without waiting for turn completion [docs/en/guides/interaction.md:84-86]().
- **Mechanism**: Pressing `Ctrl-S` injects input immediately into the running turn context [docs/en/guides/interaction.md:89-90](). This is handled by routing input to internal queues within `KimiSoul` [src/kimi_cli/soul/kimisoul.py:189-189]().
- **Queueing**: Pressing `Enter` during an active turn queues messages for subsequent turns, tracked in the prompt header (e.g., `2 queued`) [docs/en/guides/interaction.md:87-88]().

### Background Tasks
Long-running operations (builds, test suites) can be executed as background tasks via the `Shell` tool with `run_in_background=true` [docs/en/guides/interaction.md:111-114]().
- **Auto-Trigger**: `_BackgroundCompletionWatcher` monitors `soul.runtime.background_tasks.completion_event` and automatically initiates a new agent turn upon task completion if the agent is idle [src/kimi_cli/ui/shell/__init__.py:83-103]().
- **Task Browser**: Accessible via the `/task` slash command to review execution status and outputs [docs/en/guides/interaction.md:119-120]().

Sources: [src/kimi_cli/ui/shell/__init__.py:83-161](), [src/kimi_cli/soul/kimisoul.py:189-189](), [docs/en/guides/interaction.md:84-124]()

## UI Elements

### Bottom Toolbar
The status bar is generated via `CustomPromptSession._render_bottom_toolbar()`, displaying:
- Active mode state and current model name [src/kimi_cli/ui/shell/prompt.py:927-998]().
- YOLO (yellow), AFK (orange), and Plan (blue) mode badges [docs/en/reference/keyboard.md:158-160]().
- Context window utilization statistics [src/kimi_cli/ui/shell/prompt.py:57-57]().
- Git repository status and active branch indicators.

Sources: [src/kimi_cli/ui/shell/prompt.py:927-998](), [docs/en/reference/keyboard.md:152-164]()

### Welcome Screen and History Replay
On startup, `_print_welcome_info()` renders a banner containing version metadata and command guidance [src/kimi_cli/ui/shell/__init__.py:337-374](). It then replays recent conversation context via `replay_recent_history()` to establish operational continuity [src/kimi_cli/ui/shell/__init__.py:43-44]().

Sources: [src/kimi_cli/ui/shell/__init__.py:337-374](), [src/kimi_cli/ui/shell/replay.py:1-35]()

---

# Page: Command-Line Options Reference

# Command-Line Options Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/sessions.md](docs/en/guides/sessions.md)
- [docs/en/reference/kimi-command.md](docs/en/reference/kimi-command.md)
- [docs/zh/guides/sessions.md](docs/zh/guides/sessions.md)
- [docs/zh/reference/kimi-command.md](docs/zh/reference/kimi-command.md)
- [src/kimi_cli/cli/__init__.py](src/kimi_cli/cli/__init__.py)

</details>



This page provides a complete technical reference of all command-line flags and options available when invoking the `kimi` command. These options control session management, agent configuration, execution modes, and runtime behavior.

## Purpose and Scope

The `kimi` CLI is the primary entry point for interacting with the Kimi agent system. It is implemented using the `typer` library, which handles command-line argument parsing and sub-command dispatching. The main CLI callback and option definitions reside in `src/kimi_cli/cli/__init__.py` [src/kimi_cli/cli/__init__.py:40-48](). These options are parsed and mapped into the `KimiCLI.create()` factory method [src/kimi_cli/app.py:121-145](), which initializes the `Runtime`, `LLM` provider (via `kosong`), and `Session` infrastructure.

Sources: [src/kimi_cli/cli/__init__.py:40-48](), [src/kimi_cli/app.py:121-145]()

## CLI to Code Entity Mapping

The following diagrams illustrate how CLI options and subcommands map to internal system entities and execution logic, bridging user-facing commands directly to code objects.

### Option Data Flow

Title: "CLI Option Mapping to System Components"
```mermaid
graph TB
    CLI["typer.Typer(cli)"] -- "parse" --> Args["AnnotatedOptions"]
    
    subgraph "CoreEntities"
        Runtime["Runtime(src/kimi_cli/soul/agent.py)"]
        Session["Session(src/kimi_cli/session.py)"]
        LLM["ChatProvider(packages/kosong/src/kosong/provider.py)"]
        Soul["KimiSoul(src/kimi_cli/soul/kimisoul.py)"]
    end

    Args -- "--session/--continue" --> Session
    Args -- "--model/--thinking" --> LLM
    Args -- "--agent/--agent-file" --> Soul
    Args -- "--work-dir/--add-dir" --> Runtime
    Args -- "--yolo" --> Session
    Args -- "--max-steps-per-turn" --> Soul
```

Sources: [src/kimi_cli/cli/__init__.py:40-48](), [src/kimi_cli/cli/__init__.py:78-256](), [src/kimi_cli/app.py:121-145]()

### Sub-command Dispatching

Title: "Sub-command Execution Flow"
```mermaid
graph LR
    Entry["kimi(cli)"] --> SubCmds["Subcommand?"]
    
    SubCmds -- "None" --> RunShell["Shell.run()"]
    SubCmds -- "web" --> RunWeb["uvicorn.run(WebAPI)"]
    SubCmds -- "acp" --> RunACP["ACPServer.run()"]
    SubCmds -- "mcp" --> RunMCP["MCPManager"]
    SubCmds -- "vis" --> RunVis["uvicorn.run(VisAPI)"]
    SubCmds -- "plugin" --> RunPlugin["PluginCLI"]
    SubCmds -- "export" --> RunExport["ExportSession"]

    subgraph "ImplementationFiles"
        RunShell -.- FileShell["src/kimi_cli/ui/shell.py"]
        RunWeb -.- FileWeb["src/kimi_cli/web/app.py"]
        RunExport -.- FileExport["src/kimi_cli/cli/export.py"]
    end
```

Sources: [src/kimi_cli/cli/__init__.py:40-48](), [docs/en/reference/kimi-command.md:157-170](), [src/kimi_cli/cli/export.py:30]()

## Global Meta Options

These options are available across most commands and control basic application behavior, logging, and inspection.

| Option | Short | Description | Implementation |
| :--- | :--- | :--- | :--- |
| `--version` | `-V` | Show version and exit. | `_version_callback` [src/kimi_cli/cli/__init__.py:69-74]() |
| `--verbose` | | Print verbose information. | Sets internal log level [src/kimi_cli/cli/__init__.py:91-97]() |
| `--debug` | | Log debug information to `~/.kimi/logs/kimi.log`. | Calls `enable_logging` [src/kimi_cli/cli/__init__.py:98-104]() |
| `--help` | `-h` | Show help message and exit. | Typer built-in [src/kimi_cli/cli/__init__.py:46]() |

Sources: [src/kimi_cli/cli/__init__.py:69-104](), [docs/en/reference/kimi-command.md:11-17]()

## Session and Workspace Options

These options define the context, workspace scope, and persistence of the agent's work.

### Working Directory and Scope
- **`--work-dir <PATH>` / `-w`**: Sets the root directory for file operations. Defaults to the current working directory [src/kimi_cli/cli/__init__.py:106-118]().
- **`--add-dir <PATH>`**: Adds additional directories to the workspace scope. This allows tools like `ReadFile` and `WriteFile` to access files outside the primary working directory [src/kimi_cli/cli/__init__.py:119-132](). These paths are persisted in session state [docs/en/reference/kimi-command.md:51]().

### Session Persistence
- **`--session <ID>` / `-S`**: Resumes a specific session by its unique ID. If it does not exist, a new session is instantiated [src/kimi_cli/cli/__init__.py:133-146]().
- **`--continue` / `-C`**: Automatically resumes the most recent session found for the current working directory [src/kimi_cli/cli/__init__.py:147-154](). Validation logic ensures that `--continue` and `--session` are mutually exclusive [src/kimi_cli/cli/__init__.py:133-154]().

Sources: [src/kimi_cli/cli/__init__.py:106-154](), [docs/en/reference/kimi-command.md:44-60]()

## Agent and Model Configuration

These options override settings typically defined in `config.toml`.

- **`--model <NAME>` / `-m`**: Overrides the default LLM model defined in configuration [src/kimi_cli/cli/__init__.py:173-180]().
- **`--thinking / --no-thinking`**: Explicitly enables or disables thinking mode for reasoning-capable models [src/kimi_cli/cli/__init__.py:181-187]().
- **`--agent <NAME>`**: Selects a built-in agent specification (e.g., `default`, `okabe`) [docs/en/reference/kimi-command.md:22]().
- **`--agent-file <PATH>`**: Loads a custom agent definition from a YAML/JSON file [docs/en/reference/kimi-command.md:23]().
- **`--skills-dir <PATH>`**: Appends additional skills directories to the discovery path. Can be specified multiple times [docs/en/reference/kimi-command.md:152]().

Sources: [src/kimi_cli/cli/__init__.py:173-187](), [docs/en/reference/kimi-command.md:18-26](), [docs/en/reference/kimi-command.md:152]()

## Execution Modes

Kimi supports several UI and interaction modes, selected via flags or subcommands.

| Mode | Flag/Subcommand | Description |
| :--- | :--- | :--- |
| **Shell** | (Default) | Interactive REPL with rich terminal UI [docs/en/reference/kimi-command.md:94](). |
| **Print** | `--print` | Non-interactive mode for scripting. Implicitly enables `--afk` [src/kimi_cli/cli/__init__.py:227-236](). |
| **ACP** | `kimi acp` | Starts Agent Client Protocol server for IDE integrations [docs/en/reference/kimi-command.md:163](). |
| **Wire** | `--wire` | Experimental JSON-RPC server over stdio [src/kimi_cli/cli/__init__.py:244-250](). |
| **Web** | `kimi web` | Starts the browser-based Web UI [docs/en/reference/kimi-command.md:227-231](). |
| **Vis** | `kimi vis` | Starts the Agent Tracing Visualizer [docs/zh/reference/kimi-command.md:212-215](). |

### Print Mode Specifics
When using `--print`, the following options control I/O serialization:
- **`--input-format`**: `text` (default) or `stream-json` [src/kimi_cli/cli/__init__.py:251-255]().
- **`--output-format`**: `text` (default) or `stream-json` [src/kimi_cli/cli/__init__.py:256-260]().
- **`--final-message-only`**: Outputs only the final assistant response [docs/en/reference/kimi-command.md:104]().

Sources: [src/kimi_cli/cli/__init__.py:227-260](), [docs/en/reference/kimi-command.md:85-107]()

## Loop and Safety Controls

- **`--yolo` / `-y`**: Auto-approves all tool actions (file writes, shell commands) while the user remains reachable at the terminal [src/kimi_cli/cli/__init__.py:189-198]().
- **`--afk`**: Away-from-keyboard mode. Auto-approves tools and auto-dismisses `AskUserQuestion`. Used for unattended execution [src/kimi_cli/cli/__init__.py:206-216]().
- **`--plan`**: Starts the session in Plan Mode, restricting the agent to read-only tools [src/kimi_cli/cli/__init__.py:199-205]().
- **`--max-steps-per-turn <N>`**: Limits tool execution steps per turn, overriding configuration [docs/en/reference/kimi-command.md:75]().
- **`--max-retries-per-step <N>`**: Limits retries for a single tool call [docs/en/reference/kimi-command.md:76]().
- **`--max-ralph-iterations <N>`**: Configures the "Ralph Loop" (iterative prompt feeding) [docs/en/reference/kimi-command.md:77]().

Sources: [src/kimi_cli/cli/__init__.py:189-216](), [docs/en/reference/kimi-command.md:71-84]()

## Sub-command Reference

### `kimi export`
Exports session data, including `context.jsonl`, `wire.jsonl`, and diagnostic logs, into a ZIP archive [docs/en/reference/kimi-command.md:188-191]().
- **`SESSION_ID`**: Optional ID of the target session. Defaults to the previous session in the current directory [docs/en/reference/kimi-command.md:198]().
- **`--output` / `-o`**: Output file path. Defaults to `session-<id>.zip` [docs/en/reference/kimi-command.md:199]().
- **`--yes` / `-y`**: Skips confirmation prompts when exporting the default session [docs/en/reference/kimi-command.md:200]().

### `kimi vis`
Launches the browser-based visualization dashboard for session trace inspection [docs/en/reference/kimi-command.md:212-215]().
- **`--host` / `-h`**: Bind address (default `127.0.0.1`) [docs/en/reference/kimi-command.md:220]().
- **`--port` / `-p`**: Bind port (default `5495`) [docs/en/reference/kimi-command.md:222]().
- **`--network` / `-n`**: Binds to `0.0.0.0` for local area network access [docs/en/reference/kimi-command.md:221]().
- **`--open / --no-open`**: Automatically launches the browser [docs/en/reference/kimi-command.md:223]().

### `kimi web`
Starts the Web UI server [docs/en/reference/kimi-command.md:228-231]().
- **`--host` / `-h`**: Bind address (default `127.0.0.1`) [docs/en/reference/kimi-command.md:240]().
- **`--port` / `-p`**: Bind port (default `5494`) [docs/en/reference/kimi-command.md:242]().
- **`--network` / `-n`**: Binds to `0.0.0.0` for LAN access [docs/en/reference/kimi-command.md:241]().

### `kimi mcp`
Manages Model Context Protocol servers [docs/en/reference/kimi-command.md:165]().
- **`add`**: Adds a new MCP server configuration.
- **`list`**: Lists configured MCP servers.
- **`remove`**: Removes an existing MCP server.
- **`auth`**: Performs OAuth authorization for an MCP server.

### `kimi login` / `kimi logout`
- **`login`**: Initiates the OAuth flow for Kimi authentication [docs/en/reference/kimi-command.md:172-175]().
- **`logout`**: Clears stored OAuth credentials and associated configuration [docs/en/reference/kimi-command.md:180-183]().

Sources: [docs/en/reference/kimi-command.md:157-261](), [src/kimi_cli/cli/__init__.py:78-256]()

---

# Page: Slash Commands Reference

# Slash Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/slash-commands.md](docs/en/reference/slash-commands.md)
- [docs/zh/reference/slash-commands.md](docs/zh/reference/slash-commands.md)
- [scripts/telemetry_debug_server.py](scripts/telemetry_debug_server.py)
- [src/kimi_cli/soul/slash.py](src/kimi_cli/soul/slash.py)
- [src/kimi_cli/telemetry/__init__.py](src/kimi_cli/telemetry/__init__.py)
- [src/kimi_cli/telemetry/sink.py](src/kimi_cli/telemetry/sink.py)
- [src/kimi_cli/ui/shell/prompt.py](src/kimi_cli/ui/shell/prompt.py)
- [src/kimi_cli/ui/shell/slash.py](src/kimi_cli/ui/shell/slash.py)
- [tests/core/test_wire_server_steer.py](tests/core/test_wire_server_steer.py)
- [tests/telemetry/test_crash.py](tests/telemetry/test_crash.py)
- [tests/telemetry/test_instrumentation.py](tests/telemetry/test_instrumentation.py)
- [tests/telemetry/test_telemetry.py](tests/telemetry/test_telemetry.py)
- [tests/ui_and_conv/test_prompt_tips.py](tests/ui_and_conv/test_prompt_tips.py)

</details>



This page provides a comprehensive technical reference for the built-in slash commands in the Kimi Code CLI. Slash commands are used to control sessions, manage configurations, invoke agent skills, and perform debugging. They are triggered by typing a command starting with `/` into the input prompt [src/kimi_cli/ui/shell/prompt.py:121-133]().

Sources: [src/kimi_cli/ui/shell/prompt.py:121-133]()

---

## Command Architecture

Slash commands operate across two distinct architectural layers: **shell-level** commands (handled locally by the `Shell` UI and `CustomPromptSession`) and **soul-level** commands (processed within the `KimiSoul` execution loop and dispatched via wire protocols) [src/kimi_cli/ui/shell/slash.py:26-36](), [src/kimi_cli/soul/slash.py:26-34]().

### Registration and Storage
Both layers utilize `SlashCommandRegistry` instances to manage command definitions, metadata, and aliases [src/kimi_cli/ui/shell/slash.py:35-36](), [src/kimi_cli/soul/slash.py:34-34](). The `Shell` instance aggregates these registries into a unified completion and execution lookup map [src/kimi_cli/ui/shell/slash.py:133-138]().

**Code Entity Space Mapping:**
```mermaid
graph TD
  subgraph "Shell Level UI [src/kimi_cli/ui/shell/slash.py]"
    REG1["registry (SlashCommandRegistry)
    Agent mode shell commands"]
    REG2["shell_mode_registry (SlashCommandRegistry)
    Shell mode commands"]
  end

  subgraph "Soul Level Agent [src/kimi_cli/soul/slash.py]"
    REG3["registry (SlashCommandRegistry)
    Core agent logic commands"]
    SKILLS["KimiSoul._build_slash_commands()
    Dynamic skill:* and flow:*"]
  end

  REG1 -->|"collected in"| AVAIL["Shell._available_slash_commands"]
  REG2 -->|"collected in"| AVAIL
  REG3 -->|"collected in"| AVAIL
  SKILLS -->|"collected in"| AVAIL
```
Sources: [src/kimi_cli/ui/shell/slash.py:35-36](), [src/kimi_cli/soul/slash.py:34-34](), [src/kimi_cli/ui/shell/slash.py:133-138]()

### Dispatch Flow
When a user inputs a string starting with `/`, the `Shell` checks whether the command belongs to local shell registries before forwarding unhandled commands to the `KimiSoul` execution path [src/kimi_cli/ui/shell/slash.py:26-51]().

```mermaid
flowchart TD
  INPUT["User Input: /command"]
  PARSE["Shell.run() loop [src/kimi_cli/ui/shell/__init__.py]"]
  CHECK_SHELL{"Is in shell registries?"}
  EXEC_SHELL["Execute ShellSlashCmdFunc
  (Local UI logic)"]
  FORWARD["Forward to KimiSoul.run()"]
  SOUL_LOOKUP["KimiSoul parses via
  _slash_command_map [src/kimi_cli/soul/kimisoul.py]"]
  EXEC_SOUL["Execute SoulSlashCmdFunc
  (Agent State logic)"]

  INPUT --> PARSE
  PARSE --> CHECK_SHELL
  CHECK_SHELL -- "Yes" --> EXEC_SHELL
  CHECK_SHELL -- "No" --> FORWARD
  FORWARD --> SOUL_LOOKUP
  SOUL_LOOKUP --> EXEC_SOUL
```
Sources: [src/kimi_cli/ui/shell/slash.py:26-51](), [src/kimi_cli/soul/slash.py:26-32]()

---

## Command Summary

| Category | Command | Aliases | Shell Mode | Implementation |
| :--- | :--- | :--- | :--- | :--- |
| **Info** | `/help` | `/h`, `/?` | ✓ | [src/kimi_cli/ui/shell/slash.py:91-94]() |
| | `/version` | — | ✓ | [src/kimi_cli/ui/shell/slash.py:175-177]() |
| | `/changelog` | `/release-notes` | ✓ | [docs/en/reference/slash-commands.md:22-25]() |
| | `/feedback` | — | ✓ | [docs/en/reference/slash-commands.md:27-29]() |
| **Config** | `/login` | `/setup` | ✗ | [docs/en/reference/slash-commands.md:33-43]() |
| | `/logout` | — | ✗ | [docs/en/reference/slash-commands.md:48-50]() |
| | `/model` | — | ✗ | [src/kimi_cli/ui/shell/slash.py:185-186]() |
| | `/editor` | — | ✓ | [docs/en/reference/slash-commands.md:64-66]() |
| | `/theme` | — | ✓ | [docs/en/reference/slash-commands.md:68-78]() |
| | `/reload` | — | ✗ | [docs/en/reference/slash-commands.md:80-82]() |
| | `/debug` | — | ✗ | [docs/en/reference/slash-commands.md:84-91]() |
| | `/usage` | `/status` | ✗ | [docs/en/reference/slash-commands.md:93-97]() |
| | `/mcp` | — | ✗ | [docs/en/reference/slash-commands.md:103-105]() |
| | `/hooks` | — | ✗ | [docs/en/reference/slash-commands.md:111-113]() |
| **Session** | `/new` | — | ✗ | [docs/en/reference/slash-commands.md:121-123]() |
| | `/sessions` | `/resume` | ✗ | [docs/en/reference/slash-commands.md:125-131]() |
| | `/title` | `/rename` | ✗ | [docs/en/reference/slash-commands.md:133-144]() |
| | `/undo` | — | ✗ | [docs/en/reference/slash-commands.md:146-154]() |
| | `/fork` | — | ✗ | [docs/en/reference/slash-commands.md:156-158]() |
| | `/export` | — | ✓ | [docs/en/reference/slash-commands.md:160-172]() |
| | `/import` | — | ✓ | [docs/en/reference/slash-commands.md:174-182]() |
| | `/clear` | `/reset` | ✗ | [src/kimi_cli/soul/slash.py:80-81]() |
| | `/compact` | — | ✗ | [src/kimi_cli/soul/slash.py:60-61]() |
| **Agent** | `/init` | — | ✗ | [src/kimi_cli/soul/slash.py:38-39]() |
| | `/plan` | — | ✗ | [src/kimi_cli/soul/slash.py:160-161]() |
| | `/yolo` | — | ✗ | [src/kimi_cli/soul/slash.py:98-99]() |
| | `/afk` | — | ✗ | [src/kimi_cli/soul/slash.py:126-127]() |
| | `/task` | — | ✓ | [src/kimi_cli/ui/shell/slash.py:19]() |
| | `/add-dir` | — | ✗ | [docs/en/reference/slash-commands.md:230-241]() |
| | `/btw` | — | ✓ | [src/kimi_cli/ui/shell/slash.py:160-161]() |
| | `/skill:<name>`| — | ✗ | [src/kimi_cli/ui/shell/slash.py:54]() |
| | `/flow:<name>` | — | ✗ | [docs/en/reference/slash-commands.md:213-226]() |

Sources: [src/kimi_cli/ui/shell/slash.py:35-182](), [src/kimi_cli/soul/slash.py:34-210](), [docs/en/reference/slash-commands.md:1-320]()

---

## Account and Configuration

### `/login`
**Aliases:** `/setup`
Launches the interactive setup wizard to configure LLM providers.
- Supports **Kimi Code** (OAuth browser flow) and **Other platforms** (API key input).
- Settings are saved to `~/.kimi/config.toml` via `save_config` [src/kimi_cli/ui/shell/slash.py:13]() [src/kimi_cli/ui/shell/slash.py:13]().
- Restricted to users utilizing the default configuration file location [src/kimi_cli/ui/shell/slash.py:200-205]().

Sources: [docs/en/reference/slash-commands.md:33-46](), [src/kimi_cli/ui/shell/slash.py:13-14]()

### `/logout`
Logs out from the current platform.
- Clears stored credentials and removes related configuration entries from `~/.kimi/config.toml`.
- Automatically reloads the application configuration after cleanup.

Sources: [docs/en/reference/slash-commands.md:48-50]()

### `/model`
Switches the active LLM model or toggles thinking mode for the session.
- Invokes `refresh_managed_models(config)` to retrieve the latest models from the provider API [src/kimi_cli/ui/shell/slash.py:194]().
- Restricted to default configuration files [src/kimi_cli/ui/shell/slash.py:200-205]().

Sources: [src/kimi_cli/ui/shell/slash.py:185-215](), [docs/en/reference/slash-commands.md:53-62]()

### `/editor`
Configures the external editor used by shortcuts like `Ctrl-O`.
- Can be called interactively without arguments or with a direct command (e.g., `/editor vim`).

Sources: [docs/en/reference/slash-commands.md:64-66]()

### `/theme`
Switches terminal color themes between `dark` and `light`.
- Updates UI diff highlights, task browser palettes, and prompt toolbars.

Sources: [docs/en/reference/slash-commands.md:68-78]()

### `/reload`
Reloads `config.toml` dynamically.
- Triggers a `Reload` exception caught by the core application loop [src/kimi_cli/cli/__init__.py:12]().

Sources: [docs/en/reference/slash-commands.md:80-82](), [src/kimi_cli/cli/__init__.py:12-12]()

### `/debug`
Inspects current context state, message counts, token allocations, and complete message histories inside a fullscreen pager.

Sources: [docs/en/reference/slash-commands.md:84-91]()

### `/usage`
**Aliases:** `/status`
Displays quota and remaining limits for Kimi Code platform users via rich progress bars.

Sources: [docs/en/reference/slash-commands.md:93-101]()

### `/mcp`
Lists connected Model Context Protocol (MCP) servers and their active tool registries.

Sources: [docs/en/reference/slash-commands.md:103-110]()

### `/hooks`
Outputs currently registered hook event handlers and counts.

Sources: [docs/en/reference/slash-commands.md:111-117]()

---

## Session Management

### `/new`
Initializes a new session workspace and switches context immediately, auto-purging empty session directories.

Sources: [docs/en/reference/slash-commands.md:121-123]()

### `/sessions`
**Aliases:** `/resume`
Provides an interactive session picker across directories. Supports toggling scope via `Ctrl-A`.

Sources: [docs/en/reference/slash-commands.md:125-131]()

### `/title`
**Aliases:** `/rename`
Manually views or sets custom session titles, overriding auto-generated titles.

Sources: [docs/en/reference/slash-commands.md:133-144]()

### `/undo`
Rolls back to a prior turn, forking a clean session history up to that point and pre-filling the user input.

Sources: [docs/en/reference/slash-commands.md:146-155]()

### `/fork`
Duplicates the current session history into a new active branch without mutating the original.

Sources: [docs/en/reference/slash-commands.md:156-158]()

### `/export`
Exports conversation history, tool calls, and metadata to a timestamped Markdown file.

Sources: [docs/en/reference/slash-commands.md:160-172]()

### `/import`
Appends external file contents or historical session records as reference context.

Sources: [docs/en/reference/slash-commands.md:174-182]()

### `/clear`
**Aliases:** `/reset`
**Implementation:** Soul-level
Clears active conversation state.
- Executes `soul.context.clear()` and `soul.context.write_system_prompt()` [src/kimi_cli/soul/slash.py:84-85]().
- Broadcasts `TextPart` confirmation and `StatusUpdate` frames to connected UI clients [src/kimi_cli/soul/slash.py:86-94]().

Sources: [src/kimi_cli/soul/slash.py:80-95]()

### `/compact`
**Implementation:** Soul-level
Triggers manual context compaction.
- Accepts an optional `custom_instruction` string [src/kimi_cli/soul/slash.py:67]().
- Invokes `soul.compact_context(manual=True, custom_instruction=instruction)` [src/kimi_cli/soul/slash.py:68]().

Sources: [src/kimi_cli/soul/slash.py:60-78]()

---

## Skills

### `/skill:<name>`
Loads a specified Skill, appending its `SKILL.md` content as a user prompt to the agent.

Sources: [docs/en/reference/slash-commands.md:196-207]()

### `/flow:<name>`
Executes an embedded Agent Flow graph within a Flow Skill, stepping sequentially from `BEGIN` to `END`.

Sources: [docs/en/reference/slash-commands.md:213-226]()

---

## Agent and Workspace

### `/init`
**Implementation:** Soul-level
Analyzes repository structure to generate `AGENTS.md`.
- Instantiates a temporary isolated `Context` and `KimiSoul` running `prompts.INIT` [src/kimi_cli/soul/slash.py:42-45]().
- Loads the generated file via `load_agents_md` and injects it into the primary session context [src/kimi_cli/soul/slash.py:47-53]().

Sources: [src/kimi_cli/soul/slash.py:38-57]()

### `/plan`
**Implementation:** Soul-level
Toggles Plan Mode.
- Restricts tool sets to read-only capabilities when enabled [src/kimi_cli/soul/slash.py:164-169]().
- Manages plan files via `soul.read_current_plan()` and `soul.clear_current_plan()` [src/kimi_cli/soul/slash.py:175-183]().

Sources: [src/kimi_cli/soul/slash.py:160-197]()

### `/yolo` and `/afk`
**Implementation:** Soul-level
Configures runtime approval rules.
- `/yolo` toggles auto-approval for actions via `soul.runtime.approval.set_yolo()` [src/kimi_cli/soul/slash.py:103-120]().
- `/afk` toggles away-from-keyboard mode to auto-dismiss user questions and approve tool execution [src/kimi_cli/soul/slash.py:130-146]().

Sources: [src/kimi_cli/soul/slash.py:98-158]()

### `/task`
Opens a three-column TUI task browser for active background processes [src/kimi_cli/ui/shell/slash.py:19]().

Sources: [src/kimi_cli/ui/shell/slash.py:19](), [docs/en/reference/slash-commands.md:279-301]()

### `/add-dir`
Expands workspace scope by mounting external directories for file tools.

Sources: [docs/en/reference/slash-commands.md:230-241]()

### `/btw`
**Implementation:** Shell-level
Executes an isolated side question without polluting the main conversation history or triggering side-effect tools. Handled via `app._run_btw_modal` [src/kimi_cli/ui/shell/slash.py:172]().

Sources: [src/kimi_cli/ui/shell/slash.py:160-172](), [docs/en/reference/slash-commands.md:245-257]()

---

## Telemetry and Instrumentation

Slash command invocations are tracked to record product usage metrics without compromising user privacy.

**Telemetry Event Flow for Slash Commands:**
```mermaid
graph TD
  USER_INPUT["User types /command"]
  SHELL_PROCESS["Shell processes input"]
  TRACK_CMD{"Is command valid?"}
  TRACK_VALID["telemetry.track('input_command', command='<cmd_name>') [tests/telemetry/test_instrumentation.py:73]"]
  TRACK_INVALID["telemetry.track('input_command_invalid') [tests/telemetry/test_instrumentation.py:90]"]
  DISPATCH["Dispatch to Shell or Soul handler"]

  USER_INPUT --> SHELL_PROCESS
  SHELL_PROCESS --> TRACK_CMD
  TRACK_CMD -- "Yes" --> TRACK_VALID
  TRACK_CMD -- "No" --> TRACK_INVALID
  TRACK_VALID --> DISPATCH
  TRACK_INVALID --> DISPATCH
```
Sources: [tests/telemetry/test_instrumentation.py:67-109](), [tests/telemetry/test_telemetry.py:92-96](), [src/kimi_cli/telemetry/sink.py:57-60]()

- **Tracking Behavior:** Valid slash commands emit an `input_command` telemetry event with the command name stored as an enum-string [tests/telemetry/test_instrumentation.py:73]().
- **Invalid Commands:** Unrecognized commands emit `input_command_invalid` [tests/telemetry/test_instrumentation.py:90]().
- **Privacy Guarantees:** User arguments, file paths, and code snippets are strictly excluded from telemetry properties [tests/telemetry/test_instrumentation.py:103-108]().

Sources: [tests/telemetry/test_instrumentation.py:67-109](), [src/kimi_cli/telemetry/__init__.py:176-188]()

---

# Page: Keyboard Shortcuts

# Keyboard Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/agents.md](docs/en/customization/agents.md)
- [docs/en/guides/interaction.md](docs/en/guides/interaction.md)
- [docs/en/reference/keyboard.md](docs/en/reference/keyboard.md)
- [docs/zh/customization/agents.md](docs/zh/customization/agents.md)
- [docs/zh/guides/interaction.md](docs/zh/guides/interaction.md)
- [docs/zh/reference/keyboard.md](docs/zh/reference/keyboard.md)
- [src/kimi_cli/ui/shell/keyboard.py](src/kimi_cli/ui/shell/keyboard.py)
- [tests/ui_and_conv/test_question_panel.py](tests/ui_and_conv/test_question_panel.py)
- [web/src/features/chat/components/question-dialog.tsx](web/src/features/chat/components/question-dialog.tsx)

</details>



This section details all keyboard shortcuts available in the `kimi-cli` interactive shell mode (`CustomPromptSession`). These shortcuts apply while the input prompt is active or during specific agent interaction phases, such as tool approval requests and structured questions. They are not available in print mode, Wire mode, or the Web UI.

Sources: `[docs/en/reference/keyboard.md:1-4]`, `[docs/en/reference/keyboard.md:137-149]`

---

## Quick Reference

| Shortcut | Context | Action |
|---|---|---|
| `Ctrl-X` | Input prompt | Toggle Agent ↔ Shell mode |
| `Shift-Tab` | Input prompt | Toggle Plan mode (read-only research and planning) |
| `Ctrl-O` | Input prompt | Open current buffer in external editor (`$VISUAL` / `$EDITOR`) |
| `Ctrl-J` | Input prompt | Insert newline (continue typing) |
| `Alt-Enter` | Input prompt | Insert newline (same as `Ctrl-J`) |
| `Ctrl-S` | Input prompt | **Steer**: Inject input immediately into the running turn (during streaming) |
| `Ctrl-V` | Input prompt | Paste text, image, or video file from clipboard |
| `Enter` | Completion menu open | Accept highlighted completion |
| `Esc` | Completion menu open | Dismiss completion menu |
| `Ctrl-C` | Input prompt / Agent running | Clear input / Interrupt current operation (steer/cancel) |
| `Ctrl-D` | Input prompt (empty buffer) | Exit kimi-cli |
| `Ctrl-E` | Approval / Plan panel | Expand truncated content in fullscreen pager |
| `1`–`4` | Approval panel | Directly submit approval option by number (`4` for feedback) |
| `↑` / `↓` | Question panel | Navigate options |
| `←` / `→` / `Tab` | Question panel | Switch between question tabs (multi-question mode) |
| `1`–`5` | Question panel | Select option by number (auto-submit or toggle) |
| `Space` | Question panel | Submit (single-select) / Toggle (multi-select) |
| `Enter` | Question panel | Confirm selection |
| `Esc` | Question panel | Skip question |

Sources: `[docs/en/reference/keyboard.md:5-20]`, `[src/kimi_cli/ui/shell/keyboard.py:13-29]`

---

## Implementation Overview

Shortcuts are handled at two levels within the codebase: `prompt_toolkit` keybindings registered for the interactive prompt, and a dedicated `KeyboardListener` class located in `src/kimi_cli/ui/shell/keyboard.py`. The `KeyboardListener` runs in a separate background thread (`_listen_for_keyboard_thread`), utilizing OS-specific low-level terminal I/O (`_listen_for_keyboard_unix` using `termios` or `_listen_for_keyboard_windows` using `msvcrt`) to capture raw input without blocking the main asyncio event loop. It translates raw terminal bytes into typed `KeyEvent` enum values.

### Diagram: Input and Interaction Data Flow (Code Entity Space Bridge)

```mermaid
flowchart TD
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        PS["CustomPromptSession"]
        KB["KeyBindings"]
        KL["KeyboardListener"]
        OSUnix["_listen_for_keyboard_unix"]
        OSWin["_listen_for_keyboard_windows"]
        KE["KeyEvent Enum"]
        QRP["QuestionRequestPanel"]
    end

    subgraph "NaturalLanguageSpace" ["Natural Language / UI Space"]
        AgentMode["Agent Mode (✨)"]
        ShellMode["Shell Mode ($)"]
        PlanMode["Plan Mode (📋)"]
        ApprovUI["Approval Panel"]
        QuestUI["Question Panel"]
    end

    PS -- "registers" --> KB
    KB -- "Ctrl-X" --> AgentMode
    KB -- "Ctrl-X" --> ShellMode
    KB -- "Shift-Tab" --> PlanMode
    
    KL -- "spawns thread" --> OSUnix
    KL -- "spawns thread" --> OSWin
    OSUnix -- "emits" --> KE
    OSWin -- "emits" --> KE
    KE -- "consumed by" --> ApprovUI
    KE -- "consumed by" --> QRP
    QRP -- "renders" --> QuestUI
    
    ApprovUI -- "Ctrl-E" --> Pager["Fullscreen Pager"]
    QRP -- "NUM_1-5" --> Selection["Option Selection"]
```

Sources: `[src/kimi_cli/ui/shell/keyboard.py:13-104]`, `[src/kimi_cli/ui/shell/visualize.py:9]`, `[docs/en/reference/keyboard.md:22-35]`

---

## Mode and Plan Toggles

### `Ctrl-X`: Agent/Shell Toggle
Pressing `Ctrl-X` switches the active input mode. This alters the prompt symbol and swaps active completers:
- **Agent Mode**: Prompt is `✨` (normal) or `💫` (thinking mode). Input is sent to the AI agent for processing. `[docs/en/reference/keyboard.md:28-32]`
- **Shell Mode**: Prompt is `$`. Input is executed directly as a local shell command. `[docs/en/reference/keyboard.md:29-34]`

### `Shift-Tab`: Plan Mode Toggle
Toggles the read-only planning state. When active, the prompt becomes `📋` and a blue `plan` badge appears in the status bar. In this mode, the agent is restricted to read-only tools like `ReadFile`, `Glob`, and `Grep`, writing its implementation plan to a dedicated file before submission via `ExitPlanMode`. `[docs/en/guides/interaction.md:30-46]`, `[docs/en/reference/keyboard.md:38-42]`

Sources: `[docs/en/guides/interaction.md:5-46]`, `[docs/en/reference/keyboard.md:24-43]`

---

## Steer and Queueing — `Ctrl-S` and `Enter`

During active agent execution (streaming turns), the shell allows users to influence or append messages without interrupting the running execution step.

- **`Ctrl-S` (Steer)**: Submits the current input immediately into the running turn's context. The model receives the message right away. If the input buffer is empty but messages are queued, `Ctrl-S` pops the oldest queued message and steers it. `[docs/en/reference/keyboard.md:88-92]`
- **`Enter` (Queue)**: When the agent is busy streaming, pressing `Enter` queues the message for delivery after the current turn completes. The UI displays a queued count indicator in the input header (e.g., `── input · 2 queued ──`). Pressing `↑` in an empty input box recalls the last queued message for editing. `[docs/en/reference/keyboard.md:94-96]`

Sources: `[docs/en/guides/interaction.md:84-91]`, `[docs/en/reference/keyboard.md:88-97]`

---

## Clipboard and Media — `Ctrl-V`

`Ctrl-V` handles pasting content into the input buffer. Behavior depends on the data type and model capabilities:

1. **Images**: Pasted images are cached to disk and displayed as an `[image:xxx.png,WxH]` placeholder in the input box, provided the model supports `image_in`. `[docs/en/reference/keyboard.md:79-79]`
2. **Video/Files**: Pasted video file paths are inserted as text into the input box, requiring `video_in` capability. `[docs/en/reference/keyboard.md:80-80]`
3. **Large Text**: In agent mode, text exceeding 1000 characters or 15 lines is automatically collapsed into a `[Pasted text #n]` placeholder to keep the UI clean; it expands upon submission. `[docs/en/reference/keyboard.md:78-78]`

### Diagram: Clipboard Processing Logic (Code Entity Space Bridge)

```mermaid
flowchart TD
    subgraph "CodeEntitySpace" ["Code Entity Space"]
        PasteHandler["Ctrl-V Event Handler"]
        CacheImg["Disk Image Cache"]
        TextCollapse["Placeholder Collapser"]
    end

    subgraph "NaturalLanguageSpace" ["Natural Language / UI Space"]
        Start["Paste Content"] --> Check{"Data Type?"}
        Check -- "Image" --> Cap{"Model has 'image_in'?"}
        Cap -- "Yes" --> CacheImg --> Placeholder["Insert [image:...]"]
        Cap -- "No" --> Fallback["Standard Text Paste"]
        
        Check -- "Video" --> VideoCap{"Model has 'video_in'?"}
        VideoCap -- "Yes" --> InsertPath["Insert File Path Text"]
        
        Check -- "Text" --> Threshold{">1000 chars or\n>15 lines?"}
        Threshold -- "Yes" --> TextCollapse --> Placeholderize["[Pasted text #n]"]
        Threshold -- "No" --> InsertText["Insert Plain Text"]
    end
```

Sources: `[docs/en/reference/keyboard.md:74-85]`, `[docs/en/guides/interaction.md:131-138]`

---

## External Editor — `Ctrl-O`

Pressing `Ctrl-O` opens the current prompt buffer in an external editor. `[docs/en/reference/keyboard.md:46-46]`
- **Expansion**: Placeholders like `[Pasted text #n]` are automatically expanded to their original text before the editor opens. `[docs/en/reference/keyboard.md:57-57]`
- **Refolding**: After saving and exiting, unmodified portions of the expanded text are re-collapsed into placeholders. `[docs/en/reference/keyboard.md:57-57]`
- **Resolution Priority**: `/editor` command configuration > `$VISUAL` > `$EDITOR` > auto-detection (`code --wait` > `vim` > `vi` > `nano`). `[docs/en/reference/keyboard.md:48-53]`

Sources: `[docs/en/reference/keyboard.md:47-60]`, `[docs/en/guides/interaction.md:135-135]`

---

## Visualization Panel Interaction

When the agent executes tools requiring user confirmation or structured feedback, raw key events are intercepted by `KeyboardListener` and processed by visualization state machines like `QuestionRequestPanel` (`src/kimi_cli/ui/shell/visualize.py`). `[src/kimi_cli/ui/shell/keyboard.py:13-30]`, `[tests/ui_and_conv/test_question_panel.py:1-9]`

### Approval Panels (`Ctrl-E`, `1-4`)
Used for gating dangerous tool operations (e.g., `Shell`, `WriteFile`, `ExitPlanMode`).
- **`Ctrl-E`**: Opens a fullscreen pager to view full content for truncated shell commands, diffs, or plans. `[docs/en/reference/keyboard.md:100-104]`
- **`1-3`**: Directly selects and submits approval options (Allow, Allow for Session, Reject). `[docs/en/reference/keyboard.md:106-108]`
- **`4`**: Enters feedback mode to specify a rejection reason. `[docs/en/reference/keyboard.md:108-108]`

### Question Panels (`AskUserQuestion`)
The `QuestionRequestPanel` manages multi-question navigation and selection state. `[tests/ui_and_conv/test_question_panel.py:1-11]`
- **`1-5`**: Selects option by number (auto-submits for single-select; toggles for multi-select). `[docs/en/reference/keyboard.md:118-118]`
- **`Space`**: Toggles multi-select options. `[docs/en/reference/keyboard.md:119-119]`
- **`Tab` / Arrows**: Navigates between questions in multi-question tab mode. `[docs/en/reference/keyboard.md:117-117]`
- **`Other` Option**: Selecting "Other" prompts for custom text input. The state machine tracks selection status via `should_prompt_other_input()` even if the cursor moves elsewhere. `[tests/ui_and_conv/test_question_panel.py:70-87]`, `[tests/ui_and_conv/test_question_panel.py:175-207]`

### Diagram: Question Panel Interaction Flow

```mermaid
graph TD
    QRP["QuestionRequestPanel"]
    QRP -- "receives" --> KE["KeyEvent (UP, DOWN, NUM_1, SPACE, etc.)"]
    KE -- "UP/DOWN" --> Navigate["Navigate Options"]
    KE -- "LEFT/RIGHT/TAB" --> Switch["Switch Question Tabs"]
    KE -- "NUM_1-5" --> Select["Select Option by Number"]
    KE -- "SPACE" --> Toggle["Toggle Multi-Select Option"]
    KE -- "ENTER" --> Confirm["Confirm Selection"]
    KE -- "ESCAPE" --> Skip["Skip Question"]

    Select -- "if 'Other' selected" --> PromptOther["Prompt for 'Other' text input"]
    Confirm -- "all answered" --> SubmitAnswers["Submit Answers to Agent"]
    Confirm -- "more questions" --> NextQ["Advance to Next Question"]

    subgraph "QuestionState"
        CurrentItem["QuestionItem"]
        SelectedIndex["selectedIndex"]
        MultiSelected["multiSelected (Set)"]
        OtherText["otherText"]
        Answers["answers (Dict)"]
    end

    Navigate --> SelectedIndex
    Select --> SelectedIndex
    Toggle --> MultiSelected
    PromptOther --> OtherText
    SubmitAnswers --> Answers
```

Sources: `[src/kimi_cli/ui/shell/keyboard.py:13-204]`, `[docs/en/reference/keyboard.md:100-124]`, `[tests/ui_and_conv/test_question_panel.py:46-207]`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)

</details>



This page provides a high-level overview of `kimi-cli`'s internal architecture, component interactions, and design patterns. The codebase is organized into horizontal layers—User Interface, Orchestration, Agent, and Infrastructure—that communicate through well-defined protocols such as the `Wire` communication channel [src/kimi_cli/wire/__init__.py:18-65](). 

As a parent page, this document summarizes major subsystems and links to dedicated child pages for deep technical details.

Sources: [src/kimi_cli/app.py:120-146](), [src/kimi_cli/wire/__init__.py:18-65]()

---

## Layered Architecture and Component Interactions

The system separates presentation, orchestration, agent logic, and infrastructure into distinct layers. The UI layer interacts with agents exclusively through the `Soul` protocol [src/kimi_cli/soul/__init__.py:104-168](), while orchestration coordinates turn execution and IPC via `run_soul()` [src/kimi_cli/soul/__init__.py:179-213]() and the `Wire` protocol.

Title: "Component Dependency Graph"
```mermaid
graph TD
    cli_entry["kimi_cli.__main__:main"]
    
    cli_entry --> Shell["Shell<br/>(kimi_cli.ui.shell)"]
    cli_entry --> Print["Print<br/>(kimi_cli.ui.print)"]
    cli_entry --> ACP["ACP<br/>(kimi_cli.ui.acp)"]

    Shell --> KimiCLI_create["KimiCLI.create()"]
    Print --> KimiCLI_create["KimiCLI.create()"]
    ACP --> KimiCLI_create["KimiCLI.create()"]

    KimiCLI_create --> Runtime_init["Runtime"]
    KimiCLI_create --> load_agent["load_agent()"]
    KimiCLI_create --> Context["Context<br/>(context.jsonl)"]

    Runtime_init --> Config["Config<br/>(config.toml)"]
    Runtime_init --> OAuthManager["OAuthManager"]
    Runtime_init --> Session["Session"]

    load_agent --> Agent["Agent<br/>(dataclass)"]
    Agent --> KimiToolset["KimiToolset"]

    Shell --> run_soul["run_soul()"]
    Print --> run_soul["run_soul()"]
    ACP --> run_soul["run_soul()"]

    run_soul --> Wire_init["Wire(file_backend)"]
    run_soul --> KimiSoul_run["KimiSoul.run()"]

    KimiSoul_run --> _turn["_turn()"]
    _turn --> _agent_loop["_agent_loop()"]
    _agent_loop --> _step["_step()"]
    _step --> llm_generate["llm.chat_provider.generate()"]
    _step --> tool_execute["CallableTool2.__call__()"]

    Wire_init --> WireSoulSide["WireSoulSide"]
    Wire_init --> WireUISide["WireUISide"]
    Wire_init --> WireFile["WireFile<br/>(wire.jsonl)"]
```

Sources: [src/kimi_cli/app.py:120-146](), [src/kimi_cli/soul/__init__.py:104-168](), [src/kimi_cli/soul/kimisoul.py:159-172](), [src/kimi_cli/ui/shell/__init__.py:184-193]()

---

## Subsystem Mapping: Natural Language to Code Entities

To bridge conceptual modules with concrete implementation classes, the mapping between user-facing abstractions and code identifiers is structured as follows:

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UI["User Interface Mode"]
        AgentCore["Agent Execution Loop"]
        LLMProvider["LLM Integration"]
        SessionStore["Session & Context"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        ShellClass["kimi_cli.ui.shell.Shell"]
        KimiSoulClass["kimi_cli.soul.kimisoul.KimiSoul"]
        KosongProvider["kosong.ChatProvider"]
        SessionClass["kimi_cli.session.Session"]
    end
    UI --> ShellClass
    AgentCore --> KimiSoulClass
    LLMProvider --> KosongProvider
    SessionStore --> SessionClass
```

Sources: [src/kimi_cli/ui/shell/__init__.py:184-193](), [src/kimi_cli/soul/kimisoul.py:1-205](), [src/kimi_cli/app.py:120-146](), [src/kimi_cli/session/__init__.py]()

---

## Core Subsystems Overview

Below is a summary of the core subsystems that comprise `kimi-cli`. For deep technical dives, follow the links to each child page.

### 3.1. Application Lifecycle and Entry Points
System initialization is orchestrated by `KimiCLI.create()`, which configures session state, runtime dependencies, logging, and background worker tasks [src/kimi_cli/app.py:120-146](). Depending on the invocation target, execution branches into different frontends such as interactive shells, print scripts, ACP servers, or stdio-based wire protocols.

For details, see [Application Lifecycle and Entry Points](#3.1).
Sources: [src/kimi_cli/app.py:120-146]()

### 3.2. KimiSoul and Agent Execution Loop
The agent engine (`KimiSoul`) manages turns, steps, and tool execution pipelines through methods like `_turn`, `_agent_loop`, and `_step`. It handles error recovery, rate limiting, and control flow alterations such as the `BackToTheFuture` exception for time travel and background task coordination [src/kimi_cli/soul/kimisoul.py:1-205]().

For details, see [KimiSoul and Agent Execution Loop](#3.2).
Sources: [src/kimi_cli/soul/kimisoul.py:1-205]()

### 3.3. Runtime and Dependency Injection
The `Runtime` container encapsulates all shared services required by the agent and its tools—including configuration, OAuth managers, language model providers, active sessions, approval controllers, labor markets, environment details, and skills [src/kimi_cli/soul/agent.py:171-175](). Dynamic injections adjust states like Plan Mode or AFK dynamically during tool execution.

For details, see [Runtime and Dependency Injection](#3.3).
Sources: [src/kimi_cli/soul/agent.py:171-175]()

### 3.4. Wire Communication Protocol
The `Wire` subsystem provides an in-process single-producer multi-consumer channel separating soul execution from user interfaces [src/kimi_cli/wire/__init__.py:18-65](). It handles message batching, merging, and recording to `wire.jsonl` files [src/kimi_cli/wire/__init__.py:130-148](), enabling robust history replay [src/kimi_cli/ui/shell/replay.py:45-53]() and decoupled UI architectures.

For details, see [Wire Communication Protocol](#3.4).
Sources: [src/kimi_cli/wire/__init__.py:18-65](), [src/kimi_cli/wire/__init__.py:130-148](), [src/kimi_cli/ui/shell/replay.py:45-53]()

### 3.5. LLM Integration and Provider System
LLM interactions are abstracted via the `kosong` package and the `ChatProvider` protocol. `create_llm()` instantiates and configures providers supporting OpenAI, Anthropic, Google GenAI, and Kimi native endpoints with unified error classification and retry handling [src/kimi_cli/soul/kimisoul.py:114-173]().

For details, see [LLM Integration and Provider System](#3.5).
Sources: [src/kimi_cli/soul/kimisoul.py:114-173]()

### 3.6. Telemetry and Logging
The telemetry subsystem tracks API errors, latency, token usage, and crash reporting. Logging is structured around a lazy initialization wrapper [src/kimi_cli/__init__.py:6-29]() that integrates with Loguru and redirects process-level stderr safely during CLI operations [src/kimi_cli/app.py:53-75]().

For details, see [Telemetry and Logging](#3.6).
Sources: [src/kimi_cli/__init__.py:6-29](), [src/kimi_cli/app.py:53-75]()

---

# Page: Application Lifecycle and Entry Points

# Application Lifecycle and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/sessions.md](docs/en/guides/sessions.md)
- [docs/en/reference/kimi-command.md](docs/en/reference/kimi-command.md)
- [docs/zh/guides/sessions.md](docs/zh/guides/sessions.md)
- [docs/zh/reference/kimi-command.md](docs/zh/reference/kimi-command.md)
- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/cli/__init__.py](src/kimi_cli/cli/__init__.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)

</details>



## Purpose and Scope

This page documents the initialization sequence and application lifecycle of the Kimi Code CLI codebase. It details how the `KimiCLI.create()` factory method initializes the system, the central role of the `Runtime` and session state, and the execution mechanics of the four primary UI modes (`run_shell`, `run_print`, `run_wire_stdio`, and `run_acp`). For details on the agent execution loop following startup, see [KimiSoul and Agent Execution Loop](3.2).

Sources: [src/kimi_cli/app.py:120-146]()

---

## Command-Line Entry Points and Routing

The CLI is driven by the `typer` framework [src/kimi_cli/cli/__init__.py:40-48](). The top-level callback function `kimi()` handles global flags and configuration, routing execution either to subcommand handlers (`kimi web`, `kimi acp`, `kimi vis`, etc.) or defaulting to the interactive shell and other direct execution modes based on arguments like `--wire`, `--print`, or `--prompt` [src/kimi_cli/cli/__init__.py:77-240]().

**CLI Command Routing to Code Entities:**

```mermaid
graph TD
    EntryPoint["__main__.py:main()"] --> TyperCLI["cli/__init__.py:cli()"]
    
    TyperCLI -->|Defaulting| ShellMode["app.py:KimiCLI.create()"]
    TyperCLI -->|--wire flag| WireMode["app.py:KimiCLI.create()"]
    TyperCLI -->|--print flag| PrintMode["app.py:KimiCLI.create()"]
    TyperCLI -->|--acp flag| ACPMode["app.py:KimiCLI.create()"]
    
    TyperCLI -->|kimi web| WebWorker["web/runner/worker.py:run_worker()"]
    TyperCLI -->|kimi acp| ACPCommand["ui/acp/__init__.py:run_acp()"]
    
    ShellMode --> RunShell["KimiCLI.run_shell()"]
    WireMode --> RunWire["KimiCLI.run_wire_stdio()"]
    PrintMode --> RunPrint["KimiCLI.run_print()"]
    ACPMode --> RunACP["KimiCLI.run_acp()"]
    WebWorker --> WireMode
```
Sources: [src/kimi_cli/__main__.py:12-32](), [src/kimi_cli/cli/__init__.py:40-240](), [src/kimi_cli/app.py:120-146]()

---

## The `KimiCLI.create()` Factory Method

The static method `KimiCLI.create()` [src/kimi_cli/app.py:120-146]() acts as the single choke point for initializing all system dependencies. It coordinates configuration loading, LLM provider setup, workspace scanning, and soul assembly.

**Component Initialization Sequence in KimiCLI.create():**

```mermaid
sequenceDiagram
    participant Caller
    participant KimiCLI as "app.py:KimiCLI.create()"
    participant Config as "config.py:load_config()"
    participant LLM as "llm.py:create_llm()"
    participant Runtime as "soul/agent.py:Runtime.create()"
    participant Agent as "soul/agent.py:load_agent()"
    participant Context as "soul/context.py:Context"
    participant Soul as "soul/kimisoul.py:KimiSoul"

    Caller->>KimiCLI: create(session, ...)
    KimiCLI->>Config: load_config(config)
    KimiCLI->>LLM: create_llm(provider, model_name, ...)
    LLM-->>KimiCLI: LLM instance
    KimiCLI->>Runtime: create(config, oauth, llm, session, ...)
    KimiCLI->>Agent: load_agent(agent_file, runtime, ...)
    KimiCLI->>Context: Context(session.context_file)
    KimiCLI->>Context: restore()
    KimiCLI->>Soul: KimiSoul(agent, context)
    KimiCLI-->>Caller: KimiCLI instance
```
Sources: [src/kimi_cli/app.py:120-146](), [src/kimi_cli/config.py:1-30](), [src/kimi_cli/llm/__init__.py:1-50](), [src/kimi_cli/soul/agent.py:27-100]()

### Initialization Phases and Startup Progress

During `KimiCLI.create()`, optional progress reporting hooks via `startup_progress` notify the UI layer of four distinct bootstrap phases [tests/core/test_startup_progress.py:67-118]():
1. **Loading configuration**: Resolving files, TOML/JSON strings, and environment overrides [src/kimi_cli/app.py:21-23]().
2. **Scanning workspace**: Initializing working directories and `KaosPath` resolution.
3. **Loading agent**: Parsing agent specifications via `load_agent()` [src/kimi_cli/soul/agent.py:27-50]().
4. **Restoring conversation**: Loading `context.jsonl` history and calling `Context.restore()` [tests/core/test_startup_progress.py:67-118]().

Additionally, `_cleanup_stale_foreground_subagents()` executes during startup to scan the subagent store and transition any orphaned `running_foreground` instances from crashed previous runs into a `failed` state [src/kimi_cli/app.py:102-118]().

Sources: [src/kimi_cli/app.py:21-118](), [tests/core/test_startup_progress.py:67-118]()

---

## Execution Modes

Once `KimiCLI.create()` returns an instantiated application object, control passes to one of the execution methods corresponding to the chosen UI mode.

### 1. Shell Mode (`run_shell`)

Invoked via `KimiCLI.run_shell()`, this starts the interactive terminal REPL managed by the `Shell` class [src/kimi_cli/ui/shell/__init__.py:184-196]().
- **Prompt Handling**: Uses `CustomPromptSession` for user prompt capture, supporting slash command completions and multiline editing [src/kimi_cli/ui/shell/prompt.py:18-43]().
- **Background Completion Watcher**: `_BackgroundCompletionWatcher` monitors background task queues while the agent is idle, automatically triggering a soul step upon task completion if new notifications exist [src/kimi_cli/ui/shell/__init__.py:84-173]().
- **Replay**: Restores visual conversation state using `replay_recent_history()` reading from `wire.jsonl` [src/kimi_cli/ui/shell/replay.py:45-53]().

Sources: [src/kimi_cli/ui/shell/__init__.py:84-196](), [src/kimi_cli/ui/shell/prompt.py:18-43](), [src/kimi_cli/ui/shell/replay.py:45-53]()

### 2. Print Mode (`run_print`)

Invoked via `KimiCLI.run_print()`, this executes non-interactive queries for shell scripts or piping [src/kimi_cli/ui/print/__init__.py:36-61]().
- **Input/Output Formats**: Supports `text` and `stream-json` (JSONL) output streams [src/kimi_cli/ui/print/__init__.py:51-53]().
- **AFK Mode Enforcement**: Automatically applies `runtime_afk` overrides to ensure tool calls and questions do not block on terminal user input [src/kimi_cli/app.py:132-161]().

Sources: [src/kimi_cli/app.py:132-161](), [src/kimi_cli/ui/print/__init__.py:36-61]()

### 3. Wire Mode (`run_wire_stdio`)

Invoked via `KimiCLI.run_wire_stdio()`, this operates an IPC channel over standard input/output using the `Wire` serialization format [src/kimi_cli/wire/__init__.py:18-21]().
- **Worker Integration**: Utilized by the Web UI backend (`kimi_cli.web.runner.worker`) to spawn isolated session runner subprocesses communicating via JSON-RPC/Wire protocols [src/kimi_cli/web/runner/worker.py:25-66]().

Sources: [src/kimi_cli/wire/__init__.py:18-21](), [src/kimi_cli/web/runner/worker.py:25-66]()

### 4. ACP Mode (`run_acp`)

Invoked via `KimiCLI.run_acp()`, this exposes an Agent Client Protocol server over stdio for direct IDE integrations (such as Zed or JetBrains) [src/kimi_cli/ui/acp/__init__.py:90-99]().

Sources: [src/kimi_cli/ui/acp/__init__.py:90-99]()

---

## Logging Subsystem and Stderr Management

The application initializes its global logging system via `enable_logging()` using the `loguru` library [src/kimi_cli/app.py:53-74]().
- **Session ID Patching**: A log record patcher (`_patch_session_id`) queries the active session context variable and injects the current session ID (`sid`) into log records [src/kimi_cli/app.py:42-51]().
- **Stderr Redirection**: `redirect_stderr_to_logger()` swaps process-level file descriptor `2` (`stderr`) to capture third-party library error emissions directly into `~/.kimi/logs/kimi.log` [src/kimi_cli/app.py:53-74](). User-facing fatal errors bypass redirection via `_write_original_stderr()` [src/kimi_cli/app.py:77-91]().

Sources: [src/kimi_cli/app.py:42-91]()

---

# Page: KimiSoul and Agent Execution Loop

# KimiSoul and Agent Execution Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/approval_runtime/runtime.py](src/kimi_cli/approval_runtime/runtime.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)
- [tests/acp/test_session_notifications.py](tests/acp/test_session_notifications.py)
- [tests/core/test_approval_runtime.py](tests/core/test_approval_runtime.py)
- [tests/core/test_kimisoul_ralph_loop.py](tests/core/test_kimisoul_ralph_loop.py)
- [tests/core/test_kimisoul_retry_recovery.py](tests/core/test_kimisoul_retry_recovery.py)
- [tests/core/test_kimisoul_steer.py](tests/core/test_kimisoul_steer.py)
- [tests/core/test_notifications.py](tests/core/test_notifications.py)

</details>



## Purpose and Scope

This document describes the `KimiSoul` class and its agent execution loop, which forms the core intelligence layer of Kimi CLI. The `KimiSoul` orchestrates LLM interactions, tool execution, context management, and advanced control flow features like steers and the `BackToTheFuture` exception for time travel.

For information about:
- Agent specification and loading, see [5.2 Agent Loading and Initialization]()
- Tool system architecture, see [6.1 Tool Architecture and Execution]()
- Context persistence and compaction, see [7.3 Context Compaction]()
- Wire protocol for UI communication, see [3.4 Wire Communication Protocol]()

Sources: [src/kimi_cli/soul/kimisoul.py:1-100](), [src/kimi_cli/soul/__init__.py:29-43]()

---

## KimiSoul Architecture

The `KimiSoul` class implements the `Soul` protocol and coordinates the agent's interaction with the LLM, tools, context, and user [src/kimi_cli/soul/kimisoul.py:1-100](). It maintains state for plan mode, dynamic injections (such as `PlanModeInjectionProvider` and `AfkModeInjectionProvider`), and manages background notification flows.

### Natural Language to Code Entity Mapping

The following table and diagram bridge the conceptual agent loop with specific classes and methods in the codebase.

| Natural Language Concept | Code Entity Space (Class/Method/File) |
|:--- |:--- |
| **Agent Soul** | `KimiSoul` in [src/kimi_cli/soul/kimisoul.py:1-100]() |
| **Execution Loop** | `_agent_loop()` in [src/kimi_cli/soul/kimisoul.py:1-100]() |
| **Single Thought Step** | `_step()` in [src/kimi_cli/soul/kimisoul.py:1-100]() |
| **User Interaction Turn** | `_turn()` in [src/kimi_cli/soul/kimisoul.py:1-100]() |
| **LLM Interface** | `kosong.step` called in [src/kimi_cli/soul/kimisoul.py:1-100]() |
| **Communication Bus** | `Wire` in [src/kimi_cli/wire/__init__.py:1-56]() |

Sources: [src/kimi_cli/soul/kimisoul.py:1-100](), [src/kimi_cli/wire/__init__.py:1-56]()

### Core Components Diagram

```mermaid
graph TB
    subgraph KimiSoul_Core
        KimiSoul["KimiSoul"]
        Agent["Agent"]
        Runtime["Runtime"]
        Context["Context"]
    end
    
    subgraph Execution_Components
        run["run()"]
        turn["_turn()"]
        agent_loop["_agent_loop()"]
        step["_step()"]
    end
    
    subgraph Special_Systems
        SteerQueue["_steer_queue"]
        Approval["ApprovalRuntime"]
        Compaction["SimpleCompaction"]
        DenwaRenji["DenwaRenji"]
    end
    
    subgraph Wire_Communication
        wire_send["wire_send()"]
        Wire["Wire"]
    end
    
    KimiSoul --> Agent
    KimiSoul --> Runtime
    KimiSoul --> Context
    KimiSoul --> SteerQueue
    KimiSoul --> DenwaRenji
    
    run --> turn
    turn --> agent_loop
    agent_loop --> step
    step --> agent_loop
    
    agent_loop --> SteerQueue
    step --> Approval
    agent_loop --> Compaction
    
    run --> wire_send
    turn --> wire_send
    agent_loop --> wire_send
    step --> wire_send
    
    wire_send --> Wire
```

Sources: [src/kimi_cli/soul/kimisoul.py:1-100](), [src/kimi_cli/wire/__init__.py:1-56]()

---

## Execution Flow Overview

The execution flow begins when a user sends input and continues through multiple steps until the agent completes its response or hits a limit.

```mermaid
stateDiagram-v2
    [*] --> run
    
    run --> SlashCommand: "slash command detected"
    SlashCommand --> [*]: "command executed"
    
    run --> _turn: "natural language input"
    
    state _turn {
        [*] --> CheckLLM: "validate LLM"
        CheckLLM --> AppendMessage: "LLM OK"
        AppendMessage --> _agent_loop: "message appended"
    }
    
    state _agent_loop {
        [*] --> CheckMCP: "load MCP tools"
        CheckMCP --> StepLoop: "MCP ready"
        
        state StepLoop {
            [*] --> CheckMaxSteps
            CheckMaxSteps --> CompactionCheck: "steps OK"
            CheckMaxSteps --> [*]: "MaxStepsReached"
            
            CompactionCheck --> Compaction: "context full"
            CompactionCheck --> _step: "context OK"
            Compaction --> _step
            
            _step --> ProcessResults: "LLM responded"
            ProcessResults --> CheckSteers: "results processed"
            
            CheckSteers --> [*]: "no tool calls + no steers"
            CheckSteers --> StepLoop: "steers injected"
            ProcessResults --> StepLoop: "more tool calls"
        }
    }
    
    _agent_loop --> [*]: "turn complete"
```

Sources: [src/kimi_cli/soul/kimisoul.py:1-100]()

---

## Turn Execution: `run()` and `_turn()`

### `run()` Method
The `run()` method handles initial processing of user input. It manages OAuth token refreshes, emits the `TurnBegin` wire message, and checks for slash commands before delegating to `_turn()`.

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Refresh OAuth tokens | [src/kimi_cli/soul/kimisoul.py:1-100]() |
| 2 | Send `TurnBegin` event | [src/kimi_cli/soul/kimisoul.py:1-100]() |
| 3 | Parse slash command | [src/kimi_cli/soul/kimisoul.py:1-100]() |
| 4 | Execute command or call `_turn()` | [src/kimi_cli/soul/kimisoul.py:1-100]() |
| 5 | Send `TurnEnd` event | [src/kimi_cli/soul/kimisoul.py:1-100]() |

### `_turn()` Method
The `_turn()` method validates that an LLM is configured and supports required capabilities like image input if the user message contains media. It then checkpoints the context via `_checkpoint()` and enters the agent loop.

Sources: [src/kimi_cli/soul/kimisoul.py:1-100]()

---

## Agent Loop: `_agent_loop()`

The `_agent_loop()` is the heart of the agent's autonomy. It manages MCP tool loading, starts background tasks for approval piping, and repeatedly executes steps until completion.

### Ralph Loop Iteration
The loop supports "Ralph" iterations (automated loop replays) where the same prompt is fed repeatedly if the LLM emits a `<choice>CONTINUE</choice>` tag. The loop terminates when a `<choice>STOP</choice>` tag is encountered or the iteration limit (`max_ralph_iterations`) is reached.

### Loop Structure Diagram

```mermaid
graph TD
    Start["_agent_loop"] --> ClearSteers["Clear stale steers"]
    ClearSteers --> LoadMCP["Wait for MCP tools"]
    LoadMCP --> StartApprovalTask["Start approval piping task"]
    
    StartApprovalTask --> LoopCheck{"step_no <= max_steps"}
    LoopCheck -->|No| MaxStepsError["Raise MaxStepsReached"]
    
    LoopCheck -->|Yes| SendStepBegin["Send StepBegin event"]
    SendStepBegin --> CompactionCheck{"Context too large"}
    
    CompactionCheck -->|Yes| Compact["compact_context"]
    CompactionCheck -->|No| Checkpoint["Create checkpoint"]
    Compact --> Checkpoint
    
    Checkpoint --> CallStep["_step"]
    CallStep --> CatchDMail{"BackToTheFuture"}
    
    CatchDMail -->|Yes| RevertContext["Revert to checkpoint"]
    RevertContext --> InjectDMail["Inject D-Mail message"]
    InjectDMail --> ConsumeSteers2["Consume pending steers"]
    ConsumeSteers2 --> LoopCheck
    
    CatchDMail -->|No| ConsumeSteers["Consume pending steers"]
    ConsumeSteers --> CheckOutcome{"StepOutcome"}
    
    CheckOutcome -->|no_tool_calls_no_steers| Return["Return TurnOutcome"]
    CheckOutcome -->|no_tool_calls_steers| LoopCheck
    CheckOutcome -->|tool_rejected| LoopCheck
    CheckOutcome -->|more_tools| LoopCheck
```

Sources: [src/kimi_cli/soul/kimisoul.py:1-100]()

---

## Step Execution: `_step()`

The `_step()` method executes a single LLM inference call via the `kosong` framework, processes streaming content, and handles tool execution results.

### Step Sequence Diagram

```mermaid
sequenceDiagram
    participant AL as _agent_loop
    participant ST as _step
    participant KS as kosong.step
    participant LLM as ChatProvider
    participant TR as ToolResults
    participant CTX as Context
    
    AL->>ST: "Call _step"
    ST->>KS: "kosong.step"
    
    loop Retry Logic
        KS->>LLM: "LLM API call"
        LLM-->>KS: "StepResult"
    end
    
    KS-->>ST: "StepResult"
    ST->>ST: "Update token usage"
    
    ST->>TR: "Wait for tool_results"
    TR-->>ST: "List[ToolResult]"
    
    ST->>CTX: "Append assistant message"
    ST->>CTX: "Append tool messages"
    
    alt Tool Rejected
        ST-->>AL: "Tool rejected outcome"
    else D-Mail Pending
        ST->>ST: "Raise BackToTheFuture"
    else No Tool Calls
        ST-->>AL: "No tool calls outcome"
    else Has Tool Calls
        ST-->>AL: "Continue loop"
    end
```

### Retry and Recovery
Step execution is wrapped in a retry mechanism using `tenacity`. It handles retryable errors like `APIConnectionError` and `APITimeoutError` with exponential backoff. If a step fails mid-stream, the system can attempt to recover by retrying the call [tests/core/test_kimisoul_retry_recovery.py:73-82]().

Sources: [src/kimi_cli/soul/kimisoul.py:1-100](), [tests/core/test_kimisoul_retry_recovery.py:73-82]()

---

## Control Flow: Steer and D-Mail

### Steer (User Interruption)
The `steer()` method allows the user to inject input while the agent is still running. These inputs are queued in `_steer_queue`. Pending steers are consumed between steps in the `_agent_loop` via `_consume_pending_steers()`, which appends the input to the history and emits a `SteerInput` wire event.

### BackToTheFuture (Time Travel)
The `BackToTheFuture` exception is used to implement the D-Mail tool's "time travel" capability. When the agent uses the `SendDMail` tool:
1. `_step()` detects the D-Mail tool call and raises `BackToTheFuture`.
2. `_agent_loop()` catches the exception.
3. The context is reverted to a previous checkpoint via `revert_to()`.
4. A system message containing the D-Mail content is injected into the history.
5. The loop restarts from that point in time.

Sources: [src/kimi_cli/soul/kimisoul.py:1-100]()

---

## Side Questions (`/btw`)

The `/btw` command allows users to ask the agent a quick question without adding it to the permanent conversation history. 

### Execution Mechanism
1. **Context Construction**: It builds a temporary context using the main agent's system prompt and normalized history.
2. **DenyAllToolset**: It uses a special toolset (`_DenyAllToolset`) that advertises the agent's tools (to maintain prompt cache hits) but rejects any tool call attempt.
3. **Turn Limit**: It runs for a maximum of 2 turns. If the LLM tries to call a tool on the first turn, it receives a rejection and is given a second chance to answer with text.

Sources: [src/kimi_cli/soul/kimisoul.py:1-100]()

---

## Integration with run_soul()

The `run_soul()` function connects a `Soul` implementation to a UI by managing the `Wire` communication channel. It initializes the `Wire` and sets it as the context-local communication bus for the duration of the run.

```mermaid
graph TB
    RunSoul["run_soul"] --> CreateWire["Create Wire instance"]
    CreateWire --> SetContext["Set context-local Wire"]
    
    SetContext --> StartUI["Start ui_loop_fn task"]
    SetContext --> StartSoul["Start soul.run task"]
    
    StartUI --> UILoop["UI consumes Wire messages"]
    StartSoul --> SoulExec["Soul execution loop"]
    
    SoulExec -->|"wire_send"| Wire["Wire queue"]
    Wire --> UILoop
```

Sources: [src/kimi_cli/soul/__init__.py:1-222](), [src/kimi_cli/soul/kimisoul.py:1-100]()

---

# Page: Runtime and Dependency Injection

# Runtime and Exercise / Dependency Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/soul/dynamic_injection.py](src/kimi_cli/soul/dynamic_injection.py)
- [src/kimi_cli/soul/dynamic_injections/__init__.py](src/kimi_cli/soul/dynamic_injections/__init__.py)
- [src/kimi_cli/soul/dynamic_injections/afk_mode.py](src/kimi_cli/soul/dynamic_injections/afk_mode.py)
- [src/kimi_cli/soul/dynamic_injections/plan_mode.py](src/kimi_cli/soul/dynamic_injections/plan_mode.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_afk_injection.py](tests/core/test_afk_injection.py)
- [tests/core/test_normalize_history.py](tests/core/test_normalize_history.py)
- [tests/core/test_plan_mode.py](tests/core/test_plan_mode.py)
- [tests/core/test_plan_mode_injection_provider.py](tests/core/test_plan_mode_injection_provider.py)
- [tests/core/test_plan_mode_reminder.py](tests/core/test_plan_mode_reminder.py)

</details>



## Purpose and Scope

This page documents the `Runtime` object—the central dependency container passed through the agent and tool layer—and the mechanism by which dependencies are injected into tools at load time, alongside dynamic prompt injections and subagent cloning semantics.

For how configuration fields feed into `Runtime`, see [Configuration (9.1)](). For approval gating, see [Approval System (8.1)](). For session lifecycles, see [Session Lifecycle (7.1)](). For LLM initialization, see [LLM Integration and Provider System (3.5)]().

Sources: [src/kimi_cli/soul/agent.py:172-210](), [tests/conftest.py:167-210]()

---

## The `Runtime` Dataclass

`Runtime` is defined in [src/kimi_cli/soul/agent.py:172-210]() as a mutable dataclass (`@dataclass(slots=True, kw_only=True)`). It bundles shared infrastructure that agents and tools need, avoiding long explicit call chains.

| Field | Type | Purpose |
|---|---|---|
| `config` | `Config` | Full application configuration (models, providers, services, loop limits) [src/kimi_cli/soul/agent.py:175]() |
| `oauth` | `OAuthManager` | OAuth token refresh and credential management [src/kimi_cli/soul/agent.py:176]() |
| `llm` | `LLM \| None` | Active LLM provider/model; `None` when unauthenticated [src/kimi_cli/soul/agent.py:177]() |
| `session` | `Session` | Current session metadata (ID, work dir, context file, state) [src/kimi_cli/soul/agent.py:178]() |
| `builtin_args` | `BuiltinSystemPromptArgs` | Template variables injected into the system prompt [src/kimi_cli/soul/agent.py:179]() |
| `denwa_renji` | `DenwaRenji` | D-Mail time-travel message buffer (per-agent instance) [src/kimi_cli/soul/agent.py:180]() |
| `approval` | `Approval` | Tool approval gate; shared across parent and subagents [src/kimi_cli/soul/agent.py:181]() |
| `labor_market` | `LaborMarket` | Registry of fixed and dynamic subagents [src/kimi_cli/soul/agent.py:182]() |
| `environment` | `Environment` | Detected OS/shell information [src/kimi_cli/soul/agent.py:183]() |
| `notifications` | `NotificationManager` | Handles desktop and system notifications [src/kimi_cli/soul/agent.py:184]() |
| `background_tasks` | `BackgroundTaskManager` | Manages long-running tool tasks and their outputs [src/kimi_cli/soul/agent.py:185]() |
| `skills` | `dict[str, Skill]` | Discovered skills indexed by name [src/kimi_cli/soul/agent.py:188]() |
| `additional_dirs` | `list[KaosPath]` | Extra workspace directories added via `/add-dir` [src/kimi_cli/soul/agent.py:190]() |
| `role` | `Literal` | Identifies if agent is `root` or `subagent` [src/kimi_cli/soul/agent.py:193]() |

> Note: `llm` is mutable; the active model can change during a session (e.g. after `/login` or environment augmentation) [src/kimi_cli/soul/agent.py:177]().

Sources: [src/kimi_cli/soul/agent.py:172-210]()

---

## `Runtime.create` — The Factory

`Runtime.create` is the static async factory constructing a fully-initialized `Runtime` from top-level inputs.

### Runtime Creation Flow

```mermaid
flowchart TD
    A["KimiCLI.create"] --> B["Runtime.create"]
    B --> C["list_directory"]
    B --> D["load_agents_md"]
    B --> E["Environment.detect"]
    B --> F["resolve_skills_roots"]
    F --> G["discover_skills_from_roots"]
    G --> H["index_skills"]
    B --> I["Restore_additional_dirs"]
    B --> J["Compute_ApprovalState"]
    B --> K["Build_BuiltinSystemPromptArgs"]
    B --> L["Construct_Runtime"]
    L --> M["load_agent"]
```

Sources: [src/kimi_cli/soul/agent.py:212-320](), [tests/conftest.py:167-210]()

**Key behaviors during `Runtime.create`:**
- **Workdir Discovery**: The working directory is listed via `list_directory` [src/kimi_cli/soul/agent.py:221-278]() and stored in `builtin_args.KIMI_WORK_DIR_LS`.
- **Agent Docs**: `AGENTS.md` is loaded from the project root down to the work dir and stored in `builtin_args.KIMI_AGENTS_MD` [src/kimi_cli/soul/agent.py:87-168]() adhering to a 32KiB budget (`_AGENTS_MD_MAX_BYTES`) allocated leaf-first [src/kimi_cli/soul/agent.py:105-168]().
- **Skill Indexing**: Skills are discovered via `resolve_skills_roots` [src/kimi_cli/skill/__init__.py:184-190]() across layered roots (**Project > User > Extra > Built-in**) [src/kimi_cli/skill/__init__.py:199](), indexed, and formatted into `builtin_args.KIMI_SKILLS` [src/kimi_cli/soul/agent.py:227-245]().
- **Workspace Expansion**: `additional_dirs` are restored from `session.state.additional_dirs`, pruning stale entries [src/kimi_cli/soul/agent.py:248-265]().
- **Approval Logic**: Effective `yolo` merges the CLI flag with persisted `session.state.approval.yolo` [src/kimi_cli/soul/agent.py:282-294]().
- **Environment Detection**: `Environment.detect()` determines OS kind, architecture, and locates a compatible shell [src/kimi_cli/utils/environment.py:41-80](), [src/kimi_cli/utils/environment.py:88-131]().

Sources: [src/kimi_cli/soul/agent.py:212-320](), [src/kimi_cli/utils/environment.py:41-80]()

---

## `BuiltinSystemPromptArgs`

`BuiltinSystemPromptArgs` is a frozen dataclass defined in [src/kimi_cli/soul/agent.py:46-65]() carrying Jinja2 template variables for system prompt rendering.

| Variable | Content |
|---|---|
| `KIMI_NOW` | ISO-formatted current datetime |
| `KIMI_WORK_DIR` | Absolute path to working directory |
| `KIMI_WORK_DIR_LS` | Output of directory listing on working directory |
| `KIMI_AGENTS_MD` | Contents of `AGENTS.md` if present [src/kimi_cli/soul/agent.py:87-168]() |
| `KIMI_SKILLS` | Formatted list of discovered skills [src/kimi_cli/skill/__init__.py:27]() |
| `KIMI_ADDITIONAL_DIRS_INFO` | Formatted listing of additional workspace dirs |
| `KIMI_OS` | OS kind (e.g. Unix, Windows) from `Environment` |
| `KIMI_SHELL` | Shell name and path from `Environment` |

These are substituted into the system prompt via `JinjaEnvironment` with `asdict(builtin_args)` [src/kimi_cli/soul/agent.py:410-415]().

Sources: [src/kimi_cli/soul/agent.py:46-65](), [tests/conftest.py:98-109]()

---

## Dependency Injection into Tools

When an agent is loaded, it instantiates a `KimiToolset` [src/kimi_cli/soul/toolset.py:214-216]() extending `kosong.tooling.Toolset`.

### Tool Injection Flow

```mermaid
flowchart LR
    R["Runtime"] --> TD["dependencies_dict"]
    TD -->|"Runtime"| T1["Runtime"]
    TD -->|"Config"| T2["runtime_config"]
    TD -->|"Session"| T3["runtime_session"]
    TD -->|"Approval"| T4["runtime_approval"]
    TD -->|"LaborMarket"| T5["runtime_labor_market"]
    TD -->|"DenwaRenji"| T6["runtime_denwa_renji"]
    TD -->|"Environment"| T7["runtime_environment"]
    TD -->|"KimiToolset"| T8["KimiToolset"]
    TD --> IT["KimiToolset.load_tool"]
    IT --> INS["inspect_signature"]
    INS --> ARGS["resolve_positional_params"]
    ARGS --> OBJ["tool_cls_args"]
```

Sources: [src/kimi_cli/soul/toolset.py:214-216](), [tests/conftest.py:214-216]()

### Tool Dependency Resolution

1. The tool path string (e.g., `kimi_cli.tools.shell:Shell`) is imported to retrieve the class.
2. `inspect.signature(tool_cls)` reads constructor parameters.
3. Positional parameters are mapped to dependency annotations.
4. Each annotation is looked up in the `dependencies` map and instantiated as `tool_cls(*args)`.

Sources: [tests/conftest.py:39-45]()

---

## Subagent Runtime Cloning

Each agent holds its own `Runtime`. When spawning subagents, `Runtime` provides methods to clone new instances with distinct sharing semantics.

### Subagent Runtime Sharing Semantics

```mermaid
flowchart TD
    subgraph MainAgentRuntime
        MA_R["Runtime"]
    end

    subgraph FixedSubagentClone
        FS_config["config_shared"]
        FS_session["session_shared"]
        FS_approval["approval_share"]
        FS_denwa["DenwaRenji_NEW"]
        FS_labor["LaborMarket_NEW"]
    end

    subgraph DynamicSubagentClone
        DS_config["config_shared"]
        DS_session["session_shared"]
        DS_approval["approval_share"]
        DS_denwa["DenwaRenji_NEW"]
        DS_labor["labor_market_SHARED"]
    end

    MA_R --> FS_config
    MA_R --> DS_config
```

Sources: [src/kimi_cli/soul/agent.py:322-364]()

**Key distinctions:**

| Component | Fixed Subagent | Dynamic Subagent |
|---|---|---|
| `DenwaRenji` | New instance [src/kimi_cli/soul/agent.py:336]() | New instance [src/kimi_cli/soul/agent.py:353]() |
| `LaborMarket` | New instance (isolated) [src/kimi_cli/soul/agent.py:338]() | Shared with parent [src/kimi_cli/soul/agent.py:355]() |
| `approval` | `approval.share()` [src/kimi_cli/soul/agent.py:337]() | Same [src/kimi_cli/soul/agent.py:354]() |
| `additional_dirs` | Shared list reference [src/kimi_cli/soul/agent.py:343]() | Shared list reference [src/kimi_cli/soul/agent.py:360]() |

Sources: [src/kimi_cli/soul/agent.py:322-364]()

---

## Dynamic Injections

Dynamic injections insert system-level reminders into the LLM context before a turn, managed by `DynamicInjectionProvider` instances [src/kimi_cli/soul/dynamic_injection.py:24-38]().

### Dynamic Injection Flow

```mermaid
sequenceDiagram
    participant KimiSoul
    participant DynamicInjectionProvider
    participant LLM

    KimiSoul->>DynamicInjectionProvider: get_injections
    DynamicInjectionProvider-->>KimiSoul: list_DynamicInjection
    KimiSoul->>LLM: generate
```

Sources: [src/kimi_cli/soul/dynamic_injection.py:32-38]()

### Plan Mode Injections

The `PlanModeInjectionProvider` [src/kimi_cli/soul/dynamic_injections/plan_mode.py:19-99]() injects reminders during Plan Mode:
- **Throttling**: Every `_TURN_INTERVAL` (5) assistant turns [src/kimi_cli/soul/dynamic_injections/plan_mode.py:14]().
- **Full vs. Sparse**: Every `_FULL_EVERY_N` (5th) reminder is detailed; others are sparse [src/kimi_cli/soul/dynamic_injections/plan_mode.py:16]().
- **Re-entry**: Injected if activated with an existing plan file [src/kimi_cli/soul/dynamic_injections/plan_mode.py:53-58]().
- **Subagent Exclusion**: Restricted to root agent [src/kimi_cli/soul/dynamic_injections/plan_mode.py:39-41]().

Sources: [src/kimi_cli/soul/dynamic_injections/plan_mode.py:19-99](), [tests/core/test_plan_mode_injection_provider.py:39-112]()

### AFK Mode Injections

The `AfkModeInjectionProvider` [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-63]() injects guidance when AFK mode is active, notifying the agent that questions and approvals are automated. It resets on toggles or compaction [src/kimi_cli/soul/dynamic_injections/afk_mode.py:65-74]().

Sources: [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-74](), [tests/core/test_afk_injection.py:31-111]()

### History Normalization

`normalize_history` [src/kimi_cli/soul/dynamic_injection.py:58-84]() merges adjacent user messages holding dynamic injections, keeping tool call/result message pairs intact.

Sources: [src/kimi_cli/soul/dynamic_injection.py:58-84](), [tests/core/test_normalize_history.py:10-50]()

---

## Toolset Context and State

`KimiToolset` manages tool execution context, deduplication, and repeat call detection via `ContextVar` references across asynchronous boundaries [src/kimi_cli/soul/toolset.py:59-103]().

Sources: [src/kimi_cli/soul/toolset.py:59-103]()

---

## Test Fixture Construction

Unit tests construct `Runtime` directly via `tests/conftest.py` using mock fixtures mirroring production runtime creation [tests/conftest.py:167-210]().

Sources: [tests/conftest.py:167-210]()

---

# Page: Wire Communication Protocol

# Wire Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/wire-mode.md](docs/en/customization/wire-mode.md)
- [docs/zh/customization/wire-mode.md](docs/zh/customization/wire-mode.md)
- [src/kimi_cli/acp/session.py](src/kimi_cli/acp/session.py)
- [src/kimi_cli/web/runner/process.py](src/kimi_cli/web/runner/process.py)
- [src/kimi_cli/wire/jsonrpc.py](src/kimi_cli/wire/jsonrpc.py)
- [src/kimi_cli/wire/protocol.py](src/kimi_cli/wire/protocol.py)
- [src/kimi_cli/wire/server.py](src/kimi_cli/wire/server.py)
- [src/kimi_cli/wire/types.py](src/kimi_cli/wire/types.py)
- [tests/core/test_auth_error_handling.py](tests/core/test_auth_error_handling.py)
- [tests/core/test_wire_message.py](tests/core/test_wire_message.py)
- [tests/web/test_session_error_recovery.py](tests/web/test_session_error_recovery.py)
- [tests_e2e/test_wire_steer.py](tests_e2e/test_wire_steer.py)

</details>



This page documents the internal Wire pub/sub channel and the external JSON-RPC 2.0 Wire protocol in `kimi-cli`. These are two distinct architectural layers that share a common message type system.

- **Internal Wire channel** — an in-process asyncio single-producer multiple-consumer (SPMC) pub/sub channel that connects agent execution (`KimiSoul`) to UI consumers during a soul run. All UI modes (Shell, Print, Web, ACP) consume messages through this channel. [src/kimi_cli/acp/session.py:162-195]()
- **External Wire protocol** — a JSON-RPC 2.0 over-stdio protocol, exposed by `WireServer` when running `kimi --wire`, allowing external programs to drive the agent and receive events. [docs/en/customization/wire-mode.md:7-13](), [src/kimi_cli/wire/server.py:113-154]()

---

## Architecture Overview

The system uses a two-layer architecture where the agent core emits messages into an internal `Wire` instance, which is then optionally projected over a network or IPC boundary by a server implementation.

**Two-Layer Wire Architecture**

```mermaid
graph TD
    subgraph "Internal Layer (in-process)"
        KimiSoul["KimiSoul"]:::code -->|"wire_send(msg)"| WireSoulSide["WireSoulSide"]:::code
        WireSoulSide -->|"_raw_queue"| WireUISide_raw["WireUISide (raw)"]:::code
        WireSoulSide -->|"_merged_queue"| WireUISide_merged["WireUISide (merged)"]:::code
        WireSoulSide --> WireRecorder["WireRecorder"]:::code
        WireRecorder --> WireFile["WireFile"]:::code
    end

    subgraph "External Layer (stdio/websocket)"
        WireUISide_merged -->|"consumed by"| WireServer["WireServer"]:::code
        WireServer <-->|"JSON-RPC 2.0"| Client["External Client"]
        WireUISide_merged -->|"consumed by"| SessionProcess["SessionProcess"]:::code
        SessionProcess <-->|"JSON-RPC 2.0"| WebUI["Web Browser"]
    end

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/kimi_cli/wire/server.py:82-154](), [docs/en/customization/wire-mode.md:7-9](), [src/kimi_cli/acp/session.py:123-195]()

---

## Internal Wire Channel

The internal Wire channel decouples the agent's execution loop from various user interface implementations via an in-memory asyncio queue architecture.

### Class Roles

| Class | Role |
|-------|------|
| `Wire` | Container holding broadcast queues (`_raw_queue`, `_merged_queue`) and an optional event recorder. [src/kimi_cli/acp/session.py:123-136]() |
| `WireSoulSide` | Write end where `KimiSoul` pushes messages via `send(msg)`. Applies buffering and message merging. [src/kimi_cli/acp/session.py:162-195]() |
| `WireUISide` | Read end where UI components call `await receive()` to consume messages from the queue. [src/kimi_cli/wire/server.py:118-120]() |
| `WireFile` | Manages persistence of wire events to `wire.jsonl` within the session directory. [src/kimi_cli/wire/file.py:22]() |

### Message Merging

`WireSoulSide` applies a merge buffer to reduce update frequency for streaming text and tool calls:

- Consecutive `ContentPart` or `ToolCallPart` fragments of the same type are accumulated and combined in-place using `merge_in_place`. [src/kimi_cli/acp/session.py:162-195]()
- Non-mergeable messages flush the current buffer to the merged queue first to preserve strict chronological ordering. [src/kimi_cli/acp/session.py:162-195]()
- UI renderers typically consume from the **merged** queue for smooth display, while the **raw** queue records every individual emission for session logs and replaying. [src/kimi_cli/acp/session.py:162-195]()

Sources: [src/kimi_cli/acp/session.py:123-195](), [src/kimi_cli/wire/types.py:1-16]()

---

## External Wire Protocol (JSON-RPC 2.0)

The external-facing protocol is exposed over `stdio` by `WireServer` in `src/kimi_cli/wire/server.py`. It uses JSON-RPC 2.0 to provide structured communication for IDEs, custom web frontends, and test scripts. [src/kimi_cli/wire/server.py:113-154]()

**Protocol version** is currently `1.10`, with backwards compatibility for `1.1`. [src/kimi_cli/wire/protocol.py:1-2]()

### Inbound Methods (Client → Agent)

| Method | Description |
|--------|-------------|
| `initialize` | Handshake: negotiate `protocol_version`, register `external_tools`, subscribe to `hooks`, and declare client capabilities. [docs/en/customization/wire-mode.md:70-80]() |
| `prompt` | Submit `user_input` and start an agent turn. Blocks until the turn completes with a `PromptResult`. [docs/en/customization/wire-mode.md:189-210]() |
| `steer` | Inject follow-up input into an active turn to guide the next step without spawning a new turn. [docs/en/customization/wire-mode.md:275-285]() |
| `replay` | Re-emit messages from the session's `wire.jsonl` to reconstruct UI state. [docs/en/customization/wire-mode.md:237-247]() |
| `set_plan_mode` | Explicitly toggle Plan Mode (read-only restriction) via RPC. [src/kimi_cli/wire/jsonrpc.py:158-163]() |
| `cancel` | Abort the active agent turn or replay operation. [docs/en/customization/wire-mode.md:302-315]() |

Sources: [src/kimi_cli/wire/server.py:38-58](), [docs/en/customization/wire-mode.md:70-315](), [src/kimi_cli/wire/jsonrpc.py:107-218]()

---

## Wire Message Types

Wire messages are categorized into **Events** (unsolicited one-way notifications emitted from the agent) and **Requests** (bidirectional calls requiring a response from the client).

**WireMessage Entity Space**

```mermaid
graph TD
    WireMessage["WireMessage"]:::code --> Event["Event"]:::code
    WireMessage --> Request["Request"]:::code

    Event --> TurnBegin["TurnBegin"]:::code
    Event --> StepBegin["StepBegin"]:::code
    Event --> StatusUpdate["StatusUpdate"]:::code
    Event --> ContentPart["ContentPart"]:::code
    Event --> ToolCall["ToolCall"]:::code
    Event --> ToolResult["ToolResult"]:::code
    Event --> SubagentEvent["SubagentEvent"]:::code
    Event --> StepRetry["StepRetry"]:::code
    Event --> Notification["Notification"]:::code
    Event --> PlanDisplay["PlanDisplay"]:::code
    Event --> BtwBegin["BtwBegin"]:::code
    Event --> CompactionBegin["CompactionBegin"]:::code
    Event --> CompactionEnd["CompactionEnd"]:::code
    Event --> MCPLoadingBegin["MCPLoadingBegin"]:::code
    Event --> MCPLoadingEnd["MCPLoadingEnd"]:::code
    Event --> HookTriggered["HookTriggered"]:::code
    Event --> HookResolved["HookResolved"]:::code
    Event --> SteerInput["SteerInput"]:::code
    Event --> TurnEnd["TurnEnd"]:::code
    Event --> StepInterrupted["StepInterrupted"]:::code
    Event --> BtwEnd["BtwEnd"]:::code

    Request --> ApprovalRequest["ApprovalRequest"]:::code
    Request --> ToolCallRequest["ToolCallRequest"]:::code
    Request --> QuestionRequest["QuestionRequest"]:::code
    Request --> HookRequest["HookRequest"]:::code

    classDef code font-family:monospace,font-weight:bold;
```

Sources: [src/kimi_cli/wire/types.py:37-242](), [src/kimi_cli/wire/jsonrpc.py:174-205](), [src/kimi_cli/acp/session.py:23-49]()

### Key Message Details

| Type | Key Fields | Purpose |
|------|------------|---------|
| `TurnBegin` | `user_input` | Signals the beginning of a new agent interaction turn. [src/kimi_cli/wire/types.py:37-44]() |
| `StepBegin` | `n` | Indicates the start of step `n` within an agent turn. [src/kimi_cli/wire/types.py:66-73]() |
| `StepRetry` | `n`, `error_type`, `wait_s` | Notifies client that a step attempt failed and will be retried. [src/kimi_cli/wire/types.py:82-97]() |
| `StatusUpdate` | `context_usage`, `plan_mode`, `mcp_status` | Real-time telemetry updating token usage, plan mode state, and MCP connection progress. [src/kimi_cli/wire/types.py:176-196]() |
| `ContentPart` | `text`, `think` | LLM generated content pieces, including reasoning/thinking blocks. [src/kimi_cli/wire/types.py:11-16]() |
| `ApprovalRequest` | `action`, `description` | Requests user permission before executing a sensitive tool action. [src/kimi_cli/wire/types.py:24]() |
| `QuestionRequest` | `questions` | Used by the `AskUserQuestion` tool to prompt the user for structured input choices. [src/kimi_cli/wire/types.py:29]() |
| `BtwBegin` | `id`, `question` | Signals the start of a side-conversation (`/btw`) query execution. [src/kimi_cli/wire/types.py:222-229]() |
| `CompactionBegin` | | Indicates that context compaction has started. [src/kimi_cli/wire/types.py:99-107]() |
| `CompactionEnd` | | Indicates that context compaction has concluded. [src/kimi_cli/wire/types.py:110-116]() |
| `MCPLoadingBegin` | | Indicates that MCP server and tool discovery is underway. [src/kimi_cli/wire/types.py:146-150]() |
| `MCPLoadingEnd` | | Indicates that MCP tool loading has completed. [src/kimi_cli/wire/types.py:152-155]() |
| `HookTriggered` | `event`, `target`, `hook_count` | Notifies that a batch of lifecycle hooks has been triggered. [src/kimi_cli/wire/types.py:119-129]() |
| `HookResolved` | `event`, `action`, `reason` | Notifies that a batch of hooks has finished execution with an allow/block verdict. [src/kimi_cli/wire/types.py:131-144]() |
| `SteerInput` | `user_input` | Indicates that user follow-up input was appended to the active turn. [src/kimi_cli/wire/types.py:46-54]() |
| `TurnEnd` | | Signals the successful completion of the current agent turn. [src/kimi_cli/wire/types.py:56-63]() |
| `StepInterrupted` | | Indicates that the running step was interrupted by user intervention or error. [src/kimi_cli/wire/types.py:76-79]() |
| `BtwEnd` | `id`, `response`, `error` | Indicates that a side question has finished. [src/kimi_cli/wire/types.py:231-239]() |

Sources: [src/kimi_cli/wire/types.py:37-242](), [src/kimi_cli/acp/session.py:23-49]()

---

## External Tool and Hook Integration

The Wire protocol enables advanced integrations where external clients act as active participants in the agent's workflow:

- **External Tools**: During `initialize`, clients can submit `ExternalTool` definitions. If the agent invokes one of these tools, `WireServer` dispatches a `ToolCallRequest` to the client. [src/kimi_cli/wire/jsonrpc.py:79-83](), [src/kimi_cli/wire/server.py:33]()
- **Wire Hooks**: Clients can subscribe to lifecycle event notifications (e.g., `PreToolUse`, `Stop`, `SessionStart`, `PreCompact`). When triggered, the server sends a `HookRequest` and waits for a `HookResponse` (`allow` or `block`). [src/kimi_cli/wire/jsonrpc.py:94-104](), [src/kimi_cli/wire/server.py:26-27](), [tests_e2e/test_wire_protocol.py:100-114]()

Sources: [src/kimi_cli/wire/server.py:23-36](), [docs/en/customization/wire-mode.md:88-112](), [tests_e2e/test_wire_protocol.py:100-114]()

---

# Page: LLM Integration and Provider System

# LLM Integration and Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/env-vars.md](docs/en/configuration/env-vars.md)
- [docs/zh/configuration/env-vars.md](docs/zh/configuration/env-vars.md)
- [packages/kosong/src/kosong/chat_provider/__init__.py](packages/kosong/src/kosong/chat_provider/__init__.py)
- [packages/kosong/src/kosong/chat_provider/kimi.py](packages/kosong/src/kosong/chat_provider/kimi.py)
- [packages/kosong/src/kosong/chat_provider/openai_common.py](packages/kosong/src/kosong/chat_provider/openai_common.py)
- [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py](packages/kosong/src/kosong/contrib/chat_provider/anthropic.py)
- [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py](packages/kosong/src/kosong/contrib/chat_provider/google_genai.py)
- [packages/kosong/src/kosong/contrib/chat_provider/openai_legacy.py](packages/kosong/src/kosong/contrib/chat_provider/openai_legacy.py)
- [packages/kosong/src/kosong/contrib/chat_provider/openai_responses.py](packages/kosong/src/kosong/contrib/chat_provider/openai_responses.py)
- [packages/kosong/tests/api_snapshot_tests/test_anthropic.py](packages/kosong/tests/api_snapshot_tests/test_anthropic.py)
- [packages/kosong/tests/api_snapshot_tests/test_kimi.py](packages/kosong/tests/api_snapshot_tests/test_kimi.py)
- [packages/kosong/tests/api_snapshot_tests/test_openai_legacy.py](packages/kosong/tests/api_snapshot_tests/test_openai_legacy.py)
- [packages/kosong/tests/api_snapshot_tests/test_openai_responses.py](packages/kosong/tests/api_snapshot_tests/test_openai_responses.py)
- [packages/kosong/tests/test_anthropic_thinking.py](packages/kosong/tests/test_anthropic_thinking.py)
- [packages/kosong/tests/test_openai_common.py](packages/kosong/tests/test_openai_common.py)
- [src/kimi_cli/llm.py](src/kimi_cli/llm.py)
- [tests/core/test_create_llm.py](tests/core/test_create_llm.py)
- [tests/e2e/test_kimi_empty_tool_call_content_e2e.py](tests/e2e/test_kimi_empty_tool_call_content_e2e.py)

</details>



## Purpose and Scope

This page explains the `kosong` abstraction layer, the `ChatProvider` protocol, supported provider backends (OpenAI, Anthropic, Google GenAI, Kimi, and testing drivers), and how `create_llm()` transforms configuration into a unified runtime `LLM` instance. For how `LLM` instances are injected into agents at runtime, see [3.3 Runtime and Dependency Injection](); for the configuration schema, see [9.2 LLM Provider Configuration]() and [9.3 Model Configuration]().

Sources: [src/kimi_cli/llm.py:52-110](), [packages/kosong/src/kosong/chat_provider/__init__.py:15-62]()

---

## Architectural Position and Data Flow

The LLM integration layer acts as a bridge between user configuration and the agent execution loop, decoupling agent logic from specific API payloads or SDK idiosyncrasies via the `kosong` library.

**LLM layer data flow diagram**

```mermaid
flowchart LR
    cfg["config.toml"]
    prov["LLMProvider\n(src/kimi_cli/config.py)"]
    mod["LLMModel\n(src/kimi_cli/config.py)"]
    factory["create_llm()\n(src/kimi_cli/llm.py)"]
    cp["ChatProvider\n(kosong.chat_provider)"]
    llm["LLM\n(src/kimi_cli/llm.py)"]
    runtime["Runtime\n(src/kimi_cli/soul/agent.py)"]
    soul["KimiSoul"]

    cfg --> prov
    cfg --> mod
    prov --> factory
    mod --> factory
    factory --> cp
    cp --> llm
    factory --> llm
    llm --> runtime
    runtime --> soul
```
Sources: [src/kimi_cli/llm.py:53-59](), [src/kimi_cli/llm.py:110-241]()

---

## The `kosong` Abstraction Layer & `ChatProvider` Protocol

`kosong` is the underlying LLM abstraction library used by `kimi-cli`. At its heart is the `ChatProvider` protocol, which defines the standard interface all language model backends must implement.

[packages/kosong/src/kosong/chat_provider/__init__.py:15-62]()

| Protocol / Class | Description |
|---|---|
| `ChatProvider` | Primary runtime interface exposing `name`, `model_name`, `thinking_effort`, `generate()`, and `with_thinking()` [packages/kosong/src/kosong/chat_provider/__init__.py:16-61]() |
| `StreamedMessage` | Protocol for async iteration over streamed parts (`StreamedMessagePart`), token usage statistics, and message IDs [packages/kosong/src/kosong/chat_provider/__init__.py:80-98]() |
| `RetryableChatProvider` | Optional protocol implemented by providers that support recovering transport state after transient errors via `on_retryable_error()` [packages/kosong/src/kosong/chat_provider/__init__.py:63-75]() |
| `TokenUsage` | Pydantic model tracking `input_other`, `output`, `input_cache_read`, and `input_cache_creation` [packages/kosong/src/kosong/chat_provider/__init__.py:99-121]() |

Sources: [packages/kosong/src/kosong/chat_provider/__init__.py:15-121]()

---

## Supported Provider Types

`ProviderType` is a `Literal` type alias defined in `llm.py` that enumerates all supported backend integrations.

[src/kimi_cli/llm.py:32-43]()

| Provider string | Backend class (`kosong`) | Notes |
|---|---|---|
| `"kimi"` | `kosong.chat_provider.kimi.Kimi` | Primary Moonshot provider [src/kimi_cli/llm.py:27]() |
| `"openai_legacy"` | `kosong.contrib.chat_provider.openai_legacy.OpenAILegacy` | OpenAI-compatible REST endpoints [packages/kosong/src/kosong/chat_provider/openai_common.py:24-30]() |
| `"openai_responses"` | `kosong.contrib.chat_provider.openai_responses.OpenAIResponses` | OpenAI Responses API format [tests/core/test_create_llm.py:6]() |
| `"anthropic"` | `kosong.contrib.chat_provider.anthropic.Anthropic` | Anthropic Claude API [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:18]() |
| `"gemini"` / `"google_genai"` | `kosong.contrib.chat_provider.google_genai.GoogleGenAI` | Google Gemini API (`google_genai` retained for backward compatibility) [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:17]() |
| `"vertexai"` | `kosong.contrib.chat_provider.google_genai.GoogleGenAI` | Vertex AI via GoogleGenAI (with `vertexai=True`) [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:101]() |
| `"_echo"` | `kosong.chat_provider.echo.EchoChatProvider` | Testing driver: echoes input messages back [tests/core/test_create_llm.py:4]() |
| `"_scripted_echo"` | `kosong.chat_provider.echo.ScriptedEchoChatProvider` | Testing driver: replays scripted conversation chunks [packages/kosong/src/kosong/chat_provider/echo/scripted_echo.py]() |
| `"_chaos"` | `kosong.chat_provider.chaos.ChaosChatProvider` | Testing driver: injects random errors into Kimi streams [src/kimi_cli/llm.py:155]() |

Sources: [src/kimi_cli/llm.py:32-43](), [packages/kosong/src/kosong/chat_provider/kimi.py:67-133]()

---

## Model Capabilities

`ModelCapability` is a `Literal` type alias defining recognized model features.

[src/kimi_cli/llm.py:45]()

| Capability | Meaning |
|---|---|
| `"image_in"` | Model accepts image content parts (`ImageURLPart`) |
| `"video_in"` | Model accepts video content parts (`VideoURLPart`) |
| `"thinking"` | Model supports toggling extended reasoning/thinking mode |
| `"always_thinking"` | Model is permanently in a reasoning mode; thinking cannot be disabled |

The full capability set is exposed as `ALL_MODEL_CAPABILITIES` [src/kimi_cli/llm.py:46]().

Sources: [src/kimi_cli/llm.py:45-46]()

---

## The `LLM` Dataclass and `create_llm()` Factory

`LLM` is a `dataclass(slots=True)` packaging the active chat provider along with context constraints and capability metadata.

[src/kimi_cli/llm.py:52-58]()

| Field | Type | Description |
|---|---|---|
| `chat_provider` | `ChatProvider` | Underlying `kosong` provider instance |
| `max_context_size` | `int` | Hard token limit for the model window |
| `capabilities` | `set[ModelCapability]` | Active capability set |
| `model_config` | `LLMModel \| None` | Original model configuration reference |
| `provider_config` | `LLMProvider \| None` | Original provider configuration reference |

The `model_name` property delegates directly to `chat_provider.model_name` [src/kimi_cli/llm.py:60-62]().

**Factory dispatch diagram**

```mermaid
flowchart TD
    entry["create_llm(provider, model, ...)"]
    guard["provider.base_url and model.model\nexist?"]
    none["return None"]
    auth["Resolve API key\n(oauth.resolve_api_key or plain)"]
    dispatch{"provider.type"}

    kimi["Kimi(model, base_url, api_key)"]
    oai_leg["OpenAILegacy(model, base_url, api_key)"]
    oai_resp["OpenAIResponses(model, base_url, api_key)"]
    anth["Anthropic(model, base_url, api_key)"]
    gemini["GoogleGenAI(model, base_url, api_key)"]
    vertex["GoogleGenAI(..., vertexai=True)"]
    echo["EchoChatProvider()"]
    scripted["ScriptedEchoChatProvider()"]
    chaos["ChaosChatProvider(Kimi(...))"]

    caps["Derive Model Capabilities"]
    think["Apply Thinking Mode\n(with_thinking)"]
    ret["return LLM(...)"]

    entry --> guard
    guard -- no --> none
    guard -- yes --> auth --> dispatch
    dispatch -- kimi --> kimi
    dispatch -- openai_legacy --> oai_leg
    dispatch -- openai_responses --> oai_resp
    dispatch -- anthropic --> anth
    dispatch -- gemini/google_genai --> gemini
    dispatch -- vertexai --> vertex
    dispatch -- _echo --> echo
    dispatch -- _scripted_echo --> scripted
    dispatch -- _chaos --> chaos
    kimi & oai_leg & oai_resp & anth & gemini & vertex & echo & scripted & chaos --> caps
    caps --> think --> ret
```
Sources: [src/kimi_cli/llm.py:52-63](), [src/kimi_cli/llm.py:110-241]()

---

## Thinking Mode Integration

Thinking mode is configured on the provider using `with_thinking()` immediately after instantiation [packages/kosong/src/kosong/chat_provider/__init__.py:55-60]().

- **Anthropic**: Maps `ThinkingEffort` to `output_config.effort` or legacy thinking blocks, handling model-specific clamps for `xhigh` (Opus 4.7 only) and `max` [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:150-179]().
- **Kimi**: Configures `extra_body.thinking` and supports Moonshot Preserved Thinking via `thinking.keep` [packages/kosong/src/kosong/chat_provider/kimi.py:55-65](), [packages/kosong/src/kosong/chat_provider/kimi.py:206-214]().
- **Google Gemini**: Maps effort to `thinking_budget` tokens or `ThinkingLevel` for `gemini-3` models [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:172-205]().
- **OpenAI**: Maps effort to native `reasoning_effort` parameters (`low`, `medium`, `high`, `xhigh`) [packages/kosong/src/kosong/chat_provider/openai_common.py:121-139]().

Sources: [packages/kosong/src/kosong/chat_provider/__init__.py:55-60](), [packages/kosong/src/kosong/chat_provider/kimi.py:55-65](), [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:150-179](), [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:172-205](), [packages/kosong/src/kosong/chat_provider/openai_common.py:121-139]()

---

## Token Estimation and Clamping Utilities

The module provides helper functions to manage context windows and generation token caps.

- `estimate_request_tokens()`: Estimates token counts across system prompts, tool schemas, message metadata, tool calls, and media parts (`MEDIA_TOKEN_ESTIMATE = 2,000` tokens per media item) [src/kimi_cli/llm.py:49](), [src/kimi_cli/llm.py:198-210]().
- `compute_max_completion_tokens()`: Computes completion caps dynamically to prevent context overflow, clamping requested budgets against `max_context_size - input_tokens` [src/kimi_cli/llm.py:181-196]().

Sources: [src/kimi_cli/llm.py:47-49](), [src/kimi_cli/llm.py:181-210]()

---

# Page: Telemetry and Logging

# Telemetry and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/telemetry_debug_server.py](scripts/telemetry_debug_server.py)
- [src/kimi_cli/soul/slash.py](src/kimi_cli/soul/slash.py)
- [src/kimi_cli/telemetry/__init__.py](src/kimi_cli/telemetry/__init__.py)
- [src/kimi_cli/telemetry/sink.py](src/kimi_cli/telemetry/sink.py)
- [src/kimi_cli/utils/logging.py](src/kimi_cli/utils/logging.py)
- [tests/core/test_wire_server_steer.py](tests/core/test_wire_server_steer.py)
- [tests/telemetry/test_crash.py](tests/telemetry/test_crash.py)
- [tests/telemetry/test_instrumentation.py](tests/telemetry/test_instrumentation.py)
- [tests/telemetry/test_telemetry.py](tests/telemetry/test_telemetry.py)

</details>



This page details the telemetry and logging subsystems within the Kimi CLI codebase. It covers how telemetry events are instrumented, collected, and dispatched to various sinks, including crash reporting. It also describes the lazy logging setup implemented in `src/kimi_cli/utils/logging.py`().

## Telemetry Subsystem

The telemetry subsystem is designed to collect anonymous usage data and crash reports to help improve the Kimi CLI. It is implemented with a focus on being non-blocking, thread-safe, and resilient to failures. Events are buffered in memory and flushed asynchronously to a configured `EventSink`.

### Core Components

The telemetry system consists of the following key components:

*   **`track()` function**: The primary API for recording telemetry events.
*   **Event Queue (`_event_queue`)**: A `deque` that temporarily stores events before a sink is attached or when the sink is busy.
*   **`EventSink`**: An abstract interface for processing and dispatching telemetry events.
*   **`AsyncTransport`**: Handles the actual transmission of events, including network requests and disk fallback for unsent events.
*   **Crash Handlers**: Mechanisms to capture unhandled exceptions from `sys.excepthook` and `asyncio` tasks.

### Event Flow

The lifecycle of a telemetry event follows these steps:

1.  **Instrumentation**: A call to `track(event_name, **properties)` is made from anywhere in the codebase [src/kimi_cli/telemetry/__init__.py:176-194]().
    *   Each event is assigned a unique `event_id` [src/kimi_cli/telemetry/__init__.py:193]().
    *   If telemetry is disabled (`_disabled` is `True`), the event is dropped [src/kimi_cli/telemetry/__init__.py:190-191]().
    *   If an `EventSink` is not yet attached, the event is added to the `_event_queue` [src/kimi_cli/telemetry/__init__.py:166-174](). The queue has a maximum size (`_MAX_QUEUE_SIZE`) and drops the oldest events if it overflows [src/kimi_cli/telemetry/__init__.py:37-41]().
    *   If an `EventSink` is attached, the event is immediately passed to its `accept()` method.
2.  **Context Enrichment**: The `EventSink.accept()` method enriches the event with static context information such as `app_name`, `build_sha`, `version`, `platform`, `arch`, `python_version`, `os_version`, `locale`, and `terminal` [src/kimi_cli/telemetry/sink.py:54-60](). It also includes `device_id`, `session_id`, and `client_info` (if set) [src/kimi_cli/telemetry/__init__.py:43-49, 74-79]().
3.  **Buffering and Flushing**: The `EventSink` buffers events internally.
    *   It flushes events when the buffer size reaches `FLUSH_THRESHOLD` (50 events) [src/kimi_cli/telemetry/sink.py:23-28]() or periodically every `FLUSH_INTERVAL_S` (30 seconds) via a background task [src/kimi_cli/telemetry/sink.py:22-23, 70-85]().
    *   When `attach_sink()` is called, any events accumulated in `_event_queue` are drained and sent to the newly attached sink [src/kimi_cli/telemetry/__init__.py:166-174]().
4.  **Transport**: The `EventSink` delegates the actual sending of events to an `AsyncTransport`.
    *   The transport attempts to send events over the network.
    *   If network transmission fails, events are saved to disk for retry on the next startup [src/kimi_cli/telemetry/sink.py:133-135]().
    *   During synchronous shutdown (e.g., `atexit` handlers), `flush_sync()` is called, which bypasses HTTP and directly saves buffered events to disk [src/kimi_cli/telemetry/sink.py:105-120]().

### Telemetry Event Flow Diagram

```mermaid
graph TD
    A["Codebase"] --> B["track"];
    B -- "Disabled?" --> C{"_disabled"};
    C -- "Yes" --> D["Drop Event"];
    C -- "No" --> E{"EventSink Attached?"};
    E -- "No" --> F["_event_queue"];
    E -- "Yes" --> G["EventSink.accept"];
    F -- "attach_sink" --> G;
    G --> H["Enrich Context"];
    H --> I["_buffer"];
    I -- "Threshold Reached" --> J["_flush_async"];
    J --> K["AsyncTransport.send"];
    K -- "Error" --> L["Save to Disk"];
    K -- "Success" --> M["Dispatched"];
    L -- "Startup" --> K;

    subgraph TelemetryModule["kimi_cli.telemetry"]
        B
        C
        D
        E
        F
    end

    subgraph EventSinkClass["kimi_cli.telemetry.sink.EventSink"]
        G
        H
        I
        J
    end

    subgraph AsyncTransportClass["kimi_cli.telemetry.transport.AsyncTransport"]
        K
        L
        M
    end
```
Sources:
* `src/kimi_cli/telemetry/__init__.py`
* `src/kimi_cli/telemetry/sink.py`

### Key Functions and Classes

*   **`track(event: str, **properties)`**: Records a telemetry event. Properties should be simple types (bool, int, float, str) and avoid sensitive information [src/kimi_cli/telemetry/__init__.py:176-188]().
*   **`set_context(device_id: str, session_id: str)`**: Sets global device and session identifiers for all subsequent events [src/kimi_cli/telemetry/__init__.py:74-79]().
*   **`set_client_info(name: str, version: str | None = None)`**: Sets client application information (e.g., "VSCode", "zed") for Wire/ACP sessions [src/kimi_cli/telemetry/__init__.py:81-92]().
*   **`attach_sink(sink: EventSink)`**: Connects the telemetry system to a concrete `EventSink` implementation, draining any buffered events [src/kimi_cli/telemetry/__init__.py:147-174]().
*   **`disable()`**: Permanently disables telemetry for the current process, clearing any buffered events [src/kimi_cli/telemetry/__init__.py:138-145]().
*   **`EventSink` class**: Manages event buffering, context enrichment, and delegates sending to an `AsyncTransport` [src/kimi_cli/telemetry/sink.py:19-52]().
    *   `accept(event)`: Adds an event to the buffer [src/kimi_cli/telemetry/sink.py:54-68]().
    *   `start_periodic_flush()`: Starts a background task for timed flushing [src/kimi_cli/telemetry/sink.py:70-85]().
    *   `flush()`: Asynchronously flushes all buffered events [src/kimi_cli/telemetry/sink.py:101-103]().
    *   `flush_sync()`: Synchronously saves buffered events to disk, used during shutdown [src/kimi_cli/telemetry/sink.py:105-120]().
*   **`AsyncTransport` (interface)**: Defines the contract for sending events. Concrete implementations handle network communication and disk persistence.

### Instrumentation Examples

Telemetry events are tracked at various points in the application:

*   **Slash Commands**: When a slash command is executed, an `input_command` event is tracked, including the command name [tests/telemetry/test_instrumentation.py:70-78](). Invalid commands trigger `input_command_invalid` [tests/telemetry/test_instrumentation.py:88-94]().
    *   Example: `/init` command tracks `init_complete` [src/kimi_cli/soul/slash.py:54-56]().
    *   Example: `/yolo` command tracks `yolo_toggle` with its enabled state [src/kimi_cli/soul/slash.py:100-101, 105]().
    *   Example: `/afk` command tracks `afk_toggle` with its enabled state [src/kimi_cli/soul/slash.py:128-129, 136]().
*   **Tool Approvals**: Tool approval actions are tracked with `tool_approved` or `tool_rejected` events, specifying the `tool_name` and `approval_mode` (e.g., "manual", "yolo", "auto_session", "cancelled") [tests/telemetry/test_instrumentation.py:115-159]().
*   **Session Start**: A `session_started` event is emitted once per session, including `client_name`, `client_version`, `ui_mode`, and `resumed` status [src/kimi_cli/telemetry/__init__.py:109-131](). This is handled by `track_session_started_once()` [src/kimi_cli/telemetry/__init__.py:102-136]().

### Debugging Telemetry

A local debug server `scripts/telemetry_debug_server.py`() can be used to inspect outbound telemetry events. It listens on `http://127.0.0.1:8765/v1/event` and prints received events to the console.

### Telemetry Debug Server

```mermaid
graph TD
    A["KimiCLI"] --> B["track"];
    B --> C["EventSink"];
    C --> D["AsyncTransport"];
    D -- "HTTP POST" --> E["TelemetryHandler"];
    E --> F["_compact_event_summary"];

    subgraph ScriptScope["scripts/telemetry_debug_server.py"]
        E
        F
    end
```
Sources:
* `scripts/telemetry_debug_server.py`

## Crash Reporting

The telemetry system includes mechanisms for reporting unhandled exceptions, providing valuable insights into application stability.

### Crash Handler Installation

Crash handlers are installed early in the application lifecycle using `install_crash_handlers()` [src/kimi_cli/telemetry/crash.py:18](). This function sets up:

1.  **`sys.excepthook`**: Catches unhandled exceptions in synchronous code [src/kimi_cli/telemetry/crash.py:63-80]().
2.  **`asyncio` exception handler**: Catches unhandled exceptions in `asyncio` tasks [src/kimi_cli/telemetry/crash.py:149]().

### Crash Event Details

When a crash occurs, a `crash` event is tracked with the following properties:

*   `error_type`: The type of the exception (e.g., "RuntimeError") [tests/telemetry/test_crash.py:77]().
*   `where`: The phase of the application where the crash occurred (e.g., "startup", "runtime") [tests/telemetry/test_crash.py:78, 147](). This is set using `set_phase()` [src/kimi_cli/telemetry/crash.py:19]().
*   `source`: Indicates whether the crash was caught by `excepthook` or `asyncio_task` [tests/telemetry/test_crash.py:79, 171]().
*   `stack_trace`: A sanitized stack trace of the exception.

### Ignored Exceptions

Certain exceptions are intentionally ignored to avoid reporting expected or non-critical errors as crashes:

*   `KeyboardInterrupt` [tests/telemetry/test_crash.py:81-89]()
*   `SystemExit` [tests/telemetry/test_crash.py:90-98]()
*   `click.UsageError` (user input errors) [tests/telemetry/test_crash.py:99-107]()
*   `asyncio.CancelledError` [tests/telemetry/test_crash.py:177-183]()

### Crash Reporting Flow

```mermaid
graph TD
    A["Unhandled Exception"] --> B{"sys.excepthook"};
    B -- "Sync" --> C["handle_exception"];
    A -- "Async" --> D["Asyncio Exception Handler"];
    D --> C;
    C -- "Ignored?" --> E{"Filter"};
    E -- "Yes" --> F["Original Handler"];
    E -- "No" --> G["track"];
    G --> H["EventSink"];
    H --> I["AsyncTransport"];

    subgraph CrashModule["kimi_cli.telemetry.crash"]
        B
        C
        D
    end
```
Sources:
* `src/kimi_cli/telemetry/crash.py`
* `tests/telemetry/test_crash.py`

## Lazy Logging Setup

The `src/kimi_cli/utils/logging.py`() module provides a lazy and robust mechanism for redirecting `stderr` output to the application's logger. This is particularly useful for capturing output from third-party libraries or system calls that write directly to `stderr`, ensuring all relevant messages are captured by the structured logging system.

### `StderrRedirector` Class

The core of the lazy logging setup is the `StderrRedirector` class [src/kimi_cli/utils/logging.py:15-24]().

*   **`install()`**:
    *   Duplicates the original `stderr` file descriptor (FD 2) to preserve it [src/kimi_cli/utils/logging.py:32-33]().
    *   Creates a pipe (`os.pipe()`) [src/kimi_cli/utils/logging.py:38]().
    *   Redirects `stderr` (FD 2) to the write end of the pipe (`os.dup2(write_fd, 2)`) [src/kimi_cli/utils/logging.py:39]().
    *   Starts a daemon thread (`_drain`) to continuously read from the read end of the pipe [src/kimi_cli/utils/logging.py:41-44]().
*   **`_drain()`**:
    *   Runs in a separate thread.
    *   Reads chunks of data from the pipe's read end [src/kimi_cli/utils/logging.py:67-68]().
    *   Decodes the bytes into strings using the detected `stderr` encoding [src/kimi_cli/utils/logging.py:64-65]().
    *   Buffers the incoming data and splits it into lines whenever a newline character is encountered [src/kimi_cli/utils/logging.py:72-74]().
    *   Each complete line is then logged using the application's `logger` at a specified level (defaulting to "ERROR") [src/kimi_cli/utils/logging.py:84-88]().
*   **`uninstall()`**: Restores the original `stderr` by duplicating the saved file descriptor back to FD 2 [src/kimi_cli/utils/logging.py:52-53](). It also attempts to join the `_drain` thread [src/kimi_cli/utils/logging.py:55-57]().

### Usage

*   **`redirect_stderr_to_logger(level: str = "ERROR")`**: Installs the `StderrRedirector` if it hasn't been already, redirecting `stderr` to the logger [src/kimi_cli/utils/logging.py:101-105]().
*   **`restore_stderr()`**: Uninstalls the `StderrRedirector`, restoring the original `stderr` [src/kimi_cli/utils/logging.py:108-111]().
*   **`open_original_stderr()`**: A context manager that provides a handle to the original `stderr` stream, useful for cases where direct output to the console is needed even when redirection is active [src/kimi_cli/utils/logging.py:113-124]().

### Lazy Logging Setup Diagram

```mermaid
graph TD
    A["sys.stderr.write"] --> B["os.dup2 Pipe Write"];
    B --> C["Pipe Read End"];
    C --> D["StderrRedirector._drain"];
    D --> E["StderrRedirector._log_line"];
    E --> F["logger.log"];

    subgraph LoggingModule["kimi_cli.utils.logging.StderrRedirector"]
        B
        C
        D
        E
    end
```
Sources:
* `src/kimi_cli/utils/logging.py`

---

# Page: User Interface Modes

# User Interface Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



Purpose and Scope: This page provides a high-level overview of the user interface modes supported by `kimi-cli`, detailing how different interaction channels interface with the core execution engine (`KimiSoul`, `run_soul`) via the `Wire` communication layer [src/kimi_cli/soul/__init__.py:104-188](), [src/kimi_cli/wire/__init__.py:18-56](). Because this is a parent page, detailed technical deep dives are delegated to the respective child sections (4.1 through 4.7).

---

## Overview

`kimi-cli` decouples the agent execution core from the user interface layer. Every UI mode wraps a `Soul` protocol implementation [src/kimi_cli/soul/__init__.py:104-141](), adapts user input for transmission, and consumes `WireMessage` streams emitted by the runtime [src/kimi_cli/wire/__init__.py:18-56]().

| Mode | Entrypoint / Flag | Implementation Class / Module | Primary Use Case |
|---|---|---|---|
| **Shell** | `kimi` (default) | `Shell` (`kimi_cli.ui.shell`) | Interactive terminal REPL with `prompt-toolkit` |
| **Print** | `kimi --print` | `Print` (`kimi_cli.ui.print.__init__:Print`) [src/kimi_cli/ui/print/__init__.py:36-61]() | Non-interactive scripting, pipes, and CI/CD pipelines |
| **ACP** | `kimi acp` | `ACP` (`kimi_cli.ui.acp.__init__:ACP`) [src/kimi_cli/ui/acp/__init__.py:90-99]() | IDE integration (Zed, JetBrains) via Agent Client Protocol |
| **Wire** | `kimi --wire` | `WireServer` (stdio) | Low-level JSON-RPC IPC for external tools |
| **Web** | `kimi web` | FastAPI + React (`kimi_cli.ui.web`) | Browser-based chat UI with WebSocket streaming |

Sources: [src/kimi_cli/ui/acp/__init__.py:90-99](), [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/soul/__init__.py:104-141](), [src/kimi_cli/wire/__init__.py:18-56]()

---

## Bridging Natural Language Space to Code Entity Space

The following diagram maps the high-level user interface concepts (Natural Language Space) directly to their corresponding Python execution loops, classes, and modules (Code Entity Space) within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_SHELL["Interactive Terminal REPL"]
        N_PRINT["Scripted / Pipe Output"]
        N_ACP["IDE Client Integration"]
        N_WIRE["Raw IPC / External Tool"]
        N_WEB["Browser Chat Interface"]
    end

    subgraph "CodeEntitySpace"
        C_SHELL["Shell.run() in kimi_cli.ui.shell"]
        C_PRINT["Print.run() in kimi_cli.ui.print:Print"]
        C_ACP["ACP.run() in kimi_cli.ui.acp:ACP"]
        C_WIRE["run_wire_stdio() in kimi_cli.cli"]
        C_WEB["FastAPI / web worker in kimi_cli.ui.web"]
    end

    N_SHELL --> C_SHELL
    N_PRINT --> C_PRINT
    N_ACP --> C_ACP
    N_WIRE --> C_WIRE
    N_WEB --> C_WEB
```
Sources: [src/kimi_cli/ui/acp/__init__.py:90-99](), [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/soul/__init__.py:104-141]()

---

## Wire Protocol Data Flow

All UI drivers interact with the underlying `KimiSoul` execution engine (`run_soul`) through a publish-subscribe `Wire` channel [src/kimi_cli/soul/__init__.py:179-188](), [src/kimi_cli/wire/__init__.py:18-56](). The UI publishes user input (or steering signals) and consumes streaming `WireMessage` objects [src/kimi_cli/wire/__init__.py:120-128]().

```mermaid
sequenceDiagram
    participant User as "User / External Caller"
    participant UI as "UI Driver (Shell/Print/ACP/Web)"
    participant Wire as "Wire (kimi_cli.wire:Wire)"
    participant Soul as "KimiSoul (kimi_cli.soul.kimisoul)"

    User->>UI: "Input Event (Keyboard / RPC)"
    UI->>Wire: "send(UserInput / SteerInput)"
    Wire->>Soul: "Dispatch via asyncio.Queue"
    Soul->>Soul: "_turn() / _step() execution loop"
    Soul->>Wire: "Emit ContentPart / ToolCallPart"
    Wire->>UI: "receive() via WireUISide"
    UI->>User: "Render output (Rich / JSON / HTML)"
```

Sources: [src/kimi_cli/soul/__init__.py:179-188](), [src/kimi_cli/wire/__init__.py:18-56](), [src/kimi_cli/wire/__init__.py:120-128]()

---

## Detailed UI Modes and Sub-Topics

### 4.1 Shell Mode - Interactive REPL
The default interactive interface powered by `prompt-toolkit`. It manages a main event loop in `Shell.run()`, utilizes `CustomPromptSession` for multi-line and completion support, executes slash commands, and provides a runtime toggle between Agent mode and local Shell mode [src/kimi_cli/ui/shell/replay.py:45-85]().
- For details, see [Shell Mode - Interactive REPL](#4.1).

### 4.2 Live Visualization and Feedback
The rendering subsystem responsible for translating agent telemetry into terminal views. It implements the `visualize()` function, streaming message displays, diff renderers, and interactive approval or question panels using `rich`.
- For details, see [Live Visualization and Feedback](#4.2).

### 4.3 Print Mode - Scriptable Output
Designed for non-interactive automation and shell pipelines. Managed by `Print.run()` [src/kimi_cli/ui/print/__init__.py:36-61](), it handles `InputFormat` and `OutputFormat` settings (such as `text` or `stream-json`) [src/kimi_cli/ui/print/__init__.py:58-60]() and manages background task reconciliation upon exit [src/kimi_cli/ui/print/__init__.py:118-159]().
- For details, see [Print Mode - Scriptable Output](#4.3).
- Sources: [src/kimi_cli/ui/print/__init__.py:36-61](), [src/kimi_cli/ui/print/__init__.py:118-159]()

### 4.4 ACP Mode - IDE Integration
Exposes an Agent Client Protocol server via `acp.run_agent()` [src/kimi_cli/ui/acp/__init__.py:90-99](), enabling editors like Zed and JetBrains to treat Kimi as a standardized language server agent. The legacy `kimi --acp` flag redirects to `kimi acp` [src/kimi_cli/ui/acp/__init__.py:11-15]().
- For details, see [ACP Mode - IDE Integration](#4.4).
- Sources: [src/kimi_cli/ui/acp/__init__.py:11-99]()

### 4.5 Wire Mode - IPC Protocol
Provides a low-level stdio-based IPC server (`WireServer`) that exposes raw event streams (`WireFile`, `WireMessage`) for custom tool integrations and the KLIP-12 initialize handshake [src/kimi_cli/wire/__init__.py:18-56]().
- For details, see [Wire Mode - IPC Protocol](#4.5).
- Sources: [src/kimi_cli/wire/__init__.py:18-56]()

### 4.6 Web UI Mode
A browser-based architecture built around a FastAPI backend and a React frontend. It uses WebSocket transport via `useSessionStream`, supporting robust session management, file uploads, and "Open In" capabilities.
- For details, see [Web UI Mode](#4.6).

### 4.7 Prompt Session and Input Handling
Governs input parsing, completers (`SlashCommandCompleter`, `LocalFileMentionCompleter`), clipboard paste management, and keybindings within the `CustomPromptSession` architecture.
- For details, see [Prompt Session and Input Handling](#4.7).

---

## Mode Capability Matrix

| Feature | Shell Mode | Print Mode | ACP Mode | Wire Mode | Web UI Mode |
|---|---|---|---|---|---|
| **Primary Interface** | Terminal REPL (`prompt-toolkit`) | Stdin / Arguments | JSON-RPC (stdio) | JSON-RPC (stdio) | WebSocket / HTTP |
| **Approval Flow** | Interactive Terminal Panel | Auto-approve (AFK fallback) | IDE Dialogs | External IPC Request | Web UI Dialogs |
| **Slash Commands** | Full Support | Limited / None | Supported | Supported | Supported |
| **Session Replay** | Supported [src/kimi_cli/ui/shell/replay.py:45]() | Not Supported | Not Supported | Not Supported | Supported |
| **Media Handling** | Clipboard paste / Paths | Not Supported | Supported | Supported | Upload / Drag-and-drop |

Sources: [src/kimi_cli/ui/print/__init__.py:36-100](), [src/kimi_cli/ui/shell/replay.py:45-85]()

---

# Page: Shell Mode - Interactive REPL

# Shell Mode - Interactive REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/soul/message.py](src/kimi_cli/soul/message.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)
- [src/kimi_cli/ui/shell/debug.py](src/kimi_cli/ui/shell/debug.py)
- [src/kimi_cli/ui/shell/setup.py](src/kimi_cli/ui/shell/setup.py)
- [src/kimi_cli/utils/message.py](src/kimi_cli/utils/message.py)
- [tests/core/test_soul_message.py](tests/core/test_soul_message.py)

</details>



Shell mode provides an interactive Read-Eval-Print Loop (REPL) interface for conversing with the AI agent. It is the default UI mode when launching Kimi CLI without flags, offering a terminal-based experience with rich visualization, command completion, and context-aware assistance.

For batch processing without interaction, see [Print Mode - Scriptable Output](#4.3). For IDE integration, see [ACP Mode - IDE Integration](#4.4). For the underlying visualization components, see [Live Visualization and Feedback](#4.2).

## Architecture Overview

The Shell mode consists of three primary components: the `Shell` application class that orchestrates the REPL loop, the `CustomPromptSession` that handles user input with completion and key bindings, and the visualization layer that renders agent responses.

**Shell Mode Component Architecture**

```mermaid
graph TB
    CLI["CLIEntry"]
    KimiCLI["KimiCLI.create"]
    
    subgraph "ShellApplication"
        Shell["Shell"]
        ShellRun["Shell.run"]
        WelcomeInfo["_print_welcome_info"]
        BgWatcher["_BackgroundCompletionWatcher"]
    end
    
    subgraph "InputLayer"
        PromptSession["CustomPromptSession"]
        PromptMode["PromptMode"]
        UserInput["UserInput"]
        History["InMemoryHistory"]
    end
    
    subgraph "CompletionSystem"
        SlashCompleter["SlashCommandCompleter"]
        FileCompleter["LocalFileMentionCompleter"]
        MergedCompleters["merge_completers"]
    end
    
    subgraph "KeyBindings"
        CtrlX["CtrlX"]
        Tab["Tab"]
        CtrlV["CtrlV"]
        CtrlJ["CtrlJ"]
        Enter["Enter"]
    end
    
    subgraph "CommandRouting"
        RunSoul["run_soul_command"]
        RunShell["_run_shell_command"]
        RunSlash["_run_slash_command"]
    end
    
    subgraph "Visualization"
        Visualize["visualize"]
        LiveView["_LiveView"]
        Replay["replay_recent_history"]
    end
    
    CLI --> KimiCLI
    KimiCLI --> Shell
    Shell --> ShellRun
    ShellRun --> WelcomeInfo
    ShellRun --> BgWatcher
    ShellRun --> PromptSession
    
    PromptSession --> PromptMode
    PromptSession --> UserInput
    PromptSession --> History
    PromptSession --> MergedCompleters
    PromptSession --> CtrlX
    PromptSession --> Tab
    PromptSession --> CtrlV
    PromptSession --> CtrlJ
    PromptSession --> Enter
    
    MergedCompleters --> SlashCompleter
    MergedCompleters --> FileCompleter
    
    UserInput --> RunSoul
    UserInput --> RunShell
    UserInput --> RunSlash
    
    RunSoul --> Visualize
    Visualize --> LiveView
    ShellRun --> Replay
```

Sources: [src/kimi_cli/ui/shell/__init__.py:184-310](), [src/kimi_cli/ui/shell/prompt.py:492-607]()

## Shell Class

The `Shell` class [src/kimi_cli/ui/shell/__init__.py:184-195]() manages the interactive REPL session. It is initialized with a `Soul` instance and optional startup configuration entries.

**Key responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| REPL loop | `Shell.run()` method drives the input-eval-output cycle [src/kimi_cli/ui/shell/__init__.py:215-310]() |
| Slash command registry | Merges soul-level and shell-level commands into available registries [src/kimi_cli/ui/shell/__init__.py:196-200]() |
| Background Monitoring | `_BackgroundCompletionWatcher` triggers the agent when background tasks finish [src/kimi_cli/ui/shell/__init__.py:84-173]() |
| Welcome screen | `_print_welcome_info()` displays logo, session info, and update notifications [src/kimi_cli/ui/shell/__init__.py:311-348]() |
| Signal handling | `install_sigint_handler()` for Ctrl-C during command execution [src/kimi_cli/ui/shell/__init__.py:227]() |

The main loop [src/kimi_cli/ui/shell/__init__.py:215-310]() reads user input via `CustomPromptSession.prompt_next()`, then routes it to one of three handlers:

1. **Shell commands**: `_run_shell_command()` [src/kimi_cli/ui/shell/__init__.py:403-438]() executes raw shell commands via `asyncio.create_subprocess_shell()`
2. **Slash commands**: `_run_slash_command()` [src/kimi_cli/ui/shell/__init__.py:440-473]() dispatches to registered command handlers
3. **Agent input**: `run_soul_command()` [src/kimi_cli/ui/shell/__init__.py:475-546]() runs the agent loop with visualization

Sources: [src/kimi_cli/ui/shell/__init__.py:184-310](), [src/kimi_cli/ui/shell/__init__.py:403-546]()

## CustomPromptSession

`CustomPromptSession` [src/kimi_cli/ui/shell/prompt.py:492-831]() wraps `prompt_toolkit.PromptSession` to provide a rich input experience with completions, key bindings, status bar, and attachment support.

**Initialization parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `status_provider` | `Callable[[], StatusSnapshot]` | Function returning current context usage [src/kimi_cli/ui/shell/prompt.py:494]() |
| `model_capabilities` | `set[ModelCapability]` | Capabilities like `"thinking"`, `"image_in"` [src/kimi_cli/ui/shell/prompt.py:495]() |
| `initial_thinking` | `bool` | Whether thinking mode is initially enabled [src/kimi_cli/ui/shell/prompt.py:496]() |
| `available_slash_commands` | `Sequence[SlashCommand[Any]]` | Commands for completion [src/kimi_cli/ui/shell/prompt.py:497]() |

The session maintains:
- **History file** at `~/.kimi/user-history/{workdir_md5}.jsonl` [src/kimi_cli/ui/shell/prompt.py:501-520]()
- **Prompt mode** (`PromptMode.AGENT` or `PromptMode.SHELL`) [src/kimi_cli/ui/shell/prompt.py:508]()
- **Thinking toggle** for extended reasoning [src/kimi_cli/ui/shell/prompt.py:509]()
- **Attachment parts** for images/videos [src/kimi_cli/ui/shell/prompt.py:510-511]()

Sources: [src/kimi_cli/ui/shell/prompt.py:492-673]()

## Prompt Modes

The session operates in one of two modes, toggled via Ctrl-X:

**PromptMode Enum** [src/kimi_cli/ui/shell/prompt.py:15-16]():

```python
class PromptMode(Enum):
    AGENT = "agent"  # Normal agent interaction with completions
    SHELL = "shell"  # Raw shell command mode
```

**Mode behavior:**

| Aspect | AGENT Mode | SHELL Mode |
|--------|------------|------------|
| Prompt symbol | `✨` (or `💫` if thinking) [src/kimi_cli/ui/shell/prompt.py:79-81]() | `$` [src/kimi_cli/ui/shell/prompt.py:80]() |
| Completions | Enabled (slash commands, file mentions) | Disabled [src/kimi_cli/ui/shell/prompt.py:624-640]() |
| Thinking toggle | Available via Tab | Not available [src/kimi_cli/ui/shell/prompt.py:585-595]() |
| Processing | Sent to agent via `run_soul()` | Executed as shell command |

The mode is displayed in the bottom toolbar [src/kimi_cli/ui/shell/prompt.py:786-790]() and affects the completer assignment [src/kimi_cli/ui/shell/prompt.py:624-640]().

Sources: [src/kimi_cli/ui/shell/prompt.py:15-16](), [src/kimi_cli/ui/shell/prompt.py:618-622](), [src/kimi_cli/ui/shell/prompt.py:786-790]()

## Key Bindings

Key bindings are registered during `CustomPromptSession` initialization [src/kimi_cli/ui/shell/prompt.py:532-596]():

**Key Binding Reference**

| Key | Condition | Action | Location |
|-----|-----------|--------|----------|
| **Ctrl-X** | Always | Toggle between AGENT and SHELL modes | [src/kimi_cli/ui/shell/prompt.py:547-553]() |
| **Shift-Tab** | AGENT mode | Toggle plan mode (read-only research) | [src/kimi_cli/ui/shell/prompt.py:58]() |
| **Tab** | AGENT mode, no completions | Toggle thinking mode on/off | [src/kimi_cli/ui/shell/prompt.py:585-595]() |
| **Ctrl-O** | Always | Edit in external editor ($VISUAL/$EDITOR) | [src/kimi_cli/ui/shell/prompt.py:575-582]() |
| **Ctrl-V** | Always | Paste text or image from clipboard | [src/kimi_cli/ui/shell/prompt.py:567-572]() |
| **Ctrl-J** / **Alt-Enter** | Always | Insert newline character | [src/kimi_cli/ui/shell/prompt.py:557-561]() |
| **Enter** | Completions visible | Accept first completion | [src/kimi_cli/ui/shell/prompt.py:536-545]() |
| **Ctrl-D** | Always | Exit (EOFError) | [src/kimi_cli/ui/shell/__init__.py:220]() |
| **Ctrl-C** | Always | Interrupt current command | [src/kimi_cli/ui/shell/__init__.py:227]() |

The thinking mode toggle [src/kimi_cli/ui/shell/prompt.py:585-595]() checks `model_capabilities` to ensure the LLM supports extended reasoning before enabling. When toggled, a toast notification appears via toast helpers [src/kimi_cli/ui/shell/prompt.py:469-475]().

Sources: [src/kimi_cli/ui/shell/prompt.py:532-596](), [src/kimi_cli/ui/shell/__init__.py:215-230]()

## Completion System

The completion system provides context-aware suggestions for slash commands and file paths. Completers are composed via `merge_completers()` [src/kimi_cli/ui/shell/prompt.py:523-530]().

**Completion Architecture**

```mermaid
graph TB
    MergedCompleters["merge_completers"]
    
    subgraph "SlashCommandCompleterSubsystem"
        SlashCompleterClass["SlashCommandCompleter"]
        SlashLogic["Match by primary name or alias"]
        SlashCommands["available_slash_commands"]
    end
    
    subgraph "LocalFileMentionCompleterSubsystem"
        FileCompleterClass["LocalFileMentionCompleter"]
        FileLogic["Trigger: @ and rank matches"]
        FileIgnore["Ignore cache and build paths"]
    end
    
    MergedCompleters --> SlashCompleterClass
    MergedCompleters --> FileCompleterClass
    
    SlashCompleterClass --> SlashLogic
    SlashLogic --> SlashCommands
    
    FileCompleterClass --> FileLogic
    FileLogic --> FileIgnore
```

Sources: [src/kimi_cli/ui/shell/prompt.py:89-353]()

### SlashCommandCompleter

`SlashCommandCompleter` [src/kimi_cli/ui/shell/prompt.py:89-166]() offers completions for commands starting with `/`. It displays each command as `/name` with the description as metadata.

**Activation:** Only when the last token starts with `/` and there's no text after the cursor [src/kimi_cli/ui/shell/prompt.py:121-133]().

Sources: [src/kimi_cli/ui/shell/prompt.py:89-166]()

### LocalFileMentionCompleter

`LocalFileMentionCompleter` [src/kimi_cli/ui/shell/prompt.py:163-353]() offers fuzzy file path completions triggered by `@`. It indexes workspace files while ignoring common cache and build directories.

**Key features:**

| Feature | Details |
|---------|---------|
| Trigger | `@` character not preceded by alphanumeric or special chars |
| Ranking | Basename prefix matches ranked first, then fuzzy matches |
| Ignored patterns | `node_modules`, `.git`, `__pycache__`, `dist`, etc. |

Sources: [src/kimi_cli/ui/shell/prompt.py:163-353]()

## Input Processing Flow

When `CustomPromptSession.prompt_next()` returns, the `Shell` class routes the input based on its content:

**Input Routing Decision Tree**

```mermaid
graph TD
    Prompt["CustomPromptSession.prompt_next"]
    
    CheckEmpty{"user_input.command empty?"}
    CheckExit{"command in exit/quit?"}
    CheckMode{"user_input.mode == SHELL?"}
    CheckSlash{"parse_slash_command_call matches?"}
    
    RunShell["_run_shell_command"]
    RunSlashShell["_run_slash_command Shell-level"]
    RunSlashSoul["run_soul_command Soul-level"]
    RunAgent["run_soul_command Agent Loop"]
    
    Skip["Skip"]
    Exit["Exit Loop"]
    
    Prompt --> CheckEmpty
    CheckEmpty -->|Yes| Skip
    CheckEmpty -->|No| CheckExit
    CheckExit -->|Yes| Exit
    CheckExit -->|No| CheckMode
    CheckMode -->|Yes| RunShell
    CheckMode -->|No| CheckSlash
    CheckSlash -->|Yes, Shell-level| RunSlashShell
    CheckSlash -->|Yes, Soul-level| RunSlashSoul
    CheckSlash -->|No| RunAgent
```

Sources: [src/kimi_cli/ui/shell/__init__.py:184-310](), [src/kimi_cli/ui/shell/__init__.py:403-546]()

### Shell Command Execution

`_run_shell_command()` [src/kimi_cli/ui/shell/__init__.py:403-438]() executes raw shell commands in the foreground:

1. Parse command with `shlex.split()` to inspect parameters [src/kimi_cli/ui/shell/__init__.py:408-416]()
2. Install SIGINT handler to terminate subprocess on Ctrl-C [src/kimi_cli/ui/shell/__init__.py:422-428]()
3. Create subprocess via `asyncio.create_subprocess_shell()` [src/kimi_cli/ui/shell/__init__.py:432]()
4. Wait for completion [src/kimi_cli/ui/shell/__init__.py:433]()

Sources: [src/kimi_cli/ui/shell/__init__.py:403-438]()

### Slash Command Dispatch

`_run_slash_command()` [src/kimi_cli/ui/shell/__init__.py:440-473]() routes slash commands:

1. Parse with `parse_slash_command_call()` to extract name and args [src/kimi_cli/ui/shell/__init__.py:441]()
2. Look up in shell slash registries [src/kimi_cli/ui/shell/__init__.py:451]()
3. If not found, treat as soul-level command [src/kimi_cli/ui/shell/__init__.py:452-455]()
4. Execute handler, awaiting if it returns `Awaitable` [src/kimi_cli/ui/shell/__init__.py:464-466]()

Shell-level commands include `/sessions`, `/model`, `/help`, and configuration reloads [src/kimi_cli/ui/shell/setup.py:207-212](), as well as context debugging via `/debug` [src/kimi_cli/ui/shell/debug.py:148-190]().

Sources: [src/kimi_cli/ui/shell/__init__.py:440-473](), [src/kimi_cli/ui/shell/slash.py:45-46](), [src/kimi_cli/ui/shell/setup.py:207-212](), [src/kimi_cli/ui/shell/debug.py:148-190]()

### Agent Command Execution

`run_soul_command()` [src/kimi_cli/ui/shell/__init__.py:475-546]() runs the agent loop:

1. Set thinking mode if `UserInput.thinking` differs from current [src/kimi_cli/ui/shell/__init__.py:502-503]()
2. Create cancel event for interruption [src/kimi_cli/ui/shell/__init__.py:492]()
3. Call `run_soul()` with visualization loop [src/kimi_cli/ui/shell/__init__.py:505-515]()
4. Handle exceptions like `LLMNotSet`, API status errors, and cancellations [src/kimi_cli/ui/shell/__init__.py:517-539]()

Sources: [src/kimi_cli/ui/shell/__init__.py:475-546]()

## Visual Feedback and Status

The Shell provides continuous feedback through multiple channels:

**Feedback Components**

| Component | Purpose | Location |
|-----------|---------|----------|
| **Bottom toolbar** | Shows time, mode, context usage, shortcuts | [src/kimi_cli/ui/shell/prompt.py:775-830]() |
| **Toast system** | Temporary notifications (updates, thinking toggle) | [src/kimi_cli/ui/shell/prompt.py:441-475]() |
| **Welcome panel** | Logo, session info, update notice | [src/kimi_cli/ui/shell/__init__.py:311-348]() |
| **Live visualization** | Streams agent responses, tool calls, approvals | [src/kimi_cli/ui/shell/visualize.py]() |

### Bottom Toolbar

The toolbar [src/kimi_cli/ui/shell/prompt.py:775-830]() is rendered via `_render_bottom_toolbar()` and refreshed periodically [src/kimi_cli/ui/shell/prompt.py:423]():

**Toolbar layout (left to right):**
1. Current time (`HH:MM`) [src/kimi_cli/ui/shell/prompt.py:785]()
2. Mode (`agent`, `agent (think)`, or `shell`) [src/kimi_cli/ui/shell/prompt.py:786-790]()
3. Active toast or shortcut hints [src/kimi_cli/ui/shell/prompt.py:804-814]()
4. Context usage percentage (right-aligned) [src/kimi_cli/ui/shell/prompt.py:821-825]()

Sources: [src/kimi_cli/ui/shell/prompt.py:775-830]()

### Toast Notifications

The toast system [src/kimi_cli/ui/shell/prompt.py:426-475]() displays temporary messages with configurable duration and topic grouping. Toasts are decremented during each toolbar refresh cycle [src/kimi_cli/ui/shell/prompt.py:799-801]().

Sources: [src/kimi_cli/ui/shell/prompt.py:426-475]()

## History Management

User input history persists across sessions, stored per working directory.

**History implementation:**

| Aspect | Details | Location |
|--------|---------|----------|
| Storage format | JSONL at `~/.kimi/user-history/{workdir_md5}.jsonl` | [src/kimi_cli/ui/shell/prompt.py:501-504]() |
| Entry schema | `_HistoryEntry(content: str)` | [src/kimi_cli/ui/shell/prompt.py:355-356]() |
| Deduplication | Consecutive identical entries skipped | [src/kimi_cli/ui/shell/prompt.py:759-761]() |
| Loading | Parsed during `CustomPromptSession.__init__()` | [src/kimi_cli/ui/shell/prompt.py:513-520]() |
| Appending | After each `prompt_next()` call | [src/kimi_cli/ui/shell/prompt.py:723]() |

The history is loaded into `InMemoryHistory` [src/kimi_cli/ui/shell/prompt.py:514]() for use by `prompt_toolkit`.

Sources: [src/kimi_cli/ui/shell/prompt.py:359-394](), [src/kimi_cli/ui/shell/prompt.py:501-520](), [src/kimi_cli/ui/shell/prompt.py:754-773]()

## Attachment Support

`CustomPromptSession` supports pasting images from the clipboard via Ctrl-V:

**Image paste flow** [src/kimi_cli/ui/shell/prompt.py:674-715]():

1. Key binding triggers `_try_paste_image()` [src/kimi_cli/ui/shell/prompt.py:567-572]()
2. Attempt to grab image from clipboard [src/kimi_cli/ui/shell/prompt.py:677]()
3. Check `"image_in"` capability [src/kimi_cli/ui/shell/prompt.py:692-694]()
4. Generate attachment ID and encode as base64 PNG [src/kimi_cli/ui/shell/prompt.py:696-704]()
5. Create `ImageURLPart` with data URI [src/kimi_cli/ui/shell/prompt.py:700-704]()
6. Store in attachment storage dict [src/kimi_cli/ui/shell/prompt.py:705]()
7. Insert placeholder in input text [src/kimi_cli/ui/shell/prompt.py:712-714]()

When `prompt_next()` returns, placeholders are parsed [src/kimi_cli/ui/shell/prompt.py:726-745]() and replaced with actual content part instances in `UserInput.content` [src/kimi_cli/ui/shell/prompt.py:747-751]().

Sources: [src/kimi_cli/ui/shell/prompt.py:674-715](), [src/kimi_cli/ui/shell/prompt.py:726-752]()

---

# Page: Live Visualization and Feedback

# Live Visualization and Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/tools/display.py](src/kimi_cli/tools/display.py)
- [src/kimi_cli/ui/shell/console.py](src/kimi_cli/ui/shell/console.py)
- [src/kimi_cli/ui/shell/visualize/_interactive.py](src/kimi_cli/ui/shell/visualize/_interactive.py)
- [src/kimi_cli/ui/shell/visualize/_live_view.py](src/kimi_cli/ui/shell/visualize/_live_view.py)
- [src/kimi_cli/utils/diff.py](src/kimi_cli/utils/diff.py)
- [src/kimi_cli/utils/rich/diff_render.py](src/kimi_cli/utils/rich/diff_render.py)
- [src/kimi_cli/utils/rich/markdown.py](src/kimi_cli/utils/rich/markdown.py)
- [tests/ui_and_conv/test_empty_think_part_indicator.py](tests/ui_and_conv/test_empty_think_part_indicator.py)
- [tests/ui_and_conv/test_render_to_ansi.py](tests/ui_and_conv/test_render_to_ansi.py)
- [tests/ui_and_conv/test_shell_prompt_echo.py](tests/ui_and_conv/test_shell_prompt_echo.py)
- [tests/ui_and_conv/test_shell_run_placeholders.py](tests/ui_and_conv/test_shell_run_placeholders.py)
- [tests/ui_and_conv/test_slash_completer.py](tests/ui_and_conv/test_slash_completer.py)
- [tests/ui_and_conv/test_visualize_running_prompt.py](tests/ui_and_conv/test_visualize_running_prompt.py)
- [tests/utils/test_diff_render.py](tests/utils/test_diff_render.py)
- [tests/utils/test_diff_utils.py](tests/utils/test_diff_utils.py)
- [tests/utils/test_slash_command.py](tests/utils/test_slash_command.py)

</details>



## Purpose and Scope

This document explains the live visualization system that provides real-time feedback during agent execution in Shell mode. The visualization system consumes messages from the Wire protocol and renders them as interactive, dynamically updating displays using the `rich` and `prompt_toolkit` libraries.

The system handles streaming content (text and thinking), asynchronous tool execution (including nested subagents), and interactive approval/question gates without blocking the agent's background progress unless user input is required.

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:4-7](), [src/kimi_cli/ui/shell/visualize/_live_view.py:127-162]()

---

## System Architecture

The visualization system acts as a bridge between the agent execution loop (`KimiSoul`) and the user interface, consuming `WireMessage` events and rendering them in real-time.

```mermaid
graph TB
    Soul["KimiSoul<br/>(src/kimi_cli/soul/agent.py)"]
    Wire["WireUISide<br/>(src/kimi_cli/wire/__init__.py)"]
    Visualize["visualize()<br/>_LiveView / _PromptLiveView<br/>(src/kimi_cli/ui/shell/visualize/...)"]
    RichLive["rich.live.Live<br/>Display"]
    PTK["CustomPromptSession<br/>(src/kimi_cli/ui/shell/prompt.py)"]
    
    Soul -->|"wire_send()"| Wire
    Wire -->|"receive()"| Visualize
    Visualize -->|"compose()"| RichLive
    PTK -->|"KeyEvent"| Visualize
    Visualize -->|"ApprovalResponse"| Wire
    Wire -->|"resolve_request()"| Soul
    
    subgraph "Renderable Blocks"
        ContentBlock["_ContentBlock<br/>(src/kimi_cli/ui/shell/visualize/_blocks.py)"]
        ToolCallBlock["_ToolCallBlock<br/>(src/kimi_cli/ui/shell/visualize/_blocks.py)"]
        StatusBlock["_StatusBlock<br/>(src/kimi_cli/ui/shell/visualize/_blocks.py)"]
    end
    
    subgraph "Interactive Modals"
        ApprovalPanel["ApprovalRequestPanel<br/>(src/kimi_cli/ui/shell/visualize/_approval_panel.py)"]
        QuestionPanel["QuestionRequestPanel<br/>(src/kimi_cli/ui/shell/visualize/_question_panel.py)"]
        BtwPanel["_BtwModalDelegate<br/>(src/kimi_cli/ui/shell/visualize/_btw_panel.py)"]
    end
    
    Visualize --> ContentBlock
    Visualize --> ToolCallBlock
    Visualize --> ApprovalPanel
    Visualize --> QuestionPanel
    Visualize --> BtwPanel
```

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:4-7](), [src/kimi_cli/ui/shell/visualize/_live_view.py:127-162](), [src/kimi_cli/ui/shell/visualize/_interactive.py:54-91]()

---

## Core Components

### The `visualize()` Factory

The entry point for the visualization system. It creates either a `_LiveView` (Rich Live, non-interactive) or a `_PromptLiveView` (integrated with a `prompt_toolkit` session for interactive steering and modals).

```mermaid
flowchart TD
    Start["visualize(wire, ...)"]
    CheckPTK{"Has prompt_session?"}
    CreatePromptView["Create _PromptLiveView"]
    CreateBaseView["Create _LiveView"]
    RunLoop["view.visualize_loop(wire)"]
    
    Start --> CheckPTK
    CheckPTK -->|Yes| CreatePromptView
    CheckPTK -->|No| CreateBaseView
    CreatePromptView --> RunLoop
    CreateBaseView --> RunLoop
    
    subgraph "visualize_loop()"
        InitLive["Initialize rich.live.Live"]
        KbdListener["Start _keyboard_listener"]
        MsgLoop["while True: wire.receive()"]
        Dispatch["dispatch_wire_message(msg)"]
        Refresh["live.update(compose())"]
        
        InitLive --> KbdListener
        KbdListener --> MsgLoop
        MsgLoop --> Dispatch
        Dispatch --> Refresh
        Refresh --> MsgLoop
    end
```

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:183-210](), [tests/ui_and_conv/test_visualize_running_prompt.py:22-74]()

### The `_LiveView` and `_PromptLiveView` Classes

`_LiveView` manages the state of display components. `_PromptLiveView` extends this with `prompt_toolkit` integration for input routing and modals.

| Property | Type | Purpose |
|----------|------|---------|
| `_current_content_block` | `_ContentBlock \| None` | Accumulates text or thinking content parts. |
| `_tool_call_blocks` | `dict[str, _ToolCallBlock]` | Active tool calls, keyed by `tool_call_id`. |
| `_approval_request_queue` | `deque[ApprovalRequest]` | FIFO queue for pending approvals from concurrent agents. |
| `_current_approval_request_panel` | `ApprovalRequestPanel \| None` | The currently active approval UI component. |
| `_status_block` | `_StatusBlock` | Context usage and token tracking info. |
| `_queued_messages` | `list[UserInput]` | Messages held during a turn to be sent after completion. |

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:127-162](), [src/kimi_cli/ui/shell/visualize/_interactive.py:54-91]()

---

## Content Block Rendering

### Incremental Markdown Commitment

The `_ContentBlock` class manages the display of streaming text. To prevent visual artifacts, the system uses a `NEUTRAL_MARKDOWN_THEME` that strips background colors and standard Rich styling that might conflict with terminal backgrounds.

- **`NEUTRAL_MARKDOWN_THEME`**: Explicitly overrides `markdown.code` and `markdown.code_block` to have no background color, preventing styling issues on non-black terminals. [src/kimi_cli/ui/shell/console.py:11-39]()
- **Thinking Blocks**: Thinking content is handled via `ThinkPart`. The UI shows a compact `Thinking` label with animated status and elapsed time. [src/kimi_cli/ui/shell/visualize/_live_view.py:68](), [tests/ui_and_conv/test_empty_think_part_indicator.py:65-68]()
- **Empty ThinkPart Handling**: An empty `ThinkPart` (often sent by models like Anthropic as a block-start) triggers the thinking indicator immediately to ensure responsiveness. [tests/ui_and_conv/test_empty_think_part_indicator.py:55-70]()
- **ANSI Integration**: `render_to_ansi` converts Rich renderables to ANSI strings for `prompt_toolkit`. It includes a specialized regex `_OSC8_RE` to wrap OSC 8 hyperlink markers in `\x01...\x02` (ZeroWidthEscape) so they are passed raw to the terminal, enabling clickable links. [src/kimi_cli/ui/shell/console.py:80-109]()

Sources: [src/kimi_cli/ui/shell/console.py:11-109](), [tests/ui_and_conv/test_empty_think_part_indicator.py:55-70]()

### Tool Call Visualization

`_ToolCallBlock` manages the visualization of tool execution.

- **Headline Rendering**: Tool calls render with descriptive headlines and progress indicators. [src/kimi_cli/ui/shell/visualize/_live_view.py:148-149]()
- **Status Indicators**: During turn gaps or when waiting for tool results, a "moon" spinner (`Spinner("moon", "")`) provides visual feedback of agent activity. [src/kimi_cli/ui/shell/visualize/_live_view.py:140](), [tests/ui_and_conv/test_empty_think_part_indicator.py:191-203]()

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:140-149](), [tests/ui_and_conv/test_empty_think_part_indicator.py:191-203]()

### Diff Rendering

The system provides robust diff rendering capabilities for displaying changes to files, particularly within approval panels.

- **`collect_diff_hunks`**: This function prepares diff data from `DiffDisplayBlock` objects, which are generated by tools like `WriteFile`. It uses `difflib.SequenceMatcher` to compare old and new text, producing a list of `DiffLine` objects categorized as `CONTEXT`, `ADD`, or `DELETE`. [src/kimi_cli/utils/rich/diff_render.py:3-7](), [src/kimi_cli/utils/rich/diff_render.py:20-48](), [src/kimi_cli/utils/rich/diff_render.py:55-126]()
- **Syntax Highlighting**: `_make_highlighter` creates a `KimiSyntax` instance based on the file extension to apply appropriate syntax highlighting to the code within the diff. [src/kimi_cli/utils/rich/diff_render.py:134-137]()
- **Inline Diff**: For lines that are similar enough (`_INLINE_DIFF_MIN_RATIO`), the system attempts to perform an inline diff, highlighting character-level changes within a line. This is managed by `_apply_inline_diff`. [src/kimi_cli/utils/rich/diff_render.py:24](), [src/kimi_cli/utils/rich/diff_render.py:184-187]()
- **`render_diff_panel`**: Renders a full diff with a `rich.panel.Panel` and `rich.table.Table`, including background colors for added/deleted lines. This is used for detailed diff views, such as in the pager. [src/kimi_cli/utils/rich/diff_render.py:3-7]()
- **`render_diff_preview`**: Provides a compact, changed-lines-only preview of the diff, suitable for approval panels. It limits the number of displayed changed lines to `MAX_PREVIEW_CHANGED_LINES`. [src/kimi_cli/utils/rich/diff_render.py:3-7](), [src/kimi_cli/utils/rich/diff_render.py:26]()

Sources: [src/kimi_cli/utils/rich/diff_render.py:3-187](), [src/kimi_cli/tools/display.py:10-11]()

---

## Interactive Feedback and Safety

### Approval and Question Gates

When the agent triggers a tool requiring approval (e.g., `WriteFile`) or asks a question, the UI injects a modal panel.

**Approval Lifecycle**
1. `ApprovalRequest` is queued in `_LiveView`. [src/kimi_cli/ui/shell/visualize/_live_view.py:151-155]()
2. `ApprovalRequestPanel` renders with options. [src/kimi_cli/ui/shell/visualize/_approval_panel.py:28-31]()
3. **Interactive Response**: Users can interact with the panel to approve or reject. [src/kimi_cli/ui/shell/visualize/_live_view.py:192-205]()
4. **Pager Support**: Large payloads (like diffs or long question bodies) can be expanded into a pager using `CTRL+E`. [src/kimi_cli/ui/shell/visualize/_live_view.py:199-205]()

**Question Lifecycle**
1. `QuestionRequest` is queued in `_LiveView`. [src/kimi_cli/ui/shell/visualize/_live_view.py:157-158]()
2. `QuestionRequestPanel` renders with the question and possible options. [src/kimi_cli/ui/shell/visualize/_question_panel.py:39-43]()
3. **Interactive Response**: Users can select an option or provide free-form input. [src/kimi_cli/ui/shell/visualize/_question_panel.py:40-43]()
4. **`QuestionPromptDelegate`**: This delegate handles the interaction logic for questions, including allowing text input for "other" answers and managing submission. [tests/ui_and_conv/test_visualize_running_prompt.py:137-156]()

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:151-158](), [src/kimi_cli/ui/shell/visualize/_live_view.py:192-205](), [src/kimi_cli/ui/shell/visualize/_approval_panel.py:28-31](), [src/kimi_cli/ui/shell/visualize/_question_panel.py:39-43](), [tests/ui_and_conv/test_visualize_running_prompt.py:137-156]()

### Input Routing: Queue vs. Steer

During an active turn, user input is classified and routed:

| Action | Logic | Behavior |
|--------|-------|----------|
| **Queue** | Default (Enter) | Message is buffered in `_queued_messages` and sent after the turn ends. [src/kimi_cli/ui/shell/visualize/_interactive.py:58-60]() |
| **Steer** | `Ctrl+S` | Message is injected immediately into the running turn's context. Local steer inputs are echoed with a "✨" prefix. [src/kimi_cli/ui/shell/visualize/_interactive.py:61-62](), [tests/ui_and_conv/test_visualize_running_prompt.py:176-194]() |
| **BTW** | `/btw` | Triggers `_BtwModalDelegate`. This replaces the prompt line and runs a side-task via `_btw_runner`. [src/kimi_cli/ui/shell/visualize/_interactive.py:93-96](), [src/kimi_cli/ui/shell/visualize/_interactive.py:139-162]() |

Sources: [src/kimi_cli/ui/shell/visualize/_interactive.py:54-96](), [tests/ui_and_conv/test_visualize_running_prompt.py:176-194]()

---

## Visualization Loop and Dispatch

The `visualize_loop` consumes `WireMessage` objects and updates the `rich.live.Live` display.

```mermaid
graph TD
    Msg["WireMessage"]
    Dispatch{"dispatch_wire_message()"}
    
    Msg --> Dispatch
    Dispatch -->|StepBegin| Reset["Clear current blocks, show moon spinner"]
    Dispatch -->|ContentPart| Append["_ContentBlock.append()"]
    Dispatch -->|ToolCall| NewTool["Create _ToolCallBlock"]
    Dispatch -->|ApprovalRequest| QueueAppr["_LiveView.request_approval()"]
    Dispatch -->|CompactionBegin| CompSpinner["Show 'Compacting...'"]
    Dispatch -->|StatusUpdate| UpdateStat["Update _status_block"]
```

**Step Retries**: If a step fails due to rate limits or server errors, `StepRetry` events update the UI with the retry reason, attempt count, and wait time. Retries clear partial content and tool blocks from the current step. [src/kimi_cli/ui/shell/visualize/_live_view.py:82-102](), [tests/ui_and_conv/test_empty_think_part_indicator.py:141-160]()

Sources: [src/kimi_cli/ui/shell/visualize/_live_view.py:82-102](), [tests/ui_and_conv/test_empty_think_part_indicator.py:141-160]()

---

## Console and Pager Utilities

The system includes specialized terminal handling to ensure clean output:

- **`_KimiPager`**: A custom pager that strips `MANPAGER` from the environment. This prevents man-specific pipelines (like `bat -l man`) from mangling the ANSI rich-text emitted by Kimi. [src/kimi_cli/ui/shell/console.py:44-61]()
- **`_KimiConsole`**: A `rich.console.Console` subclass that defaults to using `_KimiPager` for all paged output. [src/kimi_cli/ui/shell/console.py:63-74]()

Sources: [src/kimi_cli/ui/shell/console.py:44-77]()

---

# Page: Print Mode - Scriptable Output

# Print Mode - Scriptable Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/print-mode.md](docs/en/customization/print-mode.md)
- [docs/zh/customization/print-mode.md](docs/zh/customization/print-mode.md)
- [src/kimi_cli/ui/print/visualize.py](src/kimi_cli/ui/print/visualize.py)

</details>



Print Mode provides a non-interactive interface for running Kimi CLI in automated scripts, CI/CD pipelines, and programmatic contexts. Unlike interactive Shell Mode, Print Mode reads commands from `stdin` or command-line arguments and outputs execution results in machine-parsable formats.

For interactive usage, see Shell Mode [docs/en/customization/print-mode.md:1-21](). For IDE integration, see ACP Mode [src/kimi_cli/ui/acp/__init__.py:90-99](). For low-level IPC, see Wire Mode [src/kimi_cli/ui/print/__init__.py:36-62]().

## Architecture Overview

Print Mode is implemented by the `Print` class in `src/kimi_cli/ui/print/__init__.py`, which coordinates command input, soul execution, and output formatting [src/kimi_cli/ui/print/__init__.py:36-62](). It bridges the CLI invocation layer and the `Soul` execution engine (`run_soul`) [src/kimi_cli/ui/print/__init__.py:93-100]().

Title: "Print Mode Architecture (Natural Language to Code Entity Space)"
```mermaid
graph TB
    subgraph "CLI Entry"
        CLI["CLI Entry Point<br/>src/kimi_cli/cli.py"]
    end

    subgraph "UI Layer"
        PrintClass["class Print<br/>src/kimi_cli/ui/print/__init__.py"]
        Visualize["visualize()<br/>src/kimi_cli/ui/print/visualize.py"]
    end

    subgraph "Execution Core"
        RunSoul["run_soul()<br/>src/kimi_cli/soul/__init__.py"]
        KimiSoul["class KimiSoul<br/>src/kimi_cli/soul/kimisoul.py"]
    end
    
    stdin["stdin<br/>(text or stream-json)"]
    stdout["stdout<br/>(text or stream-json)"]
    
    CLI -->|"instantiates"| PrintClass
    stdin -->|"_read_next_command()"| PrintClass
    PrintClass -->|"calls"| RunSoul
    RunSoul -->|"drives"| KimiSoul
    RunSoul -->|"emits WireMessage"| Visualize
    Visualize -->|"writes to"| stdout
    
    PrintClass -->|"configures"| Visualize
```

Sources: [src/kimi_cli/ui/print/__init__.py:36-100](), [src/kimi_cli/soul/__init__.py:179-202](), [docs/en/customization/print-mode.md:1-21]()

## Execution Lifecycle and Background Tasks

The `Print.run()` method manages the lifecycle of a non-interactive turn. It installs signal handlers for `SIGINT` using `install_sigint_handler` and ingests commands from `stdin` when no explicit command flag is specified [src/kimi_cli/ui/print/__init__.py:63-75]().

### Background Task Management
Print Mode ensures that background tasks (such as background agents or deferred indexing work) are handled before the CLI process exits:
*   **Wait Ceiling**: If `keep_alive_on_exit` is disabled, `Print` blocks until background tasks reach terminal states or hit a `wait_cap` derived from `print_wait_ceiling_s` inside `Config.background` [src/kimi_cli/ui/print/__init__.py:118-158]().
*   **Reconciliation**: While waiting, it actively drives `reconcile()` to recover workers and dispatch terminal notifications since the standard notification pump within `run_soul` is inactive [src/kimi_cli/ui/print/__init__.py:162-166]().

Sources: [src/kimi_cli/ui/print/__init__.py:63-166](), [src/kimi_cli/background/models.py:20-20](), [src/kimi_cli/utils/signals.py:1-33]()

## Output and Visualization

The `visualize()` function located in `src/kimi_cli/ui/print/visualize.py` converts `WireMessage` events into the requested output format. It consumes messages from a `Wire` instance via `wire.ui_side` and feeds them into specialized `Printer` implementations [src/kimi_cli/ui/print/visualize.py:169-183](), [src/kimi_cli/wire/__init__.py:39-49]().

### Printer Implementations

The subsystem relies on the `Printer` protocol to dictate how messages are buffered and written [src/kimi_cli/ui/print/visualize.py:24-26]().

| Class | Format | Behavior |
|-------|--------|----------|
| `TextPrinter` | `text` | Directly prints `WireMessage` objects using `rich.print` [src/kimi_cli/ui/print/visualize.py:34-39](). |
| `JsonPrinter` | `stream-json` | Buffers `ContentPart` and `ToolCall` elements, flushing them as a unified `Message` JSON object upon boundaries like `StepBegin` or `ToolResult` [src/kimi_cli/ui/print/visualize.py:42-80](). |
| `FinalOnlyTextPrinter` | `text` | Buffers content selectively and extracts plain text solely when flushed at session completion [src/kimi_cli/ui/print/visualize.py:122-143](). |
| `FinalOnlyJsonPrinter` | `stream-json` | Emits only the final assistant response as a JSON payload, discarding intermediate steps and tool invocations [src/kimi_cli/ui/print/visualize.py:145-167](). |

Title: "Visualization Data Flow (Code Entity Space)"
```mermaid
graph TD
    Wire["class Wire<br/>src/kimi_cli/wire/__init__.py"]
    WireUI["WireUISide<br/>src/kimi_cli/wire/__init__.py"]
    Viz["visualize()<br/>src/kimi_cli/ui/print/visualize.py"]
    Printer["Printer Protocol<br/>(Text/Json/FinalOnly)"]
    Stdout["sys.stdout"]
    
    Wire -->|"ui_side()"| WireUI
    WireUI -->|"receive() WireMessage"| Viz
    Viz -->|"feed(msg)"| Printer
    Printer -->|"_merge_content()"| Printer
    Printer -->|"flush() / print()"| Stdout
```

Sources: [src/kimi_cli/ui/print/visualize.py:1-194](), [src/kimi_cli/wire/__init__.py:115-128](), [docs/en/customization/print-mode.md:49-73]()

## Input Formats

Print Mode supports two primary input mechanisms to pass user commands to the underlying agent.

### Text Input
Users can provide commands via the `-p` flag (or `-c`) or stream plain text into `stdin` [src/kimi_cli/ui/print/__init__.py:73-75](). In this mode, assistant output is directed to `stdout` [docs/en/customization/print-mode.md:21]().

### Stream-JSON Input
When specifying `--input-format=stream-json`, the CLI accepts JSONL (JSON Lines) input streams. This enables multi-turn, programmatic interaction where callers can submit multiple user payloads over a single `stdin` channel [docs/en/customization/print-mode.md:77-83](). The method `Print._read_next_command()` parses these records [src/kimi_cli/ui/print/__init__.py:83-84]().

**Example User Message (JSON):**
```json
{"role": "user", "content": "Your question or instruction"}
```
[docs/en/customization/print-mode.md:91-93]()

## Error Handling and Exit Codes

Print Mode maps internal exceptions and provider errors to deterministic exit codes to simplify CI/CD error management [docs/en/customization/print-mode.md:132-140]().

| Exit Code | Meaning | Description |
|-----------|---------|-------------|
| `0` | Success | Task completed normally [src/kimi_cli/ui/print/__init__.py:81](). |
| `1` | Failure | Permanent errors: configuration issues, auth failures, or quota limits [docs/en/customization/print-mode.md:139](). |
| `75` | Retryable | Transient errors: 429 rate limits, 5xx server errors, or connection timeouts [docs/en/customization/print-mode.md:140](). |

Print Mode explicitly intercepts `ChatProviderError` exceptions from `kosong.chat_provider` (including `APITimeoutError`, `APIConnectionError`, and `APIStatusError`) to map network-level issues to retryable exit states [src/kimi_cli/ui/print/__init__.py:10-16]().

Sources: [src/kimi_cli/ui/print/__init__.py:81](), [src/kimi_cli/ui/print/__init__.py:10-16](), [docs/en/customization/print-mode.md:132-156]()

## Automation Features

### Auto-Approval
Print Mode is engineered for headless execution, which mandates that tool calls and interactive confirmations run without blocking. This is managed by the `Approval` component within the `Runtime` [src/kimi_cli/ui/print/__init__.py:92-99](). In Print Mode, all tool executions are implicitly auto-approved (activating YOLO/AFK behavior), and tools like `AskUserQuestion` are automatically dismissed or handled to prevent hanging [docs/en/customization/print-mode.md:20]().

### Final Message Only
The `--final-message-only` flag filters out intermediate tool logs, printing only the final text output of the assistant [src/kimi_cli/ui/print/__init__.py:55-61](). The `--quiet` flag acts as a shortcut for `--print --output-format text --final-message-only` [docs/en/customization/print-mode.md:43-47]().

Sources: [src/kimi_cli/ui/print/__init__.py:55-61](), [docs/en/customization/print-mode.md:17-48](), [tests/conftest.py:134-136]()

---

# Page: ACP Mode - IDE Integration

# ACP Mode - IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/wire-mode.md](docs/en/customization/wire-mode.md)
- [docs/en/reference/kimi-acp.md](docs/en/reference/kimi-acp.md)
- [docs/zh/customization/wire-mode.md](docs/zh/customization/wire-mode.md)
- [docs/zh/reference/kimi-acp.md](docs/zh/reference/kimi-acp.md)
- [src/kimi_cli/acp/convert.py](src/kimi_cli/acp/convert.py)
- [src/kimi_cli/acp/session.py](src/kimi_cli/acp/session.py)
- [src/kimi_cli/wire/protocol.py](src/kimi_cli/wire/protocol.py)
- [src/kimi_cli/wire/types.py](src/kimi_cli/wire/types.py)
- [tests/core/test_wire_message.py](tests/core/test_wire_message.py)
- [tests/ui_and_conv/test_acp_convert.py](tests/ui_and_conv/test_acp_convert.py)

</details>



## Purpose and Scope

This document covers the **Agent Client Protocol (ACP)** mode, which enables Kimi Code CLI integration with IDEs such as Zed and JetBrains. ACP mode provides a standardized JSON-RPC 2.0 interface for IDE extensions to interact with the agent, allowing developers to access Kimi's capabilities directly within their development environment.

The ACP server implementation resides primarily in `src/kimi_cli/acp/` and acts as a bridge between the Agent Client Protocol and Kimi's internal `KimiSoul` and `Wire` event systems. The `kimi acp` subcommand is the primary entry point for starting the server [docs/en/reference/kimi-acp.md:1-7]().

Sources: [src/kimi_cli/acp/session.py:1-49](), [docs/en/reference/kimi-acp.md:1-7]()

## Architecture Overview

ACP mode acts as a protocol adapter layer. It translates JSON-RPC requests from IDE extensions into internal operations and routes Kimi's `Wire` events back to the client as ACP content blocks or notifications.

### Data Flow and Entity Mapping

The following diagram maps the Natural Language concepts to the specific Code Entities used in the ACP implementation, bridging Natural Language Space to Code Entity Space.

**ACP Protocol Adapter Architecture**
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ExternalClient["External IDE Client"]
        ProtocolServer["Protocol Server"]
        ContentConverter["Content Conversion"]
        ExecutionRuntime["Execution Runtime"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        acpClient["acp.Client"]
        ACPServer["ACPServer in src/kimi_cli/acp/server.py"]
        ACPSession["ACPSession in src/kimi_cli/acp/session.py"]
        acp_blocks_to_content_parts["acp_blocks_to_content_parts in src/kimi_cli/acp/convert.py"]
        tool_result_to_acp_content["tool_result_to_acp_content in src/kimi_cli/acp/convert.py"]
        ACPKaos["ACPKaos in src/kimi_cli/acp/kaos.py"]
        KimiCLI["KimiCLI in src/kimi_cli/app.py"]
    end

    ExternalClient --> acpClient
    ProtocolServer --> ACPServer
    ContentConverter --> acp_blocks_to_content_parts
    ContentConverter --> tool_result_to_acp_content
    ExecutionRuntime --> ACPSession
    ExecutionRuntime --> ACPKaos
    ExecutionRuntime --> KimiCLI

    ACPServer --> ACPSession
    ACPSession --> KimiCLI
    acp_blocks_to_content_parts --> KimiCLI
    KimiCLI --> tool_result_to_acp_content
```

Sources: [src/kimi_cli/acp/server.py:30-36](), [src/kimi_cli/acp/session.py:1-49](), [src/kimi_cli/acp/convert.py:17-50](), [src/kimi_cli/wire/types.py:7-14]()

## ACP Server Implementation

The `ACPServer` class [src/kimi_cli/acp/server.py:30-36]() manages the global state of the ACP connection, including protocol negotiation and session tracking via the `sessions` dictionary [src/kimi_cli/acp/server.py:34]().

### Initialization and Capabilities

During the `initialize` call [src/kimi_cli/acp/server.py:42-48](), the server negotiates the protocol version using `negotiate_version` [src/kimi_cli/acp/server.py:49]() and declares its capabilities to the client via `acp.InitializeResponse` [src/kimi_cli/acp/server.py:98-113]().

| Capability | Supported | Description |
| :--- | :--- | :--- |
| `load_session` | Yes | Allows loading existing sessions by ID [src/kimi_cli/acp/server.py:101](). |
| `prompt_capabilities` | Image, Context | Supports multimodal input and embedded context [src/kimi_cli/acp/server.py:102-104](). |
| `mcp_capabilities` | HTTP | Supports Model Context Protocol via HTTP transport [src/kimi_cli/acp/server.py:105](). |
| `session_capabilities` | List, Resume | Supports querying and resuming agent states [src/kimi_cli/acp/server.py:106-109](). |

Sources: [src/kimi_cli/acp/server.py:42-113]()

### Terminal-Auth Flow

Kimi CLI implements a specialized "terminal-auth" flow to handle authentication within IDEs that may not have direct access to the user's browser or credentials.

1.  **Auth Check**: Before creating a session, `_check_auth()` [src/kimi_cli/acp/server.py:128-129]() verifies if valid tokens exist using `_check_token_usable()` [src/kimi_cli/acp/server.py:116-126]().
2.  **Error Response**: If tokens are missing or expired without a refresh token [src/kimi_cli/acp/server.py:121-125](), it raises `acp.RequestError.auth_required` [src/kimi_cli/acp/server.py:148]().
3.  **Client Instruction**: The error includes `auth_methods` [src/kimi_cli/acp/server.py:77-96]() with a `terminal` type [src/kimi_cli/acp/server.py:92](), instructing the IDE to run the `kimi login` command [src/kimi_cli/acp/server.py:82-83]().

Sources: [src/kimi_cli/acp/server.py:69-149](), [docs/en/reference/kimi-acp.md:21-25]()

## Session Management

When a client requests a new session via `new_session(cwd, ...)` [src/kimi_cli/acp/server.py:150-152](), the server:
1.  Creates a standard Kimi `Session` [src/kimi_cli/acp/server.py:160]().
2.  Initializes a `KimiCLI` instance with `ui_mode="acp"` [src/kimi_cli/acp/server.py:163-167]().
3.  Wraps it in an `ACPSession` [src/kimi_cli/acp/server.py:170]().
4.  Replaces standard tools with ACP-compatible versions via `replace_tools` [src/kimi_cli/acp/tools.py:1-10]().

Sources: [src/kimi_cli/acp/server.py:150-170](), [src/kimi_cli/acp/tools.py:1-10]()

### ACPSession Execution Loop

The `ACPSession.prompt()` method [src/kimi_cli/acp/session.py:155-204]() is the core execution loop. It iterates over the async generator returned by the CLI instance and translates `Wire` events into ACP messages.

**Wire Event to ACP Translation**

| Wire Event | ACP Action |
| :--- | :--- |
| `TextPart` | Sends text content blocks [src/kimi_cli/acp/convert.py:83-86]() |
| `ImageURLPart` | Converts to image content blocks [src/kimi_cli/acp/convert.py:23-30]() |
| `DiffDisplayBlock` | Maps to `FileEditToolCallContent` [src/kimi_cli/acp/convert.py:56-62]() |
| `ToolReturnValue` | Converted via `tool_result_to_acp_content` [src/kimi_cli/acp/convert.py:67-73]() |

Sources: [src/kimi_cli/acp/convert.py:17-128](), [src/kimi_cli/wire/types.py:7-14](), [src/kimi_cli/acp/session.py:155-204]()

## Tool Integration and Conversion

### Content and Display Conversion

The system converts internal `Wire` types to ACP-compatible formats:
*   **Prompt Conversion**: `acp_blocks_to_content_parts` [src/kimi_cli/acp/convert.py:17-18]() handles incoming text, images, and embedded resources.
*   **Embedded Resources**: `TextResourceContents` are wrapped in XML-like tags for the agent [src/kimi_cli/acp/convert.py:31-36]().
*   **Rich Displays**: `display_block_to_acp_content` [src/kimi_cli/acp/convert.py:53-55]() maps internal display blocks like `DiffDisplayBlock` to ACP tool call content.

Sources: [src/kimi_cli/acp/convert.py:17-128](), [tests/ui_and_conv/test_acp_convert.py:7-24]()

### ACP-Specific Tools and Process Management

In ACP mode, standard tools are replaced with versions that delegate to the client via the protocol.

Key behaviors:
*   **Terminal Output**: The server manages terminal execution through the client's capabilities [src/kimi_cli/acp/kaos.py:44-58]().
*   **Process Polling**: `ACPProcess` polls for terminal output and exit status via `terminal_output` and `wait_for_terminal_exit` [src/kimi_cli/acp/kaos.py:107-136]().
*   **Approval**: Clients can handle permission requests via `request_permission` [tests/acp/conftest.py:40-46]().

Sources: [src/kimi_cli/acp/kaos.py:44-163](), [tests/acp/conftest.py:40-96]()

## KAOS Backend for ACP

The `ACPKaos` class [src/kimi_cli/acp/kaos.py:165-168]() provides a KAOS backend that routes filesystem and process operations through the ACP protocol.

### KAOS Mapping and Execution Mapping

The following diagram maps the KAOS process and filesystem abstractions to the ACP process management classes.

**KAOS to ACP Process Routing**
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        TerminalExecution["Terminal Execution"]
        FilesystemOperations["Filesystem Operations"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        KaosInterface["Kaos Interface"]
        ACPKaos["ACPKaos in src/kimi_cli/acp/kaos.py"]
        ACPProcess["ACPProcess in src/kimi_cli/acp/kaos.py"]
        ACPRPCClient["acp.Client"]
    end

    TerminalExecution --> KaosInterface
    FilesystemOperations --> KaosInterface
    KaosInterface --> ACPKaos
    ACPKaos --> ACPProcess
    ACPProcess --> ACPRPCClient
```

*   **Process Execution**: `ACPProcess` adapts ACP terminal execution to the `KaosProcess` interface [src/kimi_cli/acp/kaos.py:44-47]().
*   **Capabilities**: It checks `client_capabilities` to determine if the client supports remote file reading or writing [src/kimi_cli/acp/kaos.py:183-186]().
*   **Fallback**: It uses `local_kaos` as a fallback for operations not supported by the ACP client [src/kimi_cli/acp/kaos.py:182]().

Sources: [src/kimi_cli/acp/kaos.py:13-189](), [src/kimi_cli/acp/server.py:169]()

## Sequence of a Prompt Request

This diagram illustrates the full lifecycle of a prompt request from an IDE through the ACP server.

**ACP Prompt Request Lifecycle**
```mermaid
sequenceDiagram
    participant IDE as "acp.Client"
    participant SRV as "ACPServer"
    participant SESS as "ACPSession"
    participant CLI as "KimiCLI"
    participant TOOL as "KimiToolset"

    IDE->>SRV: "prompt(session_id, prompt_blocks)"
    SRV->>SESS: "prompt(prompt_blocks)"
    SESS->>CLI: "run(user_input)"
    
    loop "Agent Execution Loop"
        CLI->>SESS: "Wire Event (Think/Text)"
        SESS->>IDE: "session_update (content)"
        
        CLI->>SESS: "Wire Event (ToolCall)"
        SESS->>IDE: "session_update (tool_call)"
        
        CLI->>TOOL: "Execute Tool"
        TOOL-->>CLI: "ToolReturnValue"
        
        CLI->>SESS: "Wire Event (ToolResult)"
        SESS->>IDE: "session_update (tool_result)"
    end
    
    CLI-->>SESS: "Generator Finished"
    SESS-->>SRV: "PromptResponse"
    SRV-->>IDE: "JSON-RPC Result"
```

Sources: [src/kimi_cli/acp/server.py:30-36](), [src/kimi_cli/acp/session.py:1-49](), [src/kimi_cli/wire/types.py:7-14]()

## MCP Integration

ACP mode supports Model Context Protocol servers. ACP-provided MCP server definitions are converted into Kimi's internal configuration.

*   **Transport**: Declares support for `http` transport in initialization [src/kimi_cli/acp/server.py:105]().
*   **Configuration**: Uses `acp_mcp_servers_to_mcp_config` to transform incoming server definitions [src/kimi_cli/acp/mcp.py:14]().

Sources: [src/kimi_cli/acp/server.py:105](), [src/kimi_cli/acp/mcp.py:14-20]()

---

# Page: Wire Mode - IPC Protocol

# Wire Mode - IPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/web/runner/process.py](src/kimi_cli/web/runner/process.py)
- [src/kimi_cli/wire/jsonrpc.py](src/kimi_cli/wire/jsonrpc.py)
- [src/kimi_cli/wire/server.py](src/kimi_cli/wire/server.py)
- [tests/core/test_auth_error_handling.py](tests/core/test_auth_error_handling.py)
- [tests/ui_and_conv/test_modal_lifecycle.py](tests/ui_and_conv/test_modal_lifecycle.py)
- [tests/web/test_session_error_recovery.py](tests/web/test_session_error_recovery.py)
- [tests_e2e/test_wire_approvals_tools.py](tests_e2e/test_wire_approvals_tools.py)
- [tests_e2e/test_wire_config.py](tests_e2e/test_wire_config.py)
- [tests_e2e/test_wire_prompt.py](tests_e2e/test_wire_prompt.py)
- [tests_e2e/test_wire_protocol.py](tests_e2e/test_wire_protocol.py)
- [tests_e2e/test_wire_sessions.py](tests_e2e/test_wire_sessions.py)
- [tests_e2e/test_wire_skills_mcp.py](tests_e2e/test_wire_skills_mcp.py)
- [tests_e2e/test_wire_steer.py](tests_e2e/test_wire_steer.py)

</details>



Wire Mode is Kimi Code CLI's low-level communication protocol designed for structured, bidirectional IPC (Inter-Process Communication) with external programs. It exposes the internal message-passing layer used by the agent core, enabling the development of custom UIs, IDE integrations (like ACP), and automated testing frameworks.

## Overview

Wire Mode implements a **JSON-RPC 2.0** server over standard input/output (stdio). It facilitates a request-response pattern for controlling the agent and an asynchronous event stream for real-time feedback [src/kimi_cli/wire/server.py:113-114]().

**Key Features:**
- **Bidirectional Async I/O**: Uses `asyncio.StreamReader` and `StreamWriter` with a 100MB buffer limit (`STDIO_BUFFER_LIMIT`) to handle large payloads, such as model outputs or tool data [src/kimi_cli/wire/server.py:60-66]().
- **JSONL Transport**: Messages are newline-delimited JSON strings read and written via `acp.stdio_streams` [src/kimi_cli/wire/server.py:116-117]().
- **State Management**: Integrates with `Soul` to execute agent turns, manage tool approvals via `ApprovalRuntime`, and handle steerable input [src/kimi_cli/wire/server.py:83-111]().
- **Root Wire Hub**: Supports a centralized hub for broadcasting events across different agent layers and subagents [src/kimi_cli/wire/server.py:118-120]().

Sources: [src/kimi_cli/wire/server.py:60-120]()

## Starting Wire Mode

Wire Mode is initialized via the `kimi --wire` command. This launches the `WireServer` which binds to the current `Soul` instance (typically a `KimiSoul`) [src/kimi_cli/wire/server.py:82-83]().

The server enters a loop that concurrently reads from `stdin` (`_read_loop`), writes to `stdout` (`_write_loop`), and monitors the agent's internal message queues via the `_root_hub_loop` [src/kimi_cli/wire/server.py:113-153]().

Sources: [src/kimi_cli/wire/server.py:82-153]()

## Protocol Architecture

The `WireServer` class manages the lifecycle of the IPC connection, dispatching inbound JSON-RPC calls to internal logic and streaming outbound events from the agent's execution loop.

### Code Entity Mapping: Protocol Flow

The following diagram illustrates how the `WireServer` bridges the external client to the internal `KimiSoul` and its `Runtime`.

```mermaid
graph TD
    subgraph "ExternalProcess"
        Client["Client (e.g., IDE, Test Runner)"] -->|JSONL (stdin)| ReadLoop["WireServer._read_loop"]
    end

    subgraph "WireServer [src/kimi_cli/wire/server.py]"
        ReadLoop --> Dispatcher["WireServer._dispatch_message"]
        Dispatcher --> PendingReqs["WireServer._pending_requests"]
        WriteQueue["WireServer._write_queue"] --> WriteLoop["WireServer._write_loop"]
        RootHubQueue["WireServer._root_hub_queue"] --> RootHubLoop["WireServer._root_hub_loop"]
    end

    subgraph "AgentCore [src/kimi_cli/soul/kimisoul.py]"
        Dispatcher -->|JSONRPCInMessage| KimiSoul["KimiSoul"]
        KimiSoul -->|WireMessage (Event/Request)| WriteQueue
        KimiSoul --> Runtime["KimiSoul.runtime"]
        Runtime -->|ApprovalRequest, QuestionRequest, HookRequest| WriteQueue
        Runtime --> RootWireHub["Runtime.root_wire_hub"]
    end

    RootWireHub --> RootHubQueue
    WriteLoop -->|JSONL (stdout)| Client
    PendingReqs -.->|Resolve Future| Toolset["KimiToolset"]
```
**Title:** "WireServer Data Flow and Component Interaction"

Sources: [src/kimi_cli/wire/server.py:82-111](), [src/kimi_cli/wire/server.py:155-186](), [src/kimi_cli/wire/jsonrpc.py:207-226]()

## JSON-RPC Methods

The protocol supports a specific set of methods defined in `JSONRPC_IN_METHODS` [src/kimi_cli/wire/jsonrpc.py:218]().

### `initialize` (Handshake KLIP-12)
Negotiates protocol version and registers external tools or hooks. This allows external clients to declare capabilities during the initial handshake [tests_e2e/test_wire_protocol.py:24-39]().

- **Direction**: Client → Server
- **Params**: `protocol_version`, `client` info, `external_tools` definitions, `hooks` subscriptions, and `capabilities` (e.g., `supports_question`, `supports_plan_mode`) [src/kimi_cli/wire/jsonrpc.py:107-114]().
- **Behavior**: Validates the handshake and sets up the server's state for the session. The current protocol version is `1.10` [tests_e2e/test_wire_protocol.py:39](). The server responds with its own capabilities, supported slash commands, and configured hooks [tests_e2e/test_wire_protocol.py:44-118](). If the client provides `external_tools` that conflict with built-in tools, they are rejected and reported in the response [tests_e2e/test_wire_protocol.py:125-150]().

### `prompt`
Starts a new agent turn.

- **Params**: `user_input` (string or `ContentPart` array) [src/kimi_cli/wire/jsonrpc.py:120-126]().
- **Behavior**: Initiates an agent turn. The server streams `event` notifications (like `TurnBegin`, `StepBegin`, `ContentPart`) during execution [tests_e2e/test_wire_prompt.py:34-98](). `user_input` can be a simple string or a list of `ContentPart` objects, supporting multimodal input like images and videos [tests_e2e/test_wire_prompt.py:147-209]().

### `steer`
Injects a message into an active turn to guide behavior while the agent is streaming.

- **Params**: `user_input` [src/kimi_cli/wire/jsonrpc.py:139-145]().
- **Behavior**: Allows guiding the LLM while a turn is in progress. If the server is not currently streaming, it returns an `INVALID_STATE` error [src/kimi_cli/wire/server.py:410-433]().

### `replay`
Replays history from the session logs.

- **Behavior**: Re-emits recorded events from `wire.jsonl` to the client to synchronize UI state [src/kimi_cli/wire/jsonrpc.py:133-137]().

### `set_plan_mode`
Toggles plan mode on or off.

- **Params**: `enabled` (boolean) [src/kimi_cli/wire/jsonrpc.py:152-155]().
- **Behavior**: Changes the agent's planning state.

### `cancel`
Cancels the current agent turn.

- **Behavior**: Stops the ongoing agent execution [src/kimi_cli/wire/jsonrpc.py:164-168]().

Sources: [src/kimi_cli/wire/jsonrpc.py:107-168](), [src/kimi_cli/wire/server.py:348-433](), [tests_e2e/test_wire_protocol.py:24-150](), [tests_e2e/test_wire_prompt.py:34-209]()

## Event Stream and Requests

The server communicates agent progress via `event` notifications and gates sensitive actions via `request` messages.

### Wire Message Hierarchy

The protocol distinguishes between passive events (streaming output) and active requests (requiring client response).

```mermaid
classDiagram
    direction LR
    class JSONRPCOutMessage {
        +method: "event" | "request"
        +params: Event | Request
    }
    class Event {
        <<interface>>
        +type: string
        +payload: JsonType
    }
    class Request {
        <<interface>>
        +type: string
        +payload: JsonType
    }

    JSONRPCOutMessage --> Event : "method='event'"
    JSONRPCOutMessage --> Request : "method='request'"

    Event <|-- TurnBegin
    Event <|-- TurnEnd
    Event <|-- StepBegin
    Event <|-- ContentPart
    Event <|-- ToolCall
    Event <|-- ToolResult
    Event <|-- StatusUpdate
    Event <|-- SubagentEvent
    Event <|-- CompactionBegin
    Event <|-- MCPLoadingBegin
    Event <|-- PlanDisplay
    Event <|-- ApprovalResponse
    Event <|-- QuestionResponse
    Event <|-- HookResponse
    Event <|-- Notification

    Request <|-- ApprovalRequest
    Request <|-- ToolCallRequest
    Request <|-- QuestionRequest
    Request <|-- HookRequest
```
**Title:** "Wire Protocol Message Types (Code Entities)"

Sources: [src/kimi_cli/wire/jsonrpc.py:174-205](), [src/kimi_cli/wire/types.py:24-36]()

### Server-to-Client Requests
When the agent requires external input, the `WireServer` sends a JSON-RPC request and tracks it in `_pending_requests` [src/kimi_cli/wire/server.py:97-98]().

1.  **`ApprovalRequest`**: Triggered by tools requiring user confirmation. Contains the request ID and action details [src/kimi_cli/wire/server.py:165-166](). The client must respond with an `ApprovalResponse` (e.g., "approve", "reject", "approve_for_session") [tests_e2e/test_wire_approvals_tools.py:88-91]().
2.  **`ToolCallRequest`**: Sent when the agent invokes an `ExternalTool` registered by the client during initialization [src/kimi_cli/wire/jsonrpc.py:190-194]().
3.  **`QuestionRequest`**: Used to present interactive questions to the user [src/kimi_cli/wire/server.py:28-30](). The client responds with `QuestionResponse` containing the user's answers [tests_e2e/test_wire_approvals_tools.py:400-403]().
4.  **`HookRequest`**: Triggered when a registered hook event (e.g., `PreToolUse`) occurs, allowing the client to intervene [src/kimi_cli/wire/jsonrpc.py:26-27]().

Sources: [src/kimi_cli/wire/server.py:97-166](), [src/kimi_cli/wire/jsonrpc.py:26-194](), [src/kimi_cli/wire/types.py:24-36](), [tests_e2e/test_wire_approvals_tools.py:88-91](), [tests_e2e/test_wire_approvals_tools.py:400-403]()

## Session Persistence

Wire mode sessions persist their state in a session directory, typically located under `~/.kimi/sessions/<work_dir_hash>/<session_id>` [tests_e2e/test_wire_sessions.py:23-26]().

Key files created:
- `context.jsonl`: Stores the conversation history (LLM messages) [tests_e2e/test_wire_sessions.py:75]().
- `wire.jsonl`: Stores the raw wire protocol events for replaying [tests_e2e/test_wire_sessions.py:76]().
- `state.json`: Stores session metadata and tool state [tests_e2e/test_wire_sessions.py:82]().

When continuing a session, new messages are appended to these files [tests_e2e/test_wire_sessions.py:120-121](). Clearing the context (`/clear`) effectively rotates the context, starting a new logical conversation while preserving the session ID [tests_e2e/test_wire_sessions.py:171-205]().

Sources: [tests_e2e/test_wire_sessions.py:23-205]()

## Error Handling

Wire Mode uses specific error codes defined in `ErrorCodes` to indicate agent-state issues:

| Code | Constant | Description |
| :--- | :--- | :--- |
| `-32700` | `PARSE_ERROR` | Invalid JSON received by the server [src/kimi_cli/wire/jsonrpc.py:232](). |
| `-32600` | `INVALID_REQUEST` | The JSON sent is not a valid Request object [src/kimi_cli/wire/jsonrpc.py:234](). |
| `-32601` | `METHOD_NOT_FOUND` | Method not supported (e.g., legacy client) [src/kimi_cli/wire/jsonrpc.py:236](). |
| `-32602` | `INVALID_PARAMS` | Invalid method parameter(s) [src/kimi_cli/wire/jsonrpc.py:238](). |
| `-32603` | `INTERNAL_ERROR` | Internal JSON-RPC error [src/kimi_cli/wire/jsonrpc.py:240](). |
| `-32000` | `INVALID_STATE` | Server state prevents processing (e.g., steering when not streaming) [src/kimi_cli/wire/jsonrpc.py:243](). |
| `-32001` | `LLM_NOT_SET` | No LLM provider configured [src/kimi_cli/wire/jsonrpc.py:245](). |
| `-32002` | `LLM_NOT_SUPPORTED` | The configured LLM does not support a required capability [src/kimi_cli/wire/jsonrpc.py:247](). |
| `-32003` | `CHAT_PROVIDER_ERROR` | Error from the LLM provider (API failure) [src/kimi_cli/wire/jsonrpc.py:249](). |
| `-32004` | `AUTH_EXPIRED` | Authentication has expired; user should re-login [src/kimi_cli/wire/jsonrpc.py:251](). |

When an authentication error (e.g., 401 Unauthorized) occurs, the `WireServer` translates it into an `AUTH_EXPIRED` error, providing a user-friendly message to re-login instead of the raw API error [tests/core/test_auth_error_handling.py:1-6]().

Sources: [src/kimi_cli/wire/jsonrpc.py:230-252](), [tests/core/test_auth_error_handling.py:1-6]()

---

# Page: Web UI Mode

# Web UI Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/kimi-info.md](docs/en/reference/kimi-info.md)
- [docs/en/reference/kimi-web.md](docs/en/reference/kimi-web.md)
- [docs/zh/reference/kimi-info.md](docs/zh/reference/kimi-info.md)
- [docs/zh/reference/kimi-web.md](docs/zh/reference/kimi-web.md)
- [src/kimi_cli/web/api/sessions.py](src/kimi_cli/web/api/sessions.py)
- [src/kimi_cli/web/app.py](src/kimi_cli/web/app.py)
- [src/kimi_cli/web/models.py](src/kimi_cli/web/models.py)
- [tests/web/test_sessions_api.py](tests/web/test_sessions_api.py)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/features/sessions/sessions.tsx](web/src/features/sessions/sessions.tsx)
- [web/src/hooks/useSessionStream.ts](web/src/hooks/useSessionStream.ts)
- [web/src/hooks/useSessions.ts](web/src/hooks/useSessions.ts)
- [web/src/hooks/wireTypes.ts](web/src/hooks/wireTypes.ts)

</details>



## Purpose and Scope

Web UI Mode provides a browser-based graphical user interface for Kimi Code CLI, enabling users to interact with the software development agent through a responsive web application. It bridges the FastAPI backend server (`src/kimi_cli/web/app.py` [src/kimi_cli/web/app.py:1]()) and a React frontend (`web/src/App.tsx` [web/src/App.tsx:1]()), utilizing WebSocket connections for real-time bidirectional communication via the Wire protocol (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:1-4]()). 

This page details the Web UI architecture, backend routing, WebSocket streaming mechanics (`useSessionStream`), session lifecycle management, file operations, security controls, and integration features.

Sources: [src/kimi_cli/web/app.py:1](), [web/src/App.tsx:1](), [web/src/hooks/useSessionStream.ts:1-4]()

---

## Architecture Overview

The Web UI is structured into a multi-tier client-server architecture where each active chat session operates as an isolated subprocess running `kimi --wire`, managed by `KimiCLIRunner` (`src/kimi_cli/web/runner/process.py` [src/kimi_cli/web/runner/process.py:38]()).

Title: "WebUIArchitectureAndCodeMapping"
```mermaid
graph TB
    UI_App["AppComponent<br/>web/src/App.tsx"]
    UI_Sidebar["SessionsSidebar<br/>web/src/features/sessions/sessions.tsx"]
    UI_Stream["useSessionStream<br/>web/src/hooks/useSessionStream.ts"]
    FastAPI_App["createApp<br/>src/kimi_cli/web/app.py"]
    API_Sessions["sessionsRouter<br/>src/kimi_cli/web/api/sessions.py"]
    WS_Endpoint["WebSocketEndpoint<br/>src/kimi_cli/web/api/sessions.py"]
    Runner["KimiCLIRunner<br/>src/kimi_cli/web/runner/process.py"]
    Subprocess["SessionProcess<br/>kimi --wire"]
    WireServer["WireServer<br/>kimi_cli/wire/server.py"]

    UI_App -->|"HTTP / WS"| FastAPI_App
    UI_Sidebar -->|"HTTP Requests"| API_Sessions
    UI_Stream -->|"WebSocket JSON-RPC"| WS_Endpoint
    FastAPI_App --> API_Sessions
    FastAPI_App --> WS_Endpoint
    WS_Endpoint --> Runner
    API_Sessions --> Runner
    Runner -->|"Spawn"| Subprocess
    Subprocess -->|"stdio"| WireServer
```

Sources: [src/kimi_cli/web/app.py:115-165](), [src/kimi_cli/web/api/sessions.py:56-57](), [src/kimi_cli/web/runner/process.py:38](), [web/src/App.tsx:46-96](), [web/src/hooks/useSessionStream.ts:9-35]()

---

## Starting the Web Server and Command-Line Options

The Web UI server is initialized via the `kimi web` command, which executes `run_web_server()` in the CLI application lifecycle. 

### Network and Security Options

| Option | Flag / Default | Description |
|---|---|---|
| Host | `--host TEXT` (`-h`) | Bind to a specific IP address [docs/en/reference/kimi-web.md:23]() |
| Network Mode | `--network` (`-n`) | Enable network access by binding to `0.0.0.0` [docs/en/reference/kimi-web.md:24]() |
| Port | `--port INTEGER` (`-p`, `5494`) | Specify port number (automatically falls back to subsequent ports if occupied) [docs/en/reference/kimi-web.md:15](), [docs/en/reference/kimi-web.md:25]() |
| Browser Control | `--open` / `--no-open` | Automatically open the default web browser on startup [docs/en/reference/kimi-web.md:47]() |
| Authentication | `--auth-token TEXT` | Enforce Bearer token verification on all incoming requests [docs/en/reference/kimi-web.md:77]() |
| Origin Control | `--allowed-origins TEXT` | Restrict allowed `Origin` headers to prevent CSRF [docs/en/reference/kimi-web.md:78]() |
| Access Scope | `--lan-only` / `--public` | Restrict connections to private IP ranges (`--lan-only`, default) or allow public access (`--public`) [docs/en/reference/kimi-web.md:79]() |
| Sensitive APIs | `--restrict-sensitive-apis` | Disable config writing, `open-in` features, and restrict file paths in public mode [docs/en/reference/kimi-web.md:80]() |
| Insecure Auth | `--dangerously-omit-auth` | Disable authentication checks completely (restricted to trusted environments) [docs/en/reference/kimi-web.md:81]() |

Sources: [docs/en/reference/kimi-web.md:5-15](), [docs/en/reference/kimi-web.md:23-81]()

---

## Backend Application and API Routes

The FastAPI backend is generated by `create_app()` in `src/kimi_cli/web/app.py` [src/kimi_cli/web/app.py:115-122]() and configures middleware layers including `AuthMiddleware`, `GZipMiddleware`, and `_StaticCacheHeadersMiddleware` (`src/kimi_cli/web/app.py` [src/kimi_cli/web/app.py:173-187]()).

### Core API Endpoints

The session routes defined in `src/kimi_cli/web/api/sessions.py` [src/kimi_cli/web/api/sessions.py:56-57]() handle session state, persistence, and WebSocket upgrades:

| Route Path | Method | Handler / Purpose |
|---|---|---|
| `/api/sessions/` | GET | List and search historical sessions via `load_sessions_page` (`src/kimi_cli/web/store/sessions.py` [src/kimi_cli/web/store/sessions.py:43]()) |
| `/api/sessions/` | POST | Create a new session with a designated working directory |
| `/api/sessions/{id}/stream` | WebSocket | Establish a real-time JSON-RPC Wire communication channel (`src/kimi_cli/web/api/sessions.py`) |
| `/api/sessions/{id}/upload` | POST | Upload files to the session workspace (up to 100MB limit) (`src/kimi_cli/web/api/sessions.py` [src/kimi_cli/web/api/sessions.py:60]()) |
| `/api/sessions/{id}/fork` | POST | Fork an existing session at a specific turn index (`src/kimi_cli/web/api/sessions.py`) |

Sources: [src/kimi_cli/web/app.py:115-187](), [src/kimi_cli/web/api/sessions.py:56-57](), [src/kimi_cli/web/store/sessions.py:43]()

---

## WebSocket Transport and `useSessionStream` Hook

The React frontend communicates with backend worker processes via the `useSessionStream` hook (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:1-4]()). It acts as both a transport layer and state reducer.

Title: "WebSocketEventProcessingFlow"
```mermaid
graph TB
    WS_Client["WebSocketClient<br/>web/src/hooks/useSessionStream.ts"]
    WS_Endpoint["WebSocketEndpoint<br/>src/kimi_cli/web/api/sessions.py"]
    Runner["KimiCLIRunner<br/>src/kimi_cli/web/runner/process.py"]
    OnMessage["handleMessage<br/>useSessionStream.ts"]
    ParseJSON["parseJsonMessage<br/>JSON.parse"]
    ExtractEvent["extractEvent<br/>wireTypes.ts"]
    ProcessEvent["processEvent<br/>useSessionStream.ts"]

    WS_Client -->|"WS /api/sessions/{id}/stream"| WS_Endpoint
    WS_Endpoint --> Runner
    Runner -->|"Wire JSON-RPC Stream"| WS_Endpoint
    WS_Endpoint -->|"Raw String Data"| OnMessage
    OnMessage --> ParseJSON
    ParseJSON --> ExtractEvent
    ExtractEvent --> ProcessEvent
```

### Key Design Mechanisms in `useSessionStream`

1. **Active Stream Isolation**: Maintains exactly one active WebSocket connection for the selected `sessionId` (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:10]()).
2. **Streaming Buffers**: Uses React `useRef` accumulators for text, think blocks, and tool arguments to bypass React's asynchronous render batching lag (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:35-37]()).
3. **Identity Guards**: Uses `if (wsRef.current !== ws) return;` inside asynchronous callbacks to prevent cross-session state contamination during rapid session switching (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:56-59]()).
4. **Wire Protocol Version**: Adheres strictly to Wire Protocol version `1.10` (`web/src/hooks/useSessionStream.ts` [web/src/hooks/useSessionStream.ts:157]()).

Sources: [web/src/hooks/useSessionStream.ts:9-60](), [web/src/hooks/useSessionStream.ts:157]()

---

## Frontend Features, Session Management, File Uploads, and Open-In

The React interface is composed of modular components located under `web/src/`:

- **`App` (`web/src/App.tsx` [web/src/App.tsx:1]())**: Manages root layout, theme initialization, mobile sidebar toggles, and URL query synchronization for session IDs (`web/src/App.tsx` [web/src/App.tsx:46-135]()).
- **`SessionsSidebar` (`web/src/features/sessions/sessions.tsx` [web/src/features/sessions/sessions.tsx:1]())**: Renders session search, filtering, grouping by working directory, archiving, bulk deletion, and forking controls (`web/src/features/sessions/sessions.tsx` [web/src/features/sessions/sessions.tsx:159-224]()).
- **`useSessions` (`web/src/hooks/useSessions.ts` [web/src/hooks/useSessions.ts:1]())**: Encapsulates API calls for listing, pagination, file uploads (`uploadSessionFile`), directory inspection (`listSessionDirectory`), and session lifecycle management (`createSession`, `deleteSession`, `archiveSession`, `forkSession`).

### Key UI Features

- **Prompt Toolbar**: Displays real-time context usage percentages, token expenditure, activity status, git diff file change stats, and Plan Mode toggles [docs/en/reference/kimi-web.md:184-190]().
- **Structured Questioning (`AskUserQuestion`)**: Automatically replaces standard prompt inputs with interactive dialogs supporting single/multiple-choice selections and custom text input when the agent requests user clarification [docs/en/reference/kimi-web.md:241-247]().
- **Approval Shortcuts**: Allows users to quickly respond to tool execution safety gates using keyboard shortcuts (`1` for approve, `2` for session-wide approval, `3` for reject, `4` for rejection with feedback) [docs/en/reference/kimi-web.md:253-261]().
- **Open-In Integration**: Enables opening files and directories directly in external applications such as VS Code, Cursor, or system terminals (restricted when `--restrict-sensitive-apis` is active) [docs/en/reference/kimi-web.md:196-211]().
- **File Uploads**: Supports uploading files up to 100MB into session work directories via `uploadSessionFile` (`web/src/hooks/useSessions.ts` [web/src/hooks/useSessions.ts:70-73]()).

Sources: [web/src/App.tsx:46-135](), [web/src/features/sessions/sessions.tsx:159-224](), [web/src/hooks/useSessions.ts:70-73](), [docs/en/reference/kimi-web.md:184-261]()

---

# Page: Prompt Session and Input Handling

# Prompt Session and Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/slash-commands.md](docs/en/reference/slash-commands.md)
- [docs/zh/reference/slash-commands.md](docs/zh/reference/slash-commands.md)
- [flake.lock](flake.lock)
- [src/kimi_cli/ui/shell/placeholders.py](src/kimi_cli/ui/shell/placeholders.py)
- [src/kimi_cli/ui/shell/prompt.py](src/kimi_cli/ui/shell/prompt.py)
- [src/kimi_cli/ui/shell/slash.py](src/kimi_cli/ui/shell/slash.py)
- [src/kimi_cli/utils/clipboard.py](src/kimi_cli/utils/clipboard.py)
- [src/kimi_cli/utils/envvar.py](src/kimi_cli/utils/envvar.py)
- [tests/test_clipboard.py](tests/test_clipboard.py)
- [tests/ui_and_conv/test_prompt_placeholders.py](tests/ui_and_conv/test_prompt_placeholders.py)
- [tests/ui_and_conv/test_prompt_tips.py](tests/ui_and_conv/test_prompt_tips.py)

</details>



This page documents the interactive prompt system used in Shell Mode. It details the `CustomPromptSession` architecture, input processing, attachment handling, completions, history management, and keyboard bindings.

For the overall Shell Mode architecture and command dispatch, see [4.1](). For live visualization of agent responses, see [4.2]().

## Overview

The prompt session system provides an enhanced terminal input experience built on top of `prompt_toolkit`. The `CustomPromptSession` class manages user input collection, including multi-line editing, syntax highlighting, and intelligent autocompletion.

**Core Classes and Functions:**
- `CustomPromptSession`: Main prompt session wrapper [src/kimi_cli/ui/shell/prompt.py]().
- `UserInput`: Rich input representation containing mode, raw command, and structured content parts [src/kimi_cli/ui/shell/prompt.py]().
- `PromptMode`: Enum for `AGENT` vs `SHELL` modes [src/kimi_cli/ui/shell/prompt.py]().
- `SlashCommandCompleter`: Autocomplete for slash commands [src/kimi_cli/ui/shell/prompt.py:89-173]().
- `AttachmentCache`: Persistent storage for placeholders like images and large text [src/kimi_cli/ui/shell/placeholders.py:101-196]().
- `PromptPlaceholderManager`: Orchestrates resolution of placeholders into `ContentPart` lists [src/kimi_cli/ui/shell/placeholders.py]().

Sources: [src/kimi_cli/ui/shell/prompt.py](), [src/kimi_cli/ui/shell/placeholders.py]()

## Prompt Modes

The prompt session operates in two distinct modes, toggled via keybindings:

| Mode | Symbol | Purpose | Completions |
|------|--------|---------|-------------|
| `AGENT` | `✨` (normal) or `💫` (thinking) | Natural language and slash commands | Slash commands + file mentions |
| `SHELL` | `$` | Direct shell command execution | Slash commands only |

The prompt symbol reflects the active operational state:
- `PROMPT_SYMBOL` (`✨`): Standard Agent mode [src/kimi_cli/ui/shell/prompt.py:79]().
- `PROMPT_SYMBOL_SHELL` (`$`): Shell execution mode [src/kimi_cli/ui/shell/prompt.py:80]().
- `PROMPT_SYMBOL_THINKING` (`💫`): Thinking mode enabled [src/kimi_cli/ui/shell/prompt.py:81]().
- `PROMPT_SYMBOL_PLAN` (`📋`): Plan mode active [src/kimi_cli/ui/shell/prompt.py:82]().

Sources: [src/kimi_cli/ui/shell/prompt.py]()

## Prompt Session Lifecycle and Input Pipeline

```mermaid
graph TD
    Init["CustomPromptSession.__init__"] --> LoadHistory["Load history from JSONL"]
    LoadHistory --> Enter["CustomPromptSession.__enter__"]
    Enter --> Loop["Interactive Input Loop"]
    Loop --> PromptAsync["prompt_toolkit.PromptSession.prompt_async()"]
    PromptAsync --> UserInput["Return UserInput"]
    UserInput --> Sanitize["sanitize_surrogates()"]
    Sanitize --> Resolve["PromptPlaceholderManager.resolve_command()"]
    Resolve --> AppendHist["Append to InMemoryHistory"]
    AppendHist --> Loop
```

**Initialization Steps:**
1. Loads persistent history from a work-directory-specific JSONL file [src/kimi_cli/ui/shell/prompt.py]().
2. Configures completers (`SlashCommandCompleter`, file mention completers) [src/kimi_cli/ui/shell/prompt.py]().
3. Registers key bindings (`Ctrl-X`, `Ctrl-O`, `Ctrl-V`, `Shift-Tab`, etc.) [src/kimi_cli/ui/shell/prompt.py]().

Sources: [src/kimi_cli/ui/shell/prompt.py]()

## Completion System Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserTypesSlash["User types slash command"] --> SlashComp["SlashCommandCompleter"]
        UserTypesAt["User types file mention"] --> FileComp["LocalFileMentionCompleter"]
    end

    subgraph "Code Entity Space"
        SlashComp --> FuzzyCompleter["prompt_toolkit.completion.FuzzyCompleter"]
        FileComp --> FileFilter["list_files_git / list_files_walk"]
        FuzzyCompleter --> WordCompleter["prompt_toolkit.completion.WordCompleter"]
        WordCompleter --> SlashCommand["kimi_cli.utils.slashcmd.py"]
    end
```

### Slash Command Completion
The `SlashCommandCompleter` class provides fuzzy matching for commands starting with `/`. It shows canonical names and aliases in metadata and inserts the canonical command name upon selection [src/kimi_cli/ui/shell/prompt.py:89-173]().

Sources: [src/kimi_cli/ui/shell/prompt.py](), [src/kimi_cli/utils/slashcmd.py]()

## Clipboard and Attachment Handling

```mermaid
graph TD
    subgraph "Natural Language Space"
        PasteAction["User presses Ctrl-V"] --> GrabMedia["grab_media_from_clipboard()"]
    end

    subgraph "Code Entity Space"
        GrabMedia --> PlatformCheck["sys.platform checks / xclip / wl-paste"]
        PlatformCheck --> Classify["_classify_file_paths()"]
        Classify --> IsImage["PIL.Image.open() / _VIDEO_SUFFIXES"]
        IsImage --> StoreCache["AttachmentCache.store_image()"]
        StoreCache --> WriteDisk["Write PNG to ~/.local/share/kimi/prompt-cache/"]
        StoreCache --> Placeholder["PromptPlaceholderManager.create_image_placeholder()"]
    end
```

**Clipboard Media Handling:**
The `grab_media_from_clipboard()` function reads media types from the system clipboard across platforms (macOS native APIs, Linux `xclip`/`wl-paste`, Windows `ImageGrab.grabclipboard()`) [src/kimi_cli/utils/clipboard.py:58-102]().
- `_classify_file_paths()` separates file paths into loaded `PIL.Image.Image` objects and general files (such as videos checked against `_VIDEO_SUFFIXES`) [src/kimi_cli/utils/clipboard.py:160-193]().

**Attachment Cache:**
Images are written to disk via `AttachmentCache.store_image()` and stored under `~/.local/share/kimi/prompt-cache/` using SHA256 hashes for deduplication [src/kimi_cli/ui/shell/placeholders.py:101-196]().

Sources: [src/kimi_cli/utils/clipboard.py](), [src/kimi_cli/ui/shell/placeholders.py]()

## Key Bindings and Input Processing

| Key Combination | Action | Implementation Function / Method |
|-----------------|--------|----------------------------------|
| `Ctrl-X` | Toggle Agent/Shell Mode | `PromptMode.toggle()` [src/kimi_cli/ui/shell/prompt.py]() |
| `Ctrl-O` | External Editor | `_open_in_external_editor` using `$EDITOR` [src/kimi_cli/ui/shell/prompt.py]() |
| `Ctrl-V` | Paste Media/Files | `_try_paste_media()` via `grab_media_from_clipboard()` [src/kimi_cli/utils/clipboard.py]() |
| `Shift-Tab` | Plan Mode Toggle | Toggles `plan_mode` via `/plan` [src/kimi_cli/ui/shell/slash.py]() |
| `Ctrl-J` | Insert Newline | Inserts `\n` without submitting [src/kimi_cli/ui/shell/prompt.py]() |

**Input Sanitization:**
Before resolution, `sanitize_surrogates()` replaces unpaired UTF-16 surrogate characters (often generated on Windows clipboards) with `U+FFFD`, preventing `UnicodeEncodeError` downstream [src/kimi_cli/ui/shell/placeholders.py:38-46]().

Sources: [src/kimi_cli/ui/shell/prompt.py](), [src/kimi_cli/ui/shell/placeholders.py](), [src/kimi_cli/ui/shell/slash.py]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agentspec.py](src/kimi_cli/agentspec.py)

</details>



This page provides a technical overview of the agent system in `kimi-cli`: how agents are represented in code, how they are loaded from specification files, and how they relate to the tools and subagent infrastructure. For details on specific subsystems, see the child pages:

- [Agent Specification Format](#5.1) — Define the `agent.json`/`agent.yaml` schema, including name, system_prompt, tools, subagents, and template arguments.
- [Agent Loading and Initialization](#5.2) — Explain `load_agent()` process, system prompt rendering, tool loading with dependency injection, and fixed subagent recursion.
- [Subagent System and LaborMarket](#5.3) — Document fixed vs dynamic subagents, `LaborMarket` management, `Runtime` cloning for subagents, and task delegation.
- [System Prompt Templating](#5.4) — Cover Jinja2 templating system, `BuiltinSystemPromptArgs`, custom template arguments, and prompt freezing per session.
- [Skills System](#5.5) — Explain skill discovery from `~/.config/agents/skills` and `.agents/skills`, skill indexing, Flow Skills, and integration with system prompts.

For the execution loop that drives an agent turn, see [KimiSoul and Agent Execution Loop](#3.2) [src/kimi_cli/soul/__init__.py:143-168](). For the `Runtime` dependency injection mechanism, see [Runtime and Dependency Injection](#3.3) [src/kimi_cli/soul/agent.py:172-201]().

---

## Core Data Structures

The agent system is built around several core dataclasses and classes defined in `src/kimi_cli/soul/agent.py` and `src/kimi_cli/agentspec.py` [src/kimi_cli/agentspec.py:31-74]().

| Class | Kind | Purpose | Code Reference |
|---|---|---|---|
| `Agent` | `frozen dataclass` | Represents a fully loaded, ready-to-run agent with its prompt and toolset | [src/kimi_cli/soul/agent.py:344-352]() |
| `Runtime` | `dataclass` | Bundles all shared dependencies (config, session, llm, etc.) for an agent and its tools | [src/kimi_cli/soul/agent.py:172-201]() |
| `BuiltinSystemPromptArgs` | `frozen dataclass` | Holds the template variables injected into system prompts (e.g., `KIMI_WORK_DIR`) | [src/kimi_cli/soul/agent.py:46-65]() |
| `LaborMarket` | `class` | Registry of all fixed and dynamic subagents available to the main agent | [src/kimi_cli/subagents/registry.py:10-15]() |

### Agent Structure
The `Agent` dataclass holds the display name, fully rendered system prompt string, associated `KimiToolset` instance [src/kimi_cli/soul/toolset.py:33-40](), and its local `Runtime`.

### Runtime Structure
`Runtime` acts as the dependency injection container for tools and subagents, holding references to global configurations, session states, LLM providers, and subagent registries [src/kimi_cli/soul/agent.py:172-201]().

Sources: [src/kimi_cli/soul/agent.py:46-65](), [src/kimi_cli/soul/agent.py:172-201](), [src/kimi_cli/soul/agent.py:344-352](), [src/kimi_cli/agentspec.py:31-74]()

---

## Component Relationships and Entity Mapping

The following diagrams bridge natural language configuration assets and user inputs to the underlying code entities in `kimi-cli`.

### Diagram 1: Agent & Prompt System Architecture
This diagram maps natural language space inputs (prompts, markdown guides, skills) to core code entities.

Title: "Agent System Architecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    Prompt["System Prompt Template (system.md)"]
    SkillsMD["Skill Markdown Files (SKILL.md)"]
    AgentsMD["AGENTS.md (Project Context)"]
  end

  subgraph "CodeEntitySpace"
    KCLI["KimiCLI"]
    RT["Runtime"]
    AG["Agent"]
    TS["KimiToolset"]
    LM["LaborMarket"]
    BPA["BuiltinSystemPromptArgs"]
    SK["Skill"]
    AS["AgentSpec"]
  end

  KCLI -->|"Runtime.create()"| RT
  RT -->|"BuiltinSystemPromptArgs"| BPA
  RT -->|"index_skills()"| SK
  RT -->|"LaborMarket"| LM
  
  KCLI -->|"load_agent()"| AG
  AG -->|"references"| RT
  AG -->|"contains"| TS
  
  AS -->|"load_agent_spec()"| AG
  Prompt -->|"_load_system_prompt()"| AG
  SkillsMD -->|"discover_skills_from_roots()"| SK
  AgentsMD -->|"load_agents_md()"| BPA
```

Sources: [src/kimi_cli/soul/agent.py:172-201](), [src/kimi_cli/soul/agent.py:377-463](), [src/kimi_cli/soul/toolset.py:33-40](), [src/kimi_cli/agentspec.py:31-52](), [src/kimi_cli/skill/__init__.py:184-210]()

### Diagram 2: Subagent and LaborMarket Entity Mapping
This diagram maps subagent definitions and configurations to the internal registry and execution classes.

Title: "Subagent LaborMarket Architecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    SubYaml["Subagent YAML (agent.yaml)"]
    SubDesc["Subagent Description and Tool Policy"]
  end

  subgraph "CodeEntitySpace"
    SubSpec["SubagentSpec"]
    TypeDef["AgentTypeDefinition"]
    Store["SubagentStore"]
    Market["LaborMarket"]
    SubRT["Runtime"]
  end

  SubYaml -->|"load_agent_spec()"| SubSpec
  SubDesc -->|"Registered as"| TypeDef
  TypeDef -->|"Managed by"| Store
  Store -->|"Registered in"| Market
  Market -->|"Instantiates"| SubRT
```

Sources: [src/kimi_cli/agentspec.py:54-60](), [src/kimi_cli/subagents/models.py:1-40](), [src/kimi_cli/subagents/registry.py:10-28](), [src/kimi_cli/soul/agent.py:279-311]()

---

## Agent Loading Pipeline

The `load_agent` function is the single entry point that converts an agent specification file (typically `agent.yaml`) plus a `Runtime` into a live `Agent` [src/kimi_cli/soul/agent.py:377-463]().

Title: "Simplified load_agent Flow"
```mermaid
sequenceDiagram
  participant C as Caller
  participant LA as load_agent()
  participant ASP as agentspec.py
  participant LSP as _load_system_prompt()
  participant TS as KimiToolset
  participant LM as LaborMarket

  C->>LA: (path, runtime, mcp_configs)
  LA->>ASP: load_agent_spec(path)
  ASP-->>LA: ResolvedAgentSpec
  LA->>LSP: Render template with BuiltinSystemPromptArgs
  LSP-->>LA: system_prompt string
  
  loop Fixed Subagents
    LA->>LA: Recursive load_agent()
    LA->>LM: add_fixed_subagent()
  end

  LA->>TS: load_tools(paths, tool_deps)
  LA->>TS: defer_mcp_load(mcp_configs, runtime)
  
  LA-->>C: Agent instance
```

Sources: [src/kimi_cli/agentspec.py:76-108](), [src/kimi_cli/soul/agent.py:377-463](), [src/kimi_cli/soul/toolset.py:125-141]()

For more details on agent specifications, see [Agent Specification Format](#5.1). For loading mechanics and recursion, see [Agent Loading and Initialization](#5.2).

---

## System Prompt Templating

System prompts are Markdown files processed by Jinja2 with custom delimiters `${` and `}` [src/kimi_cli/soul/agent.py:475-476](). Template variables are provided by `BuiltinSystemPromptArgs` [src/kimi_cli/soul/agent.py:46-65]() containing timestamps, workspace absolute paths, project file listings, discovered skills, and environment details.

For full details on templating engines, custom arguments, and prompt freezing per session, see [System Prompt Templating](#5.4).

Sources: [src/kimi_cli/soul/agent.py:46-65](), [src/kimi_cli/soul/agent.py:87-168](), [src/kimi_cli/soul/agent.py:466-490]()

---

## Tool Loading and Dependency Injection

Tools are registered in the agent specification and loaded via `KimiToolset`. `KimiToolset` performs constructor-based dependency injection by matching required parameters against available runtime components (`Config`, `Session`, `Approval`, `LaborMarket`, `Environment`, `DenwaRenji`) [src/kimi_cli/soul/agent.py:411-423]().

For deeper information on tool architectures, see [Tool System](#6).

Sources: [src/kimi_cli/soul/agent.py:411-423](), [src/kimi_cli/soul/toolset.py:125-141]()

---

## Subagent Architecture and LaborMarket

`LaborMarket` manages **Fixed Subagents** (defined in configuration and loaded at startup) and **Dynamic Subagents** (spawned at runtime). Subagents utilize cloned `Runtime` instances to maintain execution boundaries while sharing or isolating task registries [src/kimi_cli/soul/agent.py:279-311]().

For full coverage of subagent management and task delegation via the unified `Agent` tool, see [Subagent System and LaborMarket](#5.3).

Sources: [src/kimi_cli/soul/agent.py:279-311](), [src/kimi_cli/soul/agent.py:441-451]()

---

## Skills System

Skills are knowledge-based extensions discovered from layered directories (built-in, user-level, and project-level) [src/kimi_cli/skill/__init__.py:22-99](). They are indexed and injected into system prompts, supporting both standard markdown guides and automated Flow Skills.

For complete documentation on skill indexing, discovery, and flow execution, see [Skills System](#5.5).

Sources: [src/kimi_cli/skill/__init__.py:22-99](), [src/kimi_cli/soul/agent.py:58-59]()

---

# Page: Agent Specification Format

# Agent Specification Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/default/explore.yaml](src/kimi_cli/agents/default/explore.yaml)
- [src/kimi_cli/agents/default/plan.yaml](src/kimi_cli/agents/default/plan.yaml)
- [src/kimi_cli/agentspec.py](src/kimi_cli/agentspec.py)
- [src/kimi_cli/subagents/core.py](src/kimi_cli/subagents/core.py)
- [src/kimi_cli/subagents/git_context.py](src/kimi_cli/subagents/git_context.py)
- [src/kimi_cli/tools/agent/description.md](src/kimi_cli/tools/agent/description.md)

</details>



This page defines the `agent.json`/`agent.yaml` schema used to configure AI agents within `kimi-cli`. It covers the specification fields, inheritance mechanisms, tool referencing, subagent declarations, and the process of resolving these files into runtime entities via `src/kimi_cli/agentspec.py`.

## Overview

In `kimi-cli`, an agent's identity, system prompt template, toolset, and subagent capabilities are defined via specification files (typically YAML). The module `src/kimi_cli/agentspec.py` implements the parsing, validation, inheritance resolution, and conversion of these specifications into immutable `ResolvedAgentSpec` instances [src/kimi_cli/agentspec.py:61-73]().

The core entry point `load_agent_spec()` reads an agent file, recursively resolves base templates specified via the `extend` directive, and returns a fully populated `ResolvedAgentSpec` dataclass [src/kimi_cli/agentspec.py:76-108]().

Sources: [src/kimi_cli/agentspec.py:1-160]()

## File Schema

Agent specifications are versioned to ensure backward compatibility during parsing.

| Key | Type | Description |
|---|---|---|
| `version` | string | The specification version. Currently `"1"` is the only supported version (`DEFAULT_AGENT_SPEC_VERSION`) [src/kimi_cli/agentspec.py:12-13](). |
| `agent` | object | The core configuration block mapped to the `AgentSpec` Pydantic model [src/kimi_cli/agentspec.py:31-51](). |

### Agent Fields Reference

The `AgentSpec` class defines the attributes available within the `agent:` block [src/kimi_cli/agentspec.py:31-51]().

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `extend` | string | No | `None` | Base agent to inherit from (e.g., `"default"` or a relative path) [src/kimi_cli/agentspec.py:34](). |
| `name` | string | Yes* | `inherit` | Identifier for the agent [src/kimi_cli/agentspec.py:35](). |
| `system_prompt_path` | Path | Yes* | `inherit` | Path to the Markdown prompt template, relative to the agent file [src/kimi_cli/agentspec.py:36-38](). |
| `system_prompt_args` | dict[str, str] | No | `{}` | Custom key-value arguments for prompt templating [src/kimi_cli/agentspec.py:39-41](). |
| `model` | string | No | `None` | Default model alias override for this agent [src/kimi_cli/agentspec.py:42](). |
| `when_to_use` | string | No | `None` | Natural language description used by the `LaborMarket` for agent selection [src/kimi_cli/agentspec.py:43](). |
| `tools` | list[str] | Yes* | `inherit` | Full list of tool import paths (`module:ClassName`) [src/kimi_cli/agentspec.py:44](). |
| `allowed_tools` | list[str] | No | `inherit` | Optional allowlist filter applied to the toolset [src/kimi_cli/agentspec.py:45](). |
| `exclude_tools` | list[str] | No | `inherit` | Explicitly removes specific tools from the inherited set [src/kimi_cli/agentspec.py:46-48](). |
| `subagents` | dict[str, SubagentSpec] | No | `inherit` | Map of nested subagent declarations [src/kimi_cli/agentspec.py:49-51](). |

\* Required if not provided via an inherited base specification.

Sources: [src/kimi_cli/agentspec.py:31-51]()

## Tool and Subagent Specification

### Tool References
Tools are specified using Python-style module import paths (`"<module_path>:<ClassName>"`). For example, built-in agents specify tools such as `kimi_cli.tools.shell:Shell` and `kimi_cli.tools.file:ReadFile` [src/kimi_cli/agents/default/explore.yaml:30-37]() [src/kimi_cli/agents/default/plan.yaml:14-20]().

### Subagent Configuration
The `subagents` field maps identifier strings to `SubagentSpec` definitions [src/kimi_cli/agentspec.py:54-59]().

| Subfield | Type | Description |
|---|---|---|
| `path` | Path | Relative path to the subagent's YAML specification file, resolved to an absolute path [src/kimi_cli/agentspec.py:57](), [src/kimi_cli/agentspec.py:133](). |
| `description` | string | Natural language description of the subagent's purpose, used by the root `Agent` tool to delegate tasks [src/kimi_cli/agentspec.py:58](). |

Sources: [src/kimi_cli/agentspec.py:54-59](), [src/kimi_cli/agentspec.py:131-133](), [src/kimi_cli/tools/agent/description.md:1-12]()

## Inheritance and Resolution Logic

The internal function `_load_agent_spec()` handles recursive loading and merging of agent configurations [src/kimi_cli/agentspec.py:111-160](). Fields use an `Inherit` sentinel (`inherit`) to distinguish between unset properties and explicit overrides [src/kimi_cli/agentspec.py:24-28]().

1. **YAML Parsing**: Loads the file via `yaml.safe_load()` and checks version validity against `SUPPORTED_AGENT_SPEC_VERSIONS` [src/kimi_cli/agentspec.py:116-125]().
2. **Path Normalization**: Resolves `system_prompt_path` and subagent paths relative to the agent file's parent directory [src/kimi_cli/agentspec.py:127-133]().
3. **Recursive Inheritance**: If `extend` is set, `_load_agent_spec()` loads the base agent file (resolving `"default"` to `DEFAULT_AGENT_FILE`) and merges child overrides [src/kimi_cli/agentspec.py:134-159]().
   - `system_prompt_args` dictionaries are merged rather than overwritten [src/kimi_cli/agentspec.py:144-146]().
   - `name`, `system_prompt_path`, `tools`, `allowed_tools`, `exclude_tools`, and `subagents` overwrite base values if explicitly provided [src/kimi_cli/agentspec.py:140-158]().
4. **Validation**: `load_agent_spec()` ensures mandatory fields (`name`, `system_prompt_path`, `tools`) are fully resolved and do not retain the `Inherit` sentinel [src/kimi_cli/agentspec.py:76-108]().

### Diagram: Agent Specification Inheritance Flow

```mermaid
graph TD
    A["load_agent_spec(agent_file:Path)"] --> B["_load_agent_spec(agent_file:Path)"]
    B --> C{"agent_spec.extend ?"}
    C -- "Yes" --> D["Load Base Spec recursively"]
    D --> E["Merge system_prompt_args"]
    E --> F["Override Scalar & Tool Fields"]
    F --> G["Return Merged AgentSpec"]
    C -- "No" --> G
    G --> H["load_agent_spec() Validation"]
    H --> I["Return ResolvedAgentSpec"]
```
Sources: [src/kimi_cli/agentspec.py:76-160]()

## Code Mapping: Natural Language Space to Code Entity Space

The following diagrams map the user-facing configuration structures defined in YAML files to their corresponding runtime code entities in `kimi-cli`.

### Diagram: Spec Configuration to Runtime Classes

```mermaid
flowchart LR
    subgraph Natural_Language_Space["Natural Language Space"]
        direction TB
        Y1["agent.yaml"]
        Y2["system.md"]
        Y3["tools: [kimi_cli.tools.shell:Shell]"]
        Y4["subagents: { coder: coder-sub.yaml }"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        direction TB
        S1["src/kimi_cli/agentspec.py:load_agent_spec()"]
        C1["src/kimi_cli/agentspec.py:ResolvedAgentSpec"]
        L1["src/kimi_cli/soul/agent.py:Runtime"]
        T1["src/kimi_cli/tools/shell.py:Shell"]
        LM["src/kimi_cli/subagents/store.py:SubagentStore"]
    end

    Y1 -.-> S1
    S1 --> C1
    C1 --> L1
    C1 --> T1
    C1 --> LM
    Y2 -.-> C1
    Y3 -.-> T1
    Y4 -.-> LM
```
Sources: [src/kimi_cli/agentspec.py:61-108](), [src/kimi_cli/subagents/store.py:1-50]()

### Diagram: System Prompt Templating and Variable Resolution

```mermaid
flowchart TD
    subgraph Natural_Language_Space["Natural Language Space"]
        SP["system_prompt_path (system.md)"]
        ARGS["system_prompt_args (YAML)"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        BP["src/kimi_cli/soul/agent.py:BuiltinSystemPromptArgs"]
        REN["Jinja2 Template Rendering Engine"]
        RSA["src/kimi_cli/agentspec.py:ResolvedAgentSpec"]
        RT["src/kimi_cli/soul/agent.py:Runtime"]
    end

    SP --> REN
    ARGS --> RSA
    RSA --> REN
    BP --> REN
    REN --> RT
```
Sources: [src/kimi_cli/agentspec.py:31-51](), [src/kimi_cli/subagents/core.py:36-86]()

## System Prompt Templating and Arguments

System prompts are written as Markdown templates and processed using Jinja2. During initialization, prompt arguments are supplied via `system_prompt_args` combined with environmental context provided during agent building [src/kimi_cli/subagents/core.py:36-86]().

Built-in variables injected into templates include:
- `${KIMI_NOW}`: Current ISO timestamp.
- `${KIMI_WORK_DIR}`: Active working directory path.
- `${KIMI_WORK_DIR_LS}`: File listing of the working directory.
- `${KIMI_SKILLS}`: Index of loaded skills.

Sources: [src/kimi_cli/agentspec.py:39-41](), [src/kimi_cli/subagents/core.py:36-86]()

## Error Handling

When parsing or resolving agent specifications, syntax and structural errors are intercepted and translated:
- **YAML Errors**: Caught via `yaml.YAMLError` and wrapped in an `AgentSpecError` [src/kimi_cli/agentspec.py:119-120]().
- **Missing Files**: Missing agent specs or system prompt paths trigger `FileNotFoundError` or `AgentSpecError` [src/kimi_cli/agentspec.py:112-115]() [src/kimi_cli/exception.py:1]().
- **Incomplete Spec**: If mandatory fields remain unresolved after inheritance, `AgentSpecError` is raised [src/kimi_cli/agentspec.py:86-91]().

Sources: [src/kimi_cli/agentspec.py:76-125](), [src/kimi_cli/exception.py:1]()

---

# Page: Agent Loading and Initialization

# Agent Loading and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_load_agent.py](tests/core/test_load_agent.py)

</details>



This page documents how agents are loaded from specification files, initialized with their system prompts and tools, and prepared for execution. Agent loading is the process that transforms a YAML agent specification into a runnable `Agent` instance with a populated toolset, templated system prompt, and configured runtime.

## Overview

Agent loading is performed by the `load_agent()` function [src/kimi_cli/soul/agent.py:247-339](), which orchestrates several initialization steps in a specific order. The function reads an agent specification file, loads and templates the system prompt, recursively loads any subagents, initializes the toolset with built-in and MCP tools, and returns a complete `Agent` instance ready for execution.

The process involves dependency injection for tool initialization, template substitution for system prompts, and recursive loading for subagent hierarchies.

Sources: [src/kimi_cli/soul/agent.py:247-339]()

## Core Data Structures

### Agent

The `Agent` dataclass represents a fully loaded and initialized agent:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Agent name from specification [src/kimi_cli/soul/agent.py:217]() |
| `system_prompt` | `str` | Templated system prompt text [src/kimi_cli/soul/agent.py:219]() |
| `toolset` | `KimiToolset` | Toolset with loaded tools [src/kimi_cli/soul/agent.py:221]() |
| `runtime` | `Runtime` | Runtime environment for execution [src/kimi_cli/soul/agent.py:223]() |

Each agent has its own runtime instance, typically derived from a parent agent's runtime using `copy_for_fixed_subagent()` [src/kimi_cli/soul/agent.py:408-423]() or `copy_for_dynamic_subagent()` [src/kimi_cli/soul/agent.py:425-438]().

Sources: [src/kimi_cli/soul/agent.py:215-223](), [src/kimi_cli/soul/agent.py:408-438]()

### Runtime

The `Runtime` dataclass aggregates all operational context needed during agent execution. It is initialized via `Runtime.create()` which gathers environment info, lists the working directory, and discovers skills [src/kimi_cli/soul/agent.py:440-519]().

| Field | Type | Description |
|-------|------|-------------|
| `config` | `Config` | Configuration object [src/kimi_cli/soul/agent.py:175]() |
| `oauth` | `OAuthManager` | OAuth credential manager [src/kimi_cli/soul/agent.py:176]() |
| `llm` | `LLM \| None` | LLM provider instance [src/kimi_cli/soul/agent.py:177]() |
| `session` | `Session` | Session with context persistence [src/kimi_cli/soul/agent.py:178]() |
| `builtin_args` | `BuiltinSystemPromptArgs` | Template variables for system prompt [src/kimi_cli/soul/agent.py:179]() |
| `denwa_renji` | `DenwaRenji` | D-Mail checkpoint system [src/kimi_cli/soul/agent.py:180]() |
| `approval` | `Approval` | Approval system for dangerous operations [src/kimi_cli/soul/agent.py:181]() |
| `labor_market` | `LaborMarket` | Subagent registry [src/kimi_cli/soul/agent.py:182]() |
| `environment` | `Environment` | OS/shell environment info [src/kimi_cli/soul/agent.py:183]() |
| `skills` | `dict[str, Skill]` | Available skills indexed by name [src/kimi_cli/soul/agent.py:185]() |

Sources: [src/kimi_cli/soul/agent.py:172-201](), [src/kimi_cli/soul/agent.py:440-519]()

### BuiltinSystemPromptArgs

Template variables injected into system prompts, constructed during `Runtime.create()` [src/kimi_cli/soul/agent.py:468-519]():

| Field | Description |
|-------|-------------|
| `KIMI_NOW` | Current datetime in ISO format [src/kimi_cli/soul/agent.py:50]() |
| `KIMI_WORK_DIR` | Absolute path of working directory [src/kimi_cli/soul/agent.py:52]() |
| `KIMI_WORK_DIR_LS` | Directory listing of working directory [src/kimi_cli/soul/agent.py:54]() |
| `KIMI_AGENTS_MD` | Merged content of `AGENTS.md` files [src/kimi_cli/soul/agent.py:56]() |
| `KIMI_SKILLS` | Formatted information about available skills [src/kimi_cli/soul/agent.py:58]() |
| `KIMI_ADDITIONAL_DIRS_INFO` | Formatted info about extra workspace directories [src/kimi_cli/soul/agent.py:60]() |
| `KIMI_OS` | The operating system kind (e.g. 'Windows', 'macOS', 'Linux') [src/kimi_cli/soul/agent.py:62]() |
| `KIMI_SHELL` | The shell executable used by the Shell tool [src/kimi_cli/soul/agent.py:64]() |

Sources: [src/kimi_cli/soul/agent.py:46-65](), [src/kimi_cli/soul/agent.py:468-519]()

## The load_agent Function

The `load_agent()` function executes these steps in order:

1. **Load Agent Specification** — Parse YAML using `load_agent_spec()` [src/kimi_cli/soul/agent.py:254]().
2. **Load System Prompt** — Read and Jinja2-template the system prompt file via `_load_system_prompt()` [src/kimi_cli/soul/agent.py:263]().
3. **Load Fixed Subagents** — Recursively load fixed subagents before tools. Subagents must be in `LaborMarket` before the `Agent` tool initializes [src/kimi_cli/soul/agent.py:275-284]().
4. **Create Toolset** — Initialize empty `KimiToolset` [src/kimi_cli/soul/agent.py:286]().
5. **Build Dependency Map** — Assemble type-keyed dict for injection [src/kimi_cli/soul/agent.py:287-298]().
6. **Load Built-in Tools** — Dynamic import + dependency injection via `toolset.load_tools()` [src/kimi_cli/soul/agent.py:300]().
7. **Load MCP Tools** — Connect to MCP servers and register remote tools via `toolset.load_mcp_tools()` [src/kimi_cli/soul/agent.py:304-309]().

### Diagram: load_agent() Execution Flow

```mermaid
flowchart TD
    Start["load_agent(agent_file, runtime, mcp_configs)"] --> LoadSpec["load_agent_spec(agent_file)"]
    LoadSpec --> LoadPrompt["_load_system_prompt(spec.system_prompt_path)"]
    LoadPrompt --> SubagentLoop{"For each subagent in spec.subagents"}
    
    SubagentLoop -->|Yes| RecursiveLoad["Recursively load_agent(subagent_spec.path)"]
    RecursiveLoad --> CopyRuntime["runtime.copy_for_fixed_subagent()"]
    CopyRuntime --> AddToMarket["labor_market.add_fixed_subagent()"]
    AddToMarket --> SubagentLoop
    
    SubagentLoop -->|No| CreateToolset["toolset = KimiToolset()"]
    CreateToolset --> BuildDeps["Build dependency injection dict"]
    BuildDeps --> LoadTools["toolset.load_tools(spec.tools, deps)"]
    LoadTools --> LoadMCP["toolset.load_mcp_tools(mcp_configs)"]
    LoadMCP --> CreateAgent["Return Agent(name, system_prompt, toolset, runtime)"]
```

Sources: [src/kimi_cli/soul/agent.py:247-339]()

## System Prompt Loading and Templating

System prompts are loaded from markdown files and rendered using **Jinja2**. The `_load_system_prompt()` function uses a custom `JinjaEnvironment` configured with `${` and `}` as variable delimiters [src/kimi_cli/soul/agent.py:342-366]().

### Diagram: System Prompt Templating (Natural Language to Code Entity)

```mermaid
flowchart LR
    PromptFile["system.md (File)"] --> ReadText["KaosPath.read_text()"]
    ReadText --> JinjaEnv["JinjaEnvironment (variable_start='${', variable_end='}')"]
    
    BuiltinArgs["BuiltinSystemPromptArgs (Code Object)"] --> Render
    SpecArgs["AgentSpec.system_prompt_args (Code Object)"] --> Render
    
    JinjaEnv --> Render["template.render(**builtin_args_dict, **spec_args)"]
    Render --> FinalPrompt["Final System Prompt (String)"]
```

**Jinja2 environment settings:**

| Setting | Value | Effect |
|---------|-------|--------|
| `variable_start_string` | `${` | Variables use `${VAR}` syntax [src/kimi_cli/soul/agent.py:348]() |
| `variable_end_string` | `}` | Variables use `${VAR}` syntax [src/kimi_cli/soul/agent.py:349]() |
| `undefined` | `StrictUndefined` | Raises `SystemPromptTemplateError` for unknown variables [src/kimi_cli/soul/agent.py:350]() |

### AGENTS.md Discovery
The system prompt includes a `KIMI_AGENTS_MD` variable which is populated by `load_agents_md()` [src/kimi_cli/soul/agent.py:87-168](). This function discovers and merges `AGENTS.md` files from the project root down to the current working directory [src/kimi_cli/soul/agent.py:105-129](). It uses a leaf-first budget allocation to ensure deeper (more specific) files are not truncated in favor of shallower ones, capped at 32 KiB [src/kimi_cli/soul/agent.py:142-160]().

### Skills Integration
Available skills are discovered from various roots (Built-in, User, Project, Extra) and formatted into the `KIMI_SKILLS` variable [src/kimi_cli/soul/agent.py:488-494](). Skill discovery follows a layered mechanism where more specific scopes win over general ones [src/kimi_cli/skill/__init__.py:184-220](). Roots are ordered Project > User > Extra > Built-in [src/kimi_cli/skill/__init__.py:199-201](). The `resolve_skills_roots` function [src/kimi_cli/skill/__init__.py:184-192]() determines the order of skill directories to search, and `discover_skills_from_roots` [src/kimi_cli/skill/__init__.py:223-240]() then loads the skills, with earlier roots taking precedence for skills with the same name [tests/core/test_skill.py:160-189]().

Sources: [src/kimi_cli/soul/agent.py:87-168](), [src/kimi_cli/soul/agent.py:342-366](), [src/kimi_cli/skill/__init__.py:184-220](), [src/kimi_cli/skill/__init__.py:199-201](), [src/kimi_cli/skill/__init__.py:223-240](), [tests/core/test_skill.py:160-189]()

## Tool Loading and Dependency Injection

### KimiToolset and load_tools

The `KimiToolset` manages the lifecycle of tools [src/kimi_cli/soul/toolset.py:33](). The `load_tools()` method iterates through tool paths (e.g., `kimi_cli.tools.shell:Shell`) and instantiates them with dependencies by inspecting signatures [tests/core/test_load_agent.py:138-149]().

### Diagram: Tool Dependency Injection (System Name to Code Entity)

```mermaid
flowchart TD
    ToolPaths["'kimi_cli.tools.shell:Shell' (String)"] --> Loop{"For each tool_path"}
    Loop -->|Yes| LoadTool["_load_tool(tool_path, dependencies)"]
    
    LoadTool --> Parse["Parse 'module:class'"]
    Parse --> Import["importlib.import_module()"]
    Import --> GetClass["getattr(module, class_name)"]
    GetClass --> InspectSig["inspect.signature(tool_cls)"]
    
    InspectSig --> InjectLoop{"For each __init__ param"}
    InjectLoop -->|Positional| LookupDep["dependencies[param.annotation]"]
    LookupDep --> InjectLoop
    InjectLoop -->|Keyword-only| StopInject["Stop injection"]
    
    StopInject --> Instantiate["tool_cls(*args)"]
    Instantiate --> AddTool["KimiToolset.add(tool)"]
    AddTool --> Loop
    
    Loop -->|No| CheckErrors{"Any bad tools?"}
    CheckErrors -->|Yes| RaiseError["Raise InvalidToolError"]
    CheckErrors -->|No| Done["Return"]
```

**Dependency map built in `load_agent()`:**

| Key Type | Value |
|----------|-------|
| `Runtime` | `runtime` [src/kimi_cli/soul/agent.py:288]() |
| `Config` | `runtime.config` [src/kimi_cli/soul/agent.py:289]() |
| `BuiltinSystemPromptArgs` | `runtime.builtin_args` [src/kimi_cli/soul/agent.py:290]() |
| `Session` | `runtime.session` [src/kimi_cli/soul/agent.py:291]() |
| `DenwaRenji` | `runtime.denwa_renji` [src/kimi_cli/soul/agent.py:292]() |
| `Approval` | `runtime.approval` [src/kimi_cli/soul/agent.py:293]() |
| `LaborMarket` | `runtime.labor_market` [src/kimi_cli/soul/agent.py:294]() |
| `Environment` | `runtime.environment` [src/kimi_cli/soul/agent.py:295]() |

Sources: [src/kimi_cli/soul/agent.py:287-298](), [tests/core/test_load_agent.py:134-151]()

## Subagent Loading and Recursion

Subagents are defined in the `agent.yaml` specification. `load_agent()` handles them recursively to build a hierarchy.

### Fixed Subagent Recursion

For each fixed subagent:
1. A new runtime is created using `runtime.copy_for_fixed_subagent()`. This provides a fresh `LaborMarket` and `DenwaRenji` while preserving the core environment [src/kimi_cli/soul/agent.py:408-423]().
2. `load_agent()` is called recursively for the subagent's specification [src/kimi_cli/soul/agent.py:279]().
3. The resulting `Agent` definition is added to the parent's `LaborMarket` via `add_fixed_subagent()` [src/kimi_cli/soul/agent.py:281]().

### Dynamic Subagent Restoration

Dynamic subagents (created via tools during a session) are restored from `session.state.dynamic_subagents` [src/kimi_cli/soul/agent.py:321-332](). They maintain their own system prompts and context history but are managed by the root agent's `LaborMarket`.

Sources: [src/kimi_cli/soul/agent.py:275-284](), [src/kimi_cli/soul/agent.py:321-332](), [src/kimi_cli/soul/agent.py:408-438]()

## Error Handling

| Exception | Cause |
|-----------|-------|
| `SystemPromptTemplateError` | Jinja2 rendering failure (e.g., missing variable or syntax error) [src/kimi_cli/soul/agent.py:20]() |
| `InvalidToolError` | Failure to import or instantiate a tool due to missing dependencies or bad path [tests/core/test_load_agent.py:170]() |
| `MCPConfigError` | Error in MCP server configuration or connection [src/kimi_cli/soul/agent.py:20]() |

Sources: [src/kimi_cli/soul/agent.py:20](), [tests/core/test_load_agent.py:170]()

---

# Page: Subagent System and LaborMarket

# Subagent System and LaborMarket

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/default/explore.yaml](src/kimi_cli/agents/default/explore.yaml)
- [src/kimi_cli/agents/default/plan.yaml](src/kimi_cli/agents/default/plan.yaml)
- [src/kimi_cli/background/agent_runner.py](src/kimi_cli/background/agent_runner.py)
- [src/kimi_cli/background/manager.py](src/kimi_cli/background/manager.py)
- [src/kimi_cli/hooks/engine.py](src/kimi_cli/hooks/engine.py)
- [src/kimi_cli/subagents/core.py](src/kimi_cli/subagents/core.py)
- [src/kimi_cli/subagents/git_context.py](src/kimi_cli/subagents/git_context.py)
- [src/kimi_cli/subagents/runner.py](src/kimi_cli/subagents/runner.py)
- [src/kimi_cli/tools/agent/__init__.py](src/kimi_cli/tools/agent/__init__.py)
- [src/kimi_cli/tools/agent/description.md](src/kimi_cli/tools/agent/description.md)
- [tests/core/test_background_agent_kill.py](tests/core/test_background_agent_kill.py)
- [tests/core/test_prepare_soul.py](tests/core/test_prepare_soul.py)
- [tests/tools/test_agent_tool.py](tests/tools/test_agent_tool.py)

</details>



Purpose and Scope: This document provides a detailed technical deep dive into the subagent system of Kimi Code CLI, explaining how hierarchical agent delegation is implemented. It covers fixed versus dynamic subagents, the `LaborMarket` registry, `Runtime` cloning strategies, task delegation via the unified `Agent` tool (`kimi_cli.tools.agent:AgentTool`), and file-based persistence through `SubagentStore` and `BackgroundTaskStore`.

---

## 1. Overview: Fixed vs. Dynamic Subagents

The subagent architecture enables the main root agent to delegate specialized tasks to subordinate `KimiSoul` instances [src/kimi_cli/soul/kimisoul.py:18](). Subagents operate with their own isolated conversation history, system prompt snapshots, and toolsets, communicating results back to their caller upon completion.

There are two primary categories of subagents in the system:

| Subagent Category | Origin / Source | Lifecycle Management | Execution Mode | Primary Storage |
| :--- | :--- | :--- | :--- | :--- |
| **Fixed Subagents** | Declared under the `subagents` schema in `agent.json` or `agent.yaml` files [src/kimi_cli/agents/default/plan.yaml:30](). | Loaded statically at agent initialization via `LaborMarket`. | Synchronous (Foreground) via `ForegroundSubagentRunner` [src/kimi_cli/subagents/runner.py:197-203](). | `SubagentStore` [src/kimi_cli/subagents/store.py:1](). |
| **Dynamic Subagents** | Created at runtime via the unified `Agent` tool (`run_in_background=true`) [src/kimi_cli/tools/agent/__init__.py:39-46](). | Managed dynamically as asynchronous tasks via `BackgroundTaskManager`. | Asynchronous (Background) via `BackgroundAgentRunner` [src/kimi_cli/background/agent_runner.py:28-32](). | `BackgroundTaskStore` [src/kimi_cli/background/store.py:30-83]() & `SubagentStore`. |

Sources: [src/kimi_cli/soul/kimisoul.py:18](), [src/kimi_cli/tools/agent/__init__.py:39-46](), [src/kimi_cli/subagents/runner.py:197-203](), [src/kimi_cli/background/agent_runner.py:28-32](), [src/kimi_cli/subagents/store.py:1](), [src/kimi_cli/agents/default/plan.yaml:30]()

---

## 2. LaborMarket Management and Runtime Cloning

The `LaborMarket` serves as the central registry for agent types available for delegation. It stores `AgentTypeDefinition` records that specify descriptions, tool policies, model preferences, and when-to-use guidelines [tests/tools/test_agent_tool.py:33-40]().

### Runtime Cloning and Isolation

To prevent recursive delegation loops and manage resource sharing, the system clones the `Runtime` context when spawning subagents. Depending on whether the subagent is fixed or dynamic, different cloning functions configure the new `LaborMarket` and approval scopes.

Diagram: LaborMarket Sharing and Cloning
```mermaid
graph TD
    MainRuntime["Runtime (Main Root Agent)"]
    FixedRuntime["Runtime (Fixed Subagent)"]
    BGRuntime["Runtime (Background Subagent)"]

    MainLM["LaborMarket (Parent Registry)"]
    FixedLM["LaborMarket (Isolated Registry)"]

    MainRuntime -->|"runtime.labor_market"| MainLM
    FixedRuntime -->|"runtime.labor_market"| FixedLM
    BGRuntime -->|"runtime.labor_market"| MainLM

    MainRuntime -->|"copy_for_fixed_subagent()"| FixedRuntime
    MainRuntime -->|"copy_for_dynamic_subagent()"| BGRuntime

    style MainRuntime stroke-dasharray: 5 5
    style FixedRuntime stroke-dasharray: 5 5
    style BGRuntime stroke-dasharray: 5 5
```
Sources: [tests/tools/test_agent_tool.py:33-40](), [src/kimi_cli/subagents/runner.py:198-202](), [src/kimi_cli/background/agent_runner.py:42-51]()

**Isolation Rules:**
- **Fixed Subagents**: Initialized with an isolated `LaborMarket` copy via `copy_for_fixed_subagent()`, preventing recursive subagent nesting [src/kimi_cli/subagents/runner.py:198-202]().
- **Dynamic/Background Subagents**: Typically share the parent's `LaborMarket` via `copy_for_dynamic_subagent()` to allow dynamic task spawning where appropriate [src/kimi_cli/background/agent_runner.py:42-51]().

Sources: [tests/tools/test_agent_tool.py:33-40](), [src/kimi_cli/subagents/runner.py:198-202](), [src/kimi_cli/background/agent_runner.py:42-51]()

---

## 3. Subagent Execution and Lifecycle

Subagent execution is handled by two dedicated runners: `ForegroundSubagentRunner` for synchronous calls and `BackgroundAgentRunner` for asynchronous execution [src/kimi_cli/subagents/runner.py:197-203](), [src/kimi_cli/background/agent_runner.py:28-32]().

### Foreground Execution Pipeline

When the `Agent` tool is invoked without background flags [src/kimi_cli/tools/agent/__init__.py:131-132](), `ForegroundSubagentRunner` executes the subagent turn synchronously within the parent's control flow:
1. **Instance Preparation**: `_prepare_instance` creates or resumes the agent instance in the `SubagentStore` [src/kimi_cli/subagents/runner.py:205-208]().
2. **Soul Preparation**: `prepare_soul` builds the agent via `SubagentBuilder`, restores its conversation history from disk, and caches its system prompt [src/kimi_cli/subagents/core.py:36-86]().
3. **Execution & Summary Continuation**: `run_with_summary_continuation` executes the soul turn (`run_soul_checked`) [src/kimi_cli/subagents/runner.py:65-87](). If the output response length is below `SUMMARY_MIN_LENGTH` (200 characters), it issues a follow-up continuation prompt (`SUMMARY_CONTINUATION_PROMPT`) to gather missing technical details [src/kimi_cli/subagents/runner.py:40-48](), [src/kimi_cli/subagents/runner.py:142-173]().

### Background Execution Pipeline

Background subagents are managed by `BackgroundAgentRunner` inside worker tasks [src/kimi_cli/background/agent_runner.py:28-32]():
1. **Approval Context**: Sets the current approval source to `background_agent` with its specific `task_id` and `agent_id` [src/kimi_cli/background/agent_runner.py:57-64]().
2. **Output Teeing**: `SubagentOutputWriter` writes wire events concurrently to the subagent session log and the background task output path [src/kimi_cli/background/agent_runner.py:69-72]().
3. **Lifecycle Cleanup**: Enforces timeouts, catches `CancelledError` or `RunCancelled`, updates task statuses in the `SubagentStore` and `BackgroundTaskManager`, and ensures strong task references are cleaned up safely in a `finally` block [src/kimi_cli/background/agent_runner.py:74-132]().

Sources: [src/kimi_cli/subagents/runner.py:40-173](), [src/kimi_cli/subagents/core.py:36-86](), [src/kimi_cli/background/agent_runner.py:28-132]()

---

## 4. Task Delegation via the Unified Agent Tool

The unified `Agent` tool (`kimi_cli.tools.agent:AgentTool`) replaces legacy task creation tools and serves as the primary entry point for delegating work to built-in agents like `coder`, `explore`, and `plan` [src/kimi_cli/tools/agent/__init__.py:15-27]().

### Parameters and Constraints
- `description`: A short 3-5 word summary of the task [src/kimi_cli/tools/agent/__init__.py:22]().
- `prompt`: The specific instructions for the subagent [src/kimi_cli/tools/agent/__init__.py:23]().
- `subagent_type`: Defaults to `coder`; selects specialized built-in agent definitions [src/kimi_cli/tools/agent/__init__.py:24-27]().
- `model`: Optional model override [src/kimi_cli/tools/agent/__init__.py:28-34]().
- `resume`: Optional `agent_id` string to continue an existing session instead of spawning a new instance [src/kimi_cli/tools/agent/__init__.py:35-38]().
- `run_in_background`: Boolean flag to run asynchronously [src/kimi_cli/tools/agent/__init__.py:39-46]().
- `timeout`: Optional timeout in seconds (capped at 3600s) [src/kimi_cli/tools/agent/__init__.py:47-57]().

### Explore Agent Context Enhancement
When an `explore` subagent is initialized for a fresh run, `prepare_soul` automatically collects git repository metadata (branch name, working directory, dirty files, and recent commits) via `collect_git_context()` and prepends it to the prompt [src/kimi_cli/subagents/core.py:72-80](), [src/kimi_cli/subagents/git_context.py:18-80]().

Diagram: Delegation Flow Sequence
```mermaid
sequenceDiagram
    participant Parent as "KimiSoul (Root Agent)"
    participant AgentTool as "AgentTool (kimi_cli.tools.agent:AgentTool)"
    participant Runner as "ForegroundSubagentRunner (kimi_cli.subagents.runner)"
    participant Builder as "SubagentBuilder (kimi_cli.subagents.builder)"
    participant Core as "prepare_soul (kimi_cli.subagents.core)"
    participant SubSoul as "KimiSoul (Subagent Instance)"

    Parent->>AgentTool: "__call__(params: Params)"
    AgentTool->>Runner: "run(req: ForegroundRunRequest)"
    Runner->>Builder: "build_builtin_instance(agent_id, type_def, launch_spec)"
    Builder-->>Runner: "Agent (SoulAgent)"
    Runner->>Core: "prepare_soul(spec, runtime, builder, store)"
    Core->>SubSoul: "KimiSoul(agent, context)"
    Core-->>Runner: "soul, final_prompt"
    Runner->>SubSoul: "run_soul_checked(soul, final_prompt, ...)"
    SubSoul-->>Runner: "SoulRunFailure | None"
    Runner-->>AgentTool: "ToolReturnValue"
    AgentTool-->>Parent: "ToolReturnValue"
```
Sources: [src/kimi_cli/tools/agent/__init__.py:21-64](), [src/kimi_cli/subagents/core.py:36-86](), [src/kimi_cli/subagents/git_context.py:18-80](), [src/kimi_cli/subagents/runner.py:65-87]()

---

## 5. Data Persistence and Storage

Subagents rely on file-based persistence stores to maintain state across turns and sessions.

### `SubagentStore` Layout
Each subagent instance maintains an isolated directory containing:
- `state.json`: Instance metadata, current execution status, and launch specifications [src/kimi_cli/subagents/store.py:1-100]().
- `context.jsonl`: Conversation history and frozen system prompts [src/kimi_cli/soul/context.py:40-52]().
- `wire.jsonl`: Event logs emitted during subagent execution [src/kimi_cli/subagents/runner.py:85]().
- `prompt.txt`: The last rendered prompt snapshot [src/kimi_cli/subagents/core.py:82]().

### `BackgroundTaskStore` Layout
Background tasks managed by `BackgroundTaskManager` store operational data under:
- `spec.json`: The `TaskSpec` containing command line arguments or launch specs [src/kimi_cli/background/store.py:74-76]().
- `runtime.json`: The `TaskRuntime` tracking process IDs, execution status, and exit codes [src/kimi_cli/background/store.py:77]().
- `output.log`: Captured standard output and wire streams [src/kimi_cli/background/store.py:83]().

Sources: [src/kimi_cli/subagents/store.py:1-100](), [src/kimi_cli/soul/context.py:40-52](), [src/kimi_cli/subagents/runner.py:85](), [src/kimi_cli/subagents/core.py:82](), [src/kimi_cli/background/store.py:30-83]()

---

# Page: System Prompt Templating

# System Prompt Templating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/default/system.md](src/kimi_cli/agents/default/system.md)
- [src/kimi_cli/prompts/__init__.py](src/kimi_cli/prompts/__init__.py)
- [src/kimi_cli/utils/changelog.py](src/kimi_cli/utils/changelog.py)
- [src/kimi_cli/utils/frontmatter.py](src/kimi_cli/utils/frontmatter.py)
- [src/kimi_cli/utils/path.py](src/kimi_cli/utils/path.py)
- [src/kimi_cli/utils/term.py](src/kimi_cli/utils/term.py)
- [tests/core/test_default_agent.py](tests/core/test_default_agent.py)
- [tests/utils/test_list_directory.py](tests/utils/test_list_directory.py)

</details>



This page covers the technical details of the system prompt templating architecture in Kimi Code CLI. It details how Jinja2 templates are configured, how built-in and custom arguments are computed and injected, how hierarchical configuration instructions are merged, and how system prompts are frozen per session to maintain operational consistency.

---

## Template Syntax

System prompts use **Jinja2** templating configured to use `${variable_name}` syntax for variable substitution instead of standard Jinja2 `{{ variable_name }}` blocks to avoid conflicts with natural language text, shell commands, or source code snippets.

**Template Features:**
- **Variable Substitution:** `${variable_name}`
- **Control Flow Blocks:** `{% if %}` (standard Jinja2 blocks)
- **Undefined Behavior:** Configured with `StrictUndefined` to raise an error on missing variables.

**Example Template Structure:**
[src/kimi_cli/agents/default/system.md:1-5]()
```markdown
You are Kimi Code CLI, an interactive general AI agent running on a user's computer.

Your primary goal is to help users with software engineering tasks by taking action — use the tools available to you to make real changes on the user's system. You should also answer questions when asked. Always adhere strictly to the following system instructions and the user's requirements.

${ROLE_ADDITIONAL}
```

Sources: [src/kimi_cli/agents/default/system.md:1-5]()

---

## Builtin Template Arguments

The system provides a set of built-in arguments automatically injected into every system prompt template via the `BuiltinSystemPromptArgs` dataclass. These arguments are computed dynamically during `Runtime` initialization.

### BuiltinSystemPromptArgs Structure

| Argument | Type | Description |
|----------|------|-------------|
| `KIMI_NOW` | `str` | The current ISO 8601 datetime. |
| `KIMI_WORK_DIR` | `KaosPath` | The absolute path of the current working directory. |
| `KIMI_WORK_DIR_LS` | `str` | A compact tree listing of the current working directory (up to 2 levels) [src/kimi_cli/utils/path.py:87-100](). |
| `KIMI_AGENTS_MD` | `str` | Concatenated content of `AGENTS.md` files from project root to leaf. |
| `KIMI_SKILLS` | `str` | Formatted information about available skills discovered in the environment. |
| `KIMI_ADDITIONAL_DIRS_INFO` | `str` | Formatted information about additional directories in the workspace. |
| `KIMI_OS` | `str` | The operating system kind (e.g., 'Windows', 'macOS', 'Linux'). |
| `KIMI_SHELL` | `str` | The shell executable used by the Shell tool. |

Sources: [src/kimi_cli/utils/path.py:87-133]()

---

## Builtin Arguments Computation Flow

The following diagram bridges the Natural Language concepts to the Code Entities responsible for computing and storing them within the runtime environment.

### Natural Language to Code Entity Mapping: Argument Computation
```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        BSPA["BuiltinSystemPromptArgs"]
        LoadAMD["load_agents_md()"]
        ListDir["list_directory()"]
        EnvDetect["Environment"]
        KaosPath["KaosPath"]
        Runtime["Runtime"]
    end

    subgraph NaturalLanguageSpace["Natural Language Space"]
        Time[""Current Time" (KIMI_NOW)"]
        WorkDir[""Working Directory" (KIMI_WORK_DIR)"]
        DirLS[""Directory Listing" (KIMI_WORK_DIR_LS)"]
        AgentsDoc[""AGENTS.md Content" (KIMI_AGENTS_MD)"]
        OSInfo[""Operating System" (KIMI_OS)"]
        ShellInfo[""Shell Executable" (KIMI_SHELL)"]
    end

    Runtime --> BSPA
    BSPA --> LoadAMD
    BSPA --> ListDir
    BSPA --> EnvDetect
    
    Time --- BSPA
    WorkDir --- KaosPath
    DirLS --- ListDir
    AgentsDoc --- LoadAMD
    OSInfo --- EnvDetect
    ShellInfo --- EnvDetect
```
Sources: [src/kimi_cli/utils/path.py:87-100]()

---

## AGENTS.md Discovery and Merging

The `KIMI_AGENTS_MD` argument is populated by searching for hierarchical configuration instructions. It performs a root-to-leaf search for `AGENTS.md` (or `.kimi/AGENTS.md`) files starting from the project root (nearest `.git` directory) down to the current working directory.

- **Discovery Logic:** Checks `.kimi/AGENTS.md`, then `AGENTS.md`, then `agents.md`. Within a single directory, uppercase and lowercase variants are resolved deterministically.
- **Traversal:** Identifies the project root using repository boundaries and collects directories in root-to-leaf order.
- **Budgeting:** Total size is capped at 32 KiB (`_AGENTS_MD_MAX_BYTES`). Budget is allocated leaf-first so that more specific instructions in deeper directories take precedence over shallower ones.
- **Formatting:** Discovered files are concatenated with source annotations (e.g., `<!-- From: path/to/AGENTS.md -->`).

Sources: [src/kimi_cli/utils/path.py:185-200]()

---

## Custom Template Arguments

Agent specifications (defined in `agent.json` or YAML files) can define custom template arguments in the `system_prompt_args` configuration field. These are merged with built-in arguments during rendering.

**Example Agent Spec (YAML):**
```yaml
agent:
  name: "Coder"
  system_prompt_path: "./system.md"
  system_prompt_args:
    ROLE_ADDITIONAL: "You are now running as a subagent specialized in Python."
```

**Rendering Logic:**
1. The agent specification is loaded using `load_agent_spec`.
2. Custom `system_prompt_args` from the specification are merged with `BuiltinSystemPromptArgs`.
3. Frontmatter in the template file is parsed and stripped from the final body using `parse_frontmatter()`. [src/kimi_cli/utils/frontmatter.py:9-40]()
4. If a variable in the template is missing from the merged arguments, a `jinja2.UndefinedError` is raised and caught as a `SystemPromptTemplateError`.

Sources: [src/kimi_cli/utils/frontmatter.py:9-40]()

---

## Dynamic Injections and Reminders

While the base system prompt is frozen per session, Kimi CLI supports dynamic content injection during active turns via `<system>` and `<system-reminder>` tags.

- **System Tags:** Used for supplementary context relevant to the current task. [src/kimi_cli/agents/default/system.md:19]()
- **System Reminder Tags:** Used for authoritative system directives that override or constrain behavior (e.g., read-only constraints in Plan Mode). [src/kimi_cli/agents/default/system.md:21]()

Sources: [src/kimi_cli/agents/default/system.md:19-21]()

---

## Template Rendering Pipeline

The rendering process ensures that the system prompt is correctly formatted before being passed to the LLM backend.

### Natural Language to Code Entity Mapping: Rendering Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RawTmpl[""Raw Template File" (system.md)"]
        FinalPrompt[""Rendered System Prompt""]
        IncludeDir[""Include Directive""]
        FM[""YAML Frontmatter""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        JinjaEnv["JinjaEnvironment"]
        FileSystemLoader["FileSystemLoader"]
        StrictUndefined["StrictUndefined"]
        SPTE["SystemPromptTemplateError"]
        BSPA["BuiltinSystemPromptArgs"]
        PFM["parse_frontmatter()"]
    end

    RawTmpl --> PFM
    PFM --> FM
    RawTmpl --> JinjaEnv
    FileSystemLoader --> JinjaEnv
    JinjaEnv --> StrictUndefined
    BSPA --> JinjaEnv
    JinjaEnv --> FinalPrompt
    IncludeDir --> JinjaEnv
    JinjaEnv -- "UndefinedError" --> SPTE
```

**Advanced Features:**
- **Includes:** Templates support `{% include "other.md" %}` statements. The `FileSystemLoader` resolves these relative to the agent file directory.
- **Strictness:** Using `StrictUndefined` ensures that any missing template variable results in an immediate failure rather than emitting an empty string.

Sources: [src/kimi_cli/utils/frontmatter.py:9-40]()

---

## System Prompt Freezing

To maintain operational consistency across turns within a single session, the rendered system prompt is **frozen** at session initialization.

1. When a session is created or loaded, the system prompt is rendered once using the `Runtime` context.
2. The resulting rendered string is stored directly within the session state, ensuring subsequent conversation turns use identical baseline instructions.
3. While the underlying `Runtime` context may evolve, the prompt content remains stable for the lifetime of that session state.

Sources: [tests/core/test_default_agent.py:15-19]()

---

## Error Handling

### SystemPromptTemplateError
This exception is raised under the following conditions:
- **Missing Variables:** A template references a variable not present in `BuiltinSystemPromptArgs` or the agent's custom arguments.
- **Syntax Errors:** Invalid Jinja2 syntax (e.g., unclosed tags or invalid control flow blocks).
- **Resolution Failures:** An included template file cannot be located by the loader.

Sources: [tests/core/test_default_agent.py:15-19]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/worktree-status/SKILL.md](.agents/skills/worktree-status/SKILL.md)
- [docs/en/customization/skills.md](docs/en/customization/skills.md)
- [docs/zh/customization/skills.md](docs/zh/customization/skills.md)
- [src/kimi_cli/skill/__init__.py](src/kimi_cli/skill/__init__.py)
- [tests/core/test_skill.py](tests/core/test_skill.py)

</details>



## Purpose and Scope

The Skills System provides a mechanism for dynamically loading specialized instructions or structured workflows into the agent's context. Skills are discovered from a layered hierarchy of directories and can be invoked on-demand via slash commands or automatically by the LLM. This system enables extensibility through built-in skills shipped with the package, user-defined skills stored in configuration directories (`~/.config/agents/skills`, `~/.agents/skills`), and project-specific skills committed to version control (`.agents/skills`) [docs/en/customization/skills.md:3-7](), [src/kimi_cli/skill/__init__.py:55-64](), [src/kimi_cli/skill/__init__.py:80-86]().

The system supports two primary skill types: **Standard Skills** (instructional Markdown providing knowledge-based guidance) and **Flow Skills** (structured multi-step agent workflows defined by diagrams) [docs/en/customization/skills.md:15-16](), [src/kimi_cli/skill/__init__.py:22-22]().

Sources: [docs/en/customization/skills.md:3-7](), [src/kimi_cli/skill/__init__.py:22-64](), [src/kimi_cli/skill/__init__.py:80-86]()

---

## Skill Discovery Hierarchy

Skills are discovered through a hierarchical system. The system searches multiple directory locations and builds a unified skill index. When multiple skills share the same name, the priority order is:

**Project > User > Extra > Built-in** [docs/en/customization/skills.md:22-24]()

### Discovery Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Configuration (~/.config/agents/skills, ~/.agents/skills)"]
        ProjectConfig["Project Configuration (.agents/skills)"]
        CLIFlags["CLI Flags (--skills-dir)"]
        ExtraConfig["Extra Config (extra_skill_dirs)"]
        Builtin["Built-in Skills (src/kimi_cli/skills/)"]
    end

    subgraph "Code Entity Space"
        resolve_skills_roots["resolve_skills_roots() [src/kimi_cli/skill/__init__.py:184-190]"]
        discover_skills_from_roots["discover_skills_from_roots() [tests/core/test_skill.py:14-14]"]
        index_skills["index_skills()"]
        Skill["Skill Class [src/kimi_cli/skill/__init__.py:22-32]"]
        BuiltinSystemPromptArgs["BuiltinSystemPromptArgs [src/kimi_cli/soul/agent.py:47-66]"]
    end

    UserConfig --> resolve_skills_roots
    ProjectConfig --> resolve_skills_roots
    CLIFlags --> resolve_skills_roots
    ExtraConfig --> resolve_skills_roots
    Builtin --> resolve_skills_roots

    resolve_skills_roots -->|"list[ScopedSkillsRoot]"| discover_skills_from_roots
    discover_skills_from_roots -->|"list[Skill]"| index_skills
    index_skills -->|"dict[str, Skill]"| Skill
    Skill -->|"Formatted as KIMI_SKILLS"| BuiltinSystemPromptArgs
```

**Discovery Logic Implementation:**
*   **Layered Roots**: `resolve_skills_roots` determines search paths based on environment, configuration, and CLI flags [src/kimi_cli/skill/__init__.py:184-190]().
*   **Brand vs Generic**: User and project skills are split into "Brand" (e.g., `~/.kimi/skills`, `~/.claude/skills`, `~/.codex/skills`) and "Generic" (e.g., `~/.config/agents/skills`, `~/.agents/skills`) groups [src/kimi_cli/skill/__init__.py:55-99](), [docs/en/customization/skills.md:30-40]().
*   **Merge Policy**: By default, all existing brand directories are merged in priority order (`kimi` > `claude` > `codex`), controlled by `merge_all_available_skills` [src/kimi_cli/skill/__init__.py:118-144](), [docs/en/customization/skills.md:42-49]().
*   **Project Root Detection**: Discovery starts at the project root (nearest `.git` ancestor of the work directory via `find_project_root`) to ensure monorepo subdirectories can access repository-level skills [src/kimi_cli/skill/__init__.py:165-168]().

Sources: [src/kimi_cli/skill/__init__.py:55-190](), [docs/en/customization/skills.md:20-70](), [tests/core/test_skill.py:160-211]()

---

## Skill File Format and Data Model

### SKILL.md Structure
A skill is primarily a directory containing a `SKILL.md` file [docs/en/customization/skills.md:7-7](). The system also supports flat `.md` files placed directly in a skills root, where the filename serves as the skill name [docs/en/customization/skills.md:93-102]().

*   **Frontmatter Fields**: Metadata is parsed via `parse_frontmatter` [src/kimi_cli/skill/__init__.py:20-20]().
    *   `name`: Unique identifier. Defaults to the directory or filename [docs/en/customization/skills.md:170-170]().
    *   `description`: Summary used by the LLM. Falls back to the first non-empty body line if omitted [docs/en/customization/skills.md:106-113]().
    *   `type`: `standard` or `flow` [src/kimi_cli/skill/__init__.py:22-22]().

### Data Entities

```mermaid
classDiagram
    class Skill {
        +str name
        +str description
        +SkillType type
        +KaosPath dir
        +KaosPath skill_md_file
        +Flow flow
        +SkillScope scope
    }
    class Flow {
        +dict nodes
        +dict outgoing
        +str begin_id
        +str end_id
    }
    class BuiltinSystemPromptArgs {
        +str KIMI_SKILLS
        +str KIMI_AGENTS_MD
    }
    Skill "1" --o "0..1" Flow : contains
    Skill --|> BuiltinSystemPromptArgs : formatted into
```

Sources: [src/kimi_cli/skill/__init__.py:21-25](), [docs/en/customization/skills.md:106-175](), [src/kimi_cli/soul/agent.py:47-66]()

---

## System Prompt Integration

Skills are injected into the agent's system prompt so the LLM is aware of available capabilities without loading full documentation into context initially.

### Integration Data Flow

```mermaid
graph LR
    subgraph "Code Entity Space"
        resolve_skills_roots["resolve_skills_roots() [src/kimi_cli/skill/__init__.py:184-190]"]
        discover_skills_from_roots["discover_skills_from_roots() [tests/core/test_skill.py:14-14]"]
        format_skills_for_prompt["format_skills_for_prompt()"]
        BuiltinSystemPromptArgs["BuiltinSystemPromptArgs [src/kimi_cli/soul/agent.py:47-66]"]
        load_agent["load_agent() [src/kimi_cli/agentspec.py]"]
        JinjaEnvironment["JinjaEnvironment"]
    end

    subgraph "Natural Language Space"
        KIMI_SKILLS_var["KIMI_SKILLS variable"]
        FinalSystemPrompt["Final System Prompt"]
        LLMReasoner["LLM Reasoner"]
        ReadFileToolCall["ReadFile(SKILL.md) Tool Call"]
    end

    resolve_skills_roots --> discover_skills_from_roots
    discover_skills_from_roots -->|"list[Skill]"| format_skills_for_prompt
    format_skills_for_prompt -->|"Formatted string"| BuiltinSystemPromptArgs
    BuiltinSystemPromptArgs -->|"KIMI_SKILLS"| KIMI_SKILLS_var
    KIMI_SKILLS_var --> load_agent
    load_agent -->|"Jinja2 template"| JinjaEnvironment
    JinjaEnvironment -->|"Rendered"| FinalSystemPrompt
    FinalSystemPrompt --> LLMReasoner
    LLMReasoner -->|"Decides to read SKILL.md"| ReadFileToolCall
```

**Mechanism:**
1.  **Metadata Injection**: Skill names, paths, and descriptions are grouped by origin scope (`Project` / `User` / `Extra` / `Built-in`) and assigned to `KIMI_SKILLS` [src/kimi_cli/skill/__init__.py:191-205](), [src/kimi_cli/soul/agent.py:58-59]().
2.  **Progressive Disclosure**: The LLM reads summaries in the system prompt and decides independently whether to fetch the full `SKILL.md` via file tools [docs/en/customization/skills.md:7-7]().
3.  **AGENTS.md Context**: `KIMI_AGENTS_MD` supplements this by injecting `AGENTS.md` contents discovered from the project root down to the working directory [src/kimi_cli/soul/agent.py:87-104]().

Sources: [src/kimi_cli/skill/__init__.py:184-210](), [docs/en/customization/skills.md:7-8](), [src/kimi_cli/soul/agent.py:47-104]()

---

## Flow Skills

Flow Skills define multi-turn automated workflows using graph structures embedded in Markdown.

*   **Parsing**: Supported formats include Mermaid and D2, parsed via `parse_mermaid_flowchart` [src/kimi_cli/skill/__init__.py:19-19]() and `parse_d2_flowchart` [src/kimi_cli/skill/__init__.py:18-18]().
*   **Execution Logic**: Flows require `BEGIN` and `END` nodes [tests/core/test_skill.py:118-120](). The agent executes instructions sequentially across turns.
*   **Invocation**: Triggered using the `/flow:<name>` slash command, automating multi-turn interactions [docs/zh/customization/skills.md:271-272]().

Sources: [src/kimi_cli/skill/__init__.py:16-19](), [docs/zh/customization/skills.md:270-294](), [tests/core/test_skill.py:105-132]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/toolset.py](src/kimi_cli/soul/toolset.py)
- [tests/core/test_kimisoul_repeat.py](tests/core/test_kimisoul_repeat.py)
- [tests/core/test_toolset.py](tests/core/test_toolset.py)

</details>



The purpose of this page is to provide a comprehensive, high-level overview of the tool architecture, built-in tool categories, and extensibility mechanisms in the Kimi Code CLI codebase. The tool system is the extensible framework that enables the AI agent to interact with files, execute commands, search the web, delegate to subagents, and integrate with external services. 

As a PARENT page, this document summarizes core concepts and links to dedicated child pages for deep technical details.

- [Tool Architecture and Execution](#6.1) — Document `KimiToolset`, `CallableTool2` interface, tool registration, `ToolReturnValue` types, and the execution pipeline with approval gating
- [File System Tools](#6.2) — Detail `ReadFile`, `ReadMediaFile`, `WriteFile`, `StrReplaceFile`, `Glob`, `Grep` tools with their parameters, validation, and safety constraints
- [Shell and System Tools](#6.3) — Cover `Shell` tool for command execution, environment management, approval requirements, and background task tools (`TaskList`, `TaskOutput`, `TaskStop`)
- [Web Tools](#6.4) — Document `SearchWeb` and `FetchURL` tools, integration with Moonshot Search service, OAuth configuration
- [Planning and Meta-Cognitive Tools](#6.5) — Explain `SetTodoList`, `EnterPlanMode`, `ExitPlanMode`, `Think` tool, and how Plan Mode restricts tool usage
- [Agent Coordination Tools](#6.6) — Document the unified `Agent` tool, `AskUserQuestion` tool, how they interact with `LaborMarket`, and subagent lifecycle
- [MCP Integration](#6.7) — Cover MCP tool loading, `kimi mcp` commands, OAuth authentication for MCP servers, HTTP and stdio transports
- [Plugin System](#6.8) — Document the plugin system for extending the agent with custom tools via `plugin.json` manifests, installation, tool definition format, and `kimi plugin` commands
- [Hooks System](#6.9) — Document the Hooks lifecycle system, hook event types, `config.toml` hook config, `HookEngine`, `WireHookHandle`, and use cases

---

## Tool Architecture

The tool system is built around the `KimiToolset` class [src/kimi_cli/soul/toolset.py:207-208](), which implements the `Toolset` protocol from the `kosong` library [src/kimi_cli/soul/toolset.py:15-23](). Tools are represented as either `CallableTool` or `CallableTool2` instances [src/kimi_cli/soul/toolset.py:106]().

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `KimiToolset` | Class | Central registry for all tools; manages discovery, registration, deduplication, and execution [src/kimi_cli/soul/toolset.py:207-221](). |
| `CallableTool2[Params]` | Generic Interface | Base interface for tools where `Params` is a Pydantic model and `__call__` returns a `ToolReturnValue` [src/kimi_cli/soul/toolset.py:106](), [tests/core/test_toolset.py:10-12](). |
| `ToolReturnValue` | Type Alias | The result of a tool execution, representing the data returned to the LLM [src/kimi_cli/soul/toolset.py:210](). |
| `current_tool_call` | `ContextVar` | Thread-safe storage for the `ToolCall` metadata of the tool currently being executed [src/kimi_cli/soul/toolset.py:59](). |
| `HookEngine` | Class | Manages lifecycle hooks like `PreToolUse` and `PostToolUse` [src/kimi_cli/soul/toolset.py:34](). |

### Code-to-Logic Mapping

The following diagram bridges high-level tool concepts to specific code entities within the `kimi-cli` architecture.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        KTS_KimiToolset["KimiToolset (src/kimi_cli/soul/toolset.py)"] -- "registers" --> CT2_CallableTool2["CallableTool2 (kosong.tooling)"]
        KTS_KimiToolset -- "triggers" --> HE_HookEngine["HookEngine (src/kimi_cli/hooks/engine.py)"]
        TS_TestToolset["test_toolset.py (tests/core/test_toolset.py)"] -- "tests" --> KTS_KimiToolset
        TR_RepeatTest["test_kimisoul_repeat.py (tests/core/test_kimisoul_repeat.py)"] -- "tests" --> KTS_KimiToolset
    end

    subgraph "Natural_Language_Space"
        REG_Tool_Registration["Tool Registration"]
        EXEC_Tool_Execution["Tool Execution"]
        SAFE_Safety_Hooks["Safety Hooks"]
        STATE_Agent_Context["Agent Context"]
    end

    REG_Tool_Registration -.-> KTS_KimiToolset
    EXEC_Tool_Execution -.-> CT2_CallableTool2
    SAFE_Safety_Hooks -.-> HE_HookEngine
    STATE_Agent_Context -.-> KTS_KimiToolset
```

Sources: [src/kimi_cli/soul/toolset.py:15-106](), [tests/core/test_toolset.py:1-20]()

---

## Tool Execution Pipeline

When the LLM generates tool calls, they are processed by `KimiToolset`. The pipeline ensures that arguments are valid, hooks are executed, and results are properly formatted for the agent's context.

1.  **Context Setup**: Sets the `current_tool_call` context variable to allow tools to access their own call metadata [src/kimi_cli/soul/toolset.py:59](), [src/kimi_cli/soul/toolset.py:93-98]().
2.  **Deduplication**: Checks if the exact same tool call was already made in the current step to share results [tests/core/test_toolset.py:200-236](). This includes canonicalizing JSON arguments to treat semantically identical calls (e.g., different key order) as duplicates [src/kimi_cli/soul/toolset.py:175-181](), [src/kimi_cli/soul/toolset.py:184-193]().
3.  **Safety Reminders**: If a tool is called repeatedly with identical parameters across turns, the system appends a `<system-reminder>` to the result [src/kimi_cli/soul/toolset.py:116-150]().
4.  **Infinite Loop Protection**: The system will force stop a turn after 12 consecutive identical tool calls to prevent resource exhaustion [src/kimi_cli/soul/toolset.py:156](), [tests/core/test_kimisoul_repeat.py:125-150]().
5.  **Pre-Use Hooks**: Triggers the `PreToolUse` event via the `HookEngine` [src/kimi_cli/soul/toolset.py:34]().
6.  **Execution**: Calls the tool's implementation (usually `await tool(params)`).
7.  **Post-Use Hooks**: Triggers `PostToolUse` (on success) or `PostToolUseFailure` (on exception).

For details on the execution pipeline and approval gating, see [Tool Architecture and Execution](#6.1).

Sources: [src/kimi_cli/soul/toolset.py:34-193](), [tests/core/test_toolset.py:200-236](), [tests/core/test_kimisoul_repeat.py:125-150]()

---

## Built-in Tool Categories

The system provides a rich set of built-in tools organized by functional area:

| Category | Primary Tools | Description |
|----------|---------------|-------------|
| **File System** | `ReadFile`, `WriteFile`, `StrReplaceFile`, `Glob`, `Grep` | Low-level file manipulation and searching. |
| **System** | `Shell`, `TaskList`, `TaskOutput`, `TaskStop` | Execution of arbitrary shell commands and background task management. |
| **Web** | `SearchWeb`, `FetchURL` | External information retrieval via Moonshot Search and Fetch services. |
| **Meta-Cognitive** | `Think`, `SetTodoList` | Planning, reasoning, and internal state management. |
| **Coordination** | `Agent`, `AskUserQuestion` | Delegation of work to sub-agents via the Labor Market and direct user interaction. |

For detailed parameters, safety constraints, and category-specific behavior, refer to:
- [File System Tools](#6.2)
- [Shell and System Tools](#6.3)
- [Web Tools](#6.4)
- [Planning and Meta-Cognitive Tools](#6.5)
- [Agent Coordination Tools](#6.6)

Sources: [src/kimi_cli/soul/toolset.py:207-221]()

---

## Extensibility and Integration

Kimi CLI is designed to be extended through multiple external and internal mechanisms:

- **MCP Integration**: Load tools from any server implementing the Model Context Protocol. `KimiToolset` manages MCP server snapshots and status [src/kimi_cli/soul/toolset.py:40-41](). For details, see [MCP Integration](#6.7).
- **Plugin System**: Add custom tools via `plugin.json` manifests without modifying the core codebase. For details, see [Plugin System](#6.8).
- **Hooks System**: Intercept tool lifecycle events for logging, formatting, or security checks [src/kimi_cli/soul/toolset.py:34](). For details, see [Hooks System](#6.9).

Sources: [src/kimi_cli/soul/toolset.py:34-48]()

---

# Page: Tool Architecture and Execution

# Tool Architecture and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/toolset.py](src/kimi_cli/soul/toolset.py)
- [src/kimi_cli/tools/__init__.py](src/kimi_cli/tools/__init__.py)
- [src/kimi_cli/tools/web/fetch.py](src/kimi_cli/tools/web/fetch.py)
- [src/kimi_cli/tools/web/search.py](src/kimi_cli/tools/web/search.py)
- [tests/core/test_kimisoul_repeat.py](tests/core/test_kimisoul_repeat.py)
- [tests/core/test_toolset.py](tests/core/test_toolset.py)

</details>



This document details the architecture of the tool system in Kimi CLI. It covers `KimiToolset`, the `CallableTool2` interface, tool registration, result types (`ToolReturnValue`), argument canonicalization, deduplication, and the tool execution pipeline with approval gating.

Sources: [src/kimi_cli/soul/toolset.py:1-1104]()

---

## Tool System Architecture

The core of the tool subsystem is `KimiToolset`, which inherits from `kosong.tooling.Toolset` [src/kimi_cli/soul/toolset.py:22-23](). It manages tool registration, execution dispatch, concurrency control, deduplication, and lifecycle hooks.

The following diagram bridges the abstract tool categories in the natural language space to their concrete Python classes and registry structures in the codebase.

**Tool System Entity Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BuiltinCategory["BuiltinTools"]
        MCPCategory["MCPServers"]
        ExternalCategory["ExternalWireTools"]
    end
    
    subgraph "CodeEntitySpace"
        KimiToolsetClass["KimiToolset"]
        ToolDict["_tool_dict:dict[str,ToolType]"]
        HiddenDict["_hidden_tools:set[str]"]
        MCPServerDict["_mcp_servers:dict[str,MCPServerInfo]"]
        HookEngineInst["_hook_engine:HookEngine"]
        
        CallableToolType["CallableTool2[T]"]
        MCPToolType["MCPTool"]
        WireToolType["WireExternalTool"]
    end
    
    BuiltinCategory -->|Registers| KimiToolsetClass
    MCPCategory -->|Registers| KimiToolsetClass
    ExternalCategory -->|Registers| KimiToolsetClass
    
    KimiToolsetClass --> ToolDict
    KimiToolsetClass --> HiddenDict
    KimiToolsetClass --> MCPServerDict
    KimiToolsetClass --> HookEngineInst
    
    ToolDict --> CallableToolType
    ToolDict --> WireToolType
    MCPServerDict --> MCPToolType
```
Sources: [src/kimi_cli/soul/toolset.py:22-23](), [src/kimi_cli/soul/toolset.py:227-245]()

### Registry State Fields

`KimiToolset` maintains internal dictionaries and state tracking variables to control tool availability and runtime behavior:

| Field Name | Data Type | Role in Architecture |
|---|---|---|
| `_tool_dict` | `dict[str, ToolType]` | Maps tool names to executable instances (`CallableTool` or `CallableTool2`) [src/kimi_cli/soul/toolset.py:229]() |
| `_hidden_tools` | `set[str]` | Tracks tool names hidden from LLM schema discovery while remaining callable [src/kimi_cli/soul/toolset.py:230]() |
| `_mcp_servers` | `dict[str, MCPServerInfo]` | Manages connected Model Context Protocol servers and their exposed tools [src/kimi_cli/soul/toolset.py:231]() |
| `_hook_engine` | `HookEngine` | Fires lifecycle events (`PreToolUse`, `PostToolUse`) during execution [src/kimi_cli/soul/toolset.py:234]() |

Sources: [src/kimi_cli/soul/toolset.py:227-245]()

---

## Tool Types and Interfaces

Tools conform to protocols defined in the `kosong` library and extended within `kimi_cli`.

### CallableTool2 and Parameter Validation

Typed tools implement `CallableTool2[T]`, where `T` is a Pydantic `BaseModel` subclass defining parameters [src/kimi_cli/soul/toolset.py:17](). For instance, the `SearchWeb` tool defines its input schema via `Params(BaseModel)` and implements asynchronous execution in `__call__(self, params: Params)` [src/kimi_cli/tools/web/search.py:18-57]().

Sources: [src/kimi_cli/soul/toolset.py:15-23](), [src/kimi_cli/tools/web/search.py:18-57]()

---

## Tool Execution Pipeline and Approval Gating

When the LLM requests a tool call, `KimiToolset.handle()` dispatches execution through context variable setup, argument validation, hook checks, approval gating, and tool execution.

The following diagram illustrates the execution pipeline from LLM request to tool completion, mapping runtime execution steps to internal code methods, bridging natural language intent to concrete execution methods.

**Tool Execution Pipeline**
```mermaid
sequenceDiagram
    participant LLM as LLMAgentLoop
    participant TS as KimiToolsetHandle
    participant HE as HookEngineTrigger
    participant App as ApprovalRequest
    participant Tool as CallableTool2Call

    LLM->>TS: "handle(tool_call)"
    TS->>TS: "current_tool_call.set(tool_call)"
    TS->>HE: "trigger('PreToolUse', tool_call.name)"
    alt Hook Denied
        HE-->>TS: "Action: block"
        TS-->>LLM: "ToolResult(ToolError)"
    else Hook Allowed
        HE-->>TS: "Action: allow"
        TS->>App: "request(tool_name, action, description)"
        alt Approval Rejected
            App-->>TS: "ApprovalRejected"
            TS-->>LLM: "ToolResult(ToolError)"
        else Approval Granted
            App-->>TS: "Approved"
            TS->>Tool: "await tool(params)"
            Tool-->>TS: "ToolReturnValue"
            TS->>HE: "trigger('PostToolUse')"
            TS-->>LLM: "ToolResult"
        end
    end
    TS->>TS: "current_tool_call.reset()"
```
Sources: [src/kimi_cli/soul/toolset.py:438-577](), [src/kimi_cli/tools/shell/__init__.py:92-105]()

### Context Variables

`kimi_cli.soul.toolset` establishes several `ContextVar` instances during tool execution:
* `current_tool_call`: Holds the active `ToolCall` object [src/kimi_cli/soul/toolset.py:59]().
* `_current_step_no`: Tracks the agent step number [src/kimi_cli/soul/toolset.py:60]().
* `_current_session_id`: Stores the current session identifier [src/kimi_cli/soul/toolset.py:62]().

Tools can retrieve the active tool call via `get_current_tool_call_or_none()` to obtain tracking IDs or establish background tasks [src/kimi_cli/soul/toolset.py:93-98](), [src/kimi_cli/tools/web/search.py:67-68]().

Sources: [src/kimi_cli/soul/toolset.py:59-63](), [src/kimi_cli/soul/toolset.py:93-98]()

---

## Result Types and Error Handling

Tool execution yields a `ToolReturnValue` union (such as `ToolOk` or `ToolError`) [src/kimi_cli/wire/types.py:46](). The `ToolResultBuilder` utility handles buffering, truncation, and tail extraction for stdout/stderr streams.

| Builder Method / Property | Return Type | Description |
|---|---|---|
| `ToolResultBuilder.write(text)` | `int` | Writes text to the buffer, respecting `max_chars` and `max_line_length` [src/kimi_cli/tools/utils.py:91-128]() |
| `ToolResultBuilder.tail(max_lines)` | `str` | Extracts trailing non-empty lines for brief error summaries [src/kimi_cli/tools/utils.py:130-148]() |
| `ToolResultBuilder.ok(message, brief)` | `ToolReturnValue` | Constructs a successful `ToolReturnValue` (`is_error=False`) [src/kimi_cli/tools/utils.py:160-179]() |
| `ToolResultBuilder.error(message, brief)` | `ToolReturnValue` | Constructs a failed `ToolReturnValue` (`is_error=True`) [src/kimi_cli/tools/utils.py:181-199]() |

Sources: [src/kimi_cli/tools/utils.py:54-200]()

---

## Deduplication and Repetition Management

`KimiToolset` calculates stable argument hashes using `_args_hash()` and canonical JSON serialization via `_canonical_tool_arguments()` to detect duplicate tool invocations within a step [src/kimi_cli/soul/toolset.py:86-193]().

### Repetition Reminders

When identical calls repeat across steps, `_build_repeat_reminder()` injects escalating reminders into the tool output [src/kimi_cli/soul/toolset.py:161-173]():
* **Level 1 (`streak >= 3`)**: Appends `_REMINDER_TEXT_1` warning against repeating identical calls [src/kimi_cli/soul/toolset.py:153](), [src/kimi_cli/soul/toolset.py:170-171]().
* **Level 2 (`streak >= 5`)**: Appends `_make_reminder_text_2` with exact repetition counts and parameter summaries [src/kimi_cli/soul/toolset.py:154](), [src/kimi_cli/soul/toolset.py:168-169]().
* **Level 3 (`streak >= 8`)**: Appends `_REMINDER_TEXT_3` instructing the LLM to stop tool calls immediately and report the deadlock [src/kimi_cli/soul/toolset.py:155](), [src/kimi_cli/soul/toolset.py:166-167]().
* **Force Stop (`streak >= 12`)**: Terminates the turn with a `tool_call_repeat` stop reason [src/kimi_cli/soul/toolset.py:156](), [tests/core/test_kimisoul_repeat.py:149-150]().

Sources: [src/kimi_cli/soul/toolset.py:116-173](), [tests/core/test_kimisoul_repeat.py:125-150]()

---

## Special Behaviors: SkipThisTool and Tool Visibility

### SkipThisTool Exception
During initialization, a tool can raise `SkipThisTool` to omit itself from registration when external dependencies or configuration keys are missing [src/kimi_cli/tools/__init__.py:11-14](), [src/kimi_cli/tools/web/search.py:48-49]().

Sources: [src/kimi_cli/tools/__init__.py:11-14](), [src/kimi_cli/tools/web/search.py:48-49]()

### Tool Visibility Controls
Tools can be temporarily hidden from the LLM schema without removing them from the execution registry:
* `hide(tool_name)`: Adds the tool to `_hidden_tools`, excluding it from schema payloads sent to the LLM [tests/core/test_toolset.py:59-65]().
* `unhide(tool_name)`: Restores the tool to LLM visibility [tests/core/test_toolset.py:98-104]().
* Hidden tools remain fully callable via explicit `handle()` dispatches [tests/core/test_toolset.py:122-141]().

Sources: [src/kimi_cli/soul/toolset.py:230](), [tests/core/test_toolset.py:59-141]()

---

# Page: File System Tools

# File System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kaos/tests/test_local_kaos.py](packages/kaos/tests/test_local_kaos.py)
- [src/kimi_cli/tools/dmail/__init__.py](src/kimi_cli/tools/dmail/__init__.py)
- [src/kimi_cli/tools/file/glob.md](src/kimi_cli/tools/file/glob.md)
- [src/kimi_cli/tools/file/glob.py](src/kimi_cli/tools/file/glob.py)
- [src/kimi_cli/tools/file/grep_local.py](src/kimi_cli/tools/file/grep_local.py)
- [src/kimi_cli/tools/file/read.md](src/kimi_cli/tools/file/read.md)
- [src/kimi_cli/tools/file/read.py](src/kimi_cli/tools/file/read.py)
- [src/kimi_cli/tools/file/read_media.py](src/kimi_cli/tools/file/read_media.py)
- [src/kimi_cli/tools/file/replace.py](src/kimi_cli/tools/file/replace.py)
- [src/kimi_cli/tools/file/write.py](src/kimi_cli/tools/file/write.py)
- [src/kimi_cli/utils/media_tags.py](src/kimi_cli/utils/media_tags.py)
- [src/kimi_cli/utils/sensitive.py](src/kimi_cli/utils/sensitive.py)
- [tests/test_attachment_cache.py](tests/test_attachment_cache.py)
- [tests/tools/test_glob.py](tests/tools/test_glob.py)
- [tests/tools/test_grep.py](tests/tools/test_grep.py)
- [tests/tools/test_read_file.py](tests/tools/test_read_file.py)
- [tests/tools/test_read_media_file.py](tests/tools/test_read_media_file.py)
- [tests/tools/test_tool_descriptions.py](tests/tools/test_tool_descriptions.py)
- [tests/tools/test_tool_schemas.py](tests/tools/test_tool_schemas.py)
- [tests/utils/test_message_utils.py](tests/utils/test_message_utils.py)

</details>



## Purpose and Scope

File system tools enable the AI agent to interact with the local file system. These tools provide the necessary primitives for reading, writing, searching, and discovering files within a defined workspace. Each tool is designed with specific safety constraints, validation logic, and approval gating to ensure secure and predictable behavior.

The core toolset includes:
- `ReadFile`: Reads text content with line-numbering and truncation safety.
- `ReadMediaFile`: Reads media files (images, videos) and provides them as data URLs or uploaded references.
- `WriteFile`: Creates or overwrites files with mandatory user approval (unless in Plan Mode).
- `StrReplaceFile`: Performs precise string replacements with diff visualization.
- `Glob`: Discovers files and directories using pattern matching.
- `Grep`: High-performance content searching using `ripgrep`.

Sources: [src/kimi_cli/tools/file/read.py:1-15]()

---

## Tool Architecture and Data Flow

All file system tools inherit from `CallableTool2` [src/kimi_cli/tools/file/read.py:63-63]() and are initialized with a `Runtime` instance [src/kimi_cli/tools/file/read.py:67-67](), which provides the execution context, including the working directory (`KIMI_WORK_DIR`) and additional allowed directories.

### Entity Relationship and Data Flow

The following diagram bridges natural language intents to the underlying code entities that process file operations.

Title: "File Tool Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Intent[""User/Agent Intent: Read/Write/Search File""]
    end

    subgraph "CodeEntitySpace"
        Runtime[""Runtime(kimi_cli.soul.agent)""]
        
        subgraph "ToolImplementations"
            RF[""ReadFile(read.py)""]
            RMF[""ReadMediaFile(read_media.py)""]
            WF[""WriteFile(write.py)""]
            SRF[""StrReplaceFile(replace.py)""]
            GL[""Glob(glob.py)""]
            GR[""Grep(grep_local.py)""]
        end

        subgraph "ValidationAndUtilities"
            KP[""KaosPath(kaos.path)""]
            IVW["is_within_workspace(utils.path)"]
            AP["Approval(soul.approval)"]
            SENS["is_sensitive_file(utils.sensitive)"]
            DFT["detect_file_type(file.utils)"]
        end
    end

    Intent --> RF & RMF & WF & SRF & GL & GR
    RF & RMF & WF & SRF & GL --> KP
    RF & RMF & WF & SRF & GL --> IVW
    RF & RMF --> DFT
    RF --> SENS
    WF & SRF --> AP
    
    Runtime -->|Injects_KIMI_WORK_DIR| RF & RMF & WF & SRF & GL & GR
```
Sources: [src/kimi_cli/tools/file/read.py:63-79](), [src/kimi_cli/tools/file/write.py:40-51](), [src/kimi_cli/tools/file/replace.py:43-54](), [src/kimi_cli/tools/file/glob.py:60-65](), [src/kimi_cli/tools/file/grep_local.py:19-24](), [src/kimi_cli/tools/file/read_media.py:50-72]()

---

## ReadFile Tool

`ReadFile` is the primary tool for inspecting file contents. It is restricted to text-based files and implements strict safety limits to prevent context window overflow.

### Implementation Details
- **Validation**: Sniffs file headers using `detect_file_type` to prevent reading binary media (images/videos) which must be handled by `ReadMediaFile` [src/kimi_cli/tools/file/read.py:135-144]().
- **Sensitive Files**: Blocks reading files matching credential patterns (e.g., `.env`, `id_rsa`) via `is_sensitive_file` [src/kimi_cli/tools/file/read.py:114-122]().
- **Limits**: Enforces `MAX_LINES` (1000), `MAX_LINE_LENGTH` (2000 chars), and `MAX_BYTES` (100KB) [src/kimi_cli/tools/file/read.py:16-18]().
- **Formatting**: Returns content with line numbers (similar to `cat -n`) for precise reference in subsequent edits [src/kimi_cli/tools/file/read.md:11-11]().
- **Directional Reading**: Supports `line_offset` with negative values to read from the end of the file (tail). Absolute value of negative offset cannot exceed `MAX_LINES` [src/kimi_cli/tools/file/read.py:28-37](), [src/kimi_cli/tools/file/read.py:54-59]().

### Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `path` | `str` | Required | File path. Absolute paths required if outside workspace [src/kimi_cli/tools/file/read.py:22-27](). |
| `line_offset`| `int` | `1` | Start line. Negative values read from end [src/kimi_cli/tools/file/read.py:28-37](). |
| `n_lines` | `int` | `MAX_LINES` | Number of lines to read [src/kimi_cli/tools/file/read.py:38-46](). |

Sources: [src/kimi_cli/tools/file/read.py:16-60](), [src/kimi_cli/tools/file/read.py:101-171](), [src/kimi_cli/tools/file/read.md:1-16]()

---

## ReadMediaFile Tool

`ReadMediaFile` reads image and video files, converting them into a format suitable for LLM consumption (data URLs or uploaded references).

### Implementation Details
- **Capability Check**: Raises `SkipThisTool` if the current LLM configuration lacks `image_in` or `video_in` capabilities [src/kimi_cli/tools/file/read_media.py:55-57]().
- **File Type Detection**: Uses `detect_file_type` to ensure it processes media files and rejects text files [src/kimi_cli/tools/file/read_media.py:176-179]().
- **Size Limits**: Enforces a maximum media file size of `MAX_MEDIA_MEGABYTES` (100MB) [src/kimi_cli/tools/file/read_media.py:20-20](), [src/kimi_cli/tools/file/read_media.py:103-110]().
- **Data Encoding**:
    - Images are converted to base64-encoded data URLs [src/kimi_cli/tools/file/read_media.py:114-116]().
    - Videos use `llm.chat_provider.files.upload_video` when provider is `Kimi`, or fall back to data URLs for other providers [src/kimi_cli/tools/file/read_media.py:121-130]().

### Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `path` | `str` | Required | Absolute or workspace-relative path to the media file [src/kimi_cli/tools/file/read_media.py:41-48](). |

Sources: [src/kimi_cli/tools/file/read_media.py:20-72](), [src/kimi_cli/tools/file/read_media.py:92-181]()

---

## WriteFile Tool

`WriteFile` creates or overwrites files with mandatory user approval, unless writing to a designated plan file.

### Logic Flow
1. **Workspace Check**: Validates if the path is within `KIMI_WORK_DIR` or `additional_dirs` [src/kimi_cli/tools/file/write.py:60-76]().
2. **Plan Mode Check**: Uses `inspect_plan_edit_target` to verify if the target is a `.plan` file (auto-approved) [src/kimi_cli/tools/file/write.py:95-104]().
3. **Diff Generation**: Generates diff blocks via `build_diff_blocks` if the file already exists [src/kimi_cli/tools/file/write.py:123-135]().
4. **Approval Gate**: Calls `self._approval.request()` [src/kimi_cli/tools/file/write.py:146-153]().
5. **Execution**: Performs `overwrite` or `append` operations [src/kimi_cli/tools/file/write.py:156-160]().

### Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `path` | `str` | Required | Path to the target file [src/kimi_cli/tools/file/write.py:23-28](). |
| `content` | `str` | Required | Content to write [src/kimi_cli/tools/file/write.py:29-29](). |
| `mode` | `str` | `"overwrite"` | Write mode: `"overwrite"` or `"append"` [src/kimi_cli/tools/file/write.py:30-37](). |

Sources: [src/kimi_cli/tools/file/write.py:22-177]()

---

## StrReplaceFile Tool

`StrReplaceFile` performs precise substring replacements within files without rewriting entire contents.

### Key Constraints
- **Uniqueness**: Replaces the first match by default, or all matches if `replace_all=True` [src/kimi_cli/tools/file/replace.py:83-86]().
- **Verification**: Returns a `ToolError` if the target `old` string is not found [src/kimi_cli/tools/file/replace.py:142-146]().
- **Batching**: Accepts single `Edit` objects or lists of `Edit` items [src/kimi_cli/tools/file/replace.py:35-40]().
- **Approval**: Requires approval unless editing a plan file [src/kimi_cli/tools/file/replace.py:159-167]().

Sources: [src/kimi_cli/tools/file/replace.py:22-183]()

---

## Glob Tool

`Glob` handles file discovery via pattern matching.

### Safety Constraints
- **Recursion Guard**: Patterns starting with `**` are blocked to prevent context exhaustion from massive directory traversals [src/kimi_cli/tools/file/glob.py:68-81]().
- **Workspace Isolation**: Restricts searches to workspace directories and discovered skill folders [src/kimi_cli/tools/file/glob.py:83-102]().
- **Match Limit**: Caps results at `MAX_MATCHES` (1000) [src/kimi_cli/tools/file/glob.py:20-20](), [src/kimi_cli/tools/file/glob.py:159-164]().

### Parameters
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `pattern` | `str` | Required | Glob search pattern [src/kimi_cli/tools/file/glob.py:41-42](). |
| `directory` | `str \| None` | `None` | Base directory for search [src/kimi_cli/tools/file/glob.py:43-48](). |
| `include_dirs` | `bool` | `True` | Include directories in results [src/kimi_cli/tools/file/glob.py:49-52](). |

Sources: [src/kimi_cli/tools/file/glob.py:20-178]()

---

## Grep Tool

`Grep` provides high-speed text searching backed by `ripgrep`.

### Binary Management
- **Discovery**: Searches for an existing `rg` binary in `KIMI_SHARE_DIR/bin`, package dependencies, or system `PATH` [src/kimi_cli/tools/file/grep_local.py:152-166]().
- **Download**: Automatically downloads platform-specific binaries if missing [src/kimi_cli/tools/file/grep_local.py:194-204]().

### Search Modes (`output_mode`)
- `content`: Returns matching lines with optional context (`-A`, `-B`, `-C`) [src/kimi_cli/tools/file/grep_local.py:48-50]().
- `files_with_matches`: Returns matching file paths [src/kimi_cli/tools/file/grep_local.py:51-51]().
- `count_matches`: Returns match counts [src/kimi_cli/tools/file/grep_local.py:52-52]().

Sources: [src/kimi_cli/tools/file/grep_local.py:31-137](), [src/kimi_cli/tools/file/grep_local.py:152-204]()

---

## Safety and Validation Architecture

The system uses centralized path and security validation checks to ensure agents remain confined to permitted directories and do not leak credentials.

Title: "File System Safety Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest[""Agent Invokes Tool With Path""]
    end

    subgraph "CodeEntitySpace"
        subgraph "ValidationLogic"
            ISW["is_within_workspace"]
            ISD["is_within_directory"]
            CAN["KaosPath.canonical()"]
        end

        subgraph "SecurityLayers"
            SENS["is_sensitive_file(utils.sensitive)"]
            DFT["detect_file_type(file.utils)"]
        end

        ToolCall["ToolExecutionHandler"]
    end

    UserRequest --> ToolCall
    ToolCall -->|1.Canonicalize| CAN
    CAN -->|2.CheckPath| ISW
    ISW -->|3.CheckDirectory| ISD
    ISD -->|4.CheckSecrets| SENS
    SENS -->|5.CheckType| DFT
    
    DFT -->|Passed| Exec["Execute File Operation"]
    DFT -->|Failed| Err["Return ToolError"]
    ISW -->|Failed| Err
    SENS -->|Failed| Err
```
Sources: [src/kimi_cli/utils/path.py:13-17](), [src/kimi_cli/tools/file/read.py:81-144]()

### Security Rules Summary
1. **Absolute Paths**: Mandatory when accessing paths outside the workspace [src/kimi_cli/tools/file/read.py:85-97]().
2. **Canonicalization**: Resolves symlinks and relative segments to prevent directory traversal [src/kimi_cli/tools/file/read.py:83-83]().
3. **Sensitive File Blocking**: Rejects access to files matching patterns indicative of secrets or private keys [src/kimi_cli/utils/sensitive.py:1-15]().
4. **Binary/Text Separation**: Enforces type checks so text tools reject media and media tools reject text [src/kimi_cli/tools/file/read.py:136-144](), [src/kimi_cli/tools/file/read_media.py:176-179]().

Sources: [src/kimi_cli/utils/path.py:13-17](), [src/kimi_cli/tools/file/read.py:81-144](), [src/kimi_cli/tools/file/read_media.py:176-179]()

---

# Page: Shell and System Tools

# Shell and System Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/acp/tools.py](src/kimi_cli/acp/tools.py)
- [src/kimi_cli/background/ids.py](src/kimi_cli/background/ids.py)
- [src/kimi_cli/background/store.py](src/kimi_cli/background/store.py)
- [src/kimi_cli/tools/shell/__init__.py](src/kimi_cli/tools/shell/__init__.py)
- [src/kimi_cli/tools/utils.py](src/kimi_cli/tools/utils.py)
- [src/kimi_cli/ui/shell/visualize/_blocks.py](src/kimi_cli/ui/shell/visualize/_blocks.py)
- [tests/background/test_ids.py](tests/background/test_ids.py)
- [tests/background/test_manager.py](tests/background/test_manager.py)
- [tests/utils/test_result_builder.py](tests/utils/test_result_builder.py)

</details>



This document covers the `Shell` tool for executing system commands, the background task subsystem, output management, and environment execution via the `KAOS` platform abstraction layer.

## Overview

The `Shell` tool provides agents with native command execution capabilities, interacting with the host operating system while enforcing approval gating, timeout limits, output truncation, and asynchronous background task spawning.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `Shell` | [src/kimi_cli/tools/shell/__init__.py:60-61]() | Main tool class executing shell commands in foreground or background. |
| `Params` | [src/kimi_cli/tools/shell/__init__.py:26-47]() | Pydantic validation model for command parameters, timeouts, and background flags. |
| `BackgroundTaskStore` | [src/kimi_cli/background/store.py:30-37]() | Manages state, control signals, and persistent logs for background tasks. |
| `ToolResultBuilder` | [src/kimi_cli/tools/utils.py:54-74]() | Handles output buffering, line length constraints, and truncation. |
| `Terminal` | [src/kimi_cli/acp/tools.py:48-61]() | Specialized tool replacing `Shell` under IDE ACP client connections. |

Sources: [src/kimi_cli/tools/shell/__init__.py:26-61](), [src/kimi_cli/tools/utils.py:54-74](), [src/kimi_cli/acp/tools.py:48-61](), [src/kimi_cli/background/store.py:30-37]()

## Shell Tool Architecture and Configuration

The `Shell` tool inherits from `CallableTool2` [src/kimi_cli/tools/shell/__init__.py:60-61]() and receives injected dependencies (`approval`, `environment`, and `runtime`) in its initializer [src/kimi_cli/tools/shell/__init__.py:64-75]().

### Parameters and Validation

Command parameters are validated via the `Params` Pydantic model [src/kimi_cli/tools/shell/__init__.py:26-57]():
*   `command`: The shell command string to execute [src/kimi_cli/tools/shell/__init__.py:27]().
*   `timeout`: Execution timeout in seconds, bounded between 1s and `MAX_BACKGROUND_TIMEOUT` (86,400s) [src/kimi_cli/tools/shell/__init__.py:28-36](). Foreground commands are capped at `MAX_FOREGROUND_TIMEOUT` (300s) [src/kimi_cli/tools/shell/__init__.py:22,52-56]().
*   `run_in_background`: Boolean flag to execute asynchronously [src/kimi_cli/tools/shell/__init__.py:37-40]().
*   `description`: Task description; mandatory when `run_in_background=True` [src/kimi_cli/tools/shell/__init__.py:41-51]().

Sources: [src/kimi_cli/tools/shell/__init__.py:22-75]()

### Natural Language to Code Entity Mapping (Part 1)

This diagram bridges natural language prompt instructions from the LLM to code entities and system handlers.

Title: "Shell Operation Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        REQ[""Run ls -la""]
        BKG_REQ[""Run script in background""]
        IDE_REQ[""Run command in IDE terminal""]
    end

    subgraph "CodeEntitySpace"
        SHELL_CLASS[""Shell.__call__()""]
        TERM_CLASS[""Terminal.__call__()""]
        PARAMS[""Params""]
        BKG_FUNC[""Shell._run_in_background()""]
    end

    subgraph "SystemEntities"
        APP_SYS[""Approval.request()""]
        TASK_SYS[""Runtime.background_tasks""]
        ACP_CONN[""acp.Client.create_terminal()""]
        RESULT_BLD[""ToolResultBuilder""]
    end

    REQ --> SHELL_CLASS
    BKG_REQ --> SHELL_CLASS
    IDE_REQ --> TERM_CLASS
    SHELL_CLASS --> PARAMS
    TERM_CLASS --> PARAMS
    SHELL_CLASS -- "if run_in_background" --> BKG_FUNC
    BKG_FUNC --> APP_SYS
    BKG_FUNC --> TASK_SYS
    TERM_CLASS --> ACP_CONN
    SHELL_CLASS --> RESULT_BLD
```

Sources: [src/kimi_cli/tools/shell/__init__.py:81-187](), [src/kimi_cli/acp/tools.py:63-113](), [src/kimi_cli/tools/utils.py:54-57]()

## Execution Flow and Approval Gating

When invoked, the `Shell` tool executes according to a strict lifecycle pipeline:

1.  **Validation**: `Params` validates argument constraints and foreground timeout bounds [src/kimi_cli/tools/shell/__init__.py:48-57]().
2.  **Preprocessing**: Commands undergo platform-specific safety rewrites via `_preprocess_command()` [src/kimi_cli/tools/shell/__init__.py:76-78]().
3.  **Approval Request**: The agent requests user confirmation via `self._approval.request()` presenting a `ShellDisplayBlock` [src/kimi_cli/tools/shell/__init__.py:92-102](). Rejection returns a rejection error [src/kimi_cli/tools/shell/__init__.py:103-104]().
4.  **Execution Mode**:
    *   **Foreground**: Stdout/stderr are intercepted via callbacks into `ToolResultBuilder` [src/kimi_cli/tools/shell/__init__.py:106-113]().
    *   **Background**: Handled by `_run_in_background()`, registering a task via `self._runtime.background_tasks.create_bash_task()` [src/kimi_cli/tools/shell/__init__.py:168-177]().
    *   **ACP IDE Terminal**: `Terminal` replaces `Shell` [src/kimi_cli/acp/tools.py:30-40](), invoking `acp_conn.create_terminal()` and streaming progress via `ToolCallProgress` [src/kimi_cli/acp/tools.py:91-113]().

Title: "Shell Execution Pipeline"
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        PARAMS[""Params""]
        PREPROC[""Shell._preprocess_command()""]
        APPROVAL[""Approval.request()""]
        RUN_FG[""Shell._run_shell_command()""]
        RUN_BG[""Shell._run_in_background()""]
    end

    PARAMS --> PREPROC
    PREPROC --> APPROVAL
    APPROVAL -- "Approved" --> CHECK{{"run_in_background?"}}
    APPROVAL -- "Rejected" --> REJ[""Return Rejection Error""]
    CHECK -- "False" --> RUN_FG
    CHECK -- "True" --> RUN_BG
    RUN_FG --> RES[""ToolResultBuilder.ok() / .error()""]
    RUN_BG --> TASK_REG[""Runtime.background_tasks.create_bash_task()""]
```

Sources: [src/kimi_cli/tools/shell/__init__.py:48-187](), [src/kimi_cli/acp/tools.py:30-113]()

## Output Management and Truncation

Command output is buffered and regulated by `ToolResultBuilder` [src/kimi_cli/tools/utils.py:54-74]() to prevent LLM context overflows.
*   **Character and Line Limits**: Enforces `max_chars` (default 50,000) and `max_line_length` (default 2,000) [src/kimi_cli/tools/utils.py:50-51,60-62]().
*   **Truncation**: Lines exceeding character or length budgets are truncated in-place with `[...truncated]` markers [src/kimi_cli/tools/utils.py:66-72,112-121]().
*   **Error Briefs**: The `tail()` method extracts actionable non-empty lines from stderr/stdout to construct result briefs [src/kimi_cli/tools/utils.py:130-148]().

Sources: [src/kimi_cli/tools/utils.py:50-148]()

## Background Task Subsystem

Long-running commands operate as background tasks managed via `BackgroundTaskStore` [src/kimi_cli/background/store.py:30-37]().

### Task Persistence Structure
Each task is isolated in a dedicated directory containing:
*   `spec.json`: Stores `TaskSpec` with command, working directory, and timeout [src/kimi_cli/background/store.py:31,76]().
*   `runtime.json`: Stores `TaskRuntime` tracking execution status, PID, and exit code [src/kimi_cli/background/store.py:32,77]().
*   `control.json`: Stores `TaskControl` for control signals [src/kimi_cli/background/store.py:33,78]().
*   `output.log`: Persistent log stream for stdout and stderr [src/kimi_cli/background/store.py:35,83]().

Task IDs are generated with kind-specific prefixes (`bash-8char_suffix`, `agent-8char_suffix`) and validated by strict regex [src/kimi_cli/background/ids.py:10-19]().

### Natural Language to Code Entity Mapping (Part 2)

This diagram maps background task requests to their underlying store and runner classes.

Title: "Background Task Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BG_DESC[""Start async log monitor""]
        TASK_QUERY[""Check background task status""]
    end

    subgraph "CodeEntitySpace"
        BKG_METHOD[""Shell._run_in_background()""]
        CREATE_TASK[""BackgroundTaskStore.create_task()""]
        MERGED_VIEW[""BackgroundTaskStore.merged_view()""]
    end

    subgraph "SystemEntities"
        SPEC_FILE[""spec.json""]
        RUN_FILE[""runtime.json""]
        LOG_FILE[""output.log""]
    end

    BG_DESC --> BKG_METHOD
    BKG_METHOD --> CREATE_TASK
    TASK_QUERY --> MERGED_VIEW
    CREATE_TASK --> SPEC_FILE
    CREATE_TASK --> RUN_FILE
    CREATE_TASK --> LOG_FILE
    MERGED_VIEW --> SPEC_FILE
    MERGED_VIEW --> RUN_FILE
```

Sources: [src/kimi_cli/tools/shell/__init__.py:144-187](), [src/kimi_cli/background/store.py:30-151](), [src/kimi_cli/background/ids.py:10-19]()

## Security and Safety Constraints

The system enforces strict boundaries for shell execution:
1.  **Mandatory Approval**: Every foreground and background command requires user confirmation via `Approval.request()` [src/kimi_cli/tools/shell/__init__.py:92-102,154-164]().
2.  **Timeout Limits**: Foreground execution is strictly capped at 300 seconds, while background tasks support up to 24 hours [src/kimi_cli/tools/shell/__init__.py:22-35]().
3.  **Context Protection**: Output buffering limits prevent large command outputs from overwhelming the prompt context [src/kimi_cli/tools/utils.py:50-51]().

Sources: [src/kimi_cli/tools/shell/__init__.py:22-35](), [src/kimi_cli/tools/shell/__init__.py:92-102](), [src/kimi_cli/tools/shell/__init__.py:154-164](), [src/kimi_cli/tools/utils.py:50-51]()

---

# Page: Web Tools

# Web Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/tools/__init__.py](src/kimi_cli/tools/__init__.py)
- [src/kimi_cli/tools/web/fetch.py](src/kimi_cli/tools/web/fetch.py)
- [src/kimi_cli/tools/web/search.py](src/kimi_cli/tools/web/search.py)

</details>



This page documents the `SearchWeb` and `FetchURL` tools, which give the agent the ability to search the web and retrieve content from URLs. Both tools live under `src/kimi_cli/tools/web/` and are integrated with Moonshot's search and fetch services. For details on how tools are loaded into the agent toolset, see [6.1 Tool Architecture and Execution](). For configuration of the underlying services, see [9.5 Services Configuration]().

---

## Overview

The web tools are two `CallableTool2` implementations that handle external network requests and content extraction. They are designed to be used by the agent to ground its responses in real-time information or specific online documentation.

| Class | Tool Name | Source File | Purpose |
|---|---|---|---|
| `SearchWeb` | `SearchWeb` | [src/kimi_cli/tools/web/search.py:41-148]() | Queries a web search API and returns ranked results |
| `FetchURL` | `FetchURL` | [src/kimi_cli/tools/web/fetch.py:22-174]() | Fetches a URL and extracts its main text content |

Both tools utilize `aiohttp` for asynchronous HTTP requests and follow the standard tool execution pipeline including parameter validation via Pydantic.

Sources: [src/kimi_cli/tools/web/search.py:41-44](), [src/kimi_cli/tools/web/fetch.py:22-25]()

---

## Configuration and Service Integration

Both tools rely on optional service configurations defined in the `Config` object. These configurations are typically stored in `config.toml`.

**`MoonshotSearchConfig`** and **`MoonshotFetchConfig`** provide the following fields:

| Field | Type | Purpose |
|---|---|---|
| `base_url` | `str` | Endpoint for the managed service |
| `api_key` | `SecretStr` | Bearer token credential |
| `custom_headers` | `dict[str, str] | None` | Extra HTTP headers for every request |
| `oauth` | `OAuthRef | None` | OAuth credential reference (overrides `api_key`) |

### Tool Loading Logic
The tools handle missing configurations differently during initialization:
1. **`SearchWeb`**: Raises `SkipThisTool` during `__init__` if `config.services.moonshot_search` is `None` ([src/kimi_cli/tools/web/search.py:48-49]()). This prevents the tool from appearing in the agent's available toolset if the service is not configured.
2. **`FetchURL`**: Always loads. If `moonshot_fetch` is missing, it skips the service-backed fetch and proceeds directly to a local HTTP GET fetch using the `fetch_with_http_get` method ([src/kimi_cli/tools/web/fetch.py:34-40]()).

Sources: [src/kimi_cli/tools/web/search.py:46-54](), [src/kimi_cli/tools/web/fetch.py:27-31](), [src/kimi_cli/tools/web/fetch.py:34-40](), [src/kimi_cli/tools/__init__.py:11-14]()

---

## SearchWeb

### Parameter Model
**`Params`** ([src/kimi_cli/tools/web/search.py:18-38]()):
- `query` (str): The query text to search for.
- `limit` (int): Number of results to return (1-20, default 5).
- `include_content` (bool): Whether to include the content of the web pages in the results. If `True`, it enables page crawling (consumes more tokens).

### Execution Flow
`SearchWeb.__call__` performs a `POST` request to the search service. It includes a specific header `X-Msh-Tool-Call-Id` derived from `get_current_tool_call_or_none()` to track the request context for auditing and billing ([src/kimi_cli/tools/web/search.py:67-83]()).

**Request body (JSON):**
```json
{
    "text_query": params.query,
    "limit": params.limit,
    "enable_page_crawling": params.include_content,
    "timeout_seconds": 30
}
```

### Output Format
Results are parsed into a `SearchResult` model ([src/kimi_cli/tools/web/search.py:151-160]()) and formatted into a string via `ToolResultBuilder` ([src/kimi_cli/tools/web/search.py:138-146]()):
```text
Title: {title}
Date: {date}
URL: {url}
Summary: {snippet}

{content} (if available)
```

Sources: [src/kimi_cli/tools/web/search.py:57-148](), [src/kimi_cli/tools/web/search.py:151-163]()

---

## FetchURL

### Execution Strategy
`FetchURL` implements a fallback mechanism. It first attempts to use the managed `MoonshotFetch` service (if configured) via `_fetch_with_service`. If that fails or is unconfigured, it falls back to a local HTTP GET via `fetch_with_http_get` ([src/kimi_cli/tools/web/fetch.py:33-40]()).

Title: FetchURL Strategy Flow
```mermaid
flowchart TD
    subgraph "FetchURL_call"
        START["params: Params"] --> CHECK_SVC{"self._service_config?"}
        CHECK_SVC -- "Yes" --> SVC_CALL["_fetch_with_service(params)"]
        SVC_CALL --> SVC_RES{"Success?"}
        SVC_RES -- "Yes" --> RETURN_OK["return ToolOk"]
        SVC_RES -- "No" --> LOG_WARN["logger.warning()"]
        LOG_WARN --> LOCAL_CALL["fetch_with_http_get(params)"]
        CHECK_SVC -- "No" --> LOCAL_CALL
        LOCAL_CALL --> LOCAL_RES["Return Result"]
    end
```

Sources: [src/kimi_cli/tools/web/fetch.py:33-40]()

### Local Fetch Implementation (`fetch_with_http_get`)
This static method performs a direct GET request using `aiohttp.ClientSession` ([src/kimi_cli/tools/web/fetch.py:43-58]()). It handles two scenarios:
1. **Raw Content**: If `Content-Type` is `text/plain` or `text/markdown`, it returns the text directly ([src/kimi_cli/tools/web/fetch.py:76-79]()).
2. **HTML Content**: For other types (like HTML), it uses `trafilatura.extract` to strip boilerplate (comments, tables, etc.) and extract the main article content as plain text ([src/kimi_cli/tools/web/fetch.py:102-122]()).

### Service-Backed Fetch (`_fetch_with_service`)
This method sends a `POST` request to the service endpoint with `Accept: text/markdown` and the `X-Msh-Tool-Call-Id` header ([src/kimi_cli/tools/web/fetch.py:124-172]()). It resolves the API key through the `Runtime`'s OAuth manager ([src/kimi_cli/tools/web/fetch.py:131-134]()).

Sources: [src/kimi_cli/tools/web/fetch.py:43-122](), [src/kimi_cli/tools/web/fetch.py:124-174]()

---

## Technical Architecture

The following diagrams illustrate the relationship between the Web Tools, the `Runtime`'s OAuth system, and the external network layer.

Title: Tool Argument Extraction Flow
```mermaid
flowchart LR
    subgraph "src_kimi_cli_tools_init_py"
        EK["extract_key_argument()"]
    end

    subgraph "Web_Tools"
        SW_NAME["'SearchWeb'"]
        FU_NAME["'FetchURL'"]
    end

    EK -- "match tool_name" --> SW_NAME
    EK -- "match tool_name" --> FU_NAME
    
    SW_NAME -- "returns" --> Q["curr_args['query']"]
    FU_NAME -- "returns" --> U["curr_args['url']"]
```
Sources: [src/kimi_cli/tools/__init__.py:82-89]()

Title: Code Entity Interaction Diagram
```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        USER["User Query"]
    end

    subgraph "Code_Entity_Space_Web"
        SW["class SearchWeb"]
        FU["class FetchURL"]
        TRB["class ToolResultBuilder"]
    end

    subgraph "Code_Entity_Space_Soul"
        RT["class Runtime"]
        OAM["OAuthManager (via Runtime.oauth)"]
    end

    subgraph "Network_Space"
        MS_SEARCH["Moonshot Search Service"]
        MS_FETCH["Moonshot Fetch Service"]
        EXT_WEB["External Web Servers"]
    end

    USER --> SW
    USER --> FU
    
    SW -- "resolve_api_key()" --> OAM
    FU -- "resolve_api_key()" --> OAM

    SW -- "aiohttp.POST" --> MS_SEARCH
    FU -- "aiohttp.POST" --> MS_FETCH
    FU -- "aiohttp.GET (fallback)" --> EXT_WEB

    SW --> TRB
    FU --> TRB
    TRB -- "returns" --> SW
    TRB -- "returns" --> FU
```

Sources: [src/kimi_cli/tools/web/search.py:58](), [src/kimi_cli/tools/web/fetch.py:130](), [src/kimi_cli/soul/agent.py:10](), [src/kimi_cli/tools/utils.py:13]()

---

## OAuth and Credential Resolution

Credentials for web tools are resolved dynamically during the tool call. The `Runtime` provides an `oauth` manager that resolves either a static API key or an `OAuthRef` (linked to keyring or file storage) ([src/kimi_cli/tools/web/search.py:60](), [src/kimi_cli/tools/web/fetch.py:131-134]()).

Common headers provided by the OAuth system (e.g., organization IDs or user identifiers) are automatically injected into the request headers to maintain session consistency and authentication across Moonshot services ([src/kimi_cli/tools/web/search.py:81](), [src/kimi_cli/tools/web/fetch.py:144]()).

Sources: [src/kimi_cli/tools/web/search.py:60](), [src/kimi_cli/tools/web/search.py:81](), [src/kimi_cli/tools/web/fetch.py:131-134](), [src/kimi_cli/tools/web/fetch.py:144]()

---

# Page: Planning and Meta-Cognitive Tools

# Planning and Meta-Cognitive Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/tools/plan/__init__.py](src/kimi_cli/tools/plan/__init__.py)
- [src/kimi_cli/tools/plan/enter.py](src/kimi_cli/tools/plan/enter.py)
- [src/kimi_cli/tools/todo/__init__.py](src/kimi_cli/tools/todo/__init__.py)
- [src/kimi_cli/tools/todo/set_todo_list.md](src/kimi_cli/tools/todo/set_todo_list.md)
- [tests/tools/test_todo.py](tests/tools/test_todo.py)

</details>



## Purpose and Scope

Planning and meta-cognitive tools enable agents to explicitly manage their own reasoning processes, organize work into structured plans, and interact with the user to resolve ambiguity. Unlike functional tools that interact with the file system or shell, these tools operate on agent state, dynamic prompt injections, and communication protocols between the agent and the user.

Kimi CLI provides the following planning and meta-cognitive tools:

| Tool | Category | Purpose | Default Agent | Approval Required |
|------|----------|---------|---------------|-------------------|
| `SetTodoList` | Planning | Manage task lists and track progress visually `[src/kimi_cli/tools/todo/__init__.py:30-34]()` | Enabled | No |
| `EnterPlanMode` | Planning | Enter a restricted, read-only planning phase `[src/kimi_cli/tools/plan/enter.py:30-33]()` | Enabled | Yes (User Choice) |
| `ExitPlanMode` | Planning | Submit a plan for approval and resume execution `[src/kimi_cli/tools/plan/__init__.py:81-84]()` | Enabled | Yes (User Approval) |
| `Think` | Meta-Cognition | Explicitly reason and reflect on current state or problems | Enabled | No |
| `AskUserQuestion`| Interaction | Ask structured questions with multiple-choice options | Enabled | No |

Sources: `[src/kimi_cli/tools/todo/__init__.py:30-34]`, `[src/kimi_cli/tools/plan/enter.py:30-33]`, `[src/kimi_cli/tools/plan/__init__.py:81-84]()`

---

## Tool Architecture and Data Flow

The following diagram illustrates the relationship between planning tools, the `KimiSoul` state, dynamic injection providers, and the `Wire` protocol used for user interaction, bridging natural language concepts to exact code entities.

Title: "Planning Tool and State Architecture"
```mermaid
graph TD
    subgraph "Code Entity Space: Tools"
        SetTodoList["SetTodoList src/kimi_cli/tools/todo/__init__.py"]
        EnterPlanMode["EnterPlanMode src/kimi_cli/tools/plan/enter.py"]
        ExitPlanMode["ExitPlanMode src/kimi_cli/tools/plan/__init__.py"]
    end
    
    subgraph "Code Entity Space: Core & Protocol"
        KimiSoul["KimiSoul src/kimi_cli/soul/agent.py"]
        Wire["Wire src/kimi_cli/soul/__init__.py"]
        QuestionRequest["QuestionRequest src/kimi_cli/wire/types.py"]
        SessionState["SessionState src/kimi_cli/session_state.py"]
        TodoItemState["TodoItemState src/kimi_cli/session_state.py"]
        PlanModeInjectionProvider["PlanModeInjectionProvider src/kimi_cli/soul/dynamic_injections/plan_mode.py"]
        Runtime["Runtime src/kimi_cli/soul/agent.py"]
    end

    EnterPlanMode -- "binds callback" --> KimiSoul
    ExitPlanMode -- "binds callback" --> KimiSoul
    ExitPlanMode -- "sends QuestionRequest" --> Wire
    SetTodoList -- "uses Runtime" --> Runtime
    Runtime -- "accesses session.state" --> SessionState
    SessionState -- "contains" --> TodoItemState
    
    Wire -- "returns answers" --> QuestionRequest
    QuestionRequest -- "resolves" --> ExitPlanMode
    
    KimiSoul -- "state provided to" --> PlanModeInjectionProvider
    PlanModeInjectionProvider -- "injects reminders" --> KimiSoul
```

Sources: `[src/kimi_cli/tools/plan/enter.py:96-131]`, `[src/kimi_cli/tools/plan/__init__.py:153-194]`, `[src/kimi_cli/tools/todo/__init__.py:100-103]`, `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:19-43]()`

---

## SetTodoList Tool

The `SetTodoList` tool enables agents to maintain a structured list of tasks `[src/kimi_cli/tools/todo/__init__.py:1-3]`. This is primarily a UI-driven tool that helps the user track the agent's progress through a complex multi-step objective.

### Implementation Details
The tool (defined in `[src/kimi_cli/tools/todo/__init__.py:30-34]()`) accepts a list of `Todo` objects `[src/kimi_cli/tools/todo/__init__.py:15-18]()`. Each object contains a `title` and a `status` which must be one of: `pending`, `in_progress`, or `done` `[src/kimi_cli/tools/todo/__init__.py:17]()`.

When executed via `__call__` `[src/kimi_cli/tools/todo/__init__.py:40-44]()`, it performs the following modes:
1. **Write Mode**: If `params.todos` is provided, it persists the new todo list `[src/kimi_cli/tools/todo/__init__.py:47-57]()`. It returns a `ToolReturnValue` with `output="Todo list updated"` and a `TodoDisplayBlock` for UI rendering `[src/kimi_cli/tools/todo/__init__.py:51-57]()`.
2. **Read Mode**: If `params.todos` is `None`, it retrieves and returns the current todo list as a formatted string in `ToolReturnValue.output` `[src/kimi_cli/tools/todo/__init__.py:61-80]()`.
3. **Persistence**: It saves the todo list to `SessionState.todos` for the root agent or to a local `state.json` for subagents `[src/kimi_cli/tools/todo/__init__.py:84-91]()`.

### Subagent Storage
Subagents maintain independent todo lists stored in their instance directory's `state.json` `[src/kimi_cli/tools/todo/__init__.py:119-125]()`. The tool uses `self._runtime.subagent_store` and `self._runtime.subagent_id` to locate the correct persistence path `[src/kimi_cli/tools/todo/__init__.py:142-147]()`. The `_read_subagent_state` and `_write_subagent_state` static methods handle JSON serialization and deserialization for subagent state files `[src/kimi_cli/tools/todo/__init__.py:149-168]()`.

Sources: `[src/kimi_cli/tools/todo/__init__.py:15-18]`, `[src/kimi_cli/tools/todo/__init__.py:30-34]`, `[src/kimi_cli/tools/todo/__init__.py:40-44]`, `[src/kimi_cli/tools/todo/__init__.py:47-57]`, `[src/kimi_cli/tools/todo/__init__.py:61-80]`, `[src/kimi_cli/tools/todo/__init__.py:84-91]`, `[src/kimi_cli/tools/todo/__init__.py:119-125]`, `[src/kimi_cli/tools/todo/__init__.py:142-147]`, `[src/kimi_cli/tools/todo/__init__.py:149-168]()`

---

## Plan Mode: Enter and Exit

Plan Mode is a specialized state where the agent is restricted from making destructive changes and is instead encouraged to use discovery tools to build a technical design.

### EnterPlanMode
The `EnterPlanMode` tool (defined in `[src/kimi_cli/tools/plan/enter.py:30-33]()`) allows the LLM to request entry into plan mode.
- **Guard**: It first checks if the agent is already in plan mode using `self._plan_mode_checker()` `[src/kimi_cli/tools/plan/enter.py:59-64]()`.
- **Auto-Approval**: If `self._is_auto_approve()` is true (e.g., in YOLO or AFK mode), the tool automatically activates plan mode via `self._toggle_callback()` and returns a success message `[src/kimi_cli/tools/plan/enter.py:73-93]()`.
- **User Confirmation**: Otherwise, it sends a `QuestionRequest` to the user via the `Wire` protocol, asking for confirmation to enter plan mode `[src/kimi_cli/tools/plan/enter.py:96-131]()`.
- **Workflow Guidance**: Upon successful entry, the tool's output provides a detailed workflow for the agent, emphasizing investigation, design, and modification of the plan file `[src/kimi_cli/tools/plan/enter.py:81-90]`, `[src/kimi_cli/tools/plan/enter.py:169-179]()`.

### ExitPlanMode
The `ExitPlanMode` tool (defined in `[src/kimi_cli/tools/plan/__init__.py:81-84]()`) is used by the LLM to submit a completed plan for user approval and exit plan mode.
- **Guard**: It verifies that the agent is currently in plan mode using `self._plan_mode_checker()` `[src/kimi_cli/tools/plan/__init__.py:108-113]()`.
- **Plan File Check**: It attempts to read the plan content from the file path provided by `self._plan_file_path_getter()` `[src/kimi_cli/tools/plan/__init__.py:122-125]()`. If no content is found, it returns an error `[src/kimi_cli/tools/plan/__init__.py:127-132]()`.
- **Auto-Approval**: If `self._should_auto_approve_exit()` is true (e.g., in AFK mode), the plan is automatically approved, plan mode is deactivated, and a success message is returned `[src/kimi_cli/tools/plan/__init__.py:135-150]()`.
- **User Approval**: Otherwise, it sends a `QuestionRequest` to the user via the `Wire` protocol, presenting the plan content and offering options for approval, rejection, or revision `[src/kimi_cli/tools/plan/__init__.py:153-194]()`.
- **Plan Options**: The tool supports providing up to three `PlanOption` objects `[src/kimi_cli/tools/plan/__init__.py:58-68]`, allowing the agent to suggest alternative approaches to the user. These options have `label` and `description` fields, and their labels must be unique and not conflict with reserved keywords like "Approve" or "Reject" `[src/kimi_cli/tools/plan/__init__.py:30-78]()`.

Sources: `[src/kimi_cli/tools/plan/enter.py:30-33]`, `[src/kimi_cli/tools/plan/enter.py:59-64]`, `[src/kimi_cli/tools/plan/enter.py:73-93]`, `[src/kimi_cli/tools/plan/enter.py:96-131]`, `[src/kimi_cli/tools/plan/enter.py:81-90]`, `[src/kimi_cli/tools/plan/enter.py:169-179]`, `[src/kimi_cli/tools/plan/__init__.py:30-78]`, `[src/kimi_cli/tools/plan/__init__.py:58-84]`, `[src/kimi_cli/tools/plan/__init__.py:108-113]`, `[src/kimi_cli/tools/plan/__init__.py:122-125]`, `[src/kimi_cli/tools/plan/__init__.py:127-132]`, `[src/kimi_cli/tools/plan/__init__.py:135-150]`, `[src/kimi_cli/tools/plan/__init__.py:153-194]()`

---

## Dynamic Prompt Injections and Plan Mode Restrictions

To enforce the constraints of Plan Mode and AFK mode at the LLM level, the system uses `DynamicInjectionProvider` classes `[src/kimi_cli/soul/dynamic_injection.py:24-37]` that insert system reminders before each LLM step.

### Plan Mode Enforcement
The `PlanModeInjectionProvider` periodically injects read-only reminders `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:19-25]()`.
- **Intervals**: Reminders are injected every 5 assistant turns `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:14]()`.
- **Content**: The reminder explicitly forbids editing any file except the plan file and mandates that the turn must end with `AskUserQuestion` or `ExitPlanMode` `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:121-125]`, `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:143-155]()`.
- **Re-entry**: If an agent re-enters plan mode where a plan already exists, a specific `plan_mode_reentry` injection is used `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:53-59]()`.

### AFK Mode Guidance
The `AfkModeInjectionProvider` injects guidance when no user is present (`is_afk=True`) `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-42]()`.
- It warns the agent NOT to call `AskUserQuestion` as it will be auto-dismissed with no answer, wasting a turn `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:19-20]()`.
- It confirms that `EnterPlanMode` and `ExitPlanMode` will be auto-approved `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:21-23]()`.

Sources: `[src/kimi_cli/soul/dynamic_injection.py:24-37]`, `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:14-59]`, `[src/kimi_cli/soul/dynamic_injections/plan_mode.py:121-155]`, `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:19-42]()`

---

## Plan File Management (Heroes)

Plan files are managed using a slug system to ensure session-specific organization.

- **Slug Generation**: `get_or_create_slug` creates a unique string by combining random names from a pool `[tests/core/test_plan_mode.py:71-76]()`.
- **Persistence**: These slugs are cached per session ID. If collisions occur, the system appends a portion of the session ID `[tests/core/test_plan_mode.py:95-110]()`.
- **File Access**: Tools use `get_plan_file_path` to locate the Markdown file where the agent must write its technical design before calling `ExitPlanMode` `[tests/core/test_plan_mode.py:112-119]()`.

Sources: `[tests/core/test_plan_mode.py:71-119]()`

---

## YOLO and AFK Mode Behavior

When the system is in YOLO or AFK mode, meta-cognitive tools adjust their behavior to maintain autonomy:
- **EnterPlanMode**: In YOLO or AFK mode, entering plan mode is auto-approved `[src/kimi_cli/tools/plan/enter.py:73-75]()`.
- **ExitPlanMode**: Plan approval is only auto-approved in **AFK mode** (where no user is present) `[src/kimi_cli/tools/plan/__init__.py:135-136]()`. In standard YOLO mode, the plan is still presented to the user for final sign-off.
- **AskUserQuestion**: In AFK mode, the agent is reminded that `AskUserQuestion` will be auto-dismissed with no answer, forcing the agent to make its best judgment `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:19-20]()`.

Sources: `[src/kimi_cli/tools/plan/enter.py:73-75]`, `[src/kimi_cli/tools/plan/__init__.py:135-136]`, `[src/kimi_cli/soul/dynamic_injections/afk_mode.py:19-20]()`

---

# Page: Agent Coordination Tools

# Agent Coordination Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/default/explore.yaml](src/kimi_cli/agents/default/explore.yaml)
- [src/kimi_cli/agents/default/plan.yaml](src/kimi_cli/agents/default/plan.yaml)
- [src/kimi_cli/background/agent_runner.py](src/kimi_cli/background/agent_runner.py)
- [src/kimi_cli/background/manager.py](src/kimi_cli/background/manager.py)
- [src/kimi_cli/hooks/engine.py](src/kimi_cli/hooks/engine.py)
- [src/kimi_cli/subagents/core.py](src/kimi_cli/subagents/core.py)
- [src/kimi_cli/subagents/git_context.py](src/kimi_cli/subagents/git_context.py)
- [src/kimi_cli/subagents/runner.py](src/kimi_cli/subagents/runner.py)
- [src/kimi_cli/tools/agent/__init__.py](src/kimi_cli/tools/agent/__init__.py)
- [src/kimi_cli/tools/agent/description.md](src/kimi_cli/tools/agent/description.md)
- [tests/core/test_background_agent_kill.py](tests/core/test_background_agent_kill.py)
- [tests/core/test_prepare_soul.py](tests/core/test_prepare_soul.py)
- [tests/tools/test_agent_tool.py](tests/tools/test_agent_tool.py)

</details>



This page documents the tools and systems that enable multi-agent coordination and background task management in `kimi-cli`. These capabilities allow a primary agent to delegate work to specialized subagents or long-running background processes, each with its own execution context and lifecycle.

---

## 1. Overview

Multi-agent coordination is managed through the `LaborMarket` and the `BackgroundTaskManager`. The system distinguishes between synchronous subagent execution (blocking the parent) and asynchronous background tasks (non-blocking).

| Concept | Implementation | Role |
|---|---|---|
| **Subagents** | `KimiSoul` | Specialized agents running in the same process, managed via `LaborMarket`. |
| **Background Tasks** | `BackgroundTaskManager` | Long-running shell commands or agents running in separate worker processes or async tasks. |
| **LaborMarket** | `LaborMarket` class | Registry for both fixed (YAML-defined) and dynamic (runtime-created) subagents. |

Sources: [src/kimi_cli/background/manager.py:36-49]()

---

## 2. LaborMarket and Subagent Lifecycle

The `LaborMarket` serves as the central registry for subagents. It is initialized during the `Runtime` setup and contains `AgentTypeDefinition` objects that describe the capabilities and tool policies of different agent roles [src/kimi_cli/tools/agent/__init__.py:83-84]().

### Subagent Types
1. **Fixed Subagents**: Declared in the agent's YAML specification and loaded at startup.
2. **Dynamic Subagents**: Created at runtime and persisted in the session state.

### Runtime Isolation
Isolation is achieved by cloning the `Runtime` for each subagent:
* **Fixed Subagents**: Created via `copy_for_fixed_subagent()`. They receive their own `LaborMarket` instance.
* **Dynamic Subagents**: Created via `copy_for_dynamic_subagent()`. They share the parent's `LaborMarket`.

Both types share the parent's `Approval` object and `additional_dirs` list to ensure consistent security policies and workspace access.

Sources: [src/kimi_cli/tools/agent/__init__.py:83-84]()

---

## 3. Coordination Tools

### The Unified `Agent` Tool
The `AgentTool` [src/kimi_cli/tools/agent/__init__.py:65-67]() is the primary coordination tool, replacing legacy task and subagent creation tools. It dispatches a prompt to a subagent and can execute either in the foreground (blocking) or the background (non-blocking) via the `run_in_background` parameter [src/kimi_cli/tools/agent/__init__.py:39-46]().

**Key Features:**
* **Resumption**: Supports resuming existing subagent instances via the `resume` parameter [src/kimi_cli/tools/agent/__init__.py:35-38](). Resume is validated to ensure the instance is not already running [tests/tools/test_agent_tool.py:175-192]().
* **Model Overrides**: Allows specifying a specific LLM model for the subtask [src/kimi_cli/tools/agent/__init__.py:28-34]().
* **Built-in Types**: Dynamically lists available subagent types (e.g., `coder`, `explore`, `plan`) from the `LaborMarket` in its tool description [src/kimi_cli/tools/agent/__init__.py:81-96]().

**Foreground Execution Flow (`ForegroundSubagentRunner`):**
1. **Preparation**: Calls `prepare_soul` to initialize the `KimiSoul` instance. This involves loading the agent definition via `SubagentBuilder`, restoring the subagent's `Context`, and optionally injecting git context for `explore` agents [src/kimi_cli/subagents/core.py:36-86](), [src/kimi_cli/subagents/runner.py:197-210](). The `explore` agent specifically uses `collect_git_context` to prepend git repository information to its prompt [src/kimi_cli/subagents/core.py:75-79](), [src/kimi_cli/subagents/git_context.py:18-80]().
2. **Isolation**: Uses a dedicated `wire_path` for the subagent's event stream (e.g., `~/.kimi/sessions/.../subagents/{id}/wire.jsonl`) [src/kimi_cli/subagents/runner.py:69-71]().
3. **Execution Loop**: Runs `run_soul_checked`. If the resulting summary is too brief (less than 200 chars), it triggers `run_with_summary_continuation` to request more detail via `SUMMARY_CONTINUATION_PROMPT` [src/kimi_cli/subagents/runner.py:40-48](), [src/kimi_cli/subagents/runner.py:142-173]().

### The `AskUserQuestion` Tool
Coordination often requires human input. The `AskUserQuestion` tool allows an agent to pause and request clarification or decisions via a structured UI panel.
* **Wire Interaction**: It sends a `QuestionRequest` over the `Wire` [src/kimi_cli/wire/types.py:32]().
* **Web UI Integration**: Handled via `QuestionDialog` and `usePendingQuestion` in the frontend [web/src/features/chat/components/question-dialog.tsx:24-42]().
* **Hook Integration**: Questions can trigger hooks in the `HookEngine` [src/kimi_cli/hooks/engine.py:155-159]().

Sources: [src/kimi_cli/tools/agent/__init__.py:65-125](), [src/kimi_cli/subagents/runner.py:197-210](), [src/kimi_cli/subagents/core.py:36-86](), [src/kimi_cli/subagents/runner.py:40-48](), [src/kimi_cli/wire/types.py:32](), [src/kimi_cli/subagents/git_context.py:18-80](), [tests/tools/test_agent_tool.py:175-192]()

---

## 4. Background Task System

Background tasks allow the agent to perform work without blocking its main execution loop. This is managed by the `BackgroundTaskManager` [src/kimi_cli/background/manager.py:36-49]().

### Task Architecture
Background tasks are split into two categories:
* **Bash Tasks**: Launched as a separate worker process using `subprocess.Popen` via `_launch_worker` [src/kimi_cli/background/manager.py:135-149](). The `create_bash_task` method handles the creation of `TaskSpec` and launching the worker [src/kimi_cli/background/manager.py:150-203]().
* **Agent Tasks**: Managed by `BackgroundAgentRunner` [src/kimi_cli/background/agent_runner.py:28-54](). It runs a `KimiSoul` in an asynchronous `asyncio.Task` within the main process but isolated from the primary agent loop.

### Safety and Cancellation
When a background agent task is killed via `BackgroundTaskManager.kill()`, the system ensures proper cleanup:
1. The `asyncio.Task` is cancelled [src/kimi_cli/background/agent_runner.py:98-102]().
2. The `BackgroundAgentRunner` maintains a strong reference to the task in `_live_agent_tasks` until the `finally` block completes, preventing garbage collection mid-flight [src/kimi_cli/background/agent_runner.py:115-132](). This is crucial to avoid "Unhandled exception in event loop: Exception None" errors [tests/core/test_background_agent_kill.py:134-141]().
3. Pending approval requests associated with the task are cancelled in the `ApprovalRuntime` by calling `cancel_by_source` with the `background_agent` kind [src/kimi_cli/background/agent_runner.py:129]().

Sources: [src/kimi_cli/background/agent_runner.py:54-132](), [src/kimi_cli/background/manager.py:135-203](), [tests/core/test_background_agent_kill.py:134-141]()

---

## 5. Data Flow & Architecture Diagrams

### Background Agent Task Execution

```mermaid
sequenceDiagram
    participant AgentTool as "AgentTool (src/kimi_cli/tools/agent/__init__.py)"
    participant BTManager as "BackgroundTaskManager (src/kimi_cli/background/manager.py)"
    participant BARunner as "BackgroundAgentRunner (src/kimi_cli/background/agent_runner.py)"
    participant BTStore as "BackgroundTaskStore (src/kimi_cli/background/store.py)"
    participant SStore as "SubagentStore (src/kimi_cli/subagents/store.py)"
    participant KimiSoul as "KimiSoul (src/kimi_cli/soul/kimisoul.py)"
    participant SubagentOutputWriter as "SubagentOutputWriter (src/kimi_cli/subagents/output.py)"

    AgentTool->>BTManager: "create_agent_task(agent_id, subagent_type, prompt, ...)"
    BTManager->>BTStore: "create_task(TaskSpec)"
    BTManager->>BARunner: "new BackgroundAgentRunner(...)"
    BTManager->>BTManager: "add BARunner.run() to _live_agent_tasks (asyncio.Task)"
    
    BARunner->>BARunner: "set_current_approval_source(background_agent)"
    BARunner->>SStore: "require_instance(agent_id)"
    BARunner->>BARunner: "prepare_soul(spec, runtime, builder, store)"
    BARunner->>SubagentOutputWriter: "new SubagentOutputWriter(subagent_output_path, task_output_path)"
    BARunner->>BTManager: "_mark_task_running(task_id)"
    
    loop Soul Execution
        BARunner->>KimiSoul: "run_soul(soul, prompt, ui_loop_fn, ..., wire_file)"
        KimiSoul-->>SubagentOutputWriter: "writes to subagent wire file"
        SubagentOutputWriter-->>BTStore: "tees output to task output.log"
    end
    
    BARunner->>BTManager: "_mark_task_completed(task_id)"
    BARunner->>BARunner: "reset_current_approval_source()"
    BARunner->>BTManager: "remove task from _live_agent_tasks (in finally block)"
```

Sources: [src/kimi_cli/background/agent_runner.py:54-132](), [src/kimi_cli/background/manager.py:51-52](), [src/kimi_cli/subagents/output.py:69-71](), [src/kimi_cli/subagents/runner.py:69-71]()

### Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Run a subagent to fix the bug in background'"]
        Agent["Agent Action: Agent(run_in_background=True)"]
        UserQuestion["'Ask user for clarification'"]
    end

    subgraph "Code Entity Space"
        AgentTool["AgentTool (src/kimi_cli/tools/agent/__init__.py)"]
        AskUserQuestionTool["AskUserQuestion (src/kimi_cli/tools/ask_user/__init__.py)"]
        BTManager["BackgroundTaskManager (src/kimi_cli/background/manager.py)"]
        BARunner["BackgroundAgentRunner (src/kimi_cli/background/agent_runner.py)"]
        SubagentOutputWriter["SubagentOutputWriter (src/kimi_cli/subagents/output.py)"]
        BTStore["BackgroundTaskStore (src/kimi_cli/background/store.py)"]
        Wire["Wire (src/kimi_cli/wire/__init__.py)"]
        QuestionRequest["QuestionRequest (src/kimi_cli/wire/types.py)"]
        HookEngine["HookEngine (src/kimi_cli/hooks/engine.py)"]
    end

    User --> Agent
    Agent --> AgentTool
    AgentTool -- "run_in_background=True" --> BTManager
    BTManager -- "spawn asyncio.Task" --> BARunner
    BARunner -- "log events" --> SubagentOutputWriter
    SubagentOutputWriter -- "tee write" --> BTStore

    UserQuestion --> AskUserQuestionTool
    AskUserQuestionTool -- "send" --> Wire
    Wire -- "contains" --> QuestionRequest
    QuestionRequest -- "can trigger" --> HookEngine
```

Sources: [src/kimi_cli/tools/agent/__init__.py:131-132](), [src/kimi_cli/background/agent_runner.py:68-72](), [src/kimi_cli/subagents/output.py:12-20](), [src/kimi_cli/wire/types.py:32](), [src/kimi_cli/hooks/engine.py:155-159]()

---

## 6. Summary of Coordination Mechanics

| Feature | Foreground Subagent | Background Task (Agent/Bash) |
|---|---|---|
| **Execution** | Synchronous (blocks parent) | Asynchronous (non-blocking) |
| **Process** | Main process (asyncio) | Main process (Agent) / Subprocess (Bash) |
| **Communication** | Direct Wire forwarding | Persistent file logs & Notifications |
| **Persistence** | `SubagentStore` (context/wire) | `BackgroundTaskStore` (output/runtime) |
| **Lifecycle** | Managed by `ForegroundSubagentRunner` | Managed by `BackgroundTaskManager` |

Sources: [src/kimi_cli/subagents/runner.py:197-204](), [src/kimi_cli/background/agent_runner.py:28-54](), [src/kimi_cli/background/manager.py:36-49]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/mcp.md](docs/en/customization/mcp.md)
- [docs/zh/customization/mcp.md](docs/zh/customization/mcp.md)
- [packages/kosong/src/kosong/chat_provider/echo/dsl.py](packages/kosong/src/kosong/chat_provider/echo/dsl.py)
- [src/kimi_cli/auth/oauth.py](src/kimi_cli/auth/oauth.py)
- [src/kimi_cli/auth/platforms.py](src/kimi_cli/auth/platforms.py)
- [tests/auth/test_oauth_cross_process.py](tests/auth/test_oauth_cross_process.py)
- [tests/auth/test_oauth_refresh.py](tests/auth/test_oauth_refresh.py)
- [tests/auth/test_platforms.py](tests/auth/test_platforms.py)
- [tests/auth/test_resolve_api_key.py](tests/auth/test_resolve_api_key.py)
- [tests_e2e/test_wire_auth.py](tests_e2e/test_wire_auth.py)

</details>



The purpose of this page is to document the Model Context Protocol (MCP) integration in Kimi CLI, covering MCP tool loading, server management via `kimi mcp` commands, OAuth authentication mechanisms for MCP servers, and the underlying HTTP and `stdio` transports.

For information about the tool system architecture that MCP integrates with, see [6.1 Tool Architecture and Execution](). For details on creating custom tools, see [6.8 Plugin System]().

Sources: [docs/en/customization/mcp.md:1-134](), [src/kimi_cli/auth/oauth.py:1-60]()

## Overview

MCP (Model Context Protocol) is an open protocol that standardizes how AI models securely interact with external tools and data sources [docs/en/customization/mcp.md:1-3](). Kimi CLI implements an MCP client runtime that supports:
- Connecting to local child-process servers via `stdio` transport [docs/en/customization/mcp.md:35-39]().
- Connecting to remote servers via `http` or Server-Sent Events (SSE) transports [docs/en/customization/mcp.md:21-33]().
- Dynamic loading of tools into `KimiToolset` [src/kimi_cli/soul/toolset.py:15-30]().
- Managing OAuth credentials and token refresh cycles via `OAuthManager` [src/kimi_cli/auth/oauth.py:46-125]().
- Interactive management via `kimi mcp` CLI commands and the `/mcp` slash command [docs/en/customization/mcp.md:15-48]().

Sources: [docs/en/customization/mcp.md:1-48](), [src/kimi_cli/auth/oauth.py:46-125]()

## MCP Integration Architecture

The following diagram bridges the **Natural Language Space** (commands and user interaction) to the **Code Entity Space** (classes like `OAuthManager`, `KimiToolset`, and transport handlers).

### MCP Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI_CMD[""kimi mcp add / auth / test""]
        SLASH_CMD[""/mcp interactive command""]
        STATUS_BAR[""Shell Status Bar Progress""]
    end

    subgraph "Code Entity Space: Configuration"
        McpJson[""~/.kimi/mcp.json Config File""]
        McpConfigFile[""--mcp-config-file / --mcp-config flags""]
    end

    subgraph "Code Entity Space: Runtime & Auth"
        Runtime[""Runtime Class""]
        KimiToolset[""KimiToolset Class""]
        OAuthManager[""OAuthManager Class""]
    end

    subgraph "Code Entity Space: Transports & Tokens"
        McpTransport[""ClientTransport (stdio / http)""]
        OAuthToken[""OAuthToken Dataclass""]
    end

    subgraph "Execution Flow"
        ToolCall[""Tool Execution Pipeline""]
        OAuthError[""OAuthError / OAuthUnauthorized""]
    end

    UI_CMD --> McpJson
    McpJson --> KimiToolset
    McpConfigFile --> KimiToolset

    KimiToolset --> McpTransport
    McpTransport --> ToolCall

    UI_CMD --> OAuthManager
    OAuthManager --> OAuthToken
    OAuthToken --> ToolCall
    ToolCall --> OAuthError
```

Sources: [docs/en/customization/mcp.md:15-109](), [src/kimi_cli/auth/oauth.py:88-147]()

## MCP Server Configuration and Transports

MCP server configurations are stored persistently in `~/.kimi/mcp.json`, structured compatibly with other MCP clients [docs/en/customization/mcp.md:73-75](). Users can also inject custom configurations at runtime using `--mcp-config-file` or `--mcp-config` [docs/en/customization/mcp.md:97-109]().

### Transport Types

1. **`stdio` Transport**: Spawns a local executable process as a sidecar, communicating via standard input/output streams [docs/en/customization/mcp.md:35-39](). Configured via `command`, `args`, and `env` parameters [docs/en/customization/mcp.md:86-92]().
2. **`http` Transport**: Communicates with remote servers over HTTP/HTTPS endpoints, supporting custom headers and authentication schemes [docs/en/customization/mcp.md:21-33](). Configured via `url` and `headers` parameters [docs/en/customization/mcp.md:80-85]().

### Configuration Reference Table

| Parameter | Type | Scope | Description |
|-----------|------|-------|-------------|
| `command` | `str` | `stdio` | Executable binary or script (e.g., `npx`, `python`) [docs/en/customization/mcp.md:87]() |
| `args` | `list[str]` | `stdio` | Command-line arguments passed to the executable [docs/en/customization/mcp.md:88]() |
| `env` | `dict[str, str]` | `stdio` | Environment variables injected into the child process [docs/en/customization/mcp.md:89-91]() |
| `url` | `str` | `http` | Remote server endpoint URL [docs/en/customization/mcp.md:81]() |
| `headers` | `dict[str, str]` | `http` | Static HTTP headers (e.g., API keys, auth tokens) [docs/en/customization/mcp.md:82-84]() |

Sources: [docs/en/customization/mcp.md:73-109]()

## Tool Loading, Asynchronous Initialization, and Status

MCP servers initialize asynchronously after the shell UI or web server starts up, ensuring the application remains responsive [docs/en/customization/mcp.md:111-113](). 

- **Progress Indicators**: The shell status bar tracks live connection progress for each registered server [docs/en/customization/mcp.md:113-114]().
- **Web UI Integration**: The web frontend reflects server connection states and loaded tools in real time [docs/en/customization/mcp.md:113-114]().
- **Inspection**: Users can inspect connected servers and active tools within a session by running the `/mcp` slash command [docs/en/customization/mcp.md:47-48]().

Sources: [docs/en/customization/mcp.md:47-48], [docs/en/customization/mcp.md:111-116]()

## MCP Tool Execution Pipeline and Safety Gating

Once loaded, MCP tools are wrapped into the agent's execution toolset (`KimiToolset`) [src/kimi_cli/soul/toolset.py:15-30]() and participate in standard agent steps.

### Execution Sequence

```mermaid
sequenceDiagram
    participant LLM as AI Agent
    participant KTS as KimiToolset
    participant AUTH as OAuthManager
    participant SRV as MCP Server

    LLM->>KTS: handle(tool_call)
    KTS->>AUTH: ensure_fresh()
    AUTH-->>KTS: Valid Bearer Token
    KTS->>SRV: Execute via Transport (stdio/http)
    SRV-->>KTS: CallToolResult
    KTS-->>LLM: ToolResult (Marked Content)
```

Sources: [docs/en/customization/mcp.md:117-135](), [src/kimi_cli/soul/toolset.py:15-30]()

### Safety Controls & Prompt Injection Mitigation
- **Approval Gating**: By default, all MCP tool executions require explicit user confirmation via the approval runtime [docs/en/customization/mcp.md:121-124]().
- **YOLO and AFK Modes**: In `/yolo` or `/afk` modes, MCP tool calls are automatically approved without prompts [docs/en/customization/mcp.md:133-135]().
- **Sanitization**: Tool return payloads are structured and marked to prevent indirect prompt injection from malicious external servers [docs/en/customization/mcp.md:125-132]().

Sources: [docs/en/customization/mcp.md:117-135]()

## OAuth Authentication for MCP Servers

For remote MCP servers utilizing OAuth 2.0 authorization, Kimi CLI handles the login flow, token storage, and automatic token refreshment via `OAuthManager` [src/kimi_cli/auth/oauth.py:46-125]().

### OAuth Architecture and Storage

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI_AUTH[""kimi mcp auth <server>""]
        BROWSER[""Browser Authorization Page""]
    end

    subgraph "Code Entity Space: Auth Logic"
        OAuthManager[""OAuthManager.ensure_fresh()""]
        OAuthToken[""OAuthToken.from_response()""]
    end

    subgraph "Code Entity Space: Persistence"
        OauthTokenDir[""~/.kimi/mcp-oauth/""]
        Keyring[""keyring integration""]
    end

    CLI_AUTH --> OAuthManager
    OAuthManager --> BROWSER
    BROWSER --> OAuthToken
    OAuthToken --> OauthTokenDir
    OAuthToken --> Keyring
```

1. **Initiation**: Running `kimi mcp auth <name>` triggers the device authorization or browser redirect flow [docs/en/customization/mcp.md:55-63]().
2. **Token Lifecycle**: `OAuthToken` dataclasses [src/kimi_cli/auth/oauth.py:105-125]() handle access tokens, refresh tokens, and expiration timestamps.
3. **Storage**: Tokens are persisted securely in `~/.kimi/mcp-oauth/` and coordinated through `OAuthManager` [src/kimi_cli/auth/oauth.py:46-125](), [docs/en/customization/mcp.md:65-66]().

Sources: [docs/en/customization/mcp.md:55-66](), [src/kimi_cli/auth/oauth.py:46-147]()

## CLI Commands Reference

The `kimi mcp` command suite manages MCP server configurations and testing:

| Command | Description |
|---------|-------------|
| `kimi mcp add` | Adds a server. Supports `--transport http/stdio`, `--header`, and `--auth oauth` [docs/en/customization/mcp.md:19-39](). |
| `kimi mcp list` | Lists all configured MCP servers and their current status [docs/en/customization/mcp.md:41-44](). |
| `kimi mcp remove` | Removes an existing server configuration [docs/en/customization/mcp.md:49-53](). |
| `kimi mcp auth` | Initiates the OAuth authorization flow for a server [docs/en/customization/mcp.md:55-63](). |
| `kimi mcp test` | Verifies connectivity and tool discovery for a target server [docs/en/customization/mcp.md:67-71](). |
| `/mcp` | Interactive slash command to view connected servers and loaded tools in a session [docs/en/customization/mcp.md:47-48](). |

Sources: [docs/en/customization/mcp.md:15-71]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/plugins.md](docs/en/customization/plugins.md)
- [docs/zh/customization/plugins.md](docs/zh/customization/plugins.md)
- [examples/sample-plugin/SKILL.md](examples/sample-plugin/SKILL.md)
- [examples/sample-plugin/plugin.json](examples/sample-plugin/plugin.json)
- [examples/sample-plugin/scripts/calc.ts](examples/sample-plugin/scripts/calc.ts)
- [examples/sample-plugin/scripts/greet.py](examples/sample-plugin/scripts/greet.py)
- [src/kimi_cli/cli/plugin.py](src/kimi_cli/cli/plugin.py)
- [src/kimi_cli/plugin/__init__.py](src/kimi_cli/plugin/__init__.py)
- [src/kimi_cli/plugin/manager.py](src/kimi_cli/plugin/manager.py)
- [src/kimi_cli/plugin/tool.py](src/kimi_cli/plugin/tool.py)
- [tests/core/test_plugin.py](tests/core/test_plugin.py)

</details>



The plugin system is a lightweight extension mechanism for Kimi Code CLI that allows users to add custom tools via a local directory structure [docs/en/customization/plugins.md:7](). Unlike the Model Context Protocol (MCP) which requires a persistent server, plugins are executed as stateless subprocesses that receive parameters via `stdin` and return results via `stdout` [src/kimi_cli/plugin/tool.py:37-44](). This makes them ideal for packaging project-specific scripts, internal API wrappers, or specialized utilities [docs/en/customization/plugins.md:7]().

## Overview and Architecture

A plugin is defined by a directory containing a `plugin.json` manifest [docs/en/customization/plugins.md:9-11](). When a plugin is installed, it is copied to the global plugin directory (`~/.kimi/plugins/`) and registered with the system [src/kimi_cli/plugin/manager.py:26-28]() [docs/en/customization/plugins.md:307-309]().

### Key Components

- **`PluginSpec`**: A Pydantic data model representing the contents of `plugin.json`, including the plugin name, version, description, and a list of tools [src/kimi_cli/plugin/__init__.py:30-41]().
- **`PluginTool`**: A subclass of `CallableTool` that manages the execution of a plugin's command in a subprocess, handling parameter serialization and environment injection [src/kimi_cli/plugin/tool.py:37-66]().
- **`PluginRuntime`**: Metadata written by the host into the `plugin.json` after installation, recording the host name and version [src/kimi_cli/plugin/__init__.py:14-18]().

### Data Flow: Plugin Execution

The following diagram illustrates how a natural language request triggers a plugin tool execution, bridging the agent loop to the local filesystem execution.

**Plugin Tool Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserInput"]
        Agent["KimiSoulAgentLoop"]
    end

    subgraph "CodeEntitySpace"
        KimiToolset["KimiToolset"]
        PluginToolInstance["PluginTool"]
        Subprocess["asyncio.create_subprocess_exec"]
        PluginScript["PluginScript"]
    end

    User --> Agent
    Agent -->|Lookup| KimiToolset
    KimiToolset -->|Dispatch| PluginToolInstance
    PluginToolInstance -->|SerializeParams| Subprocess
    Subprocess -->|stdin| PluginScript
    PluginScript -->|stdout| Subprocess
    Subprocess -->|Return| PluginToolInstance
    PluginToolInstance -->|ToolOk| Agent
    Agent -->|Response| User
```
Sources: [src/kimi_cli/plugin/tool.py:80-130](), [src/kimi_cli/plugin/tool.py:37-66]()

Sources: [src/kimi_cli/plugin/__init__.py:30-41](), [src/kimi_cli/plugin/tool.py:37-66](), [src/kimi_cli/plugin/manager.py:26-28]()

## Plugin Definition Format

The `plugin.json` file is the core manifest for any plugin. It defines the identity of the plugin and the tools it provides [docs/en/customization/plugins.md:10]().

### Manifest Schema

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier (lowercase, numbers, hyphens) [src/kimi_cli/plugin/__init__.py:35-35](). |
| `version` | `string` | Semantic version string [src/kimi_cli/plugin/__init__.py:36-36](). |
| `description`| `string` | Human-readable description for the agent [src/kimi_cli/plugin/__init__.py:37-37](). |
| `config_file`| `string` | (Optional) Relative path to a JSON file for credential injection [src/kimi_cli/plugin/__init__.py:38-38](). |
| `inject` | `dict` | (Optional) Mapping of config paths to host variable names [src/kimi_cli/plugin/__init__.py:39-39](). |
| `tools` | `list` | List of `PluginToolSpec` definitions [src/kimi_cli/plugin/__init__.py:40-40](). |

### Tool Definition

Each tool in the `tools` array requires:
- `name`: The name the LLM uses to call the tool [src/kimi_cli/plugin/__init__.py:24-24]().
- `description`: Detailed instructions for the LLM on when to use this tool [src/kimi_cli/plugin/__init__.py:25-25]().
- `command`: A list of strings representing the command and arguments (e.g., `["python3", "scripts/greet.py"]`) [src/kimi_cli/plugin/__init__.py:26-26]().
- `parameters`: A JSON Schema object defining the tool's input [src/kimi_cli/plugin/__init__.py:27-27]().

Sources: [src/kimi_cli/plugin/__init__.py:21-41](), [docs/en/customization/plugins.md:92-122](), [examples/sample-plugin/plugin.json:1-42]()

## Installation and Management

The `kimi plugin` command group (managed via `kimi_cli/cli/plugin.py`) provides the interface for managing plugins [src/kimi_cli/cli/plugin.py:12-12]().

### Installation Sources
The system supports three installation methods via `_resolve_source` [src/kimi_cli/cli/plugin.py:95-100]():
1.  **Local Directory**: `kimi plugin install ./my-plugin` [docs/en/customization/plugins.md:31-31]().
2.  **ZIP Archive**: `kimi plugin install plugin.zip`. The system extracts the archive and locates the `plugin.json` via `_extract_zip_to_plugin` [src/kimi_cli/cli/plugin.py:59-92]() [src/kimi_cli/cli/plugin.py:108-126]().
3.  **Git Repository**: Supports full URLs or GitHub/GitLab short URLs. It handles subpaths (for monorepos) and branch detection via `_parse_git_url` (stripping browser-style `tree/{branch}/` segments) [src/kimi_cli/cli/plugin.py:15-56]() [src/kimi_cli/cli/plugin.py:129-183]().

### Installation Logic
When `install_plugin` is called, the system:
1.  Validates the `plugin.json` via `parse_plugin_json` [src/kimi_cli/plugin/manager.py:79-79]().
2.  Creates a staging directory inside `~/.kimi/plugins/` to ensure atomicity [src/kimi_cli/plugin/manager.py:83-84]().
3.  Injects host configuration via `inject_config` and writes a `runtime` block into the `plugin.json` copy [src/kimi_cli/plugin/manager.py:91-93]().
4.  Swaps the staging directory into the final destination [src/kimi_cli/plugin/manager.py:96-98]().

**Plugin Installation Flow**
```mermaid
graph TD
    subgraph "UserCommandSpace"
        CLICommand["KimiPluginInstallCommand"]
    end

    subgraph "CodeEntitySpace"
        ResolveSource["_resolve_source"]
        InstallPlugin["install_plugin"]
        ParseJson["parse_plugin_json"]
        InjectConfig["inject_config"]
        FileSystem["FileSystemStaging"]
    end

    CLICommand --> ResolveSource
    ResolveSource -->|SourcePath| InstallPlugin
    InstallPlugin --> ParseJson
    ParseJson --> FileSystem
    FileSystem --> InjectConfig
    InjectConfig --> FileSystem
```
Sources: [src/kimi_cli/cli/plugin.py:59-183](), [src/kimi_cli/plugin/manager.py:62-108]()

Sources: [src/kimi_cli/cli/plugin.py:1-185](), [src/kimi_cli/plugin/manager.py:62-108]()

## Credential Injection

Plugins can securely access host credentials (like `api_key` and `base_url`) through the `inject` system [docs/en/customization/plugins.md:149-152]().

### Configuration Injection
If `config_file` and `inject` are specified, Kimi modifies the plugin's local JSON configuration file during installation and at every startup via `refresh_plugin_configs` to ensure tokens stay fresh [src/kimi_cli/plugin/manager.py:111-130](). This uses `_set_nested` to write values into specific JSON paths [src/kimi_cli/plugin/__init__.py:114-124]().

### Runtime Environment Variables
In addition to file injection, `PluginTool` injects these values as environment variables when spawning the subprocess via `_build_env` [src/kimi_cli/plugin/tool.py:68-78](). The keys defined in the `inject` map are used as the environment variable names [src/kimi_cli/plugin/tool.py:73-77]().

Sources: [src/kimi_cli/plugin/manager.py:31-51](), [src/kimi_cli/plugin/tool.py:68-78](), [src/kimi_cli/plugin/__init__.py:67-98]()

## Tool Implementation Specification

### Input (stdin)
The tool receives a single JSON object containing the arguments defined in the `parameters` schema via `stdin` [src/kimi_cli/plugin/tool.py:86-102](). For example, a Python tool might use `json.loads(sys.stdin.read())` [examples/sample-plugin/scripts/greet.py:13]().

### Output (stdout)
The tool's `stdout` is captured and returned as a string to the agent [src/kimi_cli/plugin/tool.py:117-130](). If the tool returns a non-zero exit code, the content of `stderr` is treated as a `ToolError` [src/kimi_cli/plugin/tool.py:120-125]().

### Integration with Skills
Plugins can include a `SKILL.md` file in their directory [examples/sample-plugin/SKILL.md:1-6](). This file provides high-level guidance on how to use the plugin's tools [examples/sample-plugin/SKILL.md:1-22](). While the tools are declared in `plugin.json`, the `SKILL.md` file serves as knowledge-based guidance that the AI reads to understand specifications and usage patterns [docs/en/customization/plugins.md:19-22]().

Sources: [src/kimi_cli/plugin/tool.py:80-130](), [docs/en/customization/plugins.md:193-230](), [examples/sample-plugin/SKILL.md:1-22]()

---

# Page: Hooks System

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/background/agent_runner.py](src/kimi_cli/background/agent_runner.py)
- [src/kimi_cli/background/manager.py](src/kimi_cli/background/manager.py)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [src/kimi_cli/hooks/engine.py](src/kimi_cli/hooks/engine.py)
- [src/kimi_cli/subagents/runner.py](src/kimi_cli/subagents/runner.py)
- [src/kimi_cli/tools/agent/__init__.py](src/kimi_cli/tools/agent/__init__.py)
- [tests/core/test_background_agent_kill.py](tests/core/test_background_agent_kill.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tests/core/test_prepare_soul.py](tests/core/test_prepare_soul.py)
- [tests/tools/test_agent_tool.py](tests/tools/test_agent_tool.py)

</details>



The Hooks system in Kimi CLI provides a lifecycle management framework (currently in beta) that allows developers to intercept and extend the agent's behavior at specific execution points. It enables cross-cutting concerns such as security auditing, automated code formatting, and custom UI notifications without modifying the core agent loop.

### Purpose and Scope
The system provides a structured way to register callbacks that trigger on internal events. These hooks can be used for:
*   **Validation:** Checking tool arguments before execution (e.g., security linting).
*   **Post-processing:** Automatically formatting files after a `WriteFile` or `StrReplaceFile` call.
*   **Monitoring:** Logging session starts, ends, or specific tool usage for analytics.
*   **UI Extension:** Sending custom events to the Wire protocol to update external clients.

Sources: [src/kimi_cli/hooks/engine.py:65-72](), [docs/zh/configuration/config-files.md:210-213]()

---

### Hook Lifecycle and Event Types

Kimi CLI defines distinct hook event types (modeled as `HookEventType`) that cover the entire lifecycle of a session and tool execution.

| Event Type | Trigger Point | Context Provided |
| :--- | :--- | :--- |
| `SessionStart` | When a new or resumed session begins | Session ID, Config |
| `SessionEnd` | When the CLI process exits or session closes | Session ID |
| `TurnStart` | At the beginning of a new agent turn | User Input |
| `TurnEnd` | After the agent has finished its response | Message History |
| `PreToolUse` | Immediately before a tool is called | Tool Name, Arguments |
| `PostToolUse` | Immediately after a tool returns | Tool Result, Execution Time |
| `PreSubagent` | Before spawning a subagent | Subagent Spec |
| `PostSubagent` | After a subagent completes | Subagent Result |
| `PreShellCommand` | Specifically before the `Shell` tool runs | Command String |
| `PostShellCommand`| After the `Shell` tool completes | Exit Code, Output |
| `ContextCompact` | When the context window is being compacted | Token Counts |
| `ApprovalRequest` | When a tool requires user permission | Tool Name, Risk Level |
| `ApprovalResponse`| After a user approves or denies a request | Decision (Allow/Deny) |

Sources: [src/kimi_cli/hooks/config.py:12-20](), [src/kimi_cli/hooks/engine.py:93-115]()

---

### Hook Engine Architecture

The `HookEngine` [src/kimi_cli/hooks/engine.py:65-91]() is the central coordinator responsible for loading hook definitions (`HookDef`) from configuration and dispatching events to handlers. It supports both server-side hooks (shell commands) and client-side hooks (wire subscriptions).

Title: "Hook Engine Component Relationships"
```mermaid
classDiagram
    class HookEngine {
        -_hooks: List[HookDef]
        -_wire_subs: List[WireHookSubscription]
        +trigger(event, matcher, input_data)
        +fire_and_forget_trigger(event, matcher, input_data)
    }
    class WireHookHandle {
        +id: str
        +event: str
        +wait()
        +resolve(action, reason)
    }
    class HookResult {
        +action: str
        +reason: str
    }
    HookEngine --> WireHookHandle : "creates"
    WireHookHandle ..> HookResult : "produces"
```
Sources: [src/kimi_cli/hooks/engine.py:38-91](), [src/kimi_cli/hooks/engine.py:93-115]()

#### Data Flow: Tool Execution Hook
The following diagram illustrates how the `PreToolUse` and `PostToolUse` hooks wrap the tool execution logic within the execution loop.

Title: "Tool Hook Execution Flow"
```mermaid
sequenceDiagram
    participant S as "KimiSoul"
    participant HE as "HookEngine"
    participant T as "KimiToolset"
    participant H as "HookRunner"

    S->>HE: "trigger(PreToolUse, matcher, input_data)"
    HE->>H: "run_hook(HookDef)"
    H-->>HE: "HookResult(action, reason)"
    HE-->>S: "List[HookResult]"
    S->>T: "execute_tool(name, params)"
    T-->>S: "ToolReturnValue"
    S->>HE: "fire_and_forget_trigger(PostToolUse, ...)"
    Note over HE: "Background task spawned"
```
Sources: [src/kimi_cli/hooks/engine.py:65-115](), [src/kimi_cli/hooks/runner.py:13-13]()

---

### Configuration

Hooks are configured in the `config.toml` file under the `[[hooks]]` array syntax.

```toml
[[hooks]]
event = "PostToolUse"
matcher = "WriteFile"
command = "ruff format {path}"

[[hooks]]
event = "PreShellCommand"
matcher = "rm -rf"
command = "echo 'Warning: destructive command detected' && exit 1"
```

| Field | Type | Description |
| :--- | :--- | :--- |
| `event` | `string` | The `HookEventType` to listen for |
| `command` | `string` | Shell command to execute |
| `matcher` | `string` | Regex filter for the event target (e.g., tool name) |
| `timeout` | `integer` | Execution timeout in seconds (default: 30) |

Sources: [src/kimi_cli/config.py:20-20](), [docs/zh/configuration/config-files.md:210-225]()

---

### Client-Side Hooks via Wire Protocol

For UI implementations like the Web UI or ACP, hooks can be triggered via `WireHookHandle` [src/kimi_cli/hooks/engine.py:38-46](). The `HookEngine` forwards requests to the client using a `HookRequest` wire message.

Title: "Natural Language Space to Code Entity Space - Wire & Triggers"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        E1["ToolInterception"]
        E2["ClientApproval"]
        E3["BackgroundTrigger"]
    end

    subgraph "CodeEntitySpace"
        W1["WireHookHandle"]
        W2["HookRequest"]
        W3["fire_and_forget_trigger"]
        W4["SubagentEvent"]
    end

    E1 --> W1
    E2 --> W2
    E3 --> W3
    E1 --> W4
```
Sources: [src/kimi_cli/hooks/engine.py:38-64](), [src/kimi_cli/subagents/runner.py:28-35](), [src/kimi_cli/wire/types.py:31-35]()

---

### Practical Use Cases

#### 1. Code Formatting (PostToolUse)
Automatically run a formatter after the agent writes a file.
*   **Trigger:** `PostToolUse` where `matcher_value` matches the tool name (e.g., `WriteFile`).
*   **Action:** `HookEngine` executes a shell command on the modified file.

#### 2. Security Interceptor (PreToolUse)
Prevent the agent from executing dangerous commands or reading sensitive files.
*   **Trigger:** `PreToolUse` or `PreShellCommand`.
*   **Action:** If the hook returns an `action="deny"`, the execution loop halts and returns an error.

#### 3. Execution Telemetry (SessionEnd)
Log session metrics for tracking using the telemetry system.
*   **Trigger:** `SessionEnd`.
*   **Action:** Use `fire_and_forget_trigger` [src/kimi_cli/hooks/engine.py:93-115]() to run a logging script without delaying the CLI exit.

Title: "Natural Language to Code Mapping for Practical Use Cases"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UC1["CodeFormatting"]
        UC2["SecurityInterceptor"]
        UC3["ExecutionTelemetry"]
    end

    subgraph "CodeEntitySpace"
        CE1["PostToolUse"]
        CE2["PreToolUse"]
        CE3["SessionEnd"]
    end

    UC1 --> CE1
    UC2 --> CE2
    UC3 --> CE3
```
Sources: [src/kimi_cli/hooks/engine.py:93-115](), [src/kimi_cli/config.py:20-20]()

---

### Implementation Details

The `HookEngine` manages server-side hooks loaded from configuration as `HookDef` objects and client-side hooks registered via `WireHookSubscription` [src/kimi_cli/hooks/engine.py:28-35]() during the wire initialization phase. Background execution utilizes `fire_and_forget_trigger` [src/kimi_cli/hooks/engine.py:93-115]() to maintain strong task references and prevent garbage collection issues in the `asyncio` event loop.

Sources: [src/kimi_cli/hooks/engine.py:1-180](), [src/kimi_cli/hooks/runner.py:13-13]()

---

# Page: Session and Context Management

# Session and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/metadata.py](src/kimi_cli/metadata.py)
- [src/kimi_cli/session.py](src/kimi_cli/session.py)
- [src/kimi_cli/soul/context.py](src/kimi_cli/soul/context.py)
- [src/kimi_cli/utils/export.py](src/kimi_cli/utils/export.py)
- [src/kimi_cli/utils/string.py](src/kimi_cli/utils/string.py)
- [src/kimi_cli/web/store/sessions.py](src/kimi_cli/web/store/sessions.py)

</details>



This page provides a high-level overview of session lifecycle management, persistence mechanisms, and context handling strategies in Kimi Code CLI. Sessions provide project isolation, allowing users to resume conversations across multiple invocations, track state (such as approval settings and plan mode), and manage background tasks.

For detailed information on specific sub-topics, see the following child pages:
- [Session Lifecycle](#7.1) — Details on `Session.create`, `Session.find`, and directory structures.
- [Context Persistence](#7.2) — Details on `context.jsonl`, `wire.jsonl`, and system prompt freezing.
- [Context Compaction](#7.3) — Details on the `SimpleCompaction` algorithm and token management.
- [D-Mail and Context Checkpoints](#7.4) — Details on the checkpoint system and `BackToTheFuture` time travel.
- [Session Export and Import](#7.5) — Details on `/export`, `/import`, and ZIP archive formats.
- [Background Tasks and Notifications](#7.6) — Details on the background task manager and notification system.

## Overview

The session system maintains synchronized persistence layers across disk and memory to ensure crash resilience and seamless UI synchronization:

1. **Session metadata** — Work directory mapping, session IDs, and last-used tracking via `WorkDirMeta` [src/kimi_cli/metadata.py:21-40]().
2. **Conversation context** — Message history stored sequentially in `context.jsonl` [src/kimi_cli/session.py:33-34]().
3. **Session state** — Approval decisions, plan mode status, and workspace scope persisted via `SessionState` [src/kimi_cli/session.py:39-41]().
4. **Wire events** — Complete protocol event log in `wire.jsonl` [src/kimi_cli/session.py:35-37]() via `WireFile`.

Sessions are scoped to a work directory and identified by unique UUIDs [src/kimi_cli/session.py:144-145]().

Sources: [src/kimi_cli/session.py:23-46](), [src/kimi_cli/metadata.py:21-40]()

## Session Architecture and Entity Mapping

The following diagram bridges natural language session concepts to the exact code entities and classes defined in the codebase.

Title: Session Component Entity Mapping
```mermaid
classDiagram
    class Session {
        +str id
        +KaosPath work_dir
        +WorkDirMeta work_dir_meta
        +Path context_file
        +WireFile wire_file
        +SessionState state
        +save_state()
        +refresh()
    }
    
    class WorkDirMeta {
        +Path sessions_dir
        +str last_session_id
    }
    
    class SessionState {
        +ApprovalStateData approval
        +bool plan_mode
        +list additional_dirs
        +str custom_title
        +bool archived
    }
    
    class WireFile {
        +Path path
        +iter_records()
        +is_empty()
    }

    Session "1" *-- "1" WorkDirMeta : "metadata"
    Session "1" *-- "1" SessionState : "state"
    Session "1" *-- "1" WireFile : "events"
```

The `Session` class [src/kimi_cli/session.py:23-47]() serves as the central orchestration point. It binds the filesystem context file with logical state containers. In web frontends, these are wrapped as `JointSession` models to combine runtime server status with underlying CLI metadata [src/kimi_cli/web/store/sessions.py:60-66]().

Sources: [src/kimi_cli/session.py:23-47](), [src/kimi_cli/metadata.py:21-40](), [src/kimi_cli/web/store/sessions.py:60-66]()

## Directory Structure Hierarchy

Session directories are organized hierarchically under the shared configuration directory, utilizing workspace path hashing for isolation.

Title: Session Storage Directory Hierarchy
```mermaid
graph TB
    subgraph "Code Entity Space"
        KIMI_DIR["~/.kimi/ (get_share_dir)"]
        META_FILE["kimi.json (Metadata)"]
        SESSIONS_ROOT["sessions/"]
        WD_HASH["{work_dir_hash}/ (WorkDirMeta)"]
        SESSION_UUID["{session_uuid}/ (Session.dir)"]
        
        CONTEXT_JSONL["context.jsonl (Context)"]
        WIRE_JSONL["wire.jsonl (WireFile)"]
        STATE_JSON["state.json (SessionState)"]
        SUBAGENTS_DIR["subagents/"]
    end

    KIMI_DIR --> META_FILE
    KIMI_DIR --> SESSIONS_ROOT
    SESSIONS_ROOT --> WD_HASH
    WD_HASH --> SESSION_UUID
    SESSION_UUID --> CONTEXT_JSONL
    SESSION_UUID --> WIRE_JSONL
    SESSION_UUID --> STATE_JSON
    SESSION_UUID --> SUBAGENTS_DIR
```

Each session directory provides dedicated subfolders for nested subagent executions [src/kimi_cli/session.py:56-60]() and wire event logging [src/kimi_cli/session.py:35-37]().

Sources: [src/kimi_cli/session.py:35-60](), [src/kimi_cli/metadata.py:17-40]()

## Sub-Topic Summaries

### Session Lifecycle
Sessions are created via `Session.create()` [src/kimi_cli/session.py:130-181]() and queried via `Session.find()` [src/kimi_cli/session.py:184-201](). Titles and timestamps are refreshed dynamically from wire logs [src/kimi_cli/session.py:106-128](). For details, see [Session Lifecycle](#7.1).

### Context Persistence
The `Context` class manages history serialization into `context.jsonl` [src/kimi_cli/soul/context.py:20-29](). System prompts are frozen at the top of the file [src/kimi_cli/soul/context.py:91-122](). For details, see [Context Persistence](#7.2).

### Context Compaction
When context tokens grow too large, compaction algorithms reduce historical overhead while preserving essential instructions. For details, see [Context Compaction](#7.3).

### D-Mail and Context Checkpoints
The checkpoint system (`Context.checkpoint()` and `Context.revert_to()`) allows the agent or user to establish safe rollback boundaries [src/kimi_cli/soul/context.py:123-162](). For details, see [D-Mail and Context Checkpoints](#7.4).

### Session Export and Import
Sessions can be exported to Markdown or JSON archives, enabling sharing or forking of past executions using helper utilities [src/kimi_cli/utils/export.py:84-160](). For details, see [Session Export and Import](#7.5).

### Background Tasks and Notifications
Long-running jobs execute in background runner processes, communicating state changes and notifications back into the session context. For details, see [Background Tasks and Notifications](#7.6).

Sources: [src/kimi_cli/session.py:106-201](), [src/kimi_cli/soul/context.py:20-162](), [src/kimi_cli/utils/export.py:84-160]()

---

# Page: Session Lifecycle

# Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/metadata.py](src/kimi_cli/metadata.py)
- [src/kimi_cli/session.py](src/kimi_cli/session.py)
- [src/kimi_cli/session_state.py](src/kimi_cli/session_state.py)
- [src/kimi_cli/soul/context.py](src/kimi_cli/soul/context.py)
- [src/kimi_cli/ui/shell/session_picker.py](src/kimi_cli/ui/shell/session_picker.py)
- [src/kimi_cli/utils/export.py](src/kimi_cli/utils/export.py)
- [src/kimi_cli/utils/string.py](src/kimi_cli/utils/string.py)
- [src/kimi_cli/web/store/sessions.py](src/kimi_cli/web/store/sessions.py)
- [tests/core/test_session.py](tests/core/test_session.py)

</details>



This page explains the lifecycle of a session in Kimi Code CLI, covering session creation, discovery, continuation, persistence mechanisms, the underlying directory structure, session state management, and the interactive `/sessions` command interface.

---

## What Is a Session

A session pairs a **working directory** with an isolated conversation history and execution state. Every session is identified by a unique UUID string [src/kimi_cli/session.py:27-28](). Multiple sessions can exist for the same working directory; the most-recently-used one is tracked in the global metadata file via `WorkDirMeta.last_session_id` [src/kimi_cli/metadata.py:30-31]().

The `Session` dataclass in [src/kimi_cli/session.py:22-47]() is the central entity. Its fields are categorized as follows:

| Field | Type | Role |
|---|---|---|
| `id` | `str` | UUID identifying the session [src/kimi_cli/session.py:27-28]() |
| `work_dir` | `KaosPath` | Canonical absolute path of the working directory [src/kimi_cli/session.py:29-30]() |
| `work_dir_meta` | `WorkDirMeta` | Metadata record that owns the sessions directory [src/kimi_cli/session.py:31-32]() |
| `context_file` | `Path` | Absolute path to `context.jsonl` (LLM message history) [src/kimi_cli/session.py:33-34]() |
| `wire_file` | `WireFile` | Wrapper around `wire.jsonl` (UI event log) [src/kimi_cli/session.py:35-36]() |
| `state` | `SessionState` | Persisted runtime state (approvals, plan mode, workspace scope) [src/kimi_cli/session.py:38-40]() |
| `title` | `str` | Human-readable title derived from input or manually set [src/kimi_cli/session.py:43-44]() |
| `updated_at` | `float` | Timestamp of the last update to the session [src/kimi_cli/session.py:45-46]() |

Sources: [src/kimi_cli/session.py:22-47](), [src/kimi_cli/metadata.py:21-40]()

---

## Directory Layout and Persistence

Sessions are stored under the Kimi share directory (typically `~/.kimi/`). The global registry of work directories lives in `kimi.json` (managed via `load_metadata`) [src/kimi_cli/metadata.py:17-18](), [src/kimi_cli/metadata.py:65-79](). Each working directory maps to a hashed subdirectory under `sessions/`.

### Session Directory Structure Diagram

```mermaid
graph TD
    ShareDir["~/.kimi/"] --> MetadataFile["kimi.json\nMetadata"]
    ShareDir --> SessionsRoot["sessions/"]
    SessionsRoot --> WorkDirSub["{path_md5}/\nWorkDirMeta.sessions_dir"]
    WorkDirSub --> SessionDir["{session_id}/\nSession.dir"]
    SessionDir --> ContextFile["context.jsonl\nContext"]
    SessionDir --> WireFile["wire.jsonl\nWireFile"]
    SessionDir --> StateFile["state.json\nSessionState"]
    SessionDir --> SubagentsDir["subagents/\nsubagents_dir"]
    WorkDirSub --> OtherSessions["(other session dirs...)"]
```

Sources: [src/kimi_cli/metadata.py:34-40](), [src/kimi_cli/session.py:49-60](), [src/kimi_cli/session.py:146-150]()

The directory name for a work directory is an MD5 hash of its absolute path. For remote environments, the protocol name is prepended: `{kaos}_{path_md5}` [src/kimi_cli/metadata.py:36-38]().

---

## Metadata and Session State Code Entities

The system uses `Metadata` to track known work directories and `SessionState` to track the internal state of a specific conversation [src/kimi_cli/metadata.py:43-63](), [src/kimi_cli/session_state.py:28-45](). `SessionState` is persisted in `state.json` via `save_session_state()` [src/kimi_cli/session_state.py:12-12](), [src/kimi_cli/session_state.py:130-132](). In the Web UI, these are unified into a `JointSession` model for API responses [src/kimi_cli/web/store/sessions.py:60-66]().

### Code Entity Relationships Diagram

```mermaid
classDiagram
    class Metadata {
        +work_dirs: list[WorkDirMeta]
        +get_work_dir_meta(path) WorkDirMeta
        +new_work_dir_meta(path) WorkDirMeta
    }
    class WorkDirMeta {
        +path: str
        +kaos: str
        +last_session_id: str|None
        +sessions_dir: Path
    }
    class Session {
        +id: str
        +work_dir: KaosPath
        +state: SessionState
        +create(work_dir) Session
        +find(work_dir, session_id) Session
        +list(work_dir) list[Session]
        +refresh()
        +save_state()
    }
    class SessionState {
        +custom_title: str|None
        +todos: list[TodoItemState]
        +archived: bool
        +additional_dirs: list[str]
    }
    Metadata "1" --> "*" WorkDirMeta
    Session "*" --> "1" WorkDirMeta
    Session "1" --> "1" SessionState
```

Sources: [src/kimi_cli/metadata.py:21-63](), [src/kimi_cli/session.py:22-47](), [src/kimi_cli/session_state.py:28-45](), [src/kimi_cli/web/store/sessions.py:60-66]()

---

## Session Lifecycle Operations

### Creating a Session — `Session.create`
The `Session.create` static method [src/kimi_cli/session.py:130-181]() handles the creation of a new session:

1. **Canonicalization**: The `work_dir` is converted to an absolute, canonical `KaosPath` [src/kimi_cli/session.py:136]().
2. **Metadata Lookup**: It loads the global `Metadata` and retrieves or creates a `WorkDirMeta` entry for the given `work_dir` [src/kimi_cli/session.py:139-142]().
3. **Directory Preparation**: A unique `session_id` (UUID) is generated if not provided, and a dedicated directory for the session is created under `WorkDirMeta.sessions_dir` [src/kimi_cli/session.py:144-147]().
4. **File Initialization**: `context.jsonl` and `wire.jsonl` files are created within the session directory [src/kimi_cli/session.py:150-175](). If `context.jsonl` already exists, it is truncated [src/kimi_cli/session.py:165]().
5. **Persistence**: The updated global `Metadata` is saved to disk [src/kimi_cli/session.py:168]().
6. **Session Object Creation**: A `Session` object is instantiated with the generated ID, `work_dir`, `WorkDirMeta`, file paths, and a default `SessionState` [src/kimi_cli/session.py:170-179]().
7. **Initial Refresh**: The `refresh()` method is called to set an initial title and `updated_at` timestamp [src/kimi_cli/session.py:180]().

Sources: [src/kimi_cli/session.py:130-181](), [src/kimi_cli/metadata.py:65-79]()

### Finding and Resuming — `Session.find` and `Session.continue_`
- **`Session.find`**: This static method [src/kimi_cli/session.py:184-211]() locates a specific session by its `work_dir` and `session_id`. It loads the `SessionState` from `state.json` and performs a legacy migration from `metadata.json` if necessary [src/kimi_cli/session_state.py:99-128]().
- **`Session.continue_`**: A convenience static method [src/kimi_cli/session.py:276-288]() that looks up the `last_session_id` for the current `work_dir` from `WorkDirMeta` and attempts to find and return that session. If no `last_session_id` is found, it returns `None` [src/kimi_cli/session.py:276-288]().

Sources: [src/kimi_cli/session.py:184-211](), [src/kimi_cli/session.py:276-288](), [src/kimi_cli/session_state.py:99-128]()

### Listing Sessions — `Session.list`
The `Session.list` static method [src/kimi_cli/session.py:214-262]() discovers and returns available sessions for a given `work_dir`.

1. **Metadata Loading**: Loads the global `Metadata` to find the `WorkDirMeta` for the specified `work_dir` [src/kimi_cli/session.py:216-218]().
2. **Session Directory Scan**: Iterates through subdirectories within `WorkDirMeta.sessions_dir` containing `context.jsonl` [src/kimi_cli/session.py:220-228]().
3. **Session Object Creation**: Constructs `Session` instances and loads `SessionState` [src/kimi_cli/session.py:230-244]().
4. **Filtering Empty Sessions**: Filters out empty sessions via `Session.is_empty()` [src/kimi_cli/session.py:62-82](), [src/kimi_cli/session.py:246-250]().
5. **Sorting**: Sorts remaining sessions by `updated_at` in descending order [src/kimi_cli/session.py:259]().

In the Web UI, listings are augmented by an auto-archive check for sessions older than `AUTO_ARCHIVE_DAYS` (15 days) [src/kimi_cli/web/store/sessions.py:38-40](), [src/kimi_cli/web/store/sessions.py:183-193]().

Sources: [src/kimi_cli/session.py:62-82](), [src/kimi_cli/session.py:214-262](), [src/kimi_cli/web/store/sessions.py:38-40](), [src/kimi_cli/web/store/sessions.py:183-193]()

### Refreshing Metadata — `Session.refresh`
The `Session.refresh` asynchronous method [src/kimi_cli/session.py:106-128]() updates `title` and `updated_at`:
1. **`updated_at`**: Set to the mtime of `context.jsonl` or `0.0` [src/kimi_cli/session.py:107-108]().
2. **`title` Determination**: Uses `SessionState.custom_title` if present [src/kimi_cli/session.py:110-112](); otherwise scans `wire.jsonl` for the first `TurnBegin` event and extracts shortened text [src/kimi_cli/session.py:115-122](), [src/kimi_cli/utils/string.py:10-26](). Defaults to `"Untitled"` [src/kimi_cli/session.py:107]().

Sources: [src/kimi_cli/session.py:106-128](), [src/kimi_cli/utils/string.py:10-26]()

---

## Session State Transitions

### Session State Transitions Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: "Session.create()"
    Created --> Active: "First User Prompt"
    Active --> Active: "TurnBegin / TurnEnd"
    Active --> Suspended: "CLI Exit"
    Suspended --> Active: "Session.continue_()"
    Active --> Archived: "archive_session (Web API)"
    Archived --> Active: "unarchive_session"
    Active --> Deleted: "Session.delete()"
    Deleted --> [*]
```

Sources: [src/kimi_cli/session.py:62-104](), [src/kimi_cli/session.py:130-181](), [src/kimi_cli/web/store/sessions.py:183-193]()

---

## Integration with Runtime and Context

The `KimiCLI` execution layer consumes a `Session` to set up the agent environment.

1. **Initialization**: `KimiCLI.create()` receives a `Session` object.
2. **Runtime Binding**: The session is injected into the `Runtime`.
3. **Context Restoration**: The `Context` object initializes with `session.context_file` [src/kimi_cli/soul/context.py:21-22]() and loads history via `Context.restore()` [src/kimi_cli/soul/context.py:30-65]().

### Startup Sequence Diagram

```mermaid
sequenceDiagram
    participant CLI as "CLI Entry"
    participant S as "Session"
    participant APP as "KimiCLI"
    participant R as "Runtime"
    participant C as "Context"

    CLI->>S: "Session.continue_() or Session.create()"
    S-->>CLI: "Session Instance"
    CLI->>APP: "KimiCLI.create(session)"
    APP->>R: "Runtime.create(session)"
    R->>C: "Context(session.context_file)"
    C->>C: "Context.restore()"
    APP-->>CLI: "KimiCLI Instance"
```

Sources: [src/kimi_cli/session.py:130-181](), [src/kimi_cli/soul/context.py:20-65]()

---

## Interactive Session Management and the `/sessions` Command

Users manage sessions via CLI flags or interactive slash commands.

### CLI Flags
- `--continue` (`-C`): Resumes the last session for the current working directory.
- `--session [ID]` (`-S`): Resumes a specific session or opens the interactive picker if ID is omitted.

### Slash Commands and Picker
- `/sessions`: Opens an interactive session picker (`SessionPickerApp`) in the terminal [src/kimi_cli/ui/shell/session_picker.py:40-48](). Users can toggle between the current directory sessions and all known sessions using `Ctrl+A` [src/kimi_cli/ui/shell/session_picker.py:171-175]().
- `/new`: Creates a new session and switches to it immediately.
- `/title <text>`: Manually sets the session title, updating `SessionState.custom_title` [src/kimi_cli/session_state.py:32]() and persisting via `Session.save_state()` [src/kimi_cli/session.py:84-97]().
- `/undo`: Rolls back to a previous turn via `Context.revert_to()` [src/kimi_cli/soul/context.py:135-176]().
- `/fork`: Duplicates the current session history.
- `/export`: Exports session history to Markdown [src/kimi_cli/utils/export.py:1-10]().

Sources: [src/kimi_cli/session.py:84-97](), [src/kimi_cli/session_state.py:32-42](), [src/kimi_cli/ui/shell/session_picker.py:40-48](), [src/kimi_cli/ui/shell/session_picker.py:171-175](), [src/kimi_cli/soul/context.py:135-176](), [src/kimi_cli/utils/export.py:1-10]()

---

# Page: Context Persistence

# Context Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/metadata.py](src/kimi_cli/metadata.py)
- [src/kimi_cli/notifications/store.py](src/kimi_cli/notifications/store.py)
- [src/kimi_cli/session.py](src/kimi_cli/session.py)
- [src/kimi_cli/soul/context.py](src/kimi_cli/soul/context.py)
- [src/kimi_cli/subagents/store.py](src/kimi_cli/subagents/store.py)
- [src/kimi_cli/utils/export.py](src/kimi_cli/utils/export.py)
- [src/kimi_cli/utils/string.py](src/kimi_cli/utils/string.py)
- [src/kimi_cli/web/store/sessions.py](src/kimi_cli/web/store/sessions.py)
- [tests/background/test_store.py](tests/background/test_store.py)
- [tests/core/test_context.py](tests/core/test_context.py)
- [tests/core/test_subagent_store.py](tests/core/test_subagent_store.py)
- [tests/notifications/test_notification_manager.py](tests/notifications/test_notification_manager.py)

</details>



Context persistence manages the storage, retrieval, and life-cycle synchronization of conversation history, wire protocol events, and session state to disk. This subsystem enables session continuity across CLI invocations and web backend restarts, supporting features like time travel via checkpoints and system prompt freezing.

For information about session lifecycles, see [7.1 Session Lifecycle](). For compaction strategies, see [7.3 Context Compaction](). For background tasks and checkpoints, see [7.4 D-Mail and Context Checkpoints]().

Sources: [src/kimi_cli/session.py:22-47](), [src/kimi_cli/soul/context.py:20-29]()

## File System Layout and Metadata

Each session stores its context and associated metadata in a dedicated directory structure under the global share directory (`~/.kimi/sessions/`) [src/kimi_cli/metadata.py:17-40](), [src/kimi_cli/session.py:49-53]().

- **`context.jsonl`**: Stores conversation message history and system control records as JSON lines [src/kimi_cli/session.py:33-34](), [src/kimi_cli/soul/context.py:21-22]().
- **`wire.jsonl`**: Logs wire protocol event streams managed by `WireFile` [src/kimi_cli/session.py:35-36](), [src/kimi_cli/wire/file.py:1-40]().
- **`state.json`**: Persists `SessionState` fields such as approval settings, workspace scope, and custom titles [src/kimi_cli/session.py:39-40](), [src/kimi_cli/session_state.py:12-35]().

```mermaid
graph TB
    ShareDir["get_share_dir()"] --> SessionsDir["sessions"]
    SessionsDir --> WorkDirHash["workdir_hash"]
    WorkDirHash --> SessionDir["session_id"]
    
    SessionDir --> ContextFile["context.jsonl"]
    SessionDir --> WireFile["wire.jsonl"]
    SessionDir --> StateFile["state.json"]
    SessionDir --> SubagentsDir["subagents"]

    subgraph "Code Entities"
        WorkDirMeta["WorkDirMeta.sessions_dir"]
        ContextClass["Context._file_backend"]
        MetadataClass["Metadata.work_dirs"]
        SessionClass["Session.dir"]
    end

    WorkDirHash -.-> WorkDirMeta
    ContextFile -.-> ContextClass
    WorkDirHash -.-> MetadataClass
    SessionDir -.-> SessionClass
```
Sources: [src/kimi_cli/metadata.py:17-40](), [src/kimi_cli/soul/context.py:20-22](), [src/kimi_cli/session.py:49-53]()

Work directory metadata is tracked via `WorkDirMeta` and serialized into `kimi.json` via `Metadata` [src/kimi_cli/metadata.py:21-64]().

Sources: [src/kimi_cli/metadata.py:17-79](), [src/kimi_cli/session.py:22-54]()

## Context File Format (`context.jsonl`)

The `context.jsonl` file utilizes JSON Lines format where each line represents an independent JSON record parsed by `Context._parse_context_line()` [src/kimi_cli/soul/context.py:43-53]().

### Record Types

1. **Standard Messages**: Conforming to `kosong.message.Message`, storing user, assistant, or tool interactions with roles (`user`, `assistant`, `tool`, `system`) and structured `ContentPart` lists [src/kimi_cli/soul/context.py:11-12](), [src/kimi_cli/soul/context.py:49-53]().
2. **System Control Records**: Prefixed with an underscore in the `role` field:
   - `_system_prompt`: Stores the frozen system prompt string in `content` [src/kimi_cli/soul/context.py:99-99]().
   - `_usage`: Records token count metadata (`token_count`) [src/kimi_cli/soul/context.py:214-214]().
   - `_checkpoint`: Records checkpoint IDs (`id`) for time travel operations [src/kimi_cli/soul/context.py:129-129]().

Sources: [src/kimi_cli/soul/context.py:43-65](), [src/kimi_cli/soul/context.py:99-130]()

## System Prompt Freezing Mechanism

To ensure prompt stability across session resumes and prevent template modifications from altering historical behavior, `Context` freezes the system prompt as the initial record in `context.jsonl` [src/kimi_cli/soul/context.py:91-122]().

When `Context.write_system_prompt()` is called, if the context file already contains history (such as legacy sessions), the prompt record is prepended atomically using a temporary file (`.tmp`) and replaced via `tmp_path.replace()` without loading the entire history into memory [src/kimi_cli/soul/context.py:101-119]().

Sources: [src/kimi_cli/soul/context.py:91-122]()

## Context Restoration and Initialization

`Context.restore()` reads `context.jsonl`, populating `Context._history`, `Context._token_count`, and `Context._system_prompt` [src/kimi_cli/soul/context.py:30-65]().

```mermaid
sequenceDiagram
    participant S as Session
    participant C as Context
    participant F as context.jsonl
    
    S->>C: restore()
    C->>F: Open for reading aiofiles
    loop line in file
        C->>C: _parse_context_line()
        C->>C: _apply_context_record()
        alt role == "_system_prompt"
            C->>C: Set _system_prompt
        else role == "_usage"
            C->>C: Set _token_count
        else role == "_checkpoint"
            C->>C: Set _next_checkpoint_id
        else Standard Message
            C->>C: Append to _history
        end
    end
    C-->>S: Return True
```
Sources: [src/kimi_cli/soul/context.py:30-65]()

## Wire Event Persistence (`wire.jsonl`)

The `wire.jsonl` log records high-level `Wire` protocol events via `WireFile` [src/kimi_cli/session.py:35-36](), [src/kimi_cli/wire/file.py:1-40](). These events drive UI synchronization, event broadcasting, and session title derivation [src/kimi_cli/session.py:115-122]().

`Session.refresh()` parses `wire.jsonl` to locate the first `TurnBegin` event, extracting user input to generate or update session titles [src/kimi_cli/session.py:115-122]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIn["User Input: Fix parsing bug"]
        AgentThought["Assistant Thought Stream"]
    end

    subgraph "Code Entity Space"
        Soul["KimiSoul"]
        Wire["WireServer"]
        WireFile["WireFile"]
        Session["Session.refresh()"]
    end

    UserIn --> Soul
    Soul --> Wire
    AgentThought --> Wire
    Wire --> WireFile
    WireFile --> Session
```
Sources: [src/kimi_cli/session.py:115-128](), [src/kimi_cli/wire/file.py:1-40]()

## State Persistence and Atomic Writes

Session configuration and runtime state (`SessionState`) are managed independently from message history in `state.json` [src/kimi_cli/session.py:39-40](), [src/kimi_cli/session_state.py:12-35]().

- **Atomic JSON Writes**: Persistence functions utilize `atomic_json_write()` from `kimi_cli.utils.io` to write temporary files and rename them atomically, preventing partial writes during system crashes [src/kimi_cli/metadata.py:13-13](), [src/kimi_cli/metadata.py:76-79]().
- **Concurrency Safety**: `Session.save_state()` reloads externally mutable fields from disk before saving to prevent web API race conditions [src/kimi_cli/session.py:84-98]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UIState["User Settings / Plan Mode Toggle"]
    end

    subgraph "Code Entity Space"
        State["SessionState"]
        Save["save_session_state()"]
        Atomic["atomic_json_write()"]
        Disk["state.json"]
    end

    UIState --> State
    State --> Save
    Save --> Atomic
    Atomic --> Disk
```
Sources: [src/kimi_cli/session.py:84-98](), [src/kimi_cli/session_state.py:12-64](), [src/kimi_cli/metadata.py:76-79]()

## Checkpointing and Reversion

`Context` supports point-in-time reversion for undo/redo and time-travel operations [src/kimi_cli/soul/context.py:123-195]().

1. **`checkpoint(add_user_message)`**: Increments `_next_checkpoint_id` and appends a `_checkpoint` record to `context.jsonl` [src/kimi_cli/soul/context.py:123-134]().
2. **`revert_to(checkpoint_id)`**: Rotates the existing context file via `next_available_rotation()`, creates a new `context.jsonl`, and replays records up to the target `checkpoint_id` [src/kimi_cli/soul/context.py:135-195]().

Sources: [src/kimi_cli/soul/context.py:123-195]()

---

# Page: Context Compaction

# Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kosong/src/kosong/__main__.py](packages/kosong/src/kosong/__main__.py)
- [packages/kosong/src/kosong/chat_provider/chaos.py](packages/kosong/src/kosong/chat_provider/chaos.py)
- [src/kimi_cli/soul/btw.py](src/kimi_cli/soul/btw.py)
- [src/kimi_cli/soul/compaction.py](src/kimi_cli/soul/compaction.py)
- [tests/ui_and_conv/test_btw.py](tests/ui_and_conv/test_btw.py)

</details>



This page documents the context compaction subsystem in Kimi Code CLI (`[src/kimi_cli/soul/compaction.py]()`), which prevents conversation history from exceeding model token limits by intelligently summarizing older messages while preserving essential recent context.

For information about session persistence and context files, see **7.2 Context Persistence**. For the D-Mail time travel system that uses context checkpoints, see **7.4 D-Mail and Context Checkpoints**.

---

## 1. Overview & Architecture

The compaction system monitors conversation token usage and shrinks history when it grows too large. The core abstraction is the `Compaction` protocol defined in `[src/kimi_cli/soul/compaction.py:79-101]()`. The default production implementation is `SimpleCompaction` (`[src/kimi_cli/soul/compaction.py:110-149]()`), which is instantiated within the agent soul.

Diagram: Compaction Flow Architecture

```mermaid
graph TB
    subgraph "Natural Language & Trigger Space"
        A["Token Count Threshold Reached\nOR User types '/compact'"]
    end

    subgraph "Code Entity Space"
        B["should_auto_compact()\n[src/kimi_cli/soul/compaction.py:60-77]"]
        C["SimpleCompaction.compact()\n[src/kimi_cli/soul/compaction.py:114-148]"]
        D["SimpleCompaction.prepare()\n[src/kimi_cli/soul/compaction.py:154-185]"]
        E["kosong.step()\n[packages/kosong/src/kosong/]"]
        F["CompactionResult\n[src/kimi_cli/soul/compaction.py:21-25]"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: `[src/kimi_cli/soul/compaction.py:60-149]`, `[src/kimi_cli/soul/compaction.py:154-185]()`

---

## 2. Automatic Compaction Triggers

Auto-compaction is evaluated by `should_auto_compact()` (`[src/kimi_cli/soul/compaction.py:60-77]()`). It returns `True` when either of two conditions is met (whichever triggers first):

1. **Ratio-based**: `token_count >= max_context_size * trigger_ratio` (`[src/kimi_cli/soul/compaction.py:74]()`).
2. **Reserved-based**: `token_count + reserved_context_size >= max_context_size` (`[src/kimi_cli/soul/compaction.py:75]()`).

Sources: `[src/kimi_cli/soul/compaction.py:60-77]()`

---

## 3. The `/compact` Command and Custom Instructions

Users can manually invoke compaction using the `/compact` slash command. It accepts an optional `custom_instruction` argument, enabling users to guide the focus of the summary (e.g., `/compact "focus on database migration steps"`).

When provided, the custom instruction is processed during compaction preparation (`[src/kimi_cli/soul/compaction.py:119]`, `[src/kimi_cli/soul/compaction.py:154-156]()`) to influence how older messages are aggregated before being passed to the summarization LLM call.

Sources: `[src/kimi_cli/soul/compaction.py:114-120]`, `[src/kimi_cli/soul/compaction.py:154-156]()`

---

## 4. `SimpleCompaction` Implementation

`SimpleCompaction` (`[src/kimi_cli/soul/compaction.py:110-149]()`) implements a tail-preservation strategy. It divides the message history into older messages to be summarized and recent messages to keep intact.

### Two-Phase Execution

1. **Phase 1: `prepare()`** (`[src/kimi_cli/soul/compaction.py:154-185]()`)
   - **`to_compact`**: All messages preceding the last `max_preserved_messages` (default: 2) user/assistant turns (`[src/kimi_cli/soul/compaction.py:111-112]`, `[src/kimi_cli/soul/compaction.py:163-168]()`). These are formatted into text message parts with role headers (`## Message N\nRole: ...`) (`[src/kimi_cli/soul/compaction.py:182-185]()`).
   - **`to_preserve`**: The most recent tail messages kept verbatim (`[src/kimi_cli/soul/compaction.py:174]()`).

2. **Phase 2: `compact()`** (`[src/kimi_cli/soul/compaction.py:114-148]()`)
   - Invokes `kosong.step()` using `llm.chat_provider` (`[src/kimi_cli/soul/compaction.py:126-131]()`).
   - Uses a fixed system prompt: `"You are a helpful assistant that compacts conversation context."` (`[src/kimi_cli/soul/compaction.py:17]()`) with an `EmptyToolset` (`[src/kimi_cli/soul/compaction.py:129]()`).
   - Drops any `ThinkPart` components from the summary response (`[src/kimi_cli/soul/compaction.py:143]()`).
   - Prepends a compaction header message (`"Previous context has been compacted. Here is the compaction output:"`) (`[src/kimi_cli/soul/compaction.py:18]`, `[src/kimi_cli/soul/compaction.py:139-144]()`), followed by the preserved tail messages (`[src/kimi_cli/soul/compaction.py:145]()`).

Diagram: Message Transformation Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        H1["Old User Question"]
        H2["Old Tool Result"]
        H3["Recent Turns"]
    end

    subgraph "Code Entity Space"
        M_OLD["Message(role='user')"]
        M_TOOL["Message(role='tool')"]
        M_REC["Message(role='assistant')"]
        
        SC["SimpleCompaction.prepare()\n[src/kimi_cli/soul/compaction.py:154-185]"]
        KS["kosong.step()\n[packages/kosong/src/kosong/]"]
        CR["CompactionResult\n[src/kimi_cli/soul/compaction.py:21-25]"]
    end

    H1 --> M_OLD
    H2 --> M_TOOL
    H3 --> M_REC
    
    M_OLD & M_TOOL --"to_compact"--> SC
    M_REC --"to_preserve"--> SC
    
    SC --"compact_message"--> KS
    KS --"result.message"--> CR
    SC --"to_preserve"--> CR
```

Sources: `[src/kimi_cli/soul/compaction.py:110-185]()`

---

## 5. Token Estimation

`CompactionResult` (`[src/kimi_cli/soul/compaction.py:21-25]()`) exposes an `estimated_token_count` property (`[src/kimi_cli/soul/compaction.py:27-45]()`) to update token tracking before the next LLM request:

- **Hybrid Estimation**: If LLM `usage` stats are returned from the compaction step, `usage.output` provides the exact token count of the generated summary, while preserved messages are estimated using character-length heuristics (`[src/kimi_cli/soul/compaction.py:40-43]()`).
- **Heuristic Estimation**: If no LLM call was executed, all messages are estimated via `estimate_text_tokens()` (`[src/kimi_cli/soul/compaction.py:48-57]()`), which calculates `total_chars // 4` (assuming ~4 characters per token for English text) (`[src/kimi_cli/soul/compaction.py:55-57]()`). Only `TextPart` elements are evaluated (`[src/kimi_cli/soul/compaction.py:52-54]()`).

Sources: `[src/kimi_cli/soul/compaction.py:21-57]()`

---

# Page: D-Mail and Context Checkpoints

# D-Mail and Context Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/okabe/agent.yaml](src/kimi_cli/agents/okabe/agent.yaml)
- [src/kimi_cli/tools/dmail/__init__.py](src/kimi_cli/tools/dmail/__init__.py)
- [src/kimi_cli/tools/dmail/dmail.md](src/kimi_cli/tools/dmail/dmail.md)
- [src/kimi_cli/tools/file/glob.md](src/kimi_cli/tools/file/glob.md)
- [src/kimi_cli/tools/file/glob.py](src/kimi_cli/tools/file/glob.py)
- [src/kimi_cli/tools/file/read.md](src/kimi_cli/tools/file/read.md)
- [src/kimi_cli/tools/file/read.py](src/kimi_cli/tools/file/read.py)
- [src/kimi_cli/tools/file/replace.md](src/kimi_cli/tools/file/replace.md)
- [src/kimi_cli/tools/file/replace.py](src/kimi_cli/tools/file/replace.py)
- [src/kimi_cli/tools/file/write.py](src/kimi_cli/tools/file/write.py)

</details>



This document explains the checkpoint and time-travel system that enables the agent to revert conversation state and inject new information at past points in the conversation history. For general session persistence, see [7.1. Session Lifecycle]() and [7.2. Context Persistence](). For context compaction strategies, see [7.3. Context Compaction]().

---

## Overview

Kimi Code CLI implements a checkpoint-based time-travel system that allows the agent to "send messages to its past self" by reverting to earlier conversation states and continuing with new context. This system consists of two primary components:

1.  **Context Checkpoints**: Automatic snapshots of conversation state created via `Context.checkpoint()` [src/kimi_cli/soul/context.py:103-113]() at each agent step.
2.  **D-Mail (Time Travel Mail)**: A mechanism managed by `DenwaRenji` [src/kimi_cli/soul/denwarenji.py:1-30]() for triggering reversion to a checkpoint and injecting new information, named after the device in *Steins;Gate*. [src/kimi_cli/soul/kimisoul.py:680-703]()

The primary use case is enabling the agent to proactively manage its context window. By sending a D-Mail via `SendDMail` [src/kimi_cli/tools/dmail/__init__.py:12-38](), the agent can "fold" many irrelevant messages (like large file reads, failed search attempts, or debugging struggles) into a single concise summary message at an earlier point in time. [src/kimi_cli/tools/dmail/dmail.md:1-17]()

Sources: [src/kimi_cli/soul/context.py:103-113](), [src/kimi_cli/soul/kimisoul.py:680-703](), [src/kimi_cli/tools/dmail/dmail.md:1-17](), [src/kimi_cli/tools/dmail/__init__.py:12-38]()

---

## Context Checkpoint System

### Checkpoint Creation and Storage

Checkpoints are created automatically at the beginning of each agent step before any LLM interaction occurs in `KimiSoul._step()`. Each checkpoint is assigned a sequential integer ID tracked by the `Context` class. [src/kimi_cli/soul/context.py:21-23]()

Title: Checkpoint Systems Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A[""Time Travel Checkpoint""] --> B[""Conversation Reversion""]
    end

    subgraph "CodeEntitySpace"
    C["Context.checkpoint() [src/kimi_cli/soul/context.py:103]"] --> D["Context.revert_to() [src/kimi_cli/soul/context.py:115]"]
    end

    A -. "maps to" .-> C
    B -. "maps to" .-> D
```

**Sources**: [src/kimi_cli/soul/context.py:21-23](), [src/kimi_cli/soul/context.py:103-113](), [src/kimi_cli/soul/context.py:115-170]()

### Checkpoint Record Format

Checkpoints are persisted to `context.jsonl` as special records with role `_checkpoint`. [src/kimi_cli/soul/context.py:48-50]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `role` | `"_checkpoint"` | Special marker to distinguish from conversation messages |
| `id` | `int` | Sequential checkpoint identifier (`0`, `1`, `2`, ...) |

Example checkpoint record:
```json
{"role": "_checkpoint", "id": 3}
```

The `Context` class tracks `_next_checkpoint_id` internally. When restoring from disk, it scans all `_checkpoint` records and sets `_next_checkpoint_id` to the highest ID plus one. [src/kimi_cli/soul/context.py:48-50]()

Sources: [src/kimi_cli/soul/context.py:21-23](), [src/kimi_cli/soul/context.py:48-50]()

### Checkpoint Reversion Mechanism

The `Context.revert_to(checkpoint_id)` method reverts conversation history to a specified checkpoint by rewriting the backend file and clearing subsequent history. [src/kimi_cli/soul/context.py:115-170]()

#### Reversion Logic Flow
Title: Context Reversion Sequence
```mermaid
sequenceDiagram
    participant Agent as "KimiSoul._agent_loop [src/kimi_cli/soul/kimisoul.py]"
    participant Context as "Context [src/kimi_cli/soul/context.py]"
    participant FS as "File System (KaosPath)"
    
    Agent->>Context: "revert_to(checkpoint_id=2)"
    Context->>FS: "Rotate context.jsonl to context.jsonl.N"
    Context->>FS: "Create new empty context.jsonl"
    
    loop For each line in rotated file
        Context->>FS: "Read line"
        Note over Context: "Stop if line is checkpoint_id=2"
        Context->>Context: "Update in-memory _history & _token_count"
        Context->>FS: "Write line to new context.jsonl"
    end
    
    Context-->>Agent: "Reversion complete"
```

**Key behaviors**:
1.  **File rotation**: The original `context.jsonl` is renamed using a rotation suffix to prevent data loss. [src/kimi_cli/soul/context.py:135-142]()
2.  **Selective rebuild**: Only records up to (but not including) the target checkpoint are copied to the new file. [src/kimi_cli/soul/context.py:153-170]()
3.  **State synchronization**: Internal `_history`, `_token_count`, and `_next_checkpoint_id` are reset and rebuilt from the filtered records. [src/kimi_cli/soul/context.py:145-148]()

Sources: [src/kimi_cli/soul/context.py:115-170]()

---

## D-Mail and the BackToTheFuture Exception

### Concept and Terminology

D-Mail (short for "DeLorean Mail") is a mechanism that allows the agent to send messages to past checkpoints. [src/kimi_cli/tools/dmail/dmail.md:1-3]()

The name `denwa_renji` (Phone Microwave) is used for the `DenwaRenji` manager within the `Runtime` and `KimiSoul`. [src/kimi_cli/soul/kimisoul.py:176]() The `SendDMail` tool is a `CallableTool2` that accepts a `DMail` Pydantic model. [src/kimi_cli/tools/dmail/__init__.py:12-15]()

Sources: [src/kimi_cli/soul/kimisoul.py:176](), [src/kimi_cli/soul/kimisoul.py:680-703](), [src/kimi_cli/tools/dmail/__init__.py:12-15]()

### The BackToTheFuture Exception

D-Mail execution relies on the control-flow exception `BackToTheFuture`. [src/kimi_cli/soul/kimisoul.py:44]()

*   **Raised by**: `KimiSoul._step()` if `denwa_renji.fetch_pending_dmail()` returns a message after tool execution. [src/kimi_cli/soul/kimisoul.py:681-683]()
*   **Caught by**: `KimiSoul._agent_loop()` to trigger the reversion and injection process. [src/kimi_cli/soul/kimisoul.py:594-600]()

#### Exception-Driven Control Flow
Title: BackToTheFuture Exception Flow
```mermaid
graph TB
    subgraph "Step Execution [src/kimi_cli/soul/kimisoul.py:_step]"
        RunTools[""Execute Tools""]
        FetchDMail[""denwa_renji.fetch_pending_dmail()""]
        HasDMail{""D-Mail?""}
        RaiseBTTF[""raise BackToTheFuture""]
    end
    
    RunTools --> FetchDMail
    FetchDMail --> HasDMail
    HasDMail -->|Yes| RaiseBTTF
    
    subgraph "Loop Handler [src/kimi_cli/soul/kimisoul.py:_agent_loop]"
        CatchBTTF[""except BackToTheFuture as bttf""]
        Revert[""Context.revert_to(bttf.checkpoint_id)""]
        Checkpoint[""Context.checkpoint(add_user_message=True)""]
        Append[""Context.append_message(bttf.messages)""]
        Restart[""Continue _agent_loop""]
    end
    
    RaiseBTTF -. "bubbles up" .-> CatchBTTF
    CatchBTTF --> Revert
    Revert --> Checkpoint
    Checkpoint --> Append
    Append --> Restart
```

Sources: [src/kimi_cli/soul/kimisoul.py:44](), [src/kimi_cli/soul/kimisoul.py:594-600](), [src/kimi_cli/soul/kimisoul.py:681-683]()

---

## Integration with Agent Loop

### Step-by-Step Time Travel Flow

Title: D-Mail Time Travel Sequence
```mermaid
sequenceDiagram
    participant K as "KimiSoul [src/kimi_cli/soul/kimisoul.py]"
    participant DR as "DenwaRenji [src/kimi_cli/soul/denwarenji.py]"
    participant C as "Context [src/kimi_cli/soul/context.py]"
    
    K->>C: "checkpoint() [id=5]"
    K->>K: "LLM generates SendDMail(checkpoint_id=2, message='...')"
    K->>DR: "fetch_pending_dmail()"
    DR-->>K: "DMail Object"
    K->>K: "raise BackToTheFuture(2, messages)"
    Note over K: "Exception caught in _agent_loop"
    K->>C: "revert_to(2)"
    Note over C: "context.jsonl rotated and rewritten"
    K->>C: "checkpoint(add_user_message=True) [id=2]"
    K->>C: "append_message(injected_dmail)"
    K->>K: "Continue next step in loop"
```

**Edge Cases and Tool Rejection**: If a tool call in a step is rejected (e.g., via validation failure or approval denial), any pending D-Mail is discarded to prevent accidental time travel from a denied action. [src/kimi_cli/soul/kimisoul.py:674-677]()

Sources: [src/kimi_cli/soul/kimisoul.py:594-600](), [src/kimi_cli/soul/kimisoul.py:674-677](), [src/kimi_cli/soul/kimisoul.py:680-703]()

---

## Use Cases and Background Task Result Injection

The `SendDMail` tool is primarily used for context pruning. Common scenarios defined in [src/kimi_cli/tools/dmail/dmail.md:5-12]() include:

| Scenario | Action | Benefit |
| :--- | :--- | :--- |
| **Large File Read** | Revert to before `ReadFile` and summarize relevant parts. | Removes hundreds of lines of irrelevant file content. [src/kimi_cli/tools/file/read.py:16]() |
| **Extensive Web Search** | Revert to before `SearchWeb` and provide only the key findings. | Collapses multiple tool-result cycles into one summary. |
| **Debugging Struggles** | Revert to before the bug and provide the final fix. | Removes failed attempts and error traces from history. |
| **Background Task Result Injection** | Revert to a pre-task checkpoint and inject finished background task outputs. | Keeps context clean while retaining asynchronous computation results. |

Sources: [src/kimi_cli/tools/dmail/dmail.md:5-12](), [src/kimi_cli/tools/file/read.py:16-46]()

---

## Code Entity Reference

### Key Classes and Methods

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `Context` | [src/kimi_cli/soul/context.py:16]() | Handles history persistence, token counting, and reversion logic. |
| `KimiSoul` | [src/kimi_cli/soul/kimisoul.py:158]() | Orchestrates the agent loop and catches time-travel exceptions. |
| `BackToTheFuture` | [src/kimi_cli/soul/kimisoul.py:44]() | Exception used to break the standard loop for reversion. |
| `SendDMail` | [src/kimi_cli/tools/dmail/__init__.py:12]() | Tool implementation that triggers the `DenwaRenji` state change. |
| `DenwaRenji` | [src/kimi_cli/soul/denwarenji.py:10]() | The core logic for handling pending D-Mail state. |

Sources: [src/kimi_cli/soul/context.py:16](), [src/kimi_cli/soul/kimisoul.py:44](), [src/kimi_cli/soul/kimisoul.py:158](), [src/kimi_cli/tools/dmail/__init__.py:12](), [src/kimi_cli/soul/denwarenji.py:10]()

---

# Page: Session Export and Import

# Session Export and Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/kimi-vis.md](docs/en/reference/kimi-vis.md)
- [docs/zh/reference/kimi-vis.md](docs/zh/reference/kimi-vis.md)
- [src/kimi_cli/cli/export.py](src/kimi_cli/cli/export.py)
- [src/kimi_cli/metadata.py](src/kimi_cli/metadata.py)
- [src/kimi_cli/session.py](src/kimi_cli/session.py)
- [src/kimi_cli/soul/context.py](src/kimi_cli/soul/context.py)
- [src/kimi_cli/utils/export.py](src/kimi_cli/utils/export.py)
- [src/kimi_cli/utils/string.py](src/kimi_cli/utils/string.py)
- [src/kimi_cli/vis/api/__init__.py](src/kimi_cli/vis/api/__init__.py)
- [src/kimi_cli/vis/api/sessions.py](src/kimi_cli/vis/api/sessions.py)
- [src/kimi_cli/vis/api/system.py](src/kimi_cli/vis/api/system.py)
- [src/kimi_cli/vis/app.py](src/kimi_cli/vis/app.py)
- [src/kimi_cli/web/store/sessions.py](src/kimi_cli/web/store/sessions.py)
- [tests/core/test_export_cli.py](tests/core/test_export_cli.py)
- [vis/src/App.tsx](vis/src/App.tsx)
- [vis/src/lib/api.ts](vis/src/lib/api.ts)
- [vis/vite.config.ts](vis/vite.config.ts)

</details>



Session export and import functionality allows users to save session conversation history to external files, package sessions into ZIP archives for offline distribution or visualizer analysis, load context from files or other sessions, and fork sessions.

For general session management and lifecycle operations, see **7.1 Session Lifecycle**. For session persistence mechanisms, see **7.2 Context Persistence**.

## Overview

The export and import system provides four primary capabilities:

-   **Markdown Export**: Serializes the current session's conversation history into a human-readable Markdown file via the `/export` command [src/kimi_cli/ui/shell/export_import.py:25-56]().
-   **ZIP Archive Export**: Packages a complete session directory (including `wire.jsonl`, `context.jsonl`, and `manifest.json`) into a ZIP file for portability and visualizer analysis [src/kimi_cli/cli/export.py:1-11]().
-   **Context Import**: Loads content from external files or other session IDs into the current active session via the `/import` command [src/kimi_cli/ui/shell/export_import.py:63-117]().
-   **Session Forking**: Creates a new session from an existing one, preserving history or rolling back to a specific turn via `/fork` or `/undo`.

Sources: [src/kimi_cli/ui/shell/export_import.py:25-117](), [src/kimi_cli/cli/export.py:1-11]()

## Export Architecture

### Markdown Export Flow
The interactive shell supports exporting the current conversation to Markdown. The logic transforms internal `Message` objects into a human-readable format, grouping them into logical "Turns" [src/kimi_cli/utils/export.py:145-160]() and extracting hints from tool calls to make the logs readable via functions defined in `src/kimi_cli/utils/export.py`.

Title: "MarkdownExportTransformationLogic"
```mermaid
graph TB
    subgraph "ExportLogicSpace" ["Export Logic Space"]
        ExportCmd["/export Command"]
        BuildMD["_format_turn_md()"]
        ToolHint["_extract_tool_call_hint()"]
        ContentFmt["_format_content_part_md()"]
        GroupTurns["_group_into_turns()"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        MSG["kosong.message.Message"]
        TPART["kimi_cli.wire.types.TextPart"]
        THPART["kimi_cli.wire.types.ThinkPart"]
        TCALL["kimi_cli.wire.types.ToolCall"]
    end

    ExportCmd -->|Triggers| GroupTurns
    GroupTurns -->|Organizes| MSG
    BuildMD -->|Iterates| MSG
    BuildMD -->|Uses| ToolHint
    ToolHint -->|Parses| TCALL
    BuildMD -->|Calls| ContentFmt
    ContentFmt -->|Matches| TPART
    ContentFmt -->|Matches| THPART
```
Sources: [src/kimi_cli/utils/export.py:84-117](), [src/kimi_cli/utils/export.py:145-161](), [src/kimi_cli/ui/shell/export_import.py:25-56]()

### ZIP Archive Export (`kimi export`)
The `kimi export` CLI command packages a session for use with the **Agent Tracing Visualizer** [docs/en/reference/kimi-vis.md:64-70]() or for bug reporting.

-   **Session Resolution**: If no ID is provided, it finds the last session in the current working directory using `Session.continue_` [src/kimi_cli/cli/export.py:39-43](). It searches the `sessions` root directory within the share directory if not found locally via `_find_session_by_id` [src/kimi_cli/cli/export.py:53-73]().
-   **Log Collection**: Relevant global logs from the `~/.kimi/logs` directory (within ±2 days of session activity) are bundled via `_collect_recent_log_files()` [src/kimi_cli/cli/export.py:130-152](). This is subject to a 100MB cap (`_MAX_LOG_BYTES`) to prevent oversized archives [src/kimi_cli/cli/export.py:28, 188-191]().
-   **Manifest Generation**: A `manifest.json` is created via `_build_manifest()` containing system diagnostics (OS, Python version, Kimi CLI version) and session activity timestamps extracted from `wire.jsonl` [src/kimi_cli/cli/export.py:197-215]().

Sources: [src/kimi_cli/cli/export.py:1-215](), [docs/en/reference/kimi-vis.md:64-70](), [tests/core/test_export_cli.py:92-115]()

## Import and Session Forking

### Import Logic
The `/import` command allows for context enrichment by pulling in data from external files or existing sessions. In the Web UI and Visualizer, imported sessions are stored in a dedicated directory (`~/.kimi/imported_sessions/`) and managed separately from active sessions [docs/en/reference/kimi-vis.md:71-76](). The `_get_imported_root()` function [src/kimi_cli/vis/api/sessions.py:49-51]() defines this directory.

Title: "SessionAndFileContextImportDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        U_CMD["User: /import path/to/file.md"]
        U_SID["User: /import session_uuid"]
        U_ZIP["User: Import ZIP via Visualizer UI"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        K_KAOS["kaos.path.KaosPath"]
        K_WIRE["kimi_cli.wire.file.WireFile"]
        K_SESSION["kimi_cli.session.Session"]
        K_IMP_DIR["_get_imported_root()"]
        K_META["kimi_cli.metadata.WorkDirMeta"]
        K_PERFORM_IMPORT["perform_import()"]
    end

    U_CMD -->|Resolves Path| K_KAOS
    U_SID -->|Locates Session| K_SESSION
    U_ZIP -->|Unpacks to| K_IMP_DIR
    K_SESSION -->|Metadata| K_META
    K_SESSION -->|Log Access| K_WIRE
    U_CMD --> K_PERFORM_IMPORT
    U_SID --> K_PERFORM_IMPORT
    K_PERFORM_IMPORT -->|Updates| K_SESSION
```
Sources: [src/kimi_cli/session.py:130-181](), [docs/en/reference/kimi-vis.md:71-76](), [src/kimi_cli/metadata.py:34-40](), [src/kimi_cli/ui/shell/export_import.py:63-117](), [src/kimi_cli/vis/api/sessions.py:49-51]()

-   **Supported Formats**: Supports Markdown, text, code, and configuration files. Binary files (PDF, images, archives) are not supported for direct `/import`.
-   **Context Enrichment**: Imported content is appended as reference information, allowing the AI to utilize historical data or external documentation to assist in the current conversation [src/kimi_cli/ui/shell/export_import.py:109-112]().

### Session Forking and Reversion
Forking allows a user to branch a conversation, either from the current state or a previous turn.

1.  **Full Fork (`/fork`)**: Copies the entire conversation history to a new session directory. The original session remains unchanged.
2.  **Undo Fork (`/undo`)**: An interactive selector shows historical turns. Selecting one forks a new session containing history *before* that turn and pre-fills the selected user message.
3.  **Checkpoint Reversion**: Using the `Context.revert_to(checkpoint_id)` method, the system can rotate the current `context.jsonl` and restore history up to a specific checkpoint [src/kimi_cli/soul/context.py:135-162]().
4.  **Title Persistence**: Forked sessions are identified in the session list. Manually set titles via `SessionState.custom_title` are preserved and prevent auto-generation from overwriting the branch identifier [src/kimi_cli/session.py:84-112]().

Sources: [src/kimi_cli/session.py:84-112](), [src/kimi_cli/soul/context.py:135-162]()

## Key Implementation Entities

| Entity | Role | Source |
| :--- | :--- | :--- |
| `kimi export` | CLI entry point (Typer app) for packaging session ZIPs and logs. | [src/kimi_cli/cli/export.py:30]() |
| `_format_turn_md` | Logic for generating human-readable Markdown summaries of conversation turns. | [src/kimi_cli/utils/export.py:163]() |
| `_collect_recent_log_files` | Logic for filtering and capping diagnostic logs for ZIP export. | [src/kimi_cli/cli/export.py:130]() |
| `_find_session_by_id` | Resolver for locating session directories across global work directory hashes. | [src/kimi_cli/cli/export.py:53]() |
| `_session_time_range` | Extracts activity boundaries from `wire.jsonl` using `parse_wire_file_line`. | [src/kimi_cli/cli/export.py:102]() |
| `manifest.json` | Metadata file included in ZIP exports for version and platform info. | [src/kimi_cli/cli/export.py:197]() |
| `Session.create` | Static method to initialize a new session directory and state. | [src/kimi_cli/session.py:130]() |
| `Session.save_state` | Persists metadata like `custom_title` to prevent concurrent overwrite. | [src/kimi_cli/session.py:84-97]() |
| `Context.revert_to` | Rotates the context file and truncates history to a specific checkpoint. | [src/kimi_cli/soul/context.py:135-162]() |
| `_get_imported_root` | Returns the base directory for storing imported sessions in the Visualizer. | [src/kimi_cli/vis/api/sessions.py:49]() |

Sources: [src/kimi_cli/cli/export.py:1-215](), [src/kimi_cli/session.py:1-181](), [src/kimi_cli/utils/export.py:1-170](), [src/kimi_cli/soul/context.py:135-162](), [src/kimi_cli/vis/api/sessions.py:49-51]()

---

# Page: Background Tasks and Notifications

# Background Tasks and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/background/agent_runner.py](src/kimi_cli/background/agent_runner.py)
- [src/kimi_cli/background/ids.py](src/kimi_cli/background/ids.py)
- [src/kimi_cli/background/manager.py](src/kimi_cli/background/manager.py)
- [src/kimi_cli/background/store.py](src/kimi_cli/background/store.py)
- [src/kimi_cli/hooks/engine.py](src/kimi_cli/hooks/engine.py)
- [src/kimi_cli/notifications/store.py](src/kimi_cli/notifications/store.py)
- [src/kimi_cli/subagents/runner.py](src/kimi_cli/subagents/runner.py)
- [src/kimi_cli/subagents/store.py](src/kimi_cli/subagents/store.py)
- [src/kimi_cli/tools/agent/__init__.py](src/kimi_cli/tools/agent/__init__.py)
- [tests/background/test_ids.py](tests/background/test_ids.py)
- [tests/background/test_manager.py](tests/background/test_manager.py)
- [tests/background/test_store.py](tests/background/test_store.py)
- [tests/core/test_background_agent_kill.py](tests/core/test_background_agent_kill.py)
- [tests/core/test_context.py](tests/core/test_context.py)
- [tests/core/test_prepare_soul.py](tests/core/test_prepare_soul.py)
- [tests/core/test_subagent_store.py](tests/core/test_subagent_store.py)
- [tests/notifications/test_notification_manager.py](tests/notifications/test_notification_manager.py)
- [tests/tools/test_agent_tool.py](tests/tools/test_agent_tool.py)

</details>



This page details the implementation of background tasks, worker processes, state storage, the notification system, and the `/task` browser interface within Kimi Code CLI.

## Background Task Management

The Kimi Code CLI supports running operations such as shell commands or subagent execution asynchronously in the background. This allows the main interactive session to remain responsive while long-running tasks execute independently.

The central component for managing background tasks is the `BackgroundTaskManager` class [src/kimi_cli/background/manager.py:36-44](). It is responsible for creating, tracking, and controlling background tasks within a session.

**Key Responsibilities:**
*   **Task Creation:** Initiates new background tasks such as `bash` commands or `agent` runs [src/kimi_cli/background/manager.py:150-180]().
*   **Worker Launching:** Spawns separate Python processes (`__background-task-worker`) to execute tasks, ensuring process isolation [src/kimi_cli/background/manager.py:135-148]().
*   **Status Tracking:** Monitors running task states and updates them in the `BackgroundTaskStore` [src/kimi_cli/background/manager.py:200-203]().
*   **Task Control & Termination:** Provides mechanisms to kill running tasks via `kill()` and track inter-process cancellation [tests/core/test_background_agent_kill.py:106-107]().
*   **Notification Integration:** Coordinates with the `NotificationManager` to alert users when tasks reach terminal states [src/kimi_cli/background/manager.py:42-42]().
*   **Concurrency Limits:** Enforces maximum running task thresholds set in configuration [src/kimi_cli/background/manager.py:164-165]().

Background tasks are restricted to local sessions and the root agent role [src/kimi_cli/background/manager.py:85-91]().

### Task Creation Flow: Natural Language to Code Entities

```mermaid
graph TD
    NaturalUser["User requests background shell command or task"] --> CodeToolCall["AgentTool.__call__()"]
    CodeToolCall --> CodeManager["BackgroundTaskManager.create_bash_task()"]
    CodeManager --> CodeStore["BackgroundTaskStore.create_task()"]
    CodeManager --> CodeLaunch["BackgroundTaskManager._launch_worker()"]
    CodeLaunch --> CodeSubprocess["subprocess.Popen()"]

    subgraph "Natural Language Space"
        NaturalUser
    end

    subgraph "Code Entity Space"
        CodeToolCall
        CodeManager
        CodeStore
        CodeLaunch
        CodeSubprocess
    end
```

Sources:
* [src/kimi_cli/background/manager.py:36-44]()
* [src/kimi_cli/background/manager.py:42-42]()
* [src/kimi_cli/background/manager.py:54-62]()
* [src/kimi_cli/background/manager.py:85-91]()
* [src/kimi_cli/background/manager.py:98-105]()
* [src/kimi_cli/background/manager.py:135-148]()
* [src/kimi_cli/background/manager.py:150-180]()
* [src/kimi_cli/background/manager.py:164-165]()
* [src/kimi_cli/background/manager.py:200-203]()
* [tests/core/test_background_agent_kill.py:106-107]()

## Task Types, IDs, and Store

Two primary background task kinds exist: `bash` and `agent` [src/kimi_cli/background/ids.py:10-13](). Each task is assigned a unique identifier generated by `generate_task_id()` [src/kimi_cli/background/ids.py:16-19](), validated against `_VALID_TASK_ID` [src/kimi_cli/background/store.py:22-22](), and prefixed appropriately.

### BackgroundTaskStore

The `BackgroundTaskStore` [src/kimi_cli/background/store.py:30-38]() handles persistence within the session directory under `tasks/<task_id>/`:

```
<session_dir>/tasks/
└── <task_id>/
    ├── spec.json       # TaskSpec: Immutable definition
    ├── runtime.json    # TaskRuntime: Mutable execution status, PID, exit code
    ├── control.json    # TaskControl: Inter-process control signals (stop, kill)
    ├── consumer.json   # TaskConsumerState: UI read cursor/offset
    └── output.log      # Raw text output stream
```

**Key Data Models:**
*   `TaskSpec` [src/kimi_cli/background/models.py:28-28](): Defines static parameters such as `id`, `kind`, `session_id`, `description`, `command`, `timeout_s`, and `tool_call_id`.
*   `TaskRuntime` [src/kimi_cli/background/models.py:28-28](): Tracks dynamic state including `status` (`created`, `starting`, `running`, `completed`, `failed`, `killed`), `worker_pid`, `exit_code`, and `finished_at`.
*   `TaskControl` [src/kimi_cli/background/models.py:28-28](): Communicates control intent to worker processes.
*   `TaskConsumerState` [src/kimi_cli/background/models.py:28-28](): Maintains pagination and read offsets for consumers.
*   `TaskView` [src/kimi_cli/background/models.py:28-28](): A composite view combining spec, runtime, control, and consumer state via `merged_view()` [src/kimi_cli/background/store.py:145-151]() and `list_views()` [src/kimi_cli/background/store.py:153-169](). Output chunks are read via `read_output()` [src/kimi_cli/background/store.py:171-200]().

Sources:
* [src/kimi_cli/background/ids.py:10-13]()
* [src/kimi_cli/background/ids.py:16-19]()
* [src/kimi_cli/background/store.py:22-22]()
* [src/kimi_cli/background/store.py:30-38]()
* [src/kimi_cli/background/store.py:145-200]()
* [src/kimi_cli/background/models.py:28-28]()

## Worker Processes and BackgroundAgentRunner

Background agent tasks are managed by `BackgroundAgentRunner` [src/kimi_cli/background/agent_runner.py:28-41]() executing inside worker processes or asynchronous background threads.

### Execution Flow and Lifecycle
1.  The `Agent` tool invokes `_run_in_background()` when `run_in_background=True` [src/kimi_cli/tools/agent/__init__.py:39-45](), [src/kimi_cli/tools/agent/__init__.py:163-164]().
2.  `BackgroundTaskManager` creates the task record and launches the worker [src/kimi_cli/background/manager.py:135-148](), [src/kimi_cli/background/manager.py:150-180]().
3.  `BackgroundAgentRunner` sets an approval source context (`background_agent`) via `set_current_approval_source()` [src/kimi_cli/background/agent_runner.py:57-64](), subscribes to approval runtime events, and executes `_run_core()` [src/kimi_cli/background/agent_runner.py:54-78]().
4.  Subagent souls are prepared via `prepare_soul()` [src/kimi_cli/background/agent_runner.py:156-160]() and executed with summary continuation handlers [src/kimi_cli/subagents/runner.py:142-173]().
5.  Timeouts, cancellations, and exceptions are caught, updating the task status to `failed`, `killed`, or `completed` [src/kimi_cli/background/agent_runner.py:79-114](). Strong references to running tasks are maintained in `_live_agent_tasks` until cleanup finishes to prevent garbage collection races [src/kimi_cli/background/agent_runner.py:115-132]().

### Background Agent Execution: Natural Language to Code Entities

```mermaid
graph TD
    NaturalPrompt["User requests background agent task via natural language prompt"] --> CodeAgentTool["AgentTool.__call__()"]
    CodeAgentTool --> CodeBgRun["AgentTool._run_in_background()"]
    CodeBgRun --> CodeManagerTask["BackgroundTaskManager.create_agent_task()"]
    CodeManagerTask --> CodeRunnerRun["BackgroundAgentRunner.run()"]
    CodeRunnerRun --> CodeCore["BackgroundAgentRunner._run_core()"]
    CodeCore --> CodePrep["prepare_soul()"]
    CodePrep --> CodeSummary["run_with_summary_continuation()"]
    CodeSummary --> CodeSoulChecked["run_soul_checked()"]

    subgraph "Natural Language Space"
        NaturalPrompt
    end

    subgraph "Code Entity Space"
        CodeAgentTool
        CodeBgRun
        CodeManagerTask
        CodeRunnerRun
        CodeCore
        CodePrep
        CodeSummary
        CodeSoulChecked
    end
```

Sources:
* [src/kimi_cli/tools/agent/__init__.py:39-45]()
* [src/kimi_cli/tools/agent/__init__.py:163-164]()
* [src/kimi_cli/background/manager.py:135-148]()
* [src/kimi_cli/background/manager.py:150-180]()
* [src/kimi_cli/background/agent_runner.py:28-78]()
* [src/kimi_cli/background/agent_runner.py:79-132]()
* [src/kimi_cli/background/agent_runner.py:156-160]()
* [src/kimi_cli/subagents/runner.py:142-173]()

## Notification System

The notification subsystem alerts the user of background task lifecycle changes, completions, or approval blocks.

### NotificationManager

The `NotificationManager` [src/kimi_cli/notifications/manager.py:29-33]() manages notification creation, persistence via `NotificationStore` [src/kimi_cli/notifications/store.py:20-20](), and event distribution.

*   **Events:** `NotificationEvent` instances [src/kimi_cli/notifications/models.py:19-19]() encapsulate status changes.
*   **Terminal Reconciliation:** When tasks reach terminal states, the manager publishes notifications and sets completion flags.

```mermaid
graph TD
    Worker["BackgroundTaskWorker / BackgroundAgentRunner"] -->|"Task Status Terminal"| BTM["BackgroundTaskManager"]
    BTM -->|"Publish Event"| NM["NotificationManager"]
    NM -->|"Store"| NS["NotificationStore (notifications.jsonl)"]
    NM -->|"Broadcast"| UI["UI / /task Browser"]

    subgraph "Worker / Runner"
        Worker
    end

    subgraph "Notification Subsystem"
        BTM
        NM
        NS
        UI
    end
```

Sources:
* [src/kimi_cli/notifications/manager.py:29-33]()
* [src/kimi_cli/notifications/models.py:19-19]()
* [src/kimi_cli/notifications/store.py:20-20]()

## The `/task` Browser and UI Integration

The `/task` slash command opens an interactive browser interface backed by `BackgroundTaskManager` and `BackgroundTaskStore`.

*   **Task Listing:** Displays active and historical background tasks with their current states [src/kimi_cli/background/store.py:153-169]().
*   **Output Stream Inspection:** Reads chunks from `output.log` dynamically using offset tracking [src/kimi_cli/background/store.py:171-200]().
*   **Intervention:** Allows stopping or killing running tasks via control signals written to `control.json`.

Sources:
* [src/kimi_cli/background/store.py:153-200]()

---

# Page: Approval and Safety Systems

# Approval and Safety Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/approval.py](src/kimi_cli/soul/approval.py)

</details>



The approval and safety systems gate potentially dangerous tool operations by requiring user consent before execution. It implements a blocking request-response protocol where tools call `Approval.request()` [src/kimi_cli/soul/approval.py:200-205]() and suspend execution until the user approves, rejects, or configures auto-approval for the action type.

This page provides a high-level overview of the approval architecture. As a parent page, it introduces the core concepts and links to detailed child pages for specific subsystems:
- [Approval System](#8.1) — Request queuing, UI panels, display blocks, and session approvals.
- [YOLO and AFK Modes](#8.2) — Automatic approval configuration and non-interactive execution.
- [Plan Mode](#8.3) — Read-only tool restriction and structured planning workflows.

For related topics, see [Tool Architecture and Execution](#6.1) and [KimiSoul and Agent Execution Loop](#3.2).

---

## Overview

The approval system provides a safety layer between tool execution requests and their actual execution. When a tool needs to perform a potentially dangerous operation (writing files, executing shell commands, etc.), it requests approval through the `Approval` class, which interacts with an `ApprovalRuntime` to queue the request and block the tool until the user responds.

**Core Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Approval` | [src/kimi_cli/soul/approval.py:130-140]() | High-level interface for tools to request permission. |
| `ApprovalState` | [src/kimi_cli/soul/approval.py:104-128]() | Shared state for YOLO mode, AFK mode, and session-wide auto-approvals. |
| `ApprovalResult` | [src/kimi_cli/soul/approval.py:70-77]() | Wraps the user's decision and any provided feedback. |
| `ApprovalRuntime` | [src/kimi_cli/approval_runtime/runtime.py:48-54]() | Manages the low-level async queue and response futures. |
| `ApprovalRequest` | [src/kimi_cli/wire/types.py:59-64]() | Wire protocol message definition for approval requests. |

**Bypass and Restriction Mechanisms:**

- **YOLO mode**: Bypasses permission approvals while the user is still at the terminal [src/kimi_cli/soul/approval.py:180-183](). Status is tracked independently of AFK mode.
- **AFK mode**: Indicates "away-from-keyboard" execution. Approvals are handled automatically when either the explicit `yolo` flag or `afk` (persisted or runtime) is set [src/kimi_cli/soul/approval.py:172-178]().
- **Session auto-approval**: Actions added to `ApprovalState.auto_approve_actions` are automatically granted for the remainder of the session [src/kimi_cli/soul/approval.py:110-122]().
- **Plan Mode**: A specialized state that restricts the agent to read-only tools and requires a formal plan submission.

Sources: [src/kimi_cli/soul/approval.py:70-203](), [src/kimi_cli/approval_runtime/runtime.py:48-54](), [src/kimi_cli/wire/types.py:59-64]()

---

## System Architecture

Diagram: End-to-end approval system architecture mapping tool requests to UI resolution.
```mermaid
graph TB
    subgraph ToolSpace["Tool Execution Context soul/toolset.py"]
        Tool["Tool Implementation"]
        GetCall["get_current_tool_call_or_none"]
    end
    
    subgraph ApprovalCore["Approval System soul/approval.py"]
        ApprovalInst["Approval Class"]
        State["ApprovalState yolo: bool afk: bool auto_approve_actions: set"]
    end

    subgraph RuntimeSpace["Approval Runtime approval_runtime/runtime.py"]
        Runtime["ApprovalRuntime"]
        Waiters["_waiters: dict Future"]
    end
    
    subgraph WireBridge["Wire Protocol wire/types.py"]
        WireReq["ApprovalRequest Message"]
        WireResp["ApprovalResponse Message"]
    end
    
    subgraph UI["User Interface ui/shell/visualize.py"]
        Visualize["visualize"]
        Delegate["ApprovalPromptDelegate"]
        UserIn["User Input Approve/Reject"]
    end

    Tool -->|"request(action, desc)"| ApprovalInst
    GetCall -.->|"provides tool_call_id"| ApprovalInst
    ApprovalInst --> State
    ApprovalInst -->|"create_request()"| Runtime
    
    Runtime -->|"_publish_wire_request()"| WireReq
    WireReq --> Visualize
    Visualize --> Delegate
    Delegate --> UserIn
    UserIn -->|"resolve()"| WireResp
    WireResp -->|"set_result()"| Waiters
    Waiters -.->|"unblocks wait_for_response()"| ApprovalInst
    ApprovalInst -->|"returns ApprovalResult"| Tool
```

This diagram illustrates the flow of an approval request from a tool implementation, through the core `Approval` logic, managed by the `ApprovalRuntime`, across the Wire protocol to the UI, and back to unblock tool execution via `asyncio.Future` resolution.

Sources: [src/kimi_cli/soul/approval.py:200-244](), [src/kimi_cli/approval_runtime/runtime.py:86-128](), [src/kimi_cli/wire/types.py:59-64]()

---

## Core Sub-topics and Child Pages

### 8.1 Approval System

The `Approval` class [src/kimi_cli/soul/approval.py:130-140]() manages the lifecycle of requests using `ApprovalState` [src/kimi_cli/soul/approval.py:104-128]() and `ApprovalRuntime`. When a tool calls `Approval.request()`, the system checks whether YOLO or AFK modes are enabled, or if the action has already been approved for the session. If not, it creates a pending approval request, publishes it over the wire protocol, and awaits user input.

For full implementation details, request queues, UI panels, display blocks, and session persistence, see [Approval System](#8.1).

Sources: [src/kimi_cli/soul/approval.py:104-140](), [src/kimi_cli/approval_runtime/runtime.py:48-128]()

### 8.2 YOLO and AFK Modes

YOLO mode and AFK (Away From Keyboard) mode provide mechanisms to bypass interactive prompts when automated execution or unattended background runs are desired [src/kimi_cli/soul/approval.py:172-198](). While YOLO explicitly disables prompts for interactive sessions, AFK mode handles tool approvals automatically and manages questions when no user is present at the terminal.

For detailed documentation on command usage (`/yolo`, `/afk`), auto-approval behaviors, and safe usage practices, see [YOLO and AFK Modes](#8.2).

Sources: [src/kimi_cli/soul/approval.py:152-198]()

### 8.3 Plan Mode

Plan Mode enforces a rigorous architectural workflow by restricting the agent to read-only tools and requiring structured planning before any system modifications occur. Users can toggle Plan Mode manually via slash commands or keyboard shortcuts, and exiting the mode requires explicit approval.

For a complete breakdown of the Plan Mode workflow, tool restrictions, plan file management, and exit verification, see [Plan Mode](#8.3).

Sources: [src/kimi_cli/soul/approval.py:130-203]()

---

## UI and Interactive Questions

The shell UI handles `ApprovalRequest` messages by rendering interactive panels. Background subagents can also request approvals, which the shell UI queues and presents to the user [src/kimi_cli/approval_runtime/runtime.py:171-183]().

Diagram: Mapping the Approval system to UI components.
```mermaid
graph LR
    subgraph Code["Code Entity Space"]
        ARecord["ApprovalRequestRecord approval_runtime/models.py"]
        ARuntime["ApprovalRuntime approval_runtime/runtime.py"]
        Shell["Shell Class ui/shell/__init__.py"]
    end

    subgraph User["User Space"]
        UI["Shell UI Render"]
        Choice["User Selection Approve/Reject/Session"]
    end

    ARuntime -->|"create_request()"| ARecord
    ARecord -->|"handled by"| Shell
    Shell -->|"_handle_root_hub_message()"| UI
    UI --> Choice
    Choice -->|"resolve()"| ARuntime
```

The `ApprovalRuntime` maintains a dictionary of `_waiters` [src/kimi_cli/approval_runtime/runtime.py:51-51]() that are resolved when the UI sends an `ApprovalResponse` back through the system. If an approval is cancelled (e.g., due to a timeout or session end), the runtime raises an `ApprovalCancelledError` [src/kimi_cli/approval_runtime/runtime.py:26-27](). In IDE integrations like ACP, abandoned approval streams are automatically closed if a prompt task is cancelled [tests/acp/test_session_notifications.py:85-152]().

Sources: [src/kimi_cli/approval_runtime/runtime.py:48-183](), [src/kimi_cli/wire/types.py:59-64](), [tests/acp/test_session_notifications.py:85-152]()

---

# Page: Approval System

# Approval System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/approval_runtime/runtime.py](src/kimi_cli/approval_runtime/runtime.py)
- [src/kimi_cli/soul/approval.py](src/kimi_cli/soul/approval.py)
- [tests/acp/test_session_notifications.py](tests/acp/test_session_notifications.py)
- [tests/core/test_approval_runtime.py](tests/core/test_approval_runtime.py)
- [tests/core/test_kimisoul_ralph_loop.py](tests/core/test_kimisoul_ralph_loop.py)
- [tests/core/test_kimisoul_retry_recovery.py](tests/core/test_kimisoul_retry_recovery.py)
- [tests/core/test_kimisoul_steer.py](tests/core/test_kimisoul_steer.py)
- [tests/core/test_notifications.py](tests/core/test_notifications.py)

</details>



The approval system is a core safety mechanism in Kimi Code CLI that intercepts potentially sensitive, destructive, or high-impact operations (such as file modifications, shell command executions, or external MCP tool invocations) and requires explicit user consent before execution. 

For information about automatic approval bypass options, see [8.2 YOLO Mode]().

## Purpose and Scope

The approval system provides:
- **Safety gates** across tools requiring verification (e.g., file writes, command runner).
- **Session-wide auto-approval** mechanisms via `approve_for_session` decisions stored in `ApprovalState`.
- **Asynchronous coordination** via `ApprovalRuntime` to support multi-waiter patterns and bridge background tasks/subagents with user interfaces.
- **Visual presentation** in both terminal interfaces and web UI components (e.g., `ApprovalDialog`) with detailed context and diff displays.
- **Persistence** of approval state within session metadata.

Sources: [src/kimi_cli/soul/approval.py:1-128](), [src/kimi_cli/approval_runtime/runtime.py:48-84]()

---

## System Architecture

The following diagram maps natural language space to code entity space, showing how tool execution requests flow through `Approval`, `ApprovalRuntime`, and out to the wire protocol and UI components.

**Diagram: Approval Request and Resolution Architecture**
```mermaid
graph TB
    subgraph "Tool_Space"
        Tool["CallableTool2.__call__()"]
    end

    subgraph "Core_Logic"
        ApprovalClass["Approval"]
        AppRuntime["ApprovalRuntime"]
        ApprovalState["ApprovalState"]
        Source["ApprovalSource"]
    end

    subgraph "Wire_Protocol"
        WireReq["ApprovalRequest"]
        WireResp["ApprovalResponse"]
    end

    subgraph "UI_Space"
        LiveView["visualize()"]
        UIDialog["ApprovalDialog"]
    end

    Tool -->|"await approval.request()"| ApprovalClass
    ApprovalClass -->|"is_auto_approve()"| ApprovalState
    ApprovalClass -->|"create_request()"| AppRuntime
    AppRuntime -->|"_publish_wire_request()"| WireReq
    WireReq -->|"receive()"| LiveView
    LiveView -->|"render"| UIDialog
    UIDialog -->|"resolve()"| AppRuntime
    AppRuntime -->|"Future resolved"| ApprovalClass
    ApprovalClass -->|"return ApprovalResult"| Tool
    Source -.->|"ContextVar"| ApprovalClass
```

**Architecture Overview**: When a tool invokes `Approval.request()` [src/kimi_cli/soul/approval.py:200-208](), the system checks whether YOLO or session-wide auto-approval applies [src/kimi_cli/soul/approval.py:172-179](). If human confirmation is needed, `ApprovalRuntime.create_request()` registers the request and broadcasts an `ApprovalRequest` over the wire protocol [src/kimi_cli/approval_runtime/runtime.py:61-84](). The UI captures the request, presents it to the user via components like `ApprovalDialog` [web/src/features/chat/components/approval-dialog.tsx:30-46](), and invokes `ApprovalRuntime.resolve()` upon user action [src/kimi_cli/approval_runtime/runtime.py:129-153]().

Sources: [src/kimi_cli/soul/approval.py:130-208](), [src/kimi_cli/approval_runtime/runtime.py:61-153](), [web/src/features/chat/components/approval-dialog.tsx:30-46]()

---

## Core Components and Data Structures

The approval subsystem relies on several key classes defining state, results, and runtime orchestration:

**Diagram: Approval Entity Relationships**
```mermaid
classDiagram
    class Approval {
        -ApprovalState _state
        -ApprovalRuntime _runtime
        +request(sender, action, description, display) ApprovalResult
        +set_yolo(bool)
        +set_afk(bool)
        +share() Approval
    }
    
    class ApprovalState {
        +bool yolo
        +bool afk
        +bool runtime_afk
        +set[str] auto_approve_actions
        -Callable _on_change
        +notify_change()
    }
    
    class ApprovalResult {
        +bool approved
        +str feedback
        +rejection_error() ToolRejectedError
    }

    class ApprovalRuntime {
        -dict _requests
        -dict _waiters
        -dict _waiter_counts
        +create_request()
        +resolve(request_id, response, feedback) bool
        +wait_for_response(request_id, timeout)
        +cancel_by_source(source_kind, source_id) int
    }
    
    Approval "1" *-- "1" ApprovalState : maintains
    Approval "1" *-- "1" ApprovalRuntime : uses
    Approval "1" *-- "1" ApprovalResult : returns
```

- **`ApprovalState`**: Manages configuration flags (`yolo`, `afk`, `runtime_afk`) and a collection of `auto_approve_actions` [src/kimi_cli/soul/approval.py:104-122](). When modified, it calls `notify_change()` to trigger session persistence updates [src/kimi_cli/soul/approval.py:125-128]().
- **`Approval`**: The primary interface used by tools and souls. Provides helper methods (`is_auto_approve()`, `is_yolo()`, `is_afk()`) and manages request dispatch [src/kimi_cli/soul/approval.py:130-199]().
- **`ApprovalResult`**: Encapsulates whether a tool call was approved and optional feedback. It acts as a boolean for backwards compatibility (`__bool__`) and provides `rejection_error()` to construct a `ToolRejectedError` with context-aware feedback [src/kimi_cli/soul/approval.py:70-102]().
- **`ApprovalRuntime`**: Handles asynchronous coordination of pending requests, futures/waiters, event publishing, and integration with the `RootWireHub` [src/kimi_cli/approval_runtime/runtime.py:48-84]().

Sources: [src/kimi_cli/soul/approval.py:70-199](), [src/kimi_cli/approval_runtime/runtime.py:48-84]()

---

## Request Lifecycle and Execution Flow

1. **Invocation**: A tool calls `await runtime.approval.request(...)` with display blocks (e.g., shell commands or file diffs) [src/kimi_cli/soul/approval.py:200-208]().
2. **Auto-Approval Check**: `Approval.request()` checks `ApprovalState.auto_approve_actions` and whether YOLO/AFK mode is active [src/kimi_cli/soul/approval.py:172-179](). If matched, it immediately returns an approved `ApprovalResult`.
3. **Registration & Notification**: If confirmation is required, `ApprovalRuntime.create_request()` stores an `ApprovalRequestRecord` and emits a wire notification (`ApprovalRequest`) [src/kimi_cli/approval_runtime/runtime.py:61-84]().
4. **Waiting**: The caller awaits `ApprovalRuntime.wait_for_response(request_id)`, which shields the underlying future against cancellation unless an explicit timeout occurs or the source lifecycle terminates [src/kimi_cli/approval_runtime/runtime.py:86-128]().
5. **Resolution**: When the user responds via CLI or Web UI, `ApprovalRuntime.resolve()` sets the result on the future. If the response is `approve_for_session`, the action is recorded in `auto_approve_actions` to bypass future prompts in the session [src/kimi_cli/soul/approval.py:292-298]().

Sources: [src/kimi_cli/soul/approval.py:172-208](), [src/kimi_cli/approval_runtime/runtime.py:61-128](), [src/kimi_cli/soul/approval.py:292-298]()

---

## Session-Wide Auto-Approval and Persistence

`ApprovalState` is serialized as part of the session state. 
- **Session-wide auto-approvals**: When a user selects "Approve for session", the corresponding action identifier is added to `self.auto_approve_actions` [src/kimi_cli/soul/approval.py:292-298]().
- **Persistence Hooks**: Modifying `yolo`, `afk`, or `auto_approve_actions` invokes `notify_change()`, flagging the session storage backend to persist updated approval settings [src/kimi_cli/soul/approval.py:125-128]().
- **AFK / Runtime AFK**: Persisted `afk` mode implies auto-approval and is restored across session reloads, whereas `runtime_afk` applies only to the current process invocation (e.g., via `--afk` CLI flags) [src/kimi_cli/soul/approval.py:108-120]().

Sources: [src/kimi_cli/soul/approval.py:104-128](), [src/kimi_cli/soul/approval.py:292-298]()

---

## Multi-Waiter Handling and Cancellation

`ApprovalRuntime` supports multiple asynchronous listeners waiting on the same approval request via reference-counted future management (`_waiters` and `_waiter_counts`) [src/kimi_cli/approval_runtime/runtime.py:48-52]():
- **Shared Waiters**: `wait_for_response()` increments waiter counts and uses `asyncio.shield` so that individual task cancellations do not orphan or break concurrent observers [src/kimi_cli/approval_runtime/runtime.py:86-128]().
- **Timeout Handling**: Requests can specify optional timeouts. If a timeout occurs, the request transitions to a cancelled state with feedback `"approval timed out"`, raising `ApprovalCancelledError` [src/kimi_cli/approval_runtime/runtime.py:106-119]().
- **Source Cancellation**: Background agents or tasks can purge their pending approvals in bulk via `cancel_by_source()` when a task is stopped or aborted [src/kimi_cli/approval_runtime/runtime.py:171-179]().

Sources: [src/kimi_cli/approval_runtime/runtime.py:48-179]()

---

## UI Panels and Client Integration

Approval requests surface across different user interfaces:

- **Web UI (`ApprovalDialog`)**: The web frontend detects pending tool approvals (`message.toolCall?.approval`) and renders `ApprovalDialog` [web/src/features/chat/components/approval-dialog.tsx:30-46](). It supports keyboard shortcuts (`1` for Approve, `2` for Approve for Session, `3` for Reject, `4` for Reject with feedback) and handles input focus management [web/src/features/chat/components/approval-dialog.tsx:103-143]().
- **ACP Mode**: In Agent Client Protocol mode, approval requests bridge to the client IDE's permission system via `request_permission` handlers, ensuring abandoned streams properly clean up and cancel pending requests [tests/acp/test_session_notifications.py:67-151]().

Sources: [web/src/features/chat/components/approval-dialog.tsx:30-143](), [tests/acp/test_session_notifications.py:67-151]()

---

# Page: YOLO and AFK Modes

# YOLO and AFK Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [src/kimi_cli/soul/dynamic_injection.py](src/kimi_cli/soul/dynamic_injection.py)
- [src/kimi_cli/soul/dynamic_injections/__init__.py](src/kimi_cli/soul/dynamic_injections/__init__.py)
- [src/kimi_cli/soul/dynamic_injections/afk_mode.py](src/kimi_cli/soul/dynamic_injections/afk_mode.py)
- [src/kimi_cli/soul/dynamic_injections/plan_mode.py](src/kimi_cli/soul/dynamic_injections/plan_mode.py)
- [tests/core/test_afk_injection.py](tests/core/test_afk_injection.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tests/core/test_normalize_history.py](tests/core/test_normalize_history.py)
- [tests/core/test_plan_mode.py](tests/core/test_plan_mode.py)
- [tests/core/test_plan_mode_injection_provider.py](tests/core/test_plan_mode_injection_provider.py)
- [tests/core/test_plan_mode_reminder.py](tests/core/test_plan_mode_reminder.py)

</details>



## Purpose and Scope

YOLO (You Only Live Once) and AFK (Away From Keyboard) modes are automated approval and execution features in Kimi Code CLI that bypass user confirmation prompts for tool executions, file edits, and interactive questions. This document details the implementation of these modes, configuration parameters like `default_yolo` and `skip_afk_prompt_injection` [src/kimi_cli/config.py:28-31](), dynamic prompt injections handled by `AfkModeInjectionProvider` [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-74](), and guidance on safe usage.

Sources: [src/kimi_cli/config.py:28-31](), [docs/en/configuration/config-files.md:28-30](), [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-74]()

## Overview and Comparison

YOLO mode automatically approves all operations that would normally require user confirmation. AFK mode extends YOLO by additionally restricting the agent from waiting on human input via `AskUserQuestion`, forcing it to make autonomous decisions when no user is present.

| Aspect | YOLO Mode | AFK Mode |
|---|---|---|
| **Default State** | Disabled (`default_yolo = false`) [src/kimi_cli/config.py:28-29]() | Disabled |
| **Prompt Injection** | None specific | Injected via `AfkModeInjectionProvider` [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-64]() |
| **`AskUserQuestion` Behavior** | User is still prompted interactively | Auto-dismissed / forbidden via dynamic prompt injection [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-26]() |
| **Configuration Control** | `default_yolo` in `Config` [src/kimi_cli/config.py:28-29]() | `skip_afk_prompt_injection` in `Config` [src/kimi_cli/config.py:30-31]() |

Sources: [src/kimi_cli/config.py:28-31](), [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-38]()

## Configuration Options

Configuration parameters governing YOLO and AFK behavior are defined in `Config` [src/kimi_cli/config.py:186-194]() and managed via `config.toml` [docs/en/configuration/config-files.md:28-30]():

- `default_yolo`: A boolean flag determining whether YOLO (auto-approve) mode is enabled by default for new sessions [src/kimi_cli/config.py:28-29]().
- `skip_afk_prompt_injection`: A boolean flag determining whether to suppress the AFK mode system reminder injection [src/kimi_cli/config.py:30-31]().

**Diagram: Configuration and State Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User edits config.toml"]
        SessionStart["New Session Initialization"]
    end

    subgraph "Code Entity Space"
        ConfigModel["Config (src/kimi_cli/config.py)"]
        DefaultYolo["default_yolo (src/kimi_cli/config.py)"]
        SkipAfk["skip_afk_prompt_injection (src/kimi_cli/config.py)"]
        KimiSoulInstance["KimiSoul"]
    end

    UserConfig -- "loads into" --> ConfigModel
    ConfigModel -- "contains" --> DefaultYolo
    ConfigModel -- "contains" --> SkipAfk
    SessionStart -- "instantiates" --> KimiSoulInstance
    DefaultYolo -- "sets initial yolo state" --> KimiSoulInstance
    SkipAfk -- "controls prompt injection" --> KimiSoulInstance
```
Sources: [src/kimi_cli/config.py:28-31](), [docs/en/configuration/config-files.md:28-30]()

## AFK Dynamic Injection

When AFK mode is enabled, `AfkModeInjectionProvider` injects system reminder content into the agent's message history before each LLM step [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-64]().

### `AfkModeInjectionProvider` Implementation

`AfkModeInjectionProvider` inherits from `DynamicInjectionProvider` [src/kimi_cli/soul/dynamic_injection.py:24-37]() and injects `_AFK_PROMPT_ROOT` when AFK is active [src/kimi_cli/soul/dynamic_injections/afk_mode.py:40-64](). This prompt instructs the agent:
- Not to call `AskUserQuestion`, as it will be auto-dismissed with no answer [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-20]().
- To make its best judgment and proceed autonomously [src/kimi_cli/soul/dynamic_injections/afk_mode.py:20-22]().
- To finish the request end-to-end without deferring decisions to a human [src/kimi_cli/soul/dynamic_injections/afk_mode.py:24-25]().

The provider also implements `on_context_compacted()` and `on_afk_changed()` to re-arm injection state when context is rewritten or when the AFK toggle state changes [src/kimi_cli/soul/dynamic_injections/afk_mode.py:65-74]().

**Diagram: AFK Injection Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLMStep["Agent Prepares Next Turn"]
        PromptGuidance["Agent Receives AFK Instructions"]
    end

    subgraph "Code Entity Space"
        KimiSoul_class["KimiSoul (src/kimi_cli/soul/kimisoul.py)"]
        AfkProvider["AfkModeInjectionProvider (src/kimi_cli/soul/dynamic_injections/afk_mode.py)"]
        DynamicInjection_class["DynamicInjection (src/kimi_cli/soul/dynamic_injection.py)"]
        PromptConst["_AFK_PROMPT_ROOT (src/kimi_cli/soul/dynamic_injections/afk_mode.py)"]
    end

    LLMStep -- "triggers" --> KimiSoul_class
    KimiSoul_class -- "calls get_injections()" --> AfkProvider
    AfkProvider -- "checks soul.is_afk" --> PromptConst
    PromptConst -- "wraps in" --> DynamicInjection_class
    DynamicInjection_class -- "appended to history" --> PromptGuidance
```
Sources: [src/kimi_cli/soul/dynamic_injection.py:24-56](), [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-74]()

## Safe Usage and Recommendations

Enabling YOLO and AFK modes disables human-in-the-loop review. Consider the following risks before activation:
- **Destructive File Operations**: Commands such as recursive deletions or broad file replacement tools execute immediately without review.
- **Runaway Loops**: Autonomous agents encountering repetitive errors may consume API quotas rapidly without human interruption.

**Recommended Practices:**
- Use YOLO mode primarily in version-controlled repositories where changes can be easily inspected and reverted via git.
- Reserve AFK mode for well-defined, bounded batch tasks where clarification questions are unnecessary.

Sources: [src/kimi_cli/config.py:28-31](), [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-38]()

---

# Page: Plan Mode

# Plan Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/soul/dynamic_injection.py](src/kimi_cli/soul/dynamic_injection.py)
- [src/kimi_cli/soul/dynamic_injections/__init__.py](src/kimi_cli/soul/dynamic_injections/__init__.py)
- [src/kimi_cli/soul/dynamic_injections/afk_mode.py](src/kimi_cli/soul/dynamic_injections/afk_mode.py)
- [src/kimi_cli/soul/dynamic_injections/plan_mode.py](src/kimi_cli/soul/dynamic_injections/plan_mode.py)
- [src/kimi_cli/tools/plan/__init__.py](src/kimi_cli/tools/plan/__init__.py)
- [src/kimi_cli/tools/plan/enter.py](src/kimi_cli/tools/plan/enter.py)
- [tests/core/test_afk_injection.py](tests/core/test_afk_injection.py)
- [tests/core/test_normalize_history.py](tests/core/test_normalize_history.py)
- [tests/core/test_plan_mode.py](tests/core/test_plan_mode.py)
- [tests/core/test_plan_mode_injection_provider.py](tests/core/test_plan_mode_injection_provider.py)
- [tests/core/test_plan_mode_reminder.py](tests/core/test_plan_mode_reminder.py)

</details>



Plan Mode is a specialized workflow state in Kimi Code CLI that restricts the agent to read-only research and planning operations. When active, the agent is constrained to tools that explore the codebase, formulate a structured implementation plan, and present it for user approval before proceeding with any modifications.

For information about the full agent execution loop, see [KimiSoul and Agent Execution Loop](3.2). For tool system architecture, see [Tool Architecture and Execution](6.1).

## Purpose and Workflow

Plan Mode addresses the need for agents to thoroughly understand a codebase before making changes. Instead of immediately executing modifications, the agent:

1.  **Research Phase**: Uses read-only tools to explore code structure, dependencies, and existing patterns [src/kimi_cli/tools/plan/enter.py:172-174]().
2.  **Plan Formulation**: Writes a detailed implementation plan to a designated Markdown plan file [src/kimi_cli/tools/plan/enter.py:175-177]().
3.  **User Review**: Presents the plan for user approval, rejection, or revision feedback via `ExitPlanMode` [src/kimi_cli/tools/plan/__init__.py:1-10]().
4.  **Execution Phase**: Upon approval, exits plan mode and proceeds with implementation using full tool access [src/kimi_cli/tools/plan/__init__.py:134-150]().

### Plan Mode State Diagram

Title: "Plan Mode Workflow and Constraints"
```mermaid
stateDiagram-v2
    [*] --> NormalMode: "Session starts"
    
    NormalMode --> PlanMode: "Manual toggle (/plan, Shift-Tab) or EnterPlanMode tool"
    PlanMode --> NormalMode: "Manual toggle or ExitPlanMode with approval"
    
    state PlanMode {
        [*] --> Research: "explore codebase (Glob/Grep/ReadFile)"
        Research --> WritingPlan: "WriteFile (to plan_path)"
        WritingPlan --> PlanReady: "Plan written to .md file"
        PlanReady --> AwaitingApproval: "ExitPlanMode tool called"
        AwaitingApproval --> Research: "User rejects/requests changes"
        AwaitingApproval --> [*]: "User approves"
    }
    
    note right of PlanMode
        Restricted Toolset:
        - Glob, Grep, ReadFile
        - WriteFile (Plan File Only)
        - StrReplaceFile (Plan File Only)
        - AskUserQuestion
        - ExitPlanMode
    end note
```

Sources: [src/kimi_cli/tools/plan/enter.py:169-181](), [src/kimi_cli/tools/plan/__init__.py:108-150](), [src/kimi_cli/soul/dynamic_injections/plan_mode.py:146-153]()

## Activation and Deactivation

### Manual Toggle
Users can manually toggle plan mode through the UI:
- **Slash Command**: `/plan` in the shell prompt. Supported subcommands include `on`, `off`, `view`, and `clear`.
- **Keyboard Shortcut**: `Shift-Tab` in the interactive shell.
- **CLI Flag**: `kimi --plan` starts a new session in plan mode.

### Tool-Driven Toggle
The agent can control the mode programmatically:
- **`EnterPlanMode`**: Activates plan mode [src/kimi_cli/tools/plan/enter.py:30-33](). It can be called proactively for non-trivial tasks like new features or architectural changes.
- **`ExitPlanMode`**: Requests to exit [src/kimi_cli/tools/plan/__init__.py:81-84](). It requires the existence of a plan file and user approval [src/kimi_cli/tools/plan/__init__.py:127-132]().

### Plan Mode Binding Architecture

The `KimiSoul` class acts as the coordinator, binding state-checking functions and path getters to individual tools during initialization.

Title: "KimiSoul Plan Mode Dependency Injection"
```mermaid
graph TB
    subgraph "Code Entity Space"
        KimiSoul["KimiSoul"]
        WriteFile["WriteFile"]
        EnterPlanMode["EnterPlanMode"]
        ExitPlanMode["ExitPlanMode"]
        AskUserQuestion["AskUserQuestion"]
    end
    
    KimiSoul -- "bind_plan_mode(checker, path_getter)" --> WriteFile
    KimiSoul -- "bind(toggle, path_getter, checker, is_auto_approve)" --> EnterPlanMode
    KimiSoul -- "bind(toggle, path_getter, checker, should_auto_approve_exit)" --> ExitPlanMode
    
    subgraph "Logic Injected"
        WriteFile -- "Check if path == plan_path" --> PlanFile["plan_file_path"]
        EnterPlanMode -- "toggle_callback" --> SoulState["soul.plan_mode"]
        ExitPlanMode -- "plan_file_path_getter" --> PlanPath["soul.get_plan_file_path()"]
    end
```

Sources: [src/kimi_cli/tools/plan/enter.py:42-55](), [src/kimi_cli/tools/plan/__init__.py:93-104]()

## Tool Restrictions and Filtering

Plan Mode enforces safety by restricting the agent's available toolset. While in Plan Mode, the agent is instructed that it **MUST NOT** make any edits or run non-readonly tools, with the exception of the plan file [src/kimi_cli/soul/dynamic_injections/plan_mode.py:122-125]().

| Tool Category | Permitted Tools | Constraint |
| :--- | :--- | :--- |
| **Read-Only** | `Glob`, `Grep`, `ReadFile` | Unrestricted exploration [src/kimi_cli/soul/dynamic_injections/plan_mode.py:147]() |
| **Modification** | `WriteFile`, `StrReplaceFile` | **Only** allowed on the plan file path [src/kimi_cli/soul/dynamic_injections/plan_mode.py:133-141]() |
| **Interaction** | `AskUserQuestion` | For clarifying requirements or preferences only [src/kimi_cli/soul/dynamic_injections/plan_mode.py:174-176]() |
| **Control** | `ExitPlanMode` | Ends the planning phase via approval [src/kimi_cli/tools/plan/__init__.py:108-113]() |
| **Subagents** | `Agent(subagent_type='explore')` | Recommended for investigation [src/kimi_cli/tools/plan/enter.py:173]() |

Sources: [src/kimi_cli/tools/plan/enter.py:169-181](), [src/kimi_cli/soul/dynamic_injections/plan_mode.py:121-181]()

## Plan File Management

### Path and Slug Generation
Plan files are stored in a dedicated directory. To make paths recognizable, Kimi generates a "hero slug" (e.g., `iron-man-batman-thor.md`) derived from a pool of hero names [tests/core/test_plan_mode.py:70-76]().

1.  **Session ID**: A unique session ID is used to derive the slug [tests/core/test_plan_mode.py:84-89]().
2.  **Slug Cache**: The slug is cached in `_slug_cache` to ensure the file path remains stable throughout the session [tests/core/test_plan_mode.py:43-47]().
3.  **Collision Handling**: If a slug collision occurs (all hero combinations taken), a session prefix is appended for uniqueness [tests/core/test_plan_mode.py:95-109]().

Sources: [src/kimi_cli/tools/plan/heroes.py:22-27](), [tests/core/test_plan_mode.py:70-136]()

## Dynamic Reminders

While in Plan Mode, the system uses `PlanModeInjectionProvider` to periodically inject reminders into the conversation history. This ensures the LLM remains aware of its restricted state and the required workflow [src/kimi_cli/soul/dynamic_injections/plan_mode.py:19-25]().

- **Throttling**: Reminders are injected every 5 assistant turns [src/kimi_cli/soul/dynamic_injections/plan_mode.py:14-15]().
- **Full vs. Sparse**: Every 5th reminder is a full instructional block; others are sparse summaries to save tokens [src/kimi_cli/soul/dynamic_injections/plan_mode.py:16-17](), [src/kimi_cli/soul/dynamic_injections/plan_mode.py:92-98]().
- **Detection**: The provider scans history using `_has_plan_reminder` to avoid redundant injections [src/kimi_cli/soul/dynamic_injections/plan_mode.py:101-114]().
- **Re-entry**: If a user re-enters Plan Mode with an existing plan, a specific `plan_mode_reentry` injection is used [src/kimi_cli/soul/dynamic_injections/plan_mode.py:53-59]().

Title: "Plan Mode Dynamic Injection Flow"
```mermaid
graph TD
    A["LLMStep"] --> B{"IsPlanModeActive"};
    B -- No --> C["NoInjection"];
    B -- Yes --> D{"IsSubagent"};
    D -- Yes --> C;
    D -- No --> E{"IsPendingActivationInjection"};
    E -- Yes --> F["InjectFullOrReentryReminder"];
    E -- No --> G{"ScanHistoryForLastReminder"};
    G --> H{"TurnsSinceLastReminder >= _TURN_INTERVAL"};
    H -- No --> C;
    H -- Yes --> I{"IsInjectCountModuloMatch"};
    I -- Yes --> J["InjectFullReminder"];
    I -- No --> K["InjectSparseReminder"];
    F --> L["UpdateInjectCount"];
    J --> L;
    K --> L;
    L --> M["ContinueLLMStep"];

    subgraph "Code Entity Space"
        PlanModeInjectionProvider["PlanModeInjectionProvider"]
        get_injections["get_injections"]
        _has_plan_reminder["_has_plan_reminder"]
        _full_reminder["_full_reminder"]
        _sparse_reminder["_sparse_reminder"]
        _reentry_reminder["_reentry_reminder"]
        KimiSoul_plan_mode["KimiSoul.plan_mode"]
        KimiSoul_is_subagent["KimiSoul.is_subagent"]
        KimiSoul_consume_pending_plan_activation_injection["KimiSoul.consume_pending_plan_activation_injection"]
    end

    B -- "plan_mode" --> KimiSoul_plan_mode;
    D -- "is_subagent" --> KimiSoul_is_subagent;
    E -- "consume_pending_plan_activation_injection" --> KimiSoul_consume_pending_plan_activation_injection;
    G -- "_has_plan_reminder" --> _has_plan_reminder;
    F -- "_full_reminder" --> _full_reminder;
    F -- "_reentry_reminder" --> _reentry_reminder;
    J -- "_full_reminder" --> _full_reminder;
    K -- "_sparse_reminder" --> _sparse_reminder;
```
Sources: [src/kimi_cli/soul/dynamic_injections/plan_mode.py:13-108](), [src/kimi_cli/soul/dynamic_injection.py:17-37]()

## Approval and Exit Flow

Exiting Plan Mode requires a structured approval process. The agent calls `ExitPlanMode`, which triggers a `QuestionRequest` over the Wire protocol [src/kimi_cli/tools/plan/__init__.py:152-162]().

Title: "ExitPlanMode Approval Sequence"
```mermaid
sequenceDiagram
    participant Agent as "KimiSoul"
    participant Tool as "ExitPlanMode"
    participant Wire as "WireProtocol"
    participant UI as "ShellOrWebUI"
    
    Agent->>Tool: "call(options=[...])"
    Tool->>Tool: "Read plan_content from disk"
    Tool->>Wire: "wire_send(QuestionRequest)"
    UI-->>Wire: "User selects an option"
    Wire-->>Tool: "request.wait() returns answers"
    Tool->>Agent: "ToolReturnValue(Plan approved)"
    Tool->>Agent: "Deactivate Plan Mode via toggle_callback"
```

### Multiple Approaches
The agent can propose up to 3 alternative approaches using the `options` parameter in `ExitPlanMode` [src/kimi_cli/tools/plan/__init__.py:58-68](). These are presented as selectable buttons in the UI. Labels like "Approve", "Reject", and "Revise" are reserved by the system to prevent confusion [src/kimi_cli/tools/plan/__init__.py:30-55]().

### YOLO and AFK Behavior
In non-interactive modes, Plan Mode transitions are handled automatically:
- **YOLO Mode**: `EnterPlanMode` is auto-approved [src/kimi_cli/tools/plan/enter.py:73-75]().
- **AFK Mode**: Both `EnterPlanMode` and `ExitPlanMode` can be auto-approved because no user is present to provide feedback. The `AfkModeInjectionProvider` reminds the agent that planning still helps it "think before acting" even when auto-approved [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-26]().
- **Auto-Approval Logic**: `ExitPlanMode` uses `should_auto_approve_exit` to bypass the `QuestionRequest` when the user is AFK [src/kimi_cli/tools/plan/__init__.py:135-150]().

Sources: [src/kimi_cli/tools/plan/__init__.py:134-150](), [src/kimi_cli/tools/plan/enter.py:72-93](), [src/kimi_cli/soul/dynamic_injections/afk_mode.py:15-26]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [tests/core/test_config.py](tests/core/test_config.py)

</details>



This document provides a comprehensive guide to the configuration system in Kimi Code CLI. It covers the configuration file structure, environment variable overrides, runtime settings, and how these entities map to the underlying codebase.

For information about OAuth authentication and credential storage, see [OAuth and Authentication](#9.7). For details on data file locations beyond configuration, see [Data Locations](#9.8).

## Overview

Kimi Code CLI uses a TOML-based configuration system (with legacy JSON support) to manage LLM providers, models, and agent behavior [docs/en/configuration/config-files.md:3-3](). The primary configuration file is located at `~/.kimi/config.toml` [docs/en/configuration/config-files.md:7-7](). On first run, the CLI automatically generates a default configuration file if one does not exist [docs/en/configuration/config-files.md:7-7]().

The configuration system is built using Pydantic models in `src/kimi_cli/config.py` to ensure type safety, validation, and serialization [src/kimi_cli/config.py:8-16]().

Sources: [docs/en/configuration/config-files.md:3-7](), [src/kimi_cli/config.py:8-16]()

## Configuration File Structure

The `Config` class is the root entity that aggregates all sub-configurations, including model lists, provider settings, and loop control parameters [src/kimi_cli/config.py:186-215](). It also manages global defaults like `default_thinking`, `default_yolo`, and the `theme` [docs/en/configuration/config-files.md:27-36](). If a legacy configuration format is detected, the CLI handles migration [docs/zh/configuration/config-files.md:236-240]().

Title: Configuration Model Hierarchy
```mermaid
classDiagram
    class "Config" {
        +str "default_model"
        +bool "default_thinking"
        +bool "default_yolo"
        +str "default_editor"
        +dict["str", "LLMModel"] "models"
        +dict["str", "LLMProvider"] "providers"
        +LoopControl "loop_control"
        +Services "services"
        +MCPConfig "mcp"
        +BackgroundConfig "background"
        +list["HookDef"] "hooks"
    }

    class "LLMProvider" {
        +ProviderType "type"
        +str "base_url"
        +SecretStr "api_key"
        +OAuthRef "oauth"
        +dict "custom_headers"
        +dict "env"
    }

    class "LLMModel" {
        +str "provider"
        +str "model"
        +int "max_context_size"
        +set "capabilities"
    }

    class "LoopControl" {
        +int "max_steps_per_turn"
        +int "max_retries_per_step"
        +int "reserved_context_size"
        +float "compaction_trigger_ratio"
        +int "max_ralph_iterations"
    }

    "Config" "1" *-- "many" "LLMModel" : "models"
    "Config" "1" *-- "many" "LLMProvider" : "providers"
    "Config" "1" *-- "1" "LoopControl" : "loop_control"
    "LLMProvider" "1" o-- "0..1" "OAuthRef" : "oauth"
```

Sources: [src/kimi_cli/config.py:186-215](), [src/kimi_cli/config.py:35-59](), [src/kimi_cli/config.py:60-74](), [src/kimi_cli/config.py:75-96]()

For details, see [Configuration File Structure](#9.1).

## LLM Provider Configuration

The `LLMProvider` class defines connection parameters for different AI platforms [src/kimi_cli/config.py:35-38](). Supported `ProviderType` values include `kimi`, `openai_legacy`, `openai_responses`, `anthropic`, `gemini`, `vertexai`, and internal testing providers like `_echo` [src/kimi_cli/config.py:21-21]().

| Field | Code Entity | Description |
| :--- | :--- | :--- |
| `type` | `LLMProvider.type` | The backend driver to use (e.g., `kimi`, `anthropic`) [src/kimi_cli/config.py:38-39]() |
| `base_url` | `LLMProvider.base_url` | The API endpoint for the provider [src/kimi_cli/config.py:40-41]() |
| `api_key` | `LLMProvider.api_key` | Stored as `SecretStr` to prevent accidental logging/exposure [src/kimi_cli/config.py:42-43]() |
| `oauth` | `LLMProvider.oauth` | Optional reference to external credentials managed by `OAuthManager` [src/kimi_cli/config.py:52-53]() |
| `env` | `LLMProvider.env` | Environment variables to set before provider instantiation [src/kimi_cli/config.py:44-45]() |

Sources: [src/kimi_cli/config.py:21-59](), [docs/en/configuration/config-files.md:96-103]()

For details, see [LLM Provider Configuration](#9.2).

## Model Configuration

The `LLMModel` class maps a friendly name to a specific model ID on a provider [src/kimi_cli/config.py:60-66](). It also defines constraints like `max_context_size` (in tokens) and specific `capabilities` such as `thinking`, `always_thinking`, `image_in`, or `video_in` [src/kimi_cli/config.py:21-21](), [src/kimi_cli/config.py:67-70]().

Sources: [src/kimi_cli/config.py:21-21](), [src/kimi_cli/config.py:60-74](), [docs/en/configuration/config-files.md:123-128]()

For details, see [Model Configuration](#9.3).

## Loop Control and Limits

Agent execution behavior is governed by the `LoopControl` model [src/kimi_cli/config.py:75-76](). This manages the intensity of the agent's work loop and triggers context compaction to stay within model limits [src/kimi_cli/config.py:75-96]().

| Setting | Default | Code Entity |
| :--- | :--- | :--- |
| Max Steps | 1000 | `LoopControl.max_steps_per_turn` [src/kimi_cli/config.py:78-83]() |
| Max Retries | 3 | `LoopControl.max_retries_per_step` [src/kimi_cli/config.py:84-85]() |
| Ralph Iterations | 0 | `LoopControl.max_ralph_iterations` [src/kimi_cli/config.py:86-87]() |
| Reserved Context | 50,000 | `LoopControl.reserved_context_size` [src/kimi_cli/config.py:88-91]() |
| Compaction Ratio | 0.85 | `LoopControl.compaction_trigger_ratio` [src/kimi_cli/config.py:92-95]() |

Sources: [src/kimi_cli/config.py:75-96]()

For details, see [Loop Control and Limits](#9.4).

## Services Configuration

The `Services` class handles external integrations like `MoonshotSearchConfig` and `MoonshotFetchConfig` [src/kimi_cli/config.py:162-169](). These are used by tools to perform web searches and fetch URL content when the `kimi` platform is used [docs/en/configuration/config-files.md:80-86](). These configurations also support `OAuthRef` for secure credential management [src/kimi_cli/config.py:137-138](). The `MCPConfig` also defines client-side settings for the Multi-Agent Communication Protocol, such as `tool_call_timeout_ms` [src/kimi_cli/config.py:171-176]().

Sources: [src/kimi_cli/config.py:128-169](), [docs/en/configuration/config-files.md:80-86](), [src/kimi_cli/config.py:171-176]()

For details, see [Services Configuration](#9.5).

## Environment Variables

Environment variables provide high-precedence overrides for configuration settings. They allow users to bypass configuration files for sensitive keys or quick testing.

Title: Environment Variable Mapping to Code Entities
```mermaid
graph TD
    subgraph "Provider Overrides"
        KIMI_BASE_URL["KIMI_BASE_URL"] --> LLMProvider_base_url["LLMProvider.base_url"]
        KIMI_API_KEY["KIMI_API_KEY"] --> LLMProvider_api_key["LLMProvider.api_key"]
        KIMI_MODEL_NAME["KIMI_MODEL_NAME"] --> LLMModel_model["LLMModel.model"]
        KIMI_MODEL_MAX_CONTEXT_SIZE["KIMI_MODEL_MAX_CONTEXT_SIZE"] --> LLMModel_max_context_size["LLMModel.max_context_size"]
        KIMI_MODEL_CAPABILITIES["KIMI_MODEL_CAPABILITIES"] --> LLMModel_capabilities["LLMModel.capabilities"]
        OPENAI_BASE_URL["OPENAI_BASE_URL"] --> LLMProvider_base_url
        OPENAI_API_KEY["OPENAI_API_KEY"] --> LLMProvider_api_key
    end
    subgraph "Global Overrides"
        KIMI_SHARE_DIR["KIMI_SHARE_DIR"] --> get_share_dir["get_share_dir()"]
    end
    subgraph "Update Control"
        KIMI_CLI_NO_AUTO_UPDATE["KIMI_CLI_NO_AUTO_UPDATE"] --> DisableAutoUpdateCheck["Disable Auto Update Check"]
    end
```

Sources: [src/kimi_cli/share.py:14]()

For details, see [Environment Variables](#9.6).

## OAuth and Authentication

The `OAuthRef` class facilitates credential storage outside the main configuration file [src/kimi_cli/config.py:26-32](). It supports `keyring` or `file` backends [src/kimi_cli/config.py:29-29](). This allows the CLI to perform secure login flows via the `/login` command without persisting plain-text tokens in `config.toml` [src/kimi_cli/config.py:52-53]().

Sources: [src/kimi_cli/config.py:26-32](), [src/kimi_cli/config.py:52-53]()

For details, see [OAuth and Authentication](#9.7).

## Data Locations

Kimi CLI organizes its data within a central directory (defaulting to `~/.kimi`) [docs/en/configuration/config-files.md:7-7]().

- **Configuration**: `config.toml` (or legacy formats) [docs/en/configuration/config-files.md:3-3]()
- **MCP Settings**: Managed via `MCPConfig` and `mcp.json` [src/kimi_cli/config.py:178-185]()
- **Credentials**: Managed via `OAuthRef` storage keys in the `credentials/` directory [src/kimi_cli/config.py:29-32]()
- **Hooks**: Lifecycle hooks defined in the `Config.hooks` list [src/kimi_cli/config.py:20-20]()
- **Background Tasks**: Runtime limits and behaviors defined in `BackgroundConfig` [src/kimi_cli/config.py:98-121]()

Sources: [docs/en/configuration/config-files.md:3-7](), [src/kimi_cli/config.py:20-20](), [src/kimi_cli/config.py:29-32](), [src/kimi_cli/config.py:98-121](), [src/kimi_cli/config.py:178-185]()

For details, see [Data Locations](#9.8).

---

# Page: Configuration File Structure

# Configuration File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [tests/core/test_config.py](tests/core/test_config.py)

</details>



This page documents the structure of the `config.toml` configuration file, which controls LLM providers, models, agent behavior, and external services. It covers the configuration schema, validation rules, loading/saving mechanisms (`load_config`, `save_config`), legacy JSON migration, and format rules implemented in `src/kimi_cli/config.py`.

For information about specific configuration sections (LLM providers, models, loop control), see [9.2](), [9.3](), and [9.4](). For OAuth authentication configuration, see [9.7](). For the complete directory structure including other files in `~/.kimi/`, see [9.8]().

## Configuration File Location and Format

The configuration file is located at `~/.kimi/config.toml` by default. The system supports both TOML and JSON formats, with TOML being the preferred format. A one-time automatic migration occurs from the legacy `config.json` to `config.toml` when the application starts [docs/en/configuration/config-files.md:5-19](), [src/kimi_cli/config.py:312-340]().

**Configuration File Resolution and Migration (`Natural Language` to `Code Entity` Space):**

Title: Configuration File Resolution and Migration Flow
```mermaid
graph LR
    A["UserConfigResolution"] -->|Calls| B["get_config_file()"]
    B -->|Resolves| C["get_share_dir()"]
    C -->|PointsTo| D["~/.kimi/config.toml"]
    
    E["load_config()"] --> F{"config_file provided?"}
    F -->|No| D
    F -->|Yes| G["CustomPath"]
    
    H["LegacyConfigJson"] -->|TriggeredBy| I["_migrate_json_config_to_toml()"]
    I -->|Writes| J["config.toml"]
    I -->|BacksUp| K["config.json.bak"]
```

Sources: `[src/kimi_cli/config.py:312-340]()`, `[src/kimi_cli/share.py:7-14]()`

The `get_config_file()` function returns the default configuration path, while `load_config()` accepts an optional custom path. If no configuration file exists at the default location, the system creates one with default values via `get_default_config()` [src/kimi_cli/config.py:211-218](), `[src/kimi_cli/config.py:343-346]()`.

Sources: `[src/kimi_cli/config.py:211-346]()`

## Configuration Schema Overview

The configuration structure is defined using Pydantic models in the `Config` class and its nested components. The top-level structure contains provider definitions, model definitions, loop control settings, and service configurations.

**Configuration Class Hierarchy:**

Title: Kimi CLI Configuration Class Hierarchy
```mermaid
graph TB
    Config["Config"]
    
    Config --> default_model["default_model: str"]
    Config --> default_thinking["default_thinking: bool"]
    Config --> default_yolo["default_yolo: bool"]
    Config --> default_editor["default_editor: str"]
    Config --> models["models: dict[str, LLMModel]"]
    Config --> providers["providers: dict[str, LLMProvider]"]
    Config --> loop_control["loop_control: LoopControl"]
    Config --> background["background: BackgroundConfig"]
    Config --> services["services: Services"]
    Config --> mcp["mcp: MCPConfig"]
    Config --> hooks["hooks: list[HookDef]"]
    
    LLMProvider["LLMProvider"]
    providers --> LLMProvider
    LLMProvider --> prov_type["type: ProviderType"]
    LLMProvider --> base_url["base_url: str"]
    LLMProvider --> api_key["api_key: SecretStr"]
    LLMProvider --> env["env: dict[str, str]"]
    LLMProvider --> custom_headers["custom_headers: dict"]
    LLMProvider --> oauth["oauth: OAuthRef"]
    
    LLMModel["LLMModel"]
    models --> LLMModel
    LLMModel --> model_provider["provider: str"]
    LLMModel --> model["model: str"]
    LLMModel --> max_context["max_context_size: int"]
    LLMModel --> capabilities["capabilities: set[ModelCapability]"]
    
    LoopControl["LoopControl"]
    loop_control --> LoopControl
    LoopControl --> max_steps["max_steps_per_turn: int"]
    LoopControl --> max_retries["max_retries_per_step: int"]
    LoopControl --> max_ralph["max_ralph_iterations: int"]
    LoopControl --> reserved["reserved_context_size: int"]
    LoopControl --> ratio["compaction_trigger_ratio: float"]
    
    BackgroundConfig["BackgroundConfig"]
    background --> BackgroundConfig
    
    Services["Services"]
    services --> Services
    Services --> moonshot_search["moonshot_search: MoonshotSearchConfig"]
    Services --> moonshot_fetch["moonshot_fetch: MoonshotFetchConfig"]
    
    MCPConfig["MCPConfig"]
    mcp --> MCPConfig
    MCPConfig --> client["client: MCPClientConfig"]
```

Sources: `[src/kimi_cli/config.py:186-210]()`, `[src/kimi_cli/config.py:35-54]()`, `[src/kimi_cli/config.py:60-73]()`, `[src/kimi_cli/config.py:75-96]()`, `[src/kimi_cli/config.py:162-169]()`

## Core Configuration Fields

### Top-Level Fields

The `Config` class defines several top-level fields that control default behavior:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `default_model` | `str` | `""` | Default model name to use when starting sessions |
| `default_thinking` | `bool` | `False` | Whether to enable thinking mode by default |
| `default_yolo` | `bool` | `False` | Whether to auto-approve all actions by default |
| `default_plan_mode` | `bool` | `False` | Default plan mode for new sessions |
| `default_editor` | `str` | `""` | Default external editor command (e.g., `"vim"`, `"code --wait"`) |
| `theme` | `Literal["dark", "light"]` | `"dark"` | Terminal color theme |
| `show_thinking_stream` | `bool` | `True` | Whether to stream raw reasoning text in live area |
| `models` | `dict[str, LLMModel]` | `{}` | Dictionary mapping model names to model configurations |
| `providers` | `dict[str, LLMProvider]` | `{}` | Dictionary mapping provider names to provider configurations |
| `loop_control` | `LoopControl` | `LoopControl()` | Agent execution loop control settings |
| `background` | `BackgroundConfig` | `BackgroundConfig()` | Background task runtime settings |
| `services` | `Services` | `Services()` | External service configurations |
| `mcp` | `MCPConfig` | `MCPConfig()` | MCP client configuration |
| `hooks` | `list[HookDef]` | `[]` | Lifecycle hook definitions |
| `merge_all_available_skills` | `bool` | `True` | Whether to merge skills from all brand directories |
| `telemetry` | `bool` | `True` | Whether to enable telemetry |
| `skip_afk_prompt_injection` | `bool` | `False` | Whether to suppress AFK mode system reminders |

Sources: `[src/kimi_cli/config.py:199-208]()`, `[tests/core/test_config.py:22-64]()`

The configuration also maintains metadata fields that are excluded from serialization:
- `is_from_default_location`: Boolean indicating whether config was loaded from `~/.kimi/config.toml` `[src/kimi_cli/config.py:189-193]()`.
- `source_file`: Path to the loaded configuration file (`None` when loaded from `--config` text) `[src/kimi_cli/config.py:194-198]()`.

Sources: `[src/kimi_cli/config.py:189-198]()`

### Provider Configuration

The `LLMProvider` model defines how to connect to an LLM service:

```toml
[providers.my_openai]
type = "openai_legacy"
base_url = "https://api.openai.com/v1"
api_key = "sk-..."

[providers.my_openai.custom_headers]
X-Custom-Header = "value"
```

**LLMProvider Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `type` | `ProviderType` | Provider type: `"kimi"`, `"openai_legacy"`, `"anthropic"`, `"gemini"`, etc. |
| `base_url` | `str` | API endpoint base URL |
| `api_key` | `SecretStr` | API key (serialized as plain text in JSON mode via `@field_serializer`) |
| `env` | `dict[str, str] \| None` | Environment variables to set before creating provider instance |
| `custom_headers` | `dict[str, str] \| None` | Additional HTTP headers for API requests |
| `reasoning_key` | `str \| None` | Field name for reasoning content (OpenAI-compatible) |
| `oauth` | `OAuthRef \| None` | Reference to OAuth credentials stored externally |

Sources: `[src/kimi_cli/config.py:35-59]()`, `[src/kimi_cli/llm.py:19-30]()`

### Model Configuration

The `LLMModel` model references a provider and specifies model-specific settings:

```toml
[models.gpt4]
provider = "my_openai"
model = "gpt-4-turbo"
max_context_size = 128000
capabilities = ["image_in"]
```

**LLMModel Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `provider` | `str` | Name of the provider (must exist in `providers` dict) |
| `model` | `str` | Model identifier as recognized by the provider |
| `max_context_size` | `int` | Maximum context window in tokens |
| `capabilities` | `set[ModelCapability] \| None` | Model capabilities: `"image_in"`, `"video_in"`, `"thinking"`, `"always_thinking"` |
| `display_name` | `str \| None` | Human-readable name for UI display |

Sources: `[src/kimi_cli/config.py:60-73]()`, `[src/kimi_cli/llm.py:32-32]()`

### Loop Control Configuration

The `LoopControl` section controls agent execution behavior and context management:

```toml
[loop_control]
max_steps_per_turn = 1000
max_retries_per_step = 3
max_ralph_iterations = 0
reserved_context_size = 50000
compaction_trigger_ratio = 0.85
```

**LoopControl Fields:**

| Field | Type | Range | Default | Description |
|-------|------|-------|---------|-------------|
| `max_steps_per_turn` | `int` | ≥1 | 1000 | Maximum steps in one agent turn (alias: `max_steps_per_run`) |
| `max_retries_per_step` | `int` | ≥1 | 3 | Maximum retries per step on errors |
| `max_ralph_iterations` | `int` | ≥-1 | 0 | Extra iterations after first turn in Ralph mode (-1 = unlimited) |
| `reserved_context_size` | `int` | ≥1000 | 50000 | Reserved tokens for LLM response generation |
| `compaction_trigger_ratio` | `float` | 0.5-0.99 | 0.85 | Context usage ratio threshold for auto-compaction |

Sources: `[src/kimi_cli/config.py:75-96]()`

Auto-compaction triggers when either condition is met:
- `context_tokens + reserved_context_size >= max_context_size`
- `context_tokens >= max_context_size * compaction_trigger_ratio` `[src/kimi_cli/config.py:89-95]()`

Sources: `[src/kimi_cli/config.py:75-96]()`

### Background Task Configuration

The `BackgroundConfig` section controls the runtime behavior of background processes started by the agent:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `max_running_tasks` | `int` | 4 | Maximum concurrent background tasks |
| `read_max_bytes` | `int` | 30000 | Max bytes to read from process output |
| `keep_alive_on_exit` | `bool` | False | Keep background tasks alive when CLI exits |
| `agent_task_timeout_s` | `int` | 900 | Maximum runtime in seconds for a background agent task |
| `worker_heartbeat_interval_ms`| `int` | 5000 | Interval for background worker heartbeats |
| `print_wait_ceiling_s` | `int` | 3600 | Hard ceiling for `--print` mode wait time |

Sources: `[src/kimi_cli/config.py:98-120]()`

### Services Configuration

The `Services` section configures external service integrations like Moonshot Search:

```toml
[services.moonshot_search]
base_url = "https://api.kimi.com/coding/v1/search"
api_key = "..."
```

Both `MoonshotSearchConfig` and `MoonshotFetchConfig` share the same structure:

| Field | Type | Description |
|-------|------|-------------|
| `base_url` | `str` | Service endpoint URL |
| `api_key` | `SecretStr` | Service API key |
| `custom_headers` | `dict[str, str] \| None` | Additional HTTP headers |
| `oauth` | `OAuthRef \| None` | OAuth credential reference |

Sources: `[src/kimi_cli/config.py:128-170]()`

## OAuth Credential References

The `OAuthRef` model allows storing sensitive OAuth credentials outside the configuration file:

```toml
[providers.my_provider.oauth]
storage = "file"
key = "moonshot_oauth"
```

**OAuthRef Fields:**

| Field | Type | Values | Description |
|-------|------|--------|-------------|
| `storage` | `Literal["keyring", "file"]` | `"keyring"`, `"file"` | Credential storage backend |
| `key` | `str` | - | Storage key to locate credentials |

Sources: `[src/kimi_cli/config.py:26-34]()`

## Configuration Loading and Validation

The configuration loading process includes format detection, validation, and migration:

**Configuration Loading and Validation Flow (`Natural Language` to `Code Entity` Space):**

Title: Configuration Loading and Validation Flow
```mermaid
graph TB
    Start["load_config()"] --> CheckProvided{"config_file provided?"}
    CheckProvided -->|No| DefaultPath["DefaultPath"]
    CheckProvided -->|Yes| CustomPath["CustomPath"]
    
    DefaultPath --> CheckDefault{"Is default location?"}
    CustomPath --> CheckDefault
    
    CheckDefault -->|Yes| CheckMigration{"Legacy config.json exists?"}
    CheckDefault -->|No| CheckExists
    
    CheckMigration -->|Yes| Migrate["_migrate_json_config_to_toml()"]
    CheckMigration -->|No| CheckExists{"File exists?"}
    
    Migrate --> CheckExists
    
    CheckExists -->|No| CreateDefault["get_default_config()"]
    CheckExists -->|Yes| ReadFile["ReadFile"]
    
    ReadFile --> DetectFormat{"File extension"}
    DetectFormat -->|.json| ParseJSON["json.loads()"]
    DetectFormat -->|other| ParseTOML["tomlkit.loads()"]
    
    ParseJSON --> Validate["Config.model_validate()"]
    ParseTOML --> Validate
    
    Validate --> ValidateModel["model_validator()"]
    ValidateModel --> SetMetadata["SetMetadata"]
    
    SetMetadata --> Return["Return Config Instance"]
```

Sources: `[src/kimi_cli/config.py:211-251]()`, `[src/kimi_cli/config.py:312-340]()`

### Validation Rules

The `Config` model includes post-validation checks in the `model_validator()` method:

1. **Default Model Validation**: If `default_model` is set, it must exist in the `models` dictionary.
2. **Provider Reference Validation**: Each model's `provider` field must reference an existing provider in the `providers` dictionary.

Sources: `[src/kimi_cli/config.py:221-236]()`

## Loading from String

The system supports loading configuration from a string (TOML or JSON) via the `load_config_from_string()` function. This is used when configuration is provided via the `--config` command-line argument `[src/kimi_cli/config.py:253-290]()`.

The function attempts JSON parsing first (`json.loads`), then falls back to TOML (`tomlkit.loads`) if JSON parsing fails `[src/kimi_cli/config.py:265-281]()`.

Sources: `[src/kimi_cli/config.py:253-290]()`

## Saving Configuration

The `save_config()` function writes configuration to disk with format detection based on file extension `[src/kimi_cli/config.py:293-309]()`. The serialization uses `model_dump(mode="json")`, which triggers the `@field_serializer` decorators on `SecretStr` fields to expose their underlying values in the file `[src/kimi_cli/config.py:55-57]`, `[src/kimi_cli/config.py:140-142]`, `[src/kimi_cli/config.py:157-159]()`.

Sources: `[src/kimi_cli/config.py:55-57]()`, `[src/kimi_cli/config.py:140-142]()`, `[src/kimi_cli/config.py:157-159]()`, `[src/kimi_cli/config.py:293-309]()`

## Format Migration

The private function `_migrate_json_config_to_toml()` automatically migrates from legacy `config.json` to `config.toml`:
1. Only runs when loading from the default location `[src/kimi_cli/config.py:314-316]()`.
2. Requires `config.json` to exist and `config.toml` to be absent `[src/kimi_cli/config.py:318-320]()`.
3. Backs up the original `config.json` to `config.json.bak` `[src/kimi_cli/config.py:335-336]()`.

Sources: `[src/kimi_cli/config.py:312-340]()`

---

# Page: LLM Provider Configuration

# LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/en/configuration/providers.md](docs/en/configuration/providers.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [docs/zh/configuration/providers.md](docs/zh/configuration/providers.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [tests/core/test_config.py](tests/core/test_config.py)

</details>



This page documents the LLM provider configuration system, including the `LLMProvider` model structure, supported provider types, configuration fields, and the provider instantiation process. Provider configuration defines how the system connects to different LLM APIs (OpenAI, Anthropic, Google GenAI, Kimi, etc.) through a unified abstraction layer provided by the `kosong` library.

For model-specific configuration (capabilities, context size), see [9.3 Model Configuration](). For OAuth authentication details, see [9.7 OAuth and Authentication](). For environment variable overrides, see [9.6 Environment Variables]().

## LLMProvider Model Structure

The `LLMProvider` class is a Pydantic model that defines the configuration schema for LLM providers [src/kimi_cli/config.py:35-59](). Each provider instance specifies connection details and authentication settings for a particular API endpoint.

Title: "LLM Configuration Model Relationships"
```mermaid
classDiagram
    class LLMProvider {
        +ProviderType type
        +str base_url
        +SecretStr api_key
        +dict env
        +dict custom_headers
        +str reasoning_key
        +OAuthRef oauth
        +dump_secret() str
    }
    
    class OAuthRef {
        +Literal["keyring", "file"] storage
        +str key
    }
    
    class Config {
        +dict~str,LLMProvider~ providers
        +dict~str,LLMModel~ models
        +str default_model
    }
    
    class LLMModel {
        +str provider
        +str model
        +int max_context_size
        +set~ModelCapability~ capabilities
    }
    
    LLMProvider --> OAuthRef : "uses optional oauth"
    Config --> LLMProvider : "manages providers"
    Config --> LLMModel : "manages models"
    LLMModel --> LLMProvider : "references by name"
```
Sources: [src/kimi_cli/config.py:26-59](), [src/kimi_cli/config.py:186-215]()

**LLMProvider Schema Fields**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `ProviderType` | Yes | Provider implementation type (e.g., "kimi", "openai_legacy") [src/kimi_cli/config.py:38-39]() |
| `base_url` | `str` | Yes | API endpoint base URL [src/kimi_cli/config.py:40-41]() |
| `api_key` | `SecretStr` | Yes | Authentication API key (redacted in logs) [src/kimi_cli/config.py:42-43]() |
| `env` | `dict[str, str]` | No | Environment variables to set before provider instantiation [src/kimi_cli/config.py:44-45]() |
| `custom_headers` | `dict[str, str]` | No | Additional HTTP headers for API requests [src/kimi_cli/config.py:46-47]() |
| `reasoning_key` | `str` | No | Message field name carrying reasoning content for OpenAI-compatible APIs. Applies to provider type `openai_legacy`. Defaults to `reasoning_content` when unset. Use an empty string to disable reasoning round-tripping. [src/kimi_cli/config.py:48-51]() |
| `oauth` | `OAuthRef` | No | Reference to OAuth credentials stored externally. [src/kimi_cli/config.py:52-53]() |

The `api_key` field uses Pydantic's `SecretStr` type to prevent accidental logging. When serialized to JSON, it uses the `dump_secret` serializer [src/kimi_cli/config.py:55-57]() to output the actual value.

Sources: [src/kimi_cli/config.py:26-59]()

## Supported Provider Types

The `ProviderType` literal defines all supported LLM provider implementations. Each type maps to a specific `ChatProvider` implementation in the `kosong` library [src/kimi_cli/llm.py:32-43]().

Title: "Provider Type to Kosong Implementation Mapping"
```mermaid
graph TB
    subgraph "ProductionProviders"
        KIMI["KimiProvider"]
        OPENAI_LEG["OpenAILegacyProvider"]
        OPENAI_RESP["OpenAIResponsesProvider"]
        ANTHROPIC["AnthropicProvider"]
        GEMINI["GoogleGenAIProvider"]
        VERTEXAI["VertexAIProvider"]
    end
    
    subgraph "TestingProviders"
        ECHO["EchoChatProvider"]
        SCRIPTED["ScriptedEchoChatProvider"]
        CHAOS["ChaosChatProvider"]
    end
    
    ProviderType --> KIMI
    ProviderType --> OPENAI_LEG
    ProviderType --> OPENAI_RESP
    ProviderType --> ANTHROPIC
    ProviderType --> GEMINI
    ProviderType --> VERTEXAI
    ProviderType --> ECHO
    ProviderType --> SCRIPTED
    ProviderType --> CHAOS
```
Sources: [src/kimi_cli/llm.py:32-43]()

**Provider Type Definitions**

| Provider Type | Description | Reference |
|---------------|-------------|-----------|
| `kimi` | Moonshot AI's Kimi models | [src/kimi_cli/llm.py:33]() |
| `openai_legacy` | OpenAI legacy completion API (compatible with many third-party services) | [src/kimi_cli/llm.py:34]() |
| `openai_responses` | Newer OpenAI Responses API format | [src/kimi_cli/llm.py:35]() |
| `anthropic` | Anthropic Claude API | [src/kimi_cli/llm.py:36]() |
| `gemini` / `google_genai` | Google Gemini API | [src/kimi_cli/llm.py:37-38]() |
| `vertexai` | Google Vertex AI integration | [src/kimi_cli/llm.py:39]() |

Sources: [src/kimi_cli/llm.py:32-43]()

## Provider Instantiation Flow

The system initializes LLM providers based on the `Config` model [src/kimi_cli/config.py:186-215](). The `create_llm` function handles the instantiation of the concrete `ChatProvider` from the configuration.

Title: "Provider Configuration Resolution and Instantiation"
```mermaid
sequenceDiagram
    participant CLI as "create_llm()"
    participant PRV as "LLMProvider"
    participant MDL as "LLMModel"
    participant OAUTH as "OAuthManager"
    participant KOSONG as "kosong.chat_provider"
    
    CLI->>PRV: Access configuration
    
    alt "oauth configured"
        CLI->>OAUTH: resolve_api_key(api_key, oauth_ref)
        OAUTH-->>CLI: resolved_token
    else "standard api_key"
        CLI->>PRV: api_key.get_secret_value()
    end
    
    CLI->>CLI: augment_provider_with_env_vars()
    
    alt "provider.type == 'kimi'"
        CLI->>KOSONG: Instantiate Kimi(model, base_url, api_key, ...)
    else "provider.type == 'anthropic'"
        CLI->>KOSONG: Instantiate Anthropic(model, base_url, api_key, ...)
    end
    
    CLI-->>CLI: Return LLM(chat_provider, max_context_size, ...)
```
Sources: [src/kimi_cli/llm.py:1-210]()

**Key Instantiation Logic**

1.  **OAuth Resolution**: If the `oauth` field is present in the `LLMProvider` [src/kimi_cli/config.py:52-53](), the instantiation logic uses the `OAuthManager` to resolve the credential from secure storage.
2.  **Environment Augmentation**: Before instantiation, `augment_provider_with_env_vars` is called to override provider and model settings with environment variables like `KIMI_BASE_URL` or `KIMI_API_KEY` [src/kimi_cli/llm.py:11]().
3.  **Generation Kwargs**: For the `kimi` provider, specific environment variables like `KIMI_MODEL_TEMPERATURE`, `KIMI_MODEL_TOP_P`, and `KIMI_MODEL_MAX_COMPLETION_TOKENS` are injected as generation parameters.

Sources: [src/kimi_cli/config.py:26-59](), [src/kimi_cli/llm.py:1-210]()

## Configuration Fields Details

### `reasoning_key`
Specific to the `openai_legacy` provider type. It defines which field in the JSON response carries reasoning/thinking content. It defaults to `reasoning_content` [src/kimi_cli/config.py:48-51](). This allows the CLI to extract reasoning strings from non-standard OpenAI-compatible providers.

### `base_url`
The API base URL for the provider. For Kimi, this is typically set via configuration or environment defaults [src/kimi_cli/config.py:40-41]().

### `custom_headers`
A dictionary of key-value pairs added to outgoing HTTP requests [src/kimi_cli/config.py:46-47](). This is useful for passing organization IDs, proxy auth, or custom tracking headers required by API gateways.

### `env`
A dictionary of environment variables set locally before creating the provider instance [src/kimi_cli/config.py:44-45](). This is primarily used for providers that rely on specific library-level environment variables (e.g., Vertex AI project settings).

Sources: [src/kimi_cli/config.py:35-59]()

## OAuth and External Services

The configuration for external services (Search and Fetch) mirrors the LLM provider structure, supporting `base_url`, `api_key`, and `oauth` references [src/kimi_cli/config.py:128-169]().

-   **Moonshot Search**: Configured via `services.moonshot_search` [src/kimi_cli/config.py:165-166]().
-   **Moonshot Fetch**: Configured via `services.moonshot_fetch` [src/kimi_cli/config.py:167-168]().

When using the `/login` command to authenticate with the Kimi Code platform, these services are automatically configured to use the resolved OAuth tokens.

Sources: [src/kimi_cli/config.py:128-169]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/en/configuration/env-vars.md](docs/en/configuration/env-vars.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [docs/zh/configuration/env-vars.md](docs/zh/configuration/env-vars.md)
- [packages/kosong/src/kosong/chat_provider/kimi.py](packages/kosong/src/kosong/chat_provider/kimi.py)
- [packages/kosong/tests/api_snapshot_tests/test_kimi.py](packages/kosong/tests/api_snapshot_tests/test_kimi.py)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [src/kimi_cli/llm.py](src/kimi_cli/llm.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tests/core/test_create_llm.py](tests/core/test_create_llm.py)
- [tests/e2e/test_kimi_empty_tool_call_content_e2e.py](tests/e2e/test_kimi_empty_tool_call_content_e2e.py)

</details>



This section details the `LLMModel` schema, model capabilities (`thinking`, `image_in`, `video_in`, `always_thinking`), `max_context_size` token limits, automatic capability derivation, environment variable overrides, and runtime model instantiation. For provider connection parameters and API endpoints, see [LLM Provider Configuration](9.2). For interactive reasoning toggles, see [Thinking Mode](10.1).

## LLMModel Structure

The `LLMModel` class is a Pydantic model defined in `src/kimi_cli/config.py` that specifies the configuration for an individual language model instance [src/kimi_cli/config.py:60-73](). Each entry in the `models` TOML table maps a user-defined model handle to its provider binding, identifier, and capability constraints.

### Model Configuration Data Flow

```mermaid
graph TB
    subgraph "TOML Configuration"
        ModelsDict["[models] Table"]
    end
    
    subgraph "Code Entity Space: Config and LLM Classes"
        LLMModelCls["LLMModel Class<br/>src/kimi_cli/config.py:60"]
        ConfigValidator["Config.model_validator()<br/>src/kimi_cli/config.py:228"]
        DeriveCaps["derive_model_capabilities()<br/>src/kimi_cli/llm.py:240"]
        AugmentEnv["augment_provider_with_env_vars()<br/>src/kimi_cli/llm.py:59"]
        CreateLLM["create_llm()<br/>src/kimi_cli/llm.py:109"]
    end
    
    ModelsDict -->|parses to| LLMModelCls
    LLMModelCls -->|validated by| ConfigValidator
    LLMModelCls -->|processed by| DeriveCaps
    LLMModelCls -->|modified by| AugmentEnv
    ConfigValidator --> CreateLLM
    DeriveCaps --> CreateLLM
    AugmentEnv --> CreateLLM
```
Sources: [src/kimi_cli/config.py:60-74](), [src/kimi_cli/config.py:228-232](), [src/kimi_cli/llm.py:53-59]()

## Model Configuration Fields

### provider
The `provider` field references a provider name defined within the `providers` configuration table, linking the model to its connection endpoint and authentication profile [src/kimi_cli/config.py:63-64]().

```toml
[models.my-kimi]
provider = "kimi-prod"  # References [providers.kimi-prod]
model = "kimi-for-coding"
max_context_size = 1000000
```

During initialization, `Config.model_validator()` ensures that any referenced `provider` exists in the active configuration [src/kimi_cli/config.py:228-232]().

Sources: [src/kimi_cli/config.py:63-64](), [src/kimi_cli/config.py:228-232]()

### model
The `model` field defines the exact model identifier expected by the provider's API backend [src/kimi_cli/config.py:65-66]() (e.g., `"kimi-for-coding"`, `"claude-3-5-sonnet-20241022"`, `"gpt-4o"`). It is also used by `derive_model_capabilities()` for heuristic capability detection [src/kimi_cli/llm.py:240-248]().

Sources: [src/kimi_cli/config.py:65-66](), [src/kimi_cli/llm.py:240-248]()

### max_context_size
The `max_context_size` field specifies the absolute token window limit for the model [src/kimi_cli/config.py:67-68](). It serves as the baseline for context compaction and token budgeting. 

Auto-compaction is triggered when:
- `context_tokens + reserved_context_size >= max_context_size` [src/kimi_cli/config.py:88-91](), or
- `context_tokens >= max_context_size * compaction_trigger_ratio` [src/kimi_cli/config.py:92-95]()

Sources: [src/kimi_cli/config.py:67-68](), [src/kimi_cli/config.py:75-96]()

### capabilities
The `capabilities` field accepts an optional set of model capability literals [src/kimi_cli/config.py:69-70](). If omitted, capabilities are automatically derived from the model name string.

### Capability to Code Entity Mapping

```mermaid
graph LR
    subgraph "ModelCapability Literals"
        ImageIn["image_in"]
        VideoIn["video_in"]
        Thinking["thinking"]
        AlwaysThinking["always_thinking"]
    end
    
    subgraph "Code Entity Space: Handlers & Tools"
        ReadMediaFile["ReadMediaFile tool<br/>src/kimi_cli/tools/file.py"]
        ThinkingToggle["with_thinking()<br/>src/kimi_cli/llm.py:109"]
        ContentCheck["ContentPart validation<br/>src/kimi_cli/llm.py:45"]
    end
    
    ImageIn --> ReadMediaFile
    VideoIn --> ReadMediaFile
    Thinking --> ThinkingToggle
    AlwaysThinking --> ThinkingToggle
    
    ImageIn --> ContentCheck
    VideoIn --> ContentCheck
```

| Capability | Description | Effect on Runtime & Tools |
|------------|-------------|---------------------------|
| `image_in` | Model accepts image inputs | Enables image attachments (`ImageURLPart`) processing [src/kimi_cli/llm.py:45]() |
| `video_in` | Model accepts video inputs | Enables video attachments (`VideoURLPart`) processing [src/kimi_cli/llm.py:45]() |
| `thinking` | Model supports reasoning mode | Enables `/model thinking` interactive toggle [src/kimi_cli/llm.py:45]() |
| `always_thinking` | Model requires reasoning always | Forces thinking mode on by default, bypassing toggles [src/kimi_cli/llm.py:45]() |

Sources: [src/kimi_cli/config.py:69-70](), [src/kimi_cli/llm.py:45-46]()

### display_name
The `display_name` field supplies a human-friendly name rendered in the welcome panel, status bar, and `/model` picker [src/kimi_cli/config.py:71-72](). If unset, it falls back to `model`. For OAuth-authenticated managed models, this field is auto-refreshed from the provider's `/models` endpoint at startup [src/kimi_cli/config.py:71-72]().

Sources: [src/kimi_cli/config.py:71-72]()

## Automatic Capability Derivation

When `capabilities` is not explicitly declared, the `derive_model_capabilities()` function assigns capabilities based on name matching rules [src/kimi_cli/llm.py:240-248]().

### Derivation Logic Flow

```mermaid
graph TD
    Start["derive_model_capabilities(model)"]
    
    Start --> InitCaps["capabilities = set(model.capabilities or ())"]
    
    InitCaps --> CheckThinking{"model.model contains<br/>'thinking' or 'reason'?"}
    
    CheckThinking -->|Yes| AddAlways["Add 'thinking'<br/>Add 'always_thinking'"]
    CheckThinking -->|No| CheckKimi{"model.model is<br/>'kimi-for-coding' or<br/>'kimi-code'?"}
    
    CheckKimi -->|Yes| AddKimiCaps["Add 'thinking'<br/>Add 'image_in'<br/>Add 'video_in'"]
    CheckKimi -->|No| Return["Return capabilities"]
    
    AddAlways --> Return
    AddKimiCaps --> Return
```

**Derivation Rules:**
1. **Explicit configuration**: Retains any capability tags explicitly provided in `LLMModel.capabilities` [src/kimi_cli/llm.py:241]().
2. **Reasoning heuristic**: If the model identifier contains `"thinking"` or `"reason"`, both `"thinking"` and `"always_thinking"` are added [src/kimi_cli/llm.py:244-245]().
3. **Kimi coding models**: If the model identifier is `"kimi-for-coding"` or `"kimi-code"`, it receives `"thinking"`, `"image_in"`, and `"video_in"` [src/kimi_cli/llm.py:246-247]().

Sources: [src/kimi_cli/llm.py:240-248]()

## Environment Variable Overrides

Runtime settings can be overridden via environment variables handled by `augment_provider_with_env_vars()` [src/kimi_cli/llm.py:59-97]().

| Environment Variable | Target Configuration Field | Description |
|---------------------|----------------------------|-------------|
| `KIMI_MODEL_NAME` | `model` | Overrides model identifier string [src/kimi_cli/llm.py:75-77]() |
| `KIMI_MODEL_MAX_CONTEXT_SIZE` | `max_context_size` | Overrides max token limit integer [src/kimi_cli/llm.py:78-80]() |
| `KIMI_MODEL_CAPABILITIES` | `capabilities` | Comma-separated list of capabilities (e.g. `thinking,image_in`) [src/kimi_cli/llm.py:81-88]() |
| `KIMI_MODEL_TEMPERATURE` | Generation parameter | Sets temperature randomness [docs/en/configuration/env-vars.md:64-70]() |
| `KIMI_MODEL_TOP_P` | Generation parameter | Sets nucleus sampling top_p [docs/en/configuration/env-vars.md:72-78]() |
| `KIMI_MODEL_MAX_COMPLETION_TOKENS` | Generation parameter | Explicit hard cap for `max_completion_tokens` [docs/en/configuration/env-vars.md:80-92]() |
| `KIMI_MODEL_THINKING_KEEP` | Moonshot `thinking.keep` | Preserved thinking switch across turns [docs/en/configuration/env-vars.md:94-102]() |

Sources: [src/kimi_cli/llm.py:59-97](), [docs/en/configuration/env-vars.md:11-22](), [docs/en/configuration/env-vars.md:80-93](), [docs/en/configuration/env-vars.md:94-102]()

## Model Usage in LLM Creation

The `create_llm()` factory function converts configuration structures into an operational `LLM` container object [src/kimi_cli/llm.py:109-238]().

### create_llm Implementation Logic

```mermaid
graph TB
    Input["create_llm() Function"]
    
    Input --> ResolveKey["Resolve API key via OAuthManager"]
    
    ResolveKey --> CreateProvider{"Match provider.type"}
    
    CreateProvider -->|kimi| KimiProvider["Kimi class<br/>packages/kosong/src/kosong/chat_provider/kimi.py:67"]
    CreateProvider -->|anthropic| AnthropicProvider["Anthropic provider class"]
    CreateProvider -->|openai_legacy| OpenAILegacy["OpenAILegacy provider class"]
    CreateProvider -->|openai_responses| OpenAIResponses["OpenAIResponses provider class"]
    CreateProvider -->|gemini| GeminiProvider["GoogleGenAI provider class"]
    
    KimiProvider --> Derive["derive_model_capabilities()"]
    OpenAIResponses --> Derive
    
    Derive --> ApplyThinking{"Apply thinking mode?"}
    
    ApplyThinking -->|always_thinking| ForceThinking["with_thinking('high')"]
    ApplyThinking -->|thinking=True| EnableThinking["with_thinking('high')"]
    
    ForceThinking --> BuildLLM["Return LLM dataclass<br/>src/kimi_cli/llm.py:53"]
```

The resulting `LLM` dataclass bundles the active `ChatProvider`, `max_context_size`, and resolved `capabilities` [src/kimi_cli/llm.py:53-59](). Completion token limits are computed dynamically via `compute_max_completion_tokens()` to guarantee fitting within the remaining context budget [src/kimi_cli/llm.py:181-196]().

Sources: [src/kimi_cli/llm.py:53-59](), [src/kimi_cli/llm.py:109-238](), [packages/kosong/src/kosong/chat_provider/kimi.py:67-101]()

---

# Page: Loop Control and Limits

# Loop Control and Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/approval_runtime/runtime.py](src/kimi_cli/approval_runtime/runtime.py)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [tests/acp/test_session_notifications.py](tests/acp/test_session_notifications.py)
- [tests/core/test_approval_runtime.py](tests/core/test_approval_runtime.py)
- [tests/core/test_config.py](tests/core/test_config.py)
- [tests/core/test_kimisoul_ralph_loop.py](tests/core/test_kimisoul_ralph_loop.py)
- [tests/core/test_kimisoul_retry_recovery.py](tests/core/test_kimisoul_retry_recovery.py)
- [tests/core/test_kimisoul_steer.py](tests/core/test_kimisoul_steer.py)
- [tests/core/test_notifications.py](tests/core/test_notifications.py)

</details>



This document describes the `LoopControl` configuration system, which governs the agent execution loop behavior and automatic context management. These settings control how many steps the agent can take per turn, retry behavior, and when auto-compaction is triggered to keep context within model limits.

For information about context compaction mechanics, see [7.3 Context Compaction](). For agent loop execution details, see [3.2 KimiSoul and Agent Execution Loop]().

## Purpose and Scope

The `LoopControl` configuration provides safety limits and performance tuning for the agent's execution loop. It prevents infinite loops, manages LLM context size, and controls multi-turn behavior. All settings are configured in the `[loop_control]` section of `config.toml` and affect all agent sessions. 

Sources: [src/kimi_cli/config.py:75-96](), [docs/en/configuration/config-files.md:150-161]()

## LoopControl Configuration Class

The `LoopControl` class is a Pydantic model defined in `src/kimi_cli/config.py` that validates and stores loop control parameters. It is part of the main `Config` object and is initialized with defaults optimized for coding tasks. 

### Loop Control Entity Mapping

This diagram associates the natural language concepts of loop control with the specific code entities in `src/kimi_cli/config.py` and the execution context in `src/kimi_cli/soul/kimisoul.py`.

Title: "Loop Control Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        TurnLimit["Turn Step Limit"]
        RetryPolicy["Retry Policy"]
        CompactionLogic["Auto-Compaction Logic"]
        RalphMode["Ralph Mode Iterations"]
        SideQuestion["Side Question Control"]
    end

    subgraph "Code Entity Space (src/kimi_cli/config.py)"
        LC["class LoopControl"]
        MSPT["max_steps_per_turn"]
        MRPS["max_retries_per_step"]
        MRI["max_ralph_iterations"]
        RCS["reserved_context_size"]
        CTR["compaction_trigger_ratio"]
    end

    subgraph "Execution Space"
        KS["class KimiSoul (src/kimi_cli/soul/kimisoul.py)"]
        AL["_agent_loop()"]
        STEP["_step()"]
        BTW["execute_side_question() (src/kimi_cli/soul/btw.py)"]
        BMAX["_BTW_MAX_TURNS"]
    end

    TurnLimit --> MSPT
    RetryPolicy --> MRPS
    CompactionLogic --> RCS
    CompactionLogic --> CTR
    RalphMode --> MRI
    SideQuestion --> BMAX

    LC --> KS
    MSPT -.-> AL
    MRPS -.-> STEP
    MRI -.-> AL
    RCS -.-> STEP
    CTR -.-> STEP
    BMAX -.-> BTW
```

Sources: [src/kimi_cli/config.py:75-96](), [src/kimi_cli/soul/btw.py:33-33]()

## Step Limits

### max_steps_per_turn

The `max_steps_per_turn` field limits the maximum number of LLM inference steps within a single turn. Each step represents one call to the LLM, which may result in tool calls.

| Field | Type | Default | Constraints | Aliases |
|-------|------|---------|-------------|---------|
| `max_steps_per_turn` | `int` | 1000 | ≥ 1 | `max_steps_per_run` |

**Behavior:**
- The agent loop increments a step counter each time a step is executed.
- When the counter reaches `max_steps_per_turn`, the loop exits.
- It supports the `max_steps_per_run` alias for backward compatibility during configuration loading via `AliasChoices`. 

Sources: [src/kimi_cli/config.py:78-83](), [tests/core/test_config.py:107-121](), [docs/en/configuration/config-files.md:156-156]()

### max_retries_per_step

The `max_retries_per_step` field controls how many times a failed LLM step will be retried before giving up. This handles transient errors like rate limits or network issues.

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `max_retries_per_step` | `int` | 3 | ≥ 1 |

**Behavior:**
- Applied to individual step calls within the agent loop.
- Retries on transient exceptions such as API connection errors or rate limits. 

Sources: [src/kimi_cli/config.py:84-85](), [docs/en/configuration/config-files.md:157-157](), [tests/core/test_kimisoul_retry_recovery.py:85-86]()

## Ralph Mode Control

### max_ralph_iterations

The `max_ralph_iterations` field controls automatic multi-turn execution in "Ralph mode" (continuous agent operation without user intervention).

| Field | Type | Default | Constraints | Special Values |
|-------|------|---------|-------------|----------------|
| `max_ralph_iterations` | `int` | 0 | ≥ -1 | -1 = unlimited |

**Behavior:**
- `0` (default): Ralph mode disabled, agent runs only the current turn.
- `N > 0`: After completing the first turn, the agent automatically starts N additional turns if the task is not finished. 
- `-1`: Unlimited iterations until the agent decides it's finished or hits another safety limit.

Sources: [src/kimi_cli/config.py:86-87](), [docs/en/configuration/config-files.md:158-158](), [tests/core/test_kimisoul_ralph_loop.py:195-196]()

## Context Management and Auto-Compaction

The `LoopControl` configuration includes two fields that govern when automatic context compaction is triggered. Auto-compaction prevents context overflow by summarizing old messages.

### reserved_context_size

The `reserved_context_size` field specifies how many tokens to reserve for the LLM's response generation.

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `reserved_context_size` | `int` | 50,000 | ≥ 1,000 |

**Behavior:**
- Creates a safety buffer in the context window.
- Auto-compaction triggers when `context_tokens + reserved_context_size >= max_context_size` or via the ratio check. 

Sources: [src/kimi_cli/config.py:88-91](), [tests/core/test_config.py:102-106](), [docs/en/configuration/config-files.md:159-159]()

### compaction_trigger_ratio

The `compaction_trigger_ratio` field defines a percentage threshold of the maximum context size.

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `compaction_trigger_ratio` | `float` | 0.85 | 0.5 ≤ x ≤ 0.99 |

**Behavior:**
- Expressed as a decimal (0.85 = 85%).
- Auto-compaction triggers when `context_tokens >= max_context_size * compaction_trigger_ratio`. 

Sources: [src/kimi_cli/config.py:92-95](), [tests/core/test_config.py:127-144](), [docs/en/configuration/config-files.md:160-160]()

### Auto-Compaction Trigger Logic

The system evaluates two conditions to decide if context should be compacted. The implementation of this check is found in `should_auto_compact`. 

Title: "Auto-Compaction Logic Flow"
```mermaid
flowchart TD
    subgraph "Condition Evaluation (src/kimi_cli/soul/compaction.py)"
        A["context_tokens"] --> B{"Check Ratio"}
        B -- "tokens >= max * ratio" --> C["Trigger Compaction"]
        B -- "No" --> D{"Check Reserved"}
        D -- "tokens + reserved >= max" --> C
        D -- "No" --> E["Proceed with Step"]
    end

    subgraph "Code Entities (src/kimi_cli/config.py)"
        ratio["compaction_trigger_ratio"] -.-> B
        reserved["reserved_context_size"] -.-> D
    end

    subgraph "Model Entity (src/kimi_cli/config.py)"
        max_ctx["LLMModel.max_context_size"] -.-> B
        max_ctx -.-> D
    end
```

Sources: [src/kimi_cli/config.py:88-95](), [src/kimi_cli/config.py:60-73](), [src/kimi_cli/soul/compaction.py:60-76]()

## Side Question Limits (/btw)

Side questions initiated via the `/btw` command have a hardcoded turn limit to prevent runaway tool usage, as they are intended for text-only reasoning.

| Constant | Value | Purpose |
|----------|-------|---------|
| `_BTW_MAX_TURNS` | 2 | Max turns for a side question. |

**Behavior:**
- Uses `_DenyAllToolset` to advertise tools for prompt cache hits but rejects execution with a `denied` message. 
- If the LLM attempts a tool call on Turn 1, the rejection is fed back, and Turn 2 provides a second chance for a text-only response. 
- `_DenyAllToolset` ensures the system prompt and tool definitions remain identical to the main loop to maximize prompt cache hits. 

Sources: [src/kimi_cli/soul/btw.py:33-33](), [src/kimi_cli/soul/btw.py:54-73](), [src/kimi_cli/soul/btw.py:102-181]()

## Background Limits

The `[background]` section in `config.toml` defines limits and behaviors for tasks running in the background. These tasks are typically launched via the `Shell` tool or the `Agent` tool with `run_in_background=true`. 

The `BackgroundConfig` class in `src/kimi_cli/config.py` defines these settings. 

| Field | Type | Default | Constraints | Description |
|---|---|---|---|---|
| `max_running_tasks` | `int` | 4 | ≥ 1 | Maximum number of background tasks that can run concurrently. |
| `read_max_bytes` | `int` | 30,000 | ≥ 1,024 | Maximum bytes to read from background task output for display. |
| `notification_tail_lines` | `int` | 20 | ≥ 1 | Number of tail lines to include in task completion notifications. |
| `notification_tail_chars` | `int` | 3,000 | ≥ 256 | Number of tail characters to include in task completion notifications. |
| `wait_poll_interval_ms` | `int` | 500 | ≥ 50 | Polling interval in milliseconds for waiting on background tasks. |
| `worker_heartbeat_interval_ms` | `int` | 5,000 | ≥ 100 | Interval in milliseconds for background workers to send heartbeats. |
| `worker_stale_after_ms` | `int` | 15,000 | ≥ 1,000 | Time in milliseconds after which a worker is considered stale if no heartbeat is received. |
| `kill_grace_period_ms` | `int` | 2,000 | ≥ 100 | Grace period in milliseconds for background shell workers to terminate after receiving SIGTERM before being forcefully killed. Agent tasks are handled differently and do not use this grace period. |
| `keep_alive_on_exit` | `bool` | `false` | | If `true`, background tasks continue running when the CLI exits. Default is to kill all background tasks on exit. |
| `agent_task_timeout_s` | `int` | 900 | ≥ 60 | Maximum runtime in seconds for a background agent task. Tasks exceeding this timeout are marked as failed. |
| `print_wait_ceiling_s` | `int` | 3,600 | ≥ 1 | Hard ceiling in seconds for how long `--print` mode waits for background tasks to complete before killing them and exiting. The effective wait time is capped by this value. |

Sources: [src/kimi_cli/config.py:98-120](), [docs/en/configuration/config-files.md:163-172](), [docs/zh/configuration/config-files.md:166-173]()

## Configuration Structure

The `LoopControl` parameters are nested within the main `Config` model.

Title: "Config and LoopControl Relationship"
```mermaid
classDiagram
    class Config {
        +LoopControl loop_control
        +dict models
        +dict providers
        +default_yolo bool
        +BackgroundConfig background
    }
    class LoopControl {
        +int max_steps_per_turn
        +int max_retries_per_step
        +int max_ralph_iterations
        +int reserved_context_size
        +float compaction_trigger_ratio
    }
    class BackgroundConfig {
        +int max_running_tasks
        +int read_max_bytes
        +int notification_tail_lines
        +int notification_tail_chars
        +int wait_poll_interval_ms
        +int worker_heartbeat_interval_ms
        +int worker_stale_after_ms
        +int kill_grace_period_ms
        +bool keep_alive_on_exit
        +int agent_task_timeout_s
        +int print_wait_ceiling_s
    }
    Config *-- LoopControl
    Config *-- BackgroundConfig
```

Sources: [src/kimi_cli/config.py:186-210](), [src/kimi_cli/config.py:98-120](), [tests/core/test_config.py:22-64]()

## Interaction with Other Systems

| System | Interaction | Reference |
|--------|-------------|-----------|
| **Context Compaction** | Triggers based on `reserved_context_size` and `compaction_trigger_ratio`. | [7.3 Context Compaction]() |
| **Agent Loop** | Enforces `max_steps_per_turn` and handles `max_retries_per_step`. | [3.2 Agent Execution Loop]() |
| **LLM Providers** | `max_context_size` from `LLMModel` is the baseline for compaction calculations. | [9.3 Model Configuration]() |
| **Background Tasks** | Background agent tasks have a timeout defined by `agent_task_timeout_s` (default 900s). | [src/kimi_cli/config.py:113-114]() |

Sources: [src/kimi_cli/config.py:75-96](), [src/kimi_cli/config.py:113-114](), [src/kimi_cli/soul/compaction.py:60-76]()

---

# Page: Services Configuration

# Services Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/config-files.md](docs/en/configuration/config-files.md)
- [docs/zh/configuration/config-files.md](docs/zh/configuration/config-files.md)
- [src/kimi_cli/config.py](src/kimi_cli/config.py)
- [src/kimi_cli/tools/__init__.py](src/kimi_cli/tools/__init__.py)
- [src/kimi_cli/tools/web/fetch.py](src/kimi_cli/tools/web/fetch.py)
- [src/kimi_cli/tools/web/search.py](src/kimi_cli/tools/web/search.py)
- [tests/core/test_config.py](tests/core/test_config.py)

</details>



This page documents the external service integrations configured in Kimi CLI, including Moonshot Search, Moonshot Fetch, and MCP client settings. These services enable tools to access external capabilities like web search and URL fetching.

For general configuration structure, see [9.1 Configuration File Structure](). For OAuth credential management used by services, see [9.7 OAuth and Authentication](). For MCP server configuration (distinct from MCP client settings), see the `mcp.json` file documented in [9.8 Data Locations]().

## Configuration Structure

The `Services` configuration is defined in the `config.toml` file under the `[services]` section [src/kimi_cli/config.py:162-169](). It contains optional configurations for external services that enhance tool capabilities.

**Services Configuration Schema**

```mermaid
classDiagram
    class Services["Services"] {
        +MoonshotSearchConfig moonshot_search
        +MoonshotFetchConfig moonshot_fetch
    }
    
    class MoonshotSearchConfig["MoonshotSearchConfig"] {
        +str base_url
        +SecretStr api_key
        +dict[str,str] custom_headers
        +OAuthRef oauth
    }
    
    class MoonshotFetchConfig["MoonshotFetchConfig"] {
        +str base_url
        +SecretStr api_key
        +dict[str,str] custom_headers
        +OAuthRef oauth
    }
    
    class OAuthRef["OAuthRef"] {
        +Literal["keyring","file"] storage
        +str key
    }
    
    class MCPConfig["MCPConfig"] {
        +MCPClientConfig client
    }
    
    class MCPClientConfig["MCPClientConfig"] {
        +int tool_call_timeout_ms
    }
    
    class Config["Config"] {
        +Services services
        +MCPConfig mcp
    }
    
    Services --> MoonshotSearchConfig
    Services --> MoonshotFetchConfig
    MoonshotSearchConfig --> OAuthRef
    MoonshotFetchConfig --> OAuthRef
    Config --> Services
    Config --> MCPConfig
    MCPConfig --> MCPClientConfig
```

Sources: [src/kimi_cli/config.py:26-34](), [src/kimi_cli/config.py:128-144](), [src/kimi_cli/config.py:145-161](), [src/kimi_cli/config.py:162-185]()

## Moonshot Search Configuration

`MoonshotSearchConfig` enables the `SearchWeb` tool to perform web searches using the Moonshot Search service [src/kimi_cli/tools/web/search.py:41-49](). When this configuration is absent, the `SearchWeb` tool is skipped during tool loading by raising a `SkipThisTool` exception [src/kimi_cli/tools/__init__.py:11-14]().

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `base_url` | `str` | Yes | Base URL for the Moonshot Search API endpoint |
| `api_key` | `SecretStr` | Yes | API key for authentication (masked in JSON output) |
| `custom_headers` | `dict[str, str]` | No | Additional HTTP headers to include in requests |
| `oauth` | `OAuthRef` | No | Reference to OAuth credentials stored externally |

### Example Configuration

```toml
[services.moonshot_search]
base_url = "https://api.kimi.com/coding/v1/search"
api_key = "sk-..."
custom_headers = { "X-Custom-Header" = "value" }

[services.moonshot_search.oauth]
storage = "file"
key = "moonshot_search_token"
```

Sources: [src/kimi_cli/config.py:128-144](), [src/kimi_cli/tools/web/search.py:46-55](), [docs/en/configuration/config-files.md:80-83]()

## Moonshot Fetch Configuration

`MoonshotFetchConfig` enables the `FetchURL` tool to retrieve web page content using the Moonshot Fetch service [src/kimi_cli/tools/web/fetch.py:22-31](). This configuration is used to prioritize service-based fetching over local HTTP GET methods [src/kimi_cli/tools/web/fetch.py:34-40]().

### Configuration Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `base_url` | `str` | Yes | Base URL for the Moonshot Fetch API endpoint |
| `api_key` | `SecretStr` | Yes | API key for authentication (masked in JSON output) |
| `custom_headers` | `dict[str, str]` | No | Additional HTTP headers to include in requests |
| `oauth` | `OAuthRef` | No | Reference to OAuth credentials stored externally |

### Example Configuration

```toml
[services.moonshot_fetch]
base_url = "https://api.kimi.com/coding/v1/fetch"
api_key = "sk-..."
```

Sources: [src/kimi_cli/config.py:145-161](), [docs/en/configuration/config-files.md:84-87]()

## MCP Client Configuration

`MCPClientConfig` controls behavior of the MCP (Model Context Protocol) client when interacting with external MCP servers [src/kimi_cli/config.py:171-176](). This is distinct from the list of configured MCP servers, which are managed separately in `mcp.json`.

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `tool_call_timeout_ms` | `int` | `60000` | Timeout for MCP tool calls in milliseconds (1 minute default) |

### Example Configuration

```toml
[mcp.client]
tool_call_timeout_ms = 120000  # 2 minutes
```

Sources: [src/kimi_cli/config.py:171-177](), [src/kimi_cli/config.py:178-185](), [docs/en/configuration/config-files.md:88-90]()

## OAuth Integration

Services can authenticate using OAuth credentials instead of static API keys [src/kimi_cli/config.py:52](). When an `oauth` field is configured, the credential is resolved at runtime through the `OAuthManager` available via the `Runtime` [src/kimi_cli/tools/web/search.py:60-61]().

**OAuth Resolution Flow**

```mermaid
sequenceDiagram
    participant Tool as "SearchWeb"
    participant Runtime as "Runtime"
    participant OAuthMgr as "OAuthManager"
    participant Storage as "FileTokenStorage"
    participant Service as "ExternalService"
    
    Tool->>Runtime: "Access config"
    Runtime->>Tool: "MoonshotSearchConfig"
    Tool->>Runtime: "runtime.oauth.resolve_api_key()"
    Runtime->>OAuthMgr: "resolve_api_key(api_key, oauth_ref)"
    
    alt "oauth_ref is None"
        OAuthMgr->>Tool: "Return api_key.get_secret_value()"
    else "oauth_ref exists"
        OAuthMgr->>Storage: "get_token(oauth_ref.key)"
        Storage->>OAuthMgr: "OAuth token"
        OAuthMgr->>Tool: "Return token"
    end
    
    Tool->>Service: "HTTP POST with Authorization: Bearer {token}"
    Service->>Tool: "Response"
```

Sources: [src/kimi_cli/tools/web/search.py:60-65](), [src/kimi_cli/config.py:26-34](), [src/kimi_cli/tools/web/fetch.py:131-133]()

## Service Consumption by Tools

Tools consume service configurations through dependency injection during initialization [src/kimi_cli/tools/web/search.py:46-55](). If a required service (like Search) is not configured, the tool raises `SkipThisTool` to exclude itself from the agent's toolset [src/kimi_cli/tools/__init__.py:11-14]().

**Service Configuration to Tool Flow**

```mermaid
graph TD
    Config["Config"]
    Services["Services"]
    MoonshotSearch["MoonshotSearchConfig"]
    MoonshotFetch["MoonshotFetchConfig"]
    
    SearchWebTool["SearchWeb"]
    FetchURLTool["FetchURL"]
    
    SkipThisTool["SkipThisTool"]
    
    Runtime["Runtime"]
    OAuthMgr["OAuthManager"]
    
    Toolset["KimiToolset"]
    
    Config --> Services
    Services --> MoonshotSearch
    Services --> MoonshotFetch
    
    MoonshotSearch -->|"config.services.moonshot_search"| SearchWebTool
    MoonshotFetch -->|"config.services.moonshot_fetch"| FetchURLTool
    
    SearchWebTool -->|"if config.services.moonshot_search is None"| SkipThisTool
    
    Runtime --> OAuthMgr
    SearchWebTool -->|"runtime.oauth"| OAuthMgr
    FetchURLTool -->|"runtime.oauth"| OAuthMgr
    
    SkipThisTool -.->|"caught during loading"| Toolset
    SearchWebTool -.->|"registered if configured"| Toolset
    FetchURLTool -.->|"registered (always)"| Toolset
```

Sources: [src/kimi_cli/tools/web/search.py:46-55](), [src/kimi_cli/tools/web/fetch.py:27-30](), [src/kimi_cli/config.py:162-170]()

## SearchWeb Tool Implementation

The `SearchWeb` tool demonstrates complete service configuration consumption:

### Initialization

During tool initialization, the configuration is validated in `SearchWeb.__init__` [src/kimi_cli/tools/web/search.py:46-55]():

```python
def __init__(self, config: Config, runtime: Runtime):
    super().__init__()
    if config.services.moonshot_search is None:
        raise SkipThisTool()
    self._runtime = runtime
    self._base_url = config.services.moonshot_search.base_url
    self._api_key = config.services.moonshot_search.api_key
    self._oauth_ref = config.services.moonshot_search.oauth
    self._custom_headers = config.services.moonshot_search.custom_headers or {}
```

### Runtime Execution

During tool execution in `SearchWeb.__call__`, credentials are resolved and requests are made with the current tool call ID in the headers for tracing [src/kimi_cli/tools/web/search.py:60-80](). The client-side timeout is set using `aiohttp.ClientTimeout` [src/kimi_cli/tools/web/search.py:72]().

```python
async def __call__(self, params: Params) -> ToolReturnValue:
    # ... resolve api_key ...
    tool_call = get_current_tool_call_or_none()
    
    async with session.post(
        self._base_url,
        headers={
            "User-Agent": USER_AGENT,
            "Authorization": f"Bearer {api_key}",
            "X-Msh-Tool-Call-Id": tool_call.id,
            **self._runtime.oauth.common_headers(),
            **self._custom_headers,
        },
        json={
            "text_query": params.query,
            "limit": params.limit,
            "enable_page_crawling": params.include_content,
            "timeout_seconds": 30,
        },
    ) as response:
        # Process results...
```

Sources: [src/kimi_cli/tools/web/search.py:46-91](), [src/kimi_cli/tools/web/search.py:71-72]()

## FetchURL Tool Implementation

The `FetchURL` tool uses `MoonshotFetchConfig` as a primary method but falls back to a local `HTTP GET` implementation using `trafilatura` for extraction if the service is not configured or fails [src/kimi_cli/tools/web/fetch.py:34-40]().

### Fallback Logic

In `FetchURL.__call__`, the tool first attempts to use the service if configured [src/kimi_cli/tools/web/fetch.py:34-40]():

```python
async def __call__(self, params: Params) -> ToolReturnValue:
    if self._service_config:
        ret = await self._fetch_with_service(params)
        if not ret.is_error:
            return ret
        logger.warning("Failed to fetch URL via service: {error}", error=ret.message)
    return await self.fetch_with_http_get(params)
```

The local fallback `fetch_with_http_get` uses a timeout and `trafilatura` to extract text, metadata, and tables from the response [src/kimi_cli/tools/web/fetch.py:47](), [src/kimi_cli/tools/web/fetch.py:102-109]().

Sources: [src/kimi_cli/tools/web/fetch.py:33-40](), [src/kimi_cli/tools/web/fetch.py:47](), [src/kimi_cli/tools/web/fetch.py:102-109]()

## Configuration Persistence

Service configurations are persisted in `~/.kimi/config.toml` [docs/en/configuration/config-files.md:7](). API keys stored directly in the configuration are defined as `SecretStr` objects, which are masked during normal logging but stored in plaintext in the TOML file.

### Secret Serialization

The `field_serializer` decorator ensures secrets are properly extracted when dumping the configuration to a serializable format [src/kimi_cli/config.py:55-58](), [src/kimi_cli/config.py:140-142]():

```python
@field_serializer("api_key", when_used="json")
def dump_secret(self, v: SecretStr):
    return v.get_secret_value()
```

Sources: [src/kimi_cli/config.py:55-58](), [src/kimi_cli/config.py:140-142](), [src/kimi_cli/config.py:157-159]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/env-vars.md](docs/en/configuration/env-vars.md)
- [docs/zh/configuration/env-vars.md](docs/zh/configuration/env-vars.md)
- [packages/kosong/src/kosong/chat_provider/kimi.py](packages/kosong/src/kosong/chat_provider/kimi.py)
- [packages/kosong/tests/api_snapshot_tests/test_kimi.py](packages/kosong/tests/api_snapshot_tests/test_kimi.py)
- [src/kimi_cli/llm.py](src/kimi_cli/llm.py)
- [src/kimi_cli/utils/environment.py](src/kimi_cli/utils/environment.py)
- [tests/core/test_create_llm.py](tests/core/test_create_llm.py)
- [tests/e2e/test_kimi_empty_tool_call_content_e2e.py](tests/e2e/test_kimi_empty_tool_call_content_e2e.py)
- [tests/utils/test_utils_environment.py](tests/utils/test_utils_environment.py)

</details>



Environment variables provide a way to override or supplement configuration settings without modifying configuration files. They are particularly useful for CI/CD pipelines, containerized deployments, and local development workflows.

For information about configuration file structure and schema, see [Configuration File Structure](#9.1). For details on how OAuth credentials are stored, see [OAuth and Authentication](#9.7).

## Overview

The system reads environment variables at several points in the application lifecycle:

1.  **System Path Resolution**: During application initialization to determine data directories via `get_share_dir()`. [src/kimi_cli/share.py:7-14]()
2.  **LLM Provider Configuration**: When creating LLM instances to override or supplement provider settings via `augment_provider_with_env_vars()`. [tests/core/test_create_llm.py:37-37]()
3.  **UI Behavior Control**: To control terminal interaction features like automatic updates and text folding thresholds. [docs/en/configuration/env-vars.md:137-180]()
4.  **LLM Generation Control**: To fine-tune sampling parameters for the Kimi provider during `create_llm()`. [tests/core/test_create_llm.py:77-84]()
5.  **Windows Shell Detection**: To specify the path to `bash.exe` for Windows environments via `_find_git_bash_path()`. [src/kimi_cli/utils/environment.py:88-108]()

Environment variables take precedence over configuration file values when both are present, allowing temporary overrides without file modifications. [docs/en/configuration/env-vars.md:3-5]()

Sources: [src/kimi_cli/share.py:7-14](), [tests/core/test_create_llm.py:37-37](), [docs/en/configuration/env-vars.md:3-180](), [src/kimi_cli/utils/environment.py:88-108]()

## Environment Variable Loading Flow

The following diagram illustrates how environment variables are injected into the system components.

### Environment Injection Architecture

```mermaid
graph TB
    START["Application Start"]
    
    subgraph Path_Resolution ["share.py"]
        GET_SHARE["get_share_dir()"]
        ENV_SHARE["KIMI_SHARE_DIR"]
        DEFAULT_SHARE["~/.kimi/"]
    end
    
    subgraph LLM_Creation ["llm.py"]
        CREATE_LLM["create_llm()"]
        AUG_PROVIDER["augment_provider_with_env_vars()"]
        KIMI_VARS["Kimi Env Vars"]
        OPENAI_VARS["OpenAI Env Vars"]
        GEN_KWARGS["Kimi.GenerationKwargs"]
    end

    subgraph Update_Logic ["env-vars.md"]
        CHECK_UPDATE["Update Gate Logic"]
        NO_UPDATE_VAR["KIMI_CLI_NO_AUTO_UPDATE"]
    end

    subgraph Shell_Detection ["environment.py"]
        DETECT_ENV["Environment.detect()"]
        FIND_BASH["_find_git_bash_path()"]
        GIT_BASH_VAR["KIMI_CLI_GIT_BASH_PATH"]
    end
    
    subgraph Provider_Initialization ["kosong"]
        KIMI_PROVIDER["Kimi (ChatProvider)"]
        OPENAI_PROVIDER["OpenAILegacy / OpenAIResponses"]
    end
    
    START --> GET_SHARE
    GET_SHARE --> ENV_SHARE
    ENV_SHARE -->|exists| PATH_ENV["Path(share_dir)"]
    ENV_SHARE -->|not set| DEFAULT_SHARE
    
    START --> CREATE_LLM
    CREATE_LLM --> AUG_PROVIDER
    AUG_PROVIDER --> KIMI_VARS
    AUG_PROVIDER --> OPENAI_VARS
    
    CREATE_LLM --> KIMI_PROVIDER
    CREATE_LLM --> OPENAI_PROVIDER
    
    KIMI_VARS --> KIMI_PROVIDER
    KIMI_PROVIDER --> GEN_KWARGS

    START --> CHECK_UPDATE
    CHECK_UPDATE --> NO_UPDATE_VAR

    START --> DETECT_ENV
    DETECT_ENV --> FIND_BASH
    FIND_BASH --> GIT_BASH_VAR
```

Sources: [src/kimi_cli/share.py:7-14](), [tests/core/test_create_llm.py:37-37](), [docs/en/configuration/env-vars.md:137-164](), [src/kimi_cli/utils/environment.py:88-108]()

## System Path Variables

### KIMI_SHARE_DIR

Overrides the default data directory location where Kimi CLI stores sessions, logs, and configuration. [src/kimi_cli/share.py:9-12]()

| Property | Value |
| :--- | :--- |
| **Default** | `~/.kimi/` |
| **Type** | Directory path (string) |
| **When Applied** | Application initialization |
| **Scope** | All data storage operations (except Agent Skills) |

The share directory contains all persistent data including `config.toml`, `sessions/`, `credentials/`, and `logs/`. [docs/en/configuration/env-vars.md:144-152]()

Sources: [src/kimi_cli/share.py:7-14](), [docs/en/configuration/env-vars.md:137-156]()

## LLM Provider Variables

Environment variables for LLM providers are applied during provider creation through the `augment_provider_with_env_vars()` function, which modifies the `LLMProvider` and `LLMModel` objects. [tests/core/test_create_llm.py:37-37]()

### Kimi Provider Variables

Variables specific to the Kimi provider (`"kimi"` provider type). [docs/en/configuration/env-vars.md:7-22]()

| Variable | Type | Purpose | Config Override |
| :--- | :--- | :--- | :--- |
| **KIMI_BASE_URL** | URL string | API endpoint | `provider.base_url` |
| **KIMI_API_KEY** | Secret string | Authentication | `provider.api_key` |
| **KIMI_MODEL_NAME** | String | Model identifier | `model.model` |
| **KIMI_MODEL_MAX_CONTEXT_SIZE** | Integer | Maximum context length | `model.max_context_size` |
| **KIMI_MODEL_CAPABILITIES** | Comma-separated | Model capabilities | `model.capabilities` |
| **KIMI_MODEL_THINKING_KEEP** | String | Moonshot `thinking.keep` switch | `extra_body.thinking.keep` |

**Additional Generation Parameters:**

These are applied as `Kimi.GenerationKwargs` during `create_llm()` for the Kimi provider. [tests/core/test_create_llm.py:77-84]()

| Variable | Type | Purpose | Applied In |
| :--- | :--- | :--- | :--- |
| **KIMI_MODEL_TEMPERATURE** | Float | Sampling temperature | `temperature` |
| **KIMI_MODEL_TOP_P** | Float | Nucleus sampling | `top_p` |
| **KIMI_MODEL_MAX_COMPLETION_TOKENS** | Integer | Response hard cap | `max_completion_tokens` |
| **KIMI_MODEL_MAX_TOKENS** | Integer | Compatibility alias | `max_completion_tokens` |

**KIMI_MODEL_CAPABILITIES Format:**

Comma-separated list of capability names. Valid values: `thinking`, `always_thinking`, `image_in`, `video_in`. [src/kimi_cli/llm.py:45-46]()

Sources: [tests/core/test_create_llm.py:37-37](), [tests/core/test_create_llm.py:56-108](), [docs/en/configuration/env-vars.md:7-108](), [packages/kosong/src/kosong/chat_provider/kimi.py:103-134](), [src/kimi_cli/llm.py:45-46]()

### OpenAI Provider Variables

Variables for OpenAI-compatible providers (`"openai_legacy"` and `"openai_responses"` provider types). [docs/en/configuration/env-vars.md:110-118]()

| Variable | Type | Purpose | Config Override |
| :--- | :--- | :--- | :--- |
| **OPENAI_BASE_URL** | URL string | API endpoint | `provider.base_url` |
| **OPENAI_API_KEY** | Secret string | Authentication | `provider.api_key` |

Sources: [docs/en/configuration/env-vars.md:110-134]()

## UI and Runtime Control Variables

The CLI provides variables to fine-tune the interactive experience and background behaviors.

| Variable | Type | Default | Purpose |
| :--- | :--- | :--- | :--- |
| **KIMI_CLI_NO_AUTO_UPDATE** | Boolean | `false` | Disables background update checks. [docs/en/configuration/env-vars.md:158-161]() |
| **KIMI_CLI_PASTE_CHAR_THRESHOLD** | Integer | `1000` | Folding threshold for pasted text (chars). [src/kimi_cli/ui/shell/placeholders.py:34-34]() |
| **KIMI_CLI_PASTE_LINE_THRESHOLD** | Integer | `15` | Folding threshold for pasted text (lines). [src/kimi_cli/ui/shell/placeholders.py:35-35]() |
| **KIMI_CLI_GIT_BASH_PATH** | String | (auto-detected) | Path to `bash.exe` on Windows. [src/kimi_cli/utils/environment.py:100-108]() |

Sources: [docs/en/configuration/env-vars.md:158-188](), [src/kimi_cli/utils/environment.py:100-108](), [src/kimi_cli/ui/shell/placeholders.py:34-35]()

## Code Entity Mapping

The following diagram maps environment variables to the specific functions and logic blocks that consume them.

### Environment to Code Mapping

```mermaid
sequenceDiagram
    participant App as "Application Logic"
    participant Share as "share.get_share_dir"
    participant LLM as "llm.augment_provider_with_env_vars"
    participant Create as "llm.create_llm"
    participant EnvDetect as "environment.Environment.detect"
    participant FindBash as "environment._find_git_bash_path"
    participant OSEnv as "os.environ / os.getenv"

    Note over App, OSEnv: Path Initialization
    App->>Share: Resolve share directory
    Share->>OSEnv: getenv("KIMI_SHARE_DIR")
    OSEnv-->>Share: Path or None
    
    Note over App, OSEnv: LLM Configuration Augmentation
    App->>LLM: augment_provider_with_env_vars(provider, model)
    LLM->>OSEnv: getenv("KIMI_BASE_URL")
    LLM->>OSEnv: getenv("KIMI_API_KEY")
    LLM->>OSEnv: getenv("KIMI_MODEL_NAME")
    LLM->>OSEnv: getenv("KIMI_MODEL_MAX_CONTEXT_SIZE")
    LLM->>OSEnv: getenv("KIMI_MODEL_CAPABILITIES")
    LLM-->>App: Modified Provider/Model

    Note over App, OSEnv: LLM Instance Creation
    App->>Create: create_llm(provider, model)
    Create->>OSEnv: getenv("KIMI_MODEL_TEMPERATURE")
    Create->>OSEnv: getenv("KIMI_MODEL_TOP_P")
    Create->>OSEnv: getenv("KIMI_MODEL_MAX_COMPLETION_TOKENS")
    Create->>OSEnv: getenv("KIMI_MODEL_THINKING_KEEP")

    Note over App, OSEnv: Windows Shell Detection
    App->>EnvDetect: detect()
    EnvDetect->>FindBash: _find_git_bash_path()
    FindBash->>OSEnv: getenv("KIMI_CLI_GIT_BASH_PATH")
```

Sources: [src/kimi_cli/share.py:7-14](), [tests/core/test_create_llm.py:37-37](), [tests/core/test_create_llm.py:56-108](), [src/kimi_cli/utils/environment.py:88-108]()

## Summary Table

| Environment Variable | Function/Location | Purpose |
| :--- | :--- | :--- |
| `KIMI_SHARE_DIR` | `get_share_dir()` | Determines `~/.kimi` base path |
| `KIMI_BASE_URL` | `augment_provider_with_env_vars()` | Overrides Kimi API endpoint |
| `KIMI_API_KEY` | `augment_provider_with_env_vars()` | Overrides Kimi API key |
| `KIMI_MODEL_NAME` | `augment_provider_with_env_vars()` | Overrides Kimi model identifier |
| `KIMI_MODEL_MAX_CONTEXT_SIZE` | `augment_provider_with_env_vars()` | Overrides context window size |
| `KIMI_MODEL_CAPABILITIES` | `augment_provider_with_env_vars()` | Overrides model feature flags |
| `KIMI_MODEL_TEMPERATURE` | `create_llm()` | Sets LLM generation temperature |
| `KIMI_MODEL_TOP_P` | `create_llm()` | Sets LLM generation Top-P |
| `KIMI_MODEL_MAX_COMPLETION_TOKENS` | `create_llm()` | Sets hard cap for response length |
| `KIMI_MODEL_THINKING_KEEP` | `create_llm()` | Sets Moonshot preserved thinking |
| `OPENAI_BASE_URL` | `augment_provider_with_env_vars()` | Overrides OpenAI API endpoint |
| `OPENAI_API_KEY` | `augment_provider_with_env_vars()` | Overrides OpenAI API key |
| `KIMI_CLI_NO_AUTO_UPDATE` | CLI entry point logic | Disables update check features |
| `KIMI_CLI_PASTE_CHAR_THRESHOLD`| `should_placeholderize_pasted_text()` | Threshold for text folding (chars) |
| `KIMI_CLI_PASTE_LINE_THRESHOLD`| `should_placeholderize_pasted_text()` | Threshold for text folding (lines) |
| `KIMI_CLI_GIT_BASH_PATH` | `_find_git_bash_path()` | Specifies Git Bash path on Windows |

Sources: [src/kimi_cli/share.py:7-14](), [tests/core/test_create_llm.py:37-37](), [tests/core/test_create_llm.py:56-108](), [docs/en/configuration/env-vars.md:1-188](), [src/kimi_cli/utils/environment.py:88-108](), [src/kimi_cli/ui/shell/placeholders.py:60-65]()

---

# Page: OAuth and Authentication

# OAuth and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kosong/src/kosong/chat_provider/echo/dsl.py](packages/kosong/src/kosong/chat_provider/echo/dsl.py)
- [src/kimi_cli/auth/oauth.py](src/kimi_cli/auth/oauth.py)
- [src/kimi_cli/auth/platforms.py](src/kimi_cli/auth/platforms.py)
- [src/kimi_cli/ui/shell/usage.py](src/kimi_cli/ui/shell/usage.py)
- [src/kimi_cli/utils/slashcmd.py](src/kimi_cli/utils/slashcmd.py)
- [tests/auth/test_oauth_cross_process.py](tests/auth/test_oauth_cross_process.py)
- [tests/auth/test_oauth_refresh.py](tests/auth/test_oauth_refresh.py)
- [tests/auth/test_platforms.py](tests/auth/test_platforms.py)
- [tests/auth/test_resolve_api_key.py](tests/auth/test_resolve_api_key.py)
- [tests_e2e/test_wire_auth.py](tests_e2e/test_wire_auth.py)

</details>



This page documents the OAuth and authentication systems in Kimi Code CLI, including the `OAuthManager`, token storage backends, platform configurations, and the interactive `/login`, `/usage`, and `/logout` command flows.

## Overview

Kimi Code CLI implements an OAuth credential management system that separates sensitive authentication tokens from the main configuration file. This architecture provides secure storage, automatic token refresh, and centralized credential management across multiple providers and services.

The authentication system is built around several key components:
- **`OAuthManager`**: The central coordinator for resolving credentials, ensuring token freshness, and providing common headers [src/kimi_cli/auth/oauth.py:461-462]().
- **`OAuthRef`**: A configuration model that references credentials stored in external backends [src/kimi_cli/config.py:38]().
- **`FileTokenStorage`**: Logic for persisting and loading tokens from `~/.kimi/credentials/` [src/kimi_cli/auth/oauth.py:240-248]().
- **`keyring` Integration**: Support for system-level credential stores via the `keyring` library [src/kimi_cli/auth/oauth.py:21](), [src/kimi_cli/auth/oauth.py:251-254]().
- **`/login` Command**: An interactive flow that supports both browser-based OAuth for Kimi Code and API key setup for other platforms [src/kimi_cli/ui/shell/oauth.py:62-82]().

Sources: [src/kimi_cli/auth/oauth.py:461-462](), [src/kimi_cli/config.py:38](), [src/kimi_cli/auth/oauth.py:240-248](), [src/kimi_cli/auth/oauth.py:21](), [src/kimi_cli/auth/oauth.py:251-254](), [src/kimi_cli/ui/shell/oauth.py:62-82]()

## OAuth Credential Storage Architecture

The following diagram illustrates how configuration entities relate to runtime authentication logic and storage backends.

```mermaid
graph TB
    subgraph "Code Entity Space: Configuration"
        CONFIG["Config (src/kimi_cli/config.py)"]
        OAUTH_REF["OAuthRef (src/kimi_cli/config.py)"]
        LLM_PROV["LLMProvider (src/kimi_cli/config.py)"]
    end
    
    subgraph "Code Entity Space: Runtime Logic"
        OAUTH_MGR["OAuthManager (src/kimi_cli/auth/oauth.py)"]
        RESOLVE["resolve_api_key()"]
        ENSURE_FRESH["ensure_fresh()"]
        HEADERS["_common_headers()"]
        DEVICE_ID["get_device_id()"]
        LOCK["_CrossProcessLock (src/kimi_cli/auth/oauth.py)"]
    end
    
    subgraph "Natural Language Space: Storage"
        FILE_STORE["File Storage (~/.kimi/credentials/)"]
        KEYRING_STORE["System Keyring (keyring)"]
        DEVICE_FILE["~/.kimi/device_id"]
        LOCK_FILE["~/.kimi/credentials/*.lock"]
    end
    
    CONFIG --> LLM_PROV
    LLM_PROV --> OAUTH_REF
    OAUTH_REF -.-> OAUTH_MGR
    
    OAUTH_MGR --> RESOLVE
    OAUTH_MGR --> ENSURE_FRESH
    OAUTH_MGR --> HEADERS
    OAUTH_MGR --> DEVICE_ID
    
    RESOLVE --> FILE_STORE
    RESOLVE --> KEYRING_STORE
    ENSURE_FRESH -- "Uses Lock" --> LOCK
    ENSURE_FRESH -- "Triggers Refresh" --> FILE_STORE
    
    DEVICE_ID --> DEVICE_FILE
    LOCK --> LOCK_FILE
```

Sources: [src/kimi_cli/config.py:38](), [src/kimi_cli/config.py:33-38](), [src/kimi_cli/auth/oauth.py:228-235](), [src/kimi_cli/auth/oauth.py:461-574](), [src/kimi_cli/auth/oauth.py:365-397]()

## OAuthRef and Configuration Models

The `OAuthRef` class defines how a credential is looked up in a storage backend. It prevents sensitive tokens from being written directly into `config.toml` [src/kimi_cli/config.py:38]().

| Field | Type | Description |
|-------|------|-------------|
| `storage` | `Literal["keyring", "file"]` | The backend where the token is stored. Defaults to `"file"` [src/kimi_cli/config.py:38](). |
| `key` | `str` | The unique identifier used to retrieve the token from the backend [src/kimi_cli/config.py:38](). |

### Usage in Providers and Services
`OAuthRef` is integrated into several configuration models:
- **`LLMProvider`**: Used for model authentication [src/kimi_cli/config.py:33-38]().
- **`MoonshotSearchConfig`**: Used for the web search service [src/kimi_cli/config.py:37]().
- **`MoonshotFetchConfig`**: Used for the web fetch service [src/kimi_cli/config.py:37]().

Sources: [src/kimi_cli/config.py:38](), [src/kimi_cli/config.py:33-38](), [src/kimi_cli/config.py:37]()

## Interactive Authentication Flow

Kimi Code CLI provides mechanisms for managing account state, supporting the Device Authorization Grant flow for the Kimi Code platform.

### The `/login` Flow
The login process initiates a Device Authorization Grant (RFC 8628):
1. **Request Authorization**: The CLI requests a device code and user code from the OAuth server via `_request_device_authorization` [src/kimi_cli/auth/oauth.py:663-665]().
2. **User Verification**: The CLI displays a verification URL and user code. It also attempts to open the browser automatically using `webbrowser.open` [src/kimi_cli/auth/oauth.py:672-678]().
3. **Polling**: The CLI polls the token endpoint using `_poll_for_token` until the user approves the request or the code expires [src/kimi_cli/auth/oauth.py:680-686]().

The `/login` command is registered in `src/kimi_cli/ui/shell/oauth.py` [src/kimi_cli/ui/shell/oauth.py:62-82](). It uses `_login_kimi_code` to handle the specific flow for the Kimi Code platform [src/kimi_cli/ui/shell/oauth.py:22-48]().

### The `/logout` Flow
The logout process clears credentials:
- **`logout_kimi_code`**: Clears local tokens from the specified storage backend and updates the configuration to remove managed providers and models [src/kimi_cli/auth/oauth.py:337-362]().

The `/logout` command is registered in `src/kimi_cli/ui/shell/oauth.py` [src/kimi_cli/ui/shell/oauth.py:85-149](). It checks the current model and provider to determine which platform to log out from [src/kimi_cli/ui/shell/oauth.py:97-112]().

Sources: [src/kimi_cli/auth/oauth.py:663-665](), [src/kimi_cli/auth/oauth.py:672-678](), [src/kimi_cli/auth/oauth.py:680-686](), [src/kimi_cli/ui/shell/oauth.py:62-82](), [src/kimi_cli/ui/shell/oauth.py:22-48](), [src/kimi_cli/auth/oauth.py:337-362](), [src/kimi_cli/ui/shell/oauth.py:85-149](), [src/kimi_cli/ui/shell/oauth.py:97-112]()

## Token Storage and Identity

### Storage Backends
- **File-Based**: Tokens are stored as JSON in `~/.kimi/credentials/` [src/kimi_cli/auth/oauth.py:240-248](). Files are protected with `0o600` permissions via `_ensure_private_file` [src/kimi_cli/auth/oauth.py:189-191]().
- **Keyring**: Uses the `keyring` library to store secrets in the system's secure vault (e.g., Keychain) [src/kimi_cli/auth/oauth.py:251-254]().

### Concurrency and Locking
To prevent race conditions during token refresh in multi-process environments (e.g., CLI and Web UI running simultaneously), the system uses `_CrossProcessLock`.
- **`_CrossProcessLock`**: Implements file-based locking using `fcntl` (Unix) or `msvcrt` (Windows) [src/kimi_cli/auth/oauth.py:365-397]().
- **Atomic Writes**: `_save_to_file` writes to a temporary file and uses `os.replace` for atomic updates to prevent corruption [src/kimi_cli/auth/oauth.py:285-292]().

### Device Identity and Headers
To ensure secure and traceable API requests, the system generates unique identity metadata:
- **Device ID**: A UUID stored in `~/.kimi/device_id` [src/kimi_cli/auth/oauth.py:228-235]().
- **Common Headers**: Generated by `_common_headers()`, including `X-Msh-Platform`, `X-Msh-Version`, `X-Msh-Device-Name`, and `X-Msh-Device-Id` [src/kimi_cli/auth/oauth.py:438-450]().
- **ASCII Safety**: All header values are sanitized via `_ascii_header_value` to prevent connection errors caused by non-ASCII characters or trailing newlines [src/kimi_cli/auth/oauth.py:429-435]().

Sources: [src/kimi_cli/auth/oauth.py:240-248](), [src/kimi_cli/auth/oauth.py:189-191](), [src/kimi_cli/auth/oauth.py:251-254](), [src/kimi_cli/auth/oauth.py:365-397](), [src/kimi_cli/auth/oauth.py:285-292](), [src/kimi_cli/auth/oauth.py:228-235](), [src/kimi_cli/auth/oauth.py:438-450](), [src/kimi_cli/auth/oauth.py:429-435]()

## OAuth Token Management and Refresh

The `OAuthManager` ensures that API requests use valid, non-expired tokens.

### Token Resolution
The `resolve_api_key` method performs the lookup:
1. It checks if an `OAuthRef` is present [src/kimi_cli/auth/oauth.py:473]().
2. It attempts to load the token from the specified storage (file or keyring) [src/kimi_cli/auth/oauth.py:478-479]().
3. If no token is found or the access token is empty, it falls back to the static `api_key` in the config [src/kimi_cli/auth/oauth.py:480-484]().

### Automatic Refresh
The `ensure_fresh` method manages token lifecycles:
- It checks the `expires_at` timestamp [src/kimi_cli/auth/oauth.py:510-513]().
- If the token is near expiration (determined by `_refresh_threshold`), it triggers a refresh using the `refresh_token` function [src/kimi_cli/auth/oauth.py:536-540]().
- **Retry Logic**: `refresh_token` retries on transient network errors (5xx, 429) using exponential backoff [src/kimi_cli/auth/oauth.py:577-620]().
- If a refresh fails with a 401 error, it marks the refresh token as rejected in the `_REJECTED_REFRESH_TOKENS` tombstone to force fallback to static keys [src/kimi_cli/auth/oauth.py:168](), [src/kimi_cli/auth/oauth.py:542-546]().

```mermaid
sequenceDiagram
    participant LLM as "LLM Provider"
    participant MGR as "OAuthManager"
    participant Storage as "Token Storage"
    participant API as "OAuth Server"
    
    LLM->>MGR: ensure_fresh()
    MGR->>Storage: Load Token
    Storage-->>MGR: OAuthToken (expired?)
    alt Token Expired
        MGR->>MGR: Acquire _CrossProcessLock
        MGR->>API: POST /token (refresh_token)
        API-->>MGR: New OAuthToken
        MGR->>Storage: Save New Token (Atomic)
        MGR->>MGR: Release _CrossProcessLock
    end
    MGR-->>LLM: Success
    LLM->>MGR: resolve_api_key()
    MGR-->>LLM: access_token
```

Sources: [src/kimi_cli/auth/oauth.py:473](), [src/kimi_cli/auth/oauth.py:478-479](), [src/kimi_cli/auth/oauth.py:480-484](), [src/kimi_cli/auth/oauth.py:510-513](), [src/kimi_cli/auth/oauth.py:536-540](), [src/kimi_cli/auth/oauth.py:577-620](), [src/kimi_cli/auth/oauth.py:168](), [src/kimi_cli/auth/oauth.py:542-546](), [src/kimi_cli/auth/oauth.py:106-124]()

## Managed Platform Model Synchronization

The CLI automatically synchronizes model lists from managed platforms (like Kimi Code) to ensure the configuration stays up to date with available capabilities.

- **`refresh_managed_models`**: Iterates through all managed providers in the configuration and updates the model list in `config.toml` [src/kimi_cli/auth/platforms.py:136-251]().
- **Capability Mapping**: The `ModelInfo` class derives model capabilities (e.g., `thinking`, `image_in`, `video_in`) from API response flags [src/kimi_cli/auth/platforms.py:27-41]().
- **OAuth Integration**: The sync process uses `OAuthManager` to resolve credentials before calling the platform's model list endpoint [src/kimi_cli/auth/platforms.py:160-173]().

Sources: [src/kimi_cli/auth/platforms.py:136-251](), [src/kimi_cli/auth/platforms.py:27-41](), [src/kimi_cli/auth/platforms.py:160-173]()

## Usage and Quota Display

The `/usage` command allows users to view their API usage and quota information for the currently configured LLM provider [src/kimi_cli/ui/shell/usage.py:38-80]().

The command performs the following steps:
1. **Check LLM Configuration**: Ensures an LLM is set and its provider configuration is available [src/kimi_cli/ui/shell/usage.py:41-48]().
2. **Determine Usage URL**: Identifies the usage endpoint based on the current model's platform. Currently, usage is only available for the Kimi Code platform [src/kimi_cli/ui/shell/usage.py:50-53](), [src/kimi_cli/ui/shell/usage.py:82-92]().
3. **Fetch Usage Data**: Makes an authenticated HTTP GET request to the usage URL using the resolved API key [src/kimi_cli/ui/shell/usage.py:55-56](), [src/kimi_cli/ui/shell/usage.py:95-104]().
   - Handles various `aiohttp.ClientResponseError` statuses (401, 404) and network errors [src/kimi_cli/ui/shell/usage.py:57-72]().
4. **Parse Payload**: Processes the JSON response into `UsageRow` objects for summary and detailed limits [src/kimi_cli/ui/shell/usage.py:74-75](), [src/kimi_cli/ui/shell/usage.py:107-139]().
5. **Display**: Renders the usage information using `rich` panels and progress bars [src/kimi_cli/ui/shell/usage.py:79]().

```mermaid
graph TD
    A["usage()"] --> B{"LLM configured?"}
    B -- "No" --> C["Error: LLM not set"]
    B -- "Yes" --> D{"Provider config found?"}
    D -- "No" --> E["Error: Provider config not found"]
    D -- "Yes" --> F{"_usage_url()"}
    F -- "None" --> G["Warning: Usage only for Kimi Code"]
    F -- "Platform URL" --> H["OAuthManager.resolve_api_key()"]
    H --> I["_fetch_usage()"]
    I -- "Success" --> J["_parse_usage_payload()"]
    I -- "Error (401, 404, Timeout)" --> K["Display error message"]
    J --> L["_build_usage_panel()"]
```

Sources: [src/kimi_cli/ui/shell/usage.py:38-80](), [src/kimi_cli/ui/shell/usage.py:41-48](), [src/kimi_cli/ui/shell/usage.py:50-53](), [src/kimi_cli/ui/shell/usage.py:82-92](), [src/kimi_cli/ui/shell/usage.py:55-56](), [src/kimi_cli/ui/shell/usage.py:95-104](), [src/kimi_cli/ui/shell/usage.py:57-72](), [src/kimi_cli/ui/shell/usage.py:74-75](), [src/kimi_cli/ui/shell/usage.py:107-139](), [src/kimi_cli/ui/shell/usage.py:79]()

---

# Page: Data Locations

# Data Locations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/data-locations.md](docs/en/configuration/data-locations.md)
- [docs/zh/configuration/data-locations.md](docs/zh/configuration/data-locations.md)

</details>



This document maps the filesystem locations where Kimi Code CLI stores persistent data under the user's home directory `~/.kimi/`. It details the organization of configuration files, session histories, credentials, and logs, bridging natural language descriptions with the underlying code entities that manage them.

For configuration file schemas, see [9.1 Configuration File Structure](). For session lifecycle management, see [7.1 Session Lifecycle]().

---

## Share Directory Root

All runtime state and data for Kimi Code CLI reside within a central **share directory**, defaulting to `~/.kimi/` [docs/en/configuration/data-locations.md:3-3](). The path can be overridden by configuring the `KIMI_SHARE_DIR` environment variable [docs/en/configuration/data-locations.md:6-6](). 

As defined in `src/kimi_cli/share.py`, this directory is dynamically resolved during application startup. Note that runtime data share directories are distinct from Agent Skills search paths (such as `~/.config/agents/skills`), which remain independent of `KIMI_SHARE_DIR` [docs/en/configuration/data-locations.md:8-9]().

Sources: [docs/en/configuration/data-locations.md:3-9](), [docs/zh/configuration/data-locations.md:3-9]()

---

## Directory Structure Overview

The following diagram bridges the natural language path specifications to the physical files and the corresponding Python classes (`Session`, `Metadata`, `Context`, `SessionState`, and `WireFile`) responsible for reading and writing them.

### Physical Path to Code Entity Mapping
```mermaid
graph TB
    ROOT["KIMI_SHARE_DIR (~/.kimi/)"]
    
    subgraph "Configuration Space"
        CONFIG["config.toml"]
        META["kimi.json"] --> METACLASS["Metadata (src/kimi_cli/metadata.py)"]
        MCP["mcp.json"]
    end
    
    subgraph "Authentication Space"
        CREDS["credentials/*.json"]
        MCPOAUTH["mcp-oauth/"]
    end
    
    subgraph "Session Storage Space"
        SESSIONS["sessions/{work_dir_hash}/"] --> WORKDIRMETA["WorkDirMeta (src/kimi_cli/metadata.py)"]
        SESSDIR["{session_id}/"] --> SESSIONCLASS["Session (src/kimi_cli/session.py)"]
        
        SESSIONCLASS --> CONTEXT["context.jsonl"] --> CONTEXTCLASS["Context (src/kimi_cli/soul/context.py)"]
        SESSIONCLASS --> WIRE["wire.jsonl"] --> WIRECLASS["WireFile (src/kimi_cli/wire/file.py)"]
        SESSIONCLASS --> STATE["state.json"] --> STATECLASS["SessionState (src/kimi_cli/session_state.py)"]
        SESSIONCLASS --> SUBAGENTS["subagents/{agent_id}/"]
        
        IMPORTED["imported_sessions/"]
        PLANS["plans/{slug}.md"]
    end
    
    subgraph "User Utility Space"
        HISTORY["user-history/{work_dir_hash}.jsonl"]
        LOGS["logs/kimi.log"]
    end
    
    ROOT --> CONFIG
    ROOT --> META
    ROOT --> MCP
    ROOT --> CREDS
    ROOT --> MCPOAUTH
    ROOT --> SESSIONS
    ROOT --> IMPORTED
    ROOT --> PLANS
    ROOT --> HISTORY
    ROOT --> LOGS
```

Sources: [docs/en/configuration/data-locations.md:11-38](), [docs/src/kimi_cli/session.py:22-61](), [docs/src/kimi_cli/metadata.py:17-40]()

---

## Configuration and Metadata Files

### config.toml
The main configuration file located at `~/.kimi/config.toml` holds provider definitions, model configurations, services, and execution limits [docs/en/configuration/data-locations.md:42-44](). Users can specify an alternative configuration file using the `--config-file` command-line flag [docs/en/configuration/data-locations.md:46-46]().

Sources: [docs/en/configuration/data-locations.md:42-46](), [docs/zh/configuration/data-locations.md:42-46]()

### kimi.json
Managed via `load_metadata()` and `save_metadata()` in `src/kimi_cli/metadata.py`, this metadata file records global CLI state [src/kimi_cli/metadata.py:65-79]() [docs/en/configuration/data-locations.md:48-50]():
- `work_dirs`: A list of `WorkDirMeta` objects tracking working directory paths, KAOS backends, and last used session IDs [src/kimi_cli/metadata.py:21-32]() [docs/en/configuration/data-locations.md:52-52]().
- `thinking`: Preserves whether thinking mode was enabled during the previous invocation [docs/en/configuration/data-locations.md:53-53]().

Sources: [src/kimi_cli/metadata.py:17-79](), [docs/en/configuration/data-locations.md:48-55]()

### mcp.json
Stores Model Context Protocol (MCP) server definitions configured through the `kimi mcp add` command [docs/en/configuration/data-locations.md:57-59](). It contains endpoint URLs, transport methods (such as `http` or `stdio`), and custom request headers [docs/en/configuration/data-locations.md:63-75]().

Sources: [docs/en/configuration/data-locations.md:57-75](), [docs/zh/configuration/data-locations.md:57-75]()

---

## Credentials and Authentication

### Credentials Directory (`credentials/`)
OAuth tokens and authentication credentials are stored under `~/.kimi/credentials/` [docs/en/configuration/data-locations.md:78-78](). To protect sensitive session keys, these files enforce restricted file permissions (`chmod 600`) allowing only the owner user access [docs/en/configuration/data-locations.md:83-84]().

### MCP OAuth Directory (`mcp-oauth/`)
MCP-specific OAuth authorization tokens are isolated inside `~/.kimi/mcp-oauth/` [docs/en/configuration/data-locations.md:80-81](). Tokens are populated via `kimi mcp auth <name>` and cleared using `kimi mcp reset-auth <name>` [docs/en/configuration/data-locations.md:81-81]().

Sources: [docs/en/configuration/data-locations.md:78-84](), [docs/zh/configuration/data-locations.md:78-84]()

---

## Session Storage Architecture

Session state and history are partitioned by working directories under `~/.kimi/sessions/`. As implemented in `WorkDirMeta.sessions_dir`, each working directory path is hashed using MD5 to form a unique directory name [src/kimi_cli/metadata.py:34-40]() [docs/en/configuration/data-locations.md:87-87]().

### Session Component Flow
```mermaid
graph LR
    SESSION["Session (src/kimi_cli/session.py)"] -->|reads/writes| CONTEXT["context.jsonl<br/>Context (src/kimi_cli/soul/context.py)"]
    SESSION -->|logs events| WIRE["wire.jsonl<br/>WireFile (src/kimi_cli/wire/file.py)"]
    SESSION -->|persists settings| STATE["state.json<br/>SessionState (src/kimi_cli/session_state.py)"]
    SESSION -->|spawns| SUBAGENTS["subagents/{agent_id}/"]
```

Sources: [src/kimi_cli/session.py:22-61](), [docs/en/configuration/data-locations.md:85-126]()

### context.jsonl
Managed by the `Context` class (`src/kimi_cli/soul/context.py`), `context.jsonl` stores the full conversation transcript in JSONL format [docs/en/configuration/data-locations.md:89-90]().
- **System Prompt Record**: The initial line is written via `Context.write_system_prompt()` with role `_system_prompt` [src/kimi_cli/soul/context.py:91-120]() [docs/en/configuration/data-locations.md:91-91](). It freezes the prompt at creation time to bypass regeneration during session restoration [docs/en/configuration/data-locations.md:93-93]().
- **Message Records**: Subsequent lines capture user turns, assistant reasoning blocks, tool execution payloads, and checkpoints [src/kimi_cli/soul/context.py:123-134]() [docs/en/configuration/data-locations.md:91-91]().

Sources: [src/kimi_cli/soul/context.py:20-134](), [docs/en/configuration/data-locations.md:89-96]()

### wire.jsonl
Logged via the `WireFile` wrapper (`src/kimi_cli/wire/file.py`), this file records streaming UI wire protocol events [docs/en/configuration/data-locations.md:97-98](). It supports session replay analysis and title extraction routines [src/kimi_cli/session.py:114-128]() [docs/en/configuration/data-locations.md:99-99]().

Sources: [src/kimi_cli/session.py:35](), [docs/en/configuration/data-locations.md:97-99]()

### state.json
Mapped to the `SessionState` data structure, `state.json` serializes runtime session attributes using atomic writes [docs/en/configuration/data-locations.md:101-103](), including:
- `title`: User-defined or auto-derived session titles [docs/en/configuration/data-locations.md:105-105]().
- `approval`: Approval states, YOLO execution flags, and AFK auto-approval rules [docs/en/configuration/data-locations.md:106-106]().
- `plan_mode` and `plan_slug`: Plan mode activation state and linked plan filename slug [docs/en/configuration/data-locations.md:107-109]().
- `subagent_instances`: Persistence metadata for child agents spawned via the `Agent` tool [docs/en/configuration/data-locations.md:110-110]().
- `additional_dirs`: Extended workspace folders mounted via `/add-dir` [docs/en/configuration/data-locations.md:111-111]().

Sources: [docs/en/configuration/data-locations.md:101-114](), [docs/zh/configuration/data-locations.md:101-114]()

### Subagents Storage (`subagents/<agent_id>/`)
Accessible through `Session.subagents_dir` [src/kimi_cli/session.py:56-60](), child agent instances created via the `Agent` tool maintain their own isolated subdirectories containing `context.jsonl`, `wire.jsonl`, `meta.json`, and output records [docs/en/configuration/data-locations.md:115-123]().

Sources: [src/kimi_cli/session.py:56-60](), [docs/en/configuration/data-locations.md:115-126]()

---

## Additional Data Locations

### User History (`user-history/`)
Interactive prompt histories are stored per working directory in `~/.kimi/user-history/{work_dir_hash}.jsonl` [docs/en/configuration/data-locations.md:134-135](). These power shell-level history navigation (Up/Down arrows) and incremental search (`Ctrl-R`) [docs/en/configuration/data-locations.md:137-137]().

Sources: [docs/en/configuration/data-locations.md:134-137](), [docs/zh/configuration/data-locations.md:134-137]()

### Plan Files (`plans/`)
Plan mode markdown documents reside under `~/.kimi/plans/` as `<slug>.md` files [docs/en/configuration/data-locations.md:128-129](). The slug reference is saved in `state.json` to ensure continuity across application restarts [docs/en/configuration/data-locations.md:130-130]().

Sources: [docs/en/configuration/data-locations.md:128-131](), [docs/zh/configuration/data-locations.md:128-131]()

### Logs (`logs/kimi.log`)
Application diagnostics are appended to `~/.kimi/logs/kimi.log` [docs/en/configuration/data-locations.md:141-141](). The logging subsystem defaults to `INFO` level output, while passing `--debug` switches logging granularity to `TRACE` [docs/en/configuration/data-locations.md:141-141]().

Sources: [docs/en/configuration/data-locations.md:140-144](), [docs/zh/configuration/data-locations.md:140-144]()

### Imported Sessions (`imported_sessions/`)
External sessions imported via the `kimi vis` inspection utility are isolated within `~/.kimi/imported_sessions/` [docs/en/configuration/data-locations.md:27-31]().

Sources: [docs/en/configuration/data-locations.md:27-31](), [docs/zh/configuration/data-locations.md:27-31]()

---

## Data Cleanup Summary

| Data Category | Path | Cleanup Action |
|---------------|------|-------------------------|
| **Full Share Directory** | `~/.kimi/` | Delete share directory or override via `KIMI_SHARE_DIR` |
| **Main Configuration** | `~/.kimi/config.toml` | Delete file |
| **Session Repositories** | `~/.kimi/sessions/` | Use `/sessions` command or delete directory |
| **User Credentials** | `~/.kimi/credentials/` | Use `/logout` command or delete directory |
| **MCP OAuth Tokens** | `~/.kimi/mcp-oauth/` | Use `kimi mcp reset-auth` or delete directory |
| **Plan Files** | `~/.kimi/plans/` | Use `/plan clear` command or delete directory |
| **Input History** | `~/.kimi/user-history/` | Delete directory |
| **Runtime Logs** | `~/.kimi/logs/` | Delete directory |
| **MCP Server Config** | `~/.kimi/mcp.json` | Use `kimi mcp remove` or delete file |

Sources: [docs/en/configuration/data-locations.md:146-160](), [docs/zh/configuration/data-locations.md:146-160]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/release-notes/changelog.md](docs/en/release-notes/changelog.md)
- [docs/zh/release-notes/changelog.md](docs/zh/release-notes/changelog.md)

</details>



This page provides a high-level overview of the advanced capabilities and integrations in `kimi-cli` that extend beyond basic conversational prompting and standard agent execution. Each topic summarized here is documented in depth in its respective child page. This section serves as a navigational hub and maps user-facing features to their underlying code entities.

For basic shell usage, see [Interactive Shell Basics](#2.2). For configuration options that govern these advanced subsystems, see [Configuration](#9).

---

## Feature Summary

| Feature | Entry Point | Key Code Entities | Child Page |
|---|---|---|---|
| **Thinking Mode** | `--thinking` flag, `/model` | `ModelCapability.thinking`, `LLMProvider.reasoning_key` | [Thinking Mode](#10.1) |
| **Media Input** | `Ctrl-V` paste, `ReadMediaFile` | `ImagePart`, `VideoURLPart`, `ContentPart` | [Image and Video Input](#10.2) |
| **Zsh Integration** | `zsh-kimi-cli` plugin | `Ctrl-X` widget, `KimiSoul` | [Zsh Integration](#10.3) |
| **Introspection** | `kimi vis`, `kimi info` | `wire.jsonl`, `kimi_cli.utils.logging` | [Debugging and Introspection](#10.4) |
| **Workspace Expansion**| `/add-dir`, `--add-dir` | `Config.extra_skill_dirs`, `KaosPath` | [Additional Directories](#10.5) |
| **Programmatic Usage** | `examples/` directory | `KimiSoul` subclasses, `kosong` | [Examples and Programmatic Usage](#10.6) |
| **Auto-Update** | `/update`, `/upgrade` | `ui/shell/update.py`, `CHANGELOG.md` | [Auto-Update and Migration Nudges](#10.7) |

Sources: [CHANGELOG.md:14-22](), [CHANGELOG.md:86-88]()

---

## Feature-to-Code Entity Maps

The following diagrams bridge the gap between user-facing natural language intents and the internal system code entities.

### Advanced Input & Workspace Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    user_add[""Add custom skill directory""]
    user_paste[""Look at this screenshot""]
  end

  subgraph "Code Entity Space"
    cfg_extra[""Config.extra_skill_dirs""]
    skill_disc[""SkillDiscovery""]
    
    paste_handler[""CustomPromptSession.key_bindings""]
    content_part[""ContentPart""]
    img_part[""ImageURLPart""]
    vid_part[""VideoURLPart""]
    kaos_path[""KaosPath""]
  end

  user_add --> cfg_extra
  cfg_extra --> skill_disc
  skill_disc --> kaos_path
  
  user_paste --> paste_handler
  paste_handler --> content_part
  content_part --> img_part
  content_part --> vid_part
```

Sources: [CHANGELOG.md:67-68](), [CHANGELOG.md:82-84]()

### Reasoning & Introspection Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    user_think[""Show me your thoughts""]
    user_debug[""Check background tasks""]
    user_upgrade[""Upgrade Kimi CLI""]
  end

  subgraph "Code Entity Space"
    think_flag[""kimi --thinking""]
    cap_think[""ModelCapability.thinking""]
    reason_key[""LLMProvider.reasoning_key""]
    
    vis_cmd[""kimi vis""]
    bg_badge[""⚙ agent: N badge""]
    bg_task[""BgTaskCounts""]

    upgrade_cmd[""/upgrade command""]
    update_gate[""ui/shell/update.py""]
    changelog_md[""CHANGELOG.md""]
  end

  user_think --> think_flag
  think_flag --> cap_think
  cap_think --> reason_key
  
  user_debug --> vis_cmd
  user_debug --> bg_badge
  bg_badge --> bg_task

  user_upgrade --> upgrade_cmd
  upgrade_cmd --> update_gate
  update_gate --> changelog_md
```

Sources: [CHANGELOG.md:19-20](), [CHANGELOG.md:74-74](), [CHANGELOG.md:86-87]()

---

## 10.1 Thinking Mode

Thinking mode instructs reasoning models to expose their internal step-by-step reasoning process before outputting final responses. This feature is integrated via the `kosong` provider abstraction layer and governed by capability flags.

- **Preserved Thinking**: History persistence ensures that reasoning blocks (`reasoning_content`) are correctly retained across conversation turns without triggering backend validation errors.
- **Adaptive Budgeting**: The system dynamically scales token completion budgets relative to the model's remaining context window limits.

For details, see [Thinking Mode](#10.1).

Sources: [CHANGELOG.md:11-15]()

---

## 10.2 Image and Video Input

Multimodal capabilities allow users to pass visual media directly to the underlying model using unified content parts.

- **Content Parts**: Structured payload abstractions (`ImageURLPart`, `VideoURLPart`) serialize media inputs for LLM requests.
- **Clipboard Integration**: Interactive shells support direct media pasting, with automatic fallbacks for headless environments.

For details, see [Image and Video Input](#10.2).

Sources: [CHANGELOG.md:67-68]()

---

## 10.3 Zsh Integration

The `zsh-kimi-cli` plugin bridges standard terminal workflows directly with the agent loop.

- **Mode Switching**: Provides keybindings such as `Ctrl-X` to quickly toggle between regular shell execution and agent assistance.
- **Status Monitoring**: Renders dedicated process badges in the prompt status bar for background tasks and active subagents.

For details, see [Zsh Integration](#10.3).

Sources: [CHANGELOG.md:74-74]()

---

## 10.4 Debugging and Introspection

`kimi-cli` provides robust observability tools for deep runtime diagnostics.

- **Visualization Dashboard**: `kimi vis` offers an inspection interface to trace step execution and event streams (`wire.jsonl`).
- **Step Retries**: Wire protocol events (`StepRetry`) provide granular insights when an LLM interaction encounters transient failure conditions.

For details, see [Debugging and Introspection](#10.4).

Sources: [CHANGELOG.md:53-54]()

---

## 10.5 Additional Directories

Workspace scopes can be programmatically expanded beyond the immediate working directory.

- **Skill Discovery**: Automatic indexing scans project-level, user-level, and extra paths, handling scope priority conflicts (`Project > User > Extra > Built-in`).
- **Path Resolution**: Filesystem tools accept cross-platform path notations for unified execution.

For details, see [Additional Directories](#10.5).

Sources: [CHANGELOG.md:52-52](), [CHANGELOG.md:82-82]()

---

## 10.6 Examples and Programmatic Usage

The codebase supplies reference scripts under `examples/` demonstrating programmatic invocation of agent internals.

- **Custom Souls**: Demonstrates subclassing `KimiSoul` and building customized event handling loops.
- **SDK Integration**: Utilizes the thin `kimi-sdk` wrapper around `kosong` for bespoke applications.

For details, see [Examples and Programmatic Usage](#10.6).

Sources: [CHANGELOG.md:1-10]()

---

## 10.7 Auto-Update and Migration Nudges

Internal routines manage software lifecycle updates and user migration paths.

- **`/upgrade` Command**: Triggers automated migration of settings and session stores to newer distributions.
- **Changelog Parsing**: Integrated changelog readers extract release notes dynamically for user-facing upgrade nudges.

For details, see [Auto-Update and Migration Nudges](#10.7).

Sources: [CHANGELOG.md:1-10](), [CHANGELOG.md:19-19]()

---

# Page: Thinking Mode

# Thinking Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/env-vars.md](docs/en/configuration/env-vars.md)
- [docs/zh/configuration/env-vars.md](docs/zh/configuration/env-vars.md)
- [packages/kosong/src/kosong/chat_provider/__init__.py](packages/kosong/src/kosong/chat_provider/__init__.py)
- [packages/kosong/src/kosong/chat_provider/kimi.py](packages/kosong/src/kosong/chat_provider/kimi.py)
- [packages/kosong/src/kosong/chat_provider/openai_common.py](packages/kosong/src/kosong/chat_provider/openai_common.py)
- [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py](packages/kosong/src/kosong/contrib/chat_provider/anthropic.py)
- [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py](packages/kosong/src/kosong/contrib/chat_provider/google_genai.py)
- [packages/kosong/tests/api_snapshot_tests/test_anthropic.py](packages/kosong/tests/api_snapshot_tests/test_anthropic.py)
- [packages/kosong/tests/api_snapshot_tests/test_kimi.py](packages/kosong/tests/api_snapshot_tests/test_kimi.py)
- [packages/kosong/tests/api_snapshot_tests/test_openai_responses.py](packages/kosong/tests/api_snapshot_tests/test_openai_responses.py)
- [packages/kosong/tests/test_anthropic_thinking.py](packages/kosong/tests/test_anthropic_thinking.py)
- [packages/kosong/tests/test_openai_common.py](packages/kosong/tests/test_openai_common.py)
- [src/kimi_cli/llm.py](src/kimi_cli/llm.py)
- [tests/core/test_create_llm.py](tests/core/test_create_llm.py)
- [tests/e2e/test_kimi_empty_tool_call_content_e2e.py](tests/e2e/test_kimi_empty_tool_call_content_e2e.py)

</details>



This page explains thinking mode for reasoning models, thinking effort tiers, `always_thinking` capability, preserved thinking across turns, and how thinking configuration affects LLM behavior within Kimi Code CLI.

For information about model configuration and provider setup, see [9.3. Model Configuration](). For details on LLM integration, see [3.5. LLM Integration and Provider System]().

## Overview

Thinking mode is a model capability that enables explicit reasoning during response generation. When enabled, the model generates reasoning steps (represented as `ThinkPart` objects) before producing its final output or invoking tools. This reasoning process is visible to the user and consumes additional completion tokens, but typically results in more accurate and thoughtful responses for complex coding and logic tasks.

There are two primary capability flags defined in the system:
1. **Toggleable thinking** (`thinking` capability): Models that support extended reasoning but can operate with thinking enabled or disabled `[src/kimi_cli/llm.py:45-45]()`.
2. **Always-thinking models** (`always_thinking` capability): Models that mandate reasoning on every request and cannot disable it `[src/kimi_cli/llm.py:45-45]()`.

The system supports multiple thinking effort tiers (`off`, `low`, `medium`, `high`, `xhigh`, `max`), which are defined as the `ThinkingEffort` type and mapped to provider-specific parameters `[packages/kosong/src/kosong/chat_provider/__init__.py:122-136]()`.

Sources: [src/kimi_cli/llm.py:45-45](), [packages/kosong/src/kosong/chat_provider/__init__.py:122-136]()

## Model Capabilities System

The system defines model capabilities via the `ModelCapability` type alias to gate features like multi-modal input and reasoning `[src/kimi_cli/llm.py:45-46]()`.

| Capability | Description |
| :--- | :--- |
| `thinking` | Model supports extended reasoning that can be toggled on/off `[src/kimi_cli/llm.py:45-45]()`. |
| `always_thinking` | Model always uses thinking mode and cannot disable it `[src/kimi_cli/llm.py:45-45]()`. |
| `image_in` | Model can process image inputs `[src/kimi_cli/llm.py:45-45]()`. |
| `video_in` | Model can process video inputs `[src/kimi_cli/llm.py:45-45]()`. |

### Capability Derivation Logic

The `create_llm` function inspects the `capabilities` set on an `LLMModel` configuration to initialize the underlying `ChatProvider` with appropriate reasoning parameters `[src/kimi_cli/llm.py:56-58]()`.

Title: "Capability Association in LLM Creation"
```mermaid
flowchart TD
    Config["LLMModel"] -- "capabilities: set[ModelCapability]" --> LLMObj["LLM"]
    LLMObj -- "chat_provider: ChatProvider" --> Kosong["kosong.ChatProvider"]

    subgraph "Logic in create_llm (src/kimi_cli/llm.py)"
        CheckAlways["'always_thinking' in capabilities?"]
        CheckToggle["'thinking' in capabilities?"]
    end

    LLMObj --> CheckAlways
    CheckAlways -->|Yes| ApplyHigh["chat_provider.with_thinking('high')"]
    CheckAlways -->|No| CheckToggle
    CheckToggle -->|Yes| ApplyUserPref["Apply user 'thinking' toggle via with_thinking()"]
```
Sources: [src/kimi_cli/llm.py:45-46](), [src/kimi_cli/llm.py:56-58](), [packages/kosong/src/kosong/chat_provider/__init__.py:55-60]()

## Provider Implementation Details

Different providers implement thinking mode using various API structures. The `kosong` abstraction layer normalizes these differences behind the `ChatProvider` protocol `[packages/kosong/src/kosong/chat_provider/__init__.py:16-60]()`.

### Kimi (Moonshot)
The `Kimi` provider supports reasoning via the `thinking` configuration dictionary in the request body `[packages/kosong/src/kosong/chat_provider/kimi.py:55-65]()`.
* **Method**: `with_thinking(effort)` stores the effort level and configures `extra_body` for subsequent requests `[packages/kosong/src/kosong/chat_provider/kimi.py:109-113]()`, `[packages/kosong/src/kosong/chat_provider/kimi.py:205-220]()`.
* **Preserved Thinking**: Kimi supports `thinking.keep`, which allows reasoning content to be preserved across multi-turn conversations. Setting this to `"all"` via the `KIMI_MODEL_THINKING_KEEP` environment variable instructs the API to retain historical reasoning `[packages/kosong/src/kosong/chat_provider/kimi.py:57-61]()`, `[docs/en/configuration/env-vars.md:94-108]()`.

### Anthropic
Anthropic uses a `thinking` configuration with an `effort` parameter for models supporting adaptive reasoning `[packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:56-57]()`.
* **Effort Levels**: Supports `low`, `medium`, `high`, `xhigh` (Opus 4.7 only), and `max` (Opus 4.6 family, Mythos) `[packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:150-165]()`.
* **Adaptive Thinking**: Detected via `_supports_adaptive_thinking(model)` `[packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:118-131]()`.
* **Clamping**: Automatically clamps unsupported effort levels to `high` using `_clamp_effort` `[packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:167-179]()`.

### Google Gemini
Gemini models use either `thinking_level` (Gemini 3) or `thinking_budget` (tokens) `[packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:31-35]()`.
* **Budget Mapping**: For non-Gemini-3 models, `low` maps to 1024 tokens, `medium` to 4096, and `high` to higher thresholds `[packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:194-203]()`.
* **Thinking Level**: Gemini 3 models map `low` to `ThinkingLevel.LOW` and `medium`/`high` to `ThinkingLevel.HIGH` `[packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:176-188]()`.

### OpenAI
OpenAI models use `reasoning_effort` for supported reasoning-capable models `[packages/kosong/src/kosong/chat_provider/openai_common.py:121-139]()`.
* **Mapping**: `thinking_effort_to_reasoning_effort` translates effort levels directly to OpenAI's native string values `[packages/kosong/src/kosong/chat_provider/openai_common.py:121-139]()`.

Title: "Provider Thinking Translation"
```mermaid
flowchart LR
    KosongProtocol["ChatProvider.with_thinking(ThinkingEffort)"]

    KosongProtocol --> KimiProv["Kimi (kimi.py)"]
    KosongProtocol --> AnthroProv["Anthropic (anthropic.py)"]
    KosongProtocol --> GoogleProv["GoogleGenAI (google_genai.py)"]
    KosongProtocol --> OpenAICommon["openai_common.py"]

    KimiProv --> KimiAPI["extra_body.thinking.type = 'enabled'"]
    AnthroProv --> AnthroAPI["thinking_config.effort = effort"]
    GoogleProv --> GoogleAPI["thinking_config.thinking_budget = tokens OR thinking_level = level"]
    OpenAICommon --> OpenAIAPI["reasoning_effort = level"]
```
Sources: [packages/kosong/src/kosong/chat_provider/kimi.py:109-113](), [packages/kosong/src/kosong/chat_provider/kimi.py:205-220](), [packages/kosong/src/kosong/contrib/chat_provider/anthropic.py:150-179](), [packages/kosong/src/kosong/contrib/chat_provider/google_genai.py:172-205](), [packages/kosong/src/kosong/chat_provider/openai_common.py:121-139]()

## Configuration and Behavior

Users control thinking mode through environment variables and configuration files:
* **Environment Variables**: `KIMI_MODEL_CAPABILITIES` forces `thinking` or `always_thinking` on a model `[docs/en/configuration/env-vars.md:56-58]()`.
* **Preserved Thinking Control**: `KIMI_MODEL_THINKING_KEEP` forwards values like `"all"` to Moonshot models `[docs/en/configuration/env-vars.md:94-108]()`.
* **`ThinkPart`**: Represents the reasoning segment in message history containing raw reasoning text (`think`) or an encrypted signature (`encrypted`) `[packages/kosong/src/kosong/message.py:40-40]()`, `[packages/kosong/tests/api_snapshot_tests/test_anthropic.py:24-24]()`.

Sources: [docs/en/configuration/env-vars.md:56-58](), [docs/en/configuration/env-vars.md:94-108](), [packages/kosong/src/kosong/message.py:40-40]()

## Summary Table

| Component | File | Role |
| :--- | :--- | :--- |
| `ThinkingEffort` | `packages/kosong/src/kosong/chat_provider/__init__.py` | Literal type defining supported reasoning levels: `off`, `low`, `medium`, `high`, `xhigh`, `max` `[packages/kosong/src/kosong/chat_provider/__init__.py:122-122]()`. |
| `ThinkPart` | `packages/kosong/src/kosong/message.py` | Represents a segment of reasoning content in a `Message` `[packages/kosong/src/kosong/message.py:40-40]()`. |
| `with_thinking` | `packages/kosong/src/kosong/chat_provider/kimi.py` | Configures the Kimi provider for reasoning via `extra_body` `[packages/kosong/src/kosong/chat_provider/kimi.py:205-205]()`. |
| `ThinkingConfig` | `packages/kosong/src/kosong/chat_provider/kimi.py` | TypedDict for Kimi-specific thinking parameters including `keep` `[packages/kosong/src/kosong/chat_provider/kimi.py:55-61]()`. |
| `LLM` | `src/kimi_cli/llm.py` | Data class holding the chat provider and its derived capabilities `[src/kimi_cli/llm.py:53-58]()`. |

Sources: [packages/kosong/src/kosong/chat_provider/__init__.py:122-122](), [packages/kosong/src/kosong/message.py:40-40](), [packages/kosong/src/kosong/chat_provider/kimi.py:55-61](), [packages/kosong/src/kosong/chat_provider/kimi.py:205-205](), [src/kimi_cli/llm.py:53-58]()

---

# Page: Image and Video Input

# Image and Video Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/tools/file/read_media.py](src/kimi_cli/tools/file/read_media.py)
- [src/kimi_cli/utils/clipboard.py](src/kimi_cli/utils/clipboard.py)
- [src/kimi_cli/utils/media_tags.py](src/kimi_cli/utils/media_tags.py)
- [tests/test_attachment_cache.py](tests/test_attachment_cache.py)
- [tests/test_clipboard.py](tests/test_clipboard.py)
- [tests/tools/test_read_media_file.py](tests/tools/test_read_media_file.py)
- [tests/utils/test_message_utils.py](tests/utils/test_message_utils.py)

</details>



This page documents how `kimi-cli` handles image and video input from two distinct entry points: **interactive clipboard pasting** (Ctrl-V in the shell) and **file-based reading** via the `ReadMediaFile` tool. It covers the attachment cache, placeholder encoding, media type detection, and how content is packaged into `ImageURLPart` and `VideoURLPart` for the LLM.

---

## Overview

The system supports both images and videos as first-class input types, provided the underlying LLM model declares the corresponding capabilities (`image_in` or `video_in`).

### Media Input Data Flow

```mermaid
graph TD
    subgraph "User Interaction"
        UserPaste["UserPressCtrlV"] --> CustomPromptSession["CustomPromptSession"]
        CustomPromptSession --> grab_media_from_clipboard["grab_media_from_clipboard()"]
        grab_media_from_clipboard --> ClipboardResult["ClipboardResult"]
        ClipboardResult --> store_media["store_image() / store_bytes()"]
        store_media --> AttachmentCache["AttachmentCache"]
        AttachmentCache --> PromptBuffer["PromptBuffer"]
        PromptBuffer --> load_content_parts["load_content_parts()"]
    end

    subgraph "Agent Tool Execution"
        AgentCall["AgentExecution"] --> ReadMediaFileCall["ReadMediaFile(params)"]
        ReadMediaFileCall --> detect_file_type["detect_file_type()"]
        detect_file_type -->|["image"]| ImageURLPart["ImageURLPart"]
        detect_file_type -->|["video (Kimi)"]| UploadVideo["chat_provider.files.upload_video()"]
        detect_file_type -->|["video (other)"]| VideoURLPart["VideoURLPart"]
    end

    load_content_parts --> ChatProvider["ChatProvider"]
    ImageURLPart --> ChatProvider
    UploadVideo --> ChatProvider
    VideoURLPart --> ChatProvider
```

Sources: [src/kimi_cli/tools/file/read_media.py:92-148](), [src/kimi_cli/tools/file/utils.py:1-30](), [src/kimi_cli/wire/types.py:1-25]()

---

## Clipboard Media Handling

When the user presses `Ctrl-V` in the interactive shell, the `CustomPromptSession` triggers a media-aware paste flow.

### Clipboard Detection

The system attempts to extract media in a platform-aware manner via `grab_media_from_clipboard()` [src/kimi_cli/utils/clipboard.py:58-102]().

1. **macOS Native**: Uses `_read_clipboard_file_paths_macos_native()` [src/kimi_cli/utils/clipboard.py:69-70]() to read file paths directly from the pasteboard. This avoids issues where copying a file in Finder results in only the file's thumbnail being pasted as raw image data.
2. **Linux Fallback**: Uses `_grab_image_linux()` [src/kimi_cli/utils/clipboard.py:105-157]() which attempts `xclip` or `wl-paste` depending on the environment variables `DISPLAY` or `WAYLAND_DISPLAY` [src/kimi_cli/utils/clipboard.py:116-117](). It uses session-aware fallback to avoid stale data from XWayland vs Wayland [src/kimi_cli/utils/clipboard.py:106-112]().
3. **PIL Fallback**: On Windows and other platforms, uses `ImageGrab.grabclipboard()` [src/kimi_cli/utils/clipboard.py:87-101]().
4. **Classification**: Detected paths are filtered to separate images from other files (videos, PDFs, etc.) using `_classify_file_paths()` [src/kimi_cli/utils/clipboard.py:160-194]() and the `_VIDEO_SUFFIXES` set [src/kimi_cli/utils/clipboard.py:18-20](). Supported video extensions include `.mp4`, `.mkv`, `.avi`, `.mov`, and others [src/kimi_cli/utils/clipboard.py:18-20]().

Sources: [src/kimi_cli/utils/clipboard.py:18-20](), [src/kimi_cli/utils/clipboard.py:58-102](), [src/kimi_cli/utils/clipboard.py:105-157](), [src/kimi_cli/utils/clipboard.py:160-194]()

### AttachmentCache

The `AttachmentCache` manages temporary storage for media before it is sent to the LLM.

| Method | Role |
| :--- | :--- |
| `store_image(image)` | Converts PIL `Image` to PNG and stores via `store_bytes` [tests/test_attachment_cache.py:19-22](). |
| `store_bytes(kind, suffix, payload)` | Writes to `~/.kimi/attachments/`, deduplicating by SHA-256 hash [tests/test_attachment_cache.py:41-53](). |
| `load_content_parts(kind, id)` | Returns a list of `ContentPart` (Text tags + Media part) for the UI/LLM [tests/test_attachment_cache.py:24-30](). |

### Placeholder Format

Upon a successful paste, a placeholder is inserted into the prompt buffer:
- **Images**: `[image:{id},{width}x{height}]`.
- **Videos**: `[video:{id}]`.

When the message is submitted, the shell resolves these tokens into actual `ImageURLPart` or `VideoURLPart` objects via `AttachmentCache.load_content_parts` [tests/test_attachment_cache.py:24-30]().

Sources: [src/kimi_cli/utils/clipboard.py:18-20](), [tests/test_attachment_cache.py:15-53](), [src/kimi_cli/wire/types.py:1-25]()

---

## ReadMediaFile Tool

The `ReadMediaFile` tool [src/kimi_cli/tools/file/read_media.py:50-51]() allows agents to inspect media files on disk.

### File Type Detection

The tool uses `detect_file_type()` [src/kimi_cli/tools/file/read_media.py:176]() which inspects the first few bytes (`MEDIA_SNIFF_BYTES`) of the file [src/kimi_cli/tools/file/read_media.py:175]().
- If it detects a text file, it returns a `ToolError` instructing the agent to use `ReadFile` instead [src/kimi_cli/tools/file/read_media.py:177-181]().
- It supports extensionless files by relying on header sniffing [tests/tools/test_read_media_file.py:43-67]().

### Handling Logic

1. **Size Validation**: Rejects files larger than `MAX_MEDIA_MEGABYTES` (100MB) [src/kimi_cli/tools/file/read_media.py:103-110]().
2. **Image Processing**: Reads bytes, generates a base64 data URL via `_to_data_url` [src/kimi_cli/tools/file/read_media.py:114-115](), and extracts dimensions via `_extract_image_size` using PIL [src/kimi_cli/tools/file/read_media.py:118-118]().
3. **Video Processing**:
   - **Kimi Provider**: If the LLM is a `Kimi` instance [src/kimi_cli/tools/file/read_media.py:121](), it uploads the video to Moonshot's file service via `llm.chat_provider.files.upload_video()` [src/kimi_cli/tools/file/read_media.py:122-125]().
   - **Generic Provider**: Encodes the video as a base64 data URL [src/kimi_cli/tools/file/read_media.py:128-130]().

Sources: [src/kimi_cli/tools/file/read_media.py:23-148](), [tests/tools/test_read_media_file.py:18-116]()

---

## Media Tagging and Content Parts

To provide context to the LLM about the media it is receiving, parts are wrapped in XML-like tags using `wrap_media_part()` [src/kimi_cli/utils/media_tags.py:22-29]().

### Content Structure

A single image input is transformed into a list of three `ContentPart` objects:
1. `TextPart`: `<image path="...">` [tests/test_attachment_cache.py:27-27]()
2. `ImageURLPart` or `VideoURLPart`: The actual media data [tests/test_attachment_cache.py:28-28]()
3. `TextPart`: `</image>` [tests/test_attachment_cache.py:29-29]()

### Code Entity Space Mapping

```mermaid
classDiagram
    class ContentPart {
        <<interface>>
        "src/kimi_cli/wire/types.py"
    }
    class ImageURLPart {
        +ImageURL image_url
        "src/kimi_cli/wire/types.py"
    }
    class VideoURLPart {
        +VideoURL video_url
        "src/kimi_cli/wire/types.py"
    }
    class ReadMediaFile {
        +__call__(Params)
        "src/kimi_cli/tools/file/read_media.py"
    }
    class AttachmentCache {
        +store_image(Image)
        +load_content_parts(kind, id)
        "src/kimi_cli/ui/shell/prompt.py"
    }
    class FileType {
        +str kind
        +str mime_type
        "src/kimi_cli/tools/file/utils.py"
    }

    ContentPart <|-- ImageURLPart
    ContentPart <|-- VideoURLPart
    ReadMediaFile ..> ImageURLPart : "creates"
    ReadMediaFile ..> VideoURLPart : "creates"
    AttachmentCache ..> ContentPart : "resolves to"
    ReadMediaFile ..> FileType : "uses for detection"
```

Sources: [src/kimi_cli/wire/types.py:1-25](), [src/kimi_cli/tools/file/read_media.py:50-51](), [src/kimi_cli/utils/media_tags.py:6-29]()

---

## Capability Enforcement

The system strictly enforces model capabilities before allowing media input.

- **Tool Initialization**: `ReadMediaFile` raises `SkipThisTool` during instantiation if the model lacks both `image_in` and `video_in` capabilities [src/kimi_cli/tools/file/read_media.py:54-57]().
- **Tool Execution**: During `__call__`, the tool specifically checks the model's `capabilities` and returns a `ToolError` if the required media type is not supported by the model [tests/tools/test_read_media_file.py:133-150]().

Sources: [src/kimi_cli/tools/file/read_media.py:54-57](), [tests/tools/test_read_media_file.py:133-150]()

---

# Page: Zsh Integration

# Zsh Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/customization/agents.md](docs/en/customization/agents.md)
- [docs/en/guides/interaction.md](docs/en/guides/interaction.md)
- [docs/en/reference/keyboard.md](docs/en/reference/keyboard.md)
- [docs/zh/customization/agents.md](docs/zh/customization/agents.md)
- [docs/zh/guides/interaction.md](docs/zh/guides/interaction.md)
- [docs/zh/reference/keyboard.md](docs/zh/reference/keyboard.md)
- [src/kimi_cli/prompts/__init__.py](src/kimi_cli/prompts/__init__.py)
- [src/kimi_cli/utils/changelog.py](src/kimi_cli/utils/changelog.py)
- [src/kimi_cli/utils/term.py](src/kimi_cli/utils/term.py)

</details>



## Purpose and Scope

This page documents the Zsh shell integration for Kimi Code CLI, which enables seamless AI agent invocation directly from the Zsh prompt via the `zsh-kimi-cli` plugin [docs/en/guides/interaction.md:5-12](). It covers the underlying terminal handling mechanisms, keyboard event triggers, installation procedures, and runtime state management.

Sources: [docs/en/guides/interaction.md:5-12]()

---

## Architecture and Control Flow

The Zsh integration bridges the host shell environment and the Kimi Code CLI REPL. When triggered, it invokes the CLI session while ensuring terminal attributes remain stable across mode switches [docs/en/guides/interaction.md:5-12](), [src/kimi_cli/utils/term.py:28-55]().

### Integration Control Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserTerminal[""Zsh Shell Prompt""]
        KeypressCtrlX[""Ctrl-X Shortcut Event""]
    end

    subgraph "CodeEntitySpace"
        UserTerminal --> KeypressCtrlX
        KeypressCtrlX --> ZshWidget[""zsh-kimi-cli Plugin Widget""]
        ZshWidget --> KimiEntryPoint[""kimi_cli REPL Launcher""]
        KimiEntryPoint --> TtySane[""src/kimi_cli/utils/term.py:ensure_tty_sane()""]
        TtySane --> TermiosSettings[""termios.tcsetattr() Configuration""]
    end
```

Sources: [docs/en/guides/interaction.md:5-12](), [src/kimi_cli/utils/term.py:28-55]()

---

## Agent and Shell Mode Toggle (`Ctrl-X`)

Kimi Code CLI supports two primary input modes within its interactive session, toggled via `Ctrl-X` [docs/en/guides/interaction.md:5-12](), [docs/en/reference/keyboard.md:9-9]():

- **Agent Mode**: The default mode where input strings are transmitted to the LLM agent for processing [docs/en/guides/interaction.md:7-9]().
- **Shell Mode**: Executes raw terminal commands directly within the interface without leaving the REPL [docs/en/guides/interaction.md:10-20]().

### Mode Transition State Machine

```mermaid
stateDiagram-v2
    state "Natural Language Space" as NL {
        [*] --> ZshPrompt: "User at Zsh shell"
        ZshPrompt --> AgentMode: "Press Ctrl-X (Plugin Launch)"
    }

    state "Code Entity Space" as CE {
        AgentMode --> ShellMode: "Toggle via Ctrl-X"
        ShellMode --> AgentMode: "Toggle via Ctrl-X"
    }

    AgentMode --> ZshPrompt: "Exit REPL (Ctrl-D)"
    ShellMode --> ZshPrompt: "Exit REPL (Ctrl-D)"
```

Sources: [docs/en/guides/interaction.md:5-12](), [docs/en/reference/keyboard.md:9-30]()

---

## Installation and Setup

### Prerequisites

1. Kimi Code CLI installed and accessible in the system `$PATH` [docs/en/guides/interaction.md:5-12]().
2. Active authentication configured [docs/en/reference/keyboard.md:9-19]().
3. Zsh configured as the interactive shell.

### Installation via Oh My Zsh

Clone the `zsh-kimi-cli` plugin into the custom plugins directory and register it in `~/.zshrc` [docs/en/guides/interaction.md:5-12]():

```sh
git clone https://github.com/MoonshotAI/zsh-kimi-cli.git \
  ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/kimi-cli
```

Add `kimi-cli` to the active plugins array in `~/.zshrc` [docs/en/guides/interaction.md:5-12]():

```sh
plugins=(... kimi-cli)
```

Sources: [docs/en/guides/interaction.md:5-12]()

---

## Terminal Sanity and State Management

To prevent terminal hangs or raw-mode corruption after raw key capturing or sudden interruptions, `kimi_cli` implements terminal attribute restoration routines [src/kimi_cli/utils/term.py:28-55]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TerminalCrash[""Terminal Raw Mode Interruption""]
    end

    subgraph "CodeEntitySpace"
        TerminalCrash --> EnsureTty[""src/kimi_cli/utils/term.py:ensure_tty_sane()""]
        EnsureTty --> CheckPlatform[""Verify sys.platform != win32""]
        CheckPlatform --> GetAttr[""termios.tcgetattr(fd)""]
        GetAttr --> ApplyDesired[""Apply termios.ISIG | termios.ICANON | termios.ECHO""]
        ApplyDesired --> SetAttr[""termios.tcsetattr(fd, termios.TCSADRAIN, attrs)""]
    end
```

Sources: [src/kimi_cli/utils/term.py:28-55]()

---

# Page: Debugging and Introspection

# Debugging and Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/kimi-vis.md](docs/en/reference/kimi-vis.md)
- [docs/zh/reference/kimi-vis.md](docs/zh/reference/kimi-vis.md)
- [src/kimi_cli/cli/export.py](src/kimi_cli/cli/export.py)
- [src/kimi_cli/soul/message.py](src/kimi_cli/soul/message.py)
- [src/kimi_cli/ui/shell/debug.py](src/kimi_cli/ui/shell/debug.py)
- [src/kimi_cli/ui/shell/setup.py](src/kimi_cli/ui/shell/setup.py)
- [src/kimi_cli/utils/message.py](src/kimi_cli/utils/message.py)
- [src/kimi_cli/vis/api/__init__.py](src/kimi_cli/vis/api/__init__.py)
- [src/kimi_cli/vis/api/sessions.py](src/kimi_cli/vis/api/sessions.py)
- [src/kimi_cli/vis/api/system.py](src/kimi_cli/vis/api/system.py)
- [src/kimi_cli/vis/app.py](src/kimi_cli/vis/app.py)
- [tests/core/test_export_cli.py](tests/core/test_export_cli.py)
- [tests/core/test_soul_message.py](tests/core/test_soul_message.py)
- [vis/src/App.tsx](vis/src/App.tsx)
- [vis/src/lib/api.ts](vis/src/lib/api.ts)
- [vis/vite.config.ts](vis/vite.config.ts)

</details>



This page covers the tools, diagnostic mechanisms, and file formats available for debugging and inspecting Kimi Code CLI sessions. Topics include the **Agent Tracing Visualizer** (`kimi vis`), session trace portability via export and import, environment introspection (`kimi info`), verbose debug logging (`--debug`), the interactive `/debug` slash command, and direct raw session trace analysis.

---

## Agent Tracing Visualizer (`kimi vis`)

The Agent Tracing Visualizer is a browser-based dashboard designed to inspect and analyze session traces [docs/en/reference/kimi-vis.md:7-8](). It presents a timeline of agent behavior, token usage statistics, and deep inspection tools for the Wire event stream.

### Architecture and Data Flow

The visualizer consists of a FastAPI backend and a React frontend. It reads session data directly from the local shared storage directory [src/kimi_cli/vis/api/sessions.py:65]().

**Natural Language to Code Entity Space: Vis Backend & Frontend Integration**

```mermaid
graph TD
    subgraph "Frontend Space (vis/src/App.tsx)"
        A["SessionsExplorer"] --> B["WireViewer"]
        A --> C["ContextViewer"]
        A --> D["StatisticsView"]
        A --> S["StateViewer"]
    end

    subgraph "API Client Space (vis/src/lib/api.ts)"
        B -->|getWireEvents| G["/api/vis/sessions/{id}/wire"]
        C -->|getContextMessages| I["/api/vis/sessions/{id}/context"]
    end

    subgraph "Backend Space (src/kimi_cli/vis/api/sessions.py)"
        G --> H["parse_wire_file_line()"]
        I --> J["collect_events()"]
        F["_scan_session_dir()"] --> M[("wire.jsonl")]
        F --> N[("context.jsonl")]
        F --> O[("state.json")]
    end
    
    H --> M
    J --> N
```
Sources: [src/kimi_cli/vis/api/sessions.py:28-42](), [src/kimi_cli/vis/api/sessions.py:90-128](), [src/kimi_cli/vis/api/sessions.py:131-202](), [vis/src/lib/api.ts:176-199](), [vis/src/App.tsx:1-107]()

### Key Components

*   **Server Lifecycle**: Started via `kimi vis`. Binds to port `5495` by default, searching sequentially up to `5504` if occupied [docs/en/reference/kimi-vis.md:17-19]().
*   **Session Discovery**: The backend scans both regular session roots and imported archives using `_find_session_dir()` [src/kimi_cli/vis/api/sessions.py:54-69]().
*   **Metadata Extraction**: `_extract_title_from_wire()` parses the initial `TurnBegin` event in `wire.jsonl` to extract titles [src/kimi_cli/vis/api/sessions.py:90-128]().
*   **Wire Normalization**: `normalizeWireEvents()` in the frontend translates generic content parts into structured views [vis/src/lib/api.ts:176-199]().
*   **Statistics Aggregation**: `computeStats()` parses `StatusUpdate` events to compute token distributions and cache hit rates [vis/src/App.tsx:53-107]().

Sources: [src/kimi_cli/vis/api/sessions.py:28-210](), [vis/src/lib/api.ts:168-199](), [vis/src/App.tsx:53-107](), [docs/en/reference/kimi-vis.md:11-31]()

---

## Session Trace Portability

### Export and Diagnostic Bundling
Sessions can be exported into self-contained archives via `kimi export` [src/kimi_cli/cli/export.py:30](). This bundles diagnostic files alongside session artifacts:
*   **Manifest Generation**: `_build_manifest()` records environment details, versions, and metadata [src/kimi_cli/cli/export.py:197-220]().
*   **Log Collection**: `_collect_recent_log_files()` gathers global log files from `~/.kimi/logs/` matching the session timeframe [src/kimi_cli/cli/export.py:130-194]().

**Natural Language to Code Entity Space: Export Pipeline**

```mermaid
graph TD
    subgraph "CLI Command (src/kimi_cli/cli/export.py)"
        E["cli.command(export)"] --> S["_find_session_by_id()"]
        E --> M["_build_manifest()"]
        E --> L["_collect_recent_log_files()"]
    end

    subgraph "Storage and Time Logic"
        S --> W["KaosPath.cwd()"]
        L --> T["_session_time_range()"]
        M --> V["kimi_cli.constant.get_version()"]
    end
```
Sources: [src/kimi_cli/cli/export.py:30-220]()

### Session Import
Imported traces are placed under `~/.kimi/imported_sessions/` [src/kimi_cli/vis/api/sessions.py:49-51]() and tagged as `imported: true` [src/kimi_cli/vis/api/sessions.py:200](), keeping them separated from active user sessions.

Sources: [src/kimi_cli/vis/api/sessions.py:49-200](), [docs/en/reference/kimi-vis.md:71-75]()

---

## Introspection and Environment Info

### `kimi info` Command
The `kimi info` command outputs version and protocol compliance details for troubleshooting:
*   `kimi_cli_version`: Installed CLI package version.
*   `agent_spec_versions`: Supported agent configuration schema versions.
*   `wire_protocol_version`: Active JSON-RPC stream protocol version.
*   `python_version`: Underlying Python runtime version.

Sources: [src/kimi_cli/vis/api/system.py:13-19]()

### System Capabilities
The frontend queries backend capabilities to enable native OS actions (e.g., `open_in_supported` for opening folders in Finder or Explorer) [src/kimi_cli/vis/api/system.py:13-19](), [vis/src/App.tsx:160-179]().

Sources: [src/kimi_cli/vis/api/system.py:13-19](), [vis/src/App.tsx:160-179]()

---

## Debug Logging and Session Trace Inspection

### `--debug` Logging
Enabling `--debug` increases verbosity across the logging pipeline. The `utils/logging.py` module sets up `StderrRedirector` to capture standard error streams and route them safely through Loguru [src/kimi_cli/utils/logging.py:15-105]().

Sources: [src/kimi_cli/utils/logging.py:15-124]()

### `/debug` Slash Command
Inside the interactive shell, typing `/debug` invokes the debug command registry handler [src/kimi_cli/ui/shell/debug.py:147-190]().

**Natural Language to Code Entity Space: `/debug` Inspection**

```mermaid
graph TD
    subgraph "Shell UI (src/kimi_cli/ui/shell/debug.py)"
        A["registry.command(debug)"] --> C["app.soul.context"]
    end

    subgraph "Context Introspection"
        C --> H["context.history"]
        C --> T["context.token_count"]
        C --> K["context.n_checkpoints"]
    end

    subgraph "Rich Formatting"
        H --> F["_format_message(msg, idx)"]
        F --> P["_format_content_part(part)"]
        F --> TC["_format_tool_call(tool_call)"]
    end

    subgraph "Console Presentation"
        P --> R["console.pager()"]
        TC --> R
    end
```
Sources: [src/kimi_cli/ui/shell/debug.py:30-190]()

#### Output Structure
*   **Context Info**: Summary statistics including total messages, token count, and checkpoint count [src/kimi_cli/ui/shell/debug.py:167-176]().
*   **Formatted Messages**: Color-coded panels per role (`system`, `user`, `assistant`, `tool`) [src/kimi_cli/ui/shell/debug.py:93-144]().
*   **Content Parts**: Handles `TextPart`, `ThinkPart` (cyan panel), and media parts (`ImageURLPart`, `AudioURLPart`, `VideoURLPart`) [src/kimi_cli/ui/shell/debug.py:30-66]().
*   **Tool Calls**: Rendered with JSON syntax highlighting for arguments [src/kimi_cli/ui/shell/debug.py:69-90]().

Sources: [src/kimi_cli/ui/shell/debug.py:30-190]()

### Session Trace Files
Every session maintains structured files under its session directory:
*   **`wire.jsonl`**: Line-delimited JSON log of Wire protocol events (`TurnBegin`, `StepBegin`, `ToolCall`, `ToolResult`, etc.).
*   **`context.jsonl`**: Complete message history containing `kosong.message.Message` instances, managed by helpers like `tool_result_to_message()` [src/kimi_cli/soul/message.py:35-62]() and `message_stringify()` [src/kimi_cli/utils/message.py:8-24]().
*   **`state.json`**: Runtime variables and configurations.
*   **`metadata.json`**: Creation timestamps, titles, and paths.

Sources: [src/kimi_cli/soul/message.py:35-62](), [src/kimi_cli/utils/message.py:8-24]()

---

# Page: Additional Directories

# Additional Directories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/agents/default/system.md](src/kimi_cli/agents/default/system.md)
- [src/kimi_cli/session_state.py](src/kimi_cli/session_state.py)
- [src/kimi_cli/utils/frontmatter.py](src/kimi_cli/utils/frontmatter.py)
- [src/kimi_cli/utils/path.py](src/kimi_cli/utils/path.py)
- [tests/core/test_default_agent.py](tests/core/test_default_agent.py)
- [tests/core/test_session.py](tests/core/test_session.py)
- [tests/utils/test_list_directory.py](tests/utils/test_list_directory.py)

</details>



Additional directories expand the workspace scope beyond the primary working directory (`work_dir`), granting file tools access to files and directories located elsewhere on the host system. This mechanism is essential for multi-repository workflows, shared libraries, or external documentation references.

## Overview and Persistence

The additional directories subsystem allows registering external paths via command-line flags or runtime commands. Once registered, these paths are bound to the session and persisted across session lifecycles.

- **CLI Flag Registration**: Additional directories can be specified at startup using the `--add-dir` option, which can be repeated multiple times (`[src/kimi_cli/cli/__init__.py:119-131]()`, `[docs/en/reference/kimi-command.md:47-48]()`).
- **Session State Persistence**: Registered paths are stored within the `SessionState` structure (`[src/kimi_cli/session_state.py:28-31]()`), ensuring they are automatically restored when a session is resumed (`[docs/en/guides/sessions.md:63-70]()`).
- **Subagent Inheritance**: Subagent instances inherit the runtime environment, gaining access to all additional directories registered in the root session (`[src/kimi_cli/soul/agent.py:198-198]()`).

Sources: `[src/kimi_cli/cli/__init__.py:119-131]()`, `[src/kimi_cli/session_state.py:28-31]()`, `[src/kimi_cli/soul/agent.py:198-198]()`

## Architecture and Data Flow

The architecture connects user-provided input paths from natural language or CLI entry points into internal `KaosPath` objects managed by the `Runtime` class.

**Title: Additional Directories Data Flow bridging Natural Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLI_Argument:--add-dir"]
        Slash["Slash_Command:/add-dir"]
    end

    subgraph "CodeEntitySpace"
        Runtime["kimi_cli.soul.agent:Runtime"]
        PathUtils["kimi_cli.utils.path:list_directory"]
        Session["kimi_cli.session:Session"]
    end

    CLI --> Runtime
    Slash --> Runtime
    Runtime --> PathUtils
    Runtime --> Session
```

Sources: `[src/kimi_cli/cli/__init__.py:119-131]()`, `[src/kimi_cli/utils/path.py:87-133]()`, `[src/kimi_cli/soul/agent.py:198-198]()`

### Key Components

- **`Runtime.additional_dirs`**: A collection of `KaosPath` instances storing the verified extra workspace roots (`[src/kimi_cli/soul/agent.py:198-198]()`).
- **`Runtime.builtin_args.KIMI_ADDITIONAL_DIRS_INFO`**: Formatted directory trees injected into system prompt templates (`[src/kimi_cli/soul/agent.py:60-61]()`).
- **`list_directory()`**: Generates directory tree summaries for prompt injection while respecting strict depth and token bounds (`[src/kimi_cli/utils/path.py:87-133]()`).

Sources: `[src/kimi_cli/soul/agent.py:46-66]()`, `[src/kimi_cli/utils/path.py:87-133]()`

## System Prompt Integration and Formatting

To maintain context window efficiency, additional directories are summarized via `list_directory()` with bounded collection widths:
- **`_LIST_DIR_ROOT_WIDTH` (30)**: Maximum entries collected at the root level of any additional directory (`[src/kimi_cli/utils/path.py:61-61]()`).
- **`_LIST_DIR_CHILD_WIDTH` (10)**: Maximum entries collected for first-level subdirectories (`[src/kimi_cli/utils/path.py:62-62]()`).
- **Truncation Markers**: Exceeding entries append truncation footers such as `... and N more entries` (`[src/kimi_cli/utils/path.py:103-131]()`).

Sources: `[src/kimi_cli/utils/path.py:61-62]()`, `[src/kimi_cli/utils/path.py:103-131]()`

## Path Validation and Security

File operations targeting additional directories undergo strict normalization and validation to prevent unauthorized access outside the defined workspace scope.

**Title: Workspace Validation Logic bridging Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInput["Model_Or_User_Input_Path"]
    end

    subgraph "CodeEntitySpace"
        Normalize["kimi_cli.utils.path:kaos_path_from_user_input"]
        NativeNormalize["kimi_cli.utils.path:normalize_user_path"]
        FileTool["kimi_cli.tools.file.read:_validate_path"]
    end

    UserInput --> Normalize
    Normalize --> NativeNormalize
    NativeNormalize --> FileTool
```

- **`kaos_path_from_user_input()`**: Converts raw model strings into `KaosPath` instances, applying tilde expansion and platform path adjustments (`[src/kimi_cli/utils/path.py:175-188]()`).
- **`normalize_user_path()`**: Resolves MSYS/Cygwin POSIX-style paths (e.g., `/c/Users/...`) into native Windows representations when running on Windows platforms (`[src/kimi_cli/utils/path.py:148-172]()`).

Sources: `[src/kimi_cli/utils/path.py:148-188]()`, `[src/kimi_cli/tools/file/read.py:81-98]()`

## Tool Integration Summary

| Tool | Behavior in Additional Directories |
| :--- | :--- |
| **`ReadFile`** | Permitted to read files residing within additional directories after path validation (`[src/kimi_cli/tools/file/read.py:79-88]()`). |
| **`WriteFile`** | Permitted to write and update files within additional directories, subject to standard approval gating (`[src/kimi_cli/tools/file/write.py:138-143]()`). |
| **`StrReplaceFile`** | Executes string replacement patches on files located in additional directories (`[src/kimi_cli/tools/file/replace.py:152-157]()`). |
| **`Glob`** | Searches file patterns inside additional directories when given absolute paths (`[src/kimi_cli/tools/file/glob.py:83-102]()`). |

Sources: `[src/kimi_cli/tools/file/read.py:79-88]()`, `[src/kimi_cli/tools/file/write.py:138-143]()`, `[src/kimi_cli/tools/file/replace.py:152-157]()`, `[src/kimi_cli/tools/file/glob.py:83-102]()`

---

# Page: Examples and Programmatic Usage

# Examples and Programmatic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom-kimi-soul/main.py](examples/custom-kimi-soul/main.py)
- [examples/kimi-cli-wire-messages/main.py](examples/kimi-cli-wire-messages/main.py)
- [examples/kimi-psql/README.md](examples/kimi-psql/README.md)
- [examples/kimi-psql/agent.yaml](examples/kimi-psql/agent.yaml)
- [examples/kimi-psql/main.py](examples/kimi-psql/main.py)
- [examples/kimi-psql/pyproject.toml](examples/kimi-psql/pyproject.toml)
- [examples/sample-plugin/SKILL.md](examples/sample-plugin/SKILL.md)
- [examples/sample-plugin/plugin.json](examples/sample-plugin/plugin.json)
- [examples/sample-plugin/scripts/calc.ts](examples/sample-plugin/scripts/calc.ts)
- [examples/sample-plugin/scripts/greet.py](examples/sample-plugin/scripts/greet.py)
- [src/kimi_cli/plugin/__init__.py](src/kimi_cli/plugin/__init__.py)
- [src/kimi_cli/plugin/manager.py](src/kimi_cli/plugin/manager.py)
- [src/kimi_cli/plugin/tool.py](src/kimi_cli/plugin/tool.py)

</details>



## Purpose and Scope
The `kimi-cli` repository includes an `examples/` directory demonstrating how to integrate the agent system into custom applications, extend its core logic, or consume its output programmatically. This page documents the primary patterns for programmatic usage, ranging from custom `KimiSoul` subclasses and wire message streaming to stream-json output, custom tool integration via agent YAML files, sample plugins, and the `kimi-psql` interactive terminal example.

Sources: [examples/kimi-cli-wire-messages/main.py:1-28](), [examples/custom-kimi-soul/main.py:22-114](), [examples/kimi-psql/main.py:1-191](), [examples/sample-plugin/plugin.json:1-42]()

---

## Programmatic Execution and Wire Streaming

The `Wire` protocol is the backbone of programmatic communication in Kimi CLI. It allows external applications to observe the agent's internal state transitions, tool calls, and streaming content parts in real-time.

### The Wire Protocol
The `Wire` class acts as a multi-producer, single-consumer (SPMC) channel between the `Soul` (agent logic) and the UI or programmatic caller [src/kimi_cli/wire/__init__.py:18-21]().
- **Soul Side**: Uses `WireSoulSide` to publish `WireMessage` objects [src/kimi_cli/wire/__init__.py:66-74](). It handles message buffering and merging for `MergeableMixin` types [src/kimi_cli/wire/__init__.py:87-98]().
- **UI Side**: Uses `WireUISide` to receive messages, with optional merging of content parts [src/kimi_cli/wire/__init__.py:115-129]().
- **Persistence**: If a `WireFile` is provided during initialization, the `_WireRecorder` asynchronously persists all messages to a JSONL file [src/kimi_cli/wire/__init__.py:130-148]().

### Wire Message Streaming Example
The example in `examples/kimi-cli-wire-messages/main.py` shows how to use `KimiCLI.run()` to consume `WireMessage` objects programmatically. By setting `merge_wire_messages=True`, the generator yields consolidated events suitable for real-time display or processing [examples/kimi-cli-wire-messages/main.py:16-20]().

Title: "KimiCLI Programmatic Wire Flow"
```mermaid
sequenceDiagram
    participant App as "ExternalPythonApp"
    participant KCLI as "KimiCLI.create()"
    participant RS as "run_soul()"
    participant S as "KimiSoul"
    participant W as "Wire"
    participant WR as "_WireRecorder"

    App->>KCLI: "KimiCLI.create(session)"
    KCLI-->>App: "instance"
    App->>RS: "run_soul(soul, user_input, ui_loop_fn, wire_file)"
    RS->>W: "Initialize Wire(file_backend=wire_file)"
    W->>WR: "Start _consume_loop()"
    loop ReceiveMessages
        RS-->>App: "ui_loop_fn(wire.ui_side)"
        App->>App: "Process WireMessage"
    end
    S->>W: "soul_side.send(TurnBegin)"
    S->>S: "_step()"
    S->>W: "soul_side.send(TextPart)"
    W->>WR: "_record(TextPart)"
    WR->>WR: "wire_file.append_message()"
```
Sources: [examples/kimi-cli-wire-messages/main.py:1-28](), [src/kimi_cli/soul/__init__.py:179-209](), [src/kimi_cli/wire/__init__.py:18-148]()

---

## Custom Soul Implementations

A "Soul" is a protocol-based abstraction defining the agent's behavior and status [src/kimi_cli/soul/__init__.py:104-169]().

### Customizing KimiSoul (Hakimi Example)
The `HakimiSoul` example demonstrates subclassing `KimiSoul` to override initialization logic. It manually constructs a `Runtime` with a specific `OAuthManager`, `LLM`, and `Session`, and attaches a custom `SimpleToolset` [examples/custom-kimi-soul/main.py:22-48](). The `run` method is also overridden to ensure context is restored before execution [examples/custom-kimi-soul/main.py:56-64]().

### Tool Integration in Custom Souls
Developers can define tools using the `CallableTool2` base class and inject them into the `Soul`.
- **MyBashTool**: A simple wrapper around `subprocess.run` [examples/custom-kimi-soul/main.py:71-87]().
- **Dependency Injection**: Tools receive parameters via Pydantic models (e.g., `MyBashParams`) [examples/custom-kimi-soul/main.py:67-69]().

| Entity Name | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Soul Protocol** | `Soul` | [src/kimi_cli/soul/__init__.py:104]() |
| **Base Agent Logic** | `KimiSoul` | [src/kimi_cli/soul/kimisoul.py:30]() |
| **Custom Soul** | `HakimiSoul` | [examples/custom-kimi-soul/main.py:22]() |
| **Tool Base Class** | `CallableTool2` | [examples/custom-kimi-soul/main.py:71]() |
| **Custom Tool** | `MyBashTool` | [examples/custom-kimi-soul/main.py:71]() |

Sources: [src/kimi_cli/soul/__init__.py:104-169](), [examples/custom-kimi-soul/main.py:22-87]()

---

## Domain-Specific Integration: `kimi-psql`

The `kimi-psql` example demonstrates a complex integration where Kimi acts as an AI layer for the `psql` interactive terminal [examples/kimi-psql/README.md:1-9]().

### Key Components
1.  **Custom Tool**: `ExecuteSql` implements `CallableTool2` to provide read-only database introspection using `psycopg` [examples/kimi-psql/main.py:53-131](). It uses a read-only transaction for safety [examples/kimi-psql/main.py:87]().
2.  **PTY Management**: `PsqlProcess` manages a real `psql` subprocess using a pseudo-terminal (`pty.fork()`), allowing the user to switch between AI assistance and a native SQL shell [examples/kimi-psql/main.py:141-191]().
3.  **Agent Configuration**: The `agent.yaml` file defines the `kimi-psql` agent, extending the default agent and providing a specific `system_prompt_args` to guide the AI in using the `ExecuteSql` tool [examples/kimi-psql/agent.yaml:1-33]().
4.  **Visualizer Integration**: The example uses `kimi_cli.ui.shell.visualize` to render the agent's thoughts and tool results with the same rich formatting as the main CLI [kimi_cli/ui/shell/visualize.py]().

Title: "kimi-psql Natural Language to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserPrompt: 'List all tables'"]
        AIResponse["AssistantMessage: 'Here are the tables...'"]
    end

    subgraph "CodeEntitySpace"
        Tool["ExecuteSql (CallableTool2)"]
        Proc["PsqlProcess (pty.fork)"]
        Soul["KimiSoul (Agent)"]
        UI["visualize (Rich UI)"]
        DB[(PostgreSQL)]
        Term[Terminal]
    end

    UserQuery --> Soul
    Soul --> Tool
    Tool -- "psycopg.AsyncConnection" --> DB
    DB --> Tool
    Tool --> UI
    UI --> AIResponse
    Proc -- "pty.fork()" --> Term
    Soul -- "Ctrl-X toggle" --> Proc
    Proc -- "signal.SIGWINCH" --> Term
```
Sources: [examples/kimi-psql/main.py:53-191](), [examples/kimi-psql/README.md:1-22](), [examples/kimi-psql/agent.yaml:1-33]()

---

## JSON Streaming and Scriptable Output

For integration with shell scripts or other languages, Kimi CLI provides a `stream-json` mode implemented in the `Print` UI class [src/kimi_cli/ui/print/__init__.py:36-61]().

### Input and Output Formats
Using `kimi --print` with `--input-format stream-json` and `--output-format stream-json` enables full duplex programmatic control.
- **Input**: The CLI reads commands line-by-line from `stdin` using `_read_next_command` [src/kimi_cli/ui/print/__init__.py:83-86]().
- **Output**: The `visualize` function in print mode serializes `WireMessage` objects to JSON and writes them to `stdout` [src/kimi_cli/ui/print/__init__.py:96]().
- **Background Task Handling**: The `Print` mode includes logic to wait for background tasks to finish before exiting, governed by `print_wait_ceiling_s` configuration [src/kimi_cli/ui/print/__init__.py:118-159]().

Sources: [src/kimi_cli/ui/print/__init__.py:36-160](), [src/kimi_cli/soul/__init__.py:179-202]()

---

## Plugin System and Custom Tool Integration

The `examples/sample-plugin` directory showcases how to create and integrate custom tools using the Kimi CLI plugin system. Plugins allow extending Kimi CLI's capabilities with external scripts or applications.

### Plugin Structure
A plugin is defined by a `plugin.json` file and a directory containing the tool scripts.
- **`plugin.json`**: This manifest describes the plugin, its tools, and how they should be invoked.
    - `name`, `version`, `description`: Basic metadata [examples/sample-plugin/plugin.json:2-4]().
    - `tools`: A list of `PluginToolSpec` objects, each defining a tool [src/kimi_cli/plugin/__init__.py:21-28]().
        - `name`: The tool's name [examples/sample-plugin/plugin.json:7]().
        - `description`: A natural language description for the LLM [examples/sample-plugin/plugin.json:8]().
        - `command`: The command-line arguments to execute the tool (e.g., `["python3", "scripts/greet.py"]`) [examples/sample-plugin/plugin.json:9]().
        - `parameters`: A JSON Schema defining the tool's input parameters [examples/sample-plugin/plugin.json:10-24]().
- **Tool Scripts**: Executable scripts that implement the tool's logic. They receive parameters via `stdin` as JSON and output results to `stdout` [src/kimi_cli/plugin/tool.py:86-92]().
    - `scripts/greet.py`: A Python script for generating greetings [examples/sample-plugin/scripts/greet.py:1-18]().
    - `scripts/calc.ts`: A TypeScript script for evaluating math expressions [examples/sample-plugin/scripts/calc.ts:1-24](). This demonstrates language agnosticism.

### Plugin Tool Execution
The `PluginTool` class wraps the external tool execution [src/kimi_cli/plugin/tool.py:37-131]().
- **Subprocess Execution**: `PluginTool` executes the `command` in a subprocess, passing parameters via `stdin` and capturing `stdout`/`stderr` [src/kimi_cli/plugin/tool.py:89-96]().
- **Environment Injection**: Host values (like API keys) are dynamically injected as environment variables into the subprocess using `_build_env()` to ensure credentials are fresh and secure [src/kimi_cli/plugin/tool.py:68-78]().
- **Approval**: If an `Approval` runtime is present, tool execution can be gated by user approval [src/kimi_cli/plugin/tool.py:81-84]().

### Plugin Management
- `load_plugin_tools()`: Scans the plugins directory and creates `PluginTool` instances [src/kimi_cli/plugin/tool.py:133-173]().
- `install_plugin()`: Handles copying plugin files, injecting configuration, and writing runtime metadata [src/kimi_cli/plugin/manager.py:70-109]().
- `refresh_plugin_configs()`: Re-injects host values into plugin configurations at startup to keep credentials up-to-date [src/kimi_cli/plugin/manager.py:111-130]().

Title: "Sample Plugin Natural Language to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserRequest: 'greet Alice in Chinese'"]
        AIOutput["AssistantResponse: '你好, Alice!'"]
    end

    subgraph "CodeEntitySpace"
        KCLI["KimiCLI"]
        Agent["KimiSoul (Agent)"]
        PluginTool["PluginTool (CallableTool)"]
        Script["ExternalScript (scripts/greet.py)"]
    end

    UserReq --> KCLI
    KCLI --> Agent
    Agent --> AgentLoop["_step()"]
    AgentLoop --> PluginTool
    PluginTool -- "_build_env()" --> Env["Host Values (API Key)"]
    PluginTool -- "asyncio.create_subprocess_exec" --> Script
    Script --> PluginTool
    PluginTool --> Agent
    Agent --> AIOutput
```
Sources: [examples/sample-plugin/plugin.json:1-42](), [examples/sample-plugin/scripts/calc.ts:1-24](), [examples/sample-plugin/scripts/greet.py:1-18](), [src/kimi_cli/plugin/tool.py:37-173](), [src/kimi_cli/plugin/manager.py:70-130]()

---

# Page: Auto-Update and Migration Nudges

# Auto-Update and Migration Nudges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/__main__.py](src/kimi_cli/__main__.py)
- [src/kimi_cli/acp/server.py](src/kimi_cli/acp/server.py)
- [src/kimi_cli/deprecation.py](src/kimi_cli/deprecation.py)
- [src/kimi_cli/ui/shell/migration_nudge.py](src/kimi_cli/ui/shell/migration_nudge.py)
- [src/kimi_cli/ui/shell/update.py](src/kimi_cli/ui/shell/update.py)
- [tests/acp/conftest.py](tests/acp/conftest.py)
- [tests/acp/test_protocol_v1.py](tests/acp/test_protocol_v1.py)
- [tests/cli/test_deprecation_gate.py](tests/cli/test_deprecation_gate.py)
- [tests/core/test_exit_nudge.py](tests/core/test_exit_nudge.py)
- [tests/core/test_migration_nudge.py](tests/core/test_migration_nudge.py)
- [tests/core/test_startup_imports.py](tests/core/test_startup_imports.py)
- [tests/core/test_startup_progress.py](tests/core/test_startup_progress.py)
- [tests/core/test_welcome_migration_item.py](tests/core/test_welcome_migration_item.py)
- [tests/ui/test_update_gate.py](tests/ui/test_update_gate.py)
- [tests/ui_and_conv/test_shell_upgrade_slash.py](tests/ui_and_conv/test_shell_upgrade_slash.py)

</details>



This page documents the technical implementation of Kimi CLI's update mechanisms, manual update commands, changelog parsing, and the deprecation/migration infrastructure designed to transition users to the Kimi Code application. It covers `src/kimi_cli/ui/shell/update.py`, `src/kimi_cli/ui/shell/migration_nudge.py`, `src/kimi_cli/deprecation.py`, and `src/kimi_cli/__main__.py`.

---

## 1. Update Gate Mechanism

The update gate actively checks for newer versions during shell startup and prompts the user interactively before proceeding.

### Implementation Details

The update evaluation lifecycle is orchestrated by `check_update_gate()` [src/kimi_cli/ui/shell/update.py:300-322](), which performs the following guard checks:
1. **Environment Flag**: Respects `KIMI_CLI_NO_AUTO_UPDATE` to bypass remote checks [src/kimi_cli/ui/shell/update.py:304-305]().
2. **Interactive TTY Validation**: Asserts `sys.stdin.isatty()` and `sys.stdout.isatty()` are both active to prevent blocking non-interactive sessions [src/kimi_cli/ui/shell/update.py:306-308]().
3. **Version Resolution**: Compares the local package version (`kimi_cli.constant.VERSION`) against the cached latest version file (`LATEST_VERSION_FILE`) using `semver_tuple()` [src/kimi_cli/ui/shell/update.py:54-64]().
4. **Skipped Versions**: Evaluates `SKIPPED_VERSION_FILE` to honor user opt-outs for specific release tags [src/kimi_cli/ui/shell/update.py:318-320]().

When a newer version is identified, `_run_update_gate()` [src/kimi_cli/ui/shell/update.py:324-341]() prompts the user via `prompt_toolkit.shortcuts.confirm()`. If confirmed, `_do_update()` [src/kimi_cli/ui/shell/update.py:343-381]() is executed based on the detected packaging format (`uv`/PyPI vs. direct platform binary download).

```mermaid
graph TD
    A["KimiCLI.create()"] --> B["check_update_gate()"]
    B --> C{"Check env KIMI_CLI_NO_AUTO_UPDATE & TTY"}
    C -->|Passed| D["semver_tuple() comparison vs LATEST_VERSION_FILE"]
    D -->|Newer Available| E["_run_update_gate()"]
    E -->|User Confirms| F["_do_update()"]
    F -->|PyPI Install| G["subprocess.run('uv tool upgrade kimi-cli')"]
    F -->|Binary Install| H["_detect_target() & SHA256 Verification"]
    D -->|Up to Date / Skipped| I["Continue Startup"]
```
**Diagram: Update Gate Execution Flow**
Sources: `[src/kimi_cli/ui/shell/update.py:54-64]`, `[src/kimi_cli/ui/shell/update.py:300-341]`, `[src/kimi_cli/ui/shell/update.py:343-381]()`

---

## 2. `/update` and `/upgrade` Commands

Users can manually invoke update or upgrade flows via slash commands inside the interactive REPL.

### `/update` and `/upgrade` Execution

* **`/update`**: Triggers a manual check against `LATEST_VERSION_URL` [src/kimi_cli/ui/shell/update.py:29-30](), comparing versions and executing `_do_update()` if an upgrade path exists.
* **`/upgrade`**: Initiates migration to Kimi Code. It prompts the user and executes the appropriate installation script using `_run_shell_command()` [tests/ui_and_conv/test_shell_upgrade_slash.py:40-44](). On Unix platforms, it runs `install_sh` [src/kimi_cli/ui/shell/update.py:118](); on Windows (`win32`), it wraps `install_ps1` in a PowerShell invocation [tests/ui_and_conv/test_shell_upgrade_slash.py:48-63]().

```mermaid
graph TD
    A["User Input: /upgrade"] --> B["upgrade() slash handler"]
    B --> C["Prompt user with ChoiceInput"]
    C -->|Confirmed| D["Determine Platform (sys.platform)"]
    D -->|win32| E["Wrap PowerShell install_ps1 via _run_shell_command()"]
    D -->|Unix| F["Execute install_sh via _run_shell_command()"]
    E --> G["Exit Session"]
    F --> G
```
**Diagram: Upgrade Command Execution Flow**
Sources: `[src/kimi_cli/ui/shell/update.py:118-119]`, `[tests/ui_and_conv/test_shell_upgrade_slash.py:33-66]()`

---

## 3. Changelog Parsing and Display

Kimi CLI parses and renders release notes dynamically from the repository.

### Key Functions

* `parse_changelog()` [src/kimi_cli/utils/changelog.py:12-65](): Reads `CHANGELOG.md`, extracts level-2 headings (`## [vX.Y.Z]`), and populates `ReleaseEntry` objects containing descriptive prose and bullet points.
* `format_release_notes()` [src/kimi_cli/utils/changelog.py:91-104](): Transforms parsed release dictionaries into `rich`-compatible terminal markup, supporting filters for library-specific commits.

Sources: `[src/kimi_cli/utils/changelog.py:12-108]()`

---

## 4. Migration Nudges and Deprecation Gate

As the Python-based `kimi-cli` package is deprecated in favor of the TypeScript-based Kimi Code CLI, built-in deprecation gates and migration nudges direct users to the successor [src/kimi_cli/deprecation.py:1-15]().

### Data Structures and Remote Tips

Remote tips are structured via the `KimiCodeTips` dataclass [src/kimi_cli/ui/shell/update.py:105-115]() and validated via `parse_tips()` [src/kimi_cli/ui/shell/update.py:134-197]() from `KIMI_CODE_TIPS_URL` [src/kimi_cli/ui/shell/update.py:33](). They encapsulate remote rollout flags, installation scripts (`install_sh`, `install_ps1`), and platform target checksums.

### Deprecation Short-Circuit Entry Points

The package entry point `kimi_cli.__main__.main()` installs global crash handlers and immediately passes execution through `_deprecation_gate()` [src/kimi_cli/__main__.py:12-28]():
* **No Arguments (`argv == []`)**: Automatically downloads and executes the Kimi Code install script via `run_kimi_code_installer()` [src/kimi_cli/deprecation.py:97-139]() without requiring manual confirmation.
* **Version Flag (`--version`)**: Prints package version info followed by `deprecation_message()` [src/kimi_cli/deprecation.py:76-80]().
* **Other Subcommands/Flags**: Outputs the deprecation message to standard error/output and returns [src/kimi_cli/__main__.py:28-45]().

```mermaid
graph TD
    A["kimi_cli.__main__.main()"] --> B["_deprecation_gate(args)"]
    B -->|Empty args| C["run_kimi_code_installer()"]
    C --> D["_fetch_install_scripts()"]
    D --> E["subprocess.run(bash / powershell)"]
    B -->|--version / -V| F["Print version + deprecation_message()"]
    B -->|Subcommands / Flags| G["Print deprecation_message() only"]
```
**Diagram: Deprecation Gate Short-Circuit Architecture**
Sources: `[src/kimi_cli/__main__.py:12-46]`, `[src/kimi_cli/deprecation.py:76-139]()`

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/kaos/.pre-commit-config.yaml](packages/kaos/.pre-commit-config.yaml)
- [packages/kosong/.pre-commit-config.yaml](packages/kosong/.pre-commit-config.yaml)

</details>



This page provides an overview of the development workflow for contributors to the `kimi-cli` codebase. The repository is a `uv` workspace containing multiple Python packages, a React-based web UI, and a visualization dashboard. Development is coordinated through a comprehensive [Makefile]() that exposes targets for setup, formatting, checking, testing, and building.

As a parent page, this guide outlines the high-level development environment, build pipeline, and developer tools. For deep technical details on specific subsystems, refer to the child pages listed below.

**Subpages:**
- [Project Structure](#11.1) — Monorepo layout, `src/kimi_cli` structure, `packages/`, `web/`, `vis/`, `docs/`, `tests/`, and build artifacts
- [Testing](#11.2) — Test fixtures in `conftest.py`, `pytest` usage, test organization (`tests/`, `tests_e2e/`, `tests_ai/`), and mock/echo providers
- [Build and Distribution](#11.3) — Makefile targets, `uv` workflow, PyInstaller binary builds, web/vis asset embedding, install scripts, and multi-platform support
- [Release Process and CI](#11.4) — GitHub Actions workflows (`ci-*`, `release-kosong.yml`, `release-kimi-cli.yml`, docs-pages, translator), versioning, changelog generation, and PyPI publishing
- [PyKaos System Abstraction](#11.5) — `KaosPath` usage, platform detection, local/ssh backends, shell integration, and utilities from `packages/kaos`
- [Code Quality and Formatting](#11.6) — `make format`/`check`/`test` targets, `ruff`, `pyright`, `biome`, and pre-commit hooks with `prek`
- [KLIPs - Design Proposals](#11.7) — Kimi CLI Improvement Proposal (KLIP) process, architectural decisions captured in `klips/`, and how to write and submit a KLIP
- [Kimi SDK](#11.8) — `kimi-sdk` Python package as a thin wrapper around `kosong`, covering the `Kimi` class, generate/step functions, and programmatic agent workflows
- [Documentation Site](#11.9) — VitePress docs site: `docs/` layout, en/zh localization, `.vitepress` config and theme, and docs generation/translation workflows

Sources: [Makefile:1-166](), [CONTRIBUTING.md:1-7]()

---

## Prerequisites and Initial Setup

The repository uses `uv` as the primary package manager for workspace management and dependency resolution. Node.js and npm are required for web and visualization UI development. Pre-commit hooks are managed via `prek` [^1] and configured using [.pre-commit-config.yaml]() and package-level configurations like [packages/kosong/.pre-commit-config.yaml]() and [packages/kaos/.pre-commit-config.yaml]().

| Tool | Purpose |
|------|---------|
| `uv` | Workspace sync, dependency management, script execution |
| `ruff` | Python linting and auto-formatting |
| `pyright` | Static type checking |
| `pytest` | Unit and integration testing |
| `npm` | Web UI build (Vite), formatting (Biome) |
| `prek` | Git pre-commit hook management [.pre-commit-config.yaml:1-16]() |
| `PyInstaller` | Standalone binary packaging |

All developer workflows begin with `make prepare`, which sets up the development environment:

```sh
git clone https://github.com/MoonshotAI/kimi-cli.git
cd kimi-cli
make prepare
```

For details on monorepo layout and workspace packages, see [Project Structure](#11.1). For environment setup specifics, see [Build and Distribution](#11.3).

Sources: [.pre-commit-config.yaml:1-16](), [packages/kosong/.pre-commit-config.yaml:1-15](), [packages/kaos/.pre-commit-config.yaml:1-15]()

---

## Development Lifecycle Workflow

The development lifecycle spans local environment configuration, iterative editing, formatting, type checking, and pre-commit verification.

Diagram: Development Lifecycle Pipeline
```mermaid
graph TD
    subgraph "Setup"
    A["git clone"] --> B["make prepare"]
    B --> C["download deps"]
    B --> D["install prek"]
    B --> E["uv sync"]
    end
    
    subgraph "Iteration"
    E --> F{"Work area?"}
    F -->|Python| G["Edit src/ or packages/"]
    F -->|Web UI| H["Edit web/ or vis/"]
    
    G --> I["make format-kimi-cli"]
    I --> J["make check-kimi-cli"]
    J --> K["make test-kimi-cli"]
    
    H --> L["make web-back / web-front"]
    L --> M["make format-web"]
    M --> N["make check-web"]
    end
    
    subgraph "Verification"
    K --> O["git commit"]
    N --> O
    O --> P["prek run --all-files"]
    P --> Q["git push & CI"]
    end
```

For detailed information on code formatting, linters, and type checkers, see [Code Quality and Formatting](#11.6). For testing procedures and test suites, see [Testing](#11.2).

Sources: [.pre-commit-config.yaml:1-16]()

---

## Build Pipeline Architecture

The build process compiles Python packages, bundles static assets for the web and visualization UIs, injects build metadata, and generates standalone binaries or wheel distributions.

Diagram: Build Pipeline Architecture
```mermaid
graph TB
    subgraph "Inputs"
    PY["src/kimi_cli/*.py"]
    PKG["packages/*/src/"]
    WEB["web/src/**/*.tsx"]
    VIS["vis/src/**/*.tsx"]
    end
    
    subgraph "Build Scripts"
    S1["scripts/build_web.py"]
    S2["scripts/build_vis.py"]
    S3["scripts/inject_build_sha.py"]
    S4["kimi.spec"]
    end
    
    subgraph "Artifacts"
    W1["src/kimi_cli/web/static/"]
    W2["src/kimi_cli/vis/static/"]
    W3["src/kimi_cli/_build_info.py"]
    DIST["dist/*.whl & dist/kimi"]
    end
    
    WEB --> S1 --> W1
    VIS --> S2 --> W2
    PY --> S3 --> W3
    W1 --> DIST
    W2 --> DIST
    W3 --> DIST
    PKG --> DIST
    S4 --> DIST
```

For details on Makefile build targets, PyInstaller binary packaging, and release scripts, see [Build and Distribution](#11.3). For CI workflows and PyPI publishing, see [Release Process and CI](#11.4).

Sources: [.github/pull_request_template.md:1-25]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gen-changelog/SKILL.md](.agents/skills/gen-changelog/SKILL.md)
- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [docs/en/release-notes/breaking-changes.md](docs/en/release-notes/breaking-changes.md)
- [docs/zh/release-notes/breaking-changes.md](docs/zh/release-notes/breaking-changes.md)
- [packages/kimi-code/pyproject.toml](packages/kimi-code/pyproject.toml)
- [packages/kosong/CHANGELOG.md](packages/kosong/CHANGELOG.md)
- [packages/kosong/pyproject.toml](packages/kosong/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page explains the physical layout of the `kimi-cli` repository: its uv workspace monorepo layout, `src/kimi_cli/` internal module structure, workspace packages, web and visualization frontends, documentation, test suites, and build artifacts.

Sources: [pyproject.toml:1-82](), [AGENTS.md:82-99]()

---

## 1. Monorepo Layout and Workspace Packages

The repository is structured as a **uv workspace monorepo** rooted at the repository root [pyproject.toml:66-72](). The root `pyproject.toml` defines the main `kimi-cli` package and coordinates workspace sub-packages and SDKs [pyproject.toml:1-78]().

### Top-Level Directory Layout

| Path | Purpose |
|---|---|
| `src/kimi_cli/` | Source code for the main `kimi-cli` Python application [pyproject.toml:63](). |
| `packages/kosong/` | The `kosong` LLM abstraction layer package [pyproject.toml:68](). |
| `packages/kaos/` | The `pykaos` cross-platform async filesystem abstraction package [pyproject.toml:69](). |
| `packages/kimi-code/` | Legacy distribution wrapper stub package (`kimi-code`) [pyproject.toml:70](). |
| `sdks/kimi-sdk/` | The `kimi-sdk` programmatic agent SDK package [pyproject.toml:71](). |
| `web/` | React/TypeScript source code for the Web UI frontend. |
| `vis/` | Source code for the live tracing visualization dashboard (`kimi vis`). |
| `docs/` | VitePress documentation source site, release notes, and breaking changes [docs/en/release-notes/breaking-changes.md:1-5](). |
| `tests/` | Unit and integration test suite for `kimi-cli`. |
| `tests_e2e/` | End-to-end test suite. |
| `klips/` | Kimi Code CLI Improvement Proposals (KLIPs) [AGENTS.md:98](). |

Sources: [pyproject.toml:66-72](), [AGENTS.md:82-99](), [docs/en/release-notes/breaking-changes.md:1-5]()

### Workspace Package Summary

| Package Name | Location | PyPI Name | Role |
|---|---|---|---|
| `kimi-cli` | `.` (root) | `kimi-cli` | Main interactive CLI, agent runtime, and servers [pyproject.toml:2-40]() |
| `kimi-code` | `packages/kimi-code/` | `kimi-code` | Distribution wrapper stub [packages/kimi-code/pyproject.toml:2-4]() |
| `kosong` | `packages/kosong/` | `kosong` | Provider-agnostic LLM client framework [packages/kosong/pyproject.toml:2-5]() |
| `pykaos` | `packages/kaos/` | `pykaos` | OS and filesystem operations abstraction [pyproject.toml:29]() |
| `kimi-sdk` | `sdks/kimi-sdk/` | `kimi-sdk` | Lightweight SDK wrapper around kosong [AGENTS.md:71]() |

Sources: [pyproject.toml:2-72](), [packages/kimi-code/pyproject.toml:1-7](), [packages/kosong/pyproject.toml:1-17]()

### Monorepo Workspace Entity Map

```mermaid
graph TD
  RootConfig["pyproject.toml"] -->|"workspace.members"| KimiCliWorkspace["kimi-cli (src/kimi_cli)"]
  RootConfig -->|"workspace.members"| KosongPkg["kosong (packages/kosong)"]
  RootConfig -->|"workspace.members"| KaosPkg["pykaos (packages/kaos)"]
  RootConfig -->|"workspace.members"| KimiCodePkg["kimi-code (packages/kimi-code)"]
  RootConfig -->|"workspace.members"| KimiSdkPkg["kimi-sdk (sdks/kimi-sdk)"]
  KimiCodePkg -->|"depends on"| KimiCliWorkspace
  KimiSdkPkg -->|"depends on"| KosongPkg
```

Sources: [pyproject.toml:66-78](), [packages/kimi-code/pyproject.toml:1-17](), [packages/kosong/pyproject.toml:1-17]()

---

## 2. `src/kimi_cli` Internal Structure

The core application code is organized inside `src/kimi_cli/` [pyproject.toml:63](). It isolates entry points, agent soul logic, toolsets, user interface modes, and IPC wiring.

### Key Internal Modules

| Module Path | Primary Role / Entities |
|---|---|
| `kimi_cli.__main__` | Main execution entry point mapping `kimi` and `kimi-cli` commands to `main()` [pyproject.toml:79-81]() |
| `kimi_cli.cli` | Typer-based CLI argument parsing, flags, and subcommand routing [AGENTS.md:32-33]() |
| `kimi_cli.app` | `KimiCLI` class handling lifecycle creation, configuration loading, and runner dispatch [AGENTS.md:33-36]() |
| `kimi_cli.soul` | Core agent runtime, state machines, step loops (`KimiSoul`), context management, compaction, and labor market [AGENTS.md:52-54]() |
| `kimi_cli.tools` | Built-in tool definitions (`Shell`, `ReadFile`, `WriteFile`, `Agent`, `Plan`, `Think`, etc.) [AGENTS.md:43-45]() |
| `kimi_cli.ui` | UI mode frontends: Shell REPL (`ui/shell/`), Print (`ui/print/`), ACP (`ui/acp/`), Wire (`ui/wire/`) [AGENTS.md:58-62]() |
| `kimi_cli.web` | FastAPI backend for the browser-based Web UI (`kimi_cli.web.app:create_app`) |
| `kimi_cli.vis` | FastAPI backend and API endpoints for the `kimi vis` tracing visualizer (`kimi_cli.vis.app:create_app`) |
| `kimi_cli.wire` | Event streaming wire protocol definitions, message types, and serialization [AGENTS.md:58-60]() |

Sources: [pyproject.toml:79-81](), [AGENTS.md:30-80]()

### Module Architecture and Entity Flow

```mermaid
graph TD
    CLI["kimi_cli.__main__:main"] --> App["kimi_cli.app:KimiCLI"]
    App --> Runtime["kimi_cli.soul.agent:Runtime"]
    Runtime --> Soul["kimi_cli.soul.kimisoul:KimiSoul"]
    Soul --> Toolset["kimi_cli.soul.toolset:KimiToolset"]
    Soul --> Wire["kimi_cli.wire"]
    Wire --> ShellUI["kimi_cli.ui.shell"]
    Wire --> WebApp["kimi_cli.web.app:create_app"]
    Wire --> VisApp["kimi_cli.vis.app:create_app"]
```

Sources: [AGENTS.md:30-80]()

---

## 3. Web and Visualization Frontends (`web/` and `vis/`)

The browser-based UIs are developed in separate frontend directories (`web/` and `vis/`) at the repository root and built into static assets.

- **Web UI (`web/`)**: React/TypeScript single-page application communicating with the FastAPI backend (`kimi_cli.web.app`) via WebSockets [pyproject.toml:34-37](). Built assets are embedded or synced into `src/kimi_cli/web/static/`.
- **Vis UI (`vis/`)**: Agent tracing visualizer frontend whose static assets populate `src/kimi_cli/vis/static/`.

Sources: [pyproject.toml:34-37]()

---

## 4. Test Suites and Organization

Testing is split across multiple test directories using `pytest` and `pytest-asyncio` [pyproject.toml:53-54](), [AGENTS.md:28]():

| Directory | Scope / Purpose |
|---|---|
| `tests/` | Unit and integration tests for `kimi-cli` core functionality, CLI flags, tools, and sessions. |
| `tests_e2e/` | End-to-end integration tests simulating complete workflows. |
| `packages/kosong/tests/` | Provider unit tests, schema validation, and retry mechanics for `kosong`. |
| `packages/kaos/tests/` | Cross-platform async filesystem and process tests for `pykaos`. |
| `sdks/kimi-sdk/tests/` | Programmatic wrapper tests for `kimi-sdk`. |

Sources: [AGENTS.md:28]()

---

## 5. Configuration, Build, and Distribution Artifacts

The build and release lifecycle is managed via standard Python packaging tools (`uv`, `uv_build`, `PyInstaller`) [pyproject.toml:58-60](), [AGENTS.md:27]().

| Artifact / File | Role |
|---|---|
| `pyproject.toml` | Root project metadata, dependency declarations, ruff, and pyright settings [pyproject.toml:1-124]() |
| `uv.lock` | Deterministic dependency lockfile ensuring reproducible builds across all workspace members [uv.lock:1-16]() |
| `Makefile` | Developer workflow entry points (`make prepare`, `make format`, `make check`, `make test`, `make build`, `make build-bin`) [AGENTS.md:3-10]() |
| `kimi.spec` | PyInstaller specification file for packing the standalone binary executable |

Sources: [pyproject.toml:1-124](), [uv.lock:1-16](), [AGENTS.md:3-10]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/test_basic_e2e.py](tests/e2e/test_basic_e2e.py)
- [tests/e2e/test_media_e2e.py](tests/e2e/test_media_e2e.py)
- [tests/ui_and_conv/test_modal_lifecycle.py](tests/ui_and_conv/test_modal_lifecycle.py)
- [tests_ai/accuracy_smoke/README.md](tests_ai/accuracy_smoke/README.md)
- [tests_ai/accuracy_smoke/local_kimi_cli_agent.py](tests_ai/accuracy_smoke/local_kimi_cli_agent.py)
- [tests_ai/accuracy_smoke/scripts/prepare_env.sh](tests_ai/accuracy_smoke/scripts/prepare_env.sh)
- [tests_ai/accuracy_smoke/scripts/run_smoke.sh](tests_ai/accuracy_smoke/scripts/run_smoke.sh)
- [tests_ai/accuracy_smoke/terminal_bench_2_tasks_default.txt](tests_ai/accuracy_smoke/terminal_bench_2_tasks_default.txt)
- [tests_e2e/test_wire_approvals_tools.py](tests_e2e/test_wire_approvals_tools.py)
- [tests_e2e/test_wire_config.py](tests_e2e/test_wire_config.py)
- [tests_e2e/test_wire_prompt.py](tests_e2e/test_wire_prompt.py)
- [tests_e2e/test_wire_protocol.py](tests_e2e/test_wire_protocol.py)
- [tests_e2e/test_wire_sessions.py](tests_e2e/test_wire_sessions.py)
- [tests_e2e/test_wire_skills_mcp.py](tests_e2e/test_wire_skills_mcp.py)
- [tests_e2e/wire_helpers.py](tests_e2e/wire_helpers.py)

</details>



Purpose and scope: Document test fixtures in `tests/conftest.py`, pytest usage, test organization (`tests/`, `tests_e2e/`, `tests_ai/`), and mock/echo providers for the Kimi Code CLI codebase.

The Kimi Code CLI codebase utilizes `pytest` for its testing suite, featuring a sophisticated fixture system in `tests/conftest.py` and a dedicated set of End-to-End (E2E) tests for the Wire communication protocol and interactive Shell. The testing infrastructure is designed to mirror the system's dependency injection architecture, facilitating isolated unit testing and complex integration scenarios.

## Testing Infrastructure Overview

The test suite is divided into unit tests (in `tests/`), integration/E2E tests (in `tests_e2e/`), and specialized AI-driven tests (in `tests_ai/`). The core of the testing logic relies on fixtures that provide pre-configured instances of the `Runtime`, `Session`, and various `Tool` implementations.

### Core Fixture Architecture

The following diagram illustrates how core system components are associated with their respective test fixtures and code entities.

Title: Testing Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentRuntime["Agent Runtime Context"]
        LLMProvider["LLM Mock Provider"]
        FileSys["Virtual File System"]
        AgentSession["User Session State"]
        SkillRegistry["Skill Discovery System"]
    end

    subgraph "Code Entity Space"
        RuntimeObj["Runtime class<br/>src/kimi_cli/soul/agent.py"]
        MockLLM["MockChatProvider class<br/>kosong.chat_provider.mock"]
        KaosPathObj["KaosPath class<br/>kaos.path"]
        SessionObj["Session class<br/>src/kimi_cli/session.py"]
        SkillObj["Skill class<br/>src/kimi_cli/skill/__init__.py"]
    end

    subgraph "Test Fixtures (conftest.py)"
        fixture_runtime["runtime() fixture<br/>tests/conftest.py:167-210"]
        fixture_llm["llm() fixture<br/>tests/conftest.py:65-72"]
        fixture_temp_work["temp_work_dir() fixture<br/>tests/conftest.py:75-88"]
        fixture_session["session() fixture<br/>tests/conftest.py:119-130"]
    end

    AgentRuntime --> fixture_runtime --> RuntimeObj
    LLMProvider --> fixture_llm --> MockLLM
    FileSys --> fixture_temp_work --> KaosPathObj
    AgentSession --> fixture_session --> SessionObj
    SkillRegistry --> SkillObj
```

Sources: `[tests/conftest.py:65-210]()`

## Core Test Fixtures

### Runtime and Environment
The `runtime()` fixture is the primary entry point for integration tests. It assembles a complete `Runtime` object, injecting mocked or test-configured versions of all dependencies including `Config`, `LLM`, `Session`, and `LaborMarket` `[tests/conftest.py:167-210]()`.

| Fixture | Return Type | Purpose |
| :--- | :--- | :--- |
| `config()` | `Config` | Provides default configuration with test API keys and search service settings `[tests/conftest.py:55-62]()`. |
| `llm()` | `LLM` | Uses `MockChatProvider` to prevent real API calls while supporting all model capabilities `[tests/conftest.py:65-72]()`. |
| `temp_work_dir()` | `KaosPath` | Creates a temporary directory and sets it as the current `kaos` context for isolated file operations `[tests/conftest.py:75-88]()`. |
| `runtime()` | `Runtime` | The composite fixture that ties all components together, including `BackgroundTaskManager` and `NotificationManager` `[tests/conftest.py:167-210]()`. |
| `environment()` | `Environment` | Detects platform and provides mocked shell paths and OS metadata `[tests/conftest.py:147-164]()`. |

### Tool and Context Fixtures
Individual tools are tested using specific fixtures that inject the required `Runtime` or `Approval` state.

*   **Context Management**: The `tool_call_context()` context manager is used to simulate the `ContextVar` environment that exists during a real tool execution turn, ensuring `current_tool_call` is available `[tests/conftest.py:218-230]()`.
*   **Approval State**: The `approval()` fixture defaults to `yolo=True` for automated tests to bypass manual intervention `[tests/conftest.py:133-136]()`.

Sources: `[tests/conftest.py:1-230]()`

## End-to-End (E2E) Testing

End-to-end tests validate the full system behavior, specifically focusing on the **Wire Protocol**, session persistence, and configuration loading.

### Wire Protocol Validation
E2E tests use `WireProcess` (via `start_wire` helper) to spawn a subprocess of the CLI in `--wire` mode and communicate via JSON-RPC over stdin/stdout `[tests_e2e/wire_helpers.py:29-34]()`.

Title: Wire E2E Interaction Flow
```mermaid
sequenceDiagram
    participant Test as tests_e2e/test_wire_protocol.py
    participant Wire as WireProcess (kimi --wire)
    participant Soul as Runtime / KimiSoul

    Test->>Wire: send_initialize() [tests_e2e/test_wire_protocol.py:37]()
    Wire->>Soul: Initialize Runtime
    Soul-->>Wire: Capabilities & Slash Commands
    Wire-->>Test: JSON-RPC Result [tests_e2e/test_wire_protocol.py:41-120]()

    Test->>Wire: prompt(user_input="hi")
    Wire->>Soul: _agent_loop()
    Soul->>Wire: TurnBegin event [tests_e2e/test_wire_sessions.py:208]()
    Soul->>Wire: StepBegin event [tests_e2e/test_wire_sessions.py:104]()
    Wire-->>Test: JSON-RPC Result (status: finished) [tests_e2e/test_wire_sessions.py:109]()
```

Sources: `[tests_e2e/test_wire_protocol.py:29-123]()`, `[tests_e2e/test_wire_sessions.py:104-208]()`

### Session and Persistence Testing
E2E tests verify that session files are correctly created and updated. For instance, `test_session_files_created` ensures `context.jsonl`, `state.json`, and `wire.jsonl` are generated in the session directory `[tests_e2e/test_wire_sessions.py:45-83]()`. The `test_continue_session_appends` test validates that resuming a session correctly appends new messages to the existing `context.jsonl` `[tests_e2e/test_wire_sessions.py:86-168]()`.

Sources: `[tests_e2e/test_wire_sessions.py:45-168]()`

## Mock and Echo Providers

The testing suite leverages mock and echo providers to simulate LLM behavior without incurring actual API calls or requiring external services.

### `MockChatProvider`
The `kosong.chat_provider.mock.MockChatProvider` is used in the `llm()` fixture `[tests/conftest.py:69]()` to provide predictable responses for LLM interactions. It can be initialized with a list of predefined responses, allowing tests to control the agent's behavior precisely. This is crucial for unit testing `KimiSoul` and tool execution logic.

Title: MockChatProvider Interaction
```mermaid
graph TD
    A[Test Case] --> B{LLM() fixture};
    B --> C[MockChatProvider(["response 1", "response 2"])];
    C --> D[LLM.chat() method];
    D --> E[Returns "response 1"];
    D --> F[Returns "response 2"];
```

Sources: `[tests/conftest.py:69]()`

### Echo Soul
While not explicitly shown in the provided `conftest.py`, the concept of an "Echo Soul" is often used in programmatic examples and advanced testing scenarios (e.g., `kimi-psql` example). An Echo Soul typically reflects the user's input back, or executes a predefined script, without involving a real LLM. This is useful for testing the UI, Wire protocol, and tool execution flow in a deterministic manner.

The `Print` UI mode, for example, can be configured to run a `Soul` and visualize its output `[src/kimi_cli/ui/print/__init__.py:93-100]()`. This allows for testing the output formatting and event stream without a complex agent loop.

Sources: `[src/kimi_cli/ui/print/__init__.py:93-100]()`

## Skill and Flow Testing

The system tests the discovery and execution of "Standard" and "Flow" skills through simulated user inputs.

*   **Skill Prompt Injection**: `test_skill_prompt_injects_skill_text` ensures that using the `/skill:<name>` command correctly injects the content of the skill's `SKILL.md` into the user context `[tests_e2e/test_wire_skills_mcp.py:55-134]()`.
*   **Flow Execution**: `test_flow_skill` verifies that Mermaid-based flows (type: flow) trigger the expected sequence of turns, such as automatically proceeding from "BEGIN" to subsequent steps defined in the flowchart `[tests_e2e/test_wire_skills_mcp.py:136-217]()`.

Sources: `[tests_e2e/test_wire_skills_mcp.py:55-217]()`

## Modal Lifecycle and UI Testing

The shell's visual components and modal logic are tested to ensure correct state transitions during interactive turns.

*   **Idempotency**: Tests verify that resolving `ApprovalRequest` or `QuestionRequest` multiple times is idempotent, preventing race conditions in the UI `[tests/ui_and_conv/test_modal_lifecycle.py:77-99]()`.
*   **Queue Management**: `_LiveView` tests ensure that multiple approval requests or questions are handled in a FIFO (First-In-First-Out) order and that resolving one correctly advances to the next `[tests/ui_and_conv/test_modal_lifecycle.py:106-134]()`.
*   **Session-Wide Approvals**: `test_live_view_approve_for_session_clears_same_action` validates that choosing "approve for session" auto-resolves other pending requests for the same action `[tests/ui_and_conv/test_modal_lifecycle.py:160-184]()`.

Sources: `[tests/ui_and_conv/test_modal_lifecycle.py:77-215]()`

## Replay and History Logic

The `replay_recent_history` functionality is tested to ensure that the interactive shell can reconstruct the visual state of recent turns from either message history or the `wire.jsonl` file `[src/kimi_cli/ui/shell/replay.py:45-84]()`.

*   **Wire Replay**: `_build_replay_turns_from_wire` iterates through `wire.jsonl` records to reconstruct `_ReplayTurn` objects `[src/kimi_cli/ui/shell/replay.py:87-136]()`.
*   **Context Clear**: Replay logic is sensitive to context clearing; if a `/clear` command is detected in the wire logs, previous turns are omitted from the replay `[src/kimi_cli/ui/shell/replay.py:106-108]()`.

Sources: `[src/kimi_cli/ui/shell/replay.py:38-207]()`

## AI and Smoke Testing

Specialized tests in `tests_ai/` evaluate the agent's performance on real-world tasks using specific LLM models.

*   **Accuracy Smoke**: The `run_smoke.sh` script executes the agent against a set of benchmark tasks (e.g., `terminal_bench_2_tasks_default.txt`) to measure success rates and regressions in agent reasoning `[tests_ai/accuracy_smoke/scripts/run_smoke.sh:1-10]()`.
*   **Environment Preparation**: `prepare_env.sh` sets up isolated environments for these AI tests to ensure reproducibility `[tests_ai/accuracy_smoke/scripts/prepare_env.sh:1-10]()`.

Sources: `[tests_ai/accuracy_smoke/README.md:1-20]()`, `[tests_ai/accuracy_smoke/scripts/run_smoke.sh:1-10]()`

## Testing Checklist for Contributors

1.  **Unit Tests**: Add a test in `tests/` using the `runtime` fixture to verify logic in `src/kimi_cli/soul/` `[tests/conftest.py:167-210]()`.
2.  **Wire Protocol**: If adding events or changing the JSON-RPC interface, update E2E tests in `tests_e2e/test_wire_protocol.py` `[tests_e2e/test_wire_protocol.py:24-123]()`.
3.  **Session Integrity**: Verify that session files are correctly created and updated in `tests_e2e/test_wire_sessions.py` `[tests_e2e/test_wire_sessions.py:45-83]()`.
4.  **UI Modals**: If modifying approval or question panels, update `tests/ui_and_conv/test_modal_lifecycle.py` to ensure the modal stack behaves correctly `[tests/ui_and_conv/test_modal_lifecycle.py:1-215]()`.

Sources: `[tests/conftest.py:167-210]()`, `[tests_e2e/test_wire_protocol.py:24-123]()`, `[tests_e2e/test_wire_sessions.py:45-83]()`, `[tests/ui_and_conv/test_modal_lifecycle.py:1-215]()`

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.python-version](.python-version)
- [Makefile](Makefile)
- [kimi.spec](kimi.spec)
- [scripts/inject_build_sha.py](scripts/inject_build_sha.py)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [src/kimi_cli/cli/toad.py](src/kimi_cli/cli/toad.py)
- [src/kimi_cli/constant.py](src/kimi_cli/constant.py)
- [src/kimi_cli/deps/Makefile](src/kimi_cli/deps/Makefile)
- [src/kimi_cli/utils/pyinstaller.py](src/kimi_cli/utils/pyinstaller.py)
- [tests/test_constant.py](tests/test_constant.py)
- [tests/utils/test_pyinstaller_utils.py](tests/utils/test_pyinstaller_utils.py)

</details>



This page covers the build, packaging, dependency management, and distribution system for `kimi-cli`, detailing `uv` workspace workflows, `Makefile` automation targets, PyInstaller standalone binary generation, web and visualization asset embedding, and multi-platform installation scripts.

Sources: [Makefile:1-148](), [kimi.spec:1-79](), [src/kimi_cli/utils/pyinstaller.py:1-43]()

## Overview and Package Structure

The `kimi-cli` repository is structured as a monorepo workspace managed by `uv`. The build system supports both standard Python package distribution (Wheels and SDists via `uv build`) and standalone binary distribution (PyInstaller bundles) targeting Linux, macOS, and Windows.

| Package Name | Workspace Path | Distribution Channel | Purpose |
|--------------|----------------|----------------------|---------|
| `kimi-cli` | Root (`.`) | PyPI + Binary | Main AI coding agent CLI and application suite [Makefile:120]() |
| `kimi-code` | Root (`.`) | PyPI | Canonical alias package for `kimi-cli` [Makefile:122]() |
| `kosong` | `packages/kosong/` | PyPI | Provider-agnostic LLM client abstraction layer [Makefile:125]() |
| `pykaos` | `packages/kaos/` | PyPI | Cross-platform system path and shell utilities [Makefile:128]() |
| `kimi-sdk` | `sdks/kimi-sdk/` | PyPI | Programmatic Python SDK for building agent workflows [Makefile:131]() |

Sources: [Makefile:115-131]()

## Dependency Management and uv Workflow

Dependency resolution and virtual environment lifecycle management are handled by `uv` using a unified workspace lockfile (`uv.lock`).

### Workspace Syncing and Release Builds
*   `make prepare`: Executes `uv sync --frozen --all-extras --all-packages` to synchronize all workspace packages, including editable links for local development, and installs `prek` git hooks [Makefile:15-19]().
*   `make prepare-build`: Synchronizes dependencies using the `--no-sources` flag [Makefile:20-24](). This is required for clean release builds where dependencies must be resolved from registries or local build caches rather than editable workspace references, which PyInstaller requires for correct dependency analysis.

### Build SHA Injection
To embed provenance metadata into compiled binaries and runtime telemetry, the build system injects a git SHA identifier before packaging.
*   **Injection Script**: `scripts/inject_build_sha.py` generates `src/kimi_cli/_build_info.py` [Makefile:118](), defining the `BUILD_SHA` string.
*   **Resolution Order**: The `get_build_sha()` function in `src/kimi_cli/constant.py` resolves the identifier using the following priority:
    1.  The `KIMI_BUILD_SHA` environment variable (for CI/dev overrides) [src/kimi_cli/constant.py:58-59]().
    2.  The hardcoded `BUILD_SHA` constant from `src/kimi_cli/_build_info.py` [src/kimi_cli/constant.py:61-66]().
    3.  A runtime execution of `git remote` and `git rev-parse HEAD` in the package directory [src/kimi_cli/constant.py:68-98]().
    4.  An empty string fallback [src/kimi_cli/constant.py:98]().

Sources: [Makefile:15-24](), [Makefile:118](), [src/kimi_cli/constant.py:47-116]()

## Web and Visualization Asset Embedding

Kimi CLI integrates a browser-based Web UI and a trace visualization dashboard (`vis`). These frontends are compiled from TypeScript/React sources and embedded directly into the Python package structure.

### Asset Compilation Flow
The `make build-web` and `make build-vis` targets invoke Python automation scripts (`scripts/build_web.py` and `scripts/build_vis.py`) [Makefile:132-137]():
1.  Execute frontend dependency installation and build scripts (`npm run build`).
2.  Synchronize the compiled output into `src/kimi_cli/web/static/` and `src/kimi_cli/vis/static/` [Makefile:132-137](), [.gitignore:25-30]().
3.  Include these files in PyInstaller bundles via data collection hooks [src/kimi_cli/utils/pyinstaller.py:27-28]().

Sources: [Makefile:132-137](), [.gitignore:25-30](), [src/kimi_cli/utils/pyinstaller.py:17-43]()

## Standalone Binary Builds (PyInstaller)

Standalone executables allow users to run Kimi without a pre-configured Python environment. The packaging process is defined in `kimi.spec` [kimi.spec:1-79]().

### Build Modes
1.  **One-File Mode (`make build-bin`)**: Bundles all Python modules, shared libraries, and static assets into a single compressed executable [Makefile:138](), [kimi.spec:58-79]().
2.  **One-Dir Mode (`make build-bin-onedir`)**: Creates a directory containing an executable stub (`kimi-exe`) and a `COLLECT` folder with external binaries and data files (`PYINSTALLER_ONEDIR=1`) [kimi.spec:11](), [kimi.spec:28-57]().

### PyInstaller Configuration Architecture

Title: "PyInstaller Build Architecture and Data Flow"
```mermaid
graph TD
    subgraph "Source_Space"
        "Agents"[""src/kimi_cli/agents/**/*.yaml""]
        "Prompts"[""src/kimi_cli/prompts/**/*.md""]
        "WebStatic"[""src/kimi_cli/web/static/**""]
        "VisStatic"[""src/kimi_cli/vis/static/**""]
        "BuildInfo"[""src/kimi_cli/_build_info.py""]
        "RipgrepBin"[""src/kimi_cli/deps/bin/rg""]
    end

    subgraph "PyInstaller_Hook_[src/kimi_cli/utils/pyinstaller.py]"
        "CollectDatas"["collect_data_files()"]
        "CollectModules"["collect_submodules()"]
        "LazyGroup"["LazySubcommandGroup.lazy_subcommands"]
    end

    subgraph "Spec_File_[kimi.spec]"
        "Analysis"["Analysis(["src/kimi_cli/cli/__main__.py"])"]
        "PYZ"["PYZ(a.pure)"]
        "EXE"["EXE(...)"]
        "COLLECT"["COLLECT(...)"]
    end

    subgraph "Output_Artifacts"
        "BinFile"[""dist/kimi""]
    end

    "Agents" --> "CollectDatas"
    "Prompts" --> "CollectDatas"
    "WebStatic" --> "CollectDatas"
    "VisStatic" --> "CollectDatas"
    "RipgrepBin" --> "CollectDatas"
    "BuildInfo" --> "CollectModules"
    "LazyGroup" --> "CollectModules"
    
    "CollectDatas" --> "Analysis"
    "CollectModules" --> "Analysis"
    
    "Analysis" --> "PYZ"
    "PYZ" --> "EXE"
    "EXE" --> "BinFile"
    "COLLECT" --> "BinFile"
```

Sources: [kimi.spec:1-79](), [src/kimi_cli/utils/pyinstaller.py:1-43](), [tests/utils/test_pyinstaller_utils.py:10-195]()

### Key PyInstaller Components
*   **Hidden Imports**: `src/kimi_cli/utils/pyinstaller.py` uses `collect_submodules("kimi_cli.tools")` alongside lazy-loaded CLI subcommands (`web`, `vis`, `mcp`, `plugin`, `export`, `info`) registered in `LazySubcommandGroup.lazy_subcommands` [src/kimi_cli/utils/pyinstaller.py:7-14]().
*   **Data Files**: Bundles system prompts (`prompts/**/*.md`), agent configurations (`agents/**/*.yaml`), built-in skills (`skills/**`), tool markdown guides (`tools/**/*.md`), and web/visualization static assets [src/kimi_cli/utils/pyinstaller.py:17-34]().
*   **Ripgrep Binary Dependency**: The `ripgrep` executable (`rg` or `rg.exe`) is fetched and placed into `src/kimi_cli/deps/bin/` by `src/kimi_cli/deps/Makefile` and bundled into the PyInstaller binary distribution [src/kimi_cli/deps/Makefile:1-84](), [src/kimi_cli/utils/pyinstaller.py:23](), [tests/utils/test_pyinstaller_utils.py:137-138]().

Sources: [kimi.spec:1-79](), [src/kimi_cli/utils/pyinstaller.py:1-43](), [src/kimi_cli/deps/Makefile:1-84](), [tests/utils/test_pyinstaller_utils.py:10-195]()

## Installation Scripts and Multi-Platform Support

Platform-specific installation scripts automate environment setup, `uv` bootstrapping, and package installation.

### Shell Script (`scripts/install.sh`)
*   Designed for Linux and macOS environments [scripts/install.sh:1-31]().
*   Inspects system availability of `curl` or `wget` to download and execute Astral's `uv` installer [scripts/install.sh:4-17]().
*   Executes `uv tool install --python 3.13 kimi-cli` to install the package in an isolated tool environment [scripts/install.sh:31]().

### PowerShell Script (`scripts/install.ps1`)
*   Designed for Windows PowerShell environments [scripts/install.ps1:1-26]().
*   Uses `Invoke-RestMethod` to bootstrap `uv` [scripts/install.ps1:4]().
*   Updates the session `PATH` variable from machine and user registry settings [scripts/install.ps1:7-11]().
*   Installs the package via `uv tool install --python 3.13 kimi-cli` [scripts/install.ps1:26]().

Sources: [scripts/install.sh:1-31](), [scripts/install.ps1:1-26]()

## Makefile Automation Summary

The root `Makefile` standardizes developer workflows, testing, and distribution tasks.

| Target | Description | Citation |
|--------|-------------|----------|
| `make prepare` | Syncs workspace dependencies and installs `prek` git hooks. | [Makefile:15-19]() |
| `make prepare-build` | Syncs dependencies using `--no-sources` for release builds. | [Makefile:20-24]() |
| `make format` | Auto-formats Python (`ruff`) and Web sources. | [Makefile:39-44]() |
| `make check` | Runs linting and type checking (`ruff`, `pyright`, `ty`, `biome`). | [Makefile:65-98]() |
| `make test` | Executes the complete test suite across `tests/` and `tests_e2e/`. | [Makefile:99-104]() |
| `make build` | Builds all Python workspace distributions (SDists/Wheels). | [Makefile:115-131]() |
| `make build-bin` | Generates the standalone PyInstaller executable (one-file mode). | [Makefile:138]() |
| `make build-bin-onedir` | Generates the standalone PyInstaller bundle (one-dir mode). | [Makefile:144-148]() |
| `make build-web` | Compiles the Web UI static assets via `scripts/build_web.py`. | [Makefile:132-134]() |

Sources: [Makefile:1-148]()

---

# Page: Release Process and CI

# Release Process and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pr-title-checker-config.json](.github/pr-title-checker-config.json)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci-kimi-sdk.yml](.github/workflows/ci-kimi-sdk.yml)
- [.github/workflows/ci-kosong.yml](.github/workflows/ci-kosong.yml)
- [.github/workflows/ci-pykaos.yml](.github/workflows/ci-pykaos.yml)
- [.github/workflows/docs-pages.yml](.github/workflows/docs-pages.yml)
- [.github/workflows/pr-title-checker.yml](.github/workflows/pr-title-checker.yml)
- [.github/workflows/release-kimi-cli.yml](.github/workflows/release-kimi-cli.yml)
- [.github/workflows/release-kosong.yml](.github/workflows/release-kosong.yml)
- [.github/workflows/release-pykaos.yml](.github/workflows/release-pykaos.yml)
- [.github/workflows/translator.yml](.github/workflows/translator.yml)
- [.github/workflows/typos.yml](.github/workflows/typos.yml)

</details>



This page documents the release workflow, version management, changelog generation, build artifact creation, GitHub Actions CI/CD pipelines, and PyPI publishing mechanisms for Kimi CLI and its sub-packages.

---

## Versioning Policy

The project follows a **minor-bump-only** versioning scheme (`MAJOR.MINOR.PATCH`) across all packages:

*   **Patch** version is always `0`. It is never bumped.
*   **Minor** version is bumped for any change: new features, improvements, or bug fixes.
*   **Major** version is only changed by explicit manual decision.

Example progression: `1.48.0` → `1.49.0` → `1.50.0`. This rule applies to the root package, `packages/*`, and `sdks/*`.

### Package Version Locations

| Package | Version File | Target Tag Pattern |
|---------|-------------|-----------------|
| `kimi-cli` | [pyproject.toml:3-3]() | `[0-9]*` |
| `kimi-code` | [packages/kimi-code/pyproject.toml:3-3]() | (Synced with CLI) |
| `kosong` | [packages/kosong/pyproject.toml:3-3]() | `kosong-*` |
| `pykaos` | [packages/kaos/pyproject.toml:3-3]() | `pykaos-*` |
| `kimi-sdk` | [sdks/kimi-sdk/pyproject.toml:3-3]() | `kimi-sdk-*` |

Sources: [pyproject.toml:3-3](), [packages/kimi-code/pyproject.toml:3-3](), [packages/kosong/pyproject.toml:3-3](), [packages/kaos/pyproject.toml:3-3](), [sdks/kimi-sdk/pyproject.toml:3-3]()

---

## Changelog Management

The project maintains a comprehensive `CHANGELOG.md` at the root and localized versions in `docs/`.

*   **Parser Rules**: Release notes are parsed for the `/release-notes` command. The parser extracts the first paragraph after the version header as a highlight and bullet points beginning with `- ` [CHANGELOG.md:3-10]().
*   **Structure**: New entries are added to the `## Unreleased` section before being moved to a versioned header upon release [CHANGELOG.md:12-16]().
*   **Content**: Entries cover core logic changes (e.g., LLM budget clamping [CHANGELOG.md:20-20]()), UI improvements, and security fixes like bumping `pillow` for CVE-2026-25990 [CHANGELOG.md:48-48]().

Sources: [CHANGELOG.md:3-55](), [docs/en/release-notes/changelog.md:1-68]()

---

## Release Workflow Steps

The release process involves coordination between local validation scripts and GitHub Actions.

1.  **Detection**: Changes are tracked per package scope.
2.  **Branching**: Version bumps are handled via Pull Requests.
3.  **Metadata Update**:
    *   Update `pyproject.toml` version.
    *   Update `CHANGELOG.md`.
    *   If bumping `kosong` or `pykaos`, update the root `pyproject.toml` pinned dependency.
    *   If bumping root, sync `packages/kimi-code/pyproject.toml` version.
4.  **Sync**: Run `uv sync` to refresh `uv.lock`.
5.  **Validation**: GitHub Actions run `scripts/check_version_tag.py` and `scripts/check_kimi_dependency_versions.py` to ensure consistency [.github/workflows/release-kimi-cli.yml:25-43]().
6.  **Tagging**: After PR merge, push the tag (e.g., `1.49.0` or `kosong-0.53.0`) [.github/workflows/release-kimi-cli.yml:4-6]().

Sources: [.github/workflows/release-kimi-cli.yml:25-43](), [.github/workflows/ci-kimi-cli.yml:177-236]()

---

## GitHub Actions Release Pipelines

Release automation is partitioned by package, triggered by specific git tag patterns. All release workflows utilize Python 3.14 (allowing pre-releases) as the primary runtime [.github/workflows/release-kosong.yml:19-23](), [.github/workflows/release-kimi-cli.yml:78-82]().

### 1. Kosong Release Pipeline
Triggered by `kosong-*` tags [.github/workflows/release-kosong.yml:6-6]().
- **Validate**: Runs `check_version_tag.py` against `packages/kosong/pyproject.toml` to ensure the tag matches the internal version [.github/workflows/release-kosong.yml:25-29]().
- **Publish**: Executes `make build-kosong` and uploads the resulting distributions in `dist/kosong` to PyPI using `gh-action-pypi-publish` [.github/workflows/release-kosong.yml:49-57]().
- **Docs**: Generates API documentation via `pdoc` and pushes the output to the `gh-pages` branch of the `kosong` repository [.github/workflows/release-kosong.yml:80-114]().

### 2. Kimi-CLI Release Pipeline
Triggered by numeric tags matching `[0-9]*` [.github/workflows/release-kimi-cli.yml:6-6]().
- **Validation**: Ensures `pyproject.toml`, `packages/kimi-code/pyproject.toml`, and dependency versions (kosong, pykaos) are all aligned across the monorepo [.github/workflows/release-kimi-cli.yml:25-42]().
- **Multi-Platform Build**: Generates binaries for Linux, macOS, and Windows across x86_64 and ARM64 architectures using a build matrix [.github/workflows/release-kimi-cli.yml:50-62]().
- **macOS Signing**: Implements a complex signing process. It uses `codesign` for `onefile` distributions [.github/workflows/release-kimi-cli.yml:152-162]() and performs a deep sign for `onedir` distributions, including all `.dylib`, `.so` files, and `.framework` directories [.github/workflows/release-kimi-cli.yml:165-198]().
- **Web UI Sync**: Sets `KIMI_WEB_STRICT_VERSION="1"` and `KIMI_WEB_EXPECT_VERSION` to ensure the embedded Web UI version strictly matches the CLI tag during the build process [.github/workflows/release-kimi-cli.yml:65-66]().

### 3. PyKaos and SDK Releases
- **PyKaos**: Triggered by `pykaos-*` tags; builds distributions via `make build-pykaos` and publishes to PyPI [.github/workflows/release-pykaos.yml:6-57]().
- **Kimi-SDK**: CI generates documentation previews via `pdoc` and uploads them as artifacts for review [.github/workflows/ci-kimi-sdk.yml:82-93]().

Sources: [.github/workflows/release-kosong.yml:1-114](), [.github/workflows/release-kimi-cli.yml:1-198](), [.github/workflows/release-pykaos.yml:1-57](), [.github/workflows/ci-kimi-sdk.yml:82-93]()

---

## GitHub Actions CI Workflows

The project utilizes several CI workflows to ensure code quality, test coverage, and documentation integrity.

### 1. `ci-kosong.yml`
This workflow runs on pull requests and pushes to `main` for changes within the `packages/kosong` directory.
- **Test**: Executes tests across Python versions `3.12`, `3.13`, and `3.14` using `uv sync` and `make test-kosong` [.github/workflows/ci-kosong.yml:20-57](). It also runs checks via `make check-kosong` [.github/workflows/ci-kosong.yml:49-52]().
- **Docs**: Generates API documentation for `kosong` using `pdoc` and uploads it as an artifact for preview [.github/workflows/ci-kosong.yml:59-93]().

### 2. `ci-kimi-cli.yml`
This workflow covers the main `kimi-cli` package, triggered by changes in `src/`, `tests/`, `web/`, and other core files.
- **Check**: Runs code quality checks (`make check-kimi-cli`) on Python 3.14 [.github/workflows/ci-kimi-cli.yml:34-63]().
- **Test**: Executes tests across Python versions `3.12`, `3.13`, and `3.14` using `make test-kimi-cli` [.github/workflows/ci-kimi-cli.yml:65-98]().
- **Build**: Builds standalone binaries for Linux, macOS, and Windows (x86_64 and ARM64) using `make build-bin` and performs a smoke test with `--help` [.github/workflows/ci-kimi-cli.yml:100-174]().
- **Release Validate**: On pull requests, this job detects if the `pyproject.toml` version has been bumped compared to the base branch. It uses `git show` and `tomllib` to compare versions and sets an output `bump` flag [.github/workflows/ci-kimi-cli.yml:177-221]().

### 3. `ci-pykaos.yml`
This workflow runs for changes in `packages/kaos`.
- **Test**: Executes tests across multiple OS (Ubuntu, macOS, Windows) and Python versions (`3.12`, `3.13`, `3.14`). It includes a step to configure a local SSH server on Ubuntu for testing SSH-related functionalities of `pykaos` [.github/workflows/ci-pykaos.yml:20-94](). It also runs checks via `make check-pykaos` [.github/workflows/ci-pykaos.yml:96-99]().

### 4. `ci-docs.yml`
This workflow builds the documentation site.
- **Build**: Installs Node.js dependencies and builds the VitePress documentation site located in `docs/` using `npm run build` [.github/workflows/ci-docs.yml:20-45]().

### 5. `docs-pages.yml`
This workflow deploys the documentation to GitHub Pages.
- **Deploy**: Triggered on pushes to `main`, it builds the VitePress documentation and deploys it to GitHub Pages. It configures the `VITEPRESS_BASE` environment variable based on the GitHub Pages base path [.github/workflows/docs-pages.yml:14-75]().

### 6. `translator.yml`
This workflow provides automated translation for GitHub issues, comments, and pull requests.
- **Translate**: Uses `lizheming/github-translate-action` to automatically translate content, optionally modifying the title and appending the translation [.github/workflows/translator.yml:16-29]().

### 7. `typos.yml`
This workflow checks for typos in the repository.
- **Spell Check**: Uses `crate-ci/typos` to check the spelling of the entire repository on pull requests [.github/workflows/typos.yml:1-13]().

### 8. `pr-title-checker.yml`
This workflow enforces conventional commit standards for pull request titles.
- **Check PR Title**: Validates PR titles against a regular expression `^(feat|fix|test|refactor|chore|style|docs|perf|build|ci|revert)(\\(.*\\))?:.*` and adds a label if invalid [.github/pr-title-checker-config.json:6-7]().

### 9. `dependabot.yml`
Configures Dependabot for automated dependency updates.
- **uv ecosystem**: Monitors `uv` dependencies in the root directory and schedules daily updates [.github/dependabot.yml:8-11]().

Sources: [.github/workflows/ci-kosong.yml:1-93](), [.github/workflows/ci-kimi-cli.yml:1-226](), [.github/workflows/ci-pykaos.yml:1-103](), [.github/workflows/ci-docs.yml:1-45](), [.github/workflows/docs-pages.yml:1-75](), [.github/workflows/translator.yml:1-29](), [.github/workflows/typos.yml:1-13](), [.github/pr-title-checker-config.json:1-12](), [.github/dependabot.yml:1-11]()

---

## Release Process Diagrams

### Release Data Flow
This diagram maps the relationship between Git tags, the automation scripts, and the final distribution entities, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTag["Developer pushes Git Tag"]
    end

    subgraph "Code Entity Space"
        TagPattern["GITHUB_REF_NAME pattern match"]
        CheckTag["scripts/check_version_tag.py"]
        CheckDep["scripts/check_kimi_dependency_versions.py"]
        
        subgraph "Workflows"
            WFCli["release-kimi-cli.yml"]
            WFKosong["release-kosong.yml"]
            WFKaos["release-pykaos.yml"]
        end

        subgraph "Build Targets"
            MB_Bin["make build-bin"]
            MB_Kos["make build-kosong"]
            MB_Kao["make build-pykaos"]
        end
    end

    UserTag --> TagPattern
    TagPattern -->|"[0-9]*"| WFCli
    TagPattern -->|"kosong-*"| WFKosong
    TagPattern -->|"pykaos-*"| WFKaos

    WFCli --> CheckTag
    WFCli --> CheckDep
    WFCli --> MB_Bin
    
    WFKosong --> MB_Kos
    WFKaos --> MB_Kao
    
    MB_Bin --> Dist_Bin["GitHub Release Binaries"]
    MB_Kos --> Dist_PyPI_Kos["PyPI: kosong"]
    MB_Kao --> Dist_PyPI_Kao["PyPI: pykaos"]
```
Sources: [.github/workflows/release-kimi-cli.yml:1-43](), [.github/workflows/release-kosong.yml:1-57](), [.github/workflows/release-pykaos.yml:1-57]()

### Release Validation Logic
This diagram details the logic used in `CI (kimi-cli)` to validate version bumps during the PR stage before a release tag is created, associating workflow steps with code validation functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PRTrigger["Developer opens or updates Pull Request"]
    end

    subgraph "Code Entity Space"
        Event["pull_request event"]
        BaseVer["Get base version from origin/main:pyproject.toml"]
        HeadVer["Get head version from local pyproject.toml"]
        
        DetectBump["Detect Version Bump (Python tomllib)"]
        
        CheckCode["scripts/check_version_tag.py (kimi-code)"]
        CheckDeps["scripts/check_kimi_dependency_versions.py"]
    end

    PRTrigger --> Event
    Event --> BaseVer
    Event --> HeadVer
    BaseVer & HeadVer --> DetectBump
    
    DetectBump -->|bump=true| CheckCode
    DetectBump -->|bump=true| CheckDeps
    
    CheckCode -->|success| PR_Status["PR Status: Success"]
    CheckDeps -->|success| PR_Status
    CheckCode -->|fail| PR_Fail["PR Status: Failure"]
    CheckDeps -->|fail| PR_Fail
```
Sources: [.github/workflows/ci-kimi-cli.yml:177-236]()

---

# Page: PyKaos System Abstraction

# PyKaos System Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kaos/CHANGELOG.md](packages/kaos/CHANGELOG.md)
- [packages/kaos/pyproject.toml](packages/kaos/pyproject.toml)
- [packages/kaos/src/kaos/__init__.py](packages/kaos/src/kaos/__init__.py)
- [packages/kaos/src/kaos/local.py](packages/kaos/src/kaos/local.py)
- [packages/kaos/src/kaos/ssh.py](packages/kaos/src/kaos/ssh.py)
- [src/kimi_cli/acp/kaos.py](src/kimi_cli/acp/kaos.py)
- [src/kimi_cli/utils/subprocess_env.py](src/kimi_cli/utils/subprocess_env.py)
- [tests/e2e/__init__.py](tests/e2e/__init__.py)
- [tests/tools/test_shell_bash.py](tests/tools/test_shell_bash.py)
- [tests/utils/test_subprocess_env.py](tests/utils/test_subprocess_env.py)

</details>



## Purpose and Scope

PyKaos (`packages/kaos/`) is a platform abstraction layer that provides filesystem and shell operations independence from the underlying operating system. It enables Kimi CLI to work consistently across local filesystems, remote systems (via SSH), and IDE-integrated environments (via ACP) through a unified path and execution interface.

This package defines the `Kaos` protocol, the `KaosPath` representation, and several backend implementations. It is designed to be "Async-First," ensuring that all I/O operations are non-blocking to prevent stalling the agent's event loop.

Sources: [packages/kaos/src/kaos/__init__.py:133-229](), [packages/kaos/src/kaos/path.py:11-100](), [packages/kaos/src/kaos/__init__.py:159-228]()

## Core Abstractions

### Kaos Protocol

The `Kaos` protocol defines the interface for all system interactions. It abstracts filesystem operations (stat, read, write, mkdir, glob) and process execution.

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `Kaos` | Main protocol for system abstraction | [packages/kaos/src/kaos/__init__.py:133-229]() |
| `KaosProcess` | Protocol for spawned subprocesses | [packages/kaos/src/kaos/__init__.py:106-130]() |
| `AsyncReadable` | Protocol for async byte streams (stdout/stderr) | [packages/kaos/src/kaos/__init__.py:32-66]() |
| `AsyncWritable` | Protocol for async byte streams (stdin) | [packages/kaos/src/kaos/__init__.py:69-103]() |
| `StatResult` | Dataclass for file metadata | [packages/kaos/src/kaos/__init__.py:232-245]() |

Sources: [packages/kaos/src/kaos/__init__.py:32-245]()

### Kaos Context Management

The system maintains a context-local "current kaos" using `contextvars`. This allows different parts of the application (e.g., different agent sessions) to operate on different filesystems (local vs remote) simultaneously without global state conflicts.

**Context Lifecycle and Resolution**
```mermaid
graph TD
    subgraph "ContextLifecycle"
        Start["Start: default local_kaos"] --> Set["set_current_kaos(backend)"]
        Set --> Token["Store reset token"]
        Token --> Ops["Perform operations with KaosPath"]
        Ops --> Reset["reset_current_kaos(token)"]
        Reset --> Restore["Restore previous kaos"]
    end
    
    subgraph "KaosPathResolution"
        PathInst["KaosPath instance"] --> Get["get_current_kaos()"]
        Get --> Resolve["Resolve using active Kaos backend"]
    end
```

Sources: [packages/kaos/src/kaos/__init__.py:248-262](), [packages/kaos/src/kaos/path.py:11-50]()

## KaosPath

`KaosPath` is the primary path abstraction. Unlike `pathlib.Path`, it does not perform I/O directly. Instead, it delegates all I/O to the current active `Kaos` implementation via `get_current_kaos()`.

### Key Characteristics
- **Backend Agnostic**: A `KaosPath` created in a local context can be used in an SSH context if the paths are compatible.
- **Async I/O**: Methods like `read_text()`, `write_text()`, and `exists()` are coroutines that call into the underlying `Kaos` instance.
- **Path Arithmetic**: Supports the `/` operator for joining components, delegating to the backend's `pathclass` [packages/kaos/src/kaos/path.py:75-80]().
- **Newline Handling**: On Windows, `writetext` is implemented to open files with `newline=""` to disable Python's universal newline translation, preventing unwanted conversion of LF to CRLF [packages/kaos/CHANGELOG.md:9-11](), [packages/kaos/src/kaos/local.py:154-157]().
- **Globbing**: Supports glob patterns via `glob()`, which includes hidden files and dotfiles [packages/kaos/CHANGELOG.md:5-7]().

Sources: [packages/kaos/src/kaos/path.py:11-200](), [packages/kaos/CHANGELOG.md:5-11](), [packages/kaos/src/kaos/local.py:154-157]()

## Implementations (Backends)

### LocalKaos
The default implementation for the local machine. It uses `aiofiles` for async file I/O and `asyncio.create_subprocess_exec` for process management.

- **File I/O**: Wraps `os` and `aiofiles` [packages/kaos/src/kaos/local.py:80-161]().
- **Process**: Wraps `asyncio.subprocess.Process` via a nested `LocalKaos.Process` adapter [packages/kaos/src/kaos/local.py:38-62]().
- **Platform Detection**: Detects `os.name == "nt"` to select between `PureWindowsPath` and `PurePosixPath` [packages/kaos/src/kaos/local.py:10-15]().

### SSHKaos
Enables remote execution over SSH/SFTP using the `asyncssh` library.

- **Connection**: Created via `SSHKaos.create(host, ...)` which initializes both an SSH connection and an SFTP client [packages/kaos/src/kaos/ssh.py:97-138]().
- **SFTP**: Used for all filesystem operations. It translates `SFTPError` into standard `OSError` to maintain interface consistency [packages/kaos/src/kaos/ssh.py:175-220]().
- **Process**: Wraps `asyncssh.SSHClientProcess`. It implements a custom `wait()` using `wait_closed()` to ensure stdout/stderr buffers remain readable after the process exits, avoiding the "drain" behavior of standard `communicate()` [packages/kaos/src/kaos/ssh.py:68-95]().
- **Properties**: Provides a `host` property to identify the remote machine [packages/kaos/src/kaos/ssh.py:156-157]().

### ACPKaos
A specialized backend used when Kimi is running as an Agent Client Protocol (ACP) server (e.g., inside an IDE like Zed).

- **Routing**: If the IDE supports a capability (like `read_text_file`), `ACPKaos` routes the call to the IDE via the `acp.Client`. Otherwise, it falls back to a secondary `Kaos` instance (usually `local_kaos`) [src/kimi_cli/acp/kaos.py:182-185]().
- **Terminal Integration**: `exec()` calls are routed to the IDE's terminal emulator via `create_terminal` and managed by `ACPProcess` [src/kimi_cli/acp/kaos.py:228-249]().
- **Process Adapter**: `ACPProcess` polls terminal output via `_poll_output()` and feeds data into an `asyncio.StreamReader` which implements the `AsyncReadable` protocol [src/kimi_cli/acp/kaos.py:44-70]().

Sources: [packages/kaos/src/kaos/local.py:31-175](), [packages/kaos/src/kaos/ssh.py:61-154](), [src/kimi_cli/acp/kaos.py:165-250](), [packages/kaos/CHANGELOG.md:27-28]()

## Shell Integration and Environment

### Subprocess Environment Handling
The `exec()` method supports an explicit `env` parameter for passing environment variables to subprocesses [packages/kaos/CHANGELOG.md:13-15](). For local execution, the system provides utilities to ensure a "clean" environment, especially when running as a PyInstaller-frozen binary on Linux.

- **`get_clean_env`**: Restores `LD_LIBRARY_PATH` and `LD_PRELOAD` from `_ORIG` variants saved by the PyInstaller bootloader to prevent library conflicts [src/kimi_cli/utils/subprocess_env.py:23-52]().
- **`get_noninteractive_env`**: Extends the clean environment by setting `GIT_TERMINAL_PROMPT=0`, ensuring tools like `git` fail fast instead of hanging on invisible prompts [src/kimi_cli/utils/subprocess_env.py:55-73]().

Sources: [packages/kaos/CHANGELOG.md:13-15](), [src/kimi_cli/utils/subprocess_env.py:1-73](), [packages/kaos/src/kaos/local.py:165-176]()

### Process Abstraction Diagram

This diagram bridges the conceptual "Run command" request to the specific code entities implementing the execution across different backends.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_RunCommand[""Run ls -la""]
        NL_ExecuteScript[""Execute shell script""]
    end

    subgraph "CodeEntitySpace"
        CE_KaosExec["Kaos.exec"]
        CE_ShellCall["Shell.__call__"]
        
        subgraph "ImplementationAdapters"
            IA_LocalProcess["LocalKaos.Process"]
            IA_SSHProcess["SSHKaos.Process"]
            IA_ACPProcess["ACPProcess"]
        end
        
        subgraph "SystemPrimitives"
            SP_AsyncioSubprocess["asyncio.create_subprocess_exec"]
            SP_AsyncsshSSHClientProcess["asyncssh.SSHClientProcess"]
            SP_ACPClientTerminal["acp.Client.create_terminal"]
        end
    end

    NL_RunCommand --> CE_ShellCall
    NL_ExecuteScript --> CE_KaosExec
    
    CE_ShellCall --> CE_KaosExec
    CE_KaosExec --> IA_LocalProcess
    CE_KaosExec --> IA_SSHProcess
    CE_KaosExec --> IA_ACPProcess
    
    IA_LocalProcess --> SP_AsyncioSubprocess
    IA_SSHProcess --> SP_AsyncsshSSHClientProcess
    IA_ACPProcess --> SP_ACPClientTerminal
```

Sources: [packages/kaos/src/kaos/local.py:165-176](), [packages/kaos/src/kaos/ssh.py:68-95](), [src/kimi_cli/acp/kaos.py:228-249](), [tests/tools/test_shell_bash.py:12-13]()

## Data Flow: File Read Operation

The following diagram illustrates how a call to read a file propagates through the abstraction layers, specifically showing the transition from a `KaosPath` method to a backend implementation.

```mermaid
sequenceDiagram
    participant U as "User/Tool"
    participant KP as "KaosPath('/etc/hosts')"
    participant G as "get_current_kaos()"
    participant B as "SSHKaos"
    participant R as "asyncssh.SFTPClient"

    U->>KP: "await read_text()"
    KP->>G: "Request active backend"
    G-->>KP: "Return SSHKaos instance"
    KP->>B: "await readtext('/etc/hosts')"
    B->>R: "await sftp.stat('/etc/hosts')"
    B->>R: "await sftp.open('/etc/hosts', 'rb')"
    R-->>B: "bytes"
    B-->>KP: "decoded string"
    KP-->>U: "'127.0.0.1 localhost...'"
```

Sources: [packages/kaos/src/kaos/path.py:161-169](), [packages/kaos/src/kaos/ssh.py:175-185](), [packages/kaos/src/kaos/ssh.py:222-228]()

## Design Principles

1.  **Async-First**: All I/O operations are non-blocking, essential for the agent's event loop [packages/kaos/src/kaos/__init__.py:159-228]().
2.  **Context Isolation**: Use of `ContextVar` ensures that `get_current_kaos()` always returns the correct backend for the current task [packages/kaos/src/kaos/__init__.py:248-254]().
3.  **Strict Typing**: Extensive use of `Protocol` and `runtime_checkable` for the `Kaos`, `KaosProcess`, `AsyncReadable`, and `AsyncWritable` interfaces [packages/kaos/src/kaos/__init__.py:32-133]().
4.  **Error Translation**: Backends like `SSHKaos` translate protocol-specific errors (e.g., `SFTPError`) into standard `OSError` to maintain a consistent interface for tools [packages/kaos/src/kaos/ssh.py:183-185]().
5.  **Robust Globbing**: `Kaos.glob` implementation ensures hidden files and dotfiles are matched correctly [packages/kaos/CHANGELOG.md:5-7]().

Sources: [packages/kaos/src/kaos/__init__.py:1-262](), [packages/kaos/src/kaos/ssh.py:181-185](), [packages/kaos/CHANGELOG.md:5-15]()

---

# Page: Code Quality and Formatting

# Code Quality and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [kimi.spec](kimi.spec)
- [packages/kaos/.pre-commit-config.yaml](packages/kaos/.pre-commit-config.yaml)
- [packages/kosong/.pre-commit-config.yaml](packages/kosong/.pre-commit-config.yaml)
- [scripts/inject_build_sha.py](scripts/inject_build_sha.py)
- [src/kimi_cli/constant.py](src/kimi_cli/constant.py)
- [src/kimi_cli/utils/pyinstaller.py](src/kimi_cli/utils/pyinstaller.py)
- [tests/test_constant.py](tests/test_constant.py)
- [tests/utils/test_pyinstaller_utils.py](tests/utils/test_pyinstaller_utils.py)

</details>



This document describes the code quality assurance and formatting infrastructure for the Kimi CLI project. It covers the tools used for code formatting, linting, type checking, automated quality enforcement through git hooks, and build-time provenance tracking.

## Purpose and Scope

The Kimi CLI project enforces rigorous code quality through a multi-layered approach that includes:
- Automated code formatting with `ruff` for Python packages and `npm run format` for TypeScript/web components [Makefile:39-64]().
- Static analysis and linting via `ruff check` [Makefile:43, 47, 51, 55, 69]() and `biome` for web [Makefile:91-98]().
- Type checking with `pyright` for Python and `tsc` for web components [Makefile:71, 77, 83, 89, 94]().
- Pre-commit git hooks managed by `prek` [Makefile:8-13](), [.pre-commit-config.yaml:1-16]().
- Separate quality pipelines for each workspace package within the monorepo structure [Makefile:39-113]().
- Build-time telemetry injection to track the provenance of releases [scripts/inject_build_sha.py:1-106]().

All quality checks are orchestrated through `Makefile` targets that can be run individually per package or collectively across the entire workspace [Makefile:1-113]().

Sources: [Makefile:1-113](), [.pre-commit-config.yaml:1-16](), [scripts/inject_build_sha.py:1-106]()

## Quality Assurance Workflow

The quality assurance workflow connects developer intent to specific automation commands and underlying tooling.

### Developer Workflow to Tool Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageIntent" ["Natural Language Intent"]
        DevIntent["I want to submit high quality code"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Makefile / CLI)"]
        MakePrepare["make prepare"]
        MakeFormat["make format"]
        MakeCheck["make check"]
        MakeTest["make test"]
        PrekRun["prek run --all-files"]
    end

    subgraph "UnderlyingTooling" ["Underlying Tooling"]
        RuffTool["ruff (Python)"]
        PyrightTool["pyright (Types)"]
        BiomeTool["biome / npm (Web)"]
        PytestTool["pytest (Tests)"]
        PrekHooks["prek hooks"]
        UvTool["uv (Package Manager)"]
    end

    DevIntent -->|"Initial Setup"| MakePrepare
    DevIntent -->|"Auto-fix Style"| MakeFormat
    DevIntent -->|"Verify Quality"| MakeCheck
    DevIntent -->|"Verify Logic"| MakeTest
    
    MakePrepare -->|"Installs"| PrekHooks
    MakePrepare -->|"Syncs"| UvTool
    MakeFormat -->|"Invokes"| RuffTool
    MakeFormat -->|"Invokes"| BiomeTool
    MakeCheck -->|"Invokes"| PyrightTool
    MakeCheck -->|"Invokes"| RuffTool
    MakeTest -->|"Invokes"| PytestTool
    
    PrekHooks -->|"Triggers on Commit"| MakeFormat
    PrekHooks -->|"Triggers on Commit"| MakeCheck
```
Sources: [CONTRIBUTING.md:1-7](), [.pre-commit-config.yaml:1-16](), [Makefile:15-18, 66, 100]()

## Make Targets and Toolchain Architecture

The monorepo organizes its packages under distinct subdirectories, each with independent or integrated formatting, linting, type-checking, and testing targets in the root `Makefile`.

### Package Quality Mapping
```mermaid
graph LR
    subgraph "PackageName" ["Package (Natural Name)"]
        KimiCLI["kimi-cli"]
        Kosong["kosong"]
        PyKaos["pykaos"]
        KimiSDK["kimi-sdk"]
        WebUI["Web UI"]
    end

    subgraph "CodeEntityPath" ["Code Entity (Path)"]
        RootPath["/ (Root)"]
        KosongPath["packages/kosong/"]
        KaosPath["packages/kaos/"]
        SDKPath["sdks/kimi-sdk/"]
        WebPath["web/"]
    end

    subgraph "MakeTargets" ["Make Targets"]
        TargetKimi["format-kimi-cli<br/>check-kimi-cli<br/>test-kimi-cli"]
        TargetKosong["format-kosong<br/>check-kosong<br/>test-kosong"]
        TargetKaos["format-pykaos<br/>check-pykaos<br/>test-pykaos"]
        TargetSDK["format-kimi-sdk<br/>check-kimi-sdk<br/>test-kimi-sdk"]
        TargetWeb["format-web<br/>check-web"]
    end

    KimiCLI --- RootPath
    Kosong --- KosongPath
    PyKaos --- KaosPath
    KimiSDK --- SDKPath
    WebUI --- WebPath

    RootPath --> TargetKimi
    KosongPath --> TargetKosong
    KaosPath --> TargetKaos
    SDKPath --> TargetSDK
    WebPath --> TargetWeb
```
Sources: [Makefile:39-113](), [.pre-commit-config.yaml:7-16]()

## Pre-commit Hooks and Prek Integration

The project uses `prek` to manage git hooks, optimized for monorepos by running hooks only on projects with changed files [Makefile:8-13](), [.pre-commit-config.yaml:1-16]().

### Configuration and Installation
Hooks are defined in `.pre-commit-config.yaml` at the root, invoking the `make-format-kimi-cli` and `make-check-kimi-cli` make targets [.pre-commit-config.yaml:1-16]().

Setup and execution commands:
1.  **Dependency Sync & Hook Installation:** `make prepare` runs `download-deps`, installs `prek` via `uv tool install prek`, and runs `uv tool run prek install` [Makefile:8-18]().
2.  **Manual Hook Installation:** `make install-prek` [Makefile:8-13]().

Sources: [Makefile:8-18](), [.pre-commit-config.yaml:1-16]()

## Build Integrity and Provenance

To distinguish official builds from local forks, the project implements a build SHA injection mechanism [scripts/inject_build_sha.py:1-106]().

### SHA Injection Logic
The script `scripts/inject_build_sha.py` executes before wheel or PyInstaller builds [Makefile:117-118]() to:
1.  Detect the git remote origin URL and current commit SHA [scripts/inject_build_sha.py:49-84]().
2.  Normalize remote URLs via `_normalize_remote()` [scripts/inject_build_sha.py:22-46]().
3.  Write the resulting build ID into `src/kimi_cli/_build_info.py` [scripts/inject_build_sha.py:94-102]().

### Runtime Resolution
At runtime, `kimi_cli.constant.get_build_sha()` resolves the identifier using the following priority [src/kimi_cli/constant.py:47-57]():
1.  `KIMI_BUILD_SHA` environment variable [src/kimi_cli/constant.py:58-59]().
2.  Hardcoded `BUILD_SHA` from `_build_info.py` [src/kimi_cli/constant.py:62-66]().
3.  Live git commands (`git rev-parse HEAD` and `git remote get-url origin`) [src/kimi_cli/constant.py:69-95]().

Sources: [scripts/inject_build_sha.py:1-106](), [src/kimi_cli/constant.py:47-98](), [Makefile:117-118](), [tests/test_constant.py:35-51]()

## Quality Enforcement Matrix

The following table summarizes the primary validation tools across the repository:

| Tool | Language | Role | Invocation Method |
| :--- | :--- | :--- | :--- |
| **Ruff** | Python | Formatting & Linting | `make format-*` / `make check-*` [Makefile:39-56, 65-90]() |
| **Pyright** | Python | Static Type Checking | Part of `make check-*` [Makefile:71, 77, 83, 89]() |
| **Biome/NPM**| TS/JS | Formatting & Linting (Web) | `make format-web` / `make check-web` [Makefile:57-64, 91-98]() |
| **Pytest** | Python | Unit & E2E Testing | `make test-*` [Makefile:99-113]() |
| **Prek** | Polyglot | Git Hook Runner | `make install-prek` / `prek` [Makefile:8-13]() |
| **uv** | Python | Dependency Management | `make prepare` [Makefile:15-18]() |
| **ty** | Python | Non-blocking Type Check | Part of `make check-*` [Makefile:72, 78, 84, 90]() |

Sources: [Makefile:1-113](), [.pre-commit-config.yaml:1-16]()

## Pull Request Checklist

Before submitting a Pull Request, contributors must verify changes against the repository checklist [.github/pull_request_template.md:19-25]():

1.  **Read CONTRIBUTING.md:** Ensure alignment with development guidelines [.github/pull_request_template.md:21]().
2.  **Link Related Issue:** Associate the PR with an existing issue [.github/pull_request_template.md:22]().
3.  **Add Tests:** Include test coverage for bug fixes or features [.github/pull_request_template.md:23]().
4.  **Update Changelog:** Run `make gen-changelog` [.github/pull_request_template.md:24]().
5.  **Update Docs:** Run `make gen-docs` [.github/pull_request_template.md:25]().

Sources: [.github/pull_request_template.md:1-25](), [CONTRIBUTING.md:1-7]()

---

# Page: KLIPs - Design Proposals

# KLIPs - Design Proposals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gen-changelog/SKILL.md](.agents/skills/gen-changelog/SKILL.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [packages/kaos/.pre-commit-config.yaml](packages/kaos/.pre-commit-config.yaml)
- [packages/kosong/.pre-commit-config.yaml](packages/kosong/.pre-commit-config.yaml)

</details>



The **Kimi CLI Improvement Proposal (KLIP)** process is the formal mechanism for proposing, discussing, and documenting significant architectural changes and design decisions within the Kimi Code CLI project. KLIPs ensure that major modifications to the core agent loop, tool systems, or communication protocols are thoroughly vetted and preserved as a historical record of the system's evolution.

### Purpose and Scope

KLIPs are required for changes that:
- Modify the core `KimiSoul` execution loop `[src/kimi_cli/soul/kimisoul.py:17-17]()` or `Wire` protocol `[src/kimi_cli/wire/server.py:22-22]()`.
- Introduce new foundational components (e.g., `LaborMarket`, `Compaction` strategies).
- Alter authentication flows or sensitive data handling, such as the OAuth implementation for the Kimi Code platform `[src/kimi_cli/auth/oauth.py:50-102]()`.
- Introduce new communication patterns between the CLI and external clients via `WireServer` `[src/kimi_cli/wire/server.py:82-105]()`.

Sources: `[src/kimi_cli/wire/server.py]()`, `[src/kimi_cli/soul/kimisoul.py]()`, `[src/kimi_cli/auth/oauth.py]()`

---

### The KLIP Process

The lifecycle of a design proposal follows a structured path from ideation to implementation:

1. **Drafting**: A proposal is written as a Markdown file in the `klips/` directory `[AGENTS.md:98-98]()`. It must include metadata (Author, Date, Status) and clear sections for Background, Goals, and Technical Design.
2. **Discussion**: Contributors are encouraged to discuss major changes before starting work by raising an issue or participating in existing discussions `[CONTRIBUTING.md:7-7]()`.
3. **Review**: Maintainers review the KLIP for alignment with the roadmap. Changes involving core protocols or security are prioritized `[CONTRIBUTING.md:1-7]()`.
4. **Implementation**: Once approved, the status is updated to `Implemented`. Code changes must follow quality standards, including passing formatting and checks via `prek` hooks `[CONTRIBUTING.md:7]()`.

Sources: `[CONTRIBUTING.md]()`, `[AGENTS.md]()`

---

### Key Architectural Decisions (Captured KLIPs)

Several major architectural shifts have been captured through the design proposal process, reflecting the evolution of the system's capabilities.

#### KLIP-12: Wire Initialize Handshake
This proposal defined the `initialize` handshake for external tools connecting via `WireServer` `[src/kimi_cli/wire/server.py:113-154]()`. It established the `JSONRPCInitializeMessage` `[src/kimi_cli/wire/jsonrpc.py:107-118]()` which allows clients to declare:
- `protocol_version` for compatibility `[src/kimi_cli/wire/jsonrpc.py:109-109]()`.
- `external_tools` that the agent can call back into the client to execute `[src/kimi_cli/wire/jsonrpc.py:111-111]()`.
- `capabilities` such as `supports_question` and `supports_plan_mode` `[src/kimi_cli/wire/jsonrpc.py:85-91]()`.

#### KLIP-14: OAuth Login & Token Management
Defined the `OAuthManager` `[src/kimi_cli/auth/oauth.py:236-253]()` and the transition to persistent token storage. This includes:
- **Device Authorization Grant**: Implementation of the OAuth flow for CLI-based login `[src/kimi_cli/auth/oauth.py:354-411]()`.
- **Automatic Token Refresh**: The `ensure_fresh` logic that manages token rotation before expiration `[src/kimi_cli/auth/oauth.py:270-323]()`.
- **Fallback Logic**: Robust error handling that falls back to a static `api_key` if OAuth tokens are rejected with a 401 `[src/kimi_cli/auth/platforms.py:122-133]()`.
- **Managed Provider Sync**: Logic in `refresh_managed_models` to synchronize model lists from platforms like Kimi Code using OAuth credentials `[src/kimi_cli/auth/platforms.py:136-181]()`.

#### KLIP-15: Kagent Sidecar
Proposed the `kagent` sidecar architecture, separating the agent's execution from the UI. This architecture relies on `WireServer` to stream events `[src/kimi_cli/wire/server.py:175-186]()` and handle requests like `ApprovalRequest` or `QuestionRequest` `[src/kimi_cli/wire/server.py:24-30]()`. It also enables the CLI to function as a backend for the Web UI mode, managed via `SessionProcess` `[src/kimi_cli/web/runner/process.py:54-76]()`.

Sources: `[src/kimi_cli/wire/server.py]()`, `[src/kimi_cli/wire/jsonrpc.py]()`, `[src/kimi_cli/web/runner/process.py]()`, `[src/kimi_cli/auth/oauth.py]()`, `[src/kimi_cli/auth/platforms.py]()`

---

### Proposal to Code Mapping

KLIPs bridge high-level requirements to specific code entities across natural language and implementation spaces.

Title: Web UI Sidecar Process Management Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space_KLIP
        A["KLIP-15:_Sidecar_Architecture"]
        B["Goal:_Process_Isolation"]
        C["Goal:_Event_Streaming"]
    end

    subgraph Code_Entity_Space
        D["src/kimi_cli/web/runner/process.py:SessionProcess"]
        E["src/kimi_cli/web/runner/process.py:_read_loop"]
        F["src/kimi_cli/wire/server.py:WireServer"]
        G["src/kimi_cli/web/runner/process.py:_broadcast"]
    end

    A --> B
    A --> C
    B --> D
    B --> F
    C --> E
    C --> G
```
Sources: `[src/kimi_cli/web/runner/process.py:54-102]`, `[src/kimi_cli/wire/server.py:175-186]()`

Title: Wire Handshake Protocol Mapping
```mermaid
graph TD
    subgraph Protocol_Space
        P1["Initialize_Handshake"]
        P2["Capability_Negotiation"]
    end

    subgraph Code_Entity_Space
        C1["src/kimi_cli/wire/jsonrpc.py:JSONRPCInitializeMessage"]
        C2["src/kimi_cli/wire/jsonrpc.py:ClientCapabilities"]
        C3["src/kimi_cli/wire/server.py:WireServer"]
        C4["src/kimi_cli/wire/jsonrpc.py:ExternalTool"]
    end

    P1 --> C1
    P1 --> C3
    P2 --> C2
    C1 --> C4
```
Sources: `[src/kimi_cli/wire/jsonrpc.py:79-118]()`, `[src/kimi_cli/wire/server.py:82-105]()`

---

### Writing and Submitting a KLIP

When writing a KLIP, use the following technical structure:

1. **Metadata**: Include `Author`, `Updated`, and `Status` (Draft/Accepted/Implemented).
2. **Proposed Changes**: Use specific code symbols. For example, if modifying the `Wire` server, reference `WireServer` `[src/kimi_cli/wire/server.py:82-82]()`.
3. **Impact Analysis**: Describe how the change affects existing components like `KimiSoul` `[src/kimi_cli/soul/kimisoul.py:17-17]()` or the `SessionProcess` `[src/kimi_cli/web/runner/process.py:54-54]()`.
4. **Verification**: Define the tests required. For instance, testing auth error handling `[tests/core/test_auth_error_handling.py:1-6]()` or managed platform sync `[tests/auth/test_platforms.py:1-14]()`.

#### Submission Checklist
- [ ] Defined protocol changes in `src/kimi_cli/wire/types.py` or `src/kimi_cli/wire/jsonrpc.py` `[src/kimi_cli/wire/jsonrpc.py:207-228]()`.
- [ ] Updated `CHANGELOG.md` to reflect protocol version bumps. The `gen-changelog` skill can assist with this `[gen-changelog/SKILL.md:1-55]()`.
- [ ] Verified that new events are handled in the `WireServer` write loop `[src/kimi_cli/wire/server.py:175-186]()`.
- [ ] Added unit tests for error states, ensuring `_in_flight_prompt_ids` are cleared to prevent "busy" locks `[src/kimi_cli/web/runner/process.py:119-121]()`.
- [ ] Ensured `make check` passes, which includes `ruff` and `pyright` checks `[AGENTS.md:7-7]()`.
- [ ] Ensured `make format` passes, which formats the code `[AGENTS.md:6-6]()`.
- [ ] Ensured `prek` hooks are installed and run on commit `[CONTRIBUTING.md:7]()`.

Title: KLIP Submission Lifecycle
```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant K as "klips/"
    participant V as "Validation_Tools"
    participant R as "GitHub_Repository"

    C->>C: "Identify_Major_Architectural_Change"
    C->>K: "Create_KLIP-XX.md_Draft"
    C->>V: "Run_make_format_and_make_check"
    V-->>C: "Format/Check_Pass/Fail"
    C->>V: "Run_Relevant_Tests"
    V-->>C: "Test_Pass/Fail"
    C->>R: "Submit_PR_with_KLIP_and_Code"
    R-->>C: "Review_and_Merge"
```
Sources: `[tests/core/test_auth_error_handling.py:1-6]()`, `[src/kimi_cli/web/runner/process.py:54-121]()`, `[src/kimi_cli/wire/jsonrpc.py:207-228]()`, `[tests/auth/test_platforms.py:1-14]()`, `[AGENTS.md:6-7]()`, `[CONTRIBUTING.md:7]()`

---

# Page: Kimi SDK

# Kimi SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kosong/src/kosong/__init__.py](packages/kosong/src/kosong/__init__.py)
- [packages/kosong/src/kosong/_generate.py](packages/kosong/src/kosong/_generate.py)
- [packages/kosong/src/kosong/chat_provider/echo/echo.py](packages/kosong/src/kosong/chat_provider/echo/echo.py)
- [packages/kosong/src/kosong/chat_provider/echo/scripted_echo.py](packages/kosong/src/kosong/chat_provider/echo/scripted_echo.py)
- [packages/kosong/tests/test_generate.py](packages/kosong/tests/test_generate.py)
- [sdks/kimi-sdk/CHANGELOG.md](sdks/kimi-sdk/CHANGELOG.md)
- [sdks/kimi-sdk/README.md](sdks/kimi-sdk/README.md)
- [sdks/kimi-sdk/pyproject.toml](sdks/kimi-sdk/pyproject.toml)
- [sdks/kimi-sdk/src/kimi_sdk/__init__.py](sdks/kimi-sdk/src/kimi_sdk/__init__.py)
- [tests/core/test_kimisoul_think_only.py](tests/core/test_kimisoul_think_only.py)
- [tests/tools/test_fetch_url.py](tests/tools/test_fetch_url.py)

</details>



The `kimi-sdk` is a lightweight Python package designed to provide programmatic access to the Kimi API and facilitate the construction of AI agent workflows [sdks/kimi-sdk/src/kimi_sdk/__init__.py:1-9](). It serves as a thin wrapper around the `kosong` LLM abstraction layer, exposing high-level functions for generation and tool execution while maintaining compatibility with the broader Kimi CLI ecosystem [sdks/kimi-sdk/src/kimi_sdk/__init__.py:1-9](), [sdks/kimi-sdk/pyproject.toml:1-7]().

## Package Overview

The SDK abstracts the complexities of streaming, message merging, and tool dispatching into a few key entry points. It relies on `kosong` for the underlying provider implementations and protocol definitions [sdks/kimi-sdk/pyproject.toml:7-7](). The package is built using the `uv` build backend and targets Python 3.12 or higher [sdks/kimi-sdk/pyproject.toml:6-23]().

### Key Components

| Component | Description | Citation |
| :--- | :--- | :--- |
| `Kimi` | The primary chat provider class for interacting with Moonshot AI's Kimi models. It wraps the underlying client. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:84-84]() |
| `generate` | A function that creates a completion stream and merges parts into a single `Message` with optional `TokenUsage`. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:73-73]() |
| `step` | A higher-level function that layers tool dispatching over `generate`, returning `StepResult` and tool outputs. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:73-73]() |
| `KimiFiles` | A utility class for handling file operations, specifically video uploads for multimodal prompts. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:84-84]() |
| `SimpleToolset` | A basic implementation of the `Toolset` interface for managing a collection of tools concurrently. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:111-111]() |
| `Message` | The standard container for communication, supporting roles (`user`, `assistant`, `tool`, `system`) and various content parts. | [sdks/kimi-sdk/src/kimi_sdk/__init__.py:85-96]() |

Sources: [sdks/kimi-sdk/src/kimi_sdk/__init__.py:1-112](), [sdks/kimi-sdk/CHANGELOG.md:5-12](), [sdks/kimi-sdk/pyproject.toml:1-7]()

---

## Core Data Flow

The SDK bridges the gap between raw API responses and structured agent logic. The `generate` function handles the low-level stream merging logic, ensuring that `TextPart` and `ToolCall` objects are complete before being returned to the caller [packages/kosong/src/kosong/_generate.py:17-51]().

### SDK Execution Pipeline Diagram

```mermaid
graph TD
    User["UserCode"] -- "calls" --> step["step() [kosong.__init__]"]
    step -- "invokes" --> generate["generate() [kosong._generate]"]
    generate -- "requests" --> Kimi["Kimi (ChatProvider) [kimi_sdk.Kimi]"]
    Kimi -- "HTTPSStream" --> API["MoonshotAPI"]
    API -- "StreamedMessagePart" --> Kimi
    Kimi -- "yields" --> generate
    generate -- "detectsToolCall" --> step
    step -- "dispatches" --> Toolset["SimpleToolset.handle() [kosong.tooling.simple]"]
    Toolset -- "executes" --> Tool["CallableTool2.__call__ [kimi_sdk.CallableTool2]"]
    Tool -- "returns" --> TRV["ToolReturnValue [kimi_sdk.ToolReturnValue]"]
    TRV -- "wrappedin" --> SR["StepResult [kosong.StepResult]"]
    SR -- "returnedto" --> User
```
Sources: [sdks/kimi-sdk/src/kimi_sdk/__init__.py:73-112](), [packages/kosong/src/kosong/_generate.py:17-103](), [packages/kosong/src/kosong/__init__.py:104-183]()

---

## The Kimi Class

The `Kimi` class is the central provider implementation [sdks/kimi-sdk/src/kimi_sdk/__init__.py:84-84](). It handles authentication via API keys and manages connection parameters like `base_url` [sdks/kimi-sdk/README.md:187-190]().

### Initialization

The `Kimi` class is instantiated with model configuration and credentials:

```python
from kimi_sdk import Kimi

kimi = Kimi(
    base_url="https://api.moonshot.ai/v1",
    api_key="your_api_key",
    model="kimi-k2-turbo-preview"
)
```
Sources: [sdks/kimi-sdk/README.md:33-37]()

### Thinking Mode and Reasoning

The SDK supports reasoning models [sdks/kimi-sdk/src/kimi_sdk/__init__.py:81-81](). If a model returns only `ThinkPart` content without text or tool calls, the `generate` function raises an `APIEmptyResponseError` to signal an abnormal termination (such as token budget exhaustion or stream interruption during reasoning) [packages/kosong/src/kosong/_generate.py:84-96](). This error is typically caught and retried by higher-level agent logic.

### Multimodal Support

The SDK supports video uploads through the `KimiFiles` class, accessible via `kimi.files` [sdks/kimi-sdk/src/kimi_sdk/__init__.py:84-84](). This allows users to attach `VideoURLPart` objects to messages for multimodal reasoning [sdks/kimi-sdk/README.md:107-121]().

Sources: [sdks/kimi-sdk/src/kimi_sdk/__init__.py:81-84](), [sdks/kimi-sdk/README.md:100-121](), [packages/kosong/src/kosong/_generate.py:84-96]()

---

## Agent Workflows: generate vs. step

The SDK provides two primary patterns for building workflows: simple generation and tool-augmented stepping.

### 1. Simple Generation

The `generate` function is used for standard chat interactions. It handles the merging of `StreamedMessagePart` objects into a single `Message` [packages/kosong/src/kosong/_generate.py:17-51](). It supports callbacks for real-time streaming [sdks/kimi-sdk/README.md:75-84]().

### 2. Tool Execution (Step)

The `step` function is the foundation for agents. It manages the lifecycle of a single "turn" where the LLM might decide to call a tool [packages/kosong/src/kosong/__init__.py:104-121](). It returns a `StepResult` which provides access to both the generated message and the futures of any executed tools [packages/kosong/src/kosong/__init__.py:176-208]().

### Entity Mapping: Natural Language to Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P["Prompt / System Instruction"]
        T["Tool Definition"]
        H["Chat History"]
    end

    subgraph "CodeEntitySpace"
        SP["system_prompt: str"]
        CT["CallableTool2 [kimi_sdk.CallableTool2]"]
        MSG["list[Message] [kimi_sdk.Message]"]
        K["Kimi Class [kimi_sdk.Kimi]"]
        STS["SimpleToolset [kimi_sdk.SimpleToolset]"]
    end

    P --> SP
    T --> CT
    CT --> STS
    H --> MSG
    SP & STS & MSG --> step_fn["step() [kimi_sdk.step]"]
    step_fn --> K
```
Sources: [sdks/kimi-sdk/src/kimi_sdk/__init__.py:73-112](), [sdks/kimi-sdk/README.md:138-182]()

---

## Building Agent Loops

A typical agent loop involves repeatedly calling `step` until the LLM provides a final text response without further tool calls [sdks/kimi-sdk/src/kimi_sdk/__init__.py:11-68]().

### Implementation Pattern

1. **Define Tools**: Create classes inheriting from `CallableTool2` with Pydantic parameter models for type safety [sdks/kimi-sdk/README.md:143-158]().
2. **Initialize Toolset**: Use `SimpleToolset` to register the tools [sdks/kimi-sdk/README.md:167-168]().
3. **Loop Execution**:
   * Call `step()` with the chat provider, system prompt, toolset, and current history [sdks/kimi-sdk/README.md:174-179]().
   * The `StepResult` contains the `Message` generated by the model [packages/kosong/src/kosong/__init__.py:186-192]().
   * Await `result.tool_results()` to execute tool calls and obtain outputs [sdks/kimi-sdk/README.md:181-181]().
   * Append the assistant message and the tool results (as `role="tool"` messages) back to history for the next iteration [sdks/kimi-sdk/src/kimi_sdk/__init__.py:47-59]().

### Testing with Echo Providers

For testing agent logic without hitting real APIs, the underlying `kosong` layer provides `EchoChatProvider` and `ScriptedEchoChatProvider` [packages/kosong/src/kosong/chat_provider/echo/echo.py:25-60](), [packages/kosong/src/kosong/chat_provider/echo/scripted_echo.py:27-37](). These allow developers to simulate LLM responses using a small DSL to define text, thinking parts, and tool calls.

Sources: [sdks/kimi-sdk/src/kimi_sdk/__init__.py:11-68](), [packages/kosong/src/kosong/chat_provider/echo/echo.py:25-60](), [packages/kosong/src/kosong/chat_provider/echo/scripted_echo.py:27-37]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/.pre-commit-config.yaml](docs/.pre-commit-config.yaml)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/.vitepress/theme/EvolutionBanner.vue](docs/.vitepress/theme/EvolutionBanner.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/bun.lock](docs/bun.lock)
- [docs/en/guides/getting-started.md](docs/en/guides/getting-started.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/package.json](docs/package.json)
- [docs/zh/guides/getting-started.md](docs/zh/guides/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This page details the structure, configuration, and workflows for the Kimi Code CLI documentation site, which is built using VitePress. It covers the directory layout, localization for English and Chinese, the VitePress configuration and theme components, and the processes for generating and translating documentation.

## VitePress Configuration

The documentation site is configured via `docs/.vitepress/config.ts` [docs/.vitepress/config.ts:1-197](). This file defines the site's title, description, base URL, and most importantly, the navigation and sidebar structures for both English (`en`) and Chinese (`zh`) locales.

The `defineConfig` function from VitePress is used, wrapped by `withMermaid` to enable Mermaid diagram rendering and `llmstxt` for LLM-related functionalities [docs/.vitepress/config.ts:12]().

### Base URL Configuration

The `base` URL for the site is dynamically determined from the `VITEPRESS_BASE` environment variable. This allows for flexible deployment, ensuring the documentation works correctly whether hosted at the root or a subpath [docs/.vitepress/config.ts:5-10]().

### Localization

The documentation supports two locales: English (`en-US`) and Simplified Chinese (`zh-CN`) [docs/.vitepress/config.ts:17-100](). Each locale has its own `label`, `lang`, `link`, `title`, and `description`.

The `themeConfig` object within each locale defines the `nav` (top navigation bar) and `sidebar` (left-hand navigation) for that specific language. The `activeMatch` property in navigation items ensures the correct item is highlighted based on the current URL path [docs/.vitepress/config.ts:24-32, docs/.vitepress/config.ts:108-115]().

#### Sidebar Structure

The sidebar is organized into logical sections such as "Guides", "Customization", "Configuration", and "Reference". Each section contains a list of items, with their `text` and `link` pointing to the respective Markdown files. The paths are mirrored across `en/` and `zh/` directories [docs/.vitepress/config.ts:33-98, docs/.vitepress/config.ts:116-159]().

Title: "VitePress Configuration Flow"
```mermaid
graph TD
    ConfigTS["docs/.vitepress/config.ts"] --> CheckEnv{"process.env.VITEPRESS_BASE"}
    CheckEnv -- "Yes" --> CalcBase["Calculate base URL"]
    CheckEnv -- "No" --> DefaultBase["Set base to /"]
    CalcBase --> DefineConf["defineConfig"]
    DefaultBase --> DefineConf
    DefineConf --> MermaidWrap["withMermaid(defineConfig)"]
    MermaidWrap --> LlmsWrap["llmstxt(withMermaid(defineConfig))"]
    LlmsWrap --> SiteConfig["Site Configuration Object"]
    SiteConfig --> LocalesZh["locales.zh"]
    SiteConfig --> LocalesEn["locales.en"]
    LocalesZh --> ZhNav["zh.themeConfig.nav"]
    LocalesZh --> ZhSidebar["zh.themeConfig.sidebar"]
    LocalesEn --> EnNav["en.themeConfig.nav"]
    LocalesEn --> EnSidebar["en.themeConfig.sidebar"]
```
Sources: `docs/.vitepress/config.ts`

## Custom Theme and Evolution Banner

The site customizes the default VitePress theme via `docs/.vitepress/theme/index.ts` and `docs/.vitepress/theme/EvolutionBanner.vue`.

### Theme Extension

`docs/.vitepress/theme/index.ts` extends `DefaultTheme` to inject custom layout components [docs/.vitepress/theme/index.ts:1-13](). Specifically, it overrides the `Layout` slot to add an `EvolutionBanner` component at the top of the page (`layout-top`) [docs/.vitepress/theme/index.ts:8-12]().

### Evolution Banner Component

`docs/.vitepress/theme/EvolutionBanner.vue` implements a notification banner informing users that Kimi CLI has been archived and guiding them to migrate to Kimi Code CLI [docs/.vitepress/theme/EvolutionBanner.vue:1-79]().
- **State Persistence**: It uses `localStorage` with key `kimi-cli-archived-banner-dismissed` to remember if the user has dismissed the banner [docs/.vitepress/theme/EvolutionBanner.vue:6]().
- **Dynamic Localization**: It detects the current language via VitePress's `useData().lang` and displays bilingual messaging and links pointing to the appropriate migration guide [docs/.vitepress/theme/EvolutionBanner.vue:9-57]().
- **CSS Variable Integration**: It toggles the `has-evolution-banner` class on `document.documentElement` which adjusts VitePress layout offsets (`--vp-layout-top-height: 36px`) [docs/.vitepress/theme/EvolutionBanner.vue:14-17, docs/.vitepress/theme/style.css:17-19]().

Sources: `docs/.vitepress/theme/index.ts`, `docs/.vitepress/theme/EvolutionBanner.vue`, `docs/.vitepress/theme/style.css`

## Documentation Layout and Content

The documentation content resides in the `docs/` directory.

### Directory Structure

- `docs/en/`: Contains all English documentation pages.
- `docs/zh/`: Contains all Simplified Chinese documentation pages.
- `docs/.vitepress/`: Contains VitePress configuration files and theme-related assets.

The file paths and filenames are mirrored between the `en/` and `zh/` locales to maintain consistency [docs/AGENTS.md:6]().

### Content Authoring Guidelines

The `docs/AGENTS.md` file provides comprehensive guidelines for authoring documentation, including structure, source of truth, authoring workflow, naming conventions, and writing style [docs/AGENTS.md:1-190]().

#### Source of Truth

- **Changelog**: The English changelog (`docs/en/release-notes/changelog.md`) is the primary source and is automatically synced from the root `CHANGELOG.md` [docs/AGENTS.md:19-20](). The Chinese changelog is translated from the English version.
- **Other Pages**: For all other documentation pages, the Chinese version (`docs/zh/`) is considered the source of truth. English translations are based on the Chinese content [docs/AGENTS.md:21-22](). This implies that English versions of non-changelog pages might be auto-generated by AI agents [docs/AGENTS.md:23]().

#### Naming and Wording Conventions

- Filenames are `kebab-case` and consistent across locales [docs/AGENTS.md:31]().
- H1 titles and navigation/sidebar labels should not be changed [docs/AGENTS.md:38]().
- English H2+ headings use sentence case, with "Wire" treated as a proper noun [docs/AGENTS.md:39]().
- Chinese H2+ headings keep English words in sentence case and preserve proper nouns [docs/AGENTS.md:40]().
- Specific term mappings are provided for consistency between Chinese and English, including proper noun handling (e.g., `Agent` in Chinese is a proper noun, but `agent` in English is not) [docs/AGENTS.md:47-84]().
- Inline code (`backticks`) is used for flags, commands, file paths, code identifiers, and tool names [docs/AGENTS.md:34-35, docs/AGENTS.md:45]().

#### Typography and Writing Style

- **Spacing**: A space is required between Chinese characters and English words, numbers, inline code, or links, except before full-width punctuation [docs/AGENTS.md:94-100]().
- **Punctuation**: Full-width punctuation is used in Chinese text [docs/AGENTS.md:101]().
- **Code Blocks**: Fenced code blocks must specify their language (e.g., ` ```sh `, ` ```toml `) [docs/AGENTS.md:102]().
- **Callouts**: Short, category-based titles are used for callout blocks (e.g., `::: tip 提示`) [docs/AGENTS.md:103-109]().
- **Writing Style**: Emphasizes natural narrative, avoiding fragmentation, and progressive depth of information [docs/AGENTS.md:117-121]().

Sources: `docs/AGENTS.md`

## Documentation Generation and Translation Workflows

The documentation site uses `npm` scripts defined in `docs/package.json` for common automation tasks [docs/package.json:5-10]().

### Package Scripts

- `sync`: Executes `scripts/sync-changelog.mjs` to synchronize the English changelog [docs/package.json:6]().
- `dev`: Runs `sync` and then starts the VitePress development server via `vitepress dev` [docs/package.json:7]().
- `build`: Runs `sync` and then builds the static VitePress site via `vitepress build` [docs/package.json:8]().
- `preview`: Previews the built static site via `vitepress preview` [docs/package.json:9]().

Title: "Documentation Workflow"
```mermaid
graph TD
    RootChangelog["Root CHANGELOG.md"] --> SyncScript["scripts/sync-changelog.mjs"]
    SyncScript --> EnChangelog["docs/en/release-notes/changelog.md"]
    EnChangelog --> TranslateZh["Translate to docs/zh/release-notes/changelog.md"]

    AuthContent["Author new content"] --> EditZh["Edit docs/zh/page.md"]
    EditZh --> TranslateEn["Translate to docs/en/page.md"]
    TranslateEn -- "Optional AI-generated" --> ReviewEn["Review docs/en/page.md"]

    ConfigTs["docs/.vitepress/config.ts"] --> UpdateNav["Update nav/sidebar for new pages"]
    UpdateNav --> EditZh
    UpdateNav --> TranslateEn

    VitePressBuild["VitePress Build"] --> StaticAssets["Static HTML/CSS/JS"]
    StaticAssets --> Deployment["Deployment"]
```
Sources: `docs/AGENTS.md`, `docs/package.json`

## Dependencies and Plugins

The `docs/package.json` and `docs/bun.lock` files list the dependencies for the documentation site [docs/package.json:1-18]().

Key dependencies include:
- `vitepress`: The static site generator [docs/package.json:12]().
- `mermaid`: For rendering Mermaid diagrams [docs/package.json:15]().
- `vitepress-plugin-llms`: A custom VitePress plugin for LLM-specific features [docs/package.json:16]().
- `vitepress-plugin-mermaid`: Integrates Mermaid with VitePress [docs/package.json:17]().

These plugins are initialized in `docs/.vitepress/config.ts` [docs/.vitepress/config.ts:2-3, docs/.vitepress/config.ts:12]().

Sources: `docs/package.json`, `docs/bun.lock`, `docs/.vitepress/config.ts`

## Git Ignore and Pre-commit Hooks

The `docs/.gitignore` file specifies files and directories to be ignored by Git, primarily build artifacts and node modules [docs/.gitignore:1-3]().

The `docs/.pre-commit-config.yaml` explicitly disables pre-commit hooks for the documentation directory by setting `orphan: true` and providing an empty `repos` list [docs/.pre-commit-config.yaml:1-4](). This indicates that changes within the `docs/` directory do not trigger the main project's pre-commit checks.

Sources: `docs/.gitignore`, `docs/.pre-commit-config.yaml`

---

# Page: Web and Vis Frontends

# Web and Vis Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/components/ai-elements/context.tsx](web/src/components/ai-elements/context.tsx)
- [web/src/features/chat/chat-workspace-container.tsx](web/src/features/chat/chat-workspace-container.tsx)
- [web/src/features/chat/chat.tsx](web/src/features/chat/chat.tsx)
- [web/src/features/chat/components/activity-status-indicator.tsx](web/src/features/chat/components/activity-status-indicator.tsx)
- [web/src/features/chat/components/chat-conversation.tsx](web/src/features/chat/components/chat-conversation.tsx)
- [web/src/features/chat/components/chat-prompt-composer.tsx](web/src/features/chat/components/chat-prompt-composer.tsx)
- [web/src/features/chat/components/prompt-toolbar/index.tsx](web/src/features/chat/components/prompt-toolbar/index.tsx)
- [web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx](web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx)

</details>



This page provides a high-level technical overview of the browser-based frontends (`web/` and `vis/`) and their corresponding Python backends within the Kimi CLI codebase. These frontends offer rich graphical user interfaces for interacting directly with the Kimi agent, monitoring its execution, and inspecting session traces.

---

## Web UI Session Management

The Web UI's chat experience relies on real-time session management centered around the `useSessionStream` React hook. This hook establishes and maintains the WebSocket transport layer for the Wire Protocol, enabling bidirectional communication between the browser client and the FastAPI backend.

The hook handles the transformation of raw Wire events into `LiveMessage` structures [web/src/features/chat/chat.tsx:39](), updates application states like chat status, token usage, and context metrics [web/src/features/chat/chat.tsx:37-57](), and integrates with session lifecycle APIs via `ChatWorkspaceContainer` [web/src/features/chat/chat-workspace-container.tsx:104-129]().

For a detailed explanation of the `useSessionStream` hook architecture, WebSocket transport, `LiveMessage` transformation, and state management, see [Web UI Session Management](#12.1).

Title: "WebSessionStreamArchitecture"
```mermaid
graph TD
    UI["ChatWorkspaceContainer [web/src/features/chat/chat-workspace-container.tsx]"]
    Hook["useSessionStream [web/src/hooks/useSessionStream.ts]"]
    WS["WebSocket Transport"]
    Backend["FastAPI Backend Worker"]

    UI -->|"Calls"| Hook
    Hook -->|"Opens"| WS
    WS -->|"Wire Events"| Backend
    Backend -->|"Stream Messages"| WS
    WS -->|"Transforms to LiveMessage"| Hook
```
Sources: [web/src/features/chat/chat.tsx:37-57](), [web/src/features/chat/chat-workspace-container.tsx:104-129]()

---

## Web UI Component Architecture

The Web UI is structured around a hierarchy of modular React components. The root chat view is orchestrated by `ChatWorkspace` [web/src/features/chat/chat.tsx:99-127](), which is wrapped by `ChatWorkspaceContainer` to isolate high-frequency state updates [web/src/features/chat/chat-workspace-container.tsx:1-12]() and prevent unnecessary re-renders of the sidebar.

Key component modules include:
- **`ChatWorkspace`**: Coordinates main chat layout, dialog overlays, and header statuses [web/src/features/chat/chat.tsx:99-127]().
- **`ChatConversation`**: Renders virtualized message lists and handles scroll behavior [web/src/features/chat/components/chat-conversation.tsx:43-56]().
- **`ChatPromptComposer`**: Manages prompt input, media attachments, file mentions, and slash commands [web/src/features/chat/components/chat-prompt-composer.tsx:74-95]().
- **`PromptToolbar`**: Displays real-time activity indicators [web/src/features/chat/components/activity-status-indicator.tsx:46-53](), Git diff stats [web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx:21-24](), queue status, and context utilization [web/src/components/ai-elements/context.tsx:58-91]().
- **Dialogs**: Manages interactive tool approvals (`ApprovalDialog`) and user queries (`QuestionDialog`) [web/src/features/chat/chat.tsx:24-25]().

For a detailed breakdown of the component hierarchy, see [Web UI Component Architecture](#12.2).

Title: "WebUIComponentHierarchy"
```mermaid
graph TD
    Container["ChatWorkspaceContainer [web/src/features/chat/chat-workspace-container.tsx]"]
    Workspace["ChatWorkspace [web/src/features/chat/chat.tsx]"]
    Conversation["ChatConversation [web/src/features/chat/components/chat-conversation.tsx]"]
    Composer["ChatPromptComposer [web/src/features/chat/components/chat-prompt-composer.tsx]"]
    Toolbar["PromptToolbar [web/src/features/chat/components/prompt-toolbar/index.tsx]"]

    Container -->|"Renders"| Workspace
    Workspace -->|"Contains"| Conversation
    Workspace -->|"Contains"| Composer
    Composer -->|"Contains"| Toolbar
```
Sources: [web/src/features/chat/chat.tsx:24-25](), [web/src/features/chat/chat.tsx:99-127](), [web/src/features/chat/chat-workspace-container.tsx:1-12](), [web/src/features/chat/components/chat-conversation.tsx:43-56](), [web/src/features/chat/components/chat-prompt-composer.tsx:74-95](), [web/src/features/chat/components/prompt-toolbar/index.tsx:38-48](), [web/src/features/chat/components/activity-status-indicator.tsx:46-53]()

---

## Web Backend and Worker Processes

The Web UI is powered by a FastAPI backend application that serves REST endpoints, handles static assets, and coordinates execution worker processes spawned via the `kimi web` CLI command.

Key architectural aspects include:
- **FastAPI Web App**: Exposes REST and WebSocket endpoints for session management, file uploads, and configuration [src/kimi_cli/web/app.py]().
- **Configuration & Open-In APIs**: Manages dynamic preferences and external editor integrations [src/kimi_cli/web/api/config.py](), [src/kimi_cli/web/api/open_in.py]().
- **Session Runner Workers**: Asynchronously runs agent loop instances using the `kimi __web-worker` internal command to keep the server responsive.

For an in-depth look at the backend routes and worker models, see [Web Backend and Worker Processes](#12.3).

Sources: [src/kimi_cli/web/app.py](), [src/kimi_cli/web/api/config.py](), [src/kimi_cli/web/api/open_in.py]()

---

## Vis - Agent Tracing Visualizer

The `vis/` frontend provides a dedicated Agent Tracing Visualizer dashboard for inspecting historical session traces and debugging agent decision-making. Launched via `kimi vis`, it communicates with a FastAPI backend located under `src/kimi_cli/vis`.

Key features include:
- **Wire Event Timeline**: Chronological browsing of protocol messages and tool executions [docs/en/reference/kimi-vis.md:49-51]().
- **Context Viewer**: Inspection of active session context stacks and prompt parameters [docs/en/reference/kimi-vis.md:53-54]().
- **Session Explorer**: Directory scanning and trace navigation [docs/en/reference/kimi-vis.md:56-62]().
- **Export/Import Utilities**: Packaging and restoring session state archives [docs/en/reference/kimi-vis.md:65-75]().

Title: "VisFrontendBackendInteraction"
```mermaid
graph TD
    User["User (Browser)"]
    VisFrontend["vis/ Frontend [vis/src/App.tsx]"]
    VisBackend["src/kimi_cli/vis/app.py"]
    SessionsAPI["src/kimi_cli/vis/api/sessions.py"]
    KimiShareDir["~/.kimi/ (Session Data)"]

    User -- "Accesses" --> VisFrontend
    VisFrontend -- "HTTP Requests" --> VisBackend
    VisBackend -- "Includes" --> SessionsAPI
    SessionsAPI -- "Calls _scan_session_dir()" --> KimiShareDir
    SessionsAPI -- "Parses wire via parse_wire_file_line()" --> KimiShareDir
```
Sources: [docs/en/reference/kimi-vis.md:1-79](), [src/kimi_cli/vis/api/sessions.py:1-687](), [src/kimi_cli/vis/app.py](), [vis/src/App.tsx]()

For a comprehensive guide, see [Vis - Agent Tracing Visualizer](#12.4).

---

# Page: Web UI Session Management

# Web UI Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/kimi-info.md](docs/en/reference/kimi-info.md)
- [docs/en/reference/kimi-web.md](docs/en/reference/kimi-web.md)
- [docs/zh/reference/kimi-info.md](docs/zh/reference/kimi-info.md)
- [docs/zh/reference/kimi-web.md](docs/zh/reference/kimi-web.md)
- [src/kimi_cli/web/api/sessions.py](src/kimi_cli/web/api/sessions.py)
- [src/kimi_cli/web/app.py](src/kimi_cli/web/app.py)
- [src/kimi_cli/web/models.py](src/kimi_cli/web/models.py)
- [tests/web/test_sessions_api.py](tests/web/test_sessions_api.py)
- [web/src/App.tsx](web/src/App.tsx)
- [web/src/features/sessions/sessions.tsx](web/src/features/sessions/sessions.tsx)
- [web/src/hooks/useSessionStream.ts](web/src/hooks/useSessionStream.ts)
- [web/src/hooks/useSessions.ts](web/src/hooks/useSessions.ts)
- [web/src/hooks/wireTypes.ts](web/src/hooks/wireTypes.ts)

</details>



## Purpose and Scope

This document describes how the Web UI manages active session connections, WebSocket streams, and state synchronization between the React frontend and the FastAPI backend. It covers the `useSessionStream` hook architecture [web/src/hooks/useSessionStream.ts:1-108](), WebSocket transport using JSON-RPC 2.0, `LiveMessage` transformation, sessions API endpoints [src/kimi_cli/web/api/sessions.py:56-57](), and state management.

For information about session CRUD operations, see [Session and Context Management](7.1.). For details on wire protocol event types, see [Wire Communication Protocol](3.4.). For the backend process management runner, see `KimiCLIRunner` in [src/kimi_cli/web/runner/process.py:1-50]().

Sources: [web/src/hooks/useSessionStream.ts:1-108](), [src/kimi_cli/web/runner/process.py:1-50](), [src/kimi_cli/web/api/sessions.py:56-57]()

## Architecture Overview

The Web UI session management system consists of three primary layers: the React hook layer (`useSessionStream`), the FastAPI backend session runner (`KimiCLIRunner`), and the WebSocket transport executing the Wire protocol over JSON-RPC 2.0.

Title: "Web UI Session Architecture"
```mermaid
graph TB
    subgraph "React Frontend (Browser)"
        App["App.tsx"]
        Container["ChatWorkspaceContainer"]
        Hook["useSessionStream"]
    end
    
    subgraph "WebSocket Transport Layer"
        WS["WebSocketConnection"]
        HistoryReplay["_read_wire_lines"]
    end
    
    subgraph "FastAPI Backend (Server)"
        StreamEndpoint["sessions_router"]
        Runner["KimiCLIRunner"]
        WorkerSubprocess["KimiCLISessionProcess"]
    end
    
    subgraph "Session State Files (Disk)"
        WireFile["wire.jsonl"]
        ContextFile["context.jsonl"]
        StateFile["state.json"]
    end
    
    App -->|"selectedSessionId"| Container
    Container -->|"useSessionStream()"| Hook
    Hook -->|"wsRef"| WS
    
    WS -->|"GET /api/sessions/{id}/stream"| StreamEndpoint
    StreamEndpoint -->|"runner.get_session()"| Runner
    Runner --> WorkerSubprocess
    
    WorkerSubprocess --> WireFile
    WorkerSubprocess --> ContextFile
    WorkerSubprocess --> StateFile
```

Sources: [web/src/hooks/useSessionStream.ts:1-108](), [src/kimi_cli/web/api/sessions.py:194-220](), [src/kimi_cli/web/app.py:157-160]()

### Key Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `useSessionStream` | [web/src/hooks/useSessionStream.ts]() | WebSocket lifecycle, message parsing, state accumulation, and identity guarding [web/src/hooks/useSessionStream.ts:8-17](). |
| `ChatWorkspaceContainer` | [web/src/features/chat/chat-workspace-container.tsx]() | Presentational component rendering message timelines and activity indicators. |
| `KimiCLIRunner` | [src/kimi_cli/web/runner/process.py]() | Manages active `KimiCLISessionProcess` instances [src/kimi_cli/web/app.py:157-158](). |
| `sessions_router` | [src/kimi_cli/web/api/sessions.py]() | FastAPI APIRouter handling session management and WebSocket connections [src/kimi_cli/web/api/sessions.py:56-56](). |
| `JointSession` | [src/kimi_cli/web/store/sessions.py]() | Combined model bridging `KimiCLISession` and Web API `Session` [src/kimi_cli/web/store/sessions.py:40-45](). |

Sources: [web/src/hooks/useSessionStream.ts:9-38](), [src/kimi_cli/web/api/sessions.py:56-56](), [src/kimi_cli/web/store/sessions.py:40-45](), [src/kimi_cli/web/app.py:157-158]()

## WebSocket Connection Lifecycle

The `useSessionStream` hook maintains a single active WebSocket connection for the selected `sessionId` [web/src/hooks/useSessionStream.ts:10-15](). Connection lifecycles are governed by `useLayoutEffect` to achieve atomic session switching and prevent visual rendering flickers [web/src/hooks/useSessionStream.ts:54-55]().

### Connection States

Title: "WebSocket Connection State Machine"
```mermaid
stateDiagram-v2
    [*] --> Disconnected: sessionId_null
    Disconnected --> Connecting: sessionId_set
    Connecting --> Connected: onopen
    Connecting --> Error: onerror
    Connected --> Replaying: history_complete_false
    Replaying --> Ready: history_complete_true
    Ready --> Streaming: TurnBegin_event
    Streaming --> Ready: TurnEnd_event
    Ready --> Disconnected: sessionId_null
    Streaming --> Disconnected: sessionId_null
    Error --> Disconnected: timeout
    Error --> Connecting: reconnect_attempt
    Connected --> Disconnected: session_switch
```

Sources: [web/src/hooks/useSessionStream.ts:109-167]()

### Identity Guards

The hook uses a two-layer safety mechanism to prevent cross-session state contamination caused by asynchronous WebSocket callbacks:
1.  **`useLayoutEffect([sessionId])` Cleanup**: Unmounts and tears down prior connections and local state references synchronously before paint [web/src/hooks/useSessionStream.ts:54-55]().
2.  **Identity Guards**: Every callback executes `if (wsRef.current !== ws) return;` to ensure stale sockets cannot mutate active React states [web/src/hooks/useSessionStream.ts:56-59]().

Sources: [web/src/hooks/useSessionStream.ts:40-60]()

## Message Processing Pipeline

The `useSessionStream` hook acts as a transport-and-reducer pipeline, converting JSON-RPC event streams into append-only timelines of `LiveMessage` objects [web/src/hooks/useSessionStream.ts:9-11]().

Title: "Data Flow from Wire to UI"
```mermaid
graph LR
    subgraph "WebSocket Transport"
        WSMessage["WebSocket.onmessage"]
    end
    
    subgraph "Deserialization"
        JSONParse["JSON.parse"]
        ExtractEvent["extractEvent"]
    end
    
    subgraph "Event Dispatch"
        ProcessEvent["processEvent"]
    end
    
    subgraph "State Accumulation"
        TurnBegin["TurnBegin"]
        ContentPart["ContentPart"]
        ToolCall["ToolCall"]
        ToolResult["ToolResult"]
    end
    
    subgraph "React State"
        SetMessages["setMessages"]
        MessagesArray["LiveMessage[]"]
    end
    
    WSMessage --> JSONParse
    JSONParse --> ExtractEvent
    ExtractEvent --> ProcessEvent
    
    ProcessEvent --> TurnBegin
    ProcessEvent --> ContentPart
    ProcessEvent --> ToolCall
    ProcessEvent --> ToolResult
    
    TurnBegin --> SetMessages
    ContentPart --> SetMessages
    ToolCall --> SetMessages
    ToolResult --> SetMessages
    
    SetMessages --> MessagesArray
```

Sources: [web/src/hooks/useSessionStream.ts:19-38](), [web/src/hooks/wireTypes.ts:136-136]()

### Event Handlers and State Updates

Streaming buffers (such as thoughts, text chunks, and tool arguments) are maintained in mutable `refs` rather than direct state to bypass React batching overhead during high-frequency token streams [web/src/hooks/useSessionStream.ts:35-37]().

| Event Type | Logic Description | Code Pointer |
| :--- | :--- | :--- |
| `TurnBegin` | Appends a new user message to the `messages` timeline. | [web/src/hooks/useSessionStream.ts:38-43]() |
| `ContentPart` | Accumulates `think` or `text` chunks into streaming buffers; updates the active assistant message. | [web/src/hooks/useSessionStream.ts:69-80]() |
| `ToolCall` | Initializes a tool execution state and inserts a placeholder tool message. | [web/src/hooks/useSessionStream.ts:82-93]() |
| `ToolResult` | Updates the message with execution output and error status, invoking `handleToolResult`. | [web/src/hooks/useSessionStream.ts:113-130]() |
| `StatusUpdate` | Updates `context_usage`, `token_usage`, and `plan_mode` states. | [web/src/hooks/useSessionStream.ts:139-147]() |
| `SubagentEvent` | Dispatches nested events from subagents to specialized subagent handlers. | [web/src/hooks/useSessionStream.ts:241-249]() |

Sources: [web/src/hooks/useSessionStream.ts:35-37](), [web/src/hooks/wireTypes.ts:38-249]()

## Session State Synchronization

### History Replay

Upon establishing a WebSocket connection, the backend replays historical events from `wire.jsonl` via `_read_wire_lines` [src/kimi_cli/web/api/sessions.py:194-220](). The server transmits a completion marker using `send_history_complete` [src/kimi_cli/web/runner/messages.py:37-38](), instructing the frontend to restore chat history and re-enable auto-scrolling.

Sources: [src/kimi_cli/web/api/sessions.py:194-220](), [src/kimi_cli/web/runner/messages.py:37-38]()

### Activity Status Derivation

The UI derives activity indicators (such as processing state or pending approvals) directly from stream statuses and active message flags [web/src/hooks/useSessionStream.ts:15-16](), [web/src/App.tsx:103-104]().

Sources: [web/src/hooks/useSessionStream.ts:15-16](), [web/src/App.tsx:103-104]()

## Sessions API

The backend exposes a REST API via `sessions_router` prefixed at `/api/sessions` [src/kimi_cli/web/api/sessions.py:56-56](). The frontend interacts with these routes through the `useSessions` hook [web/src/hooks/useSessions.ts:137-188]().

Title: "Sessions API Endpoints"
```mermaid
graph TD
    subgraph "FastAPI Backend"
        API["sessions_router /api/sessions"]
        API_ID["/api/sessions/{session_id}"]
        API_ID_STREAM["/api/sessions/{session_id}/stream"]
        API_ID_FILES["/api/sessions/{session_id}/files"]
        API_ID_GENERATE_TITLE["generate_session_title"]
        API_WORK_DIRS["work_dirs_router /api/work-dirs"]
    end

    subgraph "Frontend Hook"
        ListSessions["listSessionsApiSessionsGet"]
        CreateSession["createSession"]
        DeleteSession["deleteSession"]
        UploadFile["uploadSessionFile"]
        GenerateTitle["generateTitle"]
        FetchWorkDirs["fetchWorkDirs"]
    end

    ListSessions --> API
    CreateSession --> API
    DeleteSession --> API_ID
    UploadFile --> API_ID_FILES
    GenerateTitle --> API_ID_GENERATE_TITLE
    FetchWorkDirs --> API_WORK_DIRS
```

Sources: [src/kimi_cli/web/api/sessions.py:56-57](), [web/src/hooks/useSessions.ts:167-188]()

### Session Management Operations

The `useSessions` hook provides functions wrapping the backend routes:
-   **`refreshSessions()`**: Fetches a paginated list of sessions from `listSessionsApiSessionsGet` [web/src/hooks/useSessions.ts:161-188]().
-   **`createSession(workDir, createDir)`**: Initializes a new session workspace [web/src/hooks/useSessions.ts:300-336]().
-   **`deleteSession(sessionId)`**: Removes a session [web/src/hooks/useSessions.ts:338-357]().
-   **`renameSession(sessionId, title)`**: Updates session titles [web/src/hooks/useSessions.ts:500-519]().
-   **`generateTitle(sessionId)`**: Invokes LLM title generation bounded by `SESSION_TITLE_MAX_COMPLETION_TOKENS` [src/kimi_cli/web/api/sessions.py:62-118](), [tests/web/test_sessions_api.py:178-178]().

Sources: [web/src/hooks/useSessions.ts:161-560](), [src/kimi_cli/web/api/sessions.py:62-118](), [tests/web/test_sessions_api.py:178-178]()

### File Operations and Security

File management features (`uploadSessionFile`, `listSessionDirectory`, `getSessionFile`) are subject to strict validation rules including `MAX_UPLOAD_SIZE`, `SENSITIVE_PATH_PARTS`, and `SENSITIVE_PATH_EXTENSIONS` [src/kimi_cli/web/api/sessions.py:60-90](). The function `_ensure_public_file_access_allowed` enforces path depth and access restrictions [src/kimi_cli/web/api/sessions.py:173-192]().

Sources: [web/src/hooks/useSessions.ts:400-476](), [src/kimi_cli/web/api/sessions.py:60-192]()

## Error Handling and Connection Safety

The hook implements exponential backoff strategies for abnormal WebSocket closures. A watchdog timer monitors stream connectivity, forcing reconnection when heartbeat timeouts or unresponsive states occur [web/src/hooks/useSessionStream.ts:1-100]().

Sources: [web/src/hooks/useSessionStream.ts:1-100]()

---

# Page: Web UI Component Architecture

# Web UI Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/cli/web.py](src/kimi_cli/cli/web.py)
- [src/kimi_cli/web/api/config.py](src/kimi_cli/web/api/config.py)
- [src/kimi_cli/web/api/open_in.py](src/kimi_cli/web/api/open_in.py)
- [src/kimi_cli/web/auth.py](src/kimi_cli/web/auth.py)
- [web/src/components/ai-elements/context.tsx](web/src/components/ai-elements/context.tsx)
- [web/src/components/ai-elements/message.tsx](web/src/components/ai-elements/message.tsx)
- [web/src/components/ai-elements/prompt-input.tsx](web/src/components/ai-elements/prompt-input.tsx)
- [web/src/components/ai-elements/reasoning.tsx](web/src/components/ai-elements/reasoning.tsx)
- [web/src/components/ai-elements/streamdown.tsx](web/src/components/ai-elements/streamdown.tsx)
- [web/src/features/chat/chat-workspace-container.tsx](web/src/features/chat/chat-workspace-container.tsx)
- [web/src/features/chat/chat.tsx](web/src/features/chat/chat.tsx)
- [web/src/features/chat/components/activity-status-indicator.tsx](web/src/features/chat/components/activity-status-indicator.tsx)
- [web/src/features/chat/components/approval-dialog.tsx](web/src/features/chat/components/approval-dialog.tsx)
- [web/src/features/chat/components/assistant-message.tsx](web/src/features/chat/components/assistant-message.tsx)
- [web/src/features/chat/components/chat-conversation.tsx](web/src/features/chat/components/chat-conversation.tsx)
- [web/src/features/chat/components/chat-prompt-composer.tsx](web/src/features/chat/components/chat-prompt-composer.tsx)
- [web/src/features/chat/components/chat-workspace-header.tsx](web/src/features/chat/components/chat-workspace-header.tsx)
- [web/src/features/chat/components/open-in-menu.tsx](web/src/features/chat/components/open-in-menu.tsx)
- [web/src/features/chat/components/prompt-toolbar/index.tsx](web/src/features/chat/components/prompt-toolbar/index.tsx)
- [web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx](web/src/features/chat/components/prompt-toolbar/toolbar-changes.tsx)
- [web/src/features/chat/components/session-files-panel.tsx](web/src/features/chat/components/session-files-panel.tsx)
- [web/src/features/chat/components/virtualized-message-list.tsx](web/src/features/chat/components/virtualized-message-list.tsx)
- [web/src/features/sessions/create-session-dialog.tsx](web/src/features/sessions/create-session-dialog.tsx)
- [web/src/features/tool/components/display-content.tsx](web/src/features/tool/components/display-content.tsx)
- [web/src/hooks/types.ts](web/src/hooks/types.ts)
- [web/src/hooks/useGitDiffStats.ts](web/src/hooks/useGitDiffStats.ts)

</details>



This document covers the React component structure, UI composition patterns, and data flow mechanisms used in the Kimi CLI Web UI. It focuses on component organization, props flow, presentation logic for the core chat workspace, interactive dialogs, and workspace tooling. For WebSocket connection management and stream processing, see [Web UI Session Management](#12.1).

## Component Hierarchy and Code Mapping

The Web UI is organized as a multi-tier component hierarchy separating network stream subscription, state orchestration, and presentation components. 

```mermaid
graph TB
    subgraph "Natural Language Space"
        App["Application Root"]
        Container["Session Stream Container"]
        Workspace["Chat Workspace Panel"]
        Header["Workspace Header & Controls"]
        Conversation["Message Conversation Timeline"]
        Composer["Prompt Input & Composer"]
    end

    subgraph "Code Entity Space"
        AppNode["App"]
        ContainerNode["ChatWorkspaceContainer<br/>web/src/features/chat/chat-workspace-container.tsx:58"]
        WorkspaceNode["ChatWorkspaceComponent<br/>web/src/features/chat/chat.tsx:99"]
        HeaderNode["ChatWorkspaceHeader<br/>web/src/features/chat/components/chat-workspace-header.tsx:37"]
        ConversationNode["ChatConversation<br/>web/src/features/chat/components/chat-conversation.tsx:43"]
        ComposerNode["ChatPromptComposerComponent<br/>web/src/features/chat/components/chat-prompt-composer.tsx:74"]
    end

    App --> AppNode
    Container --> ContainerNode
    Workspace --> WorkspaceNode
    Header --> HeaderNode
    Conversation --> ConversationNode
    Composer --> ComposerNode

    ContainerNode --> WorkspaceNode
    WorkspaceNode --> HeaderNode
    WorkspaceNode --> ConversationNode
    WorkspaceNode --> ComposerNode
```

Sources: [web/src/features/chat/chat-workspace-container.tsx:58](), [web/src/features/chat/chat.tsx:99](), [web/src/features/chat/components/chat-workspace-header.tsx:37](), [web/src/features/chat/components/chat-conversation.tsx:43](), [web/src/features/chat/components/chat-prompt-composer.tsx:74]()

## Container-Presentational Pattern

The architecture isolates side effects and WebSocket stream handling from rendering logic through a container-presentational split.

### ChatWorkspaceContainer

`ChatWorkspaceContainer` acts as the state orchestration layer between the global application router and the presentation workspace. Defined in `web/src/features/chat/chat-workspace-container.tsx:58` [web/src/features/chat/chat-workspace-container.tsx:58](), it subscribes to session streams and manages message queues.

**Key Responsibilities:**
- **Stream Subscription:** Invokes `useSessionStream` to bind WebSocket messages and connection status [web/src/features/chat/chat-workspace-container.tsx:104]().
- **Queue Management:** Integrates with `useQueueStore` to automatically flush and dispatch queued user prompts when stream status transitions to `ready` [web/src/features/chat/chat-workspace-container.tsx:132-165]().
- **File Uploads:** Implements `uploadFilesToSession` to resolve binary file parts and post them to the server endpoint [web/src/features/chat/chat-workspace-container.tsx:206-234]().
- **Auto-Rename:** Triggers `generateTitle` upon completion of the first conversation turn [web/src/features/chat/chat-workspace-container.tsx:96-102]().

Sources: [web/src/features/chat/chat-workspace-container.tsx:58-234]()

### ChatWorkspace

`ChatWorkspace` (memoized as `ChatWorkspaceComponent`) receives the flattened props and stream state from `ChatWorkspaceContainer` and renders the primary layout shell [web/src/features/chat/chat.tsx:99]().

**Activity Status Derivation:**
It computes real-time activity indicators by passing chat state and message lists to `deriveActivityStatus` [web/src/features/chat/chat.tsx:150-172](). This translates states like `streaming`, `submitted`, or pending tool approvals into descriptions such as "Thinking..." or "Running Bash..." [web/src/features/chat/components/activity-status-indicator.tsx:46-120]().

Sources: [web/src/features/chat/chat.tsx:99-172](), [web/src/features/chat/components/activity-status-indicator.tsx:46-120]()

## Main Chat Components

### ChatConversation & VirtualizedMessageList

`ChatConversation` manages the message viewport and implements keyboard bindings such as `Cmd+F` or `Ctrl+F` to toggle message search [web/src/features/chat/components/chat-conversation.tsx:43-72](). It delegates message rendering to `VirtualizedMessageList` which leverages `react-virtuoso` for high-performance rendering of long message histories [web/src/features/chat/components/virtualized-message-list.tsx:236-240]().

### ChatPromptComposer & PromptToolbar

`ChatPromptComposer` wraps `@ai-elements` `PromptInput` to handle user input, multi-line editing, file attachments, and popup menus [web/src/features/chat/components/chat-prompt-composer.tsx:74-208]().

- **Slash Commands & Mentions:** Integrates `useSlashCommands` and `useFileMentions` for contextual autocompletion triggered by `/` or `@` symbols [web/src/features/chat/components/chat-prompt-composer.tsx:101-142]().
- **PromptToolbar:** Renders status tabs for the message queue, git diff changes via `useGitDiffStats`, and active todo items managed by `useToolEventsStore` [web/src/features/chat/components/prompt-toolbar/index.tsx:38-67]().

Sources: [web/src/features/chat/components/chat-conversation.tsx:43-72](), [web/src/features/chat/components/chat-prompt-composer.tsx:74-208](), [web/src/features/chat/components/prompt-toolbar/index.tsx:38-67]()

## Assistant Message Rendering and Subagent Execution

Assistant messages can take multiple variants depending on the model output and tool execution state. The `AssistantMessage` component acts as a dispatcher for these rendering variants [web/src/features/chat/components/assistant-message.tsx:55-90]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        MsgIn["LiveMessage Variant"]
        TextRenderer["Text & Markdown Streaming"]
        ToolRenderer["Tool Call & Approval Gating"]
        CotRenderer["Chain of Thought Steps"]
    end

    subgraph "Code Entity Space"
        Dispatcher["AssistantMessage<br/>web/src/features/chat/components/assistant-message.tsx:55"]
        TextFn["renderAssistantText<br/>web/src/features/chat/components/assistant-message.tsx:92"]
        ToolFn["renderToolMessage<br/>web/src/features/chat/components/assistant-message.tsx:165"]
        CotFn["renderChainOfThoughtMessage<br/>web/src/features/chat/components/assistant-message.tsx:120"]
    end

    MsgIn --> Dispatcher
    Dispatcher -->|"variant: default/thinking"| TextFn
    Dispatcher -->|"variant: tool"| ToolFn
    Dispatcher -->|"variant: chain-of-thought"| CotFn
```

Sources: [web/src/features/chat/components/assistant-message.tsx:55-90](), [web/src/features/chat/components/assistant-message.tsx:92](), [web/src/features/chat/components/assistant-message.tsx:120](), [web/src/features/chat/components/assistant-message.tsx:165]()

**Message Variants and Rendering Functions:**
- `renderAssistantText`: Renders streamed markdown using `MessageResponse` with real-time markdown parsing [web/src/features/chat/components/assistant-message.tsx:92-117]().
- `renderChainOfThoughtMessage`: Displays multi-step reasoning steps and related sources [web/src/features/chat/components/assistant-message.tsx:120-163]().
- `renderToolMessage`: Renders tool inputs, execution results, and approval prompts (`approval-requested` or `output-denied`) [web/src/features/chat/components/assistant-message.tsx:165-212](). Subagent origin details (`isSubagentOrigin` and `subagentType`) append specific badges to indicate child agent execution [web/src/features/chat/components/assistant-message.tsx:207-211]().

Sources: [web/src/features/chat/components/assistant-message.tsx:55-212]()

## Approval and Question Dialogs

Interactive requests that pause agent execution are managed via modal/dialog components.

### ApprovalDialog

`ApprovalDialog` scans message logs for pending tool approvals where `toolCall.state === "approval-requested"` and `!approval.submitted` [web/src/features/chat/components/approval-dialog.tsx:30-46]().

- **Decision Options:** Supports approving once (`approve`), approving for the entire session (`approve_for_session`), rejecting (`reject`), or rejecting with feedback [web/src/features/chat/components/approval-dialog.tsx:61-83]().
- **Keyboard Shortcuts:** Binds number keys `1`, `2`, `3`, and `4` to quick actions when no input element is actively focused [web/src/features/chat/components/approval-dialog.tsx:104-138]().

### QuestionDialog

Invoked when the agent executes the `AskUserQuestion` tool. When a question is pending, `hasPendingQuestion` replaces or overlays the prompt composer with structured answer inputs [web/src/features/chat/chat.tsx:25](), [web/src/features/chat/chat.tsx:139]().

Sources: [web/src/features/chat/chat.tsx:25](), [web/src/features/chat/chat.tsx:139](), [web/src/features/chat/components/approval-dialog.tsx:30-143]()

## Open In Menu and Workspace Files

### OpenInMenu

The `OpenInMenu` component permits users to launch external applications (such as VS Code, Cursor, Finder, or Terminal) targeting the active session's working directory (`workDir`) [web/src/features/chat/components/open-in-menu.tsx:83-137](). It is integrated directly into the `ChatWorkspaceHeader` [web/src/features/chat/components/chat-workspace-header.tsx:145]().

- **Target Definitions:** Supported applications and backends are defined in `ALL_OPEN_TARGETS` [web/src/features/chat/components/open-in-menu.tsx:32]().
- **Persistence:** Automatically tracks the user's preferred application using `setLastOpenTargetId` and `useLastOpenTargetId` [web/src/features/chat/components/open-in-menu.tsx:34-36]().

### SessionFilesPanel

`SessionFilesPanel` provides a directory tree browser for session-scoped workspace files [web/src/features/chat/components/session-files-panel.tsx:68](). It interacts with `onListSessionDirectory` to fetch directory entries and supports file downloading and path navigation [web/src/features/chat/components/session-files-panel.tsx:99]().

Sources: [web/src/features/chat/components/open-in-menu.tsx:32-137](), [web/src/features/chat/components/chat-workspace-header.tsx:140-147](), [web/src/features/chat/components/session-files-panel.tsx:68-137]()

---

# Page: Web Backend and Worker Processes

# Web Backend and Worker Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kimi_cli/cli/web.py](src/kimi_cli/cli/web.py)
- [src/kimi_cli/web/api/config.py](src/kimi_cli/web/api/config.py)
- [src/kimi_cli/web/api/open_in.py](src/kimi_cli/web/api/open_in.py)
- [src/kimi_cli/web/auth.py](src/kimi_cli/web/auth.py)
- [src/kimi_cli/web/runner/process.py](src/kimi_cli/web/runner/process.py)
- [src/kimi_cli/web/runner/worker.py](src/kimi_cli/web/runner/worker.py)
- [src/kimi_cli/wire/jsonrpc.py](src/kimi_cli/wire/jsonrpc.py)
- [src/kimi_cli/wire/server.py](src/kimi_cli/wire/server.py)
- [tests/core/test_auth_error_handling.py](tests/core/test_auth_error_handling.py)
- [tests/web/test_session_error_recovery.py](tests/web/test_session_error_recovery.py)
- [tests_e2e/test_wire_steer.py](tests_e2e/test_wire_steer.py)
- [web/src/components/ai-elements/prompt-input.tsx](web/src/components/ai-elements/prompt-input.tsx)
- [web/src/features/chat/components/open-in-menu.tsx](web/src/features/chat/components/open-in-menu.tsx)
- [web/src/hooks/useGitDiffStats.ts](web/src/hooks/useGitDiffStats.ts)

</details>



This page documents the architecture of the Kimi CLI web backend, focusing on the FastAPI web application, security and authentication middleware, configuration and "Open In" APIs, the session runner process/worker model, and the internal `kimi __web-worker` command.

## FastAPI Web Application

The Kimi CLI web interface is powered by a FastAPI application configured via the CLI runner command in [src/kimi_cli/cli/web.py:10-80](). This application serves the web UI assets and exposes RESTful APIs and WebSocket endpoints for managing sessions.

### API Endpoints

The FastAPI backend exposes several core routers and route handlers:

*   **`/api/config`**: Manages global configuration snapshots and raw `config.toml` files.
    *   `GET /api/config/` [src/kimi_cli/web/api/config.py:122-125](): Returns a global configuration snapshot via `_build_global_config()` [src/kimi_cli/web/api/config.py:76-105]().
    *   `PATCH /api/config/` [src/kimi_cli/web/api/config.py:128-174](): Updates default models or thinking modes, persists them with `save_config()` [src/kimi_cli/web/api/config.py:152](), and optionally restarts running session workers.
    *   `GET /api/config/toml` and `PUT /api/config/toml` [src/kimi_cli/web/api/config.py:177-192](): Reads and updates raw TOML configuration files.
    Sources: [src/kimi_cli/web/api/config.py:1-192]()

*   **`/api/open-in`**: Facilitates opening local files or directories in host applications (supported on macOS and Windows).
    *   `POST /api/open-in` [src/kimi_cli/web/api/open_in.py:177-197](): Accepts an `OpenInRequest` [src/kimi_cli/web/api/open_in.py:19-24]() containing an application identifier and target path, resolves and validates the path via `_resolve_path()` [src/kimi_cli/web/api/open_in.py:33-49](), and executes platform-specific commands (`_open_in_sync`) [src/kimi_cli/web/api/open_in.py:169-174]().
    Sources: [src/kimi_cli/web/api/open_in.py:1-197]()

*   **Git Diff Stats (`/api/sessions/{session_id}/git-diff`)**: Fetches repository modification stats for the active session workspace [web/src/hooks/useGitDiffStats.ts:55-57]().
    Sources: [web/src/hooks/useGitDiffStats.ts:1-126]()

### Authentication and Middleware

Security and request filtering are enforced by `AuthMiddleware` [src/kimi_cli/web/auth.py:126-178](). It inspects incoming requests, validates bearer tokens using timing-safe comparisons (`verify_token`) [src/kimi_cli/web/auth.py:86-90](), checks allowed CORS origins (`is_origin_allowed`) [src/kimi_cli/web/auth.py:46-72](), and restricts access to local network clients when `lan_only` is active via `is_private_ip()` [src/kimi_cli/web/auth.py:93-107]().

At the LLM layer, `_is_oauth_session()` [src/kimi_cli/wire/server.py:69-80]() detects whether sessions depend on OAuth credentials. Error recovery handling ensures that authentication errors (such as HTTP 401 Unauthorized from providers) present user-friendly re-login prompts rather than raw stack traces [tests/core/test_auth_error_handling.py:1-6]().
Sources: [src/kimi_cli/web/auth.py:126-178](), [src/kimi_cli/wire/server.py:69-80](), [tests/core/test_auth_error_handling.py:1-105]()

## Session Runner Process and Worker Model

Kimi CLI web sessions execute within isolated background worker subprocesses that communicate using JSON-RPC over standard I/O streams (`Wire protocol`).

### `kimi __web-worker` Internal Command

The `kimi __web-worker` command serves as the entry point invoked by `SessionProcess` when spawning session workers [src/kimi_cli/web/runner/process.py:199-201]().

#### Worker Process Lifecycle
1. **Initialization**: `main()` sets the process title to `kimi-code-worker`, normalizes proxy configurations, parses the session UUID argument, and invokes `run_worker(session_id)` [src/kimi_cli/web/runner/worker.py:69-91]().
2. **Session Loading**: `run_worker()` loads the `JointSession` via `load_session_by_id(session_id)` [src/kimi_cli/web/runner/worker.py:28]().
3. **KimiCLI Creation**: A `KimiCLI` instance is created with `ui_mode="wire"` [src/kimi_cli/web/runner/worker.py:54-64]().
4. **Wire Execution**: `kimi_cli.run_wire_stdio()` is executed to start stdio-based JSON-RPC message processing [src/kimi_cli/web/runner/worker.py:66]().

#### Session Process Management (`SessionProcess`)
The `SessionProcess` class [src/kimi_cli/web/runner/process.py:54-76]() inside the FastAPI process container governs worker lifecycles, tracks busy states via `_in_flight_prompt_ids` [src/kimi_cli/web/runner/process.py:81](), maintains status snapshots (`SessionStatus`) [src/kimi_cli/web/runner/process.py:84-92](), and fans out messages to active WebSockets.

Sources: [src/kimi_cli/web/runner/worker.py:25-95](), [src/kimi_cli/web/runner/process.py:54-127](), [src/kimi_cli/wire/server.py:82-154]()

### System-to-Code Architecture Diagram

Title: "Web Backend and Worker Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:FrontendUI"
        Browser["ClientBrowser"]
        PromptInputComp["PromptInputAndOpenInMenu"]
    end

    subgraph "CodeEntitySpace:FastAPIBackend"
        FastAPIApp["FastAPIApp"]
        AuthMiddleware["AuthMiddleware"]
        ConfigAPI["router:/api/config"]
        OpenInAPI["router:/api/open-in"]
        SessionRunner["SessionProcess"]
    end

    subgraph "CodeEntitySpace:WorkerSubprocess"
        WorkerEntry["kimi__web-worker:main"]
        KimiCliInstance["KimiCLI.create"]
        WireServer["WireServer"]
    end

    Browser -->|WebSocketOrHTTP| AuthMiddleware
    AuthMiddleware --> FastAPIApp
    FastAPIApp --> ConfigAPI
    FastAPIApp --> OpenInAPI
    FastAPIApp --> SessionRunner
    SessionRunner -->|subprocess.Popen| WorkerEntry
    WorkerEntry --> KimiCliInstance
    KimiCliInstance --> WireServer
    WireServer -->|JSON-RPCStdio| SessionRunner
```
Sources: [src/kimi_cli/web/auth.py:126-178](), [src/kimi_cli/web/api/config.py:122-192](), [src/kimi_cli/web/api/open_in.py:177-197](), [src/kimi_cli/web/runner/process.py:54-127](), [src/kimi_cli/web/runner/worker.py:25-95](), [src/kimi_cli/wire/server.py:82-154]()

### Data Flow and Communication Architecture

Title: "Web Session Request and Message Flow"
```mermaid
graph TD
    subgraph "ClientSide"
        UserAction["UserPromptOrAction"] --> WebSocketStream["useSessionStream"]
    end

    subgraph "FastAPIProcess"
        WebSocketStream --> WebSocketEndpoint["WebSocketEndpoint"]
        WebSocketEndpoint --> SessionProc["SessionProcess"]
        SessionProc -->|stdin| WorkerSubproc["kimi__web-worker"]
    end

    subgraph "WorkerProcess"
        WorkerSubproc --> WireSrv["WireServer"]
        WireSrv --> SoulLoop["KimiSoul"]
        SoulLoop --> LLM["ChatProvider"]
    end

    style UserAction fill:none
    style WebSocketStream fill:none
    style WebSocketEndpoint fill:none
    style SessionProc fill:none
    style WorkerSubproc fill:none
    style WireSrv fill:none
    style SoulLoop fill:none
    style LLM fill:none
```
Sources: [src/kimi_cli/web/runner/process.py:54-201](), [src/kimi_cli/web/runner/worker.py:25-95](), [src/kimi_cli/wire/server.py:82-154](), [src/kimi_cli/wire/jsonrpc.py:37-58]()

---

# Page: Vis - Agent Tracing Visualizer

# Vis - Agent Tracing Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/kimi-vis.md](docs/en/reference/kimi-vis.md)
- [docs/zh/reference/kimi-vis.md](docs/zh/reference/kimi-vis.md)
- [src/kimi_cli/cli/export.py](src/kimi_cli/cli/export.py)
- [src/kimi_cli/vis/api/__init__.py](src/kimi_cli/vis/api/__init__.py)
- [src/kimi_cli/vis/api/sessions.py](src/kimi_cli/vis/api/sessions.py)
- [src/kimi_cli/vis/api/system.py](src/kimi_cli/vis/api/system.py)
- [src/kimi_cli/vis/app.py](src/kimi_cli/vis/app.py)
- [tests/core/test_export_cli.py](tests/core/test_export_cli.py)
- [vis/src/App.tsx](vis/src/App.tsx)
- [vis/src/lib/api.ts](vis/src/lib/api.ts)
- [vis/vite.config.ts](vis/vite.config.ts)

</details>



The Agent Tracing Visualizer (`vis/` frontend and `src/kimi_cli/vis` backend) is a browser-based dashboard designed for inspecting and analyzing Kimi Code CLI session traces. It provides tools to understand agent behavior, visualize Wire event timelines, analyze context usage, browse historical sessions, and inspect usage statistics. This document details the implementation, data flows, API endpoints, and launcher interface for the Visualizer.

## Launching and Command-Line Options

The Visualizer can be initiated from the terminal or directly within an interactive shell session using slash commands [docs/en/reference/kimi-vis.md:10-23]().

### `kimi vis` Command and Shell Integration

To start the Visualizer server from the command line, execute `kimi vis`:
```sh
kimi vis
```
[docs/en/reference/kimi-vis.md:10-15]()

Upon execution, `run_vis_server()` initializes the FastAPI application, determines an available port, prints a terminal banner, and optionally spawns a background thread to launch the browser [src/kimi_cli/vis/app.py:77-173](). The default bind address is `http://127.0.0.1:5495`. If port `5495` is occupied, the server automatically scans and binds to the next available port within the range `5495`–`5504` [docs/en/reference/kimi-vis.md:17-20](), [src/kimi_cli/vis/app.py:90-92]().

Alternatively, users typing `/vis` in the interactive REPL shell can switch directly from their active session to the Visualizer dashboard [docs/en/reference/kimi-vis.md:21-23]().

### Command-Line Arguments

The `kimi vis` Typer command accepts several configuration flags:

| Option | Short | Description |
|---|---|---|
| `--host TEXT` | `-h` | Binds the server to a specific IP address [docs/en/reference/kimi-vis.md:27](). |
| `--network` | `-n` | Enables network access by binding to `0.0.0.0`, automatically detecting and displaying LAN IP addresses [docs/en/reference/kimi-vis.md:28](). |
| `--port INTEGER` | `-p` | Specifies the port number to bind to (default: `5495`) [docs/en/reference/kimi-vis.md:29](). |
| `--open / --no-open` | | Controls whether a browser window opens automatically upon startup (default: `--open`) [docs/en/reference/kimi-vis.md:30](). |
| `--reload` | | Enables auto-reload for development workflows [docs/en/reference/kimi-vis.md:31](). |

Sources:
- [docs/en/reference/kimi-vis.md:10-44]()
- [src/kimi_cli/vis/app.py:77-173]()

## Core Features

The Visualizer interface exposes multiple analytical panels and operational utilities:

*   **Wire Event Timeline**: Renders the complete Wire event stream via `getWireEvents()`, displaying turn boundaries (`TurnBegin`), step executions (`StepBegin`), tool invocations (`ToolCall`), and status updates [docs/en/reference/kimi-vis.md:48-51](), [vis/src/lib/api.ts:201-207]().
*   **Context Viewer**: Visualizes session context contents (`context.jsonl`) including role messages, multi-modal content parts, and tool payloads [docs/en/reference/kimi-vis.md:53-56](), [vis/src/lib/api.ts:209-216]().
*   **Session Explorer**: Aggregates metadata across historical project sessions. It supports searching, filtering regular vs imported sessions, and tracking metrics like working directory, turn count, and file sizes [docs/en/reference/kimi-vis.md:56-59](), [src/kimi_cli/vis/api/sessions.py:131-200]().
*   **Session Directory Shortcuts**: Exposes `Open Dir` (invoking platform-specific explorers like Finder or Explorer) and `Copy DIR` to copy raw directory paths to the system clipboard [docs/en/reference/kimi-vis.md:60-63](), [vis/src/App.tsx:125-198]().
*   **Export and Import**: Packages session data into ZIP archives containing `wire.jsonl`, `context.jsonl`, and `manifest.json`. Imported sessions are isolated inside `~/.kimi/imported_sessions/` [docs/en/reference/kimi-vis.md:64-76](), [src/kimi_cli/cli/export.py:197-206](), [tests/core/test_export_cli.py:110-114]().
*   **Usage Statistics**: Computes token usage distribution (input, output, cache read hit rates) via `computeStats()` parsing over status updates [docs/en/reference/kimi-vis.md:77-79](), [vis/src/App.tsx:53-107]().

Sources:
- [docs/en/reference/kimi-vis.md:48-79]()
- [src/kimi_cli/vis/api/sessions.py:131-200]()
- [src/kimi_cli/cli/export.py:197-206]()
- [vis/src/App.tsx:53-198]()
- [vis/src/lib/api.ts:201-216]()
- [tests/core/test_export_cli.py:110-114]()

## Backend Architecture (`src/kimi_cli/vis`)

The backend is structured around a FastAPI application located in `src/kimi_cli/vis/app.py` with API routers registered under `src/kimi_cli/vis/api/` [src/kimi_cli/vis/app.py:30-65](), [src/kimi_cli/vis/api/__init__.py:1-5]().

### FastAPI Application Setup

The factory function `create_app()` initializes middleware, mounts static assets, and attaches routers [src/kimi_cli/vis/app.py:30-75]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    VisApp["Vis Application Entry"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    CreateApp["create_app()"] --> FastAPIInst["FastAPI Instance"]
    FastAPIInst --> GZip["GZipMiddleware"]
    FastAPIInst --> CORS["CORSMiddleware"]
    FastAPIInst --> SessRouter["sessions_router"]
    FastAPIInst --> StatRouter["statistics_router"]
    FastAPIInst --> SysRouter["system_router"]
    FastAPIInst --> OpenRouter["open_in_router"]
    FastAPIInst --> Static["StaticFiles"]
    end

    VisApp --> CreateApp
```
Title: FastAPI Application Initialization Bridge
Sources:
- [src/kimi_cli/vis/app.py:30-75]()
- [src/kimi_cli/vis/api/__init__.py:1-5]()

Key middleware and route components include:
*   **`GZipMiddleware`**: Configured with a minimum size threshold of `1024` bytes and compression level `6` [src/kimi_cli/vis/app.py:45-49]().
*   **`CORSMiddleware`**: Configured with wildcard origins to accommodate dynamic local port assignments [src/kimi_cli/vis/app.py:51-56]().
*   **`open_in_router`**: Conditionally included unless `KIMI_VIS_RESTRICT_OPEN_IN` is set or the server runs in public network mode (`0.0.0.0`), preventing unauthorized host process execution [src/kimi_cli/vis/app.py:34-37](), [src/kimi_cli/vis/app.py:59-65](), [src/kimi_cli/vis/api/system.py:13-19]().

### Server Execution Flow

The `run_vis_server()` function controls the lifecycle of the Uvicorn-hosted application [src/kimi_cli/vis/app.py:77-173]().

```mermaid
graph TD
    A["run_vis_server()"] --> B["find_available_port()"]
    B --> C["is_local_host()"]
    C --> D["os.environ"]
    D --> E["display_hosts"]
    E --> F["print_banner()"]
    F --> G["threading.Thread (open_browser)"]
    G --> H["uvicorn.run()"]
```
Title: Visualizer Server Startup Flow
Sources:
- [src/kimi_cli/vis/app.py:77-173]()

### API Endpoints Summary

The backend exposes REST endpoints under the `/api/vis` prefix:
*   `GET /api/vis/sessions`: Scans stored session directories and returns structured `SessionInfo` metadata [src/kimi_cli/vis/api/sessions.py:202-203]()
*   `GET /api/vis/sessions/{work_dir_hash}/{session_id}/wire`: Streams parsed Wire events from `wire.jsonl` [src/kimi_cli/vis/api/sessions.py:208-210]()
*   `GET /api/vis/sessions/{work_dir_hash}/{session_id}/context`: Returns context messages from `context.jsonl` [src/kimi_cli/vis/api/sessions.py:215-217]()
*   `GET /api/vis/sessions/{work_dir_hash}/{session_id}/state`: Loads session state dictionary from `state.json` [src/kimi_cli/vis/api/sessions.py:222-224]()
*   `GET /api/vis/capabilities`: Reports server environment capabilities (e.g., whether `open_in` actions are locally supported) [src/kimi_cli/vis/api/system.py:13-19]()

Sources:
- [src/kimi_cli/vis/api/sessions.py:202-224]()
- [src/kimi_cli/vis/api/system.py:13-19]()

### Session Data Processing Functions

Data inspection relies on core helper functions within `src/kimi_cli/vis/api/sessions.py`:
*   `_scan_session_dir()`: Inspects file mtimes, calculates total footprint sizes (`wire_size`, `context_size`, `state_size`), counts subagents, and extracts session titles [src/kimi_cli/vis/api/sessions.py:131-200]().
*   `_extract_title_from_wire()`: Parses initial lines of `wire.jsonl` up to `8192` bytes to extract user input from the first `TurnBegin` event as a title fallback [src/kimi_cli/vis/api/sessions.py:90-128]().
*   `collect_events()`: Recursively unwraps `SubagentEvent` containers to flatten inner events for timeline rendering [src/kimi_cli/vis/api/sessions.py:28-43]().

Sources:
- [src/kimi_cli/vis/api/sessions.py:28-43]()
- [src/kimi_cli/vis/api/sessions.py:90-128]()
- [src/kimi_cli/vis/api/sessions.py:131-200]()

## Frontend Architecture (`vis/`)

The frontend application (`vis/`) is a React single-page application built with Vite, Tailwind CSS v4, and TypeScript [vis/vite.config.ts:1-23]().

### Component Hierarchy and Data Flow

The main entry point `vis/src/App.tsx` coordinates view states and communicates with the backend API via client modules (`vis/src/lib/api.ts`) [vis/src/App.tsx:1-623](), [vis/src/lib/api.ts:1-376]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    UI["Frontend Dashboard Panels"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    App["App.tsx"] --> SessionsExp["SessionsExplorer"]
    App --> WireV["WireViewer"]
    App --> ContextV["ContextViewer"]
    App --> StateV["StateViewer"]
    App --> StatsV["StatisticsView"]
    App --> AgentsP["AgentsPanel"]
    
    subgraph ApiClient ["vis/src/lib/api.ts"]
        ListSess["listSessions()"]
        GetWire["getWireEvents()"]
        GetCtx["getContextMessages()"]
        GetState["getSessionState()"]
        GetSum["getSessionSummary()"]
    end

    SessionsExp --> ListSess
    WireV --> GetWire
    ContextV --> GetCtx
    StateV --> GetState
    StatsV --> GetSum
    end

    UI --> App
```
Title: Frontend Component and API Bridge
Sources:
- [vis/src/App.tsx:1-623]()
- [vis/src/lib/api.ts:163-225]()

*   **`SessionsExplorer`**: Manages the list of sessions retrieved through `listSessions()` [vis/src/App.tsx:2](), [vis/src/lib/api.ts:163-166]().
*   **`WireViewer`**: Renders structured timelines of `WireEvent` items [vis/src/App.tsx:4](). It uses `normalizeWireEvents()` to map content part subtypes (`TextPart`, `ThinkPart`) and unwrap nested `SubagentEvent` payloads [vis/src/lib/api.ts:175-198]().
*   **`vis/src/lib/api.ts`**: Implements `fetchJSON()` with timeout controller support (`AbortController`, default 30s timeout) and `ConcurrencyLimiter` to throttle batch API requests [vis/src/lib/api.ts:6-46]().

Sources:
- [vis/src/App.tsx:1-623]()
- [vis/src/lib/api.ts:6-46]()
- [vis/src/lib/api.ts:163-198]()

Sources:
- [docs/en/reference/kimi-vis.md:10-44]()
- [docs/en/reference/kimi-vis.md:48-79]()
- [src/kimi_cli/vis/app.py:30-173]()
- [src/kimi_cli/vis/api/sessions.py:28-200]()
- [src/kimi_cli/vis/api/system.py:13-19]()
- [vis/src/App.tsx:1-198]()
- [vis/src/lib/api.ts:1-216]()
- [vis/vite.config.ts:1-23]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/providers.md](docs/en/configuration/providers.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/zh/configuration/providers.md](docs/zh/configuration/providers.md)
- [docs/zh/faq.md](docs/zh/faq.md)

</details>



This page provides a high-level overview of common issues, debugging strategies, error classification, and solutions encountered when installing, configuring, and using Kimi Code CLI. For detailed technical information on error handling and frequently asked questions, refer to the child pages:
- For error classification, exception types, and exit code semantics, see [Error Handling and Exit Codes](#13.1).
- For frequently asked questions regarding providers, proxies, environment quirks, and performance, see [FAQ](#13.2).

## Overview of Troubleshooting Sub-Systems

Troubleshooting in Kimi Code CLI spans multiple layers, from command-line argument parsing and configuration file validation to LLM provider communication and runtime agent loops. When an issue occurs, the system captures diagnostic data via logging utilities `src/kimi_cli/utils/logging.py` and structured exit codes. 

The troubleshooting subsystem bridges natural language user queries and operational failures to specific code entities and diagnostic steps, as illustrated below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserErrorOrFailure"] --> B["CLIArgumentOrConfigError"]
        A --> C["AuthenticationOrAPIError"]
        A --> D["ToolOrInteractionError"]
    end

    subgraph "CodeEntitySpace"
        B --> E["test_cli_error_output.py"]
        C --> F["ChatProviderError"]
        D --> G["CustomPromptSession"]
    end

    E --> H["ConfigLoadOrArgParseFailure"]
    F --> I["APIConnectionError"]
    G --> J["RuntimeErrorOrCrash"]
```
**Title**: Troubleshooting Sub-System Mapping
**Sources**: [tests/e2e/test_cli_error_output.py](), [src/kimi_cli/utils/logging.py]()

---

## Installation, Upgrade, and Configuration Errors

Common issues during installation often involve Python version compatibility, package caching via `uv`, or platform security mechanisms like macOS Gatekeeper [docs/en/faq.md:125-131](). Configuration files (`config.toml`) and command-line arguments are validated at startup; malformed TOML syntax or conflicting CLI flags (such as combining `--session` and `--continue`) result in immediate termination with descriptive error outputs [tests/e2e/test_cli_error_output.py:114-127]().

For detailed configuration FAQs and setup guidance, see [FAQ](#13.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U1["GatekeeperSlowStartup"] --> C1["MacOSSecurityCheck"]
        U2["InvalidAPIKeyOrQuota"] --> C2["LoginWizardFailure"]
    end

    subgraph "CodeEntitySpace"
        C1 --> E1["ui/shell/update.py"]
        C2 --> E2["docs/en/faq.md"]
    end

    E1 --> R1["StartupDelayOrBlockingPrompt"]
    E2 --> R2["ConfigReloadOrUsageCommand"]
```
**Title**: Installation and Configuration Failure Mapping
**Sources**: [docs/en/faq.md:5-23](), [docs/en/faq.md:125-131](), [src/kimi_cli/ui/shell/update.py]()

---

## Error Handling and Exit Codes

Kimi Code CLI classifies runtime failures into distinct exception categories such as `ChatProviderError`, `APIConnectionError`, and `APITimeoutError`. Each error type maps to specific `ExitCode` semantics that dictate how the CLI terminates or recovers (such as handling authentication errors or triggering automatic retries).

For detailed documentation on error classification, exit code definitions, and auth recovery flows, see [Error Handling and Exit Codes](#13.1).

**Sources**: [docs/en/faq.md:5-23]()

---

## Frequently Asked Questions

Users frequently encounter specific platform quirks, such as shell `cd` limitations, image pasting restrictions (`image_in` capability checks), MCP server startup failures, and JSONL format requirements in print/wire modes. 

For comprehensive answers, troubleshooting steps, and configuration solutions for providers, proxies, and operating system specifics, see [FAQ](#13.2).

**Sources**: [docs/en/faq.md:26-122](), [docs/en/configuration/providers.md:107-117]()

---

## Related Child Pages
- [Error Handling and Exit Codes](#13.1)
- [FAQ](#13.2)

---

# Page: Error Handling and Exit Codes

# Error Handling and Exit Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guides/sessions.md](docs/en/guides/sessions.md)
- [docs/en/reference/kimi-command.md](docs/en/reference/kimi-command.md)
- [docs/zh/guides/sessions.md](docs/zh/guides/sessions.md)
- [docs/zh/reference/kimi-command.md](docs/zh/reference/kimi-command.md)
- [src/kimi_cli/cli/__init__.py](src/kimi_cli/cli/__init__.py)
- [tests/e2e/test_cli_error_output.py](tests/e2e/test_cli_error_output.py)

</details>



This page details the error handling mechanisms within the Kimi Code CLI, including how errors are classified, the semantics of exit codes, the format of CLI error output, and strategies for authentication error recovery.

## Purpose and Scope

The error handling subsystem of Kimi Code CLI ensures robust operation across its multiple UI modes (Shell, Print, Wire, ACP, and Web). It handles network disruptions, provider authentication failures, invalid user inputs, and agent execution limits gracefully, returning appropriate exit codes and descriptive error messages.

Sources: [src/kimi_cli/cli/__init__.py:53-57]()

## Error Classification

The Kimi Code CLI and its underlying abstraction layers categorize errors to provide specific feedback to users and facilitate programmatic handling:

*   `ChatProviderError`: Base class for all errors originating from the LLM chat provider.
*   `APIConnectionError`: Subclass of `ChatProviderError` signifying a network connectivity issue.
*   `APITimeoutError`: Subclass of `ChatProviderError` indicating an API request timeout.
*   `APIStatusError`: Raised when the LLM API returns an HTTP status code error (e.g., 4xx or 5xx).
*   `APIEmptyResponseError`: Raised when the LLM returns an empty response.
*   `LLMNotSet`: Raised by the soul engine when an LLM instance is required but missing.
*   `LLMNotSupported`: Raised when the configured LLM lacks capabilities required for an operation.
*   `MaxStepsReached`: Indicates the agent hit its configured maximum steps per turn.
*   `RunCancelled`: Raised when an agent execution run is interrupted or canceled.

Sources: [src/kimi_cli/cli/__init__.py:40-57]()

## Exit Code Semantics

Exit codes are centralized in the `ExitCode` class defined in `src/kimi_cli/cli/__init__.py` [src/kimi_cli/cli/__init__.py:53-57]():

*   `ExitCode.SUCCESS` (`0`): Command completed successfully [src/kimi_cli/cli/__init__.py:54]().
*   `ExitCode.FAILURE` (`1`): General failure or unhandled exception [src/kimi_cli/cli/__init__.py:55]().
*   `ExitCode.RETRYABLE` (`75`): Temporary failure (`EX_TEMPFAIL` from Unix `sysexits.h`), signaling that the operation can be retried [src/kimi_cli/cli/__init__.py:56]().

Sources: [src/kimi_cli/cli/__init__.py:53-57]()

## CLI Error Output

When errors occur during CLI invocation (such as argument conflicts, missing options, or malformed configuration files), Kimi Code CLI intercepts them using Click/Typer and formats them for the terminal.

### CLI Error Output Flow

```mermaid
graph TD
    User[""User Terminal Input""] -->|CLIArgs| TyperApp[""cli() (src/kimi_cli/cli/__init__.py)""]
    TyperApp -->|ParseError| ClickCheck[""Typer/Click Validation""]
    ClickCheck -->|StderrErrorBox| Normalize[""_normalize_cli_error_output() (tests/e2e/test_cli_error_output.py)""]
    Normalize --> Exit[""ExitCode.FAILURE / ExitCode (src/kimi_cli/cli/__init__.py)""]
```
Sources: [src/kimi_cli/cli/__init__.py:40-57](), [tests/e2e/test_cli_error_output.py:17-57]()

## Authentication Error Recovery

Authentication errors (such as HTTP `401 Unauthorized`) trigger specific recovery paths, particularly in OAuth-backed sessions, ensuring credentials can be refreshed or re-authenticated via interactive prompts or device authorization flows.

### Auth and Configuration Error Flow

```mermaid
graph TD
    ConfigLoad[""Config Loading (src/kimi_cli/cli/__init__.py)""] -->|InvalidTOML| LogError[""kimi.log / test_invalid_config_toml_is_reported()""]
    LogError --> ExitCodeHandler[""ExitCode.FAILURE (src/kimi_cli/cli/__init__.py)""]
    OAuthCheck[""OAuth Session Check""] -->|401Unauthorized| TokenRefresh[""OAuthManager / Refresh Flow""]
    TokenRefresh --> Resume[""Resume Session""]
```
Sources: [src/kimi_cli/cli/__init__.py:53-57](), [tests/e2e/test_cli_error_output.py:93-112]()

---

# Page: FAQ

# FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/configuration/providers.md](docs/en/configuration/providers.md)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/zh/configuration/providers.md](docs/zh/configuration/providers.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [tests_ai/scripts/main.yaml](tests_ai/scripts/main.yaml)
- [tests_ai/scripts/run.py](tests_ai/scripts/run.py)
- [tests_ai/scripts/worker.yaml](tests_ai/scripts/worker.yaml)
- [tests_ai/test_cli_loading_time.md](tests_ai/test_cli_loading_time.md)
- [tests_ai/test_encoding_error_handling.md](tests_ai/test_encoding_error_handling.md)
- [tests_ai/test_utf8_encoding.md](tests_ai/test_utf8_encoding.md)

</details>



This page addresses frequently asked questions, common troubleshooting steps, and technical nuances encountered when configuring and running Kimi Code CLI. It covers installation, authentication, provider settings, proxy normalization, encoding requirements, Windows/Git Bash integration, and performance optimization.

## Installation and Authentication

### Empty model list during `/login`

If you encounter "No models available for the selected platform" when running `/login` (or `/setup`), it might be due to:
*   **Invalid or expired API key**: Verify your API key's correctness and validity.
*   **Network connection issues**: Ensure you can reach API service addresses like `api.kimi.com` or `api.moonshot.cn`.

Sources: [docs/en/faq.md:5-11](), [docs/zh/faq.md:5-11]()

### Invalid API key

Possible reasons for an invalid API key include:
*   **Key input error**: Check for extra spaces or missing characters.
*   **Key expired or revoked**: Confirm the key's status in your platform console.
*   **Environment variable override**: Environment variables like `KIMI_API_KEY` or `OPENAI_API_KEY` can override the key in the configuration file. You can check this by running `echo $KIMI_API_KEY`.

Sources: [docs/en/faq.md:13-19](), [docs/zh/faq.md:13-19]()

### Membership expired or quota exhausted

For Kimi Code platform users, the `/usage` command displays your current quota and membership status. If either is exhausted or expired, renewal or upgrade is required at [Kimi Code](https://kimi.com/coding).

Sources: [docs/en/faq.md:21-23](), [docs/zh/faq.md:21-23]()

Sources for section: [docs/en/faq.md:3-23](), [docs/zh/faq.md:3-23]()

## Interaction Issues

### `cd` command doesn't work in shell mode

Executing `cd` in shell mode does not change Kimi Code CLI's working directory because each shell command runs in an independent subprocess, and directory changes are local to that process [docs/en/faq.md:27-29](), [docs/zh/faq.md:27-29]().

To change the working directory:
*   **Exit and restart**: Rerun the `kimi` command from the desired directory.
*   **Use `--work-dir` flag**: Specify the working directory at startup, e.g., `kimi --work-dir /path/to/project`.
*   **Use absolute paths**: Execute commands with absolute paths, e.g., `ls /path/to/dir`.

Sources: [docs/en/faq.md:27-35](), [docs/zh/faq.md:27-35]()

### Image paste fails

If `Ctrl-V` for pasting an image results in "Current model does not support image input", it means the active model lacks image input capabilities [docs/en/faq.md:37-38](), [docs/zh/faq.md:37-38]().

Solutions:
*   **Switch to an image-capable model**: Select a model that supports the `image_in` capability, as defined in the model configuration [docs/en/configuration/providers.md:113](), [docs/zh/configuration/providers.md:113]().
*   **Check clipboard content**: Ensure the clipboard contains actual image data, not just a file path.

Sources: [docs/en/faq.md:37-44](), [docs/zh/faq.md:37-44]()

### Working directory deleted or removed

If the working directory becomes inaccessible during a session (e.g., external drive unplugged, directory deleted), Kimi Code CLI detects this, displays a crash report with the session ID and work directory path, and exits cleanly [docs/en/faq.md:45-47](), [docs/zh/faq.md:45-47](). You can recover the session using `kimi -r <session-id>` from the correct directory.

Sources: [docs/en/faq.md:45-47](), [docs/zh/faq.md:45-47]()

Sources for section: [docs/en/faq.md:24-48](), [docs/zh/faq.md:24-48]()

## ACP and MCP Issues

### IDE cannot connect to Kimi Code CLI

If your IDE (e.g., Zed, JetBrains IDEs) fails to connect to Kimi Code CLI, check the following:
*   **Kimi Code CLI installation**: Confirm installation by running `kimi --version`.
*   **Configuration path**: Ensure the Kimi Code CLI path in your IDE's configuration is correct. Typically, `kimi acp` is used as the command.
*   **`uv` path**: If installed via `uv`, verify `~/.local/bin` is in your `PATH`. An absolute path like `/Users/yourname/.local/bin/kimi acp` can be used.
*   **Logs**: Examine `~/.kimi/logs/kimi.log` for error messages.

Sources: [docs/en/faq.md:51-58](), [docs/zh/faq.md:51-58]()

### MCP server startup fails

If tools are not loaded or errors occur after adding an MCP server:
*   **Command existence**: For stdio type servers, ensure the command (e.g., `npx`) is in your `PATH`. An absolute path can be configured.
*   **Configuration format error**: Verify `~/.kimi/mcp.json` is valid JSON. Use `kimi mcp list` to view the current configuration.

Debugging steps:
```sh
# View configured servers
kimi mcp list

# Test if server is working
kimi mcp test <server-name>
```

Sources: [docs/en/faq.md:63-77](), [docs/zh/faq.md:63-77]()

### OAuth authorization and Header format errors

For MCP servers requiring OAuth authorization (e.g., Linear), if authorization fails, run `kimi mcp auth <server-name>` or reset authorization using `kimi mcp reset-auth <server-name>` [docs/en/faq.md:80-86](), [docs/zh/faq.md:80-86](). When adding HTTP type MCP servers, headers must follow the `KEY: VALUE` format (with a space after the colon):
```sh
kimi mcp add --transport http context7 https://mcp.context7.com/mcp --header "CONTEXT7_API_KEY: your-key"
```

Sources: [docs/en/faq.md:79-97](), [docs/zh/faq.md:79-97]()

Sources for section: [docs/en/faq.md:49-97](), [docs/zh/faq.md:49-97]()

## Print, Wire, and Update Issues

### Invalid JSONL input and Print mode buffering

When using `--input-format stream-json`, input must be valid JSONL (one JSON object per line) with UTF-8 encoding and `\n` line endings [docs/en/faq.md:101-107](), [docs/zh/faq.md:101-107](). In `--print` mode, ensure input is provided via `--prompt`, `--command`, or stdin, or use `--output-format stream-json` to bypass output buffering [docs/en/faq.md:117-120](), [docs/zh/faq.md:117-120]().

Sources: [docs/en/faq.md:99-122](), [docs/zh/faq.md:99-122]()

### Update management and environment variables

Kimi Code CLI checks for updates on startup, displaying a blocking update gate [docs/en/faq.md:143-144](), [docs/zh/faq.md:143-144](). To disable update checks and prompts completely, export the environment variable:
```sh
export KIMI_CLI_NO_AUTO_UPDATE=1
```
To upgrade manually via `uv`, run `uv tool upgrade kimi-cli --no-cache` [docs/en/faq.md:134-140](), [docs/zh/faq.md:134-140]().

Sources: [docs/en/faq.md:123-158](), [docs/zh/faq.md:123-158]()

Sources for section: [docs/en/faq.md:99-158](), [docs/zh/faq.md:99-158]()

## Provider Configuration & Capabilities

Kimi Code CLI supports multiple provider types (`kimi`, `openai_legacy`, `openai_responses`, `anthropic`, `gemini`, `vertexai`) [docs/en/configuration/providers.md:29-37](), [docs/zh/configuration/providers.md:29-37](). Model capabilities dictate feature availability:
*   `thinking`: Supports deep reasoning mode toggle [docs/en/configuration/providers.md:113](), [docs/zh/configuration/providers.md:113]().
*   `always_thinking`: Model always operates in thinking mode [docs/en/configuration/providers.md:114](), [docs/zh/configuration/providers.md:114]().
*   `image_in`: Enables image paste (`Ctrl-V`) [docs/en/configuration/providers.md:115](), [docs/zh/configuration/providers.md:115]().
*   `video_in`: Enables video input capabilities [docs/en/configuration/providers.md:116](), [docs/zh/configuration/providers.md:116]().

Sources: [docs/en/configuration/providers.md:1-153](), [docs/zh/configuration/providers.md:1-154]()

## Proxy Configuration

Kimi Code CLI includes a utility to normalize proxy environment variables for compatibility with `httpx` and `aiohttp`. The `normalize_proxy_env()` function defined in `src/kimi_cli/utils/proxy.py` rewrites `socks://` prefixes to `socks5://` in common proxy environment variables (`ALL_PROXY`, `HTTP_PROXY`, `HTTPS_PROXY`, and their lowercase counterparts) [src/kimi_cli/utils/proxy.py:7-31](). This initialization runs early in the application lifecycle inside `kimi_cli.__main__.py` and `kimi_cli.cli.__main__.py` [src/kimi_cli/__main__.py:18](), [src/kimi_cli/cli/__main__.py:18]().

Diagram: Proxy Environment Variable Normalization Workflow
```mermaid
graph TD
    Startup["kimi_cli.__main__.py"] --> Normalize["normalize_proxy_env() in src/kimi_cli/utils/proxy.py"];
    Normalize --> Iterate["Iterate _PROXY_ENV_VARS"];
    Iterate --> Check["Check value for socks:// prefix"];
    Check -- "Matches" --> Rewrite["Rewrite to socks5:// prefix"];
    Check -- "No Match" --> Keep["Keep original environment value"];
    Rewrite --> Update["Update os.environ"];
    Keep --> Update;
    Update --> Proceed["Continue Application Initialization"];

    style Startup fill:none,stroke:#333,stroke-width:2px
    style Normalize fill:none,stroke:#333,stroke-width:2px
    style Iterate fill:none,stroke:#333,stroke-width:2px
    style Check fill:none,stroke:#333,stroke-width:2px
    style Rewrite fill:none,stroke:#333,stroke-width:2px
    style Keep fill:none,stroke:#333,stroke-width:2px
    style Update fill:none,stroke:#333,stroke-width:2px
    style Proceed fill:none,stroke:#333,stroke-width:2px
```
Sources: [src/kimi_cli/utils/proxy.py:1-31](), [src/kimi_cli/__main__.py:18](), [src/kimi_cli/cli/__main__.py:18](), [tests/utils/test_proxy.py:10-76]()

## Encoding and Decoding Requirements

To prevent runtime crashes and malformed byte errors when processing user-provided content, file reads, and subprocess outputs, explicit encoding rules must be enforced across the codebase:
*   **Explicit UTF-8 Encoding**: When reading or writing files or decoding text streams, `encoding="utf-8"` must be specified explicitly rather than relying on system defaults [tests_ai/test_utf8_encoding.md:3-11]().
*   **Error Replacement**: When decoding untrusted or user-provided content (such as reading arbitrary files or subprocess output), `errors="replace"` must be supplied to handle invalid byte sequences gracefully without raising decoding exceptions [tests_ai/test_encoding_error_handling.md:3-11]().

```python
# Correct pattern for reading user content with fallback error handling
subprocess.run(..., encoding="utf-8", errors="replace")
aiofiles.open(..., encoding="utf-8", errors="replace")
path.read_text(encoding="utf-8")
```

Sources: [tests_ai/test_utf8_encoding.md:1-21](), [tests_ai/test_encoding_error_handling.md:1-20]()

## Windows / Git Bash Specifics

### Git Bash Not Found Error

On Windows environments, Kimi Code CLI relies on Git Bash for shell execution. If Git Bash cannot be located, a `GitBashNotFoundError` is raised by the environment initialization routines [src/kimi_cli/__main__.py:30-31](), [src/kimi_cli/cli/__main__.py:26-27](). This exception is caught at the main entry points, printing a clear diagnostic message to `stderr` and exiting with status code `1` [src/kimi_cli/__main__.py:36-37](), [src/kimi_cli/cli/__main__.py:28-29]().

Diagram: Windows Git Bash Detection and Exception Flow
```mermaid
graph TD
    Entry["kimi_cli.__main__.py"] --> RunCLI["cli() execution"];
    RunCLI --> CheckBash["Locate Git Bash on Windows"];
    CheckBash -- "NotFound" --> RaiseErr["Raise GitBashNotFoundError"];
    RaiseErr --> Catch["Catch exception in entry point"];
    Catch --> PrintErr["Print error message to stderr"];
    PrintErr --> Exit["Exit with status code 1"];
    CheckBash -- "Found" --> Normal["Proceed with normal execution"];

    style Entry fill:none,stroke:#333,stroke-width:2px
    style RunCLI fill:none,stroke:#333,stroke-width:2px
    style CheckBash fill:none,stroke:#333,stroke-width:2px
    style RaiseErr fill:none,stroke:#333,stroke-width:2px
    style Catch fill:none,stroke:#333,stroke-width:2px
    style PrintErr fill:none,stroke:#333,stroke-width:2px
    style Exit fill:none,stroke:#333,stroke-width:2px
    style Normal fill:none,stroke:#333,stroke-width:2px
```
Sources: [src/kimi_cli/__main__.py:30-37](), [src/kimi_cli/cli/__main__.py:26-29](), [tests/core/test_startup_imports.py:182-202]()

## Performance & Startup Optimization

Kimi Code CLI implements strict lazy loading strategies to minimize startup overhead and memory footprint:
*   **Deferred Module Imports**: Heavy modules like `loguru` and UI-specific components are not imported at the top level of `kimi_cli.cli` or `kimi_cli.app` [tests_ai/test_cli_loading_time.md:23-31](), [tests_core/test_startup_imports.py:26-52]().
*   **Lazy Subcommands**: Subcommands like `info`, `export`, `mcp`, `vis`, and `web` are listed in help text without being eagerly imported [tests_core/test_startup_imports.py:70-96]().
*   **Fast-Path Version Check**: The entry point `src/kimi_cli/__main__.py` provides a fast path for `--version` requests to bypass loading the full CLI package [src/kimi_cli/__main__.py:23-26](), [tests_core/test_startup_imports.py:132-150]().

Sources: [src/kimi_cli/__main__.py:23-26](), [tests_ai/test_cli_loading_time.md:1-56](), [tests_core/test_startup_imports.py:26-178]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/release-notes/changelog.md](docs/en/release-notes/changelog.md)
- [docs/zh/release-notes/changelog.md](docs/zh/release-notes/changelog.md)
- [src/kimi_cli/__init__.py](src/kimi_cli/__init__.py)
- [src/kimi_cli/app.py](src/kimi_cli/app.py)
- [src/kimi_cli/soul/__init__.py](src/kimi_cli/soul/__init__.py)
- [src/kimi_cli/soul/agent.py](src/kimi_cli/soul/agent.py)
- [src/kimi_cli/soul/kimisoul.py](src/kimi_cli/soul/kimisoul.py)
- [src/kimi_cli/ui/__init__.py](src/kimi_cli/ui/__init__.py)
- [src/kimi_cli/ui/acp/__init__.py](src/kimi_cli/ui/acp/__init__.py)
- [src/kimi_cli/ui/print/__init__.py](src/kimi_cli/ui/print/__init__.py)
- [src/kimi_cli/ui/shell/__init__.py](src/kimi_cli/ui/shell/__init__.py)
- [src/kimi_cli/ui/shell/replay.py](src/kimi_cli/ui/shell/replay.py)
- [src/kimi_cli/wire/__init__.py](src/kimi_cli/wire/__init__.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This page defines codebase-specific terms, jargon, and abbreviations used throughout the Kimi Code CLI project. It serves as a technical reference for onboarding engineers to map system concepts to their respective code implementations.

---

## Core Concepts

### Soul
The **Soul** (`KimiSoul`) is the central orchestrator of the agent's cognition and execution loop. It manages the transition between turns, handles tool execution results, and maintains the interaction state (like Plan Mode or steer queues). It acts as the bridge between the high-level `Agent` definition and the low-level `Runtime`.
*   **Implementation:** `KimiSoul` class [src/kimi_cli/soul/kimisoul.py:29-30]()
*   **Key Function:** `_agent_loop` (and `_step`) which drives the LLM interaction cycle, including retry logic for API errors. The `classify_api_error` function categorizes different types of API errors (rate limits, auth, context overflow) for retry handling [src/kimi_cli/soul/kimisoul.py:114-153]().

Sources: [src/kimi_cli/soul/kimisoul.py:29-153]()

### Wire
**Wire** refers to the `WireMessage` protocol used for asynchronous communication between the Agent (Soul) and various User Interfaces (Shell, Web, ACP). It uses a JSON-based event stream to transmit status updates, tool calls, and user inputs.
*   **Implementation:** `WireMessage` base class and its subclasses [src/kimi_cli/wire/types.py:64-65]()
*   **Events:** Includes `TurnBegin`, `StepBegin`, `StepRetry` (carrying attempt count and wait time), `ToolCall`, `StatusUpdate`, `SteerInput`, and `CompactionBegin` [src/kimi_cli/wire/types.py:86-101](), [CHANGELOG.md:63-63]().

Sources: [src/kimi_cli/wire/types.py:64-101](), [CHANGELOG.md:63-63]()

### Runtime
The **Runtime** is a composition of all dependencies required by an agent to function. It includes the configuration, LLM provider, session state, approval manager, and environment skills. Subagents often receive a specialized Runtime cloned from the parent.
*   **Implementation:** `Runtime` dataclass [src/kimi_cli/soul/agent.py:171-175]()
*   **Composition:** Includes `LaborMarket`, `NotificationManager`, `BackgroundTaskManager`, `OAuthManager`, and `DenwaRenji` [src/kimi_cli/soul/agent.py:171-175](). (See `KimiCLI.create` for initialization [src/kimi_cli/app.py:122-146]()).

Sources: [src/kimi_cli/soul/agent.py:171-175](), [src/kimi_cli/app.py:122-146]()

### Toolset
A collection of tools that the agent can invoke. The `KimiToolset` handles tool registration, lookup, and execution gating. It implements cross-step deduplication to prevent the model from repeating identical failed tool calls.
*   **Implementation:** `KimiToolset` class [tests/conftest.py:214-215]()
*   **Deduplication:** Uses previous call history to detect repeats and inject system reminders [src/kimi_cli/soul/kimisoul.py:78-78]().

Sources: [tests/conftest.py:214-215](), [src/kimi_cli/soul/kimisoul.py:78-78]()

---

## Interaction & Modes

### Plan Mode
A specialized state where the agent is restricted to read-only tools to research a task and write intended steps to a `.plan` file. Plan-mode workflow prompts are restricted to the root agent.
*   **Implementation:** `PlanModeInjectionProvider` [src/kimi_cli/soul/kimisoul.py:77-77]()
*   **Logic:** Persisted in session state; subagents share this state for persistence but typically exclude the workflow tools [CHANGELOG.md:64-64]().

Sources: [src/kimi_cli/soul/kimisoul.py:77-77](), [CHANGELOG.md:64-64]()

### YOLO Mode
Short for "You Only Live Once." A mode (`--yolo` or `/yolo`) that bypasses permission approvals for tool executions while the user is still at the terminal.
*   **Reference:** The `--yolo` CLI flag and `/yolo` slash command [CHANGELOG.md:74-74]()
*   **Behavior:** Bypasses approvals but does not imply the user is absent; `AskUserQuestion` remains functional [CHANGELOG.md:73-73]()

Sources: [CHANGELOG.md:73-74]()

### AFK Mode
"Away From Keyboard" mode. When active, `AskUserQuestion` is auto-dismissed and approvals are handled automatically. It is the default behavior for `--print` mode.
*   **Implementation:** `AfkModeInjectionProvider` [src/kimi_cli/soul/kimisoul.py:76-76]()
*   **Behavior:** Status bar shows `afk` independently of `yolo` [CHANGELOG.md:74-74]()

Sources: [src/kimi_cli/soul/kimisoul.py:76-76](), [CHANGELOG.md:74-74]()

### Steer
A **Steer** is a follow-up user message injected into the agent's context *while a turn is still running*, allowing real-time guidance.
*   **Implementation:** `SteerInput` wire event and `_steer_queue` in `KimiSoul` [src/kimi_cli/wire/types.py:93-93](), [src/kimi_cli/soul/kimisoul.py:93-93]().

Sources: [src/kimi_cli/wire/types.py:93-93](), [src/kimi_cli/soul/kimisoul.py:93-93]()

### ACP (Agent Client Protocol)
A standardized protocol for IDE integrations (e.g., Zed, JetBrains). It supports replaying session history on load.
*   **Reference:** `kimi acp` command and history replay [CHANGELOG.md:34-34]().
*   **Implementation:** `ACPServerSingleSession` class [src/kimi_cli/ui/acp/__init__.py:18-89]()

Sources: [CHANGELOG.md:34-34](), [src/kimi_cli/ui/acp/__init__.py:18-89]()

### Ralph Mode
A mode where the agent performs extra iterations after the first turn in response to a user message, configured via `max_ralph_iterations`.
*   **Configuration:** `max_ralph_iterations` parameter in `KimiCLI.create` [src/kimi_cli/app.py:143-143]().

Sources: [src/kimi_cli/app.py:143-143]()

### BTW / Background Watcher
The `_BackgroundCompletionWatcher` monitors background task completions and can auto-trigger the agent when notifications are pending.
*   **Reference:** `_BackgroundCompletionWatcher` class [src/kimi_cli/ui/shell/__init__.py:84-172]()

Sources: [src/kimi_cli/ui/shell/__init__.py:84-172]()

### Think tool
Used for internal reasoning. Models with `thinking` capability can emit reasoning blocks. The system supports "Preserved Thinking" where reasoning content is passed back to the API in subsequent turns.
*   **Implementation:** `Think` tool [tests/conftest.py:46-46]()
*   **Capability:** `ModelCapability` includes `thinking` [src/kimi_cli/soul/kimisoul.py:38-38]().

Sources: [tests/conftest.py:46-46](), [src/kimi_cli/soul/kimisoul.py:38-38]()

### Agent tool
The unified tool for task delegation and managing subagents, replacing legacy tools. Supports running subagents in the background.
*   **Reference:** `Agent` class [tests/conftest.py:32-32]()

Sources: [tests/conftest.py:32-32]()

### Flow Skill
A skill defining a sequence of actions, often represented by diagrams. Identified by the `flow:` prefix.
*   **Implementation:** `Flow`, `FlowNode`, and `FlowEdge` classes [src/kimi_cli/skill/flow/__init__.py:1-1]()
*   **Prefix:** `FLOW_COMMAND_PREFIX` [src/kimi_cli/soul/kimisoul.py:110-110]().

Sources: [src/kimi_cli/skill/flow/__init__.py:1-1](), [src/kimi_cli/soul/kimisoul.py:110-110]()

---

## Technical Infrastructure

### Kosong
The underlying LLM abstraction framework providing the `ChatProvider` protocol. It handles provider-specific logic and normalization of tool schemas.
*   **Reference:** `kosong` package [src/kimi_cli/soul/kimisoul.py:11-13]()
*   **Integration:** Used by `KimiSoul` for LLM generations [src/kimi_cli/soul/kimisoul.py:11-13]().

Sources: [src/kimi_cli/soul/kimisoul.py:11-13]()

### KaosPath
A platform-aware path utility from `pykaos` that handles POSIX paths on Windows (Git Bash compatibility).
*   **Reference:** `KaosPath` usage in `app.py` [src/kimi_cli/app.py:14-14]()
*   **Git Bash:** Shell tool on Windows uses `bash.exe` for POSIX semantics [CHANGELOG.md:59-59]().

Sources: [src/kimi_cli/app.py:14-14](), [CHANGELOG.md:59-59]()

### Compaction
The process of pruning history to fit within context limits. Triggered automatically based on context usage ratios.
*   **Implementation:** `SimpleCompaction` and `CompactionResult` [src/kimi_cli/soul/compaction.py:1-120]()
*   **Logic:** `should_auto_compact` determines if pruning is needed based on `reserved_context_size` and `compaction_trigger_ratio` [src/kimi_cli/soul/compaction.py:60-76]().

Sources: [src/kimi_cli/soul/compaction.py:1-120]()

### D-Mail / DenwaRenji
**D-Mail** refers to the `SendDMail` tool for agent-to-user messaging. **DenwaRenji** is the runtime component managing these messages and context checkpoints.
*   **D-Mail Tool:** `SendDMail_NAME` [src/kimi_cli/soul/kimisoul.py:81-81]()
*   **DenwaRenji:** Referenced in `Runtime` [src/kimi_cli/soul/agent.py:171-175]()

Sources: [src/kimi_cli/soul/kimisoul.py:81-81](), [src/kimi_cli/soul/agent.py:171-175]()

### KLIP
**Kimi CLI Improvement Proposal**. Design documents capturing architectural decisions, such as KLIP-12 (Wire initialize).

Sources: [CHANGELOG.md:1-1314]()

### Hook
A mechanism to execute shell commands at lifecycle events (e.g., `PreToolUse`, `PostToolUse`).
*   **Implementation:** `HookEngine` [src/kimi_cli/soul/kimisoul.py:34-34]()

Sources: [src/kimi_cli/soul/kimisoul.py:34-34]()

### Plugin
Extensibility mechanism for custom tools via `plugin.json` manifests. Supports installation from local paths, ZIP URLs, or Git.
*   **Installation:** `kimi plugin install` logic [CHANGELOG.md:68-68]().

Sources: [CHANGELOG.md:68-68]()

---

## Architecture Diagrams

### From Natural Language to Code Entities: The Soul Loop
This diagram illustrates the flow of a user request through the core system components.

```mermaid
graph TD
    User["UserInput"] --> Shell["CustomPromptSession"]
    Shell --> Wire["WireMessage"]
    Wire --> Soul["KimiSoul._agent_loop"]
    Soul --> Context["Context.history"]
    Context --> LLM["ChatProvider.generate"]
    LLM --> ToolCall["ToolCall"]
    ToolCall --> Toolset["KimiToolset"]
    Toolset --> Exec["ReadFile"]
```
Sources: [src/kimi_cli/soul/kimisoul.py:29-80](), [src/kimi_cli/wire/types.py:64-101](), [src/kimi_cli/ui/shell/prompt.py:38-38]()

### Component Relationship: Runtime & Dependencies
This diagram maps system concepts to their respective code definitions within the `Runtime`.

```mermaid
graph BT
    subgraph Runtime
        Config["Config"]
        LLM_Entity["LLM"]
        Session_Entity["Session"]
        LaborMarket_Entity["LaborMarket"]
        Notifications_Entity["NotificationManager"]
        OAuth_Entity["OAuthManager"]
        DenwaRenji_Entity["DenwaRenji"]
        Skills_Entity["Skills"]
    end

    subgraph External
        TOML["config.toml"] -.-> Config
        State["state.json"] -.-> Session_Entity
        History["context.jsonl"] -.-> Session_Entity
    end

    KimiSoul_Entity["KimiSoul"] --> Runtime
```
Sources: [src/kimi_cli/soul/agent.py:171-175](), [src/kimi_cli/app.py:122-146](), [src/kimi_cli/soul/kimisoul.py:29-60]()

---

## Glossary Table

| Term | Code Symbol / Pointer | Description |
| :--- | :--- | :--- |
| **LaborMarket** | `LaborMarket` | Manages subagent instances and task delegation [tests/conftest.py:140-142](). |
| **kosong** | `import kosong` | The LLM provider abstraction library [src/kimi_cli/soul/kimisoul.py:11-13](). |
| **Steer** | `SteerInput` | An asynchronous user interruption during an active turn [src/kimi_cli/wire/types.py:93-93](). |
| **Compaction** | `SimpleCompaction` | Algorithm to prune context history when nearing limits [src/kimi_cli/soul/compaction.py:1-120](). |
| **Plan Mode** | `PlanModeInjectionProvider` | A restricted state for research and planning [src/kimi_cli/soul/kimisoul.py:77-77](). |
| **Wire** | `WireMessage` | The internal event-bus protocol for UI/Agent communication [src/kimi_cli/wire/types.py:64-64](). |
| **Skills** | `Skill` | Custom capabilities loaded from project or user directories [src/kimi_cli/soul/agent.py:24-30](). |
| **Hook** | `HookEngine` | Executes custom logic on lifecycle events like tool use [src/kimi_cli/soul/kimisoul.py:34-34](). |
| **Plugin** | `kimi plugin` | Extensibility mechanism for adding custom tools [CHANGELOG.md:68-68](). |
| **DenwaRenji** | `DenwaRenji` | Manages D-Mail messages and context checkpointing [tests/conftest.py:113-115](). |
| **KaosPath** | `KaosPath` | Platform-aware path utility for cross-platform operations [src/kimi_cli/app.py:14-14](). |
| **YOLO** | `--yolo` | A mode that bypasses permission approvals [CHANGELOG.md:74-74](). |
| **AFK Mode** | `--afk` | "Away From Keyboard" mode for unattended execution [CHANGELOG.md:74-74](). |
| **Think tool** | `Think` | Internal reasoning mechanism for LLMs [tests/conftest.py:46-46](). |
| **Agent tool** | `Agent` tool | Unified tool for task delegation and subagents [tests/conftest.py:32-32](). |
| **Flow Skill** | `flow:` prefix | A skill type defining sequences of actions or choices [src/kimi_cli/skill/flow/__init__.py:1-1](). |
| **Ralph Mode** | `max_ralph_iterations` | Configurable extra iterations after the first turn [src/kimi_cli/app.py:143-143](). |

Sources: [src/kimi_cli/soul/kimisoul.py:11-153](), [src/kimi_cli/wire/types.py:64-101](), [CHANGELOG.md:68-74](), [src/kimi_cli/soul/agent.py:24-175](), [src/kimi_cli/app.py:14-14](), [src/kimi_cli/soul/compaction.py:1-120](), [tests/conftest.py:32-142](), [src/kimi_cli/skill/flow/__init__.py:1-1]()