# Page: AgentOS Overview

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

# Page: Getting Started & Quickstart

# Getting Started & Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentos-sidecar/src/acp/runtime.rs](crates/agentos-sidecar/src/acp/runtime.rs)
- [examples/agent-to-agent/package.json](examples/agent-to-agent/package.json)
- [examples/approvals/package.json](examples/approvals/package.json)
- [examples/authentication/package.json](examples/authentication/package.json)
- [examples/bindings/package.json](examples/bindings/package.json)
- [examples/claude/package.json](examples/claude/package.json)
- [examples/codex/package.json](examples/codex/package.json)
- [examples/core/README.md](examples/core/README.md)
- [examples/core/config-reference.ts](examples/core/config-reference.ts)
- [examples/core/hooks.ts](examples/core/hooks.ts)
- [examples/core/mounts.ts](examples/core/mounts.ts)
- [examples/core/package.json](examples/core/package.json)
- [examples/core/vm.ts](examples/core/vm.ts)
- [examples/crash-course/package.json](examples/crash-course/package.json)
- [examples/cron/package.json](examples/cron/package.json)
- [examples/custom/package.json](examples/custom/package.json)
- [examples/quickstart/package.json](examples/quickstart/package.json)
- [examples/vercel-eve/README.md](examples/vercel-eve/README.md)
- [examples/vercel-eve/agent/agent.ts](examples/vercel-eve/agent/agent.ts)
- [examples/vercel-eve/agent/sandbox.ts](examples/vercel-eve/agent/sandbox.ts)
- [examples/vercel-eve/tsconfig.json](examples/vercel-eve/tsconfig.json)
- [examples/vercel-eve/world.ts](examples/vercel-eve/world.ts)
- [packages/eve/README.md](packages/eve/README.md)
- [scripts/verify-check-types.mjs](scripts/verify-check-types.mjs)
- [website/public/docs/docs/frameworks/vercel-eve.md](website/public/docs/docs/frameworks/vercel-eve.md)
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx](website/src/content/docs/docs/frameworks/vercel-eve.mdx)

</details>



AgentOS is a portable, open-source operating system designed specifically for AI agents. Unlike traditional sandboxes that require full Linux containers, AgentOS runs as a lightweight, in-process VM. This architecture enables cold starts in approximately 6ms and significantly lower memory overhead by running directly within your backend process.

## Installation

AgentOS is distributed via npm. To get started, you need the core SDK and relevant agent software packages. For standard applications, `@rivet-dev/agentos` provides the high-level API, while `@rivet-dev/agentos-core` is used for standalone VM instances [examples/core/vm.ts:5-8]().

```bash
# Install the main SDK
npm install @rivet-dev/agentos

# Install specific agent software (e.g., Pi)
npm install @agentos-software/pi
```

## Minimal Example

The following example demonstrates the basic lifecycle using the `AgentOs` class: booting the VM, executing a shell command, and performing filesystem operations [examples/core/vm.ts:1-42]().

```ts
import { AgentOs } from "@rivet-dev/agentos";
import pi from "@agentos-software/pi";
import { resolve } from "node:path";

// 1. Initialize the VM with a local SQLite database for persistence
const vm = await AgentOs.create({
  database: {
    type: "sqlite_file",
    path: resolve(".agentos/agentos.sqlite"),
  },
  software: [pi],
});

// 2. Execute a one-shot shell command
const result = await vm.process.exec("echo hello");
console.log(result.stdout); // "hello\n"

// 3. Perform filesystem operations
await vm.filesystem.writeFile("/home/agentos/hello.txt", "Hello, world!");
const content = await vm.filesystem.readFile("/home/agentos/hello.txt");
console.log(new TextDecoder().decode(content));

// 4. Open an agent session (requires ACP negotiation)
await vm.sessions.open({
  agent: "pi",
  env: { ANTHROPIC_API_KEY: process.env.ANTHROPIC_API_KEY! },
});

// 5. Prompt the agent
const response = await vm.sessions.prompt({
  content: [{ type: "text", text: "What files are in /home/agentos?" }],
});
```

**Sources:** [examples/core/vm.ts:1-115](), [examples/core/config-reference.ts:7-20]()

---

## Basic VM Lifecycle

The `AgentOs` class is the primary entry point for managing the VM lifecycle, coordinating between the TypeScript host and the Rust sidecar [examples/core/vm.ts:10-16]().

### 1. Creation & Boot
`AgentOs.create(options)` initializes the guest environment. During boot:
- The system resolves the **Sidecar** binary (the native Rust executor) [examples/core/config-reference.ts:19]().
- **Virtual Filesystem (VFS)** layers are mounted. Software packages like `pi` provide their own VFS layers projected into the VM [examples/core/config-reference.ts:11-12]().
- A persistence layer (e.g., SQLite) is attached to track session history and cron states [examples/core/vm.ts:11-14]().

### 2. Session Management
Sessions are managed via the `vm.sessions` namespace. `open()` negotiates the **Agent Control Protocol (ACP)** and records the session durably [examples/core/vm.ts:93-97](). Sessions can be `unload()`ed to release memory while preserving history in the database for later restoration [examples/core/vm.ts:114-115]().

### 3. Execution & Networking
- **Processes**: `vm.process.exec` for one-shot commands and `vm.process.spawn` for long-running processes with TTY/stdio streams [examples/core/vm.ts:47-69]().
- **Networking**: `vm.network.httpRequest` allows the host to communicate with servers running inside the VM, bypassing standard SSRF risks via a controlled virtual network [examples/core/vm.ts:120-131]().

### 4. Scheduling
The `vm.cron` namespace allows scheduling both shell commands and agent prompts to run at specific intervals using standard cron syntax [examples/core/vm.ts:136-160]().

**Sources:** [examples/core/vm.ts:1-163](), [examples/core/config-reference.ts:1-21]()

---

## Quickstart Examples Directory

The `examples/quickstart` directory contains specialized scripts for various integration patterns [examples/quickstart/package.json:7-23]().

| Script | Purpose | Entry Point |
| :--- | :--- | :--- |
| `npm run hello-world` | Basic VM boot and prompt | `src/hello-world.ts` |
| `npm run filesystem` | Advanced VFS operations and recursive readdir | `src/filesystem.ts` |
| `npm run processes` | Process spawning, signals, and stdin/stdout handling | `src/processes.ts` |
| `npm run network` | Running an HTTP server inside the VM and calling it | `src/network.ts` |
| `npm run cron` | Scheduling background tasks and summaries | `src/cron.ts` |
| `npm run sandbox` | Integrating with Docker-backed sandboxes | `src/sandbox.ts` |
| `npm run s3-filesystem` | Mounting external S3 buckets as VFS layers | `src/s3-filesystem.ts` |

### Integration with Frameworks (Vercel Eve)
AgentOS provides specific adapters for frameworks like Vercel Eve, mapping Eve sandbox sessions to durable AgentOS actors [website/src/content/docs/docs/frameworks/vercel-eve.mdx:18]().

```ts
// examples/vercel-eve/agent/sandbox.ts
import { agentOSBackend } from "@rivet-dev/agentos-eve";
import { defineSandbox } from "eve/sandbox";
import { registry } from "../actors";

export default defineSandbox({
  backend: agentOSBackend({ actor: "vm", registry }),
});
```

**Sources:** [examples/quickstart/package.json:1-43](), [website/src/content/docs/docs/frameworks/vercel-eve.mdx:1-163](), [packages/eve/README.md:1-94]()

---

## Data Flow: Host to Guest

The following diagram illustrates how a command initiated in the TypeScript SDK flows through the system to execute in the isolated environment.

### Command Execution Flow
```mermaid
graph TD
    subgraph "Host (Node.js Process)"
        A["AgentOs.process.exec('ls')"] -- "JSON-RPC 2.0" --> B["Sidecar Client"]
    end

    subgraph "Sidecar (Native Rust Binary)"
        B -- "ACP / IPC" --> C["Sidecar RPC Handler"]
        C -- "Kernel Call" --> D["Executor / VFS"]
    end

    subgraph "Guest (Isolated VM Environment)"
        D -- "Spawn" --> E["/bin/sh -c 'ls'"]
        E -- "Read/Write" --> F["Overlay Filesystem"]
    end

    F -- "Data" --> E
    E -- "Stdout/ExitCode" --> C
    C -- "Result DTO" --> A
```
**Sources:** [examples/core/vm.ts:18-19](), [examples/core/config-reference.ts:18-20](), [website/src/content/docs/docs/frameworks/vercel-eve.mdx:18]()

---

## Public API Surface

The SDK surface is organized into functional namespaces on the `AgentOs` instance [examples/core/vm.ts:23-161]().

### Primary Namespaces
- `vm.filesystem`: Methods for VFS interaction (`readFile`, `writeFile`, `mkdir`, `readdirRecursive`) [examples/core/vm.ts:25-38]().
- `vm.process`: Methods for execution (`exec`, `spawn`, `signal`, `writeStdin`) [examples/core/vm.ts:49-68]().
- `vm.sessions`: Management of agent lifecycles and ACP prompts [examples/core/vm.ts:93-114]().
- `vm.network`: Virtual networking and guest HTTP access [examples/core/vm.ts:129-130]().
- `vm.cron`: Task scheduling and job management [examples/core/vm.ts:137-159]().

### Code Entity Mapping
Mapping high-level concepts to implementation classes and entry points.

```mermaid
graph LR
    subgraph "Natural Language Space"
        VM["Virtual Machine"]
        AGENT["AI Agent"]
        STORAGE["Persistent Storage"]
        NETWORK["Guest Network"]
    end

    subgraph "Code Entity Space"
        VM --- AgentOs["AgentOs (examples/core/vm.ts)"]
        AGENT --- Sessions["vm.sessions (examples/core/vm.ts)"]
        STORAGE --- DB["sqlite_file (examples/core/vm.ts)"]
        NETWORK --- VmFetch["vm.network (examples/core/vm.ts)"]
    end
```
**Sources:** [examples/core/vm.ts:5-163](), [examples/core/config-reference.ts:1-21](), [packages/eve/README.md:19-28]()

---

# Page: Repository Structure & Monorepo Layout

# Repository Structure & Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/media/banner.png](.github/media/banner.png)
- [.github/workflows/ci-nightly.yml](.github/workflows/ci-nightly.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/node-compatibility-status.md](docs/node-compatibility-status.md)
- [examples/vercel-eve/package.json](examples/vercel-eve/package.json)
- [package.json](package.json)
- [packages/agentos/src/inspector-tabs/lib/rivet.tsx](packages/agentos/src/inspector-tabs/lib/rivet.tsx)
- [packages/browser/package.json](packages/browser/package.json)
- [packages/core/CLAUDE.md](packages/core/CLAUDE.md)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/tests/native-sidecar-process.nightly.test.ts](packages/core/tests/native-sidecar-process.nightly.test.ts)
- [packages/core/tests/vim-interactive.nightly.test.ts](packages/core/tests/vim-interactive.nightly.test.ts)
- [packages/posix/package.json](packages/posix/package.json)
- [packages/runtime-core/package.json](packages/runtime-core/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check-layout.mjs](scripts/check-layout.mjs)
- [scripts/check-layout.test.mjs](scripts/check-layout.test.mjs)

</details>



This page details the AgentOS monorepo organization, build systems, and workspace configurations. The repository is a polyglot monorepo utilizing **pnpm** for TypeScript/JavaScript management and **Cargo** for Rust crates, unified by a **Turborepo** pipeline.

## Workspace Overview

AgentOS is structured to support cross-language development between its TypeScript core and Rust-based sidecar/execution layers.

### Monorepo Map

| Directory | Purpose | Key Entities |
| :--- | :--- | :--- |
| `packages/` | TypeScript/JS libraries and runtimes. | `@rivet-dev/agentos-core`, `packages/browser` |
| `crates/` | Rust-based sidecar and client logic. | `agentos-sidecar`, `agentos-protocol` |
| `registry/` | Agent adapters and software definitions. | `registry/agent/pi`, `registry/agent/claude` |
| `software/` | WASM command binaries and agent adapters. | `software/pi`, `software/claude` |
| `examples/` | Integration examples and quickstart guides. | `examples/quickstart` |
| `scripts/` | Tooling for publishing and protocol generation. | `scripts/publish`, `compile-agentos-protocol.mjs` |
| `website/` | Documentation site (Astro/Starlight). | `agentos-sdk.dev` |
| `toolchain/` | C/Rust toolchain for building WASI binaries. | `toolchain/Makefile` |

**Sources:** [pnpm-workspace.yaml:1-32]()

---

## TypeScript Workspace (pnpm)

The TypeScript workspace is defined in `pnpm-workspace.yaml`. It manages dependencies for the core library, browser runtimes, and the agent registry.

### Package Catalogs
The monorepo uses pnpm **catalogs** to maintain consistent versions of shared software packages across the workspace, particularly for the `rivetkit` and `@agentos-software` namespaces. For example, `rivetkit` and `@rivetkit/react` are pinned to version `2.3.9` via the `rivetkit` catalog [pnpm-workspace.yaml:60-62]().

```yaml
catalogs:
  rivetkit:
    rivetkit: 2.3.9
    '@rivetkit/react': 2.3.9
```

### Key Packages
- **`@rivet-dev/agentos-core`**: The primary entry point for Node.js environments. It handles VM lifecycle, VFS management, and sidecar spawning [packages/core/package.json:2-11]().
- **`@rivet-dev/agentos-sandbox`**: Integration layer for Docker-backed execution [pnpm-workspace.yaml:2]().
- **`@rivet-dev/agentos-browser`**: Implementation of the runtime for Web Workers [pnpm-workspace.yaml:8]().
- **`@rivet-dev/agentos-posix`**: Provides the POSIX runtime driver for WASI-based Unix userland [packages/posix/package.json:1-3]().
- **`@rivet-dev/agentos-apps`**: Package for HTTP app hosting [pnpm-workspace.yaml:3]().
- **`@rivet-dev/agentos-toolchain`**: CLI for managing software packages [pnpm-workspace.yaml:5]().

**Sources:** [pnpm-workspace.yaml:2-23](), [packages/core/package.json:2-11](), [packages/posix/package.json:1-3]()

---

## Rust Workspace (Cargo)

The Rust workspace manages native components that provide the secure execution environment and the Agent Control Protocol (ACP) implementation.

### Workspace Members
The `crates/` directory contains Rust crates. While `Cargo.toml` is not provided, the `ci-nightly.yml` workflow indicates the presence of several key Rust crates:
- **`agentos-protocol`**: Likely contains the protocol definitions for ACP.
- **`agentos-sidecar`**: The native binary that manages the VM process and handles RPC requests from the TypeScript core.
- **`agentos-native-sidecar`**: Another sidecar variant, possibly for native execution.
- **`agentos-native-baseline`**: Used for benchmarking native performance.

The CI workflow explicitly excludes `agentos-sidecar-browser` and `agentos-native-sidecar-browser` during checks and tests, suggesting these are browser-specific sidecar implementations [ci-nightly.yml:51-52]().

### Dependency Linkage
The `ci-nightly.yml` workflow shows `cargo check --workspace` and `cargo clippy --workspace`, indicating that these crates are part of a unified Cargo workspace. The build process for sidecars is explicitly managed: `cargo build -p agentos-sidecar -p agentos-native-sidecar` [ci-nightly.yml:55]().

**Sources:** [ci-nightly.yml:51-52](), [ci-nightly.yml:55](), [ci-nightly.yml:78-80]()

---

## Build Pipeline & Data Flow

AgentOS uses **Turbo** to orchestrate builds across the polyglot boundary. A critical part of the build process is the generation of protocol buffers/code for ACP.

### Protocol Compilation
The `agentos-protocol` defines the communication schema between the Client and the Sidecar. The TypeScript core triggers a compilation step to ensure types match the Rust definitions. This is handled by `build:agentos-protocol` script in `packages/core/package.json` [packages/core/package.json:55]().

**Data Flow: Protocol Generation**
```mermaid
graph TD
    subgraph "crates/agentos-protocol"
        Schema["ACP Schema (.vbare)"]
        RustGen["rivet-vbare-compiler (Rust)"]
    end

    subgraph "packages/core"
        JSGen["scripts/compile-agentos-protocol.mjs"]
        TS_Types["dist/agent-os-protocol.d.ts"]
    end

    Schema --> RustGen
    RustGen --> JSGen
    JSGen --> TS_Types
```
**Sources:** [packages/core/package.json:55]()

### Turbo Pipeline
The root `package.json` defines tasks that Turbo executes in dependency order:
1. **`build`**: Runs `turbo build`. For `packages/core`, this involves `build:protocols` followed by `tsc` [package.json:10](), [packages/core/package.json:53]().
2. **`test`**: Executes `vitest` for TypeScript and `cargo test` for Rust, with concurrency controls and filters for specific packages [package.json:11]().
3. **`check-types`**: Verifies TypeScript types across the workspace, excluding certain browser-related packages [package.json:17]().
4. **`lint` / `fmt`**: Uses Biome for code linting and formatting [package.json:18-19]().

The `pnpm-lock.yaml` shows `turbo` as a dev dependency in the root `package.json` [pnpm-lock.yaml:82-83]().

**Sources:** [package.json:9-22](), [packages/core/package.json:53](), [pnpm-lock.yaml:82-83]()

---

## Code Entity Mapping

The following diagram maps high-level architectural components to their specific locations and implementation entities within the monorepo.

**System-to-Code Mapping**
```mermaid
graph LR
    subgraph "Host Environment (TypeScript)"
        VM_Class["AgentOs Class"] -- "spawns" --> Sidecar_Bin["agentos-sidecar (Rust)"]
        VM_Class --- Core_Pkg["@rivet-dev/agentos-core"]
        Core_Pkg -- "uses" --> RuntimeCore_Pkg["@rivet-dev/agentos-runtime-core"]
    end

    subgraph "Sidecar / Executor (Rust)"
        Sidecar_Bin --- Sidecar_Crate["crates/agentos-sidecar"]
        Sidecar_Bin -- "implements" --> ACP["AcpRequest / AcpResponse"]
        ACP --- Protocol_Crate["crates/agentos-protocol"]
        Sidecar_Crate -- "uses" --> V8Runtime_Crate["crates/v8-runtime"]
        Sidecar_Crate -- "uses" --> Execution_Crate["crates/execution"]
    end

    subgraph "Software & Adapters"
        Pi_Software["software/pi"] -- "provides" --> Pi_Adapter["@agentos-software/pi"]
        Claude_Software["software/claude"] -- "provides" --> Claude_Adapter["@agentos-software/claude-code"]
        OpenCode_Software["software/opencode"] -- "provides" --> OpenCode_Adapter["@agentos-software/opencode"]
        Common_Software["software/common"] -- "provides" --> Common_Adapter["@agentos-software/common"]
    end

    Core_Pkg -- "loads" --> Pi_Adapter
    Core_Pkg -- "loads" --> Claude_Adapter
    Core_Pkg -- "loads" --> OpenCode_Adapter
    Core_Pkg -- "loads" --> Common_Adapter
```

**Sources:** [packages/core/package.json:65-70](), [pnpm-lock.yaml:28-42](), [packages/core/CLAUDE.md:16-17]()

### Software & Examples Structure
The `software/` directory contains WASM command binaries and agent adapters. These are treated as pnpm workspace packages, allowing them to be linked and used by other packages. For instance, `@agentos-software/pi` is linked from `software/pi` [pnpm-workspace.yaml:24](), [pnpm-lock.yaml:40-41]().

The `examples/` directory contains various usage examples, each configured as a pnpm workspace package. This ensures that `turbo check-types` covers all embeddable examples [pnpm-workspace.yaml:26-31](). Examples include `agent-to-agent`, `approvals`, and `apps-ai-builder` [pnpm-lock.yaml:101-232]().

**Sources:** [pnpm-workspace.yaml:24](), [pnpm-workspace.yaml:26-31](), [pnpm-lock.yaml:28-42](), [pnpm-lock.yaml:101-232]()

---

# Page: Core Architecture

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

# Page: TypeScript Core (packages/core)

# TypeScript Core (packages/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [crates/actor-uds-client/protocol/v1.bare](crates/actor-uds-client/protocol/v1.bare)
- [crates/actor-uds-client/src/lib.rs](crates/actor-uds-client/src/lib.rs)
- [crates/actor-uds-client/tests/client.rs](crates/actor-uds-client/tests/client.rs)
- [crates/agentos-sidecar/src/session_store/performance_tests.rs](crates/agentos-sidecar/src/session_store/performance_tests.rs)
- [crates/native-sidecar/src/vm_sqlite.rs](crates/native-sidecar/src/vm_sqlite.rs)
- [crates/native-sidecar/tests/chunked_actor_sqlite.rs](crates/native-sidecar/tests/chunked_actor_sqlite.rs)
- [crates/vm-config/src/lib.rs](crates/vm-config/src/lib.rs)
- [justfile](justfile)
- [packages/browser/package.json](packages/browser/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/pnpm-lock.yaml](packages/core/pnpm-lock.yaml)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/layers.ts](packages/core/src/layers.ts)
- [packages/core/src/options-schema.ts](packages/core/src/options-schema.ts)
- [packages/core/src/packages.ts](packages/core/src/packages.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [packages/core/tests/leak-agent-os-processes.test.ts](packages/core/tests/leak-agent-os-processes.test.ts)
- [packages/core/tests/options-schema.test.ts](packages/core/tests/options-schema.test.ts)
- [packages/core/tests/pi-sdk-adapter.test.ts](packages/core/tests/pi-sdk-adapter.test.ts)
- [packages/posix/package.json](packages/posix/package.json)
- [website/src/content/docs/docs/custom-software/definition.mdx](website/src/content/docs/docs/custom-software/definition.mdx)

</details>



The `@rivet-dev/agentos-core` package provides the primary TypeScript SDK for managing the lifecycle of agentOS virtual machines. It serves as the orchestration layer that bridges high-level agent requests to the low-level Rust sidecar execution environment.

## The AgentOs Class

The `AgentOs` class is the central entry point for the SDK. It manages VM creation, session handling, and filesystem operations by proxying requests to a native sidecar process via a JSON-RPC based protocol.

### VM Creation & Lifecycle
VMs are created using the static `AgentOs.create()` method. This method initializes the sidecar (if not already running), bootstraps the virtual filesystem, and establishes an authenticated session with the sidecar kernel.

| Component | Role |
| :--- | :--- |
| `AgentOs.create()` | Static factory that orchestrates sidecar resolution and VM bootstrap. [packages/core/src/agent-os.ts:464-500]() |
| `AgentOsSidecar` | Manages the lifecycle of the `agent-os-sidecar` binary process. [packages/core/src/agent-os.ts:250-259]() |
| `NativeSidecarKernelProxy` | Implements the `Kernel` interface by forwarding calls to the sidecar. [packages/core/src/sidecar/rpc-client.ts:19-24]() |

### Software Loading & Projection
agentOS uses a "projection" mechanism to make host-side software (npm packages, WASM binaries) available inside the VM without requiring manual installation.

1.  **Software Descriptors**: Software is defined using `SoftwareEntry` objects which specify required package paths. [packages/core/src/packages.ts:9-14]()
2.  **Projection**: During VM creation, the SDK resolves these packages on the host and configures the sidecar to mount them into the VM's `/opt/agentos` projection. [packages/core/src/agent-os.ts:550-570]()
3.  **Snapshot Bundling**: The `resolveAgentSnapshotBundle` function allows resolving an esbuild IIFE bundle from the host to be evaluated into the V8 startup snapshot for performance. [packages/core/src/packages.ts:41-60]()

**Sources:** [packages/core/src/agent-os.ts:464-600](), [packages/core/src/packages.ts:1-60](), [CLAUDE.md:96-104]()

---

## Filesystem Architecture

agentOS employs a layered filesystem approach to provide a consistent environment for agents while allowing flexible host integration.

### Filesystem Layers & Overlay
The VM filesystem is typically structured as an **Overlay Filesystem**. This allows a read-only base layer (containing the OS userland) to be combined with a writable "upper" layer.

*   **Base Filesystem Bootstrap**: The `KERNEL_POSIX_BOOTSTRAP_DIRS` provides the initial set of directories required for a POSIX-like environment (e.g., `/dev`, `/proc`, `/tmp`, `/bin`). [packages/core/src/runtime-compat.ts:39-79]()
*   **Overlay Mode**: Changes made by the agent are stored in the overlay, preserving the integrity of the base layers. [CLAUDE.md:37-38]()
*   **SQLite Persistence**: Filesystem metadata and blocks can be persisted in a per-VM SQLite database, managed by the `agentos_fs_*` schema. [CLAUDE.md:61-67]()

### Mount Plugins
Users can attach external storage to the VM using various mount backends:
*   **Host Directory**: `NodeModulesMountConfig` allows mounting host-side node modules. [packages/core/src/runtime-compat.ts:11-11]()
*   **Virtual Filesystem (VFS)**: Any object implementing the `VirtualFileSystem` interface can be mounted. [packages/core/src/runtime-compat.ts:138-167]()

### Code Entity Space: Filesystem Mapping
This diagram shows how TypeScript classes interact with the VFS traits and Sidecar RPC.

Title: Filesystem Entity Interaction
```mermaid
graph TD
    subgraph "TypeScript Space (packages/core)"
        A["AgentOs"] -- "mountFs()" --> B["VirtualFileSystem (Interface)"]
        B --> C["LocalCompatMount"]
        A -- "proxies to" --> E["NativeSidecarKernelProxy"]
    end

    subgraph "RPC / Wire Space"
        E -- "serializeMountConfigForSidecar()" --> F["SidecarMountDescriptor"]
    end

    subgraph "Sidecar Space (Rust)"
        F -- "interpreted by" --> G["VfsLayer (Rust Trait)"]
    end
```
**Sources:** [packages/core/src/runtime-compat.ts:138-167](), [packages/core/src/sidecar/rpc-client.ts:272-277](), [packages/core/src/sidecar/rpc-client.ts:23-24]()

---

## Sidecar RPC Client

The `NativeSidecarKernelProxy` and related classes are responsible for the low-level communication with the `agent-os-sidecar` binary.

### Framing and Serialization
Communication happens over JSON-RPC 2.0 with specific handling for high-performance binary data.
*   **JSON-RPC 2.0**: The protocol used for requests and notifications. [packages/core/src/agent-os.ts:23-27]()
*   **BARE Codec**: Used for high-performance binary serialization, particularly for the Agent Control Protocol (ACP) and sidecar extensions. [packages/core/package.json:73-73]()

### Process & Shell Management
The sidecar manages real OS processes and PTYs (Pseudo-Terminals) for the VM.
*   **`spawn()`**: Creates a managed process in the sidecar. The client tracks the PID and streams output events. [packages/core/src/runtime-compat.ts:225-232]()
*   **`openShell()`**: Allocates a PTY in the sidecar, allowing for interactive terminal sessions. [packages/core/src/runtime-compat.ts:244-253]()
*   **Signal Handling**: Signals like `SIGTERM` are mapped from TypeScript to sidecar-specific signal names. [packages/core/src/sidecar/rpc-client.ts:268-270]()

### System Flow: Command Execution
This diagram illustrates the flow of an `exec()` call from the user to the native sidecar.

Title: Command Execution Flow
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AOS as "AgentOs Class"
    participant Proxy as "NativeSidecarKernelProxy"
    participant Sidecar as "agent-os-sidecar (Rust)"

    User->>AOS: vm.exec("ls -l")
    AOS->>Proxy: kernel.exec(command, options)
    Note over Proxy: parseSimpleExecCommand()
    Proxy->>Sidecar: JSON-RPC: "kernel_exec"
    Sidecar->>Sidecar: Resolve binary in VFS
    Sidecar->>Sidecar: Spawn process
    Sidecar-->>Proxy: Return ExitCode + Stdio
    Proxy-->>AOS: KernelExecResult
    AOS-->>User: { exitCode: 0, stdout: "..." }
```
**Sources:** [packages/core/src/sidecar/rpc-client.ts:150-226](), [packages/core/src/runtime-compat.ts:187-188](), [packages/core/src/agent-os.ts:57-62]()

---

## Agent Communication Protocol (ACP) Bridge

The `AgentOs` class facilitates communication with agents using the ACP protocol via the `dev.rivet.agent-os.acp` extension namespace.

1.  **Session Bootstrap**: Sessions are opened via `openSession` which handles the initial handshake and capability exchange. [packages/core/src/agent-os.ts:83-96]()
2.  **Durable State**: Session info (cwd, state, metadata) is decoded from durable storage managed by the sidecar. [packages/core/src/agent-os.ts:124-139]()
3.  **Permissions**: The SDK handles `AcpDurablePermissionRequest` and response events, routing them to host-side responders. [packages/core/src/agent-os.ts:186-218]()

**Sources:** [packages/core/src/agent-os.ts:109-110](), [packages/core/src/agent-os.ts:124-139](), [packages/core/src/agent-os.ts:186-218]()

---

# Page: Rust Client Library (crates/client)

# Rust Client Library (crates/client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/client/Cargo.toml](crates/client/Cargo.toml)
- [crates/client/src/agent_os.rs](crates/client/src/agent_os.rs)
- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/config.rs](crates/client/src/config.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/lib.rs](crates/client/src/lib.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)

</details>



The `agentos-client` crate is a high-level Rust SDK that provides a 1:1 port of the TypeScript `AgentOs` client. It manages the lifecycle of the native `agentos-sidecar` binary, handles the framed BARE protocol transport, and implements the Agent Control Protocol (ACP) for agent sessions [crates/client/src/lib.rs:5-13]().

## Architecture & Implementation

The library is designed to be `Arc`-cloneable, using interior mutability and concurrent data structures (via `scc` and `parking_lot`) so that methods can be called on `&self` without requiring an outer lock [crates/client/src/agent_os.rs:4-6](). It does not embed the kernel in-process; instead, it communicates with a sidecar process that executes the virtual machine [crates/client/src/lib.rs:9-11]().

### Data Flow: Client to Sidecar
The client uses `SidecarProcess` to speak to the sidecar via stdio [crates/client/src/lib.rs:9-10](). Requests are assigned incrementing IDs, and responses are routed back to callers using oneshot channels [crates/client/src/agent_os.rs:162-164]().

### Entity Relationship Diagram
This diagram maps the high-level system concepts to the specific Rust structs and types defined in the crate.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent OS Instance"]
        B["VM Configuration"]
        C["Agent Session"]
        D["Guest Process"]
        E["Virtual Shell"]
    end

    subgraph "Code Entity Space (crates/client)"
        A --- AgentOs["struct AgentOs [crates/client/src/agent_os.rs]"]
        B --- AgentOsConfig["struct AgentOsConfig [crates/client/src/config.rs]"]
        C --- SessionEntry["struct SessionEntry [crates/client/src/agent_os.rs]"]
        D --- ProcessEntry["struct ProcessEntry [crates/client/src/agent_os.rs]"]
        E --- ShellEntry["struct ShellEntry [crates/client/src/agent_os.rs]"]
    end

    AgentOs --> AgentOsConfig
    AgentOs --> SessionEntry
    AgentOs --> ProcessEntry
    AgentOs --> ShellEntry
```
**Sources:** [crates/client/src/agent_os.rs:154-156](), [crates/client/src/agent_os.rs:50-72](), [crates/client/src/agent_os.rs:79-93](), [crates/client/src/config.rs:22-66]()

## Key Components

### 1. AgentOs Struct
The central entry point for the SDK. It maintains registries for sessions, processes, and shells, as well as the transport connection to the sidecar [crates/client/src/agent_os.rs:158-180]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `transport` | `Arc<SidecarProcess>` | The underlying IPC link to the sidecar [crates/client/src/agent_os.rs:159](). |
| `processes` | `SccHashMap<u32, ProcessEntry>` | Registry of spawned guest processes keyed by synthetic PID [crates/client/src/agent_os.rs:168](). |
| `sessions` | `SccHashMap<String, SessionEntry>` | Active ACP sessions keyed by session ID [crates/client/src/agent_os.rs:175](). |
| `shells` | `SccHashMap<String, ShellEntry>` | Active PTY shells keyed by synthetic ID [crates/client/src/agent_os.rs:177](). |

**Sources:** [crates/client/src/agent_os.rs:158-180]()

### 2. Configuration (`AgentOsConfig`)
The configuration mirrors the TypeScript `AgentOsOptions`. It allows defining software packages, filesystem mounts, and security permissions [crates/client/src/config.rs:22-66]().

*   **Software Mounting**: Software is categorized by `SoftwareKind` (e.g., `WasmCommands`, `Agent`, `Binding`), which determines how the sidecar mounts the package into the VM [crates/client/src/config.rs:168-177]().
*   **Permissions**: A granular `Permissions` tree defines what the guest can access, including filesystem rules (`FsPermissions`) and network limits [crates/client/src/config.rs:55-56]().

**Sources:** [crates/client/src/config.rs:22-66](), [crates/client/src/config.rs:168-177]()

### 3. Agent Sessions (ACP)
The library implements the Agent Control Protocol (ACP) session layer [crates/client/src/session.rs:7-9]().
*   **`OpenSessionInput`**: Mirrors the TypeScript interface for starting durable sessions, including agent type, CWD, and permission policies [crates/client/src/session.rs:102-126]().
*   **`SessionState`**: Tracks whether an agent is `Idle`, `Running`, `Waiting` (for permissions), or `Failed` [crates/client/src/session.rs:138-152]().

**Sources:** [crates/client/src/session.rs:102-152]()

## Process & Shell Management
The client manages two types of execution:
1.  **Direct Process Execution**: Managed via `ProcessEntry`. It tracks the `kernel_pid` (assigned by the sidecar) and provides `output_tx` fan-out via broadcast channels [crates/client/src/agent_os.rs:50-72]().
2.  **Interactive Shells**: Managed via `ShellEntry`. These use a `spawned_tx` watch channel as a readiness gate to ensure that `write_shell` calls do not drop input before the sidecar acknowledges the PTY spawn [crates/client/src/agent_os.rs:79-93]().

### Process Lifecycle Sequence
This diagram shows how a process is tracked from the Rust client through to the sidecar.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AgentOs as "AgentOs [agent_os.rs]"
    participant Transport as "SidecarProcess [transport.rs]"
    participant Sidecar as "agentos-sidecar (Binary)"

    User->>AgentOs: spawn(command, args)
    AgentOs->>AgentOs: Allocate synthetic PID [SYNTHETIC_PID_BASE]
    AgentOs->>Transport: send(ExecuteRequest)
    Transport->>Sidecar: BARE encoded frame
    Sidecar-->>Transport: ExecuteResponse (kernel_pid)
    Transport-->>AgentOs: Update ProcessEntry
    AgentOs-->>User: SpawnHandle (pid)
```
**Sources:** [crates/client/src/agent_os.rs:43](), [crates/client/src/agent_os.rs:62-65](), [crates/client/src/lib.rs:9-13]()

## Error Taxonomy
The `ClientError` enum provides a typed taxonomy that preserves TypeScript semantics [crates/client/src/error.rs:5-8]().

| Error Variant | Description |
| :--- | :--- |
| `Sidecar` | General error returned by the sidecar process [crates/client/src/error.rs:15](). |
| `Kernel` | Wraps a sidecar errno or kernel-level failure [crates/client/src/error.rs:16](). |
| `Transport` | Failure in the BARE codec or IPC pipe [crates/client/src/error.rs:18](). |
| `SessionNotFound` | Attempted to address a session that does not exist [crates/client/src/error.rs:25](). |

**Sources:** [crates/client/src/error.rs:10-35]()

---

# Page: Sidecar Binary & Process Management

# Sidecar Binary & Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/sidecar.rs](crates/client/src/sidecar.rs)
- [crates/client/src/transport.rs](crates/client/src/transport.rs)
- [crates/native-sidecar/src/state.rs](crates/native-sidecar/src/state.rs)
- [crates/native-sidecar/src/vm.rs](crates/native-sidecar/src/vm.rs)
- [crates/native-sidecar/tests/fixtures/limits-inventory.json](crates/native-sidecar/tests/fixtures/limits-inventory.json)
- [packages/runtime-core/src/sidecar-process.ts](packages/runtime-core/src/sidecar-process.ts)
- [packages/sidecar-binary/README.md](packages/sidecar-binary/README.md)
- [packages/sidecar-binary/index.js](packages/sidecar-binary/index.js)
- [packages/sidecar-binary/npm/README.md](packages/sidecar-binary/npm/README.md)
- [packages/sidecar-binary/npm/linux-arm64-gnu/package.json](packages/sidecar-binary/npm/linux-arm64-gnu/package.json)
- [packages/sidecar-binary/npm/linux-x64-gnu/package.json](packages/sidecar-binary/npm/linux-x64-gnu/package.json)
- [packages/sidecar-binary/package.json](packages/sidecar-binary/package.json)
- [toolchain/c/scripts/build-git-upstream.sh](toolchain/c/scripts/build-git-upstream.sh)

</details>



The `agent-os-sidecar` is a native Rust binary that serves as the trusted execution environment for AgentOS Virtual Machines (VMs). It manages the lifecycle of guest sessions, handles filesystem operations, and enforces security boundaries. This page describes how the binary is resolved, spawned, authenticated, and managed through a process-wide pooling mechanism.

## Binary Resolution & Distribution

The sidecar binary is distributed as platform-specific packages to minimize installation overhead. The `packages/sidecar-binary` package acts as a resolver, selecting the correct binary based on the host's operating system and architecture [packages/sidecar-binary/index.js:3-11]().

### Resolution Priority
The `getSidecarPath` function resolves the binary path using the following priority:
1.  **Environment Variable**: If `AGENTOS_SIDECAR_BIN` is set, it uses that absolute path [packages/sidecar-binary/index.js:42-49](). This environment variable is also recognized by the Rust client as `AGENTOS_SIDECAR_BIN_ENV` [crates/client/src/sidecar.rs:25]().
2.  **Local Development**: Checks for a binary named `agentos-sidecar` in the package directory (used during local builds) [packages/sidecar-binary/index.js:51-54]().
3.  **Cargo Build Output**: Checks for `agentos-sidecar` in `target/{release,debug}/` relative to the package directory, useful for local Rust development [packages/sidecar-binary/index.js:56-61]().
4.  **Platform Package**: Resolves the path from an installed optional dependency matching the host (e.g., `@rivet-dev/agentos-sidecar-linux-x64-gnu`) [packages/sidecar-binary/index.js:63-85]().

### Supported Platforms
The `getPlatformPackageName` function determines the correct platform package based on `process.platform` and `process.arch` [packages/sidecar-binary/index.js:24-38]().

| Platform | Architecture | Package Name |
| :--- | :--- | :--- |
| Linux | x64 (glibc) | `@rivet-dev/agentos-sidecar-linux-x64-gnu` |
| Linux | arm64 (glibc) | `@rivet-dev/agentos-sidecar-linux-arm64-gnu` |
| macOS | x64 | `@rivet-dev/agentos-sidecar-darwin-x64` |
| macOS | arm64 | `@rivet-dev/agentos-sidecar-darwin-arm64` |

> **Note**: The binary is published with the `0755` executable bit preserved to avoid runtime `chmod` requirements [packages/sidecar-binary/index.js:18-21]().

**Sources:**
- [crates/client/src/sidecar.rs:25]()
- [packages/sidecar-binary/index.js:3-85]()
- [packages/sidecar-binary/npm/linux-x64-gnu/package.json:1-30]()
- [packages/sidecar-binary/npm/linux-arm64-gnu/package.json:1-30]()
- [packages/sidecar-binary/README.md:1-20]()
- [packages/sidecar-binary/npm/README.md:1-13]()

## Sidecar Lifecycle & States

The `AgentOsSidecar` struct in Rust manages the lifecycle of a sidecar process. Each sidecar transitions through specific states tracked by an `AtomicU8` [crates/client/src/sidecar.rs:114](). These states are designed to be wire-compatible with the TypeScript `AgentOsSidecarDescription` [crates/client/src/sidecar.rs:39-40]().

### Sidecar States
The `SidecarState` enum defines the possible lifecycle states [crates/client/src/sidecar.rs:42-46]():

| State | `u8` Value | Description | Wire String |
| :--- | :--- | :--- | :--- |
| `Ready` | `0` | The sidecar is active and can accept new VM creation requests [crates/client/src/sidecar.rs:60](). | `"ready"` [crates/client/src/sidecar.rs:51](). |
| `Disposing` | `1` | The sidecar is shutting down; existing VMs remain, but no new ones are accepted [crates/client/src/sidecar.rs:61](). | `"disposing"` [crates/client/src/sidecar.rs:52](). |
| `Disposed` | `2` | The process has been terminated and the connection is closed [crates/client/src/sidecar.rs:62](). | `"disposed"` [crates/client/src/sidecar.rs:53](). |

### Process Spawning & Authentication
When the first VM is created for a sidecar, the `ensure_connection` method is called. This method:
1.  Acquires a mutex to ensure only one connection attempt at a time [crates/client/src/sidecar.rs:151-152]().
2.  If no existing connection, it spawns the `agentos-sidecar` child process using the resolved binary path [crates/client/src/sidecar.rs:161](). The `SidecarProcess::spawn` function handles the actual process creation [crates/client/src/transport.rs:1]().
3.  Performs an `AuthenticateRequest` handshake over the transport [crates/client/src/sidecar.rs:163-172](). This request includes `client_name`, `auth_token`, `protocol_version`, and `bridge_version` [crates/client/src/sidecar.rs:167-172]().
4.  Verifies the authentication response. If rejected, a `ClientError::Kernel` is returned [crates/client/src/sidecar.rs:173-181]().
5.  Initializes and stores the `SharedConnection` within a `tokio::sync::Mutex` for subsequent VM requests [crates/client/src/sidecar.rs:122]().

**Sidecar Initialization Flow**

```mermaid
sequenceDiagram
    participant Client as "AgentOs Client (Rust)"
    participant AOSidecar as "AgentOsSidecar (Rust struct)"
    participant SidecarProcess as "SidecarProcess (Rust transport)"
    participant NativeBinary as "agentos-sidecar (Native Binary)"

    Client->>AOSidecar: "vm.create()"
    AOSidecar->>AOSidecar: "ensure_connection()"
    activate AOSidecar
    AOSidecar->>AOSidecar: "connection.lock().await"
    alt "No existing connection"
        AOSidecar->>SidecarProcess: "SidecarProcess::spawn(resolved_binary_path)"
        activate SidecarProcess
        SidecarProcess->>NativeBinary: "Spawn process"
        activate NativeBinary
        NativeBinary-->>SidecarProcess: "Process started, ready for RPC"
        deactivate NativeBinary
        SidecarProcess-->>AOSidecar: "Transport handle"
        deactivate SidecarProcess

        AOSidecar->>SidecarProcess: "request_wire(AuthenticateRequest)"
        activate SidecarProcess
        SidecarProcess->>NativeBinary: "Send AuthenticateRequest (ACP)"
        activate NativeBinary
        NativeBinary-->>SidecarProcess: "AuthenticatedResponse (ACP)"
        deactivate NativeBinary
        SidecarProcess-->>AOSidecar: "AuthenticatedResponse"
        deactivate SidecarProcess

        AOSidecar->>AOSidecar: "Store SharedConnection { transport, connection_id }"
    end
    AOSidecar-->>Client: "(Arc<SidecarProcess>, connection_id, max_frame)"
    deactivate AOSidecar
```

**Sources:**
- [crates/client/src/sidecar.rs:42-75]()
- [crates/client/src/sidecar.rs:114]()
- [crates/client/src/sidecar.rs:148-185]()
- [crates/client/src/transport.rs:1]()

## Shared Sidecar Pooling

To optimize resource usage, AgentOS uses a process-global pool for sidecars. This allows multiple `AgentOs` VM instances to share a single `agentos-sidecar` process [crates/client/src/sidecar.rs:4-5](). The pool is implemented using an `scc::HashMap` [crates/client/src/sidecar.rs:11]().

### Placement Strategies
The `AgentOsSidecarPlacement` enum defines how a VM connects to a sidecar [crates/client/src/sidecar.rs:77-94]():
-   **Shared**: The VM is assigned to a pool (defaulting to `"default"` if `pool` is `None`). All VMs in the same pool share the same process [crates/client/src/sidecar.rs:86-89]().
-   **Explicit**: The VM is assigned to a specific `sidecar_id`, ensuring it gets a dedicated sidecar process [crates/client/src/sidecar.rs:90-93]().

### Lease Accounting
The `AgentOsSidecar` struct tracks the number of active VMs via `active_vm_count`, an `AtomicU32` [crates/client/src/sidecar.rs:115](). When a VM is created, this count increments; when a VM is disposed, the count decrements. The shared sidecar pool is limited to `SHARED_SIDECAR_POOL_LIMIT` (1024) entries process-wide to prevent excessive resource consumption [crates/client/src/sidecar.rs:22](). This limit is classified as a "policy-deferred" limit, meaning it's an SDK-side retention limit that could be exposed through client configuration if needed [crates/native-sidecar/tests/fixtures/limits-inventory.json:64-67]().

**Sidecar Entity Mapping**

```mermaid
classDiagram
    direction LR
    class AgentOsSidecar {
        +String sidecar_id
        +AgentOsSidecarPlacement placement
        +AtomicU8 state
        +AtomicU32 active_vm_count
        +Option~String~ shared_pool
        +tokio::sync::Mutex~Option~SharedConnection~~ connection
        +ensure_connection()
        +resolved_sidecar_binary_path()
    }
    class SharedConnection {
        +Arc~SidecarProcess~ transport
        +String connection_id
    }
    class AgentOsSidecarPlacement {
        <<enumeration>>
        Shared {
            pool: Option~String~
        }
        Explicit {
            sidecar_id: String
        }
    }
    class SidecarProcess {
        +spawn()
        +request_wire()
        +max_frame_bytes()
    }

    AgentOsSidecar "1" *-- "1" AgentOsSidecarPlacement : "has placement"
    AgentOsSidecar "1" o-- "0..1" SharedConnection : "manages connection"
    SharedConnection "1" o-- "1" SidecarProcess : "uses transport"
```

**Sources:**
- [crates/client/src/sidecar.rs:4-5]()
- [crates/client/src/sidecar.rs:11]()
- [crates/client/src/sidecar.rs:22]()
- [crates/client/src/sidecar.rs:77-94]()
- [crates/client/src/sidecar.rs:110-123]()
- [crates/native-sidecar/tests/fixtures/limits-inventory.json:64-67]()

## Communication Protocol (Wire)

The sidecar communicates with the client using a binary protocol over `stdin`/`stdout`. This protocol is defined by the `agentos-protocol` crate.

### Standard Streams Management
-   **Stdout**: Reserved strictly for the binary frame stream. The sidecar's `main` function explicitly configures `stdout` for binary output [crates/native-sidecar/src/main.rs:2-6]().
-   **Stderr**: Used for `tracing` logs. This ensures that log messages do not interleave with the binary data, which would cause frame corruption [crates/native-sidecar/src/main.rs:7-10]().

### Extensions
The sidecar is initialized with `agentos_sidecar_wrapper::extensions()`, which adds AgentOS-specific logic (like the Agent Control Protocol) to the base `secure-exec` sidecar implementation [crates/native-sidecar/src/main.rs:12](). This allows the sidecar to handle various requests such as VM creation, configuration, and execution.

### VM Unix Socket Host Directory
For inter-process communication within a VM, the sidecar creates a unique, private Unix socket host directory. This directory is created with `0o700` permissions to ensure security and isolation [crates/native-sidecar/src/vm.rs:122-147](). The directory path is generated with a random nonce to prevent collisions [crates/native-sidecar/src/vm.rs:123-131]().

**Sources:**
- [crates/native-sidecar/src/main.rs:1-18]()
- [crates/native-sidecar/src/vm.rs:122-161]()
- [crates/client/src/transport.rs:1-2]()

---

# Page: Agent Control Protocol (ACP)

# Agent Control Protocol (ACP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [crates/actor-uds-client/protocol/v1.bare](crates/actor-uds-client/protocol/v1.bare)
- [crates/actor-uds-client/src/lib.rs](crates/actor-uds-client/src/lib.rs)
- [crates/actor-uds-client/tests/client.rs](crates/actor-uds-client/tests/client.rs)
- [crates/agentos-protocol/protocol/agent_os_acp_v1.bare](crates/agentos-protocol/protocol/agent_os_acp_v1.bare)
- [crates/agentos-sidecar-core/src/engine.rs](crates/agentos-sidecar-core/src/engine.rs)
- [crates/agentos-sidecar/src/session_store/performance_tests.rs](crates/agentos-sidecar/src/session_store/performance_tests.rs)
- [crates/native-sidecar/src/vm_sqlite.rs](crates/native-sidecar/src/vm_sqlite.rs)
- [crates/native-sidecar/tests/chunked_actor_sqlite.rs](crates/native-sidecar/tests/chunked_actor_sqlite.rs)
- [crates/vm-config/src/lib.rs](crates/vm-config/src/lib.rs)
- [justfile](justfile)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/agentos-package.ts](packages/core/src/agentos-package.ts)
- [packages/core/src/options-schema.ts](packages/core/src/options-schema.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/agentos-protocol.ts](packages/core/src/sidecar/agentos-protocol.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)
- [packages/core/tests/agentos-package-real-agent.e2e.test.ts](packages/core/tests/agentos-package-real-agent.e2e.test.ts)
- [packages/core/tests/agentos-package-vm.test.ts](packages/core/tests/agentos-package-vm.test.ts)
- [packages/core/tests/agentos-package.test.ts](packages/core/tests/agentos-package.test.ts)
- [packages/core/tests/options-schema.test.ts](packages/core/tests/options-schema.test.ts)

</details>



The Agent Control Protocol (ACP) is the primary wire protocol used for communication between the AgentOS client and the Agent Adapters (e.g., Pi, Claude, Codex) running inside the VM. It facilitates session management, prompt injection, and bidirectional communication between the host and the guest agent process.

## Protocol Framing

ACP is a layered protocol. It uses **JSON-RPC 2.0** for high-level semantics (methods like `initialize`, `session/new`, `session/prompt`), which is then framed by the **Sidecar Wire Protocol** using **BARE** serialization for transport over the sidecar connection.

### Wire Layering
1.  **Transport Layer**: TCP/Unix Socket connecting the Client to the Sidecar.
2.  **Sidecar Frame**: `RequestFrame` or `ResponseFrame` containing an `ExtEnvelope` identifying the extension as `dev.rivet.agent-os.acp` [packages/core/src/agent-os.ts:110-110]().
3.  **ACP Extension Layer**: The sidecar routes messages via the ACP extension namespace to the `AcpCore` engine [crates/agentos-sidecar-core/src/engine.rs:105-105]().
4.  **Application Layer**: JSON-RPC 2.0 messages exchanged with the adapter process's `stdin`/`stdout` [crates/agentos-sidecar-core/src/engine.rs:7-9]().

### ACP Data Flow
The following diagram illustrates how a `session/prompt` request moves from the TypeScript client through the Sidecar's `AcpCore` into the Guest Agent process.

**ACP Request Routing Pipeline**
```mermaid
sequenceDiagram
    participant C as AgentOs (packages/core/src/agent-os.ts)
    participant S as AcpCore (crates/agentos-sidecar-core/src/engine.rs)
    participant A as Agent Adapter (Guest Process)

    C->>S: AcpSessionRequest (JSON-RPC 2.0)
    S->>S: AcpCore::session_request()
    S->>A: write_stdin_wire(JSON-RPC String)
    A->>A: Process Prompt
    A->>S: stdout (JSON-RPC Response)
    S->>S: AcpCore::feed_agent_output()
    S->>C: AcpSessionRpcResponse
```
Sources: [crates/agentos-sidecar-core/src/engine.rs:1-11](), [packages/core/src/agent-os.ts:162-219]()

## The AcpCore Engine

The `AcpCore` is a host-free Rust component that implements the core logic of the protocol. It manages the lifecycle of agent sessions and acts as a stateful proxy between the client and the guest.

### Key Responsibilities
-   **Session Mapping**: Maintains a `BTreeMap` of `AcpSessionRecord` to track which `session_id` belongs to which guest `process_id` [crates/agentos-sidecar-core/src/engine.rs:105-106]().
-   **Resumable Handshakes**: Manages in-flight `create_session` and `session/prompt` requests using `pending_creates` and `pending_prompts` maps to support non-blocking execution [crates/agentos-sidecar-core/src/engine.rs:114-118]().
-   **Agent Resolution**: Resolves agent names to launch parameters by reading the projected `/opt/agentos/pkgs/<name>/current/agentos-package.json` manifest [crates/agentos-sidecar-core/src/engine.rs:77-99]().

### AcpSessionRecord Structure
| Field | Description |
| :--- | :--- |
| `session_id` | The unique identifier for the ACP session. |
| `owner_connection_id` | The ID of the client connection that created the session. |
| `process_id` | The ID of the guest process (e.g., Node.js running the adapter). |
| `stdout_buffer` | Accumulates partial lines from the adapter's stdout. |

Sources: [crates/agentos-sidecar-core/src/engine.rs:122-141]()

## Session Bootstrap Sequence

When `AcpCreateSessionRequest` is received, the sidecar performs a multi-step bootstrap to ensure the agent is ready.

1.  **Manifest Resolution**: The sidecar reads the `agentos-package.json` to find the `acpEntrypoint`, `env`, and `launchArgs` [crates/agentos-sidecar-core/src/engine.rs:49-54]().
2.  **Spawn Process**: The sidecar spawns the adapter process using the resolved entrypoint (typically linked under `/opt/agentos/bin/`) [crates/agentos-sidecar-core/src/engine.rs:94-98]().
3.  **Initialize Handshake**: The sidecar sends a JSON-RPC `initialize` request to the adapter's `stdin` [crates/agentos-sidecar-core/src/engine.rs:30-31]().
4.  **Session Creation**: The sidecar sends a JSON-RPC `session/new` request to the adapter [crates/agentos-sidecar-core/src/engine.rs:32-32]().

**Bootstrap Implementation Map**
```mermaid
graph TD
    subgraph "AcpCore Logic"
        A["create_session()"] --> B["resolve_agent()"]
        B --> C["AcpHost::spawn_agent()"]
        C --> D["SessionBootstrap"]
        D --> E["JSON-RPC 'initialize'"]
        E --> F["JSON-RPC 'session/new'"]
    end

    subgraph "Code Entities"
        A_fn["crates/agentos-sidecar-core/src/engine.rs:182"]
        B_fn["crates/agentos-sidecar-core/src/engine.rs:77"]
        E_rpc["JSON-RPC Method: initialize"]
        F_rpc["JSON-RPC Method: session/new"]
    end

    A --- A_fn
    B --- B_fn
```
Sources: [crates/agentos-sidecar-core/src/engine.rs:77-99](), [crates/agentos-sidecar-core/src/engine.rs:159-166]()

## The agentos-protocol Crate

The `agentos-protocol` crate contains the generated code and types for the ACP wire format. It ensures that both the sidecar and the TypeScript/Rust clients share a single source of truth.

### Key Types in `v1`
-   **AcpRequest**: Enum covering `AcpCreateSessionRequest`, `AcpGetSessionStateRequest`, `AcpCloseSessionRequest`, and `AcpSessionRequest` [crates/agentos-sidecar-core/src/engine.rs:15-20]().
-   **AcpResponse**: Enum covering `AcpSessionResumedResponse`, `AcpSessionRpcResponse`, and `AcpSessionClosedResponse` [crates/agentos-sidecar-core/src/engine.rs:15-20]().
-   **AcpRuntimeKind**: Discriminator for the execution environment (e.g., `wasmvm`, `node`, `python`) [crates/agentos-sidecar-core/src/engine.rs:17-17]().

### ACP Resume Protocol
ACP supports session resumption via the `AcpResumeSessionRequest`. If a session cannot be fully restored, the sidecar provides a `CONTINUATION_PREAMBLE` to the agent, instructing it to read the prior transcript from a specific path in the VFS [crates/agentos-sidecar-core/src/engine.rs:37-43]().

Sources: [crates/agentos-sidecar-core/src/engine.rs:15-43]()

## Prompt & Capability Negotiation

The protocol handles the exchange of capabilities between the host and the agent.

-   **Client Capabilities**: The client declares support for specific features like `fs` (read/write text files), `terminal`, and `session` config options [crates/agentos-sidecar-core/src/engine.rs:38-40]().
-   **Agent Capabilities**: The adapter responds with its own capabilities, which are decoded and normalized by the client [packages/core/src/agent-os.ts:221-239]().
-   **System Prompt**: The sidecar manages the projection of the system prompt and instructions, though the final assembly often happens at the adapter level based on the `initialize` parameters.

Sources: [crates/agentos-sidecar-core/src/engine.rs:38-40](), [packages/core/src/agent-os.ts:221-252]()

---

# Page: Agent Sessions

# Agent Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [website/public/docs/docs/debugging.md](website/public/docs/docs/debugging.md)
- [website/src/content/docs/docs/architecture.mdx](website/src/content/docs/docs/architecture.mdx)
- [website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx](website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx)
- [website/src/content/docs/docs/architecture/agent-sessions.mdx](website/src/content/docs/docs/architecture/agent-sessions.mdx)
- [website/src/content/docs/docs/architecture/filesystem.mdx](website/src/content/docs/docs/architecture/filesystem.mdx)
- [website/src/content/docs/docs/bindings.mdx](website/src/content/docs/docs/bindings.mdx)
- [website/src/content/docs/docs/debugging.mdx](website/src/content/docs/docs/debugging.mdx)
- [website/src/content/docs/docs/sessions.mdx](website/src/content/docs/docs/sessions.mdx)
- [website/src/content/docs/docs/workflows.mdx](website/src/content/docs/docs/workflows.mdx)

</details>



Agent sessions represent long-lived, stateful interactions between a user (or host system) and an autonomous agent running within the AgentOS virtual machine. A session is a durable record backed by the VM's SQLite database [website/src/content/docs/docs/sessions.mdx:7-7](). It encapsulates the agent's memory, active configuration, and the communication channel used for prompting and events.

AgentOS provides a unified interface for managing these sessions across both TypeScript and Rust clients, abstracting away the underlying **Agent Control Protocol (ACP)** [crates/client/src/session.rs:3-9]().

### Session Architecture

The sidecar owns the ACP JSON-RPC lifecycle, adapter restoration, and SQLite history [crates/client/src/session.rs:7-9](). When a session is opened, the sidecar negotiates with the agent's adapter (e.g., Pi or Claude), which runs as a separate process inside the VM [website/src/content/docs/docs/debugging.mdx:10-13]().

#### Code Entity Mapping
The following diagram illustrates how natural language concepts map to specific code entities in the AgentOS codebase.

```mermaid
graph TD
    subgraph "Client Space (TS/Rust)"
        A["AgentOs"] -- "open_session()" --> B["OpenSessionInput"]
        A -- "prompt()" --> C["PromptInput"]
    end

    subgraph "Sidecar Space (Rust)"
        D["AcpExtension"] -- "manages" --> E["AcpDurableSessionInfo"]
        E -- "persists to" --> F["VmSqliteDescriptor"]
        D -- "spawns" --> G["ACP Adapter Process"]
    end

    A -- "JSON-RPC" --> D
    G -- "implements" --> H["Agent Control Protocol"]
```
Sources: [crates/client/src/session.rs:104-126](), [crates/client/src/session.rs:28-35](), [crates/client/tests/pi_session_e2e.rs:163-182]()

### The Session Lifecycle

The session lifecycle is durable: the public `sessionId` is stable across VM sleep and adapter restarts [website/src/content/docs/docs/sessions.mdx:9-9](). Both the TypeScript `AgentOs` class and the Rust `AgentOs` struct provide methods to drive this state machine.

| Phase | Description | Key Functions/Types |
| :--- | :--- | :--- |
| **Creation** | `open_session` creates or restores a session record in SQLite. Omitted ID defaults to `main`. | `open_session`, `OpenSessionInput` |
| **Restoration** | Transparently restarts an unloaded adapter via native `session/resume`, `session/load`, or transcript fallback. | `AcpReadHistoryRequest`, `limits.acp.maxFallbackContinuationBytes` |
| **Execution** | The core loop of sending native ACP `ContentBlock` prompts and receiving a `SessionUpdate` stream. | `prompt`, `DurableSessionEventStream` |
| **Teardown** | `unload_session` stops the adapter but keeps history; `delete_session` removes everything. | `AcpUnloadSessionRequest`, `AcpDeleteSessionRequest` |

For a deep dive into state transitions and message accumulation, see **[Session Lifecycle & State Management](#3.1)**.

Sources: [crates/client/src/session.rs:104-126](), [crates/client/src/session.rs:157-170](), [website/src/content/docs/docs/sessions.mdx:94-109]()

### Interaction Model

Interaction with an agent is primarily handled through the `prompt` method. AgentOS atomically marks the session as `Running`, records the prompt, and dispatches it to the adapter exactly once to avoid accidental replays of tool side effects [website/src/content/docs/docs/architecture/agent-sessions.mdx:25-31]().

```mermaid
sequenceDiagram
    participant C as Client (TS/Rust)
    participant S as Sidecar (AcpExtension)
    participant A as Agent Adapter (Process)
    participant DB as SQLite (History)

    C->>S: prompt(sessionId, ContentBlock[])
    S->>DB: Record User Message (Atomic)
    S->>A: AcpPromptRequest
    loop Event Stream
        A-->>S: ContentChunk / ToolCall
        S->>DB: Commit Coalesced Update
        S-->>C: SessionUpdate (Durable/Ephemeral)
    end
    A->>S: StopReason
    S->>DB: Mark Session Idle
    S->>C: Prompt Result
```
Sources: [crates/client/src/session.rs:21-35](), [website/src/content/docs/docs/sessions.mdx:68-81](), [website/src/content/docs/docs/architecture/agent-sessions.mdx:23-31]()

### Permission & Safety

The `permissionPolicy` (`reject_all`, `ask`, or `allow_all`) controls how AgentOS answers native ACP permission requests [website/src/content/docs/docs/sessions.mdx:112-113]().

- **Request Routing**: If set to `ask`, requests are durably recorded as `permission_request` events in history [website/src/content/docs/docs/sessions.mdx:119-119]().
- **Responders**: The client responds via `respondPermission` using the adapter-supplied `optionId` [website/src/content/docs/docs/sessions.mdx:123-129]().
- **Auto-Rejection**: If the policy is `reject_all` or no subscriber handles the request, it is terminated with a failure reason [crates/client/src/session.rs:130-134]().

For details on the permission loop and timeout handling, see **[Permission System](#3.2)**.

Sources: [crates/client/src/session.rs:130-134](), [website/src/content/docs/docs/sessions.mdx:112-134]()

### Agent Adapters

AgentOS resolves agent types dynamically from projected package manifests in `/opt/agentos`; the client has no hardcoded registry [crates/client/src/session.rs:4-5](). Adapters are responsible for mapping their native SDKs to the standard ACP.

Common adapters include:
- **Pi**: The primary coding agent, often used in E2E tests against an `LLMock` server [crates/client/tests/pi_session_e2e.rs:127-148]().
- **Claude**: Integration with Anthropic's agent SDK.
- **Mock Adapters**: Used for testing system-prompt injection and ACP negotiation [crates/client/tests/os_instructions_e2e.rs:26-61]().

For details on adapter configuration and the registry, see **[Built-in Agent Adapters](#3.3)**.

Sources: [crates/client/src/session.rs:89-98](), [crates/client/tests/pi_session_e2e.rs:3-6](), [crates/client/tests/os_instructions_e2e.rs:80-103]()

---

# Page: Session Lifecycle & State Management

# Session Lifecycle & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [crates/client/tests/session_e2e.rs](crates/client/tests/session_e2e.rs)
- [crates/client/tests/session_event_types.rs](crates/client/tests/session_event_types.rs)
- [packages/core/tests/agent-config-environment.test.ts](packages/core/tests/agent-config-environment.test.ts)
- [packages/core/tests/agentos-package-agent-vm.test.ts](packages/core/tests/agentos-package-agent-vm.test.ts)
- [packages/core/tests/claude-session.nightly.test.ts](packages/core/tests/claude-session.nightly.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/helpers/rich-media.ts](packages/core/tests/helpers/rich-media.ts)
- [packages/core/tests/migration-parity.test.ts](packages/core/tests/migration-parity.test.ts)
- [packages/core/tests/opencode-session.nightly.test.ts](packages/core/tests/opencode-session.nightly.test.ts)
- [packages/core/tests/pi-cli-headless.test.ts](packages/core/tests/pi-cli-headless.test.ts)
- [packages/core/tests/pi-headless.test.ts](packages/core/tests/pi-headless.test.ts)
- [packages/core/tests/session-resume.test.ts](packages/core/tests/session-resume.test.ts)
- [packages/core/tests/session-update-live.test.ts](packages/core/tests/session-update-live.test.ts)
- [packages/core/tests/synthetic-session-updates.test.ts](packages/core/tests/synthetic-session-updates.test.ts)
- [software/codex/tests/package.test.mjs](software/codex/tests/package.test.mjs)
- [test-harness/src/agent-os-conformance-fixture.ts](test-harness/src/agent-os-conformance-fixture.ts)
- [test-harness/src/agent-os-conformance.ts](test-harness/src/agent-os-conformance.ts)

</details>



AgentOS manages agent interactions through **Sessions**, which are stateful contexts for executing prompts and maintaining agent memory. Sessions are facilitated by the **Agent Control Protocol (ACP)**, a JSON-RPC 2.0 based communication layer between the AgentOS Executor and the specific agent adapter (e.g., Pi, Claude, or OpenCode).

## Session Creation & Hydration

Sessions are created via the `open_session` (Rust) or `openSession` (TypeScript) methods. This process involves resolving the agent's adapter, setting up its environment, and initializing the ACP connection. Unlike ephemeral processes, AgentOS sessions are **durable**; their metadata and history are persisted in a SQLite database [crates/client/src/session.rs:7-9]().

### The Creation Flow
1.  **Agent Resolution**: The system resolves the `agent` ID (e.g., "pi", "claude") to a specific adapter package projected into `/opt/agentos` [crates/client/src/session.rs:89-98]().
2.  **Environment Preparation**: Default environment variables and working directories are configured via `OpenSessionInput` [crates/client/src/session.rs:104-126]().
3.  **Bootstrap**: The Sidecar spawns the agent adapter process (e.g., `mock-agent-acp`) [crates/client/tests/session_e2e.rs:86-103](). The adapter and sidecar exchange `initialize` and `session/new` (or `session/load`) RPC calls [crates/client/tests/session_e2e.rs:40-56]().
4.  **Hydration**: The session is hydrated with `AgentCapabilities`, `AgentInfo`, and `SessionModeState` returned by the adapter [crates/client/tests/session_e2e.rs:41-49]().

### Data Flow: Session Initialization
The following diagram bridges the high-level `open_session` call to the underlying ACP protocol entities.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `AcpOpenSessionRequest` | Protocol request to start or resume a session. | [crates/client/src/session.rs:32-32]() |
| `OpenSessionInput` | Client-side options including agent type, CWD, and permissions. | [crates/client/src/session.rs:104-126]() |
| `SessionInfo` | SQLite-backed metadata describing the session's current state. | [crates/client/src/session.rs:156-170]() |

```mermaid
sequenceDiagram
    participant Client as "AgentOs (TS/Rust Client)"
    participant Sidecar as "agent-os-sidecar"
    participant Adapter as "ACP Adapter (e.g. pi-acp)"

    Client->>Sidecar: open_session(OpenSessionInput)
    Sidecar->>Sidecar: Resolve package in /opt/agentos
    Sidecar->>Adapter: Spawn Entrypoint (stdio)
    Adapter-->>Sidecar: JSON-RPC 2.0 (initialize)
    Sidecar->>Adapter: JSON-RPC 2.0 (session/new OR session/load)
    Adapter-->>Sidecar: sessionResult (Capabilities, Modes)
    Sidecar-->>Client: SessionInfo
    Note over Client,Adapter: Session Active & Durable
```
Sources: [crates/client/src/session.rs:28-35](), [crates/client/src/session.rs:104-170](), [crates/client/tests/session_e2e.rs:40-56]()

## State Management & Capabilities

Once created, a session maintains several stateful components that define what the agent can do and how it behaves.

### Key State Objects
*   **AgentCapabilities**: Defines supported features such as `image`, `audio`, and `embeddedContext` support [crates/client/tests/session_e2e.rs:45-45]().
*   **SessionModeState**: Tracks the current operational mode (e.g., "default", "plan") [test-harness/src/agent-os-conformance-fixture.ts:13-19]().
*   **SessionState**: A tagged union indicating if the session is `idle`, `running`, `waiting` (for permissions), or `failed` [crates/client/src/session.rs:138-152]().

### Prompt Execution Pipeline
The `prompt` call initiates a turn. It utilizes a message accumulation pipeline to handle streaming responses and tool interactions.

1.  **Request**: The client sends a `PromptInput` containing content blocks (text, image, audio) [crates/client/src/session.rs:187-196]().
2.  **Message Streaming**: As the agent generates text, `agent_message_chunk` events are emitted via the `SessionStreamEntry` [crates/client/tests/session_event_types.rs:12-13]().
3.  **Rich Media Handling**: AgentOS preserves exact media (e.g., PNG bytes) through the pipeline, ensuring vision-capable agents receive raw data [packages/core/tests/pi-headless.test.ts:133-162]().
4.  **Tool Calls & Permissions**: If an agent triggers a `tool_call`, the session may enter a `waiting` state, issuing a `permission_request` to the client [crates/client/tests/session_event_types.rs:27-35]().

Sources: [crates/client/src/session.rs:138-152](), [crates/client/src/session.rs:187-196](), [crates/client/tests/session_event_types.rs:5-85]()

## Cancellation & Closure

Sessions must be explicitly managed to control resource usage and process lifecycles.

### Session Lifecycle States
```mermaid
stateDiagram-v2
    [*] --> "Idle" : open_session()
    "Idle" --> "Running" : prompt()
    "Running" --> "Waiting" : permission_request
    "Waiting" --> "Running" : respond_permission()
    "Running" --> "Idle" : prompt completed
    "Running" --> "Idle" : cancel_prompt()
    "Idle" --> "Unloaded" : unload_session()
    "Unloaded" --> "Idle" : open_session() (Restoration)
    "Idle" --> [*] : delete_session()
```

*   **Cancellation**: Active prompts can be interrupted via `cancel_prompt`, which sends `session/cancel` to the adapter [crates/client/tests/session_e2e.rs:65-67]().
*   **Unload**: `unload_session` terminates the live adapter process but keeps the SQLite history intact [crates/client/src/session.rs:34-34]().
*   **Delete**: `delete_session` permanently removes the session metadata and history from the database [crates/client/src/session.rs:30-30]().
*   **Agent Exit**: If an adapter crashes, the system emits an `AgentExitEvent` with the exit code and restart status [crates/client/src/session.rs:65-83]().

Sources: [crates/client/src/session.rs:28-83](), [crates/client/tests/session_e2e.rs:57-67]()

## Implementation Details: Code-to-System Mapping

This diagram maps internal code structures to the conceptual session lifecycle phases.

```mermaid
graph TD
    subgraph "Phase: Persistence"
        A["open_session()"] --> B["AcpOpenSessionRequest"]
        B --> C[("SQLite History")]
        C --> D["AcpReadHistoryRequest"]
    end

    subgraph "Phase: Live Protocol"
        B --> E["Adapter Process"]
        E --> F["SessionStreamEntry"]
        F --> G["agent_message_chunk"]
        F --> H["permission_request"]
    end

    subgraph "Phase: Media Pipeline"
        I["PromptInput"] --> J["ContentBlock (Image/Audio)"]
        J --> K["Sidecar Media Preservation"]
        K --> L["Adapter Stdio"]
    end

    subgraph "Phase: Teardown"
        M["unload_session()"] --> N["SIGTERM Adapter"]
        O["delete_session()"] --> P["Drop SQLite Rows"]
    end
```

| Code Symbol | Purpose |
| :--- | :--- |
| `AcpDurableHistoryEntry` | A single persisted turn in the session history. | [crates/client/src/session.rs:29-29]() |
| `SessionStreamEntry` | The flat JSON shape for all live session events (chunks, tools, errors). | [crates/client/tests/session_event_types.rs:5-14]() |
| `AgentRestartOutcome` | Status indicating if a crashed adapter was respawned (default: `not_attempted`). | [crates/client/src/session.rs:61-63]() |
| `PermissionPolicy` | Strategy for handling permission requests (`Ask`, `AllowAll`, `RejectAll`). | [crates/client/src/session.rs:130-134]() |

Sources: [crates/client/src/session.rs:28-134](), [crates/client/tests/session_event_types.rs:5-14]()

---

# Page: Permission System

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentos-sidecar/src/AGENTOS_SYSTEM_PROMPT.md](crates/agentos-sidecar/src/AGENTOS_SYSTEM_PROMPT.md)
- [docs-internal/networking-parity-spec.md](docs-internal/networking-parity-spec.md)
- [docs-internal/registry-parity-worklist.md](docs-internal/registry-parity-worklist.md)
- [examples/filesystem/mount-custom-vfs.ts](examples/filesystem/mount-custom-vfs.ts)
- [packages/core/tests/agent-pkg-matrix.e2e.test.ts](packages/core/tests/agent-pkg-matrix.e2e.test.ts)
- [packages/core/tests/fixtures/agent-matrix-cell.mjs](packages/core/tests/fixtures/agent-matrix-cell.mjs)
- [packages/core/tests/fixtures/shared-sidecar-clean-exit-script.mjs](packages/core/tests/fixtures/shared-sidecar-clean-exit-script.mjs)
- [packages/core/tests/mount-reconfigure.test.ts](packages/core/tests/mount-reconfigure.test.ts)
- [packages/core/tests/mount.test.ts](packages/core/tests/mount.test.ts)
- [packages/core/tests/os-instructions.test.ts](packages/core/tests/os-instructions.test.ts)
- [packages/core/tests/shared-sidecar-clean-exit.test.ts](packages/core/tests/shared-sidecar-clean-exit.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/runtime-core/src/kernel-proxy.ts](packages/runtime-core/src/kernel-proxy.ts)
- [website/src/content/docs/docs/agent-to-agent.mdx](website/src/content/docs/docs/agent-to-agent.mdx)
- [website/src/content/docs/docs/approvals.mdx](website/src/content/docs/docs/approvals.mdx)
- [website/src/content/docs/docs/architecture/limits-and-observability.mdx](website/src/content/docs/docs/architecture/limits-and-observability.mdx)
- [website/src/content/docs/docs/architecture/processes.mdx](website/src/content/docs/docs/architecture/processes.mdx)
- [website/src/content/docs/docs/architecture/tls-ssl.mdx](website/src/content/docs/docs/architecture/tls-ssl.mdx)
- [website/src/content/docs/docs/crash-course.mdx](website/src/content/docs/docs/crash-course.mdx)
- [website/src/content/docs/docs/filesystem.mdx](website/src/content/docs/docs/filesystem.mdx)
- [website/src/content/docs/docs/permissions.mdx](website/src/content/docs/docs/permissions.mdx)
- [website/src/content/docs/docs/resource-limits.mdx](website/src/content/docs/docs/resource-limits.mdx)

</details>



The AgentOS permission system provides a robust, asynchronous loop for handling capability requests from agents. It enforces a "deny-by-default" security model [website/src/content/docs/docs/permissions.mdx:18-27](), where agents must explicitly request access to sensitive operations (filesystem, network, tools), and host-side subscribers must approve these requests.

## Architecture Overview

The system is built around a request/response loop between the Agent Control Protocol (ACP) adapter and the TypeScript `AgentOs` kernel. When an agent attempts an action that requires authorization, it triggers a `PermissionRequest`.

### Key Data Structures

| Class / Interface | Description | Source |
| :--- | :--- | :--- |
| `PermissionRequest` | Represents a request for a specific capability (e.g., `fs:read`, `tool:invoke`). | [packages/core/src/index.js]() |
| `PermissionResponder` | A callback interface used by host applications to `allow`, `deny`, or `always` permit a request. | [packages/core/src/index.js]() |
| `PermissionsPolicy` | The kernel-level configuration defining static rules for `fs`, `network`, `childProcess`, `env`, and `binding`. | [website/src/content/docs/docs/permissions.mdx:38-45]() |
| `acp.maxPendingPermissionsPerSession` | Limits the number of actionable ACP permission requests for one session. | [website/src/content/docs/docs/resource-limits.mdx:39]() |
| `acp.maxPendingPermissionsPerVm` | Limits the number of actionable ACP permission requests across one VM. | [website/src/content/docs/docs/resource-limits.mdx:40]() |
| `acp.maxPermissionOutcomesPerSession` | Limits the number of terminal ACP permission outcomes retained for one session. | [website/src/content/docs/docs/resource-limits.mdx:41]() |
| `acp.maxPermissionOutcomesPerVm` | Limits the number of terminal ACP permission outcomes retained across one VM. | [website/src/content/docs/docs/resource-limits.mdx:42]() |

### Permission Loop Flow

The following diagram illustrates the flow from a guest-initiated action to the host's response.

**Diagram: Permission Request/Response Loop**
```mermaid
sequenceDiagram
    participant G as "Guest (Agent)"
    participant S as "Sidecar / Kernel"
    participant H as "Host (TypeScript)"
    participant HA as "Host Application"

    G->>S: "Invoke Restricted Action (e.g. agentos-math add)"
    S->>S: "Check Static PermissionsPolicy"
    alt "Policy Denies"
        S-->>G: "Return Error (EACCES)"
    else "Policy Requires 'ask' (via ACP)"
        S->>H: "Dispatch AcpPermissionRequest"
        H->>H: "Lookup Session eventHandlers"
        alt "No Subscribers"
            H-->>S: "Auto-Reject (Permission Denied)"
        else "Has Subscribers"
            H->>H: "Start Timeout Timer"
            H->>HA: "Emit onPermissionRequest(request, responder)"
            HA->>H: "responder.allow() or responder.deny()"
            H->>S: "Send PermissionReply"
            S-->>G: "Execute Action or Return Error"
        end
    end
```
**Sources:** [website/src/content/docs/docs/approvals.mdx:10-12](), [website/src/content/docs/docs/approvals.mdx:16-17](), [website/src/content/docs/docs/approvals.mdx:31-32]()

---

## Kernel-Level Permissions Policy

Static permissions are defined during VM creation via the `AgentOs.create` options [website/src/content/docs/docs/permissions.mdx:51-53](). The policy supports both simple string shorthands (`"allow"`, `"deny"`) and complex rule-based configurations.

### Serialization to Sidecar
The `serializePermissionsForSidecar` function converts the TypeScript `Permissions` object into a `PermissionsPolicy` format understood by the Rust sidecar [packages/runtime-core/src/kernel-proxy.ts:1000-1002]().

- **Filesystem Scope (`fs`)**: Rules map to `operations` (e.g., `read`, `write`) and `paths` (filesystem globs) [website/src/content/docs/docs/permissions.mdx:69-71]().
- **Pattern Scope**: Used for `network`, `childProcess`, `process`, `env`, and `binding` permissions, mapping to `operations` and `patterns` (host, command name, env var name, binding name) [website/src/content/docs/docs/permissions.mdx:78-80]().

### Default Behavior
The sandbox is deny-by-default for outward-facing capabilities. When you pass no policy, this baseline applies:
- `fs`: `allow` (virtualized in-memory filesystem only)
- `childProcess`: `allow`
- `process`: `allow`
- `env`: `allow`
- `network`: `deny` (no network egress until opted in)
- `binding`: `deny` (auto-granted to `allow` if bindings are registered and no policy is set)
[website/src/content/docs/docs/permissions.mdx:18-27](), [website/src/content/docs/docs/permissions.mdx:38-45]()

Your policy is merged **over** this baseline. Omitted scopes keep their default; they are **not** denied. So `{ network: "allow" }` grants the network while keeping the execution essentials [website/src/content/docs/docs/permissions.mdx:30-32]().

**Diagram: Kernel-Level Permissions Policy**
```mermaid
graph TD
    A[AgentOs.create(config)] --> B{permissions object}
    B --> C{Scope: "fs"}
    B --> D{Scope: "network"}
    B --> E{Scope: "childProcess"}
    B --> F{Scope: "process"}
    B --> G{Scope: "env"}
    B --> H{Scope: "binding"}

    C -- "string: 'allow' | 'deny'" --> C1[Apply to all FS ops]
    C -- "object: { default, rules }" --> C2[Apply rules by path, operation]
    D -- "string: 'allow' | 'deny'" --> D1[Apply to all network ops]
    D -- "object: { default, rules }" --> D2[Apply rules by host/port, operation]
    E -- "string: 'allow' | 'deny'" --> E1[Apply to all childProcess ops]
    E -- "object: { default, rules }" --> E2[Apply rules by command, operation]
    F -- "string: 'allow' | 'deny'" --> F1[Apply to all process ops]
    F -- "object: { default, rules }" --> F2[Apply rules by pattern, operation]
    G -- "string: 'allow' | 'deny'" --> G1[Apply to all env ops]
    G -- "object: { default, rules }" --> G2[Apply rules by variable name, operation]
    H -- "string: 'allow' | 'deny'" --> H1[Apply to all binding ops]
    H -- "object: { default, rules }" --> H2[Apply rules by binding name, operation]

    C2 --> C3[Path Globs: /home/agentos/secrets/**]
    D2 --> D3[Patterns: example.com:80]
    E2 --> E3[Patterns: "npm", "git"]
    H2 --> H3[Patterns: "weather", "math"]

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style E1 fill:#f9f,stroke:#333,stroke-width:2px
    style F1 fill:#f9f,stroke:#333,stroke-width:2px
    style G1 fill:#f9f,stroke:#333,stroke-width:2px
    style H1 fill:#f9f,stroke:#333,stroke-width:2px
```
**Sources:** [website/src/content/docs/docs/permissions.mdx:51-91]()

---

## Security and Isolation

The system is designed to prevent adversarial agents from bypassing or spoofing permissions.

### Cross-Session Isolation
Permission IDs are often simple integers (e.g., `"1"`) minted by ACP adapters. To prevent "Cross-Session Permission-Reply Confusion," the kernel maintains a separate `pendingPermissionReplies` map for every session [packages/runtime-core/src/kernel-proxy.ts:302-304]().

- A reply to `Session A` for permission `"1"` will never satisfy a pending request for `Session B` with the same ID.
- Events are routed strictly by `sessionId`.

### Host Callback Protection
The `host_callback` RPC path is a high-risk vector where a guest might try to forge CLI command frames. The kernel validates these frames against the `tool.invoke` policy even if they bypass the standard CLI entry point.

**Diagram: Host Callback Validation**
```mermaid
graph TD
    subgraph "Guest Space"
        A["Guest Code"] -- "sidecar_request (host_callback)" --> B["Sidecar RPC"]
    end

    subgraph "Kernel Space (agent-os.ts)"
        B --> C{"handleHostCallback"}
        C -- "Input Type: command" --> D["handleAgentOsToolkitCommand"]
        D --> E{"invokeHostTool"}
        E -- "Check Permissions" --> F{"tool.invoke granted?"}
        F -- "No" --> G["DENY: Throw Error (EACCES)"]
        F -- "Yes" --> H["EXECUTE: Run HostTool"]
    end
```
**Sources:** [packages/runtime-core/src/kernel-proxy.ts:1000-1002]()

---

## Timeout and Auto-Rejection

To prevent the system from hanging on unanswered prompts:
1. **Auto-Reject on No Subscribers**: If `onPermissionRequest` is triggered but no listeners are registered for that session, the request is immediately denied. This is part of the `permissionPolicy: "ask"` mechanism [website/src/content/docs/docs/approvals.mdx:10-12]().
2. **Timeout Handling**: Every pending permission request is governed by a timer. If the host does not respond within this window, the `pendingPermissionReplies` entry is deleted and the promise is rejected. The `acp.maxPendingPermissionsPerSession` and `acp.maxPendingPermissionsPerVm` limits also prevent an excessive number of pending requests from accumulating [website/src/content/docs/docs/resource-limits.mdx:39-40]().

**Sources:**
- [website/src/content/docs/docs/approvals.mdx:10-12]()
- [website/src/content/docs/docs/resource-limits.mdx:39-40]()

---

# Page: Built-in Agent Adapters

# Built-in Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/tests/session_e2e.rs](crates/client/tests/session_e2e.rs)
- [crates/client/tests/session_event_types.rs](crates/client/tests/session_event_types.rs)
- [packages/core/tests/claude-session.nightly.test.ts](packages/core/tests/claude-session.nightly.test.ts)
- [packages/core/tests/helpers/rich-media.ts](packages/core/tests/helpers/rich-media.ts)
- [packages/core/tests/opencode-session.nightly.test.ts](packages/core/tests/opencode-session.nightly.test.ts)
- [packages/core/tests/pi-headless.test.ts](packages/core/tests/pi-headless.test.ts)
- [software/codex/src/adapter.ts](software/codex/src/adapter.ts)
- [software/codex/tests/package.test.mjs](software/codex/tests/package.test.mjs)
- [test-harness/src/agent-os-conformance-fixture.ts](test-harness/src/agent-os-conformance-fixture.ts)
- [test-harness/src/agent-os-conformance.ts](test-harness/src/agent-os-conformance.ts)
- [website/src/components/marketing/registry/RegistryPageClient.tsx](website/src/components/marketing/registry/RegistryPageClient.tsx)
- [website/src/content/docs/docs/agents/claude.mdx](website/src/content/docs/docs/agents/claude.mdx)
- [website/src/content/docs/docs/agents/codex.mdx](website/src/content/docs/docs/agents/codex.mdx)
- [website/src/content/docs/docs/agents/opencode.mdx](website/src/content/docs/docs/agents/opencode.mdx)
- [website/src/content/docs/docs/agents/pi.mdx](website/src/content/docs/docs/agents/pi.mdx)
- [website/src/data/registry.ts](website/src/data/registry.ts)
- [website/src/pages/registry/[slug].astro](website/src/pages/registry/[slug].astro)

</details>



AgentOS provides a set of built-in agent adapters that implement the **Agent Control Protocol (ACP)**. These adapters act as the bridge between the AgentOS VM and the specific logic of third-party coding agents like Pi, Claude, Codex, or OpenCode. Each adapter is packaged as a software descriptor that projects the necessary npm dependencies into the VM and configures the execution environment.

## The AGENT_CONFIGS Registry

The `AGENT_CONFIGS` registry (conceptually represented in the `RegistryEntry` and `generatedRegistry` systems) maps agent IDs to their respective ACP adapter packages and required underlying agent SDKs.

| Agent ID | ACP Adapter Package | Underlying Agent Package | Status |
| :--- | :--- | :--- | :--- |
| `pi` | `@agentos-software/pi` | `@mariozechner/pi-coding-agent` | Available |
| `claude` | `@agentos-software/claude-code` | `@anthropic-ai/claude-code` | Available |
| `opencode` | `@agentos-software/opencode` | `@rivet-dev/agentos-opencode` | Available |
| `codex` | `@agentos-software/codex` | Codex (WASI binary) | Available |

Sources: [website/src/data/registry.ts:97-104](), [packages/core/tests/pi-headless.test.ts:2-3](), [packages/core/tests/claude-session.nightly.test.ts:3-3](), [packages/core/tests/opencode-session.nightly.test.ts:9-9]()

## Software Projection & Lifecycle

Adapters are integrated into the VM using `AgentSoftwareDescriptor`. When a VM is created with a specific agent software, AgentOS ensures that the software packages are projected into the VM, typically under `/opt/agentos`.

### Implementation Data Flow
The following diagram illustrates how an agent package (like `pi`) is transformed into a functional ACP process inside the VM during `openSession`.

**Software Projection to ACP Process**
```mermaid
graph TD
    subgraph "Host Space"
        A["AgentSoftwareDescriptor (@agentos-software/pi)"] -- "packagePath" --> B["AgentOs.create()"]
    end

    subgraph "AgentOS VM (Code Entity Space)"
        B -- "Project" --> D["/opt/agentos/bin/pi-acp"]
        E["AgentOs.openSession({ agent: 'pi' })"] -- "ACP Protocol" --> F["spawn()"]
        F -- "exec" --> G["node /opt/agentos/bin/pi-acp"]
    end

    G -- "ACP (JSON-RPC 2.0)" --> H["AgentSideConnection"]
    H -- "SDK Calls" --> I["@mariozechner/pi-coding-agent"]
```
Sources: [packages/core/tests/pi-headless.test.ts:60-67](), [packages/core/tests/pi-headless.test.ts:106-116](), [crates/client/tests/session_e2e.rs:90-93]()

## Adapter Implementations

### Pi (`@agentos-software/pi`)
The Pi adapter provides a headless SDK-based interface. It manages a `models.json` configuration file inside the VM to handle provider credentials (e.g., Anthropic API keys) [packages/core/tests/pi-headless.test.ts:72-86](). It supports rich media, though it currently preserves image tool results on the provider path without advertising embedded-context capabilities for structured ACP output [packages/core/tests/pi-headless.test.ts:219-221]().

### Claude (`@agentos-software/claude-code`)
The Claude adapter wraps the Claude Code agent. It is often tested with a full registry of shell commands to ensure it can execute PATH-backed tools like `sh` or `bash` [packages/core/tests/claude-session.nightly.test.ts:168-182](). It supports rich media prompts, including exact PNG preservation in both prompts and tool results [packages/core/tests/claude-session.nightly.test.ts:217-239]().

### Codex (`@agentos-software/codex`)
Codex is unique as it is delivered as a **WASI binary** (`codex.wasm`) built using a custom toolchain that links against the AgentOS-specific `wasi-libc` [software/codex/tests/package.test.mjs:78-80](), [software/codex/tests/package.test.mjs:89-107]().
*   **ACP Entrypoint**: Uses `codex-acp` (a Node.js wrapper) to bridge the ACP protocol to the WASI execution [software/codex/tests/package.test.mjs:77-81]().
*   **Reasoning Effort**: The WASI build is patched to support reasoning effort levels like `Max` and `Ultra` [software/codex/tests/package.test.mjs:150-162]().
*   **Media Handling**: The Codex ACP adapter explicitly rejects unsupported rich media (image, audio, resource links) rather than silently dropping them [software/codex/tests/package.test.mjs:182-228]().

### OpenCode (`@agentos-software/opencode`)
OpenCode runs inside the VM with support for skills and MCP (Model Context Protocol) servers.
*   **Configuration**: Reads configuration from `/home/agentos/.config/opencode/opencode.json` [website/src/content/docs/docs/agents/opencode.mdx:32-33]().
*   **Provider Support**: Auto-detects providers (Anthropic, OpenAI, Gemini, etc.) via environment variables injected into the session [website/src/content/docs/docs/agents/opencode.mdx:19-28]().

## Environment Variable & Prompt Injection

Environment variables are critical for configuring adapters without user intervention. These are passed during `openSession`.

**Environment Injection Flow**
```mermaid
graph LR
    subgraph "Client Space"
        A["AgentOs.openSession()"] -- "env: { ANTHROPIC_API_KEY: '...' }" --> B["Sidecar"]
    end
    
    subgraph "VM Runtime Space"
        B -- "Spawn ACP Adapter" --> C["Process.env"]
        C -- "Used by" --> D["Adapter Logic"]
        D -- "Auth" --> E["LLM Provider"]
    end
```
Sources: [packages/core/tests/pi-headless.test.ts:110-115](), [website/src/content/docs/docs/agents/opencode.mdx:55-58]()

## Technical Summary Table

| Feature | Pi | Claude | Codex | OpenCode |
| :--- | :--- | :--- | :--- | :--- |
| **Runtime** | Node.js | Node.js | WASI / Node.js Bridge | Node.js |
| **Config Path** | `~/.pi/agent/` | Environment Vars | `~/.config/codex/` | `~/.config/opencode/` |
| **Rich Media** | Image (Preserved) | Image (Full Support) | Rejected (via ACP) | Supported |
| **Primary Tooling** | Shell / FS | Shell / FS | Shell (Unified Exec Off) | Skills / MCP |

Sources: [packages/core/tests/pi-headless.test.ts:72-73](), [software/codex/tests/package.test.mjs:131-133](), [website/src/content/docs/docs/agents/opencode.mdx:32-33](), [packages/core/tests/claude-session.nightly.test.ts:217-221]()

---

# Page: Filesystem & Storage

# Filesystem & Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execution/assets/runners/wasi-module.js](crates/execution/assets/runners/wasi-module.js)
- [crates/native-sidecar/tests/filesystem.rs](crates/native-sidecar/tests/filesystem.rs)
- [crates/vfs/assets/base-filesystem.json](crates/vfs/assets/base-filesystem.json)
- [crates/vfs/package-format/v1.bare](crates/vfs/package-format/v1.bare)
- [crates/vfs/src/engine/engines/object.rs](crates/vfs/src/engine/engines/object.rs)
- [crates/vfs/src/posix/overlay_fs.rs](crates/vfs/src/posix/overlay_fs.rs)
- [crates/vfs/src/posix/vfs.rs](crates/vfs/src/posix/vfs.rs)
- [crates/vfs/tests/conformance.rs](crates/vfs/tests/conformance.rs)
- [crates/vfs/tests/posix_root_fs.rs](crates/vfs/tests/posix_root_fs.rs)
- [crates/vfs/tests/posix_vfs.rs](crates/vfs/tests/posix_vfs.rs)
- [examples/filesystem/mount-custom-vfs.ts](examples/filesystem/mount-custom-vfs.ts)
- [packages/agentos-toolchain/src/generated-package-format.ts](packages/agentos-toolchain/src/generated-package-format.ts)
- [packages/core/tests/mount-reconfigure.test.ts](packages/core/tests/mount-reconfigure.test.ts)
- [packages/core/tests/mount.test.ts](packages/core/tests/mount.test.ts)
- [packages/runtime-core/src/kernel-proxy.ts](packages/runtime-core/src/kernel-proxy.ts)
- [website/src/content/docs/docs/agent-to-agent.mdx](website/src/content/docs/docs/agent-to-agent.mdx)
- [website/src/content/docs/docs/approvals.mdx](website/src/content/docs/docs/approvals.mdx)
- [website/src/content/docs/docs/crash-course.mdx](website/src/content/docs/docs/crash-course.mdx)
- [website/src/content/docs/docs/filesystem.mdx](website/src/content/docs/docs/filesystem.mdx)
- [website/src/content/docs/docs/permissions.mdx](website/src/content/docs/docs/permissions.mdx)

</details>



AgentOS implements a multi-layered virtual filesystem stack that provides every VM with a consistent POSIX-like environment. The system uses an overlay filesystem to combine a read-only base layer (containing system binaries and core utilities) with a mutable, copy-on-write (COW) layer for persistent or ephemeral changes.

The filesystem architecture is designed to support high-performance local operations while allowing external storage systems (like S3 or Google Drive) to be mounted directly into the guest's directory tree.

### High-Level Architecture

The filesystem stack is composed of three primary components: the **Virtual Filesystem (VFS) Trait**, the **Overlay FS**, and the **Mount Plugin System**.

```mermaid
graph TD
    subgraph "Guest VM Space"
        API["Filesystem API (read/write/stat)"]
        Guard["Path Guard (POSIX Normalization)"]
        Shell["Shell & Exec (sh/spawn)"]
    end

    subgraph "Kernel VFS Layer"
        VFS_Trait["VirtualFileSystem Trait"]
        Overlay["OverlayFilesystem (COW)"]
        MountTable["MountTable / Mount Registry"]
    end

    subgraph "Storage Backends"
        Base["Base Layer (assets/base-filesystem.json)"]
        Mem["MemoryFileSystem (Mutable)"]
        Host["HostDirFilesystem"]
        S3["S3/Object Storage Plugin"]
    end

    API --> Guard
    Guard --> VFS_Trait
    VFS_Trait --> Overlay
    Overlay --> Base
    Overlay --> Mem
    VFS_Trait --> MountTable
    MountTable --> Host
    MountTable --> S3
    Shell --> API
```
**Sources:** [crates/native-sidecar/tests/filesystem.rs:11-16](), [website/src/content/docs/docs/filesystem.mdx:7-17](), [packages/runtime-core/src/kernel-proxy.ts:16-18]()

---

### Virtual Filesystem (VFS) & Overlay

The core of the storage engine is the `VirtualFileSystem` trait (Rust) and interface (TypeScript) [packages/runtime-core/src/test-runtime.ts:16](). This abstraction allows the kernel to treat different storage backends uniformly. 

Every VM starts with an **Overlay Filesystem** [crates/vfs/src/posix/overlay_fs.rs:1-10](). This combines a read-only "lower" layer—the **Base Filesystem**—with a "upper" layer that captures all writes. The base layer is bootstrapped from a predefined manifest [crates/vfs/assets/base-filesystem.json:1-10]().

**Key Concepts:**
*   **Copy-on-Write (COW):** Files in the lower layer are only copied to the upper layer when a write operation is initiated.
*   **Whiteouts:** Deleting a file that exists in the lower layer creates a "whiteout" entry in the upper layer to hide it from the view.
*   **Snapshots:** The mutable state can be exported as a `SidecarResourceSnapshot` [packages/runtime-core/src/sidecar-process.ts:26](), allowing the VM state to persist across sleep/wake cycles [website/src/content/docs/docs/filesystem.mdx:7-8]().

For details, see [Virtual Filesystem (VFS) & Overlay](#4.1).

**Sources:** [crates/vfs/src/posix/overlay_fs.rs:1-10](), [website/src/content/docs/docs/filesystem.mdx:7-8](), [packages/runtime-core/src/kernel-proxy.ts:26-29]()

---

### Mount Plugins & External Storage

AgentOS supports attaching external storage to specific paths in the VM via the `mountFs` API [website/src/content/docs/docs/filesystem.mdx:53-55](). Mounts are defined using a `MountConfig` which specifies the plugin type and its specific configuration.

| Mount Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Native Mount** | `NativeMountConfig` | High-performance mounts handled by the sidecar (e.g., `host_dir`, `s3`, `google_drive`) [packages/runtime-core/src/kernel-proxy.ts:39-45](). |
| **Host Directory** | `HostDirFilesystem` | Maps a directory on the host machine into the VM with symlink escape protection [crates/native-sidecar/tests/filesystem.rs:50-55](). |
| **JS Bridge** | `LocalCompatMount` | Allows TypeScript-defined filesystems to be bridged to the Rust sidecar [packages/runtime-core/src/kernel-proxy.ts:273-277](). |
| **Memory** | `MemoryFileSystem` | An ephemeral in-memory backend for temporary storage [crates/native-sidecar/tests/filesystem.rs:15](). |

Mounts can be configured as `readOnly` [packages/runtime-core/src/kernel-proxy.ts:36](). The sidecar manages these plugins via `SidecarMountDescriptor` [packages/runtime-core/src/kernel-proxy.ts:49-55]().

For details, see [Mount Plugins & External Storage](#4.2).

**Sources:** [packages/runtime-core/src/kernel-proxy.ts:31-73](), [website/src/content/docs/docs/filesystem.mdx:9-59](), [packages/core/tests/mount.test.ts:120-132]()

---

### Filesystem API & Shell Execution

The `AgentOs` class provides a high-level API for interacting with the filesystem, including `readFile`, `writeFile`, `stat`, and `move` [packages/core/tests/mount.test.ts:8-32](). Every call passes through path normalization to ensure POSIX compliance.

**System Interaction Diagram:**

```mermaid
sequenceDiagram
    participant User as "Client API (TS/Rust)"
    participant Proxy as "KernelProxy / Sidecar Client"
    participant Sidecar as "agent-os-sidecar"
    participant VFS as "HostDir / Memory FS"

    User->>Proxy: writeFile("/data/foo.txt", "content")
    Proxy->>Sidecar: JSON-RPC: fs_write
    Sidecar->>VFS: write_file_with_mode()
    VFS-->>Sidecar: Success (0o600)
    Sidecar-->>User: void
```

**Features:**
*   **Permissions:** Filesystem access is governed by a kernel-level permission policy [website/src/content/docs/docs/permissions.mdx:7-14](). Rules can be defined by glob paths and specific operations like `read` or `write` [website/src/content/docs/docs/permissions.mdx:70-72]().
*   **Shell Management:** The system provides `ShellHandle` and `PTY` support for interactive sessions [packages/runtime-core/src/kernel-proxy.ts:15]().
*   **WASI Support:** A WASI preview1 runner bridges guest syscalls (like `fd_read`, `path_open`) to the host filesystem implementation [crates/execution/assets/runners/wasi-module.js:131-154]().

For details, see [Filesystem API & Shell Execution](#4.3).

**Sources:** [website/src/content/docs/docs/filesystem.mdx:63-86](), [packages/runtime-core/src/kernel-proxy.ts:15-18](), [crates/execution/assets/runners/wasi-module.js:131-154](), [website/src/content/docs/docs/permissions.mdx:70-72]()

---

# Page: Virtual Filesystem (VFS) & Overlay

# Virtual Filesystem (VFS) & Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execution/assets/runners/wasi-module.js](crates/execution/assets/runners/wasi-module.js)
- [crates/kernel/src/kernel.rs](crates/kernel/src/kernel.rs)
- [crates/native-sidecar/src/execution/child_process.rs](crates/native-sidecar/src/execution/child_process.rs)
- [crates/native-sidecar/src/execution/mod.rs](crates/native-sidecar/src/execution/mod.rs)
- [crates/native-sidecar/src/execution/process.rs](crates/native-sidecar/src/execution/process.rs)
- [crates/native-sidecar/src/execution/signals.rs](crates/native-sidecar/src/execution/signals.rs)
- [crates/native-sidecar/src/filesystem.rs](crates/native-sidecar/src/filesystem.rs)
- [crates/native-sidecar/src/package_projection.rs](crates/native-sidecar/src/package_projection.rs)
- [crates/native-sidecar/src/service.rs](crates/native-sidecar/src/service.rs)
- [crates/native-sidecar/tests/filesystem.rs](crates/native-sidecar/tests/filesystem.rs)
- [crates/native-sidecar/tests/package_projection.rs](crates/native-sidecar/tests/package_projection.rs)
- [crates/native-sidecar/tests/projection_bench.rs](crates/native-sidecar/tests/projection_bench.rs)
- [crates/vfs/CLAUDE.md](crates/vfs/CLAUDE.md)
- [crates/vfs/assets/base-filesystem.json](crates/vfs/assets/base-filesystem.json)
- [crates/vfs/build.rs](crates/vfs/build.rs)
- [crates/vfs/package-format/v1.bare](crates/vfs/package-format/v1.bare)
- [crates/vfs/src/engine/engines/object.rs](crates/vfs/src/engine/engines/object.rs)
- [crates/vfs/src/package_format/mod.rs](crates/vfs/src/package_format/mod.rs)
- [crates/vfs/src/package_format/pack.rs](crates/vfs/src/package_format/pack.rs)
- [crates/vfs/src/posix/overlay_fs.rs](crates/vfs/src/posix/overlay_fs.rs)
- [crates/vfs/src/posix/vfs.rs](crates/vfs/src/posix/vfs.rs)
- [crates/vfs/tests/conformance.rs](crates/vfs/tests/conformance.rs)
- [crates/vfs/tests/package_format.rs](crates/vfs/tests/package_format.rs)
- [crates/vfs/tests/posix_root_fs.rs](crates/vfs/tests/posix_root_fs.rs)
- [crates/vfs/tests/posix_vfs.rs](crates/vfs/tests/posix_vfs.rs)
- [packages/agentos-toolchain/src/aospkg.ts](packages/agentos-toolchain/src/aospkg.ts)
- [packages/agentos-toolchain/src/generated-package-format.ts](packages/agentos-toolchain/src/generated-package-format.ts)
- [packages/core/tests/acp-reactor-regression.test.ts](packages/core/tests/acp-reactor-regression.test.ts)
- [scripts/check-agentos-client-protocol-compat.mjs](scripts/check-agentos-client-protocol-compat.mjs)

</details>



The Virtual Filesystem (VFS) in AgentOS provides a unified interface for filesystem operations across different storage backends. It utilizes a layered overlay architecture to manage the root filesystem, combining a base read-only layer with an ephemeral copy-on-write (CoW) layer and optional external mounts.

### Architecture Overview

The filesystem stack is built on a "lower/upper" overlay model. The root filesystem typically consists of multiple "lowers" (read-only snapshots or bundled images) and a single "upper" writable layer.

#### Key Components
- **VirtualFileSystem Trait**: An abstraction that allows different backends (in-memory, host-synced, S3, Tar) to implement standard POSIX-like operations [crates/kernel/src/vfs.rs:49-52]().
- **Overlay Filesystem**: A kernel-level mechanism that merges multiple directories into one. It handles file deletions using "whiteouts" [crates/vfs/src/posix/overlay_fs.rs:1-10]().
- **Layer Store**: Manages the stack of filesystem layers, ensuring that writes are directed to the ephemeral upper layer while reads fall through to the lowers.
- **AnchoredFd**: An owned file descriptor resolved strictly beneath a mount root to prevent directory traversal (TOCTOU-safe) [crates/native-sidecar/src/filesystem.rs:152-154]().

### Code Entity Mapping: VFS & Overlay

The following diagram maps high-level filesystem concepts to the specific Rust and TypeScript entities that implement them.

**VFS Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["File Operations"]
        B["Layered Filesystem"]
        C["Snapshots"]
        D["External Mounts"]
        E["Package Mounts"]
    end

    subgraph "Code Entity Space"
        A --> FS_API["GuestFilesystemCallRequest"]
        B --> OVERLAY["OverlayFileSystem"]
        C --> SNAPSHOT["RootFilesystemSnapshot"]
        D --> MOUNT["MountEntry / MountPlugin"]
        E --> TARFS["TarFileSystem"]
        
        FS_API --- FS_MOD["crates/native-sidecar/src/filesystem.rs"]
        OVERLAY --- POSIX_MOD["crates/vfs/src/posix/overlay_fs.rs"]
        SNAPSHOT --- ROOT_MOD["crates/kernel/src/root_fs.rs"]
        MOUNT --- KERNEL_MOD["crates/kernel/src/kernel.rs"]
        TARFS --- TAR_MOD["crates/vfs/src/posix/vfs.rs"]
    end
```
**Sources:** [crates/native-sidecar/src/filesystem.rs:7-10](), [crates/kernel/src/kernel.rs:17-22](), [crates/vfs/src/posix/overlay_fs.rs:1-5](), [crates/kernel/src/root_fs.rs:40-42]()

---

### Root Filesystem & Overlay Implementation

The root filesystem is managed by the `RootFileSystem` struct [crates/kernel/src/root_fs.rs:40-42](). It defines the stack of layers and coordinates dispatching to the underlying VFS implementations.

#### Overlay Structure
1.  **Lowers**: A list of read-only snapshots or bundled images. Earlier entries shadow later ones.
2.  **Upper**: A writable ephemeral layer where all changes made during the session are stored.
3.  **Shadow Sync**: A mechanism to synchronize host writes from active processes back into the kernel's view of the filesystem [crates/native-sidecar/src/execution/launch.rs:13-14]().

#### Data Flow: File Write
When a write operation occurs (e.g., via a guest syscall):
1.  **RPC Dispatch**: The request is received as a `GuestFilesystemCallRequest` [crates/native-sidecar/src/filesystem.rs:7-9]().
2.  **Path Resolution**: The kernel resolves the path through the `MountTable` to find the correct `MountedFileSystem` [crates/kernel/src/kernel.rs:17-18]().
3.  **Copy-on-Write (CoW)**: If the file exists in a read-only lower layer, the `OverlayFileSystem` copies it to the upper layer before modification.
4.  **Host Synchronization**: For native executions, writes to the host filesystem are tracked and synchronized to maintain consistency [crates/native-sidecar/src/execution/launch.rs:13-14]().

**Filesystem Operation Flow**
```mermaid
sequenceDiagram
    participant G as Guest Process
    participant K as Sidecar Kernel
    participant O as OverlayFileSystem
    participant U as Upper Layer (Writable)
    
    G->>K: GuestFilesystemCallRequest(Operation)
    K->>O: Dispatch to Path
    alt Path is in Lower (RO)
        O->>U: Copy-on-Write (CoW)
    end
    O->>U: Perform Operation
    U-->>K: Result
    K-->>G: GuestFilesystemResultResponse
```
**Sources:** [crates/native-sidecar/src/filesystem.rs:7-10](), [crates/vfs/src/posix/overlay_fs.rs:1-10](), [crates/native-sidecar/src/execution/launch.rs:13-14]()

---

### Snapshot Import/Export

AgentOS supports full serialization of filesystem layers into snapshots, enabling persistence and state distribution.

#### Snapshot Format
Snapshots are encoded as `RootFilesystemSnapshot` objects [crates/kernel/src/root_fs.rs:40-42]().
- **Encoding**: The `encode_snapshot` function handles the transformation of a filesystem state into a portable format [crates/kernel/src/root_fs.rs:41-42]().
- **Metadata**: Includes POSIX modes, ownership (UID/GID), and modification times [crates/vfs/package-format/v1.bare:46-53]().

#### Package Format (`.aospkg`)
For distribution, AgentOS uses a custom BARE-encoded container format [crates/vfs/package-format/v1.bare:1-6]().
- **Chunk 1**: `PackageManifest` (Runtime metadata, commands, env) [crates/vfs/package-format/v1.bare:122-142]().
- **Chunk 2**: `MountIndex` (Precomputed index of the tar content) [crates/vfs/package-format/v1.bare:145-147]().
- **Chunk 3**: Uncompressed mount tar served byte-for-byte by `TarFileSystem` [crates/vfs/package-format/v1.bare:5-6]().

**Sources:** [crates/kernel/src/root_fs.rs:40-42](), [crates/vfs/package-format/v1.bare:1-147](), [packages/agentos-toolchain/src/generated-package-format.ts:69-102]()

---

### Base Filesystem Bootstrap

The base filesystem is initialized from a JSON definition or a bundled snapshot [crates/vfs/assets/base-filesystem.json]().

#### Initialization Sequence
1.  **Bootstrap Materialization**: The `initial_shadow_sync_inventory` identifies the starting state of the filesystem [crates/native-sidecar/src/execution/launch.rs:10-14]().
2.  **Protection**: Certain paths (shadow sync paths) are protected to prevent guest interference with kernel state [crates/native-sidecar/src/execution/launch.rs:11-12]().
3.  **WASI Runtime Seams**: For WASM modules, a host seam (`__agentOSWasiHost`) provides the necessary hooks for stdio, fd lookup, and sync-RPC bridges [crates/execution/assets/runners/wasi-module.js:6-32]().

| Component | Responsibility |
| :--- | :--- |
| **TarFileSystem** | mmap-backed access to package contents without extraction [crates/native-sidecar/tests/projection_bench.rs:14-17]() |
| **Shadow Sync** | Idempotent sync of process host-writes back to kernel [crates/native-sidecar/src/execution/launch.rs:13-14]() |
| **VfsError** | Standardized error mapping (e.g., `ENOENT`, `EPERM`) [crates/kernel/src/vfs.rs:79-115]() |

**Sources:** [crates/native-sidecar/src/execution/launch.rs:9-14](), [crates/execution/assets/runners/wasi-module.js:1-32](), [crates/vfs/assets/base-filesystem.json]()

---

### VirtualFileSystem Trait & Mounts

The `VirtualFileSystem` trait defines the contract for all storage providers in the AgentOS ecosystem.

#### Key Trait Methods
- `read_dir`: Returns directory entries [crates/kernel/src/vfs.rs:50-52]().
- `stat`: Returns `VirtualStat` metadata [crates/kernel/src/vfs.rs:50-52]().
- `utimes`: Sets access and modification times using `VirtualUtimeSpec` [crates/kernel/src/vfs.rs:50-52]().
- `rename`: Supports atomic `RENAME_EXCHANGE` and `RENAME_NOREPLACE` [crates/kernel/src/vfs.rs:50-52]().

#### Mount Management
The `MountTable` manages the mapping of guest paths to `MountedFileSystem` instances [crates/kernel/src/kernel.rs:17-18]().
- **MountOptions**: Configuration for read-only status, visibility, and plugin-specific flags [crates/kernel/src/kernel.rs:17-18]().
- **MountPluginRegistry**: A registry of available filesystem drivers (e.g., host_dir, memory) [crates/native-sidecar/src/service.rs:55-59]().

**Sources:** [crates/kernel/src/vfs.rs:49-52](), [crates/kernel/src/kernel.rs:17-18](), [crates/native-sidecar/src/service.rs:55-59]()

---

# Page: Mount Plugins & External Storage

# Mount Plugins & External Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/actor-uds-client/protocol/v1.bare](crates/actor-uds-client/protocol/v1.bare)
- [crates/actor-uds-client/src/lib.rs](crates/actor-uds-client/src/lib.rs)
- [crates/actor-uds-client/tests/client.rs](crates/actor-uds-client/tests/client.rs)
- [crates/agentos-sidecar/src/session_store/performance_tests.rs](crates/agentos-sidecar/src/session_store/performance_tests.rs)
- [crates/client/tests/native_root_mount_e2e.rs](crates/client/tests/native_root_mount_e2e.rs)
- [crates/native-sidecar/src/plugins/js_bridge.rs](crates/native-sidecar/src/plugins/js_bridge.rs)
- [crates/native-sidecar/src/vm_sqlite.rs](crates/native-sidecar/src/vm_sqlite.rs)
- [crates/native-sidecar/tests/chunked_actor_sqlite.rs](crates/native-sidecar/tests/chunked_actor_sqlite.rs)
- [crates/vm-config/src/lib.rs](crates/vm-config/src/lib.rs)
- [docker/build/linux-gnu.Dockerfile](docker/build/linux-gnu.Dockerfile)
- [docker/build/linux-gnu.Dockerfile.dockerignore](docker/build/linux-gnu.Dockerfile.dockerignore)
- [examples/filesystem/mount-custom-vfs.ts](examples/filesystem/mount-custom-vfs.ts)
- [packages/core/src/options-schema.ts](packages/core/src/options-schema.ts)
- [packages/core/tests/mount-reconfigure.test.ts](packages/core/tests/mount-reconfigure.test.ts)
- [packages/core/tests/mount.test.ts](packages/core/tests/mount.test.ts)
- [packages/core/tests/options-schema.test.ts](packages/core/tests/options-schema.test.ts)
- [packages/runtime-core/src/kernel-proxy.ts](packages/runtime-core/src/kernel-proxy.ts)
- [packages/sidecar-binary/scripts/build.mjs](packages/sidecar-binary/scripts/build.mjs)
- [turbo.json](turbo.json)
- [website/src/content/docs/docs/agent-to-agent.mdx](website/src/content/docs/docs/agent-to-agent.mdx)
- [website/src/content/docs/docs/approvals.mdx](website/src/content/docs/docs/approvals.mdx)
- [website/src/content/docs/docs/crash-course.mdx](website/src/content/docs/docs/crash-course.mdx)
- [website/src/content/docs/docs/filesystem.mdx](website/src/content/docs/docs/filesystem.mdx)
- [website/src/content/docs/docs/permissions.mdx](website/src/content/docs/docs/permissions.mdx)

</details>



Mounts allow AgentOS VMs to access storage beyond the ephemeral overlay filesystem. They provide a mechanism to attach host directories, cloud storage (S3, Google Drive), and custom virtual filesystems (VFS) to specific paths within the VM's root directory.

## Mount Configuration Architecture

Mounts are configured during VM creation via the `AgentOsOptions` (TypeScript) or `CreateVmConfig` (Rust sidecar). The system supports multiple mount types, primarily categorized into **Native Mounts** (handled by the Rust sidecar) and **Plain Mounts** (handled via a bridge to the host runtime).

### Mount Configuration Types

The configuration follows a structured hierarchy to distinguish between different storage backends:

| Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Native** | `NativeMountConfig` | Mounts managed by the Rust sidecar using native plugins like `host_dir` or `s3`. [packages/runtime-core/src/kernel-proxy.ts:39-45]() |
| **Plain** | `PlainMountConfig` | In-process mounts where the driver logic resides in the TypeScript/JavaScript host. [packages/runtime-core/src/kernel-proxy.ts:31-37]() |
| **Plugin** | `NativeMountPluginDescriptor` | A descriptor containing a plugin `id` and a JSON `config` blob. [packages/runtime-core/src/kernel-proxy.ts:5-5]() |

### Data Flow: Configuration to VM

When `AgentOs.create` is called, mount configurations are validated via `permissionsSchema` and `agentOsLimitsSchema` [packages/core/src/options-schema.ts:100-165](). They are then serialized into `SidecarMountDescriptor` objects for the sidecar [packages/runtime-core/src/kernel-proxy.ts:47-73]().

```mermaid
graph TD
    subgraph "TypeScript / Node.js Space"
        A["AgentOs.create(options)"] --> B["options-schema validation"]
        B --> C["serializeMountConfigForSidecar"]
    end

    subgraph "Sidecar / Kernel Space"
        D["CreateVmConfig (Rust)"]
        E["FileSystemPluginFactory"]
        F["JsBridgeMountPlugin"]
        G["ChunkedActorSqlite (Native)"]
    end

    C -- "JSON-RPC" --> D
    D --> E
    E --> F
    E --> G
```
Sources: `packages/runtime-core/src/kernel-proxy.ts:47-73` (), `crates/vm-config/src/lib.rs:14-64` (), `crates/native-sidecar/src/plugins/js_bridge.rs:33-41` ().

## Native Mounts

Native mounts are executed by the `agent-os-sidecar` binary. These are preferred for high-performance access to host resources or when using standard cloud protocols.

### Host Directory Mounts
Host directory mounts map a path from the machine running the sidecar into the VM. The guest sees only the mounted subtree, and path-escape attempts (symlinks, `..`) are confined to the mount root [website/src/content/docs/docs/filesystem.mdx:15-19]().

### S3 Mounts
Mount an S3 bucket with the built-in `s3` plugin. It uses a block-store backend where file contents are split into 4MB chunks to keep partial reads/writes efficient [website/src/content/docs/docs/filesystem.mdx:23-33]().

### SQLite / Actor Storage
The `chunked_actor_sqlite` plugin is used primarily for actor-based persistence. It connects to a SQLite database via UDS (Unix Domain Socket) to store metadata and file blocks [crates/native-sidecar/tests/chunked_actor_sqlite.rs:26-53]().

Sources: `website/src/content/docs/docs/filesystem.mdx:9-41` (), `crates/native-sidecar/tests/chunked_actor_sqlite.rs:26-53` ().

## JS Bridge & Custom VFS Mounts

The `js_bridge` plugin acts as a proxy, allowing the Rust sidecar to call back into the TypeScript host to satisfy filesystem requests. This enables mounting any arbitrary JavaScript object that implements the `VirtualFileSystem` interface.

### JsBridgeMountPlugin Implementation
The `JsBridgeMountPlugin` implements `FileSystemPluginFactory` [crates/native-sidecar/src/plugins/js_bridge.rs:33-41](). It translates VFS operations into `JsBridgeCallRequest` payloads sent over the sidecar RPC [crates/native-sidecar/src/plugins/js_bridge.rs:110-115]().

### Sequence: Guest Read via JS Bridge

```mermaid
sequenceDiagram
    participant Guest as Guest Process (WASM)
    participant Sidecar as Sidecar (JsBridgeFilesystem)
    participant Host as TS Host (AgentOs)
    participant Driver as Custom VFS Driver

    Guest->>Sidecar: read("/mnt/data/file.txt")
    Sidecar->>Host: SidecarRequest::JsBridgeCall(operation: "readFile")
    Host->>Driver: driver.readFile("/file.txt")
    Driver-->>Host: Base64 Data
    Host-->>Sidecar: SidecarResponse::JsBridgeResult(data)
    Sidecar-->>Guest: Bytes
```
Sources: `crates/native-sidecar/src/plugins/js_bridge.rs:104-143` (), `crates/client/tests/native_root_mount_e2e.rs:137-146` ().

## Root Filesystem Mounts

AgentOS supports booting with a "Native Root". Instead of the standard ephemeral Alpine-based root, the entire `/` directory can be backed by a plugin (e.g., `js_bridge` or `chunked_actor_sqlite`).

*   **Configuration**: Set `rootFilesystem.type` to `"native"` and provide a plugin descriptor [packages/core/tests/options-schema.test.ts:20-32]().
*   **Actor Persistence**: In Rivet actors, the root is typically a `js_bridge` mount connecting to the actor's durable SQLite storage [crates/client/tests/native_root_mount_e2e.rs:3-9]().

Sources: `packages/core/tests/options-schema.test.ts:20-32` (), `crates/client/tests/native_root_mount_e2e.rs:3-12` (), `crates/vm-config/src/lib.rs:27-44` ().

## Security & Permissions

Mount access is governed by the VM's `PermissionsPolicy`. By default, the filesystem scope is granted, but it can be restricted using rules that specify `mode` ("allow" or "deny"), `operations`, and `paths` (glob patterns) [packages/core/src/options-schema.ts:59-82]().

*   **Validation**: The `permissionsSchema` ensures rules are strictly formatted [packages/core/src/options-schema.ts:100-109]().
*   **Path Isolation**: Path-escape attempts are blocked by the kernel VFS layer; for example, symlinks in a host mount cannot point to files outside the host directory root [website/src/content/docs/docs/filesystem.mdx:17-17]().

Sources: `packages/core/src/options-schema.ts:59-109` (), `website/src/content/docs/docs/filesystem.mdx:87-102` ().

---

# Page: Filesystem API & Shell Execution

# Filesystem API & Shell Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [crates/kernel/src/kernel.rs](crates/kernel/src/kernel.rs)
- [crates/native-sidecar/src/execution/child_process.rs](crates/native-sidecar/src/execution/child_process.rs)
- [crates/native-sidecar/src/execution/mod.rs](crates/native-sidecar/src/execution/mod.rs)
- [crates/native-sidecar/src/execution/process.rs](crates/native-sidecar/src/execution/process.rs)
- [crates/native-sidecar/src/execution/signals.rs](crates/native-sidecar/src/execution/signals.rs)
- [crates/native-sidecar/src/filesystem.rs](crates/native-sidecar/src/filesystem.rs)
- [crates/native-sidecar/src/service.rs](crates/native-sidecar/src/service.rs)
- [packages/core/tests/acp-reactor-regression.test.ts](packages/core/tests/acp-reactor-regression.test.ts)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/custom-vfs-mount-hook.test.ts](packages/core/tests/custom-vfs-mount-hook.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)

</details>



The AgentOS Filesystem and Shell APIs provide a POSIX-like interface for interacting with the VM's virtual environment. These APIs bridge the gap between high-level SDK calls (TypeScript/Rust) and the low-level kernel operations managed by the sidecar.

## Filesystem API

The filesystem API supports standard operations including reading, writing, moving, and deleting files, as well as directory management and recursive operations. All paths must be absolute; the client enforces this via path guards before any request is sent to the sidecar [crates/client/src/fs.rs:4-11]().

### Core Operations & Data Flow

Filesystem operations follow a request-response pattern over the Agent Control Protocol (ACP). The `AgentOs` client handles path normalization and security checks before dispatching a `GuestFilesystemCallRequest` to the sidecar [crates/client/src/fs.rs:21-24]().

| Method | Description | Path Guard |
| :--- | :--- | :--- |
| `read_file` | Reads file content as raw bytes. | Absolute [crates/client/src/fs.rs:4](). |
| `write_file` | Writes `FileContent` (Text or Bytes) to a path. | Absolute [crates/client/src/fs.rs:9](). |
| `mkdir` | Creates directories. Supports `recursive: true` (mkdir -p). | Absolute [crates/client/src/fs.rs:8](). |
| `readdir` | Lists immediate children of a directory. | Absolute [crates/client/src/fs.rs:104](). |
| `stat` | Returns `VirtualStat` (metadata, size, permissions). | Absolute [crates/client/src/fs.rs:133-155](). |
| `delete` | Removes files or directories (recursive supported). | Absolute [crates/client/src/fs.rs:119-123](). |

**Filesystem Command Flow**

Title: Filesystem Request Pipeline
```mermaid
graph TD
    subgraph "SDK Layer (Rust/TS)"
        A["AgentOs::write_file(path, content)"] --> B["_assertSafeAbsolutePath(path)"]
        B --> C["Map to GuestFilesystemOperation"]
    end

    subgraph "Wire Protocol (ACP)"
        C --> D["GuestFilesystemCallRequest"]
        D --> E["Sidecar VFS Dispatcher"]
    end

    subgraph "Kernel Layer"
        E --> F["Overlay Filesystem"]
        F --> G["Physical Storage / Host Mount"]
    end

    G --> H["GuestFilesystemResultResponse"]
    H --> A
```
Sources: [crates/client/src/fs.rs:1-27](), [crates/client/tests/fs_e2e.rs:34-146]()

### Batch Operations & Snapshots

To optimize network overhead, the API provides batch methods:
*   **`write_files`**: Accepts a vector of `BatchWriteEntry`. Unlike `write_file`, this method automatically creates parent directories and never rejects the entire call; instead, it returns a list of `BatchWriteResult` indicating success or failure for each entry [crates/client/src/fs.rs:9-11](), [crates/client/src/fs.rs:92-103]().
*   **`snapshot_root_filesystem`**: Captures the current state of the root filesystem. The resulting `RootSnapshotExport` uses an octal-string format for `mode` (e.g., `"0755"`) and encodes file content as UTF-8 or Base64 [crates/client/src/fs.rs:176-208]().

Sources: [crates/client/src/fs.rs:92-111](), [crates/client/src/fs.rs:176-210]()

---

## Shell Execution

AgentOS manages two types of process execution: short-lived commands (`exec`) and interactive sessions (`shell`).

### Shell Management (ShellHandle & PTY)

Interactive shells are created via `open_shell`. This returns a `ShellHandle` containing a synthetic ID (e.g., `shell-1`), which is distinct from a system PID [crates/client/src/shell.rs:7-12]().

*   **PTY Emulation**: While the native wire protocol does not have a dedicated PTY request, a shell is modeled as a guest process spawned via `ExecuteRequest` [crates/client/src/shell.rs:9-11](). The sidecar's `ActiveProcess` struct manages the `tty_master_fd` for PTY communication [crates/native-sidecar/src/execution/process.rs:100]().
*   **Stream Routing**: Data streams are separated. `on_shell_data` carries `stdout` only, while `on_shell_stderr` provides a dedicated stream for error output [crates/client/src/shell.rs:13-19](). These streams are backed by `tokio::sync::broadcast` channels [crates/client/src/stream.rs:1-6]().
*   **Readiness Gate**: The `acp_terminal_lifecycle_lock` ensures that terminals are not connected after VM shutdown has initiated [crates/client/src/shell.rs:172-181]().

Sources: [crates/client/src/shell.rs:1-19](), [crates/client/src/shell.rs:75-80](), [crates/client/src/shell.rs:172-181](), [crates/native-sidecar/src/execution/process.rs:100](), [crates/client/src/stream.rs:1-6]()

### Exec & Spawn

Execution of commands is handled by two primary patterns:

1.  **`exec`**: Runs a command string to completion and captures all output (stdout/stderr) into an `ExecResult` [crates/client/src/process.rs:174-181]().
2.  **`spawn`**: Starts a process and returns a `SpawnHandle`. It allows for streaming stdio and management of the process lifecycle (kill/stop/wait) [crates/client/src/process.rs:6-8]().

**Command Resolution Logic**
AgentOS uses `resolve_exec_command` to decide how to run a command line [crates/client/src/command_line.rs:77-93]():
*   **Direct Path**: If the command is "shell-free" (no metacharacters like `|`, `>`, `$`), it is tokenized and spawned directly to preserve the real exit code [crates/client/src/command_line.rs:14-20]().
*   **Shell Path**: If shell syntax or POSIX builtins (like `cd` or `export`) are detected, the entire line is wrapped in `sh -c "<command>"` [crates/client/src/command_line.rs:23-48](), [crates/client/src/command_line.rs:51-71]().

Title: Process Execution Strategy
```mermaid
graph TD
    subgraph "Command Parser (crates/client/src/command_line.rs)"
        Input["exec('ls -l | grep txt')"] --> Check{"command_requires_shell?"}
        Check -- "Yes (| detected)" --> ShellPath["sh -c 'ls -l | grep txt'"]
        Check -- "No" --> DirectPath["[ls, -l]"]
    end

    subgraph "Process Registry (crates/client/src/process.rs)"
        ShellPath --> Req["ExecuteRequest"]
        DirectPath --> Req
        Req --> Handle["SpawnHandle (PID)"]
    end

    subgraph "Sidecar Execution"
        Req --> Spawn["posix_spawn / fork"]
    end
```
Sources: [crates/client/src/command_line.rs:1-93](), [crates/client/src/process.rs:174-181]()

### Process Monitoring
The SDK maintains a `processes` map to track SDK-spawned processes, while the kernel process table tracks the global state [crates/client/src/process.rs:6-8]().
*   **`all_processes`**: Returns a list of all processes in the VM [crates/client/src/process.rs:8]().
*   **`process_tree`**: Returns a forest of `ProcessTreeNode` objects representing the parent-child relationships [crates/client/src/process.rs:159-163]().

Sources: [crates/client/src/process.rs:6-8](), [crates/client/src/process.rs:159-163]()

---

# Page: Host Tools & Toolkits

# Host Tools & Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [justfile](justfile)
- [packages/agentos/src/actor.ts](packages/agentos/src/actor.ts)
- [packages/agentos/src/index.ts](packages/agentos/src/index.ts)
- [packages/agentos/src/inspector-tabs/lib/source.ts](packages/agentos/src/inspector-tabs/lib/source.ts)
- [packages/agentos/src/inspector-tabs/lib/types.ts](packages/agentos/src/inspector-tabs/lib/types.ts)
- [packages/agentos/src/inspector-tabs/main.tsx](packages/agentos/src/inspector-tabs/main.tsx)
- [packages/agentos/src/inspector-tabs/styles.css](packages/agentos/src/inspector-tabs/styles.css)
- [packages/agentos/src/inspector-tabs/tabs/processes.tsx](packages/agentos/src/inspector-tabs/tabs/processes.tsx)
- [packages/agentos/src/inspector-tabs/vm-status-badges.tsx](packages/agentos/src/inspector-tabs/vm-status-badges.tsx)
- [packages/agentos/src/types.ts](packages/agentos/src/types.ts)
- [packages/agentos/tests/actor.test.ts](packages/agentos/tests/actor.test.ts)
- [packages/core/src/agent-os.ts](packages/core/src/agent-os.ts)
- [packages/core/src/runtime-compat.ts](packages/core/src/runtime-compat.ts)
- [packages/core/src/runtime.ts](packages/core/src/runtime.ts)
- [packages/core/src/sidecar/rpc-client.ts](packages/core/src/sidecar/rpc-client.ts)
- [website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx](website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx)
- [website/src/content/docs/docs/architecture/agent-sessions.mdx](website/src/content/docs/docs/architecture/agent-sessions.mdx)
- [website/src/content/docs/docs/architecture/filesystem.mdx](website/src/content/docs/docs/architecture/filesystem.mdx)
- [website/src/content/docs/docs/bindings.mdx](website/src/content/docs/docs/bindings.mdx)
- [website/src/content/docs/docs/workflows.mdx](website/src/content/docs/docs/workflows.mdx)

</details>



Host Tools allow the agentOS VM to expose host-side JavaScript/TypeScript functions to the guest environment as executable CLI commands. This mechanism enables agents to perform high-privileged or complex operations (like database queries, API calls, or specialized calculations) that are executed safely on the host while appearing as standard POSIX tools inside the sandbox.

### Conceptual Overview

The system bridges the gap between the host's "Code Space" and the guest's "Command Space" using three primary abstractions:
1.  **`HostTool`**: An individual function with a Zod-validated input schema and an execution handler [packages/core/src/bindings.ts:5-15]().
2.  **`ToolKit`**: A logical grouping of `HostTool`s, identified by a unique name [packages/core/src/bindings.ts:17-22]().
3.  **Tool Shims**: Automatically generated executable scripts placed in the guest's `/usr/local/bin` that proxy calls back to the host via the sidecar [packages/core/src/agent-os.ts:2421-2450]().

#### Data Flow: Natural Language to Tool Execution

The following diagram illustrates how an agent's intent (Natural Language) translates into a validated function call on the host.

**Tool Execution Lifecycle**
```mermaid
graph TD
    subgraph "Guest VM (Userland)"
        [AgentIntent] -- "Executes" --> [Shim]
        [Shim] -- "POST /call" --> [ToolsPort]
    end

    subgraph "Sidecar / Host Boundary"
        [ToolsPort] -- "JSON-RPC Frame" --> [HandleHostCallback]
        [HandleHostCallback] -- "Validates Schema" --> [ZodValidation]
    end

    subgraph "Host Runtime (TypeScript Core)"
        [ZodValidation] -- "Success" --> [HostTool_execute]
        [HostTool_execute] -- "Return Value" --> [JsonResponse]
    end

    [JsonResponse] -- "Stdout" --> [Shim]
    [Shim] -- "Process Exit" --> [AgentIntent]

    style [Shim] stroke-dasharray: 5 5
    [Shim] [("/usr/local/bin/agentos-math")]
    [HandleHostCallback] ["AgentOs.handleHostCallback()"]
    [ZodValidation] ["zodToJsonSchema()"]
    [ToolsPort] ["AGENTOS_TOOLS_PORT"]
```
Sources: [packages/core/src/agent-os.ts:2421-2450](), [packages/core/src/bindings-zod.ts:1-10](), [packages/core/src/agent-os.ts:3486-3500]()

---

### Defining Toolkits and Tools

Toolkits are defined using the `toolKit` and `hostTool` factory functions. Every tool must define an `inputSchema` using **Zod**, which agentOS uses to automatically generate JSON schemas for the agent and to validate inputs before they reach the host's `execute` function [packages/core/src/bindings.ts:5-22]().

| Entity | Role | Key Properties |
| :--- | :--- | :--- |
| `HostTool` | Atomic operation | `inputSchema`, `execute`, `description` |
| `ToolKit` | Namespace | `name`, `tools` (Record of HostTools) |
| `AgentOs` | Host Orchestrator | `toolKits` array in `CreateVmConfig` |

**Example Definition**
```typescript
const mathToolKit = toolKit({
    name: "math",
    tools: {
        add: hostTool({
            description: "Add two numbers",
            inputSchema: z.object({ a: z.number(), b: z.number() }),
            execute: ({ a, b }) => ({ sum: a + b }),
        }),
    },
});
```
Sources: [packages/core/src/bindings.ts:5-22](), [packages/core/src/bindings-zod.ts:1-10]()

---

### Implementation & Data Flow

When a VM is created with toolkits, agentOS performs several bootstrap steps:
1.  **Validation**: It ensures no toolkit name conflicts exist and validates Zod bindings [packages/core/src/bindings.ts:24-40]().
2.  **Shim Generation**: For every toolkit (e.g., `math`), a binary named `agentos-<name>` (e.g., `agentos-math`) is written to the guest filesystem, typically under `/usr/local/bin` [packages/core/src/agent-os.ts:2421-2440]().
3.  **Port Allocation**: The host starts an internal RPC server, and the port is injected into the guest environment as `AGENTOS_TOOLS_PORT` [packages/core/src/agent-os.ts:2445-2455]().

#### Internal RPC Routing
When a tool shim is executed in the guest, it sends a `host_callback` frame to the sidecar. The host handles this in `handleHostCallback` [packages/core/src/agent-os.ts:3486-3500]().

**Host Callback Class Relationships**
```mermaid
classDiagram
    class AgentOs {
        -Map _toolKits
        +handleHostCallback(frame)
        -invokeHostTool(kit, tool, input)
    }
    class ToolKit {
        +string name
        +Record tools
    }
    class HostTool {
        +ZodSchema inputSchema
        +Function execute
    }
    class BindingPermissions {
        +string mode
        +string[] patterns
    }

    AgentOs "1" *-- "n" ToolKit : registers
    ToolKit "1" *-- "n" HostTool : contains
    AgentOs ..> BindingPermissions : checks before execute
```
Sources: [packages/core/src/agent-os.ts:21-22](), [packages/core/src/bindings.ts:1-40](), [packages/core/src/runtime-compat.ts:206-209]()

---

### Security & Permissions

Host tools are protected by the `binding` permission (formerly `tool.invoke`). By default, even if a toolkit is registered, an agent cannot call it unless explicitly permitted in the `Permissions` object [packages/core/src/runtime-compat.ts:194-201]().

#### Permission Patterns
Permissions use a colon-delimited string format: `toolkitName:toolName`.
*   `math:add`: Permits only the `add` tool in the `math` toolkit.
*   `math:*`: Permits all tools in the `math` toolkit.
*   `*`: Permits all tools in all registered toolkits.

**Enforcement Logic:**
The `invokeHostTool` function checks the `binding` permission policy before dispatching to the tool's `execute` handler. If denied, the shim receives a permission error on stderr and exits with a non-zero code [packages/core/src/agent-os.ts:3486-3510]().

#### Adversarial Protection
agentOS protects against "forged" RPC frames. Even if an untrusted guest bypasses the CLI shim and emits a raw `host_callback` frame directly to the sidecar, the host's `handleHostCallback` routing still enforces the `binding` policy [packages/core/src/agent-os.ts:3486-3500]().

Sources: [packages/core/src/runtime-compat.ts:194-209](), [packages/core/src/agent-os.ts:3486-3510]()

---

### Tool Shims and AGENTOS_TOOLS_PORT

The tool shims are lightweight wrappers. When run, they:
1.  Collect CLI arguments.
2.  Package them into a JSON payload.
3.  Send a `POST` request to `http://127.0.0.1:$AGENTOS_TOOLS_PORT/call`.

The `AGENTOS_TOOLS_PORT` is a dynamic port assigned at VM startup. Inside the VM, any language (Python, Node, Bash) can interact with host tools by speaking to this local HTTP/RPC server [packages/core/src/agent-os.ts:2445-2455]().

**Shim Execution Sequence**
1.  **Guest**: `agentos-math add --a 1 --b 2`
2.  **Shim**: Translates flags to `{ "a": 1, "b": 2 }`.
3.  **Transport**: Sends JSON-RPC to host via `AGENTOS_TOOLS_PORT`.
4.  **Host**: Validates `math:add` permission via `BindingPermissions`.
5.  **Host**: Runs `execute({a: 1, b: 2})`.
6.  **Guest**: Receives `{ "ok": true, "result": { "sum": 3 } }` on stdout.

Sources: [packages/core/src/agent-os.ts:2421-2455](), [packages/core/src/runtime-compat.ts:206-209](), [packages/core/src/agent-os.ts:3486-3510]()

---

# Page: Scheduling & Networking

# Scheduling & Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)
- [website/src/content/docs/docs/architecture/networking.mdx](website/src/content/docs/docs/architecture/networking.mdx)

</details>



This section covers how AgentOS manages time-based execution and virtualized network communication. These subsystems allow agents to perform background tasks via cron jobs and interact with services running inside the VM via a secure, port-based fetching mechanism.

## Cron Scheduling

The scheduling system is managed by the `CronManager`, which supports complex time-based triggers using 5, 6, or 7-field cron expressions (via the `croner` grammar) or one-shot ISO-8601 timestamps [crates/client/src/cron.rs:3-5](). It provides a robust mechanism for running background actions without manual polling.

### Architecture Overview
The system is split between a high-level manager that tracks job state and a `ScheduleDriver` that handles the actual timing logic [crates/client/src/cron.rs:8-11]().

*   **CronAction**: Jobs can trigger three types of actions: starting a new agent session (`CronAction::Session`), executing a shell command (`CronAction::Exec`), or invoking a host-side callback (`CronAction::Callback`) [crates/client/src/cron.rs:45-61]().
*   **Overlap Policies**: To handle cases where a new tick occurs while the previous job is still running, the system supports three `CronOverlap` policies: `Allow` (run concurrently), `Skip` (ignore the new tick), or `Queue` (run immediately after the current one finishes) [crates/client/src/cron.rs:35-43]().
*   **Event Stream**: Lifecycle events defined in `CronEvent` (`Fire`, `Complete`, `Error`) are broadcast to subscribers [crates/client/src/cron.rs:166-182]().

### Cron System Mapping
The following diagram illustrates the relationship between the TypeScript management layer and the underlying Rust client implementation.

**Cron Management Entity Mapping**
```mermaid
graph TD
    subgraph "TypeScript (packages/core)"
        TS_CM["CronManager"] -- "schedules" --> TS_Job["CronJobState"]
        TS_CM -- "delegates to" --> TS_Driver["ScheduleDriver"]
    end

    subgraph "Rust Client (crates/client)"
        R_CM["CronManager"] -- "manages" --> R_Job["CronJobState"]
        R_CM -- "uses" --> R_Driver["ScheduleDriver trait"]
        R_Timer["TimerScheduleDriver"] -- "implements" --> R_Driver
    end

    TS_CM -. "Mirrors" .-> R_CM
    TS_Job -. "Mirrors" .-> R_Job
```
Sources: [crates/client/src/cron.rs:203-210](), [crates/client/src/cron.rs:153-162](), [crates/client/src/cron.rs:8-11]()

For details on expression parsing and overlap logic, see [Cron Scheduling](#6.1).

---

## Virtual Networking (vm.fetch)

AgentOS provides a virtualized networking layer through `vm.fetch`. Unlike standard network requests that exit to the internet, `vm.fetch` is strictly routed to guest servers listening on specific ports inside the VM kernel [crates/client/src/net.rs:3-6]().

### Request Lifecycle
1.  **Dispatch**: The host calls `AgentOs::http_request`. The host/authority part of the URL is discarded; only the `path` and `method` are used for the `HttpRequest` [crates/client/src/net.rs:40-49](), [crates/client/src/net.rs:69-77]().
2.  **Serialization**: Headers are converted to a JSON object, and the body is captured (for non-GET/HEAD methods) [crates/client/src/net.rs:94-107]().
3.  **Wire Protocol**: The request is wrapped in a `wire::VmFetchRequest` and sent via the Sidecar transport [crates/client/src/net.rs:123-133]().
4.  **Response**: The guest's response is base64-encoded in the `VmFetchResponsePayload`. The client decodes this back into a standard `HttpResponse` [crates/client/src/net.rs:28-37](), [crates/client/src/net.rs:167-181]().

### Networking Entity Mapping
This diagram shows how a host-side `fetch` call traverses the system to reach a service inside the VM.

**Virtual Networking Data Flow**
```mermaid
sequenceDiagram
    participant H as Host (AgentOs.http_request)
    participant C as crates/client/src/net.rs
    participant S as Sidecar (ACP)
    participant K as Kernel (Socket Table)

    H->>C: http_request(HttpRequest)
    Note over C: Serialize to VmFetchRequest
    C->>S: RequestPayload::VmFetchRequest
    S->>K: socket_connect_inet_loopback
    K-->>S: Byte Stream
    S-->>C: ResponsePayload::VmFetchResponse
    Note over C: Base64 Decode body
    C-->>H: HttpResponse
```
Sources: [crates/client/src/net.rs:69-136](), [crates/client/src/net.rs:155-182](), [website/src/content/docs/docs/architecture/networking.mdx:43-45]()

### Security and Limits
To prevent resource exhaustion and SSRF (Server-Side Request Forgery), the networking layer enforces strict limits:
*   **Buffer Limits**: Components like headers, paths, and bodies are checked against `VM_FETCH_BUFFER_LIMIT_BYTES` (defaulting to `DEFAULT_MAX_FRAME_BYTES`) [crates/client/src/net.rs:20-23](), [crates/client/src/net.rs:84-100]().
*   **Loopback Isolation**: The kernel socket table enforces that `socket_connect_inet_loopback` only succeeds against sockets bound within the same VM [website/src/content/docs/docs/architecture/networking.mdx:43-46]().

For details on the wire protocol and SSRF protection, see [Virtual Networking (vm.fetch)](#6.2).

---

## Child Pages
- [Cron Scheduling](#6.1) — CronManager architecture, CronExpr parsing, and overlap policies.
- [Virtual Networking (vm.fetch)](#6.2) — VmFetch wire protocol, serialization, and security boundaries.

---

# Page: Cron Scheduling

# Cron Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [examples/agent-to-agent/package.json](examples/agent-to-agent/package.json)
- [examples/approvals/package.json](examples/approvals/package.json)
- [examples/authentication/package.json](examples/authentication/package.json)
- [examples/bindings/package.json](examples/bindings/package.json)
- [examples/claude/package.json](examples/claude/package.json)
- [examples/codex/package.json](examples/codex/package.json)
- [examples/core/package.json](examples/core/package.json)
- [examples/crash-course/package.json](examples/crash-course/package.json)
- [examples/cron/package.json](examples/cron/package.json)
- [examples/custom/package.json](examples/custom/package.json)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)

</details>



The AgentOS Cron Scheduling system provides a robust mechanism for executing periodic or one-shot tasks within the virtual machine environment. It supports standard cron expressions (5, 6, or 7 fields) and ISO-8601 timestamps, managed via a flexible `ScheduleDriver` abstraction that decouples timing logic from execution logic.

## Architecture Overview

The scheduling system is split into two primary components: the `CronManager`, which handles the registry of jobs and their execution state, and the `ScheduleDriver`, which manages the actual timers and interrupts.

### System Entity Mapping

The following diagram maps natural language concepts to the specific code entities in both the TypeScript and Rust implementations.

**Diagram: Cron System Entity Map**
```mermaid
graph TD
    subgraph "Scheduling Domain"
        Schedule["Cron Schedule (Expression/ISO)"]
        Job["Cron Job"]
        Overlap["Overlap Policy"]
    end

    subgraph "TypeScript Core (packages/core)"
        TCM["CronManager"]
        TSD["ScheduleDriver"]
        TCA["CronAction"]
        TJS["CronJobState"]
    end

    subgraph "Rust Client (crates/client)"
        RCM["CronManager"]
        RSD["ScheduleDriver"]
        RCA["CronAction"]
        RJS["CronJobState"]
    end

    Schedule --> TCM & RCM
    Job --> TJS & RJS
    Overlap --> TJS & RJS
    TCM --> TSD
    RCM --> RSD
    TCA --> TCM
    RCA --> RCM
```
Sources: [crates/client/src/cron.rs:1-13](), [crates/client/src/cron.rs:199-205]()

## Cron Expressions and Parsing

AgentOS utilizes the `croner` grammar for parsing, supporting a wide range of fields and special characters. Cron fields are interpreted in the host **LOCAL** timezone by default [crates/client/src/cron.rs:13-13]().

| Field Count | Format |
| :--- | :--- |
| **5 Fields** | Standard Cron (Minute, Hour, DOM, Month, DOW) |
| **6 Fields** | Includes Seconds (Second, Minute, Hour, DOM, Month, DOW) |
| **7 Fields** | Includes Seconds and Years |

In addition to standard cron strings, the system accepts **ISO-8601 timestamps** for one-shot execution [crates/client/src/cron.rs:3-5]().

Sources: [crates/client/src/cron.rs:3-13](), [crates/client/src/cron.rs:140-148]()

## Overlap Policies

When a job is triggered while a previous instance of the same job is still running, the `overlap` policy (defined in `CronOverlap`) determines the behavior:

*   **`Allow` (Default):** Runs the new instance immediately, regardless of existing runs [crates/client/src/cron.rs:39-40]().
*   **`Skip`:** The new run is ignored if the job is currently active [crates/client/src/cron.rs:41-41]().
*   **`Queue`:** One (and only one) run is deferred. When the current run completes, the queued run starts immediately [crates/client/src/cron.rs:42-42]().

Sources: [crates/client/src/cron.rs:35-43]()

## Implementation Details

### Execution Flow

The `CronManager` coordinates with the `ScheduleDriver`. When the driver fires, it invokes a callback that triggers `execute_job` within the manager [crates/client/src/cron.rs:11-12]().

**Diagram: Cron Execution Sequence**
```mermaid
sequenceDiagram
    participant D as ScheduleDriver
    participant M as CronManager
    participant A as AgentOs (VM)

    D->>M: callback(jobId)
    M->>M: execute_job(job_id)
    M->>M: Check CronOverlap policy
    M->>M: emit(CronEvent::Fire)
    M->>A: perform CronAction
    alt Action is Session
        A->>A: open_session()
        A->>A: prompt()
        A->>A: delete_session()
    else Action is Exec
        A->>A: exec(command, args)
    end
    M->>M: emit(CronEvent::Complete)
    M->>M: Process queued_run if CronOverlap::Queue
```
Sources: [crates/client/src/cron.rs:202-260](), [crates/client/src/cron.rs:262-350]()

### CronAction Types

The system supports three distinct action types that can be performed upon a cron trigger, defined in the `CronAction` enum:

1.  **`Session`**: Opens a fresh durable session, prompts it, then deletes it. It accepts `CronSessionOptions` such as `cwd`, `env`, and `permission_policy` [crates/client/src/cron.rs:48-53]().
2.  **`Exec`**: Runs a command via the `exec` API with specific arguments [crates/client/src/cron.rs:54-55]().
3.  **`Callback`**: Invokes a host-side closure (`Arc<dyn Fn() -> ...>`). This is in-process only and cannot be serialized across the wire [crates/client/src/cron.rs:57-60]().

Sources: [crates/client/src/cron.rs:47-61](), [crates/client/src/cron.rs:66-75]()

### ScheduleDriver Abstraction

The `ScheduleDriver` abstraction allows AgentOS to delegate timing to different implementations. The default `TimerScheduleDriver` handles parsing the schedule and arming timers [crates/client/src/cron.rs:8-11]().

*   `schedule`: Registers a `ScheduleEntry` and returns a `ScheduleHandle` [crates/client/src/cron.rs:8-9]().
*   `cancel`: Disarms a previously scheduled job using its handle.
*   `dispose`: Tears down the driver and all active timers [crates/client/src/cron.rs:11-11]().

Sources: [crates/client/src/cron.rs:8-12]()

## Event Streaming

The `CronManager` emits lifecycle events via a `tokio::sync::broadcast` channel in the Rust client [crates/client/src/cron.rs:5-7]().

*   **`CronEvent::Fire`**: Emitted when the job is triggered [crates/client/src/cron.rs:168-169]().
*   **`CronEvent::Complete`**: Emitted after the action finishes, including the `duration_ms` [crates/client/src/cron.rs:170-175]().
*   **`CronEvent::Error`**: Emitted if the action fails, containing the error string [crates/client/src/cron.rs:176-181]().

Sources: [crates/client/src/cron.rs:167-182](), [crates/client/src/stream.rs:6-7]()

---

# Page: Virtual Networking (vm.fetch)

# Virtual Networking (vm.fetch)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/bridge/bridge-contract.json](crates/bridge/bridge-contract.json)
- [crates/client/tests/loopback_probe_e2e.rs](crates/client/tests/loopback_probe_e2e.rs)
- [crates/execution/src/javascript.rs](crates/execution/src/javascript.rs)
- [crates/native-sidecar/src/execution/javascript/http.rs](crates/native-sidecar/src/execution/javascript/http.rs)
- [crates/native-sidecar/src/plugins/host_dir.rs](crates/native-sidecar/src/plugins/host_dir.rs)
- [crates/vfs/src/posix/mount_table.rs](crates/vfs/src/posix/mount_table.rs)
- [crates/vfs/src/posix/tar_fs.rs](crates/vfs/src/posix/tar_fs.rs)
- [packages/build-tools/bridge-src/builtins/net.ts](packages/build-tools/bridge-src/builtins/net.ts)
- [packages/build-tools/bridge-src/global-exposure.ts](packages/build-tools/bridge-src/global-exposure.ts)
- [packages/runtime-browser/scripts/check-bridge-contract.mjs](packages/runtime-browser/scripts/check-bridge-contract.mjs)
- [website/src/content/docs/docs/architecture/networking.mdx](website/src/content/docs/docs/architecture/networking.mdx)

</details>



The `vm.fetch` system provides a virtualized networking layer that allows the host (or an agent) to communicate with guest servers running inside an AgentOS VM. Unlike standard networking, which routes to external IP addresses, `vm.fetch` routes requests directly to specific ports within the kernel's virtual network stack via the **VmFetch** wire protocol.

## Overview and Purpose

The primary purpose of `vm.fetch` is to enable secure, port-based communication between the host and guest without exposing the guest to the public internet. It tunnels HTTP-like request/response cycles through the Agent Control Protocol (ACP).

Key characteristics include:
- **Port-based Routing**: Requests are dispatched to a guest server listening on a specific `port` inside the kernel [crates/native-sidecar/src/execution/javascript/http.rs:188-191]().
- **Full Buffering**: Both request and response bodies are fully buffered in memory before transmission [crates/execution/src/javascript.rs:163-165]().
- **Wire Serialization**: Requests are serialized into JSON-RPC frames, and binary bodies are Base64-encoded for transport [crates/native-sidecar/src/execution/javascript/http.rs:155-172]().
- **Loopback Confinement**: The kernel socket table is the authoritative transport; loopback routing only succeeds if a socket is bound and listening within the same VM [website/src/content/docs/docs/architecture/networking.mdx:43-45]().

## Implementation and Data Flow

The `vm.fetch` implementation spans the TypeScript core (bridge), the Rust sidecar (execution/enforcement), and the kernel (socket table).

### Request Execution Flow
A request from the guest isolate (Layer 4) passes through the sidecar (Layer 2) where permissions are checked, before reaching the kernel socket table (Layer 1).

```mermaid
graph TD
    subgraph "Layer 4: Guest Bridge (V8)"
        A["fetch() / node:http"] --> B["v8-bridge.source.js"]
        B --> C["dispatchLoopbackServerRequest"]
    end

    subgraph "Layer 2: Sidecar Enforcement (TCB)"
        C --> D["Sidecar::http_request"]
        D --> E["Permission Check (Network)"]
        E --> F["Find Kernel Listener Port"]
        F --> G["serialize_http_loopback_request"]
    end

    subgraph "Layer 1: Kernel Socket Table"
        G --> H["socket_connect_inet_loopback"]
        H --> I["Guest Server Process"]
    end

    subgraph "Response Path"
        I --> J["VmFetchResponseHead"]
        J --> K["Base64 Encode Body"]
        K --> L["Return to Guest"]
    end

    style D stroke-width:2px
    style H stroke-dasharray: 5 5
```
**Sources:** [website/src/content/docs/docs/architecture/networking.mdx:32-42](), [crates/native-sidecar/src/execution/javascript/http.rs:63-74](), [packages/build-tools/bridge-src/builtins/net.ts:8-13]()

### Code Entity Mapping
This diagram maps the logical networking components to their specific code entities and data structures.

```mermaid
classDiagram
    class JavascriptHttpListenRequest {
        +server_id: u64
        +port: Option~u16~
        +hostname: Option~String~
    }
    class JavascriptHttpRequestOptions {
        +method: Option~String~
        +headers: BTreeMap~String, Value~
        +body: Option~String~
    }
    class HttpHeaderCollection {
        +normalized: BTreeMap~String, Vec~String~~
        +raw_pairs: Vec~String, String~~
    }
    class SidecarKernel {
        +socket_get(id)
        +socket_bind_inet(id, addr)
    }

    JavascriptHttpRequestOptions ..> HttpHeaderCollection : "parsed into"
    JavascriptHttpListenRequest --* SidecarKernel : "queries listener via"
    HttpHeaderCollection ..> serialize_http_loopback_request : "input to"
```
**Sources:** [crates/native-sidecar/src/execution/javascript/http.rs:28-49](), [crates/native-sidecar/src/execution/javascript/http.rs:76-79](), [crates/native-sidecar/src/execution/javascript/http.rs:188-197]()

## Protocol Details

### Header Serialization
Headers are normalized and serialized as a JSON object. The sidecar uses `HttpHeaderCollection` to store both normalized (lowercase) and raw pairs [crates/native-sidecar/src/execution/javascript/http.rs:45-49]().
- **Normalization**: Header names are converted to ASCII lowercase [crates/native-sidecar/src/execution/javascript/http.rs:84-85]().
- **Multi-value Headers**: If a header contains multiple values, they are represented as a string array in the JSON output [crates/native-sidecar/src/execution/javascript/http.rs:127-130]().

### Payload Size Limits
To prevent memory exhaustion, `vm.fetch` enforces strict limits:
- **Event Payload Limit**: `JAVASCRIPT_EVENT_PAYLOAD_LIMIT_BYTES` is set to 1MB [crates/execution/src/javascript.rs:163]().
- **Captured Output Limit**: `JAVASCRIPT_CAPTURED_OUTPUT_LIMIT_BYTES` is set to 16MB [crates/execution/src/javascript.rs:164]().
- **Stream Chunks**: `VM_FETCH_STREAM_CHUNK_MAX_BYTES` is limited to 64KB [crates/native-sidecar/src/execution/javascript/http.rs:5]().

## Security and Protection

### SSRF Protection & Egress Policy
The sidecar enforces network policy before any request leaves the VM or reaches a sensitive internal port.
- **Host Blocking**: The sidecar identifies loopback hosts (`localhost`, `127.0.0.1`, `::1`) to ensure they stay within the VM boundary [crates/native-sidecar/src/execution/javascript/http.rs:147-153]().
- **Permission Registry**: `CapabilityRegistry` is consulted during dispatch to verify the process has network egress rights [crates/native-sidecar/src/execution/javascript/http.rs:61-73]().

### loopbackExemptPorts
The `loopback_exempt_ports` configuration allows specific ports to bypass standard loopback confinement, typically to reach host-side services that are explicitly permitted [crates/client/tests/loopback_probe_e2e.rs:33]().
- **Host Connectivity**: This enables guest code to `fetch()` a service running on the host's `127.0.0.1` if the port is in the exemption list [crates/client/tests/loopback_probe_e2e.rs:1-5]().
- **Environment Variable**: This is passed to the sidecar via the `AGENTOS_LOOPBACK_EXEMPT_PORTS` environment variable [crates/execution/src/javascript.rs:64]().

### Summary Table

| Feature | Implementation Detail |
| :--- | :--- |
| **Request Timeout** | Defaults to 30 seconds (`HTTP_LOOPBACK_REQUEST_TIMEOUT`) [crates/native-sidecar/src/execution/javascript/http.rs:4](). |
| **Body Encoding** | Bodies are Base64 encoded using the standard engine [crates/native-sidecar/src/execution/javascript/http.rs:163-169](). |
| **Path Normalization** | Target URLs are formatted as `path + query` [crates/native-sidecar/src/execution/javascript/http.rs:174-186](). |
| **Listener Discovery** | Sidecar searches `active_processes` for matching `tcp_listeners` and `kernel_socket_id` [crates/native-sidecar/src/execution/javascript/http.rs:192-196](). |

**Sources:** [crates/native-sidecar/src/execution/javascript/http.rs:1-200](), [crates/execution/src/javascript.rs:1-170](), [website/src/content/docs/docs/architecture/networking.mdx:1-60](), [crates/client/tests/loopback_probe_e2e.rs:1-40]()

---

# Page: Runtime Environments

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

# Page: Browser Runtime (packages/browser)

# Browser Runtime (packages/browser)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/build-tools/scripts/browser-node-polyfills.test.mjs](packages/build-tools/scripts/browser-node-polyfills.test.mjs)
- [packages/build-tools/scripts/build-browser-node-polyfills.mjs](packages/build-tools/scripts/build-browser-node-polyfills.mjs)
- [packages/core/tests/websocket-wss.test.ts](packages/core/tests/websocket-wss.test.ts)
- [packages/playground/agentos-worker.js](packages/playground/agentos-worker.js)
- [packages/runtime-browser/src/converged-fs-bridge.ts](packages/runtime-browser/src/converged-fs-bridge.ts)
- [packages/runtime-browser/src/generated/node-polyfills.ts](packages/runtime-browser/src/generated/node-polyfills.ts)
- [packages/runtime-browser/src/runtime.ts](packages/runtime-browser/src/runtime.ts)
- [packages/runtime-browser/src/wasi-polyfill.ts](packages/runtime-browser/src/wasi-polyfill.ts)
- [packages/runtime-browser/tests/runtime/converged-fs-bridge.test.ts](packages/runtime-browser/tests/runtime/converged-fs-bridge.test.ts)
- [packages/runtime-browser/tests/runtime/wasi-polyfill.test.ts](packages/runtime-browser/tests/runtime/wasi-polyfill.test.ts)
- [packages/runtime-core/src/test-runtime.ts](packages/runtime-core/src/test-runtime.ts)
- [packages/runtime-core/tests/integration/bridge-child-process.nightly.test.ts](packages/runtime-core/tests/integration/bridge-child-process.nightly.test.ts)
- [packages/runtime-core/tests/integration/cross-runtime-pipes.nightly.test.ts](packages/runtime-core/tests/integration/cross-runtime-pipes.nightly.test.ts)
- [packages/runtime-core/tests/integration/dispose-behavior.test.ts](packages/runtime-core/tests/integration/dispose-behavior.test.ts)
- [packages/runtime-core/tests/integration/shim-streaming.test.ts](packages/runtime-core/tests/integration/shim-streaming.test.ts)
- [packages/runtime-core/tests/integration/wasi-spawn.nightly.test.ts](packages/runtime-core/tests/integration/wasi-spawn.nightly.test.ts)

</details>



The browser runtime provides a secure, isolated execution environment for AgentOS within web browsers. It leverages Web Workers for process isolation, the Origin Private File System (OPFS) for persistent storage, and a specialized worker protocol to bridge the host environment with the guest virtual machine.

## Architecture Overview

The browser runtime is structured around a "Driver" model where the host (main thread) manages the lifecycle of a worker that acts as the execution kernel. It utilizes a set of Node.js polyfills to provide a compatible environment for guest code.

### Data Flow and Code Entities

The following diagram illustrates how natural language concepts map to specific code entities and the flow of execution from the host to the guest.

**Host to Guest Execution Flow**
```mermaid
graph TD
    subgraph "Host Environment (Main Thread)"
        A["BrowserRuntimeDriverFactory"] -- "createRuntimeDriver()" --> B["BrowserRuntimeDriver"]
        B -- "postMessage(BrowserWorkerInitPayload)" --> C["Web Worker"]
    end

    subgraph "Guest Environment (Web Worker)"
        C --> D["worker.ts (Kernel)"]
        D -- "globalEval(IsolatedSource)" --> E["Guest Code Execution"]
        D -- "applyTimingMitigation()" --> F["Frozen Time / Performance"]
        D -- "SyncBridge" --> G["Synchronous FS/Network Ops"]
    end

    subgraph "Storage Layer"
        G -- "FileSystemDirectoryHandle" --> H["OPFS (OpfsFileSystem)"]
    end
```
Sources: `[packages/runtime-browser/src/runtime.ts:220-230]()`, `[packages/runtime-browser/src/runtime.ts:16-18]()`

## BrowserDriver & Runtime Factory

The `BrowserRuntimeDriver` manages the instantiation of the Web Worker and handles communication via the worker protocol.

- **`BrowserRuntimeDriver`**: Implements the `RuntimeDriver` interface for browser environments, handling `spawn`, `exec`, and `kill` operations `[packages/runtime-browser/src/runtime.ts:220-235]()`.
- **Polyfill Injection**: The runtime injects several Node.js polyfills into the worker environment, including `buffer`, `path`, `util`, `stream`, and `wasi` `[packages/runtime-browser/src/runtime.ts:1-18]()`.
- **Timing Mitigation**: Supports "freeze" mode to mitigate side-channel attacks by controlling the resolution of timers and `performance.now()` `[packages/runtime-browser/src/runtime.ts:21-21]()`.

Sources: `[packages/runtime-browser/src/runtime.ts:1-18]()`, `[packages/runtime-browser/src/runtime.ts:220-240]()`

## Worker Protocol & Sync Bridge

Since many Node.js APIs (like `fs.readFileSync`) are synchronous, but browser APIs (like OPFS or `fetch`) are asynchronous, AgentOS uses a bridge mechanism to allow the guest code in the worker to block until an asynchronous operation completes.

- **`VirtualFileSystem` Interface**: Defines the synchronous-looking asynchronous methods for file operations like `readFile`, `writeFile`, and `stat` `[packages/runtime-browser/src/runtime.ts:51-75]()`.
- **`StdioChannel`**: Handles the routing of `stdout` and `stderr` from the worker back to the host `[packages/runtime-browser/src/runtime.ts:20-20]()`.
- **Persistent Programs**: The executor can run service-style programs where the event loop is kept alive for async I/O until `process.exit` is called `[packages/runtime-browser/src/runtime.ts:140-141]()`.

Sources: `[packages/runtime-browser/src/runtime.ts:51-75]()`, `[packages/runtime-browser/src/runtime.ts:140-148]()`

## Filesystem & Storage

The browser runtime uses a combination of in-memory and persistent storage.

| Feature | Implementation |
| :--- | :--- |
| **In-Memory FS** | `InMemoryFileSystem` used for transient data `[packages/runtime-browser/src/runtime.ts:13-16]()`. |
| **OPFS Persistence** | Backed by the Origin Private File System for persistent guest data. |
| **Stat Metadata** | `VirtualStat` provides POSIX-compliant metadata (mode, size, ino, uid, gid) `[packages/runtime-browser/src/runtime.ts:30-49]()`. |
| **Directory Entries** | `VirtualDirEntry` handles directory traversal with type information `[packages/runtime-browser/src/runtime.ts:24-28]()`. |

Sources: `[packages/runtime-browser/src/runtime.ts:24-49]()`, `[packages/runtime-browser/src/runtime.ts:51-75]()`

## Permission Validation

Permission checks are defined on the host and evaluated when the guest attempts sensitive operations.

**Permission Security Mapping**
```mermaid
graph LR
    subgraph "Host Definitions"
        A["Permissions Object"] -- "contains" --> B["PermissionCheck<T>"]
    end

    subgraph "Check Categories"
        B --> C["fs (path, operation)"]
        B --> D["network (url, host, port)"]
        B --> E["childProcess (command, args, env)"]
        B --> F["env (name, value)"]
    end

    subgraph "Decision Logic"
        C & D & E & F --> G{"PermissionDecision"}
        G -- "boolean" --> H["Allow/Deny"]
        G -- "object" --> I["{ allowed, reason }"]
    end
```
Sources: `[packages/runtime-browser/src/runtime.ts:77-94]()`

### Default Policies
The runtime provides `allowAll` as a convenience for development, which permits all operations across all categories `[packages/runtime-browser/src/runtime.ts:100-105]()`. In production, these are typically restricted to a deny-by-default model.

## Network Policy

Network access is strictly controlled via the `network` permission check.

- **Granular Control**: Policies receive the `url`, `host`, and `port` of the outgoing request `[packages/runtime-browser/src/runtime.ts:85-85]()`.
- **SSRF Protection**: By intercepting requests at the driver level, the runtime can block access to internal metadata services or loopback addresses.
- **Polyfill Integration**: The `BROWSER_URL_POLYFILL_CODE` ensures that guest code using the `url` module follows the same resolution logic as the host `[packages/runtime-browser/src/generated/node-polyfills.ts:42-63]()`.

Sources: `[packages/runtime-browser/src/runtime.ts:85-85]()`, `[packages/runtime-browser/src/generated/node-polyfills.ts:42-63]()`

---

# Page: Python & POSIX Runtimes

# Python & POSIX Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/execution/assets/runners/python-runner.mjs](crates/execution/assets/runners/python-runner.mjs)
- [crates/execution/assets/runners/wasm-runner.mjs](crates/execution/assets/runners/wasm-runner.mjs)
- [crates/execution/src/lib.rs](crates/execution/src/lib.rs)
- [crates/execution/src/python.rs](crates/execution/src/python.rs)
- [crates/execution/tests/permission_flags.rs](crates/execution/tests/permission_flags.rs)
- [crates/execution/tests/python.rs](crates/execution/tests/python.rs)
- [crates/execution/tests/python_prewarm.rs](crates/execution/tests/python_prewarm.rs)
- [crates/native-sidecar/src/execution/launch.rs](crates/native-sidecar/src/execution/launch.rs)
- [crates/native-sidecar/src/execution/process_events.rs](crates/native-sidecar/src/execution/process_events.rs)
- [crates/native-sidecar/tests/service.rs](crates/native-sidecar/tests/service.rs)
- [crates/sidecar-protocol/src/wire.rs](crates/sidecar-protocol/src/wire.rs)
- [packages/agentos-apps/src/actors.ts](packages/agentos-apps/src/actors.ts)
- [packages/runtime-core/tests/integration/e2e-concurrently.nightly.test.ts](packages/runtime-core/tests/integration/e2e-concurrently.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-nextjs-build.nightly.test.ts](packages/runtime-core/tests/integration/e2e-nextjs-build.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npm-install.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npm-install.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npm-lifecycle.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npm-lifecycle.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npm-scripts.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npm-scripts.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npm-suite.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npm-suite.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npm-version-init.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npm-version-init.nightly.test.ts)
- [packages/runtime-core/tests/integration/e2e-npx-and-pipes.nightly.test.ts](packages/runtime-core/tests/integration/e2e-npx-and-pipes.nightly.test.ts)
- [toolchain/std-patches/crates/uu_dd/0001-wasi-compat.patch](toolchain/std-patches/crates/uu_dd/0001-wasi-compat.patch)

</details>



This section details the non-V8 execution environments supported by AgentOS: the **Pyodide-based Python runtime** and the **WASI-based POSIX userland**. These runtimes extend the capabilities of the AgentOS VM beyond standard JavaScript/TypeScript execution, allowing for data science, legacy system utilities, and low-level system interactions within the same security boundaries.

## Python Runtime

The Python runtime leverages **Pyodide**, a port of CPython to WebAssembly, to provide a full Python 3 environment inside the AgentOS ecosystem. The runtime is managed by the `PythonExecutionEngine` in the sidecar and a specialized JavaScript runner.

### Pyodide-based Execution
The sidecar orchestrates Python execution by spawning a Node.js process that runs `python-runner.mjs`. This runner initializes the Pyodide environment and bridges it to the AgentOS kernel.

1.  **Engine Initialization**: `PythonExecutionEngine` handles context creation and pre-warming of the Pyodide environment [crates/execution/src/python.rs:156-173]().
2.  **VFS Bridging**: Python I/O is redirected to the AgentOS virtual filesystem through a specialized RPC bridge. Supported methods include `fsRead`, `fsWrite`, `fsStat`, and `fsReaddir` [crates/execution/src/python.rs:74-91]().
3.  **Network Bridging**: Python `socket` and `http` calls are intercepted and routed through the kernel's networking stack via `httpRequest`, `dnsLookup`, and `socketConnect` RPCs [crates/execution/src/python.rs:89-98]().

### Data Flow: Python Execution
The following diagram illustrates how a Python script moves from the host application through the AgentOS kernel into the Pyodide interpreter.

**Python Execution Pipeline**
```mermaid
graph TD
    subgraph "Sidecar (Rust)"
        "PythonEngine"["PythonExecutionEngine"] -- "spawn" --> "NodeProc"["Node.js Process"]
    end

    subgraph "Guest Runner (JS/WASM)"
        "NodeProc" -- "loads" --> "Runner"["python-runner.mjs"]
        "Runner" -- "init" --> "Pyodide"["Pyodide WASM Instance"]
        "Pyodide" -- "runPython()" --> "CPython"["CPython Interpreter"]
    end

    subgraph "Kernel Bridge"
        "Runner" -- "PythonVfsRpc" --> "SidecarKernel"["Sidecar Kernel RPC"]
        "SidecarKernel" -- "I/O" --> "VFS"["VirtualFileSystem"]
    end

    "CPython" -- "Syscalls" --> "Runner"
```
**Sources:** [crates/execution/src/python.rs:162-173](), [crates/execution/src/python.rs:74-102](), [crates/execution/assets/runners/python-runner.mjs:1-20]()

---

## POSIX & WASI Runtime

The POSIX runtime provides a WASI-based Unix userland. It is designed to support standard command-line utilities and shell environments within the AgentOS VM by mapping WASI host calls to the AgentOS kernel.

### WASI Implementation (`wasm-runner.mjs`)
AgentOS implements a custom WASI host environment in `wasm-runner.mjs`. This runner provides the necessary `WASI` class and maps standard WASI error codes (e.g., `WASI_ERRNO_ACCES`, `WASI_ERRNO_NOENT`) to the underlying filesystem and process results [crates/execution/assets/runners/wasm-runner.mjs:18-70]().

*   **File Descriptors**: The runtime manages a guest FD namespace, keeping it below the `LINUX_GUEST_FD_LIMIT` (1,048,576) to avoid collisions with internal pre-opens [crates/execution/assets/runners/wasm-runner.mjs:101-105]().
*   **Process Lifecycle**: Supports `posix_spawn` flags including `POSIX_SPAWN_SETSID` and `POSIX_SPAWN_SETPGROUP` [crates/execution/assets/runners/wasm-runner.mjs:115-133]().

### Shell & Command Resolution
When a command is executed, the sidecar resolves it based on the `GuestRuntimeKind` [crates/native-sidecar/src/execution/launch.rs:84-88]().
*   **JavaScript**: Uses `JAVASCRIPT_COMMAND` (node-like).
*   **Python**: Uses `PYTHON_COMMAND` (pyodide-like).
*   **WebAssembly**: Uses `WASM_COMMAND` (wasi-like).

### Entity Mapping: POSIX Runtime to Code
This diagram maps the logical POSIX components to their specific implementation entities within the sidecar and runners.

**POSIX Code Entity Map**
```mermaid
graph LR
    subgraph "Logic Space"
        "Userland"["Unix Userland"]
        "WASI_Host"["WASI Host Layer"]
        "Syscalls"["POSIX Syscalls"]
    end

    subgraph "Code Entity Space"
        "Userland" --- "WasmRunner"["wasm-runner.mjs"]
        "WASI_Host" --- "SidecarExecution"["crates/execution/src/lib.rs"]
        "Syscalls" --- "AcpProtocol"["agentos-sidecar-protocol"]
    end

    "WasmRunner" -- "maps" --> "WASI_ERRNO_SUCCESS"
    "WasmRunner" -- "invokes" --> "globalThis.__agentOSWasiModule"
```
**Sources:** [crates/execution/assets/runners/wasm-runner.mjs:11-16](), [crates/execution/assets/runners/wasm-runner.mjs:18-25](), [crates/native-sidecar/src/execution/launch.rs:84-92]()

---

## Runtime Comparison

| Feature | Python Runtime | WASI/POSIX Runtime |
| :--- | :--- | :--- |
| **Engine** | Pyodide (CPython WASM) | WASI (WebAssembly System Interface) |
| **Primary Runner** | `python-runner.mjs` | `wasm-runner.mjs` |
| **I/O Handling** | `PythonVfsRpcRequest` | WASI `fd_read` / `fd_write` |
| **Primary Use Case** | Data science, Python scripting | Shell utilities (ls, cat, grep), C/Rust WASM tools |
| **Sidecar Handler** | `PythonExecutionEngine` | `ResolvedChildProcessExecution` |

**Sources:** [crates/execution/src/python.rs:105-142](), [crates/execution/assets/runners/wasm-runner.mjs:1-11](), [crates/native-sidecar/src/execution/launch.rs:32-50]()

---

## E2E Integration & Testing
The runtimes are verified through extensive integration tests that simulate real-world workloads:
*   **NPM Lifecycle**: Verifies that `npm install` and `npm run` work by spawning Node.js processes through the kernel [packages/runtime-core/tests/integration/e2e-npm-install.nightly.test.ts:79-85]().
*   **Pipes**: Tests `echo | node -e` to ensure the `PipeManager` correctly handles stdin/stdout multiplexing across different runtime types [packages/runtime-core/tests/integration/e2e-npx-and-pipes.nightly.test.ts:58-68]().
*   **Python Pre-warming**: Validates that the `PythonExecutionEngine` correctly caches the Pyodide distribution and compile artifacts to reduce startup latency [crates/execution/tests/python.rs:72-81]().

**Sources:** [packages/runtime-core/tests/integration/e2e-npm-install.nightly.test.ts:79-85](), [packages/runtime-core/tests/integration/e2e-npx-and-pipes.nightly.test.ts:58-68](), [crates/execution/tests/python.rs:72-81]()

---

# Page: Playground

# Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/build-tools/scripts/browser-node-polyfills.test.mjs](packages/build-tools/scripts/browser-node-polyfills.test.mjs)
- [packages/build-tools/scripts/build-browser-node-polyfills.mjs](packages/build-tools/scripts/build-browser-node-polyfills.mjs)
- [packages/playground/agentos-worker.js](packages/playground/agentos-worker.js)
- [packages/runtime-browser/src/converged-fs-bridge.ts](packages/runtime-browser/src/converged-fs-bridge.ts)
- [packages/runtime-browser/src/generated/node-polyfills.ts](packages/runtime-browser/src/generated/node-polyfills.ts)
- [packages/runtime-browser/src/runtime.ts](packages/runtime-browser/src/runtime.ts)
- [packages/runtime-browser/src/wasi-polyfill.ts](packages/runtime-browser/src/wasi-polyfill.ts)
- [packages/runtime-browser/tests/runtime/converged-fs-bridge.test.ts](packages/runtime-browser/tests/runtime/converged-fs-bridge.test.ts)
- [packages/runtime-browser/tests/runtime/wasi-polyfill.test.ts](packages/runtime-browser/tests/runtime/wasi-polyfill.test.ts)

</details>



The AgentOS Playground is a browser-based execution environment and IDE for developing and testing agents. It provides a complete runtime harness that leverages Web Workers and the Virtual Filesystem (VFS) to simulate the AgentOS environment entirely within the client's browser.

## Architecture Overview

The playground architecture consists of a frontend harness that manages worker lifecycles, a specialized worker bundle containing the AgentOS core, and a vendor setup for code editing (Monaco).

### System Data Flow
The following diagram illustrates the flow from the user's code input in the browser to its execution within the isolated worker.

**Playground Execution Flow**
```mermaid
graph TD
    subgraph "MainThread[Main Thread (Frontend)]"
        A["Monaco Editor"] -- "Source Code" --> B["SecureExecBrowserHarness"]
        B -- "exec(runtimeId, code)" --> C["NodeRuntimeDriver"]
    end

    subgraph "WebWorker[Web Worker (agent-os-worker.js)]"
        C -- "postMessage(BrowserWorkerRequestMessage)" --> D["Worker Listener"]
        D -- "globalEval()" --> E["Isolated Runtime"]
        E -- "stdio / result" --> D
    end

    D -- "postMessage(BrowserWorkerOutboundMessage)" --> C
    C -- "onStdio / Promise.resolve" --> B
```
Sources: `[packages/playground/frontend/runtime-harness.ts:77-101]()`, `[packages/browser/src/worker.ts:44-50]()`

## Worker Bundle (`agent-os-worker.js`)

The core of the playground is the `agent-os-worker.js` bundle. This is a generated file that contains the browser-compatible AgentOS runtime, including `sucrase` for on-the-fly TypeScript transformation and the browser network adapters.

### Node.js Compatibility Polyfills
To support Node.js APIs in the browser worker, the playground uses a set of generated polyfills. These are built using `esbuild` and `node-stdlib-browser` to ensure compatibility with standard modules.

*   **Polyfill Generation**: The script `build-browser-node-polyfills.mjs` bundles modules like `assert`, `events`, `stream`, and `url` into string constants `[packages/build-tools/scripts/build-browser-node-polyfills.mjs:19-26]()`.
*   **WASI Support**: A specialized `BROWSER_WASI_POLYFILL_CODE` provides a `WASI` class that implements the Preview 1 interface, using a JS handle table instead of host OS file descriptors `[packages/runtime-browser/src/wasi-polyfill.ts:4-12]()`.
*   **Buffer and Path**: The bundle includes custom implementations for `Buffer` and `path` to support POSIX-style filesystem operations within the browser `[packages/runtime-browser/src/runtime.ts:2-12]()`.

### Converged Filesystem Bridge
The playground uses a converged bridge to translate filesystem operations between the guest environment and the worker.

*   **`convergedFilesystemRequestPayload`**: Translates `fs.*` calls (e.g., `fs.readFile`, `fs.mkdir`) into wire-protocol `guest_filesystem_call` requests `[packages/runtime-browser/src/converged-fs-bridge.ts:84-87]()`.
*   **`convergedFilesystemSyncResponse`**: Maps the result back into the format expected by the sync bridge, handling `Uint8Array` for binary reads and `VirtualStat` objects for metadata `[packages/runtime-browser/src/converged-fs-bridge.ts:201-204]()`.

Sources: `[packages/runtime-browser/src/runtime.ts:1-18]()`, `[packages/runtime-browser/src/converged-fs-bridge.ts:1-72]()`, `[packages/runtime-browser/src/wasi-polyfill.ts:1-26]()`

## Frontend Runtime Harness

The `SecureExecBrowserHarness` interface is the primary controller for managing virtual machines (VMs) in the browser. It is exposed to the window as `__secureExecBrowserHarness` `[packages/playground/frontend/runtime-harness.ts:77-107]()`.

### Implementation Details
*   **`createRuntime`**: Initializes a `NodeRuntimeDriver` using a `BrowserDriver`. It supports both in-memory and Origin Private File System (OPFS) storage `[packages/playground/frontend/runtime-harness.ts:161-193]()`.
*   **`exec`**: Submits code to a specific runtime. It handles stdio capturing by buffering events in a `HarnessRuntimeEntry` `[packages/playground/frontend/runtime-harness.ts:195-204]()`.
*   **`terminatePendingExec`**: A critical function for the playground IDE that allows stopping runaway code by disposing of the worker and its associated resources `[packages/playground/frontend/runtime-harness.ts:240-270]()`.

**Runtime Entity Association**
```mermaid
graph LR
    subgraph "HarnessEntities[Harness Entities]"
        H["SecureExecBrowserHarness"]
        RE["HarnessRuntimeEntry"]
    end

    subgraph "BrowserDriverEntities[Browser Driver Entities]"
        RD["NodeRuntimeDriver"]
        BD["BrowserDriver"]
        WSB["BrowserSyncBridge"]
    end

    H -- "manages" --> RE
    RE -- "wraps" --> RD
    RD -- "uses" --> BD
    BD -- "sync via" --> WSB
```
Sources: `[packages/playground/frontend/runtime-harness.ts:44-47]()`, `[packages/browser/src/worker.ts:28-43]()`

## Vendor Setup

The playground requires several heavy dependencies that are managed via a symlinking script (`setup-vendor.ts`) to avoid bundling them into the main application logic, allowing the dev server to serve them as static assets.

### Managed Vendor Assets
The `LINKS` constant defines the external dependencies mapped into the `vendor/` directory:
*   **Monaco Editor**: The core IDE component, sourced from `monaco-editor/min` `[packages/playground/scripts/setup-vendor.ts:14-14]()`.
*   **TypeScript**: The standalone `typescript.js` library used for frontend-side type checking and compilation hints `[packages/playground/scripts/setup-vendor.ts:15-18]()`.

The `ensureSymlink` and `removeStaleSymlinks` functions ensure that the `vendor/` directory stays in sync with the `node_modules` state without manual intervention during the build pipeline `[packages/playground/scripts/setup-vendor.ts:21-43]()`.

Sources: `[packages/playground/scripts/setup-vendor.ts:1-60]()`

---

# Page: Security Model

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

# Page: Permissions & Resource Limits

# Permissions & Resource Limits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/actor-uds-client/protocol/v1.bare](crates/actor-uds-client/protocol/v1.bare)
- [crates/actor-uds-client/src/lib.rs](crates/actor-uds-client/src/lib.rs)
- [crates/actor-uds-client/tests/client.rs](crates/actor-uds-client/tests/client.rs)
- [crates/agentos-sidecar/src/session_store/performance_tests.rs](crates/agentos-sidecar/src/session_store/performance_tests.rs)
- [crates/native-sidecar/src/state.rs](crates/native-sidecar/src/state.rs)
- [crates/native-sidecar/src/vm.rs](crates/native-sidecar/src/vm.rs)
- [crates/native-sidecar/src/vm_sqlite.rs](crates/native-sidecar/src/vm_sqlite.rs)
- [crates/native-sidecar/tests/chunked_actor_sqlite.rs](crates/native-sidecar/tests/chunked_actor_sqlite.rs)
- [crates/native-sidecar/tests/fixtures/limits-inventory.json](crates/native-sidecar/tests/fixtures/limits-inventory.json)
- [crates/vm-config/src/lib.rs](crates/vm-config/src/lib.rs)
- [docs-internal/networking-parity-spec.md](docs-internal/networking-parity-spec.md)
- [docs-internal/registry-parity-worklist.md](docs-internal/registry-parity-worklist.md)
- [packages/core/src/options-schema.ts](packages/core/src/options-schema.ts)
- [packages/core/tests/options-schema.test.ts](packages/core/tests/options-schema.test.ts)
- [toolchain/c/scripts/build-git-upstream.sh](toolchain/c/scripts/build-git-upstream.sh)
- [website/src/content/docs/docs/architecture/limits-and-observability.mdx](website/src/content/docs/docs/architecture/limits-and-observability.mdx)
- [website/src/content/docs/docs/architecture/processes.mdx](website/src/content/docs/docs/architecture/processes.mdx)
- [website/src/content/docs/docs/architecture/tls-ssl.mdx](website/src/content/docs/docs/architecture/tls-ssl.mdx)
- [website/src/content/docs/docs/resource-limits.mdx](website/src/content/docs/docs/resource-limits.mdx)

</details>



AgentOS employs a strict security model designed to isolate untrusted agent code and host-side tools. The system operates on a **deny-by-default** principle, where all kernel-level capabilities (filesystem, networking, process execution) are restricted unless explicitly granted via a `Permissions` policy.

## Permission Model

Permissions in AgentOS are hierarchical and governed by the `PermissionsPolicy` structure [crates/native-sidecar/src/state.rs:30](). This policy is defined in the `CreateVmConfig` [crates/vm-config/src/lib.rs:31]() and validated by the sidecar during VM configuration [crates/native-sidecar/src/vm.rs:22]().

### Kernel-Level Scopes
The security kernel enforces restrictions across several primary domains defined in the `permissionsSchema` [packages/core/src/options-schema.ts:100-109]():

| Scope | Description | Resource Type |
| :--- | :--- | :--- |
| `fs` | Filesystem access (read, write, stat) | Path-based rules [packages/core/src/options-schema.ts:61-67]() |
| `network` | Outbound network requests (fetch, sockets) | Pattern-based rules [packages/core/src/options-schema.ts:69-75]() |
| `childProcess` | Spawning sub-processes within the VM | Binary names/paths |
| `process` | Signals and process management | Process patterns |
| `env` | Access to environment variables | Variable name patterns |
| `binding` | Execution of host-side bindings | Collection/Binding identifiers |

### Policy Structure
Each scope can be defined as a simple string (`"allow"` or `"deny"`) or a complex rule object [packages/core/src/options-schema.ts:91-98](). Complex rules consist of:
1.  **Default**: The fallback action (`allow` or `deny`) if no rules match [packages/core/src/options-schema.ts:79]().
2.  **Rules**: An array of specific allow/deny entries containing:
    *   **Operations**: Specific actions (e.g., `read`, `write`) [packages/core/src/options-schema.ts:64]().
    *   **Patterns/Paths**: Glob-style strings for matching resources [packages/core/src/options-schema.ts:65,73]().

**Sources:** [packages/core/src/options-schema.ts:59-109](), [crates/vm-config/src/lib.rs:31](), [crates/native-sidecar/src/vm.rs:22]()

---

## AgentOS Resource Limits

AgentOS enforces physical and logical resource constraints via the `VmLimitsConfig` structure [crates/vm-config/src/lib.rs:34](). These limits prevent resource exhaustion attacks (DoS) and ensure predictable performance for host applications [website/src/content/docs/docs/architecture/limits-and-observability.mdx:9-13]().

### Resource Categories
The limits are divided into specialized sub-configs defined in `agentOsLimitsSchema` [packages/core/src/options-schema.ts:111-218]():

*   **`jsRuntime`**: Controls V8-specific constraints including `v8HeapLimitMb` (default 128MB) and `cpuTimeLimitMs` [packages/core/src/options-schema.ts:193-206]().
*   **`resources`**: General POSIX-style limits including `maxProcesses`, `maxOpenFds`, and `maxFilesystemBytes` [packages/core/src/options-schema.ts:113-135]().
*   **`wasm`**: Manages WASM execution, specifically `maxWasmFuel` (instruction counting) and linear memory bounds [packages/core/src/options-schema.ts:132-134]().
*   **`acp`**: Restricts the Agent Control Protocol overhead, such as `maxSessionsPerVm` and `maxPromptBytes` [packages/core/src/options-schema.ts:166-186]().

### Enforcement Mechanism
Limits are enforced by the **AgentOS Kernel** and **Sidecar**. When a limit is reached, the guest receives a standard POSIX error (e.g., `EMFILE` for descriptors, `ENOSPC` for filesystem) or the runtime terminates the execution with a specific error [website/src/content/docs/docs/resource-limits.mdx:56-63]().

**Sources:** [packages/core/src/options-schema.ts:111-218](), [website/src/content/docs/docs/resource-limits.mdx:7-55](), [website/src/content/docs/docs/architecture/limits-and-observability.mdx:20-25]()

---

## Security Implementation & Data Flow

Permissions and limits move from the TypeScript `AgentOsOptions` into the Rust-based `KernelVm`.

### Diagram: Permission & Limit Propagation
```mermaid
graph TD
    subgraph "Host (TypeScript)"
        A["agentOsOptionsSchema"] -- "validates" --> B["AgentOsOptions"]
        B -- "contains" --> C["Permissions"]
        B -- "contains" --> D["AgentOsLimits"]
    end

    subgraph "Sidecar (Rust)"
        E["CreateVmConfig"] -- "mirrors" --> B
        F["VmLimitsConfig"] -- "mirrors" --> D
        G["KernelVm::new"] -- "initializes with" --> H["ResourceLimits"]
        I["PermissionsPolicy"] -- "applied to" --> J["Kernel Processes"]
    end

    B -- "JSON-RPC: create_vm" --> E
    E -- "populates" --> I
    F -- "converts to" --> H
```
**Sources:** [packages/core/src/options-schema.ts:100-111](), [crates/vm-config/src/lib.rs:10-34](), [crates/native-sidecar/src/vm.rs:37-41]()

---

## SSRF Protection & Network Isolation

AgentOS provides built-in protection against Server-Side Request Forgery (SSRF). By default, guest code is blocked from accessing the host's loopback interface.

### Loopback Exemptions
Administrators can explicitly allow access to specific host ports using `loopbackExemptPorts` in the VM configuration [crates/vm-config/src/lib.rs:53](). This allows agents to connect to local databases or specific development servers while keeping the rest of the host network isolated.

### Flow: Host Binding & Permission Validation
The system validates that even raw RPC calls from the guest cannot bypass the permission layer.

```mermaid
graph TD
    subgraph "Guest VM"
        G1["guest_code"] -- "calls" --> G2["binding_invoke(weather:get)"]
    end

    subgraph "Sidecar Kernel"
        K1["check_permission"] -- "evaluates" --> K2["Permissions.binding"]
        K2 -- "Denied" --> K3["Return EACCES"]
        K2 -- "Allowed" --> K4["dispatch_to_host"]
    end

    subgraph "Host Client"
        H1["BindingRegistry"] -- "executes" --> H2["Host Function"]
    end

    G2 -- "RPC Request" --> K1
    K4 -- "SidecarResponse" --> H1
```
**Sources:** [packages/core/src/options-schema.ts:107](), [crates/vm-config/src/lib.rs:53](), [crates/native-sidecar/src/vm.rs:40]()

---

## Resource Budgeting & Backpressure

AgentOS uses a **chain of bounded queues** to prevent memory exhaustion in the sidecar.

*   **`VmPendingByteBudget`**: A VM-wide budget that tracks the total bytes currently held in delivery queues for a specific resource class [crates/native-sidecar/src/state.rs:151-155]().
*   **`try_reserve`**: Before buffering data (like `stdout` or `stdin`), the sidecar attempts to reserve space in the budget. If the budget is exhausted, it applies backpressure or returns an error [crates/native-sidecar/src/state.rs:166-187]().
*   **Observability**: Resource and queue gauges emit structured warnings when usage crosses a threshold (typically **≥80%**), allowing the host to react before a hard failure [website/src/content/docs/docs/architecture/limits-and-observability.mdx:35-38]().

**Sources:** [crates/native-sidecar/src/state.rs:151-193](), [website/src/content/docs/docs/architecture/limits-and-observability.mdx:43-55]()

---

# Page: Sandbox Integration

# Sandbox Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/tests/native_root_mount_e2e.rs](crates/client/tests/native_root_mount_e2e.rs)
- [crates/native-sidecar/src/plugins/js_bridge.rs](crates/native-sidecar/src/plugins/js_bridge.rs)
- [docker/build/linux-gnu.Dockerfile](docker/build/linux-gnu.Dockerfile)
- [docker/build/linux-gnu.Dockerfile.dockerignore](docker/build/linux-gnu.Dockerfile.dockerignore)
- [examples/sandbox/existing-client.ts](examples/sandbox/existing-client.ts)
- [packages/agentos/package.json](packages/agentos/package.json)
- [packages/agentos/tests/fixtures/actor-runtime-server.mjs](packages/agentos/tests/fixtures/actor-runtime-server.mjs)
- [packages/core/tests/agent-os-conformance.test.ts](packages/core/tests/agent-os-conformance.test.ts)
- [packages/core/tests/helpers/projected-agent-package.ts](packages/core/tests/helpers/projected-agent-package.ts)
- [packages/sidecar-binary/scripts/build.mjs](packages/sidecar-binary/scripts/build.mjs)
- [turbo.json](turbo.json)
- [website/public/docs/docs/core.md](website/public/docs/docs/core.md)
- [website/public/docs/docs/sandboxes.md](website/public/docs/docs/sandboxes.md)
- [website/src/content/docs/docs/authentication.mdx](website/src/content/docs/docs/authentication.mdx)
- [website/src/content/docs/docs/core.mdx](website/src/content/docs/docs/core.mdx)
- [website/src/content/docs/docs/sandboxes.mdx](website/src/content/docs/docs/sandboxes.mdx)
- [website/src/generated/routes.json](website/src/generated/routes.json)
- [website/src/pages/[...slug].astro](website/src/pages/[...slug].astro)

</details>



The Sandbox Integration in AgentOS provides a bridge between the lightweight, in-process virtual machine (VM) model and full Linux sandboxes. This is primarily facilitated through the `@rivet-dev/agentos-sandbox` package, which allows agents to interact with provider-agnostic environments (Docker, E2B, Daytona, etc.) while maintaining the AgentOS filesystem and toolkit abstractions.

## Overview

While the AgentOS core provides a high-performance V8-based runtime, certain tasks require a full Linux userland or specific OS-level dependencies (e.g., compiling native C++ code, running browsers via Playwright, or using npm packages with native extensions like `sharp`). The sandbox integration allows a hybrid pattern where the agent's "brain" and state management live in the AgentOS VM, but heavy execution is offloaded to a secure external sandbox [website/public/docs/docs/sandboxes.md:5-27]().

### Key Integration Mechanisms

| Mechanism | Description |
| :--- | :--- |
| **Filesystem Mount** | Projects the external sandbox filesystem into the AgentOS VM as a native directory (typically `/mnt/sandbox`) [website/public/docs/docs/sandboxes.md:33-36](). |
| **Bindings** | Exposes sandbox process management (run, stop, logs) as CLI commands inside the VM via the `agentos-sandbox` binding [website/public/docs/docs/sandboxes.md:37-39](). |
| **Sandbox Agent** | The underlying protocol and client library (`sandbox-agent`) that abstracts different providers like Docker, E2B, or Local execution [website/public/docs/docs/sandboxes.md:40-42](). |

Sources: [website/public/docs/docs/sandboxes.md:5-42](), [website/src/content/docs/docs/sandboxes.mdx:7-42]()

## Architectural Data Flow

The integration operates by wrapping a `SandboxAgent` client and exposing its capabilities through standard AgentOS interfaces.

### Sandbox-to-VM Mapping

This diagram illustrates how code entities in the `agentos-sandbox` package bridge the gap between external providers and the AgentOS guest environment.

```mermaid
graph TD
    subgraph "AgentOS VM (Guest Space)"
        [AgentOs.create] --> [VirtualFileSystem]
        [AgentOs.create] --> [ToolKit]
    end

    subgraph "Sandbox Integration (Bridge)"
        [createSandboxFs] -- "Mounts" --> [VirtualFileSystem]
        [createSandboxToolkit] -- "Provides Bindings" --> [ToolKit]
        [SandboxAgent] -- "Manages" --> [ProviderInstance]
    end

    subgraph "External Providers"
        [Docker]
        [E2B]
        [Daytona]
    end

    [createSandboxFs] --> [SandboxAgent]
    [createSandboxToolkit] --> [SandboxAgent]
    [SandboxAgent] -- "API Calls" --> [Docker]
    [SandboxAgent] -- "API Calls" --> [E2B]
```

Sources: [website/public/docs/docs/sandboxes.md:45-53](), [website/src/content/docs/docs/sandboxes.mdx:47-53](), [examples/sandbox/existing-client.ts:5-12]()

## Sandbox Filesystem (`createSandboxFs`)

The `createSandboxFs` function allows the AgentOS VM to treat the sandbox's internal storage as a mountable layer. This uses the `js_bridge` mount plugin pattern to proxy file operations from the agent to the external container.

*   **Implementation**: It leverages the `sandbox-agent` library to perform `stat`, `read`, and `write` operations.
*   **Mount Path**: Defaults to `/mnt/sandbox` but is configurable via `mountPath` [website/public/docs/docs/sandboxes.md:55-70]().
*   **Data Flow**: `Agent -> VM.fs -> VFS Mount (js_bridge) -> Sidecar -> SandboxAgent -> External Provider FS` [crates/native-sidecar/src/plugins/js_bridge.rs:73-143]().

Sources: [website/public/docs/docs/sandboxes.md:55-75](), [crates/native-sidecar/src/plugins/js_bridge.rs:8-68]()

## Sandbox Toolkit (`createSandboxToolkit`)

To allow the agent to execute commands inside the sandbox, AgentOS uses the `ToolKit` pattern. Instead of the agent running a local shell inside the VM, it calls the `agentos-sandbox` binding which executes the command inside the Linux container.

### Execution Sequence

This diagram shows the sequence of a tool call being routed to a Docker-backed sandbox.

```mermaid
sequenceDiagram
    participant A as Agent (VM)
    participant B as agentos-sandbox (Binding)
    participant S as SandboxAgent (Host)
    participant C as External Sandbox

    A->>B: exec("run-command", { command: "npm install" })
    B->>S: invoke("run-command")
    S->>C: Provider Exec (e.g. Docker API)
    C-->>S: Stdout/Stderr
    S-->>B: Exit Code + Output
    B-->>A: Process Result
```

Sources: [website/public/docs/docs/sandboxes.md:77-97](), [website/src/content/docs/docs/sandboxes.mdx:77-105]()

## Hybrid VM+Sandbox Pattern

The hybrid pattern is the recommended way to use sandboxes in AgentOS. In this model, the `AgentOs` instance handles the high-level logic, while the sandbox is treated as a specialized resource.

### Provider vs Client Lifecycle
*   **Provider Mode**: Pass a provider (e.g., `docker()`) to the `sandbox` config. AgentOS manages the lifecycle, starting a fresh sandbox on VM boot and destroying it on `vm.dispose()` [website/public/docs/docs/sandboxes.md:49-53]().
*   **Client Mode**: Pass an existing `SandboxAgent` instance. The caller maintains ownership unless `dispose: true` is specified [website/public/docs/docs/sandboxes.md:120-125](), [examples/sandbox/existing-client.ts:5-12]().

### Configuration Options
The `sandbox` configuration object supports several parameters to control the bridge:

| Option | Purpose |
| :--- | :--- |
| `mountPath` | Directory where the external FS appears inside the VM [website/public/docs/docs/sandboxes.md:60](). |
| `sandboxRoot` | Restricts the mount to a specific subdirectory in the sandbox [website/public/docs/docs/sandboxes.md:61](). |
| `readOnly` | Prevents the VM from modifying sandbox files [website/public/docs/docs/sandboxes.md:62](). |
| `timeoutMs` | Per-request timeout for filesystem calls [website/public/docs/docs/sandboxes.md:63](). |

Sources: [website/public/docs/docs/sandboxes.md:55-70](), [examples/sandbox/existing-client.ts:7-12]()

## Implementation Details

### The `js_bridge` Mount
The sandbox filesystem is implemented as a `js_bridge` mount in the Rust sidecar. This plugin allows the Rust-based VFS to make RPC calls back to the TypeScript host to fulfill filesystem requests [crates/native-sidecar/src/plugins/js_bridge.rs:31-69](). This is essential because the `SandboxAgent` client lives in the Node.js/TypeScript environment, while the VM's kernel logic lives in the Rust sidecar.

Sources: [crates/native-sidecar/src/plugins/js_bridge.rs:110-143](), [crates/client/tests/native_root_mount_e2e.rs:2-12]()

### Dependency Boundary
The sandbox integration is strictly separated from the core VM to prevent the core from having a hard dependency on Docker or specific cloud provider SDKs. Users import only the providers they need (e.g., `@rivet-dev/agentos-sandbox/e2b`) [website/public/docs/docs/sandboxes.md:107-113]().

Sources: [website/public/docs/docs/sandboxes.md:107-125](), [packages/agentos/package.json:66-74]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [crates/client/tests/session_e2e.rs](crates/client/tests/session_e2e.rs)
- [crates/client/tests/session_event_types.rs](crates/client/tests/session_event_types.rs)
- [examples/flue/README.md](examples/flue/README.md)
- [examples/flue/actors.ts](examples/flue/actors.ts)
- [examples/flue/agents/assistant.ts](examples/flue/agents/assistant.ts)
- [examples/flue/flue.config.ts](examples/flue/flue.config.ts)
- [examples/flue/tsconfig.json](examples/flue/tsconfig.json)
- [packages/agentos/tests/agent-os-conformance.e2e.test.ts](packages/agentos/tests/agent-os-conformance.e2e.test.ts)
- [packages/agentos/tests/helpers/actor-runtime.ts](packages/agentos/tests/helpers/actor-runtime.ts)
- [packages/core/tests/claude-session.nightly.test.ts](packages/core/tests/claude-session.nightly.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/helpers/rich-media.ts](packages/core/tests/helpers/rich-media.ts)
- [packages/core/tests/opencode-session.nightly.test.ts](packages/core/tests/opencode-session.nightly.test.ts)
- [packages/core/tests/pi-headless.test.ts](packages/core/tests/pi-headless.test.ts)
- [packages/flue/tests/actor-e2e.test.ts](packages/flue/tests/actor-e2e.test.ts)
- [software/codex/tests/package.test.mjs](software/codex/tests/package.test.mjs)
- [test-harness/src/agent-os-conformance-fixture.ts](test-harness/src/agent-os-conformance-fixture.ts)
- [test-harness/src/agent-os-conformance.ts](test-harness/src/agent-os-conformance.ts)

</details>



The AgentOS testing infrastructure ensures correctness across the Rust-to-TypeScript boundary, virtual filesystem (VFS) integrity, and agent session lifecycles. The strategy combines native Rust integration tests, TypeScript Vitest suites, and automated conformance suites that run against real actor runtimes.

## Test Strategy Overview

AgentOS employs a multi-layered testing approach to validate the interactions between the host, sidecar, and guest environments.

| Test Layer | Technology | Primary Focus |
| :--- | :--- | :--- |
| **Rust E2E** | `cargo test` | Sidecar binary, VFS mounts, ACP protocol, and process management. |
| **TypeScript Core** | `vitest` | VM lifecycle, ToolKit permissions, Cron management, and Adapter logic. |
| **Conformance** | `agent-os-conformance.ts` | Validating that different backends (Core vs. Actors) obey the same AgentOS API contract. |
| **LLM Simulation** | `llmock` | Validating agent prompt turns (Pi/Claude) without hitting live LLM APIs. |
| **Parity Tests** | `vitest` | Ensuring TypeScript and Rust clients behave identically for session history and events. |

### System Integration Map

The following diagram illustrates how testing entities bridge the gap between the Rust sidecar and the TypeScript client using symbols from the codebase.

```mermaid
graph TD
    subgraph "Test Runners"
        A["cargo test"]
        B["vitest"]
    end

    subgraph "Rust Entities (crates/client/tests)"
        A --> D["common::new_vm()"]
        D --> E["AgentOs (Rust Client)"]
        E --> F["agent-os-sidecar (Binary)"]
        A --> G["pi_session_e2e.rs"]
    end

    subgraph "TS Entities (packages/core/tests)"
        B --> H["AgentOs (TS Client)"]
        H --> F
        B --> I["pi-headless.test.ts"]
        I --> J["llmock-helper.js"]
    end

    subgraph "Conformance Entities (test-harness)"
        K["defineAgentOsConformanceSuite"] --> L["AgentOsConformanceBackend"]
        L --> M["actorHandle"]
    end

    F -- "ACP Protocol" --> E
    F -- "ACP Protocol" --> H
    J -- "Mock LLM" --> I
    G -- "Mock LLM" --> N["llmock-server.mjs"]
```
**Sources:** [crates/client/tests/common/mod.rs:83-100](), [packages/core/tests/pi-headless.test.ts:9-12](), [test-harness/src/agent-os-conformance.ts:181-183](), [crates/client/tests/pi_session_e2e.rs:82-91]()

---

## Rust End-to-End Tests

The Rust test suite, located in `crates/client/tests`, validates the "Lower Half" of the architecture. It ensures the `agent-os-sidecar` binary correctly implements the Virtual Filesystem (VFS), process spawning, and networking.

### Session and Protocol Validation
Rust tests like `session_e2e.rs` and `pi_session_e2e.rs` verify that the Rust `AgentOs` client can open sessions, handle prompt round-trips, and persist history to SQLite [crates/client/tests/session_e2e.rs:105-108](). These tests often build mock ACP adapters on the fly using Node.js to exercise the sidecar's session management without external dependencies [crates/client/tests/session_e2e.rs:25-74]().

### VFS and Process Tests
Integration tests verify that WASM commands (coreutils) can be mounted and executed within the guest environment, ensuring the `agent-os-sidecar` correctly routes syscalls [crates/client/tests/common/mod.rs:144-162]().

For details, see [Rust End-to-End Tests](#9.1).

**Sources:** [crates/client/tests/common/mod.rs:1-118](), [crates/client/tests/session_e2e.rs:1-9]()

---

## TypeScript & Registry Tests

The TypeScript test suite in `packages/core/tests` uses `vitest` to validate the high-level `AgentOs` class, session management, and built-in agent adapters like Pi and Claude.

### LLMock Integration
To test agents without live API costs, AgentOS uses `llmock`. In TypeScript, `llmock-helper.js` starts a mock server [packages/core/tests/pi-headless.test.ts:9-12](), while Rust tests spawn `llmock-server.mjs` as a child process [crates/client/tests/pi_session_e2e.rs:82-91](). This allows testing complex scenarios like rich media (PNG) preservation in agent prompts [packages/core/tests/pi-headless.test.ts:133-136]().

### Agent Conformance Suite
The `test-harness` package defines a comprehensive `AgentOsConformanceAction` list [test-harness/src/agent-os-conformance.ts:14-101](). This suite is used to verify that different AgentOS implementations (e.g., direct Core vs. Rivet Actors) behave identically for filesystem, process, and session operations [packages/agentos/tests/agent-os-conformance.e2e.test.ts:41-45]().

For details, see [TypeScript Tests & Registry Tests](#9.2).

**Sources:** [packages/core/tests/pi-headless.test.ts:1-22](), [test-harness/src/agent-os-conformance.ts:1-130](), [packages/agentos/tests/agent-os-conformance.e2e.test.ts:1-10]()

---

## Cross-Runtime Parity

A critical part of the infrastructure is ensuring that the Rust and TypeScript clients provide the same API and data shapes.

### Session Event Parity
Tests in `crates/client/tests/session_event_types.rs` assert that the Rust client produces the exact flat JSON shape expected by the TypeScript public API [crates/client/tests/session_event_types.rs:5-14](). This includes validating durability fields (`durable` vs `ephemeral`) and sequence numbers [crates/client/tests/session_event_types.rs:15-21]().

### Actor E2E Testing
The `agentos-apps` and `actor-runtime` helpers allow running the full TypeScript stack inside a simulated Rivet actor environment, verifying that the `actorHandle` correctly proxies AgentOS commands to the underlying VM [packages/agentos/tests/helpers/actor-runtime.ts:174-182]().

```mermaid
sequenceDiagram
    participant T as Test Runner (Vitest)
    participant H as actorHandle
    participant R as Actor Runtime (Node)
    participant S as agent-os-sidecar (Rust)

    T->>H: call("filesystem.writeFile", path, data)
    H->>R: RPC Request
    R->>S: ACP/VFS Request
    S-->>R: Success
    R-->>H: RPC Response
    H-->>T: Promise Resolved
```
**Sources:** [packages/agentos/tests/agent-os-conformance.e2e.test.ts:70-82](), [packages/agentos/tests/helpers/actor-runtime.ts:202-216]()

---

## Child Pages

* [Rust End-to-End Tests](#9.1) — Details on the native integration suite, sidecar pooling, and VFS validation.
* [TypeScript Tests & Registry Tests](#9.2) — Details on Vitest suites, the AgentOS conformance harness, and LLM mocking for Pi/Claude.

---

# Page: Rust End-to-End Tests

# Rust End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [crates/native-sidecar/tests/builtin_conformance.rs](crates/native-sidecar/tests/builtin_conformance.rs)
- [packages/build-tools/bridge-src/builtins/builtin-modules.ts](packages/build-tools/bridge-src/builtins/builtin-modules.ts)
- [packages/build-tools/bridge-src/builtins/events.ts](packages/build-tools/bridge-src/builtins/events.ts)
- [packages/build-tools/bridge-src/builtins/fetch.ts](packages/build-tools/bridge-src/builtins/fetch.ts)
- [packages/build-tools/bridge-src/builtins/process.ts](packages/build-tools/bridge-src/builtins/process.ts)
- [packages/build-tools/bridge-src/builtins/whatwg-url.ts](packages/build-tools/bridge-src/builtins/whatwg-url.ts)
- [packages/build-tools/bridge-src/polyfills/abort.ts](packages/build-tools/bridge-src/polyfills/abort.ts)
- [packages/build-tools/bridge-src/polyfills/blob-file.ts](packages/build-tools/bridge-src/polyfills/blob-file.ts)
- [packages/build-tools/bridge-src/polyfills/dom-events.ts](packages/build-tools/bridge-src/polyfills/dom-events.ts)
- [packages/build-tools/bridge-src/polyfills/text-encoding.ts](packages/build-tools/bridge-src/polyfills/text-encoding.ts)
- [packages/build-tools/bridge-src/polyfills/whatwg-url.ts](packages/build-tools/bridge-src/polyfills/whatwg-url.ts)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)

</details>



The Rust end-to-end (E2E) test suite provides integration-level validation of the AgentOS system by exercising the `agent-os-client` crate against a live `agent-os-sidecar` binary. These tests ensure that the Rust API parity with the TypeScript core is maintained and that the underlying Agent Control Protocol (ACP) and Virtual Filesystem (VFS) layers function correctly across process boundaries.

## Test Infrastructure & Scaffold

The E2E suite relies on a common scaffold to manage the lifecycle of the sidecar process and the creation of Virtual Machines (VMs).

### Sidecar Resolution
The suite locates the sidecar binary using the `AGENT_OS_SIDECAR_BIN` environment variable or defaults to the workspace build directory `target/debug/agent-os-sidecar` [crates/client/tests/common/mod.rs:16-31]().

### VM Factory Helpers
The `common` module provides several factory functions to instantiate `AgentOs` handles with specific configurations:
*   `new_vm()`: Creates a standard VM with default settings [crates/client/tests/common/mod.rs:62-64]().
*   `new_vm_with_commands()`: Mounts the `coreutils` WASM package, enabling shell commands like `ls`, `cat`, and `sh` inside the guest [crates/client/tests/common/mod.rs:174-190]().
*   `new_vm_with_sidecar_pool(pool)`: Configures the VM to use a shared sidecar pool for faster test execution [crates/client/tests/common/mod.rs:66-82]().

### Mock LLM Integration
For agent session tests, the suite uses a host-side mock LLM server (`llmock-server.mjs`) which implements a subset of the Anthropic API to provide deterministic responses to agent prompts [crates/client/tests/helpers/llmock-server.mjs:1-17]().

**System Integration Diagram**

Title: Rust E2E Test Data Flow
```mermaid
graph TD
    subgraph "Host (Test Runner)"
        [Rust_Test_Runner] --> |"spawn"| [agent-os-sidecar]
        [Rust_Test_Runner] --> |"spawn"| [llmock-server.mjs]
        [AgentOs_Client] --> |"JSON-RPC (ACP)"| [agent-os-sidecar]
    end

    subgraph "Sidecar Process"
        [agent-os-sidecar] --> |"V8 Isolate"| [ACP_Adapter]
        [ACP_Adapter] --> |"HTTP (Fetch)"| [llmock-server.mjs]
        [agent-os-sidecar] --> |"VFS"| [Overlay_FS]
    end

    subgraph "Guest (VM)"
        [Overlay_FS] --> [Guest_Files]
        [agent-os-sidecar] --> |"WASM"| [Wasm_Commands]
    end
```
Sources: [crates/client/tests/common/mod.rs:16-31](), [crates/client/tests/pi_session_e2e.rs:72-91](), [crates/client/tests/helpers/llmock-server.mjs:1-17]()

---

## Filesystem E2E (`fs_e2e.rs`)

The filesystem tests validate the `VirtualFileSystem` (VFS) surface. These operations bypass the V8 runtime and interact directly with the sidecar's kernel-level VFS [crates/client/tests/fs_e2e.rs:1-6]().

### Key Coverage Areas
*   **Round-trips**: Verifies that text and binary data (non-UTF-8 bytes) can be written and read back identically [crates/client/tests/fs_e2e.rs:40-59]().
*   **Batch Operations**: Tests `write_files`, ensuring it auto-creates parent directories and provides per-entry success/error reporting without rejecting the entire batch on a single failure [crates/client/tests/fs_e2e.rs:83-101]().
*   **Snapshots**: Validates that `snapshot_root_filesystem` captures the expected files and metadata in the `agent-os-filesystem-snapshot-v1` format [crates/client/tests/fs_e2e.rs:61-75]().
*   **Path Guards**: Asserts that the client enforces absolute paths via `ClientError::PathNotAbsolute` before sending requests to the sidecar [crates/client/tests/fs_e2e.rs:131-144]().

Sources: [crates/client/tests/fs_e2e.rs:1-147](), [crates/client/src/fs.rs:1-12]()

---

## Agent Session E2E (`pi_session_e2e.rs`, `session_e2e.rs`)

These tests verify the complete lifecycle of an Agent Control Protocol (ACP) session using the Pi agent.

### Session Lifecycle Flow
1.  **Creation**: `os.open_session(OpenSessionInput { agent: "pi", ... })` initializes the agent adapter in the sidecar [crates/client/tests/pi_session_e2e.rs:163-182]().
2.  **Configuration**: The test writes a `models.json` file to the guest's `/home/agentos/.pi/agent/` directory to point the agent at the local `llmock` server [crates/client/tests/pi_session_e2e.rs:185-195]().
3.  **Prompting**: `os.prompt(PromptInput { session_id, ... })` sends a message to the agent and awaits a result containing the accumulated text [crates/client/tests/pi_session_e2e.rs:200-205]().
4.  **Streaming**: Durable event streams are used to verify that message chunks and session updates are received in real-time [crates/client/src/session.rs:43-48]().

**Code Entity Association**

Title: ACP Session Entity Mapping
```mermaid
sequenceDiagram
    participant T as "Test (pi_session_e2e.rs)"
    participant C as "AgentOs (client/src/agent_os.rs)"
    participant S as "Sidecar (agent-os-sidecar)"
    
    T->>C: "open_session(OpenSessionInput)"
    C->>S: "AcpOpenSessionRequest"
    S-->>C: "AcpResponse (SessionInfo)"
    T->>C: "prompt(PromptInput)"
    C->>S: "AcpPromptRequest"
    S->>S: "V8: PiAdapter.prompt()"
    S-->>C: "AcpResponse (PromptResult)"
    C-->>T: "PromptResult"
```
Sources: [crates/client/src/session.rs:28-35](), [crates/client/tests/pi_session_e2e.rs:128-208]()

---

## Process & Shell E2E (`process_e2e.rs`, `shell_e2e.rs`, `exec_command_line_e2e.rs`)

These tests cover process execution and interactive shells within the VM.

### Command Execution Paths
The system distinguishes between direct execution and shell-wrapped execution [crates/client/tests/exec_command_line_e2e.rs:3-6]():
*   **Direct Path**: Simple commands (e.g., `echo hello`) are spawned directly to preserve exit codes [crates/client/tests/exec_command_line_e2e.rs:25-32]().
*   **Shell Path**: Commands containing shell syntax (e.g., `&&`, `>`) are executed via `sh -c` [crates/client/tests/exec_command_line_e2e.rs:43-54]().

### Interactive Shells
`open_shell` returns a `ShellHandle` with a synthetic ID (e.g., `shell-1`). The test suite validates that:
*   Standard input can be written to the shell [crates/client/src/shell.rs:96-101]().
*   Standard output and standard error are delivered on separate streams [crates/client/src/shell.rs:13-19]().
*   The shell correctly handles PTY dimensions if provided in `OpenShellOptions` [crates/client/src/shell.rs:54-62]().

Sources: [crates/client/tests/exec_command_line_e2e.rs:1-93](), [crates/client/src/shell.rs:1-80]()

---

## Specialized E2E Tests

### Mount E2E (`mount_e2e.rs`)
Validates that host directories can be mounted into the guest via `MountConfig::Native`. It confirms that a "marker" file created on the host is visible and readable at the guest mount point [crates/client/tests/mount_e2e.rs:11-30]().

### Cron Grammar E2E (`cron_grammar_e2e.rs`)
Verifies parity with the `croner` library used in the sidecar. It tests:
*   **5/6/7-field expressions**: Validates standard and extended cron formats [crates/client/tests/cron_grammar_e2e.rs:38-49]().
*   **Special Characters**: Tests `L` (last day), `W` (weekday), and `#` (nth weekday) [crates/client/tests/cron_grammar_e2e.rs:44-46]().
*   **One-shot**: Ensures future ISO-8601 timestamps are accepted while past ones return `ClientError::PastSchedule` [crates/client/tests/cron_grammar_e2e.rs:74-84]().

### Module Layout E2E (`module_layout_e2e.rs`)
A specialized test that does not run a VM. It inspects host filesystem structures generated by different package managers (pnpm, bun, yarn, npm). It validates that the sidecar's `symlinked_node_modules_hint` detector can correctly identify store signatures (e.g., `.pnpm/`) to handle symlink escapes in mounted project directories [crates/client/tests/module_layout_e2e.rs:1-15]().

### Built-in Conformance (`builtin_conformance.rs`)
This suite runs a probe script inside the sidecar's V8 environment to verify the presence and correctness of Node.js polyfills (e.g., `fs`, `crypto`, `events`, `buffer`) [crates/native-sidecar/tests/builtin_conformance.rs:62-77](). It compares the behavior of the sidecar's guest runtime against a standard host `node` process [crates/native-sidecar/tests/builtin_conformance.rs:81-120]().

Sources: [crates/client/tests/mount_e2e.rs:1-50](), [crates/client/tests/cron_grammar_e2e.rs:1-88](), [crates/client/tests/module_layout_e2e.rs:1-59](), [crates/native-sidecar/tests/builtin_conformance.rs:1-120]()

---

# Page: TypeScript Tests & Registry Tests

# TypeScript Tests & Registry Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentos-sidecar/src/AGENTOS_SYSTEM_PROMPT.md](crates/agentos-sidecar/src/AGENTOS_SYSTEM_PROMPT.md)
- [crates/client/tests/session_e2e.rs](crates/client/tests/session_e2e.rs)
- [crates/client/tests/session_event_types.rs](crates/client/tests/session_event_types.rs)
- [examples/flue/README.md](examples/flue/README.md)
- [examples/flue/actors.ts](examples/flue/actors.ts)
- [examples/flue/agents/assistant.ts](examples/flue/agents/assistant.ts)
- [examples/flue/flue.config.ts](examples/flue/flue.config.ts)
- [examples/flue/tsconfig.json](examples/flue/tsconfig.json)
- [packages/agentos/tests/agent-os-conformance.e2e.test.ts](packages/agentos/tests/agent-os-conformance.e2e.test.ts)
- [packages/agentos/tests/helpers/actor-runtime.ts](packages/agentos/tests/helpers/actor-runtime.ts)
- [packages/core/tests/agent-pkg-matrix.e2e.test.ts](packages/core/tests/agent-pkg-matrix.e2e.test.ts)
- [packages/core/tests/claude-session.nightly.test.ts](packages/core/tests/claude-session.nightly.test.ts)
- [packages/core/tests/fixtures/agent-matrix-cell.mjs](packages/core/tests/fixtures/agent-matrix-cell.mjs)
- [packages/core/tests/fixtures/shared-sidecar-clean-exit-script.mjs](packages/core/tests/fixtures/shared-sidecar-clean-exit-script.mjs)
- [packages/core/tests/helpers/rich-media.ts](packages/core/tests/helpers/rich-media.ts)
- [packages/core/tests/opencode-session.nightly.test.ts](packages/core/tests/opencode-session.nightly.test.ts)
- [packages/core/tests/os-instructions.test.ts](packages/core/tests/os-instructions.test.ts)
- [packages/core/tests/pi-headless.test.ts](packages/core/tests/pi-headless.test.ts)
- [packages/core/tests/shared-sidecar-clean-exit.test.ts](packages/core/tests/shared-sidecar-clean-exit.test.ts)
- [packages/core/tests/websocket-wss.test.ts](packages/core/tests/websocket-wss.test.ts)
- [packages/core/vitest.config.ts](packages/core/vitest.config.ts)
- [packages/flue/tests/actor-e2e.test.ts](packages/flue/tests/actor-e2e.test.ts)
- [packages/runtime-core/src/test-runtime.ts](packages/runtime-core/src/test-runtime.ts)
- [packages/runtime-core/tests/integration/bridge-child-process.nightly.test.ts](packages/runtime-core/tests/integration/bridge-child-process.nightly.test.ts)
- [packages/runtime-core/tests/integration/cross-runtime-pipes.nightly.test.ts](packages/runtime-core/tests/integration/cross-runtime-pipes.nightly.test.ts)
- [packages/runtime-core/tests/integration/dispose-behavior.test.ts](packages/runtime-core/tests/integration/dispose-behavior.test.ts)
- [packages/runtime-core/tests/integration/shim-streaming.test.ts](packages/runtime-core/tests/integration/shim-streaming.test.ts)
- [packages/runtime-core/tests/integration/wasi-spawn.nightly.test.ts](packages/runtime-core/tests/integration/wasi-spawn.nightly.test.ts)
- [software/codex/tests/package.test.mjs](software/codex/tests/package.test.mjs)
- [test-harness/src/agent-os-conformance-fixture.ts](test-harness/src/agent-os-conformance-fixture.ts)
- [test-harness/src/agent-os-conformance.ts](test-harness/src/agent-os-conformance.ts)

</details>



The AgentOS TypeScript test suite provides comprehensive coverage for the `packages/core` library, agent adapters, and the registry's kernel implementation. These tests ensure the security of the permission system, the integrity of multi-session isolation, the correctness of cron scheduling, and the end-to-end functionality of agent adapters like Pi and Claude.

## Core Vitest Suite (`packages/core/tests`)

The core test suite uses `vitest` to validate the `AgentOs` class and its interaction with the native sidecar.

### Toolkit Permissions & Security
The toolkit permission tests specifically target the threat model where an untrusted guest might attempt to forge RPC frames to bypass permission checks.

*   **`handleHostCallback` Dispatch**: Tests verify that even if a guest controls the `callback_key` and `input` in a raw `host_callback` sidecar request, the system correctly enforces `tool.invoke` permissions [packages/core/tests/toolkit-permissions.test.ts:10-16]().
*   **Command Branch Enforcement**: Forged CLI-style command frames (e.g., `agentos-<kit> <tool>`) are dispatched via `handleHostCommandCallback` and must honor the `toolPermissionMode` [packages/core/tests/toolkit-permissions.test.ts:70-74]().
*   **Duplicate Registration**: The system is tested to reject conflicting toolkit names during VM creation [packages/core/tests/toolkit-permissions.test.ts:153-159]().

### Session Isolation & ACP Security
These tests validate that multiple agent sessions within a single `AgentOs` instance remain isolated, preventing cross-tenant data leaks or permission hijacking.

| Test File | Security Vector | Implementation Detail |
| :--- | :--- | :--- |
| `session-id-collision.test.ts` | **Isolation** | Asserts that a second `createSession` returning a colliding ID does not orphan or overwrite the first session's event/permission handlers [packages/core/tests/session-id-collision.test.ts:10-26](). |
| `cross-session-event-isolation.test.ts` | **Routing** | Verifies that `AcpSessionEvent` envelopes routed via `_handleAcpExtEvent` are delivered strictly to the session named by `event.val.sessionId` [packages/core/tests/cross-session-event-isolation.test.ts:11-23](). |
| `cross-session-permission-reply.test.ts` | **Permissions** | Ensures that `respondPermission` for Session A does not satisfy a pending permission with the same ID in Session B [packages/core/tests/cross-session-permission-reply.test.ts:6-17](). |

**Sources:** [packages/core/tests/toolkit-permissions.test.ts:1-202](), [packages/core/tests/session-id-collision.test.ts:1-156](), [packages/core/tests/cross-session-permission-reply.test.ts:1-133](), [packages/core/tests/cross-session-event-isolation.test.ts:1-105]()

## Agent Integration Tests (LLMock)

AgentOS uses `llmock` to simulate LLM providers (Anthropic/OpenAI) for end-to-end testing of agent adapters like `pi`, `claude`, and `opencode`.

### Pi and Claude Adapters
The `pi-headless.test.ts` and `claude-session.nightly.test.ts` suites validate the full `Agent Control Protocol` (ACP) flow.

*   **Media Preservation**: Tests verify that exact PNG bytes are preserved through the prompt -> agent -> tool result cycle [packages/core/tests/pi-headless.test.ts:133-162]().
*   **Rich Media Tool Calls**: `requestContainsExactPngToolResult` checks that the captured LLM requests contain the correct base64 image data in tool results [packages/core/tests/helpers/rich-media.ts:33-43]().
*   **Shell Integration**: The Claude suite validates that the agent can run `PATH`-backed shell commands like `sh -lc` successfully inside the VM [packages/core/tests/claude-session.nightly.test.ts:168-191]().

### OpenCode Nightly Tests
The `opencode-session.nightly.test.ts` suite tests the `opencode` agent, which relies heavily on a projected shell environment.

*   **ACP Tracing**: The suite captures raw ACP traffic to a JSONL file via `process.env.AGENT_OS_ACP_TRACE_PATH` for debugging [packages/core/tests/opencode-session.nightly.test.ts:38-42]().
*   **WASM Command Candidates**: It dynamically locates built WASM commands (like `sh` and `bash`) in the toolchain target directory to project into the VM [packages/core/tests/opencode-session.nightly.test.ts:52-73]().

**Sources:** [packages/core/tests/pi-headless.test.ts:1-231](), [packages/core/tests/claude-session.nightly.test.ts:129-215](), [packages/core/tests/opencode-session.nightly.test.ts:1-36](), [packages/core/tests/helpers/rich-media.ts:1-50]()

## Conformance & Compatibility Suites

### AgentOS Conformance Suite
The `agent-os-conformance.ts` harness defines a standard suite of tests that any AgentOS backend (direct Core or Rivet Actor) must pass.

*   **Action Coverage**: It covers the entire `AGENT_OS_CONFORMANCE_ACTIONS` list, including `filesystem.*`, `process.*`, `javascript.*`, and `sessions.*` [test-harness/src/agent-os-conformance.ts:14-101]().
*   **Filesystem Semantics**: Validates that the backend preserves bytes, metadata, and directory semantics (e.g., `mkdir -p`, `stat.isDirectory`) [test-harness/src/agent-os-conformance.ts:195-237]().
*   **E2E Actor Conformance**: `agent-os-conformance.e2e.test.ts` runs this suite against a real Rivet actor runtime, spawning a local `agentos-sidecar` and verifying hook counts [packages/agentos/tests/agent-os-conformance.e2e.test.ts:41-109]().

### Rust Session E2E
The `crates/client/tests/session_e2e.rs` suite validates that the Rust `AgentOs` client correctly interacts with the native sidecar for durable sessions.

*   **Mock ACP Adapter**: It builds a tiny Node.js-based ACP adapter on the fly to test session initialization and prompting without external dependencies [crates/client/tests/session_e2e.rs:25-74]().
*   **Durable History**: Asserts that SQLite-backed session history and rich media blocks (images, audio, resources) are correctly serialized and persisted [crates/client/tests/session_e2e.rs:106-184]().
*   **JSON Shape Parity**: `session_event_types.rs` ensures that the Rust `SessionStreamEntry` matches the flat public JSON shape used by the TypeScript SDK [crates/client/tests/session_event_types.rs:5-85]().

**Sources:** [test-harness/src/agent-os-conformance.ts:1-255](), [packages/agentos/tests/agent-os-conformance.e2e.test.ts:1-109](), [crates/client/tests/session_e2e.rs:1-184](), [crates/client/tests/session_event_types.rs:1-95]()

## Registry & Runtime Integration

The `packages/runtime-core` and `software/codex` tests focus on the bridge between the V8 runtime and the POSIX/WASM userland.

### Codex WASI & ACP
The `software/codex/tests/package.test.mjs` suite validates the Codex agent package, which is a specialized WASI binary.

*   **WASI Libc Linking**: Verifies that the Codex build process correctly links against the `AGENTOS_WASI_LIBDIR/libc.a` for AgentOS compatibility [software/codex/tests/package.test.mjs:89-107]().
*   **ACP Adapter Restart**: Tests the `withAdapter` helper to ensure a session can be resumed even after the adapter process restarts, maintaining `codexHome` state [software/codex/tests/package.test.mjs:236-245]().

### Test Runtime Infrastructure
The `test-runtime.ts` file provides a shared infrastructure for creating VMs in a test environment, including sidecar binary resolution.

*   **Sidecar Build**: If `ensuredSidecarBinary` is not set, it triggers a `cargo build` of the `agentos-sidecar` from the monorepo root [packages/runtime-core/src/test-runtime.ts:84-108]().
*   **VFS Mocking**: Defines `VirtualFileSystem` and `VirtualStat` interfaces to allow tests to interact with the guest filesystem across different drivers [packages/runtime-core/src/test-runtime.ts:155-184]().

Title: Test Data Flow: LLMock to Sidecar
```mermaid
graph TD
    subgraph "Test Suite (Vitest)"
        A["AgentOs.prompt()"] --> B["Sidecar RPC Client"]
    end

    subgraph "Native Sidecar"
        B --> C["ACP Extension"]
        C --> D["Agent Adapter (Node/WASM)"]
    end

    subgraph "External Mocks"
        D -- "HTTP Request" --> E["LLMock Server"]
        E -- "Tool Call Response" --> D
    end

    subgraph "VM Userland"
        D -- "Execute Tool" --> F["VFS / Shell"]
        F -- "Result" --> D
    end
```
**Sources:** [packages/core/tests/pi-headless.test.ts:173-194](), [packages/core/tests/helpers/llmock-helper.ts:10-12](), [packages/runtime-core/src/kernel-proxy.ts:19-26]()

Title: Conformance Suite Entity Mapping
| Code Entity | System Role | Test Context |
| :--- | :--- | :--- |
| `AgentOsConformanceBackend` | Abstract interface for VM operations | Implemented by `ActorRuntime` for E2E tests [test-harness/src/agent-os-conformance.ts:120-130](). |
| `CONFORMANCE_ACP_ADAPTER` | Deterministic ACP peer | Used to test notification and permission callbacks [test-harness/src/agent-os-conformance-fixture.ts:6-145](). |
| `startActorRuntime` | Rivet Actor lifecycle manager | Spawns Rivet engine and sidecar for actor conformance [packages/agentos/tests/helpers/actor-runtime.ts:174-225](). |
| `SessionStreamEntry` | ACP event envelope | Validated for flat JSON shape in Rust tests [crates/client/tests/session_event_types.rs:88-95](). |

**Sources:** [test-harness/src/agent-os-conformance.ts:120-130](), [test-harness/src/agent-os-conformance-fixture.ts:6-145](), [packages/agentos/tests/helpers/actor-runtime.ts:174-225](), [crates/client/tests/session_event_types.rs:88-95]()

---

# Page: Build, CI/CD & Publishing

# Build, CI/CD & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [docker/build/darwin.Dockerfile](docker/build/darwin.Dockerfile)
- [examples/vercel-eve/package.json](examples/vercel-eve/package.json)
- [package.json](package.json)
- [packages/agentos/src/inspector-tabs/lib/rivet.tsx](packages/agentos/src/inspector-tabs/lib/rivet.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/publish/src/lib/version.test.ts](scripts/publish/src/lib/version.test.ts)
- [scripts/publish/src/lib/version.ts](scripts/publish/src/lib/version.ts)
- [software/curl/native/c/overlay/lib/curl_setup.h](software/curl/native/c/overlay/lib/curl_setup.h)
- [software/curl/native/c/overlay/lib/vtls/vtls.c](software/curl/native/c/overlay/lib/vtls/vtls.c)
- [software/git/agentos-package.json](software/git/agentos-package.json)
- [software/wget/native/c/overlay/src/wasi_ssl.c](software/wget/native/c/overlay/src/wasi_ssl.c)
- [toolchain/Makefile](toolchain/Makefile)
- [toolchain/c/Makefile](toolchain/c/Makefile)
- [toolchain/c/scripts/build-curl-upstream.sh](toolchain/c/scripts/build-curl-upstream.sh)
- [toolchain/c/scripts/build-wget-upstream.sh](toolchain/c/scripts/build-wget-upstream.sh)

</details>



This section provides a high-level overview of the AgentOS build pipeline, the automated quality gates enforced by Continuous Integration (CI), and the orchestrated release process. The codebase utilizes a unified strategy for both Rust and TypeScript components, ensuring that sidecar binaries, WASM commands, and client libraries remain in sync across platforms.

## Build Pipeline & Task Runner

The AgentOS repository uses a combination of `turbo` for TypeScript monorepo orchestration and `make` for toolchain-level WASM compilation. The build process is divided into native sidecar compilation (Rust), userland command compilation (C/Rust to WASM), and package bundling (TypeScript).

The `pnpm-workspace.yaml` defines the monorepo structure, covering `packages/`, `software/`, and `examples/` [[pnpm-workspace.yaml:1-32]](). The build pipeline utilizes `turbo build` to manage dependencies between packages like `@rivet-dev/agentos-core` and the `@agentos-software/*` registry [[package.json:10-11]]().

### Build Entity Relationship

The following diagram illustrates how the build tools interact with the various code entities to produce the final artifacts, specifically bridging the host-side build process to the resulting VM components.

**Build Artifact Flow**
```mermaid
graph TD
    subgraph "Source Space"
        ["pnpm-workspace.yaml"]
        ["Cargo.toml"]
        ["toolchain/Makefile"]
    end

    subgraph "Process Space"
        ["turbo build"] --> ["@rivet-dev/agentos-core"]
        ["cargo build"] --> ["agentos-sidecar"]
        ["make -C toolchain"] --> ["WASM Commands"]
    end

    subgraph "Artifact Space"
        ["packages/core/dist"]
        ["target/release/agentos-sidecar"]
        ["packages/runtime-core/commands/*.wasm"]
    end

    ["turbo build"] --> ["packages/core/dist"]
    ["cargo build"] --> ["target/release/agentos-sidecar"]
    ["make -C toolchain"] --> ["packages/runtime-core/commands/*.wasm"]
```
Sources: [pnpm-workspace.yaml:1-25](), [package.json:10-11](), [toolchain/Makefile:72-74](), [.github/workflows/ci.yml:160-161]()

## CI Pipeline & Boundary Checks

The CI suite, defined in `.github/workflows/ci.yml`, enforces strict boundaries between subsystems. Because AgentOS relies on a "deny-by-default" security model and maintains complex cross-language compatibility, the build process includes several custom validation scripts.

Key CI responsibilities include:
*   **WASM Toolchain Validation**: Building a subset of core commands (coreutils) to verify the WASI toolchain and `wasi-libc` patches [[.github/workflows/ci.yml:104-131]](), [[toolchain/Makefile:77-84]]().
*   **Protocol Compatibility**: Running `check-agentos-client-protocol-compat.mjs` to ensure the Rust sidecar and TypeScript core agree on JSON-RPC schemas [[.github/workflows/ci.yml:71-72]]().
*   **Package Metadata**: Validating Rust package metadata and repository layout consistency [[.github/workflows/ci.yml:69-76]]().
*   **Cross-Platform Builds**: Using Docker-based cross-compilation for `linux-gnu` and `darwin` targets (x64 and arm64) [[.github/workflows/publish.yaml:104-158]](), [[docker/build/darwin.Dockerfile:10-14]]().

For a deep dive into the specific validation logic and linting rules, see **[CI Pipeline & Boundary Checks](#10.1)**.

Sources: [.github/workflows/ci.yml:1-131](), [package.json:16-19](), [toolchain/Makefile:77-85]()

## Release & Publishing

The release process is handled by a unified GitHub Action (`publish.yaml`) that coordinates the versioning of dozens of workspace packages.

*   **Version Management**: The `scripts/publish` package contains logic to rewrite `package.json` versions and resolve `workspace:*` protocols to literal versions during release [[scripts/publish/src/lib/version.ts:152-171]]().
*   **Artifact Mirroring**: Sidecar binaries are built for multiple platforms and uploaded to Cloudflare R2 for distribution [[.github/workflows/publish.yaml:21-23]]().
*   **Software Registry**: Software packages in `software/*` are versioned and published to npm, often requiring their WASM binaries to be pre-staged by the toolchain [[scripts/publish/src/lib/version.ts:128-150]](), [[.github/workflows/publish.yaml:53-80]]().

### Release Coordination

The following diagram maps the release triggers to the code entities responsible for versioning and distribution.

**Release Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language / UI"
        "workflow_dispatch (version)"
        "latest tag (boolean)"
    end

    subgraph "Code Entity Space"
        ["scripts/publish/src/ci/bin.ts"]
        ["scripts/publish/src/lib/version.ts"]
        ["publish.yaml"]
    end

    "workflow_dispatch (version)" --> ["publish.yaml"]
    ["publish.yaml"] -- "context-output" --> ["scripts/publish/src/ci/bin.ts"]
    ["scripts/publish/src/ci/bin.ts"] -- "bump-versions" --> ["scripts/publish/src/lib/version.ts"]
    ["scripts/publish/src/lib/version.ts"] -- "updates" --> ["package.json"]
```
Sources: [.github/workflows/publish.yaml:1-52](), [scripts/publish/src/lib/version.ts:1-18]()

For details on version resolution, R2 artifact mirroring, and the branch strategy, see **[Release & Publishing](#10.2)**.

Sources: [.github/workflows/publish.yaml:1-100](), [scripts/publish/src/lib/version.ts:152-185]()

---

# Page: CI Pipeline & Boundary Checks

# CI Pipeline & Boundary Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-nightly.yml](.github/workflows/ci-nightly.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.gitignore](.gitignore)
- [docker/build/darwin.Dockerfile](docker/build/darwin.Dockerfile)
- [docs/node-compatibility-status.md](docs/node-compatibility-status.md)
- [packages/core/tests/native-sidecar-process.nightly.test.ts](packages/core/tests/native-sidecar-process.nightly.test.ts)
- [packages/core/tests/vim-interactive.nightly.test.ts](packages/core/tests/vim-interactive.nightly.test.ts)
- [packages/runtime-core/package.json](packages/runtime-core/package.json)
- [packages/runtime-core/tests/integration/e2e-project-matrix.nightly.test.ts](packages/runtime-core/tests/integration/e2e-project-matrix.nightly.test.ts)
- [scripts/check-layout.mjs](scripts/check-layout.mjs)
- [scripts/check-layout.test.mjs](scripts/check-layout.test.mjs)
- [scripts/ci/agentos-gettid-shim.c](scripts/ci/agentos-gettid-shim.c)
- [scripts/ci/check-linux-glibc-floor.sh](scripts/ci/check-linux-glibc-floor.sh)
- [scripts/ci/deno-memfd-create-shim.c](scripts/ci/deno-memfd-create-shim.c)
- [scripts/ci/setup-linux-gnu-sysroot.sh](scripts/ci/setup-linux-gnu-sysroot.sh)
- [scripts/ci/smoke-linux-artifacts.sh](scripts/ci/smoke-linux-artifacts.sh)
- [scripts/publish/src/lib/version.test.ts](scripts/publish/src/lib/version.test.ts)
- [scripts/publish/src/lib/version.ts](scripts/publish/src/lib/version.ts)
- [scripts/verify-fixed-versions.mjs](scripts/verify-fixed-versions.mjs)
- [scripts/verify-fixed-versions.test.mjs](scripts/verify-fixed-versions.test.mjs)
- [toolchain/Makefile](toolchain/Makefile)

</details>



The AgentOS CI pipeline and boundary check infrastructure ensure the integrity of the monorepo's architectural constraints, verify cross-language protocol compatibility, and maintain a strict release standard through GitHub Actions, the `justfile` task runner, and automated metadata validation.

## GitHub Actions Workflows

AgentOS employs three primary CI workflows to manage the lifecycle of the codebase from pull requests to production releases.

### CI Workflow (`ci.yml`)
The primary validation entry point is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-7](). It orchestrates a multi-stage pipeline involving Node.js, Rust, and custom validation scripts.

*   **Setup**: Installs `pnpm`, Node 24, and the stable Rust toolchain [.github/workflows/ci.yml:24-33]().
*   **Build**: Uses Turbo to build packages while explicitly excluding browser-based runtimes and specific heavy software like `codex` [.github/workflows/ci.yml:45-62]().
*   **Boundary & Metadata Checks**: Executes a suite of scripts to enforce architectural invariants, including `check-rust-package-metadata.mjs`, `check-layout.mjs`, and `verify-fixed-versions.mjs` [.github/workflows/ci.yml:69-78]().
*   **Rust CI**: Builds the sidecar binaries and runs integration tests for `agentos-protocol`, `agentos-sidecar`, and `agentos-client` [.github/workflows/ci.yml:160-177]().

### Nightly Validation (`ci-nightly.yml`)
The nightly workflow handles resource-intensive validation that is too slow for standard PR cycles [.github/workflows/ci-nightly.yml:1-6]().
*   **Ecosystem Matrix**: Runs the full Node.js ecosystem parity matrix through the kernel [.github/workflows/ci-nightly.yml:68-77]().
*   **Soak Testing**: Executes long-running protocol and memory accounting soak tests to detect drift [.github/workflows/ci-nightly.yml:79-82]().
*   **Benchmarking**: Runs performance benchmarks comparing the native sidecar against the `agentos-native-baseline` [.github/workflows/ci-nightly.yml:86-90]().

### Publish Workflow (`publish.yaml`)
Triggered manually via `workflow_dispatch`, this workflow handles the cross-compilation of native artifacts for multiple platforms [.github/workflows/publish.yaml:1-23]().
*   **Native Binaries**: Builds `agentos-sidecar` for `linux-x64-gnu`, `linux-arm64-gnu`, `darwin-x64`, and `darwin-arm64` [.github/workflows/publish.yaml:104-191]().
*   **WASM Commands**: Compiles the core Rust-based WASI commands via `make -C toolchain commands` [.github/workflows/publish.yaml:72-74]().

**Sources:** [.github/workflows/ci.yml:1-177](), [.github/workflows/ci-nightly.yml:1-90](), [.github/workflows/publish.yaml:1-191]().

## Architectural Boundary Checks

A significant portion of the CI pipeline is dedicated to automated boundary enforcement to prevent "leakage" between layers.

### Fixed Version Enforcement
The script `scripts/verify-fixed-versions.mjs` ensures that AgentOS-owned packages in the committed tree remain pinned to `0.0.1` [scripts/verify-fixed-versions.mjs:1-10](). This prevents accidental commits of transient versions generated during release cycles.
*   **Package JSON**: Scans `packages/`, `examples/`, and `website/` for `package.json` files and verifies the `version` field [scripts/verify-fixed-versions.mjs:145-160]().
*   **Cargo Workspace**: Checks the `[workspace.package]` version in the root `Cargo.toml` [scripts/verify-fixed-versions.mjs:87-108]().
*   **Internal Crate Deps**: Validates that internal crate requirements in `[workspace.dependencies]` match the workspace version [scripts/verify-fixed-versions.mjs:114-134]().

### Layout & Protocol Compatibility
*   **Layout Check**: `scripts/check-layout.mjs` enforces the physical directory structure and naming conventions across the monorepo [.github/workflows/ci.yml:75-76]().
*   **Protocol Compat**: `scripts/check-agentos-client-protocol-compat.mjs` verifies that the TypeScript client's wire format remains compatible with the Rust sidecar's expectations [.github/workflows/ci.yml:71-72]().
*   **Rust Metadata**: `scripts/check-rust-package-metadata.mjs` ensures all crates have required fields (authors, license, repository) for publishing [.github/workflows/ci.yml:69-70]().

**Sources:** [scripts/verify-fixed-versions.mjs:1-188](), [.github/workflows/ci.yml:69-78]().

## Build Toolchain & Task Runner

The project uses a combination of `Makefile` targets and `pnpm` scripts to manage the complex build requirements of WASM and native artifacts.

### WASM Command Pipeline
The `toolchain/Makefile` manages the compilation of Rust and C source code into WASI-compliant binaries.
*   **Standard Library Patches**: Applies custom patches to `wasi-libc` to support AgentOS-specific requirements [toolchain/Makefile:138-148]().
*   **Command Set**: Distinguishes between `pr-commands` (fast coreutils set) and the full `commands` set for releases [toolchain/Makefile:72-85]().
*   **Codex Build**: Handles the reproducible build of the `codex-exec` agent engine from a pinned git reference [toolchain/Makefile:86-116]().

### Publish Logic
The `scripts/publish` package contains the logic for rewriting manifests during a release.
*   **Manifest Bumping**: `bumpPackageJsons` rewrites `version` fields and injects `optionalDependencies` for platform-specific native binaries [scripts/publish/src/lib/version.ts:152-183]().
*   **PNPM Catalog**: A lightweight parser `readPnpmCatalog` resolves `catalog:` workspace protocols into literal versions for NPM publishing [scripts/publish/src/lib/version.ts:49-83]().

**Sources:** [toolchain/Makefile:1-160](), [scripts/publish/src/lib/version.ts:1-183]().

## CI Implementation Diagrams

### Boundary Enforcement Mapping
Mapping "Natural Language Space" to "Code Entity Space" for boundary and version checks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Keep committed version at 0.0.1'"]
        B["'Ensure Rust crates are publishable'"]
        C["'Maintain directory structure'"]
    end

    subgraph "Code Entity Space (Scripts)"
        A1["verify-fixed-versions.mjs"]
        B1["check-rust-package-metadata.mjs"]
        C1["check-layout.mjs"]
    end

    subgraph "Code Entity Space (Protected Targets)"
        T1["Cargo.toml [workspace.package]"]
        T2["packages/*/package.json"]
        T3["crates/*/Cargo.toml"]
        T4["software/ directory structure"]
    end

    A --> A1
    B --> B1
    C --> C1

    A1 -- "Validates" --> T1
    A1 -- "Validates" --> T2
    B1 -- "Checks fields in" --> T3
    C1 -- "Enforces paths in" --> T4
```

**Sources:** [scripts/verify-fixed-versions.mjs:1-10](), [.github/workflows/ci.yml:69-78]().

### CI Pipeline Execution Flow
Visualizing the sequence of operations in the standard CI workflow.

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Turbo as Turbo Build
    participant Scripts as Node Scripts
    participant Cargo as Cargo (Rust)
    participant Make as Makefile (WASM)

    GHA->>GHA: Setup Node 24 & Rust Stable
    GHA->>Turbo: turbo build (filtered)
    Note over Turbo: Excludes browser & heavy software
    GHA->>Scripts: verify-fixed-versions.mjs
    GHA->>Scripts: check-rust-package-metadata.mjs
    GHA->>Make: make -C toolchain pr-commands
    Note over Make: Builds coreutils for WASI
    GHA->>Cargo: cargo build -p agentos-sidecar
    GHA->>Cargo: cargo test (agentos-protocol, agentos-client)
    GHA->>Scripts: pnpm lint (Biome)
```

**Sources:** [.github/workflows/ci.yml:1-177](), [toolchain/Makefile:77-85]().

## Node.js Compatibility Status

The project maintains a comprehensive record of runtime compatibility in `docs/node-compatibility-status.md` [docs/node-compatibility-status.md:1-7](). This document tracks the status of various surfaces:
*   **Ecosystem Catalog**: 87/92 fixtures passing, including `express`, `nextjs`, and `vitest` [docs/node-compatibility-status.md:37, 54-100]().
*   **NPM Workflows**: 27/27 passed, covering `npm install`, `npx`, and `concurrently` [docs/node-compatibility-status.md:38]().
*   **Native Multi-VM Soak**: Currently marked as `open` due to import-cache materialization limits [docs/node-compatibility-status.md:42]().

**Sources:** [docs/node-compatibility-status.md:1-100]().

---

# Page: Release & Publishing

# Release & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [docker/build/darwin.Dockerfile](docker/build/darwin.Dockerfile)
- [packages/sidecar-binary/npm/linux-arm64-gnu/package.json](packages/sidecar-binary/npm/linux-arm64-gnu/package.json)
- [packages/sidecar-binary/npm/linux-x64-gnu/package.json](packages/sidecar-binary/npm/linux-x64-gnu/package.json)
- [packages/sidecar-binary/package.json](packages/sidecar-binary/package.json)
- [scripts/publish/package.json](scripts/publish/package.json)
- [scripts/publish/src/ci/bin.ts](scripts/publish/src/ci/bin.ts)
- [scripts/publish/src/lib/context.ts](scripts/publish/src/lib/context.ts)
- [scripts/publish/src/lib/git.ts](scripts/publish/src/lib/git.ts)
- [scripts/publish/src/lib/logger.ts](scripts/publish/src/lib/logger.ts)
- [scripts/publish/src/lib/version.test.ts](scripts/publish/src/lib/version.test.ts)
- [scripts/publish/src/lib/version.ts](scripts/publish/src/lib/version.ts)
- [scripts/publish/src/local/cut-release.ts](scripts/publish/src/local/cut-release.ts)
- [toolchain/Makefile](toolchain/Makefile)

</details>



The AgentOS release and publishing pipeline is a unified system designed to handle both production releases (to npm and crates.io) and branch-based preview publishes. The flow is driven by a combination of local orchestration scripts and a central GitHub Actions workflow.

### Release Strategy Overview

AgentOS uses a two-tier publishing strategy:

1.  **Release Mode**: A versioned cut that publishes to npm and crates.io, creates a GitHub release with binaries, and tags the commit with `v<version>`. This is triggered by humans using the local `cut-release.ts` script [[scripts/publish/src/local/cut-release.ts:66-91](), [.claude/skills/skills/release/SKILL.md:19-25]()].
2.  **Preview Publish**: A branch snapshot published to npm only under a branch-named `dist-tag`. It uses fast debug builds and does not create git tags or crates.io releases [[.github/workflows/publish.yaml:6-9](), [.github/workflows/publish.yaml:128-132]()].

### Publish Context & Resolution

The `PublishContext` is the single source of truth for a publishing run. It is resolved at the start of the CI workflow by the `context-output` command and passed to all subsequent steps to ensure consistency [[.github/workflows/publish.yaml:29-51]()].

| Field | Type | Description |
| :--- | :--- | :--- |
| `trigger` | `branch` \| `release` | Determines the flow logic (e.g., debug vs release builds) |
| `version` | `string` | The semver string (e.g., `0.2.0` or `0.0.0-branch.sha`) |
| `npm_tag` | `string` | The npm dist-tag (e.g., `latest`, `rc`, or branch name) |
| `sha` | `string` | 7-character short commit SHA |
| `latest` | `boolean` | Whether to tag as `@latest` in npm (release only) |

**Sources:** [.github/workflows/publish.yaml:32-37](), [scripts/publish/src/local/cut-release.ts:85-97]()

### Release Lifecycle Diagram

This diagram illustrates the flow from a local developer command to the final distribution of artifacts.

**Figure 1: Release & Publishing Data Flow**
```mermaid
graph TD
    subgraph "Local Space (Developer Machine)"
        A["just release"] --> B["cut-release.ts"]
        B -- "validateClean()" --> B1["Check Git Tree"]
        B -- "resolveVersion()" --> B2["Calculate Semver"]
        B -- "Fail-fast" --> B3["pnpm build & check-types"]
        B -- "gh workflow run" --> C["Trigger CI"]
    end

    subgraph "CI Space (GitHub Actions)"
        C --> D[".github/workflows/publish.yaml"]
        D --> E["Resolve PublishContext"]
        E --> F1["wasm-commands (toolchain/Makefile)"]
        E --> F2["build-sidecar (Docker Cross-build)"]
        F1 & F2 --> G["publish-npm (bumpPackageJsons)"]
        G --> H["publish-crates (Release Only)"]
        H --> I["release-tail (Tag, R2, GH Release)"]
    end

    subgraph "Distribution Space"
        G --> J["npm registry"]
        H --> K["crates.io"]
        I --> L["Cloudflare R2"]
        I --> M["GitHub Releases"]
    end
```
**Sources:** [scripts/publish/src/local/cut-release.ts:85-153](), [.github/workflows/publish.yaml:29-51](), [.github/workflows/publish.yaml:104-175](), [.claude/skills/release/SKILL.md:19-32]()

### Package Discovery & Version Bumping

The release process relies on two primary bumping mechanisms located in `scripts/publish/src/lib/version.ts`:

1.  **`bumpPackageJsons`**: Rewrites every discovered `package.json` version. In CI (full mode), it also rewrites `workspace:*` dependency references to literal versions and resolves pnpm `catalog:` specs from `pnpm-workspace.yaml` [[scripts/publish/src/lib/version.ts:152-164](), [scripts/publish/src/lib/version.ts:184-190]()].
2.  **`bumpCargoVersions`**: Rewrites the Rust `[workspace.package]` version and lock-step internal path dependencies in `Cargo.toml` files to ensure the `crates.io` publish chain remains consistent [[scripts/publish/src/lib/version.ts:9-12](), [scripts/publish/src/lib/version.test.ts:15-41]()].

#### Meta-Package Dependency Injection
For packages like `@rivet-dev/agentos-sidecar`, the system performs dynamic injection of `optionalDependencies`. This allows the meta-package to resolve platform-specific binaries (e.g., `@rivet-dev/agentos-sidecar-linux-x64-gnu`) via npm's standard OS/CPU resolution [[scripts/publish/src/lib/version.ts:173-182](), [packages/sidecar-binary/package.json:2-3]()].

**Sources:** [scripts/publish/src/lib/version.ts:1-18](), [scripts/publish/src/lib/version.ts:152-200](), [scripts/publish/src/lib/version.test.ts:70-145]()

### Sidecar Binary Distribution

Native sidecars are cross-compiled using Docker environments to ensure consistent glibc floors and toolchains [[.github/workflows/publish.yaml:133-146](), [docker/build/darwin.Dockerfile:8-14]()].

**Figure 2: Binary Artifact Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        CB["cargo build -p agentos-sidecar"]
        DOCKER["docker/build/linux-gnu.Dockerfile"]
        PKG["packages/sidecar-binary/npm/linux-x64-gnu"]
        BUMP["bumpPackageJsons()"]
    end

    subgraph "Artifacts"
        BIN["agentos-sidecar (binary)"]
        NPM["@rivet-dev/agentos-sidecar-linux-x64-gnu"]
    end

    DOCKER -- "invokes" --> CB
    CB --> BIN
    BIN -- "Extracted to" --> PKG
    PKG -- "npm publish" --> NPM
    BUMP -- "Injects optionalDependency" --> NPM
```
**Sources:** [.github/workflows/publish.yaml:133-159](), [packages/sidecar-binary/npm/linux-x64-gnu/package.json:2-22](), [scripts/publish/src/lib/version.ts:176-182]()

### Toolchain & WASM Artifacts

The release process includes building the software catalog and core WASM commands. The `toolchain/Makefile` manages these builds, including `codex` (the WASI agent engine) and standard POSIX utilities [[toolchain/Makefile:67-74](), [toolchain/Makefile:89-116]()].

*   **`wasm-commands`**: Built using `make -C toolchain commands` and copied into `packages/runtime-core/commands` [[.github/workflows/publish.yaml:72-78]()].
*   **`codex-wasm`**: A reproducible build from a pinned reference in `toolchain/codex-ref`, building the `codex-exec` WASI artifact [[toolchain/Makefile:96-104](), [.github/workflows/publish.yaml:81-102]()].

**Sources:** [.github/workflows/publish.yaml:53-102](), [toolchain/Makefile:25-43](), [toolchain/Makefile:89-116]()

### Release Tail & Git Operations

For production releases, the `release-tail` job performs final distribution tasks using helpers in `scripts/publish/src/lib/git.ts`:
1.  **Git Tagging**: Creates and force-pushes a `v{version}` tag to the repository [[scripts/publish/src/lib/git.ts:21-26]()].
2.  **GitHub Release**: Creates a new release entry using the GitHub CLI (`gh release create`). It automatically detects if a version is a prerelease (containing a `-`) and sets the flag accordingly [[scripts/publish/src/lib/git.ts:33-66]()].
3.  **Verification**: The CI pipeline includes boundary checks such as `check-rust-package-metadata.mjs` and `verify-fixed-versions.mjs` to ensure no dev-only configurations leak into the release [[.github/workflows/ci.yml:69-74]()].

**Sources:** [scripts/publish/src/lib/git.ts:1-67](), [.github/workflows/publish.yaml:12-14](), [.github/workflows/ci.yml:67-79]()

---

# Page: Software Catalog & Toolchain

# Software Catalog & Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native-sidecar/tests/builtin_conformance.rs](crates/native-sidecar/tests/builtin_conformance.rs)
- [packages/build-tools/bridge-src/builtins/builtin-modules.ts](packages/build-tools/bridge-src/builtins/builtin-modules.ts)
- [packages/build-tools/bridge-src/builtins/events.ts](packages/build-tools/bridge-src/builtins/events.ts)
- [packages/build-tools/bridge-src/builtins/fetch.ts](packages/build-tools/bridge-src/builtins/fetch.ts)
- [packages/build-tools/bridge-src/builtins/process.ts](packages/build-tools/bridge-src/builtins/process.ts)
- [packages/build-tools/bridge-src/builtins/whatwg-url.ts](packages/build-tools/bridge-src/builtins/whatwg-url.ts)
- [packages/build-tools/bridge-src/polyfills/abort.ts](packages/build-tools/bridge-src/polyfills/abort.ts)
- [packages/build-tools/bridge-src/polyfills/blob-file.ts](packages/build-tools/bridge-src/polyfills/blob-file.ts)
- [packages/build-tools/bridge-src/polyfills/dom-events.ts](packages/build-tools/bridge-src/polyfills/dom-events.ts)
- [packages/build-tools/bridge-src/polyfills/text-encoding.ts](packages/build-tools/bridge-src/polyfills/text-encoding.ts)
- [packages/build-tools/bridge-src/polyfills/whatwg-url.ts](packages/build-tools/bridge-src/polyfills/whatwg-url.ts)
- [software/coreutils/package.json](software/coreutils/package.json)
- [software/curl/native/c/overlay/lib/curl_setup.h](software/curl/native/c/overlay/lib/curl_setup.h)
- [software/curl/native/c/overlay/lib/vtls/vtls.c](software/curl/native/c/overlay/lib/vtls/vtls.c)
- [software/diffutils/package.json](software/diffutils/package.json)
- [software/findutils/package.json](software/findutils/package.json)
- [software/gawk/package.json](software/gawk/package.json)
- [software/git/agentos-package.json](software/git/agentos-package.json)
- [software/grep/package.json](software/grep/package.json)
- [software/gzip/package.json](software/gzip/package.json)
- [software/sed/package.json](software/sed/package.json)
- [software/tar/package.json](software/tar/package.json)
- [software/wget/native/c/overlay/src/wasi_ssl.c](software/wget/native/c/overlay/src/wasi_ssl.c)
- [toolchain/c/Makefile](toolchain/c/Makefile)
- [toolchain/c/scripts/build-curl-upstream.sh](toolchain/c/scripts/build-curl-upstream.sh)
- [toolchain/c/scripts/build-wget-upstream.sh](toolchain/c/scripts/build-wget-upstream.sh)

</details>



The `software/` directory and the associated `toolchain/` infrastructure provide the execution environment for AgentOS. This system manages the lifecycle of **Software Packages**—portable units containing WASM binaries, configuration, and adapters—and the specialized toolchain required to compile POSIX-compatible C and Rust code into WebAssembly (WASI).

## Software Packages

Software in AgentOS is organized into discrete packages located in the `software/` directory. Each package is defined by an `agentos-package.json` manifest, which specifies the binaries, versioning, and environment configuration for that package.

### Package Anatomy
A standard package (e.g., `software/git`) contains:
*   **`agentos-package.json`**: Metadata including name, version, and binary mappings [software/git/agentos-package.json:1-10]().
*   **`bin/`**: The compiled WASM binaries (e.g., `git.wasm`).
*   **`dist/package/`**: The staged distribution ready for deployment.

### Toolchain CLI (`agentos-toolchain`)
The `agentos-toolchain` CLI manages the development lifecycle of these packages:
1.  **Stage**: Prepares the build environment.
2.  **Build**: Compiles source code to WASM.
3.  **Pack**: Bundles the package into an `.aospkg` format.
4.  **Publish**: Uploads the package to the AgentOS registry.

For details on package structure and CLI usage, see **[Software Packages (@agentos-software/*)](#11.1)**.

---

## WASM & C Toolchain

AgentOS uses a custom toolchain to enable complex POSIX software (like `curl`, `sqlite3`, and `git`) to run within the WASI environment. This involves a patched `wasi-libc` and a specialized build pipeline.

### The C Build Pipeline
The `toolchain/c/Makefile` orchestrates the compilation of C programs. It downloads the `wasi-sdk` [toolchain/c/Makefile:123-140](), applies patches to `wasi-libc` to support missing syscalls (like `pipe`, `dup`, and `signal`), and compiles packages using `clang` targeted at `wasm32-wasip1` [toolchain/c/Makefile:64]().

### Supported Software
The toolchain currently builds a wide array of standard utilities:
*   **Networking**: `curl`, `wget`, `ssh` [toolchain/c/Makefile:72-73]().
*   **Data**: `sqlite3` [toolchain/c/Makefile:72]().
*   **Utilities**: `grep`, `zip`, `unzip`, `tree` [toolchain/c/Makefile:72-73]().

### Rust Build-std
For Rust-based packages, the toolchain utilizes the `wasm32-wasip1` target and `build-std` to ensure that the resulting WASM binaries are optimized for the AgentOS runtime.

For details on the C toolchain, patched libc, and build targets, see **[WASM & C Toolchain](#11.2)**.

---

## System Integration: Natural Language to Code Entity Space

The following diagrams illustrate how high-level software concepts map to specific entities in the AgentOS codebase.

### Software Execution Mapping
This diagram shows how a user's intent to run a command (Natural Language Space) translates into the loading and execution of specific WASM entities (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run git status'"]
        PkgConcept["'The Git Package'"]
    end

    subgraph "Code Entity Space"
        Manifest["agentos-package.json"]
        WasmBin["bin/git.wasm"]
        Sidecar["agent-os-sidecar"]
        VMSession["CreateVmRequest"]
    end

    UserIntent -->|Triggers| Sidecar
    PkgConcept -->|Defined by| Manifest
    Manifest -->|Points to| WasmBin
    Sidecar -->|Loads via| VMSession
    VMSession -->|Executes| WasmBin
```
**Sources:** [crates/native-sidecar/tests/builtin_conformance.rs:171-182](), [software/git/agentos-package.json:1-10]()

### Toolchain Component Mapping
This diagram maps the conceptual "Build Process" to the specific scripts and Makefiles that perform the work.

```mermaid
graph LR
    subgraph "Natural Language Space"
        BuildCmd["'Compile C to WASM'"]
        PatchSys["'Patch the OS Library'"]
    end

    subgraph "Code Entity Space"
        Makefile["toolchain/c/Makefile"]
        WasiSDK["vendor/wasi-sdk"]
        PatchedLibc["sysroot/lib/wasm32-wasi/libc.a"]
        BuildCurl["toolchain/c/scripts/build-curl-upstream.sh"]
    end

    BuildCmd --> Makefile
    Makefile --> WasiSDK
    PatchSys --> Makefile
    Makefile --> PatchedLibc
    Makefile --> BuildCurl
```
**Sources:** [toolchain/c/Makefile:56-61](), [toolchain/c/Makefile:123-140](), [toolchain/c/scripts/build-curl-upstream.sh:1-5]()

---

## Software Registry Summary

| Category | Key Packages | Code Location |
| :--- | :--- | :--- |
| **Core Utils** | `coreutils`, `findutils`, `grep`, `sed` | `software/coreutils/`, `software/grep/` |
| **Networking** | `curl`, `wget`, `git` | `software/curl/`, `software/git/` |
| **Database** | `sqlite3` | `software/sqlite3/` (via toolchain/c) |
| **Compression** | `zip`, `gzip`, `tar` | `software/zip/`, `software/tar/` |

**Sources:** [toolchain/c/Makefile:72-73](), [software/coreutils/package.json:1-5](), [software/git/agentos-package.json:1-5]()

---

# Page: Software Packages (@agentos-software/*)

# Software Packages (@agentos-software/*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native-sidecar/src/package_projection.rs](crates/native-sidecar/src/package_projection.rs)
- [crates/native-sidecar/tests/package_projection.rs](crates/native-sidecar/tests/package_projection.rs)
- [crates/native-sidecar/tests/projection_bench.rs](crates/native-sidecar/tests/projection_bench.rs)
- [crates/vfs/CLAUDE.md](crates/vfs/CLAUDE.md)
- [crates/vfs/build.rs](crates/vfs/build.rs)
- [crates/vfs/src/package_format/mod.rs](crates/vfs/src/package_format/mod.rs)
- [crates/vfs/src/package_format/pack.rs](crates/vfs/src/package_format/pack.rs)
- [crates/vfs/tests/package_format.rs](crates/vfs/tests/package_format.rs)
- [packages/agentos-toolchain/src/aospkg.ts](packages/agentos-toolchain/src/aospkg.ts)
- [packages/core/pnpm-lock.yaml](packages/core/pnpm-lock.yaml)
- [packages/core/src/packages.ts](packages/core/src/packages.ts)
- [packages/core/tests/pi-sdk-adapter.test.ts](packages/core/tests/pi-sdk-adapter.test.ts)
- [scripts/check-agentos-client-protocol-compat.mjs](scripts/check-agentos-client-protocol-compat.mjs)
- [software/codex/src/adapter.ts](software/codex/src/adapter.ts)
- [software/coreutils/package.json](software/coreutils/package.json)
- [software/diffutils/package.json](software/diffutils/package.json)
- [software/findutils/package.json](software/findutils/package.json)
- [software/gawk/package.json](software/gawk/package.json)
- [software/grep/package.json](software/grep/package.json)
- [software/gzip/package.json](software/gzip/package.json)
- [software/sed/package.json](software/sed/package.json)
- [software/tar/package.json](software/tar/package.json)
- [website/src/content/docs/docs/custom-software/definition.mdx](website/src/content/docs/docs/custom-software/definition.mdx)

</details>



Software in AgentOS is defined as self-contained, versioned units of execution—either **commands** (WebAssembly or Node.js binaries) or **agents** (packages that expose an Agent Control Protocol session). These packages are projected into the virtual machine's filesystem under `/opt/agentos` and are managed via the `agentos-toolchain` CLI.

## Package Anatomy

A software package is a directory (or a packed `.aospkg` file) containing a manifest and a specific filesystem structure.

### Manifests
There are two manifest levels:
1.  **`package.json`**: Standard npm manifest defining the package name, version, and the `bin` map. The `bin` map identifies executables that will be symlinked into the VM's `$PATH`.
2.  **`agentos-package.json`**: A toolchain-specific manifest used to define VM-level metadata, such as the `agent` block for ACP entrypoints and static environment variables [website/src/content/docs/docs/custom-software/definition.mdx:128-150]().

### Directory Structure
A typical package in the `software/` directory (e.g., `@agentos-software/coreutils`) follows this layout:
*   `bin/`: Contains the actual executable files (WASM binaries or Node.js scripts).
*   `dist/`: The build output.
    *   `package/`: The staged directory ready for packing.
    *   `package.tar`: A tarball of the `package/` directory.
    *   `package.aospkg`: The final AgentOS package format.
*   `agentos-package.json`: Manifest for VM integration [website/src/content/docs/docs/custom-software/definition.mdx:20-26]().

**Sources:** [website/src/content/docs/docs/custom-software/definition.mdx:6-26](), [software/coreutils/package.json:1-13]()

## The agentos-toolchain CLI

The toolchain manages the lifecycle of a package from source to a deployable `.aospkg` artifact.

| Command | Action |
| :--- | :--- |
| `stage` | Collects binaries (e.g., from `toolchain/target`) and places them in `dist/package/bin`. |
| `build` | Compiles the `agentos-package.json` and creates the `dist/package.aospkg`. |
| `pack` | Installs a Node.js dependency closure into a self-contained directory, resolving all symlinks into real files to ensure portability inside the VM [website/src/content/docs/docs/custom-software/definition.mdx:50-58](). |

**Sources:** [software/coreutils/package.json:21-22](), [website/src/content/docs/docs/custom-software/definition.mdx:50-60]()

## VM Projection & /opt/agentos

When a `SoftwareInput` is provided to a VM, the Sidecar materializes the packages into a read-only projection.

### Materialization Logic
The Sidecar performs a "load" step per `.aospkg` at VM configuration time:
1.  **Manifest Decoding**: Reads the 16-byte header and decodes the `PackageManifest` [crates/native-sidecar/tests/projection_bench.rs:9-11]().
2.  **Mount Construction**: Builds granular leaf mounts, including a versioned mount under `/opt/agentos/<pkg-name>/<version>` and symlinks in `/opt/agentos/bin/*` [crates/native-sidecar/tests/projection_bench.rs:12-13]().
3.  **VFS Integration**: Uses `TarFileSystem::open` to mmap the package tar using a precomputed index. The tar is never extracted to the host disk, significantly reducing IO overhead compared to `tar -x` [crates/native-sidecar/tests/projection_bench.rs:14-17](), [crates/native-sidecar/tests/projection_bench.rs:27-32]().

### Software Descriptors
In TypeScript, software is declared using `defineSoftware`. This function validates the `packagePath` (either a directory or an `.aospkg`) at compile time [packages/core/src/packages.ts:24-31]().

### Projection Data Flow
Title: Software Materialization Flow
```mermaid
graph TD
    subgraph "Host Space"
        A["defineSoftware({ packagePath })"] --> B["Sidecar Process"]
        B --> C[".aospkg File"]
    end

    subgraph "Sidecar Logic (Rust)"
        C --> D["read_package_manifest_from_path"]
        D --> E["build_package_leaf_mounts"]
        E --> F["TarFileSystem::open (mmap index)"]
    end

    subgraph "VM Guest Space (/opt/agentos)"
        F --> G["/opt/agentos/bin/ (Symlinks)"]
        F --> H["/opt/agentos/<pkg>/current/ (Files)"]
    end
```
**Sources:** [packages/core/src/packages.ts:8-31](), [crates/native-sidecar/tests/projection_bench.rs:1-26](), [crates/native-sidecar/src/package_projection.rs:87-92]()

## Agent Packages & Snapshots

Packages can opt-in to being "Agents" by including an `agent` block in their manifest. This allows the VM to spawn the `acpEntrypoint` to handle Agent Control Protocol sessions [website/src/content/docs/docs/custom-software/definition.mdx:73-86]().

### SDK Snapshot Optimization
To optimize startup, packages can enable `agent.snapshot`. The `resolveAgentSnapshotBundle` function searches for an esbuild IIFE at `dist/sdk-snapshot.js` within the package directory [packages/core/src/packages.ts:41-53](). If found, this bundle is evaluated once into the Sidecar's V8 startup snapshot (`jsRuntime.snapshotUserlandCode`) and reused across all sessions, avoiding repeated script parsing [packages/core/src/packages.ts:34-40]().

### Entity Mapping: Software to Runtime
Title: Software Entity Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        S1["SoftwareEntry"] -- "packagePath" --> M1["PackageManifest (Rust)"]
        M1 -- "acpEntrypoint" --> P1["ChildProcess (Node)"]
        M1 -- "snapshot" --> V8S["jsRuntime.snapshotUserlandCode"]
    end

    subgraph "Natural Language Space"
        N1["Software Package"]
        N2["Agent Session"]
        N3["Cold Start Optimization"]
    end

    N1 --- S1
    N2 --- P1
    N3 --- V8S
```

**Sources:** [packages/core/src/packages.ts:41-60](), [website/src/content/docs/docs/custom-software/definition.mdx:138-145](), [software/codex/src/adapter.ts:231-240]()

---

# Page: WASM & C Toolchain

# WASM & C Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [crates/kernel/src/fd_table.rs](crates/kernel/src/fd_table.rs)
- [docker/build/darwin.Dockerfile](docker/build/darwin.Dockerfile)
- [scripts/publish/src/lib/version.test.ts](scripts/publish/src/lib/version.test.ts)
- [scripts/publish/src/lib/version.ts](scripts/publish/src/lib/version.ts)
- [software/curl/native/c/overlay/lib/curl_setup.h](software/curl/native/c/overlay/lib/curl_setup.h)
- [software/curl/native/c/overlay/lib/vtls/vtls.c](software/curl/native/c/overlay/lib/vtls/vtls.c)
- [software/git/agentos-package.json](software/git/agentos-package.json)
- [software/wget/native/c/overlay/src/wasi_ssl.c](software/wget/native/c/overlay/src/wasi_ssl.c)
- [toolchain/Makefile](toolchain/Makefile)
- [toolchain/c/Makefile](toolchain/c/Makefile)
- [toolchain/c/patches/git/0001-wasi-posix-spawn-run-command.patch](toolchain/c/patches/git/0001-wasi-posix-spawn-run-command.patch)
- [toolchain/c/patches/git/0002-wasi-synchronous-sideband-demux.patch](toolchain/c/patches/git/0002-wasi-synchronous-sideband-demux.patch)
- [toolchain/c/patches/git/0003-wasi-stream-receive-sideband.patch](toolchain/c/patches/git/0003-wasi-stream-receive-sideband.patch)
- [toolchain/c/patches/git/0004-wasi-sideband-policy-transfer.patch](toolchain/c/patches/git/0004-wasi-sideband-policy-transfer.patch)
- [toolchain/c/scripts/build-curl-upstream.sh](toolchain/c/scripts/build-curl-upstream.sh)
- [toolchain/c/scripts/build-wget-upstream.sh](toolchain/c/scripts/build-wget-upstream.sh)
- [toolchain/std-patches/codex/0005-wasi-build-sysroot-cleanup.patch](toolchain/std-patches/codex/0005-wasi-build-sysroot-cleanup.patch)

</details>



The AgentOS toolchain provides a reproducible pipeline for building POSIX-compliant WebAssembly (WASM) binaries from both Rust and C sources. It leverages the `wasm32-wasip1` target and a heavily patched `wasi-libc` to support advanced features like networking (TCP/UDP), signals, and process management within the AgentOS virtual environment.

## Overview of Build Pipeline

The toolchain is centered around a `Makefile` in the `toolchain/` directory that orchestrates the construction of the guest userland.

### Data Flow: Source to Command Binary

The following diagram illustrates how various source types are processed into the final WASM command binaries located in the `/opt/agentos/bin` equivalent of the guest.

**Figure 1: Toolchain Build Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        RustSrc["Rust Crates (software/*/native/crates)"]
        CSrc["C Programs (software/*/native/c)"]
        Upstream["Upstream Sources (curl, wget, sqlite3)"]
    end

    subgraph "Toolchain / Sysroot"
        WasiSDK["wasi-sdk (Clang/LLVM)"]
        PatchedLibc["Patched wasi-libc (sysroot)"]
        RustStd["Rust build-std (patched)"]
    end

    subgraph "Post-Processing"
        WasmOpt["wasm-opt (O3/O4)"]
    end

    RustSrc -->|cargo build-std| RustStd
    RustStd -->|Link| PatchedLibc
    CSrc -->|Clang| WasiSDK
    Upstream -->|Scripts| WasiSDK
    WasiSDK -->|Link| PatchedLibc
    
    PatchedLibc --> OutWasm["Raw WASM"]
    OutWasm --> WasmOpt
    WasmOpt --> FinalBin["WASM Command Binary"]

    Sources["Sources: [toolchain/Makefile:63-73](), [toolchain/c/Makefile:51-61]()"]
```

Sources: [toolchain/Makefile:63-73](), [toolchain/c/Makefile:51-61]()

## Rust Build Pipeline

Rust commands are built using the `nightly` toolchain to support the `-Z build-std` flag. This allows AgentOS to apply custom patches to the Rust standard library, ensuring compatibility with the sidecar's extended WASI capabilities.

### Key Components
- **Target**: `wasm32-wasip1` [toolchain/Makefile:1-2]().
- **Patched Std**: The `scripts/patch-std.sh` script applies patches from `toolchain/std-patches/` to the local Rust source before vendoring [toolchain/Makefile:138-148]().
- **Linker Arguments**: Rust binaries are linked against the AgentOS custom sysroot using specific flags defined in `WASI_RUSTFLAGS`:
  - `-C link-self-contained=no`: Disables the default bundled WASI libs [toolchain/Makefile:23-23]().
  - `-C link-arg=.../libc.a`: Explicitly links the patched `libc.a` [toolchain/Makefile:23-23]().
  - `-C metadata=agentos-libc-...`: Forces re-linking if the underlying C sysroot changes [toolchain/Makefile:23-23]().

Sources: [toolchain/Makefile:1-2](), [toolchain/Makefile:23-23](), [toolchain/Makefile:138-148]()

## C Toolchain & Patched Sysroot

The C toolchain is built on top of `wasi-sdk` [toolchain/c/Makefile:15-16](). It provides the foundation for complex software like `curl`, `wget`, and `sqlite3`.

### The Patched wasi-libc
AgentOS uses a `sysroot` target that invokes `patch-wasi-libc.sh`. This provides:
1. **Networking**: Support for `socket`, `connect`, `bind`, and `accept` via host-calls mapped in the sidecar.
2. **Process Control**: Support for `posix_spawn` and `waitpid` [toolchain/c/Makefile:81-81]().
3. **Pthreads**: Linked via `libwasi-emulated-pthread.a` [toolchain/Makefile:23-23]().

### Building Upstream Software
Complex C applications require custom build scripts to handle WASM-specific configurations:
- **curl**: Uses `build-curl-upstream.sh`. It integrates `mbedTLS` for in-guest TLS termination and overlays AgentOS-specific patches [toolchain/c/scripts/build-curl-upstream.sh:148-171]().
- **wget**: Uses `build-wget-upstream.sh`. It patches `src/wget.h` to enable `HAVE_WASI_TLS` and uses a custom `wasi_ssl.c` backend [toolchain/c/scripts/build-wget-upstream.sh:179-195]().
- **sqlite3**: Compiled with standard amalgamation but linked against the WASI VFS [toolchain/c/Makefile:146-146]().

**Figure 2: C Software Dependency Graph**
```mermaid
graph LR
    subgraph "External Dependencies"
        mbedTLS["mbedTLS (TLS 1.3)"]
        zlib["zlib (Compression)"]
        brotli["brotli"]
    end

    subgraph "Commands"
        curl["curl binary"]
        wget["wget binary"]
        git["git-remote-http"]
    end

    mbedTLS --> curl
    zlib --> curl
    brotli --> curl
    
    mbedTLS --> wget
    zlib --> wget

    curl -->|libcurl.a| git

    Sources["Sources: [toolchain/c/scripts/build-curl-upstream.sh:133-145](), [toolchain/c/scripts/build-wget-upstream.sh:132-145]()"]
```

Sources: [toolchain/c/Makefile:81-81](), [toolchain/c/scripts/build-curl-upstream.sh:148-171](), [toolchain/c/scripts/build-wget-upstream.sh:179-195](), [software/wget/native/c/overlay/src/wasi_ssl.c:1-22]()

## Post-Processing with wasm-opt

To ensure performance and reduce binary size (critical for cold-start times), all binaries undergo post-processing via `wasm-opt`.

- **Default Jobs**: The pipeline defaults to 4 concurrent `wasm-opt` jobs [toolchain/Makefile:10-10]().
- **Optimization Level**: Binaries are typically optimized with `-O2` or `-O3` and `-flto` (Link Time Optimization) during the initial Clang/Rust phase [toolchain/c/Makefile:64-64]().
- **Shrinking**: `wasm-opt` is used to strip unnecessary symbols and optimize the execution graph before the binary is packaged into a `.aospkg`.

Sources: [toolchain/Makefile:10-10](), [toolchain/c/Makefile:64-64]()

## Makefile Targets & Automation

The `toolchain/Makefile` provides several entry points for building the environment:

| Target | Description |
| :--- | :--- |
| `make commands` | Builds the full set of Rust and C commands [toolchain/Makefile:72-73](). |
| `make pr-commands` | Minimal build for CI (coreutils + mknod) [toolchain/Makefile:77-84](). |
| `make sysroot` | Builds the patched C sysroot [toolchain/c/Makefile:6-6](). |
| `make codex` | Builds the AgentOS agent engine (`codex-exec`) reproducibly from a pinned reference [toolchain/Makefile:90-104](). |
| `make vendor` | Syncs and vendors all Rust dependencies, including `std` library deps [toolchain/Makefile:154-160](). |

### Codex Build Modes
The `codex` target supports two modes:
1. **Reproducible**: Shallow-clones a specific git hash defined in `toolchain/codex-ref` [toolchain/Makefile:97-104]().
2. **Dev Override**: Uses a local path via `CODEX_REPO` for fast iteration [toolchain/Makefile:105-116]().

Sources: [toolchain/Makefile:72-116](), [toolchain/c/Makefile:6-6]()

---

# Page: AgentOS Apps & Framework Integrations

# AgentOS Apps & Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/apps-hello-world/src/deploy.ts](examples/apps-hello-world/src/deploy.ts)
- [examples/flue/package.json](examples/flue/package.json)
- [examples/vercel-eve/README.md](examples/vercel-eve/README.md)
- [examples/vercel-eve/agent/agent.ts](examples/vercel-eve/agent/agent.ts)
- [examples/vercel-eve/agent/sandbox.ts](examples/vercel-eve/agent/sandbox.ts)
- [examples/vercel-eve/tsconfig.json](examples/vercel-eve/tsconfig.json)
- [examples/vercel-eve/world.ts](examples/vercel-eve/world.ts)
- [packages/agentos-apps/README.md](packages/agentos-apps/README.md)
- [packages/eve/README.md](packages/eve/README.md)
- [packages/flue/package.json](packages/flue/package.json)
- [packages/runtime-core/src/frame-stream.ts](packages/runtime-core/src/frame-stream.ts)
- [packages/runtime-core/tests/frame-stream.test.ts](packages/runtime-core/tests/frame-stream.test.ts)
- [website/public/docs/docs/apps.md](website/public/docs/docs/apps.md)
- [website/public/docs/docs/frameworks/flue.md](website/public/docs/docs/frameworks/flue.md)
- [website/public/docs/docs/frameworks/vercel-eve.md](website/public/docs/docs/frameworks/vercel-eve.md)
- [website/src/content/docs/docs/apps.mdx](website/src/content/docs/docs/apps.mdx)
- [website/src/content/docs/docs/frameworks/flue.mdx](website/src/content/docs/docs/frameworks/flue.mdx)
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx](website/src/content/docs/docs/frameworks/vercel-eve.mdx)

</details>



This section provides an overview of the high-level application hosting and framework integration layers of AgentOS. While the core AgentOS library provides the fundamental VM and actor abstractions, these packages provide the "glue" necessary to run web applications inside VMs or connect AgentOS to external agent orchestration frameworks like Vercel Eve and Flue.

## AgentOS Apps (HTTP App Hosting)

The `@rivet-dev/agentos-apps` package enables hosting full HTTP applications inside AgentOS virtual machines. It transforms a standard AgentOS VM into a scalable web server by managing routing, replica scaling, and content-addressed deployment storage.

The system utilizes an actor triad architecture:
1.  **App Actor**: The central coordinator for a specific application.
2.  **Scaler Actor**: Manages the lifecycle and distribution of traffic across replicas.
3.  **Replica Actor**: The individual VM instances running the guest application code.

Deployments are handled via `.aospkg` files, which are content-addressed bundles containing the application code and environment specifications. The `appsRouter` handles incoming HTTP traffic and tunnels it into the appropriate VM via the virtual networking layer.

For technical details on setup, deployment, and the scaling architecture, see **[AgentOS Apps (HTTP App Hosting)](#12.1)**.

### Application Architecture Diagram

The following diagram illustrates how the `agentos-apps` components map to the underlying actor system.

"AgentOS Apps Entity Map"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HTTP Request"]
        B["Deployment Package"]
        C["Autoscaling Logic"]
    end

    subgraph "Code Entity Space"
        D["appsRouter"]
        E[".aospkg"]
        F["setupApps()"]
        G["deployApp()"]
        
        subgraph "Actor Triad"
            H["App Actor"]
            I["Scaler Actor"]
            J["Replica Actor"]
        end
    end

    A --> D
    B --> E
    E --> G
    F --> H
    H --> I
    I --> J
    D -- "routes to" --> J
```

## Framework Integrations

AgentOS provides specialized adapters to act as the sandboxing backend for third-party agent frameworks. These integrations ensure that agents created with other libraries can leverage the durable, isolated, and stateful environments provided by AgentOS.

### Vercel Eve
AgentOS integrates with [Vercel Eve](https://eve.vercel.app/) by providing a sandbox backend that maps Eve sessions to durable Rivet Actors. 
- **`agentOSBackend`**: Connects an Eve agent to a managed AgentOS actor, providing a persistent `/workspace` filesystem [packages/eve/README.md:34-41]().
- **`agentOSCoreBackend`**: A standalone version for creating unmanaged `AgentOs` instances directly without Rivet orchestration [packages/eve/README.md:65-86]().
- **Rivet World**: Used in conjunction with `@rivet-dev/vercel-world` to allow Eve workflows to resume state across restarts [website/src/content/docs/docs/frameworks/vercel-eve.mdx:138-142]().

### Flue
For the [Flue](https://github.com/rivet-dev/flue) framework, AgentOS serves as the execution sandbox through the `@rivet-dev/agentos-flue` package.
- **`agentOSSandbox()`**: This function maps Flue's internal sandbox API to an AgentOS VM, allowing Flue agents to execute shell commands and file operations within a persistent container [website/src/content/docs/docs/frameworks/flue.mdx:114-122]().

### Gigacode Experiment
The Gigacode experiment explores using AgentOS actors to back an OpenCode TUI (Terminal User Interface), providing a developer-centric interface for interacting with agents hosted in AgentOS VMs.

For implementation examples and configuration guides, see **[Framework Integrations (Eve, Flue, Gigacode)](#12.2)**.

### Framework Integration Entity Map

"Framework Integration Code Mapping"
```mermaid
graph LR
    subgraph "Framework Layer"
        Eve["Vercel Eve"]
        Flue["Flue Runtime"]
    end

    subgraph "Adapter Layer"
        AB["agentOSBackend()"]
        ACB["agentOSCoreBackend()"]
        AS["agentOSSandbox()"]
    end

    subgraph "Kernel Layer"
        VM["AgentOs VM"]
        Reg["Registry"]
        Act["Rivet Actor"]
    end

    Eve -- "defines sandbox" --> AB
    Eve -- "standalone" --> ACB
    Flue -- "connects to" --> AS

    AB -- "manages" --> Act
    AS -- "uses" --> Reg
    ACB -- "instantiates" --> VM
    Act -- "hosts" --> VM
```

Sources:
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx:1-163]()
- [website/src/content/docs/docs/frameworks/flue.mdx:1-123]()
- [packages/eve/README.md:1-94]()
- [examples/vercel-eve/agent/sandbox.ts:1-8]()
- [examples/flue/package.json:1-25]()

---

# Page: AgentOS Apps (HTTP App Hosting)

# AgentOS Apps (HTTP App Hosting)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [crates/execution/assets/runners/wasm-runner.mjs](crates/execution/assets/runners/wasm-runner.mjs)
- [crates/native-sidecar/src/execution/launch.rs](crates/native-sidecar/src/execution/launch.rs)
- [crates/native-sidecar/tests/service.rs](crates/native-sidecar/tests/service.rs)
- [examples/apps-hello-world/src/deploy.ts](examples/apps-hello-world/src/deploy.ts)
- [examples/authentication/server.ts](examples/authentication/server.ts)
- [examples/networking/README.md](examples/networking/README.md)
- [examples/persistence/lifecycle-client.ts](examples/persistence/lifecycle-client.ts)
- [packages/agentos-apps/README.md](packages/agentos-apps/README.md)
- [packages/agentos-apps/src/actors.ts](packages/agentos-apps/src/actors.ts)
- [packages/runtime-core/src/frame-stream.ts](packages/runtime-core/src/frame-stream.ts)
- [packages/runtime-core/tests/frame-stream.test.ts](packages/runtime-core/tests/frame-stream.test.ts)
- [toolchain/std-patches/crates/uu_dd/0001-wasi-compat.patch](toolchain/std-patches/crates/uu_dd/0001-wasi-compat.patch)
- [website/public/docs/docs/apps.md](website/public/docs/docs/apps.md)
- [website/src/content/docs/docs/apps.mdx](website/src/content/docs/docs/apps.mdx)

</details>



The `@rivet-dev/agentos-apps` package provides a high-level framework for deploying and hosting user-generated (or agent-generated) HTTP applications within isolated AgentOS VMs. It leverages Rivet Actors to orchestrate request routing, scaling, and lifecycle management for these tenant applications.

## System Architecture

AgentOS Apps operates as a library that integrates into a host Hono server. It bridges the gap between standard HTTP requests and the internal VM execution environment.

### The Actor Triad
The system is built around three specialized Rivet Actors that manage the lifecycle and execution of applications:

1.  **App Actor (`agentOSAppsApp`)**: The stable authority for a specific `appId`. It stores release metadata, content-addressed package chunks, and deployment history in its SQLite database [packages/agentos-apps/src/actors.ts:91-113]().
2.  **Scaler Actor (`agentOSAppsScaler`)**: Manages a pool of replicas for a specific release. It handles admission control, prewarming, and concurrency-based scaling [packages/agentos-apps/src/actors.ts:129-144]().
3.  **Replica Actor (`agentOSAppsReplica`)**: The execution unit that hosts the actual AgentOS VM. It materializes the application package from the App Actor and serves HTTP requests via a guest engine proxy [packages/agentos-apps/src/actors.ts:146-160]().

### Request Data Flow
The following diagram illustrates how a request is routed from the host server to a guest application.

**Diagram: HTTP Request Routing to Guest VM**
```mermaid
sequenceDiagram
    participant C as Client
    participant H as Host Hono Server (appsRouter)
    participant S as Scaler Actor (agentOSAppsScaler)
    participant R as Replica Actor (agentOSAppsReplica)
    participant VM as AgentOS VM (Guest App)

    C->>H: GET /apps/:appId/api/data
    H->>S: acquireAdmission(appId)
    S-->>H: admissionLease (replicaKey)
    H->>R: vmFetch(request)
    R->>VM: node src/index.ts (Hono/Express)
    VM-->>R: HTTP Response
    R-->>H: VmFetchResponse
    H-->>C: 200 OK (Data)
```
*Sources: [packages/agentos-apps/src/actors.ts:162-171](), [website/src/content/docs/docs/apps.mdx:27-59]()*

## Deployment & Release Management

### `deployApp()`
The `deployApp` function is the primary entry point for creating new releases. It supports deploying from a local directory or from an in-memory file map [packages/agentos-apps/src/actors.ts:48-49]().

*   **Build Process**: The build occurs inside a disposable VM. The `appsBuilder` bundles JavaScript, imports WASM modules, and prepares static assets [packages/agentos-apps/src/actors.ts:6-9]().
*   **Storage**: Releases are stored as content-addressed `.aospkg` files. Large artifacts are split into chunks (default 512KB) and stored in the App Actor's SQLite database to avoid filesystem dependencies on the host [packages/agentos-apps/src/actors.ts:75-83]().
*   **Atomic Swaps**: A new release is only marked as `activeRelease` in the App Actor state after a successful build and prewarming, ensuring zero-downtime updates [packages/agentos-apps/src/actors.ts:102-113]().

### TypeScript Repair Loop
`deployApp()` returns build diagnostics if the generated code fails to compile. This allows agents to implement a "repair loop" where they consume the error and re-generate the code [website/src/content/docs/docs/apps.mdx:150-167]().

## Scaling and Admission Control

The Scaler Actor maintains a `ReplicaRecord` for every active replica in its region [packages/agentos-apps/src/actors.ts:115-121]().

| Feature | Description |
| :--- | :--- |
| **Prewarming** | Replicas are started before requests arrive to minimize cold-start latency. |
| **Target Concurrency** | The scaler attempts to maintain a specific number of active requests per replica (default: 8) [packages/agentos-apps/src/actors.ts:196](). |
| **Admission Leases** | Clients must acquire an `AdmissionLease` from the scaler before sending a request to a replica, preventing over-saturation [packages/agentos-apps/src/actors.ts:123-127](). |
| **Region Awareness** | Scaling is managed per-region, supporting global deployments with low latency [packages/agentos-apps/src/actors.ts:131](). |

*Sources: [packages/agentos-apps/src/actors.ts:129-144](), [website/src/content/docs/docs/apps.mdx:182-197]()*

## Guest Runtime Environment

When a Replica Actor starts a VM, it configures a specialized environment tailored for HTTP hosting.

### Environment Configuration
Replicas inject specific environment variables to facilitate integration with RivetKit inside the guest [packages/agentos-apps/src/actors.ts:182-201]().

*   `RIVETKIT_RUNTIME`: Set to `wasm`.
*   `RIVETKIT_RUNTIME_MODE`: Set to `serverless`.
*   `AGENTOS_APPS_RPC`: A prefix used for communication between the host replica actor and the guest VM [packages/agentos-apps/src/actors.ts:67]().

### Networking (vm.fetch)
Requests are delivered to the guest via the `vm.fetch` protocol. The guest application (typically a Hono or Express app) listens on a virtual port (default: 3080) [packages/agentos-apps/src/actors.ts:51]().

**Diagram: Code Entity Map for App Hosting**
```mermaid
classDiagram
    class appsRouter {
        <<route>>
        +appId: string
        +dispatch(req): VmFetchResponse
    }
    class agentOSAppsApp {
        <<Actor>>
        +activeRelease: string
        +deployApp(input)
        +getReleaseArtifact(hash)
    }
    class agentOSAppsScaler {
        <<Actor>>
        +replicas: ReplicaRecord[]
        +acquireAdmission()
        +reconcile()
    }
    class agentOSAppsReplica {
        <<Actor>>
        +vm: AgentOs
        +handleRequest(req)
    }

    appsRouter --> agentOSAppsScaler : "1. Get Admission"
    appsRouter --> agentOSAppsReplica : "2. Forward Request"
    agentOSAppsReplica --> agentOSAppsApp : "3. Fetch .aospkg"
```
*Sources: [packages/agentos-apps/src/actors.ts:84-86](), [packages/agentos-apps/src/actors.ts:24-34]()*

## Load Testing & Benchmarks

The `benchmarks/agentos-apps` directory contains a harness for evaluating the performance of the app hosting stack.

*   **Concurrency Testing**: Measures how the Scaler Actor handles rapid spikes in traffic and replica churn.
*   **Cold Start Latency**: Tracks the time from `deployApp()` to the first successful `vm.fetch` response.
*   **Release Materialization**: Benchmarks the speed of reconstructing the `.aospkg` from the content-addressed SQLite store [packages/agentos-apps/src/actors.ts:75-83]().

*Sources: [.github/workflows/bench.yml:30-42]()*

---

# Page: Framework Integrations (Eve, Flue, Gigacode)

# Framework Integrations (Eve, Flue, Gigacode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flue/package.json](examples/flue/package.json)
- [examples/vercel-eve/README.md](examples/vercel-eve/README.md)
- [examples/vercel-eve/agent/agent.ts](examples/vercel-eve/agent/agent.ts)
- [examples/vercel-eve/agent/sandbox.ts](examples/vercel-eve/agent/sandbox.ts)
- [examples/vercel-eve/tsconfig.json](examples/vercel-eve/tsconfig.json)
- [examples/vercel-eve/world.ts](examples/vercel-eve/world.ts)
- [packages/eve/README.md](packages/eve/README.md)
- [packages/eve/src/index.ts](packages/eve/src/index.ts)
- [packages/eve/tests/provider.test.ts](packages/eve/tests/provider.test.ts)
- [packages/flue/package.json](packages/flue/package.json)
- [packages/shell/package.json](packages/shell/package.json)
- [packages/shell/src/main.ts](packages/shell/src/main.ts)
- [website/public/docs/docs/frameworks/flue.md](website/public/docs/docs/frameworks/flue.md)
- [website/public/docs/docs/frameworks/vercel-eve.md](website/public/docs/docs/frameworks/vercel-eve.md)
- [website/src/content/docs/docs/frameworks/flue.mdx](website/src/content/docs/docs/frameworks/flue.mdx)
- [website/src/content/docs/docs/frameworks/vercel-eve.mdx](website/src/content/docs/docs/frameworks/vercel-eve.mdx)

</details>



This page details how AgentOS integrates with third-party agent frameworks to provide durable, isolated sandboxes. AgentOS serves as the execution backend, while frameworks like Vercel Eve and Flue manage the agent's high-level logic and lifecycle.

## Vercel Eve Integration

AgentOS integrates with [Vercel Eve](https://github.com/vercel/eve) via the `@rivet-dev/agentos-eve` package. It provides two primary backends: `agentOSBackend` (for Rivet Actor-orchestrated VMs) and `agentOSCoreBackend` (for standalone ephemeral or manually managed VMs).

### Architectural Data Flow

The integration maps Eve's `SandboxBackend` interface to AgentOS VM operations. Eve sessions are mapped to stable AgentOS actor keys, ensuring that `/workspace` data persists across agent restarts.

| Feature | `agentOSBackend` | `agentOSCoreBackend` |
| :--- | :--- | :--- |
| **Persistence** | Durable via Rivet Actor storage [packages/eve/README.md:44-46]() | Ephemeral by default; requires manual mounts [packages/eve/README.md:89-91]() |
| **Identity** | Stable per-session actor key [packages/eve/README.md:47-50]() | One VM per session; no reattachment [packages/eve/README.md:89-91]() |
| **Lifecycle** | Automatic sleep/wake managed by Rivet [packages/eve/README.md:47-50]() | Manual `shutdown()` disposes the VM [packages/eve/README.md:89-91]() |

### Implementation Details

The `agentOSBackend` function [packages/eve/src/index.ts:105-142]() utilizes a `WeakMap` called `registryClients` [packages/eve/src/index.ts:184-213]() to cache and reuse the RPC client for the AgentOS registry. When a sandbox is created, it generates a stable `actorKey` based on a SHA-256 hash of the `sessionKey` [packages/eve/src/index.ts:180-182]().

#### Mapping Eve to AgentOS
Eve operations are translated into AgentOS RPC calls within the `connectActor` function [packages/eve/src/index.ts:215-223]():
*   **Filesystem**: Eve's `readTextFile` and `writeTextFile` are routed through the AgentOS `readFile` and `writeFile` methods, with paths normalized to the `/workspace` root [packages/eve/src/index.ts:17-18]().
*   **Process Management**: Eve's `spawn` command maps to the AgentOS `spawn` RPC [packages/eve/src/index.ts:27-31]().

**Diagram: Eve to AgentOS Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Eve Context)"
        A["Eve Agent Session"]
        B["Sandbox Command"]
        C["/workspace"]
    end

    subgraph "Code Entity Space (@rivet-dev/agentos-eve)"
        A1["agentOSBackend()"]
        A2["actorKey()"]
        B1["AgentOSActorConnection.spawn()"]
        C1["WORKSPACE_ROOT = '/workspace'"]
    end

    subgraph "AgentOS Core / Sidecar"
        S1["Sidecar RPC: spawn"]
        S2["VirtualFileSystem (VFS)"]
    end

    A -- "identifies via" --> A2
    A1 -- "creates" --> A2
    B -- "executes via" --> B1
    B1 -- "calls" --> S1
    C -- "maps to" --> C1
    C1 -- "backed by" --> S2
```
Sources: [packages/eve/src/index.ts:1-182](), [packages/eve/README.md:1-94]()

## Flue Integration

AgentOS provides a durable sandbox backend for [Flue](https://github.com/flue-labs/flue) via the `@rivet-dev/agentos-flue` package.

### Configuration
The integration is initialized using `agentOSSandbox()`, which connects a Flue context to a Rivet-backed AgentOS VM [website/public/docs/docs/frameworks/flue.md:67-75]().

| Option | Role |
| :--- | :--- |
| `actor` | The registered AgentOS actor (e.g., `vm`) [website/public/docs/docs/frameworks/flue.md:71]() |
| `registry` | The application registry containing the actor [website/public/docs/docs/frameworks/flue.md:72]() |
| `cwd` | Guest directory exposed to Flue (defaults to `/workspace`) [website/public/docs/docs/frameworks/flue.md:73]() |

### Durable Execution
Flue workflows are mapped to Rivet Actors. AgentOS ensures that the `/workspace` directory is persisted to the Actor's durable storage, allowing long-running agent tasks to survive host process restarts [website/public/docs/docs/frameworks/flue.md:5-6]().

Sources: [website/public/docs/docs/frameworks/flue.md:1-75](), [examples/flue/package.json:1-26]()

## Gigacode (OpenCode TUI Experiment)

The Gigacode experiment involves backing a Terminal User Interface (TUI) with AgentOS actors to provide a portable, cloud-native development environment. This is largely implemented via the `agentos-shell` (or `agent-os-shell`) CLI tool.

### agentos-shell Architecture
The `agentos-shell` aims to mirror the `docker run` experience for AgentOS VMs [packages/shell/src/main.ts:4-14]().

**Key Components:**
*   **Software Projection**: The shell automatically injects a standard suite of WASM-based tools into the VM, including `coreutils`, `git`, `vim`, `ripgrep`, and `sqlite3` [packages/shell/src/main.ts:136-158]().
*   **Local Fallback**: If a software package is not yet built or available in the registry, the shell attempts to locate WASM binaries in the local `toolchain/target` directory [packages/shell/src/main.ts:117-134]().
*   **Diagnostic Stripping**: To maintain a clean TUI, the shell includes a `createShellDiagnosticStripper` to filter out kernel/sidecar-level warnings (e.g., "WARN could not retrieve pid") from the agent's output [packages/shell/src/main.ts:186-221]().

**Diagram: Gigacode Shell Data Flow**
```mermaid
graph LR
    subgraph "Host Environment"
        CLI["agentos-shell CLI"]
        STDI["process.stdin"]
    end

    subgraph "AgentOS Actor VM"
        SH["ShellHandle / PTY"]
        VFS["/opt/agentos (Software)"]
        WS["/workspace (Mount)"]
    end

    CLI -- "spawn()" --> SH
    STDI -- "pipe" --> SH
    SH -- "executes WASM" --> VFS
    SH -- "reads/writes" --> WS
```
Sources: [packages/shell/src/main.ts:1-221](), [packages/shell/package.json:1-52]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/resume](.agents/resume)
- [.agents/setup](.agents/setup)
- [.amp/services.yaml](.amp/services.yaml)
- [.dockerignore](.dockerignore)
- [website/.dockerignore](website/.dockerignore)
- [website/Dockerfile](website/Dockerfile)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/docs.config.mjs](website/docs.config.mjs)
- [website/public/docs/docs/frameworks/rivet.md](website/public/docs/docs/frameworks/rivet.md)
- [website/public/docs/docs/quickstart.md](website/public/docs/docs/quickstart.md)
- [website/public/images/frameworks/rivet.svg](website/public/images/frameworks/rivet.svg)
- [website/src/components/marketing/registry/RegistryPageClient.tsx](website/src/components/marketing/registry/RegistryPageClient.tsx)
- [website/src/components/marketing/solutions/AgentOSPage.tsx](website/src/components/marketing/solutions/AgentOSPage.tsx)
- [website/src/content/docs/docs/agents/claude.mdx](website/src/content/docs/docs/agents/claude.mdx)
- [website/src/content/docs/docs/agents/codex.mdx](website/src/content/docs/docs/agents/codex.mdx)
- [website/src/content/docs/docs/agents/opencode.mdx](website/src/content/docs/docs/agents/opencode.mdx)
- [website/src/content/docs/docs/agents/pi.mdx](website/src/content/docs/docs/agents/pi.mdx)
- [website/src/content/docs/docs/frameworks/rivet.mdx](website/src/content/docs/docs/frameworks/rivet.mdx)
- [website/src/content/docs/docs/quickstart.mdx](website/src/content/docs/docs/quickstart.mdx)
- [website/src/data/registry.ts](website/src/data/registry.ts)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/internal/marketing-scratch.astro](website/src/pages/internal/marketing-scratch.astro)
- [website/src/pages/registry/[slug].astro](website/src/pages/registry/[slug].astro)
- [website/src/styles/global.css](website/src/styles/global.css)

</details>



The AgentOS documentation website, hosted at [agentos-sdk.dev](https://agentos-sdk.dev), is a static site built using the **Astro** framework [website/astro.config.mjs:1-10](). It utilizes a specialized Rivet documentation theme (`@rivet-dev/docs-theme`) that replaces standard Starlight with a custom implementation designed for the Rivet ecosystem, providing advanced features like interactive code snippets, registry catalogs, and visual consistency [website/docs.config.mjs:1-12]().

## Architecture & Framework

The site is configured as a static multi-page application [website/astro.config.mjs:10](). It leverages several integrations to handle UI components, styling, and technical content:

| Integration | Purpose |
| :--- | :--- |
| `docsTheme(siteConfig)` | The core Rivet documentation engine providing MDX, Shiki syntax highlighting (ayu-dark), and site navigation [website/astro.config.mjs:16](), [website/src/pages/registry/[slug].astro:9-11](). |
| `@astrojs/tailwind` | Utility-first styling with `applyBaseStyles: false` to avoid conflicts with the theme's base layers [website/astro.config.mjs:17](). |
| `vite.optimizeDeps` | Forces React island dependencies (e.g., `framer-motion`, `lucide-react`, `radix-ui`) into a single optimization pass to prevent hydration failures [website/astro.config.mjs:28-90](). |

### Configuration Data Flow

The site's structure is defined in `docs.config.mjs`, which maps AgentOS-specific identity and navigation onto the `SiteConfig` required by the theme [website/docs.config.mjs:1-12]().

```mermaid
graph TD
    subgraph "Configuration Space"
        DC["docs.config.mjs"]
        AC["astro.config.mjs"]
        SR["registry.ts"]
    end

    subgraph "Build Engine"
        DT["@rivet-dev/docs-theme"]
        ASTRO["Astro Static Generator"]
    end

    subgraph "Content Sources"
        MDX["src/content/docs/**/*.mdx"]
        GEN["src/generated/registry.json"]
        EX["/examples/ (Code Snippets)"]
    end

    DC -->|siteConfig| AC
    SR -->|Registry Data| DC
    GEN -->|Auto-generated Software| SR
    AC -->|docsTheme()| DT
    DT -->|Remark/Rehype/Shiki| ASTRO
    ASTRO -->|Renders| MDX
    EX -->|Embedded via CodeSnippet| MDX
```
**Sources:** [website/astro.config.mjs:13-16](), [website/docs.config.mjs:41-74](), [website/src/data/registry.ts:90-103]()

## Software & Capability Registry

The site includes a dynamic registry at `/registry` that catalogs available agents, software packages, and filesystem plugins [website/src/data/registry.ts:1-32]().

### Data Sources
The registry is a hybrid of curated and generated data:
*   **Generated**: Agent and software entries are automatically extracted from the monorepo's `software/` catalog by `scripts/gen-registry.mjs` and stored in `src/generated/registry.json` [website/src/data/registry.ts:84-90]().
*   **Curated**: Non-package capabilities like "Host Directory" mounts, "S3" plugins, and "Custom Agent" guides are manually defined in `src/data/registry.ts` [website/src/data/registry.ts:105-225]().

### Detail Page Generation
The registry uses Astro's `getStaticPaths` to generate individual detail pages for every entry that is not marked as `external` [website/src/pages/registry/[slug].astro:13-22](). These pages dynamically generate TypeScript usage examples based on the entry type (e.g., `isSoftware`, `isSandboxExt`, `isAvailableAgent`) [website/src/pages/registry/[slug].astro:78-146]().

**Sources:** [website/src/data/registry.ts:3-82](), [website/src/pages/registry/[slug].astro:35-58]()

## Content Structure

The documentation navigation is organized into logical groups within the `sitemap` to guide users from basic concepts to advanced orchestration [website/docs.config.mjs:74-200]().

*   **General**: Quickstart [website/src/content/docs/docs/quickstart.mdx:1-72](), Crash Course, and Inspector guides.
*   **Agent**: Deep dives into Pi, ClaudeCode, Codex, and OpenCode [website/src/content/docs/docs/agents/opencode.mdx:1-80](), plus session and approval lifecycle details.
*   **Orchestration**: AI-generated apps, multiplayer synchronization, and durable workflows [website/src/pages/index.astro:95-181]().
*   **Operating System**: Detailed reference for Filesystem, Networking (SSRF protection), and Permissions [website/docs.config.mjs:151-160]().

**Sources:** [website/docs.config.mjs:81-160](), [website/src/content/docs/docs/quickstart.mdx:63-98]()

## Deployment & Build Pipeline

The site is deployed via a multi-stage Dockerfile, optimized for minimal build context and static performance [website/Dockerfile:1-8]().

### Docker Build Stages
1.  **Build Stage (`node:22-alpine`)**:
    *   Clones the `@rivet-dev/docs-theme` at a pinned `DOCS_THEME_SHA` [website/Dockerfile:15-23]().
    *   Generates vendored icons and components [website/Dockerfile:25-27]().
    *   Copies the `website/` source and the `packages/agentos` source (required for TypeDoc API generation) [website/Dockerfile:29-32]().
    *   Copies the `examples/` directory so `<CodeSnippet>` components can embed real source code [website/Dockerfile:33-35](), [.dockerignore:23-26]().
2.  **Runtime Stage (`caddy:alpine`)**:
    *   Serves the static `/app/dist` directory [website/Dockerfile:46-47]().
    *   Uses a custom `Caddyfile` to canonicalize directory requests (e.g., `/api` -> `/api/`) to ensure relative asset resolution works correctly [website/Dockerfile:53-68]().

```mermaid
graph TD
    subgraph "Docker Build Context"
        WBS["website/"]
        AGS["packages/agentos/"]
        EXS["examples/"]
    end

    subgraph "Stage 1: Build"
        THEME["git clone docs-theme"]
        TYPEDOC["TypeDoc (API Gen)"]
        ASTRO_B["pnpm build"]
    end

    subgraph "Stage 2: Serve"
        CADDY["Caddy Server"]
        CONF["Caddyfile (Trailing Slash Logic)"]
    end

    WBS & AGS & EXS -->|COPY| THEME
    THEME --> TYPEDOC
    TYPEDOC --> ASTRO_B
    ASTRO_B -->|dist/| CADDY
    CONF --> CADDY
```

**Sources:** [website/Dockerfile:9-79](), [.dockerignore:1-31]()

---

# Page: Glossary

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