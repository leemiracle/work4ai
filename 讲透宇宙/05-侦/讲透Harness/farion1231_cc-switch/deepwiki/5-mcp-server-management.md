<!-- source: DeepWiki mcp.deepwiki.com · repo farion1231/cc-switch · page 5 MCP Server Management · fetched 2026-11-13 -->

# MCP Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-manual/en/3-extensions/3.1-mcp.md](docs/user-manual/en/3-extensions/3.1-mcp.md)
- [docs/user-manual/ja/3-extensions/3.1-mcp.md](docs/user-manual/ja/3-extensions/3.1-mcp.md)
- [docs/user-manual/zh/3-extensions/3.1-mcp.md](docs/user-manual/zh/3-extensions/3.1-mcp.md)
- [src-tauri/src/mcp/pi.rs](src-tauri/src/mcp/pi.rs)
- [src-tauri/src/services/mcp.rs](src-tauri/src/services/mcp.rs)
- [src-tauri/src/services/mcp_connectivity.rs](src-tauri/src/services/mcp_connectivity.rs)
- [src-tauri/src/services/mcp_connectivity/tests.rs](src-tauri/src/services/mcp_connectivity/tests.rs)
- [src-tauri/tests/mcp_commands.rs](src-tauri/tests/mcp_commands.rs)
- [src-tauri/tests/support.rs](src-tauri/tests/support.rs)
- [src/components/mcp/UnifiedMcpPanel.tsx](src/components/mcp/UnifiedMcpPanel.tsx)
- [src/hooks/useMcpConnectivity.ts](src/hooks/useMcpConnectivity.ts)
- [src/lib/api/mcp.ts](src/lib/api/mcp.ts)
- [tests/components/UnifiedMcpPanel.test.tsx](tests/components/UnifiedMcpPanel.test.tsx)
- [tests/hooks/useMcpConnectivity.test.tsx](tests/hooks/useMcpConnectivity.test.tsx)

</details>



MCP (Model Context Protocol) Server Management provides a unified configuration and synchronization layer for Model Context Protocol servers across supported AI CLI tools (such as Claude Code, Codex, Gemini, OpenCode, Grok Build, Hermes, Pi, and MiniMax Code). The backend uses a single source of truth stored in the SQLite database via `McpService`, handling cross-platform serialization, format conversion, and selective live configuration synchronization based on application enablement flags [src-tauri/src/services/mcp.rs:10-26]().

**Scope**: This page serves as a high-level overview of MCP management. For in-depth technical details, see the respective child pages:
- [MCP Configuration System](#5.1) — Unified database tables, `McpServer` structures, and migration paths.
- [MCP UI Components](#5.2) — `UnifiedMcpPanel`, `McpFormModal`, `McpWizardModal`, and related components.
- [MCP Presets, Validation and Connectivity](#5.3) — Validation primitives, presets, command abstraction, and connectivity checks.
- [MCP Cross-Application Synchronization](#5.4) — Selective live file syncing and multi-app enablement rules.

---

## 5.1. MCP Configuration System

The configuration architecture consolidates disparate per-app MCP formats into a unified SQLite database table managed by `McpService` [src-tauri/src/services/mcp.rs:10-26](). Each server is represented by the `McpServer` structure containing an identifier, name, flexible JSON specification (`McpServerSpec`), and multi-app enablement mapping (`McpApps`) [src-tauri/src/app_config.rs:248-265]().

Title: MCP Service Architecture Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Unified Database Store"] --> ["Server Persistence"]
        ["Per-App Enablement Flags"] --> ["Selective Application Routing"]
    end

    subgraph "Code Entity Space [src-tauri/src/services/mcp.rs]"
        [McpService] --> [upsert_server]
        [McpService] --> [delete_server]
        [McpService] --> [toggle_app]
    end

    subgraph "Data Structures [src-tauri/src/app_config.rs]"
        [McpServer] --> [McpApps]
        [McpServer] --> ["server: serde_json::Value"]
    end

    ["Server Persistence"] -.-> [upsert_server]
    ["Selective Application Routing"] -.-> [toggle_app]
```
Sources: [src-tauri/src/services/mcp.rs:22-126](), [src-tauri/src/app_config.rs:248-265]()

For comprehensive details on database schemas, data structures, and legacy migration paths, see [MCP Configuration System](#5.1).

Sources: [src-tauri/src/services/mcp.rs:22-126]()

---

## 5.2. MCP UI Components

The frontend provides a centralized matrix interface (`UnifiedMcpPanel`) for managing, editing, and toggling MCP servers across tools [src/components/mcp/UnifiedMcpPanel.tsx:144-151](). React hooks like `useAllMcpServers` and `useToggleMcpApp` interact with Tauri IPC commands to maintain state synchronization, search filtering, and optimistic updates [src/hooks/useMcp.ts:10-94](), [src/lib/api/mcp.ts:116-143]().

For detailed documentation on `McpFormModal`, `McpWizardModal`, and panel layouts, see [MCP UI Components](#5.2).

Sources: [src/components/mcp/UnifiedMcpPanel.tsx:144-161](), [src/lib/api/mcp.ts:116-143]()

---

## 5.3. MCP Presets, Validation and Connectivity

CC Switch includes validation primitives, template presets, and an on-demand connectivity check service (`start_mcp_connectivity_checks` / `useMcpConnectivity`) to probe `stdio`, `http`, and `sse` transports [src-tauri/src/services/mcp_connectivity.rs:85-114](), [src/hooks/useMcpConnectivity.ts:28-130](). The backend validates command availability in system paths and handles format conversions between JSON and TOML [src-tauri/src/commands/mcp.rs:38-42]().

For details on presets, validation rules, command abstraction, and transport handshakes, see [MCP Presets, Validation and Connectivity](#5.3).

Sources: [src-tauri/src/services/mcp_connectivity.rs:85-114](), [src/hooks/useMcpConnectivity.ts:28-130]()

---

## 5.4. MCP Cross-Application Synchronization

Synchronization converts the unified database state into application-specific configuration files (such as `~/.claude.json`, `~/.codex/config.toml`, and `~/.pi/agent/mcp.json`) based on per-app enablement flags [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/pi.rs:160-169]().

Title: MCP Synchronization Flow Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Sync Enabled Servers"] --> ["JSON/TOML Transformation"]
        ["Selective Target Routing"] --> ["Atomic File Writes"]
    end

    subgraph "Code Entity Space [src-tauri/src/services/mcp.rs]"
        [McpService] --> [sync_server_to_apps]
        [McpService] --> [sync_server_to_app_no_config]
    end

    subgraph "App-Specific Adapters [src-tauri/src/mcp/]"
        [sync_single_server_to_claude] --> ["~/.claude.json"]
        [sync_single_server_to_codex] --> ["~/.codex/config.toml"]
        [pi::sync] --> ["~/.pi/agent/mcp.json"]
    end

    [sync_server_to_apps] -.-> [sync_server_to_app_no_config]
    [sync_server_to_app_no_config] -.-> [sync_single_server_to_claude]
    [sync_server_to_app_no_config] -.-> [pi::sync]
```
Sources: [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/claude.rs:40-47](), [src-tauri/src/mcp/pi.rs:160-169]()

For detailed documentation on application-specific adapters, conflict resolution, and atomic write mechanics, see [MCP Cross-Application Synchronization](#5.4).

Sources: [src-tauri/src/services/mcp.rs:163-194](), [src-tauri/src/mcp/pi.rs:160-169]()

---

