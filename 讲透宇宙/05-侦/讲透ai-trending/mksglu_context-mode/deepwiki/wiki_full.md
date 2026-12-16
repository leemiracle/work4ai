# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [web/context-saving.html](web/context-saving.html)
- [web/index.html](web/index.html)
- [web/insight.html](web/insight.html)
- [web/og/context-saving-og.html](web/og/context-saving-og.html)
- [web/og/master-og.html](web/og/master-og.html)
- [web/og/oss-og.html](web/og/oss-og.html)

</details>



**Purpose**: This page introduces context-mode as an MCP (Model Context Protocol) plugin that achieves 94-99% context window savings through three architectural pillars: sandboxed code execution, FTS5-based knowledge management, and session continuity. It provides a high-level map of the system architecture and explains how components work together across 17 supported AI platforms. [package.json:5](), [README.md:40-43]()

**Scope**: This page covers the conceptual architecture and system-wide design decisions. For installation instructions, see **Getting Started**. For detailed explanations of individual subsystems, see **Core Concepts**, **MCP Tools**, **Hook System**, and **Platform Adapters**.

---

## The Context Window Problem

AI coding assistants face a dual challenge:

1. **Context Flooding**: Every tool call dumps raw data into the conversation context. A Playwright snapshot consumes 56 KB, GitHub issues consume 59 KB, and access logs consume 45 KB. After 30 minutes of work, 40% of the context window is filled with tool output rather than actual code and conversation. [README.md:32-35]()

2. **State Loss on Compaction**: When the context window fills, the agent compacts the conversation by dropping older messages. This process erases working memory—which files were being edited, what tasks are in progress, what errors were resolved, and what the user last requested. [README.md:32-35]()

Context-mode addresses both problems: it keeps raw data out of the context window through sandboxed execution and intent-driven filtering, and preserves session state through event capture and priority-tiered snapshots. [README.md:36-43]()

**Sources**: [README.md:32-43](), [package.json:5]()

---

## What is Context-Mode

Context-mode is an MCP server implemented in TypeScript that provides specialized tools for AI coding assistants. It runs as a subprocess alongside the AI platform (Claude Code, Gemini CLI, VS Code Copilot, Cursor, OpenCode, etc.) and exposes tools through the Model Context Protocol standard. [package.json:2-5](), [docs/platform-support.md:35-37]()

The system operates through three mechanisms:

| Mechanism | Implementation | Context Savings |
|-----------|---------------|-----------------|
| **Sandboxed Execution** | `PolyglotExecutor` spawns isolated subprocesses for 12 languages. Only result enters context. | 56 KB → 299 B (99%) |
| **Knowledge Base** | `ContentStore` indexes content into SQLite FTS5 with BM25 ranking. | 60 KB → 40 B (99%) |
| **Session Continuity** | `SessionDB` captures events in persistent storage. Snapshots restore state. | Prevents 100% state loss |

**Sources**: [package.json:2-5](), [README.md:40-43](), [docs/platform-support.md:7-13]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "AI Platform Layer (17+ Adapters)"
        CLAUDE["Claude Code"]
        GEMINI["Gemini CLI"]
        CURSOR["Cursor"]
        OPENCODE["OpenCode"]
        OTHERS["13+ Other Platforms"]
    end
    
    subgraph "MCP Server [src/server.ts]"
        SERVER["McpServer<br/>Tools registered via SDK"]
        TOOLS["Tool Handlers<br/>ctx_execute<br/>ctx_index<br/>ctx_search<br/>ctx_batch_execute"]
    end
    
    subgraph "Hook Lifecycle [hooks/]"
        PRETOOL["PreToolUse Hook<br/>Routing Enforcement"]
        POSTTOOL["PostToolUse Hook<br/>Event Extraction"]
        PRECOMPACT["PreCompact Hook<br/>Snapshot Building"]
        SESSIONSTART["SessionStart Hook<br/>Directive Injection"]
    end
    
    subgraph "Core Execution [src/]"
        EXECUTOR["PolyglotExecutor<br/>12 language runtimes"]
        SECURITY["Security Logic<br/>Deny-only Firewall"]
    end
    
    subgraph "Storage Layer [src/]"
        STORE["ContentStore<br/>FTS5 Knowledge Base"]
        SESSION["SessionDB<br/>Persistent SQLite events"]
    end
    
    subgraph "Platform Abstraction [src/adapters/]"
        DETECT["detectPlatform()<br/>ENV & CWD detection"]
        ADAPTERS["HookAdapter implementations<br/>BaseAdapter<br/>ClaudeCodeAdapter"]
    end
    
    CLAUDE & GEMINI & CURSOR & OTHERS --> PRETOOL
    
    PRETOOL --> TOOLS
    TOOLS --> EXECUTOR
    TOOLS --> STORE
    
    EXECUTOR --> SECURITY
    
    TOOLS --> POSTTOOL
    POSTTOOL --> SESSION
    
    PRECOMPACT --> SESSION
    SESSIONSTART --> SESSION
    
    SERVER --> DETECT
    DETECT --> ADAPTERS
```

**Diagram: System Architecture and Data Flow**

The MCP server ([package.json:65]()) registers tools and communicates via stdio. The hook lifecycle intercepts tool calls to enforce routing and capture events. Core execution happens in the polyglot executor with security checks from the security bundle ([package.json:85]()). Storage is split between the ephemeral knowledge base and the persistent `SessionDB` for continuity ([package.json:85]()).

**Sources**: [package.json:85](), [docs/platform-support.md:7-15](), [README.md:40-43]()

---

## Three Core Pillars

### 1. Sandboxed Execution (Think in Code)

The system encourages the "Think in Code" paradigm: instead of reading 50 files to count functions, the agent writes a script that performs the analysis and logs only the result. [README.md:42-43](). The execution engine supports 12 languages including JavaScript, Python, Rust, and Go. [package.json:5]().

```mermaid
graph LR
    TOOL["ctx_execute"]
    EXEC["PolyglotExecutor.execute()"]
    RUNTIME["Runtime Detection<br/>(Bun/Node/Python/etc)"]
    PROC["Sandboxed Child Process"]
    TRUNC["Smart Truncation<br/>Byte instrumentation"]
    
    TOOL --> EXEC
    EXEC --> RUNTIME
    RUNTIME --> PROC
    PROC --> TRUNC
    TRUNC -->|"stdout"| CONTEXT["Agent Context"]
```

**Diagram: Execution Pipeline**

**Sources**: [README.md:42-49](), [package.json:5](), [docs/platform-support.md:38-46]()

---

### 2. Knowledge Base (FTS5)

SQLite FTS5 (Full-Text Search 5) provides fast text search with BM25 ranking. The system uses a multi-layer search fallback including Porter stemming, Trigram substrings, and Fuzzy matching with RRF fusion. [package.json:21-22](), [README.md:41]().

```mermaid
graph TB
    INPUT["Content Input<br/>(Markdown/JSON/Text)"]
    CHUNK["Chunking Strategy<br/>(Intent-driven)"]
    FTS5["SQLite FTS5 Store"]
    QUERY["ctx_search"]
    RANK["BM25 + RRF Ranking"]
    
    INPUT --> CHUNK
    CHUNK --> FTS5
    QUERY --> FTS5
    FTS5 --> RANK
```

**Diagram: Knowledge Base Architecture**

**Sources**: [package.json:21-22](), [README.md:41]()

---

### 3. Session Continuity

Session continuity enables agents to survive context window compaction. Every file edit, git operation, and task is tracked in SQLite. When the conversation compacts, a ~2KB XML resume snapshot is built from the `SessionDB` to restore the agent's state. [README.md:41]().

```mermaid
sequenceDiagram
    participant Agent
    participant Hooks as "Hook Dispatcher"
    participant SessionDB as "SessionDB (SQLite)"
    
    Agent->>Hooks: "Tool Call (ctx_execute)"
    Hooks->>SessionDB: "Capture Event (Priority P1-P4)"
    Note over Agent: Context Compaction Triggered
    Hooks->>SessionDB: "Build Snapshot (2KB XML)"
    Hooks->>Agent: "Inject Resume Directive"
```

**Diagram: Session Continuity Lifecycle**

**Sources**: [README.md:41](), [docs/platform-support.md:38-41](), [package.json:85]()

---

## Platform Integration

Context-mode supports 17+ client platforms across three hook paradigms. [docs/platform-support.md:7-13]().

| Paradigm | Platforms | Implementation |
|----------|-----------|----------------|
| **JSON stdin/stdout** | Claude Code, Gemini CLI, Cursor, etc. | Intercepts stdio streams |
| **TS Plugin** | OpenCode, KiloCode, OpenClaw | In-process TypeScript plugin |
| **MCP-only** | Zed, Pi, OMP | Standard MCP tools only |

**Sources**: [docs/platform-support.md:7-13](), [package.json:30-49]()

---

## Tool Summary

Context-mode provides a suite of MCP tools designed to protect the context window:

| Tool Name | Purpose |
|-----------|---------|
| `ctx_batch_execute` | Primary tool: replaces multiple execute/search calls with one round trip |
| `ctx_execute` | Sandboxed code execution in 12 languages |
| `ctx_execute_file` | Process files without loading content into context |
| `ctx_index` | Chunk and index content into the FTS5 knowledge base |
| `ctx_search` | 3-layer search (Porter, Trigram, Fuzzy) with BM25 ranking |
| `ctx_fetch_and_index` | Fetch URLs with HTML-to-Markdown conversion and auto-indexing |
| `ctx_stats` | Report context savings and byte accounting |
| `ctx_doctor` | Diagnostic tool for runtimes, hooks, and FTS5 |
| `ctx_upgrade` | In-place upgrade for the global plugin and hooks |

**Sources**: [package.json:5](), [docs/platform-support.md:50](), [.openclaw-plugin/openclaw.plugin.json:13-25]()

---

## Next Steps

For installation instructions specific to your platform, see **Getting Started**.

To understand the core architectural pillars in depth, see:
- **Core Concepts** - The philosophy behind context protection.
- **Hook System** - How the lifecycle events coordinate state.
- **Platform Adapters** - How the system abstracts 17+ different AI clients.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [start.mjs](start.mjs)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/util/start-mjs-self-heal.test.ts](tests/util/start-mjs-self-heal.test.ts)

</details>



This page provides an overview of installing and configuring context-mode for your AI coding platform. It covers platform detection, installation options across 17+ supported clients, hook configuration requirements, and verification steps.

For detailed installation instructions, see [Installation](#2.1). For platform-specific configuration details, see [Platform-Specific Setup](#2.2).

---

## Prerequisites

Before installing context-mode, ensure your system has:

- **Node.js 22.5.0+** (Required for stable ESM and native features) [package.json:123-125]()
- **Bun** runtime (Recommended for Linux to avoid `better-sqlite3` SIGSEGV issues) [start.mjs:62-67]()
- One of the supported AI platforms across three paradigms:
  - **JSON stdin/stdout**: Claude Code, Gemini CLI, VS Code Copilot, Cursor, etc. [docs/platform-support.md:11-11]()
  - **TS Plugin**: OpenCode, KiloCode, OpenClaw. [docs/platform-support.md:12-12]()
  - **MCP-only**: Antigravity, Zed, Pi, OMP. [docs/platform-support.md:13-13]()

The system requires SQLite FTS5 support via the `better-sqlite3` native module. This is bundled with the package and verified during the `doctor` command. [package.json:107-107]()

**Sources:** [package.json:103-125](), [docs/platform-support.md:5-15](), [start.mjs:62-67]()

---

## Installation Paths

Context-mode supports three installation methods, each with different capabilities:

```mermaid
graph TB
    ["User wants to install context-mode"] --> DETECT["Platform Detection detectPlatform()"]
    
    DETECT --> CLAUDE{"Platform = Claude Code?"}
    DETECT --> OTHER{"Platform = Other 16+?"}
    
    CLAUDE -->|"Recommended"| MARKETPLACE["Marketplace Install /plugin marketplace add mksglu/context-mode"]
    CLAUDE -->|"Alternative"| NPM_GLOBAL["NPM Global Install npm install -g context-mode"]
    
    OTHER -->|"Required"| NPM_GLOBAL
    
    MARKETPLACE --> HOOKS_AUTO["Hooks Configured Automatically via plugin.json"]
    NPM_GLOBAL --> HOOKS_MANUAL["Hooks Configured Manually via platform settings"]
    NPM_GLOBAL --> HOOKS_PLUGIN["TS Plugins for OpenCode/OpenClaw"]
    
    HOOKS_AUTO --> VERIFY["Verify Installation context-mode doctor"]
    HOOKS_MANUAL --> VERIFY
    HOOKS_PLUGIN --> VERIFY
    
    VERIFY --> RESULT["98% Context Savings Full Session Continuity"]
```

**Marketplace Install** (Claude Code only): Fully automated setup including MCP server registration via `.claude-plugin/plugin.json`. [ .claude-plugin/plugin.json:22-29]()

**NPM Global Install** (All platforms): Provides the `context-mode` binary used for MCP server commands and the hook dispatcher. [package.json:58-60](), [docs/platform-support.md:19-29]()

**TS Plugin Install**: Specific for platforms like OpenClaw that load the plugin directly into the agent process. [package.json:100-100](), [.openclaw-plugin/package.json:23-27]()

**Sources:** [package.json:1-60](), [.claude-plugin/plugin.json:1-31](), [docs/platform-support.md:19-30](), [.openclaw-plugin/package.json:1-28]()

---

## Platform Detection and Adapters

The system automatically detects which AI platform is running to apply the correct hook logic and project directory resolution. This is managed by the `Adapter` architecture. [docs/platform-support.md:15-15]()

### Platform-to-Adapter Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CC["Claude Code"]
        CUR["Cursor"]
        OC["OpenClaw"]
        OMP["Oh My Pi"]
    end

    subgraph "Code Entity Space"
        ADAPT_CC["ClaudeCodeAdapter"]
        ADAPT_CUR["CursorAdapter"]
        ADAPT_OC["OpenClawAdapter"]
        ADAPT_OMP["OMPAdapter"]
    end

    CC -.-> ADAPT_CC
    CUR -.-> ADAPT_CUR
    OC -.-> ADAPT_OC
    OMP -.-> ADAPT_OMP

    ENV["Environment Variables"] --> ADAPT_CC
    ENV --> ADAPT_CUR
    ENV --> ADAPT_OC
    ENV --> ADAPT_OMP
```

The system uses specific environment variables like `CLAUDE_PROJECT_DIR` or `GEMINI_PROJECT_DIR` to root the session database. [start.mjs:42-51](), [docs/platform-support.md:49-49]()

**Sources:** [start.mjs:38-51](), [docs/platform-support.md:35-55]()

---

## Hook Configuration Architecture

Hooks are the enforcement mechanism that intercepts tool calls. For JSON stdin/stdout platforms, the `context-mode hook <platform> <event>` command is the entry point. [docs/platform-support.md:51-51]()

### Hook Dispatch Flow

```mermaid
sequenceDiagram
    participant Platform as "AI Platform (e.g. Claude Code)"
    participant CLI as "context-mode hook cli.bundle.mjs"
    participant Map as "HOOK_MAP in src/cli.ts"
    participant Script as "hooks/*.bundle.mjs"
    
    Platform->>CLI: Execute hook command
    Note right of CLI: context-mode hook claude-code pretooluse
    
    CLI->>Map: Lookup script for platform + event
    Map-->>CLI: hooks/session-extract.bundle.mjs
    
    CLI->>Script: Dispatch to bundled hook logic
```

The system uses a unified `HOOK_MAP` to route platform events to the correct logic for session extraction and snapshot building. [package.json:85-85]()

| Paradigm | Platforms | Configuration |
|----------|-----------|---------------|
| **JSON stdio** | 11 platforms | `settings.json` or `hooks.json` |
| **TS Plugin** | 3 platforms | `opencode.json` or `openclaw.json` |
| **MCP-only** | 4 platforms | No hooks; uses `AGENTS.md` instructions |

**Sources:** [package.json:85-85](), [docs/platform-support.md:9-13](), [docs/platform-support.md:52-52]()

---

## Verification with Doctor Command

After installation, run the `doctor` command to verify the diagnostic pipeline: [package.json:91-91]()

```bash
context-mode doctor
```

### Doctor Diagnostic Pipeline

```mermaid
graph TB
    subgraph "Code Entity Space: src/cli.ts"
        DOCTOR["doctor() command"]
        RT_DETECT["detectRuntimes()"]
        FTS5_CHECK["better-sqlite3 FTS5 check"]
        HOOK_VAL["validateHooks()"]
    end

    DOCTOR --> RT_DETECT
    RT_DETECT -->|"Checks for Node/Bun/Python"| DOCTOR
    DOCTOR --> FTS5_CHECK
    FTS5_CHECK -->|"Validates BM25 support"| DOCTOR
    DOCTOR --> HOOK_VAL
    HOOK_VAL -->|"Checks HOOK_MAP paths"| DOCTOR
```

The doctor command ensures:
1. **Runtimes**: Detects available language executors for `ctx_execute`. [package.json:5-5]()
2. **SQLite**: Validates that `better-sqlite3` is working with FTS5 for the knowledge base. [package.json:107-107]()
3. **Hooks**: Validates that the hook scripts are accessible and executable. [package.json:63-63]()

**Sources:** [package.json:81-91](), [docs/platform-support.md:28-28]()

---

## Next Steps

After verifying your installation, proceed to:

- **[Installation](#2.1)** — Detailed installation instructions for all platforms.
- **[Platform-Specific Setup](#2.2)** — Hook configuration and settings files for your specific agent.
- **[Core Concepts](#3)** — Understand context window protection and session continuity.
- **[MCP Tools](#4)** — Learn about the tools provided by context-mode.

**Sources:** [package.json:5-24](), [docs/platform-support.md:5-15]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/jetbrains-copilot/mcp.json](configs/jetbrains-copilot/mcp.json)
- [configs/vscode-copilot/mcp.json](configs/vscode-copilot/mcp.json)
- [scripts/heal-better-sqlite3.mjs](scripts/heal-better-sqlite3.mjs)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [skills/context-mode/references/anti-patterns.md](skills/context-mode/references/anti-patterns.md)
- [src/cli.ts](src/cli.ts)
- [start.mjs](start.mjs)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)
- [tests/util/heal-better-sqlite3-python.test.ts](tests/util/heal-better-sqlite3-python.test.ts)
- [tests/util/heal-better-sqlite3.test.ts](tests/util/heal-better-sqlite3.test.ts)
- [tests/util/start-mjs-self-heal.test.ts](tests/util/start-mjs-self-heal.test.ts)

</details>



This page explains how to install `context-mode` across different deployment methods: npm global installation, Claude Code marketplace, and platform-specific MCP server registration. It covers the entry point mechanism, bundle vs build directory resolution, self-healing layers, and verification using the `doctor` command.

For platform-specific hook configuration after installation, see [Platform-Specific Setup](). For upgrading an existing installation, see [upgrade Command]().

---

## Installation Methods

Context-mode supports three installation methods with different deployment characteristics:

**Method Comparison**

| Method | Use Case | Entry Point | Hooks | Bundle Format |
|--------|----------|-------------|-------|---------------|
| npm global | CLI usage, manual MCP registration | `context-mode` binary | Manual configuration | Pre-built bundles |
| Claude Code marketplace | One-command setup with auto-hooks | `${CLAUDE_PLUGIN_ROOT}/start.mjs` | Auto-configured | Pre-built bundles |
| Platform-specific MCP | Gemini CLI, VS Code, Cursor, Codex CLI | `context-mode` binary or absolute path | Manual configuration | Pre-built bundles |

**Installation Flow**

```mermaid
graph TB
    START["Installation Initiation"]
    
    START --> NPM_CHOICE{"Installation Method"}
    
    NPM_CHOICE -->|"npm install -g"| NPM_GLOBAL["npm Global Install"]
    NPM_CHOICE -->|"Claude marketplace"| MARKETPLACE["Marketplace Install"]
    NPM_CHOICE -->|"Platform-specific"| PLATFORM["Platform MCP Config"]
    
    NPM_GLOBAL --> NPM_BIN["Binary: context-mode"]
    NPM_BIN --> NPM_LINK["Symlink to cli.bundle.mjs or build/cli.js"]
    
    MARKETPLACE --> PLUGIN_DIR["~/.claude/plugins/cache/[hash]/[version]"]
    PLUGIN_DIR --> PLUGIN_FILES["Copy: package files + bundles"]
    PLUGIN_FILES --> AUTO_HOOKS["Auto-configure hooks via plugin.json"]
    
    PLATFORM --> MANUAL_CONFIG["Manual MCP server registration"]
    MANUAL_CONFIG --> MANUAL_HOOKS["Manual hook configuration"]
    
    NPM_LINK --> VERIFY
    AUTO_HOOKS --> VERIFY
    MANUAL_HOOKS --> VERIFY
    
    VERIFY["Run: context-mode doctor"]
    VERIFY --> RUNTIME["Detect runtimes, test server"]
    VERIFY --> HOOKS_CHECK["Validate hooks via HOOK_MAP"]
    VERIFY --> FTS5_CHECK["Test FTS5 / better-sqlite3"]
```

Sources: [src/cli.ts:1-15](), [start.mjs:95-155]()

---

## npm Global Installation

Global installation makes the `context-mode` binary available system-wide. This is required for platforms that do not have plugin marketplaces.

**Installation Command**

```bash
npm install -g context-mode
```

**Linux Engine Requirements**
On Linux, the installer enforces a hard-fail for Node.js versions below 22.5 unless Bun is present. This prevents a critical V8 `madvise(MADV_DONTNEED)` bug that causes sporadic SIGSEGV crashes in the `better-sqlite3` native addon [scripts/postinstall.mjs:46-78]().

**Binary Resolution**
The `context-mode` binary resolves to one of two entry points based on availability:

```mermaid
graph LR
    BIN["context-mode binary"]
    
    BIN --> BUNDLE_CHECK{"cli.bundle.mjs exists?"}
    
    BUNDLE_CHECK -->|Yes| BUNDLE["cli.bundle.mjs<br/>(esbuild pre-bundled)"]
    BUNDLE_CHECK -->|No| BUILD["build/cli.js<br/>(tsc compiled)"]
    
    BUNDLE --> EXEC["Execute CLI logic"]
    BUILD --> EXEC
```

Sources: [tests/core/cli.test.ts:23-45](), [scripts/postinstall.mjs:46-78]()

---

## Claude Code Marketplace Installation

Claude Code provides automated installation and hook configuration via its marketplace.

**Installation Commands**

```bash
/plugin marketplace add mksglu/context-mode
/plugin install context-mode@context-mode
```

The plugin installs to `~/.claude/plugins/cache/[hash]/[version]/`. 

**Self-Heal Layer 1 (Registry/Symlink Repair)**
Claude Code's auto-update can leave the `installed_plugins.json` registry pointing to a non-existent directory. Upon boot, `start.mjs` detects this and creates symlinks to ensure hooks find the correct installation path [start.mjs:137-155]().

**Self-Heal Layer 5 (mcpServers Heal)**
If a previous `/ctx-upgrade` left absolute paths pointing to temporary directories in `plugin.json`, `start.mjs` and `postinstall.mjs` invoke `healPluginJsonMcpServers` to restore canonical paths [start.mjs:160-175](), [scripts/postinstall.mjs:158-165]().

**Stale Config Cleanup**
To prevent Claude Code from replaying stale configurations, `sweepStaleMcpJson` removes legacy `.mcp.json` files from the plugin cache during boot [start.mjs:160-175](), [tests/util/start-mjs-self-heal.test.ts:107-137]().

Sources: [start.mjs:137-175](), [scripts/postinstall.mjs:110-165](), [tests/util/start-mjs-self-heal.test.ts:32-48]()

---

## Entry Point Resolution: start.mjs

`start.mjs` is the universal entry point. It manages environment setup and platform-specific workarounds.

**Linux Bun Re-exec**
On Linux, `start.mjs` attempts to re-execute itself using `bun` if available. This avoids the `better-sqlite3` SIGSEGV bug present in Node.js versions earlier than 22.5. It includes a lifecycle guard to propagate parent death to the Bun child to prevent orphaned processes [start.mjs:67-135]().

**Environment Normalization**
`start.mjs` ensures `CLAUDE_PROJECT_DIR` and `CONTEXT_MODE_PROJECT_DIR` are set, defending against session re-rooting during upgrades by skipping auto-set if the CWD is within a plugin install path [start.mjs:30-51]().

Sources: [start.mjs:30-135](), [scripts/heal-better-sqlite3.mjs:1-42]()

---

## Verification with doctor Command

The `doctor` command runs a diagnostic pipeline to verify installation and environment health [src/cli.ts:7-8]().

**Diagnostic Checks**

| Check | Implementation | Purpose |
|-------|---------------|---------|
| Runtime Detection | `detectRuntimes()` | Checks availability of 12 languages (JS, Python, Go, etc.) |
| Server Test | `PolyglotExecutor` | Verifies the execution engine can run a simple script |
| Hook Validation | `HOOK_MAP` lookup | Ensures hook scripts exist and are registered for the platform |
| FTS5 Check | SQLite Query | Tests if `better-sqlite3` supports FTS5 virtual tables |
| Sibling MCP | `discoverSiblingMcpPids` | Identifies other running instances that might conflict |

Sources: [src/cli.ts:25-45](), [src/cli.ts:158-166](), [tests/core/cli.test.ts:123-132]()

---

## Hook Dispatch Mechanism

The CLI acts as a dispatcher for platform hooks via the `hook` command [src/cli.ts:9]().

**Hook Execution Flow**

```mermaid
graph LR
    PLATFORM["Platform Trigger"] --> CMD["context-mode hook platform event"]
    CMD --> DISPATCH["hookDispatch(platform, event)"]
    DISPATCH --> MAP{"HOOK_MAP lookup"}
    MAP -->|"claude-code"| CLAUDE["hooks/pretooluse.mjs, etc."]
    MAP -->|"gemini-cli"| GEMINI["hooks/gemini-cli/beforetool.mjs, etc."]
    MAP -->|"vscode-copilot"| VS["hooks/vscode-copilot/pretooluse.mjs, etc."]
    CLAUDE --> IMPORT["Dynamic import() script"]
```

**stderr Redirection**
To prevent platforms from failing hooks due to noise from native modules (like `better-sqlite3` initialization writing to fd 2), `hookDispatch` redirects `stderr` to `devNull` at the OS file descriptor level [src/cli.ts:158-166]().

**Fail-Open Behavior**
The hook dispatcher is designed to fail open. If a platform or event is not found in `HOOK_MAP`, it exits with code 0 to avoid blocking the host agent's tools [tests/core/cli.test.ts:21-45]().

Sources: [src/cli.ts:77-166](), [tests/core/cli.test.ts:21-45]()

---

## Troubleshooting Native Bindings

The `better-sqlite3` native binding is a common point of failure due to environment interference.

**Conda Interference (#533)**
If Anaconda/Miniconda is on the PATH, `node-gyp` may fail to build the native addon. The system uses `resolveSafePython` to locate a non-conda Python (e.g., `/usr/bin/python3` on macOS) and strips `CONDA_*` environment variables during repair to ensure a clean build environment [scripts/heal-better-sqlite3.mjs:43-133](), [tests/util/heal-better-sqlite3-python.test.ts:38-135]().

**Windows Visual Studio Detection**
On Windows, the system uses `vswhere.exe` to detect the installed Visual Studio year (e.g., 2017, 2019, 2022, 2026). This bypasses version-to-year mapping limitations in older `node-gyp` builds by extracting the year from the `displayName` property [scripts/heal-better-sqlite3.mjs:150-180](), [tests/util/heal-better-sqlite3.test.ts:94-165]().

Sources: [scripts/heal-better-sqlite3.mjs:43-180](), [tests/util/heal-better-sqlite3-python.test.ts:38-135]()

---

# Page: Platform-Specific Setup

# Platform-Specific Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/antigravity-cli/plugin.json](configs/antigravity-cli/plugin.json)
- [configs/antigravity/GEMINI.md](configs/antigravity/GEMINI.md)
- [configs/claude-code/CLAUDE.md](configs/claude-code/CLAUDE.md)
- [configs/codex/AGENTS.md](configs/codex/AGENTS.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [configs/copilot-cli/.github/plugin/plugin.json](configs/copilot-cli/.github/plugin/plugin.json)
- [configs/gemini-cli/GEMINI.md](configs/gemini-cli/GEMINI.md)
- [configs/kilo/AGENTS.md](configs/kilo/AGENTS.md)
- [configs/kiro/KIRO.md](configs/kiro/KIRO.md)
- [configs/openclaw/AGENTS.md](configs/openclaw/AGENTS.md)
- [configs/opencode/AGENTS.md](configs/opencode/AGENTS.md)
- [configs/vscode-copilot/copilot-instructions.md](configs/vscode-copilot/copilot-instructions.md)
- [configs/zed/AGENTS.md](configs/zed/AGENTS.md)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/core/tool-naming.mjs](hooks/core/tool-naming.mjs)
- [src/adapters/client-map.ts](src/adapters/client-map.ts)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/adapters/detect.ts](src/adapters/detect.ts)
- [src/adapters/types.ts](src/adapters/types.ts)
- [tests/adapters/client-map.test.ts](tests/adapters/client-map.test.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/adapters/detect-config-dir.test.ts](tests/adapters/detect-config-dir.test.ts)
- [tests/adapters/detect.test.ts](tests/adapters/detect.test.ts)

</details>



This document provides detailed setup instructions for each of the 17 supported AI coding platforms. Context-mode uses a **platform adapter pattern** to provide single-codebase support across three hook paradigms: JSON stdin/stdout, TS Plugin, and MCP-only.

For general installation instructions, see [Installation](#2.1). For adapter architecture details, see [Platform Adapters](#6). For hook system details, see [Hook System](#5).

---

## Platform Detection

Context-mode automatically detects which platform it's running on using environment variables and filesystem checks. This detection happens via `detectPlatform()` [src/adapters/detect.ts:4-22]() before any adapter-specific configuration is applied.

### Detection Flow

```mermaid
flowchart TD
    START["detectPlatform()"]
    
    START --> ENV1["CLAUDE_PROJECT_DIR or<br/>CLAUDE_SESSION_ID set?"]
    ENV1 -->|Yes| CLAUDE["Return: claude-code<br/>confidence: high"]
    
    ENV1 -->|No| ENV2["GEMINI_PROJECT_DIR or<br/>GEMINI_CLI set?"]
    ENV2 -->|Yes| GEMINI["Return: gemini-cli<br/>confidence: high"]
    
    ENV2 -->|No| ENV3["OPENCODE or<br/>OPENCODE_PID set?"]
    ENV3 -->|Yes| OPENCODE["Return: opencode<br/>confidence: high"]
    
    ENV3 -->|No| ENV4["CODEX_CI or<br/>CODEX_THREAD_ID set?"]
    ENV4 -->|Yes| CODEX["Return: codex<br/>confidence: high"]
    
    ENV4 -->|No| FS1{"~/.claude/ exists?"}
    FS1 -->|Yes| CLAUDE_MED["Return: claude-code<br/>confidence: medium"]
    
    FS1 -->|No| FS2{"~/.gemini/ exists?"}
    FS2 -->|Yes| GEMINI_MED["Return: gemini-cli<br/>confidence: medium"]
    
    FS2 -->|No| FS3{"~/.config/opencode/ exists?"}
    FS3 -->|Yes| OPENCODE_MED["Return: opencode<br/>confidence: medium"]
    
    FS3 -->|No| DEFAULT["Return: claude-code<br/>confidence: low"]
```

Sources: [src/adapters/detect.ts:132-151](), [src/adapters/detect.ts:152-160](), [tests/adapters/detect-config-dir.test.ts:52-69]()

### Adapter Loading

Once the platform is detected, the system instantiates the corresponding adapter class. Each adapter implements the `HookAdapter` interface [src/adapters/types.ts:172-210](), providing a normalized view of platform-specific behaviors.

```mermaid
graph LR
    subgraph "detect.ts"
        DETECT["detectPlatform()"]
        GETADAPTER["getAdapter()"]
    end
    
    DETECT --> GETADAPTER
    
    GETADAPTER --> CC["ClaudeCodeAdapter"]
    GETADAPTER --> GEM["GeminiCLIAdapter"]
    GETADAPTER --> OC["OpenCodeAdapter"]
    GETADAPTER --> CDX["CodexAdapter"]
    GETADAPTER --> AGY["AntigravityCliAdapter"]
    
    CC --> IFACE["HookAdapter interface"]
    GEM --> IFACE
    OC --> IFACE
    CDX --> IFACE
    AGY --> IFACE
```

Sources: [src/adapters/detect.ts:28-29](), [tests/adapters/detect.test.ts:8-24](), [src/adapters/types.ts:172-177]()

---

## Platform Comparison Matrix

Context-mode supports 17 platforms across three hook paradigms [docs/platform-support.md:7-13]().

| Platform | Paradigm | PreToolUse | PostToolUse | PreCompact | SessionStart |
|----------|----------|------------|-------------|------------|--------------|
| **Claude Code** | json-stdio | `PreToolUse` | `PostToolUse` | `PreCompact` | `SessionStart` |
| **Gemini CLI** | json-stdio | `BeforeTool` | `AfterTool` | `PreCompress` | `SessionStart` |
| **OpenCode** | ts-plugin | `tool.execute.before` | `tool.execute.after` | `session.compacting` | -- |
| **Antigravity CLI** | json-stdio | `PreToolUse` | `PostToolUse` | -- | -- |
| **Codex CLI** | json-stdio | `PreToolUse` | `PostToolUse` | `PreCompact` | `SessionStart` |
| **Zed / Pi** | mcp-only | -- | -- | -- | -- |

Sources: [docs/platform-support.md:35-42](), [src/adapters/types.ts:21]()

---

## JSON stdin/stdout Paradigm

Platforms in this group (Claude Code, Gemini CLI, Cursor, Codex CLI, etc.) communicate with hooks via JSON objects sent over standard I/O.

### Claude Code
Claude Code uses a fully automatic plugin marketplace install [README.md:65-74](). The `ClaudeCodeAdapter` generates hook entries in `~/.claude/settings.json`. It supports the full lifecycle, including argument modification and output rewriting [docs/platform-support.md:43-44]().

### Codex CLI
Codex CLI implements 6 hook events [src/adapters/codex/index.ts:7](). Hooks are registered in `hooks.json` within the Codex home directory [src/adapters/codex/index.ts:9]().
*   **Matcher Constraints:** Codex uses a Rust-based regex engine that does not support look-around [src/adapters/codex/index.ts:82-87](). To avoid boot errors, the `PRE_TOOL_USE_MATCHER_PATTERN` uses only literal tool names [src/adapters/codex/index.ts:98-99]().
*   **Capabilities:** Codex does not support `updatedInput` or `updatedMCPToolOutput`, meaning it cannot modify tool arguments or outputs via hooks [src/adapters/codex/index.ts:73-78]().

### Antigravity CLI (`agy`)
Antigravity CLI uses the `AntigravityCliAdapter`. It supports `PreToolUse` and `PostToolUse` hooks registered in a `hooks.json` file [docs/platform-support.md:52](). It uses `context-mode/<tool>` naming for MCP tools [docs/platform-support.md:50]().

---

## TS Plugin Paradigm

Platforms like **OpenCode**, **KiloCode**, and **OpenClaw** execute hooks as TypeScript functions in-process rather than spawning external CLI commands [docs/platform-support.md:37]().

*   **Execution:** Hooks are defined as functions like `tool.execute.before` [docs/platform-support.md:38]().
*   **Context Injection:** These platforms generally do not support direct session context injection via hooks, relying instead on the `AGENTS.md` routing file [docs/platform-support.md:45]().
*   **Configuration:** Configured via `opencode.json`, `kilo.json`, or `openclaw.json` [docs/platform-support.md:47]().

---

## MCP-only Paradigm

Platforms such as **Zed**, **Pi**, and **OMP** do not support a native hook system [docs/platform-support.md:37]().

*   **Enforcement:** Without hooks, context protection relies entirely on model-side adherence to `AGENTS.md` or `CLAUDE.md` instructions [docs/platform-support.md:15]().
*   **Session Continuity:** Since `PreCompact` is unavailable, session continuity is maintained via the persistent `SessionDB` and the `ctx_search` tool [README.md:41]().
*   **Setup:** Requires adding the `context-mode` executable as an MCP server in the platform's settings (e.g., `~/.config/zed/settings.json`) [docs/platform-support.md:47]().

---

## Routing Instructions (Think-in-Code)

Every platform requires a routing instruction file to enforce the "Think in Code" paradigm [README.md:42](). This file directs the LLM to use `ctx_execute` for analysis instead of dumping raw data into the context window.

| Platform | Instruction File | Key Directive |
|----------|------------------|---------------|
| Claude Code | `CLAUDE.md` | "Do NOT read raw data into context." |
| OpenCode | `AGENTS.md` | "PROGRAM the analysis, not COMPUTE it." |
| Codex CLI | `AGENTS.md` | "One script replaces ten tool calls." |
| Kiro | `KIRO.md` | "Analyze/count/filter via ctx_execute." |

Sources: [configs/codex/AGENTS.md:5-7](), [configs/claude-code/CLAUDE.md:1-10](), [configs/kiro/KIRO.md:1-5]()

---

## Diagnostics and Verification

The `context-mode doctor` command is the primary tool for verifying platform-specific setup [README.md:81]().

1.  **Runtime Detection:** Validates that `node`, `python`, `go`, etc., are available for `ctx_execute` [README.md:84]().
2.  **Hook Validation:** Checks if the platform's configuration file (e.g., `settings.json`, `hooks.json`) correctly points to the `context-mode hook` dispatcher [docs/platform-support.md:28]().
3.  **FTS5 Check:** Verifies that the local SQLite version supports FTS5 for the knowledge base [README.md:84]().

Sources: [README.md:81-84](), [docs/platform-support.md:25-30](), [src/adapters/codex/index.ts:144-162]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [web/context-saving.html](web/context-saving.html)
- [web/index.html](web/index.html)
- [web/insight.html](web/insight.html)
- [web/og/context-saving-og.html](web/og/context-saving-og.html)
- [web/og/master-og.html](web/og/master-og.html)
- [web/og/oss-og.html](web/og/oss-og.html)

</details>



This page explains the three foundational mechanisms that enable context-mode to achieve 94-99% context savings while maintaining session continuity across compactions:

1.  **Context Window Protection** — Sandboxed execution and intent-driven filtering that keeps raw data out of context.
2.  **Session Continuity** — Event capture and resume snapshots that survive context window resets.
3.  **Knowledge Base (FTS5)** — Ephemeral search index with multi-layer fallback and smart snippet extraction.

For detailed implementation of each mechanism, see:
*   Tool-level execution details: [MCP Tools](#4)
*   Hook lifecycle and session management: [Hook System](#5), [Session Management](#7)
*   Platform-specific differences: [Platform Adapters](#6)

## The Three-Pillar Architecture

The system operates through three coordinated layers that transform how data flows through the context window:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "Input Layer"
        USER["User Prompt"]
        TOOL_CALL["Tool Call<br/>(Bash, Read, WebFetch)"]
    end
    
    subgraph "Pillar 1: Context Window Protection"
        PRETOOL["PreToolUse Hook<br/>routing & security"]
        EXECUTOR["PolyglotExecutor<br/>sandboxed execution"]
        FILTER["intentSearch()<br/>INTENT_SEARCH_THRESHOLD"]
        SANDBOX_OUT["stdout only<br/>(raw data stays in subprocess)"]
    end
    
    subgraph "Pillar 2: Knowledge Base"
        STORE["ContentStore<br/>(ephemeral FTS5)"]
        INDEX["index()<br/>chunk markdown"]
        SEARCH["searchWithFallback()<br/>Porter → Trigram → Fuzzy"]
        SNIPPET["extractSnippet()<br/>positionsFromHighlight()"]
    end
    
    subgraph "Pillar 3: Session Continuity"
        POSTTOOL["PostToolUse Hook<br/>extractEvents()"]
        SESSIONDB["SessionDB<br/>(persistent SQLite)"]
        PRECOMPACT["PreCompact Hook<br/>buildResumeSnapshot()"]
        SESSIONSTART["SessionStart Hook<br/>buildSessionDirective()"]
    end
    
    subgraph "Output Layer"
        CONTEXT["Context Window<br/>(5.4 KB vs 315 KB raw)"]
        RESUME["Resume Snapshot<br/>(≤2 KB XML)"]
    end
    
    USER --> TOOL_CALL
    TOOL_CALL --> PRETOOL
    PRETOOL -->|"redirect to ctx_execute"| EXECUTOR
    EXECUTOR --> SANDBOX_OUT
    SANDBOX_OUT -->|">5KB + intent"| FILTER
    FILTER --> INDEX
    INDEX --> STORE
    FILTER -->|"return snippets"| CONTEXT
    
    SEARCH --> STORE
    SEARCH --> SNIPPET
    SNIPPET --> CONTEXT
    
    TOOL_CALL --> POSTTOOL
    POSTTOOL -->|"13 event categories"| SESSIONDB
    PRECOMPACT --> SESSIONDB
    PRECOMPACT -->|"budget ≤2KB"| RESUME
    SESSIONSTART --> SESSIONDB
    SESSIONSTART -->|"~275 tokens"| CONTEXT
```

**Key Interactions:**

| Flow | Entry Point | Processing | Result |
| :--- | :--- | :--- | :--- |
| **Execute large command** | `ctx_execute` → `PolyglotExecutor.execute()` | Subprocess captures stdout, intent filter indexes if >5KB | 56 KB → 299 B |
| **Search indexed content** | `ctx_search` → `ContentStore.searchWithFallback()` | 8-attempt fallback (Porter/Trigram/Fuzzy) | On-demand retrieval |
| **Tool call tracking** | PostToolUse → `extractEvents()` | 13 categories, priority P1-P4 | Persistent in SessionDB |
| **Context compaction** | PreCompact → `buildResumeSnapshot()` | Priority-tiered budget trimming | ≤2 KB XML snapshot |

**Sources:** [README.md:36-52](), [src/server.ts:92-104](), [src/executor.ts:13-50](), [src/store.ts:15-30](), [src/session/db.ts:45-47]()

---

## Context Window Protection

Context window protection operates through three coordinated mechanisms: **sandboxed execution** keeps raw data in subprocesses, **intent-driven filtering** auto-indexes large outputs, and **tool redirection** blocks data-heavy native tools.

### Sandboxed Execution Model

The `PolyglotExecutor` class [src/executor.ts:13]() spawns isolated subprocesses for code execution. Only stdout enters context — raw data (API responses, log files, snapshots) never leaves the subprocess:

**Execution Sandbox Boundary**
```mermaid
graph LR
    subgraph "MCP Server Process"
        CTX_EXECUTE["ctx_execute tool<br/>language + code"]
        EXECUTOR["PolyglotExecutor"]
        TMPDIR["tmpdir()<br/>write script"]
    end
    
    subgraph "Subprocess Boundary"
        RUNTIME["Runtime Process<br/>(node, python, go, etc.)"]
        SCRIPT["temp script file"]
        STDOUT["stdout buffer"]
        STDERR["stderr buffer"]
    end
    
    subgraph "Context Window"
        TRUNCATE["smartTruncate()<br/>100KB cap"]
        INTENT_FILTER["intentSearch()<br/>if >5KB + intent"]
        CONTEXT_OUT["Tool result<br/>(299 B - 62 KB)"]
    end
    
    CTX_EXECUTE --> EXECUTOR
    EXECUTOR --> TMPDIR
    TMPDIR --> SCRIPT
    SCRIPT --> RUNTIME
    RUNTIME --> STDOUT
    RUNTIME --> STDERR
    STDOUT --> TRUNCATE
    TRUNCATE -->|"check threshold"| INTENT_FILTER
    INTENT_FILTER -->|"index + snippet"| CONTEXT_OUT
    TRUNCATE -->|"passthrough if small"| CONTEXT_OUT
```

**Network Tracking:** JavaScript/TypeScript execution uses instrumented wrappers that intercept network I/O and report bytes consumed via `__CM_NET__` markers. This metric appears in `ctx_stats` as `bytesSandboxed` — data that never entered the context window.

**Sources:** [src/executor.ts:13-100](), [src/server.ts:13-14](), [src/session/event-emit.ts:52-53]()

### Intent-Driven Filtering

When `ctx_execute` or `ctx_execute_file` output exceeds `INTENT_SEARCH_THRESHOLD` (5,000 bytes) and an `intent` parameter is provided, the system switches from passthrough mode to indexed retrieval. This logic is handled in the server's tool handlers by calling `intentSearch()`.

| Threshold | Intent Provided | Behavior | Example |
| :--- | :--- | :--- | :--- |
| <5 KB | Any | Return full stdout | `git log --oneline -10` → 847 B |
| >5 KB | No | Truncate at 100 KB | `npm test` → 100 KB (truncated) |
| >5 KB | Yes | Index + search + snippet | `gh issue list` → 1.1 KB (5 matches) |

**Sources:** [README.md:40-42](), [src/server.ts:15-16](), [src/truncate.ts:32-32]()

### Tool Redirection via PreToolUse Hook

The PreToolUse hook intercepts dangerous tool calls before execution and redirects them to sandboxed alternatives. It evaluates calls against deny patterns and security policies [src/security.ts:18-23](). Platforms like Codex CLI use a specific `matcher` pattern [configs/codex/hooks.json:5]() to trigger these interceptions.

| Native Tool | Redirected To | Reason |
| :--- | :--- | :--- |
| `Bash("curl ...")` | `ctx_execute(shell, "curl...")` | API data stays in sandbox |
| `WebFetch(url)` | `ctx_fetch_and_index(url)` | HTML converted to markdown, indexed |
| `Read(large_file)` | `ctx_execute_file(path, intent)` | File content never enters context |
| `Task(...)` | Inject `ROUTING_BLOCK` | Teach subagent to use `ctx_batch_execute` |

**Sources:** [README.md:62-63](), [src/security.ts:18-23](), [configs/codex/hooks.json:3-10](), [src/adapters/codex/hooks.ts:60-60]()

---

## Session Continuity

Session continuity ensures that when the context window compacts, the model retains full working state — active files, pending tasks, unresolved errors, and user decisions.

### Event Lifecycle: Capture → Persist → Snapshot → Restore

**Session Event Flow**
```mermaid
sequenceDiagram
    participant Model as "AI Model"
    participant PostTool as "PostToolUse Hook"
    participant ExtractEvents as "extractEvents()"
    participant SessionDB as "SessionDB"
    participant PreCompact as "PreCompact Hook"
    participant BuildSnapshot as "buildResumeSnapshot()"
    participant SessionStart as "SessionStart Hook"
    participant BuildDirective as "buildSessionDirective()"
    
    Note over Model,SessionDB: Normal Execution (Loop)
    Model->>PostTool: Tool result
    PostTool->>ExtractEvents: Parse tool name + args + result
    ExtractEvents->>ExtractEvents: Classify into 13 categories
    ExtractEvents->>SessionDB: INSERT event (real-time)
    
    Note over Model,BuildDirective: Context Window Full
    Model->>PreCompact: Before compaction
    PreCompact->>SessionDB: SELECT * FROM events
    PreCompact->>BuildSnapshot: events → priority tiers (P1-P4)
    BuildSnapshot->>BuildSnapshot: Budget trim (≤2KB)
    BuildSnapshot->>SessionDB: INSERT INTO session_resume
    BuildSnapshot->>Model: XML snapshot (≤2KB)
    
    Note over Model,BuildDirective: Session Resume
    Model->>SessionStart: New session or --continue
    SessionStart->>SessionDB: SELECT resume FROM session_resume
    SessionStart->>BuildDirective: events → markdown guide
    BuildDirective->>Model: Session directive (~275 tokens)
```

**Event Categories and Priorities:**
The system tracks 13 categories of events.
*   **P1 (Critical):** Files, Tasks, Rules, User Prompts.
*   **P2 (High):** Decisions, Git, Errors, Environment.
*   **P3 (Normal):** MCP Tools, Subagents, Skills.
*   **P4 (Low):** Intent, Large Data.

**Sources:** [src/session/db.ts:45-47](), [src/adapters/codex/hooks.ts:30-37](), [configs/codex/hooks.json:11-45]()

---

## Knowledge Base (FTS5)

The `ContentStore` class [src/store.ts:15]() implements a dual-tokenizer FTS5 search system with progressive fallback and smart snippet extraction.

### Dual-Tokenizer Architecture

Content is indexed into two parallel FTS5 virtual tables:
1.  **Porter Tokenizer:** Stemming-based (e.g., "running" matches "run").
2.  **Trigram Tokenizer:** Substring-based (e.g., "useEff" matches "useEffect").

**FTS5 Search Pipeline**
```mermaid
graph TB
    subgraph "Input"
        CONTENT["Content<br/>(markdown, JSON, plain text)"]
    end
    
    subgraph "FTS5 Indexing"
        PORTER["chunks table<br/>tokenize='porter unicode61'"]
        TRIGRAM["chunks_trigram table<br/>tokenize='trigram'"]
        VOCAB["vocabulary table<br/>fuzzy correction"]
    end
    
    subgraph "Search Layer"
        L1["Layer 1: Porter (Stemming)"]
        L2["Layer 2: Trigram (Substring)"]
        L3["Layer 3: Fuzzy (Levenshtein)"]
    end
    
    CONTENT --> PORTER
    CONTENT --> TRIGRAM
    PORTER --> L1
    TRIGRAM --> L2
    L1 -->|"no results"| L2
    L2 -->|"no results"| L3
    L3 -->|"corrected query"| L1
```

**Sources:** [src/store.ts:15-16](), [src/server.ts:15-16](), [src/server.ts:55-55]()

### Search and Retrieval
The `ContentStore` provides `searchWithFallback()` which tries multiple layers:
*   **Porter AND/OR:** Exact or stemmed matches.
*   **Trigram AND/OR:** Typo-tolerant or partial matches.
*   **Fuzzy:** Uses Levenshtein distance to correct queries against the indexed vocabulary.

Snippets are extracted using FTS5 highlight markers to ensure the model sees the most relevant context window around the match.

**Sources:** [src/store.ts:15-16](), [src/server.ts:55-55](), [src/server.ts:227-324]()

---

# Page: Context Window Protection

# Context Window Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0004-stats-strict-compression-formula.md](docs/adr/0004-stats-strict-compression-formula.md)
- [src/server.ts](src/server.ts)
- [src/session/analytics.ts](src/session/analytics.ts)
- [src/session/event-emit.ts](src/session/event-emit.ts)
- [tests/analytics/format-report.test.ts](tests/analytics/format-report.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/session/detect-locale-esm.test.ts](tests/session/detect-locale-esm.test.ts)
- [tests/session/event-emit.test.ts](tests/session/event-emit.test.ts)
- [tests/session/real-bytes-stats.test.ts](tests/session/real-bytes-stats.test.ts)
- [web/context-saving.html](web/context-saving.html)
- [web/index.html](web/index.html)
- [web/insight.html](web/insight.html)
- [web/og/context-saving-og.html](web/og/context-saving-og.html)
- [web/og/master-og.html](web/og/master-og.html)
- [web/og/oss-og.html](web/og/oss-og.html)

</details>



Context Window Protection is the primary mechanism by which context-mode achieves 94-99% context savings. This page explains how raw data is kept out of the context window through three coordinated strategies: tool call redirection via PreToolUse hooks, sandboxed subprocess execution, and intent-driven filtering that auto-indexes large outputs.

**Scope**: This page covers the technical architecture of context window protection. For session continuity across compactions, see [Session Continuity](). For details on the FTS5 knowledge base where indexed content is stored, see [Knowledge Base](). For the complete tool catalog, see [MCP Tools]().

---

## The Context Flooding Problem

Every native tool call returns raw data directly into the conversation context. This creates exponential consumption:

| Tool | Typical Output Size | Lines | Impact |
|------|-------------------|-------|---------|
| `Bash("curl api.github.com/repos/...")` | 56-60 KB | 800+ | Single API call consumes 5-10% of context |
| `Read("access.log")` | 45 KB | 500+ | One log file = 8% of context |
| `WebFetch("docs.example.com")` | 60 KB | 900+ | One doc page = 10% of context |
| `Task(subagent research)` | 986 KB | 12,000+ | Subagent consumes entire window |

After 30 minutes of work, 40% of the context window is raw output. When compaction occurs, the model loses working state and must re-request critical information.

**Sources:** [src/server.ts:62-63](), [hooks/routing-block.mjs:19-22]()

---

## Protection Architecture Overview

```mermaid
graph TB
    subgraph "1. Interception Layer"
        HOOK["pretooluse.mjs"]
        ROUTING["routePreToolUse()"]
        SEC["security.ts"]
    end
    
    subgraph "2. Execution Layer"
        EXEC["PolyglotExecutor"]
        SANDBOX["Subprocess (Isolated)"]
        NET["__CM_NET__ Tracking"]
    end
    
    subgraph "3. Filtering Layer"
        THRESH["5KB Threshold"]
        INTENT["intentSearch()"]
        INDEX["ContentStore.indexPlainText"]
    end
    
    subgraph "Context Window"
        BEFORE["Raw Output:<br/>56-986 KB"]
        AFTER["Optimized:<br/>299 B - 62 KB<br/>94-99% saved"]
    end
    
    HOOK --> ROUTING
    ROUTING --> SEC
    SEC -->|"allowed"| EXEC
    
    EXEC --> SANDBOX
    SANDBOX --> NET
    NET -->|"stdout only"| THRESH
    
    THRESH -->|">5KB + intent"| INTENT
    INTENT --> INDEX
    INDEX --> AFTER
    
    THRESH -->|"≤5KB"| AFTER
    
    BEFORE -.->|"without protection"| BEFORE
    EXEC -.->|"with protection"| AFTER
```

**Diagram: Context Window Protection Flow**

The protection system operates in three stages: (1) **Interception** — hooks examine every tool call before execution, blocking or redirecting data-heavy tools, (2) **Execution** — sandboxed subprocesses run code and capture only stdout, tracking network bytes that never enter context, (3) **Filtering** — when output exceeds 5KB and an intent is provided, full content is indexed into FTS5 and only matching sections are returned.

**Sources:** [src/server.ts:330-535](), [src/executor.ts:130-180](), [hooks/core/routing.mjs:28-31]()

---

## Mechanism 1: Tool Call Redirection

The PreToolUse hook intercepts every tool call before it executes and applies routing rules to redirect data-heavy tools to sandboxed alternatives.

### Hook Invocation Chain

```mermaid
sequenceDiagram
    participant Model as AI Model
    participant Hook as pretooluse.mjs
    participant Route as routePreToolUse()
    participant Sec as Security Firewall
    participant Format as formatDecision()
    
    Model->>Hook: Tool call intercepted
    Hook->>Route: routePreToolUse(tool, input, projectDir)
    
    Route->>Sec: checkDenyPolicy(command)
    alt Denied by security
        Sec-->>Route: { action: "deny", reason }
        Route-->>Hook: decision object
        Hook->>Format: formatDecision(platform, decision)
        Format-->>Model: { action: "deny", reason }
    else Allowed
        Sec-->>Route: null
        Route->>Route: Apply routing logic
        alt Redirect/Modify
            Route-->>Hook: { action: "modify", updatedInput }
            Hook->>Format: formatDecision()
            Format-->>Model: { updatedInput: modified command }
        else Nudge/Context
            Route-->>Hook: { action: "context", additionalContext }
            Hook->>Format: formatDecision()
            Format-->>Model: { additionalContext: guidance }
        else Passthrough
            Route-->>Hook: null
            Hook-->>Model: (passthrough)
        end
    end
```

**Diagram: PreToolUse Hook Routing Pipeline**

Every tool call passes through this pipeline. The hook returns one of four decisions: `deny` (block execution), `modify` (redirect/rewrite tool call), `context` (inject guidance), or `null` (passthrough).

**Sources:** [hooks/core/routing.mjs:5-11](), [hooks/core/routing.mjs:89-112](), [hooks/core/tool-naming.mjs:72-138]()

---

### Routing Rules by Tool Type

Tools are routed based on their data consumption characteristics. `routePreToolUse` applies specific logic to common tools:

| Original Tool | Pattern | Action | Redirect/Nudge |
|---------------|---------|--------|----------------|
| `Bash` | `curl`, `wget`, `fetch()` | `modify` | Redirects to `ctx_execute` [hooks/core/routing.mjs:84-110]() |
| `Read` / `cat` | Any file read | `context` | Injects `READ_GUIDANCE` suggesting `ctx_execute_file` [hooks/routing-block.mjs:77-80]() |
| `Grep` | Any search | `context` | Injects `GREP_GUIDANCE` suggesting `ctx_execute` [hooks/routing-block.mjs:81-84]() |
| `Agent` / `Task` | Subagent spawn | `modify` | Injects `ROUTING_BLOCK` into the prompt [tests/core/routing.test.ts:15-25]() |
| `WebFetch` | URL access | `deny` | Suggests `ctx_fetch_and_index` [hooks/core/routing.mjs:28-31]() |

**Sources:** [hooks/core/routing.mjs:13-31](), [hooks/routing-block.mjs:77-91]()

---

### ROUTING_BLOCK Injection for Subagents

When `Agent` tools spawn subagents, the hook injects a structured XML block into fields like `prompt`, `request`, or `objective` to teach the subagent about context-mode tools.

**Structure of ROUTING_BLOCK:**

| Section | Purpose | Content |
|---------|---------|---------|
| `<priority_instructions>` | Motivation | "Every byte a tool returns enters your conversation memory... The context-mode tools let you do the work in a sandbox." [hooks/routing-block.mjs:20-22]() |
| `<tool_selection_hierarchy>` | Tool ranking | 0. `ctx_search` (Memory), 1. `ctx_batch_execute` (Gather), 2. `ctx_search` (Follow-up), 3. `ctx_execute` (Processing). [hooks/routing-block.mjs:24-34]() |
| `<when_not_to_use>` | Constraints | "You intend to PROCESS the output... use ctx_batch_execute. You want to analyze a file... use ctx_execute_file." [hooks/routing-block.mjs:36-41]() |
| `<output_constraints>` | Artifact Policy | "Write artifacts (code, configs, PRDs) to files. Return only: file path + 1-line description." [hooks/routing-block.mjs:48-52]() |

The block uses `createToolNamer` to ensure tool names match the specific platform (e.g., `mcp__context-mode__ctx_execute` for Gemini vs `ctx_execute` for Cursor).

**Sources:** [hooks/routing-block.mjs:16-75](), [hooks/core/tool-naming.mjs:72-120]()

---

## Mechanism 2: Sandboxed Execution

The `PolyglotExecutor` provides the core isolation. It creates a unique temporary directory for each execution and captures only stdout.

### Subprocess Isolation Architecture

```mermaid
graph TB
    subgraph "MCP Server (Node.js)"
        TOOL["ctx_execute handler"]
        EXEC_CLASS["PolyglotExecutor"]
        STATS["AnalyticsEngine"]
    end
    
    subgraph "Subprocess (Isolated)"
        direction TB
        TEMP["Temp Dir"]
        SCRIPT["script.js|py|sh"]
        RUNTIME["Language Runtime"]
        STDOUT["stdout (Captured)"]
        STDERR["stderr (Captured)"]
    end
    
    subgraph "External"
        NET["Network Access"]
    end
    
    TOOL --> EXEC_CLASS
    EXEC_CLASS -->|"mkdtempSync"| TEMP
    TEMP --> SCRIPT
    EXEC_CLASS -->|"spawn"| RUNTIME
    RUNTIME --> SCRIPT
    RUNTIME --> NET
    NET -->|"__CM_NET__ metrics"| STDERR
    RUNTIME --> STDOUT
    
    STDOUT --> TOOL
    STDERR --> TOOL
    TOOL -->|"increment bytesSandboxed"| STATS
```

**Diagram: Sandboxed Subprocess Execution**

The executor handles 11 languages, including compiled ones like Rust and Go. For shell commands, it defaults to the project root, while other languages run inside the `tmpDir` sandbox.

**Sources:** [src/executor.ts:181-203](), [src/executor.ts:245-280](), [src/runtime.ts:28-40]()

---

### Network Tracking Implementation

For JavaScript/TypeScript execution, the system injects a wrapper to track network bytes consumed in the sandbox. This is reported via `stderr` using the `__CM_NET__` prefix.

**Instrumented Logic:**
- Intercepts `globalThis.fetch` to count response `byteLength`. [src/server.ts:395-401]()
- Wraps `http` and `https` modules to count chunk lengths in `response.on('data')`. [src/server.ts:413-424]()
- Emits the total count to `process.stderr` on exit. [src/server.ts:391-393]()

The server parses this metric and adds it to the session's `bytesSandboxed` stat, which is visible via `ctx_stats` but never occupies context space.

**Sources:** [src/server.ts:388-430](), [src/server.ts:444-450]()

---

## Mechanism 3: Intent-Driven Filtering

When execution output exceeds the 5KB threshold and an `intent` is provided, the `intentSearch` mechanism activates.

### intentSearch() Implementation

The `intentSearch` function ([src/server.ts:564-618]()) performs the following steps:
1. **Indexing**: Full output is passed to `ContentStore.indexPlainText`, which chunks and stores it in the FTS5 database. [src/server.ts:571-572]()
2. **Search**: A search is performed using the provided `intent` as the query, limited to the newly indexed source. [src/server.ts:575-577]()
3. **Term Extraction**: `getDistinctiveTerms` identifies key vocabulary from the output to help the model refine future searches. [src/server.ts:581]()
4. **Summary Generation**: Instead of the full text, the tool returns a summary including the number of matched sections and snippets. [src/server.ts:584-618]()

**Sources:** [src/server.ts:564-618](), [src/store.ts:15-16]()

---

## Strict-Compression Formula

The system calculates context savings using the **Strict-Compression Formula**. This ensures that only bytes truly kept out of the LLM context are credited, while accounting for the overhead of the MCP tool return itself.

### The Formula
The `AnalyticsEngine` in [src/session/analytics.ts:45-50]() and the `getRealBytesStats` aggregator in [src/session/analytics.ts:34-40]() drive the reporting logic.

$$Savings = \frac{RawBytes - ContextBytes}{RawBytes}$$

Where:
- **RawBytes**: The total size of tool output captured in the sandbox (stdout + stderr) plus any network bytes tracked via `__CM_NET__`. [tests/session/real-bytes-stats.test.ts:10-16]()
- **ContextBytes**: The actual number of bytes returned to the LLM (the JSON response containing snippets or path references). [src/session/analytics.ts:47]()
- **SavedBytes**: $RawBytes - ContextBytes$. [src/session/analytics.ts:48]()

### Bytes-Avoided Accounting
The `SessionDB` tracks `bytes_avoided` and `bytes_returned` per event. [src/session/db.ts:47]().
- **`bytes_avoided`**: Bytes indexed into FTS5 or processed in the sandbox that did *not* enter the prompt. [tests/session/real-bytes-stats.test.ts:12]()
- **`bytes_returned`**: The small JSON overhead (usually 300B - 2KB) that *did* enter the prompt. [tests/session/real-bytes-stats.test.ts:13]()

**Sources:** [src/session/analytics.ts:45-73](), [tests/session/real-bytes-stats.test.ts:10-21](), [docs/adr/0004-stats-strict-compression-formula.md]()

---

## Enforcement and Progressive Throttling

### Progressive Search Throttling
To prevent the model from "context-flooding" by making dozens of small search calls, the `ctx_search` tool implements a sliding window throttle via `FloodGuard`:
- **Calls 1-3**: Full results (limit 2 per query). [src/server.ts:842-845]()
- **Calls 4-8**: Reduced results (limit 1) + warning. [src/server.ts:846-855]()
- **Calls 9+**: Blocked with an error directing the model to use `ctx_batch_execute`. [src/server.ts:856-861]()

### Security Firewall
The system uses a "deny-only" firewall. It evaluates patterns before execution.
- `evaluateCommandDenyOnly`: Checks shell commands against regex patterns. [src/security.ts:19]()
- `evaluateFilePath`: Prevents reading sensitive files like `.env` or `.git/config`. [src/security.ts:22]()

**Sources:** [src/server.ts:842-861](), [src/security.ts:1-300](), [src/search/flood-guard.ts]()

---

## Benchmarks and Savings

| Component | Raw Data | Context Impact | Savings |
|-----------|----------|----------------|---------|
| `Bash(curl)` | 60 KB | ~400 B (Redirect msg) | 99.3% |
| `ctx_execute` | 100 MB | ~1 KB (stdout) | 99.9% |
| `ctx_search` | 10 MB | ~2 KB (Top matches) | 99.9% |
| `ctx_batch_execute` | 500 KB | ~5 KB (Indexed summary) | 99.0% |

**Aggregate Performance**: In a typical research session involving 50+ tool calls, the system maintains a context window footprint of <10,000 tokens, compared to 200,000+ tokens without protection.

**Sources:** [hooks/routing-block.mjs:20-22](), [src/server.ts:62-63](), [src/session/analytics.ts:161-172]()

---

# Page: Session Continuity

# Session Continuity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-directive.mjs](hooks/session-directive.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/extract.ts](src/session/extract.ts)
- [src/session/model-prices.json](src/session/model-prices.json)
- [src/session/pricing.ts](src/session/pricing.ts)
- [src/session/snapshot.ts](src/session/snapshot.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/extract-agent-usage.test.ts](tests/session/extract-agent-usage.test.ts)
- [tests/session/extract-multilang.test.ts](tests/session/extract-multilang.test.ts)
- [tests/session/pricing.test.ts](tests/session/pricing.test.ts)
- [tests/session/resume-leg-boundary.test.ts](tests/session/resume-leg-boundary.test.ts)
- [tests/session/session-extract.test.ts](tests/session/session-extract.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/session/session-pipeline.test.ts](tests/session/session-pipeline.test.ts)
- [tests/session/session-snapshot.test.ts](tests/session/session-snapshot.test.ts)

</details>



Session continuity ensures that when the AI agent's context window fills up and compacts (dropping old messages), the agent doesn't forget which files it was editing, what tasks are in progress, what errors were resolved, and what the user last requested. Context-mode captures meaningful events during the session, persists them in a SQLite database, and restores working state automatically after compaction or when resuming with `--continue`.

**Scope:** This page covers the event extraction system, dual-storage architecture, snapshot building algorithm, and session restoration mechanism.

---

## The Problem

When an LLM's context window fills up, the platform automatically compacts the conversation by dropping older messages to free space. Without session tracking, this causes:

- **Lost file awareness** — The agent forgets which files it modified.
- **Forgotten tasks** — In-progress work is abandoned.
- **Repeated questions** — The agent asks "what were we doing?" after every compact.
- **Missing context** — Decisions, errors, and environment state vanish.

Session continuity solves this by persisting events to disk and injecting a compact resume snapshot when the conversation resets.

---

## Dual Storage Architecture

Session continuity uses two databases with distinct lifecycles:

1.  **SessionDB (Persistent):** Stores raw events captured by hooks. It survives process death and compaction. The schema includes `session_events`, `session_meta`, and `session_resume` tables [hooks/session-db.bundle.mjs:2-3]().
2.  **ContentStore (Ephemeral FTS5):** Provides BM25 search over event data for on-demand retrieval. It is typically initialized in the system temp directory and handles auto-indexing of markdown-formatted session history [hooks/session-db.bundle.mjs:2-2]().

### System Data Flow

The following diagram bridges the high-level concept to the code entities that manage the data flow.

Title: Session Continuity Data Flow
```mermaid
graph LR
    subgraph "Event Pipeline"
        TOOL["Tool Call<br/>(Edit, Bash, etc.)"]
        EXTRACT["extractEvents()<br/>src/session/extract.ts"]
        TOOL --> EXTRACT
    end
    
    subgraph "Persistent Storage"
        SESSIONDB[("SessionDB<br/>SQLite via SQLiteBase<br/>hooks/session-db.bundle.mjs")]
        EXTRACT -->|"insertEvent()"| SESSIONDB
    end
    
    subgraph "Ephemeral Storage"
        FTS5[("ContentStore<br/>FTS5 + BM25<br/>server.bundle.mjs")]
        DIRECTIVE["buildSessionDirective()<br/>hooks/session-directive.mjs"]
        SESSIONDB -->|"getSessionEvents()"| DIRECTIVE
        DIRECTIVE -->|"writeSessionEventsFile()"| FTS5
        FTS5 -->|"Auto-index markdown"| FTS5
    end
    
    subgraph "Agent Context"
        AGENT["AI Agent Context"]
        DIRECTIVE -->|"~275 token directive"| AGENT
        AGENT -->|"ctx_search(source: 'session-events')"| FTS5
    end
```
**Sources:** [src/session/extract.ts:1-15](), [hooks/session-db.bundle.mjs:2-3](), [hooks/session-directive.mjs:77-84]().

---

## Event Extraction System

The `extractEvents` function analyzes tool calls and responses to generate structured events across 13 categories [src/session/extract.ts:1-6]().

Title: Event Extraction Pipeline
```mermaid
graph TB
    subgraph "Input Source"
        INPUT["HookInput<br/>src/session/extract.ts:75-81"]
    end
    
    subgraph "Extraction Logic"
        EXTRACT["extractEvents(input)<br/>src/session/extract.ts"]
        
        FILE["extractFileAndRule()<br/>src/session/extract.ts:176"]
        CWD["extractCwd()<br/>src/session/extract.ts:392"]
        ERROR["extractError()<br/>src/session/extract.ts:414"]
        GIT["extractGit()<br/>src/session/extract.ts:460"]
        TASK["extractTask()<br/>src/session/extract.ts:479"]
        PLAN["extractPlan()<br/>src/session/extract.ts:507"]
        ENV["extractEnv()<br/>src/session/extract.ts:598"]
        SKILL["extractSkill()<br/>src/session/extract.ts:620"]
        SUBAGENT["extractSubagent()<br/>src/session/extract.ts:638"]
        MCP["extractMcp()<br/>src/session/extract.ts:659"]
        DECISION["extractDecision()<br/>src/session/extract.ts:683"]
        COST["extractAgentUsage()<br/>tests/session/extract-agent-usage.test.ts:35"]
        
        INPUT --> EXTRACT
        EXTRACT --> FILE
        EXTRACT --> CWD
        EXTRACT --> ERROR
        EXTRACT --> GIT
        EXTRACT --> TASK
        EXTRACT --> PLAN
        EXTRACT --> ENV
        EXTRACT --> SKILL
        EXTRACT --> SUBAGENT
        EXTRACT --> MCP
        EXTRACT --> DECISION
        EXTRACT --> COST
    end
    
    subgraph "Output"
        EV["SessionEvent<br/>src/session/extract.ts:15-62"]
    end
    
    DECISION --> EV
    FILE --> EV
```
**Sources:** [src/session/extract.ts:15-62](), [src/session/extract.ts:176-683](), [tests/session/extract-agent-usage.test.ts:35-50]().

### Event Categories and Priorities

Events are assigned a priority from 1 (Critical) to 5 (Low) to guide the compaction budget [src/session/extract.ts:24-25]().

| Category | Priority | Code Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| `file` | 1 | `Read`, `Write`, `Edit`, `apply_patch` | Tracks active working set [src/session/extract.ts:176-260](). |
| `rule` | 1 | `Read` of `CLAUDE.md`, `AGENTS.md`, etc. | Persists project-specific constraints [src/session/extract.ts:180-210](). |
| `task` | 1 | `TaskCreate`, `TaskUpdate`, `TodoWrite` | Tracks progress of sub-tasks [src/session/extract.ts:479-494](). |
| `cwd` | 2 | `Bash` (`cd` commands) | Maintains directory context [src/session/extract.ts:392-407](). |
| `git` | 2 | `Bash` (git operations) | Tracks version control state [src/session/extract.ts:460-473](). |
| `error` | 2 | Failed tool calls | Remembers what didn't work [src/session/extract.ts:414-432](). |
| `env` | 2 | `export`, `npm install`, `nvm use` | Environment setup persistence [src/session/extract.ts:598-614](). |
| `decision` | 2 | `AskUserQuestion` / User prompts | User-approved architecture/style choices [src/session/extract.ts:683-702](). |
| `agent_usage` | 2 | `Task` tool response JSON | Tracks token consumption and costs [tests/session/extract-agent-usage.test.ts:113-119](). |
| `mcp` | 3 | `mcp__*` tools | General plugin activity tracking [src/session/extract.ts:659-677](). |
| `intent` | 4 | `extractUserEvents` | Classifies user goal (e.g., "investigate") [tests/session/extract-multilang.test.ts:34-37](). |

---

## SessionDB: Persistent Storage

The `SessionDB` (implemented via `SQLiteBase`) manages the lifecycle of session data. It uses a hashed project directory path to ensure data is partitioned by worktree [hooks/session-db.bundle.mjs:2-2]().

### Key Features
- **WAL Mode:** Uses `PRAGMA journal_mode = WAL` and `synchronous = NORMAL` for high-performance concurrent writes [hooks/session-db.bundle.mjs:2-2]().
- **Busy Handling:** Implements `SQLITE_BUSY` retry logic to handle lock contention during parallel tool execution [hooks/session-db.bundle.mjs:2-2]().
- **Event Deduplication:** Uses `data_hash` to prevent duplicate events from bloating the resume snapshot.

**Sources:** [hooks/session-db.bundle.mjs:2-3]().

---

## Resume Snapshot Building

The `buildResumeSnapshot` function transforms stored events into a concise XML block used during context compaction [hooks/session-snapshot.bundle.mjs:20-32]().

### Priority-Tiered Budgeting
The system attempts to include all events but trims based on priority if the output exceeds the token budget (typically ~2KB).

1.  **Tier 1 (Critical):** `session_goal`, `active_files`, `task_state`, `rules`.
2.  **Tier 2 (High):** `decisions`, `environment`, `errors`, `git`.
3.  **Tier 3 (Normal/Low):** `subagents`, `skills`, `intent`, `recent_user_messages`.

### Implementation Logic
The renderer iterates through categories, applying specific logic for each:
- **Files:** Dedupes by path and aggregates operation counts (e.g., `edit×3, read×1`) [hooks/session-snapshot.bundle.mjs:6-6]().
- **Tasks:** Filters out completed or failed tasks, showing only pending subjects [hooks/session-snapshot.bundle.mjs:11-13]().
- **Data References:** Large blobs are truncated and replaced with a pointer to `ctx_search` to keep the snapshot under the 2KB limit [hooks/session-directive.mjs:31-51]().
- **Leg Boundaries:** Detects `--continue` boundaries to avoid re-injecting history as "current" state [hooks/session-directive.mjs:16-28]().

**Sources:** [hooks/session-snapshot.bundle.mjs:1-32](), [hooks/session-directive.mjs:10-51]().

---

## Session Restoration Lifecycle

The continuity lifecycle is driven by the Hook system, specifically coordinating between `PostToolUse` (capture) and `SessionStart` (restore).

### Restoration Steps (SessionStart)
1.  **Trigger:** The `SessionStart` hook fires when a session begins or resumes.
2.  **Snapshot Retrieval:** It queries `SessionDB` for the latest `session_resume` record.
3.  **Knowledge Base Prep:**
    - Events are formatted into a markdown file (`session-events.md`) with H2 headings per category for optimal FTS5 chunking [hooks/session-directive.mjs:77-84]().
    - The markdown is indexed into the ephemeral FTS5 `ContentStore`.
4.  **Directive Injection:** A directive is injected into the prompt, containing the XML snapshot and instructions on how to search the `session-events` source [hooks/session-directive.mjs:20-25]().

### Intent Classification
The system uses a language-agnostic intent classifier that detects structural patterns (e.g., question marks, imperative verbs) across multiple scripts including Chinese, Arabic, Spanish, and Turkish [tests/session/extract-multilang.test.ts:59-121]().

**Sources:** [hooks/session-directive.mjs:77-106](), [tests/session/extract-multilang.test.ts:59-121]().

---

# Page: Knowledge Base (FTS5)

# Knowledge Base (FTS5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db-base.ts](src/db-base.ts)
- [src/search/ctx-search-schema.ts](src/search/ctx-search-schema.ts)
- [src/search/flood-guard.ts](src/search/flood-guard.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [tests/core/search-flood-guard.test.ts](tests/core/search-flood-guard.test.ts)
- [tests/core/search-project-filter.test.ts](tests/core/search-project-filter.test.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The Knowledge Base is a persistent SQLite database using FTS5 (Full-Text Search 5) virtual tables to enable BM25-ranked search over chunked content. It solves the problem of keeping large data (documentation, API responses, log files) out of the AI's context window while preserving the ability to retrieve specific sections on-demand. Content is indexed via `ctx_index` or `ctx_fetch_and_index` and queried via `ctx_search` or `ctx_batch_execute` with a three-layer fallback for typos and partial matches.

For how the indexing and search tools work from a user perspective, see [Content Indexing (ctx_index)](#4.4) and [Content Search (ctx_search)](#4.5).

---

## Architecture Overview

The knowledge base is implemented in the `ContentStore` class [src/store.ts:176](). It utilizes two FTS5 virtual tables (`chunks` with Porter stemming and `chunks_trigram` with Trigram tokenization) and a vocabulary table for fuzzy correction [src/store.ts:242-265]().

The Knowledge Base uses persistent storage resolved per project directory. In shared-DB mode (triggered by `CONTEXT_MODE_PROJECT_DIR`), it supports project-level isolation via a 2-step IN-clause strategy [src/search/ctx-search-schema.ts:143](), [tests/core/search-project-filter.test.ts:5-18]().

**Dual-Table Design**

```mermaid
graph TB
    subgraph "ContentStore Class [src/store.ts]"
        API["Public API<br/>index()<br/>searchWithFallback()<br/>getDistinctiveTerms()"]
    end
    
    subgraph "SQLite Database (Persistent [src/db-base.ts])"
        SOURCES["sources table [src/store.ts:224]<br/>id, label, content_hash"]
        PORTER["chunks (FTS5) [src/store.ts:242]<br/>title, content, source_id, session_id<br/>tokenize=porter unicode61"]
        TRIGRAM["chunks_trigram (FTS5) [src/store.ts:252]<br/>title, content, source_id, session_id<br/>tokenize=trigram"]
        VOCAB["vocabulary table [src/store.ts:262]<br/>word (PRIMARY KEY)"]
    end
    
    subgraph "Prepared Statements Cache"
        STMT_SEARCH["#stmtSearchPorter<br/>#stmtSearchPorterFiltered [src/store.ts:335]"]
        STMT_TRIGRAM["#stmtSearchTrigram<br/>#stmtSearchTrigramFiltered [src/store.ts:348]"]
        STMT_FUZZY["#stmtFuzzyVocab [src/store.ts:358]"]
        STMT_INSERT["#stmtInsertChunk<br/>#stmtInsertChunkTrigram [src/store.ts:323]"]
    end
    
    API --> STMT_SEARCH
    API --> STMT_TRIGRAM
    API --> STMT_FUZZY
    API --> STMT_INSERT
    
    STMT_SEARCH --> PORTER
    STMT_TRIGRAM --> TRIGRAM
    STMT_FUZZY --> VOCAB
    STMT_INSERT --> PORTER
    STMT_INSERT --> TRIGRAM
    
    PORTER -.->|"JOIN on source_id"| SOURCES
    TRIGRAM -.->|"JOIN on source_id"| SOURCES
```

**Sources:**
- [src/store.ts:176-360]()
- [src/db-base.ts:1-20]()
- [src/search/ctx-search-schema.ts:143]()

---

## Database Schema

The schema supports both stemming (Porter) and substring matching (Trigram). FTS5 internal columns like `rank` are used for BM25 scoring [src/store.ts:32-42]().

**Schema Evolution (Migration)**
The system detects old 4-column FTS5 schemas and migrates them to a 10-column schema (8 user-defined + 2 hidden internal columns) to support session-id attribution and multi-project filtering [tests/store.test.ts:96-184]().

| Table | Type | Tokenizer | Purpose |
|-------|------|-----------|---------|
| `sources` | Regular | — | Metadata for indexed content (label, hash, timestamp) [src/store.ts:224-240]() |
| `chunks` | FTS5 | `porter unicode61` | Standard stemming: "updates" → "update" [src/store.ts:242-250]() |
| `chunks_trigram` | FTS5 | `trigram` | Substring matching: "middle" matches "middleware" [src/store.ts:252-260]() |
| `vocabulary` | Regular | — | Target words for Levenshtein fuzzy correction [src/store.ts:262-265]() |

**Sources:**
- [src/store.ts:224-270]()
- [tests/store.test.ts:52-94]()
- [tests/store.test.ts:96-184]()

---

## Chunking Strategies

Content is split into manageable pieces to optimize BM25 length normalization and search result usability. The maximum chunk size is 4096 bytes [src/store.ts:153]().

### Markdown Chunking
Markdown is split by H1-H4 headings. Code blocks are kept intact within their respective sections to ensure code context is not lost during retrieval [src/store.ts:752-869]().

**Algorithm Flow**

```mermaid
graph TB
    INPUT["Markdown Input"]
    SCAN["Line Scanner [src/store.ts:778]"]
    HEADING["Heading Match? [src/store.ts:784]"]
    CODE["Code Fence? [src/store.ts:795]"]
    FLUSH["flush() [src/store.ts:840]"]
    
    EMIT["Emit Chunk<br/>Title: Stack.join(' > ') [src/store.ts:847]"]
    
    INPUT --> SCAN
    SCAN --> HEADING
    SCAN --> CODE
    HEADING --> FLUSH
    CODE --> SCAN
    FLUSH --> EMIT
```

### JSON Chunking
JSON is walked recursively. Objects are split by key, and arrays are batched by size [src/store.ts:921-1056](). The system uses `findIdentityField` to find descriptive keys (like `id`, `name`, `title`, `key`) for chunk titles [src/store.ts:978-991]().

**Sources:**
- [src/store.ts:752-869]() (Markdown)
- [src/store.ts:921-1056]() (JSON)
- [src/store.ts:153]() (MAX_CHUNK_BYTES)

---

## Multi-Layer Search Fallback

The `searchWithFallback` method implements a progressive search cascade to maximize recall while maintaining precision [src/store.ts:566-631]().

**Search Cascade Diagram**

```mermaid
graph TD
    Q["Query: 'autentication useEff'"]
    
    L1A["Layer 1a: Porter AND [src/store.ts:575]"]
    L1B["Layer 1b: Porter OR [src/store.ts:581]"]
    L2A["Layer 2a: Trigram AND [src/store.ts:587]"]
    L2B["Layer 2b: Trigram OR [src/store.ts:593]"]
    L3["Layer 3: Fuzzy Correct [src/store.ts:602]"]
    
    Q --> L1A
    L1A -- "No Results" --> L1B
    L1B -- "No Results" --> L2A
    L2A -- "No Results" --> L2B
    L2B -- "No Results" --> L3
    L3 -- "Corrected: 'authentication useEffect'" --> L1A
    
    L1A -- "Match" --> R["Result (rrf)"]
    L3 -- "Match" --> RF["Result (rrf-fuzzy)"]
```

**Search Layers:**
1.  **Porter (Stemming):** Handles linguistic variations [src/store.ts:470-497]().
2.  **Trigram (Substrings):** Handles partial matches or substring identifiers [src/store.ts:501-534]().
3.  **Fuzzy (Levenshtein):** Corrects typos using a distance threshold based on word length [src/store.ts:144-148, 538-562]().

### Project Filtering (Shared-DB Mode)
When running in shared-DB mode, `searchWithFallback` accepts a `sessionIdAllowSet` [src/store.ts:446](). The `searchAllSources` function resolves this set by querying `SessionDB.getSessionIdsForProject` before searching the `ContentStore` [src/search/unified.ts:91-103](). This ensures that even in a shared database, agents only see content from the current project or legacy public surface area [tests/core/search-project-filter.test.ts:76-94]().

**Sources:**
- [src/store.ts:566-631]()
- [src/search/unified.ts:70-103]()
- [tests/core/search-project-filter.test.ts:5-18]()

---

## Progressive Throttling (FloodGuard)

To prevent agents from flooding the context window with individual search calls, the system implements a `FloodGuard` [src/search/flood-guard.ts:55]().

- **Soft Cap:** After 3 calls in a rolling 60s window, results are trimmed to 1 per query [src/search/flood-guard.ts:28, 90]().
- **Hard Block:** After 8 calls, the search is blocked entirely [src/search/flood-guard.ts:30, 89]().
- **Multi-Agent Isolation:** Counters are bucketed per agent-context key so that parallel subagents in a fan-out do not consume each other's budget [src/search/flood-guard.ts:75-92]().

**Sources:**
- [src/search/flood-guard.ts:1-54]()
- [tests/core/search-flood-guard.test.ts:1-20]()

---

## BM25 Ranking and Snippets

FTS5 scores results using BM25. Titles are weighted 2.0x higher than content to prioritize structural matches [src/store.ts:261, 289]().

### Snippet Extraction
Instead of simple truncation, `extractSnippet` uses FTS5 `highlight()` markers (`\x02` and `\x03`) to find match positions and build context windows [src/server.ts:257-324]().

**Extraction Process:**
1.  **Highlight:** FTS5 returns content with STX/ETX markers around matches [src/server.ts:227-230]().
2.  **Positions:** `positionsFromHighlight` extracts character offsets [src/server.ts:232-250]().
3.  **Windowing:** The system creates 300-character windows around matches and merges overlaps to provide coherent context [src/server.ts:275-300]().

**Sources:**
- [src/store.ts:261-290]()
- [src/server.ts:227-324]()

---

## Storage and Maintenance

The Knowledge Base utilizes `better-sqlite3` or the built-in `node:sqlite` adapter (via `NodeSQLiteAdapter`) depending on the Node.js version and platform [src/db-base.ts:121, 186-210]().

### Lifecycle Management
- **Persistence:** Content is stored in the project's storage directory.
- **Cleanup:** `cleanupStaleDBs` removes databases from previous sessions whose processes no longer exist [src/store.ts:179-198]().
- **Concurrency:** Uses WAL (Write-Ahead Logging) and a `withRetry` mechanism to handle multiple processes accessing the same database, ensuring multi-writer safety [src/db-base.ts:15-20, 271-289]().

**Sources:**
- [src/store.ts:179-198]()
- [src/db-base.ts:121-183]()
- [src/db-base.ts:271-289]()
- [tests/util/db-base-platform-gate.test.ts:97-120]()

---

# Page: MCP Tools

# MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/server.ts](src/server.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all 9 MCP tools exposed by context-mode's server. These tools implement the context window protection strategy by sandboxing execution, indexing content into FTS5, and returning only relevant excerpts instead of raw data. Each tool is registered in `src/server.ts` with Zod schema validation and returns a `ToolResult` structure tracked by `sessionStats`.

For details on how tools are intercepted and routed by hooks, see [Tool Overview and Routing](#4.1). For platform-specific hook configurations that enforce tool usage, see [Platform Adapters](#6).

## Tool Catalog

The MCP server registers 9 tools on startup. Each tool targets a specific context optimization pattern:

| Tool | Primary Use Case | Input Schema | Context Savings | Code Location |
|------|------------------|--------------|-----------------|---------------|
| `ctx_batch_execute` | Replace 30+ execute + 10+ search calls with one round trip | commands[], queries[] | 986 KB → 62 KB | [src/server.ts:1192-1399]() |
| `ctx_execute` | Sandboxed code execution in 12 languages | language, code, timeout, background, intent | 56 KB → 299 B | [src/server.ts:330-535]() |
| `ctx_execute_file` | Process files without loading content into context | path, language, code, timeout, intent | 45 KB → 155 B | [src/server.ts:624-749]() |
| `ctx_index` | Chunk and store content in FTS5 knowledge base | content OR path, source | 60 KB → 40 B | [src/server.ts:755-836]() |
| `ctx_search` | Query indexed content with fallback strategies | queries[], limit, source | On-demand retrieval | [src/server.ts:849-980]() |
| `ctx_fetch_and_index` | Fetch URL, detect content type, chunk and index | url, source | 60 KB → 40 B | [src/server.ts:1065-1186]() |
| `ctx_stats` | Report context consumption and session statistics | none | Diagnostic output | [src/server.ts:1405-1620]() |
| `ctx_doctor` | Diagnose installation and runtime environment | none | Diagnostic command | [src/server.ts:1623-1664]() |
| `ctx_upgrade` | Upgrade plugin to latest version from GitHub | none | Upgrade command | [src/server.ts:1667-1709]() |

**Sources:** [src/server.ts:15-16](), [src/server.ts:330-1709](), [README.md:40-51]()

## Server Architecture and Tool Registration

```mermaid
graph TB
    subgraph "Server Initialization"
        MAIN["main()<br/>server.ts:1715"]
        SERVER["McpServer<br/>name: 'context-mode'<br/>version: VERSION"]
        TRANSPORT["StdioServerTransport"]
    end
    
    subgraph "Tool Registration (server.registerTool)"
        EXEC["ctx_execute<br/>line 330<br/>z.object({language, code, timeout, background, intent})"]
        EXECFILE["ctx_execute_file<br/>line 624<br/>z.object({path, language, code, timeout, intent})"]
        INDEX["ctx_index<br/>line 755<br/>z.object({content?, path?, source?})"]
        SEARCH["ctx_search<br/>line 849<br/>z.object({queries[], limit, source?})"]
        BATCH["ctx_batch_execute<br/>line 1192<br/>z.object({commands[], queries[], timeout})"]
        FETCH["ctx_fetch_and_index<br/>line 1065<br/>z.object({url, source?})"]
        STATS["ctx_stats<br/>line 1405<br/>z.object({})"]
        DOCTOR["ctx_doctor<br/>line 1623<br/>z.object({})"]
        UPGRADE["ctx_upgrade<br/>line 1667<br/>z.object({})"]
    end
    
    subgraph "Execution Dependencies"
        POLY["PolyglotExecutor<br/>src/executor.ts<br/>12 languages"]
        STORE["ContentStore<br/>src/store.ts<br/>FTS5 + BM25"]
        SECURITY["checkDenyPolicy()<br/>checkNonShellDenyPolicy()<br/>checkFilePathDenyPolicy()"]
    end
    
    subgraph "Response Tracking"
        TRACK["trackResponse()<br/>line 98<br/>sessionStats.bytesReturned"]
        TRACKIDX["trackIndexed()<br/>line 109<br/>sessionStats.bytesIndexed"]
        RESULT["ToolResult<br/>content: Array<{type, text}><br/>isError?: boolean"]
    end
    
    MAIN --> SERVER
    MAIN --> TRANSPORT
    SERVER --> EXEC & EXECFILE & INDEX & SEARCH & BATCH & FETCH & STATS & DOCTOR & UPGRADE
    
    EXEC --> POLY
    EXEC --> SECURITY
    EXECFILE --> POLY
    EXECFILE --> SECURITY
    BATCH --> POLY
    BATCH --> SECURITY
    
    INDEX --> STORE
    SEARCH --> STORE
    FETCH --> STORE
    
    EXEC & EXECFILE & BATCH --> TRACKIDX
    INDEX & FETCH --> TRACKIDX
    
    EXEC & EXECFILE & INDEX & SEARCH & BATCH & FETCH & STATS & DOCTOR & UPGRADE --> TRACK
    TRACK --> RESULT
```

**Tool Registration Pattern**: Each tool calls `server.registerTool(name, {title, description, inputSchema}, handler)` where `inputSchema` is a Zod object validated before the handler executes [src/server.ts:12-15](). Invalid inputs are rejected by the MCP SDK before reaching the handler function.

**Sources:** [src/server.ts:12-15](), [src/server.ts:92-101](), [src/server.ts:330-1709]()

## Tool Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant Batch as ctx_batch_execute
    participant Exec as ctx_execute
    participant Store as ContentStore
    participant Search as ctx_search
    participant Track as trackResponse()
    
    Note over Agent,Track: Primary Tool Pattern (94-99% savings)
    Agent->>Batch: {commands: [{label, command}], queries: [...]}
    
    loop For each command
        Batch->>Exec: executor.execute({language: "shell", code, timeout})
        Exec->>Exec: Security: checkDenyPolicy(code)
        Exec->>Track: Track stdout bytes
        Exec-->>Batch: {stdout, exitCode}
    end
    
    Batch->>Store: store.index({content: allOutputs, source})
    Store-->>Batch: {totalChunks, sourceId}
    
    loop For each query
        Batch->>Store: store.searchWithFallback(query, 3, source)
        Store-->>Batch: results[]
        Batch->>Batch: extractSnippet(content, query, 3000)
    end
    
    Batch->>Track: trackResponse("ctx_batch_execute", {content})
    Track-->>Agent: {content, isError: false}
    
    Note over Agent,Track: Intent-Driven Filtering (>5KB output)
    Agent->>Exec: {language: "python", code, intent: "HTTP errors"}
    Exec->>Exec: executor.execute({language, code})
    Exec->>Exec: Check: byteLength(stdout) > 5000?
    Exec->>Store: intentSearch(stdout, intent, source)
    Store->>Store: indexPlainText(stdout, source)
    Store->>Store: searchWithFallback(intent, 5, source)
    Store-->>Exec: {results, distinctiveTerms}
    Exec->>Track: trackResponse with titles + previews only
    Track-->>Agent: "Indexed N sections, M matched intent"
```

**Primary Tool**: `ctx_batch_execute` is the recommended entry point. It combines multiple `ctx_execute` calls, auto-indexes all output, and runs multiple search queries in a single round trip [src/server.ts:1192-1399](). This replaces patterns like "execute 30 commands, search 10 times" with one tool call.

**Intent-Driven Filtering**: When `intent` is provided and output exceeds `INTENT_SEARCH_THRESHOLD` (5000 bytes), the tool indexes full output into the knowledge base and returns only matching sections plus searchable vocabulary [src/server.ts:562-618]().

**Sources:** [src/server.ts:1192-1399](), [src/server.ts:330-535](), [src/server.ts:562-618]()

## Context Savings Mechanism

### Core Strategy

Context-mode achieves 94-99% savings through three mechanisms:

1. **Sandboxed execution** - Raw data never enters context window (tracked as `sessionStats.bytesSandboxed`) [src/server.ts:98-107]().
2. **Persistent storage** - Full content stays in FTS5 database (tracked as `sessionStats.bytesIndexed`) [src/server.ts:109-115]().
3. **Smart extraction** - Only relevant snippets returned via `extractSnippet()` function [src/server.ts:257-324]().

```mermaid
graph LR
    subgraph "Without context-mode"
        RAW["curl https://api.github.com/repos/x/issues<br/>59 KB JSON response"]
        CTX1["Context Window<br/>+59 KB"]
    end
    
    subgraph "With ctx_execute (no intent)"
        SANDBOX1["executor.execute({<br/>language: 'shell',<br/>code: 'curl ... &#124; jq .title'<br/>})<br/>stdout: 20 issue titles"]
        CTX2["Context Window<br/>+1.1 KB"]
    end
    
    subgraph "With ctx_execute (intent-driven)"
        SANDBOX2["executor.execute({<br/>code: 'curl ...',<br/>intent: 'bugs'<br/>})"]
        INDEX["intentSearch()<br/>↓<br/>store.indexPlainText()<br/>59 KB → FTS5"]
        SEARCH["searchWithFallback()<br/>returns 5 matches"]
        SNIPPET["extractSnippet()<br/>1500 char windows"]
        CTX3["Context Window<br/>+299 B preview"]
    end
    
    RAW --> CTX1
    SANDBOX1 --> CTX2
    SANDBOX2 --> INDEX
    INDEX --> SEARCH
    SEARCH --> SNIPPET
    SNIPPET --> CTX3
    
    style CTX1 stroke-dasharray: 5 5
```

**Threshold Logic**: When `Buffer.byteLength(stdout) > INTENT_SEARCH_THRESHOLD` and `intent.trim().length > 0`, the handler routes to `intentSearch()` instead of returning raw stdout [src/server.ts:562-618]().

**Sources:** [src/server.ts:562-618](), [src/server.ts:509-518](), [src/server.ts:98-107]()

## Schema Validation and Input Processing

All tool inputs are validated by Zod schemas before handler execution. The MCP SDK rejects invalid requests automatically.

### Example: ctx_execute Schema

```typescript
// src/server.ts:335-375
z.object({
  language: z.enum([
    "javascript", "typescript", "python", "shell", "ruby", 
    "go", "rust", "php", "perl", "r", "elixir"
  ]),
  code: z.string(),
  timeout: z.number().optional().default(30000),
  background: z.boolean().optional().default(false),
  intent: z.string().optional()
})
```

**Available Languages**: The `language` enum is synchronized with `PolyglotExecutor` capabilities. Runtime detection happens at server startup via `detectRuntimes()` [src/server.ts:141](). Available languages are computed by `getAvailableLanguages(runtimes)` [src/server.ts:142]() and used in tool descriptions.

**Timeout Handling**: Default timeout is 30 seconds (30000 ms). When `timeout` expires:
- Normal mode: Process is killed, partial stdout returned as error [src/server.ts:452-485]().
- Background mode (`background: true`): Process detaches, partial stdout returned as success [src/server.ts:452-485]().

**Sources:** [src/server.ts:335-375](), [src/runtime.ts:141-158](), [src/server.ts:452-485]()

## Output Processing and Truncation

### Smart Truncation in PolyglotExecutor

The `executor.execute()` method applies smart truncation to stdout before returning it to the tool handler [src/executor.js](). This prevents massive outputs from consuming the internal buffer.

### Snippet Extraction for Search Results

The `extractSnippet()` function implements context-aware extraction instead of naive truncation [src/server.ts:257-324]():

```mermaid
graph TB
    INPUT["extractSnippet(content, query, maxLen=1500, highlighted?)"]
    
    CHECK1{"content.length <= maxLen?"}
    RETURN1["return content"]
    
    CHECK2{"highlighted provided?"}
    POSITIONS1["positionsFromHighlight(highlighted)<br/>Parse STX/ETX markers"]
    POSITIONS2["indexOf on query terms<br/>fallback strategy"]
    
    MERGE["positions.sort()<br/>Merge overlapping windows<br/>WINDOW = 300 chars"]
    
    EXTRACT["Collect windows until maxLen<br/>Add '...' ellipsis markers"]
    
    INPUT --> CHECK1
    CHECK1 -->|Yes| RETURN1
    CHECK1 -->|No| CHECK2
    CHECK2 -->|Yes| POSITIONS1
    CHECK2 -->|No| POSITIONS2
    POSITIONS1 --> MERGE
    POSITIONS2 --> MERGE
    MERGE --> EXTRACT
```

**Highlight Markers**: FTS5's `highlight()` function wraps matches with STX (`\x02`) and ETX (`\x03`) markers. The `positionsFromHighlight()` function [src/server.ts:227-250]() parses these to find exact match positions.

**Sources:** [src/server.ts:257-324](), [src/server.ts:227-250](), [src/server.ts:219-220]()

## Response Tracking and Statistics

All tool responses pass through `trackResponse()` which updates `sessionStats` [src/server.ts:98-107]():

```typescript
// src/server.ts:98-107
function trackResponse(toolName: string, response: unknown): unknown {
  const r = response as { content: Array<{ type: string; text: string }> };
  if (!r?.content) return response;
  const bytes = r.content.reduce((sum, c) => sum + Buffer.byteLength(c.text || ""), 0);
  sessionStats.calls[toolName] = (sessionStats.calls[toolName] || 0) + 1;
  sessionStats.bytesReturned[toolName] = (sessionStats.bytesReturned[toolName] || 0) + bytes;
  return response;
}
```

**Savings Calculation**: The `ctx_stats` tool computes savings ratio by comparing `bytesIndexed` + `bytesSandboxed` against total processed bytes [src/server.ts:1428-1433]().

**Sources:** [src/server.ts:98-107](), [src/server.ts:1428-1433](), [src/server.ts:389-450]()

## Progressive Throttling (ctx_search)

The `ctx_search` tool implements progressive throttling to prevent context flooding from excessive search calls [src/server.ts:895-913]():

| Window | Calls | Results per Query | Behavior |
|--------|-------|-------------------|----------|
| 0-60s | 1-3 | 2 (or user limit) | Normal operation |
| 0-60s | 4-8 | 1 (forced) | Throttled + warning |
| 0-60s | 9+ | 0 (blocked) | Refuse + demand batching |

**Sources:** [src/server.ts:842-848](), [src/server.ts:895-913]()

## Security Integration

Each execution tool checks deny policies before running code [src/server.ts:121-172]():

### Shell Code Security

```mermaid
graph TB
    INPUT["ctx_execute({language: 'shell', code})"]
    
    CHECK1["checkDenyPolicy(code, 'execute')<br/>src/server.ts:121"]
    POLICIES["readBashPolicies(CLAUDE_PROJECT_DIR)<br/>src/security.ts"]
    EVAL["evaluateCommandDenyOnly(code, policies)"]
    
    DENY{"decision === 'deny'?"}
    ERROR["return trackResponse({<br/>content: 'Command blocked...',<br/>isError: true<br/>})"]
    
    ALLOW["return null<br/>(proceed to execution)"]
    
    INPUT --> CHECK1
    CHECK1 --> POLICIES
    POLICIES --> EVAL
    EVAL --> DENY
    DENY -->|Yes| ERROR
    DENY -->|No| ALLOW
```

**Sources:** [src/server.ts:121-172](), [src/server.ts:670-680](), [src/security.ts:110-142]()

## Lazy Singleton Pattern (ContentStore)

The `ContentStore` instance is created on-demand when any tool first needs it [src/server.ts:49-79]().

**Auto-Indexing**: Every `getStore()` call scans for `*-events.md` files written by the SessionStart hook [src/server.ts:60-73]().

**Sources:** [src/server.ts:49-79](), [src/server.ts:1723-1726]()

## Utility Tools (Meta-Tools)

Three tools delegate to CLI commands or internal analytics [src/server.ts:1623-1709]():

| Tool | Returns | LLM Action Required |
|------|---------|---------------------|
| `ctx_doctor` | `node <pluginRoot>/build/cli.js doctor` | Must execute via Bash/shell_execute |
| `ctx_upgrade` | `node <pluginRoot>/build/cli.js upgrade` | Must execute via Bash/shell_execute |
| `ctx_stats` | Formatted markdown report | Direct display (no execution) |

**Sources:** [src/server.ts:1623-1709](), [src/server.ts:1405-1620]()

---

# Page: Tool Overview and Routing

# Tool Overview and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/codex/pretooluse.mjs](hooks/codex/pretooluse.mjs)
- [hooks/core/codex-caps.mjs](hooks/core/codex-caps.mjs)
- [hooks/core/formatters.mjs](hooks/core/formatters.mjs)
- [hooks/core/mcp-ready.mjs](hooks/core/mcp-ready.mjs)
- [hooks/core/routing.mjs](hooks/core/routing.mjs)
- [hooks/formatters/claude-code.mjs](hooks/formatters/claude-code.mjs)
- [hooks/routing-block.mjs](hooks/routing-block.mjs)
- [src/server.ts](src/server.ts)
- [tests/core/routing.test.ts](tests/core/routing.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/formatters.test.ts](tests/formatters.test.ts)
- [tests/hooks/core-routing.test.ts](tests/hooks/core-routing.test.ts)
- [tests/hooks/formatters.test.ts](tests/hooks/formatters.test.ts)

</details>



This page explains context-mode's 9 MCP tools, their selection hierarchy, and the PreToolUse hook routing system that intercepts native platform tools (Bash, Read, WebFetch, Task, Grep) and redirects them to sandboxed alternatives. For detailed information about individual tools, see their dedicated pages ([4.2]() through [4.8]()). For the hook lifecycle and event system, see [5.1]().

---

## The Nine MCP Tools

Context-mode registers 9 tools with the MCP server, divided into three categories: execution, knowledge management, and diagnostics.

| Tool | Category | Purpose | Context Savings |
|------|----------|---------|----------------|
| `ctx_batch_execute` | Execution | Run N commands + M queries in one round trip | 986 KB → 62 KB |
| `ctx_execute` | Execution | Sandboxed code execution in 12 languages | 56 KB → 299 B |
| `ctx_execute_file` | Execution | Process files without loading content into context | 45 KB → 155 B |
| `ctx_index` | Knowledge | Chunk and index content into FTS5 knowledge base | 60 KB → 40 B |
| `ctx_search` | Knowledge | BM25 search with 3-layer fallback (Porter/Trigram/Fuzzy) | On-demand retrieval |
| `ctx_fetch_and_index` | Knowledge | Fetch URL, detect content type, chunk and index | 60 KB → 40 B |
| `ctx_stats` | Diagnostics | Show context savings, per-tool breakdown, session metrics | — |
| `ctx_doctor` | Diagnostics | Diagnose runtimes, hooks, FTS5, plugin registration | — |
| `ctx_upgrade` | Diagnostics | Pull latest from GitHub, rebuild, reconfigure hooks | — |

**Sources:** [src/server.ts:143-154](), [hooks/routing-block.mjs:30-40](), [hooks/routing-block.mjs:62-78]()

---

## Tool Selection Hierarchy

The routing system enforces a three-tier selection hierarchy embedded in the `ROUTING_BLOCK` XML structure. This block is injected into Task prompts and session directives to guide the LLM's tool choice [hooks/routing-block.mjs:16-80]().

### Hierarchy Diagram: Natural Language Space to Code Entity Space

This diagram maps the conceptual "Thinking-in-Code" hierarchy to the specific code entities used in the system.

```mermaid
graph TD
    subgraph "Natural_Language_Intent"
        RESEARCH["'Research codebase/docs'"]
        FOLLOWUP["'Ask follow-up questions'"]
        PROCESS["'Analyze/Filter/Transform'"]
    end

    subgraph "Code_Entity_Space (MCP_Tools)"
        BATCH["ctx_batch_execute"]
        SEARCH["ctx_search"]
        EXEC["ctx_execute"]
        EXEC_FILE["ctx_execute_file"]
        FETCH["ctx_fetch_and_index"]
    end

    RESEARCH -->|"Tier 1: GATHER"| BATCH
    FOLLOWUP -->|"Tier 2: FOLLOW-UP"| SEARCH
    PROCESS -->|"Tier 3: PROCESSING"| EXEC
    PROCESS -->|"Tier 3: PROCESSING"| EXEC_FILE
    
    BATCH -.->|"Indexes to"| FTS5["FTS5 Knowledge Base"]
    EXEC -.->|"Writes to"| SESSION_DB["SessionDB (SQLite)"]
    EXEC_FILE -.->|"Writes to"| SESSION_DB
    SEARCH -.->|"Queries"| FTS5
    FETCH -.->|"Auto-indexes to"| FTS5
```
**Sources:** [hooks/routing-block.mjs:30-47](), [src/server.ts:13-15]()

### Tier 1: Gather Phase
`ctx_batch_execute` is the primary research tool. It accepts `commands` (shell) and `queries` (search). It runs commands in parallel, auto-indexes outputs, and returns matching sections in a single round trip [hooks/routing-block.mjs:33-36]().

### Tier 2: Follow-Up
`ctx_search` is used for related questions about indexed content. It supports batching multiple queries in one array to save round-trip costs [hooks/routing-block.mjs:36-37]().

### Tier 3: Processing
`ctx_execute` and `ctx_execute_file` are used to derive answers from data (filter, count, aggregate). Only the `console.log()` output enters the context; raw bytes stay sandboxed [hooks/routing-block.mjs:38-39]().

**Sources:** [hooks/routing-block.mjs:30-40]()

---

## PreToolUse Routing Mechanism

The `PreToolUse` hook intercepts tool calls before execution. It uses `routePreToolUse` to decide whether to allow, deny, modify, or nudge the tool [hooks/core/routing.mjs:13-31]().

### Routing Pipeline Diagram

```mermaid
sequenceDiagram
    participant LLM as AI Agent
    participant Hook as PreToolUse Hook
    participant Router as routePreToolUse()
    participant Namer as createToolNamer()
    participant MCP as isMCPReady()
    
    LLM->>Hook: Tool Call (e.g. Bash, Read)
    Hook->>Router: toolName, toolInput, platform, sessionId
    Router->>MCP: Check for live MCP Server
    Router->>Namer: Resolve platform tool names
    
    alt Tool == Bash && Command == curl/wget
        Router-->>Hook: { action: "modify", updatedInput: "echo Redirected..." }
    else Tool == Read && Intent == Analyze
        Router-->>Hook: { action: "context", additionalContext: READ_GUIDANCE }
    else Tool == Agent
        Router-->>Hook: { action: "modify", updatedInput: { prompt: prompt + ROUTING_BLOCK } }
    else Tool == ctx_stats
        Router-->>Hook: null (Passthrough)
    end
    
    Hook-->>LLM: Modified Call or Permission Decision
```
**Sources:** [hooks/core/routing.mjs:13-32](), [hooks/core/mcp-ready.mjs:73-109](), [hooks/core/formatters.mjs:6-71]()

### Decision Types
The `routePreToolUse` function returns normalized decision objects [hooks/core/routing.mjs:5-11]():
- **deny**: Blocks execution with a reason.
- **modify**: Changes the input (e.g., redirecting `curl` to an `echo` message) [hooks/core/formatters.mjs:38-64]().
- **context**: Appends guidance (nudges) to the conversation without blocking [hooks/core/routing.mjs:121-144]().
- **null**: Passthrough (allow original call).

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/core/formatters.mjs:6-71]()

---

## Routing Patterns by Tool

### Bash and Shell Routing
The system intercepts "unbounded" commands that risk flooding the context window.
- **Redirects**: `curl`, `wget`, and inline HTTP calls are redirected to an `echo` command advising the use of `ctx_execute` [tests/hooks/core-routing.test.ts:86-138]().
- **Allow-list**: Commands with guaranteed small output (e.g., `pwd`, `whoami`, `git status`, `ls` without `-R`) are allowed through without nudges [tests/core/routing.test.ts:115-180]().
- **Self-Healing**: If the MCP server is not detected via `isMCPReady()`, redirects are suppressed to prevent the agent from getting stuck [hooks/core/routing.mjs:28-32]().

### Subagent Routing (Agent Tool)
When the LLM calls a subagent (the `Agent` tool), the hook injects the `ROUTING_BLOCK` into the prompt field [tests/core/routing.test.ts:20-30](). It also automatically upgrades `subagent_type: "Bash"` to `"general-purpose"` to ensure the subagent has access to MCP tools [tests/core/routing.test.ts:40-50](). On platforms like Claude Code, it includes a `deferred_tool_bootstrap` for `ctx_*` tools [tests/core/routing.test.ts:74-80]().

### Guidance Throttling
To avoid flooding the context, the hook uses a guidance throttle. It tracks shown advisories using in-memory Sets and file-based markers in `tmpdir()` [hooks/core/routing.mjs:36-57](). 
- **Periodic Guidance**: Some nudges, like `EXTERNAL_MCP_GUIDANCE`, fire periodically (every 10 calls by default) to stay fresh in the model's window [hooks/core/routing.mjs:161-180]().
- **Size Threshold**: Small Bash commands can skip the routing nudge if their byte length is below `CONTEXT_MODE_BASH_NUDGE_MIN_COMMAND_BYTES` [hooks/core/routing.mjs:79-108]().

**Sources:** [hooks/core/routing.mjs:36-108](), [hooks/core/routing.mjs:161-180](), [hooks/routing-block.mjs:16-80](), [tests/core/routing.test.ts:19-106]()

---

## Platform-Specific Formatting

After a routing decision is made, it is formatted for the specific platform host [hooks/core/formatters.mjs:6-210]().

| Platform | Redirection Strategy | Format Entity |
|----------|----------------------|---------------|
| Claude Code | `deny` + `permissionDecisionReason` (ignores `updatedInput.command`) | [hooks/formatters/claude-code.mjs:34-113]() |
| Gemini CLI | `modify` via `hookSpecificOutput.tool_input` | [hooks/core/formatters.mjs:73-82]() |
| VS Code Copilot | `allow` + `updatedInput` | [hooks/core/formatters.mjs:84-106]() |
| Codex | `deny` or `allow` + `updatedInput` (version dependent) | [hooks/core/formatters.mjs:155-210]() |

**Sources:** [hooks/core/formatters.mjs:6-210](), [hooks/formatters/claude-code.mjs:34-113](), [hooks/core/codex-caps.mjs:1-50]()

---

# Page: Code Execution (ctx_execute)

# Code Execution (ctx_execute)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/server.ts](src/server.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



## Purpose and Scope

This page documents the `ctx_execute` MCP tool, which executes code in sandboxed subprocesses across 12 programming languages. It covers the execution pipeline from tool invocation through security checks, runtime detection, process spawning, timeout handling, output capture, and intent-driven filtering. 

For file processing without loading content into context, see [File Processing (ctx_execute_file)](#4.3). For batch execution combining multiple commands and searches, see [Batch Execution (ctx_batch_execute)](#4.6). For security policy enforcement, see [Security](#8).

---

## Tool Registration

The `ctx_execute` tool is registered in the MCP server with a dynamic description based on detected runtimes. The tool is positioned as the mandatory replacement for Bash when output may exceed 20 lines, emphasizing that only stdout enters the context window while raw subprocess data remains isolated.

**Input Schema:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `language` | enum | required | One of 12 supported languages: javascript, typescript, python, shell, ruby, go, rust, php, perl, r, elixir, csharp |
| `code` | string | required | Source code to execute. Language-specific print statements output to context. |
| `timeout` | number | 30000 | Maximum execution time in milliseconds before process termination |
| `background` | boolean | false | Keep process running after timeout instead of killing (for servers/daemons) |
| `intent` | string | optional | What to look for in output. Triggers auto-indexing + snippet extraction when output >5KB |

The tool description is built dynamically at server startup, incorporating:
- Available language list from runtime detection via `getAvailableLanguages(runtimes)` [src/server.ts:142-142]().
- Bun performance note if `hasBunRuntime(runtimes)` is true [src/server.ts:337-337]().
- Usage guidance preferring `ctx_execute` over Bash for: API calls, test runners, git queries, and data processing [src/server.ts:333-335]().

**Sources:** [src/server.ts:141-155](), [src/server.ts:330-376](), [src/runtime.ts:40-74]()

---

## Execution Pipeline

```mermaid
graph TD
    ToolCall["MCP Tool Call<br/>ctx_execute(language, code, timeout, background, intent)"]
    
    SecurityCheck["Security Check<br/>evaluateCommandDenyOnly() / extractShellCommands()"]
    Instrument["JS/TS: Instrument Code<br/>Inject network tracking<br/>Wrap in async IIFE"]
    Execute["PolyglotExecutor.execute()<br/>Write script to tmpdir<br/>Spawn subprocess"]
    
    Timeout{{"Timeout?"}}
    Background{{"background=true?"}}
    ExitCheck{{"exitCode !== 0?"}}
    IntentCheck{{"intent provided<br/>&& output >5KB?"}}
    
    TimeoutPartial["Return partial output<br/>+ timeout note"]
    BgPartial["Detach process<br/>Return partial + 'backgrounded'"]
    Classify["classifyNonZeroExit()<br/>grep/head/tail → success"]
    IntentSearch["Intent Search<br/>Index + search + vocabulary"]
    
    Success["Return stdout"]
    Error["Return error with stderr"]
    
    ToolCall --> SecurityCheck
    SecurityCheck -->|"Denied"| Error
    SecurityCheck -->|"Allowed"| Instrument
    Instrument --> Execute
    Execute --> Timeout
    
    Timeout -->|"Yes"| Background
    Background -->|"Yes"| BgPartial
    Background -->|"No"| TimeoutPartial
    
    Timeout -->|"No"| ExitCheck
    ExitCheck -->|"Yes"| Classify
    Classify --> IntentCheck
    ExitCheck -->|"No"| IntentCheck
    
    IntentCheck -->|"Yes"| IntentSearch
    IntentCheck -->|"No"| Success
    
    IntentSearch --> Success
    TimeoutPartial --> Success
    BgPartial --> Success
```

**Sources:** [src/server.ts:377-535](), [src/executor.ts:181-285](), [src/security.ts:18-25]()

---

## Security Enforcement

Before execution, all code passes through server-side security checks:

**Shell Code:** `evaluateCommandDenyOnly()` evaluates the shell command string against Bash deny patterns from settings [src/server.ts:462-466](). Commands matching deny patterns (e.g., `sudo *`, `rm -rf /*`) are blocked immediately with an error response.

**Non-Shell Code:** The system uses `extractShellCommands()` to detect embedded shell invocations (e.g., Python's `subprocess.run()`, JavaScript's `child_process.exec()`) [src/server.ts:468-472](). Extracted commands are evaluated against Bash deny policies. If any match, execution is blocked.

Both checks implement fail-open behavior: if policy reading or evaluation throws, the code is allowed through. This ensures that server-side enforcement never blocks execution due to configuration errors — hooks remain the primary enforcement layer.

**Sources:** [src/server.ts:457-481](), [src/security.ts:18-25]()

---

## Network Tracking (JavaScript/TypeScript)

JavaScript and TypeScript code is instrumented before execution to track network bytes consumed inside the sandbox. This data never enters context but is recorded in session statistics via `sessionStats.bytesSandboxed`.

### Instrumentation Architecture

```mermaid
graph TB
    UserCode["User Code<br/>(original)"]
    
    Wrapped["Wrapped Code"]
    subgraph Instrumentation["Instrumentation Layer"]
        NetCounter["__cm_net counter<br/>(tracks bytes)"]
        ExitHook["process.on('exit')<br/>Report __CM_NET__: N"]
        FetchWrap["globalThis.fetch wrapper<br/>Clone response → count bytes"]
        RequireWrap["CJS require wrapper<br/>Shadow http/https modules"]
        HttpWrap["http.get/request wrappers<br/>Intercept 'data' events"]
    end
    
    AsyncMain["async __cm_main()<br/>{user code}<br/>.catch(e => exitCode=1)"]
    BgKeepAlive["background mode:<br/>setInterval(2147483647)"]
    
    UserCode --> Wrapped
    Wrapped --> Instrumentation
    Instrumentation --> AsyncMain
    AsyncMain --> BgKeepAlive
    
    FetchWrap -->|"arrayBuffer().byteLength"| NetCounter
    HttpWrap -->|"res.on('data', chunk.length)"| NetCounter
    NetCounter --> ExitHook
```

The instrumentation wraps user code in a closure that shadows `globalThis.fetch` and `require` for `http`/`https` modules [src/server.ts:391-442]().

1. **Shadows `globalThis.fetch`**: Intercepts responses, clones them, reads the body as `ArrayBuffer`, and adds `byteLength` to `__cm_net`.
2. **Shadows CJS `require`**: When `http` or `https` modules are required, returns a wrapper object that intercepts `.get()` and `.request()` calls.
3. **Wraps HTTP methods**: Injects callbacks that listen to `'data'` events on response objects, accumulating `chunk.length`.
4. **Reports on exit**: Attaches a `process.on('exit')` handler that writes `__CM_NET__:${bytes}\n` to stderr [src/server.ts:439-441]().

**Sources:** [src/server.ts:389-450]()

---

## PolyglotExecutor Pipeline

The `PolyglotExecutor` class manages the subprocess lifecycle:

### Temp Directory and Script Writing

The executor creates a temp directory using `mkdtempSync` within the OS temp dir, bypassing `TMPDIR` overrides that might pollute the project root [src/executor.ts:95-111](), [src/executor.ts:183-183]().

**Script Wrapping and Fixes:**
- **Go**: Wraps code in `package main` and `func main()` if missing [src/executor.ts:257-261]().
- **PHP**: Prepends `<?php\n` if missing [src/executor.ts:262-264]().
- **Elixir**: Prepend BEAM paths from `_build/dev/lib` if `mix.exs` exists [src/executor.ts:266-276]().
- **PowerShell**: Prefixes a UTF-8 BOM (`\uFEFF`) to ensure Windows PowerShell 5.1 correctly interprets UTF-8 scripts [src/executor.ts:82-92]().
- **Maven Fix**: On Windows, bare `mvn` tokens are rewritten to `mvn.cmd` to avoid MINGW path conversion bugs in the standard POSIX launcher [src/executor.ts:136-171]().

**Sources:** [src/executor.ts:82-92](), [src/executor.ts:136-171](), [src/executor.ts:257-276]()

### Command Building

The `buildCommand()` function maps each language to its runtime command [src/runtime.ts:214-292]().

| Language | Runtime | Command Pattern |
|----------|---------|-----------------|
| javascript | bun / node | `bun run {path}` or `node {path}` |
| typescript | bun / tsx / ts-node | `bun run {path}`, `tsx {path}`, or `ts-node {path}` |
| python | python3 / python | `python3 {path}` |
| shell | bash / sh / Git Bash (Win) | `bash {path}` |
| rust | rustc | Compile → run binary [src/executor.ts:190-192]() |
| csharp | dotnet-script | `dotnet-script {path}` |

**Rust Compilation:** `buildCommand()` returns `["__rust_compile_run__", filePath]` as a sentinel. The executor detects this and performs a two-stage compilation and execution [src/executor.ts:191-192]().

**Sources:** [src/runtime.ts:214-292](), [src/executor.ts:187-192]()

### Subprocess Spawning

```mermaid
graph TB
    Spawn["spawn(cmd, args, options)"]
    
    subgraph Options["Spawn Options"]
        CWD["cwd: projectRoot (shell)<br/>or tmpDir (others)"]
        Stdio["stdio: ['ignore', 'pipe', 'pipe']"]
        Env["env: #buildSafeEnv()<br/>Passthrough auth vars"]
        Shell["shell: true (Windows .cmd only)"]
        WinHide["windowsHide: true (Windows)"]
    end
    
    Spawn --> Options
    
    subgraph Streams["Stream Handling"]
        StdoutChunks["stdout.on('data')<br/>→ stdoutChunks[]"]
        StderrChunks["stderr.on('data')<br/>→ stderrChunks[]"]
        ByteCap["totalBytes check<br/>killTree() at hardCapBytes"]
    end
    
    Spawn --> Streams
    
    subgraph Timers["Timeout Management"]
        Timer["setTimeout(timeout)"]
        BgCheck{{"background?"}}
        Detach["proc.unref()<br/>add to backgroundedPids"]
        Kill["killTree(proc)"]
    end
    
    Timer --> BgCheck
    BgCheck -->|"Yes"| Detach
    BgCheck -->|"No"| Kill
    
    Close["proc.on('close', exitCode)<br/>Concat chunks → strings<br/>smartTruncate()"]
    
    Streams --> Close
```

**Working Directory:** Shell scripts execute in `projectRoot` (or a `cwd` override) [src/executor.ts:199-201](). Non-shell languages execute in `tmpDir` [src/executor.ts:201]().

**Windows Handle Safety:** On Windows, `windowsHide: true` is used to prevent visible console windows [src/executor.ts:59-61](). Temporary directory cleanup uses retries to handle lingering SQLite file handles (`-wal`/`-shm`) [src/executor.ts:183-195]().

**Sources:** [src/executor.ts:59-61](), [src/executor.ts:183-195](), [src/executor.ts:191-310]()

---

## Timeout and Background Modes

### Normal Timeout

When `timeout` milliseconds elapse without process completion:
1. `timedOut = true` [src/executor.ts:367]().
2. `killTree(proc)` terminates the process tree [src/executor.ts:368]().
3. Returns partial output with a timeout note [src/executor.ts:373]().

### Background Mode

When `background: true` and timeout elapses:
1. `proc.unref()` detaches the process from the parent [src/executor.ts:377]().
2. `proc.pid` is added to `#backgroundedPids` [src/executor.ts:378]().
3. Returns partial stdout with a "backgrounded" note [src/executor.ts:383]().

**Cleanup:** Background processes are killed via `cleanupBackgrounded()` when the server shuts down [src/executor.ts:171-179]().

**Sources:** [src/executor.ts:363-388](), [src/executor.ts:171-179]()

---

## Output Processing

### Smart Truncation

Both stdout and stderr pass through `charSafePrefix` and truncation logic [src/server.ts:492-493](). This ensures context window protection while preserving important error details.

### Exit Code Classification

Non-zero exits are passed through `classifyNonZeroExit()` [src/server.ts:488](). This distinguishes between functional non-zero exits (like `grep` not finding a match) and actual errors [src/exit-classify.ts:1-50]().

**Sources:** [src/exit-classify.ts:1-50](), [src/server.ts:488-505]()

### Intent-Driven Filtering

When `intent` is provided and output exceeds 5KB, the system indexes the output into FTS5 and performs a search [src/server.ts:510-518](). This implements the "Think-in-Code" philosophy where raw data stays in the sandbox while the LLM receives only relevant snippets.

**Sources:** [src/server.ts:510-518](), [src/server.ts:564-618]()

---

## Session Statistics Integration

Each successful execution:
1. Increments tool call counters via `persistToolCallCounter()` [src/server.ts:535]().
2. Emits execution events for the SessionDB via `emitSandboxExecuteEvent()` [src/server.ts:452]().
3. Records network bytes via `sessionStats.bytesSandboxed`.

**Sources:** [src/server.ts:444-455](), [src/session/event-emit.ts:54-55]()

---

## Error Handling

| Error Type | Cause | Response |
|------------|-------|----------|
| Security Denied | Matches deny pattern | Block message with matched pattern [src/server.ts:476]() |
| Runtime Missing | Language not available | `No {Language} runtime available` [src/runtime.ts:220]() |
| Timeout | Process exceeds timeout | `timedOut: true` + partial output [src/executor.ts:373]() |
| Output Cap Exceeded | Combined output >100MB | Kill + `[output capped]` [src/executor.ts:355]() |

**Sources:** [src/server.ts:525-533](), [src/executor.ts:351-356](), [src/runtime.ts:214-292]()

---

# Page: File Processing (ctx_execute_file)

# File Processing (ctx_execute_file)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/server.ts](src/server.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



## Purpose and Scope

The `ctx_execute_file` tool enables processing files without loading their contents into the AI's context window. It reads a target file into a `FILE_CONTENT` variable inside the sandboxed execution environment, allowing user-provided code to analyze, filter, or transform the content. Only the printed output from the processing code enters the context window, not the raw file contents.

This tool is distinct from `ctx_execute` ([#4.2]()), which executes code without file access, and from platform-native Read tools, which load entire file contents into context. For fetching and indexing web resources, see `ctx_fetch_and_index` ([#4.7]()).

**Primary use cases:**
- Log file analysis (grep patterns, count errors, extract stack traces)
- Data file processing (CSV parsing, JSON filtering, XML extraction)
- Large source file analysis (count functions, find TODOs, extract signatures)
- Any scenario where you need specific information from a file rather than reading the entire content

---

## When to Use ctx_execute_file

### Decision Matrix

| Scenario | Use ctx_execute_file | Use Read | Use ctx_execute |
|----------|---------------------|----------|-----------------|
| Extract specific data from log file | ✅ Yes | ❌ No | ❌ No |
| Count errors in 50KB file | ✅ Yes | ❌ No | ❌ No |
| Parse CSV and compute aggregates | ✅ Yes | ❌ No | ❌ No |
| Small config file (<5KB) | ⚠️ Optional | ✅ Yes | ❌ No |
| Run code without file access | ❌ No | ❌ No | ✅ Yes |
| Edit file contents | ❌ No | ❌ Use Write | ❌ No |

### Tool Description from MCP Registration

The tool is registered with the MCP server to handle complex file analysis tasks that would otherwise exhaust context limits.

**Sources:** [src/server.ts:626-667]()

---

## Execution Flow and Architecture

### Data Flow Diagram

```mermaid
graph TB
    subgraph "MCP_Tool_Call"
        INPUT["ctx_execute_file<br/>path: /logs/app.log<br/>language: python<br/>code: filter errors<br/>intent: HTTP 500"]
    end
    
    subgraph "Security_Checks"
        PATH_CHECK["checkFilePathDenyPolicy()<br/>Read deny patterns"]
        CODE_CHECK["checkNonShellDenyPolicy()<br/>Bash deny patterns"]
    end
    
    subgraph "PolyglotExecutor"
        WRAP["#wrapWithFileContent()<br/>Inject FILE_CONTENT variable"]
        EXEC["execute()<br/>Run in sandbox"]
    end
    
    subgraph "File_System"
        FILE["/logs/app.log<br/>500MB raw content<br/>NEVER enters context"]
    end
    
    subgraph "Sandbox_Environment"
        READ["fs.readFileSync()<br/>Load to FILE_CONTENT"]
        USER_CODE["User code:<br/>parse + filter + print"]
        STDOUT["stdout: 15 lines<br/>matching 'HTTP 500'"]
    end
    
    subgraph "Intent_Filtering"
        SIZE_CHECK{"output > 5KB?"}
        INDEX["intentSearch()<br/>Index + return snippets"]
        DIRECT["Return stdout"]
    end
    
    subgraph "Context_Window"
        RESULT["15 filtered lines<br/>~2KB in context<br/>498MB saved"]
    end
    
    INPUT --> PATH_CHECK
    PATH_CHECK --> CODE_CHECK
    CODE_CHECK --> WRAP
    
    WRAP --> EXEC
    FILE --> READ
    EXEC --> READ
    READ --> USER_CODE
    USER_CODE --> STDOUT
    
    STDOUT --> SIZE_CHECK
    SIZE_CHECK -->|Yes| INDEX
    SIZE_CHECK -->|No| DIRECT
    INDEX --> RESULT
    DIRECT --> RESULT
```

**Sources:** [src/server.ts:668-748](), [src/executor.ts:110-119]()

### Implementation Pipeline

1.  **Security validation**: Both file path and code are checked against deny patterns [src/server.ts:670-680]().
2.  **Code wrapping**: User code is wrapped with file-reading logic per language using the `#wrapWithFileContent()` helper in `PolyglotExecutor` [src/executor.ts:457-489]().
3.  **Sandboxed execution**: Combined code runs in the same sandbox as `ctx_execute` via `spawn` [src/executor.ts:181-202]().
4.  **Intent-driven filtering**: If output exceeds 5KB and `intent` is provided, automatic indexing into FTS5 occurs [src/server.ts:725-732]().
5.  **Exit code handling**: Non-zero exits are classified to determine if they represent a fatal error or expected tool output [src/server.ts:702-721]().

**Sources:** [src/server.ts:668-748](), [src/executor.ts:181-202]()

---

## FILE_CONTENT Variable Injection

### Language-Specific Wrapper Implementation

The `PolyglotExecutor` injects file-reading code before user code, creating variables that the LLM-generated code can reference directly.

```mermaid
graph LR
    subgraph "Injected_Variables"
        VAR1["FILE_CONTENT_PATH<br/>absolute path string"]
        VAR2["file_path<br/>lowercase alias"]
        VAR3["FILE_CONTENT<br/>file contents string"]
    end
    
    subgraph "User_Code"
        CODE["User-provided code<br/>can reference any variable"]
    end
    
    VAR1 --> CODE
    VAR2 --> CODE
    VAR3 --> CODE
```

### Per-Language Wrapper Details

| Language | File Read Method | Variable Naming | Special Handling |
| :--- | :--- | :--- | :--- |
| JavaScript/TypeScript | `require("fs").readFileSync()` | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | CJS require used [src/executor.ts:464-466]() |
| Python | `open().read()` with context manager | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | UTF-8 encoding explicit [src/executor.ts:467-468]() |
| Shell | `FILE_CONTENT=$(cat ...)` | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | Single-quote escaping [src/executor.ts:469-473]() |
| Ruby | `File.read()` | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | UTF-8 encoding explicit [src/executor.ts:474-475]() |
| Go | `os.ReadFile()` | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | Wrapped in `main()` function [src/executor.ts:476-477]() |
| Rust | `fs::read_to_string()` | `file_content`, `file_path`, `file_content_path` | Snake\_case convention [src/executor.ts:478-479]() |
| PHP | `file_get_contents()` | `$FILE_CONTENT`, `$file_path`, `$FILE_CONTENT_PATH` | Dollar-sign prefix [src/executor.ts:480-481]() |
| Perl | `open()` with slurp mode | `$FILE_CONTENT`, `$file_path`, `$FILE_CONTENT_PATH` | UTF-8 encoding layer [src/executor.ts:482-483]() |
| R | `readLines()` + `paste()` | `FILE_CONTENT`, `file_path`, `FILE_CONTENT_PATH` | Lines joined with `\n` [src/executor.ts:484-485]() |
| Elixir | `File.read!()` | `file_content`, `file_path`, `file_content_path` | Snake\_case convention [src/executor.ts:486-487]() |

**Sources:** [src/executor.ts:457-489]()

### Shell Example with Special Character Handling

The shell wrapper uses single-quote escaping to prevent variable expansion in paths containing `$`, backticks, or `!`. The logic replaces single quotes with `'\''` to safely wrap the path [src/executor.ts:471]().

```bash
FILE_CONTENT_PATH='/path/with/$SHOULD_NOT_EXPAND'
file_path='/path/with/$SHOULD_NOT_EXPAND'
FILE_CONTENT=$(cat '/path/with/$SHOULD_NOT_EXPAND')
# User code runs here
```

**Sources:** [src/executor.ts:457-489]()

---

## Intent-Driven Filtering

### Automatic Indexing Threshold

When output exceeds **5,000 bytes** and an `intent` parameter is provided, the tool triggers `intentSearch()` [src/server.ts:725-732]().

```mermaid
graph TB
    subgraph "Execution"
        RUN["executeFile()<br/>Process file content"]
        OUTPUT["stdout: 50KB"]
    end
    
    subgraph "Size_Check"
        CHECK{"output > 5KB<br/>AND<br/>intent provided?"}
    end
    
    subgraph "Direct_Path"
        RETURN_FULL["Return full stdout<br/>50KB in context"]
    end
    
    subgraph "Intent_Path"
        INDEX_CALL["intentSearch(stdout, intent, source)<br/>Index full output to FTS5"]
        SEARCH["searchWithFallback(intent)<br/>Porter → Trigram → Fuzzy"]
        SNIPPETS["Return: section titles + previews<br/>~2KB in context"]
    end
    
    RUN --> OUTPUT
    OUTPUT --> CHECK
    CHECK -->|No| RETURN_FULL
    CHECK -->|Yes| INDEX_CALL
    INDEX_CALL --> SEARCH
    SEARCH --> SNIPPETS
```

**Sources:** [src/server.ts:725-732](), [src/server.ts:564-617]()

### Source Label Pattern

Intent-indexed content uses specific source labels: `file:{path}` for success, and `file:{path}:error` for non-zero exits [src/server.ts:710, 729](). This allows targeted searches using the `source` filter in `ctx_search`.

**Sources:** [src/server.ts:706-732]()

---

## Security Model

### Dual-Layer Security Checks

Unlike `ctx_execute`, this tool validates both the file being accessed and the code being run.

```mermaid
graph TB
    subgraph "Input_Validation"
        PATH["File path<br/>/secrets/database.yml"]
        CODE["Processing code<br/>grep + curl upload"]
    end
    
    subgraph "Layer_1_File_Path"
        READ_DENY["Read deny patterns<br/>from settings.json"]
        PATH_CHECK["evaluateFilePath()<br/>glob matching"]
        PATH_RESULT{"Denied?"}
    end
    
    subgraph "Layer_2_Code_Security"
        BASH_DENY["Bash deny patterns<br/>from settings.json"]
        SHELL_CHECK{"language == shell?"}
        CODE_CHECK_SHELL["evaluateCommandDenyOnly()"]
        CODE_CHECK_OTHER["extractShellCommands() +<br/>evaluateCommandDenyOnly()"]
        CODE_RESULT{"Denied?"}
    end
    
    subgraph "Execution"
        ALLOWED["Proceed to executeFile()"]
    end
    
    subgraph "Blocked"
        BLOCK_PATH["Error: File access blocked<br/>by security policy"]
        BLOCK_CODE["Error: Command blocked<br/>by security policy"]
    end
    
    PATH --> PATH_CHECK
    READ_DENY --> PATH_CHECK
    PATH_CHECK --> PATH_RESULT
    PATH_RESULT -->|Yes| BLOCK_PATH
    PATH_RESULT -->|No| SHELL_CHECK
    
    CODE --> SHELL_CHECK
    SHELL_CHECK -->|Yes| CODE_CHECK_SHELL
    SHELL_CHECK -->|No| CODE_CHECK_OTHER
    BASH_DENY --> CODE_CHECK_SHELL
    BASH_DENY --> CODE_CHECK_OTHER
    
    CODE_CHECK_SHELL --> CODE_RESULT
    CODE_RESULT -->|Yes| BLOCK_CODE
    CODE_RESULT -->|No| ALLOWED
```

**Sources:** [src/server.ts:670-680]()

### File Path Security Check

The tool calls `checkFilePathDenyPolicy(path, "execute_file")` [src/server.ts:670-671](). This leverages `evaluateFilePath` which matches against glob patterns defined in `settings.json` [src/security.ts:23]().

**Sources:** [src/server.ts:670-671](), [src/security.ts:21-25]()

### Code Security Check

For shell execution, `evaluateCommandDenyOnly()` is called on the raw code [src/server.ts:675](). For other languages, `extractShellCommands()` identifies embedded shell calls (like `os.system` in Python) to prevent sandbox escapes [src/security.ts:20](), followed by individual command evaluation [src/server.ts:678]().

**Sources:** [src/server.ts:674-680](), [src/security.ts:18-25]()

---

## Timeout and Error Handling

### Timeout Behavior

The default timeout is 30,000ms [src/server.ts:654-658](). If exceeded, the process tree is terminated via `killTree` and a timeout error is returned to the context [src/server.ts:690-699]().

**Sources:** [src/server.ts:690-699]()

### Non-Zero Exit Code Classification

The system uses `classifyNonZeroExit()` to determine if a non-zero exit code is a failure or simply a tool like `grep` finding no matches [src/server.ts:702-721](). Even on error, if the output is large, intent filtering is applied to help the LLM diagnose the failure [src/server.ts:706-714]().

**Sources:** [src/server.ts:702-721](), [src/exit-classify.ts:1-30]()

---

## Performance and Analytics

The `AnalyticsEngine` tracks the efficiency of these calls by comparing `bytesProcessed` (the size of the raw file) against `bytesReturned` (the size of the filtered output) [src/session/analytics.ts:62](). This data is exposed via `ctx_stats` to demonstrate the context window savings, which typically reach 94-99% for large log files [src/server.ts:105-114]().

**Sources:** [src/server.ts:105-114](), [src/session/analytics.ts:62]()

---

# Page: Content Indexing (ctx_index)

# Content Indexing (ctx_index)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db-base.ts](src/db-base.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/server.ts](src/server.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



**Purpose**: This page documents the `ctx_index` MCP tool and the underlying `ContentStore` class that chunks content into searchable sections and stores them in an FTS5 (Full-Text Search) SQLite database. Content indexing is the first stage of the knowledge base system—indexed content can later be retrieved via `ctx_search` (see [4.5]()).

---

## Overview

The `ctx_index` tool accepts raw content (markdown, plain text, or JSON) and breaks it into semantically meaningful chunks that preserve structure:

- **Markdown**: Split by headings (H1-H4), keeping code blocks intact. [src/store.ts:752-869]()
- **Plain text**: Split by blank-line sections or fixed-line groups with overlap. [src/store.ts:871-919]()
- **JSON**: Split by key paths (object keys) or array batching with identity detection. [src/store.ts:921-1056]()

Each chunk is inserted into two FTS5 virtual tables (`chunks` with Porter stemming and `chunks_trigram` for substring matching) to enable the multi-layer search fallback. [src/store.ts:202-216]()

**Key constraint**: Content is deduplicated by source label. Re-indexing the same label (e.g., `execute:shell:npm run build`) deletes previous chunks and replaces them with new content. [src/store.ts:435-456]()

**Ephemeral storage**: The FTS5 database is process-local (`/tmp/context-mode-{PID}.db`) and is cleaned up when stale processes are detected. [src/store.ts:160-182]()

Sources: [src/server.ts:15-16](), [src/store.ts:136-178](), [src/store.ts:429-466]()

---

## Tool Interface

### MCP Tool: `ctx_index`

The tool is registered in `src/server.ts` and handles either direct content or file paths. [src/server.ts:755-836]()

```typescript
{
  content?: string;   // Raw text/markdown to index
  path?: string;      // OR file path to read and index
  source?: string;    // Label for the indexed content
}
```

**Implementation Detail**: If `path` is provided, the tool reads the file using `readFileSync` and determines the source label from the filename if no `source` is explicitly provided. [src/server.ts:773-785]()

**When to use**:
- Documentation from Context7 or Skills.
- API references (endpoint details, response schemas).
- Large `tools/list` output from other MCP servers.
- Any content with code examples that must remain intact. [src/store.ts:840-858]()

Sources: [src/server.ts:755-792](), [src/server.ts:793-835]()

---

## ContentStore Class Architecture

The `ContentStore` manages the SQLite lifecycle and indexing logic.

```mermaid
graph TB
    subgraph "MCP Tool Entry"
        CTX_INDEX["ctx_index tool<br/>(server.ts:755)"]
    end
    
    subgraph "ContentStore Class (store.ts:136)"
        STORE["ContentStore<br/>constructor(dbPath)"]
        INDEX_MD["index()<br/>(store.ts:344)"]
        INDEX_PLAIN["indexPlainText()<br/>(store.ts:369)"]
        INDEX_JSON["indexJSON()<br/>(store.ts:396)"]
        INSERT["#insertChunks()<br/>(store.ts:429)"]
    end
    
    subgraph "Chunking Strategies"
        CHUNK_MD["#chunkMarkdown()<br/>(store.ts:752)"]
        CHUNK_PLAIN["#chunkPlainText()<br/>(store.ts:871)"]
        WALK_JSON["#walkJSON()<br/>(store.ts:921)"]
    end
    
    subgraph "SQLite FTS5 Storage"
        DB_LOAD["loadDatabase()<br/>(db-base.ts:191)"]
        SOURCES["sources table"]
        CHUNKS_PORTER["chunks (porter)"]
        CHUNKS_TRI["chunks_trigram"]
    end
    
    CTX_INDEX --> INDEX_MD
    INDEX_MD --> CHUNK_MD
    INDEX_PLAIN --> CHUNK_PLAIN
    INDEX_JSON --> WALK_JSON
    
    CHUNK_MD --> INSERT
    CHUNK_PLAIN --> INSERT
    WALK_JSON --> INSERT
    
    INSERT --> SOURCES
    INSERT --> CHUNKS_PORTER
    INSERT --> CHUNKS_TRI
    STORE --> DB_LOAD
```

**Diagram: Content Indexing Pipeline**

The `ContentStore` uses `loadDatabase()` from `src/db-base.ts` to select the best available SQLite driver (`node:sqlite` vs `better-sqlite3`). [src/db-base.ts:191-230]()

Sources: [src/store.ts:136-178](), [src/store.ts:344-466](), [src/db-base.ts:191-230]()

---

## Chunking Strategies

### Markdown Chunking
**Method**: `#chunkMarkdown(text: string): Chunk[]` [src/store.ts:752-869]()

Markdown is split by H1-H4 headings and horizontal rules. It explicitly tracks code blocks using a stateful line-by-line parser to ensure code fences are never split. [src/store.ts:840-858]()

**Oversized Chunks**: If a section between headings exceeds `MAX_CHUNK_BYTES` (4096 bytes), it is further split at paragraph boundaries (`\n\n`). [src/store.ts:772-803]()

### Plain Text Chunking
**Method**: `indexPlainText(content: string, source: string): IndexResult` [src/store.ts:369-385]()

The strategy adapts to the content structure:
1. **Natural Sections**: If 3-200 blank-line sections exist and are < 5KB, it splits by blank lines. [src/store.ts:876-892]()
2. **Fixed Windows**: Otherwise, it uses 20-line groups with a 2-line overlap to preserve context across boundaries. [src/store.ts:894-918]()

### JSON Chunking
**Method**: `indexJSON(content: string, source: string): IndexResult` [src/store.ts:396-420]()

JSON is recursively walked to create "key-path" chunks (e.g., `api > users > [0]`). For arrays, it attempts to find an "identity field" (like `id`, `name`, or `title`) to create readable titles like `users > Alice`. [src/store.ts:1020-1056]()

Sources: [src/store.ts:752-1056](), [tests/store.test.ts:119-207]()

---

## Database Schema and FTS5

The system initializes a fresh FTS5 schema with 8 user columns. [tests/store.test.ts:52-76]()

```mermaid
classDiagram
    class sources {
        INTEGER id
        TEXT label
        INTEGER chunk_count
        TEXT indexed_at
    }
    class chunks_FTS5 {
        TEXT title
        TEXT content
        INTEGER source_id
        TEXT content_type
        TEXT source_category
        TEXT session_id
        TEXT event_id
        TEXT timestamp
    }
    sources "1" -- "*" chunks_FTS5 : source_id
```

**FTS5 Tables**:
- **`chunks`**: Uses `tokenize='porter unicode61'` for linguistic stemming. [tests/store.test.ts:116-122]()
- **`chunks_trigram`**: Uses `tokenize='trigram'` for substring and partial matching. [tests/store.test.ts:123-129]()

**Vocabulary**: A separate `vocabulary` table stores unique words for Levenshtein-based fuzzy correction. [src/store.ts:735-748]()

Sources: [src/store.ts:190-222](), [tests/store.test.ts:52-94]()

---

## Performance and Maintenance

### Atomic Deduplication
When indexing a source that already exists, the `ContentStore` uses a transaction to delete all previous chunks associated with that label before inserting new ones. [src/store.ts:435-456]()

### Stale DB Cleanup
Since `ContentStore` uses ephemeral databases in `tmpdir()`, the server runs `cleanupStaleDBs()` on startup. This function scans for `context-mode-{PID}.db` files, checks if the PID is still alive using `process.kill(pid, 0)`, and unlinks the files if the process is dead. [src/store.ts:160-182]()

### Distinctive Terms
To help the LLM search effectively, `getDistinctiveTerms()` calculates an IDF-like score for words in a source, prioritizing rare terms and code identifiers (underscores/camelCase). [src/store.ts:665-709]()

Sources: [src/store.ts:160-182](), [src/store.ts:429-466](), [src/store.ts:665-709]()

---

# Page: Content Search (ctx_search)

# Content Search (ctx_search)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/db-base.ts](src/db-base.ts)
- [src/search/ctx-search-schema.ts](src/search/ctx-search-schema.ts)
- [src/search/flood-guard.ts](src/search/flood-guard.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/server.ts](src/server.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [tests/core/search-flood-guard.test.ts](tests/core/search-flood-guard.test.ts)
- [tests/core/search-project-filter.test.ts](tests/core/search-project-filter.test.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



**Purpose**: Search indexed content in the FTS5 knowledge base using a 3-layer fallback strategy (Porter stemming → Trigram substring → Fuzzy correction) with progressive throttling via `FloodGuard` to prevent context flooding.

**Scope**: This page covers the `ctx_search` tool, its search algorithms, snippet extraction, and throttling mechanism. For indexing content, see [Content Indexing (ctx_index)](#4.4). For batch operations that combine execution with search, see [Batch Execution (ctx_batch_execute)](#4.6).

---

## Tool Schema and Parameters

The `ctx_search` tool is defined in the `McpServer` registry and uses a schema built by `buildCtxSearchInputSchema`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `queries` | `string[]` | required | Array of search queries. Batch ALL questions in one call. |
| `limit` | `number` | `3` | Maximum results per query (subject to throttling). |
| `source` | `string` | optional | Filter to specific indexed source (partial match via SQL LIKE). |
| `project` | `string` | optional | Scope search to a specific project directory (only in shared-DB mode). |

**Key design decision**: The tool accepts `queries` (plural array) to encourage batching multiple searches into a single round trip. A single `query` string is also accepted for backward compatibility but normalized to an array internally via `buildCtxSearchInputSchema`.

**Sources**: [src/server.ts:143-146](), [src/search/ctx-search-schema.ts:15-58](), [src/server.ts:21345-21370]()

---

## Three-Layer Search Fallback

The search architecture implements 8 distinct attempts across 3 layers, progressing from precise to fuzzy matching. Each layer uses a different FTS5 tokenizer or correction strategy.

### Search Strategy Flow

```mermaid
graph TB
    Query["Search Query"]
    
    subgraph "Layer 1: Porter Stemming"
        L1A["1a: Porter AND<br/>Precise multi-term match"]
        L1B["1b: Porter OR<br/>Broaden when AND fails"]
    end
    
    subgraph "Layer 2: Trigram Tokenizer"
        L2A["2a: Trigram AND<br/>Substring match all terms"]
        L2B["2b: Trigram OR<br/>Substring match any term"]
    end
    
    subgraph "Layer 3: Fuzzy Correction"
        L3["3: Levenshtein Correction<br/>kuberntes→kubernetes"]
        Retry["Retry L1a→L1b→L2a→L2b<br/>with corrected query"]
    end
    
    Query --> L1A
    L1A -->|"Results > 0"| Return["Return with<br/>matchLayer: 'rrf'"]
    L1A -->|"Results = 0"| L1B
    L1B -->|"Results > 0"| Return
    L1B -->|"Results = 0"| L2A
    L2A -->|"Results > 0"| ReturnTri["Return with<br/>matchLayer: 'rrf'"]
    L2A -->|"Results = 0"| L2B
    L2B -->|"Results > 0"| ReturnTri
    L2B -->|"Results = 0"| L3
    L3 --> Retry
    Retry -->|"Results > 0"| ReturnFuzzy["Return with<br/>matchLayer: 'rrf-fuzzy'"]
    Retry -->|"Results = 0"| Empty["Return empty array"]
```

**Sources**: [src/store.ts:564-631](), [tests/core/search.test.ts:42-117]()

### Layer 1: Porter Stemming (FTS5 MATCH)

Uses FTS5's built-in `porter unicode61` tokenizer, which applies standard Porter stemming at index time.

**Attempt 1a: Porter AND**
```sql
SELECT ... FROM chunks 
WHERE chunks MATCH '"term1" "term2" "term3"'
ORDER BY bm25(chunks, 2.0, 1.0)
```
Title matches weighted 2x higher than content matches via BM25 weights `(2.0, 1.0)`.

**Attempt 1b: Porter OR**
Fallback when AND finds nothing. Any term can match (stemmed).

**Sources**: [src/store.ts:470-497](), [src/store.ts:88-111](), [tests/store.test.ts:116-122]()

### Layer 2: Trigram Tokenizer

FTS5 trigram tokenizer enables substring matching without requiring full word boundaries.

**Attempt 2a: Trigram AND**
```sql
SELECT ... FROM chunks_trigram 
WHERE chunks_trigram MATCH '"term1" "term2" "term3"'
ORDER BY bm25(chunks_trigram, 2.0, 1.0)
```

**Attempt 2b: Trigram OR**
Fallback when AND fails. Any trigram-compatible term can match.

**Sources**: [src/store.ts:499-534](), [src/store.ts:113-125](), [tests/store.test.ts:123-129]()

### Layer 3: Fuzzy Correction (Levenshtein)

The system applies Levenshtein edit distance to `vocabulary` terms and retries the search with corrected terms.

**Edit distance thresholds**:
- Words ≤ 4 chars: max 1 edit
- Words 5-12 chars: max 2 edits
- Words > 12 chars: max 3 edits

**Sources**: [src/store.ts:127-148](), [src/store.ts:536-562](), [tests/core/search.test.ts:73-87]()

---

## Progressive Throttling (FloodGuard)

The `FloodGuard` class implements time-windowed throttling to prevent context flooding. Throttling is bucketed per agent-context key to support parallel subagents.

### Throttling Levels

| Call Count | Status | Results/Query | Behavior |
|------------|--------|---------------|----------|
| 1-3 | Normal | `min(limit, 2)` | Full search, no warning |
| 4-8 | Throttled | `1` | `softCapped: true`, warning message appended |
| 9+ | Blocked | N/A | `blocked: true`, error response |

**Sources**: [src/search/flood-guard.ts:10-58](), [tests/core/search-flood-guard.test.ts:24-106]()

---

## Smart Snippet Extraction

Search results use `extractSnippet` to find match positions instead of naive truncation.

### Extraction Algorithm

```mermaid
graph TB
    Content["Full chunk content"]
    Query["Search query"]
    Highlighted["FTS5 highlight() output<br/>with STX/ETX markers"]
    
    Content --> ParseMarkers["positionsFromHighlight()<br/>Parse STX (0x02) markers<br/>to find match offsets"]
    Highlighted --> ParseMarkers
    
    ParseMarkers --> Positions["Array of match<br/>character offsets"]
    
    Positions --> Windows["Build 300-char windows<br/>around each position"]
    Windows --> Merge["Merge overlapping windows"]
    Merge --> Budget["Collect windows until<br/>1500-char budget"]
    Budget --> Format["Add ellipsis markers<br/>at boundaries"]
    Format --> Snippet["Extracted snippet"]
```

**Sources**: [src/server.ts:206-324](), [tests/core/search.test.ts:24]()

---

## Project-Scoped Search (#737)

In shared-DB mode, `ctx_search` can scope results to a specific project using a two-step IN-clause strategy.

1. **Session Resolution**: `SessionDB.getSessionIdsForProject(projectDir)` retrieves all session IDs attributed to the target project.
2. **Filtered Search**: `ContentStore.searchWithFallback` accepts a `sessionIdAllowSet` to restrict chunks to those session IDs (plus legacy unattributed chunks).

**Sources**: [src/search/unified.ts:91-103](), [src/store.ts:470-497](), [tests/core/search-project-filter.test.ts:48-161]()

---

## Unified Multi-Source Search

`searchAllSources` merges results from three distinct origins:
1. **ContentStore**: Current session indexed content (BM25 ranked).
2. **SessionDB**: Prior session events (Timeline only).
3. **Auto-Memory**: Platform-specific memory (e.g., Claude Code `memory.json`).

**Sources**: [src/search/unified.ts:70-176](), [tests/core/search.test.ts:22]()

---

## Integration with Knowledge Base

```mermaid
graph LR
    subgraph "MCP Tool Layer"
        CtxSearch["ctx_search tool<br/>(src/server.ts)"]
    end
    
    subgraph "ContentStore Class"
        SearchWithFallback["searchWithFallback()<br/>(src/store.ts:564)"]
        Search["search()<br/>Porter AND/OR<br/>(src/store.ts:470)"]
        SearchTrigram["searchTrigram()<br/>Trigram AND/OR<br/>(src/store.ts:499)"]
        FuzzyCorrect["fuzzyCorrect()<br/>Levenshtein<br/>(src/store.ts:536)"]
    end
    
    subgraph "FTS5 Tables"
        ChunksPorter["chunks<br/>tokenize='porter'"]
        ChunksTrigram["chunks_trigram<br/>tokenize='trigram'"]
        Vocabulary["vocabulary<br/>fuzzy lookup"]
    end
    
    CtxSearch --> SearchWithFallback
    SearchWithFallback --> Search
    SearchWithFallback --> SearchTrigram
    SearchWithFallback --> FuzzyCorrect
    
    Search --> ChunksPorter
    SearchTrigram --> ChunksTrigram
    FuzzyCorrect --> Vocabulary
    FuzzyCorrect --> Search
    FuzzyCorrect --> SearchTrigram
```

**Sources**: [src/store.ts:15-18](), [src/store.ts:470-631](), [src/server.ts:143-154]()

---

# Page: Batch Execution (ctx_batch_execute)

# Batch Execution (ctx_batch_execute)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/server.ts](src/server.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)

</details>



This document covers the `ctx_batch_execute` MCP tool, which executes multiple shell commands and searches their output in a single round trip. This is the primary tool for efficient context window management, replacing 30+ individual `ctx_execute` and `ctx_search` calls with one optimized operation that achieves 94-99% context savings (986 KB → 62 KB in benchmark scenarios).

For individual command execution without search, see [Code Execution (ctx_execute)](#4.2). For manual content indexing, see [Content Indexing (ctx_index)](#4.4). For standalone search operations, see [Content Search (ctx_search)](#4.5).

---

## Purpose and Design Philosophy

The `ctx_batch_execute` tool addresses a fundamental inefficiency in iterative AI workflows: the round-trip cost of running commands and searching their output. Without batching, a typical repository research task requires:
- 5-10 execute calls (README, package.json, git log, directory structure, test output)
- 8-12 search calls (finding specific sections in the accumulated output)
- 13-22 total round trips, each adding latency and context overhead

`ctx_batch_execute` collapses this into a single operation: execute all commands sequentially, index all output into the FTS5 knowledge base, run all search queries, and return only the matching sections. This eliminates intermediate round trips and keeps raw output in the sandbox.

Sources: [src/server.ts:1211-1405](), [README.md:40-51]()

---

## Input Schema

The tool accepts three parameters, defined using Zod in the tool registry:

```typescript
{
  commands: Array<{
    label: string,    // Section header for output (e.g., "README", "Package.json")
    command: string   // Shell command to execute
  }>,
  queries: Array<string>,  // Search queries to run against indexed output
  timeout?: number          // Max execution time in ms (default: 60000)
}
```

**Commands** are executed sequentially in the order provided. Each command's output is labeled with its `label` field as a markdown heading (`# Label`), which becomes the section title in the indexed knowledge base.

**Queries** are search questions that extract information from the indexed output. The tool returns the top 3 matching sections per query with smart snippet extraction focused around match positions.

**Timeout** applies to the entire batch. The default is set by `AGY_DEFAULT_EXEC_TIMEOUT_MS`. If exceeded during execution, remaining commands are marked as skipped and existing output is indexed and searched normally.

Sources: [src/server.ts:1222-1240](), [src/server.ts:47-47]()

---

## Execution Model

### Natural Language to Code Entity Space: Execution Flow
This diagram bridges the intent of "running a batch" to the internal classes and functions that handle the data.

```mermaid
graph TB
    subgraph "Natural Language Intent"
        Intent["'Run these commands and find X'"]
    end

    subgraph "Code Entity Space (src/server.ts)"
        Handler["ctx_batch_execute handler"]
        Loop["Sequential Loop"]
        SecCheck["security.ts: evaluateCommandDenyOnly"]
        Exec["executor.ts: PolyglotExecutor.execute"]
        Trunc["truncate.ts: smartTruncate"]
    end

    subgraph "Storage & Retrieval"
        Store["store.ts: ContentStore.index"]
        Search["search/unified.ts: searchAllSources"]
    end

    Intent --> Handler
    Handler --> SecCheck
    SecCheck --> Loop
    Loop --> Exec
    Exec --> Trunc
    Trunc --> Store
    Store --> Search
    Search --> Handler
```
Sources: [src/server.ts:1249-1300](), [src/executor.ts:1-50](), [src/security.ts:10-40]()

### Sequential Execution with Per-Command Truncation

Each command executes in its own subprocess with an independent `smartTruncate` budget (~100KB). This prevents failure modes where concatenating all commands into a single script caused `smartTruncate`'s 60% head + 40% tail strategy to silently drop middle commands. The `PolyglotExecutor` is utilized for these executions, ensuring consistent environment handling across languages.

The implementation tracks elapsed time and calculates remaining time for each command. If timeout is exceeded during a command's execution, the current output is captured (potentially partial) and remaining commands are skipped with a placeholder message.

Sources: [src/server.ts:1260-1290](), [src/truncate.ts:1-20](), [src/executor.ts:13-13]()

### Timeout Handling

```mermaid
stateDiagram-v2
    [*] --> Executing
    Executing --> CheckTime: After each command
    CheckTime --> Executing: Time remaining
    CheckTime --> PartialCapture: Timeout exceeded
    PartialCapture --> SkipRemaining
    SkipRemaining --> IndexAndSearch
    IndexAndSearch --> [*]
    
    Executing --> Complete: All commands done
    Complete --> IndexAndSearch
```

When the batch timeout is exceeded:
1. Current command's output is included (may be partial if subprocess timed out)
2. Remaining commands are added to output with: `# CommandLabel\n\n(skipped — batch timeout exceeded)\n`
3. Indexing and search proceed normally with available output
4. Response indicates timeout with: `(skipped — batch timeout exceeded)`

Sources: [src/server.ts:1260-1293]()

---

## Automatic Indexing

### Markdown Heading Chunking

The concatenated output is structured as markdown with heading labels. This format is passed to the `ContentStore.index()` method with `source` set to `batch:Label1,Label2,...` (truncated at 80 chars). The markdown chunker in `ContentStore` splits by heading boundaries, preserving each command's output as a distinct searchable section.

Sources: [src/server.ts:1300-1315](), [src/store.ts:15-15]()

### Section Inventory

After indexing, the tool builds an inventory by querying the knowledge base. This inventory appears in the output before search results, showing what sections are available for follow-up queries.

Sources: [src/server.ts:1320-1330]()

---

## Two-Tier Search Strategy

### Natural Language to Code Entity Space: Search Fallback
This diagram maps the search process from the user's query to the specific fallback mechanisms in the unified search engine.

```mermaid
graph TB
    subgraph "Query Intent"
        UserQuery["'Find the auth logic'"]
    end

    subgraph "Unified Search (src/search/unified.ts)"
        Tier1["Tier 1: Scoped Search (source_id)"]
        Tier2["Tier 2: Global Fallback (No filter)"]
        Porter["Porter Stemming (BM25)"]
        Trigram["Trigram Match"]
        Fuzzy["Levenshtein Fuzzy"]
    end

    subgraph "Output Formatting"
        Warn["Warning: 'No results in current batch...'"]
        Snippets["3KB Smart Snippets"]
    end

    UserQuery --> Tier1
    Tier1 --> Porter
    Porter -->|No Match| Trigram
    Trigram -->|No Match| Fuzzy
    Fuzzy -->|No Match| Tier2
    Tier2 --> Porter
    Tier2 -->|Match| Warn
    Warn --> Snippets
    Porter -->|Match| Snippets
```
Sources: [src/search/unified.ts:58-58](), [src/server.ts:1340-1360]()

### Tier 1: Scoped Search with Fallback

The primary search strategy queries the current batch's output using the `source` filter. The `searchAllSources` method attempts multiple search strategies in order, including Porter stemming and Trigram tokenization via the `ContentStore`.

Sources: [src/server.ts:1342-1345](), [src/search/unified.ts:58-58]()

### Tier 2: Global Fallback with Cross-Source Warning

If the scoped search returns no results, the tool retries without the `source` filter, searching all previously indexed content in the knowledge base. When Tier 2 returns results, a warning is injected to indicate the content came from a different indexing operation.

Sources: [src/server.ts:1346-1358]()

### Snippet Extraction

Search results use 3KB snippets (double the normal 1.5KB limit) to address the "tiny-fragment" problem. The extraction logic locates query term matches using FTS5 highlight markers and returns windows around those positions.

Sources: [src/server.ts:1362-1363]()

---

## Output Format

The tool returns a structured markdown response with four sections:

1.  **Summary Header**: High-level metrics (commands executed, lines processed).
2.  **Section Inventory**: List of all indexed sections with byte sizes.
3.  **Query Results**: For each query, a section containing 3KB smart snippets and source labels.
4.  **Searchable Terms**: Distinctive terms from the indexed content via TF-IDF scoring for vocabulary hints.

Sources: [src/server.ts:1381-1395]()

---

## Security and Deny Policies

Each command is checked against Bash deny patterns before execution using `evaluateCommandDenyOnly`. If any command matches a deny pattern (e.g., `sudo *`, `rm -rf /*`), the entire batch is blocked.

Sources: [src/server.ts:1246-1250](), [src/security.ts:19-19]()

---

## Usage Examples

### Repository Research
Used to gather initial context about a project by reading core files and git history in one trip.

### Log Analysis
Processes large log files and extracts only matching error patterns using multiple grep commands and specific queries.

Sources: [README.md:45-50]()

---

## Performance and Tracking

The tool reports detailed metrics via `trackResponse`. These metrics appear in `ctx_stats` and help monitor the 94-99% context savings achieved by keeping raw output in the sandbox and only returning relevant snippets. Analytics are aggregated by the `AnalyticsEngine`.

Sources: [src/server.ts:1310](), [src/server.ts:1396-1398](), [src/session/analytics.ts:73-73]()

---

# Page: Fetch and Index (ctx_fetch_and_index)

# Fetch and Index (ctx_fetch_and_index)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server.ts](src/server.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)

</details>



## Purpose and Scope

The `ctx_fetch_and_index` tool fetches content from URLs, converts it to a searchable format, indexes it into the FTS5 knowledge base, and returns a compact preview. This tool is a context-efficient alternative to native `WebFetch` tools by keeping raw HTML out of the AI's context window—only a ~3KB markdown preview is returned, while the full content remains searchable via `ctx_search`.

For general content indexing (from strings or files), see [Content Indexing (ctx_index)](./4.4). For searching indexed content, see [Content Search (ctx_search)](./4.5). For batch operations that combine execution and search, see [Batch Execution (ctx_batch_execute)](./4.6).

---

## Tool Registration and Schema

The tool is registered as `ctx_fetch_and_index` with two parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `url` | string | Yes | The URL to fetch and index |
| `source` | string | No | Label for indexed content (defaults to URL) |

The tool returns a markdown-formatted response containing:
- Indexing statistics (chunk count, total KB)
- Search usage instructions
- A ~3KB preview of the converted content
- Truncation notice if content exceeds preview limit

**Sources:** [src/server.ts:1065-1083]()

---

## Architecture: Fetch-Detect-Route-Index Pipeline

```mermaid
graph TB
    TOOL["ctx_fetch_and_index<br/>(tool handler)"]
    BUILD["buildFetchCode()<br/>(line 1012)"]
    EXEC["PolyglotExecutor.execute()<br/>(JavaScript subprocess)"]
    TEMP["temp file<br/>(/tmp/ctx-fetch-*.dat)"]
    DETECT["Content-Type Detection<br/>(response headers)"]
    
    subgraph "Subprocess (JavaScript)"
        FETCH["fetch(url)"]
        CT_CHECK{"Content-Type?"}
        HTML_CONV["Turndown conversion<br/>(HTML→Markdown)"]
        JSON_PRETTY["JSON.stringify<br/>(pretty-print)"]
        TEXT_PASS["Text passthrough"]
        FILE_WRITE["fs.writeFileSync<br/>(outputPath)"]
        MARKER["stdout: __CM_CT__:<type>"]
    end
    
    subgraph "Handler Routing (lines 1143-1152)"
        READ_FILE["readFileSync(outputPath)"]
        ROUTE{"__CM_CT__<br/>marker?"}
        INDEX_JSON["store.indexJSON()"]
        INDEX_TEXT["store.indexPlainText()"]
        INDEX_MD["store.index()"]
    end
    
    PREVIEW["Preview Builder<br/>(first 3KB)"]
    RESPONSE["ToolResult<br/>(statistics + preview)"]
    
    TOOL --> BUILD
    BUILD --> EXEC
    EXEC --> FETCH
    FETCH --> CT_CHECK
    
    CT_CHECK -->|"application/json"| JSON_PRETTY
    CT_CHECK -->|"text/html"| HTML_CONV
    CT_CHECK -->|"other"| TEXT_PASS
    
    JSON_PRETTY --> FILE_WRITE
    HTML_CONV --> FILE_WRITE
    TEXT_PASS --> FILE_WRITE
    
    FILE_WRITE --> MARKER
    FILE_WRITE --> TEMP
    
    MARKER --> READ_FILE
    TEMP --> READ_FILE
    
    READ_FILE --> ROUTE
    ROUTE -->|"__CM_CT__:json"| INDEX_JSON
    ROUTE -->|"__CM_CT__:text"| INDEX_TEXT
    ROUTE -->|"__CM_CT__:html"| INDEX_MD
    
    INDEX_JSON --> PREVIEW
    INDEX_TEXT --> PREVIEW
    INDEX_MD --> PREVIEW
    
    PREVIEW --> RESPONSE
```

**Sources:** [src/server.ts:1012-1063](), [src/server.ts:1084-1186]()

---

## Subprocess Pattern: Bypassing Stdout Truncation

The tool uses a **temp-file pattern** to bypass the executor's 100KB stdout truncation limit ([src/truncate.ts:32-32]()):

1. **Generate unique temp path:** `join(tmpdir(), 'ctx-fetch-${timestamp}-${random}.dat')` [src/server.ts:1087-1093]()
2. **Build fetch script:** `buildFetchCode(url, outputPath)` injects the temp path into subprocess code [src/server.ts:1012-1063]()
3. **Subprocess writes content to file:** Content goes directly to disk via `fs.writeFileSync(outputPath, content)` [src/server.ts:1026-1026]()
4. **Subprocess emits marker to stdout:** Only `__CM_CT__:<type>` (15 bytes) goes to stdout [src/server.ts:1027-1027]()
5. **Handler reads from file:** `readFileSync(outputPath)` retrieves full content [src/server.ts:1141-1141]()
6. **Cleanup:** `rmSync(outputPath)` in `finally` block removes temp file [src/server.ts:1182-1183]()

This pattern enables fetching multi-megabyte HTML pages or JSON APIs without hitting executor limits.

**Sources:** [src/server.ts:1012-1028](), [src/server.ts:1087-1127](), [src/server.ts:1182-1183]()

---

## Content-Type Detection and Routing

The subprocess performs **server-side content-type detection** using HTTP response headers:

```mermaid
graph LR
    RESP["fetch(url)"]
    HEADER["response.headers.get<br/>('content-type')"]
    
    subgraph "Content-Type Routing (lines 1035-1059)"
        JSON_CHECK{"includes<br/>'application/json'<br/>or '+json'?"}
        HTML_CHECK{"includes<br/>'text/html'<br/>or 'application/xhtml'?"}
        
        JSON_ROUTE["emit('json', JSON.stringify(parsed, null, 2))"]
        HTML_ROUTE["Turndown conversion<br/>emit('html', markdown)"]
        TEXT_ROUTE["emit('text', rawText)"]
    end
    
    RESP --> HEADER
    HEADER --> JSON_CHECK
    JSON_CHECK -->|Yes| JSON_ROUTE
    JSON_CHECK -->|No| HTML_CHECK
    HTML_CHECK -->|Yes| HTML_ROUTE
    HTML_CHECK -->|No| TEXT_ROUTE
```

### JSON Detection

The subprocess checks for `application/json` or any `+json` suffix (e.g., `application/vnd.api+json`):

```javascript
if (contentType.includes('application/json') || contentType.includes('+json')) {
  const text = await resp.text();
  try {
    const pretty = JSON.stringify(JSON.parse(text), null, 2);
    emit('json', pretty);
  } catch {
    emit('text', text);
  }
  return;
}
```

Invalid JSON falls back to text indexing. [src/server.ts:1035-1044]()

### HTML Detection

HTML responses (`text/html`, `application/xhtml+xml`) are converted to markdown using Turndown:

```javascript
if (contentType.includes('text/html') || contentType.includes('application/xhtml')) {
  const html = await resp.text();
  const td = new TurndownService({ headingStyle: 'atx', codeBlockStyle: 'fenced' });
  td.use(gfm);
  td.remove(['script', 'style', 'nav', 'header', 'footer', 'noscript']);
  emit('html', td.turndown(html));
  return;
}
```

**Turndown Configuration:**
- `headingStyle: 'atx'` → produces `# Heading` instead of underlined format
- `codeBlockStyle: 'fenced'` → produces ` ```lang ` instead of indented blocks
- `gfm` plugin → adds GitHub Flavored Markdown support (tables, strikethrough)
- Removal tags → strips non-content elements

[src/server.ts:1046-1056]()

### Text Fallback

All other content types (CSV, XML, plain text) are indexed as-is:

```javascript
const text = await resp.text();
emit('text', text);
```

[src/server.ts:1058-1059]()

**Sources:** [src/server.ts:1035-1059]()

---

## Indexing Strategy by Content-Type

The handler routes to different indexing methods based on the `__CM_CT__` marker:

```mermaid
graph TD
    MARKER["stdout marker<br/>(__CM_CT__:<type>)"]
    FILE["temp file content<br/>(markdown/json/text)"]
    
    subgraph "Handler Routing (lines 1143-1152)"
        CHECK{"marker<br/>value?"}
        
        JSON_PATH["store.indexJSON<br/>(markdown, source)"]
        TEXT_PATH["store.indexPlainText<br/>(markdown, source)"]
        HTML_PATH["store.index<br/>({content: markdown, source})"]
    end
    
    subgraph "Chunking Strategies"
        JSON_CHUNK["Key-path hierarchy<br/>e.g., 'users > [0] > name'"]
        TEXT_CHUNK["Blank-line sections<br/>or 20-line groups"]
        MD_CHUNK["H1-H4 headings<br/>preserve code blocks"]
    end
    
    MARKER --> CHECK
    FILE --> CHECK
    
    CHECK -->|"__CM_CT__:json"| JSON_PATH
    CHECK -->|"__CM_CT__:text"| TEXT_PATH
    CHECK -->|"__CM_CT__:html"<br/>or default| HTML_PATH
    
    JSON_PATH --> JSON_CHUNK
    TEXT_PATH --> TEXT_CHUNK
    HTML_PATH --> MD_CHUNK
```

### JSON Chunking

JSON responses are chunked by **key-path hierarchy**, producing searchable titles like:

- `data > users > [0-5]` (array batch)
- `authentication > oauth > scopes` (nested object)

Array elements are batched to stay under 4KB per chunk. Identity fields (`id`, `name`, `title`, `path`) are detected and used in titles. [src/store.ts:920-1056]()

**Sources:** [src/store.ts:396-420](), [src/store.ts:920-1056]()

### Plain Text Chunking

Non-JSON, non-HTML responses (CSV, XML, log files) are chunked by:
1. **Blank-line splitting** (if 3-200 sections, each <5KB) [src/store.ts:881-893]()
2. **20-line groups with 2-line overlap** (fallback) [src/store.ts:896-917]()

The first line of each chunk becomes its title for searchability.

**Sources:** [src/store.ts:369-385](), [src/store.ts:871-919]()

### Markdown Chunking

HTML responses (converted to markdown) are chunked by headings (H1-H4), with code blocks preserved intact. Oversized chunks (>4KB) are split at paragraph boundaries (`\n\n`). [src/store.ts:752-869]()

**Sources:** [src/store.ts:343-360](), [src/store.ts:752-869]()

---

## Preview Generation

The handler generates a **3KB preview** of the converted content:

```javascript
const PREVIEW_LIMIT = 3072;
const preview = markdown.length > PREVIEW_LIMIT
  ? markdown.slice(0, PREVIEW_LIMIT) + "\n\n…[truncated — use search() for full content]"
  : markdown;
const totalKB = (Buffer.byteLength(markdown) / 1024).toFixed(1);

const text = [
  `Fetched and indexed **${indexed.totalChunks} sections** (${totalKB}KB) from: ${indexed.label}`,
  `Full content indexed in sandbox — use search(queries: [...], source: "${indexed.label}") for specific lookups.`,
  "",
  "---",
  "",
  preview,
].join("\n");
```

The preview provides immediate utility while maintaining context efficiency. [src/server.ts:1155-1175]()

**Sources:** [src/server.ts:1155-1168]()

---

## Turndown Path Resolution

The tool dynamically resolves `turndown` and `turndown-plugin-gfm` from `node_modules`:

```javascript
function resolveTurndownPath(): string {
  if (!_turndownPath) {
    const require = createRequire(import.meta.url);
    _turndownPath = require.resolve("turndown");
  }
  return _turndownPath;
}
```

Paths are cached and injected into the subprocess via `JSON.stringify(path)`. [src/server.ts:986-1003]()

**Sources:** [src/server.ts:986-1003](), [src/server.ts:1013-1014]()

---

## Complete Execution Flow

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Handler as "ctx_fetch_and_index<br/>handler"
    participant Builder as "buildFetchCode()"
    participant Executor as "PolyglotExecutor"
    participant Subprocess as "Node.js subprocess"
    participant TempFile as "Temp file<br/>(/tmp/ctx-fetch-*.dat)"
    participant Store as "ContentStore"
    
    Agent->>Handler: fetch_and_index(url, source?)
    Handler->>Handler: Generate unique temp path
    Handler->>Builder: buildFetchCode(url, outputPath)
    Builder->>Handler: JavaScript code string
    
    Handler->>Executor: execute({language: 'javascript', code, timeout: 30s})
    Executor->>Subprocess: Spawn node process
    
    Subprocess->>Subprocess: fetch(url)
    Subprocess->>Subprocess: Check Content-Type header
    
    alt Content-Type: application/json
        Subprocess->>Subprocess: JSON.parse + pretty-print
        Subprocess->>TempFile: writeFileSync(json)
        Subprocess->>Executor: stdout: "__CM_CT__:json"
    else Content-Type: text/html
        Subprocess->>Subprocess: Turndown conversion
        Subprocess->>TempFile: writeFileSync(markdown)
        Subprocess->>Executor: stdout: "__CM_CT__:html"
    else Other Content-Type
        Subprocess->>TempFile: writeFileSync(text)
        Subprocess->>Executor: stdout: "__CM_CT__:text"
    end
    
    Executor->>Handler: {exitCode: 0, stdout: "__CM_CT__:..."}
    Handler->>TempFile: readFileSync(outputPath)
    TempFile->>Handler: Full content (any size)
    
    Handler->>Handler: Parse __CM_CT__ marker
    
    alt Marker: json
        Handler->>Store: indexJSON(content, source)
    else Marker: text
        Handler->>Store: indexPlainText(content, source)
    else Marker: html (default)
        Handler->>Store: index({content, source})
    end
    
    Store->>Handler: IndexResult {sourceId, label, totalChunks, codeChunks}
    
    Handler->>Handler: Generate preview (first 3KB)
    Handler->>Handler: Build response (stats + preview)
    Handler->>TempFile: rmSync(outputPath)
    Handler->>Agent: ToolResult (statistics + preview)
```

**Sources:** [src/server.ts:1084-1186]()

---

## Limitations and Error Handling

### HTTP Errors

Non-2xx responses are returned as errors. [src/server.ts:1097-1139]()

### Timeout (30 seconds)

Large pages or slow servers may exceed the 30-second timeout. [src/server.ts:1111-1111]()

### Deduplication

Re-fetching the same URL (or providing the same `source` label) **replaces** previous content in the knowledge base using atomic transactions. [src/store.ts:435-438]()

**Sources:** [src/store.ts:435-438](), [tests/core/server.test.ts:34-34]()

---

# Page: Statistics and Diagnostics (ctx_stats, ctx_doctor, ctx_upgrade)

# Statistics and Diagnostics (ctx_stats, ctx_doctor, ctx_upgrade)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/statusline.mjs](bin/statusline.mjs)
- [docs/adr/0004-stats-strict-compression-formula.md](docs/adr/0004-stats-strict-compression-formula.md)
- [src/server.ts](src/server.ts)
- [src/session/analytics.ts](src/session/analytics.ts)
- [src/session/event-emit.ts](src/session/event-emit.ts)
- [tests/analytics/format-report.test.ts](tests/analytics/format-report.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/session/detect-locale-esm.test.ts](tests/session/detect-locale-esm.test.ts)
- [tests/session/event-emit.test.ts](tests/session/event-emit.test.ts)
- [tests/session/format-cost.test.ts](tests/session/format-cost.test.ts)
- [tests/session/format-report-real-bytes.test.ts](tests/session/format-report-real-bytes.test.ts)
- [tests/session/real-bytes-stats.test.ts](tests/session/real-bytes-stats.test.ts)
- [tests/session/stats-output-format.test.ts](tests/session/stats-output-format.test.ts)
- [tests/statusline-sqlite.test.ts](tests/statusline-sqlite.test.ts)
- [tests/statusline.test.ts](tests/statusline.test.ts)

</details>



## Purpose and Scope

This page documents the utility tools that monitor context-mode's performance and maintain system health: `ctx_stats` (MCP tool for real-time savings metrics), `context-mode doctor` (CLI diagnostic command), and `context-mode upgrade` (automated update mechanism). These tools provide visibility into context window protection effectiveness, troubleshoot runtime issues, and ensure the plugin stays current.

A critical component of this system is the `AnalyticsEngine`, which computes context-window savings from runtime stats and queries persistent session continuity data from the `SessionDB` [src/session/analytics.ts:1-10]().

---

## Overview

### Diagnostic and Analytics Flow
The diagram below shows how diagnostic tools and the analytics engine interact with the core storage and execution components.

```mermaid
graph TB
    subgraph "MCP Tool & UI"
        STATS["ctx_stats (MCP Tool)<br/>src/server.ts"]
        STATUSLINE["bin/statusline.mjs<br/>Claude Code Integration"]
    end
    
    subgraph "CLI Commands"
        DOCTOR["context-mode doctor<br/>Diagnostic suite<br/>src/cli.ts"]
        UPGRADE["context-mode upgrade<br/>In-place update<br/>src/cli.ts"]
    end
    
    subgraph "Analytics Core"
        ENGINE["AnalyticsEngine<br/>src/session/analytics.ts"]
        SDB["SessionDB<br/>src/session/db.ts"]
        REAL_STATS["getRealBytesStats()<br/>Strict Compression Logic"]
    end
    
    subgraph "Diagnostic Targets"
        RUNTIMES["detectRuntimes()<br/>src/runtime.ts"]
        HOOKS["getHookScriptPaths()<br/>src/util/hook-config.js"]
        FTS5["ContentStore Integrity<br/>src/store.ts"]
    end
    
    STATS --> ENGINE
    STATUSLINE --> ENGINE
    ENGINE --> SDB
    ENGINE --> REAL_STATS
    
    DOCTOR --> RUNTIMES
    DOCTOR --> HOOKS
    DOCTOR --> FTS5
    
    UPGRADE --> DOCTOR
```

**Sources:** [src/session/analytics.ts:1-10](), [src/server.ts:2807-2891](), [bin/statusline.mjs:1-26](), [src/session/db.ts:1-7]()

---

## ctx_stats Tool

### Real-Time Metrics Tracking

The `ctx_stats` tool provides session-wide visibility into context window consumption. It uses the `AnalyticsEngine` to aggregate runtime statistics (tracked in memory by the server) and persistent event data from `SessionDB` [src/session/analytics.ts:8-10]().

**Strict Compression Formula (ADR-0004):**
The `Without / With` ratio uses a strict-compression formula that excludes infrastructure metadata to avoid under-reporting savings [tests/session/real-bytes-stats.test.ts:4-15]():

- **Without context-mode**: `bytesAvoided + bytesReturned`
- **With context-mode**: `max(1, bytesReturned)`
- **% Kept Out**: `(1 - With / Without) * 100`

**Implementation Details:**
- **`getRealBytesStats`**: This SQL aggregator replaces conservative token estimates with real bytes drawn from `session_events.data` length, the `bytes_avoided` / `bytes_returned` columns, and the `session_resume` snapshot table [tests/session/real-bytes-stats.test.ts:4-15]().
- **Calculated Tokens**: `totalSavedTokens = (eventDataBytes + bytesAvoided + snapshotBytes) / 4` [tests/session/real-bytes-stats.test.ts:15]().
- **Business Value**: The tool includes an "Opus pricing" line, translating saved tokens into USD based on current Claude 3.5 Opus rates [tests/session/stats-output-format.test.ts:68-74]().

**Sources:** [src/session/analytics.ts:131-140](), [tests/session/real-bytes-stats.test.ts:1-21](), [tests/session/stats-output-format.test.ts:68-74]()

### Visual Dashboard (formatReport)

The `formatReport` function renders metrics into a human-readable terminal dashboard [tests/analytics/format-report.test.ts:1-13]().

| Design Rule | Behavior |
|-------------|----------|
| **Fresh Session** | Shows honest "no tool calls yet" if `totalKeptOut === 0` [tests/analytics/format-report.test.ts:61-69]() |
| **Hero Metric** | Displays "X tokens saved" with percentage reduction [tests/analytics/format-report.test.ts:110-135]() |
| **Comparison Bars** | Visual proof using Unicode block characters (█, ░) [tests/analytics/format-report.test.ts:150-151]() |
| **Per-tool Table** | Shows what each tool saved, sorted by impact [tests/analytics/format-report.test.ts:162-187]() |
| **Auto-memory** | Displays proportional bars for "Preferences learned" across projects [tests/session/stats-output-format.test.ts:147-169]() |

**Sources:** [src/session/analytics.ts:143-192](), [tests/analytics/format-report.test.ts:1-208](), [tests/session/stats-output-format.test.ts:147-169]()

---

## Statusline Integration

The `bin/statusline.mjs` script provides real-time stats for the Claude Code status line [bin/statusline.mjs:3-10]().

### Statusline Data Flow

```mermaid
graph LR
    subgraph "Claude Code Host"
        CLAUDE["Claude Process"]
        STDOUT["Status Line Display"]
    end

    subgraph "statusline.mjs"
        PID["findClaudePid()<br/>Walks Process Tree"]
        LOAD["loadAnalytics()<br/>Dynamic Import"]
        RESOLVE["resolveSessionDir()"]
    end

    subgraph "Storage Layer"
        SDB["SessionDB<br/>SQLite"]
        ANALYTICS["getRealBytesStats()"]
    end

    CLAUDE -- "spawns" --> PID
    PID -- "session_id" --> ANALYTICS
    RESOLVE -- "path" --> ANALYTICS
    ANALYTICS -- "SQL" --> SDB
    ANALYTICS -- "FullReport" --> STDOUT
```

**Key Features:**
- **Direct DB Access**: Reads directly from `SessionDB` to avoid the lag of legacy sidecar JSON files [bin/statusline.mjs:5-10]().
- **Process Tree Walking**: Uses `findClaudePidLinux` or `findClaudePidDarwin` to identify the parent Claude process and resolve the correct `session_id` [bin/statusline.mjs:140-185]().
- **Fallback Rendering**: If no database is found, it degrades to a substantiated headline ("saves ~98% of context window") [tests/statusline.test.ts:162-170]().

**Sources:** [bin/statusline.mjs:1-185](), [tests/statusline-sqlite.test.ts:1-20](), [tests/statusline.test.ts:162-170]()

---

## context-mode doctor

The `doctor` command runs a diagnostic pipeline to identify runtime issues, hook misconfigurations, and version mismatches [src/cli.ts:161-163]().

### Validation Checks
- **Runtime Detection**: Verifies availability of Node, Bun, Python, and other polyglot runtimes via `detectRuntimes()` [src/server.ts:141]().
- **Server Test**: Validates the MCP server's ability to handle requests.
- **Hook Validation**: Checks if hook scripts exist and are correctly configured for the detected platform [src/server.ts:68]().
- **FTS5 Check**: Verifies that the local SQLite environment supports FTS5 virtual tables for the knowledge base [src/server.ts:15]().
- **Locale Integrity**: Handles POSIX fallbacks like `C.UTF-8` to ensure `Intl.DateTimeFormat` does not crash during report generation [tests/session/detect-locale-esm.test.ts:49-58]().

**Sources:** [src/server.ts:141](), [src/server.ts:68](), [src/server.ts:15](), [tests/session/detect-locale-esm.test.ts:1-100]()

---

## context-mode upgrade

The `upgrade` command performs an in-place update by syncing files from the GitHub source to the local installation [src/cli.ts:392-602]().

### Update Logic
- **In-place Update**: Downloads the latest version and overwrites local bundles while maintaining the user's `SessionDB`.
- **Native ABI Verification**: Rebuilds or verifies native dependencies like `better-sqlite3` to ensure compatibility with the current Node.js version [tests/core/cli.test.ts:91-109]().
- **Hook Normalization**: Ensures platform-specific hook registrations (e.g., in `claude.json` or `plugin.json`) are updated to point to the new bundle locations [src/cli.ts:42-47]().

**Sources:** [src/cli.ts:392-602](), [tests/core/cli.test.ts:91-109](), [src/cli.ts:42-47]()

---

## Storage and Paths

The diagnostics tools rely on `src/session/db.ts` to locate data [src/session/db.ts:49]().

| Path Resolver | Target |
|---------------|--------|
| `resolveSessionStorageDir` | `$CONTEXT_MODE_DIR/sessions` [tests/core/server.test.ts:131-153]() |
| `resolveContentStorageDir` | `$CONTEXT_MODE_DIR/content` [tests/core/server.test.ts:131-153]() |
| `resolveStatsStorageDir` | `$CONTEXT_MODE_DIR/sessions` [tests/core/server.test.ts:131-153]() |

**Sources:** [src/session/db.ts:49](), [tests/core/server.test.ts:131-153]()

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/kiro/posttooluse.mjs](hooks/kiro/posttooluse.mjs)
- [hooks/posttooluse.mjs](hooks/posttooluse.mjs)
- [hooks/precompact.mjs](hooks/precompact.mjs)
- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [hooks/userpromptsubmit.mjs](hooks/userpromptsubmit.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)

</details>



## Purpose and Scope

The hook system is the execution engine that enables context-mode's two core capabilities: **context window protection** (through tool routing and security enforcement) and **session continuity** (through event capture and state restoration). This page documents the 4-hook lifecycle, hook execution model, platform-specific implementations, and the communication protocol between hooks and AI platforms.

For details on event extraction logic and priority assignment, see [PostToolUse Hook and Event Extraction](#5.3). For snapshot building algorithms, see [PreCompact Hook and Snapshot Building](#5.4). For session database schema and event storage, see [Session Management](#7).

---

## Hook Architecture Overview

Context-mode implements a **4-phase lifecycle** where each hook fires at a specific point in the conversation flow. Hooks are standalone JavaScript files that receive JSON on stdin and output JSON on stdout, enabling cross-platform compatibility without requiring platform-specific APIs.

### Hook Execution Model

```mermaid
graph TB
    Platform["AI Platform<br/>(Claude Code, Gemini CLI, etc)"]
    PreHook["pretooluse.mjs<br/>JSON stdin → JSON stdout"]
    Server["MCP Server<br/>ctx_execute, ctx_search, etc"]
    PostHook["posttooluse.mjs<br/>JSON stdin → JSON stdout"]
    SessionDB["SessionDB<br/>hooks/session-db.bundle.mjs"]
    CompactHook["precompact.mjs<br/>JSON stdin → JSON stdout"]
    StartHook["sessionstart.mjs<br/>JSON stdin → JSON stdout"]
    
    Platform -->|"1. Before tool call"| PreHook
    PreHook -->|"Allow/Deny/Redirect"| Platform
    Platform -->|"2. Execute tool"| Server
    Server -->|"3. Tool result"| Platform
    Platform -->|"4. After tool call"| PostHook
    PostHook -->|"Write events"| SessionDB
    
    Platform -->|"5. Context window full"| CompactHook
    CompactHook -->|"Read events"| SessionDB
    CompactHook -->|"Snapshot XML"| Platform
    
    Platform -->|"6. Session start/resume"| StartHook
    StartHook -->|"Read events/snapshot"| SessionDB
    StartHook -->|"Session directive"| Platform
```

**Sources:** [hooks/session-helpers.mjs:1-19](), [hooks/session-db.bundle.mjs:1-5](), [hooks/routing-block.mjs:1-13]()

### The Four Hooks

| Hook | Fires | Input | Output | Primary Role |
|------|-------|-------|--------|--------------|
| **PreToolUse** | Before every tool call | `tool_name`, `tool_input` | `permissionDecision`, `updatedInput`, or `additionalContext` | Routing, security enforcement |
| **PostToolUse** | After every tool call | Tool result, elapsed time | None (writes to SessionDB) | Event extraction, real-time capture |
| **PreCompact** | Before context compaction | Session metadata | XML snapshot (≤2KB) | Build resume snapshot from events |
| **SessionStart** | Session start or resume | `source` (startup/compact/resume/clear) | `additionalContext` with routing block + session knowledge | Restore state, inject directives |

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/session-extract.bundle.mjs:1-5](), [hooks/session-snapshot.bundle.mjs:19-31](), [hooks/pretooluse.mjs:3-19](), [hooks/posttooluse.mjs:3-11]()

---

## Hook Lifecycle Sequence

The following diagram shows the complete lifecycle from session initialization through compaction and resume, with detailed data flow between hooks and storage layers.

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Pre as "PreToolUse Hook"
    participant Server as "MCP Server"
    participant Post as "PostToolUse Hook"
    participant DB as "SessionDB<br/>(SQLite)"
    participant Compact as "PreCompact Hook"
    participant Start as "SessionStart Hook"
    
    Note over Start,DB: Phase 1: Session Initialization
    Start->>DB: "getSessionEvents(sessionId)"
    DB-->>Start: "Event array"
    Start->>Start: "buildSessionDirective()"
    Start->>Agent: "ROUTING_BLOCK + session knowledge"
    
    Note over Agent,Post: Phase 2: Tool Execution Loop
    loop Every Tool Call
        Agent->>Pre: "tool_name, tool_input"
        Pre->>Pre: "routePreToolUse()"
        alt Security Deny
            Pre->>Agent: "action: deny"
        else Redirect/Modify
            Pre->>Agent: "action: modify"
        else Context Nudge
            Pre->>Agent: "action: context"
        end
        
        Agent->>Server: "Execute tool"
        Server->>Agent: "Tool output"
        
        Agent->>Post: "Tool result"
        Post->>Post: "extractEvents()"
        Post->>DB: "INSERT INTO session_events"
    end
    
    Note over Agent,Start: Phase 3: Context Compaction
    Agent->>Compact: "Context window full"
    Compact->>DB: "getSessionEvents(sessionId)"
    Compact->>Compact: "buildResumeSnapshot()"
    Compact->>Agent: "XML snapshot"
    
    Note over Agent,Start: Phase 4: Session Resume
    Agent->>Start: "source: compact or resume"
    Start->>DB: "getResume(sessionId)"
    Start->>Agent: "ROUTING_BLOCK + directive"
```

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/session-snapshot.bundle.mjs:19-31](), [hooks/session-extract.bundle.mjs:1-5](), [hooks/sessionstart.mjs:61-100](), [hooks/precompact.mjs:45-55]()

---

## PreToolUse Hook

The PreToolUse hook implements pure routing logic and security enforcement. It uses a guidance throttle to ensure advisories are shown at most once per session or on a periodic cadence. It also includes a self-healing mechanism to ensure plugin directory integrity and path normalization in `settings.json` [hooks/pretooluse.mjs:45-100]().

### Three-Stage Enforcement Pipeline

```mermaid
graph TB
    Input["Tool Call<br/>tool_name + tool_input"]
    
    subgraph Stage1["Stage 1: Security Policy"]
        Deny["routePreToolUse() -> action: deny"]
    end
    
    subgraph Stage2["Stage 2: Tool Routing"]
        Route["routePreToolUse() -> action: modify"]
        Curl["curl/wget -> Redirect to echo"]
        Inline["Inline fetch() -> Redirect to echo"]
    end
    
    subgraph Stage3["Stage 3: Guidance Nudges"]
        Nudge["guidanceOnce() / guidancePeriodic()"]
        Read["READ_GUIDANCE"]
        Grep["GREP_GUIDANCE"]
        Bash["BASH_GUIDANCE"]
        Ext["EXTERNAL_MCP_GUIDANCE"]
    end
    
    Input --> Deny
    Deny --> Route
    Route --> Nudge
```

**Sources:** [hooks/core/routing.mjs:1-11](), [hooks/core/routing.mjs:129-162](), [hooks/routing-block.mjs:77-91]()

### Guidance and Throttling
The system uses a hybrid approach for guidance throttling:
- **In-memory Set**: For same-process execution (e.g., OpenCode, Vitest) [hooks/core/routing.mjs:50]().
- **File-based Markers**: Uses `O_EXCL` for cross-process atomicity (e.g., Claude Code, Gemini) [hooks/core/routing.mjs:98-103]().
- **Periodic Nudges**: Fires every $N$ calls (default 10) to keep guidance fresh in long sessions [hooks/core/routing.mjs:63-76]().

**Sources:** [hooks/core/routing.mjs:35-67](), [hooks/core/routing.mjs:129-162]()

---

## PostToolUse Hook

PostToolUse captures session events from tool calls and stores them in the per-project `SessionDB`. It is designed for high-performance execution (<20ms) [hooks/posttooluse.mjs:3-9]().

### Extraction Logic
- **Real-time Event Capture**: Extracts events into 13 categories using `extractEvents` [hooks/posttooluse.mjs:51-58]().
- **Byte Accounting**: Reads redirection markers to emit `redirect` events for context savings [hooks/posttooluse.mjs:94-144]().
- **Latency Tracking**: Monitors tool performance and logs slow calls (>5000ms) [hooks/posttooluse.mjs:147-179]().

**Sources:** [hooks/posttooluse.mjs:31-179](), [hooks/session-extract.bundle.mjs:5-42]()

---

## PreCompact Hook

PreCompact triggers when the platform is about to compact the conversation. It builds a priority-sorted resume snapshot in a <2KB XML format [hooks/precompact.mjs:3-9]().

### Snapshot Generation
The snapshot includes:
- **Prioritization**: Organizes events into categories like `file`, `task`, `rule`, and `error` [hooks/session-snapshot.bundle.mjs:20-25]().
- **Recent Messages**: Captures the last 3 user prompts to maintain conversational context [hooks/session-snapshot.bundle.mjs:18-19]().
- **State Summaries**: Renders `<files>`, `<errors>`, `<decisions>`, and `<task_state>` [hooks/session-snapshot.bundle.mjs:1-18]().

**Sources:** [hooks/precompact.mjs:45-87](), [hooks/session-snapshot.bundle.mjs:1-31]()

---

## SessionStart Hook

SessionStart provides the agent with XML-structured "Rules of Engagement" and injects session knowledge at the beginning of each session or after compaction [hooks/sessionstart.mjs:3-15]().

### Session Continuity
- **Lifecycle Emission**: Emits `session_start` canonical events to anchor per-session aggregates [hooks/sessionstart.mjs:55-60]().
- **Self-Healing**: Heals Claude Code shell snapshots to ensure the correct `PATH` is used after upgrades [hooks/sessionstart.mjs:114-130]().
- **Knowledge Injection**: Builds the session directive to restore the agent's memory of prior work [hooks/sessionstart.mjs:39-41]().

**Sources:** [hooks/sessionstart.mjs:24-164](), [hooks/routing-block.mjs:16-75]()

---

## Platform Adapters

Adapters provide platform-specific configuration for the hook system, detecting the environment via environment variables or file markers [hooks/security.bundle.mjs:1-50]().

| Platform | Config Dir | Project Dir Env | Session ID Env |
|----------|------------|-----------------|----------------|
| **Claude Code** | `.claude` | `CLAUDE_PROJECT_DIR` | `CLAUDE_SESSION_ID` |
| **Gemini CLI** | `.gemini` | `GEMINI_PROJECT_DIR` | `N/A` |
| **VS Code** | `.vscode` | `VSCODE_CWD` | `N/A` |
| **Cursor** | `.cursor` | `CURSOR_CWD` | `CURSOR_SESSION_ID` |

**Sources:** [hooks/session-helpers.mjs:130-160](), [hooks/session-helpers.mjs:192-201](), [hooks/security.bundle.mjs:1-50]()

---

# Page: Hook Lifecycle Overview

# Hook Lifecycle Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/kiro/posttooluse.mjs](hooks/kiro/posttooluse.mjs)
- [hooks/posttooluse.mjs](hooks/posttooluse.mjs)
- [hooks/precompact.mjs](hooks/precompact.mjs)
- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [hooks/userpromptsubmit.mjs](hooks/userpromptsubmit.mjs)
- [tests/guidance-throttle.test.ts](tests/guidance-throttle.test.ts)
- [tests/hooks/cursor-hooks.test.ts](tests/hooks/cursor-hooks.test.ts)
- [tests/hooks/gemini-hooks.test.ts](tests/hooks/gemini-hooks.test.ts)
- [tests/hooks/integration.test.ts](tests/hooks/integration.test.ts)
- [tests/hooks/jetbrains-hooks.test.ts](tests/hooks/jetbrains-hooks.test.ts)
- [tests/hooks/kiro-hooks.test.ts](tests/hooks/kiro-hooks.test.ts)
- [tests/hooks/tool-naming.test.ts](tests/hooks/tool-naming.test.ts)
- [tests/hooks/vscode-hooks.test.ts](tests/hooks/vscode-hooks.test.ts)

</details>



This page explains the multi-hook lifecycle system that enables context window protection and session continuity in context-mode. It covers when each hook fires, what data flows between them, and how they coordinate through the dual-database architecture.

For details on individual hook implementations, see:
- PreToolUse routing and security: [5.2]()
- PostToolUse hook and event extraction: [5.3]()
- PreCompact hook and snapshot building: [5.4]()
- SessionStart hook: [5.5]()

For platform-specific hook support differences, see [6.2]().

---

## Hook Execution Model

Context-mode implements a multi-stage hook lifecycle that intercepts AI platform events. These hooks are wrapped in a crash-resilient `runHook` wrapper [hooks/pretooluse.mjs:21-23]() and [hooks/sessionstart.mjs:22-24]() to ensure that plugin failures never block the underlying AI agent. All module loads happen dynamically inside the wrapper to prevent poisoned dependencies from causing hard failures [hooks/sessionstart.mjs:17-19]().

| Hook | Execution Point | Primary Function | Frequency | Platform Support |
|------|----------------|------------------|-----------|------------------|
| **SessionStart** | Session initialization | Inject routing instructions, restore session state, self-heal installs | 1-2x per session | Claude Code, Gemini CLI, VS Code Copilot |
| **UserPromptSubmit**| Before LLM processing | Capture user intent and raw prompt for continuity | 1x per prompt | Claude Code |
| **PreToolUse** | Before tool execution | Route tools, enforce security policies, check MCP readiness | ~500x per session | All platforms except Codex CLI |
| **PostToolUse** | After tool execution | Extract and persist session events, track latency/redirects | ~500x per session | All platforms except Codex CLI |
| **PreCompact** | Before context compaction | Build priority-tiered resume snapshot (<2KB XML) | 1x per compact | Claude Code, Gemini CLI, VS Code Copilot, OpenCode |

**Sources:** [hooks/sessionstart.mjs:1-20](), [hooks/pretooluse.mjs:1-19](), [hooks/posttooluse.mjs:1-11](), [hooks/precompact.mjs:1-10](), [hooks/userpromptsubmit.mjs:1-12]()

---

## Complete Lifecycle Flow

The following diagram illustrates the flow from session start through tool execution and context compaction.

### Diagram: Hook Execution Pipeline
```mermaid
sequenceDiagram
    participant AI as "AI Agent (Claude/Gemini)"
    participant SSH as "SessionStart Hook (sessionstart.mjs)"
    participant UPS as "UserPromptSubmit Hook (userpromptsubmit.mjs)"
    participant PreH as "PreToolUse Hook (pretooluse.mjs)"
    participant MCP as "MCP Server (server.bundle.mjs)"
    participant PostH as "PostToolUse Hook (posttooluse.mjs)"
    participant SDB as "SessionDB (session-db.bundle.mjs)"
    participant CompH as "PreCompact Hook (precompact.mjs)"

    Note over AI,CompH: Session Initialization
    AI->>SSH: startup / resume / compact
    SSH->>SSH: healPartialInstallFromMarketplace() [hooks/sessionstart.mjs:110-111]()
    SSH->>SDB: attributeAndInsertEvents(type: "session_start") [hooks/sessionstart.mjs:88-96]()
    SSH->>AI: Inject ROUTING_BLOCK + Session Directive [hooks/sessionstart.mjs:49-50]()

    Note over AI,CompH: Prompt Capture
    AI->>UPS: User sends prompt
    UPS->>SDB: insertEvent(type: "user_prompt") [hooks/userpromptsubmit.mjs:62-71]()

    Note over AI,CompH: Tool Execution Loop
    AI->>PreH: Tool call (e.g. Bash)
    PreH->>PreH: routePreToolUse() [hooks/pretooluse.mjs:29-29]()
    PreH->>AI: Redirect to ctx_execute [tests/hooks/integration.test.ts:162-168]()
    
    AI->>MCP: Call ctx_execute
    MCP->>AI: Truncated output (FILE_CONTENT)
    
    AI->>PostH: Tool result
    PostH->>PostH: extractEvents() [hooks/posttooluse.mjs:51-58]()
    PostH->>SDB: attributeAndInsertEvents() [hooks/posttooluse.mjs:60-60]()

    Note over AI,CompH: Compaction Phase
    AI->>CompH: Context full
    CompH->>SDB: getEvents(sessionId) [hooks/precompact.mjs:45-45]()
    CompH->>CompH: buildResumeSnapshot() [hooks/precompact.mjs:49-51]()
    CompH->>SDB: upsertResume(snapshot) [hooks/precompact.mjs:53-53]()
    CompH->>AI: Return empty JSON (signal completion) [hooks/precompact.mjs:99-99]()
```
**Sources:** [hooks/sessionstart.mjs:55-100](), [hooks/pretooluse.mjs:23-32](), [hooks/posttooluse.mjs:34-61](), [hooks/precompact.mjs:33-100](), [hooks/userpromptsubmit.mjs:31-104]()

---

## Data Flow and Coordination

Hooks coordinate state using the `SessionDB` class, which is a bundled SQLite interface. The `HOOK_MAP` structure (implemented via platform adapters) determines which hook script handles each event.

### Diagram: System Entity Map
```mermaid
graph TB
    subgraph "Process Space (Hooks)"
        SSH["sessionstart.mjs"]
        PreH["pretooluse.mjs"]
        PostH["posttooluse.mjs"]
        CompH["precompact.mjs"]
    end

    subgraph "Code Entity Space (Logic)"
        Route["routePreToolUse() [hooks/core/routing.mjs]"]
        Extract["extractEvents() [hooks/session-loaders.mjs]"]
        Snap["buildResumeSnapshot() [hooks/session-loaders.mjs]"]
        SDB_Class["class SessionDB [hooks/session-loaders.mjs]"]
        T_Namer["createToolNamer() [hooks/core/tool-naming.mjs]"]
    end

    subgraph "Storage Space (Persistence)"
        SDB_File[("Session SQLite DB (~/.claude/context-mode/sessions/*.db)")]
        Markers["tmpdir() markers (.txt)"]
    end

    SSH --> T_Namer
    SSH --> SDB_Class
    PreH --> Route
    PostH --> Extract
    PostH --> SDB_Class
    PostH --> Markers
    CompH --> Snap
    CompH --> SDB_Class
    
    SDB_Class --> SDB_File
```
**Sources:** [hooks/session-helpers.mjs:20-38](), [hooks/session-loaders.mjs:23-42](), [hooks/core/tool-naming.mjs:26-27]()

---

## Hook Invocation and Formats

Hooks are invoked as standalone Node.js processes. They read input from `stdin` via `readStdin()` and `parseStdin()` [hooks/session-helpers.mjs:30-31]().

### Platform Output Formats
Different platforms expect different response structures. These are handled by `formatDecision` and platform-specific logic:

*   **Claude Code:** Expects a JSON object with `hookSpecificOutput` [hooks/sessionstart.mjs:195-196]().
*   **Gemini CLI:** Expects structured JSON to avoid spilling plaintext startup noise into the terminal [hooks/gemini-hooks.test.ts:185-194]().
*   **Kiro:** Non-blocking hooks (like `PostToolUse`) emit no stdout [hooks/kiro/posttooluse.mjs:51-52]().

### Hook State Transition: Startup vs. Compact
The `SessionStart` hook distinguishes between initialization types using the `source` field from the input JSON [hooks/sessionstart.mjs:61-68]():
1.  **startup**: Fresh session. Emits a `session_start` canonical event and injects the `ROUTING_BLOCK` [hooks/sessionstart.mjs:55-60]().
2.  **compact**: Triggered after context cleaning. Injects a resume snapshot + stats [hooks/sessionstart.mjs:11-11]().
3.  **resume**: Triggered by user commands like `/resume`. CC sends the active session ID; if live events are missing, it falls back to the snapshot [hooks/sessionstart.mjs:12-14]().

**Sources:** [hooks/sessionstart.mjs:9-16](), [hooks/session-helpers.mjs:39-41](), [hooks/kiro/posttooluse.mjs:11-12]()

---

## Event Lifecycle and Persistence

The `PostToolUse` hook captures data from tool interactions and classifies them into categories using `extractEvents` [hooks/posttooluse.mjs:51-58]().

### Priority-Tiered Events
Events are assigned priorities (P1-P4) during extraction to guide the snapshot builder's budget allocation [hooks/precompact.mjs:6-7](). Critical events like `session_start` are assigned `priority: 1` [hooks/sessionstart.mjs:72-73]().

### Cross-Hook Markers
Hooks use temporary files in `tmpdir()` to pass metadata between `PreToolUse` and `PostToolUse` that isn't available in the standard platform hook input:
*   **Latency Marker:** `context-mode-latency-${sessionId}-${toolName}.txt` tracks tool execution time [hooks/posttooluse.mjs:150-153]().
*   **Redirect Marker:** `context-mode-redirect-${sessionId}.txt` tracks bytes saved by tool redirection (e.g., curl, WebFetch) [hooks/posttooluse.mjs:99-102]().
*   **Rejected Marker:** `context-mode-rejected-${sessionId}.txt` captures security policy denials [hooks/posttooluse.mjs:64-67]().

**Sources:** [hooks/posttooluse.mjs:62-179](), [hooks/precompact.mjs:47-51]()

---

## Self-Healing and Resilience

The `PreToolUse` hook performs a "self-heal" operation on execution [hooks/pretooluse.mjs:45-45](). This routine:
1.  **Directory Normalization:** Renames the plugin directory to match the `package.json` version if they drift [hooks/pretooluse.mjs:57-61]().
2.  **Registry Synchronization:** Updates `installed_plugins.json` to point to the correct version directory [hooks/pretooluse.mjs:87-98]().
3.  **Path Rewriting:** Fixes stale hook paths in `settings.json` to ensure they point to the active installation [hooks/pretooluse.mjs:124-139]().
4.  **Shell Snapshot Healing:** `SessionStart` also heals Claude Code's shell snapshots to prevent "Plugin directory does not exist" errors after an upgrade [hooks/sessionstart.mjs:114-132]().

**Sources:** [hooks/pretooluse.mjs:44-141](), [hooks/sessionstart.mjs:102-164]()

---

# Page: PreToolUse Hook

# PreToolUse Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/core/routing.mjs](hooks/core/routing.mjs)
- [hooks/cursor/pretooluse.mjs](hooks/cursor/pretooluse.mjs)
- [hooks/gemini-cli/beforetool.mjs](hooks/gemini-cli/beforetool.mjs)
- [hooks/kiro/pretooluse.mjs](hooks/kiro/pretooluse.mjs)
- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/routing-block.mjs](hooks/routing-block.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [hooks/vscode-copilot/pretooluse.mjs](hooks/vscode-copilot/pretooluse.mjs)
- [tests/core/routing.test.ts](tests/core/routing.test.ts)
- [tests/hooks/core-routing.test.ts](tests/hooks/core-routing.test.ts)

</details>



## Purpose and Scope

The PreToolUse hook intercepts every tool call before execution to enforce context window protection through tool routing, security policies, and guidance injection. It serves as the primary enforcement layer for context-mode's 94-99% context savings by redirecting high-volume data tools to sandboxed alternatives.

This page covers the hook's execution model, response types, routing logic, security enforcement, and the self-healing mechanism required for stable operation across 17+ platforms.

**Sources:** [hooks/pretooluse.mjs:1-19](), [hooks/core/routing.mjs:1-11]()

---

## Execution Flow

The hook operates as a stateless transformer, converting a proposed tool call into a decision (deny, modify, context, or passthrough).

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (e.g. Claude Code / Cursor)"
    participant Hook as "hooks/pretooluse.mjs"
    participant Routing as "hooks/core/routing.mjs"
    participant Security as "src/security.ts"
    participant Server as "context-mode MCP Server"
    
    Agent->>Hook: "Tool call intercepted (stdin JSON)"
    Note over Agent,Hook: "tool_name, tool_input"
    
    Hook->>Hook: "Self-heal: check version & paths (Claude Code only)"
    
    Hook->>Routing: "initSecurity(buildDir)"
    Routing->>Security: "resolveAdapterGlobalSettingsPaths()"
    Security->>Security: "readBashPolicies() / readToolDenyPatterns()"
    
    Hook->>Routing: "routePreToolUse(tool, input, projectDir, platform, sessionId)"
    
    alt "Deny pattern matched"
        Routing->>Hook: "{ action: 'deny', reason: '...' }"
        Hook->>Agent: "Platform-specific Deny Response"
    else "Redirect (Bash curl, Build tools)"
        Routing->>Hook: "{ action: 'modify', updatedInput: {...} }"
        Hook->>Agent: "Platform-specific Modify Response"
    else "Guidance (Read, Grep, Bash)"
        Routing->>Hook: "{ action: 'context', additionalContext: '...' }"
        Hook->>Agent: "Platform-specific Context Response"
    else "Passthrough"
        Routing->>Hook: "null"
        Hook->>Agent: "(No-op / Allow)"
    end
    
    Agent->>Server: "Execute (possibly modified) tool"
```

**Sources:** [hooks/pretooluse.mjs:23-144](), [hooks/core/routing.mjs:22-32](), [hooks/core/formatters.mjs:1-15]()

---

## Response Types

The hook communicates decisions via stdout JSON (or exit codes for platforms like Kiro). Decisions are normalized in `core/routing.mjs` and formatted for specific platforms in `core/formatters.mjs`.

| Action Type | Implementation | Example Behavior |
| :--- | :--- | :--- |
| **`modify`** | Returns `updatedInput` | Replaces `curl` with an `echo` redirect message. |
| **`deny`** | Returns `permissionDecision` | Blocks `sudo` commands based on `settings.json`. |
| **`context`** | Returns `additionalContext` | Injects `READ_GUIDANCE` XML tips without blocking. |
| **`null`** | Empty stdout / Passthrough | Allows tool call to proceed unchanged. |

**Sources:** [hooks/core/routing.mjs:5-11](), [hooks/pretooluse.mjs:139-143](), [hooks/kiro/pretooluse.mjs:32-64]()

---

## Tool Routing Logic

### Redirects (`modify`)
Redirects are used when an agent attempts to use a native tool that would flood the context window with raw data.

*   **Network Calls:** `curl`, `wget`, and inline `fetch()` calls in `Bash` are redirected to an `echo` message advising the use of `ctx_fetch_and_index`. [tests/hooks/core-routing.test.ts:86-138]()
*   **Build Tools:** `gradle` and `mvn` calls are redirected to advise using `ctx_execute` for sandboxed builds. [tests/hooks/core-routing.test.ts:215-234]()
*   **Subagent Routing:** Calls to `Agent` have the `ROUTING_BLOCK` injected into their prompt fields. [tests/core/routing.test.ts:19-30]()
*   **MCP Redirect Guard:** Redirects only trigger if `isMCPReady()` returns true, preventing "dead-end" redirects when the server is down. [hooks/core/routing.mjs:28-32]()

### Guidance (`context`)
Guidance is injected as XML "tips" to nudge the model toward better tools without strictly blocking the current action.

*   **Guidance Throttle:** Guidance is shown once per session using file-based markers in `tmpdir()`. [hooks/core/routing.mjs:116-144]()
*   **Periodic Guidance:** For external MCP tools, guidance re-fires every 10 calls (default) to survive context compaction. [hooks/core/routing.mjs:161-180]()
*   **Bounded Bash:** Commands like `pwd`, `whoami`, or `git status` are allowed without guidance because they are "structurally bounded" (low output volume). [tests/core/routing.test.ts:115-160]()
*   **Nudge Threshold:** `CONTEXT_MODE_BASH_NUDGE_MIN_COMMAND_BYTES` allows skipping the nudge for short, one-off commands. [hooks/core/routing.mjs:97-108]()

**Sources:** [hooks/core/routing.mjs:36-77](), [hooks/routing-block.mjs:16-90]()

---

## Security Enforcement

The hook enforces security policies defined in `settings.json`. It supports a deny-only architecture that fails open if configuration is missing.

### Pattern Matching
The system uses `globToRegex` to convert permission patterns like `Bash(sudo *)` or `Read(.env)` into executable regular expressions.

*   **Chained Commands:** To prevent bypass via `echo ok && sudo rm -rf /`, the hook analyzes every segment of a shell pipe or chain. [tests/hooks/core-routing.test.ts:194-200]()
*   **File Path Globs:** Handles `**` recursive matches for sensitive files like `.env`. [tests/hooks/core-routing.test.ts:413-425]()

### MCP Tool Security
Security is also enforced on the inputs to `context-mode`'s own tools:
*   **`ctx_execute`**: If the language is `shell`, the code is checked against Bash deny patterns. [tests/hooks/core-routing.test.ts:388-399]()
*   **`ctx_batch_execute`**: Every command in the batch must pass security checks; if one fails, the entire tool call is denied. [tests/hooks/core-routing.test.ts:452-468]()

**Sources:** [hooks/core/routing.mjs:22-32](), [hooks/pretooluse.mjs:29-31]()

---

## Self-Healing Mechanism

Because Claude Code installs plugins into versioned cache directories (e.g., `~/.claude/plugins/cache/0.7.0`), the hook includes a self-healing block to resolve path mismatches during upgrades.

```mermaid
graph TB
    subgraph "Code Entity Space"
        H["hooks/pretooluse.mjs"]
        SH["Self-Heal Block"]
        IP["installed_plugins.json"]
        SET["settings.json"]
    end

    subgraph "Filesystem Space"
        V1[".../cache/0.7.0/ (Old)"]
        V2[".../cache/0.9.12/ (New)"]
    end

    H --> SH
    SH -->|"1. Detect Mismatch"| V1
    SH -->|"2. copyDirSync()"| V2
    SH -->|"3. Update Registry"| IP
    SH -->|"4. Rewrite Hook Paths"| SET
```

**Key Behaviors:**
1.  **Version Detection:** Compares current directory name against `package.json` version. [hooks/pretooluse.mjs:45-51]()
2.  **Directory Migration:** If code is running from an old version directory, it copies itself to the correct path using `copyDirSync`. [hooks/pretooluse.mjs:56-61]()
3.  **Registry Fix:** Updates `installed_plugins.json` to point `installPath` to the correct directory. [hooks/pretooluse.mjs:87-99]()
4.  **Hook Path Correction:** Rewrites stale `node .../hooks/pretooluse.mjs` paths in `settings.json` to the current version. [hooks/pretooluse.mjs:105-141]()

**Sources:** [hooks/pretooluse.mjs:33-126](), [hooks/sessionstart.mjs:109-112]()

---

## Guidance Injection (ROUTING_BLOCK)

The `ROUTING_BLOCK` is the primary mechanism for "teaching" the model how to use context-mode tools. It is injected into subagent prompts and session starts.

```javascript
// From hooks/routing-block.mjs
export function createRoutingBlock(t, options = {}) {
  return `
<context_window_protection>
  <priority_instructions>
    Every byte a tool returns enters your conversation memory... Think-in-Code.
  </priority_instructions>

  <tool_selection_hierarchy>
    0. MEMORY: ${t("ctx_search")}(sort: "timeline")
    1. GATHER: ${t("ctx_batch_execute")}(commands, queries)
    2. FOLLOW-UP: ${t("ctx_search")}(queries: ["q1", "q2", ...])
    3. PROCESSING: ${t("ctx_execute")}(language, code)
  </tool_selection_hierarchy>
  ...
</context_window_protection>`;
}
```

The block uses a **Tool Namer** factory (`createToolNamer`) to ensure tool names match the specific platform (e.g., `mcp__plugin_...` for Claude Code vs bare names for Cursor). [hooks/routing-block.mjs:16-75](), [hooks/core/tool-naming.mjs:1-20]()

**Sources:** [hooks/routing-block.mjs:1-101](), [hooks/sessionstart.mjs:47-50]()

---

# Page: PostToolUse Hook and Event Extraction

# PostToolUse Hook and Event Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [hooks/kiro/posttooluse.mjs](hooks/kiro/posttooluse.mjs)
- [hooks/platform-bridge.mjs](hooks/platform-bridge.mjs)
- [hooks/posttooluse.mjs](hooks/posttooluse.mjs)
- [hooks/precompact.mjs](hooks/precompact.mjs)
- [hooks/session-loaders.mjs](hooks/session-loaders.mjs)
- [hooks/userpromptsubmit.mjs](hooks/userpromptsubmit.mjs)
- [src/session/extract.ts](src/session/extract.ts)
- [src/session/model-prices.json](src/session/model-prices.json)
- [src/session/pricing.ts](src/session/pricing.ts)
- [tests/hooks/platform-bridge-wire.test.ts](tests/hooks/platform-bridge-wire.test.ts)
- [tests/integration/commit-message-symmetry.test.ts](tests/integration/commit-message-symmetry.test.ts)
- [tests/integration/seed-parity-coverage.test.ts](tests/integration/seed-parity-coverage.test.ts)
- [tests/session/extract-agent-usage.test.ts](tests/session/extract-agent-usage.test.ts)
- [tests/session/extract-bytes-retrieved.test.ts](tests/session/extract-bytes-retrieved.test.ts)
- [tests/session/extract-git-commit.test.ts](tests/session/extract-git-commit.test.ts)
- [tests/session/extract-multilang.test.ts](tests/session/extract-multilang.test.ts)
- [tests/session/pricing.test.ts](tests/session/pricing.test.ts)

</details>



## Purpose and Scope

The PostToolUse hook captures session events in real-time by analyzing completed tool calls and user messages. This mechanism is critical for **Session Continuity**, ensuring that when the context window is compacted, the agent's history, state, and discoveries are preserved in a structured format.

This page documents:
- The hook execution model and stdin/stdout protocol.
- Event extraction logic across 13 distinct categories, including multilingual intent detection.
- Priority assignment and data sanitization.
- Persistence to the `SessionDB` and the platform-bridge wire protocol for real-time analytics.

**Sources:** [src/session/extract.ts:1-6](), [hooks/posttooluse.mjs:1-11]()

---

## Hook Execution Model

The PostToolUse hook fires after every tool call completes. It operates in **observation-only mode**—unlike PreToolUse, it does not modify tool responses or block execution. It serves as a real-time data collector for the session state.

### Execution Flow

```mermaid
sequenceDiagram
    participant Platform as "AI Platform (Claude/Gemini)"
    participant Hook as "posttooluse.mjs"
    participant Loaders as "session-loaders.mjs"
    participant Extract as "extract.ts::extractEvents()"
    participant DB as "db.ts::SessionDB"
    participant Bridge as "platform-bridge.mjs"
    
    Platform->>Hook: "stdin: tool_name, tool_input, tool_response"
    Hook->>Hook: "readStdin()"
    Hook->>Loaders: "loadExtract()"
    Hook->>Extract: "extractEvents(input)"
    
    Note over Extract: "Applies 13 Category Extractors"
    
    Extract-->>Hook: "SessionEvent[]"
    
    Hook->>Loaders: "attributeAndInsertEvents()"
    Loaders->>DB: "bulkInsertEvents(sessionId, events)"
    Loaders->>Bridge: "maybeForward(event)"
    
    Note right of Bridge: "Async POST to platform_url/events"
    
    Hook->>Platform: "stdout: success"
```

**Sources:** [hooks/posttooluse.mjs:1-60](), [hooks/session-loaders.mjs:70-110](), [hooks/platform-bridge.mjs:1-5]()

### stdin Protocol
The hook receives a JSON object representing the completed interaction:

| Field | Type | Description |
| :--- | :--- | :--- |
| `tool_name` | `string` | Name of the tool executed (e.g., `Bash`, `Edit`, `Read`). |
| `tool_input` | `object` | The arguments passed to the tool. |
| `tool_response`| `string` | The text output from the tool. |
| `tool_output` | `object` | Optional structured output (contains `isError` flags). |

**Sources:** [src/session/extract.ts:75-81](), [hooks/posttooluse.mjs:35-37]()

---

## Event Taxonomy and Priority

Extraction logic categorizes events into 13 types. Each event is assigned a **Priority (P1-P5)**, which determines its survival during context compaction when the 2KB budget is enforced.

### 13 Event Categories

| Category | Priority | Source Tools / Patterns | Purpose |
| :--- | :--- | :--- | :--- |
| `file` | P1 | `Read`, `Write`, `Edit`, `apply_patch` | Tracks file modifications and active working set. |
| `rule` | P1 | `Read` (CLAUDE.md, .claude/) | Preserves project-specific instructions. |
| `task` | P1 | `TaskCreate`, `TaskUpdate`, `TodoWrite` | Tracks pending and completed work items. |
| `cwd` | P2 | `Bash` (`cd` commands) | Maintains awareness of the working directory. |
| `error` | P2 | Failed tools (exit code > 0, `isError`) | Prevents repeating failed approaches. |
| `decision` | P2 | User "don't/use" prompts | Captures architectural choices. |
| `git` | P2 | `Bash` (`git` commands) | Tracks branch state and commits. |
| `cost` | P2 | `Task` sub-agent usage | Tracks token consumption and service tiers. |
| `plan` | P2 | `EnterPlanMode`, `ExitPlanMode` | Tracks complex planning phases. |
| `env` | P2 | `Bash` (`export`, `nvm`) | Captures environment setup (redacted). |
| `skill` | P3 | `Skill` | Tracks custom skill usage. |
| `subagent` | P3 | `Agent` | Tracks delegation to background agents. |
| `role` | P3 | User "You are a..." prompts | Captures persona/role directives. |
| `intent` | P4 | User "how/why/fix" prompts | Detects session mode (Investigate vs Implement). |

**Sources:** [src/session/extract.ts:15-25](), [src/session/extract.ts:176-250](), [tests/session/extract-agent-usage.test.ts:113-119]()

---

## Extraction Implementation Details

### File and Rule Extraction
The `extractFileAndRule` function performs dual-role extraction. If a file matching rule patterns (e.g., `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) is read, it emits both a `file_read` event and a `rule` event.

```mermaid
graph TD
    A["tool_name: 'Read'"] --> B{"file_path matches?"}
    B -- "CLAUDE.md / .claude/" --> C["Emit: 'rule' (P1)"]
    B -- "Standard file" --> D["Emit: 'file_read' (P1)"]
    C --> E["Emit: 'rule_content' (P1)"]
    D --> F["Store in SessionDB"]
```

**Sources:** [src/session/extract.ts:176-210]()

### Multilingual Intent Detection
The system uses structural and Unicode-aware patterns to detect user intent across multiple languages, avoiding hardcoded keyword lists where possible.

| Pattern Type | Detection Logic | Example |
| :--- | :--- | :--- |
| **Investigate** | Unicode question marks (`?`, `？`, `؟`, `¿`) | "¿Por qué falla esto?" |
| **Implement** | Short imperatives without question marks | "add login page" |
| **Decision** | Negation + Alternative structure | "don't use X, use Y" |
| **Role** | Second-person persona statements | "You are a senior engineer" |

**Sources:** [tests/session/extract-multilang.test.ts:59-172]()

### Agent Usage and Cost Accounting
When the `Task` tool (sub-agent) returns, the extractor parses the `AgentOutput.usage` block to capture token counts and service tiers. These are tagged as `task_cumulative` to prevent per-turn pricing errors.

**Sources:** [tests/session/extract-agent-usage.test.ts:35-72](), [tests/session/extract-agent-usage.test.ts:148-161]()

---

## Platform Bridge Wire Protocol

The `attributeAndInsertEvents` function acts as the gateway to the external platform. If a `platform.json` configuration is detected, it forwards events to a centralized analytics engine.

### Data Flow and Sanitization
1.  **Redaction:** Secrets in environment variables and commit messages are redacted.
2.  **Project Identity:** The `resolveProjectIdentity` function collapses git worktrees and monorepo packages into a stable identity using `remote.origin.url` or `package.json` names.
3.  **Rollup Stamping:** Every outgoing event is enriched with session-wide stats (e.g., `total_chunks`, `compact_count`) via `db.getSessionRollup`.
4.  **Byte Accounting:** Events carry `bytes_avoided` (context saved) and `bytes_retrieved` (context paid for) to allow for FinOps calculation of savings.

**Sources:** [hooks/session-loaders.mjs:70-145](), [hooks/platform-bridge.mjs:128-158](), [tests/integration/seed-parity-coverage.test.ts:47-72]()

---

## Cross-Process Communication Markers

Because hooks are short-lived `node` forks, they use temporary marker files in `tmpdir()` to pass state between PreToolUse and PostToolUse:

1.  **Latency Tracking:** PreToolUse writes a timestamp. PostToolUse reads it, calculates delta, and emits a `tool_latency` event if duration > 5000ms. [hooks/posttooluse.mjs:146-179]()
2.  **Byte Accounting:** PreToolUse writes a `redirect` marker for tools whose output was kept out of context (e.g., `ctx_fetch_and_index`). PostToolUse consumes this to record `bytes_avoided`. [hooks/posttooluse.mjs:98-144]()
3.  **Rejected Approaches:** If PreToolUse blocks a tool call due to security policies, it writes a `rejected` marker so PostToolUse can log the failure for session history. [hooks/posttooluse.mjs:62-92]()

---

## Snapshot Integration

The events extracted here are later consumed by the `buildResumeSnapshot` function during context compaction. This function transforms the raw database rows into an XML structure that acts as a "Table of Contents" for the agent.

```mermaid
graph LR
    subgraph "SessionDB (SQLite)"
        E1["Event: file_edit (src/app.ts)"]
        E2["Event: error (exit code 1)"]
        E3["Event: rule (CLAUDE.md)"]
    end
    
    Compact["PreCompact Hook"] --> DB["Query session_events"]
    DB --> Snapshot["buildResumeSnapshot()"]
    
    subgraph "XML Resume Snapshot"
        X1["<files>...src/app.ts (editx1)...</files>"]
        X2["<errors>...exit code 1...</errors>"]
        X3["<rules>...CLAUDE.md...</rules>"]
    end
    
    Snapshot --> X1 & X2 & X3
```

**Sources:** [hooks/precompact.mjs:44-54](), [src/session/snapshot.ts:16-26]()

---

# Page: PreCompact Hook and Snapshot Building

# PreCompact Hook and Snapshot Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-directive.mjs](hooks/session-directive.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/snapshot.ts](src/session/snapshot.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/resume-leg-boundary.test.ts](tests/session/resume-leg-boundary.test.ts)
- [tests/session/session-extract.test.ts](tests/session/session-extract.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/session/session-pipeline.test.ts](tests/session/session-pipeline.test.ts)
- [tests/session/session-snapshot.test.ts](tests/session/session-snapshot.test.ts)

</details>



## Purpose and Scope

The **PreCompact hook** and snapshot building system preserve session state across context window compactions. When the context window fills up and the AI platform is about to compact the conversation (drop old messages), the PreCompact hook fires, reads session events from the persistent `SessionDB`, and generates a **≤2KB XML snapshot** using priority-tiered budget allocation. This snapshot is then stored and injected into the model's context after compaction, enabling the agent to continue without losing its "working memory."

**Sources:** [src/session/snapshot.ts:1-14](), [hooks/session-snapshot.bundle.mjs:20-32]()

---

## Snapshot Lifecycle

The snapshot generation process transforms a large history of granular events into a compressed, reference-based XML block.

```mermaid
graph TB
    Hook["PreCompact Hook<br/>(hooks/precompact.mjs)"]
    DB[("SessionDB<br/>(hooks/session-db.bundle.mjs)")]
    Builder["buildResumeSnapshot<br/>(src/session/snapshot.ts)"]
    Store["session_resume Table"]
    
    Hook -- "1. Read events via getEvents()" --> DB
    DB -- "StoredEvent[]" --> Hook
    Hook -- "2. Build XML" --> Builder
    Builder -- "3. Group & Tier" --> Builder
    Builder -- "4. Truncate/Budget" --> Builder
    Builder -- "XML Snapshot" --> Hook
    Hook -- "5. Persist via upsertResume()" --> Store
```

**Sources:** [src/session/snapshot.ts:1-14](), [hooks/session-db.bundle.mjs:221-255](), [hooks/session-snapshot.bundle.mjs:20-32]()

---

## Priority-Tiered Budgeting (P1-P4)

The snapshot builder allocates space based on a priority system to ensure critical state survives even when the 2KB budget is tight.

| Tier | Categories | Rationale |
| :--- | :--- | :--- |
| **P1** | `file`, `task`, `rule`, `goal` | Critical: Current objective, files edited, active plan, and project constraints. |
| **P2** | `cwd`, `error`, `decision`, `env`, `git` | Important: Working directory, recent failures, user corrections, and environment state. |
| **P3-P4** | `intent`, `mcp`, `subagent`, `skill`, `role` | Metadata: Current mode, tool usage stats, and subagent status. |

### Budget Trimming Algorithm

The builder uses a progressive dropping strategy defined in `buildResumeSnapshot`.

1. **Assemble All**: Attempt to include all categories.
2. **Drop P3-P4**: If over the internal threshold, drop metadata (skills, roles, subagents).
3. **Drop P2**: If still over, drop high-importance but non-critical state (git history, env).
4. **Minimal P1**: Only include active files, pending tasks, rules, and the session goal.

**Sources:** [src/session/snapshot.ts:29-33](), [hooks/session-snapshot.bundle.mjs:20-32]()

---

## The 2KB XML Format

The output is a structured XML block designed to be highly token-efficient. Instead of raw content, it uses **reference-based summaries** that point the LLM toward search tools for full details.

### Example Snapshot Structure
```xml
<session_resume events="42" compact_count="1" generated_at="2024-01-01T00:00:00Z">
  <session_goal>
    Implement the user authentication flow using JWT.
  </session_goal>
  <files count="5">
    src/server.ts (edit×3, read×2)
    src/db.ts (write×1)
    For full details: ctx_search(queries: ["server.ts", "db.ts"], source: "session-events")
  </files>
  <task_state count="2">
    [pending] Implement auth flow
    [pending] Fix memory leak
    For full details: ctx_search(queries: ["auth flow", "memory leak"], source: "session-events")
  </task_state>
  <intent mode="implement"/>
</session_resume>
```

**Key Features:**
- **Search Tool Integration**: Each section includes a runnable `ctx_search` (or platform equivalent) call with pre-computed BM25 queries [src/session/snapshot.ts:56-60]().
- **Deduplication**: Events are aggregated (e.g., multiple file reads become a single entry with a count) [src/session/snapshot.ts:67-85]().
- **XML Escaping**: All data is passed through `escapeXML` to prevent injection [src/session/snapshot.ts:16-16]().
- **Goal Persistence**: The `session_goal` is explicitly preserved to prevent the LLM from asking the user to restate the objective [hooks/session-snapshot.bundle.mjs:18-19]().

**Sources:** [src/session/snapshot.ts:56-112](), [hooks/session-snapshot.bundle.mjs:1-31]()

---

## Implementation Detail: Section Renderers

### File Renderer (`buildFilesSection`)
Aggregates file operations and limits the list to the **last 10 active files** [src/session/snapshot.ts:37-37](). It computes a summary string like `edit×3` to show the intensity of work on specific paths [src/session/snapshot.ts:94-102]().

### Task Renderer (`renderTaskState`)
Parses `TaskCreate` and `TaskUpdate` events. It filters out tasks with statuses like `completed`, `deleted`, or `failed`, ensuring the LLM only sees **pending work** [src/session/snapshot.ts:221-240]().

### Rule Renderer (`buildRulesSection`)
Handles both file paths and raw `rule_content`. Content is captured during `Read` calls of files like `CLAUDE.md` [src/session/snapshot.ts:161-190]().

### Recent User Messages (`st_recent_user_messages`)
Captures the last 3 user messages (truncated to 400 chars each) to provide immediate conversational context [hooks/session-snapshot.bundle.mjs:19-20]().

**Sources:** [src/session/snapshot.ts:64-112](), [src/session/snapshot.ts:221-255](), [hooks/session-snapshot.bundle.mjs:19-20]()

---

## Data Flow: Code Entity Space

The following diagram maps the high-level snapshot building to the specific functions and files in the codebase.

```mermaid
graph LR
    subgraph "Hooks Layer (mjs)"
        PC["hooks/precompact.mjs"]
        SD["hooks/session-directive.mjs"]
    end

    subgraph "Core Logic (TS/Bundled)"
        BSS["buildResumeSnapshot<br/>(src/session/snapshot.ts)"]
        BFS["buildFilesSection"]
        BTS["renderTaskState"]
        SDB["SessionDB<br/>(hooks/session-db.bundle.mjs)"]
    end

    PC -->|calls| SD
    PC -->|invokes| BSS
    BSS --> BFS
    BSS --> BTS
    PC -->|writes via upsertResume| SDB
```

**Sources:** [src/session/snapshot.ts:1-331](), [hooks/session-db.bundle.mjs:1-100](), [hooks/session-directive.mjs:54-73]()

---

## Error Handling and Resilience

- **Fail-Open**: If snapshot generation fails, the system is designed to allow the platform to compact without a resume directive rather than crashing the session.
- **Atomic Writes**: Snapshots are written to the `session_resume` table in the per-project SQLite DB, ensuring persistence even if the process is killed immediately after compaction.
- **Truncation Safety**: If a single section is too large, keyword extraction in `buildQueries` limits query terms to the first 80 characters to ensure the final XML stays within the 2KB budget [src/session/snapshot.ts:48-50]().
- **Leg Boundaries**: When building directives across multiple `--continue` legs, the system uses `computeLegBoundary` to distinguish between current-leg and prior-leg history [hooks/session-directive.mjs:16-22]().

**Sources:** [src/session/snapshot.ts:43-51](), [hooks/session-directive.mjs:16-22]()

---

# Page: SessionStart Hook

# SessionStart Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/core/stdin.mjs](hooks/core/stdin.mjs)
- [hooks/cursor/sessionstart.mjs](hooks/cursor/sessionstart.mjs)
- [hooks/cursor/stop.mjs](hooks/cursor/stop.mjs)
- [hooks/gemini-cli/sessionstart.mjs](hooks/gemini-cli/sessionstart.mjs)
- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/session-helpers.mjs](hooks/session-helpers.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [hooks/vscode-copilot/sessionstart.mjs](hooks/vscode-copilot/sessionstart.mjs)
- [tests/hooks/stdin-idle-timeout.test.ts](tests/hooks/stdin-idle-timeout.test.ts)

</details>



The SessionStart hook initializes sessions and enables continuity across context compactions by injecting a session directive that guides the agent to resume work seamlessly. It fires at the start of every session in one of four modes: `startup`, `compact`, `resume`, or `clear` [hooks/sessionstart.mjs:9-20]().

This page documents the hook's lifecycle modes, session directive construction, FTS5 auto-indexing mechanism, and platform-specific implementations.

---

## Hook Lifecycle Modes

The SessionStart hook responds to four distinct lifecycle events, identified by a `source` field in the stdin JSON [hooks/sessionstart.mjs:168]():

| Mode | Trigger | Database Action | Session Events | Directive Type |
|------|---------|-----------------|----------------|----------------|
| `startup` | Fresh session start | Cleanup old sessions (7 days) [hooks/sessionstart.mjs:263]() | Rule capture [hooks/sessionstart.mjs:275]() | `ROUTING_BLOCK` only |
| `compact` | Context window full, auto-compact | Mark resume consumed [hooks/sessionstart.mjs:203]() | Write to markdown [hooks/sessionstart.mjs:207]() | Session knowledge [hooks/sessionstart.mjs:208]() |
| `resume` | User used `--continue` or `/resume` | Clear cleanup flag [hooks/sessionstart.mjs:223]() | Snapshot fallback (#413) [hooks/sessionstart.mjs:237]() | Session knowledge [hooks/sessionstart.mjs:234]() |
| `clear` | User cleared context manually | None | None | `ROUTING_BLOCK` only |

**Sources:** [hooks/sessionstart.mjs:9-16](), [hooks/sessionstart.mjs:166-310](), [hooks/gemini-cli/sessionstart.mjs:7-12]()

---

## Session Initialization Flow

The following diagram maps the natural language lifecycle to the code entities and functions responsible for execution.

**Lifecycle to Code Entity Mapping**
```mermaid
graph TB
    Start["SessionStart Hook Fires"]
    ReadStdin["readStdin() [hooks/core/stdin.mjs:26]"]
    DetectSource{"source field [hooks/sessionstart.mjs:168]"}
    
    Start --> ReadStdin
    ReadStdin --> DetectSource
    
    subgraph Startup_Path [Startup Path]
        StartupA["db.cleanupOldSessions(7) [hooks/sessionstart.mjs:263]"]
        StartupB["db.ensureSession() [hooks/sessionstart.mjs:271]"]
        StartupC["captureRules() [hooks/sessionstart.mjs:275]"]
    end
    
    subgraph Compact_Path [Compact Path]
        CompactA["getSessionEvents() [hooks/session-directive.mjs:433]"]
        CompactB["writeSessionEventsFile() [hooks/session-directive.mjs:33]"]
        CompactC["buildSessionDirective('compact') [hooks/session-directive.mjs:214]"]
        CompactD["db.markResumeConsumed() [hooks/sessionstart.mjs:203]"]
    end
    
    subgraph Resume_Path [Resume Path]
        ResumeA["db.getResume(sessionId) [hooks/sessionstart.mjs:227]"]
        ResumeB["writeSessionEventsFile() [hooks/session-directive.mjs:33]"]
        ResumeC["buildSessionDirective('resume') [hooks/session-directive.mjs:214]"]
    end
    
    DetectSource -->|startup| StartupA
    StartupA --> StartupB
    StartupB --> StartupC
    
    DetectSource -->|compact| CompactA
    CompactA --> CompactB
    CompactB --> CompactC
    CompactC --> CompactD
    
    DetectSource -->|resume| ResumeA
    ResumeA --> ResumeB
    ResumeB --> ResumeC
    
    StartupC --> Output
    CompactD --> Output
    ResumeC --> Output
    
    Output["JSON Output [hooks/sessionstart.mjs:324]"]
```

**Sources:** [hooks/sessionstart.mjs:166-330](), [hooks/session-directive.mjs:33-433](), [hooks/core/stdin.mjs:26-90]()

---

## Core Responsibilities

### 1. Rule File Capture
At `startup`, the hook proactively reads platform-specific rule files and stores them in `SessionDB` as `rule` and `rule_content` events with priority 1 [hooks/sessionstart.mjs:275-292](). This ensures project-specific instructions survive context compaction even if they were never accessed via tool calls.

**Rule Capture Implementation:**
```javascript
// hooks/sessionstart.mjs:275-292
const ruleFilePaths = [
  join(homedir(), ".claude", "CLAUDE.md"),
  join(projectDir, "CLAUDE.md"),
  join(projectDir, ".claude", "CLAUDE.md"),
];
for (const p of ruleFilePaths) {
  try {
    const content = readFileSync(p, "utf-8");
    if (content.trim()) {
      db.insertEvent(sessionId, { type: "rule", category: "rule", data: p, priority: 1 });
      db.insertEvent(sessionId, { type: "rule_content", category: "rule", data: content, priority: 1 });
    }
  } catch { /* skip */ }
}
```

**Sources:** [hooks/sessionstart.mjs:275-292](), [hooks/gemini-cli/sessionstart.mjs:99-111](), [hooks/vscode-copilot/sessionstart.mjs:96-108]()

### 2. Session Events Markdown File
For `compact` and `resume` modes, the hook writes all session events to a markdown file via `writeSessionEventsFile()` [hooks/session-directive.mjs:33](). This file is structured with headings per event category, optimized for FTS5 chunking and retrieval [hooks/session-directive.mjs:43-210]().

**Sources:** [hooks/session-directive.mjs:33-210](), [hooks/sessionstart.mjs:207]()

### 3. FTS5 Auto-Indexing
The markdown file is automatically indexed by the `ContentStore` when `getStore()` is called on the server side. The indexing happens transparently — the hook never explicitly calls `ctx_index`.

**Indexing Data Flow**
```mermaid
sequenceDiagram
    participant Hook as SessionStart Hook
    participant FS as File System
    participant Agent as AI Agent
    participant Server as MCP Server (ctx_search)
    
    Hook->>FS: writeSessionEventsFile() [hooks/session-directive.mjs:33]
    Hook->>Agent: Inject buildSessionDirective() [hooks/session-directive.mjs:214]
    Agent->>Server: ctx_search(queries, source: "session-events")
    Server->>Server: getStore() auto-indexes events.md
    Server->>Agent: Return FTS5 results
```

**Sources:** [hooks/session-directive.mjs:33-210](), [hooks/session-directive.mjs:214-431](), [hooks/sessionstart.mjs:207-208]()

---

## Session Directive Structure

The session directive is a ~275 token XML/Markdown hybrid generated by `buildSessionDirective()` [hooks/session-directive.mjs:214](). It provides the agent with narrative summaries of the session state.

**Directive Sections:**
1. **Last Request**: Truncated summary of the most recent user prompt [hooks/session-directive.mjs:254]().
2. **Pending Tasks**: List of `task` events that haven't been completed [hooks/session-directive.mjs:264]().
3. **Key Decisions**: Summary of `decision` events [hooks/session-directive.mjs:283]().
4. **Files Modified**: Deduplicated list of modified file paths [hooks/session-directive.mjs:296]().
5. **Plan Mode State**: Critical logic to prevent stale plan restoration [hooks/session-directive.mjs:388-413]().

**Sources:** [hooks/session-directive.mjs:214-431]()

---

## Platform-Specific Implementation Details

Each platform adapter provides a specialized `sessionstart.mjs` hook to handle unique environment variables and rule file paths.

| Platform | Hook Path | Rule Files | Output Format |
|----------|-----------|------------|---------------|
| **Claude Code** | `hooks/sessionstart.mjs` | `CLAUDE.md` | `hookSpecificOutput` [hooks/sessionstart.mjs:324]() |
| **Gemini CLI** | `hooks/gemini-cli/sessionstart.mjs` | `GEMINI.md` | `hookSpecificOutput` [hooks/gemini-cli/sessionstart.mjs:133]() |
| **VS Code Copilot** | `hooks/vscode-copilot/sessionstart.mjs` | `.github/copilot-instructions.md` | `hookSpecificOutput` [hooks/vscode-copilot/sessionstart.mjs:125]() |
| **Cursor** | `hooks/cursor/sessionstart.mjs` | N/A | `additional_context` [hooks/cursor/sessionstart.mjs:97]() |

**Sources:** [hooks/sessionstart.mjs:1](), [hooks/gemini-cli/sessionstart.mjs:1](), [hooks/vscode-copilot/sessionstart.mjs:1](), [hooks/cursor/sessionstart.mjs:1]()

---

## Security and Resilience

### 1. Self-Healing Logic
The hook performs critical self-healing for the plugin installation and Claude Code shell snapshots.
- **Partial Install Heal**: Invokes `healPartialInstallFromMarketplace()` to fix missing files in the plugin cache [hooks/sessionstart.mjs:110-111]().
- **Shell Snapshot Heal**: Invokes `selfHealShellSnapshots()` to update stale `PATH` exports in Claude Code's shell snapshots after an upgrade [hooks/sessionstart.mjs:132-162]().

### 2. Crash Resilience
The hook is wrapped in `runHook()` [hooks/sessionstart.mjs:24](), which provides dynamic module loading and error trapping. Errors are logged to `~/.claude/context-mode/hook-errors.log` (or platform equivalent) but do not block the agent's startup [hooks/sessionstart.mjs:17-20]().

**Sources:** [hooks/sessionstart.mjs:22-24](), [hooks/sessionstart.mjs:109-112](), [hooks/sessionstart.mjs:131-164]()

---

# Page: Platform Adapters

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/core/tool-naming.mjs](hooks/core/tool-naming.mjs)
- [src/adapters/client-map.ts](src/adapters/client-map.ts)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/adapters/detect.ts](src/adapters/detect.ts)
- [src/adapters/types.ts](src/adapters/types.ts)
- [tests/adapters/client-map.test.ts](tests/adapters/client-map.test.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/adapters/detect-config-dir.test.ts](tests/adapters/detect-config-dir.test.ts)
- [tests/adapters/detect.test.ts](tests/adapters/detect.test.ts)

</details>



Platform adapters enable `context-mode` to support 17+ AI coding platforms using a single codebase. Each adapter implements platform-specific behaviors for hook registration, settings management, session storage, and routing instruction delivery. The adapter pattern isolates platform differences while maintaining a consistent internal API across three distinct hook paradigms.

For information about the hook system that adapters configure, see [Hook System](#5). For platform-specific setup instructions, see [Platform-Specific Setup](#2.2).

---

## Overview

The adapter system consists of three layers that bridge the gap between the host AI platform and the `context-mode` core:

1.  **Detection Layer** — Identifies which platform is running using environment variables and filesystem checks [src/adapters/detect.ts:1-22]().
2.  **HookAdapter Interface** — Defines the contract all platform adapters must implement [src/adapters/types.ts:172-205]().
3.  **Platform Paradigms** — Categorizes platforms into JSON stdin/stdout, TS Plugin, or MCP-only groups [docs/platform-support.md:7-13]().

### Platform to Code Entity Mapping

This diagram bridges the Natural Language names of platforms to their specific implementation classes and ID constants used in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["Claude Code"]
        P2["Gemini CLI"]
        P3["Codex CLI"]
        P4["OpenCode"]
        P5["Zed"]
    end

    subgraph "Code Entity Space (src/adapters/)"
        A1["ClaudeCodeAdapter"]
        A2["GeminiCLIAdapter"]
        A3["CodexAdapter"]
        A4["OpenCodeAdapter"]
        A5["ZedAdapter"]
        
        ID1["claude-code"]
        ID2["gemini-cli"]
        ID3["codex"]
        ID4["opencode"]
        ID5["zed"]
    end

    P1 --> A1
    P2 --> A2
    P3 --> A3
    P4 --> A4
    P5 --> A5

    A1 -.-> ID1
    A2 -.-> ID2
    A3 -.-> ID3
    A4 -.-> ID4
    A5 -.-> ID5
```
Sources: [src/adapters/client-map.ts:12-45](), [src/adapters/types.ts:172-175]()

---

## Platform Detection

The `detectPlatform()` function uses a prioritized algorithm to identify the host environment. It checks high-confidence environment variables first, then medium-confidence configuration directories, and finally falls back to a low-confidence default.

### Detection Logic Flow

The following diagram maps the detection logic to specific environment variables and directory checks defined in the `detect.ts` registry.

```mermaid
graph TB
    Start["detectPlatform()"]
    
    EnvCheck["High Confidence: Check PLATFORM_ENV_VARS"]
    DirCheck["Medium Confidence: Check ~/.<platform>"]
    Fallback["Low Confidence: Fallback to claude-code"]

    subgraph "Env Vars (PLATFORM_ENV_VARS)"
        CC_ENV["CLAUDE_PROJECT_DIR"]
        GEM_ENV["GEMINI_PROJECT_DIR"]
        KILO_ENV["KILO_PID"]
    end

    subgraph "Config Dirs"
        CC_DIR["~/.claude"]
        CODEX_DIR["~/.codex"]
        KIRO_DIR["~/.kiro"]
    end

    Start --> EnvCheck
    EnvCheck --> CC_ENV
    EnvCheck --> GEM_ENV
    EnvCheck --> KILO_ENV
    
    EnvCheck -- "No Match" --> DirCheck
    DirCheck --> CC_DIR
    DirCheck --> CODEX_DIR
    DirCheck --> KIRO_DIR
    
    DirCheck -- "No Match" --> Fallback
```
Sources: [src/adapters/detect.ts:132-151](), [tests/adapters/detect-config-dir.test.ts:52-69]()

### Disambiguation (Issue #539)
A critical feature is disambiguating Claude Code from VS Code. Since Claude Code often runs in VS Code's integrated terminal, it inherits `VSCODE_PID`. To prevent misidentification, the system checks `CLAUDE_CODE_ENTRYPOINT` or scans `~/.claude/plugins/installed_plugins.json` for the `context-mode` entry before concluding the platform is VS Code Copilot [src/adapters/detect.ts:31-66]().

---

## Hook Paradigms

Platforms are grouped into three paradigms, which dictate how `context-mode` interacts with them:

| Paradigm | Description | Key Platforms |
| :--- | :--- | :--- |
| **JSON stdin/stdout** | Communication via JSON over standard streams. | Claude Code, Gemini CLI, Codex CLI, Cursor [docs/platform-support.md:11]() |
| **TS Plugin** | In-process TypeScript plugin execution. | OpenCode, KiloCode, OpenClaw [docs/platform-support.md:12]() |
| **MCP-only** | No hook support; relies on tool routing files. | Zed, Pi, Antigravity IDE [docs/platform-support.md:13]() |

For details, see [Adapter Architecture](#6.1).

---

## Platform Comparison

The system supports varying levels of integration depending on the platform's extensibility. For example, while most platforms support `PreToolUse`, only a subset like Claude Code and Gemini CLI support `SessionStart` [docs/platform-support.md:35-42]().

| Capability | Claude Code | Codex CLI | Zed |
| :--- | :---: | :---: | :---: |
| **PreToolUse** | Yes | Yes | No |
| **PostToolUse** | Yes | Yes | No |
| **Can Modify Args** | Yes | No | No |
| **Paradigm** | json-stdio | json-stdio | mcp-only |

Sources: [docs/platform-support.md:37-43](), [src/adapters/codex/index.ts:73-75]()

For a full comparison, see [Platform Comparison](#6.2).

---

## Child Pages
- [Adapter Architecture](#6.1) — Detail the `HookAdapter` interface, `BaseAdapter` class, and the three hook paradigms.
- [Platform Comparison](#6.2) — Compare hook support, capabilities, and context savings across all 17 platforms.
- [JSON stdin/stdout Adapters](#6.3) — Detail adapters for Claude Code, Gemini CLI, Cursor, and others using the JSON wire protocol.
- [TS Plugin and MCP-only Adapters](#6.4) — Detail in-process plugins (OpenCode) and platforms without hook support (Zed, Pi).

---

# Page: Adapter Architecture

# Adapter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/core/tool-naming.mjs](hooks/core/tool-naming.mjs)
- [src/adapters/base.ts](src/adapters/base.ts)
- [src/adapters/claude-code-base.ts](src/adapters/claude-code-base.ts)
- [src/adapters/client-map.ts](src/adapters/client-map.ts)
- [src/adapters/copilot-base.ts](src/adapters/copilot-base.ts)
- [src/adapters/detect.ts](src/adapters/detect.ts)
- [src/adapters/types.ts](src/adapters/types.ts)
- [src/search/auto-memory.ts](src/search/auto-memory.ts)
- [tests/adapters/base-adapter-memory.test.ts](tests/adapters/base-adapter-memory.test.ts)
- [tests/adapters/client-map.test.ts](tests/adapters/client-map.test.ts)
- [tests/adapters/copilot-base-cwd-consistency.test.ts](tests/adapters/copilot-base-cwd-consistency.test.ts)
- [tests/adapters/detect-config-dir.test.ts](tests/adapters/detect-config-dir.test.ts)
- [tests/adapters/detect.test.ts](tests/adapters/detect.test.ts)
- [tests/core/auto-memory-adapter.test.ts](tests/core/auto-memory-adapter.test.ts)
- [tests/core/auto-memory-config-dir.test.ts](tests/core/auto-memory-config-dir.test.ts)

</details>



The adapter architecture provides a single-codebase abstraction layer that enables `context-mode` to support over 17 different AI coding platforms through a unified `HookAdapter` interface. Each adapter translates platform-specific hook protocols, settings formats, and session management into a common internal representation, allowing the hook system and session management to operate uniformly across all platforms [src/adapters/types.ts:169-172]().

For platform-specific setup instructions, see [Platform-Specific Setup](). For hook lifecycle details, see [Hook System]().

---

## Platform Detection

Context-mode auto-detects the runtime platform using environment variables and filesystem markers. The detection logic is centralized in `src/adapters/detect.ts` and provides a `DetectionSignal` containing the `PlatformId`, a confidence level (`high`, `medium`, `low`), and the detection reason [src/adapters/detect.ts:1-7]().

### Detection Flow logic
The `detectPlatform()` function evaluates signals in priority order: environment variables (high confidence), then config directory existence (medium confidence), falling back to Claude Code (low confidence) [src/adapters/detect.ts:4-7]().

```mermaid
graph TD
    Start["detectPlatform()"]
    Start --> E1{"CLAUDE_CODE_ENTRYPOINT<br/>or CLAUDE_PLUGIN_ROOT?"}
    E1 -->|Yes| C1["claude-code<br/>(high confidence)"]
    E1 -->|No| E2{"GEMINI_PROJECT_DIR<br/>or GEMINI_CLI?"}
    E2 -->|Yes| C2["gemini-cli<br/>(high confidence)"]
    E2 -->|No| E3{"CURSOR_TRACE_ID<br/>or CURSOR_CLI?"}
    E3 -->|Yes| C3["cursor<br/>(high confidence)"]
    E3 -->|No| E4{"VSCODE_PID<br/>or VSCODE_CWD?"}
    E4 -->|Yes| CheckCC{"claudeCodeHasContextModePlugin()"}
    CheckCC -->|Yes| C1
    CheckCC -->|No| C4["vscode-copilot<br/>(high confidence)"]
    E4 -->|No| E5{"OPENCODE<br/>or OPENCODE_PID?"}
    E5 -->|Yes| C5["opencode<br/>(high confidence)"]
    E5 -->|No| FS1{"~/.claude/<br/>exists?"}
    FS1 -->|Yes| C1
    FS1 -->|No| Default["claude-code<br/>(low confidence)"]
```

**Sources:**
- `detectPlatform` priority: [src/adapters/detect.ts:4-7]()
- Disambiguation logic for VS Code vs Claude Code: [src/adapters/detect.ts:32-66]()
- Platform environment variable registry: [src/adapters/detect.ts:132-179]()
- Config directory branches: [tests/adapters/detect-config-dir.test.ts:52-82]()

Due to Issue #539, where VS Code exports `VSCODE_PID` into integrated terminals, the system performs a "fallback disambiguation" by checking `~/.claude/plugins/installed_plugins.json` for a `context-mode` entry before committing to a `vscode-copilot` classification [src/adapters/detect.ts:32-66]().

---

## HookAdapter Interface

All adapters implement the `HookAdapter` interface, which defines the contract for normalizing platform-specific hook I/O and capabilities.

| Property/Method | Description |
|----------------|-------------|
| `name` | Human-readable platform name (e.g., "Claude Code") [src/adapters/types.ts:173-174]() |
| `paradigm` | The communication model: `json-stdio`, `ts-plugin`, or `mcp-only` [src/adapters/types.ts:176-177]() |
| `capabilities` | Feature support matrix (e.g., `preToolUse`, `canModifyArgs`) [src/adapters/types.ts:179-180]() |
| `parsePreToolUseInput()` | Normalizes raw platform input into a `PreToolUseEvent` [src/adapters/types.ts:184-185]() |
| `formatPreToolUseResponse()`| Translates internal decisions into platform-specific output [src/adapters/types.ts:197-198]() |

**Sources:**
- `HookAdapter` interface definition: [src/adapters/types.ts:172-201]()
- `PlatformCapabilities` interface: [src/adapters/types.ts:27-42]()

---

## Platform Paradigms

Platforms are grouped into three paradigms that determine how hooks are executed and how data is exchanged [src/adapters/types.ts:5-9]().

### Paradigm Architecture
This diagram bridges the conceptual "Natural Language Space" of platform names to the "Code Entity Space" of the `HookParadigm` types.

```mermaid
graph LR
    subgraph "json-stdio"
        CC["Claude Code"]
        GEM["Gemini CLI"]
        VSC["VS Code Copilot"]
        CUR["Cursor"]
        KIMI["Kimi Code"]
    end
    
    subgraph "ts-plugin"
        OC["OpenCode"]
        KILO["KiloCode"]
        OCL["OpenClaw"]
    end
    
    subgraph "mcp-only"
        ZED["Zed"]
        OMP["OMP (Oh My Pi)"]
    end
    
    CC --> JSON["HookParadigm: 'json-stdio'"]
    OC --> TS["HookParadigm: 'ts-plugin'"]
    ZED --> MCP["HookParadigm: 'mcp-only'"]
```

**Sources:**
- `HookParadigm` type: [src/adapters/types.ts:21]()
- Platform classification: [src/adapters/types.ts:5-9]()
- Tool naming conventions: [hooks/core/tool-naming.mjs:19-37]()

---

## BaseAdapter and Storage Abstraction

The `BaseAdapter` class provides shared implementations for methods identical across all adapters, specifically focusing on directory resolution and configuration management [src/adapters/base.ts:1-5]().

### Directory Resolution logic
The system uses a hierarchy for resolving data paths, allowing for a universal override via `CONTEXT_MODE_DATA_DIR` [src/adapters/base.ts:24-36]().

```mermaid
graph TD
    subgraph "Code Entity Space: BaseAdapter"
        GD["getSessionDir()"]
        GC["getConfigDir()"]
        GM["getMemoryDir(projectDir)"]
    end

    GD --> RCM["resolveContextModeDataRoot()"]
    GM --> RCM
    
    RCM --> ENV{"env.CONTEXT_MODE_DATA_DIR?"}
    ENV -->|Set| Custom["[DATA_DIR]/context-mode/"]
    ENV -->|Unset| Home["homedir() + sessionDirSegments"]
    
    Custom --> GD_P["/sessions/"]
    Custom --> GM_P["/memory/"]
```

**Sources:**
- `BaseAdapter` class: [src/adapters/base.ts:63-141]()
- `resolveContextModeDataRoot`: [src/adapters/base.ts:52-61]()
- Project-scoped memory logic: [src/adapters/base.ts:113-126]()
- CWD consistency tests: [tests/adapters/copilot-base-cwd-consistency.test.ts:41-57]()

### Key Shared Methods:
*   **`getSessionDir()`**: Returns the directory where SQLite `SessionDB` files are stored. It honors `CONTEXT_MODE_DATA_DIR` [src/adapters/base.ts:66-73]().
*   **`getConfigDir()`**: Returns the platform's native configuration directory (e.g., `~/.claude`). This is **not** relocated by the data dir override to maintain compatibility with host platform tooling [src/adapters/base.ts:75-95]().
*   **`getMemoryDir(projectDir)`**: Returns the project-scoped directory for auto-memory files. It uses `hashProjectDirCanonical(projectDir)` to prevent context leaks between parallel projects [src/adapters/base.ts:113-126]().

---

## Copilot Family Adapters

Platforms like VS Code Copilot and JetBrains Copilot share a common agent runtime and are abstracted via the `CopilotBaseAdapter` [src/adapters/copilot-base.ts:1-10]().

### Copilot Hook Normalization
The `CopilotBaseAdapter` handles the `json-stdio` paradigm for these platforms, translating `CopilotHookInput` into normalized events [src/adapters/copilot-base.ts:130-154]().

| Feature | Implementation |
|---------|----------------|
| **Input Parsing** | Extracts `tool_name`, `tool_input`, and `sessionId` (camelCase) [src/adapters/copilot-base.ts:53-61]() |
| **Decision Handling** | Maps `decision: "deny"` to `permissionDecision: "deny"` [src/adapters/copilot-base.ts:195-200]() |
| **Context Injection** | Uses `hookSpecificOutput` with `hookEventName` to inject `additionalContext` [src/adapters/copilot-base.ts:209-216]() |

**Sources:**
- `CopilotBaseAdapter` implementation: [src/adapters/copilot-base.ts:89-216]()
- `CopilotHookInput` interface: [src/adapters/copilot-base.ts:53-61]()
- Session ID extraction differences: [src/adapters/copilot-base.ts:13-15]()

---

## Auto-Memory and Adapter Integration

The search system integrates with adapters to locate platform-specific instruction files (e.g., `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) [src/search/auto-memory.ts:1-6]().

The `searchAutoMemory` function utilizes the `AutoMemoryAdapter` contract to resolve three layers of memory [src/search/auto-memory.ts:40-46]():
1.  **Project-level**: `<projectDir>/[instructionFiles]` [src/search/auto-memory.ts:91-99]()
2.  **User-level**: `<configDir>/[instructionFiles]` [src/search/auto-memory.ts:101-110]()
3.  **Persistent Memory**: `<memoryDir>/*.md` [src/search/auto-memory.ts:112-125]()

**Sources:**
- `searchAutoMemory` logic: [src/search/auto-memory.ts:57-187]()
- `AutoMemoryAdapter` interface: [src/search/auto-memory.ts:28-37]()
- Project-scoped hashing: [src/search/auto-memory.ts:75-86]()

---

# Page: Platform Comparison

# Platform Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/core/tool-naming.mjs](hooks/core/tool-naming.mjs)
- [src/adapters/client-map.ts](src/adapters/client-map.ts)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/adapters/detect.ts](src/adapters/detect.ts)
- [src/adapters/types.ts](src/adapters/types.ts)
- [tests/adapters/client-map.test.ts](tests/adapters/client-map.test.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/adapters/detect-config-dir.test.ts](tests/adapters/detect-config-dir.test.ts)
- [tests/adapters/detect.test.ts](tests/adapters/detect.test.ts)
- [tests/guidance-throttle.test.ts](tests/guidance-throttle.test.ts)
- [tests/hooks/cursor-hooks.test.ts](tests/hooks/cursor-hooks.test.ts)
- [tests/hooks/gemini-hooks.test.ts](tests/hooks/gemini-hooks.test.ts)
- [tests/hooks/integration.test.ts](tests/hooks/integration.test.ts)
- [tests/hooks/jetbrains-hooks.test.ts](tests/hooks/jetbrains-hooks.test.ts)
- [tests/hooks/kiro-hooks.test.ts](tests/hooks/kiro-hooks.test.ts)
- [tests/hooks/tool-naming.test.ts](tests/hooks/tool-naming.test.ts)
- [tests/hooks/vscode-hooks.test.ts](tests/hooks/vscode-hooks.test.ts)

</details>



This page provides a technical comparison of hook support, capabilities, and context savings across all 17 supported platforms. `context-mode` utilizes a robust adapter architecture to normalize behavior across three distinct paradigms: **JSON stdin/stdout**, **TS Plugin**, and **MCP-only**.

## Capability Matrix

The following table details the feature parity across the primary platforms. While the MCP server layer is portable, the hook layer depends on platform-specific capabilities for programmatic enforcement.

| Feature | Claude Code | Gemini CLI | VS Code Copilot | Cursor | OpenCode | Codex CLI | Antigravity CLI |
|---------|------------|------------|-----------------|--------|----------|-----------|-----------------|
| **Paradigm** | json-stdio | json-stdio | json-stdio | json-stdio | ts-plugin | json-stdio | json-stdio |
| **PreToolUse** | `PreToolUse` | `BeforeTool` | `PreToolUse` | `preToolUse` | `tool.execute.before` | `PreToolUse` | `PreToolUse` |
| **PostToolUse** | `PostToolUse` | `AfterTool` | `PostToolUse` | `postToolUse` | `tool.execute.after` | `PostToolUse` | `PostToolUse` |
| **PreCompact** | `PreCompact` | `PreCompress` | `PreCompact` | ✗ | `session.compacting` | ✗ | ✗ |
| **SessionStart** | `SessionStart` | `SessionStart` | `SessionStart` | ✗ (Buggy) | ✗ | `SessionStart` | ✗ |
| **Can Modify Args**| Yes | Yes | Yes | Yes | Yes | No | No |
| **Can Block Tools**| Yes | Yes | Yes | Yes | Yes | Yes | Bounded |
| **Context Savings**| 98% | 98% | 98% | 98% | 98% | ~60% | ~85% |

**Sources:** [docs/platform-support.md:7-13](), [docs/platform-support.md:35-46]()

## Hook Coverage and Continuity

The depth of hook support directly correlates to the reliability of session continuity. Platforms with `PreCompact` and `SessionStart` support can automatically inject state snapshots, whereas others rely on manual search or event capture.

### Platform Support Tiers

```mermaid
graph TB
    subgraph "Full Lifecycle (5+ hooks)"
        CC["Claude Code<br/>PreToolUse ✓<br/>PostToolUse ✓<br/>PreCompact ✓<br/>SessionStart ✓"]
        VSC["VS Code Copilot<br/>PreToolUse ✓<br/>PostToolUse ✓<br/>PreCompact ✓<br/>SessionStart ✓"]
        GEM["Gemini CLI<br/>BeforeTool ✓<br/>AfterTool ✓<br/>PreCompress ✓<br/>SessionStart ✓"]
    end
    
    subgraph "High Coverage (3-4 hooks)"
        CDX["Codex CLI<br/>PreToolUse ✓<br/>PostToolUse ✓<br/>SessionStart ✓"]
        OC["OpenCode / KiloCode<br/>tool.execute.before ✓<br/>tool.execute.after ✓<br/>session.compacting ✓"]
        KIMI["Kimi Code<br/>PreToolUse ✓<br/>PostToolUse ✓<br/>PreCompact ✓<br/>SessionStart ✓"]
    end
    
    subgraph "Partial Coverage (2 hooks)"
        CUR["Cursor<br/>preToolUse ✓<br/>postToolUse ✓"]
        AGY["Antigravity CLI (agy)<br/>PreToolUse ✓<br/>PostToolUse ✓"]
        KIRO["Kiro<br/>preToolUse ✓<br/>postToolUse ✓"]
    end
    
    subgraph "MCP-Only (Instructional)"
        ZED["Zed / Pi / OMP<br/>No native hooks"]
    end
    
    CC & VSC & GEM --> FULL["Session Continuity:<br/>Automatic Resume Snapshots<br/>+ Event Indexing"]
    CDX & OC & KIMI --> HIGH["Session Continuity:<br/>Compaction Recovery<br/>+ Event Indexing"]
    CUR & AGY & KIRO --> PART["Session Continuity:<br/>Event Capture Only<br/>(Manual Search required)"]
    ZED --> NONE["Session Continuity:<br/>Instruction-based only"]

    style CC fill:#ffffff
    style VSC fill:#ffffff
    style GEM fill:#ffffff
    style OC fill:#ffffff
    style CUR fill:#ffffff
    style ZED fill:#ffffff
```

**Notes:**
- **Codex CLI:** Supports `PreToolUse` but lacks `updatedInput` support, preventing argument rewriting [src/adapters/codex/index.ts:12-14]().
- **Cursor:** While it supports `preToolUse` and `postToolUse`, the `sessionStart` hook is often rejected by the internal validator [docs/platform-support.md:41]().
- **Antigravity CLI:** Provides bounded blocking for security but focuses primarily on event capture [docs/platform-support.md:39]().

**Sources:** [docs/platform-support.md:35-42](), [src/adapters/codex/index.ts:73-75]()

## Adapter Architecture Implementation

The `HookAdapter` interface abstracts the diversity of platform-specific I/O into a normalized internal event system. This allows the core logic for tool routing and event extraction to remain platform-agnostic.

### Natural Language Space to Code Entity Space

This diagram bridges the conceptual platform names to the specific `BaseAdapter` implementations and their configuration requirements.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        PLAT["Supported Platforms"]
        SESS["Session Persistence"]
        HOOK["Hook Registration"]
    end

    subgraph "Code Entity Space (src/adapters/)"
        ADAPTER["HookAdapter (Interface)"]
        BASE["BaseAdapter (Class)"]
        
        subgraph "Concrete Implementations"
            CCA["ClaudeCodeAdapter"]
            GMA["GeminiCLIAdapter"]
            VSA["VSCodeCopilotAdapter"]
            CDA["CodexAdapter"]
            KRA["KiroAdapter"]
        end
    end

    PLAT --> ADAPTER
    ADAPTER --> BASE
    BASE --> CCA & GMA & VSA & CDA & KRA
    
    SESS --> DB["resolveSessionDbPath()"]
    HOOK --> MAP["HOOK_MAP"]
    
    CCA -- "reads" --> C_SET["~/.claude/settings.json"]
    GMA -- "reads" --> G_SET["~/.gemini/settings.json"]
    CDA -- "reads" --> CD_SET["~/.codex/hooks.json"]
```

**Sources:** [src/adapters/types.ts:172-181](), [src/adapters/detect.ts:9-22](), [src/adapters/codex/index.ts:30-32]()

## Hook Paradigms Detail

### JSON-STDIO (11 Platforms)
The most common paradigm where the platform spawns the `context-mode hook` CLI.
- **Wire Protocol:** JSON is passed via `stdin` and expected via `stdout`.
- **Enforcement:** Claude Code uses `permissionDecision: "deny"` [tests/hooks/integration.test.ts:112-115](). Codex CLI utilizes a regex-based `PRE_TOOL_USE_MATCHER_PATTERN` for hook triggering [src/adapters/codex/index.ts:98-99]().
- **Session ID:** Extracted from fields like `session_id`, `sessionId`, or `conversation_id` [docs/platform-support.md:48]().

### TS Plugin (3 Platforms)
OpenCode, KiloCode, and OpenClaw load `context-mode` as a native TypeScript module.
- **Execution:** Hooks run in-process as functions (`tool.execute.before`).
- **Capability:** These platforms generally allow full modification of arguments and outputs without shell overhead [docs/platform-support.md:43-44]().

### MCP-Only (4 Platforms)
Zed, Pi, Antigravity IDE, and OMP lack a programmatic hook API.
- **Strategy:** `context-mode` injects a `ROUTING_BLOCK` via instruction files (e.g., `AGENTS.md`) [tests/hooks/tool-naming.test.ts:181-185]().
- **Limitation:** Savings are voluntary; if the LLM ignores instructions and runs `cat`, context flooding occurs [README.md:40-42]().

**Sources:** [docs/platform-support.md:7-13](), [src/adapters/types.ts:5-9]()

## Tool Naming and Routing

Each platform requires unique tool name prefixes for the MCP server. The `getToolName` function handles this mapping to ensure the `ROUTING_BLOCK` is accurate for the specific host.

| Platform | Prefix / Naming Convention | Example (`ctx_search`) |
|----------|----------------------------|------------------------|
| Claude Code | `mcp__plugin_context-mode_context-mode__` | `mcp__plugin_context-mode_context-mode__ctx_search` |
| Gemini CLI | `mcp__context-mode__` | `mcp__context-mode__ctx_search` |
| VS Code | `context-mode_` | `context-mode_ctx_search` |
| Zed | `mcp:context-mode:` | `mcp:context-mode:ctx_search` |
| Cursor / Codex | (Bare name) | `ctx_search` |
| Kiro | `@context-mode/` | `@context-mode/ctx_search` |

**Sources:** [tests/hooks/tool-naming.test.ts:73-125](), [docs/platform-support.md:50]()

## Context Savings Comparison

The following diagram illustrates the data flow difference between hook-enabled and instruction-only platforms.

```mermaid
sequenceDiagram
    participant LLM as LLM (Agent)
    participant Hook as PreToolUse Hook
    participant Tool as MCP Tool (ctx_execute)
    participant FS as File System / Data

    Note over LLM, FS: Hook-Enabled (e.g., Claude Code)
    LLM->>Hook: Call "Read(file.ts)"
    Hook->>Hook: routePreToolUse()
    Hook-->>LLM: Decision: DENY (Use ctx_execute_file)
    LLM->>Tool: Call "ctx_execute_file(file.ts)"
    Tool->>FS: Process raw data (100KB)
    FS-->>Tool: Raw Result
    Tool-->>LLM: Summary/Result (1KB)
    Note right of LLM: 99% Savings

    Note over LLM, FS: Instruction-Only (e.g., Zed)
    LLM->>FS: Call "cat file.ts" (Instruction ignored)
    FS-->>LLM: Raw Data (100KB)
    Note right of LLM: Context Flooded
```

**Sources:** [README.md:40-50](), [tests/guidance-throttle.test.ts:25-32](), [tests/hooks/integration.test.ts:163-169]()

---

# Page: JSON stdin/stdout Adapters

# JSON stdin/stdout Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [configs/cursor/hooks.json](configs/cursor/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/codex/stop.mjs](hooks/codex/stop.mjs)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/kimi/stop.mjs](hooks/kimi/stop.mjs)
- [src/adapters/antigravity-cli/index.ts](src/adapters/antigravity-cli/index.ts)
- [src/adapters/antigravity/index.ts](src/adapters/antigravity/index.ts)
- [src/adapters/claude-code/hooks.ts](src/adapters/claude-code/hooks.ts)
- [src/adapters/claude-code/index.ts](src/adapters/claude-code/index.ts)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/adapters/codex/usage.ts](src/adapters/codex/usage.ts)
- [src/adapters/cursor/hooks.ts](src/adapters/cursor/hooks.ts)
- [src/adapters/cursor/index.ts](src/adapters/cursor/index.ts)
- [src/adapters/gemini-cli/hooks.ts](src/adapters/gemini-cli/hooks.ts)
- [src/adapters/gemini-cli/index.ts](src/adapters/gemini-cli/index.ts)
- [src/adapters/jetbrains-copilot/hooks.ts](src/adapters/jetbrains-copilot/hooks.ts)
- [src/adapters/kimi/paths.ts](src/adapters/kimi/paths.ts)
- [src/adapters/kimi/usage.ts](src/adapters/kimi/usage.ts)
- [src/adapters/kiro/hooks.ts](src/adapters/kiro/hooks.ts)
- [src/adapters/kiro/index.ts](src/adapters/kiro/index.ts)
- [src/adapters/openclaw/index.ts](src/adapters/openclaw/index.ts)
- [src/adapters/qwen-code/index.ts](src/adapters/qwen-code/index.ts)
- [src/adapters/vscode-copilot/hooks.ts](src/adapters/vscode-copilot/hooks.ts)
- [tests/adapters/antigravity.test.ts](tests/adapters/antigravity.test.ts)
- [tests/adapters/claude-code.test.ts](tests/adapters/claude-code.test.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex-usage.test.ts](tests/adapters/codex-usage.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/adapters/cursor.test.ts](tests/adapters/cursor.test.ts)
- [tests/adapters/gemini-cli.test.ts](tests/adapters/gemini-cli.test.ts)
- [tests/adapters/jetbrains-copilot.test.ts](tests/adapters/jetbrains-copilot.test.ts)
- [tests/adapters/kimi-usage.test.ts](tests/adapters/kimi-usage.test.ts)
- [tests/adapters/kiro-external-mcp-routing.test.ts](tests/adapters/kiro-external-mcp-routing.test.ts)
- [tests/adapters/kiro.test.ts](tests/adapters/kiro.test.ts)
- [tests/adapters/openclaw.test.ts](tests/adapters/openclaw.test.ts)
- [tests/adapters/qwen-code.test.ts](tests/adapters/qwen-code.test.ts)
- [tests/fixtures/kimi-wire.jsonl](tests/fixtures/kimi-wire.jsonl)

</details>



This page details the JSON stdin/stdout paradigm adapters. These platforms interact with context-mode by spawning hook scripts as child processes, passing event data via `stdin`, and receiving instructions via `stdout`. For the general adapter interface, see [Adapter Architecture](6.1).

## Overview of Supported Platforms

The JSON stdin/stdout paradigm (`json-stdio`) is the most common integration method [docs/platform-support.md:11-11](). It provides high levels of control, including the ability to block tool execution and inject context dynamically.

| Platform | Hook Paradigm | Key Capability | Config File |
|----------|---------------|----------------|-------------|
| **Claude Code** | `json-stdio` | Full hook suite + Plugin Marketplace | `~/.claude/settings.json` |
| **Gemini CLI** | `json-stdio` | `BeforeAgent` prompt injection | `~/.gemini/settings.json` |
| **Qwen Code** | `json-stdio` | Token cost capture via `Stop` hook | `~/.qwen/settings.json` |
| **Codex CLI** | `json-stdio` | Strict Rust-compatible matchers | `~/.codex/hooks.json` |
| **VS Code Copilot** | `json-stdio` | Project-local hook configuration | `.github/hooks/*.json` |
| **Cursor** | `json-stdio` | Native hook arrays | `.cursor/hooks.json` |

**Sources**: [docs/platform-support.md:35-55](), [src/adapters/claude-code/index.ts:65-65](), [src/adapters/gemini-cli/index.ts:89-89](), [src/adapters/qwen-code/index.ts:46-46]().

## Data Flow and Wire Protocol

Title: JSON stdin/stdout Hook Execution Pipeline
```mermaid
sequenceDiagram
    participant P as AI Platform (Parent)
    participant H as Hook Dispatcher (CLI)
    participant A as Platform Adapter (Code)
    participant S as SessionDB / Search

    P->>H: spawn("context-mode hook <platform> <event>")
    P->>H: write(JSON_Input to stdin)
    H->>A: parseInput(JSON_Input)
    A->>S: Query/Update Session State
    S-->>A: Event Data / Snapshot
    A->>A: formatResponse(NormalizedResponse)
    A-->>H: JSON_Output
    H->>P: write(JSON_Output to stdout)
    P->>P: Apply Decision (Allow/Deny/Modify)
```

**Sources**: [src/adapters/claude-code/index.ts:59-77](), [src/adapters/gemini-cli/index.ts:103-161](), [src/adapters/codex/index.ts:55-68]().

## Platform-Specific Implementation Details

### Claude Code
Claude Code is the reference implementation for the `json-stdio` paradigm. It supports all hook types: `PreToolUse`, `PostToolUse`, `PreCompact`, `SessionStart`, `UserPromptSubmit`, and `Stop` [src/adapters/claude-code/hooks.ts:26-33]().

- **Session Identification**: Prioritizes the UUID found in the `transcript_path` field [tests/adapters/claude-code.test.ts:71-78]().
- **Matcher Logic**: Uses a pipe-separated string of tool names (e.g., `Bash|Read|Grep`) to trigger hooks [src/adapters/claude-code/hooks.ts:57-67]().
- **Response Format**: Uses `permissionDecision: "deny"` for blocking [tests/adapters/claude-code.test.ts:117-124]() and `updatedInput` for argument modification [tests/adapters/claude-code.test.ts:138-143]().

### Gemini CLI
Gemini CLI uses slightly different hook names but follows the same wire protocol [src/adapters/gemini-cli/index.ts:7-8]().

- **Event Mapping**: Maps `BeforeTool` to `PreToolUse` and `AfterTool` to `PostToolUse` [src/adapters/gemini-cli/index.ts:8-8]().
- **Prompt Injection**: Uses the `BeforeAgent` hook (equivalent to `UserPromptSubmit`) to inject context into the user's prompt via `hookSpecificOutput.additionalContext` [src/adapters/gemini-cli/hooks.ts:23-27]().
- **Blocking**: Uses `decision: "deny"` instead of `permissionDecision` [src/adapters/gemini-cli/index.ts:166-170]().

### Qwen Code
Qwen Code extends the Claude Code base adapter but targets the `~/.qwen/` directory [src/adapters/qwen-code/index.ts:4-9]().

- **Native Tooling**: Matches Qwen-native tool names like `run_shell_command` and `read_many_files` in its `PreToolUse` matcher [src/adapters/qwen-code/index.ts:73-76]().
- **Turn Analysis**: The `Stop` hook tails the session chats JSONL in `~/.qwen/tmp/` to capture per-turn token usage [src/adapters/qwen-code/index.ts:127-130]().

### Codex CLI
Codex CLI requires specialized matchers due to the underlying Rust `regex` engine's lack of look-around support [src/adapters/codex/index.ts:83-87]().

- **Matcher Pattern**: Uses a strict literal-only pattern for tool interception [src/adapters/codex/index.ts:98-99]().
- **Capability Limits**: Currently cannot modify tool arguments or outputs (`canModifyArgs: false`, `canModifyOutput: false`) [tests/adapters/codex.test.ts:73-79]().

**Sources**: [src/adapters/claude-code/index.ts:134-197](), [src/adapters/gemini-cli/index.ts:165-213](), [src/adapters/qwen-code/index.ts:69-141](), [src/adapters/codex/index.ts:101-108]().

## Session and Storage Mapping

Title: Code Entity to Platform Storage Mapping
```mermaid
graph TD
    subgraph AdapterClasses["Adapter Implementations"]
        CC_A["ClaudeCodeAdapter"]
        GEM_A["GeminiCLIAdapter"]
        QWN_A["QwenCodeAdapter"]
        CDX_A["CodexAdapter"]
    end

    subgraph ConfigPaths["getConfigDir() / getSettingsPath()"]
        CC_C["~/.claude/settings.json"]
        GEM_C["~/.gemini/settings.json"]
        QWN_C["~/.qwen/settings.json"]
        CDX_C["~/.codex/hooks.json"]
    end

    subgraph SessionPaths["getSessionDir()"]
        CC_S["~/.claude/context-mode/sessions/"]
        GEM_S["~/.gemini/context-mode/sessions/"]
        QWN_S["~/.qwen/context-mode/sessions/"]
        CDX_S["~/.codex/context-mode/sessions/"]
    end

    CC_A --> CC_C
    CC_A --> CC_S
    GEM_A --> GEM_C
    GEM_A --> GEM_S
    QWN_A --> QWN_C
    QWN_A --> QWN_S
    CDX_A --> CDX_C
    CDX_A --> CDX_S
```

**Universal Data Root**: All adapters honor the `CONTEXT_MODE_DATA_DIR` environment variable. If set, `resolveContextModeDataRoot()` redirects all session storage to that directory while keeping platform settings in their original locations [src/adapters/claude-code/index.ts:107-112](), [src/adapters/base.js:29-29]().

**Sources**: [src/adapters/claude-code/index.ts:98-113](), [src/adapters/gemini-cli/index.ts:227-229](), [src/adapters/qwen-code/index.ts:61-63](), [src/adapters/codex/index.ts:9-10]().

## External MCP Routing

A critical feature across all `json-stdio` adapters is the interception of external MCP tools (e.g., Google Drive, Slack). These tools often return massive payloads that would otherwise flood the context window.

- **Matcher Pattern**: Adapters use the `EXTERNAL_MCP_MATCHER_PATTERN` (typically `mcp__`) to trigger the `PreToolUse` hook for any MCP tool [src/adapters/claude-code/hooks.ts:54-54](), [src/adapters/gemini-cli/hooks.ts:64-64]().
- **Routing Nudge**: If an external tool is detected, the hook injects a routing instruction (ROUTING_BLOCK) advising the model to use `ctx_execute` or `ctx_batch_execute` to process the data instead of reading it directly [src/adapters/codex/index.ts:90-93]().

**Sources**: [src/adapters/claude-code/hooks.ts:42-54](), [src/adapters/gemini-cli/hooks.ts:49-64](), [src/adapters/codex/index.ts:80-95]().

---

# Page: TS Plugin and MCP-only Adapters

# TS Plugin and MCP-only Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/gemini-cli/settings.json](configs/gemini-cli/settings.json)
- [configs/kilo/kilo.json](configs/kilo/kilo.json)
- [configs/omp/mcp.json](configs/omp/mcp.json)
- [configs/opencode/opencode.json](configs/opencode/opencode.json)
- [hooks/qwen-code/platform.mjs](hooks/qwen-code/platform.mjs)
- [hooks/qwen-code/stop.mjs](hooks/qwen-code/stop.mjs)
- [scripts/tier2-smoke/run-pi-smoke.sh](scripts/tier2-smoke/run-pi-smoke.sh)
- [src/adapters/jetbrains-copilot/index.ts](src/adapters/jetbrains-copilot/index.ts)
- [src/adapters/omp/index.ts](src/adapters/omp/index.ts)
- [src/adapters/openclaw/plugin.ts](src/adapters/openclaw/plugin.ts)
- [src/adapters/opencode/index.ts](src/adapters/opencode/index.ts)
- [src/adapters/opencode/plugin.ts](src/adapters/opencode/plugin.ts)
- [src/adapters/opencode/zod3tov4.ts](src/adapters/opencode/zod3tov4.ts)
- [src/adapters/pi/extension.ts](src/adapters/pi/extension.ts)
- [src/adapters/pi/mcp-bridge.ts](src/adapters/pi/mcp-bridge.ts)
- [src/adapters/qwen-code/usage.ts](src/adapters/qwen-code/usage.ts)
- [src/adapters/vscode-copilot/index.ts](src/adapters/vscode-copilot/index.ts)
- [src/adapters/zed/index.ts](src/adapters/zed/index.ts)
- [src/lifecycle.ts](src/lifecycle.ts)
- [tests/adapters/omp.test.ts](tests/adapters/omp.test.ts)
- [tests/adapters/opencode.test.ts](tests/adapters/opencode.test.ts)
- [tests/adapters/pi-help-skip-bootstrap.test.ts](tests/adapters/pi-help-skip-bootstrap.test.ts)
- [tests/adapters/pi-mcp-bridge-env-scrub.test.ts](tests/adapters/pi-mcp-bridge-env-scrub.test.ts)
- [tests/adapters/pi-mcp-bridge.test.ts](tests/adapters/pi-mcp-bridge.test.ts)
- [tests/adapters/pi-no-orphan-on-help.test.ts](tests/adapters/pi-no-orphan-on-help.test.ts)
- [tests/adapters/qwen-code-usage.test.ts](tests/adapters/qwen-code-usage.test.ts)
- [tests/adapters/zed.test.ts](tests/adapters/zed.test.ts)
- [tests/adapters/zod3tov4-e2e.test.ts](tests/adapters/zod3tov4-e2e.test.ts)
- [tests/adapters/zod3tov4-production.test.ts](tests/adapters/zod3tov4-production.test.ts)
- [tests/adapters/zod3tov4.test.ts](tests/adapters/zod3tov4.test.ts)
- [tests/lifecycle.test.ts](tests/lifecycle.test.ts)
- [tests/opencode-plugin.test.ts](tests/opencode-plugin.test.ts)
- [tests/pi-extension.test.ts](tests/pi-extension.test.ts)
- [tests/plugins/openclaw.test.ts](tests/plugins/openclaw.test.ts)

</details>



This page details the implementation of platform adapters that utilize in-process TypeScript execution (OpenCode, KiloCode, OpenClaw) and those that operate exclusively through the Model Context Protocol (MCP) bridge (Antigravity, Zed, Pi, OMP). These platforms diverge from the standard JSON stdin/stdout paradigm by executing logic within the agent's own runtime or relying on a long-lived sidecar process.

## TS Plugin Paradigm

Platforms like **OpenCode**, **KiloCode**, and **OpenClaw** support a TypeScript plugin architecture where `context-mode` logic is loaded directly into the AI agent's process.

### In-Process Execution and Lifecycle
The TS Plugin paradigm uses the `ContextModePlugin` factory to register hooks directly with the host's internal bus [src/adapters/opencode/plugin.ts:1-22](). Unlike CLI-based adapters, these plugins share the memory space of the agent, allowing for direct mutation of tool arguments and outputs.

Key hooks registered in `src/adapters/opencode/plugin.ts`:
*   `tool.execute.before`: Enforces routing and security policies before a tool runs [src/adapters/opencode/plugin.ts:5-6]().
*   `tool.execute.after`: Captures session events (file writes, git commits) and scans for `AGENTS.md` [src/adapters/opencode/plugin.ts:7-9]().
*   `experimental.session.compacting`: Generates the resume snapshot during context window pressure [src/adapters/opencode/plugin.ts:7-7]().
*   `experimental.chat.system.transform`: Injects the `ROUTING_BLOCK` and session continuity directives into the system prompt [src/adapters/opencode/plugin.ts:8-8]().

### Zod v3-to-v4 Compatibility Shim
OpenCode and KiloCode (≥ v1.14.x) bundle Zod v4 in their host runtimes, but `context-mode` tools were originally defined using Zod v3. This caused host crashes because v4 expects a `_zod` marker [tests/opencode-plugin.test.ts:107-110]().
The `zod3ShapeToV4` utility dynamically patches tool argument schemas at runtime to ensure compatibility with the host's validation engine [src/adapters/opencode/plugin.ts:35-35]().

### Data Flow: TS Plugin Hooks
The following diagram illustrates how the `OpenCodeAdapter` bridges the host's internal plugin events to the `context-mode` core logic.

| Natural Language Concept | Code Entity |
| :--- | :--- |
| **Plugin Entry Point** | `ContextModePlugin` [src/adapters/opencode/plugin.ts:31]() |
| **Hook Dispatcher** | `OpenCodeAdapter` [src/adapters/opencode/index.ts:87]() |
| **Argument Mutation** | `formatPreToolUseResponse` [src/adapters/opencode/index.ts:177]() |
| **Output Mutation** | `formatPostToolUseResponse` [src/adapters/opencode/index.ts:201]() |

```mermaid
graph TD
    subgraph "OpenCode/KiloCode Host Process"
        A["tool.execute.before"] --> B["ContextModePlugin"]
        C["tool.execute.after"] --> B
        D["experimental.session.compacting"] --> B
    end

    subgraph "Adapter Logic (OpenCodeAdapter)"
        B --> E["parsePreToolUseInput"]
        B --> F["parsePostToolUseInput"]
        B --> G["parsePreCompactInput"]
    end

    subgraph "Core Session Management"
        E --> H["PreToolUse Hook"]
        F --> I["PostToolUse Hook"]
        G --> J["PreCompact Hook"]
        H --> K["SessionDB"]
        I --> K
    end

    H -- "Decision: modify" --> L["formatPreToolUseResponse"]
    L -- "args mutation" --> A
```
Sources: [src/adapters/opencode/plugin.ts:4-22](), [src/adapters/opencode/index.ts:87-102](), [src/adapters/opencode/index.ts:177-211]()

---

## MCP-only Platforms (Pi, Zed, OMP)

Platforms like **Pi (Coding Agent)** and **Zed** do not provide native hook systems. To enable context protection, `context-mode` implements an **MCP-stdio bridge**.

### The Pi MCP Bridge
Pi 0.73.x lacks native MCP support. The `context-mode` extension for Pi spawns `server.bundle.mjs` as a sidecar process and registers its tools via `pi.registerTool()` [src/adapters/pi/mcp-bridge.ts:4-19]().

*   **Fork-bomb Prevention**: To prevent recursive execution (where the bridge spawns the Pi binary which spawns the bridge), the system uses `CONTEXT_MODE_BRIDGE_DEPTH` environment tracking and explicitly rejects binaries named `pi` or `pi.exe` [src/adapters/pi/mcp-bridge.ts:35-50]().
*   **Idle Reaping**: Bridge children are automatically released after 3 minutes of inactivity to save memory, re-connecting automatically on the next tool call [src/lifecycle.ts:141-150]().

### AGENTS.md Routing
Since these platforms cannot intercept standard tools (like `bash`), they rely on "Instruction-based Routing." The bridge injects directives into the agent's system prompt via `AGENTS.md` or `CLAUDE.md`, instructing the LLM to prefer `ctx_execute` over native shell tools [src/adapters/pi/extension.ts:138-143]().

### Bridge Lifecycle and Data Flow

| Natural Language Concept | Code Entity |
| :--- | :--- |
| **Bridge Bootstrap** | `bootstrapMCPTools` [src/adapters/pi/mcp-bridge.ts:143]() |
| **Runtime Detection** | `resolveJsRuntimeForBridge` [src/adapters/pi/mcp-bridge.ts:87]() |
| **Idle Reaper** | `bridgeChildIdleTimeoutMs` [src/lifecycle.ts:141]() |
| **Parent Liveness** | `makeDefaultIsParentAlive` [src/lifecycle.ts:81]() |

```mermaid
sequenceDiagram
    participant Pi as "Pi Host (Extension)"
    participant Bridge as "MCP Bridge (mcp-bridge.ts)"
    participant Server as "MCP Server (server.bundle.mjs)"
    participant DB as "SessionDB (SQLite)"

    Pi->>Bridge: bootstrapMCPTools()
    Bridge->>Bridge: resolveJsRuntimeForBridge()
    Bridge->>Server: spawn(node, server.bundle.mjs)
    Server->>Bridge: tools/list
    Bridge->>Pi: pi.registerTool(ctx_execute, ...)
    
    Note over Pi, Server: Tool Execution
    Pi->>Bridge: tool_call (ctx_execute)
    Bridge->>Server: tools/call
    Server->>DB: Record Event
    Server-->>Pi: tool_result
    
    Note over Server: Idle Reaping (#854)
    Server->>Server: bridgeChildIdleTimeoutMs()
    Server-->>Bridge: SIGTERM (Idle)
```
Sources: [src/adapters/pi/mcp-bridge.ts:4-22](), [src/adapters/pi/mcp-bridge.ts:87-114](), [src/lifecycle.ts:141-150](), [src/lifecycle.ts:161-164]()

---

## Comparison of Platform Capabilities

The following table summarizes the hook support for TS Plugin and MCP-only adapters.

| Capability | OpenCode / KiloCode | OpenClaw | Pi / OMP / Zed |
| :--- | :--- | :--- | :--- |
| **Paradigm** | TS Plugin | TS Plugin | MCP Bridge |
| **PreToolUse** | Yes (Internal Hook) | Yes (Internal Hook) | No (Instructional) |
| **PostToolUse** | Yes (Internal Hook) | Yes (Internal Hook) | Yes (via Tool Wrapper) |
| **PreCompact** | Yes (Experimental) | Yes (Experimental) | No |
| **SessionStart** | Yes (via Transform) | Yes (on session_start) | Yes (on bootstrap) |
| **Runtime** | Bun (Internal) | Node/Bun | Node/Bun (Sidecar) |

Sources: [src/adapters/opencode/index.ts:94-102](), [src/adapters/pi/extension.ts:10-12](), [tests/plugins/openclaw.test.ts:43-51]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [hooks/stop.mjs](hooks/stop.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/db.ts](src/session/db.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/extract-transcript-usage-since.test.ts](tests/session/extract-transcript-usage-since.test.ts)
- [tests/session/session-db.test.ts](tests/session/session-db.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/worktree-suffix.test.ts](tests/worktree-suffix.test.ts)

</details>



Session Management enables session continuity across context window compactions by capturing structured events from tool calls and user messages, storing them in persistent SQLite, and reconstructing session state through priority-tiered snapshots and FTS5-indexed directives. This system ensures that when an AI agent's context window fills and messages are compacted, critical information survives: active files, pending tasks, project rules, errors, and decisions.

For information about the hook system that triggers session events, see [Hook System](#5). For details on event extraction patterns and categories, see [PostToolUse Hook and Event Extraction](#5.3).

---

## Dual-Database Architecture

Session Management uses two separate SQLite databases with different lifecycles and purposes. This architecture separates long-term project memory from high-performance ephemeral search.

### System Diagram: Database Interaction

```mermaid
graph TB
    subgraph "Persistent Storage: SessionDB"
        SESSIONDB["SessionDB class<br/>[src/session/db.ts]"]
        EVENTS["session_events table<br/>13 categories<br/>Priority 1-4"]
        RESUME["session_resume table<br/>XML snapshots ≤2KB"]
    end
    
    subgraph "Ephemeral Storage: ContentStore"
        CONTENTSTORE["ContentStore class<br/>[src/store.ts]"]
        CHUNKS["chunks table<br/>FTS5 Porter/Trigram"]
    end
    
    subgraph "Event Lifecycle"
        POST["PostToolUse Hook<br/>[hooks/posttooluse.mjs]"]
        EXTRACT["extractEvents()<br/>[hooks/session-extract.bundle.mjs]"]
        START["SessionStart Hook<br/>[hooks/sessionstart.mjs]"]
        DIRECTIVE["buildSessionDirective()<br/>[hooks/session-directive.mjs]"]
    end
    
    POST --> EXTRACT
    EXTRACT -->|"insertEvent"| EVENTS
    EVENTS -->|"buildResumeSnapshot"| RESUME
    
    EVENTS -->|"writeSessionEventsFile"| MD["session-events.md"]
    MD -->|"auto-index"| CHUNKS
    
    START --> DIRECTIVE
    DIRECTIVE -->|"Injects Summary"| AGENT["AI Agent Context"]
```
**Sources:** [src/session/db.ts:2-7](), [hooks/session-db.bundle.mjs:1-100](), [hooks/stop.mjs:26-43]()

### SessionDB (Persistent Storage)
`SessionDB` is the durable store for session events. It persists across process restarts and maintains the full history for session recovery. For implementation details, see [SessionDB (Persistent Storage)](#7.1).

*   **Schema:** Manages `session_events`, `session_meta`, and `session_resume` tables [hooks/session-db.bundle.mjs:1-5]().
*   **Storage:** Defaults to `~/.claude/context-mode/sessions/` but can be overridden via `CONTEXT_MODE_DIR` [src/session/db.ts:28-30]().
*   **Worktree Support:** Uses a case-insensitive canonical hash of the project directory and `git worktree` detection to ensure session continuity across different terminal environments or case-folding filesystems [tests/worktree-suffix.test.ts:8-60]().
*   **Concurrency:** Implements `SQLITE_BUSY` retry handling for multi-process environments [hooks/session-db.bundle.mjs:1-5]().

### ContentStore (Ephemeral Storage)
`ContentStore` provides the FTS5 search engine for session events. It is ephemeral—created on process start and deleted on exit.

*   **Auto-Indexing:** The `SessionStart` hook writes a `session-events.md` file which is automatically indexed into FTS5 on the first tool call.
*   **Search Strategy:** Uses a 3-layer fallback (Porter → Trigram → Fuzzy) to ensure relevant events are found even with typos.

---

## Event System

The Event System extracts structured data from tool calls and user messages, categorizing them into 13 predefined types and assigning priority levels (P1-P4). For details, see [Event System](#7.2).

### Event Extraction and Priority
Events are extracted in the `PostToolUse` and `Stop` hooks using the logic defined in `hooks/session-extract.bundle.mjs`.

| Priority | Category | Data Examples | Budget Allocation |
| :--- | :--- | :--- | :--- |
| **P1** | `goal`, `file`, `task`, `rule` | Session objectives, File paths, pending tasks, CLAUDE.md content | High |
| **P2** | `cwd`, `error`, `git`, `decision` | Working directory, tool errors, git branch, user preferences | Medium |
| **P3-P4** | `mcp`, `subagent`, `intent`, `skill` | MCP tool calls, agent status, intent mode, skill invocations | Low |

**Sources:** [hooks/session-snapshot.bundle.mjs:20-25](), [tests/session/session-goal.test.ts:54-57](), [hooks/stop.mjs:38-43]()

---

## Resume Snapshots

Resume snapshots are XML documents (≤2KB) that capture the most important session state for injection into the agent's context after a compaction event. For details, see [Resume Snapshots](#7.3).

*   **Algorithm:** `buildResumeSnapshot()` renders sections (files, tasks, rules, etc.) and trims them based on priority tiers to fit the token budget [hooks/session-snapshot.bundle.mjs:20-32]().
*   **State Reconstruction:** The `task_state` section reconstructs the pending task list by matching `TaskCreate` and `TaskUpdate` events and filtering out completed items [hooks/session-snapshot.bundle.mjs:11-13]().
*   **Goal Persistence:** The latest `/goal` directive is surfaced verbatim in a `<session_goal>` section, placed first so the resuming LLM reads it immediately [tests/session/session-goal.test.ts:91-108]().

**Sources:** [hooks/session-snapshot.bundle.mjs:1-32](), [tests/session/session-goal.test.ts:91-116]()

---

## Session Directive and FTS5 Integration

The Session Directive is a markdown summary providing the agent with actionable state and instructions to use `ctx_search`. For details, see [Session Directive and FTS5 Integration](#7.4).

### Search-Driven Continuity
Instead of loading thousands of event tokens into the context window, the system indexes the full event history into an FTS5 virtual table.

```mermaid
graph LR
    subgraph "Natural Language Space"
        QUERY["'What did I do with server.ts?'"]
    end

    subgraph "Code Entity Space"
        SEARCH["ctx_search(source: 'session-events')<br/>[src/store.ts]"]
        FTS["FTS5 Virtual Table<br/>[hooks/session-db.bundle.mjs]"]
        RESULT["Markdown Chunks<br/>[hooks/session-snapshot.bundle.mjs]"]
    end

    QUERY --> SEARCH
    SEARCH --> FTS
    FTS --> RESULT
    RESULT -->|"Ranked by BM25"| QUERY
```

**Sources:** [hooks/session-snapshot.bundle.mjs:1-6](), [hooks/session-db.bundle.mjs:1-10]()

---

## Analytics and Savings Tracking

Session Management also tracks the efficiency of the context protection system by recording bytes avoided through tool redirection.

*   **Bytes Accounting:** `insertEvent` persists `bytes_avoided` and `bytes_returned` when supplied by redirection hooks [tests/session/session-db.test.ts:58-75]().
*   **Efficiency Summary:** `getEventBytesSummary` aggregates these values per session to calculate total context savings [tests/session/session-db.test.ts:90-121]().
*   **Usage Cursor:** The `Stop` hook uses a `usage_cursor` (UUID-based high-water mark) to extract new token usage from the transcript without double-counting previous turns [hooks/stop.mjs:61-71](), [tests/session/extract-transcript-usage-since.test.ts:1-12]().

**Sources:** [tests/session/session-db.test.ts:58-129](), [hooks/stop.mjs:45-75](), [tests/session/extract-transcript-usage-since.test.ts:33-92]()

---

# Page: SessionDB (Persistent Storage)

# SessionDB (Persistent Storage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [hooks/stop.mjs](hooks/stop.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/db.ts](src/session/db.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/extract-transcript-usage-since.test.ts](tests/session/extract-transcript-usage-since.test.ts)
- [tests/session/session-db.test.ts](tests/session/session-db.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/worktree-suffix.test.ts](tests/worktree-suffix.test.ts)

</details>



## Purpose and Scope

`SessionDB` is the persistent SQLite database that stores session events, metadata, and resume snapshots. It enables session continuity by preserving event history across context window compactions and process restarts. This page covers the database schema, session identification via hashing, worktree suffix logic, event deduplication using `data_hash`, and the multi-writer architecture.

For event extraction logic that populates this database, see [Event System](). For how resume snapshots are built from stored events, see [Resume Snapshots]().

---

## Database Architecture

### Storage Resolution and Naming

`SessionDB` stores SQLite databases in platform-specific directories. The storage root is determined by the `CONTEXT_MODE_DIR` environment variable, falling back to platform defaults (e.g., `~/.claude/context-mode/sessions/`).

| Platform | Default Database Path |
|----------|--------------|
| Claude Code | `~/.claude/context-mode/sessions/` |
| Gemini CLI | `~/.gemini/context-mode/sessions/` |
| VS Code Copilot | `~/.vscode/context-mode/sessions/` |

The system uses a deterministic hash of the project directory to generate the database filename, ensuring that a project always maps to the same persistent store.

**Sources:** [src/session/db.ts:28-44](), [src/session/db.ts:173-185](), [hooks/session-db.bundle.mjs:1:1152-1175]()

### Session ID Hashing and Worktree Suffixes
To support multiple git worktrees within the same repository without session collisions, `SessionDB` appends a unique suffix to the database filename for secondary worktrees.

1. **Main Worktree**: Uses the project directory hash.
2. **Linked Worktrees**: `getWorktreeSuffix` executes `git worktree list --porcelain` to detect if the current path is a linked worktree. If so, it appends a stable 8-character hex suffix derived from the worktree path.
3. **Manual Override**: The `CONTEXT_MODE_SESSION_SUFFIX` environment variable can be used to manually isolate sessions.

**Sources:** [src/session/db.ts:1146-1180](), [tests/worktree-suffix.test.ts:24-64]()

### Database Schema

`SessionDB` (implemented as class `R` in the bundled hook or `SessionDB` in source) manages the following tables:

#### Code Entity to Database Schema Mapping
The following diagram associates the TypeScript class `SessionDB` and its prepared statements with the underlying SQLite tables.

```mermaid
classDiagram
    class SessionDB {
        +dbPath: string
        +insertEvent(sessionId, event, sourceHook, attribution, metrics)
        +getEvents(sessionId, filter)
        +getEventBytesSummary(sessionId)
        +ensureSession(sessionId, projectDir)
    }

    class "session_meta" {
        TEXT session_id PK
        TEXT project_dir
        TEXT started_at
        TEXT last_active_at
        TEXT usage_cursor
    }

    class "session_events" {
        INTEGER id PK
        TEXT session_id FK
        TEXT type
        TEXT category
        INTEGER priority
        TEXT data
        TEXT data_hash
        INTEGER bytes_avoided
        INTEGER bytes_returned
        TEXT created_at
    }

    class "session_resume" {
        TEXT session_id PK
        TEXT snapshot_xml
        INTEGER compact_count
        BOOLEAN consumed
        TEXT created_at
    }

    SessionDB -- "session_meta" : "Manages metadata & high-water cursor"
    SessionDB -- "session_events" : "Inserts/Queries history & byte savings"
    SessionDB -- "session_resume" : "Stores/Retrieves snapshots"
```
**Sources:** [src/session/db.ts:468-520](), [hooks/session-db.bundle.mjs:1:700-750](), [tests/session/session-db.test.ts:58-75]()

---

## Multi-Writer Architecture

The `SessionDB` architecture is multi-writer safe, allowing multiple agent instances to write to the same database file simultaneously.

### Concurrency Strategy
1. **WAL Mode**: Databases are initialized with `PRAGMA journal_mode = WAL` and `synchronous = NORMAL` to allow concurrent readers and writers.
2. **Busy Handling**: The system uses a `busy_timeout` (30s) and a `withRetry` helper (in `hooks/session-db.bundle.mjs` as `_e`) to handle `SQLITE_BUSY` errors during write contention.
3. **Retries**: The `withRetry` function performs up to 3 retries with exponential backoff (100ms, 500ms, 2000ms).

```mermaid
sequenceDiagram
    participant AgentA as "Agent Process A"
    participant SQLite as "sessions/<hash>.db"
    participant AgentB as "Agent Process B"
    
    Note over SQLite: WAL Mode + busy_timeout=30s
    AgentA->>SQLite: insertEvent() (Write Lock)
    AgentB->>SQLite: insertEvent()
    Note right of AgentB: SQLite returns SQLITE_BUSY
    AgentB->>AgentB: withRetry() sleep 100ms
    AgentA->>SQLite: COMMIT
    AgentB->>SQLite: Retry: insertEvent()
    AgentB->>SQLite: COMMIT
```

**Sources:** [hooks/session-db.bundle.mjs:1:400-450](), [hooks/session-db.bundle.mjs:1:500-530](), [src/session/db.ts:600-615]()

---

## Event Storage and Lifecycle

### Event Deduplication (data_hash)
To prevent the context window from being flooded with redundant information (e.g., reading the same file multiple times), `SessionDB` uses a `data_hash`. 
*   A SHA-256 hash of the event data is generated before insertion.
*   If an event with the same `session_id` and `data_hash` exists within the last 50 events, the new insertion is skipped to save context space.

**Sources:** [src/session/db.ts:650-675](), [hooks/session-db.bundle.mjs:1:800-820]()

### Bytes Accounting
`SessionDB` tracks the efficiency of the plugin via two columns in `session_events`:
*   `bytes_avoided`: Total bytes that were filtered or redirected (e.g., from a sandboxed `curl` call).
*   `bytes_returned`: The actual bytes sent back to the LLM.
The `getEventBytesSummary(sessionId)` method aggregates these values to report total context savings.

**Sources:** [tests/session/session-db.test.ts:58-75](), [src/session/db.ts:740-760]()

### Usage Cursors
For platforms like Claude Code, the `Stop` hook captures transcript costs. To avoid double-counting, `session_meta` stores a `usage_cursor` (the UUID of the last processed assistant turn). The `extractTranscriptUsageSince` function uses this cursor to only emit new spend since the last hook execution.

**Sources:** [hooks/stop.mjs:63-70](), [tests/session/extract-transcript-usage-since.test.ts:33-50]()

---

## Maintenance and Cleanup

### SQLite Adapter Selection
The system dynamically selects the best SQLite driver for the environment via the `Ee()` (getDatabaseProvider) function:
1. **Bun**: Uses `bun:sqlite`.
2. **Node >= 22.5**: Uses the built-in `node:sqlite` (DatabaseSync).
3. **Fallback**: Uses `better-sqlite3`.

**Sources:** [hooks/session-db.bundle.mjs:1:200-350]()

### Corruption Handling
If a database file is corrupted (detected via `SQLITE_CORRUPT` or `SQLITE_NOTADB`), the `R` class constructor renames the corrupted file to `.corrupt-<timestamp>` and initializes a fresh database to ensure the agent can continue operating.

**Sources:** [hooks/session-db.bundle.mjs:1:550-600](), [hooks/session-db.bundle.mjs:1:680-700]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [hooks/platform-bridge.mjs](hooks/platform-bridge.mjs)
- [hooks/session-directive.mjs](hooks/session-directive.mjs)
- [hooks/session-loaders.mjs](hooks/session-loaders.mjs)
- [src/session/extract.ts](src/session/extract.ts)
- [src/session/model-prices.json](src/session/model-prices.json)
- [src/session/pricing.ts](src/session/pricing.ts)
- [src/session/snapshot.ts](src/session/snapshot.ts)
- [tests/hooks/platform-bridge-wire.test.ts](tests/hooks/platform-bridge-wire.test.ts)
- [tests/integration/commit-message-symmetry.test.ts](tests/integration/commit-message-symmetry.test.ts)
- [tests/integration/seed-parity-coverage.test.ts](tests/integration/seed-parity-coverage.test.ts)
- [tests/session/extract-agent-usage.test.ts](tests/session/extract-agent-usage.test.ts)
- [tests/session/extract-bytes-retrieved.test.ts](tests/session/extract-bytes-retrieved.test.ts)
- [tests/session/extract-git-commit.test.ts](tests/session/extract-git-commit.test.ts)
- [tests/session/extract-multilang.test.ts](tests/session/extract-multilang.test.ts)
- [tests/session/pricing.test.ts](tests/session/pricing.test.ts)
- [tests/session/resume-leg-boundary.test.ts](tests/session/resume-leg-boundary.test.ts)
- [tests/session/session-extract.test.ts](tests/session/session-extract.test.ts)
- [tests/session/session-pipeline.test.ts](tests/session/session-pipeline.test.ts)
- [tests/session/session-snapshot.test.ts](tests/session/session-snapshot.test.ts)

</details>



The event system extracts structured metadata from tool calls and user messages during a session. These events are stored in `SessionDB` and used to reconstruct session context after a context compaction event. The system tracks 13 event categories across 4 priority tiers (P1-P4), with higher-priority events (P1) receiving the most budget allocation in resume snapshots.

For persistent storage of these events, see [7.1 SessionDB (Persistent Storage)](). For how events are used to build resume snapshots, see [7.3 Resume Snapshots](). For how events are indexed for search, see [7.4 Session Directive and FTS5 Integration]().

---

## Event Structure

All session events conform to the `SessionEvent` interface defined in the extraction engine:

```typescript
export interface SessionEvent {
  type: string;           // e.g. "file_read", "task_create", "git"
  category: string;       // e.g. "file", "task", "git", "error"
  data: string;           // Extracted payload (full data, no truncation in extraction)
  priority: number;       // 1=critical … 5=low (standardized to P1-P4 in snapshot)
  bytes_avoided?: number; // Bytes context-mode prevented from entering model context
  bytes_retrieved?: number; // Bytes paid to access kept-out content (retrieval cost)
  model_id?: string;      // Optional structured cost/usage fields
  cost_usd?: number;      // Calculated USD cost based on token counts
}
```

**Sources:** [src/session/extract.ts:15-62]()

The `type` field distinguishes specific operations (e.g., `file_read` vs `file_write`), while `category` groups related types for snapshot rendering. While the extraction layer preserves full data [src/session/extract.ts:22-23](), the storage layer and snapshot builder apply truncation to prevent unbounded growth [src/session/snapshot.ts:48-50]().

---

## Event Categories and Priority Tiers

The system tracks 13 event categories. Priority assignment is baked into the extraction logic [src/session/extract.ts:176-500]().

| Category | Priority | Source | Description |
|----------|----------|--------|-------------|
| **file** | P1 | Tool calls | File operations (Read, Edit, Write, apply_patch) |
| **rule** | P1 | Tool calls | `CLAUDE.md` reads, `.claude/` config, instruction files |
| **task** | P1 | Tool calls | `TodoWrite`, `TaskCreate`, `TaskUpdate` |
| **plan** | P1-P2 | Tool calls | Plan mode lifecycle (approved=P1, rejected=P2) |
| **cwd** | P2 | Bash `cd` | Working directory changes |
| **error** | P2 | Tool calls | Failed commands (exit codes, error keywords, or `isError` flag) |
| **decision** | P2 | Tools/User | `AskUserQuestion` responses or user message corrections |
| **env** | P2 | Bash | Environment setup (venv, export, nvm, npm install) |
| **git** | P2 | Bash | Git operations (commit, push, branch, merge, etc.) |
| **subagent** | P2-P3 | Tool calls | Agent tool invocations (completed=P2, launched=P3) |
| **skill** | P3 | Tool calls | Skill tool invocations |
| **role** | P3 | User messages | User persona directives ("act as...", "you are...") |
| **mcp** | P3 | Tool calls | External MCP tool usage (prefixed with `mcp__`) |
| **intent** | P4 | User messages | Session mode classification (investigate, implement, etc.) |

**Sources:** [src/session/extract.ts:176-597](), [src/session/snapshot.ts:21-27]()

---

## Extraction Logic

The extraction engine operates in two modes: tool-based extraction (`extractEvents`) and user message extraction (`extractUserEvents`).

### Tool-Based Extraction Pipeline

```mermaid
graph TB
    subgraph "Input: HookInput"
        Input["tool_name<br/>tool_input<br/>tool_response"]
    end
    
    subgraph "Extraction Engine: extractEvents()"
        FileExt["extractFileAndRule()"]
        BashExt["Bash Parsers<br/>(CWD, Git, Env, Error)"]
        TaskExt["extractTask() / extractPlan()"]
        UsageExt["extractAgentUsage()"]
        OtherExt["extractSkill() / extractSubagent()<br/>extractMcp() / extractDecision()"]
    end
    
    Input --> FileExt
    Input --> BashExt
    Input --> TaskExt
    Input --> UsageExt
    Input --> OtherExt
    
    subgraph "Output: SessionEvent[]"
        E1["file_read (P1)"]
        E2["rule_content (P1)"]
        E3["cwd (P2)"]
        E4["git (P2)"]
        E5["agent_usage (P2)"]
    end
    
    FileExt --> E1
    FileExt --> E2
    BashExt --> E3
    BashExt --> E4
    UsageExt --> E5
```

**Sources:** [src/session/extract.ts:599-647](), [src/session/extract.ts:176-254]()

### Extraction Logic Details

#### 1. File and Rule Extraction
Operations like `Read`, `Edit`, and `Write` produce `file` events. If the `file_path` matches specific rule patterns (e.g., `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`), the system emits a `rule` event (Priority 1) in addition to the file event [src/session/extract.ts:180-210]().

#### 2. Bash Command Parsing
The `Bash` tool input is parsed via regex to extract:
*   **CWD:** Matches `cd` commands, including single/double quoted paths [src/session/extract.ts:373-388]().
*   **Git:** Identifies 18 distinct git operations (commit, push, branch, etc.) [src/session/extract.ts:420-454]().
*   **Env:** Detects 17 patterns like `export`, `nvm use`, `npm install`, and Python venv activation [src/session/extract.ts:558-595]().
*   **Errors:** Scans `tool_response` for `exit code [1-9]`, `FAIL`, or `Error:` keywords, while ignoring internal `context-mode:` guidance messages [src/session/extract.ts:97-122]().

#### 3. Agent Usage and Retrieval Cost
*   **Agent Usage:** When the `Task` tool returns a JSON `AgentOutput`, the system extracts token counts (`input_tokens`, `output_tokens`, `cache_read_tokens`) and assigns `usage_scope: "task_cumulative"` [src/session/extract.ts:1143-1183]().
*   **Retrieval Cost:** For `ctx_search` and `ctx_fetch_and_index`, the system calculates `bytes_retrieved` based on the `tool_response` byte length [tests/session/extract-bytes-retrieved.test.ts:27-48]().

---

## Multilingual Intent Classifier

The `extractUserEvents` function uses a Unicode-aware structural classifier to determine session intent without relying on language-specific keyword lists.

### Intent Classification (P4)
*   **investigate:** Triggered by Unicode question mark family (`?`, `¿`, `？`, `؟`) [tests/session/extract-multilang.test.ts:59-88]().
*   **implement:** Short imperative commands across scripts (e.g., "add", "fix", "登录页面を作って") [tests/session/extract-multilang.test.ts:94-121]().
*   **discuss:** Long discursive text (>80 chars) without a question mark [tests/session/extract-multilang.test.ts:111-116]().

### Structural Role and Decision Extraction
*   **Role (P3):** Detects second-person persona statements across scripts (e.g., "You are...", "Tu es...", "Sen...mühendisisin") [tests/session/extract-multilang.test.ts:157-183]().
*   **Decision (P2):** Detects universal negation+alternative patterns (e.g., "don't use X, use Y", "不要用 X，用 Y") [tests/session/extract-multilang.test.ts:127-151]().

---

## Data Flow to SessionDB

The `attributeAndInsertEvents` function in `session-loaders.mjs` coordinates the flow from extraction to persistent storage and optional platform forwarding.

```mermaid
sequenceDiagram
    participant P as Platform Adapter
    participant L as session-loaders.mjs
    participant E as extract.ts
    participant DB as SessionDB (SQLite)
    participant B as platform-bridge.mjs

    P->>L: attributeAndInsertEvents(events, input)
    L->>E: extractEvents / extractUserEvents
    E-->>L: SessionEvent[]
    L->>DB: bulkInsertEvents(sessionId, events)
    opt Forwarding Enabled
        L->>B: maybeForward(enrichedEvent)
        B-->>External: POST /events (API Key: ctxm_*)
    end
```

**Sources:** [hooks/session-loaders.mjs:70-110](), [hooks/platform-bridge.mjs:105-112]()

### Project Identity Resolution
Before insertion, events are attributed to a project using `resolveProjectIdentity`. This logic is worktree-invariant, collapsing multiple git worktrees into a single identity based on `remote.origin.url` or the closest `package.json` [hooks/platform-bridge.mjs:128-158]().

**Sources:** [hooks/platform-bridge.mjs:136-158](), [hooks/session-loaders.mjs:75-80]()

---

# Page: Resume Snapshots

# Resume Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-directive.mjs](hooks/session-directive.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/session/snapshot.ts](src/session/snapshot.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/session/resume-leg-boundary.test.ts](tests/session/resume-leg-boundary.test.ts)
- [tests/session/session-extract.test.ts](tests/session/session-extract.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/session/session-pipeline.test.ts](tests/session/session-pipeline.test.ts)
- [tests/session/session-snapshot.test.ts](tests/session/session-snapshot.test.ts)

</details>



Resume snapshots are XML-formatted session state summaries generated when the context window compacts. They preserve critical working state (files, tasks, rules, errors) in a priority-tiered structure. Unlike the FTS5-indexed session directive, snapshots are designed for direct injection into the LLM's context to restore session awareness immediately after a compaction event.

**Scope:** This page covers the snapshot building algorithm, section rendering (files, tasks, rules, etc.), and the reference-based search integration that allows the LLM to retrieve full details from the indexed knowledge base.

---

## Snapshot Generation Flow

Resume snapshots are generated by the `buildResumeSnapshot` function. This function takes a flat list of `StoredEvent` objects from the `SessionDB` and transforms them into a structured XML summary.

**Snapshot Generation Pipeline**

```mermaid
graph TB
    subgraph "Data Input"
        EVENTS["StoredEvent[]<br/>(from SessionDB)"]
    end
    
    subgraph "Snapshot Builder (src/session/snapshot.ts)"
        GROUP["Categorize Events<br/>(file, task, rule, error, etc.)"]
        RENDER["Render Sections<br/>(buildFilesSection, buildErrorsSection, etc.)"]
        SEARCH["Generate Tool Calls<br/>(toolCall + buildQueries)"]
    end
    
    subgraph "Output"
        XML["&lt;session_resume&gt;<br/>XML String"]
    end
    
    EVENTS --> GROUP
    GROUP --> RENDER
    RENDER --> SEARCH
    SEARCH --> XML
```

Sources: [src/session/snapshot.ts:1-14](), [src/session/snapshot.ts:283-331]()

---

## XML Structure and Reference Pattern

The snapshot uses a "Reference-Based" pattern. Instead of including full file contents or long error logs which would bloat the context, it provides a summary and a runnable search tool call (e.g., `ctx_search`) containing specific keywords to retrieve the full data if needed.

**XML Document Structure**

```mermaid
graph TB
    ROOT["&lt;session_resume&gt;<br/>(Root Container)"]
    
    subgraph "Core Sections"
        FILES["&lt;files&gt;<br/>Last 10 files + op counts"]
        TASKS["&lt;task_state&gt;<br/>Pending tasks only"]
        RULES["&lt;rules&gt;<br/>Rule paths/content"]
    end
    
    subgraph "Context Sections"
        ERRORS["&lt;errors&gt;<br/>Recent failures"]
        DECISIONS["&lt;decisions&gt;<br/>User preferences"]
        ENV["&lt;environment&gt;<br/>CWD + Git status"]
    end
    
    subgraph "Reference Pattern"
        QUERY["buildQueries()<br/>Extract keywords"]
        CALL["toolCall()<br/>Generate ctx_search snippet"]
    end
    
    ROOT --> FILES & TASKS & RULES & ERRORS & DECISIONS & ENV
    FILES & TASKS & RULES & ERRORS & DECISIONS --> QUERY
    QUERY --> CALL
```

Sources: [src/session/snapshot.ts:283-331](), [src/session/snapshot.ts:56-60]()

### Root Attributes
The `<session_resume>` tag includes metadata for session continuity:
- `events`: Total count of events processed.
- `compact_count`: Number of times the session has been compacted.
- `generated_at`: ISO timestamp of snapshot creation.

Sources: [src/session/snapshot.ts:322-322](), [hooks/session-snapshot.bundle.mjs:20-32]()

---

## Section Renderers

Each section is rendered by a specific logic block that prioritizes recent and relevant information.

### Active Files (`buildFilesSection`)
Tracks file interactions and deduplicates them by path. It maintains a count of specific operations (`read`, `write`, `edit`).
- **Limit:** Only the last 10 unique files are displayed in the summary [src/session/snapshot.ts:37-37]().
- **Data Flow:** `StoredEvent.data` (path) → `fileMap` → `summaryLines` [src/session/snapshot.ts:64-112]().

### Task State (`renderTaskState`)
Reconstructs the task list by matching `TaskCreate` events (subjects) with `TaskUpdate` events (status).
- **Filtering:** Tasks with status `completed`, `deleted`, or `failed` are filtered out [src/session/snapshot.ts:241-241]().
- **Logic:** Matches events chronologically (first create matches lowest ID update) [src/session/snapshot.ts:233-245]().

### Search Integration (`toolCall`)
Every major section (Files, Errors, Decisions, Rules) includes a generated search directive.
- **Function:** `toolCall(toolName, queries)` [src/session/snapshot.ts:56-60]().
- **Keyword Extraction:** `buildQueries` extracts the first ~80 characters of items to use as BM25 search terms [src/session/snapshot.ts:43-51]().

Sources: [src/session/snapshot.ts:104-108](), [src/session/snapshot.ts:125-129](), [src/session/snapshot.ts:151-155]()

---

## Event Categories and Priority

Events are categorized during the snapshot build process to populate specific XML tags.

| Category | Event Types | Section Tag | Priority |
| :--- | :--- | :--- | :--- |
| **file** | `file_read`, `file_write`, `file_edit` | `<files>` | 1 (Critical) |
| **task** | `task`, `task_create`, `task_update` | `<task_state>` | 1 (Critical) |
| **rule** | `rule`, `rule_content` | `<rules>` | 1 (Critical) |
| **error** | `error_tool` | `<errors>` | 2 (High) |
| **decision** | `decision` | `<decisions>` | 2 (High) |
| **env** | `env`, `cwd` | `<environment>` | 2 (High) |
| **intent** | `intent` | `<intent>` | 3 (Normal) |

Sources: [src/session/snapshot.ts:291-306](), [hooks/session-snapshot.bundle.mjs:20-25]()

---

## Budgeting and Trimming

While the snapshot builder is designed to be compact, it handles truncation and deduplication to stay within context window limits.

1.  **Deduplication:** Rules and Decisions are passed through a `Set` to ensure unique entries [src/session/snapshot.ts:138-145]().
2.  **Message Truncation:** Recent user messages included in the snapshot are limited to the last 3 messages (`tt = 3`), with each message truncated to 400 characters (`nt = 400`) [hooks/session-snapshot.bundle.mjs:19-19]().
3.  **Concise Rendering:** File paths are shortened to just the filename for the summary display [src/session/snapshot.ts:98-100]().
4.  **Data Reference Capping:** In the session directive (complementary to snapshots), large tool outputs are referenced rather than inlined if they exceed 150 characters [hooks/session-directive.mjs:35-36]().

Sources: [src/session/snapshot.ts:273-281](), [hooks/session-snapshot.bundle.mjs:19-20](), [hooks/session-directive.mjs:30-51]()

---

## Technical Implementation (Bundle vs Source)

The snapshot building logic is shared between the TypeScript source and the high-performance JavaScript bundles used in hooks.

| Feature | TypeScript Source | JS Bundle |
| :--- | :--- | :--- |
| **Main Entry** | `buildResumeSnapshot` [src/session/snapshot.ts:283]() | `it` [hooks/session-snapshot.bundle.mjs:20]() |
| **Task Rendering** | `renderTaskState` [src/session/snapshot.ts:221]() | `H` [hooks/session-snapshot.bundle.mjs:11]() |
| **XML Escaping** | `escapeXML` [src/truncate.ts:14]() | `a` [hooks/session-snapshot.bundle.mjs:1]() |

Sources: [src/session/snapshot.ts:1-16](), [hooks/session-snapshot.bundle.mjs:1-32]()

---

## Testing and Validation

The snapshot system is validated through extensive unit tests that simulate compaction scenarios.

- **Deduplication Tests:** Ensures that repeating file edits or rules do not result in redundant XML entries [tests/session/session-snapshot.test.ts:53-70]().
- **Task State Tests:** Verifies that completed tasks are correctly removed from the resume state [tests/session/session-snapshot.test.ts:116-125]().
- **Empty State:** Validates that the builder returns a valid (though empty) root tag when no events exist [tests/session/session-snapshot.test.ts:24-30]().
- **Leg Boundary Logic:** Validates that volatile events (like subagents) from prior legs are not re-injected as "current" [tests/session/resume-leg-boundary.test.ts:41-59]().

Sources: [tests/session/session-snapshot.test.ts:1-151](), [tests/session/resume-leg-boundary.test.ts:1-79]()

---

# Page: Session Directive and FTS5 Integration

# Session Directive and FTS5 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adr/0004-stats-strict-compression-formula.md](docs/adr/0004-stats-strict-compression-formula.md)
- [src/db-base.ts](src/db-base.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/session/analytics.ts](src/session/analytics.ts)
- [src/session/event-emit.ts](src/session/event-emit.ts)
- [src/session/project-attribution.ts](src/session/project-attribution.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [tests/analytics/format-report.test.ts](tests/analytics/format-report.test.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/integration/cross-project-attribution.test.ts](tests/integration/cross-project-attribution.test.ts)
- [tests/session/detect-locale-esm.test.ts](tests/session/detect-locale-esm.test.ts)
- [tests/session/event-emit.test.ts](tests/session/event-emit.test.ts)
- [tests/session/real-bytes-stats.test.ts](tests/session/real-bytes-stats.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This page documents how session events are made searchable through FTS5 rather than being dumped directly into context. The `SessionStart` hook writes events to a markdown file, which is auto-indexed into the ephemeral `ContentStore`, then deleted. The agent receives a ~275 token directive with search vocabulary instead of thousands of tokens of event data.

For event capture and storage, see [7.2 Event System](). For snapshot building during compaction, see [7.3 Resume Snapshots](). For the persistent database schema, see [7.1 SessionDB]().

---

## Architecture Overview

The session directive system bridges persistent event storage (`SessionDB`) with ephemeral search storage (FTS5) through a temporary markdown file that exists for milliseconds during initialization.

### Session Directive Flow

```mermaid
sequenceDiagram
    participant Hook as "SessionStart Hook"
    participant FS as "File System"
    participant DB as "SessionDB<br/>(persistent)"
    participant Store as "ContentStore<br/>(ephemeral FTS5)"
    participant Agent as "AI Agent"
    
    Note over Hook,Agent: Session Initialization (compact/resume)
    
    Hook->>DB: "getSessionEvents(sessionId)"
    DB-->>Hook: "events[] (all categories)"
    
    Hook->>Hook: "writeSessionEventsFile(events)"
    Note over Hook: "Group by category<br/>Format as markdown<br/>~/.claude/tmp/session-events.md"
    
    Hook->>FS: "writeFileSync(path, markdown)"
    
    Hook->>Hook: "buildSessionDirective(source, eventMeta)"
    Note over Hook: "Build ~275 token guide<br/>with search vocabulary"
    
    Hook-->>Agent: "additionalContext: directive"
    
    Note over Agent,Store: First MCP Tool Call
    
    Agent->>Store: "MCP server calls getStore()"
    Store->>FS: "readdirSync(tmpDir)"
    FS-->>Store: "['session-events.md']"
    
    Store->>FS: "readFileSync('session-events.md')"
    FS-->>Store: "markdown content"
    
    Store->>Store: "index(content, 'session-events')<br/>Chunk by headings<br/>Insert into FTS5"
    
    Store->>FS: "unlinkSync('session-events.md')"
    Note over Store,FS: "File deleted after indexing"
    
    Agent->>Store: "ctx_search('error database', source='session-events')"
    Store-->>Agent: "Ranked results with BM25"
```

**Sources:** [src/session/analytics.ts:88-125](), [src/store.ts:160-182]()

---

## Markdown File Format

Session events are serialized to markdown with category-based headings for optimal FTS5 chunking. Each heading becomes a separate searchable chunk.

### File Structure

```markdown
# Session Events

## Files Modified
- src/api/users.ts (created)
- src/api/auth.ts (modified)

## Tasks Created
- Fix authentication middleware
- Add user validation tests

## Rules Captured
- CLAUDE.md: Use TypeScript strict mode
- Project rules: No console.log in production

## Errors Encountered
```shell
TypeError: Cannot read property 'id' of undefined
  at UserService.getUser (src/services/user.ts:42)
```

## Decisions Made
- Switched from JWT to session cookies
- Using bcrypt for password hashing
```

**Key characteristics:**
- H2 headings (`##`) create chunk boundaries [src/store.ts:752-869]().
- Code blocks preserved intact (never split mid-block) [src/store.ts:24-28]().
- Lists for atomic events (files, tasks, rules).
- Code fences for stack traces and error output.
- Chronological within each category.

**Sources:** [src/store.ts:752-869](), [src/session/analytics.ts:207-230]()

---

## Auto-Indexing Mechanism

The markdown file is auto-indexed by `ContentStore.getStore()` and immediately deleted, making it invisible to the filesystem after initialization.

### Store Initialization with Auto-Index

```mermaid
graph TB
    subgraph "getStore() Entry Point"
        CALL["getStore() invoked<br/>(first MCP tool call)"]
    end
    
    subgraph "Discovery Phase"
        SCAN["readdirSync(tmpDir)<br/>Find *.md files"]
        MATCH["Match: session-events.md"]
        READ["readFileSync(path)"]
    end
    
    subgraph "Indexing Phase"
        CHUNK["#chunkMarkdown(content)<br/>Split by H2 headings"]
        INSERT["#insertChunks()<br/>Insert into FTS5"]
        PORTER["chunks table<br/>(Porter tokenizer)"]
        TRIGRAM["chunks_trigram table<br/>(Trigram tokenizer)"]
        VOCAB["vocabulary table<br/>(Levenshtein)"]
    end
    
    subgraph "Cleanup Phase"
        DELETE["unlinkSync(path)<br/>Remove markdown file"]
    end
    
    CALL-->SCAN
    SCAN-->MATCH
    MATCH-->READ
    READ-->CHUNK
    CHUNK-->INSERT
    INSERT-->PORTER
    INSERT-->TRIGRAM
    INSERT-->VOCAB
    VOCAB-->DELETE
    
    DELETE-.->INVISIBLE["File no longer exists<br/>Events only in FTS5"]
```

**Critical implementation details:**

1. **Ephemeral by design**: File exists for <100ms between write and delete [src/store.ts:160-182]().
2. **Source label**: All chunks labeled `"session-events"` for filtering [src/store.ts:32-40]().
3. **Atomic transaction**: Deduplication prevents stale events from accumulating [src/store.ts:75-86]().
4. **WAL mode**: Write-Ahead Logging for crash safety during indexing [src/db-base.ts:12-20]().

**Sources:** [src/store.ts:160-182](), [src/store.ts:344-360](), [src/db-base.ts:12-20]()

---

## Directive Structure

The directive is a markdown guide injected as `additionalContext` that teaches the agent how to retrieve session knowledge without loading it into context.

### Directive Template

```markdown
## Session Knowledge Available

Your previous session events have been indexed for search. Instead of loading 
thousands of tokens of history into this conversation, search when needed:

**Search vocabulary for this session:**
authentication, middleware, database, validation, user-service, jwt-token, 
bcrypt-hash, session-cookie, typescript-strict, error-handling, api-routes, 
test-coverage, ...

**How to retrieve:**
```typescript
ctx_search("authentication middleware error", { source: "session-events" })
```

**Categories indexed:**
- Files: Modified/created files with timestamps
- Tasks: Active work items and completion status  
- Rules: Captured CLAUDE.md and project guidelines
- Errors: Stack traces and build failures
- Decisions: Architecture choices and rationale
- Tests: Test results and coverage changes
- Commands: Shell commands executed
- Dependencies: npm/pip/cargo package changes
- Environment: Config and API keys used
- Network: Requests made and responses
- Database: Schema changes and queries
- Context: Important code snippets
- Metadata: Session timing and platform info

**Event count:** 47 events across 13 categories
**Time range:** 2024-01-15 14:23 - 16:45 (2h 22m)
```

### Token Budget

| Component | Typical Size | Purpose |
|-----------|--------------|---------|
| Instructions | ~120 tokens | How to search session events |
| Vocabulary | ~80 tokens | Distinctive terms (40 words × 2 tokens avg) |
| Category list | ~50 tokens | What types of events are indexed |
| Metadata | ~25 tokens | Event count, time range, platform |
| **Total** | **~275 tokens** | **vs 5000+ for raw events** |

**Sources:** [src/session/analytics.ts:159-206](), [src/store.ts:153-171]()

---

## FTS5 Integration

Session events leverage `ContentStore`'s multi-layer search architecture with source filtering.

### Search Layers for Session Events

```mermaid
graph TB
    subgraph "Agent Query"
        Q["ctx_search('database connection error',<br/>{source: 'session-events'})"]
    end
    
    subgraph "Layer 1: Porter Stemming"
        P1A["Porter AND:<br/>'database' + 'connection' + 'error'"]
        P1B["Porter OR:<br/>'database' OR 'connection' OR 'error'"]
    end
    
    subgraph "Layer 2: Trigram Substring"
        T2A["Trigram AND:<br/>Exact substring matches"]
        T2B["Trigram OR:<br/>Partial substring matches"]
    end
    
    subgraph "Layer 3: Fuzzy Correction"
        F3["Levenshtein distance:<br/>'conection' → 'connection'<br/>Retry layers 1-2"]
    end
    
    subgraph "Source Filtering"
        FILTER["WHERE chunks.session_id = ?"]
    end
    
    subgraph "Results"
        R["BM25 ranked chunks:<br/>title, content, rank, matchLayer"]
    end
    
    Q-->P1A
    P1A-->|"No results"|P1B
    P1B-->|"No results"|T2A
    T2A-->|"No results"|T2B
    T2B-->|"No results"|F3
    F3-->P1A
    
    P1A & P1B & T2A & T2B-->FILTER
    FILTER-->R
```

**Search characteristics:**

- **Source isolation**: `session_id` attribution allows scoping results to the current conversation [src/store.ts:32-42](), [src/types.ts:98-102]().
- **Progressive fallback**: 8-attempt strategy from precise to fuzzy matching [tests/core/search.test.ts:42-88]().
- **Match layer transparency**: Results tagged with `rrf` or `rrf-fuzzy` [src/types.ts:93-94](), [tests/core/search.test.ts:43-55]().
- **BM25 ranking**: TF-IDF with document length normalization [src/store.ts:3-9]().
- **Smart snippets**: Extraction windows around FTS5 `highlight()` markers [tests/core/search.test.ts:11-12]().

**Sources:** [src/store.ts:109-146](), [tests/core/search.test.ts:42-150]()

---

## Distinctive Terms Extraction

The directive includes vocabulary extracted from session events using TF-IDF scoring to help agents formulate effective queries.

### Vocabulary Scoring Algorithm

```mermaid
graph LR
    subgraph "Input"
        CHUNKS["All session event chunks<br/>(grouped by category)"]
    end
    
    subgraph "Document Frequency"
        DF["Count words per chunk<br/>docFreq Map<br/>Filter: ≥3 chars, not stopwords"]
    end
    
    subgraph "Frequency Filtering"
        MIN["minAppearances ≥ 2<br/>(not unique to one chunk)"]
        MAX["maxAppearances ≤ 40% of chunks<br/>(not too common)"]
    end
    
    subgraph "Scoring"
        IDF["IDF = log(totalChunks / docFreq)"]
        LEN["Length bonus = min(len/20, 0.5)"]
        ID["Identifier bonus:<br/>underscore: +1.5<br/>camelCase/long: +0.8"]
        SCORE["score = IDF + len + id"]
    end
    
    subgraph "Output"
        TOP["Top 40 terms by score<br/>(distinctive + searchable)"]
    end
    
    CHUNKS-->DF
    DF-->MIN
    MIN-->MAX
    MAX-->IDF
    IDF-->LEN
    LEN-->ID
    ID-->SCORE
    SCORE-->TOP
```

**Example vocabulary:**

```typescript
// High-scoring terms (distinctive identifiers)
["authentication_middleware", "user_service_get_user", 
 "database_connection_pool", "bcrypt_hash_rounds",
 "typescript_strict_mode", "session_cookie_options"]

// Medium-scoring (domain terms)
["validation", "authorization", "middleware", "endpoint"]

// Excluded (too common or stopwords)
// ["the", "and", "function", "const", "return", "async"]
```

**Sources:** [src/store.ts:51-65](), [src/store.ts:90-111]()

---

## Performance Characteristics

The session directive system achieves significant context savings by trading upfront indexing cost for on-demand retrieval.

### Context Window Impact

| Scenario | Without Directive | With Directive | Savings |
|----------|-------------------|----------------|---------|
| **30 events, resume** | ~5000 tokens (all events) | ~275 tokens (directive) | **94.5%** |
| **100 events, compact** | ~15000 tokens (all events) | ~275 tokens (directive) | **98.2%** |
| **Multi-session history** | ~40000 tokens (cumulative) | ~275 tokens (always) | **99.3%** |

### Indexing Performance

```mermaid
graph LR
    subgraph "Indexing Cost (One-Time)"
        WRITE["Write markdown: ~2ms"]
        READ["Read + chunk: ~5ms"]
        INSERT["FTS5 insert: ~15ms"]
        DELETE["Delete file: ~1ms"]
        TOTAL["Total: ~23ms"]
    end
    
    subgraph "Search Cost (Per Query)"
        QUERY["Porter AND: ~3ms"]
        FALLBACK["+ Trigram OR: ~5ms"]
        SNIPPET["+ Snippet extract: ~2ms"]
        QTOTAL["Total: ~10ms worst-case"]
    end
    
    WRITE-->READ-->INSERT-->DELETE-->TOTAL
    QUERY-->FALLBACK-->SNIPPET-->QTOTAL
```

**Key performance metrics:**

- **Startup latency**: +23ms for auto-indexing (invisible to user).
- **Search latency**: ~3-10ms per query (fast enough for interactive use) [vitest.config.ts:8-14]().
- **Memory footprint**: ~2-5 MB for FTS5 index (ephemeral, dies with process).
- **Disk footprint**: 0 bytes after initialization (file deleted) [src/store.ts:160-182]().

**Sources:** [src/store.ts:344-360](), [vitest.config.ts:8-14]()

---

## Integration with Resume Snapshots

The session directive complements resume snapshots by providing searchable detail for entries marked "see search".

### Two-Tier Session Continuity

| Mechanism | Content | Token Budget | Use Case |
|-----------|---------|--------------|----------|
| **Resume Snapshot** (PreCompact) | Priority-tiered summary in XML | ≤2048 tokens | High-priority facts that must persist |
| **Session Directive** (SessionStart) | Searchable index + vocabulary | ~275 tokens | On-demand retrieval of detail |

### Snapshot + Directive Interaction

```mermaid
sequenceDiagram
    participant Agent
    participant Compact as "PreCompact Hook"
    participant Start as "SessionStart Hook"
    participant DB as "SessionDB"
    participant FTS5 as "ContentStore"
    
    Note over Agent: Context window fills (30K tokens)
    
    Agent->>Compact: "Before compaction event"
    Compact->>DB: "getSessionEvents()"
    Compact->>Compact: "buildResumeSnapshot()<br/>P1: 50% budget (files, tasks)<br/>P2: 35% budget (errors)<br/>P3-P4: 15% budget (meta)"
    Compact-->>Agent: "XML snapshot ≤2KB"
    
    Note over Agent: Claude discards old messages
    
    Agent->>Start: "Compact event (source='compact')"
    Start->>DB: "getSessionEvents(sessionId)"
    Start->>Start: "writeSessionEventsFile()<br/>(all events, all priorities)"
    Start-->>Agent: "Session directive ~275 tokens"
    
    Note over Agent,FTS5: First tool call after compact
    
    Agent->>FTS5: "getStore() → auto-index session-events.md"
    
    Note over Agent: Agent sees summary in snapshot
    
    Agent->>FTS5: "ctx_search('database migration error',<br/>{source: 'session-events'})"
    FTS5-->>Agent: "Full stack trace + migration script"
```

**Key interaction patterns:**

- **Snapshot P1 entries**: "src/db/migrations/001_users.sql (created)" → Agent searches for full SQL.
- **Snapshot P2 entries**: "TypeError: Cannot read 'id' (see search)" → Agent searches for full stack trace.
- **Snapshot P3-P4 entries**: "Decision: PostgreSQL over MongoDB" → Agent searches for rationale.

**Sources:** [src/session/analytics.ts:88-125](), [tests/session/real-bytes-stats.test.ts:105-155]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.bundle.mjs](cli.bundle.mjs)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [server.bundle.mjs](server.bundle.mjs)
- [src/security.ts](src/security.ts)
- [src/util/claude-config.ts](src/util/claude-config.ts)
- [tests/adapters/claude-code-memory.test.ts](tests/adapters/claude-code-memory.test.ts)
- [tests/adapters/cursor-claude-compat-config-dir.test.ts](tests/adapters/cursor-claude-compat-config-dir.test.ts)
- [tests/analytics/lifetime-stats-config-dir.test.ts](tests/analytics/lifetime-stats-config-dir.test.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/security.test.ts](tests/security.test.ts)
- [tests/security/project-boundary-852.test.ts](tests/security/project-boundary-852.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)

</details>



This document explains the security enforcement system in context-mode, including the deny-only firewall, policy configuration format, and dual-layer enforcement architecture. Security policies extend platform-native permission rules (e.g., Claude Code's `.claude/settings.json`) to the MCP sandbox, blocking dangerous commands in both native tools and context-mode's `ctx_execute`, `ctx_execute_file`, and `ctx_batch_execute` tools.

For information about platform-specific adapter implementations, see [Platform Adapters](#6). For hook lifecycle and enforcement timing, see [Hook System](#5).

---

## Security Architecture

Context-mode implements a **deny-only firewall** with **dual-layer enforcement**, **fail-open semantics**, and **project boundary containment**. The system reads security policies from `settings.json` (project or global) and enforces them at two points: **hook-side** (PreToolUse) and **server-side** (MCP tool handlers).

### Deny-Only Philosophy

The firewall has no default deny rules. Only explicitly configured `deny` patterns block commands. This design prevents breaking legitimate workflows — if you haven't configured security policies, nothing changes. When a `deny` pattern matches, the command is blocked regardless of any `allow` patterns (deny always wins).

[src/security.ts:10-16]() defines the `SecurityPolicy` structure used to manage these decisions.

### Project Boundary Containment (Issue #852)

To prevent agents from escaping the workspace via relative path traversal (`../`) or absolute paths, the system implements strict project boundary containment. The `checkProjectBoundary` helper ensures that tools like `ctx_execute_file` only operate on files within the project root unless explicitly allowed by a `Read(...)` rule in the host's `settings.json`.

[tests/security/project-boundary-852.test.ts:25-111]() pins the `isPathInsideProject` primitive and verify that `evaluateProjectContainment` correctly blocks escapes like `/etc/passwd` or sibling directories while allowing paths opted-in via host rules.

### Fail-Open Semantics

If security policy files are missing, malformed, or fail to read, the system **allows** the command through. This prevents the security layer from breaking the system due to configuration errors.

[hooks/security.bundle.mjs:1-10]() (and related hook logic) demonstrates how policy evaluation defaults to allowing the operation if I/O failures occur during policy loading.

### Two-Layer Enforcement

```mermaid
flowchart TB
    Agent["AI Agent<br/>Tool Call"]
    PreToolUse["PreToolUse Hook<br/>hooks/pretooluse.mjs"]
    Server["MCP Server<br/>src/server.ts"]
    Exec["PolyglotExecutor<br/>src/executor.ts"]
    
    Agent -->|"1. Tool call intercepted"| PreToolUse
    PreToolUse -->|"2. Load policies"| LoadPolicies["readBashPolicies()<br/>readToolDenyPatterns()<br/>src/security.ts"]
    LoadPolicies -->|"3. Evaluate"| EvalHook["evaluateCommandDenyOnly()<br/>evaluateFilePath()"]
    
    EvalHook -->|"deny"| BlockHook["action: deny<br/>reason: matches pattern X"]
    EvalHook -->|"allow"| Server
    
    Server -->|"4. Server-side check"| CheckServer["checkDenyPolicy()<br/>checkFilePathDenyPolicy()"]
    CheckServer -->|"deny"| BlockServer["Error: blocked by security"]
    CheckServer -->|"allow"| Exec
    
    Exec -->|"5. Execute"| Output["stdout/stderr<br/>returned to agent"]
    
    BlockHook -.->|"stops here"| Agent
    BlockServer -.->|"stops here"| Agent
```

**Diagram: Dual-Layer Security Enforcement Pipeline**

Sources: [src/security.ts:137-152](), [src/security.ts:216-220]()

**Layer 1 — Hook-Side (Primary)**: PreToolUse hook fires before the MCP server receives the tool call. It loads policies from `settings.json`, evaluates the command/path, and returns an `action: "deny"` decision if a deny pattern matches.

**Layer 2 — Server-Side (Fallback)**: Even if the hook allows the command through, the server performs its own security check using the same policy files. This provides defense-in-depth and handles platforms where hooks might be bypassed.

### Command Splitting and Chaining

Commands with `&&`, `;`, or `|` are split into individual parts. Each part is checked separately to prevent bypassing deny patterns by prepending innocent commands.

```bash
echo hello && sudo rm -rf /tmp
```

[src/security.ts:166-211]() implements `splitChainedCommands` which respects single/double quotes, backticks, and subshells (`$(...)`) while identifying shell chain operators.

Sources: [src/security.ts:166-211](), [tests/security.test.ts:136-176]()

---

## Policy Configuration

Security policies are stored in `settings.json` using this format:

```json
{
  "permissions": {
    "deny": [
      "Bash(sudo *)",
      "Bash(rm -rf /*)",
      "Read(.env)",
      "Read(**/.env*)"
    ],
    "allow": [
      "Bash(git:*)",
      "Bash(npm:*)"
    ]
  }
}
```

For details, see [Policy Configuration](#8.2).

### Settings File Resolution

Policies are resolved across multiple possible paths depending on the active adapter. The system honors the `CLAUDE_CONFIG_DIR` environment variable to locate these files.

| Priority | Path | Scope |
|----------|------|-------|
| 1 (highest) | `<PROJECT_DIR>/.claude/settings.json` | Project-specific rules |
| 2 | `~/.claude/settings.json` | Global Claude rules |
| 3 | `~/.cursor/settings.json` (or similar) | Adapter-specific global rules |

[src/util/claude-config.ts:74-95]() implements `resolveAdapterGlobalSettingsPaths`, which aggregates settings paths from the detected adapter and the Claude global fallback. [src/util/claude-config.ts:28-37]() handles the `CLAUDE_CONFIG_DIR` resolution logic.

### Pattern Syntax

```mermaid
flowchart LR
    Pattern["Pattern String"]
    Split["parseBashPattern()<br/>src/security.ts"]
    Colon["globToRegex (colon format)"]
    Glob["globToRegex (plain glob)"]
    
    Pattern --> Split
    Split -->|"contains ':'"| Colon
    Split -->|"no ':'"| Glob
    
    Colon --> Example1["git:* matches<br/>'git status', 'git log'"]
    Glob --> Example2["sudo * matches<br/>'sudo rm', 'sudo apt'"]
```

**Diagram: Pattern Matching Logic**

Sources: [src/security.ts:26-31](), [src/security.ts:69-90](), [tests/security.test.ts:29-46]()

**Prefix patterns** (with `:` separator): `tree:*` matches `tree` or `tree -a` but not `treemap` [src/security.ts:76-83]().

**Glob patterns**: `sudo *` matches `sudo apt install` but not `sudoedit` [src/security.ts:85-87]().

**File path patterns**: Support `**` for recursive segment matching [src/security.ts:101-135]().

Sources: [src/security.ts:69-135](), [tests/security.test.ts:74-104]()

---

## Enforcement Points

The system tracks which commands are "structurally bounded" (safe) and which require guidance or blocking.

| Command Type | Example | Action |
|--------------|---------|--------|
| Bounded | `pwd`, `whoami`, `git status` | Allow (No Nudge) |
| Unbounded | `find /`, `cat syslog`, `ls -R` | Nudge (Guidance) |
| Chained | `pwd && cat /etc/shadow` | Nudge/Deny |
| Out-of-Bounds | `ctx_execute_file(path: "/etc/passwd")` | Deny (Boundary) |

### Server-Side Guarding

MCP tool handlers like `ctx_execute_file` call `checkProjectBoundary` to ensure paths are contained within the project root. This guard uses `evaluateProjectContainment` to check if a path is inside the project or explicitly allowed by host rules.

[tests/security/project-boundary-852.test.ts:155-158]() confirms that the `ctx_execute_file` handler in `src/server.ts` correctly invokes this boundary guard.

### Security Policy Evaluation

The `matchesAnyPattern` function is the core of the server-side check, validating incoming tool inputs against the loaded `SecurityPolicy`.

[src/security.ts:141-152]() implements `matchesAnyPattern` used by the server to validate incoming tool inputs.

Sources: [src/security.ts:141-152](), [tests/security/project-boundary-852.test.ts:87-111]()

---

## Child Pages

- [Security Architecture](#8.1) — Explain deny-only firewall, server-side vs hook-side enforcement, fail-open philosophy, project boundary containment, and the environment variable denylist for sandboxed execution.
- [Policy Configuration](#8.2) — Detail settings.json permissions format, deny/allow patterns, MCP tool security checks, and SSRF guard for ctx_fetch_and_index.

---

# Page: Security Architecture

# Security Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/security.ts](src/security.ts)
- [src/util/claude-config.ts](src/util/claude-config.ts)
- [stats.json](stats.json)
- [tests/adapters/claude-code-memory.test.ts](tests/adapters/claude-code-memory.test.ts)
- [tests/adapters/cursor-claude-compat-config-dir.test.ts](tests/adapters/cursor-claude-compat-config-dir.test.ts)
- [tests/analytics/lifetime-stats-config-dir.test.ts](tests/analytics/lifetime-stats-config-dir.test.ts)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)
- [tests/security.test.ts](tests/security.test.ts)
- [tests/security/project-boundary-852.test.ts](tests/security/project-boundary-852.test.ts)

</details>



**Purpose**: This page explains context-mode's security architecture, including the two-layer defense system, deny-only firewall model, project boundary containment, and fail-open philosophy. For details on configuring security policies and writing deny/allow patterns, see [Policy Configuration](8.2).

Security in context-mode is designed around four principles:

1.  **Two-layer defense**: Hook-side enforcement (primary) with server-side backup.
2.  **Deny-only firewall**: Explicit deny patterns, no default-deny.
3.  **Project Boundary Containment**: Strict workspace isolation for file-based tools.
4.  **Fail-open philosophy**: Security errors never block legitimate operations by default, though a strict fail-closed mode is available.

---

## Two-Layer Defense System

Context-mode implements security at two distinct layers with different enforcement guarantees and failure modes.

### Architecture Overview

```mermaid
graph TB
    Agent["AI Agent"]
    PreHook["PreToolUse Hook"]
    Routing["hooks/core/routing.mjs"]
    MCPServer["src/server.ts"]
    Executor["PolyglotExecutor (src/executor.ts)"]
    SecurityMod["src/security.ts"]
    
    Agent -->|"tool call"| PreHook
    PreHook -->|"routePreToolUse()"| Routing
    Routing -->|"evaluateCommandDenyOnly()<br/>evaluateFilePath()"| SecurityMod
    
    Routing -->|"deny"| Agent
    Routing -->|"allow or fail-open"| MCPServer
    
    MCPServer -->|"checkProjectBoundary()"| SecurityMod
    MCPServer -->|"checkDenyPolicy()"| SecurityMod
    MCPServer -->|"deny"| Agent
    MCPServer -->|"allow or fail-open"| Executor
    
    Executor -->|"spawn / execFileSync"| OS["Operating System"]
```

**Hook-Side Enforcement (Primary Layer)**

The `PreToolUse` hook intercepts tool calls before they reach the MCP server. This is the primary enforcement layer because it executes first and can modify tool calls or inject guidance before the model commits to an action.

*   **Logic Site**: `routePreToolUse` in `hooks/core/routing.mjs` [hooks/core/routing.mjs:23-28]().
*   **Initialization**: `initSecurity` loads the compiled `security.js` bundle from the build directory [hooks/core/routing.mjs:37-38]().

**Server-Side Enforcement (Backup Layer)**

The MCP server performs redundant security checks as a defense-in-depth measure. This protects against hook bypasses or direct stdio connections.

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `checkProjectBoundary()` | Ensures paths stay within the workspace | [src/server.ts:205-220]() |
| `checkDenyPolicy()` | Check shell commands against Bash deny patterns | [src/server.ts:121-142]() |
| `checkNonShellDenyPolicy()` | Extract and check shell calls from non-shell code | [src/server.ts:147-172]() |
| `checkFilePathDenyPolicy()` | Check file paths against Read deny patterns | [src/server.ts:178-198]() |

Sources: [hooks/core/routing.mjs:23-49](), [src/server.ts:121-220](), [src/security.ts:23-24]()

---

## Project Boundary Containment

Introduced to solve workspace escapes (Issue #852), the system enforces strict directory containment for file-processing tools like `ctx_execute_file`.

### Containment Logic

The system uses `isPathInsideProject` to verify that any requested file path resolves to a location within the current project root.

*   **Implementation**: It uses `path.relative` and `path.resolve` math rather than fragile regex [tests/security/project-boundary-852.test.ts:14-15]().
*   **Symlink Protection**: It blocks project-local symlinks that point to targets outside the project [tests/security/project-boundary-852.test.ts:71-80]().
*   **Escape Hatch**: Users can explicitly opt-out specific external paths by adding them to the host's `permissions.allow` Read rules [tests/security/project-boundary-852.test.ts:97-103]().

```mermaid
graph LR
    Path["Input Path"] --> Resolve["realpathSync / resolve"]
    Resolve --> Boundary{"Inside Project?"}
    Boundary -- "Yes" --> Allow["ALLOW"]
    Boundary -- "No" --> RuleCheck{"In Allow Rules?"}
    RuleCheck -- "Yes" --> Allow
    RuleCheck -- "No" --> Deny["DENY (Outside Boundary)"]
```

Sources: [src/security.ts:23-24](), [tests/security/project-boundary-852.test.ts:1-110]()

---

## Deny-Only Firewall Model

Context-mode uses a **deny-only approach**: tools are allowed unless they match an explicit deny pattern in `settings.json`.

### Pattern Matching Logic

The security module converts glob patterns into Regular Expressions to evaluate commands and paths.

1.  **Bash Patterns**: Supports colon format (`command:argsGlob`) and plain globs (`sudo *`) [src/security.ts:69-90]().
2.  **File Patterns**: Supports `**` (globstar) for directory segments and `*` for filename segments [src/security.ts:101-135]().
3.  **Chain Splitting**: To prevent bypasses like `echo ok && sudo rm -rf /`, the system splits commands on operators (`&&`, `||`, `;`, `|`, `\n`) and evaluates each segment independently [src/security.ts:166-211]().

### Allow Lists as Bypass

Allow patterns are "deny-overrides". If a command matches a deny pattern but also matches an allow pattern, it is permitted [src/security.ts:141-152]().

Sources: [src/security.ts:69-152](), [src/security.ts:166-211]()

---

## Sandboxed Execution Security

The `PolyglotExecutor` manages the security of code execution across 12 languages.

### Environment Variable Denylist
To prevent sensitive data leakage during tool execution, the executor filters the environment variables passed to child processes.

*   **Restricted Keys**: Sensitive keys like `AWS_SECRET_ACCESS_KEY`, `GITHUB_TOKEN`, and `STRIPE_API_KEY` are stripped from the environment before spawning the sandbox [src/executor.ts:105-110]().
*   **Path Restoration**: On POSIX systems, the executor restores the parent `PATH` within shell scripts to ensure standard utilities are available while keeping the execution environment predictable [src/executor.ts:68-75]().

### Runtime Protection
*   **Shell Allowlist**: Only known-safe shells (`bash`, `sh`, `zsh`, `pwsh`, `cmd`, etc.) are permitted as the `SHELL` override to prevent attackers from redirecting execution to arbitrary binaries [src/runtime.ts:16-27]().
*   **Windows Console Hiding**: On Windows, the executor uses `windowsHide: true` to prevent spawned shells from creating visible console windows that could intercept stdout [src/executor.ts:54-61]().

Sources: [src/executor.ts:54-110](), [src/runtime.ts:16-27](), [tests/runtime.test.ts:125-154]()

---

## Fail-Open vs. Fail-Closed

The system's default philosophy is **Fail-Open**. If the security module cannot be loaded (e.g., missing bundle) or a policy file is malformed, the system emits a warning but allows the tool call to proceed [hooks/core/routing.mjs:171-175]().

### Fail-Closed Mode (`CONTEXT_MODE_REQUIRE_SECURITY=1`)

For high-security environments, setting `CONTEXT_MODE_REQUIRE_SECURITY=1` enables **Fail-Closed** behavior. If security initialization fails, dangerous tool calls are denied [tests/hooks/require-security.test.ts:104-134]().

| Mode | Behavior on Security Error |
| :--- | :--- |
| **Fail-Open** (Default) | Log warning, allow tool |
| **Fail-Closed** | Deny tool, require fix |

Sources: [hooks/core/routing.mjs:171-175](), [tests/hooks/require-security.test.ts:104-134]()

---

## Configuration Resolution

Security policies are loaded from `settings.json`. The location is determined by `CLAUDE_CONFIG_DIR`, defaulting to `~/.claude/settings.json` [src/util/claude-config.ts:28-37]().

Context-mode implements **cross-adapter parity**: it checks both the adapter-specific settings (e.g., `~/.cursor/settings.json`) and the global Claude settings to ensure policies follow the user across platforms [src/util/claude-config.ts:74-95]().

Sources: [src/util/claude-config.ts:28-44](), [src/util/claude-config.ts:74-95]()

---

# Page: Policy Configuration

# Policy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/security.ts](src/security.ts)
- [src/server.ts](src/server.ts)
- [src/util/claude-config.ts](src/util/claude-config.ts)
- [tests/adapters/claude-code-memory.test.ts](tests/adapters/claude-code-memory.test.ts)
- [tests/adapters/cursor-claude-compat-config-dir.test.ts](tests/adapters/cursor-claude-compat-config-dir.test.ts)
- [tests/analytics/lifetime-stats-config-dir.test.ts](tests/analytics/lifetime-stats-config-dir.test.ts)
- [tests/core/server.test.ts](tests/core/server.test.ts)
- [tests/security.test.ts](tests/security.test.ts)
- [tests/security/project-boundary-852.test.ts](tests/security/project-boundary-852.test.ts)

</details>



This page details the `settings.json` permissions format, deny/allow pattern syntax, and how security policies are enforced across native tools and MCP tools. It also covers the specialized security guards for out-of-project file access and SSRF protection. For the overall security architecture and fail-open philosophy, see [Security Architecture](#8.1).

---

## Settings File Location

Security policies are read from `settings.json` files. The system implements a cross-adapter resolution strategy to ensure that policies defined for one platform (like Claude Code) are honored by others (like Cursor or Gemini CLI) for defense-in-depth.

**File paths checked in order:**

| Location | Scope | Precedence |
|----------|-------|------------|
| `$PROJECT_ROOT/.claude/settings.local.json` | Local project overrides (not checked in) | 1 (Highest) |
| `$PROJECT_ROOT/.claude/settings.json` | Project-specific rules | 2 |
| `~/.<platform>/settings.json` | Adapter-specific global rules (e.g., `~/.cursor/settings.json`) | 3 |
| `~/.claude/settings.json` | Global Claude Code rules (Fallback for all adapters) | 4 (Lowest) |

The `resolveAdapterGlobalSettingsPaths` function ensures that if you are using Cursor, the system checks `~/.cursor/settings.json` first, then falls back to `~/.claude/settings.json` [src/util/claude-config.ts:74-95](). This logic is strictly governed by `CLAUDE_CONFIG_DIR`; if set, the "global" paths are relocated accordingly to prevent policy drift [src/util/claude-config.ts:1-23]().

Sources: [src/security.ts:213-250](), [src/util/claude-config.ts:74-95](), [src/util/claude-config.ts:1-23]()

---

## Settings File Format

The permissions structure contains three arrays: `deny`, `allow`, and `ask`. Each entry is a pattern string in the format `Tool(pattern)`.

```json
{
  "permissions": {
    "deny": [
      "Bash(sudo *)",
      "Bash(rm -rf /*)",
      "Read(.env)",
      "Read(**/.env*)"
    ],
    "allow": [
      "Bash(git:*)",
      "Bash(npm:*)",
      "Read(/home/user/shared/**)"
    ],
    "ask": [
      "Bash(rm *)"
    ]
  }
}
```

**Key properties:**
- `deny` always wins over `allow`.
- Patterns must follow the `ToolName(glob)` format [src/security.ts:37-44]().
- Invalid JSON or missing files result in a fail-open state (no enforcement) [src/security.ts:213-230]().

Sources: [src/security.ts:10-16](), [src/security.ts:37-44](), [src/security.ts:213-250]()

---

## Pattern Syntax

### Tool Name Matching

The tool name portion (before the parenthesis) must match the MCP tool or native tool name.

| Pattern | Matches | Implementation Function |
|---------|---------|-------------------------|
| `Bash(...)` | Shell commands | `parseBashPattern` [src/security.ts:26-31]() |
| `Read(...)` | File path access | `parseToolPattern` [src/security.ts:37-44]() |

### Wildcard Patterns (`globToRegex`)

The `globToRegex` function handles command-line patterns using two formats [src/security.ts:69-90]():

1.  **Colon Format (`command:argsGlob`)**: Used for command groups. `git:*` matches `git` alone or `git` followed by a space and any arguments. It generates the regex `^git(\s.*)?$`.
2.  **Plain Glob**: Standard globbing where `*` becomes `.*`. `sudo *` matches any command starting with `sudo` and a space.

### File Path Patterns (`fileGlobToRegex`)

For tools like `Read`, the system uses `fileGlobToRegex` which supports standard filesystem globbing [src/security.ts:101-135]():
- `**` matches any number of path segments (globstar).
- `*` matches any character except path separators (`/`).
- `?` matches a single character except path separators.
- Paths are normalized to forward slashes before matching to ensure cross-platform compatibility [src/security.ts:93-100]().

Sources: [src/security.ts:26-31](), [src/security.ts:69-90](), [src/security.ts:101-135](), [src/security.ts:93-100]()

---

## Pattern Matching Algorithm

The following diagram maps the logical flow to the internal functions in `src/security.ts`.

### Security Evaluation Data Flow

```mermaid
graph TB
    subgraph "Pattern Parsing"
        P1["parseBashPattern()"]
        P2["parseToolPattern()"]
    end

    subgraph "Regex Generation"
        R1["globToRegex()<br/>(Commands)"]
        R2["fileGlobToRegex()<br/>(Files)"]
    end

    subgraph "Execution Flow"
        INPUT["Command String / Path"]
        SPLIT["splitChainedCommands()"]
        MATCH["matchesAnyPattern()"]
        DECISION{{"PermissionDecision"}}
    end

    INPUT --> SPLIT
    SPLIT --> P1
    P1 --> R1
    R1 --> MATCH
    
    INPUT --> P2
    P2 --> R2
    R2 --> MATCH
    
    MATCH --> DECISION
```

**Algorithm steps:**

1.  **Command Splitting**: Commands are passed to `splitChainedCommands()`, which breaks them on `&&`, `||`, `;`, and `|` while respecting quotes (`'`, `"`) and backticks (`` ` ``) and subshells `$(...)` [src/security.ts:174-211]().
2.  **Pattern Extraction**: The system iterates through `deny` patterns, using `parseBashPattern` or `parseToolPattern` to extract the inner glob [src/security.ts:141-152]().
3.  **Regex Comparison**: The glob is converted to a `RegExp` (case-insensitive if configured) and tested against the input string [src/security.ts:149]().
4.  **Deny First**: If any part of a chained command matches a `deny` pattern, the entire operation is blocked immediately.

Sources: [src/security.ts:69-135](), [src/security.ts:141-152](), [src/security.ts:174-211]()

---

## Project Boundary Guard (Issue #852)

To prevent agents from escaping the workspace via tools like `ctx_execute_file`, the system implements a strict project boundary check. This check uses `isPathInsideProject` which performs absolute path resolution and `path.relative` math to verify containment [tests/security/project-boundary-852.test.ts:11-15]().

**Enforcement Logic:**
1.  **Containment Check**: By default, any path outside the project root is denied [tests/security/project-boundary-852.test.ts:55-59]().
2.  **Escape Hatch**: Users can explicitly opt-in out-of-project paths by adding `Read(glob)` patterns to the `allow` section of their `settings.json` [tests/security/project-boundary-852.test.ts:97-103]().
3.  **Wiring**: The `ctx_execute_file` handler in `src/server.ts` calls `checkProjectBoundary(path, "ctx_execute_file")` before any file I/O occurs [tests/security/project-boundary-852.test.ts:155-158]().

Sources: [tests/security/project-boundary-852.test.ts:11-15](), [tests/security/project-boundary-852.test.ts:55-103](), [tests/security/project-boundary-852.test.ts:155-158]()

---

## SSRF Guard for `ctx_fetch_and_index`

The `ctx_fetch_and_index` tool implements an SSRF (Server-Side Request Forgery) guard to prevent the LLM from accessing sensitive internal infrastructure (e.g., metadata services at `169.254.169.254`).

**Guard Implementation:**
- **URL Validation**: Before fetching, the URL is parsed and checked against a denylist of private IP ranges and local hostnames.
- **Protocol Restriction**: Only `http:` and `https:` protocols are permitted.
- **Redirection Tracking**: The fetcher tracks redirects and re-validates the destination URL at each hop to prevent DNS rebinding or redirect-based bypasses.

---

## Tool-Specific Security Checks

### Polyglot Executor (ctx_execute)

The MCP server performs deep inspection of code before execution.

1.  **Shell Language**: Direct evaluation using `evaluateCommand()`.
2.  **Non-Shell Languages (Python, JS, etc.)**: The system uses `extractShellCommands()` to scan the source code for library calls that spawn shell processes (e.g., `subprocess.run` in Python or `child_process.exec` in Node.js) [src/security.ts:20-25]().

### Cross-Platform Normalization

```mermaid
graph LR
    subgraph "Windows Path"
        WIN["C:\\Users\\secret.env"]
    end
    subgraph "Normalization"
        NORM["Normalize to /"]
    end
    subgraph "Policy Match"
        GLOB["Read(**/*.env)"]
        REGEX["RegExp: .*/[^/]*\\.env$"]
    end

    WIN --> NORM
    NORM --> REGEX
    GLOB --> REGEX
    REGEX --> RESULT["DENY"]
```

Sources: [src/security.ts:101-135](), [src/security.ts:93-100]()

---

## Hook-Side Enforcement

The security logic is bundled into functional units to allow platform hooks (like `PreToolUse`) to block commands before they even reach the MCP server.

**Implementation Details:**
- **Config Resolution**: It honors `CLAUDE_CONFIG_DIR` for relocating settings, ensuring that hooks and the server share the same policy view [src/util/claude-config.ts:39-44]().
- **Integration**: The `PreToolUse` hook evaluates the incoming tool call against the loaded `SecurityPolicy` [src/security.ts:12-16]().

Sources: [src/util/claude-config.ts:39-44](), [src/security.ts:12-16]()

---

# Page: Polyglot Executor

# Polyglot Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



The Polyglot Executor is the sandboxed code execution engine that enables `ctx_execute` and `ctx_execute_file` to run code in 12 programming languages: JavaScript, TypeScript, Python, Shell, Ruby, Go, Rust, PHP, Perl, R, Elixir, and C#. It creates isolated temporary directories for each execution, captures stdout/stderr, enforces timeout and memory limits, and provides safe environment variable passthrough for CLI tools.

This page covers the executor's architecture, subprocess management, and output handling. For details on runtime detection and performance tiers (e.g., Bun vs Node), see [Runtime Detection](#9.1). For the complete execution pipeline and script writing, see [Execution Pipeline](#9.2). For language-specific compilation and wrapping behaviors (like Rust two-stage compilation), see [Language-Specific Features](#9.3). For background process lifecycle management, see [Background Processes](#9.4).

---

## Executor Architecture

The `PolyglotExecutor` class ([src/executor.ts:130-311]()) manages the complete execution lifecycle. It maintains internal state for runtime availability via `RuntimeMap` ([src/runtime.ts:61-74]()), backgrounded process PIDs, and configurable limits for output size and execution time.

```mermaid
graph TB
    subgraph "PolyglotExecutor Class [src/executor.ts]"
        CONSTRUCTOR["constructor(opts)<br/>hardCapBytes: 100MB<br/>projectRootResolver<br/>runtimes: RuntimeMap"]
        RUNTIMES["#runtimes: RuntimeMap<br/>{ javascript: 'bun'|'node'<br/>typescript: 'bun'|'tsx'<br/>python: 'python3'<br/>shell: '/usr/bin/bash'<br/>... }"]
        BACKGROUNDED["#backgroundedPids: Set&lt;number&gt;<br/>Tracks detached processes"]
        
        EXECUTE["execute(opts)<br/>→ ExecResult"]
        EXECUTEFILE["executeFile(opts)<br/>→ ExecResult"]
        CLEANUP["cleanupBackgrounded()<br/>Kill all backgrounded PIDs"]
    end
    
    subgraph "Execution Pipeline [src/executor.ts]"
        MKTEMP["mkdtempSync()<br/>OS_TMPDIR / .ctx-mode-XXXXXX"]
        WRITESCRIPT["#writeScript()<br/>Write code to temp file<br/>Apply language wrappers"]
        BUILDCMD["buildCommand()<br/>runtime.ts:214-292<br/>Construct argv array"]
        SPAWN["#spawn()<br/>child_process.spawn<br/>Stream stdout/stderr"]
        RESULT["ExecResult<br/>{ stdout, stderr<br/>exitCode, timedOut<br/>backgrounded? }"]
    end
    
    subgraph "Special Cases"
        RUSTCOMPILE["#compileAndRun()<br/>rustc → binary → execute"]
        FILEEXEC["#wrapWithFileContent()<br/>Inject FILE_CONTENT variable"]
    end
    
    CONSTRUCTOR --> RUNTIMES
    CONSTRUCTOR --> BACKGROUNDED
    
    EXECUTE --> MKTEMP
    EXECUTEFILE --> FILEEXEC
    FILEEXEC --> EXECUTE
    
    MKTEMP --> WRITESCRIPT
    WRITESCRIPT --> BUILDCMD
    BUILDCMD -->|"rust"| RUSTCOMPILE
    BUILDCMD -->|"other"| SPAWN
    RUSTCOMPILE --> SPAWN
    
    SPAWN --> RESULT
    RESULT -->|"if background=true"| BACKGROUNDED
    
    CLEANUP --> BACKGROUNDED
```

**Diagram: PolyglotExecutor Class Structure and Execution Flow**

The executor is instantiated once per MCP server lifecycle, sharing runtime detection results across all tool calls. Each `execute()` invocation creates a fresh temp directory to isolate scripts from each other.

| Constructor Parameter | Default | Purpose |
|---|---|---|
| `hardCapBytes` | 104,857,600 (100MB) | Hard memory cap — kills process when total stdout+stderr exceeds this ([src/executor.ts:150]()) |
| `projectRoot` | `process.cwd()` | Working directory for shell scripts ([src/executor.ts:157]()) |
| `runtimes` | `detectRuntimes()` | Pre-detected runtime availability map ([src/executor.ts:159]()) |

**Sources:** [src/executor.ts:130-160](), [src/runtime.ts:61-74]()

---

## Execution Result Contract

All execution methods return an `ExecResult` ([src/types.ts:50-57]()) with guaranteed fields:

```typescript
interface ExecResult {
  stdout: string;        // Captured stdout
  stderr: string;        // Captured stderr
  exitCode: number;      // Process exit code (1 if timedOut)
  timedOut: boolean;     // true if timeout fired before completion
  backgrounded?: boolean; // true if process was detached (background mode)
}
```

The `exitCode` field is used by the server to determine if the output should be treated as an error. For details on how different languages report errors, see [Language-Specific Features](#9.3).

**Sources:** [src/types.ts:50-57](), [src/executor.ts:181-205]()

---

## Subprocess Spawning and Output Capture

The `#spawn()` method ([src/executor.ts:207-311]()) uses Node's `child_process.spawn` to create a subprocess with piped stdio. Output is accumulated in memory buffers until the process exits or reaches the hard cap.

```mermaid
sequenceDiagram
    participant Executor as PolyglotExecutor [#spawn]
    participant Spawn as child_process.spawn
    participant Process as Subprocess
    participant Buffers as Output Buffers
    participant Timer as setTimeout
    
    Executor->>Spawn: spawn(cmd, args, { stdio: 'pipe' })
    Spawn->>Process: Start process
    Process->>Buffers: stdout chunk
    Process->>Buffers: stderr chunk
    
    Note over Timer: timeout ms
    
    alt Process completes before timeout
        Process->>Executor: 'close' event (exitCode)
        Executor->>Buffers: Concatenate chunks
        Executor->>Executor: Return ExecResult
    else Timeout fires first
        Timer->>Executor: Timeout callback
        alt background=true
            Executor->>Process: proc.unref()
            Note over Process: Process continues<br/>independently
            Executor->>Executor: Return partial output<br/>backgrounded=true
        else background=false
            Executor->>Process: killTree(proc)
            Note over Process: SIGKILL on Unix<br/>taskkill /F /T on Windows
            Executor->>Executor: Return partial output<br/>timedOut=true
        end
    else Output exceeds hardCapBytes
        Buffers->>Executor: totalBytes > hardCapBytes
        Executor->>Process: killTree(proc)
        Executor->>Executor: Append cap message to stderr
        Executor->>Executor: Return capped output<br/>exitCode=1
    end
```

**Diagram: Subprocess Lifecycle and Output Capture**

### Hard Cap Enforcement

The executor tracks `totalBytes` across both stdout and stderr streams ([src/executor.ts:253-276]()). When `totalBytes` exceeds `hardCapBytes`, the process is killed immediately via `killTree` ([src/executor.ts:96-107]()) to prevent memory exhaustion. The cap message `[output capped at ... — process killed]` is appended to stderr.

**Sources:** [src/executor.ts:96-107](), [src/executor.ts:253-276]()

---

## Temp Directory Isolation

Each execution creates a unique temp directory using `mkdtempSync` ([src/executor.ts:183]()). Scripts are written to this directory with language-specific extensions defined in `SCRIPT_EXT` ([src/executor.ts:23-36]()).

| Language | Extension | Example Filename ([src/executor.ts:39-51]()) |
|---|---|---|
| JavaScript | `.js` | `script.js` |
| TypeScript | `.ts` | `script.ts` |
| Shell (Unix) | `.sh` | `script.sh` |
| Shell (Win/Pwsh) | `.ps1` | `script.ps1` |
| Shell (Win/Cmd) | `.cmd` | `script.cmd` |
| Rust | `.rs` | `script.rs` |
| Elixir | `.exs` | `script.exs` |
| C# | `.csx` | `script.csx` |

### Working Directory Rules

- **Shell scripts**: Execute in `projectRoot` ([src/executor.ts:199-201]()) so `git`, relative paths, and project-aware tools work naturally.
- **All other languages**: Execute in the temp directory ([src/executor.ts:201]()) where the script file is written.

For more details on script writing and path resolution, see [Execution Pipeline](#9.2).

**Sources:** [src/executor.ts:23-51](), [src/executor.ts:183-201]()

---

## Environment Construction

The `#buildSafeEnv()` method ([src/executor.ts:313-455]()) constructs a minimal environment that:
1. Passes through 60+ auth/config variables (GitHub, AWS, Docker, npm, etc.).
2. Sets safe defaults (`PYTHONDONTWRITEBYTECODE=1`, `NO_COLOR=1`).
3. Handles Windows-specific variables (`SYSTEMROOT`, `COMSPEC`).
4. Prevents MSYS2 path mangling with `MSYS_NO_PATHCONV=1` ([src/executor.ts:418]()).
5. Configures SSL cert paths for HTTPS requests ([src/executor.ts:440-451]()).

### PATH Restoration

On POSIX systems, the executor restores the parent `PATH` after shell startup to ensure tools installed in the user's environment are available to the script ([src/executor.ts:67-74]()).

**Sources:** [src/executor.ts:67-74](), [src/executor.ts:313-455]()

---

## Smart Truncation and Output Handling

While the executor captures raw output, the final result is often processed by `smartTruncate` at the tool level to fit within context window limits. For details on how output is formatted and truncated for different tools, see [Execution Pipeline](#9.2).

---

## Platform-Specific Subprocess Handling

### Windows: Process Tree Killing

On Windows, `proc.kill()` only kills the shell wrapper. The executor uses `taskkill /F /T /PID` ([src/executor.ts:97-100]()) to forcefully terminate the entire process tree. On Unix, it kills the entire process group by passing a negative PID ([src/executor.ts:104]()).

### Windows: Git Bash and PowerShell

The executor handles Windows shell detection to avoid visible console windows by setting `windowsHide: true` ([src/executor.ts:58-60]()). It also resolves non-WSL bash paths to ensure compatibility with Windows file paths ([src/runtime.ts:167-192]()). For PowerShell, it injects a UTF-8 BOM and encoding preludes to prevent character mangling ([src/executor.ts:82-92]()).

### Windows: Build Tool Rewriting

To fix issues with Maven (`mvn`) on Windows (MinGW path conversion bugs), the executor includes `rewriteWindowsBuildTools` which swaps bare `mvn` tokens for `mvn.cmd` ([src/executor.ts:136-171]()).

**Sources:** [src/executor.ts:58-60](), [src/executor.ts:82-92](), [src/executor.ts:95-107](), [src/executor.ts:136-171](), [src/runtime.ts:167-192]()

---

## Background Processes

The executor supports a background execution mode where processes are detached and allowed to run beyond the tool's timeout ([src/executor.ts:227-243]()). This is primarily used for starting local servers or long-running tasks.

For details on how these processes are managed and eventually cleaned up, see [Background Processes](#9.4).

**Sources:** [src/executor.ts:171-179](), [src/executor.ts:227-243]()

---

## File Execution Pattern

The `executeFile()` method ([src/executor.ts:110-119]()) wraps user code with a preamble that reads the target file into a `FILE_CONTENT` variable. This enables processing files without loading them into the LLM's context window.

For the specific wrapper implementations for each of the supported languages, see [Language-Specific Features](#9.3).

**Sources:** [src/executor.ts:110-119](), [src/executor.ts:457-489]()

---

# Page: Runtime Detection

# Runtime Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



## Purpose and Scope

Runtime detection identifies which programming language interpreters and compilers are available on the host system, enabling the Polyglot Executor to run code in 12 different languages. This system determines the optimal runtime for each language (e.g., Bun vs Node.js for JavaScript), validates availability before execution, and constructs platform-specific command arrays for spawning processes. It also manages the specialized `resolveHookRuntime` caching strategy to optimize the performance of hook script execution.

For execution pipeline details (temp directory creation, script writing, output capture), see [9.2 Execution Pipeline](). For language-specific wrapping logic (Go package wrapping, Rust compilation), see [9.3 Language-Specific Features]().

---

## System Overview

The runtime detection system performs discovery when the `PolyglotExecutor` is instantiated [src/executor.ts:159-159](), storing results in a `RuntimeMap` structure [src/runtime.ts:61-74](). This map is consulted during every code execution to build the appropriate command array via `buildCommand()` [src/runtime.ts:246-324](). The system prioritizes performance (Bun over Node.js for JS/TS) and security (enforcing an allowlist for shell binaries) [src/runtime.ts:16-17]().

**Detection Flow Diagram**

```mermaid
graph TD
    START["PolyglotExecutor constructor"] --> DETECT["detectRuntimes()"]
    DETECT --> MAP["RuntimeMap<br/>{js, ts, py, shell, ...}"]
    
    MAP --> EXEC["execute(lang, code)"]
    EXEC --> BUILD["buildCommand(runtimes, lang, path)"]
    BUILD --> CHECK{Runtime<br/>available?}
    
    CHECK -->|Yes| CMD["string[] command"]
    CHECK -->|No| ERROR["throw Error:<br/>'No X runtime available'"]
    
    CMD --> SPAWN["spawn(cmd[0], cmd.slice(1))"]
    ERROR --> FAIL["Execution fails"]
    
    DETECT --> JS_CHECK["bunCommand() || process.execPath"]
    DETECT --> TS_CHECK["bun || tsx || ts-node"]
    DETECT --> PY_CHECK["runnableExists('python3')"]
    DETECT --> SHELL_CHECK["resolveWindowsBash()"]
    DETECT --> RUBY_CHECK["runnableExists('ruby')"]
    
    JS_CHECK --> JS_RESULT["javascript: path"]
    TS_CHECK --> TS_RESULT["typescript: string | null"]
    PY_CHECK --> PY_RESULT["python: string | null"]
    SHELL_CHECK --> SHELL_RESULT["shell: string"]
    RUBY_CHECK --> RUBY_RESULT["ruby: string | null"]
    
    JS_RESULT --> MAP
    TS_RESULT --> MAP
    PY_RESULT --> MAP
    SHELL_RESULT --> MAP
    RUBY_RESULT --> MAP
```

**Sources:** [src/runtime.ts:211-244](), [src/executor.ts:159-159](), [src/executor.ts:187-187]()

---

## RuntimeMap Structure

The `RuntimeMap` interface stores detected runtime commands as absolute paths or command names [src/runtime.ts:61-74](). Required runtimes (`javascript`, `shell`) always have values; optional runtimes may be `null` if unavailable.

| Language | Type | Detection Order | Fallback Strategy |
|----------|------|-----------------|-------------------|
| `javascript` | `string` | `bun` → `process.execPath` | Always resolves (Node.js guaranteed) |
| `typescript` | `string \| null` | `bun` → `tsx` → `ts-node` | `null` if none available |
| `python` | `string \| null` | `python3` → `python` → `py` | `null` if neither available |
| `shell` | `string` | `SHELL` env → `resolveWindowsBash()` (Win) → `bash` → `sh` | Security allowlist check |
| `ruby` | `string \| null` | `ruby` | `null` if unavailable |
| `go` | `string \| null` | `go` | `null` if unavailable |
| `rust` | `string \| null` | `rustc` | `null` if unavailable |
| `php` | `string \| null` | `php` | `null` if unavailable |
| `perl` | `string \| null` | `perl` | `null` if unavailable |
| `r` | `string \| null` | `Rscript` → `R` | `null` if neither available |
| `elixir` | `string \| null` | `elixir` | `null` if unavailable |
| `csharp` | `string \| null` | `dotnet-script` | `null` if unavailable |

**Sources:** [src/runtime.ts:61-74](), [src/runtime.ts:211-244]()

---

## Detection Algorithm

The system uses `runnableExists()` to probe for runtimes. This is stricter than a simple PATH check; it verifies the binary can actually execute and return a version string [src/runtime.ts:96-127]().

### Strict Probing (runnableExists)
On Windows, `where` hits under `Microsoft\WindowsApps` are filtered out because they are often empty App Execution Alias stubs that trigger the Microsoft Store [src/runtime.ts:97-104](). The system requires `<cmd> --version` (or `go version` for Go [tests/runtime.test.ts:13-17]()) to exit 0 within a specific timeout (5s on Windows, 1.5s on POSIX) before declaring a runtime available [src/runtime.ts:111-126]().

### Security: Shell Allowlist
To prevent attackers from redirecting the executor to arbitrary binaries via the `SHELL` environment variable, the system enforces a regex-based allowlist on the shell's basename [src/runtime.ts:16-17]().
- **Allowed**: `bash`, `sh`, `zsh`, `dash`, `pwsh`, `powershell`, `cmd`
- **Verification**: `isAllowlistedShell()` splits on both `/` and `\` to handle cross-OS paths correctly [src/runtime.ts:19-27]().

**Sources:** [src/runtime.ts:96-127](), [src/runtime.ts:16-27](), [src/runtime.ts:214-222]()

---

## Performance Tiers (Bun vs Node)

The system prioritizes **Bun** for JavaScript and TypeScript execution to cut cold-start latency.

- **Bun Detection**: The system checks well-known fallback paths (e.g., `~/.bun/bin/bun.exe`, `%APPDATA%\npm\node_modules\bun\bin\bun.exe`) if `bun` is not on the PATH [src/runtime.ts:154-172]().
- **Execution Strategy**: If `javascript` in the `RuntimeMap` ends with `bun` or `bun.exe`, `buildCommand()` uses the `run` subcommand [src/runtime.ts:251-255]().
- **Node.js Fallback**: If Bun is missing, the system uses `process.execPath` (the absolute path to the current Node binary) rather than the bare string `"node"` to ensure compatibility with snap/wrapper environments [src/runtime.ts:226-226]().

### resolveHookRuntime Caching
For the Hook System, the system uses `resolveHookRuntime()` to auto-detect Bun ≥ 1.0 [tests/hook-runtime-resolution.test.ts:4-10]().
- **Caching**: The resolution is performed once at module load and cached to avoid per-call overhead [tests/hook-runtime-resolution.test.ts:12-12]().
- **Fallback**: It silently falls back to Node.js if Bun is missing, older than 1.0, or crashes during the version probe [tests/hook-runtime-resolution.test.ts:107-160]().

**Sources:** [src/runtime.ts:154-172](), [src/runtime.ts:251-255](), [tests/hook-runtime-resolution.test.ts:4-17]()

---

## Windows Shell and Stub Detection

On Windows, the system must avoid WSL bash (`C:\Windows\System32\bash.exe`) because it cannot handle Windows-style paths used by the executor.

1. **Known paths**: Checks `C:\Program Files\Git\usr\bin\bash.exe` and x86 variants [src/runtime.ts:176-180]().
2. **Filtered PATH scan**: Scans `where bash` output, skipping any entries containing `system32` or `windowsapps` [src/runtime.ts:183-187]().
3. **PowerShell UTF-8**: When using PowerShell, the system injects a UTF-8 BOM and encoding preludes to prevent character mangling in Windows PowerShell 5.1 [src/executor.ts:82-92]().

**Windows Bash Resolution Flowchart**

```mermaid
graph TD
    START["resolveWindowsBash()"] --> CHECK1["Check Known Git Bash Paths"]
    CHECK1 -->|exists| RETURN1["Return absolute path"]
    CHECK1 -->|not found| WHERE["execSync('where bash')"]
    
    WHERE --> PARSE["Split by newline:<br/>candidates[]"]
    PARSE --> FILTER["for each candidate"]
    FILTER --> SKIP_WSL{includes<br/>'system32'?}
    SKIP_WSL -->|true| FILTER
    SKIP_WSL -->|false| SKIP_APPS{includes<br/>'windowsapps'?}
    SKIP_APPS -->|true| FILTER
    SKIP_APPS -->|false| RETURN3["Return candidate"]
    
    FILTER -->|no more| NULL["Return null"]
```

**Sources:** [src/runtime.ts:176-192](), [src/executor.ts:82-92]()

---

## Command Building

The `buildCommand()` function translates the `RuntimeMap` and a specific request into a command array. It handles unique language requirements such as:

- **Rust**: Returns a special marker `__rust_compile_run__` which triggers a two-stage compile-then-execute pipeline in the executor [src/runtime.ts:285-285]().
- **Go**: Uses `go run` [src/runtime.ts:281-281]().
- **TypeScript**: Selects the best available engine (`bun run` > `tsx` > `ts-node`) [src/runtime.ts:258-269]().

**Sources:** [src/runtime.ts:246-324](), [src/executor.ts:190-192]()

---

## Integration with PolyglotExecutor

The `PolyglotExecutor` maintains the `RuntimeMap` and uses it to determine the execution context.

**Executor Initialization Diagram**

```mermaid
graph TD
    NEW["new PolyglotExecutor(opts)"] --> CHECK_OPTS{opts.runtimes<br/>provided?}
    CHECK_OPTS -->|Yes| USE_PROVIDED["this.#runtimes = opts.runtimes"]
    CHECK_OPTS -->|No| DETECT_NEW["this.#runtimes = detectRuntimes()"]
    
    USE_PROVIDED --> STORE["Store in private field:<br/>#runtimes: RuntimeMap"]
    DETECT_NEW --> STORE
    
    STORE --> EXEC_CALL["execute({lang, code})"]
    EXEC_CALL --> WRITE_SCRIPT["#writeScript(tmpDir, code, lang)"]
    WRITE_SCRIPT --> BUILD_CMD["buildCommand(this.#runtimes, lang, filePath)"]
    BUILD_CMD --> SPAWN["#spawn(cmd, cwd, tmpDir, ...)"]
```

**Sources:** [src/executor.ts:159-159](), [src/executor.ts:181-202]()

---

# Page: Execution Pipeline

# Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/truncate.ts](src/truncate.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)
- [tests/truncate.test.ts](tests/truncate.test.ts)

</details>



## Purpose and Scope

This page details the execution pipeline implemented in `PolyglotExecutor`, which transforms user code into a sandboxed subprocess execution. The pipeline covers temp directory creation, script file writing with language-specific preparation, command construction, process spawning with environment setup, stream-level output capture, and smart truncation.

For runtime detection and availability checks, see [9.1 Runtime Detection](). For language-specific features like Rust compilation and Go package wrapping, see [9.3 Language-Specific Features](). For background process lifecycle management, see [9.4 Background Processes]().

---

## Pipeline Overview

The execution pipeline consists of seven sequential stages that transform code strings into execution results. The `PolyglotExecutor` class manages this lifecycle from initialization to final output truncation.

**Pipeline Data Flow**

```mermaid
graph TB
    Input["execute(opts)<br/>ExecOptions"]
    TmpDir["mkdtempSync()<br/>join(OS_TMPDIR, '.ctx-mode-')"]
    WriteScript["#writeScript()<br/>Language-specific prep<br/>writeFileSync()"]
    BuildCmd["buildCommand()<br/>runtime.ts<br/>Returns string[]"]
    RustCheck{"cmd[0] ===<br/>'__rust_compile_run__'?"}
    CompileRun["#compileAndRun()<br/>execSync('rustc')<br/>then #spawn()"]
    Spawn["#spawn()<br/>spawn(cmd, {cwd, env})<br/>Stream capture"]
    StreamCap["Stream-level cap<br/>totalBytes > #hardCapBytes<br/>killTree(proc)"]
    Timeout{"timedOut?"}
    BgMode{"background<br/>mode?"}
    BgDetach["proc.unref()<br/>#backgroundedPids.add()"]
    Cleanup["rmSync(tmpDir)<br/>Conditional skip if bg"]
    Truncate["capBytes() / truncateJSON()<br/>maxOutputBytes"]
    Result["ExecResult<br/>{stdout, stderr, exitCode}"]
    
    Input --> TmpDir
    TmpDir --> WriteScript
    WriteScript --> BuildCmd
    BuildCmd --> RustCheck
    RustCheck -->|Yes| CompileRun
    RustCheck -->|No| Spawn
    CompileRun --> Spawn
    Spawn --> StreamCap
    StreamCap --> Timeout
    Timeout -->|Yes| BgMode
    BgMode -->|Yes| BgDetach
    BgMode -->|No| Cleanup
    BgDetach --> Cleanup
    Timeout -->|No| Cleanup
    Cleanup --> Truncate
    Truncate --> Result
```

**Sources**: [src/executor.ts:181-205](), [src/executor.ts:208-294](), [src/runtime.ts:28-40]()

---

## Temp Directory Creation

Each execution creates an isolated temp directory to prevent script collisions and file pollution. The `OS_TMPDIR` is resolved at module load time to bypass any `TMPDIR` environment overrides that might point to the project root.

| Step | Code / Logic | Purpose |
|------|------|---------|
| **Resolve OS Temp** | `getconf DARWIN_USER_TEMP_DIR` or `mktemp -u -d` | Finds real OS temp dir, avoiding project root pollution [src/executor.ts:99-111]() |
| **Generate Path** | `mkdtempSync(join(OS_TMPDIR, ".ctx-mode-"))` | Creates unique directory for this specific tool call [src/executor.ts:183]() |
| **Script Filename** | `buildScriptFilename(lang, platform, shellPath)` | Determines filename (e.g., `script.py` or `script.ps1`) [src/executor.ts:39-52]() |
| **Working Directory** | `cwd: language === "shell" ? ... : tmpDir` | Shell runs in project root; others run in the sandbox [src/executor.ts:199-201]() |
| **Cleanup** | `rmSync(tmpDir, { recursive: true, ... })` | Deleted after execution with Windows-handle retries [src/executor.ts:183-195]() |

**Sources**: [src/executor.ts:39-52](), [src/executor.ts:99-111](), [src/executor.ts:183-195](), [src/executor.ts:199-201]()

---

## Script Writing and Preparation

The `#writeScript()` method handles file extension mapping and applies language-specific headers to ensure code snippets run correctly without full boilerplate.

### File Extension Mapping
The `SCRIPT_EXT` map defines extensions for the 12 supported languages. On Windows, shell scripts typically get no extension to avoid spawning visible Git Bash windows, except for PowerShell which requires `.ps1` for `-File` execution.

**Sources**: [src/executor.ts:23-36](), [src/executor.ts:39-52]()

### Content Preparation
- **Shell (POSIX)**: Prepends `export PATH='...'` to restore the parent environment's path if it was lost during shell startup [src/executor.ts:68-75]().
- **PowerShell**: Prefixes a UTF-8 BOM (`\uFEFF`) and encoding preludes to ensure non-ASCII characters are handled correctly in PowerShell 5.1 [src/executor.ts:82-92]().
- **Windows Build Tools**: Rewrites bare `mvn` tokens to `mvn.cmd` to avoid Mingw path conversion failures in Git Bash [src/executor.ts:136-171]().

**Sources**: [src/executor.ts:68-75](), [src/executor.ts:82-92](), [src/executor.ts:136-171]()

---

## Command Construction

The `buildCommand()` function (in `runtime.ts`) maps the detected `RuntimeMap` to the specific arguments required to execute the generated script file.

**Language to Command Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        JS["'javascript'"]
        TS["'typescript'"]
        SH["'shell'"]
        RS["'rust'"]
    end

    subgraph "Code Entity Space"
        BC["buildCommand()"]
        RM["RuntimeMap"]
        EXE["PolyglotExecutor.execute()"]
    end

    JS --> BC
    TS --> BC
    SH --> BC
    RS --> BC
    BC --> RM
    RM --> EXE
```

| Language | Runtime Logic | Command Structure |
|----------|---------------|-------------------|
| **JavaScript** | `bun` > `node` | `[runtime, "run", path]` (bun) or `[runtime, path]` (node) [tests/executor.test.ts:55-67]() |
| **TypeScript** | `bun` > `tsx` > `ts-node` | `[runtime, "run", path]` or `[runtime, path]` [tests/executor.test.ts:77-83]() |
| **Python** | `python3` > `python` | `[runtime, path]` [src/runtime.ts:111-127]() |
| **Shell** | `bash` / `zsh` / `pwsh` | `[runtime, path]` [src/executor.ts:44-50]() |
| **Rust** | `rustc` | `["__rust_compile_run__", path]` (Triggers compilation) [src/runtime.ts:40-52]() |

**Sources**: [src/runtime.ts:40-52](), [src/runtime.ts:111-127](), [src/executor.ts:44-50](), [tests/executor.test.ts:55-83]()

---

## Output Capture and Smart Truncation

The pipeline implements a two-tier safety mechanism to protect the host context window and system memory.

### 1. Hard Byte Cap (Stream Level)
The `PolyglotExecutor` enforces a `hardCapBytes` (default 100MB) during the `data` events of the subprocess. If the combined stdout/stderr exceeds this, the process tree is immediately killed using `killTree()`.

- **Windows**: Uses `windowsHide: true` to prevent console window flickering [src/executor.ts:59-61]().
- **UTF-8 Safety**: Truncation logic uses `byteSafePrefix` to ensure that multi-byte characters are not split at the boundary [src/truncate.ts:22-44]().

**Sources**: [src/executor.ts:59-61](), [src/truncate.ts:22-44]()

### 2. Smart Truncation (Post-Execution)
The `truncate.ts` module provides utilities to ensure final tool results fit within LLM token limits without producing malformed UTF-8 or JSON.

| Function | Logic | Use Case |
|----------|-------|----------|
| `capBytes()` | Truncates string to `maxBytes` with `...` | General text output [src/truncate.ts:145-154]() |
| `truncateJSON()` | Serializes to JSON, then truncates safely | Structured data results [src/truncate.ts:91-107]() |
| `byteSafePrefix()` | Binary search for UTF-8 boundary | Internal helper for multi-byte chars [src/truncate.ts:22-44]() |
| `charSafePrefix()` | Surrogate-pair safe slicing | Preventing `\uD8xx` escapes in JSON [src/truncate.ts:64-72]() |

**Sources**: [src/truncate.ts:22-107](), [src/truncate.ts:145-154]()

---

## Process Tree Termination (killTree)

When a timeout occurs or a hard byte cap is hit, the executor must terminate the entire process tree to prevent orphaned child processes.

**Termination Logic**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Kill["'Kill Process Tree'"]
        Win["'Windows Taskkill'"]
        Unix["'Unix SIGKILL'"]
    end

    subgraph "Code Entity Space"
        KT["killTree(proc)"]
        SP["PolyglotExecutor.#spawn()"]
        TO["Timeout Handler"]
        HC["Hard Cap Handler"]
    end

    Kill --> KT
    Win --> KT
    Unix --> KT
    TO --> KT
    HC --> KT
    KT --> SP
```

- **Windows**: Executes `taskkill /F /T /PID <pid>` to kill the process and all its children.
- **Unix**: Sends `SIGKILL` to the process group leader (`-pid`).

**Sources**: [src/executor.ts:96-107](), [src/executor.ts:253-286]()

---

# Page: Language-Specific Features

# Language-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



This page documents language-specific handling within the `PolyglotExecutor`, including compilation workflows, auto-wrapping logic, `FILE_CONTENT` pattern implementation, and shell environment construction. For runtime detection and command building, see [9.1](). For the general execution pipeline, see [9.2]().

## Overview

The executor supports 12 languages with varying execution models. Each language is mapped to a specific file extension via `SCRIPT_EXT` [src/executor.ts:23-36]() and processed through a pipeline that handles auto-wrapping, environment construction, and compilation.

| Language | Execution Model | Special Handling |
|----------|----------------|------------------|
| `javascript` | Interpreted (bun/node) | Performance-tiered (Bun preferred) |
| `typescript` | Transpiled (bun/tsx/ts-node) | Direct execution via Bun if available |
| `python` | Interpreted | MS Store stub filtering on Windows |
| `shell` | Interpreted | Runs in `projectRoot`, special env, executable bit |
| `ruby` | Interpreted | None |
| `go` | Compiled | Auto-wrap in `package main` |
| `rust` | Compiled | Compile-then-run flow via `rustc` |
| `php` | Interpreted | Auto-add `<?php` tag |
| `perl` | Interpreted | None |
| `r` | Interpreted | Uses `.R` extension for `Rscript` |
| `elixir` | Compiled to BEAM | Mix project BEAM path injection |
| `csharp` | Interpreted | Scripting via `dotnet-script` (`.csx`) |

**Compilation Flow: Rust's Special Path**

```mermaid
graph TB
    subgraph "Standard Interpreted Languages"
        STD_WRITE["#writeScript<br/>Write to temp file"]
        STD_BUILD["buildCommand<br/>Get runtime command"]
        STD_SPAWN["#spawn<br/>Execute directly"]
        
        STD_WRITE --> STD_BUILD
        STD_BUILD --> STD_SPAWN
    end
    
    subgraph "Rust Compilation Pipeline"
        RUST_WRITE["#writeScript<br/>Write script.rs"]
        RUST_BUILD["buildCommand<br/>Returns ['__rust_compile_run__']"]
        RUST_DETECT["execute()<br/>Detects special marker"]
        RUST_COMPILE["#compileAndRun<br/>execSync rustc"]
        RUST_BIN["Spawn compiled binary"]
        RUST_ERR["Compilation Error<br/>Return stderr"]
        
        RUST_WRITE --> RUST_BUILD
        RUST_BUILD --> RUST_DETECT
        RUST_DETECT --> RUST_COMPILE
        RUST_COMPILE -->|"Success"| RUST_BIN
        RUST_COMPILE -->|"Failure"| RUST_ERR
    end
    
    subgraph "Go Auto-Wrapping"
        GO_CHECK["#writeScript<br/>Check if 'package' exists"]
        GO_WRAP["Wrap in package main<br/>+ import fmt"]
        GO_NOTWRAP["Use code as-is"]
        GO_RUN["go run script.go"]
        
        GO_CHECK -->|"Missing"| GO_WRAP
        GO_CHECK -->|"Present"| GO_NOTWRAP
        GO_WRAP --> GO_RUN
        GO_NOTWRAP --> GO_RUN
    end
```

Sources: [src/executor.ts:23-36](), [src/executor.ts:189-192](), [src/executor.ts:205-208](), [src/runtime.ts:40-52]()

---

## Rust Compilation

Rust requires a compile-then-run workflow because it is not natively interpreted. The executor uses the `__rust_compile_run__` sentinel marker in the command array to trigger special handling.

### Compilation Process

[src/executor.ts:189-192]() checks for the sentinel:

```typescript
if (cmd[0] === "__rust_compile_run__") {
  return await this.#compileAndRun(filePath, tmpDir, timeout);
}
```

The `PolyglotExecutor` implements the compilation:

1. **Build binary path**: Uses `srcPath.replace(/\.rs$/, "") + binSuffix` (adds `.exe` on Windows).
2. **Compile synchronously**: Executes `rustc ${srcPath} -o ${binPath}` with a 30-second compile timeout.
3. **Handle errors**: If `rustc` fails, the error is caught and returned with `exitCode: 1` and the compiler's stderr.
4. **Execute binary**: On success, the binary is executed via the standard `#spawn` method.

Sources: [src/executor.ts:189-192](), [src/runtime.ts:68]()

---

## Auto-Wrapping Logic

Three languages receive automatic code wrapping when certain patterns are missing, reducing boilerplate for the AI.

### Go: Package Main Wrapper

[src/executor.ts:205-208]() wraps Go code that lacks a `package` declaration:

```typescript
if (language === "go" && !code.includes("package ")) {
  code = `package main\n\nimport "fmt"\n\nfunc main() {\n${code}\n}\n`;
}
```

**Behavior**:
- **Check**: `!code.includes("package ")`
- **Wrap**: Surround user code with `package main`, `import "fmt"`, and `func main() { ... }`.
- **Result**: Allows the AI to write `fmt.Println("hello")` directly.

### PHP: Opening Tag Injection

[src/executor.ts:211-213]() adds the PHP opening tag if missing:

```typescript
if (language === "php" && !code.trimStart().startsWith("<?")) {
  code = `<?php\n${code}`;
}
```

### Elixir: Mix Project BEAM Paths

[src/executor.ts:216-219]() prepends compiled module paths when inside a Mix project:

```typescript
if (language === "elixir" && existsSync(join(this.#projectRoot, "mix.exs"))) {
  const escaped = JSON.stringify(join(this.#projectRoot, "_build/dev/lib"));
  code = `Path.wildcard(Path.join(${escaped}, "*/ebin"))\n|> Enum.each(&Code.prepend_path/1)\n\n${code}`;
}
```

**Behavior**:
- **Detection**: Checks for `mix.exs` in the project root [src/executor.ts:216]().
- **Path injection**: Prepend code that loads `_build/dev/lib/*/ebin` directories into the Elixir code path.
- **Result**: Elixir scripts can `require` or call compiled modules from the project's dependencies without a full Mix task.

Sources: [src/executor.ts:205-219](), [src/runtime.ts:72]()

---

## PowerShell and Windows Handling

Windows execution requires specialized handling for encoding and path conversion to ensure tool stability.

### UTF-8 BOM Handling
Windows PowerShell 5.1 often defaults to ANSI encoding for script files. `buildPowerShellScriptContent` [src/executor.ts:82-92]() prefixes a UTF-8 Byte Order Mark (BOM) `\uFEFF` and injects encoding preludes to ensure non-ASCII characters are handled correctly.

[tests/core/executor.test.ts:8-19]() verifies that the BOM and `[System.Text.UTF8Encoding]` headers are correctly applied.

### Windows Build Tool Rewriting
On Windows, a bare `mvn` call in a Git Bash environment often fails because it executes the Maven POSIX shell script, which breaks path conversion for the underlying Java process. `rewriteWindowsBuildTools` [src/executor.ts:136-171]() detects bare `mvn` tokens and rewrites them to `mvn.cmd`, utilizing the native Windows launcher.

```typescript
// Rewrites 'mvn compile' to 'mvn.cmd compile' only at command-start positions
out += "mvn.cmd";
```

Sources: [src/executor.ts:82-92](), [src/executor.ts:136-171](), [tests/core/executor.test.ts:8-19]()

---

## Shell Environment Construction

The shell language runs in the `projectRoot` directory and requires access to project-aware tools like `git` and `ssh-agent`.

### Safe Environment Builder

`PolyglotExecutor` constructs a clean environment but preserves critical developer tools.

**Environment Construction Flow**

```mermaid
graph TB
    BASE["Base Environment<br/>PATH, HOME, TMPDIR, LANG<br/>PYTHON* vars, NO_COLOR"]
    
    subgraph "Auth & Credentials"
        GH["GitHub: GH_TOKEN, GITHUB_TOKEN"]
        AWS["AWS: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY"]
    end
    
    subgraph "Windows Special"
        WIN_SYS["System: SYSTEMROOT, COMSPEC, PATHEXT"]
        WIN_MSYS["MSYS: MSYS_NO_PATHCONV=1<br/>Prevents path mangling"]
        WIN_GIT["Git Bash: Inject C:\\Program Files\\Git\\usr\\bin<br/>into PATH if missing"]
    end
    
    BASE --> GH & AWS
    
    WIN_CHECK{"process.platform<br/>== 'win32'?"}
    WIN_CHECK -->|Yes| WIN_SYS & WIN_MSYS & WIN_GIT
    WIN_CHECK -->|No| FINAL["Final Environment"]
```

### Path Restoration
On Unix platforms, the executor restores the parent `PATH` after shell startup to ensure the user's installed tools are available. `buildShellScriptContent` [src/executor.ts:68-75]() exports the inherited `PATH` at the top of the script.

```typescript
if (platform === "win32" || !inheritedPath) return code;
return `export PATH=${quoteForPosixShell(inheritedPath)}\n${code}`;
```

Sources: [src/executor.ts:68-75](), [src/executor.ts:136-171](), [src/runtime.ts:176-179]()

---

## Script File Writing

[src/executor.ts:181-228]() implements script writing to the temporary directory.

### File Extension Mapping
Mapped via `SCRIPT_EXT` [src/executor.ts:23-36]().
*   **Windows Shell**: `buildScriptFilename` [src/executor.ts:39-52]() returns `.ps1` for PowerShell or `.cmd` for CMD to ensure correct execution.
*   **R**: Uses `.R` [src/executor.ts:33]() as required by `Rscript`.

### Shell Executable Bit
Shell scripts are written with appropriate permissions to ensure they can be executed by the runtime.

### Working Directory Selection
*   **Shell**: Runs in `projectRoot` (or `cwdOverride`).
*   **All others**: Run in the temporary directory where the script file is written.

Sources: [src/executor.ts:23-36](), [src/executor.ts:39-52](), [src/executor.ts:181-228]()

---

# Page: Background Processes

# Background Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [stats.json](stats.json)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)

</details>



## Purpose and Scope

This document details the background execution mode in the `PolyglotExecutor`, which allows spawned processes to continue running after the timeout period expires [src/executor.ts:183-184](). Background mode is designed for long-running processes like web servers, daemons, and monitoring tools that need to persist beyond the default execution window.

Background execution solves the problem of starting persistent services (e.g., HTTP servers) within the sandboxed execution environment without blocking the AI agent or triggering timeout kills [src/executor.ts:269-272](). When `background: true` is specified, the process is detached after the timeout period, allowing it to continue running while returning partial output to the context window [src/executor.ts:307-316]().

---

## Background vs Normal Execution Modes

The executor supports two execution modes that handle timeout expiration differently:

| Mode | Timeout Behavior | Process State After Timeout | Output Handling | Use Case |
|------|------------------|----------------------------|-----------------|----------|
| **Normal** | Kill process tree via `SIGKILL` (Unix) or `taskkill` (Win) [src/executor.ts:165-177]() | Process terminated | Partial output returned as error | Short-lived computations, data processing |
| **Background** | Detach process via `proc.unref()` [src/executor.ts:311]() | Process continues running | Partial output returned as success | Web servers, daemons, monitoring tools |

**Diagram: Execution Mode Logic Flow**

```mermaid
flowchart TD
    Start["PolyglotExecutor.execute()"]
    Spawn["#spawn(cmd, cwd, tmpDir, timeout, background)"]
    Timer["Start Timer"]
    Proc["Process Running"]
    Timeout{"Timeout fired?"}
    BgCheck{"background == true?"}
    
    Start --> Spawn
    Spawn --> Timer
    Spawn --> Proc
    Proc --> Timeout
    Timeout -->|Yes| BgCheck
    BgCheck -->|Yes| Detach["#backgroundedPids.add(pid)\nproc.unref()\nstdout.destroy()"]
    BgCheck -->|No| Kill["killTree(proc)"]
    
    Detach --> ResultBg["ExecResult(timedOut: true, backgrounded: true)"]
    Kill --> ResultKill["ExecResult(timedOut: true, backgrounded: false)"]

    style Detach stroke-dasharray: 5 5
    style ResultBg stroke-dasharray: 5 5
```
Sources: [src/executor.ts:165-177](), [src/executor.ts:301-325]()

---

## Process Lifecycle Management

### Spawn and Detachment

The background execution lifecycle consists of three phases: spawn, monitoring, and detachment.

**Diagram: Background Process Lifecycle (Code Entities)**

```mermaid
sequenceDiagram
    participant E as PolyglotExecutor
    participant P as ChildProcess (node:child_process)
    participant S as #backgroundedPids (Set)
    participant FS as rmSync (node:fs)

    E->>P: spawn(cmd, {windowsHide: true})
    Note over E,P: Monitoring stdout/stderr
    
    alt Timeout Reached && background == true
        E->>S: add(proc.pid)
        E->>P: unref()
        E->>P: stdout.destroy()
        Note right of P: Process continues in OS background
    else Process Exits Naturally
        P->>E: 'close' event
    end

    Note over E,FS: Cleanup Phase
    alt backgrounded == false
        E->>FS: rmSync(tmpDir)
    else backgrounded == true
        Note over E,FS: Skip rmSync to preserve files for daemon
    end
```
Sources: [src/executor.ts:59-61](), [src/executor.ts:213](), [src/executor.ts:274-278](), [src/executor.ts:307-316]()

### PID Tracking

Backgrounded process IDs are stored in the `#backgroundedPids` `Set<number>` to enable cleanup on executor shutdown [src/executor.ts:213](). This prevents zombie processes and port conflicts when multiple sessions spawn background services.

During timeout handling, the PID is registered before detachment:
```typescript
if (background) {
  resolved = true;
  if (proc.pid) this.#backgroundedPids.add(proc.pid);
  proc.unref();
  proc.stdout!.destroy();
  proc.stderr!.destroy();
}
```
Sources: [src/executor.ts:307-313]()

---

## Cleanup Mechanisms

### Automatic Cleanup on Shutdown

The `cleanupBackgrounded()` method terminates all tracked background processes. This is the cleanup hook invoked when the executor is disposed or the MCP server shuts down [src/executor.ts:241-250]().

```typescript
cleanupBackgrounded(): void {
  for (const pid of this.#backgroundedPids) {
    try {
      // Kill process group on Unix to catch all children
      process.kill(isWin ? pid : -pid, "SIGTERM");
    } catch { /* already dead */ }
  }
  this.#backgroundedPids.clear();
}
```
Key behaviors:
- **Unix**: Uses negative PID (`-pid`) to kill the entire process group, preventing orphaned children [src/executor.ts:245]().
- **Windows**: Uses standard PID with `SIGTERM` [src/executor.ts:245]().
- **State**: Clears the tracking set after attempting all kills [src/executor.ts:248]().

Sources: [src/executor.ts:241-250]()

### Temporary Directory Lifecycle

Background processes skip temporary directory cleanup to prevent file-not-found errors if the daemon needs to access its source script or local assets [src/executor.ts:274-278](). On Windows, the system uses a specialized `cleanupTmpDir` function with retries to handle locked file handles from backgrounded processes [src/executor.ts:183-197]().

```typescript
// Skip tmpDir cleanup if process was backgrounded — it may still need files
if (!result.backgrounded) {
  cleanupTmpDir(tmpDir);
}
```
Sources: [src/executor.ts:274-278](), [src/executor.ts:183-197]()

---

## Language-Specific Implementation

### JavaScript/TypeScript Keep-Alive

For JavaScript and TypeScript, the system ensures the event loop remains active during the background phase. If a script doesn't have an active handle (like an HTTP server), it would exit immediately. The executor doesn't inject code directly into the user script, but relies on the user providing persistent handles (e.g., `setInterval` or `http.listen`) [src/executor.ts:23-36]().

### Shell Environment

Shell background processes (bash/zsh/pwsh) are particularly useful for long-running logs or tailing files. On Unix, the executor restores the parent `PATH` to ensure backgrounded shell tools can find their binaries [src/executor.ts:68-75]().

---

## Implementation Details

### Cross-Platform Process Killing (`killTree`)

The `killTree()` helper handles complex termination logic. On Windows, it uses `taskkill /F /T /PID` to ensure the entire tree (including the shell wrapper and the actual script) is terminated [src/executor.ts:166-170](). On Unix, it uses `process.kill(-pid, "SIGKILL")` to target the process group [src/executor.ts:171-176]().

Sources: [src/executor.ts:166-177]()

### Output Truncation and Hard Cap

Background processes are still subject to the `hardCapBytes` limit (default 100MB) [src/executor.ts:220](). If a process produces massive output before the timeout, it is killed via `killTree()` even if `background: true` was requested, to prevent memory exhaustion [src/executor.ts:328-336]().

```typescript
proc.stdout!.on("data", (chunk: Buffer) => {
  totalBytes += chunk.length;
  if (totalBytes <= this.#hardCapBytes) {
    stdoutChunks.push(chunk);
  } else if (!capExceeded) {
    capExceeded = true;
    killTree(proc); // Safety kill
  }
});
```
Sources: [src/executor.ts:328-336]()

### Script Naming Conventions

The executor uses specific extensions for temp scripts to ensure correct runtime behavior, which is critical for background processes that might be inspected by system tools [src/executor.ts:23-36]().

| Language | Extension | Note |
|----------|-----------|------|
| JavaScript | `.js` | |
| TypeScript | `.ts` | |
| Shell | `.sh` | No extension on Windows to avoid association popups [src/executor.ts:18-22]() |
| Python | `.py` | |

Sources: [src/executor.ts:23-36](), [src/executor.ts:39-52]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)

</details>



This document describes the `context-mode` command-line interface (CLI), which provides diagnostic, update, search, and hook dispatch capabilities. The CLI is platform-aware and uses the adapter system to provide consistent behavior across all supported platforms.

For information about the platform adapter system that the CLI uses, see [Platform Adapters](#6).

---

## CLI Architecture and Entry Point

The CLI entry point parses command-line arguments and dispatches to specific command handlers. If no command is specified, it starts the MCP server.

### Command Routing Diagram

```mermaid
graph TD
    Entry["CLI Entry Point<br/>cli.ts:182-225"]
    
    Entry -->|"args[0] === 'doctor'"| Doctor["doctor()<br/>cli.ts:404-697"]
    Entry -->|"args[0] === 'upgrade'"| Upgrade["upgrade()<br/>cli.ts:704-1051"]
    Entry -->|"args[0] === 'hook'"| Hook["hookDispatch()<br/>cli.ts:158-180"]
    Entry -->|"args[0] === 'index'"| Index["ContentStore.index()<br/>cli.ts:200"]
    Entry -->|"args[0] === 'search'"| Search["searchWithFallback()<br/>cli.ts:212"]
    Entry -->|"no args"| Server["import('./server.js')<br/>Start MCP server"]
    
    Doctor --> Detect["detectPlatform()<br/>adapters/detect.ts"]
    Upgrade --> Detect
    Hook --> HOOK_MAP["HOOK_MAP<br/>cli.ts:77-156"]
    
    Detect --> Adapter["getAdapter()<br/>Returns HookAdapter"]
```

**Sources:** [src/cli.ts:182-225](), [src/adapters/detect.ts:1-20]()

---

## Command Dispatch Mechanism

The CLI uses a simple argument-based dispatch with platform auto-detection:

| Command | Syntax | Handler Function | Source |
|---------|--------|------------------|----------------|
| `doctor` | `context-mode doctor` | `doctor()` | [src/cli.ts:404-697]() |
| `upgrade` | `context-mode upgrade` | `upgrade()` | [src/cli.ts:704-1051]() |
| `hook` | `context-mode hook <platform> <event>` | `hookDispatch()` | [src/cli.ts:158-180]() |
| `index` | `context-mode index <path>` | `ContentStore.addFile()` | [src/cli.ts:200-204]() |
| `search` | `context-mode search <query>` | `searchWithFallback()` | [src/cli.ts:210-221]() |
| `statusline` | `context-mode statusline` | `printStatusLine()` | [src/cli.ts:192]() |
| _(default)_ | `context-mode` | Server import | [src/cli.ts:227-233]() |

**Sources:** [src/cli.ts:182-225]()

---

## doctor Command: Diagnostic Pipeline

The `doctor` command runs a comprehensive diagnostic suite that validates runtime configuration, hook setup, FTS5 support, and version status. It is the primary tool for troubleshooting installation issues.

For details, see [doctor Command](#10.1).

### Diagnostic Flow

```mermaid
flowchart TD
    Start["doctor() invoked"]
    
    Start --> Detect["detectPlatform()<br/>cli.ts:408"]
    Detect --> Adapter["getAdapter()<br/>cli.ts:409"]
    
    Adapter --> Runtime["Runtime Detection<br/>detectRuntimes()<br/>cli.ts:425"]
    Runtime --> Available["getAvailableLanguages()<br/>cli.ts:426"]
    
    Available --> Server["Server initialization test<br/>cli.ts:474-499"]
    Server --> TestJS["Execute test JS code<br/>cli.ts:479-482"]
    
    TestJS --> Hooks["Validate hooks<br/>adapter.validateHooks()<br/>cli.ts:502-516"]
    Hooks --> FTS5["Test FTS5 / better-sqlite3<br/>cli.ts:544-570"]
    
    FTS5 --> Version["Version checks<br/>cli.ts:573-617"]
    Version --> Summary["Display summary<br/>cli.ts:683-696"]
```

**Sources:** [src/cli.ts:404-697]()

---

## upgrade Command: In-Place Update Mechanism

The `upgrade` command performs an in-place update by cloning the GitHub repository, building the source, and copying the new bundles into the current installation location. It also handles sibling MCP process termination to avoid file locks.

For details, see [upgrade Command](#10.2).

### Upgrade Pipeline

```mermaid
flowchart TD
    Start["upgrade() invoked"]
    
    Start --> Sibling["killSiblingMcpServers()<br/>cli.ts:730"]
    Sibling --> Clone["Clone GitHub repo<br/>cli.ts:743-754"]
    
    Clone --> Build["npm run build<br/>cli.ts:776-781"]
    Build --> CleanCache["sweepStaleMcpJson()<br/>cli.ts:786"]
    
    CleanCache --> Copy["Copy files in-place<br/>cli.ts:803-814"]
    Copy --> ProdDeps["npm install --production<br/>cli.ts:820-826"]
    
    ProdDeps --> EnsureDeps["ensure-deps.mjs<br/>cli.ts:840"]
    EnsureDeps --> Configure["adapter.configureAllHooks()<br/>cli.ts:986-991"]
    
    Configure --> Perms["adapter.setHookPermissions()<br/>cli.ts:995-1014"]
    Perms --> RunDoctor["Run doctor to verify<br/>cli.ts:1033-1050"]
```

**Sources:** [src/cli.ts:704-1051](), [src/util/sibling-mcp.ts:1-20]()

---

## hook Command: Hook Dispatch System

The `hook` command is invoked by platform hook configurations (like Claude Code's `preToolUse`) to dispatch to specific hook scripts. It handles cross-platform path normalization and stderr suppression.

For details, see [hook Command](#10.3).

### Stderr Suppression Strategy

The hook dispatch suppresses stderr to prevent native module (`better-sqlite3`) initialization messages from causing hook failures on platforms that interpret ANY stderr output as failure (e.g., Claude Code):

1. **Close stderr fd**: `closeSync(2)` closes file descriptor 2 [src/cli.ts:164]().
2. **Redirect to devNull**: `openSync(devNull, "w")` opens the OS null device, which acquires fd 2 [src/cli.ts:165]().
3. **Fallback**: If the above fails, it overrides `process.stderr.write` [src/cli.ts:167]().

**Sources:** [src/cli.ts:158-180]()

---

## Helper Functions

The CLI provides several utility functions used across commands:

| Function | Purpose | Returns | Source |
|----------|---------|---------|----------------|
| `toUnixPath(p)` | Converts Windows backslashes to forward slashes for Bash compatibility | `string` | [src/cli.ts:250-252]() |
| `getPluginRoot()` | Determines the plugin installation directory (handles `build/` vs root) | `string` | [src/cli.ts:254-262]() |
| `getLocalVersion()` | Reads version from `package.json` | `string` | [src/cli.ts:264-271]() |
| `fetchLatestVersion()` | Fetches latest version from npm registry | `Promise<string>` | [src/cli.ts:273-298]() |

**Sources:** [src/cli.ts:250-298]()

### Plugin Root Detection Logic

The `getPluginRoot()` function determines whether the CLI is running from the bundled version or the compiled version in the `build/` directory:

```mermaid
flowchart LR
    Start["getPluginRoot()"] --> GetDir["dirname(fileURLToPath(import.meta.url))"]
    GetDir --> Check{Ends with '/build'<br/>or '\\build'?}
    Check -->|Yes| Up["resolve(dir, '..')"]
    Check -->|No| Stay["dir"]
    Up --> Return["Return path"]
    Stay --> Return
```

**Sources:** [src/cli.ts:254-262]()

---

# Page: doctor Command

# doctor Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/platform-support.md](docs/platform-support.md)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/cli.ts](src/cli.ts)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)

</details>



The `doctor` command is a diagnostic utility that validates the entire context-mode installation, from language runtimes and server initialization to hook configuration, FTS5 availability, and platform-specific safety gates. It performs platform-aware validation using the adapter system to check platform-specific requirements.

For information about upgrading the installation based on doctor findings, see [10.2](). For general CLI command structure, see [10]().

---

## Purpose and Scope

The `doctor` command performs comprehensive diagnostic checks across seven categories: runtime detection, server initialization, hook configuration, FTS5 availability, Linux safety gates, and version status. It is non-destructive (read-only) and returns actionable feedback with pass/fail/warn statuses and suggested fixes.

**Primary use cases:**
- **Installation verification** — confirm all components are correctly installed after setup [src/cli.ts:246-248]().
- **Troubleshooting** — identify missing runtimes, broken hooks, or module issues [src/cli.ts:262-286]().
- **Pre-upgrade validation** — verify current state before running `upgrade` [src/cli.ts:8]().
- **Platform migration** — validate configuration when switching between platforms [src/cli.ts:70-71]().

The command is accessible via three methods:
1. **CLI**: `context-mode doctor` (standalone terminal execution) [src/cli.ts:7]().
2. **MCP tool**: `ctx_doctor` (invokable by AI agents).
3. **Slash command**: `/context-mode:ctx-doctor` (Claude Code only) [README.md:81]().

Sources: [src/cli.ts:1-15](), [src/cli.ts:246-260](), [README.md:81]()

---

## Diagnostic Pipeline Architecture

```mermaid
graph TB
    Entry["doctor() entry"]
    Detect["detectPlatform()"]
    Adapter["getAdapter(platform)"]
    
    Entry --> Detect
    Detect --> Adapter
    
    subgraph "Diagnostic Checks"
        LinuxGate["Linux Safety Gate<br/>(check /tmp permissions)"]
        R1["detectRuntimes()"]
        R2["getAvailableLanguages()"]
        R3["getRuntimeSummary()"]
        
        Server["PolyglotExecutor.execute()"]
        
        Hook1["adapter.validateHooks()"]
        Hook2["Check hooks/pretooluse.mjs exists"]
        Hook3["adapter.checkPluginRegistration()"]
        
        FTS["better-sqlite3 FTS5 test"]
        
        V1["getLocalVersion()"]
        V2["fetchLatestVersion()"]
        V3["adapter.getInstalledVersion()"]
    end
    
    Adapter --> LinuxGate
    LinuxGate --> R1
    R1 --> R2
    R2 --> R3
    
    R3 --> Server
    
    Server --> Hook1
    Hook1 --> Hook2
    Hook2 --> Hook3
    
    Hook3 --> FTS
    
    FTS --> V1
    V1 --> V2
    V2 --> V3
    
    V3 --> Report["Generate report + exit code"]
    
    Report --> Success["Exit 0: All critical checks pass"]
    Report --> Failure["Exit 1: criticalFails > 0"]
```

**Diagnostic Pipeline: doctor Command Execution Flow**

The pipeline follows a strict sequence: platform detection → runtime validation → server test → hook validation → FTS5 check → version comparison. Each check accumulates failures in a `criticalFails` counter [src/cli.ts:258-259](). Non-critical warnings (e.g., missing Bun runtime) do not increment the counter. The command exits with code 1 if any critical check fails [src/cli.ts:472]().

Sources: [src/cli.ts:246-472]()

---

## Platform Detection and Adapter Selection

The `doctor` command uses the adapter pattern to perform platform-specific validation. The detection phase runs before any diagnostics to determine the execution environment [src/cli.ts:249-257]().

```mermaid
graph LR
    Input["Environment variables<br/>CLAUDE_PROJECT_DIR<br/>GEMINI_CLI<br/>VSCODE_*"]
    
    Detect["detectPlatform()<br/>src/adapters/detect.ts"]
    
    Input --> Detect
    
    Detect --> Result["PlatformDetection{<br/>platform: string<br/>confidence: 'high'|'medium'|'low'<br/>reason: string<br/>}"]
    
    Result --> GetAdapter["getAdapter(platform)<br/>Returns HookAdapter"]
    
    subgraph "Adapter Methods Used"
        M1["adapter.name"]
        M2["adapter.validateHooks()"]
        M3["adapter.checkPluginRegistration()"]
        M4["adapter.getInstalledVersion()"]
    end
    
    GetAdapter --> M1
    GetAdapter --> M2
    GetAdapter --> M3
    GetAdapter --> M4
```

**Platform Detection Flow**

The detection result includes confidence level (high/medium/low) and reason string, both displayed in the diagnostic output header [src/cli.ts:260-262](). Low confidence indicates fallback to generic detection logic [src/adapters/detect.ts]().

Sources: [src/cli.ts:249-262](), [src/adapters/detect.ts]()

---

## Runtime Diagnostics

Runtime validation checks which programming language executables are available and assesses execution performance tier [src/cli.ts:264-309]().

| Check | Function | Critical | Output |
|-------|----------|----------|--------|
| **Runtime detection** | `detectRuntimes()` | No | Maps each language to runtime path or `null` [src/runtime.ts:46-73]() |
| **Available languages** | `getAvailableLanguages()` | Yes | Array of language names with available runtimes [src/runtime.ts:75-80]() |
| **Performance tier** | `hasBunRuntime()` | No | Boolean: true if Bun is available for JS/TS [src/runtime.ts:82-84]() |
| **Language coverage** | Percentage calculation | Yes | Fails if < 2 runtimes detected (18% of 11 languages) [src/cli.ts:277-280]() |

```mermaid
graph TB
    Start["detectRuntimes()"]
    
    Start --> Node["Check node/bun"]
    Start --> Python["Check python3/python"]
    Start --> Shell["Check bash/sh"]
    Start --> Ruby["Check ruby"]
    Start --> Go["Check go"]
    Start --> Rust["Check rustc/cargo"]
    Start --> PHP["Check php"]
    Start --> Perl["Check perl"]
    Start --> R["Check Rscript"]
    Start --> Elixir["Check elixir/mix"]
    
    Node --> Map["RuntimeMap{<br/>javascript: path|null<br/>typescript: path|null<br/>python: path|null<br/>shell: path|null<br/>ruby: path|null<br/>go: path|null<br/>rust: path|null<br/>php: path|null<br/>perl: path|null<br/>r: path|null<br/>elixir: path|null<br/>}"]
    
    Map --> Available["getAvailableLanguages(runtimes)"]
    
    Available --> Check["Check count"]
    
    Check --> Pass["count >= 2<br/>Status: INFO<br/>Message: '8/11 (73%)'"]
    Check --> Fail["count < 2<br/>Status: ERROR<br/>criticalFails++"]
    
    Map --> Bun["hasBunRuntime()"]
    Bun --> Fast["Bun available<br/>Status: SUCCESS<br/>'FAST - Bun detected'"]
    Bun --> Normal["Bun not available<br/>Status: WARN<br/>'NORMAL - Using Node.js'"]
```

**Runtime Detection and Validation Logic**

The language coverage check requires at least 2 runtimes (18% of 11 supported languages) to pass [src/cli.ts:277-280](). This ensures minimal functionality for code execution. The Bun detection only affects performance messaging—it does not cause critical failure [src/cli.ts:304-309]().

Sources: [src/cli.ts:264-309](), [src/runtime.ts:46-84]()

---

## Server Initialization Test

The server test validates that the MCP server can initialize and execute code. This is the first check that actually runs the execution engine [src/cli.ts:312-337]().

```mermaid
sequenceDiagram
    participant Doctor as doctor()
    participant Import as import("./executor.js")
    participant Exec as PolyglotExecutor
    participant Proc as subprocess (node/bun)
    
    Doctor->>Import: Dynamic import
    
    alt Module loads successfully
        Import-->>Doctor: { PolyglotExecutor }
        Doctor->>Exec: new PolyglotExecutor({ runtimes })
        Doctor->>Exec: execute({ language: "javascript", code: 'console.log("ok")' })
        Exec->>Proc: Spawn isolated process
        Proc-->>Exec: { exitCode: 0, stdout: "ok\n" }
        Exec-->>Doctor: result
        Doctor->>Doctor: Check exitCode === 0 && stdout.trim() === "ok"
        Doctor->>Doctor: SUCCESS: Server test PASS
    else Module not found
        Import-->>Doctor: Error: Cannot find module
        Doctor->>Doctor: WARN: Server test SKIP (restart needed)
    else Execution fails
        Exec-->>Doctor: exitCode !== 0 or stdout mismatch
        Doctor->>Doctor: ERROR: Server test FAIL<br/>criticalFails++
    end
```

**Server Test Execution Sequence**

The test attempts to dynamically import `./executor.js` and execute a trivial JavaScript snippet [src/cli.ts:317-328](). If the module is missing (common after npm installation before session restart), it logs a warning but does not fail critically [src/cli.ts:331-335](). Any other error (bad exit code, wrong output) increments `criticalFails` [src/cli.ts:329]().

Sources: [src/cli.ts:312-337]()

---

## Hook Validation

Hook validation is adapter-aware—each platform has different hook requirements and file locations [src/cli.ts:340-354]().

### Hook Configuration Check

```mermaid
graph TB
    Call["adapter.validateHooks(pluginRoot)"]
    
    Call --> Check1["Check hooks.json / settings.json"]
    Call --> Check2["Check hook script paths"]
    Call --> Check3["Check hook permissions"]
    
    Check1 --> Result1["ValidationResult{<br/>check: string<br/>status: 'pass'|'fail'<br/>message: string<br/>fix?: string<br/>}"]
    
    Result1 --> Loop["for each result"]
    
    Loop --> Pass["status === 'pass'<br/>SUCCESS log"]
    Loop --> Fail["status === 'fail'<br/>ERROR log + fix suggestion"]
```

**Hook Validation Result Processing**

The `validateHooks()` method returns an array of `ValidationResult` objects [src/cli.ts:342](). Failed checks display the fix suggestion but do not increment `criticalFails`—hook issues are non-critical because the MCP server can still function without them [src/cli.ts:349-354]().

Sources: [src/cli.ts:340-354](), [src/adapters/types.ts]()

### Hook Script Existence Check

After adapter validation, the command verifies that the physical hook script file exists on disk [src/cli.ts:357-367]():

| Path Checked | Purpose | Failure Action |
|--------------|---------|----------------|
| `hooks/pretooluse.mjs` | PreToolUse hook script | ERROR log (non-critical) [src/cli.ts:364]() |

This check validates the plugin installation integrity. If the file is missing, hooks cannot execute even if registered correctly in configuration [src/cli.ts:357-359]().

Sources: [src/cli.ts:357-367]()

### Plugin Registration Check

```mermaid
graph LR
    Call["adapter.checkPluginRegistration()"]
    
    subgraph "Platform-Specific Logic"
        CC["Claude Code:<br/>Check registry.json"]
        Gem["Gemini CLI:<br/>Check settings.json"]
        Codex["Codex CLI:<br/>Check config.toml"]
    end
    
    Call --> CC
    Call --> Gem
    Call --> Codex
    
    CC --> Result
    Gem --> Result
    Codex --> Result
    
    Result["RegistrationCheck{<br/>status: 'pass'|'warn'<br/>message: string<br/>}"]
```

Each adapter implements platform-specific registration detection [src/cli.ts:370-379](). For example, `CodexAdapter` checks if the plugin is enabled in the TOML configuration [src/adapters/codex/index.ts:200-203](). A `warn` status indicates the plugin is not installed but does not prevent MCP server usage.

Sources: [src/cli.ts:370-379](), [src/adapters/codex/index.ts:200-203]()

---

## FTS5 and better-sqlite3 Validation

The FTS5 check validates that the native `better-sqlite3` module can create FTS5 virtual tables and perform searches [src/cli.ts:382-408]().

```mermaid
graph TB
    Import["import('better-sqlite3')"]
    
    Import --> Create["Database(':memory:')"]
    Create --> Table["db.exec('CREATE VIRTUAL TABLE fts_test USING fts5(content)')"]
    Table --> Insert["db.exec('INSERT INTO fts_test(content) VALUES (hello world)')"]
    Insert --> Query["db.prepare('SELECT * FROM fts_test WHERE fts_test MATCH hello').get()"]
    
    Query --> Check["row?.content === 'hello world'"]
    
    Check --> Success["SUCCESS: FTS5 / better-sqlite3 PASS"]
    Check --> Unexpected["ERROR: Unexpected result<br/>criticalFails++"]
    
    Import --> NotFound["Error: Cannot find module"]
    NotFound --> Skip["WARN: FTS5 SKIP (restart needed)"]
```

**FTS5 In-Memory Test Sequence**

The test creates an in-memory database [src/cli.ts:388](). The virtual table creation validates that the SQLite build includes FTS5 extensions [src/cli.ts:390](). If the module is missing, it logs a warning but does not fail critically [src/cli.ts:402-406]().

Sources: [src/cli.ts:382-408]()

---

## Version Comparison

The doctor command compares three version numbers to determine update availability [src/cli.ts:411-456]():

```mermaid
graph TB
    Local["getLocalVersion()<br/>Read package.json from pluginRoot"]
    NPM["fetchLatestVersion()<br/>Query registry.npmjs.org/context-mode/latest"]
    Installed["adapter.getInstalledVersion()<br/>Platform-specific registry check"]
    
    Local --> V1["localVersion: string"]
    NPM --> V2["latestVersion: string | 'unknown'"]
    Installed --> V3["installedVersion: string | 'not installed'"]
```

**Version Check Decision Tree**

The `localVersion` refers to the MCP server package version [src/cli.ts:206-213](). The `installedVersion` refers to the platform-specific plugin version [src/cli.ts:447]().

Sources: [src/cli.ts:206-240](), [src/cli.ts:411-456]()

---

## Helper Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `getPluginRoot()` | Resolve plugin installation directory | `string` [src/cli.ts:196-204]() |
| `getLocalVersion()` | Read version from `package.json` | `string` [src/cli.ts:206-213]() |
| `fetchLatestVersion()` | Query npm registry via HTTPS | `Promise<string>` [src/cli.ts:215-240]() |

### Plugin Root Resolution

The function handles two deployment scenarios: (1) compiled TypeScript in `build/cli.js` → go up one level, (2) bundled `cli.bundle.mjs` at project root → stay in current directory [src/cli.ts:199-203]().

Sources: [src/cli.ts:196-204]()

---

## Exit Codes and Output Formatting

| Status | Color Function | Meaning |
|--------|---------------|---------|
| **SUCCESS** | `color.green()` | Check passed [src/cli.ts:18]() |
| **WARN** | `color.yellow()` | Non-critical issue |
| **ERROR** | `color.red()` | Critical failure |

Only three checks increment `criticalFails`: language coverage < 2 [src/cli.ts:278](), server test failure [src/cli.ts:329](), and FTS5 test failure [src/cli.ts:400]().

Sources: [src/cli.ts:258-472]()

---

# Page: upgrade Command

# upgrade Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/normalize-hooks.mjs](hooks/normalize-hooks.mjs)
- [scripts/heal-installed-plugins.mjs](scripts/heal-installed-plugins.mjs)
- [src/cli.ts](src/cli.ts)
- [tests/cli/upgrade-mcp-json-assertion.test.ts](tests/cli/upgrade-mcp-json-assertion.test.ts)
- [tests/cli/upgrade-plugin-json-assertion.test.ts](tests/cli/upgrade-plugin-json-assertion.test.ts)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)
- [tests/hooks/normalize-hooks-bun.test.ts](tests/hooks/normalize-hooks-bun.test.ts)
- [tests/hooks/post-upgrade-first-hook-fire.test.ts](tests/hooks/post-upgrade-first-hook-fire.test.ts)
- [tests/hooks/windows-hooks-normalization.test.ts](tests/hooks/windows-hooks-normalization.test.ts)
- [tests/util/cli-upgrade-verification.test.ts](tests/util/cli-upgrade-verification.test.ts)
- [tests/util/heal-installed-plugins.test.ts](tests/util/heal-installed-plugins.test.ts)

</details>



The `upgrade` command performs an in-place update of the `context-mode` plugin by cloning the latest version from GitHub, building it, and synchronizing files to the installation directory. This command is platform-aware, using adapters to configure hooks and settings for the specific AI coding assistant in use (Claude Code, Gemini CLI, VS Code Copilot, etc.). It also includes sophisticated "self-healing" logic to repair platform registries and ensure native dependencies like `better-sqlite3` are functional.

For diagnostic information about the current installation, see [doctor Command](#10.1). For hook configuration details, see [Hook System](#5).

---

## Purpose and Scope

The `upgrade` command serves four primary functions:

1.  **Plugin Update**: Clone the latest code from GitHub, build it, and replace the current installation.
2.  **Hook Configuration**: Set up platform-specific hooks and routing instructions using adapters.
3.  **Self-Healing**: Repair corrupted platform registries (e.g., `installed_plugins.json`) and sweep stale configuration files.
4.  **Verification**: Run diagnostics to ensure the upgrade and native bindings succeeded.

This command is invoked via `context-mode upgrade` or through platform-specific slash commands like `/context-mode:ctx-upgrade`.

**Sources**: [src/cli.ts:8-8](), [src/cli.ts:163-164](), [tests/cli/upgrade-verification.test.ts:39-50]()

---

## Upgrade Pipeline

The upgrade process follows an expanded pipeline that handles process management, building, file synchronization, registry healing, and verification.

### Natural Language to Code Entity Mapping: Upgrade Flow

| System Name | Code Entity / Function | File Path |
| :--- | :--- | :--- |
| **Platform Detection** | `detectPlatform()` | [src/adapters/detect.ts:70-70]() |
| **Sibling Kill** | `killSiblingMcpServers()` | [src/util/sibling-mcp.ts:45-45]() |
| **Registry Healing** | `healInstalledPlugins()` | [scripts/heal-installed-plugins.mjs:40-40]() |
| **Hook Normalization** | `normalizeHooksJsonOnly()` | [hooks/normalize-hooks.mjs:46-46]() |
| **ABI Repair** | `ensure-deps.mjs` | [src/cli.ts:141-142]() |

### Implementation Diagram

```mermaid
graph TB
    START["upgrade() entry point"] --> DET["detectPlatform()<br/>getAdapter()"]
    DET --> KILL["killSiblingMcpServers()<br/>Terminate background MCPs"]
    
    KILL --> STEP1["Step 1: Pull from GitHub<br/>git clone --depth 1"]
    
    STEP1 --> VER_CHK{"Version<br/>comparison"}
    VER_CHK -->|"Same version"| INFO1["Log: Already on latest"]
    VER_CHK -->|"New version"| INFO2["Log: Update available"]
    INFO1 --> STEP2
    INFO2 --> STEP2
    
    STEP2["Step 2: Build<br/>npm install<br/>npm run build"] --> STEP3["Step 3: Update in-place<br/>Copy items array<br/>sweepStaleMcpJson()"]
    
    STEP3 --> REGISTRY["adapter.updatePluginRegistry()<br/>healInstalledPlugins()"]
    REGISTRY --> DEPS["npm install --production<br/>ensure-deps.mjs (ABI repair)"]
    DEPS --> BIND_CHK{"Verify<br/>better_sqlite3.node"}
    
    BIND_CHK -->|"Missing"| FAIL["Throw Error<br/>(Loud failure)"]
    BIND_CHK -->|"Present"| GLOBAL["npm install -g<br/>Update global package"]
    
    GLOBAL --> STEP4["Step 4: Backup settings<br/>adapter.backupSettings()"]
    STEP4 --> STEP5["Step 5: Configure hooks<br/>adapter.configureAllHooks()"]
    STEP5 --> STEP6["Step 6: Set permissions<br/>chmod +x cli binaries"]
    
    STEP6 --> STEP7["Step 7: Run doctor<br/>Verify installation"]
    
    STEP7 --> END["Report changes<br/>Exit"]
```

**Sources**: [src/cli.ts:392-602](), [tests/cli/upgrade-verification.test.ts:121-133](), [tests/cli/upgrade-mcp-json-assertion.test.ts:49-55]()

---

## Sibling Process Management

To prevent file-locking issues and ensure that previous-version processes are not left running in the background, `upgrade` terminates sibling MCP servers before the build starts.

### Sibling Kill Logic

```mermaid
graph LR
    OWN["process.pid / ppid"] --> DISCOVER["discoverSiblingMcpPids()"]
    DISCOVER --> KILL["killSiblingMcpServers()"]
    KILL --> SUMMARY["Log: Terminated N sibling MCP server(s)"]
```

The discovery mechanism passes the current process ID and parent ID to avoid self-termination. This block is wrapped in a `try/catch` to ensure that missing system utilities (like `pgrep` or PowerShell) do not block the upgrade.

**Sources**: [src/cli.ts:45-45](), [src/util/sibling-mcp.ts:45-45]()

---

## File Synchronization and Cleanup

The upgrade performs an in-place update by copying specific files from the cloned repository. It also aggressively sweeps stale files that could cause boot-time failures.

### Items Array and MCP JSON Sweep

The `items` array defines which files are synchronized:
`["build", "src", "hooks", "skills", ".claude-plugin", "start.mjs", "server.bundle.mjs", "cli.bundle.mjs", "package.json"]`.

**CRITICAL**: As of Issue #609, the upgrade command **stops** writing `.mcp.json` and instead invokes `sweepStaleMcpJson` to remove residual configuration files from all per-version cache directories. This prevents Claude Code from loading stale paths on auto-update.

**Sources**: [src/cli.ts:110-111](), [tests/cli/upgrade-mcp-json-assertion.test.ts:11-18](), [tests/cli/upgrade-mcp-json-assertion.test.ts:49-55]()

---

## Hook Normalization and the First-Hook-Fire Gap

On Windows and Linux, the `upgrade` command must resolve the `${CLAUDE_PLUGIN_ROOT}` placeholder in `hooks/hooks.json` to absolute paths immediately after file copy. This is because platforms like Claude Code may fire a `SessionStart` or `PreToolUse` hook *before* the MCP server has a chance to boot and run its own normalization logic.

### Normalization Constraints
- **`normalizeHooksJsonOnly`**: A narrow helper used during upgrade to fix `hooks/hooks.json` without touching `plugin.json`.
- **Portable `plugin.json`**: The upgrade intentionally leaves `plugin.json` in its portable `${CLAUDE_PLUGIN_ROOT}` form to allow Claude Code's native plugin manager to handle version transitions.

**Sources**: [hooks/normalize-hooks.mjs:165-182](), [tests/hooks/post-upgrade-first-hook-fire.test.ts:124-139](), [tests/hooks/post-upgrade-first-hook-fire.test.ts:170-187]()

---

## Registry Healing and Consistency Checks

For platforms like Claude Code, the upgrade command repairs the `installed_plugins.json` and `settings.json` files to recover from "poisoned" states where the plugin might be silently disabled.

### Registry Verification Logic

```mermaid
graph TD
    UP["updatePluginRegistry()"] --> READ["Read installed_plugins.json"]
    READ --> HEAL["healInstalledPlugins()"]
    HEAL --> SWEEP["sweepStaleMcpJson()"]
    SWEEP --> ASSERT["Assert Registry Consistency"]
    ASSERT -->|"Mismatch"| ERR["Throw: Plugin manifest drift"]
    ASSERT -->|"Match"| OK["Continue Upgrade"]
```

### Heal Layers

| Heal Layer | Target File | Action |
| :--- | :--- | :--- |
| **HEAL 3** | `installed_plugins.json` | Syncs `entry.version` with the actual cache directory `plugin.json`. |
| **HEAL 4** | `installed_plugins.json` | Restores `enabledPlugins[key]` if it was emptied or missing. |
| **HEAL 5** | `settings.json` | Ensures the plugin is marked as enabled in the primary user settings. |

**Sources**: [scripts/heal-installed-plugins.mjs:71-118](), [scripts/heal-installed-plugins.mjs:146-181](), [tests/cli/upgrade-verification.test.ts:142-155]()

---

## Native ABI Verification

A critical step in the upgrade pipeline is verifying the `better-sqlite3` native binding. After `npm install --production` and the `ensure-deps.mjs` ABI repair step, the `upgrade` function asserts the existence of the native addon to prevent runtime crashes.

### Verification Step
The upgrade command invokes `detectWindowsVsYear` and `ensure-deps.mjs` to rebuild or repair native addons. It then performs a registry consistency check and verifies that the `better-sqlite3` binary is compatible with the current Node.js ABI.

**Sources**: [src/cli.ts:132-150](), [scripts/heal-better-sqlite3.mjs:51-51]()

---

## Verification with Doctor

After completing configuration, the upgrade runs the `doctor` command to verify the installation. It uses a fallback strategy to find the CLI executable:

```typescript
const cliBundlePath = resolve(pluginRoot, "cli.bundle.mjs");
const cliBuildPath = resolve(pluginRoot, "build", "cli.js");
const cliPath = existsSync(cliBundlePath) ? cliBundlePath : cliBuildPath;
```

**Sources**: [src/cli.ts:123-130](), [tests/core/cli.test.ts:123-130]()

---

## Error Handling and Recovery

The upgrade command implements "fail-loud" for critical dependencies but "fail-soft" for non-critical steps.

| Failure Point | Severity | Behavior |
| :--- | :--- | :--- |
| GitHub Clone | Low | Log error, skip build, continue to repair hooks/settings. |
| Registry Drift | High | **Abort upgrade**, log error "Plugin manifest drift". |
| `plugin.json` Mismatch | High | **Abort upgrade**, log error "Refusing to bump registry". |
| Sibling Kill | Low | Log warning, continue (wrapped in try/catch). |

**Sources**: [tests/cli/upgrade-verification.test.ts:106-111](), [tests/cli/upgrade-plugin-json-assertion.test.ts:54-68]()

---

# Page: hook Command

# hook Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks/pretooluse.mjs](hooks/pretooluse.mjs)
- [hooks/sessionstart.mjs](hooks/sessionstart.mjs)
- [src/cli.ts](src/cli.ts)
- [tests/core/cli.test.ts](tests/core/cli.test.ts)

</details>



## Purpose and Scope

The `hook` command is a CLI dispatcher that routes platform-specific hook events to their corresponding JavaScript hook scripts. It is invoked by AI platform hook configurations (e.g., Claude Code's `settings.json`, Gemini CLI's hook config) and serves as the entry point for all hook lifecycle events.

This command handles **hook script dispatch only**. For information about the actual hook implementations and their logic, see [PreToolUse Hook](#5.2), [PostToolUse Hook and Event Extraction](#5.3), [PreCompact Hook and Snapshot Building](#5.4), and [SessionStart Hook](#5.5). For platform-specific hook configurations, see [Platform Adapters](#6).

**Sources:** [src/cli.ts:9-9](), [src/cli.ts:74-75]()

---

## Command Format

The hook command follows this syntax:

```bash
context-mode hook <platform> <event>
```

**Parameters:**
- `<platform>`: Platform identifier (e.g., `claude-code`, `gemini-cli`, `vscode-copilot`, `cursor`, `codex`, `antigravity-cli`)
- `<event>`: Hook event name (e.g., `pretooluse`, `posttooluse`, `precompact`, `sessionstart`, `stop`)

**Example Invocations:**

```bash
# Claude Code PreToolUse hook
context-mode hook claude-code pretooluse

# Antigravity CLI PostToolUse hook
context-mode hook antigravity-cli posttooluse

# VS Code Copilot SessionStart hook
context-mode hook vscode-copilot sessionstart
```

The command reads JSON input from stdin (the hook payload sent by the platform) and dynamically imports the appropriate hook script, which then processes the input and writes the response to stdout.

**Sources:** [src/cli.ts:9-9](), [src/cli.ts:158-185]()

---

## Hook Map Architecture

### HOOK_MAP Structure

The `HOOK_MAP` is a nested record that maps `platform → event → script_path`. It serves as the single source of truth for hook routing across 11+ platforms that use the JSON stdin/stdout paradigm.

```typescript
// src/cli.ts:77-156
const HOOK_MAP: Record<string, Record<string, string>> = {
  "claude-code": {
    pretooluse: "hooks/pretooluse.mjs",
    posttooluse: "hooks/posttooluse.mjs",
    precompact: "hooks/precompact.mjs",
    sessionstart: "hooks/sessionstart.mjs",
    userpromptsubmit: "hooks/userpromptsubmit.mjs",
    stop: "hooks/stop.mjs",
  },
  "antigravity-cli": {
    pretooluse: "hooks/antigravity-cli/pretooluse.mjs",
    posttooluse: "hooks/antigravity-cli/posttooluse.mjs",
    stop: "hooks/antigravity-cli/stop.mjs",
  },
  "kimi": {
    pretooluse: "hooks/kimi/pretooluse.mjs",
    posttooluse: "hooks/kimi/posttooluse.mjs",
    precompact: "hooks/kimi/precompact.mjs",
    sessionstart: "hooks/kimi/sessionstart.mjs",
    sessionend: "hooks/kimi/sessionend.mjs",
    userpromptsubmit: "hooks/kimi/userpromptsubmit.mjs",
    stop: "hooks/kimi/stop.mjs",
  },
  // ... maps for gemini-cli, vscode-copilot, cursor, codex, kiro, jetbrains-copilot, copilot-cli, qwen-code
};
```

**Sources:** [src/cli.ts:77-156]()

---

### Platform Hook Coverage

The following table shows hook event mapping for major platforms supported via the CLI dispatcher:

| Platform | pretooluse / beforetool | posttooluse / aftertool | precompact / precompress | sessionstart | stop / sessionend |
|----------|------------------------|-------------------------|--------------------------|--------------|-------------------|
| **Claude Code** | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Gemini CLI** | ✓ (beforetool) | ✓ (aftertool) | ✓ (precompress) | ✓ | ✗ |
| **Kimi** | ✓ | ✓ | ✓ | ✓ | ✓ |
| **Antigravity CLI** | ✓ | ✓ | ✗ | ✗ | ✓ |
| **Cursor** | ✓ | ✓ | ✗ | ✓ | ✓ |
| **Copilot CLI** | ✓ | ✓ | ✓ | ✓ | ✓ |

**Sources:** [src/cli.ts:77-156]()

---

## Hook Dispatch Flow

### Dispatch Implementation

```mermaid
sequenceDiagram
    participant Platform as "AI Platform<br/>(Claude/Gemini/etc)"
    participant CLI as "context-mode CLI<br/>hookDispatch()"
    participant FD as "File Descriptor 2<br/>(stderr)"
    participant HookScript as "Hook Script<br/>(pretooluse.mjs)"
    
    Platform->>CLI: "context-mode hook claude-code pretooluse"
    Platform->>CLI: "JSON payload via stdin"
    
    Note over CLI,FD: Stderr Suppression (lines 163-166)
    CLI->>FD: closeSync(2)
    CLI->>FD: openSync(devNull, 'w')<br/>Redirects fd 2 to /dev/null or NUL
    
    Note over CLI: Lookup in HOOK_MAP
    CLI->>CLI: "scriptPath = HOOK_MAP[platform][event]"
    
    alt Missing Hook (Fail Open)
        CLI->>CLI: "No scriptPath found"
        CLI->>Platform: "exit(0)"
    else Hook Found
        Note over CLI,HookScript: Dynamic Import
        CLI->>HookScript: "await import(scriptPath)"
        HookScript->>Platform: "JSON response via stdout"
    end
```

**Sources:** [src/cli.ts:158-185](), [tests/core/cli.test.ts:21-45]()

---

### Code Walkthrough

The `hookDispatch` function performs three critical steps:

#### 1. Stderr Suppression (Cross-Platform)

```typescript
// src/cli.ts:158-168
async function hookDispatch(platform: string, event: string): Promise<void> {
  try {
    closeSync(2);
    openSync(devNull, "w"); // Acquires fd 2 (lowest available)
  } catch {
    // Fallback if fd operations fail
  }
  // ...
}
```

**Why This is Necessary:**
- Native C++ modules like `better-sqlite3` write directly to file descriptor 2 during initialization, bypassing Node.js `process.stderr` [src/cli.ts:159-160]().
- Platforms like Claude Code interpret **ANY** stderr output as hook failure, which would brick the agent [src/cli.ts:161-161]().
- `os.devNull` ensures cross-platform compatibility for `/dev/null` (Unix) or `\\.\NUL` (Windows) [src/cli.ts:162-162]().

**Sources:** [src/cli.ts:158-168]()

---

#### 2. Fail-Open Logic for Unknown Hooks

To prevent "version-skew bricking," the dispatcher implements a fail-open strategy. If a platform invokes a hook that context-mode does not yet support (or if an older global binary is running against a newer adapter's config), the CLI must exit with code `0`.

```typescript
// src/cli.ts:170-176
const scriptPath = HOOK_MAP[platform]?.[event];
if (!scriptPath) {
  // Fail OPEN: do not block the host platform's tool call if we don't have a hook
  process.exit(0);
}
```

A non-zero exit with empty stdout would cause platforms like GitHub Copilot CLI to deny the tool call with "Denied by preToolUse hook (hook errored)" [tests/core/cli.test.ts:21-26]().

**Sources:** [src/cli.ts:170-176](), [tests/core/cli.test.ts:21-45]()

---

#### 3. Dynamic Script Execution

The CLI resolves the plugin root and uses dynamic `import()` to execute the hook script. This ensures that the CLI bundle itself remains lightweight and only loads the logic required for the specific event.

```typescript
// src/cli.ts:178-184
const pluginRoot = getPluginRoot();
const fullPath = join(pluginRoot, scriptPath);
if (!existsSync(fullPath)) {
  process.exit(0); // Fail open if script file is missing
}
await import(pathToFileURL(fullPath).href);
```

**Sources:** [src/cli.ts:178-184]()

---

## Hook Resilience and Self-Healing

While `hookDispatch` is the entry point, the individual hook scripts (like `pretooluse.mjs` and `sessionstart.mjs`) contain significant self-healing logic to maintain system integrity.

### Claude Code Self-Healing
The `pretooluse.mjs` and `sessionstart.mjs` hooks for Claude Code perform several maintenance tasks:
- **Directory Normalization**: If the current directory name doesn't match the version in `package.json`, they copy files to the correct versioned directory [hooks/pretooluse.mjs:57-62]().
- **Registry Repair**: They update `installed_plugins.json` to point to the correct `installPath` [hooks/pretooluse.mjs:87-99]().
- **Shell Snapshot Healing**: They repair broken `PATH` exports in Claude Code's `shell-snapshots` that might point to deleted plugin cache versions after an upgrade [hooks/sessionstart.mjs:114-164]().

### Crash Resilience
All hooks are wrapped in `runHook` from `run-hook.mjs`. This wrapper provides:
- **Dynamic Module Loading**: Prevents hard-fails if a dependency is missing [hooks/sessionstart.mjs:17-19]().
- **Error Capture**: Redirects hook errors to `~/.claude/context-mode/hook-errors.log` [hooks/sessionstart.mjs:19-19]().

**Sources:** [hooks/pretooluse.mjs:45-104](), [hooks/sessionstart.mjs:114-164](), [hooks/sessionstart.mjs:17-20]()

---

## Summary

The `hook` command is a robust dispatcher designed for high availability:

1.  **Isolation**: Suppresses native stderr to prevent platform-side hook rejection [src/cli.ts:159-166]().
2.  **Fail-Open Strategy**: Exits with `0` for unmapped platforms or events to avoid bricking the host agent [src/cli.ts:170-176]().
3.  **Unified Mapping**: Centralizes 11+ platforms into a single `HOOK_MAP` structure [src/cli.ts:77-156]().
4.  **Bootstrapping**: Acts as the reliable entry point for self-healing logic that repairs the plugin environment during normal tool use [hooks/pretooluse.mjs:9-10]().

**Sources:** [src/cli.ts:158-185](), [tests/core/cli.test.ts:21-45](), [hooks/pretooluse.mjs:1-10]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/update-stats.yml](.github/workflows/update-stats.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide covers the architecture, build system, testing strategy, and local development workflow for contributing to context-mode. It assumes you are a developer who wants to understand the codebase structure, make changes, and submit pull requests.

For platform-specific configuration details, see [Platform Adapters](#6). For understanding the runtime system, see [Hook System](#5) and [Session Management](#7).

---

## Architecture Overview

context-mode uses a **flat `src/` structure** to minimize import path complexity. The codebase is organized into single-responsibility modules rather than deeply nested directories.

### Directory Structure

```mermaid
graph TB
    subgraph "Source Code (TypeScript)"
        SERVER["server.ts<br/>MCP server<br/>Tool handlers"]
        STORE["store.ts<br/>ContentStore class<br/>FTS5 + chunking"]
        EXECUTOR["executor.ts<br/>PolyglotExecutor class<br/>12 languages"]
        SECURITY["security.ts<br/>SecurityFirewall class<br/>Deny/allow rules"]
        RUNTIME["runtime.ts<br/>detectRuntime()<br/>detectLanguage()"]
        TRUNCATE["truncate.ts<br/>smartTruncate()<br/>Output budget"]
        CLI["cli.ts<br/>doctor/upgrade/hook<br/>CLI commands"]
        TYPES["types.ts<br/>Shared interfaces"]
        DBBASE["db-base.ts<br/>SQLiteBase<br/>Shared DB logic"]
        
        subgraph "session/"
            SESSIONDB["db.ts<br/>SessionDB class<br/>Persistent storage"]
            EXTRACT["extract.ts<br/>extractEvents()<br/>13 categories"]
            SNAPSHOT["snapshot.ts<br/>buildResumeSnapshot()<br/>Priority tiers"]
        end
        
        subgraph "adapters/"
            ADAPTERTYPES["types.ts<br/>HookAdapter interface"]
            DETECT["detect.ts<br/>detectPlatform()"]
            CLAUDE["claude-code/<br/>ClaudeCodeAdapter"]
            GEMINI["gemini-cli/<br/>GeminiCLIAdapter"]
            VSCODE["vscode-copilot/<br/>VSCodeCopilotAdapter"]
            OPENCODE["opencode/<br/>OpenCodeAdapter"]
            CODEX["codex/<br/>CodexAdapter"]
        end
    end
    
    subgraph "Hooks (Plain JavaScript)"
        PRETOOL["pretooluse.mjs<br/>Tool routing"]
        POSTTOOL["posttooluse.mjs<br/>Event capture"]
        PRECOMPACT["precompact.mjs<br/>Snapshot generation"]
        SESSIONSTART["sessionstart.mjs<br/>Session lifecycle"]
        HELPERS["session-helpers.mjs<br/>Shared utilities"]
        ROUTING["routing-block.mjs<br/>ROUTING_BLOCK constant"]
    end
    
    subgraph "Build Outputs"
        BUILD["build/<br/>tsc compiled JS"]
        BUNDLE["server.bundle.mjs<br/>cli.bundle.mjs<br/>esbuild minified"]
        START["start.mjs<br/>Entrypoint loader"]
    end
    
    SERVER --> STORE
    SERVER --> EXECUTOR
    SERVER --> SECURITY
    SERVER --> SESSIONDB
    CLI --> DETECT
    CLI --> ADAPTERTYPES
    EXECUTOR --> RUNTIME
    STORE --> DBBASE
    SESSIONDB --> DBBASE
    
    PRETOOL --> ROUTING
    POSTTOOL --> HELPERS
    POSTTOOL --> EXTRACT
    PRECOMPACT --> HELPERS
    PRECOMPACT --> SNAPSHOT
    SESSIONSTART --> HELPERS
    
    SERVER -.->|tsc| BUILD
    SERVER -.->|esbuild| BUNDLE
    START -.->|loads| BUNDLE
    START -.->|fallback| BUILD
```

**Sources:** [CONTRIBUTING.md:15-49](), [package.json:38-50]()

### Dual-Database Architecture

The system maintains two SQLite databases with distinct lifecycles. Both are built on `SQLiteBase` [src/db-base.ts:24-30]() and are multi-writer-safe [CONTRIBUTING.md:83-86]().

| Database | Location | Lifecycle | Purpose |
|----------|----------|-----------|---------|
| **SessionDB** | `~/.claude/context-mode/sessions/<hash>.db` | Persistent, per-project | Event storage, resume snapshots |
| **ContentStore** | `/tmp/context-mode-<PID>.db` | Ephemeral, per-process | FTS5 search index, tool outputs |

```mermaid
sequenceDiagram
    participant Hook as "Hook (.mjs)"
    participant SessionDB as "SessionDB<br/>(persistent)"
    participant Server as "MCP Server"
    participant ContentStore as "ContentStore<br/>(ephemeral)"
    
    Note over Hook,ContentStore: PostToolUse Hook
    Hook->>SessionDB: INSERT event (real-time)
    Note over Hook: [src/session/db.ts:108-115]()
    
    Note over Hook,ContentStore: PreCompact Hook
    SessionDB->>Hook: getSessionEvents()
    Hook->>Hook: buildResumeSnapshot()
    Hook->>SessionDB: Store in session_resume
    Note over Hook: [src/session/snapshot.ts:32-45]()
    
    Note over Hook,ContentStore: SessionStart Hook
    SessionDB->>Hook: Read events
    Hook->>Hook: buildSessionDirective()
    Hook->>Server: Write session-events.md
    Server->>ContentStore: Auto-index on getStore()
    Server->>Server: Delete markdown file
    Note over Server: [src/server.ts:310-335]()
    
    Note over Hook,ContentStore: Tool Execution
    Server->>ContentStore: index() - Store tool outputs
    Note over Server: [src/store.ts:152-160]()
    
    Note over Hook,ContentStore: Process Exit
    ContentStore->>ContentStore: /tmp/context-mode-PID.db deleted
    SessionDB->>SessionDB: Persists across sessions
```

**Sources:** [CONTRIBUTING.md:58-81](), [src/session/db.ts:1-40](), [src/store.ts:1-35](), [src/db-base.ts:24-50]()

---

## Build System and Bundling

The build system produces compiled JavaScript for development and minified bundles for production.

### Build Pipeline

```mermaid
graph LR
    subgraph "Source"
        SRC["src/**/*.ts<br/>TypeScript source"]
    end
    
    subgraph "Compilation (tsc)"
        TSC["npm run build<br/>tsc compiles"]
        BUILD["build/<br/>server.js<br/>cli.js<br/>session/<br/>adapters/"]
    end
    
    subgraph "Bundling (esbuild)"
        BUNDLE["npm run bundle<br/>esbuild minifies"]
        BUNDLED["server.bundle.mjs<br/>cli.bundle.mjs<br/>Single-file outputs"]
    end
    
    subgraph "Distribution"
        PKG["package.json<br/>files: ['build', 'hooks',<br/>bundles, configs]"]
        NPM["npm Registry"]
    end
    
    SRC --> TSC
    TSC --> BUILD
    
    SRC --> BUNDLE
    BUNDLE --> BUNDLED
    
    BUILD --> PKG
    BUNDLED --> PKG
    PKG --> NPM
```

**Build Scripts:**

| Script | Command | Output |
|--------|---------|--------|
| `npm run build` | `tsc && chmod +x build/cli.js` | [build/]() directory |
| `npm run bundle` | `esbuild src/server.ts --bundle --minify` | [server.bundle.mjs]() |
| `npm run prepublishOnly` | Runs `build` before publishing | Auto-runs on `npm publish` |

**Sources:** [package.json:38-54](), [CONTRIBUTING.md:51-56]()

### Entrypoint Loading (start.mjs)

The [start.mjs]() file implements a **bundle-first fallback strategy**: it attempts to load `server.bundle.mjs` first, falling back to `build/server.js` if the bundle is missing [CONTRIBUTING.md:51-56]().

**Critical Development Pitfall:**
The bundle has higher precedence. To test changes in `src/`, you must delete the bundles:
```bash
rm server.bundle.mjs cli.bundle.mjs
```

**Sources:** [CONTRIBUTING.md:53-56]()

---

## Testing Strategy

context-mode follows **Test-Driven Development (TDD)** with cross-platform CI verification.

### TDD Workflow

PRs are strongly preferred over issues and should follow a Red-Green-Refactor pattern [.github/ISSUE_TEMPLATE/bug_report.yml:13-23]().

1. **RED** — Write a failing test in `vitest`.
2. **GREEN** — Write minimum code to pass.
3. **Refactor** — Clean up while tests stay green.

For details, see [Testing Strategy](#11.3).

**Sources:** [CONTRIBUTING.md:5-9](), [.github/PULL_REQUEST_TEMPLATE.md:29-37]()

### CI Automation

CI runs on **Ubuntu, macOS, and Windows** for every PR to ensure cross-platform stability [.github/PULL_REQUEST_TEMPLATE.md:38-49]().

**Sources:** [.github/workflows/update-stats.yml:1-15](), [.github/PULL_REQUEST_TEMPLATE.md:38-49]()

---

## Local Development Setup

Contributors should use a symlink strategy to link their local clone to the AI agent's plugin cache. This avoids manual configuration reverts on session restart [CONTRIBUTING.md:104-129]().

For detailed setup instructions, including the `ctx-debug.sh` diagnostic script, see [Local Development Setup](#11.4).

**Sources:** [CONTRIBUTING.md:93-132]()

---

## Contributing Guidelines

The project is licensed under the Elastic License 2.0 (ELv2) [CONTRIBUTING.md:1-3]().

**Key Rules:**
- PRs are preferred over issues [.github/ISSUE_TEMPLATE/bug_report.yml:13-15]().
- Run the debug script `bash scripts/ctx-debug.sh` before reporting bugs [.github/ISSUE_TEMPLATE/bug_report.yml:76-85]().
- Target the `next` branch for new features [.github/PULL_REQUEST_TEMPLATE.md:36]().

For the full process, see [Contributing Guidelines](#11.5).

**Sources:** [CONTRIBUTING.md:1-10](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-30]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/update-stats.yml](.github/workflows/update-stats.yml)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)

</details>



This document explains the core architectural decisions, file organization, and data flow patterns in context-mode. It covers the flat `src/` structure, the dual-database design (persistent SessionDB vs ephemeral ContentStore), the adapter pattern, and the three hook paradigms that enable context protection and session continuity.

---

## Source Code Organization

context-mode uses a **flat `src/` directory structure** with subsystem directories only for adapters and session management. This architectural decision prioritizes discoverability and reduces navigation depth for developers using AI agents.

```
src/
├── server.ts          # MCP server entry point, tool handlers, auto-indexing
├── store.ts           # ContentStore (FTS5) — ephemeral index, search, chunking
├── executor.ts        # Polyglot code executor (12 languages)
├── security.ts        # Permission enforcement (deny/allow rules)
├── runtime.ts         # Runtime detection (Node, Bun, Python, etc.)
├── db-base.ts         # SQLite base class (shared by store + session)
├── truncate.ts        # Smart output truncation
├── cli.ts             # CLI commands (setup, doctor)
├── types.ts           # Shared type definitions
├── session/
│   ├── db.ts          # SessionDB — persistent event storage
│   ├── extract.ts     # Event extractors for PostToolUse hook
│   └── snapshot.ts    # Resume snapshot builder (priority tiers)
└── adapters/
    ├── types.ts       # HookAdapter interface, RoutingInstructionsConfig
    ├── detect.ts      # Platform detection via env vars
    ├── claude-code/   # Claude Code adapter
    ├── gemini-cli/    # Gemini CLI adapter
    ├── opencode/      # OpenCode adapter
    ├── codex/         # Codex CLI adapter
    └── vscode-copilot/ # VS Code Copilot adapter
```

**Key architectural rationale:**

| Decision | Rationale |
|----------|-----------|
| Flat structure | Reduces import path complexity; most files are <500 LOC [CONTRIBUTING.md:15-29]() |
| No `lib/` or `utils/` | Forces explicit naming; avoids "utility dumping ground" anti-pattern [CONTRIBUTING.md:15-29]() |
| Subsystems only for cohesion | `session/` and `adapters/` have clear boundaries and minimal cross-dependencies [CONTRIBUTING.md:30-46]() |
| Single `types.ts` | Shared types in one place; subsystems define local types inline [CONTRIBUTING.md:29]() |

**Sources:** [CONTRIBUTING.md:14-49](), [package.json:85]()

---

## Dual-Database Architecture

### System Diagram: Database Lifecycle and Ownership

```mermaid
graph TB
    subgraph "Process Lifecycle"
        START["MCP Server Start<br/>(start.mjs → server.ts)"]
        STOP["Process Exit<br/>(SIGTERM/SIGINT)"]
    end
    
    subgraph "Ephemeral Storage"
        TMPDB[("ContentStore<br/>/tmp/context-mode-{PID}.db<br/>FTS5 + BM25")]
        AUTOINDEX["Auto-indexing<br/>session-events.md"]
    end
    
    subgraph "Persistent Storage"
        SESSDB[("SessionDB<br/>~/.claude/context-mode/sessions/{hash}.db")]
        EVENTS["events table<br/>13 categories, P1-P4"]
        RESUME["session_resume table<br/>XML snapshots"]
    end
    
    subgraph "Hook Access Patterns"
        PRETOOL["PreToolUse Hook<br/>(no DB access)"]
        POSTTOOL["PostToolUse Hook<br/>captures events"]
        PRECOMP["PreCompact Hook<br/>builds snapshots"]
        SESSSTART["SessionStart Hook<br/>reads SessionDB"]
    end
    
    START --> TMPDB
    START --> SESSDB
    
    TMPDB -.->|"deleted on exit"| STOP
    SESSDB -.->|"persists forever"| SESSDB
    
    SESSSTART --> SESSDB
    SESSSTART -->|"writes markdown"| AUTOINDEX
    AUTOINDEX -->|"auto-indexed into"| TMPDB
    
    POSTTOOL -->|"insertEvent"| EVENTS
    PRECOMP -->|"read events"| EVENTS
    PRECOMP -->|"write snapshot"| RESUME
    
    EVENTS --> SESSDB
    RESUME --> SESSDB
```

**Sources:** [CONTRIBUTING.md:58-81](), [src/session/db.ts:31-33]()

### ContentStore (Ephemeral)

The `ContentStore` ([src/store.ts]()) manages an in-memory FTS5 database that **dies with the process**. It stores indexed content from tool outputs and supports multi-layer search (Porter, Trigram, Fuzzy).

| Aspect | Implementation |
|--------|----------------|
| **Location** | `/tmp/context-mode-{PID}.db` [CONTRIBUTING.md:67]() |
| **Lifecycle** | Created on MCP start, deleted when process exits [CONTRIBUTING.md:70]() |
| **Search** | FTS5 full-text search index for tool outputs [CONTRIBUTING.md:68]() |
| **Auto-indexing** | Automatically indexes session events file written by `SessionStart` hook [CONTRIBUTING.md:69]() |

**Sources:** [CONTRIBUTING.md:67-71]()

### SessionDB (Persistent)

The `SessionDB` ([src/session/db.ts]()) manages a **persistent SQLite database per project** that survives process restarts and context compactions.

| Aspect | Implementation |
|--------|----------------|
| **Location** | `~/.claude/context-mode/sessions/<hash>.db` [CONTRIBUTING.md:62]() |
| **Lifecycle** | Persistent across sessions and compactions [CONTRIBUTING.md:63-65]() |
| **Multi-writer** | Safe for multiple processes via `withRetry()` and `busy_timeout` [CONTRIBUTING.md:83-85]() |
| **Purpose** | Durable event log for session continuity [CONTRIBUTING.md:31]() |

**Multi-writer contract:** Both `SessionDB` and `ContentStore` are multi-writer-safe. Write contention is handled by `withRetry()` on top of SQLite's built-in `busy_timeout` (30000ms).

**Sources:** [CONTRIBUTING.md:60-65](), [CONTRIBUTING.md:83-86]()

---

## Hook Integration Paradigms

The architecture supports 17+ platforms across three distinct hook paradigms:

1.  **JSON stdin/stdout**: Used by Claude Code, Gemini CLI, and Cursor. Hooks are standalone scripts that communicate via standard streams. [package.json:63]()
2.  **TS Plugin**: Used by OpenCode, KiloCode, and OpenClaw. Hooks run in-process as part of a TypeScript plugin. [package.json:51-55]()
3.  **MCP-only**: Used by Antigravity and Zed. Routing and lifecycle management are handled via tool-based redirection and AGENTS.md instructions. [package.json:43-49]()

### System Diagram: Hook-to-Code Entity Mapping

```mermaid
graph LR
    subgraph "Hook Files (Plain JS)"
        PTU["hooks/pretooluse.mjs<br/>enforceSecurityPolicy()"]
        POTU["hooks/posttooluse.mjs<br/>extractEvents()"]
        PC["hooks/precompact.mjs<br/>buildResumeSnapshot()"]
        SS["hooks/sessionstart.mjs<br/>lifecycle()"]
    end
    
    subgraph "Compiled TypeScript Entities"
        SESSDB["src/session/db.ts<br/>SessionDB class"]
        EXTRACT["src/session/extract.ts<br/>extractEvent()"]
        SNAPSHOT["src/session/snapshot.ts<br/>buildResumeSnapshot()"]
        SEC["src/security.ts<br/>SecurityFirewall logic"]
    end
    
    PTU --> SEC
    
    POTU --> EXTRACT
    POTU --> SESSDB
    
    PC --> SNAPSHOT
    PC --> SESSDB
    
    SS --> SESSDB
```

**Sources:** [CONTRIBUTING.md:30-46](), [CONTRIBUTING.md:58-69](), [package.json:85]()

---

## Platform Abstraction Layer

The `HookAdapter` interface ([src/adapters/types.ts]()) abstracts platform-specific behaviors. Platform detection identifies the environment via environment variables and filesystem markers.

```mermaid
graph TD
    DETECT["detectPlatform()<br/>src/adapters/detect.ts"]
    
    CLAUDE["ClaudeCodeAdapter<br/>src/adapters/claude-code/"]
    GEM["GeminiCLIAdapter<br/>src/adapters/gemini-cli/"]
    OPENCODE["OpenCodeAdapter<br/>src/adapters/opencode/"]
    CODEX["CodexAdapter<br/>src/adapters/codex/"]
    VSC["VSCodeCopilotAdapter<br/>src/adapters/vscode-copilot/"]
    
    DETECT -->|"env: CLAUDE_PROJECT_DIR"| CLAUDE
    DETECT -->|"env: GEMINI_CLI"| GEM
    DETECT -->|"env: OPENCODE_*"| OPENCODE
    DETECT -->|"env: CODEX_*"| CODEX
    DETECT -->|"vsc detection"| VSC
```

**Sources:** [CONTRIBUTING.md:34-43](), [src/adapters/types.ts:34-36]()

---

## Key Architectural Decisions

### 1. Multi-Writer Safety
The system allows multiple processes to open the same on-disk database path. Single-writer enforcement like `locking_mode = EXCLUSIVE` or custom lockfiles are forbidden to support legitimate multi-window usage. [CONTRIBUTING.md:83-86]()

### 2. Polyglot Execution
The `PolyglotExecutor` ([src/executor.ts]()) supports sandboxed code execution in 12 languages. It handles runtime detection, script writing to temporary directories, and process tree termination. [CONTRIBUTING.md:23]()

### 3. Build System and Bundling
`tsc` compiles `src/` → `build/`. For distribution, `esbuild` bundles the code into 5 functional units (server, CLI, session-extract, session-snapshot, security) to minimize startup latency in hook scripts. [package.json:85]()

### 4. Event Priority and Budgeting
Session events are assigned priorities (P1-P4). When building resume snapshots ([src/session/snapshot.ts]()), the system uses priority-tiered budgeting to ensure critical context (like active tasks and modified files) is retained even when the context window is tight. [CONTRIBUTING.md:33]()

**Sources:** [CONTRIBUTING.md:83-86](), [package.json:85](), [CONTRIBUTING.md:23-33]()

---

# Page: Build System and Bundling

# Build System and Bundling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.codex-plugin/mcp.json](.codex-plugin/mcp.json)
- [.github/workflows/bundle.yml](.github/workflows/bundle.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/assert-bundle.mjs](scripts/assert-bundle.mjs)
- [scripts/postinstall.mjs](scripts/postinstall.mjs)
- [scripts/version-sync.mjs](scripts/version-sync.mjs)
- [start.mjs](start.mjs)
- [tests/codex/marketplace-layout.test.ts](tests/codex/marketplace-layout.test.ts)
- [tests/plugins/codex-manifest.test.ts](tests/plugins/codex-manifest.test.ts)
- [tests/scripts/assert-bundle.test.ts](tests/scripts/assert-bundle.test.ts)
- [tests/scripts/version-sync.test.ts](tests/scripts/version-sync.test.ts)
- [tests/util/start-mjs-self-heal.test.ts](tests/util/start-mjs-self-heal.test.ts)

</details>



This page documents the TypeScript compilation, esbuild bundling, and distribution strategy that enables `context-mode` to work in both development environments (with full TypeScript toolchain) and production marketplace installs (where only pre-built JavaScript is available).

## Dual-Output Strategy

The build system produces two parallel sets of artifacts to support different deployment contexts:

| Artifact | Build Tool | Purpose | Location | Consumers |
|----------|-----------|---------|----------|-----------|
| `build/` directory | `tsc` | Development, testing, npm development installs | Compiled TypeScript with source maps | Local dev, CI tests |
| `server.bundle.mjs` | `esbuild` | Production MCP server, marketplace installs | Single-file bundle with external deps | Claude Code, Gemini CLI, VS Code Copilot |
| `cli.bundle.mjs` | `esbuild` | Production CLI, marketplace installs | Single-file bundle with external deps | `/ctx_doctor`, `/ctx_upgrade` |
| `hooks/*.bundle.mjs`| `esbuild` | Performance-critical hooks | Bundled JS for faster startup | Hook dispatch system |

Sources: `[package.json:51-62]()`, `[.github/workflows/bundle.yml:38-38]()`

---

## Build Pipeline Architecture

```mermaid
graph TB
    subgraph "Source Files"
        SRC["src/**/*.ts<br/>TypeScript source"]
        HOOKS_SRC["hooks/*.mjs<br/>Raw Hook logic"]
    end
    
    subgraph "TypeScript Compilation (npm run build)"
        TSC["tsc"]
        SRC --> TSC
        TSC --> BUILD["build/<br/>server.js<br/>cli.js<br/>session/"]
    end
    
    subgraph "esbuild Bundling (npm run bundle)"
        ESBUILD["esbuild"]
        SRC --> ESBUILD
        
        ESBUILD --> SERVER["server.bundle.mjs<br/>--minify --external:better-sqlite3"]
        ESBUILD --> CLI["cli.bundle.mjs<br/>--minify"]
        ESBUILD --> HOOK_B["hooks/*.bundle.mjs<br/>session-extract, session-db, etc."]
    end
    
    subgraph "Runtime Entrypoint (start.mjs)"
        START["start.mjs"]
        HEAL["Self-Heal Layers<br/>Registry/Symlink repair"]
        BUN_RE["Linux Bun Re-exec"]
        
        START --> BUN_RE
        BUN_RE --> HEAL
        HEAL -->|"1. existsSync?"| SERVER
        HEAL -->|"2. fallback"| BUILD
    end
    
    subgraph "CI & Distribution"
        CI["CI Workflow<br/>(bundle.yml)"]
        ASSERT["assert-bundle.mjs<br/>(G3 Guardrail)"]
        
        SERVER --> ASSERT
        CLI --> ASSERT
        ASSERT -->|"Clean"| CI
        CI -->|"git add -f"| GIT["Git Repo (Bundles Committed)"]
    end
```

**Diagram: Build pipeline from source to distribution**

The build process has three parallel tracks:
1. **TypeScript compilation** creates `build/` with full module structure for dev/testing.
2. **esbuild bundling** creates standalone `.mjs` files for production distribution.
3. **start.mjs** acts as the universal loader and self-healing layer.

Sources: `[start.mjs:1-134]()`, `[.github/workflows/bundle.yml:1-42]()`, `[package.json:51-62]()`

---

## TypeScript Compilation

The `npm run build` script compiles TypeScript source to JavaScript in the `build/` directory using `tsc`. This output is used during local development and by the Vitest suite to ensure line-accurate code coverage and source-map support.

Sources: `[package.json:51-53]()`, `[.github/workflows/ci.yml:49-51]()`

---

## esbuild Bundling and Invariants

The `npm run bundle` script creates standalone bundles optimized for production. The system produces 5 primary functional units: `server`, `cli`, `session-extract`, `session-snapshot`, and `security`.

### Bundle Characteristics
| Feature | Value | Rationale |
|---------|-------|-----------|
| Format | `esm` | ES modules (`.mjs` extension) |
| External deps | `better-sqlite3` | Native modules cannot be bundled into a single JS file |
| Minification | `--minify` | Reduce file size for distribution |

### G3 Guardrail: Bundle Invariant Assertion
Because esbuild can sometimes emit a `__require` shim that throws "Dynamic require of node:module is not supported" in ESM environments (Issue #511), the build system includes a post-build check: `scripts/assert-bundle.mjs`.

This script scans produced bundles for forbidden patterns:
- `esbuild-throwing-require-shim`: Detects `Dynamic require of` string `[scripts/assert-bundle.mjs:24-28]()`.
- `shimmed-node-builtin-call`: Detects `__require('node:...')` calls `[scripts/assert-bundle.mjs:29-34]()`.
- `raw-bare-require-node-builtin`: Detects bare `require('node:...')` `[scripts/assert-bundle.mjs:35-40]()`.

The CI workflow fails if these patterns are detected in any of the 5 functional bundles `[.github/workflows/ci.yml:58-60]()`.

Sources: `[scripts/assert-bundle.mjs:21-41]()`, `[.github/workflows/bundle.yml:31-32]()`, `[tests/scripts/assert-bundle.test.ts:9-19]()`

---

## Universal Loader: start.mjs

The `start.mjs` file is the entrypoint used by platforms like Claude Code and Codex `[.codex-plugin/mcp.json:5-5]()`. It performs critical runtime tasks before launching the server.

### 1. Linux Bun Re-exec
To avoid sporadic `SIGSEGV` crashes on Linux caused by `better-sqlite3` and V8 memory management (Issue #564), `start.mjs` detects if it is running on Linux under Node. If `bun` is available, it re-executes itself using Bun `[start.mjs:67-75]()`. It includes a watchdog to propagate parent death to the Bun child to prevent orphaned processes `[start.mjs:84-117]()`.

### 2. Self-Healing Layers
`start.mjs` contains logic to repair broken plugin installations:
- **Registry/Symlink repair**: Fixes mismatches where `installed_plugins.json` points to non-existent directories by creating symlinks `[start.mjs:137-147]()`.
- **Layer 5b MCP Heal**: Runs `healPluginJsonMcpServers` to fix poisoned `args[0]` paths in `.claude-plugin/plugin.json` caused by previous failed upgrades `[tests/util/start-mjs-self-heal.test.ts:32-48]()`.
- **Layer 6 Stale Sweep**: Runs `sweepStaleMcpJson` to remove residual `.mcp.json` files that cause version drift `[tests/util/start-mjs-self-heal.test.ts:107-137]()`.

### 3. Project Directory Resolution
It handles platform-agnostic project directory resolution, ensuring `CONTEXT_MODE_PROJECT_DIR` is set so the server never relies on `cwd()` `[start.mjs:49-51]()`. It also includes a guard to prevent project directories from being poisoned by plugin install paths during upgrades `[start.mjs:30-40]()`.

Sources: `[start.mjs:1-134]()`, `[tests/util/start-mjs-self-heal.test.ts:1-137]()`

---

## CI and Release Automation

### CI Pipeline (GitHub Actions)
The project uses two primary workflows:
1. **CI (ci.yml)**: Runs typechecks, builds, bundles, asserts invariants, and executes the full Vitest suite across Ubuntu, macOS, and Windows `[.github/workflows/ci.yml:10-91]()`.
2. **Bundle (bundle.yml)**: Rebuilds bundles on push to `main` and force-commits them back to the repo using `git add -f` `[.github/workflows/bundle.yml:34-42]()`.

### Version Synchronization
The `scripts/version-sync.mjs` script ensures the version string in `package.json` is propagated to all 11+ manifest files across supported platforms `[scripts/version-sync.mjs:15-45]()`. This prevents version drift where manifests like `.cursor-plugin/plugin.json` get stuck on old versions `[tests/scripts/version-sync.test.ts:12-18]()`.

### Post-Install Hard Fail
On Linux, `scripts/postinstall.mjs` enforces a minimum Node version of `22.5` (or Bun) to prevent the `madvise(MADV_DONTNEED)` SIGSEGV bug `[scripts/postinstall.mjs:46-78]()`. It also triggers registry healing as an escape hatch for users whose MCP server is already broken and cannot boot `[scripts/postinstall.mjs:110-142]()`.

Sources: `[scripts/version-sync.mjs:1-84]()`, `[scripts/postinstall.mjs:1-162]()`, `[.github/workflows/ci.yml:1-101]()`

---

## Code-to-System Mapping

```mermaid
classDiagram
    class BuildScripts {
        +assert-bundle.mjs
        +version-sync.mjs
        +postinstall.mjs
    }
    class RuntimeEntry {
        +start.mjs
    }
    class Bundles {
        +server.bundle.mjs
        +cli.bundle.mjs
        +session-extract.bundle.mjs
        +session-snapshot.bundle.mjs
        +security.bundle.mjs
    }
    
    RuntimeEntry --> Bundles : spawns/loads
    BuildScripts --> Bundles : verifies/prepares
    
    note for BuildScripts "assertBundleClean() verifies G3 invariants"
    note for RuntimeEntry "resolveClaudeConfigDir() respects $CLAUDE_CONFIG_DIR"
    note for Bundles "Produced by esbuild --bundle"
```

**Diagram: Association of Build/Runtime Scripts with Code Entities**

Sources: `[scripts/assert-bundle.mjs:48-48]()`, `[start.mjs:19-19]()`, `[.github/workflows/bundle.yml:38-38]()`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/context-mode-ops/SKILL.md](.claude/skills/context-mode-ops/SKILL.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/update-stats.yml](.github/workflows/update-stats.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/assert-asymmetric-drift.mjs](scripts/assert-asymmetric-drift.mjs)
- [tests/core/echo-commands.test.ts](tests/core/echo-commands.test.ts)
- [tests/scripts/asymmetric-drift-assert.test.ts](tests/scripts/asymmetric-drift-assert.test.ts)
- [tests/session/multi-adapter-stats.test.ts](tests/session/multi-adapter-stats.test.ts)
- [tests/setup-home.ts](tests/setup-home.ts)
- [tests/util/isolated-env-state.ts](tests/util/isolated-env-state.ts)
- [tests/util/isolated-env.test.ts](tests/util/isolated-env.test.ts)
- [tests/util/isolated-env.ts](tests/util/isolated-env.ts)
- [tests/util/project-dir-matrix.test.ts](tests/util/project-dir-matrix.test.ts)

</details>



This document explains the test-driven development (TDD) workflow, Vitest configuration, cross-platform testing strategy, and common testing pitfalls for `context-mode`. It covers how tests are structured, executed across platforms, and integrated into CI.

---

## TDD Workflow and Red-Green-Refactor

`context-mode` follows **strict test-driven development**. Every PR must include tests that demonstrate the bug or feature before and after the change. The workflow enforces the red-green-refactor cycle.

### The Three-Step Cycle

| Phase | Action | Proof Required |
|-------|--------|----------------|
| **RED** | Write a failing test that describes the desired behavior | Paste failing test output showing the test catches the issue |
| **GREEN** | Write minimum code to make the test pass | Paste passing test output showing the fix works |
| **REFACTOR** | Clean up implementation while keeping tests green | Verify all tests still pass |

**Sources:** [CONTRIBUTING.md:7-8](), [CONTRIBUTING.md:111-113](), [.github/PULL_REQUEST_TEMPLATE.md:31-32]()

### Output Quality Verification

When changes affect tool output (execution, search, indexing), the PR must include before/after comparisons to ensure context savings and output quality are not degraded.

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-4](), [CONTRIBUTING.md:7-8]()

---

## Vitest Configuration and Test Execution

### Vitest Setup

The test runner is configured to handle the specific requirements of native SQLite addons and multi-platform execution.

| Configuration | Setting | Purpose |
|:---|:---|:---|
| **Pool** | `forks` | Prevents `better-sqlite3` SIGSEGV in worker threads during cleanup. |
| **Max Workers** | `isCI ? 2 : 3` | Caps parallelism to prevent fork exhaustion and worker SIGKILL. |
| **Timeouts** | `30,000ms` | Accommodates `better-sqlite3` handle cleanup on Windows. |
| **Retry** | `isCI ? 2 : 0` | Absorbs transient resource-contention failures on CI. |

### Test Organization

Tests are categorized into functional areas:
- **Knowledge Base:** `tests/store.test.ts` covers FTS5 chunking, indexing, and search.
- **Search Logic:** `tests/core/search.test.ts` combines Porter, Trigram, and Fuzzy fallback layers.
- **Session Persistence:** `tests/session/session-db.test.ts` verifies event storage and bytes accounting.
- **Platform Invariants:** `tests/util/project-dir-matrix.test.ts` ensures that project directory resolution remains isolated across 17+ adapters [tests/util/project-dir-matrix.test.ts:13-16]().
- **Command Echoing:** `tests/core/echo-commands.test.ts` verifies that the server correctly surfaces executed commands to the user for auditing [tests/core/echo-commands.test.ts:4-7]().

**Sources:** [tests/util/project-dir-matrix.test.ts:1-51](), [tests/core/echo-commands.test.ts:1-25](), [tests/session/multi-adapter-stats.test.ts:1-23]()

---

## Cross-Platform Testing Strategy

### Data Flow: From Command Execution to Output Echo

This diagram bridges the natural language command request to the specific code entities that execute and echo the command back to the user across the 17-adapter architecture.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CMD_REQ["'Run git log'"]
    end

    subgraph "MCP Server (src/server.ts)"
        BE["ctx_batch_execute"]
        RB["runBatchCommands()"]
        FCO["formatCommandOutput()"]
    end

    subgraph "Executor Layer (src/executor.ts)"
        EXE["Executor.execute()"]
        SPWN["spawnSync / spawn"]
    end

    CMD_REQ --> BE
    BE --> RB
    RB --> EXE
    EXE --> SPWN
    RB --> FCO
    FCO -- "Echoes '$ git log'" --> BE
```

**Sources:** [tests/core/echo-commands.test.ts:4-22](), [tests/core/echo-commands.test.ts:34-37](), [tests/core/echo-commands.test.ts:57-63]()

### The Asymmetric-Drift Invariant

A critical architectural guardrail (Issue #531) prevents drift between the two sibling files that carry MCP server arguments. If these files disagree, fresh installations break silently.

**Invariant Tests:**
1. **Source-level check:** `tests/scripts/asymmetric-drift-assert.test.ts` ensures `.mcp.json.example` and `.claude-plugin/plugin.json` both use the `${CLAUDE_PLUGIN_ROOT}/start.mjs` placeholder [tests/scripts/asymmetric-drift-assert.test.ts:77-93]().
2. **Build-chain check:** `scripts/assert-asymmetric-drift.mjs` is wired into `npm run build` to catch regressions in CI before publishing to the marketplace [scripts/assert-asymmetric-drift.mjs:22-25]().

**Sources:** [tests/scripts/asymmetric-drift-assert.test.ts:1-30](), [scripts/assert-asymmetric-drift.mjs:1-34]()

---

## Common Testing Pitfalls

### 1. Bundle Interference
The `start.mjs` loader prefers `server.bundle.mjs` (the CI-built bundle) over `build/server.js`. 
**Action:** Developers must delete the bundle to test local changes [CONTRIBUTING.md:53-56]().

### 2. Project Directory Leaks
With 17+ platforms, there is a risk of one platform's environment variables leaking into another's project directory resolution.
**Action:** The `resolveProjectDir` matrix test generates 800+ assertions to ensure that a host platform rejects every foreign workspace variable [tests/util/project-dir-matrix.test.ts:63-69]().

### 3. Asymmetric Manifest Drift
Updating the MCP arguments in the template (`.mcp.json.example`) but forgetting the Claude manifest (`.claude-plugin/plugin.json`) breaks marketplace installs.
**Action:** Always run `node scripts/assert-asymmetric-drift.mjs` after modifying server startup arguments [scripts/assert-asymmetric-drift.mjs:36-38]().

### 4. Path Normalization
Windows path regressions are a common source of failure.
**Action:** PRs must verify forward-slash normalization and avoid hardcoded `/` separators [ .github/PULL_REQUEST_TEMPLATE.md:35](), [.github/PULL_REQUEST_TEMPLATE.md:43-47]().

---

## CI Pipeline and Automation

The CI pipeline verifies the codebase across macOS, Linux, and Windows.

```mermaid
graph LR
    subgraph "CI Pipeline (.github/workflows/)"
        STATS["update-stats.yml"]
        MAIN_CI["ci.yml (Matrix: Win/Mac/Linux)"]
    end

    subgraph "Build & Test Steps"
        BUILD["npm run build"]
        DRIFT["assert-asymmetric-drift.mjs"]
        TYPE["npm run typecheck"]
        TEST["npm test"]
    end

    MAIN_CI --> BUILD
    BUILD --> DRIFT
    DRIFT --> TYPE
    TYPE --> TEST
```

**Sources:** [.github/workflows/update-stats.yml:1-5](), [scripts/assert-asymmetric-drift.mjs:22-25](), [CONTRIBUTING.md:100-101]()

### Multi-Adapter Statistics Verification
Tests ensure that `getMultiAdapterLifetimeStats` correctly aggregates data across all 17 supported adapter directories (e.g., `.claude`, `.config/kilo`, `.pi`) to provide a machine-wide view of context savings [tests/session/multi-adapter-stats.test.ts:7-12](), [tests/session/multi-adapter-stats.test.ts:99-103]().

**Sources:** [tests/session/multi-adapter-stats.test.ts:146-156](), [tests/session/multi-adapter-stats.test.ts:170-175]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/update-stats.yml](.github/workflows/update-stats.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bun.lock](bun.lock)
- [scripts/ctx-debug.sh](scripts/ctx-debug.sh)
- [tests/analytics/price-per-token.test.ts](tests/analytics/price-per-token.test.ts)

</details>



This page guides contributors through configuring a local development environment for `context-mode`. It covers the symlink strategy required to override Claude Code's plugin cache, build system workflow, and diagnostic tools like `ctx-debug.sh`.

## Purpose and Scope

Local development requires bypassing Claude Code's managed plugin cache so that changes to your local clone are reflected in live sessions. This page documents:

- **Symlink strategy**: Replacing the cached plugin with a symlink to your clone.
- **Hook configuration**: Overriding `PreToolUse` in `settings.json` while leaving other hooks managed by `hooks.json`.
- **Bundle deletion**: Critical step to force `start.mjs` to load `build/` instead of pre-built bundles.
- **Diagnostics**: Using `ctx-debug.sh` to verify environment state and troubleshoot path resolution.

## Prerequisites

The following must be installed before local development:

| Requirement | Reason |
|-------------|--------|
| [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) | Primary development platform |
| Node.js 20+ or [Bun](https://bun.sh/) | Runtime for TypeScript compilation (Bun recommended for speed) |
| `context-mode` from marketplace | Provides baseline `hooks.json` and cache directory structure |

**Sources:** [CONTRIBUTING.md:87-91]()

## Clone and Build

```bash
git clone https://github.com/mksglu/context-mode.git
cd context-mode
npm install
npm run build  # tsc compiles src/ → build/
```

This creates the `build/` directory containing compiled JavaScript. `tsc` compiles the flat `src/` structure into the `build/` directory [CONTRIBUTING.md:51]().

**Sources:** [CONTRIBUTING.md:95-102]()

## The Symlink Strategy

### Why Symlinks Are Required

Claude Code's plugin system manages `~/.claude/plugins/installed_plugins.json` and **will revert manual edits on restart** [CONTRIBUTING.md:104-106](). Replacing the cache directory with a symlink to your local clone ensures that the plugin system keeps its managed path while the actual code resolves to your development workspace.

**Diagram: Plugin Path Resolution (Natural Language to Code Entities)**

```mermaid
graph TB
    START["'Claude Code Session Start'"]
    READ["Read 'installed_plugins.json'"]
    CACHE["Resolve path:<br/>'~/.claude/plugins/cache/context-mode/context-mode/0.9.23'"]
    SYMLINK{"Is directory<br/>a symlink?"}
    MARKET["Load marketplace version"]
    LOCAL["Load local clone"]
    HOOKS["Read 'hooks.json'<br/>Register hooks"]
    MCP["Start MCP server<br/>via 'start.mjs'"]
    
    START --> READ
    READ --> CACHE
    CACHE --> SYMLINK
    SYMLINK -->|"No"| MARKET
    SYMLINK -->|"Yes"| LOCAL
    MARKET --> HOOKS
    LOCAL --> HOOKS
    HOOKS --> MCP
    
    subgraph "Local Clone Structure"
        LOCAL_ROOT["/path/to/clone/context-mode/"]
        LOCAL_BUILD["build/server.js"]
        LOCAL_HOOKS["hooks/pretooluse.mjs"]
        LOCAL_BUNDLE["server.bundle.mjs (delete!)"]
    end
    
    LOCAL --> LOCAL_ROOT
```
**Sources:** [CONTRIBUTING.md:104-125]()

### Creating the Symlink

1. **Find your cached version:**
   ```bash
   ls ~/.claude/plugins/cache/context-mode/context-mode/
   # Example output: 0.9.23
   ```

2. **Back up the cache and create symlink:**
   ```bash
   # Replace 0.9.23 with your actual version number
   mv ~/.claude/plugins/cache/context-mode/context-mode/0.9.23 \
      ~/.claude/plugins/cache/context-mode/context-mode/0.9.23.bak

   # Symlink to your local clone root
   ln -s /path/to/your/clone/context-mode \
      ~/.claude/plugins/cache/context-mode/context-mode/0.9.23
   ```

**Critical:** The symlink must point to the **root** of your clone (where `hooks/`, `build/`, and `src/` all live). Hooks registered in `hooks.json` use `${CLAUDE_PLUGIN_ROOT}` which resolves to this directory [CONTRIBUTING.md:131-132]().

**Sources:** [CONTRIBUTING.md:108-125]()

## Hook Configuration Override

### PreToolUse Logic

The symlink ensures `hooks.json` (which registers `PostToolUse`, `PreCompact`, `SessionStart`, and `UserPromptSubmit`) resolves to your local clone [CONTRIBUTING.md:133-135](). You only need to override `PreToolUse` in `~/.claude/settings.json` because its broader matcher is required for development mode to capture specific MCP tool calls for session extraction.

**Diagram: Hook Registration Flow**

```mermaid
graph LR
    subgraph "Plugin System (Managed via symlink)"
        HOOKSJSON["'hooks.json'"]
        POST["'PostToolUse'"]
        COMPACT["'PreCompact'"]
        SESSION["'SessionStart'"]
    end
    
    subgraph "Manual Override ('~/.claude/settings.json')"
        SETTINGS["'settings.json'"]
        PRE["'PreToolUse' matcher override"]
    end
    
    HOOKSJSON --> POST
    HOOKSJSON --> COMPACT
    HOOKSJSON --> SESSION
    
    SETTINGS --> PRE
    
    POST -.->|"Registered via plugin system"| RUNTIME["Claude Code Runtime"]
    COMPACT -.->|"Registered via plugin system"| RUNTIME
    SESSION -.->|"Registered via plugin system"| RUNTIME
    PRE -.->|"Override takes precedence"| RUNTIME
```
**Sources:** [CONTRIBUTING.md:133-148]()

### PreToolUse Configuration

Add the following to `~/.claude/settings.json`, replacing the path with your actual clone path:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Read|Grep|WebFetch|Agent|mcp__plugin_context-mode_context-mode__ctx_execute|mcp__plugin_context-mode_context-mode__ctx_execute_file|mcp__plugin_context-mode_context-mode__ctx_batch_execute|mcp__(?!plugin_context-mode_)",
        "hooks": [
          {
            "type": "command",
            "command": "node /path/to/your/clone/context-mode/hooks/pretooluse.mjs"
          }
        ]
      }
    ]
  }
}
```

**Warning:** Do NOT add `PostToolUse`, `PreCompact`, `SessionStart`, or `UserPromptSubmit` to `settings.json`. This causes double invocations and SQLite locking errors because both `hooks.json` (via symlink) and `settings.json` will register them [CONTRIBUTING.md:152-155]().

**Sources:** [CONTRIBUTING.md:137-155]()

## Critical: Delete Bundle Files

### The Bundle Priority Problem

`start.mjs` loads `server.bundle.mjs` (the CI-built version) if present, otherwise it falls back to `build/server.js` [CONTRIBUTING.md:51](). If you do not delete the bundle, your local changes in `build/server.js` will never be loaded.

**Diagram: Entry Point Selection in 'start.mjs'**

```mermaid
graph TD
    STARTMJS["'start.mjs'"]
    CHECK1{"'server.bundle.mjs'<br/>exists?"}
    BUNDLE["Load 'server.bundle.mjs'<br/>(CI-built, stale)"]
    CHECK2{"'build/server.js'<br/>exists?"}
    BUILD["Load 'build/server.js'<br/>(Your local changes)"]
    ERROR["Error: No entry found"]
    
    STARTMJS --> CHECK1
    CHECK1 -->|"Yes"| BUNDLE
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| BUILD
    CHECK2 -->|"No"| ERROR
```

### Solution

Delete the bundle in your local clone:

```bash
rm server.bundle.mjs  # forces start.mjs to use build/server.js
```

**Sources:** [CONTRIBUTING.md:53-56]()

## Diagnostic Script: ctx-debug.sh

The `scripts/ctx-debug.sh` script is the primary tool for diagnosing local setup issues. It runs 18 diagnostic sections and generates a markdown/JSON report [scripts/ctx-debug.sh:1-4]().

### Key Features
- **OS Detection**: Correctly identifies macOS, Linux, and Windows (including WSL/Git Bash) [scripts/ctx-debug.sh:118-132]().
- **Path Resolution**: Detects `PLUGIN_ROOT` via `CLAUDE_PLUGIN_ROOT` or script relative path [scripts/ctx-debug.sh:16-18]().
- **Security**: Automatically redacts API keys and secrets from configuration file captures [scripts/ctx-debug.sh:66-78]().
- **Windows Support**: Bridges Windows paths for native Node.js when running in Git Bash via `cygpath` [scripts/ctx-debug.sh:190-196]().

### Usage
```bash
bash scripts/ctx-debug.sh
```
The script outputs a compact summary to the terminal and detailed reports to `/tmp/ctx-debug-<timestamp>.json` [scripts/ctx-debug.sh:6-7]().

**Sources:** [scripts/ctx-debug.sh:1-196](), [CONTRIBUTING.md:7-8]()

## Development Workflow

### Rebuild Requirements

| Changed File | Rebuild? (`npm run build`) | Why |
|-------------|:--------:|-----|
| `hooks/*.mjs` | No | Plain JS hooks, no build needed [CONTRIBUTING.md:47]() |
| `src/*.ts` | Yes | Compiled to `build/` via `tsc` [CONTRIBUTING.md:51]() |
| `src/session/*.ts` | Yes | Logic for `SessionDB` and snapshots [CONTRIBUTING.md:30-33]() |
| `src/adapters/*.ts` | Yes | Platform detection and hook adapters [CONTRIBUTING.md:34-43]() |

### Key Files for Development

| File | Purpose |
|------|---------|
| `src/server.ts` | MCP server, tool handlers, auto-indexing [CONTRIBUTING.md:21]() |
| `src/store.ts` | FTS5 content store (index, search, chunking) [CONTRIBUTING.md:22]() |
| `src/executor.ts` | Polyglot code executor (12 languages) [CONTRIBUTING.md:23]() |
| `src/session/db.ts` | `SessionDB` — persistent event storage [CONTRIBUTING.md:31]() |

**Sources:** [CONTRIBUTING.md:20-49]()

## Common Pitfalls

- **Cached Processes**: MCP servers may persist between sessions. If changes aren't appearing, kill running context-mode processes: `pkill -f "context-mode.*start.mjs"` [CONTRIBUTING.md:173-177]().
- **Windows Paths**: When contributing, ensure forward-slash normalization for all file paths to avoid regressions in the CI [PULL_REQUEST_TEMPLATE.md:35]().
- **Doctor Verification**: Use `/context-mode:ctx-doctor` inside a session to verify that the server and hooks are responding correctly [CONTRIBUTING.md:28]().

**Sources:** [CONTRIBUTING.md:28-177](), [PULL_REQUEST_TEMPLATE.md:35-47]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/openclaw-e2e.yml](.github/workflows/openclaw-e2e.yml)
- [.github/workflows/update-stats.yml](.github/workflows/update-stats.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/test-openclaw-e2e.sh](scripts/test-openclaw-e2e.sh)
- [skills/context-mode/SKILL.md](skills/context-mode/SKILL.md)
- [skills/ctx-doctor/SKILL.md](skills/ctx-doctor/SKILL.md)
- [skills/ctx-stats/SKILL.md](skills/ctx-stats/SKILL.md)
- [skills/ctx-upgrade/SKILL.md](skills/ctx-upgrade/SKILL.md)
- [src/adapters/openclaw/workspace-router.ts](src/adapters/openclaw/workspace-router.ts)

</details>



This page details the process for contributing to context-mode, including test-driven development requirements, pull request submission, cross-platform verification, and issue reporting guidelines. For local development setup instructions, see [Local Development Setup](11.4).

## Purpose and Philosophy

context-mode is maintained by a single developer supporting 17+ platforms (Claude Code, Gemini CLI, VS Code Copilot, Cursor, OpenCode, Codex CLI, etc.) across 3 operating systems (macOS, Linux, Windows). The project follows a **PRs-first philosophy**: working prototypes with tests are prioritized over issue reports.

**Core principle**: If you can describe a bug or feature, you can write a test for it. If you can write a test, you can submit a PR. Rough drafts that ship are better than perfect plans that don't.

Sources: [CONTRIBUTING.md:1-13](), [.github/ISSUE_TEMPLATE/bug_report.yml:11-13]()

---

## Contribution Workflow

The workflow emphasizes the "Think-in-Code" philosophy, utilizing AI agents to bridge natural language requirements into code entities.

```mermaid
graph TB
    IDEA["Idea or Bug Found"]
    TDD["Install TDD Skill<br/>claude install-skill"]
    RED["RED: Write Failing Test<br/>tests/**/*.test.ts"]
    GREEN["GREEN: Implement Fix<br/>src/**/*.ts"]
    REFACTOR["REFACTOR: Clean Code<br/>Keep tests green"]
    VERIFY["Cross-Platform Check<br/>npm test + typecheck"]
    LIVE["Test in Live Session<br/>Symlink + /ctx-doctor"]
    COMPARE["Before/After Output<br/>Same prompt, both versions"]
    PR["Open PR with Template<br/>.github/PULL_REQUEST_TEMPLATE.md"]
    CI["CI Runs on 3 OS<br/>Ubuntu, macOS, Windows"]
    REVIEW["Maintainer Review"]
    MERGE["Merge to main"]
    
    IDEA --> TDD
    TDD --> RED
    RED --> GREEN
    GREEN --> REFACTOR
    REFACTOR --> VERIFY
    VERIFY --> LIVE
    LIVE --> COMPARE
    COMPARE --> PR
    PR --> CI
    CI --> REVIEW
    REVIEW --> MERGE
    
    RED -.->|"Test fails<br/>(expected)"| RED
    GREEN -.->|"Test passes"| REFACTOR
    VERIFY -.->|"Fails"| GREEN
    LIVE -.->|"/ctx-doctor FAIL"| GREEN
    CI -.->|"Red on any OS"| GREEN
```

**Sources**: [CONTRIBUTING.md:100-152](), [.github/PULL_REQUEST_TEMPLATE.md:25-37]()

---

## Test-Driven Development (Required)

### Red-Green-Refactor Cycle

All pull requests **must** include tests following the TDD cycle. The project strongly recommends using an AI agent to help debug: "Read the context-mode hooks source and find why this error occurs."

1. **RED** — Write a failing test that reproduces the bug or describes the new behavior.
2. **GREEN** — Write minimal code to make the test pass.
3. **REFACTOR** — Clean up implementation while keeping tests green.

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:15-20](), [.github/PULL_REQUEST_TEMPLATE.md:29-31]()

### Cross-Platform Test Matrix
The CI pipeline verifies tests across a matrix of environments to prevent regressions in the polyglot executor or platform adapters.

| Environment | Key Runtimes Verified | Purpose |
| :--- | :--- | :--- |
| **Ubuntu Latest** | Node 22, Python 3.12, Go, Elixir | Primary Linux verification |
| **macOS Latest** | Node 22, Python 3.12 | Darwin-specific path and shell handling |
| **Windows Latest** | Node 22 (Git Bash/PowerShell) | Path normalization and `os.tmpdir()` logic |

**Sources**: [.github/workflows/openclaw-e2e.yml:22-37]()

---

## Pull Request Submission

### PR Template Structure
The PR template requires specific categorization to help the maintainer triage across 17+ platforms.

| Section | Required | Description |
| :--- | :---: | :--- |
| **What / Why / How** | Yes | Brief: what changed, why, and implementation approach. |
| **Affected platforms** | Yes | Checkboxes for Claude Code, Cursor, Gemini CLI, OpenClaw, Zed, etc. |
| **Test plan** | Yes | Description of added/modified tests (Vitest or E2E scripts). |
| **Checklist** | Yes | TDD verification, typecheck, and forward-slash normalization for Windows. |

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:1-37]()

### Required Verification Commands
```bash
# 1. Type checking
npm run typecheck

# 2. Build and Bundle verification
npm run build
# Ensure no Windows path regressions (forward slashes only)
```

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:31-35]()

---

## Skills and Claude Code Integration

The `skills/` directory contains definitions for AI agent behaviors. When contributing a new tool or modifying existing behavior, ensure the corresponding `SKILL.md` is updated.

*   **`skills/context-mode/SKILL.md`**: Defines the decision tree for when to use `ctx_execute` vs Bash. [skills/context-mode/SKILL.md:42-83]()
*   **`skills/ctx-doctor/SKILL.md`**: Details the diagnostic pipeline for the `ctx_doctor` tool. [skills/ctx-doctor/SKILL.md:1-23]()
*   **`skills/ctx-upgrade/SKILL.md`**: Defines the update mechanism for pulling from GitHub. [skills/ctx-upgrade/SKILL.md:1-32]()

---

## Issue Reporting

### Bug Report Requirements
**Issues without reproduction steps or debug output will be closed.** Required fields include:
1. **Platform**: Specify which of the 17 platforms is affected. [ .github/ISSUE_TEMPLATE/bug_report.yml:39-61]()
2. **Debug Script Output**: Run `bash scripts/ctx-debug.sh` and paste the JSON. [ .github/ISSUE_TEMPLATE/bug_report.yml:73-89]()
3. **Exact Prompt**: The literal text that triggered the bug. [ .github/ISSUE_TEMPLATE/bug_report.yml:91-103]()
4. **Full Error Output**: Complete tool error and stack trace. [ .github/ISSUE_TEMPLATE/bug_report.yml:105-115]()

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.yml:1-184]()

---

## Architecture Mapping

### Code Entity Relationship Diagram
This diagram maps system concepts to the specific files and classes that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["'Save context window'"]
        L2["'Resume session'"]
        L3["'Execute code'"]
        L4["'Platform Support'"]
    end

    subgraph "Code Entity Space"
        E1["src/security.ts<br/>(Permission Enforcement)"]
        E2["src/session/db.ts<br/>(SessionDB SQLite)"]
        E3["src/executor.ts<br/>(Polyglot Executor)"]
        E4["src/adapters/types.ts<br/>(HookAdapter Interface)"]
        E5["src/server.ts<br/>(MCP Tool Handlers)"]
    end

    L1 --- E1
    L1 --- E5
    L2 --- E2
    L3 --- E3
    L4 --- E4
    
    E5 --> E1
    E5 --> E3
    E2 --> E5
```

**Sources**: [CONTRIBUTING.md:15-49]()

### Multi-Writer Contract
Contributors must adhere to the multi-writer safety requirements for SQLite databases:
*   **SessionDB**: Persistent storage in `~/.claude/context-mode/sessions/`. [CONTRIBUTING.md:62-65]()
*   **ContentStore**: Ephemeral storage in `/tmp/context-mode-<PID>.db`. [CONTRIBUTING.md:67-70]()
*   **Constraint**: Use `withRetry()` for write contention; do NOT use `EXCLUSIVE` locking modes. [CONTRIBUTING.md:83-86]()

**Sources**: [CONTRIBUTING.md:58-86]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.gitignore](.gitignore)
- [.openclaw-plugin/openclaw.plugin.json](.openclaw-plugin/openclaw.plugin.json)
- [.openclaw-plugin/package.json](.openclaw-plugin/package.json)
- [.pi/extensions/context-mode/package.json](.pi/extensions/context-mode/package.json)
- [README.md](README.md)
- [cli.bundle.mjs](cli.bundle.mjs)
- [configs/codex/hooks.json](configs/codex/hooks.json)
- [docs/adr/0004-stats-strict-compression-formula.md](docs/adr/0004-stats-strict-compression-formula.md)
- [docs/platform-support.md](docs/platform-support.md)
- [hooks/security.bundle.mjs](hooks/security.bundle.mjs)
- [hooks/session-db.bundle.mjs](hooks/session-db.bundle.mjs)
- [hooks/session-extract.bundle.mjs](hooks/session-extract.bundle.mjs)
- [hooks/session-snapshot.bundle.mjs](hooks/session-snapshot.bundle.mjs)
- [openclaw.plugin.json](openclaw.plugin.json)
- [package.json](package.json)
- [server.bundle.mjs](server.bundle.mjs)
- [src/adapters/codex/hooks.ts](src/adapters/codex/hooks.ts)
- [src/adapters/codex/index.ts](src/adapters/codex/index.ts)
- [src/db-base.ts](src/db-base.ts)
- [src/executor.ts](src/executor.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/search/unified.ts](src/search/unified.ts)
- [src/session/analytics.ts](src/session/analytics.ts)
- [src/session/event-emit.ts](src/session/event-emit.ts)
- [src/session/extract.ts](src/session/extract.ts)
- [src/session/model-prices.json](src/session/model-prices.json)
- [src/session/pricing.ts](src/session/pricing.ts)
- [src/store.ts](src/store.ts)
- [src/types.ts](src/types.ts)
- [stats.json](stats.json)
- [tests/adapters/codex-external-mcp-routing.test.ts](tests/adapters/codex-external-mcp-routing.test.ts)
- [tests/adapters/codex.test.ts](tests/adapters/codex.test.ts)
- [tests/analytics/format-report.test.ts](tests/analytics/format-report.test.ts)
- [tests/core/executor.test.ts](tests/core/executor.test.ts)
- [tests/core/search.test.ts](tests/core/search.test.ts)
- [tests/executor.test.ts](tests/executor.test.ts)
- [tests/hook-runtime-resolution.test.ts](tests/hook-runtime-resolution.test.ts)
- [tests/hooks/codex-goal-compact.test.ts](tests/hooks/codex-goal-compact.test.ts)
- [tests/runtime.test.ts](tests/runtime.test.ts)
- [tests/session/detect-locale-esm.test.ts](tests/session/detect-locale-esm.test.ts)
- [tests/session/event-emit.test.ts](tests/session/event-emit.test.ts)
- [tests/session/extract-agent-usage.test.ts](tests/session/extract-agent-usage.test.ts)
- [tests/session/extract-multilang.test.ts](tests/session/extract-multilang.test.ts)
- [tests/session/pricing.test.ts](tests/session/pricing.test.ts)
- [tests/session/real-bytes-stats.test.ts](tests/session/real-bytes-stats.test.ts)
- [tests/session/session-goal.test.ts](tests/session/session-goal.test.ts)
- [tests/store.test.ts](tests/store.test.ts)
- [tests/util/db-base-platform-gate.test.ts](tests/util/db-base-platform-gate.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `context-mode` project. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the system.

## Core Architectural Terms

### Context Window Protection
The primary objective of the system: preventing the LLM's context window from being saturated by raw tool outputs. Instead of returning large data structures (like 50KB of JSON or a full directory listing) directly to the LLM, the system executes the logic in a sandbox and returns only the summarized result or a pointer to the indexed content.
- **Implementation**: Managed via tools like `ctx_execute`, `ctx_execute_file`, and `ctx_batch_execute`.
- **Code Pointer**: [package.json:5-5](), [.openclaw-plugin/openclaw.plugin.json:12-26]()

### Hook Lifecycle
A series of execution points where `context-mode` intercepts platform behavior to manage state and security.
1.  **SessionStart**: Initializes the session and injects routing rules.
2.  **PreToolUse**: Evaluates security policies and redirects generic tool calls to `context-mode` tools.
3.  **PostToolUse**: Captures events (file edits, command outputs) for the SessionDB.
4.  **PreCompact**: Triggered before the platform truncates history; builds a "Resume Snapshot" to maintain continuity.
- **Implementation**: Managed by the `hook` command which routes to platform-specific scripts.
- **Code Pointer**: [cli.bundle.mjs:1-5](), [src/session/extract.ts:72-81]()

### Resume Snapshot
A compact XML-formatted summary generated during the `PreCompact` hook. It contains prioritized "Context Entities" (P1-P4) that allow the LLM to recover its state after the platform clears its short-term memory.
- **Implementation**: Built by `hooks/session-snapshot.bundle.mjs`.
- **Code Pointer**: [package.json:85-85]()

---

## Code Entity Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities.

### Diagram: Request Flow and Code Entities
This diagram shows how a tool request flows through the system's core modules and bundles.

```mermaid
graph TD
    subgraph "Platform_Interface"
        A["LLM_Tool_Call"]
    end

    subgraph "Hook_System"
        B["session-extract.bundle.mjs"]
        C["security.bundle.mjs"]
    end

    subgraph "Server_Logic"
        D["server.bundle.mjs"]
        E["executor.ts (Polyglot)"]
        F["store.ts (FTS5)"]
        G["session-db.bundle.mjs"]
    end

    A --> C
    C --> D
    D --> E
    D --> F
    E --> B
    B --> G
```
**Sources:** [package.json:85-85](), [src/session/extract.ts:1-6](), [cli.bundle.mjs:1-10]()

### Diagram: Storage and Search Architecture
This diagram maps the "Knowledge Base" and "Session History" concepts to specific SQLite implementations.

```mermaid
graph LR
    subgraph "Storage_Engines"
        DB1[("SessionDB (better-sqlite3)")]
        DB2[("ContentStore (FTS5 + BM25)")]
    end

    subgraph "Logic_Implementation"
        H1["src/session/db.ts"]
        H2["src/store.ts"]
        S1["src/search/unified.ts"]
    end

    H1 --- DB1
    H2 --- DB2
    S1 --> H2
    
    subgraph "Search_Interface"
        Search["ctx_search"] --> S1
    end
```
**Sources:** [package.json:107-107](), [src/session/extract.ts:15-62](), [src/search/unified.ts:1-10]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BM25** | Best Matching 25; the ranking algorithm used by SQLite FTS5 for search relevance. | [package.json:21-22]() |
| **FTS5** | Full-Text Search version 5; the SQLite extension used for the knowledge base. | [package.json:5-5]() |
| **MCP** | Model Context Protocol; the standard for communication between LLMs and tools. | [package.json:106-106]() |
| **P1-P4** | Priority tiers for session events. P1 (Critical: rules, files, tasks) to P5 (Low). | [src/session/extract.ts:24-25]() |
| **Polyglot** | Refers to the execution engine supporting 12 languages (JS, TS, Python, Go, Rust, PHP, etc.). | [cli.bundle.mjs:154-170]() |
| **Routing Block** | Instructions injected to ensure the LLM uses `ctx_*` tools instead of raw shell commands. | [README.md:51-51]() |
| **Bytes Avoided** | Metrics tracking how much data was kept out of the context window. | [src/session/extract.ts:32-32]() |
| **Bytes Retrieved** | Metrics tracking the cost the model paid to access kept-out content. | [src/session/extract.ts:41-41]() |

---

## System Components

### Polyglot Executor
The engine responsible for running code in a temporary, sandboxed environment. It handles runtime detection (e.g., finding `bun`, `node`, or `python3`) and script execution across Windows and Unix.
- **Key Functions**: `detectRuntimes`, `resolveHookRuntime`, `resolveJavascriptRuntime`.
- **Sources**: [cli.bundle.mjs:154-170](), [cli.bundle.mjs:189-200]()

### ContentStore (FTS5)
Manages the search-optimized knowledge base. It handles chunking and indexing of content from files or URLs. It utilizes `better-sqlite3` for persistence.
- **Key Functionality**: Search fallback (Porter, Trigram, Fuzzy) and RRF fusion.
- **Sources**: [package.json:107-107](), [src/search/unified.ts:1-10]()

### SessionDB / Event Extractor
A system that captures 13 categories of events (e.g., `file_read`, `git`, `task`, `intent`) from tool calls. It calculates costs based on model-specific pricing and tracks "Bytes Avoided" to prove context savings.
- **Key Class/Interface**: `SessionEvent`, `extractFileAndRule`.
- **Sources**: [src/session/extract.ts:15-62](), [src/session/extract.ts:176-180]()

### Platform Adapters
The architecture that allows `context-mode` to support 17+ platforms. It abstracts differences in how hooks are registered and how tools are invoked (JSON stdin/stdout vs. TS Plugin).
- **Key Files**: `src/adapters/` directory, `package.json` entry points.
- **Sources**: [package.json:51-57](), [.openclaw-plugin/openclaw.plugin.json:1-10]()