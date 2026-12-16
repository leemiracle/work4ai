<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/agentos-protocol/protocol/agent_os_acp_v1.bare](crates/agentos-protocol/protocol/agent_os_acp_v1.bare)
- [crates/agentos-sidecar-core/src/engine.rs](crates/agentos-sidecar-core/src/engine.rs)
- [crates/client/Cargo.toml](crates/client/Cargo.toml)
- [crates/client/src/agent_os.rs](crates/client/src/agent_os.rs)
- [crates/client/src/config.rs](crates/client/src/config.rs)
- [crates/client/src/lib.rs](crates/client/src/lib.rs)
- [justfile](justfile)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/agentos-package.ts](packages/core/src/agentos-package.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/agentos-protocol.ts](packages/core/src/sidecar/agentos-protocol.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/agentos-package-real-agent.e2e.test.ts](packages/core/tests/agentos-package-real-agent.e2e.test.ts)
- [packages/core/tests/agentos-package-vm.test.ts](packages/core/tests/agentos-package-vm.test.ts)
- [packages/core/tests/agentos-package.test.ts](packages/core/tests/agentos-package.test.ts)

</details>



The agentOS architecture provides a secure, isolated, and programmable environment for AI agents. It follows a three-layer model that separates high-level agent orchestration (Client) from the trusted enforcement point (Sidecar) and the untrusted execution environment (Executor).

### System Overview Diagram

The following diagram illustrates the flow from the Natural Language Space (where an Agent operates) into the Code Entity Space (where the system components reside).

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Interface)"
        ["Agent (e.g. Claude, Pi)"] -- "Sends Commands" --> SDK["agentOS SDK"]
    end

    subgraph "Client Layer (Trusted Host)"
        SDK -- "Calls" --> AOS["AgentOs Class"]
        AOS -- "Manages" --> SE["SessionEntry"]
        AOS -- "Spawns" --> SP["Sidecar Process"]
    end

    subgraph "Sidecar Layer (TCB - Trusted Computing Base)"
        SP -- "Listens on" --> RPC["JSON-RPC 2.0 / stdio"]
        RPC -- "Routes via" --> ACP["AcpExtension"]
        ACP -- "Enforces" --> PP["Permission Policy"]
        ACP -- "Manages" --> VFS["VirtualFileSystem (VFS)"]
    end

    subgraph "Executor Layer (Untrusted Sandbox)"
        ACP -- "Executes in" --> VM["V8 Isolate / WASM VM"]
        VM -- "Restricted by" --> PP
        VM -- "Reads/Writes" --> VFS
    end

    style VM stroke-dasharray: 5 5
```
Sources: [CLAUDE.md:34-45](), [packages/core/src/agent-os.ts:96-107](), [crates/client/src/agent_os.rs:154-162]()

---

## 1. Client Layer

The **Client** is the primary entry point. It is responsible for configuring the VM, managing agent sessions, and providing a high-level API for file I/O, process execution, and toolkits. While the client is trusted, the code it submits for execution is treated as untrusted.

*   **TypeScript Core**: The primary interface is the `AgentOs` class in `packages/core`. It handles the lifecycle of the sidecar binary and provides the fluent API for interacting with the VM. For details, see [TypeScript Core (packages/core)](#2.1).
*   **Rust Client**: A mirror of the TypeScript API implemented in `crates/client`, allowing Rust-based host applications to orchestrate agents with identical semantics. For details, see [Rust Client Library (crates/client)](#2.2).

Sources: [packages/core/src/agent-os.ts:154-220](), [crates/client/src/agent_os.rs:154-162](), [crates/client/src/lib.rs:5-13]()

---

## 2. Sidecar Layer

The **Sidecar** (`agentos-sidecar`) is a native binary that acts as the Trusted Computing Base (TCB). It embeds the kernel and enforces the **Agent Control Protocol (ACP)**.

### Sidecar Responsibilities
*   **Process Management**: Spawning and pooling VM instances via `SidecarProcess`.
*   **Enforcement**: Validating all requests against the `Permissions` policy and `AgentOsLimits`.
*   **Virtualization**: Managing the `VirtualFileSystem` (VFS), including overlays and mounts (S3, Host directories, etc.).
*   **Protocol Translation**: Bridging JSON-RPC requests from the client to kernel actions.

For details on how the binary is managed, see [Sidecar Binary & Process Management](#2.3).

Sources: [CLAUDE.md:37-38](), [packages/core/src/sidecar/rpc-client.ts:31-40](), [crates/client/src/sidecar.rs:39-40]()

---

## 3. Executor Layer

The **Executor** is the untrusted guest environment (referred to as a "VM"). agentOS supports multiple runtimes:
*   **V8 Isolates**: For high-performance JavaScript/TypeScript execution with memory and CPU limits.
*   **WASM**: For running POSIX-style tools and languages like Python (via Pyodide) using a POSIX userspace.

The executor is considered hostile. The security boundary is strictly enforced at the **Sidecar ↔ Executor** interface. Any interaction with the host (network, filesystem, or host tools) must pass through the sidecar's permission gates.

Sources: [CLAUDE.md:18-19](), [CLAUDE.md:39-40](), [CLAUDE.md:86-95]()

---

## 4. Communication Protocol (ACP)

The **Agent Control Protocol (ACP)** is the wire format used between the Client and the Sidecar. It uses JSON-RPC 2.0 framing over a single-client `stdio` transport.

### ACP Architecture Diagram

This diagram maps the protocol identifiers to the specific code structures that handle them.

```mermaid
graph LR
    subgraph "packages/core (TS Client)"
        direction TB
        RPC["json-rpc.ts"]
        CL["SidecarProcess"]
    end

    subgraph "agentos-sidecar (Rust Sidecar)"
        direction TB
        CORE["AcpCore"]
        PROTO["agentos_protocol"]
        KERN["agentos_kernel"]
    end

    RPC -- "JSON-RPC 2.0" --> CL
    CL -- "stdio (BARE)" --> PROTO
    PROTO -- "Dispatch" --> CORE
    CORE -- "Invoke" --> KERN
```
Sources: [packages/core/src/agent-os.ts:109-110](), [crates/agentos-sidecar-core/src/engine.rs:105-118](), [crates/client/src/lib.rs:9-13]()

### Key Protocol Features
*   **No Backwards Compatibility**: The client and sidecar must ship in same-version lockstep.
*   **Namespacing**: ACP-specific logic resides under the `dev.rivet.agent-os.acp` namespace.
*   **Session Bootstrap**: A sequence of `initialize` and `session/new` requests to establish agent capabilities.

For details on the wire format and bootstrap sequence, see [Agent Control Protocol (ACP)](#2.4).

Sources: [CLAUDE.md:20-21](), [packages/core/src/agent-os.ts:109-110](), [crates/agentos-sidecar-core/src/engine.rs:158-166]()

---

