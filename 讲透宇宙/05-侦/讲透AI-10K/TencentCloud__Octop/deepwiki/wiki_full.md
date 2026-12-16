# Page: Octop Overview

# Octop Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Agent/Memory/Overview.tsx](dashboard/src/pages/Agent/Memory/Overview.tsx)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/assets/qrcode.png](docs/assets/qrcode.png)
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [uv.lock](uv.lock)

</details>



Octop is an open-source, self-hosted AI assistant platform designed for individuals, households, and small teams [README.md:42](). It operates as a single-process system that integrates a web dashboard, a Command Line Interface (CLI), multiple Instant Messaging (IM) channels (e.g., Feishu, DingTalk, QQ, WeChat, Discord), and cron-based automation [README.md:42]().

The project is built on the **Harness stack**, a suite of specialized runtimes that provide core intelligence, memory, gateway connectivity, and browser automation [README.md:103-107]():
- `octop-harness`: Agent runtime for model routing, tools, skills, and conversation checkpointing [README.md:103]().
- `octop-gateway`: Multi-platform IM channel bridge that normalizes incoming messages [README.md:104]().
- `octop-memory`: Hierarchical recall with full-text search and vector capabilities [README.md:105]().
- `octop-browser`: CDP-based browser automation with persistent profiles [README.md:106]().

Sources: [README.md:42-107](), [pyproject.toml:13-49]()

## Architecture Pillars

Octop is architected around several core pillars that bridge natural language interaction with local system execution:

1. **Multi-Agent Ecosystem**: Users can manage multiple agents, each with unique "Expert" personas, distinct workspaces, and specialized toolsets [README.md:50-52](). The system supports an expert library and SkillHub for package management [CHANGELOG.md:12-41]().
2. **Unified Message Processing**: Whether a message originates from the Web Dashboard, an IM bot, or a scheduled cron job, it is routed through a unified in-process message handling pipeline [README.md:69]().
3. **Local-First Persistence**: All state, including conversations, agent configurations, and credentials, is stored locally in a SQLite (WAL mode) database located at `~/.octop/octop.db` by default, with PostgreSQL supported as an optional control-plane backend [README.md:69]().
4. **Security & Isolation**: Features include JWT-based multi-user isolation, tool approval workflows (Human-in-the-Loop, HITL), shell command guardrails, and secure workspace boundaries [README.md:54]().

### System Component Map

The following diagram illustrates how high-level system concepts map to specific code entities and directory structures across the codebase.

**Diagram: Logical Architecture to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Ask my Ops Expert'"]
        B["'Schedule a daily report'"]
        C["'Browse the web'"]
    end

    subgraph "System Orchestration (src/octop/)"
        D["OctopServer"]
        E["AgentManager [src/octop/infra/agents/manager.py]"]
        F["CronManager [src/octop/infra/cron/]"]
        G["GlobalProcessor [src/octop/infra/gateway/processor.py]"]
    end

    subgraph "Resource & Data Space"
        H[".octop/octop.db (SQLite WAL)"]
        I["Expert Library [src/octop/infra/agents/experts/library/]"]
        J["Workspace [src/octop/infra/backend/]"]
    end

    A --> G
    B --> F
    C --> E
    G --> E
    E --> I
    E --> J
    D --> H
    F --> G
```
Sources: [README.md:67-70](), [src/octop/infra/agents/manager.py:1-20](), [pyproject.toml:13-49]()

## Key Capabilities

Octop provides a comprehensive suite of tools for AI-driven workflows:

| Capability | Description | Code Reference |
|:---|:---|:---|
| **Expert Library** | Pre-defined agent templates scanned at boot. | `src/octop/infra/agents/experts/library/` |
| **Connectors** | Integration with external services via OAuth and Model Context Protocol (MCP). | `src/octop/infra/connectors/` |
| **ACP Support** | Bidirectional Agent Client Protocol for IDE (Zed/OpenCode) integration. | `pyproject.toml:28-37` |
| **Remote Control** | Browser AI+ (Playwright) and Remote Desktop for GUI automation. | `pyproject.toml:36-37` |
| **Memory System** | Hierarchical recall with full-text search, powered by `octop-memory`. | `pyproject.toml:25` |
| **SkillHub** | Conversational skill manager for lifecycle management of skills. | `src/octop/infra/skills/` |
| **Knowledge Bases** | RAG over documents with vector embedding models. | `src/octop/` |

Sources: [pyproject.toml:13-49](), [README.md:46-65]()

### Data Flow: Inbound Message to Execution

This diagram demonstrates how an inbound request from a user (via the Web Dashboard or IM channel) is processed through the FastAPI layer and executed by the harness agent runtime.

**Diagram: Request Processing Pipeline**
```mermaid
sequenceDiagram
    participant U as "User (Web/IM)"
    participant API as "FastAPI Router [src/octop/api/routers/chat.py]"
    participant GP as "GlobalProcessor [src/octop/infra/gateway/processor.py]"
    participant AM as "AgentManager [src/octop/infra/agents/manager.py]"
    participant HA as "HarnessAgent"

    U->>API: "POST /chat or WebSocket"
    API->>GP: "process_message()"
    GP->>AM: "get_agent(agent_id)"
    AM->>HA: "run_task(prompt)"
    HA-->>GP: "Stream(Chunk)"
    GP-->>U: "SSE / WS Update"
```
Sources: [pyproject.toml:24](), [src/octop/infra/agents/manager.py:1-20]()

## Subsystem Relationships

Octop's internal modules follow a strict architectural dependency flow: transport layers (API/CLI) depend on the domain core (`infra/`), which in turn depends on utility modules and configuration layers.

*   **`OctopServer`**: The central composition root that initializes all singletons (Database, AgentManager, Gateway) during the system boot sequence.
*   **`AgentManager`**: Manages the lifecycle of `HarnessAgent` instances, handling configuration assembly, hot-reloading when provider settings change, and graph recompilation [src/octop/infra/agents/manager.py:1-20]().
*   **`PathLayout`**: Defines the directory structure for logs, databases, and agent workspaces within the `~/.octop` directory.

Sources: [src/octop/infra/agents/manager.py:1-20]()

## Exploration Guide

For deeper technical details, refer to the following child pages:

*   [Getting Started](#1.1) — Installation methods via scripts, Docker, or PyPI, first-run setup wizard, CLI init, and the `~/.octop` directory layout.
*   [Configuration Reference](#1.2) — Reference for `config.json`, `OctopConfig` dataclasses, environment overrides, path layouts, database options, TLS, backups, and timezone settings.

Sources: [README.md:67-83](), [pyproject.toml:1-49]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [desktop/src/build/darwin/dmg-background.jpeg](desktop/src/build/darwin/dmg-background.jpeg)
- [docker/README.md](docker/README.md)
- [docker/README_CN.md](docker/README_CN.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/docker_build.sh](docker/docker_build.sh)
- [scripts/install-octop.sh](scripts/install-octop.sh)
- [scripts/install.bat](scripts/install.bat)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [src/octop/api/routers/setup.py](src/octop/api/routers/setup.py)
- [src/octop/infra/setup/password_file.py](src/octop/infra/setup/password_file.py)
- [tests/integration/test_setup_wizard.py](tests/integration/test_setup_wizard.py)
- [tests/support/auth.py](tests/support/auth.py)
- [tests/unit/test_wizard_password.py](tests/unit/test_wizard_password.py)

</details>



## Purpose and Scope

This page covers the complete installation, initialization, and first-run configuration workflow for Octop. Octop is engineered around a self-contained isolation model where all runtime state, virtual environments, configuration files, and agent workspaces are housed within a single directory (`~/.octop`). By leveraging the `uv` package manager, the installation process avoids mutating system-level Python environments.

Sources: [scripts/install.sh:7-11](), [scripts/install.ps1:5-5]()

---

## Installation Methods

Octop provides three primary deployment vectors: automated shell/PowerShell scripts, containerized Docker deployments, and direct installation via PyPI.

### 1. Script-based Installation (macOS, Linux, Windows)
The automated installers (`scripts/install.sh`, `scripts/install.ps1`, `scripts/install.bat`) handle the end-to-end bootstrap sequence:
- **`uv` Bootstrap**: Verifies or installs `uv` into user space (`~/.local/bin` or `%LOCALAPPDATA%\uv`) without requiring root/Administrator privileges.
- **Virtual Environment**: Creates an isolated Python `3.12` virtual environment at `$OCTOP_HOME/venv` [scripts/install.sh:14-17]().
- **Dependency Resolution**: Installs `octop` along with optional extras (such as `[browser]` for Playwright Chromium support). If a system-level Chrome or Chromium binary is detected, the heavy Playwright browser download is automatically bypassed to conserve disk space [scripts/install.bat:127-130]().
- **Shim Linking**: Exposes the `octop` CLI binary by linking or wrapping it in `$OCTOP_HOME/bin`, adding it to the user's `PATH` [scripts/install.sh:9-10](), [scripts/install.bat:141-152]().

Sources: [scripts/install.sh:7-17](), [scripts/install.ps1:19-22](), [scripts/install.bat:7-10](), [scripts/install.bat:127-130](), [scripts/install.bat:141-152]()

### 2. Docker Deployment
For containerized or cloud environments, Octop provides a multi-stage `Dockerfile` and a `docker-compose.yml` configuration [docker/README.md:9-15]().
- **Environment & Persistence**: The container maps the host's `~/.octop` directory to `/data/.octop` inside the container. The `HOME` environment variable must be explicitly set to `/data` so that `~/.octop` resolves correctly to the data volume [docker/README.md:55-59]().
- **First-Run Entrypoint**: The container entrypoint script (`docker-entrypoint.sh`) executes database initialization and self-healing tasks upon container startup [docker/README.md:15-17]().

Sources: [docker/README.md:9-17](), [docker/README.md:55-59]()

### 3. PyPI Installation
Advanced users can manually install Octop using `uv` or `pip`:
```bash
uv pip install octop[browser]
```
The `[browser]` requirement specification pulls in required rendering and automation dependencies.

Sources: [scripts/install.bat:101-104]()

---

## First-Run Setup Wizard

When Octop boots for the first time against an empty database (`user_count == 0`), it enters an initial setup lockdown mode. The frontend SPA (`SetupPage`) and backend setup routers (`src/octop/api/routers/setup.py`) govern this transition.

### Lifecycle Implementation & Wizard Security
1. **Password Generation**: The backend function `ensure_password` in `src/octop/infra/setup/password_file.py` generates a cryptographically secure token using `secrets.token_urlsafe` and writes it to `octop-login.txt` inside `OCTOP_HOME` with strict `0o600` permissions [src/octop/infra/setup/password_file.py:18-36]().
2. **Self-Healing Boot**: At server startup, `boot_self_heal` verifies whether users exist. If no users are registered, it guarantees the existence of `octop-login.txt` and surfaces the temporary password for administrative access [src/octop/infra/setup/password_file.py:68-81](). The file is intentionally retained as a permanent audit trail and is never deleted upon completion [src/octop/infra/setup/password_file.py:75-76]().
3. **Wizard Endpoints**:
   - `/api/setup/verify-password`: Validates the password from `octop-login.txt` and issues a short-lived `wizard_token` via `VerifyBody` [src/octop/api/routers/setup.py:27-28](), [tests/integration/test_setup_wizard.py:27-35]().
   - `/api/setup/initial-admin`: Requires the `wizard_token` to register the primary administrator account using `SetupBody` [src/octop/api/routers/setup.py:31-41](), [tests/integration/test_setup_wizard.py:57-76]().
   - `/api/setup/finish`: Persists initial model/provider drafts (`ProviderDraftBody`) and concludes the setup wizard workflow [src/octop/api/routers/setup.py:51-62](), [tests/integration/test_setup_wizard.py:178-189]().

Title: "System Initialization and Setup Flow"
```mermaid
graph TD
    subgraph "Shell Space"
        A["install.sh / install.bat"] -->|creates| B["~/.octop/venv"]
        B -->|executes| C["octop init"]
        C -->|invokes| D["ensure_password() in password_file.py"]
    end

    subgraph "OctopServer Runtime"
        E["OctopServer.start()"] --> F["boot_self_heal()"]
        F -->|checks UserManager.count()| G{User Count == 0?}
        G -- Yes --> H["Enable SetupLockdownMiddleware"]
        G -- No --> I["Normal JWT Auth Pipeline"]
    end

    subgraph "FastAPI Setup Router [src/octop/api/routers/setup.py]"
        J["POST /api/setup/verify-password"] --> K["Validate octop-login.txt"]
        K -->|Issue wizard_token| L["POST /api/setup/initial-admin"]
        L -->|Create Admin & Default Agent| M["POST /api/setup/finish"]
    end

    D -.->|Writes File| N["~/.octop/octop-login.txt"]
    N -.->|Reads Password| J
    H -.->|Blocks Non-Setup Routes| J
```
Sources: [src/octop/infra/setup/password_file.py:18-81](), [src/octop/api/routers/setup.py:27-62](), [tests/integration/test_setup_wizard.py:27-189]()

---

## CLI Initialization

The `octop` Click-based CLI utility provides lifecycle commands for bootstrapping and running the server:
- **`octop init`**: Instantiates the `PathLayout` directory tree, initializes the SQLite control-plane database, and executes initial database migrations.
- **`octop run`**: Boots the FastAPI application server, attaches core services, and starts the `OctopServer` orchestration graph.
- **`octop service install`**: Automatically generates and registers platform-specific daemon definitions (`systemd` unit files on Linux or `launchd` plists on macOS) to run Octop as a background service.

Sources: [src/octop/api/routers/setup.py:13-17](), [docker/README.md:74-74]()

---

## Directory Layout (`~/.octop`)

All runtime data, database instances, workspace configurations, and logs are centralized inside the `OCTOP_HOME` path (defaulting to `~/.octop`).

| Path | Description |
|:---|:---|
| `config.json` | Global configuration file storing server parameters, providers, and feature flags. |
| `octop.db` | Primary SQLite database operating in WAL mode for concurrent read/write transactions. |
| `venv/` | Isolated Python virtual environment managed by `uv`. |
| `bin/` | Contains the `octop` shim wrapper script. |
| `workspaces/` | Isolated file system roots for individual agents containing memory and prompt files (`SOUL.md`, `IDENTITY.md`, etc.). |
| `backups/` | Archive storage for system snapshots generated via the Backup & Restore API. |
| `octop-login.txt` | Temporary initialization password file consumed by the setup wizard [src/octop/infra/setup/password_file.py:9-15](). |

Title: "Path Layout and Data Management Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        DIR["Data Root (~/.octop)"]
        CONF["config.json"]
        DB["octop.db"]
        VENV["venv/"]
        WORKSPACES["workspaces/"]
        WIZARD_TXT["octop-login.txt"]
    end

    subgraph "Code Entity Space"
        PL["PathLayout [octop.infra.utils.paths]"]
        OC["OctopConfig [octop.config]"]
        DBP["open_database()"]
        PW["password_file.py"]
    end

    DIR --> PL
    PL -->|config_path| CONF
    PL -->|db_path| DB
    PL -->|venv_dir| VENV
    PL -->|agent_workspace_root| WORKSPACES
    PL -->|root / WIZARD_FILE_NAME| WIZARD_TXT

    OC -->|initialized via| PL
    DBP -->|targets| PL
    PW -->|reads/writes| WIZARD_TXT
```
Sources: [scripts/install.sh:14-16](), [src/octop/infra/setup/password_file.py:9-15](), [src/octop/api/routers/setup.py:107-109]()

---

## Connector Probing and Initial Provider Setup

During the final phase of the setup wizard, administrators can configure default Large Language Model (LLM) providers or test integrations. Octop evaluates provider parameters and validates credentials using `probe_provider_row` from `src/octop/infra/agents/providers/probe.py` [src/octop/infra/agents/providers/probe.py:15-15](). The setup router exposes endpoint bindings such as `/api/setup/test-provider` to verify connectivity before committing configuration state [src/octop/api/routers/setup.py:64-70]().

Sources: [src/octop/infra/agents/providers/probe.py:15-15](), [src/octop/api/routers/setup.py:64-70]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/gateway/media/attachment_hints.py](src/octop/infra/gateway/media/attachment_hints.py)
- [src/octop/infra/gateway/media/backend_files.py](src/octop/infra/gateway/media/backend_files.py)
- [src/octop/infra/gateway/process/harness_request.py](src/octop/infra/gateway/process/harness_request.py)
- [tests/unit/api/test_setup_main_agent.py](tests/unit/api/test_setup_main_agent.py)
- [tests/unit/api/test_terminal_sessions.py](tests/unit/api/test_terminal_sessions.py)
- [tests/unit/cli/test_init_cmd.py](tests/unit/cli/test_init_cmd.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [tests/unit/cli/test_service_cmd.py](tests/unit/cli/test_service_cmd.py)
- [tests/unit/db/test_db_factory.py](tests/unit/db/test_db_factory.py)
- [tests/unit/gateway/test_attachment_hints.py](tests/unit/gateway/test_attachment_hints.py)
- [tests/unit/gateway/test_backend_files.py](tests/unit/gateway/test_backend_files.py)
- [tests/unit/gateway/test_media_preview.py](tests/unit/gateway/test_media_preview.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



## Purpose and Scope
This page serves as the definitive technical reference for Octop's process-level configuration subsystem. It details the structure of `~/.octop/` managed by `PathLayout`, the schema and dataclasses defined in `octop.config` (`OctopConfig`, `DatabaseConfig`, `TlsConfig`, `BackupConfig`), environment variable overrides, database selection (SQLite WAL-mode vs. PostgreSQL), TLS/SSL certificate handling, automatic system backups, timezone settings, and workspace path security guards.

---

## 1. Filesystem Layout (`PathLayout`)

Octop centralizes all persistent state under a configurable home directory (defaulting to `~/.octop/`), which is initialized on first server start or via `octop init` [docs/configuration.md:3-5](). Most sub-paths are exposed as properties on the `PathLayout` class in `octop.infra.utils.paths` [docs/configuration.md:52-54]().

```
~/.octop/
├── config.json              # Process-level settings (host, port, CORS, DB, TLS) [docs/configuration.md:10-10]()
├── env                      # Optional dotenv applied before config.json [docs/configuration.md:11-11]()
├── octop.db                 # SQLite database (users, agents, providers, sessions, audit) [docs/configuration.md:12-12]()
├── cli_state.json           # CLI token and pinned defaults [docs/configuration.md:13-13]()
├── repl_history             # Readline history for chats REPL [docs/configuration.md:14-14]()
├── secrets/
│   └── jwt_secret           # 32-byte random JWT signing secret [docs/configuration.md:15-16]()
├── agents/<agent_id>/       # Per-agent workspace (LangGraph state, attachments) [docs/configuration.md:17-17]()
├── plugins/                 # Installed third-party plugins [docs/configuration.md:18-18]()
├── ssl/                     # Self-signed certificates when enabled [docs/configuration.md:19-19]()
└── octop.log                # Foreground log output [docs/configuration.md:21-21]()
```

The root directory location can be overridden globally using the `OCTOP_HOME` environment variable [docs/configuration.md:52-52]().

Sources: [docs/configuration.md:1-55](), [src/octop/config.py:1-12]()

---

## 2. Configuration Merging Logic & Dataclasses

Octop parses process configuration through `load_config()`, which combines internal dataclass defaults, persistent settings from `config.json`, and process environment overrides [src/octop/config.py:125-151](), [tests/unit/test_config.py:13-37]().

### Configuration Assembly Flow

Title: "Configuration Assembly Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ENV["EnvironmentVariables"]
        FILE["ConfigFileOnDisk"]
        DEF["HardcodedDefaults"]
    end

    subgraph "CodeEntitySpace"
        LC["load_config"]:::function
        OC["OctopConfig"]:::class
        DBP["DatabaseConfig"]:::class
        TLSP["TlsConfig"]:::class
    end

    DEF --> LC
    FILE -- "json.loads" --> LC
    LC --> DBP
    LC --> TLSP
    DBP --> OC
    TLSP --> OC
    ENV --> OC

    classDef function fill:none,stroke:#333,stroke-width:2px;
    classDef class fill:none,stroke:#333,stroke-width:2px;
```

Sources: [src/octop/config.py:125-151](), [tests/unit/test_config.py:13-37]()

---

## 3. Core Settings & Dataclasses (`OctopConfig`)

The primary configuration container is `OctopConfig`, complemented by specialized nested dataclasses [src/octop/config.py:125-151]().

### `OctopConfig` Fields
* `bind_host`: IP address or interface binding (default: `"127.0.0.1"`, use `"0.0.0.0"` for LAN/Docker access) [docs/configuration.md:63-63](), [src/octop/config.py:126-126]().
* `port`: HTTP listener port (default: `8088`, `0` requests an OS-assigned ephemeral port) [docs/configuration.md:64-64](), [src/octop/config.py:127-127]().
* `log_level`: Logging verbosity threshold (`debug`, `info`, `warning`, `error`) [docs/configuration.md:65-65](), [src/octop/config.py:128-128]().
* `default_timezone`: Process default timezone for dashboard timestamps, cron scheduling, and the harness (default: `"Asia/Shanghai"`) [docs/configuration.md:70-70](), [src/octop/config.py:133-133]().
* `max_upload_mb`: Process-wide ceiling for chat attachments, IM inbound files, and RAG documents (default: `100` MB) [docs/configuration.md:74-74](), [src/octop/config.py:144-144]().
* `require_setup_password`: Toggles the setup wizard password gate on first-run [docs/configuration.md:73-73](), [src/octop/config.py:137-137]().

Sources: [docs/configuration.md:56-127](), [src/octop/config.py:125-151]()

---

## 4. Database Configuration (`DatabaseConfig`)

Octop supports `sqlite` (default) and `postgresql` via `DatabaseConfig` [src/octop/config.py:40-51]().

### SQLite and PostgreSQL Resolution
* **SQLite**: Configured via `sqlite_path`. Relative paths are resolved against `octop_root` via `DatabaseConfig.resolve_sqlite_path()` [src/octop/config.py:44-44](), [src/octop/config.py:60-64](). SQLite operates in WAL mode for concurrent performance.
* **PostgreSQL**: Selected by setting `driver: "postgresql"`. Connection parameters can be specified via discrete fields (`host`, `port`, `database`, `user`, `password`) or a unified DSN string via `url` or `OCTOP_DATABASE_URL` [src/octop/config.py:45-50](), [src/octop/config.py:65-74]().

### Database Backend Selection Flow

Title: "Database Backend Selection Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ENV_DSN["OCTOP_DATABASE_URL"]
        CFG_DRV["config.json Driver Setting"]
    end

    subgraph "CodeEntitySpace"
        DB_CFG["DatabaseConfig"]:::class
        OPEN_DB["open_database"]:::function
        SQLITE_POOL["SQLitePool"]:::class
        PG_POOL["PostgresPool"]:::class
    end

    ENV_DSN --> DB_CFG
    CFG_DRV --> DB_CFG
    DB_CFG --> OPEN_DB
    OPEN_DB -- "is_sqlite" --> SQLITE_POOL
    OPEN_DB -- "is_postgresql" --> PG_POOL

    classDef function fill:none,stroke:#333,stroke-width:2px;
    classDef class fill:none,stroke:#333,stroke-width:2px;
```

Sources: [src/octop/config.py:40-74](), [src/octop/infra/db/factory.py:10-15]()

---

## 5. TLS and Backup Configuration

### TLS Configuration (`TlsConfig`)
Managed by `TlsConfig`, supporting manual certificates (`cert_file`, `key_file`) or automated ACME Let's Encrypt generation (`domains`, `acme_staging`, `http_port`) [src/octop/config.py:77-89]().

### Backup Configuration (`BackupConfig`)
Defines automatic system backup behavior under `BackupConfig` [src/octop/config.py:92-104]():
* `auto_enabled`: Master switch for scheduled backups (default: `false`) [src/octop/config.py:95-95]().
* `schedule`: Cron or interval specifier (default: `"cron:0 4 * * *"`) [src/octop/config.py:96-96]().
* `retention_count`: Number of snapshot archives to retain (default: `7`) [src/octop/config.py:97-97]().
* Include flags: `include_config`, `include_workspaces`, `include_skill_packages`, `include_plugins`, `include_knowledge`, `include_chats` [src/octop/config.py:98-103]().

Sources: [src/octop/config.py:77-104](), [tests/unit/test_config.py:44-73]()

---

## 6. Environment Overrides and Dotenv

Octop loads optional environment variables from `~/.octop/env` at server start before reading `config.json` [docs/configuration.md:11-11](), [docs/configuration.md:24-25](). Environment variables prefixed with `OCTOP_` take precedence over matching keys in `config.json` [docs/configuration.md:130-131]().

Key environment variables include:
* `OCTOP_HOME`: Root installation directory (`~/.octop`) [docs/configuration.md:135-135]()
* `OCTOP_BIND_HOST`: Bind address override [docs/configuration.md:136-136]()
* `OCTOP_PORT`: Listen port override [docs/configuration.md:137-137]()
* `OCTOP_LOG_LEVEL`: Log severity (`debug`, `info`, `warning`, `error`) [docs/configuration.md:138-138]()
* `OCTOP_DATABASE_URL`: Full PostgreSQL DSN string [src/octop/config.py:23-23]()

Sources: [docs/configuration.md:11-46](), [src/octop/config.py:22-31]()

---

## 7. Path Guards & Workspace Security

To prevent unauthorized access to sensitive host files by agents or the dashboard, Octop enforces filesystem path validation in `octop.infra.gateway.media.backend_files` [src/octop/infra/gateway/media/backend_files.py:41-104]().

* `is_blocked_host_download_path()` checks absolute host paths against disallowed system prefixes (e.g., `/users/`, `/tmp/`, `/home/`, `c:/windows/temp/`) [src/octop/infra/gateway/media/backend_files.py:44-59](), [src/octop/infra/gateway/media/backend_files.py:81-103]().
* Workspaces are sandboxed under agent-specific directories with file access strictly routed through `inbound/` and `outbound/` subdirectories [src/octop/infra/gateway/media/backend_files.py:7-14](), [src/octop/infra/gateway/media/backend_files.py:168-178]().

Sources: [src/octop/infra/gateway/media/backend_files.py:41-104](), [src/octop/infra/gateway/media/backend_files.py:168-178]()

---

# Page: Core Architecture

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

# Page: OctopServer & Launch Lifecycle

# OctopServer & Launch Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/preferences.ts](dashboard/src/api/modules/preferences.ts)
- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [src/octop/api/routers/preferences.py](src/octop/api/routers/preferences.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/proactive/scheduler.py](src/octop/infra/proactive/scheduler.py)
- [src/octop/infra/server.py](src/octop/infra/server.py)
- [src/octop/infra/users/preferences.py](src/octop/infra/users/preferences.py)
- [tests/integration/test_preferences_api.py](tests/integration/test_preferences_api.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [tests/unit/proactive/test_scheduler.py](tests/unit/proactive/test_scheduler.py)
- [tests/unit/test_logging.py](tests/unit/test_logging.py)
- [tests/unit/users/test_preferences.py](tests/unit/users/test_preferences.py)

</details>



The **OctopServer** is the process-level orchestrator of the Octop platform, defined in `src/octop/infra/server.py` [src/octop/infra/server.py:1](). It manages the transition from a cold configuration state to a fully functional multi-user, multi-agent environment. Octop follows a single-process model where the web server (FastAPI), agent runtimes, IM gateways, and background schedulers coexist within the same `asyncio` loop.

---

## 1. The Composition Root: `launch.py`

`launch.py` serves as the entry point for the application, responsible for wiring together the domain logic (`OctopServer`) and the transport layer (FastAPI).

### Execution Flow
1. **Environment Setup**: It initializes the `PathLayout` (`src/octop/infra/utils/paths.py`) to determine where configuration, logs, and databases reside [src/octop/infra/server.py:106]().
2. **Server Instantiation**: Creates an instance of `OctopServer` [src/octop/infra/server.py:86]().
3. **App Building**: Calls `build_app(server)` (`src/octop/api/app.py`) to create the FastAPI instance, injecting the server into `app.state.octop_server` [src/octop/api/app.py:97]().
4. **Uvicorn Integration**: Starts the ASGI server to handle HTTP and WebSocket traffic [src/octop/api/app.py:1-2]().

Sources: `src/octop/infra/server.py`, `src/octop/api/app.py`

---

## 2. OctopServer Boot Sequence

The `OctopServer.start()` method executes an asynchronous startup sequence that initializes subsystems in strict dependency order: `PathLayout` → migrations → `AgentManager` → `Gateway` → `CronManager` → `ProactiveCareScheduler` → `UserManager`.

### Phase 1: Infrastructure & Data
* **PathLayout**: Ensures the root directory (`~/.octop`) and subdirectories (logs, plugins, experts) exist [src/octop/infra/server.py:146]().
* **Logging**: Sets up `SizeTimedRotatingFileHandler` for `octop.log` with retention policies [src/octop/infra/server.py:150]().
* **Configuration**: Loads `config.json` via `load_config` from `octop.config` [src/octop/infra/server.py:17]().
* **Wizard Password**: If setup is required, ensures the wizard token file exists [src/octop/infra/server.py:30]().
* **Migrations**: Runs control-plane database migrations via `run_migrations` [src/octop/infra/server.py:24]().
* **SharedServices**: Constructs the `SharedServices` bundle containing database repositories and global configuration [src/octop/infra/server.py:25]().

### Phase 2: Catalogs & Plugins
* **ExpertCatalog**: Scans built-in and market directories for agent templates [src/octop/infra/server.py:18]().
* **SubagentCatalog**: Loads definitions for hierarchical agent collaboration [src/octop/infra/server.py:21]().
* **PluginManager**: Loads installed plugins and hooks [src/octop/infra/server.py:20]().

### Phase 3: Runtime Singletons (`AppRuntime`)
The server assembles the `AppRuntime` container holding live background coordinators:
* `AgentManager`: Registry for active agent runtimes [src/octop/infra/server.py:19]().
* `Gateway`: Manages IM channel ingress and routing [src/octop/infra/server.py:26]().
* `CronManager`: Wraps `APScheduler` for timed jobs [src/octop/infra/cron/manager.py]().
* `ProactiveCareScheduler`: Triggers autonomous caring messages [src/octop/infra/proactive/scheduler.py:134]().
* `UserManager`: Handles authentication and user roles [src/octop/infra/users/manager.py]().

Sources: `src/octop/infra/server.py`, `src/octop/config.py`, `src/octop/infra/proactive/scheduler.py`

---

## 3. System Entity Mapping

This diagram bridges natural language subsystem concepts to their underlying code entities and files.

### Launch Lifecycle Code Mapping Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CompositionRoot"] --> B["BootSequence"]
        B --> C["RuntimeSingletons"]
    end

    subgraph "CodeEntitySpace"
        LP["launch.py"] --> OS["OctopServer.start()"]
        OS --> PL["infra/utils/paths.py:PathLayout"]
        OS --> MIG["infra/db/migrate.py:run_migrations"]
        OS --> SS["infra/db/services.py:SharedServices"]
        OS --> AM["infra/agents/manager.py:AgentManager"]
        OS --> GW["infra/gateway/gateway.py:Gateway"]
        OS --> CM["infra/cron/manager.py:CronManager"]
        OS --> PCS["infra/proactive/scheduler.py:ProactiveCareScheduler"]
        OS --> UM["infra/users/manager.py:UserManager"]
    end

    A -.-> LP
    B -.-> OS
    C -.-> AM
    C -.-> GW
    C -.-> CM
    C -.-> PCS
    C -.-> UM
```
Sources: `src/octop/infra/server.py`, `src/octop/infra/utils/paths.py`, `src/octop/infra/db/services.py`

---

## 4. AppRuntime & SharedServices

Octop separates static infrastructure from live runtime components.

### SharedServices (Static Persistence Layer)
Defined in `src/octop/infra/db/services.py`, this class aggregates repository bundles and configuration [src/octop/infra/server.py:25](). It is injected into managers upon initialization.

### AppRuntime (Live Stateful Services)
Defined in `src/octop/infra/server.py`, this dataclass maintains background execution loops and active protocol handlers.

| Entity | Code Identifier | Responsibility |
| :--- | :--- | :--- |
| **Agent Registry** | `agent_registry` | Manages `AgentManager` instance and agent lifecycles [src/octop/infra/server.py:19]() |
| **IM Gateway** | `gateway` | Routes external inbound messages through `Gateway` [src/octop/infra/server.py:26]() |
| **Task Runner** | `cron_manager` | Schedules recurring tasks via `CronManager` [src/octop/infra/cron/manager.py]() |
| **User Manager** | `user_manager` | Handles authentication flows via `UserManager` [src/octop/infra/users/manager.py]() |
| **Proactive Care** | `proactive_scheduler` | Manages background episode analysis via `ProactiveCareScheduler` [src/octop/infra/proactive/scheduler.py:134]() |

Sources: `src/octop/infra/server.py`, `src/octop/infra/db/services.py`

---

## 5. Proactive Care Lifecycle

The `ProactiveCareService` operates outside the standard ReAct agent loops to drive autonomous user engagement.

### Logic Flow
1. **Trigger**: `ProactiveCareScheduler` computes random trigger intervals within user-configured active hours [src/octop/infra/proactive/scheduler.py:44]().
2. **Memory Retrieval**: Fetches recent memory episodes from the agent storage backend [src/octop/infra/proactive/service.py:140]().
3. **Deduplication**: Filters out already pushed episodes using `CarePushRepo` [src/octop/infra/proactive/service.py:161]().
4. **Selection**: `EpisodePicker` ranks episodes by intensity [src/octop/infra/proactive/service.py:177]().
5. **Generation**: Uses a lightweight LLM call to draft a concise message [src/octop/infra/proactive/service.py:190]().
6. **Delivery**: Dispatches the care message via the `Gateway` [src/octop/infra/proactive/scheduler.py:134]().

### Proactive Care Mapping Diagram
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        D1["SchedulerTrigger"] --> D2["EpisodeSelection"]
        D2 --> D3["MessageDelivery"]
    end

    subgraph "CodeEntitySpace"
        PCS["infra/proactive/scheduler.py:ProactiveCareScheduler"] -->|compute_next_trigger| PCSVC["infra/proactive/service.py:ProactiveCareService"]
        PCSVC --> EP["EpisodePicker"]
        EP --> GW["infra/gateway/gateway.py:Gateway"]
    end

    D1 -.-> PCS
    D2 -.-> PCSVC
    D3 -.-> GW
```
Sources: `src/octop/infra/proactive/scheduler.py`, `src/octop/infra/proactive/service.py`

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/octop/api/common/workspace.py](src/octop/api/common/workspace.py)
- [src/octop/api/routers/envs.py](src/octop/api/routers/envs.py)
- [src/octop/api/routers/usage.py](src/octop/api/routers/usage.py)
- [src/octop/infra/backend/docker_spec.py](src/octop/infra/backend/docker_spec.py)
- [src/octop/infra/db/migrate.py](src/octop/infra/db/migrate.py)
- [src/octop/infra/db/repos/usage.py](src/octop/infra/db/repos/usage.py)
- [src/octop/infra/gateway/process/usage_record.py](src/octop/infra/gateway/process/usage_record.py)
- [src/octop/infra/utils/env_file.py](src/octop/infra/utils/env_file.py)
- [tests/integration/test_envs_api.py](tests/integration/test_envs_api.py)
- [tests/integration/test_usage_api.py](tests/integration/test_usage_api.py)
- [tests/unit/agents/test_agent_registry.py](tests/unit/agents/test_agent_registry.py)
- [tests/unit/backup/test_system_archive.py](tests/unit/backup/test_system_archive.py)
- [tests/unit/db/test_agent_profile_columns.py](tests/unit/db/test_agent_profile_columns.py)
- [tests/unit/db/test_clip_thread_title.py](tests/unit/db/test_clip_thread_title.py)
- [tests/unit/db/test_db_pool.py](tests/unit/db/test_db_pool.py)
- [tests/unit/db/test_published_experts_repo.py](tests/unit/db/test_published_experts_repo.py)
- [tests/unit/db/test_repo_knowledge.py](tests/unit/db/test_repo_knowledge.py)
- [tests/unit/db/test_skill_package_icons.py](tests/unit/db/test_skill_package_icons.py)
- [tests/unit/db/test_skill_packages_repo.py](tests/unit/db/test_skill_packages_repo.py)
- [tests/unit/gateway/test_usage_record.py](tests/unit/gateway/test_usage_record.py)
- [tests/unit/test_env_file.py](tests/unit/test_env_file.py)

</details>



Octop uses a persistence layer built on SQLite with Write-Ahead Logging (WAL) enabled to support concurrent access from the FastAPI web server and background orchestration tasks. The system is designed around a repository pattern, where data access is encapsulated in specialized repository modules, all managed through a centralized `RepoBundle`.

## Database Architecture & DBPool

The core of the database layer is the `DBPool` interface, which manages the connection to the underlying database backend. By default, Octop uses SQLite via `SqlitePool`, though the configuration schema includes provisions for PostgreSQL via `PostgresPool`.

### Key Characteristics
- **WAL Mode**: Enabled in SQLite pools to allow multiple concurrent readers and a single writer without blocking.
- **Connection Management**: The `DBPool` base class and its implementations handle connection lifecycles, statement execution, and transaction context managers (`db.connect()` and `db.transaction()`) [src/octop/infra/db/migrate.py:16-16]().
- **Path Resolution**: SQLite database paths are determined by `PathLayout`, defaulting to `octop.db` under the application home directory unless overridden by configuration [tests/unit/db/test_db_pool.py:18-21]().

### Database Initialization Flow

The following diagram bridges the natural language concepts of starting the database to the concrete code entities involved in initialization.

**Database Boot Sequence**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User starts Octop application"]
        B["System reads environment and configuration"]
        C["Database file or network connection is established"]
        D["Database schema and column repairs are applied"]
    end

    subgraph "Code Entity Space"
        E["load_config()"]
        F["PathLayout"]
        G["open_database()"]
        H["SqlitePool"]
        I["run_migrations(pool)"]
    end

    A --> B
    B --> E
    E --> F
    F --> G
    G --> H
    H --> C
    C --> I
    I --> D
```
Sources: [src/octop/infra/db/migrate.py:21-21](), [tests/unit/db/test_db_pool.py:18-21]()

## Migration System

Octop employs a sequential SQL-based migration system located in `src/octop/infra/db/migrate.py`. Migrations are stored as versioned files:
- SQLite: `NNN_description.sql`
- PostgreSQL: `NNN_description.pg.sql` [src/octop/infra/db/migrate.py:1-5]()

### Mechanism & Execution
- **Schema Versioning**: Current database schema versions are tracked in the `_schema_version` table [src/octop/infra/db/migrate.py:4-4]().
- **Discovery**: The `_discover()` function scans the migrations directory, parsing 3-digit version prefixes and preventing duplicate migration versions [src/octop/infra/db/migrate.py:39-62]().
- **Idempotency & Repair**: The `run_migrations()` function applies missing migration scripts and executes programmatic table/column checks (`_ensure_column`, `_ensure_agent_profile_columns`, `_ensure_cron_jobs_schema`) to repair legacy databases where columns or indexes might be missing even if the recorded schema version is advanced [src/octop/infra/db/migrate.py:112-166](), [tests/unit/db/test_db_pool.py:148-166]().
- **Thread Title Repair**: Specific migrations (such as migration `003`) include automated routines to repair legacy truncated thread titles, ensuring proper ellipsis rendering [tests/unit/db/test_clip_thread_title.py:52-88]().

Sources: [src/octop/infra/db/migrate.py:1-5](), [src/octop/infra/db/migrate.py:39-62](), [src/octop/infra/db/migrate.py:112-166](), [tests/unit/db/test_db_pool.py:148-166](), [tests/unit/db/test_clip_thread_title.py:52-88]()

## Repository Pattern & RepoBundle

To maintain strict module boundaries, Octop separates raw SQL execution from domain business logic. Every major domain aggregate has a corresponding repository class.

### RepoBundle and SharedServices
The `RepoBundle` aggregates all repositories into a unified data-access handle. `SharedServices` wraps `RepoBundle` alongside infrastructure singletons like `PathLayout` and `OctopConfig`.

**RepoBundle Architecture & Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared application infrastructure container"]
        B["Centralized repository aggregator"]
        C["Domain-specific data access modules"]
        D["Underlying SQLite relational tables"]
    end

    subgraph "Code Entity Space"
        SS["SharedServices"] --> PB["RepoBundle"]
        PB --> AR["AgentRepo"]
        PB --> UR["UserRepo"]
        PB --> PR["ProviderRepo"]
        PB --> SR["SessionRepo"]
        PB --> CR["ConnectorRepo"]
        PB --> CJR["CronJobRepo"]
        PB --> ALR["AuditLogRepo"]
        PB --> SPR["SkillPackageRepo"]
        PB --> PER["PublishedExpertRepo"]
        PB --> KBR["KnowledgeBaseRepo"]
        PB --> SSR["SSOProviderRepo"]
        
        AR --> DB["SqlitePool"]
        UR --> DB
        PR --> DB
        SR --> DB
        CR --> DB
        CJR --> DB
        ALR --> DB
        SPR --> DB
        PER --> DB
        KBR --> DB
        SSR --> DB
    end

    A --> SS
    B --> PB
    C --> AR
    D --> DB
```
Sources: [tests/unit/db/test_db_pool.py:38-72](), [tests/unit/db/test_repo_knowledge.py:11-12]()

### Core Repositories Table

| Repository Class | Database Tables | Primary Responsibility |
|:---|:---|:---|
| `AgentRepo` | `agents` | Lifecycle, configuration, profile metadata, and runtime state of AI agents. |
| `UserRepo` | `users`, `user_policies` | User identity management, password hashes, roles, and security lockout states. |
| `ProviderRepo` | `providers` | LLM model provider credentials, base URLs, and model availability definitions. |
| `SessionRepo` | `sessions`, `threads`, `thread_messages` | Chat session tracking, thread metadata, message persistence, and history projections. |
| `ConnectorRepo` | `connectors`, `connector_oauth_states` | OAuth2 authentication tokens and Model Context Protocol (MCP) server configurations. |
| `CronJobRepo` | `cron_jobs` | Scheduled background task execution states and automation triggers. |
| `AuditLogRepo` | `audit_log` | Security audit events and administrative action logging. |
| `SkillPackageRepo` | `skill_packages` | Packaged skill metadata, icons, unique naming, and installation tracking. |
| `PublishedExpertRepo` | `published_experts` | Shared expert catalog entries and snapshot metadata. |
| `KnowledgeBaseRepo` | `knowledge_bases`, `knowledge_documents` | RAG knowledge base containers, folder hierarchies, and document indexing status. |
| `SSOProviderRepo` | `sso_providers`, `sso_login_states` | Single Sign-On provider settings and transient auth states. |

Sources: [tests/unit/db/test_db_pool.py:38-72](), [tests/unit/db/test_repo_knowledge.py:11-12](), [tests/unit/db/test_skill_packages_repo.py:11-12]()

## Module Boundaries and Rules

The database layer enforces strict architectural constraints:
1. **Inward Flow**: Business logic and orchestration components (`AgentManager`, API routers) consume repositories (`RepoBundle`); repositories never import or depend on upper-layer services or domain routing.
2. **SQL Isolation**: Repository modules under `src/octop/infra/db/repos/` contain raw SQL statements and lightweight data mappers, keeping persistence concerns completely decoupled from HTTP handlers or agent runtimes.
3. **Connection Encapsulation**: Direct interaction with `DBPool` for application data is strictly restricted to repository classes.

Sources: [tests/unit/db/test_db_pool.py:13-21]()

---

# Page: Message Processing & Gateway

# Message Processing & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/cronjob.ts](dashboard/src/api/modules/cronjob.ts)
- [dashboard/src/api/types/channel.ts](dashboard/src/api/types/channel.ts)
- [dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx](dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx)
- [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx](dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx)
- [dashboard/src/pages/Agent/Channels/components/constants.test.ts](dashboard/src/pages/Agent/Channels/components/constants.test.ts)
- [dashboard/src/pages/Agent/Channels/components/constants.ts](dashboard/src/pages/Agent/Channels/components/constants.ts)
- [dashboard/src/pages/Agent/Channels/components/index.ts](dashboard/src/pages/Agent/Channels/components/index.ts)
- [dashboard/src/pages/Agent/Channels/index.module.less](dashboard/src/pages/Agent/Channels/index.module.less)
- [dashboard/src/pages/Control/CronJobs/useTaskExamples.ts](dashboard/src/pages/Control/CronJobs/useTaskExamples.ts)
- [dashboard/src/utils/injectPendingHitlMessage.test.ts](dashboard/src/utils/injectPendingHitlMessage.test.ts)
- [dashboard/src/utils/injectPendingHitlMessage.ts](dashboard/src/utils/injectPendingHitlMessage.ts)
- [docs/expert-teams.md](docs/expert-teams.md)
- [src/octop/api/routers/chat/routes.py](src/octop/api/routers/chat/routes.py)
- [src/octop/api/routers/cron.py](src/octop/api/routers/cron.py)
- [src/octop/infra/agents/experts/catalog.py](src/octop/infra/agents/experts/catalog.py)
- [src/octop/infra/agents/teams/__init__.py](src/octop/infra/agents/teams/__init__.py)
- [src/octop/infra/agents/teams/team_manager.py](src/octop/infra/agents/teams/team_manager.py)
- [src/octop/infra/agents/teams/template/AGENTS.md](src/octop/infra/agents/teams/template/AGENTS.md)
- [src/octop/infra/agents/teams/template/SOUL.md](src/octop/infra/agents/teams/template/SOUL.md)
- [src/octop/infra/db/repos/sessions.py](src/octop/infra/db/repos/sessions.py)
- [src/octop/infra/gateway/gateway.py](src/octop/infra/gateway/gateway.py)
- [src/octop/infra/gateway/hitl/coordinator.py](src/octop/infra/gateway/hitl/coordinator.py)
- [src/octop/infra/gateway/hitl/store.py](src/octop/infra/gateway/hitl/store.py)
- [src/octop/infra/gateway/process/processor.py](src/octop/infra/gateway/process/processor.py)
- [src/octop/infra/gateway/process/response_mode.py](src/octop/infra/gateway/process/response_mode.py)
- [src/octop/infra/gateway/slash/handlers/memory.py](src/octop/infra/gateway/slash/handlers/memory.py)
- [src/octop/infra/gateway/threads.py](src/octop/infra/gateway/threads.py)
- [tests/integration/test_cron_api.py](tests/integration/test_cron_api.py)
- [tests/unit/api/test_chat_hitl_resume.py](tests/unit/api/test_chat_hitl_resume.py)
- [tests/unit/api/test_chat_welcome.py](tests/unit/api/test_chat_welcome.py)
- [tests/unit/db/test_repo_sessions_threads.py](tests/unit/db/test_repo_sessions_threads.py)
- [tests/unit/gateway/test_dashboard_ws.py](tests/unit/gateway/test_dashboard_ws.py)
- [tests/unit/gateway/test_gateway_runtime_status.py](tests/unit/gateway/test_gateway_runtime_status.py)
- [tests/unit/gateway/test_global_processor_team.py](tests/unit/gateway/test_global_processor_team.py)
- [tests/unit/gateway/test_hitl_channel.py](tests/unit/gateway/test_hitl_channel.py)
- [tests/unit/gateway/test_response_mode.py](tests/unit/gateway/test_response_mode.py)

</details>



## Purpose and Scope

The **Gateway** subsystem is the core routing and interaction engine for Octop, bridging external IM channels (Feishu, DingTalk, WeChat, WeCom, QQ, Discord, etc.), the command-line interface, and the web UI dashboard with the internal Agent Harness. This page covers inbound message normalization, `GlobalProcessor` orchestration, thread/session registry management, media attachment resolution, Human-in-the-Loop (HITL) coordination, usage tracking, and dynamic channel lifecycle configuration.

Sources: [src/octop/infra/gateway/gateway.py:1-100](), [src/octop/infra/gateway/process/processor.py:1-136]()

---

## Global Message Flow & Gateway Architecture

The `Gateway` class acts as the global AI interaction entry point, owning the underlying `ChannelManager` from `octop-gateway` and routing inbound events based on `InboundMessage.tenant_id` (the agent ULID) via `GlobalProcessor` [src/octop/infra/gateway/gateway.py:94-100]().

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant "ExternalChannel" as C
    participant "Gateway" as G
    participant "GlobalProcessor" as GP
    participant "HarnessAgent" as H

    C->>G: "Inbound Event (Webhook/WS)"
    G->>G: "Normalize to InboundMessage"
    G->>GP: "process_message(msg)"
    GP->>GP: "build_content_from_message()"
    Note right of GP: "Resolves attachments & media"
    GP->>H: "chat(content, session_id)"
    H-->>GP: "Stream Chunks (text/tool_call/HITL)"
    GP-->>G: "Stream Response"
    G-->>C: "Channel-specific Delivery"
```
Sources: [src/octop/infra/gateway/gateway.py:94-118](), [src/octop/infra/gateway/process/harness_request.py:32-60]()

---

## Thread & Session Management

The `ThreadRegistry` maps persistent session keys to active execution thread IDs (`thread_id`), coordinating between the `sessions` and `threads` database tables [src/octop/infra/gateway/threads.py:1-15]().

*   **Virtual vs IM Channels**: Virtual channels like dashboard (`dashboard`) and CLI (`cli`) run in-process and do not target external IM webhooks [src/octop/infra/gateway/threads.py:21-25]().
*   **Session Key Construction**: Unique session identifiers are generated via `ThreadRegistry.make_key()` using the formula `agent_id:channel_type:channel_subject_id:channel_chat_type` [src/octop/infra/gateway/threads.py:31-40]().
*   **Thread Resolution**: `ThreadRegistry.get_or_create()` ensures that an existing session record points to a valid, active thread row in the database, automatically provisioning new thread identifiers when needed [src/octop/infra/gateway/threads.py:140-184]().

Sources: [src/octop/infra/gateway/threads.py:1-184]()

---

## Attachment Resolution & Media Backend

When messages contain files or images, Octop resolves media attachments through `AgentBackedMediaBackend` and utility modules [src/octop/infra/gateway/process/processor.py:43-55]().

*   **Inbound Storage**: Files received from external channels are persisted into the agent workspace under `inbound/` [src/octop/infra/gateway/media/inbound_store.py:27-30]().
*   **Path Hints**: Non-image attachments inject path hints into the prompt context so downstream agents can locate them in the virtual filesystem [src/octop/infra/gateway/media/attachment_hints.py:20-26]().
*   **Vision Materialization**: Image attachments are checked against size thresholds (`VISION_MAX_BYTES`) and converted to base64 data URLs for vision-capable LLM providers [src/octop/infra/gateway/media/attachment_hints.py:44-45](). Oversized images are downscaled or degraded into safe path hints [tests/unit/gateway/test_attachment_hints.py:176-194]().

Sources: [src/octop/infra/gateway/media/inbound_store.py:27-30](), [src/octop/infra/gateway/media/attachment_hints.py:20-45](), [tests/unit/gateway/test_attachment_hints.py:176-194]()

---

## Human-in-the-Loop (HITL) Coordination

When an agent triggers an interactive checkpoint requiring approval or clarification, the `HitlChannelCoordinator` manages the interruption, persistence, and resumption lifecycle [src/octop/infra/gateway/process/processor.py:154-177]().

1.  **Suspension**: `GlobalProcessor` intercepts `hitl_required` stream chunks emitted by the Harness [src/octop/api/routers/chat/routes.py:151-156]().
2.  **Persistence**: Approval requests are stored in the pending record store with a unique `pending_id` and tracked states (`pending`, `approved`, `rejected`) [src/octop/api/routers/chat/routes.py:137-142]().
3.  **Resumption**: The chat router provides server-sent events (SSE) endpoints (`iter_dashboard_hitl_resume_sse`) to feed user decisions back into the Harness execution loop [src/octop/api/routers/chat/routes.py:107-160]().

Sources: [src/octop/api/routers/chat/routes.py:107-160](), [src/octop/infra/gateway/hitl/coordinator.py:20-35]()

---

## Channel Management & Runtime Lifecycle

Channels are configured per-agent via the control plane and managed through `Gateway` channel registration [src/octop/infra/gateway/gateway.py:94-125]().

*   **Supported Platforms**: The system recognizes a standardized catalogue of `ChannelKey` identifiers (`weixin`, `qq`, `wecom`, `feishu`, `yuanbao`, `dingtalk`, `telegram`, `discord`, `xiaoyi`, `mqtt`) [dashboard/src/pages/Agent/Channels/components/constants.ts:19-32]().
*   **Runtime Status Probing**: The `Gateway` tracks live connectivity using `ChannelRuntimeStatus` records, capturing connection errors, reasons (`disabled`, `unregistered`, `error`), and diagnostic details [src/octop/infra/gateway/gateway.py:64-76]().
*   **Dashboard Integration**: Operators configure credentials and toggle response modes (`invoke` vs `stream`) via `ChannelsPanel` and `ChannelDrawer` components [dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx:32-84]().

Sources: [src/octop/infra/gateway/gateway.py:64-125](), [dashboard/src/pages/Agent/Channels/components/constants.ts:19-32](), [dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx:32-84]()

---

## System Mapping: Gateway Entities

```mermaid
graph TD
    msg["User Message"] --> IM[InboundMessage]
    file["Attachment"] --> IS[inbound_store.py]
    file --> AH[attachment_hints.py]
    cmd["Slash Command"] --> GP[GlobalProcessor]
    cmd --> SD[SlashDispatcher]
    hitl["HITL Request"] --> HCC[HitlChannelCoordinator]
    channel_config["Channel Configuration"] --> CR[channels.py]
    channel_config --> G[Gateway]

    G -- "boot()" --> GP
    G -- "boot()" --> CM[ChannelManager]
    G -- "manages" --> CRS[ChannelRuntimeStatus]
    G -- "uses" --> TR[ThreadRegistry]
    G -- "uses" --> SD

    GP -- "processes" --> IM
    GP -- "uses" --> TR
    GP -- "uses" --> SD
    GP -- "uses" --> HCC
    GP -- "uses" --> UR[UsageTracker]
    GP -- "builds content via" --> HR[harness_request.py]
    HR -- "uses" --> AH

    CM -- "registers" --> G
    CM -- "manages" --> CR
```
Sources: [src/octop/api/routers/channels.py:1-30](), [src/octop/infra/gateway/gateway.py:1-125](), [src/octop/infra/gateway/threads.py:13-40](), [src/octop/infra/gateway/process/processor.py:135-184](), [src/octop/infra/gateway/process/harness_request.py:32-60](), [src/octop/infra/gateway/media/attachment_hints.py:20-45]()

---

# Page: IM Channels & Bridges

# IM Channels & Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/channel.ts](dashboard/src/api/modules/channel.ts)
- [dashboard/src/api/types/channel.ts](dashboard/src/api/types/channel.ts)
- [dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx](dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx)
- [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx](dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx)
- [dashboard/src/pages/Agent/Channels/components/constants.test.ts](dashboard/src/pages/Agent/Channels/components/constants.test.ts)
- [dashboard/src/pages/Agent/Channels/components/constants.ts](dashboard/src/pages/Agent/Channels/components/constants.ts)
- [dashboard/src/pages/Agent/Channels/components/index.ts](dashboard/src/pages/Agent/Channels/components/index.ts)
- [dashboard/src/pages/Agent/Channels/index.module.less](dashboard/src/pages/Agent/Channels/index.module.less)
- [src/octop/api/routers/channels.py](src/octop/api/routers/channels.py)
- [src/octop/cli/commands/channel.py](src/octop/cli/commands/channel.py)
- [src/octop/cli/support/feishu_creator.py](src/octop/cli/support/feishu_creator.py)
- [src/octop/infra/gateway/bot_creators/feishu_bot_creator.py](src/octop/infra/gateway/bot_creators/feishu_bot_creator.py)
- [src/octop/infra/gateway/bot_creators/feishu_runner.py](src/octop/infra/gateway/bot_creators/feishu_runner.py)
- [src/octop/infra/gateway/gateway.py](src/octop/infra/gateway/gateway.py)
- [src/octop/infra/gateway/process/response_mode.py](src/octop/infra/gateway/process/response_mode.py)
- [tests/unit/gateway/test_channels_qr.py](tests/unit/gateway/test_channels_qr.py)
- [tests/unit/gateway/test_feishu_bot_creator.py](tests/unit/gateway/test_feishu_bot_creator.py)
- [tests/unit/gateway/test_gateway_runtime_status.py](tests/unit/gateway/test_gateway_runtime_status.py)
- [tests/unit/gateway/test_response_mode.py](tests/unit/gateway/test_response_mode.py)

</details>



This section covers the IM Channels & Bridges subsystem within Octop, which bridges external instant messaging platforms (Feishu, DingTalk, WeChat, WeCom, QQ, Discord, Yuanbao, etc.) and internal AI processing pipelines. It details channel registration models, QR-based quick-configuration flows, automated bot creators, runtime status supervision, and response delivery modes (`invoke` vs. `stream`).

---

## 1. Channel Catalog & Registration Architecture

Octop supports a modular catalog of messaging platforms via the `ChannelKey` type definition [dashboard/src/pages/Agent/Channels/components/constants.ts:19-32](). Supported channels include major enterprise and consumer platforms, as well as internal control planes:

```typescript
export type ChannelKey =
  | "feishu"
  | "dingtalk"
  | "wecom"
  | "qq"
  | "weixin"
  | "discord"
  | "yuanbao"
  | "xiaoyi"
  | "mqtt"
  | "telegram"
  | "dashboard"
  | "agentchat"
  | "octopbot";
``` [dashboard/src/pages/Agent/Channels/components/constants.ts:19-32]()

### Channel Registration Data Flow
When an administrator configures or updates a channel via the dashboard or API, a `ChannelCreateSpec` or patch body is sent to the FastAPI backend [src/octop/api/routers/channels.py:36-47](). The `Gateway` class orchestrates the underlying `ChannelManager` to register the channel instance and bind it to the corresponding agent ULID (`tenant_id`) [src/octop/infra/gateway/gateway.py:94-100]().

```mermaid
graph TD
  subgraph "Dashboard / API Space"
    UI["ChannelsPanel.tsx\n(ChannelsPanel)"]
    API["Channels Router\n(src/octop/api/routers/channels.py)"]
  end

  subgraph "Gateway & Core Space"
    GW["Gateway\n(src/octop/infra/gateway/gateway.py)"]
    CM["ChannelManager\n(octop_gateway.manager)"]
    GP["GlobalProcessor\n(src/octop/infra/gateway/process/processor.py)"]
  end

  UI -->|"POST /agents/{agent_id}/channels"| API
  API -->|"ChannelCreateSpec"| GW
  GW -->|"add_channel()"| CM
  GW -->|"routes InboundMessage"| GP
```
*Sources: [dashboard/src/pages/Agent/Channels/ChannelsPanel.tsx](), [src/octop/api/routers/channels.py:36-53](), [src/octop/infra/gateway/gateway.py:79-118]()*.

---

## 2. QR Quick-Config Flows & Bot Creators

To streamline onboarding without manual developer portal configuration, Octop implements QR quick-config and programmatic bot creation flows for platforms like Feishu, WeCom, DingTalk, QQ, and Yuanbao [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx:87-95]().

### Platform-Specific QR Flows
* **WeCom:** Generates `scode` and an authentication URL via `wecom/qrcode/generate`, then polls `wecom/qrcode/poll` for authorization state [tests/unit/gateway/test_channels_qr.py:45-99]().
* **QQ:** Uses `qq_qr_generate` to acquire a task token and render URL, followed by `qq_qr_poll` to retrieve app credentials upon mobile confirmation [tests/unit/gateway/test_channels_qr.py:101-140]().
* **DingTalk:** Generates a device code server-side via `dingtalk_registration.generate()`, exposing only an opaque Octop registration ID and public verification URI to the client [tests/unit/gateway/test_channels_qr.py:142-171]().
* **Feishu / Lark:** Leverages `lark_oapi.scene.registration.register_app` to provision apps programmatically, rendering QR challenges and automatically extracting `app_id` and `app_secret` upon completion [tests/unit/gateway/test_feishu_bot_creator.py:15-33]().

```mermaid
graph TD
  subgraph "Frontend / Client"
    CD["ChannelDrawer\n(ChannelDrawer.tsx)"]
  end

  subgraph "Backend Router"
    CR["Channels Router\n(src/octop/api/routers/channels.py)"]
  end

  subgraph "Provider SDK / External"
    SDK["Platform SDK / API\n(WeCom / QQ / DingTalk / Feishu)"]
  end

  CD -->|"POST /qrcode/generate"| CR
  CR -->|"Request QR / Device Code"| SDK
  SDK -->|"Return scode / token / uri"| CR
  CR -->|"Return public metadata"| CD
  CD -->|"Poll status"| CR
  CR -->|"Fetch credentials & create channel"| CR
```
*Sources: [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx:87-140](), [src/octop/api/routers/channels.py:54-68](), [tests/unit/gateway/test_channels_qr.py:45-196]()*.

---

## 3. Runtime Status & Health Probing

Live connection states are maintained inside the `Gateway` runtime status registry. Each channel holds a `ChannelRuntimeStatus` dataclass tracking connectivity, error reasons, diagnostic details, and timestamps [src/octop/infra/gateway/gateway.py:64-76]().

### Runtime Status Lifecycle
```python
@dataclass(frozen=True)
class ChannelRuntimeStatus:
    connected: bool
    reason: str | None = None
    detail: str | None = None
    updated_at: int = 0
``` [src/octop/infra/gateway/gateway.py:64-76]()

When a channel is registered via `_safe_register_channel()`, any downstream initialization errors (such as missing tokens or invalid API keys) are caught and translated into a non-connected runtime state with error details [tests/unit/gateway/test_gateway_runtime_status.py:111-128](). If a channel is disabled or unregistered, its status reflects the appropriate reason code [src/octop/infra/gateway/gateway.py:184-200]().

*Sources: [src/octop/infra/gateway/gateway.py:64-76](), [tests/unit/gateway/test_gateway_runtime_status.py:43-128]()*.

---

## 4. Response Delivery Modes: Invoke vs. Stream

External IM channels operate under two distinct delivery modes governed by `ChannelResponseMode` (`"invoke"` or `"stream"`):

* **`stream` Mode:** Passes the raw asynchronous event iterator directly from the agent processor to the IM channel, preserving fine-grained typing events, thinking deltas, tool execution steps, and streaming text chunks [src/octop/infra/gateway/process/response_mode.py:118-130]().
* **`invoke` Mode:** Wraps the processor with `collapse_to_invoke_response()`. The agent executes fully through its standard pipeline (preserving usage tracking, HITL, tool calls, and media extraction), but intermediate streaming deltas, thoughts, and tool progressions are filtered out. Text emitted prior to non-`ask_agent` tool calls is treated as progress narration and discarded. The final accumulated text and any generated media attachments are delivered in a single one-shot response upon turn completion [src/octop/infra/gateway/process/response_mode.py:46-116]().

### Platform Defaults
* **QQ:** Defaults to streaming mode for C2C interactions (`c2c_streaming: true`), but operators can explicitly opt out via configuration (`c2c_streaming: false`) [src/octop/infra/gateway/process/response_mode.py:39-44]().
* **Other IM Channels:** Default to `"invoke"` mode to adhere to standard request-reply IM paradigms unless explicitly configured otherwise [src/octop/infra/gateway/process/response_mode.py:19-28]().

*Sources: [src/octop/infra/gateway/process/response_mode.py:1-140](), [tests/unit/gateway/test_response_mode.py:1-164]()*.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [uv.lock](uv.lock)

</details>



The **Agent System** is the core orchestration layer of Octop, responsible for managing the lifecycle, configuration, and execution of AI agents. It leverages the `octop-harness` library (built on LangGraph) to provide robust, multi-user agentic capabilities [pyproject.toml:24]().

The system follows an **Expert/Subagent model** where specialized personas (Experts) can be instantiated into active agents. Each agent operates within a dedicated workspace, maintaining its own memory, security policies, and tool bindings.

### System Overview Diagram

The following diagram illustrates the relationship between the management layer and the underlying code entities.

**Agent Orchestration Model**
```mermaid
graph TD
    subgraph "Natural Language Space (UI/UX)"
        A["Expert Template"]
        B["Active Agent"]
        C["Agent Persona (MBTI)"]
    end

    subgraph "Code Entity Space (Python)"
        A --> D["ExpertCatalog [src/octop/infra/agents/experts/catalog.py]"]
        B --> E["AgentManager [src/octop/infra/agents/manager.py]"]
        B --> F["HarnessAgent [octop_harness.HarnessAgent]"]
        C --> G["AgentRow [octop.infra.db.repos.agents]"]
    end

    E -->|"manages"| F
    D -->|"populates"| G
    G -->|"configures"| F
```
Sources: [src/octop/infra/agents/manager.py:1-18](), [tests/unit/agents/test_agent_manager.py:20-21]()

---

## Subsystems

This is a parent page providing a high-level overview. For deep technical details, please refer to the child pages below:

### 3.1. [AgentManager & Runtime Lifecycle](#3.1)
The `AgentManager` singleton owns the `HarnessAgentManager` instance, handling agent initialization, state transitions (`created`, `failed`, `running`), and hot-reloading when provider configurations or tool bindings change [src/octop/infra/agents/manager.py:1-18](). It assembles the `HarnessAgentConfig` for each agent, incorporating memory configurations, security policies, and runtime limits. For details, see [AgentManager & Runtime Lifecycle](#3.1).

### 3.2. [Expert Library & SkillHub](#3.2)
Octop provides pre-defined agent templates called **Experts**, managed via the `ExpertCatalog`, which discovers system prompts, personas, and built-in templates from the filesystem [tests/unit/agents/test_agent_manager.py:20-21](). It also integrates with **SkillHub** for remote skill packages, workspace files like `SOUL.md` and `IDENTITY.md`, and multi-agent team rooms (`AgentTeams`) [README.md:50-53](). For details, see [Expert Library & SkillHub](#3.2).

### 3.3. [Memory System](#3.3)
Agents utilize a multi-tiered memory pipeline (Raw Events → Candidates → Atoms → Entities) to distill long-term knowledge [src/octop/infra/agents/manager.py:27-28](). Settings are translated via `_memory_extract_settings` [src/octop/infra/agents/manager.py:179-185](). For details, see [Memory System](#3.3).

### 3.4. [Connectors & MCP Gateway](#3.4)
Connectors allow agents to interact with external services via the Model Context Protocol (MCP). The `ConnectorService` builds MCP server configurations and injects tools into the agent's runtime [src/octop/infra/agents/manager.py:70-75](). For details, see [Connectors & MCP Gateway](#3.4).

### 3.5. [Security & Tool Guard](#3.5)
A multi-layer security model ensures agents operate safely within the host environment, utilizing filesystem path guards, SSRF protection, a regex-based Tool Guard scanner, and Human-In-The-Loop (HITL) approval workflows [src/octop/infra/agents/manager.py:30-36](). For details, see [Security & Tool Guard](#3.5).

### 3.6. [Plugin System](#3.6)
The Plugin System extends Octop's capabilities through tools, skills, and hooks governed by the `PluginManager` and `plugin.yaml` manifests. For details, see [Plugin System](#3.6).

### 3.7. [Model Providers & Media Generation](#3.7)
Manages the provider store, model probing, reasoning flags, OAuth sessions (such as OpenCode/Codex), and local ONNX model settings [src/octop/infra/agents/manager.py:29-29](). For details, see [Model Providers & Media Generation](#3.7).

### 3.8. [Knowledge Bases & RAG](#3.8)
Provides document ingestion, parsing, OCR, vector embedding generation, async jobs, and chat citation grounding. For details, see [Knowledge Bases & RAG](#3.8).

---

## Agent-Memory-Connector Integration

The following diagram bridges the high-level concepts of agent memory and external tools to their specific implementation points in the codebase.

**Agent Execution Context**
```mermaid
graph LR
    subgraph "Runtime [HarnessAgent]"
        direction TB
        H1["HarnessAgentConfig"]
        H2["ToolExecutor"]
    end

    subgraph "Memory Subsystem [src/octop/infra/agents/manager.py]"
        M1["_memory_extract_settings"]
        M2["_memory_namespace"]
    end

    subgraph "Connector Subsystem [src/octop/infra/connectors/builder.py]"
        C1["ConnectorService"]
        C2["inject_missing_gateway_tools"]
    end

    H1 -->|"defines"| M1
    M2 -->|"isolates"| H1
    C2 -->|"injects tools"| H2
    C1 -->|"provides creds"| C2
```
Sources: [src/octop/infra/agents/manager.py:70-75](), [src/octop/infra/agents/manager.py:122-124](), [src/octop/infra/connectors/builder.py:70-74]()

---

## Agent Configuration Schema

Agents are persisted in the database as `AgentRow` entities, with extended settings stored in a `config_json` field. The `AgentManager` is central to assembling the final `HarnessAgentConfig` from these various sources [src/octop/infra/agents/manager.py:18-21]().

| Field | Code Reference | Description |
| :--- | :--- | :--- |
| `agent_id` | `AgentRow.agent_id` | Unique identifier for the agent. |
| `persona_mbti` | `AgentRow.persona_mbti` | Behavioral persona mapping. |
| `memory` | `_memory_extract_settings` | Configuration for extraction triggers and auxiliary models [src/octop/infra/agents/manager.py:179-185](). |
| `skills_disabled` | `skills_disabled_set` | Set of skill slugs explicitly turned off for this agent [src/octop/infra/agents/manager.py:126-131](). |
| `skill_package_ids` | `skill_package_ids_list` | List of skill package IDs enabled for the agent [src/octop/infra/agents/manager.py:141-146](). |
| `backend` | `resolve_agent_backend_spec` | Defines the execution environment (local shell, Docker, etc.) [src/octop/infra/backend/resolver.py:65-68](). |

Sources: [src/octop/infra/agents/manager.py:18-21](), [src/octop/infra/agents/manager.py:126-131](), [src/octop/infra/agents/manager.py:141-146](), [src/octop/infra/agents/manager.py:179-185](), [src/octop/infra/backend/resolver.py:65-68]()

---

# Page: AgentManager & Runtime Lifecycle

# AgentManager & Runtime Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/components/CopyableResourceId.tsx](dashboard/src/components/CopyableResourceId.tsx)
- [dashboard/src/components/Markdown/index.tsx](dashboard/src/components/Markdown/index.tsx)
- [dashboard/src/components/MarkdownCopy/MarkdownCopy.tsx](dashboard/src/components/MarkdownCopy/MarkdownCopy.tsx)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Admin/Storage/DockerEnvFooter.tsx](dashboard/src/pages/Admin/Storage/DockerEnvFooter.tsx)
- [dashboard/src/pages/Admin/Users/SsoPanel.tsx](dashboard/src/pages/Admin/Users/SsoPanel.tsx)
- [dashboard/src/pages/Agent/Personalization/hooks/useFileEditor.ts](dashboard/src/pages/Agent/Personalization/hooks/useFileEditor.ts)
- [dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.module.less](dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.module.less)
- [dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.tsx](dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.tsx)
- [dashboard/src/pages/Chat/hooks/useMemoryMaintenance.ts](dashboard/src/pages/Chat/hooks/useMemoryMaintenance.ts)
- [dashboard/src/pages/Experts/components/AgentCard.tsx](dashboard/src/pages/Experts/components/AgentCard.tsx)
- [dashboard/src/pages/Experts/components/AgentExpertsTable.tsx](dashboard/src/pages/Experts/components/AgentExpertsTable.tsx)
- [dashboard/src/pages/Experts/components/ExpertCard.tsx](dashboard/src/pages/Experts/components/ExpertCard.tsx)
- [dashboard/src/pages/Experts/index.module.less](dashboard/src/pages/Experts/index.module.less)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/api/routers/agents.py](src/octop/api/routers/agents.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [uv.lock](uv.lock)

</details>



The `AgentManager` is the process-wide singleton responsible for orchestrating the lifecycle of all AI agents within Octop. It acts as the bridge between the persistent database state and the active `HarnessAgent` execution runtimes provided by `octop-harness`.

## Overview and Purpose

`AgentManager` owns the `HarnessAgentManager` instance and manages the transition of agents through various states (`created`, `running`, `failed`, `stopped`). It handles the assembly of complex configuration objects—including memory settings, security policies, tool bindings, and backend specifications—required to instantiate an agent's underlying LangGraph execution graph.

### Key Responsibilities
*   **Orchestration**: Booting agents from the database on system startup `[src/octop/infra/agents/manager.py:182-185]()`.
*   **Configuration Assembly**: Merging provider settings, user-defined configurations, and system-level tool injections (like Cron and MCP) into a `HarnessAgentConfig` `[src/octop/infra/agents/manager.py:348-355]()`.
*   **Hot-Reloading**: Selectively restarting agents when LLM providers change or when global active models are updated `[src/octop/infra/agents/manager.py:642-646]()`.
*   **Workspace Management**: Ensuring agent-specific directories exist and resolving backend execution specifications `[src/octop/infra/agents/manager.py:365-375]()`.

Sources: `[src/octop/infra/agents/manager.py:1-186]()`

---

## Code Entity Mapping: Agent Lifecycle & Configuration

The following diagram maps the natural language concepts of agent management to their specific implementation entities in the codebase.

**Diagram: Agent Management Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Lifecycle"]
        B["Hot Reload"]
        C["Config Assembly"]
        D["Workspace"]
    end

    subgraph "Code Entity Space"
        A1["AgentManager.boot()"]
        A2["AgentManager.create()"]
        B1["AgentManager.on_provider_changed()"]
        B2["_PROVIDER_RELOAD_CONCURRENCY"]
        C1["HarnessAgentConfig"]
        C2["_memory_extract_settings()"]
        D1["PathLayout.ensure_agent_workspace()"]
        D2["resolve_agent_backend_spec()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
Sources: `[src/octop/infra/agents/manager.py:1-186]()`, `[src/octop/infra/agents/manager.py:348-420]()`

---

## Boot Sequence and Initialization

When `OctopServer` starts up, it invokes `AgentManager.boot()`. This method performs a deferred initialization of the agent fleet to ensure that services such as database connection pools and provider stores are fully active.

1.  **Provider Sync**: Syncs internal `ProviderStore` settings to the underlying harness manager `[src/octop/infra/agents/manager.py:202-205]()`.
2.  **State Recovery**: Queries the underlying agent repository for all records where `enabled = 1` `[src/octop/infra/agents/manager.py:211-213]()`.
3.  **Deferred Start**: For each enabled agent, it constructs the configuration and starts the `HarnessAgent`. If a start fails (e.g., due to missing provider keys or network timeouts), the agent state is marked as `failed` in the database rather than crashing the server process `[src/octop/infra/agents/manager.py:220-235]()`.

**Diagram: Agent Boot & Runtime Flow**
```mermaid
sequenceDiagram
    participant OS as OctopServer
    participant AM as AgentManager
    participant DB as AgentRepository
    participant HM as HarnessAgentManager
    participant HA as HarnessAgent

    OS->>AM: boot()
    AM->>HM: sync_providers_to_harness()
    AM->>DB: list_enabled_agents()
    DB-->>AM: List[AgentRow]
    
    loop For each AgentRow
        AM->>AM: _build_harness_config(row)
        AM->>HM: acreate_agent(config)
        HM->>HA: new(graph_recompile)
        alt Success
            AM->>DB: set_state(agent_id, "running")
        else Failure
            AM->>DB: set_state(agent_id, "failed")
        end
    end
```
Sources: `[src/octop/infra/agents/manager.py:196-240]()`, `[src/octop/infra/agents/manager.py:440-475]()`

---

## HarnessAgentConfig Assembly

The `AgentManager` transforms a flat `AgentRow` database record into a strongly-typed `HarnessAgentConfig` instance. This assembly process incorporates multiple specialized layers and injectors:

| Injector / Component | Logic | Source |
| :--- | :--- | :--- |
| **Memory Settings** | Maps `memory.aux_model` and extraction tiers (`memory_aux_light_model`, `memory_aux_heavy_model`) to harness configuration fields. | `[src/octop/infra/agents/manager.py:149-186]()` |
| **Tool Injection** | Injects `cronjob_*` tools and resolves disabled tools via `tools_disabled_set()`. | `[src/octop/infra/agents/manager.py:126-148]()` |
| **MCP Servers** | Builds MCP server configurations based on user connectors and gateway bindings. | `[src/octop/infra/connectors/builder.py:70-75]()` |
| **Security Policy** | Assembles security constraints and tool guard rules. | `[src/octop/infra/agents/security/__init__.py:1-23]()` |
| **Backend Spec** | Determines execution sandbox environments or local shell bindings using `resolve_agent_backend_spec()`. | `[src/octop/infra/backend/resolver.py:65-68]()` |

Sources: `[src/octop/infra/agents/manager.py:126-186]()`, `[src/octop/infra/backend/resolver.py:65-68]()`

---

## Hot-Reload Mechanism and Provider Changes

Octop supports live updates to agents without requiring process restarts. This is orchestrated through `on_provider_changed` hooks and configuration patch APIs.

### Selective Reloading
To minimize resource overhead, the manager evaluates an impact set before performing reloads:
*   If a specific provider configuration changes, only agents referencing that provider are reloaded.
*   If the global active model changes, agents operating in automatic fallback modes are reloaded.
*   Agents currently in `failed` or `created` states are automatically queued for reload `[src/octop/infra/agents/manager.py:117]`.

### Parallel Execution
Reloading batches execute with bounded concurrency governed by `_PROVIDER_RELOAD_CONCURRENCY` to prevent thread and connection pool exhaustion `[src/octop/infra/agents/manager.py:108-109]()`.

Sources: `[src/octop/infra/agents/manager.py:108-118]()`

---

## Memory Namespace Isolation

Each agent's vector memory and semantic index are isolated via dedicated SQLite namespaces `[src/octop/infra/agents/manager.py:113-115]()`. The `AgentManager` generates namespace identifiers using the `agent_` prefix combined with the agent's unique ID:

```python
def _memory_namespace(agent_id: str) -> str:
    return f"{_MEMORY_NS_PREFIX}{agent_id}"
```

This guarantees that when the Harness runtime recompiles its LangGraph topology during start or hot-reload sequences, state checkpoints and memory retrievals reference the correct partitioned storage tables.

Sources: `[src/octop/infra/agents/manager.py:113-125]()`, `[tests/unit/agents/test_agent_manager.py:30-61]()`

---

# Page: Expert Library & SkillHub

# Expert Library & SkillHub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/expertMarket.ts](dashboard/src/api/modules/expertMarket.ts)
- [dashboard/src/api/modules/publishedExperts.test.ts](dashboard/src/api/modules/publishedExperts.test.ts)
- [dashboard/src/api/modules/publishedExperts.ts](dashboard/src/api/modules/publishedExperts.ts)
- [dashboard/src/hooks/useAgentFormResources.ts](dashboard/src/hooks/useAgentFormResources.ts)
- [dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx](dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx)
- [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx](dashboard/src/pages/Experts/components/EditAgentDrawer.tsx)
- [dashboard/src/pages/Experts/components/PublishTemplateButton.tsx](dashboard/src/pages/Experts/components/PublishTemplateButton.tsx)
- [dashboard/src/pages/Experts/components/PublishedExpertCard.tsx](dashboard/src/pages/Experts/components/PublishedExpertCard.tsx)
- [dashboard/src/utils/toolMediaBlocks.test.ts](dashboard/src/utils/toolMediaBlocks.test.ts)
- [dashboard/src/utils/toolMediaBlocks.ts](dashboard/src/utils/toolMediaBlocks.ts)
- [src/octop/api/openapi_meta.py](src/octop/api/openapi_meta.py)
- [src/octop/api/routers/experts.py](src/octop/api/routers/experts.py)
- [src/octop/api/routers/onnx_models.py](src/octop/api/routers/onnx_models.py)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/AGENTS.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/AGENTS.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/SOUL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/SOUL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/references/output-templates.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/references/output-templates.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/references/source-policy.yaml](src/octop/infra/agents/experts/library/clinical-learning-subscription/references/source-policy.yaml)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/scripts/validate_output.py](src/octop/infra/agents/experts/library/clinical-learning-subscription/scripts/validate_output.py)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/clinical-q-and-a/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/clinical-q-and-a/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-learning/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-learning/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-section-expansion/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-section-expansion/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-update-reminder/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/guideline-update-reminder/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/intent-routing/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/intent-routing/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/medical-source-failover/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/medical-source-failover/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/medical-source-failover/references/domestic-source-registry.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/medical-source-failover/references/domestic-source-registry.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/output-format/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/output-format/SKILL.md)
- [src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/source-verify/SKILL.md](src/octop/infra/agents/experts/library/clinical-learning-subscription/skills/source-verify/SKILL.md)
- [src/octop/infra/agents/experts/manifest_generator.py](src/octop/infra/agents/experts/manifest_generator.py)
- [src/octop/infra/agents/experts/market_creation.py](src/octop/infra/agents/experts/market_creation.py)
- [src/octop/infra/agents/experts/publish.py](src/octop/infra/agents/experts/publish.py)
- [src/octop/infra/agents/experts/published_creation.py](src/octop/infra/agents/experts/published_creation.py)
- [src/octop/infra/agents/providers/onnx_catalog.py](src/octop/infra/agents/providers/onnx_catalog.py)
- [src/octop/infra/agents/providers/onnx_service.py](src/octop/infra/agents/providers/onnx_service.py)
- [tests/integration/test_experts_api.py](tests/integration/test_experts_api.py)
- [tests/integration/test_published_experts.py](tests/integration/test_published_experts.py)
- [tests/unit/agents/test_agent_avatar.py](tests/unit/agents/test_agent_avatar.py)
- [tests/unit/agents/test_clinical_learning_subscription_template.py](tests/unit/agents/test_clinical_learning_subscription_template.py)
- [tests/unit/agents/test_expert_catalog.py](tests/unit/agents/test_expert_catalog.py)
- [tests/unit/agents/test_expert_manifest_generator.py](tests/unit/agents/test_expert_manifest_generator.py)
- [tests/unit/agents/test_expert_publish_snapshot.py](tests/unit/agents/test_expert_publish_snapshot.py)
- [tests/unit/agents/test_onnx_service.py](tests/unit/agents/test_onnx_service.py)

</details>



The Expert Library and SkillHub represent the templating, personalization, and remote distribution layers of the Octop agent system. While the `AgentManager` handles runtime lifecycles, the **Expert Library** provides bundled expert blueprints (Expert Templates) and workspace workspace files (`SOUL.md`, `IDENTITY.md`, `AGENTS.md`), whereas the **SkillHub** and published expert market enable remote discovery, publishing, and dynamic installation of specialized capabilities.

For deeper technical details on specific components, see the child pages:
- [Skills & Skill Packages](#3.2.1) — Skill format (`SKILL.md`), skill package store, ZIP import/parse, built-in skills, SkillHub tabs and installation flows.
- [AgentTeams & Multi-Agent Rooms](#3.2.2) — Team manager, host/member coordination, team room thread model, `ask_agent` dispatch, team stream rendering and wrap-up semantics.

---

## Expert Catalog & Bundled Library

The `ExpertCatalog` serves as the central registry for pre-configured expert blueprints. These templates combine system prompts, workspace configurations, skill references, and manifest metadata (such as icons and color themes) to bootstrap agents.

### Implementation Details
- **`ExpertCatalog` Class**: Defined in `octop.infra.agents.experts.catalog`, it scans library roots to load `manifest.json` definitions and metadata for each expert [src/octop/infra/agents/experts/catalog.py:30-38]().
- **Manifest Generation**: When importing certain market templates, Octop can dynamically generate welcome metadata, quick prompts, and task examples via `generate_and_apply_skillhub_manifest_assets` using an internal generator model and prompt [src/octop/infra/agents/experts/manifest_generator.py:78-126]().
- **API Routing**: The `/api/experts` endpoints expose bundled library summaries, lazy file previews (`file_contents`), and expert creation helpers [src/octop/api/routers/experts.py:1-10]().

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Catalog Scanning** | `ExpertCatalog` | Scans workspace and bundled directories for expert templates [src/octop/infra/agents/experts/catalog.py:30-38]() |
| **Manifest Enrichment** | `generate_skillhub_manifest_assets` | Generates localized quick prompts and welcome text via LLM [src/octop/infra/agents/experts/manifest_generator.py:128-184]() |
| **Experts Router** | `router` | FastAPI router serving bundled summaries and expert markets [src/octop/api/routers/experts.py:78-80]() |

**Sources:** [src/octop/infra/agents/experts/catalog.py:30-38](), [src/octop/infra/agents/experts/manifest_generator.py:78-184](), [src/octop/api/routers/experts.py:1-80]()

---

## Workspace Files: SOUL, IDENTITY, AGENTS & Publishing

When an agent is instantiated from an expert template, its operational rules and persona are persisted as modular Markdown files inside its workspace (`SOUL.md`, `IDENTITY.md`, `AGENTS.md`) alongside a `manifest.json`.

### Workspace File Conventions
1. **`SOUL.md`**: Defines core values, inner monologues, hard prohibitions, and high-level behavioral bounds (e.g., medical safety boundaries in specialized clinical templates) [src/octop/infra/agents/experts/library/clinical-learning-subscription/SOUL.md:1-25]().
2. **`IDENTITY.md`**: Outlines external persona attributes, naming conventions, and role summaries.
3. **`AGENTS.md`**: Specifies operational procedures, intent-routing rules, and subagent collaboration boundaries [src/octop/infra/agents/experts/library/clinical-learning-subscription/AGENTS.md:1-20]().
4. **Expert Publishing**: Users can snapshot an owned agent workspace into a globally installable published expert using `publish_agent_expert` and manage it via `publishedExpertsApi` [src/octop/infra/agents/experts/published_creation.py:173-188](), [dashboard/src/api/modules/publishedExperts.ts:85-111]().

**Sources:** [src/octop/infra/agents/experts/library/clinical-learning-subscription/SOUL.md:1-25](), [src/octop/infra/agents/experts/library/clinical-learning-subscription/AGENTS.md:1-20](), [src/octop/infra/agents/experts/published_creation.py:173-188](), [dashboard/src/api/modules/publishedExperts.ts:85-111]()

---

## SkillHub: Remote Market & Expert Instantiation

The SkillHub remote market allows users to search, preview, and install expert skillsets dynamically from a central repository.

### Market Integration & Creation Flow
- **Market Browsing**: The `/api/experts/hub` endpoints fetch remote market cards and detail payloads through `browse_skillsets` and `fetch_skillset` [src/octop/api/routers/experts.py:7-9](), [src/octop/infra/agents/experts/skillhub_market.py:69-74]().
- **Agent Instantiation**: Installing a market expert or published template calls backend creation flows like `create_skillhub_market_agent` or `install_published_expert_agent`, configuring runtimes, default models, conversation modes, and workspace patches [src/octop/api/routers/experts.py:46-59](), [src/octop/infra/agents/experts/published_creation.py:43-63]().

**Sources:** [src/octop/api/routers/experts.py:1-60](), [src/octop/infra/agents/experts/skillhub_market.py:69-74](), [src/octop/infra/agents/experts/published_creation.py:43-63]()

---

## Component Mapping: Natural Language to Code Entities

The following diagram bridges high-level expert library concepts to their corresponding Python modules and frontend components.

### Expert Subsystem Architecture
```mermaid
graph TD
    subgraph "Dashboard Frontend"
        ExpertsPage["dashboard/src/pages/Experts/index.tsx::ExpertsPage"]
        CreateDrawer["dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx::CreateFromExpertDrawer"]
        EditDrawer["dashboard/src/pages/Experts/components/EditAgentDrawer.tsx::EditAgentDrawer"]
    end

    subgraph "Backend API"
        ExpertsRouter["src/octop/api/routers/experts.py::router"]
        Catalog["src/octop/infra/agents/experts/catalog.py::ExpertCatalog"]
        PublishedCreation["src/octop/infra/agents/experts/published_creation.py::publish_agent_expert"]
        ManifestGen["src/octop/infra/agents/experts/manifest_generator.py::generate_and_apply_skillhub_manifest_assets"]
    end

    subgraph "Workspace Files"
        Workspace["BackendWorkspace"]
        Soul["SOUL.md"]
        Agents["AGENTS.md"]
        Manifest["manifest.json"]
    end

    ExpertsPage -- "Opens" --> CreateDrawer
    ExpertsPage -- "Opens" --> EditDrawer
    CreateDrawer -- "POST /api/agents/from-expert/{id}" --> ExpertsRouter
    EditDrawer -- "POST /agents/{id}/publish-expert" --> ExpertsRouter
    
    ExpertsRouter -- "Calls" --> Catalog
    ExpertsRouter -- "Calls" --> PublishedCreation
    Catalog -- "Enriches with" --> ManifestGen
    
    PublishedCreation -- "Snapshots" --> Workspace
    Workspace -- "Contains" --> Soul
    Workspace -- "Contains" --> Agents
    Workspace -- "Contains" --> Manifest
```
**Sources:** [dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx:1-120](), [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:1-65](), [src/octop/api/routers/experts.py:1-68](), [src/octop/infra/agents/experts/catalog.py:30-38](), [src/octop/infra/agents/experts/published_creation.py:173-188]()

---

# Page: Skills & Skill Packages

# Skills & Skill Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/anti-spam-issues.yml](.github/workflows/anti-spam-issues.yml)
- [dashboard/src/api/modules/skillPackages.test.ts](dashboard/src/api/modules/skillPackages.test.ts)
- [dashboard/src/api/modules/skillPackages.ts](dashboard/src/api/modules/skillPackages.ts)
- [dashboard/src/api/types/skillPackage.ts](dashboard/src/api/types/skillPackage.ts)
- [dashboard/src/pages/Agent/Memory/VectorSearchConfig.tsx](dashboard/src/pages/Agent/Memory/VectorSearchConfig.tsx)
- [dashboard/src/pages/Agent/Memory/shared/deprecateAtom.tsx](dashboard/src/pages/Agent/Memory/shared/deprecateAtom.tsx)
- [dashboard/src/pages/Agent/Skills/components/InstalledSkillsTab.tsx](dashboard/src/pages/Agent/Skills/components/InstalledSkillsTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/PushSkillToPackageModal.tsx](dashboard/src/pages/Agent/Skills/components/PushSkillToPackageModal.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillCard.tsx](dashboard/src/pages/Agent/Skills/components/SkillCard.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillDrawer.test.ts](dashboard/src/pages/Agent/Skills/components/SkillDrawer.test.ts)
- [dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx](dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx](dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillImportModal.test.tsx](dashboard/src/pages/Agent/Skills/components/SkillImportModal.test.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillImportModal.tsx](dashboard/src/pages/Agent/Skills/components/SkillImportModal.tsx)
- [dashboard/src/pages/Agent/Skills/components/SkillPackagesTab.tsx](dashboard/src/pages/Agent/Skills/components/SkillPackagesTab.tsx)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts)
- [dashboard/src/pages/Agent/Skills/components/skillHubCache.ts](dashboard/src/pages/Agent/Skills/components/skillHubCache.ts)
- [dashboard/src/pages/Agent/Skills/index.module.less](dashboard/src/pages/Agent/Skills/index.module.less)
- [dashboard/src/pages/Agent/Skills/useSkills.ts](dashboard/src/pages/Agent/Skills/useSkills.ts)
- [dashboard/src/pages/SkillPackages/SkillsetFromHubDrawer.tsx](dashboard/src/pages/SkillPackages/SkillsetFromHubDrawer.tsx)
- [src/octop/api/routers/skill_packages.py](src/octop/api/routers/skill_packages.py)
- [src/octop/api/routers/skills.py](src/octop/api/routers/skills.py)
- [src/octop/i18n/domains/stream.py](src/octop/i18n/domains/stream.py)
- [src/octop/infra/agents/builtin_skills/__init__.py](src/octop/infra/agents/builtin_skills/__init__.py)
- [src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md](src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md)
- [src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py](src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py)
- [src/octop/infra/agents/experts/skillhub_market.py](src/octop/infra/agents/experts/skillhub_market.py)
- [src/octop/infra/backup/workspace_archive.py](src/octop/infra/backup/workspace_archive.py)
- [src/octop/infra/skills/skill_package_store.py](src/octop/infra/skills/skill_package_store.py)
- [src/octop/infra/skills/skill_packages.py](src/octop/infra/skills/skill_packages.py)
- [tests/integration/test_skill_packages_api.py](tests/integration/test_skill_packages_api.py)
- [tests/integration/test_skills_api.py](tests/integration/test_skills_api.py)
- [tests/integration/test_skills_hub.py](tests/integration/test_skills_hub.py)
- [tests/unit/agents/test_octop_builtin_skills.py](tests/unit/agents/test_octop_builtin_skills.py)
- [tests/unit/agents/test_skill_package_store.py](tests/unit/agents/test_skill_package_store.py)
- [tests/unit/agents/test_skill_packages.py](tests/unit/agents/test_skill_packages.py)
- [tests/unit/agents/test_skillhub_market.py](tests/unit/agents/test_skillhub_market.py)
- [tests/unit/backup/test_workspace_archive.py](tests/unit/backup/test_workspace_archive.py)
- [tests/unit/i18n/test_stream.py](tests/unit/i18n/test_stream.py)
- [tests/unit/test_skillhub_install_metadata.py](tests/unit/test_skillhub_install_metadata.py)
- [tests/unit/test_skills_hub_errors.py](tests/unit/test_skills_hub_errors.py)

</details>



This page covers the technical implementation of Octop's agent skill system, including the `SKILL.md` format specification, global and per-agent skill package storage (`SkillPackageStore`), ZIP import/parsing pipelines, built-in skill seeding (`_builtin_skills`), and the SkillHub remote marketplace integration flows.

---

## 1. Skill Format & Manifest Specification (`SKILL.md`)

Each skill in Octop resides in a dedicated directory under either the agent's workspace (`skills/<slug>/SKILL.md`) or the global package repository (`_builtin_skills/<slug>/SKILL.md`) [src/octop/api/routers/skills.py:80-184](). 

A skill file consists of a YAML frontmatter block followed by markdown instructions describing how and when the agent should invoke the skill [src/octop/api/routers/skills.py:110-133]().

```yaml
---
name: file-reader
description: Read and summarize text files
metadata:
  octop:
    emoji: 📄
    label:
      zh: PDF 阅读
      en: PDF Reader
    summary:
      zh: 阅读和处理 PDF
      en: Read and process PDFs
---
# File Reader
Use this skill when the user asks to read text files.
```

### Frontmatter Parsing and Presentation
The backend parses frontmatter using `_parse_frontmatter()`, supporting standard YAML delimiters (`---`) [src/octop/api/routers/skills.py:110-133]() and localizing presentation metadata via `apply_skill_presentation()` according to the request's `Accept-Language` header [src/octop/api/routers/skills.py:155-171](). 

The frontend counterpart (`SkillDrawer.tsx` / `parseSkillEmojiAndMetadata`) handles form state serialization and markdown construction [dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx:123-201]().

Sources:
- `src/octop/api/routers/skills.py`
- `tests/integration/test_skills_api.py`
- `dashboard/src/pages/Agent/Skills/components/SkillDrawer.tsx`

---

## 2. Skill Packages & `SkillPackageStore`

Global skill packages are managed centrally via `SkillPackageStore`, which persists skill package contents and archives below a host-local root directory [src/octop/infra/skills/skill_package_store.py:68-96]().

```
Natural Language Space          Code Entity Space (Data Flow)
──────────────────────          ─────────────────────────────
Global Skill Store         ===> `SkillPackageStore` (class)
                                 ├── `repo`: `SkillPackageRepo`
                                 └── `root`: `Path`
                                      ├── `create()` [src/octop/infra/skills/skill_package_store.py:75-93]()
                                      ├── `list_skill_summaries()` [src/octop/infra/skills/skill_package_store.py:98-154]()
                                      └── `write_skill()` [src/octop/infra/skills/skill_package_store.py:156-180]()
```

### Key Operations & Validations
- **Slug Validation**: `validate_skill_slug()` ensures package and skill slugs contain no path traversal sequences (`../`, absolute paths, null bytes) [src/octop/infra/skills/skill_packages.py:63-64]().
- **Size Enforcements**: `MAX_SKILL_BYTES` (default 64 MB) bounds total payload sizes during import or upload [tests/unit/agents/test_skill_packages.py:132-143]().
- **UTF-8 Resilience**: Manifest readers fall back to `repair_skill_manifest_file()` when encountering invalid encodings, flagging corrupted manifests gracefully [src/octop/infra/skills/skill_package_store.py:113-138]().

Sources:
- `src/octop/infra/skills/skill_package_store.py`
- `src/octop/infra/skills/skill_packages.py`
- `tests/unit/agents/test_skill_packages.py`

---

## 3. ZIP Import & Parsing Pipeline

Users can import custom skill packages or entire workspaces via ZIP archives. The frontend parser (`parseSkillZip`) and backend resolver (`resolve_skill_package`) handle normalization, structural validation, and wrapper stripping [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:83-86]().

```mermaid
graph TD
    A["User Uploads ZIP File"] --> B["parseSkillZip() JSZip Loader"]
    B --> C["isSkippedPath() / SKIP_MARKERS Filter"]
    C --> D["stripOuterWrapper() Wrapper Detection"]
    D --> E["Group Files by Top-Level Folder"]
    E --> F["Pass 2: Reattach Empty Directory Markers"]
    F --> G["ParsedZipSkill[] Array Output"]
    G --> H["POST /api/agents/{aid}/skills or Package Endpoint"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts`, `src/octop/infra/skills/skill_packages.py`, `tests/unit/backup/test_workspace_archive.py`*

### Parsing Steps
1. **Unzipping & Filtering**: `JSZip.loadAsync()` loads the binary blob while stripping macOS metadata (`__MACOSX/`, `.DS_Store`) and files exceeding 64 MB [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:87-95]().
2. **Wrapper Stripping**: `stripOuterWrapper()` detects single root folder wrappers that do not contain a direct `SKILL.md` and unwraps them so nested skill directories become top-level entries [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:61-81]().
3. **Empty Directory Preservation**: Folder entries ending with `/` without descendant files are preserved as empty directory markers (`ai/`, `scripts/`) so structural scaffolding survives roundtrips [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts:138-166]().

Sources:
- `dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts`
- `src/octop/infra/skills/skill_packages.py`
- `tests/unit/backup/test_workspace_archive.py`

---

## 4. Built-in Skills & Seeding

Octop seeds a set of mandatory built-in skills into every newly provisioned agent workspace [src/octop/infra/agents/builtin_skills/__init__.py:1-47](). 

### Seeding Mechanism
- `sync_octop_builtin_skills()` inspects the bundled package resources under `octop.infra.agents.builtin_skills` [src/octop/infra/agents/builtin_skills/__init__.py:41-58]().
- It substitutes runtime path placeholders (`{{OCTOP_WORKSPACE}}`, `{{OCTOP_SKILLS}}`, `{{OCTOP_BUILTIN_SKILLS}}`) with agent-facing absolute or relative paths [src/octop/infra/agents/builtin_skills/__init__.py:59-78]().
- Superseded skills (such as legacy `install-skill`) are automatically purged [src/octop/infra/agents/builtin_skills/__init__.py:83-86]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Agent Workspace Seeding"]
    end

    subgraph "Code Entity Space"
      B["sync_octop_builtin_skills(workspace)"] --> C["resources.files(_PACKAGE)"]
      C --> D["_collect_files()"]
      D --> E["Token Replacement ({{OCTOP_WORKSPACE}}, etc.)"]
      E --> F["workspace.aupload_many()"]
    end

    A --> B

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `src/octop/infra/agents/builtin_skills/__init__.py`, `tests/unit/agents/test_octop_builtin_skills.py`*

Sources:
- `src/octop/infra/agents/builtin_skills/__init__.py`
- `tests/unit/agents/test_octop_builtin_skills.py`

---

## 5. SkillHub Marketplace & Installation Flows

The SkillHub marketplace allows users to browse, search, and install community skills directly into agents or global skill package stores [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:1-110]().

### UI Tabs & Ranking Types
The `SkillHubTab` component organizes discoveries into four ranking tabs fetched from upstream endpoints:
- `recommended`: Curated editorial recommendations [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `trending`: Rising community adoption [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `hot`: All-time download volume [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()
- `newest`: Recently published packages [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:32-39]()

### Installation Data Flow
When a user triggers an installation from the marketplace drawer:
1. The frontend invokes `skillHubInstallPath()` targeting the agent or package store [dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx:144-152]().
2. The backend downloads the skill package via `download_skillhub_package()` from `skillhub_market` [tests/integration/test_skills_hub.py:163-184]().
3. Presentation metadata (display names, localized labels, summaries, icon URLs) is persisted alongside the skill frontmatter [tests/integration/test_skills_hub.py:195-207]().

Sources:
- `dashboard/src/pages/Agent/Skills/components/SkillHubTab.tsx`
- `src/octop/infra/agents/experts/skillhub_market.py`
- `tests/integration/test_skills_hub.py`

---

# Page: AgentTeams & Multi-Agent Rooms

# AgentTeams & Multi-Agent Rooms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx)
- [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx)
- [dashboard/src/pages/Chat/components/ChatTitleBar.tsx](dashboard/src/pages/Chat/components/ChatTitleBar.tsx)
- [dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx](dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts](dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts)
- [dashboard/src/pages/Chat/hooks/useCollapseThinking.ts](dashboard/src/pages/Chat/hooks/useCollapseThinking.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.test.ts](dashboard/src/pages/Chat/utils/messageGrouping.test.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.ts](dashboard/src/pages/Chat/utils/messageGrouping.ts)
- [docs/expert-teams.md](docs/expert-teams.md)
- [src/octop/infra/agents/teams/__init__.py](src/octop/infra/agents/teams/__init__.py)
- [src/octop/infra/agents/teams/team_manager.py](src/octop/infra/agents/teams/team_manager.py)
- [src/octop/infra/agents/teams/template/AGENTS.md](src/octop/infra/agents/teams/template/AGENTS.md)
- [src/octop/infra/agents/teams/template/SOUL.md](src/octop/infra/agents/teams/template/SOUL.md)
- [src/octop/infra/db/repos/sessions.py](src/octop/infra/db/repos/sessions.py)
- [src/octop/infra/gateway/slash/handlers/memory.py](src/octop/infra/gateway/slash/handlers/memory.py)
- [src/octop/infra/gateway/threads.py](src/octop/infra/gateway/threads.py)
- [tests/unit/db/test_repo_sessions_threads.py](tests/unit/db/test_repo_sessions_threads.py)
- [tests/unit/gateway/test_global_processor_team.py](tests/unit/gateway/test_global_processor_team.py)

</details>



## Purpose and Scope

This page details the multi-agent team subsystem in Octop, covering the `TeamManager` runtime, peer session isolation via `ThreadRegistry`, the `ask_agent` dispatch protocol between hosts and member experts, team thread models, and frontend live stream rendering with wrap-up semantics.

---

## 1. TeamManager & Room Architecture

The multi-agent team architecture relies on a designated team host (a wrapped expert configured with team system prompts) that coordinates one or more member experts [src/octop/infra/agents/teams/team_manager.py:1-10](). While the harness engine manages core execution and tool invocations, `TeamManager` coordinates room-side state, project history, and peer communication streams [src/octop/infra/agents/teams/team_manager.py:100-118]().

The host agent uses a specialized runtime briefing combined with custom system prompts via `host_system_prompt()` [src/octop/infra/agents/teams/team_manager.py:87-97](). Member agents operate as independent expert nodes accessed through the `ask_agent` tool dispatch [src/octop/infra/agents/teams/team_manager.py:1-4]().

### Diagram: Team Room Dispatch Architecture (Natural Language to Code Entity)

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    UserPrompt["User Team Room Query"] --> HostAgent["Team Host Agent"]
    HostAgent -->|"Delegate Task"| MemberAgent["Member Expert (e.g. Researcher/Doctor)"]
    MemberAgent -->|"Synthesized Findings"| HostAgent
    HostAgent -->|"Final Wrap-up"| UserResponse["User Interface Output"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    GlobalProc["GlobalProcessor\nsrc/octop/infra/gateway/process/processor.py"] --> TeamMgr["TeamManager\nsrc/octop/infra/agents/teams/team_manager.py"]
    TeamMgr -->|"prepare_peer_session()"| ThreadReg["ThreadRegistry\nsrc/octop/infra/gateway/threads.py"]
    TeamMgr -->|"compose_followup()"| InboxMsg["InboxMessage / ReplyEvent\noctop_harness.teams"]
    ChatStore["chatStore.teamStream.test.ts\nStreaming State"] --> MsgGroup["groupConsecutiveAssistantMessages()\ndashboard/src/pages/Chat/utils/messageGrouping.ts"]
  end

  HostAgent -.-> TeamMgr
  MemberAgent -.-> InboxMsg
  UserResponse -.-> ChatStore
```
Sources: `src/octop/infra/agents/teams/team_manager.py:1-118`, `src/octop/infra/gateway/threads.py:13-79`, `dashboard/src/pages/Chat/utils/messageGrouping.ts:153-196`

---

## 2. Team Room Thread Model & Routing

Team rooms require specialized thread and session isolation so that peer dispatches do not collide with standard 1:1 direct message (DM) histories. The `ThreadRegistry` class constructs unique session keys and manages thread bindings [src/octop/infra/gateway/threads.py:13-79]().

When a team host delegates a task to a member via `ask_agent`, `ThreadRegistry.peer_room_session_key()` generates a session key scoped to the specific room thread ID [src/octop/infra/gateway/threads.py:58-79](). This isolates the member's execution context from its global 1:1 DM channel [src/octop/infra/agents/teams/team_manager.py:148-161]().

```python
# Session key structure for team rooms and peer calls
session_key = ThreadRegistry.peer_room_session_key(
    source_session_key,
    agent_id,
    room_thread_id=room_thread_id,
    group=True
)
```

The underlying database representation is managed by `SessionRepo`, which upserts sessions with backfilled channel metadata and routing properties [src/octop/infra/db/repos/sessions.py:111-172]().

### Diagram: Thread Routing & Storage Flow

```mermaid
graph TD
  Req["Incoming ask_agent Call"] --> Reg["ThreadRegistry.peer_room_session_key()\nsrc/octop/infra/gateway/threads.py"]
  Reg --> Check["SessionRepo.get()\nsrc/octop/infra/db/repos/sessions.py"]
  Check -->|Exists| UseThread["Reuse bound thread_id"]
  Check -->|Missing| InsertThread["ThreadRepo.insert()\nsrc/octop/infra/db/repos/threads.py"]
  InsertThread --> UpsertSession["SessionRepo.upsert()\nsrc/octop/infra/db/repos/sessions.py"]
  UpsertSession --> ActiveSession["Active Member Session Ready"]
```
Sources: `src/octop/infra/gateway/threads.py:58-184`, `src/octop/infra/db/repos/sessions.py:111-172`

---

## 3. The `ask_agent` Dispatch & Peer Session Coordination

The `TeamManager` handles the lifecycle of an `ask_agent` call through `prepare_peer_session()`, which initializes peer threads, stores dispatched prompts, and sets up session structures for member execution [src/octop/infra/agents/teams/team_manager.py:125-186]().

1. **Group and Peer Detection**: `_is_group_dispatch()` determines whether the delegation occurs within a multi-agent room context [src/octop/infra/agents/teams/team_manager.py:134]().
2. **Assignment Text Generation**: The system builds structured assignment descriptions for the member expert [src/octop/infra/agents/teams/team_manager.py:139]().
3. **Stashing Peer Prompts**: `stash_peer_prompt()` caches the context required for the member agent to understand its assignment within the room [src/octop/infra/agents/teams/team_manager.py:142-147]().
4. **Follow-up Composition**: `GlobalProcessor.compose_followup()` formats the returning findings or error states, injecting member answers into the host's wake-up prompt while enforcing character limits [tests/unit/gateway/test_global_processor_team.py:80-134]().

```python
def test_compose_followup_truncates_long_member_result(processor_env: dict) -> None:
    # Truncation logic ensures fan-in history stays lean under _FOLLOWUP_RESULT_MAX_CHARS
    ...
```
Sources: `src/octop/infra/agents/teams/team_manager.py:125-186`, `tests/unit/gateway/test_global_processor_team.py:80-134`

---

## 4. Team Stream Rendering & Wrap-up Semantics

On the frontend, multi-agent room streams interleave tokens and tool executions from both the host and various member experts. The chat store and UI components process these streams to maintain clean separation between speakers [dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts:12-85]().

### Speaker Grouping & Message Partitioning

* **`sameStreamingSpeaker()`**: In team rooms, every frame is explicitly stamped with an `agent_id`. Unlabeled tokens are never aliased to the host in team mode to prevent distinct member streams from merging [dashboard/src/pages/Chat/utils/messageGrouping.ts:22-37]().
* **`groupConsecutiveAssistantMessages()`**: Groups assistant and tool rows into unified turns while breaking groups when the speaker ID changes or when a team wrap-up flag is encountered [dashboard/src/pages/Chat/utils/messageGrouping.ts:153-196]().
* **`findSpeakerThreadToContinue()`**: Allows team members to keep a single answer bubble across completed ReAct tool iterations while treating completed host dispatches as turn breaks for subsequent wrap-ups [dashboard/src/pages/Chat/utils/messageGrouping.ts:78-117]().

### Diagram: Frontend Stream Ingestion to Render Pipeline (Natural Language to Code Entity)

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
  WsStream["WebSocket Stream (Host + Member Chunks)"] --> LiveIngest["Live Team Room Chat View"]
  LiveIngest --> FoldedThinking["Collapsed Thinking & Tool Summaries"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
  WsStream --> IngestFn["ingestHarnessChunk()\ndashboard/src/pages/Chat/hooks/chatStore.ts"]
  IngestFn --> Grouping["groupConsecutiveAssistantMessages()\ndashboard/src/pages/Chat/utils/messageGrouping.ts"]
  Grouping --> ProcessSummary["AssistantProcessSummary\ndashboard/src/pages/Chat/components/AssistantProcessSummary.tsx"]
  ProcessSummary --> TurnBlocks["TurnProcessBlocks\ndashboard/src/pages/Chat/components/TurnProcessBlocks.tsx"]
  TurnBlocks --> StorageKey["useCollapseThinking()\ndashboard/src/pages/Chat/hooks/useCollapseThinking.ts"]
  end

  FoldedThinking -.-> ProcessSummary
```
Sources: `dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts:12-85`, `dashboard/src/pages/Chat/utils/messageGrouping.ts:22-196`, `dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-195`, `dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx:32-117`, `dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:16-21`

### UI State and Collapse Preferences

Team rooms default to collapsed thinking and tool execution logs while streaming to reduce visual clutter during multi-agent consultations [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:77](). This is governed by `useCollapseThinking(isTeam)` which stores preferences under dedicated keys (`octop:collapse-thinking:team` vs solo) in local storage [dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:4-21]().
Sources: `dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-197`, `dashboard/src/pages/Chat/hooks/useCollapseThinking.ts:1-21`

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_CN.md](README_CN.md)
- [dashboard/src/api/modules/memoryDashboard.ts](dashboard/src/api/modules/memoryDashboard.ts)
- [dashboard/src/pages/Agent/Memory/AtomsList.test.tsx](dashboard/src/pages/Agent/Memory/AtomsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/AtomsList.tsx](dashboard/src/pages/Agent/Memory/AtomsList.tsx)
- [dashboard/src/pages/Agent/Memory/JournalList.tsx](dashboard/src/pages/Agent/Memory/JournalList.tsx)
- [dashboard/src/pages/Agent/Memory/MemoryTree.tsx](dashboard/src/pages/Agent/Memory/MemoryTree.tsx)
- [dashboard/src/pages/Agent/Memory/Overview.tsx](dashboard/src/pages/Agent/Memory/Overview.tsx)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/assets/qrcode.png](docs/assets/qrcode.png)
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [scripts/README.md](scripts/README.md)
- [src/octop/api/routers/memory.py](src/octop/api/routers/memory.py)
- [tests/integration/test_memory_api.py](tests/integration/test_memory_api.py)

</details>



The Octop Memory System provides agents with long-term retention capabilities, transforming transient chat logs into structured, searchable knowledge. It implements a multi-stage pipeline that distills raw conversational data into refined "Atoms" and "Entities," which are then used for semantic retrieval and proactive user engagement.

## Architectural Overview

The system operates as a tiered pipeline, moving from high-volume raw data to high-value structured insights. Each agent maintains its own isolated memory space, backed by a dedicated SQLite database located at `~/.octop/agents/<agent_id>/memory.sqlite` [src/octop/api/common/memory_client.py:30-32](), [src/octop/api/common/memory_client.py:111-112]().

### Memory Pipeline Flow

The transformation process follows four distinct levels:

1. **Raw Events (L0):** Captured fragments of interaction (user messages, AI replies, tool results) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:2-4]().
2. **Candidates (L1):** Draft memories generated by an auxiliary LLM (the `aux_model`) that await review or automatic promotion [README_CN.md:89-93](), [dashboard/src/pages/Agent/Memory/Overview.tsx:201-205]().
3. **Atoms (L2):** Verified, discrete units of information (e.g., "User prefers dark chocolate") [dashboard/src/pages/Agent/Memory/Overview.tsx:176-180]().
4. **Entities (L3):** High-level clusters representing people, projects, or concepts that group related Atoms into a "Memory Tree" [dashboard/src/pages/Agent/Memory/Overview.tsx:181-185]().

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual memory pipeline with the underlying code structures and storage.

**Diagram: Memory Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Chat Message"]
        B["Extracted Fact"]
        C["Thematic Topic"]
    end

    subgraph "Code Entity Space"
        A -->|Captured by| RE["RawEvent (L0)"]
        RE -->|aux_model Extraction| CAN["Candidate (L1)"]
        CAN -->|Promotion| ATM["Atom (L2)"]
        ATM -->|Clustering| ENT["Entity (L3)"]
        
        subgraph "Persistence: memory.sqlite"
            RE_DB["raw_events (table)"]
            ATM_DB["atoms (table)"]
            ENT_DB["entities (table)"]
        end
        
        RE --- RE_DB
        ATM --- ATM_DB
        ENT --- ENT_DB
    end

    subgraph "System Components"
        AM["AgentManager"]
        MC["_MemoryCache (memory_client.py)"]
        H["harness_memory.core.Memory"]
        B["harness_memory.adapters.bridge.handlers.Bridge"]
    end

    AM -->|Manages| H
    H -->|Uses| B
    MC -->|Caches| H
    MC -->|Caches| B
    B -->|Interacts with DB| RE_DB
    B -->|Interacts with DB| ATM_DB
    B -->|Interacts with DB| ENT_DB
```
Sources: [src/octop/api/common/memory_client.py:38-44](), [src/octop/api/common/memory_client.py:54-55](), [src/octop/api/common/memory_client.py:64-70]()

## Distillation & Triggers

Memory extraction is managed by the `AgentManager` and executed within the `HarnessAgent` runtime. Octop supports multiple trigger modes to initiate the distillation of Raw Events into Candidates, including idle thresholds, fixed intervals, and session termination boundaries.

For comprehensive details on RawEvent capture, candidate generation, promotion/rejection workflows, atom deprecation, episodes, journal audit logs, and memory maintenance, see [Memory Pipeline Internals](#3.3.1).

Sources: [README_CN.md:89-93](), [dashboard/src/pages/Agent/Memory/Overview.tsx:201-205]()

## Vector Search & Retrieval

Octop utilizes vector embeddings to perform semantic search across the Memory System. When an agent processes a query, it retrieves relevant Atoms based on vector similarity, allowing it to "remember" context from weeks or months prior. The system uses a unified `aux_model` (configured per agent) to handle both light-tier extraction and heavy-tier reasoning for memory maintenance.

Sources: [README_CN.md:89-93](), [src/octop/api/routers/memory.py:63-66]()

## Memory Dashboard UI

The Memory Dashboard provides a transparent view into what the agent has learned. It is implemented as a per-agent interface within the `MemoryPage` component [dashboard/src/pages/Agent/Memory/Overview.tsx:118-121](). The `MemoryLayerView` component provides a shared shell for displaying paginated lists with detail drawers across different memory layers [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7]().

For details on component structure, statistics, AtomsList, MemoryTree, RawEventsList, JournalList, and vector search configuration, see [Memory Dashboard UI](#3.3.2).

**Diagram: Memory Dashboard Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_QUERY["User Query & Chat UI"]
    end

    subgraph "Code Entity Space"
        MP["MemoryPage (index.tsx)"]
        OV["Overview.tsx"]
        RL["RawEventsList.tsx"]
        JL["JournalList.tsx"]
        MLV["MemoryLayerView.tsx"]

        MR["memory.py (FastAPI Router)"]
        MC["memory_client.py (RPC Client)"]

        HM["harness_memory.core.Memory"]
        HB["harness_memory.adapters.bridge.handlers.Bridge"]

        DB["memory.sqlite (Agent-specific)"]
    end

    NL_QUERY --> MP
    MP --> OV
    MP --> RL
    MP --> JL
    OV -- "statsCounts()" --> MR
    RL -- "listRawEvents()" --> MR
    JL -- "listJournal()" --> MR
    MR -- "call_memory_rpc()" --> MC
    MC -- "get_or_open()" --> HM
    MC -- "get_or_open()" --> HB
    HB -- "handle(payload)" --> HM
    HM -- "Reads/Writes" --> DB
    RL -- "Uses" --> MLV
    JL -- "Uses" --> MLV
```
Sources: [dashboard/src/pages/Agent/Memory/Overview.tsx:33-38](), [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:17-20](), [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:16-20](), [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7](), [src/octop/api/common/memory_client.py:125-134](), [src/octop/api/common/memory_client.py:136-142]()

---

# Page: Memory Pipeline Internals

# Memory Pipeline Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/memoryDashboard.ts](dashboard/src/api/modules/memoryDashboard.ts)
- [dashboard/src/pages/Agent/Memory/AtomsList.test.tsx](dashboard/src/pages/Agent/Memory/AtomsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/AtomsList.tsx](dashboard/src/pages/Agent/Memory/AtomsList.tsx)
- [dashboard/src/pages/Agent/Memory/JournalList.test.tsx](dashboard/src/pages/Agent/Memory/JournalList.test.tsx)
- [dashboard/src/pages/Agent/Memory/JournalList.tsx](dashboard/src/pages/Agent/Memory/JournalList.tsx)
- [dashboard/src/pages/Agent/Memory/MemoryTree.tsx](dashboard/src/pages/Agent/Memory/MemoryTree.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.tsx)
- [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx](dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx)
- [src/octop/api/routers/memory.py](src/octop/api/routers/memory.py)
- [tests/integration/test_memory_api.py](tests/integration/test_memory_api.py)

</details>



The Memory Pipeline in Octop is a multi-stage distillation process that transforms transient conversation logs into structured, long-term semantic knowledge. This system enables agents to maintain continuity across sessions by identifying user preferences, tasks, facts, and emotional episodes.

## Pipeline Overview

The pipeline operates as a directed flow from unstructured "Raw Events" to validated "Atoms" linked to "Entities".

```mermaid
graph TD
    subgraph "Capture Layer"
        A["RawEvent (User/Assistant Message)"]
    end

    subgraph "Distillation Layer (aux_model)"
        B["Candidate Generation"]
        C["Episode Creation (Emotional Diary)"]
    end

    subgraph "Review Layer"
        D{"Human-in-the-Loop / Auto-Promote"}
        E["Promoted (Atom)"]
        F["Rejected"]
    end

    subgraph "Knowledge Layer"
        G["Entity (Subject/Object)"]
        H["Atom (Fact/Preference/Task)"]
        I["Journal (Audit Log)"]
    end

    A --> B
    A --> C
    B --> D
    D --> E
    D --> F
    E --> H
    H --> G
    E -.-> I
    F -.-> I
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-61`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:154-177`

---

## 1. RawEvent Capture
The pipeline begins by capturing `RawEvent` objects. These represent the ground truth of the conversation, including user messages and assistant responses [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx:38-47]().

Key attributes include:
- `session_id` and `thread_id` for context grouping.
- `event_type` (e.g., `user_message`, `assistant_message`, `tool_call`, `tool_result`) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:52-62]().
- `content` (the actual text) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:171-172]().
- `timestamp` (ISO string) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:44]().

The `RawEventsList` component in the dashboard provides a paginated view of these events, allowing filtering by `event_type` and content search [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:88-89]().

**Sources:**
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:1-9`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:38-47`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:52-62`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:88-89`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:171-172`

---

## 2. Candidate Generation & `aux_model`
Distillation is triggered based on agent configuration. The `AgentManager` handles mapping the `memory.aux_model` setting to the underlying Harness extraction tiers.

### Trigger Modes
The system supports three primary trigger modes for extraction:
1.  **Idle:** Triggers after `extract_idle_seconds` of inactivity.
2.  **Interval:** Triggers periodically based on `extract_interval_seconds`.
3.  **Session End:** Triggers when a conversation session is explicitly closed.

### Candidate Schema
The `aux_model` analyzes raw events to produce `Candidate` objects. A candidate represents a "proposed" memory that has not yet been integrated into the long-term store.
- **Assertion:** The distilled fact (e.g., "User prefers Americano").
- **Verbatim Quote:** The specific text from the `RawEvent` that justifies the assertion.
- **Confidence/Importance:** Scoring used to prioritize review.

**Sources:**
- `src/octop/api/routers/memory.py:57-66`

---

## 3. Promotion, Rejection, and Deprecation
The workflow for moving data from the Candidate stage to the Knowledge stage is tracked in the `Journal`.

| Action | Result | Code Context |
| :--- | :--- | :--- |
| **Promote** | Candidate becomes an `AtomCard` linked to an `Entity`. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-42]() |
| **Reject** | Candidate is discarded; noted in Journal to prevent re-extraction. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:43-51]() |
| **Deprecate** | An existing `Atom` is marked as stale or incorrect. | [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:43-51]() |

### Code Entity Association
The following diagram bridges the logical workflow to the internal data structures used in the `harness_memory` integration.

```mermaid
classDiagram
    class RawEvent {
        +String id
        +String content
        +DateTime timestamp
        +String event_type
    }
    class Candidate {
        +String assertion
        +String verbatim_quote
        +String status
        +String recommended_action
    }
    class AtomCard {
        +String entity_id
        +String assertion
        +List search_terms
    }
    class JournalEntry {
        +String action
        +String target_atom_id
        +String actor
        +String target_summary
        +String note
    }

    RawEvent ..> Candidate : "Extracted by aux_model"
    Candidate --> AtomCard : "Promote action"
    AtomCard ..> JournalEntry : "Audit log"
    Candidate ..> JournalEntry : "Audit log"
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:37-61`
- `dashboard/src/pages/Agent/Memory/RawEventsList.tsx:154-177`

---

## 4. Episode Creation
Unlike `Atoms` (which are atomic facts), `Episodes` represent emotional diary entries or narrative summaries of interactions.
- They include `emotion` (e.g., "happy"), `intensity` (1-5), and `topics`.
- **Purpose:** Episodes are not used for standard RAG (Retrieval-Augmented Generation) during chat but feed into **Proactive Care** and periodic summaries.

---

## 5. Journal Audit Log
The `Journal` provides a "story-style" timeline of the pipeline's internal operations. It aggregates high-frequency pipeline actions (capture, extract, page_regen) into groups to reduce noise while keeping significant manual actions (promote, reject) as standalone entries [dashboard/src/pages/Agent/Memory/JournalList.tsx:1-7]().

The `JournalList` component in the dashboard displays these entries, showing the action, actor, and a summary of the target, with specific handling for `extract_run` actions to summarize the extraction statistics [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-116]().

### Grouping Logic
Internal pipeline actions are grouped if they occur within a 60-second window (`GROUP_GAP_MS`).

```mermaid
stateDiagram-v2
    [*] --> PipelineAction: capture / extract
    PipelineAction --> AggregatedGroup: Time < 60s
    PipelineAction --> NewGroup: Time > 60s
    [*] --> ManualAction: promote / reject / deprecate
    ManualAction --> StandaloneEntry: Always
```

**Sources:**
- `dashboard/src/pages/Agent/Memory/JournalList.tsx:1-7`
- `dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-116`

---

## 6. Implementation Details

### Memory Client and Caching
The backend manages `harness_memory.core.Memory` instances for each agent. This is a thread-safe LRU cache that stores instances keyed by `agent_id`.

- **`_MemoryCache.get_or_open`**: This method retrieves an existing `Memory` instance from the cache or creates a new one if not found or if the fingerprint has changed.
- **`memory_namespace`**: Each agent's memory is isolated using a unique namespace.
- **`memory_db_path`**: For SQLite backends, the default memory database file is `memory.sqlite` within the agent's workspace directory.
- **`call_memory_rpc`**: This function acts as a bridge, forwarding RPC calls to the `harness_memory` backend and handling potential errors.

### Frontend Display with `MemoryLayerView`
The dashboard components for displaying memory-related lists (like `RawEventsList`, `JournalList`, etc.) leverage a shared `MemoryLayerView` component [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7](). This component provides:
- **Pagination**: Handles current page, page size, and total counts [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:20-26]().
- **Toolbar**: A slot for filters and controls, such as the event type filter in `RawEventsList` [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:15]().
- **Loading and Empty States**: Displays skeletons during loading or an empty message/component when no items are present [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-100]().
- **Detail Drawer**: A common pattern for showing detailed information about a selected item [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:37-45]().

```mermaid
flowchart TD
    subgraph "Frontend (Dashboard)"
        RawEventsList[RawEventsList.tsx] --> MemoryLayerView[MemoryLayerView.tsx]
        JournalList[JournalList.tsx] --> MemoryLayerView
        MemoryLayerView -- "props: items, total, page, renderItem, renderDrawer" --> UI[Ant Design Components]
    end

    subgraph "Backend (Octop API)"
        API_Router[memory.py] -- "POST /agents/{agent_id}/memory/*" --> call_memory_rpc[call_memory_rpc]
        call_memory_rpc -- "JSON-RPC bridge" --> MemoryClient[_MemoryCache]
        MemoryClient --> HarnessMemory[harness_memory.core.Memory]
        HarnessMemory --> DB[SQLite/PostgreSQL]
    end

    RawEventsList -- "memoryDashboardApi.listRawEvents" --> API_Router
    JournalList -- "memoryDashboardApi.listJournal" --> API_Router
```

**Sources:**
- `src/octop/api/routers/memory.py:1-33`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:1-7`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:15`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:20-26`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:37-45`
- `dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-100`

---

# Page: Memory Dashboard UI

# Memory Dashboard UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Agent/Memory/JournalList.test.tsx](dashboard/src/pages/Agent/Memory/JournalList.test.tsx)
- [dashboard/src/pages/Agent/Memory/Overview.module.less](dashboard/src/pages/Agent/Memory/Overview.module.less)
- [dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.test.tsx)
- [dashboard/src/pages/Agent/Memory/RawEventsList.tsx](dashboard/src/pages/Agent/Memory/RawEventsList.tsx)
- [dashboard/src/pages/Agent/Memory/index.module.less](dashboard/src/pages/Agent/Memory/index.module.less)
- [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx](dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.tsx)
- [dashboard/src/pages/Control/TokenUsage/index.module.less](dashboard/src/pages/Control/TokenUsage/index.module.less)
- [dashboard/src/pages/Control/TokenUsage/index.tsx](dashboard/src/pages/Control/TokenUsage/index.tsx)

</details>



The Memory Dashboard UI is a comprehensive subsystem within the React/TypeScript SPA frontend [dashboard/src/pages/Agent/Memory/index.tsx:75-76]() designed to inspect, audit, and manage an agent's multi-tier memory pipeline. It bridges captured raw conversation events, LLM-generated candidates, consolidated memory atoms, and system operation journals.

---

## 1. MemoryPage Component Structure & Overview Stats

The `MemoryPage` component serves as the composition root for the memory management interface [dashboard/src/pages/Agent/Memory/index.tsx:75-76](). It implements a tab-based navigation shell managing state via `activeTab` and `libraryView` [dashboard/src/pages/Agent/Memory/index.tsx:79-80](). Pending candidate counts are dynamically polled and displayed using badge counters fetched via `memoryDashboardApi.statsCounts` [dashboard/src/pages/Agent/Memory/index.tsx:89-106]().

The overview tab presents high-level pipeline metrics, health statistics, and user dossier previews, summarizing the active memory footprint across L0 (raw events), L1 (candidates), and L2 (atoms).

Sources: [dashboard/src/pages/Agent/Memory/index.tsx:31-106](), [dashboard/src/pages/Agent/Memory/index.tsx:163-215]()

---

## 2. MemoryLayerView Generic Pattern

To maintain a consistent UI layout across distinct memory layers, Octop utilizes the `MemoryLayerView` generic component (`MemoryLayerView.tsx`) [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59](). This wrapper extracts common boilerplate and standardizes the following UX elements:

*   **Pagination Shell:** Integrates antd `Pagination` bound to configurable page sizes [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:118-125]().
*   **Detail Drawer:** Provides a responsive side drawer container (`Drawer`) that adapts to mobile viewports (`useIsMobile`) for inspecting record payloads [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:10-136]().
*   **Loading & Empty States:** Manages skeleton loaders and guided empty components (`emptyContent`) [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:91-115]().

Sources: [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:9-57](), [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59-139]()

---

## 3. Core List & Tree Components

### AtomsList (L2 Memory)
`AtomsList` renders consolidated memory units ("atoms"). It maps backend taxonomy enums to structured badges (e.g., Fact, Decision, Preference) [dashboard/src/pages/Agent/Memory/AtomsList.tsx:37-44]() and supports importance rating visualization along with manual deprecation flows via `confirmDeprecateAtom` [dashboard/src/pages/Agent/Memory/AtomsList.tsx:90-160]().

### MemoryTree
`MemoryTree` provides a hierarchical view grouping consolidated memory by detected entities (such as people, projects, or locations), structuring unstructured facts into navigable topological trees.

### RawEventsList (L0 Material)
`RawEventsList` renders paginated raw conversation materials captured from user chats and tool executions [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:2-8](). 
*   It supports filtering by `event_type` (`user_message`, `assistant_message`, `tool_call`) and full-text queries [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:28-89]().
*   Timestamps are localized and formatted using the server timezone hook (`useServerTimezone`, `formatServerIsoDateTime`) [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:73-174]().

### JournalList Audit Log
`JournalList` displays an audit log of pipeline executions and administrative actions [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:1-8](). It aggregates `extract_run` audit payloads to summarize metrics such as events considered, candidates generated, and memory items promoted [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-95]().

Sources: [dashboard/src/pages/Agent/Memory/AtomsList.tsx:37-160](), [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:2-174](), [dashboard/src/pages/Agent/Memory/JournalList.test.tsx:79-95]()

---

## 4. Vector Search Configuration

The `VectorSearchConfig` component and its corresponding API bindings allow administrators and power users to configure embedding search parameters, distance metrics, top-$k$ retrieval thresholds, and hybrid search weights used during semantic memory queries.

Sources: [dashboard/src/api/modules/memoryDashboard.ts:1-182]()

---

## 5. Architecture & Data Flow

### Memory Pipeline UI Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation Material"]
        B["Memory Drafts"]
        C["Consolidated Facts"]
        D["Operation History"]
    end

    subgraph "Code Entity Space (Frontend)"
        A --> E["RawEventsList.tsx"]
        B --> F["CandidatesReview.tsx"]
        C --> G["AtomsList.tsx"]
        D --> H["JournalList.tsx"]
    end

    subgraph "API Layer (memoryDashboard.ts)"
        E -- "listRawEvents" --> I["/api/agents/{aid}/memory/raw-events"]
        F -- "listCandidates" --> J["/api/agents/{aid}/memory/candidates"]
        G -- "listAtoms" --> K["/api/agents/{aid}/memory/atoms"]
        H -- "listJournal" --> L["/api/agents/{aid}/memory/journal"]
    end
```
Sources: [dashboard/src/api/modules/memoryDashboard.ts:1-182](), [dashboard/src/pages/Agent/Memory/RawEventsList.tsx:71]()

### Component Interaction Flow
```mermaid
sequenceDiagram
    participant U as "User"
    participant MP as "MemoryPage"
    participant API as "memoryDashboardApi"
    participant LV as "MemoryLayerView"

    U->>MP: "Switch to Library (Tree View)"
    MP->>API: "statsCounts(agentId)"
    API-->>MP: "{ candidates_pending: 5 }"
    MP->>MP: "Render Tab Badge (5)"
    
    U->>MP: "Click Atom in List"
    MP->>LV: "onItemClick(atom)"
    LV->>LV: "Set selected = atom"
    LV->>U: "Open Drawer (renderDrawer)"
```
Sources: [dashboard/src/pages/Agent/Memory/index.tsx:89-106](), [dashboard/src/pages/Agent/Memory/shared/MemoryLayerView.tsx:59-136]()

---

# Page: Connectors & MCP Gateway

# Connectors & MCP Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/connectors.ts](dashboard/src/api/modules/connectors.ts)
- [dashboard/src/assets/connectors/index.ts](dashboard/src/assets/connectors/index.ts)
- [dashboard/src/assets/connectors/openalex.svg](dashboard/src/assets/connectors/openalex.svg)
- [dashboard/src/assets/connectors/qcc.png](dashboard/src/assets/connectors/qcc.png)
- [dashboard/src/pages/Agent/Connectors/ConnectorCard.test.tsx](dashboard/src/pages/Agent/Connectors/ConnectorCard.test.tsx)
- [dashboard/src/pages/Agent/Connectors/ConnectorCard.tsx](dashboard/src/pages/Agent/Connectors/ConnectorCard.tsx)
- [dashboard/src/pages/Agent/Connectors/ConnectorInstanceCard.test.tsx](dashboard/src/pages/Agent/Connectors/ConnectorInstanceCard.test.tsx)
- [dashboard/src/pages/Agent/Connectors/ConnectorInstanceCard.tsx](dashboard/src/pages/Agent/Connectors/ConnectorInstanceCard.tsx)
- [dashboard/src/pages/Agent/Connectors/CustomMcpServerCard.tsx](dashboard/src/pages/Agent/Connectors/CustomMcpServerCard.tsx)
- [dashboard/src/pages/Agent/Connectors/CustomMcpTab.tsx](dashboard/src/pages/Agent/Connectors/CustomMcpTab.tsx)
- [dashboard/src/pages/Agent/Connectors/connectorDefs.tsx](dashboard/src/pages/Agent/Connectors/connectorDefs.tsx)
- [dashboard/src/pages/Agent/Connectors/customMcpUtils.ts](dashboard/src/pages/Agent/Connectors/customMcpUtils.ts)
- [dashboard/src/pages/Agent/Connectors/index.module.less](dashboard/src/pages/Agent/Connectors/index.module.less)
- [dashboard/src/pages/Agent/Connectors/index.tsx](dashboard/src/pages/Agent/Connectors/index.tsx)
- [dashboard/src/pages/Agent/Connectors/oauthCallback.test.ts](dashboard/src/pages/Agent/Connectors/oauthCallback.test.ts)
- [dashboard/src/pages/Agent/Connectors/oauthCallback.ts](dashboard/src/pages/Agent/Connectors/oauthCallback.ts)
- [docs/connectors-qcc.md](docs/connectors-qcc.md)
- [src/octop/api/routers/connectors.py](src/octop/api/routers/connectors.py)
- [src/octop/api/routers/internal_mcp.py](src/octop/api/routers/internal_mcp.py)
- [src/octop/infra/connectors/builder.py](src/octop/infra/connectors/builder.py)
- [src/octop/infra/connectors/catalog.py](src/octop/infra/connectors/catalog.py)
- [src/octop/infra/connectors/custom_mcp.py](src/octop/infra/connectors/custom_mcp.py)
- [src/octop/infra/connectors/gateway/adapters/qq_mail.py](src/octop/infra/connectors/gateway/adapters/qq_mail.py)
- [src/octop/infra/connectors/mail_servers.py](src/octop/infra/connectors/mail_servers.py)
- [src/octop/infra/connectors/oauth/discovery.py](src/octop/infra/connectors/oauth/discovery.py)
- [src/octop/infra/connectors/probe.py](src/octop/infra/connectors/probe.py)
- [src/octop/infra/connectors/qcc.py](src/octop/infra/connectors/qcc.py)
- [src/octop/infra/connectors/service.py](src/octop/infra/connectors/service.py)
- [tests/integration/test_connectors_api.py](tests/integration/test_connectors_api.py)
- [tests/unit/connectors/test_custom_mcp.py](tests/unit/connectors/test_custom_mcp.py)
- [tests/unit/connectors/test_mail_servers.py](tests/unit/connectors/test_mail_servers.py)
- [tests/unit/connectors/test_oauth_discovery.py](tests/unit/connectors/test_oauth_discovery.py)
- [tests/unit/connectors/test_qcc.py](tests/unit/connectors/test_qcc.py)
- [tests/unit/connectors/test_qcc_grant.py](tests/unit/connectors/test_qcc_grant.py)
- [tests/unit/test_connectors.py](tests/unit/test_connectors.py)

</details>



The Connector subsystem enables Octop agents to interact with third-party services and local tools using the Model Context Protocol (MCP). It manages the full lifecycle of service credentials—including OAuth2/PKCE flows, authorization codes, personal tokens, and API keys—encrypts sensitive tokens via backend secret storage, and provides routing modes (`remote`, `gateway`, `internal`) to bridge external or internal MCP servers into the agent runtime.

Sources: [src/octop/infra/connectors/catalog.py:1-100](), [src/octop/api/routers/connectors.py:1-74]()

## Connector Catalog & Lifecycle Management

Octop defines its supported third-party tools via a static connector catalog (`ConnectorCatalogEntry`) containing metadata, authentication types (`AuthKind`), and integration modes (`McpMode`) [src/octop/infra/connectors/catalog.py:10-80]().

### Authentication Strategies
The system supports multiple authentication kinds:
*   **`oauth2`**: Handles standard authorization code grants, dynamic client registration (DCR), and PKCE token exchanges [src/octop/infra/connectors/oauth.py:32-58]().
*   **`personal_token` / `api_key`**: Direct entry of long-lived secrets for services like Tencent Docs or Youdao Note [src/octop/infra/connectors/catalog.py:113-190](), [src/octop/api/routers/connectors.py:167-196]().
*   **`auth_code`**: Manual pasting of an authorization code which the backend exchanges for access tokens [src/octop/api/routers/connectors.py:125-130]().
*   **`imap_app_password` / `api_credentials` / `custom_fields`**: Specialized authentication structures for email and custom integrations [src/octop/infra/connectors/catalog.py:10-19]().

### Credential Encryption & Persistence
Connector instances are stored via `ConnectorRepo` while their sensitive credentials are encrypted using `encrypt_credentials` and decrypted using `decrypt_credentials` through the `SecretRepo` backend [src/octop/infra/connectors/service.py:108-144](), [src/octop/infra/connectors/crypto.py:1-28]().

**Connector Authentication & Creation Flow**

Title: "Connector Creation and Credential Encryption Flow"
```mermaid
sequenceDiagram
    participant UI as "ConnectorsDashboard [dashboard/src/pages/Agent/Connectors/index.tsx]"
    participant API as "ConnectorsRouter [src/octop/api/routers/connectors.py]"
    participant Service as "ConnectorService [src/octop/infra/connectors/service.py]"
    participant SecretRepo as "SecretRepo [src/octop/infra/db/repos/secrets.py]"
    participant DB as "ConnectorRepo [src/octop/infra/db/repos/connectors.py]"

    UI->>API: POST /api/connector-instances {kind, credentials}
    API->>Service: encrypt_and_store(instance_id, payload)
    Service->>SecretRepo: encrypt_credentials(payload)
    SecretRepo-->>Service: credential_blob
    Service->>DB: upsert_credentials(instance_id, credential_blob)
    DB-->>API: ConnectorRow
    API-->>UI: HTTP 201 Created
```
Sources: [src/octop/api/routers/connectors.py:80-94](), [src/octop/infra/connectors/service.py:114-144]()

## MCP Modes: Remote, Gateway, and Internal

Catalog entries specify an `mcp_mode` (`RemoteTransport` / `McpMode`) governing how the harness communicates with the service [src/octop/infra/connectors/catalog.py:22-23]():
1.  **`remote`**: The harness talks directly via raw HTTP, Streamable HTTP, or SSE to the vendor's absolute URL [src/octop/infra/connectors/catalog.py:56](). Examples include Notion, Tencent Docs, and OpenAlex [src/octop/infra/connectors/catalog.py:113-190](), [tests/integration/test_connectors_api.py:27-96]().
2.  **`gateway`**: An inprocess Python adapter where the harness configuration acts as a name-only placeholder, and Octop executes tool calls within its own process space [src/octop/infra/connectors/catalog.py:57]().
3.  **`internal`**: Octop hosts an internal HTTP MCP server at `/api/internal/mcp/{gateway_kind}/{instance_id}`. The harness loads this via a loopback HTTP/HTTPS URL protected by an `internal_token` [src/octop/infra/connectors/catalog.py:58](), [src/octop/infra/connectors/builder.py:78-94](). Complex multi-endpoint catalog integrations (such as the Q企查查 QCC connector) leverage this mode to aggregate multiple micro-resources [src/octop/infra/connectors/qcc.py:1-75]().

**Internal MCP Gateway Flow**

Title: "Internal MCP Gateway Routing Data Flow"
```mermaid
sequenceDiagram
    participant Agent as "AgentRuntime (Harness)"
    participant InternalRouter as "InternalMcpRouter [src/octop/api/routers/internal_mcp.py]"
    participant Service as "ConnectorService [src/octop/infra/connectors/service.py]"
    participant QccModule as "QccModule [src/octop/infra/connectors/qcc.py]"
    participant Vendor as "Upstream MCP Service"

    Agent->>InternalRouter: POST /api/internal/mcp/qcc/{id}?token={internal_token}
    InternalRouter->>Service: verify_internal_token(instance_id, token)
    Service-->>InternalRouter: Validated
    InternalRouter->>QccModule: handle_qcc_request(instance_id, jsonrpc_body)
    QccModule->>Vendor: streamable_http_client(resource_url, bearer_token)
    Vendor-->>QccModule: JSON-RPC Response
    QccModule-->>InternalRouter: Formatted Tool Result
    InternalRouter-->>Agent: HTTP 200 JSON-RPC
```
Sources: [src/octop/infra/connectors/builder.py:78-94](), [src/octop/infra/connectors/qcc.py:73-113](), [tests/unit/connectors/test_qcc_grant.py:102-120]()

## Custom MCP Servers & Probing

Users can define custom MCP servers separate from the curated catalog [src/octop/api/routers/connectors.py:158-180]().
*   **Custom Server Management**: Stored under settings with `CUSTOM_MCP_KIND`, supporting transport mechanisms like `streamable_http` or `http` [src/octop/api/routers/connectors.py:193-205](), [src/octop/infra/connectors/custom_mcp.py:1-40]().
*   **Probing Mechanism**: Before activation, `probe_connector` and `probe_custom_mcp_server` validate endpoints by sending initialization frames and gathering exposed tools [src/octop/infra/connectors/probe.py:1-68](). Errors are classified into authentication issues (`401`/`403`) or upstream connection/network failures [src/octop/infra/connectors/probe.py:130-155]().

Sources: [src/octop/api/routers/connectors.py:158-180](), [src/octop/infra/connectors/probe.py:1-68]()

---

# Page: Security & Tool Guard

# Security & Tool Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/octop-desktop.yml](.github/workflows/octop-desktop.yml)
- [dashboard/src/pages/Login/CaptchaField.test.tsx](dashboard/src/pages/Login/CaptchaField.test.tsx)
- [dashboard/src/pages/Login/CaptchaField.tsx](dashboard/src/pages/Login/CaptchaField.tsx)
- [dashboard/src/pages/Login/captchaAdapters.ts](dashboard/src/pages/Login/captchaAdapters.ts)
- [desktop/README.md](desktop/README.md)
- [src/octop/infra/agents/plugins/bundled/wiki-summary/main.py](src/octop/infra/agents/plugins/bundled/wiki-summary/main.py)
- [src/octop/infra/agents/security/hitl_session.py](src/octop/infra/agents/security/hitl_session.py)
- [src/octop/infra/auth/captcha/config.py](src/octop/infra/auth/captcha/config.py)
- [src/octop/infra/auth/captcha/providers.py](src/octop/infra/auth/captcha/providers.py)
- [src/octop/infra/utils/ssrf_guard.py](src/octop/infra/utils/ssrf_guard.py)
- [tests/integration/test_captcha_api.py](tests/integration/test_captcha_api.py)
- [tests/integration/test_provider_test_draft.py](tests/integration/test_provider_test_draft.py)
- [tests/unit/agents/test_hitl_session_policy.py](tests/unit/agents/test_hitl_session_policy.py)
- [tests/unit/auth/test_captcha_env.py](tests/unit/auth/test_captcha_env.py)
- [tests/unit/auth/test_captcha_providers.py](tests/unit/auth/test_captcha_providers.py)
- [tests/unit/auth/test_captcha_verify.py](tests/unit/auth/test_captcha_verify.py)
- [tests/unit/providers/test_codex_oauth.py](tests/unit/providers/test_codex_oauth.py)

</details>



Octop implements a multi-layer security architecture designed to protect host systems from unauthorized access, prevent Server-Side Request Forgery (SSRF), validate outbound URLs, scan tool calls via regex patterns, manage Human-In-The-Loop (HITL) approvals with thread-scoped session policies, and enforce captcha verification alongside login lockout controls.

---

## Filesystem Path Guards

Octop enforces strict boundaries on which host directories can be accessed by agents or the dashboard. This prevents directory traversal attacks and accidental exposure of sensitive system files.

### Path Normalization and Blocking
The system uses a normalization layer that resolves symlinks and expands user homes before applying blocklists. On POSIX systems, critical directories such as `/proc`, `/sys`, `/etc`, and `/root` are explicitly denied [src/octop/infra/utils/host_dirs.py:16-16](). On macOS, the system additionally strips the `/private` prefix to ensure policy matches logical system locations [src/octop/infra/utils/host_dirs.py:30-32]().

### Media and Download Guards
For media previews and workspace downloads, Octop distinguishes between workspace-relative paths and host-absolute paths.
- **Blocked Prefixes:** Specific system-level paths are blocked for downloads, including `/home/`, `/var/`, and Windows-specific paths like `c:/windows/temp/` [src/octop/infra/gateway/media/backend_files.py:43-58]().
- **Temporary Path Allowance:** Files located within the OS-defined temporary directory are allowed if they are regular files, enabling agents to serve transient artifacts [src/octop/infra/gateway/media/backend_files.py:97-134]().

**Path Security Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User/Agent Request Path"]
    end

    subgraph "Code Entity Space"
    B["normalize_host_path()"]
    C["assert_safe_host_path()"]
    D{"is_blocked_host_download_path()"}
    E["BackendWorkspace"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Allowed" --> E
    D -- "Blocked" --> F["ValueError / OctopError"]

    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [src/octop/infra/utils/host_dirs.py:19-48](), [src/octop/infra/gateway/media/backend_files.py:71-94]()

---

## SSRF Guard (CWE-918 Mitigation)

Outbound HTTPS requests are subjected to strict SSRF validation to prevent server-side access to local network resources, loopback addresses, and cloud metadata services.

### Key Functions and Classes
- `validate_https_url(url)`: Ensures the URL scheme is strictly HTTPS, rejects literal private/loopback/reserved IP addresses, and checks hostname blocklists [src/octop/infra/utils/ssrf_guard.py:102-108]().
- `validate_https_url_resolved(url)`: Performs DNS resolution via `asyncio.get_running_loop().getaddrinfo()` and validates all resolved IP addresses against private/reserved blocks [src/octop/infra/utils/ssrf_guard.py:111-140]().
- `PinnedIPTransport`: An `httpx.AsyncHTTPTransport` subclass that pins requests to the pre-validated IP address while preserving HTTP/TLS Server Name Indication (SNI), closing Time-Of-Check to Time-Of-Use (TOCTOU) DNS-rebinding windows [src/octop/infra/utils/ssrf_guard.py:143-194]().
- `safe_request()`: Orchestrates validation, resolution, IP pinning, and execution of outbound HTTPS calls [src/octop/infra/utils/ssrf_guard.py:196-207]().

Sources: [src/octop/infra/utils/ssrf_guard.py:1-207]()

---

## Tool Guard Regex Scanner

The Tool Guard acts as a regex-based interceptor for tool calls. It scans the arguments of tools (like shell execution or file writing) against a set of security policies.

### Severity Levels and Actions
Security policies in Octop categorize tool calls into three primary severity levels, determining the automated response:

| Level | Description | Action |
| :--- | :--- | :--- |
| **Block** | High-risk commands (e.g., `rm -rf /`). | The execution is immediately aborted; the agent receives an error. |
| **Approve** | Sensitive but necessary commands (e.g., `apt install`). | Execution pauses; requires manual HITL approval via the UI. |
| **Warn** | Suspicious patterns. | Execution proceeds, but a warning is logged to the audit trail. |

### Configuration
Policies are defined in security configurations and can be hot-reloaded. The scanner checks for credential exfiltration, destructive filesystem operations, and unauthorized network calls.

Sources: [dashboard/src/locales/en.json:149-149](), [AGENTS.md:110-110]()

---

## HITL Approval Workflow & Thread Session Policy

Human-In-The-Loop (HITL) manages high-risk tool calls. Octop supports thread-scoped sticky approval bypass policies (`HitlSessionPolicy`) allowing users to bypass repetitive approvals within a single conversation thread without weakening global security [src/octop/infra/agents/security/hitl_session.py:1-62]().

### Session Policy Modes
- `"ask"`: Default behavior requiring approval every time.
- `"allow_all"`: Bypasses approval for all non-interactive tools in the thread. Note that `ask_user_question` is *never* bypassed [src/octop/infra/agents/security/hitl_session.py:54-61]().
- `"allow_tools"`: Bypasses approval for a specific list of approved tool names [src/octop/infra/agents/security/hitl_session.py:59-60]().

### Key Classes and Functions
- `HitlSessionPolicy`: Immutable dataclass holding `mode` and allowed `tools` tuple [src/octop/infra/agents/security/hitl_session.py:47-92]().
- `HitlSessionPolicyStore`: Caches thread-scoped bypass policies in memory and persists them to `threads.hitl_policy` [src/octop/infra/agents/security/hitl_session.py:186-203]().
- `hitl_thread_scope(thread_id)`: Context manager binding the active conversation thread to context variables for interrupt predicates [src/octop/infra/agents/security/hitl_session.py:170-179]().

**HITL & Thread Session Policy Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User Confirms Tool Bypass for Thread"]
    end

    subgraph "Code Entity Space"
    B["HitlSessionPolicyStore.set()"]
    C["threads.hitl_policy (DB)"]
    D["apply_session_bypass()"]
    E["hitl_thread_scope()"]
    F["HarnessAgent Intercept"]
    end

    A --> B
    B --> C
    B --> D
    E --> D
    D --> F
    F -- "Allowed" --> G["Execute Tool Without Prompt"]
    F -- "Restricted" --> H["Pause & Trigger HITL Interrupt"]

    style B stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [src/octop/infra/agents/security/hitl_session.py:1-203](), [tests/unit/agents/test_hitl_session_policy.py:1-183]()

---

## Captcha & Login Lockout

Octop provides robust protection against brute-force login attacks and credential stuffing through configurable captcha providers and failed login lockout tracking.

### Captcha Subsystem (`CaptchaEnv`)
- Supports multiple captcha providers (Cloudflare Turnstile, hCaptcha, Google reCAPTCHA v2/v3, Tencent Captcha, Geetest v4, and built-in slider captcha) [dashboard/src/pages/Login/captchaAdapters.ts:16-70]().
- `snapshot_env()`: Captures boot-time environment variables (`OCTOP_CAPTCHA_PROVIDER`, `OCTOP_CAPTCHA_SITE_KEY`, `OCTOP_CAPTCHA_SECRET`, etc.) [src/octop/infra/auth/captcha/config.py:30-52]().
- `validate_boot()`: Ensures necessary API keys and secret pairs are present when strong captcha modes are mandated [src/octop/infra/auth/captcha/config.py:66-85]().

### Login Lockout & Verification Contracts
- Failed login attempts increment user failure counters (`login_failed_count`).
- When strong captcha is enforced, missing or invalid captcha tokens yield a `CAPTCHA_REQUIRED` (400) or `CAPTCHA_FAILED` error response without incrementing the password failure lockout counter [tests/integration/test_captcha_api.py:106-150]().

Sources: [src/octop/infra/auth/captcha/config.py:1-85](), [tests/integration/test_captcha_api.py:1-200]()

---

## Security Policy Configuration

Security settings are managed at both the global and agent levels through the dashboard `/admin/security` interface [dashboard/src/pages/Settings/Security/index.tsx:147-151]().

### Key Components
- **Provider Security:** Restricts which LLM providers can be used by specific agents to prevent data leakage.
- **Audit Logs:** Every tool call and security decision is recorded in the `audit_log` table for forensic auditing [dashboard/src/locales/en.json:146-146]().
- **Workspace Isolation:** Agents are restricted to their designated `RootDir`, validated via `probe_host_root_dir` during setup [src/octop/infra/utils/host_dirs.py:81-108]().

Sources: [dashboard/src/pages/Settings/Security/index.tsx:128-151](), [dashboard/src/utils/permissions.ts:72-79]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/plugins.ts](dashboard/src/api/modules/plugins.ts)
- [dashboard/src/pages/Admin/Plugins/InstalledPluginsPanel.tsx](dashboard/src/pages/Admin/Plugins/InstalledPluginsPanel.tsx)
- [dashboard/src/plugins/toolRenderers/index.ts](dashboard/src/plugins/toolRenderers/index.ts)
- [dashboard/src/plugins/toolRenderers/parseToolOutput.test.ts](dashboard/src/plugins/toolRenderers/parseToolOutput.test.ts)
- [dashboard/src/plugins/toolRenderers/parseToolOutput.ts](dashboard/src/plugins/toolRenderers/parseToolOutput.ts)
- [dashboard/src/utils/messageParser.ts](dashboard/src/utils/messageParser.ts)
- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [src/octop/api/routers/plugins.py](src/octop/api/routers/plugins.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/infra/agents/plugins/manager.py](src/octop/infra/agents/plugins/manager.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [tests/integration/test_plugin_upload.py](tests/integration/test_plugin_upload.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [tests/unit/test_plugin_manager.py](tests/unit/test_plugin_manager.py)

</details>



The Octop Plugin System provides a modular extension architecture allowing dynamic integration of new capabilities into agents and the core platform. Plugins encapsulate tools, skills, and execution hooks, driven by a `plugin.yaml` manifest and managed centrally through the `PluginManager` and `PluginRegistry`. This page details the plugin architecture, manifest format, lifecycle management, seeding mechanisms, API endpoints, agent configuration, and dashboard tool rendering infrastructure.

## Plugin Architecture

Octop plugins extend platform capabilities via three primary functional kinds:
*   **Tools**: Executable external or internal functions exposed to agents (e.g., API clients, database wrappers, or utility utilities).
*   **Skills**: Higher-level composite capability packages that group prompts, instructions, and logic.
*   **Hooks**: Lifecycle interception hooks that inject custom logic into agent execution or message handling pipelines.

Plugins reside as standalone subdirectories inside the global plugins directory (`~/.octop/plugins/`).

Sources:
- [src/octop/infra/agents/plugins/manager.py:1-2]()
- [src/octop/infra/agents/plugins/manager.py:119-147]()

### `plugin.yaml` Manifest Format

Every plugin directory must contain a `plugin.yaml` manifest file defining metadata, versioning, kind, and exposed tools. This file is parsed by `_read_plugin_yaml()` during discovery.

```yaml
id: echo-tool
name: Echo Tool
version: 0.1.0
kind: tool
description: A simple tool that echoes back its input.
tools:
  - name: echo
    description: Echoes the input string.
    config_fields:
      - name: prefix
        label: Prefix
        type: string
        placeholder: Optional prefix for the echoed message
```

Sources:
- [src/octop/infra/agents/plugins/manager.py:130-134]()
- [dashboard/src/api/modules/plugins.ts:3-34]()

## PluginManager Lifecycle & Bundled Seeding

The `PluginManager` controls plugin discovery, validation, global enablement state, and loading into the harness registry. Bundled plugins are automatically seeded into `~/.octop/plugins/` upon initial server boot or initialization.

### Lifecycle Execution Flow

```mermaid
graph TD
    subgraph "Initialization Space"
        A["OctopServer.start"] --> B["PluginManager.load_installed()"];
        B --> C["_read_global_plugins(config_path)"];
    end

    subgraph "Discovery & Loading"
        C --> D["discover_plugin_dirs()"];
        D --> E["_load_plugin_dir(plugin_dir)"];
        E --> F["PluginRegistry.register()"];
    end

    subgraph "Agent Integration"
        F --> G["AgentManager._build_harness_config()"];
        G --> H["HarnessAgentConfig assembly"];
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: PluginManager bootstrap and loading lifecycle.*

Sources:
- [src/octop/infra/agents/plugins/manager.py:62-110]()
- [src/octop/infra/agents/plugins/manager.py:20-25]()

### Bundled Plugin Seeding

On startup, default or built-in plugins located within the application source tree are seeded to `~/.octop/plugins/` if not already present, ensuring a baseline set of features is available without manual installation.

Sources:
- [docs/configuration.md:123-127]()
- [src/octop/infra/agents/plugins/seed.py]()

## Plugin Installation & API Endpoints

Plugins can be installed via the CLI (`octop plugin install`) or through the administrative web dashboard.

The backend exposes administrative and management REST routes under `/plugins`:
*   `GET /plugins`: Lists installed plugins and their load status (`list_plugins`).
*   `POST /plugins/install`: Installs a plugin from an HTTP(S) URL (`install_plugin`).
*   `POST /plugins/upload`: Uploads and extracts a plugin ZIP archive (`upload_plugin`).
*   `DELETE /plugins/{plugin_id}`: Uninstalls an existing plugin (`uninstall_plugin`).
*   `POST /plugins/reload`: Re-reads `~/.octop/plugins/` into the process registry (`reload_plugins`).

Sources:
- [src/octop/api/routers/plugins.py:99-209]()
- [tests/integration/test_plugin_upload.py:26-36]()

## Agent Integration & Per-Agent Tool Configuration

Agents selectively enable and configure plugin tools via their workspace `config_json`. The `AgentManager` merges global plugin states with agent-specific settings during harness assembly.

```mermaid
graph TD
    subgraph "API Space"
        A["Client /api/plugins/agents/{agent_id}/tools"] --> B["patchAgentTools()"];
    end

    subgraph "Storage & Registry"
        B --> C["Agent Database Record (config_json)"];
        C --> D["AgentManager._build_harness_config()"];
        D --> E["PluginRegistry tool lookup"];
    end

    subgraph "Runtime Execution"
        E --> F["HarnessAgent Tool Execution"];
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Agent tool configuration and runtime binding.*

Sources:
- [src/octop/api/routers/plugins.py:155-177]()
- [dashboard/src/api/modules/plugins.ts:36-57]()
- [tests/unit/agents/test_agent_manager.py:185-210]()

## Dashboard Tool Renderers & UI Integration

The frontend dashboard (`InstalledPluginsPanel`) manages installed plugins, viewing metadata, toggling global/per-agent enablement, and synchronizing dynamic UI extensions.

*   `syncPluginUis()`: Invokes `ensureBuiltinToolRenderers()` and `reloadPluginToolUis()` to inject custom tool renderers into the chat interface.
*   `updateToolPluginIndex()`: Updates the active plugin index mapping tool names to registered UI components.
*   `pluginsApi`: Client module handling requests to `/api/plugins`, `/api/plugins/upload`, and agent-level tool configuration endpoints.

Sources:
- [dashboard/src/pages/Admin/Plugins/InstalledPluginsPanel.tsx:56-60]()
- [dashboard/src/api/modules/plugins.ts:90-178]()
- [dashboard/src/plugins/toolRenderers/index.ts:1-38]()

---

# Page: Model Providers & Media Generation

# Model Providers & Media Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/knowledgeBases.test.ts](dashboard/src/api/modules/knowledgeBases.test.ts)
- [dashboard/src/api/modules/mediaGeneration.ts](dashboard/src/api/modules/mediaGeneration.ts)
- [dashboard/src/assets/providers/index.ts](dashboard/src/assets/providers/index.ts)
- [dashboard/src/assets/providers/opencode.svg](dashboard/src/assets/providers/opencode.svg)
- [dashboard/src/pages/Settings/MediaGeneration/index.module.less](dashboard/src/pages/Settings/MediaGeneration/index.module.less)
- [dashboard/src/pages/Settings/MediaGeneration/index.tsx](dashboard/src/pages/Settings/MediaGeneration/index.tsx)
- [dashboard/src/pages/Settings/Models/components/modals/PresetProviderModal.tsx](dashboard/src/pages/Settings/Models/components/modals/PresetProviderModal.tsx)
- [dashboard/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx](dashboard/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx)
- [dashboard/src/pages/Settings/Models/presetUtils.ts](dashboard/src/pages/Settings/Models/presetUtils.ts)
- [dashboard/src/pages/Settings/Models/providerApi.ts](dashboard/src/pages/Settings/Models/providerApi.ts)
- [mise.toml](mise.toml)
- [src/octop/api/routers/media_generation.py](src/octop/api/routers/media_generation.py)
- [src/octop/api/routers/providers.py](src/octop/api/routers/providers.py)
- [src/octop/infra/agents/providers/model_flags.py](src/octop/infra/agents/providers/model_flags.py)
- [src/octop/infra/agents/providers/onnx_download.py](src/octop/infra/agents/providers/onnx_download.py)
- [src/octop/infra/agents/providers/opencode_session.py](src/octop/infra/agents/providers/opencode_session.py)
- [src/octop/infra/agents/providers/presets.py](src/octop/infra/agents/providers/presets.py)
- [src/octop/infra/agents/providers/probe.py](src/octop/infra/agents/providers/probe.py)
- [src/octop/infra/agents/providers/reasoning.py](src/octop/infra/agents/providers/reasoning.py)
- [src/octop/infra/agents/providers/store.py](src/octop/infra/agents/providers/store.py)
- [src/octop/infra/knowledge/embed.py](src/octop/infra/knowledge/embed.py)
- [src/octop/infra/knowledge/jobs.py](src/octop/infra/knowledge/jobs.py)
- [src/octop/infra/utils/paths.py](src/octop/infra/utils/paths.py)
- [tests/integration/test_media_generation_api.py](tests/integration/test_media_generation_api.py)
- [tests/integration/test_provider_fetch_models.py](tests/integration/test_provider_fetch_models.py)
- [tests/unit/agents/test_media_generation_settings.py](tests/unit/agents/test_media_generation_settings.py)
- [tests/unit/agents/test_model_flags.py](tests/unit/agents/test_model_flags.py)
- [tests/unit/agents/test_onnx_download.py](tests/unit/agents/test_onnx_download.py)
- [tests/unit/agents/test_provider_reasoning.py](tests/unit/agents/test_provider_reasoning.py)
- [tests/unit/i18n/test_errors.py](tests/unit/i18n/test_errors.py)
- [tests/unit/knowledge/test_jobs.py](tests/unit/knowledge/test_jobs.py)
- [tests/unit/providers/test_opencode_session.py](tests/unit/providers/test_opencode_session.py)
- [tests/unit/test_paths.py](tests/unit/test_paths.py)
- [tests/unit/test_provider_preset_expansion.py](tests/unit/test_provider_preset_expansion.py)

</details>



## Purpose & Scope

Section 3.7 covers the model provider subsystem within Octop. This subsystem manages cloud and local LLM integrations, built-in provider presets, dynamic model discovery and connectivity probing, reasoning adapters, model eligibility flags, OpenCode and Codex OAuth sessions, local ONNX embedding downloads with multi-source racing, and media generation settings.

---

## 1. Provider Store & Database Architecture

The provider subsystem bridges persisted database records in `ProviderRepo` with the runtime configuration expected by `octop-harness` (`ProviderConfig` and `ModelConfig`) [src/octop/infra/agents/providers/store.py:1-10](). 

`ProviderStore` evaluates persisted provider rows, filtering out disabled records or those missing credentials or usable models via `iter_usable_rows()` [src/octop/infra/agents/providers/store.py:105-126](). When model configurations change or providers are deleted, `clear_stale_pins_for_provider()` sweeps agent configurations and global active-model settings to remove references to defunct model references [src/octop/infra/agents/providers/store.py:73-99]().

```mermaid
graph TD
    A["ProviderRepo"] -->|DB Rows| B["ProviderStore.iter_usable_rows()"]
    B -->|Filter Enabled & Credentialed| C["ProviderStore.build_harness_configs()"]
    C -->|Map to octop_harness| D["ProviderConfig"]
    D --> E["AgentRuntime / HarnessAgentConfig"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
*Sources: [src/octop/infra/agents/providers/store.py:102-164]()*

---

## 2. Presets & Built-In Providers

Octop ships with an extensive catalog of built-in provider presets defined in `octop-harness` and loaded via `load_provider_presets()` [src/octop/api/routers/providers.py:141-146](). Presets define default endpoints, authentication methods, protocols (`openai`, `anthropic`), and bundled model lists with predefined capabilities like reasoning adapters [tests/unit/test_provider_preset_expansion.py:8-17]().

Key preset groups include:
- **Commercial Cloud APIs**: OpenAI, Anthropic, DeepSeek, Moonshot/Kimi, Zhipu, MiniMax [tests/unit/test_provider_preset_expansion.py:11-16]().
- **Tencent Token Plans**: Enterprise and hybrid token planning endpoints (`tencent-token-plan`, `tencent-hy-token-plan`, `tencent-coding-plan`) [tests/unit/test_provider_preset_expansion.py:24-64]().
- **OpenCode Runtimes**: `opencode-zen-openai`, `opencode-zen-anthropic`, `opencode-go-openai`, `opencode-go-anthropic` [tests/unit/test_provider_preset_expansion.py:84-106]().

```mermaid
graph TD
    A["PresetProviderModal.tsx"] -->|GET /presets| B["routers/providers.py:list_provider_presets()"]
    B -->|Call| C["presets.py:load_provider_presets()"]
    C -->|Extract| D["ProviderPreset Catalog"]
    D -->|Instantiate| E["ProviderRow Creation"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
*Sources: [src/octop/api/routers/providers.py:141-146](), [src/octop/infra/agents/providers/presets.py](), [dashboard/src/pages/Settings/Models/components/modals/PresetProviderModal.tsx:38-96]()*

---

## 3. Model Probing, Fetching, and Testing

Administrators can probe connectivity, test draft credentials, and dynamically fetch available models from OpenAI-compatible endpoints [src/octop/api/routers/providers.py:79-113]().

- **Model Fetching**: `fetch_openai_compatible_models` queries remote endpoints to discover available model IDs and metadata [src/octop/api/routers/providers.py:94-100]().
- **Draft Testing**: `testProviderDraft` (`/admin/providers/test-draft`) constructs a temporary probe row and executes a live request test against the target API [src/octop/api/routers/providers.py:79-92](), [dashboard/src/pages/Settings/Models/providerApi.ts:19-34]().
- **Embedding Probes**: `_probe_embedding_endpoint` validates embedding providers by dispatching a ping payload to `/embeddings` [src/octop/infra/agents/providers/probe.py:161-190]().

*Sources: [src/octop/api/routers/providers.py:79-113](), [src/octop/infra/agents/providers/probe.py:161-190](), [dashboard/src/pages/Settings/Models/providerApi.ts:1-68]()*

---

## 4. Model Flags & Reasoning Capabilities

Model entries in `models_json` carry flags that dictate whether a model is eligible for chat, restricted to embeddings, or supports vision modalities [src/octop/infra/agents/providers/model_flags.py:1-167]().

| Function Name | File Location | Purpose |
| :--- | :--- | :--- |
| `is_chat_eligible_model` | `model_flags.py:156-168` | Returns true if enabled and non-embedding. |
| `is_embedding_model` | `model_flags.py:111-132` | Identifies embedding-only models via explicit flags or ONNX heuristics. |
| `is_vision_model` | `model_flags.py:134-153` | Checks explicit input modalities or ID substring hints (`-vl`, `vision`, `gpt-4o`). |
| `is_local_runtime_provider` | `model_flags.py:95-108` | Protects onboard local runtimes (ONNX/Ollama) from deletion. |
| `reasoning_capability` | `reasoning.py` | Detects thinking/effort adapters (`thinking`, `openai_reasoning_effort`, `status_only`). |

*Sources: [src/octop/infra/agents/providers/model_flags.py:1-167](), [src/octop/infra/agents/providers/reasoning.py]()*

---

## 5. OpenCode & Codex OAuth Sessions

Octop supports specialized authentication flows for OpenCode and OpenAI Codex integrations:
- **OpenCode Session Headers**: `ensure_opencode_session_header` injects required gateway session identification headers into outgoing provider requests [src/octop/infra/agents/providers/opencode_session.py](), [src/octop/infra/agents/providers/probe.py:15-16]().
- **Codex OAuth Device Flow**: `codex_oauth.py` implements device code generation (`request_device_code`), token polling (`poll_device_token`), and secure credential storage via `codex_apply.py` [src/octop/api/routers/providers.py:20-27]().

*Sources: [src/octop/api/routers/providers.py:15-27](), [src/octop/infra/agents/providers/opencode_session.py](), [src/octop/infra/agents/providers/codex_oauth.py]()*

---

## 6. ONNX Local Models & Multi-Source Racing

Local ONNX embedding models (such as `BAAI/bge-small-zh-v1.5`) are managed locally without external cloud API dependencies [tests/unit/agents/test_model_flags.py:21-39](). 

The download engine (`onnx_download.py`) races three download sources concurrently to maximize throughput and bypass regional blocks [src/octop/infra/agents/providers/onnx_download.py:1-10]():
1. **Cloud Object Storage (COS)**: Public Tencent COS bucket (`octop-1258344699.cos.ap-guangzhou.myqcloud.com`) [src/octop/infra/agents/providers/onnx_download.py:28-29]().
2. **Official Hugging Face**: `https://huggingface.co` [src/octop/infra/agents/providers/onnx_download.py:25]().
3. **HF Mirror**: `https://hf-mirror.com` [src/octop/infra/agents/providers/onnx_download.py:26]().

`race_download_sources` pings all candidate endpoints in parallel and locks onto the first successful Time-To-First-Byte (TTFB) response while cancelling slower or blocked connections [src/octop/infra/agents/providers/onnx_download.py:132-191]().

```mermaid
graph TD
    A["ProviderConfigModal.tsx"] -->|Trigger Download| B["onnxModelApi / onnx_download.py"]
    B -->|Build Candidates| C["build_download_candidates()"]
    C -->|COS bucket| D["probe_source (COS)"]
    C -->|Official HF| E["probe_source (HuggingFace)"]
    C -->|HF Mirror| F["probe_source (HF Mirror)"]
    D & E & F -->|Parallel Race| G["race_download_sources()"]
    G -->|Winner Selected| H["_download_hf_snapshot() / COS Fetch"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    G
    H
    end
```
*Sources: [src/octop/infra/agents/providers/onnx_download.py:103-191](), [dashboard/src/pages/Settings/Models/components/modals/ProviderConfigModal.tsx:31-36]*

---

## 7. Media Generation Settings

Media generation parameters (image, audio, and video synthesis settings) are managed through dedicated backend routers and frontend panels [src/octop/api/routers/media_generation.py](), [dashboard/src/pages/Settings/MediaGeneration/index.tsx]().
- **Backend API**: `media_generation.py` exposes configuration persistence and dispatch endpoints for media generation workflows.
- **Frontend Dashboard**: The `MediaGeneration` settings page (`dashboard/src/pages/Settings/MediaGeneration/index.tsx`) provides UI controls for selecting default media providers, resolution profiles, and storage backends.
- **API Module**: `dashboard/src/api/modules/mediaGeneration.ts` encapsulates network calls for updating media generation preferences.

*Sources: [src/octop/api/routers/media_generation.py](), [dashboard/src/pages/Settings/MediaGeneration/index.tsx](), [dashboard/src/api/modules/mediaGeneration.ts]()*

---

# Page: Knowledge Bases & RAG

# Knowledge Bases & RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/knowledgeBases.ts](dashboard/src/api/modules/knowledgeBases.ts)
- [dashboard/src/components/DocumentPreviewCore.module.less](dashboard/src/components/DocumentPreviewCore.module.less)
- [dashboard/src/components/PdfDocumentPreview.module.less](dashboard/src/components/PdfDocumentPreview.module.less)
- [dashboard/src/components/PdfDocumentPreview.tsx](dashboard/src/components/PdfDocumentPreview.tsx)
- [dashboard/src/components/PdfDocumentPreview.windowed.test.tsx](dashboard/src/components/PdfDocumentPreview.windowed.test.tsx)
- [dashboard/src/components/StreamSetupGuide/StreamSetupGuide.module.less](dashboard/src/components/StreamSetupGuide/StreamSetupGuide.module.less)
- [dashboard/src/components/StreamSetupGuide/StreamSetupGuide.tsx](dashboard/src/components/StreamSetupGuide/StreamSetupGuide.tsx)
- [dashboard/src/layouts/Sidebar.module.less](dashboard/src/layouts/Sidebar.module.less)
- [dashboard/src/pages/Chat/components/AskQuestionCard.module.less](dashboard/src/pages/Chat/components/AskQuestionCard.module.less)
- [dashboard/src/pages/Chat/components/AskQuestionCard.test.tsx](dashboard/src/pages/Chat/components/AskQuestionCard.test.tsx)
- [dashboard/src/pages/Chat/components/AskQuestionCard.tsx](dashboard/src/pages/Chat/components/AskQuestionCard.tsx)
- [dashboard/src/pages/Chat/components/KnowledgeCitationPanelContent.module.less](dashboard/src/pages/Chat/components/KnowledgeCitationPanelContent.module.less)
- [dashboard/src/pages/Chat/components/KnowledgeCitationPanelContent.tsx](dashboard/src/pages/Chat/components/KnowledgeCitationPanelContent.tsx)
- [dashboard/src/pages/Chat/components/KnowledgeCitationsStrip.tsx](dashboard/src/pages/Chat/components/KnowledgeCitationsStrip.tsx)
- [dashboard/src/pages/Control/RemoteBrowser/index.module.less](dashboard/src/pages/Control/RemoteBrowser/index.module.less)
- [dashboard/src/pages/Control/RemoteBrowser/index.tsx](dashboard/src/pages/Control/RemoteBrowser/index.tsx)
- [dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.module.less](dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.module.less)
- [dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.tsx](dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.tsx)
- [dashboard/src/pages/KnowledgeBases/TextDocumentEditorModal.test.tsx](dashboard/src/pages/KnowledgeBases/TextDocumentEditorModal.test.tsx)
- [dashboard/src/pages/KnowledgeBases/TextDocumentEditorModal.tsx](dashboard/src/pages/KnowledgeBases/TextDocumentEditorModal.tsx)
- [dashboard/src/pages/KnowledgeBases/index.module.less](dashboard/src/pages/KnowledgeBases/index.module.less)
- [dashboard/src/pages/KnowledgeBases/index.tsx](dashboard/src/pages/KnowledgeBases/index.tsx)
- [dashboard/src/pages/SkillPackages/index.module.less](dashboard/src/pages/SkillPackages/index.module.less)
- [dashboard/src/pages/SkillPackages/index.tsx](dashboard/src/pages/SkillPackages/index.tsx)
- [src/octop/api/routers/knowledge_bases.py](src/octop/api/routers/knowledge_bases.py)
- [src/octop/infra/db/repos/knowledge.py](src/octop/infra/db/repos/knowledge.py)
- [src/octop/infra/knowledge/ocr.py](src/octop/infra/knowledge/ocr.py)
- [src/octop/infra/knowledge/parse.py](src/octop/infra/knowledge/parse.py)
- [src/octop/infra/knowledge/service.py](src/octop/infra/knowledge/service.py)
- [tests/unit/api/test_knowledge_bases.py](tests/unit/api/test_knowledge_bases.py)
- [tests/unit/knowledge/test_ocr.py](tests/unit/knowledge/test_ocr.py)
- [tests/unit/knowledge/test_parse.py](tests/unit/knowledge/test_parse.py)
- [tests/unit/knowledge/test_service_acl.py](tests/unit/knowledge/test_service_acl.py)

</details>



## Purpose and Scope

The Knowledge Bases & RAG subsystem provides private and shareable document repositories, multi-format parsing, optical character recognition (OCR), local/remote embedding generation, asynchronous indexing queues, chat citation integration, and the administrative KnowledgeBases dashboard (`dashboard/src/pages/KnowledgeBases/index.tsx`). 

This subsystem bridges raw enterprise files (PDFs, Word documents, spreadsheets, Markdown notes, scanned images) into vector-searchable context for agent execution and interactive chat.

---

## Knowledge Base Service & Access Control (ACL)

The backend knowledge architecture centers around `KnowledgeService`, which mediates between HTTP API routes and database repositories, enforcing ownership limits and access visibility rules.

### Key Classes and Repositories

- **`KnowledgeService`**: Defined in `src/octop/infra/service.py` (and implemented in `src/octop/infra/knowledge/service.py`), it manages knowledge base lifecycle operations, including base creation, folder hierarchies, document uploading, and document deletion.
- **`KnowledgeRepo`**: Defined in `src/octop/infra/db/repos/knowledge.py`, this data repository handles low-level SQL transactions for `knowledge_bases` and `knowledge_documents` tables.
- **`KnowledgeBaseRow` & `KnowledgeDocumentRow`**: Immutable dataclasses representing database records for bases and individual files/folders [src/octop/infra/db/repos/knowledge.py:21-96]().

### Access Control Model

Visibility is determined by base ownership or instance-wide sharing flags:
- **Private Bases**: Accessible only by the owner (`owner_user_id`) or system administrators (`is_admin`).
- **Shared Bases (`shared=True`)**: Readable by any authenticated user on the instance, while write operations (uploading, deleting) remain restricted to the owner or admins [src/octop/infra/knowledge/service.py:129-168]().
- **Resource Limits**: Enforces hard upper bounds such as `MAX_BASES_PER_OWNER` (20 bases per user) and `MAX_DOCS_PER_KB` (default 100 documents per base, extensible up to `MAX_KB_MAX_DOCUMENTS = 10,000`) [src/octop/infra/knowledge/service.py:29-33]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["UserUploadsDocument"] --> B["ShareableKnowledgeBase"]
  end
  subgraph "Code Entity Space"
    C["src/octop/api/routers/knowledge_bases.py:upload_document"] --> D["src/octop/infra/knowledge/service.py:KnowledgeService"]
    D --> E["src/octop/infra/db/repos/knowledge.py:KnowledgeRepo"]
    E --> F["DatabasePool"]
  end
  A --> C
  B --> D
  D --> E
```

*Sources: [src/octop/api/routers/knowledge_bases.py:1-141](), [src/octop/infra/knowledge/service.py:78-164](), [src/octop/infra/db/repos/knowledge.py:21-197]()*

---

## Document Ingestion, Parsing & OCR

When a document is ingested, Octop extracts searchable text across various file formats via `parse_document()` [src/octop/infra/knowledge/parse.py:32-72]().

### Supported Formats & Parsing Strategies

- **Plain Text & Markdown**: Decodes files using UTF-8 (with fallback to GB18030/GBK to prevent mojibake on Chinese Windows documents) [src/octop/infra/knowledge/parse.py:77-92]().
- **Microsoft Word (`.docx`)**: Traverses the document body, expanding tables, content controls (`w:sdt`), revision wrappers (`w:ins`), text boxes, and embedded HTML/Word `w:altChunk` parts [src/octop/infra/knowledge/parse.py:103-154]().
- **Spreadsheets & Presentations**: Parses `.csv`, `.tsv`, `.xlsx`, `.xlsm`, `.xls`, and `.pptx` slides/shapes into structured text strings [src/octop/infra/knowledge/parse.py:45-70]().
- **PDFs**: Extracts embedded text via `pypdf`. If the extracted text is empty and OCR is configured, it falls back to OCR extraction [src/octop/infra/knowledge/parse.py:49-55]().
- **Images (`.png`, `.jpg`, `.jpeg`, `.webp`)**: Processed entirely through OCR extractors [src/octop/infra/knowledge/parse.py:35-38]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["RawDocumentFile"] --> B["ExtractedSearchableText"]
  end
  subgraph "Code Entity Space"
    C["src/octop/infra/knowledge/parse.py:parse_document"] --> D["src/octop/infra/knowledge/parse.py:_read_text"]
    C --> E["src/octop/infra/knowledge/parse.py:_parse_docx"]
    C --> F["src/octop/infra/knowledge/ocr.py:OcrExtractor"]
  end
  A --> C
  C --> D
  C --> E
  C --> F
  D --> B
  E --> B
  F --> B
```

*Sources: [src/octop/infra/knowledge/parse.py:32-72](), [src/octop/infra/knowledge/ocr.py:1-51]() *

---

## Embeddings & Asynchronous Indexing Jobs

Once text is extracted, documents undergo vector embedding and indexing.

- **Embedding Backends**: Supports local ONNX models (via `onnx_service.py`) or remote providers configured via instance settings (`knowledge_embedding_model`) [src/octop/api/routers/knowledge_bases.py:68-83]().
- **Async Indexing Jobs**: `enqueue_index_document()` and `reindex_all_documents()` manage background worker queues to chunk documents, compute vector embeddings, and store indices without blocking HTTP request threads [src/octop/infra/knowledge/jobs.py:1-45]().

*Sources: [src/octop/api/routers/knowledge_bases.py:68-83](), [src/octop/infra/knowledge/jobs.py:1-45]() *

---

## Chat Citations & UI Dashboard

### Dashboard Interface
The KnowledgeBases dashboard (`dashboard/src/pages/KnowledgeBases/index.tsx`) provides:
- A resizable sidebar listing visible knowledge bases and owners [dashboard/src/pages/KnowledgeBases/index.tsx:189-197]().
- Document tree and card views (`docsViewMode`) with format-specific icons (`DocumentFormatIcon`) [dashboard/src/pages/KnowledgeBases/index.tsx:139-216]().
- Inline document previews and text editor modals (`TextDocumentEditorModal`) [dashboard/src/pages/KnowledgeBases/index.tsx:120-122]().

### Chat Citations
During agent generation, retrieved knowledge chunks are attached to chat responses. The frontend renders these via `KnowledgeCitationsStrip` and `KnowledgeCitationPanelContent`, allowing users to inspect source snippets and jump directly to cited documents.

*Sources: [dashboard/src/pages/KnowledgeBases/index.tsx:1-231]() *

---

# Page: API Layer

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/index.html](dashboard/index.html)
- [dashboard/src/App.tsx](dashboard/src/App.tsx)
- [dashboard/src/api/modules/backup.ts](dashboard/src/api/modules/backup.ts)
- [dashboard/src/browserCompatibility.test.ts](dashboard/src/browserCompatibility.test.ts)
- [dashboard/src/components/ErrorBoundary/index.test.tsx](dashboard/src/components/ErrorBoundary/index.test.tsx)
- [dashboard/src/components/ErrorBoundary/index.tsx](dashboard/src/components/ErrorBoundary/index.tsx)
- [dashboard/src/components/PwaUpdatePrompt/index.tsx](dashboard/src/components/PwaUpdatePrompt/index.tsx)
- [dashboard/src/context/BackupOperationContext.tsx](dashboard/src/context/BackupOperationContext.tsx)
- [dashboard/src/hooks/useKeyboardOffset.ts](dashboard/src/hooks/useKeyboardOffset.ts)
- [dashboard/src/main.tsx](dashboard/src/main.tsx)
- [dashboard/src/pages/Settings/BackupRestore/index.module.less](dashboard/src/pages/Settings/BackupRestore/index.module.less)
- [dashboard/src/pages/Settings/BackupRestore/index.tsx](dashboard/src/pages/Settings/BackupRestore/index.tsx)
- [dashboard/src/pwa.ts](dashboard/src/pwa.ts)
- [dashboard/src/sw-register.ts](dashboard/src/sw-register.ts)
- [dashboard/src/utils/reloadOnStaleChunk.test.ts](dashboard/src/utils/reloadOnStaleChunk.test.ts)
- [dashboard/src/utils/reloadOnStaleChunk.ts](dashboard/src/utils/reloadOnStaleChunk.ts)
- [dashboard/vite.config.ts](dashboard/vite.config.ts)
- [src/octop/api/app.py](src/octop/api/app.py)
- [src/octop/api/middleware/jwt_auth.py](src/octop/api/middleware/jwt_auth.py)
- [src/octop/api/routers/backup.py](src/octop/api/routers/backup.py)
- [src/octop/cli/commands/backup.py](src/octop/cli/commands/backup.py)
- [src/octop/infra/backup/auto.py](src/octop/infra/backup/auto.py)
- [src/octop/infra/backup/snapshot.py](src/octop/infra/backup/snapshot.py)
- [src/octop/infra/backup/store.py](src/octop/infra/backup/store.py)
- [src/octop/infra/backup/system_archive.py](src/octop/infra/backup/system_archive.py)
- [tests/integration/test_dashboard_serve.py](tests/integration/test_dashboard_serve.py)
- [tests/unit/api/test_backup_restore_rehydrate.py](tests/unit/api/test_backup_restore_rehydrate.py)
- [tests/unit/api/test_dashboard_cache.py](tests/unit/api/test_dashboard_cache.py)
- [tests/unit/backup/test_store.py](tests/unit/backup/test_store.py)

</details>



The API Layer provides a unified interface for the Octop dashboard, mobile clients, and external integrations. Built on **FastAPI**, it serves as the orchestration point for user authentication, agent management, and real-time communication. The application is designed to be self-documenting via OpenAPI and provides a robust middleware pipeline for security and localization.

### Application Factory & Routing
The FastAPI application is instantiated via `build_app()` [src/octop/api/app.py:101-191](). It mounts a comprehensive suite of routers organized by domain, ranging from core `auth` and `chat` to specialized `admin`, `backup`, and `tls` management [src/octop/api/app.py:159-191]().

**Key Architectural Features:**
*   **Router Organization**: Routers are grouped into logical namespaces and registered via `_mount_routers()` [src/octop/api/app.py:72-75]().
*   **OpenAPI & Scalar**: Interactive documentation is served at `/api/docs` using the Scalar UI integration [src/octop/api/app.py:14-15](), with metadata defined in `openapi_meta.py` [src/octop/api/app.py:18]().
*   **Dashboard SPA & Caching**: Serves the pre-bundled React frontend with smart caching rules (`dashboard_cache_control`) and safe asset fallback handling (`_dashboard_fallback`) [src/octop/api/app.py:33-70]().
*   **ACME Challenges**: Built-in support for `/.well-known/acme-challenge/` to facilitate automated TLS certificate issuance [src/octop/api/app.py:150-158]().

#### API Structure Mapping
The following diagram bridges the high-level API domains to their corresponding router implementations.

```mermaid
graph TD
    subgraph "API Entry Point"
        A["app.py::build_app"] --> B["Middleware Pipeline"]
        B --> C["_mount_routers"]
    end

    subgraph "Router Modules"
        C --> D["auth.router"]
        C --> E["agents.router"]
        C --> F["chat.router"]
        C --> G["admin.router"]
        C --> H["backup.router"]
        C --> I["cron.router"]
        C --> J["providers.router"]
        C --> K["users.router"]
        C --> L["acp.router"]
    end
```
Sources: [src/octop/api/app.py:72-191]()

---

### Authentication & Middleware
Octop implements a multi-stage middleware pipeline to secure the application before requests reach the business logic.

*   **JWT Authentication**: Implements a sliding window renewal mechanism. If a token is nearing expiry, a fresh one is issued in the `X-Octop-Access-Token` response header [src/octop/api/middleware/jwt_auth.py]() (see [Authentication & Middleware](#4.1)).
*   **Setup Lockdown**: Restricts access to the full API until the initial setup wizard (admin creation and LLM provider config) is completed [src/octop/api/app.py:138]().
*   **CORS Configuration**: Configured via `CORSMiddleware` to allow specified origins, credentials, methods, and exposed headers [src/octop/api/app.py:120-130]().
*   **Error Handling**: Exception handlers catch `OctopError` and unhandled exceptions, translating them into localized error envelopes based on the `Accept-Language` header [src/octop/api/app.py:77-99]().

For details, see [Authentication & Middleware](#4.1).

Sources: [src/octop/api/app.py:77-139](), [src/octop/api/middleware/jwt_auth.py]()

---

### Chat API & WebSocket Streaming
The chat system supports low-latency interactions via WebSockets and long-running process resumption via Server-Sent Events (SSE).

*   **WebSocket (`/chat/ws`)**: The primary interface for real-time agent turns, streaming reasoning, tool execution, and final output using the `HarnessChunk` protocol [src/octop/api/app.py:173]() (see [Chat API & WebSocket Streaming](#4.2)).
*   **HITL Resume**: Uses SSE to resume agent execution after Human-In-The-Loop interruptions [src/octop/api/app.py:173]().

For details, see [Chat API & WebSocket Streaming](#4.2).

Sources: [src/octop/api/app.py:173]()

---

### Admin & Settings APIs
The Admin APIs provide high-privilege operations for server maintenance, configuration updates, and system orchestration.

| Category | Description |
| :--- | :--- |
| **Providers** | Hot-reloading LLM and Voice provider configurations [src/octop/api/app.py:179]() |
| **Users** | Management of user accounts, roles, and login lockouts [src/octop/api/app.py:178]() |
| **Backup & Restore** | Creating and restoring full system backups (database, workspaces, config), automatic backup scheduling, and retention policies [src/octop/api/app.py:169](), [src/octop/api/routers/backup.py:50-69]() |
| **Cron Jobs** | Scheduling and managing automated cron tasks [src/octop/api/app.py:175]() |
| **Observability** | Tracing and audit log APIs [src/octop/api/app.py:178]() |
| **Storage & Envs** | Managing storage backends, workspace files, and environment variables [src/octop/api/app.py:177]() |

For details, see [Admin & Settings APIs](#4.3).

Sources: [src/octop/api/app.py:169-179](), [src/octop/api/routers/backup.py:50-69]()

---

### ACP (Agent Client Protocol)
The ACP integration provides bidirectional connectivity, allowing Octop agents to be exposed to external IDEs and terminals, while also delegating to external ACP agents through dedicated routing and configuration handlers [src/octop/api/app.py:160]().

For details, see [ACP (Agent Client Protocol)](#4.4).

Sources: [src/octop/api/app.py:160]()

---

### Request Lifecycle
The following sequence diagram illustrates how a request flows from the Dashboard to the Agent system through the API Layer.

```mermaid
sequenceDiagram
    participant UI as "Dashboard (SPA)"
    participant APP as "FastAPI (app.py)"
    participant MW as "JWT/Setup Middleware"
    participant RT as "Router Modules"
    participant SRV as "OctopServer"

    UI->>APP: "Request (with Bearer Token)"
    APP->>MW: "Process Middleware Pipeline"
    MW->>RT: "Route Handler Execution"
    RT->>SRV: "Invoke AgentManager / Services"
    SRV-->>RT: "Result / Stream"
    RT-->>APP: "Response"
    APP-->>UI: "JSON / Stream (with X-Octop-Access-Token)"
```
Sources: [src/octop/api/app.py:101-139]()

---

# Page: Authentication & Middleware

# Authentication & Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/index.ts](dashboard/src/api/index.ts)
- [dashboard/src/api/modules/auth.ts](dashboard/src/api/modules/auth.ts)
- [dashboard/src/api/modules/invites.ts](dashboard/src/api/modules/invites.ts)
- [dashboard/src/api/request.authToken.test.ts](dashboard/src/api/request.authToken.test.ts)
- [dashboard/src/api/request.setup.test.ts](dashboard/src/api/request.setup.test.ts)
- [dashboard/src/api/request.ts](dashboard/src/api/request.ts)
- [dashboard/src/api/request.unauthorized.test.ts](dashboard/src/api/request.unauthorized.test.ts)
- [dashboard/src/components/AuthGuard.test.tsx](dashboard/src/components/AuthGuard.test.tsx)
- [dashboard/src/components/AuthGuard.tsx](dashboard/src/components/AuthGuard.tsx)
- [dashboard/src/pages/Admin/Users/InviteDrawer.tsx](dashboard/src/pages/Admin/Users/InviteDrawer.tsx)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx)
- [dashboard/src/pages/Agent/Personalization/index.tsx](dashboard/src/pages/Agent/Personalization/index.tsx)
- [dashboard/src/pages/Agent/Tools/ToolsPanel.tsx](dashboard/src/pages/Agent/Tools/ToolsPanel.tsx)
- [dashboard/src/pages/Chat/components/ExpertPickerPopover.tsx](dashboard/src/pages/Chat/components/ExpertPickerPopover.tsx)
- [dashboard/src/pages/Chat/components/SessionList.tsx](dashboard/src/pages/Chat/components/SessionList.tsx)
- [dashboard/src/pages/Chat/hooks/useHiddenSharedExperts.ts](dashboard/src/pages/Chat/hooks/useHiddenSharedExperts.ts)
- [dashboard/src/pages/Chat/utils/hiddenExpertsPrefs.ts](dashboard/src/pages/Chat/utils/hiddenExpertsPrefs.ts)
- [dashboard/src/pages/Login/Login.forgotPassword.test.tsx](dashboard/src/pages/Login/Login.forgotPassword.test.tsx)
- [dashboard/src/pages/Login/Login.remember.test.tsx](dashboard/src/pages/Login/Login.remember.test.tsx)
- [dashboard/src/pages/Login/OidcComplete.tsx](dashboard/src/pages/Login/OidcComplete.tsx)
- [dashboard/src/pages/Login/index.tsx](dashboard/src/pages/Login/index.tsx)
- [dashboard/src/routes/controlAdminPath.test.ts](dashboard/src/routes/controlAdminPath.test.ts)
- [dashboard/src/routes/index.tsx](dashboard/src/routes/index.tsx)
- [dashboard/src/routes/prefetch.ts](dashboard/src/routes/prefetch.ts)
- [dashboard/src/utils/networkError.test.ts](dashboard/src/utils/networkError.test.ts)
- [dashboard/src/utils/networkError.ts](dashboard/src/utils/networkError.ts)
- [dashboard/src/utils/permissions.ts](dashboard/src/utils/permissions.ts)
- [dashboard/src/utils/ssoPopup.ts](dashboard/src/utils/ssoPopup.ts)
- [src/octop/api/routers/agent_tools.py](src/octop/api/routers/agent_tools.py)
- [src/octop/api/routers/auth.py](src/octop/api/routers/auth.py)
- [src/octop/api/routers/invites.py](src/octop/api/routers/invites.py)
- [src/octop/infra/users/invites.py](src/octop/infra/users/invites.py)
- [src/octop/infra/users/permissions.py](src/octop/infra/users/permissions.py)
- [tests/unit/users/test_permissions.py](tests/unit/users/test_permissions.py)

</details>



Octop implements a multi-layered security and request-processing pipeline built on FastAPI. This system ensures that only authorized users can access sensitive agent and administrative resources while providing a seamless user experience through localized error handling, sliding-window token renewal, setup lockdown enforcement, OIDC/SSO integration, role-based access control (RBAC), and captcha protection.

## JWT Authentication Middleware

The primary security gate for the Octop API is the JWT authentication middleware defined in `src/octop/api/middleware/jwt_auth.py`. It enforces authentication for all routes prefixed with `/api/` unless they are explicitly exempted.

### Token Extraction & Validation
The middleware extracts the JWT from either the `Authorization: Bearer <token>` header or an `access_token` query parameter (primarily used for WebSocket handshakes) [src/octop/api/middleware/jwt_auth.py:47-49](). Validation is performed by `authenticate_request`, which verifies the signature and caches the resulting user object in `request.state.octop_user` for downstream use by route dependencies [src/octop/api/middleware/jwt_auth.py:51-52]().

### Sliding Renewal (`X-Octop-Access-Token`)
To prevent session expiration during active use, Octop uses a sliding renewal strategy:
1. The middleware checks if the current token is past a specific renewal threshold (typically when less than one-third of the TTL remains) [src/octop/api/middleware/jwt_auth.py:67-67]().
2. If eligible, `maybe_sliding_renew_token` generates a fresh JWT [src/octop/api/middleware/jwt_auth.py:67-67]().
3. The new token is attached to the response via the `X-Octop-Access-Token` header [src/octop/api/middleware/jwt_auth.py:71-71]().
4. The dashboard client detects this header [dashboard/src/api/request.ts:104-109]() and updates its local storage (`setAuthToken`) [dashboard/src/api/request.ts:74-83]().

### Authentication Flow

**Diagram: Authentication Request Lifecycle**
```mermaid
sequenceDiagram
    participant Client
    participant JWTAuthMiddleware as "jwt_auth.py"
    participant Deps as "deps.py (authenticate_request)"
    participant Router as "FastAPI Router"

    Client->>JWTAuthMiddleware: "Request (Header/Query Token)"
    JWTAuthMiddleware->>JWTAuthMiddleware: "is_jwt_exempt_request()?"
    alt Is Exempt
        JWTAuthMiddleware->>Router: "Process Request"
    else Requires Auth
        JWTAuthMiddleware->>Deps: "authenticate_request(request, server)"
        alt Invalid Token
            Deps-->>Client: "401 Unauthorized (OctopError)"
        else Valid Token
            JWTAuthMiddleware->>Router: "Process Request"
            Router-->>JWTAuthMiddleware: "Response"
            JWTAuthMiddleware->>Deps: "maybe_sliding_renew_token()"
            Note over JWTAuthMiddleware: "If renewed, set X-Octop-Access-Token"
            JWTAuthMiddleware-->>Client: "Final Response"
        end
    end
```
Sources: [src/octop/api/middleware/jwt_auth.py:38-72](), [src/octop/api/deps.py:20-26](), [dashboard/src/api/request.ts:104-109]()

---

## Setup Lockdown Middleware

Octop includes a Setup Wizard for first-run configuration. The `setup_lockdown` middleware ensures the system remains in a restricted state until an administrator has completed the initial setup (creating the first admin user and binding the primary database).

*   **Behavior:** Until `setup_repo.is_completed()` returns true, all non-setup routes are blocked with a `503 Service Unavailable` response containing `{setup_required: true}` [dashboard/src/api/request.ts:159-184]().
*   **Exemptions:** Routes under `/api/setup/*` and basic health checks remain accessible to allow the wizard frontend and status probes (`AuthGuard.tsx`) to function without redirect loops [dashboard/src/api/request.ts:136-138](), [dashboard/src/components/AuthGuard.tsx:54-62]().
*   **Client Response:** The frontend request interceptor automatically catches this 503 signal and redirects the browser to `/setup` [dashboard/src/api/request.ts:117-133]().

Sources: [src/octop/api/middleware/setup_lockdown.py:1-41](), [src/octop/api/app.py:113-113](), [dashboard/src/api/request.ts:159-184]()

---

## CORS, Security, Captcha & Login Lockout

The FastAPI application factory (`build_app`) configures `CORSMiddleware` based on configured `cors_origins` [src/octop/api/app.py:100-110]().

*   **Allowed Headers & Exposed Headers:** Supports standard headers and explicitly exposes `X-Octop-Access-Token` so the browser SPA can read renewed tokens [src/octop/api/app.py:109-109]().
*   **Login Lockout & Captcha:** To mitigate brute-force attempts, login endpoints track failed attempts. If `login_max_attempts` is exceeded, the user is locked out for `login_lockout_seconds` [src/octop/infra/users/manager.py:93-94](). Public captcha configurations (`/auth/captcha`) require solving challenges (such as slider or graphic captchas) when enabled before token issuance [dashboard/src/pages/Login/index.tsx:90-93](), [dashboard/src/api/modules/auth.ts:187-205]().

Sources: [src/octop/api/app.py:100-110](), [src/octop/infra/users/manager.py:93-94](), [dashboard/src/pages/Login/index.tsx:90-93]()

---

## OIDC, SSO Login & User Invites

Octop supports external identity providers (OIDC, Feishu, DingTalk, WeCom, LDAP) alongside local username/password accounts [dashboard/src/pages/Login/index.tsx:111-132]().

*   **SSO Handoff & Popups:** SSO flows utilize either popup windows or direct redirects (`OidcComplete.tsx`) [dashboard/src/pages/Login/OidcComplete.tsx:53-119]() communicating via `window.postMessage` back to the login opener [dashboard/src/pages/Login/index.tsx:157-180]().
*   **Code Exchange:** OAuth/OIDC authorization codes are exchanged via backend endpoints (`/auth/oauth/*`, `/auth/oidc/*`) which return a validated session JWT and user profile [dashboard/src/pages/Login/OidcComplete.tsx:80-112]().
*   **Invites:** Administrative user invitation workflows (`src/octop/api/routers/invites.py`, `src/octop/infra/users/invites.py`) allow administrators to generate time-limited sign-up tokens for onboarding new team members with predefined roles and permissions.

Sources: [dashboard/src/pages/Login/index.tsx:111-180](), [dashboard/src/pages/Login/OidcComplete.tsx:53-119](), [src/octop/api/routers/invites.py:1-40]()

---

## Roles & Permissions

Octop implements fine-grained Role-Based Access Control (RBAC) supporting predefined roles (`admin`, `user`) and custom role templates with module-level permission keys [dashboard/src/utils/permissions.ts:3-6]().

*   **Backend Verification:** Route dependencies use `user_has_permission` to verify that the requesting user holds the required module scope (e.g., `channels`, `connectors`, `knowledge_bases`, `providers`, `security`, `backup`, `captcha`) [src/octop/infra/users/permissions.py:1-50]().
*   **Frontend Guarding:** The SPA mirrors backend permission rules through helper utilities (`userCan`, `userCanAny`, `pathPermissionKeys`) located in `dashboard/src/utils/permissions.ts` [dashboard/src/utils/permissions.ts:80-220]() to conditionally render navigation items and protect route elements.

Sources: [src/octop/infra/users/permissions.py:1-50](), [dashboard/src/utils/permissions.ts:1-241]()

---

## Error Handling: OctopError & Localized Envelopes

Octop uses a unified error structure defined by the `OctopError` class, allowing the backend to throw typed exceptions that are automatically converted into localized JSON responses by FastAPI exception handlers.

### OctopError Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `code` | `ErrorCode` | A stable string enum (e.g., `AUTH_FAILED`, `AGENT_NOT_FOUND`) [src/octop/infra/errors.py:13-59](). |
| `message` | `str` | A fallback English developer message [src/octop/infra/errors.py:113](). |
| `status` | `int` | The HTTP status code, mapped automatically from the `ErrorCode` [src/octop/infra/errors.py:61-107](). |
| `details` | `dict` | Additional context for the error (e.g., validation failure details) [src/octop/infra/errors.py:115](). |

### Localization Logic
When an `OctopError` is caught by the middleware in `src/octop/api/app.py`, it calls `resolve_request_locale(request)` to determine the user's preferred language (via `Accept-Language` header or user profile) [src/octop/api/app.py:73-73](). The error is then converted into a localized envelope using JSON bundles in `src/octop/i18n/` [src/octop/infra/errors.py:147-155]().

**Diagram: Error Localization Pipeline**
```mermaid
graph LR
    subgraph "Code Entity Space"
        E["OctopError (Exception)"]
        H["_install_exception_handlers (app.py)"]
        L["resolve_request_locale (locale.py)"]
        I["i18n bundles (en.json / zh.json)"]
    end

    subgraph "Data Flow"
        E --> H
        H --> L
        L -- "Locale Code" --> H
        H -- "ErrorCode + Locale" --> I
        I -- "Translated String" --> Response["JSONResponse (Envelope)"]
    end
```
Sources: [src/octop/infra/errors.py:1-156](), [src/octop/api/app.py:61-82]()

---

## API Route Organization

Routes are mounted in `src/octop/api/app.py` using a custom `_RouterMount` structure to maintain clean OpenAPI tagging and prefixing [src/octop/api/app.py:26-31]().

| Prefix | Tag | Purpose |
| :--- | :--- | :--- |
| `/api/auth` | `auth` | Login, logout, OIDC, captcha, and password management [src/octop/api/app.py:181]() |
| `/api/agents` | `agents` | Agent lifecycle (start, stop, reload) [src/octop/api/app.py:184]() |
| `/api/connectors`| `connectors` | OAuth2 flows and MCP server management [src/octop/api/app.py:187]() |
| `/api/admin` | `admin` | System-wide audit logs, backups, and user management [src/octop/api/app.py:200]() |

Sources: [src/octop/api/app.py:177-219]()

---

# Page: Chat API & WebSocket Streaming

# Chat API & WebSocket Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/octopThreads.ts](dashboard/src/api/modules/octopThreads.ts)
- [dashboard/src/pages/Chat/components/MessageBubble.tsx](dashboard/src/pages/Chat/components/MessageBubble.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.ts](dashboard/src/pages/Chat/hooks/chatStore.ts)
- [dashboard/src/pages/Chat/hooks/sseHelpers.ts](dashboard/src/pages/Chat/hooks/sseHelpers.ts)
- [dashboard/src/pages/Chat/hooks/useChat.ts](dashboard/src/pages/Chat/hooks/useChat.ts)
- [dashboard/src/pages/Chat/hooks/useSessions.ts](dashboard/src/pages/Chat/hooks/useSessions.ts)
- [dashboard/src/pages/Chat/index.tsx](dashboard/src/pages/Chat/index.tsx)
- [docs/api.md](docs/api.md)
- [src/octop/api/routers/chat/history.py](src/octop/api/routers/chat/history.py)
- [src/octop/api/routers/chat/notify_ws.py](src/octop/api/routers/chat/notify_ws.py)
- [src/octop/api/routers/chat/serialize.py](src/octop/api/routers/chat/serialize.py)
- [src/octop/api/routers/chat/ws.py](src/octop/api/routers/chat/ws.py)
- [src/octop/infra/db/repos/proactive_care_config.py](src/octop/infra/db/repos/proactive_care_config.py)
- [src/octop/infra/db/repos/threads.py](src/octop/infra/db/repos/threads.py)
- [src/octop/infra/gateway/process/message_keys.py](src/octop/infra/gateway/process/message_keys.py)
- [src/octop/infra/history/recorder.py](src/octop/infra/history/recorder.py)
- [src/octop/infra/utils/llm_text.py](src/octop/infra/utils/llm_text.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_chat_ws.py](tests/integration/test_chat_ws.py)
- [tests/integration/test_e2e_golden_path.py](tests/integration/test_e2e_golden_path.py)
- [tests/support/app.py](tests/support/app.py)
- [tests/support/http.py](tests/support/http.py)
- [tests/unit/api/test_chat_polish.py](tests/unit/api/test_chat_polish.py)
- [tests/unit/gateway/test_message_keys.py](tests/unit/gateway/test_message_keys.py)
- [tests/unit/gateway/test_versioned_history.py](tests/unit/gateway/test_versioned_history.py)

</details>



The Chat API subsystem provides the real-time communication backbone between the Octop Dashboard and the Agent Runtime. It leverages a dual-protocol approach: **WebSockets** for bidirectional message streaming and **Server-Sent Events (SSE)** for specific operational flows like Human-In-The-Loop (HITL) resumption and trajectory tracking.

## 1. Chat Communication Overview

Octop uses a centralized `chatStore` on the frontend to manage message state and stream buffers. This ensures that in-flight streams are not lost when users navigate between different dashboard views.

### 1.1. WebSocket Endpoint (`/chat/ws`)
The primary real-time route is handled by the `wsChat` module. It facilitates:
*   **Inbound**: Sending user messages with attachments and composer context (skills, target agents, model overrides).
*   **Outbound**: Streaming tokens, reasoning blocks (Chain-of-Thought), tool calls, and usage statistics via the `HarnessChunk` protocol.

The WebSocket endpoint handles various message types:
*   `user_turn`: Initiates a new conversation turn [src/octop/api/routers/chat/ws.py:140-178]().
*   `ping`: Responds with a `pong` to keep the connection alive [src/octop/api/routers/chat/ws.py:101-103]().
*   `subscribe`: Allows a client to re-subscribe to an active turn for a given `thread_id` [src/octop/api/routers/chat/ws.py:105-124]().
*   `cancel`: Cancels an active stream for a `thread_id` [src/octop/api/routers/chat/ws.py:126-138]().

### 1.2. SSE Endpoint & HITL Resume
When an agent requires human approval for a sensitive tool (e.g., executing shell commands), the stream pauses. The frontend resumes execution via REST or SSE endpoints that invoke the gateway's `hitl_coordinator` and leverage `RecordingTracker` to persist streaming updates [src/octop/infra/history/recorder.py:56-176]().

Sources: [src/octop/api/routers/chat/history.py:142-184](), [dashboard/src/pages/Chat/hooks/chatStore.ts:10-25](), [src/octop/api/routers/chat/ws.py:33-187](), [src/octop/infra/history/recorder.py:56-176]()

## 2. The HarnessChunk Protocol

The backend streams data in a structured JSON format referred to as `HarnessChunk`. The frontend parses these chunks via `parseHarnessChunk` to update the UI incrementally [dashboard/src/pages/Chat/hooks/chatStore.ts:23-28]().

| Chunk Type | Description | Frontend Handling |
| :--- | :--- | :--- |
| `token` | Incremental LLM response text. | Appended to the current `text` content block. |
| `reasoning` | Chain-of-Thought / internal monologue. | Appended to a `thinking` content block. |
| `tool_call` | Request to execute a tool. | Creates a tool-specific UI card; maps to `toolCallIdIndex`. |
| `hitl_required` | Security gate triggered by Tool Guard. | Renders approval/rejection buttons in the message turn. |
| `usage` | Token consumption metrics. | Updates the session's `runUsage` or `contextUsage`. |
| `error` | Processing or LLM failures. | Renders an error envelope with `errorInfo`. |
| `done` | Signals the end of a stream. | Marks the message as `status: "done"`. |

Sources: [dashboard/src/pages/Chat/hooks/chatStore.ts:21-28](), [dashboard/src/pages/Chat/hooks/sseHelpers.ts:71-98]()

## 3. Frontend Session Management (`chatStore`)

The `chatStore.ts` module maintains a module-level `Map<string, SessionStreamState>` that survives React component unmounts [dashboard/src/pages/Chat/hooks/chatStore.ts:1-8](). This store is crucial for maintaining chat state across navigation and enabling stream re-binding.

### 3.1. `SessionStreamState` & `SessionSnapshot`

Defined in `sseHelpers.ts`, these interfaces track the ephemeral state of a chat session [dashboard/src/pages/Chat/hooks/sseHelpers.ts:100-160]():
*   `messages`: An array of `ChatMessage` objects, representing the conversation history.
*   `isStreaming`: A boolean indicating if a stream is currently active.
*   `thinkingStartedAt`: Timestamp when the agent started thinking.
*   `runUsage`: Token usage for the current run.
*   `contextUsage`: Token usage for the context window.
*   `historyHasMore`, `historyLoadingMore`, `historyNextOffset`, `historyHydrated`: State for pagination of chat history.
*   `streamMsg`: A running buffer for in-flight tokens.
*   `streamBlockType`: Tracks whether the current buffer belongs to a `thinking` or `text` block.
*   `toolCallIdIndex`: A mapping from tool call IDs to message IDs to ensure tool outputs land in the correct UI bubble.

Sources: [dashboard/src/pages/Chat/hooks/sseHelpers.ts:100-160](), [dashboard/src/pages/Chat/hooks/chatStore.ts:1-25]()

### 3.2. Data Flow: WS to UI
The following diagram illustrates how a raw WebSocket message is processed by `chatStore.ts` and rendered via `useChat`.

Title: Chat Data Flow (WS to UI)
```mermaid
sequenceDiagram
    participant WS as "WebSocket(/api/agents/{agent_id}/chat/ws)"
    participant CS as "chatStore.ts"
    participant PH as "parseHarnessChunk"
    participant USE as "useChat(useChat.ts)"
    participant UI as "MessageList(MessageList.tsx)"

    WS->>CS: "Raw JSON Chunk"
    CS->>PH: "parseHarnessChunk(data)"
    PH-->>CS: "HarnessChunk Object"
    Note over CS: "Updates SessionStreamState in Map<string, SessionStreamState>"
    CS->>USE: "useSyncExternalStore (Notifies subscribers)"
    USE->>UI: "Re-renders with updated messages[]"
```
Sources: [dashboard/src/pages/Chat/hooks/chatStore.ts:231-250](), [dashboard/src/pages/Chat/hooks/useChat.ts:1-15](), [dashboard/src/pages/Chat/components/MessageList.tsx:1-58]()

### 3.3. Session Key Management (`ThreadRegistry`)

The backend uses `ThreadRegistry` to manage the mapping between a `session_key` and a `thread_id`. The `dashboard_key` method generates a unique key for dashboard sessions based on `agent_id` and `user_id` [src/octop/infra/gateway/threads.py:13-48]().

Title: Session Key to Thread ID Mapping
```mermaid
graph TD
    subgraph FrontendSpace["Frontend Code Entities"]
        A[ChatPage] --> B[useSessions]
        B --> C[octopThreadsApi]
    end

    subgraph BackendSpace["Backend Code Entities"]
        C --> D["router.get(/agents/{agent_id}/threads)"]
        D --> E[ThreadRegistry]
        E --> F[dashboard_key]
        F --> G[threads table]
    end

    B -- "Requests thread list" --> D
```
Sources: [src/octop/infra/gateway/threads.py:13-48](), [src/octop/infra/gateway/threads.py:60-147]()

## 4. Streaming Lifecycle & HITL Flow

A typical chat turn involves a "Thinking" phase followed by content generation. If a tool requires approval, execution pauses and emits `hitl_required`.

### 4.1. RecordingTracker & History Serialization
The backend records streaming sessions using `RecordingTracker` (`src/octop/infra/history/recorder.py`), which inherits from `TurnHistoryTracker`. It aggregates token streams, reasoning blocks, and tool executions, saving them back to the `HistoryArchive` [src/octop/infra/history/recorder.py:56-176](). Message serialization logic in `src/octop/api/routers/chat/serialize.py` converts LangGraph states into dashboard-compatible JSON payloads, stripping offload placeholders and formatting tool outputs [src/octop/api/routers/chat/serialize.py:1-110]().

### 4.2. HITL Resumption Flow
When the agent encounters a tool requiring approval, a `hitl_required` chunk is emitted.

1.  **Pause**: The WebSocket stream remains open or finishes the chunk while backend execution halts.
2.  **User Decision**: The user clicks "Approve" or "Reject" via `HitlApprovalCard` (`dashboard/src/pages/Chat/components/HitlApprovalCard.tsx`).
3.  **Resume**: The frontend invokes resolution APIs which trigger `hitl_coordinator.resume_hitl` on the backend [src/octop/api/routers/chat/history.py:142-184]().
4.  **Execution**: Decisions are injected back into the execution graph, resuming the stream.

Sources: [src/octop/api/routers/chat/history.py:142-184](), [src/octop/infra/history/recorder.py:56-176](), [src/octop/api/routers/chat/serialize.py:1-110]()

## 5. Chat Input and Composer Context

The `ChatInput` component manages user input, file attachments, and composer context options.

### 5.1. Composer Context & Metadata
When a user sends a message, parameters like selected skills, connectors, knowledge bases, and model overrides are captured via `buildComposerContext` in `src/octop/infra/gateway/process/message_keys.py` and stored in `HumanMessage.additional_kwargs` under `octop_composer_context` [src/octop/infra/gateway/process/message_keys.py:28-56]().

Sources: [src/octop/infra/gateway/process/message_keys.py:28-56](), [dashboard/src/pages/Chat/components/ChatInput.tsx:1-65]()

## 6. Chat History and Thread Management

The chat interface manages conversation threads through dedicated REST routes and frontend API modules (`octopThreadsApi`).

### 6.1. Thread Operations
Endpoints under `/api/agents/{agent_id}/threads` support:
*   Listing threads with active session states [src/octop/api/routers/chat/history.py:99-140]()
*   Creating, renaming, and deleting threads
*   Forking threads via `fork_dashboard_thread` [src/octop/api/routers/chat/history.py:25]()
*   Context window usage breakdowns computed by `compute_context_breakdown` [src/octop/api/routers/chat/history.py:24]()

Sources: [src/octop/api/routers/chat/history.py:24-140](), [dashboard/src/api/modules/octopThreads.ts:1-184]()

---

# Page: Admin & Settings APIs

# Admin & Settings APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/userRoles.ts](dashboard/src/api/modules/userRoles.ts)
- [dashboard/src/pages/Admin/Users/ProfileAvatar.tsx](dashboard/src/pages/Admin/Users/ProfileAvatar.tsx)
- [dashboard/src/pages/Admin/Users/RolesPanel.tsx](dashboard/src/pages/Admin/Users/RolesPanel.tsx)
- [dashboard/src/pages/Admin/Users/UsersListPanel.tsx](dashboard/src/pages/Admin/Users/UsersListPanel.tsx)
- [dashboard/src/pages/Admin/Users/index.module.less](dashboard/src/pages/Admin/Users/index.module.less)
- [dashboard/src/pages/Agent/Workspace/components/CodeEditor.tsx](dashboard/src/pages/Agent/Workspace/components/CodeEditor.tsx)
- [dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx](dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx)
- [dashboard/src/pages/Agent/Workspace/components/FileViewer.tsx](dashboard/src/pages/Agent/Workspace/components/FileViewer.tsx)
- [dashboard/src/pages/Agent/Workspace/utils/docKind.test.ts](dashboard/src/pages/Agent/Workspace/utils/docKind.test.ts)
- [dashboard/src/pages/Agent/Workspace/utils/docKind.ts](dashboard/src/pages/Agent/Workspace/utils/docKind.ts)
- [src/octop/api/common/workspace.py](src/octop/api/common/workspace.py)
- [src/octop/api/routers/admin.py](src/octop/api/routers/admin.py)
- [src/octop/api/routers/envs.py](src/octop/api/routers/envs.py)
- [src/octop/api/routers/usage.py](src/octop/api/routers/usage.py)
- [src/octop/api/routers/users.py](src/octop/api/routers/users.py)
- [src/octop/api/routers/workspace.py](src/octop/api/routers/workspace.py)
- [src/octop/infra/backend/docker_spec.py](src/octop/infra/backend/docker_spec.py)
- [src/octop/infra/db/repos/usage.py](src/octop/infra/db/repos/usage.py)
- [src/octop/infra/db/repos/users.py](src/octop/infra/db/repos/users.py)
- [src/octop/infra/gateway/process/usage_record.py](src/octop/infra/gateway/process/usage_record.py)
- [src/octop/infra/users/manager.py](src/octop/infra/users/manager.py)
- [src/octop/infra/utils/doc_edit.py](src/octop/infra/utils/doc_edit.py)
- [src/octop/infra/utils/env_file.py](src/octop/infra/utils/env_file.py)
- [tests/integration/test_envs_api.py](tests/integration/test_envs_api.py)
- [tests/integration/test_personas_admin_api.py](tests/integration/test_personas_admin_api.py)
- [tests/integration/test_usage_api.py](tests/integration/test_usage_api.py)
- [tests/integration/test_workspace_api.py](tests/integration/test_workspace_api.py)
- [tests/unit/agents/test_agent_registry.py](tests/unit/agents/test_agent_registry.py)
- [tests/unit/gateway/test_usage_record.py](tests/unit/gateway/test_usage_record.py)
- [tests/unit/test_env_file.py](tests/unit/test_env_file.py)
- [tests/unit/test_user_manager.py](tests/unit/test_user_manager.py)

</details>



The Admin and Settings APIs provide the control plane for the Octop instance. These endpoints handle system-wide configurations, multi-user management, LLM provider orchestration, workspace and filesystem operations, environment variable overrides, and infrastructure maintenance tasks such as backups, cron scheduling, and audit logging.

Sources: `[src/octop/api/routers/admin.py:1-90]()`, `[src/octop/api/routers/users.py:1-191]()`, `[src/octop/api/routers/workspace.py:1-181]()`

---

## Provider Management & Hot-Reload

The providers router manages the lifecycle of LLM providers. It supports both standard API-key based providers (OpenAI, Anthropic, etc.) and specialized OAuth flows like ChatGPT Codex `[src/octop/api/routers/providers.py:189-196]()`.

### Data Flow: Provider Updates
When a provider's configuration is updated via `PATCH /api/providers/{id}`, the system determines if the changes affect the underlying Harness runtime (e.g., `api_key`, `base_url`, or `models` changes). If so, it triggers a hot-reload of the agent registry `[src/octop/api/routers/providers.py:60-67]()`.

1. **Request**: `PATCH` received by `patch_provider` `[src/octop/api/routers/providers.py:277-280]()`.
2. **Validation**: `_patch_requires_provider_rehydrate` checks if critical fields were modified `[src/octop/api/routers/providers.py:72-74]()`.
3. **Persistence**: `ProviderRepo.update` saves changes to the database.
4. **Hot-Reload**: `AgentRegistry.on_provider_changed()` is awaited, which re-initializes the LLM clients for all active agents without a process restart `[src/octop/api/routers/providers.py:298-299]()`.

### Codex OAuth Flow
Octop implements a PKCE-based OAuth flow for ChatGPT Codex credentials. The state is temporarily stored in the `settings_repo` during the handshake `[src/octop/api/routers/providers.py:203-206]()`.

| Endpoint | Purpose |
| :--- | :--- |
| `GET /api/providers/presets` | Returns built-in provider templates `[src/octop/api/routers/providers.py:139-144]()`. |
| `GET /api/providers/resolved` | Aggregates all enabled models for agent selection `[src/octop/api/routers/providers.py:147-155]()`. |
| `PUT /api/providers/active-model` | Sets the global default LLM fallback `[src/octop/api/routers/providers.py:173-183]()`. |

Sources: `[src/octop/api/routers/providers.py:1-334]()`

---

## User Management & Permissions

The User API allows administrators to manage access control, roles, and security lockouts. It integrates with `UserManager` `[src/octop/infra/users/manager.py:82-86]()` for process-singleton user lifecycles and the `UserRepo` for database operations.

### Implementation Details
- **UserManager Singleton**: Manages the in-memory dictionary of `User` objects, locking limits, and SSO resolution `[src/octop/infra/users/manager.py:82-119]()`.
- **Lockout Management**: The API tracks failed login counts and locking timers (`login_failed_count`, `login_locked_until`) to mitigate brute-force attempts `[src/octop/api/routers/users.py:94-117]()`.
- **Role Control & Permissions**: Roles map to template IDs (`admin`, `user`, or custom ULIDs) and granular permission sets defined in `PERMISSIONS` `[src/octop/api/routers/users.py:140-157]()`.
- **Batch Actions**: The `POST /api/users/batch` endpoint handles mass enablement, disabling, deletion, and quota adjustments `[src/octop/api/routers/users.py:64-90]()`.

Sources: `[src/octop/infra/users/manager.py:1-181]()`, `[src/octop/api/routers/users.py:1-191]()`, `[dashboard/src/pages/Admin/Users/UsersListPanel.tsx:1-237]()`

---

## Workspace & Filesystem APIs

The workspace router (`src/octop/api/routers/workspace.py`) exposes file management capabilities for running agent workspaces, allowing the dashboard and administrative tooling to inspect files, read/write UTF-8 documents, and upload/download binary assets.

### Key Endpoints & Semantics
- `GET /api/agents/{agent_id}/workspace/tree`: Single-level directory listing under a specified path `[src/octop/api/routers/workspace.py:121-143]()`.
- `GET /api/agents/{agent_id}/workspace/file`: Reads UTF-8 text contents of a workspace file `[src/octop/api/routers/workspace.py:156-170]()`.
- `PUT /api/agents/{agent_id}/workspace/file`: Writes text content with path guards that prevent modifying protected prefixes like `_builtin_skills` `[src/octop/api/routers/workspace.py:38-54,173-181]()`.
- **Upload/Download**: Supports multipart uploads and secure streaming downloads with correct content-disposition header encoding for non-ASCII filenames `[tests/integration/test_workspace_api.py:140-187]()`.

Sources: `[src/octop/api/routers/workspace.py:1-181]()`, `[tests/integration/test_workspace_api.py:1-209]()`

---

## Environment Variables Management

Environment variables are persisted in `~/.octop/env` using a standard dotenv format via `src/octop/infra/utils/env_file.py`. 

### Key Functions & Behavior
- `parse_env_text()` / `format_env_file()`: Handles robust parsing, multiline values, and backslash/quote escape roundtripping for cross-platform support (such as Windows paths) `[src/octop/infra/utils/env_file.py:39-110]()`.
- `apply_env_file_replace()`: Merges file entries into `os.environ` while cleanly dropping keys that have been removed from the file `[src/octop/infra/utils/env_file.py:125-134]()`.
- **MCP Stdio Overlay**: `overlay_stdio_spec_env()` folds global environment variables into MCP server stdio specifications while protecting core environment keys (e.g., `HOME`, `OCTOP_HOME`) from accidental leaks or overrides `[src/octop/infra/utils/env_file.py:144-154]()`.

Sources: `[src/octop/infra/utils/env_file.py:1-176]()`, `[tests/unit/test_env_file.py:1-130]()`

---

## Backup & Restore

The backup system creates a compressed `.tar.gz` archive containing the SQLite database and all agent workspaces `[src/octop/api/routers/backup.py:78-82]()`.

### Backup Workflow Diagram

```mermaid
graph TD
    subgraph "Frontend [Settings/BackupRestore]"
        A["UI Trigger"] --> B["backupApi.createBackup()"]
    end

    subgraph "Backend [src/octop/api/routers/backup.py]"
        B --> C["create_system_backup()"]
        C --> D["Tarball: DB + Workspaces"]
        D --> E["write_backup_file()"]
        E --> F["AuditLog: backup.create"]
    end

    subgraph "Post-Restore Rehydration"
        G["restore_system_backup()"] --> H["_rehydrate_runtime_after_restore()"]
        H --> I["AgentRegistry.on_provider_changed()"]
    end
    
    F -.-> G
```
Sources: `[src/octop/api/routers/backup.py:158-165]()`

### Restore Logic
Restoring a backup involves overwriting the current database file and workspace directories. After extraction, `_rehydrate_runtime_after_restore` is called to ensure the in-memory `AgentRegistry` matches the newly restored database state without requiring a full systemd/docker restart `[src/octop/api/routers/backup.py:44-56]()`.

The `restore_system_backup` function handles the core logic for extracting the archive, restoring the database (SQLite or PostgreSQL), and copying agent workspaces and skill packages `[src/octop/infra/backup/system_archive.py:166-176]()`.

```mermaid
graph TD
    A["Archive Data [bytes]"] --> B["_read_tar_members"];
    B --> C["_extract_manifest"];
    C --> D["Manifest Validation"];
    D -- "Valid" --> E["Determine DB Type"];
    E -- "SQLite" --> F["restore_sqlite_into_pool"];
    E -- "PostgreSQL" --> G["restore_postgres"];
    F --> H["Restore Users [upsert_users_into_pool]"];
    G --> H;
    H --> I["Restore JWT Secret"];
    I --> J["Copy Config/Env Files"];
    J --> K["Extract Workspaces/Skill Packages"];
    K --> L["Return Restore Summary"];
```
Sources: `[src/octop/infra/backup/system_archive.py:166-176]()`, `[src/octop/infra/backup/system_archive.py:114-116]()`, `[src/octop/infra/backup/snapshot.py:138-158]()`

Sources: `[src/octop/api/routers/backup.py:1-192]()`, `[src/octop/infra/backup/system_archive.py:1-200]()`, `[src/octop/infra/backup/snapshot.py:1-158]()`

---

## Cron Job Scheduling

The Cron API interacts with the `CronManager` (backed by APScheduler) to handle recurring agent prompts.

- **Triggers**: Supports standard cron expressions and natural language aliases like `@every 1h` `[src/octop/api/routers/cron.py:74-88]()`.
- **Task Types**: Jobs can be standard `agent` prompts or specialized `proactive` care tasks `[src/octop/infra/cron/manager.py:41-42]()`.
- **Immediate Execution**: The `run-now` endpoint bypasses the scheduler for testing `[src/octop/api/routers/cron.py:151-164]()`.

The `CronManager` is a process-wide singleton responsible for scheduling and managing all cron jobs using `AsyncIOScheduler` from `apscheduler` `[src/octop/infra/cron/manager.py:70-76]()`.

Sources: `[src/octop/api/routers/cron.py:1-164]()`, `[src/octop/infra/cron/manager.py:1-100]()`

---

## Observability, Audit Logs & Metrics

Octop maintains a detailed audit trail for security-sensitive operations. The `Admin` router exposes overview metrics, logs, and system snapshots `[src/octop/api/routers/admin.py:1-90]()`.

### Logged Actions
The system tracks events across several categories via `audit_repo`:
- **Auth**: `auth.login`, `auth.failed`, `user.password_changed`.
- **Agents**: `agent.create`, `agent.delete`, `agent.stream.error`.
- **Security**: `security.policy.update`, `security.tool_guard_rules.update`.
- **System**: `backup.restore`, `cron.run_failed`.

### Endpoints
- `GET /api/admin/overview`: Returns summary counts and states for users and agents `[src/octop/api/routers/admin.py:14-44]()`.
- `GET /api/admin/audit-log`: Queryable audit log supporting filters for `since`, `actor`, `action`, and strict bounds checking (`AUDIT_LOG_MAX_LIMIT = 500`) `[src/octop/api/routers/admin.py:51-76]()`.
- `GET /api/admin/metrics`: Returns a counter snapshot from `METRICS` including active agent gauges `[src/octop/api/routers/admin.py:79-90]()`.

Sources: `[src/octop/api/routers/admin.py:1-90]()`, `[tests/integration/test_personas_admin_api.py:1-156]()`

---

## Code Entity Association

This diagram bridges the administrative concepts and API routers to their specific code implementations.

```mermaid
classDiagram
    class "OctopServer" {
        +app_runtime: AppRuntime
        +services: SharedServices
        +paths: PathLayout
        +user_manager: UserManager
    }
    
    class "AdminRouters" {
        +overview(): GET /api/admin/overview
        +audit_log(): GET /api/admin/audit-log
        +metrics(): GET /api/admin/metrics
    }

    class "SettingsRouters" {
        +workspace.py: list_tree(), read_file(), write_file()
        +users.py: UserCreateBody, UserPatchBody
        +backup.py: create_system_backup()
    }
    
    class "Infrastructure" {
        +UserManager: boot(), create()
        +env_file: apply_env_file_replace()
        +SystemArchive: restore_system_backup()
    }

    "AdminRouters" --> "OctopServer" : depends on get_server()
    "SettingsRouters" --> "OctopServer" : uses services & paths
    "OctopServer" --> "Infrastructure" : delegates user, env, and archive tasks
```
Sources: `[src/octop/api/deps.py:1-12]`, `[src/octop/api/routers/admin.py:14-90]`, `[src/octop/api/routers/workspace.py:121-181]`

---

# Page: ACP (Agent Client Protocol)

# ACP (Agent Client Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/assets/acp/cursor.png](dashboard/src/assets/acp/cursor.png)
- [dashboard/src/assets/acp/moonshot.png](dashboard/src/assets/acp/moonshot.png)
- [dashboard/src/pages/Agent/ACP/components/ACPCard.tsx](dashboard/src/pages/Agent/ACP/components/ACPCard.tsx)
- [dashboard/src/pages/Agent/ACP/constants.ts](dashboard/src/pages/Agent/ACP/constants.ts)
- [dashboard/src/pages/Agent/ACP/index.module.less](dashboard/src/pages/Agent/ACP/index.module.less)
- [dashboard/src/pages/Agent/ACP/index.tsx](dashboard/src/pages/Agent/ACP/index.tsx)
- [dashboard/src/pages/Experts/components/agentBackendForm.skillPackages.test.ts](dashboard/src/pages/Experts/components/agentBackendForm.skillPackages.test.ts)
- [dashboard/src/pages/Experts/components/agentBackendForm.ts](dashboard/src/pages/Experts/components/agentBackendForm.ts)
- [docs/acp.md](docs/acp.md)
- [src/octop/api/routers/acp.py](src/octop/api/routers/acp.py)
- [tests/integration/test_acp_api.py](tests/integration/test_acp_api.py)
- [tests/unit/agents/test_acp_settings.py](tests/unit/agents/test_acp_settings.py)

</details>



## Purpose and Scope

This wiki page covers the **Agent Client Protocol (ACP)** integration within Octop [docs/acp.md:1-10](). Octop implements a bidirectional ACP bridge [docs/acp.md:3-10]():
1. **Inbound Integration**: Exposing Octop agents as standalone ACP servers over `stdio` JSON-RPC so that external IDEs and terminals (such as Zed or OpenCode) can drive Octop agents [docs/acp.md:7]().
2. **Outbound Integration**: Delegating tasks from Octop agents to external coding agents via the built-in `acp_runner` tool (`opencode`, `codebuddy`, `claude_code`, `codex`, `kimi_code`, `cursor_cli`, `pi`) [docs/acp.md:8]() using user-global runner definitions and per-agent tool toggles.

---

## 1. Bidirectional Architecture & Protocol Overview

Octop bridges external client spaces and internal harness runtimes using standard I/O (stdio) and REST routing. 

```mermaid
graph TD
    subgraph "Inbound Space"
        IDE["External IDE (Zed / OpenCode)"] -->| "stdio JSON-RPC" | CLI["octop acp --agent <id>"]
        CLI --> Server["Standalone OctopServer"]
        Server --> Registry["AgentRegistry & Runtime"]
    end

    subgraph "Outbound Space"
        Chat["Octop Chat UI"] --> Agent["Octop Harness Agent"]
        Agent --> Tool["acp_runner Tool"]
        Tool --> RunnerStore["ACPSettingsStore (User-Global)"]
        Tool --> External["External ACP CLI (opencode, codebuddy, etc.)"]
    end
```

**Sources:** [docs/acp.md:1-10](), [src/octop/api/routers/acp.py:1-50]()

---

## 2. Inbound ACP Integration (Exposing Octop as an ACP Server)

External clients can invoke Octop agents via the CLI entrypoint `octop acp` [docs/acp.md:7-76]().

### CLI Command & Standalone Lifecycle
The `octop acp` command boots a lightweight, standalone `OctopServer` instance reading from `~/.octop`, initializes the target agent, and communicates via standard input/output using the Agent Client Protocol [docs/acp.md:83-90]().

* **`--agent ID`**: Selects which agent to expose (defaults to the CLI `default_agent` or the first available agent) [docs/acp.md:80]()
* **`--debug`**: Redirects server debug logging to `stderr` to avoid corrupting the `stdio` JSON-RPC channel [docs/acp.md:81]()

### IDE Configuration Example (Zed)
To integrate Octop into Zed, configure `~/.config/zed/settings.json` [docs/acp.md:95-107]() to spawn the `octop acp` subprocess:

```json
{
  "agent_servers": {
    "Octop": {
      "command": "octop",
      "args": ["acp", "--agent", "main"],
      "env": {}
    }
  }
}
```

Sessions map directly to unique `thread_id` values, while persistent storage and agent workspaces remain isolated under `~/.octop/agents/<agent_id>/` [docs/acp.md:123]().

**Sources:** [docs/acp.md:70-125]()

---

## 3. Outbound ACP Delegation (`acp_runner` Tool & Global Runners)

Octop agents can delegate complex code modifications to external specialist CLI tools via the `acp_runner` tool [docs/acp.md:8]().

### Storage & Migration Model
* **User-Global Runners**: Runner definitions (command, arguments, environment variables, timeouts) are shared across all agents belonging to the same user and are stored in the database `settings` table under the key `acp_runners:user:{id}` [docs/acp.md:22]() via `ACPSettingsStore` [tests/unit/agents/test_acp_settings.py:10-26]().
* **Per-Agent Tool Toggle**: Each agent independently controls whether the `acp_runner` tool is registered via `config_json.acp.tool_enabled` [docs/acp.md:23]().
* **Legacy Migration**: On first load, legacy per-agent runner definitions found in older configurations are automatically migrated to the user-global store, leaving only `tool_enabled` in the agent config [docs/acp.md:25](), [tests/unit/agents/test_acp_settings.py:69-101]().

### Built-in Runners Catalog
Octop ships with standard configurations for popular external ACP agents [docs/acp.md:27-38]():

| ID | Command | Default Args |
|---|---|---|
| `opencode` | `opencode` | `["acp"]` [tests/unit/agents/test_acp_settings.py:33-40]() |
| `codebuddy` | `codebuddy` | `["--acp"]` |
| `claude_code` | `npx` | `["-y", "@zed-industries/claude-agent-acp"]` |
| `codex` | `npx` | `["-y", "@zed-industries/codex-acp"]` |
| `kimi_code` | `kimi` | `["acp"]` [tests/unit/agents/test_acp_settings.py:36-40]() |
| `cursor_cli` | `agent` | `["acp"]` [tests/unit/agents/test_acp_settings.py:37-42]() |
| `pi` | `npx` | `["-y", "pi-acp"]` [tests/unit/agents/test_acp_settings.py:38-44]() |

### `acp_runner` Tool Action Lifecycle
During a chat turn, the agent invokes `acp_runner` supporting several discrete actions [docs/acp.md:49-56]():
* `action=list`: Lists enabled runners and active session states [docs/acp.md:50]().
* `action=start`: Initializes a new session specifying the runner, initial message, and optional working directory [docs/acp.md:51]().
* `action=message`: Continues an existing session [docs/acp.md:52]().
* `action=respond`: Answers `[permission_required]` prompts with an exact option ID [docs/acp.md:53]().
* `action=status`: Inspects whether a session is open or awaiting user permission [docs/acp.md:54]().
* `action=close`: Terminates the session [docs/acp.md:55]().

**Sources:** [docs/acp.md:14-67](), [tests/unit/agents/test_acp_settings.py:1-101]()

---

## 4. API Layer & Routes

The FastAPI backend exposes endpoints for managing global ACP settings and per-agent tool configurations [src/octop/api/routers/acp.py:1-62]().

### REST Endpoints
Defined in `src/octop/api/routers/acp.py` [src/octop/api/routers/acp.py:22-206]() and tested in `tests/integration/test_acp_api.py` [tests/integration/test_acp_api.py:1-98]()`:

* **Global Runner Management** (Admin/User scope):
  * `GET /api/acp` — Retrieve global runner configurations for the current user [src/octop/api/routers/acp.py:148-155]().
  * `PUT /api/acp` — Replace all global runner definitions and trigger agent hot-reloads [src/octop/api/routers/acp.py:158-170]().
  * `GET /api/acp/{runner_name}` — Get a single runner definition [src/octop/api/routers/acp.py:172-183]().
  * `PUT /api/acp/{runner_name}` — Update or create a custom runner [src/octop/api/routers/acp.py:185-202]().
  * `DELETE /api/acp/{runner_name}` — Delete a custom runner (built-in runners raise `403 Forbidden`) [src/octop/api/routers/acp.py:204-220](), [tests/integration/test_acp_api.py:69-73]().

* **Per-Agent Tool Configuration**:
  * `GET /api/agents/{agent_id}/acp` — Returns global runners and agent `tool_enabled` state [docs/acp.md:145](), [tests/integration/test_acp_api.py:13-21]().
  * `PUT /api/agents/{agent_id}/acp` — Updates `tool_enabled` and optionally global runners [docs/acp.md:146](), [tests/integration/test_acp_api.py:22-40]().
  * `PUT /api/agents/{agent_id}/acp/tool` — Toggles the `acp_runner` tool registration for a specific agent [docs/acp.md:147](), [tests/integration/test_acp_api.py:92-98]().

```mermaid
sequenceDiagram
    participant UI as Dashboard SPA
    participant Router as octop.api.routers.acp
    participant Store as ACPSettingsStore
    participant Registry as AgentRegistry

    UI->>Router: PUT /api/acp { runners }
    Router->>Store: save_runners(user_id, runners)
    Store-->>Router: Saved dict
    Router->>Registry: _schedule_reload_user_agents()
    Registry-->>Registry: Hot-reload active user agents
    Router-->>UI: 200 OK { runners }
```

**Sources:** [src/octop/api/routers/acp.py:1-220](), [tests/integration/test_acp_api.py:1-98]()

---

## 5. Dashboard & UI Implementation

The frontend provides management interfaces for ACP runners and per-agent tool integration under `/acp` and the agent settings panels [dashboard/src/pages/Agent/ACP/index.tsx:33]().

```mermaid
graph TD
    Page["ACPPanel (/acp or Expert Tools)"] --> CardList["ACPCard Grid (Built-in + Custom Runners)"]
    Page --> Drawer["ACPDrawer (Create / Edit Runner Spec)"]
    Page --> ToolToggle["Per-Agent acp_runner Tool Toggle"]
    CardList --> SandboxGate["blocksAcpOutboundFromConfig() Check"]
```

### Key UI Components
* **`ACPPanel` (`dashboard/src/pages/Agent/ACP/index.tsx`)**: Orchestrates global runner fetching, optimistic toggling, and per-agent `acp_runner` tool state synchronization [dashboard/src/pages/Agent/ACP/index.tsx:33-126]().
* **`ACPCard` (`dashboard/src/pages/Agent/ACP/components/ACPCard.tsx`)**: Renders runner status cards with icons, intro descriptions, configuration validity badges, and enable/disable switches [dashboard/src/pages/Agent/ACP/components/ACPCard.tsx:26-133]().
* **Backend Sandboxing Gates (`dashboard/src/pages/Experts/components/agentBackendForm.ts`)**: Evaluates whether an agent's backend filesystem configuration (`blocksAcpOutbound`) enforces a strict container jail (e.g. Linux bubblewrap), locking outbound runner activation if unconfigured or restricted while keeping the tool toggle accessible [dashboard/src/pages/Experts/components/agentBackendForm.ts:155-191](), [dashboard/src/pages/Agent/ACP/index.tsx:60-65]().

**Sources:** [dashboard/src/pages/Agent/ACP/index.tsx:1-380](), [dashboard/src/pages/Agent/ACP/components/ACPCard.tsx:1-133](), [dashboard/src/pages/Experts/components/agentBackendForm.ts:150-192]()

---

# Page: Dashboard (Frontend)

# Dashboard (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/.npmrc](dashboard/.npmrc)
- [dashboard/index.html](dashboard/index.html)
- [dashboard/package-lock.json](dashboard/package-lock.json)
- [dashboard/package.json](dashboard/package.json)
- [dashboard/src/App.tsx](dashboard/src/App.tsx)
- [dashboard/src/browserCompatibility.test.ts](dashboard/src/browserCompatibility.test.ts)
- [dashboard/src/components/ErrorBoundary/index.test.tsx](dashboard/src/components/ErrorBoundary/index.test.tsx)
- [dashboard/src/components/ErrorBoundary/index.tsx](dashboard/src/components/ErrorBoundary/index.tsx)
- [dashboard/src/components/PwaUpdatePrompt/index.tsx](dashboard/src/components/PwaUpdatePrompt/index.tsx)
- [dashboard/src/hooks/useKeyboardOffset.ts](dashboard/src/hooks/useKeyboardOffset.ts)
- [dashboard/src/main.tsx](dashboard/src/main.tsx)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.module.less)
- [dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx](dashboard/src/pages/Agent/Personalization/components/AgentPluginsPanel.tsx)
- [dashboard/src/pages/Agent/Personalization/index.tsx](dashboard/src/pages/Agent/Personalization/index.tsx)
- [dashboard/src/pages/Agent/Tools/ToolsPanel.tsx](dashboard/src/pages/Agent/Tools/ToolsPanel.tsx)
- [dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx](dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx)
- [dashboard/src/pwa.ts](dashboard/src/pwa.ts)
- [dashboard/src/routes/controlAdminPath.test.ts](dashboard/src/routes/controlAdminPath.test.ts)
- [dashboard/src/routes/index.tsx](dashboard/src/routes/index.tsx)
- [dashboard/src/routes/prefetch.ts](dashboard/src/routes/prefetch.ts)
- [dashboard/src/sw-register.test.ts](dashboard/src/sw-register.test.ts)
- [dashboard/src/sw-register.ts](dashboard/src/sw-register.ts)
- [dashboard/src/utils/copyText.test.ts](dashboard/src/utils/copyText.test.ts)
- [dashboard/src/utils/copyText.ts](dashboard/src/utils/copyText.ts)
- [dashboard/src/utils/permissions.ts](dashboard/src/utils/permissions.ts)
- [dashboard/src/utils/reloadOnStaleChunk.test.ts](dashboard/src/utils/reloadOnStaleChunk.test.ts)
- [dashboard/src/utils/reloadOnStaleChunk.ts](dashboard/src/utils/reloadOnStaleChunk.ts)
- [dashboard/vite.config.ts](dashboard/vite.config.ts)
- [docs/agent-backend-file-io.md](docs/agent-backend-file-io.md)
- [src/octop/api/routers/agent_tools.py](src/octop/api/routers/agent_tools.py)
- [src/octop/api/routers/mobile/shell_ws.py](src/octop/api/routers/mobile/shell_ws.py)
- [src/octop/infra/connectors/gateway/cli_install.py](src/octop/infra/connectors/gateway/cli_install.py)
- [src/octop/infra/users/permissions.py](src/octop/infra/users/permissions.py)
- [tests/integration/test_bwrap_jail.py](tests/integration/test_bwrap_jail.py)
- [tests/integration/test_dashboard_serve.py](tests/integration/test_dashboard_serve.py)
- [tests/unit/api/test_dashboard_cache.py](tests/unit/api/test_dashboard_cache.py)
- [tests/unit/connectors/test_cli_install.py](tests/unit/connectors/test_cli_install.py)
- [tests/unit/users/test_permissions.py](tests/unit/users/test_permissions.py)

</details>



The Octop Dashboard is a modern, single-page application (SPA) built with **React**, **TypeScript**, and **Vite**. It serves as the primary human-interface for managing multi-user agents, monitoring remote environments, and interacting with specialized experts. The frontend is designed to be lightweight yet feature-rich, leveraging **Ant Design** for UI components and **Lucide React** for iconography.

This page provides a high-level overview of the frontend architecture, build strategy, routing, and links to its child pages for granular details.

---

## Architecture & Build Strategy

The dashboard is served by the FastAPI backend from the `src/octop/dashboard` directory [src/octop/api/app.py:50-54](). It uses a sophisticated build chunking strategy to optimize loading times and prevent memory exhaustion on small host machines during compilation.

### Build Configuration
The `vite.config.ts` defines several manual chunks to separate core framework code from heavy third-party libraries:
*   `vendor-react`: React core and router [dashboard/vite.config.ts:106-108]().
*   `vendor-antd`: Ant Design and related `rc-` components [dashboard/vite.config.ts:110-114]().
*   `vendor-markdown`: Markdown rendering engine (`react-markdown`, `katex`, etc.) [dashboard/vite.config.ts:128-134]().
*   `vendor-xterm`: Terminal emulation for AI+ PTY sessions [dashboard/vite.config.ts:115]().

### PWA & Offline Support
Octop is configured as a **Progressive Web App (PWA)** using `vite-plugin-pwa`. It supports auto-updates via explicit prompts, asset precaching, and runtime caching. The frontend includes a robust mechanism to detect and recover from stale chunk load errors after deployments. The `tryReloadOnStaleChunk` function [dashboard/src/utils/reloadOnStaleChunk.ts:66-87]() attempts a one-shot soft reload, clearing the service worker and cache storage to ensure the latest assets are fetched.

Sources: [dashboard/vite.config.ts:91-152](), [dashboard/src/utils/reloadOnStaleChunk.ts:1-142](), [dashboard/src/sw-register.ts:1-139]().

---

## Routing and Layout

The application uses `react-router-dom` for client-side navigation (`dashboard/src/App.tsx:13-153]`). The layout adapts dynamically based on user roles and permissions defined in `permissions.ts` [dashboard/src/utils/permissions.ts:80-120]().

### Navigation Groups
The sidebar organizes features into logical groups:

| Group | Key Features |
| :--- | :--- |
| **Common** | Chat, Experts, Tasks, Token Usage |
| **Settings** | Personalization, Channels, Connectors, Skill Packages, Knowledge Bases |
| **Control** | Workbench, Remote Desktop, ACP |
| **Admin** | User Management, Providers, Cron Jobs, Audit Logs, System Settings, Backup & Restore |

### Component Hierarchy & Entity Mapping

The following diagram bridges natural language concepts of the dashboard shell to underlying code entities.

**UI to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main Dashboard Shell"]
        B["Navigation Sidebar"]
        C["Role-based Access Control"]
        D["Theme & Appearance"]
    end

    subgraph "Code Entity Space"
        A --> MainLayout["MainLayout.tsx"]
        MainLayout --> SidebarComp["Sidebar.tsx"]
        SidebarComp --> navAllowed["navAllowed()"]
        navAllowed --> PermissionHolder["PermissionHolder"]
        B --> RouteConfigs["routeConfigs / routes/index.tsx"]
        C --> PathPermissions["pathPermissionKeys()"]
        D --> ThemeProvider["ThemeProvider.tsx"]
        ThemeProvider --> AppearanceStorage["appearanceStorage.ts"]
        ThemeProvider --> ThemePalettes["themePalettes.ts"]
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```

Sources: [dashboard/src/routes/index.tsx:1-187](), [dashboard/src/utils/permissions.ts:1-120](), [dashboard/src/App.tsx:1-158]().

---

## Sub-Topic Overviews (Child Pages)

This section introduces the major functional domains of the Octop dashboard, each detailed in its respective child page.

### 5.0. Shell, Theming & Layout
Covers the core container structure (`MainLayout`, `Sidebar`, `Header`, `AvatarDropdown`), theme palettes and CSS variables, appearance persistence, PWA installation and update prompts, and the global error boundary.
*For details, see [Shell, Theming & Layout](#5.0).*

### 5.1. Chat Interface
Explores the chat workspace, message lists, message bubbles, assistant turn splitting, process summaries, thinking collapse, input actions, mention/slash command routing, auto-scrolling, and dock panels.
*For details, see [Chat Interface](#5.1).*

### 5.2. Agent Management UI
Details the experts catalog (My Experts, Library, Market), agent creation/editing drawers (`EditAgentDrawer`, `CreateFromExpertDrawer`), backend fields, root directory selections, and tool personalization panels.
*For details, see [Agent Management UI](#5.2).*

### 5.3. Control Center
Examines operational control-plane views including Cron Jobs, IM Channels, Subagents, Token Usage, Terminal AI+, update settings, and advanced search/voice configuration panels.
*For details, see [Control Center](#5.3).*

### 5.4. Remote Environments
Covers specialized infrastructure panels such as Browser AI+ (CDP/Playwright remote browser control), Remote Desktop (VNC/XFCE streaming), and Remote Android device views.
*For details, see [Remote Environments](#5.4).*

---

## Frontend-Backend Integration

The frontend communicates with the FastAPI backend via REST endpoints, WebSockets for streaming chat tokens [src/octop/api/openapi_meta.py:37-43](), and Server-Sent Events (SSE) for long-running workflows.

**Frontend-Backend Bridge**
```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant F as "React SPA (Vite)"
    participant G as "FastAPI Gateway"
    participant S as "OctopServer Services"

    U->>F: Navigates to /chat
    F->>G: GET /api/agents (JWT Auth)
    G->>S: AgentManager.list_agents()
    S-->>G: List of Agents
    G-->>F: JSON Response
    F->>G: WS /api/agents/{id}/chat/ws
    G->>S: Start Harness Stream
    S-->>F: HarnessChunk (Type: "thought")
    S-->>F: HarnessChunk (Type: "text")
```

Sources: [src/octop/api/app.py:141-185](), [src/octop/api/openapi_meta.py:12-45]().

---

# Page: Shell, Theming & Layout

# Shell, Theming & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/components/AvatarDropdown.module.less](dashboard/src/components/AvatarDropdown.module.less)
- [dashboard/src/components/AvatarDropdown.tsx](dashboard/src/components/AvatarDropdown.tsx)
- [dashboard/src/components/ExpertColorPicker.tsx](dashboard/src/components/ExpertColorPicker.tsx)
- [dashboard/src/components/PaletteSwitcher.module.less](dashboard/src/components/PaletteSwitcher.module.less)
- [dashboard/src/components/PaletteSwitcher.tsx](dashboard/src/components/PaletteSwitcher.tsx)
- [dashboard/src/context/ThemeContext.tsx](dashboard/src/context/ThemeContext.tsx)
- [dashboard/src/hooks/useKeyboardOffset.test.ts](dashboard/src/hooks/useKeyboardOffset.test.ts)
- [dashboard/src/layouts/Header.test.tsx](dashboard/src/layouts/Header.test.tsx)
- [dashboard/src/layouts/Header.tsx](dashboard/src/layouts/Header.tsx)
- [dashboard/src/layouts/MainLayout/index.tsx](dashboard/src/layouts/MainLayout/index.tsx)
- [dashboard/src/layouts/Sidebar.tsx](dashboard/src/layouts/Sidebar.tsx)
- [dashboard/src/pages/Chat/chatInputCore.partial.less](dashboard/src/pages/Chat/chatInputCore.partial.less)
- [dashboard/src/pages/Chat/chatThemeOverrides.partial.less](dashboard/src/pages/Chat/chatThemeOverrides.partial.less)
- [dashboard/src/pages/Experts/index.tsx](dashboard/src/pages/Experts/index.tsx)
- [dashboard/src/pages/Settings/Models/components/modals/CustomProviderModal.tsx](dashboard/src/pages/Settings/Models/components/modals/CustomProviderModal.tsx)
- [dashboard/src/pages/Settings/Models/components/modals/ModelListEditor.tsx](dashboard/src/pages/Settings/Models/components/modals/ModelListEditor.tsx)
- [dashboard/src/pages/Settings/Models/index.module.less](dashboard/src/pages/Settings/Models/index.module.less)
- [dashboard/src/pages/Settings/Models/useProviders.ts](dashboard/src/pages/Settings/Models/useProviders.ts)
- [dashboard/src/pages/Setup/index.tsx](dashboard/src/pages/Setup/index.tsx)
- [dashboard/src/pages/Setup/setup.module.less](dashboard/src/pages/Setup/setup.module.less)
- [dashboard/src/styles/appearanceStorage.test.ts](dashboard/src/styles/appearanceStorage.test.ts)
- [dashboard/src/styles/appearanceStorage.ts](dashboard/src/styles/appearanceStorage.ts)
- [dashboard/src/styles/bootTheme.test.ts](dashboard/src/styles/bootTheme.test.ts)
- [dashboard/src/styles/theme-vars.css](dashboard/src/styles/theme-vars.css)
- [dashboard/src/styles/themePalettes.test.ts](dashboard/src/styles/themePalettes.test.ts)
- [dashboard/src/styles/themePalettes.ts](dashboard/src/styles/themePalettes.ts)

</details>



This technical documentation covers section 5.0 of the Octop dashboard architecture, focusing on the client-side Single Page Application (SPA) shell, component layout hierarchy, theme token management, color palettes, appearance persistence, PWA installation prompts, and error containment boundaries.

---

## 5.1 Application Shell Architecture & Layouts (`MainLayout`, `Sidebar`, `Header`)

The Octop frontend SPA uses a flexible layout engine anchored by `MainLayout` [dashboard/src/layouts/MainLayout/index.tsx] and driven by layout mode contexts (`LayoutModeContext`). The shell provides responsive desktop and mobile viewports, supporting a collapsible sidebar navigation tree, customized groups, and mobile-specific top chrome.

- **`Sidebar`**: Implements both expanded (240px) and collapsed icon-rail configurations [dashboard/src/layouts/Sidebar.tsx:29-35] with collapsible navigation sections (`Settings`, `Control`, `Admin`) [dashboard/src/layouts/Sidebar.tsx:43-47], route prefetching on hover [dashboard/src/layouts/Sidebar.tsx:154-159], and mobile drawer states.
- **`Header`**: Functions as a mobile-only top banner (`banner` role) managing safe-area insets (`env(safe-area-inset-top)`) for iOS PWA standalone mode (`black-translucent` status bar) [dashboard/src/layouts/Header.tsx:30-53], sidebar toggle button [dashboard/src/layouts/Header.tsx:57-79], and compact PWA install triggers [dashboard/src/layouts/Header.tsx:114].

```mermaid
graph TD
  A["MainLayout"] --> B["Sidebar"]
  A --> C["Header (Mobile Only)"]
  A --> D["React Router Outlet"]
  B --> E["SidebarCollapsedIconNav"]
  B --> F["AvatarDropdown (sidebar placement)"]
  C --> G["PwaInstallPrompt (compact)"]

  classDef code fill:#f5f6f8,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G code;
```
*Sources: `dashboard/src/layouts/Sidebar.tsx` [dashboard/src/layouts/Sidebar.tsx:1-122](), `dashboard/src/layouts/Header.tsx` [dashboard/src/layouts/Header.tsx:1-118]()*

---

## 5.2 User Identity & Navigation (`AvatarDropdown`)

The `AvatarDropdown` component [dashboard/src/components/AvatarDropdown.tsx:97-104] serves dual roles: a legacy header dropdown or an integrated sidebar brand-rail footer trigger. It manages authenticated user sessions, profile updates, password modification with policy validation (`MIN_PASSWORD_LENGTH`) [dashboard/src/components/AvatarDropdown.tsx:39-41], locale toggles, and SSO OAuth account linking (`APP_OAUTH_KINDS`) [dashboard/src/components/AvatarDropdown.tsx:61].

- **Profile & Password Modals**: Uses Ant Design `Form` and `Modal` wrappers to mutate user display names via `authApi.updateProfile()` [dashboard/src/components/AvatarDropdown.tsx:134-147] and handle credential changes via `authApi.changePassword()` [dashboard/src/components/AvatarDropdown.tsx:149-165].
- **Session Termination**: Clears local authentication state through `authApi.logout()`, resets local tokens with `clearAuthToken()`, restores guest localization, and replaces history with `/login` [dashboard/src/components/AvatarDropdown.tsx:126-132].

```mermaid
graph TD
  A["AvatarDropdown"] --> B["Profile Modal"]
  A --> C["Password Modal"]
  A --> D["Theme & Palette Switcher"]
  A --> E["SSO Provider Bindings"]
  B --> F["authApi.updateProfile"]
  C --> G["authApi.changePassword"]
  E --> H["appOAuth (Feishu, DingTalk, WeCom)"]

  classDef code fill:#f5f6f8,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G,H code;
```
*Sources: `dashboard/src/components/AvatarDropdown.tsx` [dashboard/src/components/AvatarDropdown.tsx:1-208]()*

---

## 5.3 Theming, Palettes & CSS Variables

The Octop design system v3 relies on CSS custom properties defined in `theme-vars.css` [dashboard/src/styles/theme-vars.css:1-6] and injected dynamically via `ThemeContext` and `appearanceStorage.ts`.

- **Color Palettes**: Supports 8 distinct themes (`rose`, `tech`, `indigo`, `teal`, `violet`, `emerald`, `amber`, `slate`) applied via `html[data-palette="..."]` attributes [dashboard/src/styles/theme-vars.css:4]. Default brand is Elegant Rose (`#E85D75`) [dashboard/src/styles/theme-vars.css:3].
- **Theme Modes**: Supports light and dark modes controlled via `html[data-theme="light|dark"]` selectors [dashboard/src/styles/theme-vars.css:5], scoping background tokens (`--fn-bg-primary`, `--fn-bg-secondary`, `--fn-bg-elevated`) [dashboard/src/styles/theme-vars.css:12-16], text tokens, border properties, and semantic status colors.
- **Appearance Persistence**: `appearanceStorage.ts` serializes selected palette, theme mode, and density settings to `localStorage`, preventing flash-of-unstyled-content (FOUC) during initial page load.

```mermaid
graph TD
  A["appearanceStorage.ts"] -->|Reads/Writes| B["localStorage"]
  C["ThemeContext.tsx"] -->|Applies Attribute| D["document.documentElement"]
  D -->|data-theme=light| E["theme-vars.css (:root)"]
  D -->|data-theme=dark| F["theme-vars.css (html[data-theme=dark])"]
  D -->|data-palette=rose| G["themePalettes.ts"]

  classDef code fill:#f5f6f8,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G code;
```
*Sources: `dashboard/src/styles/theme-vars.css` [dashboard/src/styles/theme-vars.css:1-10], `dashboard/src/context/ThemeContext.tsx` [dashboard/src/context/ThemeContext.tsx:1-50]*

---

## 5.4 Progressive Web App (PWA) & Update Lifecycle

Octop includes native Progressive Web App capabilities, featuring installation banners and runtime update detection hooks (`useUpdateStatus`).

- **`PwaInstallPrompt`**: Manages deferred PWA installation prompts (`beforeinstallprompt` event listeners), exposing compact icon actions in mobile headers [dashboard/src/layouts/Header.tsx:114] and full banners in settings.
- **Viewport Adjustments**: The `useKeyboardOffset` hook monitors visual viewport height shifts on mobile PWA standalone instances to calculate soft keyboard offsets (`--keyboard-offset`) [dashboard/src/hooks/useKeyboardOffset.test.ts:91-108].

```mermaid
graph TD
  A["window beforeinstallprompt"] --> B["PwaInstallPrompt Component"]
  B --> C["User Click Install"]
  C --> D["prompt.prompt()"]
  E["useUpdateStatus Hook"] --> F["Poll Server /api/version"]
  F --> G["Trigger Update Banner / Modal"]

  classDef code fill:#f5f6f8,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G code;
```
*Sources: `dashboard/src/layouts/Header.tsx` [dashboard/src/layouts/Header.tsx:3-4], `dashboard/src/hooks/useKeyboardOffset.test.ts` [dashboard/src/hooks/useKeyboardOffset.test.ts:1-109]()*

---

## 5.5 Error Boundaries & Stability

Client-side rendering exceptions across shell components, chat interfaces, and administrative views are caught by React Error Boundaries (`ErrorBoundary`). 

- **Recovery Fallback**: Catches unhandled lifecycle errors, logs structured context to the console, and presents a localized recovery interface allowing users to reload state or clear corrupted local storage keys without destroying backend container processes.

---
*Sources: `dashboard/src/layouts/Sidebar.tsx` [dashboard/src/layouts/Sidebar.tsx:1-819](), `dashboard/src/layouts/Header.tsx` [dashboard/src/layouts/Header.tsx:1-118](), `dashboard/src/components/AvatarDropdown.tsx` [dashboard/src/components/AvatarDropdown.tsx:1-900](), `dashboard/src/styles/theme-vars.css` [dashboard/src/styles/theme-vars.css:1-197]()*

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/components/BrowserWorkspace/ChatDockPanelShell.test.tsx](dashboard/src/components/BrowserWorkspace/ChatDockPanelShell.test.tsx)
- [dashboard/src/components/BrowserWorkspace/ChatDockPanelShell.tsx](dashboard/src/components/BrowserWorkspace/ChatDockPanelShell.tsx)
- [dashboard/src/components/ChatPicker/SearchablePickerPanel.tsx](dashboard/src/components/ChatPicker/SearchablePickerPanel.tsx)
- [dashboard/src/context/AgentContext.tsx](dashboard/src/context/AgentContext.tsx)
- [dashboard/src/hooks/useDashboardPushToast.module.less](dashboard/src/hooks/useDashboardPushToast.module.less)
- [dashboard/src/hooks/useDashboardPushToast.tsx](dashboard/src/hooks/useDashboardPushToast.tsx)
- [dashboard/src/hooks/useElapsedSeconds.test.ts](dashboard/src/hooks/useElapsedSeconds.test.ts)
- [dashboard/src/hooks/useElapsedSeconds.ts](dashboard/src/hooks/useElapsedSeconds.ts)
- [dashboard/src/layouts/MinimalRecordsHost.tsx](dashboard/src/layouts/MinimalRecordsHost.tsx)
- [dashboard/src/pages/Agent/Workspace/components/WorkspaceDrawer.tsx](dashboard/src/pages/Agent/Workspace/components/WorkspaceDrawer.tsx)
- [dashboard/src/pages/Agent/Workspace/index.module.less](dashboard/src/pages/Agent/Workspace/index.module.less)
- [dashboard/src/pages/Chat/ChatAgentProfileContext.tsx](dashboard/src/pages/Chat/ChatAgentProfileContext.tsx)
- [dashboard/src/pages/Chat/chatAgentCard.partial.less](dashboard/src/pages/Chat/chatAgentCard.partial.less)
- [dashboard/src/pages/Chat/chatBrowserPanel.partial.less](dashboard/src/pages/Chat/chatBrowserPanel.partial.less)
- [dashboard/src/pages/Chat/chatInputPickers.partial.less](dashboard/src/pages/Chat/chatInputPickers.partial.less)
- [dashboard/src/pages/Chat/chatMessages.partial.less](dashboard/src/pages/Chat/chatMessages.partial.less)
- [dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx)
- [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx](dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx)
- [dashboard/src/pages/Chat/components/AssistantTurnView.tsx](dashboard/src/pages/Chat/components/AssistantTurnView.tsx)
- [dashboard/src/pages/Chat/components/ChatDockPanel.addTab.test.tsx](dashboard/src/pages/Chat/components/ChatDockPanel.addTab.test.tsx)
- [dashboard/src/pages/Chat/components/ChatDockPanel.tsx](dashboard/src/pages/Chat/components/ChatDockPanel.tsx)
- [dashboard/src/pages/Chat/components/ChatDockPanels.tsx](dashboard/src/pages/Chat/components/ChatDockPanels.tsx)
- [dashboard/src/pages/Chat/components/ChatInput.prefill.test.tsx](dashboard/src/pages/Chat/components/ChatInput.prefill.test.tsx)
- [dashboard/src/pages/Chat/components/ChatInput.tsx](dashboard/src/pages/Chat/components/ChatInput.tsx)
- [dashboard/src/pages/Chat/components/ChatInputActionsRow.test.tsx](dashboard/src/pages/Chat/components/ChatInputActionsRow.test.tsx)
- [dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx](dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx)
- [dashboard/src/pages/Chat/components/ChatTitleBar.tsx](dashboard/src/pages/Chat/components/ChatTitleBar.tsx)
- [dashboard/src/pages/Chat/components/ConversationModePicker.test.tsx](dashboard/src/pages/Chat/components/ConversationModePicker.test.tsx)
- [dashboard/src/pages/Chat/components/ConversationModePicker.tsx](dashboard/src/pages/Chat/components/ConversationModePicker.tsx)
- [dashboard/src/pages/Chat/components/ExpertPickerPopover.test.tsx](dashboard/src/pages/Chat/components/ExpertPickerPopover.test.tsx)
- [dashboard/src/pages/Chat/components/GeneratingIndicator.tsx](dashboard/src/pages/Chat/components/GeneratingIndicator.tsx)
- [dashboard/src/pages/Chat/components/MentionPickerMenu.test.ts](dashboard/src/pages/Chat/components/MentionPickerMenu.test.ts)
- [dashboard/src/pages/Chat/components/MentionPickerMenu.tsx](dashboard/src/pages/Chat/components/MentionPickerMenu.tsx)
- [dashboard/src/pages/Chat/components/MessageList.tsx](dashboard/src/pages/Chat/components/MessageList.tsx)
- [dashboard/src/pages/Chat/components/MessageSender.test.tsx](dashboard/src/pages/Chat/components/MessageSender.test.tsx)
- [dashboard/src/pages/Chat/components/MessageSender.tsx](dashboard/src/pages/Chat/components/MessageSender.tsx)
- [dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx](dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx)
- [dashboard/src/pages/Chat/components/ThinkingBubble.tsx](dashboard/src/pages/Chat/components/ThinkingBubble.tsx)
- [dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx](dashboard/src/pages/Chat/components/TurnProcessBlocks.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.history.test.ts](dashboard/src/pages/Chat/hooks/chatStore.history.test.ts)
- [dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts](dashboard/src/pages/Chat/hooks/chatStore.teamStream.test.ts)
- [dashboard/src/pages/Chat/hooks/chatStore.thinkingTimer.test.ts](dashboard/src/pages/Chat/hooks/chatStore.thinkingTimer.test.ts)
- [dashboard/src/pages/Chat/hooks/scrollFreeMode.test.ts](dashboard/src/pages/Chat/hooks/scrollFreeMode.test.ts)
- [dashboard/src/pages/Chat/hooks/scrollFreeMode.ts](dashboard/src/pages/Chat/hooks/scrollFreeMode.ts)
- [dashboard/src/pages/Chat/hooks/useAutoScroll.test.ts](dashboard/src/pages/Chat/hooks/useAutoScroll.test.ts)
- [dashboard/src/pages/Chat/hooks/useAutoScroll.ts](dashboard/src/pages/Chat/hooks/useAutoScroll.ts)
- [dashboard/src/pages/Chat/hooks/useChat.history.test.ts](dashboard/src/pages/Chat/hooks/useChat.history.test.ts)
- [dashboard/src/pages/Chat/hooks/useChatComposerResources.test.tsx](dashboard/src/pages/Chat/hooks/useChatComposerResources.test.tsx)
- [dashboard/src/pages/Chat/hooks/useChatComposerResources.ts](dashboard/src/pages/Chat/hooks/useChatComposerResources.ts)
- [dashboard/src/pages/Chat/hooks/useChatDockPanel.test.ts](dashboard/src/pages/Chat/hooks/useChatDockPanel.test.ts)
- [dashboard/src/pages/Chat/hooks/useChatDockPanel.ts](dashboard/src/pages/Chat/hooks/useChatDockPanel.ts)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx](dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.ts](dashboard/src/pages/Chat/hooks/useChatNavigation.ts)
- [dashboard/src/pages/Chat/hooks/useCollapseThinking.ts](dashboard/src/pages/Chat/hooks/useCollapseThinking.ts)
- [dashboard/src/pages/Chat/hooks/useSlashMentionInput.test.ts](dashboard/src/pages/Chat/hooks/useSlashMentionInput.test.ts)
- [dashboard/src/pages/Chat/hooks/useSlashMentionInput.ts](dashboard/src/pages/Chat/hooks/useSlashMentionInput.ts)
- [dashboard/src/pages/Chat/index.module.less](dashboard/src/pages/Chat/index.module.less)
- [dashboard/src/pages/Chat/utils/chatStorage.ts](dashboard/src/pages/Chat/utils/chatStorage.ts)
- [dashboard/src/pages/Chat/utils/hiddenExpertsPrefs.test.ts](dashboard/src/pages/Chat/utils/hiddenExpertsPrefs.test.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.test.ts](dashboard/src/pages/Chat/utils/messageGrouping.test.ts)
- [dashboard/src/pages/Chat/utils/messageGrouping.ts](dashboard/src/pages/Chat/utils/messageGrouping.ts)
- [dashboard/src/utils/dashboardPushToast.test.ts](dashboard/src/utils/dashboardPushToast.test.ts)
- [dashboard/src/utils/dashboardPushToast.ts](dashboard/src/utils/dashboardPushToast.ts)
- [src/octop/infra/cron/delivery.py](src/octop/infra/cron/delivery.py)
- [tests/unit/cron/test_cron_delivery.py](tests/unit/cron/test_cron_delivery.py)
- [tests/unit/gateway/test_gateway_push.py](tests/unit/gateway/test_gateway_push.py)

</details>



The Chat Interface is the primary conversational and workspace interaction surface of Octop. It manages real-time message streaming over WebSockets/SSE, multi-modal file attachments and voice input, agent team coordination, thinking process distillation, slash/mention commands, dockable panels (workspace, remote browser, terminal, and file lists), and push notifications via toast toasts.

## Architecture Overview & Data Flow

The chat UI is centered around `ChatPage` [dashboard/src/pages/Chat/index.tsx:66](), orchestrating specialized hooks for state management (`chatStore`), resource loading (`useChatComposerResources`), scrolling (`useAutoScroll`), and chat input handling (`ChatInput`).

### System Mapping: Natural Language to Code Entities

| Feature / Concept | Code Entity | File Path |
|:---|:---|:---|
| **Chat Session & Store** | `chatStore`, `useChat` | [dashboard/src/pages/Chat/hooks/chatStore.ts]() |
| **Message List Container** | `MessageList`, `messageList` | [dashboard/src/pages/Chat/chatMessages.partial.less:3-25]() |
| **Assistant Turn & Thinking Fold** | `AssistantProcessSummary`, `useCollapseThinking` | [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-195]() |
| **Composer & Actions Row** | `ChatInput`, `ChatInputActionsRow` | [dashboard/src/pages/Chat/components/ChatInput.tsx:135-190](), [dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx:157-210]() |
| **Dock Panels & Workspaces** | `ChatDockPanel`, `ChatDockAddTabHandlers` | [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:46-83](), [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:191-210]() |
| **Push Notification Toasts** | `useDashboardPushToast` | [dashboard/src/hooks/useDashboardPushToast.tsx:42-199]() |

### Data Flow Diagram

```mermaid
graph TD
    User["User Interaction"] -- "Input / Slash / Mention" --> ChatInput["ChatInput.tsx"]
    ChatInput -- "sendTurn() / queue" --> ChatStore["chatStore.ts"]
    ChatStore -- "WebSocket / SSE Stream" --> Gateway["OctopServer & Gateway"]
    Gateway -- "HarnessChunk (token/reasoning/tool)" --> ChatStore
    ChatStore -- "State Snapshot" --> MessageList["MessageList.tsx"]
    MessageList -- "Render AssistantTurnView" --> AssistantTurn["AssistantProcessSummary.tsx"]
    AssistantTurn -- "Fold thinking & tools" --> UserView["MessageBubble & Markdown"]

    subgraph Dock_System ["Dock Panel Subsystem"]
        ChatDockPanel["ChatDockPanel.tsx"]
        Browser["BrowserWorkspace"]
        Terminal["TerminalPage"]
        ChatDockPanel --> Browser
        ChatDockPanel --> Terminal
    end

    ChatPage --> ChatDockPanel
```
Sources: [dashboard/src/pages/Chat/index.tsx:66](), [dashboard/src/pages/Chat/components/ChatInput.tsx:135-190](), [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:67-195](), [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:191-210]()

---

## Message Rendering, Turn Splitting & Process Summaries

The message list relies on `.messageList` container styles configured with stable scrollbars and custom scroll anchoring behavior [dashboard/src/pages/Chat/chatMessages.partial.less:27-51](). 

### Assistant Turn Splitting and Process Summaries
Assistant responses frequently execute multiple internal reasoning blocks (chain-of-thought) and tool calls before emitting a final text answer. The `AssistantProcessSummary` component groups these intermediate steps into a foldable summary bar:
* **Live Hints**: While streaming, it detects running tools or active thinking steps, displaying animated status dots and status labels (e.g., `chat.processRunningTools` or `chat.processThinkingLive`) [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:27-64]().
* **Statistical Headline**: Computes total tool calls and thinking blocks via `countProcessStats` and renders a concise summary button [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:81-131]().
* **Fold Body**: Toggling the expand state reveals individual `thinking` markdown blocks and inline tool detail components (`ToolDetailsInline`) [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:162-192]().

### Thinking Collapse Preferences
Users can control whether thinking blocks are automatically collapsed upon completion via `useCollapseThinking`, storing preferences in localStorage separately for solo chats and team rooms (`COLLAPSE_THINKING_SOLO_KEY` / `COLLAPSE_THINKING_TEAM_KEY`) [dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx:6-8](), [dashboard/src/pages/Chat/components/ChatTitleBar.tsx:45]().

```mermaid
graph TD
    Stream["Harness Stream Chunk"] --> Split["AssistantTurnSplit"]
    Split --> Stats["countProcessStats()"]
    Stats --> SummaryBtn["AssistantProcessSummary Toggle"]
    SummaryBtn -->|Expanded=true| Body["Render Thinkings & ToolDetailsInline"]
    SummaryBtn -->|Expanded=false| Collapsed["Show Count Headline Only"]
```
Sources: [dashboard/src/pages/Chat/chatMessages.partial.less:27-51](), [dashboard/src/pages/Chat/components/AssistantProcessSummary.tsx:27-195](), [dashboard/src/pages/Chat/components/AssistantProcessSummary.test.tsx:6-8]()

---

## Input System, Mentions & Slash Commands

The composer component (`ChatInput`) coordinates text input, pre-filling, file attachments, and prompt submission [dashboard/src/pages/Chat/components/ChatInput.tsx:65-133]().

### ChatInputActionsRow & Resource Pickers
The actions row (`ChatInputActionsRow`) houses popover pickers for models, reasoning effort, conversation modes (`ask`, `plan`, `craft`), HITL session policies, MCP connectors, knowledge bases, skills, and agent/subagent mentions [dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx:66-155]().
* **Model Picker**: Displays available providers with provider logos and reasoning capabilities [dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx:76-88](), [dashboard/src/pages/Chat/chatInputPickers.partial.less:4-184]().
* **Slash / Mention Integration**: Integrates with `useSlashMentionInput` to pop up command menus and expert/subagent pickers when typing `/` or `@`.
* **Prefill Handling**: Supports imperative text injection via `ChatInputHandle` (`setPrefillText`, `setPrefillComposer`) while ensuring prefill states clear correctly upon sending without restoring stale props [dashboard/src/pages/Chat/components/ChatInput.prefill.test.tsx:135-187]().

Sources: [dashboard/src/pages/Chat/components/ChatInput.tsx:65-190](), [dashboard/src/pages/Chat/components/ChatInputActionsRow.tsx:66-215](), [dashboard/src/pages/Chat/chatInputPickers.partial.less:4-184](), [dashboard/src/pages/Chat/components/ChatInput.prefill.test.tsx:135-187]()

---

## Auto-Scroll & Scroll Management

The message container incorporates an auto-scroll engine that handles two primary states:
* **Follow Mode**: Automatically pins the scroll position to the bottom as new tokens or chunks stream in.
* **Free Mode**: Suspends auto-scrolling when the user manually scrolls up to inspect history.

A floating `.scrollToBottomBtn` appears when the user scrolls away from the bottom, styled with smooth entrance animations and indicators for new incoming messages (`.scrollToBottomBtnHasNew`) [dashboard/src/pages/Chat/chatMessages.partial.less:53-154]().

Sources: [dashboard/src/pages/Chat/chatMessages.partial.less:53-154]()

---

## Dock Panels & Tool Workspaces

The chat interface includes a tabbed dock shell (`ChatDockPanel`) that can float as a popup or dock alongside the message timeline [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:191-210]().

### Dock Tabs & Add Tab Handlers
* **Tabs Supported**: Workspace file tree (`workspace`), file modification lists (`files`), remote browser (`browser`), and integrated terminal (`terminal`) [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:46-53]().
* **Persistence & Keep-Alive**: Dock bodies remain mounted after initial open to preserve terminal sessions, file edits, and browser streams across tab switches [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:189-190]().
* **Title-bar Add Button**: The `DockAddTabButton` renders a popover menu allowing users to open unmounted dock panels on demand [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:90-185]().

```mermaid
graph TD
    DockHeader["ChatDockPanel Header (+)"] --> AddMenu["DockAddTabButton Menu"]
    AddMenu -->|workspace| OpenWS["WorkspaceDrawer / File Explorer"]
    AddMenu -->|files| OpenFiles["ChatDockFileList"]
    AddMenu -->|browser| OpenBrowser["BrowserWorkspace (CDP/Playwright)"]
    AddMenu -->|terminal| OpenTerminal["TerminalPage PTY"]
```
Sources: [dashboard/src/pages/Chat/components/ChatDockPanel.tsx:46-210]()

---

## Push Toasts & Notifications

The `useDashboardPushToast` hook maintains a persistent WebSocket connection (`buildDashboardNotifyWsUrl`) to receive out-of-band agent pushes and background proactive updates [dashboard/src/hooks/useDashboardPushToast.tsx:42-62]().

### Push Notification Lifecycle
1. **Connection & Pings**: Automatically connects with token authentication, sending JSON pings every 25 seconds and auto-reconnecting with exponential backoff [dashboard/src/hooks/useDashboardPushToast.tsx:71-184]().
2. **Frame Parsing**: Parses incoming notification frames (`parseDashboardPushFrame`) [dashboard/src/hooks/useDashboardPushToast.tsx:120]().
3. **Session Invalidation**: Invalidates cached thread history (`invalidateHistory`) and emits session events (`emitSessionEvent`) so the UI updates instantly without full page reloads [dashboard/src/hooks/useDashboardPushToast.tsx:126-132]().
4. **Toast Display**: Triggers an Ant Design bottom-right notification toast with custom agent styling (`--push-accent`) [dashboard/src/hooks/useDashboardPushToast.tsx:141-147](). Clicking the toast navigates directly to the target agent thread (`/chat/:agentId/:threadId`) [dashboard/src/hooks/useDashboardPushToast.tsx:162-165]().

Sources: [dashboard/src/hooks/useDashboardPushToast.tsx:42-199]()

---

# Page: Agent Management UI

# Agent Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/publishedExperts.test.ts](dashboard/src/api/modules/publishedExperts.test.ts)
- [dashboard/src/components/CopyableResourceId.tsx](dashboard/src/components/CopyableResourceId.tsx)
- [dashboard/src/components/Markdown/index.tsx](dashboard/src/components/Markdown/index.tsx)
- [dashboard/src/components/MarkdownCopy/MarkdownCopy.tsx](dashboard/src/components/MarkdownCopy/MarkdownCopy.tsx)
- [dashboard/src/hooks/useAgentFormResources.ts](dashboard/src/hooks/useAgentFormResources.ts)
- [dashboard/src/pages/Admin/Storage/DockerEnvFooter.tsx](dashboard/src/pages/Admin/Storage/DockerEnvFooter.tsx)
- [dashboard/src/pages/Admin/Users/SsoPanel.tsx](dashboard/src/pages/Admin/Users/SsoPanel.tsx)
- [dashboard/src/pages/Agent/ACP/components/ACPCard.tsx](dashboard/src/pages/Agent/ACP/components/ACPCard.tsx)
- [dashboard/src/pages/Agent/ACP/index.module.less](dashboard/src/pages/Agent/ACP/index.module.less)
- [dashboard/src/pages/Agent/ACP/index.tsx](dashboard/src/pages/Agent/ACP/index.tsx)
- [dashboard/src/pages/Agent/Personalization/hooks/useFileEditor.ts](dashboard/src/pages/Agent/Personalization/hooks/useFileEditor.ts)
- [dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.module.less](dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.module.less)
- [dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.tsx](dashboard/src/pages/Chat/components/MemoryMaintenanceBanner.tsx)
- [dashboard/src/pages/Chat/hooks/useMemoryMaintenance.ts](dashboard/src/pages/Chat/hooks/useMemoryMaintenance.ts)
- [dashboard/src/pages/Experts/components/AgentBackendFields.tsx](dashboard/src/pages/Experts/components/AgentBackendFields.tsx)
- [dashboard/src/pages/Experts/components/AgentCard.tsx](dashboard/src/pages/Experts/components/AgentCard.tsx)
- [dashboard/src/pages/Experts/components/AgentExpertsTable.tsx](dashboard/src/pages/Experts/components/AgentExpertsTable.tsx)
- [dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx](dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx)
- [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx](dashboard/src/pages/Experts/components/EditAgentDrawer.tsx)
- [dashboard/src/pages/Experts/components/ExpertCard.tsx](dashboard/src/pages/Experts/components/ExpertCard.tsx)
- [dashboard/src/pages/Experts/components/PublishTemplateButton.tsx](dashboard/src/pages/Experts/components/PublishTemplateButton.tsx)
- [dashboard/src/pages/Experts/components/PublishedExpertCard.tsx](dashboard/src/pages/Experts/components/PublishedExpertCard.tsx)
- [dashboard/src/pages/Experts/components/RootDirSelect.tsx](dashboard/src/pages/Experts/components/RootDirSelect.tsx)
- [dashboard/src/pages/Experts/components/agentBackendForm.skillPackages.test.ts](dashboard/src/pages/Experts/components/agentBackendForm.skillPackages.test.ts)
- [dashboard/src/pages/Experts/components/agentBackendForm.ts](dashboard/src/pages/Experts/components/agentBackendForm.ts)
- [dashboard/src/pages/Experts/index.module.less](dashboard/src/pages/Experts/index.module.less)
- [dashboard/src/utils/toolMediaBlocks.test.ts](dashboard/src/utils/toolMediaBlocks.test.ts)
- [dashboard/src/utils/toolMediaBlocks.ts](dashboard/src/utils/toolMediaBlocks.ts)
- [src/octop/api/openapi_meta.py](src/octop/api/openapi_meta.py)
- [src/octop/api/routers/acp.py](src/octop/api/routers/acp.py)
- [src/octop/api/routers/agents.py](src/octop/api/routers/agents.py)
- [src/octop/api/routers/experts.py](src/octop/api/routers/experts.py)
- [src/octop/api/routers/filesystem.py](src/octop/api/routers/filesystem.py)
- [src/octop/infra/agents/experts/market_creation.py](src/octop/infra/agents/experts/market_creation.py)
- [src/octop/infra/agents/experts/publish.py](src/octop/infra/agents/experts/publish.py)
- [src/octop/infra/agents/experts/published_creation.py](src/octop/infra/agents/experts/published_creation.py)
- [src/octop/infra/utils/host_dirs.py](src/octop/infra/utils/host_dirs.py)
- [tests/integration/test_acp_api.py](tests/integration/test_acp_api.py)
- [tests/integration/test_filesystem_api.py](tests/integration/test_filesystem_api.py)
- [tests/integration/test_published_experts.py](tests/integration/test_published_experts.py)
- [tests/unit/agents/test_agent_avatar.py](tests/unit/agents/test_agent_avatar.py)
- [tests/unit/agents/test_expert_publish_snapshot.py](tests/unit/agents/test_expert_publish_snapshot.py)
- [tests/unit/infra/utils/test_host_dirs.py](tests/unit/infra/utils/test_host_dirs.py)

</details>



The Agent Management UI in Octop provides a centralized interface for discovering, creating, and configuring agents. It bridges the gap between high-level "Expert" templates and the low-level technical configuration required for the agent runtime.

## Experts Page Overview

The Experts page (Agents Management Centre) is organized into three primary tabs, each serving a distinct part of the agent lifecycle: **My Experts** (`AgentExpertsTable`), **Expert Library** (local built-in templates), and **Expert Market** (remote SkillHub marketplace).

Sources: `dashboard/src/pages/Experts/index.module.less:1-5`(), `dashboard/src/pages/Experts/index.tsx:45-46`()

### Data Flow: Expert Market to Agent Instance

The `ExpertMarketTab` facilitates the installation of remote experts. When a user selects an expert from the market, the frontend communicates with the `expertMarketApi` to trigger a backend installation.

1.  **Discovery**: `ExpertMarketTab` calls `expertMarketApi.list()` to fetch available experts from the remote SkillHub [dashboard/src/pages/Experts/components/ExpertMarketTab.tsx:85-91]().
2.  **Installation**: `createMarketExpert` calls `expertMarketApi.install(slug)` [dashboard/src/pages/Experts/components/ExpertMarketTab.tsx:137-142]().
3.  **Success**: Upon installation, the backend returns an `agent_id`. The UI then triggers the `onCreated` callback to refresh the local agent list [dashboard/src/pages/Experts/components/ExpertMarketTab.tsx:154-155]().

Sources: `dashboard/src/pages/Experts/components/ExpertMarketTab.tsx:85-155`()

## Agent Creation & Editing

Agent configuration is handled primarily through two drawer components: `CreateFromExpertDrawer` for new instances and `EditAgentDrawer` for existing ones.

### CreateFromExpertDrawer
This component initializes a new agent from a template. It fetches the expert's file contents (such as `SOUL.md` or `IDENTITY.md`) to preview the agent's persona before creation [dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx:177-183](). It also uses `useAgentFormResources` to load available models and backends [dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx:133-134]().

### EditAgentDrawer
The `EditAgentDrawer` provides full access to an agent's runtime parameters and workspace. It utilizes the `useAgentFormResources` hook to populate available LLM models and storage backends [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:156-157]().

**Key Functions:**
*   `fetchConfigMdFiles`: Retrieves configuration Markdown files from the agent's workspace for editing [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:220-221]().
*   `handleSave`: Submits a `PATCH` request to `/agents/{id}` with the updated `backend` spec and model overrides [dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:300-301]().

Sources: `dashboard/src/pages/Experts/components/CreateFromExpertDrawer.tsx:45-183]`, `dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:94-301`()

## Backend Configuration Space

The "Backend" of an agent defines how it interacts with the host filesystem and which storage drivers it uses. This is managed via `AgentBackendFields`.

### AgentBackendFields & RootDirSelect
These components allow users to configure the `BackendWorkspace`. A critical feature is the `RootDirSelect`, which allows the user to define the base directory for the agent's file operations.

**Path Probing Logic:**
Before saving a configuration that involves a local directory, the UI performs a "probe" to ensure the path is accessible and valid.
1.  `shouldProbeRootDir` determines if the selected backend requires a path check [dashboard/src/pages/Experts/components/agentBackendForm.ts:40]().
2.  `probeRootDir(path)` calls the backend API to verify the directory [dashboard/src/pages/Experts/components/agentBackendForm.ts:38](). The backend API endpoint is `/api/filesystem/probe` [src/octop/api/routers/filesystem.py:30-31]().
3.  `validatePathMappings` ensures that composite backend mappings do not have conflicting or empty paths [dashboard/src/pages/Experts/components/agentBackendForm.ts:41]().

Sources: `dashboard/src/pages/Experts/components/AgentBackendFields.tsx:1-5`(), `dashboard/src/pages/Experts/components/RootDirSelect.tsx:1-5`(), `dashboard/src/pages/Experts/components/agentBackendForm.ts:38-41`(), `src/octop/api/routers/filesystem.py:30-31`()

## Implementation Diagrams

### Agent Configuration Data Flow
This diagram illustrates how user input in the UI is transformed into the `HarnessAgentConfig` used by the Python backend, bridging Natural Language Space with Code Entity Space.

```mermaid
graph TD
    subgraph "UI Space (React)"
        A["EditAgentDrawer"] --> B["AgentBackendFields"]
        B --> C["buildBackendSpec()"]
        A --> D["defaultModelFromForm()"]
        A --> E["buildAgentRuntimeRequest()"]
    end

    subgraph "API Space (FastAPI)"
        F["POST /api/agents/from-expert/{id}"]
        G["PATCH /api/agents/{id}"]
    end

    subgraph "Logic Space (Python)"
        H["AgentManager.create()"]
        I["AgentManager.update()"]
        J["HarnessAgentConfig"]
        K["BackendWorkspace"]
    end

    C -- "backend: JSON Spec" --> F
    C -- "backend: JSON Spec" --> G
    D -- "default_model" --> F
    D -- "default_model" --> G
    E -- "runtime_config" --> F
    E -- "runtime_config" --> G
    F --> H
    G --> I
    H --> J
    I --> J
    J --> K
```
Sources: `dashboard/src/pages/Experts/components/agentBackendForm.ts:35-43`(), `dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:177-192`(), `src/octop/api/routers/experts.py:76-84`(), `src/octop/api/routers/agents.py:100-108`()

### Expert Installation Sequence
This diagram maps the transition from the Natural Language descriptions in the Expert Market to the Code Entities in the Octop runtime.

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant M as ExpertMarketTab
    participant C as CreateFromExpertDrawer
    participant FE as FastAPI Experts Router
    participant AM as AgentManager (Python)

    U->>M: Select "Expert Market" tab
    M->>FE: GET /api/experts/hub (browse_skillsets)
    FE-->>M: List of SkillHubMarketExpert
    U->>M: Click "Create" on a market expert
    M->>C: Open CreateFromExpertDrawer (source: market expert)
    C->>FE: POST /api/experts/hub/{slug}/install (create_agent_from_skillhub_skillset)
    FE->>AM: AgentManager.create_agent_from_skillhub_skillset()
    AM->>AM: Initialize Workspace (SOUL.md, IDENTITY.md, etc.)
    AM-->>FE: Return AgentRow (agent_id)
    FE-->>C: 201 Created {agent_id, name}
    C->>U: Show Success & Update Agent List
```
Sources: `dashboard/src/pages/Experts/components/ExpertMarketTab.tsx:137-154`(), `src/octop/api/routers/experts.py:8-9`(), `src/octop/api/routers/experts.py:35-36`(), `src/octop/infra/agents/experts/market_creation.py:10-11`()

## Technical Reference: Backend Spec Fields

The `AgentBackendFields` component constructs a `backend` string or object that the `AgentManager` parses.

| Field | Code Symbol | Description |
| :--- | :--- | :--- |
| **Backend Choice** | `backend_choice` | Selects between `local`, `docker`, `s3`, or `composite`. |
| **Root Directory** | `root_dir` | The absolute path on the host or volume mount point. |
| **Composite Default**| `composite_default`| The fallback backend for a `composite` configuration. |
| **Path Mappings** | `pathMappings` | An array of `{path, backend}` objects for routing specific subdirectories to different storage. |

Sources: `dashboard/src/pages/Experts/components/agentBackendForm.ts:35-43`(), `dashboard/src/pages/Experts/components/EditAgentDrawer.tsx:84-91`()

---

# Page: Control Center

# Control Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/update.ts](dashboard/src/api/modules/update.ts)
- [dashboard/src/pages/Agent/Memory/Overview.module.less](dashboard/src/pages/Agent/Memory/Overview.module.less)
- [dashboard/src/pages/Agent/Memory/index.module.less](dashboard/src/pages/Agent/Memory/index.module.less)
- [dashboard/src/pages/Control/CronJobs/components/columns.tsx](dashboard/src/pages/Control/CronJobs/components/columns.tsx)
- [dashboard/src/pages/Control/CronJobs/index.module.less](dashboard/src/pages/Control/CronJobs/index.module.less)
- [dashboard/src/pages/Control/CronJobs/index.tsx](dashboard/src/pages/Control/CronJobs/index.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.test.tsx)
- [dashboard/src/pages/Control/TokenUsage/UsageStats.tsx](dashboard/src/pages/Control/TokenUsage/UsageStats.tsx)
- [dashboard/src/pages/Control/TokenUsage/index.module.less](dashboard/src/pages/Control/TokenUsage/index.module.less)
- [dashboard/src/pages/Control/TokenUsage/index.tsx](dashboard/src/pages/Control/TokenUsage/index.tsx)
- [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.module.less](dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.module.less)
- [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx](dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx)
- [dashboard/src/pages/Settings/AdvancedSettings/index.tsx](dashboard/src/pages/Settings/AdvancedSettings/index.tsx)
- [dashboard/src/pages/Settings/SearchConfig/index.module.less](dashboard/src/pages/Settings/SearchConfig/index.module.less)
- [dashboard/src/pages/Settings/SearchConfig/index.test.tsx](dashboard/src/pages/Settings/SearchConfig/index.test.tsx)
- [dashboard/src/pages/Settings/SearchConfig/index.tsx](dashboard/src/pages/Settings/SearchConfig/index.tsx)
- [dashboard/src/pages/Settings/Voice/index.module.less](dashboard/src/pages/Settings/Voice/index.module.less)
- [desktop/package-dev.sh](desktop/package-dev.sh)
- [src/octop/api/routers/update.py](src/octop/api/routers/update.py)
- [src/octop/cli/commands/update.py](src/octop/cli/commands/update.py)
- [tests/integration/test_update_api.py](tests/integration/test_update_api.py)
- [tests/unit/api/test_update_router.py](tests/unit/api/test_update_router.py)

</details>



The Control Center serves as the administrative and operational control plane for Octop. It aggregates background task orchestration, external communication bridges, resource analytics (Token Usage), interactive shell terminals (Terminal AI+), self-update management, and auxiliary configuration panels (Search, Voice, and Advanced Settings).

---

## 1. Cron Jobs

The Cron Jobs subsystem schedules recurring prompts or agent tasks, executing them via `CronManager` and exposing them through the FastAPI router [src/octop/api/routers/cron.py:17]().

### Data Flow and Scheduling
When a job is created, the system validates its trigger via `build_trigger` [src/octop/api/routers/cron.py:13](). Jobs can be filtered or executed immediately:
1.  **Listing**: `list_cron` returns all configured jobs for an active agent [src/octop/api/routers/cron.py:53-65]().
2.  **Immediate Execution**: `run_now` triggers an asynchronous execution bypassing the scheduled timer [src/octop/api/routers/cron.py:151-164]().
3.  **Persistence**: Job records maintain execution state including `last_run_at`, `last_status`, and `last_error` [dashboard/src/pages/Control/CronJobs/components/CronJobCard.tsx:63-69]().

### UI Components
*   **CronJobsPage**: The main dashboard container managing job lifecycles (create, edit, delete, toggle) [dashboard/src/pages/Control/CronJobs/index.tsx:118-246]().
*   **CronJobCard**: Card representation showing status, schedule, and execution output [dashboard/src/pages/Control/CronJobs/components/CronJobCard.tsx:40-91]().
*   **JobDetailDrawer**: Provides advanced configuration inspection, distinguishing between `text` and `agent` task types and dispatch channels [dashboard/src/pages/Control/CronJobs/components/JobDetailDrawer.tsx:33-95]().

### Cron Architecture Diagram
```mermaid
graph TD
    UI["CronJobsPage"] --> Card["CronJobCard"]
    UI --> Drawer["JobDetailDrawer"]
    UI --> Hook["useCronJobs"]
    Hook -- "GET /api/agents/{id}/cron" --> List["list_cron"]
    Hook -- "POST /api/.../run-now" --> Run["run_now"]
    List --> Mgr["CronManager"]
    Run --> Mgr
    Mgr --> DB[("SQLite Cron Table")]
    Mgr -.-> Spec["CronCreateSpec"]
    List -.-> Output["CronJobSpecOutput"]
```
Sources: [dashboard/src/pages/Control/CronJobs/index.tsx:124-135](), [src/octop/api/routers/cron.py:53-90](), [dashboard/src/pages/Control/CronJobs/components/CronJobCard.tsx:12-25]()

---

## 2. Channels

Channels bridge Octop agents with external Instant Messaging (IM) platforms, routing chat sessions to target platforms.

### Configuration Logic
The frontend resolves communication channels via `session_key` metadata. The helper `channelFromSessionKey` extracts the platform identifier (e.g., `wechat`, `slack`, `feishu`) from a colon-delimited string [dashboard/src/pages/Control/CronJobs/cronDisplay.ts:5-8]().

The `ChannelDrawer` component handles creation and editing across platforms (`ChannelKey`) such as `qq`, `wecom`, `weixin`, `feishu`, and `yuanbao` [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx:86-92](). Fields are dynamically rendered using `CHANNEL_FIELDS` [dashboard/src/pages/Agent/Channels/components/constants.ts:137-148]().

Response delivery is governed by `response_mode`, supporting either `"invoke"` (one-shot final response) or `"stream"` (streaming incremental chunks) [src/octop/infra/gateway/process/response_mode.py:17](). `normalize_channel_response_mode` validates the mode, defaulting external IM channels to `"invoke"` [src/octop/infra/gateway/process/response_mode.py:22-26](). Streamed turns are collapsed into a single output via `collapse_to_invoke_response` when `"invoke"` is active [src/octop/infra/gateway/process/response_mode.py:29-95]().

### Channel Configuration Flow
```mermaid
graph TD
    Panel["ChannelsPanel"] --> Card["ChannelCard"]
    Card --> Drawer["ChannelDrawer"]
    Drawer --> Form["Antd Form"]
    Form -- "Form Values" --> Config["configFromFormValues"]
    Config -- "API Request" --> API["channelApi.create / update"]
    API --> Factory["ChannelFactory"]
    Factory --> Bridge["Channel IM Bridge"]
    Drawer -.-> Val["normalizeChannelFieldValue"]
    Drawer -.-> QQ["normalizeQqGroupContextConfig"]
    Config -.-> Mode["normalize_channel_response_mode"]
    Factory -.-> Proc["processor_for_response_mode"]
    Proc -.-> Collapse["collapse_to_invoke_response"]
```
Sources: [dashboard/src/pages/Control/CronJobs/cronDisplay.ts:5-8](), [dashboard/src/pages/Agent/Channels/components/ChannelDrawer.tsx:133-152](), [src/octop/infra/gateway/process/response_mode.py:17-95]()

---

## 3. Subagents & Agent Management Control

Subagents represent specialized auxiliary agents managed within the system architecture. While configured and monitored via the Agent Management system (Section 5.2), their administrative lifecycle and access control are linked to user permissions and roles managed in `AdminUsersPage` [dashboard/src/pages/Admin/Users/index.tsx:32-58]().

Sources: [dashboard/src/pages/Admin/Users/index.tsx:32-58]()

---

## 4. Token Usage

The Token Usage dashboard provides account-level analytics on LLM resource consumption across multiple dimensions (day, expert/agent, and model).

### UI Components and Data Flow
The `TokenUsage` page component fetches summary and granular statistics from backend endpoints (`GET /api/usage/summary`) [dashboard/src/pages/Control/TokenUsage/index.tsx:10-34]().
*   **Segmented Views**: Users toggle between `summary`, `by_day`, `by_agent`, and `by_model` using an Ant Design `Segmented` control [dashboard/src/pages/Control/TokenUsage/index.tsx:63]().
*   **Visualizations**:
    *   **Summary View**: Renders total token metrics, turns, average per-turn consumption, and input/output distribution pie charts [dashboard/src/pages/Control/TokenUsage/index.tsx:300-303]().
    *   **Dimension Views**: Composed via `UsageBarChart` [dashboard/src/pages/Control/TokenUsage/index.tsx:129-212]() alongside sortable tables displaying stacked metrics (`UsageBucket`).

### Token Usage Architecture
```mermaid
graph TD
    Page["TokenUsage Page"] --> Seg["Segmented ViewMode"]
    Page --> Sel["Time Window / User Select"]
    Page --> Summary["Summary View Cards"]
    Page --> Trend["DailyTrendCharts"]
    Page --> Bar["UsageBarChart"]
    Page --> Table["Sortable Dimension Table"]
    
    Sel -- "GET /api/usage/summary" --> API["Usage API Endpoint"]
    API --> Store["UsageSummary & UsageBucket Data"]
    Store --> Summary
    Store --> Trend
    Store --> Bar
    Store --> Table
```
Sources: [dashboard/src/pages/Control/TokenUsage/index.tsx:10-303]()

---

## 5. Terminal AI+ (PTY)

Terminal AI+ provides a web-based Pseudo-Terminal (PTY) interface allowing agents and operators to interact directly with host system shells.

### Implementation Details
*   **WebSocket PTY Stream**: Real-time terminal I/O is channeled through dedicated WebSocket endpoints.
*   **Environment Injection**: Injects custom shell environment overrides such as `ZDOTDIR` to adapt shell behavior for autonomous AI execution.
*   **Fan-out Pump**: Broadcasts terminal stream data concurrently to multiple connected UI clients and audit loggers.

### Terminal Data Flow
```mermaid
sequenceDiagram
    participant UI as "Terminal UI (Xterm.js)"
    participant WS as "WebSocket Router"
    participant PTY as "_PtySession (Backend)"
    participant SH as "Shell Process"

    UI->>WS: User Input / Command
    WS->>PTY: write(input)
    PTY->>SH: stdin.write()
    SH->>PTY: stdout / stderr
    PTY->>WS: fan_out_pump()
    WS->>UI: Terminal Output / ANSI Stream
```
Sources: Architecture description based on Terminal PTY subsystem specifications.

---

## 6. Update Settings & Self-Update Control Plane

The update control plane allows administrators to inspect release versions, configure stable-only update channels, and execute automated upgrades directly from the dashboard or CLI.

### Backend Implementation (`update.py`)
Managed primarily through `src/octop/api/routers/update.py`, endpoints interact with PyPI metadata and local package management:
*   **Status & Caching**: `GET /update/status` returns local versus remote versions, checking cache TTL and utilizing `_build_status` and `_channel_latest` to filter out pre-releases when `stable_only` is enabled [src/octop/api/routers/update.py:74-191]().
*   **Upgrade Tasks**: `POST /update/upgrade` spawns background tasks monitored by progress tracking stores [src/octop/api/routers/update.py:12-23]().
*   **Service Restarts & WAL Checkpointing**: `POST /update/restart` handles service reboots via `ServiceRuntime`. For desktop processes, a regression fix (#800) explicitly executes `PRAGMA wal_checkpoint(TRUNCATE)` on SQLite pools before invoking `os.execv()` to prevent uncommitted WAL corruption [src/octop/api/routers/update.py:37-43](), [tests/unit/api/test_update_router.py:159-212]().

### Frontend UpdateConfig Component
The `UpdateConfig` panel (`UpdateConfig.tsx`) presents upgrade instructions across platforms (CLI, Pip, Docker, Source, and Service Restart) alongside live upgrade progress indicators and changelog rendering via Markdown components [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx:29-160]().

### Update Control Flow
```mermaid
graph TD
    UI["UpdateConfig.tsx"] -- "GET /update/status" --> Router["update.py Router"]
    Router -- "Check TTL & Cache" --> Store["update_store.py"]
    Router -- "Fetch PyPI Meta" --> PyPI["self_update.py"]
    UI -- "POST /update/upgrade" --> Task["create_task() Upgrade"]
    Task -- "Background Run" --> Upgrader["run_upgrade()"]
    UI -- "POST /update/restart" --> Restart["restart_service_endpoint"]
    Restart --> Runtime["ServiceRuntime / Desktop WAL Checkpoint"]
```
Sources: [src/octop/api/routers/update.py:1-211](), [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx:1-160](), [tests/unit/api/test_update_router.py:159-212]()

---

## 7. Search, Voice & Advanced Settings Panels

The Control Center also houses specialized configuration drawers and panels for external service integrations:
*   **Search Configuration (`SearchConfig`)**: Allows configuring external web search providers (Tavily, Brave Search, Google Search, and Kimi/Moonshot) by managing required API keys (`TAVILY_API_KEY`, `BRAVE_API_KEY`, `GOOGLE_API_KEY`, `MOONSHOT_API_KEY`, `GOOGLE_CSE_ID`) in environment stores, supporting direct connection probing (`api.testSearch`) and key revocation [dashboard/src/pages/Settings/SearchConfig/index.tsx:31-184]().
*   **Voice Settings Panel**: Manages STT/TTS provider integrations, voice recognition models, and server-side speech fallbacks.
*   **Advanced Settings Panels**: Bundles environment variable overrides, system preferences, and workspace configuration parameters.

### Search Provider Integration Flow
```mermaid
graph TD
    SearchUI["SearchConfig Page"] --> ProvList["SEARCH_PROVIDERS (Tavily, Brave, Google, Kimi)"]
    ProvList --> Drawer["ConfigureDrawer"]
    Drawer --> Form["Form Input (API Keys)"]
    Form -- "Batch Save" --> EnvAPI["envsApi.batchSaveEnvs"]
    Form -- "Probe Connection" --> TestAPI["api.testSearch"]
    Drawer -- "Delete / Revoke" --> DeleteEnv["envsApi.deleteEnv"]
```
Sources: [dashboard/src/pages/Settings/SearchConfig/index.tsx:31-184]()

---

# Page: Remote Environments

# Remote Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/browser.ts](dashboard/src/api/modules/browser.ts)
- [dashboard/src/components/StreamSetupGuide/StreamSetupGuide.module.less](dashboard/src/components/StreamSetupGuide/StreamSetupGuide.module.less)
- [dashboard/src/components/StreamSetupGuide/StreamSetupGuide.tsx](dashboard/src/components/StreamSetupGuide/StreamSetupGuide.tsx)
- [dashboard/src/pages/Control/RemoteAndroid/RemotePhoneIdleGuide.tsx](dashboard/src/pages/Control/RemoteAndroid/RemotePhoneIdleGuide.tsx)
- [dashboard/src/pages/Control/RemoteAndroid/index.tsx](dashboard/src/pages/Control/RemoteAndroid/index.tsx)
- [dashboard/src/pages/Control/RemoteBrowser/index.module.less](dashboard/src/pages/Control/RemoteBrowser/index.module.less)
- [dashboard/src/pages/Control/RemoteBrowser/index.tsx](dashboard/src/pages/Control/RemoteBrowser/index.tsx)
- [dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.module.less](dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.module.less)
- [dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.tsx](dashboard/src/pages/Control/RemoteDesktop/DesktopPanel.tsx)
- [dashboard/src/pages/KnowledgeBases/index.module.less](dashboard/src/pages/KnowledgeBases/index.module.less)
- [dashboard/src/pages/KnowledgeBases/index.tsx](dashboard/src/pages/KnowledgeBases/index.tsx)
- [dashboard/src/pages/SkillPackages/index.module.less](dashboard/src/pages/SkillPackages/index.module.less)
- [dashboard/src/pages/SkillPackages/index.tsx](dashboard/src/pages/SkillPackages/index.tsx)
- [src/octop/api/routers/browser/harness.py](src/octop/api/routers/browser/harness.py)
- [src/octop/infra/browser/setup.py](src/octop/infra/browser/setup.py)
- [src/octop/infra/desktop/scripts/linux/v1.0/install.sh](src/octop/infra/desktop/scripts/linux/v1.0/install.sh)
- [src/octop/infra/desktop/setup.py](src/octop/infra/desktop/setup.py)
- [src/octop/infra/mobile/docker_install.py](src/octop/infra/mobile/docker_install.py)
- [src/octop/infra/mobile/scripts/linux/v1.0/install-docker.sh](src/octop/infra/mobile/scripts/linux/v1.0/install-docker.sh)
- [src/octop/infra/mobile/setup.py](src/octop/infra/mobile/setup.py)
- [src/octop/infra/utils/browser_media.py](src/octop/infra/utils/browser_media.py)
- [tests/integration/test_browser_api.py](tests/integration/test_browser_api.py)
- [tests/unit/api/test_harness_tabs.py](tests/unit/api/test_harness_tabs.py)
- [tests/unit/browser/test_browser_setup.py](tests/unit/browser/test_browser_setup.py)
- [tests/unit/desktop/test_setup.py](tests/unit/desktop/test_setup.py)
- [tests/unit/i18n/test_desktop.py](tests/unit/i18n/test_desktop.py)
- [tests/unit/mobile/test_docker_install.py](tests/unit/mobile/test_docker_install.py)

</details>



Remote Environments provide high-fidelity interaction layers for non-textual and device-specific tasks. Octop supports three primary remote environments: **Browser AI+**, which leverages Playwright and the Chrome DevTools Protocol (CDP) for web automation; **Remote Desktop**, which provides a full VNC-based XFCE Linux desktop or native macOS screen capture for GUI-based operations; and **Remote Android**, which runs a Docker-based virtual phone container with automated host runtime provisioning.

## Browser AI+

Browser AI+ is an interactive web automation environment built on the `harness-browser` runtime. It allows Agents and users to interact with a persistent Chromium instance via a WebSocket-based streaming interface.

### Architecture and Data Flow

The browser environment operates by establishing a persistent session where frames are pushed from the backend to the frontend over a dedicated WebSocket route.

1.  **Session Management**: Sessions are managed by the `harness-browser` runtime, supporting persistent profiles (e.g., `user-<id>`) to maintain login states and cookies [dashboard/src/pages/Control/RemoteBrowser/index.tsx:168-182](), [src/octop/api/routers/browser/harness.py:65-75](). The `resolve_harness_session` function handles creation, retrieval, and health-checking, ensuring that dead or stale sessions are evicted and replaced [src/octop/api/routers/browser/harness.py:65-121]().
2.  **Streaming**: Unlike traditional screenshot polling, Browser AI+ uses `useBrowserStream` to connect to `/browser-stream/ws`. Real-time frames and tab metadata are pushed to the `BrowserViewer` component [dashboard/src/pages/Control/RemoteBrowser/index.tsx:7-8]().
3.  **Interaction**: User clicks and keypresses on the frontend `canvas` are captured and sent back through the WebSocket as CDP commands [dashboard/src/pages/Control/RemoteBrowser/index.tsx:45-47]().
4.  **Control Handoff**: The `_CONTROL_OWNERS` dictionary tracks whether the agent or a user has control of the browser session, allowing seamless input switching that survives dashboard reloads [src/octop/api/routers/browser/harness.py:26-30]().

### Skill Recording
The environment includes a "Skill Recording" mode. When active, user interactions (clicks, navigations) are captured to generate automation scripts that can be delegated to an Agent [dashboard/src/pages/Control/RemoteBrowser/index.tsx:43-44]().

### Browser System Components
| Entity | Role |
| :--- | :--- |
| `harness-browser` | Core runtime for CDP-based automation. |
| `BrowserViewer` | Frontend component for rendering the stream and capturing input [dashboard/src/pages/Control/RemoteBrowser/index.tsx:45-47](). |
| `useBrowserStream` | Hook managing the `/browser-stream/ws` WebSocket lifecycle [dashboard/src/pages/Control/RemoteBrowser/index.tsx:60-60](). |
| `browserApi` | Module for session lifecycle management (create, delete, list) [dashboard/src/pages/Control/RemoteBrowser/index.tsx:49-49](). |
| `resolve_harness_session` | Backend function to get or create a live `BrowserSession` [src/octop/api/routers/browser/harness.py:65-71](). |

Sources: [dashboard/src/pages/Control/RemoteBrowser/index.tsx:7-60](), [src/octop/api/routers/browser/harness.py:26-188]().

## Remote Desktop

Remote Desktop provides a graphical interface for interacting with the host operating system or a containerized virtual display.

### Linux Virtual Desktop (VNC/XFCE)
For headless Linux servers, Octop provides an automated installation script that sets up a full desktop stack:
*   **Xvnc (TigerVNC)**: The X server and VNC provider [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:145-145](). The script detects the appropriate `Xvnc` binary and its arguments for `localhost` binding [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:92-122]().
*   **Openbox/XFCE**: Window management and desktop environment (panel, terminal, file manager) [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:147-148](). The installation includes `xfce4-panel`, `xfce4-terminal`, `xfdesktop4`, and other XFCE components [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:162-165]().
*   **Systemd Integration**: Services are managed as `octop-desktop-xvnc`, `octop-desktop-openbox`, and `octop-desktop-session` [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:33-35]().
*   **Python Dependencies**: Handles the installation of Python build dependencies (`python3-dev` or `python3-devel`) to ensure `mss` and `pynput` compile correctly [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:135-154]().

### macOS Support
On macOS, the system uses native screen recording and accessibility APIs to capture the physical screen and inject input [dashboard/src/pages/Control/RemoteDesktop/index.tsx:103](). The status model includes `permissions_needed` flags for screen recording or accessibility access [dashboard/src/pages/Control/RemoteDesktop/index.tsx:39-40]().

### Input Injection
Input is handled by the `InputInjector` class, which abstracts platform differences:
*   **Linux**: Uses `xdotool` for command-line based input injection into the X11 display.
*   **Generic/macOS**: Uses the `pynput` library to control system-level mouse and keyboard.

### Implementation Diagram: Desktop Lifecycle

Title: Remote Desktop Lifecycle and Input Flow
```mermaid
graph TD
    subgraph "Frontend_React"
        A["RemoteDesktopPage"] --> B["useDesktopStream"]
        A --> C["useDesktopCanvasInteraction"]
    end

    subgraph "Backend_FastAPI"
        B -- "WS: /desktop-stream/ws" --> D["DesktopStreamHandler"]
        D --> E["Capture_Loop_MSS_OpenCV"]
        C -- "Input_Events" --> F["InputInjector"]
    end

    subgraph "OS_Layer"
        F --> G{"Platform?"}
        G -- "Linux_Virtual" --> H["xdotool"]
        G -- "macOS_Host" --> I["pynput"]
        H --> J["Xvnc_Display"]
        I --> K["Native_HID"]
    end
```
Sources: [dashboard/src/pages/Control/RemoteDesktop/index.tsx:43-53](), [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:33-35](), [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:92-122](), [src/octop/infra/desktop/scripts/linux/v1.0/install.sh:135-165]().

## Remote Android

The Remote Android panel provides a Docker-based virtual smartphone environment allowing agents and users to interact with an Android runtime.

### Automatic Docker Installation & Latency Race
When the Android container host requires Docker, Octop uses an automated setup utility (`octop.infra.mobile.docker_install`) that avoids static region checks:
*   **Latency Race**: It measures connection delays across official and mirror sources (such as `download.docker.com`, Aliyun, Tencent, 163, and Cernet mirrors) via `select_download_source()`, picking the fastest reachable source dynamically [src/octop/infra/mobile/docker_install.py:32-38], [src/octop/infra/mobile/docker_install.py:136-152]().
*   **Vendored Install Script**: Installs via a vendored copy of the official get.docker.com script (`scripts/linux/v1.0/install-docker.sh`), ensuring OS mappings (such as TencentOS or OpenCloudOS releasever mapping) succeed without piping raw network streams directly into shell execution [src/octop/infra/mobile/docker_install.py:7-10]().
*   **Registry Mirror Probing**: Probes Tencent Cloud mirror reachability (`mirror.ccs.tencentyun.com`) on fresh installs, merging `/etc/docker/daemon.json` entries safely while backing up existing configurations [src/octop/infra/mobile/docker_install.py:11-13](), [tests/unit/mobile/test_docker_install.py:89-98]().

Sources: [src/octop/infra/mobile/docker_install.py:1-188](), [tests/unit/mobile/test_docker_install.py:1-195]().

## StreamEdgeControls & Setup Probes

The `StreamEdgeControls` component provides a unified "Quiet HUD" (Heads-Up Display) for remote streams, appearing when the user hovers near the top edge of the viewport [dashboard/src/components/StreamEdgeControls/StreamEdgeControls.module.less:2-10]().

### Probes and Environment Setup
Before activating remote environments, Octop performs backend capability checks:
*   **Browser Runtime**: `ensure_chrome_runtime_env()` sets up a private, writable `XDG_RUNTIME_DIR` under `/tmp` with mode `0700` to prevent permission denied errors on restricted hosts [src/octop/infra/browser/setup.py:63-79]().
*   **Profile Recovery**: `recover_stale_profile()` and `clear_profile_locks()` clear stale ProcessSingleton lock files (`SingletonLock`, `SingletonCookie`, `SingletonSocket`) or safely rotate corrupted profiles [tests/unit/browser/test_browser_setup.py:49-68](), [src/octop/infra/browser/setup.py:139-152]().
*   **Display Resolution**: `resolve_browser_display()` checks active X11 sockets (such as `:99` for Xvnc) to determine whether to launch Chromium in headed or headless mode [src/octop/infra/browser/setup.py:92-136]().

### Code Mapping: Browser & Desktop Entities

Title: Remote Browser and Desktop Entity Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["Browser_AI+"]
        NL2["Remote_Desktop"]
        NL3["Virtual_Display"]
        NL4["Browser_Profile_Management"]
    end

    subgraph "Code_Entity_Space"
        NL1 --> E1["harness_browser"]
        NL1 --> E2["useBrowserStream"]
        NL2 --> E3["InputInjector"]
        NL2 --> E4["DesktopStatusResponse"]
        NL3 --> E5["install.sh"]
        NL3 --> E6["octop_desktop_xvnc_service"]
        NL4 --> E7["ensure_profile_writable"]
        NL4 --> E8["clear_profile_locks"]
        NL4 --> E9["resolve_harness_session"]
    end
```
Sources: [src/octop/infra/desktop/setup.py:117-158](), [src/octop/infra/desktop/setup.py:203-240](), [dashboard/src/pages/Control/RemoteDesktop/index.tsx:48-103](), [src/octop/infra/browser/setup.py:38-127](), [src/octop/api/routers/browser/harness.py:65-71]().

### Code Mapping: Mobile & Docker Setup Entities

Title: Remote Android and Docker Setup Entity Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        AN1["Remote_Android_Panel"]
        AN2["Docker_Auto_Install"]
        AN3["Latency_Race_Selector"]
        AN4["Daemon_Configuration"]
    end

    subgraph "Code_Entity_Space"
        AN1 --> D1["install_mobile_stream"]
        AN2 --> D2["bundled_install_script"]
        AN3 --> D3["select_download_source"]
        AN4 --> D4["_merge_registry_mirror"]
    end
```
Sources: [src/octop/infra/mobile/docker_install.py:32-152](), [tests/unit/mobile/test_docker_install.py:82-105]().

---

# Page: CLI Reference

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

# Page: Service Management (systemd / launchd)

# Service Management (systemd / launchd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [src/octop/api/routers/terminal.py](src/octop/api/routers/terminal.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/setup/service.py](src/octop/infra/setup/service.py)
- [src/octop/infra/utils/posix_compat.py](src/octop/infra/utils/posix_compat.py)
- [src/octop/infra/utils/subprocess_io.py](src/octop/infra/utils/subprocess_io.py)
- [src/octop/infra/utils/subprocess_io_win.py](src/octop/infra/utils/subprocess_io_win.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [tests/unit/infra/setup/test_service.py](tests/unit/infra/setup/test_service.py)

</details>



Octop provides a robust service management subsystem designed to handle the lifecycle of the application as a background daemon on POSIX-compliant systems (Linux and macOS). This system abstracts the differences between `systemd` and `launchd`, providing a unified CLI interface for installation, health monitoring, and lifecycle control.

## Service Abstraction Layer

The service management logic is centered around the `ServiceRuntime` dataclass, which encapsulates the environment and configuration required to run Octop as a service.

### Key Data Structures

| Class | Purpose |
| :--- | :--- |
| `ServiceRuntime` | Holds service configuration: `mode` (systemd/launchd), `host`, `port`, `home` directory, `octop_bin` path, `run_as_user`, and `scope` (user/system). [src/octop/infra/setup/service.py:65-74]() |
| `ServiceStatus` | Represents the current state of a service, including installation status, activation state, and health check results. [src/octop/infra/setup/service.py:76-85]() |

### Service Scope and Escalation
Octop supports two operational scopes:
1.  **System Scope**: Installed in system-wide directories (e.g., `/etc/systemd/system` or `/Library/LaunchDaemons`). Requires `sudo` for installation and management. [src/octop/infra/setup/service.py:121-123]()
2.  **User Scope**: Installed in user-specific directories (e.g., `~/.config/systemd/user` or `~/Library/LaunchAgents`). Managed via `systemctl --user` or specific launchd gui domains without requiring root privileges. [src/octop/infra/setup/service.py:118-121]()

The scope is automatically inferred based on the effective UID of the caller: root defaults to `system`, while non-root defaults to `user`. [src/octop/infra/setup/service.py:104-116]()

**Sources:** [src/octop/infra/setup/service.py:65-140]()

---

## Implementation Flow

The following diagram illustrates the flow from a CLI command to the platform-specific service manager.

### Service Management Flow
```mermaid
graph TD
    subgraph "CLI Layer (octop service)"
        CMD["octop service start/stop"] --> BR["build_runtime()"]
        BR --> IS["install_service()"]
        IS --> SS["start_service()"]
    end

    subgraph "ServiceRuntime Abstraction"
        IS --> RT["ServiceRuntime"]
        RT --> MODE{"Mode?"}
    end

    subgraph "Platform Execution"
        MODE -- "systemd (Linux)" --> SD["_systemd_run()"]
        MODE -- "launchd (macOS)" --> LD["_run_cmd(launchctl)"]
        SD --> SCTL["systemctl daemon-reload"]
        LD --> LCTL["launchctl bootstrap"]
    end

    subgraph "Health Monitoring"
        SS --> PH["probe_health_with_retry()"]
        PH --> HTTP["GET /api/health"]
    end
```
**Sources:** [src/octop/infra/setup/service.py:1-200](), [tests/unit/infra/setup/test_service.py:144-192]()

---

## Configuration Generation

Octop dynamically generates service configuration files based on the `ServiceRuntime`.

### systemd Unit Generation
For Linux systems, `render_systemd_unit` creates a `.service` file. Key features include:
*   **Linger Support**: When installed in `user` scope, Octop enables `loginctl enable-linger` to ensure the service starts at boot without a user login session. [tests/unit/infra/setup/test_service.py:144-170]()
*   **Environment Injection**: Variables like `OCTOP_HOME`, `PATH`, and `OCTOP_SERVICE_MODE` are explicitly set in the `[Service]` section. [tests/unit/infra/setup/test_service.py:67-77]()
*   **User Handling**: If running in `system` scope, the `User=` directive is added to drop privileges to the target account. [tests/unit/infra/setup/test_service.py:79-87]()

### launchd Plist Generation
For macOS, `render_launchd_plist` generates a XML property list.
*   **Domain Targeting**: Uses modern `gui/$UID` targets for user agents and `system` for daemons. [src/octop/infra/setup/service.py:143-165]()
*   **KeepAlive**: Configured to ensure the process restarts automatically on failure.

**Sources:** [src/octop/infra/setup/service.py:143-165](), [tests/unit/infra/setup/test_service.py:67-119]()

---

## Health Probe Logic

After a start or restart command, Octop performs a health probe to verify the service is successfully accepting traffic.

1.  **Grace Period**: The system waits for `_STARTUP_GRACE_SECONDS` (default 5.0s) to allow the DB migrations and Agent loading to complete. [src/octop/infra/setup/service.py:38-42]()
2.  **Retry Loop**: `probe_health_with_retry` polls the health endpoint with an exponential backoff budget (default 10 attempts). [src/octop/infra/setup/service.py:47-50]()
3.  **Early Retry**: If the port is bound but the server returns an empty response (common during FastAPI startup), it uses a shorter `_EARLY_RETRY_DELAY_SECONDS` (0.5s). [src/octop/infra/setup/service.py:52-56]()

### Entity Mapping: Health Check
```mermaid
graph LR
    subgraph "Natural Language Space"
        H1["Wait for boot"]
        H2["Check HTTP Port"]
        H3["Report Failure"]
    end

    subgraph "Code Entity Space"
        H1 --> GRACE["_STARTUP_GRACE_SECONDS"]
        H2 --> PROBE["probe_health_with_retry()"]
        PROBE --> RE["requests.get('/api/health')"]
        H3 --> STATUS["ServiceStatus.health_ok = False"]
    end
```
**Sources:** [src/octop/infra/setup/service.py:38-56](), [tests/unit/infra/setup/test_service.py:121-143]()

---

## Cross-Platform POSIX Helpers

The service management system relies on `octop.infra.utils.posix_compat` to provide a unified API for low-level OS operations that are missing or different across platforms (especially when running mypy on Windows).

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `is_root()` | Checks if effective UID is 0. | Uses `os.geteuid` on POSIX. [src/octop/infra/utils/posix_compat.py:32-34]() |
| `chown()` | Changes file ownership. | Guarded wrapper for `os.chown`. [src/octop/infra/utils/posix_compat.py:36-41]() |
| `getpwnam()` | Resolves user info. | Imports `pwd` module dynamically. [src/octop/infra/utils/posix_compat.py:43-47]() |
| `setsid()` | Creates a new session. | Used for PTY and daemonization to isolate process groups. [src/octop/infra/utils/posix_compat.py:69-77]() |

**Sources:** [src/octop/infra/utils/posix_compat.py:1-118]()

---

# Page: Terminal & PTY Sessions

# Terminal & Pty Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/.npmrc](dashboard/.npmrc)
- [dashboard/package-lock.json](dashboard/package-lock.json)
- [dashboard/package.json](dashboard/package.json)
- [dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx](dashboard/src/pages/Chat/components/ScrollToBottomButton.tsx)
- [dashboard/src/sw-register.test.ts](dashboard/src/sw-register.test.ts)
- [dashboard/src/utils/copyText.test.ts](dashboard/src/utils/copyText.test.ts)
- [dashboard/src/utils/copyText.ts](dashboard/src/utils/copyText.ts)
- [docs/agent-backend-file-io.md](docs/agent-backend-file-io.md)
- [src/octop/api/routers/mobile/shell_ws.py](src/octop/api/routers/mobile/shell_ws.py)
- [src/octop/api/routers/terminal.py](src/octop/api/routers/terminal.py)
- [src/octop/infra/connectors/gateway/cli_install.py](src/octop/infra/connectors/gateway/cli_install.py)
- [src/octop/infra/setup/service.py](src/octop/infra/setup/service.py)
- [src/octop/infra/utils/posix_compat.py](src/octop/infra/utils/posix_compat.py)
- [src/octop/infra/utils/subprocess_io.py](src/octop/infra/utils/subprocess_io.py)
- [src/octop/infra/utils/subprocess_io_win.py](src/octop/infra/utils/subprocess_io_win.py)
- [tests/integration/test_bwrap_jail.py](tests/integration/test_bwrap_jail.py)
- [tests/unit/connectors/test_cli_install.py](tests/unit/connectors/test_cli_install.py)
- [tests/unit/infra/setup/test_service.py](tests/unit/infra/setup/test_service.py)

</details>



The Octop Terminal AI+ system provides a real-time, interactive pseudo-terminal (PTY) interface via WebSockets. It enables users to interact directly with an agent's workspace through a standard shell (such as `bash` or `zsh`) while preserving session state across network interruptions, client reconnections, and browser refreshes.

Sources: [src/octop/api/routers/terminal.py:1-46]()

## System Architecture

The terminal subsystem is structured around a fan-out execution model where a single PTY process is wrapped and governed by a `_PtySession` instance. Multiple WebSocket connections can attach concurrently to a single session, receiving identical terminal output broadcasts and feeding input bytes back into the master file descriptor.

### Data Flow: WebSocket to PTY

The following diagram bridges the natural language space to code entity space for terminal websocket routing and PTY management.

**Terminal Session Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserTerminalUI"]
        Shell["InteractiveShell (bash/zsh)"]
    end

    subgraph "Code Entity Space (src/octop/api/routers/terminal.py)"
        WS["WebSocketConnection"]
        Router["terminal_supported / terminal_ws"]
        Session["_PtySessionClass"]
        Registry["_sessions_dict"]
        Pump["_pump_outputTask"]
    end

    subgraph "OS / Subprocess Space"
        PTY["MasterFD (pty.openpty)"]
        Proc["subprocess.Popen (setsid)"]
    end

    User -- "JSON Text Frames" --> WS
    WS -- "token / agent_id" --> Router
    Router -- "Lookup/Create" --> Registry
    Registry -- "Owns" --> Session
    Session -- "os.write()" --> PTY
    PTY -- "Slave TTY" --> Proc
    Proc -- "Stdout/Stderr" --> PTY
    PTY -- "os.read()" --> Pump
    Pump -- "Fan-out Queues" --> WS
```
Sources: [src/octop/api/routers/terminal.py:1-46](), [src/octop/api/routers/terminal.py:190-220](), [src/octop/api/routers/terminal.py:448-470]()

---

## _PtySession Internals

The `_PtySession` class [src/octop/api/routers/terminal.py:190-220]() acts as the core coordinator for each active terminal lifecycle, managing state across several key internal components:

1. **Process Isolation**: Spawns the underlying shell using `subprocess.Popen` with `preexec_fn=os.setsid` to establish an independent process group. This prevents control signals (like `SIGINT`) from propagating back to the main Octop server process [src/octop/api/routers/terminal.py:42-45]().
2. **Scrollback Buffer**: Allocates a fixed-size raw byte ring buffer (`_MAX_SCROLLBACK_BYTES = 512KB`) that continually records terminal output, ensuring newly attached clients immediately receive historical context [src/octop/api/routers/terminal.py:82-82]().
3. **Fan-out Pump**: An asynchronous background task (`_pump_output`) that continuously reads from the PTY master file descriptor and broadcasts data frames into individual `asyncio.Queue` instances assigned to each connected client [src/octop/api/routers/terminal.py:273-306]().
4. **Detach Grace Period**: When the final client WebSocket disconnects, the session transitions into a detached state. It remains alive in memory for `_DETACH_GRACE_SECONDS` (300 seconds) to allow seamless reconnection before reaping the process group [src/octop/api/routers/terminal.py:86-86]().

Sources: [src/octop/api/routers/terminal.py:190-306](), [src/octop/api/routers/terminal.py:78-86]()

---

## PTY & Subprocess I/O

Octop isolates low-level operating system variations through a dedicated POSIX compatibility abstraction layer, allowing type checkers to run smoothly on Windows while supporting full PTY features on Linux and macOS.

### POSIX Compatibility

The `posix_compat.py` module wraps raw system calls required for terminal handling:

| Function | Implementation Detail | Source |
| :--- | :--- | :--- |
| `openpty()` | Invokes `pty.openpty()` to return master/slave file descriptors | [src/octop/infra/utils/posix_compat.py:107-111]() |
| `set_winsize()` | Applies `fcntl.ioctl` with `termios.TIOCSWINSZ` for dimensions | [src/octop/infra/utils/posix_compat.py:99-104]() |
| `read_available_posix()` | Sets `O_NONBLOCK` via `fcntl` for non-blocking stream reads | [src/octop/infra/utils/posix_compat.py:83-97]() |
| `setsid()` | Creates a new session and process group identifier | [src/octop/infra/utils/posix_compat.py:69-77]() |

### Cross-Platform I/O

For general non-PTY subprocess interactions (such as tool output streaming), Octop provides `read_available_bytes` [src/octop/infra/utils/subprocess_io.py:10-20](). On Windows environments, `subprocess_io_win.py` utilizes `kernel32.PeekNamedPipe` to achieve non-blocking pipe reads without locking the main event loop [src/octop/infra/utils/subprocess_io_win.py:13-26]().

Sources: [src/octop/infra/utils/posix_compat.py:1-118](), [src/octop/infra/utils/subprocess_io.py:10-20](), [src/octop/infra/utils/subprocess_io_win.py:1-26]()

---

## Shell Environment & ZDOTDIR Injection

To optimize terminal output rendering within the web dashboard, Octop customizes the environment variables and initialization files for spawned shell processes [src/octop/api/routers/terminal.py:177-187]().

### Zsh Optimization

When `zsh` is detected on the host system, Octop provisions a temporary `ZDOTDIR` directory [src/octop/api/routers/terminal.py:169-175]() containing an injected `.zshrc` script. This script:
1. Sources the user's base `${HOME}/.zshrc` profile [src/octop/api/routers/terminal.py:154-156]().
2. Unsets or disables problematic prompt flags like `PROMPT_SP`, `PROMPT_CR`, and clears `PROMPT_EOL_MARK` [src/octop/api/routers/terminal.py:157-166]().
3. Prevents stray trailing `%` escape characters from rendering in xterm.js when command output lacks a final newline.

Sources: [src/octop/api/routers/terminal.py:151-187]()

---

## Lifecycle & Cleanup

Terminal resources are strictly managed to prevent unreferenced process accumulation and memory leaks.

**Terminal Lifecycle State Machine**
```mermaid
stateDiagram-v2
    [*] --> Spawning: "WS Connect (session_id)"
    Spawning --> Active: "setsid() + _pump_output()"
    Active --> Detached: "WS Disconnect"
    Detached --> Active: "WS Re-connect (Replay Scrollback)"
    Detached --> Reaping: "_DETACH_GRACE_SECONDS elapsed"
    Active --> Reaping: "Client sends type: close"
    Reaping --> [*]: "killpg(SIGKILL) + close FDs"
```

* **Concurrency Limits**: A global ceiling of `_MAX_SESSIONS = 10` is strictly enforced across the server instance to guard against resource exhaustion [src/octop/api/routers/terminal.py:78-78]().
* **Process-Group Cleanup**: When a session is reaped, `posix_compat.killpg` broadcasts `SIGKILL` to the entire process group, ensuring spawned child processes (such as editors or background daemons) are fully terminated [src/octop/api/routers/terminal.py:55-59](), [src/octop/api/routers/terminal.py:250-271]().

Sources: [src/octop/api/routers/terminal.py:78-86](), [src/octop/api/routers/terminal.py:250-271](), [src/octop/infra/utils/posix_compat.py:55-59]()

---

# Page: Self-Update & Version Management

# Self-Update & Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/update.ts](dashboard/src/api/modules/update.ts)
- [dashboard/src/hooks/useUpdateStatus.test.ts](dashboard/src/hooks/useUpdateStatus.test.ts)
- [dashboard/src/hooks/useUpdateStatus.ts](dashboard/src/hooks/useUpdateStatus.ts)
- [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.module.less](dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.module.less)
- [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx](dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx)
- [dashboard/src/utils/updateStatusCache.test.ts](dashboard/src/utils/updateStatusCache.test.ts)
- [dashboard/src/utils/updateStatusCache.ts](dashboard/src/utils/updateStatusCache.ts)
- [desktop/package-dev.sh](desktop/package-dev.sh)
- [src/octop/api/routers/update.py](src/octop/api/routers/update.py)
- [src/octop/api/routers/update_store.py](src/octop/api/routers/update_store.py)
- [src/octop/cli/commands/update.py](src/octop/cli/commands/update.py)
- [src/octop/infra/connectors/oauth/pkce.py](src/octop/infra/connectors/oauth/pkce.py)
- [src/octop/infra/setup/self_update.py](src/octop/infra/setup/self_update.py)
- [tests/integration/test_update_api.py](tests/integration/test_update_api.py)
- [tests/unit/api/test_update_router.py](tests/unit/api/test_update_router.py)
- [tests/unit/api/test_update_store.py](tests/unit/api/test_update_store.py)
- [tests/unit/connectors/test_oauth_pkce.py](tests/unit/connectors/test_oauth_pkce.py)
- [tests/unit/connectors/test_qcc_oauth_registry.py](tests/unit/connectors/test_qcc_oauth_registry.py)
- [tests/unit/infra/setup/test_self_update.py](tests/unit/infra/setup/test_self_update.py)

</details>



This leaf page documents the architecture and implementation of Octop's self-update and version management subsystems. It covers the core upgrade engine (`self_update.py`), the FastAPI update router and background status store, release channel resolution (PEP 440 stable vs pre-release handling), and the dashboard frontend components including `UpdateConfig.tsx` and the `useUpdateStatus` hook.

---

## 1. Self-Update Engine (`self_update.py`)

The upgrade core (`src/octop/infra/setup/self_update.py`) handles package version discovery, PyPI index probing, mirror selection, and subprocess execution for `uv` and `pip` installers.

### Version Parsing & PyPI Probing
Octop uses PEP 440 version identifiers, evaluated via helpers like `parse_version` and `is_prerelease` [src/octop/infra/setup/self_update.py:121-187](). The `fetch_pypi_info` function queries the official PyPI JSON endpoint (`_PYPI_URL`) or PEP 503 mirrors to determine the latest available version (`latest_any`) and the latest stable version (`latest_stable`) [src/octop/infra/setup/self_update.py:130-156]().

```mermaid
graph TD
    A["fetch_pypi_info"] --> B["_load_pypi_json(_PYPI_URL)"]
    B --> C["pick_latest_versions()"]
    C --> D{"is_prerelease(latest_any)?"}
    D -- Yes --> E["Fetch version-specific changelog /pypi/octop/version/json"]
    D -- No --> F["Return PyPIInfo(version, latest_stable, description)"]
    E --> F

    sub5["src/octop/infra/setup/self_update.py"]
```
*Sources: [src/octop/infra/setup/self_update.py:130-218]()*

### Installer Detection & Command Building
The system checks for high-performance package managers (`uv`) in standard user and system paths (`_COMMON_UV_PATHS`), falling back to `pip` if `uv` is absent [src/octop/infra/setup/self_update.py:103-119](). The `build_upgrade_command` function configures either `uv pip install` or `python -m pip install` with appropriate flags (such as `--prerelease allow` or `--pre`) depending on whether pre-release channels are enabled [src/octop/infra/setup/self_update.py:160-188]().

Sources: [src/octop/infra/setup/self_update.py:1-219]()

---

## 2. Update Router & Store (`update.py` & `update_store.py`)

The FastAPI backend router (`src/octop/api/routers/update.py`) exposes endpoints for status checks, configuration adjustments (such as `stable_only`), and upgrade triggers. Background status tracking and caching are coordinated via `src/octop/api/routers/update_store.py`.

### API Endpoints
- `GET /update/status`: Returns current version, latest version, update availability, service mode, and error state [src/octop/api/routers/update.py:187-201]().
- `POST /update/check`: Forces a live check against PyPI, bypassing internal caches [src/octop/api/routers/update.py:204-211]().
- `PATCH /update/settings`: Updates the `stable_only` configuration parameter in the database settings repository.
- `POST /update/upgrade`: Spawns a background task executing the upgrade flow.
- `POST /update/restart`: Restarts the Octop server service. For desktop deployments, it checkpoints the SQLite WAL database (`PRAGMA wal_checkpoint(TRUNCATE)`) and invokes `os.execv` to perform an in-place restart [tests/unit/api/test_update_router.py:159-212]().

```mermaid
sequenceDiagram
    participant Client as "Dashboard UI / CLI"
    participant Router as "update.py (/update/status)"
    participant Store as "update_store.py"
    participant PyPI as "self_update.py"

    Client->>Router: GET /api/update/status
    Router->>Store: get_cached_status()
    alt Cache Valid
        Store-->>Router: Cached Status Payload
    else Cache Expired / Missing
        Router->>PyPI: fetch_pypi_info()
        PyPI-->>Router: PyPIInfo Payload
        Router->>Store: cache_status(payload)
    end
    Router-->>Client: Return JSON Status & Release Notes
```
*Sources: [src/octop/api/routers/update.py:187-201](), [src/octop/api/routers/update_store.py:1-50]()

Sources: [src/octop/api/routers/update.py:1-425](), [src/octop/infra/setup/self_update.py:1-219]()

---

## 3. Release Channel Resolution & Version Logic

Octop supports two primary release channels controlled by the `update.stable_only` setting:
1. **Stable Channel (`stable_only = true`)**: Ignores PEP 440 pre-releases (alpha, beta, release candidates like `b1`, `rc1`) and tracks only stable releases (`latest_stable`).
2. **Pre-release / Beta Channel (`stable_only = false`)**: Tracks the absolute newest version on the index (`latest_any`), including pre-release builds.

The function `_channel_latest` resolves which version pointer to advertise based on these constraints [src/octop/api/routers/update.py:74-87]():

```python
def _channel_latest(
    latest_any: str | None,
    latest_stable: str | None,
    *,
    include_prerelease: bool,
) -> str | None:
    if include_prerelease:
        return latest_any
    if latest_stable:
        return latest_stable
    if latest_any and not is_prerelease(latest_any):
        return latest_any
    return None
```

Sources: [src/octop/api/routers/update.py:53-125](), [src/octop/infra/setup/self_update.py:178-187]()

---

## 4. Frontend Integration (`UpdateConfig` & `useUpdateStatus`)

The React frontend integrates version management through the Advanced Settings panel and a global custom hook.

### UpdateConfig Panel
`dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx` provides the user interface for:
- Viewing current vs. latest versions and release notes (rendered via `Markdown`) [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx:150-250]().
- Toggling the stable-only channel restriction.
- Triggering manual updates and monitoring live progress via task IDs.
- Displaying copy-pasteable manual upgrade guides for CLI, `pip`, Docker, and source installations [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx:28-146]().

### `useUpdateStatus` Hook
The `useUpdateStatus` hook (`dashboard/src/hooks/useUpdateStatus.ts`) manages polling intervals (`UPDATE_STATUS_POLL_MS`), window focus events, and shared in-flight promise deduplication to prevent API stampedes across component mounts (such as the Header and Sidebar) [dashboard/src/hooks/useUpdateStatus.ts:11-68](). It synchronizes state across components using custom browser events (`octop:update-status-changed`) [dashboard/src/hooks/useUpdateStatus.ts:69-78]().

```mermaid
graph TD
    A["useUpdateStatus Hook Mount"] --> B["readStoredUpdateStatus()"]
    B --> C["refreshStatus(force=true)"]
    C --> D["probeUpdateStatus() (In-flight deduplication)"]
    D --> E["updateApi.getUpdateStatus()"]
    E --> F["storeUpdateStatus(next)"]
    F --> G["window.dispatchEvent(octop:update-status-changed)"]
    
    sub5["dashboard/src/hooks/useUpdateStatus.ts"]
```
*Sources: [dashboard/src/hooks/useUpdateStatus.ts:11-83]()*

Sources: [dashboard/src/pages/Settings/AdvancedSettings/UpdateConfig.tsx:1-592](), [dashboard/src/hooks/useUpdateStatus.ts:1-83](), [dashboard/src/api/modules/update.ts:1-67]()

---

# Page: Infrastructure & DevOps

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/skills/publish/SKILL.md](.cursor/skills/publish/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sync-main-to-develop.yml](.github/workflows/sync-main-to-develop.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [scripts/release_download_links.py](scripts/release_download_links.py)
- [tests/unit/test_release_download_links.py](tests/unit/test_release_download_links.py)

</details>



This section provides a high-level overview of the build systems, packaging targets, deployment topologies, storage backends, and CI/CD pipelines that support Octop. The project utilizes a modern Python 3.12+ stack combined with a React/Vite frontend, coordinated through multi-stage Docker builds, cross-platform desktop packaging, and automated GitHub Actions workflows.

For detailed technical references, refer to the child pages listed below:
- **[Docker Deployment](#7.1)** — Multi-stage `Dockerfile`, compose files, and entrypoints.
- **[Storage Backends & Workspace](#7.2)** — `BackendWorkspace` abstraction, resolvers, and path guards.
- **[Backup & Restore](#7.3)** — System archives, workspace bundling, and recovery flows.
- **[CI/CD & Testing](#7.4)** — GitHub Actions workflows, `Makefile` targets, `pre-commit` hooks, and test suites.
- **[Desktop App (Wails/Go)](#7.5)** — Go and Wails desktop packaging for Windows, macOS, and Linux.
- **[fnOS Packaging (.fpk)](#7.6)** — fnOS docker and native package layouts and scripts.

Sources: [CONTRIBUTING.md:3-76](), [AGENTS.md:41-54]()

## Build & Package Management

Octop uses `hatchling` as its build backend [pyproject.toml:1-3]() and `uv` for high-performance dependency management [Makefile:26-30](). The project is structured as a standard Python package with frontend assets pre-compiled and embedded into the source tree during the build process [Makefile:95-101]().

| Tool | Role |
| :--- | :--- |
| **hatchling** | Python build backend and wheel generation [pyproject.toml:1-3](). |
| **uv** | Dependency resolution, locking (`uv.lock`), and environment syncing [Makefile:26-30](). |
| **Vite** | Frontend build tool utilizing Vite/esbuild for minification and chunking [Makefile:99-100](). |
| **Makefile** | Centralized task runner for `install`, `lint`, `typecheck`, and `test` [Makefile:34-87](). |

Sources: [pyproject.toml:1-3](), [Makefile:26-30](), [Makefile:34-87](), [Makefile:95-100]()

## Deployment & Workspaces

Octop is deployed across multiple environments, ranging from containerized servers and cloud storage backends to native desktop apps and NAS packages.

### Docker Deployment
The deployment utilizes a multi-stage `Dockerfile` to separate the Node.js build environment from the lean Python runtime [docker/Dockerfile:36-61](). 
* For detailed build arguments, mirrors, and compose templates, see **[Docker Deployment](#7.1)**.

### Storage & Workspace Abstraction
Octop abstracts the filesystem via the `BackendWorkspace` architecture to allow agents to operate within isolated directories while supporting different storage adapters (Local FS, S3, Tencent Cloud COS, and Docker sandboxes) [AGENTS.md:111]().
* For details on path guards and storage resolvers, see **[Storage Backends & Workspace](#7.2)**.

### Backup & Restore
A built-in backup engine supports full-state exports, capturing SQLite databases and agent workspaces into compressed manifests for snapshotting and auto-backup [CHANGELOG.md:12-13]().
* For details on rehydration logic and CLI tools, see **[Backup & Restore](#7.3)**.

Sources: [docker/Dockerfile:36-61](), [AGENTS.md:111](), [CHANGELOG.md:12-13]()

## CI/CD Pipeline & Release Automation

The project uses GitHub Actions for continuous integration, quality gates, and automated releases [.github/workflows/release.yml:1-170](). 

### Quality Gates & Testing
The `ci.yml` workflow runs on pull requests, executing a matrix of tests across operating systems [.github/workflows/ci.yml:4-62](). The local development workflow relies on `Makefile` targets like `make all` and `make precommit`, which invoke `pytest` and frontend tests via `vitest` [Makefile:61-80](). The `pre-commit` hook uses a change-aware gate to run scoped tests [.githooks/pre-commit:1-64]().
* For details on test layout and hooks, see **[CI/CD & Testing](#7.4)**.

### Release & Synchronization
Releases are coordinated via GitHub Actions workflows and the `/publish` skill, updating `pyproject.toml`, `src/octop/__init__.py`, and `CHANGELOG.md` [.cursor/skills/publish/SKILL.md:4-7](). Tagging a release triggers `.github/workflows/release.yml` to build wheels, publish to PyPI, and create GitHub Releases [.github/workflows/release.yml:65-135](). Post-release synchronization is handled automatically by `.github/workflows/sync-main-to-develop.yml` [.github/workflows/sync-main-to-develop.yml:1-127]().
* For desktop packaging details, see **[Desktop App (Wails/Go)](#7.5)**.
* For fnOS store packaging, see **[fnOS Packaging (.fpk)](#7.6)**.

Sources: [.github/workflows/release.yml:1-170](), [.github/workflows/sync-main-to-develop.yml:1-127](), [Makefile:61-80](), [.githooks/pre-commit:1-64](), [.cursor/skills/publish/SKILL.md:4-7]()

## Infrastructure Maps

### Build to Runtime Mapping
This diagram maps source code entities and build commands to runtime artifacts.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["pyproject.toml"] -- "defines" --> B["[project.dependencies]"]
        C["dashboard/"] -- "compiled by" --> D["Makefile:build-frontend"]
        E["src/octop/"] -- "packaged into" --> F["Makefile:build-wheel"]
    end

    subgraph "Infrastructure Space"
        G["frontend-builder (Node)"] --> H["src/octop/dashboard/"]
        I["runtime (Python)"] --> J["uv sync"]
        K["Docker Image"] --> L["docker-entrypoint.sh"]
    end

    D -- "outputs to" --> H
    B -- "resolved by" --> J
    F -- "contains" --> K
    H -- "COPY --from" --> K
    J -- "installs to" --> K
```
Sources: [pyproject.toml:1-3](), [Makefile:92-124](), [docker/Dockerfile:36-61]()

### CI/CD Workflow Pipeline
This diagram bridges natural language release steps to GitHub Action workflows and repository scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Step1["Code Quality"]
        Step2["Version Bump"]
        Step3["Artifact Publish"]
        Step4["Sync Develop"]
    end

    subgraph "Code Entity Space"
        direction TB
        J1["ci.yml:build"] -- "calls" --> M1["Makefile:lint/test"]
        J2["publish skill"] -- "updates" --> V1["pyproject.toml:version"]
        J3["release.yml:github-release"] -- "runs" --> D1["softprops/action-gh-release"]
        J4["release.yml:publish"] -- "runs" --> W1["Makefile:publish"]
        J5["release.yml:sync-develop"] -- "dispatches" --> S1["sync-main-to-develop.yml"]
        J6["sync-main-to-develop.yml"] -- "merges" --> T1["main -> develop"]
    end

    Step1 --> J1
    Step2 --> J2
    Step3 --> J4
    Step3 --> J3
    J3 --> J5
    J5 --> J6
```
Sources: [.github/workflows/release.yml:27-155](), [.github/workflows/sync-main-to-develop.yml:1-127](), [.cursor/skills/publish/SKILL.md:4-7](), [Makefile:129-150]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README_CN.md](README_CN.md)
- [dashboard/src/pages/Agent/Memory/Overview.tsx](dashboard/src/pages/Agent/Memory/Overview.tsx)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/README_CN.md](docker/README_CN.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docs/assets/qrcode.png](docs/assets/qrcode.png)
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [scripts/README.md](scripts/README.md)
- [tests/support/auth.py](tests/support/auth.py)

</details>



## Purpose and Scope

This page documents the containerized deployment architecture of Octop [docker/README.md:1-5](). Octop utilizes a multi-stage `Dockerfile` to compile the React/TypeScript dashboard SPA and package it with a Python 3.12 runtime environment, managed via Docker Compose, an automated entrypoint script, and a dedicated build script [docker/Dockerfile:1-140](), [docker/docker_build.sh:1-68]().

Sources: [docker/Dockerfile:1-140](), [docker/README.md:1-5](), [docker/docker_build.sh:1-68]()

---

## Multi-Stage Build Pipeline

The build process is split into two primary stages to minimize final image size and separate build-time dependencies (Node.js) from runtime dependencies (Python) [docker/Dockerfile:33-131]().

### Stage 1: Frontend Builder
The first stage uses a `node:20-slim` base image (`frontend-builder`) to compile the dashboard SPA [docker/Dockerfile:36-36]().
*   **Dependency Management**: Uses `npm ci` with optional registry overrides via `NPM_REGISTRY` [docker/Dockerfile:38-49]().
*   **Resource Optimization**: Provides a `NODE_MAX_OLD_SPACE_SIZE` build argument to prevent OOM (Out of Memory) kills on low-memory build hosts (< 4GB RAM) during the Vite build process [docker/Dockerfile:39-42]().
*   **Artifact Generation**: The compiled assets are placed into `src/octop/dashboard` within the build context [docker/Dockerfile:55-55]().

### Stage 2: Python Runtime
The final stage uses `python:3.12-slim` (`runtime`) and incorporates the frontend artifacts from Stage 1 [docker/Dockerfile:64-64]().
*   **Package Management**: Utilizes `uv` for high-performance dependency resolution and installation [docker/Dockerfile:99-110]().
*   **Browser Environment**: Installs Chromium and system fonts (`fonts-noto-cjk`) via Playwright and apt to support "Browser AI+" features [docker/Dockerfile:110-128]().
*   **Security**: Purges `build-essential` compilation tools after installation to reduce the attack surface [docker/Dockerfile:129-129]().

Title: "DockerBuildPipelineArchitecture"
```mermaid
graph TD
    subgraph "FrontendStage[frontend-builder]"
    A["package.json"] --> B["npmCiStep"]
    B --> C["viteBuildCommand"]
    C --> D["DashboardArtifacts"]
    end

    subgraph "PythonStage[runtime]"
    E["pyproject.toml"] --> F["uvSyncStep"]
    D --> G["DashboardCopyStep"]
    F --> H["PythonRuntimeEnvironment"]
    G --> H
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [docker/Dockerfile:34-131]()

---

## Build Arguments, Mirrors, and Build Script (`docker_build.sh`)

The `docker_build.sh` script automates image compilation with BuildKit support enabled by default [docker/docker_build.sh:1-29](). It forwards several build arguments to handle regional network constraints (such as China mirrors):
*   `PIP_INDEX_URL` and `PIP_TRUSTED_HOST` for Python package resolution [docker/docker_build.sh:32-37]().
*   `NPM_REGISTRY` for Node.js package resolution [docker/docker_build.sh:38-40]().
*   `APT_MIRROR` for Debian system packages [docker/docker_build.sh:44-46]().
*   `NODE_MAX_OLD_SPACE_SIZE` to control Node.js heap ceiling during frontend compilation [docker/docker_build.sh:41-43]().

Sources: [docker/Dockerfile:82-84](), [docker/docker_build.sh:1-68]()

---

## Orchestration, Compose, and Environment Configuration (`docker-compose.yml` & `.env.example`)

Deployment is streamlined using Docker Compose alongside `.env.example` templates [docker/README.md:21-30](), [.env.example:1-110]().
*   **Persistence**: Mounts the host `~/.octop` directory to `/data/.octop` inside the container [docker/README.md:72-72]().
*   **Networking**: Maps container port `8088` to the host by default [docker/Dockerfile:76-134]().
*   **Environment Variables**: Variables defined in `.env` are used for interpolation in `docker-compose.yml`, but must be explicitly listed under the `environment:` section to pass into the container runtime [docker/README.md:68-68]().
*   **Configuration Reference**: Common keys include `OCTOP_PORT`, `OCTOP_ADMIN_USERNAME`, `OCTOP_DEFAULT_PASSWORD`, and control-plane database DSNs (`OCTOP_DATABASE_URL`, `OCTOP_DATABASE_DRIVER`) [.env.example:7-34]().

Sources: [.env.example:1-110](), [docker/README.md:21-69]()

---

## Container Lifecycle and Entrypoint (`docker-entrypoint.sh`)

The `docker-entrypoint.sh` script manages container initialization and server startup.

### Initialization Sequence
1.  **Environment Setup**: Ensures `HOME=/data` so that Octop's default path layout (`~/.octop`) resolves to the persistent volume mount [docker/Dockerfile:74-74]().
2.  **First-Run Init**: If the database file is absent in `OCTOP_HOME`, the entrypoint triggers initialization commands [docker/README.md:74-74]().
3.  **Credential Management**: Initial admin credentials (`OCTOP_ADMIN_USERNAME` and `OCTOP_DEFAULT_PASSWORD`) are applied during this phase, writing fallback passwords to `credential.txt` if omitted or rejected by policy [docker/README.md:29-74]().
4.  **Health Probing**: The container registers a native `HEALTHCHECK` directive probing `GET /api/health` every 30 seconds after a 90-second start period [docker/Dockerfile:136-138]().

Title: "ContainerLifecycleAndHealthCheck"
```mermaid
sequenceDiagram
    participant DockerDaemon as "DockerDaemon"
    participant EntrypointScript as "docker-entrypoint.sh"
    participant OctopServer as "OctopServer"

    DockerDaemon->>EntrypointScript: "ExecuteContainerEntrypoint"
    EntrypointScript->>OctopServer: "octop run --host 0.0.0.0"
    
    loop HealthcheckLoop
        DockerDaemon->>OctopServer: "GET /api/health"
        alt Healthy
            OctopServer-->>DockerDaemon: "200OK"
        else Unhealthy
            OctopServer-->>DockerDaemon: "ConnectionError"
        end
    end
```
Sources: [docker/Dockerfile:134-138](), [docker/docker-entrypoint.sh:1-59](), [docker/README.md:72-82]()

---

## Build Context Optimization

The `.dockerignore` file prevents unneeded files from bloating the build context or leaking sensitive local data into the image.

| Category | Excluded Patterns |
| :--- | :--- |
| **Git and IDE** | `.git`, `.gitignore`, `.idea`, `.vscode`, `*.md` (except `README.md`) |
| **Python Development** | `__pycache__`, `*.py[cod]`, `.venv`, `venv`, `.pytest_cache`, `dist`, `build`, `*.egg-info` |
| **Tests & CI** | `tests`, `.pre-commit-config.yaml` |
| **Frontend Development** | `dashboard/node_modules`, `dashboard/dist`, `src/octop/dashboard`, `node_modules` |
| **Configuration & Logs** | `.env`, `.env.*` (except `.env.example`), `*.log`, `logs` |

Sources: [.dockerignore:1-47]()

---

# Page: Storage Backends & Workspace

# Storage Backends & Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Agent/Workspace/components/CodeEditor.tsx](dashboard/src/pages/Agent/Workspace/components/CodeEditor.tsx)
- [dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx](dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx)
- [dashboard/src/pages/Agent/Workspace/components/FileViewer.tsx](dashboard/src/pages/Agent/Workspace/components/FileViewer.tsx)
- [dashboard/src/pages/Agent/Workspace/utils/docKind.test.ts](dashboard/src/pages/Agent/Workspace/utils/docKind.test.ts)
- [dashboard/src/pages/Agent/Workspace/utils/docKind.ts](dashboard/src/pages/Agent/Workspace/utils/docKind.ts)
- [src/octop/api/common/workspace.py](src/octop/api/common/workspace.py)
- [src/octop/api/routers/envs.py](src/octop/api/routers/envs.py)
- [src/octop/api/routers/usage.py](src/octop/api/routers/usage.py)
- [src/octop/api/routers/workspace.py](src/octop/api/routers/workspace.py)
- [src/octop/infra/backend/__init__.py](src/octop/infra/backend/__init__.py)
- [src/octop/infra/backend/docker_spec.py](src/octop/infra/backend/docker_spec.py)
- [src/octop/infra/backend/resolver.py](src/octop/infra/backend/resolver.py)
- [src/octop/infra/db/repos/usage.py](src/octop/infra/db/repos/usage.py)
- [src/octop/infra/gateway/process/usage_record.py](src/octop/infra/gateway/process/usage_record.py)
- [src/octop/infra/gateway/slash/handlers/composite.py](src/octop/infra/gateway/slash/handlers/composite.py)
- [src/octop/infra/utils/doc_edit.py](src/octop/infra/utils/doc_edit.py)
- [src/octop/infra/utils/env_file.py](src/octop/infra/utils/env_file.py)
- [tests/integration/test_envs_api.py](tests/integration/test_envs_api.py)
- [tests/integration/test_usage_api.py](tests/integration/test_usage_api.py)
- [tests/integration/test_workspace_api.py](tests/integration/test_workspace_api.py)
- [tests/unit/agents/test_agent_registry.py](tests/unit/agents/test_agent_registry.py)
- [tests/unit/backend/test_resolver.py](tests/unit/backend/test_resolver.py)
- [tests/unit/gateway/test_attachment_path_resolution.py](tests/unit/gateway/test_attachment_path_resolution.py)
- [tests/unit/gateway/test_chat_image_pipeline.py](tests/unit/gateway/test_chat_image_pipeline.py)
- [tests/unit/gateway/test_slash_compact.py](tests/unit/gateway/test_slash_compact.py)
- [tests/unit/gateway/test_usage_record.py](tests/unit/gateway/test_usage_record.py)
- [tests/unit/test_env_file.py](tests/unit/test_env_file.py)

</details>



The Octop storage system provides a unified abstraction for agent file I/O, combining local filesystem access with cloud object storage. It utilizes the `BackendWorkspace` pattern to isolate agent environments while providing secure mechanisms for media preview, attachment handling, and workspace file editing.

Sources: [src/octop/api/routers/workspace.py:1-35](), [src/octop/api/common/workspace.py:1-15]()

## BackendWorkspace Abstraction

The `BackendWorkspace` is the primary interface for all file operations within an agent's context. It wraps a specific `harness-agent` backend (such as a local shell or S3 bucket) and manages a dedicated workspace directory on the host where agent-specific metadata, input/output assets, and system files are persisted.

### Path Conventions
To maintain consistency across different backend types, Octop enforces specific directory structures within the workspace:
*   **`inbound/`**: Reserved for files uploaded by users or received via IM channels.
*   **`outbound/`**: Reserved for files generated by the agent intended for user download or preview.
*   **`.octop/`**: System files, conversation history, and internal state.

Sources: [src/octop/api/common/workspace.py:7-10](), [src/octop/api/routers/workspace.py:41-54]()

## Media Path Guards & Workspace IO Paths

Octop implements strict path guards and translation functions to prevent directory traversal attacks and unauthorized access to sensitive host files. The `_workspace_io_path()` function in `octop.api.routers.workspace` resolves API paths depending on the context (`from_workspace` flag) [src/octop/api/routers/workspace.py:87-110]().

*   **Workspace-Relative vs Host-Absolute**: When `from_workspace` is enabled (used by the workspace UI), leading `/` paths are interpreted as workspace-relative (`/logo.png` $\rightarrow$ `logo.png`). When false, leading `/` paths are treated as host-absolute paths [src/octop/api/routers/workspace.py:87-110]().
*   **Mutable Guards**: The `_assert_workspace_mutable()` function prevents modifications to the workspace root or protected prefixes like `_builtin_skills` [src/octop/api/routers/workspace.py:38-54]().

Sources: [src/octop/api/routers/workspace.py:38-110]()

## Backend Resolver & Specs

The `resolver.py` module is responsible for expanding agent configuration into concrete `harness-agent` backend specifications. This allows agents to use named references to global storage backends or complex composite routing [src/octop/infra/backend/resolver.py:1-127]().

### Resolution Logic
1.  **Named References**: If an agent config uses `{"type": "named", "name": "my-s3"}`, `resolve_agent_backend_spec()` fetches the corresponding row from the `storage_backends` table and converts it to a harness spec [src/octop/infra/backend/resolver.py:91-101]().
2.  **Composite Backends**: Supports routing different path prefixes to different sub-backends [src/octop/infra/backend/resolver.py:103-117]().
3.  **Platform Defaults**: 
    *   **POSIX**: Defaults to `root_dir: "/"` with `virtual_mode: True`, allowing the agent to see the host filesystem through a virtualized lens [src/octop/infra/backend/resolver.py:31](), [tests/unit/backend/test_resolver.py:27-30]().
    *   **Windows**: Scopes the default `root_dir` to the specific agent's `workspace_dir` via `windows_neutralize_host_root()` to avoid drive-letter ambiguity [src/octop/infra/backend/resolver.py:34-65](), [tests/unit/backend/test_resolver.py:33-39]().

**Diagram: Path Resolution Architecture**
```mermaid
graph TD
    User["User/Frontend"] -- "GET /api/agents/{id}/workspace/tree" --> list_tree["octop.api.routers.workspace:list_tree"]
    list_tree -- "_workspace_io_path()" --> WorkspaceIo["octop.api.routers.workspace:_workspace_io_path"]
    WorkspaceIo -- "ws.als(io_path)" --> BackendWorkspace["octop_harness.backends.workspace:BackendWorkspace"]
    
    subgraph "Backend Resolution & Resolver"
        AgentConfig["Agent Configuration"] --> Resolver["octop.infra.backend.resolver:resolve_agent_backend_spec"]
        Resolver -- "named" --> BackendRepo["BackendRepository"]
        BackendRepo --> Adapter["octop.infra.backend.adapter:row_to_backend_spec"]
    end
```
Sources: [src/octop/infra/backend/resolver.py:12-117](), [tests/unit/backend/test_resolver.py:24-78]()

## Workspace File APIs & Editors

The FastAPI backend exposes comprehensive endpoints under `octop.api.routers.workspace` for managing workspace files, directories, uploads, and edits [src/octop/api/routers/workspace.py:121-181]().

*   `list_tree`: Single-level directory listing under a given path for running or stopped agents (`require_running_workspace` / `require_agent_workspace`) [src/octop/api/routers/workspace.py:121-144](), [src/octop/api/common/workspace.py:37-92]().
*   `read_file` / `write_file`: Read and write UTF-8 text files with content normalization (`coerce_read_content`) [src/octop/api/routers/workspace.py:156-181](), [src/octop/api/common/workspace.py:19-28]().
*   **Frontend Integration**: The dashboard provides specialized components such as `DocumentPreview.tsx` and `CodeEditor.tsx` interacting with these endpoints via authenticated blob and text requests [dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx:26-82]().

**Diagram: Workspace File Read Flow**
```mermaid
sequenceDiagram
    participant UI as "Dashboard SPA / DocumentPreview"
    participant Router as "octop.api.routers.workspace:read_file"
    participant Common as "octop.api.common.workspace:require_agent_workspace"
    participant WS as "octop_harness.backends.workspace:BackendWorkspace"

    UI->>Router: "GET /agents/{id}/workspace/file?path=..."
    Router->>Common: "require_agent_workspace(agent_id, ...)"
    Common-->>Router: "BackendWorkspace instance"
    Router->>WS: "aread_text(io_path)"
    WS-->>Router: "Raw text content"
    Router->>Common: "coerce_read_content(content)"
    Common-->>Router: "Normalized string"
    Router-->>UI: "JSON {path, content}"
```
Sources: [src/octop/api/routers/workspace.py:121-181](), [src/octop/api/common/workspace.py:19-92](), [dashboard/src/pages/Agent/Workspace/components/DocumentPreview.tsx:26-82]()

## Storage Backend Probing

To ensure reliability, Octop includes a probing mechanism used by the Admin UI to test connectivity to configured backends (S3, COS, or Local Filesystem).

*   **Validation**: Checks host directory existence for filesystems and credentials/buckets for object storage [tests/unit/test_storage_probe.py:32-49]().
*   **Roundtrip**: For cloud backends, it performs a write-read-delete test using the harness spec to confirm operating permissions [src/octop/infra/backend/probe.py:1-9]().

Sources: [src/octop/infra/backend/probe.py:1-9](), [tests/unit/test_storage_probe.py:32-49]()

## Configuration Summary

Storage behavior is influenced by global configuration and path layouts:

| Setting | Code Reference | Description |
| :--- | :--- | :--- |
| `OCTOP_DATABASE_SQLITE_PATH` | [tests/unit/test_config.py:101-108]() | Overrides the location of the main Octop DB, which stores backend metadata. |
| `PathLayout.root` | [tests/unit/db/test_db_factory.py:15-24]() | The base directory for all default agent workspaces (`~/.octop/agents/`). |
| `BackendRow.config_json` | [src/octop/infra/backend/adapter.py:10-11]() | Stores provider-specific settings (e.g., `root_dir` for local, or endpoint for S3). |

Sources: [src/octop/infra/backend/adapter.py:10-11](), [tests/unit/test_config.py:101-108](), [tests/unit/db/test_db_factory.py:15-24]()

---

# Page: Backup & Restore

# Backup & Restore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/backup.ts](dashboard/src/api/modules/backup.ts)
- [dashboard/src/context/BackupOperationContext.tsx](dashboard/src/context/BackupOperationContext.tsx)
- [dashboard/src/pages/Settings/BackupRestore/index.module.less](dashboard/src/pages/Settings/BackupRestore/index.module.less)
- [dashboard/src/pages/Settings/BackupRestore/index.tsx](dashboard/src/pages/Settings/BackupRestore/index.tsx)
- [src/octop/api/app.py](src/octop/api/app.py)
- [src/octop/api/middleware/jwt_auth.py](src/octop/api/middleware/jwt_auth.py)
- [src/octop/api/routers/backup.py](src/octop/api/routers/backup.py)
- [src/octop/cli/commands/backup.py](src/octop/cli/commands/backup.py)
- [src/octop/infra/agents/builtin_skills/__init__.py](src/octop/infra/agents/builtin_skills/__init__.py)
- [src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md](src/octop/infra/agents/builtin_skills/skill-manager/SKILL.md)
- [src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py](src/octop/infra/agents/builtin_skills/skill-manager/scripts/manage_skills.py)
- [src/octop/infra/backup/auto.py](src/octop/infra/backup/auto.py)
- [src/octop/infra/backup/snapshot.py](src/octop/infra/backup/snapshot.py)
- [src/octop/infra/backup/store.py](src/octop/infra/backup/store.py)
- [src/octop/infra/backup/system_archive.py](src/octop/infra/backup/system_archive.py)
- [src/octop/infra/backup/workspace_archive.py](src/octop/infra/backup/workspace_archive.py)
- [src/octop/infra/db/migrate.py](src/octop/infra/db/migrate.py)
- [tests/unit/agents/test_octop_builtin_skills.py](tests/unit/agents/test_octop_builtin_skills.py)
- [tests/unit/api/test_backup_restore_rehydrate.py](tests/unit/api/test_backup_restore_rehydrate.py)
- [tests/unit/backup/test_store.py](tests/unit/backup/test_store.py)
- [tests/unit/backup/test_system_archive.py](tests/unit/backup/test_system_archive.py)
- [tests/unit/backup/test_workspace_archive.py](tests/unit/backup/test_workspace_archive.py)
- [tests/unit/db/test_agent_profile_columns.py](tests/unit/db/test_agent_profile_columns.py)
- [tests/unit/db/test_clip_thread_title.py](tests/unit/db/test_clip_thread_title.py)
- [tests/unit/db/test_db_pool.py](tests/unit/db/test_db_pool.py)
- [tests/unit/db/test_published_experts_repo.py](tests/unit/db/test_published_experts_repo.py)
- [tests/unit/db/test_repo_knowledge.py](tests/unit/db/test_repo_knowledge.py)
- [tests/unit/db/test_skill_package_icons.py](tests/unit/db/test_skill_package_icons.py)
- [tests/unit/db/test_skill_packages_repo.py](tests/unit/db/test_skill_packages_repo.py)

</details>



## Purpose & Scope

The Backup & Restore subsystem provides robust state preservation and recovery for Octop deployments. It encapsulates databases (SQLite and PostgreSQL), agent workspaces (`SOUL.md`, `IDENTITY.md`, runtime state, and local file storage), skill packages, plugins, knowledge bases, and global configurations into structured, compressed `tar.gz` archives (`octop-backup-YYYYMMDDTHHMMSSZ.tar.gz`). This leaf page details the manifest specifications, workspace zip bundling, transactional snapshots, storage management, automated retention, in-process rehydration sequences, CLI commands, and Dashboard UI integrations.

Sources: [src/octop/infra/backup/system_archive.py:1-49]() | [src/octop/infra/backup/store.py:1-40]()

---

## Data Flow & Architecture

The backup and restore operations span the React frontend SPA, FastAPI routers, archive serialization logic, and database snapshot utilities.

### Backup Creation & Restore Flow

```mermaid
graph TD
    subgraph "Frontend Space"
        UI["BackupRestorePanel_tsx"]
        API_CLIENT["backupApi_ts"]
    end

    subgraph "Natural Language & Code Entity Space"
        ROUTER["backup_py_router"]
        STORE["BackupStore_store_py"]
        ARCHIVE["create_system_backup_system_archive_py"]
        RESTORE["restore_system_backup_system_archive_py"]
        REHYDRATE["_rehydrate_runtime_after_restore"]
        CRON["CronManager"]
        AGENT_REG["AgentRegistry"]
        GATEWAY["Gateway"]
    end

    subgraph "Storage Space"
        DB[("DatabasePool")]
        WORK["Agent Workspaces"]
        BDIR["~/.octop/backups/"]
        CONFIG["config_json"]
    end

    UI -->|user click| API_CLIENT
    API_CLIENT -- "POST /api/backup/create" --> ROUTER
    ROUTER -->|calls| ARCHIVE
    ARCHIVE -->|reads| DB
    ARCHIVE -->|reads| WORK
    ARCHIVE -->|reads| CONFIG
    ARCHIVE -->|returns archive| ROUTER
    ROUTER -->|calls write_backup_file| STORE
    STORE -->|writes .tar.gz| BDIR

    API_CLIENT -- "POST /api/backup/files/{filename}/restore" --> ROUTER
    ROUTER -->|calls read_backup_file| STORE
    STORE -->|reads .tar.gz| BDIR
    ROUTER -->|calls| RESTORE
    RESTORE -->|overwrites| DB
    RESTORE -->|overwrites| WORK
    RESTORE -->|triggers| REHYDRATE
    REHYDRATE -->|calls on_provider_changed| AGENT_REG
    REHYDRATE -->|calls reload_channels_from_db| GATEWAY
    REHYDRATE -->|calls reload_from_db| CRON
```

Sources: [dashboard/src/pages/Settings/BackupRestore/index.tsx:155-207]() | [src/octop/api/routers/backup.py:71-138]() | [src/octop/infra/backup/store.py:90-103]() | [src/octop/infra/backup/system_archive.py:61-145]()

---

## System Archive Format & Manifest

Full system archives are structured as gzipped tarballs containing a strict hierarchy of configuration files, database dumps, and workspace subtrees.

### Archive Layout & Manifest Specification
- `manifest.json`: Serialized `BackupManifest` containing versioning, timestamps, home layout paths, and component flags [src/octop/infra/backup/system_archive.py:96-108]()
- `db/octop.db`: SQLite database file or `db/octop.dump` for PostgreSQL custom format dumps [src/octop/infra/backup/system_archive.py:75-81]()
- `config/config.json`: Octop instance configuration [src/octop/infra/backup/system_archive.py:123-126]()
- `config/env`: Environment override file [src/octop/infra/backup/system_archive.py:127-130]()
- `workspaces/{agent_id}/`: Isolated agent workspace directories [src/octop/infra/backup/system_archive.py:139-142]()
- `skill-packages/`: Installed skill bundles [src/octop/infra/backup/system_archive.py:143-144]()

Sources: [src/octop/infra/backup/manifest.py:1-60]() | [src/octop/infra/backup/system_archive.py:52-149]()

---

## Workspace Archive Bundling

Individual agent workspaces can be exported and imported independently as ZIP archives via `export_workspace_zip` and `import_workspace_zip` [src/octop/infra/backup/workspace_archive.py:1-269]().

### Bundling & Tree Traversal
- **Traversal Strategy**: Files are discovered via local filesystem walks (`_list_local_file_paths`) or remote backend directory listings (`_list_via_als` / `_list_via_aglob`) [src/octop/infra/backup/workspace_archive.py:65-142]().
- **Hidden & Runtime Directories**: Full tree serialization captures hidden state such as `.octop`, `.env`, `inbound/`, and `outbound/`, while omitting version control and build caches like `.git`, `__pycache__`, and `node_modules` [src/octop/infra/backup/workspace_archive.py:25-78]().
- **Import Modes**: Supports `merge` (overlay files) and `replace` (clear visible workspace files while preserving critical hidden system state like `.octop/sessions` and `.octop/auth`) [src/octop/infra/backup/workspace_archive.py:145-162]() [tests/unit/backup/test_workspace_archive.py:135-162]().

Sources: [src/octop/infra/backup/workspace_archive.py:1-189]() | [tests/unit/backup/test_workspace_archive.py:19-162]()

---

## Snapshot, Store & Auto-Backup

Backups are managed through disk storage persistence, online database snapshots, and automated background schedulers.

### Storage Management (`store.py`)
- **Directory Location**: Stored in `backups_dir` under `PathLayout` [src/octop/infra/backup/store.py:13-16]().
- **Path Safety**: `normalize_backup_filename` strips directory traversal sequences and validates extensions [src/octop/infra/backup/store.py:56-63]().
- **Operations**: `list_backup_files`, `write_backup_file`, `read_backup_file`, and `delete_backup_file` [src/octop/infra/backup/store.py:66-120]().

### SQLite Online Backup & PostgreSQL Dumps
- **SQLite**: `snapshot_sqlite_file` uses SQLite's online backup API against a read-only URI (`_readonly_sqlite_uri`) to capture consistent data even under heavy write concurrency in WAL mode [src/octop/infra/backup/snapshot.py:28-46]() [tests/unit/backup/test_snapshot.py:20-37]().
- **PostgreSQL**: `dump_postgres` and `restore_postgres` execute native `pg_dump` and `pg_restore` commands [src/octop/infra/backup/pg_dump.py:1-68]().

Sources: [src/octop/infra/backup/store.py:1-120]() | [src/octop/infra/backup/snapshot.py:1-73]() | [src/octop/infra/backup/auto.py:1-90]()

---

## Restore Rehydration

Restoring a system backup overwrites state and rehydrates the running process without requiring a full container restart.

### Rehydration Architecture

```mermaid
graph TD
    subgraph "Execution Space"
        RESTORE_FN["restore_system_backup"]
        POOL["SqlitePool / DatabasePool"]
        REHYDRATE["_rehydrate_runtime_after_restore"]
    end

    subgraph "Subsystem Registry Space"
        AGENT_REG["AgentRegistry.on_provider_changed"]
        GATEWAY["Gateway.reload_channels_from_db"]
        CRON["CronManager.reload_from_db"]
    end

    RESTORE_FN -->|restores DB dump| POOL
    RESTORE_FN -->|invokes| REHYDRATE
    REHYDRATE -->|recompiles graphs| AGENT_REG
    REHYDRATE -->|reloads channels| GATEWAY
    REHYDRATE -->|reschedules jobs| CRON
```

Sources: [src/octop/api/routers/backup.py:66-89]() | [src/octop/infra/backup/system_archive.py:184-340]()

---

## Backup CLI & Dashboard UI

Octop provides both a Click-based CLI and a React dashboard interface for managing backups.

### CLI Commands (`octop backup`)
- `octop backup create`: Generates a full system backup archive [src/octop/cli/commands/backup.py:27-57]().
- `octop backup auto status` / `run`: Inspects or executes scheduled automatic backups [src/octop/cli/commands/backup.py:64-104]().
- `octop backup restore <archive>`: Rehydrates the system from an archive file, with options for config preservation and ownership remapping [src/octop/cli/commands/backup.py:107-146]().

### Dashboard UI (`BackupRestorePanel`)
- **Components**: Lists backup files, displays file sizes and creation timestamps, and provides actions for manual creation, upload (up to 512MB), download, restoration, and deletion [dashboard/src/pages/Settings/BackupRestore/index.tsx:57-270]().
- **Automation Config**: Manages auto-backup toggles, schedules, and retention count limits [dashboard/src/pages/Settings/BackupRestore/index.tsx:163-167]().

Sources: [src/octop/cli/commands/backup.py:1-146]() | [dashboard/src/pages/Settings/BackupRestore/index.tsx:57-291]()

---

# Page: CI/CD & Testing

# CI/CD & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/skills/publish/SKILL.md](.cursor/skills/publish/SKILL.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sync-main-to-develop.yml](.github/workflows/sync-main-to-develop.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [dashboard/src/assets/connectors/baidu-map.png](dashboard/src/assets/connectors/baidu-map.png)
- [dashboard/src/assets/connectors/ctrip-wendao.png](dashboard/src/assets/connectors/ctrip-wendao.png)
- [dashboard/src/assets/connectors/fliggy.png](dashboard/src/assets/connectors/fliggy.png)
- [scripts/release_download_links.py](scripts/release_download_links.py)
- [src/octop/api/routers/chat/notify_ws.py](src/octop/api/routers/chat/notify_ws.py)
- [src/octop/api/routers/chat/ws.py](src/octop/api/routers/chat/ws.py)
- [src/octop/infra/db/repos/proactive_care_config.py](src/octop/infra/db/repos/proactive_care_config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_chat_ws.py](tests/integration/test_chat_ws.py)
- [tests/integration/test_e2e_golden_path.py](tests/integration/test_e2e_golden_path.py)
- [tests/live/test_channel_probe.py](tests/live/test_channel_probe.py)
- [tests/support/app.py](tests/support/app.py)
- [tests/support/http.py](tests/support/http.py)
- [tests/unit/test_release_download_links.py](tests/unit/test_release_download_links.py)

</details>



This page outlines the automation workflows, build systems, and testing strategies employed in the Octop project. The codebase utilizes a combination of GitHub Actions for orchestration, a comprehensive `Makefile` for local development, and a dual-stack testing approach (pytest for Python and Vitest for React).

## Build System & Makefile

The `Makefile` serves as the primary entry point for both local development and CI pipelines. It abstracts complex commands for environment setup, quality checks, and multi-stage builds.

### Key Targets

| Target | Description | Dependencies |
| :--- | :--- | :--- |
| `make dev` | Starts both Vite (frontend) and `octop run` (backend) concurrently. | `npm`, `python` |
| `make build` | Full package build: compiles frontend and generates Python wheel. | `npm`, `build` |
| `make build-frontend` | Builds the React SPA into `src/octop/dashboard` [Makefile:19-19](). | `npm` |
| `make build-wheel` | Generates `.whl` and `sdist` in `dist/` [Makefile:20-20](). | `uv` or `python -m build` |
| `make all` | CI "ship bar": runs linting, typechecking, and unit tests [Makefile:61-62](). | `ruff`, `mypy`, `pytest` |
| `make precommit` | Fast change-aware gate for git pre-commit hook (format-all + lint + typecheck + testmon-scoped tests) [Makefile:63-63](). | `ruff`, `mypy`, `pytest`, `testmon` |

### Data Flow: Build to Distribution
The build process merges the frontend assets into the Python package structure to ensure a single-process deployment model.

1. **Frontend Compilation**: `make build-frontend` executes `npm run build` within the `dashboard/` directory [Makefile:95-101]().
2. **Asset Relocation**: Output is directed to `src/octop/dashboard` [Makefile:19-19]().
3. **Metadata Injection**: `make build-wheel` temporarily replaces `README.md` with a combined `README.pypi.md` containing the changelog [Makefile:103-124]().
4. **Packaging**: The system uses `uv build` (or `python -m build`) to create the final distribution artifacts [Makefile:113-123]().

```mermaid
graph TD
    subgraph "Build System Space"
        A[Makefile] -->|make build-frontend| B[dashboard/ npm run build]
        B -->|Output Dir| C[src/octop/dashboard]
        A -->|make build-wheel| D[pyproject.toml + README.pypi.md]
        D -->|uv build| E[dist/ wheel & sdist]
    end
    Sources: [Makefile:1-176]()
```

Sources: [Makefile:1-176]()

---

## GitHub Actions Workflows

Octop uses GitHub Actions for continuous integration, security scanning, and automated releases.

### Workflow Overview

| Workflow | File | Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| **CI** | `.github/workflows/ci.yml` | Push/PR | Runs `make all` (Lint, Typecheck, Test) across platforms [.github/workflows/ci.yml:1-129](). |
| **Docker Publish** | `.github/workflows/docker-publish.yml` | Tag (`v*`) or `workflow_dispatch` | Builds and pushes Docker images to Docker Hub / GHCR. |
| **Release** | `.github/workflows/release.yml` | Tag (`v*`) or `workflow_dispatch` | Publishes to PyPI and creates GitHub Release [.github/workflows/release.yml:1-170](). |
| **Sync Main Into Develop** | `.github/workflows/sync-main-to-develop.yml` | `workflow_dispatch` | Ensures `main` remains an ancestor of `develop` by merging `main` into `develop` or creating a PR on conflict [.github/workflows/sync-main-to-develop.yml:1-127](). |

### Release & Sync Lifecycle

The release process follows a strict branching strategy to ensure `main` is always a production-ready source of truth.

```mermaid
graph TD
    subgraph "GitHub Actions Space"
        REL[release.yml] -->|publish step| PYPI[PyPI Registry]
        REL -->|github-release step| GHR[GitHub Release]
        REL -->|dispatch| SYNC[sync-main-to-develop.yml]
        SYNC -->|git merge origin/main| DEV[develop Branch]
        CI[.github/workflows/ci.yml] -->|make test| TEST[pytest & Live Tests]
    end
    Sources: [.github/workflows/release.yml:1-170](), [.github/workflows/sync-main-to-develop.yml:1-127](), [.github/workflows/ci.yml:1-129]()
```

The `publish` skill (`.cursor/skills/publish/SKILL.md`) automates the creation of the release branch, version bumping, CHANGELOG generation, and PR creation [.cursor/skills/publish/SKILL.md:1-264](). After the release PR is merged into `main`, version tags trigger `release.yml` [.github/workflows/release.yml:1-170]() which handles PyPI publication and triggers `sync-main-to-develop.yml` [.github/workflows/sync-main-to-develop.yml:1-127]() to keep `develop` up to date [CONTRIBUTING.md:69-74]().

Sources: [.github/workflows/ci.yml:1-129](), [.github/workflows/release.yml:1-170](), [.github/workflows/sync-main-to-develop.yml:1-127](), [CONTRIBUTING.md:69-74](), [.cursor/skills/publish/SKILL.md:1-264]()

---

## Backend Testing (pytest)

The backend test suite is divided into unit, integration, and live categories, utilizing `pytest` markers for selection.

### Test Structure & Layout
- **Unit Tests**: Located in `tests/unit/`, focusing on isolated logic and component behavior.
- **Integration Tests**: Located in `tests/integration/` (such as `tests/integration/test_chat_ws.py`), verifying database interactions, WebSocket chat rebinds, and turn streaming [tests/integration/test_chat_ws.py:1-185]().
- **Live Tests**: Marked with `@pytest.mark.live` (e.g., `tests/live/test_channel_probe.py`), these require active provider credentials (such as Feishu or WeChat iLink) and are executed via `make test-live` [tests/live/test_channel_probe.py:1-87]().

### Fixtures and Isolation
Configured in `tests/conftest.py`, pytest utilizes hooks to manage slow test categorization (`_SLOW_TEST_MODULES`), proactive care loop suspensions during unit execution, and isolated user home directories (`_isolated_user_home`) to prevent interference between xdist workers [tests/conftest.py:1-101]().

```mermaid
graph TD
    subgraph "Pytest Execution Space"
        CFG[tests/conftest.py] -->|autouse| ISO[_isolated_user_home]
        CFG -->|autouse| SUS[_suspend_proactive_care_loops]
        TESTS[pytest run] -->|unit/integration| INT[tests/integration/test_chat_ws.py]
        TESTS -->|live markers| LIVE[tests/live/test_channel_probe.py]
    end
    Sources: [tests/conftest.py:1-101](), [tests/integration/test_chat_ws.py:1-185](), [tests/live/test_channel_probe.py:1-87]()
```

Sources: [tests/conftest.py:1-101](), [tests/integration/test_chat_ws.py:1-185](), [tests/live/test_channel_probe.py:1-87]()

---

## Local Quality Gates & Pre-commit Hook

To maintain code hygiene without slowing down the commit loop, Octop provides a local pre-commit hook script `.githooks/pre-commit` [.githooks/pre-commit:1-64]().

### Pre-Commit Data Flow
1. **Change Detection**: Inspects staged changes via `git diff --cached --name-only` [.githooks/pre-commit:22-28](). If changes are documentation-only (`README.md`, etc.), code quality checks are bypassed [.githooks/pre-commit:18-32]().
2. **Quality Target**: Executes `make precommit` which runs code formatting, linting, typechecking, and `testmon`-scoped unit tests [.githooks/pre-commit:41-42]().
3. **Index Refresh**: Automatically re-adds formatted files to the staging area to prevent worktree vs index drift [.githooks/pre-commit:44-56]().
4. **Dashboard Build**: Triggers `npm run build` inside the `dashboard/` directory [.githooks/pre-commit:58-62]().

Sources: [.githooks/pre-commit:1-64](), [Makefile:1-176]()

---

## Code Quality Standards

The project enforces strict linting and formatting rules across the monorepo.

### Python (Backend)
- **Ruff**: Used for linting and formatting source and test paths [Makefile:64-65]().
- **Mypy**: Enforces strict typing checks on `src/octop` [Makefile:66-66]().

### TypeScript (Frontend)
- **ESLint & Prettier**: Enforce lint and format guidelines.
- **TSC**: Verifies frontend project references in `noEmit` mode [Makefile:73-73]().

Sources: [Makefile:61-79](), [AGENTS.md:41-54]()

---

# Page: Desktop App (Wails/Go)

# Desktop App (Wails/Go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/octop-desktop.yml](.github/workflows/octop-desktop.yml)
- [dashboard/src/components/BrowserWorkspace/ChatBrowserPanel.module.less](dashboard/src/components/BrowserWorkspace/ChatBrowserPanel.module.less)
- [dashboard/src/components/PwaInstallPrompt/index.test.tsx](dashboard/src/components/PwaInstallPrompt/index.test.tsx)
- [dashboard/src/components/PwaInstallPrompt/index.tsx](dashboard/src/components/PwaInstallPrompt/index.tsx)
- [dashboard/src/hooks/useDesktopChrome.ts](dashboard/src/hooks/useDesktopChrome.ts)
- [dashboard/src/styles/layout.css](dashboard/src/styles/layout.css)
- [dashboard/src/utils/desktopChrome.test.ts](dashboard/src/utils/desktopChrome.test.ts)
- [dashboard/src/utils/desktopChrome.ts](dashboard/src/utils/desktopChrome.ts)
- [desktop/README.md](desktop/README.md)
- [desktop/package-release.sh](desktop/package-release.sh)
- [desktop/portable/AGENT_ELECTRON_INTEGRATION.md](desktop/portable/AGENT_ELECTRON_INTEGRATION.md)
- [desktop/portable/README.md](desktop/portable/README.md)
- [desktop/portable/_common.sh](desktop/portable/_common.sh)
- [desktop/portable/package.sh](desktop/portable/package.sh)
- [desktop/src/.gitignore](desktop/src/.gitignore)
- [desktop/src/assets/index.html](desktop/src/assets/index.html)
- [desktop/src/assets/tray-icon-template.png](desktop/src/assets/tray-icon-template.png)
- [desktop/src/assets/tray-icon.png](desktop/src/assets/tray-icon.png)
- [desktop/src/build/Taskfile.yml](desktop/src/build/Taskfile.yml)
- [desktop/src/build/appicon-macos.png](desktop/src/build/appicon-macos.png)
- [desktop/src/build/appicon.png](desktop/src/build/appicon.png)
- [desktop/src/build/config.yml](desktop/src/build/config.yml)
- [desktop/src/build/darwin/Info.dev.plist](desktop/src/build/darwin/Info.dev.plist)
- [desktop/src/build/darwin/Info.plist](desktop/src/build/darwin/Info.plist)
- [desktop/src/build/darwin/Taskfile.yml](desktop/src/build/darwin/Taskfile.yml)
- [desktop/src/build/linux/Taskfile.yml](desktop/src/build/linux/Taskfile.yml)
- [desktop/src/build/stamp_version.py](desktop/src/build/stamp_version.py)
- [desktop/src/build/windows/Taskfile.yml](desktop/src/build/windows/Taskfile.yml)
- [desktop/src/build/windows/nsis/project.nsi](desktop/src/build/windows/nsis/project.nsi)
- [desktop/src/build/windows/nsis/wails_tools.nsh](desktop/src/build/windows/nsis/wails_tools.nsh)
- [desktop/src/build/windows/wails.exe.manifest](desktop/src/build/windows/wails.exe.manifest)
- [desktop/src/desktop_copy.go](desktop/src/desktop_copy.go)
- [desktop/src/desktop_copy_test.go](desktop/src/desktop_copy_test.go)
- [desktop/src/download.go](desktop/src/download.go)
- [desktop/src/download_test.go](desktop/src/download_test.go)
- [desktop/src/embed_portable.go](desktop/src/embed_portable.go)
- [desktop/src/icons_darwin.go](desktop/src/icons_darwin.go)
- [desktop/src/icons_other.go](desktop/src/icons_other.go)
- [desktop/src/main.go](desktop/src/main.go)
- [desktop/src/portable_upgrade.go](desktop/src/portable_upgrade.go)
- [desktop/src/portable_upgrade_test.go](desktop/src/portable_upgrade_test.go)
- [desktop/src/settings.go](desktop/src/settings.go)
- [desktop/src/settings_window.go](desktop/src/settings_window.go)
- [desktop/src/window_chrome_test.go](desktop/src/window_chrome_test.go)
- [src/octop/infra/utils/ssrf_guard.py](src/octop/infra/utils/ssrf_guard.py)
- [tests/integration/test_provider_test_draft.py](tests/integration/test_provider_test_draft.py)
- [tests/unit/desktop/test_stamp_version.py](tests/unit/desktop/test_stamp_version.py)
- [tests/unit/providers/test_codex_oauth.py](tests/unit/providers/test_codex_oauth.py)

</details>



## Purpose and Scope

This page covers the technical architecture and implementation of the Octop desktop application, built using **Wails v3** and **Go**. The desktop shell embeds a pre-compiled Python "green portable" runtime, launches and supervises the Octop server backend as a subprocess, provides native system tray integration, manages preferences/settings, and coordinates cross-platform packaging for Windows (NSIS installer), macOS (drag-to-Applications DMG), and Linux.

Sources: `[desktop/README.md:1-11]()`

---

## 1. Architecture & Core Lifecycle (`main.go`)

The Wails application is centered around the `App` struct defined in `desktop/src/main.go`. It implements Wails service contracts, manages window states (`window`, `settingsWindow`), controls a `settingsStore`, monitors system sleep (`sleepGuard`), and tracks the spawned backend process (`exec.Cmd`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        Main["main() [desktop/src/main.go:289-312]"] --> Store["settingsStore [desktop/src/main.go:29]"]
        Main --> AppInit["application.New [desktop/src/main.go:292]"]
        AppInit --> Boot["App.boot() [desktop/src/main.go:159-196]"]
        Boot --> Ensure["ensurePortable() [desktop/src/download.go:36-68]"]
        Boot --> Start["startOctop() [desktop/src/main.go:182]"]
        Start --> Health["waitHealth() [desktop/src/main.go:191]"]
        Health --> Show["showDashboard() [desktop/src/main.go:198-210]"]
    end
    subnat["Natural Language Space"]
        UserLaunch["User launches app"] --> Main
        AppLifecycle["Lifecycle management"] --> Boot
        Subprocess["Subprocess supervision"] --> Start
    end

    UserLaunch --- Main
    AppLifecycle --- Boot
    Subprocess --- Start

    style Main fill:#fff,stroke:#333,stroke-width:2px
    style Boot fill:#fff,stroke:#333,stroke-width:2px
    style Start fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Natural Language Space to Code Entity Space mapping for application boot initialization.*

Sources: `[desktop/src/main.go:25-52]`, `[desktop/src/main.go:159-196]()`

### Key App Methods
- `ServiceShutdown()`: Stops the sleep prevention guard, extracts and terminates the backend process via `stopOctop(cmd)` `[desktop/src/main.go:44-52]()`.
- `GetSettingsStatus()` / `SaveSettings()`: Coordinates Wails autostart status with persistent store settings `[desktop/src/main.go:58-98]()`.
- `boot()`: Checks for external dev override URLs (`OCTOP_DESKTOP_URL`), invokes `ensurePortable()`, spawns the local Python backend, and waits for health probe success before loading the URL into the webview window `[desktop/src/main.go:159-196]()`.
- `onTrayLeftClick()`: Implements double-click detection (within `400ms`) to toggle the main window visibility or bring it to focus `[desktop/src/main.go:22-38]`, `[desktop/src/main.go:241-261]()`.

Sources: `[desktop/src/main.go:44-98]`, `[desktop/src/main.go:159-196]`, `[desktop/src/main.go:241-261]()`

---

## 2. Embedded Runtime Management & Upgrades (`download.go`)

The desktop shell manages the CPython runtime distribution (`~/.octop/portable/`) through functions in `desktop/src/download.go`. 

```mermaid
graph TD
    StartCheck["ensurePortable() [desktop/src/download.go:36-68]"] --> IsReady{"launchReady(root) [desktop/src/download.go:18-27]"}
    IsReady -->|No| FirstExtract["extractPortable() [desktop/src/download.go:217-233]"]
    IsReady -->|Yes| CheckVersion["Compare bundled vs current version [desktop/src/download.go:40-42]"]
    CheckVersion -->|Bundled newer| BackupDB["backupSQLiteBeforeUpgrade() [desktop/src/download.go:47]"]
    BackupDB --> Replace["replacePortable() [desktop/src/download.go:70-100]"]
    CheckVersion -->|Current up-to-date| UseExisting["Use existing runtime [desktop/src/download.go:43-44]"]

    style StartCheck fill:#fff,stroke:#333,stroke-width:2px
    style Replace fill:#fff,stroke:#333,stroke-width:2px
    style BackupDB fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Runtime extraction, version comparison, and safe upgrade flow with SQLite backup.*

Sources: `[desktop/src/download.go:18-100]()`

### Implementation Details
- `launchReady(root)`: Verifies the existence of `launch.py` and a valid executable python binary `[desktop/src/download.go:18-27]()`.
- `ensurePortable()`: Compares the extracted runtime version against the bundled archive version. If a newer bundled version exists, it triggers a SQLite backup (`backupSQLiteBeforeUpgrade`) before replacing the directory atomically via `replacePortable()` `[desktop/src/download.go:36-68]()`.
- `replacePortable(root)`: Implements an atomic directory swap using `.new` and `.previous` staging directories to prevent partial write corruption `[desktop/src/download.go:70-100]()`.

Sources: `[desktop/src/download.go:18-100]()`

---

## 3. Build Systems & Taskfiles

Cross-platform builds are managed via Taskfiles and platform-specific packaging configurations.

### Windows NSIS Packaging
Windows builds run through `desktop/src/build/windows/Taskfile.yml`, generating a signed or version-stamped executable and bundling it into an NSIS installer using `project.nsi` `[desktop/src/build/windows/Taskfile.yml:43-70]()`, `[desktop/src/build/windows/nsis/project.nsi:1-100]()`.
- `build`: Compiles the Go binary with production flags (`-tags production -trimpath -ldflags="-w -s -H windowsgui"`) `[desktop/src/build/windows/Taskfile.yml:7-31]()`.
- `create:nsis:installer`: Generates WebView2 bootstrapper dependencies, writes version defines via `stamp_version.py`, and invokes `makensis` on `project.nsi` `[desktop/src/build/windows/Taskfile.yml:71-106]()`.

Sources: `[desktop/src/build/windows/Taskfile.yml:7-106]`, `[desktop/src/build/windows/nsis/project.nsi:1-100]()`

### macOS DMG Packaging
macOS builds are managed by `desktop/src/build/darwin/Taskfile.yml` `[desktop/src/build/darwin/Taskfile.yml:1-175]()`.
- `build`: Compiles with CGO enabled and deployment target set to `12.0` `[desktop/src/build/darwin/Taskfile.yml:7-27]()`.
- `package`: Stages the `.app` bundle, injects the portable zip into `Contents/Resources`, creates a temporary read-write DMG via `hdiutil`, applies custom Finder icon positioning and background wallpaper via AppleScript, and converts it to a compressed read-only release DMG `[desktop/src/build/darwin/Taskfile.yml:28-152]()`.

Sources: `[desktop/src/build/darwin/Taskfile.yml:7-152]()`

---

## 4. Version Stamping & Metadata (`stamp_version.py`)

The script `desktop/src/build/stamp_version.py` injects PEP440-compliant product versions and maps them to Windows-compatible 4-part numeric versions (`X.X.X.X`) required by PE headers, manifests, and NSIS installers `[desktop/src/build/stamp_version.py:1-168]()`.

```mermaid
graph TD
    Input["Input Version String (e.g. 1.0.2b1) [desktop/src/build/stamp_version.py:47]"] --> Check["should_stamp() [desktop/src/build/stamp_version.py:40-43]"]
    Check -->|Valid| Map["four_part_version() [desktop/src/build/stamp_version.py:45-60]"]
    Map -->|Mapping to X.X.X.X| Outputs["Outputs:"]
    Outputs --> WinJSON["stamp_info_json() [desktop/src/build/stamp_version.py:71-84]"]
    Outputs --> WinManifest["stamp_manifest() [desktop/src/build/stamp_version.py:86-100]"]
    Outputs --> NSISDef["write_nsis_defines() [desktop/src/build/stamp_version.py:102-117]"]

    style Input fill:#fff,stroke:#333,stroke-width:2px
    style Map fill:#fff,stroke:#333,stroke-width:2px
    style Outputs fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram: Version stamping pipeline translating PEP440 versions into target platform structures.*

Sources: `[desktop/src/build/stamp_version.py:1-168]()`

### Core Functions
- `four_part_version(version)`: Parses semver or PEP440 pre-releases (e.g., `1.0.2b1`) and returns a padded 4-part numeric string (`1.0.2.0`) for Windows binary headers `[desktop/src/build/stamp_version.py:45-60]()`.
- `stamp_info_json()`: Updates PE metadata resource JSON files with fixed file versions and product versions `[desktop/src/build/stamp_version.py:71-84]()`.
- `write_nsis_defines()`: Emits `!define` statements (`INFO_PRODUCTVERSION` and `INFO_FILEVERSION`) into `version_defines.nsh` for inclusion in the NSIS compiler script `[desktop/src/build/stamp_version.py:102-117]()`.

Sources: `[desktop/src/build/stamp_version.py:45-117]()`

---

# Page: fnOS Packaging (.fpk)

# fnOS Packaging (.fpk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-tag-on-release.yml](.github/workflows/auto-tag-on-release.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/fnos-build-fpk.yml](.github/workflows/fnos-build-fpk.yml)
- [fnos/README.md](fnos/README.md)
- [fnos/docker/Dockerfile](fnos/docker/Dockerfile)
- [fnos/docker/app/docker/docker-compose.yaml](fnos/docker/app/docker/docker-compose.yaml)
- [fnos/docker/manifest](fnos/docker/manifest)
- [scripts/build-fpk.sh](scripts/build-fpk.sh)

</details>



## Purpose and Scope
This document covers the technical implementation of Octop packaging for 飞牛 fnOS (FnOS NAS), detailing the dual-architecture approach (`.fpk` packages for Docker-backed deployments and native Python 3.12 installations), metadata manifests, lifecycle and configuration scripts, the local packaging script `scripts/build-fpk.sh` utilizing `fnpack`, and the automated CI/CD pipeline defined in `.github/workflows/fnos-build-fpk.yml` [fnos/README.md:1-44](), [.github/workflows/fnos-build-fpk.yml:1-39](), [scripts/build-fpk.sh:1-30]().

---

## 1. Package Layouts and Architectures

Octop delivers three distinct `.fpk` archive variants targeting different CPU architectures and runtime models on FnOS [fnos/README.md:30-44]():

| Package Variant | Filename Pattern | Size / Runtime | Dependencies |
|-----------------|------------------|----------------|--------------|
| **Docker Edition** | `Octop-fnos-docker-<ver>.fpk` | ~340 KB (Compose + Manifest) | Host Docker daemon, `ghcr.io` connectivity [fnos/README.md:36]() |
| **Native x86_64** | `Octop-fnos-native-<ver>.fpk` | ~200 MB (Python site-packages + Frontend) | FnOS Python 3.12 runtime [fnos/README.md:37]() |
| **Native ARM64** | `Octop-fnos-native-arm64-<ver>.fpk` | ~200 MB (AArch64 site-packages) | FnOS Python 3.12 runtime on ARM [fnos/README.md:38]() |

The internal layout of the package repository separates Docker and Native assets [fnos/README.md:45-81]():
- `fnos/docker/`: Contains the `docker-project` layout including `manifest`, lifecycle scripts under `cmd/`, privilege/resource declarations under `config/`, installation wizards under `wizard/`, and the compose deployment bundle under `app/docker/` [fnos/README.md:50-69]().
- `fnos/native/`: Contains the native app layout bundling the launcher `bin/octop`, config templates, UI desktop shortcuts, and lifecycle scripts [fnos/README.md:70-80]().

Sources: [fnos/README.md:1-81]().

---

## 2. Manifests and Runtime Initialization

### Docker Package Manifest (`fnos/docker/manifest`)
The Docker FPK uses a key-value flat file format (`manifest`) declaring application identity, port bindings, and UI launcher properties [fnos/docker/manifest:1-15]():
- `appname=octop` [fnos/docker/manifest:1]()
- `platform=all` [fnos/docker/manifest:6]()
- `service_port=8088` [fnos/docker/manifest:12]()
- `desktop_uidir=ui` and `desktop_applaunchname=octop.Application` [fnos/docker/manifest:10-11]()

### Docker Compose Configuration (`fnos/docker/app/docker/docker-compose.yaml`)
The underlying service definition pulls the pre-built multi-architecture image from GitHub Container Registry (`ghcr.io/tencentcloud/octop`) and maps persistent storage via FnOS data sharing paths [fnos/docker/app/docker/docker-compose.yaml:1-31]()]:
- `image: ghcr.io/tencentcloud/octop:1.0.2b5` (dynamically updated during packaging) [fnos/docker/app/docker/docker-compose.yaml:3]()
- `entrypoint: ["bash", "/usr/local/bin/fnos-boot.sh"]` [fnos/docker/app/docker/docker-compose.yaml:11]()
- Volume mappings linking `${TRIM_DATA_SHARE_PATHS}/.octop` to `/data/.octop` [fnos/docker/app/docker/docker-compose.yaml:12-15]()
- HTTP healthcheck probe inspecting `/api/health` and verifying `users_loaded >= 1` [fnos/docker/app/docker/docker-compose.yaml:22-30]()

Sources: [fnos/docker/manifest:1-15](), [fnos/docker/app/docker/docker-compose.yaml:1-31]().

---

## Diagram 1: FPK Compilation & Packaging Pipeline

The following diagram bridges the natural language conceptual space of package creation to the code entities within `scripts/build-fpk.sh` and `fnpack`.

```mermaid
graph TD
    A["PyprojectConfig"] -->|"Read version"| B["build-fpk.sh"]
    C["FnpackBinary"] -->|"Download / Cache"| B
    B -->|"Inject Version"| D["ManifestFile"]
    B -->|"Rewrite Tag"| E["DockerComposeYAML"]
    B -->|"Execute build"| F["fnpackCLI"]
    F -->|"Validate & Archive"| G["OutputFPKArchive"]

    sub5["Code Entities"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [scripts/build-fpk.sh:31-186]()

---

## 3. Build Script (`build-fpk.sh`) & `fnpack` Integration

Local and automated `.fpk` generation is driven by `scripts/build-fpk.sh` [scripts/build-fpk.sh:1-30]().

### Key Execution Steps
1. **Version Extraction**: Parses the PEP 440 compliant version string from `pyproject.toml` [scripts/build-fpk.sh:41-49]().
2. **Fnpack CLI Acquisition**: Locates or downloads the official `fnpack` CLI from `https://static2.fnnas.com/fnpack/` into `.verify/` with exponential backoff and retry logic [scripts/build-fpk.sh:60-98]().
3. **Workspace Staging**: Copies package directories into a temporary build path (`$TMP/$KIND`) [scripts/build-fpk.sh:121-125]().
4. **Metadata Injection**: Patches the `manifest` file `version=` parameter and writes architecture markers (`cmd/fpk-arch`) [scripts/build-fpk.sh:133-157]().
5. **Docker Compose Tag Alignment**: Replaces the placeholder image tag in `docker-compose.yaml` with the target release tag [scripts/build-fpk.sh:160-167]().
6. **Archiving**: Invokes `$FNPACK build --directory $DIR` to produce the double-layer gzip `.fpk` bundle containing the outer metadata structure and inner `app.tgz` [scripts/build-fpk.sh:170-186]().

Sources: [scripts/build-fpk.sh:1-193]().

---

## 4. GitHub Actions Workflow (`fnos-build-fpk.yml`)

The CI/CD pipeline `.github/workflows/fnos-build-fpk.yml` automates multi-architecture verification and package publishing [.-github/workflows/fnos-build-fpk.yml:1-39]().

### Pipeline Job Graph
- `version`: Extracts the version string and target tag from `pyproject.toml` [.-github/workflows/fnos-build-fpk.yml:40-74]()
- `ensure-image`: Polls `docker buildx imagetools inspect` for the matching multi-arch image on GHCR published by `docker-publish.yml` [.-github/workflows/fnos-build-fpk.yml:75-110]()
- `fpk`: Caches `fnpack`, runs `scripts/build-fpk.sh docker`, and uploads the artifact [.-github/workflows/fnos-build-fpk.yml:111-137]()
- `native` / `native-arm64`: Downloads the matching wheel or builds from source (including frontend compilation with Node.js 20) before invoking `fnpack` [.-github/workflows/fnos-build-fpk.yml:138-205]()

Sources: [.github/workflows/fnos-build-fpk.yml:1-205](), [.github/workflows/docker-publish.yml:1-182]().

---

## Diagram 2: GitHub Actions FPK Release & Synchronization Flow

This diagram illustrates how GitHub Actions jobs coordinate image publication, wheel reuse, and FPK assembly.

```mermaid
graph TD
    A["AutoTagOnRelease"] -->|"Trigger Dispatch"| B["fnos-build-fpk.yml"]
    B -->|"Job: version"| C["ReadPyprojectToml"]
    B -->|"Job: ensure-image"| D["DockerBuildxInspect"]
    B -->|"Job: fpk"| E["BuildDockerFPK"]
    B -->|"Job: native"| F["DownloadReleaseWheel"]
    E -->|"Artifact"| G["GitHubReleaseUpload"]
    F -->|"Artifact"| G

    sub6["Workflow Pipeline Entities"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/fnos-build-fpk.yml:1-23](), [.github/workflows/auto-tag-on-release.yml:1-82]()

---

## Sources
- `fnos/README.md`: [fnos/README.md:1-111]()
- `.github/workflows/fnos-build-fpk.yml`: [.github/workflows/fnos-build-fpk.yml:1-205]()
- `.github/workflows/docker-publish.yml`: [.github/workflows/docker-publish.yml:1-182]()
- `.github/workflows/auto-tag-on-release.yml`: [.github/workflows/auto-tag-on-release.yml:1-82]()
- `scripts/build-fpk.sh`: [scripts/build-fpk.sh:1-193]()
- `fnos/docker/Dockerfile`: [fnos/docker/Dockerfile:1-109]()
- `fnos/docker/app/docker/docker-compose.yaml`: [fnos/docker/app/docker/docker-compose.yaml:1-31]()
- `fnos/docker/manifest`: [fnos/docker/manifest:1-15]()

---

# Page: Proactive Care & Cron Automation

# Proactive Care & Cron Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/preferences.ts](dashboard/src/api/modules/preferences.ts)
- [dashboard/src/hooks/useDashboardPushToast.module.less](dashboard/src/hooks/useDashboardPushToast.module.less)
- [dashboard/src/hooks/useDashboardPushToast.tsx](dashboard/src/hooks/useDashboardPushToast.tsx)
- [dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx](dashboard/src/pages/Chat/components/MinimalAgentSessionNav.tsx)
- [dashboard/src/pages/Chat/hooks/chatStore.history.test.ts](dashboard/src/pages/Chat/hooks/chatStore.history.test.ts)
- [dashboard/src/pages/Chat/hooks/useChat.history.test.ts](dashboard/src/pages/Chat/hooks/useChat.history.test.ts)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx](dashboard/src/pages/Chat/hooks/useChatNavigation.test.tsx)
- [dashboard/src/pages/Chat/hooks/useChatNavigation.ts](dashboard/src/pages/Chat/hooks/useChatNavigation.ts)
- [dashboard/src/utils/dashboardPushToast.test.ts](dashboard/src/utils/dashboardPushToast.test.ts)
- [dashboard/src/utils/dashboardPushToast.ts](dashboard/src/utils/dashboardPushToast.ts)
- [src/octop/api/routers/preferences.py](src/octop/api/routers/preferences.py)
- [src/octop/infra/cron/delivery.py](src/octop/infra/cron/delivery.py)
- [src/octop/infra/cron/manager.py](src/octop/infra/cron/manager.py)
- [src/octop/infra/cron/trigger.py](src/octop/infra/cron/trigger.py)
- [src/octop/infra/proactive/scheduler.py](src/octop/infra/proactive/scheduler.py)
- [src/octop/infra/server.py](src/octop/infra/server.py)
- [src/octop/infra/users/preferences.py](src/octop/infra/users/preferences.py)
- [tests/integration/test_preferences_api.py](tests/integration/test_preferences_api.py)
- [tests/unit/cron/test_cron_delivery.py](tests/unit/cron/test_cron_delivery.py)
- [tests/unit/cron/test_cron_manager.py](tests/unit/cron/test_cron_manager.py)
- [tests/unit/cron/test_cron_trigger.py](tests/unit/cron/test_cron_trigger.py)
- [tests/unit/gateway/test_gateway_push.py](tests/unit/gateway/test_gateway_push.py)
- [tests/unit/proactive/test_scheduler.py](tests/unit/proactive/test_scheduler.py)
- [tests/unit/test_logging.py](tests/unit/test_logging.py)
- [tests/unit/users/test_preferences.py](tests/unit/users/test_preferences.py)

</details>



Octop provides a robust automation layer combining traditional time-based scheduling (`CronManager`) with intelligent, memory-driven engagement (`ProactiveCareService`). This subsystem allows agents to operate autonomously, executing scheduled maintenance, running periodic prompts, and initiating proactive care messages derived from long-term memory episodes.

As a parent page, this section introduces the high-level architecture. For detailed technical specifications, implementations, and API references, see the child pages:
- [Cron Jobs & Scheduling](#8.1) — Cron job model, trigger parsing, `CronManager` lifecycle, delivery execution, and dashboard controls.
- [Proactive Care Pipeline](#8.2) — `ProactiveCareScheduler`, config repository, episode selection, LLM generation, and multi-channel push delivery.

---

## Proactive Care Pipeline

The proactive care system gives agents "digital life" by analyzing historical memory episodes and pushing contextual care messages to users without requiring direct incoming prompts [src/octop/infra/proactive/service.py:3-11](). The pipeline handles candidate retrieval, deduplication via `CarePushRepo`, episode selection via `EpisodePicker`, personality alignment using workspace files like `SOUL.md`, and dispatch through the `Gateway` [src/octop/infra/proactive/service.py:140-194]().

### Proactive Care Logic Flow
The following diagram bridges the natural language concepts of user history and agent personality to the underlying code entities in the proactive care execution path.

**Diagram: ProactiveCare Pipeline Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User History"] --> B["Agent Personality"]
        B --> C["Care Message"]
    end

    subgraph "Code Entity Space"
        direction TB
        DB_Episodes[("Memory Episodes")]
        Repo_Push["CarePushRepo"]
        Picker["EpisodePicker"]
        LLM_Call["ainvoke_text"]
        GWay["Gateway"]

        DB_Episodes -- "list_episodes()" --> Picker
        Repo_Push -- "list_pushed_episode_ids()" --> Picker
        Picker -- "pick()" --> LLM_Call
        LLM_Call -- "push_text_from_session()" --> GWay
    end

    A -.-> DB_Episodes
    B -.-> LLM_Call
    C -.-> GWay
```
Sources: `[src/octop/infra/proactive/service.py:83-112]()`, `[src/octop/infra/proactive/picker.py:107-111]()`

For deep dives into the scheduler, prompt generation logic, and push channels, see [Proactive Care Pipeline](#8.2).

---

## Cron Automation & Scheduling

Recurring tasks, scheduled agent execution, and system maintenance are managed globally by the `CronManager` singleton, which wraps `APScheduler` [src/octop/infra/cron/manager.py:10-57](). It processes flexible trigger expressions—including intervals, cron crontab specifications with Unix weekday semantics, and single-shot dates—and routes execution through `CronDeliveryService` to ensure messages are properly checkpointed and delivered [src/octop/infra/cron/trigger.py:60-76](), [src/octop/infra/cron/delivery.py:49-88]().

### Cron Execution Flow
The sequence below illustrates how user-defined or system-scheduled cron triggers flow from `APScheduler` through delivery orchestration to the agent framework and gateway push channels.

**Diagram: Cron Job Execution & Management**
```mermaid
sequenceDiagram
    participant Web as "Dashboard (CronJobsPage)"
    participant API as "cron.py (FastAPI)"
    participant CM as "CronManager (APScheduler)"
    participant GWay as "Gateway (GlobalProcessor)"
    participant DB as "Database (cron_jobs table)"

    Web->>API: POST /api/cron/jobs (CronCreateSpec)
    API->>CM: create(spec)
    CM->>DB: INSERT cron_jobs
    CM->>CM: _schedule(CronJobRow)
    CM-->>API: CronJobRow
    API-->>Web: 201 Created

    Note over CM: APScheduler Trigger Fires

    CM->>CM: _run_job(CronJobRow)
    CM->>GWay: gateway.send(prompt, session_key)
    GWay->>GWay: Process via Agent Graph
    GWay-->>CM: Execution Result
    CM->>DB: UPDATE cron_jobs (last_run_at, last_status)
```
Sources: `[src/octop/api/routers/cron.py:67-90]()`, `[src/octop/infra/cron/manager.py:114-137]()`, `[src/octop/infra/cron/manager.py:256-265]()`

For full details on schedule parsing rules, error handling, session locking, and dashboard management, see [Cron Jobs & Scheduling](#8.1).

---

# Page: Cron Jobs & Scheduling

# Cron Jobs & Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/pages/Control/CronJobs/components/columns.tsx](dashboard/src/pages/Control/CronJobs/components/columns.tsx)
- [dashboard/src/pages/Control/CronJobs/index.module.less](dashboard/src/pages/Control/CronJobs/index.module.less)
- [dashboard/src/pages/Control/CronJobs/index.tsx](dashboard/src/pages/Control/CronJobs/index.tsx)
- [src/octop/infra/cron/manager.py](src/octop/infra/cron/manager.py)
- [src/octop/infra/cron/trigger.py](src/octop/infra/cron/trigger.py)
- [tests/unit/cron/test_cron_manager.py](tests/unit/cron/test_cron_manager.py)
- [tests/unit/cron/test_cron_trigger.py](tests/unit/cron/test_cron_trigger.py)

</details>



This page documents Octop's cron automation and scheduling subsystem. It covers the core cron job data model, natural-language and crontab trigger parsing, the process-wide `CronManager` lifecycle backed by APScheduler, job execution and delivery flows, the backend cron APIs, and the dashboard Cron Jobs page.

---

## 1. Cron Job Model & Data Structures

Octop schedules background tasks using the `CronManager` control plane, which persists job definitions in the SQLite/PostgreSQL database and coordinates execution through APScheduler.

A job definition is created via the `CronCreateSpec` dataclass [src/octop/infra/cron/manager.py:37-54] and stored in the database. Key fields include:
- `cron_id`: Unique identifier (ULID) for the scheduled task [src/octop/infra/cron/manager.py:40].
- `agent_id`: The expert/agent assigned to execute the prompt [src/octop/infra/cron/manager.py:41].
- `user_id`: The owning user context [src/octop/infra/cron/manager.py:42].
- `trigger`: Schedule spec string (e.g., `interval:60`, `cron:0 9 * * *`, `date:...`) [src/octop/infra/cron/manager.py:43].
- `prompt`: The instruction payload delivered to the agent or channel [src/octop/infra/cron/manager.py:44].
- `task_type`: Execution mode, normalized to either `agent` execution or plain `text` delivery [src/octop/infra/cron/manager.py:49].
- `session_key`: Thread or session key governing conversation context continuity [src/octop/infra/cron/manager.py:46].
- `enabled`: Boolean toggle indicating whether the job is active [src/octop/infra/cron/manager.py:51].

Sources: [src/octop/infra/cron/manager.py:37-54]()

---

## 2. Natural-Language & Crontab Trigger Parsing

Trigger strings are parsed into concrete APScheduler trigger instances via `build_trigger()` in `src/octop/infra/cron/trigger.py` [src/octop/infra/cron/trigger.py:69-109]. Supported formats include:
- `interval:N`: Fires every $N$ positive seconds using `IntervalTrigger` [src/octop/infra/cron/trigger.py:89-97]. Zero or negative intervals are rejected with `OctopError` to prevent unbounded hot loops [src/octop/infra/cron/trigger.py:120-125].
- `cron:EXPRESSION`: Standard crontab format using `CronTrigger.from_crontab()` [src/octop/infra/cron/trigger.py:98-99]. Octop translates numeric Unix weekdays (including ranges like `1-5`, steps like `*/2`, and aliases) via `_unix_day_of_week()` to ensure compatibility with APScheduler [src/octop/infra/cron/trigger.py:26-58].
- `date:ISO_TIME`: One-off absolute execution dates using `DateTrigger` [src/octop/infra/cron/trigger.py:100-102].
- `agently:INSTANCE_ID`: External event sources via `AgentlyMailTrigger` [src/octop/infra/cron/trigger.py:85-88].

```mermaid
graph TD
    UserSpec["User Trigger Spec String (\"cron:0 9 * * *\")"] --> BuildTrigger["build_trigger(spec, timezone)"]
    BuildTrigger --> CheckKind{Kind Prefix}
    CheckKind -->|"interval:"| IntTrig["IntervalTrigger(seconds)"]
    CheckKind -->|"cron:"| CronTrig["_cron_trigger_from_unix_crontab()"]
    CronTrig --> UnixParse["_unix_day_of_week(expression)"]
    UnixParse --> APSchedCron["CronTrigger.from_crontab()"]
    CheckKind -->|"date:"| DateTrig["DateTrigger(run_date, timezone)"]
    CheckKind -->|"agently:"| MailTrig["AgentlyMailTrigger(instance_id)"]
    
    IntTrig --> Output["BaseTrigger instance"]
    APSchedCron --> Output
    DateTrig --> Output
    MailTrig --> Output

    sub.text["Natural Language Space to Code Entity Space"]
    style sub.text fill:none,stroke:none
```
*Sources: [src/octop/infra/cron/trigger.py:15-108](), [tests/unit/cron/test_cron_trigger.py:16-153]()*

---

## 3. CronManager Lifecycle & APScheduler Integration

The `CronManager` class is a process-wide singleton that owns an instance of `AsyncIOScheduler` from APScheduler [src/octop/infra/cron/manager.py:56-71]. 

### Lifecycle Methods
- `boot()`: Starts the underlying `AsyncIOScheduler` and queries `cron_repo.list_all(include_disabled=False)` to schedule all active database rows [src/octop/infra/cron/manager.py:82-87].
- `reload_from_db()`: Drops all non-system user cron schedules from APScheduler and re-registers enabled jobs from the database [src/octop/infra/cron/manager.py:89-106]. This is invoked after backup or migration restore operations without requiring a full process restart [src/octop/infra/cron/manager.py:89-95].
- `shutdown()`: Shuts down the background APScheduler loop and closes mail watches [src/octop/infra/cron/manager.py:108-113].

Timezone awareness is strictly preserved: wall-clock triggers (`cron:` and naive `date:`) explicitly incorporate the configured server timezone (`config.default_timezone`) rather than defaulting to the host OS timezone [src/octop/infra/cron/trigger.py:72-76, tests/unit/cron/test_cron_manager.py:167-204].

Sources: [src/octop/infra/cron/manager.py:56-113](), [tests/unit/cron/test_cron_manager.py:110-212]()

---

## 4. Job Execution & Delivery

When a scheduled job fires, APScheduler triggers the associated callback managed by `CronDeliveryService` [src/octop/infra/cron/manager.py:16]. 

1. **Session & Thread Resolution**: The manager resolves or ensures the target session key via `ThreadRegistry` [src/octop/infra/cron/manager.py:118-126]. If `fresh_thread` is enabled, a new thread context is instantiated.
2. **Execution Dispatch**: Depending on the `task_type` (`agent` vs `text`), the payload is dispatched either to the agent execution harness via `Gateway` or delivered directly as a notification message [src/octop/infra/cron/manager.py:138].
3. **Audit Logging**: Every job creation, update, and execution cycle records an audit log entry in `audit_repo` with actor attribution [src/octop/infra/cron/manager.py:146-151].

Sources: [src/octop/infra/cron/manager.py:114-153]()

---

## 5. Cron API & Dashboard UI

Control-plane operations are exposed via REST endpoints and managed in the dashboard SPA under the Control Center (`dashboard/src/pages/Control/CronJobs/`) [dashboard/src/pages/Control/CronJobs/index.tsx:1-423].

### Frontend Architecture
- `CronJobsPage`: The top-level component that supports switching between card grid and resizable table views (`ResizableTable`, `createColumns`) [dashboard/src/pages/Control/CronJobs/index.tsx:91-230, dashboard/src/pages/Control/CronJobs/components/columns.tsx:38-215].
- `useCronJobs`: Custom React hook managing fetching, creation, updating, deletion, toggle status (`handleToggleEnabled`), and immediate execution (`executeNow`) [dashboard/src/pages/Control/CronJobs/index.tsx:99-112].
- `JobDrawer` & `JobDetailDrawer`: Side drawers for creating/editing cron specifications and inspecting execution details.

```mermaid
graph TD
    UserUI["Dashboard SPA: CronJobsPage"] --> Hook["useCronJobs() Hook"]
    Hook --> API["FastAPI /api/cron Routes"]
    API --> Manager["CronManager Service"]
    Manager --> DB["SqlitePool / RepoBundle (cron_repo)"]
    Manager --> APSched["AsyncIOScheduler"]
    APSched --> Delivery["CronDeliveryService"]
    Delivery --> Gateway["Gateway / Harness Agent Runtime"]

    sub.code["Dashboard UI to Backend Control Plane"]
    style sub.code fill:none,stroke:none
```
*Sources: [dashboard/src/pages/Control/CronJobs/index.tsx:1-230](), [dashboard/src/pages/Control/CronJobs/components/columns.tsx:1-215](), [src/octop/infra/cron/manager.py:56-173]*

---

# Page: Proactive Care Pipeline

# Proactive Care Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/api/modules/preferences.ts](dashboard/src/api/modules/preferences.ts)
- [src/octop/api/routers/chat/notify_ws.py](src/octop/api/routers/chat/notify_ws.py)
- [src/octop/api/routers/chat/ws.py](src/octop/api/routers/chat/ws.py)
- [src/octop/api/routers/preferences.py](src/octop/api/routers/preferences.py)
- [src/octop/infra/db/repos/proactive_care_config.py](src/octop/infra/db/repos/proactive_care_config.py)
- [src/octop/infra/proactive/scheduler.py](src/octop/infra/proactive/scheduler.py)
- [src/octop/infra/server.py](src/octop/infra/server.py)
- [src/octop/infra/users/preferences.py](src/octop/infra/users/preferences.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_chat_ws.py](tests/integration/test_chat_ws.py)
- [tests/integration/test_e2e_golden_path.py](tests/integration/test_e2e_golden_path.py)
- [tests/integration/test_preferences_api.py](tests/integration/test_preferences_api.py)
- [tests/support/app.py](tests/support/app.py)
- [tests/support/http.py](tests/support/http.py)
- [tests/unit/proactive/test_scheduler.py](tests/unit/proactive/test_scheduler.py)
- [tests/unit/test_logging.py](tests/unit/test_logging.py)
- [tests/unit/users/test_preferences.py](tests/unit/users/test_preferences.py)

</details>



## Purpose and Scope

The Proactive Care Pipeline is responsible for autonomous, time-randomized engagement by AI agents. Instead of executing on rigid cron schedules, proactive care distributes push triggers randomly within user-configured active hours per agent. This subsystem coordinates the `ProactiveCareScheduler`, `ProactiveCareService`, active-window calculations, configuration repositories, episode selection, LLM generation, and multi-channel push delivery (`src/octop/infra/server.py:28-29`, `src/octop/infra/proactive/scheduler.py:1-12`).

---

## Pipeline Architecture & Code Entity Mapping

The proactive care workflow bridges high-level user expectations (such as "random check-ins during waking hours") with concrete backend python classes and database tables.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ActiveHoursWindow"] -->|ComputesRandomInterval| B["RandomPushTrigger"]
        B -->|SelectsRelevantEpisodes| C["EpisodeSelectionAndFiltering"]
        C -->|SynthesizesMessage| D["LLMGenerationAndPrompting"]
        D -->|PushesNotification| E["ChannelAndDashboardDelivery"]
    end

    subgraph "CodeEntitySpace"
        F["ProactiveCareScheduler\n(src/octop/infra/proactive/scheduler.py:134-191)"] -->|compute_next_trigger\n(src/octop/infra/proactive/scheduler.py:44-109) | G["ProactiveCareService\n(src/octop/infra/proactive/service.py)"]
        G -->|ProactiveCareConfigRepo\n(src/octop/infra/db/repos/proactive_care_config.py)| H["SqlitePool / DBPool\n(src/octop/infra/db/pool.py)"]
        G -->|CarePushRepo\n(src/octop/infra/db/repos/care_push.py)| I["Gateway & ChannelManager\n(src/octop/infra/gateway/gateway.py)"]
    end

    Sources: [src/octop/infra/proactive/scheduler.py:44-191](), [src/octop/infra/server.py:28-29]()
```

Sources: [src/octop/infra/proactive/scheduler.py:44-191](), [src/octop/infra/server.py:28-29]()

---

## ProactiveCareScheduler & Active-Window Logic

The `ProactiveCareScheduler` manages agent-specific asyncio background loops (`src/octop/infra/proactive/scheduler.py:134-191`). When an agent is initialized or enabled, the scheduler registers a background task that calculates a randomized interval between minimum and maximum bounds (`src/octop/infra/proactive/scheduler.py:44-83`).

### Active Hours and Trigger Calculation Algorithm

1. A random interval (in minutes) is selected within `[min_interval_hours * 60, max_interval_hours * 60]` (`src/octop/infra/proactive/scheduler.py:78-82`).
2. The candidate timestamp is evaluated against the agent's active window (`active_hours_start` to `active_hours_end`) in the agent's preferred timezone (`src/octop/infra/proactive/scheduler.py:72-88`).
3. If the candidate timestamp falls inside active hours, it is converted to UTC and scheduled (`src/octop/infra/proactive/scheduler.py:90-91`).
4. If outside active hours, the scheduler shifts execution to the next active-hour start time plus a random offset of `0` to `120` minutes (`src/octop/infra/proactive/scheduler.py:93-108`).

```mermaid
graph TD
    subgraph "SchedulerExecutionFlow"
        S1["start_all()\n(src/octop/infra/proactive/scheduler.py:177-186)"] --> S2["ensure_scheduled(agent_id)\n(src/octop/infra/proactive/scheduler.py:191)"]
        S2 --> S3["compute_next_trigger()\n(src/octop/infra/proactive/scheduler.py:44-109)"]
        S3 --> S4{IsInActiveHours?}
        S4 -->|Yes| S5["SleepUntilUtcTimestamp\n(src/octop/infra/proactive/scheduler.py)"]
        S4 -->|No| S6["ShiftToNextActiveWindow\n(src/octop/infra/proactive/scheduler.py:93-108)"]
        S6 --> S5
        S5 --> S7["ProactiveCareService.execute_push()\n(src/octop/infra/proactive/service.py)"]
        S7 --> S3
    end

    Sources: [src/octop/infra/proactive/scheduler.py:44-191]()
```

Sources: [src/octop/infra/proactive/scheduler.py:44-191]()

---

## Proactive Care Configuration Repository

Agent configurations for proactive care are persisted via `ProactiveCareConfigRepo` (`src/octop/infra/db/repos/proactive_care_config.py`). This repository manages settings such as enabled states, interval constraints, and active hour boundaries.

```python
# Key operations supported by ProactiveCareConfigRepo:
# - get(agent_id) -> ProactiveCareConfig
# - upsert(config) -> None
# - list_enabled() -> list[ProactiveCareConfig]
```

Proactive care defaults to active for agents that have not explicitly saved a configuration row (`src/octop/infra/proactive/scheduler.py:177-181`).

Sources: [src/octop/infra/proactive/scheduler.py:177-181](), [tests/unit/proactive/test_scheduler.py:1-10]()

---

## Episode Selection, Generation & Push Delivery

When a scheduled proactive trigger fires, `ProactiveCareService` executes the care delivery workflow:

1. **Episode Retrieval & Deduplication**: The service queries recent memory episodes and conversation state to select relevant context while filtering out duplicate or recently pushed topics (`src/octop/infra/proactive/service.py`).
2. **LLM Generation**: Using the selected context, the agent harness generates a personalized, empathetic proactive message.
3. **Delivery Channel Push**: The rendered message is stored via `CarePushRepo` and dispatched through the `Gateway` channel manager (`src/octop/infra/gateway/gateway.py`) to external IM integrations (Feishu, Discord, WeChat, etc.) or streamed to the dashboard WebSocket hub (`src/octop/api/routers/chat/ws.py`).

Sources: [src/octop/infra/proactive/scheduler.py:145-176](), [src/octop/infra/gateway/gateway.py:1-65]()

---

# Page: Voice & Internationalization

# Voice & Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [dashboard/src/api/modules/voice.ts](dashboard/src/api/modules/voice.ts)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.test.ts)
- [dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts](dashboard/src/pages/Agent/Skills/components/parseSkillZip.ts)
- [dashboard/src/pages/Settings/Voice/index.tsx](dashboard/src/pages/Settings/Voice/index.tsx)
- [pyproject.toml](pyproject.toml)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/api/routers/skills.py](src/octop/api/routers/skills.py)
- [src/octop/api/routers/voice.py](src/octop/api/routers/voice.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/i18n/domains/stream.py](src/octop/i18n/domains/stream.py)
- [src/octop/i18n/domains/voice.py](src/octop/i18n/domains/voice.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [src/octop/infra/skills/skill_package_store.py](src/octop/infra/skills/skill_package_store.py)
- [src/octop/infra/skills/skill_packages.py](src/octop/infra/skills/skill_packages.py)
- [src/octop/infra/voice/adapters.py](src/octop/infra/voice/adapters.py)
- [src/octop/infra/voice/manager.py](src/octop/infra/voice/manager.py)
- [tests/integration/test_skills_api.py](tests/integration/test_skills_api.py)
- [tests/integration/test_voice_probe_http.py](tests/integration/test_voice_probe_http.py)
- [tests/live/conftest.py](tests/live/conftest.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/agents/test_skill_package_store.py](tests/unit/agents/test_skill_package_store.py)
- [tests/unit/agents/test_skill_packages.py](tests/unit/agents/test_skill_packages.py)
- [tests/unit/i18n/test_stream.py](tests/unit/i18n/test_stream.py)
- [tests/unit/test_voice_manager.py](tests/unit/test_voice_manager.py)
- [tests/unit/test_voice_probe.py](tests/unit/test_voice_probe.py)
- [tests/unit/test_voice_stt_probe.py](tests/unit/test_voice_stt_probe.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page documents Octop's voice interaction subsystem—managing Speech-to-Text (STT) and Text-to-Speech (TTS) providers, probing mechanisms, fallback strategies between browser-native speech APIs and server-side model endpoints, and the `VoiceSettingsPanel` UI—alongside the dual-layer internationalization (i18n) framework that handles JSON locale bundles, backend domain modules, and `Accept-Language` resolution.

---

## Voice Subsystem

The voice subsystem provides multimodal interaction via audio transcription and synthesis. It uses a hybrid resolution strategy: attempting browser-native `SpeechRecognition` or `MediaRecorder` capture first, and falling back to server-side provider adapters (`openai`, `tencent`, `mimo`, `edge-tts`) managed by `VoiceManager` [src/octop/infra/voice/manager.py]() and exposed through `VoiceRouter` [src/octop/api/routers/voice.py]().

### Data Flow: Voice Input (STT) & Probes

The `useVoiceInput` hook coordinates recording and fallback transcription [dashboard/src/hooks/useVoiceInput.ts](). When a user records audio, the client checks whether to use browser STT or upload an audio `Blob` to `/voice/stt` [dashboard/src/api/modules/voice.ts]().

```mermaid
graph TD
    subgraph "Client Space (Browser / React)"
        A["useVoiceInput"] --> B{"Browser Config / Support"}
        B -- "browser" --> C["transcribeWithBrowser()"]
        B -- "server" --> D["MediaRecorder Blob"]
        D --> E["voiceApi.transcribe()"]
    end

    subgraph "Server Space (FastAPI & Harness)"
        E --> F["VoiceRouter (src/octop/api/routers/voice.py)"]
        F --> G["VoiceManager (src/octop/infra/voice/manager.py)"]
        G --> H["VoiceProviderRepo"]
        G --> I["adapters.transcribe_openai() / tencent() / mimo()"]
        I --> G
    end

    G --> F
    F --> E
    E --> J["ChatInput Component"]
    C --> J
```
Sources: [dashboard/src/hooks/useVoiceInput.ts](), [dashboard/src/api/modules/voice.ts](), [src/octop/api/routers/voice.py](), [src/octop/infra/voice/manager.py](), [src/octop/infra/voice/adapters.py]().

### Voice Configuration & UI Panels

* **VoiceSettingsPanel**: Allows administrators and users to configure active STT/TTS providers, adjust presets (`tencent`, `openai`, `edge`), and test credentials via real probe calls [dashboard/src/pages/Settings/Voice/index.tsx]().
* **VoiceManager**: Implemented in `src/octop/infra/voice/manager.py`, it validates active configurations against `VoiceProviderRepo` and coordinates credential validation [src/octop/infra/voice/manager.py]().
* **Probes**: Unlike one-way mock checks, voice probes perform real identification or synthesis calls against provider APIs, mapping failures to localized error categories via `src/octop/i18n/domains/voice.py` [src/octop/i18n/domains/voice.py]().

---

## Internationalization (i18n) Framework

Octop implements a bilingual localization framework. The backend provides structured, localized error envelopes and slash command responses, while the frontend (`react-i18next`) manages component-level strings, appearance options, and setup wizard steps.

### Frontend i18n & Locale Bundles

Frontend strings reside in JSON bundles under `dashboard/src/locales/` (`en.json` [dashboard/src/locales/en.json](), `zh.json` [dashboard/src/locales/zh.json]()). Components consume these bundles via the `useTranslation()` hook.

### Backend Domain Modules & Error Envelopes

The Python backend structures localization across domain packages (`src/octop/i18n/domains/`) and maps internal exceptions through `OctopError` [src/octop/infra/errors.py]() and `ErrorCode` [src/octop/infra/errors.py:13-141]().

```mermaid
sequenceDiagram
    participant C as "Client Request"
    participant R as "FastAPI Router"
    participant S as "Service / Harness Layer"
    participant E as "OctopError (src/octop/infra/errors.py)"
    participant I18N as "i18n Resolver (src/octop/i18n/__init__.py)"

    C->>R: HTTP Request (with Accept-Language: zh-CN)
    R->>S: Invoke service logic
    S->>E: raise OctopError(ErrorCode.VOICE_BROWSER_ONLY)
    E->>I18N: error_message("apiErrors.VOICE_BROWSER_ONLY", locale="zh")
    I18N-->>E: Localized string ("语音输入仅在浏览器中可用。")
    E-->>R: FastAPI Exception Handler (to_envelope)
    R-->>C: HTTP 400 JSON { "error": { "code": "VOICE_BROWSER_ONLY", "message": "语音输入仅在浏览器中可用。" } }
```
Sources: [src/octop/infra/errors.py](), [src/octop/i18n/__init__.py](), [dashboard/src/locales/zh.json](), [dashboard/src/locales/en.json]().

### Stream Error Localization
Model stream failures and token limit anomalies are classified by `classify_stream_error_message` [src/octop/i18n/domains/stream.py]() and translated via `format_stream_error` to provide actionable guidance in chat streams [tests/unit/i18n/test_stream.py]().

Sources: [src/octop/i18n/domains/stream.py](), [tests/unit/i18n/test_stream.py]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [dashboard/src/locales/en.json](dashboard/src/locales/en.json)
- [dashboard/src/locales/zh.json](dashboard/src/locales/zh.json)
- [dashboard/src/pages/Agent/Memory/Overview.tsx](dashboard/src/pages/Agent/Memory/Overview.tsx)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.test.ts)
- [dashboard/src/pages/Chat/utils/chromeInstallGate.ts](dashboard/src/pages/Chat/utils/chromeInstallGate.ts)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/assets/qrcode.png](docs/assets/qrcode.png)
- [docs/cli.md](docs/cli.md)
- [docs/configuration.md](docs/configuration.md)
- [docs/user-guide.html](docs/user-guide.html)
- [docs/user-guide.md](docs/user-guide.md)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [src/octop/__init__.py](src/octop/__init__.py)
- [src/octop/cli/commands/run.py](src/octop/cli/commands/run.py)
- [src/octop/cli/commands/service.py](src/octop/cli/commands/service.py)
- [src/octop/cli/support/errors.py](src/octop/cli/support/errors.py)
- [src/octop/cli/support/offline_ops.py](src/octop/cli/support/offline_ops.py)
- [src/octop/config.py](src/octop/config.py)
- [src/octop/i18n/en.json](src/octop/i18n/en.json)
- [src/octop/i18n/zh.json](src/octop/i18n/zh.json)
- [src/octop/infra/agents/manager.py](src/octop/infra/agents/manager.py)
- [src/octop/infra/agents/plugins/seed.py](src/octop/infra/agents/plugins/seed.py)
- [src/octop/infra/errors.py](src/octop/infra/errors.py)
- [tests/unit/agents/test_agent_manager.py](tests/unit/agents/test_agent_manager.py)
- [tests/unit/cli/test_run_bind_resolution.py](tests/unit/cli/test_run_bind_resolution.py)
- [tests/unit/cli/test_run_cmd.py](tests/unit/cli/test_run_cmd.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines codebase-specific terms, architectural abstractions, abbreviations, and domain concepts used across the Octop platform. It bridges abstract documentation concepts to specific classes, modules, and data structures in the codebase to assist developers and system administrators.

---

## System Taxonomy

The following diagram maps high-level user-facing concepts to their concrete code entities within the Octop runtime.

### Concept to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent / Expert"]
        B["AgentTeams"]
        C["Memory / Distillation"]
        D["Connector / MCP"]
        E["SkillHub / Package"]
        F["PathLayout / Storage"]
    end

    subgraph "Code Entity Space"
        A1["HarnessAgent"]
        A2["AgentManager"]
        B1["_apply_team_host_config"]
        C1["harness-memory"]
        D1["ConnectorService"]
        D2["build_mcp_server_configs_for_user"]
        E1["SkillPackageStore"]
        F1["PathLayout"]
    end

    A --- A2
    A2 -. "instantiates" .-> A1
    B --- B1
    C --- C1
    D --- D1
    D1 -. "resolves via" .-> D2
    E --- E1
    F --- F1
```
Sources: [`src/octop/infra/agents/manager.py:1-19`](), [`tests/unit/agents/test_agent_manager.py:25-28`](), [`pyproject.toml:24-40`]()

---

## Core Architectural Concepts & Domain Terms

### Harness
The underlying core agent runtime stack (`octop-harness`) responsible for model routing, tools, execution state, conversation checkpointing, and tool-call security policies [pyproject.toml:24]().
- **Code Pointer**: Managed via `HarnessAgent` and `HarnessAgentManager` [src/octop/infra/agents/manager.py:18-19]()

### Gateway
The multi-platform IM bridge stack (`octop-gateway`) that normalizes incoming messages from external channels (Feishu, DingTalk, WeChat, Discord, QQ, etc.) into unified event objects [pyproject.toml:27]().
- **Code Pointer**: Integrated via `octop.infra.channels` and gateway routers.

### Expert
A pre-configured agent template containing an identity definition, MBTI persona, system prompt, and specific toolsets [README.md:50-52](). Users create and switch experts per task.
- **Code Pointer**: Scanned and loaded by `ExpertCatalog` [src/octop/infra/agents/manager.py:89]()

### AgentTeams
A collaborative multi-agent pattern where a coordinator agent ("host") dynamically dispatches sub-tasks to member agents ("peers") using asynchronous or synchronous RPC communication [tests/unit/agents/test_agent_manager.py:161-178]().
- **Code Pointer**: Configured via `_apply_team_host_config` and team member management [tests/unit/agents/test_agent_manager.py:166]()

### Connector
An integration layer that connects external SaaS applications or developer services (e.g., Notion, Tencent Docs, MCP servers) to agents, handling OAuth2 authorization flows and credential encryption [CHANGELOG.md:29-31]().
- **Code Pointer**: Managed by `ConnectorService` [src/octop/infra/agents/manager.py:75]()

### MCP (Model Context Protocol)
An open standard protocol used by agents to dynamically discover and execute tools exposed by external servers or internal gateways [pyproject.toml:40]().
- **Code Pointer**: `build_mcp_server_configs_for_user()` [src/octop/infra/agents/manager.py:71-72]()

### ACP (Agent Client Protocol)
A bidirectional integration protocol allowing external IDEs or terminal coding tools (like Zed or Claude Code) to invoke Octop agents as a backend, or allowing Octop to delegate programming tasks to external runners [README.md:144-153]().
- **Code Pointer**: `ACPSettingsStore` [src/octop/infra/agents/manager.py:37]()

### HITL (Human-In-The-Loop)
A security and control workflow where an agent pauses execution when attempting sensitive tool calls, waiting for an explicit user approval card or slash command before resuming [src/octop/i18n/zh.json:55-73]().
- **Code Pointer**: Managed via `HitlSessionPolicyStore` and HITL session scopes [src/octop/infra/agents/security/hitl_session.py:31-36]()

### SkillHub
A remote marketplace and repository for browsing, importing, and installing expert-crafted skill packages into local agent environments [dashboard/src/locales/zh.json:172]().
- **Code Pointer**: `SkillPackageStore` [src/octop/infra/agents/manager.py:79]()

### FPK (FnOS Package)
The native package format (`.fpk`) used for deploying Octop natively or containerized on FnOS devices, packing manifests, startup wizards, and runtime assets [CHANGELOG.md:15]() [pyproject.toml:115-116]().
- **Code Pointer**: `scripts/build-fpk.sh` or build workflows.

Sources: [`pyproject.toml:24-40`](), [`src/octop/infra/agents/manager.py:18-89`](), [`tests/unit/agents/test_agent_manager.py:161-178`](), [`src/octop/i18n/zh.json:55-73`](), [`CHANGELOG.md:15-31`]()

---

## Memory & Infrastructure Concepts

### Atom (Memory Atom)
The smallest discrete unit of distilled, long-term memory. Unlike raw chat logs, Atoms represent verified facts, preferences, or summaries extracted by background models [dashboard/src/pages/Agent/Memory/Overview.tsx]().
- **Code Pointer**: Managed by `octop-memory` backend bindings [src/octop/infra/agents/memory/backend.py:27]()

### Candidate (Memory Candidate)
An unconfirmed memory suggestion extracted by the auxiliary distillation model (`aux_model`) from raw chat events. Candidates require review or promotion before becoming persistent Atoms [src/octop/infra/agents/manager.py:149-176]().
- **Code Pointer**: Processed through `MemorySlimCoordinator` [src/octop/infra/agents/manager.py:28]()

### RepoBundle
A container object holding references to all database repository modules (agents, users, providers, connectors, audits, etc.), simplifying dependency injection across services [tests/unit/agents/test_agent_manager.py:26]().
- **Code Pointer**: `RepoBundle` in `src/octop/infra/db/services.py`

### SharedServices
A composition root structure bundling database pools, repository bundles, path layouts, and global configuration objects together for application initialization [tests/unit/agents/test_agent_manager.py:26]().
- **Code Pointer**: `build_shared_services()` in `src/octop/infra/db/services.py`

### PathLayout
A filesystem layout manager that encapsulates all paths under the `~/.octop/` data directory, such as SQLite database files, agent workspaces, backups, and logs [tests/unit/agents/test_agent_manager.py:28]().
- **Code Pointer**: `PathLayout` class in `src/octop/infra/utils/paths.py`

Sources: [`src/octop/infra/agents/manager.py:27-176`](), [`tests/unit/agents/test_agent_manager.py:26-28`]()

---

## Data Flow: Event Processing & Memory Distillation

The following sequence diagram illustrates how inbound conversation events flow through the harness and undergo background memory distillation into candidates and atoms.

```mermaid
sequenceDiagram
    participant U as User / IM
    participant G as OctopGateway
    participant A as HarnessAgent
    participant M as MemoryPipeline
    participant DB as Control-Plane DB

    U->>G: "Inbound Message"
    G->>A: "Execute Turn"
    A->>DB: "Store RawEvents (L0)"
    Note over A,M: "Idle / Interval Trigger"
    A->>M: "Extract Candidates via aux_model"
    M->>DB: "Store Memory Candidates (L1)"
    Note over U,DB: "User Promotes via Dashboard"
    DB->>M: "Promote to Memory Atoms (L2)"
```
Sources: [`src/octop/infra/agents/manager.py:112-176`](), [`pyproject.toml:24-25`]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
|:---|:---|:---|:---|
| **MCP** | Model Context Protocol | Standard protocol for tool discovery from servers. | [`pyproject.toml:40`]() |
| **ACP** | Agent Client Protocol | Bidirectional protocol for IDE/terminal AI integration. | [`README.md:144-153`]() |
| **HITL** | Human-In-The-Loop | Interactive approval workflow before executing sensitive tools. | [`src/octop/i18n/zh.json:55-73`]() |
| **WAL** | Write-Ahead Logging | SQLite concurrency mode used for high-reliability transactions. | [`README.md:93`]() |
| **PTY** | Pseudo-Terminal | Interactive terminal session backend for Terminal AI+. | [`dashboard/src/locales/en.json`]() |
| **SSE** | Server-Sent Events | HTTP streaming transport protocol for agent turn responses. | [`CHANGELOG.md:101`]() |
| **MBTI** | Myers-Briggs Type Indicator | 16-personality persona models for expert agents. | [`README.md:52`]() |
| **FPK** | FnOS Package | Native installation package format for FnOS platforms. | [`CHANGELOG.md:15`]() |
| **RAG** | Retrieval-Augmented Generation | Knowledge base embedding search and context grounding. | [`README.md:58`]() |

Sources: [`pyproject.toml:40`](), [`README.md:52-153`](), [`src/octop/i18n/zh.json:55-73`](), [`CHANGELOG.md:15-101`]()