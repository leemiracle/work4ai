<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 10 Supporting Systems · fetched 2026-11-19 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [RELEASE_BODY.md](RELEASE_BODY.md)
- [docs/qa/release-readiness-0.16.1.md](docs/qa/release-readiness-0.16.1.md)
- [docs/release-notes-0.16.1.md](docs/release-notes-0.16.1.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/oh-my-codex/.codex-plugin/plugin.json](plugins/oh-my-codex/.codex-plugin/plugin.json)

</details>



**Purpose**: This page documents the supporting infrastructure of oh-my-codex: configuration generation, model resolution and credentials, native Rust components, the autoresearch system, HUD observability, the wiki knowledge base, interactive questions, the adapt layer and sidecar, the VS Code extension, and development/CI/release infrastructure. These systems provide the foundation for setup automation, execution sandboxing, model orchestration, and multi-interface integration.

For detailed coverage of specific systems, see:
- [Configuration Generator](#10.1) — `config.toml` merging, MCP server registration, feature flags, TOML utilities, and backup system.
- [Model Resolution and Credentials](#10.2) — Model selection hierarchy, reasoning effort allocation, `CODEX_HOME` resolution, `.omx-config.json`, and auth storage/rotation/hotswap.
- [Native Rust Components](#10.3) — `omx-explore`, `omx-sparkshell`, `omx-runtime`, `omx-api`, `omx-mux`, native asset packaging, and hybrid build pipeline.
- [Autoresearch System](#10.4) — `omx autoresearch` command, mission contracts, guided intake, iteration ledger, evaluator pipeline, worktree isolation, and eval suites.
- [HUD (Heads-Up Display)](#10.5) — `omx hud` command, render pipeline, state aggregation, presets, tmux split/reconcile management, and watch owner.
- [Wiki Knowledge Base](#10.6) — Local markdown wiki: ingest/query/lint/lifecycle operations, MCP server integration, storage model, and session hooks.
- [Interactive Question and Coordinator Bridge](#10.7) — Question subsystem: renderer, UI, state, policy, deep-interview question flow, and coordinator bridge for autopilot waits.
- [Adapt Layer and Sidecar](#10.8) — `src/adapt` provider adapters (hermes, openclaw), registry contracts, and sidecar collector/render/tmux surface.
- [VS Code Extension](#10.9) — `packages/vscode-extension`: chat protocol, chat store/view, session manager, transcript, workspace status, and bridge.
- [Development, CI and Release](#10.10) — Test infrastructure, compat fixtures, verification gates, coverage reports, GitHub workflows, and release readiness.

---

## Configuration Generator

The configuration generator merges oh-my-codex settings into the user's existing `~/.codex/config.toml` while preserving user customizations. It handles MCP server registration for first-party services and feature flags.

For details, see [Configuration Generator](#10.1).

**Sources**: [package.json:21-22](), [plugins/oh-my-codex/.codex-plugin/plugin.json:21-30]()

---

## Model Resolution and Credentials

The model resolution system determines which model to use based on mode, environment overrides, and configuration hierarchy. It manages reasoning effort allocation for frontier models, resolves `CODEX_HOME`, and handles secure credential storage and rotation.

For details, see [Model Resolution and Credentials](#10.2).

**Sources**: [src/cli/explore.ts:11-52](), [src/config/models.js:11-18]()

---

## Native Rust Components

OMX utilizes native Rust binaries for performance-critical and security-sensitive tasks across workspace crates, providing sandboxed exploration (`omx-explore`), summarization (`omx-sparkshell`), and core runtime utilities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["'Run a sandboxed command safely'"]
    end

    subgraph "Code Entity Space"
        ExploreCmd["src/cli/explore.ts: exploreCommand()"]
        Harness["crates/omx-explore/src/main.rs: ALLOWED_DIRECT_COMMANDS"]
        NativeAsset["src/cli/native-assets.ts: hydrateNativeBinary()"]
    end

    UserAction --> ExploreCmd
    ExploreCmd --> Harness
    ExploreCmd -.-> NativeAsset
```
**Native Execution and Sandbox Flow**
Sources: [src/cli/explore.ts:96](), [crates/omx-explore/src/main.rs:41-43](), [src/cli/native-assets.ts:21-26]()

For details, see [Native Rust Components](#10.3).

---

## Autoresearch System

The autoresearch system provides a supervisor for autonomous research missions. It handles mission contract intake, iteration management, and isolated execution in dedicated git worktrees.

For details, see [Autoresearch System](#10.4).

**Sources**: [CHANGELOG.md:9-10]()

---

## HUD (Heads-Up Display)

The HUD provides real-time observability into the OMX runtime, aggregating state from session files and rendering status to a tmux pane with automated split and reconciliation management.

For details, see [HUD (Heads-Up Display)](#10.5).

**Sources**: [CHANGELOG.md:66-72]()

---

## Wiki Knowledge Base

OMX includes a local markdown-based wiki system that compounds project knowledge across sessions, providing RAG-style context injection and mismatch detection during agent exploration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserView["'Search project docs for setup steps'"]
    end

    subgraph "Code Entity Space"
        ExploreWiki["src/cli/explore.ts: buildExplorePromptWithWikiContext()"]
        WikiQuery["src/cli/explore.ts: queryWiki()"]
        WikiStorage["src/cli/explore.test.ts: writePage()"]
    end

    UserView --> ExploreWiki
    ExploreWiki --> WikiQuery
    WikiQuery -.-> WikiStorage
```
**Wiki Context Retrieval and Storage**
Sources: [src/cli/explore.ts:96](), [src/cli/explore.test.ts:27]()

For details, see [Wiki Knowledge Base](#10.6).

---

## Interactive Question and Coordinator Bridge

The question subsystem manages interactive UI prompts, rendering policies, deep-interview question flows, and the coordinator bridge utilized during autopilot waits.

For details, see [Interactive Question and Coordinator Bridge](#10.7).

**Sources**: [package.json:1-9]()

---

## Adapt Layer and Sidecar

The adapt layer (`src/adapt`) provides provider adapters (such as Hermes and OpenClaw) along with registry contracts and a sidecar telemetry/render/tmux surface.

For details, see [Adapt Layer and Sidecar](#10.8).

**Sources**: [package.json:1-9]()

---

## VS Code Extension

Located in `packages/vscode-extension`, the VS Code extension provides a chat protocol, session manager, transcript storage, workspace status views, and bridge connectors for editor integration.

For details, see [VS Code Extension](#10.9).

**Sources**: [package.json:1-9]()

---

## Development, CI and Release

The codebase is supported by test infrastructure, compatibility fixtures, verification gates, c8 coverage reporting, and GitHub workflows ensuring release readiness and multi-platform validation.

For details, see [Development, CI and Release](#10.10).

**Sources**: [package.json:25-60](), [docs/qa/release-readiness-0.16.1.md:34-43]()

---

