<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 6 API and CLI Reference · fetched 2026-11-16 -->

# API and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/agent-automation.mdx](docs/next/website/src/content/docs/agent-automation.mdx)
- [docs/next/website/src/content/docs/cli-reference.mdx](docs/next/website/src/content/docs/cli-reference.mdx)
- [docs/next/website/src/content/docs/ja/agent-automation.mdx](docs/next/website/src/content/docs/ja/agent-automation.mdx)
- [docs/next/website/src/content/docs/ja/cli-reference.mdx](docs/next/website/src/content/docs/ja/cli-reference.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-automation.mdx](docs/next/website/src/content/docs/zh-cn/agent-automation.mdx)
- [docs/next/website/src/content/docs/zh-cn/cli-reference.mdx](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/cli.rs](src/cli.rs)
- [src/cli/agent.rs](src/cli/agent.rs)
- [src/cli/spec.rs](src/cli/spec.rs)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/cli/agents.rs](tests/cli/agents.rs)

</details>



Herdr provides a robust set of external interfaces designed for both interactive use and programmatic automation. The system follows a client/server architecture where the CLI communicates with a background server process via a Unix domain socket using a JSON-RPC 2.0-inspired protocol [docs/next/website/src/content/docs/cli-reference.mdx:6](). This page offers a high-level overview of these external interfaces.

## Purpose and Scope

This page serves as an overview of Herdr's external interfaces. As a parent page, it introduces the core concepts of the socket API, CLI command hierarchy, and agent automation features. For exhaustive technical details, request schemas, method definitions, and subcommand references, consult the respective child pages:
- [Socket API](#6.1) — Unix socket / named pipe JSON-RPC API: Method enum, framing, event subscriptions, protocol versioning, OpenAPI schema.
- [CLI Commands](#6.2) — All herdr subcommands, CLI spec, protocol guard, ApiClient usage.
- [Agent Automation API](#6.3) — herdr agent subcommands for scripting: start/prompt/send-keys/wait, agent.view, pane.wait_for_output.

---

## Interface Architecture

The primary entry point for all external interaction is the `herdr` binary. Depending on the arguments provided, it either starts a session server or acts as a client that dispatches requests to an existing server [src/cli/spec.rs:8-49]().

```mermaid
graph TD
    subgraph "ExternalInterfaces"
        CLI["herdr CLI"]
        Scripts["External Scripts/Tools"]
    end

    subgraph "TransportLayer"
        UDS["Unix Domain Socket<br/>HERDR_SOCKET_PATH"]
    end

    subgraph "ServerProcess"
        Dispatcher["API Request Dispatcher"]
        EH["EventHub Pub/Sub"]
        AppState["App State Orchestrator"]
    end

    CLI -->|"JSON-RPC"| UDS
    Scripts -->|"JSON-RPC"| UDS
    UDS --> Dispatcher
    Dispatcher --> AppState
    AppState --> EH
    EH -->|"Events"| UDS
```
**Diagram Title: Herdr Client-Server Communication Flow**  
Sources: [src/api/mod.rs:9-10](), [src/cli/spec.rs:8-49]()

---

## Socket API (JSON-RPC)

The Socket API is the low-level foundation for all Herdr communication. It uses line-delimited JSON objects sent over a Unix domain socket for protocol framing and transport [tests/api_ping.rs:178-182](). The socket path location is controlled by the active socket path resolution logic [src/api/mod.rs:34-36]().

### Key Concepts
- **Request/Response Framing**: Each request is a JSON object with a unique `id` and a `method` name string specifying the action, along with associated `params` [src/api/schema.rs:37-41]().
- **Method Dispatch**: The server supports a comprehensive set of methods organized in dot notation (e.g., `workspace.create`, `agent.prompt`, `pane.split`) [src/api/schema.rs:61-125]().
- **Event Subscriptions**: Clients can subscribe to real-time events such as workspace changes, tab updates, pane output, and agent state changes via event subscription mechanisms [src/api/mod.rs:9-10]().

For details on framing, method enums, event subscription usage, versioning guarantees, and protocol schema, see [Socket API](#6.1).

**Sources:** [src/api/mod.rs:9-36](), [src/api/schema.rs:37-125](), [tests/api_ping.rs:178-182]()

---

## CLI Command Hierarchy

The `herdr` CLI wraps the socket API to provide a human-usable and script-friendly interface for all server operations. It dispatches subcommands to perform actions reflecting the internal resource hierarchy: server, workspace, tab, pane, agent, machine, plugin, and more [src/cli/spec.rs:32-49]().

```mermaid
graph TD
    herdr["herdr binary"]
    herdr --> server_cmd["server"]
    herdr --> workspace_cmd["workspace"]
    herdr --> tab_cmd["tab"]
    herdr --> pane_cmd["pane"]
    herdr --> agent_cmd["agent"]
    herdr --> machine_cmd["machine"]

    server_cmd --> server_stop["stop / reload-config"]
    workspace_cmd --> workspace_create["create / list / focus / rename / close"]
    tab_cmd --> tab_create["create / list / focus / rename / close"]
    pane_cmd --> pane_split["split / move / resize / swap / zoom / read"]
    agent_cmd --> agent_wait["start / prompt / wait / rename / focus"]
    machine_cmd --> machine_list["list / add / remove"]
```
**Diagram Title: Herdr CLI Command Hierarchy**  
Sources: [src/cli/spec.rs:32-49]()

The CLI uses the `ApiClient` abstraction to manage socket connections, apply protocol version checks, and serialize requests [src/cli.rs:5-6](). Commands support routing to remote endpoints and saved SSH machines with a `--machine` flag, facilitating distributed multi-machine control [docs/next/website/src/content/docs/cli-reference.mdx:72-81]().

For authoritative command and flag references, usage examples, and CLI protocol guard rules, see [CLI Commands](#6.2).

**Sources:** [docs/next/website/src/content/docs/cli-reference.mdx:72-81](), [src/cli.rs:5-6](), [src/cli/spec.rs:32-49]()

---

## Agent Automation API

A specialized subset of the CLI and Socket API targets AI coding agents and automation workflows. This Agent Automation API empowers external scripts and agents to inspect terminal contents, send inputs, and manage agent lifecycle programmatically [docs/next/website/src/content/docs/agent-automation.mdx:6-7]().

### Key Features
- **State Observation**: Read pane text output or wait for specific output patterns via `pane.read` and `agent.wait`, enabling state-driven automation [docs/next/website/src/content/docs/agent-automation.mdx:63-70]().
- **Input Injection**: Send synthesized key sequences or text inputs to agents or panes precisely using `agent.send_keys` and input configuration methods [docs/next/website/src/content/docs/agent-automation.mdx:63-70]().
- **Lifecycle Management**: Launch supported agents inside panes (`agent.start`), query their status (`working`, `idle`, `blocked`, `done`), and rename/focus agents for integration with UI and workflows [docs/next/website/src/content/docs/agent-automation.mdx:44-46](), [src/api/schema.rs:81-92]().
- **Agent Views**: Agents can declare dedicated view state within panes via `agent.view.set` and clear with `agent.view.clear` for enhanced UI presentation [src/api/schema.rs:87-88]().

For detailed scripting primitives, usage patterns, and the CLI's `agent` subcommand group, see [Agent Automation API](#6.3).

**Sources:** [docs/next/website/src/content/docs/agent-automation.mdx:6-46](), [docs/next/website/src/content/docs/agent-automation.mdx:63-70](), [src/api/schema.rs:81-92]()

---

# Summary Diagrams: Natural Language Space to Code Entity Space

The following diagrams bridge conceptual terms to code references in the API and CLI layers.

```mermaid
graph TD
    NL_Workspace["Natural Language: Workspace"] --> Code_Workspace["Code Entity: WorkspaceCreateParams, requests workspace.create, workspace.list"]
    NL_Tab["Tab"] --> Code_Tab["Tab methods and tab endpoints"]
    NL_Pane["Pane"] --> Code_Pane["PaneSplitParams, PaneSwapParams, pane.split, pane.read"]
    NL_Agent["Agent"] --> Code_Agent["AgentStartParams, AgentPromptParams, agent.start, agent.wait"]
```
**Diagram Title: Linking User Concepts to Core Code Entities**  
Sources: [src/api/schema.rs:37-125]()

```mermaid
graph TD
    NL_CLI["CLI Command"] --> Code_CLI["src/cli/spec.rs:command definition and dispatch"]
    NL_SocketAPI["Socket API"] --> Code_Socket["src/api/schema.rs:Request struct and Method enum"]
    NL_ApiClient["API Client"] --> Code_ApiClient["src/api/client.rs:ApiClient struct and error handling"]
    NL_AgentSub["Agent CLI"] --> Code_AgentSub["src/cli/agent.rs:run_agent_command"]
```
**Diagram Title: Linking Interface Concepts to Implementation Modules**  
Sources: [src/api/schema.rs:37-41](), [src/cli.rs:5-6](), [src/cli/agent.rs:20-65](), [src/cli/spec.rs:8-49]()

---

For more in-depth technical detail, please refer to the child pages:  
- [Socket API](#6.1)  
- [CLI Commands](#6.2)  
- [Agent Automation API](#6.3)

---

