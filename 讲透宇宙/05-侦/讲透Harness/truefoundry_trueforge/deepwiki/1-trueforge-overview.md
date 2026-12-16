<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 1 TrueForge Overview · fetched 2026-11-13 -->

# TrueForge Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [README.md](README.md)
- [docs/assets/architecture-dark.svg](docs/assets/architecture-dark.svg)
- [docs/assets/architecture-light.svg](docs/assets/architecture-light.svg)
- [docs/authentication/overview.mdx](docs/authentication/overview.mdx)
- [docs/chat-ui.mdx](docs/chat-ui.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/key-features/code-mode.mdx](docs/key-features/code-mode.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)

</details>



TrueForge is an open-source agent harness designed to bridge the gap between Large Language Models (LLMs) and production-ready autonomous agents [README.md:1-10](). It provides the runtime layer necessary to manage the agent execution loop, including model orchestration, tool routing, session persistence, and human-in-the-loop approvals [README.md:32-35]().

TrueForge is distributed as a set of npm packages and container images, offering three primary interfaces:
1. **Chat UI**: A bundled web application for interacting with and managing agents [introduction.mdx:69-76]().
2. **HTTP API**: A Hono-based REST API for programmatic control [introduction.mdx:60-67]().
3. **TypeScript SDK**: The `@truefoundry/trueforge-sdk` package for integrating agents into external applications [README.md:23-26]().

Sources: [README.md:1-35](), [introduction.mdx:60-76]()

### System Architecture

TrueForge follows a client-server architecture where the server orchestrates external "Bring Your Own" (BYO) resources like Model Providers (`ILLM`), MCP Servers (`RemoteMCP`), and Sandboxes (`DaytonaProvider`).

Title: TrueForge Component Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Client Space"
        UI["@truefoundry/trueforge-ui"]
        SDK["@truefoundry/trueforge-sdk"]
    end

    subgraph "Server Space (@truefoundry/trueforge)"
        API["Hono API Routes"]
        Orchestrator["AgentThreadOrchestrator"]
        Loop["Agent Execution Loop"]
    end

    subgraph "Resource Space (BYO)"
        Models["Model Providers ILLM / VercelAILLM"]
        MCP["MCP Servers RemoteMCP / LocalToolMCP"]
        Sandbox["Sandbox Providers DaytonaProvider"]
    end

    UI -- "SSE / REST" --> API
    SDK -- "SSE / REST" --> API
    API --> Orchestrator
    Orchestrator --> Loop
    Loop --> Models
    Loop --> MCP
    Loop --> Sandbox
```
Sources: [introduction.mdx:28-41](), [README.md:65-73](), [docs/assets/architecture-light.svg:1-72]()

### Deployment Modes

TrueForge supports two primary deployment topologies depending on the use case [README.md:75-79]():

| Mode | Best For | Storage | Infrastructure | Entrypoint |
| :--- | :--- | :--- | :--- | :--- |
| **Local** | Personal use, rapid prototyping | SQLite | None | `npx @truefoundry/trueforge` |
| **Hosted** | Team collaboration, production | Postgres | Postgres + Redis | Docker / Helm |

* **Local Mode**: Runs as a single process. Data is persisted in a local SQLite file [quickstart.mdx:12-19]().
* **Hosted Mode**: Designed for horizontal scalability. Redis is used for cross-replica peering to handle turn cancellations and stream handoffs across multiple server instances [docs/quickstart.mdx:29-46]().

For step-by-step instructions on running TrueForge locally or in hosted mode, see [Getting Started & Quickstart](#1.1).

Sources: [README.md:75-80](), [quickstart.mdx:7-46](), [introduction.mdx:77-88]()

### Key Concepts & Capabilities

TrueForge implements several advanced patterns for agentic workflows:

* **Sandbox-as-a-Tool**: Unlike harnesses that run the agent inside a container, TrueForge treats the sandbox as a tool. A sandbox (e.g., via `DaytonaProvider`) is only provisioned when the agent actually needs to execute code [introduction.mdx:54-58]().
* **MCP Integration**: TrueForge acts as a Model Context Protocol (MCP) host, allowing agents to connect to standardized tool servers for web searching, database access, or filesystem operations [README.md:44-44]().
* **Human Checkpoints**: The runtime supports `ask-user-questions` and explicit tool approval gates, pausing the execution loop until a user provides input via the UI or SDK [README.md:47-47]().
* **Context Engineering**: Built-in support for context compaction, sub-agents for task delegation, and large-result offloading to keep LLM context windows efficient [README.md:48-48]().

Sources: [README.md:38-52](), [introduction.mdx:7-16](), [introduction.mdx:43-58]()

### Monorepo Structure & Packages

TrueForge is managed as a pnpm workspace containing four published packages (`trueforge-core`, `trueforge`, `trueforge-sdk`, `trueforge-ui`), a private frontend app, and various supporting services [README.md:23-27]().

For a complete breakdown of the pnpm workspace layout, dependency graph, and build pipeline, see [Monorepo Structure & Package Dependency Graph](#1.2).

Sources: [README.md:23-27]()

### Detailed Architecture: Turn Execution Flow

This diagram maps the natural language runtime steps to specific classes and interfaces in the codebase.

Title: Turn Execution Sequence
```mermaid
sequenceDiagram
    participant U as "User / SDK"
    participant R as "Hono API Routes (packages/trueforge)"
    participant O as "AgentThreadOrchestrator"
    participant L as "Agent Execution Loop (trueforge-core)"
    participant S as "ISessionStore (SQLite/Postgres)"

    U->>R: "POST /v1/turns"
    R->>S: "Load SessionState"
    R->>O: "startTurn(turnRequest)"
    O->>L: "runIteration()"
    L->>L: "Assemble Context"
    L->>L: "Call LLM (ILLM Interface)"
    L->>L: "Handle Tool Calls (RemoteMCP)"
    L->>S: "Persist Events"
    L-->>U: "Stream SSE Events"
    L->>O: "Turn Complete"
```
Sources: [introduction.mdx:43-51](), [README.md:32-35]()

---

