<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [ROADMAP.md](ROADMAP.md)
- [assets/AGENTS.md](assets/AGENTS.md)
- [bin/AGENTS.md](bin/AGENTS.md)
- [bun.lock](bun.lock)
- [changes.md](changes.md)
- [package.json](package.json)
- [packages/AGENTS.md](packages/AGENTS.md)
- [packages/omo-codex/AGENTS.md](packages/omo-codex/AGENTS.md)
- [packages/omo-codex/plugin/scripts/auto-update-plan.mjs](packages/omo-codex/plugin/scripts/auto-update-plan.mjs)
- [packages/omo-codex/plugin/scripts/auto-update-release-notes.mjs](packages/omo-codex/plugin/scripts/auto-update-release-notes.mjs)
- [packages/omo-codex/plugin/scripts/auto-update.mjs](packages/omo-codex/plugin/scripts/auto-update.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-mode-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-mode-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-v2-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/multi-agent-v2-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/subagent-limit-guard.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/subagent-limit-guard.mjs)
- [packages/omo-codex/plugin/scripts/migrate-codex-config/toml-section-editor.mjs](packages/omo-codex/plugin/scripts/migrate-codex-config/toml-section-editor.mjs)
- [packages/omo-codex/plugin/scripts/spawn-command.mjs](packages/omo-codex/plugin/scripts/spawn-command.mjs)
- [packages/omo-codex/plugin/test/auto-update-restart-notice.test.mjs](packages/omo-codex/plugin/test/auto-update-restart-notice.test.mjs)
- [packages/omo-codex/plugin/test/auto-update.test.mjs](packages/omo-codex/plugin/test/auto-update.test.mjs)
- [packages/omo-codex/plugin/test/migrate-codex-config.test.mjs](packages/omo-codex/plugin/test/migrate-codex-config.test.mjs)
- [packages/omo-codex/plugin/test/multi-agent-v2-regression.test.mjs](packages/omo-codex/plugin/test/multi-agent-v2-regression.test.mjs)
- [packages/omo-codex/plugin/test/subagent-limit-migration.test.mjs](packages/omo-codex/plugin/test/subagent-limit-migration.test.mjs)
- [packages/omo-codex/plugin/test/windows-console-hide.test.mjs](packages/omo-codex/plugin/test/windows-console-hide.test.mjs)
- [packages/omo-codex/scripts/install-config.test.mjs](packages/omo-codex/scripts/install-config.test.mjs)
- [packages/omo-codex/scripts/install-generated-bundle.test.mjs](packages/omo-codex/scripts/install-generated-bundle.test.mjs)
- [packages/omo-codex/src/install/codex-config-toml.test.ts](packages/omo-codex/src/install/codex-config-toml.test.ts)
- [packages/omo-codex/src/install/codex-multi-agent-mode-config.ts](packages/omo-codex/src/install/codex-multi-agent-mode-config.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-config.test.ts](packages/omo-codex/src/install/codex-multi-agent-v2-config.test.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-config.ts](packages/omo-codex/src/install/codex-multi-agent-v2-config.ts)
- [packages/omo-codex/src/install/codex-multi-agent-v2-regression.test.ts](packages/omo-codex/src/install/codex-multi-agent-v2-regression.test.ts)
- [packages/omo-codex/src/install/codex-subagent-limit-config.test.ts](packages/omo-codex/src/install/codex-subagent-limit-config.test.ts)
- [packages/omo-codex/src/install/install-codex-project-local-cleanup.test.ts](packages/omo-codex/src/install/install-codex-project-local-cleanup.test.ts)
- [packages/omo-native/bin/lib/provider-map.json](packages/omo-native/bin/lib/provider-map.json)
- [packages/omo-native/package.json](packages/omo-native/package.json)
- [packages/omo-native/test/package-shape.test.ts](packages/omo-native/test/package-shape.test.ts)
- [packages/omo-native/test/senpi-pin.test.ts](packages/omo-native/test/senpi-pin.test.ts)
- [packages/omo-senpi/changes.md](packages/omo-senpi/changes.md)
- [packages/omo-senpi/package.json](packages/omo-senpi/package.json)
- [packages/omo-senpi/src/package-shape.test.ts](packages/omo-senpi/src/package-shape.test.ts)
- [packages/senpi-task/changes.md](packages/senpi-task/changes.md)
- [packages/senpi-task/package.json](packages/senpi-task/package.json)
- [packages/senpi-task/src/category/coverage.test.ts](packages/senpi-task/src/category/coverage.test.ts)
- [script/build-omo-schema-document.ts](script/build-omo-schema-document.ts)
- [script/build-omo-schema.test.ts](script/build-omo-schema.test.ts)
- [script/json-schema-defaulted-optional.test.ts](script/json-schema-defaulted-optional.test.ts)
- [script/json-schema-defaulted-optional.ts](script/json-schema-defaulted-optional.ts)
- [scripts/AGENTS.md](scripts/AGENTS.md)
- [tests/AGENTS.md](tests/AGENTS.md)
- [tests/omo-schema-unique-ids.test.ts](tests/omo-schema-unique-ids.test.ts)
- [tests/schema-defaulted-fields-optional.test.ts](tests/schema-defaulted-fields-optional.test.ts)

</details>



## Purpose and scope

**oh-my-openagent**, published as **oh-my-opencode**, is organized as a monorepo containing harness adapters, reusable packages, tools, and standalone editions. This page maps the main architectural areas and how they fit together; implementation details belong on the linked child pages. The root workspace registers packages including `omo-opencode`, `omo-codex`, `omo-senpi`, `omo-native`, and shared core packages. [package.json:8-42]()

Sources: [package.json:8-42]()

## System overview

The architecture separates harness-specific integration from reusable components. For example, the Senpi adapter declares dependencies on shared packages such as `model-core`, `omo-config-core`, `prompts-core`, `team-core`, and `utils`; the `senpi-task` package also depends on shared model, configuration, delegation, isolation, and team packages. [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

At a high level, configuration and model selection inform agent and task execution; adapters expose those capabilities to their respective runtimes. The diagrams below associate these concepts with package names and manifest entries. [package.json:8-42](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

**Diagram: Architectural areas mapped to package entities**

```mermaid
graph LR
    UserConfig["Unified configuration"] --- ConfigPkg["@oh-my-opencode/omo-config-core"]
    ModelChoice["Model resolution"] --- ModelPkg["@oh-my-opencode/model-core"]
    AgentWork["Agent delegation and tasks"] --- DelegatePkg["@oh-my-opencode/delegate-core"]
    AgentWork --- TaskPkg["@oh-my-opencode/senpi-task"]
    Tooling["LSP and MCP tooling"] --- LspPkg["@oh-my-opencode/lsp-core"]
    Tooling --- McpPkg["@oh-my-opencode/mcp-stdio-core"]
    Runtime["Harness integration"] --- OpenCodePkg["packages/omo-opencode"]
    Runtime --- CodexPkg["packages/omo-codex"]
    Runtime --- SenpiPkg["packages/omo-senpi"]
    Runtime --- NativePkg["packages/omo-native"]
    ConfigPkg --> ModelPkg
    ModelPkg --> TaskPkg
    DelegatePkg --> TaskPkg
    TaskPkg --> SenpiPkg
    LspPkg --> SenpiPkg
```

Sources: [package.json:8-42](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

### Main components

| Architectural area | High-level role | Detail |
|---|---|---|
| Plugin and harness adapters | Connect shared functionality to OpenCode, Codex/LazyCodex, Senpi, and OmO Native. The workspace lists `omo-opencode`, `omo-codex`, `omo-senpi`, and `omo-native`. [package.json:33-42]() | [Plugin System](#2.1) |
| Agent orchestration | Coordinates agent work and delegation; shared packages include `delegate-core` and `senpi-task`. [bun.lock:129-135](), [packages/senpi-task/package.json:66-73]() | [Agent Orchestration](#2.2) |
| Background tasks | Task execution and state management are represented in the Senpi task package. [packages/senpi-task/package.json:1-6]() | [Background Task System](#2.3) |
| Configuration | `omo-config-core` is a shared workspace package used by `omo-senpi` and `senpi-task`. [package.json:17-20](), [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]() | [Configuration Pipeline](#2.4) |
| Model selection | `model-core` is shared by the Senpi adapter and task package. [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]() | [Model Resolution and Fallback](#2.5) |
| Core packages | Reusable packages include `utils`, `model-core`, `prompts-core`, `rules-engine`, `memory-core`, `lsp-core`, `mcp-stdio-core`, `team-core`, and `isolation-core`. [package.json:9-32]() | [Core Package Layer](#2.6) |

Sources: [package.json:9-42](), [bun.lock:129-135](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:1-6](), [packages/senpi-task/package.json:66-73]()

## Configuration, models, and task flow

Shared packages form the reusable layer, while adapters and task components consume them. For example, `senpi-task` declares dependencies on `delegate-core`, `isolation-core`, `model-core`, `omo-config-core`, `team-core`, and `utils`; `omo-senpi` declares dependencies on `model-core`, `omo-config-core`, `prompts-core`, `team-core`, and other shared packages. These manifests show package relationships, not the full runtime call sequence. [packages/senpi-task/package.json:66-73](), [packages/omo-senpi/package.json:52-73]()

**Diagram: Configuration and task concepts mapped to package dependencies**

```mermaid
graph LR
    ConfigInput["omo.jsonc configuration"] --> ConfigCore["@oh-my-opencode/omo-config-core"]
    ModelPolicy["Model choice and fallback"] --> ModelCore["@oh-my-opencode/model-core"]
    AgentDelegation["Delegation"] --> DelegateCore["@oh-my-opencode/delegate-core"]
    TaskLifecycle["Task lifecycle"] --> SenpiTask["@oh-my-opencode/senpi-task"]
    ConfigCore --> SenpiTask
    ModelCore --> SenpiTask
    DelegateCore --> SenpiTask
    SenpiTask --> SenpiAdapter["@oh-my-opencode/omo-senpi"]
    TeamWork["Team coordination"] --> TeamCore["@oh-my-opencode/team-core"]
    TeamCore --> SenpiTask
```

Sources: [packages/senpi-task/package.json:66-73](), [packages/omo-senpi/package.json:52-73]()

## 2.1 Plugin System

The workspace contains an OpenCode adapter package, `omo-opencode`, alongside the Codex and Senpi adapters. This page treats the plugin system as the harness-facing integration layer; initialization and plugin-interface details are covered in the child page. [package.json:33-42]()

For details, see [Plugin System](#2.1).

Sources: [package.json:33-42]()

## 2.2 Agent Orchestration

Agent orchestration is supported by shared packages including `delegate-core` and `senpi-task`. The latter depends on `delegate-core` and `model-core`, placing delegation and model-related components in its declared dependency set. [bun.lock:129-135](), [packages/senpi-task/package.json:66-73]()

For details, see [Agent Orchestration](#2.2).

Sources: [bun.lock:129-135](), [packages/senpi-task/package.json:66-73]()

## 2.3 Background Task System

`senpi-task` is described in its package manifest as a task state machine and persistent record store. Its relationship to task lifecycle, concurrency, and parent-session notifications is covered in the child page. [packages/senpi-task/package.json:1-6]()

For details, see [Background Task System](#2.3).

Sources: [packages/senpi-task/package.json:1-6]()

## 2.4 Configuration Pipeline

`omo-config-core` is a workspace package and a declared dependency of both `omo-senpi` and `senpi-task`. The child page covers the unified configuration format and its resolution and migration mechanisms. [package.json:17-20](), [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]()

For details, see [Configuration Pipeline](#2.4).

Sources: [package.json:17-20](), [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]()

## 2.5 Model Resolution and Fallback

`model-core` is listed as a workspace package and is a dependency of `omo-senpi` and `senpi-task`. The child page explains model-resolution priority, capability handling, and fallback behavior. [package.json:17-20](), [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]()

For details, see [Model Resolution and Fallback](#2.5).

Sources: [package.json:17-20](), [packages/omo-senpi/package.json:59-63](), [packages/senpi-task/package.json:66-73]()

## 2.6 Core Package Layer

The root workspace registers shared packages such as `utils`, `model-core`, `prompts-core`, `rules-engine`, `memory-core`, `omo-config-core`, `lsp-core`, `mcp-stdio-core`, `team-core`, and `isolation-core`. The Senpi adapter and task package manifests illustrate how adapters and task functionality compose these shared dependencies. [package.json:9-32](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

For package roles and dependency boundaries, see [Core Package Layer](#2.6).

Sources: [package.json:9-32](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:66-73]()

## Child pages

- [Plugin System](#2.1) — Harness integration, plugin initialization, and plugin interface.
- [Agent Orchestration](#2.2) — Delegation structure and orchestrator/specialist coordination.
- [Background Task System](#2.3) — Task lifecycle, concurrency, and parent-session notifications.
- [Configuration Pipeline](#2.4) — `omo.jsonc`, resolution, loading and writing, and migration.
- [Model Resolution and Fallback](#2.5) — Model priority, capability detection, and fallback chains.
- [Core Package Layer](#2.6) — Shared package responsibilities and dependency structure.

Sources: [package.json:9-42](), [packages/omo-senpi/package.json:52-73](), [packages/senpi-task/package.json:1-6](), [packages/senpi-task/package.json:66-73]()

---

