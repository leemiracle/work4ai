<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 7 Agent Engine and CLI · fetched 2026-11-19 -->

# Agent Engine and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/template-cli-build-windows-arm64.yml](.github/workflows/template-cli-build-windows-arm64.yml)
- [build-tui.sh](build-tui.sh)
- [docs/README.md](docs/README.md)
- [docs/src/pages/docs/agent/adk-nightly.mdx](docs/src/pages/docs/agent/adk-nightly.mdx)
- [docs/src/pages/docs/agent/cli.mdx](docs/src/pages/docs/agent/cli.mdx)
- [docs/src/pages/docs/agent/context.mdx](docs/src/pages/docs/agent/context.mdx)
- [docs/src/pages/docs/agent/files.mdx](docs/src/pages/docs/agent/files.mdx)
- [docs/src/pages/docs/agent/index.mdx](docs/src/pages/docs/agent/index.mdx)
- [docs/src/pages/docs/agent/project-config.mdx](docs/src/pages/docs/agent/project-config.mdx)
- [docs/src/pages/docs/agent/quickstart.mdx](docs/src/pages/docs/agent/quickstart.mdx)
- [docs/src/pages/docs/agent/run-modes.mdx](docs/src/pages/docs/agent/run-modes.mdx)
- [docs/src/pages/docs/agent/slash-commands.mdx](docs/src/pages/docs/agent/slash-commands.mdx)
- [protocol/schema.json](protocol/schema.json)
- [scripts/install-jan-agent.ps1](scripts/install-jan-agent.ps1)
- [scripts/install-jan-agent.sh](scripts/install-jan-agent.sh)
- [src-tauri/jan-cli/src/main.rs](src-tauri/jan-cli/src/main.rs)
- [src-tauri/jan-cli/tests/stream_json_init.rs](src-tauri/jan-cli/tests/stream_json_init.rs)
- [src-tauri/src/core/agent/commands.rs](src-tauri/src/core/agent/commands.rs)
- [src-tauri/src/core/agent/compaction.rs](src-tauri/src/core/agent/compaction.rs)
- [src-tauri/src/core/agent/events.rs](src-tauri/src/core/agent/events.rs)
- [src-tauri/src/core/agent/global_config.rs](src-tauri/src/core/agent/global_config.rs)
- [src-tauri/src/core/agent/loop.rs](src-tauri/src/core/agent/loop.rs)
- [src-tauri/src/core/agent/mod.rs](src-tauri/src/core/agent/mod.rs)
- [src-tauri/src/core/agent/prefix_stability.rs](src-tauri/src/core/agent/prefix_stability.rs)
- [src-tauri/src/core/agent/project.rs](src-tauri/src/core/agent/project.rs)
- [src-tauri/src/core/agent/request_headers.rs](src-tauri/src/core/agent/request_headers.rs)
- [src-tauri/src/core/agent/subagent.rs](src-tauri/src/core/agent/subagent.rs)
- [src-tauri/src/core/cli/mod.rs](src-tauri/src/core/cli/mod.rs)
- [src-tauri/src/core/cli/protocol_schema.rs](src-tauri/src/core/cli/protocol_schema.rs)
- [src-tauri/src/core/cli/run_report.rs](src-tauri/src/core/cli/run_report.rs)
- [src-tauri/src/core/cli/stream_input.rs](src-tauri/src/core/cli/stream_input.rs)
- [src-tauri/src/core/cli/telemetry.rs](src-tauri/src/core/cli/telemetry.rs)
- [src-tauri/src/core/cli/tui.rs](src-tauri/src/core/cli/tui.rs)
- [src-tauri/src/core/cli/updater.rs](src-tauri/src/core/cli/updater.rs)

</details>



## Purpose and Scope

This page provides an architectural overview of the Rust-based agent engine and the headless `jan-cli` binary. Jan’s agent system powers autonomous coding and workspace tasks across both the desktop client and headless environments. It encompasses the core orchestration loop, subagent dispatch, multi-turn compaction, capability-based tool sandboxing, an interactive terminal user interface (TUI), and JSON-RPC / NDJSON protocols for external Agent Development Kits (ADKs).

This is a parent page. Detailed technical specifications, low-level protocol structures, and implementation sub-systems are delegated to the child pages listed throughout.

Sources: [src-tauri/jan-cli/src/main.rs:1-56](), [src-tauri/src/core/agent/mod.rs:1-73]()

---

## Architecture and Sub-systems

The agent engine bridges user prompts to local or remote AI models, executing tools safely through isolated system boundaries. The following diagram maps user-facing concepts to their concrete code entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["Headless CLI / TUI"]
        Loop["Orchestration Loop"]
        Sub["Subagents"]
        Tools["Tool Sandboxing"]
    end

    subgraph "Code Entity Space"
        MainFile["jan_cli::main() <br/> src-tauri/jan-cli/src/main.rs"]
        OrchLoop["run_orchestration_steered() <br/> src-tauri/src/core/agent/loop.rs"]
        SubDef["SubagentDefinition <br/> src-tauri/src/core/agent/subagent.rs"]
        Gate["PermissionRegistry <br/> tauri_plugin_agent_tools::tools::gate"]
    end

    CLI --> MainFile
    Loop --> OrchLoop
    Sub --> SubDef
    Tools --> Gate
```
Sources: [src-tauri/jan-cli/src/main.rs:1-56](), [src-tauri/src/core/agent/loop.rs:61-64](), [src-tauri/src/core/agent/subagent.rs:102-110]()

---

## 7.1 Agent Orchestration Loop

The agent orchestration loop manages turn execution, upstream LLM streaming, and state updates. It evaluates model responses, processes tool invocation batches, tracks token metrics, and handles session compaction when token ceilings are approached. 

For a deep dive into `run_orchestration_steered`, `StreamEvent` wire specifications, tool invocation batches, the permission registry, prefix stability, and run reports, see [Agent Orchestration Loop](#7.1).

```mermaid
sequenceDiagram
    participant User as "Terminal / CLI"
    participant Loop as "run_orchestration_steered <br/> src-tauri/src/core/agent/loop.rs"
    participant LLM as "upstream_client <br/> src-tauri/src/core/agent/upstream.rs"
    participant Tools as "PermissionRegistry <br/> src-tauri/src/core/agent/loop.rs"

    User->>Loop: "Task / Prompt Submission"
    Loop->>LLM: "stream_openai_chat_completions()"
    LLM-->>Loop: "StreamEvent::Token / ToolCall"
    Loop->>Tools: "Check Permission Gates"
    Tools-->>Loop: "PermissionDecision::AllowOnce"
    Loop-->>User: "RunReport & StreamEvent::Done"
```
Sources: [src-tauri/src/core/agent/loop.rs:61-64](), [src-tauri/src/core/agent/upstream.rs:23-29]()

---

## 7.2 Subagents, Skills, and Plugins

Subagents provide specialized system prompts and restricted tool allowlists for discrete subtasks. They are loaded via TOML definitions spanning user, project, plugin, and builtin scopes. Alongside subagents, skill hubs parse skill markdown files to extend capabilities dynamically.

For details on subagent definition registries, builtin subagents (`explore`, `review`, `research`, `general`), git integration, and the plugin system, see [Subagents, Skills, and Plugins](#7.2).

Sources: [src-tauri/src/core/agent/subagent.rs:25-39](), [src-tauri/src/core/agent/project.rs:45-49]()

---

## 7.3 Terminal UI (TUI)

The interactive console (`jan` bare command) provides a rich terminal experience built on `ratatui` and crossterm. It features raw terminal mode setup, Kitty keyboard protocol enhancements, live markdown rendering, syntax highlighting, theme resolution, and find/motion navigation.

For a full description of the TUI architecture, raw terminal modes, themes, vibe settings, keybindings, and snapshot testing, see [Terminal UI (TUI)](#7.3).

Sources: [src-tauri/src/core/cli/tui.rs:1-35](), [src-tauri/src/core/cli/tui.rs:83-135]()

---

## 7.4 Agent Tools Plugin and Sandboxing

The `tauri-plugin-agent-tools` crate provides the underlying execution primitives for filesystem writes, process spawning, command scanning, and permission gates. It implements sandboxing mechanisms such as OS jails and Windows AppContainer isolation to restrict workspace modifications.

For details on tool handlers, process execution, security gates, jail configurations, and the guest-JS API, see [Agent Tools Plugin and Sandboxing](#7.4).

Sources: [src-tauri/src/core/agent/loop.rs:88-90](), [src-tauri/src/core/cli/tui.rs:66-68]()

---

## 7.5 Agent RPC Protocol and ADK

Headless integrations and external language environments communicate with Jan via a structured JSON-RPC / NDJSON protocol (`protocol/rpc-schema.json`). The Agent Development Kits (ADKs) for JavaScript and Python wrap this protocol to drive sessions, streamed turns, and host-provided tools.

For information on the wire specification, RPC message routing, and client bindings, see [Agent RPC Protocol and ADK](#7.5).

Sources: [src-tauri/src/core/cli/rpc.rs:1-25](), [protocol/schema.json:1-1]()

---

## 7.6 CLI Authentication and Telemetry

The CLI manages authentication workflows (including device authorization and keyring storage), model catalog and capability resolution, automatic self-updates, and opt-in OpenTelemetry (OTLP) data exports.

For details on login state handling, provider credential fallback chains, capability discovery, and telemetry pipelines, see [CLI Authentication and Telemetry](#7.6).

Sources: [src-tauri/src/core/cli/auth.rs:1-1](), [src-tauri/src/core/cli/telemetry.rs:1-1]()

---

## 7.7 Cowork Workspace

The Cowork workspace provides an agent-driven, multi-task session interface within the web application. It handles subagent dispatch, turn management across parallel sub-tasks, task panels, and session persistence.

For a full review of the Cowork route implementation and session state management, see [Cowork Workspace](#7.7).

Sources: [docs/src/pages/docs/agent/cli.mdx:1-30]()

---

