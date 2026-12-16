<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 9 gRPC API Layer · fetched 2026-11-16 -->

# gRPC API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-api/src/grpc/mod.rs](app/arcbox-api/src/grpc/mod.rs)
- [app/arcbox-api/src/lib.rs](app/arcbox-api/src/lib.rs)
- [app/arcbox-daemon/src/services.rs](app/arcbox-daemon/src/services.rs)
- [app/arcbox-docker-tools/Cargo.toml](app/arcbox-docker-tools/Cargo.toml)
- [rpc/arcbox-grpc/Cargo.toml](rpc/arcbox-grpc/Cargo.toml)
- [rpc/arcbox-grpc/build.rs](rpc/arcbox-grpc/build.rs)
- [rpc/arcbox-grpc/src/lib.rs](rpc/arcbox-grpc/src/lib.rs)
- [rpc/arcbox-protocol/Cargo.toml](rpc/arcbox-protocol/Cargo.toml)
- [rpc/arcbox-protocol/build.rs](rpc/arcbox-protocol/build.rs)
- [rpc/arcbox-protocol/proto/stats.proto](rpc/arcbox-protocol/proto/stats.proto)
- [rpc/arcbox-transport/Cargo.toml](rpc/arcbox-transport/Cargo.toml)
- [runtime/arcbox-container/Cargo.toml](runtime/arcbox-container/Cargo.toml)

</details>



The **gRPC API Layer** serves as the primary communication backbone between the `arcbox-daemon` background process and its various clients, including the `abctl` CLI and the ArcBox Desktop application. This layer abstracts the complexity of the underlying virtualization and container runtimes into a unified, typed interface.

The API is served over a Unix Domain Socket (UDS) by the daemon, ensuring secure and performant local communication without the overhead of network stacks or port collisions.

### System Architecture Overview

The following diagram illustrates how the gRPC layer bridges the user-facing CLI/App with the internal orchestration logic within `arcbox-daemon`.

**gRPC Communication Flow**
```mermaid
graph TD
    subgraph "Client Space"
        [abctl-CLI]
        [ArcBox-Desktop]
    end

    subgraph "Daemon Space (arcbox-daemon)"
        direction TB
        [tonic-Server] -- "serves" --> [UnixListenerStream]
        
        subgraph "arcbox-api (Implementations)"
            [MachineServiceImpl]
            [SystemServiceImpl]
            [SandboxServiceImpl]
            [MigrationServiceImpl]
            [StatsServiceImpl]
        end
        
        subgraph "arcbox-core (Orchestration)"
            [SharedRuntime] -- "OnceLock" --> [Runtime]
        end
    end

    [abctl-CLI] -- "gRPC over UDS" --> [tonic-Server]
    [ArcBox-Desktop] -- "gRPC over UDS" --> [tonic-Server]
    
    [tonic-Server] --> [MachineServiceImpl]
    [tonic-Server] --> [SystemServiceImpl]
    [tonic-Server] --> [SandboxServiceImpl]
    
    [MachineServiceImpl] -- "awaits" --> [SharedRuntime]
    [SystemServiceImpl] -- "reads" --> [SetupState]
    [SandboxServiceImpl] -- "awaits" --> [SharedRuntime]
```
**Sources:** [app/arcbox-daemon/src/services.rs:40-114](), [app/arcbox-api/src/lib.rs:1-35](), [app/arcbox-api/src/grpc/mod.rs:58-76]()

---

### Protocol Definitions (arcbox-protocol & arcbox-grpc)

The API is defined using Protocol Buffers (proto3). These definitions are categorized into functional services that manage different aspects of the ArcBox ecosystem.

*   **MachineService**: Manages the lifecycle of persistent Virtual Machines (Linux and macOS) [rpc/arcbox-grpc/src/lib.rs:48-50]().
*   **SystemService**: Provides daemon-level metadata, versioning, and `SetupPhase` status tracking [app/arcbox-api/src/lib.rs:30-30]().
*   **SandboxService**: Specialized for high-density, short-lived microVMs (Firecracker-based) [rpc/arcbox-grpc/src/lib.rs:59-60]().
*   **MigrationService**: Handles the logic for importing data and configurations from Docker Desktop or OrbStack [rpc/arcbox-grpc/src/lib.rs:51-51]().
*   **StatsService**: Streams machine-level resource samples (CPU/Memory) derived from the guest agent [rpc/arcbox-protocol/proto/stats.proto:13-22]().
*   **IconService**: Utility for fetching branding icons for container images [app/arcbox-api/src/grpc/mod.rs:18-18]().

For details on the message structures and generated Rust code, see [Protocol Definitions (arcbox-protocol & arcbox-grpc)](#9.1).

**Sources:** [rpc/arcbox-protocol/build.rs:22-33](), [rpc/arcbox-grpc/src/lib.rs:69-89]()

---

### gRPC Service Implementations (arcbox-api)

The `arcbox-api` crate provides the concrete logic for the services defined in the protocol layer. These implementations act as wrappers around the `arcbox-core::Runtime`.

#### Key Implementation Patterns
*   **Shared Runtime State**: Services use `SharedRuntime` (a `OnceLock<Arc<Runtime>>`). Because the gRPC server starts before the VM is fully ready, RPC methods call `ready()` and return `UNAVAILABLE` until the runtime is initialized [app/arcbox-api/src/grpc/mod.rs:58-76]().
*   **Setup Status Tracking**: `SystemServiceImpl` monitors `SetupState` to report progress on tasks like Docker socket linking and network route installation [app/arcbox-api/src/system.rs:39-39]().
*   **macOS Blocking Tasks**: On macOS, `run_macos_blocking` is used to execute `!Send` `Virtualization.framework` operations on a dedicated thread, satisfying tonic's `Send` requirement for service futures [app/arcbox-api/src/grpc/mod.rs:32-56]().
*   **Server Reflection**: The daemon registers the `FILE_DESCRIPTOR_SET` to enable gRPC reflection (v1 and v1alpha), allowing tools like `grpcurl` to interact with the API without manual proto loading [app/arcbox-daemon/src/services.rs:77-84]().

For details on the internal logic and state tracking, see [gRPC Service Implementations (arcbox-api)](#9.2).

**Sources:** [app/arcbox-daemon/src/services.rs:3-5](), [app/arcbox-api/src/grpc/mod.rs:1-25]()

---

### Client Connectivity

Clients connect to the daemon using a custom `UnixConnector`. Since standard gRPC libraries default to TCP, ArcBox implements a `tower::Service` wrapper to facilitate communication over the Unix socket located at `ctx.layout.grpc_socket`.

**Client Connection Mapping**
```mermaid
classDiagram
    class MachineServiceClient {
        +list(ListMachinesRequest)
        +create(CreateMachineRequest)
        +start(StartMachineRequest)
    }
    class UnixListenerStream {
        +incoming: UnixListener
    }
    class ServerBuilder {
        +add_service(MachineServiceServer)
        +serve_with_incoming_shutdown(incoming, shutdown)
    }

    MachineServiceClient ..> UnixListenerStream : connects to UDS
    ServerBuilder ..> MachineServiceClient : provides methods
    ServerBuilder ..> UnixListenerStream : consumes stream
```
**Sources:** [app/arcbox-daemon/src/services.rs:44-55](), [rpc/arcbox-grpc/src/lib.rs:18-35]()

| Component | Responsibility | Location |
| :--- | :--- | :--- |
| **`arcbox-protocol`** | Raw `.proto` files and `prost` generated message types. | `rpc/arcbox-protocol` |
| **`arcbox-grpc`** | Generated `tonic` clients, server traits, and `FILE_DESCRIPTOR_SET`. | `rpc/arcbox-grpc` |
| **`arcbox-api`** | Concrete implementations of the gRPC service traits. | `app/arcbox-api` |
| **`arcbox-daemon`** | Orchestrates server startup and UDS binding. | `app/arcbox-daemon/src/services.rs` |

**Sources:** [rpc/arcbox-protocol/build.rs:1-63](), [rpc/arcbox-grpc/build.rs:1-50](), [app/arcbox-api/src/lib.rs:1-40]()

---

