<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 1 Overview · fetched 2026-11-19 -->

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

