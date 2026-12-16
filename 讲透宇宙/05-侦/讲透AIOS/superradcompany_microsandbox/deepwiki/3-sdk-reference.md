<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 3 SDK Reference · fetched 2026-11-16 -->

# SDK Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/go/sandbox.mdx](docs/sdk/go/sandbox.mdx)
- [docs/sdk/overview.mdx](docs/sdk/overview.mdx)
- [docs/sdk/python/sandbox.mdx](docs/sdk/python/sandbox.mdx)
- [docs/sdk/rust/sandbox.mdx](docs/sdk/rust/sandbox.mdx)
- [docs/sdk/typescript/sandbox.mdx](docs/sdk/typescript/sandbox.mdx)
- [examples/python/README.md](examples/python/README.md)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/typescript/README.md](examples/typescript/README.md)
- [examples/typescript/net-dns/main.ts](examples/typescript/net-dns/main.ts)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/go/internal/bundle/bundle.go](sdk/go/internal/bundle/bundle.go)
- [sdk/go/internal/bundle/bundle_path.go](sdk/go/internal/bundle/bundle_path.go)
- [sdk/go/setup_test.go](sdk/go/setup_test.go)
- [sdk/go/smoke_test.go](sdk/go/smoke_test.go)
- [sdk/go/volume_test.go](sdk/go/volume_test.go)
- [sdk/rust/README.md](sdk/rust/README.md)
- [sdk/rust/lib/backend/mod.rs](sdk/rust/lib/backend/mod.rs)
- [sdk/rust/lib/lib.rs](sdk/rust/lib/lib.rs)

</details>



The microsandbox SDKs provide a high-level, language-idiomatic interface for managing microVMs. Unlike traditional container runtimes, microsandbox uses an **embedded-runtime model**: there is no central daemon or server process. The SDK directly spawns and manages the microVM as a child process of your application [docs/sdk/overview.mdx:7-8]().

### SDK Architecture Overview

The SDK is built around a fluent `SandboxBuilder` pattern (or language-specific equivalent) that allows for precise configuration of the hardware, filesystem, and network before the VM boots [sdk/rust/lib/sandbox/builder.rs:26-30](). Once created, a `Sandbox` instance provides methods for execution, filesystem access, and lifecycle management [sdk/rust/lib/sandbox/mod.rs:3-6]().

#### SDK to Runtime Entity Mapping

The following diagram illustrates how SDK-level constructs map to the underlying runtime components and the guest agent (`agentd`).

"SDK to Runtime Entity Mapping"
```mermaid
graph TD
    subgraph "SDK_Space_[Host_Process]"
        A["SandboxBuilder"]
        B["Sandbox"]
        C["AgentClient"]
        D["SandboxFsOps"]
        E["ExecHandle"]
    end

    subgraph "Runtime_Space_[Child_Process]"
        F["msb_sandbox_process"]
        G["msb_krun_VMM"]
        H["Agent_Relay_Unix_Socket"]
    end

    subgraph "Guest_Space_[MicroVM]"
        I["agentd_PID_1"]
        J["virtio_console_serial"]
    end

    A -- "builds" --> B
    B -- "spawns" --> F
    F -- "initializes" --> G
    C -- "connects_to" --> H
    H -- "relays_to" --> J
    J -- "commands" --> I
    D -- "uses" --> C
    E -- "uses" --> C
```
Sources: [sdk/rust/lib/sandbox/builder.rs:26-30](), [sdk/rust/lib/sandbox/mod.rs:3-6](), [docs/sdk/overview.mdx:7-8]()

### Core Concepts

#### Embedded Runtime (No Daemon)
Microsandbox does not require a background service. When you call `Sandbox::create()`, the SDK resolves the `msb` binary and spawns a "sandbox process" that encapsulates the Virtual Machine Monitor (VMM). This ensures that sandboxes are strictly tied to the lifecycle of the parent application unless explicitly created in `Detached` mode [docs/sdk/overview.mdx:7-8](), [docs/sdk/python/sandbox.mdx:135-137]().

#### The Sandbox Builder Pattern
Configuration is typically handled via a fluent API or functional options. You can specify:
*   **Resources**: CPUs and Memory [sdk/rust/lib/sandbox/builder.rs:141-163]().
*   **Rootfs**: OCI images, local directories (bind), or disk images [docs/sdk/rust/sandbox.mdx:44-45]().
*   **Environment**: Working directory, shell, and environment variables [docs/sdk/go/sandbox.mdx:46-51]().

#### Guest Communication
Communication with the VM happens over a multiplexed serial channel. The SDK uses an `AgentClient` to send CBOR-encoded messages to the `agentd` process running inside the guest [sdk/rust/lib/lib.rs:25-28]().

### Supported Languages

| Language | Entry Point | Integration Type | Details |
| :--- | :--- | :--- | :--- |
| **Rust** | `Sandbox::builder()` | Native Crate | [Sandbox Lifecycle & Configuration](#3.1) |
| **TypeScript** | `Sandbox.builder()` | NAPI-RS Bindings | [TypeScript / Node.js SDK](#3.6) |
| **Python** | `Sandbox.create()` | PyO3 / Maturin | [Python SDK](#3.7) |
| **Go** | `CreateSandbox()` | CGo / FFI | [Go SDK](#3.8) |

#### SDK Code Entity Association
"SDK Code Entity Association"
```mermaid
classDiagram
    class SandboxBuilder {
        +image(image: String)
        +memory(mib: u32)
        +cpus(count: u8)
        +create() Sandbox
    }
    class Sandbox {
        +exec(cmd: String) ExecOutput
        +shell(cmd: String) ExecOutput
        +fs() SandboxFs
        +stop()
    }
    class SandboxHandle {
        +status() SandboxStatus
        +start()
        +remove()
    }
    SandboxBuilder --> Sandbox : "creates"
    Sandbox --> SandboxHandle : "provides handle via get()"
```
Sources: [docs/sdk/rust/sandbox.mdx:27-31](), [docs/sdk/python/sandbox.mdx:23-27](), [docs/sdk/typescript/sandbox.mdx:30-34]()

### Common Execution Workflow

"SDK Execution Sequence"
```mermaid
sequenceDiagram
    participant App as "Host Application"
    participant SDK as "Microsandbox SDK"
    participant AG as "agentd (Guest)"

    App->>SDK: Sandbox::create("name", image="alpine")
    Note over SDK: Spawns VMM Child Process
    SDK->>AG: Boot Linux Kernel + agentd
    AG-->>SDK: agent relay ready
    SDK-->>App: Sandbox Instance
    
    App->>SDK: sb.exec("echo hello")
    SDK->>AG: Send ExecRequest (CBOR) via AgentClient
    AG->>AG: fork() + execvp("echo")
    AG-->>SDK: ExecEvent (Stdout/Exited)
    SDK-->>App: ExecOutput / ExecHandle
```
Sources: [docs/sdk/overview.mdx:33-116](), [sdk/rust/lib/lib.rs:49-59]()

### SDK Feature Areas

*   **[Sandbox Lifecycle & Configuration](#3.1)**: Documents the `Sandbox` struct and `SandboxBuilder` fluent API for image sources, resource limits, and lifecycle methods like `stop`, `kill`, and `wait` [docs/sdk/rust/sandbox.mdx:1-13]().
*   **[Execution, Streaming, Sessions & Logs](#3.2)**: Documents `exec()`, `shell()`, and `attach()` for interactive sessions, along with `ExecHandle` and the `Logs` API [sdk/rust/lib/lib.rs:49-59]().
*   **[Filesystem API, Volumes & Patches](#3.3)**: Documents `SandboxFs` for host-guest file transfer, persistent `Volume` management, and pre-boot `Patch` operations [docs/sdk/go/sandbox.mdx:156-180]().
*   **[Networking API & Secret Injection](#3.4)**: Documents `NetworkPolicy`, port mapping, and the secure `SecretBuilder` system [docs/sdk/go/sandbox.mdx:207-234]().
*   **[Metrics, Events & Snapshots SDK](#3.5)**: Documents resource observability via `metrics()` and state capture via `Snapshot` handles [sdk/rust/lib/lib.rs:69-73]().
*   **[TypeScript / Node.js SDK](#3.6)**: Details on the Node.js package, NAPI-RS bindings, and platform-specific distributions [docs/sdk/typescript/sandbox.mdx:1-10]().
*   **[Python SDK](#3.7)**: Details on the Python `async` API, PyO3 bindings, and wheel distribution model [docs/sdk/python/sandbox.mdx:1-19]().
*   **[Go SDK](#3.8)**: Documents the Go SDK's functional options pattern and CGo FFI bridge [sdk/go/README.md:1-25]().

Sources: [sdk/rust/lib/lib.rs:1-75](), [docs/sdk/overview.mdx:1-128](), [sdk/go/README.md:1-58]()

---

