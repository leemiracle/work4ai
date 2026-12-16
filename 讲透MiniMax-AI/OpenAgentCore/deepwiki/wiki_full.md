# Page: Overview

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

# Page: Core Concepts and Domain Model

# Core Concepts and Domain Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/daemon/internal/dispatch/runtime_preparation.go](apps/daemon/internal/dispatch/runtime_preparation.go)
- [apps/daemon/internal/dispatch/runtime_preparation_test.go](apps/daemon/internal/dispatch/runtime_preparation_test.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_process.go](apps/daemon/internal/localworkspace/runtime_initialization_process.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_test.go](apps/daemon/internal/localworkspace/runtime_initialization_test.go)
- [apps/daemon/internal/localworkspace/snapshot_marker_test.go](apps/daemon/internal/localworkspace/snapshot_marker_test.go)
- [contracts/agents-api/environments.md](contracts/agents-api/environments.md)
- [contracts/agents-api/vaults.md](contracts/agents-api/vaults.md)
- [contracts/agents-api/zh/environments.md](contracts/agents-api/zh/environments.md)
- [contracts/agents-api/zh/vaults.md](contracts/agents-api/zh/vaults.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/zh/architecture.md](docs/zh/architecture.md)
- [docs/zh/concepts.md](docs/zh/concepts.md)
- [docs/zh/getting-started/index.md](docs/zh/getting-started/index.md)
- [internal/agentdaemon/proto/runtime_prepare.go](internal/agentdaemon/proto/runtime_prepare.go)
- [internal/agentdaemon/proto/runtime_prepare_test.go](internal/agentdaemon/proto/runtime_prepare_test.go)
- [scripts/core-distribution-manifest.py](scripts/core-distribution-manifest.py)
- [scripts/core-distribution-manifest.test.py](scripts/core-distribution-manifest.test.py)
- [services/core/internal/execution/runtime_setup.go](services/core/internal/execution/runtime_setup.go)
- [services/core/internal/runtimegateway/runtime_prepare_test.go](services/core/internal/runtimegateway/runtime_prepare_test.go)
- [services/core/tests/integration/runtime_initialization_test.go](services/core/tests/integration/runtime_initialization_test.go)

</details>



This page details the fundamental concepts and domain model of OpenAgentCore, including Projects, Agents, Sessions, Turns, Items, Environments, Skills, Vaults, Harnesses, Sandbox Providers, and the distinction between Core and Project keys. It also covers the provenance of writes within the system.

## OpenAgentCore Architecture Overview

OpenAgentCore is an Agent execution platform that orchestrates Harnesses, models, tools, Sessions, and execution environments through replaceable protocol implementations. It separates orchestration, compute, and native execution. The Core service manages the API and durable state, Sandbox Providers manage compute, and independent workspace filesystem adapters handle durable Environment storage. A Runtime daemon prepares an Environment and runs the selected Harness, which then interacts with models and tools. [docs/architecture.md:5-8]()

The system is designed with clear protocol boundaries, allowing any component to be replaced independently. [README.md:22-23]()

### OpenAgentCore Component Diagram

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
```
Sources: [docs/architecture.md:9-31]()

## Core Concepts

### Projects

A Project serves as a logical container for resources and defines authorization boundaries. All resources, such as Vaults and Sessions, belong to a specific Project. [contracts/agents-api/vaults.md:55]()

### Agents

An Agent in OpenAgentCore refers to the configuration that defines how a language model interacts with tools and environments. This configuration is part of a Session and specifies the model to use, the tools available, and other execution parameters. [contracts/agents-api/vaults.md:26-34]()

### Sessions

A Session represents a single, ongoing interaction with an Agent. It encapsulates the Agent's configuration, its execution environment, and the history of Turns. Sessions are created via the Agents API and can be configured to run in various environments. [README.md:20](), [docs/architecture.md:54]()

A Session's environment configuration determines how its Environment is provisioned and managed. [contracts/agents-api/environments.md:6]()

### Turns

A Turn is a single step in an Agent's execution within a Session. Core schedules Turns, and the Runtime daemon executes them using the selected Harness. Each Turn's output, tool interactions, and receipts are persisted by Core. [docs/architecture.md:56]()

### Items

The term "Items" is not explicitly defined as a top-level concept in the provided documentation. However, it can be inferred to refer to various artifacts and data units managed within the system, such as files in a workspace, or specific data points within a Turn's output.

### Environments

An Environment is the execution resource for a Session. It includes the machine, workspace, and prepared capabilities where a Harness runs. Environments can be either `openai_hosted` (managed by a Sandbox Provider) or `self_hosted` (managed by the application). [contracts/agents-api/environments.md:5-6](), [contracts/agents-api/environments.md:46-47]()

#### Environment States

Environments can be in various states, including `pending`, `connected`, `disconnected`, `expired`, and `failed`. These states reflect the connection status and readiness of the environment. [contracts/agents-api/environments.md:35-37]()

#### Environment Preparation

The Runtime daemon is responsible for preparing the workspace and capabilities within an Environment. This involves transferring necessary files and setting up the execution context. [apps/daemon/internal/dispatch/runtime_preparation_test.go:57-64]()

### Skills

Skills are reusable capabilities or functions that an Agent can utilize within an Environment. They are part of the Environment's prepared configuration. [contracts/agents-api/environments.md:7]()

### Vaults

A Vault is a Project-owned container for Credentials. It stores secrets for HTTPS MCP (Model Control Plane) servers, such as `static_bearer` tokens or `mcp_oauth` grants. Vaults are used to securely provide credentials to Sessions. [contracts/agents-api/vaults.md:5]()

#### Credentials

Credentials within a Vault hold the actual secret for an MCP server. They are write-only, meaning their content cannot be read back after creation. Core selects the appropriate Credential for an MCP tool during Session creation and provides it to the Runtime when dispatching work. [contracts/agents-api/vaults.md:5-6]()

### Harnesses

A Harness is an adapter that allows OpenAgentCore to integrate with different AI model SDKs or protocols, such as Codex, Claude Code, or MiniMax Code. The Harness runs inside the Environment and manages the model and tool loop. [README.md:20](), [docs/architecture.md:44]()

### Sandbox Providers

Sandbox Providers are responsible for managing the compute resources for `openai_hosted` Environments. OpenAgentCore supports various providers like microsandbox, E2B, and Docker. They handle the creation, observation, renewal, and reclamation of compute resources. [README.md:21](), [docs/architecture.md:41]()

### Harnesses and Sandbox Providers Interaction

```mermaid
graph TD
    Core["Core: Orchestration"] --> SP["Sandbox Provider (microsandbox, E2B, Docker)"]
    SP --> R["Runtime Daemon"]
    R --> P["Workspace and Capability Preparation"]
    P --> HA["Harness Adapter (Codex, Claude Code, MiniMax Code)"]
    HA --> ML["Model and Tool Loop"]
    ML --> MP["Model Provider"]
    ML --> MCP["MCP Servers"]
    subgraph Environment
        R
        P
        HA
        ML
    end
```
Sources: [docs/architecture.md:9-31](), [README.md:20-21]()

### Core Key vs. Project Keys

OpenAgentCore distinguishes between a "Core key" and "Project API keys".
*   **Core Key**: This key is used for administrative access to the Web console and for configuring the domain and HTTPS. It grants broad operational control over the OpenAgentCore installation. [README.md:60]()
*   **Project API Keys**: These keys are issued for specific Projects and are used by applications to interact with the Agents API (`/v1`). They provide access to resources within their respective Project. [README.md:60](), [contracts/agents-api/vaults.md:43]()

### Write Provenance

Write provenance in OpenAgentCore refers to the tracking and validation of changes within the system, particularly concerning Environment preparation and resource updates.

For Environment preparation, the Runtime daemon validates the complete body of a transfer before applying any mutations. This ensures data integrity and prevents partial or corrupted writes. For example, in `runtime_preparation_test.go`, tests verify that invalid offsets, digests, or oversized chunks are rejected, and that the system does not retain invalid data or admit mutations from invalid bodies. [apps/daemon/internal/dispatch/runtime_preparation_test.go:91-140]()

When a `runtime_prepare` request is received by the `dispatch.Router`, it checks for existing owned resources (like workspace writes, exports, reads, or active sessions/executors) to prevent conflicts and ensure proper state management during preparation. [apps/daemon/internal/dispatch/runtime_preparation_test.go:172-187]()

For Vaults and Credentials, secrets are write-only, meaning their content cannot be retrieved after being stored. Updates to credentials require specific fields to be present, and changes to immutable fields (like `auth.type`) are rejected. This ensures that sensitive data is handled securely and that changes are explicit and controlled. [contracts/agents-api/vaults.md:5](), [contracts/agents-api/vaults.md:75-80](), [contracts/agents-api/vaults.md:104]()

The Core service persists resources and execution facts in PostgreSQL, ensuring durable state. [docs/architecture.md:39]()

### Natural Language Space to Code Entity Space

```mermaid
classDiagram
    direction LR
    class "Project" as Project {
        +ID
        +Name
        +APIKeys
    }
    class "Agent" as Agent {
        +ModelConfig
        +ToolsConfig
    }
    class "Session" as Session {
        +ID
        +ProjectID
        +AgentConfig
        +EnvironmentConfig
        +VaultIDs
        +Input
        +Status
    }
    class "Turn" as Turn {
        +ID
        +SessionID
        +Input
        +Output
        +ToolInteractions
        +Receipts
    }
    class "Environment" as Environment {
        +ID
        +SessionID
        +Type (openai_hosted, self_hosted, none)
        +WorkspaceDirectory
        +CapabilityDirectories
        +Status (pending, connected, disconnected, expired, failed)
    }
    class "Skill" as Skill {
        +Type
        +Name
        +Description
        +SkillID
        +Version
    }
    class "Vault" as Vault {
        +ID
        +ProjectID
        +Name
        +Metadata
    }
    class "Credential" as Credential {
        +ID
        +VaultID
        +Name
        +Auth (static_bearer, mcp_oauth)
        +MCP_Server_URL
        +Token (write-only)
    }
    class "Harness" as Harness {
        +Type (Codex, Claude Code, MiniMax Code)
        +Adapter
    }
    class "SandboxProvider" as SandboxProvider {
        +Type (microsandbox, E2B, Docker)
        +ComputeManagement
    }
    class "CoreService" as CoreService {
        +API_v1_Agents
        +API_v1_Core
        +PostgreSQL_DB
        +ExecutionEngine
        +RuntimeGateway
    }
    class "RuntimeDaemon" as RuntimeDaemon {
        +DispatchRouter
        +LocalWorkspace
        +HarnessAdapter
    }

    Project "1" -- "*" Session : "owns"
    Session "1" -- "1" Agent : "uses"
    Session "1" -- "1" Environment : "has"
    Session "1" -- "*" Turn : "comprises"
    Environment "1" -- "*" Skill : "prepares"
    Project "1" -- "*" Vault : "owns"
    Vault "1" -- "*" Credential : "contains"
    Environment "1" -- "1" Harness : "runs"
    Environment "1" -- "1" SandboxProvider : "managed by"
    CoreService "1" -- "*" Session : "orchestrates"
    CoreService "1" -- "*" Environment : "manages"
    CoreService "1" -- "*" Vault : "manages"
    CoreService "1" -- "1" RuntimeDaemon : "communicates with"
    RuntimeDaemon "1" -- "1" Harness : "executes"
    RuntimeDaemon "1" -- "1" Environment : "operates within"

    note for CoreService "Go Core orchestration daemon"
    note for RuntimeDaemon "Go daemon (apps/daemon)"
    note for SandboxProvider "Interface for compute management"
    note for Harness "Interface for model interaction"
```
Sources: [README.md:17-23](), [docs/architecture.md:5-8](), [contracts/agents-api/environments.md:5-7](), [contracts/agents-api/vaults.md:5-6](), [apps/daemon/internal/dispatch/runtime_preparation_test.go:37-42]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Project[("Project")]
        NL_Agent[("Agent")]
        NL_Session[("Session")]
        NL_Turn[("Turn")]
        NL_Environment[("Environment")]
        NL_Skill[("Skill")]
        NL_Vault[("Vault")]
        NL_Credential[("Credential")]
        NL_Harness[("Harness")]
        NL_SandboxProvider[("Sandbox Provider")]
        NL_CoreKey[("Core Key")]
        NL_ProjectKey[("Project API Key")]
    end

    subgraph "Code Entity Space"
        CE_Project_Model["services/core/internal/project/Project"]
        CE_Agent_Config["openai/types/beta/agent_param.py"]
        CE_Session_Model["services/core/internal/session/Session"]
        CE_Turn_Model["services/core/internal/turn/Turn"]
        CE_Environment_Model["services/core/internal/environment/Environment"]
        CE_Skill_Metadata["internal/agentskill/Metadata"]
        CE_Vault_Model["services/core/internal/vault/Vault"]
        CE_Credential_Model["services/core/internal/vault/Credential"]
        CE_Harness_Adapter["apps/daemon/internal/agent/Registry"]
        CE_SandboxProvider_Interface["services/core/internal/sandboxprovider/Provider"]
        CE_Core_Auth["services/core/internal/auth/CoreKey"]
        CE_Project_Auth["services/core/internal/auth/ProjectKey"]
        CE_RuntimePrepare_Proto["internal/agentdaemon/proto/RuntimePreparePayload"]
        CE_DispatchRouter["apps/daemon/internal/dispatch/Router"]
    end

    NL_Project --> CE_Project_Model
    NL_Agent --> CE_Agent_Config
    NL_Session --> CE_Session_Model
    NL_Turn --> CE_Turn_Model
    NL_Environment --> CE_Environment_Model
    NL_Skill --> CE_Skill_Metadata
    NL_Vault --> CE_Vault_Model
    NL_Credential --> CE_Credential_Model
    NL_Harness --> CE_Harness_Adapter
    NL_SandboxProvider --> CE_SandboxProvider_Interface
    NL_CoreKey --> CE_Core_Auth
    NL_ProjectKey --> CE_Project_Auth

    CE_Session_Model -- "configures" --> CE_Environment_Model
    CE_Environment_Model -- "prepared by" --> CE_RuntimePrepare_Proto
    CE_RuntimePrepare_Proto -- "handled by" --> CE_DispatchRouter
    CE_DispatchRouter -- "uses" --> CE_Harness_Adapter
    CE_Harness_Adapter -- "implements" --> NL_Harness
    CE_SandboxProvider_Interface -- "implements" --> NL_SandboxProvider
```
Sources: [services/core/internal/project/project.go](), [services/core/internal/session/session.go](), [services/core/internal/turn/turn.go](), [services/core/internal/environment/environment.go](), [internal/agentskill/skill.go:19-24](), [services/core/internal/vault/vault.go](), [services/core/internal/vault/credential.go](), [apps/daemon/internal/agent/registry.go](), [services/core/internal/sandboxprovider/provider.go](), [services/core/internal/auth/corekey.go](), [services/core/internal/auth/projectkey.go](), [internal/agentdaemon/proto/runtime_prepare.go:29-36](), [apps/daemon/internal/dispatch/router.go]()

---

# Page: Getting Started and Quickstart

# Getting Started and Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/install.sh](deploy/install.sh)
- [deploy/test_install.py](deploy/test_install.py)
- [docs/configuration.md](docs/configuration.md)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/getting-started/operations.md](docs/getting-started/operations.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/getting-started/self-hosted.md](docs/getting-started/self-hosted.md)
- [docs/zh/configuration.md](docs/zh/configuration.md)
- [docs/zh/getting-started/install.md](docs/zh/getting-started/install.md)
- [docs/zh/getting-started/operations.md](docs/zh/getting-started/operations.md)

</details>



This page guides you through installing OpenAgentCore (OAC), performing a quickstart flow to run your first agent session, and understanding self-hosted options. It also provides an overview of the documentation site layout.

## Installation

OAC can be installed with a single command on Linux, macOS, or Windows. This command sets up Core, the Web console, and PostgreSQL.

### Prerequisites

Before installation, ensure your system meets the following requirements [docs/getting-started/install.md:18-27]():
*   **Operating System**: Linux (amd64/arm64) or macOS (Intel/Apple Silicon) with `curl`; Windows x64 with PowerShell.
*   **Docker**: Docker Engine 26+ and Docker Compose 2.26.0+. For macOS/Windows, Docker Desktop with Linux containers enabled.
*   **User Permissions**: An account capable of running `docker` and writing to its home directory.
*   **Network Port**: Free port `8080` for the Web console.
*   **Public URL**: If accessing from outside the local machine, `OAC_PUBLIC_URL` must be reachable by browsers, nodes, and executors.

### Running the Installer

The installer script downloads the necessary Compose files, verifies their SHA-256 checksums, and sets up the environment [docs/getting-started/install.md:47-53]().

**Linux and macOS:**
```sh
curl -fsSL https://github.com/MiniMax-AI/OpenAgentCore/releases/latest/download/install.sh | bash
```

**Windows PowerShell:**
```powershell
irm https://github.com/MiniMax-AI/OpenAgentCore/releases/latest/download/install.ps1 | iex
```

You can specify a public URL during installation if a reverse proxy is used [docs/getting-started/install.md:42-45]():
```sh
curl -fsSL https://github.com/MiniMax-AI/OpenAgentCore/releases/latest/download/install.sh | bash -s -- --public-url https://core.example
```

The installer creates an installation directory, typically `~/.oac/core`, containing a `.env` file and the native `oac` command [docs/getting-started/install.md:50-51](). It then starts the services using Docker Compose. The Web console is served on port `8080`, and `/v1`, `/api/v1`, and `/docs` are forwarded to Core [docs/getting-started/install.md:52-53](). Core and PostgreSQL are not directly published.

If the installation fails, inspect the logs with `docker compose logs --tail 100` in the installation directory, fix the issue, and rerun the same command [docs/getting-started/install.md:54-61]().

Sources:
*   `docs/getting-started/install.md`
*   `deploy/install.sh`
*   `deploy/test_install.py`

## First Session Quickstart

This section walks you through connecting to OAC, starting a session, and waiting for the result.

### 1. Connect

OAC serves the OpenAI Agents API, allowing the official OpenAI SDK to be used. You need to set two environment variables: `OPENAI_BASE_URL` and `OPENAI_API_KEY` [docs/getting-started/quickstart.md:16-21]().

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install openai==3.13.0
export OPENAI_BASE_URL=https://core.example/v1
read -rs OPENAI_API_KEY && export OPENAI_API_KEY   # paste the key; it is not echoed
```

Verify your connection by listing agents. An empty list indicates a successful connection [docs/getting-started/quickstart.md:37]().

```python
from openai import OpenAI

client = OpenAI()  # reads OPENAI_BASE_URL and OPENAI_API_KEY
print(client.beta.agents.list().data)
```

Sources:
*   `docs/getting-started/quickstart.md`

### 2. Start a Session

A session represents a single agent conversation with its own workspace [docs/getting-started/quickstart.md:48](). For `openai_hosted` sessions, Core creates a sandbox on a node or E2B and starts the harness inside [docs/getting-started/quickstart.md:49]().

You can use the installation's default model or specify your own model provider [docs/getting-started/quickstart.md:51-56]().

```python
import os

extra = {"agent": {"x_agents_core": {"harness": "codex"}}}
if os.environ.get("MODEL_API_KEY"):
    extra["agent"]["model"] = os.environ["MODEL_NAME"]
    extra["x_agents_core"] = {"model_provider": {
        "protocol": "responses",
        "base_url": os.environ["MODEL_BASE_URL"],
        "api_key": os.environ["MODEL_API_KEY"],
    }}

session = client.beta.agents.sessions.create(
    environment={"type": "openai_hosted"},
    input="Create /workspace/hello.txt with a short greeting, then describe it.",
    extra_body=extra,
)
print(session.id)
```
The `x_agents_core` field holds Core's extensions to the OpenAI API [docs/getting-started/quickstart.md:81]().

Sources:
*   `docs/getting-started/quickstart.md`

### 3. Wait for the Result

After creating a session, you need to poll its status to determine success. A `completed` Turn with Items describing the new file indicates success [docs/getting-started/quickstart.md:105]().

```python
import time

for _ in range(120):
    turns = client.beta.agents.sessions.turns.list(session.id, order="desc").data
    if turns and turns[0].status in {"completed", "failed", "cancelled"}:
        turn = turns[0]
        print("Turn:", turn.id, turn.status)
        print(client.beta.agents.sessions.items.list(session.id).data)
        break
    if client.beta.agents.sessions.retrieve(session.id).status == "failed":
        raise RuntimeError("Session preparation failed; inspect its Environment")
    time.sleep(1)
else:
    raise TimeoutError(f"Session {session.id} is still running; inspect it before retrying")
```

Sources:
*   `docs/getting-started/quickstart.md`

## Self-Hosted Options

A `self_hosted` session runs on a machine managed by your application, such as a workstation or VM [docs/getting-started/self-hosted.md:5](). The application creates the session via the `/v1` API, and Core provides a command to install `oac-daemon` and connect it.

### Self-Hosted Executor Architecture

The `oac-daemon` is not a sandbox; tools run with the permissions of the account that starts it [docs/getting-started/self-hosted.md:8](). Isolation should be managed using containers or VMs if needed [docs/getting-started/self-hosted.md:9]().

The self-hosted machine needs:
*   HTTP/HTTPS access to Core and the release download host [docs/getting-started/self-hosted.md:23]().
*   Bash for environment setup (on Windows, Git Bash is required for Claude Code) [docs/getting-started/self-hosted.md:24-25]().
*   Python and pip if required by the session's packages [docs/getting-started/self-hosted.md:26]().
*   Any necessary system packages, installed via the host's administration [docs/getting-started/self-hosted.md:27-28]().

No administrator privileges or Docker are required [docs/getting-started/self-hosted.md:30]().

### Connecting a Self-Hosted Machine

1.  **Create a Session**: Choose an absolute workspace path on the target machine and create a session using the application's Project API key [docs/getting-started/self-hosted.md:32-33]().

    ```python
    import os
    from openai import OpenAI

    client = OpenAI()  # reads OPENAI_BASE_URL and OPENAI_API_KEY
    session = client.beta.agents.sessions.create(
        environment={
            "type": "self_hosted",
            "workspace_directory": os.environ["EXECUTOR_WORKSPACE"],
        },
        extra_body={
            "agent": {"model": os.environ["MODEL_NAME"], "x_agents_core": {"harness": "codex"}},
            "x_agents_core": {"model_provider": {
                "protocol": "responses",
                "base_url": os.environ["MODEL_BASE_URL"],
                "api_key": os.environ["MODEL_API_KEY"],
            }},
        },
    )
    installation = session.model_dump()["x_agents_core"]["installation"]
    print(installation["commands"]["posix"])  # use "powershell" on Windows
    ```
2.  **Run the Command**: Execute the printed command on the target machine. This downloads and installs `oac-daemon`, sets up the workspace, and connects to Core [docs/getting-started/self-hosted.md:57-58]().
3.  **Send a Turn**: The first turn verifies the harness and model configuration [docs/getting-started/self-hosted.md:59]().

The installer reports on **Installation**, **Daemon connection**, and **Model configuration** [docs/getting-started/self-hosted.md:65-70]().

#### Options for Automation

You can append options to the installation command for automation [docs/getting-started/self-hosted.md:78-87]():
*   `--non-interactive`: Prevents prompts; missing input causes failure.
*   `--harness <harness1,harness2>`: Specifies harnesses to install.
*   `--install-dir ABS`: Sets the installation directory.
*   `--capability-directory ABS`: Specifies where capability snapshots are stored.
*   `--tool-env-file ABS`: Provides a JSON file for tool and MCP server environment variables.

### Local Capability Directories

Self-hosted sessions can supply `capability_directories` alongside the workspace [docs/getting-started/self-hosted.md:91-99](). These are absolute paths visible to the daemon and should be filled before the daemon connects.

Sources:
*   `docs/getting-started/self-hosted.md`

## Configuration and Operations

OAC configuration settings are categorized into three types [docs/configuration.md:5-12]():

| Category | Examples | Home | Change it with | Takes effect |
|---|---|---|---|---|
| Process settings | Public URL, ports, logging, harnesses, execution concurrency | `.env` in `~/.oac/core` | Edit `.env`, then `oac apply` | `oac apply` recreates services |
| Secrets | Database password, credential encryption key, Core key | `secrets/` in Compose data volume | Initialization generates; `oac rotate-core-key` replaces | `oac rotate-core-key` restarts Core and Web |
| Runtime settings | Sandbox backend, nodes, Projects, default models | Core's PostgreSQL database | Web console or Core API (`/core/v1`) | Saved without Core restart |

### Process Settings

Process settings are defined in the `.env` file within the installation directory. To change them, edit `.env` and run `oac apply` [docs/configuration.md:19-21]().

**`oac apply` Workflow:**
1.  Runs `oac-core check-config` to validate `.env` [docs/configuration.md:25]().
2.  Executes `docker compose up -d --wait`, recreating only services with changed configurations [docs/configuration.md:26]().

**Changing the Public URL**: The `OAC_PUBLIC_URL` is the primary origin for applications, nodes, sandboxes, and self-hosted executors [docs/configuration.md:32](). To change it, update your reverse proxy first, then edit `OAC_PUBLIC_URL` and run `oac apply` [docs/configuration.md:35]().

### Core Key

Each OAC installation has a single administrator credential, the Core key, generated by the installer in `secrets/web/core.key` [docs/getting-started/operations.md:70]().

**Core Key Usage:**
*   Signs into the Web console [docs/getting-started/operations.md:72]().
*   Authorizes Core API (`/core/v1`) requests using `Authorization: Bearer <Core key>` [docs/getting-started/operations.md:73]().
*   **Never** authorizes the Agents API (`/v1`); applications use Project API keys for this [docs/getting-started/operations.md:74]().

You can view the Core key with `oac core-key --show` [docs/getting-started/operations.md:71]().

**Rotating the Core Key**: Use `oac rotate-core-key` to replace the Core key. This updates `secrets/web/core.key` and `secrets/core/core-key-digests.json` and restarts Core and Web [docs/getting-started/operations.md:106-111]().

### Projects and API Keys

Projects and API keys are managed in the Web console under **Projects and keys** or via the Core API [docs/getting-started/operations.md:113-114]().

**Rotating an Application Key:**
1.  Issue a new key within the same Project [docs/getting-started/operations.md:118]().
2.  Update the application to use the new key [docs/getting-started/operations.md:119]().
3.  Revoke the old key [docs/getting-started/operations.md:120]().

Archiving a Project disables all its keys while retaining assets [docs/getting-started/operations.md:122]().

### Sandbox Capacity

The installer does not select a sandbox backend by default [docs/getting-started/install.md:96](). You can choose a deployment option based on your infrastructure:

*   **microsandbox with independent workspace storage**: Recommended for self-managed compute. Requires NFS filesystem and service accounts. Configured in **Settings → Sandbox and scheduling** [docs/getting-started/install.md:100]().
*   **E2B**: Managed compute option. Configured through the sandbox configuration flow [docs/getting-started/install.md:101]().
*   **Other supported placements**: Docker nodes and self-hosted machines are also available [docs/getting-started/install.md:102]().

Sources:
*   `docs/configuration.md`
*   `docs/getting-started/operations.md`
*   `docs/getting-started/install.md`
*   `docs/zh/configuration.md`
*   `docs/zh/getting-started/operations.md`
*   `docs/zh/getting-started/install.md`

## Documentation Site Layout

The OAC documentation is structured to provide comprehensive information across various aspects of the system. The table of contents outlines the main sections:

```mermaid
graph TD
    A[1. Overview] --> A1[1.1. Core Concepts and Domain Model]
    A --> A2[1.2. Getting Started and Quickstart]
    A --> A3[1.3. Repository Conventions and Contribution Rules]
    B[2. Core Service (services/core)] --> B1[2.1. HTTP API Layer and Routing]
    B1 --> B11[2.1.1. Admin / Core API Surface]
    B1 --> B12[2.1.2. Session Configuration and Execution Settings]
    B --> B2[2.2. Execution Engine and Runtime Lifecycle]
    B2 --> B21[2.2.1. Runtime Preparation and Environment Files]
    B2 --> B22[2.2.2. Runtime Gateway and Ownership Fencing]
    B --> B3[2.3. Persistence and Database]
    C[3. Sandbox Infrastructure] --> C1[3.1. Sandbox Provider Protocol]
    C1 --> C11[3.1.1. Provider Implementations: microsandbox, Docker, E2B]
    C --> C2[3.2. Nodes: Enrollment, Generations, and Rollout]
    C --> C3[3.3. Workspace Storage]
    D[4. Runtime Daemon and Harnesses (apps/daemon)] --> D1[4.1. Core-Runtime Protocol]
    D --> D2[4.2. Dispatch Router and Executor Lifecycle]
    D --> D3[4.3. Harness Adapters]
    D3 --> D31[4.3.1. Claude SDK Adapter Package]
    D3 --> D32[4.3.2. MiniMax Code Harness Package]
    E[5. Public Contracts and Client SDK] --> E1[5.1. Agents API (/v1) Specification]
    E --> E2[5.2. agents-client TypeScript Package]
    E --> E3[5.3. Error Model and Diagnostics Contracts]
    F[6. Web Console (apps/web)] --> F1[6.1. Sandbox Management UI]
    F --> F2[6.2. Overview, Metrics, and Monitoring Pages]
    F --> F3[6.3. Sessions, Resources, and Settings Views]
    F --> F4[6.4. Console Frontend Infrastructure and Testing]
    G[7. Deployment, Build, and Release] --> G1[7.1. Installation and Compose Topology]
    G --> G2[7.2. Configuration Reference and Operations]
    G --> G3[7.3. Distribution Artifacts and Release Pipeline]
    G --> G4[7.4. CI Workflows and Checks]
    H[8. Example Applications and Website] --> H1[8.1. Parsar Example Application]
    H --> H2[8.2. Documentation Website]
    I[9. Glossary]
```

This page, "1.2. Getting Started and Quickstart", is a leaf page, providing detailed technical information without further sub-pages. It covers installation, quickstart steps, self-hosted options, and the overall documentation structure.

---

# Page: Repository Conventions and Contribution Rules

# Repository Conventions and Contribution Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [contracts/agents-api/openapi.yaml](contracts/agents-api/openapi.yaml)
- [docs.json](docs.json)
- [docs/development.md](docs/development.md)
- [docs/zh/development.md](docs/zh/development.md)
- [example/parsar/LICENSE](example/parsar/LICENSE)
- [packages/claude-sdk-adapter/README.md](packages/claude-sdk-adapter/README.md)
- [scripts/check-names.py](scripts/check-names.py)
- [scripts/check-names.test.py](scripts/check-names.test.py)
- [scripts/name-allowlist.json](scripts/name-allowlist.json)
- [scripts/native-harness-smoke.mjs](scripts/native-harness-smoke.mjs)

</details>



This page details the conventions and rules governing contributions to the OpenAgentCore repository. It covers documentation ownership, repository boundaries, protocol definitions, the name guard allowlist, and bilingual documentation practices. The goal is to ensure consistency, maintainability, and clarity across the codebase and its documentation.

## Documentation Ownership

Clear ownership of documentation ensures that each subject has a single, canonical source of truth. This table outlines the primary documentation for various aspects of the OpenAgentCore project.

| Subject | Canonical source |
|---|---|
| Design principles, public API fidelity, settings and data ownership, documentation rules | [AGENTS.md]() |
| Protocol code and documents at each component boundary | [AGENTS.md#protocols-at-every-boundary]() |
| Projects, keys, resource isolation, administrator authority, secrets and audit concepts | `docs/concepts.md` |
| Component responsibilities and Session flow | `docs/architecture.md` |
| Developer setup, repository map and focused checks | `docs/development.md` |
| API callers, credentials and route inventory | `docs/api/index.md` |
| Public wire semantics and protocol coverage | `contracts/agents-api/index.md` |
| Machine connection routes | `contracts/agents-api/machine-api.md` |
| Core service setup, tests and generation | `services/core/README.md` |
| Core implementation constraints beyond the public contracts | `services/core/IMPLEMENTATION.md` |
| Environment ownership, preparation, Skills, Plugins, packages and MCP bindings | `contracts/agents-api/environments.md` |
| Built-in Harness identifiers and display names | `internal/harnessconfig/builtin/catalog.json` and its [generated reference](contracts/agents-api/harness-catalog.md) |
| Harness registration, service qualification and acceptance | `contracts/agents-api/harness-onboarding.md` |
| Harness capabilities by placement | `contracts/agents-api/harness-capabilities.md` |
| Harness selection, model providers and native parameters | `contracts/agents-api/model-execution.md` |
| Independent workspace filesystem protocol and adapter behavior | `docs/workspace-provider.md` |
| Provider registration and lifecycle | `docs/sandbox-provider.md` |
| Sandbox deployment, selection and administrative transitions | `contracts/agents-api/sandbox-deployment.md` |
| Operator node tasks | `docs/getting-started/nodes.md` |
| Codex, Claude and MiniMax Runtime adapters and images | `services/core/deploy/codex/README.md`, `services/core/deploy/claude/README.md`, `services/core/deploy/mcode/README.md` |
| Claude private SDK bridge | `packages/claude-sdk-adapter/README.md` |
| E2B template construction | `services/core/deploy/e2b/README.md` |
| E2B and microsandbox Provider helper implementation | `services/core/tools/e2b-provider/README.md`, `services/core/tools/microsandbox-provider/README.md` |
| Runtime telemetry responses | `contracts/agents-api/runtime-observability-api.md` |
| Runtime observation, sampling, retention and export | `contracts/agents-api/runtime-observability.md` |
| Distribution builds, Runtime image builds, CI and publication | `docs/maintainers.md` |
| Website: landing page, bilingual documentation maintenance, documentation site build and GitHub Pages publication | `website/README.md` |
| Self-hosted Runtime installation, recovery and local operation | `docs/getting-started/self-hosted.md` |
| Installer lifecycle, locking, generated state, managed HTTPS and downloads | `deploy/README.md` and `deploy/node/README.md` |
| Operator installation and alternatives | `docs/getting-started/install.md`, `docs/getting-started/install-options.md` |
| Settings, defaults, files and installation layout | `docs/configuration.md` |
| Operator commands, keys, backup and version policy | `docs/getting-started/operations.md` |
| Web console request boundary and sign-in | `docs/web/console-server.md` |
| Web page behavior and visual rules | `apps/web/PRODUCT.md`, `apps/web/DESIGN.md` |
| Application example behavior and local operation | `example/parsar/README.md` |

Sources: [CONTRIBUTING.md:5-43]()

## Repository Boundary and Product Separation

The OpenAgentCore repository is designed to contain the core execution services and their immediate dependencies, while product-specific applications are kept separate. This separation ensures that Core remains a robust, independent infrastructure component.

The repository includes:
*   Core API and database
*   Runtime daemon
*   Harness and Sandbox Provider adapters
*   Shared protocol packages
*   Web administrator console
*   Build and test tools

Product applications, such as the Parsar example, reside outside this core service boundary. They interact with OpenAgentCore solely through its public API.

### Product and Execution Service Separation

Core must be able to build, deploy, and run independently of any product services, frontends, or databases [CONTRIBUTING.md:49-50](). Applications must adhere to the [public API boundary](AGENTS.md#public-api) [CONTRIBUTING.md:50-51](). This means:
*   Applications do not define Core's public protocol or storage model [CONTRIBUTING.md:51-52]().
*   If applications share a PostgreSQL server with Core, they must use separate databases, credentials, and migrations [CONTRIBUTING.md:52-53]().
*   The example application `example/parsar/` calls only public `/v1` APIs [CONTRIBUTING.md:61](). It never holds a Core key or issues machine credentials [CONTRIBUTING.md:61-62]().
*   Core owns Skills and all execution and history state. The example stores only Session references and pending creation requests [CONTRIBUTING.md:64-65]().
*   Product resources use `/app/` and never become Core API or database conventions [CONTRIBUTING.md:66]().
*   The example application is excluded from Core distributions and cannot become a service dependency [CONTRIBUTING.md:67]().

The following diagram illustrates the separation of concerns between OpenAgentCore and product applications like Parsar:

```mermaid
graph TD
    subgraph "OpenAgentCore Repository"
        CoreAPI[("Core API (/v1, /core/v1)")]
        CoreDB[("Core Database (PostgreSQL)")]
        RuntimeDaemon[("Runtime Daemon")]
        HarnessAdapters[("Harness Adapters")]
        SandboxProviders[("Sandbox Providers")]
        SharedProtocols[("Shared Protocol Packages")]
        WebConsole[("Web Administrator Console")]
        BuildTools[("Build & Test Tools")]
    end

    subgraph "Product Application (e.g., Parsar)"
        ParsarApp[("Parsar Application")]
        ParsarDB[("Parsar Database (SQLite)")]
        ParsarUI[("Parsar UI")]
    end

    ParsarApp -- "Public API Calls (/v1)" --> CoreAPI
    ParsarApp -- "Separate DB, Credentials" --> ParsarDB
    CoreAPI -- "Manages" --> CoreDB
    CoreAPI -- "Orchestrates" --> RuntimeDaemon
    RuntimeDaemon -- "Uses" --> HarnessAdapters
    RuntimeDaemon -- "Uses" --> SandboxProviders
    CoreAPI -- "Serves" --> WebConsole

    style ParsarApp fill:#fff,stroke:#333,stroke-width:2px
    style ParsarDB fill:#fff,stroke:#333,stroke-width:2px
    style ParsarUI fill:#fff,stroke:#333,stroke-width:2px
```
Title: OpenAgentCore and Product Application Separation
Sources: [CONTRIBUTING.md:45-67]()

## Protocol-Boundary Rules

OpenAgentCore adheres to a "protocol-first" design philosophy, emphasizing modularity and clear boundaries between components [AGENTS.md:5]().

### Infrastructure Standard
OpenAgentCore is treated as infrastructure. Changes to component boundaries are only made when existing protocols cannot express required behavior, and such changes must be minimal to preserve the overall design [AGENTS.md:8-9](). The code must meet the standards of a widely used open-source service [AGENTS.md:9]().

### Simplicity and Performance
The design prioritizes minimal code, dependencies, and runtime overhead while maintaining protocol correctness, isolation, and clear ownership [AGENTS.md:12-14](). New abstractions, packages, dependencies, or settings must be justified by current requirements, favoring reuse, simplification, and deletion [AGENTS.md:15-16](). Code should be split at real responsibility or protocol boundaries, not merely to meet file-size targets [AGENTS.md:17-18](). Performance optimizations require reproducible measurements against a baseline [AGENTS.md:19-20]().

### Protocols at Every Boundary
Each boundary between components has exactly one protocol, defined by one code file (interface, wire types, validators) and one document [AGENTS.md:21-22](). Protocol changes require simultaneous updates to both the code and every implementation, reviewed as a single unit [AGENTS.md:22-23]().

Protocols are deterministic, with declared operations and typed outcomes [AGENTS.md:24](). Implementations declare their support, and callers validate combinations against these declarations [AGENTS.md:24-25](). Unsupported operations return typed errors, and Core never substitutes implementations [AGENTS.md:25-26](). Components join the system only by implementing a protocol, never through private entry points or side channels [AGENTS.md:27]().

The following table lists the key boundaries and their corresponding protocol definitions:

| Boundary | Protocol code | Protocol doc |
|---|---|---|
| Application–Core (`/v1`) | Official schema pinned by `contracts/agents-api/upstream.json` plus Go-owned `x_agents_core` extensions; `make openapi` generates public Go types and `contracts/agents-api/openapi.yaml` | `docs/api/public-agent-api.md` |
| Web and operators–Core (`/core/v1`) | Route annotations in `services/core/internal/api/`; `make openapi` generates `contracts/agents-api/core.openapi.yaml` | `contracts/agents-api/admin-api.md` |
| Nodes and daemons–Core (`/api/v1` HTTP routes; the node and daemon wire protocols are separate rows) | Route annotations in `services/core/internal/api/`; `make openapi` generates `contracts/agents-api/runtime.openapi.yaml` | `contracts/agents-api/machine-api.md` |
| Core and sandbox nodes–Workspace filesystem | `services/core/internal/workspacefs/workspacefs.go` | `docs/workspace-provider.md` |
| Core–Sandbox Provider | `services/core/internal/sandbox/sandbox_provider.go` | `docs/sandbox-provider.md` |
| Core–sandbox node | `services/core/internal/sandbox/node/wire.go` | `contracts/agents-api/node-generation-protocol.md` |
| Provider–Runtime startup | `internal/runtimebootstrap/bootstrap.go` | `docs/runtime-bootstrap.md` |
| Core–Runtime wire | `internal/agentdaemon/proto/` | `docs/runtime-protocol.md` |
| Runtime–Harness | `apps/daemon/internal/agent/harness.go` | `contracts/agents-api/harness-onboarding.md` |
| Harness–Model provider | `internal/modelprovider/config.go` | `contracts/agents-api/model-execution.md` |

Sources: [AGENTS.md:21-37]()

### Complexity Stays in the Adapter
New Sandbox Providers, Harnesses, model providers, or vendor features should only modify their respective adapters [AGENTS.md:39-40](). They should not introduce new Core execution paths, database tables, migrations, deployment configurations, API fields, or Web UI elements specific to a single vendor or Harness [AGENTS.md:40-42](). If a protocol cannot express an adapter's needs, the protocol itself should be changed, rather than adding optional side interfaces for specific implementations [AGENTS.md:43-44]().

Shared lifecycle, admission, cancellation, reuse, and performance issues must be fixed in the common flow, not in branches selected by Harness, Runtime, or vendor name [AGENTS.md:45-46](). Core preparation and execution never branch on operating system or Environment source; platform support requires native CI builds and automated tests [AGENTS.md:46-47]().

Each Harness runs its own model and tool loop through a maintained upstream SDK or native protocol within the Environment's declared workspace directory [AGENTS.md:48-50](). The public API and persistence should never depend on a specific engine's native item types [AGENTS.md:50-51]().

### Public API
The target for the public API is the complete OpenAI Agents API, as pinned in `contracts/agents-api/upstream.json` [AGENTS.md:49](). This includes paths, methods, headers, field presence, nullability, discriminators, defaults, status transitions, pagination, errors, and streaming [AGENTS.md:49-50](). Engine limitations are considered gaps to close, not reasons to narrow or redefine the contract [AGENTS.md:50-51]().

Native Harness differences and unspecified behaviors are recorded in the [coverage ledger](contracts/agents-api/index.md) [AGENTS.md:52](). Explicit enablement of unsupported features is rejected, and official semantics are never invented [AGENTS.md:52-53](). Applications, including the Parsar product, interact with Core only through the public contract, without privileged endpoints or shared tables [AGENTS.md:54-55]().

### One Home for Each Setting and Datum
Every setting and piece of data is written and read from a single location, avoiding duplication, environment variable fallbacks, or aliases [AGENTS.md:55-56](). New settings are integrated into their appropriate categories alongside existing peers [AGENTS.md:56]().

## Name Guard Allowlist

The repository employs a name guard to prevent the use of retired identifiers. This is enforced by the `scripts/check-names.py` script, which scans tracked files for forbidden patterns. Exceptions to these rules are defined in `scripts/name-allowlist.json`.

The `FORBIDDEN` regular expression [scripts/check-names.py:15-21]() defines the patterns that are not allowed in the codebase. These include historical names like `parsar`, `AGENTS_CORE_WEB_`, `AGENTS_API_`, `CORE_CONSOLE_`, and various `agents-api-` prefixes.

The `scripts/name-allowlist.json` file contains a list of `ExceptionRule` objects [scripts/check-names.py:25-29](). Each rule specifies:
*   `path`: A glob pattern for file paths where the exception applies.
*   `regex`: A regular expression matching the forbidden identifier within the specified paths.
*   `reason`: A mandatory explanation for why this exception is necessary.

The `load_rules` function [scripts/check-names.py:31-45]() parses this JSON file, validates its structure, and compiles the regular expressions. It ensures that each entry has `path`, `regex`, and `reason` fields, that these fields are non-empty strings, and that the regex does not match empty text.

The `violations` function [scripts/check-names.py:48-63]() identifies forbidden identifiers in a given file content. It first finds all matches for the `FORBIDDEN` patterns. Then, for each forbidden match, it checks if any `ExceptionRule` in the allowlist covers that specific match within the file's path. If a match is excused by a rule, it's ignored. Otherwise, it's reported as a violation.

The `main` function [scripts/check-names.py:66-107]() orchestrates the scan:
1.  Loads rules from `scripts/name-allowlist.json`.
2.  Uses `git ls-files -z` to get a list of tracked files [scripts/check-names.py:73]().
3.  Iterates through each tracked file, reads its content, and calls `violations` to find unexcused identifiers. Binary files (containing null bytes) are skipped [scripts/check-names.py:85-86]().
4.  Reports any found violations, including the file path, line, column, and the forbidden token.
5.  Crucially, it also checks for `unused` exceptions in the allowlist [scripts/check-names.py:95-96](). An exception that doesn't excuse any identifier is considered an error, as it could silently allow a forbidden name in the future [scripts/check-names.py:95-96]().

This mechanism ensures that retired names are actively removed from the codebase, while providing a controlled way to allow them in specific, justified contexts (e.g., for historical data, test fixtures, or stable protocol strings).

```mermaid
graph TD
    A[Start Scan] --> B{Load Rules from scripts/name-allowlist.json};
    B --> C{Get Tracked Files (git ls-files)};
    C --> D{For Each File};
    D --> E{Read File Content};
    E{Read File Content} -- "Is Binary?" --> F{Skip File};
    E --> G{Find FORBIDDEN Identifiers};
    G --> H{For Each Forbidden Match};
    H --> I{Check Against Allowlist Rules};
    I -- "Match Excused?" --> J{Mark Rule as Used};
    I -- "Not Excused?" --> K{Report Violation};
    J --> H;
    K --> H;
    H --> D;
    D --> L{Check for Unused Rules};
    L -- "Unused Rules Found?" --> M{Report Unused Rule};
    L -- "No Unused Rules" --> N{End Scan};
    M --> N;
    N -- "Violations or Unused Rules?" --> O{Exit with Error (1)};
    N -- "No Violations or Unused Rules" --> P{Exit Success (0)};

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
```
Title: Name Guard Workflow
Sources: [scripts/check-names.py:1-107](), [scripts/name-allowlist.json:1-272]()

## Bilingual Documentation Convention

OpenAgentCore supports bilingual documentation, primarily English and Chinese. The convention for managing these documents is as follows:

*   **Primary Language:** English documentation files are the canonical source.
*   **Translated Files:** Translated files are placed in a subdirectory named after the language code (e.g., `zh` for Chinese).
*   **Metadata:** Translated files include specific metadata at the top:
    *   `title`: The translated title of the page.
    *   `source`: The relative path to the original English source file.
    *   `source_hash`: A hash of the content of the original English source file at the time of translation. This helps in identifying when the English source has changed and the translation might need updating.

For example, the Chinese translation of `docs/development.md` is located at `docs/zh/development.md` and contains the following metadata:

```markdown
---
title: "开发 OpenAgentCore"
source: docs/development.md
source_hash: a3e1dc325f8500863c9424344ac010e9091912e72ac1bf66cca212c3f62192e8
---
```
Sources: [docs/zh/development.md:1-5]()

This convention ensures that:
*   Translations are clearly linked to their source.
*   Changes in the source document can be easily detected, prompting updates to translations.
*   The documentation website can correctly navigate and display bilingual content.

The `docs.json` file [docs.json:1-65]() defines the navigation structure for the documentation website, including redirects for old paths. This file is used by the VitePress documentation site to build the navigation and ensure correct routing for both English and translated pages.

---

# Page: Core Service (services/core)

# Core Service (services/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/core/IMPLEMENTATION.md](services/core/IMPLEMENTATION.md)
- [services/core/cmd/server/http_routes_test.go](services/core/cmd/server/http_routes_test.go)
- [services/core/cmd/server/main.go](services/core/cmd/server/main.go)
- [services/core/internal/api/admin_resources_test.go](services/core/internal/api/admin_resources_test.go)
- [services/core/internal/api/admin_runtime.go](services/core/internal/api/admin_runtime.go)
- [services/core/internal/api/admin_runtime_test.go](services/core/internal/api/admin_runtime_test.go)
- [services/core/internal/api/admin_summary.go](services/core/internal/api/admin_summary.go)
- [services/core/internal/api/dependencies.go](services/core/internal/api/dependencies.go)
- [services/core/internal/api/dependencies_test.go](services/core/internal/api/dependencies_test.go)
- [services/core/internal/api/fakes_test.go](services/core/internal/api/fakes_test.go)
- [services/core/internal/api/handler.go](services/core/internal/api/handler.go)
- [services/core/internal/sandbox/providers/configuration_flow_test.go](services/core/internal/sandbox/providers/configuration_flow_test.go)
- [services/core/internal/sessions/admin.go](services/core/internal/sessions/admin.go)

</details>



The `services/core` directory houses the OpenAgentCore orchestration daemon, a Go application responsible for managing the lifecycle of agents, sessions, and their underlying computational resources. It acts as the central brain, providing an API layer for external interaction, an execution engine to orchestrate agent turns, and a persistence layer for storing all operational data.

This page provides a high-level overview of the Core service's architecture and its main components. For in-depth technical details on each aspect, please refer to the linked child pages.

## Architecture Overview

The Core service is structured into several key components that work together to provide the OpenAgentCore functionality. These components include:

- **API Layer**: Handles all incoming HTTP requests, authentication, routing, and serialization/deserialization of data. It exposes both the public Agents API (`/v1`) and an administrative API (`/core/v1`).
- **Execution Engine**: Manages the scheduling and execution of agent turns within sandboxed environments. It orchestrates the runtime lifecycle, including compute allocation, observation, and cleanup.
- **Persistence Layer**: Responsible for storing all system data, including projects, agents, sessions, and their associated metadata, in a PostgreSQL database.

The `cmd/server/main.go` file is the entry point for the Core service, where all dependencies are wired together and the HTTP server is started [services/core/cmd/server/main.go:75-91]().

### Core Service Component Diagram

```mermaid
graph TD
    A[External Clients] -->|HTTP/WebSocket| B(API Layer);
    B --> C{Authentication & Authorization};
    C --> D[Routing & Handlers];
    D --> E[Execution Engine];
    D --> F[Persistence Layer];
    E --> G[Sandbox Infrastructure];
    E --> H[Runtime Daemon];
    F --> I[PostgreSQL Database];

    subgraph "services/core"
        B; C; D; E; F;
    end

    subgraph "External Services"
        G; H; I;
    end

    style B fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [services/core/cmd/server/main.go:75-91]()

## HTTP API Layer and Routing

The API layer is the primary interface for interacting with the Core service. It defines the public-facing Agents API (`/v1`) and an internal administrative API (`/core/v1`). This layer is responsible for request handling, authentication, authorization, and data serialization. It uses `go-chi/chi` for routing and includes middleware for logging and response headers [services/core/internal/api/handler.go:56-58]().

The `api.NewHandler` function constructs the main HTTP handler, taking a `Dependencies` struct that encapsulates all necessary services and configurations [services/core/internal/api/dependencies.go:104-114](). This dependency injection approach ensures that handlers are loosely coupled and testable.

For a detailed breakdown of the API endpoints, authentication mechanisms, and error handling, see [HTTP API Layer and Routing](#2.1).

Sources:
- [services/core/internal/api/handler.go:56-58]()
- [services/core/internal/api/dependencies.go:104-114]()

## Execution Engine and Runtime Lifecycle

The execution engine is at the heart of the Core service, managing the complex lifecycle of agent sessions and their interactions with sandboxed environments. It handles the scheduling of agent "turns," dispatches work to runtime daemons, and monitors the state of active computations. The engine is designed to manage compute resources efficiently, including waking and suspending environments as needed, and ensuring proper cleanup upon cancellation.

The `api.Execution` struct defines the interface for the execution worker's surface, including session admission, input admission, session archiving, and workspace management [services/core/internal/api/dependencies.go:72-85]().

For an in-depth look at how agent turns are scheduled, how workers and dispatchers operate, and the state machine governing runtime lifecycles, see [Execution Engine and Runtime Lifecycle](#2.2).

Sources:
- [services/core/internal/api/dependencies.go:72-85]()

## Persistence and Database

The persistence layer is responsible for reliable storage and retrieval of all data managed by the Core service. It primarily uses a PostgreSQL database, with schema definitions and migrations managed programmatically. The `sqlc` tool is used to generate Go code for interacting with the database, ensuring type safety and reducing boilerplate.

The `cmd/server/main.go` file initializes the PostgreSQL connection pool and applies database migrations during startup [services/core/cmd/server/main.go:103-117](). Various `pg` packages under `internal/persistence/postgres` provide adapters for different domain services, such as `agentpg` for agents, `sessionpg` for sessions, and `deploymentpg` for deployments [services/core/cmd/server/main.go:124-152]().

For a comprehensive understanding of the database schema, migration process, and how data is stored and accessed, see [Persistence and Database](#2.3).

Sources:
- [services/core/cmd/server/main.go:103-117]()
- [services/core/cmd/server/main.go:124-152]()

---

# Page: HTTP API Layer and Routing

# HTTP API Layer and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/core-errors.md](contracts/agents-api/core-errors.md)
- [contracts/agents-api/openapi.go](contracts/agents-api/openapi.go)
- [contracts/agents-api/session-diagnostics.md](contracts/agents-api/session-diagnostics.md)
- [packages/agents-client/src/sandbox-e2b-error-params.test.ts](packages/agents-client/src/sandbox-e2b-error-params.test.ts)
- [packages/agents-client/src/session-diagnostics.test.ts](packages/agents-client/src/session-diagnostics.test.ts)
- [packages/agents-client/src/session-diagnostics.ts](packages/agents-client/src/session-diagnostics.ts)
- [scripts/build-core.sh](scripts/build-core.sh)
- [services/core/IMPLEMENTATION.md](services/core/IMPLEMENTATION.md)
- [services/core/cmd/server/http_routes_test.go](services/core/cmd/server/http_routes_test.go)
- [services/core/cmd/server/main.go](services/core/cmd/server/main.go)
- [services/core/internal/api/admin_resources_test.go](services/core/internal/api/admin_resources_test.go)
- [services/core/internal/api/admin_runtime.go](services/core/internal/api/admin_runtime.go)
- [services/core/internal/api/admin_runtime_test.go](services/core/internal/api/admin_runtime_test.go)
- [services/core/internal/api/admin_summary.go](services/core/internal/api/admin_summary.go)
- [services/core/internal/api/contract_routes_test.go](services/core/internal/api/contract_routes_test.go)
- [services/core/internal/api/dependencies.go](services/core/internal/api/dependencies.go)
- [services/core/internal/api/dependencies_test.go](services/core/internal/api/dependencies_test.go)
- [services/core/internal/api/fakes_test.go](services/core/internal/api/fakes_test.go)
- [services/core/internal/api/handler.go](services/core/internal/api/handler.go)
- [services/core/internal/api/openapi_docs.go](services/core/internal/api/openapi_docs.go)
- [services/core/internal/api/openapi_docs_test.go](services/core/internal/api/openapi_docs_test.go)
- [services/core/internal/api/routing_test.go](services/core/internal/api/routing_test.go)
- [services/core/internal/sandbox/providers/configuration_flow_test.go](services/core/internal/sandbox/providers/configuration_flow_test.go)
- [services/core/internal/sessions/admin.go](services/core/internal/sessions/admin.go)

</details>



This page provides a high-level overview of the HTTP API layer and routing within the OpenAgentCore (OAC) `services/core` component. It covers how API handlers are wired, dependency injection, the distinction between `/v1` and `/core/v1` routing, serving OpenAPI documentation, the error model, and key session and model-default endpoints. Detailed explanations for each of these topics are provided in linked child pages.

## API Handler Wiring and Dependency Injection

The OAC Core service uses a structured approach for wiring HTTP API handlers and managing their dependencies. All handlers are defined within the `services/core/internal/api` package. The central component for this is the `api.Handler` struct, which encapsulates all necessary services and configurations.

The `api.NewHandler` function is responsible for constructing the main HTTP handler. It takes a single `api.Dependencies` struct as an argument, which is a comprehensive collection of interfaces representing various application areas (e.g., `Projects`, `Sessions`, `Vaults`). This design enforces a clear separation of concerns and facilitates testability. Each field in `api.Dependencies` is an interface, ensuring that handlers interact with services through well-defined contracts rather than concrete implementations. This allows for easy substitution of mock implementations during testing, as demonstrated by the `fake<Area>` structs in `services/core/internal/api/fakes_test.go` [services/core/internal/api/fakes_test.go:43-172]().

The `api.Dependencies` struct is built only once in `cmd/server/main.go` [services/core/cmd/server/main.go:108-160](), where concrete implementations of the various service interfaces (e.g., `agentpg.New`, `vaultpg.New`) are instantiated and passed to `api.NewHandler`. This ensures that all dependencies are resolved at startup.

```mermaid
graph TD
    A[cmd/server/main.go] --> B{Instantiate Services};
    B --> C[api.Dependencies];
    C --> D[api.NewHandler(deps)];
    D --> E[api.Handler];
    E -- "Registers Routes" --> F[chi.Mux Router];
    F -- "Handles HTTP Requests" --> G{API Endpoints};

    subgraph "Dependency Injection Flow"
        B -- "e.g., agentpg.New, vaultpg.New" --> C;
    end

    subgraph "API Layer"
        D -- "Validates Dependencies" --> E;
        E -- "Contains all service interfaces" --> C;
    end
```
Sources:
- `services/core/IMPLEMENTATION.md` [services/core/IMPLEMENTATION.md:9-9]()
- `services/core/cmd/server/main.go` [services/core/cmd/server/main.go:108-160]()
- `services/core/internal/api/dependencies.go` [services/core/internal/api/dependencies.go:16-70]()
- `services/core/internal/api/fakes_test.go` [services/core/internal/api/fakes_test.go:43-172]()

## `/v1` vs `/core/v1` Routing

OpenAgentCore distinguishes between two primary API prefixes: `/v1` and `/core/v1`. This distinction is crucial for segmenting the API surface based on its intended audience and authentication requirements.

*   **`/v1` (Agents API)**: This prefix is used for the public-facing Agents API, which is designed for product integrations and end-user interactions. It largely adheres to the OpenAI Agents API specification. Requests to `/v1` endpoints are authenticated using project-specific API keys. Examples include endpoints for managing agents, sessions, files, and vaults [services/core/internal/api/handler.go:77-123]().
*   **`/core/v1` (Core Administration API)**: This prefix is reserved for administrative and internal operations of the OAC Core service. These endpoints are typically used by the OAC console or other internal tools for managing the deployment, sandbox infrastructure, and monitoring. Authentication for `/core/v1` endpoints requires a "Core key" or "DeploymentAdminAuth" [services/core/cmd/server/main.go:10-15](), which grants higher privileges. Examples include endpoints for sandbox deployment management, node enrollment, and runtime observations [services/core/internal/api/admin_runtime.go:49-50]().

The routing logic is implemented using the `go-chi/chi` router [services/core/internal/api/handler.go:16-17](). The `(*Handler).routes()` method [services/core/internal/api/handler.go:55-125]() defines the various routes and their associated handlers, applying different authentication middleware (`h.authenticateProject` for `/v1` and `h.authenticateCore` for `/core/v1`) based on the path prefix.

```mermaid
graph TD
    A[HTTP Request] --> B{Router (chi.Mux)};
    B -- "/v1/*" --> C{Authenticate Project};
    C -- "Project API Key" --> D[Agents API Handlers];
    D -- "e.g., /v1/agents, /v1/sessions" --> E[Public-facing Operations];

    B -- "/core/v1/*" --> F{Authenticate Core};
    F -- "Core Key / DeploymentAdminAuth" --> G[Core Admin API Handlers];
    G -- "e.g., /core/v1/sandbox/deployment, /core/v1/sandbox/runtime-observations" --> H[Administrative Operations];

    B -- "/healthz" --> I[Health Check];
    B -- "/openapi.json" --> J[OpenAPI Docs];
```
Sources:
- `services/core/cmd/server/main.go` [services/core/cmd/server/main.go:10-15]()
- `services/core/internal/api/handler.go` [services/core/internal/api/handler.go:55-125]()
- `services/core/internal/api/admin_runtime.go` [services/core/internal/api/admin_runtime.go:49-50]()

## OpenAPI Documentation Serving

OpenAgentCore automatically serves its OpenAPI documentation, making the API contract discoverable and facilitating client development. The OpenAPI specification for the public `/v1` Agents API is pinned to the upstream OpenAI Agents API contract.

The `registerOpenAPIDocsRoutes` function [services/core/internal/api/handler.go:63]() is responsible for adding the routes that serve the OpenAPI specification. This typically includes endpoints like `/openapi.json` or similar, providing a machine-readable description of the API. The documentation is generated from annotations in the Go source code, as indicated by the `@title`, `@version`, `@description`, and `@securityDefinitions` comments in `services/core/cmd/server/main.go` [services/core/cmd/server/main.go:3-21]().

For details, see [Admin / Core API Surface](#2.1.1).

Sources:
- `services/core/cmd/server/main.go` [services/core/cmd/server/main.go:3-21]()
- `services/core/internal/api/handler.go` [services/core/internal/api/handler.go:63]()

## Error Model

OpenAgentCore employs a consistent error model across its HTTP APIs to provide clear and actionable feedback to clients. The error structure and codes differ slightly between the `/v1` (Agents API) and `/core/v1` (Core Administration API) endpoints.

*   **`/core/v1` Errors**: Errors on `/core/v1` endpoints use a specific JSON envelope that includes `message`, `type`, `code`, and an optional `param`. The `code` is stable and intended for programmatic handling, while `message` is human-readable. Some errors may also include an optional `details` object for additional context. For example, `invalid_admin_key` is returned for missing or invalid Core keys [contracts/agents-api/core-errors.md:8-8]().
*   **`/v1` Errors**: Errors on `/v1` and `/api/v1` endpoints maintain their own envelopes and do not include `details`. They follow the error conventions of the upstream OpenAI Agents API.

The `services/core/internal/api/testdata/core-errors.json` file serves as a shared catalog for all `/core/v1` error codes, ensuring consistency. Clients are advised to act on the `code` and `param` fields and never parse the `message` for logic.

For details, see [Error Model and Diagnostics Contracts](#5.3).

Sources:
- `contracts/agents-api/core-errors.md` [contracts/agents-api/core-errors.md:5-11]()
- `services/core/IMPLEMENTATION.md` [services/core/IMPLEMENTATION.md:17-18]()

## Session and Model-Default Endpoints

The HTTP API layer provides dedicated endpoints for managing session configurations and default settings for agents and models. These endpoints allow users and administrators to define how agents behave and which models they utilize.

*   **Session Configuration**: Endpoints under `/v1/agents/sessions` [services/core/internal/api/handler.go:102-106]() allow for the creation, listing, retrieval, updating, and deletion of sessions. Session creation can involve atomically reserving or admitting initial text with the session [services/core/internal/api/handler.go:127-128]().
*   **Saved Agent Defaults**: The API supports managing agent configurations, including their default settings. Endpoints like `/v1/agents` [services/core/internal/api/handler.go:88-92]() enable CRUD operations for agents.
*   **Model Defaults**: The system allows for defining default model configurations. This includes endpoints for managing `ModelProviders` and `ModelConfigurations`.
*   **Environment Templates**: Endpoints under `/v1/agents/environments/templates` [services/core/internal/api/handler.go:93-97]() manage environment templates, which define the execution environment for agents.

These endpoints are crucial for setting up and managing the operational parameters of agents within the OAC ecosystem.

For details, see [Session Configuration and Execution Settings](#2.1.2).

Sources:
- `services/core/internal/api/handler.go` [services/core/internal/api/handler.go:88-97]()
- `services/core/internal/api/handler.go` [services/core/internal/api/handler.go:102-106]()
- `services/core/internal/api/handler.go` [services/core/internal/api/handler.go:127-128]()

---

# Page: Admin / Core API Surface

# Admin / Core API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/admin-api.md](contracts/agents-api/admin-api.md)
- [contracts/agents-api/core-metrics.md](contracts/agents-api/core-metrics.md)
- [contracts/agents-api/core.openapi.yaml](contracts/agents-api/core.openapi.yaml)
- [contracts/agents-api/sessions-events.md](contracts/agents-api/sessions-events.md)
- [contracts/agents-api/zh/admin-api.md](contracts/agents-api/zh/admin-api.md)
- [contracts/agents-api/zh/core-metrics.md](contracts/agents-api/zh/core-metrics.md)
- [contracts/agents-api/zh/harness-catalog.md](contracts/agents-api/zh/harness-catalog.md)
- [contracts/agents-api/zh/sessions-events.md](contracts/agents-api/zh/sessions-events.md)
- [docs/zh/api/public-agent-api.md](docs/zh/api/public-agent-api.md)
- [packages/agents-client/src/generated/core-api.ts](packages/agents-client/src/generated/core-api.ts)
- [services/core/internal/api/admin_resources.go](services/core/internal/api/admin_resources.go)
- [services/core/internal/persistence/postgres/sessionpg/admin.go](services/core/internal/persistence/postgres/sessionpg/admin.go)
- [services/core/internal/persistence/postgres/sessionpg/admin_test.go](services/core/internal/persistence/postgres/sessionpg/admin_test.go)

</details>



This page details the administrative API surface of OpenAgentCore, accessible via the `/core/v1` endpoint. This API is designed for managing the OpenAgentCore installation, including projects, API keys, resource management, sandbox deployments, monitoring, and auditing. It is primarily consumed by the Web console for signed-in administrators and by operators scripting on the Core host. Applications should **never** call the `/core/v1` API; they interact with the system through the public Agents API (`/v1`).

The API contract is defined in `contracts/agents-api/core.openapi.yaml` [contracts/agents-api/core.openapi.yaml](). Further details and usage instructions are provided in `contracts/agents-api/admin-api.md` [contracts/agents-api/admin-api.md]().

## Authentication

All requests to `/core/v1` require authentication using a Core key. This key is a bearer token provided in the `Authorization` header [contracts/agents-api/admin-api.md:10-11]().

- Core validates the SHA-256 hash of the provided bearer token against the Core key digest loaded from `generated/core-key-digests.json` [contracts/agents-api/admin-api.md:12-13]().
- The Core key is exclusively for `/core/v1` access. Project API keys will receive a `401` error here, and the Core key will receive a `401` on `/v1` and `/api/v1` endpoints [contracts/agents-api/admin-api.md:15]().
- An optional `X-Core-Console-Actor` header can be sent to label the caller for audit purposes, but it is not used for authorization [contracts/agents-api/admin-api.md:16-17]().

## API Routes and Endpoints

The `/core/v1` API exposes a variety of endpoints for administrative tasks. These routes are handled by the `Handler` struct in `services/core/internal/api/admin_resources.go` [services/core/internal/api/admin_resources.go:15-19]().

### Core-Wide Endpoints

These endpoints provide information and management capabilities for the entire Core installation, not specific to a project.

| Route | Purpose | OpenAPI Definition |
|---|---|---|
| `GET /metrics` | Reports Core's operational health, including process, execution, database, and job metrics. | `#/paths/~1core~1v1~1metrics` [contracts/agents-api/core.openapi.yaml]() |
| `GET /summary` | Provides session counts and usage aggregated by Project, Agent, or API key. | `#/paths/~1core~1v1~1summary` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/runtime-observations` | Lists current runtime observations across all sandboxes. | `#/paths/~1core~1v1~1sandbox~1runtime-observations` [contracts/agents-api/core.openapi.yaml]() |
| `GET /audit-log` | Retrieves a log of administrator write operations. | `#/paths/~1core~1v1~1audit-log` [contracts/agents-api/core.openapi.yaml]() |
| `GET /request-logs` | Provides a diagnostic log of recent public (`/v1`) and administration (`/core/v1`) HTTP requests. | `#/paths/~1core~1v1~1request-logs` [contracts/agents-api/core.openapi.yaml]() |
| `GET /harnesses` | Lists enabled harnesses and their default model configurations. | `#/paths/~1core~1v1~1harnesses` [contracts/agents-api/core.openapi.yaml]() |
| `GET /harnesses/{harness}/model-configuration` | Retrieves the deployment default model for a specific harness. | `#/paths/~1core~1v1~1harnesses~1{harness}~1model-configuration` [contracts/agents-api/core.openapi.yaml]() |
| `GET /installation` | Provides facts about the Core installation, such as public URL, API base URL, and source commit. | `#/paths/~1core~1v1~1installation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /workspace-storage` | Reads the selected independent workspace filesystem configuration. | `#/paths/~1core~1v1~1workspace-storage` [contracts/agents-api/core.openapi.yaml]() |
| `PUT /workspace-storage` | Selects and configures the independent workspace filesystem. | `#/paths/~1core~1v1~1workspace-storage` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/deployment` | Retrieves sandbox provider, resources, runtime, and idle suspension policy. | `#/paths/~1core~1v1~1sandbox~1deployment` [contracts/agents-api/core.openapi.yaml]() |
| `POST /sandbox/deployment/reset` | Resets the sandbox deployment. | `#/paths/~1core~1v1~1sandbox~1deployment~1reset` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/providers/{provider}/discovery` | Discovers provider-specific configurations, such as E2B templates. | `#/paths/~1core~1v1~1sandbox~1providers~1{provider}~1discovery` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/enrollment-tokens` | Manages node enrollment tokens. | `#/paths/~1core~1v1~1sandbox~1enrollment-tokens` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes` | Lists nodes and their allocations and host history. | `#/paths/~1core~1v1~1sandbox~1nodes` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes/{node_id}` | Retrieves details for a specific node. | `#/paths/~1core~1v1~1sandbox~1nodes~1{node_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /sandbox/nodes/{node_id}/allocations` | Lists allocations for a specific node. | `#/paths/~1core~1v1~1sandbox~1nodes~1{node_id}~1allocations` [contracts/agents-api/core.openapi.yaml]() |

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

### Project-Specific Endpoints

These endpoints manage resources within a specific project, identified by `{project_id}`. The `adminResourceScope` middleware [services/core/internal/api/admin_resources.go:21-29]() extracts the `project_id` from the request path and sets it in the request context for downstream handlers.

| Route | Purpose | OpenAPI Definition |
|---|---|---|
| `GET /projects` | Lists all projects. | `#/paths/~1core~1v1~1projects` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects` | Creates a new project. | `#/paths/~1core~1v1~1projects` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}` | Retrieves details for a specific project. | `#/paths/~1core~1v1~1projects~1{project_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}` | Renames a project. | `#/paths/~1core~1v1~1projects~1{project_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/archive` | Archives a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/keys` | Lists API keys for a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/keys` | Issues a new API key for a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/keys/{key_id}` | Retrieves details for a specific API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/keys/{key_id}` | Deletes an API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1keys~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/agents` | Lists agents within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/agents/{agent_id}` | Retrieves details for a specific agent. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents~1{agent_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/agents/{agent_id}` | Deletes an agent. | `#/paths/~1core~1v1~1projects~1{project_id}~1agents~1{agent_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environment-templates` | Lists environment templates within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environment-templates/{environment_template_id}` | Retrieves details for a specific environment template. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates~1{environment_template_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/environment-templates/{environment_template_id}` | Deletes an environment template. | `#/paths/~1core~1v1~1projects~1{project_id}~1environment-templates~1{environment_template_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills` | Lists skills within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}` | Retrieves details for a specific skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/skills/{skill_id}` | Deletes a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/content` | Retrieves the content of a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions` | Lists versions of a skill. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions/{version}` | Retrieves details for a specific skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/skills/{skill_id}/versions/{version}` | Deletes a skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/skills/{skill_id}/versions/{version}/content` | Retrieves the content of a skill version. | `#/paths/~1core~1v1~1projects~1{project_id}~1skills~1{skill_id}~1versions~1{version}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/files` | Lists source files within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1files` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/files/{file_id}` | Retrieves details for a specific source file. | `#/paths/~1core~1v1~1projects~1{project_id}~1files~1{file_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/files/{file_id}` | Deletes a source file. | `#/paths/~1core~1v1~1projects~1{project_id}~1files~1{file_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults` | Lists vaults within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}` | Retrieves details for a specific vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/vaults/{vault_id}` | Deletes a vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}/credentials` | Lists credentials within a vault. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}` | Retrieves details for a specific credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials~1{credential_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}` | Deletes a credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1vaults~1{vault_id}~1credentials~1{credential_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions` | Lists sessions within a project. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}` | Retrieves details for a specific session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/diagnostics` | Retrieves diagnostics for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1diagnostics` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}/diagnostics` | Retrieves diagnostics for a specific turn within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns~1{turn_id}~1diagnostics` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/sessions/{session_id}` | Deletes a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}` [contracts/agents-api/core.openapi.yaml]() |
| `POST /projects/{project_id}/sessions/{session_id}/archive` | Archives a hosted session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/archive` | Retrieves a session archive. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1archive` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns` | Lists turns within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}` | Retrieves details for a specific turn. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1turns~1{turn_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/items` | Lists items within a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1items` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts` | Lists artifacts for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}` | Retrieves details for a specific artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}` [contracts/agents-api/core.openapi.yaml]() |
| `DELETE /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}` | Deletes an artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}/content` | Retrieves the content of an artifact. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1artifacts~1{artifact_id}~1content` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/execution-configuration` | Retrieves the frozen model, harness, and provider selection for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1execution-configuration` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/runtime-observation` | Retrieves current runtime observations for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1runtime-observation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/sessions/{session_id}/runtime-history` | Retrieves stored runtime history for a session. | `#/paths/~1core~1v1~1projects~1{project_id}~1sessions~1{session_id}~1runtime-history` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/resource-owners` | Identifies which API key created a resource. | `#/paths/~1core~1v1~1projects~1{project_id}~1resource-owners` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/write-operations` | Lists write operations by each API key. | `#/paths/~1core~1v1~1projects~1{project_id}~1write-operations` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/installation` | Provides installation commands for a `self_hosted` environment. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1installation` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/executor-credentials` | Manages executor credentials for a `self_hosted` environment. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1executor-credentials` [contracts/agents-api/core.openapi.yaml]() |
| `GET /projects/{project_id}/environments/{environment_id}/executor-credentials/{key_id}` | Retrieves details for a specific executor credential. | `#/paths/~1core~1v1~1projects~1{project_id}~1environments~1{environment_id}~1executor-credentials~1{key_id}` [contracts/agents-api/core.openapi.yaml]() |

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

### Admin API Surface Diagram

The following diagram illustrates the relationship between the administrative API endpoints and the underlying data structures and services.

```mermaid
graph TD
    subgraph "Admin API Surface (/core/v1)"
        A[GET /metrics] --> CM(Core Metrics)
        B[GET /summary] --> AS(Admin Summary)
        C[GET /sandbox/runtime-observations] --> ARTO(Admin Runtime Observations)
        D[GET /audit-log] --> AAO(Admin Audit Operations)
        E[GET /request-logs] --> RQL(Request Log)
        F[GET /harnesses] --> CHL(Core Harness List)
        G[GET /harnesses/{harness}/model-configuration] --> HMC(Harness Model Configuration)
        H[GET /installation] --> IF(Installation Facts)
        I[GET/PUT /workspace-storage] --> WS(Workspace Storage)
        J[GET /sandbox/deployment] --> SD(Sandbox Deployment)
        K[POST /sandbox/deployment/reset] --> SD
        L[GET /sandbox/providers/{provider}/discovery] --> SPD(Sandbox Provider Discovery)
        M[GET /sandbox/enrollment-tokens] --> SET(Sandbox Enrollment Tokens)
        N[GET /sandbox/nodes] --> SN(Sandbox Nodes)
        O[GET /sandbox/nodes/{node_id}] --> SN
        P[GET /sandbox/nodes/{node_id}/allocations] --> SN
        Q[GET /projects] --> PList(Project List)
        R[POST /projects] --> PCreate(Project Create)
        S[GET /projects/{project_id}] --> PGet(Project Get)
        T[POST /projects/{project_id}] --> PRename(Project Rename)
        U[POST /projects/{project_id}/archive] --> PArchive(Project Archive)
        V[GET /projects/{project_id}/keys] --> PKList(Project Key List)
        W[POST /projects/{project_id}/keys] --> PKIssue(Project Key Issue)
        X[GET /projects/{project_id}/keys/{key_id}] --> PKGet(Project Key Get)
        Y[DELETE /projects/{project_id}/keys/{key_id}] --> PKDelete(Project Key Delete)
        Z[GET /projects/{project_id}/agents] --> AList(Agent List)
        AA[GET /projects/{project_id}/agents/{agent_id}] --> AGet(Agent Get)
        AB[DELETE /projects/{project_id}/agents/{agent_id}] --> ADelete(Agent Delete)
        AC[GET /projects/{project_id}/environment-templates] --> ETList(Environment Template List)
        AD[GET /projects/{project_id}/environment-templates/{environment_template_id}] --> ETGet(Environment Template Get)
        AE[DELETE /projects/{project_id}/environment-templates/{environment_template_id}] --> ETDelete(Environment Template Delete)
        AF[GET /projects/{project_id}/skills] --> SList(Skill List)
        AG[GET /projects/{project_id}/skills/{skill_id}] --> SGet(Skill Get)
        AH[DELETE /projects/{project_id}/skills/{skill_id}] --> SDelete(Skill Delete)
        AI[GET /projects/{project_id}/skills/{skill_id}/content] --> SContent(Skill Content)
        AJ[GET /projects/{project_id}/skills/{skill_id}/versions] --> SVList(Skill Version List)
        AK[GET /projects/{project_id}/skills/{skill_id}/versions/{version}] --> SVGet(Skill Version Get)
        AL[DELETE /projects/{project_id}/skills/{skill_id}/versions/{version}] --> SVDelete(Skill Version Delete)
        AM[GET /projects/{project_id}/skills/{skill_id}/versions/{version}/content] --> SVContent(Skill Version Content)
        AN[GET /projects/{project_id}/files] --> FList(File List)
        AO[GET /projects/{project_id}/files/{file_id}] --> FGet(File Get)
        AP[DELETE /projects/{project_id}/files/{file_id}] --> FDelete(File Delete)
        AQ[GET /projects/{project_id}/vaults] --> VList(Vault List)
        AR[GET /projects/{project_id}/vaults/{vault_id}] --> VGet(Vault Get)
        AS[DELETE /projects/{project_id}/vaults/{vault_id}] --> VDelete(Vault Delete)
        AT[GET /projects/{project_id}/vaults/{vault_id}/credentials] --> CList(Credential List)
        AU[GET /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}] --> CGet(Credential Get)
        AV[DELETE /projects/{project_id}/vaults/{vault_id}/credentials/{credential_id}] --> CDelete(Credential Delete)
        AW[GET /projects/{project_id}/sessions] --> SesList(Session List)
        AX[GET /projects/{project_id}/sessions/{session_id}] --> SesGet(Session Get)
        AY[GET /projects/{project_id}/sessions/{session_id}/diagnostics] --> SesDiag(Session Diagnostics)
        AZ[GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}/diagnostics] --> TurnDiag(Turn Diagnostics)
        BA[DELETE /projects/{project_id}/sessions/{session_id}] --> SesDelete(Session Delete)
        BB[POST /projects/{project_id}/sessions/{session_id}/archive] --> SesArchive(Session Archive)
        BC[GET /projects/{project_id}/sessions/{session_id}/archive] --> SesArchiveGet(Session Archive Get)
        BD[GET /projects/{project_id}/sessions/{session_id}/turns] --> TurnList(Turn List)
        BE[GET /projects/{project_id}/sessions/{session_id}/turns/{turn_id}] --> TurnGet(Turn Get)
        BF[GET /projects/{project_id}/sessions/{session_id}/items] --> ItemList(Item List)
        BG[GET /projects/{project_id}/sessions/{session_id}/artifacts] --> ArtList(Artifact List)
        BH[GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}] --> ArtGet(Artifact Get)
        BI[DELETE /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}] --> ArtDelete(Artifact Delete)
        BJ[GET /projects/{project_id}/sessions/{session_id}/artifacts/{artifact_id}/content] --> ArtContent(Artifact Content)
        BK[GET /projects/{project_id}/sessions/{session_id}/execution-configuration] --> SesExecConfig(Session Execution Configuration)
        BL[GET /projects/{project_id}/sessions/{session_id}/runtime-observation] --> SesRTO(Session Runtime Observation)
        BM[GET /projects/{project_id}/sessions/{session_id}/runtime-history] --> SesRTH(Session Runtime History)
        BN[GET /projects/{project_id}/resource-owners] --> RO(Resource Owners)
        BO[GET /projects/{project_id}/write-operations] --> WO(Write Operations)
        BP[GET /projects/{project_id}/environments/{environment_id}/installation] --> EnvInstall(Environment Installation)
        BQ[GET /projects/{project_id}/environments/{environment_id}/executor-credentials] --> EnvExecCred(Environment Executor Credentials)
        BR[GET /projects/{project_id}/environments/{environment_id}/executor-credentials/{key_id}] --> EnvExecCredGet(Environment Executor Credential Get)
    end

    subgraph "Core Internal Services"
        DB[(PostgreSQL Database)]
        ExecEngine[Execution Engine]
        SandboxMgr[Sandbox Manager]
        AuditLog[Audit Log Service]
        MetricsSvc[Metrics Service]
        RequestLogSvc[Request Log Service]
    end

    CM --> MetricsSvc
    AS --> DB
    ARTO --> SandboxMgr
    AAO --> AuditLog
    RQL --> RequestLogSvc
    CHL --> ExecEngine
    HMC --> ExecEngine
    IF --> DB
    WS --> DB
    SD --> SandboxMgr
    SPD --> SandboxMgr
    SET --> SandboxMgr
    SN --> SandboxMgr
    PList --> DB
    PCreate --> DB
    PGet --> DB
    PRename --> DB
    PArchive --> DB
    PKList --> DB
    PKIssue --> DB
    PKGet --> DB
    PKDelete --> DB
    AList --> DB
    AGet --> DB
    ADelete --> DB
    ETList --> DB
    ETGet --> DB
    ETDelete --> DB
    SList --> DB
    SGet --> DB
    SDelete --> DB
    SContent --> DB
    SVList --> DB
    SVGet --> DB
    SVDelete --> DB
    SVContent --> DB
    FList --> DB
    FGet --> DB
    FDelete --> DB
    VList --> DB
    VGet --> DB
    VDelete --> DB
    CList --> DB
    CGet --> DB
    CDelete --> DB
    SesList --> DB
    SesGet --> DB
    SesDiag --> DB
    TurnDiag --> DB
    SesDelete --> DB
    SesArchive --> DB
    SesArchiveGet --> DB
    TurnList --> DB
    TurnGet --> DB
    ItemList --> DB
    ArtList --> DB
    ArtGet --> DB
    ArtDelete --> DB
    ArtContent --> DB
    SesExecConfig --> DB
    SesRTO --> ExecEngine
    SesRTH --> DB
    RO --> DB
    WO --> DB
    EnvInstall --> DB
    EnvExecCred --> DB
    EnvExecCredGet --> DB

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    classDef api fill:#f9f,stroke:#333,stroke-width:2px;
    classDef service fill:#9cf,stroke:#333,stroke-width:2px;
    classDef db fill:#9c9,stroke:#333,stroke-width:2px;

    class A,B,C,D,E,F,G,H,I,J,K,L,M,N,O,P,Q,R,S,T,U,V,W,X,Y,Z,AA,AB,AC,AD,AE,AF,AG,AH,AI,AJ,AK,AL,AM,AN,AO,AP,AQ,AR,AS,AT,AU,AV,AW,AX,AY,AZ,BA,BB,BC,BD,BE,BF,BG,BH,BI,BJ,BK,BL,BM,BN,BO,BP,BQ,BR api;
    class CM,AS,ARTO,AAO,RQL,CHL,HMC,IF,WS,SD,SPD,SET,SN,PList,PCreate,PGet,PRename,PArchive,PKList,PKIssue,PKGet,PKDelete,AList,AGet,ADelete,ETList,ETGet,ETDelete,SList,SGet,SDelete,SContent,SVList,SVGet,SVDelete,SVContent,FList,FGet,FDelete,VList,VGet,VDelete,CList,CGet,CDelete,SesList,SesGet,SesDiag,TurnDiag,SesDelete,SesArchive,SesArchiveGet,TurnList,TurnGet,ItemList,ArtList,ArtGet,ArtDelete,ArtContent,SesExecConfig,SesRTO,SesRTH,RO,WO,EnvInstall,EnvExecCred,EnvExecCredGet service;
    class DB db;
```
Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()
- `services/core/internal/api/admin_resources.go` []()

## Data Structures

The `core.openapi.yaml` [contracts/agents-api/core.openapi.yaml]() defines the data structures used by the Admin API. Key structures include:

- `adminaudit.Operation` [contracts/agents-api/core.openapi.yaml:3-37](): Represents an administrative audit operation, detailing the action, actor, resource, and timestamps.
- `adminaudit.Page` [contracts/agents-api/core.openapi.yaml:38-52](): A paginated list of `adminaudit.Operation` objects.
- `api.AdminRuntimeObservation` [contracts/agents-api/core.openapi.yaml:53-62](): An observation of a runtime, including its details and the associated project ID.
- `api.AdminRuntimeObservationDetail` [contracts/agents-api/core.openapi.yaml:63-162](): Detailed runtime observation, including CPU, disk, memory, lifecycle state, and provider information.
- `api.AdminRuntimeObservationList` [contracts/agents-api/core.openapi.yaml:163-187](): A paginated list of `api.AdminRuntimeObservation` objects.
- `api.AdminSessionArchiveRequest` [contracts/agents-api/core.openapi.yaml:188-194](): Request body for archiving a session.
- `api.AdminSessionCounts` [contracts/agents-api/core.openapi.yaml:195-213](): Counts of sessions by status (failed, idle, in_progress, requires_action, total).
- `api.AdminSummaryResponse` [contracts/agents-api/core.openapi.yaml:214-227](): A paginated list of `api.AdminSummaryRow` objects for summary data.
- `api.AdminSummaryRow` [contracts/agents-api/core.openapi.yaml:228-261](): A single row in the admin summary, containing agent ID, asset counts, usage coverage, session counts, and token usage.
- `api.AdminUsageCoverage` [contracts/agents-api/core.openapi.yaml:262-275](): Details on usage coverage, including measured and total sessions.
- `api.CoreAPIError` [contracts/agents-api/core.openapi.yaml:276-282](): Standard error response structure for the Core API.

These OpenAPI definitions are used to generate client-side types, such as those found in `packages/agents-client/src/generated/core-api.ts` [packages/agents-client/src/generated/core-api.ts](). For example, `AdminRuntimeObservation` [packages/agents-client/src/generated/core-api.ts:22-25]() and `AdminSummaryRow` [packages/agents-client/src/generated/core-api.ts:81-91]() are directly derived from the OpenAPI specification.

Sources:
- `contracts/agents-api/core.openapi.yaml` []()
- `packages/agents-client/src/generated/core-api.ts` []()

## Admin Summary and Runtime Handlers

The `Admin` interface [services/core/internal/api/admin_resources.go:15-19]() defines methods for reading cross-project session views, including `ReadAdminSummary` and `ListAdminRuntimeTargets`.

### Admin Summary

The `GET /core/v1/summary` endpoint provides an overview of session counts and usage. The `ReadAdminSummary` method [services/core/internal/api/admin_resources.go:17]() in the `Admin` interface is responsible for fetching this data.

The implementation in `sessionpg.Store` [services/core/internal/persistence/postgres/sessionpg/admin.go:58-100]() retrieves asset counts and iterates through sessions based on provided filters. It uses `sqlc.AdminAssetCounts` and `sqlc.AdminSummarySessions` queries to gather the data from the PostgreSQL database.

```mermaid
graph TD
    subgraph "Admin Summary Data Flow"
        A[GET /core/v1/summary] --> B{Handler.adminSummary}
        B --> C{Admin.ReadAdminSummary(ctx, tenantID, filter, visitFunc)}
        C --> D{sessionpg.Store.ReadAdminSummary}
        D --> E{sqlc.New(tx).AdminAssetCounts}
        D --> F{sqlc.New(tx).AdminSummarySessions}
        E --> G[AdminAssetCounts]
        F --> H[Session Data]
        H --> I{loadSessionActivity}
        I --> J[AdminSummaryRow]
        J --> K{visitFunc(session, creator)}
        K --> L[AdminSummaryResponse]
    end
```
Sources:
- `services/core/internal/api/admin_resources.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin_test.go` []()

### Admin Runtime Observations

The `GET /core/v1/sandbox/runtime-observations` endpoint provides a list of current runtime observations. The `ListAdminRuntimeTargets` method [services/core/internal/api/admin_resources.go:18]() in the `Admin` interface is used for this purpose.

The `sessionpg.Store.ListAdminRuntimeTargets` function [services/core/internal/persistence/postgres/sessionpg/admin.go:15-56]() retrieves live session runtime targets from the database. It supports pagination and sorting.

Sources:
- `services/core/internal/api/admin_resources.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin.go` []()
- `services/core/internal/persistence/postgres/sessionpg/admin_test.go` []()

## Core Metrics Endpoint

The `GET /core/v1/metrics` endpoint provides operational metrics for the Core service itself. This includes:

- **Service Status**: `running` or `degraded`, along with revision and start time.
- **Execution Metrics**: Slots in use, total slots, queued/in-progress turns, connected daemons, queue wait times, and interrupted/unavailable execution counts.
- **Database Metrics**: Ping latency, connection pool usage, and database size.
- **Process Metrics**: Memory usage (Go heap, RSS), goroutine count, CPU usage, and cgroup limits.
- **Background Jobs**: Status and statistics for scheduler, runtime sampler, and cleanup jobs.

The `range` query parameter (`1h`, `6h`, `24h`, `7d`) controls the time window and resolution of the historical data [contracts/agents-api/core-metrics.md:5]().

Sources:
- `contracts/agents-api/core-metrics.md` []()
- `contracts/agents-api/core.openapi.yaml` []()

## Request Log Endpoint

The `GET /core/v1/request-logs` endpoint provides a diagnostic log of recent HTTP requests to both the public (`/v1`) and administration (`/core/v1`) APIs [contracts/agents-api/admin-api.md:44-46]().

- Each API instance retains the most recent 1,000 started requests for each surface (`public` and `admin`) independently [contracts/agents-api/admin-api.md:50]().
- Query parameters allow filtering by `surface`, `limit`, `request_id`, `outcome` (all, errors, active), and `method` [contracts/agents-api/admin-api.md:50-52]().
- The response includes `object: "core.request_log.list"`, instance identifiers, surface, capacity, and a `data` array of request records [contracts/agents-api/admin-api.md:54]().
- Each record contains `request_id`, `trace_id`, `started_at`, `method`, `route`, `state`, `status`, `duration_ms`, `response_bytes`, and `error_code` [contracts/agents-api/admin-api.md:54]().
- Sensitive information like request bodies, headers, credentials, prompts, and file contents are not logged [contracts/agents-api/admin-api.md:56]().

Sources:
- `contracts/agents-api/admin-api.md` []()
- `contracts/agents-api/core.openapi.yaml` []()

---

# Page: Session Configuration and Execution Settings

# Session Configuration and Execution Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/go-bindings.json](contracts/agents-api/go-bindings.json)
- [contracts/agents-api/v1/official.gen.go](contracts/agents-api/v1/official.gen.go)
- [services/core/internal/api/handler_test.go](services/core/internal/api/handler_test.go)
- [services/core/internal/api/saved_configuration.go](services/core/internal/api/saved_configuration.go)
- [services/core/internal/api/session_agent.go](services/core/internal/api/session_agent.go)
- [services/core/internal/api/session_execution_configuration.go](services/core/internal/api/session_execution_configuration.go)
- [services/core/internal/api/session_execution_configuration_test.go](services/core/internal/api/session_execution_configuration_test.go)
- [services/core/internal/api/session_model_defaults.go](services/core/internal/api/session_model_defaults.go)
- [services/core/internal/environmenttemplates/errors.go](services/core/internal/environmenttemplates/errors.go)
- [services/core/internal/persistence/postgres/sessionpg/devices.go](services/core/internal/persistence/postgres/sessionpg/devices.go)
- [services/core/internal/persistence/postgres/sessionpg/execution_environment.go](services/core/internal/persistence/postgres/sessionpg/execution_environment.go)
- [services/core/internal/persistence/postgres/sessionpg/frozen.go](services/core/internal/persistence/postgres/sessionpg/frozen.go)
- [services/core/internal/persistence/postgres/sessionpg/rows.go](services/core/internal/persistence/postgres/sessionpg/rows.go)
- [services/core/internal/persistence/postgres/templatepg/seal.go](services/core/internal/persistence/postgres/templatepg/seal.go)
- [services/core/internal/persistence/postgres/templatepg/store.go](services/core/internal/persistence/postgres/templatepg/store.go)
- [services/core/internal/persistence/postgres/templatepg/store_test.go](services/core/internal/persistence/postgres/templatepg/store_test.go)
- [services/core/tests/integration/session_reads_fixture_test.go](services/core/tests/integration/session_reads_fixture_test.go)

</details>



This page details how session execution configurations are managed within OpenAgentCore, including the resolution of agent defaults, model defaults, and the sealing of environment templates. It covers the API endpoints, the underlying logic for determining the effective configuration, and how sensitive data is handled.

## Session Execution Configuration Overview

When a new session is created, its execution configuration is determined by a hierarchy of defaults and overrides. This process involves combining settings from the session request itself, any associated saved agent, and deployment-wide defaults. The goal is to provide a flexible yet secure mechanism for defining how an agent operates within a session.

The primary entry point for retrieving a session's execution configuration is the `getSessionExecutionConfiguration` handler [services/core/internal/api/session_execution_configuration.go:55-63](). This handler serves an administrator-level read of the resolved configuration for a specific session.

### Configuration Resolution Hierarchy

The effective session execution configuration is a composite of several sources, prioritized as follows:

1.  **Session Request Overrides**: Explicit settings provided in the `CreateSessionRequest` [contracts/agents-api/v1/official.gen.go:70-79]() (specifically within `XAgentsCore` and `Agent` fields) take precedence.
2.  **Saved Agent Defaults**: If an `agent_id` is provided in the session request, the configuration of the corresponding `SavedAgent` [contracts/agents-api/v1/official.gen.go:19-29]() is used.
3.  **Deployment Defaults**: System-wide default model providers and harness configurations, if available, are applied when no other source specifies these settings.

This hierarchy is managed by the `sessionExecutionProjection` function [services/core/internal/api/session_execution_configuration.go:13-52](), which determines the `Source` of each configuration element (e.g., `ExecutionSourceSession`, `ExecutionSourceAgent`, `ExecutionSourceDeployment`, `ExecutionSourceUnknown`).

### Key Configuration Elements

The `v1.SessionExecutionConfiguration` [services/core/internal/api/session_execution_configuration.go:46-51]() structure encapsulates the resolved settings:

*   `HarnessConfig`: The configuration specific to the execution harness.
*   `Model`: The model to be used by the agent.
*   `Harness`: The identifier of the execution harness (e.g., "codex").
*   `ModelProvider`: Details about the model provider, including its protocol, base URL, and status.

### Model Provider Resolution

The `resolveSessionExecution` function [services/core/internal/api/session_model_defaults.go:54-93]() is responsible for determining the model provider for a session. It follows a specific precedence:

1.  **Session-level `model_provider`**: If `x_agents_core.model_provider` is explicitly set in the `CreateSessionRequest`, it is used.
2.  **Saved Agent `model_provider`**: If the session inherits from a `SavedAgent` and that agent has a `model_provider` configured, it is used.
3.  **Deployment Default `model_provider`**: If no session or agent-level model provider is specified, and the environment type allows it (e.g., `openai_hosted` or `none`), a deployment-wide default model provider is used.

If no model provider can be resolved and one is required for the given environment and harness, a `modelProviderRequiredError` [services/core/internal/api/session_model_defaults.go:41-52]() is returned.

```mermaid
graph TD
    A[CreateSessionRequest] --> B{Has x_agents_core.model_provider?};
    B -- Yes --> C[Use Session Model Provider];
    B -- No --> D{Has agent_id and SavedAgent has model_provider?};
    D -- Yes --> E[Use Saved Agent Model Provider];
    D -- No --> F{Environment allows Deployment Defaults?};
    F -- Yes --> G[Use Deployment Default Model Provider];
    F -- No --> H{Model Provider Required?};
    H -- Yes --> I[Error: Model Provider Required];
    H -- No --> J[No Model Provider];
    C --> K[Resolved Model Provider];
    E --> K;
    G --> K;
    K --> L[SessionExecutionConfiguration];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#bbf,stroke:#333,stroke-width:2px;
    style E fill:#bbf,stroke:#333,stroke-width:2px;
    style G fill:#bbf,stroke:#333,stroke-width:2px;
    style I fill:#f99,stroke:#333,stroke-width:2px;
    style K fill:#afa,stroke:#333,stroke-width:2px;
    style L fill:#afa,stroke:#333,stroke-width:2px;
```
**Diagram: Model Provider Resolution Flow**
Sources: [services/core/internal/api/session_model_defaults.go:54-93]()

### Saved Agent Configuration

The `resolveSavedAgent` [services/core/internal/api/saved_configuration.go:15-20]() and `resolveSavedFields` [services/core/internal/api/saved_configuration.go:23-70]() functions handle the creation and update of `SavedAgent` configurations. These functions validate input fields like `name`, `metadata`, and `XAgentsCore` extensions. The `SavedAgentConfiguration` [services/core/internal/api/saved_configuration.go:40-40]() includes fields such as `Model`, `Name`, `Instructions`, `MultiAgent`, `Reasoning`, `ServiceTier`, `Text`, and `Tools`.

When a session uses a `SavedAgent`, the `resolveSessionAgent` function [services/core/internal/api/session_agent.go:14-71]() merges the saved agent's configuration with any inline overrides provided in the session creation request. This ensures that session-specific adjustments can be made without altering the underlying saved agent.

```mermaid
graph TD
    A[CreateAgentRequest] --> B{resolveSavedAgent};
    B --> C{resolveSavedFields};
    C --> D{Validate input fields};
    D -- Valid --> E[Construct SavedAgentConfiguration];
    E --> F[Marshal to JSON];
    F --> G[agents.CreateCommand];

    H[CreateSessionRequest] --> I{resolveSessionAgent};
    I --> J{Load SavedAgent (if agent_id present)};
    J --> K{Merge SavedAgent config with inline overrides};
    K --> L{admitSessionAgent};
    L --> M[v1.Agent for Session];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#afa,stroke:#333,stroke-width:2px;
    style M fill:#afa,stroke:#333,stroke-width:2px;
```
**Diagram: Saved Agent and Session Agent Configuration Flow**
Sources: [services/core/internal/api/saved_configuration.go:15-70](), [services/core/internal/api/session_agent.go:14-71]()

### Environment Templates Sealing

Environment templates allow users to define reusable environment configurations, including files, packages, and environment variables. Sensitive information within these templates, such as environment variables or file contents, is sealed (encrypted) before being stored in the database.

The `templatepg.Store` [services/core/internal/persistence/postgres/templatepg/store.go]() is responsible for persisting and retrieving environment templates. The `seal` method [services/core/internal/persistence/postgres/templatepg/seal.go:23-70]() encrypts sensitive fields using a `credentialcrypto.Cipher` [services/core/internal/persistence/postgres/templatepg/store.go:30-30](). This ensures that data like `env`, `setup_commands`, `skills`, `plugins`, and `fileContents` are stored securely.

The `openSetup` method [services/core/internal/persistence/postgres/templatepg/seal.go:72-84]() decrypts these fields when an environment template is retrieved. The encryption uses specific bindings (`setupBinding` [services/core/internal/persistence/postgres/templatepg/seal.go:86-88]() and `fileBinding` [services/core/internal/persistence/postgres/templatepg/seal.go:90-92]()) that include the tenant ID, resource type, owner ID, and field name, providing context for the encryption key derivation.

The `requireSealed` test helper [services/core/internal/persistence/postgres/templatepg/store_test.go:75-83]() verifies that confidential columns are indeed sealed and not stored in plaintext.

```mermaid
graph TD
    A[environmenttemplates.Input] --> B{templatepg.Store.seal};
    B --> C{json.Marshal sensitive fields};
    C --> D{credentialcrypto.Cipher.SealEnvironmentFile};
    C --> E{credentialcrypto.Cipher.SealEnvironmentSetup};
    D --> F[Sealed fileContents];
    E --> G[Sealed env, commands, skills, plugins];
    F & G --> H[Store in PostgreSQL (environment_templates table)];

    I[Retrieve from PostgreSQL] --> J{templatepg.Store.openSetup};
    J --> K{credentialcrypto.Cipher.OpenEnvironmentSetup};
    K --> L[Decrypted environmenttemplates.Input];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#afa,stroke:#333,stroke-width:2px;
    style H fill:#bbf,stroke:#333,stroke-width:2px;
```
**Diagram: Environment Template Sealing Process**
Sources: [services/core/internal/persistence/postgres/templatepg/seal.go:23-70](), [services/core/internal/persistence/postgres/templatepg/seal.go:72-84]()

## Persistence and Retrieval

Session and environment configurations are persisted in a PostgreSQL database. The `sessionpg.Store` [services/core/internal/persistence/postgres/sessionpg/devices.go:19-20]() handles database interactions for sessions, turns, and execution devices.

*   `sessionFromRow` [services/core/internal/persistence/postgres/sessionpg/rows.go:68-86]() maps a database row to a `sessions.Session` struct, including deserializing its `Configuration` and `Metadata`.
*   `environmentFromRow` [services/core/internal/persistence/postgres/sessionpg/rows.go:104-120]() maps a database row to a `sessions.Environment` struct, also handling configuration deserialization.

The `ResourceLookup` [services/core/internal/persistence/postgres/sessionpg/rows.go:48-56]() and `TurnLookup` [services/core/internal/persistence/postgres/sessionpg/rows.go:32-43]() functions are used to parse and validate resource IDs for database queries.

Sources:
* [contracts/agents-api/v1/go-bindings.json]()
* [contracts/agents-api/v1/official.gen.go]()
* [services/core/internal/api/handler_test.go]()
* [services/core/internal/api/saved_configuration.go]()
* [services/core/internal/api/session_agent.go]()
* [services/core/internal/api/session_execution_configuration.go]()
* [services/core/internal/api/session_execution_configuration_test.go]()
* [services/core/internal/api/session_model_defaults.go]()
* [services/core/internal/environmenttemplates/errors.go]()
* [services/core/internal/persistence/postgres/sessionpg/devices.go]()
* [services/core/internal/persistence/postgres/sessionpg/execution_environment.go]()
* [services/core/internal/persistence/postgres/sessionpg/frozen.go]()
* [services/core/internal/persistence/postgres/sessionpg/rows.go]()
* [services/core/internal/persistence/postgres/templatepg/seal.go]()
* [services/core/internal/persistence/postgres/templatepg/store.go]()
* [services/core/internal/persistence/postgres/templatepg/store_test.go]()
* [services/core/tests/integration/session_reads_fixture_test.go]()

---

# Page: Execution Engine and Runtime Lifecycle

# Execution Engine and Runtime Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/core/cmd/server/managed_setup.go](services/core/cmd/server/managed_setup.go)
- [services/core/internal/api/sandbox_deployment_setup.go](services/core/internal/api/sandbox_deployment_setup.go)
- [services/core/internal/execution/archive_cancellation_cleanup_test.go](services/core/internal/execution/archive_cancellation_cleanup_test.go)
- [services/core/internal/execution/deployment_provider_observations_test.go](services/core/internal/execution/deployment_provider_observations_test.go)
- [services/core/internal/execution/dispatcher.go](services/core/internal/execution/dispatcher.go)
- [services/core/internal/execution/owner_test.go](services/core/internal/execution/owner_test.go)
- [services/core/internal/execution/runtime_compute_wake.go](services/core/internal/execution/runtime_compute_wake.go)
- [services/core/internal/execution/runtime_lifecycle.go](services/core/internal/execution/runtime_lifecycle.go)
- [services/core/internal/execution/runtime_manager.go](services/core/internal/execution/runtime_manager.go)
- [services/core/internal/execution/runtime_observation.go](services/core/internal/execution/runtime_observation.go)
- [services/core/internal/execution/runtime_observation_test.go](services/core/internal/execution/runtime_observation_test.go)
- [services/core/internal/execution/runtime_wake_hint_test.go](services/core/internal/execution/runtime_wake_hint_test.go)
- [services/core/internal/execution/worker.go](services/core/internal/execution/worker.go)
- [services/core/internal/persistence/postgres/sessionpg/execution_inputs_test.go](services/core/internal/persistence/postgres/sessionpg/execution_inputs_test.go)
- [services/core/internal/sandbox/node/agent.go](services/core/internal/sandbox/node/agent.go)
- [services/core/internal/sessions/creation_test.go](services/core/internal/sessions/creation_test.go)
- [services/core/tests/integration/admin_session_archive_test.go](services/core/tests/integration/admin_session_archive_test.go)
- [services/core/tests/integration/execution_test.go](services/core/tests/integration/execution_test.go)
- [services/core/tests/integration/session_deletion_test.go](services/core/tests/integration/session_deletion_test.go)
- [services/core/tools/microsandbox-provider/README.md](services/core/tools/microsandbox-provider/README.md)
- [services/core/tools/microsandbox-provider/archive.go](services/core/tools/microsandbox-provider/archive.go)
- [services/core/tools/microsandbox-provider/bootstrap.go](services/core/tools/microsandbox-provider/bootstrap.go)
- [services/core/tools/microsandbox-provider/deployment.go](services/core/tools/microsandbox-provider/deployment.go)
- [services/core/tools/microsandbox-provider/deployment_test.go](services/core/tools/microsandbox-provider/deployment_test.go)
- [services/core/tools/microsandbox-provider/snapshot.go](services/core/tools/microsandbox-provider/snapshot.go)

</details>



The Execution Engine within OpenAgentCore's `services/core` is responsible for orchestrating the lifecycle of agent environments, from their initial provisioning to their eventual suspension or termination. This involves complex state management, resource allocation, and interaction with sandbox providers. This page provides a high-level overview of the core components and processes involved in managing the runtime lifecycle.

## Turn Scheduling and Worker/Dispatcher

The execution engine manages the scheduling of "turns" for agents. A "turn" represents a discrete unit of work performed by an agent within its environment. The `Worker` and `Dispatcher` components are central to this process. The `Worker` is responsible for processing execution requests, ensuring that the runtime environment is awake and ready before any operations are performed. The `Dispatcher` acts as an intermediary, providing access to various services like deployment and session management.

The `Worker` includes logic to wait for a runtime to become "awake" before proceeding with operations, handling cases where an environment might be initializing or temporarily unavailable [services/core/internal/execution/runtime_compute_wake.go:138-178](). This ensures that operations are only attempted on a responsive and properly configured runtime.

Sources:
- [services/core/internal/execution/runtime_compute_wake.go:138-178]()
- [services/core/internal/execution/worker.go]()
- [services/core/internal/execution/dispatcher.go]()

## Runtime Lifecycle State Machine

The runtime lifecycle is governed by a sophisticated state machine that tracks the status of compute allocations. This state machine handles transitions between various phases such as `provisioning`, `running`, `suspending`, `suspended`, `restoring`, and `cleanup_pending`. The `runtimeLifecycle` struct [services/core/internal/execution/runtime_lifecycle.go:45-71]() encapsulates the state and operations for a single runtime instance.

Key operations within this lifecycle include:
- **Provisioning**: Initial setup of a new environment.
- **Waking Compute**: Bringing a suspended compute instance back to an active state [services/core/internal/execution/runtime_compute_wake.go:16-87](). This can involve resuming a previously suspended instance or running a command to re-activate it if a direct peer connection is not immediately available.
- **Suspending Compute**: Pausing an active compute instance, potentially creating a snapshot for later resumption.
- **Cleaning Up Compute**: Releasing resources associated with a compute instance, including killing processes and deleting snapshots [services/core/internal/execution/runtime_compute_wake.go:89-134]().

The `runtimeManager` [services/core/internal/execution/runtime_manager.go:21-53]() oversees multiple `runtimeLifecycle` instances, managing node membership and ensuring proper transitions across the fleet of sandbox nodes.

Sources:
- [services/core/internal/execution/runtime_lifecycle.go:45-71]()
- [services/core/internal/execution/runtime_compute_wake.go:16-87]()
- [services/core/internal/execution/runtime_compute_wake.go:89-134]()
- [services/core/internal/execution/runtime_manager.go:21-53]()

### Runtime Lifecycle State Transitions

The following diagram illustrates the high-level state transitions for a compute instance within the execution engine.

```mermaid
graph TD
    subgraph "Core Service (services/core)"
        Provisioning["ProvisionEnvironment()"] --> Running["Running (Active)"]
        Running --> Suspending["Suspending"]
        Suspending --> Suspended["Suspended (Snapshot)"]
        Suspended --> Restoring["Restoring"]
        Restoring --> Running
        Running --> CleanupPending["Cleanup Pending"]
        Suspending --> CleanupPending
        CleanupPending --> Released["Released (Terminated)"]
    end

    style Provisioning fill:#fff,stroke:#333,stroke-width:2px
    style Running fill:#fff,stroke:#333,stroke-width:2px
    style Suspending fill:#fff,stroke:#333,stroke-width:2px
    style Suspended fill:#fff,stroke:#333,stroke-width:2px
    style Restoring fill:#fff,stroke:#333,stroke-width:2px
    style CleanupPending fill:#fff,stroke:#333,stroke-width:2px
    style Released fill:#fff,stroke:#333,stroke-width:2px

    click Provisioning "services/core/internal/execution/runtime_lifecycle.go"
    click Running "services/core/internal/execution/runtime_compute_wake.go"
    click Suspending "services/core/internal/execution/runtime_compute_wake.go"
    click Suspended "services/core/internal/execution/runtime_compute_wake.go"
    click Restoring "services/core/internal/execution/runtime_compute_wake.go"
    click CleanupPending "services/core/internal/execution/runtime_compute_wake.go"
    click Released "services/core/internal/execution/runtime_compute_wake.go"
```
Title: "High-Level Runtime Compute Lifecycle"
Sources:
- [services/core/internal/execution/runtime_lifecycle.go]()
- [services/core/internal/execution/runtime_compute_wake.go]()

## Compute Wake/Suspend

The ability to wake and suspend compute instances is a critical feature for resource efficiency. When a compute instance is suspended, its state can be captured as a snapshot. This snapshot can then be used to restore the environment to its previous state when it needs to be "woken up" again.

The `wakeCompute` function [services/core/internal/execution/runtime_compute_wake.go:16-87]() handles the process of reactivating a compute instance. This involves either resuming a snapshot or executing a command within the sandbox to bring the `oac-daemon` back online. Conversely, `cleanupCompute` [services/core/internal/execution/runtime_compute_wake.go:89-134]() manages the termination and resource release, including the deletion of snapshots.

The `microsandbox` provider, for example, supports full snapshots for idle suspension [services/core/tools/microsandbox-provider/README.md:3](). It manages the creation, inspection, and deletion of these snapshots, ensuring data integrity and compatibility across different compute generations [services/core/tools/microsandbox-provider/snapshot.go:19-54]().

Sources:
- [services/core/internal/execution/runtime_compute_wake.go:16-87]()
- [services/core/internal/execution/runtime_compute_wake.go:89-134]()
- [services/core/tools/microsandbox-provider/README.md:3]()
- [services/core/tools/microsandbox-provider/snapshot.go:19-54]()

## Observation

The execution engine incorporates robust observation mechanisms to track the health and status of runtime environments and their underlying compute instances. This includes recording errors and diagnostics related to compute operations. The `recordObservation` function [services/core/internal/execution/runtime_observation.go:61]() is used to persist observation data, which can then be queried to understand the state and history of an allocation.

Observations are crucial for debugging and for the system to react to failures, such as `sandbox.ErrComputeUnconfirmed` [services/core/internal/execution/runtime_observation_test.go:28-30](), which indicates that a compute operation did not confirm its expected outcome.

Sources:
- [services/core/internal/execution/runtime_observation.go:61]()
- [services/core/internal/execution/runtime_observation_test.go:28-30]()

## Cancellation and Cleanup

Cancellation and cleanup are integral to maintaining system stability and resource hygiene. The `runtimeLifecycle` and `runtimeManager` components are designed to handle graceful shutdowns and resource reclamation. When a runtime is no longer needed or an operation is cancelled, the system initiates a cleanup process.

This process involves:
- Killing compute instances [services/core/internal/execution/runtime_compute_wake.go:117-120]().
- Deleting associated snapshots [services/core/internal/execution/runtime_compute_wake.go:127-130]().
- Releasing the allocation in the deployment store [services/core/internal/execution/runtime_compute_wake.go:132-133]().

The `runtimeManager` also includes logic to retire nodes that are no longer part of the active inventory, ensuring their associated lifecycles are properly cancelled [services/core/internal/execution/runtime_manager.go:203-208]().

Sources:
- [services/core/internal/execution/runtime_compute_wake.go:117-120]()
- [services/core/internal/execution/runtime_compute_wake.go:127-130]()
- [services/core/internal/execution/runtime_compute_wake.go:132-133]()
- [services/core/internal/execution/runtime_manager.go:203-208]()

## Child Pages

For a deeper dive into specific aspects of the execution engine and runtime lifecycle, please refer to the following child pages:

- [Runtime Preparation and Environment Files](#2.2.1)
- [Runtime Gateway and Ownership Fencing](#2.2.2)

---

# Page: Runtime Preparation and Environment Files

# Runtime Preparation and Environment Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/dispatch/runtime_preparation.go](apps/daemon/internal/dispatch/runtime_preparation.go)
- [apps/daemon/internal/dispatch/runtime_preparation_test.go](apps/daemon/internal/dispatch/runtime_preparation_test.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_process.go](apps/daemon/internal/localworkspace/runtime_initialization_process.go)
- [apps/daemon/internal/localworkspace/runtime_initialization_test.go](apps/daemon/internal/localworkspace/runtime_initialization_test.go)
- [apps/daemon/internal/localworkspace/snapshot_marker_test.go](apps/daemon/internal/localworkspace/snapshot_marker_test.go)
- [contracts/agents-api/environment-files.md](contracts/agents-api/environment-files.md)
- [contracts/agents-api/environments.md](contracts/agents-api/environments.md)
- [contracts/agents-api/zh/environment-files.md](contracts/agents-api/zh/environment-files.md)
- [contracts/agents-api/zh/environments.md](contracts/agents-api/zh/environments.md)
- [internal/agentdaemon/proto/runtime_prepare.go](internal/agentdaemon/proto/runtime_prepare.go)
- [internal/agentdaemon/proto/runtime_prepare_test.go](internal/agentdaemon/proto/runtime_prepare_test.go)
- [services/core/internal/execution/environment_file_write.go](services/core/internal/execution/environment_file_write.go)
- [services/core/internal/execution/environment_file_write_test.go](services/core/internal/execution/environment_file_write_test.go)
- [services/core/internal/execution/runtime_capabilities_test.go](services/core/internal/execution/runtime_capabilities_test.go)
- [services/core/internal/execution/runtime_compute_wake_test.go](services/core/internal/execution/runtime_compute_wake_test.go)
- [services/core/internal/execution/runtime_connections.go](services/core/internal/execution/runtime_connections.go)
- [services/core/internal/execution/runtime_initialization.go](services/core/internal/execution/runtime_initialization.go)
- [services/core/internal/execution/runtime_pending.go](services/core/internal/execution/runtime_pending.go)
- [services/core/internal/execution/runtime_pending_test.go](services/core/internal/execution/runtime_pending_test.go)
- [services/core/internal/execution/runtime_setup.go](services/core/internal/execution/runtime_setup.go)
- [services/core/internal/execution/runtime_setup_test.go](services/core/internal/execution/runtime_setup_test.go)
- [services/core/internal/runtimegateway/runtime_prepare_test.go](services/core/internal/runtimegateway/runtime_prepare_test.go)
- [services/core/tests/integration/runtime_initialization_test.go](services/core/tests/integration/runtime_initialization_test.go)

</details>



This page details the mechanisms for preparing and managing runtime environments within OpenAgentCore, focusing on the initialization process, capability negotiation, handling of pending connections, and the semantics of environment file operations. It covers how the Core service orchestrates the setup of execution resources for Sessions, whether hosted by OpenAgentCore or self-hosted by the user.

## Environment Lifecycle and Configuration

An `Environment` represents the execution resource for a `Session`, encompassing the machine, workspace, and prepared capabilities required by a `Harness`. Environments are not created independently but are configured as part of a `Session`'s `environment` configuration [contracts/agents-api/environments.md:5-6](). `Environment Templates` provide reusable preparation configurations that are resolved during `Session` creation [contracts/agents-api/environments.md:6-7]().

The lifecycle of an `Environment` involves several states: `pending`, `connected`, `disconnected`, `expired`, and `failed` [contracts/agents-api/environments.md:35-35](). The Core service creates an `Environment` record within the `Session` creation transaction, with its initial state being `pending` [contracts/agents-api/environments.md:41-41]().

Environments can be either `openai_hosted` or `self_hosted` [contracts/agents-api/environments.md:46-46]().
*   **`openai_hosted`**: The `Environment` is hosted by a configured Sandbox Provider (E2B, Docker, or microsandbox) [contracts/agents-api/environments.md:58-58](). Core manages the compute and filesystem lifetime [contracts/agents-api/environments.md:51-51](). Session creation commits the Session and Environment before the Worker provisions compute [contracts/agents-api/environments.md:60-61]().
*   **`self_hosted`**: The application owns the machine and provides a `workspace_directory` and optional `capability_directories` [contracts/agents-api/environments.md:70-71](). Core returns an `Environment ID`, `remote_url`, and an installation command for the daemon [contracts/agents-api/environments.md:71-72](). The application is responsible for the compute, workspace, and file lifetime [contracts/agents-api/environments.md:78-78]().

### Environment Setup Operations

The setup of an environment involves a series of operations defined by `environmentconfig.Setup` [services/core/internal/execution/runtime_setup.go:39-39](). These operations are translated into `runtimeSetupOperation` structs, each containing a `proto.RuntimePreparePayload` and associated data [services/core/internal/execution/runtime_setup.go:17-21]().

The `setupOperations` function [services/core/internal/execution/runtime_setup.go:39-79]() constructs a list of these operations, which can include:
*   **Configuration**: Setting environment variables (`env`) [services/core/internal/execution/runtime_setup.go:50-50]().
*   **Skill Installation**: Installing agent skills (`skill`) [services/core/internal/execution/runtime_setup.go:51-54]().
*   **Plugin Installation**: Installing agent plugins (`plugin`) [services/core/internal/execution/runtime_setup.go:55-57]().
*   **Package Installation**: Installing NPM or Python packages (`npm`, `python`) [services/core/internal/execution/runtime_setup.go:58-64]().
*   **Custom Commands**: Executing arbitrary setup commands (`setup`) [services/core/internal/execution/runtime_setup.go:65-69]().
*   **Finalization**: Specifying capability directories and installed plugins/skills (`finalize`) [services/core/internal/execution/runtime_setup.go:71-77]().

Each `runtimeSetupOperation` is executed by the `runRuntimeSetup` function [services/core/internal/execution/runtime_setup.go:85-105](), which sends a `proto.RuntimePreparePayload` to the runtime peer. The `BudgetMS` field in the payload specifies the allowed execution time for the operation [services/core/internal/execution/runtime_setup.go:95-96]().

#### Diagram: Environment Setup Data Flow

```mermaid
graph TD
    A[Session Configuration] --> B{environmentconfig.Setup};
    B --> C[setupOperations()];
    C --> D{List of runtimeSetupOperation};
    D -- For each operation --> E[runRuntimeSetup(ctx, peer, identity, operation)];
    E --> F[peer.PrepareRuntime(ctx, ..., payload, data)];
    F --> G{RuntimePrepareResultPayload};
    G -- Outcome: "completed" --> H[Success];
    G -- Outcome: "rejected" or "failed" --> I[runtimeStepFailure];
    G -- Other outcomes --> J[Error: "environment initialization operation unconfirmed"];

    subgraph Core Service
        B
        C
        D
        E
    end

    subgraph Runtime Daemon
        F
        G
    end
```
Sources:
- [services/core/internal/execution/runtime_setup.go:17-21]()
- [services/core/internal/execution/runtime_setup.go:39-39]()
- [services/core/internal/execution/runtime_setup.go:39-79]()
- [services/core/internal/execution/runtime_setup.go:85-105]()
- [services/core/internal/execution/runtime_setup.go:95-96]()

## Capability Negotiation

Capability negotiation is a critical part of runtime preparation, ensuring that the `Runtime` daemon has the necessary tools and configurations to execute `Turns`. The `proto.RuntimePreparePayload` [internal/agentdaemon/proto/runtime_prepare.go:40-58]() is the primary message used for this. It includes fields for `EnvironmentID`, `SessionID`, `Action` (e.g., "skill", "plugin", "file", "initialize", "finalize"), and metadata for the specific capability being prepared.

The `ValidRuntimePrepareRequest` function [internal/agentdaemon/proto/runtime_prepare.go:68-141]() validates these payloads, checking for:
*   **Budget**: `BudgetMS` must be within `RuntimePrepareMaxBudgetMS` [internal/agentdaemon/proto/runtime_prepare.go:70-71]().
*   **Identity**: Valid `EnvironmentID` and `SessionID` UUIDs [internal/agentdaemon/proto/runtime_prepare.go:72-77]().
*   **Metadata**: Exactly one metadata field (Skill, Plugin, Sources, File, Initialization) must be present for "begin" steps [internal/agentdaemon/proto/runtime_prepare.go:82-89]().
*   **Action-specific validation**: Checks specific to "skill", "plugin", "file", "initialize", and "finalize" actions [internal/agentdaemon/proto/runtime_prepare.go:91-117]().
*   **Digest and Size**: For actions other than "finalize" and "initialize", `SHA256` and `SizeBytes` are validated [internal/agentdaemon/proto/runtime_prepare.go:118-124]().
*   **Frame Size**: The marshaled payload must not exceed `RuntimePrepareMaxFrameBytes` [internal/agentdaemon/proto/runtime_prepare.go:125-126]().

For chunked transfers (e.g., for large files), `step` can be "chunk" or "commit" [internal/agentdaemon/proto/runtime_prepare.go:132-137](). The `ValidRuntimePrepareResult` function [internal/agentdaemon/proto/runtime_prepare.go:145-176]() validates the results returned by the runtime, ensuring that outcomes like "rejected", "failed", "unknown", "completed", "ready", and "received" are correctly reported with appropriate error codes and offsets.

#### Diagram: Runtime Preparation Message Flow

```mermaid
sequenceDiagram
    participant Core as "Core Service"
    participant Daemon as "Runtime Daemon"

    Core->>Daemon: proto.RuntimePreparePayload (Step: "begin", Action: "skill", Skill: {...}, SizeBytes: N, SHA256: "...")
    activate Daemon
    Daemon->>Daemon: Validate proto.RuntimePreparePayload
    alt Validation Success
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "ready")
        Core->>Daemon: proto.RuntimePreparePayload (Step: "chunk", Offset: 0, Data: [...])
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "received", Offset: M)
        Core->>Daemon: proto.RuntimePreparePayload (Step: "chunk", Offset: M, Data: [...])
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "received", Offset: N)
        Core->>Daemon: proto.RuntimePreparePayload (Step: "commit")
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "completed", SizeBytes: N)
    else Validation Failure or Error
        Daemon->>Core: proto.RuntimePrepareResultPayload (Outcome: "rejected" or "failed", ErrorCode: "...")
    end
    deactivate Daemon
```
Sources:
- [internal/agentdaemon/proto/runtime_prepare.go:40-58]()
- [internal/agentdaemon/proto/runtime_prepare.go:68-141]()
- [internal/agentdaemon/proto/runtime_prepare.go:70-71]()
- [internal/agentdaemon/proto/runtime_prepare.go:72-77]()
- [internal/agentdaemon/proto/runtime_prepare.go:82-89]()
- [internal/agentdaemon/proto/runtime_prepare.go:91-117]()
- [internal/agentdaemon/proto/runtime_prepare.go:118-124]()
- [internal/agentdaemon/proto/runtime_prepare.go:125-126]()
- [internal/agentdaemon/proto/runtime_prepare.go:132-137]()
- [internal/agentdaemon/proto/runtime_prepare.go:145-176]()

## Pending Connections and Provisioning

The Core service actively monitors and provisions pending `Environment` connections. The `runtimeLifecycle` component is responsible for this, particularly the `provisionPending` and `observeConnection` functions.

The `provisionPending` function [services/core/internal/execution/runtime_pending.go:15-40]() retrieves unallocated environments and attempts to provision them. This mechanism also recovers `Session` creations that were interrupted after their database commit [services/core/internal/execution/runtime_pending.go:12-14](). If an environment is successfully provisioned, its `pendingCursor` is updated [services/core/internal/execution/runtime_pending.go:28-28]().

The `observeConnection` function [services/core/internal/execution/runtime_connections.go:26-59]() checks the connection status of a runtime device. It retrieves the `SessionRuntimeDevice` and determines if a peer is connected. If a device is not registered, it is added to an `awaiting` map, and the `registry` is watched for its registration [services/core/internal/execution/runtime_connections.go:47-52](). Once a connection is established or its status changes, `observeRuntimeConnection` [services/core/internal/execution/runtime_connections.go:63-82]() updates the durable generation and revision of the environment's connection status in the database.

The `observeAwaitingConnections` function [services/core/internal/execution/runtime_connections.go:131-159]() periodically rechecks all outstanding devices in the `awaiting` map, attempting to observe their connections.

#### Diagram: Pending Connection Management

```mermaid
graph TD
    A[Core Service] --> B[runtimeLifecycle.provisionPending()];
    B --> C[reader.UnallocatedEnvironments()];
    C -- Environments --> D{Loop through Environments};
    D --> E[runtimeLifecycle.provision(ctx, tenantID, environmentID, provider)];
    E -- Success --> F[Update pendingCursor];
    E -- Failure --> G[Log Warning];

    A --> H[runtimeLifecycle.observeConnection(ctx, allocation)];
    H --> I[sessions.GetSessionRuntimeDevice()];
    I -- Not Found --> J[forgetAwaitingConnection()];
    I -- Found --> K[authorizedRuntimePeer()];
    K -- Connected --> L[observeRuntimeConnection(..., peer, true)];
    K -- Not Registered --> M[Add to awaiting map];
    M --> N[registry.WatchDevice()];
    K -- Other Error --> O[Log Error];

    A --> P[runtimeLifecycle.observeAwaitingConnections()];
    P --> Q{Loop through awaiting devices};
    Q --> R[reader.EnvironmentAllocation()];
    R -- Valid Allocation --> H;
    R -- Invalid/Not Found --> J;
```
Sources:
- [services/core/internal/execution/runtime_pending.go:12-14]()
- [services/core/internal/execution/runtime_pending.go:15-40]()
- [services/core/internal/execution/runtime_pending.go:28-28]()
- [services/core/internal/execution/runtime_connections.go:26-59]()
- [services/core/internal/execution/runtime_connections.go:47-52]()
- [services/core/internal/execution/runtime_connections.go:63-82]()
- [services/core/internal/execution/runtime_connections.go:131-159]()

## Environment File Write Semantics

The `Environment files` API allows listing and creating files within a `Session`'s workspace [contracts/agents-api/environment-files.md:5-5](). These operations are available for both `openai_hosted` and `self_hosted` environments [contracts/agents-api/environment-files.md:11-11]().

### Listing Files

`GET /agents/environments/{environment_id}/files` lists regular files directly within a specified directory, without recursion [contracts/agents-api/environment-files.md:20-20]().
*   Paths are absolute and start at `/workspace` [contracts/agents-api/environment-files.md:12-12]().
*   The API supports pagination with `limit`, `order`, and `page` parameters [contracts/agents-api/environment-files.md:24-27]().
*   Symbolic links are not followed [contracts/agents-api/environment-files.md:31-31]().
*   Errors include `invalid_request_error` for malformed paths or parameters [contracts/agents-api/environment-files.md:37-48]().

### Creating Files

`POST /agents/environments/{environment_id}/files` allows creating files either inline with Base64 encoded `data` or by referencing an existing `file_id` [contracts/agents-api/environment-files.md:50-57]().
*   The maximum size for inline `data` is 5 MiB, and for `file_id` content is 50 MiB [contracts/agents-api/environment-files.md:66-67]().
*   Missing parent directories are created with mode `0700`, and the file gets mode `0600` [contracts/agents-api/environment-files.md:61-61]().
*   Existing destinations are never overwritten; attempts to do so result in a `400` error [contracts/agents-api/environment-files.md:63-64]().
*   The `Worker.WriteEnvironmentFile` function [services/core/internal/execution/environment_file_write.go:39-65]() handles the core logic for writing files. It first waits for the runtime to be awake, then sends a `fileWriteRequest` to the worker's `fileWrites` channel.
*   The `runFileWrite` function [services/core/internal/execution/environment_file_write.go:67-148]() performs the actual write operation. It validates the request, checks ownership, retrieves environment and session details, and then calls `peer.WriteWorkspaceFile` to send the data to the runtime.
*   The write operation is recorded under a `Session` lock, and new writes are rejected if previous ones are unsettled [contracts/agents-api/environment-files.md:80-81]().
*   The runtime checks the complete body against a digest before mutation, preventing incomplete inputs from creating content [contracts/agents-api/environment-files.md:82-82]().
*   Only a confirmed receipt from the runtime settles the write as committed or rejected [contracts/agents-api/environment-files.md:83-83]().

#### Diagram: Environment File Write Process

```mermaid
graph TD
    A[Client] --> B[POST /agents/environments/{id}/files];
    B --> C[Core Service: Worker.WriteEnvironmentFile()];
    C --> D{Wait for Runtime Awake};
    D -- Runtime Awake --> E[Create fileWriteRequest];
    E --> F[Worker.fileWrites Channel];
    F --> G[Worker.runFileWrite(request)];
    G --> H{Validate Request & Ownership};
    H -- Valid --> I[peer.WriteWorkspaceFile(ctx, key.ID, payload, data)];
    I --> J{Runtime Daemon};
    J -- Outcome: "completed" --> K[SettleEnvironmentFileWrite(state: "committed")];
    J -- Outcome: "rejected" --> L[SettleEnvironmentFileWrite(state: "rejected")];
    J -- Other Outcome / Error --> M[Return ErrExecutionUnavailable];
    K --> N[Return Success (size)];
    L --> O[Return Specific Error (e.g., ErrEnvironmentFileDirectory)];
    H -- Invalid --> P[Return sessions.ErrInvalidInput];
```
Sources:
- [contracts/agents-api/environment-files.md:5-5]()
- [contracts/agents-api/environment-files.md:11-11]()
- [contracts/agents-api/environment-files.md:20-20]()
- [contracts/agents-api/environment-files.md:24-27]()
- [contracts/agents-api/environment-files.md:31-31]()
- [contracts/agents-api/environment-files.md:37-48]()
- [contracts/agents-api/environment-files.md:50-57]()
- [contracts/agents-api/environment-files.md:61-61]()
- [contracts/agents-api/environment-files.md:63-64]()
- [contracts/agents-api/environment-files.md:66-67]()
- [contracts/agents-api/environment-files.md:80-81]()
- [contracts/agents-api/environment-files.md:82-82]()
- [contracts/agents-api/environment-files.md:83-83]()
- [services/core/internal/execution/environment_file_write.go:39-65]()
- [services/core/internal/execution/environment_file_write.go:67-148]()

---

# Page: Runtime Gateway and Ownership Fencing

# Runtime Gateway and Ownership Fencing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/dispatch/router.go](apps/daemon/internal/dispatch/router.go)
- [contracts/agents-api/runtime-observability-api.md](contracts/agents-api/runtime-observability-api.md)
- [contracts/agents-api/zh/runtime-observability-api.md](contracts/agents-api/zh/runtime-observability-api.md)
- [contracts/agents-api/zh/runtime-observability.md](contracts/agents-api/zh/runtime-observability.md)
- [services/core/cmd/server/managed_nodes.go](services/core/cmd/server/managed_nodes.go)
- [services/core/cmd/server/managed_setup_test.go](services/core/cmd/server/managed_setup_test.go)
- [services/core/internal/runtimegateway/owner_test.go](services/core/internal/runtimegateway/owner_test.go)
- [services/core/internal/runtimegateway/session.go](services/core/internal/runtimegateway/session.go)
- [services/core/internal/runtimegateway/session_test.go](services/core/internal/runtimegateway/session_test.go)
- [services/core/internal/runtimeobs/sampler.go](services/core/internal/runtimeobs/sampler.go)
- [services/core/internal/runtimeobs/sampler_test.go](services/core/internal/runtimeobs/sampler_test.go)
- [services/web/config.go](services/web/config.go)
- [services/web/config_test.go](services/web/config_test.go)
- [services/web/main.go](services/web/main.go)

</details>



This page details the implementation of the WebSocket runtime gateway, focusing on how sessions are managed, how ownership fencing prevents stale connections, the use of device credentials for authentication, and the mechanisms for runtime observability sampling.

## WebSocket Runtime Gateway Sessions

The `runtimegateway` package in `services/core` is responsible for managing WebSocket connections from agent daemons. Each daemon establishes a WebSocket connection to the Core service, which is then encapsulated in a `Session` object. This `Session` handles the bidirectional communication, dispatching inbound messages to appropriate handlers and serializing outbound messages.

A `Session` [services/core/internal/runtimegateway/session.go:74-141]() manages its own read and write loops. The `readLoop` continuously reads messages from the WebSocket, while the `writeLoop` sends messages from a buffered channel (`sendCh` [services/core/internal/runtimegateway/session.go:130]()). This design ensures that concurrent `Send` operations do not violate the WebSocket protocol's single-writer requirement.

Key tunable parameters for a session include `DefaultHeartbeatInterval` [services/core/internal/runtimegateway/session.go:24-26](), `HeartbeatTimeout` [services/core/internal/runtimegateway/session.go:28-30](), and `WriteTimeout` [services/core/internal/runtimegateway/session.go:32-34](). These parameters control the liveness detection and message delivery reliability. For instance, if no inbound frame is received within `HeartbeatTimeout`, the session is declared unhealthy and closed.

The `Session` also maintains various maps for managing subscriptions to different types of events, such as `subs` for general run events, `preparations` for runtime preparation requests, and `ackWaiters` for interaction decision acknowledgments [services/core/internal/runtimegateway/session.go:109-126]().

```mermaid
graph TD
    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Core Service (runtimegateway)"
        WSConn[WebSocket Connection]
        Session[Session Object]
        ReadLoop[Read Loop Goroutine]
        WriteLoop[Write Loop Goroutine]
        SendCh[sendCh (Buffered Channel)]
        Registry[Registry]
    end

    AD -- "Establishes WS" --> WSConn
    WSConn -- "Encapsulated by" --> Session
    Session -- "Reads messages" --> ReadLoop
    Session -- "Writes messages" --> WriteLoop
    WriteLoop -- "Sends from" --> SendCh
    AD -- "Sends proto.Envelope" --> WSConn
    WSConn -- "Inbound Frames" --> ReadLoop
    ReadLoop -- "Dispatches to" --> Session
    Session -- "Queues for" --> SendCh
    SendCh -- "Outbound Frames" --> WriteLoop
    WriteLoop -- "Sends to" --> WSConn
    Session -- "Registers with" --> Registry
    Registry -- "Manages active sessions" --> Session

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style WSConn fill:#f9f,stroke:#333,stroke-width:2px
    style Session fill:#bbf,stroke:#333,stroke-width:2px
    style ReadLoop fill:#ccf,stroke:#333,stroke-width:2px
    style WriteLoop fill:#ccf,stroke:#333,stroke-width:2px
    style SendCh fill:#ffc,stroke:#333,stroke-width:2px
    style Registry fill:#cfc,stroke:#333,stroke-width:2px
```
Title: WebSocket Session Management
Sources:
- [services/core/internal/runtimegateway/session.go:74-141]()
- [services/core/internal/runtimegateway/session.go:24-34]()
- [services/core/internal/runtimegateway/session.go:109-126]()
- [services/core/internal/runtimegateway/session.go:130]()

## Ownership Fencing and Device Credentials

In multi-pod deployments, it's crucial to prevent stale WebSocket connections from an older Core pod from handling prompts after a newer pod has claimed ownership of a device. This is achieved through "ownership fencing" using an `ownerLease` [services/core/internal/runtimegateway/session.go:88-91]().

When a new `Session` is created, it can be initialized with an `ownerLease` via `NewSessionWithOwner` [services/core/internal/runtimegateway/session.go:148-165](). This lease is backed by a database, and heartbeats from the agent daemon trigger a renewal of this lease. If the lease renewal fails (e.g., another pod has claimed ownership), the `Session` is closed, preventing the stale connection from continuing to operate. This mechanism is tested in `TestSessionOwnerLeaseLostClosesStaleConnection` [services/core/internal/runtimegateway/owner_test.go:46-75]().

Device credentials are used to authenticate agent daemons connecting to the Core. The `Registry` [services/core/internal/runtimegateway/session.go:82]() manages these connections, ensuring that only authenticated devices can establish sessions. The `Authenticate` function within the `node.Hub` [services/core/cmd/server/managed_nodes.go:44-50]() is responsible for verifying the node's ID and credential against the deployment service.

```mermaid
graph TD
    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Core Service (Pod A)"
        SessionA[Session A]
        OwnerLeaseA[ownerLease A]
    end

    subgraph "Core Service (Pod B)"
        SessionB[Session B]
        OwnerLeaseB[ownerLease B]
    end

    subgraph "Persistence Layer"
        DB[Database (Owner Records)]
    end

    AD -- "Connects (Device ID, Credential)" --> SessionA
    SessionA -- "Claims Ownership" --> DB
    DB -- "Grants Lease (Generation X)" --> OwnerLeaseA
    OwnerLeaseA -- "Associated with" --> SessionA

    AD -- "Reconnects (e.g., Pod A restarts)" --> SessionB
    SessionB -- "Claims Ownership" --> DB
    DB -- "Grants Lease (Generation Y > X)" --> OwnerLeaseB
    OwnerLeaseB -- "Associated with" --> SessionB

    SessionA -- "Heartbeat (Generation X)" --> OwnerLeaseA
    OwnerLeaseA -- "Attempts Renew" --> DB
    DB -- "Denies Renewal (Stale Generation)" --> OwnerLeaseA
    OwnerLeaseA -- "Signals Loss" --> SessionA
    SessionA -- "Closes Connection" --> AD

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style SessionA fill:#bbf,stroke:#333,stroke-width:2px
    style OwnerLeaseA fill:#ffc,stroke:#333,stroke-width:2px
    style SessionB fill:#bbf,stroke:#333,stroke-width:2px
    style OwnerLeaseB fill:#ffc,stroke:#333,stroke-width:2px
    style DB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Ownership Fencing with Owner Epochs
Sources:
- [services/core/internal/runtimegateway/session.go:88-91]()
- [services/core/internal/runtimegateway/session.go:148-165]()
- [services/core/internal/runtimegateway/owner_test.go:46-75]()
- [services/core/cmd/server/managed_nodes.go:44-50]()

## Runtime Observability Sampling

Core collects and retains runtime observations for hosted Runtimes and sandbox nodes. This data is exposed through read-only administrator routes under `/core/v1`, as described in `contracts/agents-api/runtime-observability-api.md` [contracts/agents-api/runtime-observability-api.md:1-8](). These observations never create, wake, renew, or change compute resources.

The `RuntimeObservation` object [contracts/agents-api/runtime-observability-api.md:82-101]() provides details such as `session_id`, `environment_id`, `mode` (e.g., `none`, `self_hosted`, `openai_hosted`), `provider_type` (e.g., `docker`, `microsandbox`, `e2b`), `lifecycle_state`, and resource usage metrics like `cpu` and `memory`. Disk usage (`disk`) is also reported for some providers [contracts/agents-api/runtime-observability-api.md:136-140]().

The `services/core/internal/runtimeobs` package handles the parsing, sourcing, sampling, and exporting of these observations. The `Sampler` [services/core/internal/runtimeobs/sampler.go]() periodically sweeps through active sessions to collect observations. This process is protected by database leases to ensure only one worker performs sampling at a time [contracts/agents-api/zh/runtime-observability.md:87-91]().

Observations are categorized by their source: `on_read` for observations collected during API requests, and `periodic` for those collected by the sampler [contracts/agents-api/zh/runtime-observability.md:91-94](). These observations are then pushed to bounded queues for storage in PostgreSQL and optional export to OTLP/HTTP metrics endpoints [contracts/agents-api/zh/runtime-observability.md:94-97]().

```mermaid
graph TD
    subgraph "Core Service"
        RuntimeGateway[Runtime Gateway]
        RuntimeObsService[Runtime Observability Service]
        Sampler[Sampler]
        Resolver[Resolver]
        Source[Source (Provider Adapters)]
        HistoryStore[PostgreSQL History Store]
        OTLPExporter[OTLP Exporter]
    end

    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Admin API"
        AdminAPI[Admin API (/core/v1)]
    end

    AD -- "WebSocket Connection" --> RuntimeGateway
    RuntimeGateway -- "Heartbeats" --> RuntimeObsService

    AdminAPI -- "GET /runtime-observations" --> RuntimeObsService
    RuntimeObsService -- "Lists Sessions" --> Sampler
    Sampler -- "Resolves Session Targets" --> Resolver
    Resolver -- "Queries DB for Session/Allocation" --> DB[(Database)]
    Sampler -- "Observes Targets" --> Source
    Source -- "Collects Metrics (e.g., Docker, E2B)" --> RuntimeObsService
    RuntimeObsService -- "Stores Observations" --> HistoryStore
    RuntimeObsService -- "Exports Metrics" --> OTLPExporter

    Sampler -- "Periodic Sweep" --> RuntimeObsService

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style RuntimeGateway fill:#bbf,stroke:#333,stroke-width:2px
    style RuntimeObsService fill:#cfc,stroke:#333,stroke-width:2px
    style Sampler fill:#ccf,stroke:#333,stroke-width:2px
    style Resolver fill:#ffc,stroke:#333,stroke-width:2px
    style Source fill:#f9f,stroke:#333,stroke-width:2px
    style HistoryStore fill:#cfc,stroke:#333,stroke-width:2px
    style OTLPExporter fill:#cfc,stroke:#333,stroke-width:2px
    style AdminAPI fill:#ace,stroke:#333,stroke-width:2px
    style DB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Runtime Observability Data Flow
Sources:
- [contracts/agents-api/runtime-observability-api.md:1-8]()
- [contracts/agents-api/runtime-observability-api.md:82-101]()
- [contracts/agents-api/runtime-observability-api.md:136-140]()
- [contracts/agents-api/zh/runtime-observability.md:87-91]()
- [contracts/agents-api/zh/runtime-observability.md:91-94]()
- [contracts/agents-api/zh/runtime-observability.md:94-97]()
- [services/core/internal/runtimeobs/sampler.go]()

### RuntimeObservation Structure

The `RuntimeObservation` object provides a comprehensive view of a runtime's state and resource usage.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | The Session ID; stable identity. |
| `object` | string | `agent.runtime_observation`. |
| `session_id` | string | The Session. |
| `environment_id` | string or null | Null only for mode `none`. |
| `mode` | enum | `none`, `self_hosted` or `openai_hosted`. |
| `provider_type` | string or null | Source kind, such as `docker`, `microsandbox` or `e2b`. |
| `instance` | object | The current compute identity; see `RuntimeInstance`. |
| `lifecycle_state` | enum or null | Core's own lifecycle view of a managed allocation. |
| `status` | enum | `observed`, `unsupported` or `unavailable`. |
| `reason` | enum or null | Why the row has no sample. |
| `allocation_created_at` | integer or null | Unix seconds when the managed allocation was created. |
| `resolved_at` | integer | Unix seconds when Core resolved this row. |
| `observed_at` | integer or null | Unix seconds of the provider sample; null without a sample. |
| `started_at` | integer or null | Unix seconds when the current compute incarnation started. |
| `cpu` | object or null | Null when no CPU value was observed. |
| `memory` | object or null | Null when no memory value was observed. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:82-101]()

### `RuntimeInstance`

| Field | Meaning |
|---|---|
| `kind` | `managed_allocation`, `self_hosted_connection` or `none`. |
| `allocation_id` | The managed allocation, which identifies the compute of a managed Session; null otherwise. |
| `device_id` | The Runtime device bound to the managed allocation, when there is one; null otherwise. |
| `connection_generation` | Always null: Core does not observe self-hosted connections. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:113-120]()

### `cpu`

| Field | Meaning |
|---|---|
| `usage_seconds_total` | Cumulative CPU seconds of the current compute incarnation (Docker, microsandbox). |
| `capacity_cores` | Configured CPU capacity, greater than zero. |
| `usage_cores` | Always null. |
| `utilization_ratio` | Provider-reported share of `capacity_cores` (E2B), not clamped; null for providers that report cumulative CPU time. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:125-131]()

### `memory`

`usage_bytes` and `limit_bytes` are safe JSON integers or null. Zero usage is observed zero; `limit_bytes` is at least 1, and an unknown or unlimited limit is null.

Sources:
- [contracts/agents-api/runtime-observability-api.md:133-134]()

### `disk`

Only list rows carry `disk`: null, or `{usage_bytes, limit_bytes}` with the rules of `memory`. E2B fills it when the sandbox reports both its disk usage and a nonzero capacity. Docker and microsandbox return null. A non-null `disk` appears only on an `observed` row.

Sources:
- [contracts/agents-api/runtime-observability-api.md:136-140]()

### Status and Reason

| Status | Reason | When |
|---|---|---|
| `observed` | null | The provider returned a sample. |
| `unsupported` | `runtime_mode_not_observable` | `none` and `self_hosted` Session. |
| `unavailable` | `allocation_pending` | Managed allocation not yet created or being created. |
| `unavailable` | `runtime_not_running` | Allocation being cleaned up or released, or provider reports Runtime not existing, stopped, or suspended. |
| `unavailable` | `sample_timeout` | Provider read exceeded its deadline. |
| `unavailable` | `sample_unavailable` | Provider unable to produce a current sample. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:143-152]()

---

# Page: Persistence and Database

# Persistence and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [services/core/internal/api/admin_resources.go](services/core/internal/api/admin_resources.go)
- [services/core/internal/db/queries/sandbox_deployment_setup.sql](services/core/internal/db/queries/sandbox_deployment_setup.sql)
- [services/core/internal/db/queries/sandbox_reset.sql](services/core/internal/db/queries/sandbox_reset.sql)
- [services/core/internal/db/sqlc/models.go](services/core/internal/db/sqlc/models.go)
- [services/core/internal/db/sqlc/runtime_deployment.sql.go](services/core/internal/db/sqlc/runtime_deployment.sql.go)
- [services/core/internal/db/sqlc/runtime_nodes.sql.go](services/core/internal/db/sqlc/runtime_nodes.sql.go)
- [services/core/internal/db/sqlc/sandbox_deployment_setup.sql.go](services/core/internal/db/sqlc/sandbox_deployment_setup.sql.go)
- [services/core/internal/db/sqlc/sandbox_reset.sql.go](services/core/internal/db/sqlc/sandbox_reset.sql.go)
- [services/core/internal/deployment/service.go](services/core/internal/deployment/service.go)
- [services/core/internal/deployment/storage.go](services/core/internal/deployment/storage.go)
- [services/core/internal/persistence/postgres/deploymentpg/allocations.go](services/core/internal/persistence/postgres/deploymentpg/allocations.go)
- [services/core/internal/persistence/postgres/sessionpg/admin.go](services/core/internal/persistence/postgres/sessionpg/admin.go)
- [services/core/internal/persistence/postgres/sessionpg/admin_test.go](services/core/internal/persistence/postgres/sessionpg/admin_test.go)

</details>



This page details the persistence layer of the OpenAgentCore service, focusing on its PostgreSQL schema, database migrations, `sqlc`-generated query interfaces, and how deployment and session-related data are stored and managed.

## PostgreSQL Schema Overview

The OpenAgentCore service uses PostgreSQL as its primary data store. The database schema is designed to support the core functionalities of the system, including managing agents, sessions, environments, deployments, and runtime allocations. Key tables include:

*   `admin_audit_logs`: Records administrative actions for auditing purposes [services/core/internal/db/sqlc/models.go:11-23]().
*   `agents`: Stores agent definitions, including metadata and configuration [services/core/internal/db/sqlc/models.go:25-32]().
*   `environments`: Manages the state and configuration of execution environments for sessions [services/core/internal/db/sqlc/models.go:70-79]().
*   `runtime_deployment`: Contains the singleton record for the overall sandbox deployment configuration, including provider details, generation, and reset status [services/core/internal/db/sqlc/runtime_nodes.sql.go:121-123]().
*   `runtime_nodes`: Stores information about registered runtime nodes, their connection status, and capacity [services/core/internal/db/sqlc/runtime_nodes.sql.go:171-173]().
*   `runtime_allocations`: Tracks the assignment of environments to specific runtime nodes [services/core/internal/db/sqlc/sandbox_reset.sql.go:67-69]().
*   `sessions`: Holds the main session data, including configuration and lifecycle information [services/core/internal/db/sqlc/sandbox_reset.sql.go:68-69]().
*   `turns`: Records individual turns within a session, including their status [services/core/internal/db/sqlc/sandbox_reset.sql.go:76-77]().
*   `environment_file_writes`: Logs pending file write operations within an environment [services/core/internal/db/sqlc/models.go:99-108]().

### Database Schema Diagram

```mermaid
erDiagram
    "admin_audit_logs" {
        uuid id PK
        uuid tenant_id
        uuid project_id
        string admin_credential_id
        string actor_label
        string action
        string resource_type
        string resource_id
        string request_id
        string trace_id
        timestamp created_at
    }
    "agents" {
        uuid id PK
        uuid tenant_id
        bytea metadata
        bytea configuration
        timestamp created_at
        timestamp updated_at
    }
    "environments" {
        uuid id PK
        uuid session_id FK
        string status
        timestamp created_at
        text failure_reason
        timestamp failed_at
        bytea failure_detail
        string initialization
    }
    "runtime_deployment" {
        boolean singleton PK
        uuid installation_id
        string backend_fingerprint
        timestamp updated_at
        string provider_kind
        bigint owner_epoch
        bigint generation
        string mode
        bytea provider_credential
        bytea specification
        text reset_clear
        timestamp reset_requested_at
        timestamp reset_deadline_at
        timestamp reset_forced_at
        jsonb reset_audit
        jsonb provider_config
        jsonb provider_metadata
        bigint idle_seconds
    }
    "runtime_nodes" {
        uuid id PK
        uuid installation_id
        string name
        string backend_fingerprint
        string credential_sha256
        int max_active
        int max_retained
        uuid connection_id
        boolean provider_ready
        string health
        bigint connected_epoch
        timestamp last_seen_at
        timestamp created_at
        timestamp removed_at
        string specification_digest
        bigint deployment_generation
        string core_url
        uuid enrollment_id
        bigint ready_generation
        int protocol_version
    }
    "runtime_allocations" {
        uuid id PK
        uuid environment_id FK
        uuid session_id FK
        uuid tenant_id
        uuid device_id
        uuid provider_key
        string state
        boolean create_settled
        timestamp created_at
        bigint deployment_generation
        uuid node_id FK
        text observation_error
        string compute_phase
        string compute_revision
        string compute_state
        timestamp compute_activity_at
        boolean compute_wake_requested
        timestamp compute_retained_until
    }
    "sessions" {
        uuid id PK
        uuid tenant_id
        string engine
        string idempotency_key
        string request_hash
        timestamp created_at
        timestamp deleted_at
        jsonb configuration
        jsonb metadata
        jsonb last_turn
        jsonb last_error
        jsonb last_activity
        jsonb last_observation
        jsonb last_event
        jsonb last_file_write
        jsonb last_input_reservation
        jsonb last_artifact
        jsonb last_subagent_turn
    }
    "turns" {
        uuid id PK
        uuid session_id FK
        string status
        timestamp created_at
        jsonb request
        jsonb response
        jsonb metadata
        jsonb error
        jsonb observation
        jsonb event
        jsonb file_write
        jsonb input_reservation
        jsonb artifact
        jsonb subagent_turn
    }
    "environment_file_writes" {
        uuid id PK
        uuid environment_id FK
        uuid device_id
        string request_sha256
        string state
        timestamp created_at
        timestamp settled_at
        bytea audit_source
    }

    "environments" }|--|| "sessions" : "has"
    "runtime_allocations" }|--|| "environments" : "allocates"
    "runtime_allocations" }|--|| "sessions" : "belongs to"
    "runtime_allocations" }|--|| "runtime_nodes" : "on"
    "turns" }|--|| "sessions" : "part of"
    "environment_file_writes" }|--|| "environments" : "for"
```
Sources:
- [services/core/internal/db/sqlc/models.go:11-23]()
- [services/core/internal/db/sqlc/models.go:25-32]()
- [services/core/internal/db/sqlc/models.go:70-79]()
- [services/core/internal/db/sqlc/runtime_nodes.sql.go:121-123]()
- [services/core/internal/db/sqlc/runtime_nodes.sql.go:171-173]()
- [services/core/internal/db/sqlc/sandbox_reset.sql.go:67-69]()
- [services/core/internal/db/sqlc/sandbox_reset.sql.go:68-69]()
- [services/core/internal/db/sqlc/sandbox_reset.sql.go:76-77]()
- [services/core/internal/db/sqlc/models.go:99-108]()

## Database Migrations

Database schema changes are managed through migrations. While the specific migration files are not provided, the presence of `sqlc` generated code implies a structured approach to schema evolution. Typically, migration tools (like `goose` or `migrate`) are used to apply schema changes in a controlled and versioned manner.

## `sqlc` Generated Queries

The OpenAgentCore service leverages `sqlc` to generate Go code from SQL queries. This approach ensures type safety and reduces boilerplate code for database interactions. The generated code resides in the `services/core/internal/db/sqlc` package.

For example, the `sandbox_reset.sql` file [services/core/internal/db/queries/sandbox_reset.sql:1-122]() defines several SQL queries related to sandbox deployment resets. These queries are then used by `sqlc` to generate corresponding Go functions in `services/core/internal/db/sqlc/sandbox_reset.sql.go`.

### Example: Sandbox Reset Queries

The `sandbox_reset.sql` file defines operations such as:

*   `StartSandboxReset`: Initiates a sandbox reset, setting `reset_clear`, `reset_requested_at`, `reset_deadline_at`, `reset_forced_at`, and `reset_audit` fields in the `runtime_deployment` table [services/core/internal/db/queries/sandbox_reset.sql:1-9]().
*   `ForceSandboxReset`: Forces a sandbox reset by setting `reset_clear` to 'force' [services/core/internal/db/queries/sandbox_reset.sql:11-14]().
*   `CancelSandboxReset`: Clears all reset-related fields in `runtime_deployment` [services/core/internal/db/queries/sandbox_reset.sql:16-20]().
*   `CompleteSandboxReset`: Finalizes a sandbox reset, updating provider details, incrementing `generation` and `owner_epoch`, and clearing reset fields [services/core/internal/db/queries/sandbox_reset.sql:22-29]().
*   `GetSandboxDeploymentSnapshot`: Retrieves a comprehensive snapshot of the `runtime_deployment` and related resource states, including allocations, pending environments, and node rollout status [services/core/internal/db/queries/sandbox_reset.sql:59-110]().

These SQL queries are translated into Go methods on the `*sqlc.Queries` struct. For instance, `CancelSandboxReset` is exposed as `(*sqlc.Queries).CancelSandboxReset` [services/core/internal/db/sqlc/sandbox_reset.sql.go:14-24]().

```mermaid
graph TD
    subgraph "SQL Query Files"
        Q1["services/core/internal/db/queries/sandbox_reset.sql"]
        Q2["services/core/internal/db/queries/runtime_nodes.sql"]
        Q3["services/core/internal/db/queries/sandbox_deployment_setup.sql"]
    end

    subgraph "sqlc Generation"
        sqlc_tool[("sqlc tool")]
    end

    subgraph "Generated Go Code"
        G1["services/core/internal/db/sqlc/sandbox_reset.sql.go"]
        G2["services/core/internal/db/sqlc/runtime_nodes.sql.go"]
        G3["services/core/internal/db/sqlc/sandbox_deployment_setup.sql.go"]
        G4["services/core/internal/db/sqlc/models.go"]
    end

    Q1 --> sqlc_tool
    Q2 --> sqlc_tool
    Q3 --> sqlc_tool
    sqlc_tool --> G1
    sqlc_tool --> G2
    sqlc_tool --> G3
    sqlc_tool --> G4
```
Sources:
- [services/core/internal/db/queries/sandbox_reset.sql:1-122]()
- [services/core/internal/db/sqlc/sandbox_reset.sql.go:14-24]()

## Deployment and Session Stores

The persistence layer provides distinct interfaces for managing deployment-related data and session-specific data, reflecting different access patterns and transaction requirements.

### Deployment Storage

The `deployment.Storage` interface [services/core/internal/deployment/storage.go:17-38]() defines methods for managing nodes and activity. It's used for operations that don't require execution authority.

*   `WithNodes`: Executes a function within a transaction that locks the deployment, ensuring serialization of node and deployment changes [services/core/internal/deployment/storage.go:21-22]().
*   `ConnectNode`: Records a node connection, updating its status in `runtime_nodes` [services/core/internal/deployment/storage.go:25-27]().
*   `DisconnectNode`: Clears a node's connection status [services/core/internal/deployment/storage.go:29-31]().
*   `SampleHostHistory`: Records host heartbeat samples [services/core/internal/deployment/storage.go:33-35]().
*   `WithActivity`: Manages activity within a session's environment, pruning the session's journal [services/core/internal/deployment/storage.go:36-37]().

The `deployment.ExecutionStorage` interface [services/core/internal/deployment/storage.go:49-72]() is used by the execution owner and provides methods for managing deployment, reservations, and allocations within leased transactions.

*   `WithDeployment`: Executes a function within a leased transaction that locks the deployment [services/core/internal/deployment/storage.go:51-52]().
*   `WithReservation`: Manages session-locked allocation reservations [services/core/internal/deployment/storage.go:54-57]().
*   `WithAllocation`: Manages session-locked allocation changes [services/core/internal/deployment/storage.go:59-62]().
*   `WithAllocationCleanup`: Extends `WithAllocation` to include session cancellation and environment termination [services/core/internal/deployment/storage.go:76-79]().
*   `WithSessionArchive`: Manages session archiving [services/core/internal/deployment/storage.go:68-70]().
*   `ClearWake`: Clears an allocation's wake request [services/core/internal/deployment/storage.go:71-72]().

The `deploymentpg.Execution` struct [services/core/internal/persistence/postgres/deploymentpg/allocations.go:73]() implements the `deployment.ExecutionStorage` interface, providing PostgreSQL-specific implementations for these operations. For example, `WithReservation` [services/core/internal/persistence/postgres/deploymentpg/allocations.go:73-98]() uses `sqlc.GetEnvironment` and `sessionpg.LockSession` to manage transactions and session locking.

### Session Storage

Session-related data, including administrative views, are managed through the `sessions.Admin` interface [services/core/internal/api/admin_resources.go:16-19]().

*   `ReadAdminSummary`: Provides a summary of administrative assets, allowing filtering by creation time and visiting individual sessions [services/core/internal/api/admin_resources.go:17](). The `sessionpg.Store` implements this, using `sqlc.AdminAssetCounts` and `sqlc.AdminSummarySessions` [services/core/internal/persistence/postgres/sessionpg/admin.go:58-66]().
*   `ListAdminRuntimeTargets`: Lists runtime targets for administrative purposes, with pagination and sorting options [services/core/internal/api/admin_resources.go:18](). The `sessionpg.Store` implements this using `sqlc.AdminRuntimeTargets` [services/core/internal/persistence/postgres/sessionpg/admin.go:44-45]().

These administrative functions are exposed via the `/core/v1/admin` API endpoints, such as `/core/v1/admin/summary` and `/core/v1/admin/sandbox/runtime-observations` [services/core/internal/api/admin_resources.go:34-35]().

```mermaid
graph TD
    subgraph "Core Service"
        A[deployment.Service] --> B[deployment.Storage]
        A --> C[deployment.Reader]
        A --> D[providers.Registry]
        A --> E[placement.Rules]
        F[api.Handler] --> G[api.Admin]
    end

    subgraph "Persistence Layer (PostgreSQL)"
        H[deploymentpg.Store]
        I[deploymentpg.Execution]
        J[sessionpg.Store]
        K[sqlc.Queries]
    end

    B -- "Implements" --> H
    C -- "Implemented by" --> H
    G -- "Implements" --> J

    I -- "Uses" --> K
    H -- "Uses" --> K
    J -- "Uses" --> K

    H -- "Manages nodes, activity" --> DB[(PostgreSQL Database)]
    I -- "Manages deployment, allocations, reservations" --> DB
    J -- "Manages sessions, admin views" --> DB

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#afa,stroke:#333,stroke-width:2px
```
Sources:
- [services/core/internal/deployment/storage.go:17-38]()
- [services/core/internal/deployment/storage.go:21-22]()
- [services/core/internal/deployment/storage.go:25-27]()
- [services/core/internal/deployment/storage.go:29-31]()
- [services/core/internal/deployment/storage.go:33-35]()
- [services/core/internal/deployment/storage.go:36-37]()
- [services/core/internal/deployment/storage.go:49-72]()
- [services/core/internal/deployment/storage.go:51-52]()
- [services/core/internal/deployment/storage.go:54-57]()
- [services/core/internal/deployment/storage.go:59-62]()
- [services/core/internal/deployment/storage.go:76-79]()
- [services/core/internal/deployment/storage.go:68-70]()
- [services/core/internal/deployment/storage.go:71-72]()
- [services/core/internal/persistence/postgres/deploymentpg/allocations.go:73]()
- [services/core/internal/persistence/postgres/deploymentpg/allocations.go:73-98]()
- [services/core/internal/api/admin_resources.go:16-19]()
- [services/core/internal/api/admin_resources.go:17]()
- [services/core/internal/persistence/postgres/sessionpg/admin.go:58-66]()
- [services/core/internal/api/admin_resources.go:18]()
- [services/core/internal/persistence/postgres/sessionpg/admin.go:44-45]()
- [services/core/internal/api/admin_resources.go:34-35]()

---

# Page: Sandbox Infrastructure

# Sandbox Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/sandbox-lifecycle.spec.ts](apps/web/e2e/sandbox-lifecycle.spec.ts)
- [apps/web/src/i18n/locales/zh-CN/sandbox.ts](apps/web/src/i18n/locales/zh-CN/sandbox.ts)
- [contracts/agents-api/sandbox-deployment.md](contracts/agents-api/sandbox-deployment.md)
- [contracts/agents-api/zh/sandbox-deployment.md](contracts/agents-api/zh/sandbox-deployment.md)
- [docs/getting-started/nodes.md](docs/getting-started/nodes.md)
- [docs/sandbox-provider.md](docs/sandbox-provider.md)
- [docs/zh/getting-started/nodes.md](docs/zh/getting-started/nodes.md)
- [docs/zh/sandbox-provider.md](docs/zh/sandbox-provider.md)
- [services/core/internal/deployment/allocations.go](services/core/internal/deployment/allocations.go)
- [services/core/internal/deployment/allocations_test.go](services/core/internal/deployment/allocations_test.go)
- [services/core/internal/deployment/suspension_pressure.go](services/core/internal/deployment/suspension_pressure.go)
- [services/core/internal/execution/runtime_compute.go](services/core/internal/execution/runtime_compute.go)
- [services/core/internal/execution/runtime_lost_compute_test.go](services/core/internal/execution/runtime_lost_compute_test.go)
- [services/core/internal/execution/runtime_replacement_test.go](services/core/internal/execution/runtime_replacement_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go)
- [services/core/internal/sandbox/sandbox_provider.go](services/core/internal/sandbox/sandbox_provider.go)

</details>



The Sandbox Infrastructure is responsible for providing and managing the isolated execution environments (sandboxes) where agent turns are executed. This involves a flexible system of pluggable sandbox providers, node management for self-hosted environments, and robust capacity management. This page provides a high-level overview of these components and their interrelationships.

## Sandbox Provider Protocol

The Sandbox Provider Protocol defines the interface that OpenAgentCore uses to interact with various sandbox environments. This protocol is implemented by different providers, allowing OpenAgentCore to support diverse execution backends like `microsandbox`, Docker, and E2B. The core of this protocol is the `SandboxProvider` interface [services/core/internal/sandbox/sandbox_provider.go]() and the `ConfigurationAdapter` [docs/sandbox-provider.md:28-30]().

Providers handle the lifecycle of an "Allocation," which represents a Core-owned compute lease for an Environment [docs/sandbox-provider.md:11](). This includes creating, observing, renewing, and killing compute instances. The protocol also defines mechanisms for suspension pressure, snapshot identity management, and recovery from lost compute.

For details, see [Sandbox Provider Protocol](#3.1).

Sources:
- [docs/sandbox-provider.md]()
- [services/core/internal/sandbox/sandbox_provider.go]()

## Nodes: Enrollment, Generations, and Rollout

Nodes are Linux hosts that run sandboxes for Core-hosted Sessions when using `microsandbox` or Docker as the backend [docs/getting-started/nodes.md:5](). E2B does not require nodes. Nodes are enrolled with OpenAgentCore using one-time enrollment tokens [docs/getting-started/nodes.md:27-30](). The `oac-node` CLI tool facilitates this enrollment process, downloading necessary files and setting up the node service [docs/getting-started/nodes.md:30-32]().

Nodes operate with "generations" of the Runtime, ensuring that updates to the sandbox configuration or Runtime images are rolled out safely. This involves generation fencing, readiness diagnostics, and mechanisms for deployment resets [docs/getting-started/nodes.md:101-106]().

### Node Enrollment and Lifecycle

```mermaid
graph TD
    A["Operator in Web Console"] --> B{{"POST /core/v1/sandbox/enrollment-tokens"}};
    B --> C["Core Service"];
    C --> D["Enrollment Token (one-time)"];
    D --> E["Operator runs 'oac-node' CLI on Host"];
    E --> F["Node Installer Payload Download"];
    F --> G["Node Registers with Core"];
    G --> H["Node Connects to Core"];
    H --> I["Node Becomes Ready"];
    I --> J["Core Allocates Sandboxes to Node"];

    subgraph Node Host
        E -- "Downloads & Executes" --> F;
        F -- "Sets up 'oac-node' service" --> G;
        G -- "Communicates with Core" --> H;
        H -- "Reports Readiness" --> I;
    end

    subgraph Core Service
        B;
        C;
        J;
    end
```
Sources:
- [docs/getting-started/nodes.md]()
- [contracts/agents-api/sandbox-deployment.md]()

### Sandbox Deployment and Node Interaction

```mermaid
graph TD
    A[Core Service] --> B{{"POST /core/v1/sandbox/deployment"}};
    B --> C[Deployment Configuration (DB)];
    C --> D[Node Enrollment];
    D --> E[Node (oac-node service)];
    E --> F[Sandbox Provider (e.g., microsandbox)];
    F --> G[Sandbox Environment];
    G --> H[Runtime Daemon];
    H --> A;

    subgraph Deployment Configuration
        C -- "Specifies Provider, Resources, Runtime" --> E;
    end

    subgraph Node Lifecycle
        E -- "Prepares Runtime Generations" --> F;
        F -- "Creates/Manages Sandboxes" --> G;
        G -- "Executes Agent Turns" --> H;
        H -- "Communicates via Core-Runtime Protocol" --> A;
    end

    subgraph Core API Routes
        A -- "GET /core/v1/sandbox/deployment" --> C;
        A -- "PATCH /core/v1/sandbox/deployment" --> C;
        A -- "POST /core/v1/sandbox/deployment/reset" --> C;
        A -- "POST /core/v1/sandbox/enrollment-tokens" --> D;
        A -- "GET /core/v1/sandbox/nodes" --> E;
        A -- "PATCH /core/v1/sandbox/nodes/{node_id}" --> E;
    end
```
Sources:
- [contracts/agents-api/sandbox-deployment.md]()
- [docs/getting-started/nodes.md]()

For details, see [Nodes: Enrollment, Generations, and Rollout](#3.2).

Sources:
- [docs/getting-started/nodes.md]()
- [contracts/agents-api/sandbox-deployment.md]()

## Workspace Storage

Workspace storage deals with how the filesystem for each sandbox environment is managed. OpenAgentCore supports various workspace filesystem adapters, allowing for flexible storage configurations. This includes modes like NFS/XFS quota management and the ability to configure independent workspace storage [docs/getting-started/nodes.md:19]().

The workspace storage configuration is part of the overall sandbox deployment and is communicated to nodes during their binding process. This ensures that sandboxes have access to their persistent workspace data, which is crucial for agent operations.

For details, see [Workspace Storage](#3.3).

Sources:
- [docs/getting-started/nodes.md]()

---

# Page: Sandbox Provider Protocol

# Sandbox Provider Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/zh/node-generation-protocol.md](contracts/agents-api/zh/node-generation-protocol.md)
- [docs/sandbox-provider.md](docs/sandbox-provider.md)
- [docs/zh/sandbox-provider.md](docs/zh/sandbox-provider.md)
- [services/core/cmd/sandbox-node/generations.go](services/core/cmd/sandbox-node/generations.go)
- [services/core/cmd/sandbox-node/generations_test.go](services/core/cmd/sandbox-node/generations_test.go)
- [services/core/cmd/sandbox-node/main.go](services/core/cmd/sandbox-node/main.go)
- [services/core/cmd/server/managed_setup_preflight_test.go](services/core/cmd/server/managed_setup_preflight_test.go)
- [services/core/cmd/specification-contract/main.go](services/core/cmd/specification-contract/main.go)
- [services/core/internal/deployment/allocations.go](services/core/internal/deployment/allocations.go)
- [services/core/internal/deployment/allocations_test.go](services/core/internal/deployment/allocations_test.go)
- [services/core/internal/deployment/suspension_pressure.go](services/core/internal/deployment/suspension_pressure.go)
- [services/core/internal/execution/runtime_compute.go](services/core/internal/execution/runtime_compute.go)
- [services/core/internal/execution/runtime_lost_compute_test.go](services/core/internal/execution/runtime_lost_compute_test.go)
- [services/core/internal/execution/runtime_replacement_test.go](services/core/internal/execution/runtime_replacement_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/presence_test.go](services/core/internal/persistence/postgres/deploymentpg/presence_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go)
- [services/core/internal/sandbox/node/generations.go](services/core/internal/sandbox/node/generations.go)
- [services/core/internal/sandbox/node/generations_test.go](services/core/internal/sandbox/node/generations_test.go)
- [services/core/internal/sandbox/providers/config.go](services/core/internal/sandbox/providers/config.go)
- [services/core/internal/sandbox/providers/deployment_contract_test.go](services/core/internal/sandbox/providers/deployment_contract_test.go)
- [services/core/internal/sandbox/providers/generation_test.go](services/core/internal/sandbox/providers/generation_test.go)
- [services/core/internal/sandbox/providers/operations.go](services/core/internal/sandbox/providers/operations.go)
- [services/core/internal/sandbox/providers/operations_test.go](services/core/internal/sandbox/providers/operations_test.go)
- [services/core/internal/sandbox/providers/registration.go](services/core/internal/sandbox/providers/registration.go)
- [services/core/internal/sandbox/providers/registration_configuration.go](services/core/internal/sandbox/providers/registration_configuration.go)
- [services/core/internal/sandbox/providers/registration_configuration_test.go](services/core/internal/sandbox/providers/registration_configuration_test.go)
- [services/core/internal/sandbox/providers/registration_test.go](services/core/internal/sandbox/providers/registration_test.go)
- [services/core/internal/sandbox/providers/registry.go](services/core/internal/sandbox/providers/registry.go)
- [services/core/internal/sandbox/providers/registry_test.go](services/core/internal/sandbox/providers/registry_test.go)
- [services/core/internal/sandbox/sandbox_provider.go](services/core/internal/sandbox/sandbox_provider.go)

</details>



## Purpose and Scope

The Sandbox Provider Protocol defines the contract and interaction boundaries between the OpenAgentCore Core service and the external compute infrastructures that host the Runtime daemons for agent Environment execution. It specifies how the Core system manages compute allocations, lifecycle operations, suspension logic, snapshot identity, and lost compute recovery with sandbox provider implementations.

In this protocol, the Core service retains durable ownership and control of Environment and allocation state, while the Sandbox Provider manages compute resources and Runtime bootstrap. The Runtime daemon manages execution within these sandboxes.

This page provides a **high-level overview** of the protocol, focusing on:

- Core interfaces `SandboxProvider` and `ConfigurationAdapter`.
- Allocation lifecycle steps: creation, observation, renewal, and cleanup.
- Suspension pressure and capacity management for compute resources.
- Snapshot and compute incarnation identity.
- Recovery and reclamation of lost or expired compute.

For detailed technical specifics, operational sequences, and implementations, see the linked child pages:

- [Provider Implementations: microsandbox, Docker, E2B](#3.1.1)

---

## 1. Core Interfaces: `SandboxProvider` and `ConfigurationAdapter`

### `SandboxProvider`

The `SandboxProvider` interface represents the provider-side adapter responsible for managing one allocation of compute for an Environment. It is the allocation-time boundary managed directly by Core. All methods take a bounded context; errors retain ownership meaning no resources are silently lost.

Key points:
- It manages create, observe, renew, kill, and run-bounded-command operations.
- It supports exact compute incarnation checkpoint lifecycle operations (suspend, resume, snapshot, etc.) if checkpointing is supported.
- Ownership of resources is validated and enforced before mutations.
- Unsupported methods return a typed `UnsupportedError`.
- Registration of a provider is explicit, and every method must be implemented or explicitly declared unsupported.

### `ConfigurationAdapter`

The `ConfigurationAdapter` is a companion interface used during initial provider configuration/setup, supplying requirements and validation separate from runtime compute operations. It handles configuration decoding, normalization, and validation for deployments and resources.

Together, these interfaces structure the Core–Provider contract clearly separating setup-time configuration from runtime allocation management.

### Operations Inventory

The protocol distinguishes operations by groups:

| Operation Group | Methods Included | Responsibility |
|-|-|-|
| Required Operations | `Create`, `GetInfo`, `Renew`, `Kill`, `RunCommand` | Basic allocation lifecycle and command execution |
| Observation | `Observe` | Read-only ownership-validated allocation state observation |
| Checkpoint Lifecycle | `Initial`, `NewCompute`, `GetCompute`, `Suspend`, `Resume`, `ResumeCompute`, `KillCompute`, `DeleteSnapshot`, `RunCommandCompute` | Exact compute incarnation management, checkpoint capture and restore |

Every adapter must declare which operations it supports precisely. Partial checkpoint support is disallowed as it can lead to unsafe resource state.

---

## 2. Allocation Lifecycle and Ownership Model

### Allocation and Reference Identity

- A `Reference` uniquely identifies a single allocation with `(TenantID, EnvironmentID, AllocationID)`.
- `AllocationID` is always distinct and fresh per create attempt; it is *not* an Environment ID.
- The provider adapter must associate native compute resources to these references, enforce ownership, and ensure idempotency and correct reconciliation.
- Ownership verification occurs on every mutation and observation to avoid cross-tenant or stale resource manipulation.

### Lifecycle Steps

- **ReserveAllocation:** Core reserves an allocation before compute creation, combining Environment and device registration atomically.
- **Create:** One-time provider call to allocate native compute and run bootstrap, must be idempotent.
- **GetInfo:** Observe current native compute state without mutation.
- **Renew:** Extend native lease or observe when lease is not supported.
- **Kill:** Confirm deletion of compute and retained resources; idempotent and authoritative.
- **SettleCreation:** Mark the original create as finalized; no further mutations allowed.
- **ReleaseAllocation:** Release after cleanup confirmed by provider; terminates Core ownership.
- **ObserveRunning:** Record verified assignment of native identity without mutation.

Failed or unknown mutation outcomes require careful reconciliation and do not replay create operations; lost compute is recovered by observed allocations with careful identity matching.

---

## 3. Suspension Pressure and Capacity Management

The protocol includes sophisticated capacity management logic to allow suspension (checkpointing) of running compute when resource pressure arises, enabling retention of session state without active consumption.

Key concepts:

- **SuspensionDemand:** Transaction-bound view of deployment-wide capacity pressures.
- **Node Capacity:** Nodes declare MaxActive and MaxRetained slots.
- **CheckpointRestoreDemand:** Identifies compatibility demands for restoring checkpoints on nodes.
- **Suspension Authorization:** Suspension is only permitted if it will free active slots for queued workloads and retainable slots are available.
- **Cross-Node Coordination:** Pressure suspensions are serialized across nodes; recovery respects original node assignment.

Suspension deadlines and retention policies are managed with a blend of Core database state and provider capabilities. The runtime lifecycle orchestrates quiescing and waking of compute accordingly.

---

## 4. Snapshot Identity and Compute Incarnations

- The protocol models exact compute incarnations tracked by snapshot identity.
- Checkpoint lifecycle methods operate on these incarnations enabling suspend-resume, wake, and cleanup.
- Providers supporting checkpointing implement full lifecycle methods (`Initial`, `NewCompute`, `Suspend`, `Resume`, `GetCompute`, etc.).
- Snapshot identities contain compatibility fields such as `ArtifactDomain` and `ExecutionClass` for placement decisions.
- Retained snapshots serve session preservation and rapid restore; pressure mechanisms protect their lifetime until cleanup.

---

## 5. Lost Compute and Recovery

Lost compute can occur if a provider's native state changes unexpectedly or is lost, causing running allocations to become invalid or unconfirmed.

Core recovery steps:

- Observe current compute state via provider.
- Release lost compute only if safe (confirmed cleanup by owning node).
- Revoke device identities and retain session and input state to allow new compute recreations.
- Use explicit error signaling such as `ErrComputeUnconfirmed` to drive recovery decisions.

This protocol ensures allocation state is consistent and recoverable across partial failures and provider restarts.

---

## 6. Provider Implementations and Registration

Provider implementations are encapsulated as adapters registered explicitly via the `sandbox/providers` registry.

- Providers declare their operations and capabilities explicitly.
- BuildLocal and BuildDirect configure construction of Node-local or direct provider clients respectively.
- Common providers include `microsandbox`, `docker`, and `e2b`.
- Registration metadata includes deployment policies, validation functions, node artifacts, modes (`DeploymentNodes` or `DeploymentDirect`), and configuration adapters.
- The registry enforces safe requirements and validates individual adapter bindings.

---

## Bridges from Natural Language Space to Code Entity Space

### Diagram 1: Core Concepts to Core Interface Mapping

```mermaid
flowchart TB
  NL_Environment["Environment (Durable Execution Place)"]
  NL_Allocation["Allocation (Compute Lease for Environment)"]
  NL_Runtime["Runtime (Daemon Inside Environment)"]
  NL_Deployment["Deployment (Provider Selection)"]

  CI_Reference["sandbox.Reference\n(TenantID, EnvironmentID, AllocationID)"]
  CI_SandboxProvider["sandbox.SandboxProvider\n(interface)"]
  CI_ConfigurationAdapter["sandbox.ConfigurationAdapter\n(interface)"]
  CI_AllocationTx["deployment.AllocationTx\n(DB transaction for allocations)"]

  NL_Environment --> CI_Reference
  NL_Allocation --> CI_Reference
  NL_Runtime --> CI_SandboxProvider
  NL_Deployment --> CI_ConfigurationAdapter

  CI_SandboxProvider -->|manages| CI_Reference
  CI_ConfigurationAdapter -->|validates config of| NL_Deployment
  CI_AllocationTx -->|operates on| CI_Reference
```

*This diagram relates high-level domain concepts to key interfaces and types in the codebase.*

Sources: `docs/sandbox-provider.md:1-63`, `services/core/internal/sandbox/sandbox_provider.go:23-137`, `services/core/internal/deployment/allocations.go:1-176`

---

### Diagram 2: Allocation Lifecycle Flow Through Code Entities

```mermaid
sequenceDiagram
  participant Core as Core Service
  participant Provider as SandboxProvider Adapter
  participant Runtime as Runtime Daemon
  participant DB as Deployment Database

  Core->>DB: ReserveAllocation(...)
  DB-->>Core: Allocation confirmed
  Core->>Provider: Create(Bootstrap)
  Provider-->>Core: Info (create settled, running)
  Core->>DB: SettleCreation(...)
  Core->>Provider: GetInfo / Observe(...)
  Core->>Runtime: Manage Execution
  Core->>Provider: Renew(...)
  Provider-->>Core: Info (renewed lease)
  Core->>Provider: Kill(...)
  Provider-->>Core: error/nil
  Core->>DB: ReleaseAllocation(...)
```

*This sequence illustrates how Core coordinates allocation lifecycle using internal storage, provider interfaces, and the Runtime.*

Sources: `services/core/internal/deployment/allocations.go:21-170`, `services/core/internal/sandbox/sandbox_provider.go:88-126`, `services/core/internal/execution/runtime_compute.go:35-130`

---

## Summary

The Sandbox Provider Protocol is integral to how OpenAgentCore manages secure, scalable, and durable compute sandboxes for agent Environment execution. It clearly defines boundaries of ownership between Core, external providers, and the Runtime environment. The protocol enforces strict operation declarations, lifecycle steps, suspension pressure policies, and recovery semantics to maintain robust operation.

For implementation and operational details of specific providers like microsandbox, Docker, and E2B, see the child page: [Provider Implementations: microsandbox, Docker, E2B](#3.1.1).

---

## References and Further Reading

- [Adding a Sandbox Provider (docs/sandbox-provider.md)](docs/sandbox-provider.md)
- `sandbox/sandbox_provider.go` — Defines `SandboxProvider` interface and supporting types.
- `services/core/internal/deployment/allocations.go` — Allocation management within Core.
- `services/core/internal/deployment/suspension_pressure.go` — Suspension pressure logic and capacity checks.
- `services/core/internal/execution/runtime_compute.go` — Runtime compute lifecycle management.
- `services/core/internal/sandbox/providers/registry.go` — Provider adapter registry and validation.

Sources:  
`docs/sandbox-provider.md:1-63`  
`services/core/internal/sandbox/sandbox_provider.go:1-137`  
`services/core/internal/deployment/allocations.go:1-176`  
`services/core/internal/deployment/suspension_pressure.go:1-148`  
`services/core/internal/execution/runtime_compute.go:1-176`  
`services/core/internal/sandbox/providers/registry.go:1-156`  
`services/core/internal/sandbox/providers/registration.go:1-144`

---

# Page: Provider Implementations: microsandbox, Docker, E2B

# Provider Implementations: microsandbox, Docker, E2B

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/codex/error_classification.go](apps/daemon/internal/agent/codex/error_classification.go)
- [apps/daemon/internal/agent/codex/error_classification_test.go](apps/daemon/internal/agent/codex/error_classification_test.go)
- [apps/daemon/internal/agent/codex/session.go](apps/daemon/internal/agent/codex/session.go)
- [apps/daemon/internal/agent/mcode/session_test.go](apps/daemon/internal/agent/mcode/session_test.go)
- [deploy/node/node_generations.py](deploy/node/node_generations.py)
- [deploy/node/node_install.py](deploy/node/node_install.py)
- [deploy/node/test_node_generations.py](deploy/node/test_node_generations.py)
- [deploy/node/test_node_install.py](deploy/node/test_node_install.py)
- [scripts/build-microsandbox-provider.py](scripts/build-microsandbox-provider.py)
- [scripts/build-microsandbox-provider.test.py](scripts/build-microsandbox-provider.test.py)
- [services/core/deploy/claude/README.md](services/core/deploy/claude/README.md)
- [services/core/deploy/codex/README.md](services/core/deploy/codex/README.md)
- [services/core/deploy/e2b/README.md](services/core/deploy/e2b/README.md)
- [services/core/deploy/mcode/README.md](services/core/deploy/mcode/README.md)
- [services/core/internal/sandbox/docker/container_options.go](services/core/internal/sandbox/docker/container_options.go)
- [services/core/internal/sandbox/docker/node.go](services/core/internal/sandbox/docker/node.go)
- [services/core/internal/sandbox/docker/provider.go](services/core/internal/sandbox/docker/provider.go)
- [services/core/internal/sandbox/microsandbox/node.go](services/core/internal/sandbox/microsandbox/node.go)
- [services/core/internal/sandbox/microsandbox/types.go](services/core/internal/sandbox/microsandbox/types.go)
- [services/core/tests/integration/local_environment_worker_test.go](services/core/tests/integration/local_environment_worker_test.go)
- [services/core/tools/microsandbox-provider/main.go](services/core/tools/microsandbox-provider/main.go)

</details>



This page documents the provider implementations in OpenAgentCore's sandbox infrastructure for Section 3.1.1. It covers the microsandbox-provider helper tool, the Docker sandbox provider, and the E2B provider build artifacts, runtime images, and firmware. The focus is on understanding the internal implementations, data flows, key functions, and class roles within these providers.

---

## Purpose and Scope

The sandbox providers in OpenAgentCore abstract the execution environment to securely run agent workloads in isolated compute sandboxes. The providers covered here illustrate three distinct approaches:

- **microsandbox**: A lightweight helper tool-based implementation enabling fine-grained lifecycle management via the official `microsandbox` SDK.
- **Docker**: A container runtime provider using Docker API for sandbox lifecycle and resource control.
- **E2B**: A specialized build and firmware provider for embedded or custom runtime environments with their own deployment and image management.

This page will detail:

- The microsandbox-provider helper tool process and protocol.
- The Docker provider's node construction, container options, and runtime checks.
- The E2B provider's runtime image, firmware, and build orchestration.

---

## 1. Microsandbox Provider

### Overview

The microsandbox implementation is a tightly coupled, pure-Go client and helper tool setup designed to perform sandbox operations with minimal state complexity on the provider helper side. The Core service owns the durable lifecycle intent, allocation generations, scheduling, and recovery policy, while the helper tool performs finite operations per invocation.

### Architecture and Data Flow

- The **helper tool** executable (`microsandbox-provider`) runs as a finite process, serving exactly one Provider request and exiting.
- Core calls the helper tool via stdin/stdout boundaries with `Request` and receives a `Response` JSON message following a fixed wire protocol version.
- Internally, Core holds the state, allocation records, and management lifecycle logic.
- The helper performs verification of the sandbox state, installation integrity, workspace path validation, and controls filesystem ownership and lock-based admission for sandbox operations.

### Key Data Structures

Defined in `services/core/internal/sandbox/microsandbox/types.go`:

- `Request` — encapsulates the operation type (`create`, `initial_info`, etc.), sandbox config, and resource references.
- `Response` — encapsulates results, error codes, and metrics for observability.
- `Config` — deployment configuration describing paths, installation IDs, resources, and explicit network policies.
- `NetworkPolicy` — ingress/egress and rules defining sandbox network access.

### Lifecycle Control via Allocation Lock

- The allocation lock (`allocationGuard`) uses a file lock (flock) on a `.lock` file inside the checkpoint directory.
- It verifies no conflicting lifecycle operation happens concurrently.
- Admission for creation is gated by checking for a sentinel string ("closed\n") in the lock file.
- Settling initial absence writes the sentinel permanently, blocking late creates on an absent sandbox.

### Helper Tool `main()` Flow

The entrypoint reads the encoded `Request` from stdin, validates the request fields, ensures installation correctness, and workspace path ownership. It obtains the allocation lock, admits creation if requested, and dispatches provider operations. On errors, it encodes the stable `Response.ErrorCode` and exits.

```go
func main() {
	// Initialize helper restrictions and environment.
	if os.Getenv("OAC_NODE_GENERATION_LEASE_FD") == "3" {
		syscall.CloseOnExec(3)
	}
	response := serve(os.Stdin)
	_ = json.NewEncoder(os.Stdout).Encode(response)
}

func serve(input io.Reader) wire.Response {
	var q wire.Request
	decoder := json.NewDecoder(io.LimitReader(input, wire.MaxRequestBytes+1))
	decoder.DisallowUnknownFields()
	if decoder.Decode(&q) != nil || wire.ValidateRequest(q) != nil {
		out.ErrorCode = "invalid"
		return out
	}
	// Additional validations and lock management omitted.
	// Dispatch lifecycle operation and build response.
}
```

### Error Classification and Codes

The response error codes map internal error kinds to a small enumerated set, e.g., `invalid`, `not_found`, `ownership`, `exists`, `command_unconfirmed`, and `metrics_unavailable`.

### Diagram: Microsandbox Provider Data Flow

```mermaid
sequenceDiagram
  participant Core as Core Service
  participant Helper as microsandbox-provider
  Note over Core: Initiate Provider operation
  Core->>Helper: JSON Request (stdin)
  Helper->>Helper: Validate config & workspace
  Helper->>Helper: Obtain allocation lock & admit create
  Helper->>Helper: Perform requested operation (create, suspend, resume, etc.)
  Helper->>Core: JSON Response (stdout) with state, metrics, error code
  Core->>Core: Update lifecycle & observability
```

Sources:  
- `services/core/tools/microsandbox-provider/main.go:1-219`  
- `services/core/internal/sandbox/microsandbox/types.go:1-100`  
- `scripts/build-microsandbox-provider.py:1-91`  
- `scripts/build-microsandbox-provider.test.py:1-49`

---

## 2. Docker Provider

### Overview

The Docker provider leverages the Docker Engine API to orchestrate the lifecycle of sandboxes as Docker containers. It uses a managed node configuration that specifies Docker host socket, pinned Runtime images, networking, seccomp profiles, and nested sandboxing flags.

### Node Configuration and Initialization

- The `Native` struct defines the Docker-centric node config:

```go
type Native struct {
	Host          string `json:"host"`          // Docker daemon unix socket
	Image         string `json:"image"`         // Pinned runtime image (by ID or manifest digest)
	Network       string `json:"network"`       // Docker network mode (bridge, host, etc.)
	SeccompFile   string `json:"seccomp_file"`  // Path to seccomp profile JSON
	NestedSandbox bool   `json:"nested_sandbox"`// Enables nesting (mount /proc)
}
```

- `BuildNode` validates the configuration, checks Docker host settings, loads and validates the seccomp policy JSON, and then constructs the Docker provider instance with resource limits.

### Container Runtime Options

- Containers run with a fixed user (UID/GID 1000).
- Working directory set to `/environment/workspace` (the sandbox workspace mount).
- Read-only root filesystem, capability drop (`ALL`), and no new privileges are enforced.
- Security options include seccomp (custom JSON) and unconfined AppArmor.
- Resource limits for pids, memory, and CPU quotas derive from deployment specification resources.
- Tmpfs mount on `/tmp` with size 128MiB.
- Volumes:
  - `-home` for user home.
  - `-environment` for runtime environment data.
  - Workspace is mounted as a subpath of `-environment`, preserving canonical paths without symlink aliases.

### Runtime Readiness Probe

- Checks Docker daemon reachability.
- Validates host resource capacity and limit enforcement.
- Ensures the pinned Runtime image is locally available.
- Reports categorized readiness errors as per sandbox provider interface.

### Diagram: Docker Provider Node and Container Flow

```mermaid
graph TD
  NodeConfig["docker.Native"]
  -->|host unix socket| DockerDaemon((Docker Engine))
  NodeConfig -->|pinned image| RuntimeImage["Runtime Image (by ID or Digest)"]
  NodeConfig -->|seccomp policy| SeccompPolicy["Seccomp JSON File"]

  DockerDaemon -->|create container with opts| Container["Sandbox Container"]
  Container -->|mount volumes| Volumes["-home, -environment, workspace subpath"]
  Container -->|apply security opts| SecurityOpts["No new priv, seccomp, AppArmor"]
  Container -->|set resources| ResourceLimits["Memory, CPU, PIDs"]
```

Sources:  
- `services/core/internal/sandbox/docker/node.go:1-110`  
- `services/core/internal/sandbox/docker/container_options.go:1-44`

---

## 3. E2B Provider Build and Runtime

### Overview

The E2B provider is a specialized deployment provider for embedded or custom runtime environments. It manages unique firmware and runtime build images required to run agent workloads on dedicated devices or node fleets.

The documentation in `services/core/deploy/e2b/README.md` (not fully shown here) describes the build processes, firmware layout, and runtime image configurations that integrate with this provider. The provider coordinates specialized runtime components and firmware flashing.

### Runtime Images and Firmware

- Custom runtime images are built with pinned versions of the OAC daemon and companion tools.
- Firmware includes device-specific binaries and configuration metadata needed to boot and integrate with the OpenAgentCore mesh network.
- Build scripts generate deterministic artifacts aligning with Core's deployment specifications.

### Integration

- The E2B provider integrates with the Node Enrollment and Generation feature (`3.2`) to coordinate firmware rollouts.
- Firmware updates are signed and validated before deployment.
- Runtime images run inside embedded environments with resource constraints tailored to the target hardware.

Due to lack of full source here, this section summarizes design intent:

- Firmware and runtime images form the atomic units of deployment.
- The provider manages state transitions and readiness diagnostics specific to embedded devices.
- Observability and metrics are gathered via native profiling hooks and Core agent messaging.

Sources:  
- `services/core/deploy/e2b/README.md`

---

## Mapping Natural Language to Code Entities

### Diagram 1: Provider Implementations to Core Code Entities

```mermaid
graph TD
  subgraph microsandbox
    MSHelper["microsandbox-provider main.go (services/core/tools/microsandbox-provider)"]
    MSTypes["types.go (services/core/internal/sandbox/microsandbox)"]
  end

  subgraph DockerProvider
    DNode["node.go (services/core/internal/sandbox/docker)"]
    DOpts["container_options.go (services/core/internal/sandbox/docker)"]
  end

  subgraph E2BProvider
    E2BReadme["README.md (services/core/deploy/e2b)"]
  end

  "Natural Language: microsandbox provider" --> MSHelper
  "Natural Language: microsandbox types & protocol" --> MSTypes
  "Natural Language: Docker provider config & node" --> DNode
  "Natural Language: Docker container options" --> DOpts
  "Natural Language: E2B build image & firmware" --> E2BReadme
```

### Diagram 2: Microsandbox Helper Interaction Flow

```mermaid
graph LR
  CoreService["Core Service (Caller)"]
  MSHelperProcess["microsandbox-provider Helper"]
  AllocationLock["allocationLock (flock on lock file)"]
  InstallationCheck["checkInstallation(config)"]
  WorkspaceCheck["Validate workspace realpath"]
  OperationDispatch["Operation dispatch (create, info, etc.)"]
  ResponseOutput["Encode Response JSON"]

  CoreService --> MSHelperProcess
  MSHelperProcess --> InstallationCheck
  MSHelperProcess --> WorkspaceCheck
  MSHelperProcess --> AllocationLock
  AllocationLock --> OperationDispatch
  OperationDispatch --> ResponseOutput
  ResponseOutput --> CoreService
```

---

## Summary Table of Key Provider Code Locations

| Provider       | Component                                  | File                                         | Lines    | Description                                              |
| -------------- | -----------------------------------------|----------------------------------------------|----------|----------------------------------------------------------|
| **microsandbox** | Helper tool main + lifecycle             | `services/core/tools/microsandbox-provider/main.go` | 1-219    | Helper executable entry point and request serve logic.   |
|                | Internal types and protocol               | `services/core/internal/sandbox/microsandbox/types.go` | 1-100    | Types for Request, Response, Config and metrics.         |
|                | Build Script                             | `scripts/build-microsandbox-provider.py`      | 1-91     | Builds the provider binary embedding the SDK and FFI.    |
| **Docker**      | Node config, client initialization        | `services/core/internal/sandbox/docker/node.go` | 1-110    | Validates configuration, loads seccomp, and creates provider. |
|                | Container runtime options                   | `services/core/internal/sandbox/docker/container_options.go` | 1-44     | Defines container security and resource options.         |
| **E2B**         | Runtime image and firmware documentation   | `services/core/deploy/e2b/README.md`          | Full file| Documents firmware and runtime image build and usage.    |

---

# Conclusion

Section 3.1.1 presents detailed insights into OpenAgentCore's sandbox provider implementations:

- **Microsandbox** embodies a minimal helper tool-driven finite operation model emphasizing secure atomic lifecycle via file locks and strict workspace ownership.
- **Docker** encapsulates container lifecycle with precise resource, security, and networking constraints expressed with Docker Engine APIs and custom seccomp profiles.
- **E2B** specializes in embedded runtime deployment with firmware and image complexity beyond standard container sandboxes, focused on device-level readiness and secure rollout.

Together, these providers support the Core service's protocol-driven sandboxing strategy enabling heterogeneous execution environments for AI agents.

---

Sources:  
- `services/core/tools/microsandbox-provider/main.go:1-219`  
- `services/core/internal/sandbox/microsandbox/types.go:1-100`  
- `scripts/build-microsandbox-provider.py:1-91`  
- `services/core/internal/sandbox/docker/node.go:1-110`  
- `services/core/internal/sandbox/docker/container_options.go:1-44`  
- `services/core/deploy/e2b/README.md`

---

# Page: Nodes: Enrollment, Generations, and Rollout

# Nodes: Enrollment, Generations, and Rollout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/sandbox-lifecycle.spec.ts](apps/web/e2e/sandbox-lifecycle.spec.ts)
- [apps/web/src/i18n/locales/zh-CN/sandbox.ts](apps/web/src/i18n/locales/zh-CN/sandbox.ts)
- [apps/web/src/lib/locale.test.ts](apps/web/src/lib/locale.test.ts)
- [apps/web/src/lib/sandbox-diagnostic.test.ts](apps/web/src/lib/sandbox-diagnostic.test.ts)
- [apps/web/src/lib/sandbox-diagnostic.ts](apps/web/src/lib/sandbox-diagnostic.ts)
- [contracts/agents-api/node-generation-protocol.md](contracts/agents-api/node-generation-protocol.md)
- [contracts/agents-api/sandbox-deployment.md](contracts/agents-api/sandbox-deployment.md)
- [contracts/agents-api/zh/sandbox-deployment.md](contracts/agents-api/zh/sandbox-deployment.md)
- [docs/getting-started/nodes.md](docs/getting-started/nodes.md)
- [docs/zh/getting-started/nodes.md](docs/zh/getting-started/nodes.md)
- [services/core/internal/sandbox/node_diagnostic_test.go](services/core/internal/sandbox/node_diagnostic_test.go)
- [services/core/internal/sandbox/testdata/node-diagnostics.json](services/core/internal/sandbox/testdata/node-diagnostics.json)

</details>



This page details the lifecycle and management of nodes within OpenAgentCore, focusing on how nodes are enrolled, how they handle different "generations" of sandbox configurations, and the rollout process for updates. It covers the `oac-node` CLI, the node installer payload, generation fencing, readiness diagnostics, and deployment reset mechanisms. Nodes are Linux hosts that run sandboxes for Core-hosted Sessions, primarily for `microsandbox` or Docker backends. [docs/getting-started/nodes.md:5]()

## Node Enrollment and the `oac-node` CLI

Nodes are added to an OpenAgentCore installation by generating a command in the Web console and executing it on the target host. This command uses a one-time enrollment token to register the node with Core. [docs/getting-started/nodes.md:25-30]()

The enrollment process involves:
1.  **Prerequisites Check**: Before adding a node, Core must have a public URL accessible by the node and its sandboxes. The sandbox configuration must be saved in the Web console, and the console must be able to serve node files (Runtime and provider files). [docs/getting-started/nodes.md:10-15]()
2.  **Command Generation**: The Web console generates a command that includes the installation's address, checksum, and a time-limited enrollment token. This token is valid for 10 minutes. [docs/getting-started/nodes.md:36-37]()
3.  **Execution**: The command is run on the target Linux host. It downloads the `oac-node` installer, verifies its SHA-256, and runs it with `sudo`. The enrollment token is passed via standard input to prevent it from appearing in process arguments or logs. [docs/getting-started/nodes.md:30-34, 40-41]()
4.  **Installer Actions**: The installer downloads node files, verifies them against the release manifest, imports the Runtime image (for Docker/microsandbox), registers the node, and starts the `oac-node` system service. [docs/getting-started/nodes.md:30-32]()

The `oac-node` service runs as a dedicated system user (`oac-node`) with its home directory at `/var/lib/oac-node`. It creates a systemd service unit (`/etc/systemd/system/oac-node-<installation-id>.service`) that restarts if Core is unreachable. [docs/getting-started/nodes.md:63-69]()

### Node Installer Payload

The node installer is a Python script downloaded from the Core console. It performs several checks and configurations on the host:
*   **Host Requirements**: Linux amd64 with systemd, Python 3.9+, `curl`, `sha256sum`, `flock`, and root/sudo access. SELinux must not be enforcing. [docs/getting-started/nodes.md:46-49]()
*   **Docker Specifics**: If using Docker, a rootful Docker Engine must be running, with its socket `/var/run/docker.sock` owned by the `docker` group and mode `0660`. [docs/getting-started/nodes.md:48]()
*   **Microsandbox Specifics**: If using microsandbox, `/dev/kvm` must be in the `kvm` group. [docs/getting-started/nodes.md:49]()
*   **Resource Allocation**: Ensures sufficient CPU, memory, and disk space for at least one sandbox and the Runtime image. [docs/getting-started/nodes.md:50]()
*   **Proxy Support**: Supports `http_proxy`, `https_proxy`, and `no_proxy` environment variables for downloads during installation. [docs/getting-started/nodes.md:54-55]()

The installer sets up the `oac-node` service user, adds it to necessary groups (e.g., `docker` or `kvm`), and creates the systemd service. It also manages node-specific state in `/var/lib/oac-node/.oac/nodes/<installation-id>/`. [docs/getting-started/nodes.md:63-71]()

#### Node Enrollment Flow
```mermaid
sequenceDiagram
    participant WebConsole as "Web Console (apps/web)"
    participant CoreService as "Core Service (services/core)"
    participant NodeHost as "Node Host"
    participant OACNodeCLI as "oac-node CLI"
    participant OACNodeService as "oac-node Service"

    WebConsole->>CoreService: POST /core/v1/sandbox/enrollment-tokens (Request Enrollment Token)
    activate CoreService
    CoreService-->>WebConsole: Enrollment Token (one-time, time-limited)
    deactivate CoreService

    WebConsole->>WebConsole: Display generated command with token
    WebConsole->>NodeHost: Operator copies and runs command

    NodeHost->>OACNodeCLI: Execute generated command (e.g., `curl ... | sudo python3 ...`)
    activate OACNodeCLI
    OACNodeCLI->>CoreService: Download installer payload
    OACNodeCLI->>OACNodeCLI: Verify SHA-256 of installer
    OACNodeCLI->>OACNodeCLI: Check host prerequisites (Python, curl, systemd, etc.)
    OACNodeCLI->>OACNodeCLI: Create 'oac-node' user and systemd service
    OACNodeCLI->>CoreService: Register node (using enrollment token via stdin)
    activate CoreService
    CoreService-->>OACNodeCLI: Node registration confirmation
    deactivate CoreService
    OACNodeCLI->>OACNodeCLI: Download Runtime/provider files
    OACNodeCLI->>OACNodeCLI: Verify file checksums
    OACNodeCLI->>OACNodeCLI: Import Runtime image (Docker/microsandbox)
    OACNodeCLI->>OACNodeService: Start oac-node systemd service
    deactivate OACNodeCLI

    activate OACNodeService
    OACNodeService->>CoreService: WebSocket connection to /api/v1/sandbox-node/connect
    activate CoreService
    CoreService-->>OACNodeService: Welcome frame with connection_id, owner_epoch
    OACNodeService->>CoreService: Heartbeat (health, readiness, measurements)
    CoreService-->>OACNodeService: Heartbeat_ack (deployment info)
    deactivate CoreService
    deactivate OACNodeService
    WebConsole->>WebConsole: Display node status: Registered -> Connected -> Ready
```
Sources: [docs/getting-started/nodes.md:25-45](), [contracts/agents-api/sandbox-deployment.md:28](), [contracts/agents-api/node-generation-protocol.md:12-16]()

## Sandbox Deployment Generations and Rollout

OpenAgentCore manages sandbox configurations through "generations." A deployment's configuration includes the Sandbox Provider, per-sandbox resources (CPU, memory, disk), and the immutable Runtime release. This configuration is stored in PostgreSQL. [contracts/agents-api/sandbox-deployment.md:5]()

When the sandbox configuration is changed (e.g., resources, Runtime version), Core initiates a rollout process. Existing sandboxes retain their original configuration, while nodes prepare for the new "target generation." [docs/getting-started/nodes.md:101-102]()

### Configuration Changes and Rollout States

The Web console provides an interface to manage sandbox deployment settings under **Settings** → **Sandbox and scheduling**.
*   **Specification Changes**: Modifying sandbox specifications (e.g., CPU, memory, Runtime version) creates a new target generation. Nodes will then transition through states like "Preparing target" and "Ready for target." Core prioritizes new sessions on nodes ready for the new generation. [docs/getting-started/nodes.md:101-102]()
*   **Capacity and Suspension**: Node-specific capacity limits (`max_active`, `max_retained`) are managed per node via **Edit node** on the **Nodes** page. Deployment-wide idle suspension policies are set in **Settings** → **Sandbox and scheduling**. [docs/getting-started/nodes.md:103-105]()
*   **Backend Changes (Reset)**: To change the Sandbox Provider backend (e.g., from Docker to microsandbox), a deployment reset is required. This process archives idle hosted sessions and allows running work to complete within a deadline. Offline nodes must reconnect for Core to confirm cleanup. After a reset, nodes must be re-added. [docs/getting-started/nodes.md:105-107]()

The `contracts/agents-api/sandbox-deployment.md` defines the API routes for managing sandbox deployments, including `GET`, `PATCH`, `POST`, `PUT` operations on `/core/v1/sandbox/deployment`, and `POST`/`DELETE` for `/core/v1/sandbox/deployment/reset`. [contracts/agents-api/sandbox-deployment.md:21-26]()

#### Deployment Configuration and Rollout
```mermaid
graph TD
    subgraph "Core Service (services/core)"
        A[Sandbox Deployment Configuration] --> B{New Configuration Saved?}
        B -- Yes --> C[New Target Generation Created]
        B -- No --> A
    end

    subgraph "Node Lifecycle"
        D[Node Connected] --> E{Current Generation}
        E -- Matches Target --> F[Ready for Target]
        E -- Does Not Match Target --> G[Preparing Target]
        G --> H{Preparation Successful?}
        H -- Yes --> F
        H -- No --> I[Preparation Failed]
    end

    subgraph "Web Console (apps/web)"
        J[Settings -> Sandbox and scheduling] --> K[Change Resources / Runtime]
        K --> L[Save Configuration]
        L --> B
        J --> M[Reset Deployment]
        M --> N[Archive Sessions / Clear Nodes]
        N --> O[Re-add Nodes]
    end

    subgraph "Session Placement"
        P[New Session Request] --> Q{Node Ready for Target Generation?}
        Q -- Yes --> R[Place on F]
        Q -- No --> S[Place on E (older generation) if available]
    end

    C --> G
    F --> P
    S --> P
```
Sources: [contracts/agents-api/sandbox-deployment.md:5](), [docs/getting-started/nodes.md:101-107]()

### Generation Fencing

Generation fencing ensures that nodes operate with the correct and expected configuration. The `node-generation-protocol.md` defines how nodes prepare and keep Runtime generations. [contracts/agents-api/node-generation-protocol.md:1-5]()

When a node connects to Core, it sends a `hello` frame containing its `deployment_generation` and `specification_digest`. Core replies with a `welcome` frame, including the current `owner_epoch` and the target `deployment` generation. [contracts/agents-api/node-generation-protocol.md:12-15]()

*   **Owner Epoch**: Core uses an `owner_epoch` to manage node connections. A node stores a higher `owner_epoch` and refuses a lower one, preventing stale connections from interfering. [contracts/agents-api/node-generation-protocol.md:15]()
*   **Deployment Generation**: Core sends `request` frames to nodes with a `deployment_generation` field. A node without generation management only accepts requests for its enrolled `deployment_generation`. A generation-managing node runs the request on the specified generation's provider. [contracts/agents-api/node-generation-protocol.md:31, 56]()
*   **Runtime Release**: The `runtime` field in the deployment configuration specifies the immutable Runtime release using identifiers like `source_commit`, `image_id`, `image_manifest_digest`, `microsandbox_ref`, `runtime_sha256`, and `firmware_sha256`. Nodes verify these against the release manifest. [contracts/agents-api/sandbox-deployment.md:73-86]()

### Readiness Diagnostics

Nodes report their health and readiness to Core via heartbeats. This includes `provider_ready`, an optional `diagnostic` code, `observed_at`, `active_operations`, and host measurements. [contracts/agents-api/node-generation-protocol.md:18-20]()

The `diagnostic` field provides a fixed code indicating why a node's provider is not ready. These codes are provider-neutral and are defined in Core. Examples include:
*   `node_unavailable`: Node disconnected.
*   `resource_missing`: Sandbox resource missing.
*   `compute_unconfirmed`: Compute state unconfirmed.
*   `ownership_mismatch`: Sandbox ownership mismatch.
*   `provider_unavailable`: Sandbox provider unavailable.
*   `host_unsupported`: Host lacks a required capability.
*   `artifacts_unavailable`: Pinned provider files are missing or fail checksum.
*   `runtime_download_failed`: Runtime files could not be downloaded or verified.
*   `runtime_image_unavailable`: Pinned Runtime image is not on the host.
*   `capacity_insufficient`: Host has less CPU or memory than one sandbox needs.

These diagnostics are normalized by `normalizeSandboxNodeDiagnostic` [apps/web/src/lib/sandbox-diagnostic.ts:56]() and translated for the Web console. [apps/web/src/lib/sandbox-diagnostic.ts:60-67]() Unknown diagnostic codes default to `provider_unavailable`. [services/core/internal/sandbox/node_diagnostic_test.go:39-41]()

#### Node Readiness Diagnostic Flow
```mermaid
sequenceDiagram
    participant OACNodeService as "oac-node Service"
    participant CoreService as "Core Service (services/core)"
    participant WebConsole as "Web Console (apps/web)"

    OACNodeService->>CoreService: Heartbeat (includes health, provider_ready, diagnostic)
    activate CoreService
    CoreService->>CoreService: Process Node Health
    alt Provider Not Ready
        CoreService->>CoreService: Determine Diagnostic Code (e.g., "host_unsupported")
    end
    CoreService-->>OACNodeService: Heartbeat_ack
    deactivate CoreService

    WebConsole->>CoreService: GET /core/v1/sandbox/nodes/{node_id} (Fetch Node Status)
    activate CoreService
    CoreService-->>WebConsole: Node Status (includes 'online', 'provider_ready', 'diagnostic')
    deactivate CoreService

    activate WebConsole
    WebConsole->>WebConsole: Call `nodeProviderDiagnostic` [apps/web/src/lib/sandbox-diagnostic.ts:55]()
    WebConsole->>WebConsole: Call `sandboxDiagnosticMessage` [apps/web/src/lib/sandbox-diagnostic.ts:60]()
    WebConsole->>WebConsole: Display localized diagnostic message (label, advice)
    deactivate WebConsole
```
Sources: [contracts/agents-api/node-generation-protocol.md:18-20](), [apps/web/src/lib/sandbox-diagnostic.ts:5-48](), [apps/web/src/lib/sandbox-diagnostic.test.ts:19-21]()

### Deployment Reset

A deployment reset is a critical operation that clears the current sandbox configuration and node registrations. This is typically done when changing the sandbox backend (e.g., from Docker to microsandbox). [docs/getting-started/nodes.md:105-107]()

The reset process involves:
1.  **Initiation**: The operator initiates a reset via the Web console (**Settings** → **Sandbox and scheduling** → **Reset deployment**). [docs/getting-started/nodes.md:105]()
2.  **Archiving/Cancellation**: Core automatically archives idle hosted sessions. Running work is allowed to complete within a set deadline. A "force reset" immediately cancels work. [docs/getting-started/nodes.md:105]()
3.  **Cleanup Confirmation**: Offline nodes must reconnect to allow Core to confirm their cleanup. [docs/getting-started/nodes.md:106]()
4.  **Node Removal**: After the reset, Core revokes all nodes and unused enrollment commands. Nodes must be re-added with a new configuration. [docs/getting-started/nodes.md:106]()

The API routes for reset are `POST /core/v1/sandbox/deployment/reset` (to start or escalate a clear) and `DELETE /core/v1/sandbox/deployment/reset?expected_generation=N` (to cancel a clear). [contracts/agents-api/sandbox-deployment.md:25-26]()

Sources: [docs/getting-started/nodes.md:105-107](), [contracts/agents-api/sandbox-deployment.md:25-26](), [apps/web/src/i18n/locales/zh-CN/sandbox.ts:77-89]()

---

# Page: Workspace Storage

# Workspace Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/install.sh](deploy/install.sh)
- [deploy/test_install.py](deploy/test_install.py)
- [docs/configuration.md](docs/configuration.md)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/getting-started/operations.md](docs/getting-started/operations.md)
- [docs/workspace-provider.md](docs/workspace-provider.md)
- [docs/zh/configuration.md](docs/zh/configuration.md)
- [docs/zh/getting-started/install.md](docs/zh/getting-started/install.md)
- [docs/zh/getting-started/operations.md](docs/zh/getting-started/operations.md)
- [docs/zh/workspace-provider.md](docs/zh/workspace-provider.md)

</details>



This page details OpenAgentCore's workspace storage mechanisms, focusing on filesystem adapters, NFS/XFS quota mode, and independent workspace storage configuration. It covers how workspaces are managed, configured, and integrated with sandbox environments.

## Workspace Filesystem Adapters

OpenAgentCore uses filesystem adapters to manage persistent storage for agent workspaces. These adapters abstract the underlying storage technology, providing a consistent interface for Core to interact with various storage backends. The core contract for these adapters is defined in `services/core/internal/workspacefs/workspacefs.go`.

### Core Concepts

*   **Reference**: Identifies a workspace object using `TenantID`, `EnvironmentID`, and `ObjectID`. These are immutable, canonical lowercase, non-zero UUIDs. [docs/workspace-provider.md:9-10]()
*   **Configuration**: An immutable database record defining the storage parameters for a workspace. It includes an `ID`, an `Adapter` identifier, and adapter-specific JSON `Parameters`. [docs/workspace-provider.md:11-12]()
*   **ConfigurationRecord**: Extends `Configuration` with an adapter-encoded private `Credential`, which is encrypted by Core. [docs/workspace-provider.md:13-14]()
*   **Attachment**: An adapter-issued JSON object (`Native`) bound to a reference, configuration ID, and attachment kind. It serves as internal ownership evidence. [docs/workspace-provider.md:15-16]()
*   **Binding**: A transient object carrying configuration and attachment details to a node resolver for local compute attachment. [docs/workspace-provider.md:17-18]()

### Adapter Roles and Operations

An adapter implementation (`Adapter` interface) has three mandatory roles:
1.  `Normalize(parameters, credential)`: Validates and canonicalizes parameters and encodes credentials without I/O. [docs/workspace-provider.md:21-22]()
2.  `Control(ConfigurationRecord)`: Constructs the control adapter within Core using decrypted credentials. [docs/workspace-provider.md:22-22]()
3.  `Resolver(Configuration)`: Constructs the node resolver from public configuration only. [docs/workspace-provider.md:22-23]()

Each control adapter must implement the following operations:
*   `Declaration()`: Describes the verified attachment, user xattr, and quota behavior. [docs/workspace-provider.md:29-29]()
*   `Check(ctx)`: Validates configuration and availability without creating an object. [docs/workspace-provider.md:30-30]()
*   `Create(ctx, reference, capacityMiB)`: Creates or converges on an owned object, enforcing capacity. [docs/workspace-provider.md:31-31]()
*   `Observe(ctx, reference)`: Returns an existing object's bound attachment. [docs/workspace-provider.md:32-32]()
*   `Delete(ctx, reference)`: Converges on terminal deletion of a verified owned object. [docs/workspace-provider.md:33-33]()

Each node attachment adapter implements:
*   `Resolve(ctx, binding)`: Validates native ownership and resolves the attachment for local compute. [docs/workspace-provider.md:34-34]()

#### Workspace Filesystem Adapter Flow
```mermaid
graph TD
    A["Core Service"] --> B{{"workspacefs.Adapter.Control()"}};
    B --> C["Control Adapter (in Core)"];
    C -- "Declaration()" --> D["Capability Validation"];
    C -- "Check(ctx)" --> E["Storage Backend"];
    C -- "Create(ctx, ref, cap)" --> E;
    C -- "Observe(ctx, ref)" --> E;
    C -- "Delete(ctx, ref)" --> E;

    A --> F{{"workspacefs.Adapter.Resolver()"}};
    F --> G["Node Resolver (on Node)"];
    G -- "Resolve(ctx, binding)" --> H["Local Compute Attachment"];

    subgraph "Core"
        A
        B
        C
        D
    end

    subgraph "Node"
        F
        G
        H
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [docs/workspace-provider.md:21-34]()

### Capability Validation

Adapters declare their capabilities, such as attachment kind (`host_directory`), `UserXAttr` support, and `CapacityQuota` enforcement. [docs/workspace-provider.md:40-41]()
*   **`UserXAttr`**: Indicates support for user extended attributes used during environment preparation. [docs/workspace-provider.md:40-41]()
*   **`CapacityQuota`**: Signifies that the adapter enforces storage limits (bytes and inodes) for each object created with a positive capacity. [docs/workspace-provider.md:42-43]()

Core validates these capabilities against the compute placement's requirements before allocating resources. [docs/workspace-provider.md:40-41]()

Sources: [docs/workspace-provider.md:39-43]()

## NFS/XFS Quota Mode

The `nfs` adapter is a specific implementation that uses Linux kernel NFS filesystems. It supports NFSv4.2 with `root_squash` enabled, requiring Core and nodes to use the same export and absolute mount paths. [docs/workspace-provider.md:59-60]()

### Configuration

The `nfs` adapter parameters include:
*   `root`: The canonical absolute mount path. [docs/workspace-provider.md:62-62]()
*   `namespace_id`: A non-zero canonical UUID. [docs/workspace-provider.md:62-62]()
*   `uid`: A non-zero valid host UID (e.g., 65532). [docs/workspace-provider.md:62-62]()
*   `quota`: (Optional) Configuration for quota mode. [docs/workspace-provider.md:62-62]()

The root directory must be owned by the specified `uid` with `0700` permissions, and contain a `.oac-storage-root` file with the namespace UUID. [docs/workspace-provider.md:62-63]()

### Quota Mode

When `quota` is configured, the NFS adapter enforces per-object storage limits using XFS project quotas on the NFS server's filesystem. [docs/workspace-provider.md:70-70]()

Quota mode parameters:
*   `endpoint`: `host:port` of the storage server's SSH service. [docs/workspace-provider.md:71-71]()
*   `user`: The restricted account for SSH. [docs/workspace-provider.md:71-71]()
*   `host_key`: The server's OpenSSH public host key in authorized-key format. [docs/workspace-provider.md:71-71]()
*   `ssh_private_key`: An unencrypted OpenSSH private key used as a credential. [docs/workspace-provider.md:72-72]()

The `Create` operation in quota mode calls a command on the storage server to claim an identifier, set project ID, and enforce byte and inode limits using `FS_IOC_FSSETXATTR`. [docs/workspace-provider.md:73-76]() This ensures that capacity limits are authoritative upon successful creation. [docs/workspace-provider.md:78-78]()

#### NFS Quota Mode Interaction
```mermaid
sequenceDiagram
    participant C as "Core Service"
    participant NA as "NFS Adapter (Control)"
    participant SS as "Storage Server (SSH)"
    participant XFS as "XFS Filesystem"

    C->>NA: Create(reference, capacityMiB)
    NA->>SS: SSH Command (set_quota, ref, cap, inodes)
    SS->>SS: Acquire Lock
    SS->>XFS: Verify object path, device, identity
    SS->>SS: Allocate Project ID from local SQLite log
    SS->>XFS: FS_IOC_FSSETXATTR (set project ID, inherit flag)
    SS->>XFS: Set byte and inode hard limits
    XFS-->>SS: Limits applied
    SS-->>SS: Release Lock
    SS-->>NA: Success/Error
    NA-->>C: Success/Error (capacity enforced)

    Note over C,XFS: Quota limits are stored in XFS filesystem metadata.
    Note over C,XFS: `Resolve` does not re-verify quotas, relying on XFS.
```
Sources: [docs/workspace-provider.md:70-78]()

## Independent Workspace Storage Configuration

Independent workspace storage allows administrators to configure dedicated storage for agent workspaces, separate from the compute nodes. This is managed via the Web console under **Settings → Workspace storage**. [docs/configuration.md:103-103]()

### Configuration Steps

1.  **Prepare NFS Filesystem**: For `microsandbox` with independent workspace storage, an NFS filesystem must be prepared with appropriate service accounts. [docs/getting-started/install.md:99-99]()
2.  **Configure in Web Console**: Navigate to **Settings → Sandbox and scheduling**, select **Own machines** and **microsandbox**. [docs/getting-started/install.md:99-99]()
3.  **Add Linux Nodes**: Add Linux nodes from the **Nodes** page. [docs/getting-started/install.md:99-99]()

### Tenant Capacity Policy

Core supports a tenant capacity policy that limits the total admitted capacity for all unconfirmed-deleted workspaces belonging to a tenant, across all configurations. [docs/workspace-provider.md:48-49]()
*   Workspaces in creation, failed, unconfirmed, or deletion states count towards the tenant's committed capacity until the adapter confirms deletion. [docs/workspace-provider.md:49-49]()
*   Workspaces without admitted capacity are treated as unbounded, blocking further admissions for that tenant until deleted. [docs/workspace-provider.md:49-50]()
*   Requests that exceed the policy fail before any storage or compute resources are allocated. [docs/workspace-provider.md:50-50]()
*   Existing bindings are never re-admitted, and lowering the policy does not evict objects. [docs/workspace-provider.md:50-50]()

### Backup Considerations

When backing up an OpenAgentCore installation, independent workspace storage must be included. This involves:
*   Backing up the entire root directory of each independent workspace namespace, including `.oac-storage-root`, object identities, staging, live data, trash, and deletion markers. [docs/getting-started/operations.md:134-135]()
*   For quota mode namespaces, a block-level copy of the entire XFS filesystem hosting the export is required to maintain consistency of project IDs, quota limits, inode identities, filesystem UUIDs, and the `oac-workspace-quota` logbook. File-level copies (e.g., `tar`, `rsync`) will lose this information. [docs/getting-started/operations.md:136-137]()

Sources:
*   [docs/configuration.md:103-103]()
*   [docs/getting-started/install.md:99-99]()
*   [docs/workspace-provider.md:48-50]()
*   [docs/getting-started/operations.md:134-137]()

---

# Page: Runtime Daemon and Harnesses (apps/daemon)

# Runtime Daemon and Harnesses (apps/daemon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/claudesdk/cancellation_test.go](apps/daemon/internal/agent/claudesdk/cancellation_test.go)
- [apps/daemon/internal/agent/harness.go](apps/daemon/internal/agent/harness.go)
- [apps/daemon/internal/agent/registry_test.go](apps/daemon/internal/agent/registry_test.go)
- [apps/daemon/internal/cli/connect_suspend_test.go](apps/daemon/internal/cli/connect_suspend_test.go)
- [apps/daemon/internal/dispatch/cancellation.go](apps/daemon/internal/dispatch/cancellation.go)
- [apps/daemon/internal/dispatch/cancellation_test.go](apps/daemon/internal/dispatch/cancellation_test.go)
- [apps/daemon/internal/dispatch/executor.go](apps/daemon/internal/dispatch/executor.go)
- [apps/daemon/internal/dispatch/executor_test.go](apps/daemon/internal/dispatch/executor_test.go)
- [apps/daemon/internal/dispatch/preparation_test.go](apps/daemon/internal/dispatch/preparation_test.go)
- [apps/daemon/internal/dispatch/router_test.go](apps/daemon/internal/dispatch/router_test.go)
- [apps/daemon/internal/dispatch/shutdown.go](apps/daemon/internal/dispatch/shutdown.go)
- [apps/daemon/internal/dispatch/suspend.go](apps/daemon/internal/dispatch/suspend.go)
- [apps/daemon/internal/dispatch/suspend_test.go](apps/daemon/internal/dispatch/suspend_test.go)
- [contracts/agents-api/harness-onboarding.md](contracts/agents-api/harness-onboarding.md)
- [contracts/agents-api/zh/harness-onboarding.md](contracts/agents-api/zh/harness-onboarding.md)
- [docs/runtime-protocol.md](docs/runtime-protocol.md)
- [docs/zh/runtime-protocol.md](docs/zh/runtime-protocol.md)
- [internal/agentdaemon/proto/envelope_test.go](internal/agentdaemon/proto/envelope_test.go)
- [internal/agentdaemon/proto/suspend.go](internal/agentdaemon/proto/suspend.go)
- [internal/agentdaemon/proto/version.go](internal/agentdaemon/proto/version.go)

</details>



The `apps/daemon` component is the OpenAgentCore Runtime daemon, responsible for executing agent turns within environments. It acts as an intermediary between the Core service and various native agent engines, known as Harnesses. This page provides a high-level overview of the daemon's architecture, its communication protocol with Core, and the pluggable nature of its Harness adapters.

The Runtime daemon manages the lifecycle of executors and turns, handles communication with native SDKs, and ensures proper resource management, including workspace files and cancellation. It is designed to be robust, supporting features like suspend-resume quiescence and graceful shutdown.

## 4.1. Core-Runtime Protocol

The Core-Runtime protocol defines the communication contract between the Core service and the Runtime daemon. This protocol is critical for orchestrating agent execution and managing the lifecycle of turns and environments. It uses ordered JSON envelopes for message exchange, ensuring that both Core and the Runtime daemon are always in sync regarding the state of operations.

The wire types, limits, and validators for this protocol are centrally defined in [`internal/agentdaemon/proto`](internal/agentdaemon/proto)(). This ensures consistency and prevents schema mismatches between the Core's gateway and the Runtime's dispatcher.

### Protocol Ownership and Connection

Core maintains ownership of durable session, turn, input, and environment records, as well as scheduling and reconciliation. The Runtime daemon, on the other hand, owns native executors, active turns, transfer state, and cleanup until settlement. A Sandbox Provider is responsible for placement and the surrounding compute resources [docs/runtime-protocol.md:10-12]().

The connection process involves obtaining a daemon credential, bootstrapping the connection via `POST /api/v1/agent-daemon/bootstrap`, and then establishing a WebSocket connection to `/api/v1/agent-daemon/ws` [docs/runtime-protocol.md:14-17](). Heartbeats are sent to declare supported agent kinds and their capabilities [docs/runtime-protocol.md:18-19]().

The wire version, defined in [`internal/agentdaemon/proto/version.go:5-5`](internal/agentdaemon/proto/version.go:5-5)(`proto.Version`), must exactly match between Core and the Runtime daemon; any mismatch results in an `incompatible_version` error [docs/runtime-protocol.md:21-23]().

### Capability Declarations

Harnesses declare their capabilities using `AgentKindCapabilities` defined in [`internal/agentdaemon/proto/inbound.go`](internal/agentdaemon/proto/inbound.go) [docs/runtime-protocol.md:26-27](). These declarations specify what operations a particular Runtime and Harness combination can support. Each field in `AgentKindCapabilities` is a `CapabilitySupport`, indicating whether a feature is supported or unsupported [docs/runtime-protocol.md:27-28](). Core uses these declarations, along with the Harness's engine profile, to admit public features [docs/runtime-protocol.md:36-37]().

For details, see [Core-Runtime Protocol](#4.1).

Sources:
- [contracts/agents-api/harness-onboarding.md:5-6]()
- [docs/runtime-protocol.md:5-56]()
- [docs/zh/runtime-protocol.md:7-55]()
- [internal/agentdaemon/proto/version.go:5-5]()
- [internal/agentdaemon/proto/envelope_test.go:85-109]()

## 4.2. Dispatch Router and Executor Lifecycle

The `dispatch.Router` in `apps/daemon/internal/dispatch` is central to managing the execution of turns and the lifecycle of executors. It handles incoming requests from Core, dispatches them to the appropriate Harness adapters, and manages the state of active and idle executors.

### Executor Lifecycle

An `executorState` object tracks the capabilities, ID, session ID, environment ID, and native `agent.Executor` instance for a given session [apps/daemon/internal/dispatch/executor.go:18-35](). The Router manages the creation, reuse, and eventual closing of these executors. Executors can be prepared for execution, and their configuration is fingerprinted to ensure consistency and enable reuse [apps/daemon/internal/dispatch/executor.go:37-42]().

The Router maintains a pool of executors and handles admission control, ensuring that capacity limits are respected [apps/daemon/internal/dispatch/executor.go:93-141](). It also manages idle leases for executors, allowing them to be retained for a period before being closed to save resources [apps/daemon/internal/dispatch/executor.go:133-136]().

### Turn State and Cancellation

Each turn represents a single execution attempt within an executor. The Router tracks the state of active turns and supports cancellation. When a turn is cancelled, the corresponding native `agent.Turn` is instructed to cancel, and the outcome is settled without necessarily closing the entire executor [apps/daemon/internal/dispatch/executor_test.go:156-170]().

### Suspend-Resume Quiescence

The Runtime daemon supports quiescence, a mechanism to temporarily suspend operations and retain settled idle executors for later resumption. The `Quiesce` method in the `dispatch.Router` serializes against admission, drains admitted output and receipts, and retains idle executors. It rejects any unsettled work, ensuring a clean state for suspension [apps/daemon/internal/dispatch/suspend.go:15-19]().

During quiescence, idle timers for executors are stopped [apps/daemon/internal/dispatch/suspend.go:59-60](). The `Resume` method then re-opens admission and reactivates the idle executors, restarting their idle timers [apps/daemon/internal/dispatch/suspend.go:81-96](). This allows for efficient resource management and the ability to pause and resume environments.

### Shutdown

The `Shutdown` method in the `dispatch.Router` gracefully stops admission of new requests and waits for all owned cleanup to complete. It cancels active sessions and closes idle executors, ensuring that all resources are properly released [apps/daemon/internal/dispatch/shutdown.go:14-49]().

For details, see [Dispatch Router and Executor Lifecycle](#4.2).

Sources:
- [apps/daemon/internal/dispatch/shutdown.go:14-49]()
- [apps/daemon/internal/dispatch/suspend_test.go:49-81]()
- [apps/daemon/internal/dispatch/suspend_test.go:125-171]()
- [apps/daemon/internal/dispatch/suspend.go:15-19]()
- [apps/daemon/internal/dispatch/suspend.go:81-96]()
- [apps/daemon/internal/dispatch/executor.go:18-35]()
- [apps/daemon/internal/dispatch/executor.go:37-42]()
- [apps/daemon/internal/dispatch/executor.go:93-141]()
- [apps/daemon/internal/dispatch/executor_test.go:156-170]()

## 4.3. Harness Adapters

A **Harness** is a native agent engine (e.g., Codex, Claude Code, MiniMax Code) that runs the model and tool loop. A **Harness adapter** translates the Runtime's Executor and Turn contract into that engine's SDK or protocol [contracts/agents-api/harness-onboarding.md:5-6](). The Runtime daemon supports pluggable Harness adapters, allowing it to integrate with various AI model providers.

### Harness Architecture

The architecture separates concerns: Core handles the public API, authority, and durable state; the Runtime daemon manages authenticated connections, shared capability preparation, and the common Executor and Turn lifecycle; and the Adapter handles native configuration, API calls, and event translation [contracts/agents-api/harness-onboarding.md:27-33]().

```mermaid
graph TD
    Core["Core (services/core)"] -->|Common Runtime Protocol| Runtime["Runtime (apps/daemon/internal/dispatch)"]
    Runtime -->|Harness Adapter Package| Adapter["Adapter (apps/daemon/internal/agent/<kind>)"]
    Adapter -->|Native SDK, Process, or Connection| Harness["Harness (Native SDK or Executable)"]

    subgraph "OpenAgentCore System"
        Core
        Runtime
        Adapter
        Harness
    end

    style Core fill:#fff,stroke:#333,stroke-width:2px
    style Runtime fill:#fff,stroke:#333,stroke-width:2px
    style Adapter fill:#fff,stroke:#333,stroke-width:2px
    style Harness fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Core-Runtime-Harness Ownership Flow**
Sources:
- [contracts/agents-api/harness-onboarding.md:15-24]()

### Adapter Implementation

Implementing a new Harness adapter involves several steps:
1.  **Pin the native source:** Record the upstream package version and source revision.
2.  **Implement the adapter:** Create an `ExecutorFactory`, an `Executor`, and a `Turn` within `apps/daemon/internal/agent/<kind>` [contracts/agents-api/harness-onboarding.md:40-42]().
3.  **Declare the kind:** Add the adapter's declaration to the Runtime's static list in `apps/daemon/internal/cli/agent_discovery.go` [contracts/agents-api/harness-onboarding.md:43-43]().
4.  **Add service profile and catalog entry:** Integrate the engine into Core's service profile catalog.
5.  **Package native prerequisites:** Add a Runtime image and optionally participate in the native installer.
6.  **Enable and select the engine:** Use the `OAC_HARNESSES` setting and Harness selection mechanisms.
7.  **Qualify the adapter:** Verify its capabilities and record the results.

The required interfaces for an adapter include `ExecutorFactory`, `Executor`, `Turn` (including `DurableSteerer`), and `TurnSettlement` [contracts/agents-api/harness-onboarding.md:61-62](). These interfaces ensure that each adapter adheres to the common Runtime contract while allowing for native implementations.

```mermaid
graph TD
    subgraph "Runtime Daemon (apps/daemon)"
        Router["dispatch.Router"]
        Registry["agent.Registry"]
    end

    subgraph "Harness Adapter (apps/daemon/internal/agent/<kind>)"
        ExecutorFactory["agent.ExecutorFactory"]
        Executor["agent.Executor"]
        Turn["agent.Turn"]
        DurableSteerer["agent.DurableSteerer"]
        TurnSettlement["agent.TurnSettlement"]
    end

    Router -->|Resolves| Registry
    Registry -->|Provides| ExecutorFactory
    ExecutorFactory -->|Creates| Executor
    Executor -->|Starts| Turn
    Turn --> DurableSteerer
    Turn --> TurnSettlement

    style Router fill:#fff,stroke:#333,stroke-width:2px
    style Registry fill:#fff,stroke:#333,stroke-width:2px
    style ExecutorFactory fill:#fff,stroke:#333,stroke-width:2px
    style Executor fill:#fff,stroke:#333,stroke-width:2px
    style Turn fill:#fff,stroke:#333,stroke-width:2px
    style DurableSteerer fill:#fff,stroke:#333,stroke-width:2px
    style TurnSettlement fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Harness Adapter Interface Relationships**
Sources:
- [contracts/agents-api/harness-onboarding.md:40-47]()
- [contracts/agents-api/harness-onboarding.md:61-62]()
- [apps/daemon/internal/agent/harness.go]()

For details, see [Harness Adapters](#4.3).

Sources:
- [contracts/agents-api/harness-onboarding.md:5-6]()
- [contracts/agents-api/harness-onboarding.md:15-24]()
- [contracts/agents-api/harness-onboarding.md:27-33]()
- [contracts/agents-api/harness-onboarding.md:40-47]()
- [contracts/agents-api/harness-onboarding.md:61-62]()

---

# Page: Core-Runtime Protocol

# Core-Runtime Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/codex/execution_controls_test.go](apps/daemon/internal/agent/codex/execution_controls_test.go)
- [apps/daemon/internal/agent/codex/mcp_http.go](apps/daemon/internal/agent/codex/mcp_http.go)
- [apps/daemon/internal/agent/codex/mcp_http_test.go](apps/daemon/internal/agent/codex/mcp_http_test.go)
- [apps/daemon/internal/agent/codex/model_verbosity.go](apps/daemon/internal/agent/codex/model_verbosity.go)
- [apps/daemon/internal/agent/codex/options.go](apps/daemon/internal/agent/codex/options.go)
- [apps/daemon/internal/agent/codex/options_test.go](apps/daemon/internal/agent/codex/options_test.go)
- [apps/daemon/internal/agent/codex/recovery.go](apps/daemon/internal/agent/codex/recovery.go)
- [apps/daemon/internal/agent/codex/recovery_test.go](apps/daemon/internal/agent/codex/recovery_test.go)
- [apps/daemon/internal/agent/codex/session_plan.go](apps/daemon/internal/agent/codex/session_plan.go)
- [apps/daemon/internal/agent/codex/subagent_profile.go](apps/daemon/internal/agent/codex/subagent_profile.go)
- [apps/daemon/internal/agent/mcode/options_test.go](apps/daemon/internal/agent/mcode/options_test.go)
- [apps/daemon/internal/agent/mcode/session.go](apps/daemon/internal/agent/mcode/session.go)
- [apps/daemon/internal/cli/connect_suspend_test.go](apps/daemon/internal/cli/connect_suspend_test.go)
- [apps/daemon/internal/dispatch/capability_admission_test.go](apps/daemon/internal/dispatch/capability_admission_test.go)
- [apps/daemon/internal/dispatch/executor.go](apps/daemon/internal/dispatch/executor.go)
- [apps/daemon/internal/dispatch/executor_test.go](apps/daemon/internal/dispatch/executor_test.go)
- [apps/daemon/internal/dispatch/export_test.go](apps/daemon/internal/dispatch/export_test.go)
- [apps/daemon/internal/dispatch/prepared_handoff.go](apps/daemon/internal/dispatch/prepared_handoff.go)
- [apps/daemon/internal/dispatch/shutdown.go](apps/daemon/internal/dispatch/shutdown.go)
- [apps/daemon/internal/dispatch/suspend.go](apps/daemon/internal/dispatch/suspend.go)
- [apps/daemon/internal/dispatch/suspend_test.go](apps/daemon/internal/dispatch/suspend_test.go)
- [contracts/agents-api/harness-onboarding.md](contracts/agents-api/harness-onboarding.md)
- [contracts/agents-api/zh/harness-onboarding.md](contracts/agents-api/zh/harness-onboarding.md)
- [docs/runtime-protocol.md](docs/runtime-protocol.md)
- [docs/zh/runtime-protocol.md](docs/zh/runtime-protocol.md)
- [internal/agentdaemon/proto/envelope_test.go](internal/agentdaemon/proto/envelope_test.go)
- [internal/agentdaemon/proto/outbound.go](internal/agentdaemon/proto/outbound.go)
- [internal/agentdaemon/proto/suspend.go](internal/agentdaemon/proto/suspend.go)
- [internal/agentdaemon/proto/version.go](internal/agentdaemon/proto/version.go)

</details>



## Purpose and Scope

The Core-Runtime Protocol defines the communication contract and lifecycle interactions between the `Core` orchestration daemon and the `Runtime` daemon. It operates after the Runtime daemon obtains its machine credential and establishes a connection, serving as the foundation for managing agent execution lifecycles, capability negotiation, message envelopes, prepare/start/cancel flows, and suspend-resume quiescence of resources.

This leaf-level protocol package is central to the deployment and operational behavior of OpenAgentCore, ensuring a consistent and secure orchestration layer that abstracts heterogeneous native agent harnesses and sandbox providers.

## 1. Protocol Ownership and Architectural Overview

- **Core** owns the persistent Session, Turn, input, and Environment records. It is responsible for scheduling, reconciliation, and acting as the source of truth for execution configuration states.

- **Runtime** owns authenticated connections, native Executors, active Turns, operational transfer states, and cleanup until settlement.

- **Sandbox Provider** owns resource placement and provisioning of execution sandboxes.

- **Harness adapter packages** implement native SDK bindings or executables, transforming the Runtime's Executor and Turn lifecycle contracts into native agent engine operations.

This layered architecture is summarized as:

```text
Core: Session, Turn, immutable configuration, durable events
                         |
              common Runtime protocol
                         |
Runtime: Executor preparation, reuse, idle expiry, recovery
                         |
               Harness adapter package
                         |
          native SDK, process or connection
```

Sources:  
[`contracts/agents-api/harness-onboarding.md:14-26`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/contracts/agents-api/harness-onboarding.md#L14-L26)  
[`docs/runtime-protocol.md:9-11`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md#L9-L11)

---

## 2. Connection and Version Negotiation Flow

### Connection Setup

1. The Runtime daemon obtains a machine credential and device ID to authenticate with Core.

2. Runtime calls the bootstrap endpoint at `POST /api/v1/agent-daemon/bootstrap` with the credential and device ID to receive a WebSocket connection URL.

3. Runtime establishes a WebSocket connection at `/api/v1/agent-daemon/ws` using query parameters `device_id` and protocol version `version`. The Bearer token used for authentication must not appear in URLs or logs.

4. Immediately after connecting, the Runtime sends a heartbeat message on the wire. It continues to send heartbeats at intervals specified by the bootstrap response.

### Version Compatibility

- The protocol version is defined by a semver string `proto.Version` in the `internal/agentdaemon/proto/version.go` package (currently `"0.16.0"`).

- Core only accepts exact version matches; patch, minor, or major version drifts are not tolerated.

- If the versions mismatch, Core rejects the connection pre-dispatch with HTTP 426 `incompatible_version`, and the Runtime daemon treats this as a terminal state and stops reconnect attempts.

### Heartbeat and Capability Advertisement

- Each heartbeat declares the `supported_agent_kinds` and their availability, alongside detailed capability declarations (`AgentKindCapabilities`).

- Capabilities are explicit booleans for every field defined; omitting or invalid values cause connection closure.

- The initial heartbeat carries unknown capabilities; the absence of a kind signals it is not advertised.

- Heartbeats **do not** substitute for execution progress or confirm delivery receipts; they purely signify connection liveness.

Sources:  
[`docs/runtime-protocol.md:13-24`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md#L13-L24)  
[`internal/agentdaemon/proto/version.go:3-11`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/internal/agentdaemon/proto/version.go#L3-L11)

---

## 3. Wire Envelopes and Identity Model

Communication between Core and Runtime uses JSON-encoded `Envelope`s defined in the `internal/agentdaemon/proto/envelope.go` package:

- Each envelope contains:

  - `type`: the message type (e.g., `runtime_prepare`, `execution_start`, `prompt_cancel`).
  
  - `id`: an identifier scoped to the type.
  
  - `payload`: type-specific data structure.
  
  - Optional W3C `trace` context for diagnostic traceability.

- Envelopes define various identities essential for routing:

  | Identity            | Scope and Meaning                                                  |
  |---------------------|-------------------------------------------------------------------|
  | Device ID           | Authenticated Runtime connection ownership                        |
  | Session ID          | Core-owned session configuration and workspace binding           |
  | Environment ID      | Core-owned execution environment                                  |
  | Executor ID         | Runtime-owned native resources, stable across turns               |
  | Preparation Request ID | Identify preparation requests and responses                      |
  | Admission Handle    | Runtime-generated admission handles, connection-scoped           |
  | Run ID              | One execution attempt, used in output, cancellation, input frames |
  | Delivery ID/Input ID| Identify resolution attempts or inputs                            |
  | Transfer ID/Suspension ID | Fence connection-local or persisted suspension attempts      |

- Cancellation and function-result confirmations use a Run ID and match delivery IDs; missing mandatory associations break admission semantics.

Sources:  
[`docs/runtime-protocol.md:78-94`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md#L78-L94)

---

## 4. Capability Negotiation and Admission

### Capabilities Model

- `AgentKindCapabilities` struct fully declares the Runtime and Harness's combined supported operations.

- Every capability field is boolean and mandatory (no zero-values allowed).

- The Core runtime cross-checks the declared capabilities with the Harness engine profile for admission.

- Missing capabilities are interpreted as unsupported; no implicit defaults or fallback.

### Key Capability Fields and Their Admission Context

| Capability Name               | Required When                                            |
|------------------------------|----------------------------------------------------------|
| `streaming`, `steering`      | Always when harness `available == true`                  |
| `durable_turns`, `durable_input_receipts` | For durable execution features                     |
| `environment_none`            | When the environment type is `"none"`                    |
| `local_environment`           | `openai_hosted` or `self_hosted` environments            |
| `workspace_read_preparation` | For read-only preparation of idle Files directories       |
| `native_session_recovery`    | When restoring native sessions absent in Core's record   |
| `retained_native_history`    | For external workspace bindings requiring state persistence |
| `web_search_control`, `text_verbosity` | As declared by Harness engine profile                 |
| `structured_output`, `message_items` | When the Agent requests JSON schema output                |
| `subagent_observations/control` | Dependent on multi-agent feature support                   |
| `tool_search`, `function_tools` | When Agent enables or disables certain tool behaviors    |
| `message_images`, `function_result_images` | For image carrying messages or function results          |
| `mcp_http_tools` and related fields | When Agent declares HTTP MCP server tools                      |

- Core restricts admission to the intersection of declared Runtime capabilities and Harness profile.

- The `usage` and `resume` capabilities have no admission restrictions.

- Capability checks are performed during device selection and turn assignment.

Sources:  
[`docs/runtime-protocol.md:25-57`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md#L25-L57)

---

## 5. Execution Preparation and Start Flows

### Prepare

- Core sends `runtime_prepare` request with `ExecutionPreparePayload`, including immutable session configuration and capabilities enabled.

- Runtime validates:

  - SessionID is non-empty.
  
  - RunID is empty (no run started yet).
  
  - Input slice is empty.
  
  - AgentStateKey matches `"agents-api-"+SessionID`.

- Runtime uses an internal `Registry` to resolve a native `ExecutorFactory` for the requested `AgentKind`.

- Configuration is passed through the local workspace configuration (`localWorkspace.Configure`), ensuring environment binding compatibility.

- Validation rejects unsupported configurations or function tool declarations if not capable.

- A fingerprint is computed for the configuration payload (excluding mutable runtime fields like RunID) to detect identical requests and enable reuse.

- If a preparation is already active with a matching fingerprint, Core replies with cached preparation info.

- Runtime enforces limits on preparation concurrency, active executor instances, and conflicts in state keys across sessions.

- Either reuses an existing executor owner or creates a new one; preparation tracks lifecycle state through `preparationState` that includes timers and cancellation contexts.

- Preparation response published as `PreparationStatusPayload`, indicating states `preparing`, `ready`, or reuse.

### Start

- After preparation, Core sends `runtime_start` with details to start a Turn.

- Runtime creates a Turn object from the Executor and manages output channels and cancellation tokens.

- Turn lifecycle is managed through a structured set of callbacks and status updates.

Sources:  
[`apps/daemon/internal/dispatch/executor.go:45-168`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/executor.go#L45-L168)  
[`contracts/agents-api/harness-onboarding.md:61-68`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/contracts/agents-api/harness-onboarding.md#L61-L68)

---

## 6. Cancellation and Cleanup

- Cancellation requests target a specific Run ID with a cancellation delivery ID.

- Runtime confirms cancellation and awaits settlement of the Turn via its native adapter `Turn` interface.

- Upon cancellation or normal Turn completion, native resources may be marked for reuse or invalidation depending on adapter response.

- Cleanup coordinates handoff of settled Turn results to durable state and resource cleanup.

Sources:  
[`contracts/agents-api/harness-onboarding.md:66-67`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/contracts/agents-api/harness-onboarding.md#L66-L67)  
[`apps/daemon/internal/dispatch/prepared_handoff.go:44-214`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/prepared_handoff.go#L44-L214)

---

## 7. Suspend and Resume Protocol (Quiescence)

The protocol provides explicit methods for suspending and resuming the Runtime to achieve quiescence for an Environment.

### Suspend (Quiesce)

- The Core requests suspension with an `EnvironmentSuspendPayload` containing `EnvironmentID` and `SuspendID`.

- Runtime enforces:

  - No active Sessions or outstanding preparations in the target environment.
  
  - No workspace read/write/export operations are active.
  
  - Executors are idle (no preparing, no active run/execution).

- The suspension locks admission, stops timers, increments idle leases to fence callbacks, and holds Executors alive without starting new Turns.

- If any unsettled work exists, suspension is rejected with `ErrRouterBusy`.

### Resume

- Resume requires the exact same `EnvironmentSuspendPayload` and an authenticated sender that matches the suspension identity.

- Upon resume, admission is reopened, the sender is reset, and idle Executors' timers are restarted.

- Any resume request with mismatched suspend identity or missing sender is rejected.

### Idle Executor Retention

- Executors can be retained across suspension if idle, allowing faster warm starts on resume.

- Idle leases fence callbacks so that old timers or events cannot interfere after resumed.

Sources:  
[`apps/daemon/internal/dispatch/suspend.go:19-98`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/suspend.go#L19-L98)  
[`apps/daemon/internal/dispatch/suspend_test.go:49-182`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/suspend_test.go#L49-L182)

---

## 8. Shutdown Handling and Cleanup

- On shutdown, the Runtime router stops admitting new requests, cancels existing sessions, and waits for cleanup.

- Cleanup includes releasing prepared resources, waiting for cancellation acknowledgments, and closing idle Executors after ensuring all Turns are settled.

- The shutdown process is idempotent and allows retrying failed cleanup while respecting client timeouts without abandoning outstanding work.

Sources:  
[`apps/daemon/internal/dispatch/shutdown.go:14-112`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/shutdown.go#L14-L112)

---

## 9. Component and Data Flow Diagram: Core-Runtime Families and Code Entities

```mermaid
graph TD
  Core["Core (services/core)"]
  Runtime["Runtime Daemon (apps/daemon)"]
  RuntimeGateway["Runtime Gateway (services/core/internal/runtimegateway)"]
  Dispatcher["Dispatcher (apps/daemon/internal/dispatch)"]
  ProtoPkg["Proto Package (internal/agentdaemon/proto)"]
  HarnessAdapter["Harness Adapter (apps/daemon/internal/agent)"]
  HarnessSDK["Harness Native SDK/Executable"]

  Core -->|Issues credentials/API requests| RuntimeGateway
  RuntimeGateway -->|Manages WS & connection v0.16.0| Runtime
  Runtime -->|Uses Proto Envelope and version types| ProtoPkg
  Runtime -->|Dispatches lifecycle handlers| Dispatcher
  Dispatcher -->|Lifecycle management: prepare/start/cancel/suspend/resume| HarnessAdapter
  HarnessAdapter -->|Native SDK calls/events| HarnessSDK

  subgraph Core Layer
    Core
    RuntimeGateway
  end

  subgraph Runtime Layer
    Runtime
    Dispatcher
  end

  subgraph Adapters
    HarnessAdapter
    HarnessSDK
  end
```

Sources:  
[`docs/runtime-protocol.md:5-19`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md#L5-L19)  
[`internal/agentdaemon/proto`](https://github.com/MiniMax-AI/OpenAgentCore/tree/main/internal/agentdaemon/proto)  
[`apps/daemon/internal/dispatch`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/executor.go)  
[`contracts/agents-api/harness-onboarding.md`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/contracts/agents-api/harness-onboarding.md)

---

## 10. Code Entity to Natural Language Mapping Diagram: Envelope Lifecycle and Message Families

```mermaid
sequenceDiagram
  participant Core
  participant Runtime
  participant Dispatcher
  participant Executor
  participant HarnessAdapter

  Core->>Runtime: POST /api/v1/agent-daemon/bootstrap (credential)
  Runtime->>Core: Returns WebSocket URL and heartbeat interval
  Runtime->>Core: Connect WS with device_id, proto.Version
  Runtime->>Core: Send Heartbeat {supported_agent_kinds + capabilities}
  Core->>Runtime: runtime_prepare (Envelope)
  Runtime->>Dispatcher: handleExecutorPrepare(env, ExecutionPreparePayload)
  Dispatcher->>Executor: Prepare Executor or reuse existing
  Executor-->>Dispatcher: PreparationStatusPayload (ready)
  Dispatcher->>Core: runtime_prepare_result (Envelope with status)
  Core->>Runtime: runtime_start (Envelope with RunID and input)
  Dispatcher->>Executor: Executor.StartTurn(id, input)
  Executor-->>Dispatcher: Turn
  Dispatcher-->>Core: output frames, delta, done
  Core->>Runtime: prompt_cancel (Envelope)
  Dispatcher->>Executor.Turn: Cancel()
  Executor.Turn-->>Dispatcher: CancellationReceipt
  Core->>Runtime: execution_release (Envelope)
  Dispatcher->>Executor: Release or invalidate Executor

  Core->>Runtime: environment_suspend (Quiesce)
  Runtime->>Dispatcher: Quiesce checks for idle state
  Runtime->>Core: Ack or ErrRouterBusy
  Core->>Runtime: environment_resume (Resume)
  Runtime->>Dispatcher: Resume admission and restart idle timers

```

Sources:  
[`apps/daemon/internal/dispatch/executor.go`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/executor.go)  
[`apps/daemon/internal/dispatch/prepared_handoff.go`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/prepared_handoff.go)  
[`apps/daemon/internal/dispatch/suspend.go`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/apps/daemon/internal/dispatch/suspend.go)  
[`docs/runtime-protocol.md`](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/docs/runtime-protocol.md)

---

## Summary

The Core-Runtime protocol defines the full execution lifecycle orchestration messages, capability negotiation framework, native adapter lifecycle, and suspend-resume quiescence system between Core and Runtime daemons. It ensures:

- Strong version compatibility and safe upgrade semantics.

- Explicit capabilities and admission control.

- Detailed lifecycle management of Executors and Turns through prepare/start/cancel/release patterns.

- Support for environment quiescence for maintenance or shutdown via suspend-resume flows.

This protocol is implemented through shared protobuf packages under `internal/agentdaemon/proto`, cooperation between services/core runtime gateway, and the daemon's internal dispatch and agent adapter packages, providing a robust, extensible runtime orchestration foundation.

---

# References

- [Harness onboarding contract](contracts/agents-api/harness-onboarding.md)  
- [Core-Runtime Protocol documentation](docs/runtime-protocol.md)  
- [`internal/agentdaemon/proto/version.go`](internal/agentdaemon/proto/version.go)  
- [`apps/daemon/internal/dispatch/executor.go`](apps/daemon/internal/dispatch/executor.go)  
- [`apps/daemon/internal/dispatch/prepared_handoff.go`](apps/daemon/internal/dispatch/prepared_handoff.go)  
- [`apps/daemon/internal/dispatch/suspend.go`](apps/daemon/internal/dispatch/suspend.go)  
- [`apps/daemon/internal/dispatch/shutdown.go`](apps/daemon/internal/dispatch/shutdown.go)  

Sources:  
See links above from all cited source code files.

---

# Page: Dispatch Router and Executor Lifecycle

# Dispatch Router and Executor Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/claudesdk/cancellation_test.go](apps/daemon/internal/agent/claudesdk/cancellation_test.go)
- [apps/daemon/internal/agent/claudesdk/commands_session_test.go](apps/daemon/internal/agent/claudesdk/commands_session_test.go)
- [apps/daemon/internal/agent/claudesdk/declaration_test.go](apps/daemon/internal/agent/claudesdk/declaration_test.go)
- [apps/daemon/internal/agent/claudesdk/session.go](apps/daemon/internal/agent/claudesdk/session.go)
- [apps/daemon/internal/agent/claudesdk/workspace_live_linux_test.go](apps/daemon/internal/agent/claudesdk/workspace_live_linux_test.go)
- [apps/daemon/internal/agent/codex/mcp_http_preflight_test.go](apps/daemon/internal/agent/codex/mcp_http_preflight_test.go)
- [apps/daemon/internal/agent/codex/mcp_required_test.go](apps/daemon/internal/agent/codex/mcp_required_test.go)
- [apps/daemon/internal/agent/codex/prepared.go](apps/daemon/internal/agent/codex/prepared.go)
- [apps/daemon/internal/agent/harness.go](apps/daemon/internal/agent/harness.go)
- [apps/daemon/internal/agent/mcode/environment_mcp_test.go](apps/daemon/internal/agent/mcode/environment_mcp_test.go)
- [apps/daemon/internal/agent/mcode/executor_test.go](apps/daemon/internal/agent/mcode/executor_test.go)
- [apps/daemon/internal/agent/registry_test.go](apps/daemon/internal/agent/registry_test.go)
- [apps/daemon/internal/dispatch/cancellation.go](apps/daemon/internal/dispatch/cancellation.go)
- [apps/daemon/internal/dispatch/cancellation_test.go](apps/daemon/internal/dispatch/cancellation_test.go)
- [apps/daemon/internal/dispatch/local_directory_test.go](apps/daemon/internal/dispatch/local_directory_test.go)
- [apps/daemon/internal/dispatch/preparation_test.go](apps/daemon/internal/dispatch/preparation_test.go)
- [apps/daemon/internal/dispatch/router_test.go](apps/daemon/internal/dispatch/router_test.go)
- [apps/daemon/internal/localworkspace/native_files.go](apps/daemon/internal/localworkspace/native_files.go)
- [apps/daemon/internal/localworkspace/native_write_error_unix.go](apps/daemon/internal/localworkspace/native_write_error_unix.go)
- [apps/daemon/internal/localworkspace/native_write_error_unix_test.go](apps/daemon/internal/localworkspace/native_write_error_unix_test.go)
- [apps/daemon/internal/localworkspace/native_write_error_windows.go](apps/daemon/internal/localworkspace/native_write_error_windows.go)
- [apps/daemon/internal/localworkspace/native_write_error_windows_test.go](apps/daemon/internal/localworkspace/native_write_error_windows_test.go)
- [services/core/tests/integration/environment_file_write_semantics_public_test.go](services/core/tests/integration/environment_file_write_semantics_public_test.go)

</details>



This section 4.2 delves into the critical runtime components of OpenAgentCore's runtime daemon—specifically the `dispatch.Router` and the lifecycle management of executors and turns. It explains how the dispatch router handles messages, manages executor and turn state, implements idle leases, supports cancellation, clean shutdown, and interacts with local directory and workspace files. This page provides technical clarity on the core event flow and resource management inside the runtime daemon (`apps/daemon`).

---

## Purpose and Scope

The `dispatch.Router` is the heart of the runtime daemon’s execution orchestration. It governs the lifecycle of executor instances associated with agent runs, routes protocol messages, and manages resource leasing and cancellation signals. Executors are native harnesses that run agent turns, maintaining session state and cleanup. Turn lifecycles encapsulate individual execution units—such as a query or step by the agent.

Additionally, this section explains how environment-local directories and workspace files are accessed and mutated safely during runtime, revealing implementation details of file handling and native workspace bindings.

---

## 1. Dispatch Router Overview

The `dispatch.Router` is implemented in `apps/daemon/internal/dispatch` (exemplified by tests in `router_test.go`). It accepts and routes protocol envelopes (`proto.Envelope`) representing agent lifecycle events—for example, prepare, start, cancel, release, and read workspace file requests.

### Responsibilities:
- Manage active agent runs and preparations.
- Route execution requests (prepare, start) to registered executors.
- Enforce uniqueness and orderly lifecycle of turns (run IDs).
- Manage cancellation and resource cleanup asynchronously.
- Implement idle leases to keep long-running preparations alive.
- Serialize and gate concurrent operations cleanly.
- Proxy workspace file/directory requests locally to the native file system.

The router requires a *Registry* of harness kinds that hold executor factory functions. It uses a *Sender* interface to asynchronously emit protocol messages to connected clients or debugger proxies.

```mermaid
flowchart TB
  subgraph System["Dispatch Router Subsystem"]
    Router["dispatch.Router"]
    Registry["agent.Registry"]
    Sender["dispatch.Sender (async)"]
    ExecutorFactory["ExecutorFactory (agent.ExecutorFactory)"]
    Runs["Active Runs (map)"]
  end

  Router --> Registry
  Registry --> ExecutorFactory
  Router --> Runs
  Router --> Sender
```

Sources: `apps/daemon/internal/dispatch/router_test.go:11-125`(), `apps/daemon/internal/agent/registry_test.go:10-90`()

---

## 2. Executor and Turn Lifecycle

### 2.1 ExecutorFactory and Executor

An *ExecutorFactory* is a function:

```go
type ExecutorFactory func(context.Context, proto.PromptRequestPayload) (Executor, error)
```

which creates an `Executor` given a preparation request payload.

An *Executor* represents a prepared native harness instance. It prepares once for a session and supports multiple independent Turns:

```go
type Executor interface {
	StartTurn(ctx context.Context, runID string, input proto.MessageInput, out chan<- proto.Envelope) (Turn, error)
	Close(ctx context.Context) error
}
```

- `StartTurn`: starts a Turn, returning a `Turn` interface representing the running unit.
- `Close`: gracefully closes the Executor and ensures release of native resources.

### 2.2 Turn Interface and Session

A *Turn* represents a single interaction or execution inside an Executor:

```go
type Turn interface {
	Session
	DurableSteerer
	AwaitSettlement(ctx context.Context) (TurnSettlement, error)
}
```

- It embeds `Session` which supports cancellation.
- It offers `AwaitSettlement` to wait until native resources have shut down and output is settled.
- `DurableSteerer` ensures input and output synchronization.

### 2.3 Lifecycle State and Operations

The dispatch router manages active turns by their run IDs, ensuring:

- Runs are unique: duplicate `ExecutionStart` with an existing run ID will be rejected.
- Turns execute on pre-prepared Executors bound to the session.
- Runs can be cancelled via `PromptCancel` messages, triggering native cancellation hooks on turns, closing output channels and observable states.
- After a run completes or is cancelled, the router cleans up internal references and resource handles.

This lifecycle is tested in `router_test.go`, including correct forwarding of output, cancellation signaling, and run uniqueness.

```mermaid
flowchart TB
  Preparation["ExecutorFactory prepares Executor"]
  StartTurn["Executor.StartTurn(runID, input, out) -> Turn"]
  TurnSession["Turn implements Session / DurableSteerer"]
  Cancel["Turn.Cancel triggers cleanup"]
  Await["Turn.AwaitSettlement waits for completion"]
  CloseExecutor["Executor.Close releases resources"]

  Preparation --> StartTurn
  StartTurn --> TurnSession
  TurnSession --> Cancel
  TurnSession --> Await
  Await --> CloseExecutor
```

Sources: `apps/daemon/internal/agent/harness.go:90-144`(), `apps/daemon/internal/dispatch/router_test.go:157-176`(), `apps/daemon/internal/dispatch/router_test.go:178-194`()

---

## 3. Idle Leases and Cancellation Handling

### 3.1 Idle Lease Concept

The router supports idle leases by keeping certain preparations alive without starting a new executor turn for every request. This enables more efficient reuse of executor state for scenarios such as browsing workspace directories or reading files.

### 3.2 Cancellation Model

Cancellation is distinct from final settlement:

- `Cancel` signals the native harness to abort.
- Actual resource release is asynchronous and signaled through closure of the output channel.
- When resource cleanup completes, `AwaitSettlement` returns.
- The router tracks and relays cancellation outcome state via the `CancellationOutcome()` method on `Session`.

### 3.3 Preparation Cancellation

Preparations that have not yet started or have hung can be cancelled by the router. The cancellation aborts preparation and cleans up resources without leaving leaked handles. This is exercised in the `controlledPreparation` struct in tests, verifying synchronous and asynchronous cancellation.

```mermaid
sequenceDiagram
  participant Dispatcher as dispatch.Router
  participant Executor as agent.Executor
  participant Turn as agent.Turn

  Dispatcher->>Executor: StartTurn(ctx, runID, input, out)
  Executor-->>Dispatcher: Turn instance
  Dispatcher->>Turn: Cancel()
  Turn-->>Dispatcher: Cancel acknowledged
  Dispatcher->>Turn: AwaitSettlement()
  Turn-->>Dispatcher: Settlement confirmed
  Dispatcher->>Executor: Close()
```

Sources: `apps/daemon/internal/dispatch/preparation_test.go:20-130`(), `apps/daemon/internal/dispatch/cancellation.go`()

---

## 4. Local Directory and Workspace File Handling

### 4.1 Workspace Binding and Native Access

Executor harnesses run inside local environment directories called *workspace*. The local workspace is wrapped by `localworkspace.Binding` which provides safe, sandboxed filesystem operations to prevent symlink traversal, insecure writes, and path sanitization.

Key functions include:

- `listNativeDirectory(context.Context, string, int)`: lists directory entries within workspace constraints.
- `writeNativeFile(context.Context, string, []byte)`: writes file data atomically using temporary files and link renaming.

The native API sanitizes input paths, validates directory structure, and returns detailed errors on invalid operations.

### 4.2 Write Error Classification

Cross-platform write errors are interpreted and classified:

- Storage exhaustion errors (e.g. ENOSPC, EDQUOT on Unix or ERROR_DISK_FULL on Windows) trigger temporary "unavailable" state.
- Other write errors produce "rejected" states.

This ensures race conditions or transient failures do not corrupt workspace state irreversibly.

### 4.3 Exporting Workspace Outputs

The `exportNativeOutputs` function streams the `outputs` directory as a tar archive for output collection or logs export, adhering to limits on entries and total byte size.

```mermaid
flowchart TB
  Binding["localworkspace.Binding"]
  OSRoot["os.Root (workspace)"]
  FileSystem["Native FS"]

  Binding -->|open directory, sanitize paths| OSRoot
  OSRoot --> FileSystem
  Binding -->|write file with temp + atomic link| OSRoot
  OSRoot --> FileSystem
```

Sources: `apps/daemon/internal/localworkspace/native_files.go:21-147`(), `apps/daemon/internal/localworkspace/native_write_error_unix.go:10-12`(), `apps/daemon/internal/localworkspace/native_write_error_windows.go:9-11`()

---

## 5. Integration Points in Dispatcher Lifecycle

### 5.1 Preparing Executors

The dispatch router uses the registry (`agent.Registry`) to resolve an executor factory per agent kind. When receiving an `ExecutionPrepare` message:

1. It verifies the kind is supported and available.
2. Calls the registered `ExecutorFactory` with the request payload.
3. Tracks the returned Executor, associating it with a unique handle.
4. Emits `PreparationStatus` messages about preparation progress.
5. Supports cancellation and release for long-lived preparations.

### 5.2 Handling Workspace Reads on Idle Preparations

For preparations declared *read-only* or with workspace read access only, the router supports directory listing and file content requests by invoking the local workspace binding directly rather than requiring a full harness preparation. This optimizes read-only interaction with environment files while skipping unnecessary native execution.

---

## 6. Diagrams Bridging Model Concepts to Code Entities

### 6.1 Dispatch Router and Executor Lifecycles from Protocol to Code

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace
    Protocol["Protocol messages (proto.Envelope)"]
    ExecutionPrepare["ExecutionPrepare message"]
    ExecutionStart["ExecutionStart message"]
    PromptCancel["PromptCancel message"]
    WorkspaceRead["WorkspaceRead message"]
    WorkspaceWrite["WorkspaceWrite message"]
  end

  subgraph CodeEntitySpace
    DispatchRouter["dispatch.Router"]
    Registry["agent.Registry"]
    ExecutorFactory["agent.ExecutorFactory function"]
    Executor["agent.Executor interface"]
    Turn["agent.Turn interface"]
    LocalWorkspace["localworkspace.Binding"]
  end

  Protocol -->|Handle()| DispatchRouter
  DispatchRouter -->|uses| Registry
  Registry -->|creates| ExecutorFactory
  ExecutorFactory -->|creates| Executor
  Executor -->|starts| Turn
  Turn -->|cancellable session| PromptCancel
  DispatchRouter -->|handles file ops| LocalWorkspace
  LocalWorkspace -->|filesystem ops| WorkspaceRead
  LocalWorkspace --> WorkspaceWrite
```

### 6.2 Dispatch Router Message Flow to Executors and Workspace Access

```mermaid
sequenceDiagram
  participant Client as Client (Core / Web)
  participant Router as dispatch.Router
  participant Registry as agent.Registry
  participant ExecFactory as ExecutorFactory
  participant Executor as Executor
  participant Turn as Turn
  participant Workspace as localworkspace.Binding

  Client->>Router: ExecutionPrepare
  Router->>Registry: resolve ExecutorFactory
  Registry->>ExecFactory: create Executor
  ExecFactory-->>Router: Executor instance
  Router->>Client: PreparationStatus (preparing, ready)

  Client->>Router: ExecutionStart(runID, input)
  Router->>Executor: StartTurn(runID, input, outChan)
  Executor-->>Turn: Turn instance
  Turn-->>Router: output messages (e.g., Delta, Done)
  Router->>Client: forwards output messages

  Client->>Router: PromptCancel(runID)
  Router->>Turn: Cancel request
  Turn-->>Router: cancels native execution
  Router->>Client: cancellation confirmed

  Client->>Router: WorkspaceRead(path)
  Router->>Workspace: listNativeDirectory(path)
  Workspace-->>Router: directory info
  Router->>Client: WorkspaceReadResult

  Client->>Router: WorkspaceWrite(path, data)
  Router->>Workspace: writeNativeFile(path, data)
  Workspace-->>Router: write result
  Router->>Client: WorkspaceWriteResult
```

Sources: `apps/daemon/internal/dispatch/router_test.go:99-130`(), `apps/daemon/internal/localworkspace/native_files.go:29-147`(), `apps/daemon/internal/agent/harness.go:80-130`()

---

## Summary Table of Core Types and Roles

| Component                  | Location                            | Role/Description                                   |
|----------------------------|-----------------------------------|---------------------------------------------------|
| `dispatch.Router`          | `apps/daemon/internal/dispatch`   | Main runtime message router, lifecycle manager    |
| `agent.Registry`           | `apps/daemon/internal/agent`      | Registers harness kinds and executor factories    |
| `ExecutorFactory`          | `agent` package                   | Creates Executor instances per preparation        |
| `Executor` interface       | `agent` package                   | Prepared harness instance, starts turns           |
| `Turn` interface           | `agent` package                   | Single execution unit, supports cancellation      |
| `localworkspace.Binding`   | `apps/daemon/internal/localworkspace` | Workspace file/directory access wrapper          |
| `proto.Envelope`           | `internal/agentdaemon/proto`      | Communication message format                       |

---

# Appendix: Selected Function Examples

### ExecutorFactory type (agent/harness.go)

```go
type ExecutorFactory func(context.Context, proto.PromptRequestPayload) (Executor, error)
```

### Executor interface (agent/harness.go)

```go
type Executor interface {
	StartTurn(ctx context.Context, runID string, input proto.MessageInput, out chan<- proto.Envelope) (Turn, error)
	Close(ctx context.Context) error
}
```

### Local Workspace Directory Listing (localworkspace/native_files.go)

```go
func (b *Binding) listNativeDirectory(ctx context.Context, path string, limit int) (agent.WorkspaceDirectoryResult, error)
```

### Local Workspace Write File (localworkspace/native_files.go)

```go
func (b *Binding) writeNativeFile(ctx context.Context, path string, data []byte) (agent.WorkspaceWriteResult, error)
```

---

# Conclusion

The dispatch router and executor lifecycle form a robust core that translates high-level agent protocol messages into native harness executions, managing concurrency, cancellation, and resource access. Together with the local workspace native bindings, they provide a safe, consistent, and performant execution environment for agents. Understanding these detailed implementations and their interactions is essential to extending and maintaining OpenAgentCore's runtime daemon services.

---

**Sources:**  
- `apps/daemon/internal/dispatch/router_test.go:11-195`  
- `apps/daemon/internal/agent/harness.go:90-144`  
- `apps/daemon/internal/dispatch/preparation_test.go:20-196`  
- `apps/daemon/internal/localworkspace/native_files.go:21-147`  
- `apps/daemon/internal/localworkspace/native_write_error_unix.go:10-12`  
- `apps/daemon/internal/localworkspace/native_write_error_windows.go:9-11`  
- `apps/daemon/internal/agent/registry_test.go:10-131`

---

# Page: Harness Adapters

# Harness Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/claudesdk/declaration.go](apps/daemon/internal/agent/claudesdk/declaration.go)
- [apps/daemon/internal/agent/codex/declaration.go](apps/daemon/internal/agent/codex/declaration.go)
- [apps/daemon/internal/agent/codex/declaration_test.go](apps/daemon/internal/agent/codex/declaration_test.go)
- [apps/daemon/internal/agent/codex/error_classification.go](apps/daemon/internal/agent/codex/error_classification.go)
- [apps/daemon/internal/agent/codex/error_classification_test.go](apps/daemon/internal/agent/codex/error_classification_test.go)
- [apps/daemon/internal/agent/codex/preparation.go](apps/daemon/internal/agent/codex/preparation.go)
- [apps/daemon/internal/agent/codex/session.go](apps/daemon/internal/agent/codex/session.go)
- [apps/daemon/internal/agent/codex/session_run.go](apps/daemon/internal/agent/codex/session_run.go)
- [apps/daemon/internal/agent/codex/session_steering_lifecycle_test.go](apps/daemon/internal/agent/codex/session_steering_lifecycle_test.go)
- [apps/daemon/internal/agent/mcode/declaration.go](apps/daemon/internal/agent/mcode/declaration.go)
- [apps/daemon/internal/agent/mcode/declaration_test.go](apps/daemon/internal/agent/mcode/declaration_test.go)
- [apps/daemon/internal/agent/mcode/session_test.go](apps/daemon/internal/agent/mcode/session_test.go)
- [apps/daemon/internal/agent/registry.go](apps/daemon/internal/agent/registry.go)
- [apps/daemon/internal/dispatch/preparation_start.go](apps/daemon/internal/dispatch/preparation_start.go)
- [contracts/agents-api/model-execution.md](contracts/agents-api/model-execution.md)
- [contracts/agents-api/zh/model-execution.md](contracts/agents-api/zh/model-execution.md)
- [services/core/deploy/claude/README.md](services/core/deploy/claude/README.md)
- [services/core/deploy/codex/README.md](services/core/deploy/codex/README.md)
- [services/core/deploy/e2b/README.md](services/core/deploy/e2b/README.md)
- [services/core/deploy/mcode/README.md](services/core/deploy/mcode/README.md)

</details>



Harness Adapters are a core component of the OpenAgentCore runtime daemon, enabling it to interact with various large language models (LLMs) and their associated SDKs or CLIs. This page provides a high-level overview of the Codex, Claude SDK, and MiniMax Code adapters, their declarations, configuration options, session management, error classification, and how they bridge to the Model Control Plane (MCP).

Each adapter is responsible for translating the generic OpenAgentCore agent protocol into the specific API calls and behaviors required by its target LLM. This includes managing model provider configurations, handling execution controls, and classifying native errors into a standardized format.

For detailed information on each adapter, refer to their respective child pages:
- [Claude SDK Adapter Package](#4.3.1)
- [MiniMax Code Harness Package](#4.3.2)

## Harness Selection and Configuration

OpenAgentCore allows for flexible selection and configuration of harnesses and model providers. The `x_agents_core.harness` extension in agent or session configurations determines which harness to use. Model provider details, including endpoint and API key, are supplied via `x_agents_core.model_provider`, and native model parameters are passed through `x_agents_core.harness_config`.

The system supports deployment defaults for harnesses and model providers, which can be overridden at the saved Agent level or inline within a Session request.

```mermaid
graph TD
    A[Session Request] --> B{Has inline agent.x_agents_core.harness?};
    B -- Yes --> C[Use inline harness];
    B -- No --> D{Has saved Agent harness?};
    D -- Yes --> E[Use saved Agent harness];
    D -- No --> F[Use OAC_DEFAULT_HARNESS];

    C --> G[Resolve Harness];
    E --> G;
    F --> G;

    G --> H{Has inline x_agents_core.model_provider?};
    H -- Yes --> I[Use inline model_provider];
    H -- No --> J{Has saved Agent model_provider?};
    J -- Yes --> K[Use saved Agent model_provider];
    J -- No --> L[Use Deployment Default for Resolved Harness];

    I --> M[Resolve Model Provider];
    K --> M;
    L --> M;

    M --> N{Has inline x_agents_core.harness_config?};
    N -- Yes --> O[Use inline harness_config];
    N -- No --> P{Has saved Agent harness_config?};
    P -- Yes --> Q[Use saved Agent harness_config];
    P -- No --> R[Use Deployment Default for Resolved Harness];

    O --> S[Apply Harness Configuration];
    Q --> S;
    R --> S;

    S --> T[Validate and Create Session];
```
Sources: [contracts/agents-api/model-execution.md:5-61]()

Each harness declares the model protocols it supports. For example:
- **Codex**: Supports only the `responses` protocol. [contracts/agents-api/model-execution.md:33]()
- **Claude SDK**: Supports only the `anthropic` protocol. [contracts/agents-api/model-execution.md:34]()
- **MiniMax Code**: Supports `anthropic`, `responses`, and `chat_completions`. [contracts/agents-api/model-execution.md:35]()

The Core and Runtime components read the same ordered `protocols` declaration from `internal/harnessconfig`. There is no cross-protocol conversion. [contracts/agents-api/model-execution.md:38]()

Sources:
- [contracts/agents-api/model-execution.md:5-61]()
- [contracts/agents-api/zh/model-execution.md:7-61]()

## Codex Adapter

The Codex adapter (`apps/daemon/internal/agent/codex`) integrates with the native Codex CLI. It runs the CLI through its app-server protocol within the daemon.

### Native Pin and Model Provider
The Codex adapter is pinned to a specific version of the Codex CLI, `0.153.4`. [services/core/deploy/codex/README.md:9]() It exclusively accepts the `responses` model protocol. [services/core/deploy/codex/README.md:13]() Each session maintains its own `CODEX_HOME` directory for native history and regenerates `config.toml` on every prompt, embedding the session's frozen provider bundle. [services/core/deploy/codex/README.md:15-19]()

### Execution Controls
The adapter applies various execution controls by mapping them to native Codex settings:
- **`environment: none`**: Forces `CODEX_EXEC_SERVER_URL=none`. [services/core/deploy/codex/README.md:21-22]()
- **Web search**: Maps to Codex's `web_search` option. [services/core/deploy/codex/README.md:23]()
- **Programmatic tool calling**: Disables native `code_mode`, `code_mode_only`, and `code_mode_prewarm`. [services/core/deploy/codex/README.md:24]()
- **Text verbosity**: Reads the model catalog to determine support and applies `medium` explicitly for supported models. [services/core/deploy/codex/README.md:25]()
- **Subagents**: Disables native multi-agent features `multi_agent` and `multi_agent_v2`. [services/core/deploy/codex/README.md:26]()

### MCP Servers
The Codex adapter renders a typed MCP declaration and verifies it against the native `config/read` before creating or resuming a thread. It disables native plugins and apps and selects file-only MCP credentials. [services/core/deploy/codex/README.md:28-31]() Required MCP servers must initialize before root thread creation or cold resume. [services/core/deploy/codex/README.md:32]() Bearer credentials are passed as fresh daemon-owned environment variables to the app-server child process. [services/core/deploy/codex/README.md:34]()

### Error Classification
The adapter classifies failed turns based on the exact root terminal Turn's `codexErrorInfo`. [services/core/deploy/codex/README.md:43]()
For example, `unauthorized` maps to `authentication_error`, `usageLimitExceeded` to `usage_limit_exceeded`, and `rateLimitExceeded` to `rate_limit_exceeded`. [apps/daemon/internal/agent/codex/error_classification.go:18-24]() Provider rejections are classified from the message body if it contains a JSON object with an `error` member. [apps/daemon/internal/agent/codex/error_classification.go:64-88]()

Sources:
- [services/core/deploy/codex/README.md:1-49]()
- [apps/daemon/internal/agent/codex/session.go:41-109]()
- [apps/daemon/internal/agent/codex/preparation.go:14-116]()
- [apps/daemon/internal/agent/codex/error_classification.go:11-88]()
- [apps/daemon/internal/agent/codex/error_classification_test.go:11-130]()
- [apps/daemon/internal/agent/codex/declaration_test.go:31-47]()

## MiniMax Code Harness

The MiniMax Code adapter (`apps/daemon/internal/agent/mcode`) runs the native MiniMax Code CLI over ACP (Agent Communication Protocol) within the daemon. It maintains its own ACP Session, model loop, and history. The companion package `packages/mcode-harness` handles the workspace tool bridge, native patches, and Subagent history reading.

### Native Pin and Model Provider
The MiniMax Code adapter is pinned to `@minimax-ai/code` `0.4.12` and requires Node.js 22. [services/core/deploy/mcode/README.md:9]() It accepts `anthropic`, `responses`, and `chat_completions` protocols, each requiring context window and maximum output token limits. [services/core/deploy/mcode/README.md:14-15]() The adapter explicitly selects a native custom provider for the session's exact `agent.model`. [services/core/deploy/mcode/README.md:15]()

### Execution Profiles
Each session has its own native data directory (`$OAC_RUNTIME_HOME/runtime/mcode/state/<state key>/`) for configuration, instructions, MCP configuration, and history. [services/core/deploy/mcode/README.md:19]()
- **Text Profile (`environment: none`)**: Runs in a private working directory, with no native tools, Skills, web search, or browser tools. [services/core/deploy/mcode/README.md:22-23]()
- **Workspace Profile**: Runs in the Environment's workspace directory, enabling text configuration, `bypassPermissions`, selected workspace Skills, and the `oac_workspace` MCP bridge for file and shell tools. [services/core/deploy/mcode/README.md:24-25]() Workspace execution requires Linux or macOS and an unrestricted Environment network policy. [services/core/deploy/mcode/README.md:27]()

### Turns, Cancellation, and Continuation
MiniMax Code sessions reuse one ACP connection and native session for normal turns. Active input uses ACP `mcode/session/steer`. [services/core/deploy/mcode/README.md:32-33]() A turn ending with an error, cancellation, or an unfinished tool call makes the executor non-reusable, stopping the native process group. [services/core/deploy/mcode/README.md:35]() Continuation requires the exact recorded native Session ID and working directory. [services/core/deploy/mcode/README.md:36]() MiniMax Code `0.4.12` does not provide detailed error classification for model provider rejections, so these errors remain unclassified. [services/core/deploy/mcode/README.md:39]()

### Runtime Image
The MiniMax Code Runtime image is built from a digest-pinned `node:22.23.1-bookworm-slim` base. It includes `oac-daemon` and the companion artifact, with the user `UID/GID 1000` and `HOME=/home/runtime`. [services/core/deploy/mcode/README.md:45-49]()

Sources:
- [services/core/deploy/mcode/README.md:1-53]()
- [apps/daemon/internal/agent/mcode/declaration.go:14-79]()
- [apps/daemon/internal/agent/mcode/declaration_test.go:15-33]()
- [apps/daemon/internal/dispatch/preparation_start.go:15-159]()

## Harness Adapter Declarations

Each harness adapter provides a `Declaration` that defines its capabilities and configuration. This declaration is used by the `dispatch.Router` to manage execution.

```mermaid
graph TD
    A[apps/daemon/internal/agent/registry.go] --> B{Harness Declarations};

    subgraph "Codex Harness"
        C[apps/daemon/internal/agent/codex/declaration.go] --> D{agent.Declaration};
        D -- Info --> D1[proto.SupportedAgentKind];
        D -- Configuration --> D2[harnessconfig/codex.Configuration];
        D -- Discover --> D3[codex.discover];
    end

    subgraph "Claude SDK Harness"
        E[apps/daemon/internal/agent/claudesdk/declaration.go] --> F{agent.Declaration};
        F -- Info --> F1[proto.SupportedAgentKind];
        F -- Configuration --> F2[harnessconfig/claudesdk.Configuration];
        F -- Discover --> F3[claudesdk.discover];
    end

    subgraph "MiniMax Code Harness"
        G[apps/daemon/internal/agent/mcode/declaration.go] --> H{agent.Declaration};
        H -- Info --> H1[proto.SupportedAgentKind];
        H -- Configuration --> H2[harnessconfig/mcode.Configuration];
        H -- Discover --> H3[mcode.discover];
    end

    D1 & F1 & H1 --> I[Capabilities: proto.AgentKindCapabilities];
    I --> J[SubagentObservations];
    I --> K[Streaming];
    I --> L[Usage];
    I --> M[Resume];
    I --> N[RetainedNativeHistory];
    I --> O[NativeSessionRecovery];
    I --> P[Steering];
    I --> Q[MessageItems];
    I --> R[ToolObservations];
    I --> S[EnvironmentNone];
    I --> T[LocalEnvironment];
    I --> U[Preparation];
    I --> V[WorkspaceReadPreparation];
    I --> W[WorkspaceOutputExport];
    I --> X[ProgrammaticToolCallingDisable];
    I --> Y[WebSearchControl];
    I --> Z[ExecutionControls];
    I --> AA[TextVerbosity];
    I --> BB[StructuredOutput];
    I --> CC[ToolSearch];
    I --> DD[MessageImages];
    I --> EE[FunctionResultImages];
    I --> FF[SubagentControl];
    I --> GG[DurableInputReceipts];
    I --> HH[DurableTurns];
    I --> II[FunctionTools];
    I --> JJ[MCPHTTPTools];
    I --> KK[MCPHTTPRequired];
    I --> LL[MCPHTTPBearerAuth];
```
Sources:
- [apps/daemon/internal/agent/codex/declaration.go]()
- [apps/daemon/internal/agent/claudesdk/declaration.go]()
- [apps/daemon/internal/agent/mcode/declaration.go:14-44]()
- [apps/daemon/internal/agent/mcode/declaration_test.go:37-54]()

## Harness Adapter Sessions

Each harness adapter implements the `agent.Session` interface to manage the lifecycle of an agent's interaction with the model. This includes handling notifications, managing turns, and processing input/output.

```mermaid
graph TD
    A[dispatch.Router] --> B{handleExecutionStart};
    B --> C[preparationState];
    C --> D[executor.native];
    D --> E{agent.Session};

    subgraph "Codex Session"
        F[apps/daemon/internal/agent/codex/Session]
        E -- Implements --> F;
        F -- registerHandlers --> F1[onTurnStarted];
        F -- registerHandlers --> F2[onTurnCompleted];
        F -- registerHandlers --> F3[onTurnFailed];
        F -- registerHandlers --> F4[onAgentDelta];
        F -- registerHandlers --> F5[onCommandOutput];
        F -- registerHandlers --> F6[onReasoningDelta];
        F -- registerHandlers --> F7[handleFunctionCall];
        F -- StartTurn --> F8[codex.StartTurn];
    end

    subgraph "MiniMax Code Session"
        G[apps/daemon/internal/agent/mcode/Session]
        E -- Implements --> G;
        G -- StartTurn --> G1[mcode.StartTurn];
        G -- handleACPNotification --> G2[onTurnStarted];
        G -- handleACPNotification --> G3[onTurnCompleted];
        G -- handleACPNotification --> G4[onTurnFailed];
        G -- handleACPNotification --> G5[onAgentMessage];
        G -- handleACPNotification --> G6[onCommandOutput];
        G -- handleACPNotification --> G7[onReasoning];
        G -- handleACPNotification --> G8[onToolCall];
    end
```
Sources:
- [apps/daemon/internal/agent/codex/session.go:41-138]()
- [apps/daemon/internal/agent/codex/session_run.go]()
- [apps/daemon/internal/agent/codex/session_steering_lifecycle_test.go]()
- [apps/daemon/internal/agent/mcode/session_test.go]()
- [apps/daemon/internal/dispatch/preparation_start.go:98-99]()

## Model Control Plane (MCP) Bridges

Harness adapters can integrate with the Model Control Plane (MCP) to enable tool execution and other advanced features. This involves rendering typed MCP declarations and managing credentials.

For example, the Codex adapter renders a typed MCP declaration with native renderer and original tool names for `enabled_tools`. It disables native plugins and apps and selects file-only MCP credentials. [services/core/deploy/codex/README.md:28-30]() Bearer credentials for MCP HTTP tools are passed as fresh daemon-owned environment variables to the app-server child process. [services/core/deploy/codex/README.md:34]()

In the workspace profile, MiniMax Code uses the `oac_workspace` MCP bridge for file and shell tools. [services/core/deploy/mcode/README.md:25]()

Sources:
- [services/core/deploy/codex/README.md:28-34]()
- [services/core/deploy/mcode/README.md:25]()

---

# Page: Claude SDK Adapter Package

# Claude SDK Adapter Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agentdaemon/proto/inbound.go](internal/agentdaemon/proto/inbound.go)
- [packages/claude-sdk-adapter/src/adapter.ts](packages/claude-sdk-adapter/src/adapter.ts)
- [packages/claude-sdk-adapter/src/function_bridge.ts](packages/claude-sdk-adapter/src/function_bridge.ts)
- [packages/claude-sdk-adapter/src/mcp.ts](packages/claude-sdk-adapter/src/mcp.ts)
- [packages/claude-sdk-adapter/src/request.ts](packages/claude-sdk-adapter/src/request.ts)
- [packages/claude-sdk-adapter/src/runtime_check.ts](packages/claude-sdk-adapter/src/runtime_check.ts)
- [packages/claude-sdk-adapter/src/workspace.ts](packages/claude-sdk-adapter/src/workspace.ts)
- [packages/claude-sdk-adapter/tests/executor.test.mjs](packages/claude-sdk-adapter/tests/executor.test.mjs)
- [packages/claude-sdk-adapter/tests/function_bridge.test.mjs](packages/claude-sdk-adapter/tests/function_bridge.test.mjs)
- [packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs](packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs)
- [packages/claude-sdk-adapter/tests/workspace.test.mjs](packages/claude-sdk-adapter/tests/workspace.test.mjs)
- [packages/claude-sdk-adapter/tests/workspace_skill_alias.test.mjs](packages/claude-sdk-adapter/tests/workspace_skill_alias.test.mjs)
- [scripts/check-claude-sdk-runtime.mjs](scripts/check-claude-sdk-runtime.mjs)

</details>



The `claude-sdk-adapter` package (`packages/claude-sdk-adapter`) provides the bridge between the OpenAgentCore runtime daemon and the Anthropic Claude Agent SDK. Its primary purpose is to translate OpenAgentCore's internal `ExecutorPrepare` and `Start` requests into the format expected by the Claude SDK, manage the execution environment, handle tool calls (including functions and Model Context Protocol (MCP) servers), and stream events back to the daemon. It ensures a secure and isolated execution context for agent turns.

This package is crucial for enabling agents to interact with the Claude models and leverage their capabilities within the OpenAgentCore ecosystem. It handles workspace setup, environment variable management, function bridging, MCP integration, and runtime checks to ensure compatibility and security.

Sources:
- [packages/claude-sdk-adapter/src/adapter.ts]()
- [packages/claude-sdk-adapter/src/workspace.ts]()
- [packages/claude-sdk-adapter/src/request.ts]()

## Architecture and Data Flow

The `claude-sdk-adapter` acts as an intermediary, receiving requests from the OpenAgentCore daemon, configuring the Claude SDK environment, executing the agent's turn, and then translating the SDK's output back into OpenAgentCore's event format.

```mermaid
graph TD
    A[OpenAgentCore Daemon] -->|ExecutorPrepare / Start Request| B(packages/claude-sdk-adapter)
    B -->|Configure Workspace & Environment| C(Claude Agent SDK)
    B -->|Function Calls| D(FunctionBridge)
    B -->|MCP Tool Calls| E(MCPProfile)
    C -->|Agent Execution| F(Claude Model)
    F -->|Tool Use / Output| C
    D -->|Function Call Events| B
    E -->|MCP Events| B
    C -->|SDK Events (messages, usage, etc.)| B
    B -->|Translated Events| A
```
Diagram: Claude SDK Adapter Data Flow
Sources:
- [packages/claude-sdk-adapter/src/adapter.ts:40-49]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:25-28]()
- [packages/claude-sdk-adapter/src/mcp.ts:49-77]()

## Key Components

### `adapter.ts`: The Main Entry Point

The `adapter.ts` file contains the core logic for handling requests and orchestrating the Claude SDK execution. The `execute` function is the primary entry point, responsible for processing `Start`, `Prepare`, or `ExecutorPrepare` requests.

The `execute` function performs the following steps:
1.  **Request Parsing**: It receives a request object (`Start | Prepare | ExecutorPrepare`) and an `emit` function to send events back to the daemon.
2.  **Environment Setup**: It initializes various components like `FunctionBridge`, `Inputs`, `WorkspaceReads`, `WorkspaceDirectories`, and `ExecutorTurns`.
3.  **MCP and Workspace Configuration**: It creates `MCPProfile` and `WorkspaceProfile` instances based on the request, which encapsulate the environment and tool access rules.
4.  **Session Recovery**: If `require_history` or `resume` is specified, it attempts to recover a previous Claude SDK session.
5.  **Claude SDK Options**: It constructs the `Options` object for the Claude SDK `startup` and `query` calls, incorporating workspace settings, MCP servers, function definitions, and subagent configurations.
6.  **Execution Loop**: It calls `startup` and then `query` from the Claude SDK, iterating through the SDK's event stream.
7.  **Event Translation**: It translates Claude SDK events (e.g., `message_start`, `tool_code`, `tool_result`, `usage`) into OpenAgentCore's `Event` format and emits them.
8.  **Error Handling**: It catches and classifies errors, emitting `error` events with appropriate codes.
9.  **Resource Cleanup**: Ensures proper cleanup of resources, including closing inputs and asserting completion of function calls.

The `Event` type defines the various types of messages that the adapter can emit back to the daemon, including executor events, facts, workspace events, message events, function events, MCP events, command events, and usage reports. [packages/claude-sdk-adapter/src/adapter.ts:24-39]()

Sources:
- [packages/claude-sdk-adapter/src/adapter.ts:40-49]()
- [packages/claude-sdk-adapter/src/adapter.ts:50-51]()
- [packages/claude-sdk-adapter/src/adapter.ts:52-53]()
- [packages/claude-sdk-adapter/src/adapter.ts:54-67]()
- [packages/claude-sdk-adapter/src/adapter.ts:88-107]()
- [packages/claude-sdk-adapter/src/adapter.ts:111-112]()
- [packages/claude-sdk-adapter/src/adapter.ts:24-39]()

### `workspace.ts`: Workspace Management

The `workspace.ts` file defines the `Workspace` type and the `WorkspaceProfile` class, which manage the agent's execution environment and tool permissions.

The `Workspace` type specifies the configurable aspects of the agent's environment, including:
*   `tool_env`: Environment variables specific to tools.
*   `home`, `state`, `scratch`: Directories for the agent's home, state, and scratch space.
*   `env_names`: A list of environment variable names to be inherited from the host.
*   `skills`: Custom skills available to the agent.
*   `capability_root`: The root directory for capabilities.
*   `mcp`: Model Context Protocol server configurations.
*   `network_access`: Network access policy (`enabled`, `disabled`, `restricted`).
*   `allowed_domains`: List of domains allowed for network access.

The `parseWorkspace` function validates and parses the `Workspace` configuration from a raw input. [packages/claude-sdk-adapter/src/workspace.ts:43-61]()

The `WorkspaceProfile` class constructs the `Options` object for the Claude SDK, enforcing security and isolation:
*   **Environment Variables**: It carefully constructs the `env` object for the SDK, inheriting only explicitly allowed environment variables and setting fixed values for `HOME`, `TMPDIR`, and `CLAUDE_CONFIG_DIR` to ensure isolation. [packages/claude-sdk-adapter/src/workspace.ts:74-92]()
*   **Tool Inventory**: It defines the `tools` and `allowedTools` for the SDK, including native tools (`Bash`, `Read`, `Edit`), `ToolSearch`, `Skill` (if skills are present), and `Agent`/`SendMessage` (for subagents). [packages/claude-sdk-adapter/src/workspace.ts:95-97]()
*   **Permissions**: It implements the `canUseTool` callback to enforce tool usage policies, denying access to tools outside the defined profile or in unauthorized contexts. [packages/claude-sdk-adapter/src/workspace.ts:104]()
*   **Hooks**: It registers `PreToolUse` hooks for custom logic before tool execution. [packages/claude-sdk-adapter/src/workspace.ts:105]()
*   **Sandbox**: It explicitly disables the native SDK sandbox (`sandbox: { enabled: false }`) as OpenAgentCore provides its own sandboxing. [packages/claude-sdk-adapter/src/workspace.ts:103]()
*   **Verification**: The `verify` method checks that the tools and MCP servers reported by the native SDK match the expected inventory, preventing unexpected tool access. [packages/claude-sdk-adapter/src/workspace.ts:109-115]()

Sources:
- [packages/claude-sdk-adapter/src/workspace.ts:9-20]()
- [packages/claude-sdk-adapter/src/workspace.ts:43-61]()
- [packages/claude-sdk-adapter/src/workspace.ts:65-66]()
- [packages/claude-sdk-adapter/src/workspace.ts:74-92]()
- [packages/claude-sdk-adapter/src/workspace.ts:95-97]()
- [packages/claude-sdk-adapter/src/workspace.ts:103]()
- [packages/claude-sdk-adapter/src/workspace.ts:104]()
- [packages/claude-sdk-adapter/src/workspace.ts:105]()
- [packages/claude-sdk-adapter/src/workspace.ts:109-115]()
- [packages/claude-sdk-adapter/tests/workspace.test.mjs:53-71]()
- [packages/claude-sdk-adapter/tests/workspace.test.mjs:73-93]()

### `mcp.ts`: Model Context Protocol (MCP) Integration

The `mcp.ts` file handles the integration with Model Context Protocol (MCP) servers. The `MCPProfile` class manages the configuration and verification of MCP tools.

Key aspects include:
*   **`HTTPServer` and `StdioServer`**: Types defining HTTP and standard I/O based MCP server configurations. [packages/claude-sdk-adapter/src/mcp.ts:4-10]()
*   **`parseHTTPServers`**: Validates and parses HTTP MCP server declarations, including checks for valid URLs, allowed domains, and bearer token environment variable references. [packages/claude-sdk-adapter/src/mcp.ts:19-47]()
*   **`MCPProfile` Constructor**: Initializes the `MCPProfile` with declared MCP servers and function names. It constructs the `mcpServers` object for the Claude SDK, configuring `stdio` or `http` servers. It also manages `allowed` and `denied` tool lists. [packages/claude-sdk-adapter/src/mcp.ts:78-95]()
*   **`beforeTool` Hook**: Implements a `PreToolUse` hook to authorize MCP tool calls, ensuring they are part of the verified execution profile and belong to the current session. [packages/claude-sdk-adapter/src/mcp.ts:60-76]()
*   **`verify` Method**: Crucially, this method compares the tools and server statuses reported by the native Claude SDK with the expected declarations. It ensures that no undeclared or unauthorized MCP tools are available to the agent. It also handles the mapping of native tool names to their `ToolIdentity` (server and original name). [packages/claude-sdk-adapter/src/mcp.ts:98-132]()
*   **Bearer Token Handling**: For HTTP MCP servers, it supports referencing bearer tokens via environment variables (e.g., `OAC_RUNTIME_MCP_BEARER_...`), ensuring that sensitive values are not directly exposed in the configuration. [packages/claude-sdk-adapter/src/mcp.ts:86-87]()

Sources:
- [packages/claude-sdk-adapter/src/mcp.ts:4-10]()
- [packages/claude-sdk-adapter/src/mcp.ts:19-47]()
- [packages/claude-sdk-adapter/src/mcp.ts:49-58]()
- [packages/claude-sdk-adapter/src/mcp.ts:60-76]()
- [packages/claude-sdk-adapter/src/mcp.ts:78-95]()
- [packages/claude-sdk-adapter/src/mcp.ts:98-132]()
- [packages/claude-sdk-adapter/src/mcp.ts:86-87]()
- [packages/claude-sdk-adapter/tests/mcp_workspace.test.mjs:96-109]()

### `function_bridge.ts`: Function Bridging

The `function_bridge.ts` file provides the `FunctionBridge` class, which facilitates communication between the Claude SDK and OpenAgentCore for function calls.

*   **`invoke` Method**: When the Claude SDK calls a function, `invoke` is triggered. It emits a `function_call` event to the daemon, then waits for the daemon to provide a result. [packages/claude-sdk-adapter/src/function_bridge.ts:30-49]()
*   **`submit` Method**: The daemon sends function results back to the adapter via `submit`. This method parses the `FunctionResult` and resolves the pending promise for the corresponding function call. It includes validation for the result format and content, especially for image handling. [packages/claude-sdk-adapter/src/function_bridge.ts:51-73]()
*   **`consume` Method**: This method processes `SDKMessage` events from the Claude SDK. It looks for `tool_result` messages that correspond to previously invoked functions and, upon matching, emits a `function_applied` event to confirm the daemon's result was incorporated into the native history. [packages/claude-sdk-adapter/src/function_bridge.ts:75-98]()
*   **Cancellation and Completion**: It includes logic for canceling unanswered calls (`cancelUnanswered`) and asserting that all pending calls have been resolved (`assertComplete`). [packages/claude-sdk-adapter/src/function_bridge.ts:100-113]()

Sources:
- [packages/claude-sdk-adapter/src/function_bridge.ts:25-28]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:30-49]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:51-73]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:75-98]()
- [packages/claude-sdk-adapter/src/function_bridge.ts:100-113]()
- [packages/claude-sdk-adapter/tests/function_bridge.test.mjs:12-36]()

### `runtime_check.ts` and `check-claude-sdk-runtime.mjs`: Runtime Checks and Pinned SDK Constraints

These files are critical for ensuring the integrity and compatibility of the Claude SDK adapter's runtime environment.

*   **`runtime_check.ts`**: This script performs a series of checks when the adapter is initialized:
    *   **Node.js Version**: Verifies that the Node.js version meets the minimum requirement (>= 20). [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
    *   **Dependency Isolation**: Ensures that all dependencies are located within the adapter's root directory, preventing "dependency escaped" errors. [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
    *   **Pinned SDK Versions**: Reads `package.json` files to confirm that the `@anthropic-ai/claude-agent-sdk` and `@modelcontextprotocol/sdk` versions match the pinned versions specified in the adapter's `package.json`. [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
    *   **Native Binary Verification**: Locates and verifies the native Claude Code binary, checking its version and executability. [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
    *   **Smoke Test**: Performs a basic smoke test by invoking the adapter's main entry point with an empty input to ensure it starts without immediate errors. [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
    *   **Feature Reporting**: Reports `runtime_ready` with supported features (e.g., `executor_reuse`, `workspace_directory`, `mcp_http_tools`) and SDK versions. [packages/claude-sdk-adapter/src/runtime_check.ts:48]()

*   **`check-claude-sdk-runtime.mjs`**: This script is used during the build or deployment process to validate the exported runtime environment. It essentially runs the `runtime_check.ts` script and performs additional checks:
    *   **Symbolic Link Check**: Ensures no symbolic links escape the exported directory, which is a security and isolation concern. [scripts/check-claude-sdk-runtime.mjs:7-16]()
    *   **`pnpm-lock.yaml` Presence**: Verifies the presence of `pnpm-lock.yaml` to ensure deterministic dependency resolution. [scripts/check-claude-sdk-runtime.mjs:17]()
    *   **Probe Execution**: Executes the compiled `runtime_check.js` and `main.js` to get the runtime report and asserts its correctness. [scripts/check-claude-sdk-runtime.mjs:19-28]()

These checks are vital for maintaining a secure, predictable, and compatible execution environment for agents using the Claude SDK.

Sources:
- [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:48]()
- [scripts/check-claude-sdk-runtime.mjs:7-16]()
- [scripts/check-claude-sdk-runtime.mjs:17]()
- [scripts/check-claude-sdk-runtime.mjs:19-28]()

## Runtime Checks and Constraints

The adapter enforces strict runtime checks and pins SDK constraints to ensure a stable and secure execution environment.

### Diagram: Runtime Check Flow

```mermaid
graph TD
    A[Build/Deployment Process] --> B(check-claude-sdk-runtime.mjs)
    B --> C{Check Symbolic Links Escaping?}
    C -- Yes --> D[Error: External Dependency]
    C -- No --> E{Check pnpm-lock.yaml?}
    E -- No --> D
    E -- Yes --> F(runtime_check.ts)
    F --> G{Node.js Version >= 20?}
    G -- No --> D
    G -- Yes --> H{Dependencies Isolated?}
    H -- No --> D
    H -- Yes --> I{SDK Versions Pinned?}
    I -- No --> D
    I -- Yes --> J{Native Claude Binary Valid & Executable?}
    J -- No --> D
    J -- Yes --> K{Smoke Test Adapter Entrypoint?}
    K -- No --> D
    K -- Yes --> L[Report Runtime Ready & Features]
    D --> M[Runtime Unavailable]
```
Diagram: Claude SDK Adapter Runtime Check Flow
Sources:
- [scripts/check-claude-sdk-runtime.mjs:7-16]()
- [scripts/check-claude-sdk-runtime.mjs:17]()
- [scripts/check-claude-sdk-runtime.mjs:19-28]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:11]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:12-17]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:19-26]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:27-42]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:43-46]()
- [packages/claude-sdk-adapter/src/runtime_check.ts:48]()

### Pinned SDK Constraints

The `package.json` of the `claude-sdk-adapter` explicitly pins the versions of the Claude Agent SDK and Model Context Protocol SDK. This ensures that the adapter always uses a known and tested version of these critical dependencies, preventing unexpected behavior due to upstream changes.

For example, the `check-claude-sdk-runtime.mjs` script verifies that the installed SDK versions match the pinned versions in `package.json`. [scripts/check-claude-sdk-runtime.mjs:25-28]()

This strict versioning is a key part of OpenAgentCore's commitment to stability and reproducibility.

Sources:
- [scripts/check-claude-sdk-runtime.mjs:25-28]()

---

# Page: MiniMax Code Harness Package

# MiniMax Code Harness Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/harness-catalog.md](contracts/agents-api/harness-catalog.md)
- [deploy/distribution/Dockerfile](deploy/distribution/Dockerfile)
- [packages/mcode-harness/cancellation.test.mjs](packages/mcode-harness/cancellation.test.mjs)
- [packages/mcode-harness/check.mjs](packages/mcode-harness/check.mjs)
- [packages/mcode-harness/launch.mjs](packages/mcode-harness/launch.mjs)
- [packages/mcode-harness/snapshot.test.mjs](packages/mcode-harness/snapshot.test.mjs)
- [packages/mcode-harness/tool-executor.mjs](packages/mcode-harness/tool-executor.mjs)
- [scripts/generate-harness-catalog.py](scripts/generate-harness-catalog.py)
- [scripts/generate-harness-catalog.test.py](scripts/generate-harness-catalog.test.py)
- [scripts/harness-catalog/main.go](scripts/harness-catalog/main.go)
- [scripts/harness-catalog/main_test.go](scripts/harness-catalog/main_test.go)

</details>



This page details the `mcode-harness` package, which provides the MiniMax Code Harness adapter for OpenAgentCore. It covers how the harness is launched, its tool execution capabilities, snapshot and cancellation behavior, and the process of generating the harness catalog.

## MiniMax Code Harness Launch

The MiniMax Code Harness is launched via the `launch.mjs` script [packages/mcode-harness/launch.mjs:1-47](). This script is responsible for setting up the execution environment for the MiniMax Code tools.

The `launch.mjs` script performs several critical checks and configurations:
*   **Workspace Validation**: It verifies that the `profile.workspace` path is absolute and normalized, and matches the execution binding if provided [packages/mcode-harness/launch.mjs:8-9]().
*   **Network Policy**: It enforces network policies, ensuring that `profile.network` is 'enabled' and validates `allowedDomains` if `profile.network` is 'restricted' [packages/mcode-harness/launch.mjs:10-15]().
*   **Environment Variables**: It processes `toolEnvFile` to load environment variables for the tool's execution. It explicitly disallows inline `toolEnv` [packages/mcode-harness/launch.mjs:17-32]().
*   **Capability Root**: It validates the `capabilityRoot` path and ensures `skills` are only enabled if `capabilityRoot` is present [packages/mcode-harness/launch.mjs:33-34]().
*   **Cancellation Handling**: It sets up signal handlers for `SIGTERM` and `SIGINT` to gracefully cancel the child process [packages/mcode-harness/launch.mjs:37-38]().
*   **Child Process Spawning**: It spawns a Node.js child process to execute `dist/worker.mjs` within the specified workspace, piping `stdin`, `stdout`, and `stderr` [packages/mcode-harness/launch.mjs:42-43]().

### Launch Process Flow

```mermaid
graph TD
    A[launch.mjs execution] --> B{Load profile.json};
    B --> C{Validate workspace path};
    C --> D{Validate network policy & domains};
    D --> E{Process toolEnvFile};
    E --> F{Validate capabilityRoot & skills};
    F --> G{Setup SIGTERM/SIGINT handlers};
    G --> H{Create scratch directory};
    H --> I{Spawn child process: worker.mjs};
    I --> J{Pipe stdin/stdout/stderr};
    J --> K{Wait for child process to close};
    K --> L[Exit with status code];
    G -- "SIGTERM/SIGINT" --> M[Set cancelled flag];
    M --> I;
    M --> K;
    I -- "Child process error" --> L;
    I -- "Child process close" --> K;
```
Sources:
* [packages/mcode-harness/launch.mjs:1-47]()

## Tool Executor

The `ToolExecutor` class [packages/mcode-harness/tool-executor.mjs:8-65]() is responsible for managing the execution of tools within the MiniMax Code Harness. It provides a mechanism to execute a specific tool with given input and handles cancellation signals.

Key aspects of `ToolExecutor`:
*   **Initialization**: The constructor takes a `profile` (path to the JSON profile) and an optional `entrypoint` (defaults to `launch.mjs`) [packages/mcode-harness/tool-executor.mjs:13-15]().
*   **`execute` method**: This asynchronous method takes `tool`, `input`, and a `signal` (AbortSignal) as arguments [packages/mcode-harness/tool-executor.mjs:17-57]().
    *   It checks if the transport is closed [packages/mcode-harness/tool-executor.mjs:18]().
    *   It serializes the `tool` and `input` into a JSON request and checks if its byte length exceeds a defined limit (16MB) [packages/mcode-harness/tool-executor.mjs:20-21]().
    *   It spawns a child process using `process.execPath` and the `entrypoint` script, passing the `profile` as an argument [packages/mcode-harness/tool-executor.mjs:22-25]().
    *   It attaches an `abort` event listener to the provided `signal` to kill the child process if cancellation is requested [packages/mcode-harness/tool-executor.mjs:31]().
    *   It pipes the JSON request to the child's `stdin` and collects `stdout` [packages/mcode-harness/tool-executor.mjs:41]().
    *   It waits for the child process to close and then parses its `stdout` as a JSON result [packages/mcode-harness/tool-executor.mjs:44-48]().
    *   It validates the structure of the tool's result and checks the exit code for errors [packages/mcode-harness/tool-executor.mjs:48-51]().
*   **`close` method**: This method marks the transport as closed, stops all active tool calls, and waits for them to settle [packages/mcode-harness/tool-executor.mjs:59-64]().

### Tool Execution Flow

```mermaid
graph TD
    A[ToolExecutor.execute(tool, input, signal)] --> B{Is transport closed?};
    B -- Yes --> C[Throw Error];
    B -- No --> D{Serialize tool & input};
    D --> E{Check input size limit};
    E -- Exceeds --> C;
    E -- OK --> F[Spawn child process (launch.mjs)];
    F --> G{Add to active calls};
    G --> H{Attach signal listener for abort};
    H --> I{Pipe input to child.stdin};
    I --> J{Collect child.stdout};
    J --> K{Wait for child process to close};
    K --> L{Check for errors/aborted signal};
    L -- Error/Aborted --> M[Throw Error];
    L -- OK --> N{Parse child.stdout as JSON result};
    N --> O{Validate result structure};
    O -- Invalid --> M;
    O -- Valid --> P[Return result];
    G -- "Signal abort" --> Q[Kill child process];
    Q --> K;
    R[ToolExecutor.close()] --> S{Set closed flag};
    S --> T{Stop all active calls};
    T --> U[Wait for all calls to settle];
```
Sources:
* [packages/mcode-harness/tool-executor.mjs:8-65]()

## Snapshot and Cancellation Behavior

The MiniMax Code Harness implements specific behaviors for snapshots and cancellation to ensure secure and reliable execution.

### Snapshot Behavior

The `snapshot.test.mjs` [packages/mcode-harness/snapshot.test.mjs:1-74]() demonstrates the immutability of snapshots and the protection of sensitive directories.
*   **Protected Directories**: The harness can be configured with `protectedDirs` [packages/mcode-harness/snapshot.test.mjs:35](). Attempts to modify files within these directories (e.g., `attachment.txt`, `proof.sh`) are prevented [packages/mcode-harness/snapshot.test.mjs:51-53]().
*   **Capability Root**: The `capabilityRoot` defines a directory from which skills and attachments can be read [packages/mcode-harness/snapshot.test.mjs:35](). Files outside this root, especially in protected ancestors, are not accessible to the tool executor [packages/mcode-harness/snapshot.test.mjs:54]().
*   **Immutable Filesystem**: The tests verify that even if a tool attempts to write to a file within the `capabilityRoot` or change permissions, the original state remains unchanged after execution [packages/mcode-harness/snapshot.test.mjs:64-66]().

### Cancellation Behavior

The `cancellation.test.mjs` [packages/mcode-harness/cancellation.test.mjs:1-62]() verifies that cancellation signals (`SIGTERM`) are propagated correctly to child processes and that resources are cleaned up.
*   **Signal Propagation**: When a cancellation signal is received by the `launch.mjs` process, it propagates `SIGTERM` to its child process [packages/mcode-harness/launch.mjs:37]().
*   **Graceful Shutdown**: The tests simulate a long-running process with parent and child components. Upon cancellation, both the parent and child processes are expected to stop writing to their respective tick files, and no further writes should occur after a delay, indicating successful termination [packages/mcode-harness/cancellation.test.mjs:57-60]().
*   **Resource Cleanup**: The test ensures that temporary directories and files created during execution are removed after the test, even if cancellation occurs [packages/mcode-harness/cancellation.test.mjs:21-23]().

### Snapshot and Cancellation Interaction

```mermaid
graph TD
    A[Runtime Daemon] --> B[ToolExecutor.execute()];
    B --> C[launch.mjs];
    C --> D[worker.mjs (tool execution)];

    subgraph Snapshot Protection
        D -- "Attempt write to protectedDir" --> E{Filesystem check};
        E -- "Denied" --> F[Error/No change];
        D -- "Attempt read outside capabilityRoot" --> E;
        E -- "Denied" --> F;
    end

    subgraph Cancellation Flow
        B -- "AbortSignal.abort()" --> G[ToolExecutor sends SIGTERM to launch.mjs];
        C -- "Receives SIGTERM" --> H[launch.mjs sends SIGTERM to worker.mjs];
        D -- "Receives SIGTERM" --> I[worker.mjs terminates];
        H --> J[launch.mjs terminates];
        J --> K[ToolExecutor resolves with cancellation error];
    end
```
Sources:
* [packages/mcode-harness/launch.mjs:37-38]()
* [packages/mcode-harness/snapshot.test.mjs:1-74]()
* [packages/mcode-harness/cancellation.test.mjs:1-62]()

## Harness Catalog Generation

The harness catalog is a crucial component that registers available harnesses and their configurations within OpenAgentCore. It is automatically generated by the `scripts/generate-harness-catalog.py` script [scripts/generate-harness-catalog.py:1-151]().

### Catalog Structure

The catalog is defined in `internal/harnessconfig/builtin/catalog.json`. Each entry in this JSON file specifies:
*   `kind`: A unique identifier for the harness (e.g., `mcode`) [scripts/generate-harness-catalog.py:27]().
*   `label`: A human-readable display name (e.g., "MiniMax Code") [scripts/generate-harness-catalog.py:33]().
*   `configuration`: The Go package path for its configuration declaration (e.g., `mcode.Configuration`) [scripts/generate-harness-catalog.py:29]().
*   `profile`: The Go constructor for its Core qualification profile (e.g., `mcodeProfile`) [scripts/generate-harness-catalog.py:31]().

### Generation Process

The `generate-harness-catalog.py` script performs the following actions:
1.  **Loads `catalog.json`**: It reads and validates the `catalog.json` file [scripts/generate-harness-catalog.py:17-36]().
2.  **Generates Go files**:
    *   `internal/harnessconfig/builtin/registry.go`: This file contains a Go map that binds harness `kind`s to their respective `harnessconfig.Configuration` declarations [scripts/generate-harness-catalog.py:78-96](). It also provides functions to look up configurations and list available kinds [scripts/generate-harness-catalog.py:88-101]().
    *   `services/core/internal/engine/catalog_generated.go`: This file defines a `qualified` catalog that maps harness `kind`s to their `Profile` constructors [scripts/generate-harness-catalog.py:106-111]().
3.  **Generates Markdown documentation**:
    *   `contracts/agents-api/harness-catalog.md`: A human-readable table summarizing the registered harnesses, their display names, configuration declarations, and qualification constructors [scripts/generate-harness-catalog.py:112-121]().
    *   `contracts/agents-api/zh/harness-catalog.md`: The Chinese localized version of the documentation [scripts/generate-harness-catalog.py:123-132]().
4.  **Generates TypeScript client types**:
    *   `coreHarnessKinds`: An array of all registered harness kinds [scripts/generate-harness-catalog.py:53]().
    *   `coreHarnessNames`: A record mapping harness kinds to their display names [scripts/generate-harness-catalog.py:54-57]().
    *   `modelProviderProtocols`: An array of supported model provider protocols [scripts/generate-harness-catalog.py:59]().

The `scripts/harness-catalog/main.go` tool is used to project adapter-owned provider declarations and the model-provider protocol vocabulary for tooling [scripts/harness-catalog/main.go:1-37](). This ensures that the client-side and core components are aware of the capabilities and requirements of each harness.

### Harness Catalog Generation Flow

```mermaid
graph TD
    A[catalog.json] --> B[generate-harness-catalog.py];
    B --> C[internal/harnessconfig/builtin/registry.go];
    B --> D[services/core/internal/engine/catalog_generated.go];
    B --> E[contracts/agents-api/harness-catalog.md];
    B --> F[contracts/agents-api/zh/harness-catalog.md];
    B --> G[Client TypeScript types];

    H[scripts/harness-catalog/main.go] --> I{Query builtin.Kinds()};
    I --> J{Query builtin.Configuration()};
    J --> K[Generate provider declarations JSON];
    K --> L[Tooling/Client consumption];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#bcf,stroke:#333,stroke-width:2px;
    style D fill:#bcf,stroke:#333,stroke-width:2px;
    style E fill:#cde,stroke:#333,stroke-width:2px;
    style F fill:#cde,stroke:#333,stroke-width:2px;
    style G fill:#def,stroke:#333,stroke-width:2px;
    style K fill:#fcc,stroke:#333,stroke-width:2px;
```
Sources:
* [scripts/generate-harness-catalog.py:1-151]()
* [contracts/agents-api/harness-catalog.md:1-12]()
* [scripts/harness-catalog/main.go:1-37]()
* [scripts/harness-catalog/main_test.go:1-27]()

---

# Page: Public Contracts and Client SDK

# Public Contracts and Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/index.md](contracts/agents-api/index.md)
- [contracts/agents-api/runtime.openapi.yaml](contracts/agents-api/runtime.openapi.yaml)
- [contracts/agents-api/v1/events.go](contracts/agents-api/v1/events.go)
- [contracts/agents-api/v1/events_test.go](contracts/agents-api/v1/events_test.go)
- [contracts/agents-api/zh/index.md](contracts/agents-api/zh/index.md)
- [packages/agents-client/src/admin-client.test.ts](packages/agents-client/src/admin-client.test.ts)
- [packages/agents-client/src/admin-client.ts](packages/agents-client/src/admin-client.ts)
- [packages/agents-client/src/admin-projection.ts](packages/agents-client/src/admin-projection.ts)
- [packages/agents-client/src/admin-types.ts](packages/agents-client/src/admin-types.ts)
- [packages/agents-client/src/index.ts](packages/agents-client/src/index.ts)
- [packages/agents-client/src/provider-observations.test.ts](packages/agents-client/src/provider-observations.test.ts)
- [packages/agents-client/src/types.ts](packages/agents-client/src/types.ts)
- [scripts/generate-public-api.py](scripts/generate-public-api.py)
- [scripts/generate-public-api.test.py](scripts/generate-public-api.test.py)
- [services/core/internal/api/core_errors.go](services/core/internal/api/core_errors.go)
- [services/core/internal/api/core_metrics.go](services/core/internal/api/core_metrics.go)
- [services/core/internal/api/installation.go](services/core/internal/api/installation.go)
- [services/core/internal/processconfig/config.go](services/core/internal/processconfig/config.go)
- [services/core/internal/processconfig/config_test.go](services/core/internal/processconfig/config_test.go)

</details>



This page provides a high-level overview of the public contracts that define the OpenAgentCore API, primarily focusing on the Agents API specification. It also introduces the TypeScript `agents-client` package, which facilitates interaction with these APIs. Detailed information on each topic is provided in linked child pages.

## Agents API (/v1) Specification

The Agents API specification defines the primary interface for interacting with OpenAgentCore. It is based on a pinned version of the upstream OpenAI Agents API, ensuring compatibility and a familiar developer experience. OpenAgentCore extends this specification with its own `x_agents_core` extensions to provide additional functionality.

The specification is managed through a set of files in `contracts/agents-api/` [contracts/agents-api/index.md:9-16]():
- `upstream.json`: Pins the specific version of the `openai-python` SDK used as the baseline [contracts/agents-api/index.md:11]().
- `upstream/openapi.json`: The unmodified official OpenAPI 3.1 specification from OpenAI [contracts/agents-api/index.md:12]().
- `upstream-routes.json`: A normalized inventory of methods and paths generated from the official schema [contracts/agents-api/index.md:13]().
- `openapi.yaml`: The public contract, which includes Core's `x_agents_core` extensions on Agent and Session request/response objects [contracts/agents-api/index.md:14]().
- `go-bindings.json`: Defines Go names, field representations, encoding order, and stored projections for Core's internal use [contracts/agents-api/index.md:15]().

The `make openapi` command regenerates public Go types, Agent request shapes, the route inventory, and the OpenAPI documents [contracts/agents-api/index.md:17](). The `scripts/generate-public-api.py` script is responsible for reading the official source and generating the various API artifacts, including the TypeScript client types [scripts/generate-public-api.py:1-16]().

Core aims to support the complete OpenAI Agents API as pinned, with any known differences and open gaps documented [contracts/agents-api/index.md:5](). Core's own fields are located within `x_agents_core` [contracts/agents-api/index.md:53]().

For details, see [Agents API (/v1) Specification](#5.1).

### Agents API Generation Process
```mermaid
graph TD
    A["contracts/agents-api/upstream.json"] --> B["scripts/generate-public-api.py"]
    C["contracts/agents-api/upstream/openapi.json"] --> B
    D["contracts/agents-api/go-bindings.json"] --> B
    B -- "Generates" --> E["contracts/agents-api/openapi.yaml"]
    B -- "Generates" --> F["services/core/internal/api/official_shapes.gen.go"]
    B -- "Generates" --> G["packages/agents-client/src/generated/public-api.ts"]
    B -- "Generates" --> H["packages/agents-client/src/generated/core-api.ts"]
    B -- "Generates" --> I["contracts/agents-api/upstream-routes.json"]

    subgraph "OpenAPI Specification"
        E
    end

    subgraph "Go Core Service"
        F
    end

    subgraph "TypeScript Client"
        G
        H
    end

    subgraph "Internal Route Inventory"
        I
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```
Sources:
- [contracts/agents-api/index.md:9-17]()
- [scripts/generate-public-api.py:1-16]()

## `agents-client` TypeScript Package

The `packages/agents-client` TypeScript package provides a client-side interface for interacting with the OpenAgentCore APIs. It includes `client.ts` for the public Agents API, `admin-client.ts` for administrative operations, and `sandbox-client.ts` for sandbox-related interactions.

The package leverages generated types from the public and core API specifications:
- `packages/agents-client/src/generated/public-api.ts`: Contains types, enum values, and field names generated from the public OpenAPI schema [contracts/agents-api/index.md:17]().
- `packages/agents-client/src/generated/core-api.ts`: Contains types projected from the internal `/core/v1` document, importing public types from `public-api.ts` [contracts/agents-api/index.md:17]().

The `AdminClient` [packages/agents-client/src/admin-client.ts:67-72]() provides methods for managing projects, API keys, agents, skills, environment templates, vaults, and sessions, among other administrative tasks [packages/agents-client/src/admin-client.test.ts:26-80](). It uses a `CoreRequester` [packages/agents-client/src/admin-client.ts:71]() to handle HTTP requests to the `/core/v1` endpoint.

The client also includes projections for various API responses, ensuring type safety and consistency. For example, `projectAdminProject` [packages/agents-client/src/admin-projection.ts:37-44]() projects raw API responses into `AdminProject` types.

For details, see [agents-client TypeScript Package](#5.2).

### `agents-client` Structure
```mermaid
graph TD
    A["packages/agents-client/src/index.ts"] --> B["packages/agents-client/src/client.ts"]
    A --> C["packages/agents-client/src/admin-client.ts"]
    A --> D["packages/agents-client/src/sandbox-client.ts"]
    A --> E["packages/agents-client/src/types.ts"]
    A --> F["packages/agents-client/src/generated/public-api.ts"]
    A --> G["packages/agents-client/src/generated/core-api.ts"]

    C --> H["packages/agents-client/src/core-request.ts"]
    C --> I["packages/agents-client/src/admin-projection.ts"]
    C --> J["packages/agents-client/src/session-diagnostics.ts"]

    E --> F
    E --> G

    subgraph "agents-client Package"
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bfb,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#bfb,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#bfb,stroke:#333,stroke-width:2px
```
Sources:
- [packages/agents-client/src/index.ts:1-23]()
- [contracts/agents-api/index.md:17]()
- [packages/agents-client/src/admin-client.ts:67-72]()
- [packages/agents-client/src/admin-client.test.ts:26-80]()
- [packages/agents-client/src/admin-projection.ts:37-44]()

## Error Model and Diagnostics Contracts

OpenAgentCore defines a consistent error model across its APIs. Errors are structured to provide clear information, including a `code`, `message`, `param` (if applicable), and `type` [contracts/agents-api/runtime.openapi.yaml:4-26](). Sensitive details, request echoes, or native provider error text are explicitly excluded from error details [contracts/agents-api/runtime.openapi.yaml:9-12]().

The `agents-client` package includes types for diagnostic information, such as `DiagnosticFailureCode`, `SessionDiagnosticFailure`, and `TurnDiagnostics` [packages/agents-client/src/index.ts:19](). These diagnostics provide insights into session execution, including connection failures, provisioning issues, and timing information for individual turns. Provider observations, such as `last_error_code` and `last_error_error_at` for model configurations, are also part of the diagnostic contracts [packages/agents-client/src/provider-observations.test.ts:4]().

For details, see [Error Model and Diagnostics Contracts](#5.3).

Sources:
- [contracts/agents-api/runtime.openapi.yaml:4-26]()
- [packages/agents-client/src/index.ts:19]()
- [packages/agents-client/src/provider-observations.test.ts:4]()

---

# Page: Agents API (/v1) Specification

# Agents API (/v1) Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/i18n/locales/en/keys.ts](apps/web/src/i18n/locales/en/keys.ts)
- [apps/web/src/i18n/locales/zh-CN/keys.ts](apps/web/src/i18n/locales/zh-CN/keys.ts)
- [contracts/agents-api/execution-tools.md](contracts/agents-api/execution-tools.md)
- [contracts/agents-api/index.md](contracts/agents-api/index.md)
- [contracts/agents-api/runtime.openapi.yaml](contracts/agents-api/runtime.openapi.yaml)
- [contracts/agents-api/v1/events.go](contracts/agents-api/v1/events.go)
- [contracts/agents-api/v1/events_test.go](contracts/agents-api/v1/events_test.go)
- [contracts/agents-api/wire-semantics.md](contracts/agents-api/wire-semantics.md)
- [contracts/agents-api/zh/execution-tools.md](contracts/agents-api/zh/execution-tools.md)
- [contracts/agents-api/zh/index.md](contracts/agents-api/zh/index.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/public-agent-api.md](docs/api/public-agent-api.md)
- [docs/zh/api/index.md](docs/zh/api/index.md)
- [scripts/generate-public-api.py](scripts/generate-public-api.py)
- [scripts/generate-public-api.test.py](scripts/generate-public-api.test.py)
- [services/core/internal/api/core_errors.go](services/core/internal/api/core_errors.go)

</details>



This section **5.1** documents the OpenAI Agents API implementation exposed at the `/v1` HTTP namespace by OpenAgentCore (OAC) Core service. The specification corresponds to an **official pinned baseline** of the upstream OpenAI Agents API v1 [openapi.yaml](contracts/agents-api/openapi.yaml) expanded with OAC Core-specific extensions. This page covers the API contract, generation mechanisms, event and wire semantics, execution tools, and how Core reconciles upstream definitions with its own runtime behaviors.

---

## Purpose and Scope

- The `/v1` Agents API is the **public facing project API namespace** used by business application systems and external clients via the official OpenAI SDK or raw HTTP.
- It mirrors the pinned OpenAI Agents API stable version (SDK v3.13.0, commit `d7c41ef` in `openai-python`) as embedded in OAC.
- Requests require a **Project API key** and the exact route set (58 methods) of that pinned OpenAI version.
- Core injects additional fields in the `x_agents_core` extension namespace on objects like Agent and Session for harness configuration, environment references, and model providers.
- The API supports stateful long-running agent conversations in Sessions, management of reusable Agents, Skills, Vaults, Environment Templates, and Files.
- It includes streaming events, requests idempotency, error semantics, and effective admission of function calls integrated with runtime harnesses.

This page details:

- The **fixed API contract and OpenAPI schema** pinning.
- The **generation flow** that derives Go types, request shapes, and TypeScript client types from the official OpenAPI JSON.
- The **wire protocol and event** structure including response projections and error handling.
- The **execution tool semantics** Core uses internally and exposes externally.
- The **extensions and differences** Core has from upstream OpenAI.

---

## 1. Pinned Official API Contract

OpenAgentCore targets a **specific fixed version** of the OpenAI Agents API pinned to the commit `d7c41ef` of the [openai-python repository `beta/agents` subdirectory](https://github.com/openai/openai-python/tree/d7c41efee1b0802b79f3f88a678ef2052b06e9ce/src/openai/resources/beta/agents) release 3.13.0. The public API routes and operations are stable and consistent with this baseline.

| Artifact                           | Description                                                                                                  |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `contracts/agents-api/upstream.json`          | Pin metadata including SHA-256 checksum of the upstream OpenAPI spec.                                      |
| `contracts/agents-api/upstream/openapi.json`  | Original unmodified OpenAPI 3.1 document from upstream.                                                     |
| `contracts/agents-api/upstream-routes.json`   | Normalized inventory of HTTP methods and paths extracted from the official schema.                          |
| `contracts/agents-api/openapi.yaml`            | The combined official contract with Core's extensions injected under `x_agents_core`.                       |
| `contracts/agents-api/go-bindings.json`        | Defines Go naming, field order, and serialized representations for official and extended types.             |

- The pinned OpenAPI (version 3.1 from `2026-09-10`) covers 58 operations over core resources: Agents, Sessions, Vaults, Files, Skills, Environment Templates, Subagents, Artifacts, Turns, Items.
- Core adds extensions under `x_agents_core` on request/response payloads, keeping the official schema intact and compliant.
- The pinned versions allow regeneration of Go types (`v1/official.gen.go`), request validation shapes, and TypeScript types for strong-typed clients.

This strict version pinning enables precise conformance, compatibility testing, and ensures Core serves exactly that API contract.

---

## 2. API Generation Workflow

The OpenAPI derived artifacts powering the `/v1` API are generated via the `scripts/generate-public-api.py` script.

**Generation flow:**

1. **Load official pinned OpenAPI spec:** Reads `upstream/openapi.json`, verifies SHA-256.
2. **Extract relevant schemas:** Selects Agents, Vaults, Files, Skills and their references including union types and nullable fields.
3. **Validate and enforce schema constraints:** Ensures required fields, object projections, and discriminators are preserved.
4. **Produce Go binding types:** Generates `services/core/internal/api/v1/official.gen.go` with types like `CreateAgentParams`, `UpdateAgentParams`, `SessionAgentConfigParam` carefully mapped.
5. **Generate request shape validation:** Outputs Go shapes checked during API request admission logic.
6. **Create TypeScript client types:** Emits TypeScript schemas in `packages/agents-client/src/generated/public-api.ts` for the public Agents API.
7. **Extract route inventory:** Updates `upstream-routes.json` to list valid HTTP method/path mappings.

This automated generation ensures consistency and up-to-date API shapes aligned with the pinned official spec plus Core's extensions.

```mermaid
flowchart LR
  A["upstream/openapi.json"] --> B["generate-public-api.py"]
  B --> C["Validate schemas and extract selected resources"]
  C --> D["Generate Go official types (official.gen.go)"]
  C --> E["Generate Go request shapes (official_shapes.gen.go)"]
  C --> F["Generate TypeScript client typedefs (public-api.ts)"]
  B --> G["Update route inventory (upstream-routes.json)"]
```

Sources: `scripts/generate-public-api.py:1-158`()

---

## 3. HTTP Namespace `/v1` and Authentication

The `/v1` namespace is one of three namespaces served by Core, dedicated solely to the public Agents API.

| Namespace | Caller | Credential | Contents | Reference |
| --------- | ------ | ---------- | -------- | --------- |
| `/v1`     | Applications, official OpenAI SDK | Project API key | Fixed 58 Agents API methods and paths, with Core extensions under `x_agents_core`. | [docs/api/index.md](docs/api/index.md#lines-7-18) |

- Calls must include a **project API key** bound to a project; using keys for other namespaces leads to 401 Unauthorized.
- To call beta routes such as `/agents` or `/vaults`, the client includes header: `OpenAI-Beta: agents=v1`.
- Core performs strict authorization, ensures project isolation of resources.
- Web and server proxy routes forward `/v1` calls transparently to Core.

```mermaid
graph LR
  Browser -- "Project API Key + OpenAI-Beta header" --> Core[/v1 API Layer/]
  Core --> Auth[Credential Validation: Project API Key]
  Auth --> Dispatch["Route Dispatcher dispatches to handlers"]
  Dispatch --> Handlers[[Handlers implement Agents API]]
```

Sources: `docs/api/index.md:5-16`(), `docs/zh/api/index.md:7-18`()

---

## 4. Resource Coverage and API Operations

Core implements the pinned 58-method Agents API covering these key resources:

| Resource              | Operations supported                   | Coverage status          | Contract link         |
| --------------------- | ------------------------------------ | ----------------------- | ---------------------|
| Agents                | create, retrieve, update, list, delete | Fully implemented       | [Agents](contracts/agents-api/wire-semantics.md#agents) |
| Sessions              | create (JSON or stream), retrieve, update, list, delete | Fully implemented       | [Sessions](contracts/agents-api/wire-semantics.md#sessions) |
| Session events        | create, stream                       | Partial (live only streaming, messages+images, cancel, function results) | [Sessions, events and history](contracts/agents-api/sessions-events.md) |
| Turns                 | retrieve, list                      | Fully implemented (root turns only) | [Turns and Items](contracts/agents-api/sessions-events.md#turns-and-items) |
| Items                 | list                               | Partial (some native variants not projected) | [Turns and Items](contracts/agents-api/sessions-events.md#turns-and-items) |
| Artifacts             | retrieve, list, delete, content    | Fully implemented                | [Environment files and Artifacts](contracts/agents-api/environment-files.md) |
| Subagents             | retrieve, list; items and turns    | Partial (read-only child work only) | [Subagents](contracts/agents-api/subagents.md) |
| Environments          | retrieve                         | Fully implemented (Session scoping)             | [Environments](contracts/agents-api/environments.md)               |
| Environment Templates | create, retrieve, update, list, delete | Fully implemented            | [Environment Templates](contracts/agents-api/environments.md#templates) |
| Vaults                | create, retrieve, list, delete      | Fully implemented                | [Vaults and Credentials](contracts/agents-api/vaults.md)        |
| Vault Credentials     | create, retrieve, update, list, delete | Partially supported (supports static_bearer and mcp_oauth) | [Vaults and Credentials](contracts/agents-api/vaults.md) |
| Files                 | create, retrieve, list, delete, content | Partially supported (e.g. content download restricted) | [Files and Skills](contracts/agents-api/source-files.md) |

Core also supports **idempotency keys** for session creation and event sending to guarantee repeatable behavior on retries.

---

## 5. Core Extensions in `x_agents_core`

Core injects additional metadata and control fields under a documented `x_agents_core` JSON object in agent and session related request and response objects, allowing the integration of Core-specific features transparently alongside upstream protocol.

Key extensions include:

| Field              | Present on                     | Description                                   |
| ------------------ | ----------------------------- | ---------------------------------------------|
| `harness`          | Agent, Session inline agent   | Indicates runtime harness type: e.g., `codex`, `claude_sdk`, `mcode` |
| `model_provider`   | Agent, Session config         | Model provider selection metadata             |
| `harness_config`   | Agent                        | Additional harness options                      |
| `environment`      | Agent, Session config         | Environment references for runtime execution   |
| `installation`     | Session (read-only)            | Installation details binding to Core deployment|

This extension area enables Core to maintain its internal runtime and environment orchestration while fully supporting upstream requests.

---

## 6. Event Semantics and Streaming

### Event Types and Terminal State

Agents API supports **session event streams** delivering JSON-encoded `SessionEvent` objects via SSE GET `/agents/sessions/{id}/events`.

- Terminal turn events (`agent.session.turn.completed`, `agent.session.turn.failed`, `agent.session.turn.cancelled`) signal turn conclusion.
- Intermediate item events indicate additions (`agent.session.turn.item.added`) and completion (`agent.session.turn.item.done`) of message items.

The Core `v1.SessionEvent` JSON marshaller serializes event objects conditionally:

- Includes nullable `usage` only for terminal turn events.
- Includes nullable `output_index` on Item events.
- Nullifies `session_id` on subagent events naming the Subagent session instead.
- Supports nullable `turn_id` for Environment-related events.

```mermaid
flowchart TB
  subgraph Event stream (SSE)
    A["SessionEvent (agent.session.turn.completed / .failed / .cancelled)"] -->|Include nullable TokenUsage| B["Client"]
    C["SessionEvent (agent.session.turn.item.added / .done)"] -->|Include nullable output_index| B
    D["SessionEvent (agent.session.environment.*)"] -->|Include nullable turn_id| B
    E["SessionEvent (agent.session.subagent.*)"] -->|session_id removed| B
  end
```

Sources: `contracts/agents-api/v1/events.go:1-62`()

---

## 7. Execution Tools and Functions

Agents define **tools** for application functions, controls, and managed communication platforms (MCPs), declared in saved Agent configurations and used at runtime in Sessions.

### Admission and Validation

- Saving an Agent persists every pinned tool definition unconditionally.
- On Session creation, Core **resolves and validates** those declarations against the harness's capabilities profile.
- Invalid or conflicting definitions result in 400 error `unsupported_or_invalid_configuration`.
- The runtime environment must advertise the capability to the dispatcher before supporting an operation.

### Function Declarations

- Functions specify `name`, `description`, JSON Schema `parameters`.
- Deferring loading marks functions as lazy-loaded, requiring a special `tool_search` tool to trigger discovery.
- Sessions hold an immutable snapshot of these definitions.

### Function Results and Recovery

- Caller sends input events reporting `tool_result` with outcome and optional error.
- Results confirm or reject pending function calls atomically.
- Pending functions are visible in Session reads and SSE events as required actions until settled.
- After restarts or stream loss, clients read the Session state to reconcile outstanding calls.
- Core never replays or auto-reexecutes results; manual recovery relies on persistent identifiers.

### Structured Output

- Agents specify output schemas via `text.format` using JSON Schema `type: object`.
- Core requires harness and runtime capabilities for structured output support.
- The Claude SDK adapter passes `outputFormat` parameters to its native tools for validation.
- Output is streamed as one delta in official sequences.

```mermaid
classDiagram
  class Agent {
    +tools: Tool[]
    +text.format: OutputFormat
  }
  class Session {
    +toolResults: ToolResult[]
    +requiredActions: RequiredAction[]
  }
  class Tool {
    +name: string
    +description: string
    +parameters: JSONSchema
    +deferLoading: bool
  }
  class ToolResult {
    +turnID: string
    +callID: string
    +success: bool
    +error: string?
    +output: string?
  }
  Agent "1" --> "*" Tool
  Session "1" --> "*" ToolResult
  Session "1" --> "*" RequiredAction
```

Sources: `contracts/agents-api/execution-tools.md:1-51`()

---

## 8. Differences from Upstream OpenAI

Core respects the official contract but documents these explicit protocol and behavioral differences:

| Aspect                    | Core Behavior                                           | OpenAI Service Behavior                                     |
| ------------------------- | ------------------------------------------------------ | ----------------------------------------------------------- |
| Agents auth error `code`  | Can be null                                            | Non-null                                                    |
| Files empty page IDs      | `first_id` and `last_id` → null                        | Non-null                                                    |
| File `expires_at`, `status_details` | Nullable                                             | Non-null                                                    |
| List traversal            | Deleted cursor returns 404                            | Continues pagination                                        |
| Idempotency               | Same `Idempotency-Key` re-creates same Session       | Creates new Session                                         |
| Session `agent.tools`     | Omits `tool_search` declaration                       | Includes `tool_search` by default                           |
| Event streaming           | SSE live only; no asynchronous admission simulation  | Simulates async admission window                            |
| Duplicate query keys      | Some routes keep local unsupported error code         | May reject with 400                                         |

Clients must adapt accordingly. Full documented diff list is in the coverage ledger.

---

## 9. Natural Language Space to Code Entities

This diagram maps key exposed system names in the `/v1` Agents API natural language space to their concrete code entity implementations primarily in Go, to assist developers linking documentation to code.

```mermaid
flowchart LR
  subgraph Natural Language Space
    NL_Agents["Agents API (/v1)"]
    NL_Sessions["Sessions/Turns/Items"]
    NL_Events["Session Events"]
    NL_Tools["Execution Tools"]
  end

  subgraph Code Entity Space
    CE_APILayer["services/core/internal/api/v1/handlers.go"]
    CE_Types["services/core/internal/api/v1/official.gen.go"]
    CE_Events["contracts/agents-api/v1/events.go"]
    CE_ExecTools["contracts/agents-api/execution-tools.md"]
    CE_GenScript["scripts/generate-public-api.py"]
  end

  NL_Agents -->|HTTP Dispatcher| CE_APILayer
  NL_Agents -->|Data Types| CE_Types
  NL_Sessions -->|Streaming and Events| CE_Events
  NL_Events -->|Event Definitions| CE_Events
  NL_Tools -->|Contracts and Validation| CE_ExecTools
  CE_APILayer -->|Shape Validations / Type Generation| CE_GenScript

  style NL_Agents fill:#f9f,stroke:#333,stroke-width:1px
  style NL_Sessions fill:#ff9,stroke:#333,stroke-width:1px
  style NL_Events fill:#9ff,stroke:#333,stroke-width:1px
  style NL_Tools fill:#f99,stroke:#333,stroke-width:1px
```

---

## 10. Data Flow Overview in `/v1` API

Core’s internal data flow for a typical API request is summarized:

```mermaid
sequenceDiagram
  participant Client as Client App or OpenAI SDK
  participant CoreAPI as Core /v1 API Layer
  participant Auth as Credential Authenticator
  participant Validator as Request Validator (shapes)
  participant Dispatch as Route Dispatcher
  participant Engine as Core Execution Engine
  participant DB as Persistence (PostgreSQL)
  participant Runtime as Runtime Daemon (Harnesses)

  Client->>CoreAPI: HTTP request + Project API Key
  CoreAPI->>Auth: Validate credentials
  Auth-->>CoreAPI: Valid/Invalid
  CoreAPI->>Validator: Validate request body (e.g., CreateAgentParams)
  Validator-->>CoreAPI: Valid/Invalid
  CoreAPI->>Dispatch: Route to handler function
  Dispatch->>Engine: Execute handler logic
  Engine->>DB: Query or update resource state
  DB-->>Engine: DB response
  Engine->>Runtime: Dispatch runtime actions if needed
  Runtime-->>Engine: Execution state
  Engine-->>CoreAPI: Construct response (+x_agents_core fields)
  CoreAPI-->>Client: HTTP response JSON payload
```

---

# Summary

The Agents API `/v1` namespace in OpenAgentCore is a tightly controlled, **protocol-first, pinned version** of the upstream OpenAI Agents API extended with Core-specific features. It is generated automatically from authoritative OpenAPI artifacts, supports rich agent session semantics including streaming events, race-free idempotent operations, structured output, and application function tools. Core carefully governs request admission, runtime dispatch, and data persistence under this pinned schema for maximum compatibility with official clients and SDKs while enabling its powerful multi-harness execution environment.

---

# References and Further Reading

- [Agents API coverage ledger (English)](contracts/agents-api/index.md)
- [Agents API coverage ledger (Chinese)](contracts/agents-api/zh/index.md)
- [Agents API guide - how to call and use](docs/api/public-agent-api.md)
- [API namespaces and credentials](docs/api/index.md)
- [Execution tools contract](contracts/agents-api/execution-tools.md)
- [Wire semantics and protocol](contracts/agents-api/wire-semantics.md)
- [Session events and streaming](contracts/agents-api/sessions-events.md)
- [Schema generation script](scripts/generate-public-api.py)
- [Session event marshalling code](contracts/agents-api/v1/events.go)

---

Sources:  
`contracts/agents-api/zh/index.md:1-86`(),  
`contracts/agents-api/index.md:1-39`(),  
`docs/api/index.md:1-26`(),  
`docs/zh/api/index.md:1-28`(),  
`docs/api/public-agent-api.md:1-145`(),  
`scripts/generate-public-api.py:1-158`(),  
`contracts/agents-api/v1/events.go:1-62`(),  
`contracts/agents-api/execution-tools.md:1-51`()

---

# Page: agents-client TypeScript Package

# 5.2 agents-client TypeScript Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/data/core-metrics.mjs](apps/web/e2e/data/core-metrics.mjs)
- [packages/agents-client/src/admin-client.test.ts](packages/agents-client/src/admin-client.test.ts)
- [packages/agents-client/src/admin-client.ts](packages/agents-client/src/admin-client.ts)
- [packages/agents-client/src/admin-projection.ts](packages/agents-client/src/admin-projection.ts)
- [packages/agents-client/src/admin-types.ts](packages/agents-client/src/admin-types.ts)
- [packages/agents-client/src/client.test.ts](packages/agents-client/src/client.test.ts)
- [packages/agents-client/src/client.ts](packages/agents-client/src/client.ts)
- [packages/agents-client/src/core-metrics.test.ts](packages/agents-client/src/core-metrics.test.ts)
- [packages/agents-client/src/core-metrics.ts](packages/agents-client/src/core-metrics.ts)
- [packages/agents-client/src/execution-configuration-projection.ts](packages/agents-client/src/execution-configuration-projection.ts)
- [packages/agents-client/src/execution-configuration.test.ts](packages/agents-client/src/execution-configuration.test.ts)
- [packages/agents-client/src/index.ts](packages/agents-client/src/index.ts)
- [packages/agents-client/src/protocol-types.test.ts](packages/agents-client/src/protocol-types.test.ts)
- [packages/agents-client/src/provider-observations.test.ts](packages/agents-client/src/provider-observations.test.ts)
- [packages/agents-client/src/sandbox-client.test.ts](packages/agents-client/src/sandbox-client.test.ts)
- [packages/agents-client/src/sandbox-client.ts](packages/agents-client/src/sandbox-client.ts)
- [packages/agents-client/src/saved-agent-defaults.test.ts](packages/agents-client/src/saved-agent-defaults.test.ts)
- [packages/agents-client/src/types.ts](packages/agents-client/src/types.ts)
- [services/core/internal/api/core_metrics.go](services/core/internal/api/core_metrics.go)
- [services/core/internal/api/installation.go](services/core/internal/api/installation.go)
- [services/core/internal/api/sandbox_manager.go](services/core/internal/api/sandbox_manager.go)
- [services/core/internal/processconfig/config.go](services/core/internal/processconfig/config.go)
- [services/core/internal/processconfig/config_test.go](services/core/internal/processconfig/config_test.go)

</details>



The `agents-client` TypeScript package provides the client-side SDK for interacting with the OpenAgentCore backend services, specifically covering the core agent session API as well as administrative and sandbox management APIs. This package implements strongly-typed HTTP clients, response projection and validation logic, error handling, and various utility types and classes. It acts as the primary software development interface for web and server applications that communicate with OpenAgentCore.

This section explores the central components of the `agents-client` package, including:

- The main agent session client (`client.ts`) for runtime interactions.
- The administrative client (`admin-client.ts`) for Core administration APIs.
- The sandbox client (`sandbox-client.ts`) for node and sandbox environment management.
- The generated core API types and resource projections ensuring strict data shape validation.
- Diagnostic tools for session and runtime error reporting.

This is a LEAF page focusing on detailed TypeScript code structures, implementation mechanics, and data flow.

---

## 5.2.1 Purpose and Scope

The `agents-client` package assumes responsibility for:

- Abstracting HTTP communication to OpenAgentCore services.
- Parsing and validating HTTP JSON responses strictly using "projection" functions to protect against malformed or unexpected data.
- Providing developer-friendly TypeScript types preserving API contract fidelity.
- Wrapping request and response patterns into reusable, composable classes.
- Presenting domain-specific models such as Agents, Sessions, Turns, Sandbox nodes, and Deployments with type safety.
- Exposing error types enriched with protocol-level details.
- Supporting diagnostic insights and telemetry related to session execution and sandbox runtime.
  
The package is designed to be both a browser-compatible and Node.js-compatible client for OpenAgentCore APIs.

---

## 5.2.2 Client.ts — Core Agents API Client

The `client.ts` module defines the core runtime API client class `OpenAIAgentsClient` and the key error classes used throughout the package.

### Key Classes and Interfaces

- **`OpenAIAgentsClient`**: The main class representing the tenant-scoped HTTP client to the `/v1` Agents API. It provides methods for CRUD operations on Agents, Sessions including session streaming, Turns, Items, Vaults, Environment Templates, and Skills.

- **`AgentCoreError`**: A specialized error class carrying fields like HTTP status code, error code, parameter name, error type, and additional detailed diagnostic information. This class is used to encapsulate structured API error responses.

- **`CreationStreamRetryError`**: A subclass of `AgentCoreError` used specifically for signaling an empty event stream response on repeated session creation attempts with the same idempotency key.

### Data Projection and Validation

`client.ts` relies heavily on projection utility functions imported from modules such as `response-projection.ts` that enforce exact field presence and type checks. Functions use guard predicates like `isRecord`, `isOneOf`, and `schemaFields` ensuring that only valid API responses are admitted.

### Data Flow

- Requests are sent using the `fetch` API with proper token-based authorization headers.
- JSON responses are passed to projection functions that verify and convert raw dynamic data into typed client-visible objects.
- Creation calls support retry semantics with explicit signaling of idempotency conflicts using `CreationStreamRetryError`.
- Streams for session creation event delivery are decoded and parsed to provide event batches to clients.

### Example Client Interaction

```ts
const client = new OpenAIAgentsClient({ baseUrl: "https://core.example/v1", token: "tenant-key" });
const sessions = await client.listSessions({ limit: 10 });
await client.createSession({ agentId: "agent1" });
```

This client also internally imports and re-exports system-wide types (`types.ts`) for use by external TypeScript projects.

Sources: `packages/agents-client/src/client.ts:1-189`(), `packages/agents-client/src/client.test.ts:1-209`()

---

## 5.2.3 Admin-Client.ts — Core /core/v1 Administration API Client

The `admin-client.ts` module implements `AdminClient`, a robust HTTP client targeting the OpenAgentCore administration endpoints under `/core/v1`.

### Responsibilities

- Access administrative resources like projects, API keys, audit logs, runtime observations, harnesses, environment templates, skills, sessions, vaults, executor credentials, and more.
- Perform safe request building including URL composition with encoding, query filtering, and path segment escaping.
- Receive and verify HTTP JSON payloads rigorously via projection functions imported from `admin-projection.ts`.
- Provide convenience methods for creating, renaming, archiving resources, and issuing/revoking credential tokens.

### Implementation Details

- Uses a private `CoreRequester` instance (from `core-request.ts`) that executes HTTP requests with authentication headers.
- Projection utilities are used throughout to decode server JSON responses into strongly typed administrative types.
- Enforces API contract via strict field presence and type validation, failing with `AgentCoreError` upon mismatches.
- Supports artifact content download as blobs for large binary resources.
- Paging and filtering logic is embedded in URI query string construction methods.
  
### Typical Usage

```ts
const admin = new AdminClient({ baseUrl: "/core/v1", adminToken: "core-key" });
const projects = await admin.listProjects();
const newProject = await admin.createProject({ name: "My Project" });
await admin.archiveProject(newProject.id);
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant AdminClient
    participant CoreRequester
    participant CoreHTTPAPI as "/core/v1 API"
    
    AdminClient->>CoreRequester: Compose HTTP request with method, path, body
    CoreRequester->>CoreHTTPAPI: send HTTP request
    CoreHTTPAPI-->>CoreRequester: JSON response or error
    CoreRequester-->>AdminClient: raw JSON response
    AdminClient->>AdminClient: Project response using admin-projection.ts
    AdminClient-->>Caller: typed result or AgentCoreError
```

Sources: `packages/agents-client/src/admin-client.ts:1-114`(), `packages/agents-client/src/admin-client.test.ts:1-80`(), `packages/agents-client/src/admin-projection.ts:1-97`()

---

## 5.2.4 Sandbox-Client.ts — Sandbox Management Client

`sandbox-client.ts` defines types and a dedicated client class abstraction for interacting with sandbox nodes, deployments, enrollments, and rollouts managed by the Core sandbox subsystem.

### Key Concepts and Types

- **SandboxProvider**: Enumerates known sandbox provider kinds as declared in the deployment contract.
- **SandboxNode, SandboxNodeDetail, SandboxAllocation, SandboxDeployment**: Typed interfaces modeling node status, details, resource allocation, and deployment configuration.
- **SandboxEnrollmentToken**: Represents a one-time enrollment command for nodes.
- **SandboxReset / StartSandboxReset**: Types modeling sandbox reset requests and reset state.
- **Diagnostics**: Sandbox node readiness diagnostics modeled with normalized codes.

### Client Implementation

- Client verifies server responses with deep schema checks using projection helpers `members`, `valid`, and field presence validation.
- Sandbox-related data is read from `/core/v1` sandbox management endpoints.
- Handles deployment creation, updates, node listing, node details retrieval, allocation listing, reset operations, and rollout status queries.
- Error responses are raised as `AgentCoreError` with standard invalid response detection.

### Data Validation

Strict validation functions require unknown values to have fields exactly matching allowed schema. This ensures resilience against protocol drift or malicious responses.

### Example Types Snippet

```ts
export type SandboxNode = Node;
export type SandboxDeployment = Omit<DeploymentView, "provider" | "configuration" | "metadata"> & { provider: SandboxProvider | ""; configuration?: SandboxE2BConfiguration };
export interface SandboxE2BConfiguration { template?: string; api_url?: string; domain?: string }
```

### Data Flow Diagram Bridging Natural Language Sandbox Concepts to Code Entities

```mermaid
graph TB
    NaturalLanguageSandboxNode["Sandbox Node (Natural Language)"]
    CodeEntityNode["SandboxNode (TypeScript type)"]
    NaturalLanguageDeployment["Sandbox Deployment (Concept)"]
    CodeEntityDeployment["SandboxDeployment (TypeScript type)"]
    NaturalLanguageEnrollment["Node Enrollment Token"]
    CodeEntityEnrollment["SandboxEnrollmentToken (TypeScript)"]
    NaturalLanguageReset["Sandbox Reset Request"]
    CodeEntityReset["SandboxReset / StartSandboxReset types"]

    NaturalLanguageSandboxNode --> CodeEntityNode
    NaturalLanguageDeployment --> CodeEntityDeployment
    NaturalLanguageEnrollment --> CodeEntityEnrollment
    NaturalLanguageReset --> CodeEntityReset
```

Sources: `packages/agents-client/src/sandbox-client.ts:1-102`(), `packages/agents-client/src/sandbox-client.test.ts:1-95`()

---

## 5.2.5 Generated Core-API Types and Projections

The package includes generated schema types from OpenAPI definitions for both public agent APIs and internal core administration APIs:

- Located in `./generated/core-api.ts` and `./generated/public-api.ts`.
- These type files are the authoritative source for fields, values, enum sets, and structural contracts.
- The client applies validation functions over raw JSON using projection helpers:
  - `exactFields`, `onlyFields`, `schemaFields` ensure shape correctness.
  - `isRecord`, `isOneOf`, `isNonnegativeInteger` assert type predicates.
  - UUID validation with `canonicalUuid`.
- Projections applied in runtime functions parse and reject server data early if malformed.

Projection functions wrap the raw data and return strongly typed objects ready for developer consumption, guarding against protocol inconsistencies or server bugs.

Several helper projection modules like `admin-projection.ts`, `deployment-contract.ts`, and `response-projection.ts` centralize this logic.

---

## 5.2.6 Session Diagnostics

The `agents-client` package provides diagnostic utilities and types that encapsulate runtime session metadata, error observations, and diagnostic failure codes.

- Diagnostic components derive from Core session runtime states and errors.
- Diagnostic failure codes help clients distinguish between transient failures, provisioning issues, and hard failures.
- The client offers projection functions to parse diagnostic payloads in session event streams.
- Diagnostics facilitate telemetry, monitoring, and improved error tracking for sessions and turns.

This information integrates closely with session lifecycle management in the `OpenAIAgentsClient` class and aids in UI and developer debugging experiences.

---

## 5.2.7 Data Flow Overview Diagram: From Natural Language Domain to Code Entities in `agents-client`

```mermaid
graph TB
    NaturalLanguageSessions["Sessions"]
    NaturalLanguageTurns["Turns"]
    NaturalLanguageItems["Items"]
    NaturalLanguageAgents["Agents"]
    NaturalLanguageSandbox["Sandbox & Nodes"]
    NaturalLanguageAdmin["System Administration"]

    CodeEntityClients["clients OpenAIAgentsClient, AdminClient, SandboxAdminClient"]
    CodeEntityTypes["Types and Projections (SavedAgent, Session, Turn, SandboxNode, Deployment, Project, APIKey, Vault)"]
    CodeEntityErrors["Errors: AgentCoreError, CreationStreamRetryError"]

    NaturalLanguageSessions --> CodeEntityTypes
    NaturalLanguageTurns --> CodeEntityTypes
    NaturalLanguageItems --> CodeEntityTypes
    NaturalLanguageAgents --> CodeEntityTypes
    NaturalLanguageSandbox --> CodeEntityTypes
    NaturalLanguageAdmin --> CodeEntityTypes

    CodeEntityClients --> CodeEntityTypes
    CodeEntityClients --> CodeEntityErrors

    NaturalLanguageSessions --> CodeEntityClients
    NaturalLanguageAdmin --> CodeEntityClients
    NaturalLanguageSandbox --> CodeEntityClients
```

---

## 5.2.8 Summary

The `agents-client` TypeScript package serves as the official typed client SDK for OpenAgentCore’s API surface, including agent sessions, sandbox management, and administration. It rigorously enforces the API contract via projection functions, provides rich error semantics, and collocates domain-relevant abstractions for session diagnostics and sandbox node lifecycle management.

This package is central to client integrations, enabling safe, robust, and type-driven interactions with OpenAgentCore backend services.

---

## Sources

- `packages/agents-client/src/client.ts:1-189`  
- `packages/agents-client/src/client.test.ts:1-209`  
- `packages/agents-client/src/admin-client.ts:1-114`  
- `packages/agents-client/src/admin-client.test.ts:1-80`  
- `packages/agents-client/src/admin-projection.ts:1-97`  
- `packages/agents-client/src/sandbox-client.ts:1-102`  
- `packages/agents-client/src/sandbox-client.test.ts:1-95`

---

# Page: Error Model and Diagnostics Contracts

# 5.3 Error Model and Diagnostics Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/diagnostics.spec.ts](apps/web/e2e/diagnostics.spec.ts)
- [apps/web/src/features/sessions/session-diagnostics.test.tsx](apps/web/src/features/sessions/session-diagnostics.test.tsx)
- [apps/web/src/features/sessions/session-diagnostics.tsx](apps/web/src/features/sessions/session-diagnostics.tsx)
- [apps/web/src/features/system/ProviderObservations.tsx](apps/web/src/features/system/ProviderObservations.tsx)
- [apps/web/src/i18n/locales/en/common.ts](apps/web/src/i18n/locales/en/common.ts)
- [apps/web/src/i18n/locales/en/core-errors.ts](apps/web/src/i18n/locales/en/core-errors.ts)
- [apps/web/src/i18n/locales/en/diagnostics.ts](apps/web/src/i18n/locales/en/diagnostics.ts)
- [apps/web/src/i18n/locales/zh-CN/common.ts](apps/web/src/i18n/locales/zh-CN/common.ts)
- [apps/web/src/i18n/locales/zh-CN/core-errors.ts](apps/web/src/i18n/locales/zh-CN/core-errors.ts)
- [apps/web/src/i18n/locales/zh-CN/diagnostics.ts](apps/web/src/i18n/locales/zh-CN/diagnostics.ts)
- [contracts/agents-api/core-errors.md](contracts/agents-api/core-errors.md)
- [contracts/agents-api/session-diagnostics.md](contracts/agents-api/session-diagnostics.md)
- [packages/agents-client/src/sandbox-e2b-error-params.test.ts](packages/agents-client/src/sandbox-e2b-error-params.test.ts)
- [packages/agents-client/src/session-diagnostics.test.ts](packages/agents-client/src/session-diagnostics.test.ts)
- [packages/agents-client/src/session-diagnostics.ts](packages/agents-client/src/session-diagnostics.ts)

</details>



## Purpose and Scope

This page details the architecture, taxonomy, and data contracts for error handling and diagnostics within OpenAgentCore (OAC). We cover the **core error taxonomy** defined in `core-errors.md`, **session and turn diagnostics**, **provider observations**, and how these errors surface to clients and the Web console UI. It explains the error model semantics, the flow of diagnostic data from Core to clients, and the key classes, functions, and routes involved.

Being a **leaf page**, it contains no child pages and provides full technical detail for the key components in error and diagnostics management.

---

## 1. Core Error Taxonomy

The **Core error catalog** standardizes all administration and execution error codes and messages. It is centrally specified in the `core-errors.md` contract, implemented primarily in the Core service and consumed by the Console and other clients.

### Error Envelope Schema

- Errors on `/core/v1` routes use a fixed envelope:
  ```json
  {
    "error": {
      "message": "A valid Core key is required as the bearer credential.",
      "type": "invalid_request_error",
      "code": "invalid_admin_key",
      "param": null
    }
  }
  ```
  - `code`: stable error identifier, e.g. `"invalid_admin_key"`
  - `message`: safe human-readable English text (clients do not parse or retry on this)
  - `param`: nullable, indicates resource or parameter related to error (optional)
  - `type`: error classification string (e.g. `"invalid_request_error"`)

Clients react **only** to `code` (and optionally `param`), never parsing `message` for logic.

### Error Codes

- The full error set covers admin errors, sandbox deployment validation failures, runtime failures, model provider errors, and resource conflicts.
- Codes include:
  - `invalid_admin_key`, `console_sign_in_required`, `core_unreachable`
  - Validation errors like `invalid_name`, `invalid_node_capacity`, `invalid_model_provider`
  - Sandbox-related errors like `sandbox_generation_stale`, `sandbox_reset_required`, `sandbox_credential_invalid`
  - Environment and execution errors including `environment_unavailable`, `execution_unavailable`, `runtime_node_unavailable`
  - Internal errors: `internal_error`, `core_storage_failed`
- Details objects (`error.details`) accompany some errors for extra Core-owned contextual data such as `current_generation` or `allocations`. These are flat, safe key-value pairs.

### Console-specific Failures

- Console server adds some `401`, `403`, `400` level failures distinct from Core, e.g.:
  - `console_sign_in_required`
  - `console_origin_rejected`
  - `console_request_invalid`
- These enable distinct UI flows like requiring sign-in or error page reloads without exposing raw Core errors.

### Operation Validation Errors

- Detailed validations for fields using codes such as:
  - `invalid_name` (for Project names / node names)
  - `invalid_node_capacity`
  - `model_provider_base_url_invalid`
  - `model_provider_api_key_invalid`
- Validation errors carry parameters defining limits and constraints for the UI and client-side checks.

---

## 2. Session and Turn Diagnostics

OpenAgentCore provides **read-only diagnostics routes** that offer insights on Session and Turn execution status failures and item timings.

### Routes

- `GET /core/v1/projects/{project_id}/sessions/{session_id}/diagnostics`
- `GET /core/v1/projects/{project_id}/sessions/{session_id}/turns/{turn_id}/diagnostics`

### Diagnostics Objects

- **Session Diagnostics** (`core.session_diagnostics`):
  - `session_id`, `status` (`completed` | `failed` | etc.)
  - `failure`: nullable diagnostic failure object describing the root cause if `failed`
  - `failure.source`: `"turn"` | `"environment"` | `"environment_input"`
  - `failure.turn_id`: included if source is `"turn"`

- **Turn Diagnostics** (`core.turn_diagnostics`):
  - `session_id`, `turn_id`, turn execution `status` (including failed states)
  - `failure`: diagnostic failure details
  - `items`: array of item receipt timing info (up to 1000 items), ordered by creation time
  - `items_truncated`: indicates if more than 1000 items were omitted

- **Failure Object Fields**:
  - `code`: from the error catalog (e.g., `authentication_error`, `server_error`, `runtime_unavailable`)
  - `params`: optional, structured with known keys per failure code
  - `failed_at`: timestamp of failure or null

- **Item Receipt Timing**:
  - `started_at`: when Core first persisted the item
  - `completed_at`: time of terminal event for the item (nullable for incomplete)
  - `observed_duration_ms`: computed interval (nullable)

### Diagnostics Data Flow

1. A session or turn is executed by Core, which tracks execution states and errors.
2. On failure, Core stores structured failure metadata and timing snapshots in the database.
3. Diagnostics routes read from repeatable-read transactions to get stable snapshots.
4. Clients invoke these endpoints with the Core key to retrieve detailed failure and timing information.
5. The data excludes any sensitive or private environment/provider details.

### Client-Side Validation and Types

- The `packages/agents-client` TypeScript package implements strict projections and validation functions, e.g., `projectSessionDiagnostics()` and `projectTurnDiagnostics()`, to safely parse diagnostics API responses.
- Validation rejects malformed failures, unsafe parameters, non-matching IDs, duplicate items, and invalid timestamps.
- Distinctions are made between failure sources and categories, with enumerations verifying codes per context.

---

## 3. Provider Observations and Usage Details

### Provider Error Observation Model

- Model Providers (like LLM service configs) report operational errors through diagnostics stored in the deployed Harness model configuration (`HarnessModelConfiguration`).
- Fields include:
  - `last_error_code`: last error code string or `null`
  - `last_error_at`: ISO timestamp of last error or `null`
  - `last_used_at`: ISO timestamp of last successful use or `null`

- An **active provider error** is detected if:
  - `last_error_code` and `last_error_at` are set
  - `last_used_at` is `null` or older than `last_error_at`

### UI Components

- The React component `ProviderObservations` displays current state and can show a modal with last used and last error times, linking these to error codes and localized explanations.
- Localized failure reasons and recommended next steps come from the `diagnostics` i18n namespace.

---

## 4. Error and Diagnostics Surface in Clients & Console

### Clients

- The Typed AdminClient in `packages/agents-client` uses the typed diagnostics contracts to fetch session and turn diagnostics, with support for cancellation and scoped access.
- Error codes from the Core-provided catalog drive client handling; clients never parse error message strings but handle codes programmatically.
- The client handles distinctions between errors from the Core API, sandbox deployment verification, and console-specific errors.

### Web Console

- The Console UI integrates diagnostics heavily to provide:
  - Lists of failed sessions and turns filtered by error codes.
  - Failure details with user-friendly messages, reasons, and remediation steps.
  - Item execution timing displayed in diagnostics tabs.
  - Provider error observation panels with last successful use and detailed insights.
- Error messages and UI labels are localized per language (e.g., English and Simplified Chinese files).
- The console ensures safe rendering by excluding private data from error and diagnostics payloads, showing only enumerated, fixed keys and safe messages.

---

## 5. Key Implementation Components and Data Flow

```mermaid
flowchart TD
  subgraph "Core Error Catalog"
    A[core-errors.md]
    B[Core Error Codes & Messages]
  end

  subgraph "Core Service"
    C[Error Writers & Validators]
    D[Diagnostics Database Persistence]
  end

  subgraph "Diagnostics API"
    E[Session Diagnostics Endpoint]
    F[Turn Diagnostics Endpoint]
  end

  subgraph "agents-client Package"
    G[projectSessionDiagnostics()]
    H[projectTurnDiagnostics()]
  end

  subgraph "Web Console UI"
    I[Session List & Failure Filters]
    J[Failure Details & Timing View]
    K[ProviderObservations Component]
  end

  A --> B --> C --> D
  D --> E & F
  E --> G --> I & J
  F --> H --> I & J
  C --> K
  B -.-> K
```

- **Error specifications** (`core-errors.md`) define the enumeration of stable error codes and validation rules.
- The Core service produces and persists errors and diagnostics data alongside execution.
- Diagnostics API endpoints provide stable snapshot views of session and turn failures and item timing.
- The `agents-client` module parses, validates, and sanitizes diagnostics responses for safe UI consumption.
- UI components in the Console use these to show error filters, detailed failure reasons, item receipt times, and provider usage observations.

---

## 6. Linking Natural Language Concepts to Code Entities

### Diagram 1: From Natural Error Concept to Core Code

```mermaid
flowchart TD
  NE["Natural Language: 'Model Provider Authentication Error'"]
  CE["Core Error Code: 'authentication_error'"]
  CC["Code Entity: Error Code List in core-errors.md"]
  CW["Core Service Error Writer (services/core/internal/api)"]
  API["Diagnostics API Endpoints (projects/*/sessions/*/diagnostics)"]
  CLI["Client Parser: projectSessionDiagnostics() in agents-client/src/session-diagnostics.ts"]

  NE --> CE --> CC --> CW --> API --> CLI
```

### Diagram 2: From Diagnostics Request to UI Display

```mermaid
flowchart TD
  REQ["Request: GET /core/v1/projects/{pid}/sessions/{sid}/diagnostics"]
  API["Core API Handler (services/core/internal/api/session_diagnostics.go)"]
  DB["Diagnostics DB Snapshot Query"]
  VAL["agents-client Projection Validation (projectSessionDiagnostics())"]
  UI["Console Session Diagnostics Component (apps/web/src/features/sessions/session-diagnostics.tsx)"]
  OBS["ProviderObservations React Component (apps/web/src/features/system/ProviderObservations.tsx)"]

  REQ --> API --> DB --> VAL --> UI
  VAL --> OBS
```

---

## 7. Localization of Error Messages and Failure Reasons

- Core error messages and diagnostics descriptions are localized under:
  - English: `apps/web/src/i18n/locales/en/core-errors.ts`, `diagnostics.ts`
  - Simplified Chinese: `apps/web/src/i18n/locales/zh-CN/core-errors.ts`, `diagnostics.ts`

- These include:
  - General core error strings for UI display.
  - Diagnostic failure reasons and suggested next steps with detailed user-friendly instructions.
  - Provider error descriptions and state indicators for observations.

---

## Summary Table: Key Files and Their Roles

| File Path                                 | Role                                         |
|-------------------------------------------|----------------------------------------------|
| `contracts/agents-api/core-errors.md`     | Core error code catalog, error envelope, validation rules |
| `contracts/agents-api/session-diagnostics.md` | Session and Turn diagnostics API schema and semantics |
| `packages/agents-client/src/session-diagnostics.ts` | Client-side parsing and validation of diagnostics responses |
| `apps/web/src/features/system/ProviderObservations.tsx` | React component displaying provider errors and usage |
| `apps/web/src/i18n/locales/en/core-errors.ts`        | English core error messages and validation details |
| `apps/web/src/i18n/locales/en/diagnostics.ts`        | English diagnostic failure reason messages and help text |
| `apps/web/e2e/diagnostics.spec.ts`        | Tests verifying diagnostics reads and error handling |

---

## References

- Core Error Catalog and messages: `contracts/agents-api/core-errors.md:1-71`  
- Session and Turn Diagnostics API: `contracts/agents-api/session-diagnostics.md:1-47`  
- Diagnostics client parsing and validation: `packages/agents-client/src/session-diagnostics.ts:1-77`  
- Provider Observations React component: `apps/web/src/features/system/ProviderObservations.tsx:1-37`  
- Error messages localization (English + Chinese):  
  - `apps/web/src/i18n/locales/en/core-errors.ts:1-62`  
  - `apps/web/src/i18n/locales/en/diagnostics.ts:1-79`  
  - `apps/web/src/i18n/locales/zh-CN/core-errors.ts:1-61`  
  - `apps/web/src/i18n/locales/zh-CN/diagnostics.ts:1-79`  
- Web console integration tests exercising diagnostics and error handling: `apps/web/e2e/diagnostics.spec.ts:1-93`  

---

This page provides a comprehensive technical view of the Error Model and Diagnostics Contracts in OpenAgentCore, showing the full chain from core error definitions to client consumption and UI presentation.

---

# Page: Web Console (apps/web)

# Web Console (apps/web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/DESIGN.md](apps/web/DESIGN.md)
- [apps/web/PRODUCT.md](apps/web/PRODUCT.md)
- [apps/web/README.md](apps/web/README.md)
- [apps/web/e2e/console.ts](apps/web/e2e/console.ts)
- [apps/web/e2e/fixture-console.mjs](apps/web/e2e/fixture-console.mjs)
- [apps/web/e2e/nodes.spec.ts](apps/web/e2e/nodes.spec.ts)
- [apps/web/e2e/overview-readiness.spec.ts](apps/web/e2e/overview-readiness.spec.ts)
- [apps/web/e2e/public-url.spec.ts](apps/web/e2e/public-url.spec.ts)
- [apps/web/src/ConsoleApp.tsx](apps/web/src/ConsoleApp.tsx)
- [apps/web/src/components/ConsoleSidebar.tsx](apps/web/src/components/ConsoleSidebar.tsx)
- [apps/web/src/components/Modal.tsx](apps/web/src/components/Modal.tsx)
- [apps/web/src/features/sandbox/NodeEditDialog.tsx](apps/web/src/features/sandbox/NodeEditDialog.tsx)
- [apps/web/src/features/sandbox/NodeEnrollment.tsx](apps/web/src/features/sandbox/NodeEnrollment.tsx)
- [apps/web/src/features/sandbox/SandboxManagerView.css](apps/web/src/features/sandbox/SandboxManagerView.css)
- [apps/web/src/features/sandbox/SandboxManagerView.tsx](apps/web/src/features/sandbox/SandboxManagerView.tsx)
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx](apps/web/src/features/sandbox/SandboxSetupWizard.tsx)
- [apps/web/src/features/sandbox/sandbox-wizard.css](apps/web/src/features/sandbox/sandbox-wizard.css)
- [apps/web/src/i18n/locales/en/navigation.ts](apps/web/src/i18n/locales/en/navigation.ts)
- [apps/web/src/i18n/locales/zh-CN/navigation.ts](apps/web/src/i18n/locales/zh-CN/navigation.ts)
- [apps/web/src/i18n/resources.ts](apps/web/src/i18n/resources.ts)
- [apps/web/src/lib/console-routes.ts](apps/web/src/lib/console-routes.ts)

</details>



The OpenAgentCore Web Console, located in `apps/web` [apps/web/README.md](), is a React-based administrative interface designed for managing a single OpenAgentCore deployment. Its primary purpose is to provide administrators with a comprehensive view of the service's health, sandbox capacity, project usage, and operational failures. It also facilitates the creation of projects, issuance of API keys, enrollment of execution nodes, and management of project assets.

This page provides a high-level overview of the console's product scope, design system, routing, internationalization (i18n), and key feature areas. Detailed technical information for each area is covered in dedicated child pages.

## Product Scope and User Experience

The console is built for administrators who have deployed OpenAgentCore. It offers a management tool akin to what a hosted API provider would use internally, focusing on service and project administration rather than acting as a development playground [apps/web/PRODUCT.md:11-21](). Key functionalities include monitoring service health, managing sandbox nodes, inspecting project resources (Agents, Environment templates, Skills, Files, Vaults, Session history), and administering projects and API keys [apps/web/PRODUCT.md:17-18]().

The console operates as a paired application (`services/web`) that connects to the Core service using the deployment's Core key for authentication [apps/web/PRODUCT.md:25](). It supports both Chinese and English UI, light and dark themes, and respects reduced motion settings [apps/web/PRODUCT.md:28]().

### Information Architecture

The console's information architecture is organized into three main groups: **Monitor**, **Resources**, and **Platform** [apps/web/PRODUCT.md:30-34]().

-   **Monitor**: Provides insights into the service's operational status, including an Overview (service status, running Sessions, sandbox slots, needs attention count, Session activity), Core metrics (execution slots, Turn queue, database latency), Agent metrics (requests, errors, duration, tokens), Sandbox metrics (hosted Runtimes, CPU/memory charts), and Request/Session logs [apps/web/PRODUCT.md:32]().
-   **Resources**: Manages various project-specific assets such as Agents, Environment templates, Skills, Files, and Vaults. Each resource list can be filtered by project and shows the creating API key. Detail pages allow inspection and deletion of resources [apps/web/PRODUCT.md:33]().
-   **Platform**: Handles core infrastructure management, including Projects and keys (project assets, usage, named keys), Nodes (node list, capacity, host figures, enrollment, editing, removal), and Settings (sandbox and scheduling, workspace storage, models and credentials, service and deployment configuration) [apps/web/PRODUCT.md:34]().

Sources:
- apps/web/PRODUCT.md:11-34
- apps/web/PRODUCT.md:17-18
- apps/web/PRODUCT.md:25
- apps/web/PRODUCT.md:28
- apps/web/PRODUCT.md:30-34
- apps/web/PRODUCT.md:32
- apps/web/PRODUCT.md:33
- apps/web/PRODUCT.md:34

## Design System and Styling

The console utilizes a well-defined design system to ensure a consistent and accessible user experience. This system specifies colors, typography, rounded corners, spacing, and component styles [apps/web/DESIGN.md:4-196]().

### Typography

The console defines various typographic styles for different elements, including `metric`, `display`, `headline`, `title`, `body`, `label`, and `mono`. These styles specify font families (primarily "IBM Plex Sans" and "Geist Mono Variable"), font sizes, weights, line heights, and letter spacing [apps/web/DESIGN.md:36-77]().

### Component Styling

Common UI components like cards, buttons (primary, outline, danger, ghost), input fields, selects, segmented controls, navigation items, and metric tiles have predefined styles. These styles leverage the color palette, typography, and spacing definitions to maintain visual harmony [apps/web/DESIGN.md:94-196]().

Sources:
- apps/web/DESIGN.md:4-196
- apps/web/DESIGN.md:36-77
- apps/web/DESIGN.md:94-196

## Console Routing and Internationalization

The console's navigation and content are managed through a routing system and support internationalization for English and Simplified Chinese.

### Routing

The console uses client-side routing to navigate between different views and feature areas. The `useConsoleNavigation` hook [apps/web/src/lib/console-navigation]() provides programmatic navigation capabilities. Routes are defined to map URLs to specific components, such as `/overview`, `/nodes`, `/sessions`, and various settings pages [apps/web/src/lib/console-routes.ts]().

### Internationalization (i18n)

The console supports multiple languages, with English and Simplified Chinese being the primary ones [apps/web/PRODUCT.md:28](). The `react-i18next` library is used for translation. Translation resources are organized by feature and language, for example, `apps/web/src/i18n/locales/en/navigation.ts` [apps/web/src/i18n/locales/en/navigation.ts]() and `apps/web/src/i18n/locales/zh-CN/navigation.ts` [apps/web/src/i18n/locales/zh-CN/navigation.ts](). The `useTranslation` hook [apps/web/src/features/sandbox/SandboxManagerView.tsx:5]() is used within components to retrieve translated strings.

Sources:
- apps/web/PRODUCT.md:28
- apps/web/src/features/sandbox/SandboxManagerView.tsx:5
- apps/web/src/i18n/locales/en/navigation.ts
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-navigation
- apps/web/src/lib/console-routes.ts

## Feature Areas

The Web Console is divided into several key feature areas, each addressing specific administrative tasks.

### Sandbox Management UI

The Sandbox Management UI, primarily handled by the `SandboxManagerView` component [apps/web/src/features/sandbox/SandboxManagerView.tsx:26](), provides tools for managing sandbox nodes and deployments. This includes:

-   **Node Enrollment Wizard**: Guides administrators through adding new nodes, specifying capacity limits, and generating one-time enrollment commands [apps/web/src/features/sandbox/NodeEnrollment.tsx:61](). It checks host requirements and provides commands for installation and troubleshooting [apps/web/e2e/nodes.spec.ts:18-41]().
-   **Deployment Settings**: Configures the sandbox deployment, including the choice of backend (e.g., `microsandbox`, Docker, E2B), sandbox resource specifications (CPU, memory, disk), and runtime releases [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:100-115]().
-   **Rollout Summary**: Displays the status of node rollouts, indicating nodes that are ready, preparing, or have failed [apps/web/e2e/fixture-console.mjs:78-83]().
-   **Reset Controls**: Allows for resetting the sandbox deployment, which can involve retiring nodes and advancing generations [apps/web/e2e/fixture-console.mjs:63-67]().
-   **Node List/Detail**: Presents a list of enrolled nodes with their status, capacity, and host figures. Detailed views provide more information and options for editing or removing nodes [apps/web/src/features/sandbox/SandboxManagerView.tsx:18]().

For details, see [Sandbox Management UI](#6.1).

Sources:
- apps/web/e2e/fixture-console.mjs:63-67
- apps/web/e2e/fixture-console.mjs:78-83
- apps/web/e2e/nodes.spec.ts:18-41
- apps/web/src/features/sandbox/NodeEnrollment.tsx:61
- apps/web/src/features/sandbox/SandboxManagerView.tsx:18
- apps/web/src/features/sandbox/SandboxManagerView.tsx:26
- apps/web/src/features/sandbox/SandboxSetupWizard.tsx:100-115

### Overview, Metrics, and Monitoring Pages

These pages provide a high-level view of the system's health and performance.

-   **OverviewPage**: Presents a dashboard with service status, running sessions, sandbox slots, and a "Needs attention" count. It also includes a getting-started checklist for new deployments [apps/web/PRODUCT.md:32]().
-   **Core/Sandbox/Agent Metrics Pages**: Offer detailed metrics on Core's execution, sandbox usage, and agent performance, including requests, errors, duration, and token usage [apps/web/PRODUCT.md:32]().
-   **Fleet and Runtime History**: Provides historical data and trends for the overall fleet and individual runtime instances.

For details, see [Overview, Metrics, and Monitoring Pages](#6.2).

Sources:
- apps/web/PRODUCT.md:32

### Sessions, Resources, and Settings Views

This area covers the management of ongoing sessions, various system resources, and global console settings.

-   **Session Pages/Logs**: Displays a read-only log of all sessions, including their status and reasons for failure. Individual session pages provide detailed history and executor credentials for self-hosted sessions [apps/web/PRODUCT.md:32]().
-   **Executor Connection and Credentials Panels**: Manages connections and credentials for executors.
-   **Projects/API Keys**: Allows administrators to create and manage projects, issue API keys, and inspect project assets and usage [apps/web/PRODUCT.md:34]().
-   **Agents, Skills, Vaults, Templates**: Provides interfaces for managing these core resources, including viewing details and deleting assets [apps/web/PRODUCT.md:33]().
-   **System & Settings Pages**: Configures platform-wide settings, such as sandbox and scheduling policies, workspace storage, model and credential configurations, and service deployment parameters [apps/web/PRODUCT.md:34](). This includes displaying startup settings and installation details [apps/web/e2e/public-url.spec.ts:46-59]().

For details, see [Sessions, Resources, and Settings Views](#6.3).

Sources:
- apps/web/PRODUCT.md:32
- apps/web/PRODUCT.md:33
- apps/web/PRODUCT.md:34
- apps/web/e2e/public-url.spec.ts:46-59

### Console Frontend Infrastructure and Testing

This section describes the underlying technical architecture and testing methodologies for the console.

-   **Styling System**: The console uses a CSS-in-JS approach or similar, leveraging variables and predefined styles for consistency, as seen in `apps/web/DESIGN.md` [apps/web/DESIGN.md:4-196]() and `apps/web/src/features/sandbox/SandboxManagerView.css` [apps/web/src/features/sandbox/SandboxManagerView.css:1-98]().
-   **i18n Resources**: Internationalization is handled using `react-i18next`, with translation files located in `apps/web/src/i18n/locales` [apps/web/src/i18n/locales/zh-CN/navigation.ts]().
-   **Console Routes**: The application's navigation is managed by a routing system, with route definitions in `apps/web/src/lib/console-routes.ts` [apps/web/src/lib/console-routes.ts]().
-   **Query Layer**: Data fetching and state management are handled by a query layer, likely using a library like React Query, as indicated by `useQuery` and `useQueryClient` hooks [apps/web/src/features/sandbox/SandboxManagerView.tsx:3]().
-   **Playwright E2E with fixture-console**: End-to-end testing is performed using Playwright, with a custom `fixture-console.mjs` [apps/web/e2e/fixture-console.mjs:1-103]() that simulates the console server and Core API responses for deterministic testing [apps/web/e2e/console.ts:1-88]().
-   **Console Server (services/web)**: The console frontend is served by a backend component (`services/web`) that acts as a proxy, forwarding API requests to the Core service and handling authentication with the Core key [apps/web/PRODUCT.md:25]().

For details, see [Console Frontend Infrastructure and Testing](#6.4).

Sources:
- apps/web/DESIGN.md:4-196
- apps/web/PRODUCT.md:25
- apps/web/e2e/console.ts:1-88
- apps/web/e2e/fixture-console.mjs:1-103
- apps/web/src/features/sandbox/SandboxManagerView.css:1-99
- apps/web/src/features/sandbox/SandboxManagerView.tsx:3
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-routes.ts

### Console Architecture Overview

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[React Frontend] --> B(Routing: console-routes.ts)
        B --> C{Feature Areas}
        C --> C1(Sandbox Management UI)
        C --> C2(Overview, Metrics, Monitoring)
        C --> C3(Sessions, Resources, Settings)
        C1 -- "SandboxManagerView" --> C1a[Node Enrollment Wizard]
        C1a -- "NodeEnrollment.tsx" --> C1b[Deployment Settings]
        C1b -- "SandboxSetupWizard.tsx" --> C1c[Node List/Detail]
        C1c -- "NodeList.tsx, NodeDetail.tsx" --> C1d[Rollout Summary]
        C1d -- "deployment.rollout" --> C1e[Reset Controls]
        C2 -- "OverviewPage.tsx" --> C2a[Getting Started Checklist]
        C2 --> C2b[Core Metrics]
        C2 --> C2c[Sandbox Metrics]
        C2 --> C2d[Agent Metrics]
        C3 --> C3a[Session Log]
        C3 --> C3b[Projects & API Keys]
        C3 --> C3c[Agents, Skills, Vaults, Templates]
        C3 --> C3d[System & Settings]
        A -- "Styling System" --> D[DESIGN.md, CSS Modules]
        A -- "i18n" --> E[locales/en, locales/zh-CN]
        A -- "Data Fetching" --> F[Query Layer (React Query)]
    end

    subgraph "Backend Services"
        F --> G(Console Server: services/web)
        G -- "Core Key Auth" --> H(Core Service: services/core)
    end

    subgraph "Testing"
        I[Playwright E2E Tests] --> J(fixture-console.mjs)
        J -- "Simulates Core API" --> G
    end

    H -- "Admin API" --> G
    H -- "Sandbox Admin API" --> G

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style C1 fill:#ace,stroke:#333,stroke-width:2px
    style C1a fill:#ace,stroke:#333,stroke-width:2px
    style C1b fill:#ace,stroke:#333,stroke-width:2px
    style C1c fill:#ace,stroke:#333,stroke-width:2px
    style C1d fill:#ace,stroke:#333,stroke-width:2px
    style C1e fill:#ace,stroke:#333,stroke-width:2px
    style C2 fill:#ace,stroke:#333,stroke-width:2px
    style C2a fill:#ace,stroke:#333,stroke-width:2px
    style C2b fill:#ace,stroke:#333,stroke-width:2px
    style C2c fill:#ace,stroke:#333,stroke-width:2px
    style C2d fill:#ace,stroke:#333,stroke-width:2px
    style C3 fill:#ace,stroke:#333,stroke-width:2px
    style C3a fill:#ace,stroke:#333,stroke-width:2px
    style C3b fill:#ace,stroke:#333,stroke-width:2px
    style C3c fill:#ace,stroke:#333,stroke-width:2px
    style C3d fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- apps/web/DESIGN.md
- apps/web/e2e/console.ts
- apps/web/e2e/fixture-console.mjs
- apps/web/src/features/sandbox/NodeEnrollment.tsx
- apps/web/src/features/sandbox/SandboxManagerView.css
- apps/web/src/features/sandbox/SandboxManagerView.tsx
- apps/web/src/features/sandbox/SandboxSetupWizard.tsx
- apps/web/src/i18n/locales/en/navigation.ts
- apps/web/src/i18n/locales/zh-CN/navigation.ts
- apps/web/src/lib/console-routes.ts

### Sandbox Node Enrollment Flow

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[User clicks "Add node"] --> B{NodeEnrollment.tsx}
        B -- "Initial state" --> C{NodeCapacityFields.tsx: Default limits}
        C -- "User input: max_active, max_retained" --> D{Generate Command Button}
        D -- "POST /core/v1/sandbox/enrollment-tokens" --> E(Core Service)
        E -- "Returns SandboxEnrollment token" --> F{CommandBlock.tsx: Display Enrollment Command}
        F -- "User copies command" --> G[Host executes command]
        G -- "Node registers with Core" --> H{NodeEnrollment.tsx: Polls for node status}
        H -- "Node appears in SandboxNode[]" --> I{NodeList.tsx: Update Node Status}
        I -- "Node connected/ready" --> J[Enrollment complete]
        H -- "Problem detected (e.g., Not connected yet)" --> K[Display diagnostic message & log hint]
        K -- "nodeLogCommand()" --> L[Suggest `sudo journalctl -u oac-node-*.service`]
    end

    subgraph "Core Service (services/core)"
        E -- "Generates enrollment token" --> E
        E -- "Receives node registration" --> E
    end

    subgraph "Node Host"
        G -- "Downloads node-install.pyz" --> M(Core's Public URL)
        G -- "Installs oac-node service" --> N(oac-node service)
        N -- "Connects to Core" --> E
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#afa,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#afa,stroke:#333,stroke-width:2px
    style N fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- apps/web/e2e/nodes.spec.ts:18-41
- apps/web/src/features/sandbox/NodeEnrollment.tsx
- apps/web/src/features/sandbox/SandboxManagerView.tsx

---

# Page: Sandbox Management UI

# Sandbox Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/DESIGN.md](apps/web/DESIGN.md)
- [apps/web/PRODUCT.md](apps/web/PRODUCT.md)
- [apps/web/e2e/console.ts](apps/web/e2e/console.ts)
- [apps/web/e2e/fixture-console.mjs](apps/web/e2e/fixture-console.mjs)
- [apps/web/e2e/nodes.spec.ts](apps/web/e2e/nodes.spec.ts)
- [apps/web/e2e/overview-readiness.spec.ts](apps/web/e2e/overview-readiness.spec.ts)
- [apps/web/e2e/public-url.spec.ts](apps/web/e2e/public-url.spec.ts)
- [apps/web/e2e/sandbox-generation.spec.ts](apps/web/e2e/sandbox-generation.spec.ts)
- [apps/web/e2e/sandbox-reset.spec.ts](apps/web/e2e/sandbox-reset.spec.ts)
- [apps/web/e2e/sandbox-rollout-details.spec.ts](apps/web/e2e/sandbox-rollout-details.spec.ts)
- [apps/web/src/components/Modal.tsx](apps/web/src/components/Modal.tsx)
- [apps/web/src/features/sandbox/NodeCleanupDialog.tsx](apps/web/src/features/sandbox/NodeCleanupDialog.tsx)
- [apps/web/src/features/sandbox/NodeDetail.tsx](apps/web/src/features/sandbox/NodeDetail.tsx)
- [apps/web/src/features/sandbox/NodeEditDialog.tsx](apps/web/src/features/sandbox/NodeEditDialog.tsx)
- [apps/web/src/features/sandbox/NodeEnrollment.tsx](apps/web/src/features/sandbox/NodeEnrollment.tsx)
- [apps/web/src/features/sandbox/NodeList.tsx](apps/web/src/features/sandbox/NodeList.tsx)
- [apps/web/src/features/sandbox/SandboxDeploymentPage.tsx](apps/web/src/features/sandbox/SandboxDeploymentPage.tsx)
- [apps/web/src/features/sandbox/SandboxManagerView.css](apps/web/src/features/sandbox/SandboxManagerView.css)
- [apps/web/src/features/sandbox/SandboxManagerView.tsx](apps/web/src/features/sandbox/SandboxManagerView.tsx)
- [apps/web/src/features/sandbox/SandboxResetControls.tsx](apps/web/src/features/sandbox/SandboxResetControls.tsx)
- [apps/web/src/features/sandbox/SandboxRolloutSummary.css](apps/web/src/features/sandbox/SandboxRolloutSummary.css)
- [apps/web/src/features/sandbox/SandboxRolloutSummary.test.tsx](apps/web/src/features/sandbox/SandboxRolloutSummary.test.tsx)
- [apps/web/src/features/sandbox/SandboxRolloutSummary.tsx](apps/web/src/features/sandbox/SandboxRolloutSummary.tsx)
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx](apps/web/src/features/sandbox/SandboxSetupWizard.tsx)
- [apps/web/src/features/sandbox/deployment-specification.test.ts](apps/web/src/features/sandbox/deployment-specification.test.ts)
- [apps/web/src/features/sandbox/deployment-specification.ts](apps/web/src/features/sandbox/deployment-specification.ts)
- [apps/web/src/features/sandbox/enrollment-command.test.ts](apps/web/src/features/sandbox/enrollment-command.test.ts)
- [apps/web/src/features/sandbox/enrollment-command.ts](apps/web/src/features/sandbox/enrollment-command.ts)
- [apps/web/src/features/sandbox/node-commands.tsx](apps/web/src/features/sandbox/node-commands.tsx)
- [apps/web/src/features/sandbox/node-enrollment.test.ts](apps/web/src/features/sandbox/node-enrollment.test.ts)
- [apps/web/src/features/sandbox/node-enrollment.ts](apps/web/src/features/sandbox/node-enrollment.ts)
- [apps/web/src/features/sandbox/sandbox-page-ownership.test.tsx](apps/web/src/features/sandbox/sandbox-page-ownership.test.tsx)
- [apps/web/src/features/sandbox/sandbox-wizard.css](apps/web/src/features/sandbox/sandbox-wizard.css)

</details>



The Sandbox Management UI, primarily implemented by the `SandboxManagerView` component, provides administrators with a comprehensive interface to manage the OpenAgentCore sandbox infrastructure. This includes enrolling new nodes, configuring deployment settings, monitoring rollout status, and performing maintenance actions like resetting the deployment or removing nodes. The UI aims to give administrators a clear view of sandbox health, capacity, and operational status.

Sources:
- [apps/web/PRODUCT.md:10-11]()
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:26-38]()

## SandboxManagerView

The `SandboxManagerView` component is the entry point for the Sandbox Management UI. It orchestrates the display of various sub-components based on the current state and user interactions. It handles the initial loading of sandbox configuration and displays error states if the configuration cannot be read.

The view is structured with a page header (`NodesPageHeader`) and a main body. If the sandbox configuration (`SandboxConsoleConfig`) is successfully loaded, it renders the `SandboxManager` component, which contains the core logic for managing nodes and deployment settings.

Sources:
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:26-38]()
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:41-52]()

```mermaid
graph TD
    A[SandboxManagerView] --> B{Config Loaded?}
    B -- Yes --> C[SandboxManager]
    B -- No --> D[Error/Loading State]
    C --> E[NodesPageHeader]
    C --> F[NodeList]
    C --> G[NodeDetail]
    C --> H[NodeEnrollment]
    C --> I[NodeEditDialog]
    C --> J[NodeCleanupDialog]
    C --> K[SandboxSetupWizard]
    C --> L[SandboxResetControls]
    C --> M[SandboxRolloutSummary]
```
**Title: SandboxManagerView Component Structure**

Sources:
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:26-38]()

### Data Flow and State Management

The `SandboxManagerView` and its child components rely heavily on React Query for data fetching and caching. Key data points include:
- `sandboxConsoleConfigQuery`: Fetches the console-specific sandbox configuration. [apps/web/src/features/sandbox/SandboxManagerView.tsx:29]()
- `installationQuery`: Provides details about the OpenAgentCore installation, including its public URL. [apps/web/src/features/sandbox/SandboxManagerView.tsx:77]()
- `useSandboxPageState`: A custom hook that manages the overall state of the sandbox page, including deployment status, node inventory, and polling for updates. [apps/web/src/features/sandbox/SandboxManagerView.tsx:60]()

Actions such as adding, editing, or removing nodes trigger mutations via the `sandboxAdmin` client, which interacts with the `/core/v1/sandbox/**` API endpoints.

Sources:
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:29]()
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:60]()
- [apps/web/src/features/sandbox/SandboxManagerView.tsx:77]()
- [apps/web/e2e/fixture-console.mjs:10]()

## Node Enrollment Wizard

The node enrollment wizard, implemented by `NodeEnrollment`, guides administrators through the process of adding new sandbox nodes. This involves:
1.  **Setting Node Capacity**: The administrator specifies the maximum number of active and retained sandboxes for the node. [apps/web/src/features/sandbox/NodeEnrollment.tsx:34-35]()
2.  **Generating Enrollment Command**: Core issues a one-time enrollment command (`POST /core/v1/sandbox/enrollment-tokens`) that approves the specified limits. This command is then displayed to the administrator to be run on the target host. [apps/web/src/features/sandbox/NodeEnrollment.tsx:39-40]()
3.  **Host Requirements**: The wizard displays a list of host requirements for the node installer. [apps/web/e2e/nodes.spec.ts:18-23]()
4.  **Monitoring Registration Progress**: After the command is issued, the UI monitors the node list for a node reporting the command's `enrollment_id` and tracks its registration progress. [apps/web/e2e/nodes.spec.ts:43-44]()
5.  **Handling Expiry and Re-issuance**: Enrollment commands have an expiry. The UI tracks this and allows re-issuing a new command if the previous one expires before registration. [apps/web/e2e/nodes.spec.ts:58-63]()
6.  **Diagnostic Feedback**: If a node fails to connect or has issues, the UI provides diagnostic messages and hints, such as checking the node's log. [apps/web/e2e/nodes.spec.ts:88-92]()

The `NodeEnrollment` component manages its own state, including the active and retained sandbox limits, the generated enrollment command, and the progress of node registration. It also checks for conditions that might block enrollment, such as an unconfirmed sandbox state or an inaccessible public URL for Core. [apps/web/src/features/sandbox/NodeEnrollment.tsx:101-111]()

```mermaid
graph TD
    A[NodeEnrollment Component] --> B{Set Node Capacity}
    B -- User Input --> C[Generate Command Button]
    C -- Click --> D[POST /core/v1/sandbox/enrollment-tokens]
    D -- Success --> E[Display Enrollment Command]
    E --> F[Display Host Requirements]
    E --> G[Monitor Node Registration]
    G -- Node Registered --> H[Node Added to List]
    G -- Command Expired --> I[Offer New Command]
    G -- Connection Problem --> J[Display Diagnostic/Log Hint]
    style D fill:#ace,stroke:#333,stroke-width:2px
```
**Title: Node Enrollment Flow**

Sources:
- [apps/web/src/features/sandbox/NodeEnrollment.tsx:61-71]()
- [apps/web/src/features/sandbox/NodeEnrollment.tsx:34-35]()
- [apps/web/src/features/sandbox/NodeEnrollment.tsx:39-40]()
- [apps/web/e2e/nodes.spec.ts:18-23]()
- [apps/web/e2e/nodes.spec.ts:43-44]()
- [apps/web/e2e/nodes.spec.ts:58-63]()
- [apps/web/e2e/nodes.spec.ts:88-92]()
- [apps/web/src/features/sandbox/NodeEnrollment.tsx:101-111]()

## Deployment Settings

Deployment settings are managed through the `SandboxSetupWizard` component, which is a multi-step form for configuring how sandboxes run. This wizard allows administrators to:
-   **Choose where sandboxes run**: "Own machines" (nodes) or "E2B cloud" (direct). [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:23]()
-   **Select a backend provider**: For "Own machines", this could be `microsandbox` or `docker`. For "E2B cloud", it involves configuring E2B API details. [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:23]()
-   **Define sandbox size**: Administrators can choose from presets (small, standard, large) or define custom CPU, memory, and disk resources. [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:25]()
-   **Review and Save**: A final review step before saving the configuration.

The wizard handles validation, such as ensuring a public HTTPS address is configured for E2B deployments. [apps/web/e2e/public-url.spec.ts:25-30]() It also manages the `SandboxRuntimeRelease` and `SandboxSpecification` details.

Sources:
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:116-123]()
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:23]()
- [apps/web/src/features/sandbox/SandboxSetupWizard.tsx:25]()
- [apps/web/e2e/public-url.spec.ts:25-30]()

## Rollout Summary

The `SandboxRolloutSummary` component provides a concise overview of the current deployment configuration rollout status. It displays:
-   **Core preparation status**: Indicates if Core is actively preparing a new configuration.
-   **Previous-generation sandboxes**: The number of sandboxes still running on an older configuration.
-   **Node readiness**: A breakdown of nodes by their rollout state (ready, preparing, failed, update required, unknown).

This summary helps administrators understand the transition state of their sandbox fleet after a configuration change. It can also highlight issues like failed preparations or nodes that are not yet updated.

Sources:
- [apps/web/e2e/sandbox-generation.spec.ts:8-15]()
- [apps/web/e2e/sandbox-generation.spec.ts:71-72]()

## Reset Controls

The `SandboxResetControls` component allows administrators to initiate a reset of the sandbox deployment. This is a critical operation that can involve:
-   **Resetting the deployment**: This might clear all existing sandbox allocations and configurations, effectively starting fresh.
-   **Offline cleanup**: Provides commands for cleaning up nodes that might be offline or unresponsive after a reset.

This functionality is typically guarded and requires confirmation due to its impact on running sandboxes.

Sources:
- [apps/web/src/features/sandbox/SandboxResetControls.tsx]() (Implicit from component name and context)
- [apps/web/e2e/sandbox-reset.spec.ts]() (Implicit from test file name)

## Node List and Detail

### Node List

The `NodeList` component displays a table of all enrolled sandbox nodes. For each node, it shows:
-   **Node Name/ID**: A clickable link to the node's detail page. [apps/web/src/features/sandbox/NodeList.tsx:99]()
-   **Status**: A visual indicator and label (e.g., "Available", "Offline", "Old address", "Needs attention"). This status is determined by the `nodeState` function, which considers factors like staleness, Core URL mismatch, and health. [apps/web/src/features/sandbox/NodeList.tsx:29-35]()
-   **Active / Limit**: Current active sandboxes versus the maximum allowed. [apps/web/src/features/sandbox/NodeList.tsx:108]()
-   **Suspended / Retained (if applicable)**: For providers that support suspension, it shows the number of suspended sandboxes and the retained limit. [apps/web/src/features/sandbox/NodeList.tsx:109-110]()
-   **Last Seen**: When the node last communicated with Core. [apps/web/src/features/sandbox/NodeList.tsx:111-112]()
-   **Added**: The timestamp when the node was enrolled. [apps/web/src/features/sandbox/NodeList.tsx:114]()
-   **Actions**: Buttons to edit or remove the node. [apps/web/src/features/sandbox/NodeList.tsx:116-120]()

A key feature is the detection of nodes bound to an "Old address" (`onOldAddress` function), which indicates a mismatch between the node's registered Core URL and the current deployment's Core URL. Such nodes are flagged and require re-enrollment. [apps/web/src/features/sandbox/NodeList.tsx:20-22]()

Sources:
- [apps/web/src/features/sandbox/NodeList.tsx:59-71]()
- [apps/web/src/features/sandbox/NodeList.tsx:99]()
- [apps/web/src/features/sandbox/NodeList.tsx:29-35]()
- [apps/web/src/features/sandbox/NodeList.tsx:108]()
- [apps/web/src/features/sandbox/NodeList.tsx:109-110]()
- [apps/web/src/features/sandbox/NodeList.tsx:111-112]()
- [apps/web/src/features/sandbox/NodeList.tsx:114]()
- [apps/web/src/features/sandbox/NodeList.tsx:116-120]()
- [apps/web/src/features/sandbox/NodeList.tsx:20-22]()
- [apps/web/e2e/public-url.spec.ts:62-66]()

### Node Detail

The `NodeDetail` component provides an in-depth view of a specific sandbox node. It expands on the information available in the list view, offering more granular details about the node's configuration, health, and activity. This includes:
-   **Node-specific metrics**: CPU, memory usage, and other host figures.
-   **Allocations**: A list of sandboxes currently allocated to this node.
-   **Rollout status**: Detailed information about the node's participation in configuration rollouts.
-   **Diagnostic information**: Specific reasons for degraded status or issues.

Sources:
- [apps/web/src/features/sandbox/NodeDetail.tsx]() (Implicit from component name and context)
- [apps/web/PRODUCT.md:34]()

```mermaid
graph TD
    A[SandboxNode] --> B[NodeList Row]
    B --> C[Node Name/ID]
    B --> D[Status]
    B --> E[Active/Limit]
    B --> F[Last Seen]
    B --> G[Actions]
    C -- Click --> H[NodeDetail View]
    H --> I[Node Metrics]
    H --> J[Allocations]
    H --> K[Rollout Status]
    H --> L[Diagnostic Info]

    subgraph NodeList
        B
    end

    subgraph NodeDetail
        H
    end
```
**Title: Node List and Detail Interaction**

Sources:
- [apps/web/src/features/sandbox/NodeList.tsx:99]()
- [apps/web/src/features/sandbox/NodeList.tsx:108]()
- [apps/web/src/features/sandbox/NodeList.tsx:111-112]()
- [apps/web/src/features/sandbox/NodeList.tsx:116-120]()
- [apps/web/PRODUCT.md:34]()

---

# Page: Overview, Metrics, and Monitoring Pages

# Overview, Metrics, and Monitoring Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/access.spec.ts](apps/web/e2e/access.spec.ts)
- [apps/web/e2e/data/agents.mjs](apps/web/e2e/data/agents.mjs)
- [apps/web/e2e/data/routes.mjs](apps/web/e2e/data/routes.mjs)
- [apps/web/e2e/monitoring.spec.ts](apps/web/e2e/monitoring.spec.ts)
- [apps/web/src/components/console-ui.tsx](apps/web/src/components/console-ui.tsx)
- [apps/web/src/features/agents/AgentCatalog.css](apps/web/src/features/agents/AgentCatalog.css)
- [apps/web/src/features/agents/AgentsPage.tsx](apps/web/src/features/agents/AgentsPage.tsx)
- [apps/web/src/features/api-keys/ProjectsPage.tsx](apps/web/src/features/api-keys/ProjectsPage.tsx)
- [apps/web/src/features/dashboard/runtime-history.test.ts](apps/web/src/features/dashboard/runtime-history.test.ts)
- [apps/web/src/features/dashboard/runtime-history.ts](apps/web/src/features/dashboard/runtime-history.ts)
- [apps/web/src/features/environment-templates/TemplatesPage.tsx](apps/web/src/features/environment-templates/TemplatesPage.tsx)
- [apps/web/src/features/files/FilesPage.tsx](apps/web/src/features/files/FilesPage.tsx)
- [apps/web/src/features/first-run/ConsoleAccess.tsx](apps/web/src/features/first-run/ConsoleAccess.tsx)
- [apps/web/src/features/fleet/SandboxResetNotice.test.tsx](apps/web/src/features/fleet/SandboxResetNotice.test.tsx)
- [apps/web/src/features/fleet/fleet-queries.test.ts](apps/web/src/features/fleet/fleet-queries.test.ts)
- [apps/web/src/features/fleet/use-sandbox-fleet.test.tsx](apps/web/src/features/fleet/use-sandbox-fleet.test.tsx)
- [apps/web/src/features/metrics/AgentMetricsPage.tsx](apps/web/src/features/metrics/AgentMetricsPage.tsx)
- [apps/web/src/features/metrics/CoreMetricsPage.tsx](apps/web/src/features/metrics/CoreMetricsPage.tsx)
- [apps/web/src/features/metrics/SandboxMetricsPage.tsx](apps/web/src/features/metrics/SandboxMetricsPage.tsx)
- [apps/web/src/features/metrics/sandbox-runtime.ts](apps/web/src/features/metrics/sandbox-runtime.ts)
- [apps/web/src/features/overview/OverviewPage.tsx](apps/web/src/features/overview/OverviewPage.tsx)
- [apps/web/src/features/overview/getting-started.test.ts](apps/web/src/features/overview/getting-started.test.ts)
- [apps/web/src/features/overview/getting-started.ts](apps/web/src/features/overview/getting-started.ts)
- [apps/web/src/features/overview/test-fixtures.ts](apps/web/src/features/overview/test-fixtures.ts)
- [apps/web/src/features/sandbox/NodeList.test.ts](apps/web/src/features/sandbox/NodeList.test.ts)
- [apps/web/src/features/sandbox/SandboxResetControls.test.tsx](apps/web/src/features/sandbox/SandboxResetControls.test.tsx)
- [apps/web/src/features/sandbox/sandbox-queries.test.ts](apps/web/src/features/sandbox/sandbox-queries.test.ts)
- [apps/web/src/features/sessions/SessionPage.tsx](apps/web/src/features/sessions/SessionPage.tsx)
- [apps/web/src/features/sessions/SessionRuntimeSection.tsx](apps/web/src/features/sessions/SessionRuntimeSection.tsx)
- [apps/web/src/features/sessions/session-history.test.ts](apps/web/src/features/sessions/session-history.test.ts)
- [apps/web/src/features/sessions/session-queries.ts](apps/web/src/features/sessions/session-queries.ts)
- [apps/web/src/features/sessions/session-runtime.ts](apps/web/src/features/sessions/session-runtime.ts)
- [apps/web/src/features/skills/SkillsPage.tsx](apps/web/src/features/skills/SkillsPage.tsx)
- [apps/web/src/features/vaults/VaultsPage.tsx](apps/web/src/features/vaults/VaultsPage.tsx)
- [apps/web/src/i18n/locales/en/metrics.ts](apps/web/src/i18n/locales/en/metrics.ts)
- [apps/web/src/i18n/locales/en/overview.ts](apps/web/src/i18n/locales/en/overview.ts)
- [apps/web/src/i18n/locales/zh-CN/metrics.ts](apps/web/src/i18n/locales/zh-CN/metrics.ts)
- [apps/web/src/i18n/locales/zh-CN/overview.ts](apps/web/src/i18n/locales/zh-CN/overview.ts)
- [apps/web/src/lib/format.ts](apps/web/src/lib/format.ts)
- [apps/web/src/lib/projects.tsx](apps/web/src/lib/projects.tsx)
- [docs/web/console-api-usage.md](docs/web/console-api-usage.md)
- [docs/web/index.md](docs/web/index.md)
- [docs/zh/web/console-api-usage.md](docs/zh/web/console-api-usage.md)
- [docs/zh/web/index.md](docs/zh/web/index.md)
- [packages/agents-client/src/runtime-history-projection.ts](packages/agents-client/src/runtime-history-projection.ts)

</details>



This page details the OpenAgentCore Web Console's overview, metrics, and monitoring functionalities. These pages provide administrators with insights into the health, capacity, usage, and failures of their OpenAgentCore deployment. They cover a getting-started checklist, Core service metrics, Sandbox infrastructure metrics, Agent execution metrics, and historical data for fleet and runtime activity.

## Overview Page

The Overview page [apps/web/src/features/overview/OverviewPage.tsx:95-139]() serves as the central dashboard for the OpenAgentCore deployment. It presents a high-level summary of the system's health, running sessions, sandbox capacity, and work needing attention.

### Getting Started Checklist

The "Getting started" checklist [apps/web/src/i18n/locales/en/overview.ts:11-55]() guides new administrators through the initial setup steps. These steps can be completed in any order and include:
1.  **Get sandboxes ready**: Setting up the sandbox backend and connecting nodes.
2.  **Set a default model configuration**: Configuring the model service address and API key for the default Harness.
3.  **Create a project and issue a key**: Creating a project and issuing an API key for applications to interact with Core.
4.  **Run the first Session**: Guiding users to initiate their first session using the Agents API.

The checklist tracks progress [apps/web/src/i18n/locales/en/overview.ts:14]() and provides links to relevant configuration pages or documentation.

### Deployment Health and KPIs

The Overview page displays key performance indicators (KPIs) for deployment health [apps/web/src/i18n/locales/en/overview.ts:57-73]().
*   **Service status**: Indicates the overall health of the deployment, which can be `Healthy`, `Degraded`, `Down`, or `Unknown` [apps/web/src/i18n/locales/en/overview.ts:101-105](). A degraded status might indicate Web API read failures, unavailable nodes, or recent session failures.
*   **Running Sessions**: The number of sessions currently in progress across all projects [apps/web/src/i18n/locales/en/overview.ts:65-66]().
*   **Sandbox capacity**: Shows active sandboxes against the active limit of online hosts [apps/web/src/i18n/locales/en/overview.ts:68-69](). For E2B deployments, it shows running sandboxes in the E2B cloud [apps/web/src/i18n/locales/en/overview.ts:70-71]().
*   **Needs attention**: Highlights failed sessions and sessions waiting for caller input within the last 24 hours [apps/web/src/i18n/locales/en/overview.ts:72-73]().

### Session Activity and Fleet Overview

The page includes a "Session activity" chart [apps/web/src/i18n/locales/en/overview.ts:88-98]() showing sessions created per hour across all projects, with an overlay for failed sessions.

The "Fleet" section [apps/web/src/i18n/locales/en/overview.ts:117-140]() provides a topology view of Core and its nodes, indicating their availability and active sandboxes. It allows navigation to individual node pages or Core metrics.

#### Overview Page Data Flow

The `OverviewPage` component [apps/web/src/features/overview/OverviewPage.tsx:95-139]() fetches data from several sources:
*   `useProjects()`: Retrieves a list of projects [apps/web/src/features/overview/OverviewPage.tsx:100]().
*   `installationQuery`: Fetches installation details [apps/web/src/features/overview/OverviewPage.tsx:104]().
*   `useOverviewData()`: Loads overview-specific data, including session summaries and activity [apps/web/src/features/overview/OverviewPage.tsx:76-93](). This function uses `overviewQuery` [apps/web/src/features/overview/overview-queries.ts]() to fetch data from the `/core/v1/summary` API endpoint [docs/web/console-api-usage.md:76]().
*   `useSandboxFleet()`: Gathers information about the sandbox fleet and deployments [apps/web/src/features/overview/OverviewPage.tsx:106]().

These data sources are combined to calculate and display the various KPIs and charts on the Overview page.

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        OverviewPage[OverviewPage.tsx]
        GettingStarted[GettingStarted.tsx]
        FleetOverview[FleetOverview.tsx]
        TimeSeriesChart[TimeSeriesChart.tsx]
    end

    subgraph "Core Service (services/core)"
        CoreAPI["/core/v1/summary"]
        CoreAPIInstallation["/core/v1/installation"]
        CoreAPISandbox["/core/v1/sandbox/**"]
        CoreAPIProjects["/core/v1/projects"]
    end

    OverviewPage --> GettingStarted
    OverviewPage --> FleetOverview
    OverviewPage --> TimeSeriesChart

    OverviewPage -- "useOverviewData (overviewQuery)" --> CoreAPI
    OverviewPage -- "installationQuery" --> CoreAPIInstallation
    OverviewPage -- "useSandboxFleet" --> CoreAPISandbox
    OverviewPage -- "useProjects" --> CoreAPIProjects

    style OverviewPage fill:#ace,stroke:#333,stroke-width:2px
    style CoreAPI fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPIInstallation fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPISandbox fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPIProjects fill:#f9f,stroke:#333,stroke-width:2px
```
**Overview Page Data Flow**
Sources: [apps/web/src/features/overview/OverviewPage.tsx:95-139](), [apps/web/src/features/overview/overview-queries.ts](), [docs/web/console-api-usage.md:76]()

## Core Metrics Page

The Core Metrics page [apps/web/src/features/metrics/CoreMetricsPage.tsx]() provides detailed insights into the health and performance of the Core service process. It covers execution, database, and background job metrics.

### Key Metrics

*   **Execution concurrency (slots)**: The maximum number of sessions Core can run concurrently [apps/web/src/i18n/locales/en/metrics.ts:119-120]().
*   **Queued Turns**: The number of turns waiting for execution, either for a free slot or for their session's daemon to connect [apps/web/src/i18n/locales/en/metrics.ts:121-122]().
*   **Queue wait p95**: The 95th percentile of the time turns waited from queueing to start [apps/web/src/i18n/locales/en/metrics.ts:124-125]().
*   **Interrupted Turns**: Turns that failed due to Core recovery interrupting their execution, e.g., after a restart [apps/web/src/i18n/locales/en/metrics.ts:126-127]().
*   **Database latency p95**: The 95th percentile of the round-trip time for Core's periodic database probes [apps/web/src/i18n/locales/en/metrics.ts:128-129]().
*   **CPU and Memory**: Core process CPU usage and resident memory against their configured limits [apps/web/src/i18n/locales/en/metrics.ts:130]().
*   **Background jobs**: Status of periodic tasks running within the Core process [apps/web/src/i18n/locales/en/metrics.ts:168-179]().

### Diagnostics

The "Diagnostics" section [apps/web/src/i18n/locales/en/metrics.ts:135-139]() provides internal process metrics such as Go heap usage, number of goroutines, and database connection pool statistics.

#### Core Metrics Data Flow

The Core Metrics page fetches its data from the `/core/v1/metrics` API endpoint [docs/web/console-api-usage.md:78](). This endpoint provides a comprehensive set of metrics about the Core service's internal state and performance.

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        CoreMetricsPage[CoreMetricsPage.tsx]
    end

    subgraph "Core Service (services/core)"
        CoreAPIMetrics["GET /core/v1/metrics"]
    end

    CoreMetricsPage -- "Fetches metrics data" --> CoreAPIMetrics

    style CoreMetricsPage fill:#ace,stroke:#333,stroke-width:2px
    style CoreAPIMetrics fill:#f9f,stroke:#333,stroke-width:2px
```
**Core Metrics Data Flow**
Sources: [apps/web/src/features/metrics/CoreMetricsPage.tsx](), [docs/web/console-api-usage.md:78]()

## Agent Metrics Page

The Agent Metrics page [apps/web/src/features/metrics/AgentMetricsPage.tsx]() offers a detailed view of Agent execution across all projects. It tracks requests, errors, duration, token usage, models, and tool calls over various time ranges (1 hour, 6 hours, 24 hours, or 7 days) [apps/web/src/i18n/locales/en/metrics.ts:42-43]().

### Key Metrics

*   **Requests**: Total number of Agent turns created, including completed and unfinished ones [apps/web/src/i18n/locales/en/metrics.ts:54-55]().
*   **Error rate**: The ratio of failed turns to finished turns (completed + failed + cancelled) [apps/web/src/i18n/locales/en/metrics.ts:56-57]().
*   **Average duration (latency)**: The average time taken for finished turns from start to finish [apps/web/src/i18n/locales/en/metrics.ts:58-61]().
*   **Tokens**: Total token usage (input and output) reported by Agent turns [apps/web/src/i18n/locales/en/metrics.ts:62]().
*   **Tool calls**: Counts of function, MCP, shell, web search, and subagent calls recorded as session items [apps/web/src/i18n/locales/en/metrics.ts:63]().

### Breakdown by Model and Agent

The page provides breakdowns of metrics by:
*   **Models**: Token and request counts per model, derived from the Session's Agent snapshot [apps/web/src/i18n/locales/en/metrics.ts:72-74]().
*   **Agents**: Requests, errors, and tokens for each Agent, grouped by project [apps/web/src/i18n/locales/en/metrics.ts:79-80]().
*   **API Key**: Sessions created, running, failed, tokens, and coverage grouped by the API key that created them [apps/web/src/i18n/locales/en/metrics.ts:90-105]().

Failed turns can be linked directly to the relevant sessions for further investigation [apps/web/e2e/monitoring.spec.ts:81-98]().

#### Agent Metrics Data Flow

Agent metrics are aggregated in the browser from each project's Session, Turn, and Item lists [apps/web/src/i18n/locales/en/metrics.ts:23](). The console reads session data using routes like `/sessions`, `/sessions/{session_id}/items`, and `/sessions/{session_id}/turns` [docs/web/console-api-usage.md:45](). The `/core/v1/summary` endpoint is also used for usage summaries [docs/web/console-api-usage.md:76]().

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        AgentMetricsPage[AgentMetricsPage.tsx]
    end

    subgraph "Core Service (services/core)"
        CoreAPISessions["GET /core/v1/projects/{project_id}/sessions"]
        CoreAPISessionItems["GET /core/v1/projects/{project_id}/sessions/{session_id}/items"]
        CoreAPISessionTurns["GET /core/v1/projects/{project_id}/sessions/{session_id}/turns"]
        CoreAPISummary["GET /core/v1/summary"]
    end

    AgentMetricsPage -- "Fetches session lists" --> CoreAPISessions
    AgentMetricsPage -- "Fetches session items" --> CoreAPISessionItems
    AgentMetricsPage -- "Fetches session turns" --> CoreAPISessionTurns
    AgentMetricsPage -- "Fetches usage summary" --> CoreAPISummary

    style AgentMetricsPage fill:#ace,stroke:#333,stroke-width:2px
    style CoreAPISessions fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPISessionItems fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPISessionTurns fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPISummary fill:#f9f,stroke:#333,stroke-width:2px
```
**Agent Metrics Data Flow**
Sources: [apps/web/src/features/metrics/AgentMetricsPage.tsx](), [docs/web/console-api-usage.md:45](), [docs/web/console-api-usage.md:76]()

## Sandbox Metrics Page

The Sandbox Metrics page [apps/web/src/features/metrics/SandboxMetricsPage.tsx]() provides monitoring for hosted runtimes across projects, including their CPU and memory observations over time. For E2B deployments, it also shows sandboxes held in E2B's cloud [apps/web/src/i18n/locales/en/metrics.ts:183]().

### Key Metrics and Features

*   **Hosted Runtimes**: Displays active and total hosted runtimes, along with their CPU and memory usage.
*   **Recorded compute lifecycle state**: When supported by the provider, this shows the different phases of a sandbox's compute lifecycle.
*   **Time range selection**: Allows viewing metrics over various durations (15 minutes, 1 hour, 6 hours, 24 hours, 7 days) [apps/web/src/i18n/locales/en/metrics.ts:7-13]().
*   **Runtime details dialog**: Clicking on a hosted runtime opens a dialog with its specific figures [apps/web/src/features/metrics/SandboxMetricsPage.tsx:92]().

#### Sandbox Metrics Data Flow

The Sandbox Metrics page relies on `useSandboxFleet()` [apps/web/src/features/metrics/SandboxMetricsPage.tsx:87]() to get fleet information and `useHostedRuntimes()` [apps/web/src/features/metrics/SandboxMetricsPage.tsx:58-74]() to fetch hosted runtime data. The `hostedRuntimesQuery` [apps/web/src/features/metrics/metrics-queries.ts]() is used to retrieve this information, which internally queries the `/core/v1/sandbox/**` API endpoints [docs/web/console-api-usage.md:13](). Historical data for each hosted session is loaded using `loadRuntimeDurableSnapshot` [apps/web/src/features/metrics/SandboxMetricsPage.tsx:77-80](), which in turn uses project clients to fetch session-specific runtime history.

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        SandboxMetricsPage[SandboxMetricsPage.tsx]
        useSandboxFleet[useSandboxFleet]
        useHostedRuntimes[useHostedRuntimes]
        loadRuntimeDurableSnapshot[loadRuntimeDurableSnapshot]
    end

    subgraph "Core Service (services/core)"
        CoreAPISandboxAdmin["GET /core/v1/sandbox/**"]
        CoreAPISessionRuntimeHistory["GET /core/v1/projects/{project_id}/sessions/{session_id}/runtime-history"]
    end

    SandboxMetricsPage --> useSandboxFleet
    SandboxMetricsPage --> useHostedRuntimes
    useHostedRuntimes -- "hostedRuntimesQuery" --> CoreAPISandboxAdmin
    SandboxMetricsPage --> loadRuntimeDurableSnapshot
    loadRuntimeDurableSnapshot --> CoreAPISessionRuntimeHistory

    style SandboxMetricsPage fill:#ace,stroke:#333,stroke-width:2px
    style CoreAPISandboxAdmin fill:#f9f,stroke:#333,stroke-width:2px
    style CoreAPISessionRuntimeHistory fill:#f9f,stroke:#333,stroke-width:2px
```
**Sandbox Metrics Data Flow**
Sources: [apps/web/src/features/metrics/SandboxMetricsPage.tsx:87](), [apps/web/src/features/metrics/SandboxMetricsPage.tsx:58-74](), [apps/web/src/features/metrics/metrics-queries.ts](), [docs/web/console-api-usage.md:13](), [apps/web/src/features/metrics/SandboxMetricsPage.tsx:77-80]()

---

# Page: Sessions, Resources, and Settings Views

# Sessions, Resources, and Settings Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/resources.spec.ts](apps/web/e2e/resources.spec.ts)
- [apps/web/e2e/system.spec.ts](apps/web/e2e/system.spec.ts)
- [apps/web/src/features/sessions/ExecutorConnectionPanel.tsx](apps/web/src/features/sessions/ExecutorConnectionPanel.tsx)
- [apps/web/src/features/sessions/ExecutorCredentialsSection.tsx](apps/web/src/features/sessions/ExecutorCredentialsSection.tsx)
- [apps/web/src/features/sessions/ExecutorInstallPanel.tsx](apps/web/src/features/sessions/ExecutorInstallPanel.tsx)
- [apps/web/src/features/sessions/executor-connection-query.ts](apps/web/src/features/sessions/executor-connection-query.ts)
- [apps/web/src/features/sessions/executor-connection.css](apps/web/src/features/sessions/executor-connection.css)
- [apps/web/src/features/sessions/executor-connection.test.ts](apps/web/src/features/sessions/executor-connection.test.ts)
- [apps/web/src/features/sessions/executor-connection.ts](apps/web/src/features/sessions/executor-connection.ts)
- [apps/web/src/features/sessions/executor-credential-file.tsx](apps/web/src/features/sessions/executor-credential-file.tsx)
- [apps/web/src/features/sessions/executor-credential-ownership.test.tsx](apps/web/src/features/sessions/executor-credential-ownership.test.tsx)
- [apps/web/src/features/sessions/executor-install.ts](apps/web/src/features/sessions/executor-install.ts)
- [apps/web/src/features/settings/SettingsPage.tsx](apps/web/src/features/settings/SettingsPage.tsx)
- [apps/web/src/features/settings/SettingsTabs.tsx](apps/web/src/features/settings/SettingsTabs.tsx)
- [apps/web/src/features/settings/WorkspaceStorageSettings.tsx](apps/web/src/features/settings/WorkspaceStorageSettings.tsx)
- [apps/web/src/features/system/HarnessCard.tsx](apps/web/src/features/system/HarnessCard.tsx)
- [apps/web/src/features/system/StartupSettings.tsx](apps/web/src/features/system/StartupSettings.tsx)
- [apps/web/src/features/system/SystemPage.tsx](apps/web/src/features/system/SystemPage.tsx)
- [apps/web/src/features/system/system.css](apps/web/src/features/system/system.css)
- [apps/web/src/i18n/locales/en/agents.ts](apps/web/src/i18n/locales/en/agents.ts)
- [apps/web/src/i18n/locales/en/pages.ts](apps/web/src/i18n/locales/en/pages.ts)
- [apps/web/src/i18n/locales/en/sessions.ts](apps/web/src/i18n/locales/en/sessions.ts)
- [apps/web/src/i18n/locales/en/system.ts](apps/web/src/i18n/locales/en/system.ts)
- [apps/web/src/i18n/locales/en/vaults.ts](apps/web/src/i18n/locales/en/vaults.ts)
- [apps/web/src/i18n/locales/en/workspace-storage.ts](apps/web/src/i18n/locales/en/workspace-storage.ts)
- [apps/web/src/i18n/locales/zh-CN/agents.ts](apps/web/src/i18n/locales/zh-CN/agents.ts)
- [apps/web/src/i18n/locales/zh-CN/onboarding.ts](apps/web/src/i18n/locales/zh-CN/onboarding.ts)
- [apps/web/src/i18n/locales/zh-CN/pages.ts](apps/web/src/i18n/locales/zh-CN/pages.ts)
- [apps/web/src/i18n/locales/zh-CN/sessions.ts](apps/web/src/i18n/locales/zh-CN/sessions.ts)
- [apps/web/src/i18n/locales/zh-CN/system.ts](apps/web/src/i18n/locales/zh-CN/system.ts)
- [apps/web/src/i18n/locales/zh-CN/vaults.ts](apps/web/src/i18n/locales/zh-CN/vaults.ts)
- [apps/web/src/i18n/locales/zh-CN/workspace-storage.ts](apps/web/src/i18n/locales/zh-CN/workspace-storage.ts)
- [apps/web/src/lib/harness-labels.ts](apps/web/src/lib/harness-labels.ts)

</details>



This page details the implementation of various views within the OpenAgentCore (OAC) web console related to sessions, resources, and system settings. It covers the UI components for session logs, executor connection and credential management, project and API key administration, and system-wide configurations like default model settings and workspace storage.

## Session Pages and Logs

The session log provides an overview of all active and historical sessions, allowing users to monitor their status, filter by various criteria, and delve into individual session details.

### Session Log Overview

The `Session log` view, implemented in the web console, displays a list of sessions created by callers using project API keys. Sessions are ordered by most recent activity. The console can read session data and delete idle sessions. Opening a session reveals its conversation, trace, and individual turns.

The `sessions.log` translation keys define the labels and help texts for this view, including filters for status, agent, and environment, and a search bar for IDs, agents, models, or errors.
[apps/web/src/i18n/locales/en/sessions.ts:22-50]()
[apps/web/src/i18n/locales/zh-CN/sessions.ts:19-47]()

### Session Detail View

When a user opens a specific session from the log, the `Session detail` view provides comprehensive information about that session. This includes:
*   **Session Facts**: ID, project, creator, status, agent, model, harness, environment, creation time, last active time, vaults, and metadata.
    [apps/web/src/i18n/locales/en/sessions.ts:51-65]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:48-62]()
*   **Waiting For**: Details if the session is awaiting a function call result or an application action.
    [apps/web/src/i18n/locales/en/sessions.ts:66-68]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:63-65]()
*   **Session Usage (KPI)**: Displays token counts (input, output, total, cached, reasoning) and the number of turns. These are running totals reported by Core, not billing records.
    [apps/web/src/i18n/locales/en/sessions.ts:83-91]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:80-88]()
*   **History**: A read-only view of the session's history, including conversation, trace, and turns. This view automatically refreshes every 5 seconds while the session is running or waiting for input.
    [apps/web/src/i18n/locales/en/sessions.ts:92-111]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:89-109]()
*   **Turn Table**: A detailed table of each turn, showing status, start time, duration, items, and token usage.
    [apps/web/src/i18n/locales/en/sessions.ts:112-125]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:110-123]()
*   **Runtime**: For hosted sandboxes, this section displays CPU and memory usage observed by Core, along with historical samples.
    [apps/web/src/i18n/locales/en/sessions.ts:126-148]()
    [apps/web/src/i18n/locales/zh-CN/sessions.ts:124-145]()

### Executor Connection and Credentials Panels

For self-hosted environments, the console provides panels to manage the connection and credentials for the executor daemon.

#### Executor Connection Panel

The `Host connection` panel, defined by `sessions.executor.connection` translation keys, shows the status of the executor's connection to Core. It indicates whether the executor is connected, disconnected, or if its bound credential has been revoked. It also displays the last seen heartbeat.
[apps/web/src/i18n/locales/en/sessions.ts:149-160]()
[apps/web/src/i18n/locales/zh-CN/sessions.ts:146-162]()

The `ExecutorConnectionPanel` component is responsible for rendering this information.
[apps/web/src/features/sessions/ExecutorConnectionPanel.tsx]()

#### Executor Credentials Panel

The `Executor credentials` panel allows users to issue, rotate, restore, and revoke credentials for a self-hosted executor. These credentials are environment-specific and do not grant access to the Agents API. Credentials are shown only once upon issuance and must be securely stored on the executor host.

The `sessions.executor` translation keys define the UI texts for this panel.
[apps/web/src/i18n/locales/en/sessions.ts:149-160]()
[apps/web/src/i18n/locales/zh-CN/sessions.ts:146-162]()

The `ExecutorCredentialsSection` component handles the logic and rendering for managing executor credentials.
[apps/web/src/features/sessions/ExecutorCredentialsSection.tsx]()

#### Executor Installation Panel

The `ExecutorInstallPanel` component provides guidance and commands for installing and running the executor daemon on a host machine. It outlines the steps to download the installer, install harnesses, start the daemon, and verify the connection.
[apps/web/src/features/sessions/ExecutorInstallPanel.tsx]()

Sources:
* [apps/web/src/i18n/locales/en/sessions.ts]()
* [apps/web/src/i18n/locales/zh-CN/sessions.ts]()
* [apps/web/src/features/sessions/ExecutorConnectionPanel.tsx]()
* [apps/web/src/features/sessions/ExecutorCredentialsSection.tsx]()
* [apps/web/src/features/sessions/ExecutorInstallPanel.tsx]()

## Resources Views (Agents, Skills, Vaults, Templates)

The `Resources` section of the web console, as described in the `onboarding.tour.chapters.resources` translation, provides a centralized place to manage various assets created by applications.
[apps/web/src/i18n/locales/zh-CN/onboarding.ts:25-31]()

This includes:
*   **Agents**: Management of agents, including who created them.
*   **Environment Templates**: Configuration templates for environments.
*   **Skills**: Definitions of skills available to agents.
*   **Files and Vaults**: Storage for files and secure vaults for credentials. Credentials in vaults are write-only and never echoed back.
    [apps/web/src/i18n/locales/en/vaults.ts]()
    [apps/web/src/i18n/locales/zh-CN/vaults.ts]()

The console allows viewing any asset and securely deleting them.
[apps/web/src/i18n/locales/zh-CN/onboarding.ts:30-31]()

Sources:
* [apps/web/src/i18n/locales/zh-CN/onboarding.ts]()
* [apps/web/src/i18n/locales/en/vaults.ts]()
* [apps/web/src/i18n/locales/zh-CN/vaults.ts]()
* [apps/web/src/i18n/locales/en/agents.ts]()
* [apps/web/src/i18n/locales/zh-CN/agents.ts]()

## System & Settings Pages

The `Platform` section of the web console, as described in `onboarding.tour.chapters.platform`, focuses on the deployment itself.
[apps/web/src/i18n/locales/zh-CN/onboarding.ts:32-39]()

This includes:
*   **Projects & API Keys**: Creation of projects and issuance of project API keys (which are shown only once).
*   **Nodes**: Enrollment and capacity monitoring of nodes.
*   **Settings**: Configuration of sandbox scheduling, workspace storage, model credentials, and service settings.

### System Page

The `SystemPage` component [apps/web/src/features/system/SystemPage.tsx:32-77]() displays installation details and effective startup settings for the Core service.

#### Installation Details

The `installation` section of the `SystemPage` shows read-only facts about the OAC installation, such as the public URL, API base URL, installation ID, and source commit.
[apps/web/src/i18n/locales/en/system.ts:5-18]()
[apps/web/src/i18n/locales/zh-CN/system.ts:7-20]()

The `installationQuery` is used to fetch this data.
[apps/web/src/features/system/SystemPage.tsx:35]()

#### Startup Settings

The `StartupSettings` component [apps/web/src/features/system/StartupSettings.tsx:20-65]() displays the process settings loaded by Core. These settings are read-only and are managed through environment variables. Sensitive settings only indicate whether they are configured, not their actual values. A link to documentation on how to change these settings is provided.
[apps/web/src/i18n/locales/en/system.ts:19-31]()
[apps/web/src/i18n/locales/zh-CN/system.ts:21-33]()

The `StartupSettings` component receives `CoreInstallationConfiguration` as a prop.
[apps/web/src/features/system/StartupSettings.tsx:20]()

### Default Model Configuration

The `Default model configuration` section, implemented by `HarnessCard` components, allows administrators to set default model configurations for each harness.
[apps/web/src/i18n/locales/en/system.ts:33-104]()
[apps/web/src/i18n/locales/zh-CN/system.ts:35-111]()

This configuration includes:
*   **Model Provider**: The service providing the model.
*   **Default Model ID**: The specific model to use.
*   **Protocol**: The communication protocol.
*   **Base URL**: The endpoint for the model service.
*   **API Key**: The credential for accessing the model service (encrypted and never displayed after entry).
*   **Context Window**: The model's context window in tokens.
*   **Max Output Tokens**: The maximum tokens the model can output in a single response.
*   **Harness Configuration (JSON)**: Advanced, native model settings specific to the harness.

The UI allows setting, replacing, and clearing these configurations. Validation ensures correct input, such as valid HTTPS URLs for `Base URL` and appropriate token limits.
[apps/web/e2e/system.spec.ts:28-63]()

#### Default Model Configuration Flow

The following diagram illustrates the data flow for managing default model configurations.

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[HarnessCard Component] --> B{Set/Replace/Clear Action}
        B -- "Set/Replace" --> C[Model Configuration Form]
        C -- "User Input (Model ID, Base URL, API Key, etc.)" --> D[Validation Logic]
        D -- "Valid" --> E[admin.configureDefaultModel() API Call]
        D -- "Invalid" --> F[Display Validation Errors]
        B -- "Clear" --> G[Clear Confirmation Dialog]
        G -- "Confirm Clear" --> H[admin.clearDefaultModel() API Call]
    end

    subgraph "Core Service (services/core)"
        E --> I[Core API Endpoint: /v1/admin/default-model]
        H --> I
        I --> J[Persistence Layer (PostgreSQL)]
        J -- "Store/Update/Delete Default Model Config" --> K[Database]
    end

    subgraph "User Interface"
        F --> "User sees errors"
        K -- "Configuration changes reflected" --> A
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 1: Default Model Configuration Management Flow**

Sources:
* [apps/web/src/i18n/locales/en/system.ts:33-104]()
* [apps/web/src/i18n/locales/zh-CN/system.ts:35-111]()
* [apps/web/e2e/system.spec.ts:28-63]()
* [apps/web/src/features/system/HarnessCard.tsx]()

### Workspace Storage Settings

The `WorkspaceStorageSettings` component [apps/web/src/features/settings/WorkspaceStorageSettings.tsx:77-88]() allows configuration of independent workspace storage. This includes selecting a storage adapter, defining parameters, and setting tenant capacity.

The `workspaceStorage` translation keys define the labels and help texts for this section.
[apps/web/src/i18n/locales/en/workspace-storage.ts:1-30]()
[apps/web/src/i18n/locales/zh-CN/workspace-storage.ts:1-30]()

Key aspects include:
*   **Adapter**: The identifier of the installed filesystem adapter.
*   **Parameters (JSON)**: Public configuration shared with nodes. Secrets should not be included here.
*   **Credential (JSON, write-only)**: A write-only field for adapter credentials.
*   **Tenant Capacity (MiB)**: Defines the storage limit for tenants. A positive limit requires quota-enforcing storage. Zero disables limits. Changes apply to subsequent workspace admissions.

The `StorageEditor` component [apps/web/src/features/settings/WorkspaceStorageSettings.tsx:17-75]() handles the form for configuring or editing workspace storage. It uses `admin.configureWorkspaceStorage()` to persist changes.
[apps/web/src/features/settings/WorkspaceStorageSettings.tsx:49]()

#### Workspace Storage Configuration Flow

The following diagram illustrates the interaction between the web console and the Core service for managing workspace storage.

```mermaid
graph TD
    subgraph "Web Console (apps/web)"
        A[WorkspaceStorageSettings Component] --> B{Configure/Edit Action}
        B -- "Configure/Edit" --> C[StorageEditor Modal]
        C -- "User Input (Adapter, Parameters, Credential, Capacity)" --> D[Validation Logic]
        D -- "Valid" --> E[admin.configureWorkspaceStorage() API Call]
        D -- "Invalid" --> F[Display Validation Errors]
    end

    subgraph "Core Service (services/core)"
        E --> G[Core API Endpoint: /v1/admin/workspace-storage]
        G --> H[Persistence Layer (PostgreSQL)]
        H -- "Store/Update Workspace Storage Config" --> I[Database]
    end

    subgraph "User Interface"
        F --> "User sees errors"
        I -- "Configuration changes reflected" --> A
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram 2: Workspace Storage Configuration Flow**

Sources:
* [apps/web/src/i18n/locales/en/workspace-storage.ts]()
* [apps/web/src/i18n/locales/zh-CN/workspace-storage.ts]()
* [apps/web/src/features/settings/WorkspaceStorageSettings.tsx]()

Sources:
* [apps/web/src/i18n/locales/zh-CN/onboarding.ts]()
* [apps/web/src/i18n/locales/en/system.ts]()
* [apps/web/src/i18n/locales/zh-CN/system.ts]()
* [apps/web/src/features/system/SystemPage.tsx]()
* [apps/web/src/features/system/StartupSettings.tsx]()
* [apps/web/src/features/settings/WorkspaceStorageSettings.tsx]()
* [apps/web/src/i18n/locales/en/workspace-storage.ts]()
* [apps/web/src/i18n/locales/zh-CN/workspace-storage.ts]()

---

# Page: Console Frontend Infrastructure and Testing

# Console Frontend Infrastructure and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/e2e/unified-settings.spec.ts](apps/web/e2e/unified-settings.spec.ts)
- [apps/web/src/components/AppearanceMenu.tsx](apps/web/src/components/AppearanceMenu.tsx)
- [apps/web/src/features/overview/overview.css](apps/web/src/features/overview/overview.css)
- [apps/web/src/features/request-log/request-log.css](apps/web/src/features/request-log/request-log.css)
- [apps/web/src/features/sandbox/sandbox-deployment-write.test.ts](apps/web/src/features/sandbox/sandbox-deployment-write.test.ts)
- [apps/web/src/features/sandbox/sandbox-deployment-write.ts](apps/web/src/features/sandbox/sandbox-deployment-write.ts)
- [apps/web/src/features/sandbox/sandbox-queries.ts](apps/web/src/features/sandbox/sandbox-queries.ts)
- [apps/web/src/features/sandbox/sandbox-write-ownership.ts](apps/web/src/features/sandbox/sandbox-write-ownership.ts)
- [apps/web/src/features/sessions/SessionLogPage.tsx](apps/web/src/features/sessions/SessionLogPage.tsx)
- [apps/web/src/features/settings/settings.css](apps/web/src/features/settings/settings.css)
- [apps/web/src/i18n/i18n.test.tsx](apps/web/src/i18n/i18n.test.tsx)
- [apps/web/src/i18n/index.ts](apps/web/src/i18n/index.ts)
- [apps/web/src/lib/console-routes.test.ts](apps/web/src/lib/console-routes.test.ts)
- [apps/web/src/style.css](apps/web/src/style.css)
- [apps/web/src/styles/console.css](apps/web/src/styles/console.css)
- [apps/web/src/styles/system.css](apps/web/src/styles/system.css)
- [docs/web/console-server.md](docs/web/console-server.md)
- [docs/zh/web/console-server.md](docs/zh/web/console-server.md)

</details>



This page details the foundational elements of the OpenAgentCore web console (`apps/web`) and its testing strategy. It covers the styling system, internationalization (i18n) resources, console routing, the data query layer, Playwright end-to-end (E2E) testing with `fixture-console`, and the role of the console server (`services/web`).

## Styling System

The console's visual design is built upon a component system that leverages a "Beautiful UI" vocabulary, defining a consistent aesthetic across the application. This system establishes a cool canvas background, white cards with hairline rings and smooth shadows, an ink ramp for text, pill buttons, filled fields, dark tooltips, and indigo as the primary accent color [apps/web/src/styles/system.css:1-45]().

The core styling is defined in `apps/web/src/style.css` and `apps/web/src/styles/system.css`. `apps/web/src/style.css` sets global CSS variables for colors, fonts, and basic element styles, acting as an alias layer over the Beautiful UI foundation [apps/web/src/style.css:1-46](). It defines semantic color variables like `--fg` (foreground), `--surface`, `--accent`, and status colors (`--danger`, `--warning`, `--success`) [apps/web/src/style.css:19-30](). It also specifies the primary font stack (`--font-console`) and a monospace font (`--font-mono`) [apps/web/src/style.css:12-16, 43-46]().

`apps/web/src/styles/system.css` builds upon these global variables to define the visual grammar of the console. It sets specific values for accent colors, status colors, and shadow effects, including a dark mode variant [apps/web/src/styles/system.css:15-67](). It also defines common UI element styles such as scrollbars [apps/web/src/styles/system.css:86-100](), application shell layout [apps/web/src/styles/system.css:111-136](), and navigation elements [apps/web/src/styles/system.css:165-238]().

Feature-specific stylesheets, such as `apps/web/src/features/settings/settings.css` and `apps/web/src/features/overview/overview.css`, then arrange these primitives to create the layout and appearance of individual pages and components. For example, `apps/web/src/features/settings/settings.css` defines the layout for settings pages, including tab navigation, row-based displays, and card styling [apps/web/src/features/settings/settings.css:5-181](). Similarly, `apps/web/src/features/overview/overview.css` styles the overview page's metric tiles and getting started sections [apps/web/src/features/overview/overview.css:3-181]().

Sources:
- [apps/web/src/styles/system.css:1-45]()
- [apps/web/src/styles/system.css:15-67]()
- [apps/web/src/styles/system.css:86-100]()
- [apps/web/src/styles/system.css:111-136]()
- [apps/web/src/styles/system.css:165-238]()
- [apps/web/src/style.css:1-46]()
- [apps/web/src/style.css:12-16]()
- [apps/web/src/style.css:19-30]()
- [apps/web/src/style.css:43-46]()
- [apps/web/src/features/settings/settings.css:5-181]()
- [apps/web/src/features/overview/overview.css:3-181]()

## Internationalization (i18n) Resources

The console supports internationalization, primarily English (`en`) and Simplified Chinese (`zh-CN`). The `apps/web/src/i18n` directory manages these resources.

The `resources` object within `apps/web/src/i18n/resources.ts` holds the translation strings, organized by namespace (e.g., `common`, `overview`, `sessions`). A test ensures that English and Chinese resource keys are kept in sync across all namespaces [apps/web/src/i18n/i18n.test.tsx:20-23](). This prevents missing translations when new features or text are added.

The `i18n` instance, configured using `i18next`, handles language detection, loading resources, and translation [apps/web/src/i18n/index.ts:1-20](). It uses `i18next-browser-languagedetector` to automatically detect the user's language preference from the browser [apps/web/src/i18n/index.ts:10](). The `resolveLanguage` function determines the active language, prioritizing a saved choice over browser preferences [apps/web/src/i18n/i18n.test.tsx:47-51]().

Pluralization rules are handled by `i18next`'s built-in capabilities. For example, the tests demonstrate correct plural forms for English and Chinese based on count [apps/web/src/i18n/i18n.test.tsx:34-36, 54-57]().

The `useTranslation` hook from `react-i18next` is used in React components to access translation functions [apps/web/src/features/sessions/SessionLogPage.tsx:4-5](). This allows components to render text in the currently selected language. The `AppearanceMenu` component [apps/web/src/components/AppearanceMenu.tsx]() provides UI for users to switch languages [apps/web/src/i18n/i18n.test.tsx:38-43]().

Sources:
- [apps/web/src/i18n/i18n.test.tsx:20-23]()
- [apps/web/src/i18n/i18n.test.tsx:34-36]()
- [apps/web/src/i18n/i18n.test.tsx:38-43]()
- [apps/web/src/i18n/i18n.test.tsx:47-51]()
- [apps/web/src/i18n/i18n.test.tsx:54-57]()
- [apps/web/src/i18n/index.ts:1-20]()
- [apps/web/src/i18n/index.ts:10]()
- [apps/web/src/features/sessions/SessionLogPage.tsx:4-5]()
- [apps/web/src/components/AppearanceMenu.tsx]()

## Console Routes

The console uses hash-based routing to manage navigation within the single-page application. The `apps/web/src/lib/console-routes.ts` file defines the available views and their organization.

The `consoleNavGroups` array categorizes pages into "Monitor", "Resources", and "Platform" [apps/web/src/lib/console-routes.test.ts:8-13](). Each group contains a list of `views` (e.g., `overview`, `sessions`, `agents`, `settings`).

The `consoleViewFromHash` function parses the URL hash to determine the current view, handling legacy bookmarks and falling back to the "overview" page for unknown hashes [apps/web/src/lib/console-routes.test.ts:16-27](). Conversely, `consoleHashForView` generates the appropriate hash for a given view [apps/web/src/lib/console-routes.test.ts:26-28]().

The `routeParamsFromHash` and `hashWithParams` functions manage URL parameters, ensuring that only well-formed project and resource IDs are carried in the hash [apps/web/src/lib/console-routes.test.ts:35-38](). For example, a session page might include `project` and `id` parameters in its hash [apps/web/src/lib/console-routes.test.ts:19]().

The `consoleNavParent` function helps in highlighting the correct parent navigation item for detail pages, such as showing "Session log" as the parent for a specific "Session" view [apps/web/src/lib/console-routes.test.ts:31-32]().

Sources:
- [apps/web/src/lib/console-routes.test.ts:8-13]()
- [apps/web/src/lib/console-routes.test.ts:16-27]()
- [apps/web/src/lib/console-routes.test.ts:19]()
- [apps/web/src/lib/console-routes.test.ts:26-28]()
- [apps/web/src/lib/console-routes.test.ts:31-32]()
- [apps/web/src/lib/console-routes.test.ts:35-38]()

## Query Layer

The console interacts with the Core service through a query layer built on `react-query` (now TanStack Query) and the `agents-client` TypeScript package. This layer handles data fetching, caching, and invalidation.

The `packages/agents-client` package provides typed clients for interacting with the Core API, including `AdminClient` and `SandboxClient` [docs/web/console-server.md:65](). These clients are generated from the OpenAPI specification, ensuring type safety and consistency with the backend API.

The `apps/web/src/lib/queries.ts` file likely defines the `queryClient` instance and common query keys and utilities. For example, `collections.sessions` is used to manage session data [apps/web/src/features/sessions/SessionLogPage.tsx:71]().

Components use hooks like `useProjects` and `useProjectCollection` to fetch and manage data related to projects and their associated resources (e.g., sessions) [apps/web/src/features/sessions/SessionLogPage.tsx:51-52, 71](). These hooks abstract away the complexities of data fetching, providing loading states, error handling, and automatic re-fetching.

When data is modified (e.g., deleting a session), the `queryClient` is used to invalidate or update the cache, ensuring the UI reflects the latest state. The `forgetDeleted` function, for instance, is used to remove deleted items from the cache [apps/web/src/features/sessions/SessionLogPage.tsx:30]().

The query layer also handles partial failures, such as when some project data cannot be fetched, and displays appropriate toast notifications [apps/web/src/features/sessions/SessionLogPage.tsx:99-104]().

Sources:
- [docs/web/console-server.md:65]()
- [apps/web/src/features/sessions/SessionLogPage.tsx:30]()
- [apps/web/src/features/sessions/SessionLogPage.tsx:51-52]()
- [apps/web/src/features/sessions/SessionLogPage.tsx:71]()
- [apps/web/src/features/sessions/SessionLogPage.tsx:99-104]()

## Playwright E2E with `fixture-console`

End-to-end (E2E) testing for the console is performed using Playwright, with a custom `fixture-console` to set up the testing environment. These tests simulate user interactions and verify the console's behavior against the Core API.

The `apps/web/e2e` directory contains the E2E test specifications, such as `unified-settings.spec.ts`. These tests use Playwright's `test` and `expect` functions [apps/web/e2e/unified-settings.spec.ts:1]().

A key aspect of the E2E setup is the `fixture-console`, which provides helper functions like `openConsole`, `setDeployment`, and `expectManagementBoundary` [apps/web/e2e/unified-settings.spec.ts:2]().
- `openConsole(page, request, "settings?id=storage")` navigates the Playwright `page` to a specific console route and sets up request interception [apps/web/e2e/unified-settings.spec.ts:19]().
- `setDeployment(request, { ... })` allows tests to mock or control the state of the Core service by intercepting and responding to API requests [apps/web/e2e/unified-settings.spec.ts:121]().
- `expectManagementBoundary(request)` is used in `afterEach` hooks to ensure that no unauthorized requests are made after a test [apps/web/e2e/unified-settings.spec.ts:4]().

Tests frequently use `page.route` to intercept and mock API responses from the Core service. This allows for controlled testing of various scenarios, including successful operations, error conditions, and data changes [apps/web/e2e/unified-settings.spec.ts:11-18, 39-53, 79-86](). For example, a test might mock a `PUT /core/v1/workspace-storage` request to simulate a server error or a successful update [apps/web/e2e/unified-settings.spec.ts:44-51, 81-82]().

Assertions are made using `expect` to verify UI elements, text content, and dialog states [apps/web/e2e/unified-settings.spec.ts:20-24, 27-33, 58-67, 90-95](). Tests also check for specific behaviors like the absence of sensitive information (e.g., secrets) in the UI [apps/web/e2e/unified-settings.spec.ts:65, 73]().

Sources:
- [apps/web/e2e/unified-settings.spec.ts:1]()
- [apps/web/e2e/unified-settings.spec.ts:2]()
- [apps/web/e2e/unified-settings.spec.ts:4]()
- [apps/web/e2e/unified-settings.spec.ts:11-18]()
- [apps/web/e2e/unified-settings.spec.ts:19]()
- [apps/web/e2e/unified-settings.spec.ts:20-24]()
- [apps/web/e2e/unified-settings.spec.ts:27-33]()
- [apps/web/e2e/unified-settings.spec.ts:39-53]()
- [apps/web/e2e/unified-settings.spec.ts:44-51]()
- [apps/web/e2e/unified-settings.spec.ts:58-67]()
- [apps/web/e2e/unified-settings.spec.ts:65]()
- [apps/web/e2e/unified-settings.spec.ts:73]()
- [apps/web/e2e/unified-settings.spec.ts:79-86]()
- [apps/web/e2e/unified-settings.spec.ts:81-82]()
- [apps/web/e2e/unified-settings.spec.ts:90-95]()
- [apps/web/e2e/unified-settings.spec.ts:121]()

## Console Server (`services/web`)

The console server, implemented in `services/web` and running as the `oac-web` process, is responsible for serving the built console frontend, handling administrator authentication, and acting as a proxy for API requests to the Core service.

### Request Boundary

The console server acts as a central gateway for all web traffic. A deployment's reverse proxy directs all paths to the console server. The console server then intelligently routes requests based on their path:

```mermaid
flowchart LR
    browser["Administrator browser"]
    console["Console server (oac-web)"]
    core["Core service"]
    database[("PostgreSQL")]
    application["Application / official SDK"]
    machine["Nodes and Runtime daemons"]

    browser -- "same origin: /console/*, /core/v1/*; session cookie" --> console
    console -- "/core/v1/* with the Core key" --> core
    application -- "/v1 with a Project API key" --> console
    machine -- "/api/v1 with machine credentials" --> console
    console -- "/v1, /api/v1 and /docs unchanged" --> core
    core <--> database
```
Diagram: Console Server Request Flow
Sources:
- [docs/web/console-server.md:11-27]()

The console server handles various paths:
- `/healthz`: Returns `200 ok` for health checks [docs/web/console-server.md:32-34]().
- `/v1`, `/api/v1`, `/docs`: These are forwarded directly to the Core service, preserving the caller's credentials, streaming, and WebSocket upgrades [docs/web/console-server.md:35-36]().
- `/node-install/*`: Serves the node installation payload [docs/web/console-server.md:37-38]().
- `/console/auth`, `/console/auth/login`, `/console/auth/logout`: Handle administrator sign-in and sign-out [docs/web/console-server.md:39-40]().
- `/`, `/index.html`, `/favicon.svg`, `/oac-mark.svg`, `/assets/*`: Serve static console assets [docs/web/console-server.md:41-42]().
- `/console/config`: Provides console configuration details to the signed-in browser [docs/web/console-server.md:43-44]().
- `/core/v1/*`: These requests are forwarded to Core with the Core key [docs/web/console-server.md:45-46]().
- Other paths: Serve static assets or fall back to `index.html` [docs/web/console-server.md:47-48]().

Before processing most requests, the console server performs several checks:
1.  **Host and Origin Validation**: Ensures the `Host` header matches `OAC_PUBLIC_URL` and validates `Origin` and `Sec-Fetch-Site` headers to prevent cross-site request forgery (CSRF) [docs/web/console-server.md:45-47]().
2.  **Safe Request Validation**: Checks for malicious characters or invalid request targets in the path [docs/web/console-server.md:48-49]().
3.  **Sign-in**: For paths requiring authentication, it verifies the presence of a valid session cookie [docs/web/console-server.md:50]().

Sources:
- [docs/web/console-server.md:11-27]()
- [docs/web/console-server.md:32-34]()
- [docs/web/console-server.md:35-36]()
- [docs/web/console-server.md:37-38]()
- [docs/web/console-server.md:39-40]()
- [docs/web/console-server.md:41-42]()
- [docs/web/console-server.md:43-44]()
- [docs/web/console-server.md:45-46]()
- [docs/web/console-server.md:45-47]()
- [docs/web/console-server.md:47-48]()
- [docs/web/console-server.md:48-49]()
- [docs/web/console-server.md:50]()

### Forwarding to Core

For signed-in `/core/v1/*` requests, the console server acts as a proxy to the `OAC_WEB_UPSTREAM` (the Core service). It forwards the path and query parameters unchanged [docs/web/console-server.md:53-54]().

During forwarding, the console server:
-   Removes sensitive browser headers (`Authorization`, `Proxy-Authorization`, `Cookie`, `Origin`, `Referer`) [docs/web/console-server.md:57]().
-   Adds `Authorization: Bearer <Core key>` using the server's configured Core key [docs/web/console-server.md:58]().
-   Sets `X-Core-Console-Actor: console` for auditing purposes in Core [docs/web/console-server.md:59]().
-   Ignores ambient HTTP proxy settings to ensure the Core key only reaches the intended Core service [docs/web/console-server.md:60]().
-   Streams responses without buffering [docs/web/console-server.md:61]().

On the return path, it removes `Set-Cookie`, `WWW-Authenticate`, `Location`, `Refresh`, and `Access-Control-*` headers [docs/web/console-server.md:63](). Redirects or connection failures to Core result in a `502 core_unreachable` error [docs/web/console-server.md:64](). The console never retries requests [docs/web/console-server.md:65]().

Sources:
- [docs/web/console-server.md:53-54]()
- [docs/web/console-server.md:57]()
- [docs/web/console-server.md:58]()
- [docs/web/console-server.md:59]()
- [docs/web/console-server.md:60]()
- [docs/web/console-server.md:61]()
- [docs/web/console-server.md:63]()
- [docs/web/console-server.md:64]()
- [docs/web/console-server.md:65]()

### Sign-in

Administrator sign-in is handled via the Core key. There are no console accounts or usernames.
-   `GET /console/auth`: Checks authentication status, returning `{"mode":"login"}` or `{"mode":"authenticated"}` [docs/web/console-server.md:71]().
-   `POST /console/auth/login`: Accepts a `core_key` in the request body. If valid, it returns `{"mode":"authenticated"}` and sets an HttpOnly, SameSite=Strict, Secure session cookie (`core_console_session`) that lasts 12 hours [docs/web/console-server.md:72]().
-   `POST /console/auth/logout`: Ends the session and clears the cookie [docs/web/console-server.md:73]().

The console compares SHA-256 digests of the submitted and configured Core keys in constant time and never logs or returns the key [docs/web/console-server.md:77](). Sessions are stored in memory (max 64), and a console restart or Core key rotation invalidates all sessions [docs/web/console-server.md:78](). Rate limiting is applied to sign-in attempts to prevent brute-force attacks [docs/web/console-server.md:79-80]().

Sources:
- [docs/web/console-server.md:71]()
- [docs/web/console-server.md:72]()
- [docs/web/console-server.md:73]()
- [docs/web/console-server.md:77]()
- [docs/web/console-server.md:78]()
- [docs/web/console-server.md:79-80]()

### Console Configuration

The `GET /console/config` endpoint provides information necessary for adding nodes, including whether a node installer is available, its SHA-256 hash, and the supported sandbox providers (`docker`, `microsandbox`) [docs/web/console-server.md:89-94](). This information is read on every request, allowing newly added artifacts to appear without a server restart [docs/web/console-server.md:94]().

Sources:
- [docs/web/console-server.md:89-94]()

---

# Page: Deployment, Build, and Release

# Deployment, Build, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/compose/test_compose.py](deploy/compose/test_compose.py)
- [docs/getting-started/install-options.md](docs/getting-started/install-options.md)
- [docs/maintainers.md](docs/maintainers.md)
- [docs/zh/getting-started/install-options.md](docs/zh/getting-started/install-options.md)
- [docs/zh/maintainers.md](docs/zh/maintainers.md)
- [scripts/build-core-distribution.sh](scripts/build-core-distribution.sh)
- [scripts/ci_plan.py](scripts/ci_plan.py)
- [scripts/ci_plan_test.py](scripts/ci_plan_test.py)
- [scripts/compose-smoke.py](scripts/compose-smoke.py)
- [scripts/publish-core-release.py](scripts/publish-core-release.py)
- [scripts/publish-core-release.test.py](scripts/publish-core-release.test.py)
- [scripts/render-compose.py](scripts/render-compose.py)

</details>



This page provides a high-level overview of how OpenAgentCore (OAC) is packaged, installed, and released. It covers the various components involved in the build and release process, the installation methods, and the continuous integration (CI) workflows that ensure code quality and proper distribution. For detailed information on each topic, please refer to the linked child pages.

## Installation and Compose Topology

OAC offers several installation methods, primarily focusing on Docker Compose for self-hosting. The core installation process is managed by shell scripts (`install.sh` for Unix-like systems and `install.ps1` for Windows) which orchestrate the deployment of OAC's services. These scripts utilize a `compose.yaml` file [deploy/compose/compose.yaml:1-124]() to define the service topology, including an `init` service for one-time setup, a `database` service (PostgreSQL), the `core` service, and the `web` console.

The `compose.yaml` template [deploy/compose/compose.yaml:1-124]() pins specific image versions for `init`, `core`, and `web` to ensure consistent deployments. Secrets, such as the PostgreSQL password and Core key, are generated automatically during the initial setup and stored in Docker volumes [deploy/compose/compose.yaml:13-17,29-37,70-84,106-116](). The installer also handles ingress configuration and can be adapted for various hosting platforms like Dokploy and Coolify. Source installations are also supported for development purposes.

For details, see [Installation and Compose Topology](#7.1).

### OAC Docker Compose Service Topology

```mermaid
graph TD
    subgraph "Host Machine"
        A[install.sh / install.ps1] --> B(Docker Compose)
        B -- "Manages" --> C(Docker Volumes)
        B -- "Manages" --> D(Docker Network)
    end

    subgraph "Docker Compose Services"
        init_svc[init Service]
        db_svc[database Service (PostgreSQL)]
        core_svc[core Service]
        web_svc[web Service]
    end

    init_svc -- "Generates secrets, node installer metadata" --> C
    db_svc -- "Stores persistent data" --> C
    core_svc -- "Connects to" --> db_svc
    core_svc -- "Exposes API" --> web_svc
    web_svc -- "Serves UI, forwards API" --> core_svc
    web_svc -- "Published Port" --> A

    style init_svc fill:#f9f,stroke:#333,stroke-width:2px
    style db_svc fill:#bbf,stroke:#333,stroke-width:2px
    style core_svc fill:#bfb,stroke:#333,stroke-width:2px
    style web_svc fill:#ffb,stroke:#333,stroke-width:2px
    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style D fill:#eee,stroke:#333,stroke-width:2px
```
Sources: [docs/getting-started/install-options.md:7-17](), [deploy/compose/compose.yaml:1-124]()

## Configuration Reference and Operations

OAC's configuration is managed through a combination of process settings and runtime settings stored in the database. Process settings, such as `OAC_PUBLIC_URL`, `OAC_HOST`, and `OAC_WEB_PORT`, are typically defined in an `.env` file [docs/getting-started/install-options.md:50-56]() and can be modified after installation. The `oac apply` command is used to apply these changes.

The Core key is a critical security credential generated during installation and used for authentication. Operational tasks include backing up data volumes, upgrading OAC to newer versions (which often requires a fresh Compose project and data volume due to version policy [docs/getting-started/install-options.md:45-46]()), and managing the sandbox backend configuration.

For details, see [Configuration Reference and Operations](#7.2).

## Distribution Artifacts and Release Pipeline

The OAC release pipeline generates a comprehensive set of distribution artifacts from a single commit [docs/maintainers.md:9](). These artifacts include:

*   **Control Archive**: Contains the installer scripts (`install.sh`, `install.ps1`), the `oac` command-line tool, and Docker images for Core, Web, and ingress [docs/maintainers.md:9]().
*   **Offline Archive**: An optional, larger archive that includes the Runtime image and node artifacts in addition to the control archive contents [docs/maintainers.md:44]().
*   **Native Installers**: Platform-specific installers for `oac-daemon` on Linux amd64, macOS arm64, and Windows amd64 [docs/maintainers.md:49-51]().
*   **Harness Runtime Images**: Docker images for various harnesses like Codex, Claude SDK, and MiniMax Code [docs/maintainers.md:60-99]().

The `scripts/core-distribution-manifest.py` script plays a central role in recording the manifest of these artifacts, including commit hashes, image digests, and checksums [docs/maintainers.md:40](). The `publish-core-release.py` script handles the publication of these artifacts to GitHub Releases and GitHub Container Registry (GHCR) [scripts/publish-core-release.test.py:119]().

For details, see [Distribution Artifacts and Release Pipeline](#7.3).

### OAC Distribution Artifacts

```mermaid
graph TD
    subgraph "Source Code (Git Commit)"
        A[Repository Root]
    end

    subgraph "Build Process (make build-core-distribution)"
        A --> B(scripts/prepare-release-runtimes.sh)
        B --> C(scripts/build-core-distribution.sh)
        C -- "Generates" --> D(Control Archive)
        C -- "Generates" --> E(Offline Archive - Optional)
        C -- "Generates" --> F(Native Installers)
        C -- "Generates" --> G(Harness Runtime Images)
        C -- "Records metadata" --> H(core-distribution-manifest.py)
    end

    subgraph "Release Process (publish-core-release.py)"
        D --> I(GitHub Releases)
        E --> I
        F --> I
        G --> J(GHCR - GitHub Container Registry)
        I -- "Uploads" --> K(install.sh, install.ps1)
        I -- "Uploads" --> L(oac-native-installer-*.tar.gz)
        J -- "Publishes" --> M(oac-core, oac-web, oac-runtime, oac-ingress)
    end

    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#eee,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#ffb,stroke:#333,stroke-width:2px
    style L fill:#ffb,stroke:#333,stroke-width:2px
    style M fill:#ffb,stroke:#333,stroke-width:2px
```
Sources: [docs/maintainers.md:9-12,40,44,49-51,60-99](), [scripts/build-core-distribution.sh:1-290](), [scripts/publish-core-release.test.py:119]()

## CI Workflows and Checks

OpenAgentCore employs a robust Continuous Integration (CI) system to ensure code quality and proper functioning across various components. The `Makefile` [Makefile:1-219]() defines numerous targets for building, testing, and checking different parts of the codebase.

The `scripts/ci_plan.py` script [scripts/ci_plan.py:1-240]() is crucial for optimizing CI workflows. It analyzes changed files in a pull request or commit and determines which specific jobs (`hygiene`, `distribution`, `backend`, `harness`, `web`, `api`, `native`, `lint`, etc.) need to be executed [scripts/ci_plan.py:10-11,55-89](). This intelligent job selection prevents unnecessary runs and speeds up the feedback loop.

GitHub Actions workflows, such as `check.yml` [.github/workflows/check.yml:1-378]() and `release.yml` [.github/workflows/release.yml:1-169](), orchestrate these checks. The `check.yml` workflow runs various tests, including backend tests (with sharding for integration tests [.github/workflows/check.yml:65-70]()), distribution checks, and web acceptance tests. The `release.yml` workflow is responsible for building and publishing release artifacts, including native installers and Docker images.

For details, see [CI Workflows and Checks](#7.4).

### CI Job Selection Workflow

```mermaid
graph TD
    A[Git Push / Pull Request] --> B(scripts/ci_plan.py)
    B -- "Analyzes changed files" --> C{Determine Affected Jobs}

    subgraph "CI Jobs"
        J1[hygiene]
        J2[distribution]
        J3[compose]
        J4[backend]
        J5[harness]
        J6[example]
        J7[web]
        J8[web-acceptance]
        J9[website]
        J10[api]
        J11[native]
        J12[lint]
    end

    C -- "Selects" --> J1
    C -- "Selects" --> J2
    C -- "Selects" --> J3
    C -- "Selects" --> J4
    C -- "Selects" --> J5
    C -- "Selects" --> J6
    C -- "Selects" --> J7
    C -- "Selects" --> J8
    C -- "Selects" --> J9
    C -- "Selects" --> J10
    C -- "Selects" --> J11
    C -- "Selects" --> J12

    J1 -- "make check-names" --> D(Code Quality)
    J2 -- "make build-core-distribution" --> E(Distribution Artifacts)
    J3 -- "scripts/compose-smoke.py" --> F(Compose Deployment)
    J4 -- "make check-core" --> G(Core Service Tests)
    J5 -- "make check-claude-sdk" --> H(Harness Tests)
    J7 -- "make check-web" --> I(Web Console Tests)
    J11 -- "scripts/build-native-installer.mjs" --> K(Native Installers)

    style A fill:#eee,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:2px
    style C fill:#eee,stroke:#333,stroke-width:2px
    style J1 fill:#f9f,stroke:#333,stroke-width:2px
    style J2 fill:#f9f,stroke:#333,stroke-width:2px
    style J3 fill:#f9f,stroke:#333,stroke-width:2px
    style J4 fill:#f9f,stroke:#333,stroke-width:2px
    style J5 fill:#f9f,stroke:#333,stroke-width:2px
    style J6 fill:#f9f,stroke:#333,stroke-width:2px
    style J7 fill:#f9f,stroke:#333,stroke-width:2px
    style J8 fill:#f9f,stroke:#333,stroke-width:2px
    style J9 fill:#f9f,stroke:#333,stroke-width:2px
    style J10 fill:#f9f,stroke:#333,stroke-width:2px
    style J11 fill:#f9f,stroke:#333,stroke-width:2px
    style J12 fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [scripts/ci_plan.py:10-11,55-89](), [Makefile:1-219](), [.github/workflows/check.yml:1-378]()

---

# Page: Installation and Compose Topology

# Installation and Compose Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/README.md](deploy/README.md)
- [deploy/compose/compose.yaml](deploy/compose/compose.yaml)
- [deploy/compose/test_compose.py](deploy/compose/test_compose.py)
- [deploy/distribution/Ingress.Dockerfile](deploy/distribution/Ingress.Dockerfile)
- [deploy/install-source.py](deploy/install-source.py)
- [deploy/test_install_source.py](deploy/test_install_source.py)
- [docs/getting-started/install-options.md](docs/getting-started/install-options.md)
- [docs/zh/getting-started/install-options.md](docs/zh/getting-started/install-options.md)
- [scripts/compose-smoke.py](scripts/compose-smoke.py)
- [scripts/publish-core-release.py](scripts/publish-core-release.py)
- [scripts/publish-core-release.test.py](scripts/publish-core-release.test.py)
- [scripts/render-compose.py](scripts/render-compose.py)
- [services/core/cmd/oac/init.go](services/core/cmd/oac/init.go)
- [services/core/cmd/oac/init_test.go](services/core/cmd/oac/init_test.go)
- [services/core/cmd/oac/main.go](services/core/cmd/oac/main.go)

</details>



This page details the installation process for OpenAgentCore (OAC), focusing on the `install.sh` and `install.ps1` scripts, the `oac` command-line interface (CLI), and the Docker Compose topology defined in `compose.yaml`. It covers the various services, secret management, ingress configuration, and considerations for source installations.

## Installation Scripts: `install.sh` and `install.ps1`

The primary method for installing OpenAgentCore is through platform-specific installation scripts: `install.sh` for Unix-like systems (Linux, macOS) and `install.ps1` for Windows. These scripts automate the download and setup of the OAC binaries and Docker Compose configuration.

The scripts perform the following key actions:
1.  **Select Release Binary**: They identify and download the appropriate native `oac` release binary for the host system [deploy/README.md:13-13]().
2.  **Checksum Verification**: The downloaded binary's checksum is verified to ensure integrity [docs/getting-started/install-options.md:14-15]().
3.  **Invoke `oac install`**: The native `oac` command is then invoked with the `install` subcommand to manage the installation lifecycle [deploy/README.md:13-13](). This Go command handles Docker validation, configuration, image pulling, data volume initialization, and starting Compose services.

### Installation Options
Options can be passed directly to the installation scripts. For example, to set the public URL:
```sh
./install.sh --public-url https://core.example
```
On Windows, the syntax is similar:
```powershell
& ./install.ps1 --public-url https://core.example
```
The `--version TAG` option allows selecting a specific published release; otherwise, the latest stable release is used [docs/getting-started/install-options.md:14-15]().

### Process Settings
Certain flags passed during installation are written to the `.env` file and become persistent process settings. These include:
| Flag             | `.env` variable    |
| :--------------- | :----------------- |
| `--public-url`   | `OAC_PUBLIC_URL`   |
| `--host`         | `OAC_HOST`         |
| `--web-port`     | `OAC_WEB_PORT`     |
[docs/getting-started/install-options.md:50-55]()

After installation, these settings can be modified by editing the `.env` file and running `oac apply` [docs/getting-started/install-options.md:48-48]().

### Installation Actions
The `--install-dir DIR` option specifies the absolute directory for the installation, defaulting to `~/.oac/core` [docs/getting-started/install-options.md:63-63](). Multiple OAC installations can coexist on a single machine by using distinct installation directories and ports [docs/getting-started/install-options.md:65-67]().

Sources:
- [docs/getting-started/install-options.md:7-15]()
- [docs/getting-started/install-options.md:48-55]()
- [docs/getting-started/install-options.md:63-67]()
- [deploy/README.md:13-13]()

## The `oac` CLI

The `oac` command-line interface is a Go binary that manages the OpenAgentCore installation. It provides several subcommands for installation, configuration, and key management.

### `oac` Subcommands
-   **`install`**: Initiates the installation process, validating Docker, preparing the environment, pulling images, and starting Compose services [services/core/cmd/oac/main.go:52-52]().
-   **`apply`**: Applies configuration changes by checking Core configuration and recreating services [services/core/cmd/oac/main.go:66-66](). This is typically run after modifying the `.env` file.
-   **`core-key`**: Displays the Core key [services/core/cmd/oac/main.go:68-68](). With the `--show` argument, it executes `oac-web core-key` within the `web` container to retrieve the key [services/core/cmd/oac/main.go:129-129]().
-   **`rotate-core-key`**: Rotates the Core key. This operation runs within the `init` container to ensure correct file ownership and then restarts the `core` and `web` services [services/core/cmd/oac/main.go:70-75]().
-   **`init`**: This command is executed by the `init` service within the Docker Compose setup for one-time initialization tasks [services/core/cmd/oac/main.go:55-55]().

### Installation Lifecycle and Locking
The `oac` CLI manages the installation lifecycle, including staging directories (`<install-dir>.staging`) and a persistent lock directory (`<install-dir>.lock`) to prevent concurrent operations [deploy/README.md:15-16](). The `withLock` function [services/core/cmd/oac/main.go:94-113]() ensures that only one mutating operation can run at a time.

### Core Key Management
The `core-key` is a critical secret for OAC. It is generated during initialization [services/core/cmd/oac/main.go:134-140]() and stored in the Docker volume. The `rotateVolumeKey` function [services/core/cmd/oac/main.go:143-152]() handles generating a new key and updating its digest. The `syncCoreKeyDigest` function [services/core/cmd/oac/main.go:154-169]() ensures the digest of the Core key is consistent.

#### `oac` CLI Command Flow
```mermaid
graph TD
    A[User executes oac command] --> B{Command?};
    B -- "install" --> C[installCommand];
    B -- "init" --> D[initCommand];
    B -- "apply" --> E[withLock(root, apply)];
    B -- "core-key" --> F[coreKeyCommand];
    B -- "rotate-core-key" --> G[withLock(root, rotateCoreKey)];

    C --> C1[Validate Docker];
    C1 --> C2[Prepare .env];
    C2 --> C3[Pull images];
    C3 --> C4[Initialize data volume];
    C4 --> C5[Start Compose];

    D --> D1[Verify OAC_REVISION];
    D1 --> D2[Initialize data directories];
    D2 --> D3[Acquire lock];
    D3 --> D4[Verify existing installation or empty data];
    D4 --> D5[Generate secrets (database password, core key)];
    D5 --> D6[Copy node payload];
    D6 --> D7[Write installation receipt];

    E --> E1[oac-core check-config];
    E1 --> E2[docker compose up -d --wait];

    F --> F1{Args?};
    F1 -- "None" --> F2[Print Docker volume path];
    F1 -- "--show" --> F3[docker exec web oac-web core-key];

    G --> G1[docker run init oac rotate-volume-key];
    G1 --> G2[docker restart core web];
```
Sources:
- [services/core/cmd/oac/main.go:52-52]()
- [services/core/cmd/oac/main.go:55-55]()
- [services/core/cmd/oac/main.go:66-66]()
- [services/core/cmd/oac/main.go:68-68]()
- [services/core/cmd/oac/main.go:70-75]()
- [services/core/cmd/oac/main.go:94-113]()
- [services/core/cmd/oac/main.go:129-129]()
- [services/core/cmd/oac/main.go:134-140]()
- [services/core/cmd/oac/main.go:143-152]()
- [services/core/cmd/oac/main.go:154-169]()
- [deploy/README.md:15-16]()

## Docker Compose Topology (`compose.yaml`)

The `compose.yaml` file defines the multi-service Docker Compose application for OpenAgentCore. It orchestrates several services, including `init`, `database`, `core`, and `web`. The template is filled with specific image references and revisions during the release process by `render-compose.py` [scripts/render-compose.py:16-35]().

### Services

#### 1. `init` Service
-   **Purpose**: Performs one-time initialization tasks, such as generating random secrets and preparing the node installer metadata [docs/getting-started/install-options.md:17-17]().
-   **Image**: Uses the `ingress` image, which contains the `oac` binary and node payload [deploy/compose/compose.yaml:4-4]().
-   **Command**: Executes `/usr/local/bin/oac init` [deploy/compose/compose.yaml:10-10]().
-   **Restart Policy**: `no`, as it's a one-time task [deploy/compose/compose.yaml:8-8]().
-   **Volumes**: Mounts the `data` volume to `/data` for persistent storage of secrets and node payload [deploy/compose/compose.yaml:14-17]().
-   **Implementation Details**: The `initCommand` function [services/core/cmd/oac/init.go:35-50]() in the `oac` binary handles the logic, including verifying the `OAC_REVISION` [services/core/cmd/oac/init.go:37-45]() and copying release members like `manifest.json`, `SHA256SUMS`, `node-install.pyz`, and `runtime/seccomp.json` from `/opt/oac/node-payload` to the persistent `/data` volume [services/core/cmd/oac/init.go:48-49](). It also generates the database password and Core key.

#### 2. `database` Service
-   **Purpose**: Provides the PostgreSQL database for OpenAgentCore.
-   **Image**: `postgres:16-alpine` [deploy/compose/compose.yaml:20-20]().
-   **Dependencies**: Depends on `init` completing successfully [deploy/compose/compose.yaml:23-23]().
-   **Environment**: Sets `POSTGRES_USER`, `POSTGRES_DB`, and `POSTGRES_PASSWORD_FILE` [deploy/compose/compose.yaml:25-27](). The password file is mounted from the `data` volume.
-   **Volumes**: Mounts the PostgreSQL data to `data/database` and the database password to `data/secrets/database` [deploy/compose/compose.yaml:30-36]().
-   **Healthcheck**: Uses `pg_isready` to check database readiness [deploy/compose/compose.yaml:39-39]().

#### 3. `core` Service
-   **Purpose**: Runs the OpenAgentCore orchestration daemon.
-   **Image**: Pinned to a specific `OAC_IMAGE_CORE` reference [deploy/compose/compose.yaml:45-45]().
-   **Dependencies**: Depends on `database` being healthy [deploy/compose/compose.yaml:52-52]().
-   **Environment**: Configured with `OAC_PUBLIC_URL`, database connection details (`OAC_DATABASE_URL`, `OAC_DATABASE_PASSWORD_FILE`), and paths to secrets (`OAC_INSTALLATION_ID_FILE`, `OAC_CREDENTIAL_KEY_FILE`, `OAC_CORE_KEY_DIGESTS_FILE`) [deploy/compose/compose.yaml:55-69]().
-   **Volumes**: Mounts secrets from `data/secrets/core` and `data/secrets/database`, and state from `data/state` [deploy/compose/compose.yaml:71-84]().
-   **Security**: Runs as a non-root user (`65532:65532`) and with `no-new-privileges` [deploy/compose/compose.yaml:47-51]().

#### 4. `web` Service
-   **Purpose**: Serves the web console and acts as a reverse proxy, forwarding `/v1` and `/api/v1` to the `core` service [deploy/README.md:19-19]().
-   **Image**: Pinned to a specific `OAC_IMAGE_WEB` reference [deploy/compose/compose.yaml:92-92]().
-   **Ports**: Publishes port `8080` (configurable via `OAC_WEB_PORT`) on the host, binding to `OAC_HOST` (default `127.0.0.1`) [deploy/compose/compose.yaml:88-91]().
-   **Dependencies**: Depends on `init` completing successfully [deploy/compose/compose.yaml:98-98]().
-   **Environment**: Configured with `OAC_PUBLIC_URL`, `OAC_WEB_CORE_KEY_FILE`, and `OAC_WEB_NODE_PAYLOAD_DIR` [deploy/compose/compose.yaml:100-105]().
-   **Volumes**: Mounts the Core key from `data/secrets/web` and node payload from `data/node-payload` [deploy/compose/compose.yaml:108-116]().
-   **Healthcheck**: Uses `oac-web healthcheck` [deploy/compose/compose.yaml:118-118]().

### Secrets Management

Secrets like the database password and Core key are generated by the `init` service and stored in the named Docker `data` volume, specifically under `data/secrets/database` and `data/secrets/web` [deploy/compose/compose.yaml:34-36](). These are then mounted as read-only volumes into the respective services [deploy/compose/compose.yaml:71-80](), [deploy/compose/compose.yaml:108-111]().

### Ingress and Public URL

The `web` service is the only publicly exposed service, typically on port `8080` [deploy/README.md:19-19](). It handles routing for the web console and proxies API requests to the `core` service.

-   **`OAC_PUBLIC_URL`**: This environment variable is crucial. It defines the public HTTPS origin that applications, nodes, and executors use to connect to OAC [docs/getting-started/install-options.md:75-75](). If OAC is deployed behind a reverse proxy, `OAC_PUBLIC_URL` must be set to the proxy's HTTPS origin [docs/getting-started/install-options.md:75-75]().
-   **Reverse Proxy Requirements**: A reverse proxy must:
    -   Preserve the `Host` header.
    -   Pass WebSocket upgrade requests (especially on `/api/v1`).
    -   Not buffer or timeout streams, as `/v1` streams session events.
    -   Accept large file uploads (up to 512 MiB).
    [docs/zh/getting-started/install-options.md:92-98]()

#### Docker Compose Service Topology
```mermaid
graph TD
    subgraph "Host Machine"
        A[User/Client] -- "HTTP/HTTPS" --> B(Reverse Proxy / Ingress)
        B -- "HTTP/HTTPS (8080)" --> WebService[Web Service]
        C[oac CLI] -- "docker compose commands" --> DockerDaemon(Docker Daemon)
    end

    subgraph "Docker Compose Project"
        DockerDaemon --> InitService(init)
        InitService -- "Generates secrets, node payload" --> DataVolume(data volume)
        InitService -- "Condition: service_completed_successfully" --> DatabaseService(database)

        DatabaseService -- "PostgreSQL (5432)" --> CoreService(core)
        DatabaseService -- "Condition: service_healthy" --> CoreService

        CoreService(core) -- "Internal API" --> WebService(web)

        WebService -- "Serves Console, Proxies API" --> CoreService
        WebService -- "Reads core.key" --> DataVolume
        CoreService -- "Reads secrets, state" --> DataVolume
        DatabaseService -- "Stores DB data" --> DataVolume
    end

    style WebService fill:#f9f,stroke:#333,stroke-width:2px
    style CoreService fill:#bbf,stroke:#333,stroke-width:2px
    style DatabaseService fill:#bfb,stroke:#333,stroke-width:2px
    style InitService fill:#ffb,stroke:#333,stroke-width:2px
    style DataVolume fill:#eee,stroke:#333,stroke-width:2px
```
Sources:
- [deploy/compose/compose.yaml:4-4]()
- [deploy/compose/compose.yaml:8-8]()
- [deploy/compose/compose.yaml:10-10]()
- [deploy/compose/compose.yaml:14-17]()
- [deploy/compose/compose.yaml:20-20]()
- [deploy/compose/compose.yaml:23-23]()
- [deploy/compose/compose.yaml:25-27]()
- [deploy/compose/compose.yaml:30-36]()
- [deploy/compose/compose.yaml:39-39]()
- [deploy/compose/compose.yaml:45-45]()
- [deploy/compose/compose.yaml:47-51]()
- [deploy/compose/compose.yaml:52-52]()
- [deploy/compose/compose.yaml:55-69]()
- [deploy/compose/compose.yaml:71-80]()
- [deploy/compose/compose.yaml:88-91]()
- [deploy/compose/compose.yaml:92-92]()
- [deploy/compose/compose.yaml:98-98]()
- [deploy/compose/compose.yaml:100-105]()
- [deploy/compose/compose.yaml:108-111]()
- [deploy/compose/compose.yaml:118-118]()
- [docs/getting-started/install-options.md:17-17]()
- [docs/getting-started/install-options.md:75-75]()
- [docs/zh/getting-started/install-options.md:92-98]()
- [deploy/README.md:19-19]()
- [scripts/render-compose.py:16-35]()
- [services/core/cmd/oac/init.go:37-45]()
- [services/core/cmd/oac/init.go:48-49]()
- [services/core/cmd/oac/init.go:35-50]()

## Source Installations

While the primary installation method uses pre-built releases, OpenAgentCore also supports installation from source. This is typically done for development or specific deployment scenarios.

The `install-source.py` script [deploy/install-source.py]() is used for offline source-bundle installations. This process involves building images from the local checkout rather than pulling them from a registry. The `compose-smoke.py` script [scripts/compose-smoke.py:1-7]() provides an example of exercising a Compose installation with images built from a local checkout, where Web serves a placeholder page instead of the full console build [scripts/compose-smoke.py:4-5]().

The `render-compose.py` script [scripts/render-compose.py:1-5]() is responsible for filling the `compose.yaml` template with specific image references and the source revision. This ensures that the Compose file correctly points to the locally built images or specific release artifacts.

Sources:
- [deploy/install-source.py]()
- [scripts/compose-smoke.py:1-7]()
- [scripts/compose-smoke.py:4-5]()
- [scripts/render-compose.py:1-5]()

---

# Page: Configuration Reference and Operations

# Configuration Reference and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [deploy/install.sh](deploy/install.sh)
- [deploy/test_install.py](deploy/test_install.py)
- [docs/configuration.md](docs/configuration.md)
- [docs/getting-started/install.md](docs/getting-started/install.md)
- [docs/getting-started/operations.md](docs/getting-started/operations.md)
- [docs/zh/configuration.md](docs/zh/configuration.md)
- [docs/zh/getting-started/install.md](docs/zh/getting-started/install.md)
- [docs/zh/getting-started/operations.md](docs/zh/getting-started/operations.md)
- [example/parsar/LICENSE](example/parsar/LICENSE)
- [scripts/check-names.py](scripts/check-names.py)
- [scripts/check-names.test.py](scripts/check-names.test.py)

</details>



This page details the configuration settings and operational procedures for an OpenAgentCore (OAC) installation. It covers how settings are managed, from process-level environment variables to runtime configurations stored in the database, as well as critical operations like Core key management, backups, and upgrades.

## Configuration Categories

OAC settings are categorized by their storage location and how they are managed:

| Category | Examples | Home | Change it with | Takes effect |
|---|---|---|---|---|
| [Process settings](#process-settings) | Public URL, ports, logging, harnesses, execution concurrency, audit retention, OAuth origins, Runtime history | `.env` in the installation directory (default `~/.oac/core`) | Edit `.env`, then run `oac apply` | `oac apply` recreates the services that read the changed settings |
| [Secrets](#secrets) | Database password, credential encryption key, installation ID, Core key and its digest | `secrets/` in the Compose data volume | Initialization generates them once; `oac rotate-core-key` replaces the Core key and its digest | `oac rotate-core-key` restarts Core and Web |
| [Runtime settings](#runtime-settings) | Sandbox backend and size, nodes, Projects and keys, default models, executor credentials | Core's PostgreSQL database | Web, or the Core API (`/core/v1`) with the Core key | Saved without a Core restart; nodes prepare Runtime changes asynchronously |

The Web console's **Settings** section provides a unified interface for platform configuration, organized into **Sandbox and scheduling**, **Workspace storage**, **Models and credentials**, and **Service and deployment** groups. Process settings are read-only in the Web UI, while Project, API keys, and Session executor credentials are managed on their respective resource pages [docs/configuration.md:13-15]().

Sources:
- [docs/configuration.md:5-15]()

## Process Settings

Process settings are defined in the `.env` file located in the installation directory (default `~/.oac/core`). These settings are typically configured during installation via installer flags [docs/configuration.md:17-17]().

To modify a process setting, edit the `.env` file and then apply the changes using the `oac apply` command:
```sh
~/.oac/core/oac apply
```
[docs/configuration.md:19-21]()

### How `oac apply` Works

The `oac apply` command orchestrates the update of services based on changes in the `.env` file:
1. It first runs `oac-core check-config` to validate the `.env` file. If any value is invalid, no changes are applied [docs/configuration.md:25-26]().
2. If the configuration is valid, it executes `docker compose up -d --wait`. Docker Compose intelligently recreates only the services whose configuration has changed [docs/configuration.md:27-28]().

You can check the status of services using `docker compose ps` [docs/configuration.md:29-29]().

Sources:
- [docs/configuration.md:17-29]()

### Changing the Public URL

The `OAC_PUBLIC_URL` variable is crucial as it defines the origin that applications, nodes, sandboxes, and self-hosted executors use to communicate with Core. Core derives the daemon WebSocket URL, self-hosted `remote_url`, and sandbox connection addresses from this setting. It must be an HTTP or HTTPS origin [docs/configuration.md:31-32]().

To change the public URL:
1. Point your reverse proxy to the new address first.
2. Edit `OAC_PUBLIC_URL` in the `.env` file.
3. Run `oac apply` [docs/configuration.md:34-34]().

After changing the public URL:
- Nodes configured with the old address will no longer receive new sandboxes and must be re-added [docs/configuration.md:35-35]().
- Existing sandboxes and executors will only continue to function if the old address still routes to Core [docs/configuration.md:36-36]().
- Self-hosted executors require a restart with the new `remote_url`, and new self-hosted Sessions must be created and reconnected [docs/configuration.md:37-38]().

Sources:
- [docs/configuration.md:31-38]()

### Process Settings Reference

The following table lists key process settings configurable via the `.env` file:

| Variable | Default | Meaning |
|---|---|---|
| `OAC_PUBLIC_URL` | Required; `compose.yaml` sets `http://localhost:8080` | Origin applications, nodes, sandboxes and self-hosted executors use. |
| `OAC_HOST` | `127.0.0.1` | Web bind address published by `compose.yaml`. Installer sets `0.0.0.0` |
| `OAC_WEB_PORT` | `8080` | Host port of Web |
| `OAC_LOG_LEVEL` | `info` | `debug`, `info`, `warn` or `error` |
| `OAC_LOG_FORMAT` | `auto` | `auto`, `text` or `json` |
| `OAC_LOG_ADD_SOURCE` | unset | `1` adds source locations |
| `OAC_EXECUTION_CONCURRENCY` | `4` | Concurrent execution work, from 1 to 1024 |
| `OAC_DEFAULT_HARNESS` | `codex` | Harness used when a request does not name one |
| `OAC_HARNESSES` | Every registered Harness | Comma-separated Harnesses to enable besides the default one. Unknown names stop startup |
| `OAC_WRITE_AUDIT_RETENTION` | `2160h` | Minimum `1h` |
| `OAC_OAUTH_TRUSTED_ORIGINS` | unset | Comma-separated HTTPS origins |
| `OAC_HISTORY_SETTINGS_FILE` | unset | Optional [Runtime history file](#runtime-history-file). Sensitive; Core reports only whether it is configured |

An unset or empty value will select the default. Core reads all process settings and any files they reference at startup. The `GET /core/v1/installation` endpoint reports the loaded settings. `oac-core check-config` performs validation without starting Core. Sensitive settings only report their configured status, not their values [docs/configuration.md:59-59]().

Sources:
- [docs/configuration.md:45-59]()

### Runtime History File

The `OAC_HISTORY_SETTINGS_FILE` variable points to a JSON file that configures retained history and optional OTLP export for runtime observability [docs/configuration.md:63-63](). If this file is not set, Core stores history in its database with default settings.

For Compose installations, the file should be placed in the data volume's `secrets/core/` directory, owned by UID 65532 with mode `0600`. The `OAC_HISTORY_SETTINGS_FILE` should then be set to `/run/oac/<file name>`, as Core mounts this directory read-only at `/run/oac` [docs/configuration.md:67-67](). Headers for export credentials are not exposed in `oac` output or installation reports.

| Field | Default | Meaning |
|---|---|---|
| `sample_interval_seconds` | `30` | Periodic sampling interval, from 5 to 300 |
| `queue_capacity` | `256` | Records each exporter queues, at most 4096 |
| `timeout_seconds` | `2` | Export and history query timeout, at most 30 |
| `endpoint` | unset | Absolute OTLP/HTTP metrics URL, such as `https://collector.example/v1/metrics`. Unset, Core exports nothing and the other export fields must be unset |
| `transport` | unset | `otlp_http`; required with `endpoint` |
| `insecure` | `false` | `true` is required for an `http` endpoint and rejected for `https` |
| `headers` | none | Request headers for the endpoint. `Host`, `Content-Length`, `Content-Type` and `Content-Encoding` are reserved |

Sources:
- [docs/configuration.md:63-74]()

### Runtime Resource Directories

The Runtime resolves its resource directories before discovering Harness adapters. The `<RuntimeHome>` is determined by `OAC_RUNTIME_HOME`. `OAC_RUNTIME_STATE_DIRECTORY` defaults only when unset; an empty, relative, or noncanonical explicit value is rejected [docs/configuration.md:77-78]().

| Runtime process setting | Default | Packaged Linux images |
|---|---|---|
| `OAC_RUNTIME_INITIALIZATION_DIRECTORY` | `<RuntimeHome>/initialization` | `/environment/initialization` |
| `OAC_RUNTIME_PACKAGE_DIRECTORY` | `<RuntimeHome>/packages` | `/environment/packages` |
| `OAC_RUNTIME_STATE_DIRECTORY` | `<RuntimeHome>` | `/environment/runtime-state` |

The state directory holds retained native Harness history and records of capability installation completion, separate from the declared workspace directory. Placing state on a separate filesystem allows for its preservation when compute resources are replaced [docs/zh/configuration.md:89-91]().

Sources:
- [docs/configuration.md:77-84]()
- [docs/zh/configuration.md:89-91]()

## Secrets

Secrets are sensitive configuration items generated during installation and stored in the `secrets/` directory within the Compose data volume. These include the database password, credential encryption key, installation ID, and the Core key along with its digest [docs/configuration.md:10-10]().

### Core Key

Each OAC installation has a single administrator credential known as the Core key. The installer generates this key with an `oac_admin_` prefix followed by 64 random lowercase hexadecimal characters, stored in `secrets/web/core.key` [docs/getting-started/operations.md:69-70]().

The Core key is used for:
- Signing into the Web console. The browser receives an HttpOnly session cookie, not the key itself [docs/getting-started/operations.md:72-72]().
- Authorizing Core API (`/core/v1`) requests via the `Authorization: Bearer <Core key>` header [docs/getting-started/operations.md:73-73]().
- It **never** authorizes Agents API (`/v1`) requests, which use Project API keys instead [docs/getting-started/operations.md:74-74]().

The Core key must be kept private, have at least 32 characters, and contain no whitespace. Web limits failed sign-in attempts [docs/getting-started/operations.md:76-78]().

#### Accessing the Core Key

To view the Core key, use the `oac core-key --show` command:
```sh
~/.oac/core/oac core-key --show
```
[docs/getting-started/operations.md:70-70]()

#### Scripting the Core API

The Core API (`/core/v1`) is not exposed on a host port. To interact with it programmatically from the Core host, a helper script can be used to run `curl` within Core's network namespace, passing the Core key securely via stdin [docs/getting-started/operations.md:80-82]().

```sh
core() (  # core METHOD PATH [JSON body]
  cd ~/.oac/core
  ./oac core-key --show | sed 's/^/Authorization: Bearer /' |
    docker run -i --rm --network "container:$(docker compose ps -q core)" curlimages/curl \
      -fsS -X "$1" "http://127.0.0.1:8091/core/v1$2" -H @- -H 'Content-Type: application/json' ${3:+-d "$3"}
)
```
[docs/getting-started/operations.md:84-90]()

This helper allows for tasks such as:

| Task | Command |
|---|---|
| List Projects | `core GET /projects` |
| Create a Project | `core POST /projects '{"name": "billing-bot"}'` |
| Issue an API key (shown once, as `key`) | `core POST /projects/$PROJECT_ID/keys '{"name": "prod"}'` |
| Revoke a key | `core DELETE /projects/$PROJECT_ID/keys/$KEY_ID` |
| Archive a Project (revokes all keys) | `core POST /projects/$PROJECT_ID/archive` |
| See harnesses and their default models | `core GET /harnesses` |
| Set Codex's default model | `core PUT /harnesses/codex/model-configuration '{"model": "your-model-id", "model_provider": {"protocol": "responses", "base_url": "https://provider.example/v1", "api_key": "sk-..."}}'` |
| Installation facts, including the API base URL | `core GET /installation` |

Sources:
- [docs/getting-started/operations.md:69-101]()

#### Rotate the Core Key

The `oac rotate-core-key` command replaces the Core key and restarts Core and Web services [docs/getting-started/operations.md:106-107]().
```sh
~/.oac/core/oac rotate-core-key
```
[docs/getting-started/operations.md:108-109]()

This operation updates `secrets/web/core.key` and `secrets/core/core-key-digests.json`. The old key becomes invalid immediately after Core restarts, and all console sessions are terminated, requiring users to sign in again and update any scripts using the old key [docs/getting-started/operations.md:111-112]().

Sources:
- [docs/getting-started/operations.md:106-112]()

## Runtime Settings

Runtime settings are stored in Core's PostgreSQL database and are primarily managed through the Web console or the Core API (`/core/v1`) using the Core key [docs/configuration.md:11-11](). Changes to these settings do not require a Core restart, and nodes asynchronously prepare for Runtime changes [docs/configuration.md:11-11]().

| Setting | Web Location | Core API | Notes |
|---|---|---|---|
| Sandbox backend: Docker, microsandbox, or E2B | **Settings** → **Sandbox and scheduling**: setup wizard, then **Save configuration** | `/core/v1/sandbox/deployment` | Only one backend per installation, chosen after first login. Changing requires **Reset deployment**. |
| Sandbox size, Runtime distribution, E2B key and template build | **Settings** → **Sandbox and scheduling** → **Change resources** | `/core/v1/sandbox/deployment` | Web recommends provider-declared default sizes. Existing sandboxes retain their size/distribution. E2B keys are write-only and encrypted. |
| Nodes and their capacity | **Nodes**: **Add node**, **Edit node**, and removal | `/core/v1/sandbox/enrollment-tokens`, `/core/v1/sandbox/nodes` | See node capacity and node guide. |
| Idle suspension | **Settings** → **Sandbox and scheduling** → **Automatic suspension** → **Idle before suspension (seconds)** → **Save** | `PATCH /core/v1/sandbox/deployment` | Applies uniformly across the deployment. |
| Independent workspace storage and tenant capacity | **Settings → Workspace storage** | `/core/v1/workspace-storage` | See independent workspace storage; existing workspaces retain their configuration. |
| Projects and API keys | **Projects and keys**: **Create project**, **Rename**, **Issue key**, **Revoke**, **Archive** | `/core/v1/projects` | Keys are shown once; Core stores their digest. |
| Default model per Harness | **Settings** → **Models and credentials**: **Set** | `/core/v1/harnesses/{harness}/model-configuration` | See default models. |
| Executor credentials for self-hosted Sessions | **Session log**, then **Session** page: **Executor credentials** | `/core/v1/projects/{project_id}/environments/{environment_id}/executor-credentials` | See self-hosted executors. |

Sources:
- [docs/configuration.md:93-107]()

### Projects and API Keys

Projects and API keys are fundamental for managing access to the Agents API. They can be created and managed via the Web console's **Projects and keys** section or through the Core API [docs/getting-started/operations.md:114-114]().

To rotate an application key:
1. Issue a new key within the same Project.
2. Update the application to use the new key.
3. **Revoke** the old key [docs/getting-started/operations.md:117-122]().

Archiving a Project disables all its keys while preserving its assets [docs/getting-started/operations.md:124-124](). Core records which key performed each public resource write, with retention governed by `OAC_WRITE_AUDIT_RETENTION` [docs/getting-started/operations.md:126-126]().

Sources:
- [docs/getting-started/operations.md:114-126]()

## Operations

### The `oac` Command

The `oac` command-line tool (or `oac.exe` on Windows) is the native management command for each OAC installation. It requires Docker access but no root privileges [docs/getting-started/operations.md:7-9]().

| Command | What it does |
|---|---|
| `docker compose ps` | Shows the services. Run it in the installation directory |
| `docker compose start` | Starts the services |
| `docker compose stop` | Stops the services. Data, nodes and sandboxes are kept |
| `oac apply` | Runs `oac-core check-config`, then `docker compose up -d --wait`. A failed check changes no service |
| `oac core-key [--show]` | Identifies the key location in the data volume, or prints the key with `--show` |
| `oac rotate-core-key` | Replaces the Core key and restarts Core and Web |
| `docker compose down` | Removes the containers. Data is kept; to delete it, [uninstall](#uninstall) |

Sources:
- [docs/getting-started/operations.md:15-24]()

### Service Health

Various observations can be used to assess service health:

| Observation | What it establishes |
|---|---|
| `docker compose ps` | The database accepts its readiness check |
| Core `/healthz` | Core's process is alive |
| An authenticated API read | The caller's key works for that resource |
| Environment connection | The Runtime transport is connected |
| A finished Turn and its results | The task's recorded outcome |

Service health checks do not confirm the functionality of a harness or model. For execution status, use Session, Turn, Items, and Usage reads. For node connectivity and placement, refer to the Web console's **Nodes** page [docs/getting-started/operations.md:39-40]().

For local diagnosis, use the installation's Compose file:
```sh
docker compose -f "$HOME/.oac/core/compose.yaml" ps --all
docker compose -f "$HOME/.oac/core/compose.yaml" logs --tail 200 core
docker compose -f "$HOME/.oac/core/compose.yaml" logs --timestamps init
```
[docs/getting-started/operations.md:41-45]()

The `init` service exits after initialization, and its logs are detailed in the deployment documentation [docs/getting-started/operations.md:47-47]().

Sources:
- [docs/getting-started/operations.md:27-47]()

### Stop and Restart

For planned restarts, allow active work to settle before stopping services:
```sh
docker compose -f ~/.oac/core/compose.yaml stop
docker compose -f ~/.oac/core/compose.yaml start
```
[docs/getting-started/operations.md:60-63]()

Stopping Core does not stop nodes or sandboxes; their services, microVMs, and Docker containers continue to run. A Core restart does not transparently resume interrupted native tool calls. After reconnecting, query the same Session rather than creating a new one for uncertain work. Session event streams are live-only, so recovery relies on Session, Turn, and Items reads [docs/getting-started/operations.md:64-66]().

A Web restart, including those triggered by `oac apply`, will sign out all console users. Web sign-ins typically last 12 hours [docs/getting-started/operations.md:67-68]().

Sources:
- [docs/getting-started/operations.md:56-68]()

### Request Diagnosis

The **Monitor → Request log** in the Web console allows inspection of recent requests and correlation with Core's service logs using request IDs. The request log has limited in-memory retention and privacy considerations. For asynchronous Turns, the **Session log** provides execution results, as HTTP acceptance alone does not guarantee task success. For long-term retention, integrate with an existing log collector [docs/getting-started/operations.md:53-55]().

Sources:
- [docs/getting-started/operations.md:53-55]()

## Backups

A recoverable backup requires a consistent dataset taken during a period of stopped writes. This includes not only database dumps but also independent workspace storage and node compute states. Restoring from a backup should use the same OAC version [docs/zh/getting-started/operations.md:130-132]().

### Backup Contents

A comprehensive backup should include:
- **Docker volume `<project>_data`**: Contains `database/`, `secrets/`, and `state/`. This includes Projects, key digests, nodes, default models, encrypted credentials, and execution history. `secrets/core/credential.key` is critical for decrypting stored credentials and must be backed up with the database [docs/zh/getting-started/operations.md:133-135]().
- **Installation directory**: Includes `.env`, `compose.yaml`, Compose override files, and the management command [docs/zh/getting-started/operations.md:136-136]().
- **Independent workspace namespaces**: Each namespace used by current or retained objects, even if outside the installation volume. The entire root directory, including `.oac-storage-root`, object identities, staging, live data, trash, and deletion markers, must be backed up. File-level copies or `tar` will lose critical lifecycle evidence [docs/zh/getting-started/operations.md:137-139]().
- **Quota mode namespaces**: For XFS filesystems in quota mode, a block-level copy (storage or LVM snapshot, or image of a frozen/unmounted device) is required to preserve project IDs, quota limits, inode identities, filesystem UUIDs, and `oac-workspace-quota` logs. File-level copies are insufficient [docs/zh/getting-started/operations.md:140-142]().
- **Node state directories**: `/var/lib/oac-node/.oac/nodes/<installation-id>/` and their Provider storage (Docker volumes or microsandbox storage). This includes all compute resources and snapshots referenced by the database [docs/zh/getting-started/operations.md:143-143]().
- **Private `checkpoint_root`**: The entire contents, including `.oac-checkpoint-store`, archives, operation journals, lock files, and tombstones, must be backed up with the matching Core database. This is separate from native SDK stores and workspace namespaces [docs/zh/getting-started/operations.md:144-145]().

Sources:
- [docs/zh/getting-started/operations.md:130-145]()

### Establishing a Stopped Write Window

To ensure a consistent backup, a stopped write window is essential:
1. **Block new input**: Prevent new application input, live file access, and administrative changes at the installation entry point. Wait for active executions, initialization, file operations, and native cleanup to complete. Stop any other applications or host processes that write to the same filesystem [docs/zh/getting-started/operations.md:147-148]().
2. **Confirm write cessation**: Keep Core and nodes available to confirm that all owning writers have stopped and all Create, Kill, snapshot cleanup, and filesystem changes have settled. Node offline status or service stops are not sufficient proof. Suspension stops the source compute resource, but retained checkpoints must also be included in the backup [docs/zh/getting-started/operations.md:149-150]().
3. **Stop services**: Stop Core and Web, then node control services, to prevent new lifecycle operations. Re-verify native resources and maintain stopped writes until all backup components are complete. **Stopping Core or node services does not stop their sandboxes.** MicroVMs and other Provider-managed compute resources may continue independently [docs/zh/getting-started/operations.md:151-152]().
4. **Create snapshots/exports**: Use storage platform-supported processes to flush data to disk and create snapshots or exports of the stopped filesystems. For quota mode, use `xfs_freeze -f` or unmount the XFS filesystem during device replication. Export Core data volumes, installation directories, and required node states/Provider storage within the same window. PostgreSQL's `database/` files must be stopped before copying. Record version, backup time, manifest, and checksums, storing the backup off-site [docs/zh/getting-started/operations.md:153-154]().
5. **Restore services**: Only restore services after all replication is complete. Restore storage first, then start Core and nodes, and verify readiness before re-opening the entry point. Do not attempt to validate backups by replaying uncertain native operations [docs/zh/getting-started/operations.md:155-156]().

There is currently no single command for a complete and lossless maintenance drain process. Archiving and deployment resets alter Session lifecycle states but are not substitutes for backup pauses that maintain continuation capabilities. If any writers or changes remain unknown, the backup should be considered incomplete until the responsible parties are addressed [docs/zh/getting-started/operations.md:157-158]().

Sources:
- [docs/zh/getting-started/operations.md:147-158]()

## Upgrades

The upgrade process for OpenAgentCore involves installing a new release into a new directory. This approach ensures that existing configurations and data are preserved while allowing for a clean deployment of the new version.

### Upgrade Workflow

1. **Install New Release**: Download and run the installer script for the new version. Specify a new installation directory to avoid overwriting the existing installation.
   ```bash
   curl -fsSL https://github.com/MiniMax-AI/OpenAgentCore/releases/latest/download/install.sh | bash -s -- --install-dir "$HOME/.oac/core-v2"
   ```
   [docs/getting-started/install.md:58-61]()
   This command will create a new installation directory (e.g., `~/.oac/core-v2`) with its own `.env` file and `oac` command.

2. **Migrate Configuration**: Manually transfer relevant process settings from the old `.env` file to the new one.
   * **`OAC_PUBLIC_URL`**: This is a critical setting. If it changes, nodes on the old address will not get new sandboxes and must be re-added. Existing sandboxes and executors will only work if the old address still reaches Core. Self-hosted executors must restart with the new `remote_url` [docs/configuration.md:35-38]().
   * **`OAC_HOST`**, **`OAC_WEB_PORT`**, **`OAC_LOG_LEVEL`**, etc.

3. **Apply New Configuration**: After editing the new `.env` file, apply the changes:
   ```sh
   ~/.oac/core-v2/oac apply
   ```
   This will start the new Core and Web services with the updated configuration.

4. **Verify Functionality**: Thoroughly test the new installation to ensure all components are working as expected. This includes checking service health, API access, and sandbox functionality.

5. **Switch Traffic (if applicable)**: If you are using a reverse proxy, update its configuration to point to the new OAC Web instance.

6. **Decommission Old Installation**: Once the new installation is stable and fully operational, the old installation can be stopped and removed.

Sources:
- [docs/getting-started/install.md:58-61]()
- [docs/configuration.md:35-38]()

## Apply Workflow

The `oac apply` command is central to applying configuration changes. It ensures that changes made to the `.env` file are safely propagated to the running Docker Compose services.

### `oac apply` Workflow Diagram

```mermaid
graph TD
    A["User edits .env file"] --> B["oac apply command executed"]
    B --> C{"Run oac-core check-config"}
    C -- "Invalid configuration" --> D["Error: No changes applied"]
    C -- "Valid configuration" --> E["docker compose up -d --wait"]
    E --> F{"Docker Compose identifies changed services"}
    F --> G["Only changed services are recreated"]
    G --> H["Services are running with new configuration"]
    H --> I["User verifies services with docker compose ps"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
Title: "oac apply" Workflow
Sources:
- [docs/configuration.md:25-28]()
- [docs/configuration.md:29-29]()

### Core Key Rotation Workflow

The `oac rotate-core-key` command provides a secure way to update the administrator credential.

```mermaid
graph TD
    A["User executes oac rotate-core-key"] --> B["Command runs in init container"]
    B --> C["Generate new Core key"]
    C --> D["Update secrets/web/core.key"]
    D --> E["Update secrets/core/core-key-digests.json"]
    E --> F["Restart Core service"]
    F --> G["Restart Web service"]
    G --> H["Old Core key becomes invalid"]
    H --> I["All console sessions end"]
    I --> J["User must sign in again with new key"]
    J --> K["Scripts using old key must be updated"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
    style I fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
```
Title: "oac rotate-core-key" Workflow
Sources:
- [docs/getting-started/operations.md:106-112]()

---

# Page: Distribution Artifacts and Release Pipeline

# Distribution Artifacts and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/maintainers.md](docs/maintainers.md)
- [docs/zh/architecture.md](docs/zh/architecture.md)
- [docs/zh/concepts.md](docs/zh/concepts.md)
- [docs/zh/getting-started/index.md](docs/zh/getting-started/index.md)
- [docs/zh/maintainers.md](docs/zh/maintainers.md)
- [scripts/build-claude-runtime.sh](scripts/build-claude-runtime.sh)
- [scripts/build-codex-runtime.sh](scripts/build-codex-runtime.sh)
- [scripts/build-core-distribution.sh](scripts/build-core-distribution.sh)
- [scripts/build-mcode-harness.sh](scripts/build-mcode-harness.sh)
- [scripts/build-mcode-runtime.sh](scripts/build-mcode-runtime.sh)
- [scripts/build-native-installer-ci.mjs](scripts/build-native-installer-ci.mjs)
- [scripts/build-native-installer.mjs](scripts/build-native-installer.mjs)
- [scripts/build-native-installer.test.mjs](scripts/build-native-installer.test.mjs)
- [scripts/ci_plan.py](scripts/ci_plan.py)
- [scripts/ci_plan_test.py](scripts/ci_plan_test.py)
- [scripts/core-distribution-manifest.py](scripts/core-distribution-manifest.py)
- [scripts/core-distribution-manifest.test.py](scripts/core-distribution-manifest.test.py)
- [services/core/deploy/claude/Dockerfile](services/core/deploy/claude/Dockerfile)
- [services/core/deploy/codex/Dockerfile](services/core/deploy/codex/Dockerfile)
- [services/core/deploy/mcode/Dockerfile](services/core/deploy/mcode/Dockerfile)
- [services/core/deploy/runtime_profile.py](services/core/deploy/runtime_profile.py)
- [services/core/deploy/runtime_profile_test.py](services/core/deploy/runtime_profile_test.py)

</details>



This page details the process of building, packaging, and releasing OpenAgentCore. It covers the various distribution artifacts, the tools and scripts used in the release pipeline, and how these components are integrated to produce a coherent and verifiable release.

## Distribution Artifacts

A complete OpenAgentCore distribution consists of a matched set of release assets built from a single commit. These artifacts include:

*   **Control Archive**: Contains the installer scripts (`install.sh`, `install.ps1`), the `oac` command-line tool, and Docker images for Core, Web, Ingress, and PostgreSQL.
*   **Runtime Image**: A Docker image containing the execution daemon and all supported harness runtimes (Codex, Claude Code, MiniMax Code).
*   **Node Artifacts**: Files required for `oac-node` installations, such as `manifest.json`, `SHA256SUMS`, `node-install.pyz`, and `runtime/seccomp.json`.
*   **Native Installers**: Platform-specific installers for `oac-daemon` on Linux amd64, macOS arm64, and Windows amd64.
*   **Offline Archive (Optional)**: A comprehensive archive that includes all Runtime images and node execution artifacts, allowing for installations without external network access.

Core, Web, and Ingress images are published as verified Linux `amd64`/`arm64` indexes. The `arm64` control archive includes these three images, while Node, hosted Runtime, and offline payloads primarily use Linux `amd64`. Release builders utilize QEMU for ARM image steps [docs/maintainers.md:11]().

### `core-distribution-manifest.py`

The `scripts/core-distribution-manifest.py` script is central to managing and verifying distribution artifacts. It performs several key functions:

*   **Artifact Verification**: Ensures that all distribution inputs, such as image IDs and runtime hashes, are immutable and correctly formatted [scripts/core-distribution-manifest.py:74-78]().
*   **Image Identity Resolution**: Resolves Docker image IDs from build metadata, handling differences between classic and containerd Docker stores [scripts/core-distribution-manifest.py:82-105]().
*   **Bundled Documentation**: Manages the inclusion and linking of documentation files within the distribution, rewriting external links to point to the specific commit on GitHub [scripts/core-distribution-manifest.py:34-58]().
*   **Checksum Generation**: Calculates SHA-256 checksums for all included files to ensure integrity [scripts/core-distribution-manifest.py:65-71]().
*   **Node Payload Generation**: Prepares the `node-payload` for the Ingress image, containing only verified node metadata [scripts/core-distribution-manifest.py:121-129]().

The script defines `ARTIFACTS` [scripts/core-distribution-manifest.py:25-27]() which lists all node-related artifacts and the standalone daemon. It also specifies `BUNDLED_DOCS` [scripts/core-distribution-manifest.py:34-48]() and `BUNDLED_FILES` [scripts/core-distribution-manifest.py:50-57]() that are included in the distribution.

```mermaid
graph TD
    subgraph "Release Pipeline"
        A[Source Code] --> B(scripts/prepare-release-runtimes.sh)
        B --> C{Pinned Harness Inputs}
        C --> D(scripts/build-core-distribution.sh)
        D -- "Build Artifacts" --> E[Distribution Build Directory]
        E --> F(scripts/core-distribution-manifest.py)
        F -- "Manifest & Checksums" --> G[Control Archive]
        F -- "Manifest & Checksums" --> H[Offline Archive (Optional)]
        F -- "Manifest & Checksums" --> I[Runtime Images]
        F -- "Manifest & Checksums" --> J[Node Artifacts]
        F -- "Manifest & Checksums" --> K[Native Installers]
    end

    subgraph "scripts/core-distribution-manifest.py Functions"
        F -- "verify_image()" --> L[Docker Image Verification]
        F -- "built_image()" --> M[Image ID Resolution]
        F -- "image_identities()" --> N[Archive Identity Binding]
        F -- "sha256()" --> O[Checksum Calculation]
        F -- "docs()" --> P[Bundled Docs Management]
        F -- "node_payload()" --> Q[Node Payload Generation]
    end

    L & M & N & O & P & Q --> F

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: `core-distribution-manifest.py` in the Release Pipeline**

Sources:
* [scripts/core-distribution-manifest.py:25-27]()
* [scripts/core-distribution-manifest.py:34-58]()
* [scripts/core-distribution-manifest.py:65-71]()
* [scripts/core-distribution-manifest.py:74-78]()
* [scripts/core-distribution-manifest.py:82-105]()
* [scripts/core-distribution-manifest.py:121-129]()

## Control and Offline Archives

The distribution process generates two main types of archives:

*   **Control Archive**: This archive contains the essential components for installation and operation, including the `oac` CLI, installer scripts, and Docker images for Core, Web, and Ingress. It *does not* include Runtime images or node execution artifacts [docs/maintainers.md:44](). These are fetched by nodes as needed, following the [download contract](https://github.com/MiniMax-AI/OpenAgentCore/blob/main/deploy/node/README.md#download-contract).
*   **Offline Archive**: This optional archive (`CORE_DISTRIBUTION_OFFLINE=1`) includes all Runtime images and node execution artifacts, making it suitable for environments with restricted internet access [docs/maintainers.md:31]().

The `scripts/build-core-distribution.sh` script orchestrates the creation of these archives. It sets up the build environment, archives the source code, copies necessary files, and then uses `scripts/core-distribution-manifest.py` to generate the manifest and checksums [scripts/build-core-distribution.sh:94-110]().

## Native Installers

Self-hosted machines install `oac-daemon` using platform-specific native installers. These are built for Linux `amd64`, macOS `arm64`, and Windows `amd64` [docs/maintainers.md:50]().

The `native-check` GitHub Actions workflow (`.github/workflows/native.yml`) is responsible for building these installers using `scripts/build-native-installer.mjs`. This script pins Node.js and Harness versions [docs/maintainers.md:51](). Successful builds upload `oac-native-installer-<OS>-<ARCH>.tar.gz` artifacts.

For a local distribution, these artifacts are downloaded from a `native-check` run and then assembled into a catalog using `node scripts/build-native-catalog.mjs` [docs/maintainers.md:52-55](). This catalog, `native-installers/catalog.json`, records the commit, Runtime protocol version, and SHA-256 of each archive. The control archive and Core image only carry this catalog; the actual native installer archives are separate release assets [docs/maintainers.md:57-59]().

## Harness Runtime Images

The distribution includes Docker images for the various harness runtimes: Codex, Claude Code, and MiniMax Code. The `make build-core-distribution` command builds all of these [docs/maintainers.md:60]().

Individual build scripts are available for testing specific harness images:

*   **Codex Runtime Image**: Built using `scripts/build-codex-runtime.sh` [scripts/build-codex-runtime.sh:1](). It packages the `@openai/codex` npm package and `oac-daemon` into a Docker image [docs/maintainers.md:70-75]().
*   **Claude Code Runtime Image**: Built in two steps: `make build-claude-sdk-runtime` exports the adapter and pinned Claude Agent SDK, then `make build-claude-runtime` verifies it and adds the daemon [docs/maintainers.md:77-82]().
*   **MiniMax Code Runtime Image**: Built using `scripts/build-mcode-harness.sh` and `scripts/build-mcode-runtime.sh`. It uses a pinned revision of the MiniMax Code source and `@minimax-ai/code` npm package [docs/maintainers.md:87-95]().

The final Runtime image (`deploy/distribution/Runtime.Dockerfile`) combines these three harness images, taking the MiniMax Code image as a base and copying in Codex executables and Claude SDK packages [docs/maintainers.md:98-99]().

```mermaid
graph TD
    subgraph "Harness Runtime Image Build"
        A[Source Code] --> B(scripts/prepare-release-runtimes.sh)
        B --> C{Pinned Harness Inputs}

        subgraph "Codex"
            C --> D(CODEX_CLI_DIR)
            D --> E(scripts/build-codex-runtime.sh)
            E --> F[Codex Runtime Image]
        end

        subgraph "Claude Code"
            C --> G(packages/claude-sdk-adapter)
            G --> H(scripts/build-claude-sdk-runtime.sh)
            H --> I(scripts/build-claude-runtime.sh)
            I --> J[Claude Runtime Image]
        end

        subgraph "MiniMax Code"
            C --> K(packages/mcode-harness)
            K --> L(scripts/build-mcode-harness.sh)
            L --> M(scripts/build-mcode-runtime.sh)
            M --> N[MiniMax Code Runtime Image]
        end

        N -- "Base Image" --> O(deploy/distribution/Runtime.Dockerfile)
        F -- "Copy Executables" --> O
        J -- "Copy SDK Packages" --> O
        O --> P[Combined Runtime Image]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Harness Runtime Image Construction**

Sources:
* [docs/maintainers.md:60]()
* [docs/maintainers.md:70-75]()
* [docs/maintainers.md:77-82]()
* [docs/maintainers.md:87-95]()
* [docs/maintainers.md:98-99]()
* [scripts/build-codex-runtime.sh:1]()

## Release Pipeline (`publish-core-release.py` and GHCR)

The release pipeline is primarily managed by GitHub Actions workflows, specifically `.github/workflows/release.yml`. This workflow is triggered on `push` events to tags (e.g., `v1.2.3`) or manually via `workflow_dispatch` [file:.github/workflows/release.yml:1-19]().

The `build` job within this workflow performs the following steps:

1.  **Checkout Source**: Retrieves the specified commit [file:.github/workflows/release.yml:43-46]().
2.  **Pin Source Identity**: Determines the exact revision and release tag [file:.github/workflows/release.yml:48-61]().
3.  **Reserve Disk Space**: Cleans up pre-installed SDKs on the runner to ensure sufficient disk space for build artifacts [file:.github/workflows/release.yml:62-68]().
4.  **Setup Go and Node**: Configures the Go and Node.js environments, leveraging shared caches for dependencies [file:.github/workflows/release.yml:69-93]().
5.  **Install Build Prerequisites**: Installs necessary system packages like `build-essential`, `pkg-config`, `libssl-dev`, and `pigz` [file:.github/workflows/release.yml:94-97]().
6.  **Cache Pinned Release Downloads**: Caches external dependencies like `microsandbox` archives [file:.github/workflows/release.yml:98-105]().
7.  **Prepare Pinned Harnesses**: Runs `scripts/prepare-release-runtimes.sh` to set up the environment for building harness runtimes [file:.github/workflows/release.yml:106-109]().
8.  **Download Native Artifacts**: Downloads the native installer artifacts generated by the `native-check` workflow [file:.github/workflows/release.yml:110-114]().
9.  **Assemble Native Installation Catalog**: Uses `node scripts/build-native-catalog.mjs` to create the catalog for native installers [file:.github/workflows/release.yml:115-116]().
10. **Setup QEMU**: Configures QEMU for building ARM images [file:.github/workflows/release.yml:117-119]().
11. **Build Matched Artifacts**: Executes `scripts/build-core-distribution.sh` to build all distribution artifacts, including the control archive, offline archive (if enabled), Runtime images, and node artifacts [file:.github/workflows/release.yml:121-138]().
12. **Sign in to GHCR**: Authenticates with GitHub Container Registry (GHCR) using a `GITHUB_TOKEN` [file:.github/workflows/release.yml:141-148]().
13. **Publish Release**: The `publish-core-release.py` script (implicitly called by the `publish` step) handles the actual publishing of artifacts to a GitHub Release and pushing Docker images to GHCR. This step is conditional on the event type (push to tag for publishing, manual dispatch for draft) [file:.github/workflows/release.yml:149-157]().

The `scripts/ci_plan.py` script plays a role in determining which CI jobs run based on changed files, ensuring that only relevant checks and builds are executed for a given commit [scripts/ci_plan.py:1-10](). For release-related changes, it ensures that `distribution` and `native` jobs are selected [scripts/ci_plan_test.py:23-24]().

Sources:
* [docs/maintainers.md:11]()
* [docs/maintainers.md:31]()
* [docs/maintainers.md:44]()
* [docs/maintainers.md:50-59]()
* [scripts/ci_plan.py:1-10]()
* [scripts/ci_plan_test.py:23-24]()
* [scripts/build-core-distribution.sh:94-110]()
* [file:.github/workflows/release.yml:1-19]()
* [file:.github/workflows/release.yml:43-46]()
* [file:.github/workflows/release.yml:48-61]()
* [file:.github/workflows/release.yml:62-68]()
* [file:.github/workflows/release.yml:69-93]()
* [file:.github/workflows/release.yml:94-97]()
* [file:.github/workflows/release.yml:98-105]()
* [file:.github/workflows/release.yml:106-109]()
* [file:.github/workflows/release.yml:110-114]()
* [file:.github/workflows/release.yml:115-116]()
* [file:.github/workflows/release.yml:117-119]()
* [file:.github/workflows/release.yml:121-138]()
* [file:.github/workflows/release.yml:141-148]()
* [file:.github/workflows/release.yml:149-157]()

---

# Page: CI Workflows and Checks

# 7.4 CI Workflows and Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/e2b-provider/action.yml](.github/actions/e2b-provider/action.yml)
- [.github/actions/mcode-companion/action.yml](.github/actions/mcode-companion/action.yml)
- [.github/actions/node/action.yml](.github/actions/node/action.yml)
- [.github/workflows/actionlint.yml](.github/workflows/actionlint.yml)
- [.github/workflows/api-acceptance.yml](.github/workflows/api-acceptance.yml)
- [.github/workflows/cache-warm.yml](.github/workflows/cache-warm.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/ci-review.yml](.github/workflows/ci-review.yml)
- [.github/workflows/native.yml](.github/workflows/native.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [contracts/agents-api/openapi.go](contracts/agents-api/openapi.go)
- [docs/maintainers.md](docs/maintainers.md)
- [docs/zh/maintainers.md](docs/zh/maintainers.md)
- [scripts/build-core-distribution.sh](scripts/build-core-distribution.sh)
- [scripts/build-core.sh](scripts/build-core.sh)
- [scripts/build-e2b-provider.sh](scripts/build-e2b-provider.sh)
- [scripts/ci_metrics.py](scripts/ci_metrics.py)
- [scripts/ci_metrics_test.py](scripts/ci_metrics_test.py)
- [scripts/ci_plan.py](scripts/ci_plan.py)
- [scripts/ci_plan_test.py](scripts/ci_plan_test.py)
- [scripts/ci_review.py](scripts/ci_review.py)
- [scripts/ci_review_test.py](scripts/ci_review_test.py)
- [services/core/internal/api/contract_routes_test.go](services/core/internal/api/contract_routes_test.go)
- [services/core/internal/api/openapi_docs.go](services/core/internal/api/openapi_docs.go)
- [services/core/internal/api/openapi_docs_test.go](services/core/internal/api/openapi_docs_test.go)
- [services/core/internal/api/routing_test.go](services/core/internal/api/routing_test.go)
- [services/core/tools/e2b-provider/build.py](services/core/tools/e2b-provider/build.py)

</details>



This section details the Continuous Integration (CI) workflows, checking mechanisms, and job selection logic used in the OpenAgentCore repository. It covers the Makefile gates, the `ci_plan.py` script that maps code changes to CI jobs, the different CI workflows including `check.yml`, `release.yml`, `native.yml`, and `website.yml`, the `ci_review` pipeline for automated PR review, actionlint usage, and CI metrics collection.

---

## Purpose and Scope

OpenAgentCore employs a comprehensive, modular CI system to enforce code quality, maintain release consistency, and streamline build, test, and deployment activities. The CI workflows:

- Gate important source changes via Makefile targets and automation scripts.
- Select targeted jobs dynamically based on the changed files in a PR or push.
- Run specialized workflows for core, native builds, web frontend, distribution packaging, and documentation.
- Automate PR reviews with AI-powered code and docs analysis via the `ci_review` workflow.
- Validate GitHub Actions workflows using `actionlint`.
- Collect and report CI metrics for ongoing visibility.

This page covers the implementation and architecture of these CI workflows and helper tools, focusing on the internal logic, data flow, and key artifacts.

---

## 1. Makefile Gates

The central coordination point for sanity checks and validation is the Makefile in the repository root. It defines many targets commonly used by CI steps to verify code correctness and run tests.

### Key Targets

- `check`: Runs a comprehensive set of validations, including `check-ci`, `check-names`, `check-distribution`, database tests, Go tests, web frontend tests, and harness validation.
- `check-core`: Builds the core backend components and runs both package-level and integration tests, optionally sharded for parallelism.
- `check-web`: Installs dependencies and executes unit and acceptance tests for the React web console.
- `check-harness-catalog`: Generates and validates the harness catalog JSON artifact.

### Data Flow

When a CI job runs a check, it invokes targets like:

```bash
make check-core
make check-web
make check-names
```

These targets internally call Python and Go test suites, linting, and code generation tools as necessary. The Makefile also serves as a gate to ensure that tests run in a clean state and that generated files are up to date.

### Example snippet of `check` target dependencies

```makefile
check: check-ci check-harness-catalog check-names check-distribution check-database check-sqlc check-go check-microsandbox-provider check-core check-claude-sdk check-web check-example check-mcode-harness
	@printf 'OpenAgentCore checks passed.\n'
```

This shows how the `check` target aggregates various component-specific checks for a full validation pass.

Sources: [Makefile:1-147]()

---

## 2. Job Selection with `ci_plan.py`

The dynamic selection of CI jobs is controlled by `scripts/ci_plan.py`. This Python script analyzes the set of changed files and maps them to the relevant CI workload categories.

### Job Categories

The main job types recognized are:

| Job        | Purpose                                                  |
|------------|----------------------------------------------------------|
| hygiene    | Code hygiene, naming, documentation, and CI planning    |
| distribution | Distribution builds and packaging                      |
| compose    | Docker Compose and deployment manifests                  |
| backend    | Core backend builds and tests                            |
| harness    | Harness-related builds and tests                         |
| example    | Example application tests                                |
| web        | Web frontend unit tests                                  |
| web-acceptance | End-to-end frontend acceptance tests                 |
| website    | Documentation site build and tests                       |
| api        | API compatibility acceptance                            |
| native     | Native installer and platform-specific checks and builds |
| lint       | Workflow and action lint checks                          |

### Implementation Details

- The script maintains mappings from specific paths or file suffixes to job sets.
- Exact file matches to workflows or scripts are mapped with conservative job sets.
- Directory and suffix rules are layered to gradually accumulate job requirements.
- Some internal mappings (`CI_INPUTS`, `DEPENDENCY_INPUTS`, `RULES`) form the basis for selecting which jobs run based on file changes.

### Selection Algorithm Diagram

```mermaid
flowchart TD
  A["Changed Files"] --> B[Normalize paths and suffixes]
  B --> C{Exact file match in CI_INPUTS?}
  C -- Yes --> D[Add specific job set]
  C -- No --> E[Match dependencies in DEPENDENCY_INPUTS]
  E --> F{Match directory & suffix rules}
  F --> G[Accumulate matched jobs]
  G --> H[Output selected jobs]
```

### Key Functions

- `select(paths: List[str]) -> dict`: Main entry to select jobs given a list of changed files.
- Uses dictionaries such as `CI_INPUTS`, `DEPENDENCY_INPUTS` and tuples of rules for matching path prefixes and suffixes.
- Returns a JSON-friendly dictionary with keys `"jobs"` (list of job names) and `"image"` (boolean indicating if a container image build is needed).

### Usage

This script is run in the `check.yml` workflow to determine which jobs to enqueue for each PR or push based on changed files.

Sources: [scripts/ci_plan.py:1-123](), [scripts/ci_plan_test.py:13-123]()

---

## 3. Primary CI Workflows

OpenAgentCore defines several central GitHub Actions workflows, each responsible for specific checks or builds.

### 3.1 `check.yml` - Core and Component Checks

This workflow runs on pull requests, push events, or can be called by other workflows. It orchestrates:

- Running `ci_plan.py` to select jobs.
- Running hygiene jobs to verify names and documentation.
- Multiple backend jobs:
  - `runtime`
  - `core`
  - `integration` (sharded into 3 parts)
- Distribution packaging tests.
- Web frontend unit and acceptance tests.
- Harness catalog generation and validation.
- Native installer verification invoked conditionally.

The backend job uses a PostgreSQL service container for tests needing a database.

Example excerpt showing job dependencies and runtime environment:

```yaml
jobs:
  plan:
    runs-on: ubuntu-22.04
    steps:
    - uses: actions/checkout
    - name: Select checks from the integrated change
      run: python3 scripts/ci_plan.py plan

  hygiene:
    needs: plan
    if: contains(fromJSON(needs.plan.outputs.jobs), 'hygiene')
    runs-on: ubuntu-22.04
    steps:
    - name: Verify names, documentation and CI selection invariants
      run: make check-names check-docs check-ci

  backend:
    needs: plan
    if: contains(fromJSON(needs.plan.outputs.jobs), 'backend')
    runs-on: ubuntu-22.04
    strategy:
      matrix:
        include:
          - part: runtime
          - part: core
          - part: integration
            shard: 1/3
          - part: integration
            shard: 2/3
          - part: integration
            shard: 3/3
    steps:
    - name: Verify dedicated test database
      env:
        OAC_TEST_DATABASE_URL: postgres://agents_api:core_test_only@127.0.0.1:5432/oac_core_ci_tests?sslmode=disable
      run: make check-database
```

### 3.2 `release.yml` - Release Distribution Build and Publish

This workflow is triggered by Git tag pushes (`v*`) or manually via workflow dispatch input.

- Runs `check.yml` as a prerequisite step.
- Builds full distribution artifacts including core, web, runtimes, native installers.
- Caches and uses Go and Node package caches.
- Composes release assets and uploads draft or publishes release.
- Uses sub-scripts like `build-core-distribution.sh` and `prepare-release-runtimes.sh`.

### 3.3 `native.yml` - Native Installer Build and Testing

- Builds platform-specific native installers for Linux, macOS, and Windows.
- Runs platform-specific tests and simulations for runtime and harness protocols.
- Invokes custom local actions for building native components.
- Optionally uploads artifacts for release packaging.

### 3.4 `website.yml` - Documentation Website Build and Test

- Runs when documentation or website source files change.
- Installs website dependencies and builds the static site.
- Runs automated tests verifying links and content correctness.

### Workflow Interactions Diagram

```mermaid
flowchart TD
  subgraph CI
    P[check.yml] --> R[release.yml]
    P --> N[native.yml]
    P --> W[website.yml]
    R --> Publish[Publish Release Artifacts]
  end
```

Sources: [.github/workflows/check.yml:1-175](), [.github/workflows/release.yml:1-157](), [.github/workflows/native.yml:1-160]()

---

## 4. `ci_review` Workflow: Automated PR Review

This workflow (`ci-review.yml`) runs upon pull request merges and performs automated, AI-assisted reviews:

- Reads the merged commit and PR files.
- Uses the `ci_review.py` script to analyze code and documentation consistency.
- Executes two review kinds: `code` and `docs`.
- Runs the reviews using the `anthropics/claude-code-action` GitHub Action invoking an AI model (MiniMax-M3.1-Flash-Preview).
- Produces JSON reports following schema definitions with status (`ok`, `issues`, `incomplete`).
- Uploads the review artifacts as workflow artifacts.
- Sends combined reports as Feishu notifications (enterprise messaging platform), optionally signed for security.

### `ci_review.py` Script

- Defines report field schemas for `code` and `docs` reviews.
- Parses JSON inputs and validates required fields with length limits.
- Contains helper functions to build cards conforming to Feishu's schema for rich notifications.
- Supports signing requests with a secret key.
- Handles network errors and failure cases gracefully.
- Contains unit tests exercising JSON parsing, report generation, and outbound HTTP logic.

### Data Flow Diagram for `ci_review`

```mermaid
flowchart TD
  PR_Merged["PR Merged Event"] --> Checkout["Checkout merged commit"]
  Checkout --> PrepareSchema["Run ci_review.py schema <kind>"]
  PrepareSchema --> ClaudeReview["Run Claude Code Action (AI review)"]
  ClaudeReview --> CollectResult["ci_review.py collect <kind>"]
  CollectResult --> UploadArtifact["Upload JSON report artifact"]
  UploadArtifact --> Notify["Send combined Feishu notification"]
```

Sources: [.github/workflows/ci-review.yml:1-127](), [scripts/ci_review.py](), [scripts/ci_review_test.py]()

---

## 5. `actionlint` for Workflow Validation

OpenAgentCore uses `actionlint` to statically analyze GitHub Actions workflows and custom actions for syntax correctness.

- Configured in `.github/workflows/actionlint.yml`.
- Linted workflows and actions ensure reliable CI runs.
- The lint results direct corrective commits before merging workflow changes.

Sources: [.github/workflows/actionlint.yml]()

---

## 6. CI Metrics with `ci_metrics.py`

The repository includes scripts (`scripts/ci_metrics.py`) to gather and report CI job metrics, such as duration, success rate, and failure categorization.

- Gathers GitHub Actions run data.
- Summarizes job outcomes and trends.
- Tools assist maintainers in monitoring CI health over time.

Sources: [scripts/ci_metrics.py, scripts/ci_metrics_test.py]()

---

## Summary Diagram: Natural Language Space → Code Entity Space

This diagram maps the main CI workflow names and concepts in natural language to their concrete code/script entities and files.

```mermaid
flowchart TD
  subgraph "Natural Language"
    ML_Makefile["Makefile Gates"]
    ML_ci_plan["Dynamic Job selection (ci_plan.py)"]
    ML_CheckWorkflow["Core Checks (check.yml)"]
    ML_ReleaseWorkflow["Release Build (release.yml)"]
    ML_NativeWorkflow["Native Installer Build (native.yml)"]
    ML_ReviewWorkflow["Automated PR Review (ci_review.yml)"]
    ML_Actionlint["Workflow syntax linting (actionlint.yml)"]
  end
  subgraph "Code Entity Space"
    CE_Makefile["Makefile"]
    CE_ci_plan["scripts/ci_plan.py"]
    CE_check_yml[".github/workflows/check.yml"]
    CE_release_yml[".github/workflows/release.yml"]
    CE_native_yml[".github/workflows/native.yml"]
    CE_ci_review_yml[".github/workflows/ci-review.yml"]
    CE_ci_review_py["scripts/ci_review.py"]
    CE_actionlint_yml[".github/workflows/actionlint.yml"]
  end

  ML_Makefile --> CE_Makefile
  ML_ci_plan --> CE_ci_plan
  ML_CheckWorkflow --> CE_check_yml
  ML_ReleaseWorkflow --> CE_release_yml
  ML_NativeWorkflow --> CE_native_yml
  ML_ReviewWorkflow --> CE_ci_review_yml
  ML_ReviewWorkflow --> CE_ci_review_py
  ML_Actionlint --> CE_actionlint_yml
```

---

## Detailed Data Flow between Changed Files and CI Jobs

This diagram shows the detailed data flow starting from changed files in a PR or push through job selection logic, resulting in workflow execution.

```mermaid
flowchart TD
  A["Changed files in PR/Push"] --> B["ci_plan.py: Analyze file paths and suffixes"]
  B --> C{Exact match? in CI_INPUTS or DEPENDENCY_INPUTS}
  C -- Yes --> D["Accumulate job sets from exact matches"]
  C -- No --> E["Match by Rules using path prefix + suffix"]
  E --> F["Accumulate jobs"]
  D --> G["Combine all job sets"]
  F --> G
  G --> H["Output job list and image build flag"]
  H --> I["Trigger GitHub Actions workflows with jobs"]
  I --> |Backend jobs| J["Check backend: Runtime, Core, Integration shards"]
  I --> |Web| K["Check web: Unit and acceptance"]
  I --> |Distribution| L["Build distribution artifacts"]
  I --> |Native| M["Build native installers"]
  I --> |Website| N["Build docs website"]
```

---

# References (Sources)

- [Makefile:1-147]()
- [scripts/ci_plan.py:1-123]()
- [scripts/ci_plan_test.py:13-123]()
- [.github/workflows/check.yml:1-175]()
- [.github/workflows/release.yml:1-157]()
- [.github/workflows/native.yml:1-160]()
- [.github/workflows/ci-review.yml:1-127]()
- [scripts/ci_review.py]()
- [scripts/ci_review_test.py]()
- [.github/workflows/actionlint.yml]()
- [scripts/ci_metrics.py]()
- [scripts/ci_metrics_test.py]()

---

This concludes the technical documentation for OpenAgentCore's CI workflows and checking systems, providing maintainers and contributors with the required knowledge to understand and extend the project's CI infrastructure.

---

# Page: Example Applications and Website

# Example Applications and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/website.yml](.github/workflows/website.yml)
- [example/parsar/README.md](example/parsar/README.md)
- [example/parsar/server.mjs](example/parsar/server.mjs)
- [example/parsar/server/product.mjs](example/parsar/server/product.mjs)
- [example/parsar/server/sessions.mjs](example/parsar/server/sessions.mjs)
- [example/parsar/src/Composer.tsx](example/parsar/src/Composer.tsx)
- [example/parsar/src/ConfigurationFields.tsx](example/parsar/src/ConfigurationFields.tsx)
- [example/parsar/src/NewSession.tsx](example/parsar/src/NewSession.tsx)
- [example/parsar/src/Resources.tsx](example/parsar/src/Resources.tsx)
- [example/parsar/src/SessionDetail.tsx](example/parsar/src/SessionDetail.tsx)
- [example/parsar/src/SessionPage.tsx](example/parsar/src/SessionPage.tsx)
- [example/parsar/src/lib/product.ts](example/parsar/src/lib/product.ts)
- [example/parsar/tests/fixture.mjs](example/parsar/tests/fixture.mjs)
- [example/parsar/tests/product.test.mjs](example/parsar/tests/product.test.mjs)
- [example/parsar/tests/server.test.mjs](example/parsar/tests/server.test.mjs)
- [example/parsar/tests/workflow.spec.ts](example/parsar/tests/workflow.spec.ts)
- [website/.vitepress/theme/components/Landing.vue](website/.vitepress/theme/components/Landing.vue)
- [website/.vitepress/theme/components/LaunchVideo.vue](website/.vitepress/theme/components/LaunchVideo.vue)
- [website/.vitepress/theme/components/SessionFlow.vue](website/.vitepress/theme/components/SessionFlow.vue)
- [website/.vitepress/theme/landing-content.ts](website/.vitepress/theme/landing-content.ts)
- [website/README.md](website/README.md)

</details>



This page provides a high-level overview of the Parsar sample product and the OpenAgentCore documentation website. These examples demonstrate how to interact with the OpenAgentCore system and provide comprehensive documentation for its features.

## Parsar Example Application

The Parsar Agent workbench, located in `example/parsar/`(), is a standalone application designed to showcase how a product can consume the OpenAgentCore Agents API. It allows users to manage models, skills, HTTP MCP services, and runtime configurations, compose reusable Agent configurations, and start independent sessions.

Parsar is built with Node.js (specifically Node 22.13+ for built-in SQLite) and pnpm. It requires a configured OpenAgentCore instance, a deployment model/provider, and a Project API key to run [example/parsar/README.md:6-7]().

### Architecture Overview

The Parsar application consists of a Node.js server (`example/parsar/server.mjs`()) and a React UI. The server acts as a loopback proxy for public Core resources and handles CRUD operations for product-owned configurations, storing them in a local SQLite database [example/parsar/README.md:31-32]().

```mermaid
graph TD
    A[Parsar React UI] -->|HTTP Requests| B(Parsar Node.js Server)
    B -->|CRUD Operations| C[SQLite Database]
    B -->|Agents API Calls| D[OpenAgentCore (Core Service)]
    D -->|Agent Execution| E[Sandbox / Runtime]

    subgraph Parsar Application
        A
        B
        C
    end

    subgraph OpenAgentCore System
        D
        E
    end
```
Sources:
- [example/parsar/README.md:31-32]()
- [example/parsar/server.mjs]()

### Key Features

Parsar demonstrates several core interactions with OpenAgentCore:

*   **Model Management**: Users can configure model providers, fetch available models, and select custom models. Provider API keys are stored securely in the local SQLite database and are never exposed to the browser [example/parsar/README.md:20-21]().
*   **Skill Management**: It supports creating and uploading `SKILL.md` resources or ZIP archives, managing different versions, and setting default versions [example/parsar/README.md:22]().
*   **MCP Configuration**: Anonymous HTTPS endpoints for MCP (Multi-Agent Communication Protocol) services can be saved and bound to Agents [example/parsar/README.md:23]().
*   **Runtime Selection**: Users can choose between Core-managed sandboxes, text-only environments, or self-hosted user machines (Linux, macOS, Windows) with specified workspace paths [example/parsar/README.md:24]().
*   **Agent Configuration**: Agents are composed by combining a model, harness, instructions, skills, and MCP services [example/parsar/README.md:25]().
*   **Session Interaction**: Users can start sessions with configured Agents, send messages, receive streaming replies, and observe tool activity. It also supports file uploads to the environment via Core's Environment Files API [example/parsar/README.md:26]().

For details, see [Parsar Example Application](#8.1).

### Testing

The Parsar application includes Playwright E2E tests to validate its workflows, such as resource creation (models, runtimes, MCPs, skills) and agent/session interactions [example/parsar/tests/workflow.spec.ts:1-74](). A fixture server (`example/parsar/tests/fixture.mjs`()) is used to mock the OpenAgentCore API for testing purposes, allowing for controlled responses and error scenarios [example/parsar/tests/fixture.mjs:42-56]().

Sources:
- [example/parsar/README.md:20-26]()
- [example/parsar/tests/workflow.spec.ts:1-74]()
- [example/parsar/tests/fixture.mjs:42-56]()

## Documentation Website

The OpenAgentCore documentation website, located in `website/`(), is built using [VitePress](https://vitepress.dev) and deployed to GitHub Pages [website/README.md:3](). It serves as the primary source for OpenAgentCore's landing page and published documentation.

### Structure and Content

The website directly uses the repository's existing `docs/` and `contracts/` directories, meaning no content is copied or rewritten [website/README.md:3](). Markdown files under `docs/**` and `contracts/**` maintain their paths as URLs on the site. The `docs.json` file dictates the page list and order, which in turn generates the sidebar navigation [website/README.md:17-18]().

The landing page (`website/.vitepress/theme/components/Landing.vue`()) features an interactive combination example, an architecture image, execution lifecycle diagrams, console screenshots, and installation instructions [website/README.md:28](). It also includes components like `LaunchVideo.vue`() for embedding the launch film and `LogoWall.vue`() for displaying ecosystem logos [website/README.md:31-36]().

```mermaid
graph TD
    A[Repository Root] --> B[docs/]
    A --> C[contracts/]
    A --> D[docs.json]
    A --> E[website/index.md]
    A --> F[website/zh/index.md]

    B --> G[Documentation Pages]
    C --> H[API Specifications]
    D --> I[Sidebar Navigation]
    D --> J[Page Order]
    E --> K[Landing Page (English)]
    F --> L[Landing Page (Chinese)]

    subgraph VitePress Website
        G
        H
        I
        J
        K
        L
    end
```
Sources:
- [website/README.md:3]()
- [website/README.md:17-18]()
- [website/README.md:28]()
- [website/README.md:31-36]()
- [website/.vitepress/theme/components/Landing.vue]()

### Build and Deployment

The website build process is managed by `pnpm` scripts within the `website/` directory [website/README.md:7-12](). The `make check-website` command builds and tests the site, while `make check-docs` validates repository Markdown links [website/README.md:50-51]().

Deployment to GitHub Pages is automated via the `.github/workflows/website.yml` workflow [website/README.md:52](). This workflow builds the site on `push` to `main` or `workflow_dispatch`, and then uploads the generated artifacts for deployment [website/.github/workflows/website.yml:7-19, 60-64](). The `WEBSITE_URL` environment variable is used to configure the base path for the site, supporting both default GitHub Pages URLs and custom domains [website/README.md:53-55]().

Sources:
- [website/README.md:7-12]()
- [website/README.md:50-51]()
- [website/README.md:52]()
- [website/README.md:53-55]()
- [website/.github/workflows/website.yml:7-19, 60-64]()

---

# Page: Parsar Example Application

# Parsar Example Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/parsar/README.md](example/parsar/README.md)
- [example/parsar/server.mjs](example/parsar/server.mjs)
- [example/parsar/server/product.mjs](example/parsar/server/product.mjs)
- [example/parsar/server/sessions.mjs](example/parsar/server/sessions.mjs)
- [example/parsar/src/Composer.tsx](example/parsar/src/Composer.tsx)
- [example/parsar/src/ConfigurationFields.tsx](example/parsar/src/ConfigurationFields.tsx)
- [example/parsar/src/NewSession.tsx](example/parsar/src/NewSession.tsx)
- [example/parsar/src/Resources.tsx](example/parsar/src/Resources.tsx)
- [example/parsar/src/SessionDetail.tsx](example/parsar/src/SessionDetail.tsx)
- [example/parsar/src/SessionPage.tsx](example/parsar/src/SessionPage.tsx)
- [example/parsar/src/lib/product.ts](example/parsar/src/lib/product.ts)
- [example/parsar/tests/fixture.mjs](example/parsar/tests/fixture.mjs)
- [example/parsar/tests/product.test.mjs](example/parsar/tests/product.test.mjs)
- [example/parsar/tests/server.test.mjs](example/parsar/tests/server.test.mjs)
- [example/parsar/tests/workflow.spec.ts](example/parsar/tests/workflow.spec.ts)
- [packages/agents-client/src/client.test.ts](packages/agents-client/src/client.test.ts)
- [packages/agents-client/src/client.ts](packages/agents-client/src/client.ts)
- [packages/agents-client/src/execution-configuration-projection.ts](packages/agents-client/src/execution-configuration-projection.ts)
- [packages/agents-client/src/execution-configuration.test.ts](packages/agents-client/src/execution-configuration.test.ts)
- [packages/agents-client/src/protocol-types.test.ts](packages/agents-client/src/protocol-types.test.ts)
- [packages/agents-client/src/saved-agent-defaults.test.ts](packages/agents-client/src/saved-agent-defaults.test.ts)

</details>



The Parsar application (`example/parsar`) is a standalone example product built on OpenAgentCore. It demonstrates how a client application can consume the Agents API to manage models, skills, MCP services, runtime configurations, and create/manage agent sessions. Parsar focuses on providing a workbench for users to compose reusable Agent configurations and interact with them through independent sessions, maintaining history and live workspace.

## Architecture Overview

Parsar is a Node.js application with a React frontend. It uses a local SQLite database for product-owned configuration and interacts with the OpenAgentCore service via its Agents API.

The key components are:
*   **`server.mjs`**: The Node.js HTTP server that handles API requests from the React frontend and proxies certain requests to OpenAgentCore.
*   **`server/store.mjs`**: Manages the local SQLite database for persistent product configuration.
*   **`server/product.mjs`**: Implements the core product logic, handling CRUD operations for providers, models, MCPs, runtimes, agents, and sessions, and orchestrating calls to OpenAgentCore.
*   **`server/sessions.mjs`**: Contains logic for preparing session creation requests for OpenAgentCore, including environment and tool configurations.
*   **React UI (`src/`)**: The frontend application built with React, using `@tanstack/react-query` for data fetching and state management.
*   **`packages/agents-client`**: The TypeScript client library used by both the server and frontend to interact with the OpenAgentCore Agents API.
*   **Tests (`tests/`)**: Playwright E2E tests and Node.js unit tests for the server-side logic.

### Parsar System Architecture

```mermaid
graph TD
    User["User (Browser)"] -- "HTTP/S Requests" --> ParsarFrontend[("Parsar React UI")]
    ParsarFrontend -- "HTTP/S Requests (/app/*)" --> ParsarServer[("Parsar Server (server.mjs)")]
    ParsarFrontend -- "HTTP/S Requests (/v1/*)" --> ParsarServer
    ParsarServer -- "HTTP/S Requests (Agents API)" --> OpenAgentCore[("OpenAgentCore Service")]
    ParsarServer -- "SQLite Read/Write" --> ParsarSQLite[("Parsar Local SQLite DB")]
    OpenAgentCore -- "Agents API" --> AgentRuntime[("Agent Runtime (Sandbox/User Machine)")]

    subgraph Parsar Application
        ParsarFrontend
        ParsarServer
        ParsarSQLite
    end

    style ParsarFrontend fill:#ace,stroke:#333,stroke-width:2px
    style ParsarServer fill:#ace,stroke:#333,stroke-width:2px
    style ParsarSQLite fill:#ace,stroke:#333,stroke-width:2px
    style OpenAgentCore fill:#f9f,stroke:#333,stroke-width:2px
    style AgentRuntime fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: `example/parsar/README.md`(), `example/parsar/server.mjs`(), `example/parsar/server/product.mjs`()

## Server-side Implementation (`server.mjs`)

The `server.mjs` file is the entry point for the Parsar Node.js HTTP server. It sets up the server, handles routing, and acts as a proxy for OpenAgentCore API calls and a handler for product-specific CRUD operations.

### Configuration

The `configuration` function [example/parsar/server.mjs:45-70]() reads environment variables to configure the server:
*   `OAC_EXAMPLE_CORE_URL`: The URL of the OpenAgentCore service. It must be an HTTPS origin or a loopback HTTP origin (e.g., `http://127.0.0.1:8091`) without the `/v1` path.
*   `OAC_EXAMPLE_PROJECT_KEY`: The project API key for OpenAgentCore.
*   `OAC_EXAMPLE_PORT`: The local port for the Parsar server (defaults to `18180`).

### Request Handling

The `createHandler` function [example/parsar/server.mjs:80-354]() defines the main request handling logic:
1.  **Security Checks**: It enforces same-origin requests for writes and checks the `Host` header to prevent cross-site scripting [example/parsar/server.mjs:117-127]().
2.  **Product API Routes (`/app/*`)**: Requests starting with `/app/` are handled by the `productAPI` [example/parsar/server.mjs:130-171](). These routes manage Parsar's local configuration data (e.g., providers, agents, runtimes).
    *   It parses the request body as JSON and passes it to the `productAPI` function.
    *   Errors are caught and returned as JSON responses with appropriate HTTP status codes.
3.  **OpenAgentCore API Proxy Routes (`/v1/*`, `/core/*`, `/api/*`)**: Requests matching specific OpenAgentCore API patterns (defined in `routes` [example/parsar/server.mjs:12-36]()) are proxied to the configured `OAC_EXAMPLE_CORE_URL` [example/parsar/server.mjs:173-201]().
    *   It validates that the requested route and method are explicitly allowed by the `routes` array.
    *   For `GET /v1/agents/sessions/{id}/events`, it handles Server-Sent Events (SSE) by streaming the response from Core to the client.
    *   For `POST /v1/agents/environments/{id}/files`, it handles file uploads by streaming the request body to Core.
    *   It adds the `Authorization` header with the `OAC_EXAMPLE_PROJECT_KEY` and `OpenAI-Beta: agents=v1` header for Agents API calls.
    *   It includes an `Idempotency-Key` for `POST` requests to `/v1/agents/sessions` [example/parsar/server.mjs:96]().

### Core API Proxy Flow

```mermaid
sequenceDiagram
    participant Browser
    participant ParsarServer as "Parsar Server (server.mjs)"
    participant OpenAgentCore as "OpenAgentCore Service"

    Browser->>ParsarServer: GET /v1/agents/sessions/{id}/events (SSE)
    activate ParsarServer
    ParsarServer->>OpenAgentCore: GET /v1/agents/sessions/{id}/events
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: SSE Stream
    ParsarServer-->>Browser: SSE Stream
    deactivate OpenAgentCore
    deactivate ParsarServer

    Browser->>ParsarServer: POST /v1/agents/environments/{id}/files (File Upload)
    activate ParsarServer
    ParsarServer->>OpenAgentCore: POST /v1/agents/environments/{id}/files (File Stream)
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: 200 OK
    ParsarServer-->>Browser: 200 OK
    deactivate OpenAgentCore
    deactivate ParsarServer

    Browser->>ParsarServer: POST /v1/agents/sessions (Create Session)
    activate ParsarServer
    ParsarServer->>OpenAgentCore: POST /v1/agents/sessions (with Idempotency-Key)
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: 201 Created
    ParsarServer-->>Browser: 201 Created
    deactivate OpenAgentCore
    deactivate ParsarServer
```
Sources: `example/parsar/server.mjs`()

## Product Logic (`server/product.mjs`)

The `productAPI` function [example/parsar/server/product.mjs:14-188]() encapsulates the business logic for managing Parsar's local resources and interacting with OpenAgentCore. It acts as an intermediary between the frontend and the local data store (`server/store.mjs`) or the OpenAgentCore API.

### Resource Management

Parsar manages the following resource types locally:
*   `providers`: Model providers (e.g., Moonshot, OpenAI).
*   `models`: Specific models offered by providers.
*   `mcps`: Multi-Capability Protocol (MCP) services.
*   `runtimes`: Runtime environments (e.g., managed sandbox, user machine).
*   `agents`: Agent configurations, combining models, harnesses, instructions, skills, and MCPs.
*   `sessions`: User sessions with agents.

The `productAPI` function handles CRUD operations for these resources:
*   **`GET /app/{kind}`**: Lists all resources of a given `kind`.
*   **`GET /app/{kind}/{id}`**: Retrieves a single resource by ID.
*   **`PUT /app/{kind}/{id}`**: Creates or updates a resource. This method includes validation and revision checks to prevent concurrent modifications [example/parsar/server/product.mjs:117-118]().
*   **`DELETE /app/{kind}/{id}`**: Deletes a resource, with checks to ensure it's not referenced by other resources [example/parsar/server/product.mjs:100-108]().

### Provider Discovery

The `productAPI` also exposes a special route for provider discovery:
*   **`POST /app/providers/discover`**: This route allows the frontend to query a model provider (e.g., `GET /v1/models`) to discover available models without saving the provider's API key locally [example/parsar/server/product.mjs:74-75](). The `providerAPI` [example/parsar/server/product.mjs:52]() handles this by making a direct `fetch` call to the provider's `base_url` with the provided `api_key`, ensuring the API key is not leaked or stored [example/parsar/tests/product.test.mjs:103-114]().

### Session Creation

Session creation is a critical part of the product logic, handled by the `sessionAPI` [example/parsar/server/product.mjs:43](). When a user initiates a session, Parsar first constructs a request payload for OpenAgentCore based on the selected agent and runtime [example/parsar/server/sessions.mjs:5-121](). This payload includes:
*   Agent configuration (model, instructions, harness).
*   Environment details (self-hosted, sandbox, skills, MCP plugins).
*   Model provider details (for Codex/Claude SDK harnesses, including `base_url` and `api_key`).

The `sessionAPI` then attempts to create the session with OpenAgentCore. If successful, it stores the `core_session_id` locally. If Core returns a client-side error (e.g., 400, 401), the pending local session record is removed [example/parsar/server/sessions.mjs:147-154]().

### Product Logic Flow

```mermaid
graph TD
    Frontend[("React Frontend")] -- "CRUD /app/{kind}/{id}" --> ProductAPI[("productAPI (server/product.mjs)")]
    ProductAPI -- "Read/Write" --> Store[("SQLite Store (server/store.mjs)")]

    subgraph Session Creation
        Frontend -- "PUT /app/sessions/{id}" --> ProductAPI
        ProductAPI -- "Calls" --> SessionAPI[("sessionAPI (server/sessions.mjs)")]
        SessionAPI -- "Constructs Request" --> Store
        SessionAPI -- "POST /v1/agents/sessions (with Idempotency-Key)" --> OpenAgentCore[("OpenAgentCore Service")]
        OpenAgentCore -- "Session Created" --> SessionAPI
        SessionAPI -- "Stores core_session_id" --> Store
        SessionAPI -- "Returns Session" --> ProductAPI
    end

    subgraph Provider Discovery
        Frontend -- "POST /app/providers/discover" --> ProductAPI
        ProductAPI -- "Calls" --> ProviderAPI[("providerAPI (server/providers.mjs)")]
        ProviderAPI -- "GET /v1/models" --> ExternalModelProvider[("External Model Provider")]
        ExternalModelProvider -- "Model List" --> ProviderAPI
        ProviderAPI -- "Returns Discovered Models" --> ProductAPI
    end

    style Frontend fill:#ace,stroke:#333,stroke-width:2px
    style ProductAPI fill:#ace,stroke:#333,stroke-width:2px
    style Store fill:#ace,stroke:#333,stroke-width:2px
    style SessionAPI fill:#ace,stroke:#333,stroke-width:2px
    style OpenAgentCore fill:#f9f,stroke:#333,stroke-width:2px
    style ProviderAPI fill:#ace,stroke:#333,stroke-width:2px
    style ExternalModelProvider fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: `example/parsar/server/product.mjs`(), `example/parsar/server/sessions.mjs`(), `example/parsar/tests/product.test.mjs`()

## Sessions and Agent Configuration

Parsar allows users to define and manage agents, which are combinations of models, harnesses, instructions, skills, and MCP services. These configurations are then used to start new sessions.

### Agent Configuration (`ConfigurationFields.tsx`)

The `ConfigurationFields` component [example/parsar/src/ConfigurationFields.tsx:22-143]() in the React UI provides the interface for defining an agent:
*   **Model Selection**: Users select a model from a list of discovered and saved models. Models are associated with providers, and the UI displays `Provider Name / Model Name` [example/parsar/src/ConfigurationFields.tsx:48-55]().
*   **Harness Selection**: Users choose an execution harness: `Claude Code`, `Codex`, or `MiniMax Code` [example/parsar/src/ConfigurationFields.tsx:64-75]().
*   **Instructions**: A text area for providing instructions to the agent [example/parsar/src/ConfigurationFields.tsx:77-83]().
*   **Skills**: Users can select up to 8 skills. Skills require a hosted sandbox runtime [example/parsar/src/ConfigurationFields.tsx:95-96]().
*   **MCPs**: Users can select up to 8 MCP services. Hosted sessions connect to MCPs from the workspace, while text-only sessions connect from Core [example/parsar/src/ConfigurationFields.tsx:96-97]().

### Session Creation (`NewSession.tsx`, `sessions.mjs`)

When a new session is created:
1.  The frontend sends a `PUT /app/sessions/{id}` request to the Parsar server with the selected agent ID, runtime ID, and an optional initial message [example/parsar/src/NewSession.tsx]().
2.  The `sessionAPI` in `server/sessions.mjs` constructs the `CreateSession` request payload for OpenAgentCore [example/parsar/server/sessions.mjs:5-121]().
    *   It retrieves the agent, model, and runtime details from the local store.
    *   It validates that the selected agent and runtime are compatible (e.g., skills require hosted runtimes, specific harnesses require HTTPS base URLs for model providers) [example/parsar/server/sessions.mjs:18-19]().
    *   For `self_hosted` runtimes, it includes `workspace_directory` and `capability_directories` [example/parsar/server/sessions.mjs:35-37]().
    *   For `codex` or `claude_sdk` harnesses with non-`none` environments, it includes the model provider's `base_url` and `api_key` in `x_agents_core.model_provider` [example/parsar/server/sessions.mjs:21-33]().
    *   For hosted environments with MCPs, it dynamically creates an inline plugin containing the MCP server configurations as a ZIP archive [example/parsar/server/sessions.mjs:55-81]().
3.  The `sessionAPI` then calls OpenAgentCore's `POST /v1/agents/sessions` endpoint with the constructed payload and an `Idempotency-Key` [example/parsar/server/sessions.mjs:135-140]().
4.  If the session is successfully created in Core, its `core_session_id` is stored locally.

### Session Interaction (`Composer.tsx`, `SessionDetail.tsx`)

Once a session is active, the `Composer` component [example/parsar/src/Composer.tsx:13-175]() allows users to send messages and manage the conversation:
*   **Message Input**: Users type messages into a textarea [example/parsar/src/Composer.tsx:136-144]().
*   **Send/Retry**: A button to send the message or retry a pending message [example/parsar/src/Composer.tsx:157-169]().
*   **Cancel Turn**: If the agent is running, a "cancel" button appears, which sends a cancellation request to OpenAgentCore [example/parsar/src/Composer.tsx:147-155]().
*   **Drafts and Pending Messages**: The component uses `sessionStorage` to persist message drafts and pending messages across reloads, ensuring continuity [example/parsar/src/Composer.tsx:27-47]().
*   **File Attachments**: The `attachment` prop allows attaching file paths to messages, which are then included in the message draft [example/parsar/src/Composer.tsx:49-54]().

The `SessionDetail` component [example/parsar/src/SessionDetail.tsx]() displays the conversation history, including agent replies and tool activity. It fetches session events and items from OpenAgentCore.

### Session Data Flow

```mermaid
sequenceDiagram
    participant User
    participant ParsarUI as "Parsar React UI"
    participant ParsarServer as "Parsar Server (server.mjs)"
    participant ParsarStore as "Parsar SQLite Store"
    participant OpenAgentCore as "OpenAgentCore Service"

    User->>ParsarUI: Configure Agent (Model, Harness, Instructions, Skills, MCPs)
    ParsarUI->>ParsarServer: PUT /app/agents/{id}
    ParsarServer->>ParsarStore: Save Agent Configuration

    User->>ParsarUI: Start New Session (Select Agent, Runtime, Initial Message)
    ParsarUI->>ParsarServer: PUT /app/sessions/{id} (Agent ID, Runtime ID, Message)
    activate ParsarServer
    ParsarServer->>ParsarStore: Get Agent, Runtime, Model, MCPs
    ParsarServer->>ParsarServer: Validate Configuration (e.g., HTTPS for provider)
    ParsarServer->>ParsarServer: Construct CreateSession Request (Environment, Tools, ModelProvider, Plugins)
    ParsarServer->>OpenAgentCore: POST /v1/agents/sessions (CreateSessionPayload, Idempotency-Key)
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: 201 Created (core_session_id)
    deactivate OpenAgentCore
    ParsarServer->>ParsarStore: Save Local Session (with core_session_id)
    ParsarServer-->>ParsarUI: Session Created
    deactivate ParsarServer

    User->>ParsarUI: Send Message (in Composer)
    ParsarUI->>ParsarServer: POST /v1/agents/sessions/{core_session_id}/events (InputMessage, Idempotency-Key)
    activate ParsarServer
    ParsarServer->>OpenAgentCore: POST /v1/agents/sessions/{core_session_id}/events
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: 200 OK
    deactivate OpenAgentCore
    ParsarServer-->>ParsarUI: Message Sent
    deactivate ParsarServer

    ParsarUI->>ParsarServer: GET /v1/agents/sessions/{core_session_id}/events (SSE Stream)
    activate ParsarServer
    ParsarServer->>OpenAgentCore: GET /v1/agents/sessions/{core_session_id}/events
    activate OpenAgentCore
    OpenAgentCore-->>ParsarServer: Stream Session Events (Turn, Item, Delta)
    ParsarServer-->>ParsarUI: Stream Session Events
    deactivate OpenAgentCore
    deactivate ParsarServer
    ParsarUI->>User: Display Conversation History
```
Sources: `example/parsar/src/ConfigurationFields.tsx`(), `example/parsar/src/NewSession.tsx`(), `example/parsar/server/sessions.mjs`(), `example/parsar/src/Composer.tsx`(), `example/parsar/src/SessionDetail.tsx`()

## React UI (`src/`)

The Parsar frontend is a React application that uses `@tanstack/react-query` for data fetching and state management. It provides a user-friendly interface for managing resources and interacting with agents.

### Key Components and Hooks

*   **`src/lib/api.ts`**: This file defines the `api` object, which is an instance of `OpenAIAgentsClient` from `@oac/agents-client` [packages/agents-client/src/client.ts:129-132](). It's configured with the `baseUrl` and `token` (project API key) from the Parsar server. This client is used for direct calls to OpenAgentCore from the frontend.
*   **`src/lib/product.ts`**: Contains custom React Query hooks (e.g., `useProviders`, `useModels`, `useAgents`, `useSessions`, `useRuntimes`, `useMCPs`) that interact with the Parsar server's `/app/*` endpoints. These hooks abstract away the data fetching and provide cached, reactive data to the UI.
*   **`Composer.tsx`**: (Described above) Handles message input, sending, and turn cancellation.
*   **`SessionDetail.tsx`**: Displays the detailed view of a session, including conversation history, runtime observations, and file management. It uses SSE to receive real-time updates from OpenAgentCore.
*   **`Resources.tsx`**: Provides UI for managing various resources like models, runtimes, and MCPs.
*   **`NewSession.tsx`**: The component for initiating a new agent session.

### Data Flow in the UI

1.  **Initial Load**: When the application loads, `src/lib/product.ts` hooks fetch initial data (providers, models, agents, etc.) from the Parsar server's `/app/*` endpoints.
2.  **User Interaction**:
    *   **Resource Management**: When a user creates, updates, or deletes a resource (e.g., a model provider), the UI calls the appropriate `useMutation` hook from `src/lib/product.ts`, which in turn sends a request to the Parsar server's `/app/*` API.
    *   **Session Creation**: When a user starts a new session, the `NewSession` component triggers a mutation that calls the Parsar server's `PUT /app/sessions/{id}` endpoint.
    *   **Session Interaction**: For sending messages or canceling turns, the `Composer` component directly uses the `api` client (`OpenAIAgentsClient`) to interact with OpenAgentCore's `/v1/agents/sessions/{id}/events` endpoint.
    *   **Real-time Updates**: The `SessionDetail` component establishes an SSE connection to OpenAgentCore via the Parsar server's proxy (`GET /v1/agents/sessions/{id}/events`) to receive live updates on session events (turns, items, deltas).

### Frontend Data Flow

```mermaid
graph TD
    User
    subgraph Parsar React UI
        Composer[("Composer.tsx")]
        SessionDetail[("SessionDetail.tsx")]
        Resources[("Resources.tsx")]
        NewSession[("NewSession.tsx")]
        ProductHooks[("src/lib/product.ts (React Query Hooks)")]
        AgentsClient[("src/lib/api.ts (OpenAIAgentsClient)")]
    end
    subgraph Parsar Server
        ProductAPI[("productAPI (server/product.mjs)")]
        CoreProxy[("Core Proxy (server.mjs)")]
    end
    OpenAgentCore[("OpenAgentCore Service")]

    User -- "Input Message" --> Composer
    Composer -- "sendMessage()" --> AgentsClient
    AgentsClient -- "POST /v1/agents/sessions/{id}/events" --> CoreProxy
    CoreProxy -- "Proxies" --> OpenAgentCore

    User -- "View Session" --> SessionDetail
    SessionDetail -- "GET /v1/agents/sessions/{id}/events (SSE)" --> CoreProxy
    CoreProxy -- "Proxies SSE" --> OpenAgentCore
    OpenAgentCore -- "Streams Events" --> CoreProxy
    CoreProxy -- "Streams Events" --> SessionDetail

    User -- "Manage Resources" --> Resources
    Resources -- "useProviders(), useModels(), etc." --> ProductHooks
    ProductHooks -- "CRUD /app/*" --> ProductAPI

    User -- "Create Session" --> NewSession
    NewSession -- "useCreateSession()" --> ProductHooks
    ProductHooks -- "PUT /app/sessions/{id}" --> ProductAPI
    ProductAPI -- "Calls sessionAPI" --> OpenAgentCore
```
Sources: `example/parsar/src/Composer.tsx`(), `example/parsar/src/SessionDetail.tsx`(), `example/parsar/src/Resources.tsx`(), `example/parsar/src/NewSession.tsx`(), `example/parsar/src/lib/api.ts`(), `example/parsar/src/lib/product.ts`()

## Testing

Parsar includes both unit tests for its server-side logic and end-to-end (E2E) tests for the React UI.

### Server Unit Tests (`tests/product.test.mjs`)

The `tests/product.test.mjs` file contains Node.js unit tests for the `productAPI` and `sessionAPI` functions. These tests use an in-memory SQLite database (`:memory:`) for isolation and mock the `fetch` calls to OpenAgentCore or external model providers.

Key aspects tested:
*   **Native Runtimes**: Ensures that self-hosted runtimes correctly pass `workspace_directory` and `capability_directories` to Core, and that provider secrets are not exposed [example/parsar/tests/product.test.mjs:11-81]().
*   **Provider Discovery**: Verifies that provider discovery uses only the provided credential, does not leak keys, and correctly handles various failure scenarios (e.g., invalid keys, redirects, upstream errors) [example/parsar/tests/product.test.mjs:103-194]().
*   **Resource Validation**: Checks for correct validation of resource fields (e.g., valid URLs for MCPs, absolute paths for self-hosted runtimes) [example/parsar/tests/product.test.mjs:82-90]().
*   **Session Creation Logic**: Tests the `sessionAPI`'s ability to construct correct `CreateSession` requests, handle idempotency, and manage local session records based on Core's responses.

### End-to-End Tests (`tests/workflow.spec.ts`)

The `tests/workflow.spec.ts` file uses Playwright to perform E2E tests on the Parsar React UI. These tests simulate user interactions to verify the complete application flow.

Key workflows tested:
*   **Resource Management**: Adding and editing model providers, models, runtimes, MCPs, and skills [example/parsar/tests/workflow.spec.ts:6-50]().
*   **Agent Creation**: Creating an agent by combining a model, harness, instructions, skills, and MCPs [example/parsar/tests/workflow.spec.ts:51-66]().
*   **Session Creation and Interaction**: Starting a new session, sending messages, and observing agent responses [example/parsar/tests/workflow.spec.ts:67-74]().
*   **Self-Hosted Runtime Connection**: Verifies the flow for connecting to a self-hosted runtime, including displaying connection instructions and waiting for the executor to connect before enabling message sending [example/parsar/tests/workflow.spec.ts:104-148]().
*   **Session History and Persistence**: Tests that session history is correctly displayed and that pending messages/drafts persist across reloads.

The E2E tests use a fixture server (`tests/fixture.mjs`) to mock the OpenAgentCore API, allowing for controlled testing scenarios without requiring a live Core instance. The `beforeEach` hook in `workflow.spec.ts` resets the local SQLite store and the fixture server before each test [example/parsar/tests/workflow.spec.ts:75-99]().

Sources: `example/parsar/tests/product.test.mjs`(), `example/parsar/tests/workflow.spec.ts`(), `example/parsar/tests/fixture.mjs`()

---

# Page: Documentation Website

# 8.2. Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/website.yml](.github/workflows/website.yml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [website/.vitepress/config.mts](website/.vitepress/config.mts)
- [website/.vitepress/mermaid.mts](website/.vitepress/mermaid.mts)
- [website/.vitepress/site-base.mts](website/.vitepress/site-base.mts)
- [website/.vitepress/theme/components/Landing.vue](website/.vitepress/theme/components/Landing.vue)
- [website/.vitepress/theme/components/LaunchVideo.vue](website/.vitepress/theme/components/LaunchVideo.vue)
- [website/.vitepress/theme/components/Mermaid.vue](website/.vitepress/theme/components/Mermaid.vue)
- [website/.vitepress/theme/components/SessionFlow.vue](website/.vitepress/theme/components/SessionFlow.vue)
- [website/.vitepress/theme/index.ts](website/.vitepress/theme/index.ts)
- [website/.vitepress/theme/landing-content.ts](website/.vitepress/theme/landing-content.ts)
- [website/.vitepress/theme/style.css](website/.vitepress/theme/style.css)
- [website/README.md](website/README.md)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)
- [website/tests/dist.test.mjs](website/tests/dist.test.mjs)
- [website/tests/site-base.test.mjs](website/tests/site-base.test.mjs)

</details>



The OpenAgentCore documentation website serves as the primary source for information about the project, including its landing page and comprehensive technical documentation. It is built using VitePress and deployed to GitHub Pages. The website is designed to be bilingual (English and Simplified Chinese) and integrates directly with the repository's existing `docs/`, `contracts/`, and `docs.json` files, ensuring that documentation is always up-to-date with the codebase.

## VitePress Setup and Content Structure

The website is built with [VitePress](https://vitepress.dev) [website/README.md:3] and configured in `website/.vitepress/config.mts` [website/README.md:24]. The content root for VitePress is the repository root, allowing `docs/**` and `contracts/**` to maintain their original paths as URLs on the site. For example, `docs/architecture.md` becomes `/docs/architecture` [website/README.md:17]. The website's own landing pages are located at `website/index.md` and `website/zh/index.md`, which map to `/` and `/zh/` respectively [website/README.md:17].

The `docs.json` file [website/.vitepress/docs-nav.mts] is central to the website's navigation, owning the page list and their order. It is used to generate the sidebar and the `/llms.txt` file at build time [website/README.md:18]. Each Markdown page under `docs/` and `contracts/` is built, and listing it in `docs.json` adds it to the sidebar and `llms.txt` [website/README.md:18].

The `website/.vitepress/config.mts` file [website/.vitepress/config.mts:1-154]() defines the core configuration for the VitePress site, including:
- **Title and Description**: `OpenAgentCore` and a description of the project [website/.vitepress/config.mts:31-32]
- **Base Path**: Configured dynamically based on `WEBSITE_URL` environment variable, supporting both GitHub Pages and custom domains [website/.vitepress/config.mts:18, website/.vitepress/site-base.mts:1-10]
- **Clean URLs**: Enabled for cleaner navigation [website/.vitepress/config.mts:33]
- **Last Updated**: Displays the last updated date for each page [website/.vitepress/config.mts:34]
- **Appearance**: Defaults to dark theme [website/.vitepress/config.mts:35]
- **Source Directory and Exclusions**: Sets the repository root as `srcDir` and excludes various non-documentation directories [website/.vitepress/config.mts:38-55]
- **Rewrites**: Maps `website/index.md` and `website/zh/index.md` to the root and `/zh/` paths, and handles other translation rewrites [website/.vitepress/config.mts:56-61]
- **Head Tags**: Includes favicon, theme color, and Open Graph metadata [website/.vitepress/config.mts:63-70]
- **Locales**: Defines English and Simplified Chinese locales, including navigation, labels, and footer content [website/.vitepress/config.mts:73-100]
- **Theme Configuration**: Sets up the logo, site title, social links, sidebar structure, search provider, edit link pattern, and footer [website/.vitepress/config.mts:105-125]
- **Markdown Configuration**: Specifies the markdown theme, language aliases, and custom markdown extensions for repository links and Mermaid diagrams [website/.vitepress/config.mts:128-134]
- **Vite Configuration**: Allows file system access to the repository root and configures Vue resolution [website/.vitepress/config.mts:137-147]
- **Build End Hooks**: Executes `writeMarkdownCopies` and `writeLegacyRedirects` functions after the build completes [website/.vitepress/config.mts:150-153]

### Bilingual Documentation

The website supports bilingual documentation in English and Simplified Chinese. Chinese sources in `docs/zh/` and `contracts/agents-api/zh/` map to `/zh/docs/` and `/zh/contracts/agents-api/` respectively, with a language switch to open the matching page [website/README.md:17]. The `locales` configuration in `website/.vitepress/config.mts` [website/.vitepress/config.mts:73-100] defines the language-specific settings, including navigation, labels, and search options.

Sources:
- `website/README.md`
- `website/.vitepress/config.mts`
- `website/.vitepress/docs-nav.mts`
- `website/.vitepress/site-base.mts`

## Theme Components and Landing Content

The visual system of the website combines warm paper surfaces, green accents, ruled sections, and ASCII artwork [website/README.md:22]. Custom fonts are used for headings (Space Grotesk), body text (Inter), and code (Geist Mono) [website/README.md:22-23]. Both light and dark themes share the same hierarchy [website/README.md:23].

Site appearance and metadata are configured in `website/.vitepress/config.mts` and `website/.vitepress/theme/` [website/README.md:24]. The main landing page content is defined in `website/.vitepress/theme/landing-content.ts` [website/README.md:26] and rendered by the `Landing.vue` component [website/.vitepress/theme/components/Landing.vue:1-157] which is registered as a global component in `website/.vitepress/theme/index.ts` [website/.vitepress/theme/index.ts:7, 15].

The landing page features several interactive components:

### Interactive Combination Example (`ComposeLab.vue`)
This component allows users to choose combinations of harnesses, model protocols, and environments, and see the resulting API call [website/.vitepress/theme/landing-content.ts:99-116]. It illustrates how different components of OpenAgentCore can be combined.

### Architecture Image
An architecture image is displayed, explaining the system's structure with protocols at every boundary [website/.vitepress/theme/landing-content.ts:117-128].

### Execution Lifecycle (`SessionFlow.vue`)
The `SessionFlow.vue` component [website/.vitepress/theme/components/SessionFlow.vue:1-84] illustrates native execution, Core orchestration, and multiple Session environments through a three-stage hand-drawn animation [website/README.md:27]. It autoplays while visible, offers navigation buttons, and uses the locally bundled Virgil font [website/README.md:28]. Reduced-motion preferences disable autoplay [website/README.md:28].

#### SessionFlow Component Diagram
```mermaid
graph TD
    A[Your Application] -->|OpenAI SDK · Agents API| B(OpenAgentCore)
    B -->|Schedule · cancel · interact| C{Session & Turn}
    C -->|Runtime wire| D[Runtime]
    D -->|Prepare · execute · report| E[Harness]
    E -->|Native agent loop| F[Model Provider]
    D -->|Mounted workspace · shell · tools| G[Workspace]
    B -->|Provision & reclaim compute| H[Sandbox Provider]
    H --> D
    E --> F
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
The `SessionFlow.vue` component [website/.vitepress/theme/components/SessionFlow.vue:1-84] visually explains the interaction between the application, OpenAgentCore, Runtime, Harness, Model Provider, Sandbox Provider, and Workspace. The `props.lang` property [website/.vitepress/theme/components/SessionFlow.vue:8] determines the language of the displayed text, using `copy` computed property [website/.vitepress/theme/components/SessionFlow.vue:9-17]. The `step` ref [website/.vitepress/theme/components/SessionFlow.vue:18] controls the current stage of the animation, which is updated by a `setInterval` timer [website/.vitepress/theme/components/SessionFlow.vue:27].

### Console Screenshots
Screenshots of the web console are displayed, showcasing sessions, compute capacity, and usage [website/.vitepress/theme/landing-content.ts:148-153].

### Launch Video (`LaunchVideo.vue`)
The `LaunchVideo.vue` component [website/.vitepress/theme/components/LaunchVideo.vue:1-56] embeds a CDN-hosted launch film in the hero section [website/README.md:31]. It features a looping, silent preview with a pause control, and expands to a modal player with native playback and audio controls [website/README.md:32-33]. Reduced-motion preferences disable animation [website/README.md:33]. The video source is `https://file.cdn.minimax.io/public/OpenAgentCore-launch.mp4` [website/.vitepress/theme/components/LaunchVideo.vue:7].

### Ecosystem Logo Wall (`LogoWall.vue`)
The `LogoWall.vue` component [website/.vitepress/theme/components/LogoWall.vue] displays two full-width rows of logos for harness and model brands, and cloud and compute brands [website/README.md:36]. These rows scroll in opposite directions, pause on hover, and have an explicit pause control [website/README.md:37]. Reduced-motion preferences disable animation [website/README.md:37]. The brand list is managed in `website/.vitepress/theme/ecosystem-logos.ts` [website/README.md:38]. SVG files for the logos are bundled under `.vitepress/theme/assets/logos/` [website/README.md:40].

Sources:
- `website/README.md`
- `website/.vitepress/theme/components/Landing.vue`
- `website/.vitepress/theme/components/LaunchVideo.vue`
- `website/.vitepress/theme/components/LogoWall.vue`
- `website/.vitepress/theme/components/SessionFlow.vue`
- `website/.vitepress/theme/ecosystem-logos.ts`
- `website/.vitepress/theme/index.ts`
- `website/.vitepress/theme/landing-content.ts`

## Mermaid Integration

Mermaid diagrams are supported within the documentation. The `mermaidFences` function [website/.vitepress/mermaid.mts:1-10] is used in `website/.vitepress/config.mts` [website/.vitepress/config.mts:133] to process Mermaid code blocks. This function replaces standard Markdown code fences for Mermaid with custom tokens, which are then rendered by the `Mermaid.vue` component [website/.vitepress/theme/components/Mermaid.vue:1-29]. This component dynamically imports the `mermaid` library [website/.vitepress/theme/components/Mermaid.vue:10] and renders the diagram within a `div` with the class `oac-mermaid` [website/.vitepress/theme/components/Mermaid.vue:28].

The `website/package.json` file lists `mermaid` as a dependency [website/package.json:17].

Sources:
- `website/.vitepress/config.mts`
- `website/.vitepress/mermaid.mts`
- `website/.vitepress/theme/components/Mermaid.vue`
- `website/package.json`

## Site Base Path

The site's base path is dynamically determined by the `siteBase` function [website/.vitepress/site-base.mts:1-10], which reads the `WEBSITE_URL` environment variable [website/.vitepress/site-base.mts:3]. This allows the site to be deployed to different URLs, such as `https://<owner>.github.io/<repository>/` or a custom domain, while ensuring all internal links and assets are correctly resolved [website/README.md:53-54]. If `WEBSITE_URL` is not set, local builds serve from `/` [website/README.md:54].

The `website/.vitepress/config.mts` file uses this `base` variable [website/.vitepress/config.mts:18] to configure VitePress.

Sources:
- `website/README.md`
- `website/.vitepress/config.mts`
- `website/.vitepress/site-base.mts`
- `website/tests/site-base.test.mjs`

## Build, Tests, and Deploy Workflow

The website's build, test, and deployment process is managed through `pnpm` scripts and GitHub Actions.

### Build and Test Commands
The `website/package.json` file defines the following scripts [website/package.json:6-11]:
- `dev`: Starts a development server at `http://127.0.0.1:4180` [website/package.json:7].
- `build`: Builds the site, generating output in `website/.vitepress/dist` [website/package.json:8]. This command also runs `check-translations` [website/package.json:8].
- `preview`: Serves the built site at `http://127.0.0.1:4181` [website/package.json:9].
- `test`: Runs tests defined in `tests/*.test.mjs` after a build [website/package.json:10].
- `check-translations`: Runs translation-specific tests [website/package.json:11].

The `make check-website` command builds and tests the site [website/README.md:50].

### Build-End Operations
After the VitePress build completes, two functions are executed via the `buildEnd` hook in `website/.vitepress/config.mts` [website/.vitepress/config.mts:150-153]:
1.  `writeMarkdownCopies(site: SiteConfig)`: This function copies each documentation page's source Markdown next to its HTML page (e.g., `/docs/architecture.md`) and lists them in `/llms.txt` for agents [website/.vitepress/config.mts:161-177].
2.  `writeLegacyRedirects(site: SiteConfig)`: This function writes static redirects for non-Markdown legacy paths declared in `docs.json` [website/.vitepress/config.mts:179].

### Testing
The `website/tests/dist.test.mjs` file [website/tests/dist.test.mjs:1-91] contains tests that verify the integrity of the built website. These tests ensure:
- The build output exists [website/tests/dist.test.mjs:23].
- Both English and Chinese landing pages are built correctly [website/tests/dist.test.mjs:29-30].
- Every documentation page has both an HTML version and a raw Markdown copy [website/tests/dist.test.mjs:34-36].
- Generated navigation and assets correctly use the site base path and resolve to existing files [website/tests/dist.test.mjs:40-52].
- Legacy paths are correctly redirected [website/tests/dist.test.mjs:54-58].
- The `llms.txt` file lists every documentation page [website/tests/dist.test.mjs:62-63].
- Mermaid fences are rendered as diagrams, not code blocks [website/tests/dist.test.mjs:67-69].
- Chinese documentation preserves routes, source copies, and heading anchors [website/tests/dist.test.mjs:73-81].
- Chinese landing and top navigation link to Chinese documentation [website/tests/dist.test.mjs:85-88].

### Deployment Workflow
The deployment process is automated using GitHub Actions, defined in `.github/workflows/website.yml` [website/.github/workflows/website.yml:1-84].
The workflow is triggered on `push` to the `main` branch when changes occur in specific paths (e.g., `website/**`, `docs/**`, `contracts/**`, `docs.json`) or manually via `workflow_dispatch` [website/.github/workflows/website.yml:7-21].

The workflow consists of two main jobs:

#### 1. `build` Job
- **Runs on**: `ubuntu-24.04` or `blacksmith-2vcpu-ubuntu-2404` [website/.github/workflows/website.yml:32].
- **Timeout**: 10 minutes [website/.github/workflows/website.yml:33].
- **Permissions**: Reads repository contents and GitHub Pages API [website/.github/workflows/website.yml:35-37].
- **Steps**:
    - Checks out the repository with full history to enable last-updated dates [website/.github/workflows/website.yml:41-44].
    - Sets up Node.js environment using a custom action [website/.github/workflows/website.yml:45-47].
    - **Build and Test**: Executes `make check-website` [website/.github/workflows/website.yml:59].
        - If `PUBLISH` is true (i.e., on `main` branch push), it fetches the `html_url` from the GitHub Pages API to set `WEBSITE_URL` [website/.github/workflows/website.yml:54-57].
        - For pull requests, `WEBSITE_URL` is set to `https://minimax-ai.github.io/OpenAgentCore/` to exercise the published project path [website/.github/workflows/website.yml:51-52].
    - **Upload the site**: Uploads the built site artifacts (`website/.vitepress/dist`) if `PUBLISH` is true [website/.github/workflows/website.yml:61-64].

#### 2. `deploy` Job
- **Needs**: The `build` job to complete successfully [website/.github/workflows/website.yml:67].
- **Runs only if**: The event is not a pull request and the branch is `main` [website/.github/workflows/website.yml:68].
- **Runs on**: `ubuntu-24.04` or `blacksmith-2vcpu-ubuntu-2404` [website/.github/workflows/website.yml:69].
- **Timeout**: 10 minutes [website/.github/workflows/website.yml:70].
- **Permissions**: Writes to GitHub Pages and obtains an ID token [website/.github/workflows/website.yml:71-72].
- **Environment**: Configured for `github-pages` with a dynamic URL [website/.github/workflows/website.yml:74-76].
- **Concurrency**: Ensures only one deployment runs at a time for GitHub Pages [website/.github/workflows/website.yml:78-79].
- **Steps**:
    - **Deploy to GitHub Pages**: Uses `actions/deploy-pages@v5` to deploy the uploaded artifact [website/.github/workflows/website.yml:81-83].

To enable GitHub Pages deployment, a repository administrator must enable Pages once: **Settings → Pages → Source: GitHub Actions** [website/README.md:51].

Sources:
- `website/README.md`
- `website/package.json`
- `website/.github/workflows/website.yml`
- `website/tests/dist.test.mjs`

### Website Build and Deploy Workflow
```mermaid
graph TD
    A[Developer Pushes to main] --> B{Changes in website/, docs/, contracts/, docs.json?}
    B -- Yes --> C[GitHub Actions: website.yml Triggered]
    C --> D[Job: build]
    D --> D1[Checkout Repository (fetch-depth: 0)]
    D1 --> D2[Setup Node.js Environment]
    D2 --> D3{Is PUBLISH=true (main branch)?}
    D3 -- Yes --> D4[Fetch WEBSITE_URL from GitHub Pages API]
    D3 -- No --> D5[Set WEBSITE_URL for PR checks]
    D4 --> D6[Run make check-website (Build & Test)]
    D5 --> D6
    D6 --> D7[Build VitePress Site]
    D7 --> D8[Run writeMarkdownCopies]
    D8 --> D9[Run writeLegacyRedirects]
    D9 --> D10[Run website/tests/*.test.mjs]
    D10 --> D11{Build Successful?}
    D11 -- Yes & PUBLISH=true --> D12[Upload website/.vitepress/dist as Artifact]
    D11 -- No --> F[Build Failed]

    D12 --> E[Job: deploy]
    E --> E1[Deploy Artifact to GitHub Pages]
    E1 --> G[Website Live on GitHub Pages]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
    style D3 fill:#fff,stroke:#333,stroke-width:2px
    style D4 fill:#fff,stroke:#333,stroke-width:2px
    style D5 fill:#fff,stroke:#333,stroke-width:2px
    style D6 fill:#fff,stroke:#333,stroke-width:2px
    style D7 fill:#fff,stroke:#333,stroke-width:2px
    style D8 fill:#fff,stroke:#333,stroke-width:2px
    style D9 fill:#fff,stroke:#333,stroke-width:2px
    style D10 fill:#fff,stroke:#333,stroke-width:2px
    style D11 fill:#fff,stroke:#333,stroke-width:2px
    style D12 fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [apps/daemon/internal/cli/connect_suspend_test.go](apps/daemon/internal/cli/connect_suspend_test.go)
- [apps/daemon/internal/dispatch/executor.go](apps/daemon/internal/dispatch/executor.go)
- [apps/daemon/internal/dispatch/executor_test.go](apps/daemon/internal/dispatch/executor_test.go)
- [apps/daemon/internal/dispatch/shutdown.go](apps/daemon/internal/dispatch/shutdown.go)
- [apps/daemon/internal/dispatch/suspend.go](apps/daemon/internal/dispatch/suspend.go)
- [apps/daemon/internal/dispatch/suspend_test.go](apps/daemon/internal/dispatch/suspend_test.go)
- [contracts/agents-api/harness-onboarding.md](contracts/agents-api/harness-onboarding.md)
- [contracts/agents-api/openapi.yaml](contracts/agents-api/openapi.yaml)
- [contracts/agents-api/zh/harness-onboarding.md](contracts/agents-api/zh/harness-onboarding.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/getting-started/index.md](docs/getting-started/index.md)
- [docs/runtime-protocol.md](docs/runtime-protocol.md)
- [docs/sandbox-provider.md](docs/sandbox-provider.md)
- [docs/zh/architecture.md](docs/zh/architecture.md)
- [docs/zh/concepts.md](docs/zh/concepts.md)
- [docs/zh/getting-started/index.md](docs/zh/getting-started/index.md)
- [docs/zh/runtime-protocol.md](docs/zh/runtime-protocol.md)
- [docs/zh/sandbox-provider.md](docs/zh/sandbox-provider.md)
- [internal/agentdaemon/proto/envelope_test.go](internal/agentdaemon/proto/envelope_test.go)
- [internal/agentdaemon/proto/suspend.go](internal/agentdaemon/proto/suspend.go)
- [internal/agentdaemon/proto/version.go](internal/agentdaemon/proto/version.go)
- [packages/claude-sdk-adapter/README.md](packages/claude-sdk-adapter/README.md)
- [scripts/core-distribution-manifest.py](scripts/core-distribution-manifest.py)
- [scripts/core-distribution-manifest.test.py](scripts/core-distribution-manifest.test.py)
- [scripts/name-allowlist.json](scripts/name-allowlist.json)
- [scripts/native-harness-smoke.mjs](scripts/native-harness-smoke.mjs)
- [services/core/internal/deployment/allocations.go](services/core/internal/deployment/allocations.go)
- [services/core/internal/deployment/allocations_test.go](services/core/internal/deployment/allocations_test.go)
- [services/core/internal/deployment/suspension_pressure.go](services/core/internal/deployment/suspension_pressure.go)
- [services/core/internal/execution/runtime_compute.go](services/core/internal/execution/runtime_compute.go)
- [services/core/internal/execution/runtime_lost_compute_test.go](services/core/internal/execution/runtime_lost_compute_test.go)
- [services/core/internal/execution/runtime_replacement_test.go](services/core/internal/execution/runtime_replacement_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/retention_pressure_test.go)
- [services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go](services/core/internal/persistence/postgres/deploymentpg/suspension_pressure_test.go)
- [services/core/internal/sandbox/sandbox_provider.go](services/core/internal/sandbox/sandbox_provider.go)

</details>



This page defines key terms specific to the OpenAgentCore (OAC) codebase. Understanding these terms is crucial for navigating the architecture, implementation, and data flows within the system.

## Core

The central orchestration daemon of OpenAgentCore, implemented in Go. Core is responsible for the public API, authority, durable state, scheduling, and configuration snapshots. It manages the lifecycle of Environments, Allocations, and Sessions.

Sources:
* [contracts/agents-api/harness-onboarding.md:27-29]()
* [docs/zh/runtime-protocol.md:11-11]()
* [docs/runtime-protocol.md:11-11]()

## Runtime

The daemon that executes turns inside an Environment. The Runtime prepares capabilities and runs Turns over the Core–Runtime protocol. It owns native Executors, active Turns, transfer state, and cleanup until settlement. The Runtime is not an isolation boundary; isolation is provided by the Sandbox Provider's infrastructure.

Sources:
* [contracts/agents-api/harness-onboarding.md:29-29]()
* [docs/zh/runtime-protocol.md:11-11]()
* [docs/runtime-protocol.md:11-11]()
* [docs/sandbox-provider.md:11-11]()
* [docs/zh/sandbox-provider.md:11-11]()

## Harness

A native agent engine (e.g., Codex, Claude Code, MiniMax Code) that runs the model and tool loop. A Harness adapter translates the Runtime's Executor and Turn contract into that engine's SDK or protocol.

Sources:
* [contracts/agents-api/harness-onboarding.md:5-5]()
* [contracts/agents-api/harness-onboarding.md:31-31]()
* [docs/zh/runtime-protocol.md:9-9]()
* [docs/runtime-protocol.md:7-7]()

## Executor

A Runtime-owned native resource that can be retained between settled Turns with the same configuration. The `ExecutorFactory` interface is responsible for creating `Executor` instances.

Sources:
* [contracts/agents-api/harness-onboarding.md:61-61]()
* [apps/daemon/internal/dispatch/executor.go:19-21]()
* [apps/daemon/internal/dispatch/executor.go:23-25]()

## Turn

A single execution attempt within a Session. Core owns durable Turn records, while the Runtime owns active Turns and their lifecycle until settlement. The `Turn` interface defines the contract for executing a single turn.

Sources:
* [contracts/agents-api/harness-onboarding.md:61-61]()
* [docs/zh/runtime-protocol.md:11-11]()
* [docs/runtime-protocol.md:11-11]()

## Generation

A mechanism for fencing and rolling out new versions of nodes or deployments. Node generations ensure that only compatible Runtimes connect to Core.

Sources:
* [services/core/internal/sandbox/node/wire.go:10-10]()
* [services/core/internal/deployment/allocations.go:100-100]()

## Owner Epoch

A concept related to ownership fencing, particularly for Runtime connections. A newer connection for the same device replaces the previous one, and Core fences the owner lease, evicting old Run routes.

Sources:
* [docs/runtime-protocol.md:23-23]()
* [docs/zh/runtime-protocol.md:25-25]()

## Allocation

A Core-owned compute lease for an Environment, identified by a `Reference`. The Sandbox Provider is responsible for managing the compute resources associated with an Allocation.

Sources:
* [docs/sandbox-provider.md:10-10]()
* [docs/zh/sandbox-provider.md:11-11]()
* [services/core/internal/deployment/allocations.go:20-20]()

## Compute Incarnation

A specific instance of compute resources. Operations like `Initial`, `NewCompute`, `GetCompute`, `Suspend`, `Resume`, `ResumeCompute`, `KillCompute`, and `DeleteSnapshot` deal with exact compute incarnations, capture, and restore.

Sources:
* [docs/sandbox-provider.md:49-49]()
* [docs/zh/sandbox-provider.md:50-50]()
* [services/core/internal/execution/runtime_compute.go:26-33]()

## Enrollment Token

A token used by nodes to enroll with Core, allowing them to register as available compute capacity.

Sources:
* [docs/getting-started/nodes.md:1-1]() (implied)

## Control/Offline Archive

Distribution artifacts that package OpenAgentCore components for deployment. The `core-distribution-manifest.py` script is involved in verifying and packaging these artifacts.

Sources:
* [scripts/core-distribution-manifest.py:2-2]()
* [scripts/core-distribution-manifest.py:35-35]()

## Core Key

A master key used for administrative access to Core, typically for signing into the Web console and configuring the system. It is distinct from Project API keys and Runtime credentials.

Sources:
* [docs/zh/runtime-protocol.md:17-17]()
* [docs/runtime-protocol.md:15-15]()

## Readiness Code

A status code indicating the readiness of a component, particularly nodes or Runtimes.

Sources:
* [services/core/internal/deployment/allocations.go:100-100]() (implied by `NodeReadinessCode`)

## Quiescence

A state where a Runtime daemon is temporarily suspended or paused, often to release compute resources. Core can request a Runtime to quiesce, and the Runtime responds with an acknowledgement.

Sources:
* [services/core/internal/execution/runtime_compute.go:154-154]()
* [internal/agentdaemon/proto/suspend.go:10-10]()
* [apps/daemon/internal/dispatch/suspend.go:10-10]()

## Preparation Handle

An internal identifier used during the preparation phase of a Runtime or Executor. It's part of the `Envelope.id` for prepare, start, release, and status messages.

Sources:
* [docs/runtime-protocol.md:87-87]()
* [docs/zh/runtime-protocol.md:88-88]()

## Name Guard

A mechanism to enforce naming conventions and prevent the use of retired or disallowed identifiers within the codebase. The `scripts/name-allowlist.json` file defines the regular expressions for allowed names.

Sources:
* [scripts/name-allowlist.json:1-1]()
* [scripts/name-allowlist.json:33-35]()
* [CONTRIBUTING.md:140-140]() (implied by "naming" in the title)

### Name Guard Allowlist Structure

The `name-allowlist.json` file contains a list of objects, each specifying a `path` (a glob pattern for files), a `regex` (the pattern to allow), and a `reason` for the allowance. This ensures that specific historical or external names can be used where necessary without violating general naming rules.

```mermaid
graph TD
    A[scripts/name-allowlist.json] --> B{List of Allowlist Entries}
    B --> C{Entry 1}
    B --> D{Entry 2}
    C --> C1[path: "glob/pattern/*"]
    C --> C2[regex: "regular expression"]
    C --> C3[reason: "Explanation for allowance"]
    D --> D1[path: "*"]
    D --> D2[regex: "another regex"]
    D --> D3[reason: "Another explanation"]
```

Sources:
* [scripts/name-allowlist.json:1-3]()

## Core-Runtime Protocol

The communication protocol between the Core service and the Runtime daemon. This protocol defines the meaning and order of messages exchanged over a WebSocket connection, including capability declarations, heartbeats, and execution commands. The wire types and validators are defined in `internal/agentdaemon/proto`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CoreRuntimeProtocol["Core-Runtime Protocol"]
    end

    subgraph "Code Entity Space"
        CoreService[services/core]
        RuntimeDaemon[apps/daemon]
        ProtoPackage[internal/agentdaemon/proto]
        RuntimeGateway[services/core/internal/runtimegateway]
        Dispatcher[apps/daemon/internal/dispatch]

        NL_CoreRuntimeProtocol --> ProtoPackage
        CoreService -- "Uses" --> RuntimeGateway
        RuntimeGateway -- "Implements" --> ProtoPackage
        RuntimeDaemon -- "Uses" --> Dispatcher
        Dispatcher -- "Implements" --> ProtoPackage
    end

    style NL_CoreRuntimeProtocol fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
* [docs/runtime-protocol.md:4-5]()
* [docs/zh/runtime-protocol.md:7-7]()
* [AGENTS.md:35-35]()

## Harness Adapter

A component within the Runtime daemon that translates the Runtime's Executor and Turn contract into a native agent engine's SDK or protocol. Each Harness (e.g., Codex, Claude Code, MiniMax Code) has its own adapter.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_HarnessAdapter["Harness Adapter"]
    end

    subgraph "Code Entity Space"
        RuntimeDaemon[apps/daemon]
        HarnessInterface[apps/daemon/internal/agent/harness.go]
        CodexAdapter[apps/daemon/internal/agent/codex]
        ClaudeAdapter[apps/daemon/internal/agent/claude]
        MiniMaxAdapter[apps/daemon/internal/agent/minimax]

        NL_HarnessAdapter --> HarnessInterface
        HarnessInterface -- "Implemented by" --> CodexAdapter
        HarnessInterface -- "Implemented by" --> ClaudeAdapter
        HarnessInterface -- "Implemented by" --> MiniMaxAdapter
        RuntimeDaemon -- "Uses" --> HarnessInterface
    end

    style NL_HarnessAdapter fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
* [contracts/agents-api/harness-onboarding.md:5-5]()
* [contracts/agents-api/harness-onboarding.md:40-40]()
* [AGENTS.md:36-36]()

## Sandbox Provider

An interface (`SandboxProvider`) that supplies the outer compute environment for a Runtime daemon and the bounded bootstrap process to start that daemon. Examples include `microsandbox`, Docker, and E2B.

Sources:
* [docs/sandbox-provider.md:5-5]()
* [docs/zh/sandbox-provider.md:7-7]()
* [AGENTS.md:32-32]()

## Readiness Diagnostics

Checks performed to determine if a node or Runtime is ready to accept work. This includes verifying capabilities and ensuring the bootstrap process is complete.

Sources:
* [docs/sandbox-provider.md:69-69]() (implied by `BootstrapComplete` and `running` state)
* [docs/zh/sandbox-provider.md:70-70]() (implied by `BootstrapComplete` and `running` state)

## Control Archive

A distribution artifact containing the Core service and related components.

Sources:
* [scripts/core-distribution-manifest.py:35-35]() (implied by `BUNDLED_DOCS` and `BUNDLED_FILES` for distribution)

## Offline Archive

Similar to a Control Archive, but specifically designed for offline installation or operation, often including bundled documentation and assets.

Sources:
* [scripts/core-distribution-manifest.py:35-35]() (implied by `BUNDLED_DOCS` and `BUNDLED_FILES` for distribution)