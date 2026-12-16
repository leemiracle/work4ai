<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 13 Fleet Agent (arcbox-fleet-agent) · fetched 2026-11-16 -->

# Fleet Agent (arcbox-fleet-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [fleet/CHANGELOG.md](fleet/CHANGELOG.md)
- [fleet/arcbox-fleet-agent/Cargo.toml](fleet/arcbox-fleet-agent/Cargo.toml)
- [fleet/arcbox-fleet-agent/src/attach.rs](fleet/arcbox-fleet-agent/src/attach.rs)
- [fleet/arcbox-fleet-agent/src/config.rs](fleet/arcbox-fleet-agent/src/config.rs)
- [fleet/arcbox-fleet-agent/src/control/client.rs](fleet/arcbox-fleet-agent/src/control/client.rs)
- [fleet/arcbox-fleet-agent/src/control/image.rs](fleet/arcbox-fleet-agent/src/control/image.rs)
- [fleet/arcbox-fleet-agent/src/control/lifecycle.rs](fleet/arcbox-fleet-agent/src/control/lifecycle.rs)
- [fleet/arcbox-fleet-agent/src/control/mod.rs](fleet/arcbox-fleet-agent/src/control/mod.rs)
- [fleet/arcbox-fleet-agent/src/control/settings.rs](fleet/arcbox-fleet-agent/src/control/settings.rs)
- [fleet/arcbox-fleet-agent/src/credentials.rs](fleet/arcbox-fleet-agent/src/credentials.rs)
- [fleet/arcbox-fleet-agent/src/docker.rs](fleet/arcbox-fleet-agent/src/docker.rs)
- [fleet/arcbox-fleet-agent/src/enroll.rs](fleet/arcbox-fleet-agent/src/enroll.rs)
- [fleet/arcbox-fleet-agent/src/fsutil.rs](fleet/arcbox-fleet-agent/src/fsutil.rs)
- [fleet/arcbox-fleet-agent/src/host.rs](fleet/arcbox-fleet-agent/src/host.rs)
- [fleet/arcbox-fleet-agent/src/main.rs](fleet/arcbox-fleet-agent/src/main.rs)
- [fleet/arcbox-fleet-agent/src/runner.rs](fleet/arcbox-fleet-agent/src/runner.rs)
- [fleet/arcbox-fleet-agent/src/settings.rs](fleet/arcbox-fleet-agent/src/settings.rs)
- [fleet/arcbox-fleet-agent/src/state.rs](fleet/arcbox-fleet-agent/src/state.rs)
- [fleet/arcbox-fleet-agent/tests/control.rs](fleet/arcbox-fleet-agent/tests/control.rs)
- [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto](fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto)
- [fleet/arcbox-fleet-proto/buf.yaml](fleet/arcbox-fleet-proto/buf.yaml)
- [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto](fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto)
- [fleet/arcbox-fleet-proto/src/lib.rs](fleet/arcbox-fleet-proto/src/lib.rs)

</details>



The **ArcBox Fleet Agent** is a cross-platform distributed runner system designed to enroll macOS and Linux hosts into a central Fleet Gateway to execute GitHub Actions jobs. It serves as the bridge between the GitHub Actions control plane and the local compute resources, providing isolated execution environments through Docker containers, macOS Virtual Machines, or native host processes.

The subsystem is implemented as a standalone binary, `arcbox-fleet-agent`, which can operate in a headless "quick" mode for farm deployments or as a long-running service with a local gRPC control plane for desktop-managed environments [fleet/arcbox-fleet-agent/src/main.rs:1-21]().

### System Context

The Fleet Agent sits at the edge of the ArcBox ecosystem, interacting with the central Gateway via the `fleet.v1` protocol and exposing a local management interface via `fleet.control.v1`.

```mermaid
graph TD
    subgraph "Cloud / Central"
        GW["Fleet Gateway"]
    end

    subgraph "Host Machine (macOS/Linux)"
        Agent["arcbox-fleet-agent"]
        Sock["agent.sock (Local gRPC)"]
        CLI["abctl / fleet-agent CLI"]
        
        subgraph "Execution Backends"
            Docker["Docker Container"]
            VM["macOS VM (arcbox-daemon)"]
            Host["Native Host Process"]
            WSL["WSL2 Interop (Windows)"]
        end
    end

    CLI -- "Control RPCs" --> Sock
    Sock --> Agent
    Agent -- "Attach (Bi-directional Stream)" --> GW
    Agent -- "Spawn" --> Docker
    Agent -- "Spawn" --> VM
    Agent -- "Spawn" --> Host
    Agent -- "Spawn" --> WSL

    style Agent stroke-width:4px
```
Sources: [fleet/arcbox-fleet-agent/src/main.rs:1-21](), [fleet/arcbox-fleet-agent/src/attach.rs:1-7](), [fleet/arcbox-fleet-agent/src/runner.rs:1-17]()

### Core Components

The agent's functionality is partitioned into several key architectural pillars:

| Component | Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Agent Supervisor** | The central control plane within the process; manages enrollment state and the attachment loop. | `AgentSupervisor` [fleet/arcbox-fleet-agent/src/control/mod.rs:69](), `State` [fleet/arcbox-fleet-agent/src/control/mod.rs:156]() |
| **Runner Supervisor** | The admission authority; decides whether to accept or reject job offers based on host load. | `RunnerSupervisor` [fleet/arcbox-fleet-agent/src/runner.rs:148](), `JobSlot` [fleet/arcbox-fleet-agent/src/runner.rs:65]() |
| **Attachment Loop** | A durable outbound gRPC stream to the gateway with exponential backoff and heartbeating. | `attach::run` [fleet/arcbox-fleet-agent/src/attach.rs:160](), `HEARTBEAT_INTERVAL` [fleet/arcbox-fleet-agent/src/attach.rs:34]() |
| **Reactive State** | A single source of truth for agent status, observable via `tokio::sync::watch`. | `AgentState` [fleet/arcbox-fleet-agent/src/state.rs:127](), `AgentStateSnapshot` [fleet/arcbox-fleet-agent/src/state.rs:10]() |
| **Credential Store** | Secure persistence of the machine token using macOS Keychain or Linux file-based storage. | `Credential` [fleet/arcbox-fleet-agent/src/credentials.rs:14](), `KeychainStore` [fleet/arcbox-fleet-agent/src/credentials.rs:120]() |

### Operational Modes

The agent supports two primary modes of execution defined in `src/main.rs`:

1.  **Serve Mode**: The standard mode for managed desktops. It exposes `agent.sock` [fleet/arcbox-fleet-agent/src/control/mod.rs:67-73]() and allows external tools (like the ArcBox Desktop App) to drive the `Enroll`, `Drain`, and `Unenroll` lifecycles.
2.  **Quick Mode**: Designed for headless/farm deployments. It performs "socketless" actions where the enrollment token is provided directly via CLI, and the agent attaches immediately without exposing a local control API [fleet/arcbox-fleet-agent/src/main.rs:82-84]().

For details on the internal task orchestration and backend execution, see **[Fleet Agent Architecture & Lifecycle (#13.1)]**.

### Communication & Protocols

The agent utilizes two distinct Protobuf-based gRPC interfaces:

*   **Fleet Protocol (`fleet.v1`)**: The "Northbound" API used to communicate with the Fleet Gateway. It includes the `Attach` bi-directional stream for job dispatching and heartbeats [fleet/arcbox-fleet-proto/proto/arcbox/fleet/v1/fleet.proto]().
*   **Control Protocol (`fleet.control.v1`)**: The "Southbound" API exposed on a local Unix Domain Socket (`agent.sock`). This allows local clients to query the `AgentStateSnapshot` and modify `AgentSettings` [fleet/arcbox-fleet-control-proto/proto/arcbox/fleet/control/v1/control.proto]().

For details on message structures and the JIT (Just-In-Time) configuration flow, see **[Fleet Protocol & Control Plane API (#13.2)]**.

### Code Mapping: Gateway Interaction

This diagram bridges the natural language concept of "Gateway Connection" to the specific code entities that implement the durable streaming logic.

```mermaid
sequenceDiagram
    participant AG as AgentSupervisor
    participant AL as attach::run
    participant RS as RunnerSupervisor
    participant GW as FleetGatewayService

    AG->>AL: spawn(CancellationToken)
    loop Exponential Backoff
        AL->>GW: Attach(AttachRequest)
        GW-->>AL: Stream<AttachResponse>
        Note over AL,GW: Bidirectional gRPC Stream
        
        par Heartbeat
            AL->>GW: Msg::Heartbeat
        and Job Dispatch
            GW->>AL: Msg::ProvisionRunner
            AL->>RS: handle_offer(ProvisionRunner)
            RS-->>AL: Msg::RunnerAccepted / Rejected
            AL->>GW: AttachRequest(Verdict)
        end
    end
```
Sources: [fleet/arcbox-fleet-agent/src/attach.rs:160-170](), [fleet/arcbox-fleet-agent/src/runner.rs:148-154](), [fleet/arcbox-fleet-agent/src/control/mod.rs:115-120]()

### Admission Control & Backends

The agent acts as the final admission authority. It does not have a fixed number of "slots"; instead, it gates job acceptance on live host telemetry [fleet/arcbox-fleet-agent/src/runner.rs:15-17]():
*   **Load Ceiling**: Rejects if 1-minute load average per core exceeds `load_ceiling` (default 0.9) [fleet/arcbox-fleet-agent/src/config.rs:40]().
*   **Memory Floor**: Rejects if available RAM falls below `mem_floor_mib` (default 2048 MiB) [fleet/arcbox-fleet-agent/src/config.rs:42]().

Jobs are routed to backends based on advertised capabilities:
*   `BACKEND_DOCKER`: Linux jobs in containers [fleet/arcbox-fleet-agent/src/main.rs:4-6]().
*   `BACKEND_VM`: macOS jobs in disposable VMs via `arcbox-daemon` [fleet/arcbox-fleet-agent/src/runner.rs:10-12]().
*   `BACKEND_HOST_RUNNER`: Native execution for the host platform [fleet/arcbox-fleet-agent/src/runner.rs:12-14]().

Sources: [fleet/arcbox-fleet-agent/src/runner.rs:1-17](), [fleet/arcbox-fleet-agent/src/config.rs:39-46]()

---

