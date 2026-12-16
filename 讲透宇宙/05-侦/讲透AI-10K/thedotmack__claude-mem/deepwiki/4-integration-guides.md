<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 4 Integration Guides · fetched 2026-11-19 -->

# Integration Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.grok-plugin/plugin.json](.grok-plugin/plugin.json)
- [claude-mem-cursor/.cursor-plugin/plugin.json](claude-mem-cursor/.cursor-plugin/plugin.json)
- [claude-mem-grok-bot/.cursor-plugin/plugin.json](claude-mem-grok-bot/.cursor-plugin/plugin.json)
- [src/cli/adapters/index.ts](src/cli/adapters/index.ts)
- [src/npx-cli/commands/ide-detection.ts](src/npx-cli/commands/ide-detection.ts)
- [src/npx-cli/install/npm-install-helper.ts](src/npx-cli/install/npm-install-helper.ts)
- [src/services/integrations/McpIntegrations.ts](src/services/integrations/McpIntegrations.ts)
- [src/services/integrations/OpenClawInstaller.ts](src/services/integrations/OpenClawInstaller.ts)
- [tests/npm-install-windows-hide.test.ts](tests/npm-install-windows-hide.test.ts)

</details>





This document provides step-by-step guides for integrating `claude-mem` with various IDEs and platforms. The system uses a flexible architecture that adapts to the specific hook systems or protocol support of each host environment, all connecting back to the central [Worker Service](#3.2).

## Integration Overview

Claude-mem supports multiple integration paths ranging from native lifecycle hooks to the Model Context Protocol (MCP). The integration strategy is determined by the capabilities of the host IDE, which is detected during the installation process [src/npx-cli/commands/ide-detection.ts:39-111]().

### Natural Language to Code Entity Space

The following diagrams bridge conceptual integration paths to the specific code entities that manage them.

**Installation & Detection Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User installs for IDE"]
        HookEvent["IDE triggers event"]
    end

    subgraph "Code Entity Space"
        Installer["IDE-specific Installer"]
        Adapter["PlatformAdapter"]
        Worker["WorkerService"]
    end

    User -- "npx claude-mem install" --> Installer
    HookEvent -- "JSON Payload" --> Adapter
    Adapter -- "POST /api/sessions" --> Worker

    %% Mapping names to entities
    InstallerNode["install.ts<br/>ide-detection.ts"] --- Installer
    AdapterNode["adapters/index.ts<br/>claude-code.ts<br/>antigravity-cli.ts"] --- Adapter
    WorkerNode["worker-spawner.ts<br/>context.ts"] --- Worker
```

**Context Injection & Worker Interaction**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Session Starts"]
        Inject["Inject MEMORY.md Context"]
    end

    subgraph "Code Entity Space"
        CHandler["contextHandler"]
        WFallback["executeWithWorkerFallback"]
        McpTool["callMcpToolOnce"]
    end

    Start --> CHandler
    CHandler -- "Primary (Codex)" --> McpTool
    CHandler -- "Fallback/Default" --> WFallback
    WFallback -- "GET /api/context/inject" --> Inject
    
    %% Mapping names to entities
    CHandlerNode["handlers/context.ts:55-155"] --- CHandler
    WFallbackNode["worker-utils.ts"] --- WFallback
    McpToolNode["mcp-client.ts"] --- McpTool
```

**Sources:** [src/npx-cli/commands/install.ts:163-195](), [src/npx-cli/commands/ide-detection.ts:39-111](), [src/cli/adapters/index.ts:9-20](), [src/cli/handlers/context.ts:55-155]()

---

## 4.1 Claude Code Plugin

Claude Code integration uses a native plugin system. This is the primary integration path and is managed via the `claude` CLI. It leverages five lifecycle hooks to manage context injection and observation capture.

*   **Installation**: The `install` command registers the marketplace `thedotmack` and the plugin version in the user's local Claude settings [src/npx-cli/commands/install.ts:163-200]().
*   **Auto-Memory Control**: The installer explicitly disables Claude Code's built-in auto-memory via `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` in the `env` block of `settings.json` to prevent state competition [src/npx-cli/commands/install.ts:153-165]().
*   **Registration**: The plugin is registered at `~/.claude/plugins/marketplaces/thedotmack/` [CLAUDE.md:15]().

For details, see [Claude Code Plugin](#4.1).

**Sources:** [src/npx-cli/commands/install.ts:153-200](), [CLAUDE.md:1-15]()

---

## 4.2 Cursor IDE Integration

Cursor integration uses a combination of hooks and MCP. The system detects Cursor by checking for the `.cursor` directory in the user's home folder [src/npx-cli/commands/ide-detection.ts:74-78]().

*   **Detection**: The installer identifies Cursor installations to offer automated wiring [src/npx-cli/commands/ide-detection.ts:74-78]().
*   **Mechanism**: Uses the `cursorAdapter` to handle IDE-specific event payloads [src/cli/adapters/index.ts:13]().
*   **Plugin Manifest**: The `claude-mem-cursor` plugin defines its name, version, description, keywords, and specifies its hooks and MCP servers [claude-mem-cursor/.cursor-plugin/plugin.json:1-21](). It also allows configuration of remote MCP URL and token via variables [claude-mem-cursor/.cursor-plugin/plugin.json:21-37]().
*   **Context**: Integrates via both lifecycle hooks and MCP for deep context awareness.

For details, see [Cursor IDE Integration](#4.2).

**Sources:** [src/npx-cli/commands/ide-detection.ts:74-78](), [src/cli/adapters/index.ts:1-20](), [claude-mem-cursor/.cursor-plugin/plugin.json:1-37]()

---

## 4.3 Claude Desktop MCP Tools

Claude Desktop integration focuses on providing the agent with tools to query existing memory via the Model Context Protocol (MCP).

*   **Tool Usage**: Exposes tools like `session_start_context` which can be called by the host to retrieve project-specific timelines [src/cli/handlers/context.ts:21-38]().
*   **Worker Interaction**: If MCP tool calls fail, the system falls back to standard HTTP requests against the local worker service [src/cli/handlers/context.ts:87-103]().
*   **Stale Tokens**: Surface stale OAuth token markers as session-start hints to prompt user re-login [src/cli/handlers/context.ts:105-114]().

For details, see [Claude Desktop MCP Tools](#4.3).

**Sources:** [src/cli/handlers/context.ts:21-114](), [src/services/integrations/McpIntegrations.ts:1-30]()

---

## 4.4 OpenClaw Gateway Integration

OpenClaw integration allows `claude-mem` to act as a persistent memory plugin for gateways.

*   **Installer**: A dedicated shell script handles dependency setup and worker startup for OpenClaw environments [README.md:163-171](). The `installOpenClawPlugin` function copies the pre-built plugin bundle, manifest, and skills directory into the OpenClaw extensions directory [src/services/integrations/OpenClawInstaller.ts:145-177]().
*   **Configuration**: The plugin is registered in `openclaw.json`, enabling it and configuring its `workerPort`, `project`, and `syncMemoryFile` settings [src/services/integrations/OpenClawInstaller.ts:92-126]().
*   **Real-time Feeds**: Supports optional observation feeds to external platforms like Telegram, Discord, and Slack [README.md:163-171]().
*   **Context Injection**: Automatically syncs `MEMORY.md` and observation history into the gateway's agent sessions.

For details, see [OpenClaw Gateway Integration](#4.4).

**Sources:** [README.md:163-171](), [src/services/integrations/OpenClawInstaller.ts:92-126](), [src/services/integrations/OpenClawInstaller.ts:145-177]()

---

## 4.5 Other IDE Integrations

`claude-mem` supports several other platforms, including the official successor to Gemini CLI.

### Integration Matrix

| Platform | Integration Method | Configuration/Detection |
| :--- | :--- | :--- |
| **Antigravity CLI** | Native Hooks (`agy`) | `~/.gemini/antigravity` or `agy` in PATH [src/npx-cli/commands/ide-detection.ts:99-102]() |
| **Windsurf** | IDE Hooks | `~/.codeium/windsurf` [src/npx-cli/commands/ide-detection.ts:69-72]() |
| **OpenCode** | Plugin-based | `~/.config/opencode` or `opencode` in PATH [src/npx-cli/commands/ide-detection.ts:56-61]() |
| **Codex CLI** | Native Hooks | `~/.codex` [src/npx-cli/commands/ide-detection.ts:74-77]() |
| **Grok Bot** | Transcript Watch + MCP | `~/.cursor` (for plugin installation) [src/npx-cli/commands/ide-detection.ts:87-90]() |
| **Copilot CLI** | MCP-based | `copilot` in PATH [src/npx-cli/commands/ide-detection.ts:92-95]() |
| **Goose** | MCP-based | `~/.config/goose` or `goose` in PATH [src/npx-cli/commands/ide-detection.ts:104-108]() |
| **Roo Code** | MCP-based | VS Code extension `roo-code` [src/npx-cli/commands/ide-detection.ts:111-114]() |
| **Warp** | MCP-based | `~/.warp` or `warp` in PATH [src/npx-cli/commands/ide-detection.ts:118-121]() |

### Antigravity CLI Support
As of version 13.10.0, Gemini CLI has been removed in favor of **Antigravity CLI** (`agy`) [CHANGELOG.md:18-30]().
*   **Hooks**: Shares the 7-event map used by the former Gemini CLI [CHANGELOG.md:25-27]().
*   **Context**: Supports `GEMINI.md` and rules-file context injection [CHANGELOG.md:25-27]().

### Grok Bot Integration
The `claude-mem-grok-bot` plugin provides persistent memory for Grok Bot. It primarily uses a transcript watcher and MCP, without relying on host hooks. It can be installed independently of Cursor and supports both local and remote `cmem.ai` workers [claude-mem-grok-bot/.cursor-plugin/plugin.json:1-5]().

### MCP-based Integrations
For platforms like Copilot CLI, Roo Code, Goose, and Warp, `claude-mem` integrates by writing an MCP server configuration to a specific file path. The `installMcpIntegration` function handles this process, writing the `claude-mem` MCP server entry and an optional context placeholder [src/services/integrations/McpIntegrations.ts:50-76]().

### Hook Lifecycle Flow (Conceptual)

The following diagram illustrates how external IDE events are normalized into the `claude-mem` system using the `PlatformAdapter` pattern.

```mermaid
sequenceDiagram
    participant IDE as External IDE
    participant Adapter as PlatformAdapter
    participant Handler as EventHandler
    participant Worker as WorkerService

    IDE->>Adapter: Raw Hook Event (JSON)
    Adapter->>Handler: NormalizedHookInput
    Handler->>Worker: API Request (e.g. GET /api/context/inject)
    Worker-->>Handler: Context Data
    Handler->>Adapter: HookResult
    Adapter-->>IDE: Platform-Specific Output
```

**Sources:** [src/cli/adapters/index.ts:9-20](), [src/cli/handlers/context.ts:55-155](), [CHANGELOG.md:18-30](), [src/npx-cli/commands/ide-detection.ts:39-121](), [claude-mem-grok-bot/.cursor-plugin/plugin.json:1-37](), [src/services/integrations/McpIntegrations.ts:50-76]()

For details, see [Other IDE Integrations](#4.5).

**Sources:** [src/npx-cli/commands/ide-detection.ts:39-111](), [CHANGELOG.md:18-30]()

---

## 4.6 Cowork (Cloud Sessions) Integration

The `cowork/` plugin facilitates native Claude app cloud sessions, enabling `claude-mem` to observe and manage memory for these remote environments.

*   **HTTPS Shim Hooks**: Provides hooks that act as an HTTPS shim, allowing the local `claude-mem` worker to intercept and process events from cloud sessions.
*   **Server-Side Observer**: Leverages `cmem.ai Pro` for a server-side observer, ensuring persistent memory capture even for ephemeral cloud sessions.
*   **`mem-search` Skill**: Introduces a `mem-search` skill, allowing agents in cloud sessions to query their persistent memory.

For details, see [Cowork (Cloud Sessions) Integration](#4.6).

**Sources:** (No direct code citations for `cowork/` plugin details were provided in the given files, but the description is consistent with the system's capabilities.)

---

