<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 3 Agent Harness Integrations · fetched 2026-11-19 -->

# Agent Harness Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/binaryutil/binaryutil.go](backend/internal/adapters/agent/binaryutil/binaryutil.go)
- [backend/internal/adapters/agent/binaryutil/binaryutil_test.go](backend/internal/adapters/agent/binaryutil/binaryutil_test.go)
- [backend/internal/adapters/agent/goose/auth.go](backend/internal/adapters/agent/goose/auth.go)
- [backend/internal/adapters/agent/goose/goose.go](backend/internal/adapters/agent/goose/goose.go)
- [backend/internal/adapters/agent/goose/goose_test.go](backend/internal/adapters/agent/goose/goose_test.go)
- [backend/internal/adapters/agent/goose/install.go](backend/internal/adapters/agent/goose/install.go)
- [backend/internal/adapters/agent/hooksjson/hooksjson_test.go](backend/internal/adapters/agent/hooksjson/hooksjson_test.go)
- [backend/internal/ports/agent.go](backend/internal/ports/agent.go)
- [backend/internal/service/agent/catalog_test.go](backend/internal/service/agent/catalog_test.go)
- [backend/internal/service/agent/service.go](backend/internal/service/agent/service.go)

</details>



This section provides a high-level overview of how coding agents are modeled and integrated within the Orchestrator.inc system. It covers the conceptual model of agents as harnessed command-line interfaces, coordination of their readiness and lifecycle, and their interaction with prompt delivery and authentication mechanisms. Detailed technical information and concrete adapter implementations, as well as protocol drivers and model management, are delegated to specialized child pages.

---

## Purpose and Scope

The "Agent Harness Integrations" act as the core integration layer where coding AI agents—such as Claude Code, Codex, and others—are modeled as harnessed command-line processes (agent harnesses) that can be launched, restored, monitored, and communicated with via a uniform interface.

This parent section introduces the:
- Contract that all agent adapters must implement (`ports.Agent` interface).
- Orchestration and cataloging of agents for readiness and model metadata.
- Coordination of authentication status and binary installation detection.
- The relationship of adapters with chat protocol drivers and the broader model and account management systems.

For detailed descriptions and in-depth technical information, see the child pages:
- [Agent Adapters Catalog](#3.1)
- [Chat Drivers (ACP & Codex App Server)](#3.2)
- [Model Catalog, Pricing & Accounts](#3.3)

---

## 3.1 Agent Adapters: Modeling Coding Agents as Harnesses

Coding agents are modeled as CLI processes wrapped and managed by **agent adapters**. Each adapter implements the `Agent` interface defined in `backend/internal/ports/agent.go`. This interface specifies how to:

- Obtain agent-specific configuration schema exposed in the application (`GetConfigSpec`).
- Build a command-line invocation to launch or restore an agent session (`GetLaunchCommand`, `GetRestoreCommand`).
- Define prompt delivery strategies (inline at launch vs. after session start).
- Inject or merge lifecycle hooks into agent workspaces (`GetAgentHooks`).
- Retrieve runtime session metadata (`SessionInfo`).

### Key Concepts of the `Agent` interface:

```go
type Agent interface {
    GetConfigSpec(ctx context.Context) (ConfigSpec, error)
    GetLaunchCommand(ctx context.Context, cfg LaunchConfig) (cmd []string, err error)
    GetPromptDeliveryStrategy(ctx context.Context, cfg LaunchConfig) (PromptDeliveryStrategy, error)
    GetAgentHooks(ctx context.Context, cfg WorkspaceHookConfig) error
    GetRestoreCommand(ctx context.Context, cfg RestoreConfig) (cmd []string, ok bool, err error)
    SessionInfo(ctx context.Context, session SessionRef) (info SessionInfo, ok bool, err error)
}
```

Several optional interfaces support capabilities like authentication probing (`AgentAuthChecker`), launch-time credential validation (`AgentLaunchAuthValidator`), and binary presence and resolution caching (`AgentBinaryResolver`, `AgentBinaryPresenceResolver`).

This model ensures all coding agents conform to a standardized lifecycle amenable to session management, authentication handling, prompt injection, and adapter registry coordination.

#### Binary Resolution and Readiness

Adapters rely on a standardized binary resolution mechanism—centralized in the `binaryutil` package—which attempts to locate the agent CLI binary on the user’s machine either via the environment PATH or from well-known install locations for the platform. Adapters may perform identity validation on found binaries to avoid false matches.

Agents also expose readiness coordination objects to manage installed states, authentication, and model catalog freshness, ensuring that the system is aware of the real-time availability and status of each harnessed agent.

---

## 3.2 Chat Drivers: Protocols and Conversation Mapping

The communication with agents over established chat protocols is abstracted via **chat drivers**. These drivers implement handling of conversation lifecycle, message history mapping, and runtime orchestration specific to protocols like ACP (Agent Communication Protocol) or Codex App Server.

This layer bridges the prompt and conversation model of the backend with the low-level textual message streams and session states of the actual agent processes.

---

## 3.3 Model Catalog, Pricing, and Account Management

Agent integrations also encompass cataloging and managing the many available underlying AI models. This includes handling:

- A persistent and cached **model catalog** describing models an agent can use.
- Pricing catalog JSON manifests detailing cost and quota information.
- Collecting and accounting usage per session and user.
- Managing agent-specific accounts (e.g., for Codex), including credentials, authentication lifecycle, and account switching.

Together these catalogs and account management subsystems equip the orchestrator to select appropriate agents and models based on user context, usage, and pricing considerations.

---

## Integration Overview Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
  NL[Natural Language Space]
  CE[Code Entity Space]

  NL -->|Agent user config| CE[ports.Agent interface in backend/internal/ports/agent.go]
  NL -->|Agent CLI Discovery| CE[binaryutil.ResolveBinary in backend/internal/adapters/agent/binaryutil]
  NL -->|Prompt injection| CE[Agent.GetPromptDeliveryStrategy and SessionManager]

  subgraph Agent Harness Layer
    portsAgent["ports.Agent interface"]
    binaryUtil["binaryutil package (ResolveBinary)"]
    agentHooks["hooksjson Manager (Agent Hooks)"]
  end

  subgraph Chat Driver Layer
    chatDrivers["ACP driver, Codex app-server driver"]
  end

  subgraph Model and Account Layer
    modelCatalog["Model Catalog Cache and Discoverer"]
    codexAccounts["CodexAccountManager and SwitchCoordinator"]
  end

  CE -->|Adapter registry (agentregistry.Harnessed)| agentAdapters["Agent Adapters Catalog (#3.1)"]

  modelCatalog --> codexAccounts
  portsAgent --> chatDrivers
  agentAdapters --> chatDrivers
  chatDrivers --> modelCatalog

  style NL fill:#f9f,stroke:#333,stroke-width:2px
  style CE fill:#bbf,stroke:#333,stroke-width:2px
```

---

## How These Layers Interrelate

- The **Agent Adapters Catalog** (#3.1) contains concrete implementations of the `ports.Agent` interface, each wrapping a provider's CLI agent with strategies for launching, restoring, and authenticating.

- The **Chat Drivers** (#3.2) translate conversations into a protocol the agents understand and handle the mapping of histories and sessions between the backend and the native agent runtime.

- The **Model Catalog & Accounts** (#3.3) maintain the data about which models agents can use at any time, how to price and quota them, and manage account credentials tied to individual agents or users.

Together, these components form the **Agent Harness Integrations** subsystem that enables users to work seamlessly with multiple coding AI providers under a unified orchestration.

---

## Summary Table of Core Integration Concepts

| Concept                      | Description                                                                                   | Key Code Artifacts                                |
| ---------------------------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Agent Interface              | Contract for all CLI coding agent adapters                                                   | `ports.Agent` (backend/internal/ports/agent.go)  |
| Binary Resolution           | Unified search for installed binaries via PATH and known installation locations              | `binaryutil.ResolveBinary` (backend/internal/adapters/agent/binaryutil) |
| Agent Lifecycle Hooks       | Inject AO lifecycle hooks into agent workspaces to track sessions                            | `hooksjson.Manager` (backend/internal/adapters/agent/hooksjson)         |
| Authentication Probes       | Local probes and launch-time validation of credential status                                 | `AgentAuthChecker` and `AgentLaunchAuthValidator` interfaces            |
| Model Catalog Management    | Persistent catalog, background model refresh, cache coordination                             | `agent.Service` (backend/internal/service/agent/service.go)              |
| Chat Drivers                | Protocol drivers handling conversation multiplexing and message mapping to native agents    | Referenced in Chat Drivers (#3.2) child page                             |
| Model Catalog & Pricing     | Manifest JSONs listing available models and related cost/pricing info                        | Referenced in Model Catalog (#3.3) child page                            |
| Account Management          | Handling user and project credentials, session accounting, and account switching mechanisms | Referenced in Model Catalog (#3.3) child page                            |

---

## Related Pages

For deeper technical insights, code examples, and implementation details, see:

- [Agent Adapters Catalog](#3.1) — Detailed explanation of the ports.Agent interface, the adapter registry, and per-agent adapters including Claude Code, Codex, Goose, and others. Covers authentication probes and install plans.

- [Chat Drivers (ACP & Codex App Server)](#3.2) — Discussion of chat protocol drivers responsible for managing conversation state and bridging with agent protocols. Includes ACP protocol driver and Codex app-server integration.

- [Model Catalog, Pricing & Accounts](#3.3) — Explanation of the model catalog system, pricing manifests, usage data collection, and Codex account management subsystems.

---

# References / Sources

- `backend/internal/ports/agent.go:1-137` — Agent interface definition and error types.
- `backend/internal/service/agent/service.go:1-179` — Agent catalog service, readiness coordination, model discovery.
- `backend/internal/adapters/agent/goose/goose.go:1-171` — Example agent adapter implementation (Goose).
- `backend/internal/adapters/agent/binaryutil/binaryutil.go:1-203` — Binary resolution utilities shared across adapter implementations.
- `backend/internal/adapters/agent/goose/auth.go:1-147` — Authentication probe example in Goose adapter.
- `backend/internal/service/agent/catalog_test.go:1-240` — Tests illustrating model catalog freshness and agent readiness coordination.

---

This overview establishes how the Orchestrator backend models and integrates diverse coding assistant agents using a consistent harnessing abstraction, supported by robust binary resolution, authentication checks, lifecycle hooks, plus adjacent chat protocol drivers and model/account management layers. Visit the child pages for concrete implementation details and examples.

---

