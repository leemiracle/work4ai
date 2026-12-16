<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [assets/onecli-architecture-dark.svg](assets/onecli-architecture-dark.svg)
- [assets/onecli-architecture-light.svg](assets/onecli-architecture-light.svg)
- [assets/onecli-flow-dark.gif](assets/onecli-flow-dark.gif)
- [assets/onecli-flow-light.gif](assets/onecli-flow-light.gif)
- [assets/onecli-logo-dark.gif](assets/onecli-logo-dark.gif)
- [assets/onecli-logo-light.gif](assets/onecli-logo-light.gif)
- [package.json](package.json)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql](packages/db/prisma/migrations/20260319221801_add_connected_service_and_audit_log/migration.sql)
- [packages/db/src/index.ts](packages/db/src/index.ts)

</details>



This page provides a high-level introduction to OneCLI v2, a platform for running sandboxed AI agents as a team [README.md:40-42](). It combines a Rust credential-injection gateway [README.md:93-93](), Next.js web dashboard [README.md:91-91](), Hono API control plane [README.md:92-92](), and a hosted agent execution plane [README.md:83-84]() into a unified team-scale architecture.

For a detailed tour of the project layout, see [Repository Map](#1.1). For details on the dual-licensing model and enterprise boundaries, see [Editions and Open-Core Licensing](#1.2).

Sources: [README.md:40-43](), [README.md:83-93]()

## Purpose

OneCLI acts as a secure harness that provides agents with a sandboxed environment, managed identity, and a credential injection gateway [README.md:42-43](). Instead of hardcoding API keys into agent environments, developers store credentials once in OneCLI. The gateway injects them transparently into outbound requests, ensuring agents never see the actual secrets [README.md:42-43]().

**Key Value Propositions:**
*   **Security**: Agents work in isolated sandboxes; the gateway swaps placeholder keys for real credentials at request time, meaning keys never leave the platform [README.md:42-43]().
*   **Team Multiplayer**: Provision agents based on company identity (IdP), allowing everyone in a workspace to have their own sandboxed agent [README.md:63-64]().
*   **Human-in-the-Loop**: Deterministic approval cards in the dashboard or Slack for sensitive actions like sending emails or deleting tickets [README.md:66-66]().
*   **Durable Agents**: Agents possess persistent memory, skills, schedules, and a dedicated filesystem/shell [README.md:71-79]().

Sources: [README.md:42-43](), [README.md:63-67](), [README.md:71-79]()

## Core Architecture

OneCLI v2 uses a distributed, split-service architecture to support hosted agents and team-scale orchestration [CHANGELOG.md:57-57]().

### System Components Diagram

The following diagram maps natural language system roles to the exact code entities and application directories in the monorepo.

```mermaid
graph TB
    subgraph "Control_Plane" ["Control Plane"]
        Web["Web Dashboard apps/web"]
        API["API Server apps/api-server"]
        DB["Database packages/db"]
    end

    subgraph "Execution_Plane" ["Execution Plane"]
        Runner["Runner apps/runner"]
        Sandbox["Agent Sandbox"]
        Supervisor["Sandbox Supervisor apps/sandbox-supervisor"]
        Gateway["Rust Gateway apps/gateway"]
    end

    subgraph "Access_Layer" ["Access Layer"]
        SSH["SSH Terminator apps/ssh-terminator"]
        Slack["Channel Adapter apps/channel-adapter"]
    end

    Web -->|"Manage"| API
    API -->|"ORM"| DB
    Runner -->|"Polls"| API
    Runner -->|"Orchestrates"| Sandbox
    Sandbox -->|"Contains"| Supervisor
    Sandbox -->|"HTTPS Egress"| Gateway
    Gateway -->|"Verify Grants"| API
    Slack -->|"Mirror Chat"| API
    SSH -->|"Bridge Exec"| Sandbox
```
**Diagram: Component Interaction and Code Entities**

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Web Dashboard** | `apps/web` | Next.js interface for managing agents, memory, skills, and connections [README.md:91-91](). |
| **API Server** | `apps/api-server` | Control plane owning the database, conversation state, and work queue [README.md:92-92](). |
| **Rust Gateway** | `apps/gateway` | High-performance proxy that intercepts requests and injects credentials [README.md:93-93](). |
| **Runner** | `apps/runner` | Outbound-only daemon that manages the lifecycle (start/park/reap) of agent sandboxes [README.md:94-94](). |
| **Supervisor** | `apps/sandbox-supervisor` | Process running inside the sandbox implementing a vendor-neutral harness interface [README.md:95-95](). |
| **SSH Terminator** | `apps/ssh-terminator` | Handles SSH connections with short-lived certificates, bridging into sandboxes [README.md:96-96](). |
| **Channel Adapter** | `apps/channel-adapter` | Slack daemon managing one Slack app per agent [README.md:97-97](). |

Sources: [README.md:91-97](), [CHANGELOG.md:57-57]()

## Data Flow: Request Lifecycle

The primary function of the OneCLI Gateway is on-demand credential injection [README.md:78-78]().

```mermaid
sequenceDiagram
    participant Agent as "Agent Sandbox"
    participant Gateway as "Rust Gateway apps/gateway"
    participant API as "API Server apps/api-server"
    participant Vault as "Secret Store / External Vault"
    participant Remote as "External API e.g. GitHub"

    Agent->>Gateway: HTTPS Request Proxy-Auth: AgentToken
    Note over Gateway: MITM Interception
    Gateway->>API: Resolve Credentials Host: api.github.com
    API->>Vault: Fetch/Decrypt AES-256-GCM
    Vault-->>API: Decrypted Secret
    API-->>Gateway: Injection Config Header: Authorization
    Note over Gateway: Injects Bearer Secret
    Gateway->>Remote: Final Request
    Remote-->>Gateway: 200 OK
    Gateway-->>Agent: 200 OK
    Gateway->>API: Log Activity Event
```
**Diagram: Credential Resolution and Injection Flow**

1.  **MITM Interception**: The Rust gateway intercepts outbound traffic using MITM for HTTPS [README.md:93-93]().
2.  **Authentication**: Agents authenticate with the gateway using access tokens via `Proxy-Authorization` headers [README.md:93-93]().
3.  **Grants & Policy**: The gateway enforces **Agent Grants** (per-agent credential access) and unified **Policy Rules** [CHANGELOG.md:71-71](), [CHANGELOG.md:112-112]().
4.  **Injection**: Secrets are decrypted at request time and injected as headers, query parameters, or URL path segments [README.md:98-98](), [CHANGELOG.md:137-137]().

Sources: [README.md:93-98](), [CHANGELOG.md:71-71](), [CHANGELOG.md:112-112](), [CHANGELOG.md:137-137]()

## Key Concepts

### Secret Management
Secrets are encrypted at rest using **AES-256-GCM** via `SECRET_ENCRYPTION_KEY` [README.md:98-98]().
*   **Host/Path Patterns**: Secrets are matched to requests based on specific target URLs [README.md:98-98]().
*   **External Vaults**: Support for on-demand injection from Bitwarden or 1Password [README.md:78-78]().

### Agent Management & Grants
OneCLI uses a granular **Agent Grants** model that governs per-agent access [CHANGELOG.md:71-71]().
*   **Identity**: Agents are provisioned per person, integrated with company IdPs [README.md:63-64]().
*   **Isolation**: Every agent runs in a sandboxed environment with its own isolated filesystem [README.md:73-73]().

### Hosted Agent Infrastructure
The execution plane is designed for flexibility across local and cloud environments [README.md:81-81]().
*   **Outbound Runner**: The `apps/runner` holds no inbound ports and can run behind NAT, in VPCs, or on a laptop [README.md:81-81]().
*   **Pluggable Backend**: The `apps/ssh-terminator` uses a pluggable substrate to bridge into Docker or Kubernetes sandboxes [README.md:96-96]().

### Channels & Slack Integration
OneCLI provides chat-native interaction [README.md:79-79]().
*   **Channel Adapter**: Mirrors conversation state between the control plane and Slack [README.md:97-97]().
*   **Approval Cards**: Interactive cards allow humans to approve or deny specific agent actions directly within the chat thread [CHANGELOG.md:49-49]().

Sources: [README.md:63-81](), [README.md:96-98](), [CHANGELOG.md:49-49](), [CHANGELOG.md:71-71]()

---

## Child Pages

- **[Repository Map](#1.1)**: Detailed directory tour of `apps/`, `packages/`, `docker/`, and `scripts/`.
- **[Editions and Open-Core Licensing](#1.2)**: Cloud vs. on-premises editions, the Apache-2.0 / Enterprise dual license, and the automated `ee/` boundary enforcement tests.

---

