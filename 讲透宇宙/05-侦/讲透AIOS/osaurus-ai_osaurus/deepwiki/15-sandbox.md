<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 15 Sandbox · fetched 2026-11-16 -->

# Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Services/FeatureTelemetry.swift](Packages/OsaurusCore/Services/FeatureTelemetry.swift)
- [Packages/OsaurusCore/Services/Sandbox/SandboxAgentProvisioner.swift](Packages/OsaurusCore/Services/Sandbox/SandboxAgentProvisioner.swift)
- [Packages/OsaurusCore/Services/Sandbox/SandboxStartupMetrics.swift](Packages/OsaurusCore/Services/Sandbox/SandboxStartupMetrics.swift)
- [Packages/OsaurusCore/Services/Sandbox/SandboxToolRegistrar.swift](Packages/OsaurusCore/Services/Sandbox/SandboxToolRegistrar.swift)
- [Packages/OsaurusCore/Services/TelemetryService.swift](Packages/OsaurusCore/Services/TelemetryService.swift)
- [Packages/OsaurusCore/Tests/Common/ThemedAlertCenterTests.swift](Packages/OsaurusCore/Tests/Common/ThemedAlertCenterTests.swift)
- [Packages/OsaurusCore/Tests/Sandbox/SandboxDefaultEnablementTests.swift](Packages/OsaurusCore/Tests/Sandbox/SandboxDefaultEnablementTests.swift)
- [Packages/OsaurusCore/Tests/Sandbox/SandboxStartupMetricsTests.swift](Packages/OsaurusCore/Tests/Sandbox/SandboxStartupMetricsTests.swift)
- [Packages/OsaurusCore/Tests/Telemetry/FeatureTelemetryEventTests.swift](Packages/OsaurusCore/Tests/Telemetry/FeatureTelemetryEventTests.swift)
- [Packages/OsaurusCore/Utils/DebugLog.swift](Packages/OsaurusCore/Utils/DebugLog.swift)
- [Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift](Packages/OsaurusCore/Views/Common/ThemedAlertDialog.swift)
- [docs/SANDBOX.md](docs/SANDBOX.md)
- [docs/TELEMETRY.md](docs/TELEMETRY.md)

</details>



The Osaurus Sandbox provides isolated code execution environments designed to allow autonomous agents to run arbitrary shell commands, install system dependencies (`apk`, `pip`, `npm`), and manipulate workspace files without compromising the macOS host [docs/SANDBOX.md:1-6](). Osaurus supports two primary isolation boundaries: a lightweight **Alpine Linux VM** backed by Apple's `Virtualization.framework` and the `Containerization` framework, and a native **macOS Seatbelt sandbox** for targeted process isolation [docs/SANDBOX.md:1-6]().

## Overview and Architecture

The core sandboxing mechanism relies on `SandboxManager`, an actor that orchestrates the lifecycle of the shared Linux container [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:22-23](). It uses a pinned container image digest and verified kernel/initfs artifacts to enforce a strict security perimeter [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:28-60](). Inside the guest VM, individual agents are assigned dedicated Linux user accounts and home directories [docs/SANDBOX.md:21-24]().

### Host-Guest Topology

**Sandbox Communication and Storage Bridge**
```mermaid
graph TD
    subgraph "macOS_Host[macOS Host]"
        A["SandboxManager"]
        B["HostAPIBridgeServer"]
        C["ToolRegistry"]
        D["~/.osaurus/container/workspace/"]
    end

    subgraph "Linux_VM[Linux VM (Alpine)]"
        E["agent-user-a[agent-user (User)]"]
        F["agent-user-b[agent-user (User)]"]
        G["guestBridgeSocket[/tmp/osaurus-bridge.sock]"]
        H["workspace_mount[/workspace (VirtioFS)]"]
    end

    A -- "Virtualization.framework" --> E
    A -- "Virtualization.framework" --> F
    B -- "vsock_relay" --> G
    G -- "osaurus-host_CLI" --> E
    G -- "osaurus-host_CLI" --> F
    D -- "VirtioFS" --> H
    H -- "Per-agent_Home" --> E
    H -- "Per-agent_Home" --> F
```
Sources: [docs/SANDBOX.md:15-36](), [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:22-94]()

---

## Sandbox Provisioning and Management

The provisioning subsystem coordinates container deployment, persistent workspace mounting, security-scoped user creation, and SOUL prompt seeding. Configuration options—such as CPU allocation, memory bounds, and network modes (`outbound`, `proxy`, or `none`)—are managed via `SandboxConfiguration` [Packages/OsaurusCore/Models/Plugin/SandboxConfiguration.swift:13-23]().

The `SandboxAgentProvisioner` handles per-agent provisioning and cleanup, ensuring each agent has its own isolated environment within the shared VM [Packages/OsaurusCore/Services/Sandbox/SandboxAgentProvisioner.swift:5-6](). The UI layer (`SandboxView`) presents warmup progress, health checks, and provisioning diagnostics to the user.

For details, see [Sandbox Provisioning and Management](#15.1).

Sources: [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:22-105](), [Packages/OsaurusCore/Models/Plugin/SandboxConfiguration.swift:13-85](), [Packages/OsaurusCore/Services/Sandbox/SandboxAgentProvisioner.swift:5-6]()

---

## Sandbox Tools and Host Bridge

Agents interact with the environment via `BuiltinSandboxTools` (including shell execution, file reads/writes, process management, and secret storage) [Packages/OsaurusCore/Tools/BuiltinSandboxTools.swift:16-96](). A high-performance **vsock** host API bridge connects guest execution back to Osaurus host services—such as local inference and persistent memory—via a Unix socket relay at `/tmp/osaurus-bridge.sock` [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:74-94]().

For details, see [Sandbox Tools and Host Bridge](#15.2).

Sources: [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:74-94](), [Packages/OsaurusCore/Tools/BuiltinSandboxTools.swift:16-45]()

---

## Seatbelt Sandbox

When the Linux VM is unavailable, disabled, or when specific lightweight operations target macOS native tooling, Osaurus falls back to the built-in macOS **Seatbelt** sandbox. The `SeatbeltExecutor` enforces process isolation rules using strict Seatbelt profiles to protect host system resources [docs/SANDBOX.md:49-66]().

For details, see [Seatbelt Sandbox](#15.3).

Sources: [docs/SANDBOX.md:1-6](), [docs/SANDBOX.md:49-66]()

---

## Diagnostics and Monitoring

System health, provisioning errors, and resource constraints are tracked across components using diagnostic state models. The `SandboxToolRegistrar` monitors container availability and handles fallback or placeholder states (such as `sandbox_init_pending`) when the container is starting up [Packages/OsaurusCore/Services/Sandbox/SandboxToolRegistrar.swift:19-107](). Telemetry events, such as `model_memory_sample` and `message_sent`, capture coarse system observations and feature adoption signals, ensuring privacy by avoiding sensitive data [Packages/OsaurusCore/Services/FeatureTelemetry.swift:101-113](), [docs/TELEMETRY.md:81-128](). Startup metrics and failures are recorded by `SandboxStartupMetricsStore` to track performance and diagnose issues [Packages/OsaurusCore/Tests/Sandbox/SandboxStartupMetricsTests.swift:13-15]().

### Sandbox Component Interactions
```mermaid
classDiagram
    class SandboxManager {
        <<actor>>
        +startContainer()
        +bootstrapAgent(agentName, agentId, soulSeedBody)
        +execAsAgent(agentName, command)
    }
    class SandboxAgentProvisioner {
        +ensureProvisioned(agentId)
        +linuxName(for agentId)
        +unprovision(agentId)
    }
    class SandboxToolRegistrar {
        +start()
        +unavailabilityReason(for agentId)
        +registerTools(trigger, agentId, config)
    }
    class SandboxConfiguration {
        +cpus
        +memoryGB
        +network
        +setupComplete
    }
    class SandboxPluginManager {
        +install(plugin, for agentId)
        +uninstall(pluginId, from agentId)
    }
    class SandboxStartupMetricsStore {
        +record(sample)
        +recordFailure(failure)
    }
    class FeatureTelemetry {
        +messageSent(info)
        +modelMemorySample(state)
    }

    SandboxAgentProvisioner --> SandboxManager : "requests VM start/bootstrap"
    SandboxToolRegistrar --> SandboxManager : "monitors status"
    SandboxToolRegistrar --> SandboxAgentProvisioner : "triggers provisioning"
    SandboxPluginManager --> SandboxAgentProvisioner : "ensures provisioned"
    SandboxManager ..> SandboxConfiguration : "persists state"
    SandboxToolRegistrar --> SandboxStartupMetricsStore : "records startup metrics"
    SandboxToolRegistrar --> FeatureTelemetry : "sends telemetry events"
    SandboxAgentProvisioner --> FeatureTelemetry : "sends telemetry events"
```
Sources: [Packages/OsaurusCore/Services/Sandbox/SandboxManager.swift:22-25](), [Packages/OsaurusCore/Services/Sandbox/SandboxToolRegistrar.swift:18-40](), [Packages/OsaurusCore/Models/Plugin/SandboxConfiguration.swift:13-25](), [Packages/OsaurusCore/Managers/Plugin/SandboxPluginManager.swift:12-20](), [Packages/OsaurusCore/Services/Sandbox/SandboxAgentProvisioner.swift:112-112](), [Packages/OsaurusCore/Services/Sandbox/SandboxToolRegistrar.swift:56-77](), [Packages/OsaurusCore/Tests/Sandbox/SandboxStartupMetricsTests.swift:13-15](), [Packages/OsaurusCore/Services/FeatureTelemetry.swift:101-113](), [docs/TELEMETRY.md:81-128]()

---

