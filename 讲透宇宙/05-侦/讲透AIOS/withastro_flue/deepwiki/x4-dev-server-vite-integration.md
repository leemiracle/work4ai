<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · extra page Dev Server & Vite Integration · fetched 2026-11-16 -->

# Dev Server & Vite Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/src/content/docs/cli/docs.md](apps/docs/src/content/docs/cli/docs.md)
- [apps/docs/src/content/docs/cli/overview.md](apps/docs/src/content/docs/cli/overview.md)
- [apps/docs/src/content/docs/cli/run.md](apps/docs/src/content/docs/cli/run.md)
- [packages/vite/src/agent-scan.ts](packages/vite/src/agent-scan.ts)
- [packages/vite/src/markdown-import-plugin.ts](packages/vite/src/markdown-import-plugin.ts)

</details>



## Purpose and Scope

This page details the integration between Flue and Vite, focusing on how the `flue()` plugin (`@flue/vite`) operates during development and production builds. It covers the watch-and-rebuild loop, `'use agent'` change detection, configuration resolution via `flue.config.*`, target build outputs for Node.js (`dist/server.mjs`, `dist/app.mjs`) and Cloudflare (`wrangler deploy`), provider bundle tree-shaking, and transport-free execution using `flue run`.

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-14](), [packages/vite/package.json:2-2]()

## Configuration & Discovery

Flue project configuration is managed via an optional `flue.config.*` file at the project root, inline options passed directly to the `flue()` Vite plugin, and resolved programmatically through `@flue/runtime/config`.

### `defineConfig()` and Discovery

The project configuration file exports an object defined with `defineConfig`:

```ts
import { defineConfig } from '@flue/runtime/config';

export default defineConfig({
  target: 'node',
});
```

The configuration file is discovered in the project root using a strict priority order (first match wins):
1. `flue.config.ts`
2. `flue.config.mts`
3. `flue.config.mjs`
4. `flue.config.js`
5. `flue.config.cjs`
6. `flue.config.cts`

The configuration module is evaluated via Node's native dynamic `import()` without Vite transforms. TypeScript config files rely on Node's native type-stripping loader (requiring Node ≥ 22.19 or ≥ 23.6).

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-57]()

### Configuration Fields

`FlueConfig` accepts the following properties:
- `target`: Build target, either `'node'` or `'cloudflare'`. Defaults to auto-detection from the Vite plugin array.
- `app`: Path to the application entry route map (`app.ts`).
- `db`: Path to the persistence entry (`db.ts`) for Node.
- `cloudflare`: Path to non-HTTP Cloudflare handlers entry (`cloudflare.ts`).
- `agents`: Glob narrowing the `'use agent'` scan scope.
- `providers`: List of provider IDs to include for tree-shaking (e.g., `['anthropic', 'openai']`).
- `tracing`: Boolean flag for telemetry.

Sources: [apps/docs/src/content/docs/reference/configuration.md:68-125]()

## The Vite Plugin & Watch-and-Rebuild Loop

The `flue()` Vite plugin manages development and build behaviors, integrating tightly with `vite dev` and `vite build`.

### Watch-and-Rebuild Tiers

1. **Configuration Tier**: Monitors `flue.config.*` using `@flue/runtime/config`. Changes trigger a full Vite server restart.
2. **'use agent' Tier**: Scans files for the `'use agent'` directive via `scanAgents()` [packages/vite/src/agent-scan.ts:49-69](). Adding or removing agents updates the active agent set dynamically via Vite's HMR/module graph without full restarts.
3. **Environment Tier**: Loads `.env`, `.env.local`, `.env.development`, and `.dev.vars` (for Cloudflare local bindings) automatically.

Sources: [apps/docs/src/content/docs/reference/configuration.md:10-13](), [packages/vite/src/agent-scan.ts:49-69]()

### Dev Flow Architecture

Title: "Dev Server Architecture and Agent Scanning Loop"
```mermaid
graph TD
    subgraph "Vite_Plugin_Scope [@flue/vite]"
        SCAN["scanAgents()"]
        TRANSFORM["markdownImportPlugin()"]
        VIRTUAL["VirtualModuleGenerator"]
    end

    subgraph "Dev_Server [vite dev]"
        HMR["ViteHmrEngine"]
        ENV["EnvLoader"]
        WATCH["FileWatcher"]
    end

    subgraph "Target_Execution"
        NODE["NodeServer [dist/server.mjs]"]
        CF["CloudflareWorker [wrangler dev]"]
    end

    WATCH -->|"FileChange"| SCAN
    SCAN -->|"UpdateAgentSet"| VIRTUAL
    VIRTUAL --> HMR
    ENV --> NODE
    ENV --> CF
    TRANSFORM -->|"markdownImportPlugin()"| VIRTUAL
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:7-14](), [packages/vite/src/markdown-import-plugin.ts:53-65]()

## Target Build Pipelines

Flue supports two primary build targets, auto-detected or specified via `target`.

### Node.js Target Output
The Node target builds via `vite build` to emit:
- `dist/server.mjs`: A self-starting entry point listening on `PORT`.
- `dist/app.mjs`: A non-listening chunk containing the Hono application route map for external embedding.
Persistence is resolved via `db.ts` or falls back to an embedded SQLite configuration.

Sources: [apps/docs/src/content/docs/reference/configuration.md:86-103]()

### Cloudflare Target Output
The Cloudflare target requires `flue()` alongside `@cloudflare/vite-plugin`.
- **Durable Objects**: Generates one Durable Object class per discovered agent (e.g., `Flue<PascalName>Agent`), requiring Durable Object SQLite and migration updates.
- **Wrangler Integration**: `flueWorkerConfig()` merges bindings and migrations into `wrangler.jsonc` in-memory.
- **Tree-Shaking**: The `providers` option restricts imported provider modules from `@earendil-works/pi-ai/providers/<id>` to stay within worker bundle limits.

Sources: [apps/docs/src/content/docs/reference/configuration.md:122-125]()

## Transport-Free Execution: `flue run`

`flue run` provides a local, server-free module execution mode for CLI tasks and testing.

```bash
flue run <path> --message <text> [--name <agent>] [--id <id>] [--data <json>] [--uid <uid> | --new] [--env <path>] [--json]
```

- **Execution Model**: Loads and compiles *only* the target agent module. It never loads `app.ts` or initializes an HTTP server [apps/docs/src/content/docs/cli/run.md:13-18]().
- **Persistence**: Resolves via project `db.ts` if available, or falls back to a project-local cache database at `node_modules/.cache/flue/run.db` [apps/docs/src/content/docs/cli/run.md:17-18]().
- **Output Streaming**: Streams operational logs and tool activity to `stderr`, while final replies or structured JSON envelopes (via `--json`) print to `stdout` [apps/docs/src/content/docs/cli/run.md:33-47]().

Sources: [apps/docs/src/content/docs/cli/run.md:1-54]()

## Code Entity Map

Title: "Code Entity Relationships across Vite Plugin, Runtime Config, and CLI Run"
```mermaid
graph LR
    subgraph "Vite_Plugin [@flue/vite]"
        FLUE_PLUGIN["flue()"]
        WORKER_CONFIG["flueWorkerConfig()"]
        SCAN_AGENTS["scanAgents()"]
    end

    subgraph "Runtime_Config [@flue/runtime/config]"
        DEFINE_CONFIG["defineConfig()"]
        RESOLVE_CONFIG["resolveFlueConfig()"]
    end

    subgraph "CLI_Execution [@flue/cli]"
        FLUE_RUN["flue run <path>"]
        RUN_DB["CacheDB [node_modules/.cache/flue/run.db]"]
    end

    subgraph "Persistence_Layer"
        DB_TS["src/db.ts"]
        SQLITE["sqlite()"]
    end

    FLUE_PLUGIN --> SCAN_AGENTS
    DEFINE_CONFIG --> RESOLVE_CONFIG
    FLUE_RUN --> RUN_DB
    FLUE_RUN --> DB_TS
    WORKER_CONFIG -->|"Generates"| DO_CLASS["Flue<PascalName>Agent"]
```

Sources: [apps/docs/src/content/docs/reference/configuration.md:19-32](), [apps/docs/src/content/docs/cli/run.md:15-18](), [packages/vite/src/agent-scan.ts:49-87]()

---

