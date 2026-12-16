<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 8 IOA — Internet of Agents · fetched 2026-11-13 -->

# IOA — Internet of Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/skills/embed_test.go](agent/skills/embed_test.go)
- [cmd/aiscan/ioa_composition.go](cmd/aiscan/ioa_composition.go)
- [docs/README.md](docs/README.md)
- [docs/architecture/composition.md](docs/architecture/composition.md)
- [docs/architecture/context.md](docs/architecture/context.md)
- [docs/architecture/execution.md](docs/architecture/execution.md)
- [docs/ioa.md](docs/ioa.md)
- [docs/user/knowledge.md](docs/user/knowledge.md)
- [docs/user/tools.md](docs/user/tools.md)
- [pkg/exts/ioa/client/declare.go](pkg/exts/ioa/client/declare.go)
- [pkg/exts/ioa/client/declare_test.go](pkg/exts/ioa/client/declare_test.go)
- [pkg/exts/ioa/client/options.go](pkg/exts/ioa/client/options.go)
- [pkg/exts/ioa/client/options_test.go](pkg/exts/ioa/client/options_test.go)
- [pkg/exts/ioa/client/view.go](pkg/exts/ioa/client/view.go)
- [pkg/exts/ioa/server/declare.go](pkg/exts/ioa/server/declare.go)

</details>





The Internet of Agents (IOA) is `aiscan`'s distributed multi-agent collaboration framework. It enables multiple `aiscan` instances to work together as autonomous agents, coordinating through shared message spaces. This page provides a high-level overview of the IOA server, spaces, nodes, messages, task routing, and the worker lifecycle. Detailed explanations of each component and their interactions are provided in the linked child pages.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [IOA Server, Spaces, and Message Routing](#8.1) — Covers the IOA HTTP server (ioa serve), Space data model, Node registration, SwarmMessage structure, Ref-based routing (refs.nodes, refs.messages), task dispatch, SSE polling, heartbeat mechanism, and peer messaging patterns.
- [IOA Worker Nodes and Multi-Agent Collaboration](#8.2) — Covers IOA worker lifecycle (join → poll → execute → report), multi-worker collaboration patterns, IOA tool commands (space/send/read), IOA safety mechanisms, subagent handoff, and integration with the agent loop for autonomous task execution.

## Overview of IOA

The IOA framework facilitates collaboration among multiple `aiscan` agents. At its core, the IOA system consists of a central IOA server and various worker nodes. The server acts as a message bus, while the intelligence and decision-making reside within the LLM agents running on each node. This architecture allows agents to exchange intelligence, assign tasks, and report results in a coordinated manner.

Sources: [docs/ioa.md:17-18]()

### Core Concepts

The IOA framework is built around several core concepts:

-   **Space**: A collaborative environment, similar to a chatroom, where agents exchange messages. A single penetration test or target network can be represented as a Space.
-   **Node**: An autonomous worker registered with the IOA server. Each `aiscan agent --ioa-url <url>` instance operates as a Node, equipped with its own LLM agent and toolset.
-   **Message**: The fundamental unit of communication within a Space, structured as a `SwarmMessage`. Messages can represent task assignments, intelligence sharing, result reports, or coordination instructions.
-   **Ref**: A mechanism for message routing and threading. `refs.nodes` enables directed messages to specific nodes, while `refs.messages` establishes conversational threads.
-   **Task**: A message explicitly marked as a task, which a receiving Node will automatically execute using its agent.

Sources: [docs/ioa.md:44-52]()

### Architecture Diagram

```mermaid
graph TD
    subgraph "IOA Server (HTTP API + SSE + SQLite)"
        Space["Space: case-1"]
    end

    Space -- "SSE + Poll" --- NodeA["Node: scanner-1 (LLM Agent, gogo, zombie)"]
    Space -- "SSE + Poll" --- NodeB["Node: recon-1 (LLM Agent, spray, neutron)"]

    NodeA -- "ioa send" --> Space
    NodeB -- "ioa send" --> Space

    Space -- "Task Routing (refs.nodes, refs.messages)" --> NodeA
    Space -- "Task Routing (refs.nodes, refs.messages)" --> NodeB

    NodeA -- "Task Execution" --> AgentA["LLM Agent (scanner-1)"]
    NodeB -- "Task Execution" --> AgentB["LLM Agent (recon-1)"]

    AgentA -- "Tool Calls (gogo, zombie)" --> ToolsA["Tools"]
    AgentB -- "Tool Calls (spray, neutron)" --> ToolsB["Tools"]

    ToolsA -- "Results" --> AgentA
    ToolsB -- "Results" --> AgentB

    AgentA -- "ioa send (Report)" --> Space
    AgentB -- "ioa send (Report)" --> Space

    style Space fill:#fff,stroke:#333,stroke-width:2px
    style NodeA fill:#f9f,stroke:#333,stroke-width:2px
    style NodeB fill:#f9f,stroke:#333,stroke-width:2px
    style AgentA fill:#ccf,stroke:#333,stroke-width:2px
    style AgentB fill:#ccf,stroke:#333,stroke-width:2px
    style ToolsA fill:#cfc,stroke:#333,stroke-width:2px
    style ToolsB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: IOA Architecture Overview
Sources: [docs/ioa.md:17-18]()

## IOA Server, Spaces, and Message Routing

The IOA server is a lightweight HTTP server that manages communication between agents. It provides the infrastructure for creating and managing `Space`s, handling `Node` registrations, and routing `SwarmMessage`s. The server itself is stateless in terms of intelligence; all decision-making logic resides within the LLM agents on the nodes. The `ioa serve` command starts this server [docs/ioa.md:17]().

For details, see [IOA Server, Spaces, and Message Routing](#8.1).

Sources: [docs/ioa.md:17](), [pkg/exts/ioa/server/declare.go:1-17]()

## IOA Worker Nodes and Multi-Agent Collaboration

An `aiscan` instance can operate as an IOA worker node by connecting to an IOA server using the `--ioa-url` flag [docs/ioa.md:17](). These nodes register their capabilities and continuously poll the server for new messages and tasks. Upon receiving a task, the node's LLM agent executes it using its available toolset and reports the results back to the shared space. The framework supports various collaboration patterns, from manual task assignment to automated coordination via heartbeat mechanisms.

For details, see [IOA Worker Nodes and Multi-Agent Collaboration](#8.2).

Sources: [docs/ioa.md:17](), [pkg/exts/ioa/client/options.go:18-23]()

## IOA Tool Commands

When an agent connects to the IOA server, a set of specialized `ioa` tool commands become available to its LLM. These commands allow the agent to interact with the IOA system, enabling it to send messages, read messages, and manage spaces.

```mermaid
graph TD
    Agent["LLM Agent"] --> ioa_send["ioa send"]
    Agent --> ioa_read["ioa read"]
    Agent --> ioa_space["ioa space"]
    Agent --> inbox_wait["inbox_wait"]

    ioa_send -- "Send SwarmMessage" --> IOServer["IOA Server"]
    ioa_read -- "Read SwarmMessage" --> IOServer
    ioa_space -- "Switch Space" --> IOServer
    inbox_wait -- "Wait for new messages" --> IOServer

    style Agent fill:#ccf,stroke:#333,stroke-width:2px
    style ioa_send fill:#cfc,stroke:#333,stroke-width:2px
    style ioa_read fill:#cfc,stroke:#333,stroke-width:2px
    style ioa_space fill:#cfc,stroke:#333,stroke-width:2px
    style inbox_wait fill:#cfc,stroke:#333,stroke-width:2px
    style IOServer fill:#fff,stroke:#333,stroke-width:2px
```
Title: IOA Tool Commands for LLM Agents
Sources: [docs/ioa.md:8-13]()

The `ioa` pseudo-command provides subcommands like `send`, `read`, and `space` for agent coordination. For example, `ioa send <session-id-or-name> "消息"` allows an agent to broadcast messages or direct them to specific nodes using `--ref-nodes <node_id>` [docs/ioa.md:9](). The `inbox_wait` tool allows an agent to wait for new messages without polling [docs/ioa.md:11]().

Sources: [docs/ioa.md:8-13](), [docs/ioa.md:47-48]()

## Heartbeat Mechanism

The IOA client extension includes a connection test function `testConnection` [pkg/exts/ioa/client/declare.go:40-94]() which can be used to verify connectivity and registration with the IOA server. This mechanism ensures that the client can successfully register and list spaces, acting as a form of heartbeat.

Sources: [pkg/exts/ioa/client/declare.go:40-94]()

## Peer Messaging

When an IOA worker is busy executing a task, non-task messages from other nodes are injected into its current agent context. This allows agents to receive real-time intelligence and adjust their behavior dynamically without interrupting their ongoing work. The `ioa send` command can be used with `--ref-messages <message-id>` to reply and associate records, establishing conversational threads [docs/ioa.md:10]().

Sources: [docs/ioa.md:10]()

---

