<!-- source: DeepWiki mcp.deepwiki.com · repo mksglu/context-mode · page 11 Development · fetched 2026-11-19 -->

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

