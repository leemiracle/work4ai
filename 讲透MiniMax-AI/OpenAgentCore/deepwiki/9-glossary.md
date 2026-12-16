<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 9 Glossary · fetched 2026-12-14 -->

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