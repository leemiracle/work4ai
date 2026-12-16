<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 11 Hosted Agent Infrastructure · fetched 2026-11-16 -->

# Hosted Agent Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-ENTERPRISE](LICENSE-ENTERPRISE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [apps/web/src/ee/LICENSE](apps/web/src/ee/LICENSE)
- [packages/api/src/ee/LICENSE](packages/api/src/ee/LICENSE)
- [packages/api/src/licensing/ee-boundary.test.ts](packages/api/src/licensing/ee-boundary.test.ts)
- [packages/api/src/routes/runner.ts](packages/api/src/routes/runner.ts)
- [packages/api/src/services/watch-fire-service.test.ts](packages/api/src/services/watch-fire-service.test.ts)
- [packages/api/src/services/watch-fire-service.ts](packages/api/src/services/watch-fire-service.ts)

</details>



The Hosted Agent Infrastructure forms the core execution plane in OneCLI, orchestrating the managed lifecycle, runtime supervision, secure access, and communication protocols for sandboxed AI agents. This infrastructure is designed for secure, isolated, and controlled execution of agents, with an emphasis on **outbound-only** connectivity from the runner side, allowing easy deployment behind NATs or restricted environments without inbound port exposure [README.md:81-81]().

This page provides a high-level overview of the hosted agent components and their interactions. Detailed design, implementation, and protocol specifics are covered in linked child pages.

---

## Architecture Overview

The agent execution plane encompasses multiple cooperating services and runtime components. These are logically grouped into:

- The **Runner Service**: outbound daemon managing sandbox lifecycle and control plane communication.
- The **Sandbox Supervisor**: in-container agent runtime supervisor handling turn execution and process management.
- The **SSH Terminator**: inbound SSH front door transforming connections into sandbox exec sessions.
- The **Channel Adapter**: messaging platform bridge (notably Slack) for agent interaction.
- The **Agent Protocol**: shared interface and wire format specification enabling coordination among these components.

### Hosted Agent Infrastructure Components

```mermaid
graph TD
  subgraph ControlPlane["API Server (Control Plane)"]
    API["apps/api-server"]
  end

  subgraph ExecutionPlane["Execution Plane"]
    Runner["apps/runner"]
    Terminator["apps/ssh-terminator"]
    ChannelAdapter["apps/channel-adapter"]
  end

  subgraph Sandbox["Agent Sandbox"]
    Supervisor["apps/sandbox-supervisor"]
    Harness["Agent Runtime (e.g., jcode)"]
  end

  %% Interactions
  Runner -->|Polls Due Work Queue| API
  Runner -->|Manages Sandboxes Lifecycle| Supervisor
  Terminator -->|SSH Exec Access| Supervisor
  Supervisor -->|Harness Interface| Harness
  ChannelAdapter -->|Handles Slack Events| API
```

**Brief mappings from natural language to code entities:**

- **Runner:** `apps/runner` — responsible for polling control plane, starting and managing sandboxes.
- **Sandbox Supervisor:** `apps/sandbox-supervisor` — runs inside sandboxes, provides harness interface for runtime.
- **SSH Terminator:** `apps/ssh-terminator` — manages SSH sessions, handles short-lived certificates.
- **Channel Adapter:** `apps/channel-adapter` — Slack daemon managing agent Slack apps.
- **API Server:** `apps/api-server` — control plane owning the database and work queue.

Sources: [README.md:91-97](), [apps/sandbox-supervisor/src/supervisor.ts:44-62](), [packages/api/src/routes/runner.ts:1-180](), [apps/ssh-terminator/src/backend/types.ts:1-119]()

---

## Core Components Overview

### Runner Service

The **Runner** is the outbound-only daemon that orchestrates the sandbox containers for agents. It polls the control plane API server for due work items via the work queue, activates agent sandboxes by starting, parking, or reaping containers, and manages installation fingerprints for efficient updates. The runner does not serve any inbound connections, making it suitable for secure environments with no exposed network ports [README.md:94-94](), [packages/api/src/routes/runner.ts:120-180]().

It authenticates using short-lived runner tokens (prefixed `rnr_`) and handles heartbeats, work claiming, and event reporting through the control plane’s runner routes. It never directly accesses the core database; its source of truth is the control plane API [packages/api/src/routes/runner.ts:130-154]().

For detailed behavior about polling, sandbox lifecycle management, and RBAC concepts, see [Runner Service](#11.1).

---

### Sandbox Supervisor

Each sandbox container runs a **Sandbox Supervisor**, which embodies a vendor-neutral harness interface that abstracts the runtime environment. The supervisor:

- Handles turn-based execution requests delivered by the runner.
- Maintains isolated conversation sessions to ensure context boundaries between parallel conversations [apps/sandbox-supervisor/src/supervisor.conversations.test.ts:21-24]().
- Manages process lifecycles such as long-running background tasks (`process_start`, `process_watch`), capabilities, and provider refusal logic [apps/sandbox-supervisor/src/processes/manager.ts:17-41]().

The supervisor communicates with the actual agent runtime harness (e.g., the `jcode` runtime adapter), forwarding execution commands and relaying events. It is the core component that interprets and executes agent turns within the isolated container environment [apps/sandbox-supervisor/src/supervisor.ts:44-62]().

For the full supervision logic including turn steering, memory & skill synchronization, see [Sandbox Supervisor](#11.2).

---

### SSH Terminator

The **SSH Terminator** provides a secure SSH access front door into agents’ sandboxes. It issues short-lived SSH certificates via the `@onecli/ssh-cert` package, authenticating and authorizing SSH sessions efficiently [README.md:96-96]().

This component bridges SSH connections into the sandbox environment using pluggable substrate backends:

- `docker exec` for Docker container sandboxes.
- Kubernetes API `pods/exec` for Kubernetes managed sandboxes.

The terminator routes shell stdin/stdout bidirectionally between the user and the supervisor inside the sandbox, running the agent’s runtime shell interactively.

```mermaid
sequenceDiagram
    participant User as "SSH Client"
    participant Terminator as "ssh-terminator"
    participant Backend as "Backend (docker exec / kube exec)"
    participant Supervisor as "Sandbox Supervisor"

    User->>Terminator: Connect (Cert + Grant)
    Terminator->>Terminator: Resolve session context (`Resolver.open()` [src/backend/types.ts:32])
    Terminator->>Backend: Start exec session (`buildKubeGuestCommand()` [src/backend/kube/exec-backend.ts:31])
    Backend->>Supervisor: Pipe stdin/stdout
    Supervisor->>User: Interactive Shell
```

For technical details on user identity dropping, short-lived cert management, exec backends, and session records, see [SSH Terminator](#11.3).

---

### Channel Adapter (Slack Integration)

The **Channel Adapter** is the dedicated daemon responsible for integrating platform-neutral messaging channels, initially implemented for Slack. It:

- Runs one adapter instance per agent to maintain a separate Slack app identity.
- Manages Slack Socket Mode events, mirrors messages into agent conversations, and handles approval cards for human-in-the-loop workflows.
- Communicates with the API server to synchronize state and deliveries [README.md:97-97]().

This daemon operates without a backing database (stateless) and focuses on real-time event handling and forwarding.

For the mirror system architecture, channel-specific logic, and approval cards, see [Channel Adapter Daemon](#12.2).

---

### Agent Protocol

The **Agent Protocol** is implemented in the `@onecli/agent-protocol` package and defines the unified interface, wire format, and type schemas shared by all hosted agent components:

- Harness interfaces connecting supervisor and runtimes.
- Runner wire protocol for polling, heartbeats, event delivery.
- Turn events and channel wire types.
- Failure codes and transport semantics [apps/sandbox-supervisor/src/supervisor.ts:1-15](), [packages/api/src/routes/runner.ts:1-180]().

It ensures consistent communication and semantic alignment across processes, enabling multi-service orchestration of agent workloads.

For a deep dive into protocol types, event handling, and transport mechanisms, see [Agent Protocol](#11.4).

---

## Summary of Relations and Dataflow

```mermaid
graph TD
  RunnerDaemon["Runner Service (`apps/runner`)"]
  API["API Server (Control Plane)"]
  Supervisor["Sandbox Supervisor (`apps/sandbox-supervisor`)"]
  RuntimeHarness["Agent Runtime Harness (e.g., `jcode`)"]
  SSHTerminator["SSH Terminator (`apps/ssh-terminator`)"]
  ChannelAdapter["Channel Adapter (`apps/channel-adapter`)"]

  RunnerDaemon-- "Polls /runner/work" --> API
  RunnerDaemon-- "Start/Park/Reap Sandboxes" --> Supervisor
  Supervisor-- "Communicate Harness Commands" --> RuntimeHarness
  SSHTerminator-- "Exec SSH Sessions" --> Supervisor
  ChannelAdapter-- "Slack Events & Approvals" --> API
```

This schema shows how the runner service acts as the work coordinator by polling the control plane, managing sandbox lifecycles and starting supervisors within sandboxes. Supervisors coordinate workloads with the underlying harness runtime. Users interact via SSH sessions managed by the ssh-terminator, while channel adapter daemons interface agents with Slack.

---

## Navigation to Child Pages

For detailed architecture, implementation, and APIs, see:

- [Runner Service](#11.1): Polling model, sandbox lifecycle, fingerprints, RBAC.
- [Sandbox Supervisor](#11.2): Harness interface, turn execution, process management.
- [SSH Terminator](#11.3): SSH certificates, exec backends, session handling.
- [Agent Protocol](#11.4): Shared wire protocol, event formats, transport contracts.

---

# References

- [README.md:81-97]()
- [apps/sandbox-supervisor/src/supervisor.ts:1-62]()
- [packs/api/src/routes/runner.ts:1-180]()
- [apps/ssh-terminator/src/backend/types.ts:1-119]()
- [apps/ssh-terminator/src/backend/kube/exec-backend.ts:31-46]()

---

*This page is part of the OneCLI technical documentation. It provides a structured overview of the hosted agent execution infrastructure and serves as the parent for detailed subpages describing each component.*

---

