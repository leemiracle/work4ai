<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 3 Core Packages · fetched 2026-11-16 -->

# Core Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This page provides an overview of the primary packages that comprise the Flue framework: `@flue/vite`, `@flue/runtime`, `@flue/cli`, `@flue/sdk`, `@flue/react`, `@flue/opentelemetry`, and the persistence ecosystem including `@flue/postgres`. It covers their roles, dependency relationships, and the v2.0 architecture which centers on the Vite plugin and the `'use agent'` directive.

## Package Overview

The Flue framework is distributed as a set of modular npm packages. In v2.0, Flue transitioned to a Vite-native architecture where agents are plain TypeScript functions marked with the `'use agent'` directive [CHANGELOG.md:16-17]().

| Package | Role | Primary Consumers | Deployment Target |
|---------|------|-------------------|-------------------|
| `@flue/vite` | Vite plugin for agent scanning, virtual modules, and target detection. | Developers | Build-time |
| `@flue/runtime` | Core runtime, hooks (`useModel`, `useTool`), and harness orchestration. | Developers | Node.js, Cloudflare Workers |
| `@flue/cli` | CLI for one-shot runs, scaffolding, and blueprints. | Developers, CI/CD | Local, GitHub Actions |
| `@flue/sdk` | Conversation-scoped client for consuming agent streams. | Frontend Apps | Browser, Node.js |
| `@flue/react` | React hooks for live agent conversation UI. | Frontend Developers | React (Web) |
| `@flue/opentelemetry` | OTel instrumentation for model turns and tool calls. | Developers | Node.js, Cloudflare |
| `@flue/postgres` | Postgres persistence adapter for Node.js targets. | Developers | Node.js, Render |

Sources: [packages/runtime/package.json:1-68](), [packages/vite/package.json:1-21](), [CHANGELOG.md:16-17]()

## Dependency Graph & Code Entity Mapping

The following diagram bridges the high-level package architecture to concrete code entities and workspace dependencies across the repository.

```mermaid
graph TB
    subgraph "External Dependencies"
        VALIBOT["valibot package"]
        PI_AI["@earendil-works/pi-ai package"]
        PI_CORE["@earendil-works/pi-agent-core package"]
    end
    
    subgraph "Core Packages"
        VITE["@flue/vite package"]
        RUNTIME["@flue/runtime package"]
        CLI["@flue/cli package"]
        SDK["@flue/sdk package"]
        REACT["@flue/react package"]
    end

    subgraph "Persistence Adapters"
        PG["@flue/postgres package"]
    end
    
    VITE -->|"workspace:*"| RUNTIME
    CLI -->|"workspace:*"| RUNTIME
    CLI -->|"workspace:*"| VITE
    RUNTIME -->|"dependencies"| PI_AI
    RUNTIME -->|"dependencies"| PI_CORE
    RUNTIME -->|"dependencies"| VALIBOT
    SDK -->|"dependencies"| DS_CLIENT["@durable-streams/client"]
    REACT -->|"peerDependencies"| SDK
    PG -->|"workspace:*"| RUNTIME
```
*Figure: Dependency relationships across Flue packages.*

**Dependency Relationships**

- **`@flue/runtime`** is the foundational package. It defines the agent hook model and the `Session` execution engine. It depends on `@earendil-works/pi-ai` and `@earendil-works/pi-agent-core` for LLM and agent primitives [packages/runtime/package.json:86-88]().
- **`@flue/vite`** handles the build-time transformation of agent modules. It scans for the `'use agent'` directive and generates virtual modules like `virtual:flue/agents` and `virtual:flue/server` [CHANGELOG.md:16-17](), [packages/vite/package.json:37-44]().
- **`@flue/sdk`** provides the `createFlueClient` interface, depending on `@durable-streams/client` for offset-based conversation streaming [packages/sdk/package.json:29-31]().
- **Persistence Adapters** implement the `PersistenceAdapter` interface defined in `@flue/runtime/adapter` [packages/runtime/package.json:17-20]().

Sources: [packages/runtime/package.json:86-96](), [packages/cli/package.json:30-32](), [packages/sdk/package.json:29-31](), [packages/vite/package.json:37-44]()

## Package Entry Points & Subpath Exports

Flue uses specialized entry points to separate environment-specific logic (Node vs Cloudflare) and layer-specific logic (Hooks vs Routing).

```mermaid
graph LR
    subgraph "Runtime Subpath Exports"
        R_ROOT["@flue/runtime export ."]
        R_ROUTING["@flue/runtime export ./routing"]
        R_NODE["@flue/runtime export ./node"]
        R_CF["@flue/runtime export ./cloudflare"]
        R_ADAPTER["@flue/runtime export ./adapter"]
        R_CF_AI["@flue/runtime export ./cloudflare/workers-ai"]
    end
    
    subgraph "Code Entities"
        USE_MODEL["useModel()"]
        CREATE_ROUTER["createAgentRouter()"]
        LOCAL_SB["local()"]
        CF_SB["cloudflareSandbox()"]
        P_INTERFACE["PersistenceAdapter"]
        CF_PROV["cloudflareBindingProvider()"]
    end
    
    R_ROOT -->|"defines"| USE_MODEL
    R_ROUTING -->|"defines"| CREATE_ROUTER
    R_NODE -->|"defines"| LOCAL_SB
    R_CF -->|"defines"| CF_SB
    R_ADAPTER -->|"defines"| P_INTERFACE
    R_CF_AI -->|"defines"| CF_PROV
```
*Figure: Subpath exports mapping to runtime code entities.*

**Export Structure**

| Package | Export Path | Primary Purpose |
|---------|-------------|-----------------|
| `@flue/runtime` | `.` | Main hooks (`useModel`, `useTool`, `useSandbox`), `setProvider`, and `instrument` [packages/runtime/package.json:12-16](). |
| `@flue/runtime` | `./routing` | `createAgentRouter` and `createChannelRouter` for mounting in `app.ts` [packages/runtime/package.json:21-24](). |
| `@flue/runtime` | `./node` | Node-only utilities like `local()` sandbox and storage adapters [packages/runtime/package.json:49-52](). |
| `@flue/runtime` | `./cloudflare` | Cloudflare-specific `cloudflareSandbox()` and `extend()` [packages/runtime/package.json:41-44](). |
| `@flue/runtime` | `./cloudflare/workers-ai` | `cloudflareBindingProvider()` for Workers AI [packages/runtime/package.json:65-68](). |
| `@flue/runtime` | `./adapter` | Base types for building custom persistence adapters [packages/runtime/package.json:17-20](). |
| `@flue/vite` | `.` | The `flue()` Vite plugin and `flueWorkerConfig()` [packages/vite/package.json:12-16](). |

Sources: [packages/runtime/package.json:12-69](), [packages/vite/package.json:12-21]()

## Package Deep Dives

### @flue/vite (#3.1)
The build system. It scans for the `'use agent'` directive, derives agent identities from function names (or `agentName` statics), and generates virtual modules (`virtual:flue/app`, `virtual:flue/db`, `virtual:flue/agents`). It auto-detects Cloudflare targets when the `@cloudflare/vite-plugin` is present.

For details, see [@flue/vite](#3.1).

Sources: [packages/vite/package.json:1-57](), [CHANGELOG.md:16-17]()

### @flue/runtime (#3.2)
The core engine. It manages the agent loop and durable submission lifecycle. Includes the session execution engine, compaction logic, and updates for `enforce_deadline` coordination and `streamIdleTimeoutMs` for Workers AI [CHANGELOG.md:41-42]().

For details, see [@flue/runtime](#3.2).

Sources: [packages/runtime/package.json:1-105](), [CHANGELOG.md:41-42]()

### @flue/cli (#3.3)
The developer toolkit. Provides the `flue` binary. While `flue dev` and `flue build` are removed in favor of Vite, the CLI handles `flue run` for transport-free local execution, `flue init` for scaffolding, and `flue add` for fetching blueprints [packages/cli/package.json:12-14](), [CHANGELOG.md:16-17]().

For details, see [@flue/cli](#3.3).

Sources: [packages/cli/package.json:1-49](), [CHANGELOG.md:16-17]()

### @flue/sdk (Client SDK) (#3.4)
The conversation-scoped client. Used to `send()` messages (returning a `submissionId`), `wait()` for settlement, and `observe()` live updates. The client is now instantiated per-conversation URL rather than deployment-wide [packages/sdk/package.json:12-19]().

For details, see [@flue/sdk (Client SDK)](#3.4).

Sources: [packages/sdk/package.json:1-38]()

### @flue/react (#3.5)
React integration. Provides the `useFlueAgent` hook for building chat interfaces with support for `FlueConversationPart` types (text, reasoning, tool-call, file, data). It handles SSR by remaining dormant for relative URLs on the server.

For details, see [@flue/react](#3.5).

Sources: [packages/sdk/package.json:1-38]()

### @flue/opentelemetry (#3.6)
Observability. Uses `createOpenTelemetryInstrumentation()` to map `FlueEvent` streams to spans. Supports structural in-band truncation and content redaction via transform hooks.

For details, see [@flue/opentelemetry](#3.6).

Sources: [packages/runtime/package.json:37-40]()

### @flue/postgres & Persistence Adapters (#3.7)
The persistence layer. Defines the `PersistenceAdapter` interface. Includes specialized adapters like `@flue/postgres` (Node-only) and handles the schema versioning policy via the `flue_meta` table.

For details, see [@flue/postgres & Other Persistence Adapters](#3.7).

Sources: [packages/runtime/package.json:17-20]()

## Build System & Distribution

All packages are bundled using `tsdown` [packages/cli/package.json:25](), [packages/sdk/package.json:25](), [packages/runtime/package.json:81](), [packages/vite/package.json:31](). The framework leverages Vite's plugin system to handle multi-target deployments, allowing the same agent code to run on a local machine via CLI, a Node.js server, or a Cloudflare Worker. Node.js targets require `>=22.19.0` [packages/runtime/package.json:77-79](), [packages/cli/package.json:20-22]().

Sources: [packages/runtime/package.json:77-81](), [packages/cli/package.json:20-25](), [packages/sdk/package.json:24-25](), [packages/vite/package.json:31-31]()

---

