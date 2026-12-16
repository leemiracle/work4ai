<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 6 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/registry.py](src/octop/cli/registry.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/experts/library/general-assistant/skills/octop-assistant/SKILL.md](src/octop/infra/agents/experts/library/general-assistant/skills/octop-assistant/SKILL.md)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [uv.lock](uv.lock)

</details>



The `octop` command-line interface (CLI) is the primary entry point for managing the Octop platform. Built on the [Click](https://click.palletprojects.com/) framework, it provides a unified command set for server orchestration, user management, agent operations, and system service integration. 

This page serves as a high-level reference for command groups, lazy-loading registry patterns, transport layers (offline/attach/embedded), CLI state handling, and interactive REPL utilities. Deep dives into specialized subsystems are covered in the respective child pages:
- For service daemon configuration, see [Service Management (systemd / launchd)](#6.1).
- For terminal WebSocket PTY integration, see [Terminal & PTY Sessions](#6.2).
- For binary self-updates and release channels, see [Self-Update & Version Management](#6.3).

---

## CLI Architecture & Lazy-Loading Registry

The CLI is structured to ensure fast startup times by avoiding eager imports of heavy dependencies (such as FastAPI, Uvicorn, or the agent harness) until a specific command is actually invoked. Command modules are registered lazily via dispatch wrappers in `src/octop/cli/main.py` and `src/octop/cli/registry.py`.

The following diagram bridges the high-level user interface commands to their underlying Python code entities:

**CLI to Code Entity Mapping**
```mermaid
graph TD
    User["User Terminal"] -- "octop run" --> CLI["octop.cli.main:cli"]
    CLI -- "lazy load" --> RunCmd["octop.cli.commands.run:run_cmd"]
    RunCmd -- "init" --> Server["octop.infra.server:OctopServer"]
    Server -- "wires" --> DB["octop.infra.db.pool:DBPool"]
    Server -- "starts" --> Gateway["octop.infra.gateway.processor:HarnessProcessor"]
    
    User -- "octop init" --> InitCmd["octop.cli.commands.init:init_cmd"]
    InitCmd -- "migrates" --> Migrator["octop.infra.db.migrate:run_migrations"]
    InitCmd -- "creates" --> UserRepo["octop.infra.db.repos.users:UserRepo"]
```
Sources: [pyproject.toml:96-97](), [src/octop/cli/main.py:1-25](), [src/octop/cli/commands/run.py:1-30]()

---

## Primary Commands & Transport Layers

Octop commands operate across different **transport layers** depending on whether they require a live running server or can execute directly against the underlying SQLite/PostgreSQL storage (offline mode):

| Command Group | Scope & Role | Key Code Entities / Support Modules |
| :--- | :--- | :--- |
| `octop run` | Starts the embedded web server, gateway, and schedulers in a single process. | `src/octop/cli/commands/run.py`(), `octop.infra.server:OctopServer`() |
| `octop init` | First-time setup wizard, directory layout creation, and admin seeding. | `src/octop/cli/commands/init.py`(), `octop.infra.utils.paths:PathLayout`() |
| `octop user` | User management (create, list, password reset) executed offline or via API. | `src/octop/cli/support/offline_ops.py`(), `octop.infra.db.repos.users:UserRepo`() |
| `octop provider` | Manage LLM provider credentials and synced models. | `src/octop/infra/agents/providers:ProviderStore`() |
| `octop agent` | Inspect and purge agent instances and isolated workspaces. | `src/octop/infra/agents/manager:AgentManager`() |
| `octop acp` | Starts an Agent Client Protocol server for IDE/terminal AI delegation. | `agent-client-protocol` package, `src/octop/api/routers/acp.py`() |
| `octop chats repl` | Interactive REPL for direct terminal-based conversation with agents. | `readline` history under `~/.octop/repl_history` [docs/configuration.md:14-14]() |
| `octop backup` | System-wide snapshot archive creation, verification, and rehydration. | `octop.infra.backup.system_archive:create_system_archive`() |
| `octop cron` | Schedule and test automated cron triggers from the CLI. | `octop.infra.cron.manager:CronManager`() |

The interaction between CLI offline operations and the storage layer is illustrated below:

**Offline Database Operations Mapping**
```mermaid
graph LR
    CLIUser["CLI User"] -- "octop user create" --> OfflineOps["octop.cli.support.offline_ops"]
    OfflineOps -- "opens pool" --> SqlitePool["octop.infra.db.pool:SqlitePool"]
    SqlitePool -- "executes query" --> DB[("octop.db / PostgreSQL")]
    OfflineOps -- "writes config" --> ConfigStore["octop.config:OctopConfig"]
```
Sources: [src/octop/cli/support/offline_ops.py:1-110](), [docs/configuration.md:1-25]()

---

## Service Management (systemd / launchd)

The `octop service` command group provides cross-platform daemon management, allowing Octop to run as a background service on Linux (`systemd`) and macOS (`launchd`). It handles automatic generation of unit files, `sudo` privilege escalation when modifying system directories, persistent linger settings, and active health probes.

For detailed architecture, configuration files, and troubleshooting steps, see [Service Management (systemd / launchd)](#6.1).

Sources: [src/octop/cli/commands/service.py:1-50](), [docs/configuration.md:20-22]()

---

## Terminal & PTY Sessions

The CLI and backend infrastructure power "Terminal AI+", exposing interactive shell sessions over WebSockets. This subsystem manages `_PtySession` lifecycle semantics, scrollback history buffers, grace periods for detachment, process-group cleanup, and cross-platform subprocess I/O abstraction.

For complete implementation details and sequence flows, see [Terminal & PTY Sessions](#6.2).

Sources: [README.md:61-61](), [src/octop/infra/utils/posix_compat.py:1-30]()

---

## Self-Update & Version Management

Octop includes built-in self-update capabilities driven by `self_update.py`. It verifies release channels, checks version manifests against the dashboard UI configuration (`UpdateConfig`), and executes atomic binary replacement.

For details on the update router, release channel resolution, and security checks, see [Self-Update & Version Management](#6.3).

Sources: [CHANGELOG.md:156-162](), [src/octop/cli/commands/update.py:1-40]()

---

