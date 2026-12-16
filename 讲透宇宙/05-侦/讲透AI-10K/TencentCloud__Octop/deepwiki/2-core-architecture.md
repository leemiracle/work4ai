<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/Octop · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/api/modules/preferences.ts](dashboard/src/api/modules/preferences.ts)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/api/routers/preferences.py](src/octop/api/routers/preferences.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [src/octop/infra/proactive/scheduler.py](src/octop/infra/proactive/scheduler.py)
- [src/octop/infra/server.py](src/octop/infra/server.py)
- [src/octop/infra/users/preferences.py](src/octop/infra/users/preferences.py)
- [tests/integration/test_preferences_api.py](tests/integration/test_preferences_api.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/proactive/test_scheduler.py](tests/unit/proactive/test_scheduler.py)
- [tests/unit/test_logging.py](tests/unit/test_logging.py)
- [tests/unit/users/test_preferences.py](tests/unit/users/test_preferences.py)
- [uv.lock](uv.lock)

</details>



Octop is designed as a **single-process, multi-tenant AI assistant platform**. It orchestrates a suite of specialized runtimes (the "Harness stack") into a unified service that provides a Web Dashboard, CLI, and multi-platform IM gateway (Feishu, DingTalk, Discord, etc.).

Instead of relying on external message brokers or complex distributed queues, Octop utilizes an in-process execution pipeline to route all interactions—whether from a WebSocket, a cron trigger, or an IM webhook—through a single, stateful runtime [README.md:83-85](). The entire control-plane state is managed via `~/.octop/octop.db` [README.md:85-85]().

Sources: [README.md:64-85](), [pyproject.toml:24-27]()

## System Composition

The system follows a strict "inward" dependency flow. Transport layers (API, CLI) call the domain logic (`infra/`), but the domain never depends on the transport.

### The Harness Stack
Octop acts as the composition root for four primary runtime libraries:
*   **harness-agent**: Agent runtime managing model routing, tools, skills, and conversation checkpointing [README.md:78-78]().
*   **harness-gateway**: Multi-platform IM channel bridge that normalizes incoming messages into a single processing pipeline [README.md:79-79]().
*   **harness-memory**: Hierarchical recall with full-text search, ensuring an agent's memory travels with its workspace [README.md:80-80]().
*   **harness-browser**: CDP-based browser automation with persistent profiles for web tasks [README.md:81-81]().

### Logical Layering
| Layer | Role | Primary Entities |
| :--- | :--- | :--- |
| **Transport** | Entry points for users and external systems. | `api/`, `cli/`, `launch.py` |
| **Orchestration** | Process lifecycle and singleton management. | `OctopServer`, `AppRuntime` |
| **Domain (Infra)** | Business logic, agent registries, and gateway processing. | `AgentManager`, `Gateway`, `CronManager` |
| **Persistence** | SQLite WAL-mode database and repository pattern. | `DBPool`, `RepoBundle` |

Sources: [README.md:64-85](), [pyproject.toml:24-27]()

## Architecture Mapping

### System Architecture & Entity Relationships
```mermaid
graph TD
    subgraph "Transport Space"
        Launch["launch.py"] --> FastAPIApp["FastAPI App (octop.api.app)"]
        Launch --> CLI["CLI (octop.cli.main)"]
    end

    subgraph "Code Entity Space (Domain)"
        OctopServer["OctopServer"] -- "owns" --> AppRuntime["AppRuntime"]
        AppRuntime -- "manages" --> AgentManager["AgentManager"]
        AppRuntime -- "manages" --> Gateway["Gateway"]
        AppRuntime -- "manages" --> CronManager["CronManager"]
        AppRuntime -- "manages" --> ProactiveCareScheduler["ProactiveCareScheduler"]
        AppRuntime -- "manages" --> UserManager["UserManager"]
        AgentManager -- "spawns" --> HarnessAgent["harness-agent"]
    end

    subgraph "Data Space"
        SharedServices["SharedServices"] -- "wraps" --> RepoBundle["RepoBundle"]
        RepoBundle -- "queries" --> OctopDB["octop.db (SQLite WAL / PostgreSQL)"]
    end

    FastAPIApp --> OctopServer
    OctopServer --> SharedServices
```
Sources: [src/octop/infra/server.py:79-87](), [src/octop/infra/server.py:104-117](), [src/octop/infra/server.py:180-195](), [pyproject.toml:24-27]()

## Boot Sequence

The `OctopServer` is responsible for the sequential initialization of all internal services. The order is strictly enforced to ensure dependencies (like the database and migrations) are available before agents or gateways are started.

1.  **Path Layout**: Resolves `~/.octop` and ensures directory structures exist [src/octop/infra/server.py:106-109]().
2.  **Configuration Loading**: Loads `config.json` and applies environment overrides [src/octop/infra/server.py:151-152]().
3.  **Expert and Subagent Catalogs**: Refreshes the `ExpertCatalog` and `SubagentCatalog` from their respective library roots [src/octop/infra/server.py:154-161]().
4.  **Plugin Manager**: Loads installed plugins and their dependencies [src/octop/infra/server.py:163-166]().
5.  **Database & Migrations**: Opens the database connection (SQLite or PostgreSQL) and runs schema migration scripts [src/octop/infra/server.py:178-179]().
6.  **Shared Services**: Builds `SharedServices` (containing `RepoBundle`) and wires them into core managers [src/octop/infra/server.py:180-180]().
7.  **App Runtime Initialization**: Instantiates `AgentManager`, `Gateway`, `CronManager`, `ProactiveCareScheduler`, and `UserManager` [src/octop/infra/server.py:181-195]().

### Boot Lifecycle Sequence
```mermaid
sequenceDiagram
    participant L as "launch.py"
    participant S as "OctopServer"
    participant P as "PathLayout"
    participant C as "OctopConfig"
    participant D as "DBPool/Migrator"
    participant SS as "SharedServices"
    participant AM as "AgentManager"
    participant G as "Gateway"
    participant CM as "CronManager"
    participant PCS as "ProactiveCareScheduler"
    participant UM as "UserManager"

    L->>S: "start()"
    S->>P: "ensure_root()"
    S->>C: "load_config()"
    S->>S: "refresh_catalogs()"
    S->>S: "load_plugins()"
    alt Setup Wizard Pending
        S->>S: "defer_control_plane_db()"
        S->>S: "_emit_wizard_password()"
    else Database Ready
        S->>D: "open_database(config, paths)"
        S->>D: "run_migrations(db)"
        S->>SS: "build_shared_services(db, paths)"
        S->>AM: "new(services, config)"
        S->>G: "new(services)"
        S->>CM: "new(services)"
        S->>PCS: "new(services)"
        S->>UM: "new(services)"
        S->>S: "AppRuntime(AM, G, CM, PCS, UM)"
    end
```
Sources: [src/octop/infra/server.py:106-195](), [src/octop/infra/setup/password_file.py:68-80](), [tests/integration/test_setup_wizard.py:125-138]()

## Detailed Subsystems (Child Pages)

For deeper technical dives into each architectural component, refer to the following child pages:

*   **[OctopServer & Launch Lifecycle](#2.1)** — Details on `OctopServer`, `AppRuntime`, `SharedServices`, and the complete boot lifecycle.
*   **[Database Layer](#2.2)** — SQLite WAL-mode pool, migration system (`NNN_description.sql` / `.pg.sql`), identity table rebuilds, and `RepoBundle`.
*   **[Message Processing & Gateway](#2.3)** — Inbound message flow from IM channels and web UI through `GlobalProcessor`, slash commands, HITL coordination, and session management.
*   **[IM Channels & Bridges](#2.4)** — Channel registration, `ChannelKey` platforms (Feishu, DingTalk, WeChat, Discord, etc.), QR quick-config flows, and response modes.

Sources: [src/octop/infra/server.py:79-195]()

---

