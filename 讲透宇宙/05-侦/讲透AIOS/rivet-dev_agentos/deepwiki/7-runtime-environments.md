<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 7 Runtime Environments · fetched 2026-11-16 -->

# Runtime Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/bridge/bridge-contract.json](crates/bridge/bridge-contract.json)
- [crates/client/tests/loopback_probe_e2e.rs](crates/client/tests/loopback_probe_e2e.rs)
- [crates/execution/assets/runners/python-runner.mjs](crates/execution/assets/runners/python-runner.mjs)
- [crates/execution/src/javascript.rs](crates/execution/src/javascript.rs)
- [crates/execution/src/lib.rs](crates/execution/src/lib.rs)
- [crates/execution/src/python.rs](crates/execution/src/python.rs)
- [crates/execution/tests/permission_flags.rs](crates/execution/tests/permission_flags.rs)
- [crates/execution/tests/python.rs](crates/execution/tests/python.rs)
- [crates/execution/tests/python_prewarm.rs](crates/execution/tests/python_prewarm.rs)
- [crates/native-sidecar/src/execution/process_events.rs](crates/native-sidecar/src/execution/process_events.rs)
- [crates/native-sidecar/src/plugins/host_dir.rs](crates/native-sidecar/src/plugins/host_dir.rs)
- [crates/sidecar-protocol/src/wire.rs](crates/sidecar-protocol/src/wire.rs)
- [crates/vfs/src/posix/mount_table.rs](crates/vfs/src/posix/mount_table.rs)
- [crates/vfs/src/posix/tar_fs.rs](crates/vfs/src/posix/tar_fs.rs)
- [packages/browser/package.json](packages/browser/package.json)
- [packages/build-tools/bridge-src/builtins/net.ts](packages/build-tools/bridge-src/builtins/net.ts)
- [packages/build-tools/bridge-src/global-exposure.ts](packages/build-tools/bridge-src/global-exposure.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/posix/package.json](packages/posix/package.json)
- [packages/runtime-browser/scripts/check-bridge-contract.mjs](packages/runtime-browser/scripts/check-bridge-contract.mjs)

</details>



AgentOS supports multiple execution environments to ensure code can run securely and consistently across different platforms. The system abstracts these environments into "runtimes," allowing agents to execute JavaScript, Python, and POSIX-compliant binaries while maintaining a strict security boundary between the **Sidecar** (Trusted) and the **Executor** (Untrusted) [crates/execution/src/javascript.rs:10-14]().

## Execution Architecture

The runtime architecture is designed around layered isolation. Untrusted guest code is virtualized within the host process using V8 isolates for JavaScript or WASM for compiled languages. The sidecar manages these processes, enforcing `PermissionsPolicy` [crates/sidecar-protocol/src/wire.rs:65-78]() and `JavascriptExecutionLimits` [crates/execution/src/javascript.rs:162-164]().

### Conceptual Mapping: Environment to Code Entities

The following diagram illustrates how high-level execution environments map to specific packages and driver implementations within the codebase.

"Environment Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        JS["Node.js / V8"]
        BR["Web Browser"]
        PY["Python"]
        PX["POSIX / Shell"]
    end

    subgraph "Code Entity Space"
        ND["@rivet-dev/agentos-core"]
        BD["@rivet-dev/agentos-browser"]
        PD["@rivet-dev/agentos-python"]
        PS["@rivet-dev/agentos-posix"]
        
        JS --> ND
        BR --> BD
        PY --> PD
        PX --> PS

        ND --> ND_D["V8RuntimeHost"]
        BD --> BD_D["BrowserDriver"]
        PD --> PD_D["PythonExecutionEngine"]
        PS --> PS_D["WasiRuntime"]
    end
```
Sources: [packages/core/package.json:2-3]() | [packages/browser/package.json:2-3]() | [crates/execution/src/javascript.rs:10-12]() | [crates/execution/src/python.rs:4-6]()

---

## Supported Runtimes

### 1. Node.js / V8
The primary environment for server-side execution. It utilizes V8 isolates to provide high-performance execution with bounded resource limits (CPU, memory, stack). The `V8RuntimeHost` manages `V8SessionHandle` instances to control guest execution [crates/execution/src/javascript.rs:10-12](). It uses a specialized `NodeImportCache` to accelerate module loading [crates/execution/src/javascript.rs:2-4]().

### 2. Browser Runtime
The `@rivet-dev/agentos-browser` package enables AgentOS to run directly in web browsers [packages/browser/package.json:2-3](). It leverages Web Workers for isolation and implements a specialized protocol for communication between the main thread and the worker-based executor.

*   **Key Components:** `BrowserDriver`, `WorkerProtocol`, and OPFS (Origin Private File System) for persistence.
*   **Details:** For details, see [Browser Runtime (packages/browser)](#7.1).

### 3. Python (Pyodide)
Python support is provided via the `PythonExecutionEngine` [crates/execution/src/python.rs:4-6](), which utilizes **Pyodide** (a WASM-based Python distribution). This allows agents to run data science libraries like `numpy` and `pandas` [crates/execution/assets/runners/python-runner.mjs:32-33]() within the same virtualized filesystem. The runtime uses a `PythonVfsRpcMethod` bridge to route filesystem and network calls back to the sidecar [crates/execution/src/python.rs:48-72]().

*   **Details:** For details, see [Python & POSIX Runtimes](#7.2).

### 4. POSIX (WASI)
The `@rivet-dev/agentos-posix` package provides a WASI-based Unix userland [packages/posix/package.json:4](). It allows the execution of compiled binaries and provides a headless TTY experience using `@xterm/headless` [packages/posix/package.json:30]().

*   **Details:** For details, see [Python & POSIX Runtimes](#7.2).

---

## Runtime Lifecycle & Driver Interface

All runtimes adhere to driver patterns that manage the lifecycle of the "Executor." The sidecar provides a `RuntimeContext` [crates/execution/src/javascript.rs:14-15]() and handles events via an `EventSender` [crates/execution/src/javascript.rs:16-17]().

### Runtime Driver Interaction

The diagram below shows how the `V8RuntimeHost` in the sidecar interacts with guest execution through the `RuntimeCommand` protocol.

"Driver Implementation Flow"
```mermaid
graph LR
    subgraph "Sidecar (Trusted)"
        V8H["V8RuntimeHost"]
        RC["RuntimeCommand"]
    end

    subgraph "Executor (Untrusted)"
        direction TB
        V8["V8 Isolate (JS)"]
        PY["python-runner.mjs"]
        WASM["WASI (POSIX)"]
    end

    V8H --> RC
    RC -- "WarmSessionHint" --> V8
    RC -- "StartPythonExecution" --> PY
    RC -- "WasiStart" --> WASM
```
Sources: [crates/execution/src/javascript.rs:10-15]() | [crates/execution/src/python.rs:3-6]() | [crates/execution/assets/runners/python-runner.mjs:15-21]()

---

## Playground Environment
The Playground is a specialized implementation designed for demonstration and development. It bundles the browser runtime into a single worker (`agent-os-worker.js`) and integrates with frontend editors like Monaco.

*   **Details:** For details, see [Playground](#7.3).

## Security & Isolation Limits
Regardless of the environment, AgentOS enforces strict resource limits via `JavascriptExecutionLimits` [crates/execution/src/javascript.rs:162-164]() and `PythonExecutionLimits` [crates/execution/src/python.rs:4-6]():
*   **Memory:** Configurable `max_old_space_mb`, defaults to 0 (host-defined) for Python [crates/execution/src/python.rs:42]().
*   **CPU:** `DEFAULT_V8_CPU_TIME_LIMIT_MS` set to 30,000ms [crates/execution/src/javascript.rs:152]().
*   **Network:** Managed via `PermissionsPolicy` with a default-deny model [crates/sidecar-protocol/src/wire.rs:105-109]().

Sources: [crates/execution/src/javascript.rs:1-170]() | [crates/execution/src/python.rs:1-142]() | [packages/browser/package.json:1-48]() | [packages/posix/package.json:1-35]() | [crates/sidecar-protocol/src/wire.rs:65-120]()

---

