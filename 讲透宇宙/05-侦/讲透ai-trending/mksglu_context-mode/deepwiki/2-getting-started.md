<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 2 Getting Started · fetched 2026-11-19 -->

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

