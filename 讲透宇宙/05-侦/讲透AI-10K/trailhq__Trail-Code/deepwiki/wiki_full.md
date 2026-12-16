# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/cli.ts](src/cli.ts)
- [src/engine.ts](src/engine.ts)
- [src/index.ts](src/index.ts)

</details>



Trail-Code (historically known as `graft`) is a local context-graph engine and command-line interface designed to accelerate coding agents (such as Claude Code, Cursor, and Codex) by maintaining a structured, regenerable wiring graph and local markdown context cache [README.md:1-8](). Operating locally with zero required daemons, it bridges the gap between natural language agent prompts and precise codebase structures using deterministic tree-sitter extraction and lexical-structural ranking.

The core engine is orchestrated programmatically via the `Graft` class defined in `src/engine.ts` [src/engine.ts:56-162](), while command-line operations are routed through `src/cli.ts` [src/cli.ts:1-15](). The system requires no external database, persisting its state directly into local directories like `.context/` or `graft/` as linked markdown files and JSON sidecars (`graph.json`, `ask-index.json`).

Title: Natural Language Query to Code Entity Space Mapping
```mermaid
graph TD
    NL["Natural Language Space: \"Where are graph edges resolved?\""] --> CLI["CLI Entrypoint: src/cli.ts"]
    CLI --> Engine["Engine Coordinator: Graft.ask() in src/engine.ts"]
    Engine --> QueryRouter["Retrieval Layer: src/ask/ask.ts"]
    QueryRouter --> CodeSpace["Code Entity Space: resolveEdges() in src/graph/resolve.ts"]
```
Sources: `[src/cli.ts:3-10](), [src/engine.ts:107-119]()`

Title: High-Level Engine Architecture
```mermaid
graph TD
    CLI["CLI Interface: src/cli.ts"] --> Engine["Engine Class: src/engine.ts"]
    Engine --> FS["File System Ingestion: src/ingest/fs.ts"]
    Engine --> Graph["Graph Build Pipeline: src/graph/build.ts"]
    Engine --> Ask["Query & Retrieval: src/ask/ask.ts"]
    Graph --> Tiers["Tree-Sitter Extraction Tiers"]
```
Sources: `[src/cli.ts:11-30](), [src/engine.ts:56-102]()`

---

## 1.1 Getting Started and Installation

Trail-Code can be installed globally via npm or integrated directly into local development workflows [README.md:108-113](). The package exposes binary entrypoints for CLI execution [package.json:36-38](), configures build and test scripts [package.json:45-53](), and handles environment configuration through templates [.env.example:1-67]().

For detailed instructions on installation, binary execution paths (`src/bin/graft.ts`, `src/bin/trail.ts`), postinstall hooks, and environment variable setup (`.env.example`), see [Getting Started and Installation](#1.1).

Sources: `[package.json:36-53](), [.env.example:1-67]()`

---

## 1.2 CLI Command Reference

The command-line interface acts as the primary driver for building graphs, querying code structures, managing agent hooks, and executing workspace operations. Every command is registered and dispatched via `src/cli.ts` [src/cli.ts:1-15](), incorporating pre-action upkeep checks [upkeep.ts:110-111](), global options, legacy argument normalization [src/legacy-args.js](), and an interactive command picker [cli-picker.ts]().

For a complete reference of every subcommand (`build`, `ask`, `skeleton`, `callers`, `blast`, `grep`, `map`, `init`, `mcp`, `viz`, `note`, `learn`, `team`, `check`, `push`, `pull`, `watch`, `workspace`), global options, and interactive menus, see [CLI Command Reference](#1.2).

Sources: `[src/cli.ts:1-15](), [src/ai/providers.ts:7-39]()`

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/pack-trail.mjs](scripts/pack-trail.mjs)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/bin/graft.ts](src/bin/graft.ts)
- [src/engine.ts](src/engine.ts)
- [src/index.ts](src/index.ts)
- [src/telemetry/identity.ts](src/telemetry/identity.ts)
- [src/telemetry/index.ts](src/telemetry/index.ts)
- [src/telemetry/track.ts](src/telemetry/track.ts)
- [test/telemetry-install.test.ts](test/telemetry-install.test.ts)

</details>



### Purpose and Scope
This document covers the technical installation, package distribution, executable bin entrypoints, postinstall lifecycle hooks, build/test toolchains, and environment variable configuration patterns for `@nanonets/graft` (also distributed under `@trailhq/trail`). It details how the engine transitions from an npm package installation into an active local execution environment.

---

### 1. Installation via NPM and Package Layout

The package is configured as an ES module (`"type": "module"`) targeting Node.js `>=20` [package.json:26,54-56]. It bundles native parser bindings and web-tree-sitter modules for multi-language context extraction.

```json
{
  "name": "@nanonets/graft",
  "version": "0.21.1",
  "bin": {
    "graft": "dist/bin/graft.js"
  },
  "engines": {
    "node": ">=20"
  }
}
```
*[package.json:2-3,36-38,54-56]*

```mermaid
graph TD
    UserCmd[""npm install -g @nanonets/graft""] --> NpmEngine[""npm package resolver""]
    NpmEngine --> FetchPkg[""Download tarball & dependencies""]
    FetchPkg --> LinkBin[""Link binary graft -> dist/bin/graft.js""]
    LinkBin --> PostInstall[""Execute scripts/postinstall.mjs""]
    
    subgraph "Code Entity Space"
        PostInstall --> PostInstallScript[""scripts/postinstall.mjs""]
        LinkBin --> BinEntry[""src/bin/graft.ts""]
    end
```
*Title: NPM Installation and Binary Mapping Flow*
*Sources: package.json:1-56, scripts/postinstall.mjs:1-66*

Sources: `package.json` [package.json:1-56], `scripts/postinstall.mjs` [scripts/postinstall.mjs:1-66]

---

### 2. Executable Entrypoints and CLI Bootstrap

The primary command-line interface entrypoint is compiled to `dist/bin/graft.js` from `src/bin/graft.ts`. This bootstrap module resolves runtime flags, handles process interruption signals, and dispatches execution into the core router located in the CLI layer.

Sources: `package.json` [package.json:36-38]

---

### 3. Postinstall Script and Telemetry Integration

Upon installation, `scripts/postinstall.mjs` executes to perform non-blocking adoption tracking and output a CLI welcome prompt [scripts/postinstall.mjs:1-66]. It inspects `package.json` to determine whether it was invoked as `graft` or `trail`, records an anonymous install event if the environment is valid, spawns a detached telemetry flush process, and verifies existing statusline hooks [scripts/postinstall.mjs:1-66].

```mermaid
graph TD
    PostInstallStart[""scripts/postinstall.mjs execution""] --> CheckEnv[""Verify process.env.CI is absent""]
    CheckEnv --> CheckDist[""Verify dist/telemetry/index.js exists""]
    CheckDist --> TrackCall[""Call trackInstallIfNew()""]
    
    subgraph "Code Entity Space"
        TrackCall --> TrackImpl[""src/telemetry/track.ts:trackInstallIfNew""]
        TrackImpl --> IdentityState[""src/telemetry/identity.ts:patchState""]
        TrackInstallIfNew --> SpawnFlush[""Spawn detached _telemetry-flush CLI process""]
    end
    
    SpawnFlush --> PrintNudge[""Log Welcome Nudge to stdout""]
```
*Title: Postinstall Script Execution and Telemetry Flow*
*Sources: scripts/postinstall.mjs:1-66, src/telemetry/track.ts:152-160, src/telemetry/identity.ts:55-59*

Sources: `scripts/postinstall.mjs` [scripts/postinstall.mjs:1-66], `src/telemetry/track.ts` [src/telemetry/track.ts:152-160], `src/telemetry/identity.ts` [src/telemetry/identity.ts:55-59]

---

### 4. Build, Test, and Lifecycle Scripts

Development and compilation tasks are defined as standard npm scripts in `package.json` [package.json:45-53]. These orchestrate TypeScript compilation, viewer bundling, telemetry key stamping, and test suite execution.

| Script Name | Command Definition | Purpose |
| :--- | :--- | :--- |
| `build` | `tsc -p tsconfig.json && tsc -p viewer/tsconfig.json && node scripts/build-viewer.mjs` | Compiles core and viewer codebases and bundles the frontend UI. |
| `dev` | `tsc -p tsconfig.json --watch` | Runs the TypeScript compiler in watch mode for iterative development. |
| `cli` | `tsx src/cli.ts` | Executes the CLI directly via `tsx` without pre-compilation. |
| `test` | `node scripts/run-tests.mjs` | Runs the test suite using the custom test runner. |
| `prepare` | `npm run build && node scripts/stamp-telemetry-key.mjs` | Automatically builds and embeds telemetry keys upon local package preparation. |
| `postinstall` | `node scripts/postinstall.mjs` | Executes post-installation telemetry and welcome messaging. |

Sources: `package.json` [package.json:45-53]

---

### 5. Environment Variables and Configuration Resolution

Graft is vendor-neutral and maps user configuration through environment variables or programmatic config arguments [src/ai/providers.ts:7-16]. The configuration resolver (`resolveConfig`) processes wire format providers, API keys, models, base URLs, and directory overrides [src/ai/providers.ts:76-117].

```typescript
export interface EngineConfig {
  contextDir?: string;
  provider?: ProviderKind;
  apiKey?: string;
  model?: string;
  baseUrl?: string;
  chatModel?: ChatModel;
  synthesizer?: Synthesizer;
  summarizer?: Summarizer;
  cruxSummarizer?: CruxSummarizer;
}
```
*[src/ai/providers.ts:17-39]*

The resolution hierarchy checks explicit options first, falling back to environment variables (`GRAFT_PROVIDER`, `GRAFT_API_KEY`, `GRAFT_MODEL`, `GRAFT_BASE_URL`, `GRAFT_DIR`), followed by legacy OpenRouter or OrcaRouter fallback variables [.env.example:1-48, src/ai/providers.ts:76-117].

Sources: `src/ai/providers.ts` [src/ai/providers.ts:1-118], `.env.example` [.env.example:1-68]

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/cli-epilogue.ts](src/cli-epilogue.ts)
- [src/cli-meta.ts](src/cli-meta.ts)
- [src/cli-picker.ts](src/cli-picker.ts)
- [src/cli.ts](src/cli.ts)
- [src/upkeep-run.ts](src/upkeep-run.ts)
- [src/upkeep.ts](src/upkeep.ts)
- [test/cli-meta.test.ts](test/cli-meta.test.ts)
- [test/cli-picker.test.ts](test/cli-picker.test.ts)
- [test/hosts-plan.test.ts](test/hosts-plan.test.ts)
- [test/legacy-args.test.ts](test/legacy-args.test.ts)
- [test/upkeep.test.ts](test/upkeep.test.ts)

</details>



This page provides full technical documentation for the command-line interface (CLI) exposed by `src/cli.ts` (invoked as either `graft` or `trail`) [src/cli.ts:1-10](). It covers global options, pre-action upkeep and self-maintenance hooks, interactive agent picking, legacy argument handling, and a comprehensive catalog of all exposed commands.

---

## 1. Global Options and Entry Point Mechanics

The CLI engine initializes via a Node.js binary wrapper that loads Commander.js [src/cli.ts:1-13](). Depending on whether the runtime brand is set to `trail` or `graft`, command groups and top-level namespaces adapt dynamically [src/cli.ts:134-142]().

### Dual Branding and Legacy Resolution
Before command parsing occurs, `src/cli.ts` checks the brand context via `brand()` [src/cli.ts:141]() and passes raw arguments through `withLegacyNames()` to seamlessly translate deprecated spellings (such as `graft brain push` $\rightarrow$ `trail push` or `init --brain` $\rightarrow$ `init --trail`) [src/cli.ts:43](), [test/legacy-args.test.ts:1-30]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    CLI_USER["User Input CLI Command"]
    LEGACY_CMD["Deprecated graft brain / --brain"]
    end

    subgraph "Code Entity Space"
    ENTRY["src/bin/graft.ts & src/bin/trail.ts"]
    LEGACY_FN["withLegacyNames() src/legacy-args.js"]
    CLI_PARSER["Commander.js program src/cli.ts"]
    BRAND_CHECK["brand() src/brand.ts"]
    end

    CLI_USER --> ENTRY
    ENTRY --> LEGACY_FN
    LEGACY_CMD --> LEGACY_FN
    LEGACY_FN --> CLI_PARSER
    CLI_PARSER --> BRAND_CHECK
```
*Figure 1: Command entry point processing and legacy normalization.*

Sources: `src/cli.ts`, `src/brand.js`, `test/legacy-args.test.ts`

---

## 2. Pre-Action Upkeep and Self-Maintenance Hooks

Before executing data-intensive operations or interacting with language agent runtimes, the CLI executes self-maintenance routines (`src/upkeep.ts` and `src/upkeep-run.ts`) to prevent binary and wiring staleness [src/upkeep.ts:1-26]().

### Staleness Dimensions
1. **Binary Staleness**: Checked against machine-global registries (`~/.graft/update-check.json`) with a Time-To-Live (TTL) of 24 hours [src/upkeep.ts:53-97](). Background updates run detached via `maybeRefreshInBackground()` using `_update-check` [src/upkeep.ts:111-146]().
2. **Wiring Staleness**: Reconciled via `reconcileWiring()` which compares the installed wiring version stamp (`graft/.cache/wiring-stamp.json`) against `runningVersion()` [src/upkeep.ts:103-125](), [test/upkeep.test.ts:75-86]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    AGENT_START["Coding Agent Session Start"]
    CLI_EXEC["graft / trail Command Execution"]
    end

    subgraph "Code Entity Space"
    UPKEEP["runUpkeep() src/upkeep-run.ts"]
    RECONCILE["reconcileWiring() src/upkeep.ts"]
    SPAWN_CHECK["maybeRefreshInBackground() src/upkeep.ts"]
    REWRITE["rewriteWiring() src/upkeep-run.ts"]
    end

    AGENT_START --> UPKEEP
    CLI_EXEC --> UPKEEP
    UPKEEP --> RECONCILE
    RECONCILE --> REWRITE
    UPKEEP --> SPAWN_CHECK
```
*Figure 2: Upkeep and wiring reconciliation pipeline.*

Sources: `src/upkeep.ts`, `src/upkeep-run.ts`, `test/upkeep.test.ts`

---

## 3. Interactive Picker and Init Planning

When executing `graft init` or `trail init` without flags, the CLI plans host integrations (`src/hosts/plan.ts`) and presents an interactive TTY picker (`src/cli-picker.ts`) [src/cli-picker.ts:1-6]().

### Picker State Machine and Reducer
The picker interface operates via a pure reducer function `reducePicker(state, key)` that maps keypress tokens (`KEY_UP`, `KEY_DOWN`, space toggles, and all-toggles) to updated `PickerState` objects [src/cli-picker.ts:124-175](). Out-of-repo paths are summarized explicitly as machine-wide writes via `describeWrites()` and `compactWrites()` [src/cli-picker.ts:34-95]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    USER_KEY["User Keyboard TTY Input"]
    CLI_INIT["graft init Execution"]
    end

    subgraph "Code Entity Space"
    PLAN["planInit() src/hosts/plan.ts"]
    INIT_STATE["initialPickerState() src/cli-picker.ts"]
    REDUCER["reducePicker() src/cli-picker.ts"]
    RENDER["renderPicker() src/cli-picker.ts"]
    EXEC_WRITES["runHostsInit() src/hosts/init.js"]
    end

    CLI_INIT --> PLAN
    PLAN --> INIT_STATE
    INIT_STATE --> RENDER
    USER_KEY --> REDUCER
    RENDER --> REDUCER
    REDUCER -->|Done| EXEC_WRITES
```
*Figure 3: Interactive picker state reduction and plan execution flow.*

Sources: `src/cli-picker.ts`, `src/hosts/plan.ts`, `test/cli-picker.test.ts`

---

## 4. Command Reference Catalog

The CLI exposes the following commands via `src/cli.ts`. Each command interfaces directly with engine subsystems:

| Command | Description | Core Engine / Module Link |
| :--- | :--- | :--- |
| `build` | Constructs or refreshes the local code wiring graph (`graft/`). Supports `--check` for freshness. | `src/engine.js`, `src/graph/refresh.js` |
| `ask` | Structural and lexical retrieval query routing for coding agents. | `src/ask/ask.js` |
| `skeleton` | Generates a high-level architectural outline of target code structures. | `src/cli.ts` |
| `callers` | Computes exact inbound caller references and graph edges for a given symbol. | `src/graph/traverse.ts` |
| `blast` | Calculates the blast radius and transitive impacts of proposed modifications. | `src/graph/traverse.ts` |
| `grep` | Symbol-grouped regex and lexical code search across scopes. | `src/search/` |
| `map` | Produces an optimized, token-budgeted repository map. | `src/graph/traverse.ts` |
| `init` | Plans and installs host integrations, MCP configs, and hooks into editor environments. | `src/hosts/init.js`, `src/cli-picker.ts` |
| `mcp` | Boots the stdio Model Context Protocol (MCP) server for agent tools. | `src/mcp/server.ts` |
| `viz` | Assembles, serves, or exports standalone HTML graph visualizations. | `src/viz/` |
| `note` | Manages local session notes, session costs, and context records. | `src/notes/` |
| `learn` | Records persistent learnings and team rule memories into `.trail/learnings/`. | `src/skills/skills.js` |
| `team` | Inspects team-level metrics, checks, and workspace state synchronization. | `src/cloud/workspace.js` |
| `check` | Verifies local modifications against team rules and codebase invariants. | `src/check/local-check.js` |
| `push` | Pushes repository digests and learning states to Trail Cloud. | `src/brain/push.js` |
| `pull` | Pulls remote CLAUDE.md files, context packs, and team rule updates. | `src/brain/pull.js` |
| `watch` | Runs background file system watcher loops for automatic graph updates and pushes. | `src/brain/watch.js`, `src/brain/watch-trail.js` |
| `workspace` | Federates multi-repo commands and scope resolutions across monorepo children. | `src/graph/workspace.js`, `src/graph/workspace-cli.js` |

Sources: `src/cli.ts`, `src/engine.js`, `src/check/local-check.js`

---

## 5. Metadata, Versioning, and Upgrade Flow

Version reporting and upgrades are handled via `src/cli-meta.ts` [src/cli-meta.ts:1-6]() and `src/upkeep.ts` [src/upkeep.ts:1-50](). 

### Package and Npx Detection
`readPackageName()` determines whether the running context belongs to `@nanonets/graft` or `@trailhq/trail` [src/cli-meta.ts:31-38](). `isRunningViaNpx()` normalizes paths across POSIX and Windows separators to safely restrict global installations (`npm install -g`) when executed ephemerally via `npx` [src/cli-meta.ts:49-59]().

```typescript
// Example snippet representing upgrade dispatch logic
export function runUpgrade(moduleUrl: string): UpgradeResult {
  const oldVersion = readCurrentVersion(moduleUrl);
  if (isRunningViaNpx(moduleUrl)) {
    return { ran: false, ok: true, oldVersion };
  }
  // Executes npm install globally for the package and alongside dependencies
  ...
}
```
*Source: [src/cli-meta.ts:156-167]()*

Sources: `src/cli-meta.ts`, `src/upkeep.ts`

---

# Page: Code Graph Engine

# Code Graph Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/build.ts](src/graph/build.ts)
- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/scopes.ts](src/graph/scopes.ts)
- [src/graph/source-files.ts](src/graph/source-files.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)
- [test/graph-scopes.test.ts](test/graph-scopes.test.ts)

</details>



The Code Graph Engine is the Tier-1 deterministic extraction and resolution pipeline that parses source files, builds AST representations, resolves cross-file references, and produces the wiring graph (`.context/graph.json`). Operating entirely locally without LLM dependencies, it establishes the fundamental structural context used by queries, agents, and navigation tools.

```mermaid
graph TD
    subcode["Source Code Space"]
    SourceFiles["source-files.ts"] --> ExtractFile["extract.ts"]
    ExtractFile --> RawEdges["RawEdge Intents"]
    RawEdges --> ResolveEdges["resolve.ts"]
    ResolveEdges --> WiringGraph["graph.json"]
    
    style SourceFiles fill:none,stroke:#000,stroke-width:1px
    style ExtractFile fill:none,stroke:#000,stroke-width:1px
    style ResolveEdges fill:none,stroke:#000,stroke-width:1px
    style WiringGraph fill:none,stroke:#000,stroke-width:1px
```

*Diagram 1: High-level architectural dataflow from file ingestion to the persisted wiring graph.*

Sources: `[src/graph/build.ts:1-15]()`, `[src/graph/extract.ts:1-8]()`, `[src/graph/resolve.ts:1-14]()`

---

## 2.1 Build Pipeline and Scope Discovery

The build pipeline orchestrates file walking, dependency discovery, extraction caching, and graph assembly. Managed by `buildGraph` in `[src/graph/build.ts:72-102]()`, it starts by discovering source files through `[src/ingest/fs.ts:1-12]()` and `[src/graph/source-files.ts:64-85]()`. Monorepo scopes are detected via project markers (`package.json`, `go.mod`, `Cargo.toml`, etc.) implemented in `[src/graph/scopes.ts:1-33]`, applying depth guards and nesting collapses to partition ranking boundaries.

For detailed documentation on orchestration, file walking, monorepo scope discovery, graph-only builds, and sidecar output, see [Build Pipeline and Scope Discovery](#2.1).

Sources: `[src/graph/build.ts:72-102]()`, `[src/graph/scopes.ts:1-33]`, `[src/graph/source-files.ts:64-85]()`

---

## 2.2 Language Extraction Tiers

Language support is structured into tiers: depth-tier hand-written extractors for core languages (TypeScript, Python, Go, Java, Kotlin, Swift, PHP, R), breadth-tier WASM grammars using `tags.scm` queries for long-tail languages, and container extractors. Supported extensions and grammar mappings are defined in `[src/graph/extract.ts:40-60]()`.

```mermaid
graph TD
    File["SourceFile"] --> DepthTier["Depth-Tier Hand-Written Parsers"]
    File --> BreadthTier["Breadth-Tier WASM tags.scm"]
    File --> ContainerTier["Container Tier"]
    DepthTier --> NodeEmit["NodeV1 & RawEdge Emission"]
    BreadthTier --> NodeEmit
    ContainerTier --> NodeEmit

    style File fill:none,stroke:#000,stroke-width:1px
    style DepthTier fill:none,stroke:#000,stroke-width:1px
    style BreadthTier fill:none,stroke:#000,stroke-width:1px
    style ContainerTier fill:none,stroke:#000,stroke-width:1px
    style NodeEmit fill:none,stroke:#000,stroke-width:1px
```

*Diagram 2: Language ingestion tiers routing diverse codebases into uniform AST definitions.*

Sources: `[src/graph/extract.ts:40-60]()`, `[src/graph/source-files.ts:18-22]()`

For detailed information, see [Language Extraction Tiers](#2.2).

### 2.2.1 Extraction Internals (extractFile)

Extraction relies on chunked `tree-sitter` parsing (`[src/graph/extract.ts:9-21]()`) to produce `NodeV1` definitions and `RawEdge` intents. Local bindings are gathered via `[src/graph/bindings.ts:1-20]()` to track scope-local variables, receiver variables (`goReceiverVarOf`), and resolved receiver types (`resolveRecvType`). Per-language description handlers capture signatures, export flags, and whitespace-normalized searchable bodies.

Sources: `[src/graph/extract.ts:9-21]`, `[src/graph/bindings.ts:1-20]()`

### 2.2.2 Edge Resolution (resolveEdges)

Unresolved `RawEdge` intents are processed by `resolveEdges` in `[src/graph/resolve.ts:101-114]()`. Name indexes, language family boundaries (`FAMILIES` defined in `[src/graph/resolve.ts:55-62]()`), owner-qualified method indexes, heritage walking (extends/implements), and language-specific import resolvers convert raw symbol references into concrete `EdgeV1` structures with provenance confidence levels (`extracted`, `inferred`, `lsp_resolved`, `lsp_dispatch`).

Sources: `[src/graph/resolve.ts:55-114]()`, `[src/graph/types.ts:34-40]()`

---

## 2.3 Freshness, Caching and Incremental Refresh

To minimize rebuild latency, the engine implements fingerprinting (`[src/graph/fingerprint.ts]`) and an extraction cache (`[src/graph/extract-cache.ts]`). Files whose size and modification timestamps remain unchanged replay their cached AST parse results, ensuring incremental builds perform efficiently. State checking paths, graph loading/writing (`[src/graph/write.ts]`, `[src/graph/load.ts]`), worktree seeding (`[src/graph/seed.ts]`), and graph invariants guarantee consistency.

For details on caching mechanisms, freshness probes, and invariant checks, see [Freshness, Caching and Incremental Refresh](#2.3).

Sources: `[src/graph/build.ts:16-34]()`, `[src/graph/extract-cache.ts]`

---

## 2.4 Graph Traversal, Map and Blast Radius

The graph traversal layer (`[src/graph/traverse.ts]`) powers dependency calculations, incoming/outgoing caller lookups, and blast radius computations (`traverse-cli`). It computes token-budgeted repository maps (`[src/graph/map.ts]`), renders blast radiuses, and aggregates structural evidence and code owners.

For details on traversal algorithms, token budgeting, and blast radius rendering, see [Graph Traversal, Map and Blast Radius](#2.4).

Sources: `[src/graph/map.ts]`, `[test/graph-resolve-typed.test.ts:111-134]()`

---

# Page: Build Pipeline and Scope Discovery

# Build Pipeline and Scope Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/build.ts](src/graph/build.ts)
- [src/graph/root.ts](src/graph/root.ts)
- [src/graph/scopes.ts](src/graph/scopes.ts)
- [src/graph/source-files.ts](src/graph/source-files.ts)
- [src/graph/workspace.ts](src/graph/workspace.ts)
- [src/ingest/fs.ts](src/ingest/fs.ts)
- [test/claude-init-workspace.test.ts](test/claude-init-workspace.test.ts)
- [test/graph-incremental.test.ts](test/graph-incremental.test.ts)
- [test/graph-root.test.ts](test/graph-root.test.ts)
- [test/graph-scopes.test.ts](test/graph-scopes.test.ts)
- [test/ingest-fs.test.ts](test/ingest-fs.test.ts)
- [test/regression-single-repo.test.ts](test/regression-single-repo.test.ts)
- [test/workspace.test.ts](test/workspace.test.ts)

</details>



The build pipeline (`buildGraph`) is the Tier-1 deterministic extraction and wiring engine for Trail-Code (`graft`). It discovers project boundaries, enumerates and walks visible source files, memoizes file parses via an extraction cache, resolves AST and dependency edges, and produces the repository context graph (`graph.json`), search sidecars (`ask-index.json`), and freshness fingerprints.

---

## 1. Build Orchestration (`buildGraph`)

The entry point for building a repository's context graph is `buildGraph` defined in `[src/graph/build.ts:72-124]()`. It accepts `GraphBuildOptions` to configure output directories, cache reuse, graph-only execution, language server enrichment, LLM summarization, and directory filtering.

The orchestration sequence flows through these operational phases:
1. **Source Discovery**: Enumerates source files and stats using `listSourceFiles` and `listSourceStats` (`[src/graph/source-files.ts:64-120]()`).
2. **Module & Scope Detection**: Scans for Go modules (`[src/graph/build.ts:135-148]()`) and discovers monorepo scope boundaries via `discoverScopes` (`[src/graph/scopes.ts:133-139]()`).
3. **Extraction & Caching**: Parses changed files using tree-sitter, replaying unchanged files from `extract-cache.ts` (`[src/graph/build.ts:10-15]()`).
4. **Edge Resolution**: Resolves intra-repo and cross-file references via `resolveEdges` (`[src/graph/build.ts:36]()`).
5. **Output Generation**: Writes the serialized graph (`wiring.json`), the `ask` search sidecar (`ask-index.json`), cards (`[src/graph/build.ts:39]()`), and freshness fingerprints (`[src/graph/build.ts:33]()`).

```mermaid
graph TD
  A["buildGraph"] --> B["listSourceFiles"]
  B --> C["discoverScopes"]
  C --> D["extractFile / extract-cache.ts"]
  D --> E["resolveEdges"]
  E --> F["writeGraph / writeAskIndex"]
  F --> G["writeFingerprint"]

  style A fill:#fff,stroke:#000,stroke-width:1px
  style B fill:#fff,stroke:#000,stroke-width:1px
  style C fill:#fff,stroke:#000,stroke-width:1px
  style D fill:#fff,stroke:#000,stroke-width:1px
  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
  style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: `buildGraph` execution orchestration flow from file enumeration to artifact persistence.*

Sources: `[src/graph/build.ts:1-150]()`, `[src/graph/source-files.ts:64-120]()`

---

## 2. File Ingestion and Walking (`fs.ts`, `source-files.ts`)

Filesystem traversal is managed by `walkDir` in `[src/ingest/fs.ts:154-162]()`. It respects Git ignore rules when inside a Git worktree via `gitVisibleFiles`, falling back to a plain filesystem walk otherwise.

### Skip Rules and Symlinks
- **`SKIP_DIRS`**: Built-in dependency and build output directories such as `node_modules`, `dist`, `build`, `_build`, `out`, `target`, `vendor`, `coverage`, `__pycache__`, and `venv` are ignored by default (`[src/ingest/fs.ts:9-25]()`).
- **`shouldSkipDir`**: Determines if a directory name should be skipped. Dot-prefixed directories (`.git`, `.github`) are skipped wholesale and cannot be un-skipped, whereas `SKIP_DIRS` can be lifted via `--include-dir` overrides (`[src/ingest/fs.ts:50-54]()`).
- **`canonicalWalkRoot`**: Unwraps symbolic link input roots once to ensure relative paths remain stable (`[src/ingest/fs.ts:100-126]()`).

### Source File Filtering
`listSourceFiles` filters the walked filesystem path set to include only files claimed by depth-tier, breadth-tier (`genericLangOf`), or container tier (`containerLangOf`) extractors, while excluding the context output directory (`[src/graph/source-files.ts:64-85]()`). `filterByOnlyDirs` restricts indexing to explicit `--only-dir` prefixes (`[src/graph/source-files.ts:52-62]()`).

Sources: `[src/ingest/fs.ts:9-163]()`, `[src/graph/source-files.ts:20-120]()`

---

## 3. Scope and Monorepo Discovery (`scopes.ts`)

`discoverScopes` identifies sub-project boundaries within a repository so that structural ranking and token budgeting remain scoped rather than pooling a large monorepo's sub-project against everything else (`[src/graph/scopes.ts:1-23]()`).

### Discovery Rules
1. **Marker Files**: Any directory containing at least one project marker (`package.json`, `go.mod`, `pyproject.toml`, `setup.py`, `Cargo.toml`, `composer.json`, `pom.xml`, `build.gradle`, `build.gradle.kts`) is a scope candidate (`[src/graph/scopes.ts:31-34](), [src/graph/scopes.ts:143-147]()`).
2. **Workspace-Config-as-Intent**: `pnpm-workspace.yaml` or root `package.json` `workspaces` globs restrict JS-family sub-scopes to those matched by the globs (`[src/graph/scopes.ts:69-91]()`).
3. **Depth Guard**: Candidates deeper than 2 path segments below root are ignored unless matched by a workspace glob.
4. **Nesting Collapse**: Candidates nested inside another are dropped, keeping the shallower one (workspace glob matches take precedence) (`[src/graph/scopes.ts:133-165]()`).
5. **Minimum Substance Guard**: `applyMinSubstanceGuard` ensures discovered scopes with fewer than `MIN_SCOPE_NODES` (5) non-file nodes are folded back into the root scope (`[src/graph/build.ts:47-70]()`).
6. **Canonical Single Scope**: If only the root scope survives (or no markers exist), the canonical single-scope form `[{ prefix: "", label: "", markers: [...] }]` is emitted (`[src/graph/scopes.ts:19-23](), [src/graph/scopes.ts:34]()`).

```mermaid
graph TD
  A["discoverScopes"] --> B["collectDirs from repoFiles"]
  B --> C["Check MARKERS in dirs"]
  C --> D["Read workspace config pnpm-workspace.yaml / package.json"]
  D --> E["Resolve globs via resolveGlob"]
  E --> F["Apply Depth & Nesting Collapse rules"]
  F --> G["applyMinSubstanceGuard nodes < 5"]
  G --> H["Emit ScopeV1[]"]

  style A fill:#fff,stroke:#000,stroke-width:1px
  style B fill:#fff,stroke:#000,stroke-width:1px
  style C fill:#fff,stroke:#000,stroke-width:1px
  style D fill:#fff,stroke:#000,stroke-width:1px
  style E fill:#fff,stroke:#000,stroke-width:1px
  style F fill:#fff,stroke:#000,stroke-width:1px
  style G fill:#fff,stroke:#000,stroke-width:1px
  style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Scope discovery pipeline showing marker evaluation, workspace intent resolution, and substance guards.*

Sources: `[src/graph/scopes.ts:1-165](), [src/graph/build.ts:47-70]()`

---

## 4. Graph-Only Builds and Sidecar/Fingerprint Output

### Graph-Only Mode (`graphOnly`)
When `graphOnly: true` is passed (used by pre-query refresh paths in `graph/refresh.ts`), `buildGraph` writes only what queries require: the wiring graph (`wiring.json`), the `ask` search sidecar (`ask-index.json`), and freshness records, skipping markdown card projections (`writeCards`) and `.gitignore` modifications (`[src/graph/build.ts:78-81]()`).

### Incremental Caching & Sidecars
- **Extraction Cache (`extract-cache.ts`)**: Memoizes file parses by content hash (`contentHash` from `[src/graph/build.ts:23]()`). Unchanged files skip tree-sitter re-parsing, making incremental builds proportional to changed files while retaining byte-identical output to cold builds (`[src/graph/build.ts:10-15]()`).
- **Ask Index Sidecar (`writeAskIndex`)**: Generates a pre-computed token/IDF sidecar (`ask-index.json`) for lexical ranking during `ask` queries (`[src/graph/build.ts:40]()`).
- **Fingerprints (`writeFingerprint`)**: Records file mtimes, sizes, and active `--only-dir` filters to allow rapid drift detection via `probeDrift` (`[src/graph/build.ts:33]()`, `[src/graph/source-files.ts:48-62]()`).

Sources: `[src/graph/build.ts:72-124](), [test/graph-incremental.test.ts:85-159]()`

---

# Page: Language Extraction Tiers

# Language Extraction Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/bindings.ts](src/graph/bindings.ts)
- [src/graph/container.ts](src/graph/container.ts)
- [src/graph/generic.ts](src/graph/generic.ts)
- [src/graph/queries/dart.scm](src/graph/queries/dart.scm)
- [src/graph/queries/lua.scm](src/graph/queries/lua.scm)
- [src/graph/queries/nix.scm](src/graph/queries/nix.scm)
- [test/container-extract.test.ts](test/container-extract.test.ts)
- [test/generic-extract.test.ts](test/generic-extract.test.ts)
- [test/graph-bindings.test.ts](test/graph-bindings.test.ts)
- [test/graph-languages.test.ts](test/graph-languages.test.ts)
- [test/supported-extensions.test.ts](test/supported-extensions.test.ts)

</details>



The purpose of this page is to outline how Trail-Code extracts syntactic structures, symbols, and references across different programming languages and file formats. The extraction engine uses a tiered architecture—combining hand-written depth extractors, WASM-powered breadth grammars with declarative queries, and specialized container extractors—to populate the wiring graph.

For deep technical details on chunked parsing and AST walking, see [Extraction Internals (extractFile)](#2.2.1). For details on name indexing, heritage walking, and import resolution, see [Edge Resolution (resolveEdges)](#2.2.2).

---

## 1. Extraction Architecture Overview

Trail-Code categorizes file processing into three distinct tiers based on language popularity, query complexity, and file encapsulation. The supported file extensions and mapping rules are managed by source file discovery utilities [src/graph/source-files.js]() and tested in [test/supported-extensions.test.ts:1-44]().

```mermaid
graph TD
    sub5["Natural Language Space: Source Files"] -->|".ts, .py, .go, .java"| T1["Depth Tier: extract.ts"]
    sub5 -->|".rs, .rb, .c, .cpp, .lua"| T2["Breadth Tier: generic.ts"]
    sub5 -->|".vue"| T3["Container Tier: container.ts"]
    
    T1 -->|ast| FB["Receiver Bindings: bindings.ts"]
    T2 -->|generic| RQ["Queries: queries/*.scm"]
    T3 -->|embedded| T1
    
    FB --> RE["Edge Resolution: resolve.ts"]
    RQ --> RE
    T1 --> RE
    
    RE --> WG["Code Entity Space: Wiring Graph"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural mapping from source file inputs to the resolved code wiring graph.*

Sources: [src/graph/generic.ts:1-61](), [src/graph/container.ts:31-51](), [test/supported-extensions.test.ts:1-44]()

---

## 2. Depth Tier (Hand-Written Extractors)

The depth tier provides high-fidelity extraction for primary languages (TypeScript, JavaScript, Python, Go, Java, Kotlin, Swift, PHP). These extractors perform comprehensive AST traversal, compute precise method scopes, handle import/export specifiers, and invoke receiver-type binding passes.

Language labelling and extension parsing are decoupled from underlying grammars to ensure consistent reporting across repository scans [test/graph-languages.test.ts:23-74]().

### Receiver-Type Binding Pass
For languages that support object-oriented or method-receiver patterns (such as Python, TypeScript, and Go), `bindings.ts` executes a pre-order AST walk to resolve local variable and parameter types without running external language servers or network tools [src/graph/bindings.ts:1-33](). 

The `FileBindings` class maintains a scope-keyed map of variable names to their bound types (`FileBindings.lookup(scope, name)`), allowing downstream member call edges (e.g., `app.include_router()`) to target the correct class definition rather than resolving solely on the bare method name [test/graph-bindings.test.ts:9-44]().

```mermaid
graph TD
    sub1["Natural Language Space: Method Call"] -->| "app = FastAPI()" | FB["FileBindings: bindings.ts"]
    sub1 -->| "app.include_router()" | RE["resolveEdges: resolve.ts"]
    
    FB -->| "Bind 'app' to 'FastAPI'" | RE
    RE -->| "Target FastAPI#include_router" | CE["Code Entity Space: Wiring Graph"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Binding resolution pipeline for member calls.*

Sources: [src/graph/bindings.ts:1-44](), [test/graph-bindings.test.ts:1-62]()

---

## 3. Breadth Tier (WASM Grammars & `tags.scm`)

To cover the long tail of programming languages without requiring native compilation (`node-gyp`), Trail-Code uses WASM-based tree-sitter grammars (`tree-sitter-wasm`) paired with standard `tags.scm` query files [src/graph/generic.ts:1-39](). 

### Generic Extractor Pipeline
* **Grammar Loading:** Grammars are asynchronously initialized via `warmGenericGrammars()` before running the synchronous extraction loop [src/graph/generic.ts:123-149]().
* **Query Execution:** Tree-sitter queries match `@definition.<kind>` (such as `function`, `class`, `struct`, `enum`) and `@reference.call` captures [src/graph/generic.ts:78-84]().
* **Fallback Behavior:** If a grammar query file is absent or fails to load, the extractor gracefully degrades to a file-only node without throwing errors [src/graph/generic.ts:139-148]().

Supported breadth languages include Rust, Java, C, C++, Ruby, C#, Scala, Elixir, Solidity, OCaml, Zig, Dart, Clojure, Nix, and Lua [src/graph/generic.ts:43-61]().

Sources: [src/graph/generic.ts:1-155](), [test/generic-extract.test.ts:1-85](), [src/graph/queries/nix.scm:1-32]()

---

## 4. Container Tier (Single File Components)

The container tier processes files that encapsulate embedded code blocks rather than representing a standalone language grammar. The primary motivating format is Vue Single File Components (`.vue`), where script content resides inside `<script>` or `<script setup>` tags [src/graph/container.ts:1-23]().

### Container Extraction Mechanics
1. **Shell Parsing:** The container wrapper grammar identifies block boundaries (`script_element`) and extracts the embedded text body (`raw_text`) [src/graph/container.ts:31-42]().
2. **Delegated Extraction:** The extracted block text is handed directly to the depth-tier extractor (`extractFile`), preserving full binding resolution and import tracking [src/graph/container.ts:11-15]().
3. **Span Relocation:** Line spans returned by the inner extractor are adjusted (`shiftSpan`) relative to the container file's actual line offsets, ensuring precise `file:line` navigation [src/graph/container.ts:91-96]().

Sources: [src/graph/container.ts:1-142](), [test/container-extract.test.ts:45-80]()

---

## 5. Summary of Child Pages

* **[Extraction Internals (extractFile)](#2.2.1)** — Details on chunked tree-sitter parsing, `DefDescriptors`, local binding accumulation, residual module text generation, and language-specific descriptor handlers (`describe*`).
* **[Edge Resolution (resolveEdges)](#2.2.2)** — Details on global name indexing, language family grouping, owner-qualified method indexing, heritage walking, import path resolution, and ambiguity handling algorithms.

Sources: [src/graph/extract.ts:1-100](), [src/graph/resolve.ts:1-100]()

---

# Page: Extraction Internals (extractFile)

# Extraction Internals (extractFile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)
- [test/utf16-source.test.ts](test/utf16-source.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture and execution flow of `extractFile`, the core Tier-1 extraction engine for Trail-Code [src/graph/extract.ts:1-8](). Operating deterministically and without external dependencies ($0 cost, no network or LLM calls), `extractFile` parses source files using Tree-Sitter grammars [src/graph/extract.ts:9-17](), discovers symbol definitions [src/graph/extract.ts:4-7](), collects local lexical bindings [src/graph/extract.ts:20](), and emits structured definition nodes (`NodeV1`) alongside unresolved edge intents (`RawEdge`) [src/graph/extract.ts:125-128]().

Sources: [src/graph/extract.ts:1-22](), [src/graph/types.ts:1-12]()

---

## Parser Selection and Extension Mapping

The extraction pipeline begins by determining the target language and corresponding Tree-Sitter grammar for a given file path. The `EXTENSIONS` registry maps file extensions (`.ts`, `.py`, `.go`, `.java`, `.php`, `.swift`, `.kt`, `.r`, etc.) to their respective language parser configurations and human-readable labels [src/graph/extract.ts:40-60]().

The helper `languageOf(path)` resolves a file path to a supported `Language` type, while `languageLabelOf(path)` provides the canonical label used in repo maps and build banners [src/graph/extract.ts:72-84]().

```mermaid
graph TD
    sub5["File_Ingest"] --> sub6["entryFor(path)"]
    sub6 --> sub7["EXTENSIONS_Registry"]
    sub7 --> sub8["languageOf(path)"]
    sub8 --> sub9["TreeSitter_Parser_Selection"]
    sub9 --> sub10["extractFile(path, content)"]

    style sub5 fill:#fff,stroke:#333,stroke-width:1px
    style sub6 fill:#fff,stroke:#333,stroke-width:1px
    style sub7 fill:#fff,stroke:#333,stroke-width:1px
    style sub8 fill:#fff,stroke:#333,stroke-width:1px
    style sub9 fill:#fff,stroke:#333,stroke-width:1px
    style sub10 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Parser resolution flow bridging file path extensions to concrete Tree-Sitter grammar execution.*

Sources: [src/graph/extract.ts:40-84]()

---

## DefDescriptors and Node Minting

Once parsed into a concrete syntax tree (CST), `extractFile` walks the nodes to mint definition records conforming to the `NodeV1` schema [src/graph/types.ts:52-93](). Each node represents a discrete code entity such as a file, class, function, method, interface, type, enum, or struct [src/graph/types.ts:15-32]().

Key properties assigned during node minting include:
- `id`: A path-scoped identifier (e.g., `src/cache.ts#Cache.get`) [src/graph/types.ts:54]().
- `name`: The bare symbol name (e.g., `get`) [src/graph/types.ts:55]().
- `kind`: The narrow LSP symbol kind [src/graph/types.ts:15-32]().
- `span`: Line range span (e.g., `L165-L222`) [src/graph/types.ts:65]().
- `exported`: Boolean visibility flag derived from language modifiers (e.g., `public`, `export`) or naming conventions [test/graph-java.test.ts:142-165]() [test/graph-php.test.ts:109-114]().
- `body_hash`: SHA-256 content hash of the definition text, acting as a trigger for Tier-2 LLM caching [src/graph/types.ts:72]().

Sources: [src/graph/extract.ts:1-8](), [src/graph/types.ts:14-93]()

---

## Local Bindings and Scoping (`bindings.ts`)

To resolve member calls accurately without requiring global type inference, `extractFile` invokes `collectBindings` [src/graph/extract.ts:20](). This helper inspects local variable declarations, parameter lists, receiver objects (such as Go receiver variables via `goReceiverVarOf` [src/graph/extract.ts:20]()), and object types (`resolveRecvType` [src/graph/extract.ts:20]()).

The resulting `FileBindings` structure maps local identifiers to their declared types or receiver contexts. This enables `RawEdge` generation to attach `recvType` metadata to method calls (e.g., linking `store.save(...)` to `Store.save` rather than an ambiguous global function) [test/graph-java.test.ts:170-192]() [test/graph-php.test.ts:189-197]().

```mermaid
graph TD
    sub11["extractFile"] --> sub12["collectBindings"]
    sub12 --> sub13["FileBindings"]
    sub13 --> sub14["goReceiverVarOf"]
    sub13 --> sub15["resolveRecvType"]
    sub15 --> sub16["RawEdge_Metadata_recvType"]

    style sub11 fill:#fff,stroke:#333,stroke-width:1px
    style sub12 fill:#fff,stroke:#333,stroke-width:1px
    style sub13 fill:#fff,stroke:#333,stroke-width:1px
    style sub14 fill:#fff,stroke:#333,stroke-width:1px
    style sub15 fill:#fff,stroke:#333,stroke-width:1px
    style sub16 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Binding extraction pipeline mapping AST variable scopes to resolved edge receiver types.*

Sources: [src/graph/extract.ts:20](), [test/graph-java.test.ts:170-204](), [test/graph-php.test.ts:175-201]()

---

## Residual Module Text and Sizing Bounds

To support lexical search and contextual retrieval (`ask`), extracted symbols retain normalized body text [src/graph/types.ts:75-78](). To prevent unbounded memory consumption and database growth, extraction enforces strict character limits:
- `MAX_BODY_CHARS`: Caps individual symbol bodies at `5000` characters, ensuring standard definitions are captured in full while clipping extreme outliers [src/graph/extract.ts:130-133]().
- `MAX_FILE_BODY_CHARS`: Caps module-level residual text (imports, constants, module docstrings) at `16000` characters on file nodes [src/graph/extract.ts:136-140]().

Sources: [src/graph/extract.ts:130-140](), [src/graph/types.ts:75-78]()

---

## Per-Language `describe*` Handlers

Language-specific AST walkers inspect syntax nodes and handle language nuances:
- **Java:** Parses class, interface, enum, and record declarations [test/graph-java.test.ts:116-140](). Maps visibility modifiers (`public`, `protected`, `private`) to `exported` flags [test/graph-java.test.ts:142-165](). Handles implicit-`this` method invocations and constructor calls targeting types (`new Point(...)`) [test/graph-java.test.ts:170-204]().
- **PHP:** Extracts classes, methods, interfaces, traits, enums, and top-level functions [test/graph-php.test.ts:97-123](). Resolves trait usage (`use Loggable;`) to implements/extends relationships and handles typed parameter receiver bindings (`act(Base $b)`) [test/graph-php.test.ts:125-201]().
- **Python / Go / TypeScript / Swift / Kotlin / R:** Each implements dedicated grammar handlers mapping idiomatic language constructs (such as Go struct methods or Python class hierarchies) into unified `NodeV1` and `RawEdge` structures [src/graph/extract.ts:9-17]().

Sources: [src/graph/extract.ts:9-23](), [test/graph-java.test.ts:1-205](), [test/graph-php.test.ts:1-205]()

---

# Page: Edge Resolution (resolveEdges)

# Edge Resolution (resolveEdges)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-cross-language.test.ts](test/graph-cross-language.test.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)

</details>



## Purpose and Scope

The edge resolution subsystem (`resolveEdges`) is responsible for converting raw, unresolved edge intents (`RawEdge`) produced during Tier-1 AST extraction into concrete, validated graph edges (`EdgeV1`) by matching symbol names, specifiers, and types against a comprehensive whole-repository node index [src/graph/resolve.ts:1-14](). 

This page covers the core mechanisms of edge resolution: repository-wide name indexing, language family isolation, owner-qualified method resolution, heritage and inheritance walking, language-specific import resolvers, and ambiguity handling strategies designed to prevent graph hub inflation and false-positive cross-language edges.

Sources: `src/graph/resolve.ts`, `src/graph/extract.ts`

---

## Name Indexes and Data Structures

When `resolveEdges` initializes, it indexes all parsed nodes (`NodeV1[]`) into several specialized lookup structures to support O(1) or O(log N) resolution across different linguistic contexts [src/graph/resolve.ts:101-137]().

| Index Variable | Key Structure | Purpose |
| :--- | :--- | :--- |
| `globalName` | `Map<string, NodeV1[]>` | Maps bare symbol names to all definitions sharing that name across the repo. |
| `perFileName` | `Map<string, Map<string, NodeV1[]>>` | Scopes name lookup to a specific file path, giving same-file matches highest precedence. |
| `ownerMethod` | `Map<string, NodeV1[]>` | Maps `"Owner.method"` to candidate method nodes for typed member calls [src/graph/resolve.ts:109-111](). |
| `goFilesByDir` | `Map<string, string[]>` | Maps Posix directories to their `.go` file node IDs for package-based import resolution [src/graph/resolve.ts:112-113](). |
| `javaFilesBySuffix` | `Map<string, string[]>` | Maps package path suffixes (`com/acme/Foo.java`) to file node IDs for fully-qualified Java imports [src/graph/resolve.ts:114-118](). |
| `cFilesBySuffix` | `Map<string, string[]>` | Maps header path suffixes (`net/socket.h`, `socket.h`) for `#include` resolution [src/graph/resolve.ts:119-122](). |
| `phpFilesBySuffix` | `Map<string, string[]>` | Maps PSR-4 class namespace suffixes (`Models/User.php`) for PHP use statements [src/graph/resolve.ts:127-130](). |

Sources: `src/graph/resolve.ts`

---

## Language Families and Interop Boundaries

Name resolution in large multi-language repositories can lead to severe false-positive couplings if performed language-blindly. For instance, a Go file calling the builtin `make(...)` has no explicit in-repo definition; a naive global search might match a frontend test helper named `make` in a TypeScript file, erroneously pulling the entire backend into the frontend's blast radius [src/graph/resolve.ts:39-54]().

To prevent this, `resolveEdges` enforces **Language Families** (`FAMILIES`), grouping languages that genuinely interoperate on shared classpaths or headers while isolating all others [src/graph/resolve.ts:55-84]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Polyglot Go/TS Repository"] -->|Extraction| sub6["CodeEntitySpace: RawEdge Intents"]
    
    sub6 --> check{"familyOf(file) == familyOf(candidatePath)?"}
    
    check -->|Match| allowed["Resolve Edge Confidentially"]
    check -->|Mismatch| dropped["Drop Cross-Family Edge Intent"]
    
    style sub5 stroke:#333,stroke-width:2px
    style sub6 stroke:#333,stroke-width:2px
    style check stroke:#333,stroke-width:2px
    style allowed stroke:#333,stroke-width:2px
    style dropped stroke:#333,stroke-width:2px
```

### Defined Interoperability Families
1. **TypeScript Family**: `["typescript", "tsx"]` (TypeScript, TSX, and JavaScript files import and call each other freely) [src/graph/resolve.ts:56]().
2. **JVM Family**: `["java", "kotlin", "scala", "clojure"]` (Interoperable on a shared JVM classpath) [src/graph/resolve.ts:57]().
3. **C/C++ Family**: `["c", "cpp"]` (Share header files and include directives) [src/graph/resolve.ts:58]().
4. **Isolated Languages**: Python, Go, Swift, PHP, and R stand alone; cross-family calls are systematically dropped [src/graph/resolve.ts:39-61]().

Sources: `src/graph/resolve.ts`, `test/graph-cross-language.test.ts`

---

## Owner-Qualified Method Index and Typed Member Resolution

Member calls (`obj.foo()`) require stricter resolution criteria than bare function calls because a unique bare method name across a repository provides no proof about the receiver's type [src/graph/resolve.ts:5-13](). 

### Resolution Rules for Member Calls
* **Receiver Type Required**: Untyped member calls (where `recvType` is missing or resolves to a generic built-in container like `dict` or `Map`) are dropped rather than guessed via bare-name fallback [test/graph-resolve-typed.test.ts:36-101]().
* **Owner Qualification**: When `viaMember: true` and `recvType` are present, `resolveEdges` queries the `ownerMethod` index using `"Owner.method"` keys [src/graph/resolve.ts:109-111]().
* **Heritage Inheritance**: If an explicit `extends` or `implements` relationship is established for the class, inheritance walking climbs the type hierarchy to locate inherited methods on parent classes [test/graph-resolve-typed.test.ts:43-51]().

```mermaid
graph TD
    sub1["NaturalLanguageSpace: Python FastAPI App"] -->|RawEdge| sub2["CodeEntitySpace: t.py#test_x calls include_router via FastAPI"]
    
    sub2 --> parse["Check viaMember & recvType"]
    parse --> hasRecv{"recvType == 'FastAPI'?"}
    
    hasRecv -->|Yes| query["Query ownerMethod index for 'FastAPI.include_router'"]
    hasRecv -->|No| drop["Drop Un-typed Ambiguous Member Call"]
    
    query --> matchFound{"Unique Match Found?"}
    matchFound -->|Same File| ext["Confidence: extracted"]
    matchFound -->|Cross File| inf["Confidence: inferred"]
    matchFound -->|Ambiguous / Multiple| dropAmb["Drop to Avoid Hub Inflation"]

    style sub1 stroke:#333,stroke-width:2px
    style sub2 stroke:#333,stroke-width:2px
    style parse stroke:#333,stroke-width:2px
    style hasRecv stroke:#333,stroke-width:2px
    style query stroke:#333,stroke-width:2px
    style matchFound stroke:#333,stroke-width:2px
    style ext stroke:#333,stroke-width:2px
    style inf stroke:#333,stroke-width:2px
    style drop stroke:#333,stroke-width:2px
    style dropAmb stroke:#333,stroke-width:2px
```

Sources: `src/graph/resolve.ts`, `test/graph-resolve-typed.test.ts`

---

## Import Resolvers per Language

Language-specific import specifiers are translated into explicit `imports` or `references` edges using contextual path and module mappings:

* **Go Modules**: Uses `goModules` configuration from `go.mod` files to map import package paths (`example.com/app/pkg/util`) to in-repo directories relative to the owning module root [src/graph/resolve.ts:88-99, 131-137]().
* **Java Package Suffixes**: Matches fully-qualified import specifiers against path suffixes (`com/acme/Foo.java`), accommodating project source root conventions (`src/main/java/`) [src/graph/resolve.ts:114-118]().
* **C/C++ Includes**: Resolves `#include` targets through include directories (`-I`) by matching relative header path suffixes [src/graph/resolve.ts:119-122]().
* **PHP PSR-4 Namespaces**: Maps `use App\Models\User` namespace specifiers to corresponding file path suffixes [src/graph/resolve.ts:127-130]().

Sources: `src/graph/resolve.ts`

---

## Ambiguity Handling and Confidence Model

To ensure graph reliability, `resolveEdges` implements a strict provenance and confidence model (`Confidence`) [src/graph/resolve.ts:5-14]():

| Confidence Level | Provenance Description |
| :--- | :--- |
| `extracted` | The target is absolute and unambiguous — a same-file match, an explicit import specifier, or structural containment. |
| `inferred` | A cross-file bare function or typed member call resolved via a unique global name match. |
| `lsp_resolved` / `lsp_dispatch` | Compiler-grade resolutions promoted via optional LSP enrichment passes (`graft build --lsp`) [src/graph/types.ts:34-40](). |

### Ambiguity Policy
* **Drop Over Guessing**: If a cross-file reference matches multiple definitions across different files and no local import or type binding disambiguates it, the edge is **dropped entirely** rather than guessed [src/graph/resolve.ts:10-13]().
* **Preventing Hub Inflation**: Dropping ambiguous cross-file calls prevents central utility names (such as `log`, `set`, or `get`) from generating false incoming edges across unrelated modules, keeping repository maps and blast radiuses precise [test/graph-resolve-typed.test.ts:111-134]().

Sources: `src/graph/resolve.ts`, `src/graph/types.ts`, `test/graph-resolve-typed.test.ts`

---

# Page: Freshness, Caching and Incremental Refresh

# Freshness, Caching and Incremental Refresh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/graph-quality.mjs](scripts/graph-quality.mjs)
- [src/context/build.ts](src/context/build.ts)
- [src/context/check.ts](src/context/check.ts)
- [src/graph/check.ts](src/graph/check.ts)
- [src/graph/extract-cache.ts](src/graph/extract-cache.ts)
- [src/graph/fingerprint.ts](src/graph/fingerprint.ts)
- [src/graph/invariants.ts](src/graph/invariants.ts)
- [src/graph/load.ts](src/graph/load.ts)
- [src/graph/refresh.ts](src/graph/refresh.ts)
- [src/graph/seed.ts](src/graph/seed.ts)
- [src/graph/workspace-cli.ts](src/graph/workspace-cli.ts)
- [src/graph/write.ts](src/graph/write.ts)
- [src/hosts/codex-hooks.ts](src/hosts/codex-hooks.ts)
- [test/graph-invariants.test.ts](test/graph-invariants.test.ts)
- [test/graph-load.test.ts](test/graph-load.test.ts)
- [test/graph-refresh.test.ts](test/graph-refresh.test.ts)
- [test/graph-seed.test.ts](test/graph-seed.test.ts)
- [test/helpers.ts](test/helpers.ts)
- [test/hosts-codex-hooks.test.ts](test/hosts-codex-hooks.test.ts)

</details>



## Purpose and Scope
This page details the incremental refresh, caching, and freshness architecture of Trail-Code (`graft`). To support sub-10ms pre-query gates and ensure AI coding agents operate on accurate structural wiring without incurring LLM costs or expensive full-repo parses, Trail-Code implements a deterministic, multi-layered caching and fingerprinting subsystem. Covered components include working tree fingerprinting (`src/graph/fingerprint.ts`), per-file tree-sitter extraction memoization (`src/graph/extract-cache.ts`), query-time freshness gating and worktree seeding (`src/graph/refresh.ts`, `src/graph/seed.ts`), atomic graph serialization (`src/graph/write.ts`), and structural drift checking (`src/graph/check.ts`).

---

## 1. Working Tree Fingerprints & Fast-Path Drift Detection

To decide whether a query needs to trigger a structural graph rebuild, Trail-Code executes a cheap file-system probe via `probeDrift` that inspects file sizes and modification times (`mtimeMs`) rather than reading or parsing source bytes [src/graph/fingerprint.ts:1-28](). 

Each build produces a compact fingerprint sidecar at `<outDir>/.cache/fingerprint.<stamp>.json` [src/graph/fingerprint.ts:73-75](). The sidecar maps repo-relative file paths to a positional tuple `Print` (`[size, mtimeMs, hash]`) [src/graph/fingerprint.ts:40-41](). 

```typescript
export interface Fingerprint {
  version: number;
  extractor: string;
  files: Record<string, Print>;
  onlyDirs?: string[];
}
```
*Cited from `src/graph/fingerprint.ts:43-57`* [src/graph/fingerprint.ts:43-57]().

If a file's `(size, mtimeMs)` matches the recorded tuple, it is skipped without I/O. Only files whose stats disagree get re-read and content-hashed [src/graph/fingerprint.ts:5-8](). Furthermore, `extractorStamp()` ensures that if the extraction logic changes, the fingerprint sidecar is invalidated alongside the parse cache [src/graph/fingerprint.ts:36-38, 77-82]().

```mermaid
graph TD
    A["probeDrift"] --> B["readFingerprint"]
    B --> C["listSourceStats"]
    C --> D{"statUnchanged?"}
    D -- "Yes" --> E["Reuse Recorded Hash"]
    D -- "No" --> F["readSourceFile & contentHash"]
    F --> G["Compare with Fingerprint"]
    E --> G
    G --> H["Return Drift {changed, added, removed}"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram: Working tree drift detection flow linking `src/graph/fingerprint.ts` functions (`probeDrift`, `readFingerprint`, `statUnchanged`).*  
Sources: `src/graph/fingerprint.ts:1-197` [src/graph/fingerprint.ts:1-196]().

---

## 2. Tier-1 Extraction Caching (`extract-cache.ts`)

`extractFile` is pure and file-local (`rel`, `source`, `lang` → `{nodes, rawEdges}`), enabling an extraction memo at `<outDir>/.cache/extract.<stamp>.json` [src/graph/extract-cache.ts:1-12](). This transforms `buildGraph` from a full-repo parse into an incremental operation that only re-parses modified files [src/graph/extract-cache.ts:5-9]().

Each entry in the cache stores parse outputs and raw edges alongside file metadata [src/graph/extract-cache.ts:39-51]().

```typescript
export interface ExtractEntry {
  size: number;
  mtimeMs: number;
  hash: string;
  nodes: NodeV1[];
  rawEdges: RawEdge[];
  error?: string;
}
```
*Cited from `src/graph/extract-cache.ts:39-51`* [src/graph/extract-cache.ts:39-51]().

To prevent extraction sidecar eviction when multiple versions of `graft` run concurrently (e.g., global `npx` MCP server vs. local hook binary), the cache filename includes the `extractorStamp()` [src/graph/extract-cache.ts:62-78](). The stamp is content-hashed over every module in the extraction directory plus the package version, ensuring grammar or compiler logic upgrades automatically invalidate stale memos [src/graph/extract-cache.ts:114-127]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        E1["extractFile()"]
        E2["extractorStamp()"]
        E3["readJson() / writeJsonAtomic()"]
    end

    A["Source File Modified?"] --> B{"extractorStamp matches?"}
    B -- "No" --> C["Discard Cache & Re-extract via Tree-Sitter"]
    B -- "Yes" --> D{"statUnchanged?"}
    D -- "Yes" --> E["Replay ExtractEntry Nodes & Edges"]
    D -- "No" --> F["Re-run extractFile() & Update Cache"]

    C -.-> E1
    E -.-> E3
    F -.-> E1

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram: Bridging natural language freshness logic to code entities in `src/graph/extract-cache.ts` (`extractFile`, `extractorStamp`).*  
Sources: `src/graph/extract-cache.ts:1-139` [src/graph/extract-cache.ts:1-139]().

---

## 3. Pre-Query Freshness Gate and Locking (`refresh.ts`, `seed.ts`)

To prevent agents from reading stale wiring graphs when files change outside explicit build commands, every retrieval query runs through `ensureFreshGraph` [src/graph/refresh.ts:1-13, 151-156]().

### Core Design Rules
* **$0 and Offline**: Tier-1 extraction only; never invokes LLM summarizers or `--deep` passes [src/graph/refresh.ts:14-16]().
* **Non-Fatal**: If a refresh fails, it degrades safely to the existing graph on disk [src/graph/refresh.ts:17-18]().
* **Concurrency Safe**: Uses `.sync.lock` via `acquireLockIn` to prevent process stampedes during concurrent MCP tool calls [src/graph/refresh.ts:19-21, 108-115]().
* **Targeted Writes**: Rebuilds only the graph, ask sidecar, and fingerprint, leaving markdown cards and session statistics intact [src/graph/refresh.ts:22-27]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        F1["ensureFreshGraph()"]
        F2["probeDrift()"]
        F3["seedGraph()"]
        F4["acquireLockIn()"]
    end

    A["Agent Query Triggered"] --> B["ensureFreshGraph()"]
    B --> C{"No Graph Present?"}
    C -- "Yes" --> D["seedGraph() from Parent Checkout"]
    C -- "No" --> E["probeDrift() on Working Tree"]
    E --> F{"Drift Detected?"}
    F -- "No" --> G["Return Clean (No-op)"]
    F -- "Yes" --> H["acquireLockIn() (.sync.lock)"]
    H --> I["buildGraph({ graphOnly: true })"]
    I --> J["releaseLockIn()"]

    D -.-> F3
    E -.-> F2
    H -.-> F4
    I -.-> F1

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram: Pre-query freshness check and locking flow mapped to `src/graph/refresh.ts` and `src/graph/seed.ts` functions.*  
Sources: `src/graph/refresh.ts:1-156`, `src/graph/seed.ts:1-100` [src/graph/refresh.ts:1-156]().

When executing inside a git worktree where `graft/` is gitignored, `seedGraph` copies the parent checkout's graph into place before evaluating drift [src/graph/refresh.ts:29-33, 125-142](). `releaseOnSignal` binds to `SIGTERM` and `SIGINT` to guarantee locks are released if an agent process is terminated mid-build [src/graph/refresh.ts:80-105]().

---

## 4. Graph Load, Serialization, and Invariance (`write.ts`, `load.ts`, `check.ts`)

The wiring graph is serialized to `<contextDir>/.graph/wiring.json` [src/graph/write.ts:1-10](). To minimize git diff noise, nodes are sorted by `id` and edges by `source`, `relation`, and `target` [src/graph/write.ts:36-41]().

### Body Text Stripping
To reduce storage overhead (~65% of `wiring.json` size), `writeGraph` strips `body_text` from all serialized nodes [src/graph/write.ts:70-82](). Body texts are fully preserved in the in-memory graph and cached within the `ask` token index (`.cache/ask-index.json`), which serves as the exclusive reader for node bodies [src/graph/write.ts:71-76]().

### Atomic Writes
Writes use a temporary file with the process PID (`${path}.${process.pid}.tmp`) followed by `renameSync` to ensure that abrupt process termination or CI timeouts never result in a truncated or corrupt graph file [src/graph/write.ts:44-65]().

### CI Drift Checking (`checkGraph`)
`checkGraph` re-runs Tier-1 extraction without LLM calls and compares the fresh node set against committed graphs [src/graph/check.ts:1-8](). Drift categories include:
* `added`: Definition exists in code but missing from `wiring.json` [src/graph/check.ts:10]().
* `removed`: Node in graph no longer exists in source files [src/graph/check.ts:11]().
* `changed`: Node `body_hash` differs from the committed record [src/graph/check.ts:12]().
* `stale`: Summary state flagged as stale due to body modifications [src/graph/check.ts:13-14]().

```typescript
export interface GraphCheckResult {
  ok: boolean;
  missing: boolean;
  added: string[];
  removed: string[];
  changed: string[];
  stale: string[];
  pending: number;
  pendingIds: string[];
  nodes: number;
}
```
*Cited from `src/graph/check.ts:32-49`* [src/graph/check.ts:32-49]().

Sources:
- `src/graph/check.ts:1-222` [src/graph/check.ts:1-221]()
- `src/graph/write.ts:1-90` [src/graph/write.ts:1-90]()
- `src/graph/load.ts:1-50` [src/graph/load.ts:1-50]()

---

# Page: Graph Traversal, Map and Blast Radius

# Graph Traversal, Map and Blast Radius

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/graft-blast/action.yml](.github/actions/graft-blast/action.yml)
- [.mailmap](.mailmap)
- [src/blast/blast-cli.ts](src/blast/blast-cli.ts)
- [src/blast/blast.ts](src/blast/blast.ts)
- [src/blast/evidence.ts](src/blast/evidence.ts)
- [src/blast/name.ts](src/blast/name.ts)
- [src/blast/owners.ts](src/blast/owners.ts)
- [src/blast/render.ts](src/blast/render.ts)
- [src/graph/map.ts](src/graph/map.ts)
- [src/graph/traverse.ts](src/graph/traverse.ts)
- [src/search/grep.ts](src/search/grep.ts)
- [test/blast-render.test.ts](test/blast-render.test.ts)
- [test/graph-map.test.ts](test/graph-map.test.ts)
- [test/graph-traverse.test.ts](test/graph-traverse.test.ts)

</details>



This page covers the graph traversal engine (`src/graph/traverse.ts`), deterministic repo orientation mapping (`src/graph/map.ts`), and the pull-request impact computation known as blast radius (`src/blast/`). These modules transform the Tier-1 wiring graph into actionable developer tools, CLI commands, and CI reports without requiring runtime LLM invocations for core operations.

---

## 1. Graph Traversal Core (`src/graph/traverse.ts`)

The traversal engine provides the unified graph query interface used by `graft callers`, MCP tools, and structural intent routing [src/graph/traverse.ts:1-14](). 

### Symbol Resolution
The function `resolveSymbol` maps a raw query string (such as `Cache.get`, a bare function name, or a filename) to one or more graph nodes [src/graph/traverse.ts:39-86](). It executes a multi-tier lookup:
1. **Exact & Suffix Match**: Finds non-file nodes whose `name` matches case-insensitively, or whose `id` ends with `#<query>` or `.<query>` [src/graph/traverse.ts:42-45](). It strips mint-time disambiguation ordinals (e.g., `~2`) using `stripOrdinals` so reopened classes or overloaded definitions are correctly indexed [src/graph/traverse.ts:97-112]().
2. **Last-Segment Fallback**: If no direct match is found and the query contains a dot, it isolates the last dot-segment as a bare name (e.g., `hashstructure.Hash` falls back to `Hash`) [src/graph/traverse.ts:46-49, 63-68]().
3. **File Fallback**: If the query looks like a filename (contains `.` and no `#`), it matches `kind: 'file'` nodes [src/graph/traverse.ts:50-53, 70-78]().
4. **Path Filtering (`--in`)**: Restricts candidate nodes to those residing under a normalized path prefix [src/graph/traverse.ts:54-55, 80-84]().

### Edge Walks: Callers, Callees, and Impact
Traversal operates over filtered relations defined in `WALK_RELATIONS` [src/graph/traverse.ts:16]().
* **`callersOf`**: Returns depth-1 incoming edges where `target` equals the symbol id [src/graph/traverse.ts:125-133]().
* **`calleesOf`**: Returns depth-1 outgoing edges where `source` equals the symbol id [src/graph/traverse.ts:136-144]().
* **`impactOf` (and `impactOfMany`)**: Executes a Breadth-First Search (BFS) over incoming walk-relation edges up to `maxDepth` hops to determine downstream dependents ("who breaks if this changes") [src/graph/traverse.ts:152-198](). Nodes are deduplicated by id at their first discovery depth.

```mermaid
flowchart TB
  subcode["Code Entity Space"]
  NodeA["src/cache.ts#Cache.get"]
  NodeB["src/widget.ts#Widget.render"]
  NodeC["pkg/hash.go#Hash"]
  
  Query["resolveSymbol(g, Cache.get)"] --> NodeA
  NodeA -->|"calls"| NodeB
  Impact["impactOf(g, Cache.get, 2)"] --> NodeB
  
  classDef code fill:#EEF2F3,stroke:#9AA4A9,color:#3A4247;
  class NodeA,NodeB,NodeC,Query,Impact code;
```
*Sources: [src/graph/traverse.ts:1-245](), [test/graph-traverse.test.ts:1-166]()*

---

## 2. Repository Mapping & Token Budgeting (`src/graph/map.ts`)

`graft map` builds a deterministic, token-budgeted repo orientation map from the `GraphV1` structure without performing disk I/O or LLM calls [src/graph/map.ts:1-20]().

### Clustering and Split Refinement
Nodes are clustered by their path segments (e.g., first path segment `src/`) [src/graph/map.ts:8-10, 102-105](). To prevent flat structures where a single `src/` directory swallows >60% of all file nodes, `computeDirEntries` executes a recursive refinement pass: any directory group exceeding `SPLIT_THRESHOLD` (0.6) is split one level deeper (e.g., `src` splits into `src/ask`, `src/graph`) [src/graph/map.ts:95-98, 152-210](). If a file sits directly within the split root with no deeper subdirectory, it collapses to a file-level entry (`isFile: true`) without a trailing slash [src/graph/map.ts:41-47, 149-185]().

### Hubs and Hotspots
Hubs within directory entries and global hotspots are ranked by incoming `WALK_RELATIONS` `inDegree`, ensuring that "important" nodes reflect actual wiring coupling rather than line counts [src/graph/map.ts:11-15, 110-128]().

```mermaid
flowchart TB
  Map["buildRepoMap(graph)"] --> Groups["Group by First Path Segment"]
  Groups --> Threshold{"Share > 60%?"}
  Threshold -->|Yes| Split["Split One Level Deeper"]
  Threshold -->|No| Rank["Rank by symbol count & inDegree"]
  Split --> Rank
  
  classDef process fill:#EEF2F3,stroke:#9AA4A9,color:#3A4247;
  class Map,Groups,Threshold,Split,Rank process;
```
*Sources: [src/graph/map.ts:1-350](), [test/graph-map.test.ts:1-186]()*

---

## 3. Blast Radius Computation & Seeding (`src/blast/blast.ts`)

The blast radius command joins git changed line ranges (`src/blast/diff.ts`) with graph incoming edges (`src/graph/traverse.ts`) [src/blast/blast.ts:1-15]().

### Symbol Seeding
Instead of attributing changes solely at the file level, `seedsForFile` maps changed line ranges to the *innermost* symbol whose span overlaps the edit [src/blast/blast.ts:147-168](). If a method changes inside a class, the method symbol is seeded to prevent over-reporting class dependents, while the file node is also seeded to preserve file-level import edges [src/blast/blast.ts:10-15, 154-180]().

```mermaid
flowchart TB
  Diff["git diff line ranges"] --> Find["seedsForFile()"]
  Find --> SpanCheck{"Overlaps symbol span?"}
  SpanCheck -->|Yes| Inner["Select Innermost Symbol"]
  SpanCheck -->|No| FileSeed["Seed File Node"]
  Inner --> BFS["impactOfMany(graph, seeds, depth)"]
  FileSeed --> BFS
  
  classDef step fill:#EEF2F3,stroke:#9AA4A9,color:#3A4247;
  class Diff,Find,SpanCheck,Inner,FileSeed,BFS step;
```
*Sources: [src/blast/blast.ts:1-168](), [src/blast/blast-cli.ts:1-156]()*

---

## 4. Blast Rendering, Evidence, and Owners (`src/blast/render.ts`, `owners.ts`)

`graft blast` formats reports into text, JSON, Mermaid diagrams, or Markdown comments suitable for GitHub pull requests [src/blast/blast-cli.ts:16-40, 112-124]().

### Mermaid Diagrams & Markdown Layout
The Mermaid generator (`mermaidDiagram`) renders impacted areas as categorical circles capped at `MAX_MODULE_BOXES` (5), folding excess nodes into an aggregate tail node (`AX`) [src/blast/render.ts:22-26, 83-105](). Colors are explicitly set to support both dark and light GitHub themes (`#D9EDF3` fill with `#3AA7C9` stroke) [src/blast/render.ts:58-62, 98-103]().

### Ownership Attribution
`attachOwners` parses git history over each affected area to suggest contributors to tag, excluding the pull request author and commits by matching against `.mailmap` canonical identities [src/blast/blast-cli.ts:97-109](), [src/blast/owners.ts](), [.mailmap:1-24]().

```mermaid
flowchart TB
  Report["BlastReport Data"] --> Diag["mermaidDiagram()"]
  Report --> Table["impactTable()"]
  Report --> Owners["attachOwners()"]
  Diag --> MD["markdownReport()"]
  Table --> MD
  Owners --> MD
  MD --> GitHub["GitHub PR Sticky Comment"]
  
  classDef output fill:#EEF2F3,stroke:#9AA4A9,color:#3A4247;
  class Report,Diag,Table,Owners,MD,GitHub output;
```
*Sources: [src/blast/render.ts:1-451](), [.github/actions/graft-blast/action.yml:1-154](), [.mailmap:1-24]()*

---

# Page: Query and Retrieval Layer

# Query and Retrieval Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ask/ask.ts](src/ask/ask.ts)
- [src/ask/fuse.ts](src/ask/fuse.ts)
- [src/context/node-file.ts](src/context/node-file.ts)
- [src/graph/cards.ts](src/graph/cards.ts)
- [test/ask-fusion.test.ts](test/ask-fusion.test.ts)
- [test/ask-scope-comparability.test.ts](test/ask-scope-comparability.test.ts)
- [test/ask.test.ts](test/ask.test.ts)
- [test/context.test.ts](test/context.test.ts)
- [test/covers.test.ts](test/covers.test.ts)

</details>



The query and retrieval layer acts as the active intelligence interface of `graft`, converting plain-language developer queries into lean, ranked context packs (`[src/ask/ask.ts:1-15]()`). Rather than relying on heavy LLM inference or whole-file context dumps for retrieval, this subsystem combines deterministic structural graph traversals (`[src/graph/traverse.ts]`), corpus-wide lexical scoring (BM25/IDF), and cross-scope fusion (`[src/ask/fuse.ts:1-42]()`) to output precise code spans and pointers.

```mermaid
graph TD
  Query["NaturalLanguageQuery: \"find token store and auth callers\""] --> Router["askRoute: src/ask/ask.ts"]
  
  subgraph NaturalLanguageSpace
    Router -->|IntentDetection| Struct["StructuralIntent: resolveSymbol"]
    Router -->|TermOverlap| Lex["LexicalRank: ask-index.json"]
  end

  subgraph CodeEntitySpace
    Struct -->|WalksEdges| Graph["WiringGraph: graft/.graph/wiring.json"]
    Lex -->|ScoresCorpus| Sidecar["IndexFile: src/ask/index-file.ts"]
    Graph --> Result["AskHit: auth.ts:L12-L25"]
    Sidecar --> Result
  end

  Result --> Pack["ContextPack: formatAsk()"]

  Sources: src/ask/ask.ts:1-15, src/ask/fuse.ts:1-42, src/graph/traverse.ts
```

---

## 3.1. ask: Structural and Lexical Ranking

When a user runs `graft ask "<task>"`, the engine evaluates the query's intent. If the query exhibits structural intent (e.g., asking for callers, imports, or dependencies of a specific symbol), the retriever bypasses keyword search entirely and walks the directed edges of the wiring graph using `resolveSymbol` (`[src/ask/ask.ts:1-15]()`). 

For all other queries, it performs lexical ranking over concept nodes and wiring symbols using a build-time term/IDF sidecar. Results undergo deterministic post-processing, including test-file de-ranking (`[test/ask.test.ts:17-22]()`) and strong-match coverage metrics (`[src/ask/ask.ts:133-141]()`), before being formatted into Markdown context packs (`[src/ask/ask.ts:1-15]`).

For detailed mechanisms, scoring formulas, and test de-ranking logic, see [ask: Structural and Lexical Ranking](#3.1).

*Sources:* `[src/ask/ask.ts:1-148]`, `[test/ask.test.ts:17-38]`

---

## 3.2. Scope Fusion and Graph Rank

Monorepos introduce scoring distortion because larger sub-projects naturally dominate corpus-wide statistics. The query layer resolves this via `fuseScopes` (`[src/ask/fuse.ts:127-137]()`), which partitions documents by their scope prefix, ranks them independently against shared repo-wide IDF statistics, and normalizes scores against a global denominator (`[src/ask/fuse.ts:1-42]()`).

Reciprocal Rank Fusion (RRF) combines these partition rankings while strict participation ratios filter out weak, incidental body-token collisions into an `alsoMatched` metadata bucket (`[src/ask/fuse.ts:71-86]()`). Personalized PageRank graph ranking further weights nodes based on local connectivity and relational proximity (`[src/ask/ask.ts:45-48]()`).

For information on monorepo scope comparability, participation thresholds, and personalized PageRank algorithms, see [Scope Fusion and Graph Rank](#3.2).

*Sources:* `[src/ask/fuse.ts:1-137]`, `[src/ask/ask.ts:45-54]`

---

## 3.3. Ask Index Sidecar and Grep Search

To maintain sub-millisecond retrieval speeds without a heavy runtime database, `graft` compiles a token and IDF sidecar file (`ask-index.json`) during graph builds (`[src/ask/index-file.ts]`). This sidecar stores inverted token indexes, document lengths, and frequency stats.

Alongside the sidecar, the `src/search` module provides symbol-grouped regular expression searches. This allows agents to execute precise pattern lookups across indexed codebases, scoping regex execution strictly to relevant candidate symbol boundaries rather than blindly scanning raw disk files.

For details on the sidecar schema, tokenization rules, and regex search internals, see [Ask Index Sidecar and Grep Search](#3.3).

*Sources:* `[src/ask/index-file.ts]`, `[src/ask/ask.ts:50]`

---

## 3.4. Markdown Context Cards and Savings

The passive retrieval channel projects machine-owned graph nodes into readable Markdown files under `graft/` (`[src/context/node-file.ts:1-23]()`, `[src/graph/cards.ts:1-16]()`). Each source file receives a corresponding "wiring card" containing its symbols, line spans (`L<start>-L<end>`), and one-line summaries.

Because agents can read these compact cards (`~150` tokens) instead of opening entire source files, `graft` tracks cumulative token-savings and price accounting (`[src/context/node-file.ts:1-23]()`, `[src/ask/ask.ts:125-127]()`). The `manifest.json` tracker verifies tree freshness and detects structural drift in `O(files)` time without invoking LLMs (`[src/context/node-file.ts:63-74]()`).

```mermaid
graph TD
  SourceCode["SourceFiles: src/ai/providers.ts"] --> GraftBuild["graft build"]
  
  subgraph CodeEntitySpace
    GraftBuild --> WiringJson["graft/.graph/wiring.json"]
    GraftBuild --> CardMd["MarkdownCard: graft/src/ai/providers.md"]
    GraftBuild --> Manifest["Manifest: graft/manifest.json"]
  end

  CardMd --> AgentRead["Agent Ref: Read ~150 tokens instead of whole file"]
  Manifest --> CheckDrift["graft check: O(files) drift detection"]

  Sources: src/context/node-file.ts:1-74, src/graph/cards.ts:1-16
```

For card generation rules, `INDEX.md` layouts, and token-savings accounting models, see [Markdown Context Cards and Savings](#3.4).

*Sources:* `[src/context/node-file.ts:1-74]`, `[src/graph/cards.ts:1-42]`

---

# Page: ask: Structural and Lexical Ranking

# ask: Structural and Lexical Ranking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ask/ask.ts](src/ask/ask.ts)
- [src/ask/file-rank.ts](src/ask/file-rank.ts)
- [src/ask/file-selection.ts](src/ask/file-selection.ts)
- [src/ask/fuse.ts](src/ask/fuse.ts)
- [test/ask-file-rank.test.ts](test/ask-file-rank.test.ts)
- [test/ask-file-selection.test.ts](test/ask-file-selection.test.ts)
- [test/ask-fusion.test.ts](test/ask-fusion.test.ts)
- [test/ask-scope-comparability.test.ts](test/ask-scope-comparability.test.ts)
- [test/ask.test.ts](test/ask.test.ts)

</details>



## Purpose and Scope
This page details the implementation of `graft ask` (`src/ask/ask.ts`), Trail-Code's active querying and retrieval layer. The `ask` engine acts as a deterministic, zero-dollar ($0) active channel that translates plain-word tasks into lean, ranked context packs consisting of precise `file:line` pointers, structural graph neighbours, and inlined source code spans [src/ask/ask.ts:1-15](). It bypasses raw JSON and whole-file dumps, feeding directly into coding agent prompt contexts.

Sources: `src/ask/ask.ts:1-15`

---

## 1. Dual-Mode Query Routing
When a query enters the system via `ask(dir, query, options)`, it is classified into one of two primary execution paths:
- **Structural Mode**: Triggered when queries target relational intent (e.g., "what calls X", "callers of X", "what does X import") [src/ask/ask.ts:8-9](). The engine walks the wiring graph's deterministic edges using [src/graph/traverse.ts:31]() (`resolveSymbol`), returning neighbouring symbols with exact spans and relations [src/ask/ask.ts:8-12]().
- **Lexical Mode**: Triggered for all other natural-language prompts [src/ask/ask.ts:10-11](). It executes a term-overlap rank over pre-indexed concept nodes and wiring symbols (name + signature + summary), leveraging precomputed corpus statistics [src/ask/ask.ts:10-11]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 -->|Query| n1["ask(dir,query) [src/ask/ask.ts:1-1614]"]
    n1 --> n2{"Intent?"}
    n2 -->|Structural| n3["resolveSymbol() [src/graph/traverse.ts:31]"]
    n2 -->|Lexical| n4["loadAskIndexCached() [src/graph/load.js:21]"]
    n3 --> n5["AskHit[] (Neighbour Spans)"]
    n4 --> n6["rankFilesBounded() [src/ask/file-rank.ts:138]"]
    n6 --> n7["fileFirstRoundRobin() [src/ask/file-selection.ts:18]"]
    n5 --> n8["formatAsk() Markdown Context Pack"]
    n7 --> n8
    sub6["CodeEntitySpace"]
    n3 -.->|Walks Wiring Graph| sub6
    n4 -.->|Queries IDF Index| sub6
```
Sources: `src/ask/ask.ts:1-32`, `src/graph/traverse.ts:31`, `src/ask/file-rank.ts:138`, `src/ask/file-selection.ts:18`

---

## 2. Lexical Ranking, BM25/IDF & Metrics
Lexical queries score document candidates using corpus statistics stored at build time (`src/ask/index-file.ts`) [src/ask/ask.ts:50](). To evaluate relevance and quality, the engine computes two distinct coverage metrics on the top hits:
- **`coverage`**: The share ($0 \dots 1$) of distinct query terms matched across the candidate's name, path, and body [src/ask/ask.ts:128-133]().
- **`coverageStrong`**: IDF-weighted matched share restricted exclusively to the **NAME** and **PATH** fields [src/ask/ask.ts:134-142](). This guards against body-only collisions (e.g., variables sharing a common English word), ensuring that `coverageStrong === 0` for incidental hits [src/ask/ask.ts:134-142]().

Sources: `src/ask/ask.ts:50-142`, `src/ask/index-file.ts:1-50`

---

## 3. Test De-Ranking and Path Heuristics
To prevent test suites from dominating lexical search results, the query engine applies a test-penalty heuristic via `isTestPath()` [test/ask.test.ts:17-38](). 

The heuristic inspects file paths for test signatures, recognizing both standard test suffixes/directories (`*.test.ts`, `*.spec.ts`, `__tests__/`, `tests/`) and framework-specific patterns such as pytest filename conventions (`test_*.py` and `conftest.py` residing outside dedicated test directories) [test/ask.test.ts:18-34](). For non-test queries, implementation source files outrank their mirror test files even if the test contains identical literal strings [test/ask.test.ts:40-70](). This de-ranking penalty is dynamically lifted when the query explicitly seeks tests (e.g., containing terms like "tests for") [test/ask.test.ts:40-70]().

Sources: `test/ask.test.ts:1-70`, `src/ask/ask.ts:15`

---

## 4. Monorepo Scope Fusion and Comparability
In multi-project monorepos (e.g., `frontend/` and `backend/` under a single root), corpus-relative scoring can let the largest sub-project drown smaller ones [src/ask/fuse.ts:1-8](). `src/ask/fuse.ts` solves this by partitioning scores by scope while maintaining strict score comparability via two mechanisms [src/ask/fuse.ts:9-12]():
1. **Shared Corpus Statistics**: All scopes are scored against repository-wide IDF and length priors [src/ask/fuse.ts:13-16]().
2. **Shared Normalization Denominator**: `rankScopesAndFuse` divides every scope's raw scores by the **repo-wide maximum raw score** (`globalMaxLex`), rather than normalizing each scope against its own local maximum [src/ask/fuse.ts:17-25]().

### Soft Federation and Gates
Scopes with weak or incidental matches are separated from the primary fused order via a participation gate [src/ask/fuse.ts:31-41](). Controlled by `PARTICIPATION_RATIO` (0.25), `STRONG_FLOOR` (0.1), and `HIGH_FLOOR` (0.5), a scope federates into the combined ranking only if its top document reaches a real threshold of global relevance [src/ask/fuse.ts:81-108](). Non-federating scopes are placed in an `alsoMatched` array to allow suggestions such as `--in scope/` [src/ask/fuse.ts:73-75]().

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub7 -->|Multi-Scope Query| n10["rankScopesAndFuse() [src/ask/fuse.ts:35]"]
    n10 --> n11["Partition By Scope [src/ask/fuse.ts:128]"]
    n11 --> n12["Apply Global Denominator (globalMaxLex) [src/ask/fuse.ts:17]"]
    n12 --> n13{"Passes PARTICIPATION_RATIO (0.25)? [src/ask/fuse.ts:86]"}
    n13 -->|Yes| n14["Reciprocal Rank Fusion (RRF_K = 60) [src/ask/fuse.ts:79]"]
    n13 -->|No| n15["Report in alsoMatched [src/ask/fuse.ts:73]"]
    n14 --> n16["Fused Ranked Array [src/ask/fuse.ts:70]"]
    sub8["CodeEntitySpace"]
    n11 -.->|Scope Prefix Index| sub8
```
Sources: `src/ask/fuse.ts:1-137`, `test/ask-fusion.test.ts:1-60`

---

## 5. Bounded File Ranking and Selection
To aggregate multiple symbol matches within the same source file without inflating file scores artificially, `src/ask/file-rank.ts` implements bounded file ranking [src/ask/file-rank.ts:1-137]().

### Bounded Residual Formula
For each file $F$, candidates are partitioned into a single raw-lexical anchor ($a_F$) and sibling symbols [src/ask/file-rank.ts:128-137](). The file score combines the anchor's base score with a bounded residual derived from binary IDF coverage:
$$a_F = \arg\max \text{rawLexical} \text{ among eligible lexical symbols}$$
$$A_F = \text{coverage}(a_F)$$
$$U_F = \text{union coverage of eligible lexical symbols}$$
$$r_F = \frac{A_F (U_F - A_F)}{U_F}$$
$$P_F = d_a \left[ \ell_a + (1 - \ell_a)r_F + 0.5p_a \right]$$
$$S_F = \max(P_F, \max_j \text{baseline}_j)$$

### File-First Round-Robin Projection
Once individual files and symbols are scored, `src/ask/file-selection.ts` applies `fileFirstRoundRobin()` to group candidate lists by file [src/ask/file-selection.ts:8-21](). It emits file leaders in baseline rank order before surfacing secondary sibling spans from any single file [src/ask/file-selection.ts:8-21]().

Sources: `src/ask/file-rank.ts:1-141`, `src/ask/file-selection.ts:1-45`, `test/ask-file-rank.test.ts:1-64`

---

## 6. Source Inlining, Crux and Token Savings
When executed with the `--source` option, `ask` acts as a substitutive retriever [test/ask.test.ts:1-6](). Instead of forcing the coding agent to open raw files on disk, `ask` slices exact source spans and embeds them directly into the markdown context pack [src/ask/ask.ts:56-68]().

- **Crux Slicing**: By default, `--source` inlines concise semantic summaries ("cruxes") stored on graph nodes [test/ask.test.ts:136-144]().
- **Full Span Escalation**: Passing `--full` instructs the retriever to bypass the crux and inline the complete definition span from disk up to `MAX_SPAN_LINES` (80 lines) [src/ask/ask.ts:99-101](), [test/ask.test.ts:145-147]().
- **Token Accounting**: Using `src/context/savings.js`, the output computes baseline character savings — tracking the size of the distinct files that would have otherwise been read in full [src/ask/ask.ts:20]().

Sources: `src/ask/ask.ts:56-127`, `test/ask.test.ts:136-147`, `src/context/savings.ts:1-50`

---

# Page: Scope Fusion and Graph Rank

# Scope Fusion and Graph Rank

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ask/ask.ts](src/ask/ask.ts)
- [src/ask/fuse.ts](src/ask/fuse.ts)
- [src/ask/graphrank.ts](src/ask/graphrank.ts)
- [src/graph/relations.ts](src/graph/relations.ts)
- [test/ask-fusion.test.ts](test/ask-fusion.test.ts)
- [test/ask-scope-comparability.test.ts](test/ask-scope-comparability.test.ts)
- [test/ask.test.ts](test/ask.test.ts)
- [test/graphrank.test.ts](test/graphrank.test.ts)

</details>



This page documents the technical internals of **Scope Fusion and Graph Rank** in the `graft ask` retrieval engine (`[src/ask/ask.ts:1-15]`). It covers how lexical keyword matches are corrected via Personalized PageRank over the wiring graph (`[src/ask/graphrank.ts:1-16]`), and how multi-scope monorepos are scored comparably without letting large sub-projects drown small ones (`[src/ask/fuse.ts:1-42]`).

---

## 1. Graph-Rank Re-Ranking and Personalized PageRank

Pure term-overlap (lexical) scoring treats every node independently. Consequently, a node that merely shares a token with a query (such as an unrelated UI window overlay) can outrank the actual target node (such as a scroll overlay configuration) purely on word count. The graph engine resolves this via a deterministic lexical-seed to graph-rank pipeline (`[src/ask/graphrank.ts:1-16]`).

The implementation executes Personalized PageRank (Random Walk with Restart) over the undirected wiring graph (`[src/ask/graphrank.ts:113-133]()`). Nodes matching query tokens serve as positive restart weights (`seeds`), and graph mass concentrates on connected clusters rather than isolated lexical collisions.

### Key Functions and Data Structures
- `personalizedPageRank`: Entry point that builds or accepts a graph topology and invokes the runner (`[src/ask/graphrank.ts:123-133]()`).
- `preparePageRankTopology`: Extracts valid walk nodes and adjacency lists, filtering out non-dependency edges (`[src/ask/graphrank.ts:93-110]()`).
- `personalizedPageRankPrepared`: Executes power-iteration with a teleport restart probability (`alpha`) and dangling-mass pooling (`[src/ask/graphrank.ts:137-187]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["Query: \"addNumbers parameter addition\""]
    end
    subgraph "CodeEntitySpace"
        Q --> S1["LexicalSeed: addNumbers (score: 1.0)"]
        Q --> S2["LexicalSeed: strayOverlayConfig (score: 0.9)"]
        S1 -->|"calls"| C1["CodeNode: sumValues"]
        C1 -->|"calls"| C2["CodeNode: primitiveAdd"]
        S1 -.->|"PersonalizedPageRank alpha=0.25"| P1["RankMass: addNumbers (1.0)"]
        S1 -.->|"Walk Propagation"| P2["RankMass: sumValues (0.85)"]
        S2 -.->|"Isolated Sink"| P3["RankMass: strayOverlayConfig (0.12)"]
    end
```
*Sources: `[src/ask/graphrank.ts:1-187]()`, `[src/ask/ask.ts:45-48]()`*

During power iteration, dangling mass (nodes with no outbound dependency edges) is pooled and redistributed back to the seed distribution once per iteration (`[src/ask/graphrank.ts:163-180]()`). This optimizes performance from $O(\text{dangling} \times \text{seeds})$ down to $O(\text{nodes} + \text{seeds})$ on large codebases (`[test/graphrank.test.ts:111-126]()`).

Sources: `[src/ask/graphrank.ts:1-188]`, `[test/graphrank.test.ts:54-150]()`

---

## 2. Scope Fusion and Monorepo Comparability

In a multi-scope repository (such as a monorepo containing `frontend/` and `backend/` sub-projects under a single root), scoring every node against a single pooled corpus allows the largest sub-project to inflate corpus statistics and drown smaller scopes.

`src/ask/fuse.ts` solves this by partitioning evaluation by scope while enforcing **comparability** across scopes via two requirements (`[src/ask/fuse.ts:8-42]()`):
1. **Shared Corpus Statistics**: Every scope is scored against repo-wide Inverse Document Frequency (IDF) and length priors (`[src/ask/fuse.ts:16-20]()`).
2. **Shared Normalization Denominator**: `rankScopesAndFuse` divides every scope's raw score by the maximum raw score across the entire repository, rather than normalizing each scope against its own local best (`[src/ask/fuse.ts:16-20]()`).

### Soft Federation and Participation Ratio

To prevent an incidental keyword collision in a secondary scope from diluting result packs, scopes must clear an absolute participation gate (`[src/ask/fuse.ts:31-41]()`):
- `PARTICIPATION_RATIO`: A scope must achieve a score equal to at least $25\%$ of the global best score (`[src/ask/fuse.ts:86]()`).
- `STRONG_FLOOR` and `HIGH_FLOOR`: Absolute numeric thresholds ensuring that partial name/path matches or broad body-token matches are genuine before a scope federates into the primary rank list (`[src/ask/fuse.ts:100-108]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q2["Query: \"chunk download stream\""]
    end
    subgraph "CodeEntitySpace"
        Q2 --> ScopeA["Scope: backend/"]
        Q2 --> ScopeB["Scope: frontend/"]
        ScopeA --> DocA1["ScopedDoc: downloadChunk (Raw: 10, Norm: 1.0)"]
        ScopeB --> DocB1["ScopedDoc: clientDownloadStream (Raw: 2, Norm: 0.2)"]
        DocA1 -->|"SharedDenominatorNormalization"| FuseCore["fuseScopes() & PARTICIPATION_RATIO 0.25"]
        DocB1 -->|"Below Threshold (<0.25)"| AlsoMatched["alsoMatched: frontend/"]
        FuseCore --> Final["RankedOutput: downloadChunk"]
    end
```
*Sources: `[src/ask/fuse.ts:44-88]`, `[src/ask/ask.ts:22-37]`*

Sources: `[src/ask/fuse.ts:1-416]`, `[test/ask-fusion.test.ts:1-262]`, `[test/ask-scope-comparability.test.ts:1-168]()`

---

## 3. Dependency Wiring and Walk Relations

Graph traversal and personalized PageRank rely on a strict set of relationship types to define valid edges. File-containment edges (`contains`) are deliberately excluded to prevent file nodes from acting as false hubs that flood walks with same-file symbols (`[src/graph/relations.ts:1-11]()`).

The official walk relations defined in `WALK_RELATIONS` are (`[src/graph/relations.ts:14-20]()`):
- `calls`
- `references`
- `imports`
- `implements`
- `extends`

Sources: `[src/graph/relations.ts:1-21]`, `[src/ask/graphrank.ts:18-19]()`

---

# Page: Ask Index Sidecar and Grep Search

# Ask Index Sidecar and Grep Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ask/index-file.ts](src/ask/index-file.ts)
- [src/graph/traverse.ts](src/graph/traverse.ts)
- [src/search/grep-cli.ts](src/search/grep-cli.ts)
- [src/search/grep.ts](src/search/grep.ts)
- [test/ask-index.test.ts](test/ask-index.test.ts)
- [test/graph-extract-dedup.test.ts](test/graph-extract-dedup.test.ts)
- [test/graph-traverse.test.ts](test/graph-traverse.test.ts)
- [test/graph-write.test.ts](test/graph-write.test.ts)
- [test/search-grep.test.ts](test/search-grep.test.ts)

</details>



This page details the implementation and data flow of the `graft ask` build-time token/IDF sidecar (`ask-index.json`) in `src/ask/index-file.ts` [src/ask/index-file.ts:1-159](), and the symbol-grouped regex search engine located in `src/search/grep.ts` [src/search/grep.ts:1-215]() and `src/search/grep-cli.ts` [src/search/grep-cli.ts:1-119]().

---

## 1. Build-Time Ask Index Sidecar (`ask-index.json`)

At query time, `graft ask` performs a lexical pass over every symbol node's name, path, and body. Re-tokenizing up to 32k nodes on every query accounts for approximately 45% of total query execution time. To eliminate this overhead, `graft build` writes a derived token and Inverse Document Frequency (IDF) sidecar to `<outDir>/.cache/ask-index.json` [src/ask/index-file.ts:1-10]().

Because this is a derived, regenerate-anytime cache rather than checked-in graph data, it resides under the gitignored `.cache/` directory [src/ask/index-file.ts:1-10]() (as defined by `CACHE_DIR` in `src/context/node-file.ts`).

### Tokenization and Counting Contract
To ensure parity between build-time indexing and query-time fallback, tokenization and term frequency computations are centralized in `src/ask/index-file.ts` [src/ask/index-file.ts:11-15](). Both `tokenize()` and `counts()` are shared across the build and query paths [src/ask/index-file.ts:38-51]():

- **Stop Words**: Common short words (`the`, `a`, `and`, `to`, etc.) are stripped using a static `STOP` set [src/ask/index-file.ts:27-32]().
- **Subword Splitting**: Identifiers and prose are split on camelCase boundaries, snake_case, kebab-case, and non-alphanumeric characters, then lowercased [src/ask/index-file.ts:34-44]().
- **Term Frequency**: `counts()` aggregates token occurrences into a `Map<string, number>` bag [src/ask/index-file.ts:47-51]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
      RawText["Raw Node Text & Signatures"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
      Tokenize["tokenize(text: string) [src/ask/index-file.ts:38]"]
      Counts["counts(tokens: string[]) [src/ask/index-file.ts:47]"]
      WriteIndex["writeAskIndex(outDir, graph) [src/ask/index-file.ts:98]"]
      SidecarFile["ask-index.json [.cache/ask-index.json]"]
      ReadIndex["readAskIndex(outDir) [src/ask/index-file.ts:138]"]
    end
    RawText --> Tokenize
    Tokenize --> Counts
    Counts --> WriteIndex
    WriteIndex --> SidecarFile
    SidecarFile --> ReadIndex
```

Sources: `src/ask/index-file.ts:1-160`

---

## 2. Sidecar Serialization and Safety Validations

The sidecar structure (`AskIndex`) stores corpus-wide document frequencies (`df`), document count (`docCount`), average body length (`avgBodyLen`), and an array of token bags per document (`docs`) [src/ask/index-file.ts:53-69](). 

### Integrity Checks in `readAskIndex`
To guard against corruption, truncation, or schema drift (which would silently skew IDF scoring), `readAskIndex(outDir)` validates the parsed JSON before returning it [src/ask/index-file.ts:138-159]():
1. Checks that the file exists [src/ask/index-file.ts:141]().
2. Validates `version === 1` [src/ask/index-file.ts:146]().
3. Confirms types for `docCount` and `avgBodyLen` [src/ask/index-file.ts:147-148]().
4. Asserts that `df` and `docs` are arrays [src/ask/index-file.ts:149-150]().
5. Verifies that `docCount` matches `docs.length` [src/ask/index-file.ts:151]().

If any check fails, `readAskIndex` returns `null`, prompting the query engine to fall back to live text tokenization rather than throwing an exception or returning corrupted scores [src/ask/index-file.ts:136-137]().

Sources: `src/ask/index-file.ts:53-160`, `test/ask-index.test.ts:87-130`

---

## 3. Symbol-Grouped Grep Search (`src/search/grep.ts`)

Standard `grep -rn` returns flat lines without context regarding which symbol or function owns a match, making it difficult to distinguish between heavily depended-on code and dead code. `graft grep` combines regex searching with the dependency wiring graph to group hits by their **innermost enclosing symbol** and rank them by **incoming edge count (inDegree)** [src/search/grep.ts:1-11]().

### Core Search Pipeline (`grepGraph`)
The `grepGraph` function executes the following phases [src/search/grep.ts:140-215]():

1. **Compilation**: Compiles the search pattern into a `RegExp`, supporting case-insensitivity (`opts.ignoreCase`) and literal string matching (`opts.fixed`) [src/search/grep.ts:141-143]().
2. **Coupling Metric Calculation**: Invokes `computeInDegree(graph)` to count incoming `WALK_RELATIONS` (`calls`, `extends`, `implements`, `imports`, `references`) for every symbol node in the graph [src/search/grep.ts:126-133]().
3. **Scope Filtering**: Resolves the target file nodes using path prefix filtering via `assertPrefixIndexed` and `pathUnderPrefix` [src/search/grep.ts:149-153]().
4. **Hit Extraction and Innermost Symbol Attribution**:
   - For each matching file, source text is read and split into lines [src/search/grep.ts:161-175]().
   - `symbolsOf(graph, file.path)` extracts all non-file symbol nodes belonging to the file, parsed via their line spans (`Lstart-Lend`) and sorted ascending by start line [src/search/grep.ts:100-109]().
   - For each matching line number, `enclosingSymbol(symbols, line)` identifies the innermost symbol whose span contains the line [src/search/grep.ts:115-122](). If a hit lies outside all symbol spans, it is categorized as a file-level (module-level) group (`symbol: null`) [src/search/grep.ts:37-39]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
      RegexPattern["User Regex Pattern"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
      GrepEngine["grepGraph(graph, repoRoot, pattern) [src/search/grep.ts:140]"]
      InDegree["computeInDegree(graph) [src/search/grep.ts:126]"]
      FileScope["assertPrefixIndexed & pathUnderPrefix [src/graph/scopes.ts]"]
      Symbols["symbolsOf(graph, path) [src/search/grep.ts:100]"]
      Enclose["enclosingSymbol(symbols, line) [src/search/grep.ts:115]"]
    end
    RegexPattern --> GrepEngine
    GrepEngine --> InDegree
    GrepEngine --> FileScope
    GrepEngine --> Symbols
    Symbols --> Enclose
```

Sources: `src/search/grep.ts:1-186`, `test/search-grep.test.ts:93-162`

---

## 4. Grep Grouping, Ranking, and CLI Presentation

Once hits are collected, `grepGraph` organizes them into `GrepGroup` structures and sorts them [src/search/grep.ts:55-56]().

### Sorting and Truncation Rules
- **Group Ordering**: Groups are sorted primarily by `inDegree` descending (highest coupling first), and secondarily by file `path` ascending [src/search/grep.ts:55-56]().
- **Hit Caps**: To prevent flooding token buffers, hits are capped at `maxHits` (default 300). Excess hits are counted in `truncated.hits`, and unreadable files are tallied in `truncated.files` [src/search/grep.ts:58-76](). Truncation warnings are never silent [src/search/grep-cli.ts:42-49]().

### CLI Formatting (`src/search/grep-cli.ts`)
The CLI runner `runGrepCommand` loads the graph via `loadGraphCached`, executes `grepGraph`, and outputs either formatted human reports or JSON [src/search/grep-cli.ts:87-119]().

- **Header Format**: `formatGrepHeader` outputs total hits, symbol counts, file counts, and searched file totals [src/search/grep-cli.ts:37-40]().
- **Zero-Hit Posture**: A zero-hit result is treated as a valid completion (exit code `0`) accompanied by a detailed diagnostic note guiding the user to broaden overly specific queries [src/search/grep-cli.ts:73-78]().

```
"${result.pattern}" — ${result.totalHits} hits in ${result.groups.length} symbols across ${filesHit} files (searched ${result.filesSearched} indexed files)
```

Sources: `src/search/grep-cli.ts:1-120`, `src/search/grep.ts:47-64`

---

# Page: Markdown Context Cards and Savings

# Markdown Context Cards and Savings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/claude/tally.ts](src/claude/tally.ts)
- [src/context/build.ts](src/context/build.ts)
- [src/context/check.ts](src/context/check.ts)
- [src/context/node-file.ts](src/context/node-file.ts)
- [src/context/price.ts](src/context/price.ts)
- [src/graph/cards.ts](src/graph/cards.ts)
- [src/graph/check.ts](src/graph/check.ts)
- [src/graph/workspace-cli.ts](src/graph/workspace-cli.ts)
- [test/claude-tally.test.ts](test/claude-tally.test.ts)
- [test/context.test.ts](test/context.test.ts)
- [test/covers.test.ts](test/covers.test.ts)
- [test/price.test.ts](test/price.test.ts)

</details>



This page covers the markdown context card projection engine, repository freshness verification, and token/price accounting mechanisms in Trail-Code. The system projects machine-readable wiring graphs and LLM-synthesized concept data into human- and agent-readable markdown files (`graft/*.md`, `INDEX.md`), tracks graph and source-file freshness via deterministic hashes, and computes rigorous economic savings metrics (tokens kept out of context windows and their exact dollar value based on session cache hit rates).

---

## 1. Node-File and Card Projection (`graft/*.md`, `INDEX.md`)

The context graph avoids traditional databases, storing its state directly on disk as a folder of plain markdown files under the `graft/` directory [src/context/node-file.ts:2-5](). Each file serves a dual purpose: YAML frontmatter carries canonical, machine-owned identity, provenance, and edge definitions, while the body provides prose summaries, documentation, and human-authored notes [src/context/node-file.ts:7-19]().

### Concept Nodes and File Cards
Concept nodes represent architectural subsystems, services, APIs, and high-level concepts generated during deep context builds (`graft build`) [src/context/build.ts:2-13](). Alongside concept nodes, `src/graph/cards.ts` projects the deterministic Tier-1 wiring graph into per-file markdown cards mirroring the source tree under `graft/` (e.g., `graft/src/ai/providers.md`) [src/graph/cards.ts:2-10](). Each card details symbols with their `L<start>-L<end>` spans and signature one-liners, allowing coding agents to read ~150 tokens per file instead of full source trees [src/graph/cards.ts:2-11]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ConceptNode[""graft/auth-service.md (Concept Node)""]
        FileCard[""graft/src/ai/providers.md (File Card)""]
    end

    subgraph "Code Entity Space"
        GraphV1Data[""GraphV1 Node / Edge JSON""]
        SourceFile[""src/ai/providers.ts Source File""]
    end

    ConceptNode -->|references| GraphV1Data
    FileCard -->|mirrors| SourceFile
    GraphV1Data -->|extracted by extractFile| SourceFile

    Sources: src/context/node-file.ts:45-61, src/graph/cards.ts:30-43
```

### Manifest and Frontmatter Invariants
A generated `manifest.json` file resides in the context root, tracking the whole-graph fingerprint (`repoDigest`), model metadata, a complete file-to-hash map (`files`), and a fast-read node roster (`nodes`) [src/context/node-file.ts:63-74](). 

Sources: `src/context/node-file.ts:1-74`, `src/graph/cards.ts:1-43`

---

## 2. Context Build and Freshness Verification (`init` & `check`)

To guarantee that committed context graphs and wiring projections remain synchronized with the underlying source code without incurring LLM costs or network latency during routine development, Trail-Code implements deterministic verification pipelines.

### Freshness Check Architecture
The `checkContext` function (`src/context/check.ts`) re-hashes recorded source files and compares them against the manifest [src/context/check.ts:39-88](). It identifies four core categories of drift:
1. `contentDrift`: Recorded source file bytes have changed [src/context/check.ts:28]().
2. `removed`: Recorded source files no longer exist on disk [src/context/check.ts:29]().
3. `coverage`: Source code files exist on disk that lack graph representation [src/context/check.ts:30]().
4. `indexDrift`: Node frontmatter disagrees with manifest hashes or file rosters (catching manual edits) [src/context/check.ts:31]().

```mermaid
graph TD
    subgraph "Check Pipeline"
        ReadManifest[""readManifest(outDir)""]
        ListFiles[""listContextFiles(root, outDir)""]
        HashFiles[""contentHash(source)""]
        CompareManifest[""Compare recorded vs disk hashes""]
    end

    subgraph "Drift Categories"
        ContentDrift[""contentDrift (hash mismatch)""]
        Removed[""removed (missing from disk)""]
        Coverage[""coverage (unindexed source)""]
        IndexDrift[""indexDrift (frontmatter mismatch)""]
    end

    ReadManifest --> CompareManifest
    ListFiles --> HashFiles
    HashFiles --> CompareManifest
    CompareManifest --> ContentDrift
    CompareManifest --> Removed
    CompareManifest --> Coverage
    CompareManifest --> IndexDrift

    Sources: src/context/check.ts:39-112, src/graph/check.ts:59-158
```

Similarly, `checkGraph` (`src/graph/check.ts`) re-runs Tier-1 tree-sitter extraction over source files and diffs fresh node identifiers and `body_hash` values against committed graphs [src/graph/check.ts:1-158]().

Sources: `src/context/check.ts:1-112`, `src/graph/check.ts:1-161`

---

## 3. Token Savings and Price Accounting

Trail-Code measures and reports the precise token volume kept out of agent context windows, translating those metrics into dollar values based on model pricing and cache-hit multipliers [src/claude/tally.ts:1-22](), [src/context/price.ts:1-15]().

### Measuring Saved vs. Said
While the internal accumulator (`state.ts`) logs every `[graft] tokens saved ≈ N` footer generated during tool executions, the `src/claude/tally.ts` module evaluates whether the assistant's final response actually communicated that tally to the user (`hasSavingsTally`) [src/claude/tally.ts:1-47](). It reads the tail of the host session transcript JSONL (`lastAssistantTurn`) to verify if the agent included a phrasing such as `graft saved ~12,400 tokens this turn` [src/claude/tally.ts:31-47]().

```mermaid
graph TD
    subgraph "Savings Accounting Engine"
        PostToolUse[""PostToolUse Accumulator""]
        TranscriptTail[""lastAssistantTurn(transcriptPath)""]
        TallyCheck[""hasSavingsTally(text)""]
        PriceModel[""turnInputCostMicros(usage)""]
    end

    subgraph "Economic Output"
        TokenCount[""Saved Tokens Total""]
        BlendedRate[""Blended Rate (Cache Multipliers)""]
        DollarValue[""dollarsSaved(tokens, cost, billed)""]
    end

    PostToolUse --> TokenCount
    TranscriptTail --> TallyCheck
    TokenCount --> DollarValue
    PriceModel --> BlendedRate
    BlendedRate --> DollarValue

    Sources: src/claude/tally.ts:1-143, src/context/price.ts:36-92
```

### Price and Cache Multiplier Accounting
Pricing computations in `src/context/price.ts` avoid hardcoded defaults or unvalidated assumptions [src/context/price.ts:1-15](). Model families are mapped to list input prices per million tokens (`INPUT_USD_PER_MTOK`) [src/context/price.ts:19-25](). Costs account for cache dynamics: cache writes incur a `1.25x` multiplier (`CACHE_CREATE_MULTIPLIER`), while cache reads (the majority of long agent sessions) cost a tenth of list price (`CACHE_READ_MULTIPLIER`) [src/context/price.ts:37-51](). 

The blended rate (`costMicros / tokensBilled`) continuously updates as sessions progress, ensuring accurate dollar savings projections (`dollarsSaved`) without falling back to inaccurate list-price approximations [src/context/price.ts:75-92]().

Sources: `src/claude/tally.ts:1-143`, `src/context/price.ts:1-100`

---

# Page: Agent Host Integration

# Agent Host Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/claude/format.ts](src/claude/format.ts)
- [src/claude/hooks.ts](src/claude/hooks.ts)
- [src/claude/skill-template.ts](src/claude/skill-template.ts)
- [src/hosts/antigravity.ts](src/hosts/antigravity.ts)
- [src/hosts/init.ts](src/hosts/init.ts)
- [src/hosts/mcp-config.ts](src/hosts/mcp-config.ts)
- [src/hosts/registry.ts](src/hosts/registry.ts)
- [test/claude-format.test.ts](test/claude-format.test.ts)
- [test/hosts-antigravity.test.ts](test/hosts-antigravity.test.ts)
- [test/hosts-init.test.ts](test/hosts-init.test.ts)
- [test/hosts-mcp-config.test.ts](test/hosts-mcp-config.test.ts)
- [test/hosts-registry.test.ts](test/hosts-registry.test.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of how `graft` (and its alias `trail`) integrates into various AI agent hosts such as Claude Code, Cursor, Codex, and other supported coding environments. The engine bridges local context graphs with autonomous agent runtimes through automated host detection, configuration file merging, hook injection, session state persistence, and standard Model Context Protocol (MCP) server endpoints.

For deep technical details, see the child pages:
- [Host Registry and init/uninstall Planning](#4.1)
- [Claude Code Hooks and Session Lifecycle](#4.2)
- [Session State, Statusline and Metrics](#4.3)
- [MCP Server and Tools](#4.4)

---

## Host Registry and Init Planning

The host integration framework relies on a centralized registry located in `src/hosts/registry.ts` which tracks known target environments like Cursor, Gemini CLI, Claude Code, Codex, and Google Antigravity `[src/hosts/registry.ts:29-124]()`. During initialization (`graft init`), the engine probes the environment using directory checks via `detectHosts()` to identify active hosts and determine whether to write owned instruction files or upsert fenced sections into user-managed files `[src/hosts/init.ts:41-66]()`.

```mermaid
graph TD
Title["Host Discovery and Wiring Pipeline"]
NL1["User Workspace and IDE Presence"] -->|Probed by| N1["detectHosts src/hosts/registry.ts:130-132"]
N1 -->|Selected Targets| N2["runHostsInit src/hosts/init.ts:41-101"]
N2 -->|Merges MCP Configuration| N3["registerMcpConfigs src/hosts/mcp-config.ts:80-106"]
N2 -->|Installs Host Hooks| N4["installCodexHooks src/hosts/init.ts:83-92"]
```
Sources: `[src/hosts/registry.ts:130-132](), [src/hosts/init.ts:41-101](), [src/hosts/mcp-config.ts:80-106]()`

For details, see [Host Registry and init/uninstall Planning](#4.1).

---

## Claude Code Hooks and Session Lifecycle

Claude Code integration is driven by a lifecycle hook dispatcher that intercepts shell and prompt events. When a user submits a prompt, `readStdin()` parses the payload `[src/claude/hooks.ts:39-43]`, and `promptAskTimeout()` computes a safe execution window based on installed settings to prevent SIGKILL timeouts during graph lookups `[src/claude/hooks.ts:76-80]`. The prompt injection gate (`relevantRetrieval`) evaluates lexical and structural coverage to decide whether to inject context cards or fallback to a named command nudge `[src/claude/format.ts:110-128]()`.

```mermaid
graph TD
Title["Claude Code Prompt Injection and Status Pipeline"]
NL2["User Prompt Event"] -->|Parsed via| H1["readStdin src/claude/hooks.ts:39-43"]
H1 -->|Evaluates Budget| H2["promptAskTimeout src/claude/hooks.ts:76-80"]
H2 -->|Gates Injection| H3["relevantRetrieval src/claude/format.ts:110-128"]
H3 -->|Renders UI Bar| H4["renderStatusline src/claude/format.ts:27-56"]
```
Sources: `[src/claude/hooks.ts:39-43](), [src/claude/hooks.ts:76-80](), [src/claude/format.ts:27-56]()`

For details, see [Claude Code Hooks and Session Lifecycle](#4.2).

---

## Session State, Statusline and Metrics

The integration layer tracks session longevity, token savings, and freshness state, rendering a real-time status bar via `renderStatusline()` `[src/claude/format.ts:27-56]()`. Session state is persisted to disk to track cumulative savings, injected learnings, and blast radius metrics across turns.

For details, see [Session State, Statusline and Metrics](#4.3).

---

## MCP Server and Tools

To support standardized tool use across IDEs and agent runtimes, `graft` exposes a fully compliant Model Context Protocol (MCP) server over `stdio`. The server registers specialized code navigation and graph query tools such as `graft_find_code` and `graft_file_api`, allowing LLM hosts to query the deterministic wiring graph directly.

For details, see [MCP Server and Tools](#4.4).

---

# Page: Host Registry and init/uninstall Planning

# Host Registry and init/uninstall Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/hosts/antigravity.ts](src/hosts/antigravity.ts)
- [src/hosts/claude-global.ts](src/hosts/claude-global.ts)
- [src/hosts/config-write.ts](src/hosts/config-write.ts)
- [src/hosts/cursor-hooks.ts](src/hosts/cursor-hooks.ts)
- [src/hosts/init.ts](src/hosts/init.ts)
- [src/hosts/instructions.ts](src/hosts/instructions.ts)
- [src/hosts/mcp-config.ts](src/hosts/mcp-config.ts)
- [src/hosts/plan.ts](src/hosts/plan.ts)
- [src/hosts/registry.ts](src/hosts/registry.ts)
- [src/hosts/retract.ts](src/hosts/retract.ts)
- [src/hosts/sections.ts](src/hosts/sections.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [test/claude-skill-template.test.ts](test/claude-skill-template.test.ts)
- [test/hosts-antigravity.test.ts](test/hosts-antigravity.test.ts)
- [test/hosts-claude-global.test.ts](test/hosts-claude-global.test.ts)
- [test/hosts-init.test.ts](test/hosts-init.test.ts)
- [test/hosts-instructions.test.ts](test/hosts-instructions.test.ts)
- [test/hosts-mcp-config.test.ts](test/hosts-mcp-config.test.ts)
- [test/hosts-registry.test.ts](test/hosts-registry.test.ts)
- [test/hosts-retract.test.ts](test/hosts-retract.test.ts)
- [test/hosts-sections.test.ts](test/hosts-sections.test.ts)
- [test/mcp-server.test.ts](test/mcp-server.test.ts)

</details>



## Purpose and Scope
The host integration subsystem (`src/hosts/`) manages how `graft` (or `trail`) binds itself into various AI coding agents, editors, and CLI tools. It provides a centralized registry of target hosts (`src/hosts/registry.ts`), dry-run execution planning (`src/hosts/plan.ts`), file application and section management (`src/hosts/init.ts`, `src/hosts/sections.ts`), Model Context Protocol (MCP) server registration (`src/hosts/mcp-config.ts`), editor-specific hook installers (`src/hosts/cursor-hooks.ts`, `src/hosts/codex-hooks.ts`), and a complete retraction pipeline (`src/hosts/retract.ts`).

Sources: `src/hosts/registry.ts:1-124`, `src/hosts/init.ts:1-101`, `src/hosts/plan.ts:1-99`, `src/hosts/sections.ts:1-92`

---

## The Host Registry and Detection Architecture
The host registry defines every supported AI coding environment as an instance of `HostTarget` inside `src/hosts/registry.ts`. Each target declares its identifier, human-readable name, writing strategy (`kind: 'section'` vs `kind: 'owned'`), target file path relative to the repo root (`relPath`), content generator (`content()`), and a detection probe (`detect()`).

### Host Targets and File Strategies
- **`kind: 'section'`**: Appends or updates a marker-fenced block (e.g., `<!-- graft:start -->`) inside a user-owned configuration file (e.g., `AGENTS.md`, `GEMINI.md`, `.github/copilot-instructions.md`). User-authored prose outside the markers is preserved.
- **`kind: 'owned'`**: Completely owns the target file (e.g., `.cursor/rules/graft.mdc`, `.adal/skills/graft/SKILL.md`, `.kiro/steering/graft.md`), overwriting it on every initialization run.

### Diagram: Natural Language Space to Code Entity Space (Host Registry)
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL_Cursor["Cursor IDE"]
    NL_Codex["Codex & AGENTS.md CLI"]
    NL_Kiro["Kiro Steering"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CE_Registry["src/hosts/registry.ts:HOSTS"]
    CE_Cursor["cursorRule() in src/hosts/instructions.ts"]
    CE_Agents["instructionBody in src/hosts/instructions.ts"]
    CE_Kiro["kiroSteering in src/hosts/instructions.ts"]
  end

  NL_Cursor --> CE_Cursor
  NL_Codex --> CE_Agents
  NL_Kiro --> CE_Kiro
  CE_Cursor --> CE_Registry
  CE_Agents --> CE_Registry
  CE_Kiro --> CE_Registry
```
Sources: `src/hosts/registry.ts:19-124`, `src/hosts/instructions.ts:1-120`

---

## Init Planning and Execution (`runHostsInit`)
Before writing changes, `graft init` builds an execution plan using `planInit` (`src/hosts/plan.ts`). The initialization runner `runHostsInit` (`src/hosts/init.ts`) evaluates selected hosts, processes configuration files, registers MCP endpoints, and installs hooks.

### Selection and Execution Flow
1. **Host Selection**: Determined via explicit arguments (`opts.agents`), the `--all` flag, or automated environment probing (`detectHosts`) using `DetectProbe` (`src/hosts/registry.ts:13-17`).
2. **File Mutation**:
   - Owned files are written via `writeOwned` (`src/hosts/init.ts:33-39`), which checks for byte equality before hitting the filesystem to avoid unnecessary disk churn.
   - Section-fenced files are routed through `upsertSection` (`src/hosts/sections.ts:61-92`).
3. **MCP & Hook Integration**: Registers server entrypoints in JSON/TOML configurations and links session hooks.

### Diagram: Execution Flow of runHostsInit
```mermaid
graph TD
  Start["cli.ts init command"] --> Plan["planInit in src/hosts/plan.ts"]
  Plan --> Detect["detectHosts in src/hosts/registry.ts"]
  Detect --> Selection{"Host Selected?"}
  Selection -->|Owned| WriteOwned["writeOwned in src/hosts/init.ts"]
  Selection -->|Section| Upsert["upsertSection in src/hosts/sections.ts"]
  WriteOwned --> Mcp["registerMcpConfigs in src/hosts/mcp-config.ts"]
  Upsert --> Mcp
  Mcp --> Hooks["installCodexHooks / installCursorHooks"]
  Hooks --> Result["Return HostsInitResult"]
```
Sources: `src/hosts/init.ts:41-101`, `src/hosts/plan.ts:69-94`, `src/hosts/registry.ts:130-132`

---

## Section Writers and Fenced Markers (`src/hosts/sections.ts`)
To modify shared instruction files without destroying user documentation, `src/hosts/sections.ts` implements strict marker-fenced region management using `START` (`<!-- graft:start -->`) and `END` (`<!-- graft:end -->`) markers.

### Key Functions
- `fencedBlock(body, eol, markers)`: Formats the payload enclosed by specified comment markers, normalizing carriage returns (`\r`).
- `upsertSection(filePath, body, markers)`: Orchestrates three outcomes:
  1. **Creation**: If the file is missing, creates parent directories and writes the fenced block.
  2. **Appended**: If markers are absent, appends the block separated by a blank line.
  3. **Replaced**: If valid start/end markers exist on their own lines, swaps out the inner payload while maintaining existing line endings (`detectEol`).

```ts
export function upsertSection(filePath: string, body: string, markers: Markers = GRAFT_MARKERS): { action: UpsertAction }
```
Sources: `src/hosts/sections.ts:1-92`, `test/hosts-sections.test.ts:1-112`

---

## MCP Configuration and Server Launch (`src/hosts/mcp-config.ts`)
`src/hosts/mcp-config.ts` handles registering the `graft` Model Context Protocol server across various host formats (`json` and `toml`).

### Key Mechanisms
- **JSON Keyed Merge**: `mergeJsonKey` loads existing JSON configuration objects, safely inserts or updates the `graft` server definition under the target key (e.g., `mcpServers`), and preserves foreign servers and settings. Unparseable JSON files are skipped entirely (`'skipped-unparseable'`).
- **TOML Section Strip/Append**: `stripTomlSection` and `upsertCodexToml` perform line-based manipulation of TOML configuration files to prevent old `npx` launch paths from becoming permanently frozen.
- **Server Launch Strategy**: `serverEntry()` resolves the optimal execution command. If `GRAFT_MCP_NPX` is forced or `graft` is missing from the system path, it falls back to `npx -y @nanonets/graft mcp`.

Sources: `src/hosts/mcp-config.ts:1-148`, `test/hosts-mcp-config.test.ts:1-100`

---

## Hooks and Specialized Platform Integrations
Host initialization also provisions environment-specific hook scripts and global companion skills:
- **Codex Hooks (`src/hosts/codex-hooks.ts`)**: Installs user-level session hooks under `~/.codex/hooks/graft/`.
- **Cursor Hooks (`src/hosts/cursor-hooks.ts`)**: Configures repository-local hook integrations inside `.cursor/hooks.json`.
- **Google Antigravity (`src/hosts/antigravity.ts`)**: Deploys global agent skills when Antigravity directory structures are identified.

Sources: `src/hosts/init.ts:83-100`, `src/hosts/registry.ts:87-99`

---

## Retraction and Cleanup (`src/hosts/retract.ts`)
`src/hosts/retract.ts` implements the inverse operation of `init`. Because `init` is strictly additive across successive runs with different host selections, `retract` walks all registered host targets, MCP configs, hook files, and settings entries to strip `graft` contributions.

### Core Invariants
1. **Never delete foreign content**: Only marker-fenced regions, graft-owned files, and `graft`-named keys are removed. Foreign MCP servers and user rules remain untouched.
2. **Never leave an empty shell**: If removing graft's contribution leaves a configuration file completely blank (`isBlank`), the file itself is unlinked from disk, and empty parent directories are pruned (`pruneEmptyDirs`).

Sources: `src/hosts/retract.ts:1-124`, `test/hosts-retract.test.ts:1-90`

---

# Page: Claude Code Hooks and Session Lifecycle

# Claude Code Hooks and Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/claude/format.ts](src/claude/format.ts)
- [src/claude/hooks.ts](src/claude/hooks.ts)
- [src/claude/init.ts](src/claude/init.ts)
- [src/claude/paths.ts](src/claude/paths.ts)
- [src/claude/settings-merge.ts](src/claude/settings-merge.ts)
- [src/claude/shim-template.ts](src/claude/shim-template.ts)
- [src/claude/skill-template.ts](src/claude/skill-template.ts)
- [src/claude/sync-run.ts](src/claude/sync-run.ts)
- [test/claude-format.test.ts](test/claude-format.test.ts)
- [test/claude-hooks.test.ts](test/claude-hooks.test.ts)
- [test/claude-init.test.ts](test/claude-init.test.ts)
- [test/claude-paths.test.ts](test/claude-paths.test.ts)
- [test/claude-settings-merge.test.ts](test/claude-settings-merge.test.ts)
- [test/claude-shim-resolve.test.ts](test/claude-shim-resolve.test.ts)
- [test/claude-shim-template.test.ts](test/claude-shim-template.test.ts)
- [test/upkeep-hooks.test.ts](test/upkeep-hooks.test.ts)

</details>



## Purpose and Scope

This page documents the integration layer between Trail-Code (`graft` / `trail`) and host environments, focusing specifically on Claude Code. It covers the hook event dispatcher, the prompt injection gate, file edit blast radius computation, asynchronous background synchronization, committed shim templates, settings merging, and initialization orchestration.

Sources: [`src/claude/hooks.ts:1-140`](), [`src/claude/init.ts:1-137`](), [`src/claude/settings-merge.ts:1-146`]()

---

## 1. Initialization and Settings Management

The initialization sequence sets up a consumer repository for Claude Code interaction by writing localized shims, registering MCP servers, injecting permissions, and configuring event hooks. 

Repo initialization is orchestrated by `runInit` in `src/claude/init.ts:80-136`, which validates or creates `.claude/settings.json` through `mergeGraftSettings` defined in `src/claude/settings-merge.ts:117-146`. 

```mermaid
graph TD
    InitCall["runInit(dir, opts)"] --> TargetGen["claudeTargetsFor(dir, name)"]
    TargetGen --> ReadSettings["Read .claude/settings.json"]
    ReadSettings --> Merge["mergeGraftSettings(existing, opts)"]
    Merge --> WriteSettings["Write merged settings.json"]
    Merge --> WriteShims["Write statusline-shim & hooks-shim"]
    Merge --> WriteSkill["Write SKILL.md"]
    Merge --> RegisterMcp["mergeJsonKey (.mcp.json)"]
    Merge --> GlobalInstall["installClaudeGlobal(...)"]
    
    sub:SettingsMerge["src/claude/settings-merge.ts"]
    sub:Init["src/claude/init.ts"]
```
*Figure 1: Initialization and Settings Data Flow*

Sources: [`src/claude/init.ts:80-136`](), [`src/claude/settings-merge.ts:117-146`]()

### Hook Block Definitions

`mergeGraftSettings` injects structured hook blocks into Claude Code's settings file for events including `PostToolUse`, `UserPromptSubmit`, `SessionStart`, and `Stop` [src/claude/settings-merge.ts:35-61]():

| Claude Event | Matcher / Target | Command Executed | Timeout (ms) | Purpose |
| --- | --- | --- | --- | --- |
| `PostToolUse` | `Write\|Edit\|MultiEdit` | `node helpers/graft-hooks.cjs post-edit` | 10000 | Marks graph dirty, records edited file path |
| `PostToolUse` | `Bash\|mcp__graft__\|Read\|Grep\|Glob` | `node helpers/graft-hooks.cjs tool-savings` | 8000 | Computes usage mix and accumulates token savings |
| `UserPromptSubmit` | *(All prompts)* | `node helpers/graft-hooks.cjs prompt` | 15000 | Injects context packs, notes, and overlap warnings |
| `SessionStart` | *(Session init)* | `node helpers/graft-hooks.cjs session-start` | 8000 | Initializes session state and background telemetry |
| `Stop` | *(Session termination)* | `node helpers/graft-hooks.cjs stop` | 8000 | Flushes session metrics and closes telemetry queues |

Sources: [`src/claude/settings-merge.ts:35-61`](), [`src/claude/hooks.ts:1-140`]()

---

## 2. Shim Architecture and Version-Aware Resolution

To avoid baking machine-specific absolute paths into committed repository files (such as `/Users/<name>/.nvm/...`), Trail-Code commits lightweight CommonJS shims into `.claude/helpers/` [src/claude/shim-template.ts:8-16](). 

These shims locate the running `@trailhq/trail` or `@nanonets/graft` package on the host machine dynamically at runtime using a five-tier priority candidate lookup [src/claude/shim-template.ts:18-40]():

```mermaid
graph TD
    Start["Shim Invoked"] --> Tier1["1. Remembered Install (install.json)"]
    Tier1 -->|Found & Valid| Resolve["Select Highest Version"]
    Tier1 -->|Miss| Tier2["2. Local node_modules"]
    Tier2 -->|Found| Resolve
    Tier2 -->|Miss| Tier3["3. Legacy execDir/../lib"]
    Tier3 -->|Found| Resolve
    Tier3 -->|Miss| Tier4["4. PATH bin resolution (trail/graft)"]
    Tier4 -->|Found| Resolve
    Tier4 -->|Miss| Tier5["5. npm root -g (Fallback)"]
    Tier5 --> Resolve

    sub:Shim["src/claude/shim-template.ts"]
```
*Figure 2: Shim Version-Aware Resolution Strategy*

### Resolution Rules
1. **Remembered Path Security**: The remembered path is loaded from `install.json` in the trail home (`~/.trail/install.json`) [src/claude/shim-template.ts:61-68](). It verifies user ownership (`st.uid === process.getuid()`) and permissions (`st.mode & 0o022`) to prevent unauthorized code execution [src/claude/shim-template.ts:65]().
2. **Highest Version Selection**: Among all candidates discovered, the shim computes semantic versions via `versionOf()` and picks the highest version using `newer()`, preventing stale global installs from pinning consumer repos permanently [src/claude/shim-template.ts:118-146]().

Sources: [`src/claude/shim-template.ts:1-187`](), [`test/claude-shim-template.test.ts:1-125`]()

---

## 3. Hook Event Dispatcher and Execution

The hooks runner (`src/claude/hooks.ts`) processes events routed from the shim. Stdin input payloads are read and parsed safely via `readStdin()` [src/claude/hooks.ts:39-43]().

```mermaid
graph TD
    NLSpace["Natural Language Space: Agent Prompt / Edit Action"] --> ClaudeHost["Claude Code Host Environment"]
    ClaudeHost --> Shim["Committed Shim (.claude/helpers/graft-hooks.cjs)"]
    Shim --> Dispatcher["Entity Dispatcher: src/claude/hooks.ts:main()"]
    
    Dispatcher -->|"post-edit"| HandleEdit["Mark graph dirty & update lastFile"]
    Dispatcher -->|"prompt"| HandlePrompt["promptAskTimeout() & graft ask"]
    Dispatcher -->|"tool-savings"| HandleSavings["recordToolUse() & tally stats"]
    Dispatcher -->|"session-start"| HandleStart["Initialize SessionState"]
    Dispatcher -->|"stop"| HandleStop["flushClosedSessions()"]

    sub:Bridge["Natural Language Space to Code Entity Space"]
```
*Figure 3: Hook Dispatcher Bridge from Host Action to Code Execution*

### Timeout Enforcement for Prompts
To prevent Claude Code from killing hook executions prematurely, `promptAskTimeout` dynamically reads the installed timeout value from local settings files, applying headroom overhead (`HOOK_OVERHEAD_MS`) to allow graceful output emission [src/claude/hooks.ts:76-80]():

```typescript
export function promptAskTimeout(dir: string): number {
  const installed = installedHookTimeout(dir, 'UserPromptSubmit');
  if (installed === null) return CHILD_TIMEOUT_MS - HOOK_OVERHEAD_MS;
  return Math.max(MIN_CHILD_TIMEOUT_MS, installed - HOOK_OVERHEAD_MS);
}
```

Sources: [`src/claude/hooks.ts:1-140`](), [`test/claude-hooks.test.ts:1-138`]()

---

## 4. Prompt Injection Gate and Blast Radius

When a user submits a prompt (`UserPromptSubmit`), the hook invokes retrieval logic to inject context. However, injections are strictly governed by relevance gates to avoid flooding agent context with noisy matches.

### Relevance Gate (`relevantRetrieval`)
The prompt injection gate evaluates lexical coverage (`coverage`) and symbol-name match strength (`coverageStrong`) against thresholds established in federation floors [src/claude/format.ts:4-7](), [src/claude/format.ts:100-138]():
* **Strong Symbol Match**: If `coverageStrong` clears the required threshold, context is injected even if broad lexical coverage is low [test/claude-format.test.ts:125-129]().
* **Weak Match Fallback**: If both metrics fall below thresholds, the context pack is suppressed and replaced by a named CLI nudge (`graft ask`) [src/claude/format.ts:117-123]().

### Blast Radius on Edit
When files are edited, `formatBlastRadius` computes incoming dependencies to inform the agent of ripple effects across the wiring graph [src/claude/format.ts:72-83]():

```typescript
export function formatBlastRadius(w: GraphV1, filePath: string, cap = 8): string | null {
  const edges = incomingEdges(w, filePath);
  if (!edges.length) return null;
  const byId = new Map((w.nodes ?? []).map((n) => [n.id, n]));
  const items = edges.slice(0, cap).map((e) => {
    const n = byId.get(e.source);
    const label = n ? `${n.name} (${basename(n.path)})` : e.source;
    return ` • ${e.relation} ← ${label}`;
  });
  const more = edges.length > cap ? `\n • +${edges.length - cap} more` : '';
  return `[graft] blast radius for ${basename(filePath)}, who depends on it:\n${items.join('\n')}${more}`;
}
```

Sources: [`src/claude/format.ts:1-347`](), [`test/claude-format.test.ts:1-231`]()

---

## 5. Asynchronous Sync and Background Run

To maintain graph freshness without blocking agent turns, edit hooks mark the state dirty (`dirty: true`), and background synchronization handles incremental rebuilds (`runSync`) [test/claude-hooks.test.ts:18-30](). 

`runSync` acquires a synchronization lock (`.sync.lock`), invokes graph rebuilding safely, clears dirty flags upon success, and ensures locks are always released even if builds fail (money-safe failure handling) [test/claude-hooks.test.ts:80-135]().

Sources: [`src/claude/hooks.ts:1-140`](), [`test/claude-hooks.test.ts:80-135`]()

---

# Page: Session State, Statusline and Metrics

# Session State, Statusline and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/helpers/graft-hooks.cjs](.claude/helpers/graft-hooks.cjs)
- [.claude/helpers/graft-statusline.cjs](.claude/helpers/graft-statusline.cjs)
- [.claude/skills/graft/SKILL.md](.claude/skills/graft/SKILL.md)
- [src/claude/session-metrics.ts](src/claude/session-metrics.ts)
- [src/claude/state.ts](src/claude/state.ts)
- [src/claude/stats.ts](src/claude/stats.ts)
- [src/claude/statusline.ts](src/claude/statusline.ts)
- [src/context/savings.ts](src/context/savings.ts)
- [test/claude-state.test.ts](test/claude-state.test.ts)
- [test/claude-stats.test.ts](test/claude-stats.test.ts)
- [test/claude-statusline.test.ts](test/claude-statusline.test.ts)
- [test/savings.test.ts](test/savings.test.ts)
- [test/session-metrics.test.ts](test/session-metrics.test.ts)

</details>



## Purpose and Scope
This page details the implementation of session state persistence, statusline rendering, token savings estimation, and session metric accounting in Trail-Code (`graft`). These systems track agent efficiency, record code retrieval usage across different AI hosts (Claude Code, Cursor, MCP), and maintain real-time visibility into graph health and cumulative cost savings.

---

## 1. Session State Persistence

Session state tracks per-session execution metrics, token savings, query history, and injection novelty gates (`injectedPointers`, `injectedNotes`). State objects are persisted as JSON files inside the per-repository cache directory `graft/.cache/session/`.

The core data structure is the `SessionState` interface defined in `[src/claude/state.ts:28-87]()`:

```typescript
export interface SessionState {
  lastQuery: string | null;
  perAgentQuery: Record<string, string>;
  graftReads: number; 
  sourceReads: number;
  savedTokens: number;
  injectedPointers?: string[];
  injectedNotes?: string[];
  injectedOverlaps?: string[];
  nudges?: number;
  graftTurns?: number;
  reportedTurns?: number;
  turnUsedGraft?: boolean;
  lastTallyUuid?: string;
  inputCostMicros?: number;
  inputTokensBilled?: number;
  lastBillingUuid?: string;
  noteAsked?: boolean;
  summarized?: boolean;
  host?: AgentHost;
}
```

State files are managed using atomic file writing helpers (`writeJsonAtomic`) to prevent corruption during concurrent hook execution. The directory structure and session helper functions include:
- `sessionDir(d: string)`: Resolves `graft/.cache/session/` [src/claude/state.ts:94-94]().
- `listSessionIds(d: string)`: Scans the session directory for `.json` files [src/claude/state.ts:100-104]().
- `readSession(d, id)` / `writeSession(d, id, s)`: Read and atomically write session objects [src/claude/state.ts:106-111]().

Exclusivity locks (`acquireLock`, `releaseLock`) prevent race conditions between pre-query auto-refreshes and background synchronization tasks [src/claude/state.ts:12-25]().

Sources: `[src/claude/state.ts:1-111](), [test/claude-state.test.ts:1-75]()`

---

## 2. Statusline Rendering and Graph Stats

The statusline provides real-time telemetry on the status of the local code graph, cache freshness, and note/learning counts. It reads from a hook-maintained cache (`graft/.cache/stats.json`) or falls back directly to the wiring graph artifact (`wiring.json`) if the cache is absent (e.g., after a manual `graft build` or fresh checkout) [src/claude/statusline.ts:9-24]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Statusline Display"]
        A["CLI / Statusline Bar"]
    end

    subgraph CodeEntitySpace ["Stats Resolution"]
        B["resolveStats(dir)"] --> C{"Hook Cache Exists?"}
        C -- "Yes" --> D["readStats(dir)"]
        C -- "No" --> E["readWiring(dir)"]
        E --> F["computeStats(wiring)"]
        D --> G["renderStatusline(stats, session, ctx)"]
        F --> G
    end

    A --> B

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

*Diagram 1: Statusline Resolution Flow bridging display requirements to `resolveStats` and `computeStats`.*

Key functions involved in statusline computation:
- `resolveStats(dir: string)`: Determines stats from cache or reads `wiring.json` via `readWiring` [src/claude/statusline.ts:18-24]().
- `computeStats(w: GraphV1)`: Extracts `nodeCount`, `edgeCount`, `languages`, `totalCount`, and `readyCount` from graph metadata or raw arrays [src/claude/stats.ts:13-26]().
- `main()`: Entry point for `.claude/helpers/graft-statusline.cjs`, reading context percentage from stdin and writing formatted status output to `stdout` [src/claude/statusline.ts:26-38]().

Sources: `[src/claude/statusline.ts:1-38](), [src/claude/stats.ts:1-26](), [.claude/helpers/graft-statusline.cjs:1-116]()`

---

## 3. Savings Estimation and Cost Accounting

Token savings estimation computes the differential between reading source files whole versus consuming compressed graph nodes or retrieval query results (`graft ask`, `graft skeleton`, `graft grep`, `graft callers`).

### Baseline and Token Calculation
- `fileSizes(graph)`: Maps file paths to character counts stored in file nodes `n.chars` [src/context/savings.ts:34-39]().
- `savingsFor(graph, paths)`: Computes baseline character size for distinct paths [src/context/savings.ts:44-55]().
- `toTokens(chars)`: Converts character length to approximate token count using a 4 chars/token ratio (`Math.round(chars / 4)`) [src/context/savings.ts:27-29]().

### Formatting and Financial Accounting
- `savingsLine(body, saved)`: Generates the summary footer comparing retrieval output size against baseline file reading [src/context/savings.ts:114-127]().
- `setInputRate(usdPerMtok)`: Configures the blended input rate for pricing token savings in micro-dollars [src/context/savings.ts:74-79]().
- `savingsTurnNudge(savedTokens)`: Appends instructions and dollar valuations to retrieval outputs, ensuring agents report total savings per turn [src/context/savings.ts:92-107]().
- `sumSavingsFooters(text)`: Parses `[graft] tokens saved ≈ N` footers from assistant or tool output blocks [src/context/savings.ts:136-143]().

Sources: `[src/context/savings.ts:1-150](), [test/savings.test.ts:1-123]()`

---

## 4. Session Metrics and Tool Use Classification

Session metrics attribute tool usage to either `graft` retrieval tools or native `source` reads (`read`, `grep`, `glob`, `search`). This records whether agents utilize graph-based retrieval or raw file inspection.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Agent Tool Execution"]
        A["Tool Event PostToolUse / afterMCPExecution"]
    end

    subgraph CodeEntitySpace ["Metric Accumulation Pipeline"]
        A --> B["classifyToolUse(toolName, command)"]
        B --> C{"Tool Kind?"}
        C -- "graft" --> D["s.graftReads++"]
        C -- "source" --> E["s.sourceReads++"]
        D --> F["parseSavings(blob)"]
        E --> F
        F --> G["recordToolUse(dir, sessionId, use)"]
        G --> H["writeSession(dir, sessionId, s)"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```

*Diagram 2: Session Tool Use & Savings Pipeline mapping host tool executions to `classifyToolUse`, `recordToolUse`, and `SessionState` persistence.*

### Key Tool Classification Functions
- `isGraftMcpTool(toolName)`: Strips server prefixes (`mcp__graft__`, `MCP:`) and validates against `GRAFT_MCP_TOOL_NAMES` [src/claude/session-metrics.ts:70-74]().
- `commandInvokesGraft(command)`: Inspects shell commands to verify if `graft` or `trail` CLI was executed [src/claude/session-metrics.ts:77-85]().
- `classifyToolUse(toolName, command)`: Returns `'graft'`, `'source'`, or `null` [src/claude/session-metrics.ts:92-99]().
- `recordToolUse(dir, sessionId, use)`: Updates session metrics counters (`graftReads`, `sourceReads`, `savedTokens`) and persists changes via `writeSession` [src/claude/session-metrics.ts:130-145]().

Sources: `[src/claude/session-metrics.ts:1-135]()`

---

# Page: MCP Server and Tools

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/graph/traverse-cli.ts](src/graph/traverse-cli.ts)
- [src/hosts/claude-global.ts](src/hosts/claude-global.ts)
- [src/hosts/plan.ts](src/hosts/plan.ts)
- [src/hosts/retract.ts](src/hosts/retract.ts)
- [src/mcp/instructions.ts](src/mcp/instructions.ts)
- [src/mcp/server.ts](src/mcp/server.ts)
- [src/mcp/tool-names.ts](src/mcp/tool-names.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [test/graph-traverse-cli.test.ts](test/graph-traverse-cli.test.ts)
- [test/hosts-claude-global.test.ts](test/hosts-claude-global.test.ts)
- [test/mcp-server.test.ts](test/mcp-server.test.ts)
- [test/mcp-tools.test.ts](test/mcp-tools.test.ts)

</details>



The Model Context Protocol (MCP) server provides a low-overhead, stdio-based JSON-RPC 2.0 interface that exposes the code graph engine directly to LLM agents (such as Claude Code, Cursor, and custom MCP clients). It bridges natural language queries to structural code entities, bypassing raw text scanning and costly file reads.

Sources: `[src/mcp/server.ts:1-4]()`, `[src/mcp/tools.ts:1-4]()`

---

## MCP Server Architecture and JSON-RPC Lifecycle

The MCP server is initialized via `startMcpServer()`, which sets up a newline-delimited JSON-RPC 2.0 parser over `process.stdin` and writes protocol responses strictly to `process.stdout` [src/mcp/server.ts:31-33](). All diagnostics, upkeep messages, and telemetry flushes are routed to `stderr` to ensure protocol compliance [src/mcp/server.ts:31-33]().

Upon boot, the server runs a self-maintenance check via `runUpkeep()` and flushes the telemetry queue in a detached background worker [src/mcp/server.ts:80-89](). It handles standard JSON-RPC methods:
* `initialize`: Returns server capabilities, protocol version, server info (branded via `brand()`), and session instructions [src/mcp/server.ts:105-113]().
* `notifications/initialized` / `notifications/cancelled`: Processed as silent notifications [src/mcp/server.ts:114-116]().
* `ping`: Responds with an empty result object [src/mcp/server.ts:117-119]().
* `tools/list`: Advertises available tool definitions, gating visibility based on the presence of a graft index or a parent git worktree checkout [src/mcp/server.ts:61-66,120-125]().
* `tools/call`: Executes requested tools asynchronously, recording usage via `track()` and formatting results [src/mcp/server.ts:126-147]().

```mermaid
graph TD
    sub5["process.stdin"] -->|JSON-RPC| srv["src/mcp/server.ts:startMcpServer"]
    srv --> init["initialize"]
    srv --> list["tools/list"]
    srv --> call["tools/call"]
    
    list --> adv["advertised()"]
    adv -->|Check Index| root["src/graph/root.ts:hasGraftIndex"]
    adv -->|Check Worktree| seed["src/graph/seed.ts:mainWorktreeRoot"]
    
    call --> t["src/mcp/tools.ts:callTool"]
    t --> trk["src/telemetry/index.ts:track"]
    t --> out["process.stdout"]
```
Sources: `[src/mcp/server.ts:31-148]`, `[src/mcp/tools.ts:5-15]`

---

## Tool Definitions and Schema Contracts

The MCP server exposes six core tools designed to query the deterministic wiring graph without invoking an LLM for search [src/mcp/tools.ts:42-126](). 

| Tool Name | Purpose | Key Inputs |
| :--- | :--- | :--- |
| `graft_find_code` | Plain-word semantic/lexical queries returning ranked nodes with inlined source code spans [src/mcp/tools.ts:43-63](). | `query` (string), `limit` (number), `full` (boolean), `in` (string prefix) [src/mcp/tools.ts:48-60](). |
| `graft_file_api` | Signatures-only view of a single file (~10× cheaper than raw file reads) [src/mcp/tools.ts:65-75](). | `file` (string path or basename) [src/mcp/tools.ts:70-73](). |
| `graft_check_freshness` | Drift detection comparing the committed graph state against current files [src/mcp/tools.ts:77-80](). | None [src/mcp/tools.ts:79]() |
| `graft_trace_calls` | Structural call/reference/implements edge tracing, supporting incoming, outgoing, and transitive blast-radius walking (`depth: "all"` or numeric) [src/mcp/tools.ts:82-99](). | `symbol` (string), `direction` ("in" \| "out"), `depth` (number \| "string"), `in` (string prefix) [src/mcp/tools.ts:87-96](). |
| `graft_find_all` | Regex search over indexed files, grouped by innermost enclosing symbol and ranked by incoming-edge coupling [src/mcp/tools.ts:101-114](). | `pattern` (string), `in` (string prefix), `ignore_case` (boolean), `fixed` (boolean) [src/mcp/tools.ts:106-110](). |
| `graft_repo_map` | Token-budgeted orientation mapping directory clusters, hub definitions, and global hotspots [src/mcp/tools.ts:116-125](). | `max_dirs` (number) [src/mcp/tools.ts:122-123](). |

Sources: `[src/mcp/tools.ts:42-126]`

---

## Execution Engine and Fail-Soft Guarantees

Tool execution is channeled through `callTool()` in `src/mcp/tools.ts`. By design, **`callTool` never throws**; any execution error or missing graph state is caught and returned as a standard JSON-RPC text payload with `isError: true` [src/mcp/tools.ts:1-4](). 

When invoked in a monorepo workspace parent directory, tools automatically federate across child scopes via `src/graph/workspace.ts` handlers (`federateAsk`, `federateCallers`, `federateCheck`, `federateGrep`, `federateMap`) [src/mcp/tools.ts:19-26,149-161]()].

```mermaid
graph TD
    nls["Natural Language Space: Agent Prompt"] -->|graft_find_code| mcp["src/mcp/server.ts:tools/call"]
    mcp --> ct["src/mcp/tools.ts:callTool"]
    ct -->|Unbuilt Check| ng["NO_GRAPH Error Check"]
    ct -->|Federated Workspace?| ws["src/graph/workspace.ts"]
    ct -->|Single Graph Engine| eng["src/engine.ts:Graft"]
    
    eng --> ces1["Code Entity Space: formatAsk()"]
    eng --> ces2["Code Entity Space: resolveSymbol() / edgeWalk()"]
    eng --> ces3["Code Entity Space: grepGraph()"]
    
    ces1 --> resp["JSON-RPC Response content"]
    ces2 --> resp
    ces3 --> resp
```
Sources: `[src/mcp/tools.ts:1-161]`, `[src/mcp/server.ts:126-148]`

---

## Tool Deferral Mitigation and MCP Instructions

When a host's schema token budget is constrained, client hosts engage **tool deferral**, providing LLMs with only bare tool names and withholding JSONSchemas until a explicit lookup is executed [src/mcp/instructions.ts:4-13](). 

To prevent excessive round-trips, the MCP server injects structured instructions during the `initialize` handshake (`mcpInstructions()`) [src/mcp/server.ts:111](). These instructions direct the agent to batch-load all tool definitions in a single round-trip using a `ToolSearch` query pattern [src/mcp/instructions.ts:38-50]():

```typescript
ToolSearch "select:mcp__graft__graft_find_code,mcp__graft__graft_find_all,mcp__graft__graft_trace_calls,mcp__graft__graft_file_api,mcp__graft__graft_repo_map"
```

```mermaid
graph TD
    init["MCP initialize Request"] --> inst["src/mcp/instructions.ts:mcpInstructions"]
    inst -->|Defers Deferral Tax| inf["Instructions Delta Payload"]
    inf --> agnt["Agent Host Execution Loop"]
    agnt -->|One Lookup| ts["ToolSearch select:mcp__graft__*"]
    ts --> sched["All 6 Tool Schemas Loaded"]
```
Sources: `[src/mcp/instructions.ts:1-59]`, `[src/mcp/server.ts:105-113]`

---

# Page: Trail Cloud: Brains, Learnings and Sync

# Trail Cloud: Brains, Learnings and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/brain/autopush.ts](src/brain/autopush.ts)
- [src/brain/claude-md.ts](src/brain/claude-md.ts)
- [src/brain/context-files.ts](src/brain/context-files.ts)
- [src/brain/link.ts](src/brain/link.ts)
- [src/brain/pull.ts](src/brain/pull.ts)
- [src/brain/signup.ts](src/brain/signup.ts)
- [src/brain/watch-trail.ts](src/brain/watch-trail.ts)
- [test/brain-signup.test.ts](test/brain-signup.test.ts)
- [test/brain-trail-watch.test.ts](test/brain-trail-watch.test.ts)

</details>



## Purpose and Scope
This section covers the team memory layer of `graft`, connecting local deterministic code graphs to remote cloud "brains" hosted on Trail (`https://app.trailhq.com` and `https://agents.nanonets.com`) [src/brain/signup.ts:35](), [src/brain/link.ts:21](). Trail Cloud aggregates rules mined from repository history, developer notes, cross-repository workspaces, and synchronized agent instruction files (`CLAUDE.md`, Cursor rules, skills). 

As a parent page, this section provides a high-level architectural overview. Detailed mechanics are delegated to the child pages:
- [Brain Linking and Signup Handoff](#5.1)
- [Push, Pull and Watch](#5.2)
- [Notes, Learnings and Workspaces](#5.3)

---

## 5.1. Brain Linking and Signup Handoff

When a developer runs `graft trail push` on an unlinked repository, `graft` initiates an in-terminal signup flow rather than failing [src/brain/signup.ts:10-15](). It binds a temporary loopback HTTP server to `127.0.0.1` on an OS-assigned port [src/brain/signup.ts:17,88-137](), opens the browser to Trail's onboarding flow carrying the repository name and callback port [src/brain/signup.ts:10-13,74-84](), and listens for a cryptographically secure state-checked callback containing the `brainId` and read token [src/brain/signup.ts:17-20,109-132]().

Once received, credentials are persisted locally in the git-ignored `.graft/config.json` via `writeLink()` [src/brain/link.ts:77-99](), and rule sets are cached locally at `brain-rules.json` to ensure `graft ask` operations never block on network I/O [src/brain/link.ts:4-8,107-117](). Rules are fetched periodically governed by strict TTLs (`RULES_TTL_MS` and `EMPTY_RULES_TTL_MS`) [src/brain/link.ts:24-36]().

### Diagram: Brain Signup and Loopback Handoff

```mermaid
graph TD
    UserCLI["CLI Command: graft trail push"] --> StartHandoff["src/brain/signup.ts:startHandoff()"]
    StartHandoff --> LocalServer["Loopback HTTP Server (127.0.0.1:0)"]
    StartHandoff --> Browser["Browser: app.trailhq.com/get-started"]
    Browser --> Auth["Trail Auth0 / Brain Creation"]
    Auth --> Callback["HTTP GET /graft/callback?state=&brain=&token="]
    Callback --> LocalServer
    LocalServer --> ValidateState["src/brain/signup.ts:sameState()"]
    ValidateState --> WriteLink["src/brain/link.ts:writeLink()"]
    WriteLink --> ConfigStorage[".graft/config.json"]
```

*Sources: [src/brain/signup.ts:1-161](), [src/brain/link.ts:1-99]()*

For details, see [Brain Linking and Signup Handoff](#5.1).

---

## 5.2. Push, Pull and Watch

The synchronization subsystem bridges local worktrees with remote Trail brains through three primary verbs: push, pull, and watch.

- **Push**: `graft trail push` uploads repository digests and history extracts to the Trail backend to mine architectural rules and context updates.
- **Pull**: `graft trail pull` updates local agent instruction files. It coordinates root `CLAUDE.md` updates [src/brain/claude-md.ts:1-16]() with broader context file synchronization (`AGENTS.md`, folder `CLAUDE.md`, Cursor rules, and Claude skills) [src/brain/context-files.ts:1-15](), ensuring only files read by active agents (`readByWired`) are modified [src/brain/context-files.ts:79-84]().
- **Watch**: `graft trail watch` and its underlying snapshot readers (`readTrailSnapshot`) poll Trail asynchronously to report pending suggestions or settled accepted changes without blocking interactive sessions [src/brain/watch-trail.ts:1-124](). Background updates are safely managed via daily automated pushes (`graft trail autopush`) [src/brain/autopush.ts:1-33]().

### Diagram: Pull and Synchronization Architecture

```mermaid
graph TD
    PullCLI["CLI Command: graft trail pull"] --> GatherPull["src/brain/pull.ts:gatherPull()"]
    GatherPull --> FetchClaude["src/brain/claude-md.ts:fetchAcceptedChanges()"]
    GatherPull --> FetchContext["src/brain/context-files.ts:fetchContextFiles()"]
    FetchClaude --> ApplyChanges["src/brain/claude-md.ts:applyChanges()"]
    FetchContext --> PlanFiles["src/brain/context-files.ts:planContextFile()"]
    ApplyChanges --> Disk["Local Filesystem"]
    PlanFiles --> Disk
    GatherPull --> MarkApplied["src/brain/claude-md.ts:markApplied()"]
```

*Sources: [src/brain/pull.ts:1-158](), [src/brain/claude-md.ts:1-73](), [src/brain/context-files.ts:1-117](), [src/brain/watch-trail.ts:101-124]() *

For details, see [Push, Pull and Watch](#5.2).

---

## 5.3. Notes, Learnings and Workspaces

Beyond structured rules and prompt instruction files, Trail Cloud manages unstructured team knowledge and multi-repository workspaces. 

- **Notes & Learnings (`src/notes`)**: Manages ask-notes, branch-specific context, cold-start facts, git metadata history (`git-facts`), repository trails, and session-cost metrics.
- **Workspace Sync (`src/cloud`)**: Handles cross-repository workspace synchronization, proactive team nudges, and skill folding.
- **Multi-Repo Workflows**: Enables CLI utilities to query and traverse knowledge graphs spanning multiple organizational repositories simultaneously.

### Diagram: Notes and Workspace State Integration

```mermaid
graph TD
    UserQuery["Coding Agent Query / graft ask"] --> NotesLayer["src/notes:ask-notes"]
    NotesLayer --> GitFacts["src/notes:git-facts"]
    NotesLayer --> SessionCost["src/notes:session-cost"]
    WorkspaceSync["src/cloud:workspace-sync"] --> CrossRepo["Multi-Repo Workspaces"]
    CrossRepo --> SkillFolding["src/skills:folding"]
```

*Sources: [src/brain/link.ts:39-48](), [src/brain/watch-trail.ts:30-54]()*

For details, see [Notes, Learnings and Workspaces](#5.3).

---

# Page: Brain Linking and Signup Handoff

# Brain Linking and Signup Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github-app.md](docs/github-app.md)
- [src/app/checkout.ts](src/app/checkout.ts)
- [src/app/review.ts](src/app/review.ts)
- [src/brain/connect.ts](src/brain/connect.ts)
- [src/brain/link.ts](src/brain/link.ts)
- [src/brain/signup.ts](src/brain/signup.ts)
- [src/brain/wire.ts](src/brain/wire.ts)
- [src/legacy-args.ts](src/legacy-args.ts)
- [test/app-checkout.test.ts](test/app-checkout.test.ts)
- [test/brain-signup.test.ts](test/brain-signup.test.ts)

</details>



This page details the implementation of **Trail brain linking and signup handoff** within the `Trail-Code` codebase. This subsystem connects a local `graft` repository to a remote Trail team memory ("brain") without requiring the user to leave their terminal. It covers loopback OAuth handoff execution, agent polling flows, link persistence (`.graft/`), rule cache Time-To-Live (TTL) policies, and the symbol-anchored rule wiring engine that updates local coding agent instruction files.

---

## 1. Loopback OAuth Handoff Architecture (`src/brain/signup.ts`)

When a developer runs `graft trail push` on an unlinked repository, `graft` initiates an in-process loopback authentication and signup handoff. This eliminates the legacy requirement of manually navigating to the web platform, creating a brain, and copy-pasting an initialization token string.

The loopback server binds exclusively to `127.0.0.1` on an ephemeral port (`port: 0`) to prevent local network exposure [src/brain/signup.ts:17-20, src/brain/signup.ts:87-90](). A cryptographic random state nonce of 24 bytes (`base64url`) is generated to prevent Cross-Site Request Forgery (CSRF) via rogue tabs [src/brain/signup.ts:92]().

### Diagram: Loopback Handoff Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Terminal as "CLI: graft trail push"
    participant Handoff as "Loopback Server: startHandoff()"
    participant Browser as "System Browser"
    participant Trail as "Trail Frontend: app.trailhq.com"

    Terminal->>Handoff: "startHandoff()" binds 127.0.0.1:0
    Handoff-->>Terminal: returns port & random state
    Terminal->>Browser: open "signupUrl({repo, port, state})"
    Browser->>Trail: GET /get-started?graft_repo=...&graft_port=...&graft_state=...
    Note over Trail: User signs up & creates brain
    Trail->>Handoff: GET /graft/callback?state=...&brain=...&token=...
    Handoff->>Handoff: sameState() validation via timingSafeEqual()
    Handoff->>Browser: HTTP 303 Redirect to /get-started?step=build&brain=...
    Handoff-->>Terminal: resolves Promise with BrainLink {brainId, token}
```

*Sources: [src/brain/signup.ts:17-142](), [test/brain-signup.test.ts:26-36]() *

### Handoff Verification & Security

Incoming requests are strictly filtered. Any request path other than `CALLBACK_PATH` (`/graft/callback`) receives an `HTTP 404` [src/brain/signup.ts:101-105](). The query parameters are verified before any tokens are parsed:

1. **State Validation**: `sameState()` performs a constant-time buffer comparison (`timingSafeEqual`) on the `state` query parameter against the locally generated nonce to protect against side-channel analysis and query spoofing [src/brain/signup.ts:67-73, src/brain/signup.ts:109-113]().
2. **Completeness Check**: If `brain` or `token` query parameters are missing or empty, an `HTTP 400` status is returned alongside an error settlement [src/brain/signup.ts:115-122]().
3. **Redirection**: Upon successful validation, the server issues an `HTTP 303` redirect pointing the browser back to the Trail build interface (`/get-started?step=build&brain=<id>`) rather than an empty visualization graph, ensuring the user lands on the active compilation view [src/brain/signup.ts:127-128](), [test/brain-signup.test.ts:106-122]().

*Sources: [src/brain/signup.ts:67-133](), [test/brain-signup.test.ts:26-73]() *

---

## 2. Link Persistence and Configuration (`src/brain/link.ts`)

Once a brain ID and workspace API token (`nn...` or `gbt_1...`) are acquired, they are persisted locally within the repository's build configuration [src/brain/link.ts:63-69]().

### Link Storage Rules
* **Location**: Stored in the git-ignored `.graft/config.json` via `writeLink()`, ensuring credentials do not leak across distinct repository checkouts [src/brain/link.ts:11-14, src/brain/link.ts:96-99]().
* **Git Safety**: `writeLink()` calls `ensureGitignored()` to automatically append `.graft/` rules to the repository's ignore list, paired with `LINK_NOTE` [src/brain/link.ts:17, src/brain/link.ts:98]().
* **Environment Overrides**: `readLink(dir)` checks `process.env.GRAFT_BRAIN_TOKEN` and `process.env.GRAFT_BRAIN_ID` prior to checking stored configuration files, allowing containerized CI workflows to attach brains without modifying the working tree [src/brain/link.ts:77-86]().

*Sources: [src/brain/link.ts:1-99]() *

---

## 3. Rules Cache and TTL Mechanics (`src/brain/link.ts`)

To ensure that structural queries (`graft ask`) never block on network latency, rules fetched from the Trail brain are cached locally as a sidecar artifact [src/brain/link.ts:5-8]().

### Cache Invalidation and TTLs

The rules cache file (`brain-rules.json`) lives inside the graph's cache directory alongside compiled sidecars [src/brain/link.ts:106-118](). Cache validity is governed by `cacheIsStale()` using two distinct TTL windows:

```
                  [Cache State Evaluated]
                             │
            ┌────────────────┴────────────────┐
            ▼                                 ▼
     [Rules Empty?]                    [Rules Populated?]
            │                                 │
     (EMPTY_RULES_TTL_MS)             (RULES_TTL_MS)
         = 2 Minutes                      = 6 Hours
            │                                 │
            ▼                                 ▼
   "Re-poll rapidly during          "Standard long-lived cache
    onboarding build phase"          for steady-state operations"
```

* **Standard TTL (`RULES_TTL_MS`)**: Set to **6 hours** (`6 * 60 * 60 * 1000`) for populated rulebooks [src/brain/link.ts:24]().
* **Empty TTL (`EMPTY_RULES_TTL_MS`)**: Set to **2 minutes** (`2 * 60 * 1000`) when the cache holds zero rules [src/brain/link.ts:36](). During initial onboarding, a newly linked brain may still be ingesting commit history; a 2-minute window prevents the agent from waiting hours for rules to populate [src/brain/link.ts:29-35]().
* **Attempt-based Tracking**: Staleness checks evaluate `checkedAt` (when a refresh was last attempted) rather than `fetchedAt` (when rules successfully arrived). This prevents an actively building brain from hammering the API on every command loop [src/brain/link.ts:55-60, src/brain/link.ts:126-137]().

### Diagram: Rules Caching & Retrieval Pipeline

```mermaid
graph TD
    A[graft ask / trail pull] --> B[readRulesCache]
    B --> C{cacheIsStale?}
    C -- Yes --> D[fetchRules from Brain API]
    D --> E{Success?}
    E -- Yes --> F[writeRulesCache with rules & fetchedAt]
    E -- No --> G[markRulesChecked updates checkedAt]
    C -- No --> H[Serve from Local Cache]
    F --> H
    G --> H

    sub-graph "Code Entity Space"
    B -.->|Calls| I[src/brain/link.ts:readRulesCache]
    C -.->|Calls| J[src/brain/link.ts:cacheIsStale]
    D -.->|Calls| K[src/brain/link.ts:fetchRules]
    F -.->|Calls| L[src/brain/link.ts:writeRulesCache]
    end
```

*Sources: [src/brain/link.ts:23-60, src/brain/link.ts:111-137](), [test/brain-signup.test.ts:126-151]() *

---

## 4. Connecting and Wiring Rules (`src/brain/connect.ts`, `src/brain/wire.ts`)

Brain connection workflows and instruction file injections are managed via `connectBrain()` and `writeBrainSections()` [src/brain/connect.ts:67-86, src/brain/wire.ts:126-147]().

### Argument Parsing (`parseBrainArg`)
The `--trail` command-line argument accepts two distinct formats:
1. `brainId:token` — Combined single string for CLI pastes [src/brain/connect.ts:23]().
2. `brainId` — Bare identifier combined with `GRAFT_BRAIN_TOKEN` environment variable for CI/CD pipelines [src/brain/connect.ts:24-25]().

*Sources: [src/brain/connect.ts:30-48]() *

### Symbol-Anchored Rule Wiring (`src/brain/wire.ts`)

Rules mined by Trail are anchored to specific symbols in the codebase using node identifiers (`<path>#<QualifiedName>`) [src/brain/link.ts:38-42](). `renderBrainSection()` groups these rules by source file, placing repo-wide rules (unanchored) at the top followed by path-scoped rule headers (`### <file>`) [src/brain/wire.ts:39-68]().

```
AGENTS.md / CLAUDE.md
┌─────────────────────────────────────────────────────────┐
│ <!-- graft-brain-start -->                              │
│ ## House rules for this codebase                        │
│ Mined from repository history by Trail...               │
│                                                         │
│ - Global architectural guideline without symbol binding │
│                                                         │
│ ### src/auth/jwt.ts                                     │
│ - Always validate token expiration claims explicitly    │
│                                                         │
│ <!-- graft-brain-end -->                                │
└─────────────────────────────────────────────────────────┘
```

* **Target Filtering**: Only hosts of kind `'section'` (e.g., `AGENTS.md`, `CLAUDE.md`) receive brain rule injections [src/brain/wire.ts:105-117](). Proprietary single-file instruction models (like Cursor `.mdc` or steering files) are classified as `'kind: owned'` and are managed entirely by file templates rather than sectional inserts [src/brain/wire.ts:95-99]().
* **Marker-Based Upserting**: Rules are safely inserted, updated, or removed using dedicated fenced boundaries (`BRAIN_MARKERS`), ensuring static instruction text remains untouched during background brain synchronizations [src/brain/wire.ts:12-15, src/brain/wire.ts:139]().

*Sources: [src/brain/wire.ts:22-147]() *

---

## 5. Legacy Argument Compatibility (`src/legacy-args.ts`)

To maintain backward compatibility with legacy documentation, shell histories, and browser bookmarks, `graft` translates legacy nomenclature prior to command routing [src/legacy-args.ts:1-9]().
* The command `graft brain …` is rewritten transparently to `graft trail …` [src/legacy-args.ts:25]()
* Flags `--brain` and `--brain=` are normalized to `--trail` and `--trail=` [src/legacy-args.ts:28]()

*Sources: [src/legacy-args.ts:1-29]() *

---

# Page: Push, Pull and Watch

# Push, Pull and Watch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/history.ts](src/app/history.ts)
- [src/app/sources.ts](src/app/sources.ts)
- [src/brain/autopush.ts](src/brain/autopush.ts)
- [src/brain/claude-md.ts](src/brain/claude-md.ts)
- [src/brain/context-files.ts](src/brain/context-files.ts)
- [src/brain/pull.ts](src/brain/pull.ts)
- [src/brain/push.ts](src/brain/push.ts)
- [src/brain/watch-trail.ts](src/brain/watch-trail.ts)
- [src/brain/watch.ts](src/brain/watch.ts)
- [test/brain-context-files-pull.test.ts](test/brain-context-files-pull.test.ts)
- [test/brain-early-upload.test.ts](test/brain-early-upload.test.ts)
- [test/brain-push-agents.test.ts](test/brain-push-agents.test.ts)
- [test/brain-trail-watch.test.ts](test/brain-trail-watch.test.ts)
- [test/brain-watch-events.test.ts](test/brain-watch-events.test.ts)
- [test/brain-watch.test.ts](test/brain-watch.test.ts)
- [test/claude-md-pull.test.ts](test/claude-md-pull.test.ts)
- [test/trail-session-start.test.ts](test/trail-session-start.test.ts)

</details>



## Purpose and Scope
This page covers the technical implementation of Trail Cloud's synchronization layer within the `graft` engine. This subsystem manages local repository digest construction, historical commit and discussion extraction, metadata and source discovery, pull-based synchronization of `CLAUDE.md` and agent context files, real-time build watch loops, and background autopush mechanics.

---

## 1. Repo Digest Push and Extraction Pipeline

When synchronizing a local repository with Trail Cloud, the CLI reads local git history, pull-request metadata, and codified instruction files to build a structured `RepoDigest` payload (`[src/app/history.ts:46-71]()`). This bypasses the need for server-side GitHub App installations on private checkouts by utilizing local authentication (`[src/brain/push.ts:9-15]()`).

### Core Push Functions and Data Extraction

1. **Repository Identity & Auth**: `repoSlugFromGit()` extracts the `owner` and `name` from the local `origin` git remote URL (`[src/brain/push.ts:73-79]()`). The function `githubToken()` checks `GH_TOKEN`, `GITHUB_TOKEN`, or falls back to running `gh auth token` via `spawnSync` (`[src/brain/push.ts:95-101]()`).
2. **Expected Repo Synchronization**: `fetchExpectedRepo()` queries the Trail public API endpoint to verify the expected repository slug, status, rule counts, and supported server capabilities (such as `gzip_upload`, `chunked_upload`, and `events`) (`[src/brain/push.ts:150-179]()`).
3. **Commit History Mining**: `readCommits()` invokes `git log` with `--no-merges` and `--reverse`, parsing subjects, bodies, and touched files into structured `HistoryCommit` records (`[src/app/history.ts:102-128]()`).
4. **Discussion Threads & Concurrency**: `readThreads()` retrieves closed pull requests and their review comments, utilizing `mapPool()` to enforce batch concurrency limits (`THREAD_FETCH_CONCURRENCY = 24`) to respect secondary rate limits (`[src/app/history.ts:131-173]`).
5. **Codified Sources Extraction**: `readAgentInstructions()` gathers primary agent configuration files (`CLAUDE.md`, `AGENTS.md`, Cursor rules, skills) while stripping graft's own managed blocks to prevent self-referential loops (`[src/app/sources.ts:82-107]()`). `folderInstructionFiles()` discovers nested context files up to `MAX_FOLDER_DEPTH = 4` using git index inspection or filesystem walks (`[src/app/sources.ts:144-162]()`).

### Diagram: Push Ingestion and Digest Construction

```mermaid
graph TD
    subgraph Local Checkout
        A["repoSlugFromGit()"] --> B["githubToken()"]
        C["readCommits()"] --> D["RepoDigest"]
        E["readThreads()"] --> D
        F["readAgentInstructions()"] --> D
        G["folderInstructionFiles()"] --> D
    end

    subgraph Trail API
        H["fetchExpectedRepo()"] --> I["POST /api/public/brains/:id/repo"]
        D --> I
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/brain/push.ts:56-179](), [src/app/history.ts:102-173](), [src/app/sources.ts:82-162]()*

---

## 2. Context Files and CLAUDE.md Pull Engine

The `graft trail pull` command synchronizes accepted changes from Trail Cloud back into local instruction files and agent configuration paths (`[src/brain/pull.ts:1-11]()`).

### Pull Execution Flow

1. **Fetching Accepted Changes**: `fetchAcceptedChanges()` queries `/api/public/brains/:id/claude-md` for root `CLAUDE.md` modifications (`[src/brain/claude-md.ts:51-73]()`), while `fetchContextFiles()` queries `/api/public/brains/:id/context-files` for broader context files (`[src/brain/context-files.ts:93-117]()`).
2. **Agent Filtering**: `readByWired()` and `readersOf()` filter incoming file updates based on the agents specified during `graft init` (e.g., `claude`, `cursor`, `agents`), dropping unselected agent paths (`[src/brain/context-files.ts:79-90]()`).
3. **Line-by-Line Patching**: `applyChanges()` parses Markdown documents into ATX heading sections (`sectionsOf()`) and applies edits or additions incrementally without regenerating the file, preserving unedited bytes (`[src/brain/claude-md.ts:112-175]()`). If an edit's target text is missing due to local modifications, the change is skipped and reported.
4. **Safety Verification**: `safeRelPath()` validates that all incoming file paths remain strictly within the repository workspace root, blocking traversal attacks or absolute paths (`[src/brain/context-files.ts:162-170]()`).
5. **Acknowledgment**: `markApplied()` and `markContextFilesApplied()` send POST requests confirming successfully written change IDs back to Trail Cloud (`[src/brain/claude-md.ts:75-98](), [src/brain/context-files.ts:120-141]()`).

### Diagram: Pull and Patch Resolution

```mermaid
graph TD
    subgraph Trail API
        A["fetchAcceptedChanges()"] --> C["ClaudeMdPull"]
        B["fetchContextFiles()"] --> D["ContextFilesPull"]
    end

    subgraph Local Engine
        C --> E["readByWired()"]
        D --> E
        E --> F["applyChanges()"]
        F --> G["safeRelPath()"]
        G --> H["markApplied()"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/brain/claude-md.ts:51-98](), [src/brain/context-files.ts:79-170]()*

---

## 3. Trail Watch Loops and Status Reporting

To eliminate polling loops written manually by coding agents, `graft trail watch` and `watchBuild()` provide deterministic monitoring of remote build progression and suggestion updates (`[src/brain/watch-trail.ts:1-22](), [src/brain/watch.ts:1-26]()`).

### Watch Mechanics & State Management

1. **Build Stages**: `stagesFrom()` maps `RepoState` rows to the four canonical build stages defined in `STAGES`: `reach` (reaching repository), `read` (reading history), `mine` (mining rules), and `file` (filing rules into the brain) (`[src/brain/watch.ts:33-161]()`).
2. **Server-Sent Events (SSE)**: `SseParser` parses live build event streams across chunk boundaries, handling keep-alives and multi-line data payloads (`[test/brain-watch-events.test.ts:16-33]()`). If the stream drops, the client falls back to polling after three retry attempts.
3. **Trail Snapshot Evaluation**: `readTrailSnapshot()` executes `gatherPull()` to assess remote state without side effects (`[src/brain/watch-trail.ts:101-124]()`).
4. **Pending Change Detection**: `pendingFrom()` inspects planned pull items to extract unapplied suggestion IDs and affected heading sections, ensuring watches terminate or report only when changes hold steady past `settleMs` (`[src/brain/watch-trail.ts:73-92]()`).

### Diagram: Watch Loop State Evaluation

```mermaid
graph TD
    subgraph Watch Controller
        A["readTrailSnapshot()"] --> B["gatherPull()"]
        B --> C["pendingFrom()"]
        C --> D{"Changes Settled?"}
        D -- "No" --> E["sleep(intervalMs)"]
        E --> A
        D -- "Yes" --> F["Emit WatchExitReason"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/brain/watch-trail.ts:73-124](), [src/brain/pull.ts:133-147]()*

---

# Page: Notes, Learnings and Workspaces

# Notes, Learnings and Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/build.ts](src/context/build.ts)
- [src/context/check.ts](src/context/check.ts)
- [src/graph/check.ts](src/graph/check.ts)
- [src/graph/workspace-cli.ts](src/graph/workspace-cli.ts)
- [src/graph/workspace.ts](src/graph/workspace.ts)
- [src/util/state.ts](src/util/state.ts)
- [test/graph-workspace-include-dir.test.ts](test/graph-workspace-include-dir.test.ts)
- [test/regression-single-repo.test.ts](test/regression-single-repo.test.ts)
- [test/util-state.test.ts](test/util-state.test.ts)
- [test/workspace.test.ts](test/workspace.test.ts)

</details>



This page documents the architectural components governing multi-repository federation (`src/graph/workspace.ts`, `src/graph/workspace-cli.ts`), local state persistence and configuration (`src/util/state.ts`), context freshness validation (`src/context/check.ts`, `src/graph/check.ts`), and team integration layers encompassing notes, learnings, workspace sync, and skills folding.

---

## 1. Multi-Repo Workspace Federation

A "workspace" is a parent directory containing two or more immediate git repository children without maintaining a monolithic source graph [src/graph/workspace.ts:1-17](). Instead of pooling every repository into a single global data structure, each child retains an independent, committable `graft/` directory identical to a standalone build [src/graph/workspace.ts:1-17](). The parent maintains a minimal federation index at `graft/workspace.json` [src/graph/workspace.ts:1-17]().

### Workspace Index Schema and Discovery

The workspace index adheres to the `WorkspaceV1` interface [src/graph/workspace.ts:57-61](), tracking sorted child directory names [src/graph/workspace.ts:83-90]().

```typescript
export interface WorkspaceV1 {
  version: 1;
  children: string[];
}
```

Discovery of workspace boundaries relies on `isWorkspaceBuildRoot()`, which verifies the absence of a top-level `.git` directory (distinguishing workspaces from repositories with submodules) and the presence of at least two git children or an existing `workspace.json` [src/graph/workspace.ts:97-101]().

### Federated Query Processing

Queries executed at the workspace parent federate across child graphs [src/graph/workspace.ts:1-17](). Because separate repositories lack a shared corpus scale, standard score combination cannot be applied directly [src/graph/workspace.ts:1-17](). Instead, `federateAsk` utilizes reciprocal-rank fusion (`fuseScopes`) to combine ranked hits, ensuring large repositories do not dominate smaller ones [src/graph/workspace.ts:1-17](). Operations like `grep`, `map`, `check`, and `callers` execute independently per child and merge results with explicit `<child>/` path prefixes [src/graph/workspace.ts:1-17]().

```mermaid
graph TD
  WP["workspacePath(root)"] --> WS["readWorkspace(root)"]
  WS -->|Found| LD["loadWorkspaceGraphs()"]
  WS -->|Absent| DC["discoverWorkspaceChildren()"]
  DC --> LD
  LD --> L1["LoadedChild repoA: GraphV1"]
  LD --> L2["LoadedChild repoB: GraphV1"]
  L1 --> FA["federateAsk() / fuseScopes()"]
  L2 --> FA
  FA --> OUT["Formatted Workspace Output"]

  subgraph "Code Entity Space"
    L1
    L2
  end
```
*Diagram 1: Natural Language to Code Entity Space mapping workspace parent index resolution down to individual child `GraphV1` instances.*

**Sources:** `src/graph/workspace.ts:24-157` [src/graph/workspace.ts:24-157]()

---

## 2. State Persistence and Configuration (`src/util/state.ts`)

Repository-local configurations and cache metadata are decoupled from generated graphs and stored inside a git-ignored `.graft/` directory [src/util/state.ts:123-125]() via `BUILD_CONFIG_DIR` [src/util/state.ts:125]().

### Local Build Configuration (`BuildConfig`)

The `BuildConfig` interface records user choices and CLI overrides that must persist across subsequent builds and background hooks [src/util/state.ts:91-120]().

```typescript
export interface BuildConfig {
  includeDirs?: string[];
  followSubmodules?: boolean;
  followNestedRepos?: boolean;
  brain?: { brainId: string; token: string; baseUrl?: string };
  pendingSignup?: { state: string; repo: string; createdAt: number };
  trailAutoPush?: boolean;
}
```

Persisting these choices ensures that unflagged rebuilds, automatic background sync runs, and freshness checks execute against the exact same file inclusion and submodule parameters [src/util/state.ts:88-95]().

### Atomic State Writes and Path Resolution

To prevent race conditions and partial file corruptions during concurrent reads and writes, `writeJsonAtomic()` serializes state payloads through a unique PID-suffixed scratch file followed by an atomic `renameSync` operation [src/util/state.ts:69-81](). 

```mermaid
graph TD
  IN["writeJsonAtomic(p, value)"] --> MK["mkdirSync(dirname(p))"]
  MK --> TMP["writeFileSync(p.process.pid.tmp)"]
  TMP --> RN["renameSync(tmp, p)"]
  RN --> OK["Atomic Commit Complete"]
  TMP -->|Error| RM["rmSync(tmp, force=true)"]
  RM --> TH["throw e"]
```
*Diagram 2: Atomic state write flow ensuring crash-safe updates to stats and configuration files.*

Additionally, project-level directories resolve paths dynamically using `resolveContextDir()`, supporting the `GRAFT_DIR` environment variable override for custom directory layouts [src/util/state.ts:43-47]().

**Sources:** `src/util/state.ts:1-136` [src/util/state.ts:1-136]()

---

## 3. Context Freshness and Graph Diagnostics

Graph diagnostics provide deterministic checks to verify if committed graphs (`graph.json`) or context manifests (`manifest.json`) have drifted from the codebase [src/graph/check.ts:1-19](), [src/context/check.ts:1-14]().

### Structural vs. Meaning-Layer Drift

Drift is categorized into structural changes (Tier-1 extraction) and meaning-layer changes (Tier-2 summaries) [src/graph/check.ts:9-18](), [src/context/check.ts:9-14]():
- **Added / Removed / Changed**: Structural divergences where definitions exist in code but not in the graph, or where body hashes (`body_hash`) have changed [src/graph/check.ts:10-12]().
- **Stale**: Committed nodes whose summaries are flagged as outdated because their underlying code body changed [src/graph/check.ts:13-14]().
- **Content Drift**: Files whose byte hashes have changed relative to recorded manifest references [src/context/check.ts:10]().

### Existence-Only Index Freshness (`indexFreshness`)

For high-frequency entry points like session initialization, `indexFreshness()` performs a fast, existence-only check (`stat` calls without file reads or hashing) to detect missing files caused by branch switches or uncommitted moves [src/context/check.ts:116-141](). If indexed files vanish from disk, `staleBanner()` emits a non-blocking warning advising agents to avoid chasing phantom paths [src/context/check.ts:143-153]().

**Sources:** `src/graph/check.ts:1-150` [src/graph/check.ts:1-150](), `src/context/check.ts:1-153` [src/context/check.ts:1-153]()

---

## 4. Notes, Learnings, Cloud Sync, and Skills

The system integrates collaborative agent memory, workspace synchronization, and skill folding layers (`src/notes`, `src/cloud`, `src/skills`) [src/graph/workspace.ts:1-23]().

### Workspace Build Orchestration and Child Integration

When building a workspace, `runWorkspaceBuild()` iterates over discovered git children, configures individual engines with isolated output directories, and persists parameters such as include directories (`includeDirs`) into each child's local state [src/graph/workspace-cli.ts:48-86]().

```mermaid
graph TD
  CLI["runWorkspaceBuild(root, opts)"] --> SW["splitWorkspace()"]
  SW --> BC["buildChild(childDir, childName)"]
  BC --> PB["patchBuildConfig(childDir)"]
  PB --> ENG["Graft Engine Init"]
  ENG --> GFX["Engine Graph Build"]
  GFX --> OUT["<child>/graft/wiring.json"]
  SW --> WW["writeWorkspace(root, workspace.json)"]
  WW --> IG["ensureGitignored(root)"]
```
*Diagram 3: Workspace build execution pipeline orchestrating child repository generation and parent index persistence.*

**Sources:** `src/graph/workspace-cli.ts:1-145` [src/graph/workspace-cli.ts:1-144](), `src/graph/workspace.ts:1-157` [src/graph/workspace.ts:1-157]()

---

# Page: LLM Enrichment (Tier-2)

# LLM Enrichment (Tier-2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/crux.ts](src/ai/crux.ts)
- [src/ai/failure.ts](src/ai/failure.ts)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/engine.ts](src/engine.ts)
- [src/graph/enrich.ts](src/graph/enrich.ts)
- [src/index.ts](src/index.ts)
- [test/graph-enrich-pending.test.ts](test/graph-enrich-pending.test.ts)
- [test/graph-enrich-quality.test.ts](test/graph-enrich-quality.test.ts)

</details>



## Purpose and Scope

The Tier-2 LLM enrichment layer transforms the deterministic, structure-only code graph (`graph.json`) into a semantic context asset [src/engine.ts:87-102]. While Tier-1 relies strictly on tree-sitter AST parsing and lexical wiring, Tier-2 introduces optional meaning components: business-logic summaries, focal code cruxes [src/ai/crux.ts:1-16], monorepo scope fusion, and compiler-grade edge resolution via language servers [src/engine.ts:49-50]. 

This page provides a high-level overview of the ingestion pipeline, provider adapters, and LSP integration. For detailed technical implementations, checkpointing semantics, adapter factories, and language server protocols, see the respective child pages:
- [Enrichment and Crux Pipeline](#6.1)
- [LLM Providers and Adapters](#6.2)
- [LSP Enrichment](#6.3)

---

## 6.1 Enrichment and Crux Pipeline

The enrichment pipeline is orchestrating diff-driven updates across source symbols using `enrichGraph` [src/graph/enrich.ts:74-79]. Instead of regenerating all metadata on every build, the engine compares current `body_hash` values against prior checkpoints, sorting nodes into cached, stale, or pending states [src/graph/enrich.ts:93-109]. Unchanged nodes retain their semantic annotations with zero LLM cost, while dirty symbols are batched per file for parallel evaluation via `ChatCruxSummarizer` [src/ai/crux.ts:43-47].

Failure resilience is managed by a shared `LlmFailureGate` [src/ai/failure.ts:49-91] that differentiates between content-quality misses (such as empty tool outputs) and terminal provider failures (such as `401 Unauthorized` or depleted token quotas) [src/ai/failure.ts:31-40]. Intermediate results are periodically flushed to disk via durability checkpoints to ensure long-running monorepo passes never lose completed work [src/graph/enrich.ts:41-47].

For detailed information on checkpointing mechanics, prompt construction, line-number slicing, failure thresholds, and quality tests, see [Enrichment and Crux Pipeline](#6.1).

```mermaid
graph TD
  A["Graft.graph() src/engine.ts:92"] --> B["enrichGraph src/graph/enrich.ts:74"]
  B --> C{"Body Hash Match?"}
  C -- "Yes" --> D["Cache Hit src/graph/enrich.ts:95"]
  C -- "No / Stale" --> E["ChatCruxSummarizer.describeFile src/ai/crux.ts:44"]
  E --> F["LlmFailureGate src/ai/failure.ts:49"]
  F --> G["Checkpoint Flush src/graph/enrich.ts:46"]
```
*Figure 1: High-level flow of the Tier-2 graph enrichment pass.*

Sources: `src/engine.ts:87-102`, `src/graph/enrich.ts:74-109`, `src/ai/crux.ts:43-47`, `src/ai/failure.ts:31-91`.

---

## 6.2 LLM Providers and Adapters

Graft is vendor-neutral, treating configuration providers as wire-format definitions rather than bound corporate SDKs [src/ai/providers.ts:11-16]. The `resolveConfig` function merges environment variables (`GRAFT_PROVIDER`, `GRAFT_API_KEY`, `GRAFT_MODEL`, `GRAFT_BASE_URL`) with user options to produce a fully resolved runtime configuration [src/ai/providers.ts:76-117]. Supported provider kinds include native integrations like `anthropic`, standard OpenAI-compatible endpoints (`openai`), proxy aggregators (`litellm`), and specialized routing gateways (`orcarouter`) [src/ai/providers.ts:61-68].

To safeguard against gateway non-compliance (such as models that ignore forced tool choices and serialize JSON payloads directly into text responses), the adapter layer incorporates robust fallback parsers like `recoverToolArgsFromContent` [src/ai/crux.ts:152-158]. This prevents silent parsing failures and ensures reliable symbol extraction across diverse third-party model deployments.

For detailed information on provider selection, factory patterns, specific adapter implementations, and tool recovery strategies, see [LLM Providers and Adapters](#6.2).

```mermaid
graph TD
  H["EngineConfig src/ai/providers.ts:17"] --> I["resolveConfig src/ai/providers.ts:76"]
  I --> J{"ProviderKind src/ai/providers.ts:5"}
  J -- "openai" --> K["OpenAIChatModel src/index.ts:35"]
  J -- "anthropic" --> L["AnthropicChatModel src/index.ts:36"]
  J -- "litellm" --> M["LiteLLMChatModel src/index.ts:37"]
  J -- "orcarouter" --> N["OrcaRouterChatModel src/index.ts:38"]
  K --> O["recoverToolArgsFromContent src/ai/crux.ts:152"]
  L --> O
  M --> O
  N --> O
```
*Figure 2: Resolution path from configuration inputs to concrete model adapters and tool recovery.*

Sources: `src/ai/providers.ts:11-117`, `src/ai/crux.ts:152-158`, `src/index.ts:33-38`.

---

## 6.3 LSP Enrichment

While Tier-1 static resolution relies on heuristic name indexing and import matching, the optional LSP enrichment tier integrates compiler-grade language servers (`src/graph/lsp`) to resolve precise cross-file references, type hierarchies, and method implementations. Activated via the `--lsp` flag during graph building [src/engine.ts:49-50], this phase queries active language servers to overlay compiler-verified edges onto the structural wiring graph.

Because language servers require language-specific runtimes and workspace indexing, LSP enrichment operates as an optional layer that enhances precision in complex monorepo environments without blocking standard offline builds.

For detailed information on language server bootstrapping, lifecycle management, protocol adapters, and edge injection metrics, see [LSP Enrichment](#6.3).

Sources: `src/engine.ts:49-50`.

---

# Page: Enrichment and Crux Pipeline

# Enrichment and Crux Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/crux.ts](src/ai/crux.ts)
- [src/ai/failure.ts](src/ai/failure.ts)
- [src/ai/llm/recover-tool.ts](src/ai/llm/recover-tool.ts)
- [src/ai/synthesize.ts](src/ai/synthesize.ts)
- [src/graph/enrich.ts](src/graph/enrich.ts)
- [test/graph-enrich-pending.test.ts](test/graph-enrich-pending.test.ts)
- [test/graph-enrich-quality.test.ts](test/graph-enrich-quality.test.ts)
- [test/llm-ops.test.ts](test/llm-ops.test.ts)

</details>



## Purpose and Scope
The Enrichment and Crux Pipeline (Tier-2 analysis) provides the optional semantic and contextual understanding layer for Trail-Code graphs. While Tier-1 handles deterministic AST extraction and edge resolution, Tier-2 leverages Large Language Models (LLMs) to compute natural language summaries, extract granular code "cruxes" (focal execution spans), and synthesize cross-cutting architecture and system nodes (`src/graph/enrich.ts` [src/graph/enrich.ts:1-21](), `src/ai/crux.ts` [src/ai/crux.ts:1-16](), `src/ai/synthesize.ts` [src/ai/synthesize.ts:1-8]()). 

This page details the end-to-end orchestration of `enrichGraph`, per-file crux batched extraction, architecture synthesis, durability checkpointing, robust failure handling (`LlmFailureGate`), tool-call payload recovery, and quality test verification.

---

## 1. Diff-Driven Enrichment Orchestration (`enrichGraph`)

The Tier-2 pipeline is diff-driven. Because `graph.json` persists summary and crux states across builds, re-running builds avoids redundant LLM calls for unchanged code blocks. The orchestrator `enrichGraph` evaluates each node against prior graph states (`src/graph/enrich.ts:74-110`):

- **Cache Hit**: A prior node exists with an identical `id`, matching `body_hash`, and `summary_state === "ready"`. The summary and crux are carried over instantly with zero LLM overhead.
- **Stale**: A prior ready summary exists, but its `body_hash` has changed. The old text is retained temporarily as a contextual hint, and `summary_state` is set to `"stale"`. It is recomputed if an active summarizer is provided.
- **Pending**: New or never-summarized nodes start as `"pending"`. If no summarizer is attached, they remain pending without triggering provider errors.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["NodeEvaluation"] --> B["CacheCheck"]
      B -->|"MatchHash"| C["CarryOverReadyNode"]
      B -->|"ChangedHash"| D["MarkStaleWithHint"]
      B -->|"NewNode"| E["MarkPending"]
    end
    subgraph "CodeEntitySpace"
      C --> F["enrichGraph(nodes, prior, sources, opts)"]
      D --> F
      E --> F
      F --> G["groupByFile"]
      G --> H["mapWithConcurrency"]
      H --> I["ChatCruxSummarizer.describeFile"]
    end
```
*Diagram 1: Bridging natural language diff classification to code functions in `enrichGraph`.*

Sources: `src/graph/enrich.ts:1-117`

---

## 2. Crux Selection and Prompting (`src/ai/crux.ts`)

Instead of making one LLM request per symbol, the engine batches all target definitions belonging to a single source file into one request (`src/ai/crux.ts:1-16`). This amortizes network latency and provides the model with neighbor context, improving summary accuracy.

### Key Interfaces and Data Structures
- `NodeRef`: Identifies a definition by `id`, `kind`, `signature`, and 1-based `startLine`/`endLine` bounds (`src/ai/crux.ts:22-28`).
- `FileCruxInput`: Bundles the file `path`, line-numbered `source` text, and array of target `nodes` (`src/ai/crux.ts:30-34`).
- `NodeCrux`: Returns the symbol `id`, one-sentence `summary`, and the smallest contiguous `crux_start`/`crux_end` file line range (`src/ai/crux.ts:36-41`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      J["SourceFileWithLineNumbers"] --> K["TargetDefinitionsList"]
      K --> L["OneSentenceBusinessLogicSummary"]
      K --> M["ContiguousFocalSpanCrux"]
    end
    subgraph "CodeEntitySpace"
      J --> N["numberLines(source)"]
      K --> O["userContent(input)"]
      N --> P["ChatCruxSummarizer.describeFile"]
      O --> P
      P --> Q["parseResults(obj)"]
      Q --> R["record_symbols"]
    end
```
*Diagram 2: Bridging file text and target definitions to `ChatCruxSummarizer` and `record_symbols`.*

### Trivial Spans and the `0/0` Rule
The system prompt mandates that trivial symbols (getters, simple data holders, one-line delegations) must still be returned, but with `crux_start: 0` and `crux_end: 0` (`src/ai/crux.ts:81-90`). This 0/0 indication distinguishes between missing entries and explicitly trivial definitions, ensuring they are not dropped or marked as pending.

Sources: `src/ai/crux.ts:1-150`

---

## 3. Synthesis of Architecture Nodes (`src/ai/synthesize.ts`)

Once per-file summaries are computed, the synthesis pass (`src/ai/synthesize.ts`) aggregates file-level prose into a curated architecture graph (`src/ai/synthesize.ts:1-8`). 

`ChatSynthesizer` uses forced tool calling with the `record_graph` tool to enforce a strict schema (`src/ai/synthesize.ts:129-140`). Nodes are categorized into three granularities:
1. **`system` nodes**: Groups files collaborating as one logical component (e.g., directory or module).
2. **`file` nodes**: Reserved for substantial, standalone modules.
3. **`concept` nodes**: Cross-cutting design invariants, caching mechanisms, or data flows spanning multiple files.

Nodes are linked using a strict set of relation verbs (`part_of`, `uses`, `depends_on`, `produces`, `configures`, `validates`, `implements`) to maintain semantic precision for downstream AI agents (`src/ai/synthesize.ts:40-54`).

Sources: `src/ai/synthesize.ts:1-126`

---

## 4. Failure Handling and Gatekeeping (`LlmFailureGate`)

To prevent endless loops or silent degradation during large codebase enrichments, LLM passes utilize `LlmFailureGate` (`src/ai/failure.ts:1-91`).

### Consecutive Failures vs. Content-Quality Misses
- **Terminal Errors**: Authentication failures (`401`, `403`, invalid API keys) or quota exhaustion (`402`, insufficient funds) trigger an immediate abort via `terminalReason()` (`src/ai/failure.ts:31-40`).
- **Consecutive Failures**: If a provider experiences 5 consecutive failures (`MAX_CONSECUTIVE_FAILURES = 5`), the pass halts to prevent wasted API costs (`src/ai/failure.ts:23-24`).
- **Content-Quality Misses (Issue #235)**: Unparseable or empty tool calls count towards `failedFiles` and prevent invalid states from being cached as `"ready"` (`test/graph-enrich-quality.test.ts:79-94`), but they do *not* trip the consecutive-failure cutoff unless accompanied by quota/auth errors (`src/ai/failure.ts:68-80`).

### Tool Argument Recovery (`recover-tool.ts`)
Some OpenAI-compatible gateways or models (such as DeepSeek) ignore forced `tool_choice` parameters and instead return structured JSON payloads within the assistant's text content (`src/ai/llm/recover-tool.ts:1-13`). `recoverToolArgsFromContent` inspects fenced blocks and JSON structures to recover tool payloads without throwing errors or dropping summaries (`src/ai/llm/recover-tool.ts:26-94`).

Sources: `src/ai/failure.ts:1-91`, `src/ai/llm/recover-tool.ts:1-94`, `test/graph-enrich-quality.test.ts:1-130`

---

## 5. Checkpointing, Concurrency, and Durability

To ensure long-running `--deep` builds do not lose completed work upon interruption, `enrichGraph` supports periodic durable checkpointing (`src/graph/enrich.ts:39-46`).

- **Concurrency**: Files are processed concurrently up to a configurable limit (`DEFAULT_CONCURRENCY = 5`) (`src/graph/enrich.ts:30-35`). Because each file represents an isolated LLM call with independent line numbering, parallel execution is safe and does not corrupt source slices.
- **Checkpointing**: As files complete, a per-file completion hook invokes `opts.checkpoint()` throttled by `GRAFT_CRUX_CHECKPOINT_MS` (defaulting to 15,000ms) (`src/graph/enrich.ts:49-54`). This flushes partially enriched graphs directly to disk (`wiring.json` / `graph.json`).

Sources: `src/graph/enrich.ts:26-140`

---

## 6. Quality Testing and Verification

The enrichment pipeline is validated by dedicated test suites covering regression scenarios and fault tolerance:
- `test/graph-enrich-quality.test.ts`: Verifies that empty or low-quality crux responses are correctly classified (`empty-toolCalls`, `truncated`, `unparseable`, `empty-parsed`) and that content-quality misses do not trigger fatal abort gates (#235) (`test/graph-enrich-quality.test.ts:79-186`).
- `test/graph-enrich-pending.test.ts`: Confirms that pending nodes with blank summaries are never cached as ready and are retried on subsequent `--deep` runs (#172) (`test/graph-enrich-pending.test.ts:64-114`).

Sources: `test/graph-enrich-quality.test.ts:1-186`, `test/graph-enrich-pending.test.ts:1-162`

---

# Page: LLM Providers and Adapters

# LLM Providers and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/llm/anthropic.ts](src/ai/llm/anthropic.ts)
- [src/ai/llm/factory.ts](src/ai/llm/factory.ts)
- [src/ai/llm/litellm.ts](src/ai/llm/litellm.ts)
- [src/ai/llm/openai.ts](src/ai/llm/openai.ts)
- [src/ai/llm/orcarouter.ts](src/ai/llm/orcarouter.ts)
- [src/ai/llm/types.ts](src/ai/llm/types.ts)
- [src/ai/providers.ts](src/ai/providers.ts)
- [src/engine.ts](src/engine.ts)
- [src/index.ts](src/index.ts)
- [test/litellm-adapter.test.ts](test/litellm-adapter.test.ts)
- [test/llm-adapters.test.ts](test/llm-adapters.test.ts)
- [test/orcarouter-adapter.test.ts](test/orcarouter-adapter.test.ts)

</details>



## Purpose and Scope

This page documents the Tier-2 LLM Enrichment subsystem of `graft`, focusing on provider selection, configuration resolution, the model factory pattern, and concrete transport adapters (`openai`, `anthropic`, `litellm`, and `orcarouter`). It covers how `graft` treats providers as wire formats rather than vendor bindings, manages API credentials and endpoint fallbacks, normalizes chat requests and responses across disparate APIs, and implements robust recovery logic for non-standard or reasoning-tier model errors.

Sources: [`src/ai/providers.ts:1-118`](), [`src/ai/llm/factory.ts:1-64`](), [`src/engine.ts:1-162`]().

---

## 1. Provider Selection and Configuration (`src/ai/providers.ts`)

The configuration engine in `src/ai/providers.ts` resolves user-facing engine options, environment variables, and fallback keys into a unified `ResolvedConfig` object. `graft` is vendor-neutral: the `provider` property specifies the wire format or SDK rather than a specific commercial entity. For example, the `openai` provider wire format can target OpenAI, OpenRouter, Fireworks, Groq, DeepSeek, Together, Ollama, or a local server by adjusting `baseUrl`.

### Configuration Resolution Flow

```mermaid
graph TD
    subgraph "Configuration Input"
    A["EngineConfig Input"] --> B["resolveConfig()"]
    C["process.env"] --> B
    end
    subgraph "Resolution Logic"
    B --> D{"Provider Selected?"}
    D -->|"GRAFT_PROVIDER"| E["Determine Wire Format"]
    E --> F{"API Key Resolved?"}
    F -->|"GRAFT_API_KEY -> OPENROUTER_API_KEY -> ORCAROUTER_API_KEY"| G["Select Active Credentials"]
    G --> H{"Base URL Resolved?"}
    H -->|"GRAFT_BASE_URL / Defaults"| I["ResolvedConfig Output"]
    end
    style B fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Sources: [`src/ai/providers.ts:17-117`]()*

### Key Interfaces and Functions

- `EngineConfig`: The public configuration interface exposed to API and CLI consumers (`src/ai/providers.ts:17-39`).
- `ResolvedConfig`: The fully-resolved configuration containing absolute paths, active provider bindings, and default headers (`src/ai/providers.ts:41-55`).
- `resolveConfig(config: EngineConfig)`: Merges programmatic options with environment variables (`GRAFT_PROVIDER`, `GRAFT_API_KEY`, `GRAFT_MODEL`, `GRAFT_BASE_URL`), handling legacy fallbacks like `OPENROUTER_API_KEY` and `ORCAROUTER_API_KEY` (`src/ai/providers.ts:76-117`).
- `DEFAULT_MODELS`: Maps each `ProviderKind` (`openai`, `anthropic`, `litellm`, `orcarouter`) to its default model ID (`src/ai/providers.ts:61-68`).

Sources: [`src/ai/providers.ts:1-118`]().

---

## 2. LLM Factory and Transport Routing (`src/ai/llm/factory.ts`)

The `graft` LLM factory acts as the single choke point that transforms resolved configuration parameters into an executable `ChatModel` instance. By defining a strict `ProviderKind` union type, the factory decouples internal AI synthesis tasks (such as code summarization and crux extraction) from underlying transport SDKs.

### Factory Routing Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
    EC1["Graft.chatModel()"] -->|calls| FC["createChatModel()"]
    FC -->|instantiates| C1["OpenAIChatModel"]
    FC -->|instantiates| C2["AnthropicChatModel"]
    FC -->|instantiates| C3["LiteLLMChatModel"]
    FC -->|instantiates| C4["OrcaRouterChatModel"]
    end
    subgraph "Provider Adapters"
    C1 -->|wraps| OSDK["openai SDK"]
    C2 -->|wraps| ASDK["@anthropic-ai/sdk"]
    C3 -->|extends| C1
    C4 -->|extends| C1
    end
    style EC1 fill:none,stroke:#000,stroke-width:2px
    style FC fill:none,stroke:#000,stroke-width:2px
```
*Sources: [`src/engine.ts:124-141`](), [`src/ai/llm/factory.ts:34-64`]()*

### Implementation Details

- `ProviderKind`: Union type supporting `"openai"`, `"anthropic"`, `"litellm"`, and `"orcarouter"` (`src/ai/llm/factory.ts:23`).
- `createChatModel(cfg: ChatModelConfig)`: Switches on `cfg.provider`, instantiating the corresponding adapter class while passing through API keys, base URLs, model IDs, and custom headers (`src/ai/llm/factory.ts:34-64`). An exhaustive check ensures compile-time safety for new provider kinds.

Sources: [`src/ai/llm/factory.ts:1-64`](), [`src/engine.ts:123-141`]().

---

## 3. Adapter Implementations

### OpenAI-Compatible and Proxy Adapters (`src/ai/llm/openai.ts`, `litellm.ts`, `orcarouter.ts`)

The `OpenAIChatModel` class wraps the official `openai` SDK to support any OpenAI-compatible endpoint. It handles:
- **Cache Breakpoints**: Converts `cacheBreakpoint: true` flags into `cache_control: { type: "ephemeral" }` content parts for OpenRouter-to-Anthropic passthrough (`src/ai/llm/openai.ts:36-40`).
- **Token Usage Normalization**: Subtracts cached tokens from total input tokens so that `Usage.input` represents uncached-only token consumption (`src/ai/llm/openai.ts:9-10`, `test/llm-adapters.test.ts:50`).
- **Structured Output Coercion**: For `responseFormat: { kind: "json" }`, injects a synthetic `emit_json` function tool and forces tool choice, ensuring reliable structured extraction across non-native models (`src/ai/llm/openai.ts:158-166`).

Specialized proxy adapters extend `OpenAIChatModel` with vendor defaults and auto-discovery:
- `LiteLLMChatModel`: Points at `http://localhost:4000` by default (`src/ai/llm/litellm.ts:25-33`). Provides `listLiteLLMModels()` to query `GET /v1/models` for proxy-routed models (`src/ai/llm/litellm.ts:35-54`).
- `OrcaRouterChatModel`: Points at `https://api.orcarouter.ai/v1` by default (`src/ai/llm/orcarouter.ts:25-33`). Provides `listOrcaRouterModels()` for gateway model auto-discovery (`src/ai/llm/orcarouter.ts:35-54`).

Sources: [`src/ai/llm/openai.ts:1-168`](), [`src/ai/llm/litellm.ts:1-55`](), [`src/ai/llm/orcarouter.ts:1-55`]().

### Native Anthropic Adapter (`src/ai/llm/anthropic.ts`)

The `AnthropicChatModel` class wraps `@anthropic-ai/sdk`, interfacing directly with the Anthropic Messages API without translation bottlenecks:
- **System and User Messages**: Maps system prompts to top-level `system` parameters and groups content blocks appropriately (`src/ai/llm/anthropic.ts:51-58`).
- **Tool Result Coalescing**: Automatically coalesces consecutive tool result blocks answering an assistant turn into a single user message as required by the Messages API (`src/ai/llm/anthropic.ts:59-72`).
- **State Preservation**: Replays assistant turns verbatim via `providerRaw` storage, ensuring that thinking-block cryptographic signatures survive multi-turn conversation loops (`src/ai/llm/anthropic.ts:106-114`, `136-141`).
- **Usage Normalization**: Maps `input_tokens`, `output_tokens`, `cache_read_input_tokens`, and `cache_creation_input_tokens` to `graft`'s unified `Usage` structure (`src/ai/llm/anthropic.ts:151-158`).

Sources: [`src/ai/llm/anthropic.ts:1-159`]().

---

## 4. Tool Recovery, Fallbacks, and Edge-Case Handling

Local servers, gateway proxies, and reasoning-family models frequently deviate from the strict OpenAI Chat Completions specification. `OpenAIChatModel` incorporates defensive retry and error-recovery handlers to ensure uninterrupted operation:

```mermaid
graph TD
    subgraph "Request Lifecycle"
    R1["OpenAIChatModel.create()"] --> R2["Execute OpenAI API Call"]
    R2 -->|Success| R3["Return ChatResponse"]
    R2 -->|APIError 400| E1{"Error Matcher"}
    end
    subgraph "Recovery Strategies"
    E1 -->|"isRejectedObjectToolChoice"| S1["Retry with tool_choice: 'required'"]
    E1 -->|"isRejectedMaxTokens"| S2["Switch to max_completion_tokens"]
    E1 -->|"isRejectedTemperature"| S3["Omit temperature parameter"]
    E1 -->|"isRejectedToolsWithReasoning"| S4["Inject reasoning_effort: 'none'"]
    end
    style R1 fill:none,stroke:#000,stroke-width:2px
    style E1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [`src/ai/llm/openai.ts:80-131`]()*

### Recovery Predicates

- `isRejectedObjectToolChoice(err)`: Detects servers (such as LM Studio) that reject object-form `tool_choice` with a 400 status. Automatically retries using string-form `required` when a single tool is requested (`src/ai/llm/openai.ts:80-86`, `test/llm-adapters.test.ts:119-152`).
- `isRejectedMaxTokens(err)`: Detects newer reasoning models (such as o1/o3/o4 or gpt-5) that reject `max_tokens`, falling back to `max_completion_tokens` (`src/ai/llm/openai.ts:95-101`).
- `isRejectedTemperature(err)`: Catches temperature restrictions on fixed-temperature reasoning endpoints and strips the parameter (`src/ai/llm/openai.ts:103-110`).
- `isRejectedToolsWithReasoning(err)`: Detects errors when reasoning mode conflicts with function tools, automatically applying the recommended `reasoning_effort: "none"` remedy (`src/ai/llm/openai.ts:123-131`).

Sources: [`src/ai/llm/openai.ts:1-168`](), [`test/llm-adapters.test.ts:1-172`]().

---

# Page: LSP Enrichment

# LSP Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/lsp/enrich.ts](src/graph/lsp/enrich.ts)
- [src/graph/queries/ruby.scm](src/graph/queries/ruby.scm)
- [test/lsp-enrich.test.ts](test/lsp-enrich.test.ts)

</details>



This page details compiler-grade edge resolution via language servers (`src/graph/lsp`), executed during graph enrichment (`graft build --lsp`) [src/graph/lsp/enrich.ts:1-11](). It covers when the enrichment runs, how it bridges AST extraction gaps, and its implementation mechanics.

## Purpose and Scope

The Tier-1 deterministic extraction pipeline builds a wiring graph using Tree-sitter AST queries [src/graph/queries/ruby.scm:1-65](). However, static AST analysis struggles with complex member calls (e.g., `obj.foo()`) where receiver types cannot be statically inferred without full type-checking, and within the generic breadth tier where type information is absent. 

LSP Enrichment invokes an external Language Server Protocol (LSP) server to retrieve compiler-grade call hierarchies [src/graph/lsp/enrich.ts:2-10](). For each callable node, graft queries the language server for outgoing calls, maps the returned file URIs and line spans back to graft nodes, and injects `calls` edges stamped with `confidence: "lsp_resolved"` [src/graph/lsp/enrich.ts:4-8, 121-135](). Because it relies on actual compiler resolution, it eliminates the name-guessing ambiguity present in heuristic resolvers while operating in a best-effort, graceful degradation mode [src/graph/lsp/enrich.ts:8-10]().

Sources: [src/graph/lsp/enrich.ts:1-11](), [src/graph/queries/ruby.scm:1-65]()

---

## Architecture and Data Flow

The enrichment process is an optional post-processing step invoked against an existing `GraphV1` instance [src/graph/lsp/enrich.ts:35-39](). It determines which languages are present in the graph, queries the server registry via `pickServer`, and spawns the appropriate subprocess client [src/graph/lsp/enrich.ts:40-42, 74]() via `LspClient`.

```mermaid
graph TD
    sub5["Natural Language Space: User Command"]
    sub5 -->|"graft build --lsp"| nodeA["enrichWithLsp"]
    
    sub6["Code Entity Space: Graph and Server"]
    nodeA -->|"languagesPresent"| nodeB["pickServer"]
    nodeB -->|"serverConfig"| nodeC["LspClient"]
    nodeC -->|"initialize / didOpen"| nodeD["LanguageServerSubprocess"]
    nodeD -->|"prepareCallHierarchy"| nodeE["outgoingCalls"]
    nodeE -->|"callee.uri + selectionRange"| nodeF["nodeAt / relPosix"]
    nodeF -->|"EdgeV1 calls (lsp_resolved)"| nodeG["GraphV1 Edges Array"]

    style nodeA fill:#f9f,stroke:#333,stroke-width:2px
    style nodeG fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/graph/lsp/enrich.ts:35-140]()

---

## Implementation Mechanics and Core Functions

The core orchestration logic resides in `enrichWithLsp` [src/graph/lsp/enrich.ts:35-140](). The function executes several key steps:

1. **Root Canonicalization**: `realpathSync(root)` resolves symlinked checkouts (such as macOS `/tmp` to `/private/tmp`, common in CI environments) to prevent file URI mismatching [src/graph/lsp/enrich.ts:45-50]().
2. **Span Indexing**: Nodes are indexed by file path and parsed via `parseSpan` to map 1-indexed line spans to `NodeV1` objects [src/graph/lsp/enrich.ts:52-61](). The helper `nodeAt(rel, line)` identifies the innermost definition containing a given line [src/graph/lsp/enrich.ts:63-67]().
3. **Warmup and Readiness**: `namePos(src)` locates the exact character position of a definition's name token [src/graph/lsp/enrich.ts:87-97](). The client waits for server indexing to complete via `client.waitUntilReady` [src/graph/lsp/enrich.ts:99-108]().
4. **Call Hierarchy Querying**: For each source callable node, `client.prepareCallHierarchy` and `client.outgoingCalls` retrieve outgoing call references [src/graph/lsp/enrich.ts:111-121]().
5. **Edge Insertion**: Returned callee URIs are translated to repository-relative paths via `relPosix`, mapped to graph nodes, and appended to `graph.edges` with `confidence: "lsp_resolved"` if not already present [src/graph/lsp/enrich.ts:123-136]().

```mermaid
graph TD
    sub1["Natural Language Space: Source Lookup"]
    sub1 -->|"namePos(src)"| node1["Scan source span lines for src.name"]
    
    sub2["Code Entity Space: LSP Translation"]
    node1 -->|"prepareCallHierarchy"| node2["CallHierarchyItem[]"]
    node2 -->|"outgoingCalls"| node3["CallHierarchyOutgoingCall[]"]
    node3 -->|"fileURLToPath + relPosix"| node4["Verify in-repo path"]
    node4 -->|"nodeAt(rel, line)"| node5["Target NodeV1"]
    node5 -->|"Existing edge check"| node6["Push EdgeV1: confidence = lsp_resolved"]

    style node1 fill:#f9f,stroke:#333,stroke-width:2px
    style node6 fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/graph/lsp/enrich.ts:27-140]()

---

## Registry Selection and Graceful Degradation

LSP enrichment is strictly opt-in and designed around a best-effort, zero-crash contract. If no language server is configured for the repository's languages, or if the server binary is missing, timeout occurs, or an error is thrown, the function returns the graph completely unchanged [src/graph/lsp/enrich.ts:2-10, 42-43, 75]().

The test suite validates this contract by asserting that unsupported repositories or missing servers result in immediate, safe no-ops without throwing exceptions [test/lsp-enrich.test.ts:1-44]().

| Test Case | Condition | Expected Result | Source Reference |
| :--- | :--- | :--- | :--- |
| `pickServer: no languages` | Empty language set passed to `pickServer` | Returns `null` | [test/lsp-enrich.test.ts:13-15]() |
| `pickServer: unknown language` | Unsupported languages (e.g. `cobol`, `fortran`) | Returns `null` | [test/lsp-enrich.test.ts:17-20]() |
| `enrichWithLsp: no-op` | Graph with unsupported language files | `server: null`, `added: 0`, graph edges untouched | [test/lsp-enrich.test.ts:28-44]() |

Sources: [src/graph/lsp/enrich.ts:35-44](), [test/lsp-enrich.test.ts:1-44]()

---

# Page: Visualization and Viewer

# Visualization and Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/blast/diff.ts](src/blast/diff.ts)
- [src/blast/viz.ts](src/blast/viz.ts)
- [src/viz/assemble.ts](src/viz/assemble.ts)
- [src/viz/export.ts](src/viz/export.ts)
- [test/blast-viz.test.ts](test/blast-viz.test.ts)
- [test/blast.test.ts](test/blast.test.ts)
- [test/viz-export.test.ts](test/viz-export.test.ts)
- [viewer/data.ts](viewer/data.ts)
- [viewer/detail.ts](viewer/detail.ts)
- [viewer/graph.ts](viewer/graph.ts)
- [viewer/main.ts](viewer/main.ts)
- [viewer/style.css](viewer/style.css)

</details>



## Purpose and Scope

The Visualization and Viewer layer provides an interactive, web-based graphical interface for exploring code wiring graphs, concept maps, and pull request blast radii. Built with a zero-server philosophy, graft's visualization engine can either stream live data from a local build or pack an entire interactive session into a single self-contained HTML file [src/viz/export.ts:1-16](). 

This is a parent page. For deep technical details, refer to the child pages:
- [Viewer Frontend](#7.1) — Covers client-side TypeScript modules (`viewer/main.ts`, `viewer/graph.ts`, `viewer/detail.ts`, `viewer/data.ts`), styles (`viewer/style.css`), and the build bundle pipeline.
- [Viz Assembly, Serve and Export](#7.2) — Covers graph serialization (`src/viz/assemble.ts`), standalone export packaging (`src/viz/export.ts`), and blast radius visual representations (`src/blast/viz.ts`).

Sources: `src/viz/export.ts:1-16`, `src/viz/assemble.ts:1-15`, `viewer/main.ts:1-9`

---

## Architecture Overview

The visualization workflow bridges conceptual documentation, deterministic code graph extractions [viewer/data.ts:133-172](), and git diff analysis [src/blast/viz.ts:1-20](). 

```mermaid
flowchart TD
  sub5 ["Natural Language Space"]
    A["Concept Markdown files (.md)"] --> B["assembleContextGraph() src/viz/assemble.ts"]
  sub6 ["Code Entity Space"]
    C["wiring.json / Code Graph"] --> D["loadCodeGraph() viewer/data.ts"]
    E["Git Diff / Blast Report"] --> F["blastVizGraph() src/blast/viz.ts"]
  B --> G["VizGraph Document"]
  D --> G
  F --> G
  G --> H["exportViz() src/viz/export.ts"]
  H --> I["Standalone index.html Artifact"]
  G --> J["Local Dev Server /SSE"]
  J --> K["GraphView d3-force viewer/graph.ts"]
  I --> K

  classDef default stroke:#000,fill:none;
```
*Diagram: Flow of graph assembly, transformation, and export combining natural language concept spaces with code entity graphs.*

Sources: `src/viz/assemble.ts:132-183`, `src/viz/export.ts:92-143`, `viewer/data.ts:133-172`, `src/blast/viz.ts:160-223`

---

## 7.1 Viewer Frontend

The client-side viewer is structured as modular TypeScript components located in the `viewer/` directory. It uses `d3-force` to render force-directed wiring diagrams and provides split-pane sidebars for node details, contributor metadata, and file diff evidence.

For detailed technical specifications regarding the DOM wiring, state management, tree outlines, and d3 physics simulation, see [Viewer Frontend](#7.1).

Sources: `viewer/main.ts:1-10`, `viewer/graph.ts:1-21`, `viewer/detail.ts:1-7`

---

## 7.2 Viz Assembly, Serve and Export

Server-side visualization utilities coordinate the ingestion of `.md` concept files, wiring inventories (`.graph/wiring.json`), and pull request diffs (`src/blast/diff.ts`), transforming them into a unified `VizGraph` contract consumed by the frontend [src/viz/assemble.ts:82-95](). 

```mermaid
flowchart TB
  sub1 ["Assembly & Export Pipeline"]
    AA["Context Dir (.md files)"] --> AB["assembleContextGraph() src/viz/assemble.ts"]
    AC[".graph/wiring.json"] --> AD["codeGraph() src/viz/export.ts"]
    AE["Blast Report"] --> AF["blastVizGraph() src/blast/viz.ts"]
    AB --> AG["VizGraph Payload"]
    AD --> AG
    AF --> AG
    AG --> AH["inlineJson() src/viz/export.ts"]
    AH --> AI["exportViz() src/viz/export.ts"]
    AI --> AJ["Self-Contained HTML Artifact"]
  end

  classDef default stroke:#000,fill:none;
```
*Diagram: Assembly and export mechanisms turning disparate graph stores into deployable single-file visualizations.*

For details on local server routes, SSE live-reload streams, and static HTML bundling guards, see [Viz Assembly, Serve and Export](#7.2).

Sources: `src/viz/assemble.ts:132-183`, `src/viz/export.ts:59-143`, `src/blast/viz.ts:160-223`

---

# Page: Viewer Frontend

# Viewer Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-viewer.mjs](scripts/build-viewer.mjs)
- [src/blast/viz.ts](src/blast/viz.ts)
- [src/viz/assemble.ts](src/viz/assemble.ts)
- [viewer/data.ts](viewer/data.ts)
- [viewer/detail.ts](viewer/detail.ts)
- [viewer/graph.ts](viewer/graph.ts)
- [viewer/index.html](viewer/index.html)
- [viewer/main.ts](viewer/main.ts)
- [viewer/style.css](viewer/style.css)
- [viewer/tree.ts](viewer/tree.ts)

</details>



The viewer frontend provides an interactive, zero-dependency browser-based interface for exploring context graphs, code wiring graphs, structural code outlines, and pull request blast radii via the `graft viz` command. It is architected as a lightweight, single-page application built using native TypeScript, SVG, `d3-force`, and `esbuild`.

---

## 1. Build Pipeline and Static Assets

The viewer application is bundled at build time via `scripts/build-viewer.mjs`, which compiles `viewer/main.ts` into a self-contained ES module bundle (`dist/viewer/app.js`) and copies static UI templates and stylesheets (`viewer/index.html`, `viewer/style.css`) into the distribution target. This design ensures that when running `graft viz`, the server can serve the visualization bundle directly without requiring any runtime package installation or client-side compilation steps.

The markup shell in `viewer/index.html` defines the application layout, containing an app header with tab navigation (`context`, `code`, `outline`), an interactive node search input, a stage layout hosting an SVG canvas [viewer/index.html:29](), a collapsible tree outline view [viewer/index.html:40](), a resizer split-pane handle [viewer/index.html:43](), and a detail sidebar [viewer/index.html:44]().

The style definitions in `viewer/style.css` establish design tokens utilizing CSS custom properties. It includes media queries and attribute selectors (`:root[data-theme="dark"]`) to support dynamic light and dark theme switching while mapping node types and edge relation families to distinct semantic color tokens [viewer/style.css:1-36]().

```mermaid
graph TD
    sub5["scripts/build-viewer.mjs"] -->|"build()"| esbuild["esbuild bundle"]
    esbuild -->|"outputs app.js"| outDir["dist/viewer/app.js"]
    sub5 -->|"copyFileSync()"| html["viewer/index.html"]
    sub5 -->|"copyFileSync()"| css["viewer/style.css"]
    html --> outDirHtml["dist/viewer/index.html"]
    css --> outDirCss["dist/viewer/style.css"]
```
*Diagram 1: Viewer build bundling workflow connecting source modules to distribution assets.*

Sources: `scripts/build-viewer.mjs`, `viewer/index.html`, `viewer/style.css`

---

## 2. Data Layer and Model Normalization

The data layer (`viewer/data.ts`) defines TypeScript interfaces for graph structures (`VizGraph`, `VizNode`, `VizEdge`, `Evidence`, `NodeOwner`) and manages data fetching from the local graft server endpoints (`/api/context-graph`, `/api/code-graph`) or via statically inlined payloads (`__GRAFT_DATA__`) embedded during `graft viz --export` operations [viewer/data.ts:47-132]().

Relations are categorized into four semantic `Family` types (`structure`, `dependency`, `contract`, `association`) via `famOf()`, which governs force simulation spring rest lengths (`REST`) and visual representation [viewer/data.ts:63-78](). Relation verbs are mapped into searchable chip filter keys using `chipKey()`, and associated with hover hint descriptions via `CHIP_HINT` [viewer/data.ts:81-97](). Node types are mapped to theme color variables using `colorToken()` [viewer/data.ts:112-115]().

Server-side, `src/viz/assemble.ts` reads markdown node files from context directories, parses frontmatter metadata containing links and source references, normalizes legacy relation verbs via `NORMALIZE_RELATION`, and prunes dangling edges whose targets do not exist [src/viz/assemble.ts:102-183](). Similarly, `src/blast/viz.ts` constructs a render-ready `VizGraph` from pull request blast radius reports, attaching code hunks (`Evidence`) and contributor metadata (`NodeOwner`) to changed and affected nodes [src/blast/viz.ts:21-160]().

```mermaid
graph TD
    subgraph Natural Language Space
        contextMd["Context Markdown Files (*.md)"]
        blastReport["BlastReport (Diff & Impact)"]
    end

    subgraph Code Entity Space
        assembleContext["assembleContextGraph() src/viz/assemble.ts"]
        buildBlast["buildBlastGraph() src/blast/viz.ts"]
        dataLayer["loadContextGraph() / loadCodeGraph() viewer/data.ts"]
    end

    contextMd --> assembleContext
    blastReport --> buildBlast
    assembleContext --> dataLayer
    buildBlast --> dataLayer
    dataLayer --> graphView["GraphView viewer/graph.ts"]
```
*Diagram 2: Bridge from natural language documentation and git diff structures to typed viewer graph data entities.*

Sources: `viewer/data.ts`, `src/viz/assemble.ts`, `src/blast/viz.ts`

---

## 3. Application Initialization and State Management

The entry point module `viewer/main.ts` initializes application state, binds DOM elements, coordinates view switching, and wires event listeners for UI interactions [viewer/main.ts:1-20](). 

The application manages three main tabs:
- **Context**: Renders concept and system-level relationship maps.
- **Code**: Renders the AST-extracted symbol wiring graph.
- **Outline**: Renders a hierarchical collapsible tree view of files and symbols.

Dynamic filtering is handled via `renderChips()` and `renderLegend()`, which dynamically generate interactive DOM buttons for edge relation verbs and node types, allowing users to toggle visibility flags on the `GraphView` instance [viewer/main.ts:32-112](). Live reloading is supported via `onServerChange()`, which establishes an `EventSource` connection to `/events` to automatically refresh data when graph assets are rebuilt on disk [viewer/data.ts:175-183]().

```mermaid
graph TD
    main["viewer/main.ts"] -->|"setActiveTab()"| tabSwitch{Tab Selector}
    tabSwitch -->|"context / code"| graphView["GraphView viewer/graph.ts"]
    tabSwitch -->|"outline"| outlineView["renderOutline viewer/tree.ts"]
    main -->|"showDetail()"| detailPanel["renderDetail viewer/detail.ts"]
    main -->|"renderChips() / renderLegend()"| filterUI["UI Edge/Type Filters"]
```
*Diagram 3: Main controller dispatch and view coordination flow within `viewer/main.ts`.*

Sources: `viewer/main.ts`, `viewer/data.ts`

---

## 4. Force-Directed Graph Simulation

The `GraphView` class in `viewer/graph.ts` implements a force-directed layout engine backed by `d3-force` [viewer/graph.ts:87-111](). It uses Barnes-Hut approximation to maintain interactive performance on large graphs [viewer/graph.ts:2-4](). Rendering uses persistent SVG nodes and paths whose attributes are updated per simulation tick rather than recreated, preventing render stutter.

Edge grammars and styles are configured based on semantic relation types and confidence markers [viewer/graph.ts:6-15](). Focus mode isolates selected nodes, highlighting outgoing dependencies (amber) and incoming dependents (teal) while dimming unselected graph elements. Additionally, `ownerBadges()` renders contributor avatars and commit counts fanned out from node bubbles [viewer/graph.ts:62-85]().

Sources: `viewer/graph.ts`, `viewer/data.ts`

---

## 5. Detail Panel and Outline Tree

The detail panel module (`viewer/detail.ts`) formats comprehensive metadata for selected nodes. It renders node summaries, contributor lists with calculated relative dates via `sinceDay()` and initials via `initials()`, and code diff snippets (`Evidence`) complete with line numbers and added/deleted markers [viewer/detail.ts:1-147](). It also presents interactive navigation buttons for incoming and outgoing graph links [viewer/detail.ts:129-146]().

The outline view (`viewer/tree.ts`) renders the code graph's hierarchical `contains` relationships (file → class → method) as a collapsible tree structure [viewer/tree.ts:1-4](). It provides helper buttons for mass expansion and collapse, computes descendant symbol counts recursively via `countDesc()`, and synchronizes selection state with the main application [viewer/tree.ts:18-65]().

Sources: `viewer/detail.ts`, `viewer/tree.ts`

---

# Page: Viz Assembly, Serve and Export

# Viz Assembly, Serve and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/graft-blast/action.yml](.github/actions/graft-blast/action.yml)
- [src/blast/blast.ts](src/blast/blast.ts)
- [src/blast/diff.ts](src/blast/diff.ts)
- [src/blast/evidence.ts](src/blast/evidence.ts)
- [src/blast/render.ts](src/blast/render.ts)
- [src/viz/export.ts](src/viz/export.ts)
- [src/viz/serve.ts](src/viz/serve.ts)
- [test/blast-render.test.ts](test/blast-render.test.ts)
- [test/blast-viz.test.ts](test/blast-viz.test.ts)
- [test/blast.test.ts](test/blast.test.ts)
- [test/viz-export.test.ts](test/viz-export.test.ts)
- [test/viz-serve.test.ts](test/viz-serve.test.ts)

</details>



This page details the implementation of `src/viz` and `src/blast` visualization, covering context and code graph assembly, the zero-dependency local visualization server with live-reload support, standalone self-contained HTML artifact generation for pull requests, and Mermaid/markdown diff rendering.

---

## 1. Visualization Data Assembly and Graph Model

The visualization engine unifies conceptual context models (`.context/*.md` concept and system files) with structural wiring graphs (`.graph/wiring.json`) into a cohesive graph representation (`VizGraph`) consumed by both the local web viewer and exported artifacts [src/viz/export.ts:19-69](). 

For pull request reviews, `src/blast/viz.ts` maps `BlastReport` structures into viewer-compatible graph nodes (`changed` and `affected` types) where edges represent dependency direction (e.g., dependent modules pointing to changed areas via `depends_on`) [test/blast-viz.test.ts:70-95]().

```mermaid
graph TB
  subclass["NaturalLanguageSpace"]
    ContextFiles["".context/*.md concept files""]
    MarkdownNotes[""Markdown Context Cards""]
  end

  subclass2["CodeEntitySpace"]
    WiringJson["".graph/wiring.json""]
    BlastRepo[""BlastReport (src/blast/blast.ts)""]
  end

  subclass3["CodeEntitySpace"]
    Assemble[""assembleContextGraph() src/viz/assemble.ts""]
    CodeGraph[""codeGraph() src/viz/export.ts""]
    BlastViz[""blastVizGraph() src/blast/viz.ts""]
  end

  ContextFiles --> Assemble
  MarkdownNotes --> Assemble
  WiringJson --> CodeGraph
  BlastRepo --> BlastViz
```
Sources: `src/viz/export.ts:19-69`, `src/blast/viz.ts:1-150`

---

## 2. Local Visualization Server

The local viewer server (`src/viz/serve.ts`) operates with zero runtime dependencies using `node:http`. It serves static assets from the bundled viewer directory, exposes JSON inspection endpoints, and maintains a Server-Sent Events (SSE) channel for real-time live-reload [src/viz/serve.ts:1-10].

### Endpoint Routing and SSE Architecture
The HTTP server routes incoming requests based on path matching:
* `GET /`, `GET /index.html`, `GET /app.js`, `GET /style.css`: Resolves static assets from `viewerDir`, returning `404` with an explanatory error if the distribution bundle is missing [src/viz/serve.ts:31-74]().
* `GET /api/context-graph`: Dynamically invokes `assembleContextGraph(opts.contextDir)` on every request [src/viz/serve.ts:76-80]().
* `GET /api/code-graph`: Reads `.graph/wiring.json`, validating the schema version (`meta.version === 1`) and returning appropriate error payloads if missing or unbuilt [src/viz/serve.ts:82-99]().
* `GET /events`: Establishes an SSE stream (`text/event-stream`), registering client connections and listening to disk modifications on `contextDir` via `node:fs` `watch` [src/viz/serve.ts:101-111](). File changes trigger a debounced notification (`WATCH_DEBOUNCE_MS = 300`) broadcasting `data: change\n\n` to all active SSE clients [src/viz/serve.ts:127-136]().

Port selection incorporates fallback behavior, attempting sequential ports up to `PORT_ATTEMPTS = 10` if `EADDRINUSE` occurs [src/viz/serve.ts:28-55, 117-125]().

```mermaid
graph TB
  Client["Browser Client"] -->|"GET /"| Server["createServer src/viz/serve.ts"]
  Server -->|"Static Files"| Static["viewerDir files"]
  Server -->|"GET /api/context-graph"| ContextAPI["assembleContextGraph()"]
  Server -->|"GET /api/code-graph"| CodeAPI[".graph/wiring.json"]
  Server -->|"GET /events (SSE)"| SSE["watch() FSWatcher src/viz/serve.ts"]
  SSE -->|"Debounce 300ms"| Client
```
Sources: `src/viz/serve.ts:1-149`, `test/viz-serve.test.ts:1-101`

---

## 3. Standalone HTML Artifact Export

To support serverless environments (such as GitHub Pages or PR comment attachments), `src/viz/export.ts` provides `exportViz()`, which packages the viewer interface, stylesheets, bundled scripts, and graph payloads into a single self-contained HTML file [src/viz/export.ts:1-16]().

### Inlining and Safety Transformations
The export process performs strict string replacement and serialization safeguards:
1. **Asset Tag Verification**: Before modifications, the exporter asserts that `viewerDir/index.html` contains exact template tags (`LINK_TAG` and `SCRIPT_TAG`), preventing silent export failures of broken paths [src/viz/export.ts:92-100]().
2. **Replacer Functions**: To inject CSS and JavaScript, replacement uses functions rather than strings. JavaScript minified bundles frequently contain regex/replacement substitution patterns like `$&`, `$\'`, and `$\``, which would otherwise expand incorrectly and re-introduce external `<script src>` tags [src/viz/export.ts:134-138]().
3. **JSON Script Shielding (`inlineJson`)**: Inlining graph JSON payloads inside `<script>` blocks introduces the risk of premature termination if content contains `</script>`. `inlineJson()` escapes `<` characters as `\u003c` and handles JavaScript line/paragraph separators (`\u2028`, `\u2029`) to prevent syntax errors at load time [src/viz/export.ts:71-87, test/viz-export.test.ts:133-146]().
4. **Default Tab Resolution**: Determines initial focus based on available nodes. Sparse structural builds default to the `"code"` tab, while concept-rich graphs open on the `"context"` tab [src/viz/export.ts:111-122]().

Sources: `src/viz/export.ts:1-144`, `test/viz-export.test.ts:1-207`

---

## 4. Blast Visualization and Diff Rendering

`src/blast/render.ts` and `src/blast/viz.ts` transform a `BlastReport` into GitHub-native Mermaid diagrams and markdown comment bodies [src/blast/render.ts:1-14, 83-105]().

### Blast Pipeline and Evidence Flow
The blast radius workflow connects git diff parsing (`src/blast/diff.ts`) to graph traversal hits (`src/graph/traverse.ts`), seeding graph traversal by innermost symbol spans (`src/blast/blast.ts`). Extracted evidence lines are formatted via `src/blast/evidence.ts` to quote exact lines matching the diff [src/blast/blast.ts:1-15, src/blast/evidence.ts:1-126]().

```mermaid
graph TB
  subclass["NaturalLanguageSpace"]
    PRComment[""GitHub PR Comment (src/blast/render.ts)""]
    MarkdownReport[""markdownReport() markdown output""]
  end

  subclass2["CodeEntitySpace"]
    GitDiff[""changedFiles() src/blast/diff.ts""]
    BlastEngine[""blastGraph() src/blast/blast.ts""]
    BlastViz[""blastVizGraph() src/blast/viz.ts""]
    MermaidGen[""mermaidDiagram() src/blast/render.ts""]
  end

  GitDiff --> BlastEngine
  BlastEngine --> BlastViz
  BlastEngine --> MarkdownReport
  BlastViz --> MermaidGen
  MermaidGen --> PRComment
```
Sources: `src/blast/render.ts:1-161`, `src/blast/blast.ts:1-50`, `src/blast/diff.ts:1-50`, `src/blast/evidence.ts:1-126`, `.github/actions/graft-blast/action.yml:1-154`

---

# Page: GitHub App Backend

# GitHub App Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github-app.md](docs/github-app.md)
- [src/app/brain-build.ts](src/app/brain-build.ts)
- [src/app/checkout.ts](src/app/checkout.ts)
- [src/app/identity.ts](src/app/identity.ts)
- [src/app/main.ts](src/app/main.ts)
- [src/app/review.ts](src/app/review.ts)
- [src/app/server.ts](src/app/server.ts)
- [src/brain/attach.ts](src/brain/attach.ts)
- [src/brain/connect.ts](src/brain/connect.ts)
- [src/legacy-args.ts](src/legacy-args.ts)
- [test/app-checkout.test.ts](test/app-checkout.test.ts)

</details>



The GitHub App backend is a server-side service responsible for automated pull request reviews (computing blast radii and posting markdown reports) and on-demand repository onboarding into Trail brains (`docs/github-app.md:1-128`, `src/app/server.ts:1-18`). It runs as a standalone `node:http` server designed for zero-trust environments: it evaluates code via deterministic static analysis (`tree-sitter`) without executing package managers, build scripts, or untrusted hooks (`src/app/checkout.ts:1-17`).

For deep technical dives into the individual components, refer to the child pages:
- [HTTP Server, Routes and Identity](#8.1) — createApp routing, webhook HMAC verification, page store, health, App JWT and installation tokens, work queue and events.
- [Review and Brain Build Workers](#8.2) — Checkout, review generation, review-process/worker child processes, brain-build worker and digest construction.

---

## 8.1. HTTP Server, Routes and Identity

The HTTP server layer provides a minimal, framework-free API surface using `node:http` (`src/app/server.ts:1-11`). It exposes endpoints for health checks (`/healthz`), signed interactive page rendering (`/p/:id`), GitHub webhook ingestion (`/webhook`), and authenticated remote brain building (`/brain/build`) (`src/app/server.ts:119-149`). 

To protect against GitHub's 10-second webhook timeout during intensive multi-minute code reviews, incoming webhook payloads are cryptographically verified using HMAC signatures, queued in memory via `WorkQueue`, and immediately acknowledged with a `202 Accepted` response (`src/app/server.ts:9-17`, `src/app/server.ts:131-149`). Authentication relies on signing short-lived JSON Web Tokens (JWTs) using the app's private RSA key, which are then exchanged for repository-scoped installation tokens managed by `InstallationTokens` (`src/app/identity.ts:1-44`).

For detailed implementation details, routing logic, and identity management, see [HTTP Server, Routes and Identity](#8.1).

### Architecture of HTTP Routing and Request Handling

```mermaid
graph TD
    Client["Incoming Request"] --> Server["src/app/server.ts:createServer"]
    Server --> Health{"GET /healthz"}
    Server --> Page{"GET /p/:id"}
    Server --> Webhook{"POST /webhook"}
    Server --> Build{"POST /brain/build"}
    
    Webhook --> Verify["src/app/identity.ts:verifySignature"]
    Verify --> Queue["src/app/queue.ts:WorkQueue"]
    Page --> Pages["src/app/pages.ts:PageStore"]
    Build --> Access["src/app/brain-build.ts:checkRepoAccess"]

    sub-graph "Sources"
    style Server fill:none
    end
```
Sources: `src/app/server.ts:119-149`, `src/app/identity.ts:1-44`

---

## 8.2. Review and Brain Build Workers

Review and build execution is isolated from the main HTTP event loop by running jobs in dedicated child processes (`src/app/server.ts:13-17`). When a pull request event is dispatched, `reviewPullRequest` clones the target branch into a temporary directory using strict containment flags: git hooks are disabled (`core.hooksPath=/dev/null`), terminal prompts are suppressed, and installation tokens are passed via headers rather than persisted in `.git/config` (`src/app/checkout.ts:64-98`).

The worker builds a structural code graph via `buildGraph`, computes the change blast radius against the base ref, names affected components, attaches codeowners, and posts a self-contained markdown report alongside a signed interactive viewer link (`src/app/review.ts:45-99`). Similarly, `buildRepoIntoBrain` extracts commit histories, issue threads, and exported symbols to construct a serialized `RepoDigest` without transmitting raw source code (`src/app/brain-build.ts:1-79`, `docs/github-app.md:104-113`).

For detailed execution workflows, checkout strategies, and child process workers, see [Review and Brain Build Workers](#8.2).

### Worker Isolation and Execution Pipeline

```mermaid
graph TD
    QueueJob["WorkQueue Dispatch"] --> ChildProc["src/app/review-process.ts:reviewInChildProcess"]
    ChildProc --> Checkout["src/app/checkout.ts:checkoutPullRequest"]
    Checkout --> GraphBuild["src/graph/build.ts:buildGraph"]
    GraphBuild --> Blast["src/blast/blast.ts:blastRadiusIn"]
    Blast --> Report["src/blast/render.ts:markdownReport"]
    Report --> Comment["src/app/review.ts:upsertComment"]

    sub-graph "Sources"
    style QueueJob fill:none
    end
```
Sources: `src/app/review.ts:45-99`, `src/app/checkout.ts:64-98`, `src/app/brain-build.ts:1-79`

---

# Page: HTTP Server, Routes and Identity

# HTTP Server, Routes and Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [deploy/apprunner.sh](deploy/apprunner.sh)
- [src/app/brain-build.ts](src/app/brain-build.ts)
- [src/app/events.ts](src/app/events.ts)
- [src/app/identity.ts](src/app/identity.ts)
- [src/app/main.ts](src/app/main.ts)
- [src/app/pages.ts](src/app/pages.ts)
- [src/app/queue.ts](src/app/queue.ts)
- [src/app/server.ts](src/app/server.ts)
- [src/brain/attach.ts](src/brain/attach.ts)
- [test/app-events.test.ts](test/app-events.test.ts)
- [test/app-pages.test.ts](test/app-pages.test.ts)

</details>



This page documents the server-side infrastructure of the graft GitHub App, focusing on HTTP routing, webhook signature verification, GitHub App authentication (JWT and installation tokens), state management via the page store, and asynchronous event processing using a bounded work queue.

---

## 1. HTTP Server Initialization and Routing

The HTTP server is built directly on Node.js core primitives (`node:http`) without external web frameworks to minimize supply chain attack surface and dependency overhead [src/app/server.ts:1-7](). 

The `createApp` function initializes the server, configuring the routes, page store, installation token manager, and asynchronous work queue [src/app/server.ts:73-76](). Bootstrapping occurs in `src/app/main.ts`, where required environment variables (`GRAFT_APP_ID`, `GRAFT_APP_PRIVATE_KEY`, `GRAFT_WEBHOOK_SECRET`, `GRAFT_PUBLIC_URL`) are strictly validated; missing variables trigger a fatal exit to prevent running in a misconfigured state [src/app/main.ts:11-57]().

```mermaid
graph TD
    Client["HTTP Client / GitHub webhook"] -->|HTTP Request| Server["createServer (node:http)"]
    Server -->|IncomingMessage| Handle["handle() function"]
    
    Handle -->|GET /healthz| Health["Return JSON status & queue size"]
    Handle -->|GET /p/:id| Pages["PageStore.get() with HMAC validation"]
    Handle -->|POST /webhook| Webhook["Verify signature & parse event"]
    
    Webhook -->|Valid Payload| Queue["WorkQueue.push()"]
    Queue -->|Async Worker| ReviewProc["reviewInChildProcess()"]

    style Client fill:none,stroke:#000,stroke-width:2px
    style Server fill:none,stroke:#000,stroke-width:2px
    style Handle fill:none,stroke:#000,stroke-width:2px
    style Health fill:none,stroke:#000,stroke-width:2px
    style Pages fill:none,stroke:#000,stroke-width:2px
    style Webhook fill:none,stroke:#000,stroke-width:2px
    style Queue fill:none,stroke:#000,stroke-width:2px
    style ReviewProc fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/app/server.ts:73-149](), [src/app/main.ts:1-57]()*

The server exposes three primary HTTP endpoints:
- `GET /healthz`: Returns application health status, current work queue size, and active page store size [src/app/server.ts:119-121]().
- `GET /p/:id`: Serves rendered pull-request review pages stored in the `PageStore` after validating the signed query parameter token [src/app/server.ts:123-129]().
- `POST /webhook`: Receives GitHub webhook events, verifies HMAC signatures, validates payload JSON, and enqueues valid review jobs [src/app/server.ts:131-149]().

Sources: [src/app/server.ts:1-149](), [src/app/main.ts:1-57]()

---

## 2. Webhook HMAC Verification and Payload Guardrails

Webhooks delivered by GitHub are protected by an HMAC SHA-256 signature passed in the `x-hub-signature-256` header. The server reads the raw request body up to a strict limit (`MAX_BODY_BYTES = 2MB`) to guard against memory exhaustion attacks [src/app/server.ts:30-31, 131-133]().

Signature verification uses timing-safe comparison (`timingSafeEqual`) to prevent timing side-channel attacks during hash evaluation [src/app/server.ts:20, 134-136]():

```mermaid
graph TD
    Req["POST /webhook"] --> Read["readBody(req)"]
    Read --> SizeCheck{"Body > MAX_BODY_BYTES?"}
    SizeCheck -->|Yes| TooLarge["Return 413 Payload Too Large"]
    SizeCheck -->|No| SigVerify["verifySignature(secret, body, header)"]
    
    SigVerify -->|Invalid| Unauthorized["Return 401 Bad Signature"]
    SigVerify -->|Valid| ParseJSON["JSON.parse(body)"]
    
    ParseJSON -->|Syntax Error| BadJSON["Return 400 Bad JSON"]
    ParseJSON -->|Success| Decision["reviewJobFor(event, payload)"]
    
    Decision -->|Skip| Skip["Return 204 No Content"]
    Decision -->|Job| Enqueue["queue.push(jobKey, job) & Return 202"]

    style Req fill:none,stroke:#000,stroke-width:2px
    style Read fill:none,stroke:#000,stroke-width:2px
    style SizeCheck fill:none,stroke:#000,stroke-width:2px
    style TooLarge fill:none,stroke:#000,stroke-width:2px
    style SigVerify fill:none,stroke:#000,stroke-width:2px
    style Unauthorized fill:none,stroke:#000,stroke-width:2px
    style ParseJSON fill:none,stroke:#000,stroke-width:2px
    style BadJSON fill:none,stroke:#000,stroke-width:2px
    style Decision fill:none,stroke:#000,stroke-width:2px
    style Skip fill:none,stroke:#000,stroke-width:2px
    style Enqueue fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/app/server.ts:131-149]()*

Sources: [src/app/server.ts:30-31, 131-149]()

---

## 3. GitHub App Authentication: JWT and Installation Tokens

GitHub Apps authenticate via a two-tier mechanism:
1. **App JWT**: Signed using the App's private RSA key (`RS256`), proving identity to the GitHub API. The JWT is backdated by 60 seconds (`iat`) to account for clock skew with GitHub's servers, and expires after 9 minutes (`JWT_TTL_S = 540`) [src/app/identity.ts:37-44]().
2. **Installation Tokens**: Short-lived tokens (lasting 1 hour) obtained by trading an App JWT against a specific repository installation.

```mermaid
graph TD
    Creds["AppCredentials (appId, privateKey)"] -->|appJwt()| SignedJWT["Signed RSA-SHA256 JWT"]
    SignedJWT -->|GET /app/installations| InstFetch["Fetch Installation ID"]
    InstFetch -->|Installation ID| TokenFetch["Exchange for Installation Token"]
    TokenFetch -->|Cache| InstTokens["InstallationTokens Class"]
    InstTokens -->|Reuse Cached Token| GitHubAPI["GitHub REST API Calls"]

    style Creds fill:none,stroke:#000,stroke-width:2px
    style SignedJWT fill:none,stroke:#000,stroke-width:2px
    style InstFetch fill:none,stroke:#000,stroke-width:2px
    style TokenFetch fill:none,stroke:#000,stroke-width:2px
    style InstTokens fill:none,stroke:#000,stroke-width:2px
    style GitHubAPI fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/app/identity.ts:37-154]()*

The `InstallationTokens` manager caches tokens in memory to prevent rate-limiting and latency overhead from redundant token minting during heavy webhook bursts [src/app/server.ts:80](). Public repository reads leverage installation fallback tokens to utilize higher rate limits (5,000 requests/hour) over anonymous limits (60 requests/hour) [src/app/identity.ts:98-109]().

Sources: [src/app/identity.ts:1-175]()

---

## 4. Event Filtering and Work Queue

To prevent wasted resource expenditure on uninteresting webhooks (e.g., label changes, edits, or draft PRs), `reviewJobFor` filters incoming events and produces compact `ReviewJob` descriptors [src/app/events.ts:38-92]().

Key filtering behaviors:
- Draft pull requests are skipped unless the action is `ready_for_review` [src/app/events.ts:75]().
- Closed/merged pull requests are **not** skipped, ensuring review link permanence after merge [src/app/events.ts:49-54]().
- Fork PRs are supported (`fromFork: true`), ensuring comments land on the base repository rather than the contributor's fork [src/app/events.ts:21, 89]().

Jobs are dispatched to a `WorkQueue` keyed by `jobKey(j)` (`owner/repo#number`). If multiple pushes arrive for the same pull request while a review is queued, newer pushes overwrite older queued instances, discarding redundant intermediate runs [src/app/events.ts:94-95](), [test/app-events.test.ts:74-97](). Reviews execute in isolated child processes (`reviewInChildProcess`) to prevent long-running graph analysis from blocking the HTTP event loop [src/app/server.ts:10-17, 79]().

Sources: [src/app/events.ts:1-95](), [test/app-events.test.ts:74-122]()

---

## 5. Page Store Persistence and Security

Reviewed pull-request pages are maintained in memory and synchronized to disk (`pageDir`) to survive container restarts [src/app/server.ts:81](), [src/app/pages.ts:13-24]().

Each stored page is indexed by an sanitized ID (`PageStore.idFor`) and protected by a truncated HMAC-SHA256 signature (`token`) derived from the webhook secret [src/app/pages.ts:65-76, 103-105]():

```mermaid
graph TD
    Store["PageStore.put(owner, repo, number, html)"] --> CalcID["id = PageStore.idFor()"]
    CalcID --> CalcToken["token = HMAC-SHA256(secret, id)"]
    CalcToken --> WriteDisk["Atomic Write: write to .tmp, then renameSync()"]
    WriteDisk --> Evict["Evict expired or overflow pages (> maxPages)"]
    
    GetReq["GET /p/:id?t=token"] --> Validate["PageStore.get(id, token)"]
    Validate --> CheckToken["timingSafeEqual(token, computedToken)"]
    CheckToken -->|Valid| CheckTTL["Verify TTL against storedMs"]
    CheckTTL -->|Fresh| ServeHTML["Return HTML page (200 OK)"]

    style Store fill:none,stroke:#000,stroke-width:2px
    style CalcID fill:none,stroke:#000,stroke-width:2px
    style CalcToken fill:none,stroke:#000,stroke-width:2px
    style WriteDisk fill:none,stroke:#000,stroke-width:2px
    style Evict fill:none,stroke:#000,stroke-width:2px
    style GetReq fill:none,stroke:#000,stroke-width:2px
    style Validate fill:none,stroke:#000,stroke-width:2px
    style CheckToken fill:none,stroke:#000,stroke-width:2px
    style CheckTTL fill:none,stroke:#000,stroke-width:2px
    style ServeHTML fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/app/pages.ts:65-113, 170-171]()*

To prevent partial writes from corrupting the store, `PageStore` writes data to a temporary file before performing an atomic `renameSync` replacement [src/app/pages.ts:170-171]().

Sources: [src/app/pages.ts:1-208](), [test/app-pages.test.ts:1-163]()

---

## 6. Container Runtime & Deployment Architecture

The application is packaged via a multi-stage `Dockerfile` running on Node.js 22 slim [Dockerfile:23-43](). 

Security and deployment constraints:
- **Non-root execution**: The container runs under the unprivileged `node` user to limit blast radius when handling untrusted source code [Dockerfile:67-69]().
- **Single-instance scaling constraint**: AWS App Runner deployments enforce a strict maximum instance size (`--max-size 1`) because the `PageStore` holds state locally in-memory and on mounted disk volumes [deploy/apprunner.sh:72-84]().
- **Health probes**: The container exposes a native Docker `HEALTHCHECK` probing the `GET /healthz` endpoint every 30 seconds [Dockerfile:73-74]().

Sources: [Dockerfile:1-75](), [deploy/apprunner.sh:1-96]()

---

# Page: Review and Brain Build Workers

# Review and Brain Build Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/github-app.md](docs/github-app.md)
- [src/app/brain-build-process.ts](src/app/brain-build-process.ts)
- [src/app/brain-build-worker.ts](src/app/brain-build-worker.ts)
- [src/app/checkout.ts](src/app/checkout.ts)
- [src/app/history.ts](src/app/history.ts)
- [src/app/review-process.ts](src/app/review-process.ts)
- [src/app/review-worker.ts](src/app/review-worker.ts)
- [src/app/review.ts](src/app/review.ts)
- [src/app/sources.ts](src/app/sources.ts)
- [src/brain/connect.ts](src/brain/connect.ts)
- [src/brain/push.ts](src/brain/push.ts)
- [src/legacy-args.ts](src/legacy-args.ts)
- [test/app-brain-build-process.test.ts](test/app-brain-build-process.test.ts)
- [test/app-checkout.test.ts](test/app-checkout.test.ts)
- [test/app-review-process-probe.ts](test/app-review-process-probe.ts)
- [test/app-review-process.test.ts](test/app-review-process.test.ts)
- [test/brain-early-upload.test.ts](test/brain-early-upload.test.ts)
- [test/brain-push-agents.test.ts](test/brain-push-agents.test.ts)

</details>



## Purpose and Scope

This page details the implementation of background worker processes, secure repository checkouts, review generation, and brain-build digest construction within the GitHub App backend (`src/app/`). These subsystems operate isolated from the main HTTP server event loop to safely inspect untrusted pull request code, compute structural blast radiuses, and extract repository history and rule-bearing sources into cryptographically sound, source-free `RepoDigest` payloads.

---

## 1. Secure Checkout Pipeline

To evaluate pull requests—particularly those originating from forks where every byte is authored by external contributors—the backend enforces strict isolation rules during git operations. The checkout logic is implemented in `src/app/checkout.ts`.

The checkout protocol adheres to the following security guarantees:
- **No Execution**: Repositories are never installed, built, or executed (`npm install` or postinstall scripts are strictly prohibited).
- **Disabled Git Hooks**: `core.hooksPath` is forcefully set to `/dev/null` to prevent repository-defined hooks from executing [src/app/checkout.ts:65-78]().
- **Token Isolation**: GitHub installation tokens are passed dynamically via HTTP extra headers (`http.extraheader`) per invocation rather than written to `.git/config` or remote URLs [src/app/checkout.ts:66-74]().
- **Resource Bounds**: Git operations enforce strict timeouts (`GIT_TIMEOUT_MS = 120_000`) and shallow fetch depths (`FETCH_DEPTH = 50`) [src/app/checkout.ts:24-35]().

The worker attempts to check out GitHub's merge preview ref (`refs/pull/N/merge`). If a pull request is closed or merged, GitHub deletes the merge preview ref; the pipeline gracefully falls back to fetching `refs/pull/N/head` [src/app/checkout.ts:110-125]().

```mermaid
graph TD
    Start["ReviewJobReceived"] --> InitCheckout["checkoutPullRequest()"]
    InitCheckout --> FetchMerge["Fetch refs/pull/N/merge"]
    FetchMerge -- "Success (Open PR)" --> LandMerge["Working Tree at Merge Commit"]
    FetchMerge -- "Fail (Closed/Merged PR)" --> FetchHead["Fetch refs/pull/N/head"]
    FetchHead --> LandHead["Working Tree at Head Commit"]
    LandMerge --> BuildGraph["buildGraph(checkout.dir)"]
    LandHead --> BuildGraph

    sub5["Code Entity Mapping"]
    classDef codeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    style Start fill:#f9f
    style InitCheckout fill:#f9f
    style BuildGraph fill:#f9f
```
*Figure 1: Secure Checkout and Fallback Flow bridging operational stages to `checkoutPullRequest` and `buildGraph`.*

Sources: `src/app/checkout.ts:1-158()`, `test/app-checkout.test.ts:1-146()`

---

## 2. Review Generation and Comment Upsertion

Once the repository is checked out safely, `reviewPullRequest()` orchestrates graph construction, structural analysis, and GitHub comment publishing [src/app/review.ts:45-99]() relative to `src/app/review.ts`.

The review workflow executes the following phases:
1. **Graph Building**: Invokes `buildGraph(checkout.dir)` to parse files via tree-sitter into a sidecar graph structure [src/app/review.ts:54-58]().
2. **Blast Radius Computation**: Computes affected modules and paths via `blastRadiusIn(graph, contextDir, diff.files, diff.basis, DEPTH)` [src/app/review.ts:64]().
3. **Naming and Ownership**: Enriches areas with semantic names (`nameReport`) and attaches code owners while excluding self-authored diffs (`attachOwners`, `diffAuthors`) [src/app/review.ts:70-75]().
4. **Report Rendering**: Assembles a Markdown report tagged with `MARKER` (`<!-- graft-blast-radius -->`) to ensure subsequent pushes update the existing comment in-place instead of spamming discussions [src/app/review.ts:22-79]().
5. **Interactive Page Export**: Optionally compiles a standalone self-contained visualizer page (`exportViz`) and upserts a comment via GitHub REST APIs [src/app/review.ts:80-161]().

Sources: `src/app/review.ts:1-174()`

---

## 3. Child Process Architecture (Review and Brain Build Workers)

To protect the core server event loop from blocking CPU-bound parsers or memory-intensive git histories, heavy tasks are offloaded to dedicated child processes via Node's `child_process.fork()`.

The brain-build worker (`src/app/brain-build-worker.ts`) communicates with its parent coordinator via a message-passing IPC channel (`StartMessage`, `LogMessage`, `DoneMessage`, `FailedMessage`) [src/app/brain-build-worker.ts:14-39]().

```mermaid
graph TD
    Parent["ParentProcess"] -->|Send StartMessage| Fork["child_process.fork()"]
    Fork --> Worker["brain-build-worker.ts"]
    Worker --> ReadRepo["readRepository()"]
    ReadRepo -->|Stream Log| Parent
    ReadRepo -->|DoneMessage + RepoDigest| Parent
    ReadRepo -->|FailedMessage| Parent

    sub6["Code Entity Mapping"]
    classDef codeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    style Worker fill:#f9f
    style ReadRepo fill:#f9f
```
*Figure 2: IPC Message Flow between Parent Coordinator and `brain-build-worker.ts`.*

To prevent silent truncated pipe writes during transmission of multi-megabyte `RepoDigest` payloads, the worker utilizes an asynchronous completion callback on `process.send()` prior to invoking `process.disconnect()` [src/app/brain-build-worker.ts:44-82]().

Sources: `src/app/brain-build-worker.ts:1-83()`, `src/app/brain-build-process.ts`

---

## 4. Brain Build and Digest Construction

Brain builds mine historical context and codified rules from a repository to populate Trail's semantic memory layer. Implemented across `src/app/history.ts` and `src/app/sources.ts`, this process compiles a `RepoDigest` structure containing **no source code**—only metadata, commit messages, PR threads, symbol signatures, and explicit instruction files [src/app/history.ts:1-71](), [src/app/sources.ts:1-38]().

### Payload Components
- **Commits**: Subject lines, bodies, and touched file paths extracted via `readCommits()` (bounded to `MAX_COMMITS = 1_000`) [src/app/history.ts:19-128]().
- **Pull Request Threads**: Closed pull requests, titles, descriptions, and review comments fetched via batched pools (`mapPool` with `THREAD_FETCH_CONCURRENCY = 24`) [src/app/history.ts:130-193]().
- **Symbols**: Identifiers, kinds, signatures, and body hashes (`HistorySymbol`) used to anchor downstream rules to source entities [src/app/history.ts:35-43]().
- **Sources**: Explicit rule-bearing files (`agent_instructions`, `decision_doc`, `lint_config`, `codeowners`, `branch_protection`, etc.) read via `readAgentInstructions()` with Graf-managed blocks stripped out [src/app/sources.ts:18-107]().

Sources: `src/app/history.ts:1-438()`, `src/app/sources.ts:1-493()`, `src/brain/push.ts:1-181()`

---

# Page: Telemetry, Privacy and Operations

# Telemetry, Privacy and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/blast-cache.yml](.github/workflows/blast-cache.yml)
- [.github/workflows/blast-pages.yml](.github/workflows/blast-pages.yml)
- [.github/workflows/blast.yml](.github/workflows/blast.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [TELEMETRY.md](TELEMETRY.md)
- [src/telemetry/contract.ts](src/telemetry/contract.ts)
- [test/telemetry-contract.test.ts](test/telemetry-contract.test.ts)

</details>



This page provides an architectural overview of graft's anonymous telemetry contract, release and continuous integration infrastructure, and validation framework. 

For deep technical dives into individual operational domains, refer to the following child pages:
- [Telemetry Contract and Pipeline](#9.1) — Allowlist `EVENTS`, bucketing, identity UUIDs, queue/flush/gate/sessions, stamping the key at install time.
- [CI/CD and Security Workflows](#9.2) — `ci.yml` multi-platform native builds, `blast`/`blast-pages`/`blast-cache` split-trust design, codeql, scorecard, dependabot, Docker/App Runner deploy.
- [Testing Strategy](#9.3) — `test/` layout, `run-tests.mjs` runner, helpers, probes, language-specific graph tests, regression and node24 probes.

---

## 9.1. Telemetry Contract and Pipeline

graft collects a restricted set of anonymous usage events to measure adoption performance, command utility, and runtime stability without compromising repository privacy. The telemetry system relies on a hard allowlist enforced directly in `src/telemetry/contract.ts` [src/telemetry/contract.ts:1-32] and documented in `TELEMETRY.md` [TELEMETRY.md:1-13]. 

To preserve user privacy, no source paths, custom error strings, or repository contents ever cross the wire. Numerical metrics are strictly compressed into predefined buckets via helper functions like `filesBucket()` and `durationBucket()`, while string parameters are validated against strict closed enums [src/telemetry/contract.ts:14-19]. Execution commands never block on network operations; events are appended locally and dispatched asynchronously by a detached background process [TELEMETRY.md:15-18].

```mermaid
graph TD
  sub5["Command / Execution"] -->|track event| node1["track() src/telemetry/track.ts"]
  node1 -->|validate against allowlist| node2["EVENTS src/telemetry/contract.ts"]
  node2 -->|drop unknown keys/values| node3["queue.ts Local Storage"]
  node3 -->|detached process flush| node4["PostHog API Endpoint"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Telemetry filtering and queuing flow from runtime execution to background delivery.*

For details on allowed event schemas, bucketing algorithms, and install-time key stamping, see [Telemetry Contract and Pipeline](#9.1).

Sources: `TELEMETRY.md:1-40`, `src/telemetry/contract.ts:1-32`, `test/telemetry-contract.test.ts:1-40`

---

## 9.2. CI/CD and Security Workflows

Continuous integration, packaging, and security automation are orchestrated via GitHub Actions workflows [.github/workflows/ci.yml:1-12]. The test suite executes across multiple native operating systems to validate platform-specific path separators and tree-sitter C++ addon compilation via `node-gyp` [.github/workflows/ci.yml:13-59].

Pull request reviews incorporate a split-trust architecture for blast-radius visualization. Because fork pull requests run with restricted read-only tokens, the pipeline separates computation (`blast.yml`) from publishing and commenting (`blast-pages.yml`), utilizing shared caching layers (`blast-cache.yml`) to ensure consistency without exposing secrets to untrusted code [.github/workflows/blast-pages.yml:1-24, .github/workflows/blast.yml:1-15].

```mermaid
graph TD
  sub1["GitHub Actions Push / PR"] --> node1[".github/workflows/ci.yml"]
  sub1 --> node2[".github/workflows/blast.yml"]
  sub1 --> node3[".github/workflows/blast-pages.yml"]
  sub1 --> node4[".github/workflows/blast-cache.yml"]
  
  node1 -->|matrix os build| node5["npm test"]
  node2 -->|compute radius| node6["graft-blast Action"]
  node3 -->|publish gh-pages| node7["PR Review Comment"]
  node4 -->|restore/save cache| node8["graft/ Cache Store"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: CI/CD workflow orchestration and trust boundaries.*

For a complete breakdown of multi-platform build matrices, split-trust comment management, security scanning, and deployment pipelines, see [CI/CD and Security Workflows](#9.2).

Sources: `.github/workflows/ci.yml:1-60`, `.github/workflows/blast-pages.yml:1-45`, `.github/workflows/blast-cache.yml:1-30`, `.github/workflows/blast.yml:1-25`

---

## 9.3. Testing Strategy

The test suite validates engine correctness, schema constraints, and integration boundaries across a comprehensive layout under the `test/` directory. Automated tests leverage custom runner utilities and helper harnesses to simulate temporary repositories and verify deterministic code-graph extraction.

Specialized regression suites, such as `test/telemetry-contract.test.ts` and `test/generic-node24.test.ts`, ensure strict compliance with telemetry boundaries and compatibility across major Node.js runtimes [.github/workflows/ci.yml:60-80, test/telemetry-contract.test.ts:1-40].

```mermaid
graph TD
  sub2["Test Execution Runner"] --> node1["run-tests.mjs"]
  node1 --> node2["test/telemetry-contract.test.ts"]
  node1 --> node3["test/generic-node24.test.ts"]
  node1 --> node4["test/helpers.ts tmpRepo()"]
  
  node2 -->|assert allowlist| node5["src/telemetry/contract.ts"]
  node3 -->|exercise WASM| node6["Tree-sitter Grammars"]

  style node1 fill:none,stroke:#000,stroke-width:1px
  style node2 fill:none,stroke:#000,stroke-width:1px
  style node3 fill:none,stroke:#000,stroke-width:1px
  style node4 fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: Testing framework organization and validation probes.*

For details on test file layouts, runner mechanisms, and language-specific graph probes, see [Testing Strategy](#9.3).

Sources: `.github/workflows/ci.yml:60-80`, `test/telemetry-contract.test.ts:1-75`

---

# Page: Telemetry Contract and Pipeline

# Telemetry Contract and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [scripts/tally-audit.mjs](scripts/tally-audit.mjs)
- [src/telemetry/contract.ts](src/telemetry/contract.ts)
- [src/telemetry/flush.ts](src/telemetry/flush.ts)
- [src/telemetry/identity.ts](src/telemetry/identity.ts)
- [src/telemetry/index.ts](src/telemetry/index.ts)
- [src/telemetry/sessions.ts](src/telemetry/sessions.ts)
- [src/telemetry/track.ts](src/telemetry/track.ts)
- [test/telemetry-contract.test.ts](test/telemetry-contract.test.ts)
- [test/telemetry-install.test.ts](test/telemetry-install.test.ts)
- [test/telemetry-sessions.test.ts](test/telemetry-sessions.test.ts)

</details>



### Purpose and Scope
The telemetry subsystem in `Trail-Code` (sharing namespaces across `@trailhq/trail` and `@nanonets/graft`) collects minimal, strictly anonymous usage data to track activation, agent adoption, and operational failures without exposing source code, file paths, symbol names, or user identities [TELEMETRY.md:1-24](), [src/telemetry/contract.ts:1-22](). 

This page details the underlying implementation: the compile-time/runtime hard allowlist contract, cryptographic identity generation (`installId` and `repoId`), the bucketing pipeline for raw metrics, asynchronous queueing/background flushing, and session telemetry rollups.

Sources: [TELEMETRY.md:1-24](), [src/telemetry/contract.ts:1-22]()

---

### 1. The Telemetry Contract and Hard Allowlist
Telemetry is governed by a strict allowlist defined in `src/telemetry/contract.ts` and mirrored in documentation [TELEMETRY.md:8-13](), [src/telemetry/contract.ts:1-13](). Any event name or property key absent from `EVENTS` is dropped outright before hitting the queue or network [src/telemetry/contract.ts:1-13](), [src/telemetry/track.ts:95-107]().

```mermaid
graph TD
  A["CallSite"] -->|"track(event, props)"| B["track(src/telemetry/track.ts)"]
  B --> C{"telemetryOn() gated?"}
  C -- "No" --> D["Return null (Drop)"]
  C -- "Yes" --> E{"Object.hasOwn(EVENTS, event)"}
  E -- "No" --> D
  E -- "Yes" --> F["commonProps(ctx)"]
  F --> G["Iterate props"]
  G --> H{"EVENTS[event].has(k) && typeof v === 'string'"}
  H -- "No" --> I["Drop property"]
  H -- "Yes" --> J["Stamp property"]
  I --> K["enqueue(queued)"]
  J --> K
  K --> L["Return QueuedEvent"]

  subGraph "Code Entity Space"
  B
  C
  E
  F
  K
  end
```
**Figure 1:** Event Processing and Allowlist Enforcement Pipeline.

The `EVENTS` constant maps string event identifiers to read-only sets of permissible property keys [src/telemetry/contract.ts:32-106](). Common metadata properties (`app_version`, `os`, `arch`, `node_major`, `ci`, `agent_host`, `cli_name`, and `repo_id`) are stamped centrally via `commonProps()` and omitted from individual event property sets [src/telemetry/contract.ts:28-31](), [src/telemetry/track.ts:65-82]().

To defend against prototype pollution and unauthenticated input injection, event existence is verified via `Object.hasOwn(EVENTS, event)` rather than direct property lookup [src/telemetry/track.ts:97-101]().

Sources: [TELEMETRY.md:8-13](), [src/telemetry/contract.ts:1-106](), [src/telemetry/track.ts:65-120]()

---

### 2. Identity Generation and Privacy Enforcements
Identities are purposefully decoupled from user accounts, machine serial numbers, and git remote tracking URLs [src/telemetry/identity.ts:2-21]().

* **Install ID (`installId`)**: Generated as a random UUID via `randomUUID()` and persisted in `~/.graft/telemetry.json` alongside the update-check cache [src/telemetry/identity.ts:4-6](), [src/telemetry/identity.ts:67-81](). It counts distinct machines/users rather than raw command executions [src/telemetry/identity.ts:6-7]().
* **Repo ID (`repoId`)**: Generated as a random UUID and stored per repository inside `graft/.cache/telemetry-repo-id.json` [src/telemetry/identity.ts:8-10](), [src/telemetry/identity.ts:92-99](). Storing the ID in `graft/.cache/` prevents modification of user-committed files like `.gitignore` or `.graft/config.json` during read-only queries such as `graft ask` [src/telemetry/identity.ts:84-91]().

```mermaid
graph TD
  A["CLI Command Execution"] --> B["installId()"]
  B --> C{"Read ~/.graft/telemetry.json"}
  C -- "Exists" --> D["Return existing ID"]
  C -- "Missing" --> E["randomUUID()"]
  E --> F["writeJsonAtomic()"]
  F --> G["Return new install ID"]

  H["Repo Context"] --> I["repoId(repo)"]
  I --> J{"Read graft/.cache/telemetry-repo-id.json"}
  J -- "Exists" --> K["Return repo ID"]
  J -- "Missing" --> L["randomUUID()"]
  L --> M["writeJsonAtomic()"]
  M --> N["Return new repo ID"]

  subGraph "Code Entity Space"
  B
  C
  E
  F
  I
  J
  L
  M
  end
```
**Figure 2:** Identity Retrieval and Fallback Lifecycle.

Both identity functions implement fail-soft logic: if the target directory or state file is unwritable (such as inside a read-only container or a locked-down CI image), they generate an ephemeral in-memory UUID rather than throwing an exception [src/telemetry/identity.ts:17-20](), [src/telemetry/identity.ts:75-80](), [src/telemetry/identity.ts:96-98]().

Sources: [src/telemetry/identity.ts:1-99]()

---

### 3. Bucketing and Closed-Set Enforcements
To prevent telemetry payloads from accidentally fingerprinting private source repos via granular metrics or exception messages, two structural constraints are enforced in code:

1. **Every numeric value crosses as a bucket label**: Raw counts are transformed through deterministic mapping functions before assignment [TELEMETRY.md:67-69](), [src/telemetry/contract.ts:14-16]().
   * `filesBucket(n)` maps repository sizes to ranges like `'0'`, `'1-49'`, `'50-199'`, `'200-999'`, `'1000-4999'`, and `'5000+'` [test/telemetry-contract.test.ts:95-103]().
   * `durationBucket(ms)` collapses wall-clock durations into labels like `'<1s'`, `'1-5s'`, `'5-30s'`, and `'10m+'` [test/telemetry-contract.test.ts:105-110]().
   * `countBucket(n)` and `savedTokensBucket(n)` map turn counts and token volume [test/telemetry-contract.test.ts:112-121]().
2. **Every string property is a member of a fixed set**: Error messages are mapped to classification enums (e.g., `errorCode(err)` mapping errors to `E_PARSE`, `E_PERMISSION`, `E_RATE_LIMIT`, or `E_UNKNOWN`) rather than transmitting raw stack traces or absolute file paths [TELEMETRY.md:70-74](), [src/telemetry/contract.ts:17-18](), [test/telemetry-contract.test.ts:131-137]().

Sources: [TELEMETRY.md:67-74](), [src/telemetry/contract.ts:14-18](), [test/telemetry-contract.test.ts:95-137]()

---

### 4. Queueing, Gating, and Background Flushing
Commands never wait on telemetry network requests [TELEMETRY.md:15-18](). Events are appended to a local queue file via `enqueue()` [src/telemetry/track.ts:109-116](). 

Background flushing is orchestrated by `maybeFlushInBackground()` inside `src/telemetry/flush.ts`:
* It validates that telemetry gates are open (`telemetryOn()`), that the queue contains data, and that `FLUSH_TTL_MS` (24 hours) has elapsed since the last attempt [src/telemetry/flush.ts:37-41]().
* It updates the `flushedAt` timestamp *before* spawning to prevent retry storms if the background child fails [src/telemetry/flush.ts:42]() coordinate.
* It spawns a detached background child running `graft _telemetry-flush` with `stdio: 'ignore'`, calling `child.unref()` so the parent CLI process exits immediately [src/telemetry/flush.ts:43-48]().

The npm postinstall script (`scripts/postinstall.mjs`) records the initial `install` event and triggers an immediate background flush without blocking package installation [scripts/postinstall.mjs:32-48]().

Sources: [TELEMETRY.md:15-23](), [src/telemetry/flush.ts:1-76](), [scripts/postinstall.mjs:32-48]()

---

### 5. Agent Session Summaries and Telemetry Probes
Session-level usage metrics answer whether coding agents prefer local graph engines (`graft`) over lexical fallbacks (`grep`) [src/telemetry/sessions.ts:1-10]().

* **Idle Sweep (`flushClosedSessions`)**: Scans session state files in `graft/.cache/session/` and rollups sessions untouched for longer than `SESSION_IDLE_MS` (2 hours) into a `session_summary` event [src/telemetry/sessions.ts:11-14](), [src/telemetry/sessions.ts:31-32](), [src/telemetry/sessions.ts:89-107]().
* **Force-Close (`summarizeSession`)**: Directly summarizes conversations upon explicit agent host end signals (such as Cursor's `sessionEnd` hook) [src/telemetry/sessions.ts:15-18](), [src/telemetry/sessions.ts:48-82]().

The resulting `session_summary` payload includes bucketed metrics for graft reads, source reads, saved tokens, and agent turn counts without exposing query strings or code paths [src/telemetry/sessions.ts:62-76](), [test/telemetry-sessions.test.ts:132-135]().

Sources: [src/telemetry/sessions.ts:1-112](), [test/telemetry-sessions.test.ts:1-135]()

---

# Page: CI/CD and Security Workflows

# CI/CD and Security Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/blast-cache.yml](.github/workflows/blast-cache.yml)
- [.github/workflows/blast-pages.yml](.github/workflows/blast-pages.yml)
- [.github/workflows/blast.yml](.github/workflows/blast.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)
- [deploy/apprunner.sh](deploy/apprunner.sh)
- [src/app/pages.ts](src/app/pages.ts)
- [src/app/queue.ts](src/app/queue.ts)
- [src/telemetry/gate.ts](src/telemetry/gate.ts)
- [test/app-pages.test.ts](test/app-pages.test.ts)

</details>



## Purpose and Scope

This page documents the continuous integration, continuous deployment (CI/CD), supply chain security hardening, and operational containerization workflows implemented for Trail-Code (`graft`). It covers multi-platform native addon builds, the split-trust design for pull request blast radius generation, automated security scanning via CodeQL and OSSF Scorecard, multi-stage Docker containerization, and zero-downtime deployments to AWS App Runner backed by persistent disk storage.

---

## 1. Multi-Platform CI and Native Addon Build Strategy (`ci.yml`)

The primary CI workflow (`.github/workflows/ci.yml`) validates commits across operating systems to ensure path normalization and native bindings function correctly [.github/workflows/ci.yml:1-60]().

### Matrix Strategy and Native Compilation
The test job uses a matrix strategy targeting `ubuntu-latest` and `windows-latest` [.github/workflows/ci.yml:22-26](). Windows is critical for coverage because Trail-Code stores repo-relative paths and parses them using forward slashes (`/`) manually [.github/workflows/ci.yml:15-16](). 

Tree-sitter grammars are compiled as native C++ Node addons using `node-gyp-build` [.github/workflows/ci.yml:39-42](). To handle changing toolchains on Windows runners (such as Visual Studio 18 / toolset v145 on `windows-latest`), `package.json` pins `node-gyp` to version `12.x` [.github/workflows/ci.yml:44-53](). This ensures that the local development dependency overrides npm's bundled `node-gyp`, providing correct MSBuild mappings for Node 20 runtimes [.github/workflows/ci.yml:41-53]().

Additionally, a dedicated regression job (`node24-wasm`) runs on Node 24 to verify breadth-tier WASM grammar execution [.github/workflows/ci.yml:60-79]().

```mermaid
graph TD
    subgraph "CI Matrix Execution"
        A["push / pull_request"] --> B["test (ubuntu-latest)"]
        A --> C["test (windows-latest)"]
        A --> D["node24-wasm"]
    end

    subgraph "Code & Build Entities"
        B --> E["npm ci [.github/workflows/ci.yml:55]()"]
        C --> F["node-gyp-build C++ Addons [.github/workflows/ci.yml:39]()"]
        F --> G["node-gyp v12.x Toolchain [.github/workflows/ci.yml:50]()"]
        D --> H["test/generic-node24.test.ts [.github/workflows/ci.yml:79]()"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```

Sources: [.github/workflows/ci.yml:1-79]()

---

## 2. Split-Trust Blast Radius Architecture (`blast.yml`, `blast-pages.yml`, `blast-cache.yml`)

Trail-Code uses a multi-workflow split-trust architecture to safely calculate and publish PR blast radius graphs and review comments, mitigating security risks associated with fork pull requests [.github/workflows/blast-pages.yml:3-23]().

### The Fork PR Trust Hazard
When a pull_request originates from an external fork, workflow jobs run with read-only tokens and cannot write comments or push to protected branches [.github/workflows/blast-pages.yml:15-18](). Conversely, using `pull_request_target` grants access to base repository secrets and write permissions, but introduces an attack vector where malicious code from the PR could be executed [.github/workflows/blast-pages.yml:6-9]().

To resolve this, the system is segmented into three distinct workflows:
1. **`blast.yml`**: Runs on standard `pull_request` triggers using the PR's own build to verify that the code compiles and generates a step summary, with commenting disabled (`comment: "false"`) [.github/workflows/blast.yml:13-48]().
2. **`blast-pages.yml`**: Uses `pull_request_target` with a strict isolation protocol:
   - Checks out the **base** commit to build the CLI tooling [.github/workflows/blast-pages.yml:74-87]().
   - Checks out the **PR branch** strictly as inert data (no `npm ci`, no postinstall scripts executed) [.github/workflows/blast-pages.yml:88-102]().
   - Parses code via tree-sitter (which executes zero PR scripts) [.github/workflows/blast-pages.yml:11-13]().
   - Publishes the interactive viewer page and posts the comment via GitHub API [.github/workflows/blast-pages.yml:46-52]().
3. **`blast-cache.yml`**: Runs on pushes to `main` (and manual dispatches) to prime the graph and LLM-generated area-name cache, saving it via `actions/cache` so PR runs can reuse cluster labels [.github/workflows/blast-cache.yml:1-63]().

```mermaid
graph TD
    subgraph "Workflow Triggers"
        A["pull_request (fork safe)"] --> B["blast.yml"]
        C["pull_request_target"] --> D["blast-pages.yml"]
        E["push to main / dispatch"] --> F["blast-cache.yml"]
    end

    subgraph "Execution & Data Flow"
        B --> G["Compile PR Build [.github/workflows/blast.yml:41]()"]
        D --> H["Build CLI from Base Ref [.github/workflows/blast-pages.yml:84]()"]
        D --> I["Checkout PR as Data Only [.github/workflows/blast-pages.yml:95]()"]
        D --> J["Restore Cache graft-${{ base_sha }} [.github/workflows/blast-pages.yml:107]()"]
        F --> K["Generate Graph & Area Names [.github/workflows/blast-cache.yml:44]()"]
        F --> L["Save Cache graft-${{ github.sha }} [.github/workflows/blast-cache.yml:60]()"]
    end

    subgraph "Application Entity Space"
        D --> M["src/app/pages.ts (PageStore)"]
        M --> N["Publish HTML Artifact & Comment"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,strke:#000,stroke-width:2px
```

Sources: [.github/workflows/blast.yml:1-54](), [.github/workflows/blast-pages.yml:1-145](), [.github/workflows/blast-cache.yml:1-63]()

---

## 3. Security Scanning and Supply Chain Hardening (`codeql.yml`, `scorecard.yml`)

Repository security posture is continuously audited through automated GitHub Actions workflows:

- **CodeQL Analysis (`codeql.yml`)**: Automatically initializes the CodeQL analyzer for JavaScript/TypeScript on pushes, pull requests, and weekly schedules [.github/workflows/codeql.yml:1-10](). It scans for data flow vulnerabilities and insecure coding patterns using `github/codeql-action` [.github/workflows/codeql.yml:28-34]().
- **OSSF Scorecard (`scorecard.yml`)**: Runs weekly and on default-branch pushes to evaluate supply chain security metrics [.github/workflows/scorecard.yml:1-8](). It generates a SARIF report (`results.sarif`) and uploads it to GitHub Security Scanning [.github/workflows/scorecard.yml:26-43]().
- **Dependabot (`dependabot.yml`)**: Automatically monitors npm dependencies and GitHub Actions workflows for vulnerabilities and update cadence.

Sources: [.github/workflows/codeql.yml:1-34](), [.github/workflows/scorecard.yml:1-43]()

---

## 4. Containerization and App Runner Deployment (`Dockerfile`, `deploy/apprunner.sh`)

Trail-Code provides a production-ready container definition (`Dockerfile`) and an automated deployment script (`deploy/apprunner.sh`) targeting AWS App Runner.

### Multi-Stage Docker Build Optimization
To maintain a lean runtime image while successfully compiling native tree-sitter C++ addons, the `Dockerfile` uses a two-stage build pattern:
1. **Build Stage (`FROM node:22-bookworm-slim AS build`)**: Installs Python, `make`, and `g++` toolchains [.github/workflows/ci.yml:23-31](). It strips project-level prepare scripts temporarily to preserve cached dependency node-gyp builds, then copies sources and executes `npm run prepare` [.Dockerfile:36-38]().
2. **Runtime Stage (`FROM node:22-bookworm-slim`)**: Installs lightweight runtime dependencies (`git`, `ca-certificates`) [.Dockerfile:43-48](). It copies `node_modules` and compiled JavaScript from the build stage, runs `npm prune --omit=dev --ignore-scripts` to eliminate test dependencies, and switches to a non-root `node` user [.Dockerfile:51-69]().

```mermaid
graph TD
    subgraph "Docker Build Stages"
        A["node:22-bookworm-slim (build)"] --> B["Install python3, make, g++ [.Dockerfile:29]()"]
        B --> C["npm ci (Dependencies & Native Addons) [.Dockerfile:36]()"]
        C --> D["Copy Sources & npm run prepare [.Dockerfile:37]()"]
        
        E["node:22-bookworm-slim (runtime)"] --> F["Install git & ca-certificates [.Dockerfile:46]()"]
        D -->|Copy dist/ & node_modules/| E
        F --> G["npm prune --omit=dev --ignore-scripts [.Dockerfile:57]()"]
        G --> H["USER node [.Dockerfile:69]()"]
        H --> I["HEALTHCHECK /healthz [.Dockerfile:73]()"]
        I --> J["CMD node dist/app/main.js [.Dockerfile:75]()"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

### AWS App Runner Deployment (`deploy/apprunner.sh`)
The deployment script pushes the container image to Amazon ECR and updates or creates an AWS App Runner service [deploy/apprunner.sh:17-89](). 
- **Single-Instance Constraint**: App Runner is configured with `--max-size 1` and `--min-size 1` [deploy/apprunner.sh:82](). This is load-bearing: viewer pages are held in the process memory via `PageStore` backed by local disk; multi-instance horizontal scaling without externalizing the state store (e.g., Redis or S3) would result in 404 errors for links routed to different containers [deploy/apprunner.sh:72-74]().
- **Secrets Management**: Runtime environment secrets are securely injected from AWS Secrets Manager (App ID, webhook secrets, and App private keys) [deploy/apprunner.sh:20-30]().

Sources: [Dockerfile:1-75](), [deploy/apprunner.sh:1-96]()

---

## 5. Persistent Page Store and Restart Resilience (`src/app/pages.ts`, `test/app-pages.test.ts`)

Reviewed pull request HTML pages are managed by the `PageStore` class (`src/app/pages.ts`), ensuring that ephemeral container restarts do not break links posted in GitHub pull request comments [src/app/pages.ts:1-24]().

### Key Mechanisms
- **HMAC Signatures**: Each stored page is assigned an identifier derived from the repository owner, repo name, and PR number [src/app/pages.ts:65-76](). Access control is enforced via a cryptographic HMAC SHA-256 signature (`sign`) verified in constant time using `timingSafeEqual` [src/app/pages.ts:103-113]().
- **Filesystem Hydration and Eviction**: When a `PageStore` is instantiated with a directory (`dir`), it hydrates existing `.json` page records from disk, sorts them by timestamp, and purges expired entries exceeding `ttlMs` or capacity limits (`maxPages`) [src/app/pages.ts:116-156](). Writes use atomic temporary files renamed into place to prevent partial reads [src/app/pages.ts:170-208]().
- **Test Coverage**: Comprehensive unit tests in `test/app-pages.test.ts` verify restart persistence, TTL expiration during downtime, max-page bounding, and graceful fallback to in-memory storage if disk mounts are unreadable [test/app-pages.test.ts:29-163]().

Sources: [src/app/pages.ts:1-208](), [test/app-pages.test.ts:1-163]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-tests.mjs](scripts/run-tests.mjs)
- [test/context-checkpoint.test.ts](test/context-checkpoint.test.ts)
- [test/generic-node24-probe.ts](test/generic-node24-probe.ts)
- [test/generic-node24.test.ts](test/generic-node24.test.ts)
- [test/graph-go.test.ts](test/graph-go.test.ts)
- [test/graph-python.test.ts](test/graph-python.test.ts)
- [test/graph-references.test.ts](test/graph-references.test.ts)
- [test/reference-scale-probe.ts](test/reference-scale-probe.ts)

</details>



## Purpose and Scope
This page details the testing infrastructure and verification methodology for Trail-Code (`graft`). The test suite comprises 153 files located in the `test/` directory, covering Tier-1 deterministic extraction across multiple language grammars, edge resolution semantics, regression guards (such as reference vs. call classification and garbage-collection race conditions), incremental context caching, and Node 24 runtime compatibility. Execution is managed via a custom cross-platform test runner script (`scripts/run-tests.mjs`).

Sources: [`scripts/run-tests.mjs:1-61`]()

---

## 1. Test Suite Layout and Architecture
The testing architecture divides validation into unit tests, integration probes, and language-specific graph fixture suites. The test layout under the `test/` directory categorizes validations as follows:
- **Language Graph Tests**: Validating AST extraction, scope discovery, and edge resolution for Go (`[test/graph-go.test.ts:1-184]()`), Python (`[test/graph-python.test.ts:1-190]()`), and other supported languages.
- **Semantic Regression Tests**: Ensuring strict adherence to identifier usage semantics, such as distinguishing direct `calls` from value `references` (`[test/graph-references.test.ts:1-170]()`).
- **Resumability and Checkpointing**: Verifying mid-run persistence for token caching and context building (`[test/context-checkpoint.test.ts:1-96]()`).
- **Environment & Runtime Probes**: Guarding against V8 regressions and memory constraints on modern Node versions (`[test/generic-node24.test.ts:1-22]()`).

```mermaid
graph TD
    sub5["scripts/run-tests.mjs"] --> nodeTest["Node.js Test Runner"]
    nodeTest --> goTest["test/graph-go.test.ts"]
    nodeTest --> pyTest["test/graph-python.test.ts"]
    nodeTest --> refTest["test/graph-references.test.ts"]
    nodeTest --> ctxTest["test/context-checkpoint.test.ts"]
    nodeTest --> n24Test["test/generic-node24.test.ts"]
    
    goTest --> buildGraphGo["buildGraph(dir)"]
    pyTest --> buildGraphPy["buildGraph(dir)"]
    refTest --> callersOf["callersOf(graph, target)"]
    ctxTest --> buildContext["buildContext(dir)"]
    n24Test --> warmGen["warmGenericGrammars()"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for test execution orchestration.*

Sources: [`scripts/run-tests.mjs:1-61`](), [`test/graph-go.test.ts:1-65`](), [`test/graph-python.test.ts:1-111`](), [`test/graph-references.test.ts:1-20`]()

---

## 2. Cross-Platform Test Runner (`run-tests.mjs`)
The test runner script (`[scripts/run-tests.mjs:1-61]`) bypasses shell glob expansion limitations. On Windows, environments running via `cmd.exe` or PowerShell fail to expand `test/*.test.ts` globs correctly when passed to Node's built-in test runner. 

### Key Responsibilities of `run-tests.mjs`:
1. **File Enumeration**: Synchronously reads the `test/` directory, filters for `.test.ts` suffixes, and alphabetically sorts paths to ensure consistent reporting order across platforms (`[scripts/run-tests.mjs:23-26]()`).
2. **Git Environment Isolation**: Many tests initialize scratch repositories and execute `git commit` commands to verify incremental ingest and submodule behavior. To prevent developer global configurations (such as GPG or x509 OIDC signing prompts) from blocking CI or local runs, the runner injects `GIT_CONFIG_COUNT` and associated keys to force `commit.gpgsign` and `tag.gpgsign` to `false` (`[scripts/run-tests.mjs:33-44]()`).
3. **Session State Suppression**: Sets `GRAFT_NO_TRAIL_SWITCH: "1"` to prevent scratch test repositories from inadvertently migrating state when a local `trail` command is detected (`[scripts/run-tests.mjs:46-53]()`).

Sources: [`scripts/run-tests.mjs:1-61`]()

---

## 3. Language-Specific Graph Tests
Language extraction suites build temporary modules in isolated directories, execute the Tier-1 extraction pipeline via `buildGraph()`, and assert that emitted nodes and edges conform to language specifications.

### Go Extraction (`graph-go.test.ts`)
Validates that functions, methods, structs, interfaces, and type aliases are correctly identified and categorized. It asserts that:
- Exported functions are detected via leading uppercase convention (`[test/graph-go.test.ts:76-80]()`).
- Receiver-qualified methods are linked correctly (`[test/graph-go.test.ts:83-88]()`).
- Intra-module imports resolve internally while standard library imports remain external package strings (`[test/graph-go.test.ts:118-128]()`).
- Subdirectory modules and persisted `--include-dir` overrides are respected (`[test/graph-go.test.ts:134-184]()`).

### Python Constructor Resolution (`graph-python.test.ts`)
Python constructor calls (e.g., `Widget()`) share syntax with plain function calls. The extraction suite verifies that:
- Constructor calls resolve to class nodes when function matches are absent (`[test/graph-python.test.ts:113-138]()`).
- Free functions take precedence over same-named classes to prevent incorrect fallback binding (`[test/graph-python.test.ts:154-172]()`).
- Ambiguous class declarations across unimported files result in safe omission rather than incorrect guessing (`[test/graph-python.test.ts:174-190]()`).

Sources: [`test/graph-go.test.ts:67-184`](), [`test/graph-python.test.ts:113-190`]()

---

## 4. Regression Tests and Scale Probes
Regression testing guards against subtle AST resolution errors and memory-management interactions with `node-tree-sitter`.

### Reference vs. Call Classification (`graph-references.test.ts`)
Issue #34 established that imported functions passed as values must be recorded as weaker `references` edges rather than direct `calls`. Issue #116 identified a garbage-collection race condition where `node-tree-sitter` rematerialized `SyntaxNode` wrappers after GC, invalidating `===` identity checks.

```mermaid
graph TD
    subgraph "Test Space"
        tRef["test/graph-references.test.ts"]
    end
    subgraph "Process Isolation"
        spawn["spawnSync(execPath, [--max-semi-space-size=1, --import, tsx, reference-scale-probe.ts])"]
    end
    subgraph "V8 Engine"
        scavenge["V8 Scavenge / GC Pressure"]
    end
    subgraph "Code Entity Space"
        build["buildGraph(root, { reuse: false })"]
        read["readGraph(wiringPath())"]
        edges["edges.filter(target === src/dep.ts#target)"]
    end

    tRef --> spawn
    spawn --> scavenge
    scavenge --> build
    build --> read
    read --> edges

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Garbage collection pressure isolation and edge verification pipeline for issue #116.*

To make this deterministic, the test suite executes an isolated child process (`[test/reference-scale-probe.ts:1-28]()`) under strict V8 young-generation constraints (`--max-semi-space-size=1`) (`[test/graph-references.test.ts:143-146]()`). This forces frequent scavenges, keeping the tree-sitter cache cold and ensuring deterministic evaluation of `calls` vs. `references` edges at scale (`[test/graph-references.test.ts:94-170]`).

Sources: [`test/graph-references.test.ts:1-170`](), [`test/reference-scale-probe.ts:1-29`]()

---

## 5. Context Checkpointing and Node 24 V8 Probes
Resumability and runtime safety are explicitly tested to support long-running or resource-intensive operations.

### Context Checkpointing (`context-checkpoint.test.ts`)
Verifies that phase-1 summary caches flush to disk incrementally during execution (`[test/context-checkpoint.test.ts:35-65]()`). By overriding `GRAFT_SUMMARY_CHECKPOINT_MS`, tests ensure that interrupted builds can resume without reprocessing previously summarized files ($0 cost for unchanged files) (`[test/context-checkpoint.test.ts:67-96]()`).

### Node 24 Turboshaft Probes (`generic-node24.test.ts` & `generic-node24-probe.ts`)
Guards against V8 Turboshaft regressions in Node 24 by exercising all breadth grammars over intensive iterations without triggering V8 Zone OOM errors (`[test/generic-node24.test.ts:7-22]()`, `[test/generic-node24-probe.ts:1-11]()`).

Sources: [`test/context-checkpoint.test.ts:35-97`](), [`test/generic-node24-probe.ts:1-11`](), [`test/generic-node24.test.ts:7-22`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.md](CREDITS.md)
- [README.md](README.md)
- [TELEMETRY.md](TELEMETRY.md)
- [src/ask/ask.ts](src/ask/ask.ts)
- [src/ask/fuse.ts](src/ask/fuse.ts)
- [src/brain/link.ts](src/brain/link.ts)
- [src/brain/signup.ts](src/brain/signup.ts)
- [src/cli.ts](src/cli.ts)
- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [src/telemetry/contract.ts](src/telemetry/contract.ts)
- [src/util/paths.ts](src/util/paths.ts)
- [test/ask-fusion.test.ts](test/ask-fusion.test.ts)
- [test/ask-scope-comparability.test.ts](test/ask-scope-comparability.test.ts)
- [test/ask.test.ts](test/ask.test.ts)
- [test/brain-signup.test.ts](test/brain-signup.test.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)
- [test/paths.test.ts](test/paths.test.ts)
- [test/telemetry-contract.test.ts](test/telemetry-contract.test.ts)

</details>



## Purpose and Scope
This page defines the core codebase-specific terminology, architectural abstractions, data structures, and pipeline concepts used across Trail-Code (`graft` / `trail`). Each entry includes its functional role, implementation mechanics, and exact code pointers for technical reference.

---

## Core Engine and Architecture Terms

### Wiring Graph
The deterministic code map representing the repository structure, composed of versioned nodes (`NodeV1`) and resolved edges (`EdgeV1`). It is compiled entirely locally via static analysis without network calls or LLMs, stored as serialized sidecars (`graft/.graph/wiring.json`).
- **Implementation:** `[src/graph/build.ts:1-120]()`, `[src/graph/types.ts:1-80]()`
- **Sources:** `[src/graph/build.ts:1-120]()`, `[src/graph/types.ts:1-80]()`

### Tier-1 Extraction
The dependency-free, static AST extraction pipeline using Tree-Sitter grammars and local binding analyzers to produce syntax nodes and raw edge intents.
- **Implementation:** `[src/graph/extract.ts:1-50]`, `[src/graph/bindings.ts:1-60]()`
- **Sources:** `[src/graph/extract.ts:1-50]`, `[src/graph/bindings.ts:1-60]()`

### Tier-2 Enrichment
The optional, LLM-driven semantic augmentation layer that runs after Tier-1 extraction. It synthesizes natural language summaries, extracts crux summaries, and integrates Language Server Protocol (LSP) diagnostics.
- **Sources:** `[src/ai/providers.ts:1-40]()`, `[src/graph/lsp/index.ts:1-30]()`

### Breadth, Depth, and Container Tiers
The three-tiered file ingestion strategy:
- **Depth Tier:** Hand-written Tree-Sitter extractors providing full structural parsing for primary languages (`[src/graph/extract.ts:40-70]()`).
- **Breadth Tier:** WASM-backed grammars with `tags.scm` queries for secondary languages.
- **Container Tier:** Directory and file boundary aggregators (`[src/ingest/fs.ts:1-45]()`).
- **Sources:** `[src/graph/extract.ts:40-70]()`, `[src/ingest/fs.ts:1-45]()`

### Fingerprint
A content hash (typically SHA-256 slice or body hash) computed over a file or symbol body (`NodeV1.fingerprint`), used to detect staleness and anchor team rules to specific code states.
- **Implementation:** `[src/util/id.js:1-30]()`, `[src/brain/link.ts:40-48]()`
- **Sources:** `[src/util/id.js:1-30]()`, `[src/brain/link.ts:40-48]()`

---

## Retrieval and Ask Engine

### Context Pack
A lean, ranked markdown output generated by the `ask` engine containing exact file pointers, sliced source snippets, structural neighbors, and team rules, formatted for direct agent injection.
- **Implementation:** `[src/ask/ask.ts:1-45]`, `[src/ask/file-rank.ts:1-30]()`
- **Sources:** `[src/ask/ask.ts:1-45]`, `[src/ask/file-rank.ts:1-30]()`

### Crux
A compact summary or vital excerpt stored on a symbol node (`NodeV1.crux`) that encapsulates its behavior without requiring the agent to read the full function body.
- **Implementation:** `[test/ask.test.ts:126-134]()`, `[src/graph/types.ts:45-60]()`
- **Sources:** `[test/ask.test.ts:126-134]()`, `[src/graph/types.ts:45-60]()`

### Blast Radius
The computed set of upstream callers, downstream callees, and impacted files reachable from a modified symbol or file during graph traversal.
- **Implementation:** `[src/graph/traverse.ts:1-50]`, `[src/cli.ts:110-135]()`
- **Sources:** `[src/graph/traverse.ts:1-50]`, `[src/cli.ts:110-135]()`

### Scope
A sub-project path prefix within a monorepo or multi-repo workspace that isolates graph builds, scoping rules, and cross-project fusion.
- **Implementation:** `[src/graph/scopes.ts:1-50]`, `[src/ask/fuse.ts:1-30]()`
- **Sources:** `[src/graph/scopes.ts:1-50]`, `[src/ask/fuse.ts:1-30]()`

---

## Diagram: Natural Language Space to Code Entity Space (Query & Retrieval)

The following diagram bridges natural language query concepts to concrete modules and functions in the codebase.

```mermaid
graph TD
    Query[""Plain-Words User Query""] --> AskRoute[""src/ask/ask.ts: ask()""]
    
    subgraph "Retrieval Engine"
        AskRoute --> Intent[""Structural Intent Detection""]
        AskRoute --> Lexical[""BM25 / IDF Lexical Rank""]
        Intent --> Traverse[""src/graph/traverse.ts: resolveSymbol()""]
        Lexical --> FileRank[""src/ask/file-rank.ts: rankFilesBounded()""]
    end

    Traverse --> ContextPack[""Formatted Context Pack / AskHit""]
    FileRank --> ContextPack

    style Query fill:#fff,stroke:#333,stroke-width:2px
    style AskRoute fill:#fff,stroke:#333,stroke-width:2px
    style ContextPack fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** `[src/ask/ask.ts:1-50]()`, `[src/graph/traverse.ts:1-35]()`, `[src/ask/file-rank.ts:1-40]()`

---

## Cloud, Brains, and Trail Workflow

### Brain
A Trail cloud repository memory layer containing mined rules, architectural decisions, and team learnings associated with a specific repository via a secure token.
- **Implementation:** `[src/brain/link.ts:35-70]()`, `[src/cli.ts:25-45]()`
- **Sources:** `[src/brain/link.ts:35-70]()`, `[src/cli.ts:25-45]()`

### Trail
The persistent session-learning and synchronization layer that manages `.trail/` learnings, coordinates background git-fact checks, and synchronizes team rules across branches.
- **Implementation:** `[src/notes/repo-trail.ts:1-35]()`, `[src/notes/notes.ts:1-40]()`
- **Sources:** `[src/notes/repo-trail.ts:1-35]()`, `[src/notes/notes.ts:1-40]()`

### Handoff
The local loopback authentication and bootstrap protocol where a terminal command spins up a temporary HTTP listener (`127.0.0.1`), sends the user's browser to Trail Cloud for sign-up, and securely captures the returned brain identifier and read token.
- **Implementation:** `[src/brain/signup.ts:85-155]()`, `[test/brain-signup.test.ts:26-36]()`
- **Sources:** `[src/brain/signup.ts:85-155]()`, `[test/brain-signup.test.ts:26-36]()`

---

## Diagram: Natural Language Space to Code Entity Space (Authentication Handoff)

The following diagram bridges the developer signup workflow to the local callback implementation.

```mermaid
graph TD
    CLICommand[""graft trail push""] --> StartHandoff[""src/brain/signup.ts: startHandoff()""]
    StartHandoff --> OpenBrowser[""Open Browser to app.trailhq.com""]
    OpenBrowser --> UserAuth[""User Auth & Brain Creation""]
    UserAuth --> Loopback[""HTTP GET /graft/callback?state=...&brain=...&token=...""]
    
    subgraph "Local Terminal Process"
        Loopback --> Server[""src/brain/signup.ts: createServer()""]
        Server --> StateCheck[""src/brain/signup.ts: sameState()""]
        StateCheck --> WriteLink[""src/brain/link.ts: writeLink()""]
    end

    style CLICommand fill:#fff,stroke:#333,stroke-width:2px
    style StartHandoff fill:#fff,stroke:#333,stroke-width:2px
    style WriteLink fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** `[src/brain/signup.ts:85-155]()`, `[src/brain/link.ts:88-99]()`

---

## Agent Host Integration and Operations

### Host
A supported coding agent platform (such as Claude Code, Cursor, or Codex) into which Trail-Code injects instructions, hooks, and configuration sidecars.
- **Implementation:** `[src/hosts/registry.ts:1-30]()`, `[src/hosts/init.ts:1-25]()`
- **Sources:** `[src/hosts/registry.ts:1-30]()`, `[src/hosts/init.ts:1-25]()`

### MCP Tools
Model Context Protocol server implementations exposing structured tools (`graft_find_code`, `graft_file_api`, etc.) over `stdio` for agent consumption.
- **Implementation:** `[src/bin/graft.ts:1-8]()`
- **Sources:** `[src/bin/graft.ts:1-8]()`

### Statusline
Real-time status rendering component integrated into agent session hosts (e.g. Claude Code settings) that displays token counts, active session savings, and sync metrics.
- **Implementation:** `[src/claude/settings-merge.js:1-40]()`, `[src/cli.ts:90-100]()`
- **Sources:** `[src/claude/settings-merge.js:1-40]()`, `[src/cli.ts:90-100]()`

### Savings
The token and financial economy accounting system that tracks baseline versus compressed prompt sizes, calculating token reductions and cost efficiency per session.
- **Implementation:** `[src/context/savings.js:1-50]()`
- **Sources:** `[src/context/savings.js:1-50]()`

### Bucketing
The privacy-preserving telemetry quantization technique that converts exact numeric counters (file counts, durations, token sizes) into predefined range buckets (e.g. `"200-999"`, `"1-5s"`) before reporting, preventing repository fingerprinting.
- **Implementation:** `[src/telemetry/contract.ts:64-74]`, `[test/telemetry-contract.test.ts:95-127]()`
- **Sources:** `[src/telemetry/contract.ts:64-74]`, `[test/telemetry-contract.test.ts:95-127]()`

---

## Summary Table of Key Terms

| Term | Category | Primary Code Pointer | Role |
| :--- | :--- | :--- | :--- |
| **Wiring Graph** | Core Engine | `[src/graph/build.ts:1-120]()` | Deterministic local codebase AST node & edge index. |
| **Context Pack** | Retrieval | `[src/ask/ask.ts:1-45]()` | Markdown-formatted ranked query output for agents. |
| **Crux** | Retrieval | `[test/ask.test.ts:126-134]()` | Condensed functional summary stored on a symbol node. |
| **Blast Radius** | Traversal | `[src/graph/traverse.ts:1-50]()` | Reachable upstream/downstream impact set for a symbol. |
| **Brain** | Cloud / Trail | `[src/brain/link.ts:35-70]()` | Remote repository memory store for rules and decisions. |
| **Handoff** | Cloud / Auth | `[src/brain/signup.ts:85-155]()` | Secure loopback OAuth flow connecting terminal to cloud. |
| **Bucketing** | Telemetry | `[src/telemetry/contract.ts:64-74]()` | Privacy filter converting exact numbers into range bands. |

**Sources:** `[src/graph/build.ts:1-120]()`, `[src/ask/ask.ts:1-45]()`, `[test/ask.test.ts:126-134]()`, `[src/graph/traverse.ts:1-50]()`, `[src/brain/link.ts:35-70]()`, `[src/brain/signup.ts:85-155]()`, `[src/telemetry/contract.ts:64-74]()`