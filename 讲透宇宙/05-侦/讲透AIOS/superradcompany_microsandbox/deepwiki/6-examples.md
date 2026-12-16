<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 6 Examples · fetched 2026-11-16 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sdk/overview.mdx](docs/sdk/overview.mdx)
- [examples/python/README.md](examples/python/README.md)
- [examples/rust/README.md](examples/rust/README.md)
- [examples/typescript/README.md](examples/typescript/README.md)
- [examples/typescript/net-basic/package.json](examples/typescript/net-basic/package.json)
- [examples/typescript/net-dns/main.ts](examples/typescript/net-dns/main.ts)
- [examples/typescript/net-dns/package.json](examples/typescript/net-dns/package.json)
- [examples/typescript/net-policy/package.json](examples/typescript/net-policy/package.json)
- [examples/typescript/net-ports/package.json](examples/typescript/net-ports/package.json)
- [examples/typescript/net-secrets/package.json](examples/typescript/net-secrets/package.json)
- [examples/typescript/net-tls/package.json](examples/typescript/net-tls/package.json)
- [examples/typescript/root-bind/package.json](examples/typescript/root-bind/package.json)
- [examples/typescript/root-block/package.json](examples/typescript/root-block/package.json)
- [examples/typescript/root-oci/package.json](examples/typescript/root-oci/package.json)
- [sdk/rust/README.md](sdk/rust/README.md)

</details>



The `examples/` directory provides a comprehensive suite of demonstrations for the **Rust**, **TypeScript**, **Python**, and **Go** SDKs. These examples serve as functional integration tests and templates for common patterns such as OCI image booting, persistent volumes, and advanced network security policies.

### Prerequisites

Before running examples that utilize local Alpine Linux images or disk images (like `root-bind` or `root-block`), you must initialize the git submodules to populate the necessary assets [examples/rust/README.md:7-7]().

```bash
git submodule update --init --recursive
```

Specific submodules are mapped to example paths, such as `rootfs-alpine` for bind mounts and `qcow2-alpine` for block devices [examples/typescript/README.md:7-7]().

### Execution

Each example is organized into feature-specific directories. The setup and execution commands vary by language:

| Language | How to Run | Requirement |
| :--- | :--- | :--- |
| **Rust** | `cargo run -p <example-name>` | Rust toolchain (2024 edition) [examples/rust/README.md:5-14]() |
| **TypeScript** | `cd examples/typescript/<name> && npm install && npm start` | Node.js >= 22 [examples/typescript/README.md:5-22]() |
| **Python** | `uv run --project sdk/python python examples/python/<name>/main.py` | Python 3.10+, `uv`, `maturin` [examples/python/README.md:5-26]() |
| **Go** | `cd sdk/go/examples/<name> && go run .` | Go 1.22+, CGO enabled [sdk/go/README.md:27-31]() |

For Rust, each example is a standalone binary crate in the workspace [examples/rust/README.md:11-15](). For TypeScript, each example is a standalone Node.js project using `tsx` for execution [examples/typescript/root-oci/package.json:7-13]().

---

### Example Categories

The examples are broadly categorized into two main areas: filesystem/lifecycle management and networking/security.

#### Rootfs & Volume Examples
These examples demonstrate the various ways to provide a root filesystem to a microVM and how to persist data across sandbox restarts.

*   **Root Sources**: Demonstrates booting from OCI images (`root-oci`), local directories (`root-bind`), or QCOW2 disk images (`root-block`) [examples/rust/README.md:30-32]().
*   **Rootfs Patching**: Shows how to use the `Patch` API to modify the filesystem (e.g., creating directories, writing files) before the VM starts [examples/rust/README.md:33-33]().
*   **Persistent Volumes**: Demonstrates the "Writer/Reader" pattern where one sandbox writes data to a named volume and another retrieves it [examples/typescript/README.md:42-42]().
*   **Disk Volumes**: Shows mounting `.qcow2` or `.raw` images at arbitrary guest paths [examples/typescript/README.md:43-43]().

For details, see [Rootfs & Volume Examples](#6.1).

#### Networking, Filesystem & Advanced Examples
These examples cover the in-process networking stack powered by `smoltcp`, including interception and security features, as well as streaming APIs and lifecycle handoffs.

*   **Connectivity & Policies**: Basic outbound HTTP/DNS connectivity (`net-basic`) and restricting traffic using `NetworkPolicy` presets (`net-policy`) [examples/rust/README.md:41-43]().
*   **Interception**: Transparent DNS blocking (`net-dns`), port publishing (`net-ports`), and TLS interception for inspecting encrypted traffic (`net-tls`) [examples/typescript/README.md:49-53]().
*   **Secret Injection**: Demonstrates secret placeholder substitution to prevent sensitive data from entering the VM [examples/typescript/net-secrets/package.json:1-15]().
*   **Streaming & Shell**: Streaming large file reads (`fs-read-stream`), resource metrics (`metrics-stream`), and interactive PTY shell attachment (`shell-attach`) [examples/rust/README.md:38-40]().
*   **Advanced Lifecycle**: Demonstrates forking a new sandbox from a captured snapshot (`snapshot-fork`) and handing PID 1 off to an init system like systemd (`init-handoff`) [examples/typescript/README.md:41-44]().

For details, see [Networking, Filesystem & Advanced Examples](#6.2).

---

### System Mapping: Example to SDK Flow

The following diagram illustrates how an example (e.g., `metrics-stream`) interacts with the SDK and the underlying `agentd` inside the MicroVM.

**Natural Language to Code Entity Space: Execution Flow**

```mermaid
graph TD
    subgraph "Host (SDK Space)"
        A["Example: main.ts / main.rs / main.go"] -- "uses" --> B["SandboxBuilder / CreateSandbox"]
        B -- "calls" --> C["create() / CreateSandbox()"]
        C -- "spawns" --> D["msb_krun / VmBuilder"]
    end

    subgraph "MicroVM (Guest Space)"
        D -- "boots" --> E["agentd (PID 1)"]
        E -- "collects" --> F["/proc stats"]
    end

    A -- "metrics_stream() / MetricsStream()" --> G["MetricsStream"]
    G -- "polls" --> E
    F -- "Data" --> E
    E -- "CBOR Protocol" --> G
```

**Sources:**
- [docs/sdk/overview.mdx:35-114]()
- [examples/rust/README.md:39-39]()
- [examples/typescript/README.md:46-46]()

---

### Directory Structure

The `examples/` directory is mirrored across languages to ensure feature parity.

**Natural Language to Code Entity Space: Repository Layout**

```mermaid
graph LR
    subgraph "examples/"
        direction TB
        subgraph "rust/"
            R_OCI["root-oci"]
            R_NET["net-dns"]
            R_MET["metrics-stream"]
            R_SNAP["snapshot-fork"]
        end

        subgraph "typescript/"
            T_OCI["root-oci"]
            T_NET["net-dns"]
            T_MET["metrics-stream"]
            T_SNAP["snapshot-fork"]
        end

        subgraph "python/"
            P_OCI["root-oci"]
            P_NET["net-dns"]
            P_MET["metrics-stream"]
            P_SNAP["snapshot-fork"]
        end

        subgraph "go/"
            G_OCI["root-oci"]
            G_NET["net-dns"]
            G_MET["metrics-stream"]
            G_SNAP["snapshot-fork"]
        end
    end

    R_OCI -. "Equivalent API" .-> T_OCI
    T_OCI -. "Equivalent API" .-> P_OCI
    P_OCI -. "Equivalent API" .-> G_OCI
    R_NET -. "Equivalent API" .-> T_NET
    R_MET -. "Equivalent API" .-> G_MET
    R_SNAP -. "Equivalent API" .-> T_SNAP
```

**Sources:**
- [examples/rust/README.md:27-46]()
- [examples/typescript/README.md:33-53]()
- [examples/typescript/net-dns/package.json:1-15]()
- [examples/typescript/root-bind/package.json:1-15]()

---

