<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 4 Runtime Daemon and Harnesses (apps/daemon) · fetched 2026-12-14 -->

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

