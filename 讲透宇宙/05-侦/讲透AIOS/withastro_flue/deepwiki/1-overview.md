<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/hello-world/src/agents/session-test.ts](examples/hello-world/src/agents/session-test.ts)
- [examples/hello-world/src/app.ts](examples/hello-world/src/app.ts)
- [knip.json](knip.json)
- [package.json](package.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/terminal.ts](packages/cli/src/lib/terminal.ts)
- [packages/runtime/README.md](packages/runtime/README.md)
- [packages/runtime/package.json](packages/runtime/package.json)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/package.json](packages/sdk/package.json)
- [packages/vite/package.json](packages/vite/package.json)

</details>



This page introduces the Flue repository: a TypeScript framework for building and deploying **autonomous AI agents**. Flue provides a structured way to pair AI models with isolated execution environments, enabling agents to safely execute code, manage filesystems, and perform work across Node.js and Cloudflare Workers.

---

## The Flue Formula: Agent = Function + Hooks + Harness

Flue v2.0 introduces a redesigned architecture where agents are plain TypeScript functions. The core formula defines an agent's capabilities through a composition of hooks within a standard function body, executed within a durable harness [README.md:14-32]().

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Function** | The entrypoint marked with the `'use agent'` directive. | `export function Triage()` [README.md:7-16]() |
| **Hooks** | Composable primitives for models, sandboxes, tools, and skills. | `useModel`, `useSandbox`, `useTool` [README.md:8-8]() |
| **Harness** | The runtime execution engine that manages turns and durability. | `FlueHarness` (internal) [packages/runtime/package.json:87-87]() |

### Key v2.x Model & Architectural Shifts
- **Vite Plugin Model**: Flue is built around `@flue/vite`. Commands like `flue dev` and `flue build` are replaced by standard `vite dev` and `vite build` with the `flue()` plugin [CHANGELOG.md:16-16]().
- **Plain Functions & Directive**: Agents are plain TypeScript functions exported from agent modules, identified via the `'use agent'` directive [README.md:7-16]().
- **Explicit Routing**: File-based routing is removed. Routes are explicitly defined and mounted in `src/app.ts` using `createAgentRouter()` [CHANGELOG.md:17-17]().
- **Slimmed CLI**: The CLI binary (`flue`) is focused on `run`, `init`, `add`, `update`, and `docs` [packages/cli/package.json:12-14]().
- **Workflows Removed**: Workflows are removed in favor of agents with `defineAction` or `init()` handles [CHANGELOG.md:18-18]().

Sources: [README.md:7-32](), [CHANGELOG.md:16-18](), [packages/cli/package.json:12-14]()

---

## Monorepo Structure

Flue is organized as a pnpm monorepo (`pnpm-workspace.yaml`), containing core packages, persistence adapters, channel integrations, applications, blueprints, examples, and test demos [package.json:6-6]().

### Monorepo Dependency Graph

```mermaid
graph TD
    subgraph "CorePackages"
        RUNTIME["@flue/runtime<br/>packages/runtime"]
        VITE["@flue/vite<br/>packages/vite"]
        CLI["@flue/cli<br/>packages/cli"]
        SDK["@flue/sdk<br/>packages/sdk"]
        REACT["@flue/react<br/>packages/react"]
        OTEL["@flue/opentelemetry<br/>packages/opentelemetry"]
    end

    subgraph "AdaptersAndChannels"
        PG["PersistenceAdapters<br/>packages/postgres"]
        CHANNELS["ChannelPackages<br/>packages/channels"]
    end

    subgraph "AppsAndBlueprints"
        WWW["apps/www<br/>Marketing Site"]
        DOCS["apps/docs<br/>Documentation"]
        BLUEPRINTS["blueprints/<br/>Implementation Guides"]
        EXAMPLES["examples/*<br/>Sample Agents"]
        DEMO["demo/<br/>React Chat"]
    end

    VITE --> RUNTIME
    CLI --> VITE
    CLI --> RUNTIME
    SDK --> RUNTIME
    OTEL --> RUNTIME
    PG --> RUNTIME
    CHANNELS --> RUNTIME
    REACT --> SDK
    EXAMPLES --> VITE
    WWW --> SDK
    DOCS --> RUNTIME
    DEMO --> REACT
```
Sources: [package.json:6-6](), [packages/runtime/package.json:12-68](), [packages/cli/package.json:12-14](), [packages/sdk/package.json:1-31]()

### Repository Layout & Packages
- **`packages/runtime`**: Core engine containing hooks, session execution, and subpaths like `/routing`, `/node`, `/cloudflare`, `/adapter`, `/config`, and `/telemetry` [packages/runtime/package.json:12-68]().
- **`packages/vite`**: Vite plugin for agent scanning, virtual modules, and build orchestration [packages/cli/package.json:31-31]().
- **`packages/cli`**: CLI binary (`flue`) for local execution (`run`), project initialization (`init`), and blueprint management (`add`, `update`, `docs`) [packages/cli/package.json:12-14]().
- **`packages/sdk`**: Conversation-scoped client SDK (`@flue/sdk`) for consuming deployed agent endpoints [packages/sdk/package.json:1-31]().
- **`packages/react`**: React bindings (`@flue/react`) providing hooks like `useFlueAgent` [packages/sdk/package.json:1-31]().
- **`packages/opentelemetry`**: OpenTelemetry tracing instrumentation adapter (`@flue/opentelemetry`) [packages/sdk/package.json:1-31]().
- **Persistence Adapters**: Packages such as `@flue/postgres`, libsql, redis, mongodb, and mysql [README.md:74-74]().
- **Channel Packages**: Dedicated channel packages for platform integrations (Slack, Teams, Discord, GitHub, etc.) [README.md:54-54]().
- **Apps & Blueprints**: Marketing site (`apps/www`), documentation portal (`apps/docs`), implementation blueprints (`blueprints/`), example agents (`examples/`), and interactive demos (`demo/`) [package.json:19-19]().

Sources: [package.json:6-38](), [packages/runtime/package.json:12-68](), [packages/cli/package.json:12-14]()

---

## Execution Targets & Recent Runtime Additions

Flue supports two primary execution targets, auto-detected by the Vite plugin configuration:

| Target | Build Output | Persistence | Sandbox |
| :--- | :--- | :--- | :--- |
| **Node.js** | `dist/server.mjs` | `PersistenceAdapter` (Postgres, SQLite) via `db.ts` | `local()` host access |
| **Cloudflare** | Virtual Worker Entry | One Durable Object per Agent (SQLite) | `cloudflareSandbox()` |

### Code Entity Mapping: Build to Runtime

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["TriageBugReport"]
        INST["ConfigureLocalTools"]
    end

    subgraph "CodeEntitySpace"
        AGENT["Triage()<br/>'use agent'"]
        HOOKS["useModel()<br/>useSandbox(local())"]
        ROUTER["createAgentRouter()"]
        APP["app.ts"]
    end

    subgraph "ExecutionSpace"
        NODE["Node.js<br/>dist/server.mjs"]
        CF["CloudflareWorkers<br/>Durable Objects"]
    end

    PROMPT --> AGENT
    INST --> HOOKS
    AGENT --> ROUTER
    ROUTER --> APP
    APP --> NODE
    APP --> CF
```
Sources: [README.md:7-32](), [packages/runtime/package.json:21-24]()

### Recent Additions & Stability Enhancements
- **`idempotencyKey` Deduplication**: Incoming submissions support deduplication via explicit idempotency keys, generating `sub_ik_` prefixed submission IDs.
- **`@flue/runtime/telemetry` Subpath**: A dedicated telemetry subpath provides shared backend-neutral telemetry and content capture helpers [packages/runtime/package.json:37-40]().
- **Deadline Enforcement**: Introduced the `enforce_deadline` `FlueEvent` operation to mark signaled grace windows and force-settle orphaned or hung submissions [CHANGELOG.md:42-42]().

Sources: [CHANGELOG.md:41-42](), [packages/runtime/package.json:37-40](), [README.md:16-32]()

---

## Next Steps & Child Pages

This is a parent page. For detailed technical information and step-by-step guides, see the corresponding child pages:

- **[Getting Started](#1.1)**: Setup guide covering prerequisites, package installation, Vite configuration, and running your first agent.
- **[Migration Guide (v1 → v2)](#1.2)**: Upgrading instructions from beta to v2.x, covering routing changes, plain function agents, and SDK updates.
- **[Contributing & Repository Workflow](#1.3)**: Monorepo development guidelines, changesets release flow, and CI/CD automation.

Sources: [CHANGELOG.md:16-18](), [package.json:11-27]()

---

