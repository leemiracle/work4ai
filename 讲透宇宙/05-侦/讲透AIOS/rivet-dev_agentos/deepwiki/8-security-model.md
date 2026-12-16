<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 8 Security Model · fetched 2026-11-16 -->

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/client/Cargo.toml](crates/client/Cargo.toml)
- [crates/client/src/agent_os.rs](crates/client/src/agent_os.rs)
- [crates/client/src/config.rs](crates/client/src/config.rs)
- [crates/client/src/lib.rs](crates/client/src/lib.rs)
- [docs-internal/networking-parity-spec.md](docs-internal/networking-parity-spec.md)
- [docs-internal/registry-parity-worklist.md](docs-internal/registry-parity-worklist.md)
- [justfile](justfile)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [website/src/content/docs/docs/architecture/limits-and-observability.mdx](website/src/content/docs/docs/architecture/limits-and-observability.mdx)
- [website/src/content/docs/docs/architecture/processes.mdx](website/src/content/docs/docs/architecture/processes.mdx)
- [website/src/content/docs/docs/architecture/tls-ssl.mdx](website/src/content/docs/docs/architecture/tls-ssl.mdx)
- [website/src/content/docs/docs/resource-limits.mdx](website/src/content/docs/docs/resource-limits.mdx)

</details>



The agentOS security model is built on a **defense-in-depth** architecture that separates trusted configuration from untrusted execution. It utilizes a layered isolation approach, combining in-process V8/WASM virtualization with host-level sandboxing.

## Trust Model & Boundaries

The system is divided into three primary components with strict trust boundaries. The core security objective is to protect the host and the sidecar from malicious code running within the executor.

*   **Client (Trusted):** The `AgentOs` client and its configuration (e.g., `AgentOsConfig`, permissions, network allowlists) are considered trusted. Configuration is not an attack surface; the only untrusted input is the code payload sent for execution [CLAUDE.md:36-36]().
*   **Sidecar/Runtime (Trusted - TCB):** The `agentos-sidecar` is the **Trusted Computing Base (TCB)**. It owns the kernel, VFS, mounts, permissions, and resource policy [CLAUDE.md:37-38]().
*   **Executor (Untrusted - Adversary):** The V8 isolates or WASM runtimes where guest JS/Python code executes. This layer is assumed to be actively hostile [CLAUDE.md:39-40]().

### The Security Boundary
The primary security boundary exists between the **Sidecar/Runtime and the Executor** [CLAUDE.md:42-42]().

| Boundary Component | Entity in Code | Role |
| :--- | :--- | :--- |
| **Enforcement Point** | `agentos-sidecar` | Binary that manages the VM lifecycle and protocol [crates/agentos-sidecar/Cargo.toml:283-284]() |
| **Isolation Layer** | `agentos-v8-runtime` | Virtualizes memory and CPU for guest code [crates/v8-runtime/Cargo.toml:362-362]() |
| **Policy Definition** | `Permissions` | Interface defining allowed guest actions [packages/core/src/runtime-compat.ts:194-201]() |

**Sources:** [CLAUDE.md:34-45](), [packages/core/src/runtime-compat.ts:194-201]()

## In-Process Isolation (V8/WASM)

Isolation is layered to ensure guest code cannot impact the sidecar or host. Guest code is virtualized within the host process using V8 isolates.

*   **Failure Isolation:** Every limit, timeout, and buffer must be bounded by default. Failures must propagate as hard, typed errors to the caller rather than crashing the sidecar [CLAUDE.md:47-53]().
*   **Resource Caps:** Defaults are modeled after hardened environments. CPU time, memory, and heap are strictly bounded [CLAUDE.md:47-48]().
*   **WASM Environment:** The WASM guest is a POSIX-superset of WASI, providing a process model with `fork`/`exec` through host imports while remaining within the WASM sandbox [CLAUDE.md:86-93]().

**Sources:** [CLAUDE.md:47-58](), [CLAUDE.md:86-95]()

## Permission Policies & Resource Limits

agentOS follows a **deny-by-default** model. All capabilities, from filesystem access to network egress, must be explicitly granted via the permission policy.

*   **Kernel Permissions:** Covers `fs`, `network`, `childProcess`, `env`, and `binding` access [packages/core/src/runtime-compat.ts:194-201]().
*   **Resource Limits:** The `AgentOsLimits` struct defines caps for CPU, memory, file descriptors, and WASM fuel [crates/client/src/config.rs:58-58]().

For details, see [Permissions & Resource Limits](#8.1).

## Secure-Exec Dependency Boundary

A critical architectural constraint is the "Secure-Exec Boundary" (historically referred to as the generic runtime boundary). The core execution logic must remain generic and not leak agentOS-specific concepts into the kernel.

*   **Directional Dependency:** `agentOS` packages depend on the core runtime crates, but the core runtime must never depend on high-level `agentOS` logic [CLAUDE.md:10-12]().
*   **Enforcement:** CI workflows verify boundary checks to prevent `registry` software or `agentOS` symbols from leaking into the core execution crates [CLAUDE.md:20-30]().

### Boundary Enforcement Logic
The following diagram illustrates the relationship between the trusted sidecar and the untrusted execution environment.

```mermaid
graph TD
    subgraph "Trusted Host (TCB)"
        A["AgentOs Client [crates/client]"] -- "Trusted Config" --> B["agentos-sidecar [crates/agentos-sidecar]"]
        B -- "Enforces" --> C["agentos-kernel [crates/kernel]"]
        B -- "Validates" --> D["Permissions [crates/client/src/config.rs]"]
    end

    subgraph "Untrusted Executor"
        E["V8 Isolate / WASM [crates/v8-runtime]"]
        F["Guest JS/Python/WASM Code"]
    end

    C -- "Virtualization Boundary" --> E
    E --> F
    
    style B stroke-width:4px
    style C stroke-width:4px
    style E stroke-dasharray: 5 5
```
**Sources:** [CLAUDE.md:34-45](), [crates/client/src/config.rs:55-56]()

## Sandbox Integration

While in-process isolation provides the first layer of defense, agentOS supports full Linux sandboxing via the `agent-os-sandbox` package. This provides a hybrid VM+Sandbox pattern where the executor process itself is jailed within a container or restricted environment.

For details, see [Sandbox Integration](#8.2).

## Code Entity Map: Security Components

This diagram maps the natural language security concepts to their specific implementations in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Perm["Permission Policy"]
        Limit["Resource Limits"]
        Sidecar["Sidecar TCB"]
        Protocol["ACP Protocol"]
    end

    subgraph "Code Entity Space"
        Perm --> P_Code["Permissions [packages/core/src/runtime-compat.ts:194]"]
        Limit --> L_Code["AgentOsLimits [crates/client/src/config.rs:58]"]
        Sidecar --> S_Code["AgentOsSidecar [crates/client/src/sidecar.rs:39]"]
        Protocol --> Pr_Code["ACP_EXTENSION_NAMESPACE [packages/core/src/agent-os.ts:110]"]
    end
```
**Sources:** [packages/core/src/runtime-compat.ts:194-201](), [crates/client/src/config.rs:58-58](), [packages/core/src/agent-os.ts:110-110]()

---

