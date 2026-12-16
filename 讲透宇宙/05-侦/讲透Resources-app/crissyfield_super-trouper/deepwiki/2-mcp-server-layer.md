<!-- source: DeepWiki mcp.deepwiki.com · repo crissyfield/super-trouper · page 2 MCP Server Layer · fetched 2026-11-16 -->

# MCP Server Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcpserver/server.go](internal/mcpserver/server.go)
- [internal/mcpserver/status.go](internal/mcpserver/status.go)

</details>



The `internal/mcpserver` package implements a stateful Model Context Protocol (MCP) server that exposes Frida dynamic instrumentation capabilities [internal/mcpserver/server.go:17-30]() as interactive tools for coding agents. It wraps a `frida.Manager` [internal/mcpserver/server.go:20]() and a `codeshare.CodeShare` client [internal/mcpserver/server.go:21](), registering dozens of tools across device management, process inspection, session evaluation, pattern matching, and script execution [internal/mcpserver/server.go:67-78]().

This parent page provides a high-level overview of the server layout, state handling, and tool groups. For detailed information on specific tool implementations, refer to the child sections below.

---

### Diagram 1: MCP Tool-Group Registration & Dispatch Architecture

```mermaid
graph TD
  subgraph "Natural Language Space"
    A1["Connect Device Request"]
    A2["Version Status Request"]
    A3["Evaluate TypeScript Request"]
  end

  subgraph "Code Entity Space"
    B1["addDevicesTools() internal/mcpserver/server.go"]
    B2["addStatusTools() internal/mcpserver/status.go"]
    B3["addSessionsTools() internal/mcpserver/server.go"]
    C1["MCPServer.fridaVersion() internal/mcpserver/status.go"]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  B2 --> C1
```
*Sources: [internal/mcpserver/server.go:67-78](), [internal/mcpserver/status.go:20-33]()*

---

## 2.1 Server State & Handle Management

The core of the server is the `MCPServer` struct, which maintains thread-safe state maps for active devices, sessions, scripts, and managed pattern projects [internal/mcpserver/server.go:17-30](). Access to these maps is guarded by a `sync.Mutex` [internal/mcpserver/server.go:22](). When the server shuts down via `Close`, it systematically tears down all running scripts, pattern modules, evaluation engines, sessions, and connected devices in reverse dependency order [internal/mcpserver/server.go:88-152]().

For details, see [Server State & Handle Management](#2.1).

---

### Diagram 2: MCPServer State & Teardown Flow

```mermaid
graph TD
  subgraph "Code Entity Space"
    S["MCPServer internal/mcpserver/server.go"]
    M["frida.Manager internal/frida/manager.go"]
    D["deviceState internal/mcpserver/server.go"]
    Ses["sessionState internal/mcpserver/server.go"]
    Scrp["scriptState internal/mcpserver/server.go"]
    Cls["MCPServer.Close() internal/mcpserver/server.go"]
  end

  S -->|holds| M
  S -->|guards| D
  S -->|guards| Ses
  S -->|guards| Scrp
  Cls -->|teardown| Scrp
  Cls -->|teardown| Ses
  Cls -->|teardown| D
```
*Sources: [internal/mcpserver/server.go:17-30](), [internal/mcpserver/server.go:88-152]()*

---
*Sources: [internal/mcpserver/server.go:17-152]()*

---

## 2.2 Device, Process & Application Tools

This group exposes functionality for discovering physical, local, or remote Frida devices, establishing persistent connections via idempotency keys, and inspecting targets. Tools include `device_list`, `device_connect`, `device_disconnect`, `device_params`, `device_spawn`, `device_resume`, `device_kill`, `process_list`, `app_list`, `app_find`, and `app_frontmost` [internal/mcpserver/server.go:69-74]().

For details, see [Device, Process & Application Tools](#2.2).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.3 Session, Memory, Module & Thread Tools

Once a process or application target is selected, these tools allow agents to interact with the target runtime. Tools cover session management (`session_attach`, `session_detach`, `session_eval`), low-level memory operations (`memory_read`, `memory_write`), binary analysis (`module_list`), and execution context tracking (`thread_list`) [internal/mcpserver/server.go:70-71,76-78]().

For details, see [Session, Memory, Module & Thread Tools](#2.3).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.4 Script & Package Tools

Agents can deploy custom instrumentation logic using script management tools (`script_create`, `script_load`, `script_unload`, `script_close`, `script_post`, `script_messages`, bridge listing) and manage workspace dependencies via package tools (`package_install`, `package_list`) [internal/mcpserver/server.go:72,75]().

For details, see [Script & Package Tools](#2.4).

*Sources: [internal/mcpserver/server.go:67-78]()*

---

## 2.5 Pattern Project Tools

Pattern projects allow structural memory pattern matching and binary analysis. Tools in this group (`pattern_create`, `pattern_read`, `pattern_list`, `pattern_delete`, `pattern_describe`, `pattern_decode`) manage persistent project structures stored under the workspace path [internal/mcpserver/server.go:35-44,73]().

For details, see [Pattern Project Tools](#2.5).

*Sources: [internal/mcpserver/server.go:33-44,73]()*

---

## 2.6 CodeShare & Status Tools

CodeShare tools (`codeshare_search`, `codeshare_popular`, `codeshare_project`) allow agents to query and retrieve community scripts from Frida CodeShare. Status tools (`frida_version`, `frida_documentation`) inspect the underlying linked Frida Core library version and provide references to the GumJS documentation [internal/mcpserver/server.go:68,77](), [internal/mcpserver/status.go:20-63]().

For details, see [CodeShare & Status Tools](#2.6).

*Sources: [internal/mcpserver/server.go:68,77](), [internal/mcpserver/status.go:20-63]()*

---

