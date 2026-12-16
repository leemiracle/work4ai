<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · page 5 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/ai-memory-cli/src/cli.rs](crates/ai-memory-cli/src/cli.rs)
- [crates/ai-memory-cli/src/commands/continue_session.rs](crates/ai-memory-cli/src/commands/continue_session.rs)
- [crates/ai-memory-cli/src/commands/install_hooks.rs](crates/ai-memory-cli/src/commands/install_hooks.rs)
- [crates/ai-memory-cli/src/commands/install_mcp.rs](crates/ai-memory-cli/src/commands/install_mcp.rs)
- [crates/ai-memory-cli/src/commands/mod.rs](crates/ai-memory-cli/src/commands/mod.rs)
- [crates/ai-memory-cli/src/commands/resume.rs](crates/ai-memory-cli/src/commands/resume.rs)
- [crates/ai-memory-cli/src/commands/setup_agent.rs](crates/ai-memory-cli/src/commands/setup_agent.rs)
- [crates/ai-memory-cli/src/commands/show.rs](crates/ai-memory-cli/src/commands/show.rs)
- [crates/ai-memory-cli/src/commands/uninstall.rs](crates/ai-memory-cli/src/commands/uninstall.rs)
- [crates/ai-memory-cli/src/main.rs](crates/ai-memory-cli/src/main.rs)
- [docs/cookbook.md](docs/cookbook.md)
- [docs/install.md](docs/install.md)
- [docs/mcp-install.md](docs/mcp-install.md)
- [docs/support-matrix.md](docs/support-matrix.md)

</details>



The `ai-memory` binary is a single-entry point CLI that acts as a thin-client command dispatcher [crates/ai-memory-cli/src/main.rs:1-7](). It is designed to manage the lifecycle of the memory system, from initial installation and agent wiring to long-term data maintenance and retrieval.

The CLI uses a flat subcommand structure defined in `Cli` and `Command` enums [crates/ai-memory-cli/src/cli.rs:105-123]() where each command is responsible for a specific domain concern. It leverages a layered configuration system, ensuring that data directory paths and authentication tokens are resolved consistently across all operations [crates/ai-memory-cli/src/cli.rs:109-123]().

### Command Dispatch Architecture

The CLI follows a strict "no global state" pattern. Configuration is loaded once at startup and passed by reference to subcommand implementations. Fast-path commands like `Hook` and `HookDrain` bypass full configuration loading to minimize latency during agent lifecycle events.

Title: CLI Command Dispatch Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DISP["Command Dispatcher"]
        NL_CATS["Domain Subsystems"]
    end

    subgraph "Code Entity Space"
        A["main()"] --> B["parse_process()"]
        B --> C["Config::load()"]
        C --> D{"Command Enum Match"}
        
        D --> E["Command::Hook"]
        D --> F["Command::Serve"]
        D --> G["Command::Run"]
        D --> H["Command::Search"]
        
        E --> E_IMPL["commands::hook::run()"]
        F --> F_IMPL["commands::serve::run()"]
        G --> G_IMPL["commands::run::run()"]
        H --> H_IMPL["commands::search::run()"]
    end

    NL_DISP --> D
    NL_CATS --> E_IMPL
```
Sources: [crates/ai-memory-cli/src/main.rs:12-30](), [crates/ai-memory-cli/src/cli.rs:105-123]()

---

### Project Resolution Heuristics

Most CLI commands target a specific project. The CLI implements a sophisticated resolution strategy in `resolve_scope` to ensure that manual commands target the same project that automated agent hooks are currently writing to [crates/ai-memory-cli/src/commands/mod.rs:194-199]().

| Precedence | Source | Description |
| :--- | :--- | :--- |
| 1 | `--project` / `--workspace` | Explicit overrides provided via command flags [crates/ai-memory-cli/src/commands/mod.rs:183-189](). |
| 2 | `.ai-memory.toml` | The nearest marker file defining workspace and project identity [crates/ai-memory-cli/src/commands/mod.rs:132-136](). |
| 3 | Project Strategy | Derived via `basename(cwd)` or `repo-root` as defined in the marker. |
| 4 | Global Defaults | Fallback to default workspace and directory-based discovery. |

Sources: [crates/ai-memory-cli/src/commands/mod.rs:126-199]()

---

### Runtime Lifecycle and Completions

The binary starts inside `main()`, which builds a multi-threaded tokio runtime and invokes `ai_memory_cli::run()` [crates/ai-memory-cli/src/main.rs:12-30](). Upon exit, a zero timeout ensures that hanging stdio reads from MCP transport streams do not block process termination [crates/ai-memory-cli/src/main.rs:57-64]().

Furthermore, the CLI natively supports generating shell completion scripts via `ai-memory completions <shell>` by inspecting the derived clap command structure.

Title: Runtime Lifecycle and Completions (Natural Language to Code Entity Space)
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_RUN["Runtime Execution"]
        NL_COMP["Shell Completion Generation"]
    end

    subgraph "Code Entity Space"
        CE_MAIN["main()"] --> CE_BUILD["tokio::runtime::Builder"]
        CE_BUILD --> CE_RUN["run()"]
        
        CE_COMP["Command::Completions"] --> CE_IMPL["commands::completions::run()"]
        CE_IMPL --> CE_GEN["clap_complete::generate"]
    end

    NL_RUN --> CE_MAIN
    NL_COMP --> CE_COMP
```
Sources: [crates/ai-memory-cli/src/main.rs:12-30](), [crates/ai-memory-cli/src/main.rs:57-64]()

---

### Agent Integration Commands

These commands handle the wiring between `ai-memory` and various AI coding agents (e.g., Claude Code, Codex, Cursor), managing lifecycle hooks, MCP server registrations, and agent instructions.

*   **`install-hooks`**: Configures shell/PowerShell scripts to capture session data.
*   **`install-mcp`**: Generates registration snippets for agent configuration files.
*   **`setup-agent`**: Sets up complete agent wiring and instructions.
*   **`install-skills`**: Installs core-managed Agent Skills into agent-specific skill directories.
*   **`uninstall`**: Idempotently removes wiring from supported agents.

For details on `HookProfile`/`HookShape` variants, schema flavors, atomic config merging, and OpenClaw plugin generation, see **[Agent Integration Commands](#5.1)**.

Sources: [crates/ai-memory-cli/src/cli.rs:105-171]()

---

### Data Management Commands

These commands interact with the underlying SQLite store and Markdown wiki for manual data entry, maintenance, and system health checks.

*   **`write-page`**: Atomically updates a wiki page and re-indexes it in the store.
*   **`read-page`**: Retrieves and renders a markdown page.
*   **`search`**: Executes a full-text search using the SQLite FTS5 engine.
*   **`commit`**: Commits pending wiki changes to git.
*   **`forget-sweep`**: Manually triggers retention logic to prune decayed episodic memories.
*   **`reindex`**: Rebuilds the SQLite index from on-disk Markdown files.
*   **`compact`**: Reclaims free database pages and rebuilds FTS indexes.
*   **`serve`**: Starts the core HTTP/WebSocket server with transport options and background maintenance schedulers.

For details on the full command set including backups, re-indexing, pagination, and the `serve` options, see **[Data Management Commands](#5.2)**.

Sources: [crates/ai-memory-cli/src/cli.rs:105-171]()

---

### Managed Workstreams (`ai-memory run`)

The `run` subsystem provides a wrapper around agent binaries to maintain cross-harness session continuity.

*   **`run`**: Launches an agent in an opt-in managed workstream with sandboxing options.
*   **`continue`**: Resumes the most recently launched managed checkout.
*   **`resume`**: Interactively picks a recent managed workstream to launch.
*   **`show`**: Inspects workstreams using an interactive crossterm terminal picker.

For details on the portable event ledger, native resumption, workstream leases, and YOLO/AI-jail sandboxing, see **[Managed Workstreams (ai-memory run)](#5.3)**.

Sources: [crates/ai-memory-cli/src/cli.rs:105-171]()

---

### Native Hook Command & Local Spool

The `ai-memory hook` native command path avoids shell spawn overhead by reading event payloads directly from stdin. It handles local disk spooling with TTL/retry, drain locking, and incremental background drains.

For details on ingestion disposition, local spool mechanisms, and background drains, see **[Native Hook Command & Local Spool](#5.4)**.

Sources: [crates/ai-memory-cli/src/commands/mod.rs:59-62]()

---

### Marketplace Plugins (Claude Code / Codex)

The marketplace subsystem manages generated plugin manifests and bundled assets for ecosystem integration.

*   **`render-plugins`**: Renders `.claude-plugin` and `.codex-plugin` manifests, `hooks.json` configurations, and launcher scripts.

For details on plugin generation, `plugin_origin` detection, marketplace registries, and CI verification workflows, see **[Marketplace Plugins (Claude Code / Codex)](#5.5)**.

Sources: [crates/ai-memory-cli/src/commands/mod.rs:96]()

---

