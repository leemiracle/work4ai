<!-- source: DeepWiki mcp.deepwiki.com · repo strukto-ai/mirage · page 6 TypeScript SDK · fetched 2026-11-16 -->

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/home/setup/runtime/sandbox/e2b.mdx](docs/home/setup/runtime/sandbox/e2b.mdx)
- [docs/images/daytona-logo.svg](docs/images/daytona-logo.svg)
- [docs/images/docker-logo.svg](docs/images/docker-logo.svg)
- [docs/images/e2b-logo.svg](docs/images/e2b-logo.svg)
- [docs/python/runtime/sandbox/daytona.mdx](docs/python/runtime/sandbox/daytona.mdx)
- [docs/python/runtime/sandbox/docker.mdx](docs/python/runtime/sandbox/docker.mdx)
- [docs/python/runtime/sandbox/e2b.mdx](docs/python/runtime/sandbox/e2b.mdx)
- [docs/python/runtime/sandbox/sandlock.mdx](docs/python/runtime/sandbox/sandlock.mdx)
- [docs/python/runtime/sandbox/smolvm.mdx](docs/python/runtime/sandbox/smolvm.mdx)
- [docs/typescript/agents/dsh.mdx](docs/typescript/agents/dsh.mdx)
- [docs/typescript/runtime/sandbox/e2b.mdx](docs/typescript/runtime/sandbox/e2b.mdx)
- [examples/typescript/package.json](examples/typescript/package.json)
- [integ/fixtures/runtime/e2b_browser.ts](integ/fixtures/runtime/e2b_browser.ts)
- [integ/package.json](integ/package.json)
- [integ/runtime/e2b.ts](integ/runtime/e2b.ts)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [typescript/package.json](typescript/package.json)
- [typescript/packages/agents/package.json](typescript/packages/agents/package.json)
- [typescript/packages/browser/package.json](typescript/packages/browser/package.json)
- [typescript/packages/browser/src/index.test.ts](typescript/packages/browser/src/index.test.ts)
- [typescript/packages/browser/src/index.ts](typescript/packages/browser/src/index.ts)
- [typescript/packages/cli/package.json](typescript/packages/cli/package.json)
- [typescript/packages/core/package.json](typescript/packages/core/package.json)
- [typescript/packages/dsh/cordis.patch.yml](typescript/packages/dsh/cordis.patch.yml)
- [typescript/packages/dsh/package.json](typescript/packages/dsh/package.json)
- [typescript/packages/dsh/src/fs.test.ts](typescript/packages/dsh/src/fs.test.ts)
- [typescript/packages/dsh/src/fs.ts](typescript/packages/dsh/src/fs.ts)
- [typescript/packages/dsh/src/index.ts](typescript/packages/dsh/src/index.ts)
- [typescript/packages/dsh/src/integration.test.ts](typescript/packages/dsh/src/integration.test.ts)
- [typescript/packages/dsh/src/service.ts](typescript/packages/dsh/src/service.ts)
- [typescript/packages/dsh/src/spill-store.test.ts](typescript/packages/dsh/src/spill-store.test.ts)
- [typescript/packages/dsh/src/spill-store.ts](typescript/packages/dsh/src/spill-store.ts)
- [typescript/packages/dsh/tsup.config.ts](typescript/packages/dsh/tsup.config.ts)
- [typescript/packages/node/package.json](typescript/packages/node/package.json)
- [typescript/packages/node/src/index.ts](typescript/packages/node/src/index.ts)
- [typescript/packages/opencode/package.json](typescript/packages/opencode/package.json)
- [typescript/packages/server/package.json](typescript/packages/server/package.json)
- [typescript/pnpm-lock.yaml](typescript/pnpm-lock.yaml)

</details>



The Mirage TypeScript SDK is a monorepo-based collection of packages crafted to enable a unified virtual filesystem (VFS) and comprehensive toolset for AI agents and applications in the JavaScript/TypeScript ecosystem. This SDK parallels the Python implementation in core concepts but tailors specific runtime environments, agent integrations, and tooling to JavaScript targets such as Node.js and Browser.

The entire TypeScript SDK resides under the `typescript/` directory in the repository and is managed using `pnpm` to orchestrate multiple interdependent packages [typescript/package.json:5-5](), [typescript/pnpm-lock.yaml:1-7]().

---

## Monorepo Package Overview

The SDK composes multiple specialized packages located under `typescript/packages/`, each with a focused scope and deployment environment:

| Package                                 | Purpose                                           | Target Environment |
|----------------------------------------|-------------------------------------------------|--------------------|
| `@struktoai/mirage-core`               | Runtime-agnostic core VFS logic, shell parsing, command registry, types, and workspace kernel primitives. | Universal (Isomorphic) [typescript/packages/core/package.json:2-4]()   |
| `@struktoai/mirage-node`               | Node.js-specific bindings and resources including Disk, Redis, FUSE integration, and native Fs monkey patching. | Node.js [typescript/packages/node/package.json:2-4]()                |
| `@struktoai/mirage-browser`            | Browser- and WebWorker-safe resource implementations and generated API clients for remote server access. | Browsers/WebWorkers [typescript/packages/browser/package.json:2-4]()   |
| `@struktoai/mirage-agents`             | Agent framework adapters for Vercel AI SDK, LangChain, Mastra, OpenAI, Pi, OpenCode, and Claude Agent SDKs. | Universal [typescript/packages/agents/package.json:2-4]()             |
| `@struktoai/mirage-cli`                | Command-line interface implementing Mirage workspace management commands, mirroring Python CLI for a Node.js environment. | Node.js CLI [typescript/packages/cli/package.json:2-4]()              |
| `@struktoai/mirage-server`             | Fastify-based REST API server offering a remote HTTP-accessible Mirage workspace interface. | Node.js (server) [typescript/packages/server/package.json:2-4]()     |
| `@struktoai/mirage-dsh`                | DeepSeek Harness Cordis plugin exposing MirageFileSystem and MirageShellExecutor to the DSH context. | Node.js / DSH [typescript/packages/dsh/package.json:2-4]()            |

---

## Natural Language Space to Code Entity Space Mapping

To better understand how user intentions in natural language link to the code entities in the SDK, the following diagrams illustrate key workflows and package responsibilities.

### Diagram 1: User Intent to Core Execution in Mirage Core and Node

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List files in a mounted resource (e.g., S3)"]
        B["Run a bash script inside a workspace"]
        C["Query workspace state or snapshot"]
    end

    subgraph "Code Entity Space"
        A --> D["Workspace.execute('ls command')"]
        B --> E["WorkspaceRunner.run()"]
        C --> F["Workspace.get_state()"]
        D --> G["ShellParser (web-tree-sitter)"]
        G --> H["OpsRegistry.dispatch()"]
    end

    subgraph "@struktoai/mirage-node Integration"
        H --> I["S3Resource (resource implementation)"]
        H --> J["DiskResource (local FS)"]
        I --> K["@aws-sdk/client-s3 (S3 SDK)"]
    end
```

### Diagram 2: Agent Frameworks Integration to Mirage Providers

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Use Mirage tools in Vercel AI SDK"]
        B["Integrate Mirage as filesystem in DeepSeek Harness (DSH)"]
    end

    subgraph "Code Entity Space (Adapters & Plugins)"
        A --> C["@struktoai/mirage-agents/vercel"]
        B --> D["@struktoai/mirage-dsh (MirageService)"]
        C --> E["mirageTools() - expose Mirage workspace commands"]
        D --> F["MirageFileSystem (ctx.fs) and MirageShellExecutor (ctx.shell)"]
    end

    subgraph "Core Kernel"
        E --> G["@struktoai/mirage-core (Workspace)"]
        F --> G
    end
```

Sources:  
[typescript/packages/core/package.json:2-4](), [typescript/packages/node/src/index.ts:19-22](), [typescript/packages/agents/package.json:2-4](), [typescript/packages/dsh/package.json:2-4]()

---

## Package Selection Guide

Choosing the right package depends on your deployment environment, integration needs, and development goals:

- **For Core Development and Customization:**  
  Use `@struktoai/mirage-core` to build new resources, extend the runtime-agnostic shell and VFS kernel without Node or browser environment constraints. [typescript/packages/core/src/index.ts:15-18]()

- **For Node.js Backend or Desktop Applications:**  
  Use `@struktoai/mirage-node` to leverage full platform features including local disk mounts, Redis cache, FUSE integration, and external cloud storage resource implementations. [typescript/packages/node/src/index.ts:19-22](), [typescript/packages/node/src/index.ts:62-63]()

- **For Frontend or Browser-based Applications:**  
  Choose `@struktoai/mirage-browser` for in-browser runtime-safe mounts like OPFS, along with generated API clients for server-based Mirage interactions. [typescript/packages/browser/src/index.ts:1-20]()

- **For Agent Framework Integrations:**  
  Use `@struktoai/mirage-agents` to quickly marshal Mirage workspaces as tools accessible from Vercel AI SDK, LangChain, Mastra, OpenAI, Pi, or OpenCode. [typescript/packages/agents/package.json:44-75]()

- **For Command-line and Server Management:**  
  Use `@struktoai/mirage-cli` for local CLI tooling to manage, snapshot, and execute in workspaces, and `@struktoai/mirage-server` to run Mirage as a RESTful remote service. [typescript/packages/cli/package.json:2-4](), [typescript/packages/server/package.json:2-4]()

- **For DeepSeek Harness Plugin Users:**  
  Use `@struktoai/mirage-dsh` to integrate Mirage as the filesystem and shell executor within DSH Cordis plugins for advanced agent orchestration. [typescript/packages/dsh/package.json:2-4]()

---

## Core Primitives: `@struktoai/mirage-core` {#6.1}

The `mirage-core` package forms the universal backbone of all Mirage SDK implementations. It contains runtime-independent primitives essential for the virtual filesystem and shell runtime logic:

- **Workspace Class:** Manages mount points, resource lifecycles, shells, command dispatch, and session state [typescript/packages/core/src/index.ts:98-98]().
- **Resource Base Classes:** The base `Resource` interface, concrete `RAMResource` implementations, and the `OpsRegistry` command dispatch mechanism [typescript/packages/core/src/index.ts:45-64]().
- **Shell Parsing:** Uses WASM-based `web-tree-sitter` for parsing bash commands, AST walking, and expansions [typescript/packages/core/package.json:77-80]().
- **Standard Types:** Core types for `PathSpec` (describing file or directory locations), `FileStat` (metadata), `MountMode` (read/write/exec semantics), and `ConsistencyPolicy` for cache coherence [typescript/packages/core/src/index.ts:78-90]().
- **Command Registry:** Command registration and override mechanisms enabling Unix-like commands as well as resource-specific ones.

This package maintains no dependencies on Node.js built-ins, making it suitable for usage in any JavaScript environment.

For comprehensive details, see [@struktoai/mirage-core](#6.1).

---

## Environment-specific Runtime Packages: Node & Browser {#6.2}

The `mirage-core` package defines the conceptual runtime, but the actual environment-dependent bindings reside in the `mirage-node` and `mirage-browser` packages:

### @struktoai/mirage-node

Targeted for Node.js environments, this package provides:

- **Complete Resource Set:** Local disk resources (`DiskResource`), Redis-backed caches, S3 and various cloud storage resources, Databricks volumes, and more [typescript/packages/node/src/index.ts:19-94]().
- **FUSE Support:** A native FUSE filesystem (`MirageFS`) and `FuseManager` to expose Mirage workspaces as native filesystems on macOS/Linux [typescript/packages/node/src/index.ts:62-63]().
- **fs_monkey Shim:** Patches native Node fs calls to redirect transparently to Mirage FS [typescript/packages/node/src/index.ts:46-46]().

This package requires Node.js versions `>=20.18.1` and is typically used in standalone backend services, CLI tools, or agent servers.

### @struktoai/mirage-browser

Optimized for browser and WebWorker environments, it offers:

- **Browser-safe Resources:** Implementations compatible with browser capabilities such as OPFS or serverless Neon [typescript/packages/browser/src/index.ts:1-20]().
- **API Clients:** Generated strongly-typed clients to communicate with remote Mirage servers, enabling hybrid local-remote interactions.

Use this package when embedding Mirage capabilities into front-end applications or browser-based agent runtimes.

For detailed information, see [@struktoai/mirage-node & @struktoai/mirage-browser](#6.2).

---

## CLI & Server Tools {#6.3}

The TypeScript SDK also includes full-featured command-line and server packages:

- **`@struktoai/mirage-cli`**: A Node-based CLI implementing workspace commands such as mounting, snapshotting, session management, and execution. It mirrors functionality from the Python CLI, runnable via `pnpm mirage` [typescript/packages/cli/package.json:2-4](), [typescript/package.json:16-16]().
- **`@struktoai/mirage-server`**: A REST API server built with Fastify exposing workspace state, managing sessions, and controlling versioned asks remotely. Provides authentication middleware and lifecycle control [typescript/packages/server/package.json:2-4]().

These packages enable CLI tooling workflows and remote agent coordination scenarios.

For usage and details, see [@struktoai/mirage-cli & @struktoai/mirage-server](#6.3).

---

## Agent & Plugin Integrations {#6.4}

Mirage supports first-class integration with modern AI agent frameworks and extensions:

- **`@struktoai/mirage-agents`** exposes adapters to Vercel AI SDK, LangChain tools, Mastra runtime, OpenAI prompt generator, Pi coding agent, OpenCode plugin, and the Claude AI SDK. This package enables seamless injection of Mirage commands and VFS tooling into agent conversations or pipelines [typescript/packages/agents/package.json:2-4]().
- **`@struktoai/mirage-dsh`** integrates Mirage as a Cordis plugin for [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness). It exposes `MirageService` (workspace owner), `MirageFileSystem` (file operation layer bound to dsh's `ctx.fs`), `MirageShellExecutor` (bash shell interface as `ctx.shell`), and the `MirageSpillStore` for artifact spillover persistence [typescript/packages/dsh/package.json:2-4]().

This enables advanced, sandboxed execution environments where multiple tools share a consistent Mirage workspace.

For in-depth discussion, see [@struktoai/mirage-dsh (DeepSeek Harness)](#6.4).

---

## Shared Abstractions and Architectural Relationships

The SDK enforces uniform architectural patterns and strict types across packages, facilitating consistent development and runtime behavior.

### SDK Package Dependency and Interaction Diagram

```mermaid
graph LR
    subgraph "User Application Layer"
        App["Agent or Application Code"]
    end

    subgraph "SDK Layer"
        Agents["@struktoai/mirage-agents"]
        DSH["@struktoai/mirage-dsh"]
        Node["@struktoai/mirage-node"]
        Browser["@struktoai/mirage-browser"]
        Core["@struktoai/mirage-core"]
    end

    App --> Agents
    App --> DSH
    Agents --> Core
    DSH --> Core
    App --> Node
    App --> Browser
    Node --> Core
    Browser --> Core
    
    subgraph "Infrastructure"
        FS["Local Filesystem (Node)"]
        DB["Databases (Postgres, MongoDB)"]
        S3["Cloud Object Storage (S3, R2, etc)"]
    end
    
    Node --> FS
    Node --> DB
    Browser --> DB
    Core --> S3
```

### Architectural Principles

| Principle              | Description |
|------------------------|-------------|
| Dependency Flow        | Specialized runtime packages (`node`, `browser`) and agent adapter packages depend on the core package only, ensuring clear layering and code reuse. |
| Environment Isolation  | The `core` package avoids all Node-specific or browser-specific dependencies, making it universally portable. |
| Unified CLI and Server | CLI tooling depends on `mirage-server` for remote workspace management and exposes interfaces consistent with Python tooling. |
| Type Safety            | All packages heavily use TypeScript typings and schemas (e.g., `zod`) for configuration and API correctness. |

Sources:  
[typescript/packages/core/package.json:1-111](),  
[typescript/packages/node/package.json:1-140](),  
[typescript/packages/agents/package.json:1-143](),  
[typescript/packages/cli/package.json:1-67](),  
[typescript/packages/server/package.json:1-74](),  
[typescript/packages/dsh/package.json:1-20]()

---

This page provides a high-level overview of the TypeScript SDK layout, key packages, and their roles. For detailed technical documentation on each package, refer to the linked child pages:

- [@struktoai/mirage-core](#6.1) — Core runtime-agnostic primitives and types.
- [@struktoai/mirage-node & @struktoai/mirage-browser](#6.2) — Environment-specific implementations.
- [@struktoai/mirage-cli & @struktoai/mirage-server](#6.3) — CLI and server tooling.
- [@struktoai/mirage-dsh (DeepSeek Harness)](#6.4) — Integration plugin for the DeepSeek Harness agent.

This modular structure enables flexible integration of Mirage's unified VFS and shell across different runtime environments and AI agent ecosystems.

---

