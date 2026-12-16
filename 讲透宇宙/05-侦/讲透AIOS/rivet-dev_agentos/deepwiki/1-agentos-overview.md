<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 1 AgentOS Overview · fetched 2026-11-16 -->

# AgentOS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/media/banner.png](.github/media/banner.png)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [examples/vercel-eve/package.json](examples/vercel-eve/package.json)
- [justfile](justfile)
- [package.json](package.json)
- [packages/agentos/src/inspector-tabs/lib/rivet.tsx](packages/agentos/src/inspector-tabs/lib/rivet.tsx)
- [packages/core/CLAUDE.md](packages/core/CLAUDE.md)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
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



agentOS is a portable, open-source operating system designed specifically for AI agents. It provides a lightweight virtual machine (VM) environment that runs inside your existing process, offering near-zero cold starts and granular security boundaries [README.md:1-20]().

Unlike traditional sandboxes that require full Linux containers, agentOS uses an in-process kernel to manage a virtual filesystem, process table, and network stack [CLAUDE.md:86-95](). It leverages a native Rust sidecar to handle the low-level execution and isolation [CLAUDE.md:37-40]().

### Core Architectural Relationship

agentOS operates on a three-tier trust model to ensure security while maintaining high performance:

1.  **Client**: The trusted caller (e.g., your Node.js backend) that configures the VM via the `AgentOs` class [CLAUDE.md:36](), [packages/core/src/agent-os.ts:100-109]().
2.  **Sidecar/Runtime**: The Trusted Computing Base (TCB) that brokers requests and enforces policies. It owns the kernel, VFS, and resource policy [CLAUDE.md:37-38]().
3.  **Executor**: The untrusted environment (V8 isolates or WASM) where guest code and agent logic run [CLAUDE.md:39-40]().

#### System Entity Mapping

The following diagram bridges the high-level concepts to the specific code entities used to implement them.

**Diagram: System Components to Code Entities**
```mermaid
graph TD
    subgraph "Client Space (Node.js/Rust)"
        A["AgentOs Class"] -- "calls" --> B["SidecarClient"]
        C["AgentOsConfig"] -- "defines" --> A
        B -- "JsonRpcRequest" --> D
    end

    subgraph "Sidecar Space (Rust TCB)"
        D["agent-os-sidecar (Binary)"] -- "implements" --> E["AcpExtension"]
        E -- "manages" --> F["KernelProxy / VFS"]
        F -- "projects" --> G["/opt/agentos"]
    end

    subgraph "Executor Space (Guest VM)"
        H["V8 Isolate"] -- "runs" --> I["Node.js/Python Guest"]
        J["WASM Engine"] -- "runs" --> K["WASI Commands"]
    end

    D -- "isolates" --> H
    D -- "isolates" --> J
```
Sources: [packages/core/src/agent-os.ts:4-96](), [CLAUDE.md:34-45](), [CLAUDE.md:108-115]()

---

### Key Subsystems

#### 1. Agent Communication Protocol (ACP)
agentOS uses ACP to provide a unified interface for different AI agents like Pi, Claude Code, and OpenCode [README.md:160-162](). ACP handles session management, transcripts, and agent-to-host tool calls [packages/core/src/agent-os.ts:109-110]().
*   **Protocol Implementation**: Managed via `AcpExtension` in the sidecar and exposed through `openSession` and `prompt` APIs [packages/core/src/agent-os.ts:73-96]().
*   **Durable State**: Sessions are persisted in a per-VM SQLite database under the `agentos_core_*` namespace [CLAUDE.md:68-71]().

#### 2. Virtual Filesystem (VFS)
The VM environment features a sophisticated filesystem stack including overlay filesystems for copy-on-write behavior. It projects software from the host into the guest at `/opt/agentos` [CLAUDE.md:96-104]().
*   **Storage Ownership**: Filesystem storage owns `agentos_fs_*` tables in the shared SQLite DB [CLAUDE.md:66-67]().
*   **Functionality**: Exposed via `VirtualFileSystem` interface, supporting `readFile`, `writeFile`, and POSIX operations [packages/core/src/runtime-compat.ts:138-167]().

#### 3. Host Tools & Toolkits
Host tools allow agents to call JavaScript functions defined in your backend as if they were CLI commands inside the VM [README.md:18-19]().
*   **Security**: Tools are governed by granular permissions, allowing host-side validation of agent-provided arguments via Zod schemas [packages/core/src/agent-os.ts:21-22]().

#### 4. Runtime Environments
agentOS supports multiple runtimes within the same VM instance [CLAUDE.md:86-93]():
*   **JavaScript/TypeScript**: Powered by V8 isolates and `packages/core` execution logic [CLAUDE.md:8-9]().
*   **WASM**: Used for high-performance CLI tools (e.g., `ripgrep`, `git`) built against the `wasm32-wasip1` target [CLAUDE.md:127-130]().
*   **Python**: Supported via Pyodide integration [CLAUDE.md:39]().

**Diagram: Execution Flow (Client to Guest)**
```mermaid
sequenceDiagram
    participant C as AgentOs (TS/Rust Client)
    participant S as agent-os-sidecar (Rust)
    participant V as VFS / /opt/agentos
    participant E as Executor (V8/WASM)

    C->>S: resolvePublishedSidecarBinary()
    C->>S: ACP_CREATE_SESSION (JSON-RPC)
    S->>V: Mount .aospkg to /opt/agentos/pkgs
    S->>E: instantiate_isolate()
    C->>S: vm.exec("ls /workspace")
    S->>E: run_wasm("ls.wasm")
    E->>V: posix_syscalls (read dir)
    V-->>E: DirEntries
    E-->>C: Stdout/ExitCode
```
Sources: [CLAUDE.md:96-104](), [packages/core/src/agent-os.ts:97-98](), [packages/core/src/runtime-compat.ts:39-79]()

---

### Child Pages

For deeper technical dives into specific areas of agentOS, see the following sections:

*   **[Getting Started & Quickstart](#1.1)**: Installation instructions and running your first agent session using the `agentOS` and `setup` APIs [README.md:30-58]().
*   **[Repository Structure & Monorepo Layout](#1.2)**: Understanding the pnpm/Cargo workspace and where different components (packages, crates, registry) live [pnpm-workspace.yaml:1-40](), [package.json:8-22]().

---
Sources: [CLAUDE.md:1-130](), [README.md:1-162](), [packages/core/src/agent-os.ts:1-240](), [packages/core/src/runtime-compat.ts:1-242](), [pnpm-workspace.yaml:1-68]()

---

