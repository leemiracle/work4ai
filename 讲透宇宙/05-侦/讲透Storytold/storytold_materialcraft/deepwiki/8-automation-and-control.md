<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 8 Automation and Control · fetched 2026-11-16 -->

# Automation and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the automation and control infrastructure in MaterialCraft (Layer 4), which enables external agents, CLI scripts, and remote clients to programmatically drive the engine, execute commands, inspect states, and render outputs without human UI intervention [docs/architecture.md:27-27](), [docs/target-app-parity.md:40-42](). 

MaterialCraft exposes its entire capability set uniformly across three distinct automation channels: Model Context Protocol (MCP) servers, JSON-lines RPC over stdio or TCP, and the desktop app's live control channel [docs/control-protocol.md:5-13]().

### Control Channels Overview

```mermaid
graph TD
    sub5["NaturalLanguageAgent"] -->|"MCPToolCall"| sub6["materialcraft-cli mcp"]
    sub1["ExternalProcess"] -->|"JSONLinesRPC"| sub2["materialcraft-cli serve"]
    sub3["GUIAutomationClient"] -->|"TCPControlChannel"| sub4["materialcraft --control"]
    sub6 --> sub7["CommandRegistry"]
    sub2 --> sub7
    sub4 --> sub7
    sub7 --> sub8["SessionEngine"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
**Sources:** `docs/control-protocol.md:5-23]`, `docs/architecture.md:27-31]`

---

## 8.1 MCP Server
The Model Context Protocol (MCP) server integration allows large language models and AI agents to interact directly with MaterialCraft through standardized tool definitions [docs/control-protocol.md:7-9](), [docs/architecture.md:27-27](). Powered by the `rmcp` crate, the MCP server translates high-level prompts into typed parameter schemas and dispatches them to an active session [docs/control-protocol.md:7-9]().

For details, see [MCP Server](#8.1).

**Sources:** `docs/control-protocol.md:7-9]`, `docs/architecture.md:27-27]`

---

## 8.2 JSON-lines RPC and Control Channel
MaterialCraft supports streaming remote procedure calls using newline-delimited JSON over standard input/output (`materialcraft-cli serve`) or TCP sockets (`materialcraft --control <port>`) [docs/control-protocol.md:10-16](). Connections are secured using token authentication via environment variables or restricted temporary token files [docs/control-protocol.md:14-20]().

For details, see [JSON-lines RPC and Control Channel](#8.2).

**Sources:** `docs/control-protocol.md:10-24]`, `docs/architecture.md:27-27]`

---

## 8.3 Headless Sessions, Sandboxing and Budgets
Automation tasks often run headlessly without a graphical context. The engine manages sandboxed workspace write roots, execution step budgets, and security constraints to ensure untrusted scripts cannot access unauthorized host resources [docs/control-protocol.md:7-9](), [docs/architecture.md:27-27]().

For details, see [Headless Sessions, Sandboxing and Budgets](#8.3).

**Sources:** `docs/control-protocol.md:7-9]`, `docs/architecture.md:27-27]`

---

### Session and Sandbox Execution Pipeline

```mermaid
graph TD
    sub9["AutomationRequest"] -->|"parse"| sub10["ControlProtocolHandler"]
    sub10 -->|"enforceSandbox"| sub11["WorkspaceSandboxRoot"]
    sub11 -->|"executeCommand"| sub12["SessionState"]
    sub12 -->|"cook"| sub13["EvalCookerPipeline"]
    sub13 -->|"writeOutputs"| sub14["TargetExportDir"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
**Sources:** `docs/control-protocol.md:5-23]`, `docs/architecture.md:33-47]`

---

