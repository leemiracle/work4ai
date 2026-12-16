<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 1 Overview · fetched 2026-12-14 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [contracts/agents-api/openapi.yaml](contracts/agents-api/openapi.yaml)
- [docs.json](docs.json)
- [docs/architecture.md](docs/architecture.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/development.md](docs/development.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/zh/architecture.md](docs/zh/architecture.md)
- [docs/zh/concepts.md](docs/zh/concepts.md)
- [docs/zh/development.md](docs/zh/development.md)
- [docs/zh/getting-started/index.md](docs/zh/getting-started/index.md)
- [packages/claude-sdk-adapter/README.md](packages/claude-sdk-adapter/README.md)
- [scripts/core-distribution-manifest.py](scripts/core-distribution-manifest.py)
- [scripts/core-distribution-manifest.test.py](scripts/core-distribution-manifest.test.py)
- [scripts/name-allowlist.json](scripts/name-allowlist.json)
- [scripts/native-harness-smoke.mjs](scripts/native-harness-smoke.mjs)

</details>



OpenAgentCore is an open-source, self-hosted implementation of the OpenAI Agents API, designed for running AI agents on your own infrastructure. It emphasizes a protocol-first architecture, ensuring modularity and replaceability of its core components. This page provides a high-level overview of OpenAgentCore's purpose, its architectural principles, and the organization of its codebase.

For detailed information on specific topics, please refer to the linked child pages.

## What is OpenAgentCore?

OpenAgentCore allows you to run AI agents using the familiar OpenAI Agents API, but on your own infrastructure. This means you can leverage existing OpenAI SDKs or plain HTTP calls by simply pointing them at your OpenAgentCore installation [README.md:19-20](). It supports various native harnesses like Codex, Claude Code, and MiniMax Code, and allows you to configure your preferred model provider [README.md:21-23]().

A key feature is its support for reusable compute and persistent workspaces. It recommends `microsandbox` with independent workspace storage, enabling idle sandboxes to suspend and resume on compatible nodes. Managed alternatives like E2B are also supported, alongside Docker and local Linux, macOS, or Windows machines [README.md:24-26](). The entire system is designed for replaceability, with sandboxes, workspace filesystems, harnesses, and model providers plugging in through defined protocols [README.md:27-28]().

Sources:
- [README.md:19-28]()

## Protocol-First Architecture

OpenAgentCore is built on a "protocol-first" and modular design philosophy [AGENTS.md:5](). This means that every interaction between components is governed by a precisely defined protocol, which includes a code interface, wire types, validators, and a corresponding documentation [AGENTS.md:20-21](). This approach ensures that components can be replaced or extended as long as they adhere to the specified protocol.

The architecture separates orchestration, compute, and native execution responsibilities. The `Core` service handles the API and durable state, `Sandbox Providers` manage compute resources, and `Workspace filesystem adapters` manage durable environment storage. A `Runtime` daemon prepares the execution environment and runs the selected `Harness`, which in turn manages the model and tool interaction loop [docs/architecture.md:5-6]().

### Architecture Diagram

The following diagram illustrates the high-level architecture and the primary protocols connecting its components.

```mermaid
flowchart TB
    App["Application / official SDK"] <-->|"Agents API /v1: HTTP and SSE"| Core
    Web["Web administrator console"] <-->|"Core API /core/v1"| Core
    Core["Core: authorization, configuration snapshots,<br/>orchestration and durable state"]
    Core --- DB[("PostgreSQL")]
    Core -->|"Sandbox Provider protocol"| SP["Sandbox Provider:<br/>microsandbox / E2B / Docker"]
    Core -->|"Workspace filesystem protocol"| FS["Workspace filesystem adapter: NFS"]
    SP -->|"Resolve external attachment"| FS
    FS -->|"Own durable storage"| Store[("Independent Environment storage")]
    SP -.->|"Provision compute and bootstrap Runtime"| R
    User["User-machine installer"] -.->|"Start Runtime"| R
    Core <-->|"Core–Runtime protocol:<br/>preparation, execution, events and receipts"| R
    subgraph Env["Environment: managed sandbox or user-owned machine"]
        R["Runtime daemon"] --> P["Workspace and capability preparation"]
        P -->|"Harness protocol"| A["Harness adapter"]
        A <-->|"Native SDK or protocol"| H["Native Harness: model and tool loop"]
        H <--> F["Workspace, tools and artifacts"]
    end
    F <-->|"Mount when the combination supports external storage"| Store
    H <-->|"Model API"| Model["Model provider"]
    H <-->|"MCP"| MCP["Local or remote MCP servers"]

    style App fill:#fff,stroke:#333,stroke-width:2px
    style Web fill:#fff,stroke:#333,stroke-width:2px
    style Core fill:#fff,stroke:#333,stroke-width:2px
    style DB fill:#fff,stroke:#333,stroke-width:2px
    style SP fill:#fff,stroke:#333,stroke-width:2px
    style FS fill:#fff,stroke:#333,stroke-width:2px
    style Store fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style Model fill:#fff,stroke:#333,stroke-width:2px
    style MCP fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- [docs/architecture.md:9-31]()

### Key Protocol Boundaries

OpenAgentCore defines clear protocol boundaries for each interaction:

| Boundary | Protocol Code | Protocol Documentation |
|---|---|---|
| Application–Core (`/v1`) | Official schema pinned by `contracts/agents-api/upstream.json` | [Agents API guide](docs/api/public-agent-api.md) |
| Web and operators–Core (`/core/v1`) | Route annotations in `services/core/internal/api/` | [Core administration API](contracts/agents-api/admin-api.md) |
| Nodes and daemons–Core (`/api/v1` HTTP routes) | Route annotations in `services/core/internal/api/` | [Machine connection API](contracts/agents-api/machine-api.md) |
| Core and sandbox nodes–Workspace filesystem | `services/core/internal/workspacefs/workspacefs.go` | [Workspace filesystem providers](docs/workspace-provider.md) |
| Core–Sandbox Provider | `services/core/internal/sandbox/sandbox_provider.go` | [Sandbox Provider guide](docs/sandbox-provider.md) |
| Core–sandbox node | `services/core/internal/sandbox/node/wire.go` | [Sandbox node protocol](contracts/agents-api/node-generation-protocol.md) |
| Provider–Runtime startup | `internal/runtimebootstrap/bootstrap.go` | [Runtime bootstrap](docs/runtime-bootstrap.md) |
| Core–Runtime wire | `internal/agentdaemon/proto/` | [Core–Runtime protocol](docs/runtime-protocol.md) |
| Runtime–Harness | `apps/daemon/internal/agent/harness.go` | [Harness onboarding](contracts/agents-api/harness-onboarding.md) |
| Harness–Model provider | `internal/modelprovider/config.go` | [Model execution](contracts/agents-api/model-execution.md) |

Sources:
- [AGENTS.md:26-37]()

## Repository Topology

The OpenAgentCore repository is structured to reflect its modular architecture. It contains the `Core` API and database, `Runtime` daemon, `Harness` and `Sandbox Provider` adapters, shared protocol packages, the Web administrator console, and their associated build and test tools [CONTRIBUTING.md:46-47](). Product applications, such as the `Parsar` example, are kept outside this core service boundary [CONTRIBUTING.md:47-48]().

### Main Components and Their Roles

*   **`services/core`**: This directory houses the main `Core` service, written in Go. It is responsible for authentication, configuration, scheduling turns, handling cancellations, and persisting resources and execution facts in PostgreSQL [docs/architecture.md:39]().
*   **`apps/daemon`**: Contains the `Runtime` daemon, which executes turns inside environments. It prepares the workspace and capabilities, manages session executors, and reports events and receipts back to `Core` [docs/architecture.md:43]().
*   **`apps/web`**: This is the React-based web administrator console. It allows administrators to configure and observe the OpenAgentCore installation through a server-side `Core` API connection [docs/architecture.md:46]().
*   **`packages`**: This directory holds shared packages, such as the `claude-sdk-adapter` [CONTRIBUTING.md:29]() and the `agents-client` TypeScript package [docs/development.md:42]().
*   **`contracts`**: Defines the public API specifications, including the `agents-api` (OpenAPI specification for `/v1` endpoints) [contracts/agents-api/openapi.yaml:1-7]() and `admin-api` (for `/core/v1` endpoints) [README.md:33]().
*   **`deploy`**: Contains scripts and configurations related to deployment, including `install.sh` and `install.ps1` for installation [README.md:48-55](), and `node` for node installer payloads [CONTRIBUTING.md:37]().

### Repository Boundary and Name Guard

The repository enforces a strict boundary between the core execution services and product applications. `Core` must build, deploy, and run independently of product services, frontends, and databases [CONTRIBUTING.md:49](). Applications interact with `Core` only through the public API boundary [CONTRIBUTING.md:50]().

A name guard mechanism is in place to prevent the accidental introduction of retired or internal names into public interfaces. The `scripts/name-allowlist.json` file defines regular expressions for allowed names in specific file paths, along with reasons for their inclusion [scripts/name-allowlist.json:1-3](). This helps maintain consistency and prevents coupling between internal implementation details and public contracts.

Sources:
- [CONTRIBUTING.md:46-55]()
- [docs/architecture.md:39, 43, 46]()
- [contracts/agents-api/openapi.yaml:1-7]()
- [README.md:33, 48-55]()
- [CONTRIBUTING.md:29, 37]()
- [docs/development.md:42]()
- [scripts/name-allowlist.json:1-3]()

## Sections

This page provides a high-level overview. For detailed information, please refer to the following child pages:

*   **[Core Concepts and Domain Model](#1.1)**: Dive deeper into the fundamental entities and concepts within OpenAgentCore, such as Projects, Agents, Sessions, Turns, Items, Environments, Skills, Vaults, Harnesses, Sandbox Providers, and the distinction between Core and project keys.
*   **[Getting Started and Quickstart](#1.2)**: Learn how to install OpenAgentCore, run your first session, explore self-hosted options, and navigate the documentation.
*   **[Repository Conventions and Contribution Rules](#1.3)**: Understand the governance around `AGENTS.md` and `CONTRIBUTING.md`, rules for protocol boundaries, the name guard allowlist, documentation ownership, and bilingual documentation conventions.

---

