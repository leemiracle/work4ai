<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 10 Workspace and Memory Features · fetched 2026-11-13 -->

# Workspace and Memory Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/commands/custom_icon.rs](src-tauri/src/commands/custom_icon.rs)
- [src-tauri/src/commands/deeplink.rs](src-tauri/src/commands/deeplink.rs)
- [src-tauri/src/commands/global_proxy.rs](src-tauri/src/commands/global_proxy.rs)
- [src-tauri/src/commands/hermes.rs](src-tauri/src/commands/hermes.rs)
- [src-tauri/src/commands/import_export.rs](src-tauri/src/commands/import_export.rs)
- [src/components/hermes/HermesMemoryPanel.tsx](src/components/hermes/HermesMemoryPanel.tsx)
- [src/components/mcp/McpFormModal.tsx](src/components/mcp/McpFormModal.tsx)
- [src/components/prompts/PiNativePromptResources.tsx](src/components/prompts/PiNativePromptResources.tsx)
- [src/components/prompts/PromptFormPanel.tsx](src/components/prompts/PromptFormPanel.tsx)
- [src/components/sessions/reader/SessionReaderHeader.tsx](src/components/sessions/reader/SessionReaderHeader.tsx)
- [src/components/skills/RepoManagerPanel.tsx](src/components/skills/RepoManagerPanel.tsx)
- [src/tray-panel/TrayPanel.tsx](src/tray-panel/TrayPanel.tsx)

</details>



The CC Switch workspace and memory management system provides a structured environment for AI agents (specifically OpenClaw and Hermes agents) to persist their identity, configuration tools, and long-term knowledge. This page offers a high-level overview of workspace file management and memory features, bridging the gap between raw CLI configuration files and user interfaces for agent "souls" and memories.

For detailed technical documentation, refer to the child pages:
- [OpenClaw Workspace Files](#10.1) — Document the OpenClaw workspace file system (`AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`), tools/env panels, and the Daily Memory panel.
- [Hermes Memory Management](#10.2) — Explain Hermes agent memory kinds, the memory editor UI, character limits, enable/disable toggles, and Hermes config roundtrip.

Sources: [src-tauri/src/commands/workspace.rs:9-35](), [src-tauri/src/hermes_config.rs:8-31]()

## OpenClaw Workspace Management

OpenClaw utilizes a dedicated workspace directory located by default at `~/.openclaw/workspace/` [src-tauri/src/commands/workspace.rs:61](). This directory contains a set of whitelisted Markdown files that define the agent's behavior, operational context, and daily logs.

CC Switch provides the `WorkspaceFilesPanel` component [src/components/workspace/WorkspaceFilesPanel.tsx:55]() to manage core identity files (`AGENTS.md`, `SOUL.md`, `IDENTITY.md`) [src-tauri/src/commands/workspace.rs:11-14]() and operational state files (`TOOLS.md`, `MEMORY.md`, `HEARTBEAT.md`) [src-tauri/src/commands/workspace.rs:15-17](). Additionally, the Daily Memory subsystem coordinates time-stamped files in the `workspace/memory/` subdirectory using `YYYY-MM-DD.md` naming conventions [src-tauri/src/commands/workspace.rs:35]() through `DailyMemoryPanel` [src/components/workspace/DailyMemoryPanel.tsx:43]() and `search_daily_memory_files` [src-tauri/src/commands/workspace.rs:194]().

For deep technical details, see [OpenClaw Workspace Files](#10.1).

Sources: [src-tauri/src/commands/workspace.rs:9-35](), [src/components/workspace/WorkspaceFilesPanel.tsx:30-52](), [src/lib/api/workspace.ts:20-56](), [src/components/workspace/DailyMemoryPanel.tsx:42-192]()

## Hermes Memory Management

Hermes agents manage persistent knowledge via `~/.hermes/config.yaml` [src-tauri/src/hermes_config.rs:101]() alongside dedicated memory blobs. Unlike OpenClaw's flat file system, Hermes memory separates entries into specific kinds (such as `USER.md` and `MEMORY.md`) bound by character budgets and enablement toggles exposed through `hermesApi` [src/lib/api/hermes.ts:53-61]() and managed in `HermesMemoryPanel` [src/components/hermes/HermesMemoryPanel.tsx:66]().

CC Switch supports memory editing, character-budget tracking via `useHermesMemory` [src/hooks/useHermes.ts:68](), web UI integration with the local Hermes FastAPI server on port 9119 via `open_hermes_web_ui` [src-tauri/src/commands/hermes.rs:98](), and atomic persistence via `set_hermes_memory` [src-tauri/src/commands/hermes.rs:64]().

For deep technical details, see [Hermes Memory Management](#10.2).

Sources: [src-tauri/src/hermes_config.rs:8-31](), [src-tauri/src/commands/hermes.rs:58-143](), [src/lib/api/hermes.ts:18-67](), [src/hooks/useHermes.ts:15-174]()

## Architecture Overview

The diagrams below map natural language configuration concepts to their underlying code entities and file storage locations.

### OpenClaw Workspace Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentPersonality"]
        B["LongTermMemory"]
        C["DailyLogs"]
    end

    subgraph "CodeEntitySpace"
        D["WorkspaceFilesPanel"]
        E["workspaceApi.readFile"]
        F["list_daily_memory_files"]
        S["search_daily_memory_files"]
    end

    subgraph "FileSystemSSOT"
        G["OpenclawWorkspaceSoulFile"]
        H["OpenclawWorkspaceMemoryFile"]
        I["OpenclawDailyMemoryMarkdown"]
    end

    A --> D
    D --> E
    E --> G
    B --> H
    C --> F
    F --> I
    S --> I
```
Sources: [src/components/workspace/WorkspaceFilesPanel.tsx:30-52](), [src-tauri/src/commands/workspace.rs:9-20](), [src/lib/api/workspace.ts:20-56]()

### Hermes Memory and Configuration Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_MEM["MemoryToggles"]
        NL_LIMIT["CharacterBudgets"]
        NL_WEB["AgentDashboard"]
    end

    subgraph "CodeEntitySpace"
        CMD_TOGGLE["set_hermes_memory_enabled"]
        CMD_LIMIT["get_hermes_memory_limits"]
        CMD_PROBE["open_hermes_web_ui"]
        CMD_DASH["launch_hermes_dashboard"]
    end

    subgraph "ConfigurationSpace"
        YAML["HermesConfigYaml"]
        WEB["FastApiServer9119"]
        TERM["TerminalProcess"]
    end

    NL_MEM --> CMD_TOGGLE
    NL_LIMIT --> CMD_LIMIT
    NL_WEB --> CMD_PROBE
    CMD_TOGGLE --> YAML
    CMD_LIMIT --> YAML
    CMD_PROBE --> WEB
    CMD_DASH --> TERM
```
Sources: [src-tauri/src/hermes_config.rs:8-31](), [src-tauri/src/commands/hermes.rs:68-130](), [src/lib/api/hermes.ts:18-67]()

## Feature Comparison

| Feature | OpenClaw Workspace | Hermes Memory |
| :--- | :--- | :--- |
| **Primary Config** | Markdown Files (`.md`) | YAML (`config.yaml`) + Markdown |
| **Storage Path** | `~/.openclaw/workspace/` [src-tauri/src/commands/workspace.rs:61]() | `~/.hermes/` [src-tauri/src/hermes_config.rs:53]() |
| **Search** | Full-text (Daily Memory) [src-tauri/src/commands/workspace.rs:194]() | Via Hermes Web UI [src-tauri/src/commands/hermes.rs:98]() |
| **Persistence** | Atomic Text Write [src-tauri/src/commands/workspace.rs:148]() | Atomic YAML Write [src-tauri/src/hermes_config.rs:33]() |
| **API Entry** | `workspaceApi` [src/lib/api/workspace.ts:20]() | `hermesApi` [src/lib/api/hermes.ts:18]() |
| **Memory Kinds** | Whitelisted filenames [src-tauri/src/commands/workspace.rs:10]() | `USER`, `MEMORY` blobs [src/lib/api/hermes.ts:40]() |
| **Env Management** | `EnvPanel.tsx` [src/components/openclaw/EnvPanel.tsx:11]() | Via Web UI [src/lib/api/hermes.ts:11-14]() |

Sources: [src-tauri/src/commands/workspace.rs:10-20](), [src-tauri/src/hermes_config.rs:53-67](), [src/lib/api/hermes.ts:18-67](), [src-tauri/src/hermes_config.rs:115-120]()

---

