# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [__tests__/name-matcher-memo-clears.test.ts](__tests__/name-matcher-memo-clears.test.ts)
- [__tests__/sync-memo-lifetime.test.ts](__tests__/sync-memo-lifetime.test.ts)
- [__tests__/sync-module-config-change.test.ts](__tests__/sync-module-config-change.test.ts)
- [__tests__/worker-teardown.test.ts](__tests__/worker-teardown.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/engine.ts](src/engine.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/resolution/frameworks/angular-router.ts](src/resolution/frameworks/angular-router.ts)
- [src/resolution/frameworks/cargo-workspace.ts](src/resolution/frameworks/cargo-workspace.ts)
- [src/resolution/frameworks/expo-modules.ts](src/resolution/frameworks/expo-modules.ts)
- [src/resolution/frameworks/rust.ts](src/resolution/frameworks/rust.ts)
- [src/types.ts](src/types.ts)

</details>



CodeGraph is a local-first code intelligence system designed to build a semantic knowledge graph from source code to accelerate AI-assisted development [README.md:3-4](). By pre-indexing code structure, relationships, and semantics into a local SQLite database, CodeGraph enables AI coding assistants (such as Claude Code, Cursor, and GitHub Copilot) to query the graph directly instead of repeatedly scanning files with raw file-system tool loops [README.md:9-12]().

Sources: [README.md:3-12](), [AGENTS.md:7-10]()

---

## Purpose and Key Benefits

When AI agents explore a codebase without structural support, they typically launch iterative file-scanning loops that consume significant context window tokens and require numerous tool invocations. CodeGraph shifts this paradigm by maintaining a persistent, real-time code property graph.

**Key Benefits:**
*   **Token Efficiency:** Achieves **30% fewer tokens** consumed per task by retrieving surgical context (exact method declarations, call sites, and type hierarchies) rather than dumping full source files [README.md:11-12]().
*   **Fewer Tool Calls:** Reduces tool invocation overhead by **25%** through single-query graph traversal of callers, callees, and impact paths [README.md:11-12]().
*   **Cross-File Precision:** Resolves complex dependencies—including polymorphic method dispatches, framework-specific routing, and import re-exports—via multi-stage reference resolution [src/extraction/tree-sitter.ts:34-45](), [src/index.ts:40-50]().
*   **100% Local-First:** Operates entirely offline within the project's `.codegraph/` directory with zero external API calls or data exfiltration [README.md:11-12](), [README.md:116-117]().
*   **Smart Deduping:** The exploration engine automatically deduplicates code spans already served earlier in the conversation session [src/mcp/tools.ts:90-98]().

Sources: [README.md:3-12](), [src/index.ts:40-50](), [src/extraction/tree-sitter.ts:34-45](), [src/mcp/tools.ts:90-98]()

---

## High-Level Repository Map

The CodeGraph repository is organized into distinct modular packages and directories, mapped below with links to their corresponding functional subsystems:

| Directory / Subsystem | Description & Key Components |
|-----------------------|------------------------------|
| `src/` | Main TypeScript engine, CLI command router (`src/bin/codegraph.ts`), Model Context Protocol (MCP) server (`src/mcp/tools.ts`), extraction orchestrator (`src/extraction/index.ts`), reference resolution engine (`src/resolution/`), and database query builder (`src/db/queries.ts`) [src/bin/codegraph.ts:1-30](), [src/db/queries.ts:1-25](), [src/extraction/index.ts:1-25](). |
| `codegraph-kernel/` | High-performance native Rust extraction kernel used for fast parsing and AST symbol emission [README.md:14-16](), [package.json:29-36](). |
| `ui/` | Svelte-based frontend application for the local browser graph viewer (`ui/src/`) [package.json:19-20](). |
| `site/` | Astro and Starlight documentation site source files and configuration collections. |
| `telemetry-*` / `src/telemetry/` | First-party opt-out telemetry collector, Cloudflare Worker ingest endpoints, and analytics reporting dashboard [src/bin/codegraph.ts:65-70](). |
| `assets/` | Logo assets, language icons, and visual UI fixtures [README.md:13-16](). |

Sources: [README.md:13-16](), [package.json:19-41](), [src/bin/codegraph.ts:1-30](), [src/db/queries.ts:1-25]()

---

## System Architecture and Data Flow

CodeGraph executes a deterministic multi-stage processing pipeline that converts raw source files into an interconnected network of `Node` and `Edge` database records [src/types.ts:130-228](). 

### Diagram: System Component Architecture
```mermaid
graph TB
    subgraph "InterfaceLayer"
        CLI["src/bin/codegraph.ts"]
        MCP["src/mcp/tools.ts"]
    end

    subgraph "CoreOrchestration"
        Engine["src/index.ts"]
        ExtractCoord["src/extraction/index.ts"]
    end

    subgraph "ParsingEngines"
        RustKernel["codegraph-kernel"]
        TSParser["src/extraction/tree-sitter.ts"]
    end

    subgraph "PersistenceLayer"
        QueryBuilder["src/db/queries.ts"]
        SQLite[".codegraph/codegraph.db"]
    end

    CLI --> Engine
    MCP --> Engine
    Engine --> ExtractCoord
    ExtractCoord --> RustKernel
    ExtractCoord --> TSParser
    ExtractCoord --> QueryBuilder
    QueryBuilder --> SQLite
```
Sources: [src/bin/codegraph.ts:1-30](), [src/index.ts:1-105](), [src/extraction/index.ts:1-25](), [src/db/queries.ts:1-25]()

### Pipeline Execution Phases
1. **Scanning & Parsing:** `scanDirectory` in `src/extraction/index.ts` walks the file tree respecting `.gitignore` rules, feeding source buffers into `extractFromSource` using either the native Rust kernel or `web-tree-sitter` Wasm parsers [src/extraction/index.ts:13-25](), [src/extraction/tree-sitter.ts:40-45]().
2. **Extraction & Storage:** Extracted symbols become `Node` entities (such as classes, functions, variables, and files) connected by `Edge` entities (such as `contains`, `calls`, `extends`) persisted via `StoreWriter` [src/types.ts:130-228](), [src/extraction/index.ts:24-25]().
3. **Reference Resolution:** `ReferenceResolver` resolves `UnresolvedReference` entries against stored symbol tables using name matchers, import mappings, and framework-specific resolver plugins [src/index.ts:40-50]().
4. **Querying & Traversal:** The MCP server or CLI queries SQLite via `QueryBuilder` using full-text search (FTS5) and graph traversal algorithms to provide surgical context to agents [src/db/queries.ts:1-50](), [src/mcp/tools.ts:1-50]().

Sources: [src/extraction/index.ts:1-50](), [src/resolution/index.ts:1-50](), [src/db/queries.ts:1-50](), [src/mcp/tools.ts:1-50]()

---

## Bridging Natural Language to Code Entities

The following diagrams bridge the gap between user natural language intent and the underlying system components and code entities.

### Diagram: Semantic Query Translation Flow
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        NL["User prompt: 'Where is fetchApi called and what does it impact?'"]
        Agent["AI Assistant (Claude Code)"]
    end

    subgraph "MCPToolDispatch"
        ToolExplore["codegraph_explore"]
        ToolCallers["codegraph_callers"]
        ToolImpact["codegraph_impact"]
    end

    subgraph "CodeEntitySpace"
        NodeTable["nodes table"]
        EdgeTable["edges table"]
        QueryEngine["QueryBuilder<br/>src/db/queries.ts"]
    end

    NL --> Agent
    Agent --> ToolExplore
    Agent --> ToolCallers
    Agent --> ToolImpact
    ToolExplore --> QueryEngine
    ToolCallers --> QueryEngine
    ToolImpact --> QueryEngine
    QueryEngine --> NodeTable
    QueryEngine --> EdgeTable
    EdgeTable --> Agent
```
Sources: [src/mcp/tools.ts:1-100](), [src/db/queries.ts:1-100]()

### Diagram: Concrete Symbol Resolution and Traversal
```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        Prompt["'Find callers of fetchApi'"]
    end

    subgraph "EngineAndResolutionSpace"
        Match["matchMethodCall()<br/>src/resolution/name-matcher.ts"]
        ImportRes["resolveViaImport()<br/>src/resolution/import-resolver.ts"]
    end

    subgraph "CodeEntitySpace"
        UnresolvedRef["UnresolvedReference<br/>referenceName: 'fetchApi'"]
        ResolvedRef["ResolvedRef<br/>targetNodeId: 'node_abc123'"]
        CallEdge["Edge<br/>kind: 'calls', source: 'fn_main', target: 'node_abc123'"]
    end

    Prompt --> UnresolvedRef
    UnresolvedRef --> Match
    Match --> ImportRes
    ImportRes --> ResolvedRef
    ResolvedRef --> CallEdge
```
Sources: [src/index.ts:40-60](), [src/db/queries.ts:1-100]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/installer-targets.test.ts](__tests__/installer-targets.test.ts)
- [__tests__/installer.test.ts](__tests__/installer.test.ts)
- [site/src/content/docs/core-concepts/how-it-works.md](site/src/content/docs/core-concepts/how-it-works.md)
- [site/src/content/docs/core-concepts/resolution.md](site/src/content/docs/core-concepts/resolution.md)
- [site/src/content/docs/getting-started/installation.md](site/src/content/docs/getting-started/installation.md)
- [site/src/content/docs/getting-started/introduction.md](site/src/content/docs/getting-started/introduction.md)
- [site/src/content/docs/getting-started/quickstart.md](site/src/content/docs/getting-started/quickstart.md)
- [site/src/content/docs/getting-started/your-first-graph.md](site/src/content/docs/getting-started/your-first-graph.md)
- [site/src/content/docs/guides/framework-routes.md](site/src/content/docs/guides/framework-routes.md)
- [site/src/content/docs/guides/indexing.md](site/src/content/docs/guides/indexing.md)
- [site/src/content/docs/reference/api.md](site/src/content/docs/reference/api.md)
- [site/src/content/docs/reference/integrations.md](site/src/content/docs/reference/integrations.md)
- [site/src/content/docs/reference/mcp-server.md](site/src/content/docs/reference/mcp-server.md)
- [site/src/pages/index.astro](site/src/pages/index.astro)
- [src/installer/config-writer.ts](src/installer/config-writer.ts)
- [src/installer/index.ts](src/installer/index.ts)
- [src/installer/instructions-template.ts](src/installer/instructions-template.ts)
- [src/installer/targets/claude.ts](src/installer/targets/claude.ts)
- [src/installer/targets/codex.ts](src/installer/targets/codex.ts)
- [src/installer/targets/gemini.ts](src/installer/targets/gemini.ts)
- [src/installer/targets/hermes.ts](src/installer/targets/hermes.ts)
- [src/installer/targets/opencode.ts](src/installer/targets/opencode.ts)
- [src/installer/targets/registry.ts](src/installer/targets/registry.ts)
- [src/installer/targets/shared.ts](src/installer/targets/shared.ts)
- [src/installer/targets/types.ts](src/installer/targets/types.ts)

</details>



This page guides you through initial setup and basic usage of CodeGraph, serving as an entry point to the ecosystem. CodeGraph provides a local-first code intelligence system designed to expose structural AST knowledge to AI assistants via the Model Context Protocol (MCP) [site/src/content/docs/getting-started/introduction.md:1-7]().

For a detailed walkthrough of the interactive installer and supported agent targets, see [Installation](#2.1). For common workflows such as initialization, indexing, and queries, see [Quick Start Guide](#2.2). For configuration options and directory structures, see [Configuration](#2.3).

---

## Overview of Setup Flow

CodeGraph setup connects your AI agent environment (Natural Language Space) to the local knowledge graph database and configuration files (Code Entity Space). 

### System Initialization and Agent Wiring

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserPrompt"]
        AgentTarget["AgentTarget"]
    end

    subgraph "CodeEntitySpace"
        CLI["codegraphCLI"]
        Installer["src/installer/index.ts"]
        DB[".codegraph/codegraph.db"]
        Config[".codegraph/config.json"]
        McpConfig["AgentConfig/.mcp.json"]
    end

    User -->| "codegraph install" | Installer
    Installer -->| "writeMcpEntry" | McpConfig
    CLI -->| "codegraph init" | DB
    CLI -->| "codegraph init" | Config
    AgentTarget -->| "spawn serve --mcp" | DB
```
Sources: [src/installer/index.ts:1-14](), [src/installer/config-writer.ts:34-40]()

---

## Runtime Query and Search Flow

When an agent interacts with CodeGraph during a task, requests flow from Natural Language Space down through the MCP tools layer into the Code Entity Space knowledge graph and SQLite database.

### Agent Query Execution Model

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentPrompt["AgentQueryTask"]
        ToolCall["codegraph_explore"]
    end

    subgraph "CodeEntitySpace"
        MCPHandler["src/mcp/tools.ts"]
        CodeGraphFacade["CodeGraph"]
        QueryPool["QueryPool"]
        SqliteDB["SQLiteDatabase"]
    end

    AgentPrompt -->| "invokes" | ToolCall
    ToolCall -->| "dispatches" | MCPHandler
    MCPHandler -->| "queries" | CodeGraphFacade
    CodeGraphFacade -->| "executes" | QueryPool
    QueryPool -->| "reads" | SqliteDB
```
Sources: [src/mcp/tools.ts:1-25](), [package.json:1-10]()

---

## 2.1 Installation

The installation subsystem uses an interactive installer via `runInstallerWithOptions` to configure global or project-local MCP server integrations [src/installer/index.ts:11-14](). CodeGraph supports a wide array of agent targets defined in the `TargetId` registry, including Claude Code, Cursor, Codex CLI, opencode, Hermes Agent, Gemini CLI, Kiro, Antigravity IDE, and GitHub Copilot (VS Code, CLI, and JetBrains) [src/installer/targets/types.ts:15-23](), [src/installer/index.ts:16-25]().

For detailed walkthroughs covering global vs. local installation scopes, auto-allow permissions, hook configurations, and specific target requirements, see [Installation](#2.1).

Sources: [src/installer/index.ts:11-25](), [src/installer/targets/types.ts:15-23]()

---

## 2.2 Quick Start Guide

Once the CLI is installed and your agent is wired, initializing a project builds the underlying SQLite knowledge graph [site/src/content/docs/guides/indexing.md:6-14](). Running `codegraph init` creates the `.codegraph/` directory and indexes all supported files in a single step [site/src/content/docs/guides/indexing.md:10-13](). During agent sessions, the built-in file watcher and auto-sync policies keep the index fresh without requiring manual intervention [site/src/content/docs/guides/indexing.md:25-41]().

For step-by-step workflows on running your first index, executing queries, and using CodeGraph with Claude Code, see [Quick Start Guide](#2.2).

Sources: [site/src/content/docs/guides/indexing.md:6-41]()

---

## 2.3 Configuration

CodeGraph project behavior is governed by configuration files stored inside the `.codegraph/` directory [site/src/content/docs/getting-started/introduction.md:1-34](). The configuration system handles file exclusion patterns, language-specific parsing rules, deprioritized paths, and multi-repo workspace settings.

For full details on `.codegraph` directory structures, `config.json` parameters, and integration files, see [Configuration](#2.3).

Sources: [site/src/content/docs/getting-started/introduction.md:1-34]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/install-ps1-version.test.ts](__tests__/install-ps1-version.test.ts)
- [__tests__/install-sh-prune.test.ts](__tests__/install-sh-prune.test.ts)
- [__tests__/installer-links-simulated.test.ts](__tests__/installer-links-simulated.test.ts)
- [__tests__/installer-targets.test.ts](__tests__/installer-targets.test.ts)
- [__tests__/installer.test.ts](__tests__/installer.test.ts)
- [__tests__/status-during-rebuild.test.ts](__tests__/status-during-rebuild.test.ts)
- [__tests__/upgrade.test.ts](__tests__/upgrade.test.ts)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [src/installer/config-writer.ts](src/installer/config-writer.ts)
- [src/installer/index.ts](src/installer/index.ts)
- [src/installer/instructions-template.ts](src/installer/instructions-template.ts)
- [src/installer/targets/claude.ts](src/installer/targets/claude.ts)
- [src/installer/targets/codex.ts](src/installer/targets/codex.ts)
- [src/installer/targets/copilot-cli.ts](src/installer/targets/copilot-cli.ts)
- [src/installer/targets/gemini.ts](src/installer/targets/gemini.ts)
- [src/installer/targets/hermes.ts](src/installer/targets/hermes.ts)
- [src/installer/targets/opencode.ts](src/installer/targets/opencode.ts)
- [src/installer/targets/registry.ts](src/installer/targets/registry.ts)
- [src/installer/targets/shared.ts](src/installer/targets/shared.ts)
- [src/installer/targets/types.ts](src/installer/targets/types.ts)
- [src/upgrade/index.ts](src/upgrade/index.ts)

</details>



## Purpose and Scope

This page provides a technical walkthrough of installing and configuring CodeGraph for use with AI code assistants. It covers the interactive installer (`runInstallerWithOptions()` in [src/installer/index.ts:88-210]()), the multi-target architecture (`AgentTarget` interface in [src/installer/targets/types.ts:80-120]()), global vs. local installation scopes, auto-allow permission configurations, and hook setup. Supported target systems include Claude Code, Cursor, Codex CLI, opencode, Hermes, Gemini CLI, Kiro, Antigravity IDE, and GitHub Copilot (VS Code, CLI, JetBrains) [README.md:9-10]().

---

## Installation Overview

CodeGraph operates via a thin-installer pattern. The primary package `@colbymchenry/codegraph` acts as a CLI shim [package.json:11-13]() that delegates execution to a precompiled runtime environment complete with `node:sqlite` and extraction kernel assets [package.json:27-27](). 

Installation involves the following architectural phases:
1. **CLI Provisioning**: Installing the executable on the system `PATH` via `npm install -g` [src/installer/index.ts:124-124]() or standalone shell scripts [__tests__/installer-targets.test.ts:38-72]().
2. **Target Resolution**: Detecting and selecting agent targets via `resolveTargetFlag()` and `getTarget()` [src/installer/index.ts:21-26](), [src/installer/targets/registry.ts]().
3. **Scope Determination**: Selecting between `global` (user-wide configuration directories) and `local` (project-scoped `.mcp.json` or equivalent) [src/installer/index.ts:136-164]().
4. **Configuration & Permission Writing**: Invoking `target.install()` to write MCP server declarations, instructions blocks, and permission wildcards [src/installer/targets/types.ts:80-120]().

Sources: [src/installer/index.ts:88-164](), [src/installer/targets/types.ts:80-120](), [package.json:11-27]()

---

## Interactive Installer Workflow

The interactive setup is driven by `runInstallerWithOptions()` inside [src/installer/index.ts:88](), leveraging `@clack/prompts` for the terminal UI [src/installer/index.ts:89]().

### Interactive Installer Execution Map

```mermaid
flowchart TD
    UserCLI["UserCLICommand\n'codegraph install'"] -->|Invokes| RunOpt["runInstallerWithOptions()\nsrc/installer/index.ts:88"]
    RunOpt -->|Resolves Agents| ResolveTg["resolveTargets()\nsrc/installer/targets/registry.ts"]
    ResolveTg -->|Installs CLI| ExecNpm["execSync()\nsrc/installer/index.ts:124"]
    ExecNpm -->|Determines Scope| SelLoc["Location Selection\nglobal vs local\nsrc/installer/index.ts:136"]
    SelLoc -->|Dispatches Targets| TargetInst["target.install()\nsrc/installer/targets/types.ts:104"]
```

Sources: [src/installer/index.ts:88-164](), [src/installer/targets/types.ts:80-120]()

---

## Supported Agent Targets

CodeGraph implements the `AgentTarget` abstraction [src/installer/targets/types.ts:80-120]() to support multiple AI assistants without duplicating configuration plumbing. 

### Target Configuration Table

| Agent Target | Target ID | Primary Config Path | Scope Support |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `claude` | `~/.claude.json` / `./.mcp.json` | Global & Local [src/installer/targets/claude.ts:70-84]() |
| **Cursor** | `cursor` | `~/.cursor/mcp.json` / `./.cursor/mcp.json` | Global & Local |
| **Codex CLI** | `codex` | `$CODEX_HOME/config.toml` / `.codex/config.toml` | Global & Local [src/installer/targets/codex.ts:51-74]() |
| **opencode** | `opencode` | `~/.config/opencode/opencode.jsonc` | Global & Local |
| **Hermes Agent** | `hermes` | Hermes config directory | Global & Local |
| **Gemini CLI** | `gemini` | Gemini MCP config path | Global & Local |
| **Kiro** | `kiro` | Kiro configuration file | Global & Local |
| **Antigravity IDE** | `antigravity` | Antigravity settings path | Global & Local |
| **VS Code (Copilot)** | `copilot-vscode` | `mcp.json` in VS Code User Dir | Global & Local [src/installer/targets/copilot-vscode.ts:80-98]() |
| **GitHub Copilot CLI** | `copilot-cli` | Copilot CLI configuration | Global Only |
| **JetBrains (Copilot)** | `copilot-jetbrains` | JetBrains application directory | Global Only |

### Target Implementation Details and Dispatch

```mermaid
flowchart TD
    TargetDispatch["AgentTarget Interface\nsrc/installer/targets/types.ts:80"] -->|Claude Code| ClaudeImpl["ClaudeCodeTarget\nsrc/installer/targets/claude.ts:103"]
    TargetDispatch -->|Codex CLI| CodexImpl["CodexTarget\nsrc/installer/targets/codex.ts:85"]
    ClaudeImpl -->|Writes JSON| WriteJson["writeJsonFile()\nsrc/installer/targets/shared.ts:90"]
    CodexImpl -->|Writes TOML| WriteToml["writeTomlTable()\nsrc/installer/targets/toml.ts"]
    WriteJson -->|Atomic Persistence| AtomicWrite["atomicWriteFileSync()\nsrc/installer/targets/shared.ts:117"]
    WriteToml -->|Atomic Persistence| AtomicWrite
```

- **Claude Code**: Manages user-scope (`~/.claude.json`) or project-scope (`./.mcp.json`) files [src/installer/targets/claude.ts:75-84](). Automatically migrates legacy `./.claude.json` entries [src/installer/targets/claude.ts:18-20]() and configures auto-allow permissions in `settings.json` [src/installer/targets/claude.ts:139-141]().
- **Codex CLI**: Employs a narrow TOML builder (`upsertTomlTable`) to inject `[mcp_servers.codegraph]` tables into `config.toml` [__tests__/installer-targets.test.ts:25-25]().
- **Atomic File Persistence**: All configuration writers delegate through `atomicWriteFileSync()` to ensure crash-safe writing and proper symbolic link handling [src/installer/targets/shared.ts:117-129]().

Sources: [src/installer/targets/types.ts:80-120](), [src/installer/targets/claude.ts:75-141](), [src/installer/targets/shared.ts:90-129](), [__tests__/installer-targets.test.ts:25-25]()

---

## Auto-Allow Permissions and Hook Configuration

When initializing inside a repository or running the installer, additional agent automation settings are configured:

- **Permissions**: Functions like `getCodeGraphPermissions()` generate server-scoped wildcard permissions (`mcp__codegraph__*`) for agent configuration files like `settings.json` [src/installer/targets/shared.ts:71-73]().
- **Git Sync Hooks**: Managed via `installGitSyncHook()` to maintain graph freshness across branch switches [src/installer/index.ts:32-32]().
- **Prompt Hooks**: For Claude Code, an optional `UserPromptSubmit` prompt hook can be installed via `writePromptHookEntry()` to inject structural context via `codegraph_explore` [src/installer/targets/claude.ts:158-163](), [src/installer/targets/types.ts:72-78]().

Sources: [src/installer/index.ts:31-32](), [src/installer/targets/shared.ts:71-73](), [src/installer/targets/claude.ts:158-163]()

---

## Upgrading and Uninstallation

### Upgrading
CodeGraph supports self-upgrading through the `codegraph upgrade` command [src/bin/codegraph.ts:24-24](). 
- **Detection**: Identifies installation origin (npm package, standalone bundle, or source repository) via `detectInstallMethod()` [src/upgrade/index.ts:109-144]().
- **Bundle Execution**: Standalone bundle upgrades re-fetch and execute `install.sh` or `install.ps1` to update vendored binaries in place [src/upgrade/index.ts:35-39]().
- **Windows File Locks**: On Windows platforms, upgrade routines use `Install-CodeGraphFiles` to bypass file locks on `node.exe` and native addons [install.ps1:19-89]().

### Uninstallation
- **Target Rollback**: Each `AgentTarget` implements an `uninstall(location)` method that surgically removes CodeGraph entries while leaving sibling server configurations intact [src/installer/targets/types.ts:111-111]().
- **Cleanup**: Removes registered MCP configurations and permission rules cleanly [src/installer/targets/claude.ts:173-180]().

Sources: [src/bin/codegraph.ts:24-24](), [src/upgrade/index.ts:109-144](), [install.ps1:19-89](), [src/installer/targets/types.ts:80-120]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [site/src/content/docs/core-concepts/how-it-works.md](site/src/content/docs/core-concepts/how-it-works.md)
- [site/src/content/docs/core-concepts/resolution.md](site/src/content/docs/core-concepts/resolution.md)
- [site/src/content/docs/getting-started/installation.md](site/src/content/docs/getting-started/installation.md)
- [site/src/content/docs/getting-started/introduction.md](site/src/content/docs/getting-started/introduction.md)
- [site/src/content/docs/getting-started/quickstart.md](site/src/content/docs/getting-started/quickstart.md)
- [site/src/content/docs/getting-started/your-first-graph.md](site/src/content/docs/getting-started/your-first-graph.md)
- [site/src/content/docs/guides/framework-routes.md](site/src/content/docs/guides/framework-routes.md)
- [site/src/content/docs/guides/indexing.md](site/src/content/docs/guides/indexing.md)
- [site/src/content/docs/reference/api.md](site/src/content/docs/reference/api.md)
- [site/src/content/docs/reference/integrations.md](site/src/content/docs/reference/integrations.md)
- [site/src/content/docs/reference/mcp-server.md](site/src/content/docs/reference/mcp-server.md)
- [site/src/pages/index.astro](site/src/pages/index.astro)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



This page covers the technical workflows required to initialize projects, execute indexing pipelines, run fundamental queries, and integrate with AI agents like Claude Code via the Model Context Protocol (MCP). It assumes installation is complete `[site/src/content/docs/getting-started/installation.md:6-21]()`.

For deeper architectural context, see [System Architecture Overview](6.1); for configuration parameters, see [Configuration](2.3).

Sources: `[site/src/content/docs/getting-started/installation.md:6-21]()`

---

## Project Initialization (`codegraph init`)

To attach CodeGraph to a target codebase, the project directory must be initialized. This creates the local `.codegraph/` workspace storing the SQLite database, locks, and indexing metadata `[site/src/content/docs/getting-started/quickstart.md:32-37]()`.

The CLI command `codegraph init` (`[src/bin/codegraph.ts:11]`) executes project detection, directory creation, and triggers the initial indexing pass synchronously `[site/src/content/docs/guides/indexing.md:9-13]()`. Programmatically, this is handled through the `CodeGraph` facade (`[src/index.ts:104-110]()`) and extraction orchestrator (`[src/extraction/index.ts:41-124]()`), which parses code via Tree-sitter and writes nodes and edges using `QueryBuilder` (`[src/db/queries.ts:1-29]()`).

### Diagram: Initialization and Extraction Data Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "codegraph.ts:cli"
    participant CG as "CodeGraph (src/index.ts)"
    participant Orch as "ExtractionOrchestrator (src/extraction/index.ts)"
    participant DB as "QueryBuilder (src/db/queries.ts)"

    User->>CLI: "codegraph init"
    CLI->>CG: "CodeGraph.init(projectRoot)"
    CG->>Orch: "orchestrator.indexAll()"
    loop Scan and Parse
        Orch->>Orch: "detectLanguage & Tree-sitter parse"
        Orch->>DB: "INSERT INTO nodes (id, kind, name, filePath)"
        Orch->>DB: "INSERT INTO edges (source, target, kind)"
    end
    Orch->>CG: "IndexResult"
    CG->>CLI: "Initialization Complete"
    CLI->>User: "✓ Initialized and Indexed"
```

Sources: `[site/src/content/docs/getting-started/quickstart.md:32-37]()`, `[site/src/content/docs/guides/indexing.md:9-13]()`, `[src/bin/codegraph.ts:11]()`, `[src/index.ts:104-110]()`, `[src/extraction/index.ts:41-124]()`, `[src/db/queries.ts:1-29]()`

---

## Indexing & Incremental Synchronization

CodeGraph manages project state through distinct indexing modes managed by `ExtractionOrchestrator` `[src/extraction/index.ts:41-152]`.

### Full vs. Incremental Indexing

| Command | Action | Implementation / Target |
|---------|--------|-------------------------|
| `codegraph index` | Full Index | Re-scans all files, re-parses sources, and updates nodes/edges `[site/src/content/docs/guides/indexing.md:18]()` |
| `codegraph index --force` | Force Re-index | Drops existing tables, clears caches, and rebuilds from scratch `[site/src/content/docs/guides/indexing.md:19]()` |
| `codegraph sync` | Incremental Sync | Reconciles filesystem diffs (`modifiedAt`, `size`, content hashes) and updates only changed files `[src/extraction/index.ts:129-152]()`, `[site/src/content/docs/guides/indexing.md:20]()` |

### Auto-Sync with File Watcher

When running under an agent process via `codegraph serve --mcp`, a native file watcher monitors the project root `[site/src/content/docs/guides/indexing.md:27-35]()`. 
1. **Event Capture:** File modifications trigger event delivery `[site/src/content/docs/guides/indexing.md:33-35]()`.
2. **Debounce Windows:** Bursts of edits are coalesced by a configurable debounce timer (default `2000ms`, tunable via `CODEGRAPH_WATCH_DEBOUNCE_MS`) `[site/src/content/docs/guides/indexing.md:36-41]()`.
3. **Staleness Banners:** During the debounce window, any MCP tool response referencing stale files prepends a warning banner, forcing direct file reads if necessary `[site/src/content/docs/guides/indexing.md:45-58]()`.

Sources: `[src/extraction/index.ts:41-152]()`, `[site/src/content/docs/guides/indexing.md:15-89]()`

---

## CLI Query Operations & Natural Language Translation

Once indexed, developers and scripts can query the graph directly from the command line interface `[src/bin/codegraph.ts:16]()`, `[site/src/content/docs/reference/cli.md:17-23]()`.

* **Symbol Search:** `codegraph query "<search>"` executes FTS5 full-text search combined with identifier segment matching via `QueryBuilder` (`[src/db/queries.ts:1-29]()`).
* **Call Graphs:** `codegraph callers "<symbol>"` and `codegraph callees "<symbol>"` leverage graph traversal (`GraphTraverser`) to trace inbound and outbound references.
* **Impact Analysis:** `codegraph impact "<symbol>"` analyzes downstream dependency disruption caused by modifying a specific code entity.

### Diagram: CLI Query Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIQuery["codegraph query UserService --kind class"]
    end

    subgraph "CLI Command Handler"
        SearchEngine["QueryBuilder.searchNodes()"]
    end

    subgraph "CodeEntitySpace"
        FTSIndex["FTS5 table: nodes_fts"]
        NodeClass["Node: src/services/user.ts::UserService (class)"]
        EdgeInherits["Edge: extends BaseService"]
    end

    CLIQuery --> SearchEngine
    SearchEngine --> FTSIndex
    FTSIndex --> NodeClass
    NodeClass --> EdgeInherits
    EdgeInherits -->|Returns JSON/Text Symbol Records| CLIQuery
```

Sources: `[src/bin/codegraph.ts:16]()`, `[src/db/queries.ts:1-29]()`, `[site/src/content/docs/reference/cli.md:17-23]()`

---

## Agent Integration & MCP Workflows

CodeGraph exposes semantic code intelligence to AI agents (such as Claude Code, Cursor, and Codex) through the Model Context Protocol (MCP) server `[src/mcp/tools.ts:1-155]()`, `[site/src/content/docs/getting-started/introduction.md:6-8]()`.

### Diagram: MCP Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq[""How does authentication and token issuance work?""]
    end

    subgraph "MCPToolLayer"
        ToolExplore["codegraph_explore"]
        SymbolFlow["resolveNamedSymbolFlow()"]
    end

    subgraph "CodeEntitySpace"
        FTS["QueryBuilder.searchNodes()"]
        NodeAuth["Node: src/auth.ts::login (function)"]
        EdgeCalls["Edge: calls"]
        NodeToken["Node: src/tokens.ts::TokenStore (class)"]
    end

    UserReq --> ToolExplore
    ToolExplore --> FTS
    FTS --> NodeAuth
    NodeAuth --> EdgeCalls
    EdgeCalls --> NodeToken
    NodeToken --> SymbolFlow
    SymbolFlow --> ToolExplore
    ToolExplore -->|Returns Line-Numbered Structural Source| UserReq
```

Sources: `[src/mcp/tools.ts:1-155]()`, `[src/db/queries.ts:1-29]()`, `[site/src/content/docs/getting-started/introduction.md:6-28]()`

### The `codegraph_explore` Tool

The primary MCP tool, `codegraph_explore`, abstracts complex multi-file lookups into a single call. It evaluates natural language intents, resolves symbol identifiers, traverses relevant edges (`calls`, `imports`, `extends`), and formats surgical, line-numbered source extractions for the agent context window `[src/mcp/tools.ts:1-155]()`.

Sources: `[src/mcp/tools.ts:1-155]()`

---

## Maintenance: Upgrading and Uninitializing

* **Upgrading:** Execute `codegraph upgrade` (`[src/bin/codegraph.ts:26]()`) to check for and apply in-place updates based on the original installation vector.
* **Uninitializing:** Execute `codegraph uninit` (`[src/bin/codegraph.ts:12]()`) to purge the local `.codegraph/` directory and SQLite database files without altering global agent configurations.

Sources: `[src/bin/codegraph.ts:12]()`, `[src/bin/codegraph.ts:26]()`

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/deprioritize-config.test.ts](__tests__/deprioritize-config.test.ts)
- [__tests__/frontload-hook.test.ts](__tests__/frontload-hook.test.ts)
- [__tests__/include-config.test.ts](__tests__/include-config.test.ts)
- [__tests__/include-ignored-config.test.ts](__tests__/include-ignored-config.test.ts)
- [__tests__/js-local-binding-backtracking.test.ts](__tests__/js-local-binding-backtracking.test.ts)
- [__tests__/jsx-child-disambiguation.test.ts](__tests__/jsx-child-disambiguation.test.ts)
- [__tests__/jsx-render-work.test.ts](__tests__/jsx-render-work.test.ts)
- [__tests__/mcp-unindexed.test.ts](__tests__/mcp-unindexed.test.ts)
- [__tests__/multi-repo-workspace.test.ts](__tests__/multi-repo-workspace.test.ts)
- [__tests__/react-router-lazy-barrel.test.ts](__tests__/react-router-lazy-barrel.test.ts)
- [__tests__/schemaless-db-not-initialized.test.ts](__tests__/schemaless-db-not-initialized.test.ts)
- [__tests__/src-build-folders.test.ts](__tests__/src-build-folders.test.ts)
- [__tests__/sync-jsx-import-forwarding.test.ts](__tests__/sync-jsx-import-forwarding.test.ts)
- [__tests__/sync-lazy-route-value.test.ts](__tests__/sync-lazy-route-value.test.ts)
- [__tests__/workspace-browser-and-nested-roots.test.ts](__tests__/workspace-browser-and-nested-roots.test.ts)
- [__tests__/workspace-nested-globs.test.ts](__tests__/workspace-nested-globs.test.ts)
- [__tests__/workspace-package-entries.test.ts](__tests__/workspace-package-entries.test.ts)
- [site/src/content/docs/getting-started/configuration.md](site/src/content/docs/getting-started/configuration.md)
- [src/directory.ts](src/directory.ts)
- [src/project-config.ts](src/project-config.ts)
- [src/resolution/jsx-code.ts](src/resolution/jsx-code.ts)
- [src/resolution/workspace-packages.ts](src/resolution/workspace-packages.ts)

</details>



## Purpose and Scope

This page documents the configuration architecture of CodeGraph, detailing how project environments are structured, how zero-config defaults operate, and how optional overrides in `codegraph.json` customize extraction, file filtering, search ranking, and multi-repo workspace composition [src/directory.ts:1-5](), [src/project-config.ts:3-11]().

Sources: [src/directory.ts:1-5](), [src/project-config.ts:3-11]()

---

## The `.codegraph` Directory Structure and Environment Isolation

When a project is initialized, CodeGraph creates a local metadata and database directory [src/directory.ts:1-5](). By default, this directory is named `.codegraph`, but it can be overridden via the `CODEGRAPH_DIR` environment variable to support concurrent multi-environment setups (such as Windows-native and WSL sharing a single working tree) [src/directory.ts:28-38]().

### Directory Layout and Implementation

The data directory isolates SQLite database storage, transaction logs, shared memory segments, and daemon lock files from version control [src/directory.ts:187-191](). The active directory name is resolved dynamically by `codeGraphDirName()` and `codeGraphDirNameFor(projectRoot)`, which handle WSL/Windows boundary isolation by falling back to `.codegraph-wsl` when necessary [src/directory.ts:46-67](), [src/directory.ts:109-118](). Initialization state is validated through `isInitialized()`, ensuring that `codegraph.db` exists and carries a valid schema rather than being an empty stub [src/directory.ts:144-158]().

Title: Directory Resolution and Initialization Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserProjectRoot["UserProjectRoot(/app)"]
        EnvOverride["EnvironmentVariable(CODEGRAPH_DIR)"]
    end

    subgraph "Code Entity Space"
        DirManager["codeGraphDirName()"]
        DirFor["codeGraphDirNameFor()"]
        InitCheck["isInitialized()"]
        SchemaVerify["hasCodeGraphSchema()"]
        DBStore["codegraph.db"]
    end

    UserProjectRoot -->|Evaluates path| DirFor
    EnvOverride -->|Supplies override name| DirManager
    DirManager -->|Returns custom/default name| DirFor
    DirFor -->|Locates storage directory| InitCheck
    InitCheck -->|Inspects database| SchemaVerify
    SchemaVerify -->|Validates SQLite tables| DBStore
```
Sources: [src/directory.ts:46-67](), [src/directory.ts:109-118](), [src/directory.ts:144-158]()

| File / Artifact | Purpose | Version Control Status |
|-----------------|---------|------------------------|
| `codegraph.db` | Primary SQLite database storing nodes, edges, and symbol tables [src/directory.ts:150-150]() | Ignored |
| `codegraph.db-wal` | Write-Ahead Log for concurrent read/write access and transactional safety | Ignored |
| `codegraph.db-shm` | Shared memory file for SQLite cache coordination | Ignored |
| `daemon.pid` | Lockfile containing process ID and communication socket metadata | Ignored |

Sources: [src/directory.ts:150-150]()

---

## Project-Scoped Configuration (`codegraph.json`)

Projects requiring custom extensions, explicit pruning, or specialized whitelisting can commit an optional `codegraph.json` file at the project root [src/project-config.ts:3-11](). The configuration parser (`parseConfig()`) reads and validates this file, caching parsed values using file modification times (`mtimeMs`) via `cache` to prevent redundant disk reads during hot-path operations like incremental syncs and file watching [src/project-config.ts:96-107](), [src/project-config.ts:144-161]().

### Configuration Interface (`ProjectConfig`)

The `ProjectConfig` interface defines all supported configuration properties [src/project-config.ts:34-85]().

```typescript
export interface ProjectConfig {
  extensions?: Record<string, string>;
  includeIgnored?: string[];
  exclude?: string[];
  include?: string[];
  deprioritize?: string[];
}
```

### Custom File Extensions
For non-standard file extensions mapped to supported languages (e.g., `.dota_lua` for Lua), the `extensions` dictionary overrides or extends built-in language detection rules [src/project-config.ts:9-17](). Invalid or malformed extension keys are normalized via `normalizeExtKey()` and safely ignored without failing extraction [src/project-config.ts:128-137](), [src/project-config.ts:20-24]().

```json
{
  "extensions": {
    ".dota_lua": "lua",
    ".tpl": "php"
  }
}
```

Sources: [src/project-config.ts:3-85](), [src/project-config.ts:128-161]()

---

## File Filtering, Inclusion, Exclusion, and Deprioritization Rules

CodeGraph employs strict filtering layers to ensure that extracted graphs contain application code rather than third-party dependencies, build output, or framework noise [site/src/content/docs/getting-started/configuration.md:8-13]().

### Filtering Precedence

1. **Built-in Skips**: Automatically ignores directories like `node_modules`, `vendor`, `dist`, `build`, `target`, and `.venv` [site/src/content/docs/getting-started/configuration.md:10-10]().
2. **Size Thresholds**: Skips files larger than 1 MB, such as minified bundles or binary assets [site/src/content/docs/getting-started/configuration.md:12-12]().
3. **Gitignore Rules**: Honored via `git ls-files` or by directly parsing `.gitignore` trees through `buildScopeIgnore()` and `buildDefaultIgnore()` [site/src/content/docs/getting-started/configuration.md:11-11](), [__tests__/src-build-folders.test.ts:120-123]().
4. **Explicit Exclusions (`exclude`)**: Gitignore-style patterns in `codegraph.json` take precedence over all other discovery rules, dropping committed directories (like vendored themes) from the index [src/project-config.ts:47-55]().
5. **Whitelisting (`include` / `includeIgnored`)**: Bypasses gitignore restrictions for alternative VCS sources (`include`) or nested repository super-projects (`includeIgnored`) [src/project-config.ts:37-44](), [src/project-config.ts:56-69](), [__tests__/multi-repo-workspace.test.ts:6-22]().
6. **Deprioritization (`deprioritize`)**: Keeps helper, script, or fixture files findable while demoting their ranking so they do not outrank first-party code [src/project-config.ts:70-84]().

Title: Filtering and Configuration Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        CodegraphJson["ProjectCodegraphJson"]
        DotGitIgnore["DotGitIgnore"]
    end

    subgraph "Code Entity Space"
        Parser["parseConfig()"]
        ScopeBuilder["buildScopeIgnore()"]
        Scanner["scanDirectory()"]
        DbWriter["CodeGraphDatabase"]
    end

    CodegraphJson -->|Reads exclude/include/deprioritize| Parser
    DotGitIgnore -->|Evaluates ignore rules| ScopeBuilder
    Parser -->|Provides overrides| Scanner
    ScopeBuilder -->|Prunes file tree| Scanner
    Scanner -->|Extracts entities| DbWriter
```
Sources: [src/project-config.ts:34-85](), [__tests__/multi-repo-workspace.test.ts:6-22](), [site/src/content/docs/getting-started/configuration.md:8-13]()

---

## Multi-Repo Workspaces and Nested Git Repositories

By default, `.gitignore` hides nested git repositories within ignored parent directories [__tests__/multi-repo-workspace.test.ts:6-22](). To index workspaces containing multiple independent repositories (super-repos), projects configure `includeIgnored` in `codegraph.json` [src/project-config.ts:37-44](). Functions such as `discoverEmbeddedRepoRoots()` and `findUnindexedIgnoredRepos()` scan and validate opted-in sub-paths [__tests__/multi-repo-workspace.test.ts:29-31]().

Sources: [src/project-config.ts:37-44](), [__tests__/multi-repo-workspace.test.ts:6-22]()

---

## Claude Integration and Agent Files

CodeGraph writes integration blocks into agent instruction files (such as `CLAUDE.md`, `AGENTS.md`, or custom targets) using delimiter fences. These instructions ensure AI assistants query the knowledge graph via MCP tools rather than executing raw string searches like `grep` or `find`.

```markdown
<!-- CODEGRAPH_START -->
## CodeGraph
In repositories indexed by CodeGraph, use codegraph_explore and related tools before executing raw grep or find commands.
<!-- CODEGRAPH_END -->
```

Sources: [site/src/content/docs/getting-started/configuration.md:1-97]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/types.ts](src/resolution/types.ts)
- [src/types.ts](src/types.ts)

</details>



This page explains the fundamental principles underlying CodeGraph's knowledge graph approach. It introduces the core abstractions—nodes, edges, and the graph model—and describes how source code is transformed into a queryable graph structure.

For detailed graph model semantics, see [Knowledge Graph Model](#3.1). For specific language support details, see [Supported Languages](#3.2). For database schema and storage implementation, see [Project Structure and Database](#3.3).

---

## Code Represented as a Knowledge Graph

CodeGraph transforms source code into a **directed graph** where code symbols are nodes and relationships between them are edges. This representation enables structural queries that would be difficult with text-based tools.

### Natural Language to Code Entity Mapping

To bridge high-level intent with concrete implementation, CodeGraph translates natural language queries into traversals over specific code entities defined in the codebase, such as `ExtractionOrchestrator` [src/extraction/index.ts:37-45]() and `CodeGraph` [src/index.ts:140-149]().

Title: "CodeGraph Knowledge Graph Bridging Natural Language to Code Entities"
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["What functions does sync call?"]
        NL2["How is indexing orchestrated?"]
    end
    
    subgraph "Code Entity Space"
        N1["Node: ExtractionOrchestrator<br/>kind: class<br/>filePath: src/extraction/index.ts"]
        N2["Node: sync<br/>kind: method"]
        N3["Node: IndexOptions<br/>kind: interface"]
        
        N1 -->|"contains"| N2
        N2 -->|"references"| N3
    end
    
    NL1 -.->|"resolves target"| N2
    NL2 -.->|"resolves root"| N1
```

Sources: [src/extraction/index.ts:37-45](), [src/index.ts:140-149]()

This graph structure provides instant answers to questions that would require scanning multiple files with traditional text search:
- **Call graphs**: "What functions does `sync()` call?" [src/extraction/index.ts:133-158]()
- **Dependency analysis**: "What code depends on `QueryBuilder`?" [src/db/queries.ts:29-35]()
- **Impact analysis**: "If I change `NodeKind`, what breaks?" [src/types.ts:10-35]()

The graph is stored in SQLite and queried using algorithms implemented in the core engine [src/index.ts:33-36]().

Sources: [src/db/queries.ts:29-35](), [src/extraction/index.ts:133-158](), [src/index.ts:33-36]()

---

## Nodes: Code Symbols

A **node** represents a discrete code symbol—a function, class, method, variable, or other named entity extracted from source code. Each node has a unique ID, type classification, location information, and metadata.

### Node Structure

The `Node` interface defines the structure stored in the database [src/types.ts:10-35]():

Title: "Node Data Structure and Enumeration"
```mermaid
classDiagram
    class Node {
        +string id
        +NodeKind kind
        +string name
        +string qualifiedName
        +string filePath
        +Language language
        +number startLine
        +number endLine
        +string docstring
        +string signature
        +string visibility
        +boolean isExported
        +boolean isAsync
        +boolean isStatic
        +string returnType
    }
    
    class NodeKind {
        <<enumeration>>
        file
        module
        class
        struct
        interface
        function
        method
        property
        variable
        constant
        enum
        type_alias
        namespace
        parameter
        component
        route
    }
    
    Node --> NodeKind
```

Sources: [src/types.ts:10-45]()

### Node Kinds

CodeGraph supports modern architectural patterns including UI components and HTTP routes across various symbol types [src/types.ts:10-45]().

| Kind | Description | Example Languages |
|------|-------------|-------------------|
| `function` | Top-level function | TypeScript, Python, Go, Rust |
| `method` | Class/struct method | Java, C#, Ruby, Swift |
| `class` | Class definition | TypeScript, Python, Java, C# |
| `struct` | Struct type | Go, Rust, C, Pascal |
| `interface` | Interface/trait/protocol | TypeScript, Java, Go, Rust |
| `property` | Class property/field | TypeScript, C#, Kotlin |
| `variable` | Module-level variable | All languages |
| `constant` | Const/final/immutable | Java `static final`, C# `const` |
| `enum` | Enumeration type | TypeScript, Rust, Java, C# |
| `type_alias` | Type alias/typedef | TypeScript, Rust, Kotlin |
| `namespace` | Namespace/package | C#, PHP, Pascal |
| `component` | UI component | React, Svelte, Vue |
| `route` | HTTP route handler | Express, Laravel, Django |

Sources: [src/types.ts:10-45]()

### Node Identity and Qualified Names

Each node has a deterministic `id` generated by hashing its `qualifiedName` and file path [__tests__/extraction.test.ts:72-82](). The `qualifiedName` provides a hierarchical path to the symbol, such as `src/extraction/index.ts::ExtractionOrchestrator.sync`.

Sources: [__tests__/extraction.test.ts:72-82]()

---

## Edges: Relationships Between Symbols

An **edge** represents a directed relationship between two nodes. Edges capture how code symbols interact: function calls, inheritance, imports, containment, and type references.

### Edge Structure

The `Edge` interface defines relationships between nodes [src/types.ts:10-50]():

Title: "Edge Data Structure and Enumeration"
```mermaid
classDiagram
    class Edge {
        +string source
        +string target
        +EdgeKind kind
        +number line
        +number column
        +Record metadata
        +string provenance
    }
    
    class EdgeKind {
        <<enumeration>>
        contains
        calls
        imports
        exports
        extends
        implements
        references
        type_of
        returns
        instantiates
        overrides
        decorates
    }
    
    Edge --> EdgeKind
```

Sources: [src/types.ts:10-50]()

### Edge Kinds

The edge types capture the semantic connections throughout the codebase [src/types.ts:10-50]():

| Kind | Direction | Meaning | Example |
|------|-----------|---------|---------|
| `contains` | Parent → Child | Symbol contains another | File contains class, class contains method |
| `calls` | Caller → Callee | Function invocation | `sync()` calls `hashContent()` |
| `imports` | Importer → Imported | Module import | `index.ts` imports `detectLanguage` |
| `exports` | File → Symbol | Symbol exported | `index.ts` exports `ExtractionOrchestrator` |
| `extends` | Child → Parent | Class inheritance | `DatabaseError` extends `CodeGraphError` |
| `implements` | Class → Interface | Interface implementation | `SqliteDatabase` implements `DatabaseConnection` |
| `references` | User → Target | Generic reference | `index.ts` references `MAX_FILE_SIZE` |
| `type_of` | Value → Type | Type annotation | Parameter `options` has type `IndexOptions` |
| `returns` | Function → Type | Return type | `sync()` returns `SyncResult` |
| `instantiates` | Caller → Class | Object creation | `new Mutex()` |
| `overrides` | Child → Parent | Method override | Subclass overrides parent method |
| `decorates` | Decorator → Target | Decorator application | `@Injectable` on class |

Sources: [src/types.ts:10-50]()

---

## The Data Transformation Pipeline

CodeGraph processes source code through a multi-phase pipeline involving discovery, parsing, and reference resolution.

### Task-Specific Context Bridging

When agents request task context or impact analysis, natural language intents are mapped to exact code entities using the following data flow:

Title: "Task-Specific Query Resolution from Natural Language Space to Code Entity Space"
```mermaid
graph TB
    subgraph "Natural Language Space"
        NLTask["What breaks if I change IndexOptions?"]
    end

    subgraph Phase1["Phase 1: Discovery"]
        Scanner["isSourceFile()"]
        LangDetect["detectLanguage()"]
    end
    
    subgraph Phase2["Phase 2: Parsing"]
        Grammar["initGrammars()"]
        Parse["web-tree-sitter"]
    end
    
    subgraph Phase3["Phase 3: Extraction"]
        Ext["EXTRACTORS Map"]
        CreateNodes["Node Extraction: IndexOptions"]
        CreateEdges["Edge Creation: type_of"]
    end
    
    subgraph Phase4["Phase 4: Storage"]
        Batch["StoreWriter / SQLite"]
        DB[("codegraph.db")]
    end
    
    subgraph Phase5["Phase 5: Resolution"]
        ImportRes["ReferenceResolver"]
        ResolveEdges["Create resolved edges"]
    end
    
    NLTask -.->|"targets symbol"| CreateNodes
    Scanner --> LangDetect
    LangDetect --> Grammar
    Grammar --> Parse
    Parse --> Ext
    Ext --> CreateNodes
    Ext --> CreateEdges
    CreateNodes --> Batch
    CreateEdges --> Batch
    Batch --> DB
    DB --> ImportRes
    ImportRes --> ResolveEdges
    ResolveEdges --> DB
```

Sources: [src/extraction/index.ts:22-30](), [src/extraction/tree-sitter.ts:18-24](), [src/resolution/index.ts:45-50]()

### File Discovery and Parsing

The system identifies source files based on supported language definitions [src/index.ts:45-47](). Each file is parsed using `web-tree-sitter` and the appropriate language grammar [src/extraction/tree-sitter.ts:7-19]().

Sources: [src/index.ts:45-47](), [src/extraction/tree-sitter.ts:7-19]()

### Node and Edge Extraction

The extraction system applies language-specific extractors to visit the AST and extract `Node` and `Edge` objects [src/extraction/tree-sitter.ts:22-25](). References that cannot be resolved immediately are captured as unresolved references for the resolution phase [src/extraction/tree-sitter.ts:10-18]().

Sources: [src/extraction/tree-sitter.ts:10-25]()

### Storage and Resolution

Data is persisted to a SQLite database via `QueryBuilder` [src/db/queries.ts:1-10](). CodeGraph tracks file records to support incremental updates via `ExtractionOrchestrator.sync()` [src/extraction/index.ts:133-158](). The `ReferenceResolver` processes unresolved references to link symbols across the entire project [src/resolution/index.ts:45-50]().

Sources: [src/db/queries.ts:1-10](), [src/extraction/index.ts:133-158](), [src/resolution/index.ts:45-50]()

---

## Summary

CodeGraph's core concepts focus on transforming static code into a queryable semantic model:

1. **Graph Model**: Nodes represent symbols; Edges represent relationships [src/types.ts:10-50]().
2. **Deterministic Extraction**: AST-based parsing via Tree-sitter ensures accuracy [src/extraction/tree-sitter.ts:7-19]().
3. **Reference Resolution**: Linking symbols across files to build a global graph [src/resolution/index.ts:45-50]().
4. **Local-First**: All data stays in the `.codegraph/` directory in a SQLite database [src/index.ts:33-43]().

For detailed exploration of child topics, see:
- [Knowledge Graph Model](#3.1) — Deep dive into nodes, edges, provenance, and structure.
- [Supported Languages](#3.2) — Documenting language detection, Tree-sitter grammars, and extractors.
- [Project Structure and Database](#3.3) — SQLite schema, migrations, file tracking, and sync mechanisms.

Sources: [src/types.ts:10-50](), [src/index.ts:33-50](), [src/extraction/tree-sitter.ts:7-25](), [src/resolution/index.ts:45-50]()

---

# Page: Knowledge Graph Model

# Knowledge Graph Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/no-silent-fuzzy-symbol.test.ts](__tests__/no-silent-fuzzy-symbol.test.ts)
- [__tests__/qualified-lookup-boundary.test.ts](__tests__/qualified-lookup-boundary.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [__tests__/symbol-lookup-go-packages.test.ts](__tests__/symbol-lookup-go-packages.test.ts)
- [__tests__/symbol-lookup.test.ts](__tests__/symbol-lookup.test.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/graph/go-package.ts](src/graph/go-package.ts)
- [src/graph/symbol-lookup.ts](src/graph/symbol-lookup.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/types.ts](src/resolution/types.ts)

</details>



This page provides a technical deep dive into CodeGraph's knowledge graph data model, explaining how code symbols are represented as **nodes**, how relationships between symbols are represented as **edges**, how database persistence is structured, and how this graph model drives semantic code analysis across various language extractors and resolution passes.

---

## Core Data Model

CodeGraph represents a codebase as a directed property graph where code symbols are nodes and relationships are edges. The schema is defined in TypeScript interfaces that serve as the canonical data contract across all extraction, resolution, and query layers.

### Node and Edge Structure

```mermaid
classDiagram
    class Node {
        +string id
        +NodeKind kind
        +string name
        +string qualifiedName
        +string filePath
        +Language language
        +number startLine
        +number endLine
        +number startColumn
        +number endColumn
        +string? docstring
        +string? signature
        +string? visibility
        +boolean? isExported
        +boolean? isAsync
        +boolean? isStatic
        +boolean? isAbstract
        +string[]? decorators
        +string[]? typeParameters
        +string? returnType
        +number updatedAt
    }
    
    class Edge {
        +string source
        +string target
        +EdgeKind kind
        +Record? metadata
        +number? line
        +number? column
        +string? provenance
    }
    
    Node "1" --> "*" Edge : "source/target"
```

A **`Node`** represents an individual code symbol (such as a function, class, variable, or interface) with attributes capturing its semantic role and precise source location. The unique `id` is derived from a deterministic hash or composition of the file path, node kind, name, and position [src/types.ts:133-134](). An **`Edge`** connects a `source` node to a `target` node with a specific `kind`, alongside optional line/column offsets and a `provenance` tag (`tree-sitter`, `scip`, or `heuristic`) [src/types.ts:206-227]().

Sources: [src/types.ts:133-201](), [src/types.ts:206-227]()

---

## Node Kinds

CodeGraph defines 23 distinct node kinds in the `NODE_KINDS` taxonomy to categorize every syntactic construct extracted from source files [src/types.ts:22-46]().

### Complete Node Kind Taxonomy

```mermaid
graph TD
    NodeKind["NodeKind"]
    
    Structural["Structural Containers"]
    Declarations["Type Declarations"]
    Callables["Callable Units"]
    DataMembers["Data Members"]
    TypeSystem["Type System"]
    ModuleSystem["Module System"]
    FrameworkSpecific["Framework-Specific"]
    
    NodeKind --> Structural
    NodeKind --> Declarations
    NodeKind --> Callables
    NodeKind --> DataMembers
    NodeKind --> TypeSystem
    NodeKind --> ModuleSystem
    NodeKind --> FrameworkSpecific
    
    Structural --> file["file"]
    Structural --> module["module"]
    Structural --> namespace["namespace"]
    
    Declarations --> class["class"]
    Declarations --> struct["struct"]
    Declarations --> interface["interface"]
    Declarations --> trait["trait"]
    Declarations --> protocol["protocol"]
    Declarations --> enum["enum"]
    
    Callables --> function["function"]
    Callables --> method["method"]
    
    DataMembers --> property["property"]
    DataMembers --> field["field"]
    DataMembers --> variable["variable"]
    DataMembers --> constant["constant"]
    DataMembers --> parameter["parameter"]
    DataMembers --> enum_member["enum_member"]
    
    TypeSystem --> type_alias["type_alias"]
    
    ModuleSystem --> import["import"]
    ModuleSystem --> export["export"]
    
    FrameworkSpecific --> route["route"]
    FrameworkSpecific --> component["component"]
    FrameworkSpecific --> union["union"]
```

Each language extractor maps language-specific AST elements into these canonical node kinds. Files themselves are instantiated as `file` nodes [src/types.ts:23]() backed by `FileRecord` tracking metadata [src/db/queries.ts:113-124]().

Sources: [src/types.ts:22-46](), [src/db/queries.ts:113-124]()

---

## Edge Kinds

CodeGraph defines fundamental relationship types in `EDGE_KINDS` [src/types.ts:57-70]().

| Kind | Description |
|------|-------------|
| `contains` | Parent contains child (e.g., file → class, class → method) [src/types.ts:58]() |
| `calls` | Function or method invokes another [src/types.ts:59]() |
| `imports` | File imports from another module [src/types.ts:60]() |
| `exports` | File exports a symbol [src/types.ts:61]() |
| `extends` | Class or interface inherits from another [src/types.ts:62]() |
| `implements` | Class conforms to an interface or protocol [src/types.ts:63]() |
| `references` | Generic reference to another symbol [src/types.ts:64]() |
| `type_of` | Variable or parameter has a specific type [src/types.ts:65]() |
| `returns` | Function returns a specific type [src/types.ts:66]() |
| `instantiates` | Code constructs an instance of a class [src/types.ts:67]() |
| `overrides` | Method overrides a parent class implementation [src/types.ts:68]() |
| `decorates` | Decorator or annotation applied to a symbol [src/types.ts:69]() |
| `navigates` | Navigation transition to a screen or route (e.g., framework router actions) [src/types.ts:70]() |

### Value-Reference Edges
A specialized `references` edge variant carrying `metadata: { valueRef: true }` links a function or method to module- or file-scope `constant` or `variable` nodes it reads. This ensures impact analysis correctly identifies functions dependent on configuration constants.

Sources: [src/types.ts:57-70]()

---

## Bridge: Natural Language to Code Space

The following diagrams map high-level user queries and concepts to concrete internal code entities and storage representations.

### Entity Relationship Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Node["Code Symbol Node"]
        Concept_Edge["Relationship Edge"]
        Concept_File["Source File Record"]
    end

    subgraph "Code Entity Space"
        Interface_Node["Node interface in src/types.ts"]
        Interface_Edge["Edge interface in src/types.ts"]
        Row_Nodes["NodeRow mapping in src/db/queries.ts"]
        Row_Edges["EdgeRow mapping in src/db/queries.ts"]
        Row_Files["FileRow tracking in src/db/queries.ts"]
    end

    Concept_Node --> Interface_Node
    Interface_Node --> Row_Nodes
    Concept_Edge --> Interface_Edge
    Interface_Edge --> Row_Edges
    Concept_File --> Row_Files
```

Sources: [src/types.ts:133-227](), [src/db/queries.ts:78-152]()

### Retrieval Logic Mapping

```mermaid
graph LR
    subgraph "User Request Space"
        Req["'codegraph callers Format.Price'"]
    end

    subgraph "MCP Tool Dispatch"
        Tool_Callers["ToolHandler in src/mcp/tools.ts"]
    end

    subgraph "Execution Layer"
        CG["matchesSymbol in src/graph/symbol-lookup.ts"]
    end

    subgraph "Storage and Queries"
        QB["QueryBuilder in src/db/queries.ts"]
        Cache["SQLite Database Connection"]
    end

    Req --> Tool_Callers
    Tool_Callers --> CG
    CG --> QB
    QB --> Cache
```

Sources: [src/graph/symbol-lookup.ts:79-142](), [src/db/queries.ts:1-100]()

---

## Database Representation and Persistence

The graph is persisted in a local SQLite database and manipulated through the `QueryBuilder` class [src/db/queries.ts:1-20]().

### Storage Row Mappings
- **`NodeRow`**: Maps snake_case database columns in the `nodes` table to the TypeScript `Node` interface [src/db/queries.ts:78-100]().
- **`EdgeRow`**: Maps the `edges` table to the `Edge` interface [src/db/queries.ts:102-111]().
- **`FileRow`**: Tracks file content hashes, sizes, modification timestamps, and extraction error states [src/db/queries.ts:113-124]().
- **`UnresolvedRefRow`**: Persists reference records (`unresolved_refs`) prior to resolution passes [src/db/queries.ts:126-166]().

### Performance Optimizations
- **FTS5 Full-Text Search**: SQLite FTS5 virtual tables index symbol identifiers and docstrings for rapid text queries [src/db/queries.ts:21-22]().
- **Name Tail Indexing**: The `referenceNameTail` utility extracts trailing segments of dotted identifiers to accelerate lookup matching [src/db/queries.ts:25]() [src/db/reference-tail.ts:1-20]().

Sources: [src/db/queries.ts:1-166]()

---

## Unresolved References and Resolution Pipeline

During initial file extraction via Tree-sitter, references to symbols defined externally or in other project files cannot immediately be linked to target node IDs. These are captured as `UnresolvedRef` structures [src/resolution/types.ts:12-35]() and stored in the database `unresolved_refs` table [src/db/queries.ts:126-166]().

```mermaid
sequenceDiagram
    participant E as TreeSitterParser
    participant DB as SQLite unresolved_refs
    participant R as ReferenceResolver
    
    E->>E: Parse source AST via Tree-sitter
    E->>E: Discover call or reference expression
    E->>DB: Insert UnresolvedRef record
    Note over DB: Store reference_name, file_path, line
    R->>DB: Query unresolved table batches
    R->>R: Execute import resolution and name matching
    R->>DB: Commit resolved Edge
    R->>DB: Delete unresolved row
```

The `ReferenceResolver` coordinates multiple strategies—such as exact name matching [src/resolution/name-matcher.ts:62-125](), import path mapping [src/resolution/import-resolver.ts:96-105](), qualified name matching, and framework-specific resolvers—to transform unresolved references into valid graph edges [src/index.ts:50-54]().

Sources: [src/resolution/types.ts:12-35](), [src/db/queries.ts:126-166](), [src/resolution/name-matcher.ts:62-125](), [src/resolution/import-resolver.ts:96-105]()

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/alias-binding-resolution.test.ts](__tests__/alias-binding-resolution.test.ts)
- [__tests__/cobol-sequence-area-period.test.ts](__tests__/cobol-sequence-area-period.test.ts)
- [__tests__/commonjs-require-calls.test.ts](__tests__/commonjs-require-calls.test.ts)
- [__tests__/daemon-install-check.test.ts](__tests__/daemon-install-check.test.ts)
- [__tests__/daemon-older-version.test.ts](__tests__/daemon-older-version.test.ts)
- [__tests__/fixtures/kernel-parity/Torture.java](__tests__/fixtures/kernel-parity/Torture.java)
- [__tests__/fixtures/kernel-parity/torture.kt](__tests__/fixtures/kernel-parity/torture.kt)
- [__tests__/grammar-load-failure.test.ts](__tests__/grammar-load-failure.test.ts)
- [__tests__/java-static-field-receivers.test.ts](__tests__/java-static-field-receivers.test.ts)
- [__tests__/java-value-reads.test.ts](__tests__/java-value-reads.test.ts)
- [__tests__/js-class-expressions.test.ts](__tests__/js-class-expressions.test.ts)
- [__tests__/jvm-dotted-supertypes.test.ts](__tests__/jvm-dotted-supertypes.test.ts)
- [__tests__/kernel-kotlin-parity.test.ts](__tests__/kernel-kotlin-parity.test.ts)
- [__tests__/kotlin-property-receiver.test.ts](__tests__/kotlin-property-receiver.test.ts)
- [__tests__/same-file-match-confidence.test.ts](__tests__/same-file-match-confidence.test.ts)
- [__tests__/status-index-health.test.ts](__tests__/status-index-health.test.ts)
- [__tests__/ts-export-type-star.test.ts](__tests__/ts-export-type-star.test.ts)
- [__tests__/ui-highlight-bounded.test.ts](__tests__/ui-highlight-bounded.test.ts)
- [codegraph-kernel/src/java.rs](codegraph-kernel/src/java.rs)
- [codegraph-kernel/src/kotlin.rs](codegraph-kernel/src/kotlin.rs)
- [docs/design/kotlin-kernel-port-checklist.md](docs/design/kotlin-kernel-port-checklist.md)
- [docs/grammars/tree-sitter-cobol.md](docs/grammars/tree-sitter-cobol.md)
- [docs/grammars/tree-sitter-cobol.patch](docs/grammars/tree-sitter-cobol.patch)
- [src/extraction/languages/csharp.ts](src/extraction/languages/csharp.ts)
- [src/extraction/languages/java.ts](src/extraction/languages/java.ts)
- [src/extraction/languages/javascript.ts](src/extraction/languages/javascript.ts)
- [src/extraction/languages/kotlin.ts](src/extraction/languages/kotlin.ts)
- [src/extraction/languages/typescript.ts](src/extraction/languages/typescript.ts)
- [src/extraction/parse-budget.ts](src/extraction/parse-budget.ts)
- [src/extraction/wasm/tree-sitter-cobol.wasm](src/extraction/wasm/tree-sitter-cobol.wasm)
- [src/mcp/version.ts](src/mcp/version.ts)
- [src/resolution/alias-binding.ts](src/resolution/alias-binding.ts)
- [src/resolution/js-class-expressions.ts](src/resolution/js-class-expressions.ts)
- [src/ui-server/highlight/bounded-tokenize.ts](src/ui-server/highlight/bounded-tokenize.ts)
- [src/ui-server/highlight/index.ts](src/ui-server/highlight/index.ts)
- [src/ui-server/highlight/tokenize-worker.ts](src/ui-server/highlight/tokenize-worker.ts)

</details>



This page documents the programming languages supported by CodeGraph's hybrid extraction pipeline, detailing language detection mechanisms, the Tree-sitter grammar system (including vendored grammars and patches in `docs/grammars`), and advanced language-specific extraction features.

## Overview and Scope

CodeGraph supports over 40 programming languages and formats defined in `LANGUAGES` [src/types.ts:86-130](). Extraction is handled through a dual-engine architecture: a high-performance native Rust kernel and a WASM fallback layer using `web-tree-sitter` [src/extraction/grammars.ts:4-7](). Grammars are loaded lazily to minimize V8 memory pressure on large codebases [src/extraction/grammars.ts:5-7]().

Sources: [src/types.ts:86-130](), [src/extraction/grammars.ts:4-7]()

---

## Language Detection System

CodeGraph maps file extensions to language identifiers via `EXTENSION_MAP` [src/extraction/grammars.ts:59-174](). This map handles standard extensions as well as specialized dialects (such as `.ets` for ArkTS [src/extraction/grammars.ts:65-68](), `.xsjs` for SAP HANA JavaScript [src/extraction/grammars.ts:72-74](), and specialized COBOL/VB.NET/Erlang variants).

### Extension Mapping Table

| Extension(s) | Language | Notes / Dialect Handling |
|-------------|----------|--------------------------|
| `.ts`, `.tsx`, `.mts`, `.cts` | `typescript`, `tsx` | Includes ESM and CJS TypeScript extensions [src/extraction/grammars.ts:59-64]() |
| `.ets` | `arkts` | ArkTS (HarmonyOS/OpenHarmony) declarative UI superset [src/extraction/grammars.ts:65-68]() |
| `.js`, `.mjs`, `.cjs`, `.jsx` | `javascript`, `jsx` | Standard JS/JSX and server-side JS (`.xsjs`) [src/extraction/grammars.ts:69-75]() |
| `.cs` | `csharp` | Preprocessor directive blanking applied [src/extraction/languages/csharp.ts:26-33]() |
| `.java` | `java` | Lombok member synthesis supported [src/extraction/languages/java.ts:47-119]() |
| `.kt`, `.kts` | `kotlin` | Extension methods and property initializers [src/extraction/languages/kotlin.ts:32-89]() |
| `.metal` | `cpp` | Metal Shading Language with `[[attribute]]` pre-parse blanking [src/extraction/grammars.ts:134-136]() |
| `.cu`, `.cuh` | `cpp` | CUDA execution-space specifier handling [src/extraction/grammars.ts:138-143]() |
| `.cbl`, `.cob`, `.cpy` | `cobol` | Vendored grammar with custom patch for `EXEC` blocks and wide mode [docs/grammars/tree-sitter-cobol.md:1-45]() |
| `.vb` | `vbnet` | Trailing newline normalization and modifier scanning [src/extraction/grammars.ts:155-157]() |

Sources: [src/extraction/grammars.ts:59-174](), [src/extraction/languages/csharp.ts:26-33](), [src/extraction/languages/java.ts:47-119](), [src/extraction/languages/kotlin.ts:32-89](), [docs/grammars/tree-sitter-cobol.md:1-45]()

---

## Tree-sitter Grammar System and WASM Integration

The grammar loading layer (`src/extraction/grammars.ts`) maintains `WASM_GRAMMAR_FILES` mapping each supported `GrammarLanguage` to its corresponding `.wasm` file [src/extraction/grammars.ts:21-54](). Request-time parses and queries are guarded by `parseWithinBudget()` to prevent infinite loops in malformed source files or edge-case grammar hangs [src/extraction/parse-budget.ts:14-23]().

```mermaid
graph TB
    subgraph "LanguageDetection"
        FilePath["FilePath"]
        ExtMap["EXTENSION_MAP"]
        LangID["Language"]
    end

    subgraph "GrammarResolution"
        WasmMap["WASM_GRAMMAR_FILES"]
        LazyLoad["loadGrammarsForLanguages()"]
        WasmParser["Parser.init()"]
    end

    subgraph "SafeExecution"
        Budget["parseWithinBudget()"]
        TreeSitter["Parser.parse()"]
    end

    FilePath --> ExtMap
    ExtMap --> LangID
    LangID --> WasmMap
    WasmMap --> LazyLoad
    LazyLoad --> WasmParser
    WasmParser --> Budget
    Budget --> TreeSitter
```
**Diagram: Language Detection to WASM Parsing Flow**

Sources: [src/extraction/grammars.ts:21-54](), [src/extraction/parse-budget.ts:14-23]()

---

## Vendored Grammars and Patches: COBOL Example

Certain enterprise and legacy grammars require custom patches to correctly parse production codebases. For instance, the COBOL grammar (`src/extraction/wasm/tree-sitter-cobol.wasm`) is built from `yutaro-sakamoto/tree-sitter-cobol` with a patch addressing `EXEC` blocks, COPY replacing clauses, single-quote string continuation, and end-of-input sequence area handling [docs/grammars/tree-sitter-cobol.md:1-66]().

Sources: [docs/grammars/tree-sitter-cobol.md:1-66](), [src/extraction/wasm/tree-sitter-cobol.wasm:1-3]()

---

## Language-Specific Extraction Features

Extractors in `src/extraction/languages/` customize AST traversal to extract idiomatic language constructs.

### Kotlin Extension Functions and Properties
Kotlin extractors handle extension receivers, property initializers, and computed properties [src/extraction/languages/kotlin.ts:32-89](). `extractKotlinReturnType()` uses positional scanning following `function_value_parameters` to resolve chainable return types while ignoring `Unit` or `Nothing` [src/extraction/languages/kotlin.ts:32-58]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawKotlin["fun UserRepository.getToken(): String"]
        KotlinFile["UserRepository.kt"]
    end

    subgraph "ExtractionLogic"
        ParseKotlin["TreeSitterExtractor.parse()"]
        KotlinRet["extractKotlinReturnType()"]
    end

    subgraph "CodeEntitySpace"
        MethodNode["Node(kind:'method', name:'getToken')"]
        QualifiedName["Node.qualifiedName:'UserRepository::getToken'"]
        ContainsEdge["Edge(kind:'contains', from:'UserRepository')"]
    end

    RawKotlin --> KotlinFile
    KotlinFile --> ParseKotlin
    ParseKotlin --> KotlinRet
    KotlinRet --> MethodNode
    MethodNode --> QualifiedName
    MethodNode --> ContainsEdge
```
**Diagram: Kotlin Extension Function Extraction Flow**

Sources: [src/extraction/languages/kotlin.ts:32-58](), [src/types.ts:140-235]()

### Java Lombok Member Synthesis
Java extraction includes `synthesizeLombokMembers()` to handle annotations like `@Data`, `@Value`, `@Getter`, `@Setter`, and `@Builder` [src/extraction/languages/java.ts:99-141](). This generates virtual AST nodes for compile-time methods and fields (such as `getX()`, `setX()`, and `log`), ensuring static analysis and call graphs do not break [src/extraction/languages/java.ts:99-141]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        JavaSource["@Data public class Account { private String name; }"]
        JavaFile["Account.java"]
    end

    subgraph "ExtractionLogic"
        ParseJava["TreeSitterExtractor.parse()"]
        LombokSyn["synthesizeLombokMembers()"]
        GetterName["lombokGetterName('name')"]
    end

    subgraph "CodeEntitySpace"
        SynthMethod["Node(kind:'method', name:'getName')"]
        Decorators["Node.decorators:['lombok']"]
        ContainsEdge["Edge(kind:'contains', from:'Account')"]
    end

    JavaSource --> JavaFile
    JavaFile --> ParseJava
    ParseJava --> LombokSyn
    LombokSyn --> GetterName
    GetterName --> SynthMethod
    SynthMethod --> Decorators
    SynthMethod --> ContainsEdge
```
**Diagram: Java Lombok Synthesis Data Flow**

Sources: [src/extraction/languages/java.ts:99-141](), [src/types.ts:140-235]()

### C# Preprocessor Directives and Records
C# preprocessor directive blanking (`blankCsharpPreprocessorDirectives`) strips `#if`/`#endif` conditional compilation guards from enum member lists and class bodies while preserving byte offsets, preventing grammar parse errors [src/extraction/languages/csharp.ts:26-33](). Modern C# records (`record_declaration` and `record_struct_declaration`) are correctly mapped as classes or structs [src/extraction/languages/csharp.ts:68-79]().

Sources: [src/extraction/languages/csharp.ts:26-33](), [src/extraction/languages/csharp.ts:68-79]()

### TypeScript and JavaScript Class Expressions and Fields
TypeScript and JavaScript extractors classify class fields (`public_field_definition` / `field_definition`) as methods when their initializers are callable (arrow functions, function expressions, or HOF calls) and properties otherwise [src/extraction/languages/typescript.ts:29-52](). Named class expressions are fully indexed with their respective supertypes and member scopes [__tests__/js-class-expressions.test.ts:24-33]().

Sources: [src/extraction/languages/typescript.ts:29-52](), [src/extraction/languages/javascript.ts:5-103](), [__tests__/js-class-expressions.test.ts:24-33]()

---

# Page: Project Structure and Database

# Project Structure and Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/db-perf.test.ts](__tests__/db-perf.test.ts)
- [__tests__/foundation.test.ts](__tests__/foundation.test.ts)
- [__tests__/frontload-hook.test.ts](__tests__/frontload-hook.test.ts)
- [__tests__/mcp-unindexed.test.ts](__tests__/mcp-unindexed.test.ts)
- [__tests__/pr19-improvements.test.ts](__tests__/pr19-improvements.test.ts)
- [__tests__/schemaless-db-not-initialized.test.ts](__tests__/schemaless-db-not-initialized.test.ts)
- [__tests__/sync-import-binding-retry.test.ts](__tests__/sync-import-binding-retry.test.ts)
- [__tests__/sync-import-member-retry.test.ts](__tests__/sync-import-member-retry.test.ts)
- [__tests__/sync-python-import-binding-retry.test.ts](__tests__/sync-python-import-binding-retry.test.ts)
- [src/db/migrations.ts](src/db/migrations.ts)
- [src/db/reference-tail.ts](src/db/reference-tail.ts)
- [src/db/schema.sql](src/db/schema.sql)
- [src/directory.ts](src/directory.ts)

</details>



## Purpose and Scope

CodeGraph stores all project-specific intelligence—including source code symbols, inter-file relationships, full-text search indices, and resolution states—locally within the project tree. This section details how the data directory is managed, how the SQLite schema is structured and migrated, how database connections are optimized, and how incremental sync updates the graph without full re-indexing.

Sources: [src/directory.ts:1-123]()

---

## The .codegraph Directory and Environment Isolation

Every CodeGraph-initialized project contains a local data directory at its root [src/directory.ts:1-15](). By default, this directory is named `.codegraph/`, but its name can be customized via the `CODEGRAPH_DIR` environment variable [src/directory.ts:44-65]().

### Directory Layout and Cross-Environment Safety

When multiple environments share a working tree (most notably Windows-native and WSL accessing the same mount), sharing a single `.codegraph/` directory can cause SQLite file locking failures or permission conflicts over the 9p/DrvFs bridge [src/directory.ts:31-36]() (issue #995). CodeGraph addresses this via environment overrides and WSL-specific directory selection:

- **`CODEGRAPH_DIR` Override:** If set, `codeGraphDirName()` validates that the override is a plain path segment (no path separators, no `..`, not absolute) and uses it [src/directory.ts:44-65]().
- **WSL Windows Drive Detection:** For projects located on Windows drives under WSL without an explicit `CODEGRAPH_DIR`, `codeGraphDirNameFor()` checks for `.codegraph-wsl/` or an existing `.codegraph/codegraph.db` to prevent cross-environment corruption [src/directory.ts:107-116]().

### Directory Structure Diagram

```mermaid
graph TD
    ProjectRoot["ProjectRoot"] --> CodeGraphDir["CodeGraphDir"]
    CodeGraphDir --> DB["codegraph.db"]
    CodeGraphDir --> DBWal["codegraph.db-wal"]
    CodeGraphDir --> DBShm["codegraph.db-shm"]
    CodeGraphDir --> GitIgnore[".gitignore"]
    CodeGraphDir --> LockFile["codegraph.lock"]

    DB -.->|"SQLite WAL mode"| DBWal
    DB -.->|"Shared memory"| DBShm

    subgraph "Files"
    CodeGraphDir
    DB
    DBWal
    DBShm
    GitIgnore
    LockFile
    end
```

Sources: [src/directory.ts:4-122](), [__tests__/foundation.test.ts:58-71]()

---

## SQLite Database Schema and Migrations

CodeGraph utilizes SQLite (`node:sqlite` DatabaseSync) as its primary storage engine, configured for concurrent reads and writes using Write-Ahead Logging (WAL) [src/db/migrations.ts:1-15]().

### Schema Architecture

```mermaid
erDiagram
    nodes {
        TEXT id PK
        TEXT kind
        TEXT name
        TEXT qualified_name
        TEXT file_path
        TEXT language
        INTEGER start_line
        INTEGER end_line
        INTEGER start_column
        INTEGER end_column
        TEXT docstring
        TEXT signature
        TEXT visibility
        INTEGER is_exported
        INTEGER is_async
        INTEGER is_static
        INTEGER is_abstract
        TEXT decorators
        TEXT type_parameters
        TEXT return_type
        INTEGER updated_at
    }

    edges {
        INTEGER id PK AUTOINCREMENT
        TEXT source FK
        TEXT target FK
        TEXT kind
        TEXT metadata
        INTEGER line
        INTEGER col
        TEXT provenance
    }

    files {
        TEXT path PK
        TEXT content_hash
        TEXT language
        INTEGER size
        INTEGER modified_at
        INTEGER indexed_at
        INTEGER node_count
        TEXT errors
        INTEGER generated
    }

    unresolved_refs {
        INTEGER id PK AUTOINCREMENT
        TEXT from_node_id FK
        TEXT reference_name
        TEXT reference_kind
        INTEGER line
        INTEGER col
        TEXT candidates
        TEXT file_path
        TEXT language
        TEXT status
        TEXT name_tail
    }

    name_segment_vocab {
        TEXT segment PK
        TEXT name PK
    }

    nodes_fts {
        TEXT id
        TEXT name
        TEXT qualified_name
        TEXT docstring
        TEXT signature
    }

    edges }o--|| nodes : "source"
    edges }o--|| nodes : "target"
    unresolved_refs }o--|| nodes : "from_node_id"
    nodes ||--o{ nodes_fts : "indexed_in"
```

Sources: [src/db/schema.sql:1-160](), [src/db/migrations.ts:1-160]()

### Core Table Definitions

1. **`nodes`**: Stores extracted code symbols (functions, classes, variables, etc.) along with location bounds, signatures, export flags, and `return_type` for receiver-type inference [src/db/schema.sql:20-42]().
2. **`edges`**: Encodes directed relationships between nodes (`source` to `target`) with metadata and provenance. The unique index `idx_edges_identity` on `(source, target, kind, line, col)` enables `INSERT OR IGNORE` to safely deduplicate identical edge writes [src/db/schema.sql:45-56](), [src/db/migrations.ts:82-102]().
3. **`files`**: Tracks file modification states, content hashes, size, and generated-file verdicts (`generated`) used during result ranking [src/db/schema.sql:67-77]().
4. **`unresolved_refs`**: Records cross-file references that could not be immediately resolved. It supports a lifecycle (`pending`, `failed`) and maintains `name_tail` segments so background synchronization passes can retry them when new files are added [src/db/schema.sql:88-101](), [src/db/migrations.ts:123-152]().
5. **`name_segment_vocab`**: Materializes lowercased identifier segments (e.g., `OrderStateMachine` broken into `order`, `state`, `machine`) to support natural language prompt gating [src/db/schema.sql:158-162](), [src/db/migrations.ts:104-121]().

Sources: [src/db/schema.sql:20-162](), [src/db/migrations.ts:30-155]()

### Migration Versioning

Schema changes are managed programmatically via `CURRENT_SCHEMA_VERSION` (currently set to `16`) and an ordered array of migration definitions [src/db/migrations.ts:13-30](). Each migration defines an `up()` function applied sequentially inside transactions when opening an older database [src/db/migrations.ts:18-22]().

Sources: [src/db/migrations.ts:1-40]()

---

## Data Flow: Natural Language to Code Entity Space

CodeGraph bridges natural language queries to precise code symbols by combining materialized vocabulary segment indices with FTS5 virtual tables and graph traversal paths.

### Data Flow Diagram: Natural Language to Code Entity Space

```mermaid
graph LR
    NLQuery["UserQuery(NaturalLanguage)"] -->|"SegmentParsing"| VocabLookup["name_segment_vocab"]
    NLQuery -->|"FullTextSearch"| FTSLookup["nodes_fts(FTS5)"]
    
    VocabLookup -->|"MatchSubstring"| CodeNodes["nodes(CodeSymbols)"]
    FTSLookup -->|"JoinOnRowid"| CodeNodes
    
    CodeNodes -->|"TraversalAndExpansion"| CodeEdges["edges(Relationships)"]
    CodeEdges -->|"ImpactAndCallGraph"| TargetEntity["TargetCodeEntity"]

    subgraph "NaturalLanguageSpace"
    NLQuery
    end

    subgraph "CodeEntitySpace"
    CodeNodes
    CodeEdges
    TargetEntity
    end
```

Sources: [src/db/schema.sql:116-162](), [src/db/migrations.ts:104-121]()

---

## Incremental Sync, File Tracking, and Reference Retries

CodeGraph maintains graph freshness through an incremental sync engine that processes modified files, updates nodes/edges via cascade deletions, and retries failed cross-file references.

### Reference Tail Resolution (`reference-tail.ts`)
When references fail to resolve during initial extraction, they are parked in `unresolved_refs` with a `name_tail` derived via `referenceNameTail()` [src/db/reference-tail.ts:40-60](). This function extracts the search key for dotted references, imports, modules, and file paths (e.g., `snippets/price.liquid` mapped to `price.liquid`), allowing subsequent file additions to instantly link pending edges [src/db/reference-tail.ts:40-131](), [__tests__/sync-import-binding-retry.test.ts:1-29]().

Sources: [src/db/reference-tail.ts:40-131](), [__tests__/sync-import-binding-retry.test.ts:1-30]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [__tests__/cli-cycles.test.ts](__tests__/cli-cycles.test.ts)
- [__tests__/cli-implementations.test.ts](__tests__/cli-implementations.test.ts)
- [__tests__/file-cycles.test.ts](__tests__/file-cycles.test.ts)
- [__tests__/local-only-gitignore.test.ts](__tests__/local-only-gitignore.test.ts)
- [__tests__/read-commands-during-rebuild.test.ts](__tests__/read-commands-during-rebuild.test.ts)
- [site/src/content/docs/reference/cli.md](site/src/content/docs/reference/cli.md)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/graph/file-cycles.ts](src/graph/file-cycles.ts)
- [src/graph/queries.ts](src/graph/queries.ts)
- [src/graph/test-code.ts](src/graph/test-code.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



This page provides comprehensive documentation for the `codegraph` command-line interface. The CLI is the primary user-facing tool for managing CodeGraph projects, running manual and incremental indexing, executing graph queries, and coordinating background server processes for AI agent integration. As a parent page, this overview covers general architecture and command groups; for detailed technical specifications and deep-dive usage, consult the linked child pages: [Project Management Commands](#4.1), [Indexing Commands](#4.2), [Query Commands](#4.3), and [Server and Hook Commands](#4.4) [src/bin/codegraph.ts:3-27]().

## CLI Architecture and Command Routing

The CodeGraph CLI is implemented as a Commander.js application [src/bin/codegraph.ts:51-53]() that routes incoming terminal inputs to core subsystem classes such as `CodeGraph` [src/index.ts:140-150]() and `ExtractionOrchestrator` [src/extraction/index.ts:2-5](). When invoked with no arguments, it launches the interactive multi-agent installer script [src/bin/codegraph.ts:7-9](). Otherwise, it parses arguments, resolves project roots, and executes the target action.

Title: CLI Command Routing and Subsystem Mapping
```mermaid
graph TB
    CLIEntry["User Input: codegraph CLI<br/>(src/bin/codegraph.ts)"]
    NoArgs{"Arguments empty?"}
    Installer["Interactive Installer<br/>(src/bin/codegraph.ts)"]
    Commander["Commander Router<br/>(src/bin/codegraph.ts)"]
    
    subgraph "Natural Language & Command Space"
        InitIntent["Initialize Project"]
        IndexIntent["Build / Sync Index"]
        QueryIntent["Query Code Graph"]
        ServerIntent["Daemon & MCP Server"]
    end
    
    subgraph "Code Entity Space"
        CodeGraphClass["CodeGraph Class<br/>(src/index.ts)"]
        Orchestrator["ExtractionOrchestrator<br/>(src/extraction/index.ts)"]
        Queries["QueryBuilder<br/>(src/db/queries.ts)"]
        ServerHandle["MCPServer / UI Server<br/>(src/lazy-engine.ts)"]
    end

    CLIEntry --> NoArgs
    NoArgs -->|"Yes"| Installer
    NoArgs -->|"No"| Commander
    
    Commander --> InitIntent --> CodeGraphClass
    Commander --> IndexIntent --> Orchestrator
    Commander --> QueryIntent --> Queries
    Commander --> ServerIntent --> ServerHandle
```

Sources: [src/bin/codegraph.ts:1-55](), [src/index.ts:140-155](), [src/extraction/index.ts:1-35]()

## Command Groups Overview

The CLI functionality is partitioned into four major command groups, detailed in their respective child pages:

### Project Management Commands (#4.1)
Covers initialization and metadata checks for local repositories. This group includes `codegraph init` (which sets up the `.codegraph/` directory and bootstraps the SQLite database), `codegraph uninit` (which tears down project configurations), and `codegraph status` (which reports node counts, index health, and staleness) [src/bin/codegraph.ts:11-16]().
* For details, see [Project Management Commands](#4.1).

### Indexing Commands (#4.2)
Manages full and incremental code graph generation. Commands include `codegraph index` (force re-indexing of all source files), `codegraph sync` (incremental updates reconciling file mutations since the last run), and `codegraph upgrade` (in-place binary or package updates) [src/bin/codegraph.ts:13-27]().
* For details, see [Indexing Commands](#4.2).

### Query Commands (#4.3)
Provides direct inspection of the knowledge graph via the terminal. Commands include `codegraph query` (FTS5 and identifier segment searches), `codegraph files` (file layout discovery), `codegraph node` (symbol lookup), and `codegraph context` (task-specific context extraction) [src/bin/codegraph.ts:16-23]().
* For details, see [Query Commands](#4.3).

### Server and Hook Commands (#4.4)
Handles background daemons, MCP protocol servers, and synchronization hooks used by AI coding assistants. This group includes `codegraph serve`, `codegraph mark-dirty`, `codegraph sync-if-dirty`, `codegraph ui`, and `codegraph unlock` [src/bin/codegraph.ts:24-26]().
* For details, see [Server and Hook Commands](#4.4).

Sources: [src/bin/codegraph.ts:8-27]()

## Runtime Safety, Path Resolution, and Supervision

Before executing any subcommand, the CLI enforces strict safety guards, including checks against unsupported Node.js versions (blocking Node 25.x due to V8 WASM JIT issues) and applying runtime flags [src/bin/codegraph.ts:110-125](). 

Path resolution uses `findNearestCodeGraphRoot()` to traverse upwards from the current working directory until an initialized `.codegraph` store is located [src/bin/codegraph.ts:54](), [src/directory.ts:35-50]().

Title: Project Root Discovery and Database Initialization Flow
```mermaid
graph TD
    CLIInvoke["CLI Command Invocation<br/>(src/bin/codegraph.ts)"]
    FindRoot["findNearestCodeGraphRoot()<br/>(src/directory.ts)"]
    CheckPath{"Path contains<br/>.codegraph/ dir?"}
    WalkUp["Traverse to parent directory"]
    ValidRoot["Resolved Project Root"]
    OpenDb["DatabaseConnection.open()<br/>(src/db/sqlite-adapter.ts)"]
    
    CLIInvoke --> FindRoot
    FindRoot --> CheckPath
    CheckPath -->|"No"| WalkUp --> CheckPath
    CheckPath -->|"Yes"| ValidRoot --> OpenDb
```

Sources: [src/bin/codegraph.ts:110-125](), [src/directory.ts:35-50](), [src/db/sqlite-adapter.ts:1-20]()

---

# Page: Project Management Commands

# Project Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-cycles.test.ts](__tests__/cli-cycles.test.ts)
- [__tests__/cli-implementations.test.ts](__tests__/cli-implementations.test.ts)
- [__tests__/file-cycles.test.ts](__tests__/file-cycles.test.ts)
- [__tests__/installer-targets.test.ts](__tests__/installer-targets.test.ts)
- [__tests__/installer.test.ts](__tests__/installer.test.ts)
- [__tests__/local-only-gitignore.test.ts](__tests__/local-only-gitignore.test.ts)
- [__tests__/read-commands-during-rebuild.test.ts](__tests__/read-commands-during-rebuild.test.ts)
- [site/src/content/docs/reference/cli.md](site/src/content/docs/reference/cli.md)
- [src/graph/file-cycles.ts](src/graph/file-cycles.ts)
- [src/graph/queries.ts](src/graph/queries.ts)
- [src/graph/test-code.ts](src/graph/test-code.ts)
- [src/installer/config-writer.ts](src/installer/config-writer.ts)
- [src/installer/index.ts](src/installer/index.ts)
- [src/installer/instructions-template.ts](src/installer/instructions-template.ts)
- [src/installer/targets/claude.ts](src/installer/targets/claude.ts)
- [src/installer/targets/codex.ts](src/installer/targets/codex.ts)
- [src/installer/targets/gemini.ts](src/installer/targets/gemini.ts)
- [src/installer/targets/hermes.ts](src/installer/targets/hermes.ts)
- [src/installer/targets/opencode.ts](src/installer/targets/opencode.ts)
- [src/installer/targets/registry.ts](src/installer/targets/registry.ts)
- [src/installer/targets/shared.ts](src/installer/targets/shared.ts)
- [src/installer/targets/types.ts](src/installer/targets/types.ts)

</details>



This page documents the CLI commands that manage the lifecycle of CodeGraph projects: `init`, `uninit`, and `status`. These commands control project initialization, uninitialization, and inspection of CodeGraph's local index state within the `.codegraph/` directory structure.

---

## Command Overview and Architecture

CodeGraph project management commands translate user intentions entered via the CLI into filesystem, directory validation, and database operations managed by the core CLI router and directory utility modules.

Title: "CLI Project Management Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Init["codegraph_init"]
        NL_Status["codegraph_status"]
        NL_Uninit["codegraph_uninit"]
    end

    subgraph "CodeEntitySpace"
        CLI_Entry["src/bin/codegraph.ts"]
        Dir_Check["src/directory.ts:isInitialized"]
        Dir_Root["src/directory.ts:getCodeGraphDir"]
        Safe_Check["src/directory.ts:unsafeIndexRootReason"]
        CG_Class["src/index.ts:CodeGraph"]
    end

    NL_Init --> CLI_Entry
    NL_Status --> CLI_Entry
    NL_Uninit --> CLI_Entry

    CLI_Entry --> Safe_Check
    CLI_Entry --> Dir_Check
    CLI_Entry --> Dir_Root
    CLI_Entry --> CG_Class
```
Sources: [src/bin/codegraph.ts:11-25](), [src/directory.ts:85-156](), [src/index.ts:149-183]()

---

## Project Lifecycle Flow

The lifecycle of a CodeGraph project transitions through uninitialized, initialized, and synchronized states as managed by CLI commands.

Title: "Project Lifecycle State Machine"
```mermaid
stateDiagram-v2
    state "UninitializedState" as Uninit {
        [*] --> NewDir: "New directory"
    }
    
    state "InitializedState" as Init {
        [*] --> EmptyIndex: "CodeGraph.initSync"
        EmptyIndex --> Indexed: "codegraph_init_index"
        Indexed --> Stale: "Files modified"
        Stale --> Indexed: "CodeGraph.sync"
    }

    Uninit --> Init: "codegraph_init"
    Init --> Uninit: "codegraph_uninit"
```
Sources: [src/bin/codegraph.ts:11-25](), [src/directory.ts:85-101](), [src/index.ts:149-183]()

---

## codegraph init

### Purpose
The `init` command creates the local `.codegraph/` directory and initializes the SQLite database schema. It guards against unsafe execution paths (such as the system root or user home directory) using `unsafeIndexRootReason()` [src/directory.ts:126-156]().

Sources: [src/bin/codegraph.ts:11-15](), [src/directory.ts:126-200]()

### Syntax and Implementation Mapping

Title: "Init Command Mapping to Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CmdInit["codegraph_init"]
    end

    subgraph "CodeEntitySpace"
        Parse["src/bin/codegraph.ts"]
        Safety["src/directory.ts:unsafeIndexRootReason"]
        DirCreate["src/directory.ts:getCodeGraphDir"]
        DBInit["src/index.ts:CodeGraph.initSync"]
    end

    CmdInit --> Parse
    Parse --> Safety
    Safety --> DirCreate
    DirCreate --> DBInit
```
Sources: [src/bin/codegraph.ts:11-15](), [src/directory.ts:126-200](), [src/index.ts:149-183]()

### Created File Layout
| Path | Description |
|:---|:---|
| `.codegraph/` | Local metadata and index root directory [src/directory.ts:35-56]() |
| `.codegraph/codegraph.db` | SQLite database storing nodes, edges, and file records |
| `.codegraph/.gitignore` | Local exclusion rules ignoring generated index contents [src/directory.ts:192-198]() |

Sources: [src/directory.ts:35-56](), [src/directory.ts:192-198]()

---

## codegraph uninit

### Purpose
The `uninit` command tears down CodeGraph metadata by deleting the `.codegraph/` directory for a project. It verifies initialization state via `isInitialized()` before invoking removal routines.

Sources: [src/bin/codegraph.ts:11-15](), [src/directory.ts:93-101]()

### Execution Flow
1. Validates that the target path contains an active `.codegraph/` directory using `isInitialized()`.
2. Prompts for user confirmation via interactive prompts unless forced.
3. Recursively deletes the `.codegraph/` directory from disk.

Sources: [src/bin/codegraph.ts:11-15](), [src/directory.ts:93-101]()

---

## codegraph status

### Purpose
The `status` command inspects the SQLite database underlying the project knowledge graph, outputting metrics such as total nodes, edges, storage size, index freshness, and index health (including parse errors and missing symbols per issues `#2336` and `#2335`) [__tests__/status-index-health.test.ts:1-164]().

Sources: [src/bin/codegraph.ts:15](), [__tests__/status-index-health.test.ts:1-164]()

### Health Inspection and Metrics Flow

Title: "Status Inspection Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Status["codegraph_status_json"]
    end

    subgraph "CodeEntitySpace"
        CLI_Status["src/bin/codegraph.ts"]
        InitCheck["src/directory.ts:isInitialized"]
        HealthCheck["__tests__/status-index-health.test.ts"]
    end

    NL_Status --> CLI_Status
    CLI_Status --> InitCheck
    CLI_Status --> HealthCheck
```
Sources: [src/bin/codegraph.ts:15](), [src/directory.ts:93-101](), [__tests__/status-index-health.test.ts:80-164]()

### Metrics Collected
- **Initialization State**: Verified via `isInitialized()` [src/directory.ts:93-101]().
- **Node & Edge Counts**: Queried from the SQLite database tables.
- **Files with Parse Errors**: Identifies files where parsing failed (e.g., merge conflict markers or syntax issues) [__tests__/status-index-health.test.ts:108-124]().
- **Files Needing Reindex**: Detects rows stored without their associated symbols, prompting a `codegraph sync` [__tests__/status-index-health.test.ts:141-151]().
- **JSON Output**: Supported via `--json` flags for CI and script integration [__tests__/status-index-health.test.ts:87-90]().

Sources: [src/directory.ts:93-101](), [__tests__/status-index-health.test.ts:75-164]()

---

## Project Path Resolution

Commands automatically traverse parent directories using `findNearestCodeGraphRoot()` to locate the nearest `.codegraph/` directory, allowing seamless execution from any nested subdirectory within a repository.

Sources: [src/directory.ts:158-177]()

---

# Page: Indexing Commands

# Indexing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-no-color.test.ts](__tests__/cli-no-color.test.ts)
- [__tests__/cli-sync.test.ts](__tests__/cli-sync.test.ts)
- [__tests__/concurrent-locking.test.ts](__tests__/concurrent-locking.test.ts)
- [__tests__/git-hooks.test.ts](__tests__/git-hooks.test.ts)
- [__tests__/glyphs.test.ts](__tests__/glyphs.test.ts)
- [__tests__/install-ps1-version.test.ts](__tests__/install-ps1-version.test.ts)
- [__tests__/install-sh-prune.test.ts](__tests__/install-sh-prune.test.ts)
- [__tests__/installer-links-simulated.test.ts](__tests__/installer-links-simulated.test.ts)
- [__tests__/mcp-staleness-banner.test.ts](__tests__/mcp-staleness-banner.test.ts)
- [__tests__/node-sqlite-backend.test.ts](__tests__/node-sqlite-backend.test.ts)
- [__tests__/node-version-check.test.ts](__tests__/node-version-check.test.ts)
- [__tests__/status-during-rebuild.test.ts](__tests__/status-during-rebuild.test.ts)
- [__tests__/subprocess-timeouts.test.ts](__tests__/subprocess-timeouts.test.ts)
- [__tests__/sync.test.ts](__tests__/sync.test.ts)
- [__tests__/upgrade.test.ts](__tests__/upgrade.test.ts)
- [__tests__/watcher.test.ts](__tests__/watcher.test.ts)
- [install.ps1](install.ps1)
- [install.sh](install.sh)
- [src/bin/node-version-check.ts](src/bin/node-version-check.ts)
- [src/installer/targets/copilot-cli.ts](src/installer/targets/copilot-cli.ts)
- [src/sync/git-hooks.ts](src/sync/git-hooks.ts)
- [src/sync/index.ts](src/sync/index.ts)
- [src/sync/watcher.ts](src/sync/watcher.ts)
- [src/ui/color.ts](src/ui/color.ts)
- [src/ui/glyphs.ts](src/ui/glyphs.ts)
- [src/ui/shimmer-progress.ts](src/ui/shimmer-progress.ts)
- [src/ui/shimmer-worker.ts](src/ui/shimmer-worker.ts)
- [src/ui/types.ts](src/ui/types.ts)
- [src/upgrade/index.ts](src/upgrade/index.ts)

</details>



This page documents the indexing and synchronization commands in CodeGraph: `codegraph index`, `codegraph sync`, and `codegraph upgrade`. These commands drive the extraction pipeline, manage incremental synchronization, handle progress reporting via the shimmer UI, and support self-updates across different installation methods.

---

## Overview

CodeGraph provides three main commands for building and maintaining the knowledge graph:
- **`codegraph index`**: Executes a full parse of all project files, building the knowledge graph from scratch [src/bin/codegraph.ts:13-13]().
- **`codegraph sync`**: Executes incremental updates, processing only modified, added, or deleted files [src/bin/codegraph.ts:14-14]().
- **`codegraph upgrade`**: Upgrades the CLI installation depending on how CodeGraph was installed [src/bin/codegraph.ts:23-23](), [src/upgrade/index.ts:1-35]().

Sources: [src/bin/codegraph.ts:11-30](), [src/upgrade/index.ts:1-35]()

---

## Command Architecture and Extraction Pipeline

The CLI entry point coordinates with the core engine and worker pools to parse source files and persist entities into SQLite.

**Diagram 1: Natural Language Space to Code Entity Space — Extraction & Progress Data Flow**
```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space: Index & Sync Commands"]
        A["Full Project Indexing"] --> B["Incremental File Sync"]
        B --> C["Progress Feedback & Animation"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        IndexCmd["codegraph index -> src/bin/codegraph.ts"]
        SyncCmd["codegraph sync -> src/bin/codegraph.ts"]
        IndexAll["CodeGraph.indexAll() -> src/index.ts"]
        SyncMethod["CodeGraph.sync() -> src/index.ts"]
        Scanner["getGitVisibleFiles() -> src/extraction/index.ts"]
        WorkerPool["ParseWorkerPool -> src/extraction/parse-pool.ts"]
        Shimmer["createShimmerProgress() -> src/ui/shimmer-progress.ts"]
        Worker["shimmer-worker.js -> src/ui/shimmer-worker.ts"]
        QB["QueryBuilder -> src/db/queries.ts"]
        DB[("codegraph.db -> SQLite")]
    end

    A --> IndexCmd
    B --> SyncCmd
    C --> Shimmer
    IndexCmd --> IndexAll
    SyncCmd --> SyncMethod
    IndexAll --> Scanner
    SyncMethod --> Scanner
    Scanner --> WorkerPool
    WorkerPool --> QB
    QB --> DB
    Shimmer -->|"worker.postMessage()"| Worker
```
Sources: [src/bin/codegraph.ts:11-30](), [src/extraction/index.ts:39-75](), [src/index.ts:139-173](), [src/ui/shimmer-progress.ts:25-129](), [src/ui/shimmer-worker.ts:1-134]()

---

## Progress Reporting and Shimmer UI

During heavy extraction phases, CodeGraph provides interactive progress feedback using `createShimmerProgress` [src/ui/shimmer-progress.ts:25-129]() and a dedicated worker thread `shimmer-worker.ts` [src/ui/shimmer-worker.ts:1-134]().

### Phases
The progress reporter tracks five distinct phases defined in `PHASE_NAMES`:
1. `scanning`: Scanning files
2. `parsing`: Parsing code
3. `storing`: Storing data
4. `resolving`: Resolving refs
5. `linking`: Linking dynamic dispatch [src/ui/shimmer-progress.ts:6-12]()

### Implementation Details
- **TTY Detection**: If `process.stdout.isTTY` is true, CodeGraph spawns `shimmer-worker.js` via `worker_threads` [src/ui/shimmer-progress.ts:28-71]().
- **Direct System Calls**: The shimmer worker writes directly to file descriptor 1 (`writeSync(1, ...)`), bypassing Node's event loop congestion if the main thread is blocked on SQLite operations [src/ui/shimmer-worker.ts:6-21]().
- **Non-TTY Fallback**: When redirected or in CI (`process.stdout.isTTY !== true`), it falls back to `createPlainProgress`, emitting one plain line per phase [src/ui/shimmer-progress.ts:28-30](), [src/ui/shimmer-progress.ts:136-151]().

**Progress Reporting Architecture**
```mermaid
flowchart TB
    subgraph Main_Thread ["Main Thread"]
        CP["createShimmerProgress() -> src/ui/shimmer-progress.ts"]
        CB["onProgress(progress: IndexProgress)"]
        Print["printPhaseDone()"]
    end

    subgraph Worker_Thread ["Worker Thread"]
        SW["shimmer-worker.js -> src/ui/shimmer-worker.ts"]
        WS["writeSync(1, ...) -> fd 1"]
    end

    CP -->|"worker.postMessage()"| SW
    CB -->|"Updates state"| SW
    SW -->|"Renders frame"| WS
    CP -->|"Phase transition"| Print
```
Sources: [src/ui/shimmer-progress.ts:1-151](), [src/ui/shimmer-worker.ts:1-134]()

---

## The `index` Command

### Syntax and Options
```bash
codegraph index [path] [options]
```
- `--force` (`-f`): Clears the existing database index and rebuilds from scratch [src/bin/codegraph.ts:354-354]().
- `--verbose` (`-v`): Enables verbose logging and detailed output [src/bin/codegraph.ts:355-355]().

### Execution Flow
1. Scans project files using `getGitVisibleFiles()` or file system traversal [src/extraction/index.ts:180-202]().
2. Dispatches file contents in batches to worker threads running Tree-sitter parsers [src/extraction/index.ts:24-24]().
3. Inserts nodes and edges into SQLite via `QueryBuilder` [src/extraction/index.ts:23-23](), [src/db/queries.ts:214-226]().

Sources: [src/extraction/index.ts:43-74](), [src/bin/codegraph.ts:350-417](), [src/db/queries.ts:214-226]()

---

## The `sync` Command and Incremental Updates

### Syntax
```bash
codegraph sync [path] [options]
```

### Change Detection, Locking, and Sync Logic
The `sync` command invokes `CodeGraph.sync()` [src/index.ts:52-52]() to perform incremental updates:
1. **Git Status Check**: Executes `git status --porcelain` to quickly identify added, modified, or removed files [src/extraction/index.ts:205-230]().
2. **Content Hashing**: Compares SHA256 content hashes against the stored records in the `files` table [src/extraction/index.ts:138-140]().
3. **Lock Protection**: If the project database is locked by another writer, sync operations throw `LockUnavailableError` or retry based on configuration [__tests__/sync.test.ts:128-150](), [src/sync/watcher.ts:46-50]().
4. **File Watcher Integration**: The `FileWatcher` class in `src/sync/watcher.ts` monitors file system changes using native `fs.watch` (recursive on macOS/Windows, per-directory inotify on Linux) with adaptive debouncing (`QUICK_SYNC_MAX_PENDING`, `SCOPED_SYNC_MAX_PENDING`) [src/sync/watcher.ts:1-80]().

**Diagram 2: Natural Language Space to Code Entity Space — File Watcher & Incremental Sync**
```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space: File Change & Auto-Sync"]
        FS_Event["File System Event (Save/Create/Delete)"] --> Watcher_Detect["Detect File Change"]
        Watcher_Detect --> Debounce_Check["Adaptive Debounce & Coalescing"]
        Debounce_Check --> Sync_Execution["Execute Incremental Update"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        FSWatch["fs.watch -> src/sync/watcher.ts"]
        WatcherClass["FileWatcher -> src/sync/watcher.ts"]
        PendingSet["pendingFiles Map"]
        SyncCall["CodeGraph.sync() -> src/index.ts"]
        LockCheck["LockUnavailableError -> src/sync/watcher.ts"]
        Parser["extraction pipeline -> src/extraction/index.ts"]
    end

    FS_Event --> FSWatch
    FSWatch --> WatcherClass
    WatcherClass --> PendingSet
    PendingSet --> SyncCall
    SyncCall --> LockCheck
    SyncCall --> Parser
```
Sources: [src/extraction/index.ts:111-280](), [src/bin/codegraph.ts:419-477](), [src/sync/watcher.ts:1-80](), [__tests__/sync.test.ts:128-178]()

---

## The `upgrade` Command

### Syntax
```bash
codegraph upgrade [version] [--check]
```

### Installation Method Detection
`detectInstallMethod` in `src/upgrade/index.ts` determines how CodeGraph was installed by inspecting the running module's filename and path structure [src/upgrade/index.ts:97-146]():
- **Bundle**: Detected by checking for a vendored `node` binary and launcher script relative to the bundle root [src/upgrade/index.ts:130-137](). Unix re-runs `install.sh` [install.sh:1-151](); Windows uses `install.ps1` and `Install-CodeGraphFiles` to rename locked files aside safely [install.ps1:18-90]().
- **NPM**: Detected when running inside a `node_modules` directory (`scope: 'global'` or `'local'`), shelling out to npm [src/upgrade/index.ts:123-127]().
- **NPX**: Detected via `_npx` cache paths [src/upgrade/index.ts:119-121]().
- **Source**: Detected via sibling `package.json` and `.git` directories [src/upgrade/index.ts:139-143]().

Sources: [src/upgrade/index.ts:1-159](), [install.sh:1-151](), [install.ps1:1-132]()

---

# Page: Query Commands

# Query Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/adaptive-explore-sizing.test.ts](__tests__/adaptive-explore-sizing.test.ts)
- [__tests__/cli-cycles.test.ts](__tests__/cli-cycles.test.ts)
- [__tests__/cli-files-test-classification.test.ts](__tests__/cli-files-test-classification.test.ts)
- [__tests__/cli-implementations.test.ts](__tests__/cli-implementations.test.ts)
- [__tests__/cli-node-command.test.ts](__tests__/cli-node-command.test.ts)
- [__tests__/explore-corroboration-ranking.test.ts](__tests__/explore-corroboration-ranking.test.ts)
- [__tests__/explore-synth-constant-endpoints.test.ts](__tests__/explore-synth-constant-endpoints.test.ts)
- [__tests__/file-cycles.test.ts](__tests__/file-cycles.test.ts)
- [__tests__/local-only-gitignore.test.ts](__tests__/local-only-gitignore.test.ts)
- [__tests__/node-file-view.test.ts](__tests__/node-file-view.test.ts)
- [__tests__/owning-package.test.ts](__tests__/owning-package.test.ts)
- [__tests__/read-commands-during-rebuild.test.ts](__tests__/read-commands-during-rebuild.test.ts)
- [site/src/content/docs/reference/cli.md](site/src/content/docs/reference/cli.md)
- [src/graph/file-cycles.ts](src/graph/file-cycles.ts)
- [src/graph/owning-package.ts](src/graph/owning-package.ts)
- [src/graph/queries.ts](src/graph/queries.ts)
- [src/graph/test-code.ts](src/graph/test-code.ts)

</details>



## Purpose and Scope

This page documents the CLI commands for exploring and querying the CodeGraph knowledge graph: `codegraph query`, `codegraph files`, `codegraph node`, `codegraph context`, `codegraph callers`, `codegraph callees`, `codegraph impact`, `codegraph implementations`, `codegraph cycles`, and `codegraph affected` [site/src/content/docs/reference/cli.md:17-31](). These commands provide interactive access to indexed code symbols, file structures, package boundaries, type hierarchies, and task-specific context without requiring direct MCP server integration.

For programmatic query facades, see `[src/graph/queries.ts:15-33]()`. For CLI reference specifications, see `[site/src/content/docs/reference/cli.md:17-31]()`.

Sources: `[site/src/content/docs/reference/cli.md:17-31]()`, `[src/graph/queries.ts:15-33]()`

---

## Overview of Query Commands

The query commands provide distinct interfaces for inspecting indexed code assets and relationships:

| Command | Purpose | Primary Use Case | Output Format |
|---------|---------|------------------|---------------|
| `query <search>` | Search for code symbols by name | Finding functions, classes, or specific identifiers | Matching nodes with scores |
| `files` | Explore project file structure | Understanding directory layout and test classification | Tree, flat, grouped, or package format |
| `node <symbol/file>` | Inspect a specific node or read a file | Symbol details, location, or Read-parity file view | Source text with line numbers or metadata |
| `context <task>` | Build task-specific context | Gathering relevant code for analysis | Markdown or JSON code blocks |
| `callers <symbol>`| Find what calls a function | Impact analysis and call graph exploration | List of calling nodes |
| `callees <symbol>`| Find what a function calls | Dependency and implementation exploration | List of called nodes |
| `impact <symbol>` | Analyze affected code | Assessing blast radius of changes | Graph of affected symbols |
| `implementations`| List trait or interface implementors | Exploring type hierarchies and mocks | Implementations with test markers |

All commands require an initialized CodeGraph project containing a `.codegraph/` metadata store [site/src/content/docs/reference/cli.md:37-39](). They open the underlying database in read-only mode to prevent write conflicts or accidental schema mutations [__tests__/read-commands-during-rebuild.test.ts:8-10]().

Sources: `[site/src/content/docs/reference/cli.md:17-31]`, `[__tests__/read-commands-during-rebuild.test.ts:8-10]()`

---

## Command Execution Flow

Title: "Query Command Execution Architecture"
```mermaid
flowchart TD
    CLI["CLIEntry"] --> Resolve["findNearestCodeGraphRoot"]
    Resolve --> Check{"isInitialized"}
    Check -->|NotInitialized| Error["ExitWithError"]
    Check -->|Initialized| LoadCG["loadCodeGraph"]
    LoadCG --> OpenDB["DatabaseConnection.openReadOnly"]
    
    OpenDB --> QueryCmd["query"]
    OpenDB --> FilesCmd["files"]
    OpenDB --> NodeCmd["node"]
    OpenDB --> ContextCmd["context"]
    
    QueryCmd --> SearchNodes["QueryBuilder.searchNodes"]
    FilesCmd --> GetFiles["QueryBuilder.getAllFiles"]
    NodeCmd --> NodeLookup["findAllSymbols / FileView"]
    ContextCmd --> GraphQueryManager["GraphQueryManager.getContext"]
```

The execution flow resolves project roots, validates initialization, and opens SQLite storage in read-only mode (`DatabaseConnection.openReadOnly`) [__tests__/read-commands-during-rebuild.test.ts:8-10](). This design ensures that read-only queries never execute bulk repairs or write locks during concurrent index updates [__tests__/read-commands-during-rebuild.test.ts:5-10]().

Sources: `[__tests__/read-commands-during-rebuild.test.ts:5-10]()`, `[src/graph/queries.ts:33-40]()`

---

## codegraph query

### Syntax

```bash
codegraph query <search> [options]

Options:
  -p, --path <path>       Project path (default: current directory)
  -l, --limit <number>    Maximum results (default: 10)
  -k, --kind <kind>       Filter by node kind (function, class, etc.)
  -j, --json              Output as JSON
```

The `query` command performs structural symbol lookups against indexed nodes, matching qualified names, identifiers, and node kinds [site/src/content/docs/reference/cli.md:17]().

Sources: `[site/src/content/docs/reference/cli.md:17]()`, `[src/graph/queries.ts:163-196]()`

---

## codegraph files

### Syntax

```bash
codegraph files [options]

Options:
  -p, --path <path>           Project path
  --filter <dir>              Filter files under directory
  --pattern <glob>            Filter files matching glob pattern
  --format <format>           Output format: tree, flat, grouped, package
  --tests                     Include only test files
  --no-tests                  Exclude test files
  -j, --json                  Output as JSON
```

The `files` command lists tracked source files and supports classifications such as test file status (`isTest`) [__tests__/cli-files-test-classification.test.ts:33-43]() and package-based grouping (`--format package`) which resolves owning manifests like `package.json` or `composer.json` [site/src/content/docs/reference/cli.md:67]().

Sources: `[site/src/content/docs/reference/cli.md:67]`, `[__tests__/cli-files-test-classification.test.ts:33-43]`, `[__tests__/owning-package.test.ts:53-61]()`

---

## codegraph node

### Syntax

```bash
codegraph node [name] [options]

Options:
  -p, --path <path>           Project path
  -f, --file <file>           Pin lookup or read file
  -s, --symbols-only          Return structural symbol map for file mode
  -j, --json                  Output as JSON
```

### Implementation Details

The `node` command operates in two distinct modes:
1. **Symbol Mode**: Locates a specific symbol by name, supporting qualified overloads [__tests__/cli-node-command.test.ts:89-94](). When pinned to a file via `-f`, it isolates the exact overload and renders its source code body [__tests__/cli-node-command.test.ts:129-141]().
2. **File-Read Mode**: When provided a file path (or via `-f`), it functions as a Read tool replacement—rendering source content with byte-for-byte line numbering (`<n>\t<line>`), offset/limit pagination, and security filters that withhold secrets from properties and configuration files [__tests__/node-file-view.test.ts:58-98](). Path strings with line suffixes (e.g., `src/util.ts:1-10`) are automatically parsed into read windows [__tests__/cli-node-command.test.ts:70-82]().

Title: "Natural Language to Code Entity Space: Node Pinned Lookup"
```mermaid
flowchart TD
    CLIInput["CLI: codegraph node 'setState' -f 'a/state.ts'"] --> ArgParse["Argument Parser"]
    ArgParse --> FindSym["findAllSymbols('setState')"]
    
    subgraph "Code Entity Space"
        NodeMatch["Node: function 'setState' in a/state.ts:1"] --> BodyRead["Source Code Extractor (Line-numbered fence)"]
    end
    
    FindSym --> NodeMatch
    BodyRead --> Output["Console Output with Body & Location"]
```

Sources: `[__tests__/cli-node-command.test.ts:51-141]`, `[__tests__/node-file-view.test.ts:58-98]()`

---

## codegraph context

### Syntax

```bash
codegraph context <task> [options]

Options:
  -p, --path <path>           Project path
  -n, --max-nodes <number>    Maximum nodes to include (default: 20)
  -c, --max-code <number>     Maximum code blocks (default: 5)
  -j, --json                  Output as JSON
```

### Context Building Pipeline

Title: "Natural Language to Code Entity Space: Context Construction"
```mermaid
flowchart TD
    NL["NL Query: 'Fix authenticateUser login flow'"] --> Extract["extractSymbolsFromQuery"]
    Extract --> Search["QueryBuilder.searchNodes"]
    
    subgraph "Code Entity Space"
        Node["Node: function authenticateUser in src/auth.ts:45"] --> Traverser["GraphTraverser.traverseBFS"]
        Traverser --> Edge["Edge: calls -> validateToken in src/token.ts:12"]
    end
    
    Search --> Node
    Edge --> Format["formatContextAsMarkdown"]
    Format --> Output["Structured Markdown / JSON Output"]
```

The `GraphQueryManager` class (`[src/graph/queries.ts:15-33]()`) provides the foundation for context building, retrieving focal nodes, containment hierarchies (`ancestors`, `children`), incoming/outgoing references, and type definitions [src/graph/queries.ts:33-109]().

Sources: `[src/graph/queries.ts:15-109]()`

---

## Callers, Callees, Impact, and Implementations

### Syntax

```bash
codegraph callers <symbol> [options]
codegraph callees <symbol> [options]
codegraph impact <symbol> [options]
codegraph implementations <symbol> [options]
```

- **`callers` / `callees`**: Traverse incoming and outgoing reference and call edges across symbol definitions.
- **`impact`**: Traces transitive dependency and reference paths to calculate the blast radius of proposed code modifications.
- **`implementations`**: Queries the type hierarchy via `getTypeHierarchy` to list structural implementors, traits, subclasses, and test-scoped mock implementations [__tests__/cli-implementations.test.ts:90-138]().

Sources: `[site/src/content/docs/reference/cli.md:21-25]`, `[__tests__/cli-implementations.test.ts:90-138]()`

---

## Search Implementation and Traversal Details

### Test Code Classification
Test code detection uses `isTestCode` (`[src/graph/test-code.ts:21-25]()`) to inspect file paths, qualified name scopes, and Rust source-level `#[cfg(test)]` attribute blocks (`inCfgTestModule`) [src/graph/test-code.ts:21-58]().

### File Dependencies and Circular Imports
File-level dependencies (`getFileDependencies` and `getFileDependents`) traverse resolved symbol relationships across file boundaries rather than static import statements alone [src/graph/queries.ts:119-144](). Additionally, `codegraph cycles` identifies circular import groups among project files [site/src/content/docs/reference/cli.md:75-83]().

Sources: `[src/graph/queries.ts:119-144]`, `[src/graph/test-code.ts:21-58]`, `[site/src/content/docs/reference/cli.md:75-83]()`

---

# Page: Server and Hook Commands

# Server and Hook Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-unlock.test.ts](__tests__/cli-unlock.test.ts)
- [__tests__/daemon-lock-holder.test.ts](__tests__/daemon-lock-holder.test.ts)
- [__tests__/daemon-manager.test.ts](__tests__/daemon-manager.test.ts)
- [__tests__/daemon-registry.test.ts](__tests__/daemon-registry.test.ts)
- [__tests__/index-command.test.ts](__tests__/index-command.test.ts)
- [__tests__/index-recovery-off-thread.test.ts](__tests__/index-recovery-off-thread.test.ts)
- [__tests__/lazy-engine-eager.ts](__tests__/lazy-engine-eager.ts)
- [__tests__/lazy-engine.test.ts](__tests__/lazy-engine.test.ts)
- [__tests__/liveness-watchdog-projects.test.ts](__tests__/liveness-watchdog-projects.test.ts)
- [__tests__/liveness-watchdog.test.ts](__tests__/liveness-watchdog.test.ts)
- [__tests__/mcp-startup-orphan.test.ts](__tests__/mcp-startup-orphan.test.ts)
- [__tests__/npm-sdk.test.ts](__tests__/npm-sdk.test.ts)
- [__tests__/npm-shim.test.ts](__tests__/npm-shim.test.ts)
- [__tests__/setup-home-sandbox.ts](__tests__/setup-home-sandbox.ts)
- [__tests__/startup-handshake.test.ts](__tests__/startup-handshake.test.ts)
- [__tests__/ts-field-classification.test.ts](__tests__/ts-field-classification.test.ts)
- [__tests__/wal-heal.test.ts](__tests__/wal-heal.test.ts)
- [__tests__/writer-lock.test.ts](__tests__/writer-lock.test.ts)
- [src/bin/command-supervision.ts](src/bin/command-supervision.ts)
- [src/errors.ts](src/errors.ts)
- [src/lazy-engine.ts](src/lazy-engine.ts)
- [src/mcp/daemon-manager.ts](src/mcp/daemon-manager.ts)
- [src/mcp/daemon-paths.ts](src/mcp/daemon-paths.ts)
- [src/mcp/daemon-registry.ts](src/mcp/daemon-registry.ts)
- [src/mcp/early-ppid.ts](src/mcp/early-ppid.ts)
- [src/mcp/liveness-watchdog.ts](src/mcp/liveness-watchdog.ts)
- [src/mcp/process-identity.ts](src/mcp/process-identity.ts)
- [src/mcp/project-lifecycle.ts](src/mcp/project-lifecycle.ts)
- [src/mcp/startup-handshake.ts](src/mcp/startup-handshake.ts)
- [src/mcp/writer-lock.ts](src/mcp/writer-lock.ts)

</details>



This page documents the CodeGraph CLI commands and internal subsystems used for AI agent integration, background process management, and session supervision: `codegraph serve`, `codegraph mark-dirty`, `codegraph sync-if-dirty`, `codegraph ui`, `codegraph unlock`, and `codegraph daemon`. These commands coordinate agent interactions, local file watchers, shared database writer locks, and background graph synchronizations.

---

## 1. Command Reference and Overview

The server and hook commands form a coordinated framework for maintaining code graph freshness across AI assistant sessions and concurrent client processes:

| Command | Purpose | Invocation | Blocking |
|---------|---------|------------|----------|
| `codegraph serve --mcp` | Start Model Context Protocol (MCP) server for AI integration | Agent startup or manual | Yes (runs until terminated) |
| `codegraph mark-dirty [path]` | Record project modification timestamp for deferred sync | PostToolUse hook (Edit/Write tools) | No (async, instant exit) |
| `codegraph sync-if-dirty [path]` | Trigger background synchronization if marked dirty | Stop hook (conversation turn boundary) | No (spawns detached process) |
| `codegraph ui [path]` | Start the local web viewer (Graph Viewer UI) | Manual / Developer workflow | Yes (HTTP server) |
| `codegraph unlock [path]` | Clear stale writer locks or daemon records when wedged | Manual recovery | Yes (synchronous cleanup) |
| `codegraph daemon` | Interactive daemon process manager and liveness registry | Manual (`codegraph daemon` / `list`) | Varies (interactive CLI prompt) |

Sources: [src/bin/codegraph.ts:8-24](), [src/mcp/index.ts:17-35]()

---

## 2. Hook Lifecycle & Background Synchronization

Agent tool integrations (such as Claude Code) execute lightweight hook scripts to signal graph invalidation without blocking conversational latency.

### Hook Execution Flow

Title: "Hook Execution and Deferred Sync Sequence"
```mermaid
sequenceDiagram
    participant User as "User"
    participant AIAssistant as "AIAssistant"
    participant PostToolUseHook as "PostToolUseHook"
    participant StopHook as "StopHook"
    participant markDirtyCmd as "markDirtyCmd"
    participant syncIfDirtyCmd as "syncIfDirtyCmd"
    participant BackgroundSyncProc as "BackgroundSyncProc"
    participant DirtyFile as ".codegraph/.dirty"

    User->>AIAssistant: "Edit source files"
    AIAssistant->>AIAssistant: "Execute Tool: Edit/Write"
    
    rect rgb(240, 248, 255)
        Note over AIAssistant,DirtyFile: "PostToolUse Hook (Async)"
        AIAssistant->>PostToolUseHook: "Trigger PostToolUse"
        PostToolUseHook->>markDirtyCmd: "spawn(async: true)"
        markDirtyCmd->>DirtyFile: "Write timestamp (.dirty)"
        markDirtyCmd-->>PostToolUseHook: "Exit 0 (Instant)"
        PostToolUseHook-->>AIAssistant: "Return control"
    end
    
    User->>AIAssistant: "Turn ends"
    
    rect rgb(255, 248, 240)
        Note over AIAssistant,BackgroundSyncProc: "Stop Hook (Detached)"
        AIAssistant->>StopHook: "Trigger Stop event"
        StopHook->>syncIfDirtyCmd: "spawn(async: false)"
        syncIfDirtyCmd->>DirtyFile: "Check existence"
        alt "Marker Exists"
            syncIfDirtyCmd->>DirtyFile: "Delete marker file first"
            syncIfDirtyCmd->>BackgroundSyncProc: "spawn detached (codegraph sync --quiet)"
            syncIfDirtyCmd-->>StopHook: "Exit 0"
            BackgroundSyncProc->>BackgroundSyncProc: "Update SQLite graph storage"
        else "No Marker"
            syncIfDirtyCmd-->>StopHook: "Exit 0"
        end
        StopHook-->>AIAssistant: "Return control"
    end
```
Sources: [src/bin/codegraph.ts:964-1037](), [src/sync/git-hooks.ts:30-35]()

### `codegraph mark-dirty` and `sync-if-dirty` Implementation
- **`mark-dirty`**: Resolves the target directory, locates the nearest `.codegraph/` root, and writes an epoch timestamp to `.codegraph/.dirty` [src/bin/codegraph.ts:964-981](). It exits immediately to avoid adding overhead to agent loops.
- **`sync-if-dirty`**: Verifies the existence of `.codegraph/.dirty`, unlinks it immediately to prevent race conditions during concurrent runs, and spawns `codegraph sync --quiet` as a fully detached child process [src/bin/codegraph.ts:983-1037]().

Sources: [src/bin/codegraph.ts:964-1037]()

---

## 3. MCP Server Architecture and Modes (`codegraph serve`)

The `codegraph serve --mcp` command launches the Model Context Protocol server. To avoid redundant file watchers and memory overhead across multiple terminal tabs or IDE integrations, the server supports three operational modes:

1. **Direct Mode**: A single-process server running an in-process engine and file watcher. Used when `CODEGRAPH_NO_DAEMON=1` is set or when IPC rendezvous fails [src/mcp/index.ts:19-21]().
2. **Daemon Mode**: A background process bound to a Unix domain socket or Windows named pipe that multiplexes requests from multiple client proxies [src/mcp/index.ts:25-29]().
3. **Proxy Mode**: A thin stdio-to-socket bridge instantiated by AI hosts. It forwards JSON-RPC messages to the shared daemon [src/mcp/proxy.ts:4-19]().

### Process Supervision and Watchdogs
- **PPID Watchdog**: Polls the parent process ID to ensure that if the host IDE or CLI runner is abruptly terminated via `SIGKILL`, the proxy or server does not become an orphaned background zombie [src/bin/command-supervision.ts:86-108](), [src/mcp/liveness-watchdog.ts:1-65]().
- **Liveness Watchdog**: A dedicated thread monitor (`installMainThreadWatchdog`) terminates processes whose event loops stall during heavy synchronous extractions [src/mcp/liveness-watchdog.ts:1-122](), [src/bin/command-supervision.ts:31-58]().
- **WASM Runtime Flags**: Automatically re-executes with `--liftoff-only` via runtime flag checks to mitigate Tree-sitter V8 memory ceiling constraints [src/bin/codegraph.ts:89-114]().

Sources: [src/mcp/index.ts:17-56](), [src/bin/codegraph.ts:89-114](), [src/mcp/liveness-watchdog.ts:1-122](), [src/bin/command-supervision.ts:31-108]()

---

## 4. Shared Daemon Management and Discovery

Daemons coordinate multiple sessions via persistent lockfiles and a global discovery registry.

### Rendezvous Paths and Writer Locks
- **`daemon.pid` & `writer.pid`**: Located in `<root>/.codegraph/`, these lockfiles record the active writer process ID (`DaemonLockInfo` / `WriterLockInfo`) [src/mcp/daemon-paths.ts:99-110](), [src/mcp/writer-lock.ts:33-47]().
- **`writer.pid` Acquisition**: Ensures at most one writer (either a shared daemon or direct-mode engine owning the file watcher) actively synchronizes the database. `tryAcquireWriterLock` attempts atomic file creation (`O_EXCL` / link fallback) and reclaims stale locks if the recorded PID is dead (`isProcessAlive`) [src/mcp/writer-lock.ts:76-152]().
- **Global Daemon Registry**: Each daemon registers itself under `~/.codegraph/daemons/<hash>.json` on startup [src/mcp/daemon-registry.ts:46-100](). Functions like `listDaemons` and `listVerifiedDaemons` prune records associated with dead PIDs or failed socket identity probes [src/mcp/daemon-registry.ts:115-162]().

Sources: [src/mcp/daemon-registry.ts:46-162](), [src/mcp/writer-lock.ts:33-166](), [src/mcp/daemon-paths.ts:99-110]()

### Interactive Daemon Control (`codegraph daemon`)
The interactive CLI daemon manager inspects running daemons across projects, displays uptimes, and safely terminates selected daemon instances (`stopDaemonAt`) [src/mcp/daemon-manager.ts:1-135](), [src/mcp/daemon-registry.ts:148-162]().

Sources: [src/mcp/daemon-manager.ts:1-135](), [src/mcp/daemon-registry.ts:148-162]()

---

## 5. Process Supervision, Liveness, and Worktree Awareness

### Command Supervision
Long-running CLI commands (`codegraph index`, `codegraph init --index`) install command supervision to protect against wedged extractions or parent process detachment [src/bin/command-supervision.ts:37-78](). 
- Parent process checks monitor execution state and exit immediately if the invoking shell or host process terminates unexpectedly [src/bin/command-supervision.ts:80-108]().

Sources: [src/bin/command-supervision.ts:37-108]()

### Git Worktree Awareness
When executing queries or server commands inside a linked git worktree nested under a main checkout, path resolution safeguards ensure proper scoping against shared database indexes.

Sources: [src/mcp/daemon-registry.ts:21-32]()

---

## 6. Architecture & Data Flow Diagrams

### Natural Language Space to Code Entity Space: Tool Execution

Title: "ToolExecutionDataFlow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserQuery:'Find callers of authenticateUser'"]
        MCPResponse["ToolResultJSONRPC"]
    end

    subgraph "CodeEntitySpace"
        ToolExec["ToolHandler.execute(codegraph_callers)"]
        EngineDispatch["MCPEngine.getToolHandler()"]
        CGCallers["CodeGraph.getCallers()"]
        DBStore["CodeGraphDB (SQLite FTS5 + Edges)"]
    end

    UserPrompt --> ToolExec
    ToolExec --> EngineDispatch
    EngineDispatch --> CGCallers
    CGCallers --> DBStore
    DBStore --> MCPResponse
```
Sources: [src/mcp/project-lifecycle.ts:1-67](), [src/mcp/writer-lock.ts:33-70]()

### Natural Language Space to Code Entity Space: Daemon Rendezvous

Title: "DaemonRendezvousDataFlow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentRequest["AgentStartServerRequest"]
        AgentResponse["ProxyClientSocketReady"]
    end

    subgraph "CodeEntitySpace"
        ProxyHandshake["runLocalHandshakeProxy()"]
        SocketCandidates["getDaemonSocketCandidates()"]
        WriterLock["tryAcquireWriterLock()"]
        DaemonReg["registerDaemon(DaemonRecord)"]
        LiveWatchdog["installMainThreadWatchdog()"]
    end

    AgentRequest --> ProxyHandshake
    ProxyHandshake --> SocketCandidates
    SocketCandidates --> WriterLock
    WriterLock --> DaemonReg
    DaemonReg --> LiveWatchdog
    LiveWatchdog --> AgentResponse
```
Sources: [src/mcp/daemon-paths.ts:63-85](), [src/mcp/daemon-registry.ts:93-100](), [src/mcp/liveness-watchdog.ts:119-122](), [src/mcp/writer-lock.ts:76-90]()

### Daemon and Writer Lock Rendezvous Architecture

Title: "DaemonAndWriterLockArchitecture"
```mermaid
graph TB
    subgraph "ClientProcessSpace"
        Proxy["runLocalHandshakeProxy()"]
        ProjectLease["tryAcquireWriterLock()"]
    end

    subgraph "InterProcessCommunication"
        SocketCandidates["getDaemonSocketCandidates()"]
        WriterLockFile["writer.pid Lockfile"]
        DaemonPidFile["daemon.pid Lockfile"]
    end

    subgraph "ServerDaemonSpace"
        DaemonRun["registerDaemon()"]
        MCPEngine["MCPEngine Shared State"]
        FileWatcher["FileWatcher sync/watcher.ts"]
    end

    Proxy --> SocketCandidates
    ProjectLease --> WriterLockFile
    SocketCandidates --> DaemonRun
    WriterLockFile --> MCPEngine
    DaemonPidFile --> DaemonRun
    MCPEngine --> FileWatcher
```
Sources: [src/mcp/daemon-registry.ts:91-100](), [src/mcp/writer-lock.ts:33-82](), [src/mcp/daemon-paths.ts:77-85]()

Sources: [src/bin/codegraph.ts:8-24](), [src/mcp/daemon-registry.ts:46-162](), [src/mcp/writer-lock.ts:33-166](), [src/bin/command-supervision.ts:37-108]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [__tests__/explore-cross-call-dedup.test.ts](__tests__/explore-cross-call-dedup.test.ts)
- [__tests__/explore-session-state.test.ts](__tests__/explore-session-state.test.ts)
- [__tests__/mcp-tool-allowlist.test.ts](__tests__/mcp-tool-allowlist.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/explore-dedup.ts](src/mcp/explore-dedup.ts)
- [src/mcp/explore-session-state.ts](src/mcp/explore-session-state.ts)
- [src/mcp/server-instructions.ts](src/mcp/server-instructions.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This document explains how CodeGraph integrates with AI agents via the Model Context Protocol (MCP). The integration allows AI assistants like Claude Code to query a pre-computed SQLite knowledge graph of symbols, edges, and files rather than performing expensive filesystem scans (`Read` and `Grep`), resulting in significantly fewer tokens and round-trips [src/mcp/tools.ts:1-16](), [src/mcp/server-instructions.ts:20-33]().

This is a parent page providing a high-level architectural overview. For detailed technical specifications, refer to the child pages:
- **Tools**: See [MCP Tools Reference](#5.1) for complete documentation of `codegraph_explore`, `codegraph_search`, `codegraph_context`, tool annotations, and allowlists [src/mcp/tools.ts:1-16](), [__tests__/mcp-tool-allowlist.test.ts:1-63]().
- **Sync & Freshness**: See [Auto-Sync Hooks](#5.2) for details on PostToolUse hooks, file watchers, the mark-dirty mechanism, and staleness banners [src/installer/index.ts:26-44]().
- **Context & Dedup**: See [Context Building for AI](#5.3) for semantic search, graph expansion, explore budgets, and cross-call source deduplication [__tests__/explore-cross-call-dedup.test.ts:1-40]().

Sources: [src/mcp/tools.ts:1-16](), [src/mcp/server-instructions.ts:20-33](), [src/installer/index.ts:26-44](), [__tests__/explore-cross-call-dedup.test.ts:1-40](), [__tests__/mcp-tool-allowlist.test.ts:1-63]()

---

## Overview and Runtime Modes

CodeGraph connects AI coding agents to a local code intelligence backend via the MCP protocol. The system is designed to support multiple agent targets (Claude Code, Cursor, Codex CLI, opencode, Hermes Agent, Gemini CLI, Antigravity IDE, Kiro, and GitHub Copilot) through automated installer wiring [src/installer/index.ts:1-14]().

### Diagram: Runtime Mode Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Q["UserQuery: how_does_payroll_work"]
        Agent["ClaudeCodeAgent"]
    end

    subgraph "CodeEntitySpace"
        Installer["installer.runInstaller()"]
        Server["ToolHandler.execute()"]
        Graph["CodeGraphStore"]
    end

    Q --> Agent
    Agent -->|"stdio MCP"| Server
    Installer -->|"ConfigWriter"| Agent
    Server --> Graph
```

**Description:** The architecture connects AI agents over standard I/O using the MCP protocol, guided by automated installer configurations that wire up server tools and instructions.

Sources: [src/installer/index.ts:1-14](), [src/mcp/tools.ts:1-16]()

---

## MCP Protocol Implementation and Initialization

During the MCP initialization phase, CodeGraph delivers server metadata and system instructions (`SERVER_INSTRUCTIONS`) to inform the agent's workflow [src/mcp/server-instructions.ts:1-20](). The guidance directs agents to prioritize structured exploration over raw file traversal.

### Diagram: Protocol Handshake Flow

```mermaid
sequenceDiagram
    participant Claude as "ClaudeCodeAgent"
    participant Server as "ToolHandler"
    participant Store as "CodeGraph"

    Claude->>Server: "initialize / listTools"
    Server-->>Claude: "SERVER_INSTRUCTIONS + Tool Schemas"
    Claude->>Server: "codegraph_explore(query)"
    Server->>Store: "Query Symbol Graph"
    Store-->>Server: "Verbatim Source & Call Paths"
    Server-->>Claude: "Structured Response"
```

**Description:** The initialization exchange establishes protocol capabilities and supplies behavioral prompts that instruct the agent to use `codegraph_explore` as a drop-in replacement for file reads.

Sources: [src/mcp/server-instructions.ts:1-43](), [src/mcp/tools.ts:1-16]()

---

## Tool Integration Summary

CodeGraph exposes specialized tools via MCP handlers managed by `ToolHandler` [src/mcp/tools.ts:1-16](). The primary entry point for agents is `codegraph_explore`, which combines verbatim source retrieval, call graph traversal, and impact analysis into a single round-trip [src/mcp/server-instructions.ts:34-43](). Operators can also control exposed tools via allowlist environment variables like `CODEGRAPH_MCP_TOOLS` [__tests__/mcp-tool-allowlist.test.ts:1-27]().

For detailed parameter definitions, tool annotations, and alternative tools (`codegraph_search`, `codegraph_node`, `codegraph_impact`), see [MCP Tools Reference](#5.1).

Sources: [src/mcp/tools.ts:1-16](), [src/mcp/server-instructions.ts:34-43](), [__tests__/mcp-tool-allowlist.test.ts:1-27]()

---

## Auto-Sync and Freshness Management

To ensure AI assistants never reason over outdated code, CodeGraph tracks file mutations via automated integration hooks and installers [src/installer/index.ts:26-44](). When edits occur outside active sync windows, responses include staleness warnings or freshness gating [src/mcp/server-instructions.ts:62-71]().

For implementation details on the mark-dirty mechanism, PostToolUse hooks, and fallback recovery, see [Auto-Sync Hooks](#5.2).

Sources: [src/installer/index.ts:26-44](), [src/mcp/server-instructions.ts:62-71]()

---

## Context Building, Budgets, and Deduplication

CodeGraph builds task-specific contexts by combining semantic search results, graph expansion, and code extraction into constrained output windows [__tests__/explore-cross-call-dedup.test.ts:1-40](). To prevent token bloat during long conversations, session-scoped state tracks previously emitted code ranges and replaces duplicate blocks with concise back-references [__tests__/explore-cross-call-dedup.test.ts:119-152]().

### Diagram: Context Building & Dedup Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Query["UserQuery: refactor_payment_service"]
    end

    subgraph "CodeEntitySpace"
        State["ExploreSessionState"]
        Dedup["exploreDedup.dedupeRange()"]
        Handler["ToolHandler"]
    end

    Query --> State
    State --> Dedup
    Dedup -->|"Withhold Duplicates / Emit Pointers"| Handler
```

**Description:** The context building subsystem filters redundant code transmissions using content fingerprints and line range algebra, preserving token budgets for fresh code discovery [__tests__/explore-cross-call-dedup.test.ts:119-152]().

For deep dives into explore budget allocation, diagnostics, and code extraction formatting, see [Context Building for AI](#5.3).

Sources: [__tests__/explore-cross-call-dedup.test.ts:1-152]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [__tests__/explore-cross-call-dedup.test.ts](__tests__/explore-cross-call-dedup.test.ts)
- [__tests__/explore-session-state.test.ts](__tests__/explore-session-state.test.ts)
- [__tests__/mcp-tool-allowlist.test.ts](__tests__/mcp-tool-allowlist.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/explore-dedup.ts](src/mcp/explore-dedup.ts)
- [src/mcp/explore-session-state.ts](src/mcp/explore-session-state.ts)
- [src/mcp/server-instructions.ts](src/mcp/server-instructions.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope

This page provides full technical documentation for all Model Context Protocol (MCP) tools exposed by the CodeGraph server: `codegraph_explore`, `codegraph_search`, `codegraph_context`, `codegraph_callers`, `codegraph_callees`, `codegraph_impact`, `codegraph_node` (including file-read mode), `codegraph_files`, and `codegraph_status`. It also documents tool annotations, validation constraints, and allowlist configurations (`CODEGRAPH_MCP_TOOLS`). These tools establish a low-overhead semantic bridge between AI agent tool calls and the underlying SQLite knowledge graph.

Sources: [src/mcp/tools.ts:1-125](), [src/mcp/server-instructions.ts:20-43]()

## Design Philosophy and Safety Constraints

The MCP tools are engineered to minimize token usage while maximizing semantic information density. To maintain system stability and prevent resource exhaustion under adverse conditions, the `ToolHandler` tier enforces strict validation and output constraints:

- **Output Truncation**: All tool responses are bounded by `MAX_OUTPUT_LENGTH` (15,000 characters) to prevent context bloat [src/mcp/tools.ts:148-148]().
- **Input Length Bounds**: Free-form text fields (`query`, `task`, `symbol`) are capped at `MAX_INPUT_LENGTH` (10,000 characters), while path-like arguments are bounded by `MAX_PATH_LENGTH` (4,096 characters) to protect against malformed payloads or denial-of-service attempts [src/mcp/tools.ts:155-165]().
- **Error Recovery Classification**: Expected or recoverable states—such as an unindexed project (`NotIndexedError`) or WSL shared-index alignment issues (`WslSharedIndexError`)—are returned as success-shaped responses containing descriptive guidance rather than hard JSON-RPC errors (`isError: true`). This prevents client agents from abandoning the MCP integration upon encountering normal operational conditions [src/mcp/tools.ts:92-132]().

Sources: [src/mcp/tools.ts:92-165]()

## Tool Execution Architecture

### MCP Request Flow

This sequence diagram illustrates how a natural language request from an AI agent is translated into a tool invocation and processed by the `CodeGraph` engine.

Title: "MCP Tool Execution Pipeline"
```mermaid
sequenceDiagram
    participant Claude as "ClaudeCode"
    participant Session as "MCPSession"
    participant Handler as "ToolHandler"
    participant Cache as "ProjectCache"
    participant CG as "CodeGraph"
    
    Claude->>Session: "tools/call (codegraph_explore)"
    Session->>Handler: "execute(toolName, args)"
    
    alt Has projectPath parameter
        Handler->>Handler: "getCodeGraph(projectPath)"
        Handler->>Cache: "Check cache for projectPath"
        alt Cache miss
            Handler->>Handler: "findNearestCodeGraphRoot()"
            Handler->>CG: "loadCodeGraph() (Lazy Require)"
            Handler->>Cache: "Store in projectCache"
        end
        Cache-->>Handler: "Return CodeGraph instance"
    else No projectPath
        Handler->>Handler: "Use default cg instance"
    end
    
    Handler->>Handler: "Route to handleExplore/handleSearch/etc"
    Handler->>CG: "cg.buildContext() / cg.searchNodes()"
    CG-->>Handler: "Return Subgraph / SearchResult"
    Handler->>Handler: "formatContext() & proportional allocation"
    Handler-->>Session: "ToolResult"
    Session-->>Claude: "JSON-RPC Response"
```

Sources: [src/mcp/tools.ts:7-51](), [src/index.ts:1-20]()

### Natural Language Space to Code Entity Space Bridge

This diagram illustrates how natural language queries or symbol names supplied by an agent are resolved into concrete code graph entities (`PaySlip`, `calculatePay`) and executed against the kernel index.

Title: "Natural Language to Code Entity Mapping"
```mermaid
graph TD
    NL["Natural Language Query: how does payroll cycle calculate payslips?"] --> ET["codegraph_explore"]
    SYM["Symbol Bag: PaySlip, calculatePay"] --> ET
    
    subgraph "Code Entity Space"
        ET -->|Token Match & FTS5| RS["Symbol Node: class PaySlip"]
        ET -->|AST Traverse| RC["Method Node: fn calculatePay()"]
        RC -->|Call Edge| ED["Dynamic Dispatch Hop: callback"]
    end
    
    RS --> OUT["Verbatim Source + Call Paths + Blast Radius"]
    RC --> OUT
    ED --> OUT
```

Sources: [src/mcp/tools.ts:39-65](), [src/mcp/server-instructions.ts:34-42]()

## Complete Tool Reference

| Tool Name | Purpose | Core Engine API |
|---|---|---|
| `codegraph_explore` | Primary tool for architecture, flow, and code exploration. Returns verbatim source grouped by file with call paths and blast radius. | `CodeGraph.buildContext()` [src/index.ts:58-60]() |
| `codegraph_search` | Rapid symbol lookup by name, partial query, or FTS5 match. | `QueryBuilder.searchNodes()` [src/db/queries.ts:15-20]() |
| `codegraph_context` | Build structured task context for complex refactoring tasks. | `CodeGraph.findRelevantContext()` [src/index.ts:25-27]() |
| `codegraph_callers` | Find all incoming callers and references to a given symbol. | `GraphTraverser.getCallers()` [src/graph/index.ts:1-5]() |
| `codegraph_callees` | Find all outgoing calls and references made by a symbol. | `GraphTraverser.getCallees()` [src/graph/index.ts:1-5]() |
| `codegraph_impact` | Analyze the transitive blast radius of modifying a symbol. | `GraphTraverser.getImpactRadius()` [src/graph/index.ts:1-5]() |
| `codegraph_node` | Retrieve symbol definitions, container outlines, or raw file source. | `QueryBuilder.getNode()` / `fs.readFileSync` [src/db/queries.ts:10-15]() |
| `codegraph_files` | List tracked project files and their metadata. | `QueryBuilder.getFiles()` [src/db/queries.ts:10-15]() |
| `codegraph_status` | Report index health, size, and synchronization state. | `CodeGraph.status()` [src/index.ts:28-30]() |

Sources: [src/mcp/tools.ts:1-125](), [src/index.ts:1-60]()

### Detailed Tool Specifications

#### codegraph_explore
- **Behavior**: Executes semantic expansion across the graph using query terms or symbol bags, combining source code extraction with dynamic-dispatch tracing [src/mcp/server-instructions.ts:34-42]().
- **Adaptive Budgeting**: Allocates byte budgets proportionally using graph mass and relevance scores, filtering out peripheral files that fall below the relevance floor [docs/design/explore-budget-allocation.md:91-125]().

Sources: [src/mcp/server-instructions.ts:34-42]()

#### codegraph_search
- **Behavior**: Performs FTS5 full-text search combined with identifier segment parsing and fuzzy matching to locate symbol nodes across the codebase [src/db/queries.ts:15-25]().

Sources: [src/db/queries.ts:15-25]()

#### codegraph_context
- **Behavior**: Aggregates task-oriented subgraphs, gathering relevant symbols, dependencies, and surrounding code blocks into a cohesive context payload [src/index.ts:25-27]().

Sources: [src/index.ts:25-27]()

#### codegraph_callers & codegraph_callees
- **Behavior**: Traverses `calls` and `references` edges in reverse (`codegraph_callers`) or forward (`codegraph_callees`) directions to map dependency chains [src/types.ts:57-73]().

Sources: [src/types.ts:57-73]()

#### codegraph_impact
- **Behavior**: Executes recursive graph traversal starting from a target symbol to compute the full blast radius of breaking signature changes or modifications [src/index.ts:1-20]().

Sources: [src/index.ts:1-20]()

#### codegraph_node
- **Behavior**: Retrieves a specific node by ID or name. When targeting container node kinds (`class`, `struct`, `interface`, `module`, etc.) with `includeCode=true`, it returns a structural outline (member signatures and line numbers) instead of full method bodies to prevent context bloat [src/mcp/tools.ts:154-156](). Supports fallback file-read modes for reading raw file content when symbol matching fails or file paths are supplied directly.

Sources: [src/mcp/tools.ts:154-156]()

#### codegraph_files & codegraph_status
- **Behavior**: `codegraph_files` queries indexed file records. `codegraph_status` evaluates database health, checks for worktree mismatches, and reports pending file changes [src/sync/worktree.ts:28-34]().

Sources: [src/sync/worktree.ts:28-34]()

## Tool Annotations and Allowlists

The MCP server controls tool exposure via configuration constants and environment variables. By default, the system minimizes initial prompt overhead by exposing a focused tool surface:

- **Default Tool Exposure**: The primary tool surface defaults to `codegraph_explore` alone in standard agent system prompts to maximize information density and reduce token consumption [__tests__/mcp-tool-allowlist.test.ts:20-27]().
- **Extended Tool Access & Allowlists**: Additional tools (`codegraph_search`, `codegraph_callers`, `codegraph_callees`, `codegraph_impact`, `codegraph_node`, `codegraph_files`, `codegraph_status`) remain fully defined in the schema. Operators or evaluation harnesses can trim or expand the exposed tool surface using the `CODEGRAPH_MCP_TOOLS` environment variable (e.g., `CODEGRAPH_MCP_TOOLS=explore,impact`), which filters `ListTools` and enforces defense-in-depth checks on execution [__tests__/mcp-tool-allowlist.test.ts:29-54]().

Sources: [__tests__/mcp-tool-allowlist.test.ts:1-63]()

---

# Page: Auto-Sync Hooks

# Auto-Sync Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-sync.test.ts](__tests__/cli-sync.test.ts)
- [__tests__/git-hooks.test.ts](__tests__/git-hooks.test.ts)
- [__tests__/mcp-freshness-bounds.test.ts](__tests__/mcp-freshness-bounds.test.ts)
- [__tests__/mcp-stale-refusal.test.ts](__tests__/mcp-stale-refusal.test.ts)
- [__tests__/mcp-staleness-banner.test.ts](__tests__/mcp-staleness-banner.test.ts)
- [__tests__/mcp-status-freshness.test.ts](__tests__/mcp-status-freshness.test.ts)
- [__tests__/subprocess-timeouts.test.ts](__tests__/subprocess-timeouts.test.ts)
- [__tests__/sync.test.ts](__tests__/sync.test.ts)
- [__tests__/watcher.test.ts](__tests__/watcher.test.ts)
- [src/mcp/index-freshness-worker.ts](src/mcp/index-freshness-worker.ts)
- [src/mcp/index-freshness.ts](src/mcp/index-freshness.ts)
- [src/sync/git-hooks.ts](src/sync/git-hooks.ts)
- [src/sync/index.ts](src/sync/index.ts)
- [src/sync/watcher.ts](src/sync/watcher.ts)

</details>



**Purpose and Scope**: This page details CodeGraph's multi-layered synchronization architecture. It explains how CodeGraph maintains graph and database consistency with local files via Claude Code lifecycle hooks (`PostToolUse`, `Stop`, and `UserPromptSubmit`), the `mark-dirty` mechanism, a platform-aware file-watching engine (`FileWatcher`), MCP freshness gating, per-file staleness banners, stale refusal guards, and Git-based synchronization fallbacks.

---

## 1. Overview

CodeGraph employs an automatic synchronization matrix to bridge filesystem modifications with the knowledge graph. This design ensures that AI assistants querying graph relations or codebase symbols always inspect up-to-date syntax nodes and edges without incurring manual re-index penalties.

### Synchronization Layers

| Layer | Trigger Mechanism | Target Component / File |
|-------|-------------------|-------------------------|
| **Claude Code Hooks** | `PostToolUse`, `Stop`, `UserPromptSubmit` | `codegraph mark-dirty`, `codegraph sync-if-dirty` (`[src/sync/index.ts:1-33]()`) |
| **File Watcher** | Native OS file events (`fs.watch`) | `FileWatcher` class in `[src/sync/watcher.ts:1-44]()` |
| **Freshness Gating** | Tool execution intercept / status check | `measurePendingChanges` in `[src/mcp/index-freshness.ts:1-10]()` |
| **Git Sync Hooks** | `post-commit`, `post-merge`, `post-checkout` | `installGitSyncHook` in `[src/sync/git-hooks.ts:1-34]()` |

Sources: `[src/sync/index.ts:1-34]`, `[src/sync/watcher.ts:1-44]()`, `[src/sync/git-hooks.ts:1-34]()`

---

## 2. Claude Code Hook System

Integration with AI coding agents utilizes session lifecycle hooks to catch file edits and schedule asynchronous graph synchronizations.

### Hook Architecture (Natural Language Space to Code Entity Space)

```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space (Claude Code Session)"]
        User["User Prompt / Edit Action"]
        Agent["Claude Agent Execution"]
        Tool["Tool Call: Edit or Write"]
        Turn["Conversation Turn Complete"]
    end
    
    subgraph Code_Entity_Space ["Code Entity Space (Auto-Sync Hooks)"]
        PostToolUse["PostToolUse Hook"]
        MarkDirty["codegraph mark-dirty"]
        DirtyFile[".codegraph/.dirty Marker"]
        
        StopHook["Stop Hook"]
        SyncIfDirty["codegraph sync-if-dirty"]
        SpawnSync["spawn('codegraph sync', {detached: true})"]
    end
    
    User --> Agent
    Agent --> Tool
    Tool --> PostToolUse
    PostToolUse --> MarkDirty
    MarkDirty -- "writes timestamp" --> DirtyFile
    
    Agent --> Turn
    Turn --> StopHook
    StopHook --> SyncIfDirty
    SyncIfDirty -- "checks/removes" --> DirtyFile
    SyncIfDirty -- "triggers background update" --> SpawnSync
```
Sources: `[src/sync/index.ts:1-34]`, `[__tests__/sync.test.ts:128-178]()`

### PostToolUse and mark-dirty
- **Trigger**: Fires immediately after `Edit` or `Write` tool executions.
- **Implementation**: Executes `codegraph mark-dirty`, updating the timestamp inside `.codegraph/.dirty`.
- **Safety**: Exits silently if no valid `.codegraph` directory is located in the ancestry tree.

### Stop and UserPromptSubmit: sync-if-dirty
- **Trigger**: Invoked at the conclusion of an interaction turn (`Stop`) or upon submitting a new instruction (`UserPromptSubmit`).
- **Implementation**: Runs `codegraph sync-if-dirty`. If the `.dirty` file exists, it unlinks the marker and spawns a detached `codegraph sync` process via `.unref()`, allowing the CLI hook runner to terminate immediately without blocking agent threads `[__tests__/sync.test.ts:128-178]()`.

Sources: `[src/sync/index.ts:1-34]`, `[__tests__/sync.test.ts:128-178]()`

---

## 3. Background File Watcher

When the CodeGraph runtime runs persistently (such as in daemon or MCP server mode), the `FileWatcher` instance listens for filesystem mutations directly `[src/sync/watcher.ts:1-6]()`.

### Platform-Specific Watch Strategies
To control file descriptor usage and kernel memory on large monorepos, `FileWatcher` selects a strategy based on the host platform `[src/sync/watcher.ts:7-34]`:
- **macOS and Windows**: Employs a single recursive `fs.watch(root, { recursive: true })` `[src/sync/watcher.ts:11-12]`. Libuv translates this into a single FSEvents stream or ReadDirectoryChangesW handle, bounding open descriptors to $O(1)$ regardless of project scale and avoiding `kern.maxfiles` exhaustion `[src/sync/watcher.ts:13-18]()`.
- **Linux**: Because recursive watching is unsupported, it places individual `inotify` watches on each non-ignored directory ($O(\text{directories})$) `[src/sync/watcher.ts:19-25]`. Ignored paths (`node_modules/`, `dist/`, `.git/`) are skipped via `buildScopeIgnore` so they incur zero watch cost `[src/sync/watcher.ts:27-33]()`.

### Adaptive Debouncing and Fault Tolerance Pipeline

```mermaid
flowchart LR
    subgraph OS_Events ["OS Kernel / File Events"]
        FSEvents["FSEvents / inotify"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (FileWatcher Class)"]
        Ingest["ingestEvent() [src/sync/watcher.ts]"]
        Filter["isSourceFile() [src/extraction/]"]
        Pending["pendingFiles Set"]
        Debounce["Adaptive Debouncer [QUICK_SYNC_QUIET_MS=300]"]
        Execute["syncFn() Execution"]
    end

    FSEvents --> Ingest
    Ingest --> Filter
    Filter -- "Valid Source File" --> Pending
    Pending --> Debounce
    Debounce -- "Timer Expired / Threshold Met" --> Execute
```
Sources: `[src/sync/watcher.ts:1-80]`, `[__tests__/watcher.test.ts:1-60]()`

- **Adaptive Debounce**: If pending changes are small ($\le 2$ files, `QUICK_SYNC_MAX_PENDING`), sync triggers after a fast 300ms quiet window (`QUICK_SYNC_QUIET_MS`) `[src/sync/watcher.ts:68-73]()`. Large bursts use full debouncing.
- **Full Scan Ceiling**: Exceeding 500 pending files (`SCOPED_SYNC_MAX_PENDING`) triggers a scan-diff pass to self-heal coalesced event gaps `[src/sync/watcher.ts:76-80]()`.
- **Error and Lock Recovery**: Tolerates up to 5 consecutive lock contentions (`MAX_LOCK_RETRIES`) or sync extraction failures (`MAX_SYNC_FAILURE_RETRIES`) before degrading auto-sync and invoking the failure callback `[src/sync/watcher.ts:46-62]()`.

Sources: `[src/sync/watcher.ts:1-1242]`, `[__tests__/watcher.test.ts:1-1677]()`

---

## 4. Staleness Banners and Freshness Gating

When source edits outpace graph synchronization, CodeGraph applies strict freshness checks to prevent agents from utilizing outdated semantic results.

### Freshness Architecture (Natural Language Space to Code Entity Space)

```mermaid
flowchart TB
    subgraph Natural_Language_Space ["Natural Language Space (AI Agent Query)"]
        Query["MCP Tool Request: codegraph_search / codegraph_explore"]
        AgentAction["Agent Receives Response & Warnings"]
    end

    subgraph Code_Entity_Space ["Code Entity Space (Freshness & Staleness Engine)"]
        ToolHandler["ToolHandler.execute() [src/mcp/tools.ts]"]
        FreshnessCheck["measurePendingChanges() [src/mcp/index-freshness.ts]"]
        HashCheck["Byte-Level Content Hashing"]
        BannerGen["Staleness Banner & Refusal Guard"]
    end

    Query --> ToolHandler
    ToolHandler --> FreshnessCheck
    FreshnessCheck --> HashCheck
    HashCheck -- "Modified/Unsynced Files Detected" --> BannerGen
    BannerGen --> AgentAction
```
Sources: `[src/mcp/index-freshness.ts:1-10]`, `[__tests__/mcp-staleness-banner.test.ts:1-25]`, `[__tests__/mcp-stale-refusal.test.ts:1-20]()`

### Staleness Banners and Footers
- **Per-File Staleness Banner**: When a tool output cites files modified since the last index sync, CodeGraph prepends a warning banner (`⚠️ Some files referenced below were edited since the last index sync...`) directing the agent to read raw files directly `[__tests__/mcp-staleness-banner.test.ts:106-136]()`.
- **Project Footer**: If changes have occurred elsewhere in the project not directly cited in the response, a footer notice details the count of pending files `[__tests__/mcp-staleness-banner.test.ts:138-159]()`.

### Stale Refusal Guard
In degraded auto-sync states (such as watcher resource exhaustion), CodeGraph applies byte-level content hashing rather than trusting metadata timestamps `[__tests__/mcp-stale-refusal.test.ts:58-60]()`. If a queried symbol or contributing file has unindexed edits, tools explicitly refuse to serve stale AST answers (`cannot answer from this index`) while leaving unaffected source files fully accessible `[__tests__/mcp-stale-refusal.test.ts:52-82]()`.

Sources: `[src/mcp/index-freshness.ts:1-10]`, `[__tests__/mcp-staleness-banner.test.ts:1-160]`, `[__tests__/mcp-stale-refusal.test.ts:1-137]()`

---

## 5. Git Sync Hooks Fallback

When live filesystem monitoring is constrained or disabled (such as WSL2 `/mnt/` directory mounts where `fs.watch` degrades), CodeGraph offers Git hook integration `[src/sync/git-hooks.ts:1-18]()`.

### Git Hook Lifecycle

```mermaid
sequenceDiagram
    participant Git as Git Client
    participant Hook as .git/hooks/post-commit
    participant Sync as codegraph sync (Detached)
    participant DB as SQLite Knowledge Graph

    Git->>Git: Perform commit, merge, or checkout
    Git->>Hook: Execute hook script
    Note over Hook: Wrapped in # >>> codegraph sync hook >>> markers
    Hook->>Sync: Spawn background sync process
    Hook-->>Git: Exit 0 (Non-blocking)
    
    par Background Processing
        Sync->>DB: Scan changed files & update AST
    end
```
Sources: `[src/sync/git-hooks.ts:1-88]()`

- **Management**: Functions `installGitSyncHook`, `removeGitSyncHook`, and `isSyncHookInstalled` maintain hook scripts in `.git/hooks/` for `post-commit`, `post-merge`, and `post-checkout` `[src/sync/git-hooks.ts:31-48]()`.
- **Idempotency**: Hooks are injected between distinct marker comments (`# >>> codegraph sync hook >>>`) to preserve user-authored hook logic `[src/sync/git-hooks.ts:24-27]`, `[__tests__/git-hooks.test.ts:60-80]()`.
- **Timeouts**: All `git` subcommand executions enforce a strict 5000ms timeout to avoid blocking main processes `[src/sync/git-hooks.ts:60-61]`, `[src/sync/git-hooks.ts:80-81]()`.

Sources: `[src/sync/git-hooks.ts:1-334]`, `[__tests__/git-hooks.test.ts:1-272]()`

---

## 6. Watch Policy and Git Worktrees

### WSL2 Watch Policy
CodeGraph inspects platform constraints at startup. On WSL2 `/mnt/` paths, `watchDisabledReason` detects performance limitations and recommends Git sync hooks as the primary synchronization fallback `[src/sync/index.ts:17]()`.

### Git Worktree Awareness
When repositories use worktrees nested within main checkouts, parent-directory graph resolution can mistakenly reference the main checkout's index `[src/sync/worktree.ts:1-18]()`.
- **Mismatch Detection**: `detectWorktreeIndexMismatch` compares the current working tree root (`git rev-parse --show-toplevel`) against the resolved `.codegraph` directory owner `[src/sync/worktree.ts:93-123]()`.
- **Agent Notice**: If a mismatch occurs, read tools prefix a compact warning notice informing the agent that results may reflect a different branch or worktree state `[__tests__/worktree-detection.test.ts:149-157]()`.

Sources: `[src/sync/worktree.ts:1-153]`, `[__tests__/worktree-detection.test.ts:1-166]()`

---

# Page: Context Building for AI

# Context Building for AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/c-fnptr-synthesizer.test.ts](__tests__/c-fnptr-synthesizer.test.ts)
- [__tests__/cli-definition-grouping.test.ts](__tests__/cli-definition-grouping.test.ts)
- [__tests__/context.test.ts](__tests__/context.test.ts)
- [__tests__/explore-allocation-1500.test.ts](__tests__/explore-allocation-1500.test.ts)
- [__tests__/explore-allocation-e2e.test.ts](__tests__/explore-allocation-e2e.test.ts)
- [__tests__/explore-blast-radius.test.ts](__tests__/explore-blast-radius.test.ts)
- [__tests__/explore-diagnostics.test.ts](__tests__/explore-diagnostics.test.ts)
- [__tests__/explore-isolated-named-cluster.test.ts](__tests__/explore-isolated-named-cluster.test.ts)
- [__tests__/explore-merged-spine-cluster.test.ts](__tests__/explore-merged-spine-cluster.test.ts)
- [__tests__/explore-named-file-valve.test.ts](__tests__/explore-named-file-valve.test.ts)
- [__tests__/explore-output-budget.test.ts](__tests__/explore-output-budget.test.ts)
- [__tests__/explore-path-pinning.test.ts](__tests__/explore-path-pinning.test.ts)
- [__tests__/explore-pinned-allocation.test.ts](__tests__/explore-pinned-allocation.test.ts)
- [__tests__/explore-proportional-allocation.test.ts](__tests__/explore-proportional-allocation.test.ts)
- [__tests__/explore-relevance-scoring.test.ts](__tests__/explore-relevance-scoring.test.ts)
- [__tests__/explore-same-basename-pin.test.ts](__tests__/explore-same-basename-pin.test.ts)
- [__tests__/fixtures/explore-path-pinning/package.json](__tests__/fixtures/explore-path-pinning/package.json)
- [__tests__/fixtures/explore-path-pinning/src/lib/background-image-table.ts](__tests__/fixtures/explore-path-pinning/src/lib/background-image-table.ts)
- [__tests__/fixtures/explore-path-pinning/src/lib/background-store.ts](__tests__/fixtures/explore-path-pinning/src/lib/background-store.ts)
- [__tests__/fixtures/explore-path-pinning/src/lib/runs-store.ts](__tests__/fixtures/explore-path-pinning/src/lib/runs-store.ts)
- [__tests__/fixtures/explore-path-pinning/src/routes/(protected)/chat-window/+page.ts](__tests__/fixtures/explore-path-pinning/src/routes/(protected)/chat-window/+page.ts)
- [__tests__/fixtures/explore-path-pinning/src/routes/m/projects/[id]/runs/[runId]/+page.ts](__tests__/fixtures/explore-path-pinning/src/routes/m/projects/[id]/runs/[runId]/+page.ts)
- [__tests__/graph.test.ts](__tests__/graph.test.ts)
- [__tests__/laravel-event-synthesizer.test.ts](__tests__/laravel-event-synthesizer.test.ts)
- [__tests__/mediatr-dispatch-synthesizer.test.ts](__tests__/mediatr-dispatch-synthesizer.test.ts)
- [__tests__/query-paths.test.ts](__tests__/query-paths.test.ts)
- [__tests__/razor-script.test.ts](__tests__/razor-script.test.ts)
- [__tests__/sidekiq-dispatch-synthesizer.test.ts](__tests__/sidekiq-dispatch-synthesizer.test.ts)
- [__tests__/spring-event-synthesizer.test.ts](__tests__/spring-event-synthesizer.test.ts)
- [__tests__/tauri-ipc.test.ts](__tests__/tauri-ipc.test.ts)
- [codegraph-kernel/src/cfnptr.rs](codegraph-kernel/src/cfnptr.rs)
- [docs/benchmarks/explore-allocation-ab-1500.md](docs/benchmarks/explore-allocation-ab-1500.md)
- [docs/design/adaptive-explore-sizing.md](docs/design/adaptive-explore-sizing.md)
- [docs/design/dispatch-synthesizer-backlog.md](docs/design/dispatch-synthesizer-backlog.md)
- [docs/design/dynamic-dispatch-coverage-playbook.md](docs/design/dynamic-dispatch-coverage-playbook.md)
- [docs/design/explore-budget-allocation.md](docs/design/explore-budget-allocation.md)
- [docs/design/template-markup-parser.md](docs/design/template-markup-parser.md)
- [scripts/agent-eval/allocation-fixtures.json](scripts/agent-eval/allocation-fixtures.json)
- [src/context/index.ts](src/context/index.ts)
- [src/extraction/razor-extractor.ts](src/extraction/razor-extractor.ts)
- [src/extraction/razor-script.ts](src/extraction/razor-script.ts)
- [src/graph/traversal.ts](src/graph/traversal.ts)
- [src/mcp/explore-diagnostics.ts](src/mcp/explore-diagnostics.ts)
- [src/resolution/c-fnptr-synthesizer.ts](src/resolution/c-fnptr-synthesizer.ts)
- [src/resolution/callback-synthesizer.ts](src/resolution/callback-synthesizer.ts)
- [src/resolution/tauri-synthesizer.ts](src/resolution/tauri-synthesizer.ts)
- [src/search/query-paths.ts](src/search/query-paths.ts)
- [src/search/query-utils.ts](src/search/query-utils.ts)

</details>



## Purpose and Scope

This document details CodeGraph's context building system, which generates task-specific code context for AI assistants. Context building is the primary mechanism enabling CodeGraph to reduce token usage by 30% and tool calls by 25% when integrated with AI agents [src/mcp/tools.ts:87-88]().

The system takes a natural language task description or precise file path and produces a structured document containing:
- Relevant code symbols discovered through semantic search, identifier extraction, and file path recognition [src/context/index.ts:31-42](), [src/search/query-paths.ts:34-63]().
- Related code discovered through graph traversal and dynamic dispatch synthesis [src/context/index.ts:197-210](), [docs/design/dynamic-dispatch-coverage-playbook.md:45-63]().
- Actual code snippets or structural skeletons extracted adaptively from source files [src/context/index.ts:245-255]().
- Structured metadata about the context, envelope allocation, and diagnostics [src/context/index.ts:25-26](), [src/mcp/explore-diagnostics.ts:12-32]().

Sources: `[src/mcp/tools.ts:87-88]()`, `[src/context/index.ts:25-42]()`, `[src/search/query-paths.ts:34-63]()`, `[docs/design/dynamic-dispatch-coverage-playbook.md:45-63]()`

---

## 1. Query Analysis, Path Pinning, and Semantic Search

The system begins by analyzing the incoming query string. AI agents routinely name files explicitly by path (e.g., SvelteKit bracketed routes like `src/routes/m/projects/[id]/runs/[runId]/+page.svelte`) [src/search/query-paths.ts:4-7](). 

### Path Recognition and Query Stripping
- **Pre-gate (`queryMightContainPaths`)**: Checks cheaply for slashes, dot-extensions, or kebab basenames before parsing `[src/search/query-paths.ts:87-91]()`.
- **Path Resolution (`extractQueryPaths`)**: Resolves path spans against the indexed file list. Resolved paths are pinned as first-class admission items with guaranteed budget, while the path spans are stripped from the query to prevent identifier fragment pollution in FTS `[src/search/query-paths.ts:18-32]()`.
- **Identifier Extraction (`extractSymbolsFromQuery`)**: Recognizes `CamelCase`, `snake_case`, `SCREAMING_SNAKE`, and `dot.notation` patterns while filtering common English stop words and generic code noise `[src/search/query-utils.ts:60-78]()`, `[src/context/index.ts:52-141]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""Query: 'fix BaseClass value calculation in src/base.ts'""]
    end

    subgraph "Query Analysis Layer"
        PathExt[""extractQueryPaths()<br/>Pins: src/base.ts""]
        SymExt[""extractSymbolsFromQuery()<br/>Symbols: BaseClass, value""]
        FTS[""QueryBuilder.searchNodesFTS()<br/>BM25 + prefix matching""]
    end

    subgraph "Code Entity Space"
        FileNode[""File: src/base.ts""]
        ClassNode[""class: BaseClass<br/>(src/base.ts:32-42)""]
        MethodNode[""method: getValue<br/>(src/base.ts:39-41)""]
    end

    NL --> PathExt
    NL --> SymExt
    PathExt --> FileNode
    SymExt --> FTS
    FTS --> ClassNode
    FTS --> MethodNode
```

Sources: `[src/search/query-paths.ts:18-91]`, `[src/context/index.ts:52-141]`, `[src/search/query-utils.ts:60-78]`

---

## 2. Graph Traversal and Dynamic Dispatch Synthesis

CodeGraph expands context by traversing structural and reference relationships, incorporating synthesized edges for dynamic dispatch patterns.

### Traversal Logic and Entity Mapping

The `ContextBuilder` filters for high-value node kinds (`function`, `method`, `class`, `interface`, `route`) and discards low-value structural noise like imports `[src/context/index.ts:159-174]()`. It uses `GraphTraverser.traverseBFS` to explore outward from entry points, enforcing edge-identity and enqueue-once guards to preserve parallel edges `[src/graph/traversal.ts:48-145]()`. Furthermore, `synthesizeCallbackEdges` and `cFnPointerDispatchEdges` handle dynamic dispatch patterns such as event emitters, closure collections, and function pointer tables `[docs/design/dynamic-dispatch-coverage-playbook.md:45-92]()`, `[src/resolution/c-fnptr-synthesizer.ts:1-49]()`.

### Bridging Natural Language to Code Entity Space

The diagram below illustrates how natural language terms resolve to concrete code entities and heuristic synthesis edges in the SQLite database:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserNL[""Query: 'how does run_builtin invoke cmd_add in cmd.c?'""]
    end

    subgraph "Code Entity Space (SQLite nodes table)"
        Dispatcher[""function: run_builtin<br/>(cmd.c:64-66)""]
        Handler[""function: cmd_add<br/>(cmd.c:55)""]
    end

    subgraph "Graph Edge Space (SQLite edges table)"
        Synth[""edge: synthesizedBy=fn-pointer-dispatch<br/>(via: cmd.fn)""]
    end

    UserNL -.->|FTS Match| Dispatcher
    UserNL -.->|FTS Match| Handler
    Dispatcher -->|calls / indirect| Synth
    Synth -->|synthesized target| Handler
```

Sources: `[src/context/index.ts:159-174]`, `[src/graph/traversal.ts:48-145]`, `[docs/design/dynamic-dispatch-coverage-playbook.md:45-92]`, `[src/resolution/c-fnptr-synthesizer.ts:1-49]`

---

## 3. Adaptive Proportional Allocation and Diagnostics

CodeGraph implements **Relevance-Proportional Allocation (CG-12)** and **Displacement Guards (CG-31)** to allocate output byte envelopes among candidate files `[src/mcp/explore-diagnostics.ts:96-124]()`.

### Allocation Mechanics
1. **Relevance Cliff**: Files falling below a relative threshold (`clamp(topScore * 0.2, 1, 10)`) are clipped to pointers rather than full source text `[docs/design/explore-budget-allocation.md:120-125]()`.
2. **Proportional Allowance**: Bytes are reserved per file based on graph mass and relevance score before rendering begins `[src/mcp/explore-diagnostics.ts:104-114]()`.
3. **Funded Ceiling**: Validates that a file rendering a large cluster does not prematurely consume reservations owed to unreached files lower in the rank `[src/mcp/explore-diagnostics.ts:115-124]()`.
4. **Session-Aware Dedup**: Tracks what has already been delivered across an MCP session, replacing repeated blocks with compact back-references (`dedupSavedChars`) `[src/mcp/explore-diagnostics.ts:134-136]()`.

```mermaid
flowchart TB
    Candidates[""Ranked Candidate Files""]
    Cliff[""Relevance Cliff Gate<br/>Drop files below threshold""]
    Proportional[""Proportional Allocator (CG-12)<br/>Reserve bytes per file share""]
    Guard[""Displacement Guard (CG-31)<br/>Check spendable vs funded ceiling""]
    Render[""Render Loop<br/>Whole, Clusters, or Skeletons""]
    Dedup[""Session Dedup (CG-18)<br/>Back-ref previously sent spans""]
    Output[""Final Bounded Envelope<br/>Delivered to Agent""]

    Candidates --> Cliff
    Cliff -->|Passes threshold| Proportional
    Proportional --> Guard
    Guard --> Render
    Render --> Dedup
    Dedup --> Output
```

Sources: `[src/mcp/explore-diagnostics.ts:96-140]`, `[docs/design/explore-budget-allocation.md:1-125]`

---

## 4. Output Formatting and Configuration Controls

The context building system formats output for optimal LLM consumption and incorporates repository configuration rules.

### Formatting Options
- **Markdown (`formatContextAsMarkdown`)**: Produces structured markdown with file headers, line ranges, and elided structural outlines for large containers `[src/context/formatter.ts:1-120]()`.
- **JSON (`formatContextAsJson`)**: Outputs machine-readable JSON payloads containing full node maps, edge lists, and code blocks for API embedding `[src/context/formatter.ts:121-200]()`.

### Configuration Controls
- **Deprioritization (`deprioritize`)**: Paths configured in `codegraph.json` remain fully indexed for reference queries but receive ranking penalties to ensure core product code surfaces ahead of generated tests or peripheral fixtures.
- **Low-Confidence Signals**: Queries resulting in weak matches or incomplete subgraphs emit a `LOW_CONFIDENCE_MARKER`, prompting the AI assistant to broaden search parameters or execute targeted tool calls `[src/context/index.ts:29-32]()`.

Sources: `[src/context/formatter.ts:1-200]`, `[src/context/index.ts:29-32]`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [__tests__/daemon-client-liveness.test.ts](__tests__/daemon-client-liveness.test.ts)
- [__tests__/mcp-daemon.test.ts](__tests__/mcp-daemon.test.ts)
- [__tests__/mcp-index-version-warning.test.ts](__tests__/mcp-index-version-warning.test.ts)
- [__tests__/mcp-initialize.test.ts](__tests__/mcp-initialize.test.ts)
- [__tests__/mcp-tool-call-arguments.test.ts](__tests__/mcp-tool-call-arguments.test.ts)
- [__tests__/proxy-liveness-watchdog.test.ts](__tests__/proxy-liveness-watchdog.test.ts)
- [__tests__/proxy-shutdown.test.ts](__tests__/proxy-shutdown.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/daemon.ts](src/mcp/daemon.ts)
- [src/mcp/engine.ts](src/mcp/engine.ts)
- [src/mcp/index-version-warning.ts](src/mcp/index-version-warning.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/mcp/session.ts](src/mcp/session.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



This document provides a technical high-level overview of CodeGraph's internal architecture and implementation. It introduces the major subsystems, core data flow patterns, and architectural splits that enable fast, local-first code intelligence for AI assistants.

For detailed technical dives into each major subsystem, refer to the respective child pages:
- [System Architecture Overview](#6.1) — High-level architecture: major subsystems, data flow, CLI/MCP/library interfaces, daemon mode, proxy/engine/session split, worker pools, locking, and how components interact
- [Extraction Pipeline](#6.2) — Detailed explanation of code extraction: file scanning, Tree-sitter parsing, AST visiting, node/edge creation, worker threads, generated-file detection, extraction versioning, and language-specific extractors (including SFC/template extractors)
- [Reference Resolution System](#6.3) — Explain cross-file reference resolution: unresolved references, import resolution, name matching, type/receiver inference, language-specific scoping (Dart, Go, Swift, C++, VB.NET), and confidence scoring
  - [Framework Resolvers](#6.3.1) — Document the framework resolver plugin system and built-in framework resolvers
  - [Dispatch and Callback Synthesizers](#6.3.2) — Explain heuristic edge synthesis for dynamic dispatch and event emitters
- [Storage Layer](#6.4) — Document SQLite schema, QueryBuilder, migrations, caching, prepared statements, WAL mode/valve, store workers, and database optimization
- [Query and Traversal System](#6.5) — Explain graph query capabilities: search (FTS5, identifier segments, pattern matching), traversal algorithms, call graphs, impact analysis, dead code, branch guards, and ranking
- [Native Rust Kernel](#6.6) — Document the native Rust extraction kernel: architecture, supported languages, ABI/buffer wire contract, parity validation harnesses, performance characteristics, and the defer/fallback mechanism to WASM

---

## System Overview

CodeGraph is structured as a layered pipeline that transforms source files into a semantic knowledge graph. The system is designed to be local-first, performing all parsing and indexing on the user's machine without external network dependencies. It utilizes `node:sqlite` for its storage backend, ensuring a zero-native-build footprint by leveraging the SQLite engine bundled with Node.js [src/index.ts:33-36]().

### Core Architecture Diagram

This diagram bridges natural language system roles to the specific codebase entities (`src/bin/codegraph.ts`, `CodeGraph`, `ExtractionOrchestrator`, `ReferenceResolver`, `QueryBuilder`) that implement them.

```mermaid
graph TB
    subgraph "PublicInterface"
        CLI["src/bin/codegraph.ts"]
        MCPServer["src/mcp/index.ts"]
        LibraryAPI["src/index.ts"]
    end
    
    subgraph "MCPDaemonArchitecture"
        Proxy["src/mcp/proxy.ts"]
        Daemon["src/mcp/daemon.ts"]
        MCPEngine["src/mcp/engine.ts"]
        MCPSession["src/mcp/session.ts"]
    end
    
    subgraph "ExtractionLayer"
        ExtractionOrchestrator["src/extraction/index.ts"]
        ParseWorker["src/extraction/parse-pool.ts"]
        RustKernel["src/extraction/kernel.ts"]
    end
    
    subgraph "ResolutionLayer"
        ReferenceResolver["src/resolution/index.ts"]
    end
    
    subgraph "StorageLayer"
        SQLite[("codegraph.db")]
        QueryBuilder["src/db/queries.ts"]
    end
    
    CLI --> LibraryAPI
    MCPServer --> Proxy
    Proxy --> Daemon
    Daemon --> MCPEngine
    MCPEngine --> MCPSession
    MCPSession --> LibraryAPI
    
    LibraryAPI --> ExtractionOrchestrator
    LibraryAPI --> ReferenceResolver
    
    ExtractionOrchestrator --> ParseWorker
    ExtractionOrchestrator --> RustKernel
    
    ExtractionOrchestrator --> QueryBuilder
    ReferenceResolver --> QueryBuilder
    QueryBuilder --> SQLite
```

**Sources:** [src/index.ts:33-64](), [src/mcp/index.ts:37-53](), [src/extraction/index.ts:21-28]()

---

## Data Model

CodeGraph represents codebases as a directed property graph with core entities defined in `src/types.ts`.

### Core Data Entities

| Entity | Description | Code Pointer |
|------|-----------|-------------|
| **Node** | Represents code symbols like functions, classes, or routes. Includes metadata like `signature`, `docstring`, and `qualifiedName`. | `Node` [src/types.ts:140-209]() |
| **Edge** | Represents relationships like `calls`, `references`, or `implements`. Includes `provenance` (tree-sitter, scip, or heuristic). | `Edge` [src/types.ts:214-235]() |
| **File** | Metadata about tracked files, including `contentHash` for incremental sync and `nodeCount`. | `FileRecord` [src/types.ts:240-261]() |
| **Unresolved** | A reference (e.g., an import or callback) that hasn't been linked to a target node yet. | `UnresolvedReference` [src/types.ts:1-27]() |

### Node and Edge Kinds

CodeGraph supports 40+ programming languages and dialects. The extraction process identifies specific symbol types and their relationships via well-defined union types.

- **Node Kinds**: Includes structural elements like `class`, `function`, `method`, `struct`, `interface`, and specialized constructs like `route` [src/types.ts:22-48]().
- **Edge Kinds**: Relationships ranging from ownership (`contains`) to behavior (`calls`, `instantiates`, `navigates`) and type hierarchy (`extends`, `implements`) [src/types.ts:64-78]().

**Sources:** [src/types.ts:22-261](), [src/db/queries.ts:30-47]()

---

## Subsystem Interactions

### Indexing and Resolution Data Flow

The indexing process is deterministic and derived from AST analysis via Tree-sitter WASM grammars or the native Rust kernel [src/extraction/index.ts:21-27]().

```mermaid
sequenceDiagram
    participant App as "CodeGraph.indexAll()"
    participant EO as "ExtractionOrchestrator"
    participant PW as "ParseWorkerPool"
    participant RK as "materializeKernelResult()"
    participant RR as "ReferenceResolver"
    participant DB as "QueryBuilder"
    
    App->>EO: indexAll()
    loop For each file
        alt Native Kernel Supported
            EO->>RK: materializeKernelResult()
        else WASM Fallback
            EO->>PW: parse file
        end
        EO->>DB: insertNode() & insertUnresolved()
    end
    App->>RR: resolveAll()
    RR->>DB: getUnresolvedReferences()
    loop For each Unresolved
        RR->>RR: Match via ImportResolver/Frameworks
        RR->>DB: insertEdge()
    end
```

**Sources:** [src/extraction/index.ts:21-39](), [src/db/queries.ts:1-30]()

---

## Core Subsystems Overview

### System Architecture Overview
The system architecture coordinates multiple interfaces (CLI, MCP daemon/proxy mode, and programmatic library API) alongside worker pools and file watchers. For high-level details, concurrency control, and daemon lifecycles, see [System Architecture Overview](#6.1).

### Extraction Pipeline
Handles source code scanning, Tree-sitter parsing, and AST visiting. It employs worker threads to parallelize extraction and detects generated files to optimize indexing. For details, see [Extraction Pipeline](#6.2).

### Reference Resolution System
Performs cross-file reference resolution, import matching, type inference, and scoped name resolution across various languages. It also supports framework resolvers and dynamic dispatch synthesizers. For details, see [Reference Resolution System](#6.3).

### Storage Layer
Manages the SQLite database schema, prepared statements, `QueryBuilder`, database migrations, caching, and WAL mode valve configurations. For details, see [Storage Layer](#6.4).

### Query and Traversal System
Powers full-text search (FTS5), identifier segment tokenization, graph traversal algorithms, call graphs, impact analysis, and ranking mechanisms. For details, see [Query and Traversal System](#6.5).

### Native Rust Kernel
Provides high-performance native extraction for supported languages, defining an ABI buffer wire contract with parity validation and a seamless fallback mechanism to WASM. For details, see [Native Rust Kernel](#6.6).

**Sources:** [src/index.ts:33-55](), [src/extraction/index.ts:21-39](), [src/db/queries.ts:1-30]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-unlock.test.ts](__tests__/cli-unlock.test.ts)
- [__tests__/daemon-client-liveness.test.ts](__tests__/daemon-client-liveness.test.ts)
- [__tests__/daemon-lock-holder.test.ts](__tests__/daemon-lock-holder.test.ts)
- [__tests__/daemon-manager.test.ts](__tests__/daemon-manager.test.ts)
- [__tests__/daemon-registry.test.ts](__tests__/daemon-registry.test.ts)
- [__tests__/dominant-file-cache.test.ts](__tests__/dominant-file-cache.test.ts)
- [__tests__/index-command.test.ts](__tests__/index-command.test.ts)
- [__tests__/index-recovery-off-thread.test.ts](__tests__/index-recovery-off-thread.test.ts)
- [__tests__/lazy-engine-eager.ts](__tests__/lazy-engine-eager.ts)
- [__tests__/lazy-engine.test.ts](__tests__/lazy-engine.test.ts)
- [__tests__/mcp-daemon.test.ts](__tests__/mcp-daemon.test.ts)
- [__tests__/mcp-index-version-warning.test.ts](__tests__/mcp-index-version-warning.test.ts)
- [__tests__/mcp-initialize.test.ts](__tests__/mcp-initialize.test.ts)
- [__tests__/mcp-stdout-failure.test.ts](__tests__/mcp-stdout-failure.test.ts)
- [__tests__/mcp-tool-call-arguments.test.ts](__tests__/mcp-tool-call-arguments.test.ts)
- [__tests__/proxy-liveness-watchdog.test.ts](__tests__/proxy-liveness-watchdog.test.ts)
- [__tests__/proxy-shutdown.test.ts](__tests__/proxy-shutdown.test.ts)
- [__tests__/query-pool.test.ts](__tests__/query-pool.test.ts)
- [__tests__/stdout-teardown.test.ts](__tests__/stdout-teardown.test.ts)
- [__tests__/writer-lock.test.ts](__tests__/writer-lock.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/lazy-engine.ts](src/lazy-engine.ts)
- [src/mcp/daemon-manager.ts](src/mcp/daemon-manager.ts)
- [src/mcp/daemon-paths.ts](src/mcp/daemon-paths.ts)
- [src/mcp/daemon-registry.ts](src/mcp/daemon-registry.ts)
- [src/mcp/daemon.ts](src/mcp/daemon.ts)
- [src/mcp/engine.ts](src/mcp/engine.ts)
- [src/mcp/index-version-warning.ts](src/mcp/index-version-warning.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/process-identity.ts](src/mcp/process-identity.ts)
- [src/mcp/project-lifecycle.ts](src/mcp/project-lifecycle.ts)
- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/mcp/query-pool.ts](src/mcp/query-pool.ts)
- [src/mcp/query-worker.ts](src/mcp/query-worker.ts)
- [src/mcp/session.ts](src/mcp/session.ts)
- [src/mcp/stdout-teardown.ts](src/mcp/stdout-teardown.ts)
- [src/mcp/transport.ts](src/mcp/transport.ts)
- [src/mcp/writer-lock.ts](src/mcp/writer-lock.ts)

</details>



## Purpose and Scope

This document provides a technical overview of CodeGraph's internal architecture, describing the major subsystems, their interactions, and data flows. It covers the entry points (CLI, MCP server, and library API), the core processing pipeline, the shared daemon/proxy/engine split, worker pools, locking mechanisms, and the storage layer.

For detailed information about specific subsystems, see:
- Extraction pipeline implementation: [6.2]()
- Reference resolution system: [6.3]()
- Storage layer details: [6.4]()
- Query and traversal algorithms: [6.5]()

---

## System Entry Points and MCP Runtime Modes

CodeGraph exposes three primary external interfaces that all converge on the core `CodeGraph` orchestrator class (`src/index.ts`) or the shared MCP engine (`src/mcp/engine.ts`).

### Entry Point Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["codegraph CLI"]
        NPM["Library API"]
        MCP["MCP Server"]
    end
    
    subgraph "CodeEntitySpace"
        BinCli["src/bin/codegraph.ts"]
        LibApi["src/index.ts:CodeGraph"]
        McpIndex["src/mcp/index.ts:MCPServer"]
        McpEngine["src/mcp/engine.ts:MCPEngine"]
        McpSession["src/mcp/session.ts:MCPSession"]
    end
    
    CLI -->|"invokes"| BinCli
    NPM -->|"imports"| LibApi
    MCP -->|"connects"| McpIndex
    
    BinCli -->|"new CodeGraph()"| LibApi
    McpIndex -->|"instantiates"| McpEngine
    McpEngine -->|"spawns"| McpSession
```

Sources: [src/bin/codegraph.ts:1-24](), [src/index.ts:139-177](), [src/mcp/index.ts:37-53](), [src/mcp/engine.ts:82-106](), [src/mcp/session.ts:107-130]()

### MCP Runtime Modes

To support concurrent AI agents (such as Claude Code, Cursor, or Codex) without redundant file watching or database contention, the MCP server (`src/mcp/index.ts`) operates in one of three modes:

*   **Direct Mode**: A single process runs one `MCPServer` directly over `stdio`. It is used when opted out via `CODEGRAPH_NO_DAEMON=1`, when no `.codegraph/` directory is reachable, or if daemon bootstrap fails [src/mcp/index.ts:19-22]().
*   **Proxy Mode**: A thin stdio-to-socket pipe (`src/mcp/proxy.ts`) connecting the AI assistant to the shared background daemon. The proxy verifies the daemon version via a hello handshake and runs a PPID watchdog to reap itself if the host process is terminated with `SIGKILL` [src/mcp/index.ts:22-24](), [src/mcp/proxy.ts:4-19]().
*   **Daemon Mode**: A detached background process (`src/mcp/daemon.ts`) running in its own session group that serves multiple proxy connections over a Unix-domain socket or Windows named pipe. All connected sessions share a single `MCPEngine`, a single file watcher (inotify set), and a single SQLite database handle in WAL mode [src/mcp/index.ts:25-29](), [src/mcp/daemon.ts:1-41]().

Sources: [src/mcp/index.ts:17-35](), [src/mcp/proxy.ts:4-19](), [src/mcp/daemon.ts:1-41]()

---

## Core Component Architecture and Subsystems

The internal architecture separates graph extraction, reference resolution, storage, and agent interaction into modular subsystems coordinated through `CodeGraph` and `MCPEngine`.

### Subsystem Interaction Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SubsystemMgmt["Subsystem Management"]
        ProcessingPools["Processing & Worker Pools"]
        StorageQueries["Storage & Queries"]
    end

    subgraph "CodeEntitySpace"
        CG["src/index.ts:CodeGraph"]
        Engine["src/mcp/engine.ts:MCPEngine"]
        ParsePool["src/extraction/parse-pool.ts:ParsePool"]
        QueryPool["src/mcp/query-pool.ts:QueryPool"]
        DbConn["src/db/index.ts:DatabaseConnection"]
        QueryBuilder["src/db/queries.ts:QueryBuilder"]
    end
    
    SubsystemMgmt --> CG
    SubsystemMgmt --> Engine
    ProcessingPools --> ParsePool
    ProcessingPools --> QueryPool
    StorageQueries --> DbConn
    StorageQueries --> QueryBuilder

    CG -->|"initializes"| DbConn
    CG -->|"uses"| QueryBuilder
    CG -->|"delegates parsing"| ParsePool
    Engine -->|"shares"| CG
    Engine -->|"dispatches reads"| QueryPool
    QueryPool -->|"queries via WAL"| DbConn
```

Sources: [src/index.ts:139-177](), [src/mcp/engine.ts:82-106](), [src/extraction/parse-pool.ts:39-45](), [src/mcp/query-pool.ts:155-165]()

### Worker Pools and Concurrency

CodeGraph offloads heavy computational tasks to dedicated worker thread pools to ensure that the main event loop remains responsive:

*   **Parse Worker Pool (`ParsePool`)**: Distributes Tree-sitter AST parsing across multiple worker threads (`src/extraction/parse-pool.ts`). Each worker maintains its own WASM heap and is recycled after a set number of parses (`DEFAULT_RECYCLE_INTERVAL = 250`) to reclaim memory [src/extraction/parse-pool.ts:6-28](), [src/extraction/parse-pool.ts:60-61]().
*   **Query Worker Pool (`QueryPool`)**: Offloads CPU-intensive read-tool executions (such as `codegraph_explore` and `codegraph_search`) in the shared daemon [src/mcp/query-pool.ts:1-24](). It features lazy growth, crash recovery with job retries, and a soft timeout backstop that returns success-shaped busy guidance rather than failing client requests [src/mcp/query-pool.ts:141-153](), [src/mcp/query-pool.ts:155-165]().
*   **Main-Thread Liveness Watchdog (`installMainThreadWatchdog`)**: A separate subprocess monitoring the main event loop via heartbeat checks (`src/mcp/liveness-watchdog.ts`). It includes disk-progress deferral (`progressPaths`), which inspects SQLite WAL file size and modification timestamps to prevent false-positive terminations during heavy synchronous I/O operations [src/mcp/liveness-watchdog.ts:1-52](), [src/mcp/liveness-watchdog.ts:139-152]().

Sources: [src/extraction/parse-pool.ts:1-28](), [src/mcp/query-pool.ts:1-24](), [src/mcp/liveness-watchdog.ts:1-52]()

---

## Data Processing Pipeline and Extraction Flow

When a project is indexed or synced, source files travel through a multi-stage pipeline from scanning to SQLite persistence.

### Pipeline Flow Architecture

```mermaid
graph LR
    subgraph "ScanningPhase"
        Scan["src/extraction/index.ts:scanFiles()"]
    end
    
    subgraph "ParsingPhase"
        ParsePool["src/extraction/parse-pool.ts:ParsePool"]
        Parser["src/extraction/tree-sitter.ts:extractFromSource()"]
    end
    
    subgraph "StoragePhase"
        Qb["src/db/queries.ts:QueryBuilder"]
        Db["src/db/index.ts:DatabaseConnection"]
    end
    
    Scan -->|"file list"| ParsePool
    ParsePool -->|"tasks"| Parser
    Parser -->|"AST nodes & edges"| Qb
    Qb -->|"transactions"| Db
```

Sources: [src/extraction/index.ts:78-105](), [src/extraction/parse-pool.ts:49-54](), [src/db/queries.ts:216-231]()

---

## Storage Layer and Concurrency Control

The storage layer uses SQLite in WAL mode managed by `DatabaseConnection` (`src/db/index.ts`) and `QueryBuilder` (`src/db/queries.ts`). 

### Concurrency and Locking Mechanisms

*   **In-Process Mutex**: An `indexMutex` inside the `CodeGraph` class prevents concurrent indexing operations within the same process [src/index.ts:155-155]().
*   **Cross-Process File Lock**: A `FileLock` placed at `.codegraph/codegraph.lock` synchronizes writer access across separate CLI invocations or proxy/direct servers [src/index.ts:171-173]().
*   **Daemon Lock Arbitration**: Detached daemons coordinate using atomic `O_EXCL` lockfiles (`.codegraph/daemon.pid`) to ensure exactly one daemon instance runs per project root [src/mcp/daemon.ts:31-33](), [src/mcp/daemon.ts:50-56]().
*   **Project Leasing (`acquireProject`)**: MCP engines manage references to projects using shared leases (`src/mcp/project-lifecycle.ts`), coordinating catch-up syncs, writer slots, and liveness watchdog progress paths [src/mcp/project-lifecycle.ts:38-66](), [src/mcp/project-lifecycle.ts:158-166]().

Sources: [src/index.ts:141-173](), [src/mcp/daemon.ts:31-56](), [src/mcp/project-lifecycle.ts:38-66]()

---

# Page: Extraction Pipeline

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [__tests__/cfml-create-object.test.ts](__tests__/cfml-create-object.test.ts)
- [__tests__/cfml-embedded-parse-warning.test.ts](__tests__/cfml-embedded-parse-warning.test.ts)
- [__tests__/cfml-include.test.ts](__tests__/cfml-include.test.ts)
- [__tests__/cfml-inheritance-resolution.test.ts](__tests__/cfml-inheritance-resolution.test.ts)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/fixtures/kernel-parity/torture.py](__tests__/fixtures/kernel-parity/torture.py)
- [__tests__/function-ref.test.ts](__tests__/function-ref.test.ts)
- [__tests__/generated-detection.test.ts](__tests__/generated-detection.test.ts)
- [__tests__/kernel-python-call-fabrication.test.ts](__tests__/kernel-python-call-fabrication.test.ts)
- [__tests__/lazy-frameworks-eager.ts](__tests__/lazy-frameworks-eager.ts)
- [__tests__/lazy-frameworks.test.ts](__tests__/lazy-frameworks.test.ts)
- [__tests__/parse-pool.test.ts](__tests__/parse-pool.test.ts)
- [__tests__/python-attr-chain.test.ts](__tests__/python-attr-chain.test.ts)
- [__tests__/python-attr-types.test.ts](__tests__/python-attr-types.test.ts)
- [__tests__/python-generic-bases.test.ts](__tests__/python-generic-bases.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [__tests__/svelte-self-closing-script.test.ts](__tests__/svelte-self-closing-script.test.ts)
- [__tests__/swiftui-viewer-noise.test.ts](__tests__/swiftui-viewer-noise.test.ts)
- [__tests__/ui-effects.test.ts](__tests__/ui-effects.test.ts)
- [__tests__/ui-entry-model.test.ts](__tests__/ui-entry-model.test.ts)
- [__tests__/ui-entrypoints-api.test.ts](__tests__/ui-entrypoints-api.test.ts)
- [__tests__/ui-highlight.test.ts](__tests__/ui-highlight.test.ts)
- [__tests__/vue-self-closing-script.test.ts](__tests__/vue-self-closing-script.test.ts)
- [__tests__/vue-template-calls.test.ts](__tests__/vue-template-calls.test.ts)
- [__tests__/vue-tsx-script.test.ts](__tests__/vue-tsx-script.test.ts)
- [codegraph-kernel/src/python.rs](codegraph-kernel/src/python.rs)
- [docs/design/function-ref-capture.md](docs/design/function-ref-capture.md)
- [src/context/formatter.ts](src/context/formatter.ts)
- [src/extraction/astro-extractor.ts](src/extraction/astro-extractor.ts)
- [src/extraction/cfml-extractor.ts](src/extraction/cfml-extractor.ts)
- [src/extraction/extraction-version.ts](src/extraction/extraction-version.ts)
- [src/extraction/function-ref.ts](src/extraction/function-ref.ts)
- [src/extraction/generated-detection.ts](src/extraction/generated-detection.ts)
- [src/extraction/languages/cfscript.ts](src/extraction/languages/cfscript.ts)
- [src/extraction/languages/php.ts](src/extraction/languages/php.ts)
- [src/extraction/lazy-frameworks.ts](src/extraction/lazy-frameworks.ts)
- [src/extraction/liquid-extractor.ts](src/extraction/liquid-extractor.ts)
- [src/extraction/parse-pool.ts](src/extraction/parse-pool.ts)
- [src/extraction/parse-worker.ts](src/extraction/parse-worker.ts)
- [src/extraction/sfc-script.ts](src/extraction/sfc-script.ts)
- [src/extraction/svelte-extractor.ts](src/extraction/svelte-extractor.ts)
- [src/extraction/syntax-tokens.ts](src/extraction/syntax-tokens.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/extraction/vue-extractor.ts](src/extraction/vue-extractor.ts)
- [src/extraction/vue-template-calls.ts](src/extraction/vue-template-calls.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/shopify-themes.ts](src/resolution/shopify-themes.ts)
- [src/resolution/types.ts](src/resolution/types.ts)
- [src/ui-server/api/effects.ts](src/ui-server/api/effects.ts)
- [src/ui-server/api/entrypoints.ts](src/ui-server/api/entrypoints.ts)
- [src/ui-server/highlight/languages.ts](src/ui-server/highlight/languages.ts)
- [vitest.config.mts](vitest.config.mts)

</details>



## Purpose and Scope

The Extraction Pipeline is the subsystem responsible for transforming source code files into a knowledge graph representation. It scans project directories, parses code using Tree-sitter grammars and native Rust kernel walkers (`codegraph-kernel`), extracts code symbols (functions, classes, methods, variables, etc.) as nodes, and creates edges representing relationships (`contains`, `calls`, `extends`, `references`). This page covers the extraction process from file discovery through AST traversal to node/edge creation, worker thread management, generated-file detection, extraction versioning (`EXTRACTION_VERSION`), and specialized template/SFC extractors.

Sources: [src/extraction/extraction-version.ts:1-24](), [src/extraction/parse-worker.ts:1-24](), [__tests__/extraction.test.ts:106-130]()

---

## Extraction Pipeline Overview

The extraction pipeline executes in sequential phases for each file. Parsing and extraction logic is primarily executed in a native Rust kernel for performance (`codegraph-kernel`), with a TypeScript fallback (`extractFromSource`) for unsupported platforms or syntax errors [src/extraction/parse-worker.ts:73-116]().

**Diagram: Extraction Pipeline Flow**

```mermaid
flowchart TB
    Input["SourceFile"]
    
    subgraph Phase1["Phase 1: File Discovery and Language Detection"]
        Scan["scanDirectoryAsync"]
        Detect["detectLanguage"]
        Check["isLanguageSupported"]
    end
    
    subgraph Phase2["Phase 2: Parallel Parsing and Extraction"]
        Pool["ParseWorkerPool"]
        Kernel["tryKernelExtractRaw"]
        Fallback["extractFromSource"]
        Result["ExtractionResult"]
    end
    
    subgraph Phase3["Phase 3: Storage Preparation"]
        StoreWorker["store-worker.ts"]
        Decode["materializeKernelResult"]
        Finalize["finalizeStoreBundle"]
    end
    
    subgraph Phase4["Phase 4: Database Persistence"]
        SQLite["QueryBuilder.storeFileBundle"]
    end
    
    Input --> Scan
    Scan --> Detect
    Detect --> Check
    Check --> Pool
    Pool --> Kernel
    Kernel -- "Success" --> Result
    Kernel -- "Fail or Unsupported" --> Fallback
    Fallback --> Result
    Result --> StoreWorker
    StoreWorker --> Decode
    Decode --> Finalize
    Finalize --> SQLite
```

Sources: [src/extraction/parse-worker.ts:67-126](), [__tests__/extraction.test.ts:13-14]()

---

## Phase 1: File Discovery and Language Detection

### File Scanning

The extraction subsystem discovers project files while respecting ignore patterns and size ceilings [__tests__/extraction.test.ts:13-13](). Files larger than the size limit are skipped to prevent exhausting memory limits. The scanner identifies generated files via path patterns and content headers to down-rank them in search results [src/resolution/name-matcher.ts:28-28]().

### Default Exclusions

CodeGraph excludes common dependency and build directories by default to keep the graph focused on first-party source code.
- **JS/TS**: `node_modules`, `.next`, `.svelte-kit`, `dist`
- **Python**: `__pycache__`, `.venv`
- **Build Output**: `build`, `out`, `.output`

### Language Detection

The `detectLanguage()` function maps file extensions to language identifiers [__tests__/extraction.test.ts:106-130](). It identifies formats including `arkts` (.ets), `erlang` (.erl), `python` (.py), `go` (.go), `rust` (.rs), `java` (.java), `c` (.c), `cpp` (.cpp), `csharp` (.cs), `php` (.php), `ruby` (.rb), `swift` (.swift), `kotlin` (.kt), `dart` (.dart), and `objc` (.m/.mm) [__tests__/extraction.test.ts:106-172](). Special logic inspects C-style headers (`.h`), which may be C or C++ depending on content signals [__tests__/extraction.test.ts:134-142]().

Sources: [src/resolution/name-matcher.ts:28-28](), [__tests__/extraction.test.ts:13-14](), [__tests__/extraction.test.ts:106-172]()

---

## Phase 2: Parallel Parsing & Extraction via Worker Threads

Parsing is performed in parallel using worker threads (`parse-worker.ts`) to maintain responsiveness on the main thread [src/extraction/parse-worker.ts:1-6]().
1. **Recycling & Resets**: Parsers inside workers are periodically reset every 5,000 parses (`PARSER_RESET_INTERVAL`) to manage heap growth [src/extraction/parse-worker.ts:64-123]().
2. **Stderr Filtering**: Emscripten `Aborted()` diagnostic noise from WASM crashes is intercepted at `process.stderr.write` to keep the user terminal clean without suppressing real application diagnostics [src/extraction/parse-worker.ts:40-62]().
3. **Memory Protections**: If WASM throws out-of-memory errors (`memory access out of bounds`), the worker exits with code `1` so the main thread spawns a fresh worker with a clean heap [src/extraction/parse-worker.ts:126-134]().

### Native Rust Kernel (`codegraph-kernel`)

CodeGraph delegates extraction to a native Rust kernel for high-throughput processing:
- **Fast Path**: `tryKernelExtractRaw` extracts flat buffers directly in worker threads and skips structured cloning overhead by passing binary buffers across thread boundaries [src/extraction/parse-worker.ts:101-115]().

Sources: [src/extraction/parse-worker.ts:1-152]()

---

## Phase 3: Code Element Extraction & Tree-sitter Walkers

When the native kernel is bypassed, the fallback path uses `extractFromSource` via `web-tree-sitter` [src/extraction/tree-sitter.ts:1-43](). Each supported language extracts declarations, scopes, and references.

### Extractor Context and Hooks

Language extractors interact with the core extractor through context helpers that Mint code entity nodes (`Node`) [src/extraction/tree-sitter.ts:110-125](), walk statements inside functions to discover calls, and register cross-file reference bindings.

**Diagram: Natural Language Space to Code Entity Space (Callback Capture)**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["'Where is targetCb registered as a callback?'"]
    end

    subgraph "CodeEntitySpace"
        FileNode["file:main.ts"]
        CBNode["function:targetCb"]
        EdgeRef["edge:references"]
        CallSite["function:argRegistrar"]
    end

    Q -.-> CBNode
    Q -.-> CallSite

    FileNode -- "contains" --> CallSite
    CallSite -- "references" --> CBNode
    EdgeRef -.-> CallSite
```

Sources: [src/extraction/tree-sitter.ts:1-43](), [src/extraction/tree-sitter.ts:110-125]()

---

## Phase 4: Generated-File Detection & Extraction Versioning

### Generated-File Detection

CodeGraph flags generated files using heuristic matchers:
- **Header inspection**: Checks for standard banner comments (`@generated`, `DO NOT EDIT`) [src/resolution/name-matcher.ts:28-28]().
- **Minification detection**: Identifies minified bundles via line-length thresholds [src/resolution/name-matcher.ts:28-28]().

### Extraction Versioning

`EXTRACTION_VERSION` tracks the structural depth and shape of extracted nodes and edges [src/extraction/extraction-version.ts:1-24]().
- Bumping `EXTRACTION_VERSION` (currently set to `28`) signals `codegraph status` and `codegraph upgrade` that existing indexes must be rebuilt to incorporate new extractors, resolvers, or syntax rules [src/extraction/extraction-version.ts:9-24]().

Sources: [src/resolution/name-matcher.ts:28-28](), [src/extraction/extraction-version.ts:1-24]()

---

## Phase 5: Specialized Language & Template Extractors

CodeGraph includes specialized extractors for templating languages and structured formats:
- **LiquidExtractor**: Parses Shopify Liquid template files (`.liquid`) and OS 2.0 JSON templates, extracting section references (`{% section 'name' %}` and `sections/*.liquid` JSON mapping), snippet render calls (`{% render 'name' %}`), schemas, and variable assignments (`{% assign %}`, `{% capture %}`) [src/extraction/liquid-extractor.ts:1-61]().

**Diagram: Natural Language Space to Code Entity Space (Template and SFC Routing)**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["'Where is UserService::save called from Liquid or CFML?'"]
    end

    subgraph "CodeEntitySpace"
        TemplateFile["file:template.liquid"]
        JsonTemplate["file:index.json"]
        SectionRef["reference:sections/hero.liquid"]
        MethodNode["function:save"]
    end

    Q -.-> MethodNode
    TemplateFile -- "contains" --> SectionRef
    JsonTemplate -- "references" --> SectionRef
    SectionRef -.-> MethodNode
```

Sources: [src/extraction/liquid-extractor.ts:1-61]()

---

## Phase 6: Storage & Persistence (`StoreWriter`)

The persistence subsystem coordinates data insertion into the SQLite database. It serializes parsed nodes, edges, and unresolved references via batched database transactions, maintaining referential integrity across the knowledge graph [src/extraction/extraction-version.ts:1-24]().

Sources: [src/extraction/extraction-version.ts:1-24]()

---

# Page: Reference Resolution System

# Reference Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [__tests__/ambient-module-imports.test.ts](__tests__/ambient-module-imports.test.ts)
- [__tests__/cpp-block-comment-lines.test.ts](__tests__/cpp-block-comment-lines.test.ts)
- [__tests__/cpp-lookup-memos.test.ts](__tests__/cpp-lookup-memos.test.ts)
- [__tests__/cpp-raw-strings.test.ts](__tests__/cpp-raw-strings.test.ts)
- [__tests__/dotdot-folder-names.test.ts](__tests__/dotdot-folder-names.test.ts)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/flow-library-globals.test.ts](__tests__/flow-library-globals.test.ts)
- [__tests__/kernel-ruby-parity.test.ts](__tests__/kernel-ruby-parity.test.ts)
- [__tests__/parameter-flow.test.ts](__tests__/parameter-flow.test.ts)
- [__tests__/pascal-chained-calls.test.ts](__tests__/pascal-chained-calls.test.ts)
- [__tests__/pascal-delphi-syntax.test.ts](__tests__/pascal-delphi-syntax.test.ts)
- [__tests__/pascal-for-in-var.test.ts](__tests__/pascal-for-in-var.test.ts)
- [__tests__/pascal-nested-routines.test.ts](__tests__/pascal-nested-routines.test.ts)
- [__tests__/pascal-param-attributes.test.ts](__tests__/pascal-param-attributes.test.ts)
- [__tests__/pascal-reference-boundaries.test.ts](__tests__/pascal-reference-boundaries.test.ts)
- [__tests__/pascal-system-calls.test.ts](__tests__/pascal-system-calls.test.ts)
- [__tests__/path-alias-overlap.test.ts](__tests__/path-alias-overlap.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [__tests__/ruby-constructed-receivers.test.ts](__tests__/ruby-constructed-receivers.test.ts)
- [__tests__/ruby-namespaced-receiver.test.ts](__tests__/ruby-namespaced-receiver.test.ts)
- [__tests__/ruby-singleton-methods.test.ts](__tests__/ruby-singleton-methods.test.ts)
- [__tests__/sfc-alias-module-imports.test.ts](__tests__/sfc-alias-module-imports.test.ts)
- [__tests__/sync-module-importers.test.ts](__tests__/sync-module-importers.test.ts)
- [__tests__/ts-qualified-type-names.test.ts](__tests__/ts-qualified-type-names.test.ts)
- [__tests__/tsconfig-baseurl-imports.test.ts](__tests__/tsconfig-baseurl-imports.test.ts)
- [__tests__/tsconfig-extends-aliases.test.ts](__tests__/tsconfig-extends-aliases.test.ts)
- [__tests__/vbnet-bare-member-scope.test.ts](__tests__/vbnet-bare-member-scope.test.ts)
- [__tests__/vbnet-instance-member-refs.test.ts](__tests__/vbnet-instance-member-refs.test.ts)
- [__tests__/vbnet-member-access-scope.test.ts](__tests__/vbnet-member-access-scope.test.ts)
- [__tests__/vbnet-member-access.test.ts](__tests__/vbnet-member-access.test.ts)
- [__tests__/vbnet-project-ties.test.ts](__tests__/vbnet-project-ties.test.ts)
- [__tests__/vbnet-receiver-types.test.ts](__tests__/vbnet-receiver-types.test.ts)
- [__tests__/vbnet-shared-member-refs.test.ts](__tests__/vbnet-shared-member-refs.test.ts)
- [__tests__/vbnet-std-methods.test.ts](__tests__/vbnet-std-methods.test.ts)
- [codegraph-kernel/src/ruby.rs](codegraph-kernel/src/ruby.rs)
- [docs/design/ruby-kernel-port-checklist.md](docs/design/ruby-kernel-port-checklist.md)
- [src/db/parameter-flow-queries.ts](src/db/parameter-flow-queries.ts)
- [src/extraction/languages/pascal-preparse.ts](src/extraction/languages/pascal-preparse.ts)
- [src/extraction/languages/pascal-system.ts](src/extraction/languages/pascal-system.ts)
- [src/extraction/languages/pascal.ts](src/extraction/languages/pascal.ts)
- [src/extraction/languages/ruby.ts](src/extraction/languages/ruby.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/file-limits.ts](src/file-limits.ts)
- [src/resolution/ambient-modules.ts](src/resolution/ambient-modules.ts)
- [src/resolution/cpp-raw-strings.ts](src/resolution/cpp-raw-strings.ts)
- [src/resolution/cpp-supertypes.ts](src/resolution/cpp-supertypes.ts)
- [src/resolution/cpp-type-aliases.ts](src/resolution/cpp-type-aliases.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/module-importers.ts](src/resolution/module-importers.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/parameter-flow.ts](src/resolution/parameter-flow.ts)
- [src/resolution/pascal-scope.ts](src/resolution/pascal-scope.ts)
- [src/resolution/path-aliases.ts](src/resolution/path-aliases.ts)
- [src/resolution/ruby-constant-paths.ts](src/resolution/ruby-constant-paths.ts)
- [src/resolution/types.ts](src/resolution/types.ts)
- [src/resolution/vbnet-receivers.ts](src/resolution/vbnet-receivers.ts)

</details>



The Reference Resolution System is the post-processing subsystem that transforms unresolved cross-file references into concrete edges in the knowledge graph. During extraction (see [Extraction Pipeline](6.2)), the parser captures references to symbols that cannot be immediately resolved to local node IDs. The reference resolution system applies import resolution, name matching, type and receiver inference, language-specific scoping rules (Dart, Go, Swift, C++, VB.NET), framework resolvers, and callback synthesizers to construct a fully connected dependency graph.

For details on framework-specific resolution rules, see [Framework Resolvers](#6.3.1). For details on heuristic edge synthesis for dynamic dispatch, see [Dispatch and Callback Synthesizers](#6.3.2).

---

## Overview and Resolution Flow

The resolver operates on `UnresolvedRef` structures produced during extraction, matching them against known symbols and files to generate `ResolvedRef` records [src/resolution/types.ts:12-48]().

### Natural Language Space to Code Entity Space: Resolution Architecture

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language & Text Space"]
        UR["UnresolvedRef<br/>referenceName: 'calculateTotal'<br/>filePath: 'src/order.ts'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RR["ReferenceResolver<br/>src/resolution/index.ts"]
        IMP["importResolver<br/>src/resolution/import-resolver.ts"]
        NM["nameMatcher<br/>src/resolution/name-matcher.ts"]
        FW["FrameworkResolvers<br/>src/resolution/frameworks/"]
        
        FN["Node<br/>id: 'func:src/billing.ts:calculateTotal:42'<br/>name: 'calculateTotal'"]
    end

    UR --> RR
    RR --> IMP
    RR --> NM
    RR --> FW
    
    IMP -->|Import Match| FN
    NM -->|Exact/Fuzzy Match| FN
    FW -->|Route/Hook Match| FN

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [src/resolution/index.ts:1-25](), [src/resolution/types.ts:12-48](), [src/resolution/import-resolver.ts:1-25]()

---

## Core Resolution Strategies

The resolution orchestrator applies multiple strategies in priority order, backed by cached metadata sets and path alias mappings [src/resolution/index.ts:30-46]().

### 1. Import Resolution
Import resolution traces file imports using language-specific extension rules, barrel files (`index.ts`, `__init__.py`, `mod.rs`), and tsconfig/jsconfig path aliases [src/resolution/import-resolver.ts:11-78](). It validates local monorepo workspace packages to correctly map internal dependencies without falling back to external package stubs [src/resolution/import-resolver.ts:12-14]().

Sources: [src/resolution/import-resolver.ts:1-78]()

### 2. Name Matching and Language-Specific Scoping
When import mappings are absent or ambiguous, name matching resolves symbols using exact matching, qualified name lookups, and language-specific scoping rules [src/resolution/name-matcher.ts:1-18](). To prevent performance degradation on large codebases with ubiquitous method names (e.g., `init`, `render`), an ambiguous name ceiling limits fuzzy fallback matching [src/resolution/name-matcher.ts:47-54]().

Specialized language-specific scoping mechanics include:
*   **Dart:** Resolves dart import prefixes, library visibility scopes, and local block bindings [src/resolution/name-matcher.ts:14-16]().
*   **Go:** Resolves unexported receiver scoping, module package directories, and type-position targets [src/resolution/name-matcher.ts:24]().
*   **Swift:** Handles type path visibility, extended conformances, and scoped method resolution [src/resolution/name-matcher.ts:14]().
*   **C++:** Resolves aliased type names, pointer/reference types, template arguments, include-file relationships, and macro visibility [src/resolution/name-matcher.ts:18-22]().
*   **VB.NET:** Resolves shared member access, project ties, nested types, and receiver type qualifications [src/resolution/name-matcher.ts:17]().

### Natural Language Space to Code Entity Space: Scoping and Disambiguation

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Reference Context"]
        REF["UnresolvedRef<br/>referenceName: 'render'<br/>language: 'cpp'"]
    end

    subgraph CodeEntitySpace["Language-Specific Scoping Engine"]
        NM["matchReference<br/>src/resolution/name-matcher.ts"]
        CPP["cppAliasedTypeName<br/>cppIncludedFile<br/>src/resolution/cpp-type-aliases.ts"]
        VB["matchVbTypedCall<br/>vbnet-receivers.ts"]
        DT["matchDartChainLink<br/>dart-local-scope.ts"]
    end

    subgraph TargetSpace["Resolved Entity"]
        NODE["Node<br/>kind: 'method'<br/>qualifiedName: 'Widget::render'"]
    end

    REF --> NM
    NM --> CPP
    NM --> VB
    NM --> DT
    
    CPP --> NODE
    VB --> NODE
    DT --> NODE

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [src/resolution/name-matcher.ts:1-28](), [src/resolution/cpp-type-aliases.ts:47-60](), [src/resolution/vbnet-receivers.ts:1-17]()

---

## Framework Resolvers

Framework resolvers provide specialized matching logic for web frameworks, UI routers, and component libraries. 

For comprehensive documentation on the plugin system and built-in resolvers (React, React Router, Next.js, Expo Router, Vue/Vue Router, Angular, Svelte/SvelteKit, Astro, Express, NestJS, Laravel, Rails, Spring, Go, Rust, Swift, C#), see [Framework Resolvers](#6.3.1).

Sources: [src/extraction/tree-sitter.ts:42-45]()

---

## Dispatch and Callback Synthesizers

To resolve dynamic dispatch relationships where static target identification fails, CodeGraph runs heuristic synthesis passes after primary resolution.

For details on C function-pointer tables, event emitters, observer channels, framework event buses (MediatR, Sidekiq, Spring, Laravel, Celery), and UI render bridges, see [Dispatch and Callback Synthesizers](#6.3.2).

Sources: [src/resolution/index.ts:49-49]()

---

## Confidence Scoring and Built-in Filtering

The resolution system assigns confidence scores to every resolved reference to guide graph traversal and query ranking [src/resolution/types.ts:40-48]().

### Confidence Scoring Summary

| Resolved By | Confidence | Description |
|---|---|---|
| `file-path` | 0.95 | Exact file path match [src/resolution/name-matcher.ts:82-90]() |
| `import` | 0.90 | Direct import mapping resolution [src/resolution/types.ts:40-48]() |
| `file-path` (suffix) | 0.85 | Suffix match resolved via directory proximity [src/resolution/name-matcher.ts:100-110]() |
| `framework` | 0.70 - 0.90 | Framework-specific pattern resolution (routes, hooks) [src/resolution/types.ts:40-48]() |
| `exact-match` | 0.70 - 0.90 | Unambiguous symbol name match within language family [src/resolution/types.ts:40-48]() |

To eliminate noise in the knowledge graph, standard library packages, language built-ins, and primitive types are explicitly filtered out from emitting unresolved reference targets [src/resolution/index.ts:60-67]().

Sources: [src/resolution/types.ts:40-48](), [src/resolution/name-matcher.ts:60-123](), [src/resolution/index.ts:60-67]()

---

# Page: Framework Resolvers

# Framework Resolvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/astro-component-markup-only.test.ts](__tests__/astro-component-markup-only.test.ts)
- [__tests__/component-same-folder.test.ts](__tests__/component-same-folder.test.ts)
- [__tests__/csharp-declared-receivers.test.ts](__tests__/csharp-declared-receivers.test.ts)
- [__tests__/default-export-declaration.test.ts](__tests__/default-export-declaration.test.ts)
- [__tests__/express-heuristic-same-file.test.ts](__tests__/express-heuristic-same-file.test.ts)
- [__tests__/express-inline-function-handler.test.ts](__tests__/express-inline-function-handler.test.ts)
- [__tests__/file-routed-page-component.test.ts](__tests__/file-routed-page-component.test.ts)
- [__tests__/flask-url-rules.test.ts](__tests__/flask-url-rules.test.ts)
- [__tests__/frameworks-integration.test.ts](__tests__/frameworks-integration.test.ts)
- [__tests__/frameworks.test.ts](__tests__/frameworks.test.ts)
- [__tests__/js-builtin-method-calls.test.ts](__tests__/js-builtin-method-calls.test.ts)
- [__tests__/js-object-literal-members.test.ts](__tests__/js-object-literal-members.test.ts)
- [__tests__/laravel-controller-strings.test.ts](__tests__/laravel-controller-strings.test.ts)
- [__tests__/laravel-route-paths.test.ts](__tests__/laravel-route-paths.test.ts)
- [__tests__/monorepo-app-frameworks.test.ts](__tests__/monorepo-app-frameworks.test.ts)
- [__tests__/mybatis-extractor-robustness.test.ts](__tests__/mybatis-extractor-robustness.test.ts)
- [__tests__/nestjs-global-prefix.test.ts](__tests__/nestjs-global-prefix.test.ts)
- [__tests__/nestjs-provider-same-file.test.ts](__tests__/nestjs-provider-same-file.test.ts)
- [__tests__/nuxt-navigate-to.test.ts](__tests__/nuxt-navigate-to.test.ts)
- [__tests__/play-nested-projects.test.ts](__tests__/play-nested-projects.test.ts)
- [__tests__/rails-only-except-forms.test.ts](__tests__/rails-only-except-forms.test.ts)
- [__tests__/rails-scoped-routes.test.ts](__tests__/rails-scoped-routes.test.ts)
- [__tests__/react-router-nested-lazy.test.ts](__tests__/react-router-nested-lazy.test.ts)
- [__tests__/react-router.test.ts](__tests__/react-router.test.ts)
- [__tests__/route-inline-handler-calls.test.ts](__tests__/route-inline-handler-calls.test.ts)
- [__tests__/spring-route-handlers.test.ts](__tests__/spring-route-handlers.test.ts)
- [__tests__/strip-comments.test.ts](__tests__/strip-comments.test.ts)
- [__tests__/sync-navigation-retry.test.ts](__tests__/sync-navigation-retry.test.ts)
- [__tests__/sync-removed-competitor.test.ts](__tests__/sync-removed-competitor.test.ts)
- [__tests__/vapor-closure-route-body.test.ts](__tests__/vapor-closure-route-body.test.ts)
- [__tests__/vue-module-imports.test.ts](__tests__/vue-module-imports.test.ts)
- [__tests__/vue-resolver-language.test.ts](__tests__/vue-resolver-language.test.ts)
- [__tests__/vue-store-extraction.test.ts](__tests__/vue-store-extraction.test.ts)
- [docs/benchmarks/index-drift-cg33.md](docs/benchmarks/index-drift-cg33.md)
- [docs/design/framework-coverage.md](docs/design/framework-coverage.md)
- [docs/plans/2026-04-24-framework-resolver-extract.md](docs/plans/2026-04-24-framework-resolver-extract.md)
- [scripts/agent-eval/diff-index-drift.mjs](scripts/agent-eval/diff-index-drift.mjs)
- [src/extraction/mybatis-extractor.ts](src/extraction/mybatis-extractor.ts)
- [src/resolution/frameworks/astro.ts](src/resolution/frameworks/astro.ts)
- [src/resolution/frameworks/component-folder.ts](src/resolution/frameworks/component-folder.ts)
- [src/resolution/frameworks/csharp.ts](src/resolution/frameworks/csharp.ts)
- [src/resolution/frameworks/expo-router.ts](src/resolution/frameworks/expo-router.ts)
- [src/resolution/frameworks/express.ts](src/resolution/frameworks/express.ts)
- [src/resolution/frameworks/go.ts](src/resolution/frameworks/go.ts)
- [src/resolution/frameworks/index.ts](src/resolution/frameworks/index.ts)
- [src/resolution/frameworks/java.ts](src/resolution/frameworks/java.ts)
- [src/resolution/frameworks/laravel.ts](src/resolution/frameworks/laravel.ts)
- [src/resolution/frameworks/nestjs.ts](src/resolution/frameworks/nestjs.ts)
- [src/resolution/frameworks/nextjs.ts](src/resolution/frameworks/nextjs.ts)
- [src/resolution/frameworks/page-component.ts](src/resolution/frameworks/page-component.ts)
- [src/resolution/frameworks/play.ts](src/resolution/frameworks/play.ts)
- [src/resolution/frameworks/python.ts](src/resolution/frameworks/python.ts)
- [src/resolution/frameworks/react-router.ts](src/resolution/frameworks/react-router.ts)
- [src/resolution/frameworks/react.ts](src/resolution/frameworks/react.ts)
- [src/resolution/frameworks/ruby.ts](src/resolution/frameworks/ruby.ts)
- [src/resolution/frameworks/svelte.ts](src/resolution/frameworks/svelte.ts)
- [src/resolution/frameworks/sveltekit-router.ts](src/resolution/frameworks/sveltekit-router.ts)
- [src/resolution/frameworks/swift.ts](src/resolution/frameworks/swift.ts)
- [src/resolution/frameworks/tanstack-router.ts](src/resolution/frameworks/tanstack-router.ts)
- [src/resolution/frameworks/vue-router.ts](src/resolution/frameworks/vue-router.ts)
- [src/resolution/frameworks/vue.ts](src/resolution/frameworks/vue.ts)
- [src/resolution/strip-comments.ts](src/resolution/strip-comments.ts)

</details>



This page documents the framework resolver plugin system in CodeGraph, detailing its architecture, plugin interface, lifecycle methods, and the comprehensive suite of built-in resolvers spanning modern frontend frameworks, backend web servers, and multi-language enterprise runtimes.

---

## 1. Architecture and Plugin System

CodeGraph's reference resolution engine uses framework resolvers to bridge the gap between standard syntax-level symbol matching and high-level framework conventions (such as HTTP routing tables, dependency injection containers, file-system routing, and component lifecycles).

Each resolver conforms to the `FrameworkResolver` contract, which defines project detection, static extractions, and custom reference resolution logic [src/resolution/frameworks/index.ts:43-103]().

```mermaid
graph TD
    ResolutionContext["ResolutionContext"] -->|"detect(context)"| DetectCheck["Detect Framework"]
    DetectCheck -->|"true"| ExtPhase["extract(filePath, content)"]
    ExtPhase -->|"Emits Nodes & References"| GraphStore["Knowledge Graph Store"]
    ResolutionContext -->|"resolve(ref, context)"| ResolvePhase["Resolve UnresolvedRef"]
    ResolvePhase -->|"ResolvedRef"| GraphStore

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Framework Resolver execution lifecycle across detection, extraction, and resolution phases.*

Sources: `src/resolution/frameworks/index.ts:122-130`, `src/resolution/types.ts`

### The `FrameworkResolver` Interface

A framework resolver implements a subset of the following hooks:
- `name`: Unique string identifier for the resolver [src/resolution/frameworks/index.ts:108-117]().
- `languages`: Array of primary languages targeted by the resolver [src/resolution/frameworks/index.ts:136-143]().
- `resolveLanguages`: Optional override for languages whose references are processed by this resolver [src/resolution/frameworks/index.ts:156-165]().
- `detect(context: ResolutionContext): boolean`: Inspects workspace configuration files (`package.json`, `Cargo.toml`, `go.mod`, etc.) or imports to determine if the framework is active [src/resolution/frameworks/index.ts:122-130]().
- `extract(filePath: string, content: string)`: Optional pass to extract framework-specific entities (like `route` nodes or implicit reference links) directly from source text [__tests__/frameworks.test.ts:5-19]().
- `resolve(ref: UnresolvedRef, context: ResolutionContext): ResolvedRef | null`: Maps an unresolved reference to a concrete target node using framework semantics [src/resolution/frameworks/rust.ts:43-102]().
- `claimsReference(name: string): boolean`: Optional opt-in to bypass standard name-existence pre-filters for synthetic reference names (e.g., config prefixes or route action handlers) [src/resolution/frameworks/java.ts:16-22]().

Sources: `src/resolution/frameworks/index.ts:105-176`, `__tests__/frameworks.test.ts:5-20`

---

## 2. Frontend Framework Resolvers

Frontend resolvers manage component hierarchies, file-system routing, state bindings, and framework-specific runtimes (such as React hooks and Svelte runes).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language & Framework Space"]
    ReactComp["React Components"]
    NextExpo["Next.js / Expo Router"]
    VueNuxt["Vue / Nuxt Pages"]
    SvelteKit["SvelteKit Routes"]
    end

    subgraph CodeSpace["Code Entity Space"]
    ReactRes["reactResolver"]
    NextExpoRes["nextjsResolver / expoRouterResolver"]
    VueRes["vueResolver / nuxtResolver"]
    SvelteRes["svelteResolver / svelteKitRouterResolver"]
    end

    ReactComp --> ReactRes
    NextExpo --> NextExpoRes
    VueNuxt --> VueRes
    SvelteKit --> SvelteRes

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Mapping frontend architectural patterns to their respective resolver implementations in CodeGraph.*

Sources: `src/resolution/frameworks/index.ts:13-36`, `src/resolution/frameworks/svelte.ts:45-151`

### React, React Router, Next.js, and Expo Router
- **React (`reactResolver`)**: Handles JSX component identification, hook validation, and props-to-state mappings across `.tsx`, `.jsx`, `.ts`, and `.js` files [src/resolution/frameworks/index.ts:50]().
- **React Router (`reactRouterResolver`)**: Maps declarative `<Route path>` definitions to component targets and resolves imperative navigation calls like `history.push('/x')` or `navigate('/x')` into navigation edges [src/resolution/frameworks/index.ts:51-52]().
- **Next.js (`nextjsResolver`)**: Parses `app/**/page.tsx`, `pages/**` layouts, and `route.ts` API endpoints into `route` nodes, while routing `router.push('/x')` and `redirect('/x')` calls [src/resolution/frameworks/index.ts:55]().
- **Expo Router (`expoRouterResolver`)**: Inspects file-system route layout patterns under `app/` and resolves `router.push('/x')` invocations to screen components [src/resolution/frameworks/index.ts:95-96]().

Sources: `src/resolution/frameworks/index.ts:13-15`, `src/resolution/frameworks/svelte.ts:45-190`

### Vue, Angular, Svelte, Astro, and Expo Modules
- **Vue / Nuxt (`vueResolver`, `nuxtResolver`)**: Extracts template bindings, SFC (Single File Component) script setups, store auto-subscriptions, and Nuxt file-system routing (`pages/**`, `server/api/**`) [src/resolution/frameworks/index.ts:21,61-64]().
- **Vue Router (`vueRouterResolver`)**: Resolves `createRouter({ routes })` structures and `router.push({ name })` navigation calls [src/resolution/frameworks/index.ts:17,63-64]().
- **Angular / Angular Router (`angularRouterResolver`)**: Handles Angular module declarations, component decorators, dependency injection tokens, and router configurations [src/resolution/frameworks/index.ts:18,65]().
- **Svelte / SvelteKit (`svelteResolver`, `svelteKitRouterResolver`)**: Resolves Svelte 5 compiler runes (`$state`, `$derived`, `$effect`), store auto-subscriptions (`$storeName`), `$lib/*` aliases, and file-system based `+page.svelte` route nodes [src/resolution/frameworks/svelte.ts:45-190]().
- **Astro (`astroResolver`)**: Extracts frontmatter scripts, component props, and island hydration directives from `.astro` files [src/resolution/frameworks/index.ts:22,66]().
- **Expo Modules (`expoModulesResolver`, `expoModulesJsResolver`)**: Bridges native Swift/Kotlin module DSLs with JavaScript `requireNativeModule()` bindings [src/resolution/frameworks/index.ts:34]().

Sources: `src/resolution/frameworks/index.ts:16-22`, `src/resolution/frameworks/svelte.ts:45-190`

---

## 3. Backend and Full-Stack Framework Resolvers

Backend resolvers handle controller mapping, HTTP verb routing, ORM models, configuration injection, and dependency container wiring.

```mermaid
graph TD
    subgraph BackendFrameworks["Backend Ecosystem"]
    EX["Express / Fastify"]
    NX["NestJS"]
    LV["Laravel"]
    RL["Rails"]
    SP["Spring Boot"]
    GO["Go Gin / Chi / Fiber"]
    RS["Rust Actix / Axum"]
    SW["Swift Vapor / SwiftUI"]
    CS[".NET ASP.NET Core"]
    end

    subgraph Resolvers["Framework Resolvers"]
    EX_R["expressResolver"]
    NX_R["nestjsResolver"]
    LV_R["laravelResolver"]
    RL_R["railsResolver"]
    SP_R["springResolver"]
    GO_R["goResolver"]
    RS_R["rustResolver"]
    SW_R["vaporResolver / uikitResolver"]
    CS_R["aspnetResolver"]
    end

    EX --> EX_R
    NX --> NX_R
    LV --> LV_R
    RL --> RL_R
    SP --> SP_R
    GO --> GO_R
    RS --> RS_R
    SW --> SW_R
    CS --> CS_R

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Backend framework resolver dispatch hierarchy.*

Sources: `src/resolution/frameworks/index.ts:43-86`, `src/resolution/frameworks/express.ts:104-128`, `src/resolution/frameworks/csharp.ts:12-69`

### Node.js (Express & NestJS)
- **Express (`expressResolver`)**: Scans `package.json` for express/fastify/koa dependencies [src/resolution/frameworks/express.ts:108-111](). It parses inline handler bodies via `handlerCallNames()` and extracts response replies (`res.json()`, `reply.send()`) to form precise endpoint contracts [src/resolution/frameworks/express.ts:59-102]().
- **NestJS (`nestjsResolver`)**: Handles decorator-based routing across HTTP (`@Controller` + `@Get`), GraphQL (`@Resolver` + `@Query`), Microservices (`@MessagePattern`), and WebSockets (`@WebSocketGateway`) [src/resolution/frameworks/nestjs.ts:4-9](). It joins class-level and method-level route prefixes and resolves injected providers using convention-based suffixes (`*.service.ts`) [src/resolution/frameworks/nestjs.ts:82-114]().

Sources: `src/resolution/frameworks/express.ts:104-128`, `src/resolution/frameworks/nestjs.ts:1-114`

### PHP, Ruby, and Java
- **Laravel (`laravelResolver`)**: Parses PHP routing files, controller strings (`Controller@action`), service container bindings, and Eloquent model relationships [src/resolution/frameworks/laravel.ts:10,180]().
- **Rails (`railsResolver`)**: Resolves Ruby on Rails convention over configuration patterns, including `config/routes.rb` mappings to controllers and ActiveModel associations [src/resolution/frameworks/rails.ts]().
- **Spring Boot (`springResolver`)**: Parses `pom.xml`, `build.gradle`, or `build.gradle.kts` for Spring dependencies [src/resolution/frameworks/java.ts:24-41](). It resolves configuration property bindings (`@Value("${...}")` and `@ConfigurationProperties`) via relaxed binding rules and maps `@Service`, `@Repository`, and `@RestController` dependency injections [src/resolution/frameworks/java.ts:61-146]().

Sources: `src/resolution/frameworks/laravel.ts`, `src/resolution/frameworks/ruby.ts`, `src/resolution/frameworks/java.ts:12-146`

### Go, Rust, Swift, and C#
- **Go (`goResolver`)**: Inspects `go.mod` files and `.go` sources [src/resolution/frameworks/go.ts:17-27](). Extracts routes from frameworks like Gin, Chi, and Fiber via pattern matching on router methods (`v1.GET`, `mux.HandleFunc`) and resolves package-scoped service and handler names [src/resolution/frameworks/go.ts:45-164]().
- **Rust (`rustResolver`)**: Detects `Cargo.toml` projects [src/resolution/frameworks/rust.ts:38-41](). Extracts Actix-web attribute macros (`#[get("/path")]`) and Axum chained route calls (`.route("/path", get(handler))`), using scope verification to prevent namespace pollution [src/resolution/frameworks/rust.ts:104-177]().
- **Swift (`swiftUIResolver`, `uikitResolver`, `vaporResolver`)**: Handles SwiftUI view structures, UIKit view controllers and delegates, and Vapor server-side Swift routing [src/resolution/frameworks/swift.ts:1-206]().
- **C# / ASP.NET (`aspnetResolver`)**: Detects `.csproj` and `Program.cs` signatures [src/resolution/frameworks/csharp.ts:19-69](). Extracts controller route prefixes (`[Route("api/[controller]")]`) and action verbs (`[HttpGet]`, `[HttpPost]`), resolving DTOs, ViewModels, and dependency-injected services [src/resolution/frameworks/csharp.ts:71-137]().

Sources: `src/resolution/frameworks/go.ts:13-168`, `src/resolution/frameworks/rust.ts:34-177`, `src/resolution/frameworks/swift.ts:16-206`, `src/resolution/frameworks/csharp.ts:12-137`

---

## 4. Data Flow and Resolution Mechanics

When the query engine or indexing pipeline encounters an unresolved reference (`UnresolvedRef`), it queries applicable framework resolvers through `detectFrameworks()` and `getResolvingFrameworks()` [src/resolution/frameworks/index.ts:122-164]().

1. **Language Filtering**: Resolvers specify `languages` or `resolveLanguages` to ensure cross-language pollution does not occur (e.g., preventing a Go logger rule from intercepting a TypeScript method call) [src/resolution/frameworks/index.ts:136-164]().
2. **Confidence Scoring**: Each returned `ResolvedRef` includes a confidence score (typically ranging from `0.7` to `1.0`) reflecting whether the resolution was derived from precise framework AST extraction, file convention heuristics, or workspace manifests [src/resolution/frameworks/swift.ts:53,95]().
3. **Registry Mutation**: Custom framework resolvers can be injected at runtime using `registerFrameworkResolver()`, which manages deduplication by resolver name [src/resolution/frameworks/index.ts:167-176]().

Sources: `src/resolution/frameworks/index.ts:122-176`, `src/resolution/frameworks/swift.ts:42-87`

---

## Sources

- `src/resolution/types.ts`
- `src/resolution/frameworks/index.ts`
- `src/resolution/frameworks/express.ts`
- `src/resolution/frameworks/nestjs.ts`
- `src/resolution/frameworks/java.ts`
- `src/resolution/frameworks/go.ts`
- `src/resolution/frameworks/rust.ts`
- `src/resolution/frameworks/swift.ts`
- `src/resolution/frameworks/csharp.ts`
- `src/resolution/frameworks/svelte.ts`
- `__tests__/frameworks.test.ts`
- `__tests__/frameworks-integration.test.ts`

---

# Page: Dispatch and Callback Synthesizers

# Dispatch and Callback Synthesizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/c-fnptr-synthesizer.test.ts](__tests__/c-fnptr-synthesizer.test.ts)
- [__tests__/cli-definition-grouping.test.ts](__tests__/cli-definition-grouping.test.ts)
- [__tests__/const-alias-flow.test.ts](__tests__/const-alias-flow.test.ts)
- [__tests__/context.test.ts](__tests__/context.test.ts)
- [__tests__/cpp-base-class-lookup.test.ts](__tests__/cpp-base-class-lookup.test.ts)
- [__tests__/explore-allocation-1500.test.ts](__tests__/explore-allocation-1500.test.ts)
- [__tests__/explore-allocation-e2e.test.ts](__tests__/explore-allocation-e2e.test.ts)
- [__tests__/explore-diagnostics.test.ts](__tests__/explore-diagnostics.test.ts)
- [__tests__/explore-exact-target.test.ts](__tests__/explore-exact-target.test.ts)
- [__tests__/explore-isolated-named-cluster.test.ts](__tests__/explore-isolated-named-cluster.test.ts)
- [__tests__/explore-merged-spine-cluster.test.ts](__tests__/explore-merged-spine-cluster.test.ts)
- [__tests__/explore-named-file-valve.test.ts](__tests__/explore-named-file-valve.test.ts)
- [__tests__/explore-proportional-allocation.test.ts](__tests__/explore-proportional-allocation.test.ts)
- [__tests__/explore-relevance-scoring.test.ts](__tests__/explore-relevance-scoring.test.ts)
- [__tests__/expo-modules.test.ts](__tests__/expo-modules.test.ts)
- [__tests__/flow-named-longer-route.test.ts](__tests__/flow-named-longer-route.test.ts)
- [__tests__/graph.test.ts](__tests__/graph.test.ts)
- [__tests__/import-type-modifier.test.ts](__tests__/import-type-modifier.test.ts)
- [__tests__/laravel-event-synthesizer.test.ts](__tests__/laravel-event-synthesizer.test.ts)
- [__tests__/mediatr-dispatch-synthesizer.test.ts](__tests__/mediatr-dispatch-synthesizer.test.ts)
- [__tests__/operator-method-names.test.ts](__tests__/operator-method-names.test.ts)
- [__tests__/react-native-bridge.test.ts](__tests__/react-native-bridge.test.ts)
- [__tests__/rn-event-channel.test.ts](__tests__/rn-event-channel.test.ts)
- [__tests__/sidekiq-dispatch-synthesizer.test.ts](__tests__/sidekiq-dispatch-synthesizer.test.ts)
- [__tests__/spring-event-synthesizer.test.ts](__tests__/spring-event-synthesizer.test.ts)
- [__tests__/tauri-ipc.test.ts](__tests__/tauri-ipc.test.ts)
- [__tests__/ts-this-field-call.test.ts](__tests__/ts-this-field-call.test.ts)
- [codegraph-kernel/src/cfnptr.rs](codegraph-kernel/src/cfnptr.rs)
- [docs/benchmarks/explore-allocation-ab-1500.md](docs/benchmarks/explore-allocation-ab-1500.md)
- [docs/design/dispatch-synthesizer-backlog.md](docs/design/dispatch-synthesizer-backlog.md)
- [docs/design/dynamic-dispatch-coverage-playbook.md](docs/design/dynamic-dispatch-coverage-playbook.md)
- [docs/design/explore-budget-allocation.md](docs/design/explore-budget-allocation.md)
- [scripts/agent-eval/allocation-fixtures.json](scripts/agent-eval/allocation-fixtures.json)
- [src/context/index.ts](src/context/index.ts)
- [src/graph/named-symbol-flow.ts](src/graph/named-symbol-flow.ts)
- [src/graph/synthesized-hop.ts](src/graph/synthesized-hop.ts)
- [src/graph/traversal.ts](src/graph/traversal.ts)
- [src/mcp/explore-diagnostics.ts](src/mcp/explore-diagnostics.ts)
- [src/resolution/c-feature-variants.ts](src/resolution/c-feature-variants.ts)
- [src/resolution/c-fnptr-synthesizer.ts](src/resolution/c-fnptr-synthesizer.ts)
- [src/resolution/callback-synthesizer.ts](src/resolution/callback-synthesizer.ts)
- [src/resolution/const-alias-synthesizer.ts](src/resolution/const-alias-synthesizer.ts)
- [src/resolution/frameworks/react-native.ts](src/resolution/frameworks/react-native.ts)
- [src/resolution/go-func-field-synthesizer.ts](src/resolution/go-func-field-synthesizer.ts)
- [src/resolution/react-router-synthesizer.ts](src/resolution/react-router-synthesizer.ts)
- [src/resolution/tauri-synthesizer.ts](src/resolution/tauri-synthesizer.ts)
- [src/search/query-utils.ts](src/search/query-utils.ts)

</details>



This page documents CodeGraph's heuristic edge synthesis subsystem (`src/resolution/`), which resolves dynamic dispatch, framework event buses, callback patterns, and cross-tier calls that static AST visitors cannot resolve directly.

---

## 1. Overview of Heuristic Synthesis

Static code extraction builds containment (`contains`), import (`imports`), and direct call (`calls`) edges by visiting syntactic constructs. However, dynamic dispatch mechanisms—such as string-keyed event emitters, C function-pointer tables, reflection-based framework messaging, command registries, and cross-tier wire protocols—hide the true call graph behind indirection. 

CodeGraph closes these gaps via whole-graph passes executed immediately after base symbol and import resolution `[src/resolution/callback-synthesizer.ts:18-23()]`. Every synthesized edge is explicitly tagged with `provenance: 'heuristic'` and carries metadata identifying the specific synthesizer and strategy that produced it.

```mermaid
graph TD
    subcode["SourceFiles"] --> parser["BaseExtractionPipeline"]
    parser --> basegraph["BaseResolutionPass"]
    basegraph --> synth["HeuristicSynthesisPasses"]
    synth -->| "fn-pointer-dispatch" | c_edges["CFunctionPointerEdges"]
    synth -->| "object-registry" | reg_edges["CommandBusEdges"]
    synth -->| "laravel-event / spring-event" | bus_edges["FrameworkEventBusEdges"]
    synth -->| "rtk-query" | rtk_edges["RTKQueryEdges"]
    synth -->| "tier-synthesizer" | tier_edges["CrossTierEdges"]
    c_edges --> final["UnifiedKnowledgeGraph"]
    reg_edges --> final
    bus_edges --> final
    rtk_edges --> final
    tier_edges --> final

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level data flow for heuristic edge synthesis.*

Sources: `src/resolution/callback-synthesizer.ts:1-23`, `docs/design/dispatch-synthesizer-backlog.md:1-50`

---

## 2. C/C++ Function-Pointer Dispatch Synthesizer

C and C++ implement polymorphism via function pointers embedded in structs or raw arrays `[src/resolution/c-fnptr-synthesizer.ts:1-13()]`. Synthesizing edges across these boundaries requires identifying structural initializers and matching them with indirect calls.

### Implementation and the Fuse-Then-Link Architecture

The C function-pointer synthesizer (`src/resolution/c-fnptr-synthesizer.ts`) operates via a **fuse-then-link** architecture to eliminate redundant file re-reading on large codebases `[src/resolution/c-fnptr-synthesizer.ts:51-82()]`:

1. **Extraction Sweep:** Each file is read and stripped of comments once `[src/resolution/c-fnptr-synthesizer.ts:58-66()]`. It collects typedef names, struct field declarations, resolved include paths, and lightweight survival filter tokens.
2. **Struct-Layout Linking:** Deferred field types are classified against complete global typedef sets to establish layout precedence `[src/resolution/c-fnptr-synthesizer.ts:67-71()]`.
3. **Registration and Dispatch:** Files passing survival filters are evaluated for positional/designated initializers (`.fn = cmd_add`) and indirect calls (`p->fn(argv)`) `[src/resolution/c-fnptr-synthesizer.ts:72-78()]`.

```mermaid
graph TD
    file["CSourceFile"] --> sweep["ExtractionSweep:SingleStripAndScan"]
    sweep --> filters["SurvivalFiltersAndRawFacts"]
    filters --> linker["StructLayoutLinker"]
    linker --> reg["RegistrationMatcher"]
    linker --> disp["DispatchMatcher"]
    reg --> edge["SynthesizedEdge:fn-pointer-dispatch"]
    disp --> edge

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: C Function-Pointer Dispatch Resolution.*

Sources: `src/resolution/c-fnptr-synthesizer.ts:1-121`, `__tests__/c-fnptr-synthesizer.test.ts:1-173`, `codegraph-kernel/src/cfnptr.rs:1-87`

---

## 3. EventEmitter, Field-Backed Observers, and Closure Collections

Dynamic languages (TypeScript, JavaScript, Swift, Kotlin) use event emitters, observer lists, and closure collections for decoupled communication `[src/resolution/callback-synthesizer.ts:1-23()]`.

### Phase 1: Field-Backed Observers and Closure Collections
* **Field-Backed Observers:** Matches registrar methods (`onUpdate(cb) { this.callbacks.add(cb); }`) with dispatcher methods (`triggerUpdate() { for (cb of this.callbacks) cb(); }`) sharing the same field and file context `[src/resolution/callback-synthesizer.ts:7-12()]`.
* **Closure Collections:** Scans Swift/Kotlin codebases for collection properties populated via `.append()` / `.push()` and iterated via trailing closures containing element invocations (`coll.forEach { $0() }`) `[src/resolution/callback-synthesizer.ts:69-89()]`. The element-invoke gate (`$0(` / `it(`) ensures high precision across files and classes `[src/resolution/callback-synthesizer.ts:85-105()]`.

### Phase 2: String-Keyed EventEmitters
* Matches registration statements (`this.on('mount', onmount)`) against emission points (`fn.emit('mount', this)`) based on string literal keys `[src/resolution/callback-synthesizer.ts:13-17()]`.
* Generic event names (such as `'error'` or `'data'`) exceeding `EVENT_FANOUT_CAP` (6 handlers/dispatchers) are automatically skipped to prevent combinatorial explosions without type signatures `[src/resolution/callback-synthesizer.ts:46-54()]`.

```mermaid
graph TD
    reg["Registration:emitter.on('mount',onmount)"] --> chan["EventChannel:mount"]
    emit["Dispatch:emitter.emit('mount',payload)"] --> chan
    chan --> check["FanoutCheck:CountLessThanOrEqualTo6"]
    check -->| "Passed" | edge["SynthesizedEdge:calls"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: String-Keyed EventEmitter Channel Resolution.*

Sources: `src/resolution/callback-synthesizer.ts:1-105`

---

## 4. Framework Event Bus Synthesizers

Framework-specific event buses decouple message publication from execution using types, annotations, or configuration maps.

```mermaid
graph TD
    subcode["FrameworkDispatchSite"] --> mediatR["MediatRSendPublish:CSharp"]
    subcode --> spring["publishEvent:JavaSpring"]
    subcode --> sidekiq["perform_async:RubySidekiq"]
    subcode --> laravel["event_new_X:PHPLaravel"]
    subcode --> celery["delay_or_apply_async:PythonCelery"]

    mediatrR --> mediatR_res["MatchIRequestT_to_IRequestHandlerHandle"]
    spring --> spring_res["MatchEventType_to_EventListenerMethod"]
    sidekiq --> sidekiq_res["MatchWorkerClass_to_performMethod"]
    laravel --> laravel_res["MatchEventClass_to_handleOrListenMap"]
    celery --> celery_res["MatchTaskName_to_taskRunMethod"]

    mediatrR_res --> out["SynthesizedEdge:provenance_heuristic"]
    spring_res --> out
    sidekiq_res --> out
    laravel_res --> out
    celery_res --> out

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 4: Framework Event Bus Resolution bridging domain names to handler methods.*

### MediatR Dispatch Synthesizer (C#)
Resolves `_mediator.Send(x)` or `_mediator.Publish(x)` calls to the corresponding `Handle` method of `IRequestHandler<T>` or `INotificationHandler<T>` implementations `[__tests__/mediatr-dispatch-synthesizer.test.ts:1-12()]`.

### Spring Application Events (Java)
Bridges `publisher.publishEvent(new OrderShippedEvent())` calls to listener methods carrying `@EventListener` or implementing `ApplicationListener<T>` `[__tests__/spring-event-synthesizer.test.ts:1-13()]`.

### Sidekiq Job Dispatch (Ruby)
Links `WorkerClass.perform_async(...)`, `.perform_in`, and `.perform_at` invocations to `WorkerClass#perform` instance methods, gated by `include Sidekiq::Worker` or `Sidekiq::Job` declarations `[__tests__/sidekiq-dispatch-synthesizer.test.ts:1-11()]`.

### Laravel Event Dispatch (PHP)
Bridges `event(new SongLiked($id))` statements to listener `handle()` methods using parameter typehints or the `EventServiceProvider` `$listen` map `[__tests__/laravel-event-synthesizer.test.ts:7-98()]`.

### Celery Task Dispatch (Python)
Bridges asynchronous `task_name.delay(...)` or `task_name.apply_async(...)` calls to the decorated task function definition `[src/graph/synthesized-hop.ts:53-54()]`.

Sources: `__tests__/mediatr-dispatch-synthesizer.test.ts:1-129`, `__tests__/spring-event-synthesizer.test.ts:1-133`, `__tests__/sidekiq-dispatch-synthesizer.test.ts:1-129`, `__tests__/laravel-event-synthesizer.test.ts:1-170`, `src/graph/synthesized-hop.ts:52-54`

---

## 5. UI Render Bridges, Command Registries, and RTK Query

CodeGraph synthesizes edges for object registries, Redux Toolkit Query endpoints, and UI render bridges to maintain complete flow integrity across application layers.

* **Name->Class Registry / Command Bus:** Matches object-literal registries `{ key: Handler }` with computed-key dispatches `reg[var]()`, linking dispatcher functions to handler execution methods `[docs/design/dispatch-synthesizer-backlog.md:51-58()]`.
* **RTK Query:** Extracts endpoint definitions (`createApi`) into virtual function nodes and bridges generated hooks (`useGetXQuery`) to their corresponding endpoint handlers using naming conventions `[docs/design/dispatch-synthesizer-backlog.md:51-58()]`.
* **Cross-Tier / UI Render Bridges:** The tier synthesizer (`src/resolution/tier-synthesizer.ts`) links client-side fetch/axios calls and event emissions to server endpoints and message queues across network boundaries `[src/resolution/tier-synthesizer.ts:1-54()]`.

Sources: `docs/design/dispatch-synthesizer-backlog.md:1-58`, `src/resolution/tier-synthesizer.ts:1-54`

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/compile-cache-missing-drive.test.ts](__tests__/compile-cache-missing-drive.test.ts)
- [__tests__/db-perf.test.ts](__tests__/db-perf.test.ts)
- [__tests__/foundation.test.ts](__tests__/foundation.test.ts)
- [__tests__/integration/full-pipeline.test.ts](__tests__/integration/full-pipeline.test.ts)
- [__tests__/integration/lru-cache.test.ts](__tests__/integration/lru-cache.test.ts)
- [__tests__/integration/mcp-input-limits.test.ts](__tests__/integration/mcp-input-limits.test.ts)
- [__tests__/js-resolution-work.test.ts](__tests__/js-resolution-work.test.ts)
- [__tests__/migration-concurrent-opens.test.ts](__tests__/migration-concurrent-opens.test.ts)
- [__tests__/node-rows.test.ts](__tests__/node-rows.test.ts)
- [__tests__/pr19-improvements.test.ts](__tests__/pr19-improvements.test.ts)
- [__tests__/resolution-file-read.test.ts](__tests__/resolution-file-read.test.ts)
- [__tests__/resolver-pool-pipeline.test.ts](__tests__/resolver-pool-pipeline.test.ts)
- [__tests__/resolver-pool-sizing.test.ts](__tests__/resolver-pool-sizing.test.ts)
- [__tests__/sync-import-binding-retry.test.ts](__tests__/sync-import-binding-retry.test.ts)
- [__tests__/sync-import-member-retry.test.ts](__tests__/sync-import-member-retry.test.ts)
- [__tests__/sync-python-import-binding-retry.test.ts](__tests__/sync-python-import-binding-retry.test.ts)
- [__tests__/wal-deferral.test.ts](__tests__/wal-deferral.test.ts)
- [src/compile-cache.ts](src/compile-cache.ts)
- [src/db/index.ts](src/db/index.ts)
- [src/db/migrations.ts](src/db/migrations.ts)
- [src/db/reference-tail.ts](src/db/reference-tail.ts)
- [src/db/schema.sql](src/db/schema.sql)
- [src/db/sqlite-adapter.ts](src/db/sqlite-adapter.ts)
- [src/db/wal-valve.ts](src/db/wal-valve.ts)
- [src/extraction/store-worker.ts](src/extraction/store-worker.ts)
- [src/extraction/store-writer.ts](src/extraction/store-writer.ts)
- [src/resolution/lru-cache.ts](src/resolution/lru-cache.ts)
- [src/resolution/memory-budget.ts](src/resolution/memory-budget.ts)
- [src/resolution/resolver-pool.ts](src/resolution/resolver-pool.ts)
- [src/resolution/resolver-worker.ts](src/resolution/resolver-worker.ts)

</details>



## Purpose and Scope

The Storage Layer is responsible for persisting CodeGraph's knowledge graph to disk and providing high-throughput, low-latency query interfaces. This document details the SQLite database schema, the `QueryBuilder` implementation, migration management, caching strategies, prepared statement execution, WAL (Write-Ahead Logging) mode, checkpoint valves, store workers, and database optimization techniques.

CodeGraph follows a local-first architecture, storing all graph data in a SQLite database located at `.codegraph/codegraph.db` [src/db/index.ts:12-13](), [__tests__/foundation.test.ts:51-53](). The schema version is currently at version `16` [src/db/migrations.ts:13]().

Sources: [src/db/index.ts:1-14](), [src/db/migrations.ts:10-15](), [__tests__/foundation.test.ts:51-53]()

---

## SQLite Database Foundation & Adapter Architecture

CodeGraph utilizes SQLite as its persistence layer, leveraging Node.js's built-in `node:sqlite` (`DatabaseSync`) module available in Node.js 22.5+ [src/db/sqlite-adapter.ts:8-11](). This provides a native, C-backed database engine without external binary compilation dependencies or WASM fallbacks [src/db/sqlite-adapter.ts:8-11]().

To isolate the storage backend from the rest of the application, CodeGraph implements a `better-sqlite3`-compatible interface via `SqliteDatabase`, `SqliteStatement`, and `NodeSqliteAdapter` [src/db/sqlite-adapter.ts:17-57, 74-183]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CodeGraph["Class: CodeGraph<br/>src/index.ts"]
        QueryBuilder["Class: QueryBuilder<br/>src/db/queries.ts"]
        DatabaseConnection["Class: DatabaseConnection<br/>src/db/index.ts"]
    end
    
    subgraph "AdapterLayer"
        NodeSqliteAdapter["Class: NodeSqliteAdapter<br/>src/db/sqlite-adapter.ts"]
        SqliteDatabase["Interface: SqliteDatabase"]
    end
    
    subgraph "NativeLayer"
        DatabaseSync["Module: node:sqlite<br/>(DatabaseSync)"]
    end
    
    subgraph "Storage"
        DBFile["File: codegraph.db<br/>(SQLite WAL mode)"]
    end
    
    CodeGraph --> DatabaseConnection
    CodeGraph --> QueryBuilder
    DatabaseConnection --> NodeSqliteAdapter
    QueryBuilder --> NodeSqliteAdapter
    NodeSqliteAdapter -- "implements" --> SqliteDatabase
    NodeSqliteAdapter --> DatabaseSync
    DatabaseSync --> DBFile
```

**Diagram: Storage Layer Component Mapping**

### Connection PRAGMAs and Tuning
Upon opening or initializing a connection, `configureConnection` applies database pragmas optimized for AI-assistant workflows [src/db/index.ts:36-51]():

- **Busy Timeout**: `busy_timeout = 5000` (5 seconds) is executed *first* before any pragma touching the database file. This ensures concurrent processes (such as a git-hook background `codegraph sync` and an MCP server write) wait out write locks instead of throwing immediate `SQLITE_BUSY` errors [src/db/index.ts:36-37]().
- **Foreign Keys**: `foreign_keys = ON` enforces referential integrity across nodes, edges, and unresolved references [src/db/index.ts:38]().
- **WAL Mode**: `journal_mode = WAL` allows simultaneous reads and writes [src/db/index.ts:39]().
- **Synchronous**: `synchronous = NORMAL` balances data durability with high write throughput in WAL mode [src/db/index.ts:40]().
- **Page Cache & Memory**: `cache_size = -64000` (64 MB page cache) and `temp_store = MEMORY` keep hot graph data and temporary structures in RAM [src/db/index.ts:41-42]().
- **Memory-Mapped I/O**: `mmap_size = 268435456` (256 MB memory-mapped window) reduces file read overhead [src/db/index.ts:19-20, 43]().
- **WAL Size Limiting**: `journal_size_limit` is bounded by `WAL_HEAL_THRESHOLD_BYTES` (default 64MB, configurable via `CODEGRAPH_WAL_HEAL_MB`) to prevent oversized WAL files from lingering after process termination [src/db/index.ts:44-50, 80-89]().

Sources: [src/db/index.ts:36-90](), [src/db/sqlite-adapter.ts:74-183]()

---

## Database Schema and Versioned Migrations

The database schema is declared in `src/db/schema.sql` and evolved sequentially through `src/db/migrations.ts` [src/db/schema.sql:1-158](), [src/db/migrations.ts:1-168]().

```mermaid
erDiagram
    nodes ||--o{ edges : "source/target"
    files ||--o{ nodes : "file_path"
    nodes ||--o{ unresolved_refs : "from_node_id"
    
    nodes {
        text id PK
        text kind
        text name
        text qualified_name
        text file_path
        text language
        int start_line
        int is_exported
        text return_type
        int updated_at
    }
    
    edges {
        int id PK
        text source FK
        text target FK
        text kind
        text metadata
        text provenance
    }
    
    files {
        text path PK
        text content_hash
        int size
        int modified_at
        int indexed_at
        int generated
    }
    
    unresolved_refs {
        int id PK
        text from_node_id FK
        text reference_name
        text reference_kind
        text file_path
        text language
        text status
        text name_tail
    }

    name_segment_vocab {
        text segment PK
        text name PK
    }
```

**Diagram: Database Schema Entity Relationship**

### Core Tables Summary

| Table Name | Primary Key | Key Columns / Purpose |
| :--- | :--- | :--- |
| `schema_versions` | `version` | Tracks applied migration versions and timestamps [src/db/schema.sql:5-9]() |
| `nodes` | `id` | Code symbols (functions, classes, variables) with location, signature, docstring, and flags [src/db/schema.sql:20-42]() |
| `edges` | `id` (autoincrement) | Directed relationships (`calls`, `references`, `imports`) with metadata and provenance [src/db/schema.sql:45-56]() |
| `files` | `path` | Tracked source files, hashes, size, modification times, and extraction `generated` verdicts [src/db/schema.sql:67-77]() |
| `unresolved_refs` | `id` (autoincrement) | Unresolved cross-file symbols; tracks lifecycle `status` (`pending`, `failed`) and `name_tail` [src/db/schema.sql:88-101]() |
| `name_segment_vocab` | `(segment, name)` | Materialized lowercased word segments of symbol names for prompt graph-gating without ROWID [src/db/schema.sql:145-160](), [src/db/migrations.ts:107-122]() |

### Full-Text Search (FTS5) and Triggers
`nodes_fts` is a virtual FTS5 table linked to `nodes` (`content='nodes'`, `content_rowid='rowid'`) [src/db/schema.sql:117-125](). Automatic synchronization is maintained via SQLite `AFTER INSERT`, `AFTER DELETE`, and `AFTER UPDATE` triggers (`nodes_ai`, `nodes_ad`, `nodes_au`) [src/db/schema.sql:128-143](). If Node.js is compiled without FTS5 support, CodeGraph falls back gracefully to `LIKE` and fuzzy pattern matching [src/db/index.ts:110-112, 145-155]().

Sources: [src/db/schema.sql:1-175](), [src/db/migrations.ts:1-168](), [src/db/index.ts:110-155]()

---

## QueryBuilder Implementation, Caching, and Batching

The `QueryBuilder` class provides the high-level API for interacting with graph entities, executing parameterized queries, and managing prepared statement lifecycles.

### LRU Caching and Invalidation
- **Node Caching**: `QueryBuilder` maintains an internal Least Recently Used (LRU) cache for individual node lookups [__tests__/db-perf.test.ts:88-98]().
- **Cache Invalidation**: `insertNode` (which uses `INSERT OR REPLACE`) explicitly invalidates cached node entities to prevent serving stale payloads [__tests__/db-perf.test.ts:161-175]().
- **Batch Lookups**: `getNodesByIds` queries SQLite in chunks (default chunk size: 500) to respect SQL parameter limits while maximizing cache hits [__tests__/db-perf.test.ts:38-86]().
- **Batch Deletion**: `deleteResolvedReferences` partitions ID arrays exceeding SQLite variable limits (`SQLITE_MAX_VARIABLE_NUMBER`) into safe batches [__tests__/db-perf.test.ts:117-138]().
- **Memory-Efficient Iteration**: Unbounded scans utilize `SqliteStatement.iterate()` to stream result rows lazily, maintaining $O(1)$ memory complexity [src/db/sqlite-adapter.ts:21-27]().

Sources: [src/db/queries.ts:1-200](), [__tests__/db-perf.test.ts:38-175](), [src/db/sqlite-adapter.ts:17-35]()

---

## WAL Checkpoint Valve and Concurrency Control

To optimize bulk indexing performance, CodeGraph employs `WalCheckpointValve`, which overrides default SQLite WAL checkpoint behavior during intensive writes [src/db/wal-valve.ts:1-3](), [__tests__/wal-deferral.test.ts:1-11]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        BulkExtraction["Function: extractFromSource<br/>src/extraction/tree-sitter.ts"]
        StorePipeline["Module: Store Worker<br/>src/extraction/store-worker.ts"]
    end

    subgraph "CodeEntitySpace"
        Valve["Class: WalCheckpointValve<br/>src/db/wal-valve.ts"]
        Pool["Class: ResolverPool<br/>src/resolution/resolver-pool.ts"]
        DBConn["Class: DatabaseConnection<br/>src/db/index.ts"]
    end

    subgraph "StorageEngine"
        WAL["File: codegraph.db-wal"]
        MainDB["File: codegraph.db"]
    end

    BulkExtraction --> StorePipeline
    StorePipeline --> DBConn
    DBConn --> WAL
    Valve -- "monitors size & triggers PASSIVE checkpoint" --> WAL
    WAL -- "backfills" --> MainDB
    Pool -- "reads read-only batches" --> MainDB
```

**Diagram: Concurrency and WAL Checkpoint Valve Architecture**

### Valve Mechanics and Thresholds
- **Autocheckpoint Suppression**: `indexAll` sets `wal_autocheckpoint(0)` to prevent random 1000-page page folding during bulk inserts, converting disk churn into sequential appends [__tests__/wal-deferral.test.ts:5-10, 56-63]().
- **Soft Threshold**: Monitors WAL growth against a soft limit (default 256MB, or configured via `CODEGRAPH_VALVE_MB`), triggering asynchronous, non-blocking `PASSIVE` checkpoints [src/db/wal-valve.ts:17-32, 50-55]().
- **Hard Cap Backpressure**: When WAL growth reaches 2× the soft threshold, `backpressure()` returns a pending Promise, pausing writer execution until background checkpoints catch up [src/db/wal-valve.ts:52, 115]().
- **Fail-Closed Abort**: If blocked readers prevent WAL advancement past safe limits, the valve raises a `WalValveAbortError` to protect disk storage from unbounded expansion [src/db/wal-valve.ts:46-76]().

Sources: [src/db/wal-valve.ts:1-138](), [__tests__/wal-deferral.test.ts:1-166]()

---

## Store Workers, Bulk Loading, and Optimization

CodeGraph implements several specialized mechanisms to optimize database maintenance and ingest performance:

1. **Bulk FTS Suppression**: `DatabaseConnection.beginBulkNodeLoad()` temporarily drops FTS5 triggers during mass symbol imports, eliminating per-row tokenization overhead. `endBulkNodeLoad()` restores the schema and rebuilds the FTS index wholesale [src/db/index.ts:171-183](), [__tests__/foundation.test.ts:123-139]().
2. **Atomic Recreating (`CodeGraph.recreate`)**: Instead of executing slow in-place `DELETE` statements on poisoned or oversized indexes, `recreate()` unlinks underlying database files and yields a clean, initialized instance [__tests__/foundation.test.ts:193-213]().
3. **Parallel Resolution Workers**: `ResolverPool` distributes reference resolution across isolated worker threads (`src/resolution/resolver-worker.ts`) operating in `readOnly` mode [src/resolution/resolver-pool.ts:1-10](), [src/resolution/resolver-worker.ts:4-9](). Workers periodically recycle their database connections to allow WAL checkpoints to advance without write-lock contention [src/resolution/resolver-worker.ts:71-88]().

Sources: [src/db/index.ts:171-183](), [src/resolution/resolver-pool.ts:1-10](), [src/resolution/resolver-worker.ts:4-137](), [__tests__/foundation.test.ts:123-213]()

---

# Page: Query and Traversal System

# Query and Traversal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/c-fnptr-synthesizer.test.ts](__tests__/c-fnptr-synthesizer.test.ts)
- [__tests__/cli-definition-grouping.test.ts](__tests__/cli-definition-grouping.test.ts)
- [__tests__/context.test.ts](__tests__/context.test.ts)
- [__tests__/dead-code.test.ts](__tests__/dead-code.test.ts)
- [__tests__/dynamic-boundaries.test.ts](__tests__/dynamic-boundaries.test.ts)
- [__tests__/explore-named-gap-budget.test.ts](__tests__/explore-named-gap-budget.test.ts)
- [__tests__/explore-nl-stopword-collision.test.ts](__tests__/explore-nl-stopword-collision.test.ts)
- [__tests__/explore-path-pinning.test.ts](__tests__/explore-path-pinning.test.ts)
- [__tests__/explore-pinned-allocation.test.ts](__tests__/explore-pinned-allocation.test.ts)
- [__tests__/explore-same-basename-pin.test.ts](__tests__/explore-same-basename-pin.test.ts)
- [__tests__/filelock-stale-takeover.test.ts](__tests__/filelock-stale-takeover.test.ts)
- [__tests__/fixtures/explore-path-pinning/package.json](__tests__/fixtures/explore-path-pinning/package.json)
- [__tests__/fixtures/explore-path-pinning/src/lib/background-image-table.ts](__tests__/fixtures/explore-path-pinning/src/lib/background-image-table.ts)
- [__tests__/fixtures/explore-path-pinning/src/lib/background-store.ts](__tests__/fixtures/explore-path-pinning/src/lib/background-store.ts)
- [__tests__/fixtures/explore-path-pinning/src/lib/runs-store.ts](__tests__/fixtures/explore-path-pinning/src/lib/runs-store.ts)
- [__tests__/fixtures/explore-path-pinning/src/routes/(protected)/chat-window/+page.ts](__tests__/fixtures/explore-path-pinning/src/routes/(protected)/chat-window/+page.ts)
- [__tests__/fixtures/explore-path-pinning/src/routes/m/projects/[id]/runs/[runId]/+page.ts](__tests__/fixtures/explore-path-pinning/src/routes/m/projects/[id]/runs/[runId]/+page.ts)
- [__tests__/fixtures/filelock-contender.cjs](__tests__/fixtures/filelock-contender.cjs)
- [__tests__/graph.test.ts](__tests__/graph.test.ts)
- [__tests__/laravel-event-synthesizer.test.ts](__tests__/laravel-event-synthesizer.test.ts)
- [__tests__/mediatr-dispatch-synthesizer.test.ts](__tests__/mediatr-dispatch-synthesizer.test.ts)
- [__tests__/no-silent-fuzzy-symbol.test.ts](__tests__/no-silent-fuzzy-symbol.test.ts)
- [__tests__/qualified-lookup-boundary.test.ts](__tests__/qualified-lookup-boundary.test.ts)
- [__tests__/query-paths.test.ts](__tests__/query-paths.test.ts)
- [__tests__/security.test.ts](__tests__/security.test.ts)
- [__tests__/sidekiq-dispatch-synthesizer.test.ts](__tests__/sidekiq-dispatch-synthesizer.test.ts)
- [__tests__/sparse-checkout.test.ts](__tests__/sparse-checkout.test.ts)
- [__tests__/spring-event-synthesizer.test.ts](__tests__/spring-event-synthesizer.test.ts)
- [__tests__/symbol-lookup-go-packages.test.ts](__tests__/symbol-lookup-go-packages.test.ts)
- [__tests__/symbol-lookup.test.ts](__tests__/symbol-lookup.test.ts)
- [__tests__/ts-ambient-exports.test.ts](__tests__/ts-ambient-exports.test.ts)
- [codegraph-kernel/src/cfnptr.rs](codegraph-kernel/src/cfnptr.rs)
- [docs/design/adaptive-explore-sizing.md](docs/design/adaptive-explore-sizing.md)
- [docs/design/dispatch-synthesizer-backlog.md](docs/design/dispatch-synthesizer-backlog.md)
- [src/context/index.ts](src/context/index.ts)
- [src/graph/dead-code.ts](src/graph/dead-code.ts)
- [src/graph/go-package.ts](src/graph/go-package.ts)
- [src/graph/symbol-lookup.ts](src/graph/symbol-lookup.ts)
- [src/graph/traversal.ts](src/graph/traversal.ts)
- [src/mcp/dynamic-boundaries.ts](src/mcp/dynamic-boundaries.ts)
- [src/resolution/c-fnptr-synthesizer.ts](src/resolution/c-fnptr-synthesizer.ts)
- [src/resolution/callback-synthesizer.ts](src/resolution/callback-synthesizer.ts)
- [src/search/query-paths.ts](src/search/query-paths.ts)
- [src/search/query-utils.ts](src/search/query-utils.ts)
- [src/ui-server/api/deadcode.ts](src/ui-server/api/deadcode.ts)
- [src/utils.ts](src/utils.ts)

</details>



The Query and Traversal System provides the core graph analysis capabilities of CodeGraph, enabling efficient search, navigation, and relationship analysis across the code knowledge graph. This system transforms natural language queries and technical analysis requests into optimized database operations, advanced graph algorithms, and context-aware symbol lookups.

Sources: [src/context/index.ts:1-6](), [src/graph/traversal.ts:1-5]()

---

## Search Operations Architecture & Natural Language Mapping

CodeGraph implements a multi-tier search strategy using structured parsing, Full-Text Search (FTS5) with BM25 ranking, identifier segments, and pattern matching to maximize result quality.

### Search Strategy Flow

Title: Search Strategy Flow
```mermaid
flowchart TD
    Query[/"User Query: 'kind:function auth'"/]
    Parse["parseQuery()<br/>Extract filters & text"]
    PathPin["extractQueryPaths()<br/>Pin files by path/kebab"]
    Extract["extractSearchTerms()<br/>Tokenize & Stemming"]
    FTS["searchNodesFTS()<br/>SQLite FTS5 with BM25"]
    FTSCheck{"FTS<br/>results?"}
    Like["searchNodesLike()<br/>Pattern matching with LIKE"]
    Score["Multi-signal scoring:<br/>+ kindBonus()<br/>+ scorePathRelevance()"]
    Results[/"SearchResult[] with scores"/]
    
    Query --> Parse
    Parse --> PathPin
    PathPin --> Extract
    Extract --> FTS
    FTS -->|"Yes"| Score
    FTS -->|"No results"| Like
    Like --> Score
    Score --> Results
```

Sources: [src/context/index.ts:55-147](), [src/search/query-utils.ts:85-142]()

### Structured Query Parsing, Path Pinning, and Identifier Segments

Natural language inputs are parsed into structured symbol names using pattern matchers that extract CamelCase, snake_case, SCREAMING_SNAKE_CASE, and dot-notation tokens (`extractSymbolsFromQuery`) [src/context/index.ts:72-147](). To handle agent-specified file paths that traditional tokenizers shred, path and extension-less kebab basenames are mapped against the indexed file list [src/search/query-utils.ts:11-54]().

To bridge the gap between "Natural Language Space" and "Code Entity Space", CodeGraph materializes identifier name segments into a dedicated database vocabulary (e.g., `OrderStateMachine` split into `order`, `state`, `machine`) [src/search/query-utils.ts:85-142]().

Title: Natural Language to Code Entity Space Mapping via Identifier Segments
```mermaid
flowchart LR
    Prose[/"NaturalLanguage: 'order state machine'"/]
    Extract["extractSymbolsFromQuery()<br/>Tokenize & Stemming"]
    Vocab["name_segment_vocab<br/>(SQLite Table)"]
    Graph["nodes Table<br/>(Symbol Definitions)"]
    Entity["OrderStateMachine<br/>(Node)"]

    Prose --> Extract
    Extract -->|"Lookup segments"| Vocab
    Vocab -->|"Join on node_id"| Graph
    Graph --> Entity
```

Sources: [src/context/index.ts:72-147](), [src/search/query-utils.ts:11-54]()

Title: Natural Language to Code Entity Space Mapping via Path Pinning
```mermaid
flowchart LR
    Task[/"Prose + Path: 'scroll logic in src/routes/.../+page.svelte'"/]
    PreGate["queryMightContainPaths()<br/>Cheap Pre-Gate Filter"]
    ExtractPath["extractQueryPaths()<br/>Resolve against Indexed Files"]
    Pinned["Pinned Files Array<br/>(Guaranteed Admission)"]
    Nodes["File Nodes & Symbols<br/>(Code Entity Space)"]

    Task --> PreGate
    PreGate -->|"Matches path/kebab"| ExtractPath
    ExtractPath --> Pinned
    Pinned --> Nodes
```

Sources: [src/context/index.ts:55-147](), [src/search/query-utils.ts:11-54]()

---

## Graph Traversal Algorithms

The `GraphTraverser` class [src/graph/traversal.ts:66-71]() implements breadth-first search (`traverseBFS`) [src/graph/traversal.ts:80-175]() and depth-first search (`traverseDFS`) [src/graph/traversal.ts:184-188]() over the code knowledge graph.

### BFS Traversal and Optimization

`traverseBFS` explores the graph layer by layer while preventing duplicate enqueuing via an explicit `enqueued` set and deduplicating edges via `seenEdges` [src/graph/traversal.ts:90-101](). It prioritizes structural edges (`contains`, `calls`) over external reference edges [src/graph/traversal.ts:122-129]().

Title: BFS Traversal Flow
```mermaid
flowchart TD
    Start["traverseBFS(startId, options)"]
    Queue["Dequeue Node & Check Depth"]
    Edges["Get Adjacent Edges"]
    Sort["Sort by Priority:<br/>contains -> calls -> others"]
    Batch["Batch Fetch Neighbor Nodes"]
    Enqueue["Enqueue Unvisited Nodes<br/>(Enqueued Set Guard)"]
    Record["Record Unique Edges"]

    Start --> Queue
    Queue --> Edges
    Edges --> Sort
    Sort --> Batch
    Batch --> Enqueue
    Enqueue --> Record
    Record -->|"Next Iteration"| Queue
```

Sources: [src/graph/traversal.ts:80-175]()

---

## Call Graphs, Impact Analysis, and Dead Code

CodeGraph provides specialized graph views and analysis tools for architectural exploration.

### Call Graphs and Impact Analysis
- **Call Graphs**: `getCallGraph` retrieves call hierarchies and edge paths around focal functions [__tests__/graph.test.ts:214-229]().
- **Impact Analysis**: `getImpactRadius` performs a reverse traversal along incoming reference and call edges to determine the blast radius of potential modifications [src/graph/traversal.ts:22-25]().

### Symbol Lookup and Qualified Matching
The symbol lookup subsystem (`src/graph/symbol-lookup.ts`) resolves names typed by humans or agents into exact graph nodes via `matchesSymbol` [src/graph/symbol-lookup.ts:79-143](). It handles fully qualified paths, Erlang arities (`fn/3`), and language-specific container mapping for Rust, Python, and Go [src/graph/symbol-lookup.ts:79-143]().

### Dead Code Analysis
The dead code subsystem identifies unreferenced symbols and filters them using subtractive heuristic rules:
1. **Exports**: Exported symbols or ambient declarations (`declare module`, `declare global`).
2. **Tests & Generation**: Symbols in test files, generated sources, or headers.
3. **Framework Bindings**: Decorated functions (`@app.route`, `@Component`), overridden members, or framework callback hooks.
4. **Resolution Gaps & Twin Symbols**: Unresolved reference records or situations where a same-name twin symbol was called instead.

Title: Dead Code Subtractive Filtering
```mermaid
flowchart TD
    Candidates["All Function/Method/Class Nodes"]
    ZeroIn["Filter: Zero Incoming Edges"]
    FilterExport["Exclude Exported / Ambient Symbols"]
    FilterTest["Exclude Test & Generated Files"]
    FilterFramework["Exclude Decorated / Overridden / Hooks"]
    FilterTwin["Exclude Same-Name Twin Collisions"]
    Report[/"DeadCodeReport Entries"/]

    Candidates --> ZeroIn
    ZeroIn --> FilterExport
    FilterExport --> FilterTest
    FilterTest --> FilterFramework
    FilterFramework --> FilterTwin
    FilterTwin --> Report
```

Sources: [src/graph/traversal.ts:22-25](), [src/graph/symbol-lookup.ts:79-143](), [__tests__/graph.test.ts:214-229]()

---

## Context Building, Branch Guards, and Multi-Signal Ranking

The context building engine integrates search results with graph traversal to construct task-specific contexts for AI agents [src/context/index.ts:1-6]().

### Multi-Signal Ranking and Project Token Weighting
- **Project Name Down-weighting**: Tokens matching the overall project name or package module are filtered via `deriveProjectNameTokens` to prevent lexical inflation [src/search/query-utils.ts:29-54]().
- **Deprioritization**: Paths matching user-configured patterns are discounted in ranking.

### Branch Guards and High-Value Filtering
During graph traversal and context assembly, the system restricts nodes to high-value node kinds (functions, methods, classes, interfaces, structs) while ignoring low-density structures like imports. Branch guards and budget limits control the exploration scope.

Title: Context Building Pipeline
```mermaid
flowchart LR
    Query[/"User Natural Language Task"/]
    Search["findRelevantContext()<br/>FTS5 & Path Pinned Search"]
    Expand["GraphTraverser<br/>BFS Expansion (Depth 1-2)"]
    Filter["Filter High Value Node Kinds<br/>(Exclude Imports)"]
    Format["Format Context<br/>(Markdown / JSON Output)"]

    Query --> Search
    Search --> Expand
    Expand --> Filter
    Filter --> Format
```

Sources: [src/context/index.ts:1-6](), [src/search/query-utils.ts:29-54]()

---

# Page: Native Rust Kernel

# Native Rust Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/browser-host-globals.test.ts](__tests__/browser-host-globals.test.ts)
- [__tests__/c-cpp-member-type-refs.test.ts](__tests__/c-cpp-member-type-refs.test.ts)
- [__tests__/cpp-written-scope-class-names.test.ts](__tests__/cpp-written-scope-class-names.test.ts)
- [__tests__/csharp-member-initializers.test.ts](__tests__/csharp-member-initializers.test.ts)
- [__tests__/csharp-property-accessors.test.ts](__tests__/csharp-property-accessors.test.ts)
- [__tests__/csharp-type-position-refs.test.ts](__tests__/csharp-type-position-refs.test.ts)
- [__tests__/dart-part-privacy.test.ts](__tests__/dart-part-privacy.test.ts)
- [__tests__/dart-typedef-refs.test.ts](__tests__/dart-typedef-refs.test.ts)
- [__tests__/erlang-arity-resolution.test.ts](__tests__/erlang-arity-resolution.test.ts)
- [__tests__/erlang-behaviour-synthesizer.test.ts](__tests__/erlang-behaviour-synthesizer.test.ts)
- [__tests__/expo-router.test.ts](__tests__/expo-router.test.ts)
- [__tests__/expression-receiver-calls.test.ts](__tests__/expression-receiver-calls.test.ts)
- [__tests__/fixtures/kernel-parity/ScalaCompanions.scala](__tests__/fixtures/kernel-parity/ScalaCompanions.scala)
- [__tests__/fixtures/kernel-parity/TortureTypedefs.dart](__tests__/fixtures/kernel-parity/TortureTypedefs.dart)
- [__tests__/fixtures/kernel-parity/TortureWrappedCalls.swift](__tests__/fixtures/kernel-parity/TortureWrappedCalls.swift)
- [__tests__/fixtures/kernel-parity/torture.c](__tests__/fixtures/kernel-parity/torture.c)
- [__tests__/fixtures/kernel-parity/torture.cpp](__tests__/fixtures/kernel-parity/torture.cpp)
- [__tests__/fixtures/kernel-parity/torture.go](__tests__/fixtures/kernel-parity/torture.go)
- [__tests__/fixtures/kernel-parity/torture.js](__tests__/fixtures/kernel-parity/torture.js)
- [__tests__/fixtures/kernel-parity/torture.rs](__tests__/fixtures/kernel-parity/torture.rs)
- [__tests__/fixtures/kernel-parity/torture.swift](__tests__/fixtures/kernel-parity/torture.swift)
- [__tests__/fixtures/kernel-parity/torture.tsx](__tests__/fixtures/kernel-parity/torture.tsx)
- [__tests__/foundation-enum-macros.test.ts](__tests__/foundation-enum-macros.test.ts)
- [__tests__/go-defined-type-refs.test.ts](__tests__/go-defined-type-refs.test.ts)
- [__tests__/go-type-alias.test.ts](__tests__/go-type-alias.test.ts)
- [__tests__/kernel-ccpp-parity.test.ts](__tests__/kernel-ccpp-parity.test.ts)
- [__tests__/kernel-csharp-parity.test.ts](__tests__/kernel-csharp-parity.test.ts)
- [__tests__/kernel-dart-parity.test.ts](__tests__/kernel-dart-parity.test.ts)
- [__tests__/kernel-grammar-parity.test.ts](__tests__/kernel-grammar-parity.test.ts)
- [__tests__/kernel-rustlang-parity.test.ts](__tests__/kernel-rustlang-parity.test.ts)
- [__tests__/kernel-scaffold.test.ts](__tests__/kernel-scaffold.test.ts)
- [__tests__/kernel-scala-parity.test.ts](__tests__/kernel-scala-parity.test.ts)
- [__tests__/kernel-swift-parity.test.ts](__tests__/kernel-swift-parity.test.ts)
- [__tests__/kernel-tsjs-parity.test.ts](__tests__/kernel-tsjs-parity.test.ts)
- [__tests__/library-receiver-calls.test.ts](__tests__/library-receiver-calls.test.ts)
- [__tests__/new-expression-receiver.test.ts](__tests__/new-expression-receiver.test.ts)
- [__tests__/objc-file-scope-variables.test.ts](__tests__/objc-file-scope-variables.test.ts)
- [__tests__/objc-implementation-docs.test.ts](__tests__/objc-implementation-docs.test.ts)
- [__tests__/param-default-calls.test.ts](__tests__/param-default-calls.test.ts)
- [__tests__/swift-type-path-calls.test.ts](__tests__/swift-type-path-calls.test.ts)
- [__tests__/swift-wrapped-call-receivers.test.ts](__tests__/swift-wrapped-call-receivers.test.ts)
- [__tests__/sync-typed-local-member-retry.test.ts](__tests__/sync-typed-local-member-retry.test.ts)
- [__tests__/tauri-command-dead-code.test.ts](__tests__/tauri-command-dead-code.test.ts)
- [__tests__/ts-array-annotated-receivers.test.ts](__tests__/ts-array-annotated-receivers.test.ts)
- [__tests__/ts-this-field-element.test.ts](__tests__/ts-this-field-element.test.ts)
- [__tests__/vbnet-member-bodies.test.ts](__tests__/vbnet-member-bodies.test.ts)
- [codegraph-kernel/Cargo.lock](codegraph-kernel/Cargo.lock)
- [codegraph-kernel/Cargo.toml](codegraph-kernel/Cargo.toml)
- [codegraph-kernel/build.rs](codegraph-kernel/build.rs)
- [codegraph-kernel/grammars/scala/parser.c](codegraph-kernel/grammars/scala/parser.c)
- [codegraph-kernel/grammars/scala/scanner.c](codegraph-kernel/grammars/scala/scanner.c)
- [codegraph-kernel/src/ccpp/mod.rs](codegraph-kernel/src/ccpp/mod.rs)
- [codegraph-kernel/src/csharp.rs](codegraph-kernel/src/csharp.rs)
- [codegraph-kernel/src/dart.rs](codegraph-kernel/src/dart.rs)
- [codegraph-kernel/src/docstring.rs](codegraph-kernel/src/docstring.rs)
- [codegraph-kernel/src/go.rs](codegraph-kernel/src/go.rs)
- [codegraph-kernel/src/langs.rs](codegraph-kernel/src/langs.rs)
- [codegraph-kernel/src/lib.rs](codegraph-kernel/src/lib.rs)
- [codegraph-kernel/src/rustlang.rs](codegraph-kernel/src/rustlang.rs)
- [codegraph-kernel/src/scala.rs](codegraph-kernel/src/scala.rs)
- [codegraph-kernel/src/swift.rs](codegraph-kernel/src/swift.rs)
- [codegraph-kernel/src/tsjs/extractors.rs](codegraph-kernel/src/tsjs/extractors.rs)
- [codegraph-kernel/src/tsjs/mod.rs](codegraph-kernel/src/tsjs/mod.rs)
- [docs/design/ccpp-kernel-port-checklist.md](docs/design/ccpp-kernel-port-checklist.md)
- [docs/design/csharp-kernel-port-checklist.md](docs/design/csharp-kernel-port-checklist.md)
- [docs/design/dart-kernel-port-checklist.md](docs/design/dart-kernel-port-checklist.md)
- [docs/design/rust-kernel-migration-plan.md](docs/design/rust-kernel-migration-plan.md)
- [docs/design/rust-lang-kernel-port-checklist.md](docs/design/rust-lang-kernel-port-checklist.md)
- [docs/design/scala-kernel-port-checklist.md](docs/design/scala-kernel-port-checklist.md)
- [docs/design/swift-kernel-port-checklist.md](docs/design/swift-kernel-port-checklist.md)
- [scripts/kernel-parity.mjs](scripts/kernel-parity.mjs)
- [src/extraction/kernel/index.ts](src/extraction/kernel/index.ts)
- [src/extraction/languages/c-cpp.ts](src/extraction/languages/c-cpp.ts)
- [src/extraction/languages/dart.ts](src/extraction/languages/dart.ts)
- [src/extraction/languages/erlang.ts](src/extraction/languages/erlang.ts)
- [src/extraction/languages/go.ts](src/extraction/languages/go.ts)
- [src/extraction/languages/objc.ts](src/extraction/languages/objc.ts)
- [src/extraction/languages/rust.ts](src/extraction/languages/rust.ts)
- [src/extraction/languages/scala.ts](src/extraction/languages/scala.ts)
- [src/extraction/tree-sitter-helpers.ts](src/extraction/tree-sitter-helpers.ts)
- [src/extraction/tree-sitter-types.ts](src/extraction/tree-sitter-types.ts)
- [src/extraction/wasm/tree-sitter-scala.wasm](src/extraction/wasm/tree-sitter-scala.wasm)
- [src/resolution/dart-libraries.ts](src/resolution/dart-libraries.ts)
- [src/resolution/js-builtins.ts](src/resolution/js-builtins.ts)

</details>



The **Native Rust Kernel** (`codegraph-kernel`) is a high-performance extraction engine built in Rust using `napi-rs` [docs/design/rust-kernel-migration-plan.md:1-18](). It replaces the Tree-sitter parse-and-extract walk inside indexing workers, removing the overhead of the JavaScript-to-WASM memory boundary and accelerating symbol graph extraction across all supported languages [codegraph-kernel/src/go.rs:1-14]().

Sources: [docs/design/rust-kernel-migration-plan.md:1-18](), [codegraph-kernel/src/go.rs:1-14]()

## Architecture

The kernel operates as a native drop-in replacement for the TypeScript-based `TreeSitterExtractor`. Using a "Single Boundary Crossing" design, the TypeScript host passes the source text and file path to the native layer via `tryKernelExtract`, which executes AST traversal through specialized `Walker` implementations (`codegraph-kernel/src/go.rs`, `codegraph-kernel/src/rustlang.rs`, `codegraph-kernel/src/tsjs/mod.rs`) and returns flat, typed binary buffers [codegraph-kernel/src/go.rs:107-182]().

### System Entity Map
The following diagram bridges natural language subsystems to code entities across the TypeScript host and Rust kernel boundary.

**Diagram: TS-to-Rust Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageAndTSSpace"
        NodeHost["TreeSitterExtractor"] -->|"tryKernelExtract()"| KernelRouter["src/extraction/kernel/index.ts"]
        KernelRouter -->|"extractFromSource()"| IndexModule["index module"]
    end

    subgraph "NativeRustSpace"
        IndexModule -->|"napi.extract()"| NativeBridge["codegraph-kernel/src/lib.rs"]
        NativeBridge -->|"calls"| WalkerModules["Walker (codegraph-kernel/src/go.rs)"]
        WalkerModules -->|"populates"| BufferTables["Tables / Arena (codegraph-kernel/src/buffers.rs)"]
        BufferTables -->|"serializes to"| EmitOutStruct["EmitOut"]
    end

    EmitOutStruct -->|"decodes"| DecodeBuffers["decodeExtractBuffers()"]

    NativeBridge --> [codegraph-kernel/src/lib.rs:1-50]
    WalkerModules --> [codegraph-kernel/src/go.rs:168-171]
    EmitOutStruct --> [codegraph-kernel/src/go.rs:175-181]
    BufferTables --> [codegraph-kernel/src/go.rs:15-18]
```
Sources: [codegraph-kernel/src/go.rs:15-18](), [src/extraction/kernel/index.ts:1-25](), [codegraph-kernel/src/go.rs:107-120]()

## ABI Wire Contract

To minimize serialization overhead and cross-language allocation penalties, the kernel communicates using five flat tables (buffers) per file [codegraph-kernel/src/go.rs:175-181]().

| Buffer | Description |
| :--- | :--- |
| `meta` | File-level metadata (ABI version, line counts, timing metrics). |
| `nodes` | Fixed-width rows representing code symbols (`NodeRow`: kind, position, visibility, flags) [codegraph-kernel/src/go.rs:146-163](). |
| `edges` | Graph relationships between nodes (`EdgeRow`: source, target, kind) [codegraph-kernel/src/go.rs:178](). |
| `refs` | Unresolved references for cross-file name resolution (`RefRow`) [codegraph-kernel/src/go.rs:179](). |
| `arena` | Contiguous string storage holding string segments, names, signatures, and docstrings (`Arena`) [codegraph-kernel/src/go.rs:143-145](). |

Sources: [codegraph-kernel/src/go.rs:15-18](), [codegraph-kernel/src/go.rs:143-181]()

## Language Support & Routing

Routing to the kernel is managed via a per-language policy defined in TypeScript [src/extraction/kernel/index.ts:31-38](). A language is added to `DEFAULT_ROUTED` only after completing a byte-parity equivalence gate [src/extraction/kernel/index.ts:31-38]().

### Supported Languages
The following languages are routed to the native kernel by default:
*   **Web & Scripting:** `typescript`, `tsx`, `javascript`, `jsx`, `ruby`, `lua`, `luau` [src/extraction/kernel/index.ts:38-46](), [src/extraction/kernel/index.ts:62-67](), [src/extraction/kernel/index.ts:96-97]()
*   **Systems & Backend:** `c`, `cpp`, `rust`, `go`, `java`, `python` [src/extraction/kernel/index.ts:38-56]()
*   **Enterprise & Mobile:** `csharp`, `php`, `swift`, `kotlin`, `scala`, `dart` [src/extraction/kernel/index.ts:57-113]()

### Pre-Parse Hoisting
For languages requiring macro blanking or conditional compilation handling (such as `c`, `cpp`, and `csharp`), the `preParse` hook executes in TypeScript before invoking the kernel via `preParsedSource` [src/extraction/kernel/index.ts:138-141](). This ensures both the native and WASM paths receive identical offset-preserving source text.

Sources: [src/extraction/kernel/index.ts:31-141](), [codegraph-kernel/src/rustlang.rs:1-15]()

## Defer & Fallback Mechanism

The kernel maintains a strict graph-neutrality policy. If the native parser encounters unrecoverable parse tree errors, it gracefully defers to the WASM extraction engine [src/extraction/kernel/index.ts:33-36]().

### Per-File Deferral
A file defers to WASM if `has_error()` evaluates to true on the root Tree-sitter node [codegraph-kernel/src/go.rs:117-119](). This is necessary because error recovery behavior differs between UTF-8 (Native Rust) and UTF-16 (WASM) environments. Deferring ensures canonical error recovery [src/extraction/kernel/index.ts:33-36](). For macro-heavy C/C++ or conditional Swift codebases, macro expansion errors trigger per-file deferral by policy [scripts/kernel-parity.mjs:15-20]().

### Parity Validation Harnesses
Parity is strictly enforced via `scripts/kernel-parity.mjs`, which runs both extraction paths and diffs canonicalized `ExtractionResult` multisets [scripts/kernel-parity.mjs:3-9]().
*   **Grammar Parity:** Vitest suites assert that native and WASM grammars share identical node-kind and structural field extractions [__tests__/kernel-tsjs-parity.test.ts:45-55]().
*   **Behavioral Parity:** Parity sweeps ensure zero diffs on major repositories before enabling a language by default [scripts/kernel-parity.mjs:111-117]().

**Diagram: Extraction Pipeline with Fallback**
```mermaid
graph TD
    FileSource["FileSource"] -->|"preParse()"| preParsedSource["preParsedSource"]
    preParsedSource -->|"tryKernelExtract()"| tryKernelExtract["src/extraction/kernel/index.ts"]
    tryKernelExtract -->|"native.extract()"| RustKernel["RustKernel (codegraph-kernel)"]
    RustKernel -->|"has_error() == true"| DeferToWasm["DeferToWasm"]
    RustKernel -->|"Success"| FlatBuffers["FlatBuffers (EmitOut)"]
    FlatBuffers -->|"decodeExtractBuffers()"| ExtractionResult["ExtractionResult"]
    DeferToWasm -->|"extractFromSource()"| WasmExtractor["TreeSitterExtractor"]
    WasmExtractor -->|"ExtractionResult"| ExtractionResult

    RustKernel --> [codegraph-kernel/src/go.rs:117-119]
    DeferToWasm --> [src/extraction/kernel/index.ts:33-36]
    ExtractionResult --> [src/extraction/kernel/index.ts:21]
```
Sources: [src/extraction/kernel/index.ts:31-36](), [src/extraction/kernel/index.ts:21](), [scripts/kernel-parity.mjs:3-20](), [codegraph-kernel/src/go.rs:117-119]()

## Performance Characteristics

Migration to the native kernel yields measurable improvements across all performance benchmarks:
*   **Memory Efficiency:** Direct-to-store decoding prevents the main thread from materializing full intermediate Node objects, drastically reducing garbage collection pressure [docs/design/rust-kernel-migration-plan.md:28-31]().
*   **Throughput:** Large repositories such as `dubbo` (Java, 441k rows) and `django` (Python, 360k rows) achieve byte-identical output with significantly lower CPU overhead [docs/design/rust-kernel-migration-plan.md:25-33]().
*   **Specialized Walkers:** Bespoke per-language walkers (such as `codegraph-kernel/src/go.rs` and `codegraph-kernel/src/rustlang.rs`) bypass general query engines where query matching cannot express precise syntax semantics [codegraph-kernel/src/go.rs:1-14](), [codegraph-kernel/src/rustlang.rs:1-7]().

Sources: [docs/design/rust-kernel-migration-plan.md:25-70](), [codegraph-kernel/src/go.rs:1-14](), [codegraph-kernel/src/rustlang.rs:1-7]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [__tests__/name-matcher-memo-clears.test.ts](__tests__/name-matcher-memo-clears.test.ts)
- [__tests__/sync-memo-lifetime.test.ts](__tests__/sync-memo-lifetime.test.ts)
- [__tests__/sync-module-config-change.test.ts](__tests__/sync-module-config-change.test.ts)
- [__tests__/worker-teardown.test.ts](__tests__/worker-teardown.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/engine.ts](src/engine.ts)
- [src/resolution/frameworks/angular-router.ts](src/resolution/frameworks/angular-router.ts)
- [src/resolution/frameworks/cargo-workspace.ts](src/resolution/frameworks/cargo-workspace.ts)
- [src/resolution/frameworks/expo-modules.ts](src/resolution/frameworks/expo-modules.ts)
- [src/resolution/frameworks/rust.ts](src/resolution/frameworks/rust.ts)

</details>



This page serves as the entry point for developers contributing to CodeGraph (`@colbymchenry/codegraph`) [package.json:2-3](). It outlines the overall architecture, repository organization, and standard development workflows [AGENTS.md:7-12](). As a parent page, it provides a high-level overview of development practices and links to detailed child pages for building, testing, extending language support, and running agent benchmarks.

For information on using CodeGraph programmatically, see [Library API Reference](#8). For CLI usage, refer to [CLI Reference](#4).

---

## Repository Architecture & Subsystem Map

CodeGraph is organized around a layered codebase where core extraction, resolution, and traversal systems communicate through a unified SQLite store [AGENTS.md:7-12](). The system bridges natural language concepts and agent tool calls to precise AST nodes, database queries, and parser workers [AGENTS.md:60-75]().

### Diagram: Subsystem Architecture Mapping

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        AI_AGENT["AI Agent Interactions<br/>\"Claude Code or Cursor\""]
        CLI_USER["CLI Operations<br/>\"codegraph_index or serve\""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        API["CodeGraphFacade<br/>src/index.ts"]
        CLI_BIN["CliBinEntry<br/>src/bin/codegraph.ts"]
        ORCH["ExtractionOrchestrator<br/>src/extraction/orchestrator.ts"]
        RESOLV["ReferenceResolver<br/>src/resolution/resolver.ts"]
        TRAV["GraphTraverser<br/>src/graph/traverser.ts"]
        STORE["DatabaseConnection<br/>src/db/sqlite-adapter.ts"]
    end

    AI_AGENT --> API
    CLI_USER --> CLI_BIN
    CLI_BIN --> API
    API --> ORCH
    API --> RESOLV
    API --> TRAV
    ORCH --> STORE
    RESOLV --> STORE
    TRAV --> STORE
```

**Sources:** [AGENTS.md:7-75](), [src/index.ts:1-40]()

---

## Building from Source

Building CodeGraph requires Node.js (`>=20.0.0 <25.0.0`) [AGENTS.md:58-59]() and npm [package.json:1-60](). The build process compiles TypeScript source files, copies necessary SQL schemas and WebAssembly grammars, and prepares runtime assets into the `dist/` directory [AGENTS.md:16-34]().

### Diagram: Build Pipeline Workflow

```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        DEV["Developer Workflow<br/>\"npm run build\""]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TS_SRC["TypeScriptSources<br/>src/**/*.ts"]
        TSC["TypeScriptCompiler<br/>tsc"]
        COPY["AssetCopyScript<br/>package.json"]
        DIST["DistributionFolder<br/>dist/"]
        SCHEMA["SqlSchemaSource<br/>src/db/schema.sql"]
        WASM["WasmGrammars<br/>src/extraction/wasm/"]
    end

    DEV --> TS_SRC
    TS_SRC --> TSC
    TSC --> DIST
    SCHEMA --> COPY
    WASM --> COPY
    COPY --> DIST
```

**Sources:** [AGENTS.md:16-34](), [package.json:37-43]()

For comprehensive instructions on building from source, setting up local dependencies, native kernel compilation, and packaging release artifacts, see [Building from Source](#7.1).

**Sources:** [AGENTS.md:16-34](), [package.json:37-43]()

---

## Testing Infrastructure

CodeGraph relies on a robust test suite powered by Vitest [package.json:50-60]() covering unit extractions, reference resolution, integration workflows, and kernel parity suites [docs/AGENTS.md:7-19](). Tests are organized into workspace projects separating Node engine tests from browser-targeted UI packages [AGENTS.md:50-57]().

For details on running test suites, configuring fixtures, security tests, and executing targeted test patterns, see [Testing](#7.2).

**Sources:** [AGENTS.md:50-57](), [package.json:50-60](), [docs/AGENTS.md:7-19]()

---

## Extending Language Support

CodeGraph parses codebases deterministically using Tree-sitter [AGENTS.md:9-10](). Adding support for a new programming language involves obtaining or patching Tree-sitter grammars, configuring language extractors under `src/extraction/languages/`, and integrating verification steps [docs/AGENTS.md:7-19]().

For a complete walkthrough on integrating new grammars, implementing language extractors, and using the addition workflow, see [Adding Language Support](#7.3).

**Sources:** [AGENTS.md:9-10](), [docs/AGENTS.md:7-19]()

---

## Agent Evaluation Harness and Benchmarks

To ensure high retrieval quality and prevent regressions in AI assistant context building, CodeGraph includes an agent evaluation harness located in `scripts/agent-eval/` [docs/AGENTS.md:7-19](). This harness benchmarks retrieval accuracy, query latency, and token efficiency across defined A/B test arms and automated evaluation judges [docs/AGENTS.md:7-19]().

For details on running evaluation scripts, interpreting benchmark metrics, and analyzing reports under `docs/benchmarks`, see [Agent Evaluation Harness and Benchmarks](#7.4).

**Sources:** [docs/AGENTS.md:7-19]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [BUNDLING.md](BUNDLING.md)
- [CLAUDE.md](CLAUDE.md)
- [__tests__/bundle-launcher.test.ts](__tests__/bundle-launcher.test.ts)
- [__tests__/prepare-release.test.ts](__tests__/prepare-release.test.ts)
- [__tests__/synthesis-progress.test.ts](__tests__/synthesis-progress.test.ts)
- [__tests__/wasm-runtime-flags.test.ts](__tests__/wasm-runtime-flags.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/build-bundle.sh](scripts/build-bundle.sh)
- [scripts/npm-sdk.js](scripts/npm-sdk.js)
- [scripts/npm-shim.js](scripts/npm-shim.js)
- [scripts/pack-npm.sh](scripts/pack-npm.sh)
- [scripts/prepare-release.mjs](scripts/prepare-release.mjs)
- [src/extraction/wasm-runtime-flags.ts](src/extraction/wasm-runtime-flags.ts)

</details>



## Purpose and Scope

This page provides full technical documentation for building CodeGraph from source code. It covers system dependencies, TypeScript compilation, static asset copying, native Rust kernel compilation, WASM runtime flags, platform bundling scripts (`scripts/build-bundle.sh`), the npm shim self-heal mechanism (`scripts/npm-shim.js`), and the end-to-end release workflow (`.github/workflows/release.yml`, `install.sh`, `install.ps1`) [package.json:22-36](), [.github/workflows/release.yml:1-141](), [scripts/build-bundle.sh:1-148]().

---

## System Dependencies and Prerequisites

Building CodeGraph requires specific runtime environments, package managers, and compilation tooling to handle both the TypeScript/Node.js application layer and the native Rust extraction kernel.

| Requirement | Version Constraint / Target | Purpose | Code Reference |
|-------------|----------------------------|---------|----------------|
| Node.js | `>=20.0.0 <25.0.0` | Runtime environment; Node.js `>=22.5` preferred for `node:sqlite`. | [package.json:65-67]() |
| npm | `>=11.5.0` | Package manager supporting OIDC trusted publishing. | [.github/workflows/release.yml:100-102]() |
| Rust / Cargo | Latest Stable | Compiling the native extraction kernel `.node` modules. | [.github/workflows/release.yml:38-41]() |
| Git | Any recent version | Source control management and version detection. | [src/upgrade/index.ts:139-143]() |

The Node.js version constraint is strictly enforced. If execution detects unsupported runtimes or versions outside the allowed range, initialization halts [package.json:65-67]().

Sources: [package.json:65-67](), [.github/workflows/release.yml:38-102](), [src/upgrade/index.ts:139-143]()

---

## Repository Structure and Cloning

Clone the repository to begin local development:

```bash
git clone https://github.com/colbymchenry/codegraph.git
cd codegraph
```

The repository layout distributes responsibilities across dedicated directories:
- `src/` — TypeScript source code for the core graph engine, MCP server, and CLI [package.json:22]()
- `ui/` — Svelte frontend application workspace [package.json:19-21]()
- `codegraph-kernel/` — Rust source code for the native extraction kernel [.github/workflows/release.yml:32-41]()
- `scripts/` — Build, bundling, and release utility scripts [package.json:16]()
- `dist/` — Compiled JavaScript and assets output directory [package.json:15]()

Sources: [package.json:15-22](), [.github/workflows/release.yml:32-41]()

---

## TypeScript Compilation and Asset Copying

The build process compiles TypeScript source files into `dist/`, copies database schemas and tree-sitter WASM grammars, and builds the UI workspace [package.json:22-36]().

### Build Commands
Executing `npm run build` performs the following canonical script pipeline [package.json:23-27]():
1. `tsc` — Compiles TypeScript files from `src/` into `dist/`.
2. `npm run copy-assets` — Invokes a Node script that ensures `dist/db/` exists, copies `src/db/schema.sql`, and synchronizes all `.wasm` files from `src/extraction/wasm/` to `dist/extraction/wasm/` [package.json:27]().
3. `npm run build:ui` — Compiles the Svelte workspace in `ui/` and verifies asset output via `scripts/check-ui-build.mjs` [package.json:24]().
4. `chmod 755 dist/bin/codegraph.js` — Sets execution permissions on the CLI entry point [package.json:23]().

### Build Pipeline Architecture

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        BuildTarget["BuildFromSource"]
        CopyAssetTask["CopyStaticAssets"]
    end

    subgraph "CodeEntitySpace"
        NpmBuild["npm run build [package.json:23]"]
        TscCompile["tsc [package.json:23]"]
        CopyScript["copy-assets [package.json:27]"]
        SchemaSql["src/db/schema.sql [package.json:27]"]
        WasmDir["src/extraction/wasm/*.wasm [package.json:27]"]
        DistDir["dist/ [package.json:15]"]
    end

    BuildTarget --> NpmBuild
    NpmBuild --> TscCompile
    NpmBuild --> CopyScript
    TscCompile --> DistDir
    CopyAssetTask --> CopyScript
    SchemaSql --> CopyScript
    WasmDir --> CopyScript
    CopyScript --> DistDir
```

Sources: [package.json:15-36]()

---

## Native Extraction Kernel and WASM Builds

CodeGraph combines a pure-JavaScript/WASM extraction fallback with a native Rust extraction kernel (`codegraph-kernel`) for high-performance symbol parsing [.github/workflows/release.yml:32-41](), [scripts/build-bundle.sh:82-98]().

### Kernel Compilation
Kernel prebuilds are compiled using `scripts/build-kernel.sh` for specific target triples (e.g., `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`) [.github/workflows/release.yml:43-55](). Vendored-grammar C languages (such as Kotlin, Lua, Scala, and Dart) compile their parser components via the `cc` Rust crate during this phase [.github/workflows/release.yml:38-41]().

### WASM Runtime Flags (`--liftoff-only`)
Tree-sitter grammars are large WebAssembly modules. On Node.js `>=22`, V8's "turboshaft" optimizing compiler can exhaust its internal compilation Zone arena, triggering a fatal process termination (`Fatal process out of memory: Zone`) [src/extraction/wasm-runtime-flags.ts:4-10](). 

To prevent this, CodeGraph enforces the `--liftoff-only` V8 flag across all launch paths [src/extraction/wasm-runtime-flags.ts:41]():
- Defined in `WASM_RUNTIME_FLAGS` [src/extraction/wasm-runtime-flags.ts:41]()
- Applied by bundles via `scripts/build-bundle.sh` [scripts/build-bundle.sh:113-121]() and `scripts/npm-shim.js` [scripts/npm-shim.js:105-107]()
- Automatically re-executed if missing via `relaunchWithWasmRuntimeFlagsIfNeeded()` [src/extraction/wasm-runtime-flags.ts:119-137]()

Sources: [.github/workflows/release.yml:32-55](), [scripts/build-bundle.sh:82-98](), [src/extraction/wasm-runtime-flags.ts:1-137]()

---

## Platform Bundling Scripts

The `scripts/build-bundle.sh` script packages CodeGraph into a self-contained archive containing an official Node.js runtime, compiled application code, production dependencies, and an optional native kernel module [scripts/build-bundle.sh:1-148]().

### Bundling Pipeline Steps
1. **Runtime Fetching:** Downloads the official Node.js distribution (default `v24.22.1`) for the target platform (e.g., `darwin-arm64`, `linux-x64`, `win32-x64`) [scripts/build-bundle.sh:23-55]().
2. **App Staging:** Copies `dist/` into `STAGE/lib/dist` and verifies UI build outputs using `scripts/check-ui-build.mjs` [scripts/build-bundle.sh:82-94]().
3. **Dependency Pruning:** Installs production-only dependencies via `npm ci --omit=dev --ignore-scripts` inside the stage directory, omitting dev-only workspaces [scripts/build-bundle.sh:95-102]().
4. **Kernel Inclusion:** Checks for a prebuilt `codegraph-kernel.node` binary and copies it into `STAGE/lib/kernel/` if present [scripts/build-bundle.sh:111-122]().
5. **Launcher Generation:** Generates platform-specific launchers (`bin/codegraph`, `bin/codegraph.cmd`) configured with `--liftoff-only` and `--disable-warning=ExperimentalWarning` [scripts/build-bundle.sh:124-142]().

Sources: [scripts/build-bundle.sh:1-148]()

---

## Release Workflow and Installer Scripts

CodeGraph release engineering uses GitHub Actions workflows, shell installers (`install.sh`), PowerShell installers (`install.ps1`), and runtime upgrade handlers (`src/upgrade/index.ts`) [ .github/workflows/release.yml:1-141](), [install.sh:1-151](), [install.ps1:1-132](), [src/upgrade/index.ts:1-146]().

### Release Workflow (`.github/workflows/release.yml`)
The GitHub Actions workflow automates release execution:
1. **Kernel Job:** Runs a matrix across macOS, Linux, and Windows runners to compile native prebuilds (`codegraph-kernel.node`), uploading artifacts via `actions/upload-artifact` [.github/workflows/release.yml:42-69]().
2. **Release Job:** Authenticates via OIDC trusted publishing (avoiding static tokens), synchronizes version numbers in `package-lock.json`, executes `npm ci`, and publishes archives and npm packages [.github/workflows/release.yml:71-141]().

### Standalone Installers & Self-Heal
- **Unix Installer (`install.sh`):** Downloads target archives into `~/.codegraph/versions/<version>`, creates symlinks at `~/.local/bin/codegraph`, and prunes stale version directories [install.sh:71-116]().
- **Windows Installer (`install.ps1`):** Unpacks bundles into staging paths and executes atomic file replacement via `Install-CodeGraphFiles`, handling locked file scenarios by renaming replaced binaries aside (`.old-<token>`) [install.ps1:19-89]().
- **npm Shim & Self-Heal (`scripts/npm-shim.js`):** Resolves optional platform dependencies (`@colbymchenry/codegraph-<platform>-<arch>`). If mirrors or proxies omit optional dependencies, it triggers a network self-heal fallback, downloading the matching archive directly from GitHub Releases into `~/.codegraph/bundles` [scripts/npm-shim.js:9-148]().

### Bundle Execution and Installer Architecture

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserInstall["InstallCodeGraphBundle"]
        SelfHealProc["SelfHealMissingOptionalDep"]
    end

    subgraph "CodeEntitySpace"
        UnixInstallScript["install.sh [install.sh:71]"]
        WinInstallScript["install.ps1 [install.ps1:111]"]
        WinSwapFunc["Install-CodeGraphFiles [install.ps1:19]"]
        NpmShimLauncher["scripts/npm-shim.js [scripts/npm-shim.js:44]"]
        UpgradeModule["src/upgrade/index.ts [src/upgrade/index.ts:97]"]
    end

    UserInstall --> UnixInstallScript
    UserInstall --> WinInstallScript
    WinInstallScript --> WinSwapFunc
    SelfHealProc --> NpmShimLauncher
    UnixInstallScript --> UpgradeModule
```

Sources: [.github/workflows/release.yml:1-141](), [install.sh:1-151](), [install.ps1:1-132](), [scripts/npm-shim.js:1-148](), [src/upgrade/index.ts:1-146]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [__tests__/cli-affected-test-conventions.test.ts](__tests__/cli-affected-test-conventions.test.ts)
- [__tests__/dead-code.test.ts](__tests__/dead-code.test.ts)
- [__tests__/filelock-stale-takeover.test.ts](__tests__/filelock-stale-takeover.test.ts)
- [__tests__/fixtures/filelock-contender.cjs](__tests__/fixtures/filelock-contender.cjs)
- [__tests__/git-index-currency.test.ts](__tests__/git-index-currency.test.ts)
- [__tests__/global-setup-home-sandbox.ts](__tests__/global-setup-home-sandbox.ts)
- [__tests__/is-test-file.test.ts](__tests__/is-test-file.test.ts)
- [__tests__/lazy-frameworks-eager.ts](__tests__/lazy-frameworks-eager.ts)
- [__tests__/lazy-frameworks.test.ts](__tests__/lazy-frameworks.test.ts)
- [__tests__/parse-pool.test.ts](__tests__/parse-pool.test.ts)
- [__tests__/security.test.ts](__tests__/security.test.ts)
- [__tests__/sparse-checkout.test.ts](__tests__/sparse-checkout.test.ts)
- [__tests__/test-home-sandbox.test.ts](__tests__/test-home-sandbox.test.ts)
- [__tests__/ts-ambient-exports.test.ts](__tests__/ts-ambient-exports.test.ts)
- [__tests__/unittest-named-files.test.ts](__tests__/unittest-named-files.test.ts)
- [__tests__/unittests-directories.test.ts](__tests__/unittests-directories.test.ts)
- [__tests__/vitest-worker-flags.test.ts](__tests__/vitest-worker-flags.test.ts)
- [docs/README.md](docs/README.md)
- [src/extraction/lazy-frameworks.ts](src/extraction/lazy-frameworks.ts)
- [src/extraction/parse-pool.ts](src/extraction/parse-pool.ts)
- [src/extraction/parse-worker.ts](src/extraction/parse-worker.ts)
- [src/graph/dead-code.ts](src/graph/dead-code.ts)
- [src/ui-server/api/deadcode.ts](src/ui-server/api/deadcode.ts)
- [src/utils.ts](src/utils.ts)
- [ui/package.json](ui/package.json)
- [vitest.config.mts](vitest.config.mts)

</details>



This page documents CodeGraph's test infrastructure, test organization, sandboxing mechanisms, and how to run and write tests. Testing is implemented using **Vitest** [vitest.config.mts:1-11]() and covers the extraction pipeline, reference resolution, the foundation layer (database, configuration), security validation, kernel parity suites, fixtures, parse worker pools, git currency, and integration scenarios. It also details the `agent-eval` suite used for benchmarking AI assistant performance and retrieval quality.

---

## Test Framework and Workspace Architecture

CodeGraph uses **Vitest** as its primary test framework, structured with workspace projects separating the core Node.js engine from the browser-based Svelte UI package [vitest.config.mts:1-116](). Vitest provides native TypeScript support and handles the asynchronous nature of Tree-sitter and SQLite operations.

### Configuration and Project Splitting

The test environment is configured via `vitest.config.mts` [vitest.config.mts:1-116](). To protect the host system and ensure deterministic test runs, the test suite injects global execution flags and isolates processes:
*   **Workspace Projects:** Vitest is divided into two projects: an `engine` project running in a Node environment (`__tests__/**/*.test.ts`) and a `ui` project running in `jsdom` (`__tests__/ui-package.test.ts`) with Svelte compilation support [vitest.config.mts:72-114]().
*   **Runtime Flag Injection:** V8 flags (`WASM_RUNTIME_FLAGS`) are passed via `execArgv` to all test forks [vitest.config.mts:67](). This keeps Tree-sitter grammar compilation on the Liftoff baseline tier, preventing background tier-up jobs from exhausting compiler Zones and crashing workers with `Fatal process out of memory: Zone` [vitest.config.mts:54-67]().
*   **Environment Defaults:** Node execution guards are bypassed for tests (`CODEGRAPH_ALLOW_UNSAFE_NODE: '1'`) and telemetry is disabled (`CODEGRAPH_TELENETRY: '0'`) to prevent test runs from logging tool calls as real usage [vitest.config.mts:43-52]().

| Script | Command | Purpose |
|--------|---------|---------|
| `test` | `vitest run` | Run all test suites once |
| `test:watch` | `vitest` | Run tests in interactive watch mode |
| `test:coverage` | `vitest run --coverage` | Generate V8 coverage report [vitest.config.mts:68-71]() |
| `test:eval` | `vitest run __tests__/evaluation/` | Run retrieval evaluation benchmarks |

Title: "VitestWorkspaceAndSandboxArchitecture"
```mermaid
graph TD
    subgraph "WorkspaceConfig"
        Config["vitest.config.mts"]
        ExecArgv["WASM_RUNTIME_FLAGS"]
        Env["EnvironmentOverrides"]
    end

    subgraph "VitestProjects"
        EngineProject["engine: Node Environment (__tests__/**/*.test.ts)"]
        UIProject["ui: jsdom Environment (__tests__/ui-package.test.ts)"]
    end

    subgraph "IsolationLayers"
        Sandbox["setup-home-sandbox.ts"]
        DistCheck["global-setup-dist.ts"]
    end

    Config --> EngineProject
    Config --> UIProject
    ExecArgv --> EngineProject
    Env --> EngineProject
    Sandbox --> EngineProject
    DistCheck --> EngineProject
```

Sources: [vitest.config.mts:1-116](), [__tests__/setup-home-sandbox.ts:1-23]()

---

## Sandboxing and Global Setup

To ensure test isolation and reproducibility across developer machines and continuous integration runners, CodeGraph implements strict file and environment sandboxing.

### Home Directory Sandbox (`setup-home-sandbox.ts`)
Every engine test file is assigned a throwaway home directory via setup files [__tests__/setup-home-sandbox.ts:1-23](). This prevents tests from reading or writing to the developer's real global state (such as Claude prompt hooks in `~/.claude/settings.json`, daemon registries, or agent configs) [__tests__/test-home-sandbox.test.ts:1-46]().
*   `os.homedir()` and related environment variables (`HOME`, `USERPROFILE`, `HOMEDRIVE`, `HOMEPATH`) are redirected to an isolated temp path [__tests__/test-home-sandbox.test.ts:60-66]().
*   Agent configuration directories (`CLAUDE_CONFIG_DIR`, etc.) are isolated [__tests__/test-home-sandbox.test.ts:33-38]().
*   Git's global configuration is pinned to a seeded sandbox file (`GIT_CONFIG_GLOBAL`) containing test user credentials [__tests__/test-home-sandbox.test.ts:48-56]().

### Dist Prereq Assurance (`global-setup-dist.ts`)
Suites that spawn the built CLI or viewer rely on a current `dist/` build [vitest.config.mts:15-17](). The `ensureTestDist` global setup utility verifies and rebuilds code in dependency order upon detecting missing outputs or modified source files.

Sources: [__tests__/setup-home-sandbox.ts:1-74](), [__tests__/test-home-sandbox.test.ts:1-91](), [vitest.config.mts:15-20]()

---

## Foundation, Security, and Concurrency Tests

### Security Infrastructure (`security.test.ts`)
Security tests validate core platform protections:
*   **FileLock:** Tests cross-process locking (`FileLock`) in `src/utils.ts` to prevent index corruption, verifying stale lock detection for dead PIDs, protection of live holders past stale timestamps, and idempotent release behavior [__tests__/security.test.ts:37-158](), [src/utils.ts:1-164]().
*   **Path Traversal & Root Containment:** Validates `validatePathWithinRoot` and `lexicalPathWithinRoot` to ensure the system never operates on sensitive system directories or follows symlinks escaping the project root (issue #527) [__tests__/security.test.ts:160-230](), [src/utils.ts:98-160](). It also verifies filesystem root containment for Windows drive roots (`Z:\`) and POSIX `/` (issue #415) [__tests__/security.test.ts:205-211]().

### Parse Worker Pool (`parse-pool.test.ts`)
Tests in `__tests__/parse-pool.test.ts` drive the parse worker pool scheduling logic (`ParseWorkerPool`) using injected fake workers [__tests__/parse-pool.test.ts:1-153](), [src/extraction/parse-pool.ts:1-140](). They verify queue management, worker growth, recycling intervals, crash recovery, timeout budgeting (`resolveParseTimeoutMs`, `resolveParseBudgetMs`), and pool sizing logic (`resolveParsePoolSize`) without spawning actual threads [__tests__/parse-pool.test.ts:84-148]().

### Git Index Currency (`git-index-currency.test.ts`)
Tests in `__tests__/git-index-currency.test.ts` verify graph currency across git commits, branch switches, and file restorations [__tests__/git-index-currency.test.ts:1-125](). They test scenarios where dirty files are restored via `git restore`, ensuring `getChangedFiles()` correctly detects modifications and that synchronization updates symbols accurately [__tests__/git-index-currency.test.ts:39-125]().

Sources: [__tests__/security.test.ts:1-230](), [src/utils.ts:38-160](), [__tests__/parse-pool.test.ts:1-153](), [src/extraction/parse-pool.ts:1-140](), [__tests__/git-index-currency.test.ts:1-125]()

---

## Extraction Heuristics and Parity Suites

### Test File Heuristics (`is-test-file.test.ts`)
Tests in `__tests__/is-test-file.test.ts` validate the `isTestFile` and `isTestPath` heuristics used to deprioritize test code in search and explore ranking [__tests__/is-test-file.test.ts:1-128](). The suite covers multi-ecosystem patterns including:
*   Kotlin test source sets (`jvmTest/`, `commonTest/`, `*Test.kt`) [__tests__/is-test-file.test.ts:36-42]().
*   Swift test directories (`Tests/`, `*Tests.swift`) [__tests__/is-test-file.test.ts:43-46]().
*   Go test files and testdata directories (`_test.go`, `testdata/`, `testutil/`) [__tests__/is-test-file.test.ts:16-23]().
*   Google C++ unittest naming conventions (`_unittest.cc`, `unittests/`) with false-positive guards ensuring files like `latest.kt` or `unittest.go` (framework implementation) are correctly classified as production code [__tests__/is-test-file.test.ts:59-122]().

Sources: [__tests__/is-test-file.test.ts:1-128]()

---

## Agent Evaluation Harness (`scripts/agent-eval/`)

The `agent-eval` suite benchmarks CodeGraph's impact on AI assistant performance using the real `claude` CLI [scripts/agent-eval/run-all.sh:1-7](). It tracks feedback metrics to quantify retrieval efficiency.

### Evaluation Feedback Metrics

| Metric | Code Reference | Description |
| :--- | :--- | :--- |
| **Residual Occupancy** | `parseSession` [scripts/agent-eval/parse-run.mjs:102]() | Measures tokens still resident in the context window at the end of a run [docs/benchmarks/residual-context-occupancy.md:8-10](). |
| **Explore Sufficiency** | `classifySufficiency` [scripts/agent-eval/parse-run.mjs:300]() | Buckets what the agent did *next* after an explore call [docs/benchmarks/explore-sufficiency.md:8-21](). |
| **Allocation Efficiency** | `computeAllocation` [scripts/agent-eval/parse-run.mjs:500]() | Share of returned bytes for files the agent's final answer actually cited [docs/benchmarks/explore-allocation-efficiency.md:8-15](). |

### Natural Language Space to Code Entity Space Mapping
This diagram maps natural language evaluation queries to the underlying code entities stored in SQLite tables via CodeGraph query and traversal components.

Title: "NaturalLanguageToCodeEntityMapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserQuery[""How does bulk indexing work?""]
        EvalCase["EvalTestCase"]
    end

    subgraph "CodeIntelligenceSpace"
        CG["CodeGraph.findRelevantContext"]
        Search["SearchEngine.search"]
        Traverse["Graph.expand"]
    end

    subgraph "CodeEntitySpaceSQLite"
        Nodes["nodes_table"]
        Edges["edges_table"]
        FTS["nodes_fts"]
    end

    UserQuery --> EvalCase
    EvalCase --> CG
    CG --> Search
    CG --> Traverse
    Search --> FTS
    Traverse --> Edges
    FTS --> Nodes
    Edges --> Nodes
```

Sources: [__tests__/evaluation/test-cases.ts:66-71](), [src/db/queries.ts:20-116]()

### Agent-Eval Processing Flow
This diagram illustrates how raw execution logs are processed through evaluation parser functions to generate side-by-side benchmark comparison reports.

Title: "AgentEvalProcessingFlow"
```mermaid
graph TD
    subgraph "ExecutionPhase"
        RunAll["run-all.sh"]
        Claude["ClaudeCLI"]
        Logs["run-headless-with.jsonl"]
    end

    subgraph "AnalysisPhase"
        ParseRun["parseSession"]
        Suff["classifySufficiency"]
        Alloc["computeAllocation"]
        Occ["OccupancyCalculation"]
    end

    subgraph "Reporting"
        Compare["compare-arms.mjs"]
        Table["SideBySideComparison"]
    end

    RunAll --> Claude
    Claude --> Logs
    Logs --> ParseRun
    ParseRun --> Suff
    ParseRun --> Alloc
    ParseRun --> Occ
    Suff --> Compare
    Alloc --> Compare
    Occ --> Compare
    Compare --> Table
```

Sources: [scripts/agent-eval/run-all.sh:93-124](), [scripts/agent-eval/parse-run.mjs:102-132](), [docs/benchmarks/agent-eval-feedback-metrics.md:75-111]()

---

# Page: Adding Language Support

# Adding Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-lang/SKILL.md](.claude/skills/add-lang/SKILL.md)
- [.cursor/rules/codegraph.mdc](.cursor/rules/codegraph.mdc)
- [__tests__/add-lang-check-grammar.test.ts](__tests__/add-lang-check-grammar.test.ts)
- [__tests__/add-lang-verify-extraction.test.ts](__tests__/add-lang-verify-extraction.test.ts)
- [__tests__/cobol-sequence-area-period.test.ts](__tests__/cobol-sequence-area-period.test.ts)
- [__tests__/mcp-nested-repo-projectpath.test.ts](__tests__/mcp-nested-repo-projectpath.test.ts)
- [__tests__/mcp-projectpath-file.test.ts](__tests__/mcp-projectpath-file.test.ts)
- [__tests__/ui-highlight-bounded.test.ts](__tests__/ui-highlight-bounded.test.ts)
- [__tests__/worktree-detection.test.ts](__tests__/worktree-detection.test.ts)
- [docs/SEARCH_QUALITY_LOOP.md](docs/SEARCH_QUALITY_LOOP.md)
- [docs/design/callback-edge-synthesis.md](docs/design/callback-edge-synthesis.md)
- [docs/grammars/tree-sitter-cobol.md](docs/grammars/tree-sitter-cobol.md)
- [docs/grammars/tree-sitter-cobol.patch](docs/grammars/tree-sitter-cobol.patch)
- [scripts/add-lang/bench.sh](scripts/add-lang/bench.sh)
- [scripts/add-lang/check-grammar.mjs](scripts/add-lang/check-grammar.mjs)
- [scripts/add-lang/dump-ast.mjs](scripts/add-lang/dump-ast.mjs)
- [scripts/add-lang/verify-extraction.mjs](scripts/add-lang/verify-extraction.mjs)
- [src/extraction/parse-budget.ts](src/extraction/parse-budget.ts)
- [src/extraction/wasm/tree-sitter-cobol.wasm](src/extraction/wasm/tree-sitter-cobol.wasm)
- [src/sync/worktree.ts](src/sync/worktree.ts)
- [src/ui-server/highlight/bounded-tokenize.ts](src/ui-server/highlight/bounded-tokenize.ts)
- [src/ui-server/highlight/index.ts](src/ui-server/highlight/index.ts)
- [src/ui-server/highlight/tokenize-worker.ts](src/ui-server/highlight/tokenize-worker.ts)

</details>



This page provides a technical guide for developers extending CodeGraph to support additional programming languages. It covers obtaining and patching Tree-sitter grammars (including WebAssembly artifacts and health-checking scripts), configuring the `LanguageExtractor` interface, wiring the language across core modules, utilizing the `/add-lang` skill workflow, and executing verification and benchmarking steps [.claude/skills/add-lang/SKILL.md:1-139]().

## Overview and Architecture

CodeGraph uses [Tree-sitter](https://tree-sitter.github.io/tree-sitter/) WebAssembly (WASM) grammars for universal cross-platform parsing. Extraction is performed via a multi-language pipeline that maps Abstract Syntax Tree (AST) nodes to the CodeGraph knowledge model.

The language support system is centralized across several core modules:
- `src/types.ts`: Defines the `Language` union and default file include patterns [src/types.ts:86-131]().
- `src/extraction/grammars.ts`: Handles grammar loading, caching, and file extension mapping (`EXTENSION_MAP`, `WASM_GRAMMAR_FILES`) [src/extraction/grammars.ts:21-54]().
- `src/extraction/tree-sitter-types.ts`: Interface definitions for `LanguageExtractor`.
- `src/extraction/languages/`: Directory containing per-language extraction logic and the registry barrel (`src/extraction/languages/index.ts`) [src/extraction/languages/index.ts:40-72]().

**Diagram: Natural Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Query_Space"
        Q[""How does the caching system work?""]
    end

    subgraph "Extraction_Pipeline"
        TS["TreeSitterExtractor"]
        LE["LanguageExtractor"]
        AST["Tree-sitter AST"]
        WASM["WebAssembly Grammar Runtime"]
    end

    subgraph "Code_Entity_Space"
        Node["Node kind: 'method', name: 'evict'"]
        Edge["Edge kind: 'calls'"]
        Ref["UnresolvedReference"]
    end

    Q -->|"findRelevantContext()"| Node
    TS --> WASM
    WASM --> LE
    LE -->|"maps"| AST
    AST -->|"createNode()"| Node
    AST -->|"addUnresolvedReference()"| Ref
```

Sources: [src/types.ts:86-131](), [src/extraction/grammars.ts:21-54](), [src/extraction/languages/index.ts:40-72](), [.claude/skills/add-lang/SKILL.md:1-37]()

---

## The `add-lang` Skill Workflow

Adding a new language follows a rigorous, end-to-end autonomous workflow defined in the developer skill toolkit [.claude/skills/add-lang/SKILL.md:1-139](). 

### Step 1 — Resolve and Short-Circuit
Check whether the language is already wired by inspecting the `LANGUAGES` constant in `src/types.ts` and the `EXTRACTORS` map in `src/extraction/languages/index.ts` [.claude/skills/add-lang/SKILL.md:39-45](). If already supported, skip directly to benchmarking.

### Step 2 — Grammar Acquisition and Health Check
Verify whether an official WASM grammar exists in `tree-sitter-wasms` or if a grammar must be vendored into `src/extraction/wasm/` [src/extraction/grammars.ts:21-54](), [.claude/skills/add-lang/SKILL.md:47-78](). 

Before writing any extractor code, run the grammar health-checking harness to catch heap corruption bugs or ABI mismatches:
```bash
node scripts/add-lang/check-grammar.mjs <lang> path/to/valid-sample.<ext>
```
The script runs the grammar in a child process under indexing's V8 flags, parsing a valid sample repeatedly to detect shared-heap corruption, parsing failures, memory exhaustion, or hanging [scripts/add-lang/check-grammar.mjs:43-52](). If a grammar fails, a newer or patched ABI 14/15 build must be vendored [src/extraction/wasm/]() [.claude/skills/add-lang/SKILL.md:67-78]().

### Step 3 — Discover AST Node Types
Use the AST dump utility with a representative sample source file to analyze node frequencies and field names (`name:`, `parameters:`, `body:`, `return_type:`) [.claude/skills/add-lang/SKILL.md:80-93]():
```bash
node scripts/add-lang/dump-ast.mjs <lang> path/to/sample.<ext>
```

### Step 4 — Wiring the Language (Four Essential Files)
Integrating a new language requires updating four core files (and occasionally a fifth core touch):
1. **`src/types.ts`**: Add the language token to the `LANGUAGES` const and ensure default file include patterns are configured [src/types.ts:86-131](), [.claude/skills/add-lang/SKILL.md:99-103]().
2. **`src/extraction/grammars.ts`**: Register the WASM filename in `WASM_GRAMMAR_FILES`, map file extensions in `EXTENSION_MAP`, and update vendored path branches if necessary [src/extraction/grammars.ts:21-174](), [.claude/skills/add-lang/SKILL.md:104-110]().
3. **`src/extraction/languages/<lang>.ts`**: Implement and export the `LanguageExtractor` interface defining node types (`functionTypes`, `classTypes`, `methodTypes`, `importTypes`, `callTypes`, etc.) and visitor hooks [.claude/skills/add-lang/SKILL.md:111-118]().
4. **`src/extraction/languages/index.ts`**: Import the new extractor and add it to the `EXTRACTORS` record map [src/extraction/languages/index.ts:11-72](), [.claude/skills/add-lang/SKILL.md:119-121]().

Sources: [.claude/skills/add-lang/SKILL.md:39-121](), [scripts/add-lang/check-grammar.mjs:1-65]()

---

## Grammar Acquisition, Health Checks, and Patching

When grammars require custom parsing rules (such as COBOL's `EXEC ... END-EXEC` blocks or complex macro syntax), grammars are patched and vendored [docs/grammars/tree-sitter-cobol.md:13-27](). For example, `tree-sitter-cobol.wasm` is built with custom external scanner patches and wide mode support for free-format sources [docs/grammars/tree-sitter-cobol.md:3-45]().

Rebuilding vendored WASM artifacts involves applying local patches to the upstream grammar repository, generating the parser, and compiling via Emscripten [docs/grammars/tree-sitter-cobol.md:78-101]().

Sources: [docs/grammars/tree-sitter-cobol.md:1-127](), [src/extraction/wasm/tree-sitter-cobol.wasm]()

---

## Implementing Language Extractors (`LanguageExtractor`)

The `LanguageExtractor` interface maps AST nodes to CodeGraph entities. Required fields include:
- Symbol categorization sets: `functionTypes`, `classTypes`, `methodTypes`, `interfaceTypes`, `structTypes`, `enumTypes`, `typeAliasTypes`, `importTypes`, `callTypes`, `variableTypes`.
- Traversal field mappings: `nameField`, `bodyField`, `paramsField`.
- Custom visitor hooks: `getSignature`, `getVisibility`, `isExported`, `extractImport`, `visitNode`, `getReceiverType`, `interfaceKind`, `enumMemberTypes`.

Sources: [.claude/skills/add-lang/SKILL.md:111-118](), [src/extraction/tree-sitter-types.ts:1-50]()

---

## Verification and Benchmarking

New language support must be verified against real-world repositories using verification scripts and benchmark suites to guarantee high retrieval quality and precise symbol resolution [docs/SEARCH_QUALITY_LOOP.md:1-44]().

**Diagram: Verification and Benchmarking Data Flow**
```mermaid
graph TD
    subgraph "Verification_Execution"
        Verify["verify-extraction.mjs"]
        Bench["bench.sh"]
    end

    subgraph "Code_Entity_Space"
        DB["codegraph.db"]
        Status["status --json"]
        Nodes["nodesByKind (method, class, function)"]
    end

    subgraph "Corpus_Validation"
        Corpus["corpus.json repositories"]
        Eval["agent-eval/run-all.sh A/B"]
    end

    Verify -->|"runCodegraph()"| Status
    Status --> Nodes
    Nodes --> DB
    Verify -->|"exit code 0/1"| Bench
    Bench --> Corpus
    Corpus --> Eval
```

### Verification Steps
1. **Build and Test Loop**: Run `npm run build` to compile TypeScript and copy WASM assets into `dist/`, then execute extraction verification on a sample repository [.claude/skills/add-lang/SKILL.md:130-139]() [src/extraction/grammars.ts:1-7]():
   ```bash
   npm run build
   node scripts/add-lang/verify-extraction.mjs <sample-repo> <lang>
   ```
2. **Corpus Benchmarking**: Use `scripts/add-lang/bench.sh` to clone, wipe, index, verify extraction, and run retrieval A/B tests against popular corpus repositories [scripts/add-lang/bench.sh:11-79]().

Sources: [.claude/skills/add-lang/SKILL.md:130-139](), [scripts/add-lang/verify-extraction.mjs:1-117](), [scripts/add-lang/bench.sh:1-79](), [docs/SEARCH_QUALITY_LOOP.md:1-44]()

---

# Page: Agent Evaluation Harness and Benchmarks

# Agent Evaluation Harness and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/SKILL.md](.claude/skills/agent-eval/SKILL.md)
- [__tests__/explore-named-symbol-render.test.ts](__tests__/explore-named-symbol-render.test.ts)
- [__tests__/fixtures/tail-render-ts/README.md](__tests__/fixtures/tail-render-ts/README.md)
- [__tests__/fixtures/tail-render-ts/package.json](__tests__/fixtures/tail-render-ts/package.json)
- [__tests__/fixtures/tail-render-ts/src/components/ChatComposer.ts](__tests__/fixtures/tail-render-ts/src/components/ChatComposer.ts)
- [__tests__/fixtures/tail-render-ts/src/lib/message-builder.ts](__tests__/fixtures/tail-render-ts/src/lib/message-builder.ts)
- [__tests__/fixtures/tail-render-ts/src/lib/session-store.ts](__tests__/fixtures/tail-render-ts/src/lib/session-store.ts)
- [__tests__/fixtures/tail-render-ts/src/lib/socket.ts](__tests__/fixtures/tail-render-ts/src/lib/socket.ts)
- [__tests__/fixtures/tail-render-ts/types/worker-configuration.d.ts](__tests__/fixtures/tail-render-ts/types/worker-configuration.d.ts)
- [docs/benchmarks/agent-eval-feedback-metrics.md](docs/benchmarks/agent-eval-feedback-metrics.md)
- [docs/benchmarks/answer-directly-vs-explore-agent.md](docs/benchmarks/answer-directly-vs-explore-agent.md)
- [docs/benchmarks/call-sequence-analysis.md](docs/benchmarks/call-sequence-analysis.md)
- [docs/benchmarks/explore-allocation-efficiency.md](docs/benchmarks/explore-allocation-efficiency.md)
- [docs/benchmarks/explore-cluster-starvation-cg36.md](docs/benchmarks/explore-cluster-starvation-cg36.md)
- [docs/benchmarks/explore-noise-epic-cg24.md](docs/benchmarks/explore-noise-epic-cg24.md)
- [docs/benchmarks/explore-sufficiency.md](docs/benchmarks/explore-sufficiency.md)
- [docs/benchmarks/explore-tail-render-cg38.md](docs/benchmarks/explore-tail-render-cg38.md)
- [docs/benchmarks/residual-context-occupancy.md](docs/benchmarks/residual-context-occupancy.md)
- [scripts/agent-eval/ab-new-vs-baseline.sh](scripts/agent-eval/ab-new-vs-baseline.sh)
- [scripts/agent-eval/bench-readme.sh](scripts/agent-eval/bench-readme.sh)
- [scripts/agent-eval/compare-arms.mjs](scripts/agent-eval/compare-arms.mjs)
- [scripts/agent-eval/no-cli-shim.sh](scripts/agent-eval/no-cli-shim.sh)
- [scripts/agent-eval/parse-bench-readme.mjs](scripts/agent-eval/parse-bench-readme.mjs)
- [scripts/agent-eval/parse-run.mjs](scripts/agent-eval/parse-run.mjs)
- [scripts/agent-eval/parse-session.mjs](scripts/agent-eval/parse-session.mjs)
- [scripts/agent-eval/run-all.sh](scripts/agent-eval/run-all.sh)

</details>



## Purpose and Scope

This page documents the agent evaluation harness located in `scripts/agent-eval/` and the benchmark documentation/reports in `docs/benchmarks/`. The harness is engineered to measure, compare, and benchmark retrieval quality, token usage, context occupancy, and explore efficiency for AI coding assistants (such as Claude Code) interacting with CodeGraph via the Model Context Protocol (MCP) [scripts/agent-eval/run-all.sh:1-5](), [docs/benchmarks/agent-eval-feedback-metrics.md:1-16](). It details execution scripts, A/B arm topologies, feedback metrics collection (`parse-run.mjs`), offload evaluation frameworks, judges, and empirical findings from the README and multi-turn corpus benchmarks.

Sources: `scripts/agent-eval/run-all.sh:1-5`, `docs/benchmarks/agent-eval-feedback-metrics.md:1-16`

---

## Harness Script Infrastructure

The evaluation infrastructure provides shell and Node.js automation to test CodeGraph under controlled environments. These scripts isolate variables, enforce strict MCP configs, pre-warm daemon instances, and record precise stream-json telemetry.

### Core Execution Scripts

- `scripts/agent-eval/run-all.sh`: Orchestrates With/Without A/B testing [scripts/agent-eval/run-all.sh:1-149](). It launches Claude Code with `--strict-mcp-config`, configuring the `codegraph` MCP server in the "with" arm and an empty MCP configuration in the "without" arm [scripts/agent-eval/run-all.sh:5-72](). It supports multi-turn sessions by splitting questions separated by `||` and resuming sessions using session IDs [scripts/agent-eval/run-all.sh:18-24, 82-120]().
- `scripts/agent-eval/ab-new-vs-baseline.sh`: Isolates retrieval and steering changes by running two different builds of CodeGraph (the current working tree `HEAD` vs a git `[baseline-ref]`) against identical task prompts [scripts/agent-eval/ab-new-vs-baseline.sh:1-59](). Both arms run with CodeGraph enabled, pre-warming persistent local daemons via `serve --mcp` to eliminate cold-start re-exec latencies [scripts/agent-eval/ab-new-vs-baseline.sh:12-32, 102-107]().
- `scripts/agent-eval/bench-readme.sh`: Automates multi-turn benchmark campaigns across the 7 README repositories (`vscode`, `excalidraw`, `django`, `tokio`, `okhttp`, `gin`, `alamofire`) [scripts/agent-eval/bench-readme.sh:1-48](), [scripts/agent-eval/parse-bench-readme.mjs:1-23]().

### Attribution and Isolation Controls

To prevent test contamination, the harness neutralizes ambient prompt hooks and CLI shell-outs:
- **Prompt Hook Neutralization**: Sets `CODEGRAPH_NO_PROMPT_HOOK=1` to prevent local user prompt hooks from injecting ambient context into the "without" arm or double-injecting into the "with" arm [scripts/agent-eval/run-all.sh:49-54]().
- **CLI Shim**: Invokes `cg_no_cli_setup` from `scripts/agent-eval/no-cli-shim.sh` to sanitize `PATH` and block absolute-path invocations of the `codegraph` binary via Bash tool calls [scripts/agent-eval/run-all.sh:55-62](). This guarantees that retrieval happens strictly through the designated MCP channel rather than untracked shell commands.

Title: "Natural Language Space to Code Entity Space: Harness Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserPromptTurns"] --> B["runAllScript[scripts/agent-eval/run-all.sh:1-150]"]
    C["TaskPrompt"] --> D["abNewVsBaselineScript[scripts/agent-eval/ab-new-vs-baseline.sh:1-162]"]
    end

    subgraph "CodeEntitySpace"
    B --> E["mcpCodegraphJson[scripts/agent-eval/run-all.sh:69-71]"]
    B --> F["mcpEmptyJson[scripts/agent-eval/run-all.sh:72-72]"]
    E --> G["codegraphServe[src/bin/codegraph.js]"]
    D --> H["prewarmDaemon[scripts/agent-eval/ab-new-vs-baseline.sh:102-107]"]
    end
```

Sources: `scripts/agent-eval/run-all.sh:1-150`, `scripts/agent-eval/ab-new-vs-baseline.sh:1-162`, `scripts/agent-eval/bench-readme.sh:1-49`, `scripts/agent-eval/no-cli-shim.sh:1-50`

---

## Transcript Parsers and Feedback Metrics Engine

The evaluation engine measures retrieval performance using three core feedback metrics derived from raw stream-json session logs: **Residual Context Occupancy (CG-7)**, **Explore Sufficiency (CG-8)**, and **Allocation Efficiency (CG-9)** [docs/benchmarks/agent-eval-feedback-metrics.md:1-14]().

### Transcript Parsing (`parse-run.mjs`)

The `scripts/agent-eval/parse-run.mjs` script processes raw JSONL log files [scripts/agent-eval/parse-run.mjs:1-115](). It handles multi-segment session concatenation [scripts/agent-eval/parse-run.mjs:6-10](), filters duplicate assistant events emitted across multiple content blocks by deduplicating `message.id` [scripts/agent-eval/parse-run.mjs:46-50](), and computes exact token counts from prompt deltas [scripts/agent-eval/parse-run.mjs:36-44]().

```
ctx_k = usage.input_tokens + cache_read_input_tokens + cache_creation_input_tokens
gap_k = ctx_k - ctx_{k-1}
```

This measured delta is split across assistant outputs and tool results proportional to their character lengths, accounting for dense source payloads (measured empirically at ~2.3 characters per token) [scripts/agent-eval/parse-run.mjs:36-45](). Additionally, `parse-session.mjs` handles interactive session logs located under `~/.claude/projects/` by stitching main transcripts and subagent transcripts using `parent_tool_use_id` and metadata JSON files [scripts/agent-eval/parse-session.mjs:1-130]().

Title: "Natural Language Space to Code Entity Space: Transcript Parsing and Analysis Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["RawJSONLLogs"] --> B["parseRunScript[scripts/agent-eval/parse-run.mjs:1-1402]"]
    C["InteractiveSessionLogs"] --> D["parseSessionScript[scripts/agent-eval/parse-session.mjs:1-131]"]
    end

    subgraph "CodeEntitySpace"
    B --> E["parseSession[scripts/agent-eval/parse-run.mjs:102-1402]"]
    E --> F["classifySufficiency[scripts/agent-eval/parse-run.mjs:1-1402]"]
    E --> G["computeAllocation[scripts/agent-eval/parse-run.mjs:1-1402]"]
    E --> H["occupancyStats[scripts/agent-eval/parse-run.mjs:1-1402]"]
    D --> E
    end
```

Sources: `scripts/agent-eval/parse-run.mjs:1-1402`, `scripts/agent-eval/parse-session.mjs:1-131`, `scripts/agent-eval/parse-bench-readme.mjs:1-239`

---

## The Three Explore Feedback Metrics

### 1. Residual Context Occupancy (CG-7)
Measures how many tokens of the context window a tool's responses still occupy once the task is completed [docs/benchmarks/residual-context-occupancy.md:1-10](). While single-question runs measure throughput, occupancy measures the *stock* of token consumption left in the context window, which penalizes subsequent turns in multi-turn sessions [docs/benchmarks/residual-context-occupancy.md:12-18](). The harness compares CodeGraph's residual footprint against file-access residuals (`Read` + `Grep` + `Glob` + `Bash`) in the comparison arm [docs/benchmarks/residual-context-occupancy.md:50-68]().

### 2. Explore Sufficiency (CG-8)
Evaluates whether a `codegraph_explore` response was sufficient by observing the agent's immediate next action [docs/benchmarks/explore-sufficiency.md:1-13](). Next actions are classified into discrete buckets:
- `explore again`: Insufficient; the response failed to answer [docs/benchmarks/explore-sufficiency.md:15-18]().
- `Read a file we returned`: Allocation error; correct file, but wrong byte selection [docs/benchmarks/explore-sufficiency.md:15-19]().
- `Read a file we did not return`: Recall error; the required file never surfaced [docs/benchmarks/explore-sufficiency.md:15-20]().
- `Grep/Glob`: Recall search proxy; agent is still hunting [docs/benchmarks/explore-sufficiency.md:15-21]().
- `moved on / answered`: Sufficient retrieval [docs/benchmarks/explore-sufficiency.md:15-22]().

### 3. Allocation Efficiency (CG-9)
Calculates the proportion of returned bytes that corresponded to files actually cited by the agent's final answer [docs/benchmarks/explore-allocation-efficiency.md:1-15]().

```
allocation efficiency = bytes returned for files the final answer cited / all bytes returned
```

Citations are tracked via explicit path mentions in code spans or symbol definitions matching header definitions in the returned file envelopes [docs/benchmarks/explore-allocation-efficiency.md:68-95]().

Sources: `docs/benchmarks/agent-eval-feedback-metrics.md:1-125`, `docs/benchmarks/residual-context-occupancy.md:1-143`, `docs/benchmarks/explore-sufficiency.md:1-181`, `docs/benchmarks/explore-allocation-efficiency.md:1-201`

---

## Offload Evaluations and Judges

The evaluation suite includes advanced matrix scripts and LLM-as-a-judge harnesses to validate offloaded workflows and prompt configurations [scripts/agent-eval/offload-eval-judge.mjs]().
- **Offload Matrix Harnesses**: Scripts like `offload-eval-matrix.sh`, `offload-eval-3arm.sh`, and `offload-eval-frontload-matrix.sh` test various prompt injection patterns and pre-indexing strategies across test corpuses.
- **Automated Judges**: `offload-eval-judge.mjs` evaluates assistant output correctness against ground-truth files (`offload-eval-ground-truth.json`), grading adherence, code correctness, and factual retrieval accuracy without human intervention.

Sources: `scripts/agent-eval/offload-eval-judge.mjs`

---

## Benchmark Reports and Campaign Findings

The repository maintains detailed benchmark reports and post-mortem analysis documents under `docs/benchmarks/`:

- **Explore Noise Epic (CG-24)**: Investigates a degraded index root cause ("Index drift") where incremental sync divergence inflated edge weights [docs/benchmarks/explore-noise-epic-cg24.md:1-35](). Documents shipped fixes including bounded cluster overshoots (CG-30), displacement guards (CG-31), generated file banner detection (CG-25), and convergence of incremental sync (CG-33/35) [docs/benchmarks/explore-noise-epic-cg24.md:40-52]().
- **Direct vs. Explore Agent A/B**: Evaluates whether answering questions directly via CodeGraph in the main session bloat context compared to spawning disposable Explore sub-agents [docs/benchmarks/answer-directly-vs-explore-agent.md:1-13](). Proves that CodeGraph maintains a scale-invariant main-session context (~47k–50k tokens) across repositories ranging from Excalidraw (643 files) to VS Code (~10.7k files) with zero file reads and ~28% fewer total tokens, invalidating older guidance that forced subagent delegation [docs/benchmarks/answer-directly-vs-explore-agent.md:38-92]().

Sources: `docs/benchmarks/explore-noise-epic-cg24.md:1-113`, `docs/benchmarks/answer-directly-vs-explore-agent.md:1-98`

---

# Page: Library API Reference

# Library API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [README.md](README.md)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/types.ts](src/types.ts)

</details>



This document provides an overview of the programmatic Node.js API for embedding CodeGraph into custom tools, editors, or automated agent pipelines [src/index.ts:1-6](). CodeGraph can be imported as a library to build, query, and analyze semantic knowledge graphs programmatically [src/index.ts:112-190]().

For detailed documentation on the primary facade class, see [CodeGraph Facade API](#8.1). For reference on the core type definitions, data contracts, and exported utility helpers, see [Types and Data Contracts](#8.2).

---

## Installation & Imports

CodeGraph is distributed as an npm package that provides high-level abstractions over the underlying SQLite database and Tree-sitter parsing engine [src/index.ts:1-6](). 

Install the package via npm:

```bash
npm install @colbymchenry/codegraph
```

### SDK Architecture

The programmatic entry point re-exports the core `CodeGraph` class alongside essential building blocks for embedded consumers who wish to drive the graph directly (such as opening raw database connections or running prepared queries) [src/index.ts:65-100]().

```typescript
import { CodeGraph, Node, Edge, IndexResult } from '@colbymchenry/codegraph';
```

Sources: [src/index.ts:1-6](), [src/index.ts:65-100]()

---

## Programmatic API Overview

The CodeGraph library API coordinates multiple internal subsystems—such as `ExtractionOrchestrator` for parsing source files, `ReferenceResolver` for cross-file symbol linking, `GraphTraverser` for relational analysis, and `ContextBuilder` for constructing AI task context [src/index.ts:112-190]().

### Diagram: Subsystem Facade Integration

Title: "Facade Subsystem Routing"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NaturalLanguageInput["TaskQueryString"]
    end

    subgraph "LibraryAPIFacade"
        CodeGraphClass["CodeGraphFacade[src/index.ts:112-190]()"]
    end

    subgraph "CoreEngineSubsystems"
        ExtractionOrchestratorClass["ExtractionOrchestrator[src/extraction/index.ts:1-42]()"]
        ReferenceResolverClass["ReferenceResolver[src/resolution/index.ts:1-55]()"]
        GraphTraverserClass["GraphTraverser[src/graph/index.ts]()"]
        ContextBuilderClass["ContextBuilder[src/context/index.ts]()"]
    end

    subgraph "DatabaseAndStorageLayer"
        QueryBuilderClass["QueryBuilder[src/db/queries.ts:1-10]()"]
        DatabaseConnectionClass["DatabaseConnection[src/db/index.ts]()"]
    end

    NaturalLanguageInput --> CodeGraphClass
    CodeGraphClass --> ExtractionOrchestratorClass
    CodeGraphClass --> ReferenceResolverClass
    CodeGraphClass --> GraphTraverserClass
    CodeGraphClass --> ContextBuilderClass
    ExtractionOrchestratorClass --> QueryBuilderClass
    ReferenceResolverClass --> QueryBuilderClass
    GraphTraverserClass --> QueryBuilderClass
    ContextBuilderClass --> QueryBuilderClass
    QueryBuilderClass --> DatabaseConnectionClass
```
Sources: [src/index.ts:112-190](), [src/extraction/index.ts:1-42](), [src/db/queries.ts:1-10]()

### Diagram: Task-to-Code Entity Resolution Flow

Title: "Query and Entity Resolution Pipeline"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserTask["UserPromptOrTask"]
    end

    subgraph "LibraryAPIFacade"
        APIQuery["CodeGraphQueryMethods"]
    end

    subgraph "CodeEntitySpace"
        SymbolLookup["lookupSymbolNodes"]
        GraphManager["GraphQueryManager"]
        SqliteStore["SqliteDatabaseStore"]
    end

    UserTask --> APIQuery
    APIQuery --> SymbolLookup
    SymbolLookup --> GraphManager
    GraphManager --> SqliteStore
```
Sources: [src/index.ts:112-190](), [src/db/queries.ts:1-10]()

---

## Sub-Topics and Child Reference

For detailed method signatures, parameter options, and concrete code implementations, refer to the following dedicated child pages:

- **[CodeGraph Facade API](#8.1)**: Covers `CodeGraph.init()`, `CodeGraph.open()`, `CodeGraph.openSync()`, `CodeGraph.recreate()`, indexing routines (`indexAll`, `indexFiles`, `sync`), search/query operations, graph traversals (`getCallers`, `getCallees`, `getImpactRadius`), and instance lifecycle/locking semantics [src/index.ts:112-190]().
- **[Types and Data Contracts](#8.2)**: Covers exported runtime structures including `Node`, `Edge`, `NodeKind`, `UnresolvedReference`, `ResolutionContext`, and helper utilities [src/index.ts:65-100]().

Sources: [src/index.ts:65-100](), [src/index.ts:112-190]()

---

## Error Handling

The library exports specialized error classes to distinguish between configuration, database, parsing, and query failures [src/index.ts:83-96]():

- `CodeGraphError`: Base class for all internal CodeGraph exceptions [src/index.ts:83]()
- `FileError`: Issues reading, validating, or accessing source files [src/index.ts:84]()
- `ParseError`: AST generation failures during Tree-sitter parsing [src/index.ts:85]()
- `DatabaseError`: SQLite constraint violations or query execution issues [src/index.ts:86]()
- `SearchError`: FTS5 query parsing or execution failures [src/index.ts:87]()

Sources: [src/index.ts:83-96]()

---

# Page: CodeGraph Facade API

# CodeGraph Facade API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-eval/corpus.json](.claude/skills/agent-eval/corpus.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [__tests__/daemon-candidates.ts](__tests__/daemon-candidates.ts)
- [__tests__/daemon-lock-refresh.test.ts](__tests__/daemon-lock-refresh.test.ts)
- [__tests__/fixtures/record-detached-spawns.cjs](__tests__/fixtures/record-detached-spawns.cjs)
- [__tests__/index-daemon-rebuild.test.ts](__tests__/index-daemon-rebuild.test.ts)
- [__tests__/mcp-projectpath-lifecycle.test.ts](__tests__/mcp-projectpath-lifecycle.test.ts)
- [__tests__/mcp-writer-lock.test.ts](__tests__/mcp-writer-lock.test.ts)
- [__tests__/name-matcher-memo-clears.test.ts](__tests__/name-matcher-memo-clears.test.ts)
- [__tests__/sync-memo-lifetime.test.ts](__tests__/sync-memo-lifetime.test.ts)
- [__tests__/sync-module-config-change.test.ts](__tests__/sync-module-config-change.test.ts)
- [__tests__/sync-rebuild-convergence.test.ts](__tests__/sync-rebuild-convergence.test.ts)
- [__tests__/worker-teardown.test.ts](__tests__/worker-teardown.test.ts)
- [src/bin/codegraph.ts](src/bin/codegraph.ts)
- [src/db/queries.ts](src/db/queries.ts)
- [src/engine.ts](src/engine.ts)
- [src/extraction/grammars.ts](src/extraction/grammars.ts)
- [src/extraction/index.ts](src/extraction/index.ts)
- [src/extraction/languages/index.ts](src/extraction/languages/index.ts)
- [src/index.ts](src/index.ts)
- [src/mcp/tools.ts](src/mcp/tools.ts)
- [src/resolution/frameworks/angular-router.ts](src/resolution/frameworks/angular-router.ts)
- [src/resolution/frameworks/cargo-workspace.ts](src/resolution/frameworks/cargo-workspace.ts)
- [src/resolution/frameworks/expo-modules.ts](src/resolution/frameworks/expo-modules.ts)
- [src/resolution/frameworks/rust.ts](src/resolution/frameworks/rust.ts)
- [src/types.ts](src/types.ts)

</details>



## Purpose and Scope
The CodeGraph Facade API provides the primary programmatic Node.js interface for embedding CodeGraph into external tools, SDKs, or custom extensions. Centered around the `CodeGraph` class [src/index.ts:157](), this API orchestrates project initialization, database lifecycle management, multithreaded code extraction, incremental synchronization, and semantic graph querying.

Sources: `[src/index.ts:157-196]()`

---

## 1. Lifecycle and Initialization Semantics

The `CodeGraph` class manages project state through strict static factory methods and instance lifecycle controls. Because CodeGraph instances interact with SQLite storage [src/db/index.ts:33]() and file locks [src/index.ts:52](), direct instantiation via the constructor is private. Consumers must initialize or open projects using asynchronous or synchronous factory functions.

### Initialization Methods

- `CodeGraph.init(projectRoot: string, options?: InitOptions): Promise<CodeGraph>`: Initializes a new CodeGraph project directory structure (e.g., `.codegraph/`), sets up the SQLite schema via `DatabaseConnection.initialize`, and optionally executes an initial full codebase index when `options.index` is set to `true` [src/index.ts:104-110]() and `[src/db/index.ts:33]()`.
- `CodeGraph.open(projectRoot: string, options?: OpenOptions): Promise<CodeGraph>`: Asynchronously opens an existing project. It acquires a file lock, verifies schema compatibility, and optionally triggers a `sync()` operation if `options.sync` is enabled [src/index.ts:115-121]().
- `CodeGraph.openSync(projectRoot: string, options?: OpenOptions): CodeGraph`: Synchronous variant of `open()`, used where async/await execution boundaries are impractical.
- `CodeGraph.recreate(projectRoot: string, options?: InitOptions): Promise<CodeGraph>`: Drops existing database files via `removeDatabaseFiles` [src/index.ts:33]() and re-runs initialization from scratch.

### Lifecycle and Locking Architecture

To prevent cross-process corruption between CLI commands, MCP daemon servers [src/mcp/tools.ts](), and background git hooks, CodeGraph relies on a dual-layer locking mechanism: an in-process `Mutex` for asynchronous re-entrancy protection and a filesystem-level `FileLock` targeting `codegraph.lock` inside the project's data directory [src/index.ts:52]().

Title: Initialization and File Locking Workflow
```mermaid
graph TD
    UserInit["User Initialization Request"] -->|"Calls static method"| CodeGraphInit["CodeGraph.init / open / openSync / recreate<br/>[src/index.ts:104-121]()"]
    CodeGraphInit -->|"Acquires file lock"| FileLockComp["FileLock / Mutex<br/>[src/utils.ts](), [src/index.ts:52]()"]
    CodeGraphInit -->|"Opens database connection"| DBConn["DatabaseConnection<br/>[src/db/index.ts:33]()"]
    DBConn -->|"Executes SQL schema"| SQLite["SQLite Storage (node:sqlite)<br/>[src/db/queries.ts:7]()"]
    SQLite -->|"Instantiates facade"| CodeGraphInst["CodeGraph Instance<br/>[src/index.ts:140-157]()"]

    subgraph "Natural Language Space"
      UserInit
    end

    subgraph "Code Entity Space"
      CodeGraphInit
      FileLockComp
      DBConn
      SQLite
      CodeGraphInst
    end
```

Sources: `[src/index.ts:52-121](), [src/db/index.ts:33]()`

---

## 2. Indexing and Synchronization Operations

CodeGraph provides distinct execution paths for bulk indexing and incremental file reconciliation, driven by `ExtractionOrchestrator` [src/extraction/index.ts:2()]() and background worker pools [src/extraction/parse-pool.ts:23]().

### Indexing Methods

- `indexAll(options?: IndexOptions): Promise<IndexResult>`: Performs a full codebase scan. It discovers all eligible source files, dispatches parsing tasks to the `ParseWorkerPool`, coordinates AST extraction, stores symbols via `StoreWriter`, and invokes reference resolution passes [src/extraction/index.ts:2]() and [src/extraction/parse-pool.ts:23](). Progress is surfaced via `options.onProgress` callback [src/index.ts:126-137]().
- `indexFiles(paths: string[], options?: IndexOptions): Promise<IndexResult>`: Restricts extraction and graph updates to a specific subset of relative file paths.
- `sync(options?: IndexOptions): Promise<SyncResult>`: Reconciles changes since the last index state. It scans modified, added, or deleted files using file stats and content hashes, updating the graph incrementally without rebuilding unaffected modules [src/extraction/index.ts:129-158]().

Title: Code Extraction and Indexing Pipeline
```mermaid
graph TD
    UserAction["Developer Index/Sync Request"] -->|"Invokes method"| CodeGraphMethods["CodeGraph.indexAll / indexFiles / sync<br/>[src/index.ts:126-137]()"]
    CodeGraphMethods -->|"Delegates execution"| Orch["ExtractionOrchestrator<br/>[src/extraction/index.ts:2]()"]
    Orch -->|"Dispatches work items"| WorkerPool["ParseWorkerPool<br/>[src/extraction/parse-pool.ts:23]()"]
    WorkerPool -->|"Parses source code"| Wasm["WASM Grammars<br/>[src/extraction/grammars.ts:12]()"]
    Wasm -->|"Sends AST extractions"| Writer["StoreWriter<br/>[src/extraction/store-writer.ts:24]()"]
    Writer -->|"Commits nodes & edges"| QueryBuilder["QueryBuilder<br/>[src/db/queries.ts:36]()"]

    subgraph "Natural Language Space"
      UserAction
    end

    subgraph "Code Entity Space"
      CodeGraphMethods
      Orch
      WorkerPool
      Wasm
      Writer
      QueryBuilder
    end
```

Sources: `[src/index.ts:126-137](), [src/extraction/index.ts:2-24](), [src/extraction/parse-pool.ts:23](), [src/extraction/store-writer.ts:24](), [src/db/queries.ts:36]()`

---

## 3. Querying and Traversal APIs

Once a graph is built and synchronized, the `CodeGraph` facade exposes methods to query symbols, traverse relationships, and assemble contextual packages for AI assistants.

- **Symbol and Text Search**: Leverages SQLite FTS5 indexes and identifier segmentation (`QueryBuilder`) to locate nodes, classes, functions, and variables matching specific lexical or structural patterns [src/db/queries.ts:36]() and [src/index.ts:36]().
- **Graph Traversal**: Utilizes `GraphTraverser` and `GraphQueryManager` to compute call graphs, callee trees, impact analysis, and dependency paths [src/index.ts:48]().
- **Context Construction**: Uses `ContextBuilder` to assemble task-specific token bundles required by agent MCP tools [src/index.ts:51]().

Sources: `[src/index.ts:36-51](), [src/db/queries.ts:36]()`

---

## 4. Lifecycle Cleanup and Disconnection

To release file descriptors, terminate background worker threads, and clear locks, instances should be closed cleanly when embedding tasks conclude.

- `.close()`: Flushes WAL checkpoints, releases the `FileLock`, terminates worker pools, and closes the underlying `DatabaseConnection`.

Sources: `[src/index.ts:33-54]()`

---

# Page: Types and Data Contracts

# Types and Data Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/override-overload-pairing.test.ts](__tests__/override-overload-pairing.test.ts)
- [__tests__/qualified-name-boundary.test.ts](__tests__/qualified-name-boundary.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/override-parameters.ts](src/resolution/override-parameters.ts)
- [src/resolution/type-parameters.ts](src/resolution/type-parameters.ts)
- [src/resolution/types.ts](src/resolution/types.ts)

</details>



## Purpose and Scope

This page provides a technical reference for CodeGraph's exported TypeScript types and core data contracts. It covers the fundamental data structures that govern the knowledge graph (`Node`, `Edge`), the reference resolution pipeline (`UnresolvedRef`, `ResolvedRef`, `ResolutionContext`), the framework extension interface (`FrameworkResolver`), extraction results, and critical runtime utility contracts such as path sanitization, security boundaries, and wire contracts.

Sources: [`src/types.ts:1-261`](), [`src/extraction/grammars.ts:1-54`](), [`src/utils.ts:39-66`]()

---

## Core Graph Entities: Nodes and Edges

CodeGraph models source code as a directed graph consisting of typed `Node` instances (representing code symbols like functions, classes, interfaces, files, and routes) and `Edge` instances (representing relationships like `calls`, `imports`, `extends`, and `navigates`).

### Symbol Kinds and Languages
- **`NodeKind`**: Defined in an iterable `NODE_KINDS` array (`file`, `module`, `class`, `struct`, `interface`, `trait`, `protocol`, `function`, `method`, `property`, `field`, `variable`, `constant`, `enum`, `enum_member`, `type_alias`, `namespace`, `parameter`, `import`, `export`, `route`, `component`, `union`). The array order is part of the native kernel's wire contract and must never be reordered [src/types.ts:22-46]().
- **`EdgeKind`**: Defined in `EDGE_KINDS` (`contains`, `calls`, `imports`, `exports`, `extends`, `implements`, `references`, `type_of`, `returns`, `instantiates`, `overrides`, `decorates`, `navigates`) [src/types.ts:64-78]().
- **`Language`**: Enumerates supported languages in `LANGUAGES`, matched via `EXTENSION_MAP` in `src/extraction/grammars.ts` [src/types.ts:86-130](), [src/extraction/grammars.ts:59-174]().

### Diagram: Extraction to Graph Entities
```mermaid
graph TD
  CodeExtraction["scanDirectory()"] -->|Extracts AST| TreeSitterExtractor["TreeSitterExtractor"]
  TreeSitterExtractor -->|Emits Node| NodeStruct["Node (id, kind, qualifiedName)"]
  TreeSitterExtractor -->|Emits Edge| EdgeStruct["Edge (source, target, kind)"]
  NodeStruct -->|Stored in SQLite| SqliteStore["DatabaseConnection"]
  EdgeStruct -->|Stored in SQLite| SqliteStore

  classDef default stroke:#000,fill:#fff;
```
Sources: [`src/types.ts:22-78`](), [`src/extraction/grammars.ts:59-174]()

---

## Reference Resolution Contracts

The resolution engine transforms raw syntactic references into validated graph edges using project context (`UnresolvedRef` to `ResolvedRef`).

### Node and Edge Interfaces
- **`Node`**: Defines core symbol properties including `id`, `kind`, `name`, `qualifiedName`, `filePath`, `language`, line/column offsets, and metadata like `returnType` [src/types.ts:140-209]().
- **`Edge`**: Defines relationship properties including `source`, `target`, `kind`, `metadata`, and `provenance` (`tree-sitter` | `scip` | `heuristic`) [src/types.ts:214-235]().
- **`UnresolvedRef`**: Represents an extraction-time reference holding `fromNodeId`, `referenceName`, `referenceKind`, line, column, `filePath`, and `language` [src/resolution/types.ts:12-35]().
- **`ResolvedRef`**: Contains the target node ID, confidence score (0–1), resolution strategy (`resolvedBy`), and optional `alsoTargets` for multi-target syntactic constructs [src/resolution/types.ts:40-73]().

### Diagram: Reference Resolution Pipeline
```mermaid
graph TD
  UnresolvedRef["UnresolvedRef (extraction-time)"] -->|Resolution Engine| ResolutionContext["ResolutionContext"]
  ResolutionContext -->|Matches Nodes| ResolvedRef["ResolvedRef (confidence, resolvedBy)"]
  ResolvedRef -->|Creates| EdgeInstance["Edge (kind: calls/extends)"]

  classDef default stroke:#000,fill:#fff;
```
Sources: [`src/types.ts:140-235`](), [`src/resolution/types.ts:12-73`]()

---

## ResolutionContext and Trail Resolution

`ResolutionContext` provides framework resolvers and matching algorithms with bounded, read-only access to the graph database and file system. Similarly, UI trail resolution (`resolveHop`) re-validates saved hops against the active index [src/ui-server/api/trails.ts:145-191]().

### Key Resolution and Trail Types
- `resolveHop(cg: CodeGraph, hop: StoredHop): WireTrailHop` verifies saved trail elements against current index symbols (`ok`, `moved`, `ambiguous`, `missing`) [src/ui-server/api/trails.ts:69-87](), [src/ui-server/api/trails.ts:145-191]().
- `StoredHop` stores traversal hops using `qualifiedName`, `kind`, and `file` as identity rather than volatile line-based IDs [src/ui-server/api/trail-store.ts:70-80]().
- `ResolutionContext` provides APIs like `getNodesInFile`, `getNodesByName`, `getNodesByQualifiedName`, `fileExists`, and `readFile` [src/resolution/types.ts:95-160]().

Sources: [`src/resolution/types.ts:95-160`](), [`src/ui-server/api/trails.ts:69-191](), [`src/ui-server/api/trail-store.ts:70-80`]()

---

## Framework Resolver Interface

Framework resolvers plug into the resolution pipeline to handle framework-specific conventions (e.g., React Router, Next.js, Angular, Spring). Resolvers implement detection, reference claiming, and custom edge synthesis.

Sources: [`src/extraction/languages/index.ts:40-72`]()

---

## Extraction Results and Security Utilities

CodeGraph enforces strict security boundaries around file parsing and data contracts to prevent path traversal and accidental secret leakage.

### Path Validation and Sandboxing
The `validatePathWithinRoot` utility ensures that file operations remain contained within the project directory, supporting both lexical checks and symlink-aware verification [src/utils.ts:129-162]().

```typescript
export function validatePathWithinRoot(
  projectRoot: string,
  filePath: string,
  options?: { allowSymlinkEscape?: boolean }
): string | null
```

### Config Leaf Nodes
To prevent credentials or sensitive configuration values from polluting AI agent context windows, CodeGraph identifies config leaf nodes (`kind: 'constant'` in `yaml` or `properties`) and restricts value inspection [src/utils.ts:53-66]().

```typescript
export function isConfigLeafNode(node: { kind: string; language?: string }): boolean {
  return node.kind === 'constant' && !!node.language && CONFIG_LEAF_LANGUAGES.has(node.language);
}
```

Sources: [`src/utils.ts:53-66`](), [`src/utils.ts:129-162`]()

---

# Page: Graph Viewer UI

# Graph Viewer UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-ui-command.test.ts](__tests__/cli-ui-command.test.ts)
- [__tests__/ui-server.test.ts](__tests__/ui-server.test.ts)
- [docs/viewer-launch-changelog.md](docs/viewer-launch-changelog.md)
- [site/src/content/docs/guides/viewer.md](site/src/content/docs/guides/viewer.md)
- [src/ui-server/api/index.ts](src/ui-server/api/index.ts)
- [src/ui-server/api/respond.ts](src/ui-server/api/respond.ts)
- [src/ui-server/assets.ts](src/ui-server/assets.ts)
- [src/ui-server/constants.ts](src/ui-server/constants.ts)
- [src/ui-server/index.ts](src/ui-server/index.ts)
- [src/ui-server/open-browser.ts](src/ui-server/open-browser.ts)
- [src/ui-server/security.ts](src/ui-server/security.ts)
- [src/ui-server/static.ts](src/ui-server/static.ts)
- [ui/README.md](ui/README.md)
- [ui/src/App.svelte](ui/src/App.svelte)
- [ui/src/components/map/MapSidePanel.svelte](ui/src/components/map/MapSidePanel.svelte)
- [ui/src/lib/api.ts](ui/src/lib/api.ts)
- [ui/src/lib/navigation.ts](ui/src/lib/navigation.ts)
- [ui/src/lib/router.svelte.ts](ui/src/lib/router.svelte.ts)
- [ui/src/views/FlowView.svelte](ui/src/views/FlowView.svelte)
- [ui/src/views/MapView.svelte](ui/src/views/MapView.svelte)

</details>



The Graph Viewer UI provides a local-first web interface for exploring the CodeGraph knowledge graph (`codegraph ui`). It bridges the gap between raw codebase storage and human comprehension by rendering symbol relationships, call stacks, architectural maps, and dependency flows directly in the browser `[site/src/content/docs/guides/viewer.md:1-15]()`, `[ui/README.md:1-11]()`. 

The architecture consists of two primary subsystems: an isolated loopback HTTP server (`src/ui-server/`) and a Svelte 5 frontend component architecture (`ui/`) `[ui/README.md:1-10]()`, `[src/ui-server/index.ts:1-15]()`.

Title: System Architecture and Data Flow
```mermaid
graph TD
  User["User / Natural Language Intent"] -->|Runs CLI| CLI["codegraph ui cli"]
  CLI -->|Spawns Loopback Server| Server["startUiServer() in src/ui-server/index.ts"]
  Server -->|Serves Static Assets| Frontend["Svelte 5 App in ui/App.svelte"]
  Frontend -->|JSON Client API calls| API["GraphApi in src/ui-server/api/index.ts"]
  API -->|Queries Session| Session["GraphSession in src/ui-server/api/session.ts"]
  Session -->|Reads SQLite DB| DB["Knowledge Graph Database"]
```
Sources: `[src/ui-server/index.ts:1-190]()`, `[ui/README.md:1-17]()`, `[src/ui-server/api/index.ts:1-43]()`, `[ui/App.svelte:1-38]()`.

---

## 9.1 UI Server and API Endpoints

The HTTP server (`src/ui-server/`) acts as the loopback security boundary for the viewer `[__tests__/ui-server.test.ts:1-14]()`. It ensures safe asset delivery, strict request validation (`Host` header checks, origin validation, and path traversal guards), and provides a comprehensive JSON API (`src/ui-server/api/index.ts`) that serializes graph metrics, symbol details, file outlines, routing maps, and data flows `[src/ui-server/index.ts:1-147]()`, `[src/ui-server/api/index.ts:1-33]()`.

Title: Security Seam and API Dispatch
```mermaid
graph TD
  Request["Incoming HTTP Request /api/..."] -->|Validates Loopback Host| Security["isAllowedHost() in src/ui-server/security.ts"]
  Security -->|Checks Method & Token| WriteCheck["isWriteRequest() in src/ui-server/security.ts"]
  WriteCheck -->|Dispatches to Handler| Handler["UiApiHandler in src/ui-server/api/index.ts"]
  Handler -->|Resolves Path Safely| Chokepoint["resolveProjectFile() in src/ui-server/security.ts"]
```
Sources: `[src/ui-server/index.ts:1-190]()`, `[src/ui-server/security.ts:1-104]()`, `[src/ui-server/api/index.ts:1-43]()`.

For full technical specifications regarding the server loopback gating, asset routing, and all thirteen JSON API endpoints (`/api/map`, `/api/flow`, `/api/steps`, `/api/screens`, `/api/node`, `/api/file`, `/api/routes`, `/api/effects`, `/api/entrypoints`, `/api/deadcode`, `/api/trails`, `/api/program`, `/api/when`), see [UI Server and API Endpoints](#9.1).

---

## 9.2 Svelte Frontend Views and Components

The frontend (`ui/`) is built with Svelte 5 and Vite `[ui/README.md:1-10]()`. It functions as both a standalone browser reader (`dist/viewer/`) and a reusable component package (`@colbymchenry/codegraph-ui`) embeddable in hosting applications `[ui/README.md:1-12]()`. Routing is managed via the window hash (`ui/src/lib/router.svelte.ts`) to avoid history-API fallback requirements on the static file server `[ui/src/lib/router.svelte.ts:1-7]()`. Data is fetched strictly through an adapter pattern (`ui/src/lib/adapter.ts`, exposed via `ui/src/lib/api.ts`) `[ui/src/lib/api.ts:1-14]()`.

Title: Frontend Routing and Data Adapter Flow
```mermaid
graph TD
  Hash["Window Hash Router #/map, #/flow, #/s/id"] --> App["App.svelte Root Component"]
  App --> TopBar["TopBar.svelte / TrailBar.svelte"]
  App --> Views["Views: MapView.svelte, FlowView.svelte, SymbolView.svelte"]
  Views --> ApiAdapter["api.ts & adapter.ts GraphAdapter"]
  ApiAdapter -->|HTTP Fetch| ServerAPI["UI Server API Endpoints"]
```
Sources: `[ui/README.md:1-11]()`, `[ui/App.svelte:1-33]()`, `[ui/src/lib/api.ts:1-15]()`, `[ui/src/lib/router.svelte.ts:1-34]()`.

For details on the application shell, layout views (`MapView`, `FlowView`, `SymbolView`, `FileView`), keyboard shortcuts, and the component library, see [Svelte Frontend Views and Components](#9.2).

---

## 9.3 Steps and Screens Visualization Model

The visualization models (`buildMapLayout`, `buildFlowLayout`, `buildHierarchyModel`) transform raw graph query payloads into spatial structures suitable for rendering engines like Svelte Flow `[ui/src/views/MapView.svelte:110-112]()`, `[ui/src/views/FlowView.svelte:106-107]()`. They handle layer balancing, tier synthesis, branch guard calculations, and truncation logic to ensure that complex call flows or module hierarchies remain readable on standard display sizes `[ui/src/views/MapView.svelte:49-58]`, `[ui/src/views/FlowView.svelte:51-59]()`.

Title: Visualization Pipeline and Layout Synthesis
```mermaid
graph TD
  WirePayload["Wire Payload e.g. WireMapPayload, WireFlowPayload"] --> ModelBuilder["Model Builder buildMapLayout / buildFlowLayout"]
  ModelBuilder --> LayoutComputation["Compute Coordinates, Edges, Visibility, Dimming"]
  LayoutComputation --> Renderer["Svelte Flow / Custom Node Components"]
```
Sources: `[ui/src/views/MapView.svelte:97-112]()`, `[ui/src/views/FlowView.svelte:86-108]()`, `[site/src/content/docs/guides/viewer.md:31-39]()`.

For deep dives into the design specs behind Steps, Screens, and Program models, tier synthesis algorithms, and navigation edges, see [Steps and Screens Visualization Model](#9.3).

---

# Page: UI Server and API Endpoints

# UI Server and ID Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/child-process-windows-hide.test.ts](__tests__/child-process-windows-hide.test.ts)
- [__tests__/cli-ui-command.test.ts](__tests__/cli-ui-command.test.ts)
- [__tests__/nextjs-proxy.test.ts](__tests__/nextjs-proxy.test.ts)
- [__tests__/nextjs.test.ts](__tests__/nextjs.test.ts)
- [__tests__/ui-map-api.test.ts](__tests__/ui-map-api.test.ts)
- [__tests__/ui-map-model.test.ts](__tests__/ui-map-model.test.ts)
- [__tests__/ui-repeated-keys.test.ts](__tests__/ui-repeated-keys.test.ts)
- [__tests__/ui-server-api.test.ts](__tests__/ui-server-api.test.ts)
- [__tests__/ui-server.test.ts](__tests__/ui-server.test.ts)
- [__tests__/ui-trails.test.ts](__tests__/ui-trails.test.ts)
- [docs/viewer-launch-changelog.md](docs/viewer-launch-changelog.md)
- [src/resolution/frameworks/next-proxy.ts](src/resolution/frameworks/next-proxy.ts)
- [src/resolution/next-router-synthesizer.ts](src/resolution/next-router-synthesizer.ts)
- [src/ui-server/api/map.ts](src/ui-server/api/map.ts)
- [src/ui-server/api/node.ts](src/ui-server/api/node.ts)
- [src/ui-server/api/respond.ts](src/ui-server/api/respond.ts)
- [src/ui-server/api/route-roots.ts](src/ui-server/api/route-roots.ts)
- [src/ui-server/api/routes.ts](src/ui-server/api/routes.ts)
- [src/ui-server/api/screens.ts](src/ui-server/api/screens.ts)
- [src/ui-server/api/search.ts](src/ui-server/api/search.ts)
- [src/ui-server/api/source.ts](src/ui-server/api/source.ts)
- [src/ui-server/api/stats.ts](src/ui-server/api/stats.ts)
- [src/ui-server/api/trail-store.ts](src/ui-server/api/trail-store.ts)
- [src/ui-server/api/trails.ts](src/ui-server/api/trails.ts)
- [src/ui-server/api/wire.ts](src/ui-server/api/wire.ts)
- [src/ui-server/assets.ts](src/ui-server/assets.ts)
- [src/ui-server/constants.ts](src/ui-server/constants.ts)
- [src/ui-server/index.ts](src/ui-server/index.ts)
- [src/ui-server/open-browser.ts](src/ui-server/open-browser.ts)
- [src/ui-server/security.ts](src/ui-server/security.ts)
- [src/ui-server/static.ts](src/ui-server/static.ts)
- [ui/src/components/map/ModuleNode.svelte](ui/src/components/map/ModuleNode.svelte)
- [ui/src/lib/entry-model.ts](ui/src/lib/entry-model.ts)
- [ui/src/lib/map-model.ts](ui/src/lib/map-model.ts)

</details>



## Purpose and Scope
This page documents the internal architecture and implementation of the CodeGraph UI server and its read-only JSON API (`codegraph ui`). The UI server is a lightweight, dependency-free HTTP server built on Node.js core modules (`node:http`, `node:fs`, `node:path`) designed to run exclusively on the local loopback interface (`127.0.0.1`). It delivers the compiled Svelte frontend assets (`dist/viewer/`) and exposes a structured JSON API mounted under `/api/` to query the indexed knowledge graph, modules, routes, entrypoints, and call flows.

Sources: `[src/ui-server/index.ts:1-64]`, `[__tests__/ui-server.test.ts:1-35]`

---

## HTTP Server Core and Initialization
The HTTP server initializes via `startUiServer` in `[src/ui-server/index.ts:169-190]`. It establishes a loopback-bound server instance using `http.createServer`, managing port fallback logic if the default or requested port is occupied, and enforces strict security headers on all responses.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_User["User Action codegraph ui"]
        NL_Intent["Request Browser Graph Visualization"]
    end

    subgraph "Code Entity Space"
        StartServer["startUiServer() in src/ui-server/index.ts"]
        CreateHttp["http.createServer() in src/ui-server/index.ts"]
        HandleReq["handleRequest() in src/ui-server/index.ts"]
    end

    NL_User --> NL_Intent
    NL_Intent --> StartServer
    StartServer --> CreateHttp
    CreateHttp --> HandleReq
```
Sources: `[src/ui-server/index.ts:169-190]`, `[src/ui-server/constants.ts:1-36]`

---

## Security Layer: Localhost Gating and Path Traversal Protection
Because the UI server exposes source code and knowledge graph metadata, its security posture relies on zero trust toward remote or cross-site contexts. Handled primarily within `[src/ui-server/security.ts]`, the server enforces:

1. **Loopback Gating**: Rejects any request where the `Host` header does not resolve to `127.0.0.1` or `localhost` on the active port, mitigating DNS rebinding attacks (`[__tests__/ui-server.test.ts:1-13]`, `[src/ui-server/security.ts:1-50]`).
2. **Path Traversal Shielding**: `resolveProjectFile` and `resolveStaticAsset` use realpath comparisons (`validatePathWithinRoot`) to guarantee that requested files cannot escape `projectRoot` or `viewerDir`. Any traversal sequence (`/../../secret.txt`) throws a `PathRefusalError` resulting in a `403 Forbidden` response (`[__tests__/ui-server.test.ts:120-175]`).
3. **Write Method Restrictions**: Read-only mode is strictly enforced. Only `/api/trails` accepts `POST` or `DELETE` methods for saving or removing user-defined trails (`[src/ui-server/index.ts:9-13]`).
4. **Security Headers**: Every response injects restrictive CSP (`default-src 'none'`), disables MIME-sniffing (`X-Content-Type-Options: nosniff`), and denies framing (`X-Frame-Options: DENY`) (`[src/ui-server/index.ts:146-161]`).

Sources: `[src/ui-server/security.ts:1-80]`, `[src/ui-server/index.ts:1-17]`, `[__tests__/ui-server.test.ts:1-175]`

---

## Static Asset Serving and Caching
Static files from `viewerDir` are served via `[src/ui-server/static.ts]`. Hashed asset filenames (e.g., Vite build outputs like `/assets/index-abc123.js`) receive immutable, long-term caching headers (`public, max-age=31536000, immutable`), whereas entry points like `index.html` are served with `no-store` to ensure prompt delivery of UI updates (`[__tests__/ui-server.test.ts:160-165]`). 

For client-side hash routing, missing paths (such as deep links like `/s/some-symbol-id`) fall back transparently to serving `index.html`, while missing static assets correctly return `404 Not Found` (`[__tests__/ui-server.test.ts:167-175]`).

Sources: `[src/ui-server/static.ts:1-100]`, `[__tests__/ui-server.test.ts:135-175]`

---

## The JSON API Seam and Response Formatting
The JSON API is attached to the server via the `UiApiHandler` interface (`[src/ui-server/index.ts:68-96]`). API modules utilize helper functions in `[src/ui-server/api/respond.ts]` to serialize payloads, parse integer/string parameters safely, and issue standard errors (`ApiError`, `badRequest`, `notFound`) formatted as application/json payloads.

Sources: `[src/ui-server/index.ts:68-96]`, `[src/ui-server/api/respond.ts:1-60]`

---

## Comprehensive API Endpoints Reference

### 1. Repository Map (`GET /api/map`)
The repository map endpoint aggregates files and directories into module boxes and computes inter-module dependencies without running heavy client-side physics simulations.
* **Implementation**: `[src/ui-server/api/map.ts:1-157]`
* **Data Flow**: Maps each indexed file to path segments based on `depth` (default `1`, max `4`). Loose root files are grouped into a `(root files)` bucket unless they are recognized as façade stems. Link weights count all confident cross-module edges, while layout layering relies on declared edges.

Sources: `[src/ui-server/api/map.ts:1-157]`, `[__tests__/ui-map-api.test.ts:1-233]`

### 2. Flow, Steps, and Screens (`GET /api/flow`, `GET /api/steps`, `GET /api/screens`)
These endpoints provide traversal views of execution paths, downstream call cascades, and UI navigation models.
* **Implementation**: `[src/ui-server/api/screens.ts:1-126]`, `[src/ui-server/api/flow.ts]`
* **Data Flow**: `screens` walks backward from `navigates` edges through component boundaries to determine app route transitions and branch conditions (`when`).

Sources: `[src/ui-server/api/screens.ts:1-126]`, `[__tests__/ui-server-api.test.ts:1-100]`

### 3. Program, Node, and File Source (`GET /api/program`, `GET /api/node`, `GET /api/file`, `GET /api/source`)
* **Source (`[src/ui-server/api/source.ts:1-125]`)**: Serves verbatim source or checks disk drift against `files.content_hash` unless `ondrift=current` is specified. All reads are guarded by `resolveProjectFile`.
* **Program**: Translates graph records into statement-level blocks and control flow structures.

Sources: `[src/ui-server/api/source.ts:1-125]`, `[src/ui-server/api/node.ts]`

### 4. Routes, Effects, Entrypoints, and Dead Code (`GET /api/routes`, `GET /api/effects`, `GET /api/entrypoints`, `GET /api/deadcode`)
* **Routes (`[src/ui-server/api/routes.ts:1-168]`)**: Parses the routing manifest, folding duplicate bindings and inline handlers onto unified route nodes while filtering out test files.
* **Effects & Entrypoints**: Identifies database/network/auth side effects and executable root scopes.

Sources: `[src/ui-server/api/routes.ts:1-168]`, `[src/ui-server/api/effects.ts:1-106]`

### 5. Trails and When (`GET/POST/DELETE /api/trails`, `GET /api/when`)
* **Trails (`[src/ui-server/api/trails.ts]`, `[src/ui-server/api/trail-store.ts]`)**: Persists and removes reader-defined named trails as JSON under `.codegraph/ui/trails/`.
* **When (`[src/ui-server/api/when.ts]`)**: Evaluates branch guards and conditional execution labels for call sites.

Sources: `[src/ui-server/api/trails.ts]`, `[src/ui-server/api/trail-store.ts]`

---

## Architectural Data Flow and Natural Language Mapping

The following diagram illustrates how incoming HTTP requests bridge natural language query paths to concrete code entities and database objects inside the UI server architecture:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Req["HTTP GET /api/routes or /api/map"]
        NL_Query["URL Search Parameters q=foo&limit=200"]
    end

    subgraph "HTTPServerBoundary"
        Server["src/ui-server/index.ts"]
        Security["src/ui-server/security.ts"]
    end

    subgraph "CodeEntitySpace"
        ApiRouter["src/ui-server/api/routes.ts buildRoutes()"]
        MapAgg["src/ui-server/api/map.ts moduleIdFor()"]
        ProgFold["src/ui-server/api/program.ts buildProgram()"]
        Store["CodeGraph SQLite QueryBuilder"]
    end

    NL_Req --> Server
    NL_Query --> Server
    Server --> Security
    Security -->|"Validated Request"| ApiRouter
    Security -->|"Validated Request"| MapAgg
    Security -->|"Validated Request"| ProgFold
    
    ApiRouter -->|"cg.getRoutingManifest()"| Store
    MapAgg -->|"cg.getNodesByIds()"| Store
    ProgFold -->|"BranchGuard records"| Store
```
Sources: `[src/ui-server/index.ts:1-190]`, `[src/ui-server/security.ts:1-80]`, `[src/ui-server/api/routes.ts:139-168]`

---

## Request Verification and Endpoint Dispatch Lifecycle

```mermaid
graph TD
    subgraph "ClientRequest"
        Client["Browser or API Client"]
    end

    subgraph "ServerVerification"
        Receive["http.createServer Callback in src/ui-server/index.ts"]
        CheckHost["isAllowedHost() in src/ui-server/security.ts"]
        CheckPath["isSafeRequestPath() in src/ui-server/security.ts"]
    end

    subgraph "DispatchHandler"
        StaticServe["Static Asset /index.html in src/ui-server/static.ts"]
        ApiEndpoint["JSON API Endpoint Router in src/ui-server/api/"]
    end

    subgraph "DatabaseStorage"
        SQLite["CodeGraph SQLite Database"]
    end

    Client -->|"HTTP Request"| Receive
    Receive --> CheckHost
    CheckHost -->|"Invalid Host / Origin"| Reject403["403 Forbidden / Refusal"]
    CheckHost -->|"Valid Localhost"| CheckPath
    CheckPath -->|"Traversal Detected"| Reject403
    CheckPath -->|"Safe Path"| StaticServe
    CheckPath -->|"Path starts with /api/"| ApiEndpoint
    ApiEndpoint -->|"Query Knowledge Graph"| SQLite
```
Sources: `[src/ui-server/index.ts:180-190]`, `[src/ui-server/security.ts:1-60]`, `[src/ui-server/static.ts:1-50]`

---

# Page: Svelte Frontend Views and Components

# Svelte Frontend Views and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [__tests__/git-index-currency.test.ts](__tests__/git-index-currency.test.ts)
- [__tests__/global-setup-home-sandbox.ts](__tests__/global-setup-home-sandbox.ts)
- [__tests__/test-home-sandbox.test.ts](__tests__/test-home-sandbox.test.ts)
- [__tests__/vitest-worker-flags.test.ts](__tests__/vitest-worker-flags.test.ts)
- [docs/README.md](docs/README.md)
- [site/src/content/docs/guides/viewer.md](site/src/content/docs/guides/viewer.md)
- [src/ui-server/api/index.ts](src/ui-server/api/index.ts)
- [ui/README.md](ui/README.md)
- [ui/package.json](ui/package.json)
- [ui/src/App.svelte](ui/src/App.svelte)
- [ui/src/components/map/MapSidePanel.svelte](ui/src/components/map/MapSidePanel.svelte)
- [ui/src/components/screens/ScreenEdge.svelte](ui/src/components/screens/ScreenEdge.svelte)
- [ui/src/components/screens/ScreenNode.svelte](ui/src/components/screens/ScreenNode.svelte)
- [ui/src/components/steps/StepNode.svelte](ui/src/components/steps/StepNode.svelte)
- [ui/src/lib/api.ts](ui/src/lib/api.ts)
- [ui/src/lib/navigation.ts](ui/src/lib/navigation.ts)
- [ui/src/lib/router.svelte.ts](ui/src/lib/router.svelte.ts)
- [ui/src/views/FlowView.svelte](ui/src/views/FlowView.svelte)
- [ui/src/views/MapView.svelte](ui/src/views/MapView.svelte)

</details>



## Purpose and Scope

This document details the architecture, routing, app shell, core views, and component library of the `ui/` Svelte 5 application (`[ui/README.md:1-21]()`). CodeGraph's frontend operates in a dual build configuration: as a standalone browser reader packaged into static assets under `../dist/viewer` for CLI loopback delivery (`codegraph ui`), and as a component library (`@colbymchenry/codegraph-ui`) consumable by external hosts like CodeGraph Pro (`[ui/README.md:1-11]()`). Communication with underlying data layers is entirely mediated by the `GraphAdapter` abstraction layer, decoupling UI components from network transport or direct SQLite access (`[ui/src/lib/api.ts:1-14]`, `[ui/README.md:78-111]()`).

Sources: `[ui/README.md:1-21]`, `[ui/src/lib/api.ts:1-32]`, `[src/ui-server/api/index.ts:1-43]`

---

## App Shell and Hash Routing

The application entry point is managed by `[ui/src/App.svelte:1-45]()`, which coordinates root-level effects including project statistics initialization, the real-time SSE live update channel (`live.start()`), keyboard shortcut listeners, and route matching (`[ui/src/App.svelte:34-153]()`).

Routing is implemented via a hash-based router (`[ui/src/lib/router.svelte.ts:1-31]()`). Because navigation relies exclusively on the window location hash (e.g., `#/s/<id>`, `#/file/<path>`, `#/map`), the static file server requires no history-API fallback (`[ui/src/lib/router.svelte.ts:1-7]()`). The `parseHash` function parses parameters (`hl`, `t`, `root`, `depth`, `tests`) and maps URL segments to a strongly-typed `Route` discriminated union (`[ui/src/lib/router.svelte.ts:60-175]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Action / URL Hash"]
        A["Hash Change window.location.hash"] -->|Parsed by| B["parseHash in router.svelte.ts"]
    end

    subgraph CodeEntitySpace["CodeGraph Router & Shell"]
        B -->|Produces| C["Route Object router.route"]
        C -->|Evaluated in| D["App.svelte View Switcher"]
        D -->|Renders| E["SymbolView.svelte"]
        D -->|Renders| F["MapView.svelte"]
        D -->|Renders| G["FlowView.svelte"]
        D -->|Renders| H["ScreensView.svelte"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef space fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace space;
```
*Diagram 1: Hash routing data flow bridging URL interactions to Svelte views.*

Sources: `[ui/src/App.svelte:1-153]`, `[ui/src/lib/router.svelte.ts:1-175]`

---

## TopBar, TrailBar, and Navigation

The global navigation shell consists of `[ui/src/components/TopBar.svelte:1-89]()` and `[ui/src/components/TrailBar.svelte]()`. 

`TopBar` renders the brand logotype, tab navigation switches (`Screens`, `Steps`, `Entry points`, `Map`, `Symbol`, `Flow`, `Dead code`), the global `SearchPalette` trigger, and project live status indicators (`[ui/src/components/TopBar.svelte:65-89]()`). The `liveNote` computed property observes connectivity state (`live.degraded`, `live.stopped`) to inform users if real-time synchronization has dropped (`[ui/src/components/TopBar.svelte:47-62]()`).

Keyboard shortcuts are globally captured on `window` via `[ui/src/App.svelte:109-153]()`, enabling quick-key navigation (`/` or `Cmd+K` for search, `m` for map, `f` for flow, `e` for entry points, `s` for screens, `d` for dead code, and `[` or `Backspace` for history steps).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Global UI Controls"]
        A["Keyboard Shortcut /s key"] -->|Captured by| B["onkeydown in App.svelte"]
        C["Search Bar Input / Cmd+K"] -->|Invokes| D["focusSearch in TopBar.svelte"]
    end

    subgraph CodeEntitySpace["Navigation Engine"]
        B -->|Invokes| E["navigate function in navigation.ts"]
        E -->|Updates| F["window.location.hash"]
        D -->|Delegates to| G["SearchPalette.svelte component"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef space fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classNaturalLanguageSpace,CodeEntitySpace space;
```
*Diagram 2: Global UI event handling bridging user keystrokes to navigation actions.*

Sources: `[ui/src/App.svelte:109-153]`, `[ui/src/components/TopBar.svelte:1-89]`

---

## Core Views and Visualization Models

### MapView and Module Architecture
`[ui/src/views/MapView.svelte:1-460]()` renders the repository at a module granularity using Svelte Flow (`@xyflow/svelte`). It consumes payloads from `fetchMap` (`[ui/src/lib/api.ts:183-188]()`) and computes layouts via `buildMapLayout` (`[ui/src/lib/map-model.ts]()`). The accompanying `MapSidePanel` (`[ui/src/components/map/MapSidePanel.svelte:1-185]()`) details repository grouping depth, test module toggles, and dependency/dependent lists for selected nodes (`[ui/src/components/map/MapSidePanel.svelte:71-95]()`).

### FlowView and Path Exploration
`[ui/src/views/FlowView.svelte:1-462]()` illustrates how one symbol reaches another as an ordered sequence of step cards (`FlowCard.svelte`, `FlowLink.svelte`, `FlowEndCap.svelte`). Rather than computing paths on the client, data is fetched via `fetchFlow` (`[ui/src/lib/api.ts:197-200]()`) reflecting the path resolution logic used by MCP tools like `codegraph_explore` (`[ui/src/views/FlowView.svelte:5-14]()`).

### Steps and Screens Views
The Screens view (`[ui/src/views/ScreensView.svelte]()`, rendered via `ScreenNode.svelte` in `[ui/src/components/screens/ScreenNode.svelte:1-75]()`) maps application routing entry points and view transitions. Double-clicking nodes transitions the canvas into the Steps view (`[ui/src/components/steps/StepNode.svelte:1-61]()`), showing conditional execution paths, branch guards, and navigation edges.

Sources: `[ui/src/lib/api.ts:183-200]`, `[ui/src/views/MapView.svelte:1-112]`, `[ui/src/components/map/MapSidePanel.svelte:1-96]`, `[ui/src/views/FlowView.svelte:1-30]`, `[ui/src/components/screens/ScreenNode.svelte:1-65]`, `[ui/src/components/steps/StepNode.svelte:1-30]`

---

## Data Fetching and the GraphAdapter Pattern

All API interactions are funneled through `[ui/src/lib/api.ts:1-53]()`, which acts as a type-safe wrapper around the active `GraphAdapter` (`[ui/src/lib/adapter.ts]()`). 

The `GraphAdapter` interface defines thirteen required methods (`stats`, `search`, `node`, `nodes`, `source`, `file`, `fileCode`, `flow`, `map`, `routes`, `entryPoints`, `deadCode`, `trails`) and optional mutations (`saveTrail`, `deleteTrail`, `events`) (`[ui/README.md:80-101]()`). In the standalone viewer, `createHttpAdapter` executes loopback HTTP requests against `src/ui-server/api/` endpoints (`[ui/README.md:103-111]()`). Host embedding environments supply custom adapters reading directly from local indices without network overhead.

Sources: `[ui/src/lib/api.ts:1-53]`, `[ui/README.md:78-124]`, `[src/ui-server/api/index.ts:1-43]`

---

# Page: Steps and Screens Visualization Model

# Steps and Screens Visualization Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/branch-guards.test.ts](__tests__/branch-guards.test.ts)
- [__tests__/ui-program-model.test.ts](__tests__/ui-program-model.test.ts)
- [__tests__/ui-steps-api-servers.test.ts](__tests__/ui-steps-api-servers.test.ts)
- [__tests__/ui-steps-api.test.ts](__tests__/ui-steps-api.test.ts)
- [__tests__/ui-steps-cross-tier.test.ts](__tests__/ui-steps-cross-tier.test.ts)
- [__tests__/ui-steps-model.test.ts](__tests__/ui-steps-model.test.ts)
- [docs/design/codegraph-ui-design-spec.md](docs/design/codegraph-ui-design-spec.md)
- [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md](docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md)
- [src/graph/branch-guards.ts](src/graph/branch-guards.ts)
- [src/resolution/tier-synthesizer.ts](src/resolution/tier-synthesizer.ts)
- [src/ui-server/api/steps.ts](src/ui-server/api/steps.ts)
- [src/ui-server/api/when.ts](src/ui-server/api/when.ts)
- [ui/src/components/steps/StepsKey.svelte](ui/src/components/steps/StepsKey.svelte)
- [ui/src/lib/program-model.ts](ui/src/lib/program-model.ts)
- [ui/src/lib/screens-model.ts](ui/src/lib/screens-model.ts)
- [ui/src/lib/steps-model.ts](ui/src/lib/steps-model.ts)
- [ui/src/lib/wire.ts](ui/src/lib/wire.ts)
- [ui/src/views/ScreensView.svelte](ui/src/views/ScreensView.svelte)
- [ui/src/views/StepsView.svelte](ui/src/views/StepsView.svelte)

</details>



This page provides a deep technical dive into the design specification and implementation of CodeGraph's visualization models: the **Steps**, **Screens**, and **Program** order models powering `codegraph ui`. It covers backend endpoint construction, query-time branch guard derivation, navigation edge synthesis, cross-tier integration, and client-side model builders.

---

## 1. Purpose and Scope

The visualization subsystem translates raw code graph nodes, relationships, and AST structures into high-level editorial flows. Rather than displaying whole-graph node-link hairballs, CodeGraph models workflows chronologically and spatially: source line order acts as the coordinate system, callers sit on the left, callees on the right, flows read left-to-right, and branch conditions are derived dynamically from the source AST.

Sources: `docs/design/codegraph-ui-design-spec.md:1-21](), docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:1-30]()`

---

## 2. UI Server API Endpoints and Data Flow

The visualization subsystem relies on server-side computation performed on-demand by HTTP endpoints located in `src/ui-server/api/`. Rather than serving raw, unconstrained node-link graphs, these endpoints synthesize task-specific workflows from the SQLite storage layer.

The `/api/steps` endpoint implemented in `src/ui-server/api/steps.ts` accepts an anchor symbol, screen, or endpoint and walks forward over `calls`, `instantiates`, `navigates`, and `references` edges [src/ui-server/api/steps.ts:1-40](). It folds plumbing (such as helpers, middleware, and intermediate components) into `via` links while classifying nodes into discrete step kinds: `anchor`, `screen`, `trigger`, `bridge`, `event`, `store`, and `effect` [src/ui-server/api/steps.ts:58-60]().

Diagram: Data Flow from Natural Language Route to Code Symbols (`src/ui-server/api/steps.ts`)
```mermaid
graph TD
    UserClientApp[""UserClientApp""] -->|GET /api/steps?anchor=ReviewScreen| StepsAPI[""src/ui-server/api/steps.ts""]
    StepsAPI -->|Query Nodes & Edges| SQLStore[""SQLiteDatabase Storage Layer""]
    StepsAPI -->|Read AST via Tree-sitter| GuardModule[""src/graph/branch-guards.ts""]
    StepsAPI -->|Return WireStepsPayload| StepsView[""ui/src/views/StepsView.svelte""]
```
Sources: `src/ui-server/api/steps.ts:1-50](), ui/src/views/StepsView.svelte:1-55]()`

---

## 3. Branch Guards and Condition Derivation

Branch conditions (`WHEN` predicates) are not pre-computed or stored in the SQLite database index. Instead, they are derived dynamically from the source AST at query time by `src/graph/branch-guards.ts` [src/graph/branch-guards.ts:1-30](). 

When an edge or step is evaluated, `guardsForFile` walks from the innermost AST node at the call site position up to the enclosing function boundary. It records every branching construct encountered:
* `if`, `else`, and `else if` statements
* Ternary arms (`?` and `:`)
* `switch` cases
* Logical disjunctions and conjunctions (`&&`, `||`)
* Exception handling (`catch` clauses)
* Early-exit guards (`if (x) return`, Swift `guard x else { return }`) [src/graph/branch-guards.ts:42-69]()

The `BranchGuard` interface captures the condition text, negation state, guard form, 1-based source line, and the enclosing fork identity (`branch`) [src/graph/branch-guards.ts:47-69](). 

The `guardLabel` utility function serializes these guards into a readable predicate string via helper functions like `flipComparison` and `hasTopLevelOr`, formatting negated comparisons (e.g., flipping `err != nil` to `err == nil`) and managing operator precedence [src/graph/branch-guards.ts:86-116]().

Diagram: Natural Language Predicate to AST Node Mapping (`src/graph/branch-guards.ts`)
```mermaid
graph TD
    NaturalPredicate[""WhenConditionString""] -->|Parsed Via| GuardModule[""src/graph/branch-guards.ts""]
    GuardModule -->|Inspects Tree| SyntaxNode[""web-tree-sitter SyntaxNode""]
    SyntaxNode -->|Extracts Guard| BranchGuardStruct[""BranchGuard Object""]
    BranchGuardStruct -->|Serializes via| GuardLabel[""guardLabel()""]
```
Sources: `src/graph/branch-guards.ts:1-116](), src/ui-server/api/when.ts:1-35]()`

---

## 4. Navigation Edges and Framework Resolution

The **Screens** tab relies on two primary graph elements: `route` nodes (representing endpoints or page components) and `navigates` edges (representing programmatic or declarative transitions between them) [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-73]().

Framework resolvers (such as Expo Router, Next.js, React Router, Vue/Vue Router, Angular, SvelteKit, Express, and NestJS) inspect routing tables and component trees during extraction and resolution [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-73](). For instance, file-system and programmatic routing patterns are mapped into `route` nodes and `navigates` edges [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-73]().

Navigation calls such as `router.navigate(['/article', slug])` initially resolve to no symbol because their target is a literal path string [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-73](). The framework's resolution pass intercepts these references, matches paths against the route table, and synthesizes typed `navigates` edges [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-73]().

Diagram: Framework Navigation Resolution Flow (`src/ui-server/api/screens.ts`)
```mermaid
graph TD
    SourceCode[""RouterNavigationCall (router.navigate)""] -->|Extraction| UnresolvedRef[""UnresolvedReference Target""]
    UnresolvedRef -->|Framework Resolver| ScreenAPI[""src/ui-server/api/screens.ts""]
    RouteTable[""Route Table Definitions""] --> ScreenAPI
    ScreenAPI -->|Match Href & Route| NavEdge[""Synthesized Navigates Edge""]
    NavEdge --> ScreensView[""ui/src/views/ScreensView.svelte""]
```
Sources: `src/ui-server/api/screens.ts:1-40](), docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:65-76]()`

---

## 5. Tier Synthesis and Cross-Boundary Bridges

CodeGraph bridges disparate technology tiers (e.g., frontend client applications communicating with backend REST/GraphQL APIs, microservices, or queue workers) via cross-tier synthesis [docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:1-50](). 

When a frontend module executes an HTTP client call (e.g. `client.post`) or when a framework router registers an endpoint, the framework resolver maps outgoing request routes to corresponding backend endpoint handlers. Similarly, background job producers (such as BullMQ or Celery queues) are linked to their respective consumer processors.

Diagram: Cross-Tier Request Bridge (`src/ui-server/api/steps.ts`)
```mermaid
graph TD
    FrontendClientCall[""FrontendClientCall (client.post)""] -->|Tier Synthesizer| NetworkBridge[""Cross-Tier Bridge Resolver""]
    NetworkBridge -->|Match Route Endpoint| RouteHandler[""src/ui-server/api/steps.ts Handler""]
    RouteHandler --> ServiceLayer[""Service Logic Layer""]
    ServiceLayer --> SQLiteDatabase[""SQLiteStorage Storage Layer""]
```
Sources: `src/ui-server/api/steps.ts:40-60](), docs/plans/2026-08-28-steps-and-screens-for-apis-and-web.md:1-55]()`

---

## 6. Client-Side Model Builders and Svelte Views

The Svelte frontend in `ui/src/` transforms raw wire payloads from the UI server into interactive canvas representations using `@xyflow/svelte` [ui/src/views/StepsView.svelte:1-20](). 

Client-side model builders handle layout, clustering, and edge routing:
* `ui/src/lib/steps-model.ts`: Constructs graph node and edge maps for the Steps view, computing neighborhood reach, trigger words, and step pair identifiers [ui/src/lib/steps-model.ts:1-35]().
* `ui/src/lib/screens-model.ts`: Handles screen positioning, edge collision reduction, and label placement for navigation transitions [ui/src/views/StepsView.svelte:40]().
* `ui/src/lib/program-model.ts`: Organizes execution flow in chronological order (`orderGraph`) rather than spatial distance, allowing handlers and control flow blocks (`if`, `switch`, loops) to be read in code execution sequence [ui/src/lib/program-model.ts:1-35]().

Diagram: Frontend Model Transformation (`ui/src/lib/program-model.ts`)
```mermaid
graph TD
    WireStepsPayload[""WireStepsPayload (/api/steps)""] -->|Input| StepsModelBuilder[""ui/src/lib/steps-model.ts Builder""]
    ProgramPayload[""Program Order Data (/api/program)""] -->|Input| ProgramModelBuilder[""ui/src/lib/program-model.ts Builder""]
    StepsModelBuilder --> XYFlow[""SvelteFlow Canvas Engine (StepsView.svelte)""]
    ProgramModelBuilder --> XYFlow
    XYFlow --> InteractiveNodes[""Interactive Nodes (StepNode, ForkPoint)""]
```
Sources: `ui/src/views/StepsView.svelte:1-55](), ui/src/lib/program-model.ts:1-40](), ui/src/lib/steps-model.ts:1-35]()`

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/src/content/docs/core-concepts/how-it-works.md](site/src/content/docs/core-concepts/how-it-works.md)
- [site/src/content/docs/core-concepts/resolution.md](site/src/content/docs/core-concepts/resolution.md)
- [site/src/content/docs/getting-started/installation.md](site/src/content/docs/getting-started/installation.md)
- [site/src/content/docs/getting-started/introduction.md](site/src/content/docs/getting-started/introduction.md)
- [site/src/content/docs/getting-started/quickstart.md](site/src/content/docs/getting-started/quickstart.md)
- [site/src/content/docs/getting-started/your-first-graph.md](site/src/content/docs/getting-started/your-first-graph.md)
- [site/src/content/docs/guides/framework-routes.md](site/src/content/docs/guides/framework-routes.md)
- [site/src/content/docs/guides/indexing.md](site/src/content/docs/guides/indexing.md)
- [site/src/content/docs/reference/api.md](site/src/content/docs/reference/api.md)
- [site/src/content/docs/reference/integrations.md](site/src/content/docs/reference/integrations.md)
- [site/src/content/docs/reference/mcp-server.md](site/src/content/docs/reference/mcp-server.md)
- [site/src/pages/index.astro](site/src/pages/index.astro)

</details>



The documentation site for CodeGraph provides comprehensive user-facing guides, API references, and conceptual overviews built using [Astro](https://astro.build/) and the [Starlight](https://starlight.astro.build/) documentation framework [site/astro.config.mjs:1-96](). Located entirely within the `site/` directory, it compiles structured Markdown and MDX documents into a high-performance static site. 

This page serves as a high-level parent overview of the documentation infrastructure. For detailed information, please refer to the child pages:
- [Site Content and Structure](#10.1)
- [In-Repo Design Notes and Plans](#10.2)

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96]()

---

## 10.1 Site Content and Structure

The user-facing documentation is organized into content collections under `site/src/content/docs/`, mapping natural language topics and guides to specific directories. The sidebar and site configuration are defined in `site/astro.config.mjs` [site/astro.config.mjs:53-93](). 

For full details on content collections, Starlight sidebar configurations, custom theme components, and static build pipelines, see [Site Content and Structure](#10.1).

```mermaid
graph TD
    AstroConfig["site/astro.config.mjs"] --> StarlightInt["starlight() integration"]
    StarlightInt --> SidebarNav["sidebar collections"]
    SidebarNav --> GS["site/src/content/docs/getting-started/"]
    SidebarNav --> CC["site/src/content/docs/core-concepts/"]
    SidebarNav --> Guides["site/src/content/docs/guides/"]
    SidebarNav --> Ref["site/src/content/docs/reference/"]
    StarlightInt --> StaticBuild["Static Build / dist/"]
```
*Diagram 1: Mapping documentation topics (Natural Language Space) to `site/` content collections and configuration code entities.*

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96]()

---

## 10.2 In-Repo Design Notes and Plans

CodeGraph maintains a clear separation between the public documentation portal in `site/` and internal engineering records stored directly in the repository under `docs/`. These in-repo artifacts include architectural design notes, implementation plans, Tree-sitter grammar patches (`docs/grammars`), and benchmark evaluation reports (`docs/benchmarks`).

For details on how port checklists, coverage playbooks, and benchmark reports guide development and track technical debt, see [In-Repo Design Notes and Plans](#10.2).

```mermaid
graph TD
    RepoRoot["CodeGraph Repository"] --> UserSite["site/ (Public Docs)"]
    RepoRoot --> InternalDocs["docs/ (Engineering Records)"]
    InternalDocs --> Design["docs/design/"]
    InternalDocs --> Plans["docs/plans/"]
    InternalDocs --> Grammars["docs/grammars/"]
    InternalDocs --> Benchmarks["docs/benchmarks/"]
```
*Diagram 2: Mapping engineering domain records to in-repo code and document entities under `docs/`.*

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96](), `site/src/content/docs/getting-started/introduction.md:1-35` [site/src/content/docs/getting-started/introduction.md:1-34]()

---

# Page: Site Content and Structure

# Site Content and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__tests__/cli-cycles.test.ts](__tests__/cli-cycles.test.ts)
- [__tests__/cli-implementations.test.ts](__tests__/cli-implementations.test.ts)
- [__tests__/file-cycles.test.ts](__tests__/file-cycles.test.ts)
- [__tests__/local-only-gitignore.test.ts](__tests__/local-only-gitignore.test.ts)
- [__tests__/read-commands-during-rebuild.test.ts](__tests__/read-commands-during-rebuild.test.ts)
- [site/src/content/docs/core-concepts/how-it-works.md](site/src/content/docs/core-concepts/how-it-works.md)
- [site/src/content/docs/core-concepts/resolution.md](site/src/content/docs/core-concepts/resolution.md)
- [site/src/content/docs/getting-started/installation.md](site/src/content/docs/getting-started/installation.md)
- [site/src/content/docs/getting-started/introduction.md](site/src/content/docs/getting-started/introduction.md)
- [site/src/content/docs/getting-started/quickstart.md](site/src/content/docs/getting-started/quickstart.md)
- [site/src/content/docs/getting-started/your-first-graph.md](site/src/content/docs/getting-started/your-first-graph.md)
- [site/src/content/docs/guides/framework-routes.md](site/src/content/docs/guides/framework-routes.md)
- [site/src/content/docs/guides/indexing.md](site/src/content/docs/guides/indexing.md)
- [site/src/content/docs/reference/api.md](site/src/content/docs/reference/api.md)
- [site/src/content/docs/reference/cli.md](site/src/content/docs/reference/cli.md)
- [site/src/content/docs/reference/integrations.md](site/src/content/docs/reference/integrations.md)
- [site/src/content/docs/reference/mcp-server.md](site/src/content/docs/reference/mcp-server.md)
- [site/src/pages/index.astro](site/src/pages/index.astro)
- [src/graph/file-cycles.ts](src/graph/file-cycles.ts)
- [src/graph/queries.ts](src/graph/queries.ts)
- [src/graph/test-code.ts](src/graph/test-code.ts)

</details>



This document details the architecture, organization, and configuration of the CodeGraph documentation site, located entirely within the `site/` directory [site/astro.config.mjs:1-96](). Built using [Astro](https://astro.build/) and the [Starlight](https://starlight.astro.build/) documentation framework, the site compiles structured Markdown and MDX files into a static, high-performance portal deployed to GitHub Pages [site/astro.config.mjs:5-9]().

---

## 1. Content Collections and Organization

The documentation content resides under `site/src/content/docs/`, organized into logical categories matching the Starlight sidebar configuration defined in `site/astro.config.mjs:53-93` [site/astro.config.mjs:53-93](). 

The primary content collections include:
- **Getting Started**: Foundational guides covering installation (`site/src/content/docs/getting-started/installation.md`), quick start (`site/src/content/docs/getting-started/quickstart.md`), configuration, and introduction (`site/src/content/docs/getting-started/introduction.md`) [site/astro.config.mjs:55-63]() [site/src/content/docs/getting-started/introduction.md:1-34]().
- **Core Concepts**: Architectural models, knowledge graph representations, and resolution mechanisms [site/astro.config.mjs:66-72]().
- **Guides**: Operational workflows such as indexing (`site/src/content/docs/guides/indexing.md`), project syncing, viewer usage, and framework routing [site/astro.config.mjs:74-81]() [site/src/content/docs/guides/indexing.md:1-101]().
- **Reference**: API specs, CLI command references (`site/src/content/docs/reference/cli.md`), MCP server tools, and supported languages [site/astro.config.mjs:83-91]() [site/src/content/docs/reference/cli.md:1-72]().

```mermaid
graph TD
    Config["site/astro.config.mjs"] --> Sidebar["sidebar property"]
    Sidebar --> GS["Getting Started" / "getting-started/"]
    Sidebar --> CC["Core Concepts" / "core-concepts/"]
    Sidebar --> Guide["Guides" / "guides/"]
    Sidebar --> Ref["Reference" / "reference/"]
    
    GS --> Intro["introduction.md"]
    GS --> Quick["quickstart.md"]
    GS --> Install["installation.md"]
    
    Ref --> CLI["cli.md"]
    Ref --> MCP["mcp-server.md"]
    Ref --> API["api.md"]
```
*Diagram 1: Content Hierarchy Mapping between `site/astro.config.mjs` sidebar definitions and Markdown source files.*

Sources: `site/astro.config.mjs:53-93` [], `site/src/content/docs/getting-started/introduction.md:1-35` []

---

## 2. Navigation Configuration in `astro.config.mjs`

The sidebar navigation structure, site title, description, and asset overrides are centrally configured in `site/astro.config.mjs` [site/astro.config.mjs:1-96](). Starlight consumes this configuration to generate routing tables and render the sidebar elements dynamically.

Key structural properties in `site/astro.config.mjs` include:
- `site` and `base`: Configured for GitHub Pages hosting under the repository subpath `/codegraph` (`site: 'https://colbymchenry.github.io'`, `base: '/codegraph'`) [site/astro.config.mjs:7-9]().
- `sidebar`: An array of labeled category groups mapping directly to Markdown paths under `site/src/content/docs/` [site/astro.config.mjs:53-93]().
- `components`: Overrides default Starlight components with specialized implementations like `./src/components/SiteTitle.astro` and `./src/components/SocialIcons.astro` [site/astro.config.mjs:39-44]().

```mermaid
graph TD
    Config["site/astro.config.mjs"] --> Starlight["starlight() integration"]
    Starlight --> Theme["Theme Injection" / "theme.css"]
    Starlight --> Comps["Custom Components" / "SiteTitle.astro"]
    Starlight --> Highlight["Expressive Code" / "github-light/dark"]
    Config --> Output["Static HTML Output" / "dist/"]
```
*Diagram 2: Build Pipeline and Configuration Translation for Starlight assets involving `site/astro.config.mjs`.*

Sources: `site/astro.config.mjs:1-96` []

---

## 3. Build, Theme, and Deployment Architecture

The documentation site build process is orchestrated by Astro through `site/astro.config.mjs` [site/astro.config.mjs:1-96](). 

Technical characteristics of the build pipeline include:
- **Theme & Styling**: Integrates Google Fonts (`@fontsource-variable/archivo`, `@fontsource/ibm-plex-mono`) and custom CSS bindings (`./src/styles/theme.css`) [site/astro.config.mjs:32-38](). Light theme enforcement is injected via head scripts [site/astro.config.mjs:16-24]().
- **Expressive Code**: Configures dual light/dark themes (`github-light`, `github-dark`) with customized borders and monospace font bindings (`IBM Plex Mono`) [site/astro.config.mjs:45-52]().
- **Separation from In-Repo Design Notes**: CodeGraph maintains a strict architectural separation between user-facing documentation (`site/`) and internal engineering records (`docs/` design notes, protocol wire specifications, and benchmark reports) [site/astro.config.mjs:1-96]() [site/src/content/docs/getting-started/introduction.md:1-34]().

Sources: `site/astro.config.mjs:1-96` [], `site/src/content/docs/getting-started/introduction.md:1-35` []

---

# Page: In-Repo Design Notes and Plans

# In-Repo Design Notes and Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/add-lang/SKILL.md](.claude/skills/add-lang/SKILL.md)
- [.claude/skills/agent-eval/SKILL.md](.claude/skills/agent-eval/SKILL.md)
- [.cursor/rules/codegraph.mdc](.cursor/rules/codegraph.mdc)
- [__tests__/add-lang-check-grammar.test.ts](__tests__/add-lang-check-grammar.test.ts)
- [__tests__/add-lang-verify-extraction.test.ts](__tests__/add-lang-verify-extraction.test.ts)
- [__tests__/mcp-nested-repo-projectpath.test.ts](__tests__/mcp-nested-repo-projectpath.test.ts)
- [__tests__/mcp-projectpath-file.test.ts](__tests__/mcp-projectpath-file.test.ts)
- [__tests__/react-router-nested-lazy.test.ts](__tests__/react-router-nested-lazy.test.ts)
- [__tests__/react-router.test.ts](__tests__/react-router.test.ts)
- [__tests__/worktree-detection.test.ts](__tests__/worktree-detection.test.ts)
- [docs/SEARCH_QUALITY_LOOP.md](docs/SEARCH_QUALITY_LOOP.md)
- [docs/benchmarks/agent-eval-feedback-metrics.md](docs/benchmarks/agent-eval-feedback-metrics.md)
- [docs/benchmarks/answer-directly-vs-explore-agent.md](docs/benchmarks/answer-directly-vs-explore-agent.md)
- [docs/benchmarks/call-sequence-analysis.md](docs/benchmarks/call-sequence-analysis.md)
- [docs/benchmarks/explore-allocation-efficiency.md](docs/benchmarks/explore-allocation-efficiency.md)
- [docs/benchmarks/explore-sufficiency.md](docs/benchmarks/explore-sufficiency.md)
- [docs/benchmarks/residual-context-occupancy.md](docs/benchmarks/residual-context-occupancy.md)
- [docs/design/callback-edge-synthesis.md](docs/design/callback-edge-synthesis.md)
- [docs/design/framework-coverage.md](docs/design/framework-coverage.md)
- [scripts/add-lang/bench.sh](scripts/add-lang/bench.sh)
- [scripts/add-lang/check-grammar.mjs](scripts/add-lang/check-grammar.mjs)
- [scripts/add-lang/dump-ast.mjs](scripts/add-lang/dump-ast.mjs)
- [scripts/add-lang/verify-extraction.mjs](scripts/add-lang/verify-extraction.mjs)
- [src/resolution/frameworks/index.ts](src/resolution/frameworks/index.ts)
- [src/resolution/frameworks/react-router.ts](src/resolution/frameworks/react-router.ts)
- [src/resolution/frameworks/react.ts](src/resolution/frameworks/react.ts)
- [src/sync/worktree.ts](src/sync/worktree.ts)

</details>



## Purpose and Scope
This document serves as a technical guide to the in-repo documentation system housed under `docs/design`, `docs/plans`, `docs/grammars`, and `docs/benchmarks`. These directories contain authoritative architectural specifications, feature coverage playbooks, grammar vendor notes, language verification guides, and agent evaluation reports that drive CodeGraph's development lifecycle. Developers and automated agents use these documents to track port migrations, enforce grammar parity between WebAssembly and native runtimes, systematically close static analysis coverage gaps, and evaluate retrieval performance.

Sources:
- `docs/design/framework-coverage.md:1-29` []()
- `docs/SEARCH_QUALITY_LOOP.md:1-38` []()

---

## Design Port Checklists and Migration Plans
The `docs/design/` directory contains migration roadmaps and architectural specs for major subsystems. A prominent example is the Rust extraction kernel migration plan, which outlines milestones for transitioning CPU-intensive tree-sitter extraction paths from WebAssembly to a native `napi-rs` extension (`codegraph-kernel`) [docs/design/rust-kernel-migration-plan.md:1-38]().

Routing policy is managed TypeScript-side in `src/extraction/kernel/index.ts`, which defines routed languages and implements per-file safety valves (such as falling back to WASM if parse trees contain syntax errors) [src/extraction/kernel/index.ts:1-51](). The native kernel interface is exposed via `codegraph-kernel/src/lib.rs`, exporting flat-buffer extraction contracts and batched helpers [codegraph-kernel/src/lib.rs:1-183]().

### Diagram: Kernel Routing and Extraction Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Migration[""Rust_Kernel_Migration_Milestones_R1_to_R7""]
        NL_Routing[""Default_Routed_Language_Policy""]
    end
    subgraph "Code_Entity_Space"
        Code_Index[""src/extraction/kernel/index.ts""]
        Code_Lib[""codegraph-kernel/src/lib.rs""]
        Code_Decode[""src/extraction/kernel/decode.ts""]
    end
    NL_Migration --> Code_Index
    NL_Routing --> Code_Lib
    Code_Lib --> Code_Decode
```
*Figure 1: Mapping natural language migration plans to concrete kernel routing and buffer decoding code entities.*

Sources:
- `docs/design/rust-kernel-migration-plan.md:1-38` []()
- `src/extraction/kernel/index.ts:1-51` []()
- `codegraph-kernel/src/lib.rs:1-183` []()

---

## Coverage Playbooks and Feature Synthesis
The repository utilizes coverage playbooks and framework coverage matrices (`docs/design/framework-coverage.md`) to systematically eliminate static extraction gaps across supported frameworks (React, Next.js, Vue, Angular, Svelte, Laravel, Spring, etc.) [docs/design/framework-coverage.md:1-40](). The Dynamic-Dispatch Coverage Playbook targets indirect calls, attribute-based descriptors, string-keyed event emitters, and closure-collection dispatches across languages [docs/design/dynamic-dispatch-coverage-playbook.md:1-63](). It defines two primary mitigation mechanisms:
1. **Framework Resolvers**: Resolve named references via `claimsReference` and `resolve()` hooks across files [src/resolution/frameworks/react.ts:23-74]().
2. **Callback Synthesizers**: Whole-graph passes (`src/resolution/callback-synthesizer.ts`) that correlate registrar and dispatcher channels to synthesize execution edges [docs/design/dynamic-dispatch-coverage-playbook.md:54-91]().

Complementing coverage playbooks, verification guides like `docs/SEARCH_QUALITY_LOOP.md` establish test batteries for validating language support using real-world open-source codebases [docs/SEARCH_QUALITY_LOOP.md:1-45]().

### Diagram: Framework Coverage and Dynamic Dispatch Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Coverage[""Framework_Coverage_Playbook""]
        NL_Dispatch[""Dynamic_Dispatch_Resolution""]
    end
    subgraph "Code_Entity_Space"
        Code_Registry[""src/resolution/frameworks/index.ts:detectFrameworks""]
        Code_React[""src/resolution/frameworks/react.ts:reactResolver""]
        Code_Synth[""src/resolution/callback-synthesizer.ts""]
    end
    NL_Coverage --> Code_Registry
    NL_Registry --> Code_React
    NL_Dispatch --> Code_Synth
```
*Figure 2: Associating feature playbooks and framework coverage concepts with their respective resolver registries and callback synthesizers.*

Sources:
- `docs/design/framework-coverage.md:1-40` []()
- `docs/SEARCH_QUALITY_LOOP.md:1-45` []()
- `src/resolution/frameworks/index.ts:124-132` []()
- `src/resolution/frameworks/react.ts:23-74` []()

---

## Grammar Systems and Parity Validation Harnesses
Because CodeGraph supports dual extraction paths (native Rust kernel versus WebAssembly fallbacks), maintaining grammar revision parity is critical. The grammar registry in `codegraph-kernel/src/langs.rs` maps string identifiers to native tree-sitter grammars [codegraph-kernel/src/langs.rs:1-107]().

Adding new languages is governed by the in-repo skill workflow (`.claude/skills/add-lang/SKILL.md`), which mandates ABI health checks, AST node type discovery, and multi-file wiring (`src/types.ts`, `src/extraction/grammars.ts`, and language extractors) [.claude/skills/add-lang/SKILL.md:1-129](). Parity is enforced automatically by test harnesses:
- **Grammar-Source Parity Test**: `__tests__/kernel-grammar-parity.test.ts` loads both the WebAssembly parser and the native kernel `grammarInfo()`, asserting identical ABI versions, node-kind counts, and field ID mappings [__tests__/kernel-grammar-parity.test.ts:1-70]().
- **Extraction Parity Harness**: `scripts/kernel-parity.mjs` runs both extraction paths over test files, canonicalizing nodes, edges, and references to catch behavioral gaps [scripts/kernel-parity.mjs:1-154]().

Sources:
- `codegraph-kernel/src/langs.rs:1-107` []()
- `.claude/skills/add-lang/SKILL.md:1-129` []()
- `__tests__/kernel-grammar-parity.test.ts:1-70` []()
- `scripts/kernel-parity.mjs:1-24` []()

---

## Benchmark Reports and Agent Evaluation Infrastructure
The `docs/benchmarks/` directory houses empirical reports assessing retrieval quality and feedback metrics [docs/benchmarks/residual-context-occupancy.md:1-37](). A key performance indicator documented in `docs/benchmarks/residual-context-occupancy.md` is **residual context occupancy**, which measures how many tokens of an agent's context window tool responses consume over multi-turn sessions after answering a question [docs/benchmarks/residual-context-occupancy.md:1-21]().

The evaluation harness measures token delta calculations directly from assistant request payloads (`usage.input_tokens + cache_read_input_tokens + cache_creation_input_tokens`), distinguishing tool result density (such as line-numbered source code averaging ~2.2–2.3 chars/token) from generic conversation prose [docs/benchmarks/residual-context-occupancy.md:73-95](). Benchmark execution scripts like `scripts/add-lang/bench.sh` automate end-to-end evaluation for newly added languages across standard test repositories [scripts/add-lang/bench.sh:1-45]().

Sources:
- `docs/benchmarks/residual-context-occupancy.md:1-98` []()
- `scripts/add-lang/bench.sh:1-45` []()

---

# Page: Telemetry Infrastructure

# Telemetry Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [__tests__/serve-no-telemetry.test.ts](__tests__/serve-no-telemetry.test.ts)
- [__tests__/telemetry.test.ts](__tests__/telemetry.test.ts)
- [docs/design/telemetry.md](docs/design/telemetry.md)
- [telemetry-dashboard/README.md](telemetry-dashboard/README.md)
- [telemetry-dashboard/public/app.js](telemetry-dashboard/public/app.js)
- [telemetry-dashboard/scripts/fixture.sql](telemetry-dashboard/scripts/fixture.sql)
- [telemetry-dashboard/scripts/smoke-api.sh](telemetry-dashboard/scripts/smoke-api.sh)
- [telemetry-dashboard/src/api.ts](telemetry-dashboard/src/api.ts)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/scripts/smoke-cutover.sh](telemetry-worker/scripts/smoke-cutover.sh)
- [telemetry-worker/scripts/smoke-ingest.sh](telemetry-worker/scripts/smoke-ingest.sh)
- [telemetry-worker/scripts/smoke-rollup.sh](telemetry-worker/scripts/smoke-rollup.sh)
- [telemetry-worker/src/index.ts](telemetry-worker/src/index.ts)

</details>



## Purpose and Scope

CodeGraph is a local-first code intelligence system designed with the core principle that user source code never leaves the local machine. The telemetry infrastructure provides aggregate, anonymous usage statistics to guide feature prioritization (such as language extractors and agent integrations) while strictly preserving user privacy. 

This page provides a high-level overview of the telemetry system, encompassing the client-side collector, ingest worker, and analytics dashboard. For detailed implementation mechanics, refer to the respective child pages:
- [Telemetry Ingest Worker](#11.1)
- [Telemetry Dashboard](#11.2)
- [Client Telemetry Collector](#11.3)

Sources: [docs/design/telemetry.md:7-13](), [TELEMETRY.md:3-9]()

## Privacy and Guarantees

The telemetry system operates under a strict auditable contract defined in [docs/design/telemetry.md:9-13]() and summarized in [TELEMETRY.md:43-98](). Key guarantees include:
- **No Source Code:** File paths, repository names, symbol names, search queries, or content-derived strings are never collected [TELEMETRY.md:87-92]().
- **No IP Addresses:** Client IP addresses are never read or stored at the edge or downstream [docs/design/telemetry.md:28-31]().
- **First-Party Storage:** Events are written exclusively to a private Cloudflare D1 database. The ingest worker makes no outbound network requests to third-party analytics vendors [docs/design/telemetry.md:32-33]().
- **Local Aggregation:** Usage events are aggregated locally into daily rollups before transmission [docs/design/telemetry.md:35-36]().

Telemetry opt-out follows a strict precedence order evaluated in `src/telemetry/index.ts`:
1. `DO_NOT_TRACK=1` environment variable [TELEMETRY.md:20]()
2. `CODEGRAPH_TELEMETRY=0|1` environment variable [TELEMETRY.md:19]()
3. Global configuration file at `~/.codegraph/telemetry.json` [docs/design/telemetry.md:120]()
4. Default: **On** (gated by an initial stderr notice) [TELEMETRY.md:31-33]()

Sources: [docs/design/telemetry.md:26-38](), [TELEMETRY.md:10-42]()

## System Architecture

The following diagram illustrates the flow of anonymous telemetry from local processes through the network edge to storage and analytics, bridging natural language concepts to concrete code entities.

### Telemetry Data Flow Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["CLI/MCP Process"] --> TelemetryClass["src/telemetry/index.ts: Telemetry"]
        TelemetryClass --> QueueFile["~/.codegraph/telemetry-queue.jsonl"]
    end

    subgraph "CodeEntitySpace"
        QueueFile --> IngestWorker["telemetry-worker/src/index.ts: fetch()"]
        IngestWorker --> D1Store[("Cloudflare D1 Database")]
        RollupCron["telemetry-worker/src/rollup.ts: runNightly()"] --> D1Store
        DashboardAPI["telemetry-dashboard/src/api.ts: router"] --> D1Store
    end

    subgraph "AdminSpace"
        BrowserUser["Admin Browser"] --> DashboardAPI
    end
```
Sources: [docs/design/telemetry.md:4-6](), [telemetry-worker/src/index.ts:2-18]()

## Component Overview

### Telemetry Ingest Worker
The Cloudflare Worker hosted at `telemetry.getcodegraph.com` validates incoming JSON batches against a strict allowlist (`install`, `index`, `usage_rollup`, `uninstall`), strips unknown properties, and batches writes to Cloudflare D1 [docs/design/telemetry.md:41-43](). 

For details, see [Telemetry Ingest Worker](#11.1).
Sources: [docs/design/telemetry.md:41-43](), [TELEMETRY.md:108-122]()

### Telemetry Dashboard
The private analytics dashboard hosted at `stats.getcodegraph.com` reads from pre-computed daily rollup tables in D1 to render administrative chart panels and metrics without scanning raw event logs [docs/design/telemetry.md:5](), [telemetry-dashboard/src/api.ts:5-10]().

For details, see [Telemetry Dashboard](#11.2).
Sources: [docs/design/telemetry.md:5](), [telemetry-dashboard/src/api.ts:5-10]()

### Client Telemetry Collector
The client package (`src/telemetry/`) manages local usage aggregation, consent resolution, fallback queueing, and opportunistic fire-and-forget transmissions [TELEMETRY.md:111-114]().

For details, see [Client Telemetry Collector](#11.3).
Sources: [TELEMETRY.md:111-114](), [docs/design/telemetry.md:3-6]()

## Data Lifecycle and Storage

Telemetry data transitions through local buffering, ingest sanitization, nightly rollups, and retention pruning.

| Phase | Description | Code Entity / Mechanism |
| :--- | :--- | :--- |
| **Buffering** | Offline or pending events accumulate locally in JSONL format. | `telemetry-queue.jsonl` [__tests__/serve-no-telemetry.test.ts:55]() |
| **Ingestion** | Incoming payloads undergo allowlist validation and sanitization. | `sanitizeEvent` [telemetry-worker/src/index.ts:162-170]() |
| **Rollup** | A nightly cron job aggregates raw events into daily statistics. | `runNightly` [telemetry-worker/src/rollup.ts:20]() |
| **Retention** | Raw individual events are purged after a 90-day window. | `retentionDays` [telemetry-worker/src/rollup.ts:20]() |

Sources: [docs/design/telemetry.md:100-108](), [__tests__/serve-no-telemetry.test.ts:55](), [telemetry-worker/src/index.ts:162-170](), [telemetry-worker/src/rollup.ts:20]()

### Event to Storage Mapping
```mermaid
classDiagram
    class Telemetry {
        +recordUsage(kind, name)
        +recordLifecycle(event, props)
        +persistSync()
        +flushNow()
    }
    class IngestWorker {
        +fetch(request)
        +validateAllowlist()
        +sanitizeEvent()
    }
    class D1DatabaseSchema {
        +events TABLE
        +usage_rollup TABLE
        +daily_dim_counts TABLE
        +machine_first_seen TABLE
    }

    Telemetry --> IngestWorker : "POST /v1/events"
    IngestWorker --> D1DatabaseSchema : "INSERT INTO events"
```
Sources: [docs/design/telemetry.md:41-43](), [telemetry-worker/src/index.ts:93-127]()

## Related Pages
* [Telemetry Ingest Worker](#11.1) — Detailed event schema, allowlist validation, and D1 storage mechanics.
* [Telemetry Dashboard](#11.2) — API endpoints, authentication, and chart visualizations.
* [Client Telemetry Collector](#11.3) — Emitted events, opt-out flags, and privacy-by-default behavior.

---

# Page: Telemetry Ingest Worker

# Telemetry Ingest Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [__tests__/serve-no-telemetry.test.ts](__tests__/serve-no-telemetry.test.ts)
- [__tests__/telemetry.test.ts](__tests__/telemetry.test.ts)
- [docs/design/telemetry.md](docs/design/telemetry.md)
- [telemetry-dashboard/README.md](telemetry-dashboard/README.md)
- [telemetry-dashboard/public/app.js](telemetry-dashboard/public/app.js)
- [telemetry-dashboard/scripts/fixture.sql](telemetry-dashboard/scripts/fixture.sql)
- [telemetry-dashboard/scripts/smoke-api.sh](telemetry-dashboard/scripts/smoke-api.sh)
- [telemetry-dashboard/src/api.ts](telemetry-dashboard/src/api.ts)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/scripts/smoke-cutover.sh](telemetry-worker/scripts/smoke-cutover.sh)
- [telemetry-worker/scripts/smoke-ingest.sh](telemetry-worker/scripts/smoke-ingest.sh)
- [telemetry-worker/scripts/smoke-rollup.sh](telemetry-worker/scripts/smoke-rollup.sh)
- [telemetry-worker/src/index.ts](telemetry-worker/src/index.ts)

</details>



## Purpose and Scope
This page documents the Cloudflare Worker hosted at `telemetry.getcodegraph.com`, which serves as the server-side infrastructure for CodeGraph's anonymous usage telemetry system. The scope covers the event schema definitions, strict allowlist validation logic, Cloudflare D1 storage models, nightly rollup cron operations, retention windows, database migrations, and deployment procedures implemented in `telemetry-worker/` [docs/design/telemetry.md:1-6](), [TELEMETRY.md:1-8]().

Sources: [docs/design/telemetry.md:1-6](), [TELEMETRY.md:1-8]()

---

## System Architecture & Data Flow

The telemetry ingestion pipeline is engineered around a zero-trust boundary. Client environments aggregate events locally via `src/telemetry/index.ts` and submit them via batched HTTP POST requests to the edge endpoint `https://telemetry.getcodegraph.com/v1/events` [docs/design/telemetry.md:39-53](), [telemetry-worker/README.md:17-23]().

Diagram: Ingest and Storage Pipeline (Natural Language to Code)
```mermaid
graph TD
    ClientEngine[""ClientCollector(src/telemetry/index.ts)""] -->|""POST /v1/events""| IngestHandler["""TelemetryWorker(telemetry-worker/src/index.ts)""]
    IngestHandler -->|""sanitizeEvent()""| SanitizeFunc["""ValidationAllowlist(telemetry-worker/src/index.ts)""]
    SanitizeFunc -->|""D1 Insert batch()""| D1Database["""CloudflareD1(events)"""]
    CronTrigger["""CronTrigger(00:30 UTC)"""] -->|""runNightly()""| RollupModule["""RollupWorker(telemetry-worker/src/rollup.ts)""]
    RollupModule -->|""Aggregate daily rollups""| D1Database
```
Sources: [docs/design/telemetry.md:39-53](), [telemetry-worker/README.md:27-40](), [telemetry-worker/src/index.ts:1-21]()

---

## Event Schema & Allowlist Validation

The worker enforces a strict allowlist. Any event type or property not explicitly declared in the telemetry design contract and worker validation code is discarded [docs/design/telemetry.md:41-43](), [TELEMETRY.md:6-8](). Schema version 2 dropped the legacy `sqlite_backend` field since `node:sqlite` is now the universal backend [docs/design/telemetry.md:64-65](), [telemetry-worker/src/index.ts:89-92]().

### Supported Event Types

| Event Name | Purpose | Key Properties & Constraints |
| :--- | :--- | :--- |
| `install` | Tracks installation outcome and targets. | `scope` (`local`/`global`), `kind` (`fresh`/`upgrade`/`reinstall`), `targets` (token array) [docs/design/telemetry.md:69-70](), [telemetry-worker/src/index.ts:94-101]() |
| `index` | Tracks project indexing scale and languages. | `languages` (token array), `file_count_bucket`, `duration_bucket` [docs/design/telemetry.md:71-73](), [telemetry-worker/src/index.ts:103-111]() |
| `usage_rollup` | Aggregates CLI and MCP tool usage counts. | `kind` (`mcp_tool`/`cli_command`), `name` (token), `count`, `error_count`, `client_name` [docs/design/telemetry.md:74-78](), [telemetry-worker/src/index.ts:112-122]() |
| `uninstall` | Tracks user churn signals. | `targets` (token array) [docs/design/telemetry.md:92](), [telemetry-worker/src/index.ts:123-126]() |

### Envelope Validation
Every batch submission includes an envelope validated against strict type checks in `telemetry-worker/src/index.ts`:
* `codegraph_version`: Sanitized token string [docs/design/telemetry.md:61](), [telemetry-worker/src/index.ts:131]()
* `os` / `arch`: Operating system and architecture identifiers [docs/design/telemetry.md:62](), [telemetry-worker/src/index.ts:132-133]()
* `node_major`: Major Node version integer [docs/design/telemetry.md:63](), [telemetry-worker/src/index.ts:134]()
* `ci`: Boolean flag indicating execution within a CI environment [docs/design/telemetry.md:64](), [telemetry-worker/src/index.ts:135]()
* `schema_version`: Version number (`2`) [docs/design/telemetry.md:65](), [telemetry-worker/src/index.ts:136]()

Sources: [docs/design/telemetry.md:54-98](), [telemetry-worker/src/index.ts:89-137](), [TELEMETRY.md:43-74]()

---

## Storage & Cloudflare D1 Database

Data is stored exclusively in the `codegraph-telemetry` Cloudflare D1 database bound as `env.DB` [docs/design/telemetry.md:111-112](), [telemetry-worker/README.md:27-30](). 

Diagram: Database Layout and Interaction (Natural Language to Code)
```mermaid
graph TD
    WorkerProcess["""TelemetryWorker(telemetry-worker/src/index.ts)""] -->|""batch() Insert""| EventsTable["""D1Events(events)"""]
    WorkerProcess -->|""Upsert Counters""| UsageDaily["""D1Usage(usage_daily)"""]
    CronRollup["""RollupWorker(telemetry-worker/src/rollup.ts)""] -->|""Read Raw Events""| EventsTable
    CronRollup -->|""Write Aggregates""| RollupTables["""D1Rollups(daily_*)"""]
```
Sources: [docs/design/telemetry.md:99-106](), [telemetry-worker/README.md:30-48]()

### Failure Handling & Volume Constraints
* **Fail-Silent Design**: D1 write errors are caught and logged as counts to Workers Logs without ever returning an error response to the client (`204 No Content` is always returned on valid HTTP payload reception) [telemetry-worker/README.md:31-34]().
* **Database Size Limits**: Cloudflare D1 imposes a 10 GB database cap on the Workers Paid tier. Raw events expire after a 90-day retention window to stay within this limit [docs/design/telemetry.md:101-106](), [telemetry-worker/README.md:66-70]().

Sources: [docs/design/telemetry.md:99-106](), [telemetry-worker/README.md:31-80](), [__tests__/serve-no-telemetry.test.ts:1-25]()

---

## Nightly Rollup and Retention Cron (`rollup.ts`)

A scheduled Cloudflare Worker cron trigger runs nightly at **00:30 UTC**, invoking `runNightly()` inside `telemetry-worker/src/rollup.ts` [docs/design/telemetry.md:4-5](), [telemetry-worker/README.md:81-84]().

### Cron Workflow
1. **Purge Phase**: Deletes raw event rows older than `retentionDays` (90 days) from the `events` table [telemetry-worker/src/rollup.ts:20](), [telemetry-worker/README.md:85-87]().
2. **Rollup Phase**: Summarizes completed UTC days into daily aggregate tables (`daily_machines`, `daily_event_counts`, `daily_dim_counts`) and updates `machine_first_seen` [telemetry-worker/README.md:86-88]().
3. **Catch-Up Mechanism**: Automatically scans for any missing past rollups to ensure resilience against temporary worker execution failures [telemetry-worker/README.md:89-94]().

Sources: [docs/design/telemetry.md:99-106](), [telemetry-worker/README.md:81-107](), [telemetry-worker/src/rollup.ts:1-25]()

---

## Privacy Guarantees

The ingest worker and database design guarantee complete anonymity:
* **No IP Address Logging**: The edge runtime never inspects or records the client's IP address [docs/design/telemetry.md:30-31](), [TELEMETRY.md:92-93]().
* **Zero Outbound Requests**: The worker makes no external network calls; data remains entirely within the first-party Cloudflare infrastructure [docs/design/telemetry.md:32-33](), [TELEMETRY.md:111-115]().
* **Random Machine Identifiers**: The `machine_id` is a purely client-generated random UUIDv4 stored locally in `~/.codegraph/telemetry.json` and bears no hardware fingerprint [docs/design/telemetry.md:34](), [TELEMETRY.md:94-96]().

Sources: [docs/design/telemetry.md:26-38](), [TELEMETRY.md:87-98]()

---

## Deployment & Migrations

Deployments are managed via Wrangler and target `telemetry.getcodegraph.com`.

### Migration Commands
Database migrations stored in `telemetry-worker/migrations/` are applied sequentially [docs/design/telemetry.md:4-6](), [telemetry-worker/README.md:42-58]():
```bash
npm run db:migrate:local     # Apply migrations to local .wrangler state
npm run db:migrate           # Apply migrations to remote codegraph-telemetry D1 database
npm run db:migrations        # List applied migrations remotely
npm run db:sql "select count(*) from events"
```
Sources: [docs/design/telemetry.md:4-6](), [telemetry-worker/README.md:42-58]()

---

# Page: Telemetry Dashboard

# Telemetry Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [__tests__/serve-no-telemetry.test.ts](__tests__/serve-no-telemetry.test.ts)
- [__tests__/telemetry.test.ts](__tests__/telemetry.test.ts)
- [docs/design/telemetry.md](docs/design/telemetry.md)
- [telemetry-dashboard/README.md](telemetry-dashboard/README.md)
- [telemetry-dashboard/public/app.js](telemetry-dashboard/public/app.js)
- [telemetry-dashboard/scripts/fixture.sql](telemetry-dashboard/scripts/fixture.sql)
- [telemetry-dashboard/scripts/smoke-api.sh](telemetry-dashboard/scripts/smoke-api.sh)
- [telemetry-dashboard/src/api.ts](telemetry-dashboard/src/api.ts)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/scripts/smoke-cutover.sh](telemetry-worker/scripts/smoke-cutover.sh)
- [telemetry-worker/scripts/smoke-ingest.sh](telemetry-worker/scripts/smoke-ingest.sh)
- [telemetry-worker/scripts/smoke-rollup.sh](telemetry-worker/scripts/smoke-rollup.sh)
- [telemetry-worker/src/index.ts](telemetry-worker/src/index.ts)

</details>



The Telemetry Dashboard (`stats.getcodegraph.com`) is a private, first-party administrative analytics interface built to consume aggregate usage metrics without compromising CodeGraph's local-first privacy guarantees [docs/design/telemetry.md:9-13](), [telemetry-dashboard/README.md:3-8](). This leaf page documents its architecture, API endpoints, authentication mechanism, chart panels, test fixtures, and local development workflow.

## Overview and Architecture

The dashboard serves as the visualization layer for telemetry data stored in Cloudflare D1 via the ingest worker [`telemetry-worker/src/index.ts`](). It queries daily rollups (`daily_*`), `machine_days`, and `machine_first_seen` directly rather than scanning raw event streams, maintaining high performance and isolating database resource contention [telemetry-dashboard/src/api.ts:5-10](), [telemetry-dashboard/README.md:51-57]().

```mermaid
graph TD
    subgraph "IngestPipeline"
        Client["CLI/MCPClient"] -->|"POST /v1/events"| Worker["telemetry-worker/src/index.ts"]
        Worker -->|"d1.batch()"| DB[(("Cloudflare D1"))]
        Cron["rollup.ts runNightly()"] -->|"Aggregates"| DB
    end
    subgraph "DashboardServer"
        Browser["DashboardUI app.js"] -->|"GET /api/*"| IndexTS["telemetry-dashboard/src/index.ts"]
        IndexTS -->|"Auth Check"| AuthTS["telemetry-dashboard/src/auth.ts"]
        AuthTS -->|"Forward Valid"| ApiTS["telemetry-dashboard/src/api.ts"]
        ApiTS -->|"SQL Select"| DB
    end

    classDef code font-family:monospace;
    class Worker,IndexTS,AuthTS,ApiTS code;
```
**Sources:** [docs/design/telemetry.md:1-6](), [telemetry-worker/src/index.ts:1-18](), [telemetry-dashboard/src/api.ts:5-14]()

## Authentication Mechanism

Administrative access is protected by a lightweight shared-password session mechanism implemented directly in the Cloudflare Worker [telemetry-dashboard/README.md:3-8]().

### Key Security Properties
- **Constant-Time Comparison**: Passwords are verified using SHA-256 digests and timing-safe equal checks to prevent side-channel timing leaks [telemetry-dashboard/README.md:84-85]().
- **HMAC-Signed Cookies**: Sessions are stored in `cg_admin_session` cookies containing a signed assertion (`base64url(payload).base64url(HMAC-SHA256)`). There is no server-side session store [telemetry-dashboard/README.md:86-87]().
- **Revocation**: The session payload embeds a password fingerprint; rotating `ADMIN_PASSWORD` instantly invalidates all issued cookies [telemetry-dashboard/README.md:90-91]().
- **Rate Limiting**: Login endpoints cap attempts per IP address using transient memory limits [telemetry-dashboard/README.md:92-94]().

**Sources:** [telemetry-dashboard/README.md:82-94]()

## API Endpoints

The dashboard backend exposes a read-only JSON API under `/api/*`, all governed by the date range parameters `?from=YYYY-MM-DD&to=YYYY-MM-DD` [telemetry-dashboard/README.md:34-39](). Parameters are strictly validated against closed sets of supported dimensions and metrics to prevent arbitrary query injection [telemetry-dashboard/src/api.ts:14-17]().

| Endpoint | Description | Cache Policy |
| :--- | :--- | :--- |
| `/api/meta` | Data freshness, latest rollup day, and stall indicators. | Private, max-age=60 |
| `/api/summary` | Aggregate metrics (production users, active/new machines, tool calls). | Private, max-age=300 [telemetry-dashboard/src/api.ts:48](), [telemetry-dashboard/README.md:44]() |
| `/api/timeseries` | Dense daily points for metric series (installs, tool calls, duration buckets). | Private, max-age=300 [telemetry-dashboard/src/api.ts:48](), [telemetry-dashboard/README.md:45]() |
| `/api/breakdown` | Dimension slices (`os`, `arch`, `version`, `language`, `target`, `name`, etc.). | Private, max-age=300 [telemetry-dashboard/src/api.ts:48](), [telemetry-dashboard/README.md:46]() |
| `/api/activation` | Funnel metrics mapping install events to first-index activation windows. | Private, max-age=300 [telemetry-dashboard/src/api.ts:48](), [telemetry-dashboard/README.md:47]() |
| `/api/retention` | Day 0–14 cohort retention curves. | Private, max-age=300 [telemetry-dashboard/src/api.ts:48](), [telemetry-dashboard/README.md:48]() |
| `/api/health` | Liveness check and latest event/rollup markers. | `no-store` [telemetry-dashboard/scripts/smoke-api.sh:91-92](), [telemetry-dashboard/README.md:49]() |

**Sources:** [telemetry-dashboard/README.md:41-49](), [telemetry-dashboard/src/api.ts:48-55]()

## Chart Panels and Fixtures

The dashboard frontend [`telemetry-dashboard/public/app.js`]() coordinates a grid of chart panels that fetch data independently [telemetry-dashboard/public/app.js:1-19](). To facilitate local validation and testing, a comprehensive fixture defines deterministic test datasets representing 12 machines across 10 days [telemetry-dashboard/scripts/fixture.sql:1-32]().

```mermaid
graph TD
    subgraph "FrontendUI"
        AppJS["telemetry-dashboard/public/app.js"] -->|"fetch()"| ApiTS["telemetry-dashboard/src/api.ts"]
        ApiTS -->|"Query daily_*"| Database[(("D1 Database"))]
    end
    subgraph "FixtureValidation"
        SeedSQL["telemetry-dashboard/scripts/fixture.sql"] -->|"Seed Local DB"| Database
        SmokeScript["telemetry-dashboard/scripts/smoke-api.sh"] -->|"Assert Expected vs Actual"| AppJS
    end

    classDef code font-family:monospace;
    class AppJS,ApiTS,SeedSQL,SmokeScript code;
```
**Sources:** [telemetry-dashboard/public/app.js:1-22](), [telemetry-dashboard/scripts/fixture.sql:1-12](), [telemetry-dashboard/scripts/smoke-api.sh:1-10]()

## Local Development Workflow and Smoke Testing

Developers run the dashboard locally using Wrangler with isolated D1 database bindings [telemetry-dashboard/README.md:95-109](). Automated test suites verify both API invariants and end-to-end integration:
- `npm run seed`: Applies `telemetry-dashboard/scripts/fixture.sql` to the local wrangler state [telemetry-dashboard/scripts/fixture.sql:5-11]().
- `./scripts/smoke-api.sh`: Starts a local wrangler instance, authenticates against the fixture, and asserts expected metric totals against [`telemetry-dashboard/scripts/smoke-api.sh`]().
- `./scripts/smoke-cutover.sh`: Validates the complete pipeline from ingest worker through nightly rollups to dashboard API endpoints [telemetry-worker/scripts/smoke-cutover.sh:1-14]().

**Sources:** [telemetry-dashboard/README.md:95-110](), [telemetry-dashboard/scripts/smoke-api.sh:1-15](), [telemetry-worker/scripts/smoke-cutover.sh:1-18]()

## System-to-Code Mappings

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N1["DashboardAuthentication"]
        N2["AnalyticsAPIEndpoints"]
        N3["ChartDataAggregation"]
        N4["TestFixtureDefinitions"]
    end

    subgraph "CodeEntitySpace"
        N1 --> C1["telemetry-dashboard/src/auth.ts"]
        N2 --> C2["telemetry-dashboard/src/index.ts"]
        N3 --> C3["telemetry-dashboard/src/api.ts"]
        N4 --> C4["telemetry-dashboard/scripts/fixture.sql"]
    end

    classDef code font-family:monospace;
    class C1,C2,C3,C4 code;
```
**Sources:** [telemetry-dashboard/src/auth.ts:1-20](), [telemetry-dashboard/src/api.ts:1-30](), [telemetry-dashboard/scripts/fixture.sql:1-15]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["FrontendDashboardApp"]
        NL2["IngestWorkerValidation"]
        NL3["NightlyRollupCron"]
        NL4["CutoverIntegrationPipeline"]
    end

    subgraph "CodeEntitySpace"
        NL1 --> CE1["telemetry-dashboard/public/app.js"]
        NL2 --> CE2["telemetry-worker/src/index.ts"]
        NL3 --> CE3["telemetry-worker/src/rollup.ts"]
        NL4 --> CE4["telemetry-worker/scripts/smoke-cutover.sh"]
    end

    classDef code font-family:monospace;
    class CE1,CE2,CE3,CE4 code;
```
**Sources:** [telemetry-dashboard/public/app.js:1-25](), [telemetry-worker/src/index.ts:1-20](), [telemetry-worker/scripts/smoke-cutover.sh:1-20]()

---

# Page: Client Telemetry Collector

# Client Telemetry Collector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TELEMETRY.md](TELEMETRY.md)
- [__tests__/installer-targets.test.ts](__tests__/installer-targets.test.ts)
- [__tests__/installer.test.ts](__tests__/installer.test.ts)
- [__tests__/serve-no-telemetry.test.ts](__tests__/serve-no-telemetry.test.ts)
- [__tests__/telemetry.test.ts](__tests__/telemetry.test.ts)
- [docs/design/telemetry.md](docs/design/telemetry.md)
- [src/installer/config-writer.ts](src/installer/config-writer.ts)
- [src/installer/index.ts](src/installer/index.ts)
- [src/installer/instructions-template.ts](src/installer/instructions-template.ts)
- [src/installer/targets/claude.ts](src/installer/targets/claude.ts)
- [src/installer/targets/codex.ts](src/installer/targets/codex.ts)
- [src/installer/targets/gemini.ts](src/installer/targets/gemini.ts)
- [src/installer/targets/hermes.ts](src/installer/targets/hermes.ts)
- [src/installer/targets/opencode.ts](src/installer/targets/opencode.ts)
- [src/installer/targets/registry.ts](src/installer/targets/registry.ts)
- [src/installer/targets/shared.ts](src/installer/targets/shared.ts)
- [src/installer/targets/types.ts](src/installer/targets/types.ts)
- [telemetry-dashboard/README.md](telemetry-dashboard/README.md)
- [telemetry-dashboard/public/app.js](telemetry-dashboard/public/app.js)
- [telemetry-dashboard/scripts/fixture.sql](telemetry-dashboard/scripts/fixture.sql)
- [telemetry-dashboard/scripts/smoke-api.sh](telemetry-dashboard/scripts/smoke-api.sh)
- [telemetry-dashboard/src/api.ts](telemetry-dashboard/src/api.ts)
- [telemetry-worker/README.md](telemetry-worker/README.md)
- [telemetry-worker/scripts/smoke-cutover.sh](telemetry-worker/scripts/smoke-cutover.sh)
- [telemetry-worker/scripts/smoke-ingest.sh](telemetry-worker/scripts/smoke-ingest.sh)
- [telemetry-worker/scripts/smoke-rollup.sh](telemetry-worker/scripts/smoke-rollup.sh)
- [telemetry-worker/src/index.ts](telemetry-worker/src/index.ts)

</details>



## Purpose and Scope

The `src/telemetry/` module implements CodeGraph's client-side telemetry collection layer [src/telemetry/index.ts:1-](). Its primary objective is to capture anonymous usage statistics—such as command execution counts, language presence during indexing, active agent integrations, prompt hook decision funnels, and lifecycle events—while strictly adhering to a privacy-by-default design model [TELEMETRY.md:3-6](). 

This page documents the internal mechanics of the telemetry collector, including core runtime invariants, the precedence hierarchy for consent and opt-out mechanisms (`CODEGRAPH_TELEMETRY` and `DO_NOT_TRACK`), envelope and event schemas (including Claude Code prompt hook telemetry), and the local daily aggregation/coalescing pipeline.

Sources: [TELEMETRY.md:1-9](), [src/telemetry/index.ts:1-24](), [docs/design/telemetry.md:1-8]()

---

## Architectural Invariants

The `Telemetry` class operates under four strict runtime invariants implemented in `src/telemetry/index.ts`:

1. **Synchronous Exit Appends & Opportunistic Networking**: Usage metrics are aggregated in memory. Disk writes occur via a compact synchronous append when the process exits (ensuring compatibility with `process.exit()` where `beforeExit` hooks are bypassed). Network transmits occur opportunistically on startup of long-running processes, via daemon intervals, or bounded awaits during CLI initialization [src/telemetry/index.ts:8-12]().
2. **Zero Stdout Pollution**: Standard output (`stdout`) is strictly reserved for the MCP protocol channel. All notices, warnings, and debug logs originating from telemetry are routed exclusively to standard error (`stderr`) [src/telemetry/index.ts:13-14]().
3. **Off is Off**: When disabled, the collector records no events, opens no network sockets, and transmits no pings. Disabling telemetry immediately purges any buffered or unsent data queues [src/telemetry/index.ts:15-17]().
4. **Fail-Silent Behavior**: Network timeouts, down endpoints, or full disk states result in silent abandonment of the operation. Telemetry never enters retry loops or surfaces errors to the user or AI agent [src/telemetry/index.ts:18-19]().

Sources: [src/telemetry/index.ts:1-23](), [docs/design/telemetry.md:39-53]()

---

## Consent Hierarchy and Opt-Out Mechanism

CodeGraph evaluates telemetry consent by checking environment variables and persistent configuration files in a strict precedence order. This logic is exposed through `Telemetry.getStatus()` [src/telemetry/index.ts:97-103]() and tested in `__tests__/telemetry.test.ts` [__tests__/telemetry.test.ts:54-81]().

Title: Consent Evaluation State Machine (`Telemetry.getStatus`)
```mermaid
graph TD
    Start[""Telemetry.getStatus()""] --> CheckDNT[""process.env.DO_NOT_TRACK === '1'?""]
    CheckDNT -->|Yes| OffDNT[""Return { enabled: false, decidedBy: 'DO_NOT_TRACK' }""]
    CheckDNT -->|No| CheckEnv[""process.env.CODEGRAPH_TELEMETRY set?""]
    CheckEnv -->|Equals '0'| OffEnv[""Return { enabled: false, decidedBy: 'CODEGRAPH_TELEMETRY' }""]
    CheckEnv -->|Equals '1'| OnEnv[""Return { enabled: true, decidedBy: 'CODEGRAPH_TELEMETRY' }""]
    CheckEnv -->|Unset| CheckConfig[""fs.readFileSync(~/.codegraph/telemetry.json)""]
    CheckConfig -->|File Exists| ConfigState[""Return { enabled: config.enabled, decidedBy: 'config' }""]
    CheckConfig -->|Missing| DefaultState[""Return { enabled: true, decidedBy: 'default' }""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Start,CheckDNT,CheckEnv,CheckConfig default;
```
*Figure 1: Consent evaluation order spanning environment variables and configuration files in `Telemetry.getStatus()` [src/telemetry/index.ts:97-103]().*

Sources: [TELEMETRY.md:12-37](), [src/telemetry/index.ts:89-103](), [__tests__/telemetry.test.ts:54-81]()

---

## Event Types and Envelope Schema

Every telemetry payload sent to `https://telemetry.getcodegraph.com/v1/events` [src/telemetry/index.ts:30]() consists of a standardized envelope paired with one of four event types [TELEMETRY.md:45-71]().

### Envelope Properties
- `machine_id`: A random UUID minted on the first transmission, stored in `~/.codegraph/telemetry.json` [TELEMETRY.md:49,94]().
- `codegraph_version`: Current semantic version string of the package [TELEMETRY.md:50]().
- `os` / `arch`: Platform identifiers from Node's `os` module [TELEMETRY.md:51]().
- `node_major`: Major Node.js runtime version [TELEMETRY.md:52]().
- `ci`: Boolean flag indicating whether the `CI` environment variable was detected [TELEMETRY.md:53]().
- `schema_version`: Pinned integer version (currently `2`, reflecting removal of redundant SQLite backend fields) [TELEMETRY.md:54](), [src/telemetry/index.ts:33-36]().

### Event Payloads
1. **`install`**: Emitted during `codegraph install` [TELEMETRY.md:58](). Includes targeted agents (`["claude", "cursor", ...]`), installation scope (`global` vs `local`), and install kind (`fresh`, `upgrade`, `rerun`).
2. **`index`**: Emitted when an index or re-index completes via `recordIndexEvent` [src/telemetry/index.ts:66-82](). Contains language names present, along with coarse buckets for file count (`bucketFileCount`) and duration (`bucketDuration`) [TELEMETRY.md:61-63](), [src/telemetry/index.ts:47-59]().
3. **`usage_rollup`**: Aggregated daily lines per tool/command name, call count, error count, and MCP client metadata (`cn`, `cv`) [src/telemetry/index.ts:106-114](). Additionally, the Claude Code prompt hook records its gate decision outcomes as `cli_command` counters named `prompt-hook-gate-<outcome>` (e.g., `high-keyword`, `high-token`, `medium-segment`, `nudge-projects`, `noop-shape`, `noop-no-index`, `noop-unverified`, `noop-explore-keyword`, `noop-explore-token`, `noop-vocab-empty`), capturing evaluation telemetry without ever reading prompt content [docs/design/telemetry.md:79-91]().
4. **`uninstall`**: Emitted when `codegraph uninstall` or `uninit` runs, tracking removed agent targets [TELEMETRY.md:71]().

Sources: [TELEMETRY.md:43-71](), [src/telemetry/index.ts:33-82](), [docs/design/telemetry.md:75-93]()

---

## Data Flow and Local Aggregation

To prevent high-volume tracking of individual operations, `src/telemetry/index.ts` aggregates usage metrics locally into daily rollups. Only completed UTC days are transmitted [src/telemetry/index.ts:21-22]().

Title: Telemetry Aggregation and Transmission Pipeline (`src/telemetry/index.ts`)
```mermaid
graph TD
    Record[""recordUsage() or recordLifecycle()""] --> CheckConsent[""Telemetry.isEnabled()""]
    CheckConsent -->|Disabled| Drop[""Drop Event""]
    CheckConsent -->|Enabled| MemoryBuffer[""Buffer in Memory""]
    MemoryBuffer --> ProcessExit[""Process Exit or Flush Trigger""]
    ProcessExit --> Coalesce[""coalesceLines() in src/telemetry/index.ts""]
    Coalesce --> Persist[""Append to telemetry-queue.jsonl""]
    Persist --> CheckCompleted[""Filter for Completed UTC Days Only""]
    CheckCompleted --> SendHTTP[""HTTP POST to telemetry.getcodegraph.com""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Record,CheckConsent,MemoryBuffer,Coalesce,Persist,SendHTTP default;
```
*Figure 2: Data flow pipeline from local recording to ingestion via `coalesceLines()` [src/telemetry/index.ts:133-153]() and `flushNow()`.*

Sources: [TELEMETRY.md:72-74](), [src/telemetry/index.ts:133-168](), [__tests__/telemetry.test.ts:156-172]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [__tests__/compile-cache-missing-drive.test.ts](__tests__/compile-cache-missing-drive.test.ts)
- [__tests__/daemon-client-liveness.test.ts](__tests__/daemon-client-liveness.test.ts)
- [__tests__/extraction.test.ts](__tests__/extraction.test.ts)
- [__tests__/kernel-grammar-parity.test.ts](__tests__/kernel-grammar-parity.test.ts)
- [__tests__/kernel-scaffold.test.ts](__tests__/kernel-scaffold.test.ts)
- [__tests__/mcp-daemon.test.ts](__tests__/mcp-daemon.test.ts)
- [__tests__/mcp-index-version-warning.test.ts](__tests__/mcp-index-version-warning.test.ts)
- [__tests__/mcp-initialize.test.ts](__tests__/mcp-initialize.test.ts)
- [__tests__/mcp-tool-call-arguments.test.ts](__tests__/mcp-tool-call-arguments.test.ts)
- [__tests__/proxy-liveness-watchdog.test.ts](__tests__/proxy-liveness-watchdog.test.ts)
- [__tests__/proxy-shutdown.test.ts](__tests__/proxy-shutdown.test.ts)
- [__tests__/resolution.test.ts](__tests__/resolution.test.ts)
- [__tests__/resolver-pool-pipeline.test.ts](__tests__/resolver-pool-pipeline.test.ts)
- [__tests__/resolver-pool-sizing.test.ts](__tests__/resolver-pool-sizing.test.ts)
- [__tests__/wal-deferral.test.ts](__tests__/wal-deferral.test.ts)
- [codegraph-kernel/Cargo.lock](codegraph-kernel/Cargo.lock)
- [codegraph-kernel/Cargo.toml](codegraph-kernel/Cargo.toml)
- [codegraph-kernel/src/langs.rs](codegraph-kernel/src/langs.rs)
- [codegraph-kernel/src/lib.rs](codegraph-kernel/src/lib.rs)
- [docs/design/rust-kernel-migration-plan.md](docs/design/rust-kernel-migration-plan.md)
- [scripts/kernel-parity.mjs](scripts/kernel-parity.mjs)
- [src/compile-cache.ts](src/compile-cache.ts)
- [src/db/index.ts](src/db/index.ts)
- [src/db/wal-valve.ts](src/db/wal-valve.ts)
- [src/extraction/kernel/index.ts](src/extraction/kernel/index.ts)
- [src/extraction/store-worker.ts](src/extraction/store-worker.ts)
- [src/extraction/store-writer.ts](src/extraction/store-writer.ts)
- [src/extraction/tree-sitter.ts](src/extraction/tree-sitter.ts)
- [src/mcp/daemon.ts](src/mcp/daemon.ts)
- [src/mcp/engine.ts](src/mcp/engine.ts)
- [src/mcp/index-version-warning.ts](src/mcp/index-version-warning.ts)
- [src/mcp/index.ts](src/mcp/index.ts)
- [src/mcp/proxy.ts](src/mcp/proxy.ts)
- [src/mcp/session.ts](src/mcp/session.ts)
- [src/resolution/import-resolver.ts](src/resolution/import-resolver.ts)
- [src/resolution/index.ts](src/resolution/index.ts)
- [src/resolution/memory-budget.ts](src/resolution/memory-budget.ts)
- [src/resolution/name-matcher.ts](src/resolution/name-matcher.ts)
- [src/resolution/resolver-pool.ts](src/resolution/resolver-pool.ts)
- [src/resolution/resolver-worker.ts](src/resolution/resolver-worker.ts)
- [src/resolution/types.ts](src/resolution/types.ts)

</details>



This page defines codebase-specific terms, domain concepts, jargon, and abbreviations used throughout the CodeGraph system. It serves as a comprehensive reference for terminology found in the source code, database schemas, and documentation.

---

## Core Entities and Data Model

### Node
A **Node** represents a discrete code symbol extracted from source files, such as a function, class, interface, method, struct, or file.
*   **Implementation**: Defined by the `Node` interface in [src/types.ts:132-201]().
*   **Key Attributes**: Includes a unique `id` (hash combining file path, kind, name, and line), `kind`, `name`, `qualifiedName`, and location coordinates (`startLine`, `startColumn`, `endLine`, `endColumn`) [src/types.ts:134-161]().

### Edge
An **Edge** represents a directed relationship between two nodes in the knowledge graph.
*   **Implementation**: Defined by the `Edge` interface in [src/types.ts:206-227]().
*   **Kinds**: Relationships include `contains`, `calls`, `imports`, `extends`, `implements`, and `type_of` [src/types.ts:57-70]().
*   **Provenance**: Tracks how an edge was generated or verified (e.g., precise import mapping, exact name match, or heuristic synthesis) [src/types.ts:226]().

### Unresolved Reference
An **Unresolved Reference** is a symbol reference extracted from code during parsing that has not yet been bound to a target node ID.
*   **Implementation**: Defined by the `UnresolvedRef` interface in [src/resolution/types.ts:12-35]().
*   **Purpose**: Enables parallel, file-level extraction without requiring the entire project graph or all symbols to be loaded in memory simultaneously.

Sources:
* [src/types.ts:132-227]()
* [src/resolution/types.ts:12-35]()

---

## Node and Edge Kinds

### Node Kinds
Symbols are categorized into specific types defined in `NODE_KINDS` [src/types.ts:22-46]().
*   **Container Kinds**: Parent symbols that encapsulate other nodes, such as `class`, `struct`, `interface`, `trait`, `protocol`, `enum`, `namespace`, and `module` [src/types.ts:25-36]().
*   **Specialized Kinds**: Includes `route` (web endpoints), `component` (UI elements), `type_alias`, and `file` [src/types.ts:38-44]().

### Edge Kinds
Edges define the semantics of code interactions [src/types.ts:57-70]().
*   `contains`: Parent-child containment (e.g., file contains a class, class contains a method) [src/types.ts:58]().
*   `calls`: Function or method invocation [src/types.ts:59]().
*   `imports`: Module or file dependency [src/types.ts:60]().
*   `extends` / `implements`: Inheritance and interface realization relationships [src/types.ts:61-62]().

Sources:
* [src/types.ts:22-70]()

---

## Resolution and Matching Jargon

### Ambiguous Name Ceiling
To prevent performance degradation in large codebases with thousands of identically-named definitions (such as vendored themes or third-party UI component libraries), fuzzy name matching declines to score symbols defined more times than `AMBIGUOUS_NAME_CEILING` (default: 500) [src/resolution/name-matcher.ts:32-49]().
*   **Configuration**: Tunable via the `CODEGRAPH_AMBIGUOUS_NAME_CEILING` environment variable [src/resolution/name-matcher.ts:50-56]().

### Provenance
Metadata attached to edges or resolution results recording the exact strategy or mechanism that established a relationship (e.g., `exact-match`, `import`, `qualified-name`, `framework`, or `fuzzy`) [src/resolution/types.ts:48]().

### Deferral
The mechanism by which complex type inference or chained-method resolutions (such as fluent API builder patterns or deep type parameter bounds) are postponed to a secondary resolution pass after all primary declarations and basic imports are loaded into the graph [src/resolution/index.ts:95-100]().

### Buffer Contract v1
The binary wire protocol and memory layout used by the native Rust extraction kernel (`codegraph-kernel`) to pass extracted nodes, edges, and parse buffers across the FFI boundary to Node.js via `napi-rs`.

### Brace Scopes
A lightweight structural scanner used during C/C++ parsing and macro expansion that tracks block boundaries (`{` and `}`) to resolve out-of-line method definitions and member scoping without performing heavy AST re-allocations [src/extraction/tree-sitter.ts:24-25]().

### Segment Vocab
The tokenization and vocabulary dictionary used for identifier segmentation (splitting camelCase, snake_case, and kebab-case identifiers into discrete searchable tokens for SQLite FTS5 searches).

Diagram: Natural Language Space to Code Entity Space Resolution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery[""Find the implementation of user login""]
    end

    subgraph "ContextOrchestration"
        NS[""extractQueryPaths()""]
        QB[""QueryBuilder.searchNodes()""]
    end

    subgraph "CodeEntitySpace"
        NodeTable[""Node""]
        Matcher[""matchReference()""]
        Resolver[""ReferenceResolver""]
    end

    UserQuery --> NS
    NS --> QB
    QB --> NodeTable
    NodeTable --> Matcher
    Matcher --> Resolver
```
Sources: [src/types.ts:132-201](), [src/resolution/index.ts:1-10]()

Sources:
* [src/resolution/name-matcher.ts:32-56]()
* [src/extraction/tree-sitter.ts:24-25]()
* [src/resolution/types.ts:40-50]()

---

## Architectural and Operational Concepts

### Explore Budget
An adaptive numeric budget calculated by the context builder that determines the maximum recommended number of tool explorations or subgraph expansions for a given agent task, preventing token exhaustion and infinite context loops.

### Writer Lock
A file-system-level mutual exclusion lock placed inside the `.codegraph/` directory to prevent concurrent write operations and race conditions across multiple processes (e.g., CLI commands, background MCP servers, auto-sync file watchers, and Git hooks) [src/mcp/index.ts:54-61]().

### Daemon, Proxy, and Direct Modes
*   **Direct Mode**: One process serves one MCP client over stdio directly without a background daemon [src/mcp/index.ts:18-21]().
*   **Daemon Mode**: A detached background process that serves multiple proxy clients over a Unix-domain socket or named pipe, sharing a single CodeGraph instance and SQLite handle [src/mcp/index.ts:25-29]().
*   **Proxy Mode**: A thin stdio-to-socket piping layer that allows MCP hosts to talk securely to the shared background daemon [src/mcp/proxy.ts:7-19]().

### WAL Valve
A checkpoint management configuration that controls SQLite Write-Ahead Log (WAL) flushing thresholds, journal size limits (`journal_size_limit`), and page cache allocations during heavy bulk-indexing operations [src/db/index.ts:36-51]().

### Framework Resolvers
A pluggable system of language-specific and framework-aware matchers that inspect routing annotations and dependency structures (e.g., Express, Next.js, NestJS, Spring, Laravel, Rails) to synthesize connection edges between URLs/routes and handler functions [src/resolution/index.ts:52-53]().

### Synthesizers
Heuristic rule engines (Dispatch and Callback Synthesizers) that infer control flow and callback relationships for dynamic dispatch patterns, such as event emitters, framework event buses, function-pointer tables, and UI render bridges [src/resolution/index.ts:54]().

Diagram: Extraction Pipeline Architecture and Kernel Wire Contract
```mermaid
graph TD
    SourceFile[""SourceFile""] --> DetectLang[""detectLanguage()""]
    DetectLang --> NativeKernel[""codegraph-kernel""]
    NativeKernel --> BufferContractV1[""BufferContractV1""]
    BufferContractV1 --> StoreWriter[""StoreWriter""]
```
Sources: [src/extraction/tree-sitter.ts:40-41](), [src/extraction/store-writer.ts]()

Sources:
* [src/mcp/index.ts:17-61]()
* [src/mcp/proxy.ts:7-19]()
* [src/db/index.ts:36-51]()
* [src/resolution/index.ts:52-54]()

---

## Telemetry and Viewer Concepts

### Telemetry Terms
*   **Opt-out Collector**: First-party telemetry client that records anonymous CLI usage metrics while respecting opt-out mechanisms like `CODEGRAPH_TELEMETRY=0` or `CODEGRAPH_SERVER_MCP_NO_TELEMETRY` [CHANGELOG.md:40]().
*   **Ingest Worker**: Cloudflare Worker endpoint (`telemetry.getcodegraph.com`) responsible for validating event schemas and storing anonymized telemetry in a D1 database with automatic retention rollups.

### Viewer Steps and Screens
*   **Steps Model**: A graph visualization construct used by the local web UI (`codegraph ui` / `ui/`) that linearizes complex execution flows and branch guards into chronological or logical navigation steps.
*   **Screens Model**: UI visualization abstraction representing screen-level or route-level component trees mapped from front-end framework routes to underlying data models.

Sources:
* [CHANGELOG.md:38-40]()