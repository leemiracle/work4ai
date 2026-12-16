<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 4 CLI Reference · fetched 2026-11-22 -->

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

