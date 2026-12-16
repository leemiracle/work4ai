<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 3 User Guide · fetched 2026-11-13 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/commands.md](docs/reference/commands.md)
- [packages/cli/src/ui/commands/statsCommand.test.ts](packages/cli/src/ui/commands/statsCommand.test.ts)
- [packages/cli/src/ui/commands/statsCommand.ts](packages/cli/src/ui/commands/statsCommand.ts)
- [packages/cli/src/ui/components/HeatmapComponent.test.tsx](packages/cli/src/ui/components/HeatmapComponent.test.tsx)
- [packages/cli/src/ui/components/HeatmapComponent.tsx](packages/cli/src/ui/components/HeatmapComponent.tsx)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-28-week-grid-weekday-labels-month-headers-legend-and-streak-summary.snap.svg](packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-28-week-grid-weekday-labels-month-headers-legend-and-streak-summary.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-detailed-day-breakdown-with-token-split-activity-and-per-model-usage.snap.svg](packages/cli/src/ui/components/__snapshots__/HeatmapComponent--HeatmapComponent-renders-detailed-day-breakdown-with-token-split-activity-and-per-model-usage.snap.svg)
- [packages/cli/src/ui/components/__snapshots__/HeatmapComponent.test.tsx.snap](packages/cli/src/ui/components/__snapshots__/HeatmapComponent.test.tsx.snap)

</details>



This section provides a comprehensive, high-level guide to using the Gemini CLI for daily software engineering tasks. As a parent page, it summarizes core user-facing interaction modes and subsystems, linking directly to child pages for deep technical dives into specific features.

| Section | Topic |
|---|---|
| 3.1 | [Interactive Mode and Basic Usage](#3.1) |
| 3.2 | [Slash Commands](#3.2) |
| 3.3 | [At Commands and File References](#3.3) |
| 3.4 | [Built-in Tools](#3.4) |
| 3.5 | [Shell Mode and Command Execution](#3.5) |
| 3.6 | [Sandbox Environments](#3.6) |
| 3.7 | [MCP Server Integration](#3.7) |
| 3.8 | [Non-Interactive Mode](#3.8) |
| 3.9 | [Session Management](#3.9) |
| 3.10 | [IDE Integration](#3.10) |
| 3.11 | [Agent Skills and Sub-agents](#3.11) |

For installation and setup, see [Getting Started](#2). For internal architecture, see [Core Systems](#4).

---

## Interaction Modes and Input Routing Overview

The CLI entry point initializes the application environment via `AppContainer.tsx` and routes inputs based on prefixes (`/`, `@`, `!`) or raw natural language through the `Composer` component.

Diagram: "Input Routing from Natural Language and Special Prefixes to Core Code Entities"
```mermaid
graph TB
    Binary["gemini binary"] --> AppCont["AppContainer.tsx"]
    Binary --> NonInteractive["nonInteractiveCli.ts"]

    subgraph "Interactive Input Handlers"
    AppCont --> NLPrompt["Natural Language Prompt"]
    AppCont --> SlashCmd["Slash Command /"]
    AppCont --> AtCmd["At Command @"]
    AppCont --> ShellExec["Shell Execution !"]
    end

    NLPrompt --> AgentStream["useAgentStream"]
    SlashCmd --> SlashProcessor["useSlashCommandProcessor"]
    AtCmd --> AtProcessor["atCommandProcessor"]
    ShellExec --> ShellService["ShellExecutionService"]

    NonInteractive --> NonIntExec["executeNonInteractive"]
    NonIntExec --> OutputFormat["Text/JSON/Stream-JSON Output"]
```
Sources: [packages/cli/src/ui/AppContainer.tsx:121-124](), [packages/cli/src/ui/components/Composer.tsx:144-176]()

---

Diagram: "Runtime Feature and Analytics Mapping from User Requests to Code Entities"
```mermaid
graph TB
    UserReq["User Request Space"] --> StatsSlash["/stats Command"]
    UserReq --> HeatmapFeature["/stats heatmap"]
    UserReq --> CheckpointFeature["/chat or /resume"]

    subgraph "Code Entity Space"
    StatsSlash --> StatsAction["statsCommand.ts action()"]
    HeatmapFeature --> HeatmapComp["HeatmapComponent.tsx"]
    HeatmapFeature --> UsageAgg["aggregateUsageFromRecordings()"]
    CheckpointFeature --> SessionMgr["storage.getProjectTempDir()"]
    end

    StatsAction --> UIState["HistoryItemStats"]
    HeatmapComp --> RenderEngine["renderWithProviders()"]
    UsageAgg --> JsonlReader["Local .jsonl Chat Recordings"]
```
Sources: [packages/cli/src/ui/commands/statsCommand.ts:133-148](), [packages/cli/src/ui/components/HeatmapComponent.tsx:242-253]()

---

## 3.1. Interactive Mode and Basic Usage

The interactive REPL interface is built using `ink` and managed primarily by `AppContainer.tsx` and `Composer.tsx`. It provides real-time streaming of model thoughts, tool calls, and text responses alongside rich terminal keyboard shortcuts (`Ctrl+C`, `Ctrl+L`, etc.).

For details on the interactive REPL interface, basic prompting, keyboard shortcuts, and the streaming response experience, see [Interactive Mode and Basic Usage](#3.1).

Sources: [packages/cli/src/ui/AppContainer.tsx:97-131](), [packages/cli/src/ui/components/Composer.tsx:94-181]()

---

## 3.2. Slash Commands

Slash commands provide meta-level control over the CLI runtime, session state, and configuration. Built-in commands like `/chat`, `/clear`, `/stats`, and `/bug` are handled by `useSlashCommandProcessor` and specialized command modules like `statsCommand.ts`, while custom commands are loaded dynamically from `.toml` configuration files.

For details on built-in slash commands (`/help`, `/chat`, `/bug`, `/stats`, etc.), custom command creation, and the command loading system, see [Slash Commands](#3.2).

Sources: [docs/reference/commands.md:7-127](), [packages/cli/src/ui/commands/statsCommand.ts:133-148]()

---

## 3.3. At Commands and File References

At commands (`@file`) allow users to seamlessly inject file context, directory listings, or resources directly into prompts using `atCommandProcessor`. Additionally, specialized subagents can be forced using `@agent_name` prefixes.

For details on `@file` syntax for including files in prompts, `@{}` placeholders in custom commands, and resource references, see [At Commands and File References](#3.3).

Sources: [packages/cli/src/ui/AppContainer.tsx:44-44](), [docs/core/subagents.md:38-50]()

---

## 3.4. Built-in Tools

The core engine equips the agent with a standard library of tools, including file system operations, web search grounding, web fetch utilities, memory storage, and task tracking (todos). The model is steered to execute surgical edits and file manipulations reliably.

For details on core tools (file system operations, web search, web fetch, memory, todos, topic tracking) and how the model uses them, see [Built-in Tools](#3.4).

Sources: [docs/core/index.md:22-42](), [docs/index.md:27-47]()

---

## 3.5. Shell Mode and Command Execution

Users can execute system commands directly within the CLI via one-shot prefix (`!command`) or by entering an interactive shell mode backed by `ShellExecutionService`, complete with background processes and PTY support.

For details on shell mode activation, shell command execution (`run_shell_command` tool), background processes, and PTY support, see [Shell Mode and Command Execution](#3.5).

Sources: [packages/cli/src/ui/AppContainer.tsx:67-67](), [docs/core/index.md:49-52]()

---

## 3.6. Sandbox Environments

To secure tool execution against untrusted project code, Gemini CLI supports isolated sandbox environments including Docker, Podman, macOS Seatbelt profiles, and platform-specific sandbox managers.

For details on sandbox execution modes (Docker, Podman, macOS sandbox profiles, Windows/Linux sandbox managers) for secure tool execution and their configuration, see [Sandbox Environments](#3.6).

Sources: [docs/changelogs/preview.md:19-20](), [docs/changelogs/index.md:41-44]()

---

## 3.7. MCP Server Integration

Gemini CLI integrates with Model Context Protocol (MCP) servers to extend CLI capabilities with custom tools, external resources, and remote agents, governed by SSRF mitigations and restricted-mode filtering.

For details on configuring and using MCP servers to extend CLI capabilities with custom tools and resources, see [MCP Server Integration](#3.7).

Sources: [docs/changelogs/latest.md:14-21](), [docs/sidebar.json:153-159]()

---

## 3.8. Non-Interactive Mode

Headless execution via the `-p` (prompt) flag allows scripting and CI/CD integration. `nonInteractiveCli.ts` processes inputs and outputs structured formats including text, JSON, and stream-JSON.

For details on headless/scripting mode with `-p` flag, output formats (text, json, stream-json), and CI/CD integration, see [Non-Interactive Mode](#3.8).

Sources: [packages/cli/src/ui/AppContainer.tsx:121-124](), [docs/sidebar.json:127-127]()

---

## 3.9. Session Management

Gemini CLI automatically tracks conversation state, providing session persistence, automatic checkpointing before modifications, manual tagged saves via `/resume` (`/chat`), conversation rewinding, token usage heatmaps via `HeatmapComponent`, and AI-generated session summaries.

For details on session persistence, checkpointing, resumption, the rewind feature, and AI-generated session summaries, see [Session Management](#3.9).

Sources: [docs/reference/commands.md:52-101](), [packages/cli/src/ui/commands/statsCommand.ts:90-131]()

---

## 3.10. IDE Integration

The CLI connects directly with development environments through the VS Code extension, Agent Client Protocol (ACP) mode, context injection, and built-in diff editor functionality.

For details on the VS Code extension, ACP (Agent Client Protocol) mode, IDE context injection, diff editor functionality, and JetBrains/Zed integration, see [IDE Integration](#3.10).

Sources: [docs/sidebar.json:142-151](), [docs/index.md:60-61]()

---

## 3.11. Agent Skills and Sub-agents

Complex engineering workflows can be delegated to specialized subagents (`codebase_investigator`, `generalist`, `browser_agent`, `cli_help`) or extended via reusable agent skills that package domain-specific instructions and tool configurations.

For details on specialized agent skills, sub-agent delegation, the generalist agent, and remote agent connections, see [Agent Skills and Sub-agents](#3.11).

Sources: [docs/core/subagents.md:3-172](), [docs/sidebar.json:99-120]()

---

