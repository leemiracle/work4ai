<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 14 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/media/banner.png](.github/media/banner.png)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/client/Cargo.toml](crates/client/Cargo.toml)
- [crates/client/src/agent_os.rs](crates/client/src/agent_os.rs)
- [crates/client/src/config.rs](crates/client/src/config.rs)
- [crates/client/src/lib.rs](crates/client/src/lib.rs)
- [crates/execution/assets/undici-shims/crypto.cjs](crates/execution/assets/undici-shims/crypto.cjs)
- [crates/execution/assets/undici-shims/web-streams-global.js](crates/execution/assets/undici-shims/web-streams-global.js)
- [crates/native-sidecar/tests/builtin_conformance.rs](crates/native-sidecar/tests/builtin_conformance.rs)
- [crates/v8-runtime/tests/event_loop.rs](crates/v8-runtime/tests/event_loop.rs)
- [examples/vercel-eve/package.json](examples/vercel-eve/package.json)
- [justfile](justfile)
- [package.json](package.json)
- [packages/agentos/src/inspector-tabs/lib/rivet.tsx](packages/agentos/src/inspector-tabs/lib/rivet.tsx)
- [packages/build-tools/bridge-src/builtins/builtin-modules.ts](packages/build-tools/bridge-src/builtins/builtin-modules.ts)
- [packages/build-tools/bridge-src/builtins/events.ts](packages/build-tools/bridge-src/builtins/events.ts)
- [packages/build-tools/bridge-src/builtins/fetch.ts](packages/build-tools/bridge-src/builtins/fetch.ts)
- [packages/build-tools/bridge-src/builtins/process.ts](packages/build-tools/bridge-src/builtins/process.ts)
- [packages/build-tools/bridge-src/builtins/whatwg-url.ts](packages/build-tools/bridge-src/builtins/whatwg-url.ts)
- [packages/build-tools/bridge-src/polyfills/abort.ts](packages/build-tools/bridge-src/polyfills/abort.ts)
- [packages/build-tools/bridge-src/polyfills/blob-file.ts](packages/build-tools/bridge-src/polyfills/blob-file.ts)
- [packages/build-tools/bridge-src/polyfills/dom-events.ts](packages/build-tools/bridge-src/polyfills/dom-events.ts)
- [packages/build-tools/bridge-src/polyfills/index.ts](packages/build-tools/bridge-src/polyfills/index.ts)
- [packages/build-tools/bridge-src/polyfills/text-encoding.ts](packages/build-tools/bridge-src/polyfills/text-encoding.ts)
- [packages/build-tools/bridge-src/polyfills/whatwg-url.ts](packages/build-tools/bridge-src/polyfills/whatwg-url.ts)
- [packages/build-tools/bridge-src/prelude.ts](packages/build-tools/bridge-src/prelude.ts)
- [packages/build-tools/package.json](packages/build-tools/package.json)
- [packages/build-tools/scripts/build-v8-bridge.mjs](packages/build-tools/scripts/build-v8-bridge.mjs)
- [packages/core/CLAUDE.md](packages/core/CLAUDE.md)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [software/coreutils/package.json](software/coreutils/package.json)
- [software/diffutils/package.json](software/diffutils/package.json)
- [software/findutils/package.json](software/findutils/package.json)
- [software/gawk/package.json](software/gawk/package.json)
- [software/grep/package.json](software/grep/package.json)
- [software/gzip/package.json](software/gzip/package.json)
- [software/sed/package.json](software/sed/package.json)
- [software/tar/package.json](software/tar/package.json)
- [website/docs.config.mjs](website/docs.config.mjs)
- [website/public/docs/docs/frameworks/rivet.md](website/public/docs/docs/frameworks/rivet.md)
- [website/public/docs/docs/quickstart.md](website/public/docs/docs/quickstart.md)
- [website/public/images/frameworks/rivet.svg](website/public/images/frameworks/rivet.svg)
- [website/src/components/marketing/solutions/AgentOSPage.tsx](website/src/components/marketing/solutions/AgentOSPage.tsx)
- [website/src/content/docs/docs/frameworks/rivet.mdx](website/src/content/docs/docs/frameworks/rivet.mdx)
- [website/src/content/docs/docs/quickstart.mdx](website/src/content/docs/docs/quickstart.mdx)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/internal/marketing-scratch.astro](website/src/pages/internal/marketing-scratch.astro)
- [website/src/styles/global.css](website/src/styles/global.css)

</details>



This glossary defines the technical terms, abbreviations, and domain concepts specific to the agentOS codebase. It serves as a reference for onboarding engineers to understand the implementation details and data flow across the TypeScript and Rust boundaries.

## Core Concepts

### ACP (Agent Control Protocol)
The **Agent Control Protocol** is a JSON-RPC 2.0 based wire protocol used to communicate with AI agents running inside the VM. It handles session lifecycle, prompting, and permission requests.
*   **Implementation**: The protocol is defined in the `agent-os-protocol` crate [crates/native-sidecar/Cargo.toml:178-178]() and implemented as an extension in the sidecar `AcpExtension`.
*   **Data Flow**: ACP messages are wrapped in the `Ext` envelope of the underlying `secure-exec` protocol [CLAUDE.md:6-7]().

### Sidecar
A native binary (`agent-os-sidecar`) that acts as the **Trusted Computing Base (TCB)** and enforcement point. It brokers requests between the Client and the Executor.
*   **Process Management**: Sidecars can be "shared" (pooled by a `poolId`) or "explicit" [packages/core/src/agent-os.ts:97-98]().
*   **Lifecycle**: Managed via the `NativeSidecar` struct in Rust [crates/native-sidecar/tests/builtin_conformance.rs:154-154]().

### Executor
The untrusted environment where guest code (JavaScript, Python, WASM) runs. This is typically a V8 isolate or a WASM runtime. The security model assumes the executor is actively hostile [CLAUDE.md:39-40]().

### VM (Virtual Machine)
In agentOS, a "VM" refers to a specific instance of a runtime environment managed by the sidecar. It is the unit of isolation for filesystem layers, environment variables, and resource limits.
*   **Note**: The codebase explicitly uses the term "VM" instead of "sandbox" for these instances [CLAUDE.md:18-19]().

---

## Architecture & Data Flow Diagrams

### From Natural Language to Code: ACP Session Creation
This diagram shows how a high-level request to create an agent session translates into specific code entities across the TypeScript/Rust boundary.

```mermaid
graph TD
  subgraph "Client Space (packages/core)"
    A["AgentOs.openSession()"] -- "Calls" --> B["dispatchWire()"]
    B -- "JSON-RPC 2.0" --> C["SidecarBinary.spawn()"]
  end

  subgraph "Sidecar Space (crates/native-sidecar)"
    C -- "stdio/wire" --> D["dispatch_wire_blocking()"]
    D -- "Decodes" --> E["RequestPayload::CreateVmRequest"]
    E -- "Initializes" --> F["GuestRuntimeKind"]
    F --> G["V8 Isolate / WASM Runtime"]
  end

  style A stroke-width:2px
  style E stroke-width:2px
  style G stroke-dasharray: 5 5
```
**Sources:** [packages/core/src/agent-os.ts:722-725](), [crates/native-sidecar/tests/builtin_conformance.rs:167-183](), [CLAUDE.md:36-40]().

### From Natural Language to Code: Filesystem Operations
This diagram maps filesystem operations from the public API to the underlying Virtual Filesystem (VFS) implementation.

```mermaid
graph LR
  subgraph "Public API (packages/core)"
    API["vm.writeFile(path, data)"]
  end

  subgraph "Code Entity Space"
    API --> RPC["SidecarRpcClient.request()"]
    RPC --> WIRE["RootFilesystemDescriptor"]
    WIRE --> VFS["VirtualFileSystem Trait"]
    VFS --> OVERLAY["RootFilesystemMode::Ephemeral"]
  end
```
**Sources:** [packages/core/src/agent-os.ts:100-105](), [crates/native-sidecar/tests/builtin_conformance.rs:174-179](), [CLAUDE.md:66-67]().

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent Adapter** | A shim that wraps an upstream Agent SDK (e.g., Pi, Claude) to speak ACP. | [CLAUDE.md:120-121]() |
| **V8 Bridge** | A generated JavaScript seam that provides Node.js polyfills and built-ins to the V8 executor. | [packages/build-tools/scripts/build-v8-bridge.mjs:33-33]() |
| **.aospkg** | A content-addressed package format containing a header, manifest, and mount tar. | [CLAUDE.md:99-101]() |
| **Overlay FS** | A copy-on-write filesystem layer used for ephemeral VM roots. | [crates/native-sidecar/tests/builtin_conformance.rs:175-175]() |
| **Permission Responder** | A mechanism for the host to approve or deny guest resource requests. | [packages/core/src/agent-os.ts:84-86]() |
| **Tool Shim** | Host-side JavaScript functions exposed to agents as CLI commands. | [packages/core/src/agent-os.ts:21-22]() |
| **Sidecar Pool** | A mechanism to reuse a single sidecar process for multiple VM instances to save resources. | [packages/core/src/agent-os.ts:250-253]() |
| **WASI** | WebAssembly System Interface; agentOS provides a POSIX-superset on top of WASI. | [CLAUDE.md:86-88]() |

---

## Detailed Component Definitions

### Agent Sessions
An ACP session represents an active conversation with an agent.
*   **Lifecycle**: Sessions are durable and can be resumed across client restarts.
*   **Metadata**: Sessions store state, agent IDs, and sequence numbers [packages/core/src/agent-os.ts:127-138]().
*   **Events**: Events like `AcpDurablePermissionRequest` are persisted in the session history [packages/core/src/agent-os.ts:186-196]().

### V8 Bridge & Polyfills
The `v8-bridge.js` is a critical artifact that enables Node.js compatibility within the V8 isolate.
*   **Built-ins**: It provides shims for `fs`, `crypto`, `buffer`, and `process` [packages/build-tools/bridge-src/builtins/builtin-modules.ts:47-101]().
*   **Global Exposure**: Custom globals are exposed to the guest environment to match Node.js expectations [packages/build-tools/bridge-src/builtins/builtin-modules.ts:2-3]().

### Security Boundary
The primary security boundary is between the **Sidecar/Runtime** (Trusted) and the **Executor** (Untrusted).
*   **Enforcement**: The sidecar owns the VFS, mount plugins, and permission policy [CLAUDE.md:37-38]().
*   **Resource Limits**: Every limit (CPU, Memory, FDs) must be bounded by default and fail with a typed error [CLAUDE.md:47-49]().

**Sources:**
*   [CLAUDE.md:1-127]()
*   [packages/core/src/agent-os.ts:1-243]()
*   [crates/native-sidecar/tests/builtin_conformance.rs:1-190]()
*   [packages/build-tools/scripts/build-v8-bridge.mjs:1-60]()
*   [packages/build-tools/bridge-src/builtins/builtin-modules.ts:1-102]()