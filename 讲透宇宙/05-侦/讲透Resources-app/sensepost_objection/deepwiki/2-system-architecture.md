<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/utils/agent.py](objection/utils/agent.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the `objection` runtime mobile exploration framework's architecture. It details how the Python CLI host interacts with the TypeScript Frida agent, the RPC bridge connecting them, the global state management singletons, and the background job lifecycle system. 

As a parent page, this document summarizes high-level concepts and relationships. For deep technical details, implementation specifics, and code walkthroughs, refer to the dedicated child pages:
- [Command Line Interface](#2.1)
- [Agent System](#2.2)
- [Job Management](#2.3)
- [State Management and API Server](#2.4)

---

## Architecture Overview

Objection operates on a host-agent client-server model. A Python host process parses user input, maintains application and device state, and communicates via Frida's Inter-Process Communication (IPC) bridge to an injected JavaScript agent running inside the target mobile application process.

Title: "Objection Component Architecture and Code Entities"
```mermaid
graph TD
    User([User]) -->|"invokes"| CLI["cli() / objection/console/cli.py"]
    CLI -->|"references"| Cmds["COMMANDS / objection/console/commands.py"]
    CLI -->|"initializes"| AgentMgr["Agent / objection/utils/agent.py"]
    
    AgentMgr -->|"loads"| AgentJs["agent.js"]
    AgentJs -->|"exposes"| RpcExports["rpc.exports / agent/src/index.ts"]
    
    Cmds -->|"calls via"| Conn["StateConnection / objection/state/connection.py"]
    Conn -->|"get_api()"| RpcExports
    
    subgraph "Host Python Process"
        CLI
        Cmds
        AgentMgr
        Conn
    end
    
    subgraph "Target Mobile Process"
        AgentJs -->|"bridges via"| RpcExports
    end
```
Sources: [objection/console/cli.py](), [objection/console/commands.py](), [objection/utils/agent.py](), [objection/state/connection.py](), [agent/src/index.ts]()

---

## 2.1. Command Line Interface

The Command Line Interface serves as the primary user-facing control plane for objection, built on top of the Click library [objection/console/cli.py](). Commands are organized hierarchically within the `COMMANDS` dictionary [objection/console/commands.py:47](), supporting interactive REPL sessions powered by `prompt-toolkit`, dynamic tab-completions, command history tracking, and an integrated SQLite interactive client.

For detailed information on command parsing, REPL completion, help file resolution, and interactive shell integration, see [Command Line Interface](#2.1).

Sources: [objection/console/cli.py](), [objection/console/commands.py]()

---

## 2.2. Agent System

The Agent System manages the lifecycle of the Frida agent [objection/utils/agent.py:112](). It handles `AgentConfig` instantiation [objection/utils/agent.py:20](), device discovery across USB, network, and local transports, process spawning or attachment, script injection, and the aggregation of RPC exports spanning Android, iOS, environment inspection, memory manipulation, and background jobs [agent/src/index.ts:9]().

For detailed information on device discovery, compilation pipelines via `frida-compile`, and script injection workflows, see [Agent System](#2.2).

Sources: [objection/utils/agent.py](), [agent/src/index.ts]()

---

## 2.3. Job Management

Background tasks such as continuous method hooks, clipboard monitoring, and event listeners are governed by the Job Management system. The agent-side `Job` class tracks invocations, method implementations, and Interceptor replacements [agent/src/lib/jobs.ts:3](), while host-side state handlers manage the lifecycle, cleanup on exit via `atexit`, and synchronization between the host CLI and agent runtime.

Title: "State Singletons and API Server Routing"
```mermaid
graph TD
    CLI["CLI Commands / objection/console/commands.py"] -->|"reads/writes"| StateConn["state_connection / objection/state/connection.py"]
    CLI -->|"reads/writes"| AppState["app_state / objection/state/app.py"]
    CLI -->|"reads/writes"| DevState["device_state / objection/state/device.py"]
    
    FlaskAPI["Flask App / objection/state/api.py"] -->|"invokes route"| RpcInvoke["/rpc/invoke"]
    FlaskAPI -->|"invokes route"| RunOnce["/script/runonce"]
    
    RpcInvoke -->|"calls"| StateConn
    RunOnce -->|"calls"| StateConn
    
    subgraph "State Singletons"
        StateConn
        AppState
        DevState
    end
    
    subgraph "HTTP API Layer"
        FlaskAPI
        RpcInvoke
        RunOnce
    end
```
Sources: [objection/state/connection.py]()

For details on background job synchronization, execution flows, and job management CLI commands (`show`, `kill`), see [Job Management](#2.3).

Sources: [agent/src/lib/jobs.ts](), [objection/utils/agent.py]()

---

## 2.4. State Management and API Server

Objection relies on global state singletons—such as `StateConnection`, `DeviceState`, `AppState`, and `ApiState`—to maintain consistency across disparate command execution contexts. Additionally, a Flask-based HTTP API server (`create_app`, `/rpc/invoke`, `/script/runonce`) exposes these capabilities over a headless web interface, allowing programmatic interaction with the instrumentation session.

For detailed information on global state singletons, API routing, and HTTP server initialization, see [State Management and API Server](#2.4).

Sources: [objection/state/connection.py]()

---

