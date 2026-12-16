<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 8 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



This section covers diagnosing and resolving runtime problems in claude-mem. It is organized into four sub-pages, each targeting a distinct subsystem:

- **[Common Issues](#8.1)** — Frequently encountered problems including installation failures, dependency issues (Python/ChromaDB), and connectivity problems.
- **[Worker Service Issues](#8.2)** — Troubleshooting worker startup failures, port conflicts, process crashes, and health check problems.
- **[Hook and Context Issues](#8.3)** — Debug hook execution failures, context injection problems, and `MEMORY.md` generation issues.
- **[Database and Search Problems](#8.4)** — Troubleshoot database corruption, migration failures, FTS5 search issues, and ChromaDB vector store problems.

For background on how these subsystems interact, see [System Architecture](#1.1).

---

## System Health Overview

The three runtime components that must be healthy for claude-mem to work are:

| Component | Check Command | Healthy Signal |
|-----------|--------------|---------------|
| Worker process | `npm run worker:status` | PID file valid + process alive [docs/public/troubleshooting.mdx:180-183]() |
| HTTP API | `curl http://127.0.0.1:<port>/api/health` | `{"status":"ok", "port": 37777, ...}` [docs/public/architecture-evolution.mdx:164-172]() |
| SQLite database | `sqlite3 ~/.claude-mem/claude-mem.db "PRAGMA integrity_check;"` | `ok` [docs/public/troubleshooting.mdx:250-253]() |

The system diagnostics can be automated by the built-in troubleshoot skill, which verifies worker status, database integrity, and port availability [docs/public/troubleshooting.mdx:12-18](). The `npx claude-mem install` and `repair` commands also run runtime checks for `Bun` and `uv` dependencies.

Sources: [docs/public/architecture-evolution.mdx:164-172](), [docs/public/troubleshooting.mdx:12-253]()

---

## Diagnostic Decision Tree

**Symptom → Subsystem** routing diagram:

```mermaid
flowchart TD
    S["Symptom reported"]
    S --> A["Is the worker running?\nnpm run worker:status"]
    A -- "No" --> B["Worker Service Issues\n(8.2)"]
    A -- "Yes" --> C["curl .../api/health\nreturns 200?"]
    C -- "No" --> B
    C -- "Yes" --> D["Does context appear\nat session start?"]
    D -- "No" --> E["Hook & Context Issues\n(8.3)"]
    D -- "Yes" --> F["Do MCP search tools\nreturn results?"]
    F -- "No" --> G["Database & Search\nProblems (8.4)"]
    F -- "Yes" --> H["Is the issue in\nthe viewer UI only?"]
    H -- "Yes" --> I["Check SSE / browser\nconsole errors"]
    H -- "No" --> J["Common Issues\n(8.1)"]
```

Sources: [docs/public/troubleshooting.mdx:32-52](), [docs/public/troubleshooting.mdx:88-115]()

---

## Key File Locations

All runtime state and logs are written under the directory defined by `CLAUDE_MEM_DATA_DIR` (defaulting to `~/.claude-mem/`):

| Path | Description |
|------|-------------|
| `.../claude-mem.db` | SQLite database (primary storage) [docs/public/troubleshooting.mdx:250-253]() |
| `.../settings.json` | Global configuration [docs/public/troubleshooting.mdx:32-34]() |
| `.../logs/` | Daily worker log files [docs/public/troubleshooting.mdx:44-47]() |
| `.../.worker.pid` | Worker process ID file |

Sources: [docs/public/troubleshooting.mdx:32-253]()

---

## Subsystem Map: Failure Mode to Code Entity

**Title**: Troubleshooting Ownership Map

```mermaid
flowchart TB
    subgraph HookLayer["Hook Layer (plugin/scripts/)"]
        CH["context-hook.js"]
        SH["save-hook.js"]
        VH["version-check.js"]
    end

    subgraph WorkerService["WorkerService (src/services/)"]
        WS["worker-service.ts"]
        SMgr["SessionManager"]
    end

    subgraph Agents["AI Agents (src/sdk/)"]
        SDK["SDKAgent.ts"]
        GP["GeminiProvider"]
    end

    subgraph StorageLayer["Storage Layer"]
        SS["SessionStore\n(SQLite)"]
        SR["SessionSearch\n(FTS5)"]
        DB[(claude-mem.db)]
    end

    subgraph SearchMCP["Search & MCP"]
        MCP["mcp-server.cjs"]
    end

    VH -->|"Version Check"| CH
    CH -->|"GET /api/context"| WS
    SH -->|"POST /api/observations"| WS

    WS --> SMgr
    WS --> SS
    SMgr --> SDK
    SDK --> GP

    SS --> DB
    WS --> SR
    SR --> DB

    MCP -->|"HTTP API"| WS
```

**Troubleshooting Routing by Symptom**:

| Symptom | Responsible Entity | File Reference |
|---------|-------------------|----------------|
| Context Injection Failure | `context-hook.js` | [docs/public/development.mdx:111-113]() |
| Port Conflict | `worker-service.ts` | [docs/public/troubleshooting.mdx:207-232]() |
| Missing Vector Search | `uv` / `chroma-mcp` | [docs/public/troubleshooting.mdx:116-146]() |
| Stuck Observations | `SDKAgent` / Queue | [docs/public/troubleshooting.mdx:288-305]() |
| Version Mismatch | `version-check.js` | [tests/infrastructure/version-consistency.test.ts:77-83]() |

Sources: [docs/public/troubleshooting.mdx:116-305](), [docs/public/development.mdx:111-113](), [tests/infrastructure/version-consistency.test.ts:77-83]()

---

## Automated Troubleshooting

The system provides several automated paths for recovery:

1.  **Troubleshoot Skill**: Inside Claude Code, describing a problem invokes an automated diagnostic and repair sequence [docs/public/troubleshooting.mdx:10-20]().
2.  **Repair Command**: `npx claude-mem repair` installs missing runtime dependencies and refreshes version markers.
3.  **CLI Recovery Tool**: For stuck observations, use the interactive CLI tool to manually trigger reprocessing [docs/public/troubleshooting.mdx:294-297]().
4.  **Force Reinstall**: If dependencies are stale, clearing `~/.claude/plugins/marketplaces/thedotmack/.install-version` forces a clean reinstall [docs/public/troubleshooting.mdx:153-156]().

Sources: [docs/public/troubleshooting.mdx:10-305]()

---

## Quick Diagnostic Commands

Run these in order when the root cause is unknown:

```bash
# 1. Check worker process status
npm run worker:status

# 2. HTTP health check (replace $PORT with your configured port)
curl http://127.0.0.1:$PORT/health

# 3. View recent log output
npm run worker:logs

# 4. Database integrity check
sqlite3 ~/.claude-mem/claude-mem.db "PRAGMA integrity_check;"

# 5. Verify dependencies
npx claude-mem status
```

Sources: [docs/public/troubleshooting.mdx:32-47](), [docs/public/troubleshooting.mdx:250-253]()

---

## Getting Further Help

If the sub-pages do not resolve the issue:

1.  Check for specific environment issues like `engines.node` requirements (>=20.0.0) [docs/public/development.mdx:12-12]().
2.  Verify if the issue is related to a specific IDE adapter.
3.  Submit an issue at [https://github.com/thedotmack/claude-mem/issues](https://github.com/thedotmack/claude-mem/issues) with the output of your diagnostic commands.

Sources: [docs/public/development.mdx:12-12]()

---

